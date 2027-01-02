#include "TripJobs.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "FxField.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripSettings.h"
#include "TripTips.h"
#include "TripTables.h"

namespace
{
	TArray<FTripJobInfo> Lines;
	const FLinearColor OfferLight(1.f, .68f, .06f), TaskLight(.1f, .95f, .45f), ShowLight(1.f, .25f, .8f);
	/** Metres around a place that count as being there. */
	constexpr float Touch = 7.f, LightWide = 12.f;
}

const TArray<FTripJobInfo>& FTripJobs::All()
{
	if (Lines.Num()) return Lines;
	TripTables::Read(TEXT("trip_jobs.csv"), [](const FDataRow& R)
	{
		static const TCHAR* Kinds[] = { TEXT("Deliver"), TEXT("Collect"), TEXT("Rings"), TEXT("Ram"), TEXT("Clean"), TEXT("Drift"), TEXT("Follow"), TEXT("Air") };
		FTripJobInfo& J = Lines.AddDefaulted_GetRef();
		J.Name = R.Name("Name"); J.Prize = R.Name("Prize"); J.Title = R.Text("DisplayName"); J.Line = R.Text("Line"); J.Icon = R.Text("Icon");
		J.Need = R.Num("Need"); J.Seconds = R.Num("Seconds");
		const FString Kind = R.Text("Kind");
		for (int32 i = 0; i < UE_ARRAY_COUNT(Kinds); ++i) if (Kind == Kinds[i]) J.Kind = ETripTask(i);
		TArray<FString> Parts;
		R.Text("Lands").ParseIntoArray(Parts, TEXT("|"));
		for (const FString& Part : Parts) if (Part != TEXT("All")) J.Lands.Add(FName(*Part));
	});
	return Lines;
}

FString FTripJobs::PrizeTitle(FName Prize, bool bBig)
{
	if (Prize == "Chest") return bBig ? TEXT("Golden chest") : TEXT("Chest");
	if (Prize == "Stars") return bBig ? TEXT("Two levels") : TEXT("A whole level");
	if (Prize == "Repair") return bBig ? TEXT("Full repair and a chest") : TEXT("Full repair");
	return bBig ? TEXT("Lots of gas money") : TEXT("Gas money");
}

FString FTripJobs::Progress() const
{
	const FTripJobInfo* J = Info();
	if (!J) return FString();
	switch (J->Kind)
	{
	case ETripTask::Deliver: case ETripTask::Clean: return FString();
	case ETripTask::Drift: case ETripTask::Follow: case ETripTask::Air: return FString::Printf(TEXT("%.1f of %.0f s"), FMath::Min(Did, Need), Need);
	case ETripTask::Collect: case ETripTask::Rings: case ETripTask::Ram: break;
	}
	return FString::Printf(TEXT("%d of %d"), FMath::Min(FMath::FloorToInt(Did), FMath::RoundToInt(Need)), FMath::RoundToInt(Need));
}

FVector FTripJobs::Spot(const ARoadTrip& Trip, const FVector2f& At) const { return FVector(At.X, At.Y, Trip.FloorAt(At)); }

void FTripJobs::LeaveLand() { bOffered = bRunning = false; Places.Reset(); NextIn = First; }

void FTripJobs::Offer(ARoadTrip& Trip, FName Name)
{
	if (NextIn < 0.f) Dice.Initialize(Trip.Seed() * 31 + 7);
	const FName Here = Trip.Land->AllZones()[Trip.ZoneIndex].Name;
	TArray<int32> Can;
	for (int32 i = 0; i < All().Num(); ++i)
	{
		const FTripJobInfo& J = All()[i];
		if (Name.IsNone() ? i != Last && (J.Lands.IsEmpty() || J.Lands.Contains(Here)) : J.Name == Name) Can.Add(i);
	}
	if (Can.IsEmpty()) return;
	Which = Last = Can[Dice.RandRange(0, Can.Num() - 1)];
	bOffered = true; bRunning = false; Since = NextRing = 0.f;
	Places = { Spot(Trip, Trip.Ahead(Ahead, Dice.FRandRange(-18.f, 18.f))) };
	Trip.Noise2D("TripJobOffer");
}

void FTripJobs::Start(ARoadTrip& Trip)
{
	const FTripJobInfo* J = Info();
	if (!J) return;
	bOffered = false; bRunning = true; bInside = false;
	Did = Since = NextRing = 0.f; Need = J->Need; Full = J->Seconds;
	HealthWas = Trip.Health; RammedWas = Trip.Weapons->Hits.FindRef("Ram");
	const FVector Car = Trip.Buggy->GetActorLocation();
	const FVector2f At(Car.X, Car.Y);
	const float Yaw = FMath::DegreesToRadians(float(Trip.Buggy->GetActorRotation().Yaw));
	const auto Way = [](float Angle, float Metres) { return FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * (Metres * 100.f); };
	Places.Reset();
	switch (J->Kind)
	{
	case ETripTask::Deliver:
	{
		const float Far = Dice.FRandRange(230.f, 320.f);
		Places.Add(Spot(Trip, At + Way(Yaw + Dice.FRandRange(-.9f, .9f), Far)));
		Full = Far / 11.f + 8.f;
		break;
	}
	case ETripTask::Collect:
		// A loose ring around the car, so the order is up to the driver.
		for (int32 i = 0; i < FMath::RoundToInt(Need); ++i) Places.Add(Spot(Trip, At + Way(Yaw - 1.2f + 2.4f * (i + .5f) / Need + Dice.FRandRange(-.2f, .2f), Dice.FRandRange(55.f, 120.f))));
		break;
	case ETripTask::Rings:
	{
		FVector2f P = At;
		float Turn = Yaw;
		for (int32 i = 0; i < FMath::RoundToInt(Need); ++i) { Turn += Dice.FRandRange(-.55f, .55f); P += Way(Turn, 48.f); Places.Add(Spot(Trip, P)); }
		break;
	}
	case ETripTask::Follow: LightYaw = Yaw; Places.Add(Spot(Trip, At + Way(Yaw, 22.f))); break;
	case ETripTask::Ram: case ETripTask::Clean: case ETripTask::Drift: case ETripTask::Air: break;
	}
	Left = Full = Full * Time;
	Trip.Say(J->Title + TEXT("   /   ") + J->Line);
	Trip.Noise2D("TripJobStarts");
	Trip.Effects->Ring(Car, 1400.f, OfferLight, .5f);
}

void FTripJobs::Finish(ARoadTrip& Trip, bool bGood)
{
	const FTripJobInfo* J = Info();
	if (!J) return;
	bRunning = bOffered = false;
	Places.Reset();
	NextIn = Gap;
	if (!bGood)
	{
		++Failed;
		Trip.Say((J->Kind == ETripTask::Clean ? TEXT("That was a scratch   /   ") : TEXT("Too late   /   ")) + J->Title);
		Trip.Noise2D("TripJobFails");
		return;
	}
	const bool bBig = NextIsBig();
	++Done;
	Trip.Meta.Count("Jobs", 1.f);
	Trip.Meta.Count(FName(*(TEXT("Jobs@") + Trip.Land->AllZones()[Trip.ZoneIndex].Name.ToString())), 1.f);
	const FVector Car = Trip.Buggy->GetActorLocation();
	const auto Box = [&](bool bGold) { const FVector At = Spot(Trip, Trip.Ahead(26.f, 0.f)); if (bGold) Trip.Chests->DropGold(At); else Trip.Chests->Drop(At, false, 0.f, true); };
	if (J->Prize == "Chest") Box(bBig);
	else if (J->Prize == "Stars") Trip.TakeStars(float(FMath::Max(Trip.Need() - Trip.Xp, 1)) * (bBig ? 2.1f : 1.f) * Pay, 0);
	else if (J->Prize == "Repair") { Trip.HealCar(Trip.MaxHealth); if (bBig) Box(false); }
	else Trip.Meta.Money.Burst(Trip, Car + Trip.Buggy->GetActorForwardVector() * 2200., FMath::RoundToInt((bBig ? 40 : 18) * Pay), bBig ? 11.f : 7.f);
	Trip.Buggy->AddBoost(.5f);
	Trip.Effects->Confetti(Car + FVector(0., 0., 220.), bBig ? 40 : 22);
	Trip.Effects->Ring(Car, 1800.f, TaskLight, .6f);
	Trip.Say(TEXT("Job done   /   ") + PrizeTitle(J->Prize, bBig), true);
	Trip.Noise2D("TripJobDone");
}

void FTripJobs::Step(ARoadTrip& Trip, float Dt)
{
	if (NextIn < 0.f) { Dice.Initialize(Trip.Seed() * 31 + 7); NextIn = First; }
	const FVector Car = Trip.Buggy->GetActorLocation();
	const FBuggyState& State = Trip.Buggy->GetState();
	Since += Dt;
	if (bOffered)
	{
		if (Trip.Journey.IsOpen()) { bOffered = false; Places.Reset(); NextIn = Gap * .5f; return; }
		if (FVector::Dist2D(Car, Places[0]) < Wide * 100.f) { Start(Trip); return; }
		// Driven past: it's gone for now.
		if (Since > 45.f || FVector::Dist2D(Car, Places[0]) > (Ahead + 60.f) * 100.f) { bOffered = false; Places.Reset(); NextIn = Gap * .4f; }
		return;
	}
	if (!bRunning)
	{
		// Nobody starts a job with a boss around or about to come, or while the way on is open.
		if (!bOn || Trip.BossId || Trip.Journey.IsOpen() || Trip.RushLeft > 0.f) return;
		if (FTripTips::HoldsJobs(Trip) || (NextIn -= Dt) > 0.f) return;
		NextIn = 0.f;
		if (!Trip.bWonTrip && Trip.BossTime(Trip.BossCount) - Trip.News.RoundSeconds < 30.f) return;
		Offer(Trip);
		return;
	}
	const FTripJobInfo* J = Info();
	if (!J) { bRunning = false; return; }
	Left -= Dt;
	if (Left > 0.f && Left < 5.f && FMath::CeilToInt(Left) != FMath::CeilToInt(Left + Dt)) Trip.Noise2D("TripTick");
	const auto There = [&](const FVector& At, float Metres) { return FVector::Dist2D(Car, At) < Metres * 100.f; };
	switch (J->Kind)
	{
	case ETripTask::Deliver: if (There(Places[0], Touch + 2.f)) Did = Need; break;
	case ETripTask::Collect:
		for (int32 i = Places.Num() - 1; i >= 0; --i) if (There(Places[i], Touch)) { Trip.Effects->Ring(Places[i], 900.f, TaskLight, .4f); Places.RemoveAt(i); Did += 1.f; Trip.Noise2D("TripJobStep"); }
		break;
	case ETripTask::Rings:
		if (There(Places[0], Touch + 1.f)) { Trip.Effects->Ring(Places[0], 1100.f, TaskLight, .4f); Places.RemoveAt(0); Did += 1.f; Left = FMath::Min(Left + 5.5f * Time, Full * 1.4f); Trip.Buggy->AddBoost(.12f); Trip.Noise2D("TripJobRing"); }
		break;
	case ETripTask::Ram:
		// Somebody has to stand there: ten of them like pins, right where the car is going.
		if ((NextRing -= Dt) <= 0.f)
		{
			NextRing = 6.f;
			if (Trip.Surfers->Alive() + 10 <= TripSettings::Limit)
				for (int32 Row = 0; Row < 4; ++Row) for (int32 i = 0; i <= Row; ++i) Trip.Send("Surfer", Trip.Ahead(42.f + Row * 1.9f, (i - Row * .5f) * 2.2f));
		}
		Did = float(Trip.Weapons->Hits.FindRef("Ram") - RammedWas); break; // later in a trip few go down from one hit, so a hit counts
	case ETripTask::Clean:
		if (Trip.Health < HealthWas - .5f) { Finish(Trip, false); return; }
		HealthWas = Trip.Health;
		if (Left <= 0.f) Did = Need;
		break;
	case ETripTask::Drift: if (State.bDrifting && State.GroundedWheels > 0) Did += Dt; break;
	case ETripTask::Air: if (State.GroundedWheels == 0) Did += Dt; break;
	case ETripTask::Follow:
	{
		// It wanders ahead in bends and waits a little for whoever falls behind.
		LightYaw += Dt * .55f * FMath::Sin(Since * .7f);
		const float Behind = float(FVector::Dist2D(Car, Places[0])) * .01f, Speed = Behind > 40.f ? 3.f : 11.5f;
		const FVector2f P = FVector2f(Places[0].X, Places[0].Y) + FVector2f(FMath::Cos(LightYaw), FMath::Sin(LightYaw)) * (Speed * 100.f * Dt);
		Places[0] = Spot(Trip, P);
		bInside = There(Places[0], LightWide);
		if (bInside) Did += Dt;
		break;
	}
	}
	if (Did >= Need - .001f) Finish(Trip, true);
	else if (Left <= 0.f) Finish(Trip, false);
}

void FTripJobs::Draw(ARoadTrip& Trip) const
{
	const FTripJobInfo* J = Info();
	if (!J || Places.IsEmpty() || (!bOffered && !bRunning)) return;
	const float Clock = float(Trip.Surfers->Clock()), Beat = .5f + .5f * FMath::Sin(Clock * 5.f);
	const bool bLight = bRunning && J->Kind == ETripTask::Follow;
	for (int32 i = 0; i < Places.Num(); ++i)
	{
		// In a row only the next two count, and the second one is fainter.
		if (bRunning && J->Kind == ETripTask::Rings && i > 1) break;
		const bool bNext = i == 0 || J->Kind != ETripTask::Rings;
		const FVector At = Places[i] + FVector(0., 0., 30.);
		const FLinearColor Color = bOffered ? OfferLight : bLight ? ShowLight : TaskLight;
		const float R = (bOffered ? Wide : bLight ? LightWide : Touch) * 100.f;
		Trip.Effects->Disc(At, R, Color, bNext ? .26f + .12f * Beat : .12f);
		Trip.Effects->Disc(At, R * (.35f + .5f * FMath::Frac(Clock * .7f)), Color, bNext ? .2f : .08f);
		Trip.Effects->Beam(At, At + FVector(0., 0., bNext ? 3200. : 1600.), bNext ? 150.f + 30.f * Beat : 80.f, Color, bNext ? .55f : .25f);
	}
}
