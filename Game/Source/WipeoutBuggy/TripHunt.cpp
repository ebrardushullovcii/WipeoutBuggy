#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TripTest.h"

namespace
{
	FVector2f Heading(const ABuggyPawn& Car)
	{
		const FVector V = Car.GetState().Velocity;
		const FVector D = V.SizeSquared2D() > 250. * 250. ? V : Car.GetActorForwardVector();
		return FVector2f(D.X, D.Y).GetSafeNormal();
	}
}

FVector2f ARoadTrip::Ahead(float Metres, float Offset) const
{
	const FVector P = Buggy->GetActorLocation();
	const FVector2f F = Heading(*Buggy);
	return FVector2f(P.X, P.Y) + (F * Metres + FVector2f(-F.Y, F.X) * Offset) * 100.f;
}

FSurfer& ARoadTrip::Send(FName Enemy, const FVector2f& Where, float Tough)
{
	FSurfer& S = Surfers->Spawn(Enemy, 0, 0, 0, Tough, 1.f + .08f * (WaveNow - 1));
	S.Pos = S.Was = FVector(Where.X, Where.Y, FloorAt(Where));
	S.Yaw = S.WasYaw = (Buggy->GetActorLocation() - S.Pos).Rotation().Yaw;
	S.Mood = ESurferMood::Chase;
	S.Left = FVector::Dist2D(S.Pos, Buggy->GetActorLocation()) * .01f;
	return S;
}

void ARoadTrip::CrossRoad()
{
	// A fixed crossing point, never a homing wall. Read the row, then swerve, jump or boost.
	const float Pace = float(Buggy->GetState().Velocity.Size2D() * .01);
	const float Side = Dice.FRand() < .5f ? -1.f : 1.f;
	const FVector2f F = Heading(*Buggy), Across(-F.Y * Side, F.X * Side);
	const int32 Wide = FMath::Min(4 + WaveNow, 12);
	const float Far = FMath::Max(Pace * 2.f, 18.f);
	const int32 Gap = Dice.RandRange(-Wide + 1, Wide - 1);
	for (int32 i = -Wide; i <= Wide && Surfers->Alive() < TripSettings::Limit; ++i)
	{
		if (FMath::Abs(i - Gap) <= 1) continue;
		const FVector2f From = Ahead(Far, Side * (i * 2.1f - 27.f));
		FSurfer& Rider = Send("Surfer", From);
		Rider.Vel = FVector(Across.X * 1350., Across.Y * 1350., 0.);
		Rider.SoftUntil = Surfers->Clock() + 3.8;
		Rider.bRodeToCar = true;
	}
	Say(TEXT("Crossing wave   /   Hit boost or aim for the gap"));
}

void ARoadTrip::SkipToBoss()
{
	if (BossId || IsOver()) return;
	static const FName Names[] = { "SurfVan", "SharkRider", "BoardGiant", "SurferKing" };
	FSurfer& Boss = Send(Names[BossCount % UE_ARRAY_COUNT(Names)], Ahead(58.f), 1.f + .4f * BossCount);
	BossId = Boss.Id;
	LastBoss = News.RoundSeconds;
	NextDash = LastBoss + 2.5f;
	DashTime = 0.f;
	Say(Boss.Info->DisplayName + TEXT("   /   Watch for the charge"));
	Noise2D("LastRush");
}

void ARoadTrip::SendPrize()
{
	const FVector2f P = Ahead(34.f, Dice.FRand() < .5f ? 9.f : -9.f);
	if (TripSettings::bChases && !Surfers->Find(HuntId) && Surfers->Alive() < TripSettings::Limit)
	{
		FSurfer& Runner = Send("SurferLeader", P, .14f + .02f * WaveNow);
		Runner.bChestCarrier = true;
		HuntId = Runner.Id;
		RushLeft = 16.f;
		Say(TEXT("Catch the chest thief!"));
	}
	else Chests->DropGold(FVector(P.X, P.Y, FloorAt(P)));
}

void ARoadTrip::Hunt(float Dt)
{
	const float Time = News.RoundSeconds;
	const float InMinute = FMath::Fmod(Time, 60.f);
	const bool bBreath = InMinute > 54.f;
	if (BossId && !Surfers->Find(BossId))
	{
		BossId = 0; ++BossCount;
		HealCar(MaxHealth * .2f);
		Say(TEXT("Boss down   /   Repairs +20%"));
	}
	const int32 Cards = FMath::CountBits(uint64(SeenZones));
	if (!bWonTrip && Time >= TripSettings::GoalSeconds && BossCount >= TripSettings::BossGoal &&
		Cards >= FMath::Min(TripSettings::CardsGoal, Land->AllZones().Num()))
	{
		bWonTrip = bAtFinish = true;
		return;
	}
	if (!BossId && Time - LastBoss >= TripSettings::BossPeriod) SkipToBoss();
	if (Time >= NextRow && !bBreath)
	{
		CrossRoad();
		NextRow = Time + TripSettings::RowTime * Dice.FRandRange(.8f, 1.2f);
	}
	if (Time >= NextPrize && !bBreath)
	{
		SendPrize();
		NextPrize = Time + TripSettings::PrizeTime;
	}
	if (RushLeft > 0.f && (RushLeft -= Dt) <= 0.f) HuntId = 0;
	if (!bBreath && Time >= NextElite && Surfers->Alive() < TripSettings::Limit)
	{
		const FName Elite = WaveNow % 2 ? FName("SurferNoodles") : FName("RubberSurfer");
		FSurfer& Big = Send(Elite, Ahead(45.f, 3.f), 1.f + .12f * WaveNow);
		Big.bChestCarrier = true; Big.Size *= 1.45f;
		NextElite = Time + 30.f;
	}
	const float Minute = Time / 60.f;
	const bool bStress = Test && Test->Crowd > 0;
	const float Rate = bStress ? 450.f : (5.f + FMath::Min(60.f, Minute * 6.f)) * TripSettings::Density;
	AddTime = FMath::Min(10.f, AddTime + Dt * Rate * (bBreath ? .12f : 1.f));
	const int32 Target = bStress ? Test->Crowd : FMath::Min(TripSettings::Limit, int32((38.f + 1.65f * Time) * TripSettings::Density));
	while (AddTime >= 1.f && Surfers->Alive() < Target)
	{
		AddTime -= 1.f;
		// A fan ahead of a moving car, a circle around one that stops. Keep the little ones coming.
		const float Speed = Buggy->GetState().Velocity.Size2D();
		const float Arc = Speed < 450.f || Dice.FRand() < .2f ? 180.f : 48.f;
		const float Angle = Dice.FRandRange(-Arc, Arc) * UE_PI / 180.f;
		const float R = Dice.FRandRange(23.f, 48.f) + FMath::Min(Speed * .005f, 20.f);
		const FName Kind = WaveNow >= 2 && Dice.FRand() < .09f ? FName("CarHunter") :
			(Dice.FRand() < .25f ? FName("SmallSurfer") : FName("Surfer"));
		Send(Kind, Ahead(R * FMath::Cos(Angle), R * FMath::Sin(Angle)));
	}
}

void ARoadTrip::CrowdStep(float Dt)
{
	ACrowd& C = *Surfers;
	const FVector Here = Buggy->GetActorLocation(), Motion = Buggy->GetState().Velocity;
	C.Swinging = 0;
	C.Bosses.Reset();
	// Remove spent bodies before rebuilding the spatial index. Retiring a straggler never pays XP.
	for (int32 i = C.Surfers.Num() - 1; i >= 0; --i)
	{
		FSurfer& S = C.Surfers[i];
		if (!S.bDead || C.Clock() < S.GoneAt) continue;
		C.IdIndex.Remove(S.Id);
		C.Surfers.RemoveAtSwap(i, EAllowShrinking::No);
		if (i < C.Surfers.Num()) C.IdIndex.Add(C.Surfers[i].Id, i);
	}
	for (int32 i = 0; i < C.Surfers.Num(); ++i)
	{
		const FSurfer& S = C.Surfers[i];
		if (!S.bDead && S.Info->bBoss) C.Bosses.Add(i);
		if (!S.bDead && S.bSwinging) ++C.Swinging;
	}
	C.FillCells();
	for (FSurfer& S : C.Surfers)
	{
		S.Was = S.Pos; S.WasYaw = S.Yaw;
		Beat.Moves(S, Dt);
		S.MoodTime += Dt;
		S.Flash = FMath::Max(0.f, S.Flash - Dt * 5.f);
		if (!S.bDead && S.Burn > 0.f && S.BurnUntil > C.Clock() - Dt)
			C.Hurt(S, S.Burn * FMath::Min(Dt, float(S.BurnUntil - C.Clock() + Dt)), { S.BurnBy, NAME_None });
		if (S.bDead || S.Mood == ESurferMood::Fly) { C.MoveFlying(S, Dt); continue; }
		if (S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Ride)
		{
			C.Move(S, Dt);
			continue;
		}
		MoveHunter(S, Dt, Here, Motion);
	}
	C.FillCells();
}

void ARoadTrip::MoveHunter(FSurfer& S, float Dt, const FVector& CarAt, const FVector& Motion)
{
	ACrowd& C = *Surfers;
	const double Now = C.Clock();
	if (S.Mood == ESurferMood::Slide)
	{
		S.Pos += S.Vel * Dt;
		S.Pos.Z = FloorAt(S.Flat());
		S.Vel = S.Vel.GetSafeNormal2D() * FMath::Max(0., S.Vel.Size2D() - 1500. * Dt);
		if (S.Vel.IsNearlyZero()) C.SetMood(S, ESurferMood::GetUp);
		return;
	}
	if (S.Mood == ESurferMood::GetUp && S.MoodTime < .42f) { C.Play(S, ESurferClip::GetUp); return; }
	if (Now < S.StopUntil || Now < S.FrozenUntil || Now < S.StaggerUntil) { C.Play(S, S.StopClip); return; }
	if (S.Mood != ESurferMood::Chase) C.SetMood(S, ESurferMood::Chase);
	const FVector2f To(CarAt.X - S.Pos.X, CarAt.Y - S.Pos.Y);
	const float Dist = To.Size();
	S.Left = Dist * .01f;
	if (Dist > 12800.f)
	{
		const FVector2f P = Ahead(Dice.FRandRange(57.f, 85.f), Dice.FRandRange(-41.f, 41.f));
		S.Pos = S.Was = FVector(P.X, P.Y, FloorAt(P));
		S.bSwinging = false;
		return;
	}
	const bool bRunner = S.Id == HuntId && RushLeft > 0.f;
	if (S.bSwinging || (!bRunner && Now >= S.NextAttack && Dist < 650.f && GapToCar(S.Pos) < S.Info->AttackRange * 100.f))
	{
		C.Swing(S, Dt, true);
		return;
	}
	const FVector2f Travel(Motion.X, Motion.Y);
	const float Lead = S.Info->bHuntsCar ? 1.1f : S.Look * .85f;
	FVector2f Way = (To + Travel * FMath::Min(Lead, Dist / 2400.f)).GetSafeNormal();
	float Pace = S.Info->Speed * 100.f * S.WalkShare(Now) * TripSettings::Speed;
	const bool bRow = S.bRodeToCar && S.SoftUntil > Now;
	if (bRow)
	{
		Way = FVector2f(S.Vel.X, S.Vel.Y).GetSafeNormal();
		Pace = 1350.f;
	}
	else if (bRunner)
	{
		Way = -To.GetSafeNormal().GetRotated(30.f * FMath::Sin(News.RoundSeconds * 2.f));
		Pace = FMath::Clamp(float(Motion.Size2D()) * .73f, 520.f, 1450.f);
	}
	else if (S.Info->bBoss)
	{
		if (News.RoundSeconds >= NextDash)
		{
			Dash = Way;
			DashTime = 2.25f;
			NextDash = News.RoundSeconds + 6.f;
			Effects->Ring(S.Pos, 650.f, FLinearColor(1.f, .18f, .03f), .7f);
		}
		if (DashTime > 0.f)
		{
			DashTime -= Dt;
			Way = Dash;
			Pace = DashTime > 1.55f ? 0.f : 3300.f;
		}
		else Pace = FMath::Max(Pace, FMath::Min(2650.f, Dist * .62f));
	}
	else
	{
		if (S.Info->bHuntsCar) Pace *= 1.35f;
		if (Now < S.WrongUntil || S.BackLeft > 0.f) { Way *= -1.f; S.BackLeft -= Pace * Dt * .01f; }
		FVector2f Apart = FVector2f::ZeroVector;
		C.Near(S.Flat(), 125.f, [&](const FSurfer& Other)
		{
			if (Other.Id == S.Id) return;
			const FVector2f Gap = S.Flat() - Other.Flat();
			const float Len = FMath::Max(1.f, Gap.Size());
			Apart += Gap * ((125.f - Len) / (125.f * Len));
		});
		Way = (Way + Apart * 1.8f).GetSafeNormal();
	}
	S.Vel = FVector(Way.X * Pace, Way.Y * Pace, 0.);
	if (TripSettings::bPowers && Land->AllZones()[ZoneIndex].Name == "Airport" && Dist < 3000.f)
		S.Vel.X += Buggy->GetState().bBoosting ? -1150. : 490.;
	S.Pos += S.Vel * Dt;
	S.Pos.Z = FloorAt(S.Flat());
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	C.Play(S, bRow ? ESurferClip::Ride : ESurferClip::Run, FMath::Clamp(Pace / 600.f, .5f, 1.8f));
}
