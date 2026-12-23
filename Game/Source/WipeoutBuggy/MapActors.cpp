#include "MapActors.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"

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
	const float Time = GetWorld()->GetTimeSeconds();
	if (Spring)
	{
		const float Idle = 0.86f + 0.10f * FMath::Sin(Time * 2.3f) + 0.04f * FMath::Sin(Time * 7.1f);
		Spring->SetActorScale3D(FVector(1.f + Burst * 0.15f, 1.f + Burst * 0.15f, Idle + Burst * 1.7f));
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
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this, MakeUniqueObjectName(this, UInstancedStaticMeshComponent::StaticClass(), Mesh->GetFName()), RF_Transactional);
	C->SetMobility(EComponentMobility::Static);
	C->SetStaticMesh(Mesh);
	C->SetCollisionProfileName(Collision);
	C->SetCanEverAffectNavigation(false);
	C->SetGenerateOverlapEvents(false);
	C->SetCastShadow(bShadow);
	if (CullDistance > 0.f) C->SetCullDistances(CullDistance * 0.8f, CullDistance);
	C->SetupAttachment(RootComponent);
	AddInstanceComponent(C);
	C->RegisterComponent();
	C->AddInstances(Where, false, true);
}
