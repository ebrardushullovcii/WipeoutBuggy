#pragma once

#include "CoreMinimal.h"
#include "InstanceDataTypes.h"
#include "UObject/StrongObjectPtr.h"
#include "TowerShadows.h"

class AActor;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UStaticMesh;
class UTexture2D;

/**
 * Whole towers as one mesh each. All parts of a finished tower lie in one mesh, every point knows its part, and the graphics card moves it: a small picture holds where each part
 * of each tower is right now. The game works out the same poses as before, but a tower costs one or two draws instead of one per part and paint.
 *
 * The meshes come from Tools/build_tower_skins.py, listed in Content/Data/tower_skins.json. A tower without one, or a part that isn't in its mesh, is drawn part by part as before.
 * FTowerArt owns this and passes on every handle from SkinBase on, so the towers' own code doesn't know the difference.
 */
class FTowerSkin
{
public:
	/** Works live (wb.TowerSkins, F1 > What costs speed). */
	static inline bool bEnabled = true;
	/** How much of what a tower shows has to be in a joined mesh, in percent. With less, too much of the mesh would be there for nothing. */
	static inline int32 Least = 60;
	/** How far away joined towers get their lighter versions: 1 is from 25, 65, 120 and 200 m on, 0.5 from half as far (wb.TowerSkinLodScale). */
	static inline float Reach = 1.f;
	/** The last version towers use, 1 to 4 (wb.TowerSkinLast). 3 leaves out the one for very far away. */
	static inline int32 Lightest = 4;
	/** Which version belongs to this distance, when Now is the one it shows. It only changes a little behind the border, so that it doesn't flicker. */
	static int32 PickLod(double DistCm, int32 Now, double Scale);
	/** A joined tower's shadow is drawn again once a part has moved this many cm. Below 0 it is drawn anew in every picture. */
	static inline float ShadowStep = .5f;
	void SetShadowStep(float Cm);
	/**
	 * From this version on (2 is from 65 m, 3 from 120 m) a tower's shadow stands still, so that Unreal can keep it. A single turning wheel would have the whole tower drawn again in every picture.
	 * It's drawn again when the tower gets or loses a part, a part grows or shrinks, it changes its version, or it has walked further than FarStep.
	 */
	static constexpr int32 Never = 99;
	static inline int32 StillFrom = Never;
	static constexpr double FarStep = 60.0;
	/** Draws all shadows again, because the ones that stood still may be far behind. */
	void RefreshShadows();
	/** From here on a handle means a part in a joined mesh: its tower's row times MaxParts, plus the part. */
	static constexpr int32 SkinBase = 1 << 24;
	static constexpr int32 MaxParts = 128;
	static bool IsSkin(int32 Handle) { return Handle >= SkinBase; }

	/** One joined mesh and the parts in it. */
	struct FLook
	{
		FString MeshPath;
		uint64 Has[2] = { 0, 0 };
		int32 Num = 0;
		bool Contains(int32 Part) const { return Part >= 0 && Part < MaxParts && (Has[Part >> 6] >> (Part & 63)) & 1; }
	};
	/** The mesh that covers most of what this tower shows, or none when it's better drawn part by part. */
	static const FLook* Best(FName Tower, const uint64 (&Seen)[2]);
	/** The meshes of one kind of tower, or of all, to load them before the round. */
	static TArray<FString> MeshesOf(FName Tower = NAME_None);

	void Setup(AActor* InOwner) { Owner = InOwner; }
	void Clear();
	/** Whether the graphics card has everything for this mesh. Until then Unreal draws it in a plain grey that can't move its parts, so the tower has to wait with single parts. */
	bool Ready(const FLook* Look, int32 Lod);
	/** Room for one tower, or none while its mesh isn't ready. Its parts stay hidden until Show. */
	int32 Open(const FLook* Look, int32 Lod, const FVector& Where);
	void Close(int32& Row);
	const FLook* LookOf(int32 Row) const { return Rows.IsValidIndex(Row) ? Rows[Row].Look : nullptr; }
	void SetLod(int32 Row, int32 Lod);
	int32 Show(int32 Row, int32 Part, const FTransform& At);
	/** 1 is solid, less is see-through, see TowerFade.h. False while the graphics card isn't ready for that yet: the tower stays as it is, so ask again. */
	bool SetSeen(int32 Row, float Seen);
	/** Gets the see-through twin of its mesh ready before anybody needs it. */
	void WarmSeen(int32 Row) { if (Rows.IsValidIndex(Row) && Rows[Row].Look) FindShown(Rows[Row].Look, Rows[Row].Lod, false, true); }
	void Update(int32 Handle, const FTransform& At, bool bEmitVelocity);
	void Hide(int32 Handle);
	/** Once per frame, after all towers have moved: sends the rows that changed to the graphics card. */
	void EndFrame();

	/** Build camera only. Leave every instance and its driving visibility intact. */
	template<class F> void VisitMeshes(const F& Visit) const
	{
		for (const FShown& S : Meshes) if (auto* C = S.Mesh.Get()) Visit(C);
	}

private:
	/** A part's place in the world, ready for the shader. */
	struct FPlace { FVector3f X = FVector3f::ZeroVector, Y = FVector3f::ZeroVector, Z = FVector3f::ZeroVector; FVector At = FVector::ZeroVector; };
	struct FRow
	{
		const FLook* Look = nullptr;
		int32 Lod = 0, Comp = INDEX_NONE, ShadeComp = INDEX_NONE;  // ShadeComp: the lighter mesh that throws its shadow, if there is one
		FPrimitiveInstanceId Id, ShadeId;
		FVector Anchor = FVector::ZeroVector;
		uint64 Touched = 0;
		float Seen = 1.f;
		bool bSend = false, bSettle = false, bStale = false, bOther = true;  // stale: the shadow is behind. other: it has more or fewer parts than its shadow
		FTowerShadows::FClock Clock;
		TArray<FPlace> Now, Before, Shade;  // Shade: where the parts were when the shadow was last drawn
	};
	struct FShown { const FLook* Look = nullptr; int32 Lod = 0; bool bShade = false, bThin = false; TWeakObjectPtr<UInstancedStaticMeshComponent> Mesh; };

	int32 FindShown(const FLook* Look, int32 Lod, bool bShade = false, bool bThin = false);
	void Place(FRow& Row, int32 Index);
	void PlaceIn(int32 Want, int32& Comp, FPrimitiveInstanceId& Id, const FVector& Anchor, int32 Index);
	void TakeFrom(int32 Comp, FPrimitiveInstanceId& Id);
	void TakeOut(FRow& Row);
	void Touch(FRow& Row);
	static bool MovedSince(const FRow& Row, bool bFar);
	UMaterialInterface* Wired(UMaterialInterface* Paint, bool bThin = false);
	UTexture2D* Picture();
	static FPlace From(const FTransform& T);

	TWeakObjectPtr<AActor> Owner;
	TArray<FRow> Rows;
	/** What the picture holds, two lines per row. */
	TArray<FVector4f> Lines;
	TArray<FShown> Meshes;
	TMap<TWeakObjectPtr<UMaterialInterface>, TStrongObjectPtr<UMaterialInstanceDynamic>> Paints, ThinPaints;
	TStrongObjectPtr<UTexture2D> Poses;
	/** FTowerShadows::Version as it was in the last frame. */
	int32 ShadeVersion = 0;
};
