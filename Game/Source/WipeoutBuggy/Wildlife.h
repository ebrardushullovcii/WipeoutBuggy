#pragma once

#include "CoreMinimal.h"
#include "GameData.h"
#include "GameFramework/Actor.h"
#include "RoadMap.h"
#include "Subsystems/WorldSubsystem.h"
#include "WildArt.h"
#include "Wildlife.generated.h"

class ADriveMap;
class ARoundGame;
class ASea;

/** One row of data/wildlife.csv, already in cm and cm a second. What each number means is in docs/animals.md. */
struct FWildInfo
{
	FName Name, Map;
	FString DisplayName;
	int32 Count = 0;
	float Notice = 1200, NoticeSeconds = 1.5f, Flee = 600, FleeSeconds = 0.4f, CalmSeconds = 4, Clear = 250;
	float Speed = 500, FastSpeed = 1000, Loop = 100, HighLeast = 1000, HighMost = 2000;
	float AwayLeast = 10, AwayMost = 30, RestLeast = 20, RestMost = 50, SizeLeast = 1, SizeMost = 1, GopherShare = 0;
	FVector2f LookAt = FVector2f::ZeroVector;
	float Detail[3] = { 1500, 4000, 9000 }, Seen = 19000;
};

/**
 * The animals of a map: vultures and tumbleweeds in the desert, herons and beavers at the dam. They all notice the car, and they all get away.
 * One actor moves and draws all of them. Nothing here touches the car, the surfers or the round, and nobody can be hurt.
 * Only a handful is alive at a time. Whoever is left far behind turns up again near the car, where nobody is looking.
 */
UCLASS()
class AWildlife : public AActor
{
	GENERATED_BODY()

public:
	AWildlife();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	static AWildlife* Get(const UWorld* World);

	/** A loud noise: everyone resting within this many cm thinks the car is there. */
	void Scare(const FVector& From, float Reach);

	// ---- for the F1 menu. 1 is what data/wildlife.csv says.
	static inline bool bOn = true;
	static inline float Many = 1.f, Shy = 1.f, Wind = 1.f, Gophers = 1.f, Sharp = 1.f;
	/** Whether surfers who walk past count as well. */
	static inline bool bFearSurfers = true;
	/** Whether the models are there. */
	bool Works() const { return bArt; }
	const TArray<FWildInfo>& Kinds() const { return Infos; }
	/** Puts one right in front of the car, on any map. */
	bool Bring(int32 Kind);
	/** Stands one in front of the car that plays this move over and over. A kind of -1 sends it away. */
	void Show(int32 Kind, int32 Move);
	FString Showing() const;
	/** Everybody goes, and new ones come. Reads data/wildlife.csv again. */
	void StartOver();
	int32 CountAll(int32 Kind) const;
	int32 CountResting() const;

private:
	enum class EKind : uint8 { Vulture, Heron, Beaver, Tumbleweed, None };
	/** Lost: nowhere on the map, and waiting for a good place. */
	enum class EMood : uint8 { Lost, Rest, Notice, Hide, TakeOff, Fly, Approach, Land, Run, Dive, Swim, Roll, Bump };
	struct FAnimal
	{
		int32 Info = 0;
		EKind Kind = EKind::None;
		EMood Mood = EMood::Lost;
		/** Seconds in this mood, and how long it wants to stay in it. */
		float Clock = 0.f, Wait = 10.f;
		FVector Pos = FVector::ZeroVector, Vel = FVector::ZeroVector;
		float Yaw = 0.f, Pitch = 0.f, Bank = 0.f, Size = 1.f, Luck = 0.f, Fade = 0.f, Rate = 1.f;
		/** Birds: the middle of their circle, how wide and high it is, and where on it they are. */
		FVector Middle = FVector::ZeroVector;
		float Ring = 1500.f, High = 1000.f, Angle = 0.f, Turn = 1.f, Floor = 0.f;
		/** Where it lands next, or where the water is deep enough to dive into. */
		FVector Spot = FVector::ZeroVector, From = FVector::ZeroVector;
		bool bSpot = false;
		/** How high the water was when it chose this place. */
		double Level = 0.;
		int32 Tries = 0;
		/** A beaver looks for the lake in one direction after the other, from here. Which one is next, or INDEX_NONE when it isn't looking. */
		FVector Shore = FVector::ZeroVector;
		int32 ShoreWay = INDEX_NONE;
		/** Something frightened it since the last look, and where that was. */
		bool bScared = false, bDash = false, bSplashed = false;
		/** Brought by the F1 menu, on top of the others. It doesn't come back once it's gone. */
		bool bGuest = false;
		FVector Fright = FVector::ZeroVector;
		float Calm = 0.f, NextFeel = 0.f, NextBump = 0.f;
		/** Tumbleweeds: the ground under it and in front of it at the last look, for how long that holds, and how far it has rolled since. WallAt: how far away something steep was. */
		double Under = 0., InFront = 0., Reach = 1., Gone = 0., WallAt = 0.;
		float NextLook = 0.f;
		FVector LookWay = FVector::ZeroVector;
		float LookSpeed = 0.f;
		FWildPose Pose;
	};
	struct FCar { FVector At, Vel; };
	/** The car that could be here first. */
	struct FDanger { FVector At = FVector::ZeroVector, Vel = FVector::ZeroVector; float Soon = 100.f; };

	static EKind KindOf(FName Name);
	void ReadNumbers();
	void KeepCount();
	bool Danger(const FVector& At, float Reach, float Seconds, FDanger* Out = nullptr) const;
	bool Seen(const FVector& At) const;
	/** The ground or whatever else is there, seen from the sky or from a height. */
	bool Ground(double X, double Y, double FromZ, FHitResult& Hit) const;
	/** Height of the ground below a place that is close to it, or Else. */
	double Floor(const FVector& At, double Else) const;
	/** Whether something steep stands between two places. */
	bool Wall(const FVector& From, const FVector& To, double* Away = nullptr) const;
	/** One try at finding a place for it. */
	bool FindPlace(FAnimal& A, FVector& At, FVector& Water, bool& bWater);
	/** Whether it may be there right now: dry, unseen, no car close by and nobody else. */
	bool Suits(const FAnimal& A, const FVector& At) const;
	/** Goes on looking for the lake, one direction a call. */
	bool SearchShore(FAnimal& A, FVector& At, FVector& Water, bool& bWater);
	bool WaterThatWay(const FVector& At, int32 Way, FVector& Water) const;
	bool FindWater(const FVector& At, FVector& Water) const;
	bool Free(const FVector& At) const;
	void Place(FAnimal& A, const FVector& At, bool bWater, const FVector& Water);
	void SetMood(FAnimal& A, EMood Mood);
	void Think(FAnimal& A, float Dt);
	void Rest(FAnimal& A, float Dt);
	void Soar(FAnimal& A, float Dt);
	void Steer(FAnimal& A, const FVector& Want, float Speed, float Agile, float Dt);
	void RunOff(FAnimal& A, float Dt);
	void Bathe(FAnimal& A, float Dt);
	void Tumble(FAnimal& A, float Dt);
	/** Steps aside for a car, so it never drives through anybody. */
	void StepAside(FAnimal& A, float Dt);
	void Draw(float Dt);
	void DrawOne(const FWildInfo& I, bool bGopher, const FTransform& At, FWildPose& Pose, float Fade);
	const FWildInfo& Info(const FAnimal& A) const { return Infos[A.Info]; }
	bool HasGopher(const FAnimal& A) const { return A.Kind == EKind::Tumbleweed && A.Luck < Infos[A.Info].GopherShare * Gophers; }

	FWildArt Art;
	bool bArt = false;
	TArray<FWildInfo> Infos;
	TArray<FAnimal> Animals;
	TArray<FCar> Cars;
	/** Where the reeds grow. That's where herons hide. */
	TArray<FVector> Reeds;
	FRoadMap Roads;
	FName Map;
	FVector PlayMin = FVector::ZeroVector, PlayMax = FVector::ZeroVector;
	FVector Eye = FVector::ZeroVector, Look = FVector::ForwardVector;
	double Level = -5000., Time = 0.0, NextRound = 0.0;
	float WindYaw = 0.f;
	int32 Next = 0;
	/** Traces so far in this frame. */
	mutable int32 Traces = 0;
	int32 ShowKind = INDEX_NONE, ShowMove = 0;
	FVector ShowAt = FVector::ZeroVector;
	FWildPose ShowPose;
	UPROPERTY() TObjectPtr<ASea> Sea;
	TWeakObjectPtr<ARoundGame> Round;
	TWeakObjectPtr<APawn> TickPrereqPawn;
	TArray<TWeakObjectPtr<APawn>> CachedPawns;
	double PawnRefreshAt = -1.0;
	FRandomStream Dice;
};

/** Puts the animals into every level that is played, so no level has to know about them. */
UCLASS()
class UWildlifeStarter : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type Type) const override { return Type == EWorldType::Game || Type == EWorldType::PIE; }
};
