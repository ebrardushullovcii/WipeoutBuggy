#include "MapActors.h"
#include "BuggyPawn.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PhysicsEngine/BodySetup.h"
#include "Sea.h"

ADriveMap::ADriveMap()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

AGeyser::AGeyser()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void AGeyser::Tick(float Dt)
{
	Super::Tick(Dt);
	Cooldown -= Dt;
	Burst = FMath::Max(Burst - Dt * 0.9f, 0.f);
	// Bubbles and small jets show where it is, then it lets go.
	if (!Sea) Sea = ASea::Get(GetWorld());
	const float Time = GetWorld()->GetTimeSeconds();
	// A restless jet about as tall as the car, with a big heave every few seconds.
	const float Heave = FMath::Pow(FMath::Max(FMath::Sin(Time * 1.7f), 0.f), 6.f);
	Debt += Dt * (16.f + 14.f * Heave + 26.f * Burst);
	for (; Sea && Debt >= 1.f; Debt -= 1.f)
	{
		const FVector At = GetActorLocation() + FMath::VRand().GetSafeNormal2D() * FMath::FRandRange(0.f, 55.f);
		Sea->Splash(FVector(At.X, At.Y, Sea->GetActorLocation().Z), Launch * (0.45f + 0.30f * Heave + 0.6f * Burst), 0.75f + 0.25f * Heave + 0.5f * Burst, 7 + (int32)(6 * (Heave + Burst)));
	}
	ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car || Cooldown > 0.f) return;
	const FVector To = Car->GetActorLocation() - GetActorLocation();
	if (To.Size2D() < Radius && To.Z > -100.f && To.Z < 260.f)
	{
		Cooldown = 1.5f;
		Burst = 1.f;
		Car->LaunchFrom(Launch, GetActorLocation());
	}
}

AArtInstances::AArtInstances()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Static);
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
