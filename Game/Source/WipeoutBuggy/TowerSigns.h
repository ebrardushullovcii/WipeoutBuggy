#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;
struct FTowerInfo;
namespace Sign { class FPainter; }

/** The same five shapes on an enemy, a tower and both ways to upgrade it. */
namespace TowerSigns
{
	enum EKind : int32 { Crowds, Strong, Slow, Flyers, Far, Count, None = INDEX_NONE };
	const TCHAR* Name(int32 Kind);
	FLinearColor Color(int32 Kind);
	void Draw(const Sign::FPainter& P, int32 Kind, FVector2f Centre, float Radius, bool bDisc = true);
	int32 Path(const FTowerInfo& Info, int32 Side, bool bAlso = false);
	int32 Enemy(FName Who);
	FName Button(int32 Kind);
	int32 Main(const ATowerActor& T);
	bool Matches(const ATowerActor& T, int32 Kind);

	/** Only updated while the map is open. A tower can cover the main road and be counted on the island. */
	struct FBoard
	{
		struct FArrival { FName Name; int32 Many = 0; };
		TArray<FArrival> Coming;
		int32 ExtraRiders = 0;
		int32 Traffic[Count] = {}, Island[Count] = {}, Road[Count] = {};
		int32 LandingCount = 0, Wave = 0, MainRoad = INDEX_NONE, NextFlyers = 0, NextBoss = 0;
		FName Boss;
		FString RoadName;
		void Read(ARoundGame& R);
		uint32 Previous = 0;
		double NextUpdate = 0;
	};
}
