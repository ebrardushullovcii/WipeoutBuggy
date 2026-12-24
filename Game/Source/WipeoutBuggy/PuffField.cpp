#include "PuffField.h"
#include "BuggyTuning.h"
#include "FrameCost.h"
#include "InstancePool.h"
#include "SpeedSwitches.h"

UPuffField::UPuffField()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork; // after everything that moves puffs
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	SetCanEverAffectNavigation(false);
	CastShadow = false;
	NumCustomDataFloats = 5;
	SetUsingAbsoluteLocation(true);
	SetUsingAbsoluteRotation(true);
	SetUsingAbsoluteScale(true);
}

void UPuffField::Add(const FPuff& Puff)
{
	const int32 Max = FMath::Max(UBuggyTuning::Get().MaxPuffs, 0);
	if (Max == 0) return;
	if (Puffs.Num() < Max) Puffs.Add(Puff);
	else { Next = (Next + 1) % Max; Puffs[Next] = Puff; }
}

void UPuffField::Advance(float Dt)
{
	for (int32 i = Puffs.Num() - 1; i >= 0; --i)
	{
		FPuff& P = Puffs[i];
		P.Age += Dt;
		if (P.Age >= P.Life) { Puffs.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		P.Vel *= FMath::Exp(-P.Drag * Dt);
		P.Vel.Z -= P.Gravity * Dt;
		P.Pos += P.Vel * Dt;
		P.Rot += P.Turn * Dt;
	}
	bMoved = true;
}

void UPuffField::TickComponent(float Dt, ELevelTick Kind, FActorComponentTickFunction* Me)
{
	const FFrameCost::FScope Cost(FFrameCost::Splashes);
	Super::TickComponent(Dt, Kind, Me);
	if (FSpeedLab::bNoSparks) return;
	if (!bMoved) return;
	bMoved = false;
	const int32 Used = Puffs.Num();
	static const FTransform OutOfSight(FQuat::Identity, FVector(0, 0, -100000), FVector(0.0001));
	if (GetInstanceCount() < Used)
	{
		// A good deal at once, because the list gets rebuilt every time it grows.
		TArray<FTransform> More;
		More.Init(OutOfSight, FMath::Max(Used - GetInstanceCount(), 32));
		AddInstances(More, false, true, false);
	}
	// Those that were shown last time and aren't any more have to go out of sight. The ones after them already are.
	const int32 Touch = FMath::Max(Used, Shown);
	Shown = Used;
	if (Touch == 0) return;
	Where.Reset(); Looks.Reset();
	for (int32 i = 0; i < Touch; ++i)
	{
		if (i >= Used) { Where.Add(OutOfSight); continue; }
		const FPuff& P = Puffs[i];
		const float A = P.Age / P.Life;
		// Solid bits pop in and shrink away. Dust swells and thins out instead.
		const float S = P.Size * FMath::Lerp(1.f, P.Grow, FMath::Sqrt(A)) * FMath::Min(A * 12.f, 1.f) * (P.Solid < 1.f ? 1.f : 1.f - FMath::Pow(A, 3.f)) / 100.f;
		Where.Emplace(P.Rot, P.Pos, FVector(FMath::Max(S, 0.0001f)));
		Looks.Append({ P.Color.R, P.Color.G, P.Color.B, P.Glow, P.Solid < 1.f ? P.Solid * FMath::Square(1.f - A) : 1.f });
	}
	if (Used) SetCustomData(0, Used - 1, Looks, false);
	const bool bMarkDirty = FInstancePool::bRebuild && !FSpeedLab::bNoProxyRebuild;
	BatchUpdateInstancesTransforms(0, Where, true, bMarkDirty, true);
	FSpeedLab::CurInstancesUploaded += Touch;
	if (bMarkDirty) ++FSpeedLab::CurProxiesRebuilt;
}
