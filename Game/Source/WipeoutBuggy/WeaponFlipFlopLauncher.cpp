#include "FxField.h"
#include "TunePanel.h"
#include "WeaponStage.h"
#include "WeaponSteady.h"

/**
 * Flip-flop launcher. A centipede with a hundred flip-flops throws one at the closest surfer. It slaps him, hops on to the next closest, and slaps that one too.
 * It never slaps the same surfer twice, and always knows where it's going. That's the difference to the beach ball.
 *
 * Mini evolution, Sole Mates: where a flip-flop has done its last slap, a giant left and right one find each other and clap flat whoever stands in between.
 */
class FFlipFlopAct : public FSteadyAct
{
	/** One flip-flop. T below 0 is still in the hand. Those of one throw share who they have slapped. */
	struct FFlop
	{
		FShot W;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
		int32 Target = 0, Left = 0, Slaps = 0, Color = 0;
		float T = 0, Flight = 0.3f, Spin = 0;
		bool bOut = false, bCar = true, bLeaves = false;
		TSharedPtr<TSet<int32>> Done;
		FPropMemo Memo;
	};
	struct FPair { FShot W; FVector At = FVector::ZeroVector; float T = 0; bool bClapped = false; FPropMemo Memo; };
	TArray<FFlop> Flops;
	TArray<FPair> Pairs;
	TArray<double> Shown;
	double NextPair = 0;
	int32 NextColor = 0;

	/** He lets go on frame 5 of his throw, here. In cm, seen from the middle of the box. */
	static constexpr float LetsGo = 0.165f;
	static inline const FVector Hand = FVector(0, 35, 70);
	static constexpr float ThrowSpeed = 2900.f, HopSpeed = 2300.f, LeaveFor = 0.45f;
	/** The giant ones meet on frame 14. */
	static constexpr float ClapAt = 0.54f;
	static constexpr int32 FlopsSeen = 14, StarsSeen = 12, TailsSeen = 8;

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber SlapShare = FTrickNumber(TEXT("SlapShare"), 0.88f); // the damage of the small ones. The giant ones get the rest
	static inline FTrickNumber ClapEvery = FTrickNumber(TEXT("ClapEvery"), 3.f); // s
	static inline FTrickNumber ClapReach = FTrickNumber(TEXT("ClapReach"), 4.f); // m
	static inline FTrickNumber ClapHit = FTrickNumber(TEXT("ClapHit"), 2.5f); // damage, as a share of one slap
	static inline FTrickNumber ClapSize = FTrickNumber(TEXT("ClapSize"), 1.6f);

	virtual TArray<FName> Pieces() const override { return { "Shoe_Box", "Centipede", "Mates_Box", "Mates_Centipede", "FlipFlop_1", "FlipFlop_2", "FlipFlop_3", "FlipFlop_4", "Slap_Star", "Sole_Mates" }; }
	virtual void Clear() override { Forget(); Flops.Reset(); Pairs.Reset(); Shown.Reset(); NextPair = 0; }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		return Throw(W);
	}
	virtual bool FireEvolved(const FShot& W) override
	{
		FShot Less = W;
		Less.Damage *= Tuned(SlapShare);
		return Throw(Less);
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Burst(PartPlace().GetLocation() + Skyward(60), 12, 0.7f, Pinky, Froth, 0.4f); NextPair = Now() + 1.0; }
		TurnTop(Dt);
		if (!MoveFlops(Dt)) return;
		for (int32 k = Pairs.Num() - 1; k >= 0; --k)
		{
			Pairs[k].T += Dt;
			if (!Pairs[k].bClapped && Pairs[k].T >= ClapAt)
			{
				Pairs[k].bClapped = true;
				Clap(k);
				if (!Pairs.IsValidIndex(k)) return;
			}
			if (Pairs[k].T >= ClipSeconds("Sole_Mates", "Mates_Clap")) Pairs.RemoveAtSwap(k);
		}
	}

	virtual void Draw() override
	{
		static const FName Colors[4] = { "FlipFlop_1", "FlipFlop_2", "FlipFlop_3", "FlipFlop_4" };
		int32 Seen = 0;
		for (FFlop& F : Flops)
		{
			if (!F.bOut || ++Seen > FlopsSeen) continue;
			// It turns over and over in the way it flies.
			const float Size = 1.4f * Grown(F.W, 0.6f) * (F.bLeaves ? FMath::Max(1.f - F.T / LeaveFor, 0.05f) : 1.f);
			const FQuat Turn = FPropArt::Facing(YawAlong(F.To - F.From)) * FQuat(FVector::ForwardVector, -FMath::DegreesToRadians(F.Spin));
			const FVector At = Place(F);
			Put(Colors[F.Color], FTransform(Turn, At, FVector(Size)), NAME_None, 0.f, &F.Memo);
			// The path it hops along, so that you see whom it slaps.
			if (Seen <= TailsSeen && !F.bLeaves) FWeaponStage::Tail(Fx(), At, (At - F.From).GetSafeNormal(), FMath::Min(float(FVector::Dist(At, F.From)), 420.f), 22.f * Size, Pinky, FLinearColor(1.f, 0.85f, 0.9f));
		}
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		for (FPair& B : Pairs) Put("Sole_Mates", FTransform(FPropArt::Facing(YawAlong(Eye - B.At)), B.At, FVector(Tuned(ClapSize))), "Mates_Clap", B.T, &B.Memo);
		if (!PartShown()) return;
		const bool bMates = IsOn();
		const FName Body = bMates ? FName("Mates_Centipede") : FName("Centipede"), Throws = bMates ? FName("MatesPede_Throw") : FName("Pede_Throw"), Rests = bMates ? FName("MatesPede_Idle") : FName("Pede_Idle");
		const float Since = float(Now() - Fired);
		const bool bThrows = Since >= 0.f && Since < ClipSeconds(Body, Throws);
		Put(bMates ? "Mates_Box" : "Shoe_Box", PartNow(), NAME_None, 0.f, &Foot);
		Put(Body, TopNow(0.f), bThrows ? Throws : Rests, bThrows ? Since : Round01(Clock(), ClipSeconds(Body, Rests)), &Top);
	}

private:
	bool Throw(const FShot& W)
	{
		if (!Car()) return false;
		const TArray<FSurfer*> List = Closest(W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const bool bCar = FromCar();
		if (bCar) { Target = List.Num() ? List[0]->Id : 0; Fired = Now(); }
		const TSharedPtr<TSet<int32>> Done = MakeShared<TSet<int32>>();
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			// The first for the closest, the second for the next. If there are too few, somebody gets more than one.
			const FSurfer* S = List.Num() ? List[i % List.Num()] : nullptr;
			FFlop F;
			F.W = W; F.Done = Done; F.bCar = bCar;
			F.T = -LetsGo - 0.07f * i;
			F.Target = S ? S->Id : 0;
			F.Left = S ? W.Bounces : 0;
			F.To = S ? Belly(*S) : CarAt() + Ahead() * W.Reach * 0.6 + Skyward(100);
			F.From = Muzzle(0.f, Hand);
			F.Color = NextColor = (NextColor + 1) % 4;
			if (S) Done->Add(S->Id);
			Flops.Add(MoveTemp(F));
		}
		return true;
	}

	static FVector Place(const FFlop& F)
	{
		const float U = FMath::Clamp(F.T / FMath::Max(F.Flight, 0.01f), 0.f, 1.f);
		return FMath::Lerp(F.From, F.To, (double)U) + Skyward(F.bLeaves ? 0.f : FMath::Min(float(FVector::Dist(F.From, F.To)) * 0.13f, 170.f) * FMath::Sin(U * PI));
	}

	/** False if a hit ended the round. */
	bool MoveFlops(float Dt)
	{
		for (int32 i = Flops.Num() - 1; i >= 0; --i)
		{
			FFlop& F = Flops[i];
			F.T += Dt;
			if (F.T < 0.f) continue;
			F.Spin += 900.f * Dt;
			if (F.bLeaves) { if (F.T >= LeaveFor) Flops.RemoveAtSwap(i); continue; }
			if (const FSurfer* S = Who(F.Target); S && !S->bDead) F.To = Belly(*S);
			if (!F.bOut)
			{
				F.bOut = true;
				if (F.bCar) F.From = Muzzle(0.f, Hand);
				F.Flight = FMath::Clamp(float(FVector::Dist(F.From, F.To)) / ThrowSpeed, 0.1f, 1.1f);
				Say("flop_throw", F.From, 1.f, Dice().FRandRange(0.92f, 1.1f));
			}
			if (F.T < F.Flight) continue;
			Slap(i);
			if (!Flops.IsValidIndex(i)) return false;
		}
		return true;
	}

	/** It has arrived. Where it goes next is decided before the hit, because a hit can end the round. */
	void Slap(int32 i)
	{
		FFlop& F = Flops[i];
		const FShot W = F.W;
		const FVector At = F.To, Way = (F.To - F.From).GetSafeNormal2D();
		const int32 Id = F.Target;
		const float Pitch = 1.f + 0.07f * F.Slaps++;
		const FSurfer* Next = nullptr;
		if (F.Left > 0)
		{
			double Best = 1.0e18;
			for (const FSurfer* O : Near(At, W.Radius, W))
				if (const double D = FVector::DistSquared(O->Pos, At); !O->bDead && D < Best && !F.Done->Contains(O->Id)) { Best = D; Next = O; }
		}
		const float Extra = FMath::Max(F.T - F.Flight, 0.f);
		F.From = At;
		if (Next)
		{
			F.Done->Add(Next->Id);
			--F.Left;
			F.Target = Next->Id; F.To = Belly(*Next);
			F.Flight = FMath::Clamp(float(FVector::Dist(F.From, F.To)) / HopSpeed, 0.14f, 0.45f);
			F.T = FMath::Min(Extra, F.Flight * 0.99f);
		}
		else
		{
			F.bLeaves = true; F.Target = 0; F.Flight = LeaveFor; F.T = 0.f;
			F.To = At + Way * 160. + Skyward(260);
			if (IsOn() && Id && Now() >= NextPair) Meet(At, W);
		}

		const double T = Now();
		Shown.RemoveAll([T](double S) { return T - S > 0.4 || S > T; });
		if (Shown.Num() < StarsSeen)
		{
			Shown.Add(T);
			Show("Slap_Star", "Slap_Hit", FTransform(FRotator(0, Dice().FRandRange(0.f, 360.f), 0), At + Skyward(25), FVector(0.75f * Grown(W, 0.6f))), ClipSeconds("Slap_Star", "Slap_Hit"), 0.05f);
			Say("flop_slap", At, 1.f, Pitch);
		}
		if (FSurfer* S = Who(Id))
		{
			FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.bAlone = true; // Bounce gives it more hops instead, see AArsenal::MakeShot
			Blow.Kick = Way * 330. + Skyward(Dice().FRandRange(450.f, 650.f));
			Strike(*S, W.Damage, W, Blow);
		}
	}

	// ---- the mini evolution
	void Meet(const FVector& Where, const FShot& W)
	{
		FPair B;
		B.W = W; B.At = FVector(Where.X, Where.Y, Floor(FVector2f(Where.X, Where.Y), Where.Z));
		NextPair = Now() + Tuned(ClapEvery);
		Say("mates_whoosh", B.At + Skyward(150));
		Pairs.Add(MoveTemp(B));
	}

	void Clap(int32 k)
	{
		const FPair B = Pairs[k];
		const float Wide = Tuned(ClapReach) * 100.f, Hurts = B.W.Damage * Tuned(ClapHit);
		Say("mates_clap", B.At + Skyward(120));
		Fx().Foam(B.At, 1.f);
		Fx().Ring(B.At, Wide, Pinky, 0.35f);
		Shake(B.At, 0.3f);
		TArray<int32> Hit;
		for (const FSurfer* S : Near(B.At, Wide, B.W)) if (!S->bDead) Hit.Add(S->Id);
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FBlow Blow; Blow.bAlone = true; Blow.bFlat = !TooHeavy(*S) && !Crowd().InAir(*S) && S->Mood != ESurferMood::Held;
			Strike(*S, Hurts, B.W, Blow);
			if (!Pairs.IsValidIndex(k)) return;
		}
	}
};

static TWeaponAct<FFlipFlopAct> FlipFlopLauncher(TEXT("FlipFlopLauncher"), TEXT("Flip-flops"));

static FTunePageMaker SoleMatesLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Flip-flop launcher, Sole Mates: they clap every"), TEXT("s"), TEXT("FlipFlopLauncher"), FFlipFlopAct::ClapEvery, 0.5, 0.5, 20, 1);
	FTricks::Line(P, TEXT("Flip-flop launcher, Sole Mates: how wide they clap"), TEXT("m"), TEXT("FlipFlopLauncher"), FFlipFlopAct::ClapReach, 0.2, 1, 8, 1);
	FTricks::Line(P, TEXT("Flip-flop launcher, Sole Mates: damage, in slaps"), TEXT(""), TEXT("FlipFlopLauncher"), FFlipFlopAct::ClapHit, 0.5, 0, 20, 1);
	FTricks::Line(P, TEXT("Flip-flop launcher, Sole Mates: size"), TEXT(""), TEXT("FlipFlopLauncher"), FFlipFlopAct::ClapSize, 0.1, 0.4, 2.5, 1);
	FTricks::Line(P, TEXT("Flip-flop launcher, Sole Mates: damage of the small ones"), TEXT(""), TEXT("FlipFlopLauncher"), FFlipFlopAct::SlapShare, 0.02, 0.2, 2, 2);
}, FTricks::Shown);
