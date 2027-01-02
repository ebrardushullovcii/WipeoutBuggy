#pragma once
// Drives Road Trip like somebody at the keyboard would: looks some metres ahead, picks a way, and takes a card now and then. For the runs in TripRuns.cpp and for the page in web/.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripDeals.h"

/** Whether the game's own camera has this place in a wide picture, no further than that many metres from the car. */
inline bool InPicture(ARoadTrip& Trip, const FVector& Place, double Metres = 65.)
{
	if (FVector::Dist2D(Place, Trip.Car()->GetActorLocation()) > Metres * 100.) return false;
	const APlayerCameraManager* Eye = Trip.GetWorld()->GetFirstPlayerController()->PlayerCameraManager;
	const FVector To = Eye->GetCameraRotation().UnrotateVector(Place + FVector(0, 0, 150) - Eye->GetCameraLocation());
	const double Wide = FMath::Tan(FMath::DegreesToRadians(Trip.Car()->CameraFov() * .5));
	return To.X > 50. && FMath::Abs(To.Y) < To.X * Wide && FMath::Abs(To.Z) < To.X * Wide * 9. / 16.;
}

struct FTripBot
{
	/** still: hands off. straight: full gas and nothing else. shy: keeps away from everybody. ram: only crowds count. player: stars, chests and crowds, and away from what's big. He sees half of what's marked on the ground. good: the same, but sees all of it, boosts through what boosting breaks, and picks upgrades that go together. new: a first evening, sees nothing coming. */
	FName Who = "player";
	/** Roadside deal policy: None (default player), always, never, clever. */
	FName DealPlan;
	float Steer = 0.f, Think = 0.f, Hold = 0.f, Wait = 0.f, Back = 0.f, Slow = 0.f;
	FRandomStream Dice = FRandomStream(1);

	int32 Card(ARoadTrip& Trip, int32 N)
	{
		if (N < 1) return 0;
		if (Who != "good") return Dice.RandRange(0, N - 1);
		int32 Best = 0; float Top = -1.f;
		for (int32 i = 0; i < N; ++i) { const FOffer* O = Trip.Meta.OfferAt(i); const float Worth = O ? (O->bEvolves ? 10.f : 0.f) + (O->bEffect ? 0.f : 1.f) + O->To + Dice.FRand() : 2.f + Dice.FRand(); if (Worth > Top) { Top = Worth; Best = i; } }
		return Best;
	}

	void Drive(ARoadTrip& Trip, float Dt)
	{
		ABuggyPawn& Car = *Trip.Buggy; FBuggyInput& In = Car.AutoInput; Car.bAutoDrive = true; In = FBuggyInput();
		if (Trip.bAtFinish) { Trip.Press(EKeys::Enter); return; }
		if (Trip.Loot()->IsPicking()) { if ((Wait += FApp::GetDeltaTime()) > 1.f) { Wait = 0.f; const int32 N = Trip.Meta.Cards(Trip).Num(); Trip.Choose(Trip.Meta.About() == ETripPick::Merge ? 0 : Card(Trip, N)); } return; }
		if (Who == "still") return;
		const FBuggyState& S = Car.GetState(); In.Throttle = 1.f;
		if (Who == "straight") { In.bBoost = S.Boost > .3f; return; }
		const float Pace = S.Velocity.Size2D() * .01f;
		// Wedged in a crowd: back out, turning.
		Slow = Pace < 2.5f && S.GroundedWheels ? Slow + Dt : 0.f; if (Slow > 1.2f) { Back = .9f; Slow = 0.f; } if ((Back -= Dt) > 0.f) { In.Throttle = -1.f; In.Steer = -1.f; return; }
		const FName BaseWho = (Who == "dealalways" || Who == "dealnever" || Who == "dealclever") ? FName("player") : Who;
		const FName Plan = !DealPlan.IsNone() ? DealPlan : Who == "dealalways" ? FName("always") : Who == "dealnever" ? FName("never") : Who == "dealclever" ? FName("clever") : NAME_None;
		TripDeals::FOfferState DealNow;
		const bool bHasDeal = TripDeals::State(DealNow);
		const bool bWantDeal = bHasDeal && (Plan == "always" || (Plan == "clever" && TripDeals::ShouldTakeClever(Trip)));
		const bool bAvoidDeal = bHasDeal && (Plan == "never" || (Plan == "clever" && !TripDeals::ShouldTakeClever(Trip)));
		if ((Think -= Dt) <= 0.f)
		{
			Think = .15f; const FVector At = Car.GetActorLocation(); const double Yaw = FMath::DegreesToRadians(Car.GetActorRotation().Yaw); float Best = -1e9f;
			for (int32 k = -4; k <= 4; ++k)
			{
				const double A = Yaw + k * .22; const FVector2f F(std::cos(A), std::sin(A)), P(At.X, At.Y); float Worth = -.35f * FMath::Abs(k) + .25f * (FMath::Sign(k) == FMath::Sign(Steer));
				for (const float M : { 7.f, 14.f, 23.f })
				{
					const FVector2f Q = P + F * (M * 100.f); const float Near = 10.f / (M + 3.f); int32 Small = 0, Big = 0;
					Trip.Crowd()->Near(Q, 420.f, [&](const FSurfer& X) { if (!(X.Info->bBoss && Trip.Enemies().OpenBoss())) (X.Info->bBoss || X.MaxHealth > 150.f ? Big : Small)++; });
					// A few are prey. A wall of them stops the car.
					if (BaseWho == "shy") Worth -= Near * (Small + 6 * Big); else Worth += Near * ((BaseWho == "ram" ? .6f : .3f) * FMath::Min(Small, 5) - .35f * FMath::Max(Small - 7, 0) - 3.f * Big);
				}
				if (BaseWho == "good" || (BaseWho == "player" || BaseWho == "worker")) for (const FTripDanger& D : Trip.Enemies().Dangers)
				{
					// Whether he notices this one stays the same for as long as it's there.
					if ((BaseWho == "player" || BaseWho == "worker") && (int32(D.Born * 97.) + D.Owner) % 2) continue;
					for (const float M : { 0.f, 6.f, 12.f, 20.f, 30.f }) if (D.Reaches(P + F * (M * 100.f), Trip.Crowd()->Clock() + M / FMath::Max(Pace, 6.f) - .25, .5f, 180.f)) Worth -= 9.f;
				}
				if (BaseWho != "ram") for (const FXpDrop& D : Trip.Stars()) { const FVector2f To = FVector2f(D.At.X, D.At.Y) - P; const float L = To.Size(); if (L < 3000.f && L > 100.f) Worth += .5f * FMath::Max(0.f, FVector2f::DotProduct(To / L, F) - .93f) * 14.f * 800.f / (L + 500.f); }
				if ((BaseWho == "player" || BaseWho == "worker")) for (const FChest& B : Trip.Loot()->Chests()) { const FVector2f To = FVector2f(B.At.X, B.At.Y) - P; const float L = To.Size(); if (L < 9000.f && L > 100.f) Worth += 3.f * FMath::Max(0.f, FVector2f::DotProduct(To / L, F) - .8f) * 5.f; }
				// In bad shape he goes where the car gets fixed, and stays there.
				if ((BaseWho == "good" || (BaseWho == "player" || BaseWho == "worker")) && Trip.bNeedsFix && !Trip.StopName.IsEmpty() && Trip.StopMetres < 350.f) Worth += 2.5f * FMath::Cos(k * .22f - FMath::DegreesToRadians(Trip.StopTurn));
				// Work on the road.
				if (const FTripJobs& Jobs = Trip.Jobs; Jobs.Places.Num() && (BaseWho == "good" || (BaseWho == "player" || BaseWho == "worker")))
				{
					const FVector2f To = FVector2f(Jobs.Places[0].X, Jobs.Places[0].Y) - P;
					Worth += (BaseWho == "worker" ? 14.f : Jobs.IsRunning() ? 3.f : 2.f) * FVector2f::DotProduct(To.GetSafeNormal(), F);
				}
				// Roadside deals: never forced. Always steers in, never steers away, clever reads the offer.
				if (bHasDeal)
				{
					const FVector2f To = FVector2f(DealNow.Spot.X, DealNow.Spot.Y) - P;
					const float L = To.Size();
					if (bWantDeal && L < 16000.f) Worth += 18.f * FVector2f::DotProduct(To.GetSafeNormal(), F);
					else if (bAvoidDeal && L < 4500.f) Worth -= 14.f * FMath::Max(0.f, FVector2f::DotProduct(To.GetSafeNormal(), F) - .5f);
				}
				// An open boss is an invitation. A beginner sees it half of the time.
				if (const FTripBoss* B = BaseWho == "good" || (BaseWho == "player" || BaseWho == "worker") || BaseWho == "ram" || (BaseWho == "new" && Trip.BossId % 2) ? Trip.Enemies().OpenBoss() : nullptr) { if (const FSurfer* X = Trip.Crowd()->Find(B->Id)) { const FVector2f To = X->Flat() - P; if (To.Size() < 6000.f) Worth += 24.f * FVector2f::DotProduct(To.GetSafeNormal(), F); } }
				else if (const FSurfer* X = BaseWho != "shy" && BaseWho != "straight" ? Trip.Crowd()->Find(Trip.BossId) : nullptr) { const FVector2f To = X->Flat() - P; const float L = To.Size() * .01f, Toward = FVector2f::DotProduct(To.GetSafeNormal(), F); Worth += L > 16.f ? 4.f * Toward : -5.f * FMath::Abs(Toward - .45f); }
				// The way on. In bad shape he takes the side with the repair.
				if (const TArray<FTripExit>& Out = Trip.Journey.Exits; Out.Num() && BaseWho != "ram" && BaseWho != "shy")
				{
					const FTripExit& X = Out[Out.Last().Perk == ETripPerk::Repair ? Out.Num() - 1 : 0]; const FVector2f To = FVector2f(X.At.X, X.At.Y) - P;
					Worth += 4.f * FVector2f::DotProduct(To.GetSafeNormal(), F);
				}
				if (Worth > Best) { Best = Worth; Steer = k * .25f; }
			}
		}
		In.Steer = FMath::Clamp(Steer, -1.f, 1.f);
		if (bWantDeal && FVector::Dist2D(Car.GetActorLocation(), DealNow.Spot) < 4200.f && FMath::Abs(Steer) > .55f && Pace > 9.f) { In.Throttle = .25f; return; }
		// One who wants every job: lifts off when the marker is at the side, and drifts when that's the job.
		if (const FTripJobInfo* J = BaseWho == "worker" && Trip.Jobs.IsRunning() ? Trip.Jobs.Info() : nullptr)
		{
			if (J->Kind == ETripTask::Drift) { In.bDrift = Pace > 8.f; In.Steer = Steer < 0.f ? -1.f : 1.f; return; }
			if (Trip.Jobs.Places.Num() && FMath::Abs(Steer) > .6f && Pace > 9.f) { In.Throttle = 0.f; return; }
		}
		if (Who == "good" && S.Boost > .1f)
		{
			// Save some, and use it for what only a boost breaks.
			const FVector At = Car.GetActorLocation(); const FVector2f P(At.X, At.Y), F(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y); int32 Hands = 0;
			Trip.Crowd()->Near(P + F * 1100.f, 1000.f, [&](const FSurfer& X) { Hands += X.Info->Name == "ChainSurfer"; });
			for (const FTripDanger& D : Trip.Enemies().Dangers) if (D.Kind == FTripDanger::EKind::Front && D.Reaches(P, Trip.Crowd()->Clock(), .5f, 200.f)) Hands = 9;
			if (Hands > 3) { In.bBoost = true; return; }
		}
		In.bBoost = S.Boost > .45f || (S.bBoosting && S.Boost > .08f);
	}
};
