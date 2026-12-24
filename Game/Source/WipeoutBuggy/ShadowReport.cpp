// Lists what casts a shadow, how often it changes and what never can be seen, once a speed test runs. Only with -ShadowReport.
#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/SkinnedAsset.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PrimitiveSceneProxy.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"

namespace ShadowReport
{
	struct FRow
	{
		FString Owner, Model, Kind;
		int32 Parts = 0, Sections = 0, Triangles = 0, Wpo = 0;
		FString Cache;
		double Live = 0., Instances = 0., Moved = 0., Orders = 0., ShadowTris = 0., OutOfReach = 0., Hidden = 0., Dropped = 0., Late = 0., Streaks = 0.;
	};
	static TMap<FString, FRow> Rows;
	/** Everything that was in the picture, shadow or not. */
	struct FDrawn { FString Owner, Model, Kind; int32 Sections = 0; double Live = 0., Orders = 0., Motion = 0., MotionStill = 0.; };
	static TMap<FString, FDrawn> Drawn;
	static TMap<TWeakObjectPtr<UPrimitiveComponent>, uint32> LastDrawn;
	static TMap<TWeakObjectPtr<UPrimitiveComponent>, uint32> Last;
	static int32 Frames = 0, Samples = 0;

	static uint32 Where(const UPrimitiveComponent& C, int32& Instances, double& Biggest, FBox& Box)
	{
		Instances = 1;
		Biggest = C.Bounds.SphereRadius;
		const FTransform Tf = C.GetComponentTransform();
		uint32 H = FCrc::MemCrc32(&Tf, sizeof(FTransform) > 80 ? 80 : sizeof(FTransform));
		if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(&C))
		{
			Instances = 0; Biggest = 0.;
			const double Radius = Many->GetStaticMesh() ? Many->GetStaticMesh()->GetBounds().SphereRadius : 0.;
			FTransform At;
			for (int32 i = 0; i < Many->GetInstanceCount(); ++i)
			{
				if (!Many->GetInstanceTransform(i, At, true) || At.GetScale3D().GetAbsMax() < 0.001 || At.GetLocation().Z < -50000.) continue;
				++Instances;
				Biggest = FMath::Max(Biggest, Radius * At.GetScale3D().GetAbsMax());
				Box += At.GetLocation();
				const FVector P = At.GetLocation(); const FQuat Q = At.GetRotation();
				H = FCrc::MemCrc32(&P, sizeof(P), H); H = FCrc::MemCrc32(&Q, sizeof(Q), H);
			}
		}
		else Box += C.Bounds.Origin;
		return H;
	}

	static void SampleDrawn(UWorld* World)
	{
		for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
		{
			UPrimitiveComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->SceneProxy) continue;
			int32 Num = 0; double Biggest = 0.; FBox Box(ForceInit);
			const uint32 Now = Where(*C, Num, Biggest, Box);
			uint32& Old = LastDrawn.FindOrAdd(C, Now);
			const bool bMoved = Old != Now;
			Old = Now;
			if (!C->WasRecentlyRendered(0.05f) || !Num) continue;
			const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C);
			const USkinnedMeshComponent* K = Cast<USkinnedMeshComponent>(C);
			const UStaticMesh* M = S ? S->GetStaticMesh() : nullptr;
			const FString Model = M ? M->GetName() : K && K->GetSkinnedAsset() ? K->GetSkinnedAsset()->GetName() : C->GetClass()->GetName();
			const FString Owner = C->GetOwner() ? C->GetOwner()->GetClass()->GetName() : TEXT("none");
			FDrawn& R = Drawn.FindOrAdd(Owner + TEXT("|") + Model + (C->Mobility == EComponentMobility::Movable ? TEXT("|m") : TEXT("|s")));
			if (R.Model.IsEmpty())
			{
				R.Owner = Owner; R.Model = Model;
				R.Kind = FString::Printf(TEXT("%s%s%s"), S && S->IsA<UInstancedStaticMeshComponent>() ? TEXT("group") : K ? TEXT("bones") : M ? TEXT("single") : TEXT("other"),
					M && M->HasValidNaniteData() ? TEXT(" nanite") : TEXT(""), C->Mobility == EComponentMobility::Movable ? TEXT(" movable") : TEXT(" still"));
				R.Sections = M ? M->GetNumSections(0) : C->GetNumMaterials();
			}
			R.Live += 1.;
			R.Orders += R.Sections;
			const bool bAlways = C->SceneProxy->AlwaysHasVelocity();
			if (bAlways || bMoved) R.Motion += R.Sections;
			if (bAlways && !bMoved) R.MotionStill += R.Sections;
		}
	}

	static void Sample(UWorld* World)
	{
		const FViewCull& View = FViewCull::Current(World);
		const IConsoleVariable* LeastVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.RadiusThreshold"));
		const APlayerController* Player = World->GetFirstPlayerController();
		const double Least = (LeastVar ? LeastVar->GetFloat() : 0.03) * (Player ? Player->LocalPlayerCachedLODDistanceFactor : 1.f);
		++Samples;
		SampleDrawn(World);
		for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
		{
			UPrimitiveComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->CastShadow || !C->bCastDynamicShadow || !C->SceneProxy) continue;
			const bool bShown = C->IsVisible() && !(C->GetOwner() && C->GetOwner()->IsHidden()) && !C->bHiddenInGame;
			if (!bShown && !C->bCastHiddenShadow) continue;
			int32 Num = 0; double Biggest = 0.; FBox Box(ForceInit);
			const uint32 Now = Where(*C, Num, Biggest, Box);
			uint32& Old = Last.FindOrAdd(C, Now);
			const bool bMoved = Old != Now;
			Old = Now;
			const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C);
			const USkinnedMeshComponent* K = Cast<USkinnedMeshComponent>(C);
			const UStaticMesh* M = S ? S->GetStaticMesh() : nullptr;
			const FString Model = M ? M->GetName() : K && K->GetSkinnedAsset() ? K->GetSkinnedAsset()->GetName() : C->GetClass()->GetName();
			const FString Owner = C->GetOwner() ? C->GetOwner()->GetClass()->GetName() : TEXT("none");
			FRow& R = Rows.FindOrAdd(Owner + TEXT("|") + Model + (C->Mobility == EComponentMobility::Movable ? TEXT("|m") : TEXT("|s")));
			if (R.Model.IsEmpty())
			{
				R.Owner = Owner; R.Model = Model;
				R.Kind = FString::Printf(TEXT("%s%s%s"), S && S->IsA<UInstancedStaticMeshComponent>() ? TEXT("group") : K ? TEXT("bones") : M ? TEXT("single") : TEXT("other"),
					M && M->HasValidNaniteData() ? TEXT(" nanite") : TEXT(""), C->Mobility == EComponentMobility::Movable ? TEXT(" movable") : TEXT(" still"));
				R.Sections = M ? M->GetNumSections(0) : C->GetNumMaterials();
				R.Triangles = M ? M->GetNumTriangles(0) : 0;
				R.Cache = StaticEnum<EShadowCacheInvalidationBehavior>()->GetNameStringByValue((int64)C->ShadowCacheInvalidationBehavior);
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
					if (const UMaterialInterface* Mat = C->GetMaterial(i)) if (Mat->GetRelevance_Concurrent(GMaxRHIFeatureLevel).bUsesWorldPositionOffset) ++R.Wpo;
			}
			R.Live += 1.;
			if (!Num) continue; // an empty group
			R.Instances += Num;
			R.Orders += R.Sections;
			R.ShadowTris += double(R.Triangles) * Num;
			if (bMoved) R.Moved += 1.;
			// Unreal also draws these into the picture of how things move, whether they do or not.
			if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C)) { FTransform Before; if (Many->GetInstanceCount() > 0 && Many->GetInstancePrevTransform(0, Before)) R.Streaks += 1.; }
			if (!bShown) R.Hidden += 1.;
			const double Far = FMath::Max(FMath::Sqrt(Box.ComputeSquaredDistanceToPoint(View.Eye)) - Biggest, 1.);
			if (Far > 40000.) R.OutOfReach += 1.;
			// Unreal's own rule, on the group's whole box: too small on the screen for a shadow. Then the same rule for the biggest and nearest member alone.
			const bool bDropped = C->Bounds.SphereRadius < Least * FVector::Dist(C->Bounds.Origin, View.Eye);
			if (bDropped) R.Dropped += R.Sections;
			else if (Biggest < Least * Far) R.Late += R.Sections;
		}
	}

	static void Write()
	{
		TArray<TPair<FString, FRow>> List;
		for (const auto& R : Rows) List.Emplace(R.Key, R.Value);
		List.Sort([](const TPair<FString, FRow>& A, const TPair<FString, FRow>& B) { return A.Value.Orders > B.Value.Orders; });
		const double Inv = 1. / FMath::Max(Samples, 1);
		TArray<FString> Lines = { TEXT("Owner,Model,Kind,ShadowCache,MaterialsThatMove,Sections,TrianglesEach,Components,Orders,Instances,MovedComponents,TrianglesAll,Beyond400m,HiddenCasters,OrdersTooSmall,OrdersTooSmallAlone,MarkedAsMoving") };
		for (const auto& L : List)
		{
			const FRow& R = L.Value;
			Lines.Add(FString::Printf(TEXT("%s,%s,%s,%s,%d,%d,%d,%.1f,%.1f,%.1f,%.1f,%.0f,%.1f,%.1f,%.1f,%.1f,%.1f"), *R.Owner, *R.Model, *R.Kind, *R.Cache, R.Wpo, R.Sections, R.Triangles, R.Live * Inv, R.Orders * Inv,
				R.Instances * Inv, R.Moved * Inv, R.ShadowTris * Inv, R.OutOfReach * Inv, R.Hidden * Inv, R.Dropped * Inv, R.Late * Inv, R.Streaks * Inv));
		}
		FString Tag; FParse::Value(FCommandLine::Get(), TEXT("SpeedTag="), Tag);
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / Tag + TEXT("-shadows.csv")));
		Lines = { TEXT("Owner,Model,Kind,Sections,Components,Orders,MotionOrders,MotionOrdersThoughStill") };
		TArray<FDrawn> Seen;
		Drawn.GenerateValueArray(Seen);
		Seen.Sort([](const FDrawn& A, const FDrawn& B) { return A.Orders > B.Orders; });
		for (const FDrawn& R : Seen)
			Lines.Add(FString::Printf(TEXT("%s,%s,%s,%d,%.1f,%.1f,%.1f,%.1f"), *R.Owner, *R.Model, *R.Kind, R.Sections, R.Live * Inv, R.Orders * Inv, R.Motion * Inv, R.MotionStill * Inv));
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / Tag + TEXT("-drawn.csv")));
		for (TObjectIterator<ULightComponentBase> It; It; ++It)
			if (It->GetWorld() && It->GetWorld()->IsGameWorld() && It->IsRegistered())
				UE_LOG(LogTemp, Display, TEXT("ShadowReport light %s %s casts=%d visible=%d drawsTheSkyAgain=%d"), It->GetOwner() ? *It->GetOwner()->GetName() : TEXT("-"), *It->GetClass()->GetName(), (int32)It->CastShadows, (int32)It->IsVisible(),
					Cast<USkyLightComponent>(*It) && Cast<USkyLightComponent>(*It)->bRealTimeCapture ? 1 : 0);
		UE_LOG(LogTemp, Display, TEXT("ShadowReport: %d kinds, %d samples"), List.Num(), Samples);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		if (!FParse::Param(FCommandLine::Get(), TEXT("ShadowReport"))) return;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
		{
			UWorld* World = nullptr;
			for (TObjectIterator<UWorld> It; It; ++It) if (It->IsGameWorld() && It->HasBegunPlay()) World = *It;
			if (!World) return true;
			// Two pictures in a row every 6, so "moved" means since the last picture.
			const int32 At = Frames++ % 6;
			if (Frames < 180 || Samples >= 30) { if (Samples >= 30) { Write(); FString Ask; if (FParse::Value(FCommandLine::Get(), TEXT("ShadowReportThen="), Ask, false)) { TArray<FString> Each; Ask.ParseIntoArray(Each, TEXT("|")); for (const FString& One : Each) GEngine->Exec(World, *One); } return false; } return true; }
			if (At == 0) { Last.Reset(); const int32 Was = Samples; const TMap<FString, FRow> Keep = Rows; const TMap<FString, FDrawn> KeepDrawn = Drawn; LastDrawn.Reset(); Sample(World); Rows = Keep; Drawn = KeepDrawn; Samples = Was; }
			if (At == 1) Sample(World);
			return true;
		}));
	});
}
