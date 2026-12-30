#pragma once

#include "CoreMinimal.h"
#include "WaterShow.h"
#include "DropShow.generated.h"

/** What the F1 menu switches. */
struct FDropWishes
{
	/** All of it: the drop, the boats and the signs. The water still rises. */
	bool bOn = true;
	// ---- what changes how the wave is played
	bool bKnock = true, bSplash = true, bChests = true, bRamps = true;
	/** Boats hop over the car, or dive when it comes from above. Off, they go through it. And metres between its roof and the boat. */
	bool bHop = true;
	float HopOver = .9f;
	/** Chests on top of the ones the wave has anyway. */
	float MoreChests = 1.f;
	/** M/s, share of a surfer's whole health, metres to the bank, and seconds of splashing. */
	float Speed = 11.f, Hurts = .5f, Throws = 12.f, SplashFor = 3.f;
	/** The car catches a chest from so many metres. */
	float CatchFrom = 4.f;
	// ---- what it looks like
	float Lift = .15f, WaveHigh = 1.f, DropSize = 1.f;
	bool bBloom = true, bShowSolid = false;
	/** Eight boats and eight rowers that move cost new shadows in every picture, and that in a full wave. */
	bool bShadows = false;
	/** 0 is what the round says, 1 the usual signs, 2 those of the flood. */
	int32 Signs = 0;
};

/**
 * The Drop on Redwater. The fat drop on the giant tap falls after 115 years, the desert turns into a harbour, and the regatta starts at last, with skeletons at the oars.
 * The boats go round on the river, knock over whoever wades through it, and carry the wave's chests. In the end the tap slurps it all up again. The story is docs/the-drop.md.
 */
UCLASS()
class ADropShow : public AWaterShow
{
	GENERATED_BODY()

public:
	ADropShow() { ArtFile = TEXT("drop.json"); PathFile = "regatta_river"; }
	void KeepRace(struct FMapKeep& K);
	static ADropShow* Here(const UWorld* World) { return Cast<ADropShow>(Get(World)); }
	static inline FDropWishes Wish;

	// ---- for the F1 menu
	void TryMove();
	void TryChest();
	void TryHop();
	bool TryCatch();
	FString Told() const;

protected:
	virtual void Prepare() override;
	virtual void NewRound() override;
	virtual void Turned(bool bNowUp) override;
	virtual void Show(float Dt) override;
	virtual void DrawBorrowed(FPropArt& Props) override;
	virtual void Keep(FJsonObject& Into) const override;
	virtual void Return(const FJsonObject& From) override;

private:
	static constexpr int32 Many = 8;
	/** River metres per square of the small map that says where the river is, and how wide it is, in cm. */
	static constexpr float Square = 400.f, Wide = 900.f;
	struct FBoat
	{
		/** Metres along the river. */
		double Way = 0.;
		FTransform At;
		/** Where it would be without a hop, how far over that it is (below 0 it dives), and how fast that changes. In cm. */
		FTransform Rides;
		float Hop = 0.f, HopSpeed = 0.f, HopTilt = 0.f;
		/** -1 it goes under the car, 1 over it, 0 there is no car. It keeps to that until they have passed. */
		int32 Passes = 0;
		float Wave = 0.f;
		bool bAshore = false, bChest = false;
		/** What the rower does on top of rowing, and for how long. */
		FName Move;
		float MoveTime = 0.f, Rest = 0.f;
		/** The chest is in the air since so many seconds. Below 0 it isn't. */
		float Thrown = -1.f;
		FVector From = FVector::ZeroVector;
		FPropMemo Memo[6];
	};

	void ReadRiver();
	/** A point of the river and the way it goes there, in degrees. */
	FVector2f River(double Way, float* Yaw = nullptr) const;
	/** The ground under that point, from a list. */
	float Bed(double Way) const;
	bool IsRiver(const FVector2f& At) const { return Squares.Contains(FIntPoint(FMath::FloorToInt32(At.X / Square), FMath::FloorToInt32(At.Y / Square))); }
	void Drop(float Dt);
	void Slurp();
	void Springs();
	void Signs();
	void Boats(float Dt);
	void Steer(FBoat& B, float Dt);
	void HopCar(FBoat& B, float Dt);
	void Knock(int32 Which);
	void Splashing();
	void MeetCar(int32 Which, float Dt);
	void Ramps();
	void ThrowChest(FBoat& B);
	void GiveChests();
	void ChestsAshore(bool bAll);
	void Bloom(bool bOn);
	void Hide(bool bBoats);
	bool Afloat() const;
	float BoatSize() const;

	TArray<FVector2f> Points;
	TArray<double> Ways;
	double Whole = 1.;
	TArray<float> Beds;
	float SpringBed[8] = {};
	TSet<FIntPoint> Squares;
	/** +1 or -1: on which side of the way the outer bank is. */
	float Outside = 1.f;

	FRandomStream RiverDice;
	FBoat Fleet[Many];
	double RowTime = 0.;
	float Pace = 0.f;
	/** By surfer: until when a boat leaves them alone, and who has had their splash. */
	TMap<int32, double> Bumped;
	TSet<int32> Wet;
	int32 LookAt = 0;
	bool bGave = false, bWasOnRamp = false;
	/** For the log: surfers knocked over, and chests caught. */
	int32 Knocked = 0, Caught = 0;
	double JumpRest = 0., SplashRest = 0., KnockRest = 0.;

	/** The drop on the tap, its place and how big it is right now. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Drip;
	FTransform DripAt;
	float DripSize = 1.f, Wobble = -1.f;
	double SeenHit = -1e9, WobbleRest = 0.;
	FTransform SignAt, StartAt, StandAt;
	bool bSign = false, bStart = false, bStand = false;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Dry, OldSign;
	bool bDryHidden = false, bSignHidden = false;
	struct FFlowers { TWeakObjectPtr<UStaticMeshComponent> Mesh; TArray<FTransform> Was; };
	TArray<FFlowers> Flowers;
	bool bShadows = true;
	bool bBlooms = false, bBloomNow = false;
	FPropMemo SlurpMemo[2], CrownMemo;
};
