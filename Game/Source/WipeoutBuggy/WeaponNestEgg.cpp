#include "WeaponTrick.h"

/**
 * Nest Egg, the mini evolution of the rubber duck army. Every duck that bursts leaves an egg, which comes down on a fried egg as a parachute.
 * It hatches on the spot, and the recruit marches to the next group. No egg follows him, so it ends after two generations.
 */
class FNestEggAct : public FTrickAct
{
	enum class EStep : uint8 { Drop, Wait, Hatch, March, Gone };
	struct FEgg
	{
		FShot W;
		FVector At;
		EStep Step = EStep::Drop;
		float T = 0, Yaw = 0;
		int32 Target = 0;
		FPropMemo Memo, Chute, Duckling;
	};
	TArray<FEgg> Eggs;
	double Drilled = -100;
	FPropMemo BroodMemo;

	/** From the art, at 24 a second: the egg is on the ground on frame 31, and then the parachute is gone. */
	static constexpr float Lands = 30 / 24.f;
	/** The art is as big as the ducks, and this is what they are drawn with. */
	static constexpr float DuckSize = 1.35f;
	/** Where the sergeant sits: this far above the foot of the gumball machine and behind it, in cm, and how big. */
	static constexpr float BroodUp = 103.f, BroodBack = 18.f, BroodSize = 0.8f;
	static inline const FLinearColor Duckling = FLinearColor(1.f, 0.62f, 0.02f);

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Eggs"), 8.f);
	static inline FTrickNumber WaitFor = FTrickNumber(TEXT("WaitFor"), 1.f);
	static inline FTrickNumber Pace = FTrickNumber(TEXT("Pace"), 9.f);
	/** How far a recruit marches at most, in metres. */
	static inline FTrickNumber Reach = FTrickNumber(TEXT("Reach"), 18.f);
	/** Damage of a recruit, as a share of a duck. */
	static inline FTrickNumber RecruitHit = FTrickNumber(TEXT("RecruitHit"), 0.3f);

	virtual TArray<FName> Pieces() const override { return { "NestEgg", "NestEgg_Chute", "Recruit", "BroodNest" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Eggs.Reset(); Drilled = -100; }
	/** The ducks do what they always do. The mother of them all blows her whistle. */
	virtual bool Fire(const FShot& W) override
	{
		if (Now() - Drilled < 1.5) return true;
		Drilled = Now();
		Say("egg_sergeant", PartPlace().GetLocation());
		return true;
	}

	virtual void LandedAt(const FVector& At, const FShot& W) override
	{
		if (Eggs.Num() >= FMath::RoundToInt(Tuned(Most))) return;
		FEgg E;
		E.W = W; E.At = At; E.At.Z = Floor(FVector2f(At.X, At.Y), At.Z);
		E.Yaw = YawAlong(CarAt() - At) + Dice().FRandRange(-40.f, 40.f);
		Eggs.Add(MoveTemp(E));
		Say("egg_drops", At);
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Eggs.Num(); ++k)
		{
			FEgg& E = Eggs[k];
			const float Was = E.T;
			E.T += Dt;
			switch (E.Step)
			{
			case EStep::Drop:
				if (Was < Lands && E.T >= Lands) Fx().Foam(E.At, 0.5f);
				if (E.T >= ClipSeconds("NestEgg", "Egg_Drop")) Next(E, EStep::Wait);
				break;
			case EStep::Wait: if (E.T >= Tuned(WaitFor)) { Next(E, EStep::Hatch); Say("egg_hatches", E.At); } break;
			case EStep::Hatch: if (E.T >= ClipSeconds("NestEgg", "Egg_Hatch")) Next(E, EStep::March); break;
			case EStep::March:
				if (const float D = FVector::DistSquared(E.At, CarAt()); D < Best) { Best = D; Closest = E.At; }
				if (March(E, Dt)) break;
				E.Step = EStep::Gone;
				Boom(E.At, E.W);
				if (!Eggs.IsValidIndex(k)) return;
				break;
			default: break;
			}
		}
		Eggs.RemoveAll([](const FEgg& E) { return E.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("duck_march_loop", Closest);
	}

	virtual void Draw() override
	{
		DrawBrood();
		for (FEgg& E : Eggs)
		{
			const FTransform Tf(E.Step == EStep::March ? FPropArt::Facing(E.Yaw) : OnSlope(E.At, E.Yaw), E.At, FVector(DuckSize * E.W.Look));
			// The last frame of the hatching is the first one of the march, so nobody sees the swap.
			if (E.Step == EStep::March) { Put("Recruit", Tf, "Recruit_March", FMath::Fmod(E.T * 1.4f, ClipSeconds("Recruit", "Recruit_March")), &E.Duckling); continue; }
			static const FName Clips[] = { "Egg_Drop", "Egg_Wait", "Egg_Hatch" };
			const FName Clip = Clips[(int32)E.Step];
			const float Time = E.Step == EStep::Wait ? FMath::Fmod(E.T, ClipSeconds("NestEgg", Clip)) : E.T;
			Put("NestEgg", Tf, Clip, Time, &E.Memo);
			if (E.Step == EStep::Drop && E.T < Lands) Put("NestEgg_Chute", Tf, Clip, Time, &E.Chute);
		}
	}

private:
	static void Next(FEgg& E, EStep Step) { E.Step = Step; E.T = 0.f; }

	/** On top of the gumball machine, looking back at the driver. */
	void DrawBrood()
	{
		if (!IsOn() || !Car() || AArsenal::bHideParts) return;
		const FTransform Machine = OnPart();
		const float Scale = float(Machine.GetScale3D().X);
		const FVector Up = Machine.GetRotation().RotateVector(FVector::UpVector), Back = -Ahead();
		const FTransform Tf(FRotationMatrix::MakeFromZY(Up, Back).ToQuat(), Machine.GetLocation() + (Up * BroodUp + Back * BroodBack) * Scale, FVector(BroodSize * Scale));
		const float Since = float(Now() - Drilled);
		const bool bDrill = Since < ClipSeconds("BroodNest", "Brood_Drill");
		const FName Clip = bDrill ? "Brood_Drill" : "Brood_Guard";
		Put("BroodNest", Tf, Clip, bDrill ? Since : FMath::Fmod(Clock(), ClipSeconds("BroodNest", Clip)), &BroodMemo);
	}

	/** To the closest group. False once he's there, or has marched far enough. */
	bool March(FEgg& E, float Dt) const
	{
		const float Speed = Tuned(Pace) * 100.f;
		const FSurfer* S = Who(E.Target);
		if (!S)
		{
			S = Choose(Near(FVector2f(E.At.X, E.At.Y), Tuned(Reach) * 100.f, E.W), 12, [&](const FSurfer& O) { return (float)Around(O.Flat(), E.W.Radius) - float(FVector::Dist2D(O.Pos, E.At)) / 400.f; });
			E.Target = S ? S->Id : 0;
		}
		const FVector To = S ? S->Pos - E.At : Toward(E.Yaw) * 500.;
		E.Yaw += FMath::FindDeltaAngleDegrees(E.Yaw, YawAlong(To)) * FMath::Min(Dt * 10.f, 1.f);
		E.At += To.GetSafeNormal2D() * FMath::Min(Speed * Dt, float(To.Size2D()));
		E.At.Z = Floor(FVector2f(E.At.X, E.At.Y), E.At.Z);
		return !(S && To.Size2D() < 90.) && E.T * Tuned(Pace) < Tuned(Reach);
	}

	/** Like a duck, only smaller and braver. */
	void Boom(const FVector At, const FShot W) const
	{
		Fx().Burst(At, 9, 0.8f, Duckling, FLinearColor::White, 0.8f);
		Fx().Ring(At, W.Radius, Duckling, 0.28f);
		Say("duck_boom", At, 0.8f, 1.25f);
		Shake(At, 0.1f);
		for (FSurfer* S : Near(At, W.Radius, W))
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(500.f, 800.f) + Skyward(Dice().FRandRange(600.f, 900.f));
			Strike(*S, W.Damage * Tuned(RecruitHit), W, Blow);
			if (Eggs.IsEmpty()) return;
		}
	}
};

static TWeaponAct<TLateAct<FNestEggAct>> NestEgg(TEXT("RubberDuckArmy+"), TEXT("Ducks"));

static FTunePageMaker NestEggLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Rubber ducks, Nest Egg: eggs at once"), TEXT(""), TEXT("RubberDuckArmy"), FNestEggAct::Most, 1, 1, 12, 0);
	FTricks::Line(P, TEXT("Rubber ducks, Nest Egg: an egg waits for"), TEXT("s"), TEXT("RubberDuckArmy"), FNestEggAct::WaitFor, 0.5, 0, 5, 1);
	FTricks::Line(P, TEXT("Rubber ducks, Nest Egg: how fast recruits march"), TEXT("m/s"), TEXT("RubberDuckArmy"), FNestEggAct::Pace, 1, 2, 27, 0);
	FTricks::Line(P, TEXT("Rubber ducks, Nest Egg: how far they march"), TEXT("m"), TEXT("RubberDuckArmy"), FNestEggAct::Reach, 1, 4, 40, 0);
	FTricks::Line(P, TEXT("Rubber ducks, Nest Egg: damage of a recruit"), TEXT("times a duck's"), TEXT("RubberDuckArmy"), FNestEggAct::RecruitHit, 0.05, 0, 2, 2);
}, FTricks::Shown);
