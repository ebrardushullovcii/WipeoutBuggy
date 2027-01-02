// The sights of the endless land and what they are good for.
#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "TripDetours.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"

void ARoadTrip::StopStep(float Dt)
{
	StopName.Reset();
	bNeedsFix = !TripDetours::NoWrench() && TripSettings::Fix > 0.f && (Health < MaxHealth * .5f || (bNeedsFix && Health < MaxHealth * .9f));
	FIntPoint Patch;
	FLandThing Thing;
	const FVector At = Buggy->GetActorLocation();
	if (!TripSettings::bSights || !Ground->NearestSight(At, Patch, Thing)) { StopHeld = 0.f; return; }
	const FLandModel& M = Ground->Scenery().Models()[Thing.Model];
	if (DoneStops.Contains(Patch)) { StopHeld = 0.f; return; }
	const FVector2D To(Thing.At - At);
	const float Away = float(To.Size()), Yard = Ground->Scenery().YardOf(M);
	StopName = M.DisplayName;
	StopMetres = FMath::Max(0.f, Away - Yard) * .01f;
	StopTurn = float(FMath::UnwindDegrees(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)) - Buggy->GetActorRotation().Yaw));
	if (Patch != StopPatch) { StopPatch = Patch; StopHeld = 0.f; NextStopRing = 0.f; }
	if (Away > Yard)
	{
		// Leaving costs some of it, a wide lap doesn't cost everything.
		StopHeld = FMath::Max(0.f, StopHeld - Dt * .5f);
		if (Away > Yard * 2.5f) return;
	}
	else
	{
		if (StopHeld <= 0.f) Say((bNeedsFix ? TEXT("Fixing the car at ") : TEXT("Hold your ground at ")) + M.DisplayName);
		StopHeld += Dt;
		// It gets better while you stand your ground, so leaving early isn't for nothing.
		if (bNeedsFix) HealCar(MaxHealth * TripSettings::Fix * Dt / FMath::Max(TripSettings::Hold, .1f));
	}
	if ((NextStopRing -= Dt) <= 0.f)
	{
		NextStopRing = .8f;
		Effects->Ring(Thing.At + FVector(0., 0., 60.), Yard, StopHeld > 0.f ? FLinearColor(.25f, 1.f, .35f) : FLinearColor(1.f, .75f, .1f), .8f);
	}
	if (StopHeld < TripSettings::Hold) return;
	DoneStops.Add(Patch);
	Meta.Count("Sights", 1.f); Meta.Count(FName(*(TEXT("Sight@") + M.Name.ToString())), 1.f);
	StopHeld = 0.f;
	PayStop(M.Prize, M.DisplayName);
}

void ARoadTrip::PayStop(FName Prize, const FString& Where)
{
	FString What;
	if (Prize == "Repair")
	{
		if (TripDetours::NoWrench()) { Buggy->AddBoost(1.f); What = TEXT("No wrench on this detour. Full boost instead"); }
		else { HealCar(MaxHealth * .35f); What = TEXT("Repairs +35%"); }
	}
	else if (Prize == "Boost") { Buggy->AddBoost(1.f); Weapons->FireNow(); Blast(26.f, 60.f + 20.f * WaveNow); What = TEXT("Full boost and everything fires"); }
	else if (Prize == "Stars")
	{
		// A ring of stars to drive through.
		const FVector At = Buggy->GetActorLocation();
		for (int32 i = 0; i < 14; ++i)
		{
			const float A = i * 2.f * UE_PI / 14.f;
			const FVector2f P(At.X + FMath::Cos(A) * 900.f, At.Y + FMath::Sin(A) * 900.f);
			DropXp(FVector(P.X, P.Y, FloorAt(P) + 60.f), FMath::Max(1.f, Need() * .06f));
		}
		What = TEXT("A ring of stars");
	}
	else
	{
		const FVector2f P = Ahead(16.f);
		Chests->DropGold(FVector(P.X, P.Y, FloorAt(P)));
		What = TEXT("A golden chest");
	}
	Say(FString::Printf(TEXT("%s   /   %s"), *Where, *What), true);
	Noise2D("LootEpic");
}

void ARoadTrip::Replant()
{
	if (Ground) Ground->Replant();
}

void ARoadTrip::NextPlace()
{
	const int32 Places = Ground ? Ground->Scenery().Places().Num() : 0;
	for (int32 i = 1, From = PlaceSeen; i <= Places; ++i) if (VisitPlace((From + i + Places) % Places)) return;
}

FString ARoadTrip::PlaceName() const
{
	return Ground && Ground->Scenery().Places().IsValidIndex(PlaceSeen) ? Ground->Scenery().Places()[PlaceSeen].Name.ToString() : FString(TEXT("None yet"));
}

bool ARoadTrip::VisitPlace(int32 Kind)
{
	if (!Ground || !Ground->Scenery().Places().IsValidIndex(Kind)) return false;
	// Around the car it is nearly all one land, so a place of another one means going there.
	if (const int32 Zone = Ground->Scenery().Places()[Kind].Zone; Zone != Land->MainLand()) Visit(Zone);
	const FVector2D Here(Buggy->GetActorLocation());
	const FIntPoint Home(FMath::FloorToInt32(Here.X / FLandScenery::Tile), FMath::FloorToInt32(Here.Y / FLandScenery::Tile));
	for (int32 R = 0; R <= 60; ++R)
	{
		for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
		{
			if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R) continue;
			int32 Set = 0;
			FVector2D Middle(0., 0.);
			float Yaw = 0.f;
			if (!Ground->Scenery().PlaceOn(Home + FIntPoint(X, Y), TripSettings::Scenery, Set, Middle, Yaw) || Set != Kind) continue;
			// Things look towards their own Y. A gate is best seen from the road that leads through it.
			const FVector2D Side = FVector2D(0., 1.).GetRotated(Yaw), Along = FVector2D(1., 0.).GetRotated(Yaw);
			const FLandPlace& Place = Ground->Scenery().Places()[Kind];
			const FVector2D From = Place.Where == FLandModel::EWhere::Road && Place.Beside == 0.f ? Along * -3200. : Side * 2100. - Along * 600.;
			const FVector2D P = Middle + From;
			const FVector Where(P.X, P.Y, Land->Height(P) + 145.f);
			Ground->PrepareLanding(Where);
			const FVector2D Look = (Middle - P).GetSafeNormal();
			Buggy->PlaceAt(Where, FVector(Look.X, Look.Y, 0.));
			PlaceSeen = Kind;
			return true;
		}
	}
	return false;
}

void ARoadTrip::VisitSight()
{
	TArray<TPair<FIntPoint, FLandThing>> All;
	if (Ground) Ground->AllSights(All);
	const FVector2D Here(Buggy->GetActorLocation());
	const FLandThing* Best = nullptr;
	for (const auto& One : All)
	{
		if (DoneStops.Contains(One.Key)) continue;
		if (!Best || FVector2D::DistSquared(Here, FVector2D(One.Value.At)) < FVector2D::DistSquared(Here, FVector2D(Best->At))) Best = &One.Value;
	}
	if (!Best) return;
	// In front of it and just outside its yard, looking at it.
	const float Away = Ground->Scenery().YardOf(Ground->Scenery().Models()[Best->Model]) + 1500.f;
	FVector2D From = Here - FVector2D(Best->At);
	From = From.IsNearlyZero() ? FVector2D(1., 0.) : From.GetSafeNormal();
	const FVector2D P = FVector2D(Best->At) + From * Away;
	const FVector Where(P.X, P.Y, Land->Height(P) + 145.f);
	Ground->PrepareLanding(Where);
	Buggy->PlaceAt(Where, FVector(-From.X, -From.Y, 0.));
}
