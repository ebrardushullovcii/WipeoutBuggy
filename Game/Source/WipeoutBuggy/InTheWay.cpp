#include "InTheWay.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Materials/Material.h"
#include "PhysicsEngine/BodySetup.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TreeFade.h"
#include "UObject/UObjectIterator.h"

namespace
{
	/** The ways from the camera that have to be free: to the middle, the sides and the top of the car, and close by all over the picture. */
	struct FWays
	{
		FVector Eye;
		TArray<FVector, TInlineAllocator<12>> To;
		TArray<float, TInlineAllocator<12>> Thick;
	};

	bool Hides(const ATowerActor& T, const FWays& W)
	{
		if (const FTowerAct* Act = T.Character()) for (int32 k = 0; k < W.To.Num(); ++k) if (Act->InWay(W.Eye, W.To[k], W.Thick[k])) return true;
		// The tower may be small already. Ask for it at its full size, or it would grow back while the camera is still in there.
		const FVector Foot = T.GetActorLocation();
		const double Full = 1. / FMath::Max(T.ViewSize, 0.1f);
		for (int32 i = 0; i < T.Pieces.Num(); ++i)
		{
			const ATowerActor::FPiece& P = T.Pieces[i];
			if (!P.bSeen || !P.Mesh || T.IsVisualHidden()) continue;
			FTransform At = T.PieceWorldTransform(i);
			At.SetLocation(Foot + (At.GetLocation() - Foot) * Full);
			At.SetScale3D(At.GetScale3D() * Full);
			if (At.GetScale3D().GetAbsMin() < 0.01) continue;
			// Most parts are nowhere near. That is cheap to see.
			const FBoxSphereBounds& Is = P.Mesh->GetBounds();
			const FVector Middle = At.TransformPosition(Is.Origin);
			const double Size = Is.SphereRadius * At.GetMaximumAxisScale() + 60.;
			bool bFirst = true;
			FVector A;
			for (int32 k = 0; k < W.To.Num(); ++k)
			{
				if (FMath::PointDistToSegmentSquared(Middle, W.Eye, W.To[k]) > FMath::Square(Size)) continue;
				if (bFirst)
				{
					if (FTowerArt::IsNonShadowTowerFx(P.Mesh)) break; // light and marks on the ground hide nothing
					A = At.InverseTransformPosition(W.Eye); bFirst = false;
				}
				const FVector B = At.InverseTransformPosition(W.To[k]);
				const FBox Box = P.Mesh->GetBoundingBox().ExpandBy(W.Thick[k] / At.GetScale3D().GetAbsMin());
				if (Box.IsInsideOrOn(A) || FMath::LineBoxIntersection(Box, A, B, B - A)) return true;
			}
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

void UInTheWay::Signs(const UWorld* World, const FVector& Eye, const FVector& Car, float Side, TSet<UStaticMeshComponent*>& Out)
{
	const UInTheWay* Me = bPieces && World ? World->GetSubsystem<UInTheWay>() : nullptr;
	if (!Me) return;
	const FVector Across = ((Car - Eye).GetSafeNormal2D() ^ FVector::UpVector) * Side;
	for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Held : Me->Pieces)
	{
		UInstancedStaticMeshComponent* C = Held.Get();
		FTransform At;
		if (!C || !C->GetStaticMesh() || FVector::DistSquared(C->Bounds.Origin, Eye) > FMath::Square(C->Bounds.SphereRadius + 2500.) || !C->GetStaticMesh()->GetName().Contains(TEXT("sign")) || !C->GetInstanceTransform(0, At, true)) continue;
		const FBox Box = C->GetStaticMesh()->GetBoundingBox();
		const FVector From = At.InverseTransformPosition(Eye);
		for (const float S : { 0.f, -1.f, 1.f })
		{
			const FVector To = At.InverseTransformPosition(Car + Across * S);
			if (!Box.IsInsideOrOn(From) && !FMath::LineBoxIntersection(Box, From, To, To - From)) continue;
			Out.Add(C);
			break;
		}
	}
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
			// Map pieces without a wall start with this set, and then no look ever finds them, whatever is switched on below.
			C->bDisableCollision = false;
			C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		}
		else
		{
			C->ComponentTags.Remove(Fades); C->ComponentTags.Remove(Light);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->bDisableCollision = true;
		}
	}
}

void UInTheWay::Apply()
{
	for (TObjectIterator<UInTheWay> It; It; ++It) if (It->GetWorld() && It->GetWorld()->IsGameWorld()) It->Mark();
}

bool UInTheWay::CountFindable(const UWorld* World, int32& OutTotal, int32& OutFindable)
{
	OutTotal = OutFindable = 0;
	const UInTheWay* Me = bPieces && World ? World->GetSubsystem<UInTheWay>() : nullptr;
	if (!Me) return false;
	for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Held : Me->Pieces)
	{
		UInstancedStaticMeshComponent* C = Held.Get();
		if (!C || !C->GetStaticMesh()) continue;
		++OutTotal;
		if (C->bDisableCollision || C->GetCollisionEnabled() != ECollisionEnabled::QueryOnly) continue;
#if !defined(WB_HARNESS)
		const UBodySetup* Setup = C->GetBodySetup();
		const FBodyInstance* Body = C->GetBodyInstance(NAME_None, true, 0);
		if (!C->IsPhysicsStateCreated() || !Setup || Setup->bNeverNeedsCookedCollisionData || !Body || !Body->IsValidBodyInstance() || Body->GetResponseToChannel(ECC_Camera) != ECR_Block)
			continue;
#endif
		++OutFindable;
	}
	return true;
}

void UInTheWay::LookPast(const UWorld* World, FCollisionQueryParams& Q)
{
	const UInTheWay* Me = World ? World->GetSubsystem<UInTheWay>() : nullptr;
	if (Me && bPieces) for (const TWeakObjectPtr<UInstancedStaticMeshComponent>& Held : Me->Pieces) if (const UInstancedStaticMeshComponent* C = Held.Get()) Q.AddIgnoredComponent(C);
}

void UInTheWay::Tick(float Dt)
{
	if (FPhoneUnseen::IsWorldCovered(GetWorld()) || FPhoneSleep::IsWorldCovered(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	const double Began = FPlatformTime::Seconds();
	// A pause menu shows the picture as it was. While the player builds, every tower comes back.
	if (GetWorld()->IsPaused() && !(Round.IsValid() && Round->IsBuilding())) return;
	Look(Dt);
	Follow(FMath::Min(Dt, 0.1f));
	Cost = FMath::Lerp(Cost, float((FPlatformTime::Seconds() - Began) * 1.e6), 0.02f);
}

void UInTheWay::Follow(float Dt)
{
	// In every picture only the towers that are in the way or coming back, and mostly there are none.
	SmallNow = FadedNow = 0;
	const ABuggyPawn* Car = Round.IsValid() ? Round->Car() : nullptr;
	const float Least = FMath::Clamp(Car && Car->View.bAiming ? FMath::Max(TowerSeen, SeenAiming) : TowerSeen, 0.05f, 1.f);
	const bool bBuilds = Round.IsValid() && Round->IsBuilding();
	if (bBuilds) FTreeFade::HoldSolid(GetWorld(), Dt);
	for (int32 i = Small.Num() - 1; i >= 0; --i)
	{
		FSmall& S = Small[i];
		ATowerActor* T = S.Tower.Get();
		if (!T) { Small.RemoveAtSwap(i); continue; }
		S.Hold -= Dt;
		const bool bIn = S.Hold > 0.f && !bBuilds, bThin = bFade && T->CanFade();
		const float Size = bIn && bTowers && !bThin ? FMath::Clamp(TowerSize, 0.1f, 1.f) : 1.f, Seen = bIn && bThin ? Least : 1.f;
		T->ViewSize = FMath::FInterpTo(T->ViewSize, Size, Dt, Size < T->ViewSize ? 9.f : 3.5f);
		// Quickly away, softly back.
		S.Seen = FMath::FInterpTo(S.Seen, Seen, Dt, Seen < S.Seen ? 14.f : bBuilds ? 12.f : 4.f);
		if (Size >= 1.f && T->ViewSize > 0.995f) T->ViewSize = 1.f;
		if (Seen >= 1.f && S.Seen > 0.98f) S.Seen = 1.f;
		const bool bAll = T->ShowSeen(S.Seen);
		SmallNow += T->ViewSize < 1.f; FadedNow += S.Seen < 1.f;
		if (!bIn && bAll && T->ViewSize == 1.f && S.Seen == 1.f) Small.RemoveAtSwap(i);
	}
}

void UInTheWay::Look(float Dt)
{
	const float ArrowStep = FPhoneSleep::ArrowStep();
	const bool bCamCut = ArrowStep > 0.f && FViewCull::Current(GetWorld()).bCameraCut;
	if (!bCamCut && (Wait -= Dt) > 0.f) return;
	// Look immediately on camera cut, stay at 20 Hz while anything is already fading or driving fast (> 12 m/s), and drop to 10 Hz when cruising slowly with a clear view.
	const ABuggyPawn* FastCar = Round.IsValid() ? Round->Car() : nullptr;
	const bool bFastDrive = !Small.IsEmpty() || (FastCar && FastCar->GetState().Velocity.SizeSquared2D() > 1200.0 * 1200.0);
	Wait = (ArrowStep > 0.f && !bFastDrive) ? FMath::Max(0.05f, ArrowStep) : 0.05f;
	if (!bTowers && !bFade) return;
	if (!Round.IsValid())
	{
		// Races and the free drive have no towers. Look for a round only now and then.
		if ((Search -= 0.05f) > 0.f) return;
		Search = 2.f;
		if (TActorIterator<ARoundGame> It(GetWorld()); It) Round = *It;
		if (!Round.IsValid()) return;
	}
	const ABuggyPawn* Car = Round->Car();
	if (!Car || Round->IsBuilding()) return;
	FWays W;
	W.Eye = Car->CameraSpot();
	const FVector Middle = Car->GetActorLocation() + FVector(0, 0, 40), Way = Middle - W.Eye;
	const double Far = Way.Size();
	if (Far < 50.) return;
	const FVector Ahead = Way / Far, Right = (FVector::UpVector ^ Ahead).GetSafeNormal(), Up = Ahead ^ Right;
	const auto Add = [&W](const FVector& To, float Thick) { W.To.Add(To); W.Thick.Add(Thick); };
	for (const FVector& P : { Middle, Middle + Right * 130., Middle - Right * 130., Middle + Up * 110. }) Add(W.Eye + (P - W.Eye) * 0.94, 12.f);
	// Whatever stands in the first half of the way fills the picture, even beside the car.
	const double Wide = Far * 0.55;
	for (const FVector2D& P : { FVector2D(.62, 0), FVector2D(-.62, 0), FVector2D(.5, .32), FVector2D(-.5, .32), FVector2D(.5, -.3), FVector2D(-.5, -.3) }) Add(W.Eye + (Ahead + Right * P.X + Up * P.Y) * Wide, 20.f);
	bool bWarmed = false;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->IsInstanced()) continue;
		const double Off = FVector::DistSquared2D(T->GetActorLocation(), W.Eye);
		if (Off > FMath::Square(6000.)) continue;
		if (bFade && !bWarmed && T->CanFade())
		{
			int32& Next = Warm.FindOrAdd(T);
			// Now and then from the start again, because an upgrade brings other parts. What is ready already costs nothing.
			if (Next != INDEX_NONE) { bWarmed = true; if (T->WarmSeen(Next)) Next = INDEX_NONE; }
			else if (T->Tier[0] + T->Tier[1] != T->WarmedAt) { T->WarmedAt = T->Tier[0] + T->Tier[1]; Next = 0; }
		}
		if (Off > FMath::Square(4000.) || !Hides(*T, W)) continue;
		FSmall* S = Small.FindByPredicate([T](const FSmall& X) { return X.Tower == T; });
		if (!S) { S = &Small.AddDefaulted_GetRef(); S->Tower = T; }
		S->Hold = 0.35f; // a tower at the edge of the view shouldn't pump
	}
}
