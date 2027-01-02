#include "TripMoney.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripSettings.h"
#include "TripSound.h"

float FTripMoney::Worth(const ARoadTrip& Trip) { return .5f + Trip.News.RoundSeconds / 60.f * .06f; }

void FTripMoney::Trail(ARoadTrip& Trip)
{
	// A bend or a slalom ahead of the car, so following it is a small drive of its own.
	const int32 Many = Trip.Dice.RandRange(8, 12);
	const float Side = Trip.Dice.FRandRange(-9.f, 9.f), Bend = Trip.Dice.FRandRange(-14.f, 14.f), Swing = Trip.Dice.FRand() < .4f ? 3.5f : 0.f;
	const float First = FMath::Max(24.f, float(Trip.Buggy->GetState().Velocity.Size2D()) * .018f);
	for (int32 i = 0; i < Many; ++i)
	{
		const float A = float(i) / Many;
		const FVector2f P = Trip.Ahead(First + i * 3.6f, Side + Bend * A * A + Swing * FMath::Sin(i * .9f));
		FTripCoin C; C.At = FVector(P.X, P.Y, Trip.FloorAt(P)); C.Worth = Worth(Trip);
		Coins.Add(C);
	}
}

void FTripMoney::Burst(ARoadTrip& Trip, const FVector& At, int32 Many, float Metres)
{
	for (int32 i = 0; i < Many; ++i)
	{
		const float A = 2.f * UE_PI * i / Many, R = Metres * 100.f * (i % 2 ? 1.f : .6f);
		const FVector2f P(At.X + R * FMath::Cos(A), At.Y + R * FMath::Sin(A));
		FTripCoin C; C.At = FVector(P.X, P.Y, Trip.FloorAt(P)); C.Worth = Worth(Trip);
		Coins.Add(C);
	}
}

void FTripMoney::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	const FVector Car = Trip.Buggy->GetActorLocation();
	if ((NextTrail -= Dt) <= 0.f) { NextTrail = Trip.Dice.FRandRange(14.f, 20.f); Trail(Trip); }
	if (Trip.BossCount > Bosses) { Bosses = Trip.BossCount; Burst(Trip, BossAt, FMath::RoundToInt(16.f * (1.f + Meta.Sum("BossMoney"))), 9.f); }
	if (const FSurfer* Boss = Trip.Surfers->Find(Trip.BossId)) BossAt = Boss->Pos;
	if (const FSurfer* Thief = Trip.Surfers->Find(Trip.HuntId)) { ThiefAt = Thief->Pos; bThief = true; }
	else if (bThief) { bThief = false; if (Trip.RushLeft > 0.f) Burst(Trip, ThiefAt, 8, 5.f); }
	if (Trip.Chests->Opened > Chests) { Chests = Trip.Chests->Opened; Burst(Trip, Car, 5, 7.f); }

	const float Reach = (3.2f + Trip.Weapons->Power().PickupRadius * .6f) * 100.f;
	for (int32 i = Coins.Num() - 1; i >= 0; --i)
	{
		FTripCoin& C = Coins[i];
		C.Age += Dt;
		if (C.Fly < 0.f)
		{
			if (FVector::Dist2D(C.At, Car) < Reach && FMath::Abs(C.At.Z - Car.Z) < 700.f) { C.Fly = 0.f; C.From = C.At; }
			else if (C.Age > 45.f) Coins.RemoveAtSwap(i);
			continue;
		}
		C.Fly += Dt * 5.f;
		const float A = FMath::Min(C.Fly, 1.f);
		C.At = FMath::Lerp(C.From, Car, A * A) + FVector(0, 0, 130.f * FMath::Sin(A * UE_PI));
		if (A < 1.f) continue;
		Pay(Trip, Meta, C);
		TripSound::Play2D(Trip, "CoinPickup");
		Coins.RemoveAtSwap(i);
	}
}

void FTripMoney::Pay(ARoadTrip& Trip, FTripMeta& Meta, const FTripCoin& C) { Meta.Count("Money", C.Worth * (1.f + Meta.Sum("Money") + Meta.AtHome()) * TripSettings::MoneyRate * Trip.Journey.MoneyNow()); }

void FTripMoney::Collect(ARoadTrip& Trip, FTripMeta& Meta)
{
	for (const FTripCoin& C : Coins) Pay(Trip, Meta, C);
	Coins.Reset();
}

void FTripMoney::Draw(ARoadTrip& Trip) const
{
	const float Clock = float(Trip.Surfers->Clock());
	for (const FTripCoin& C : Coins)
	{
		if (C.Age > 41.f && FMath::Fmod(C.Age, .5f) < .2f) continue;
		// A coin is a very short, thick beam that turns.
		const float Turn = Clock * 3.f + float(C.At.X) * .002f;
		const FVector P = C.At + FVector(0, 0, 85.), Way(FMath::Cos(Turn) * 7., FMath::Sin(Turn) * 7., 0.);
		Trip.Effects->Beam(P - Way, P + Way, 100.f, FLinearColor(1.f, .62f, .08f), 1.2f);
		Trip.Effects->Beam(P - Way * 1.25, P + Way * 1.25, 62.f, FLinearColor(1.f, .85f, .3f), 1.6f);
	}
}
