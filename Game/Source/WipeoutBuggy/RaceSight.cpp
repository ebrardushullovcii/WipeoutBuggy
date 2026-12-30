// Is the player's car in the picture? See RaceSight.h.
#include "RaceSight.h"

#include "BuggyPawn.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "InTheWay.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RaceDirector.h"
#include "RaceRival.h"

bool FRaceSight::Look(const ARaceDirector& Race, float Dt)
{
	const FRacer* Me = Race.GetPlayer();
	if (!Me || !Me->Car || Me->bFinished || Me->Fall > 0.f || Me->Down > 0.f || Me->Car->View.IsBehind() || Race.GetPhase() != ERacePhase::Race) { Covered.Now = Unseen.Now = 0.f; return false; }
	const ABuggyPawn& Car = *Me->Car;
	Clock += Dt;
	const FVector Lens = Car.CameraSpot();
	const FTransform Hull = Car.Drawn();
	const FVector Half(Car.Model().Hull.X * .8, Car.Model().Hull.Y * .8, 40.);
	FCollisionQueryParams Q(SCENE_QUERY_STAT(RaceSight), true, &Car);
	for (const FRacer& X : Race.GetRacers()) Q.AddIgnoredActor(X.Actor());
	Q.AddIgnoredComponents(Car.SeenThrough()); // drawn see-through
	UInTheWay::LookPast(Car.GetWorld(), Q);
	int32 Behind = 0;
	FString By;
	for (const FVector& P : { FVector(1, 1, 0), FVector(1, -1, 0), FVector(-1, 1, 0), FVector(-1, -1, 0), FVector(0, 0, 0), FVector(0, 0, 2) })
	{
		const FVector To = Hull.TransformPosition(P * Half);
		const FRacer* Rival = Race.GetRacers().FindByPredicate([&](const FRacer& X) { return X.Rival && X.Rival->Hides(Lens, To); });
		FHitResult Hit;
		if (Rival) By = Rival->Row.Title + (Rival->Rival->IsDown() ? TEXT(" or what they rode") : TEXT(""));
		else if (Car.GetWorld()->LineTraceSingleByChannel(Hit, Lens, To, ECC_Camera, Q)) By = GetNameSafe(Hit.GetComponent());
		else continue;
		++Behind;
	}
	if (Behind >= 4) Covered.By = By;
	bool bGone = false;
#if !defined(WB_HARNESS)
	// Drawn at all in the last pictures? The answer comes a few pictures late.
	if (const UPrimitiveComponent* Body = Cast<UPrimitiveComponent>(Car.GetBody()); Body && FApp::CanEverRender()) bGone = Clock > 1.f && Car.GetWorld()->GetTimeSeconds() - Body->GetLastRenderTimeOnScreen() > 0.07f;
#endif
	if (bGone) Unseen.By = Behind ? By : FString(TEXT("something nothing bumps into"));
	const bool bFirst = Count(Covered, Behind >= 4, Dt, Me->Spot.S, TEXT("mostly covered")), bSecond = Count(Unseen, bGone, Dt, Me->Spot.S, TEXT("not in the picture"));
	static const bool bWanted = FParse::Param(FCommandLine::Get(), TEXT("RaceSight"));
	return bWanted && (bFirst || bSecond) && ++Pictures <= 12;
}

bool FRaceSight::Count(FWay& Way, bool bIs, float Dt, float Station, const TCHAR* What)
{
	if (!bIs)
	{
		if (Way.Now > 0.1f) UE_LOG(LogTemp, Display, TEXT("RaceSight: the car was %s for %.2f s from %.0f m, by %s"), What, Way.Now, Way.From, *Way.By);
		Way.Now = 0.f;
		return false;
	}
	if (Way.Now <= 0.f) Way.From = Station;
	const float Was = Way.Now;
	Way.Now += Dt; Way.All += Dt; Way.Longest = FMath::Max(Way.Longest, Way.Now);
	const bool bLong = Was <= 0.1f && Way.Now > 0.1f;
	Way.Times += bLong;
	return bLong;
}

void FRaceSight::Tell(int32 Race)
{
	for (const TPair<const TCHAR*, const FWay*>& W : { TPair<const TCHAR*, const FWay*>(TEXT("mostly covered"), &Covered), TPair<const TCHAR*, const FWay*>(TEXT("not in the picture"), &Unseen) })
		UE_LOG(LogTemp, Display, TEXT("RaceSight: race %d, %.0f s: %s for %.2f s in all, %d times longer than a tenth of a second, %.2f s at most"), Race, Clock, W.Key, W.Value->All, W.Value->Times, W.Value->Longest);
	Covered = Unseen = FWay(); Clock = 0.f;
}
