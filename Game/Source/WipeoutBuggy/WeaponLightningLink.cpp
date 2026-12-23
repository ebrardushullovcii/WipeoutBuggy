#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WeaponCarPart.h"

/**
 * Lightning link. A cat full of static electricity, wired to the nearest towers. Whoever walks into the wire gets a shock.
 * Every tower she is linked to has a colour of its own: the balloon on her fur, the lightning, and the balloon at the paw that holds on to the tower.
 */
class FLinkAct : public FCarPartAct
{
	/** One wire. The color stays as long as the tower stays linked. Gone is when it let go, or below 0. */
	struct FLink { int32 Tower = 0, Color = 0; double Born = 0, Gone = -1; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; TArray<FPropMemo> Wire; FPropMemo Paw, Balloon, Mice[16]; };
	TArray<FLink> Links;
	FPropMemo Body, Balloons[4];
	double NextMeow = 0;
	/** The paw sits on the tower's wall, this far from its middle and this high. The wire ends a bit in front of it. */
	static constexpr float Wall = 240.f, High = 260.f, Wrist = 60.f;
	static constexpr float MouseSpeed = 1200.f, MouseGap = 800.f;

public:
	virtual TArray<FName> Pieces() const override
	{
		return { "Cat_Body", "Cat_Balloon_1", "Cat_Balloon_2", "Cat_Balloon_3", "Cat_Balloon_4", "Bolt_1", "Bolt_2", "Bolt_3", "Bolt_4", "Link_Paw", "Paw_Balloon_1", "Paw_Balloon_2", "Paw_Balloon_3", "Paw_Balloon_4", "Spark_Mouse" };
	}
	virtual void Clear() override { Links.Reset(); NextMeow = 0; }

	virtual bool Fire(const FShot& W) override
	{
		// Everybody once, even if two wires cross right there.
		TArray<FSurfer*> Hit;
		const FVector P = CarAt();
		const FVector2f A(P.X, P.Y);
		for (const FLink& K : Links)
		{
			const ATowerActor* T = K.Gone < 0.0 ? Round().Tower(K.Tower) : nullptr;
			if (!T) continue;
			const FVector E = T->GetActorLocation();
			const FVector2f B(E.X, E.Y), Way = B - A;
			for (FSurfer* S : Near((A + B) * 0.5f, Way.Size() * 0.5f + W.Radius, W))
			{
				const float U = FMath::Clamp(((S->Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f), 0.f, 1.f);
				if (FVector2f::Distance(S->Flat(), A + Way * U) > W.Radius) continue;
				if (!Crowd().InAir(*S) && FMath::Abs(S->Pos.Z - FMath::Lerp(P.Z, E.Z, (double)U)) > 600.) continue; // the wire passes over the gorge, not through it
				Hit.AddUnique(S);
			}
		}
		if (Hit.IsEmpty()) return Always() && Links.Num() > 0;
		Say("link_zap", Hit[0]->Pos);
		int32 Seen = 0;
		for (FSurfer* S : Hit)
		{
			const FVector At = S->Pos;
			if (++Seen <= 8) Fx().Burst(At + Skyward(110), 4, 0.7f, Sun, Froth, 2.5f, 500.f);
			// Stiff as a board, straight up.
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = FVector(Dice().FRandRange(-250.f, 250.f), Dice().FRandRange(-250.f, 250.f), Dice().FRandRange(800.f, 1150.f));
			Strike(*S, W.Damage, W, Blow);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		const double T = Now();
		Links.RemoveAll([&](const FLink& K) { return (K.Gone >= 0.0 && T - K.Gone > ClipSeconds("Link_Paw", "Paw_Let_Go")) || !Round().Tower(K.Tower); });
		if (!Car()) return;

		TArray<ATowerActor*> Want;
		if (const int32 L = Level(); L > 0)
		{
			const FShot W = Shot();
			// Whoever has a wire may be a little farther away. Otherwise it would let go and grab again at every wobble.
			const auto Far = [&](const ATowerActor* X)
			{
				const FLink* K = Find(X->Index);
				return float(FVector::Dist2D(X->GetActorLocation(), CarAt())) * (K && K->Gone < 0.0 ? 0.92f : 1.f);
			};
			for (const TObjectPtr<ATowerActor>& X : Round().AllTowers()) if (X && !X->IsKnockedOut() && Far(X.Get()) <= W.Reach) Want.Add(X.Get());
			Want.Sort([&](const ATowerActor& X, const ATowerActor& Y) { return Far(&X) < Far(&Y); });
			if (Want.Num() > W.Count) Want.SetNum(W.Count);
		}

		int32 On = 0;
		for (FLink& K : Links)
		{
			const bool bKeep = Want.ContainsByPredicate([&](const ATowerActor* X) { return X->Index == K.Tower; });
			if (!bKeep && K.Gone < 0.0) K.Gone = T;
			if (bKeep && K.Gone >= 0.0) { K.Gone = -1.0; K.Born = T; }
			if (K.Gone < 0.0) ++On;
		}
		for (const ATowerActor* X : Want)
		{
			if (Find(X->Index)) continue;
			FLink K;
			K.Tower = X->Index; K.Born = T; K.Color = FreeColor();
			Links.Add(MoveTemp(K)); ++On;
			// Mrrow. Not at every single tower on a fast lap.
			if (T >= NextMeow) { Say("link_cat", CarAt()); NextMeow = T + 5.0; }
		}
		if (On && T >= NextMeow + 9.0) { Say("link_cat", CarAt()); NextMeow = T + 5.0; }
		for (FLink& K : Links) Stretch(K);
		if (On) Hum("link_loop", CarAt(), FMath::Pow(10.f, FMath::Min(On - 1, 6) / 20.f)); // 1 dB more for every tower
	}

	virtual void Draw() override
	{
		if (!Car()) return;
		const float Thick = Shot().Radius / 140.f;
		bool bLinked = false, bBalloon[4] = {};
		for (FLink& K : Links)
		{
			const int32 c = K.Color % 4;
			if (K.Gone < 0.0) bLinked = bBalloon[c] = true;
			DrawLink(K, c, Thick);
		}
		if (!PartShown()) return;
		const FName Clip = CatClip(bLinked);
		const float Time = CatTime(Clip);
		const FTransform At = PartNow();
		Put("Cat_Body", At, Clip, Time, &Body);
		static const FName Names[4] = { "Cat_Balloon_1", "Cat_Balloon_2", "Cat_Balloon_3", "Cat_Balloon_4" };
		if (!bLinked) bBalloon[0] = true; // with nobody to talk to, she still has the first one to be annoyed about
		for (int32 c = 0; c < 4; ++c) if (bBalloon[c]) Put(Names[c], At, Clip, Time, &Balloons[c]);
	}

private:
	FLink* Find(int32 Tower) { return Links.FindByPredicate([Tower](const FLink& K) { return K.Tower == Tower; }); }
	/** The first color nobody has. With more than four towers they are shared. */
	int32 FreeColor() const
	{
		for (int32 c = 0; ; ++c) if (!Links.ContainsByPredicate([c](const FLink& K) { return K.Color == c; })) return c;
	}
	static FName CatClip(bool bLinked) { return bLinked ? FName("Cat_Zap") : FName("Cat_Sulk"); }
	float CatTime(FName Clip) const { return FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Cat_Body", Clip), 0.1f)); }

	/** Both ends of the wire. The paw slides around the tower to stay on the car's side. */
	void Stretch(FLink& K) const
	{
		const ATowerActor* X = Round().Tower(K.Tower);
		if (!X) return;
		static const FName Knots[4] = { "Link_Spot_1", "Link_Spot_2", "Link_Spot_3", "Link_Spot_4" };
		const FVector Knot = Spot("Cat_Body", Knots[K.Color % 4], CatClip(true), CatTime(CatClip(true))).GetLocation();
		K.From = (Level() > 0 ? PartNow() : PartPlace()).TransformPosition(Knot.IsNearlyZero() ? FVector(0, 0, 60) : Knot);
		const FVector Foot = X->GetActorLocation();
		K.To = Foot + (K.From - Foot).GetSafeNormal2D() * Wall + Skyward(High);
	}

	void DrawLink(FLink& K, int32 c, float Thick)
	{
		static const FName Bolts[4] = { "Bolt_1", "Bolt_2", "Bolt_3", "Bolt_4" }, Ends[4] = { "Paw_Balloon_1", "Paw_Balloon_2", "Paw_Balloon_3", "Paw_Balloon_4" };
		const double T = Now();
		const float Age = float(T - K.Born);
		FName Clip = "Paw_Knead"; float Time = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Link_Paw", Clip), 0.1f));
		if (K.Gone >= 0.0) { Clip = "Paw_Let_Go"; Time = float(T - K.Gone); }
		else if (Age < ClipSeconds("Link_Paw", "Paw_Grab")) { Clip = "Paw_Grab"; Time = Age; }
		const FTransform Hand(FPropArt::Facing(YawAlong(K.From - K.To)), K.To, FVector(1.5));
		Put("Link_Paw", Hand, Clip, Time, &K.Paw);
		Put(Ends[c], Hand, Clip, Time, &K.Balloon);
		if (K.Gone >= 0.0) return;

		// Pieces of two metres, end to end, stretched a little so that a whole number fits. The first moment it shoots out from the cat.
		const FVector Dir = (K.To - K.From).GetSafeNormal(), End = K.To - Dir * Wrist;
		const float Long = FVector::Dist(K.From, End);
		if (Long < 50.f) return;
		const int32 Count = FMath::Max(FMath::RoundToInt(Long / 200.f), 1), Shown = FMath::Clamp(FMath::CeilToInt(Count * Age / 0.15f), 1, Count);
		const FQuat Way = Along(Dir);
		const FVector Piece = (End - K.From) / Count;
		const float Whole = FMath::Max(ClipSeconds(Bolts[c], "Bolt_Crackle"), 0.05f);
		K.Wire.SetNum(Count);
		for (int32 i = 0; i < Shown; ++i)
		{
			// A piece starts at its origin. Neighbours crackle at different times and lie differently, or one sees the pattern.
			const FQuat Roll(FVector::RightVector, FMath::DegreesToRadians(float((i * 137 + c * 50) % 360)));
			Put(Bolts[c], FTransform(Way * Roll, K.From + Piece * i, FVector(Thick, Long / Count / 200.f, Thick)), "Bolt_Crackle", FMath::Fmod(Clock() + 0.067f * ((i * 2 + c) % 3), Whole), &K.Wire[i]);
		}
		// To a cat every spark that runs along a wire is a mouse.
		const float Run = FMath::Fmod(Clock() * MouseSpeed, MouseGap * 16.f), Trot = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Spark_Mouse", "Mouse_Run"), 0.05f));
		for (int32 m = 0; m < 16; ++m)
		{
			const float D = FMath::Fmod(Run + m * MouseGap, MouseGap * 16.f);
			if (D < Long && Age > 0.15f) Put("Spark_Mouse", FTransform(Way, K.From + Dir * D + Skyward(16.f * Thick), FVector(1.5)), "Mouse_Run", Trot, &K.Mice[m]);
		}
	}
};

static TWeaponAct<FLinkAct> LightningLink(TEXT("LightningLink"), TEXT("Links"));
