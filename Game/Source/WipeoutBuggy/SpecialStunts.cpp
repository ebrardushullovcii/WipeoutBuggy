// The enemies with a stunt: hitchhiker, tire roller, balloon seller and get-along twins.
#include "SpecialEnemies.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EnemyDress.h"
#include "FxField.h"
#include "RoundGame.h"

#ifdef WITH_SPECIAL_ENEMIES // from Crowd.h, once docs/newest-enemies/hooks.patch is in
namespace
{
	constexpr float Apart = 100.f;       // cm between the twins, their shirt is cut for that
	constexpr float TireReach = 150.f;   // cm from the middle of the tire to whoever it knocks over
	const FName RamName("Ram"), JumpName("Hitch_Jump"), Sits("Hitch_Ride_A"), Hangs("Hitch_Ride_B"), Thanks("Hitch_Thanks"), Thrown("Hitch_Off"), Wobble("Tire_Wobble"), Dizzy("Tire_Dizzy"), UpName("Tire_Up"), DragLeft("Twin_DragLeft"), DragRight("Twin_DragRight"), WakeLeft("Twin_WakeLeft"), WakeRight("Twin_WakeRight");
	constexpr double Slap = 37. / 30.;   // frame 38 of waking him up

	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	FVector RightOf(float Yaw) { return FRotator(0, Yaw, 0).RotateVector(FVector::RightVector); }
}

// ---------------------------------------------------------------- hitchhiker: you're going there anyway

int32 FSpecialEnemies::Riders() const
{
	int32 N = 0;
	for (const TPair<int32, FJob>& J : Jobs) N += J.Value.Is == ESpecialJob::Hitcher && J.Value.Phase > 0;
	return N;
}

FTransform FSpecialEnemies::SeatOf(int32 Seat) const
{
	const ABuggyPawn* Car = Round->Car();
	const FCarModel& M = Car->Model();
	const float Side = Seat % 2 ? 1.f : -1.f, Size = Car->GetSize();
	// Two stand on the bumper and hold on, two sit on the body behind the driver. In cm from the middle of the car on the ground.
	const FVector At = Seat < 2 ? FVector(-M.Box.X * 0.98f, M.Box.Y * 0.42f * Side, M.HullHeight - M.Hull.Z) : FVector(-M.Hull.X * 0.62f, FMath::Min((float)M.Hull.Y, M.Box.Y) * 0.8f * Side, M.HullHeight + M.Hull.Z);
	return FTransform(Car->GetActorQuat(), Car->GetActorLocation() + Car->GetActorQuat().RotateVector(At * Size - FVector(0, 0, M.HullHeight)));
}

bool FSpecialEnemies::MoveHitcher(FSurfer& S, FJob& J, float Dt)
{
	const double Now = Crowd->Clock();
	if (J.Phase) return true; // somewhere on the car, see RunRiders
	if (!J.Shown.IsNone() && Now > J.ShownAt + Seconds(S, J.Shown, 1.f)) Show(J, NAME_None);
	const ABuggyPawn* Car = Round->Car();
	J.Timer = FMath::Max(J.Timer - Dt, 0.f);
	if (!Car || !IsFree(S) || Now < J.Next || S.BackLeft > 0.f) return false;
	const FBuggyState& Its = Car->GetState();
	const float Gap = Round->GapToCar(S.Pos);
	if (Gap > 2000.f || FMath::Abs(Car->GetActorLocation().Z - S.Pos.Z) > 350.) return false;
	if (J.Timer <= 0.f) { J.Timer = 6.f; Round->Noise("HitchHey", S.Pos); }
	const FVector2f At = Flat(Car->GetActorLocation());
	if (Gap > Num("JumpReach") * 100.f || Its.GroundedWheels < 2 || !Car->IsFree() || Its.Velocity.Size2D() > Num("JumpBelow") * 100.f || Round->IsOver() || FVector2f::Distance(At, Round->Map().Tank) < Num("HopOffAt") * 100.f + 500.f) return false;
	// The first free place.
	uint32 Taken = 0;
	for (const TPair<int32, FJob>& O : Jobs) if (O.Value.Is == ESpecialJob::Hitcher && O.Value.Phase) Taken |= 1u << O.Value.Seat;
	const int32 Places = FMath::Clamp(FMath::RoundToInt(Num("RidersMost")), 0, 4);
	int32 Seat = 0;
	while (Seat < Places && (Taken & (1u << Seat))) ++Seat;
	if (Seat >= Places || !Crowd->Hold(S, 1e6f, ESurferClip::Ride, true)) return false;
	J.Seat = Seat; J.From = S.Pos;
	Enter(J, 1, JumpName);
	static const float Tones[4] = { 1.f, .94f, .88f, .82f };
	Round->Noise("HitchOn", S.Pos, 1.f, Tones[FMath::Min(Riders() - 1, 3)]); // the car groans lower with every one of them
	return true;
}

void FSpecialEnemies::RunRiders(float Dt)
{
	ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	const FBuggyState& Its = Car->GetState();
	bool bOff = false;
	if (Its.GroundedWheels == 0) { CarInAir += Dt; bOff = FMath::Abs(Its.AirFlips) >= 0.75f; }
	else { bOff = CarInAir > Num("ThrowAirSeconds"); CarInAir = 0.f; }
	CarDrifts = Its.bDrifting ? CarDrifts + Dt : 0.f;
	bOff |= CarDrifts > Num("ThrowDriftSeconds");

	const double Now = Crowd->Clock();
	const FVector2f At = Flat(Car->GetActorLocation()), ToTank = Round->Map().Tank - At;
	int32 N = 0;
	for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = Find(S);
		if (!J || J->Is != ESpecialJob::Hitcher || !J->Phase) continue;
		if (S.bDead || S.Mood != ESurferMood::Held)
		{
			// Somebody else has them now, or the round is over and they cheer.
			Enter(*J, 0);
			S.StopRest = FMath::Min(S.StopRest, Now);
			continue;
		}
		const FTransform Seat = SeatOf(J->Seat);
		if (J->Phase == 1)
		{
			const float T = FMath::Clamp((float)(Now - J->Since) / FMath::Clamp(Seconds(S, JumpName, 0.5f), 0.35f, 0.9f), 0.f, 1.f);
			S.Pos = FMath::Lerp(J->From, Seat.GetLocation(), T) + FVector(0, 0, 130. * FMath::Sin(T * PI));
			Look(S, At - S.Flat(), Dt, 12.f);
			if (T >= 1.f) Enter(*J, 2, J->Seat < 2 ? Hangs : Sits);
		}
		else { S.Pos = Seat.GetLocation(); S.Yaw = Seat.Rotator().Yaw; }
		if (bOff) ThrowOff(S, *J);
		else if (Round->IsOver() || ToTank.Size() < Num("HopOffAt") * 100.f)
		{
			const FVector2f Way = ToTank.GetSafeNormal() * 350.f;
			Round->Noise("HitchThanks", S.Pos);
			GetOff(S, *J, FVector(Way.X, Way.Y, 420.f), Thanks);
		}
		else ++N;
	}
	if (!N || Its.GroundedWheels == 0) return;
	const float Cap = (Its.bBoosting ? Car->Tuning().BoostTopSpeed : Car->Tuning().TopSpeed) * FMath::Max(1.f - Num("RiderSlows") * N, 0.2f), V = Its.Velocity.Size2D() / 100.f;
	// Softly, so getting on doesn't feel like a wall.
	if (V > Cap) Car->Bump(FMath::Max(Cap / V, 1.f - Dt * 1.5f), Cap);
}

void FSpecialEnemies::GetOff(FSurfer& S, FJob& J, const FVector& Speed, FName Clip)
{
	const double Now = Crowd->Clock();
	Enter(J, 0, Clip);
	J.Next = Now + Num("RideRest");
	// From here he walks along whatever road is closest now.
	const TArray<FRoad>& Roads = Round->Map().Roads;
	double Least = 1e18;
	for (int32 i = 0; i < Roads.Num(); ++i)
	{
		const float Along = Roads[i].Closest(S.Flat());
		const double D = FVector2f::DistSquared(Roads[i].At(Along), S.Flat());
		if (D < Least) { Least = D; S.Road = i; S.Along = Along; }
	}
	S.CheckedTower = INDEX_NONE;
	S.StopRest = Now;
	Crowd->LetGo(S, Speed);
}

void FSpecialEnemies::ThrowOff(FSurfer& S, FJob& J)
{
	const ABuggyPawn* Car = Round->Car();
	const FVector Out = (S.Pos - Car->GetActorLocation()).GetSafeNormal2D();
	Round->Noise("HitchOff", S.Pos);
	GetOff(S, J, Car->GetState().Velocity * 0.6 + Out * 420. + FVector(0, 0, 620.), Thrown);
	J.bLandsOn = true; J.ByTower = INDEX_NONE; J.ByWeapon = RamName;
	Crowd->Hurt(S, S.MaxHealth * Num("ThrownHealth"), { INDEX_NONE, RamName });
}

// ---------------------------------------------------------------- tire roller: bowling

bool FSpecialEnemies::Rammed(FSurfer& S, const FVector2f& Speed)
{
	FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Roller || J->bNoTire) return false;
	if (J->Phase == 1) return true; // on his way already
	const FVector2f Out = Round->Car() ? (S.Flat() - Flat(Round->Car()->GetActorLocation())).GetSafeNormal() : FVector2f::ZeroVector;
	Crowd->BackToRoad(S);
	J->Way = (Speed.GetSafeNormal() * 1.5f + Out).GetSafeNormal();
	J->Left = Num("RollBack");
	J->Bowled.Reset();
	Enter(*J, 1);
	Round->Noise("TireRammed", S.Pos);
	Round->FoamPuff(S.Pos + FVector(0, 0, 100), 1.f);
	Crowd->Hurt(S, S.MaxHealth * Num("RamHealth"), { INDEX_NONE, RamName });
	return true;
}

bool FSpecialEnemies::MoveRoller(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	if (J.bNoTire) return false;
	const double Now = Crowd->Clock();
	// How far the tire has turned: ten pieces are once around, and that is 7.5 m.
	J.Turned = FMath::Fmod(J.Turned + (J.Phase == 1 ? Num("RollSpeed") : !J.Phase && S.Clip == ESurferClip::Run ? S.Info->Speed : 0.f) * Dt / 0.75f, 10.f);
	if (!J.Phase)
	{
		// How steep it is where he is going.
		if (Now >= J.Next)
		{
			J.Next = Now + 0.25;
			J.Slope = 0.f;
			if (S.Mood == ESurferMood::Walk) { const FVector2f F = Round->Map().Roads[S.Road].Forward(S.Along); J.Slope = (Crowd->Ground(S.Flat() + F * 300.f, S.Pos.Z) - (float)S.Pos.Z) / 300.f; }
		}
		return false;
	}
	if (J.Phase == 1)
	{
		const float V = Num("RollSpeed") * 100.f * FMath::Clamp(J.Left / 6.f, 0.3f, 1.f);
		Look(S, J.Way, Dt, 14.f);
		Play(S, ESurferClip::Run, 1.6f);
		const FVector2f Ahead = S.Flat() + J.Way * 130.f;
		// A wall or the tank ends it early.
		if (Crowd->Ground(Ahead, S.Pos.Z) > S.Pos.Z + 120. || FVector2f::Distance(Ahead, Round->Map().Tank) < 1300.f) J.Left = 0.f;
		else
		{
			if (!Step(S, J.Way * V, Dt)) return true;
			J.Left -= V * Dt / 100.f;
			Bowl(S, J);
		}
		if (J.Left > 0.f) return true;
		Crowd->Wear(S, Num("DizzyTaken"), Num("DizzySeconds"));
		Enter(J, 2, Wobble);
		Round->Noise("TireFalls", S.Pos);
		return true;
	}
	if (J.Phase == 2)
	{
		if (J.Shown == Wobble && Now > J.ShownAt + Seconds(S, Wobble, 0.f)) Show(J, Dizzy);
		Play(S, ESurferClip::Slide);
		Step(S, FVector2f::ZeroVector, Dt);
		if (Now >= J.Since + Num("DizzySeconds")) Enter(J, 3, UpName);
		return true;
	}
	if (Now < J.Since + Seconds(S, UpName, 0.6f)) { Play(S, ESurferClip::GetUp, 1.2f); Step(S, Away * 0.3f, Dt); return true; }
	Crowd->BackToRoad(S);
	Enter(J, 0);
	return false;
}

void FSpecialEnemies::Bowl(FSurfer& S, FJob& J)
{
	const int32 Most = FMath::RoundToInt(Num("BowlMost"));
	if (J.Bowled.Num() >= Most) return;
	for (FSurfer* O : Crowd->Gather(S.Flat(), TireReach))
	{
		if (J.Bowled.Num() >= Most) return;
		if (O->Id == S.Id || O->bDead || O->Info->bBoss || Crowd->InAir(*O) || O->Mood == ESurferMood::Held || J.Bowled.Contains(O->Id)) continue;
		J.Bowled.Add(O->Id);
		Round->Noise("StrikePin", O->Pos, 1.f, 0.9f + 0.05f * J.Bowled.Num());
		const FVector2f Out = (O->Flat() - S.Flat()).GetSafeNormal() * 260.f + J.Way * 650.f;
		O->Vel = FVector(Out.X, Out.Y, 0);
		Crowd->Hurt(*O, O->MaxHealth * Num("BowlHealth"), { INDEX_NONE, RamName });
		if (!O->bDead) Crowd->KnockDown(*O, FVector(Out.X, Out.Y, 430.f));
	}
}

// ---------------------------------------------------------------- balloon seller: one hit, one balloon

int32 FSpecialEnemies::Balloons(const FSurfer& S) const
{
	const float All = FMath::Max(FMath::RoundToFloat(Num("Balloons")), 1.f);
	return S.bDead ? 0 : FMath::Clamp(FMath::CeilToInt(S.Health / FMath::Max(S.MaxHealth, 0.01f) * All - 0.01f), 1, (int32)All);
}

float FSpecialEnemies::Pop(FSurfer& S, FJob& J, const FDamageFrom& From)
{
	const double Now = Crowd->Clock();
	if (J.bPopsAll) { J.bPopsAll = false; return S.Health; }
	if (!J.bPopsOne)
	{
		// Beams and fire hit in every step. That is one hit every now and then, not sixty in a second.
		const uint32 Who = HashCombine(GetTypeHash(From.Tower), GetTypeHash(From.Weapon));
		FHitBy* By = nullptr;
		for (FHitBy& H : J.Hits) if (H.Who == Who && Now - H.At < 0.12) By = &H;
		const bool bSteady = By != nullptr;
		if (!By) { By = &J.Hits[0]; for (FHitBy& H : J.Hits) if (H.At < By->At) By = &H; }
		*By = { Who, Now };
		if (Now - J.LastPop < Num(bSteady ? FName("PopSteadyEvery") : FName("PopEvery"))) return 0.f;
	}
	J.bPopsOne = false;
	J.LastPop = Now;
	const float All = FMath::Max(FMath::RoundToFloat(Num("Balloons")), 1.f);
	const int32 Left = Balloons(S) - 1;
	const FVector At = S.Pos + FVector(0, 0, 350. * S.Size);
	Round->Fx()->Burst(At, 7, 0.6f, FLinearColor(.95f, .16f, .42f), FLinearColor(1.f, .78f, .08f), 0.3f, 500.f);
	ShowOnce("BalloonPop", NAME_None, At, FMath::FRandRange(0.f, 360.f), 0.6f);
	Round->Noise("BalloonPop", At, 1.f, 1.f + 0.05f * FMath::Clamp(All - Left, 0.f, 10.f));
	Show(J, Left == 1 ? "Float_Last" : "Float_Pop");
	return Left > 0 ? S.Health - S.MaxHealth * Left / All : S.Health;
}

// ---------------------------------------------------------------- get-along twins: both or none

void FSpecialEnemies::PairUp()
{
	if (Alone.IsEmpty()) return;
	const TArray<int32> All = MoveTemp(Alone);
	Alone.Reset();
	for (const int32 Id : All)
	{
		const FSurfer* S = ById(Id);
		if (!S || S->bDead) continue;
		const FName Enemy = S->Info->Name;
		bPairing = true;
		const int32 Other = Crowd->Spawn(Enemy, S->Road, S->Along, S->Off, S->MaxHealth / FMath::Max(S->Info->Health, 0.01f), S->Hits).Id;
		bPairing = false;
		// The list may have moved, so look both up again.
		FSurfer& A = *ById(Id);
		FSurfer& B = *ById(Other);
		FJob& JA = Jobs.FindChecked(Id);
		FJob& JB = Jobs.FindChecked(Other);
		JA.Partner = Other; JB.Partner = Id;
		JB.bRight = true; JB.bLeads = false;
		B.Size = A.Size;
		B.Yaw = B.WasYaw = A.Yaw;
		B.Pos = B.Was = A.Pos + RightOf(A.Yaw) * (Apart * A.Size);
		// Each has their own half of the shirt: left and right for the coast, then for the desert, then for the dam.
		if (A.Kind) { A.Model *= 2; B.Model = A.Model + 1; }
		JA.Middle = JB.Middle = A.Pos;
	}
}

bool FSpecialEnemies::Saves(FSurfer& S)
{
	FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Twin || J->bHangs) return false;
	FSurfer* O = ById(J->Partner);
	FJob* JO = O && !O->bDead ? Find(*O) : nullptr;
	if (!JO || JO->bHangs) return false;
	S.Health = FMath::Max(S.MaxHealth * 0.01f, 0.01f);
	S.BurnUntil = 0;
	J->bHangs = true;
	if (J->bLeads)
	{
		// The other one walks for both now.
		if (!IsLoose(S)) { Crowd->BackToRoad(S); S.Mood = ESurferMood::Walk; }
		if (!IsLoose(*O)) Crowd->BackToRoad(*O);
		J->bLeads = false; JO->bLeads = true;
	}
	// Both show the same movement, each their own half of it. It is named after the one who hangs there.
	const FName Drags = J->bRight ? DragRight : DragLeft;
	Enter(*J, 0, Drags); Enter(*JO, 0, Drags);
	Round->Noise("TwinDown", S.Pos);
	Round->Noise("TwinWaking", S.Pos);
	return true;
}

void FSpecialEnemies::RunTwins()
{
	for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = Find(S);
		if (!J || !J->bLeads || J->Partner == INDEX_NONE) continue;
		FSurfer* O = ById(J->Partner);
		FJob* JO = O ? Find(*O) : nullptr;
		if (JO) KeepTogether(S, *J, *O, *JO); else J->Partner = INDEX_NONE;
	}
}

void FSpecialEnemies::KeepTogether(FSurfer& Lead, FJob& JL, FSurfer& Other, FJob& JO)
{
	const double Now = Crowd->Clock();
	if (!Lead.bDead && !Other.bDead)
	{
		const FName Wakes = JO.bRight ? WakeRight : WakeLeft;
		const double WakesAt = JO.Since + Num("WakeSeconds");
		const bool bArt = Lead.Kind && Dress->Move(Lead.Info->Name, Wakes);
		// They stop for it, and the slap comes when the time is up.
		if (JO.bHangs && bArt && JO.Shown != Wakes && Now >= WakesAt - Slap) { Show(JO, Wakes); Show(JL, Wakes); }
		if (JO.bHangs && Now >= WakesAt)
		{
			JO.bHangs = false;
			Other.Health = Other.MaxHealth * Num("WakeHealth");
			if (JO.Shown != Wakes) { Enter(JO, 0); Enter(JL, 0); }
			Round->FoamPuff(Other.Pos + FVector(0, 0, 150), 0.8f);
		}
		if (!JO.bHangs && !JO.Shown.IsNone() && Now >= JO.ShownAt + Seconds(Other, JO.Shown, 0.f)) { Show(JO, NAME_None); Show(JL, NAME_None); }
		// One shirt: what stops, slows or tempts one of them does it to both.
		if (Other.Lure)
		{
			if (!Lead.Lure && !IsLoose(Lead)) { Lead.Lure = Other.Lure; Lead.LureUntil = Other.LureUntil; Lead.LureStay = Other.LureStay; Lead.bLureThere = false; Lead.Tower = INDEX_NONE; }
			Other.Lure = 0; Other.bLureThere = false;
		}
		Lead.BackLeft = FMath::Max(Lead.BackLeft, Other.BackLeft); Other.BackLeft = 0.f;
		Lead.WrongUntil = FMath::Max(Lead.WrongUntil, Other.WrongUntil); Other.WrongUntil = 0;
		Lead.AngryUntil = Other.AngryUntil = FMath::Max(Lead.AngryUntil, Other.AngryUntil);
		Lead.StopUntil = Other.StopUntil = FMath::Max(Lead.StopUntil, Other.StopUntil);
		Lead.StopRest = Other.StopRest = FMath::Max(Lead.StopRest, Other.StopRest);
		if (Lead.FrozenUntil != Other.FrozenUntil)
		{
			FSurfer& Cold = Lead.FrozenUntil > Other.FrozenUntil ? Lead : Other;
			FSurfer& Warm = &Cold == &Lead ? Other : Lead;
			Warm.FrozenUntil = Cold.FrozenUntil; Warm.FrozenBy = Cold.FrozenBy; Warm.Brittle = Cold.Brittle;
		}
		if (Other.SlowUntil > Now && (Now >= Lead.SlowUntil || Other.Slow > Lead.Slow)) { Lead.SlowUntil = Other.SlowUntil; Lead.Slow = Other.Slow; }
		// Both hit at the same time, so one swing counts for two.
		Lead.Hits = JL.Force * (JO.bHangs ? 1.f : 2.f);

		// Somebody has the other one, or knocked them over: then the one who usually walks goes along.
		const bool bAlong = IsLoose(Other) && !IsLoose(Lead);
		if (bAlong != (JL.Phase == 1)) { Crowd->BackToRoad(Lead); JL.Phase = bAlong ? 1 : 0; }
	}
	const bool bAlong = !Lead.bDead && JL.Phase == 1;
	JL.bCrowds = JO.bCrowds = IsLoose(Lead) || IsLoose(Other) || Lead.bSwinging;
	const FSurfer& From = bAlong ? Other : Lead;
	FSurfer& To = bAlong ? Lead : Other;
	const bool bToRight = bAlong ? JL.bRight : JO.bRight;
	const FVector Side = RightOf(From.Yaw) * (Apart * From.Size * (bToRight ? 1.f : -1.f));
	To.Pos = From.Pos + Side;
	if (!From.bDead && !IsLoose(From)) To.Pos.Z = Crowd->Ground(To.Flat(), From.Pos.Z);
	To.Yaw = From.Yaw; To.Spin = From.Spin;
	JL.Middle = JO.Middle = From.Pos + Side * 0.5;
	if (!bAlong && !Lead.bDead)
	{
		Other.Road = Lead.Road; Other.Along = Lead.Along; Other.Off = Lead.Off; Other.WantOff = Lead.WantOff;
		if (!IsLoose(Other) && Other.Mood != ESurferMood::Cheer) Other.Mood = ESurferMood::Walk;
	}
	if (JO.bHangs && !Lead.Kind && !Lead.bDead && !bAlong) { Play(Other, ESurferClip::Dragged); return; }
	// The same frame, always.
	To.Clip = From.Clip; To.LastClip = From.LastClip; To.ClipTime = From.ClipTime; To.LastClipTime = From.LastClipTime; To.ClipBlend = From.ClipBlend; To.ClipRate = From.ClipRate;
}

#endif
