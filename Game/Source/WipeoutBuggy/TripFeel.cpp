// What a trip feels like in the hands: driving into a crowd kicks back, a streak of hits is called out and pays, stars ring higher in a row, and nobody is jumped on right after the cards.
#include "RoadTrip.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "SoundBoard.h"
#include "TripSettings.h"

namespace
{
	struct FStreak { int32 From; const TCHAR* Name; };
	constexpr FStreak Streaks[] = { { 10, TEXT("Speed bumps") }, { 25, TEXT("Beach cleaner") }, { 50, TEXT("Human bowling") }, { 100, TEXT("Rush hour") }, { 200, TEXT("Traffic jam") },
		{ 400, TEXT("Natural disaster") }, { 800, TEXT("King of the road") } };
	constexpr float CallTime = 1.7f;
}

void ARoadTrip::FeelRams(int32 Many, float Dt)
{
	Feel.CallLeft = FMath::Max(Feel.CallLeft - Dt, 0.f);
	Feel.KickWait -= Dt;
	if (Chain == 0) Feel.Step = 0;
	if (Many <= 0 || !Buggy) return;
	// One is a bump, a whole row is a crash. Ploughing on through a crowd doesn't shake without end.
	Feel.Hits += Many;
	if (Feel.KickWait <= 0.f)
	{
		if (TripSettings::RamShows > 0.f) Buggy->Shake(FMath::Min((.07f + .035f * Feel.Hits) * TripSettings::RamShows, .5f));
		Feel.KickWait = .16f; Feel.Hits = 0;
	}
	while (TripSettings::Streaks > 0.f && Feel.Step < UE_ARRAY_COUNT(Streaks) && Chain >= Streaks[Feel.Step].From)
	{
		const FStreak& Is = Streaks[Feel.Step++];
		Feel.Call = Is.Name;
		Feel.Paid = FMath::Max(1, FMath::RoundToInt(Is.From * .5f * TripSettings::Streaks));
		Feel.CallLeft = CallTime;
		TakeStars(Feel.Paid, 0);
		Buggy->AddBoost(.15f);
		if (Sounds) Sounds->Play(Feel.Step > 3 ? "TripStreakBig" : "TripStreak", nullptr, 1.f, 1.f + .05f * Feel.Step);
		Effects->Confetti(Buggy->GetActorLocation() + FVector(0., 0., 220.), 8 + 5 * Feel.Step);
	}
}

/** Stars that come right after each other climb a scale and come down again, an octave at most, and start over after a pause. */
void ARoadTrip::HearStar()
{
	if (!TripSettings::bStarScale) { Super::HearStar(); return; }
	const double Now = Surfers->Clock();
	Feel.Note = Now - Feel.StarAt < .45 && Now >= Feel.StarAt ? (Feel.Note + 1) % 30 : 0;
	Feel.StarAt = Now;
	static constexpr int32 Scale[] = { 0, 2, 4, 7, 9 };
	// It climbs every third star, so a small handful is a step or two and only a real haul gets to the top.
	const int32 At = (Feel.Note <= 15 ? Feel.Note : 30 - Feel.Note) / 3;
	if (Sounds) Sounds->Play("XpPickup", nullptr, 1.f, FMath::Pow(2.f, (Scale[At % 5] + 12 * (At / 5)) / 12.f));
}

/** The cards are gone and the world starts again. Whoever stood right at the car stumbles back, and for a moment nothing hurts. */
void ARoadTrip::Breathe()
{
	if (TripSettings::Breather <= 0.f || !Buggy || !Surfers) return;
	Feel.SafeUntil = Surfers->Clock() + TripSettings::Breather;
	const FVector At = Buggy->GetActorLocation();
	const FVector2f C(At.X, At.Y);
	int32 Many = 0;
	for (FSurfer* S : Surfers->Gather(C, 800.f))
	{
		if (S->Info->bBoss || S->Id == HuntId || S->Mood != ESurferMood::Chase) continue;
		const FVector2f Out = (S->Flat() - C).GetSafeNormal() * 700.f;
		Surfers->KnockDown(*S, FVector(Out.X, Out.Y, 420.));
		++Many;
	}
	if (!Many) return;
	Effects->Ring(FVector(At.X, At.Y, FloorAt(C) + 50.f), 800.f, FLinearColor(1.f, .75f, .1f), .35f);
	Noise2D("TripPush");
}

void ARoadTrip::CarLightDraw(float Dt)
{
	if (!Buggy || IsOver()) { USoundBoard::CrowdEase = 0.f; return; }
	const FVector At = Buggy->GetActorLocation();
	int32 Many = 0;
	Surfers->Near(FVector2f(At.X, At.Y), 1400.f, [&Many](const FSurfer&) { ++Many; });
	CarCrowd = FMath::FInterpTo(CarCrowd, FMath::Clamp(Many / 30.f, 0.f, 1.f), Dt, 2.f);
	USoundBoard::CrowdEase = FMath::Clamp(CarCrowd * TripSettings::CrowdEase, 0.f, 1.f);
	if (TripSettings::CarLight <= 0.f) return;
	const float Bright = (.03f + .67f * CarCrowd) * TripSettings::CarLight;
	const FVector On(At.X, At.Y, FloorAt(FVector2f(At.X, At.Y)) + 5.);
	Effects->Disc(On, 400.f, FLinearColor(.02f, .5f, .55f), FMath::Min(Bright * .8f, 1.f));
	Effects->Disc(On + FVector(0, 0, 3), 350.f, FLinearColor(1.f, .96f, .8f), FMath::Min(Bright, 1.f));
}
