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
	const FEnemyInfo& Info = FGameData::Get().Enemy(Enemy);
	if (!Info.bBoss && Info.Health > 20.f) Tough *= ToughNow();
	else if (Info.Name == "Surfer") Tough *= FMath::Max(1.f, ToughNow() * .5f);
	FSurfer& S = Surfers->Spawn(Enemy, 0, 0, 0, Tough, (1.f + .05f * (WaveNow - 1) * WaveNow) * (Info.bBoss ? .4f + .2f * BossCount : 1.f));  // the first boss teaches, the later ones hurt
	S.Pos = S.Was = FVector(Where.X, Where.Y, FloorAt(Where));
	S.Yaw = S.WasYaw = (Buggy->GetActorLocation() - S.Pos).Rotation().Yaw;
	// They climb out of the ground, so nobody is simply there from one picture to the next.
	S.Mood = Info.bBoss ? ESurferMood::Chase : ESurferMood::GetUp;
	S.MoodTime = 0.f;
	S.Left = FVector::Dist2D(S.Pos, Buggy->GetActorLocation()) * .01f;
	Foes.Sent(*this, S);
	return S;
}

float ARoadTrip::ToughNow() const
{
	const float Minutes = News.RoundSeconds / 60.f;
	// Upgrades multiply each other. From the fourth minute on the crowd has to do the same, or nobody reaches the car any more.
	return 1.f + TripSettings::Tough * ((1.f + .2f * Minutes + .13f * Minutes * Minutes) * FMath::Pow(1.4f, FMath::Max(0.f, Minutes - 3.5f)) - 1.f);
}

FName ARoadTrip::NextHunter()
{
	// The small ones never get tougher, so you feel how strong you've become. The others do, and more big ones walk among them.
	const float Minutes = News.RoundSeconds / 60.f, Roll = Dice.FRand();
	float Share = FMath::Clamp((Minutes - 1.f) * .025f, 0.f, .16f);
	if (Roll < Share) return "CarHunter";
	Share += FMath::Clamp((Minutes - 1.5f) * .03f, 0.f, .22f);
	if (Roll < Share) return Dice.FRand() < .7f ? "SurferNoodles" : "RubberSurfer";
	Share += FMath::Clamp((Minutes - 6.f) * .006f, 0.f, .03f);
	if (Roll < Share) return "SurferKitchen";
	return Dice.FRand() < .3f ? "SmallSurfer" : "Surfer";
}

void ARoadTrip::CrossRoad()
{
	// A row that rides across, a wall that stands in the way, or two packs that close in from both sides. All of them stay where they were sent:
	// read them, then swerve, jump or boost.
	const int32 Kind = News.RoundSeconds < 40.f ? 0 : Dice.RandRange(0, 2);
	const float Pace = float(Buggy->GetState().Velocity.Size2D() * .01);
	const float Side = Dice.FRand() < .5f ? -1.f : 1.f;
	const FVector2f F = Heading(*Buggy), Across(-F.Y * Side, F.X * Side);
	const auto Room = [this] { return Surfers->Alive() < TripSettings::Limit; };
	if (Kind == 0)
	{
		const int32 Wide = FMath::Min(5 + WaveNow, 14);
		const float Far = FMath::Max(Pace * 2.f, 18.f);
		const int32 Gap = Dice.RandRange(-Wide + 1, Wide - 1);
		for (int32 i = -Wide; i <= Wide && Room(); ++i)
		{
			if (FMath::Abs(i - Gap) <= 1) continue;
			FSurfer& Rider = Send("Surfer", Ahead(Far, Side * (i * 2.1f - 27.f)));
			Rider.Mood = ESurferMood::Chase;
			Rider.Vel = FVector(Across.X * 1350., Across.Y * 1350., 0.);
			Rider.SoftUntil = Surfers->Clock() + 3.8;
			Rider.bRodeToCar = true;
		}
		Say(TEXT("Crossing wave   /   Aim for the gap or jump it"));
	}
	else if (Kind == 1)
	{
		// Bent around the car, so turning late doesn't help. The gap is on one side.
		const int32 Wide = FMath::Min(9 + WaveNow, 20), Gap = Dice.RandRange(-Wide + 3, Wide - 3);
		const float Far = FMath::Max(Pace * 2.6f, 34.f);
		for (int32 Row = 0; Row < (WaveNow > 3 ? 3 : 2); ++Row) for (int32 i = -Wide; i <= Wide && Room(); ++i)
		{
			if (FMath::Abs(i - Gap) <= 2) continue;
			const float Angle = i * 1.7f / Far, R = Far + Row * 1.8f;
			FSurfer& Linked = Send(Row == 1 && WaveNow > 2 ? "SurferNoodles" : "Surfer", Ahead(R * FMath::Cos(Angle), R * FMath::Sin(Angle)));
			Linked.StopUntil = Surfers->Clock() + 2.8;
			Linked.StopClip = ESurferClip::Cheer;
		}
		Say(TEXT("Human wall   /   Boost straight through"));
	}
	else
	{
		const int32 Each = FMath::Min(5 + 4 * WaveNow, 50);
		const float Far = FMath::Max(Pace * 2.3f, 26.f);
		for (int32 i = 0; i < Each * 2 && Room(); ++i)
		{
			const float R = 7.f * FMath::Sqrt(Dice.FRand()), A = Dice.FRand() * 2.f * UE_PI;
			Send(i % 9 == 8 && WaveNow > 2 ? "CarHunter" : "Surfer", Ahead(Far + R * FMath::Cos(A), (i % 2 ? 1.f : -1.f) * 17.f + R * FMath::Sin(A)));
		}
		Say(TEXT("They're closing in from both sides"));
	}
}

void ARoadTrip::SkipToBoss()
{
	if (BossId || IsOver()) return;
	static const FName Names[] = { "SurfVan", "SharkRider", "BoardGiant", "SurferKing" };
	FSurfer& Boss = Send(Names[BossCount % UE_ARRAY_COUNT(Names)], Ahead(58.f), TripSettings::BossTough * 8.f * FMath::Pow(4.f, float(BossCount)));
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
	const float Rate = bStress ? 450.f : FMath::Min(200.f, 5.5f + 5.f * Minute + 2.4f * Minute * Minute) * TripSettings::Density;
	AddTime = FMath::Min(20.f, AddTime + Dt * Rate * (bBreath ? .12f : 1.f));
	const int32 Target = bStress ? Test->Crowd : FMath::Min(TripSettings::Limit, int32((40.f + .7f * Time + .0065f * Time * Time) * TripSettings::Density));
	while (AddTime >= 1.f && Surfers->Alive() < Target)
	{
		AddTime -= 1.f;
		// A fan ahead of a moving car, a circle around one that stops. Keep the little ones coming.
		const float Speed = Buggy->GetState().Velocity.Size2D();
		const float Arc = Speed < 450.f || Dice.FRand() < .2f ? 180.f : 48.f;
		const float Angle = Dice.FRandRange(-Arc, Arc) * UE_PI / 180.f;
		const float R = Dice.FRandRange(30.f, 52.f) + FMath::Min(Speed * .01f, 25.f);
		const FName Kind = NextHunter();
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
	// Whoever the car has left behind turns up ahead of it again.
	const bool bBehind = Dist > 6500.f && To.X * Motion.X + To.Y * Motion.Y > 0. && Motion.SizeSquared2D() > 700. * 700.;
	if (!S.Info->bBoss && S.Id != HuntId && (Dist > 12800.f || bBehind))
	{
		const FVector2f P = Ahead(Dice.FRandRange(50.f, 80.f), Dice.FRandRange(-38.f, 38.f));
		C.SetMood(S, ESurferMood::GetUp);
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
	// Belts carry the crowd too, and nobody walks through a house.
	if (TripSettings::bPowers && Dist < 9000.f)
	{
		const FVector2f Belt = Land->Belt(FVector2D(S.Pos)) * TripSettings::Belts * 100.f;
		S.Vel.X += Belt.X;
		S.Vel.Y += Belt.Y;
	}
	S.Pos += S.Vel * Dt;
	Ground->PushOut(S.Pos, S.Info->bBoss ? 200.f : 60.f);
	S.Pos.Z = FloorAt(S.Flat());
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	C.Play(S, bRow ? ESurferClip::Ride : ESurferClip::Run, FMath::Clamp(Pace / 600.f, .5f, 1.8f));
}

void FTripFoes::Start(ARoadTrip&) {}
void FTripFoes::Step(ARoadTrip&, float) {}
void FTripFoes::Sent(ARoadTrip&, FSurfer&) {}
