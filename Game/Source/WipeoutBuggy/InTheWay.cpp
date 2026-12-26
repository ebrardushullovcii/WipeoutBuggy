#include "InTheWay.h"
#include "FrameCost.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "UObject/UObjectIterator.h"

namespace
{
	/** Whether the camera looks at its car through this tower, or sits inside it. From and To: the camera and a point on the way to the car. */
	bool Hides(const ATowerActor& T, const FVector& From, const FVector& To)
	{
		// The tower may be small already. Ask for it at its full size, or it would grow back while the camera is still in there.
		const FVector Foot = T.GetActorLocation();
		const double Full = 1. / FMath::Max(T.ViewSize, 0.1f);
		for (int32 i = 0; i < T.Pieces.Num(); ++i)
		{
			const ATowerActor::FPiece& P = T.Pieces[i];
			if (!P.bSeen || !P.Mesh) continue;
			FTransform At = T.PieceWorldTransform(i);
			At.SetLocation(Foot + (At.GetLocation() - Foot) * Full);
			At.SetScale3D(At.GetScale3D() * Full);
			if (At.GetScale3D().GetAbsMin() < 0.01) continue;
			const FVector A = At.InverseTransformPosition(From), B = At.InverseTransformPosition(To);
			const FBox Box = P.Mesh->GetBoundingBox().ExpandBy(50.);
			if (Box.IsInsideOrOn(A) || FMath::LineBoxIntersection(Box, A, B, B - A)) return true;
		}
		return false;
	}

	/** A big piece of the map that nothing bumps into, with the paint a house has, so it can turn see-through the same way. */
	bool Fits(const UInstancedStaticMeshComponent& C)
	{
		if (C.GetClass() != UInstancedStaticMeshComponent::StaticClass()) return false; // plants have their own kind
		const UStaticMesh* M = C.GetStaticMesh();
		const int32 Count = C.GetInstanceCount();
		// All copies of a piece would turn see-through together, also the ones far away. So only pieces that stand alone.
		if (!M || Count != 1 || C.GetCollisionEnabled() != ECollisionEnabled::NoCollision || C.GetNumOverrideMaterials() > 0) return false;
		// The fence round a whole airfield is one piece too. That one stays as it is.
		const FVector Size = M->GetBoundingBox().GetSize();
		if (Size.GetMax() < 600. || Size.GetMax() > 6000. || Size.Z < 300.) return false;
		for (int32 i = 0; i < C.GetNumMaterials(); ++i)
		{
			UMaterialInterface* Paint = C.GetMaterial(i);
			const UMaterial* Base = Paint ? Paint->GetBaseMaterial() : nullptr;
			if (!Base || Base->GetFName() != "M_Painted") return false;
		}
		return true;
	}
}

void UInTheWay::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	Pieces.Reset();
	FString Names;
	for (TActorIterator<AArtInstances> It(&World); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Pools(*It);
		for (UInstancedStaticMeshComponent* C : Pools)
		{
			if (!Fits(*C)) continue;
			Pieces.Add(C);
			Names += (Names.IsEmpty() ? TEXT("") : TEXT(", ")) + C->GetStaticMesh()->GetName();
		}
	}
	PiecesHere = Pieces.Num();
	if (Pieces.Num()) UE_LOG(LogTemp, Display, TEXT("In the way: the camera can look through %d big pieces of this map that have no wall: %s"), Pieces.Num(), *Names);
	Mark();
}

void UInTheWay::Mark()
{
	for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Held : Pieces)
	{
		UInstancedStaticMeshComponent* C = Held.Get();
		if (!C || C->ComponentHasTag(Light) == bPieces) continue;
		if (bPieces)
		{
			// Only the camera's looks find it. The car, the surfers and every shot pass as before.
			C->ComponentTags.Add(Fades); C->ComponentTags.Add(Light);
			// Whoever looks for the ground asks for everything of the kind WorldStatic, whatever it answers to. So these pieces must not be of that kind.
			C->SetCollisionObjectType(ECC_WorldDynamic);
			C->SetCollisionResponseToAllChannels(ECR_Ignore);
			C->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
			C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		}
		else
		{
			C->ComponentTags.Remove(Fades); C->ComponentTags.Remove(Light);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		}
	}
}

void UInTheWay::Apply()
{
	for (TObjectIterator<UInTheWay> It; It; ++It) if (It->GetWorld() && It->GetWorld()->IsGameWorld()) It->Mark();
}

void UInTheWay::LookPast(const UWorld* World, FCollisionQueryParams& Q)
{
	const UInTheWay* Me = World ? World->GetSubsystem<UInTheWay>() : nullptr;
	if (Me && bPieces) for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Held : Me->Pieces) if (const UInstancedStaticMeshComponent* C = Held.Get()) Q.AddIgnoredComponent(C);
}

void UInTheWay::Tick(float Dt)
{
	const FFrameCost::FScope FrameTimer(FFrameCost::WorldSystems);
	// In every picture only the towers that are small or growing back, and mostly there are none.
	for (int32 i = Small.Num() - 1; i >= 0; --i)
	{
		FSmall& S = Small[i];
		ATowerActor* T = S.Tower.Get();
		if (!T) { Small.RemoveAtSwap(i); continue; }
		S.Hold -= Dt;
		const float To = S.Hold > 0.f && bTowers ? FMath::Clamp(TowerSize, 0.1f, 1.f) : 1.f;
		T->ViewSize = FMath::FInterpTo(T->ViewSize, To, Dt, To < T->ViewSize ? 9.f : 3.5f);
		if (To >= 1.f && T->ViewSize > 0.995f) { T->ViewSize = 1.f; Small.RemoveAtSwap(i); }
	}
	SmallNow = Small.Num();
	if ((Wait -= Dt) > 0.f) return;
	Wait = 0.15f;
	if (!bTowers) return;
	if (!Round.IsValid())
	{
		// Races and the free drive have no towers. Look for a round only now and then.
		if ((Search -= 0.15f) > 0.f) return;
		Search = 2.f;
		if (TActorIterator<ARoundGame> It(GetWorld()); It) Round = *It;
		if (!Round.IsValid()) return;
	}
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	// What's close to the car looks as big as it always did. Only the camera's half of the way counts.
	const FVector Eye = Car->CameraSpot(), To = FMath::Lerp(Eye, Car->GetActorLocation(), 0.5);
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->IsInstanced() || FVector::DistSquared2D(T->GetActorLocation(), Eye) > FMath::Square(4000.) || !Hides(*T, Eye, To)) continue;
		FSmall* S = Small.FindByPredicate([T](const FSmall& X) { return X.Tower == T; });
		if (!S) { S = &Small.AddDefaulted_GetRef(); S->Tower = T; }
		S->Hold = 0.5f; // a tower at the edge of the view shouldn't pump
	}
}
