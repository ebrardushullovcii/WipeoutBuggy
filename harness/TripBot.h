#pragma once
// Drives Road Trip like somebody at the keyboard would: looks some metres ahead, picks a way, and takes a card now and then. For the runs in TripRuns.cpp and for the page in web/.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"
#include <cstdlib>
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

/** Where somebody who understood a boss's second half wants to be now. */
inline bool BossAnswer(ARoadTrip& Trip, FVector2f& To)
{
	for (const FTripBoss& B : Trip.Enemies().BossesHere())
	{
		const FTripBossSecondHalf& H = B.SecondHalf; const FSurfer* S = Trip.Crowd()->Find(B.Id);
		if (!H.bActive || !S || B.Open > 0.f) continue;
		const FName Who = S->Info->Name; const FVector L = Trip.Car()->GetActorLocation(); const FVector2f Car(L.X, L.Y), Him = S->Flat(), Out = (Car - Him).GetSafeNormal();
		const auto Through = [&](const FVector2f& Spot, const FVector2f& Way, float Before) { return FVector2f::DotProduct((Spot - Car).GetSafeNormal(), Way) > .55f ? Spot + Way * 300.f : Spot - Way * Before; };
		const auto Nearest = [&] { float Best = 1e9f; for (int32 i = 0; i < 3; ++i) if (H.bAlive[i] && !H.bFlies[i]) if (const float D = FVector2f::Distance(Car, H.Spot[i]); D < Best) { Best = D; To = H.Spot[i]; } return Best < 1e8f; };
		if (Who == "SurfVan") { if (!H.bRampOpen) continue; To = Through(H.Spot[0], H.Dir[0], 1300.f); return true; }
		if (Who == "SharkRider" || Who == "BigBrenda") { if (Nearest()) return true; continue; }
		if (!H.State) continue;
		if (Who == "RiggedRita") { if (Nearest()) { const FVector2f Way = (To - Car).GetSafeNormal(); To += Way * 200.f; return true; } continue; }
		if (Who == "Lefty" && Nearest()) return true;
		if (Who == "Lefty" || Who == "RedLightFred") { To = Him + (Out + FVector2f(-Out.Y, Out.X) * .9f).GetSafeNormal() * 1700.f; return true; }
		if (Who == "KiteCaptain" || Who == "PlanetGouda") { if (Nearest()) return true; continue; }
		if (Who == "SurferKing") { if (H.Fuse[0] <= 0.f) continue; To = H.Spot[0]; return true; }
		if (Who == "CuckooKlaus") { const FVector2f Round = FVector2f(-Out.Y, Out.X) * B.Spin; To = Him + (Out + Round * .9f).GetSafeNormal() * 1500.f; return true; }
		if (Who == "BoardGiant")
		{
			const FVector2f Side(-H.Dir[0].Y, H.Dir[0].X); const float Hand = FVector2f::DotProduct(Out, Side) < 0.f ? -1.f : 1.f;
			To = FVector2f::DotProduct(Out, H.Dir[0]) > -.1f ? Him + (Side * Hand - H.Dir[0] * .3f) * 1500.f : Him - H.Dir[0] * 900.f; return true;
		}
		if (!Nearest()) continue;
		const FVector2f Way = (Him - To).GetSafeNormal();
		To = Who == "LordThermidor" ? To - Way * 900.f : Through(To, Way, 1000.f);
		return true;
	}
	return false;
}

/** The same for a castle in the way, which wants a boost, and for somebody who sings the car to sleep. */
inline bool FolkAnswer(ARoadTrip& Trip, FVector2f& To, bool& bBoost)
{
	const FVector L = Trip.Car()->GetActorLocation(); const FVector2f Car(L.X, L.Y); float Best = 5000.f;
	if (Trip.Enemies().Folk.Sleepy() > .2f) for (const FSurfer& S : Trip.Crowd()->Surfers) if (!S.bDead && S.Info->Name == "Lullaby") if (const float D = FVector2f::Distance(Car, S.Flat()); D < Best) { Best = D; To = S.Flat(); bBoost = false; }
	if (Trip.Car()->GetState().Boost > .35f || Trip.Car()->GetState().bBoosting) for (const auto& K : Trip.Enemies().Folk.Castles) if (K.Built >= 1.f) if (const float D = FVector2f::Distance(Car, K.At); D < Best) { Best = D; To = K.At; bBoost = D < 2500.f; }
	return Best < 5000.f;
}

struct FTripBot
{
	/** How much he wants to do what a boss's second half asks for. Somebody good always gets it, a player every other time. */
	float Answers = 24.f;
	/** still: hands off. straight: full gas and nothing else. shy: keeps away from everybody. ram: only crowds count. player: stars, chests and crowds, and away from what's big. He sees half of what's marked on the ground. good: the same, but sees all of it, boosts through what boosting breaks, and picks upgrades that go together. new: a first evening, sees nothing coming. */
	FName Who = "player";
	bool bAnswer = false, bRush = false;
	/** Roadside deal policy: None (default player), always, never, clever. */
	FName DealPlan;
	float Steer = 0.f, Think = 0.f, Hold = 0.f, Wait = 0.f, Back = 0.f, Slow = 0.f;
	FRandomStream Dice = FRandomStream(1);
	/** With TRIP_TRICKS in the environment every driver also does what people do for fun: a drift and now and then a full circle, and a stop to race off again. */
	bool bTricks = std::getenv("TRIP_TRICKS") != nullptr;
	float NextTrick = 5.f, TrickLeft = 0.f, TrickSide = 1.f; int32 TrickTurn = 0;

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
			FVector2f Answer; bool bGets = Who == "good";
			if (Who == "player" || Who == "worker") for (const FTripBoss& B : Trip.Enemies().BossesHere()) bGets |= (B.Id + int32(B.SecondHalf.Since / 12.f)) % 2 == 0;
			bAnswer = bGets && BossAnswer(Trip, Answer); bRush = false;
			if (!bAnswer && (Who == "good" || (Who == "player" && int32(Trip.News.RoundSeconds / 15.f) % 2))) bAnswer = FolkAnswer(Trip, Answer, bRush);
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
				if (bAnswer) Worth += Answers * FVector2f::DotProduct((Answer - P).GetSafeNormal(), F);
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
		// Red is red.
		if (Who == "good") for (const FTripDanger& D : Trip.Enemies().Dangers) if (D.bStill) { In.Throttle = Pace > 2.5f ? -1.f : 0.f; return; }
		// Going somewhere exact takes a tighter turn.
		if (bAnswer && FMath::Abs(Steer) > .6f && Pace > 9.f) { In.Throttle = 0.f; return; }
		if (bRush) { In.bBoost = true; return; }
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
		if (bTricks) Trick(In, S, Pace, Dt);
	}

	void Trick(FBuggyInput& In, const FBuggyState& S, float Pace, float Dt)
	{
		if ((NextTrick -= Dt) <= 0.f && TrickLeft <= 0.f && Pace > 8.f && S.GroundedWheels > 2)
		{
			++TrickTurn; TrickSide = Steer < 0.f ? -1.f : 1.f; NextTrick = 4.f;
			TrickLeft = TrickTurn % 16 == 0 ? 1.6f : TrickTurn % 8 == 4 ? 4.f : TrickTurn % 2 ? .8f : .5f;
		}
		if (TrickLeft <= 0.f) return;
		TrickLeft -= Dt;
		if (TrickTurn % 16 == 0) In.Throttle = Pace > 1.f ? -1.f : 0.f; // stops, and then races off
		else if (TrickTurn % 2 || TrickTurn % 8 == 4) { In.bDrift = true; In.Steer = TrickSide; }
		else { In.bDrift = true; In.Steer = -TrickSide; }
	}
};
