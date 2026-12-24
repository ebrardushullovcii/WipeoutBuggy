#include "WeaponClear.h"
#include "WeaponTrick.h"

/**
 * Grabby Water, the mini evolution of the personal wave. The wave has had enough of pushing: beside the car it rises into two giant hands,
 * which reach out behind the surfers and rake them into a dizzy heap. The wave itself still rolls out as before.
 */
class FGrabbyWaterAct : public FTrickAct
{
	enum class EStep : uint8 { Away, Rise, Ready, Grab, Sink };
	struct FSitter { int32 Id = 0; FVector From, To; float T = 0, Yaw = 0; bool bRing = false; FPropMemo Memo; };
	TArray<FSitter> Heap;
	FShot Last;
	EStep Step = EStep::Away;
	/** T counts the seconds of the step, at the clip's speed. */
	float T = 0, Yaw = 0, Rate = 1;
	double Fired = -100;
	bool bWants = false, bClosed = false, bThere = false;
	FVector At = FVector::ZeroVector;
	FPropMemo Memo;

	/** From the art, at 30 a second: the hands turn while they swing up until frame 13, lie on the ground from frame 22, meet on frame 27, have pulled the heap in by frame 48 and let go on frame 66. */
	static constexpr float Aimed = 12 / 30.f, Down = 21 / 30.f, Meets = 26 / 30.f, Pulled = 47 / 30.f, LetGo = 65 / 30.f;
	/** The seconds they need to come out of the ground or go back into it, and how tall they are, in cm. */
	static constexpr float Swings = 8 / 30.f, Deep = 420.f;
	/** Where the heap ends up, ahead of the car, and the 15 places in it, in cm. They are from the art's own picture. */
	static constexpr float HeapAhead = 640.f;
	static constexpr int32 Seats = 15;

public:
	static inline FTrickNumber GrabAhead = FTrickNumber(TEXT("GrabAhead"), 10.f);
	static inline FTrickNumber GrabWide = FTrickNumber(TEXT("GrabWide"), 4.5f);
	static inline FTrickNumber HoldFor = FTrickNumber(TEXT("HoldFor"), 4.5f);
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), Seats);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);
	/** The wave still does its damage, so the hands only add this share of it. */
	static inline FTrickNumber GrabHit = FTrickNumber(TEXT("GrabHit"), 0.5f);

	virtual TArray<FName> Pieces() const override { return { "GrabbyWater", "DizzyRing" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Heap.Reset(); Step = EStep::Away; T = 0; bWants = false; bThere = false; Fired = -100; }

	/** Comes with every wave. A grab that is still going on finishes first. */
	virtual bool Fire(const FShot& W) override
	{
		// If waves come faster than a grab lasts, the hands hurry.
		const float Gap = float(Now() - Fired);
		Rate = FMath::Clamp(ClipSeconds("GrabbyWater", "Hands_Grab") / FMath::Clamp(Gap - 0.05f, 0.5f, 10.f), 1.f, 2.f);
		Fired = Now(); Last = W; bWants = true;
		return true;
	}

	virtual void Move(float Dt) override
	{
		const bool bOut = IsOn() && Car() && !Airborne();
		T += Dt * (Step == EStep::Grab ? Rate : 1.f);
		const float Heading = YawAlong(Ahead());
		if (Step != EStep::Grab || T < Down || T > LetGo)
		{
			// Beside the car. While they lie on the ground they stay where they are, or the heap would slide along with the car.
			FVector To = CarAt();
			To.Z = Floor(CarFlat(), To.Z);
			const bool bBack = Step == EStep::Grab && T > LetGo;
			At = bBack ? FMath::VInterpTo(At, To, Dt, 9.f) : To;
			bThere = true;
			if (Step != EStep::Grab) Yaw = Heading;
			else if (bBack) Yaw += FMath::FindDeltaAngleDegrees(Yaw, Heading) * FMath::Min(Dt * 9.f, 1.f);
		}
		switch (Step)
		{
		case EStep::Away: if (bOut) { Next(EStep::Rise); if (!FClearFight::Rests()) Say("grabby_rises", At); } break;
		case EStep::Rise: if (T >= ClipSeconds("GrabbyWater", "Hands_Rise")) Next(EStep::Ready); break;
		case EStep::Ready:
			if (!bOut) { Next(EStep::Sink); if (!FClearFight::Rests()) Say("grabby_sinks", At); break; }
			if (!bWants) break;
			bWants = false; bClosed = false;
			Aim = Thickest(Heading);
			if (Aim < 1000.f) { Next(EStep::Grab); Say("grabby_grabs", At, 1.f, Rate); } // nobody within reach of the hands: the wave is enough
			break;
		case EStep::Grab:
			if (T < Aimed) Yaw += FMath::FindDeltaAngleDegrees(Yaw, Aim) * FMath::Min(Dt * Rate * 12.f, 1.f);
			if (T >= Meets && !bClosed)
			{
				bClosed = true;
				Close();
				if (Step != EStep::Grab) return; // that hit ended the round
			}
			if (T >= ClipSeconds("GrabbyWater", "Hands_Grab")) Next(EStep::Ready);
			break;
		case EStep::Sink: if (T >= ClipSeconds("GrabbyWater", "Hands_Sink")) Next(EStep::Away); break;
		}

		for (FSitter& G : Heap)
		{
			G.T += Dt;
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) { G.Id = 0; continue; }
			if (G.T >= FMath::Min(Tuned(HoldFor), LongestHold - 0.2f)) { Release(*S, Skyward(120)); S->AngryUntil = 0; G.Id = 0; continue; }
			S->Pos = FMath::Lerp(G.From, G.To, Eased(G.T * Rate / (Pulled - Meets)));
			S->Yaw = G.Yaw + 12.f * FMath::Sin(Clock() * 2.4f + G.Yaw);
		}
		Heap.RemoveAll([](const FSitter& G) { return !G.Id; });
	}

	virtual void Draw() override
	{
		if (Step != EStep::Away && bThere)
		{
			static const FName Clips[] = { "Hands_Rise", "Hands_Rise", "Hands_Ready", "Hands_Grab", "Hands_Sink" };
			const FName Clip = Clips[(int32)Step];
			const float Time = Step == EStep::Ready ? FMath::Fmod(T, ClipSeconds("GrabbyWater", Clip)) : T;
			// They come up to grab, and then go back into the ground. Between two waves they'd only stand beside the car, and nobody would know what for.
			const bool bRests = FClearFight::Rests();
			const float Out = !bRests ? 1.f : Step == EStep::Grab ? FMath::Min(Eased(T / Swings), 1.f - Eased((T - LetGo) / Swings)) : 0.f;
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, bRests);
			// Whoever stands beside the car is grabbed across it. Then the driver has to see through.
			const bool bAcross = bRests && FMath::Abs(FMath::FindDeltaAngleDegrees(YawAlong(Ahead()), Yaw)) > 35.f;
			if (Out > 0.f) Put("GrabbyWater", FTransform(OnSlope(At, Yaw), At - Skyward((1.f - Out) * Deep * Big()), FVector(Big())), Clip, Time, &Memo, bAcross ? 0.45f : 1.f);
		}
		for (FSitter& G : Heap)
		{
			const FSurfer* S = G.bRing && G.T > 0.7f ? Who(G.Id) : nullptr;
			if (S) Put("DizzyRing", FTransform(FQuat::Identity, S->Pos + Skyward(162.f * S->Size), FVector(S->Size)), "Dizzy_Loop", FMath::Fmod(G.T, ClipSeconds("DizzyRing", "Dizzy_Loop")), &G.Memo);
		}
	}

private:
	/** The way the hands are going to grab, as a yaw. More than 1000 is nowhere. */
	float Aim = 0;
	void Next(EStep To) { Step = To; T = 0.f; }
	/** The hands are fitted to the car, so level 1 only makes them a bit smaller. */
	float Big() const { return FMath::Lerp(0.85f, 1.f, FMath::Clamp(Last.Look, 0.f, 1.f)) * Tuned(Size); }

	/** Everybody who fits between the hands if they grab that way. */
	FVector Between(float Way) const { return At + Toward(Way) * (Tuned(GrabAhead) * 100.f * Big()); }

	/** Straight ahead, or wherever the most people will be when the hands meet. The car still rolls on until they lie on the ground. */
	float Thickest(float Heading) const
	{
		const FVector Root = At + Car()->GetState().Velocity * (Down / Rate);
		const float Far = Tuned(GrabAhead) * 100.f * Big(), Wide = Tuned(GrabWide) * 100.f * Big();
		TArray<FVector> Spots;
		TArray<int32> Worth;
		for (const FSurfer* S : Near(FVector2f(Root.X, Root.Y), Far + Wide + 600.f, Last))
		{
			Spots.Add(Lead(*S, Meets / Rate));
			Worth.Add(CanGrab(*S) ? 2 : 1);
		}
		int32 Top = 0; float Out = 1e6f;
		for (int32 i = 0; i < 24; ++i)
		{
			const float Way = Heading + 15.f * (i % 2 ? -(i + 1) / 2 : i / 2); // from ahead to behind, so ahead wins if it's the same
			const FVector Mid = Root + Toward(Way) * Far;
			int32 N = 0;
			for (int32 k = 0; k < Spots.Num(); ++k) if (FVector::DistSquared2D(Spots[k], Mid) < FMath::Square(Wide)) N += Worth[k];
			if (N > Top) { Top = N; Out = Way; }
		}
		return Out;
	}

	void Close()
	{
		static const FVector Places[Seats] = { FVector(-45, -60, 0), FVector(65, -70, 0), FVector(-150, -70, 0), FVector(170, -60, 0), FVector(-260, -40, 0), FVector(270, -30, 0), FVector(-95, 0, 60), FVector(15, 5, 70), FVector(120, 5, 60), FVector(-200, 30, 30), FVector(210, 40, 30), FVector(-25, 70, 140), FVector(85, 75, 115), FVector(-135, 70, 110), FVector(15, 50, 215) };
		const FVector Where = Between(Yaw), Root = At;
		const FShot W = Last;
		const float Way = Yaw, Wide = Tuned(GrabWide) * 100.f * Big();
		const FTransform Mine(FPropArt::Facing(Way), Root, FVector(Big()));
		TArray<FSurfer*> List = Near(Where, Wide, W);
		List.Sort([&Where](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared2D(A.Pos, Where) < FVector::DistSquared2D(B.Pos, Where); });
		Fx().Foam(Where, 1.8f);
		Shake(Where, 0.25f);
		int32 In = 0;
		for (FSurfer* S : List)
		{
			if (S->bDead || S->Mood == ESurferMood::Held) continue;
			const FVector From = S->Pos;
			const int32 Id = S->Id;
			// Hold first: a hit that stops them would be a reason not to be caught.
			if (In < FMath::Min(FMath::RoundToInt(Tuned(Room)), Seats) && Grab(*S, LongestHold, ESurferClip::Dazed))
			{
				FSitter G;
				G.Id = Id; G.From = From; G.bRing = In % 3 == 0; G.Yaw = Dice().FRandRange(0.f, 360.f);
				G.To = Mine.TransformPosition(FVector(0, HeapAhead, 0) + Places[In]);
				G.To.Z = Floor(FVector2f(G.To.X, G.To.Y), Root.Z) + Places[In].Z;
				if (In == 0 || In == 6) Say("grabby_dizzy", G.To);
				Heap.Add(MoveTemp(G));
				++In;
				Wound(*S, W.Damage * Tuned(GrabHit), W);
			}
			else Strike(*S, W.Damage * Tuned(GrabHit), W);
			if (Step != EStep::Grab) return;
		}
	}
};

static TWeaponAct<TLateAct<FGrabbyWaterAct>> GrabbyWater(TEXT("PersonalWave+"), TEXT("Waves"));

static FTunePageMaker GrabbyWaterLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Personal wave, Grabby Water: how far it grabs"), TEXT("m"), TEXT("PersonalWave"), FGrabbyWaterAct::GrabAhead, 0.5, 6, 14, 1);
	FTricks::Line(P, TEXT("Personal wave, Grabby Water: how wide"), TEXT("m"), TEXT("PersonalWave"), FGrabbyWaterAct::GrabWide, 0.5, 2, 9, 1);
	FTricks::Line(P, TEXT("Personal wave, Grabby Water: surfers in the heap"), TEXT(""), TEXT("PersonalWave"), FGrabbyWaterAct::Room, 1, 1, 15, 0);
	FTricks::Line(P, TEXT("Personal wave, Grabby Water: they sit there for"), TEXT("s"), TEXT("PersonalWave"), FGrabbyWaterAct::HoldFor, 0.5, 1, 5.5, 1);
	FTricks::Line(P, TEXT("Personal wave, Grabby Water: size of the hands"), TEXT("times"), TEXT("PersonalWave"), FGrabbyWaterAct::Size, 0.05, 0.6, 1.3, 2);
}, FTricks::Shown);
