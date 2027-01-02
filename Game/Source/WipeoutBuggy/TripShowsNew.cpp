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
	else if (S.Name == "GreenLight")
	{
		// Everybody who has waited since 1987, three in a row, and the bus.
		static const TCHAR* const Cars[] = { TEXT("TaxiAwake"), TEXT("CarRed"), TEXT("CarBlue"), TEXT("CarMint"), TEXT("TaxiAwake"), TEXT("CarPink"), TEXT("CarBlue"), TEXT("TaxiAwake"), TEXT("CarRed"), TEXT("Bus") };
		for (const TCHAR* Car : Cars) L.Models.Add(Model(Trip, *(FString(TEXT("Trip/City/")) + Car)));
	}
	else if (S.Name == "Sweeper") L.Models.Add(Model(Trip, TEXT("Trip/City/Sweeper")));
	else if (S.Name == "RollOver") L.Models.Add(Model(Trip, TEXT("Trip/Nap/Ridge")));
	else if (S.Name == "CatPaw") for (int32 i = 0; i < L.Spots.Num(); ++i) L.Models.Add(Model(Trip, TEXT("Trip/Nap/Paw")));
	else if (S.Name == "Fireworks") for (int32 i = 0; i < L.Spots.Num(); ++i) L.Models.Add(Model(Trip, TEXT("Trip/Park/Firework")));
}

void FTripShows::NewBurst(ARoadTrip& Trip, const FTripShow& S, const FVector& Ground, int32 Which)
{
	AFxField& Fx = *Trip.Fx();
	if (S.Name == "CatPaw")
	{
		Fx.Ring(Ground + FVector(0., 0., 60.), S.Half * 140.f, FLinearColor(1.f, .75f, .4f), .45f);
		for (int32 i = 0; i < 7; ++i) { const float A = i * UE_TWO_PI / 7.f; Fx.Puff(Ground + FVector(FMath::Cos(A) * 500., FMath::Sin(A) * 500., 80.), 190.f, FLinearColor(.97f, .93f, .86f), .7f, .7f, .1f, FVector(FMath::Cos(A) * 700., FMath::Sin(A) * 700., 380.)); }
	}
	if (S.Name != "Fireworks") return;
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
	else if (S.Name == "GreenLight")
	{
		const FVector2f Front = L.At + L.Way * L.Gone, Side(-L.Way.Y, L.Way.X);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Way.Y, L.Way.X)) - 90.f;
		for (int32 i = 0; i < L.Models.Num(); ++i) if (UStaticMeshComponent* C = L.Models[i])
		{
			// Nobody keeps his lane, and nobody keeps his distance.
			const int32 Row = i / 3, Lane = i % 3 - 1;
			const bool bBus = i == 9;
			const float Phase = i * 1.9f, Weave = 70.f * FMath::Sin(float(Clock) * 2.3f + Phase), Hop = 45.f * FMath::Max(FMath::Sin(float(Clock) * 9.f + Phase), 0.f);
			const FVector2f P = Front + L.Way * (620.f - Row * 720.f - (Lane ? 0.f : 170.f) - (bBus ? 420.f : 0.f)) + Side * ((bBus ? 0.f : Lane * 430.f) + Weave);
			const float Nose = Trip.FloorAt(P + L.Way * 200.f), Tail = Trip.FloorAt(P - L.Way * 200.f);
			C->SetWorldTransform(FTransform(FQuat(FRotator(0., Yaw + 5.f * FMath::Cos(float(Clock) * 2.3f + Phase), 0.)) * FQuat(FVector::ForwardVector, FMath::Atan2(Nose - Tail, 400.f) + .05f * FMath::Sin(float(Clock) * 9.f + Phase)), FVector(P.X, P.Y, (Nose + Tail) * .5f + Hop), FVector(1.3f * FMath::Max(Up, .02f))));
			C->SetVisibility(Up > 0.f);
			if (bPuff && Up > .2f && i % 2) Fx.Puff(FVector(P.X, P.Y, Tail + 60.f) - FVector(L.Way.X, L.Way.Y, 0.) * 320., 130.f, FLinearColor(.5f, .46f, .46f), .6f, .5f, .1f, FVector(0., 0., 200.));
		}
	}
	else if (S.Name == "Sweeper")
	{
		UStaticMeshComponent* C = L.Models.Num() ? L.Models[0] : nullptr;
		if (!C) return;
		const FVector2f Front = L.At + L.Way * L.Gone, Side(-L.Way.Y, L.Way.X);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Way.Y, L.Way.X)) - 90.f + 3.f * FMath::Sin(float(Clock) * 1.7f);
		C->SetWorldTransform(FTransform(FRotator(0., Yaw, 1.6f * FMath::Sin(float(Clock) * 13.f)), OnGround(Front - L.Way * 300.f, 12.f * FMath::Abs(FMath::Sin(float(Clock) * 17.f))), FVector(1.5f * FMath::Max(Up, .02f))));
		C->SetVisibility(Up > 0.f);
		if (bPuff && Up > .2f) for (int32 i = 0; i < 4; ++i)
		{
			const float Off = Dice.FRandRange(-850.f, 850.f);
			Fx.Puff(OnGround(Front + L.Way * 750.f + Side * Off, 50.f), 190.f, i ? FLinearColor(.62f, .54f, .44f) : FLinearColor(.95f, .93f, .85f), .6f, .6f, .1f, FVector(L.Way.X * 500.f + Side.X * Off * .5f, L.Way.Y * 500.f + Side.Y * Off * .5f, 420.));
		}
	}
	else if (S.Name == "RollOver")
	{
		UStaticMeshComponent* C = L.Models.Num() ? L.Models[0] : nullptr;
		if (!C) return;
		// A wave in the blanket. It swells and sinks while it goes, like somebody who can't find the right side.
		const FVector2f Front = L.At + L.Way * L.Gone;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Way.Y, L.Way.X)) - 90.f, Breath = 1.f + .12f * FMath::Sin(float(Clock) * 3.1f);
		C->SetWorldTransform(FTransform(FRotator(0., Yaw, 0.), OnGround(Front - L.Way * 700.f, -60.f), FVector(1., 1., FMath::Max(Up, .02f) * Breath)));
		C->SetVisibility(Up > 0.f);
		if (bPuff && Up > .2f) for (int32 i = 0; i < 4; ++i)
		{
			const FVector2f Side(-L.Way.Y, L.Way.X);
			Fx.Puff(OnGround(Front + L.Way * 350.f + Side * Dice.FRandRange(-2700.f, 2700.f), 60.f), 170.f, FLinearColor(.95f, .9f, .82f), .6f, .7f, .1f, FVector(L.Way.X * 350.f, L.Way.Y * 350.f, 420.));
		}
	}
	else if (S.Name == "CatPaw")
	{
		for (int32 i = 0; i < L.Spots.Num() && i < L.Models.Num(); ++i) if (UStaticMeshComponent* C = L.Models[i])
		{
			// It hangs there and wiggles before it strikes, stays down for a moment, and is gone again.
			const float Left = float(L.Spots[i].Lands - Clock), Size = L.Spots[i].Size * 1.55f;
			const bool bHere = Left < 1.1f && Left > -.75f;
			C->SetVisibility(bHere);
			if (!bHere) continue;
			const float High = Left > .16f ? 1500.f + 2600.f * Soft((Left - .75f) / .35f) + 60.f * FMath::Sin(Left * 34.f) : Left > 0.f ? 1500.f * Left / .16f : 4200.f * Soft((-Left - .25f) / .5f);
			C->SetWorldTransform(FTransform(FRotator(0., i * 77. + 5. * FMath::Sin(Left * 30.f), 0.), OnGround(L.Spots[i].At, High), FVector(Size, Size, Size * (Left < 0.f && Left > -.2f ? .8f : 1.f))));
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
		if (!D.bStill && !(D.bFollows && D.Kind == FTripDanger::EKind::Circle)) continue;
		FDrop* Is = Drops.FindByPredicate([&D](const FDrop& X) { return X.Born == D.Born; });
		if (!Is)
		{
			Is = &Drops.AddDefaulted_GetRef();
			Is->Born = D.Born; Is->Lands = D.Lands; Is->Turn = Dice.FRand() * 120.f;
			Is->bLight = D.bStill;
			Is->Open = Model(Trip, D.bStill ? TEXT("Trip/City/Signal_red") : TEXT("Trip/Park/Claw_open")); Is->Shut = Model(Trip, D.bStill ? TEXT("Trip/City/Signal_green") : TEXT("Trip/Park/Claw_shut"));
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
		if (X.bLight)
		{
			// It comes down in front of the car, turns green, and goes up again.
			const FVector Car = Trip.Car()->GetActorLocation(), F = FRotator(0., Trip.Car()->GetActorRotation().Yaw, 0.).Vector();
			const float High = 620.f + 2600.f * (1.f - Soft(Share / .14f)) + 2600.f * Soft((After - .8f) / .8f), Swing = 9.f * FMath::Exp(-2.f * Share) * FMath::Sin(float(Clock - X.Born) * 7.f);
			const FTransform To(FRotator(Swing, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)) + 90., 0.), Car + F * 1700. + FVector(0., 0., High), FVector(1.5f));
			for (UStaticMeshComponent* C : { X.Open, X.Shut }) if (IsValid(C)) { C->SetWorldTransform(To); C->SetVisibility((C == X.Shut) == bShut); }
			continue;
		}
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
