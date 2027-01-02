// How a boss comes and how it goes. Both are the big moments of a trip, so for a second or two nothing else gets in their way.
#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "TripSettings.h"
#include "TripSound.h"

namespace
{
	const FLinearColor Alarm(1.f, .18f, .03f), Gold(1.f, .75f, .1f);
	constexpr float WaveSpeed = 3400.f; // cm a second
}

void ARoadTrip::BossLands(FSurfer& S, const FString& Line)
{
	if (!TripSettings::bBossShow) return;
	Moment = FTripMoment();
	Moment.Title = S.Info->DisplayName; Moment.Line = Line; Moment.Who = S.Info->Name;
	Moment.SignLeft = 2.6f;
	NoticeLeft = 6.f; // the advice stays in the corner when the big sign is gone
	const FVector Floor(S.Pos.X, S.Pos.Y, FloorAt(S.Flat()) + 40.f);
	for (int32 i = 0; i < 3; ++i) Effects->Ring(Floor, 500.f + 450.f * i, Alarm, .5f + .25f * i);
	Effects->Burst(Floor, 40, 900.f, Alarm, Gold);
	Buggy->Shake(.55f);
	// Whoever stands where it lands makes room.
	for (FSurfer* O : Surfers->Gather(S.Flat(), 1100.f))
	{
		if (O->Id == S.Id || O->Info->bBoss) continue;
		const FVector2f Out = (O->Flat() - S.Flat()).GetSafeNormal() * 800.f;
		Surfers->KnockDown(*O, FVector(Out.X, Out.Y, 600.));
	}
}

void ARoadTrip::BossFalls(const FString& Name, const FString& Line)
{
	if (!TripSettings::bBossShow) return;
	const FVector At = Moment.At;
	Moment.Title = Name + TEXT(" is down!"); Moment.Line = Line; Moment.bGood = true; Moment.bMerge = false;
	Moment.SignLeft = 2.2f;
	Moment.SlowLeft = TripSettings::BossSlow * SlowPace;
	Moment.HoldLeft = TripSettings::BossHold;
	Moment.Wave = 0.f;
	NoticeLeft = 0.f;
	Hurts.Reset();
	// What the boss had still thrown doesn't come down any more.
	const FName Its = Moment.Who;
	if (!Surfers->Find(BossId)) Foes.Dangers.RemoveAll([Its](const FTripDanger& D) { return D.By == Its; });
	Effects->Confetti(At + FVector(0., 0., 300.), 60);
	Effects->Burst(At + FVector(0., 0., 150.), 70, 1500.f, Gold, FLinearColor(1.f, .95f, .7f), 1.f);
	Buggy->Shake(.8f);
	TripSound::BossDefeat(*this, Its);
}

void ARoadTrip::MergeLands()
{
	const FName Is = Merged;
	Merged = NAME_None;
	if (!TripSettings::bBossShow || BossId || Moment.SignLeft > 0.f) return;
	const FLoadout& Load = Weapons->Load;
	const FRecipe* From = Load.Recipe(Is);
	const FWeaponInfo* Info = Load.Weapon(Is);
	if (!From || !Info) return;
	const FWeaponInfo* A = Load.Weapon(From->Weapon1), *B = Load.Weapon(From->Weapon2);
	Moment = FTripMoment();
	Moment.Who = Is; Moment.bGood = Moment.bMerge = true;
	Moment.Title = Info->DisplayName + TEXT("!");
	if (A && B) Moment.Line = A->DisplayName + TEXT(" and ") + B->DisplayName.Left(1).ToLower() + B->DisplayName.Mid(1) + TEXT(" are one weapon now");
	Moment.SignLeft = 2.2f;
	Moment.At = Buggy->GetActorLocation();
	Moment.Wave = 0.f; // it clears the road once, to show what has just come
	Effects->Confetti(Moment.At + FVector(0., 0., 250.), 40);
	Buggy->Shake(.5f);
}

/** The wave that runs through the crowd from where the boss stood. Then everything it left behind comes to the car. */
void ARoadTrip::MomentStep(float Dt)
{
	if (!Merged.IsNone()) MergeLands();
	if (const FSurfer* B = Surfers->Find(BossId)) { Moment.At = B->Pos; Moment.Name = B->Info->DisplayName; }
	Moment.SignLeft = FMath::Max(Moment.SignLeft - Dt / Pace(), 0.f);
	Moment.HoldLeft = FMath::Max(Moment.HoldLeft - Dt, 0.f);
	if (Moment.Wave >= 0.f)
	{
		const float Was = Moment.Wave, Far = TripSettings::BossWave * 100.f;
		Moment.Wave += WaveSpeed * Dt;
		const FVector2f C(Moment.At.X, Moment.At.Y);
		for (FSurfer* S : Surfers->Gather(C, FMath::Min(Moment.Wave, Far)))
		{
			const FVector2f Out = S->Flat() - C;
			if (Out.Size() < Was || S->Info->bBoss) continue;
			const FVector2f Way = Out.GetSafeNormal() * 1300.f;
			S->Kick = FVector(Way.X, Way.Y, 900.);
			Surfers->Hurt(*S, S->Info->Health > 20.f ? S->MaxHealth * .5f : S->Health + 1.f, { INDEX_NONE, "Ram" });
			S->Kick = FVector::ZeroVector;
		}
		if (int32(Moment.Wave / 900.f) != int32(Was / 900.f)) Effects->Ring(FVector(C.X, C.Y, FloorAt(C) + 60.f), FMath::Min(Moment.Wave, Far), Moment.bMerge ? FLinearColor(.66f, .36f, .95f) : Gold, .45f);
		if (Moment.Wave >= Far) { Moment.Wave = -1.f; for (FXpDrop& D : Drops) if (D.Fly < 0.f) { D.Fly = 0.f; D.FlyFrom = D.At; D.Pace = 2.f; } }
	}
	Moment.SlowLeft = FMath::Max(Moment.SlowLeft - Dt, 0.f);
}

/** The front of the wave, as tall as a surfer, so it can be seen in the thickest crowd. A ring on the ground is lost among a thousand legs. */
void ARoadTrip::MomentDraw() const
{
	const float Far = TripSettings::BossWave * 100.f;
	if (Moment.Wave < 100.f || Moment.Wave > Far) return;
	const FLinearColor Color = Moment.bMerge ? FLinearColor(.66f, .36f, .95f) : Gold;
	const float Left = 1.f - .6f * Moment.Wave / Far;
	const int32 Many = FMath::Clamp(int32(Moment.Wave / 60.f), 18, 64);
	const auto Spot = [&](int32 i)
	{
		const float A = i * UE_TWO_PI / Many;
		const FVector2f P(Moment.At.X + FMath::Cos(A) * Moment.Wave, Moment.At.Y + FMath::Sin(A) * Moment.Wave);
		return FVector(P.X, P.Y, FloorAt(P));
	};
	FVector Was = Spot(0);
	for (int32 i = 1; i <= Many; ++i)
	{
		const FVector Is = Spot(i);
		Effects->Beam(Was + FVector(0., 0., 230.), Is + FVector(0., 0., 230.), 95.f * Left, Color, 1.6f);
		Effects->Beam(Was + FVector(0., 0., 90.), Is + FVector(0., 0., 90.), 42.f * Left, FLinearColor(1.f, .95f, .75f), 1.f);
		Was = Is;
	}
}

void ARoadTrip::FaceBoss(float Dt)
{
	float Want = 0.f, Aside = 0.f;
	const FTransform Cam = Buggy->CameraPlace();
	const float Wide = Buggy->CameraFov() * .5f, High = FMath::RadiansToDegrees(FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Wide)) * 9.f / 16.f));
	for (const FSurfer& S : Surfers->Surfers)
	{
		FTransform Head;
		if (S.bDead || !S.Info->bBoss) continue;
		// At the edge, or just past it: a few degrees bring him in. Not for somebody behind the car, and not while the player looks around.
		const FVector Body = S.Pos - Cam.GetLocation();
		const float Turn = float(FMath::FindDeltaAngleDegrees(Cam.Rotator().Yaw - Buggy->LookAside, Body.Rotation().Yaw)), Over = FMath::Abs(Turn) - Wide * .72f;
		if (S.Id == BossId && Body.Size2D() < 7000. && Over > 0.f && FMath::Abs(Turn) < Wide + 25.f && FMath::Abs(Buggy->View.Turned()) < 1.f) Aside = FMath::Sign(Turn) * FMath::Min(Over, TripSettings::BossLean);
		if (!Surfers->Hat(S, Head)) continue;
		const FVector To = Head.GetLocation() + FVector(0., 0., 150.) - Cam.GetLocation();
		const double Far = To.Size2D();
		if (Far > 7000. || Far < 300. || FMath::Abs(FMath::FindDeltaAngleDegrees(Cam.Rotator().Yaw, To.Rotation().Yaw)) > Wide + 4.) continue;
		const float Up = float(FMath::RadiansToDegrees(FMath::Atan2(To.Z, Far))), Usual = float(Cam.Rotator().Pitch) - Buggy->LookUp;
		Want = FMath::Max(Want, Up - High * .7f - Usual); // the top seventh of the picture is his health bar's
	}
	Buggy->LookUp = FMath::FInterpTo(Buggy->LookUp, FMath::Clamp(Want, 0.f, TripSettings::BossLookUp), Dt, Want > Buggy->LookUp ? 2.5f : 1.2f);
	Buggy->LookAside = FMath::FInterpTo(Buggy->LookAside, FMath::Clamp(Aside, -TripSettings::BossLean, TripSettings::BossLean), Dt, 1.8f);
}

float ARoadTrip::Pace() const { return Moment.SlowLeft > 0.f && !IsOver() && !bAtFinish ? SlowPace : 1.f; }

void ARoadTrip::BeatBoss()
{
	if (FSurfer* B = Surfers->Find(BossId)) Surfers->Hurt(*B, B->Health + 1.f, { INDEX_NONE, "Ram" });
}
