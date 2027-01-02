// The events of the lands that no map has: the park's loose Ferris wheel and its fireworks. TripShows.cpp does the warning, the hitting and the throwing for all of them, here is only what they look like.
#include "TripShows.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripSound.h"

namespace
{
	float Soft(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** Half as tall as the loose wheel's model is, in cm, and how much bigger it rolls. */
	constexpr float WheelHalf = 1042.f, WheelBig = 1.5f;
	const FLinearColor Sparks[] = { FLinearColor(1.f, .28f, .5f), FLinearColor(1.f, .72f, .2f), FLinearColor(.25f, .8f, 1.f), FLinearColor(.55f, 1.f, .45f), FLinearColor(.75f, .45f, 1.f) };
	const FLinearColor Spark(int32 i) { return Sparks[((i % 5) + 5) % 5]; }
}

void FTripShows::NewBegin(ARoadTrip& Trip, const FTripShow& S, FLive& L)
{
	if (S.Name == "LooseWheel") L.Models.Add(Model(Trip, TEXT("Trip/Park/Rolling_wheel")));
	else if (S.Name == "Fireworks") for (int32 i = 0; i < L.Spots.Num(); ++i) L.Models.Add(Model(Trip, TEXT("Trip/Park/Firework")));
}

void FTripShows::NewBurst(ARoadTrip& Trip, const FTripShow& S, const FVector& Ground, int32 Which)
{
	if (S.Name != "Fireworks") return;
	AFxField& Fx = *Trip.Fx();
	Fx.Burst(Ground + FVector(0., 0., 260.), 46, 2.3f, Spark(Which), Spark(Which + 2), 2.2f, 620.f);
	Fx.Ring(Ground + FVector(0., 0., 60.), S.Half * 130.f, Spark(Which), .5f);
}

void FTripShows::NewDraw(ARoadTrip& Trip, const FTripShow& S, FLive& L, float Up, bool bPuff)
{
	AFxField& Fx = *Trip.Fx();
	const double Clock = Trip.Crowd()->Clock();
	const auto OnGround = [&](const FVector2f& P, float High) { return FVector(P.X, P.Y, Trip.FloorAt(P) + High); };
	if (S.Name == "LooseWheel")
	{
		UStaticMeshComponent* C = L.Models.Num() ? L.Models[0] : nullptr;
		if (!C) return;
		// It hops a little over every gondola, and leans from one side to the other like somebody who has had enough.
		const FVector2f Front = L.At + L.Way * L.Gone, Side(-L.Way.Y, L.Way.X);
		const float R = WheelHalf * WheelBig, Roll = L.Gone / R, Hop = 55.f * FMath::Abs(FMath::Sin(Roll * 5.f)), Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Way.Y, L.Way.X)), Lean = 7.f * FMath::Sin(Roll * .9f);
		C->SetWorldTransform(FTransform(FQuat(FRotator(0., Yaw, Lean)) * FQuat(FVector::RightVector, Roll), OnGround(Front, R * .97f + Hop - 2.f * R * (1.f - Soft(float(Clock - L.Lands + .9) / 1.1f))), FVector(WheelBig * FMath::Max(Up, .02f))));
		C->SetVisibility(Up > 0.f);
		if (bPuff && Up > .2f)
		{
			for (int32 i = 0; i < 4; ++i) Fx.Puff(OnGround(Front - L.Way * 250.f + Side * Dice.FRandRange(-420.f, 420.f), 60.f), 280.f, FLinearColor(.42f, .36f, .55f), .7f, .5f, .1f, FVector(0., 0., 320.));
			Fx.Burst(OnGround(Front + Side * Dice.FRandRange(-300.f, 300.f), 60.f), 4, 1.f, Spark(int32(Clock * 4.)), FLinearColor(1.f, .9f, .6f), 2.f);
		}
	}
	else if (S.Name == "Fireworks")
	{
		for (int32 i = 0; i < L.Spots.Num() && i < L.Models.Num(); ++i) if (UStaticMeshComponent* C = L.Models[i])
		{
			// Somebody put them in upside down.
			const float Left = float(L.Spots[i].Lands - Clock);
			const bool bHere = Left > 0.f && Left < 1.5f;
			C->SetVisibility(bHere);
			if (!bHere) continue;
			const float Twist = Left * 540.f + i * 71.f, Off = 260.f * FMath::Sin(Left * 7.f + i);
			const FVector P = OnGround(L.Spots[i].At, 300.f + 5200.f * Left) + FVector(Off * FMath::Cos(float(i)), Off * FMath::Sin(float(i)), 0.);
			C->SetWorldTransform(FTransform(FRotator(0., Twist, 180. + 9. * FMath::Sin(Left * 9.f + i)), P, FVector(1.9f * L.Spots[i].Size)));
			if (bPuff) Fx.Puff(P + FVector(0., 0., 420.), 110.f, Spark(i), .5f, .7f, 1.6f, FVector(0., 0., 500.));
		}
		// Some of them did go up, all around.
		if (bPuff && Dice.FRand() < .34f)
		{
			const FVector Car = Trip.Car()->GetActorLocation();
			const float A = Dice.FRand() * UE_TWO_PI, Far = Dice.FRandRange(5000.f, 11000.f);
			const int32 Which = int32(Dice.FRand() * 5.f);
			Fx.Burst(Car + FVector(FMath::Cos(A) * Far, FMath::Sin(A) * Far, Dice.FRandRange(2600.f, 5200.f)), 44, 4.f, Spark(Which), Spark(Which + 1), 3.f, 260.f);
		}
	}
}

/** The claw of Rigged Rita. It hangs over the red circle and sways, drops with the circle's last moment, and goes up again with what it got. That's a bear. It's always a bear. */
void FTripShows::DrawDrops(ARoadTrip& Trip)
{
	const double Clock = Trip.Crowd()->Clock();
	for (const FTripDanger& D : Trip.Enemies().Dangers)
	{
		if (!D.bFollows) continue;
		FDrop* Is = Drops.FindByPredicate([&D](const FDrop& X) { return X.Born == D.Born; });
		if (!Is)
		{
			Is = &Drops.AddDefaulted_GetRef();
			Is->Born = D.Born; Is->Lands = D.Lands; Is->Turn = Dice.FRand() * 120.f;
			Is->Open = Model(Trip, TEXT("Trip/Park/Claw_open")); Is->Shut = Model(Trip, TEXT("Trip/Park/Claw_shut"));
		}
		Is->At = D.At;
	}
	for (int32 i = Drops.Num() - 1; i >= 0; --i)
	{
		FDrop& X = Drops[i];
		const float Share = float((Clock - X.Born) / FMath::Max(X.Lands - X.Born, .01)), After = float(Clock - X.Lands);
		if (After > 1.9f || Clock < X.Born)
		{
			for (UStaticMeshComponent* C : { X.Open, X.Shut }) if (IsValid(C)) C->DestroyComponent();
			Drops.RemoveAt(i);
			continue;
		}
		const bool bShut = After > 0.f;
		const float Comes = Soft(Share / .2f), Falls = FMath::Square(FMath::Clamp((Share - .68f) / .32f, 0.f, 1.f)), Back = Soft((After - .45f) / 1.4f);
		const float High = bShut ? 4200.f * Back : FMath::Lerp(4200.f - 2300.f * Comes, 0.f, Falls), Sway = (1.f - Falls) * (bShut ? 2.f + 5.f * Back : 7.f);
		const FVector P(X.At.X, X.At.Y, Trip.FloorAt(X.At) + High);
		// It hangs from far above, so it swings about a place up there.
		const FQuat Swing(FRotator(Sway * FMath::Sin(float(Clock - X.Born) * 3.1f), X.Turn, Sway * FMath::Cos(float(Clock - X.Born) * 2.3f)));
		const FTransform To(Swing, P + FVector(0., 0., 3500.) - Swing.RotateVector(FVector(0., 0., 3500.)), FVector(.92f));
		if (X.Open) { X.Open->SetWorldTransform(To); X.Open->SetVisibility(!bShut); }
		if (X.Shut) { X.Shut->SetWorldTransform(To); X.Shut->SetVisibility(bShut); }
		if (!X.bFell && Falls > 0.f) { X.bFell = true; if (!bShut) TripSound::Near(Trip, "trip_claw_drops", P, 1.2f); } // the whirring has stopped: clack
		if (!X.bRose && After > .45f) { X.bRose = true; TripSound::Near(Trip, "trip_claw_bear", P); }
		if (bShut && !X.bDone)
		{
			X.bDone = true;
			TripSound::Near(Trip, "trip_claw_lands", P, 1.2f);
			const FVector Car = Trip.Car()->GetActorLocation();
			if (FVector::Dist2D(Car, P) > 650. && FVector::Dist2D(Car, P) < 2600.) Trip.Say(TEXT("SO CLOSE!"));
		}
	}
}
