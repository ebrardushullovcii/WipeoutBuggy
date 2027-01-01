#include "FlyAways.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "TunePanel.h"

namespace FlyAways
{
	constexpr float Square = 800.f, Gravity = 980.f;
	constexpr int32 MostParts = 12;

	UStaticMeshComponent* NewPart(AActor* Holder)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Holder);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		C->SetCastShadow(false); // shadows of moving things cost the most on the graphics card
		C->SetVisibility(false);
		Holder->AddInstanceComponent(C);
		C->RegisterComponent();
		return C;
	}

	void Dress(UStaticMeshComponent& C, UInstancedStaticMeshComponent& As)
	{
		C.SetStaticMesh(As.GetStaticMesh());
		for (int32 i = 0; i < As.GetNumMaterials(); ++i) C.SetMaterial(i, As.GetMaterial(i));
		C.PrecachePSOs();
	}
	FIntPoint Cell(const FVector& P) { return FIntPoint(FMath::FloorToInt32(P.X / Square), FMath::FloorToInt32(P.Y / Square)); }
}

void FFlyAways::Begin(UWorld* InWorld, TConstArrayView<FKind> Kinds)
{
	World = InWorld;
	Things.Reset(); Near.Reset(); Out.Reset();
	for (TActorIterator<AArtInstances> It(InWorld); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
		for (UInstancedStaticMeshComponent* M : All)
		{
			if (!M->GetStaticMesh()) continue;
			const FString Name = M->GetStaticMesh()->GetName();
			const FKind* Kind = Kinds.FindByPredicate([&](const FKind& K) { return Name.StartsWith(K.Name); });
			if (!Kind) continue;
			for (int32 i = 0; i < M->GetInstanceCount(); ++i)
			{
				FThing& T = Things.AddDefaulted_GetRef();
				T.Batch = M; T.Index = i; T.Box = M->GetStaticMesh()->GetBoundingBox(); T.bPost = Kind->bPost;
				M->GetInstanceTransform(i, T.Home, true);
				Near.Add(FlyAways::Cell(T.Home.GetLocation()), Things.Num() - 1);
			}
		}
	}
	// The parts that fly are made now and wear every kind once, hidden. So the first fence that flies makes nothing new and has its shaders ready.
	for (const TWeakObjectPtr<UStaticMeshComponent>& Old : Parts) if (Old.IsValid()) Old->DestroyComponent();
	Parts.Reset();
	TArray<UInstancedStaticMeshComponent*> Seen;
	for (const FThing& T : Things) if (UInstancedStaticMeshComponent* M = T.Batch.Get()) Seen.AddUnique(M);
	for (int32 i = 0; i < Seen.Num(); ++i)
	{
		if (Parts.Num() < FlyAways::MostParts) Parts.Emplace(FlyAways::NewPart(Seen[i]->GetOwner()));
		if (UStaticMeshComponent* C = Parts[i % Parts.Num()].Get()) FlyAways::Dress(*C, *Seen[i]);
	}
	for (const TWeakObjectPtr<UStaticMeshComponent>& P : Parts) if (P.IsValid()) P->SetStaticMesh(nullptr);
}

void FFlyAways::Show(int32 Thing, bool bThere)
{
	const FThing& T = Things[Thing];
	UInstancedStaticMeshComponent* M = T.Batch.Get();
	if (!M || T.Index >= M->GetInstanceCount()) return;
	FTransform At = T.Home;
	if (!bThere) At.SetScale3D(FVector(.001));
	M->UpdateInstanceTransform(T.Index, At, true, true, true);
}

void FFlyAways::PutAway(FFlight& F)
{
	if (Parts.IsValidIndex(F.Part) && Parts[F.Part].IsValid()) { Parts[F.Part]->SetVisibility(false); Parts[F.Part]->SetStaticMesh(nullptr); }
	F.Part = INDEX_NONE;
}

void FFlyAways::Reset()
{
	for (FFlight& F : Out) { PutAway(F); Show(F.Thing, true); }
	Out.Reset();
}

void FFlyAways::Throw(int32 Thing, const FVector& From, const FVector& Fast)
{
	const FThing& T = Things[Thing];
	UInstancedStaticMeshComponent* M = T.Batch.Get();
	UWorld* W = World.Get();
	if (!M || !W) return;
	// A part that's free, a new one, or the one that has been out for longest.
	int32 Part = INDEX_NONE;
	for (int32 i = 0; i < Parts.Num() && Part == INDEX_NONE; ++i) if (Parts[i].IsValid() && !Out.ContainsByPredicate([i](const FFlight& F) { return F.Part == i; })) Part = i;
	if (Part == INDEX_NONE && Parts.Num() < FlyAways::MostParts) Part = Parts.Emplace(FlyAways::NewPart(M->GetOwner()));
	if (Part == INDEX_NONE)
	{
		FFlight* Oldest = nullptr;
		for (FFlight& F : Out) if (F.Part != INDEX_NONE && (!Oldest || F.Age > Oldest->Age)) Oldest = &F;
		if (!Oldest) return;
		Part = Oldest->Part; Oldest->Part = INDEX_NONE;
	}

	Show(Thing, false);
	FFlight& F = Out.AddDefaulted_GetRef();
	F.Thing = Thing; F.Part = Part;
	F.Turn = T.Home.GetRotation();
	F.At = T.Home.TransformPosition(T.Box.GetCenter());
	const float Speed = Fast.Size(), Much = float(Far) / 100.f;
	const FVector Ahead = Fast.GetSafeNormal2D(), Side(-Ahead.Y, Ahead.X, 0);
	// Away from the car's middle, so what it clips flies off to that side.
	const float Aside = FMath::Clamp(float((F.At - From) | Side) / 150.f, -1.f, 1.f) + Dice.FRandRange(-.25f, .25f);
	F.Vel = Ahead * Speed * Dice.FRandRange(.75f, 1.05f) * Much + Side * Aside * Speed * .35f * Much + FVector(0, 0, (320.f + Speed * Dice.FRandRange(.16f, .3f)) * FMath::Sqrt(Much));
	// The car hits it low down, so its top tips back towards the car.
	F.Spin = -FVector::CrossProduct(FVector::UpVector, Ahead) * Dice.FRandRange(3.f, 7.f) + FVector(Dice.FRandRange(-1.5f, 1.5f), Dice.FRandRange(-1.5f, 1.5f), Dice.FRandRange(-3.f, 3.f));
	UStaticMeshComponent* C = Parts[Part].Get();
	FlyAways::Dress(*C, *M);
	C->SetVisibility(true);
}

void FFlyAways::Fly(FFlight& F, float Dt)
{
	const FThing& T = Things[F.Thing];
	UWorld* W = World.Get();
	const FVector Half = T.Box.GetExtent() * T.Home.GetScale3D();
	if (F.Lies <= 0.f)
	{
		F.Vel.Z -= FlyAways::Gravity * Dt;
		F.At += F.Vel * Dt;
		if (const float Angle = F.Spin.Size() * Dt; Angle > KINDA_SMALL_NUMBER) F.Turn = FQuat(F.Spin.GetSafeNormal(), Angle) * F.Turn;
		F.Turn.Normalize();
		FHitResult Hit;
		const bool bGround = W->LineTraceSingleByObjectType(Hit, F.At + FVector(0, 0, 600), F.At - FVector(0, 0, 3000), FCollisionObjectQueryParams(ECC_WorldStatic));
		const FVector Up = bGround ? Hit.ImpactNormal : FVector::UpVector;
		const float Reach = FMath::Abs(F.Turn.GetAxisX() | Up) * Half.X + FMath::Abs(F.Turn.GetAxisY() | Up) * Half.Y + FMath::Abs(F.Turn.GetAxisZ() | Up) * Half.Z;
		const float Gap = bGround ? float((F.At - Hit.ImpactPoint) | Up) - Reach : 1.f;
		if (Gap < 0.f)
		{
			F.At -= Up * Gap;
			if (const float In = F.Vel | Up; In < 0.f) F.Vel = (F.Vel - Up * In) * .72f - Up * In * (In < -250.f ? .3f : 0.f);
			F.Spin *= .6f;
			// Its thinnest side ends up on the ground, so nothing stays balanced on an edge.
			const FVector Thin = Half.X < Half.Y && Half.X < Half.Z ? F.Turn.GetAxisX() : Half.Y < Half.Z ? F.Turn.GetAxisY() : F.Turn.GetAxisZ();
			const FQuat Flat = FQuat::FindBetweenNormals(Thin, (Thin | Up) < 0. ? -Up : Up);
			F.Turn = FQuat::Slerp(FQuat::Identity, Flat, FMath::Min(Dt * 9.f, 1.f)) * F.Turn;
			if (F.Vel.Size() < 60.f && Flat.GetAngle() < .06f) F.Lies = Dt;
		}
		if (F.Age > 12.f || F.At.Z < -5000.f) F.Lies = FMath::Max(F.Lies, Dt);
	}
	else if ((F.Lies += Dt) < 14.f) return; // it lies where the last picture put it, until it starts to sink
	if (!Parts.IsValidIndex(F.Part) || !Parts[F.Part].IsValid()) return;
	// After a while it sinks into the ground, so its part is free for the next one.
	const float Gone = FMath::Clamp((F.Lies - 14.f) / 1.5f, 0.f, 1.f);
	if (Gone >= 1.f) { PutAway(F); return; }
	const FVector Middle = F.At - FVector(0, 0, Gone * (Half.GetMin() * 2.f + 40.f));
	Parts[F.Part]->SetWorldTransform(FTransform(F.Turn, Middle - F.Turn.RotateVector(T.Box.GetCenter() * T.Home.GetScale3D()), T.Home.GetScale3D()));
}

void FFlyAways::Step(float Dt, const ABuggyPawn* Car, TFunctionRef<void(const FVector&, const FVector&, const FString&)> Hit)
{
	if (Things.IsEmpty() || !World.IsValid()) return;
	if (!bOn && Out.Num()) Reset();
	const FVector P = Car ? Car->GetActorLocation() : FVector(1e8);
	for (int32 i = Out.Num() - 1; i >= 0; --i)
	{
		FFlight& F = Out[i];
		F.Age += Dt;
		if (F.Part != INDEX_NONE) Fly(F, Dt);
		// It stands up again where nobody sees it.
		if (F.Age > Back && FVector::DistSquared2D(P, Things[F.Thing].Home.GetLocation()) > FMath::Square(7000.)) { PutAway(F); Show(F.Thing, true); Out.RemoveAtSwap(i); }
	}
	if (!Car || !bOn) return;
	const FVector Fast = Car->GetState().Velocity;
	if (Fast.SizeSquared2D() < FMath::Square(250.)) return;
	const FVector HalfCar = Car->Model().Hull, Front = Car->GetActorForwardVector() * FMath::Max(HalfCar.X - HalfCar.Y, 0.) * ((Car->GetActorForwardVector() | Fast) < 0. ? -1. : 1.);
	const float Wide = HalfCar.Y + 25.f;
	const FIntPoint Here = FlyAways::Cell(P);
	TArray<int32, TInlineAllocator<16>> Close;
	for (int32 X = -1; X <= 1; ++X) for (int32 Y = -1; Y <= 1; ++Y) Near.MultiFind(Here + FIntPoint(X, Y), Close);
	for (const int32 i : Close)
	{
		const FThing& T = Things[i];
		FBox Box = T.Box;
		if (T.bPost) { Box.Min.X = Box.Min.Y = -25.; Box.Max.X = Box.Max.Y = 25.; }
		bool bHit = false;
		for (const FVector& At : { P, P + Front })
		{
			const FVector In = T.Home.InverseTransformPosition(At);
			bHit |= FVector::DistSquared(T.Home.TransformPosition(Box.GetClosestPointTo(In)), At) < FMath::Square(Wide);
		}
		if (!bHit || Out.ContainsByPredicate([i](const FFlight& F) { return F.Thing == i; })) continue;
		Throw(i, P, Fast);
		Hit(T.Home.TransformPosition(FVector(0, 0, FMath::Min(T.Box.Max.Z * .5, 120.))), Fast, T.Batch.IsValid() ? T.Batch->GetStaticMesh()->GetName() : FString());
	}
}

void FFlyAways::Lines(FTunePage& P)
{
	P.Switch(TEXT("Fences, flags and signs fly away"), "LooseThings", [] { return bOn; }, [](bool b) { bOn = b; }).Starts(1);
	P.Number(TEXT("How far they fly"), TEXT("%"), "LooseFar", 10, 0, 300, 0, [] { return Far; }, [](double V) { Far = V; }).Starts(100).EveryCar();
	P.Number(TEXT("Until they stand again"), TEXT("s"), "LooseBack", 5, 5, 600, 0, [] { return Back; }, [](double V) { Back = V; }).Starts(45).EveryCar();
}
