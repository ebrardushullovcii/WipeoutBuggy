#include "FxField.h"
#include "WeaponWobblyTower.h"

/**
 * Crab crew: a racing driver's pit crew that takes every ankle for a wheel nut. They jump out of the toolbox, run sideways to whoever attacks a tower,
 * pinch, hold on for as long as the surfer hops, and cheer. From level 5 on the king comes along, crowned with a wheel nut.
 */
class FCrabAct : public FWeaponAct
{
	enum class EStep : uint8 { Run, Pinch, Cheer, Gone };
	/** One crab. T counts the seconds of its current step, and below 0 it is still in the toolbox. */
	struct FCrab
	{
		FShot W;
		FVector From, At, To;
		int32 Target = 0;
		EStep Step = EStep::Run;
		float T = 0, Yaw = 0, Way = 1;
		bool bKing = false, bHurts = true, bSeen = true, bBit = false;
		FPropMemo Memo;
	};
	TArray<FCrab> Crabs;
	static constexpr int32 MostSeen = 24;
	/** cm per second. From the art: the first crab leaves the toolbox on frame 4, claws snap shut on frame 7, at 24 a second. */
	static constexpr float Pace = 1700.f, Starts = 3 / 24.f, Snaps = 6 / 24.f;
	/** The art is a real crab's size. Twice that can be seen from behind the car. */
	static constexpr float Big = 2.f;

public:
	virtual TArray<FName> Pieces() const override { return { "Crab", "CrabKing" }; }
	virtual FPartClips Part() const override { return { TEXT("Toolbox_Peek"), TEXT("Toolbox_Out"), 1.f }; }
	virtual void Clear() override { Crabs.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> All = Near(CarFlat(), W.Reach, W);
		if (All.IsEmpty() && !Always()) return false;
		int32 Out = 0;
		for (const FCrab& B : Crabs) Out += B.bSeen;
		const FVector Box = Toolbox();
		TArray<FSurfer*> List;
		const auto Send = [&](const FSurfer* S, int32 Turn, bool bKing, bool bHurts)
		{
			FCrab B;
			B.W = W; B.Target = S ? S->Id : 0; B.bKing = bKing; B.bHurts = bHurts; B.bSeen = Out++ < MostSeen;
			B.From = B.At = Box; B.T = -Starts - 0.05f * Turn;
			B.To = S ? S->Pos : CarAt() + Toward(Dice().FRandRange(0.f, 360.f)) * W.Reach * 0.5f;
			B.Way = WayTo(B); B.Yaw = YawAlong(B.To - Box) + 90.f;
			Crabs.Add(MoveTemp(B));
		};
		for (int32 i = 0; i < W.Count; ++i)
		{
			// Their taste: whoever attacks a tower, then whoever is closest. Everybody gets one before anybody gets two.
			if (List.IsEmpty()) List = All;
			FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return (O.Mood == ESurferMood::HitTower ? 1e6f : 0.f) - FVector2f::Distance(O.Flat(), CarFlat()); });
			if (S) List.RemoveSingleSwap(S);
			// The king pinches for the first crab, who only holds his spanner. So there is one more to see, but not one more hit.
			const bool bRoyal = !i && W.L->Level >= 5;
			if (bRoyal) Send(S, i, true, true);
			Send(S, i, false, !bRoyal);
		}
		Say("crab_out", Box);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Crabs.Num(); ++k)
		{
			FCrab& B = Crabs[k];
			B.T += Dt;
			const float Size = Big * B.W.Look;
			FSurfer* S = Who(B.Target);
			if (B.Step == EStep::Run)
			{
				if (B.T < 0.f) { B.From = B.At = Toolbox(); continue; }
				if (B.Target && !S)
				{
					// Somebody else was quicker. On to the next one close by.
					const FVector2f Here(B.At.X, B.At.Y);
					S = Choose(Near(Here, 900.f, B.W), 400, [&Here](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), Here); });
					if (!S) { Next(B, EStep::Cheer); continue; }
					B.Target = S->Id; B.From = B.At; B.To = S->Pos; B.T = 0.f; B.Way = WayTo(B);
				}
				if (S) B.To = S->Pos + (B.From - S->Pos).GetSafeNormal2D() * 45.f * Size;
				const float A = FMath::Min(B.T / B.Way, 1.f), Jump = FMath::Min(B.T / 0.3f, 1.f);
				const FVector Was = B.At;
				B.At = FMath::Lerp(B.From, B.To, A);
				B.At.Z = FMath::Lerp(float(B.From.Z), Floor(FVector2f(B.At.X, B.At.Y), B.To.Z), Jump * Jump) + 70.f * FMath::Sin(Jump * PI);
				// Sideways, because crabs do: the side leads the way, not the face.
				if (const FVector D = B.At - Was; D.SizeSquared2D() > 1.) B.Yaw = YawAlong(D) + 90.f;
				if (const float D = FVector::DistSquared(B.At, CarAt()); D < Best) { Best = D; Closest = B.At; }
				if (A >= 1.f) Next(B, S ? EStep::Pinch : EStep::Cheer);
			}
			else if (B.Step == EStep::Pinch)
			{
				if (!S) { Next(B, EStep::Cheer); continue; }
				const FVector Side = (B.At - S->Pos).GetSafeNormal2D();
				B.At = S->Pos + Side * 45.f * Size;
				B.At.Z = Floor(FVector2f(B.At.X, B.At.Y), S->Pos.Z);
				B.Yaw = YawAlong(-Side);
				if (B.T >= Snaps + B.W.L->StopSeconds) { Next(B, EStep::Cheer); continue; }
				if (B.T < Snaps || B.bBit) continue;
				B.bBit = true;
				if (B.bSeen) Say(B.bKing ? FName("crab_king") : FName("crab_pinch"), B.At);
				if (!B.bHurts) continue;
				const FShot W = B.W; const int32 Id = S->Id; const double Stood = S->StopUntil;
				FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = -Side * 200. + Skyward(Dice().FRandRange(750.f, 1050.f));
				Strike(*S, W.Damage, W, Blow);
				// Hopping on one leg, but only if it was the crab that stopped them.
				if (FSurfer* V = Who(Id); V && V->StopUntil > Stood) V->StopClip = ESurferClip::HotFeet;
				if (!Crabs.IsValidIndex(k)) return;
			}
			else if (B.T >= CheerTime)
			{
				if (B.bSeen) Fx().Puff(B.At + Skyward(10), 40.f * Size, Sand, 0.4f, 0.5f);
				B.Step = EStep::Gone; // dug into the sand
			}
		}
		Crabs.RemoveAll([](const FCrab& B) { return B.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("crab_run_loop", Closest);
	}

	virtual void Draw() override
	{
		for (int32 i = 0; i < Crabs.Num(); ++i)
		{
			FCrab& B = Crabs[i];
			if (!B.bSeen || B.T < 0.f) continue;
			float Grow = 1.f, Time = B.T;
			FName Clip = B.bKing ? "King_Cheer" : "Crab_Cheer";
			const FName Piece = B.bKing ? "CrabKing" : "Crab";
			if (B.Step == EStep::Run)
			{
				Clip = B.bKing ? "King_Run" : "Crab_Run";
				Time = FMath::Fmod(Clock() * 1.6f + i * 0.07f, ClipSeconds(Piece, Clip));
				Grow = FMath::Min(0.4f + B.T * 3.f, 1.f);
			}
			else if (B.Step == EStep::Pinch)
			{
				const FName Bite = B.bKing ? "King_Pinch" : "Crab_Pinch";
				const float Long = ClipSeconds(Piece, Bite);
				Clip = Bite;
				if (B.T > Long) { Clip = B.bKing ? "King_Hold" : "Crab_Hold"; Time = B.T - Long; }
			}
			else Grow = FMath::Clamp((CheerTime - B.T) * 4.f, 0.05f, 1.f);
			Put(Piece, FTransform(FPropArt::Facing(B.Yaw), B.At, FVector(Big * B.W.Look * Grow)), Clip, Time, &B.Memo);
		}
	}

private:
	static constexpr float CheerTime = 1.1f;
	static inline const FLinearColor Sand = FLinearColor(0.85f, 0.68f, 0.42f);
	static void Next(FCrab& B, EStep Step) { B.Step = Step; B.T = 0.f; }
	FVector Toolbox() const { return PartPlace().TransformPosition(FVector(0, 0, 55)); }
	/** Seconds from where it starts to where it wants to go. */
	static float WayTo(const FCrab& B) { return 0.25f + float(FVector::Dist2D(B.From, B.To)) / Pace; }
};

static TWeaponAct<TEvolvingAct<FCrabAct, FWobblyTowerAct>> CrabWeapon(TEXT("CrabCrew"), TEXT("Crabs"));

static FTunePageMaker WobblyTowerLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: towers at once"), TEXT(""), TEXT("CrabCrew"), FWobblyTowerAct::Most, 1, 1, 9, 0);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: a new one every"), TEXT("s"), TEXT("CrabCrew"), FWobblyTowerAct::Every, 0.2, 0.4, 10, 1);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: how fast it runs"), TEXT("m/s"), TEXT("CrabCrew"), FWobblyTowerAct::Pace, 1, 2, 20, 0);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: falls over after"), TEXT("s"), TEXT("CrabCrew"), FWobblyTowerAct::FallAfter, 0.5, 0.5, 10, 1);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: or with this many surfers ahead"), TEXT(""), TEXT("CrabCrew"), FWobblyTowerAct::FallOn, 1, 1, 15, 0);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: width that gets hit"), TEXT("m"), TEXT("CrabCrew"), FWobblyTowerAct::Wide, 0.5, 1, 18, 1);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: height"), TEXT("crabs"), TEXT("CrabCrew"), FWobblyTowerAct::Crabs, 1, 4, 27, 0);
	FTricks::Line(P, TEXT("Crabs, Wobbly Tower: one fall takes at most this share of a boss's health (0 = no limit)"), TEXT(""), TEXT("CrabCrew"), FWobblyTowerAct::BossFall, 0.01, 0, 1, 2);
}, FTricks::Shown);
