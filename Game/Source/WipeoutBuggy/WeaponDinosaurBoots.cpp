#include "WeaponTrick.h"

/**
 * Dinosaur Boots, the mini evolution of the meteor landing. Your landing no longer leaves just one giant footprint, the feet keep walking.
 * Two rubber boots with nobody in them stomp off to the nearest group. One says LEFT, the other says ALSO LEFT.
 */
class FDinosaurBootsAct : public FTrickAct
{
	enum class EStep : uint8 { Away, Drop, Walk, Leave };
	FShot Last;
	FVector At = FVector::ZeroVector;
	EStep Step = EStep::Away;
	float T = 0, Yaw = 0;
	int32 Target = 0, Done = 0, Planned = 0;
	FPropMemo Memo, RexMemo;

	/** From the art, at 30 a second: while they drop, the boots touch the ground on frames 8 and 12 and start to walk on frame 25. One loop of the walk is two steps. */
	static constexpr float Hits[2] = { 7 / 30.f, 11 / 30.f }, Starts = 24 / 30.f;
	/** In cm: the feet are this far beside and in front of the middle, and they come down this far behind it. In one loop they walk this far, or the feet would slide. */
	static constexpr float FootSide = 162.f, FootAhead = 170.f, DropBehind = 210.f, LoopLong = 840.f;
	static constexpr int32 MostSteps = 14;

public:
	static inline FTrickNumber Steps = FTrickNumber(TEXT("Steps"), 6.f);
	/** Times 7 m/s. */
	static inline FTrickNumber Pace = FTrickNumber(TEXT("Pace"), 1.f);
	static inline FTrickNumber StepWide = FTrickNumber(TEXT("StepWide"), 3.2f);
	/** Damage of a step, as a share of the landing. */
	static inline FTrickNumber StepHit = FTrickNumber(TEXT("StepHit"), 0.3f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);

	virtual TArray<FName> Pieces() const override { return { "DinoBoots", "RexBoots", "Footprint" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Step = EStep::Away; T = 0; Target = Done = Planned = 0; }
	virtual bool Fire(const FShot& W) override { return true; }

	/** The car landed. One pair is enough: if they're still walking, they just walk on. */
	virtual void LandedAt(const FVector& Where, const FShot& W) override
	{
		Last = W;
		const int32 More = FMath::RoundToInt(Tuned(Steps));
		if (Step == EStep::Drop || Step == EStep::Walk) { Planned = FMath::Min(Planned + More, Done + MostSteps); return; }
		Planned = More; Done = 0;
		// In front of the car, facing the nearest group
		At = Where + Ahead() * 700.;
		const FSurfer* S = Pick();
		Target = S ? S->Id : 0;
		Yaw = S ? YawAlong(S->Pos - Where) : YawAlong(Ahead());
		At = Where + Toward(Yaw) * (500. + DropBehind * Big());
		At.Z = Floor(FVector2f(At.X, At.Y), Where.Z);
		Next(EStep::Drop);
		Say("boots_drop", At);
	}

	virtual void Move(float Dt) override
	{
		if (Step == EStep::Away) return;
		const float Speed = FMath::Max(Tuned(Pace), 0.1f), Was = T;
		T += Dt * (Step == EStep::Walk ? Speed : 1.f);
		if (Step == EStep::Walk || (Step == EStep::Drop && T >= Starts))
		{
			const FSurfer* S = Who(Target);
			if (!S || FVector::DistSquared2D(S->Pos, At) < FMath::Square(250.f)) { S = Pick(); Target = S ? S->Id : 0; }
			if (S) Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, YawAlong(S->Pos - At)), -75.f * Dt * Speed, 75.f * Dt * Speed);
			At += Toward(Yaw) * (LoopLong / ClipSeconds("DinoBoots", "Boots_Walk") * Big() * Speed * Dt);
			At.Z = FMath::FInterpTo(float(At.Z), Floor(FVector2f(At.X, At.Y), At.Z), Dt, 10.f);
		}
		if (Step == EStep::Drop)
		{
			for (int32 i = 0; i < 2; ++i) if (Was < Hits[i] && T >= Hits[i] && !Stomp(i == 0, -DropBehind)) return;
			if (T >= ClipSeconds("DinoBoots", "Boots_Drop")) { Next(EStep::Walk); if (!Stomp(true, FootAhead)) return; ++Done; }
		}
		else if (Step == EStep::Walk)
		{
			// LEFT comes down at the start of the loop, ALSO LEFT in the middle of it
			const float Half = ClipSeconds("DinoBoots", "Boots_Walk") * 0.5f;
			const int32 Now2 = FMath::FloorToInt(T / Half);
			if (Now2 == FMath::FloorToInt(Was / Half)) return;
			if (Now2 % 2 == 0 && (Done >= Planned || Level() <= 0)) { Next(EStep::Leave); Say("boots_leave", At); return; }
			++Done;
			Stomp(Now2 % 2 == 0, FootAhead);
		}
		else if (T >= ClipSeconds("DinoBoots", "Boots_Leave")) Next(EStep::Away);
	}

	virtual void Draw() override
	{
		// Rex on the car wears a small pair himself
		if (IsOn() && Car() && !AArsenal::bHideParts) Put("RexBoots", OnPart(), NAME_None, 0.f, &RexMemo);
		if (Step == EStep::Away) return;
		static const FName Clips[] = { "Boots_Drop", "Boots_Drop", "Boots_Walk", "Boots_Leave" };
		const FName Clip = Clips[(int32)Step];
		Put("DinoBoots", FTransform(OnSlope(At, Yaw), At - Skyward(5), FVector(Big())), Clip, Step == EStep::Walk ? FMath::Fmod(T, ClipSeconds("DinoBoots", Clip)) : T, &Memo);
	}

private:
	void Next(EStep To) { Step = To; T = 0.f; }
	/** They are always taller than the car, at any level. */
	float Big() const { return FMath::Lerp(0.8f, 1.f, FMath::Min(Last.Look, 1.f)) * Tuned(Size); }

	const FSurfer* Pick() const
	{
		return Choose(Near(FVector2f(At.X, At.Y), 4500.f, Last), 18, [this](const FSurfer& O)
		{
			const float Far = float(FVector::Dist2D(O.Pos, At));
			return (float)Around(O.Flat(), Tuned(StepWide) * 100.f) - Far / 500.f - (Far < 400.f ? 5.f : 0.f);
		});
	}

	/** One foot comes down. False if that ended the round. */
	bool Stomp(bool bLeft, float Forward)
	{
		const FShot W = Last;
		const float Wide = Tuned(StepWide) * 100.f * Big(), Way = Yaw;
		FVector Foot = FTransform(FPropArt::Facing(Way), At, FVector(Big())).TransformPosition(FVector(bLeft ? FootSide : -FootSide, Forward, 0));
		Foot.Z = Floor(FVector2f(Foot.X, Foot.Y), At.Z);
		Show("Footprint", "Footprint_Stomp", FTransform(OnSlope(Foot, Way), Foot + Skyward(6), FVector(0.43f * Big())), 3.f, 0.8f);
		Fx().Burst(Foot, 8, 0.7f, Dirt, Froth, 0.1f);
		Fx().Ring(Foot, Wide, Dirt, 0.3f);
		Say("boots_step", Foot);
		Shake(Foot, 0.25f);
		for (FSurfer* S : Near(Foot, Wide, W))
		{
			if (S->bDead) continue;
			const int32 Id = S->Id;
			const bool bFalls = !TooHeavy(*S) && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly && Crowd().CanStop(*S);
			FVector Out = (S->Pos - Foot).GetSafeNormal2D();
			if (Out.IsNearlyZero()) Out = Toward(Way);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Out * Dice().FRandRange(500.f, 900.f) + Skyward(Dice().FRandRange(600.f, 1000.f));
			Strike(*S, W.Damage * Tuned(StepHit), W, Blow);
			if (Step == EStep::Away) return false;
			if (FSurfer* V = bFalls ? Who(Id) : nullptr) Crowd().KnockDown(*V, Blow.Kick * 0.6);
		}
		return true;
	}
};

static TWeaponAct<TLateAct<FDinosaurBootsAct>> DinosaurBoots(TEXT("MeteorLanding+"), TEXT("Meteors"));

static FTunePageMaker DinosaurBootsLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Meteor landing, Dinosaur Boots: steps"), TEXT(""), TEXT("MeteorLanding"), FDinosaurBootsAct::Steps, 1, 2, 14, 0);
	FTricks::Line(P, TEXT("Meteor landing, Dinosaur Boots: how fast they walk"), TEXT("times 7 m/s"), TEXT("MeteorLanding"), FDinosaurBootsAct::Pace, 0.1, 0.4, 3, 1);
	FTricks::Line(P, TEXT("Meteor landing, Dinosaur Boots: how far a step reaches"), TEXT("m"), TEXT("MeteorLanding"), FDinosaurBootsAct::StepWide, 0.2, 1, 8, 1);
	FTricks::Line(P, TEXT("Meteor landing, Dinosaur Boots: damage of a step"), TEXT("times the landing's"), TEXT("MeteorLanding"), FDinosaurBootsAct::StepHit, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Meteor landing, Dinosaur Boots: size"), TEXT("times"), TEXT("MeteorLanding"), FDinosaurBootsAct::Size, 0.05, 0.4, 2, 2);
}, FTricks::Shown);
