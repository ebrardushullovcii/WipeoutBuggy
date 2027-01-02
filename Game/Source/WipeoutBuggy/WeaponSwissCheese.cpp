#include "TripArms.h"

/**
 * Swiss cheese: the crater mice and the black hole drain. A whole piece of road turns into cheese, and the holes in it are all connected. They suck in who walks past, and every one that falls in comes flying out of another hole.
 *
 * Its effect, Say Cheese: who comes flying out is a cannonball, and hits the next ones where they land.
 */
class FSwissCheeseAct : public FTripArmAct
{
	struct FCheese { FShot W; FVector At = FVector::ZeroVector; float T = 0, Next = 0, Yaw = 0; FPropMemo Heads[3]; };
	struct FBall { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0; };
	TArray<FCheese> List2; TArray<FBall> Balls;
	static constexpr int32 Most = 3, MostBalls = 24;
	static constexpr float FlyFor = 0.6f;
	static FLinearColor Gouda() { return FLinearColor(1.f, 0.68f, 0.09f); }

public:
	virtual TArray<FName> Pieces() const override { return { "CraterMouse" }; }
	virtual void Forget() override { List2.Reset(); Balls.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || List2.Num() >= Most) return false;
		FVector Mid = Thickest(W.Reach, W.Radius, W, 14, 0.3f);
		for (const FCheese& O : List2) if (!Mid.IsZero() && FVector::Dist2D(O.At, Mid) < W.Radius * 1.5f) Mid = Mid + (Mid - O.At).GetSafeNormal2D() * W.Radius * 1.5f;
		if (Mid.IsZero() && !Always()) return false;
		FCheese C; C.W = W; C.At = Grounded(Mid.IsZero() ? CarAt() + Ahead() * 1600. : Mid); C.Yaw = Dice().FRandRange(0.f, 360.f); C.Next = 0.3f;
		List2.Add(C);
		Say("trip_cheese_opens", C.At);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = List2.Num() - 1; i >= 0; --i)
		{
			FCheese& C = List2[i];
			C.T += Dt;
			if (C.T > C.W.Seconds || Level() == 0) { List2.RemoveAtSwap(i); continue; }
			if (!Every(C.Next, Dt, 0.3f)) continue;
			const FShot W = C.W; const int32 Num = Holes(W); const float Wide = HoleWide(W);
			TArray<FVector, TInlineAllocator<9>> At; for (int32 k = 0; k < Num; ++k) At.Add(HoleAt(C, k));
			// Everybody slides to the closest hole, and who is at one falls in.
			TArray<int32, TInlineAllocator<64>> In; TArray<int32, TInlineAllocator<64>> Where;
			for (FSurfer* S : Near(C.At, W.Radius * 1.2f, W))
			{
				if (S->bDead) continue;
				int32 Best = 0; for (int32 k = 1; k < Num; ++k) if (FVector::DistSquared2D(At[k], S->Pos) < FVector::DistSquared2D(At[Best], S->Pos)) Best = k;
				if (FVector::Dist2D(At[Best], S->Pos) <= Wide + BodyOf(*S)) { if (!Crowd().InAir(*S) && S->Mood != ESurferMood::Held) { In.Add(S->Id); Where.Add(Best); } }
				else if (!TooHeavy(*S) && !Crowd().InAir(*S) && S->Mood != ESurferMood::Held) { const FVector D = (At[Best] - S->Pos).GetSafeNormal2D(); Crowd().Push(*S, 1.3f, FVector2f(float(D.X), float(D.Y))); }
			}
			if (In.Num()) Say("trip_cheese_pop", C.At);
			for (int32 n = 0; n < In.Num(); ++n)
			{
				FSurfer* S = Who(In[n]);
				if (!S || S->bDead) continue;
				const int32 Out = (Where[n] + 1 + Dice().RandHelper(FMath::Max(Num - 1, 1))) % Num;
				const FVector Hole = At[Where[n]], Exit = At[Out];
				const bool bBoss = TooHeavy(*S);
				const FVector Dir = Toward(Dice().FRandRange(0.f, 360.f));
				if (!bBoss && EffectOn() && Balls.Num() < MostBalls && Dice().FRand() < 0.5f)
				{
					FBall B; B.W = W; B.From = Exit;
					const FSurfer* Aim = Any(Near(Exit, 1700.f, W));
					B.To = Aim ? Meet(*Aim, FlyFor) : Grounded(Exit + Dir * 1000.);
					Balls.Add(B);
				}
				if (!bBoss) S->Pos = Grounded(Exit, 20.f);
				Fx().Burst(Exit + Skyward(40), 3, 0.7f, Gouda(), Froth, 0.2f);
				FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = bBoss ? Skyward(0) : Skyward(1000.f) + Dir * 420.; Blow.bAlone = true;
				const int32 Was = Life;
				Strike(*S, W.Damage, W, Blow);
				if (Life != Was) return;
			}
		}
		for (int32 i = Balls.Num() - 1; i >= 0; --i)
		{
			if ((Balls[i].T += Dt) < FlyFor) continue;
			const FBall B = Balls[i]; Balls.RemoveAtSwap(i);
			Say("surfer_bonk", B.To, 0.5f, 1.1f);
			if (!Blast(B.To, Far(TEXT("Metres")), B.W.Damage * Effect(TEXT("Damage")), B.W, Gouda(), 520.f, 640.f)) return;
		}
	}

	virtual void Draw() override
	{
		for (FCheese& C : List2)
		{
			const float Grow = Eased(FMath::Clamp(FMath::Min(C.T / 0.35f, (C.W.Seconds - C.T) / 0.3f), 0.02f, 1.f)), Wide = HoleWide(C.W);
			// Many slices and not one, because the ground is never flat for ten metres.
			for (int32 Rind = 1; Rind >= 0; --Rind)
				for (int32 k = 0; k < 19; ++k)
				{
					const int32 Row = k == 0 ? 0 : k < 7 ? 1 : 2, Of = Row == 1 ? 6 : 12;
					const FVector P = C.At + Toward(C.Yaw + 360.f * (Row ? k - (Row == 1 ? 1 : 7) : 0) / Of) * C.W.Radius * 0.4f * Row * Grow;
					Fx().Disc(Grounded(P, Rind ? 9.f : 13.f), C.W.Radius * (Rind ? 0.37f : 0.31f) * Grow, Rind ? FLinearColor(0.85f, 0.3f, 0.02f) : Gouda(), 0.95f, OnSlope(P, 0.f));
				}
			const int32 Num = Holes(C.W);
			for (int32 k = 0; k < Num; ++k)
			{
				const FVector P = HoleAt(C, k);
				Fx().Disc(Grounded(P, 17.f), Wide * Grow * (1.25f + 0.12f * FMath::Sin(Clock() * 6.f + k)), FLinearColor(0.75f, 0.3f, 0.03f), 0.8f, OnSlope(P, 0.f));
				Fx().Disc(Grounded(P, 21.f), Wide * Grow, FLinearColor(0.03f, 0.01f, 0.02f), 0.95f, OnSlope(P, 0.f));
			}
			// Three of them look out of it, one after the other.
			for (int32 m = 0; m < 3; ++m)
			{
				const float U = FMath::Frac(C.T / 0.9f + m / 3.f), Up = FMath::Sin(U * PI);
				const FVector P = HoleAt(C, (FMath::FloorToInt(C.T / 0.9f + m / 3.f) * 2 + m * 3) % Num);
				if (Up > 0.05f) Put("CraterMouse", FTransform(FPropArt::Facing(YawAlong(CarAt() - P)), Grounded(P, -150.f + 150.f * Up), FVector(1.3f * C.W.Look)), "Mouse_Idle", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("CraterMouse", "Mouse_Idle"), 0.1f)), &C.Heads[m]);
			}
		}
		for (const FBall& B : Balls)
		{
			const float U = B.T / FlyFor; const FVector At = Arc(B.From, B.To, U, 620.f);
			FWeaponStage::Tail(Fx(), At, (Arc(B.From, B.To, FMath::Min(U + 0.05f, 1.f), 620.f) - At).GetSafeNormal(), 420.f, 80.f, Gouda(), Froth);
			Fx().Disc(Grounded(B.To, 13.f), Far(TEXT("Metres")), Gouda(), 0.1f + 0.25f * U);
		}
	}

private:
	static int32 Holes(const FShot& W) { return FMath::Clamp(W.Count, 3, 9); }
	static float HoleWide(const FShot& W) { return W.Radius * 0.21f; }
	/** One in the middle, the rest around it, and not too neatly. */
	FVector HoleAt(const FCheese& C, int32 k) const
	{
		if (k == 0) return C.At;
		const int32 Rest = Holes(C.W) - 1;
		return Grounded(C.At + Toward(C.Yaw + 360.f * (k - 1) / Rest + 11.f * FMath::Sin(k * 2.7f)) * C.W.Radius * (0.66f + 0.1f * FMath::Sin(k * 4.1f)));
	}
};

static TTripArm<FSwissCheeseAct> SwissCheese(TEXT("SwissCheese"), TEXT("Holes"));
static FMergeEffect SwissCheeseEffect(TEXT("SwissCheese"), TEXT("Say Cheese"));
