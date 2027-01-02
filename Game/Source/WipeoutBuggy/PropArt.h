#pragma once

#include "CoreMinimal.h"
#include "InstancePool.h"

/** Where a thing was in the last frame, so fast movers blur and sharpen correctly. Every moving thing keeps one. */
struct FPropMemo
{
	FTransform At;
	float Frame = 0.f;
	uint64 Seen = 0;
};

class UStaticMesh;
struct FViewCull;

/**
 * The animated pieces of the weapons: sharks, ducks, whales, the parts on the car. Like the surfers they are instances that a small picture of bone
 * movements bends on the graphics card, so a hundred ducks cost one draw call. Names and clips come from Content/Data/props.json, see Tools/bake_props.py.
 */
class FPropArt
{
public:
	/** F1 "What costs speed": cache prop mesh bounds, frame view culler, and skip redundant weapon-draw work. */
	static inline bool bFastPath = true;
	/** F1 "What costs speed": defer per-instance prev transforms until a prop moves & disable WPO on static-only clips. */
	static inline bool bLazyVelocity = true;
	static void SyncAllLazyVelocity();
	void SyncLazyVelocity();
	// Set only during a sampled DrawWeapons call. Record before view culling.
	struct FGhostFrame* Recording = nullptr;
	FPropArt() = default;
	FPropArt(const FPropArt&) = delete;
	FPropArt& operator=(const FPropArt&) = delete;
	~FPropArt();
	/** Reads the list. The models then load in the background, so nothing has to stop the game when it shows up for the first time. */
	void Setup(AActor* InOwner, const TCHAR* File = TEXT("props.json"), bool bInWhenAsked = false);
	/** Whether there is such a list. A new map can bring one of its own, pieces-<Map>.json, and one for its hats, hats-<Map>.json. See docs/map-pieces.md. */
	static bool Exists(const FString& File);
	/** A prepared model. Put() can draw it without loading anything. */
	bool IsHere(FName Piece) const { const FPiece* P = FindPiece(Piece); return P && P->Pool.Mesh != nullptr; }
	bool Has(FName Piece) const { return FindPiece(Piece) != nullptr; }
	/** Optional replacements need their package as well as their entry in the list. */
	bool HasModel(FName Piece) const
	{
		const FPiece* P = FindPiece(Piece);
		return P && P->bPackaged && (!P->bAsked || P->Pool.Mesh != nullptr);
	}
	bool Has(FName Piece, FName Clip) const { const FPiece* P = FindPiece(Piece); return P && P->Clips.Contains(Clip); }
	bool CastsShadow(FName Piece) const { const FPiece* P = FindPiece(Piece); return P && P->bShadow; }
	/** Enables or disables real sun shadows on this prop set (keeping LootBox shadowed). */
	void SetShadows(bool bAllow);
	/** Loads a piece ahead of its first show, for example while the loot screen is open. In a round it comes in the background. */
	void Need(FName Piece);
	/** Loads and builds pools for every piece up front so combat never stalls on first appearance. */
	void PrewarmAll();
	/** Prewarms every FPropArt instance currently set up in the world. */
	static void PrewarmAllRegistered();
	/** Makes the pool of one piece, and leaves it hidden. */
	void Prewarm(FName Piece);
	void Each(TFunctionRef<void(FName Piece, const FString& Mesh)> Do) const;
	/** Those of one world, and whether one is still there. */
	static TArray<FPropArt*> LiveIn(const UWorld* World);
	static bool IsLive(const FPropArt* Art);
	void Begin();
	void End();
	/** Lightweight 120 Hz in-between smoothing for active weapon/prop pools. */
	void GlideBetween(float Share);
	/** Shows a piece for one frame. Time is in seconds into the clip. The transform is that of the art, which faces +Y: see Facing. */
	void Put(FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0.f, FPropMemo* Memo = nullptr, float Fade = 1.f, float Flash = 0.f);
	/** If set, it has the last word on how much of a piece can be seen. It gets the name, the model's own box, the place and the fade. */
	TFunction<float(FName, const FBox&, const FTransform&, float)> Veil;
	/** Length of a clip in seconds. */
	float Seconds(FName Piece, FName Clip) const;
	/** A named place on a piece at that moment, such as the seat in a tornado, in the piece's own space. */
	FTransform Spot(FName Piece, FName Name, FName Clip = NAME_None, float Time = 0.f) const;
	/** Turns the art so that its face looks along this yaw. */
	static FQuat Facing(float Yaw)
	{
		double S, C;
		FMath::SinCos(&S, &C, FMath::DegreesToRadians((double)Yaw - 90.0) * 0.5);
		return FQuat(0.0, 0.0, S, C);
	}

private:
	/** Loads a piece now, if it has to, and makes its pool. */
	void Make(FName Piece);
	struct FClip { float Start = 0, Count = 1, Fps = 30; bool bLoop = false; };
	struct FPiece
	{
		TMap<FName, FClip> Clips;
		FName First;
		const FClip* FirstClip = nullptr;
		mutable FName LastClipName;
		mutable const FClip* LastClipPtr = nullptr;
		TMap<FName, TMap<FName, TArray<FTransform>>> Spots;
		FInstancePool Pool;
		/** The water at the foot of the Tsunami's waves, drawn wherever the wave is. Empty for everything else. See WaveFoot.h. */
		FInstancePool Foot;
		FString Mesh;
		const UStaticMesh* CachedMesh = nullptr;
		FBox CachedBox = FBox(ForceInit);
		FVector CachedCenter = FVector::ZeroVector;
		FVector CachedExtent = FVector::ZeroVector;
		bool bMeasured = false;
		void CacheBounds(const UStaticMesh* Model);
		bool bShadow = true, bPackaged = false, bAsked = false, bActive = false, bBlends = false, bAllClipsStatic = false, bEverMoved = false;
	};
	FPiece* FindPiece(FName Piece);
	const FPiece* FindPiece(FName Piece) const;
	float Frame(const FPiece& P, FName Clip, float Time) const;
	static bool IsGlass(const FPiece& P);
	static bool CanShrink(const FPiece& P);
	void Blend(FName Name, FPiece& P);
	TMap<FName, FPiece> Pieces;
	TArray<FPiece*> ActivePieces;
	FName LastPieceName;
	FPiece* LastPiecePtr = nullptr;
	const FViewCull* FrameView = nullptr;
	AActor* Owner = nullptr;
	/** The same one, to ask whether it's still there. A list can outlive its owner's level: the new cars' painted one is never deleted, and then Owner points at memory that is gone. */
	TWeakObjectPtr<AActor> OwnerAlive;
	TSharedPtr<struct FStreamableHandle> Loading;
	bool bRegistered = false;
	/** Nothing comes by itself, only the pieces that somebody Needs. For the hats, where one of many is worn. */
	bool bWhenAsked = false;
	bool bAllowShadows = true;
	bool bLastHideEmpty = true;
};
