#include "SceneryCasters.h"
#include "InstancePool.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "ViewCull.h"
#include "Async/ParallelFor.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "MaterialDomain.h"
#include "Materials/Material.h"
#include "MeshDescription.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "SpeedSwitches.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "SunShadows.h"
#include "TankActor.h"
#include "UObject/Package.h"

namespace SceneryCastersLocal
{
	/** Smaller things keep casting for themselves. Nobody misses their shadows. */
	static constexpr double Smallest = 40.;
	/** Ground with more triangles than this casts through a light grid. */
	static constexpr int32 HeavyGround = 100000;

	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "SceneryCasters"; Sw.Category = TEXT("SunShadows"); Sw.Title = TEXT("Scenery casts through hidden simple models");
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float Val) { USceneryCasters::bOn = Val > 0.5f; };
		Sw.bOptimization = false; Sw.bPrice = false; Sw.bInCostMap = false;
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });

	/** The pieces of one ground belong together. None is everything that isn't ground. */
	static FName GroundOf(const UStaticMeshComponent& Part)
	{
		const UStaticMesh& Mesh = *Part.GetStaticMesh();
		if (Part.Mobility == EComponentMobility::Movable || Part.IsA<UInstancedStaticMeshComponent>() || Part.GetCollisionEnabled() == ECollisionEnabled::NoCollision) return NAME_None;
		const FString Name = Mesh.GetName();
		if (Name.Contains(TEXT("_ground"))) return "Ground";
		if (Name.StartsWith(TEXT("Hinterland"))) return "Hinterland"; // the land beyond a race, far bigger and never up close
		return Mesh.GetNumTriangles(0) > HeavyGround ? Mesh.GetFName() : NAME_None;
	}

	/**
	 * The ground as seen from above, on a grid. Every corner takes the lowest height around it and lies a bit deeper, so the grid stays under the real ground:
	 * hills throw their shadows a step too short instead of darkening the foot of a cliff.
	 */
	static UStaticMesh* MakeGrid(FName Name, const TArray<UStaticMeshComponent*>& Pieces)
	{
		FBox Box(ForceInit);
		int32 Before = 0;
		for (const UStaticMeshComponent* Piece : Pieces) { Box += Piece->Bounds.GetBox(); Before += Piece->GetStaticMesh()->GetNumTriangles(0); }
		const double Step = FMath::Max(250., FMath::Max(Box.GetSize().X, Box.GetSize().Y) / 384.);
		const int32 Wide = FMath::CeilToInt32(Box.GetSize().X / Step) + 1, Deep = FMath::CeilToInt32(Box.GetSize().Y / Step) + 1;
		constexpr float None = UE_BIG_NUMBER;
		TArray<float> High, Low;
		High.Init(None, Wide * Deep); Low.Init(None, Wide * Deep);
		ParallelFor(Deep, [&](int32 Y)
		{
			FCollisionQueryParams Query(SCENE_QUERY_STAT(SceneryCasters), true);
			for (int32 X = 0; X < Wide; ++X)
			{
				const FVector P(Box.Min.X + X * Step, Box.Min.Y + Y * Step, Box.Max.Z + 100.);
				float& Top = High[Y * Wide + X];
				for (UStaticMeshComponent* Piece : Pieces)
				{
					FHitResult Hit;
					if (!Piece->Bounds.GetBox().IsInsideOrOnXY(P) || !Piece->LineTraceComponent(Hit, P, FVector(P.X, P.Y, Box.Min.Z - 100.), Query)) continue;
					Top = Top == None ? float(Hit.ImpactPoint.Z) : FMath::Max(Top, float(Hit.ImpactPoint.Z));
				}
			}
		});
		FMeshDescription Mesh;
		FStaticMeshAttributes Looks(Mesh);
		Looks.Register();
		const FPolygonGroupID Slot = Mesh.CreatePolygonGroup();
		Looks.GetPolygonGroupMaterialSlotNames()[Slot] = "Ground";
		TArray<FVertexInstanceID> Corners;
		Corners.Init(INDEX_NONE, Wide * Deep);
		for (int32 Y = 0; Y < Deep; ++Y) for (int32 X = 0; X < Wide; ++X)
		{
			const int32 i = Y * Wide + X;
			if (High[i] == None) continue;
			for (int32 V = FMath::Max(Y - 1, 0); V <= FMath::Min(Y + 1, Deep - 1); ++V)
				for (int32 U = FMath::Max(X - 1, 0); U <= FMath::Min(X + 1, Wide - 1); ++U) Low[i] = FMath::Min(Low[i], High[V * Wide + U]);
			const FVertexID Vertex = Mesh.CreateVertex();
			Looks.GetVertexPositions()[Vertex] = FVector3f(float(Box.Min.X + X * Step), float(Box.Min.Y + Y * Step), Low[i] - 15.f);
			Corners[i] = Mesh.CreateVertexInstance(Vertex);
			Looks.GetVertexInstanceNormals()[Corners[i]] = FVector3f(0, 0, 1);
			Looks.GetVertexInstanceTangents()[Corners[i]] = FVector3f(1, 0, 0);
			Looks.GetVertexInstanceBinormalSigns()[Corners[i]] = 1.f;
		}
		int32 Faces = 0;
		const auto Face = [&](int32 A, int32 B, int32 C)
		{
			if (Corners[A] == INDEX_NONE || Corners[B] == INDEX_NONE || Corners[C] == INDEX_NONE) return;
			Mesh.CreateTriangle(Slot, { Corners[A], Corners[B], Corners[C] });
			++Faces;
		};
		for (int32 Y = 0; Y + 1 < Deep; ++Y) for (int32 X = 0; X + 1 < Wide; ++X)
		{
			const int32 i = Y * Wide + X;
			Face(i, i + Wide, i + 1); Face(i + 1, i + Wide, i + Wide + 1);
		}
		if (!Faces) return nullptr; // nothing to stand on here, so its own model has to do
		UStaticMesh* Out = NewObject<UStaticMesh>(GetTransientPackage(), NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
		Out->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground", "Ground"));
#else
		Out->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground"));
#endif
		UStaticMesh::FBuildMeshDescriptionsParams How;
		How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false;
		if (!Out->BuildFromMeshDescriptions({ &Mesh }, How) || !Out->GetRenderData()) return nullptr;
		// A finished game doesn't measure a mesh that is made while playing, and the engine complains about that in the first picture (UVChannelData.bInitialized, an ensure with a crash report).
		// These shapes wear no pictures, so there is nothing to measure: say so.
		for (FStaticMaterial& Worn : Out->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
		UE_LOG(LogTemp, Display, TEXT("SceneryCasters: %s, %d pieces, casts through a grid of %d triangles instead of %d, one corner every %.1f m"), *Name.ToString(), Pieces.Num(), Faces, Before, Step / 100.);
		return Out;
	}

	static bool IsShown(const UStaticMeshComponent& Part) { return Part.IsRegistered() && Part.IsVisible() && Part.GetOwner() && !Part.GetOwner()->IsHidden(); }
}

bool USceneryCasters::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && World->IsGameWorld() && Super::ShouldCreateSubsystem(Outer);
}

bool USceneryCasters::Replaces(const UStaticMeshComponent& Part) const { return Replaced.Contains(&Part); }

void USceneryCasters::Clear()
{
	for (const FGroup& Group : Groups)
		for (const TWeakObjectPtr<UStaticMeshComponent>& Part : Group.Parts) if (Part.IsValid() && !Group.bOwn) Part->SetCastShadow(true);
	Groups.Reset(); Replaced.Reset();
	if (Holder) Holder->Destroy();
	Holder = nullptr;
	NextLook = 0.f;
}

void USceneryCasters::Drop(bool bOwnOnes)
{
	for (int32 i = Groups.Num() - 1; i >= 0; --i)
	{
		const FGroup& Group = Groups[i];
		if (Group.bOwn != bOwnOnes) continue;
		for (const TWeakObjectPtr<UStaticMeshComponent>& Part : Group.Parts)
		{
			if (!Part.IsValid()) continue;
			if (!Group.bOwn) Part->SetCastShadow(true);
			Replaced.Remove(Part.Get());
		}
		if (Group.Caster) Group.Caster->DestroyComponent();
		Groups.RemoveAt(i);
	}
	NextLook = 0.f;
}

bool USceneryCasters::StillFits(const FGroup& Group)
{
	for (const TWeakObjectPtr<UStaticMeshComponent>& Kept : Group.Parts)
	{
		const UStaticMeshComponent* Part = Kept.Get();
		if (Part && (Part->GetStaticMesh() != Group.Of || (Part->Mobility == EComponentMobility::Movable) != Group.bMoves || !Part->CastShadow)) return false;
	}
	return true;
}

void USceneryCasters::Deinitialize()
{
	Groups.Reset(); Replaced.Reset(); Grounds.Reset();
	Holder = nullptr;
	Super::Deinitialize();
}

UInstancedStaticMeshComponent* USceneryCasters::MakeCaster(const UStaticMeshComponent& Like, UStaticMesh* Mesh, bool bMoves)
{
	if (!Holder)
	{
		FActorSpawnParameters How;
		How.ObjectFlags |= RF_Transient;
		Holder = GetWorld()->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, How);
		if (!Holder) return nullptr;
		USceneComponent* Root = NewObject<USceneComponent>(Holder);
		Root->SetMobility(EComponentMobility::Static);
		Holder->SetRootComponent(Root);
		Root->RegisterComponent();
	}
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(Holder);
	C->SetMobility(bMoves ? EComponentMobility::Movable : EComponentMobility::Static);
	C->bDisallowNanite = true;
	C->SetStaticMesh(Mesh);
	// In one plain paint, all parts of a model are one order. Only paint with holes in it has to stay.
	bool bHoles = false, bBothSides = false;
	if (Mesh == Like.GetStaticMesh())
		for (int32 i = 0; i < Like.GetNumMaterials(); ++i)
			if (const UMaterialInterface* Paint = Like.GetMaterial(i)) { bHoles |= Paint->GetBlendMode() != BLEND_Opaque; bBothSides |= Paint->IsTwoSided(); }
	for (int32 i = 0; i < Mesh->GetStaticMaterials().Num(); ++i) C->SetMaterial(i, bHoles ? Like.GetMaterial(i) : UMaterial::GetDefaultMaterial(MD_Surface));
	C->bCastShadowAsTwoSided = bBothSides || Like.bCastShadowAsTwoSided;
	C->bDisableCollision = true;
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetEvaluateWorldPositionOffset(false);
	C->bReceivesDecals = false;
	C->bAffectDynamicIndirectLighting = false;
	C->bAffectDistanceFieldLighting = false;
	C->bCastContactShadow = false;
	C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid;
	C->SetHiddenInGame(true);
	C->SetCastHiddenShadow(true);
	if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(&Like)) C->SetCullDistances(Many->InstanceStartCullDistance, Many->InstanceEndCullDistance);
	C->SetupAttachment(Holder->GetRootComponent());
	C->RegisterComponent();
	return C;
}

bool USceneryCasters::Wants(const UStaticMeshComponent& Part) const
{
	const UStaticMesh* Mesh = Part.GetStaticMesh();
	if (!Mesh || !Part.IsRegistered() || !Part.CastShadow || !Part.bCastDynamicShadow || Part.bDisallowNanite || !Mesh->HasValidNaniteData() || Replaced.Contains(&Part)) return false;
	double Biggest = Part.GetComponentScale().GetAbsMax();
	if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(&Part))
	{
		Biggest = 0.;
		FTransform At;
		for (int32 i = 0; i < Many->GetInstanceCount(); ++i) if (Many->GetInstanceTransform(i, At, true)) Biggest = FMath::Max(Biggest, At.GetScale3D().GetAbsMax());
	}
	return Mesh->GetBounds().SphereRadius * Biggest >= SceneryCastersLocal::Smallest;
}

void USceneryCasters::Add(UStaticMeshComponent& Part, UStaticMesh* Grid, bool bOwnThing)
{
	FGroup* Group = nullptr;
	UStaticMesh* Mesh = Part.GetStaticMesh();
	const bool bMoves = Part.Mobility == EComponentMobility::Movable, bMany = Part.IsA<UInstancedStaticMeshComponent>();
	if (Grid) Group = Groups.FindByPredicate([Grid](const FGroup& G) { return G.Caster->GetStaticMesh() == Grid; });
	else if (!bMany) Group = Groups.FindByPredicate([&](const FGroup& G) { return G.Of == Mesh && G.bMoves == bMoves && G.bOwn == bOwnThing && !G.bGround && !G.bMany; });
	if (!Group)
	{
		UInstancedStaticMeshComponent* Caster = MakeCaster(Part, Grid ? Grid : Mesh, bMoves);
		if (!Caster) return;
		Group = &Groups.AddDefaulted_GetRef();
		Group->Of = Mesh; Group->Caster = Caster; Group->bMoves = bMoves; Group->bGround = Grid != nullptr; Group->bMany = bMany; Group->bOwn = bOwnThing;
	}
	Group->Parts.Add(&Part);
	Group->Shown.Add(false);
	Group->bNew = true;
	Replaced.Add(&Part);
}

void USceneryCasters::Look()
{
	const int32 Before = Replaced.Num();
	TMap<FName, TArray<UStaticMeshComponent*>> Land;
	const auto See = [&](UStaticMeshComponent* Part)
	{
		if (!Part || !Wants(*Part)) return;
		const FName Ground = SceneryCastersLocal::GroundOf(*Part);
		if (Ground.IsNone()) Add(*Part, nullptr);
		else Land.FindOrAdd(Ground).Add(Part);
	};
	if (bScenery)
	{
		for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It) It->ForEachComponent<UStaticMeshComponent>(false, See);
		for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) See(It->GetStaticMeshComponent());
	}
	// The water tank is Nanite since its lighter paint (OneTank). The cars' lighter versions are ordinary models, so they aren't looked at here.
	int32 Own = 0;
	if (bOwn)
		for (TActorIterator<ATankActor> It(GetWorld()); It; ++It)
			It->ForEachComponent<UStaticMeshComponent>(false, [&](UStaticMeshComponent* Part) { if (Part && Wants(*Part)) { Add(*Part, nullptr, true); ++Own; } });
	if (Own) UE_LOG(LogTemp, Display, TEXT("SceneryCasters: %d Nanite pieces of the water tank cast through hidden copies while shadows are kept"), Own);
	for (const TPair<FName, TArray<UStaticMeshComponent*>>& One : Land)
	{
		const FName Key(*FString::Printf(TEXT("%s %s %d"), *One.Key.ToString(), *One.Value[0]->GetPathName(), One.Value.Num()));
		TObjectPtr<UStaticMesh>* Known = Grounds.Find(Key);
		if (!Known) Known = &Grounds.Add(Key, SceneryCastersLocal::MakeGrid(One.Key, One.Value));
		for (UStaticMeshComponent* Piece : One.Value) Add(*Piece, *Known);
	}
	if (Replaced.Num() == Before) return;
	int32 Orders = 0;
	int64 Triangles = 0;
	for (FGroup& Group : Groups)
	{
		Follow(Group);
		const UStaticMesh* Mesh = Group.Caster->GetStaticMesh();
		++Orders;
		Triangles += int64(Mesh->GetNumTriangles(0)) * Group.At.Num();
		UE_LOG(LogTemp, Verbose, TEXT("SceneryCasters: %s, %d triangles, %d times%s"), *Group.Of->GetName(), Mesh->GetNumTriangles(0), Group.At.Num(), Group.bMoves ? TEXT(", moves") : TEXT(""));
	}
	UE_LOG(LogTemp, Display, TEXT("SceneryCasters: %d pieces cast through %d groups with %lld triangles"), Replaced.Num(), Orders, Triangles);
}

void USceneryCasters::Follow(FGroup& Group)
{
	bool bChanged = Group.bNew;
	for (int32 i = 0; i < Group.Parts.Num(); ++i)
	{
		UStaticMeshComponent* Part = Group.Parts[i].Get();
		// Somebody may have turned its own shadow on again. The game's own things keep theirs: kept shadows don't draw it, and the sun shadows'
		// big stand-ins remember what a thing cast before they came, so a shadow taken away here would stay away after them.
		if (Part && Part->CastShadow && !Group.bOwn) Part->SetCastShadow(false);
		const bool bShown = Part && SceneryCastersLocal::IsShown(*Part);
		bChanged |= Group.Shown[i] != bShown;
		Group.Shown[i] = bShown;
	}
	if (!bChanged && !Group.bMoves) return;
	if (!bChanged && Group.bMoves && FPhoneCpu::Physics())
	{
		// On phones the shadow cascade only covers a small ring near the camera (~25-40 m), so skip updating distant moving casters.
		const FViewCull& View = FViewCull::Current(GetWorld());
		if (View.bHasCamera)
		{
			bool bNearShadow = false;
			for (int32 i = 0; i < Group.Parts.Num(); ++i)
			{
				if (!Group.Shown[i]) continue;
				if (const UStaticMeshComponent* Part = Group.Parts[i].Get())
				{
					const double Reach = Part->Bounds.SphereRadius + 6000.0;
					if (FVector::DistSquared(View.Eye, Part->Bounds.Origin) <= Reach * Reach) { bNearShadow = true; break; }
				}
			}
			if (!bNearShadow) return;
		}
	}
	NowScratch.Reset();
	TArray<FTransform>& Now = NowScratch;
	Now.Reserve(Group.At.Num());
	for (int32 i = 0; i < Group.Parts.Num(); ++i)
	{
		if (!Group.Shown[i]) continue;
		const UStaticMeshComponent* Part = Group.Parts[i].Get();
		if (Group.bGround) { Now.Add(FTransform::Identity); break; } // one grid for all pieces, already where it belongs
		if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(Part))
		{
			for (int32 k = 0; k < Many->GetInstanceCount(); ++k) if (FTransform At; Many->GetInstanceTransform(k, At, true)) Now.Add(At);
		}
		else Now.Add(Part->GetComponentTransform());
	}
	Group.bNew = false;
	if (Now.Num() != Group.At.Num())
	{
		Group.Caster->ClearInstances();
		if (Now.Num()) Group.Caster->AddInstances(Now, false, true);
	}
	else
	{
		bool bMoved = false;
		for (int32 i = 0; i < Now.Num() && !bMoved; ++i) bMoved = !Now[i].Equals(Group.At[i], 0.01);
		if (!bMoved) return;
		Group.Caster->BatchUpdateInstancesTransforms(0, Now, true, FInstancePool::bRebuild, true);
	}
	Group.At = Now;
}

void USceneryCasters::Tick(float Dt)
{
	// With the big stand-ins the tank casts through a cylinder already.
	const bool bWantOwn = bOwnThings && FSunShadows::Keeps() && !FSunShadows::bBigProxies;
	const bool bWantScenery = bOn || FSunShadows::bLookOne;
	if (!bWantScenery && !bWantOwn) { bScenery = bOwn = false; if (Holder) Clear(); return; }
	if (!GetWorld()->HasBegunPlay()) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	TRACE_CPUPROFILER_EVENT_SCOPE(SceneryCasters);
	if (bScenery != bWantScenery) { if (bScenery) Drop(false); bScenery = bWantScenery; NextLook = 0.f; }
	if (bOwn != bWantOwn) { if (bOwn) Drop(true); bOwn = bWantOwn; NextLook = 0.f; }
	// Its lighter paint going on or off gives the tank other models, and its pieces can start to move.
	if (bOwn && Groups.ContainsByPredicate([](const FGroup& G) { return G.bOwn && !StillFits(G); })) Drop(true);
	// Maps finish loading after they begin
	NextLook -= Dt;
	if (NextLook <= 0.f) { NextLook = 2.f; Look(); }
	for (FGroup& Group : Groups) Follow(Group);
}
