#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RoadMap.h"
#include "TideDefense.h"
#include "TideCrew.generated.h"

class ARoundGame;
class ATowerActor;
class FTunePage;
class UBoxComponent;
struct FSurfer;

/**
 * Everybody in a game of tower defense, in 3D: the tank, the towers, the surfers and what flies between them.
 * It takes over the level's round, which never begins there (ARoundGame::bStage), and uses its crowd, towers, tank and effects, so all of them are the very same as on the driving maps.
 * Tide::Match alone decides who walks where and who gets hit. The towers here aim and fire at whoever the match picks, but their hits only show.
 */
UCLASS()
class ATideCrew : public AActor
{
	GENERATED_BODY()

public:
	ATideCrew();
	/** From the match's 1920 by 1080 places to the world, with the height of the ground there. */
	using FPlace = TFunction<FVector(Tide::Point)>;
	/** Once an island stands. Unit is how many cm one step on the board is. */
	void Setup(const Tide::Match* InMatch, float InUnit, FPlace InPlace);
	/** After every Match::Advance. Dt is how much the match has moved on, so nothing at all while it's paused. */
	void Show(float Dt);
	void Clear();
	/** For pictures: puts everybody at this share of a step, 0 to 1, in the clothes with this number, also 0 to 1. The next Show(0) draws it. */
	void Pose(float Share, float Clothes);
	/** A see-through tower where somebody is about to build one, green or red. Tools count the towers first and then the heroes, and below 0 is none. */
	void Ghost(int32 Tool, Tide::Point Where, bool bGood);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	ARoundGame* Stage() const { return Round; }
	/** The actor of a tower in Match::Towers, for whoever wants to light it up. */
	ATowerActor* TowerOf(unsigned Id) const;

	static void Tuning(FTunePage& P);
	/** Seen from up there a surfer of his real size is a dot, so everybody is drawn this many times as big. */
	static inline float SurferSize = 4.4f, BossSize = 1.2f, KiteSize = .45f, CrowdSize = .6f, Spread = 10.f, TowerSize = 1.15f, CarSize = 3.f, TankSize = .55f;
	/** How fine the models are: at 100 they look like they do from as far away as it takes to look this big in a round. */
	static inline float Fine = 150.f;
	static inline bool bWipeouts = true, bTowerShots = true;

private:
	struct FTowerShown
	{
		TWeakObjectPtr<ATowerActor> Actor;
		/** The two inside a merged one. */
		TWeakObjectPtr<ATowerActor> Halves[2];
		/** A hero sits in a buggy. */
		TWeakObjectPtr<AActor> Car;
		FName Name;
		int32 A = 0, B = 0, Merge = -1;
		float Kick = 0.f, Special = 0.f, Yaw = 180.f, Jump = 0.f;
		bool bAsleep = false;
	};
	struct FRiderShown
	{
		int32 Id = 0;
		float Along = 0.f, Yaw = 0.f, Pace = 0.f, Size = 1.f, Fit = 1.f, Lying = 0.f, Hop = 0.f, HopSpeed = 0.f;
		uint32 Seen = 0;
		bool bNew = true;
	};
	FSurfer* SurferOf(FRiderShown& R) const;
	void MakeRoads();
	void SetTowers();
	ATowerActor* Raise(FName Name, const FVector& Where, int32 A, int32 B);
	static void Grow(ATowerActor& T, FName Name, int32 A, int32 B);
	static void Enlarge(ATowerActor& T);
	void Fell(ATowerActor* T);
	void SetHero(const Tide::Structure& S, FTowerShown& Shown, float Dt);
	void DrawThings();
	void DrawNests();
	void SetRiders(float Dt);
	void Fight(float Dt);
	void Wipe(FRiderShown& R, unsigned Id);
	void Fall(float Dt);
	void Draw(float Dt);
	void HurtTank(const Tide::Unit& U);
	FVector At(Tide::Point P) const { return Place(P); }

	const Tide::Match* Match = nullptr;
	FPlace Place;
	float Unit = 12.f;
	UPROPERTY() TObjectPtr<ARoundGame> Round;
	/** Shots and splashes ask the world how high the ground is. This is what they find when the island itself has nothing to feel. */
	UPROPERTY() TObjectPtr<UBoxComponent> Floor;
	TMap<unsigned, FTowerShown> Towers;
	TMap<unsigned, FRiderShown> Riders;
	UPROPERTY() TObjectPtr<AActor> Ghostly;
	FTowerSite GhostSite;
	int32 GhostTool = -1;
	bool bGhostGood = false;
	/** Brenda's eggs, by the number the match gave them. */
	TMap<uint32, FVector> Eggs;
	TMap<unsigned, double> Castles;
	int32 Life = 0;
	uint32 Turn = 0;
	double Clock = 0;
	/** What the other game modes use, put back when this one closes. */
	float WasNear = 1.f, WasMerged = 1.f, WasFar = 120.f;
	bool bWasThrottled = true, bWasCulled = true;
	bool bTook = false;
};
