#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TideLand.generated.h"

class ASea;
namespace TideGround { struct FKind; struct FHome; }
class UInstancedStaticMeshComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * The islands of Tower Defense in the real world: ground, beach, road, sea and everything that grows or stands there,
 * with the paint, plants, props and water of the big maps. One of the board's units is 12 cm. Board right is +Y, board up is +X, grass is about height 0.
 */
UCLASS()
class ATideLand : public AActor
{
	GENERATED_BODY()

public:
	ATideLand();
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** Builds this island and takes away the one before. */
	void Show(int32 Map);
	/** The island that stands here, or -1. */
	int32 Which() const { return Map; }
	/** How late it is, from 0 at noon to 1 when the sun nearly touches the sea. The sky's own light follows with bLast, because that takes a moment. */
	void Evening(float Late, bool bLast);
	void Clear();
	/** How late it is there when the first wave comes. */
	static float Begins(int32 Island);
	static float Ends(int32 Island);
	/** Colours the whole picture on top of the time of day, for a sandstorm or a show. White takes it back. */
	void Tinge(FLinearColor By);
	/** Height of the ground in cm at a place on the board. */
	float Height(FVector2D Board) const;
	/** Height at which something stands there. On a steep bank that's its upper edge, and MakeRoom puts stone below it. */
	float Stand(FVector2D Board) const;
	/** Low plants within this many cm make room for a tower, or come back when it's gone. A tower on a steep bank also gets stone under it. */
	void MakeRoom(FVector2D Board, float Radius, bool bRoom, bool bStone = true);

	/** Boats and birds come, with what F1 says about them. */
	void Enliven();

	static constexpr float Unit = 12.f; // cm for one unit of the board
	/** The water's height in cm. */
	static constexpr float Level = -150.f;
	/** Makes sure that a car can stand on the ground now. Otherwise that comes a few pictures after the island shows. */
	void Firm();
	static FVector2D ToWorld(FVector2D Board) { return FVector2D(-(Board.Y - 540.) * Unit, (Board.X - 740.) * Unit); }
	/** The weapons' models bend by one shared table of movements. This sets one of them to its own first picture, or its points end up somewhere else. Name is the mesh, as in Props/Arcade. */
	static void Pose(UInstancedStaticMeshComponent& C, int32 Index, const FString& Name, bool bLast = true);
	static FVector2D ToBoard(FVector2D World) { return FVector2D(World.Y / Unit + 740., 540. - World.X / Unit); }

	/** For the F1 test menu, 1 is how it was made. How many plants there are, and how many things lie on the beach. */
	static inline float Plants = 1.f;
	static inline float Finds = 1.f;
	static inline float Strokes = 1.f;
	/** How many small scenes stand on open lawns, and how strong the patterns painted on the ground are. */
	static inline float Scenes = 1.f;
	static inline float Patterns = 1.f;
	static inline float Walls = 1.f;
	/** How big the giant things in the water next to an island are. */
	static inline float Giants = 1.f;
	/** The sea next to how each island has it. */
	static inline float SeaWaves = 1.f, SeaClear = 1.f, SeaGlow = 1.f;
	void Wash();
	/** How high the hills are on islands that have any, 1 is how they were made. 0 is the flat island. */
	static inline float Hills = 1.f;
	/** Builds the island that's standing once more, with these values. */
	static void Again();

private:
	struct FSpot { float In = 0, Road = 1e6f, Along = 0, Side = 0, Pool = 1e6f, Kept = 1e6f, Lift = 0; int32 Way = 0; bool bOver = false; };
	/** Where a place is: how far inside the shore, how far from the road and so on, all in metres. */
	FSpot Look(FVector2D World) const;
	/** Whether this island has hills, and how many metres they lift a place. */
	bool Hilly() const;
	float Lift(FVector2D Board, const FSpot& S) const;
	/** Metres up for each metre along, where the ground is steepest within a step of a place. */
	float Slope(FVector2D World) const;
	float Rise(FVector2D World, const FSpot& S) const;
	FLinearColor Paint(FVector2D World, const FSpot& S, float High, float Steep) const;
	void Settle();
	void Light(bool bSky = true);
	float Hour = 0.f;
	FLinearColor Tint = FLinearColor::White, Gained = FLinearColor::White;
	UPROPERTY() TObjectPtr<class ATideIslandShow> Events;
	UPROPERTY() TObjectPtr<class ATideLife> Life;
	void BuildGround();
	void BuildBridges();
	void BuildStage();
	void Blocks(uint32 Dye, const TArray<FTransform>& Where);
	void Landmarks();
	/** Height of a bridge in cm, or far below everything where there is none. */
	float Deck(FVector2D Board) const;
	int32 GridAt(FVector2D World) const;
	FString Name(const TideGround::FKind& Kind);
	void Grow();
	void Furnish();
	/** Small scenes in the biggest open places. */
	void Liven();
	void House(const TideGround::FHome& Home, FVector2D World, float Yaw);
	/** A mesh by its name, from Content/Art or cut for this island. */
	UStaticMesh* Model(const FString& Name);
	UPROPERTY() TMap<FString, TObjectPtr<UStaticMesh>> Cuts;
	/** Works out a new model's shape for cars and the camera on the side. Whatever wears the model gets solid a few pictures later. */
	void Harden(UStaticMesh* Made);
	/** For everything that wears such a model, before it's registered. */
	void Solid(class UStaticMeshComponent& C);
	TMap<class UBodySetup*, TArray<TWeakObjectPtr<UStaticMeshComponent>>> Soon;
	void Fill();
	/** Takes a mesh by its name and stands it there. Size 1 is the size on the big maps. */
	void Put(const FString& Mesh, FVector2D World, float Yaw, float Size, float Sink = 0.f, bool bLean = false, float Up = MAX_flt);
	bool Free(FVector2D World, float Gap);
	void Finish();

	int32 Map = -1;
	/** Where the level had its sun. */
	FRotator Sun;
	bool bKnown = false;
	/** Heights in cm on a grid. */
	TArray<float> High, Decks;
	TArray<TPair<FVector2D, float>> Taken;
	TMap<FString, TArray<FTransform>> Waiting;
	/** Meshes that make room for towers. */
	TSet<FString> Soft;
	struct FLow { TWeakObjectPtr<UInstancedStaticMeshComponent> In; int32 Index; FTransform At; float Wide = 0.f; };
	TArray<FLow> Lows;
	/** Where towers stand, so that nothing grows through them when the island is built again. */
	TMap<FVector2D, float> Rooms;
	/** The stone under towers that stand on a bank. */
	UPROPERTY() TMap<FVector2D, TObjectPtr<UStaticMeshComponent>> Stones;
	FTimerHandle Wait;
	FRandomStream Dice;

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Ground;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Things;
	UPROPERTY() TObjectPtr<ASea> Sea;
};
