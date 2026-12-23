// Who has laid which corn flat in this race, so that rivals only take shortcuts that somebody opened. The corn isn't drawn yet and slows nobody down yet.
#include "RaceCorn.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "Misc/Paths.h"
#include "RaceDirector.h"
#include "RaceTrack.h"

void ARaceDirector::LoadCorn()
{
	const FString File = FGameData::Folder() / FString::Printf(TEXT("corn-%s.bin.gz"), *Track->TrackName.ToString().ToLower());
	if (!FPaths::FileExists(File) || !Field.Load(File)) return; // most races have none
	for (const FRaceCut& C : Track->Cuts)
	{
		std::vector<float> Way;
		for (const FVector& P : C.Points) { Way.push_back((float)P.X * .01f); Way.push_back((float)P.Y * -.01f); }
		Lanes.Add(Field.Lanes, Field.Stands.GetData(), MoveTemp(Way));
	}
}

void ARaceDirector::StandCornUp() { if (Field.IsThere()) Field.StandUp(); Mowers.Reset(); }
void ARaceDirector::OpenShortcuts() { if (Field.IsThere()) Lanes.OpenAll(Field.Lanes, RaceCorn.LaneWidth * .5f); }

void ARaceDirector::MowCorn()
{
	if (!Field.IsThere() || Phase == ERacePhase::Count) return;
	Mowers.SetNum(Racers.Num());
	for (const FRacer& X : Racers)
	{
		FMower& M = Mowers[X.Id];
		const bool bOn = X.State().GroundedWheels > 0 && X.Fall <= 0.f;
		const FVector2f Here(X.Pos.X, X.Pos.Y);
		// Whoever got put somewhere else didn't drive there.
		if (bOn) Field.Mow(M.bOn && FVector2f::Distance(M.From, Here) < 1000.f ? M.From : Here, Here, RaceCorn.LaneWidth * 50.f);
		M.From = Here;
		M.bOn = bOn;
	}
}
