#include "FxField.h"
#include "RoundGame.h"
#include "WeaponCarPart.h"
#include "WeaponStage.h"

/**
 * Conga Line, the mini evolution of the disco ball. The armadillo is the bandleader now. Everybody around you gets in line and dances after your car: one, two, three, KICK.
 * While they dance they don't attack anybody. You choose where they go, and on the way more of them join in. When the music stops they are dizzy for a second.
 */
class FCongaAct : public FCarPartAct
{
	struct FDancer { int32 Id = 0; double Born = 0; FVector At; float Yaw = 0; bool bHeavy = false; FPropMemo Plume; };
	/** Front of the line first. */
	TArray<FDancer> Line;
	FShot LineShot;
	/** Where the car drove, newest last, one point about every 40 cm. */
	TArray<FVector> Trail;
	/** Seconds of this dance, or below 0. Off: how long it's over. */
	float DanceT = -1.f, Off = 100.f;
	int32 Kicks = 0;
	double NextJoin = 0;
	/** The giant bandleader ahead of the car. */
	float StageYaw = 0.f, StageZ = 0.f;
	FPropMemo Leader, Giant, Stage, Drum;

	/** From the art: eight beats in 4 seconds, with a kick on the fourth and the eighth. The sound is a third faster. */
	static constexpr float ClipLong = 4.f, Tempo = 4.f / 3.f;
	static constexpr float BetweenSurfers = 70.f, AroundHeavy = 105.f, DrumHigh = 58.f;
	static constexpr float GiantSize = 4.f, GiantHigh = 340.f, StageTop = 95.4f;
	static constexpr float Dizzy = 1.f;
	static constexpr ESurferClip Dances = WeaponClips::Conga<ESurferClip>(), Leads = WeaponClips::CongaFirst<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber LineSeconds = FTrickNumber(TEXT("LineSeconds"), 10.f); // the whole line. Nobody dances for more than 6, then somebody else has to take his place
	static inline FTrickNumber Most = FTrickNumber(TEXT("Most"), 20.f);
	static inline FTrickNumber JoinReach = FTrickNumber(TEXT("JoinReach"), 0.5f); // who gets in line on the way, as a share of Reach
	static inline FTrickNumber KickDamage = FTrickNumber(TEXT("KickDamage"), 0.25f); // everybody in line with every kick, as a share of Damage
	static inline FTrickNumber KickReach = FTrickNumber(TEXT("KickReach"), 2.f); // m, whoever stands beside the line gets kicked too
	static inline FTrickNumber Aside = FTrickNumber(TEXT("Aside"), 2.4f); // m to the left of the car's way, or the line would be in front of the camera
	static inline FTrickNumber GiantAhead = FTrickNumber(TEXT("GiantAhead"), 25.f); // m
	/** From the F1 menu. */
	static inline bool bStopNow = false;

	virtual TArray<FName> Pieces() const override { return { "Bandleader", "CongaDrum", "CongaDrum_RoofArms", "CongaDrum_BumperArms", "CongaPlume", "CongaStage" }; }
	virtual bool OwnPart() const override { return true; }
	virtual void Clear() override { Line.Reset(); Trail.Reset(); DanceT = -1.f; Off = 100.f; Kicks = 0; NextJoin = 0; bStopNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		if (DanceT >= 0.f || !Car() || Off < 1.f) return false;
		LineShot = W;
		Invite(W.Reach);
		if (Line.IsEmpty() && !Always())
		{
			// Bosses and flyers can hear the beat but can never join the line.
			if (!FTricks::bCongaSolo) return false;
			TArray<int32> Listeners;
			for (const FSurfer* S : Near(CarAt(), W.Reach, W))
				if (S->Info->bBoss || Crowd().InAir(*S)) Listeners.Add(S->Id);
			if (Listeners.IsEmpty()) return false;
			Fx().Ring(CarAt(), W.Reach, Pinky, 0.5f);
			for (const int32 Id : Listeners) if (FSurfer* S = Who(Id)) Wound(*S, W.Damage, W);
			return true;
		}
		DanceT = 0.f; Kicks = 0;
		StageYaw = YawAlong(Ahead());
		StageZ = Floor(CarFlat(), CarAt().Z);
		Say("conga_arrives", CarAt());
		Fx().Ring(CarAt(), W.Reach, Pinky, 0.5f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) Off = 0.f; // he drops onto his drum
		Remember();
		if (DanceT < 0.f) { Off += Dt; bStopNow = false; return; }
		DanceT += Dt;
		if (bStopNow || !IsOn() || !Car() || DanceT > Tuned(LineSeconds) || (Line.IsEmpty() && DanceT > 2.f)) { Stop(); return; }

		Hum("conga_loop", CarAt());
		if (Now() >= NextJoin) { NextJoin = Now() + 0.3; Invite(LineShot.Reach * Tuned(JoinReach)); }
		Dance(Dt);

		// The giant keeps his distance and swings around late when you turn.
		StageYaw += FMath::FindDeltaAngleDegrees(StageYaw, YawAlong(Ahead())) * (1.f - FMath::Exp(-2.5f * Dt));
		const FVector P = CarAt() + Toward(StageYaw) * (Tuned(GiantAhead) * 100.f);
		StageZ = FMath::FInterpTo(StageZ, FMath::Max(Floor(FVector2f(P.X, P.Y), CarAt().Z), float(CarAt().Z) - 300.f), Dt, 2.f);

		if (const int32 Kick = FMath::FloorToInt(DanceT * Tempo / (ClipLong * 0.5f)); Kick > Kicks) { Kicks = Kick; KickNow(); }
	}

	virtual void Draw() override
	{
		if (!Car()) return;
		const float Leaving = ClipSeconds("Bandleader", "Bandleader_Leave"), Arriving = ClipSeconds("Bandleader", "Bandleader_Arrive");
		const bool bOn = DanceT >= 0.f;
		if (PartShown())
		{
			const FTransform At = PartNow();
			Put("CongaDrum", At, NAME_None, 0.f, &Drum);
			// Some places need a bracket.
			const FVector Where = BodyNow().InverseTransformPosition(At.GetLocation());
			if (FMath::Abs(Where.X) > 60.) Put("CongaDrum_RoofArms", At); else if (Where.Y > 200.) Put("CongaDrum_BumperArms", At);
			const FTransform Feet = FTransform(FVector(0, 0, DrumHigh)) * At;
			// The small one shoots up and comes down again as a giant. After the dance it's the other way round.
			if (bOn) { if (DanceT < Leaving) Put("Bandleader", Feet, "Bandleader_Leave", DanceT, &Leader); }
			else if (Off < Arriving) Put("Bandleader", Feet, "Bandleader_Arrive", Off, &Leader);
			else Put("Bandleader", Feet, "Bandleader_Conga", Clock(), &Leader);
		}
		if (bOn || Off < 1.5f)
		{
			const float Up = bOn ? 700.f * (1.f - Eased(DanceT / 0.8f)) : 1800.f * Eased(Off / 1.5f);
			const FVector Ahead3 = CarAt() + Toward(StageYaw) * (Tuned(GiantAhead) * 100.f);
			const FVector P(Ahead3.X, Ahead3.Y, StageZ + GiantHigh + 20.f * FMath::Sin(Clock() * 1.7f) + Up);
			const FQuat Turn = FPropArt::Facing(StageYaw + 180.f); // his face to you
			Put("CongaStage", FTransform(Turn, P), NAME_None, 0.f, &Stage);
			const FTransform Feet(Turn, P + Skyward(StageTop), FVector(GiantSize));
			if (!bOn) { if (Off < Leaving) Put("Bandleader", Feet, "Bandleader_Leave", Off, &Giant); }
			else if (DanceT < Arriving) Put("Bandleader", Feet, "Bandleader_Arrive", DanceT, &Giant);
			else Put("Bandleader", Feet, "Bandleader_Conga", Step(), &Giant);
		}
		if (bOn)
		{
			// Every third one dances in a spot, and what a kick reaches is as wide as the spot. The colours change with the beat.
			const int32 Beat = FMath::FloorToInt(Step() * 2.f);
			for (int32 i = 0; i < Line.Num(); i += 3) if (Who(Line[i].Id)) FWeaponStage::Spot(Fx(), Line[i].At, Tuned(KickReach) * 100.f, 1100.f, FWeaponStage::Disco(i / 3 + Beat));
			// The bandleader's own spots swing over the road.
			if (const float Strong = FWeaponStage::Light(); Strong > 0.f)
			{
				const FVector P = CarAt() + Toward(StageYaw) * (Tuned(GiantAhead) * 100.f);
				for (int32 i = 0; i < 4; ++i)
				{
					const FVector Out = Toward(StageYaw + (i < 2 ? 90.f : -90.f) + 35.f * FMath::Sin(Clock() * 2.1f + i * 1.6f)) * (420. + 260. * (i % 2));
					Fx().LightBeam(FVector(P.X, P.Y, StageZ + GiantHigh), FVector(P.X + Out.X, P.Y + Out.Y, StageZ), 90.f, FWeaponStage::Disco(i + Beat), 1.4f * Strong, FMath::Min(0.35f * Strong, 0.8f));
				}
			}
		}
		// A small feather for everybody in the line, so you see from far away who is in it.
		if (bOn) for (FDancer& D : Line)
		{
			const FSurfer* S = Who(D.Id);
			if (!S || FVector::Dist(S->Pos, Car()->CameraPlace().GetLocation()) < 300.) continue;
			const float Sway = Sways(Step()) * (D.bHeavy ? 1.6f : 1.f), High = D.bHeavy ? 280.f : 194.f;
			const FQuat Turn = FPropArt::Facing(S->Yaw) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Sway * 0.7f));
			Put("CongaPlume", FTransform(Turn, S->Pos + FPropArt::Facing(S->Yaw).RotateVector(FVector(Sway * 1.4f, D.bHeavy ? 34.f : 16.f, High)) * S->Size, FVector(S->Size * (D.bHeavy ? 1.6f : 1.f))), NAME_None, 0.f, &D.Plume);
		}
	}

private:
	static bool HasClip() { return Dances != ESurferClip::Num; }
	/** Where all of them are in the dance. If they aren't on the same frame, the hands slip off the shoulders. */
	float Step() const { return FMath::Fmod(DanceT * Tempo, ClipLong); }
	/** How far the heads are to the side at that moment, in cm. Measured in the clip, seven and a half times a second. */
	static float Sways(float Time)
	{
		static const float Heads[30] = { -12, -3, 11, 12, 12, -1, -12, -12, -9, 5, 12, 12, 14, 15, 15, 12, 3, -11, -12, -12, 1, 12, 12, 9, -5, -12, -12, -14, -15, -15 };
		const float K = Time * 7.5f; const int32 i = FMath::FloorToInt(K);
		return FMath::Lerp(Heads[i % 30], Heads[(i + 1) % 30], K - i);
	}

	void Remember()
	{
		if (!Car()) return;
		const FVector P(CarAt().X, CarAt().Y, Floor(CarFlat(), CarAt().Z));
		if (Trail.Num() && FVector::Dist2D(Trail.Last(), P) > 1500.) Trail.Reset(); // put somewhere else
		if (Trail.Num() < 2 || FVector::Dist2D(Trail.Last(), P) > 40.)
		{
			// At the start there is no way yet, so it begins behind the car.
			if (Trail.IsEmpty()) for (int32 i = 60; i > 0; --i) Trail.Add(P - Ahead() * (40. * i));
			Trail.Add(P);
		}
		if (Trail.Num() > 260) Trail.RemoveAt(0, 40);
	}
	/** A place on the car's way, so many cm back from the car, and which way it goes there. */
	FVector WayBack(float Far, FVector& Dir) const
	{
		FVector P(CarAt().X, CarAt().Y, Floor(CarFlat(), CarAt().Z));
		Dir = Ahead();
		for (int32 i = Trail.Num() - 1; i >= 0; --i)
		{
			const FVector D = P - Trail[i];
			const float Gap = float(D.Size2D());
			if (Gap > 1.f) Dir = D.GetSafeNormal2D();
			if (Gap >= Far) return P - D * (Far / FMath::Max(Gap, 1.f));
			Far -= Gap; P = Trail[i];
		}
		return P - Dir * Far;
	}

	void Invite(float Far)
	{
		const int32 Room = FMath::RoundToInt(Tuned(Most)) - Line.Num();
		if (Room <= 0) return;
		TArray<FSurfer*> List = Near(CarAt(), Far, LineShot);
		List.RemoveAll([this](const FSurfer* S) { return !CanGrab(*S) || Crowd().InAir(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride; });
		for (int32 n = 0; n < Room && List.Num(); ++n)
		{
			// The closest ones first.
			FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), CarFlat()); });
			if (!S) break;
			List.RemoveSingleSwap(S);
			if (!Grab(*S, LongestHold, HasClip() ? Dances : ESurferClip::DancePoint)) continue;
			FDancer D;
			D.Id = S->Id; D.Born = Now(); D.At = S->Pos; D.Yaw = S->Yaw; D.bHeavy = S->Kind != 0;
			Line.Add(MoveTemp(D));
			if (Dice().FRand() < 0.16f) Say("DiscoVoice", S->Pos);
		}
	}

	/** Everybody runs to his place in the line, and the line follows the way the car went. */
	void Dance(float Dt)
	{
		for (int32 k = 0; k < Line.Num(); ++k)
		{
			FSurfer* S = Who(Line[k].Id);
			if (S && S->Mood == ESurferMood::Held && Now() - Line[k].Born < LongestHold - 0.1) continue;
			if (S && S->Mood == ESurferMood::Held) Faint(*S); // he has danced enough. The others move up
			Line.RemoveAt(k--);
		}
		const float Quick = float(Car()->GetState().Velocity.Size2D()) + 900.f;
		float Far = 100.f;
		for (int32 k = 0; k < Line.Num(); ++k)
		{
			FDancer& D = Line[k];
			FSurfer* S = Who(D.Id);
			if (k) Far += D.bHeavy || Line[k - 1].bHeavy ? AroundHeavy : BetweenSurfers;
			FVector Dir;
			const FVector Middle = WayBack(Far, Dir);
			FVector To = Middle + FVector(Dir.Y, -Dir.X, 0) * (Tuned(Aside) * 100.f * Car()->GetSize());
			To.Z = Floor(FVector2f(To.X, To.Y), Middle.Z);
			if (FMath::Abs(To.Z - Middle.Z) > 200.) To = Middle; // no room beside the road
			const FVector Way = To - D.At;
			const float Gap = float(Way.Size2D());
			D.At = Gap < 1.f ? To : D.At + Way * FMath::Min(Quick * Dt / Gap, 1.f);
			if (Gap > 60.f) D.At.Z = Floor(FVector2f(D.At.X, D.At.Y), D.At.Z);
			// Each one looks at the one in front, or where he runs.
			const float Want = Gap > 150.f ? YawAlong(Way) : k && FVector::Dist2D(Line[k - 1].At, D.At) < 200. ? YawAlong(Line[k - 1].At - D.At) : YawAlong(Dir);
			D.Yaw += FMath::FindDeltaAngleDegrees(D.Yaw, Want) * FMath::Min(Dt * 12.f, 1.f);
			S->Pos = D.At; S->Yaw = D.Yaw; S->Vel = FVector::ZeroVector;
			S->HoldClip = HasClip() ? (k ? Dances : Leads) : ESurferClip::DancePoint;
			if (HasClip() && S->Clip == S->HoldClip) S->ClipTime = Step();
		}
	}

	/** One, two, three, KICK. */
	void KickNow()
	{
		const FShot W = LineShot; // copies, because a hit can end the round and clear everything
		TArray<int32> All; TArray<FVector> Places;
		for (const FDancer& D : Line) { All.Add(D.Id); Places.Add(D.At); }
		if (All.IsEmpty()) return;
		Fx().Ring(Places[0], 250.f, Kicks % 2 ? Sun : Pinky, 0.3f);
		const float Hurts = W.Damage * Tuned(KickDamage);
		for (const int32 Id : All) if (FSurfer* S = Who(Id)) { FBlow Blow; Blow.Kick = Skyward(900) + Toward(Dice().FRandRange(0.f, 360.f)) * 400.; Blow.bAlone = true; Wound(*S, Hurts, W, Blow); }
		// Whoever stands beside them gets a foot.
		for (int32 i = 0; i < Places.Num(); i += 3) for (FSurfer* S : Near(Places[i], Tuned(KickReach) * 100.f, W))
		{
			if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly) continue;
			FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = (S->Pos - Places[i]).GetSafeNormal2D() * 600. + Skyward(500);
			Strike(*S, Hurts, W, Blow);
		}
	}

	/** Dizzy for a second, and then he walks on. */
	void Faint(FSurfer& S) const
	{
		S.HoldClip = ESurferClip::Dazed;
		S.HoldUntil = Crowd().Clock() + Dizzy;
		S.StopRest = S.HoldUntil + Round().Rule("StunRestSeconds");
		S.AngryUntil = 0; // too dizzy to blame the car
	}
	void Stop()
	{
		for (const FDancer& D : Line) if (FSurfer* S = Who(D.Id); S && S->Mood == ESurferMood::Held) Faint(*S);
		if (Line.Num()) Say("conga_ends", Line[0].At);
		Line.Reset(); DanceT = -1.f; Off = 0.f; bStopNow = false;
	}
};

static TWeaponAct<TLateAct<FCongaAct>> CongaLine(TEXT("DiscoBall+"), TEXT("Disco balls"));

static FTunePageMaker CongaLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Disco ball, Conga Line: how long they dance"), TEXT("s"), TEXT("DiscoBall"), FCongaAct::LineSeconds, 1, 2, 30, 0);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: how many in the line"), TEXT(""), TEXT("DiscoBall"), FCongaAct::Most, 1, 1, 40, 0);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: who joins on the way"), TEXT("of the reach"), TEXT("DiscoBall"), FCongaAct::JoinReach, 0.1, 0, 2, 1);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: damage of a kick"), TEXT("of a dance"), TEXT("DiscoBall"), FCongaAct::KickDamage, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: how far they kick"), TEXT("m"), TEXT("DiscoBall"), FCongaAct::KickReach, 0.5, 0, 8, 1);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: the line's way beside the car"), TEXT("m"), TEXT("DiscoBall"), FCongaAct::Aside, 0.2, 0, 8, 1);
	FTricks::Line(P, TEXT("Disco ball, Conga Line: the giant is ahead by"), TEXT("m"), TEXT("DiscoBall"), FCongaAct::GiantAhead, 1, 8, 60, 0);
	P.Action(TEXT("Disco ball, Conga Line: stop the music"), [] { FCongaAct::bStopNow = true; });
}, FTricks::Shown);
