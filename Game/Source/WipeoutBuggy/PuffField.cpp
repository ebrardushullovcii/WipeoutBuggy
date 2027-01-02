#include "PuffField.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "BuggyTuning.h"
#include "Engine/StaticMesh.h"
#include "FrameCost.h"
#include "WeaponClear.h"
#include "InstancePool.h"
#include "LightShapes.h"
#include "Misc/App.h"
#include "SpeedSwitches.h"
#include "ViewCull.h"

UPuffField::UPuffField()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork; // after everything that moves puffs
	bDisableCollision = true;
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	SetCanEverAffectNavigation(false);
	CastShadow = false;
	bReceivesDecals = false;
	bAffectDynamicIndirectLighting = false;
	bAffectDistanceFieldLighting = false;
	NumCustomDataFloats = 5;
	SetUsingAbsoluteLocation(true);
	SetUsingAbsoluteRotation(true);
	SetUsingAbsoluteScale(true);
}

FBoxSphereBounds UPuffField::CalcBounds(const FTransform& InBoundTransform) const
{
	if (bUsePuffBounds && FInstancePool::bFastBounds)
	{
		if (InBoundTransform.Equals(FTransform::Identity, 1e-4)) return PuffBounds;
		return PuffBounds.TransformBy(InBoundTransform);
	}
	return Super::CalcBounds(InBoundTransform);
}

bool UPuffField::SetStaticMesh(UStaticMesh* Mesh) { return Super::SetStaticMesh(FLightShapes::For(Mesh)); }

#if WITH_EDITOR
bool UPuffField::Modify(bool bAlwaysMarkDirty)
{
	if (FInstancePool::bFastBounds) return false;
	return Super::Modify(bAlwaysMarkDirty);
}
#endif

void UPuffField::Prewarm()
{
	if (!GetStaticMesh()) return;
	if (GetInstanceCount() == 0)
	{
		static const FTransform OutOfSight(FQuat::Identity, FVector(0, 0, -100000), FVector::ZeroVector);
		TArray<FTransform> Seed;
		Seed.Init(OutOfSight, 64);
		AddInstances(Seed, false, false, false);
		bUsePuffBounds = true;
		PuffBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
	}
	PrecachePSOs();
	if (FViewCull::bHideEmptyPools && Puffs.IsEmpty() && Shown == 0)
	{
		SetVisibility(false);
		if (FInstancePool::bUnregEmpty && IsRegistered()) UnregisterComponent();
	}
}

void UPuffField::Add(const FPuff& Puff)
{
	const int32 Max = FMath::Max(UBuggyTuning::Get().MaxPuffs, 0);
	if (Max == 0) return;
	if (FViewCull::bFxCull)
	{
		const FViewCull& View = FViewCull::Current(GetWorld());
		const float Reach = FMath::Max(Puff.Size * 2.f, 200.f);
		const bool bPhoneInst = FPhoneCpu::Instances();
		const int32 GlobalCap = bPhoneInst && FViewCull::MaxGlobalPuffs > 200 ? 200 : FViewCull::MaxGlobalPuffs;
		if (!View.CanSpawnUnseenFx(Puff.Pos, Reach)) return;
		if (bPhoneInst && View.bValid && !View.CanSpawnFx(Puff.Pos, Reach) && FVector::DistSquared(Puff.Pos, View.Eye) > FMath::Square(2500.0)) return;
		// One that starts off screen waits there for the camera, but only while there is room: it never takes the place of one in the picture.
		if (!View.CanSpawnFx(Puff.Pos, Reach) && (Puffs.Num() * 2 >= Max || (GlobalCap > 0 && FViewCull::GlobalPuffCount() * 2 >= GlobalCap))) return;
		if (GlobalCap > 0 && FViewCull::GlobalPuffCount() >= GlobalCap && Puffs.Num() >= 16)
		{
			Next = (Next + 1) % Puffs.Num();
			Puffs[Next] = Puff;
			if (FInstancePool::bPoolSleep) { bMoved = true; if (!IsComponentTickEnabled()) SetComponentTickEnabled(true); }
			return;
		}
	}
	if (FInstancePool::bUnregEmpty && !IsRegistered() && GetOwner() && !GetOwner()->IsActorBeingDestroyed()) RegisterComponent();
	if (Bigger != 1.f)
	{
		FPuff Big = Puff;
		Big.Size *= Bigger; Big.Vel *= Bigger; Big.Gravity *= Bigger;
		if (Puffs.Num() < Max) Puffs.Add(Big);
		else { Next = (Next + 1) % Max; Puffs[Next] = Big; }
	}
	else if (Puffs.Num() < Max) Puffs.Add(Puff);
	else { Next = (Next + 1) % Max; Puffs[Next] = Puff; }
	if (FInstancePool::bPoolSleep) { bMoved = true; if (!IsComponentTickEnabled()) SetComponentTickEnabled(true); }
}

void UPuffField::Advance(float Dt)
{
	if (FInstancePool::bPoolSleep && Puffs.IsEmpty() && Shown == 0) return;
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
	if (FSpeedLab::bNoSparks || FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	FViewCull::ReportFieldPuffs(Puffs.Num());
	if (!bMoved)
	{
		if (PaintChoice.IsActive() || FSolidPaint::bPuffs)
			PaintChoice.Update(*this, MakeArrayView(Where.GetData(), Shown), Looks, FViewCull::Current(GetWorld()));
		if (Puffs.IsEmpty() && Shown == 0)
		{
			if (FViewCull::bHideEmptyPools)
			{
				if (FApp::GetCurrentTime() - LastUsed >= (FPhoneCpu::Instances() ? 1.0 : FInstancePool::IdleSeconds))
				{
					if (IsVisible()) SetVisibility(false);
					if (FInstancePool::bUnregEmpty && IsRegistered()) UnregisterComponent();
					if (FInstancePool::bPoolSleep) SetComponentTickEnabled(false);
				}
			}
			else
			{
				if (!IsVisible()) SetVisibility(true);
				if (FInstancePool::bPoolSleep) SetComponentTickEnabled(false);
			}
		}
		return;
	}
	bMoved = false;
	const FViewCull& View = FViewCull::Current(GetWorld());
	const bool bCull = FViewCull::bFxCull && View.bValid;
	const bool bTinyCull = FPhoneUnseen::DistantRate() && View.bValid;
	const double TinyCoeff = 0.0025 * FMath::Max(View.TanV, 0.2);
	Where.Reset(); Looks.Reset();
	FVector MinP(BIG_NUMBER), MaxP(-BIG_NUMBER);
	double MaxScale = 0.0;
	for (int32 i = 0; i < Puffs.Num(); ++i)
	{
		const FPuff& P = Puffs[i];
		if (bCull && !View.InFrustum(P.Pos, FMath::Max(P.Size * P.Grow, 120.f))) continue;
		const float A = P.Age / P.Life;
		// Solid bits pop in and shrink away. Dust swells and thins out instead.
		const float S = FMath::Max(P.Size * FMath::Lerp(1.f, P.Grow, FMath::Sqrt(A)) * FMath::Min(A * 12.f, 1.f) * (P.Solid < 1.f ? 1.f : 1.f - FMath::Pow(A, 3.f)) / 100.f, 0.0001f);
		const float Alpha = P.Solid < 1.f ? P.Solid * FMath::Square(1.f - A) : 1.f;
		if (bTinyCull)
		{
			const double RadCm = double(S) * 50.0;
			const double MaxVisDist = RadCm / TinyCoeff;
			if (FVector::DistSquared(P.Pos, View.Eye) > MaxVisDist * MaxVisDist) continue;
		}
		if (FadeCutMode > 0)
		{
			const float Cut = FadeCutMode >= 2 ? 0.16f : 0.08f;
			if (Alpha < Cut) continue;
			if (View.bValid)
			{
				const double Dist = FVector::Dist(P.Pos, View.Eye);
				const double Rad = double(S) * 50.0;
				// M_Puff near_fade(250, 350) discards 100% of pixels within 250 cm of the camera.
				if (Dist + Rad <= 250.0) continue;
				if (FadeCutMode >= 2 && Alpha < 0.30f && Dist - Rad < 450.0) continue;
			}
		}
		const bool bWhole = FClearFight::Whole() && P.Solid < 1.f;
		Where.Emplace(P.Rot, P.Pos, FVector(bWhole ? FMath::Max(S * FMath::Sqrt(Alpha), 0.0001f) : S));
		MinP = MinP.ComponentMin(P.Pos);
		MaxP = MaxP.ComponentMax(P.Pos);
		if ((double)S > MaxScale) MaxScale = (double)S;
		Looks.Add(P.Color.R);
		Looks.Add(P.Color.G);
		Looks.Add(P.Color.B);
		Looks.Add(P.Glow);
		Looks.Add(bWhole ? 1.f : Alpha);
	}
	if (PaintChoice.IsActive() || FSolidPaint::bPuffs)
		PaintChoice.Update(*this, Where, Looks, View);
	const int32 Used = Where.Num();
	if (Used > 0)
	{
		LastUsed = FApp::GetCurrentTime();
		if (!IsVisible()) SetVisibility(true);
	}
	else if (FViewCull::bHideEmptyPools)
	{
		if (FApp::GetCurrentTime() - LastUsed >= (FPhoneCpu::Instances() ? 1.0 : FInstancePool::IdleSeconds))
		{
			if (IsVisible()) SetVisibility(false);
			if (FInstancePool::bUnregEmpty && IsRegistered()) UnregisterComponent();
		}
	}
	else if (!IsVisible())
	{
		SetVisibility(true);
	}
	static const FTransform OutOfSight(FQuat::Identity, FVector(0, 0, -100000), FVector::ZeroVector);
	if (GetInstanceCount() < Used)
	{
		// A good deal at once, because the list gets rebuilt every time it grows.
		TArray<FTransform> More;
		More.Init(OutOfSight, FMath::Max(Used - GetInstanceCount(), 32));
		AddInstances(More, false, false, false);
	}
	// Those that were shown last time and aren't any more have to go out of sight. The ones after them already are.
	const int32 Touch = FMath::Max(Used, Shown);
	Shown = Used;
	if (Touch == 0) return;
	while (Where.Num() < Touch) Where.Add(OutOfSight);
	bUsePuffBounds = true;
	if (Used > 0)
	{
		const UStaticMesh* SM = GetStaticMesh();
		const double MeshReach = SM ? (SM->GetBounds().Origin.Size() + SM->GetBounds().SphereRadius) : 100.0;
		const FVector PadVec(MeshReach * MaxScale * FMath::Max((double)BoundsScale, 1.0));
		PuffBounds = FBoxSphereBounds(FBox(MinP - PadVec, MaxP + PadVec));
		SetCustomData(0, Used - 1, Looks, false);
	}
	else
	{
		PuffBounds = FBoxSphereBounds(FVector(0.0, 0.0, -100000.0), FVector::ZeroVector, 0.0f);
	}
	const bool bMarkDirty = FInstancePool::bRebuild && !FSpeedLab::bNoProxyRebuild;
	BatchUpdateInstancesTransforms(0, Where, !FInstancePool::bFastBounds, bMarkDirty, true);
	FSpeedLab::CurInstancesUploaded += Touch;
	++FSpeedLab::CurPoolsChanged;
	if (bMarkDirty) ++FSpeedLab::CurProxiesRebuilt;
}
