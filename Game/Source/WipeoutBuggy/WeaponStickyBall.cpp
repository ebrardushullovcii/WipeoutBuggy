#include "WeaponStage.h"
#include "WeaponTrick.h"

/**
 * Sticky Ball, the mini evolution of the beach ball. Somebody dropped him in bubblegum. He doesn't bounce any more, he rolls, and everybody he rolls over sticks to him.
 * When he's full he swells up, bursts, and they fly off in all directions.
 */
class FStickyBallAct : public FTrickAct
{
	enum class EStep : uint8 { Thrown, Roll, Full, Gone };
	struct FGuest { int32 Id = 0; FVector From; float In = 0; };
	struct FGum
	{
		FShot W;
		FVector From, At;
		EStep Step = EStep::Thrown;
		/** T counts the seconds of the step, Turned the turns he has rolled, and Power is the damage he has left. */
		float T = 0, Yaw = 0, Turned = 0, Power = 0, Radius = 200, Flight = 0.4f;
		int32 Target = 0;
		double First = 0;
		TArray<FGuest> Stuck;
		TArray<int32> Touched;
		FPropMemo Memo;
	};
	TArray<FGum> Gums;
	/** Damage of the shots since the last ball. */
	float Saved = 0;
	double NextGum = 0;

	/** From the art: the ball has a radius of 2 m, 14 places, and one turn takes 30 frames at 30 a second. */
	static constexpr float ArtRadius = 200.f;
	static constexpr int32 Places = 14;
	static inline const FLinearColor Bubblegum = FLinearColor(1.f, 0.35f, 0.6f);

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Balls"), 3.f);
	static inline FTrickNumber Every = FTrickNumber(TEXT("Every"), 2.4f);
	static inline FTrickNumber Pace = FTrickNumber(TEXT("Pace"), 12.6f);
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), Places);
	static inline FTrickNumber StuckFor = FTrickNumber(TEXT("StuckFor"), 3.8f);
	static inline FTrickNumber RollFor = FTrickNumber(TEXT("RollFor"), 7.f);
	/** How far the burst reaches, in metres, for a ball of 2 m. */
	static inline FTrickNumber Burst = FTrickNumber(TEXT("Burst"), 5.f);
	/** How much bigger he is than the ball of level 5. */
	static inline FTrickNumber Bigger = FTrickNumber(TEXT("Bigger"), 1.25f);
	/** A bounce at level 5 hits everybody below the ball. This is how many that is usually, so that a burst makes up for it. */
	static inline FTrickNumber Crowded = FTrickNumber(TEXT("Crowded"), 2.f);
	/** Shots that pile up for the next ball at most. */
	static inline FTrickNumber Queue = FTrickNumber(TEXT("Queue"), 3.f);

	virtual TArray<FName> Pieces() const override { return { "StickyBall", "GumBurst", "BlasterGum" }; }
	virtual void Clear() override { Gums.Reset(); Saved = 0; NextGum = 0; }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const float Worth = W.Damage * W.Count * FMath::Max(W.Bounces, 1) * Tuned(Crowded);
		Saved = FMath::Min(Saved + Worth, Worth * Tuned(Queue));
		if (Now() < NextGum || Gums.Num() >= FMath::RoundToInt(Tuned(Most))) return true;
		const FSurfer* S = Choose(List, 14, [this](const FSurfer& O) { return (float)Around(O.Flat(), 400.f); });
		FGum B;
		B.W = W; B.Power = Saved; B.Target = S ? S->Id : 0;
		B.From = B.At = PartPlace().TransformPosition(FVector(0, 0, 84));
		B.Radius = FMath::Min(FMath::Max(W.Radius, 40.f) * Arms->BallSize() * Tuned(Bigger) * W.Look, AArsenal::BallLargest * 100.f);
		B.Yaw = YawAlong(S ? S->Pos - B.At : Ahead());
		Say("BallThrow", B.At);
		Gums.Add(MoveTemp(B));
		Saved = 0.f; NextGum = Now() + Tuned(Every);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Gums.Num(); ++k)
		{
			FGum& B = Gums[k];
			B.T += Dt;
			B.Stuck.RemoveAll([this](const FGuest& G) { const FSurfer* S = Who(G.Id); return !S || S->Mood != ESurferMood::Held; });
			const float Speed = Tuned(Pace) * 100.f, Girth = 2.f * PI * B.Radius;
			if (B.Step == EStep::Thrown)
			{
				// Out of the pump and onto the ground in front of him
				const float A = FMath::Min(B.T / B.Flight, 1.f);
				FVector To = B.From + Toward(B.Yaw) * 500.;
				To.Z = Floor(FVector2f(To.X, To.Y), CarAt().Z) + B.Radius;
				B.At = FMath::Lerp(B.From, To, A) + Skyward(220.f * FMath::Sin(A * PI));
				if (A >= 1.f) { B.Step = EStep::Roll; B.T = 0.f; Fx().Foam(B.At - Skyward(B.Radius), 0.8f); }
			}
			else if (B.Step == EStep::Roll)
			{
				Steer(B, Dt);
				B.At += Toward(B.Yaw) * (Speed * Dt);
				B.At.Z = FMath::FInterpTo(float(B.At.Z), Floor(FVector2f(B.At.X, B.At.Y), B.At.Z - B.Radius) + B.Radius, Dt, 14.f);
				const float Was = B.Turned;
				B.Turned += Speed * Dt / Girth;
				if (const float D = FVector::DistSquared(B.At, CarAt()); D < Best) { Best = D; Closest = B.At; }
				const float Age = B.Stuck.IsEmpty() ? 0.f : float(Now() - B.First);
				const bool bWants = B.Stuck.Num() >= Fits() || Age >= FMath::Min(Tuned(StuckFor), LongestHold - 1.9f) || B.T >= Tuned(RollFor);
				// The swelling starts with his face in front, so he finishes the turn. A slow one doesn't get that long.
				if (bWants && (FMath::FloorToInt(Was) != FMath::FloorToInt(B.Turned) || Age >= LongestHold - 1.2f))
				{
					B.Step = EStep::Full; B.T = 0.f;
					Say("sticky_full", B.At);
				}
				else if (!bWants)
				{
					RollOver(k);
					if (!Gums.IsValidIndex(k)) return;
				}
			}
			else if (B.Step == EStep::Full && B.T >= ClipSeconds("StickyBall", "Sticky_Full"))
			{
				B.Step = EStep::Gone;
				Pop(k);
				if (!Gums.IsValidIndex(k)) return;
				continue;
			}
			Carry(B, Dt);
		}
		Gums.RemoveAll([](const FGum& B) { return B.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("sticky_loop", Closest);
	}

	virtual void Draw() override
	{
		for (FGum& B : Gums)
		{
			FName Clip; float Time;
			Moves(B, Clip, Time);
			Put("StickyBall", Place(B), Clip, Time, &B.Memo);
		}
		if (IsOn() && Car() && !AArsenal::bHideParts) Put("BlasterGum", OnPart());
	}

private:
	int32 Fits() const { return FMath::Clamp(FMath::RoundToInt(Tuned(Room)), 1, Places); }
	FTransform Place(const FGum& B) const
	{
		const float Grow = B.Step == EStep::Thrown ? 0.15f + 0.85f * Eased(B.T / B.Flight) : 1.f;
		// Everybody who sticks to him makes him look fatter.
		const float Fat = 1.f + FMath::Min(0.03f * FWeaponStage::Light() * B.Stuck.Num(), 0.5f);
		return FTransform(FPropArt::Facing(B.Yaw), B.At + Skyward(B.Radius * (Fat - 1.f)), FVector(B.Radius / ArtRadius * Grow * Fat));
	}
	void Moves(const FGum& B, FName& Clip, float& Time) const
	{
		if (B.Step == EStep::Full) { Clip = "Sticky_Full"; Time = B.T; return; }
		Clip = "Sticky_Roll"; Time = FMath::Frac(B.Turned) * ClipSeconds("StickyBall", "Sticky_Roll");
	}

	/** To where the most people are who can still stick. */
	void Steer(FGum& B, float Dt) const
	{
		const FSurfer* S = Who(B.Target);
		if (!S || S->Mood == ESurferMood::Held || B.Touched.Contains(S->Id))
		{
			const FVector2f Here(B.At.X, B.At.Y);
			TArray<FSurfer*> List = Near(Here, 2000.f, B.W);
			List.RemoveAll([&B](const FSurfer* O) { return O->Mood == ESurferMood::Held || B.Touched.Contains(O->Id); });
			S = Choose(List, 12, [&](const FSurfer& O)
			{
				const float Turn = FMath::Abs(FMath::FindDeltaAngleDegrees(B.Yaw, YawAlong(O.Pos - B.At)));
				return (float)Around(O.Flat(), 350.f) + (CanGrab(O) ? 3.f : 0.f) - Turn / 40.f - FVector2f::Distance(O.Flat(), Here) / 500.f;
			});
			B.Target = S ? S->Id : 0;
		}
		if (S) B.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(B.Yaw, YawAlong(S->Pos - B.At)), -220.f * Dt, 220.f * Dt);
	}

	/** Whoever is under him sticks. Bosses and vans are too heavy, and whoever is still resting only gets rolled over. */
	void RollOver(int32 k)
	{
		FGum& B = Gums[k];
		const FVector Low = B.At - Skyward(B.Radius);
		const FShot W = B.W;
		const float Bite = FMath::Min(W.Damage, B.Power * 0.1f);
		for (FSurfer* S : Near(Low, B.Radius * 0.85f, W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || B.Touched.Contains(S->Id) || B.Stuck.Num() >= Fits()) continue;
			B.Touched.Add(S->Id);
			B.Power -= Bite;
			++Arms->BallHits; // he grows with every hit, as he always did
			const FVector From = S->Pos;
			if (Grab(*S, LongestHold, ESurferClip::Bubble))
			{
				if (B.Stuck.IsEmpty()) B.First = Now();
				FGuest G; G.Id = S->Id; G.From = From;
				B.Stuck.Add(G);
				Say("sticky_stick", From);
				Wound(*S, Bite, W);
			}
			else
			{
				FBlow Blow; Blow.bAlone = true; Blow.Kick = Toward(B.Yaw) * 400. + Skyward(500);
				Strike(*S, Bite, W, Blow);
			}
			if (!Gums.IsValidIndex(k)) return;
		}
	}

	/** Everybody has a place on the ball and goes round with it. */
	void Carry(FGum& B, float Dt) const
	{
		static const FName Bones[Places] = { "stick_01", "stick_02", "stick_03", "stick_04", "stick_05", "stick_06", "stick_07", "stick_08", "stick_09", "stick_10", "stick_11", "stick_12", "stick_13", "stick_14" };
		FName Clip; float Time;
		Moves(B, Clip, Time);
		const FTransform Ball = Place(B);
		const float Low = Floor(FVector2f(B.At.X, B.At.Y), B.At.Z - B.Radius);
		for (int32 i = 0; i < FMath::Min(B.Stuck.Num(), Places); ++i)
		{
			FGuest& G = B.Stuck[i];
			FSurfer* S = Who(G.Id);
			if (!S) continue;
			G.In += Dt;
			const FVector Skin = Ball.TransformPosition(Spot("StickyBall", Bones[i], Clip, Time).GetLocation());
			const FVector Out = (Skin - B.At).GetSafeNormal();
			// The clip turns around the middle of the body, and the crowd adds that height by itself.
			FVector To = Skin + Out * (60. * S->Size) - Skyward(85.f * S->Size);
			To.Z = FMath::Max(To.Z, Low - 40.);
			S->Pos = FMath::Lerp(G.From, To, Eased(G.In / 0.15f));
			S->Yaw = YawAlong(Out);
		}
	}

	/** Everybody flies off, and whoever stands close gets a surfer in the face. */
	void Pop(int32 k)
	{
		const FGum B = Gums[k];
		const float Size = B.Radius / ArtRadius;
		const FVector Low(B.At.X, B.At.Y, Floor(FVector2f(B.At.X, B.At.Y), B.At.Z - B.Radius));
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		Show("GumBurst", "Gum_Burst", FTransform(FPropArt::Facing(YawAlong(Eye - Low)), Low, FVector(Size)), ClipSeconds("GumBurst", "Gum_Burst"), 0.1f);
		Say("sticky_burst", B.At);
		Fx().Burst(B.At, 14, 1.2f, Bubblegum, FLinearColor::White, 0.4f);
		Shake(B.At, 0.35f);
		if (FWeaponStage::Light() > 0.f)
		{
			Fx().Ring(Low + Skyward(10), Tuned(Burst) * 100.f * Size, Bubblegum, 0.5f); // so far the burst reaches
			Fx().Burst(B.At, 10, 2.2f, Bubblegum, FLinearColor(1.f, 0.75f, 0.85f), 0.5f, 700.f);
		}
		TArray<int32> Hit;
		for (const FGuest& G : B.Stuck) Hit.Add(G.Id);
		for (const FSurfer* S : Near(Low, Tuned(Burst) * 100.f * Size, B.W)) if (!S->bDead && S->Mood != ESurferMood::Held) Hit.Add(S->Id);
		const float Each = B.Power / FMath::Max(Hit.Num(), 1);
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FVector Out = (S->Pos - B.At).GetSafeNormal2D();
			if (Out.IsNearlyZero()) Out = Toward(Dice().FRandRange(0.f, 360.f));
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = Out * Dice().FRandRange(550.f, 900.f) + Skyward(Dice().FRandRange(500.f, 800.f));
			if (S->Mood == ESurferMood::Held) Release(*S, Blow.Kick);
			Strike(*S, Each, B.W, Blow);
			if (!Gums.IsValidIndex(k)) return;
			if (FSurfer* V = Who(Id)) V->AngryUntil = 0;
		}
	}
};

static TWeaponAct<TLateAct<FStickyBallAct>> StickyBall(TEXT("BeachBall+"), TEXT("Beach balls"));

static FTunePageMaker StickyBallLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: balls at once"), TEXT(""), TEXT("BeachBall"), FStickyBallAct::Most, 1, 1, 6, 0);
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: how fast he rolls"), TEXT("m/s"), TEXT("BeachBall"), FStickyBallAct::Pace, 1, 4, 30, 1);
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: bursts with this many surfers"), TEXT(""), TEXT("BeachBall"), FStickyBallAct::Room, 1, 1, 14, 0);
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: or this long after the first"), TEXT("s"), TEXT("BeachBall"), FStickyBallAct::StuckFor, 0.2, 1, 4, 1);
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: how far the burst reaches"), TEXT("m"), TEXT("BeachBall"), FStickyBallAct::Burst, 0.5, 2, 12, 1);
	FTricks::Line(P, TEXT("Beach ball, Sticky Ball: size"), TEXT("times level 5"), TEXT("BeachBall"), FStickyBallAct::Bigger, 0.05, 0.6, 2.5, 2);
}, FTricks::Shown);
