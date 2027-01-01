#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "MeshDescription.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "MeshDescription.h"
#include "PhoneCrowd.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include <initializer_list>

/**
 * Phones have no Nanite and draw the plain model inside each Nanite model instead, which comes with every triangle.
 * While cooking for iOS, and only then, static meshes are trimmed in memory so no shared asset file changes and Windows cooks as before:
 *   1. Geometry measurement on SourceModel 0: counts connected small islands (raised letters, numbers, geometry faces) and measures exact
 *      surface area & bounds scale matching UE 5.9 NaniteBuilder's FallbackRelativeError formula.
 *   2. Non-solid Nanite meshes:
 *      - Models with small geometry detail (letters/numbers/faces) keep their full model (<= 15k tris) or ultra-mild 0.15 cm error.
 *      - Close/drivable-range models use pixel-bounded RelativeError (0.50 cm -> <= 1.1 px at 3 m, <= 0.66 px at 5 m) so curved props
 *        like loudspeakers never turn into flat facets, while flat walls still simplify hard.
 *      - Far/backdrop/macro scenery (>= 25 m or far-named) uses 4.0 cm RelativeError.
 *   3. Solid Nanite meshes (>= 5k tris): grounds (>= 100k) thin to 20%, other solid meshes thin to 50% unless they carry small geometry detail.
 *   4. Multi-LOD non-solid meshes: strip LOD0 via MinLOD=1 unless protected (cars, items, single-tower parts whose LOD1 is 25 m away,
 *      measured letter/face geometry, or LOD1 losing > 8% surface area).
 *   5. Smaller vertex/index data (no lightmap UVs, no high-precision tangents, no ray tracing, no distance fields) and unused Chaos TriMesh
 *      collision stripping on strictly whitelisted purely-visual NoCollision folders.
 *   -PhoneMeshes   previews visual mesh thinning in a game started from the editor (with -es31).
 */
namespace PhoneMeshes
{
	// Independent 1-line kill switches for bisecting/tuning on Mac.
	constexpr bool bProtectMeasuredDetail = true; // Keep full detail on meshes with small disconnected islands (letters, numbers, faces)
	constexpr bool bUsePixelErrorFallback = true; // Pixel-bounded RelativeError (0.5 cm close / 4.0 cm far) instead of blind 25% PercentTriangles
	constexpr bool bKeepTowerPartLod0 = true;     // Keep LOD0 on /Game/Art/Towers/ parts (whose LOD1 was built for 25 m away; TowerSkins still uses LOD1)

	constexpr float Share = 0.25f;      // fallback share when bUsePixelErrorFallback is off
	constexpr float Least = 300.f;      // minimum tris when bUsePixelErrorFallback is off
	constexpr float CloseErrorCm = 0.50f;  // <= 1.1 px at 3 m, <= 0.66 px at 5 m on phone (2868x1320 @ 70% scale, 70 deg FOV)
	constexpr float DetailErrorCm = 0.15f; // ultra-mild error for >15k-tri models with raised letters/faces
	constexpr float FarErrorCm = 4.0f;     // <= 0.9 px at 30 m for distant backdrops/cliffs/macro structures
	constexpr float GroundShare = 0.2f, SolidShare = 0.5f; // of the ground, and of other big solid things like the lighthouse
	constexpr uint32 SolidFrom = 5000;  // triangles. Below that a solid thing stays as it is
	constexpr uint32 GroundFrom = 100000; // so big that it's the ground, and that throws no shadow on phones
	constexpr uint32 NaniteThinFrom = 1200; // below this, thinning a close Nanite mesh saves almost nothing and creates visible facets
	constexpr uint32 DetailFullUpTo = 250000; // keep 100% full model on letter/number/face/flat-paint meshes (including Ship Deck_paint at 175k tris)
	static int32 CountNanite = 0, CountDetailKept = 0, CountLod0 = 0, CountVerts = 0, CountNoCol = 0, CountSimpleOnly = 0;

	static bool HasAny(const FString& Haystack, std::initializer_list<const TCHAR*> Needles)
	{
		for (const TCHAR* N : Needles) if (Haystack.Contains(N, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool StartsWithAny(const FString& Haystack, std::initializer_list<const TCHAR*> Prefixes)
	{
		for (const TCHAR* P : Prefixes) if (Haystack.StartsWith(P, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static uint32 Triangles(const UStaticMesh* Mesh)
	{
		if (Mesh->GetNumSourceModels() < 1) return 0;
		const uint32 Known = Mesh->GetSourceModel(0).CacheMeshDescriptionTrianglesCount;
		return Known == MAX_uint32 ? 0 : Known;
	}

	static bool IsFoliageOrScatter(const FString& Pkg, const FString& Name)
	{
		if (Pkg.Contains(TEXT("/Plants/"), ESearchCase::IgnoreCase)) return true;
		return HasAny(Name, {
			TEXT("Foliage"), TEXT("Grass"), TEXT("Leaf"), TEXT("Leaves"), TEXT("Bush"),
			TEXT("Shrub"), TEXT("Flower"), TEXT("Pebble"), TEXT("Weed"), TEXT("Fern"),
			TEXT("Kelp"), TEXT("Palm"), TEXT("Tree"), TEXT("Scatter_"), TEXT("Cactus"),
			TEXT("Agave"), TEXT("Dune_"), TEXT("Citrus_"), TEXT("Heliconia_")
		});
	}

	static bool IsFarOnly(const FString& Pkg, const FString& Name)
	{
		if (Pkg.Contains(TEXT("/Sky/"), ESearchCase::IgnoreCase)) return true;
		return HasAny(Name, {
			TEXT("Cumulus"), TEXT("Hinterland"), TEXT("Far_"), TEXT("_Far"), TEXT("Mountain"),
			TEXT("Horizon"), TEXT("Backdrop"), TEXT("Sky"), TEXT("Belly"), TEXT("Cloud"),
			TEXT("Distant"), TEXT("Cliff")
		});
	}

	struct FMeshMetrics
	{
		bool bValid = false;
		float TotalArea = 0.f;
		float ScaleS = 100.f;
		float MaxSide = 0.f;
		float MinSide = 0.f;
		int32 TotalIslands = 0;
		int32 LetterIslands = 0;
		int32 ContrastSmallIslands = 0;
		bool bIsFlatGraphic = false;
		bool bHasLettersOrFaces = false;
	};

	/** Measures surface area, bounds scale (matching UE 5.9 NaniteBuilder.cpp), and small disconnected islands (letters/numbers/faces). */
	static FMeshMetrics MeasureGeometry(const UStaticMesh* Mesh, const FString& Pkg, const FString& Name)
	{
		FMeshMetrics Out;
		if (Mesh->GetNumSourceModels() < 1) return Out;
		const FMeshDescription* Desc = Mesh->GetMeshDescription(0);
		if (!Desc || Desc->Triangles().Num() == 0) return Out;

		const FStaticMeshConstAttributes Attr(*Desc);
		const auto Where = Attr.GetVertexPositions();
		const int32 NumTris = Desc->Triangles().Num();

		// Skip island Union-Find on massive >80k-tri terrain grounds; still compute ScaleS from bounds.
		if (NumTris > 80000)
		{
			const FBox Bounds = Mesh->GetBoundingBox();
			const FVector Size = Bounds.GetSize();
			Out.MaxSide = float(Size.GetMax());
			const float BoundsArea = float(2.0 * (Size.X * Size.Y + Size.Y * Size.Z + Size.Z * Size.X));
			Out.TotalArea = BoundsArea * 0.5f;
			Out.ScaleS = FMath::Sqrt(FMath::Max(BoundsArea, 1.f));
			Out.bValid = true;
			return Out;
		}

		struct FTriRec { int32 RepV; float Area; int32 Group; FBox3f Box; };
		TArray<FTriRec> TriRecs;
		TriRecs.Reserve(NumTris);

		TMap<FIntVector, int32> Welded;
		Welded.Reserve(NumTris);
		TArray<int32> Parent;
		Parent.Reserve(NumTris);

		auto FindRoot = [&Parent](int32 X) -> int32
		{
			while (Parent[X] != X)
			{
				Parent[X] = Parent[Parent[X]];
				X = Parent[X];
			}
			return X;
		};
		auto UnionV = [&Parent, &FindRoot](int32 A, int32 B)
		{
			const int32 RA = FindRoot(A), RB = FindRoot(B);
			if (RA != RB) Parent[RB] = RA;
		};
		auto WeldVertex = [&Welded, &Parent](const FVector3f& P) -> int32
		{
			// 2.5 mm grid merges hard-edge / UV-split faces of a single letter into one island.
			const FIntVector Key(FMath::RoundToInt(P.X * 4.f), FMath::RoundToInt(P.Y * 4.f), FMath::RoundToInt(P.Z * 4.f));
			if (const int32* Found = Welded.Find(Key)) return *Found;
			const int32 NewId = Parent.Add(Parent.Num());
			Welded.Add(Key, NewId);
			return NewId;
		};

		FBox3f TotalBounds(ForceInit);
		TMap<int32, float> GroupAreas;

		for (const FTriangleID Id : Desc->Triangles().GetElementIDs())
		{
			FVector3f P[3];
			int32 W[3];
			FBox3f TriBox(ForceInit);
			for (int32 k = 0; k < 3; ++k)
			{
				const FVertexInstanceID VI = Desc->GetTriangleVertexInstance(Id, k);
				P[k] = Where[Desc->GetVertexInstanceVertex(VI)];
				TriBox += P[k];
				TotalBounds += P[k];
				W[k] = WeldVertex(P[k]);
			}
			UnionV(W[0], W[1]);
			UnionV(W[0], W[2]);

			const float Area = 0.5f * ((P[1] - P[0]) ^ (P[2] - P[0])).Size();
			const int32 Group = Desc->GetTrianglePolygonGroup(Id).GetValue();
			Out.TotalArea += Area;
			GroupAreas.FindOrAdd(Group) += Area;
			TriRecs.Add({ W[0], Area, Group, TriBox });
		}

		if (Out.TotalArea <= 1e-4f || !TotalBounds.IsValid) return Out;

		const FVector3f Size = TotalBounds.GetSize();
		Out.MaxSide = Size.GetMax();
		Out.MinSide = Size.GetMin();
		const float BoundsArea = 2.0f * (Size.X * Size.Y + Size.Y * Size.Z + Size.Z * Size.X);
		Out.ScaleS = FMath::Sqrt(FMath::Max(FMath::Min(2.0f * Out.TotalArea, BoundsArea), 1.f));
		Out.bValid = true;

		if (!bProtectMeasuredDetail || IsFoliageOrScatter(Pkg, Name)) return Out;

		struct FIsland
		{
			int32 Tris = 0;
			float Area = 0.f;
			FBox3f Box = FBox3f(ForceInit);
			int32 PrimaryGroup = 0;
			float BestGroupTriArea = -1.f;
		};
		TMap<int32, FIsland> Islands;
		for (const FTriRec& T : TriRecs)
		{
			FIsland& Isl = Islands.FindOrAdd(FindRoot(T.RepV));
			++Isl.Tris;
			Isl.Area += T.Area;
			Isl.Box += T.Box;
			if (T.Area > Isl.BestGroupTriArea)
			{
				Isl.BestGroupTriArea = T.Area;
				Isl.PrimaryGroup = T.Group;
			}
		}

		Out.TotalIslands = Islands.Num();
		const bool bMultiMat = GroupAreas.Num() >= 2;
		for (const TPair<int32, FIsland>& Pair : Islands)
		{
			const FIsland& Isl = Pair.Value;
			if (Isl.Tris < 2 || !Isl.Box.IsValid) continue;
			const float IslSide = Isl.Box.GetSize().GetMax();
			const float AreaShare = Isl.Area / Out.TotalArea;
			if (AreaShare >= 0.08f) continue;

			// Raised letters, numbers, clock ticks, dials, eyes/mouths: small disconnected 3D islands (0.5 cm .. 150 cm).
			if (IslSide >= 0.5f && IslSide <= 150.f)
			{
				++Out.LetterIslands;
			}
			// Small islands painted in a contrasting secondary material (< 25% of mesh area), e.g. white text on a sign or eyes on a face.
			if (bMultiMat && IslSide >= 0.5f && IslSide <= 200.f)
			{
				if (const float* GA = GroupAreas.Find(Isl.PrimaryGroup); GA && (*GA / Out.TotalArea) < 0.25f)
				{
					++Out.ContrastSmallIslands;
				}
			}
		}

		// Flat/coplanar painted graphics (compass roses, deck/runway/dam markings, flat signs/plaques) have zero curvature,
		// so any geometric error simplifier shreds their colored patterns across interior triangles.
		const bool bVeryFlat = Out.MaxSide > 80.f && Out.MinSide < 60.f && (Out.MinSide / Out.MaxSide) < 0.05f;
		const bool bRoadOrWater = HasAny(Name, { TEXT("Road"), TEXT("Ground"), TEXT("Snow"), TEXT("Sand"), TEXT("Flood"), TEXT("Water"), TEXT("Pool"), TEXT("Falls") });
		Out.bIsFlatGraphic = bVeryFlat && !bRoadOrWater && (Out.TotalIslands >= 4 || bMultiMat);

		Out.bHasLettersOrFaces = (Out.LetterIslands >= 4) || (Out.ContrastSmallIslands >= 3) || Out.bIsFlatGraphic;
		return Out;
	}

	/** Measures whether LOD1 loses > 8% surface area relative to LOD0 (for multi-LOD meshes with explicit LOD1 MeshDescription). */
	static bool DoesLod1LoseSurfaceArea(const UStaticMesh* Mesh, float Area0)
	{
		if (Area0 <= 1e-4f || Mesh->GetNumSourceModels() < 2) return false;
		const FMeshDescription* Desc1 = Mesh->GetMeshDescription(1);
		if (!Desc1 || Desc1->Triangles().Num() == 0) return false;

		const FStaticMeshConstAttributes Attr(*Desc1);
		const auto Where = Attr.GetVertexPositions();
		float Area1 = 0.f;
		for (const FTriangleID Id : Desc1->Triangles().GetElementIDs())
		{
			const FVector3f P0 = Where[Desc1->GetVertexInstanceVertex(Desc1->GetTriangleVertexInstance(Id, 0))];
			const FVector3f P1 = Where[Desc1->GetVertexInstanceVertex(Desc1->GetTriangleVertexInstance(Id, 1))];
			const FVector3f P2 = Where[Desc1->GetVertexInstanceVertex(Desc1->GetTriangleVertexInstance(Id, 2))];
			Area1 += 0.5f * ((P1 - P0) ^ (P2 - P0)).Size();
		}
		return ((Area0 - Area1) / Area0) > 0.08f;
	}

	static bool IsProtectedVisualDetail(const FString& Pkg, const FString& Name)
	{
		// Keep LOD0 on player's own cars and close-up pickups/items (chests, XP stars), plus raised-letter signs and paint-driven waves.
		if (StartsWithAny(Pkg, { TEXT("/Game/Art/Car/"), TEXT("/Game/Art/Cars/"), TEXT("/Game/Art/One/car/"), TEXT("/Game/Art/Items/") })) return true;
		if (Name.Equals(TEXT("Fin_GreatWave"), ESearchCase::IgnoreCase)) return true;
		return HasAny(Name, {
			TEXT("Sign"), TEXT("Board"), TEXT("Score"), TEXT("GhostPrice_"), TEXT("Critics"),
			TEXT("Barry"), TEXT("Queue"), TEXT("Quartet"), TEXT("Toll"), TEXT("Pennant"),
			TEXT("Word"), TEXT("Card"), TEXT("Hat_"), TEXT("BigCheese"), TEXT("StartNow"),
			TEXT("StandToday"), TEXT("SoapSurfer"), TEXT("RideRing"), TEXT("LiftFridge"),
			TEXT("DamLeak"), TEXT("DamBurst"), TEXT("PlugholeToys"), TEXT("PipeTub"),
			TEXT("Sweeper"), TEXT("Ice_Cube_"), TEXT("Ski_Pupil_"), TEXT("Combine"), TEXT("Kelvin_Job"),
			TEXT("_paint"), TEXT("paint_"), TEXT("Letter"), TEXT("Gate"), TEXT("Clock"), TEXT("Dial"), TEXT("Label"),
			TEXT("Ochre_road"), TEXT("Keepers_trail"), TEXT("Ski_tracks"), TEXT("Cobbles"), TEXT("Puddles"),
			TEXT("Line_"), TEXT("Arrow_"), TEXT("_deck"), TEXT("Kick_"), TEXT("_span"), TEXT("Quay"), TEXT("StartNumber"), TEXT("BeachBall")
		});
	}

	static bool IsVisualOnlyNoCollisionFolder(const FString& Pkg)
	{
		// Strictly whitelisted folders whose static meshes are rendered with NoCollision everywhere (InstancePool / BuggyPawn visual meshes).
		// Excludes /Game/Art/Map/, /Game/Art/Maps/, /Game/Art/Race/Tracks/, /Game/Art/Plants/, /Game/Art/Tank/ (grounds, walls, InTheWay, hulls).
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Crowd/"),
			TEXT("/Game/Art/Towers/"),
			TEXT("/Game/Art/TowerSkins/"),
			TEXT("/Game/Art/Merged/"),
			TEXT("/Game/Art/Props/"),
			TEXT("/Game/Art/Cars/"),
			TEXT("/Game/Art/Car/"),
			TEXT("/Game/Art/One/car/"),
			TEXT("/Game/Art/Race/Rivals/"),
			TEXT("/Game/Art/Race/Items/"),
			TEXT("/Game/Art/Race/Seagull/"),
			TEXT("/Game/Art/Items/"),
			TEXT("/Game/Art/Pieces/"),
			TEXT("/Game/Art/Water/")
		});
	}

	static bool IsNonMirroredFolder(const FString& Pkg)
	{
		// Instanced/pooled meshes that never use negative scale (maps, race tracks and cars can mirror parts).
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Crowd/"),
			TEXT("/Game/Art/Towers/"),
			TEXT("/Game/Art/TowerSkins/"),
			TEXT("/Game/Art/Merged/"),
			TEXT("/Game/Art/Props/"),
			TEXT("/Game/Art/Items/"),
			TEXT("/Game/Art/Pieces/")
		});
	}

	static bool NameLooksSolid(const FString& Name)
	{
		return HasAny(Name, {
			TEXT("_Solid"), TEXT("_Col_"), TEXT("Solid"), TEXT("Ground"), TEXT("Track"),
			TEXT("Wall"), TEXT("Ramp"), TEXT("Bridge"), TEXT("Tank"), TEXT("Gate"),
			TEXT("Find_"), TEXT("Show_")
		});
	}

	/** A cook has already prepared the full version for the phone by now and would keep it. So that one goes, and the cook makes the lighter one. The shape for driving comes from the PC's version, which stays. */
	static void Renew(UStaticMesh* Mesh, bool bBuild)
	{
		if (bBuild) { Mesh->Build(true); return; }
		FStaticMeshRenderData* Data = Mesh->GetRenderData();
		if (!Data) return;
		Mesh->ClearAllCachedCookedPlatformData();
		Data->SupportedPlatforms.Empty();
	}

	static bool LightenSolid(UStaticMesh* Mesh, bool bHasDetail)
	{
		const uint32 Known = Triangles(Mesh);
		if (Known < SolidFrom || Mesh->GetNumSourceModels() != 1) return false;
		// Never thin non-ground solid meshes that carry measured raised letters/numbers/faces.
		if (Known < GroundFrom && bHasDetail) return false;
		// Grounds that carry ground-hugging roads, trails, tracks, or paint overlays only 1.2-6 cm above their triangles
		// (Coast Switchback_ochre_road 1.2 cm / Keepers_trail 1.9 cm, Ship Deck_paint 3.5 cm, Dam road paint 5 cm,
		// Airport Runway/Taxiway paint 6 cm, Ski_tracks) keep 50% instead of 20% so thinned triangles never poke through.
		const FString MeshName = Mesh->GetName();
		const bool bPaintedGround = MeshName.Equals(TEXT("Sunbreak_ground"), ESearchCase::IgnoreCase)
			|| MeshName.Equals(TEXT("Ship_ground"), ESearchCase::IgnoreCase)
			|| MeshName.Equals(TEXT("Airport_ground"), ESearchCase::IgnoreCase)
			|| MeshName.Equals(TEXT("Dam_ground"), ESearchCase::IgnoreCase)
			|| MeshName.Equals(TEXT("Ski_valley_ground"), ESearchCase::IgnoreCase);
		const float Part = (Known >= GroundFrom && !bPaintedGround) ? GroundShare : SolidShare;
		Mesh->SetNumSourceModels(2);
		FStaticMeshSourceModel& Light = Mesh->GetSourceModel(1);
		Light.BuildSettings = Mesh->GetSourceModel(0).BuildSettings;
		Light.ReductionSettings.BaseLODModel = 0;
		Light.ReductionSettings.PercentTriangles = Part;
		// The ground is painted by the colors in its corners.
		Light.ReductionSettings.VertexColorImportance = EMeshFeatureImportance::High;
		Light.ReductionSettings.SilhouetteImportance = EMeshFeatureImportance::High;
		for (int32 i = 0; i < Mesh->GetSectionInfoMap().GetSectionNumber(0); ++i)
		{
			FMeshSectionInfo Info = Mesh->GetSectionInfoMap().Get(0, i);
			if (Known >= GroundFrom) Info.bCastShadow = false;
			Mesh->GetSectionInfoMap().Set(1, i, Info);
			Mesh->GetOriginalSectionInfoMap().Set(1, i, Info);
		}
		Mesh->SetMinLOD(FPerPlatformInt(1));
		++CountNanite;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: solid %s, %d triangles, draws %.0f %% of them (%d nanite so far)"), *Mesh->GetName(), int32(Known), Part * 100.f, CountNanite);
		return true;
	}

	/** The crowd, see PhoneCrowd.h. What only comes in one version gets a second one here, and Crowd.cpp picks it. */
	static bool LightenCrowd(UStaticMesh* Mesh, const FString& Pkg)
	{
		if (Mesh->GetNumSourceModels() != 1 || !Pkg.StartsWith(TEXT("/Game/Art/Crowd/"))) return false;
		const FString Name = Mesh->GetName(), Bare = Pkg.LeftChop(1);
		const int32 Stored = int32(Triangles(Mesh)), Known = Stored ? Stored : MAX_int32 / 8;
		int32 Want = FPhoneCrowd::Wanted(Name, Known), Far = 0;
		if (!Want && FPhoneCrowd::On())
		{
			if (Name.EndsWith(TEXT("_2")) && Known < 1500 && !FPackageName::DoesPackageExist(Bare + TEXT("3")) && FPackageName::DoesPackageExist(Bare + TEXT("0"))) Far = FPhoneCrowd::Far;
			// The giant, the van and the king come with 60,000 to 90,000 triangles and nothing lighter. The other bosses have 16,000 and 5,000 from a little farther away.
			else if (Name.EndsWith(TEXT("_0")) && Known > 30000 && !FPackageName::DoesPackageExist(Bare + TEXT("1"))) { Want = FPhoneCrowd::Boss; Far = FPhoneCrowd::FarBoss; }
		}
		if (!Want && !Far) return false;
		FMeshDescription* Shape = Mesh->GetMeshDescription(0);
		if (!Shape) return false;
		const int32 Was = Shape->Triangles().Num();
		int32 Is = Was, IsFar = 0;
		UStaticMesh::FCommitMeshDescriptionParams Quiet;
		Quiet.bMarkPackageDirty = false;
		Mesh->GetSourceModel(0).BuildSettings.bRecomputeNormals = false; // the reduced ones bring their own
		if (Want)
		{
			Is = FPhoneCrowd::Lighten(*Shape, Want);
			Mesh->CommitMeshDescription(0, Quiet);
		}
		if (Far)
		{
			FMeshDescription Light = *Mesh->GetMeshDescription(0);
			IsFar = FPhoneCrowd::Lighten(Light, Far);
			Mesh->SetNumSourceModels(2);
			Mesh->GetSourceModel(1).BuildSettings = Mesh->GetSourceModel(0).BuildSettings;
			Mesh->CreateMeshDescription(1, MoveTemp(Light));
			Mesh->CommitMeshDescription(1, Quiet);
			for (int32 i = 0; i < Mesh->GetSectionInfoMap().GetSectionNumber(0); ++i)
			{
				Mesh->GetSectionInfoMap().Set(1, i, Mesh->GetSectionInfoMap().Get(0, i));
				Mesh->GetOriginalSectionInfoMap().Set(1, i, Mesh->GetOriginalSectionInfoMap().Get(0, i));
			}
			Mesh->bAutoComputeLODScreenSize = false;
			Mesh->GetSourceModel(0).ScreenSize = FPerPlatformFloat(1.f);
			Mesh->GetSourceModel(1).ScreenSize = FPerPlatformFloat(.35f);
		}
		++CountNanite;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: crowd %s, %d triangles, now %d, far %d"), *Name, Was, Is, IsFar);
		return true;
	}

	static bool LightenNaniteFallback(UStaticMesh* Mesh, const FString& Pkg, const FString& Name, const FMeshMetrics& M, bool bHasDetail)
	{
		if (Mesh->GetNumSourceModels() < 1) return false;
		const uint32 Known = Triangles(Mesh);
		FMeshNaniteSettings Now = Mesh->GetNaniteSettings();

		// 1. Raised letters, numbers, geometry faces, and protected detail: keep full model (or ultra-mild 0.15 cm error if >15k tris).
		if (bHasDetail)
		{
			++CountDetailKept;
			if (Known <= DetailFullUpTo || !M.bValid)
			{
				if (Now.FallbackTarget == ENaniteFallbackTarget::PercentTriangles && Now.FallbackPercentTriangles >= 0.999f)
				{
					return false;
				}
				Now.FallbackTarget = ENaniteFallbackTarget::PercentTriangles;
				Now.FallbackPercentTriangles = 1.0f;
				Mesh->SetNaniteSettings(Now);
				UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: detail kept full %s (tris=%u, letter_isl=%d, contrast_isl=%d)"),
					*Name, Known, M.LetterIslands, M.ContrastSmallIslands);
				return true;
			}
			const float DetailRelErr = FMath::Clamp(DetailErrorCm / FMath::Max(0.01f * M.ScaleS, 1.f), 0.02f, 0.25f);
			Now.FallbackTarget = ENaniteFallbackTarget::RelativeError;
			Now.FallbackRelativeError = DetailRelErr;
			Mesh->SetNaniteSettings(Now);
			UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: detail mild %s (tris=%u, relErr=%.3f, letter_isl=%d, contrast_isl=%d)"),
				*Name, Known, DetailRelErr, M.LetterIslands, M.ContrastSmallIslands);
			return true;
		}

		if (Known > 0 && Known < NaniteThinFrom) return false;

		if (bUsePixelErrorFallback && M.bValid)
		{
			// Exact inverse of NaniteBuilder.cpp: FallbackTargetError = FallbackRelativeError * 0.01f * ScaleS.
			// Use a tiny lower clamp (0.001f) so large roads (e.g. 600 m Salt_road chunks with ScaleS ~17,000 cm) really stay at 0.50 cm
			// instead of clamping up to 7-8 cm and poking through 3.1 cm painted track stripes!
			const bool bFar = IsFarOnly(Pkg, Name);
			const float TargetCm = bFar ? FarErrorCm : CloseErrorCm;
			const float TargetRelErr = FMath::Clamp(TargetCm / FMath::Max(0.01f * M.ScaleS, 1.f), 0.0005f, bFar ? 2.5f : 1.0f);

			// Never loosen an asset that already uses a tighter RelativeError.
			if (Now.FallbackTarget == ENaniteFallbackTarget::RelativeError && Now.FallbackRelativeError <= TargetRelErr)
			{
				return false;
			}
			Now.FallbackTarget = ENaniteFallbackTarget::RelativeError;
			Now.FallbackRelativeError = TargetRelErr;
			Mesh->SetNaniteSettings(Now);
			++CountNanite;
			return true;
		}

		// Legacy blind percentage fallback (only used if bUsePixelErrorFallback is flipped off).
		const float Wanted = Known == 0 ? Share : FMath::Clamp(Least / float(Known), Share, 1.f);
		if (Now.FallbackTarget == ENaniteFallbackTarget::PercentTriangles && Now.FallbackPercentTriangles <= Wanted)
		{
			return false;
		}
		Now.FallbackTarget = ENaniteFallbackTarget::PercentTriangles;
		Now.FallbackPercentTriangles = Wanted;
		Mesh->SetNaniteSettings(Now);
		++CountNanite;
		return true;
	}

	static void Tune(UStaticMesh* Mesh, const FString& Pkg, bool bBuild)
	{
		const FString Name = Mesh->GetName();
		UBodySetup* Body = Mesh->GetBodySetup();
		const bool bComplexSolid = Body && Body->GetCollisionTraceFlag() == CTF_UseComplexAsSimple;
		const bool bCrowd = LightenCrowd(Mesh, Pkg);
		bool bRenderChanged = bCrowd;

		const bool bNeedsMeasure = Mesh->IsNaniteEnabled() || (!bComplexSolid && Mesh->GetNumSourceModels() >= 2);
		const FMeshMetrics Metrics = bNeedsMeasure ? MeasureGeometry(Mesh, Pkg, Name) : FMeshMetrics();
		const bool bHasDetail = IsProtectedVisualDetail(Pkg, Name) || Metrics.bHasLettersOrFaces;

		// 1 & 2. Nanite meshes: lighten solid meshes via LOD1, and set pixel-bounded fallback on non-solid meshes.
		if (Mesh->IsNaniteEnabled())
		{
			if (bComplexSolid) bRenderChanged |= LightenSolid(Mesh, bHasDetail);
			else bRenderChanged |= LightenNaniteFallback(Mesh, Pkg, Name, Metrics, bHasDetail);
		}

		// 3. Strip LOD0 on multi-LOD non-solid meshes where LOD1 is safe up close:
		//    - Keeps LOD0 on cars, items, IsProtectedVisualDetail (all lighten_models.py LETTERS/FULL_ONLY props),
		//      single-tower parts (/Game/Art/Towers/ whose LOD1 is 25 m away), and non-prebuilt multi-LOD meshes with small-island detail.
		//    - TowerSkins (~40k-tri LOD1 verified sharp), Crowd, and Props (0.5 cm LOD1 built by lighten_models.py) have many sub-part islands
		//      that are not raised letters, so they keep MinLOD=1 unless protected by IsProtectedVisualDetail or >8% LOD1 area loss.
		const bool bTowerPart = bKeepTowerPartLod0 && Pkg.StartsWith(TEXT("/Game/Art/Towers/"), ESearchCase::IgnoreCase);
		const bool bTowerSkin = Pkg.StartsWith(TEXT("/Game/Art/TowerSkins/"), ESearchCase::IgnoreCase);
		const bool bPrebuiltMultiLod = bTowerSkin
			|| Pkg.StartsWith(TEXT("/Game/Art/Crowd/"), ESearchCase::IgnoreCase)
			|| Pkg.StartsWith(TEXT("/Game/Art/Props/"), ESearchCase::IgnoreCase);
		const bool bTinyProp = Pkg.StartsWith(TEXT("/Game/Art/Props/"), ESearchCase::IgnoreCase) && Triangles(Mesh) < NaniteThinFrom;
		const bool bProtectMultiLod = IsProtectedVisualDetail(Pkg, Name) || bTinyProp || (!bPrebuiltMultiLod && Metrics.bHasLettersOrFaces);
		if (!bCrowd && !bComplexSolid && Mesh->GetNumSourceModels() >= 2 && Mesh->GetMinLOD().Default < 1 && !bProtectMultiLod && !bTowerPart)
		{
			const bool bLod1TooCoarse = bProtectMeasuredDetail && !bTowerSkin && Metrics.bValid && DoesLod1LoseSurfaceArea(Mesh, Metrics.TotalArea);
			if (bLod1TooCoarse)
			{
				++CountDetailKept;
			}
			else
			{
				Mesh->SetMinLOD(FPerPlatformInt(1));
				bRenderChanged = true;
				++CountLod0;
			}
		}

		// 4. Smaller vertex/index data, no lightmap UVs, no ray tracing, no distance fields.
		if (!bBuild)
		{
			if (Mesh->bSupportRayTracing)
			{
				Mesh->bSupportRayTracing = false;
				bRenderChanged = true;
			}
			const bool bDropReversed = IsNonMirroredFolder(Pkg);
			bool bVertsChanged = false;
			for (int32 i = 0; i < Mesh->GetNumSourceModels(); ++i)
			{
				FMeshBuildSettings& Build = Mesh->GetSourceModel(i).BuildSettings;
				if (Build.bGenerateLightmapUVs) { Build.bGenerateLightmapUVs = false; bVertsChanged = true; }
				if (Build.bUseHighPrecisionTangentBasis) { Build.bUseHighPrecisionTangentBasis = false; bVertsChanged = true; }
				if (Build.DistanceFieldResolutionScale > 0.f) { Build.DistanceFieldResolutionScale = 0.f; bVertsChanged = true; }
				if (bDropReversed && Build.bBuildReversedIndexBuffer) { Build.bBuildReversedIndexBuffer = false; bVertsChanged = true; }
			}
			if (bVertsChanged)
			{
				bRenderChanged = true;
				++CountVerts;
			}
		}

		// 5. Strip unused Chaos TriMesh collision on cook (never touches CTF_UseComplexAsSimple, map/race geometry, or simple shapes).
		if (!bBuild && Body && !bComplexSolid)
		{
			const int32 SimpleCount = Body->AggGeom.GetElementCount();
			if (SimpleCount > 0)
			{
				if (Body->CollisionTraceFlag == CTF_UseDefault)
				{
					Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
					Body->InvalidatePhysicsData();
					++CountSimpleOnly;
				}
			}
			else if (IsVisualOnlyNoCollisionFolder(Pkg) && !NameLooksSolid(Name) && !Body->bNeverNeedsCookedCollisionData)
			{
				Body->bNeverNeedsCookedCollisionData = true;
				Body->ClearPhysicsMeshes();
				Body->InvalidatePhysicsData();
				++CountNoCol;
			}
		}

		if (bRenderChanged)
		{
			Renew(Mesh, bBuild);
		}

		const int32 Total = CountNanite + CountDetailKept + CountLod0 + CountVerts + CountNoCol + CountSimpleOnly;
		if (Total > 0 && Total % 1000 == 0)
		{
			UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: progress nanite=%d detail_kept=%d lod0_stripped=%d verts=%d no_col=%d simple_only=%d"),
				CountNanite, CountDetailKept, CountLod0, CountVerts, CountNoCol, CountSimpleOnly);
		}
	}

	static bool CooksForPhone()
	{
		if (!IsRunningCookCommandlet()) return false;
		ITargetPlatformManagerModule* Manager = GetTargetPlatformManager();
		if (!Manager) return false;
		const TArray<ITargetPlatform*>& All = Manager->GetActiveTargetPlatforms();
		// Never when Windows is cooked in the same run.
		return All.Num() > 0 && !All.ContainsByPredicate([](const ITargetPlatform* P) { return P->IniPlatformName() != TEXT("IOS"); });
	}

	static void Start()
	{
		const bool bTry = FParse::Param(FCommandLine::Get(), TEXT("PhoneMeshes"));
		if (!bTry && !CooksForPhone()) return;
		UE_LOG(LogTemp, Display, TEXT("PhoneMeshes: on (detail=%d pixel_err=%d tower_lod0=%d)"),
			int32(bProtectMeasuredDetail), int32(bUsePixelErrorFallback), int32(bKeepTowerPartLod0));
		// Leaves the full version of stripped LOD0s out of the package. Solid collision shapes stay stored on their own.
		if (!bTry)
		{
			if (IConsoleVariable* Strip = IConsoleManager::Get().FindConsoleVariable(TEXT("r.StaticMesh.StripMinLodDataDuringCooking"))) Strip->Set(1, ECVF_SetByCode);
			if (IConsoleVariable* StripSkel = IConsoleManager::Get().FindConsoleVariable(TEXT("r.SkeletalMesh.StripMinLodDataDuringCooking"))) StripSkel->Set(1, ECVF_SetByCode);
		}
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([bTry](const FEndLoadPackageContext& Loaded)
		{
			// All of them first: making one lighter creates objects, and Unreal stops the game when that happens while its list is being read.
			TArray<TPair<UStaticMesh*, FString>> Found;
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				const FString Pkg = Package->GetName();
				ForEachObjectWithPackage(Package, [&Found, &Pkg](UObject* O) { if (UStaticMesh* Mesh = Cast<UStaticMesh>(O)) Found.Emplace(Mesh, Pkg); return true; }, false);
			}
			for (const TPair<UStaticMesh*, FString>& Entry : Found) Tune(Entry.Key, Entry.Value, bTry);
		});
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
