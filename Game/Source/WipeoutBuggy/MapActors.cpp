#include "MapActors.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "TowerSquares.h"
#include "OnePaint.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "PhysicsEngine/BodySetup.h"
#include "PlantDraw.h"
#include "PuffField.h"
#include "Sea.h"
#include "RoundController.h"
#include "Surprises.h"
#include "UObject/Package.h"
#include "ViewCull.h"

namespace DriveMapLookup
{
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<const ADriveMap> CachedActor;
	static bool bHasCached = false;
}

ADriveMap::ADriveMap()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	DriveMapLookup::bHasCached = false;
}

static const ADriveMap* MapOf(const UWorld* World)
{
	if (!World) return nullptr;
	if (FViewCull::bWorldFast && DriveMapLookup::bHasCached && DriveMapLookup::CachedWorld.Get() == World)
	{
		return DriveMapLookup::CachedActor.Get();
	}
	const ADriveMap* Found = nullptr;
	if (TActorIterator<ADriveMap> It(World); It) Found = *It;
	DriveMapLookup::CachedWorld = World;
	DriveMapLookup::CachedActor = Found;
	DriveMapLookup::bHasCached = true;
	return Found;
}

FName ADriveMap::NameOf(const UWorld* World) { const ADriveMap* M = MapOf(World); return M ? M->MapName : FName("Coast"); }
double ADriveMap::WaterAt(const UWorld* World) { const ADriveMap* M = MapOf(World); return M ? M->WaterLevel : 0.; }
bool ADriveMap::IsDesert(const UWorld* World) { const ADriveMap* M = MapOf(World); return M && M->bDesert; }

static FString LevelOf(FName Map) { return TEXT("/Game/Maps/") + Map.ToString(); }
bool ADriveMap::Exists(FName Map)
{
	// Menus ask this every frame, and levels don't come and go while the game runs.
	static TMap<FName, bool> Known;
	const bool* Had = Known.Find(Map);
	return Had ? *Had : Known.Add(Map, !Map.IsNone() && FPackageName::DoesPackageExist(LevelOf(Map)));
}

bool ADriveMap::Travel(const UWorld* World, FName Map, bool bPlay)
{
	// By the level itself, because a race level isn't any of the maps.
	if (!World || !Exists(Map) || UWorld::RemovePIEPrefix(World->GetOutermost()->GetName()) == LevelOf(Map)) return false;
	bComeToPlay = bPlay;
	UGameplayStatics::SetGamePaused(World, false);
	UGameplayStatics::OpenLevel(World, FName(*LevelOf(Map)));
	return true;
}

AGeyser::AGeyser()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void AGeyser::BeginPlay()
{
	Super::BeginPlay();
	if (Seconds > 0.f && !Smoke)
	{
		Smoke = NewObject<UPuffField>(this);
		Smoke->SetupAttachment(RootComponent);
		Smoke->RegisterComponent();
		Smoke->Prewarm();
	}
}

FVector AGeyser::LaunchFor(const ABuggyPawn* Car) const
{
	if (Seconds <= 0.f || !Car) return Launch;
	// The F1 menu and the jump upgrade change how fast a car falls, so this is worked out for every shot.
	FVector Way = Target - Car->GetActorLocation();
	Way.Z += 80.;
	Way /= Seconds;
	Way.Z += 0.5 * Car->Tuning().Gravity * Car->MapGravity() * 100. * Seconds;
	return Way;
}

void AGeyser::Puff(int32 Count, float Power)
{
	if (!Smoke) return;
	const FVector Out = Launch.GetSafeNormal();
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		P.Pos = Muzzle + FMath::VRand() * 130.f * Power;
		P.Vel = Out * FMath::FRandRange(150.f, 1500.f) * Power + FMath::VRand() * 420.f * Power + FVector(0, 0, 90);
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		P.Color = FMath::Lerp(FLinearColor(.80f, .66f, .52f), FLinearColor(.95f, .90f, .82f), FMath::FRand());
		P.Size = FMath::FRandRange(70.f, 190.f) * Power; P.Grow = 2.4f; P.Life = FMath::FRandRange(0.7f, 2.2f) * FMath::Sqrt(Power);
		P.Gravity = -70.f; P.Drag = 1.9f; P.Solid = 0.8f;
		Smoke->Add(P);
	}
}

void AGeyser::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AGeyser_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Nature);
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f); // as far as the cars came, and no burst of splashes after a long picture
	if (FSpeedLab::bNoAnimals) return;
	if (FPhoneSleep::IsWorldQuiet(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FMath::Min(FPhonePace::StepDt(), 0.05f);
	if (FPhoneSleep::SleepIdle() && Cooldown <= 0.f && Burst <= 0.f)
	{
		if (SleepAccum > 0.f)
		{
			SleepAccum -= Dt;
			if (SleepAccum > 0.f) return;
		}
		const FViewCull& FastCull = FViewCull::Current(GetWorld());
		const bool bVisibleGeyser = FastCull.CanSpawnFx(GetActorLocation(), 700.f);
		const APawn* FastCar = UGameplayStatics::GetPlayerPawn(this, 0);
		const bool bNearCar = FastCar && FVector::DistSquared2D(FastCar->GetActorLocation(), GetActorLocation()) < 4000.0 * 4000.0;
		if (!bVisibleGeyser && !bNearCar)
		{
			Debt = 0.f;
			if (Smoke) Smoke->Advance(Dt);
			SleepAccum = 0.2f; // 5 Hz check while off-screen and car > 40 m away
			return;
		}
		SleepAccum = 0.f;
	}
	Cooldown -= Dt;
	Burst = FMath::Max(Burst - Dt * 0.9f, 0.f);
	const FViewCull& GeyserCull = FViewCull::Current(GetWorld());
	const bool bShowGeyserFx = GeyserCull.CanSpawnFx(GetActorLocation(), 700.f);
	if (Seconds > 0.f)
	{
		if (!Smoke && bShowGeyserFx) { Smoke = NewObject<UPuffField>(this); Smoke->SetupAttachment(RootComponent); Smoke->RegisterComponent(); }
		if (Smoke) Smoke->Advance(Dt);
		// It smokes a little while it waits for the next passenger.
		if (bShowGeyserFx) { for (Debt += Dt * 2.5f; Debt >= 1.f; Debt -= 1.f) Puff(1, 0.45f); }
		else Debt = 0.f;
	}
	// Bubbles and small jets show where it is, then it lets go.
	if (!Sea) Sea = ASea::Get(GetWorld());
	const float Time = GetWorld()->GetTimeSeconds();
	// A restless jet about as tall as the car, with a big heave every few seconds.
	const float Heave = FMath::Pow(FMath::Max(FMath::Sin(Time * 1.7f), 0.f), 6.f);
	if (bShowGeyserFx)
	{
		Debt += Dt * (16.f + 14.f * Heave + 26.f * Burst);
		for (; Sea && Debt >= 1.f; Debt -= 1.f)
		{
			const FVector At = GetActorLocation() + FMath::VRand().GetSafeNormal2D() * FMath::FRandRange(0.f, 55.f);
			Sea->Splash(FVector(At.X, At.Y, Sea->GetActorLocation().Z), Launch * (0.45f + 0.30f * Heave + 0.6f * Burst), 0.75f + 0.25f * Heave + 0.5f * Burst, 7 + (int32)(6 * (Heave + Burst)));
		}
	}
	else Debt = 0.f;
	ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car || !Car->IsFree() || Cooldown > 0.f) return;
	const FVector To = Car->GetActorLocation() - GetActorLocation();
	if (To.Size2D() < Radius && To.Z > -100.f && To.Z < 260.f)
	{
		Cooldown = 1.5f;
		Burst = 1.f;
		Car->LaunchFrom(LaunchFor(Car), GetActorLocation());
		if (Seconds > 0.f) Puff(70, 1.6f);
		else if (const ARoundController* PC = Cast<ARoundController>(Car->GetController()))
			if (ASurprises* Odd = ASurprises::Of(PC->GetRound())) Odd->LaunchedCar();
	}
}

AArtInstances::AArtInstances()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Static);
}

void AArtInstances::PostInitializeComponents()
{
	Super::PostInitializeComponents();
	if (!GetWorld() || !GetWorld()->IsGameWorld()) return;
	FPlantDraw::Start(*this);
	TInlineComponentArray<UInstancedStaticMeshComponent*> All(this);
	OrigCulls.Reset();
	for (UInstancedStaticMeshComponent* C : All)
	{
		// Cache_loot, Cache_base, Cache_gold_glints and Salvage_prize. New imports leave them out already, see Tools/export_art.py.
		const FString Name = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
		if (Name.StartsWith(TEXT("Cache_")) || Name.StartsWith(TEXT("Salvage_"))) { C->DestroyComponent(); continue; }
		// The old tower squares' stones. Only the special ones are left, and those are painted, see TowerSquares.h.
		if (TowerSquares::IsStone(Name)) C->SetVisibility(false);
		C->bReceivesDecals = false;
		C->bAffectDynamicIndirectLighting = false;
		C->bAffectDistanceFieldLighting = false;
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		if (C->GetCollisionEnabled() == ECollisionEnabled::NoCollision) C->bDisableCollision = true;
		if (C->GetStaticMesh() && C->GetStaticMesh()->GetNumLODs() > 1)
		{
			C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid;
			if (C->WorldPositionOffsetDisableDistance == 0) C->SetWorldPositionOffsetDisableDistance(11000);
		}
		float MaxScale = 1.f;
		const int32 InstCount = C->GetInstanceCount();
		for (int32 InstIdx = 0; InstIdx < InstCount; ++InstIdx)
		{
			FTransform InstTf;
			if (C->GetInstanceTransform(InstIdx, InstTf, false))
				MaxScale = FMath::Max(MaxScale, float(InstTf.GetScale3D().GetAbsMax()));
		}
		OrigCulls.Add({ C, C->InstanceStartCullDistance, C->InstanceEndCullDistance, C->CastShadow != 0, MaxScale });
	}
	ApplyCull();
}

static bool IsSmallGroundCover(const FString& MeshName)
{
	static const TCHAR* Prefixes[] = {
		TEXT("Tuft"), TEXT("Reed"), TEXT("Fern"), TEXT("Moss"),
		TEXT("Goldgrass"), TEXT("Marigold"), TEXT("Dune"), TEXT("Oats"), TEXT("Poppy"),
		TEXT("Lake_weed"), TEXT("Mussel"), TEXT("Shingle")
	};
	for (const TCHAR* Prefix : Prefixes)
		if (MeshName.StartsWith(Prefix)) return true;
	return false;
}

void AArtInstances::ApplyCull()
{
	for (const FOrigCull& Entry : OrigCulls)
	{
		UInstancedStaticMeshComponent* C = Entry.Comp.Get();
		if (!C || !C->GetStaticMesh()) continue;
		if (!FViewCull::bSceneryCull)
		{
			if (C->InstanceStartCullDistance != Entry.Start || C->InstanceEndCullDistance != Entry.End)
				C->SetCullDistances(Entry.Start, Entry.End);
			if ((C->CastShadow != 0) != Entry.bCastShadow)
				C->SetCastShadow(Entry.bCastShadow);
			continue;
		}
		const FString MeshName = C->GetStaticMesh()->GetName();
		const bool bGroundCover = IsSmallGroundCover(MeshName);
		if (bGroundCover && C->CastShadow) C->SetCastShadow(false);
		const float Reach = bGroundCover || FPlantDraw::IsPlant(C) ? FPlantDraw::Reach : 1.f;
		if (Entry.End > 0)
		{
			// the map's own baked cull distance
			const int32 Start = FMath::RoundToInt(Entry.Start * Reach), End = FMath::RoundToInt(Entry.End * Reach);
			if (C->InstanceStartCullDistance != Start || C->InstanceEndCullDistance != End) C->SetCullDistances(Start, End);
			continue;
		}
		if (MeshName == TEXT("Chair_float")) continue; // moving ski lift chairs
		int32 NewStart = 0, NewEnd = 0;
		if (bGroundCover) { NewStart = 9500; NewEnd = 12500; }
		else
		{
			const float Rad = float(C->GetStaticMesh()->GetBounds().SphereRadius) * Entry.MaxScale;
			if (Rad < 90.f) { NewStart = 12000; NewEnd = 15000; }
			else if (Rad < 180.f) { NewStart = 18000; NewEnd = 23000; }
			else if (Rad < 350.f) { NewStart = 28000; NewEnd = 35000; }
		}
		NewStart = FMath::RoundToInt(NewStart * Reach); NewEnd = FMath::RoundToInt(NewEnd * Reach);
		if (NewEnd > 0 && (C->InstanceStartCullDistance != NewStart || C->InstanceEndCullDistance != NewEnd))
			C->SetCullDistances(NewStart, NewEnd);
	}
}

void AArtInstances::Swapped(const UInstancedStaticMeshComponent* Old, UInstancedStaticMeshComponent* New)
{
	for (FOrigCull& Entry : OrigCulls) if (Entry.Comp.Get() == Old) Entry.Comp = New;
}

void AArtInstances::ApplySceneryCull(UWorld* World)
{
	if (!World) return;
	for (TActorIterator<AArtInstances> It(World); It; ++It) It->ApplyCull();
	FOnePaint::Refresh(World); // the Nanite plants see farther
}

void AArtInstances::AddBatch(UStaticMesh* Mesh, const TArray<FTransform>& Where, FName Collision, float CullDistance, bool bShadow)
{
	if (!Mesh || Where.IsEmpty()) return;
	Modify();
	// Meshes with lighter versions for the distance need the kind that picks one per clump, not one for the whole island.
	const bool bLevels = Mesh->GetNumLODs() > 1;
	UClass* Kind = bLevels ? UHierarchicalInstancedStaticMeshComponent::StaticClass() : UInstancedStaticMeshComponent::StaticClass();
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this, Kind, MakeUniqueObjectName(this, Kind, Mesh->GetFName()), RF_Transactional);
	if (bLevels)
	{
		// Plants sway. Their shadows stay put and far ones stand still, which saves redrawing them every frame.
		C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid;
		C->SetWorldPositionOffsetDisableDistance(11000);
	}
	C->SetMobility(EComponentMobility::Static);
	C->SetStaticMesh(Mesh);
	C->SetCollisionProfileName(Collision);
	if (Collision == "NoCollision") C->bDisableCollision = true;
	if (bLevels) C->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); // a palm passing by shouldn't yank the view
	C->SetCanEverAffectNavigation(false);
	C->SetGenerateOverlapEvents(false);
	C->SetCastShadow(bShadow);
	if (CullDistance > 0.f) C->SetCullDistances(CullDistance * 0.8f, CullDistance);
	C->SetupAttachment(RootComponent);
	AddInstanceComponent(C);
	C->RegisterComponent();
	C->AddInstances(Where, false, true);
	if (auto* Tree = Cast<UHierarchicalInstancedStaticMeshComponent>(C)) Tree->BuildTreeIfOutdated(false, true);
}

void AArtInstances::SetHulls(UStaticMesh* Mesh, const TArray<FVector>& Points, const TArray<int32>& Counts)
{
#if WITH_EDITOR
	if (!Mesh) return;
	Mesh->Modify();
	Mesh->CreateBodySetup();
	UBodySetup* Body = Mesh->GetBodySetup();
	Body->Modify();
	Body->RemoveSimpleCollision();
	for (int32 i = 0, At = 0; i < Counts.Num(); At += Counts[i++])
	{
		FKConvexElem Piece;
		Piece.VertexData.Append(Points.GetData() + At, Counts[i]);
		Piece.UpdateElemBox();
		Body->AggGeom.ConvexElems.Add(Piece);
	}
	// The wheels trace against exact shapes. For a tree that means these pieces too, not every leaf.
	Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
	Body->InvalidatePhysicsData();
	Body->CreatePhysicsMeshes();
	Mesh->MarkPackageDirty();
#endif
}

void AArtInstances::SetWind(float Strength)
{
	Wind = Strength;
	TInlineComponentArray<UInstancedStaticMeshComponent*> All(this);
	TMap<UMaterialInterface*, UMaterialInstanceDynamic*> Copies; // one copy per material, so everything stays in as few draws as before
	for (UInstancedStaticMeshComponent* C : All)
	{
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			UMaterialInterface* M = C->GetMaterial(i);
			float Usual = 0.f;
			if (!M || !M->GetScalarParameterValue(FHashedMaterialParameterInfo("Strength"), Usual)) continue;
			UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(M);
			if (!D)
			{
				UMaterialInstanceDynamic*& Copy = Copies.FindOrAdd(M);
				if (!Copy) Copy = UMaterialInstanceDynamic::Create(M, this);
				D = Copy;
				C->SetMaterial(i, D);
			}
			else if (D->Parent) D->Parent->GetScalarParameterValue(FHashedMaterialParameterInfo("Strength"), Usual);
			D->SetScalarParameterValue("Strength", Usual * Strength);
		}
	}
}
