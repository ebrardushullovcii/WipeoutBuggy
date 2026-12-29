#pragma once

#include "CoreMinimal.h"
#include "TowerSigns.h"

class ACrowd;
class ARoundGame;
class ATowerActor;
class FRoadMap;
class FWalkGrid;
class UWorld;
struct FDamageFrom;
struct FSurfer;
struct FTowerSite;

/** The few squares that give a tower something extra. The first five kinds wear the build view's own signs. All other squares of a map are quiet ground, see docs/special-squares.md. */
namespace TowerSquares
{
	enum EKind : int32 { Xp = TowerSigns::Count, Kinds, None = INDEX_NONE };

	// ---- from the F1 menu
	inline bool bOn = true, bOldStones = false, bWhileDriving = true;
	/** How strong each kind is, in percent. Below 0 is the one from data/square_kinds.csv. */
	inline float Percent[Kinds] = { -1.f, -1.f, -1.f, -1.f, -1.f, -1.f };
	inline float SlowFor = -1.f;
	/** From how many metres the signs show while driving. */
	inline float SignsFrom = 90.f;

	/** INDEX_NONE for an empty or unknown word. */
	int32 Read(FName Word);
	const TCHAR* Name(int32 Kind);
	FLinearColor Color(int32 Kind);
	void Draw(const Sign::FPainter& P, int32 Kind, FVector2f Centre, float Radius);

	/** What this place gives, or None. */
	int32 Of(const FTowerSite& Site);
	/** One of the map's old squares that is only ground now. */
	bool IsQuiet(const FTowerSite& Site);
	/** 0.25 for a quarter more. */
	float Amount(int32 Kind);
	bool Has(const ATowerActor& T, int32 Kind);
	/** Whether a tower like this gets anything from it. */
	bool Helps(int32 Kind, FName Tower);
	/** "25% more range", or that it does nothing for this tower. */
	FString Says(int32 Kind, FName Tower = NAME_None);

	/** For beside the sign: "+25%". */
	FString Short(int32 Kind);

	/** Tells every tower what it stands on. Both halves of a merged pair have what either of them stands on. Part of ARoundGame::LinkTowers(). */
	void Link(ARoundGame& Round);
	/** Crowds, Strong and Flyers: how much stronger everything is that this tower does to them. Its damage, and how far it pushes, how long it stops and how much it slows them. */
	float Grip(const ARoundGame& Round, const FSurfer& S, int32 ByTower);
	float Hits(const ARoundGame& Round, const FSurfer& S, const FDamageFrom& From);
	/** Max Volume's reach, which isn't a range. */
	float Farther(const ATowerActor& T);
	/** The same for a place without a tower yet. */
	float FartherAt(const FRoadMap& Map, const FVector& Where);
	/** After a hit: the snowflake slows. */
	void Touched(ACrowd& Crowd, const ARoundGame& Round, FSurfer& S, const FDamageFrom& From);

	/** The markers lie on the stones, about 15 cm above the ground. Without those, a tower gets a base down to it, like on a slope, and stays exactly where it is. */
	void Settle(FRoadMap& Map, const FWalkGrid& Grid);
	/** Color on the ground, for driving past. Every frame. */
	void DrawGround(ARoundGame& Round);
	/** A model that only marked an old square. */
	bool IsStone(const FString& Mesh);
	/** Shows or hides them. */
	void ShowStones(UWorld* World);
}
