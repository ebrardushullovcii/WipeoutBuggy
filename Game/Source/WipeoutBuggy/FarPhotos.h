#pragma once

#include "CoreMinimal.h"
#include "Engine/TextureRenderTarget2D.h"
#include "InstancePool.h"
#include "UObject/StrongObjectPtr.h"

class ACrowd;
class USceneCaptureComponent2D;
struct FSurfer;

/**
 * The far crowd as photos. A small camera far above the map takes pictures of the surfers' real models, in the pose and from the side they are seen right now, and keeps them in one sheet.
 * Everybody far away is then a flat card with one of those pictures, all of them in a single draw order with two triangles each.
 *
 * - A picture is only taken when somebody needs one that isn't there yet, up to 16 at once. Until it's there he is drawn as a model, so nobody is ever missing.
 * - Pictures get taken again when the camera has turned a lot since, because the light comes from another side then.
 * - Whoever is doing something special (tumbling, frozen in a pop, carrying things, a boss) stays a model.
 *
 * For phones: [WipeoutBuggy.Picture] FarPhotos=True in IOSGame.ini. Elsewhere -FarPhotos or F1 > Far crowd as photos. The paint is made by Tools/build_far_photos.py.
 */
struct FFarPhotos
{
	/** -1 is what the platform says. */
	static inline int32 Mode = -1;
	static inline float FromMetres = 40.f;
	/** The least number of pictures between two shots. */
	static inline int32 Every = 2;
	/** Degrees the camera may turn before a picture counts as old. */
	static inline float OldAfter = 50.f;
	static bool PlatformDefault();
	static bool On() { return Mode < 0 ? PlatformDefault() : Mode > 0; }

	static inline int32 NowCards = 0, NowKept = 0, Shots = 0, Missing = 0;

	void Begin(ACrowd& Crowd, const FVector& Eye, const FVector& Forward);
	/** True when he is drawn as a card, and nothing else of him is needed. */
	bool Add(ACrowd& Crowd, const FSurfer& S, int32 Model, const FTransform& At, TConstArrayView<float> Nums);
	void End(ACrowd& Crowd);
	void Clear();

	FInstancePool Cards;

private:
	static constexpr int32 Dots = 64, Columns = 32, Rows = 32, ShotColumns = 8, ShotRows = 2, Sides = 12, Poses = 8;
	struct FCell
	{
		uint64 Key = 0;
		uint64 Used = 0;
		float Yaw = 0.f;      // of the camera, when it was taken
		int16 Kind = 0, Model = 0;
		uint8 Gear = 0, Side = 0, Pitch = 0;
		float Frame = 0.f;
		bool bReady = false, bWaits = false;
	};
	struct FModel { FInstancePool Pool; uint64 Since = 0; };

	bool Prepare(ACrowd& Crowd);
	UStaticMesh* MeshOf(const ACrowd& Crowd, const FCell& C) const;
	static void Size(const UStaticMesh& Mesh, float& OutMiddle, float& OutHalf);
	FModel* Stage(ACrowd& Crowd, UStaticMesh* Mesh);
	void TakeOver();
	void Shoot(ACrowd& Crowd);

	TStrongObjectPtr<UTextureRenderTarget2D> Sheet, Shot;
	TWeakObjectPtr<USceneCaptureComponent2D> Lens;
	TMap<UStaticMesh*, TUniquePtr<FModel>> Models;
	TMap<uint64, int32> Where;
	TArray<FCell> Cells;
	TArray<int32> Waiting, Old, InShot;
	FVector Eye = FVector::ZeroVector;
	float CameraYaw = 0.f;
	uint64 Picture = 0, LastShot = 0;
	bool bActive = false, bFailed = false;
};
