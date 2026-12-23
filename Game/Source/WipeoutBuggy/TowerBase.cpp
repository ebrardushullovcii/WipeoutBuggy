// What stands under towers on a slope. The models come from art/tower-bases, see docs/tower-bases.md.
#include "TowerBase.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const TCHAR* const Maps[] = { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam") };

	/** None for the plain block, for a map without a base of its own, and as long as the models aren't imported. */
	UStaticMesh* Model(const UWorld* World)
	{
		if (FTowerBase::Shown > (int32)UE_ARRAY_COUNT(Maps)) return nullptr;
		const FString Map = FTowerBase::Shown > 0 ? FString(Maps[FTowerBase::Shown - 1]) : ADriveMap::NameOf(World).ToString();
		return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Art/Towers/Bases/TowerBase_%s.TowerBase_%s"), *Map, *Map), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	/** The front is where the lifebuoy, the gauge and the pipe are. It looks downhill, because that's the side most of which is above the ground. */
	float Downhill(const ATowerActor& Tower, const FTransform& Foot)
	{
		const float Yaw = Foot.Rotator().Yaw;
		const ACrowd* Crowd = Tower.Game() ? Tower.Game()->Crowd() : nullptr;
		if (!Crowd || !Crowd->Grid.IsLoaded()) return Yaw;
		float Best = Yaw, Low = MAX_flt;
		for (int32 i = 0; i < 4; ++i)
		{
			const FVector P = Foot.GetLocation() + FRotator(0, Yaw + 90.f * i, 0).RotateVector(FVector(0, 600, 0)); // the front is +Y
			const FVector2f At(P.X, P.Y);
			if (!Crowd->Grid.IsInside(At)) continue;
			// A few centimetres don't matter. Then it looks the same way as the tower.
			if (const float Z = Crowd->Grid.HeightAt(At); Z < Low - 5.f) { Low = Z; Best = Yaw + 90.f * i; }
		}
		return Best;
	}
}

bool FTowerBase::IsHere(const UWorld* World)
{
	// The F1 menu asks all the time, and looking for something that isn't there takes a while.
	static TWeakObjectPtr<const UWorld> On;
	static bool bIs = false;
	if (On.Get() != World) { On = World; bIs = World && Model(World); }
	return bIs;
}

UStaticMeshComponent* FTowerBase::Make(ATowerActor& Tower, const FTransform& Foot, float Drop)
{
	UStaticMeshComponent* B = NewObject<UStaticMeshComponent>(&Tower);
	const float Deep = FMath::Max(Drop, 0.f) + 40.f;
	FTransform At = Foot;
	if (UStaticMesh* Mesh = Model(Tower.GetWorld()))
	{
		// It goes 6.2 m down, and whatever isn't needed is in the ground. On the steepest slopes the F1 menu allows it gets longer, so it never floats.
		B->SetStaticMesh(Mesh);
		const float Has = -Mesh->GetBoundingBox().Min.Z;
		At = FTransform(FRotator(0, Downhill(Tower, Foot), 0), Foot.GetLocation() + FVector(0, 0, 2.f), FVector(1.f, 1.f, Has > 0.f ? FMath::Max(1.f, Deep / Has) : 1.f));
	}
	else
	{
		B->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad()));
		if (UMaterialInterface* M = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Marine_enamel.MI_Marine_enamel")).TryLoad())) B->SetMaterial(0, M);
		At = FTransform(Foot.GetRotation(), Foot.GetLocation() - FVector(0, 0, Deep * 0.5f - 2.f), FVector(8.3f, 8.3f, Deep / 100.f));
	}
	// Only the car bumps into it, and a preview stops nobody.
	B->SetCollisionEnabled(Tower.Index != INDEX_NONE ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	B->SetCollisionObjectType(ECC_WorldDynamic);
	B->SetCollisionResponseToAllChannels(ECR_Ignore);
	B->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	B->SetMobility(EComponentMobility::Movable);
	// It doesn't squash and stretch with the tower.
	B->SetUsingAbsoluteLocation(true); B->SetUsingAbsoluteRotation(true); B->SetUsingAbsoluteScale(true);
	B->SetupAttachment(Tower.GetRootComponent());
	B->SetWorldTransform(At);
	B->RegisterComponent();
	return B;
}

void FTowerBase::Renew(const ARoundGame& Round)
{
	for (ATowerActor* T : Round.AllTowers()) if (T) T->SetBase();
}
