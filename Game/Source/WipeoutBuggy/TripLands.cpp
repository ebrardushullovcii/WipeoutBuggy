// What only one land of Road Trip can do to a car: the surf on the coast, the gates of the dam, an avalanche in the snow. Each one is on the ground first, and each has its own way out.
// data/trip_minutes.csv says in which minutes they come, and F1 can send them anywhere.
#include "TripFoes.h"
#include "BuggyPawn.h"
#include "CrowdClothes.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TripSound.h"

namespace
{
	struct FShow { FName Name; const TCHAR* Line; int32 Beats; float Every; };
	const FShow Shows_[] = {
		{ "BigWaves", TEXT("Surf's up!   /   Through the gap"), 4, 1.9f },
		{ "OpenGates", TEXT("They open the gates!   /   To the dry side"), 5, 1.75f },
		{ "Rockfall", TEXT("Rockfall!   /   Keep turning"), 14, .38f },
		{ "Broadside", TEXT("Broadside!   /   Through the gap"), 4, 1.5f },
		{ "Popcorn", TEXT("The field is popping!   /   Kernels are worth stars"), 26, .2f },
		{ "Landing", TEXT("Cleared for landing!   /   Off the runway"), 3, 2.9f },
		{ "Avalanche", TEXT("Avalanche behind you!   /   Boost ahead of it or get out to the side"), 15, .46f },
		{ "Meteors", TEXT("Meteors!   /   Away from where you're going"), 5, 1.35f } };
	const FShow* Find(FName What) { for (const FShow& S : Shows_) if (S.Name == What) return &S; return nullptr; }
}

bool FTripFoes::StartShow(ARoadTrip& Trip, FName What)
{
	const FShow* Info = Find(What);
	// One at a time, and never on top of a boss: his own moves are enough to read.
	if (!Info || Show.Left > 0 || Trip.BossId || Trip.Shows.IsOn()) return false;
	const FVector2f F = (Trip.Ahead(10.f) - Trip.Ahead(0.f)).GetSafeNormal();
	Show = FTripLandMove();
	Show.Turn = Trip.Dice.FRand() < .5f ? -1.f : 1.f;
	Show.What = What; Show.Left = Info->Beats; Show.Way = F; Show.At = Soon(Trip, 0.f); Show.Time = .4f;
	Trip.Say(Info->Line);
	TripSound::LandHazard(Trip, What);
	return true;
}

void FTripFoes::MoveShow(ARoadTrip& Trip, float Dt)
{
	if (Show.Left <= 0) return;
	if ((Show.Time -= Dt) > 0.f) return;
	using EKind = FTripDanger::EKind;
	const FShow& Info = *Find(Show.What);
	const int32 i = Info.Beats - Show.Left--;
	Show.Time += Info.Every;
	const FVector2f Here = Soon(Trip, 0.f), F = (Trip.Ahead(10.f) - Trip.Ahead(0.f)).GetSafeNormal(), Side(-F.Y, F.X);
	const float Warn = TripSettings::Warning;
	FRandomStream& Dice = Trip.Dice;
	if (Show.What == "BigWaves")
	{
		// A wave across the whole way, with one hole to drive through.
		const FVector2f Hole = Soon(Trip, 1.7f * Warn) + F * 300.f + Side * Dice.FRandRange(-900.f, 900.f);
		for (const float Turn : { -1.f, 1.f }) Lane(Trip, Hole + Side * (Turn * 480.f), Side * Turn, 3400.f, 300.f, 1.7f, "BigWaves", 0).Damage = 10.f;
	}
	else if (Show.What == "OpenGates")
	{
		// Half of the land goes under, then the other half.
		const float Turn = i % 2 ? -Show.Turn : Show.Turn;
		for (int32 k = 0; k < 3; ++k) Lane(Trip, Here + Side * (Turn * (380.f + k * 720.f)) - F * 1200.f, F, 6400.f, 340.f, 1.6f, "OpenGates", 0).Damage = 7.f;
	}
	else if (Show.What == "Rockfall")
	{
		const FVector2f To = Soon(Trip, 1.4f * Warn) + Side * Dice.FRandRange(-850.f, 850.f) + F * Dice.FRandRange(-300.f, 500.f);
		Throw(Trip, FVector(To.X + Side.X * 1500.f, To.Y + Side.Y * 1500.f, Trip.FloorAt(To) + 2600.f), To, 1.4f, 340.f, 8.f, "Rockfall", 0);
	}
	else if (Show.What == "Broadside")
	{
		// From the side, a row across the way with a gap.
		const FVector2f Middle = Soon(Trip, 1.7f * Warn), From = Middle + Side * (i % 2 ? 5200.f : -5200.f);
		const int32 Gap = Dice.RandRange(-2, 2);
		for (int32 k = -5; k <= 5; ++k) if (k != Gap && k != Gap + 1)
			Throw(Trip, FVector(From.X, From.Y, Trip.FloorAt(From) + 400.f), Middle + Side * ((k - .5f) * 540.f), 1.7f, 300.f, 9.f, "Broadside", 0);
		Trip.Noise("MelonThrow", FVector(From.X, From.Y, Trip.FloorAt(From)));
	}
	else if (Show.What == "Popcorn")
	{
		const float A = Dice.FRand() * UE_TWO_PI, R = FMath::Sqrt(Dice.FRand()) * 2300.f;
		const FVector2f To = Soon(Trip, 1.3f * Warn) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
		Mark(Trip, EKind::Circle, To, 250.f, 1.2f, 5.f, "Popcorn", 0);
		const FVector At(To.X, To.Y, Trip.FloorAt(To));
		Trip.Drops.Add({ At, 1.f + .3f * Trip.Heat(), 0.f, -1.f, At });
	}
	else if (Show.What == "Landing")
	{
		// The runway lies across the way. The plane needs all of it, and loses some luggage.
		const FVector2f Meet = Soon(Trip, 2.3f * Warn), Way = (Side * (Dice.FRand() < .5f ? -1.f : 1.f) + F * Dice.FRandRange(-.5f, .5f)).GetSafeNormal();
		Lane(Trip, Meet - Way * 5200.f, Way, 10400.f, 820.f, 2.3f, "Landing", 0).Damage = 11.f;
		for (int32 k = 0; k < 5; ++k) Mark(Trip, EKind::Circle, Meet + Way * ((k - 2) * 1500.f + Dice.FRandRange(-400.f, 400.f)) + FVector2f(-Way.Y, Way.X) * (Dice.FRand() < .5f ? -1350.f : 1350.f), 300.f, 2.9f, 7.f, "Landing", 0);
		TripSound::Play2D(Trip, "HazardLanding", .7f);
	}
	else if (Show.What == "Avalanche")
	{
		// It runs straight on, a bit faster than a car without boost.
		const FVector2f Across(-Show.Way.Y, Show.Way.X), At = Show.At + Show.Way * (-3300.f + i * 800.f);
		Lane(Trip, At - Across * 2300.f, Across, 4600.f, 420.f, 1.f, "Avalanche", 0).Damage = 12.f;
	}
	else if (Show.What == "Meteors")
	{
		// The stone, and then the ring around its crater.
		const FVector2f To = Soon(Trip, 1.7f * Warn);
		Throw(Trip, FVector(To.X - F.X * 2500.f, To.Y - F.Y * 2500.f, Trip.FloorAt(To) + 4200.f), To, 1.7f, 820.f, 9.f, "Meteors", 0);
		Mark(Trip, EKind::Donut, To, 1550.f, 2.35f, 6.f, "Meteors", 0).Length = 860.f;
	}
}

void ARoadTrip::Dress() { FCrowdClothes::Travel(TripSettings::bLandClothes && Land ? Land->AllZones()[Land->MainLand()].Name : NAME_None); }
