// Which shadows Unreal draws again in every picture, and why. Only in the editor build with -ShadowPages, during a speed test. Works without a graphics card.
//
// The rules come from Unreal 5.9 (VirtualShadowMapCacheManager.cpp and VirtualShadowMapPageCacheCommon.ush):
// - Every page of the shadow map keeps a still half and a moving half. The moving half of every page in use is drawn again in every picture.
// - A mesh component counts as moving, with all instances of a group, for 100 pictures after anything in it was changed.
// - One whose material moves points counts as moving for good, unless its cache behaviour is Rigid or Static. So does everything with bones.
// - A shadow map pixel is about as big as a picture pixel at the place where the shadow lands. A mesh is drawn once for every size of shadow map it reaches.
#include "CoreMinimal.h"

#if WITH_EDITOR
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/SkinnedAsset.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "StaticMeshResources.h"
#include "Tickable.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"

namespace ShadowPages
{
	enum EWhy { Moves, Bends, Held, Whys };
	static const TCHAR* const WhyNames[Whys] = { TEXT("moves"), TEXT("bends"), TEXT("only its group or lately") };
	struct FCost
	{
		double Things = 0., Triangles = 0., Pages = 0., Pixels = 0.;
		void operator+=(const FCost& C) { Things += C.Things; Triangles += C.Triangles; Pages += C.Pages; Pixels += C.Pixels; }
	};
	struct FRow { FString Owner, Model, Kind; double Parts = 0., Orders = 0., Levels = 0.; FCost Why[Whys]; };
	static TMap<FString, FRow> Rows;
	struct FSeen { uint32 Changed = 0; bool bNew = true, bMoving = false; TArray<uint32> Was; };
	static TMap<TWeakObjectPtr<UPrimitiveComponent>, FSeen> Seen;
	/** Casters at rest: their shadow is kept, but every order is still handed over and checked against the pages in every picture. */
	struct FRest { FString Owner, Model, Kind; double Parts = 0., Orders = 0., Things = 0., Triangles = 0.; };
	static TMap<FString, FRest> Resting;
	static uint32 Frame = 0;
	static int32 Samples = 0, Switches = 0;
	static FVector Sun = FVector::DownVector;

	static uint32 Hash(const FTransform& At)
	{
		const FVector P = At.GetLocation(), S = At.GetScale3D(); const FQuat Q = At.GetRotation();
		return FCrc::MemCrc32(&S, sizeof(S), FCrc::MemCrc32(&Q, sizeof(Q), FCrc::MemCrc32(&P, sizeof(P))));
	}

	/** The ground under a place, measured once per 5 m. */
	static double Ground(UWorld* World, const FVector& P)
	{
		static TMap<FIntPoint, double> Known;
		const FIntPoint Cell(FMath::FloorToInt(P.X / 500.), FMath::FloorToInt(P.Y / 500.));
		if (const double* Z = Known.Find(Cell)) return *Z;
		FHitResult Hit;
		const bool bHit = World->LineTraceSingleByObjectType(Hit, FVector(P.X, P.Y, 60000.), FVector(P.X, P.Y, -20000.), FCollisionObjectQueryParams(ECC_WorldStatic));
		return Known.Add(Cell, bHit ? Hit.ImpactPoint.Z : 0.);
	}

	/** What one thing costs. False when neither it nor its shadow is in the picture. */
	static bool Cost(UWorld* World, const FViewCull& View, const FVector& Middle, const FVector& Half, const FQuat& Turn, double Radius, double Triangles, FCost& Out, double& Levels)
	{
		const double Down = FMath::Max(-Sun.Z, 0.05), Fall = FMath::Clamp((Middle.Z - Ground(World, Middle)) / Down, 0., 20000.);
		const FVector Lands = Middle + Sun * Fall;
		bool bIn = false;
		double Near = BIG_NUMBER, Far = 0.;
		for (int32 i = 0; i <= 3; ++i)
		{
			const FVector P = FMath::Lerp(Middle, Lands, i / 3.);
			if (!View.InFrustum(P, float(Radius))) continue;
			bIn = true;
			const double D = FVector::Dist(P, View.Eye);
			Near = FMath::Min(Near, FMath::Max(D - Radius, 100.)); Far = FMath::Max(Far, D + Radius);
		}
		if (!bIn) return false;
		Levels = FMath::FloorToDouble(FMath::Log2(Far)) - FMath::FloorToDouble(FMath::Log2(Near)) + 1.;
		const double Texel = 2. * FMath::Max(FVector::Dist(Lands, View.Eye) - Radius, 100.) * View.TanH / 1920., Wide = 2. * Radius / Texel / 128. + 1.;
		const FVector Way = Turn.UnrotateVector(Sun);
		Out.Things += 1.;
		Out.Triangles += Triangles * Levels;
		Out.Pages += FMath::Min(Wide * Wide, 400.);
		Out.Pixels += FMath::Min(PI * FVector(Half.Y * Half.Z * Way.X, Half.X * Half.Z * Way.Y, Half.X * Half.Y * Way.Z).Size() / (Texel * Texel), 400. * 128. * 128.);
		return true;
	}

	static void Sample(UWorld* World, UPrimitiveComponent* C, FSeen& S, bool bWpo)
	{
		const FViewCull& View = FViewCull::Current(World);
		const UStaticMeshComponent* Static = Cast<UStaticMeshComponent>(C);
		const UStaticMesh* M = Static ? Static->GetStaticMesh() : nullptr;
		const USkinnedMeshComponent* Skin = Cast<USkinnedMeshComponent>(C);
		const FSkeletalMeshRenderData* Bones = Skin && Skin->GetSkinnedAsset() ? Skin->GetSkinnedAsset()->GetResourceForRendering() : nullptr;
		if (!M && (!Bones || Bones->LODRenderData.IsEmpty())) return;
		// Groups that show one version of a model only, such as joined towers, get a line for each version.
		const FString Model = M ? M->GetName() + (Static->ForcedLodModel > 0 ? FString::Printf(TEXT(" v%d"), Static->ForcedLodModel) : FString()) : Skin->GetSkinnedAsset()->GetName(), Owner = C->GetOwner() ? C->GetOwner()->GetClass()->GetName() : TEXT("none");
		FRow& R = Rows.FindOrAdd(Owner + TEXT("|") + Model);
		const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
		if (R.Model.IsEmpty())
		{
			R.Owner = Owner; R.Model = Model;
			R.Kind = FString::Printf(TEXT("%s%s"), Many ? TEXT("group") : Skin ? TEXT("bones") : TEXT("single"), M && M->HasValidNaniteData() ? TEXT(" nanite") : TEXT(""));
		}
		bool bAny = false;
		const auto One = [&](int32 i, const FTransform& At, const FVector& Middle, const FVector& Half, double Radius)
		{
			const double Dist = FMath::Max(FVector::Dist(Middle, View.Eye), 1.), Size = Radius * 2. / (Dist * FMath::Max(View.TanH, 0.01));
			double Tris = 0.;
			if (M)
			{
				int32 Lod = 0;
				if (const FStaticMeshRenderData* Data = M->GetRenderData()) while (Lod + 1 < M->GetNumLODs() && Size < Data->ScreenSize[Lod + 1].GetValue()) ++Lod;
				if (Static->ForcedLodModel > 0) Lod = FMath::Min(Static->ForcedLodModel, M->GetNumLODs()) - 1;
				Tris = M->GetNumTriangles(Lod);
			}
			else Tris = Bones->LODRenderData[FMath::Clamp(Skin->GetPredictedLODLevel(), 0, Bones->LODRenderData.Num() - 1)].GetTotalFaces();
			const uint32 Now = Hash(At);
			const bool bMoved = !S.Was.IsValidIndex(i) || S.Was[i] != Now;
			FCost Add; double Levels = 0.;
			if (!Cost(World, View, Middle, Half, At.GetRotation(), Radius, Tris, Add, Levels)) return;
			bAny = true;
			R.Why[Skin || bWpo ? Bends : bMoved ? Moves : Held] += Add;
			R.Levels += Levels;
		};
		if (Many)
		{
			const FBoxSphereBounds Box = M->GetBounds();
			FTransform At;
			for (int32 i = 0; i < Many->GetInstanceCount(); ++i)
				if (Many->GetInstanceTransform(i, At, true) && At.GetScale3D().GetAbsMax() > 0.001 && At.GetLocation().Z > -50000.)
					One(i, At, At.TransformPosition(Box.Origin), Box.BoxExtent * At.GetScale3D().GetAbs(), Box.SphereRadius * At.GetScale3D().GetAbsMax());
		}
		else if (M) { const FTransform At = C->GetComponentTransform(); One(0, At, At.TransformPosition(M->GetBounds().Origin), M->GetBounds().BoxExtent * At.GetScale3D().GetAbs(), M->GetBounds().SphereRadius * At.GetScale3D().GetAbsMax()); }
		else One(0, FTransform::Identity, C->Bounds.Origin, C->Bounds.BoxExtent, C->Bounds.SphereRadius);
		if (bAny) { R.Parts += 1.; R.Orders += M ? M->GetNumSections(0) : C->GetNumMaterials(); }
	}

	static void Rest(UPrimitiveComponent* C)
	{
		const UStaticMeshComponent* Static = Cast<UStaticMeshComponent>(C);
		const UStaticMesh* M = Static ? Static->GetStaticMesh() : nullptr;
		const FString Model = M ? M->GetName() : C->GetClass()->GetName(), Owner = C->GetOwner() ? C->GetOwner()->GetClass()->GetName() : TEXT("none");
		FRest& R = Resting.FindOrAdd(Owner + TEXT("|") + Model);
		const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C);
		if (R.Model.IsEmpty()) { R.Owner = Owner; R.Model = Model; R.Kind = FString::Printf(TEXT("%s%s"), Many ? TEXT("group") : TEXT("single"), M && M->HasValidNaniteData() ? TEXT(" nanite") : TEXT("")); }
		// A group can need several of its versions at once, each is an order.
		const double Versions = Many && M ? M->GetNumLODs() : 1, Num = Many ? Many->GetInstanceCount() : 1;
		R.Parts += 1.; R.Orders += (M ? M->GetNumSections(0) : C->GetNumMaterials()) * Versions; R.Things += Num; R.Triangles += M ? M->GetNumTriangles(0) * Num : 0.;
	}

	static void Picture(UWorld* World)
	{
		++Frame;
		const bool bStart = Frame < 600, bSample = !bStart && Frame % 12 == 0, bBefore = !bStart && Frame % 12 == 11;
		static const IConsoleVariable* Wait = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Cache.FramesStaticThreshold"));
		static const IConsoleVariable* Least = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.RadiusThreshold"));
		const uint32 Long = Wait ? Wait->GetInt() : 100;
		const FVector Eye = FViewCull::Current(World).Eye;
		if (bSample)
		{
			++Samples;
			for (TObjectIterator<ULightComponent> It; It; ++It) if (It->GetWorld() == World && It->IsRegistered() && It->GetLightType() == LightType_Directional && It->IsVisible()) Sun = It->GetComponentTransform().GetUnitAxis(EAxis::X);
		}
		for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
		{
			UPrimitiveComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->CastShadow || !C->bCastDynamicShadow || !C->SceneProxy) continue;
			if (!(C->IsVisible() && !(C->GetOwner() && C->GetOwner()->IsHidden()) && !C->bHiddenInGame) && !C->bCastHiddenShadow) continue;
			FSeen& S = Seen.FindOrAdd(C);
			const EShadowCacheInvalidationBehavior Cache = C->ShadowCacheInvalidationBehavior;
			const bool bLocked = Cache == EShadowCacheInvalidationBehavior::Static;
			if (S.bNew || C->IsRenderStateDirty() || C->IsRenderInstancesDirty() || C->IsRenderTransformDirty()) { if (!bLocked && (!S.bNew || Frame > 1)) S.Changed = Frame; S.bNew = false; }
			if (bStart) continue;
			bool bWpo = false;
			if (Cache == EShadowCacheInvalidationBehavior::Auto || Cache == EShadowCacheInvalidationBehavior::Always)
				if (const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C); M && M->bEvaluateWorldPositionOffset)
					for (int32 i = 0; i < C->GetNumMaterials() && !bWpo; ++i) if (const UMaterialInterface* Mat = C->GetMaterial(i)) bWpo = Mat->GetRelevance_Concurrent(GMaxRHIFeatureLevel).bUsesWorldPositionOffset;
			const bool bMoving = !bLocked && (bWpo || C->IsA<USkinnedMeshComponent>() || (S.Changed > 0 && Frame - S.Changed <= Long));
			if (S.bMoving && !bMoving) ++Switches; // its still half is drawn once
			S.bMoving = bMoving;
			if (!bMoving && !bSample) continue;
			const bool bBig = C->Bounds.SphereRadius > (Least ? Least->GetFloat() : 0.03f) * FVector::Dist(C->Bounds.Origin, Eye);
			if (!bMoving) { if (bBig) Rest(C); continue; }
			if (bSample && bBig) Sample(World, C, S, bWpo);
			if (bBefore)
			{
				S.Was.Reset();
				FTransform At;
				if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C)) { for (int32 i = 0; i < Many->GetInstanceCount(); ++i) { Many->GetInstanceTransform(i, At, true); S.Was.Add(Hash(At)); } }
				else S.Was.Add(Hash(C->GetComponentTransform()));
			}
		}
	}

	static void Write()
	{
		TArray<FRow> List;
		Rows.GenerateValueArray(List);
		const auto All = [](const FRow& R) { return R.Why[0].Triangles + R.Why[1].Triangles + R.Why[2].Triangles; };
		List.Sort([&](const FRow& A, const FRow& B) { return All(A) > All(B); });
		const double Inv = 1. / FMath::Max(Samples, 1);
		TArray<FString> Lines = { TEXT("Owner,Model,Kind,Parts,Orders,Sizes,Moves,Bends,Held,TrianglesMoves,TrianglesBends,TrianglesHeld,PagesMoves,PagesBends,PagesHeld,PixelsMoves,PixelsBends,PixelsHeld") };
		FCost Sum[Whys];
		for (const FRow& R : List)
		{
			const FCost *A = &R.Why[Moves], *B = &R.Why[Bends], *D = &R.Why[Held];
			Lines.Add(FString::Printf(TEXT("%s,%s,%s,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f"), *R.Owner, *R.Model, *R.Kind, R.Parts * Inv, R.Orders * Inv, R.Levels / FMath::Max(A->Things + B->Things + D->Things, 1.),
				A->Things * Inv, B->Things * Inv, D->Things * Inv, A->Triangles * Inv, B->Triangles * Inv, D->Triangles * Inv, A->Pages * Inv, B->Pages * Inv, D->Pages * Inv, A->Pixels * Inv, B->Pixels * Inv, D->Pixels * Inv));
			for (int32 i = 0; i < Whys; ++i) Sum[i] += R.Why[i];
		}
		FString Tag; FParse::Value(FCommandLine::Get(), TEXT("SpeedTag="), Tag);
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / Tag + TEXT("-pages.csv")));
		TArray<FRest> Still;
		Resting.GenerateValueArray(Still);
		Still.Sort([](const FRest& A, const FRest& B) { return A.Orders > B.Orders; });
		Lines = { TEXT("Owner,Model,Kind,Parts,Orders,Things,Triangles") };
		double Orders[2] = { 0., 0. }, Parts[2] = { 0., 0. };
		for (const FRest& R : Still)
		{
			Lines.Add(FString::Printf(TEXT("%s,%s,%s,%.1f,%.1f,%.1f,%.0f"), *R.Owner, *R.Model, *R.Kind, R.Parts * Inv, R.Orders * Inv, R.Things * Inv, R.Triangles * Inv));
			Orders[R.Kind.Contains(TEXT("nanite"))] += R.Orders * Inv; Parts[R.Kind.Contains(TEXT("nanite"))] += R.Parts * Inv;
		}
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / Tag + TEXT("-resting.csv")));
		UE_LOG(LogTemp, Display, TEXT("ShadowPages at rest: %.0f parts with up to %.0f orders, and %.0f Nanite parts"), Parts[0], Orders[0], Parts[1]);
		for (int32 i = 0; i < Whys; ++i)
			UE_LOG(LogTemp, Display, TEXT("ShadowPages %s: %.0f things, %.0f triangles, %.0f pages touched, %.0f shadow pixels in every picture"), WhyNames[i], Sum[i].Things * Inv, Sum[i].Triangles * Inv, Sum[i].Pages * Inv, Sum[i].Pixels * Inv);
		UE_LOG(LogTemp, Display, TEXT("ShadowPages: %d looks, %d parts came to rest, sun %s"), Samples, Switches, *Sun.ToString());
	}

	/** Ticks after everything else that ticks, just before Unreal hands the changes to the renderer. */
	struct FLast : FTickableGameObject
	{
		TWeakObjectPtr<UWorld> World;
		virtual UWorld* GetTickableGameObjectWorld() const override { return World.Get(); }
		virtual bool IsTickable() const override { return World.IsValid() && Samples < 60; }
		virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(ShadowPages, STATGROUP_Tickables); }
		virtual void Tick(float) override { Picture(World.Get()); if (Samples == 60) Write(); }
	};

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		if (!FParse::Param(FCommandLine::Get(), TEXT("ShadowPages"))) return;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
		{
			// Another map is another world.
			for (TObjectIterator<UWorld> It; It; ++It)
				if (It->IsGameWorld() && It->HasBegunPlay() && !It->bIsTearingDown)
				{
					static FLast Last;
					if (Last.World != *It) { Last.World = *It; Frame = 0; Samples = Switches = 0; Seen.Reset(); Rows.Reset(); Resting.Reset(); }
				}
			return Samples < 60;
		}));
	});
}
#endif
