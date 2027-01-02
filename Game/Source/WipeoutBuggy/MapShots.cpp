#include "MapShots.h"
#include "BuggyPawn.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "UnrealClient.h"

bool UMapShots::ShouldCreateSubsystem(UObject* Outer) const
{
	FString Into;
	return FParse::Value(FCommandLine::Get(), TEXT("MapShots="), Into) && Super::ShouldCreateSubsystem(Outer);
}

void UMapShots::Tick(float)
{
	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld()) return;
	const APlayerController* Player = World->GetFirstPlayerController();
	ABuggyPawn* Car = Player ? Cast<ABuggyPawn>(Player->GetPawn()) : nullptr;
	if (!Car || ++Frames < 30) return;
	if (Now < 0)
	{
		FParse::Value(FCommandLine::Get(), TEXT("MapShots="), Folder);
		int32 Many = 8;
		FParse::Value(FCommandLine::Get(), TEXT("Spots="), Many);
		FRoadMap Map;
		if (!Map.Load(FName(*UGameplayStatics::GetCurrentLevelName(this)))) { UE_LOG(LogTemp, Error, TEXT("MAPSHOTS: no roads here")); FPlatformMisc::RequestExit(false); return; }
		float All = 0.f, Before = 0.f;
		for (const FRoad& R : Map.Roads) All += R.Length();
		for (const FRoad& R : Map.Roads)
		{
			// The height goes along with the road, so a bridge above it or a tunnel below doesn't count.
			double Z = R.StartZ * 100.;
			for (int32 M = 0; M < R.Points.Num(); ++M)
			{
				const FVector2f P = R.At(float(M));
				FHitResult Hit;
				if (World->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, Z + 500.), FVector(P.X, P.Y, Z - 1500.), ECC_WorldStatic, FCollisionQueryParams(NAME_None, true, Car))) Z = Hit.ImpactPoint.Z;
				if (int32((Before + M + .5f) / All * Many + .5f) == int32((Before + M + 1.5f) / All * Many + .5f)) continue;
				const FVector2f Way = R.Forward(float(M));
				Spots.Add({ FVector(P.X, P.Y, Z + 90.), FVector(Way.X, Way.Y, 0.), FString::Printf(TEXT("%d-%s-%dm"), Spots.Num(), *R.DisplayName.Replace(TEXT(" "), TEXT("_")), M) });
			}
			Before += R.Length();
		}
		Now = 0;
		Frames = 30;
	}
	if (!Spots.IsValidIndex(Now)) { FPlatformMisc::RequestExit(false); return; }
	if (Frames == 31) Car->PlaceAt(Spots[Now].At, Spots[Now].Way);
	if (Frames == 62) FScreenshotRequest::RequestScreenshot(Folder / Spots[Now].Name + TEXT(".png"), false, false);
	if (Frames == 64) { UE_LOG(LogTemp, Display, TEXT("MAPSHOTS: %s"), *Spots[Now].Name); ++Now; Frames = 30; }
}
