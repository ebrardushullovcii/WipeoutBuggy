#include "CoreMinimal.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

/**
 * Counts what a level holds while it plays: actors, parts, what gets drawn, what moves, what ticks and what collides.
 * wb.Census in the console writes Saved/Census/<level>.txt. -Census=8 on the command line does it once, 8 seconds after the level started.
 * It only counts. Nothing in the game changes.
 */
namespace Census
{
	struct FKind { int32 Parts = 0, Seen = 0, Moving = 0, Shadow = 0, Slots = 0, Copies = 0; int64 Tris = 0; bool bNanite = false; };

	FString Write(UWorld* World)
	{
		if (!World) return FString();
		FVector Eye = FVector::ZeroVector; FRotator Aim;
		if (const APlayerController* PC = World->GetFirstPlayerController()) PC->GetPlayerViewPoint(Eye, Aim);
		const FVector Ahead = Aim.Vector();

		TMap<FString, int32> ActorKinds, TickKinds, PartKinds;
		TMap<FString, FKind> Meshes;
		int32 Actors = 0, ActorTicks = 0, PartTicks = 0, Parts = 0, Prims = 0, Seen = 0, Moving = 0, MovingSeen = 0, Skinned = 0, Bodies = 0, Simulated = 0, Hits = 0, Overlaps = 0;
		int32 Slots = 0, SlotsMoving = 0, ShadowSlots = 0, Groups = 0, Copies = 0, InFront = 0, SlotsInFront = 0, NearSlots = 0;
		int64 Tris = 0, TrisMoving = 0;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			AActor* A = *It;
			++Actors;
			ActorKinds.FindOrAdd(A->GetClass()->GetName())++;
			if (A->PrimaryActorTick.IsTickFunctionRegistered() && A->PrimaryActorTick.IsTickFunctionEnabled()) { ++ActorTicks; TickKinds.FindOrAdd(A->GetClass()->GetName())++; }
			for (UActorComponent* C : A->GetComponents())
			{
				if (!C || !C->IsRegistered()) continue;
				++Parts;
				PartKinds.FindOrAdd(C->GetClass()->GetName())++;
				if (C->PrimaryComponentTick.IsTickFunctionRegistered() && C->PrimaryComponentTick.IsTickFunctionEnabled()) { ++PartTicks; TickKinds.FindOrAdd(C->GetClass()->GetName() + TEXT(" (part)"))++; }
				UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C);
				if (!P) continue;
				++Prims;
				if (P->IsCollisionEnabled()) { ++Bodies; if (P->IsSimulatingPhysics()) ++Simulated; if (P->BodyInstance.bNotifyRigidBodyCollision) ++Hits; }
				if (P->GetGenerateOverlapEvents()) ++Overlaps;
				const bool bSeen = P->IsVisible() && !A->IsHidden();
				const bool bMoves = P->Mobility == EComponentMobility::Movable;
				if (!bSeen) continue;
				++Seen;
				if (bMoves) ++Moving;
				const bool bFront = ((P->Bounds.Origin - Eye) | Ahead) > -P->Bounds.SphereRadius;
				const bool bNear = FVector::DistSquared(P->Bounds.Origin, Eye) < FMath::Square(15000.0 + P->Bounds.SphereRadius);
				if (bFront) ++InFront;
				if (USkeletalMeshComponent* Sk = Cast<USkeletalMeshComponent>(P))
				{
					++Skinned;
					const int32 N = Sk->GetNumMaterials();
					Slots += N; if (bMoves) SlotsMoving += N; if (Sk->CastShadow) ShadowSlots += N; if (bFront) SlotsInFront += N; if (bFront && bNear) NearSlots += N;
					FKind& K = Meshes.FindOrAdd(TEXT("skinned ") + GetNameSafe(Sk->GetSkeletalMeshAsset()));
					++K.Parts; ++K.Seen; K.Slots = N; if (bMoves) ++K.Moving; if (Sk->CastShadow) ++K.Shadow;
					continue;
				}
				UStaticMeshComponent* S = Cast<UStaticMeshComponent>(P);
				UStaticMesh* M = S ? S->GetStaticMesh() : nullptr;
				if (!M) continue;
				const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(S);
				const int32 Count = Many ? Many->GetInstanceCount() : 1;
				if (Many && !Count) continue;
				const int32 N = M->GetStaticMaterials().Num();
				const int64 T = M->GetNumTriangles(0);
				const bool bNanite = M->HasValidNaniteData();
				if (Many) { ++Groups; Copies += Count; }
				Slots += N; if (bMoves) { SlotsMoving += N; TrisMoving += T * Count; if (bFront) ++MovingSeen; }
				if (S->CastShadow) ShadowSlots += N;
				if (bFront) SlotsInFront += N;
				if (bFront && bNear) NearSlots += N;
				Tris += T * Count;
				FKind& K = Meshes.FindOrAdd(M->GetName());
				++K.Parts; ++K.Seen; K.Slots = N; K.Copies += Count; K.Tris = T; K.bNanite = bNanite;
				if (bMoves) ++K.Moving;
				if (S->CastShadow) ++K.Shadow;
			}
		}
		FString Out;
		const FString Level = World->GetMapName().Replace(*World->StreamingLevelsPrefix, TEXT(""));
		Out += FString::Printf(TEXT("Census of %s at %.1f s\n"), *Level, World->GetTimeSeconds());
		Out += FString::Printf(TEXT("actors %d, of which tick %d\nparts %d, of which tick %d\n"), Actors, ActorTicks, Parts, PartTicks);
		Out += FString::Printf(TEXT("drawable parts %d, seen %d, in front of the camera %d\nmovable and seen %d (in front %d), skinned %d\n"), Prims, Seen, InFront, Moving, MovingSeen, Skinned);
		Out += FString::Printf(TEXT("paint slots of seen parts %d (one draw order each, per pass), movable %d, casting shadow %d, in front %d, in front within 150 m %d\n"), Slots, SlotsMoving, ShadowSlots, SlotsInFront, NearSlots);
		Out += FString::Printf(TEXT("groups of copies %d with %d copies\ntriangles at full detail %lld, movable %lld\n"), Groups, Copies, Tris, TrisMoving);
		Out += FString::Printf(TEXT("bodies with collision %d, simulated %d, reporting hits %d, parts that report overlaps %d\n"), Bodies, Simulated, Hits, Overlaps);
		const auto List = [&Out](const TCHAR* Title, TMap<FString, int32>& Map, int32 Most)
		{
			Map.ValueSort([](int32 A, int32 B) { return A > B; });
			Out += FString::Printf(TEXT("\n%s\n"), Title);
			int32 i = 0;
			for (const TPair<FString, int32>& P : Map) { if (i++ >= Most) break; Out += FString::Printf(TEXT("%6d  %s\n"), P.Value, *P.Key); }
		};
		List(TEXT("Actors by kind"), ActorKinds, 30);
		List(TEXT("What ticks every frame"), TickKinds, 40);
		List(TEXT("Parts by kind"), PartKinds, 30);
		Meshes.ValueSort([](const FKind& A, const FKind& B) { return A.Parts * A.Slots > B.Parts * B.Slots; });
		Out += TEXT("\nMeshes by draw orders (parts x paint slots): parts, slots, copies, triangles each, movable parts, shadow parts, Nanite, name\n");
		int32 i = 0;
		for (const TPair<FString, FKind>& P : Meshes)
		{
			if (i++ >= 400) break;
			Out += FString::Printf(TEXT("%5d %3d %6d %8lld %4d %4d %s %s\n"), P.Value.Parts, P.Value.Slots, P.Value.Copies, P.Value.Tris, P.Value.Moving, P.Value.Shadow, P.Value.bNanite ? TEXT("N") : TEXT("-"), *P.Key);
		}
		const FString File = FPaths::ProjectSavedDir() / TEXT("Census") / Level + TEXT(".txt");
		FFileHelper::SaveStringToFile(Out, *File);
		UE_LOG(LogTemp, Display, TEXT("Census: wrote %s"), *File);
		return File;
	}

	static FAutoConsoleCommandWithWorld Command(TEXT("wb.Census"), TEXT("Counts what this level holds right now and writes Saved/Census/<level>.txt"),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World) { Write(World); }));

	static FDelayedAutoRegisterHelper Later(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		float After = 0.f;
		if (!FParse::Value(FCommandLine::Get(), TEXT("Census="), After)) return;
		static TSet<FString> Done;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([After](float)
		{
			UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			if (!World) for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.WorldType == EWorldType::Game) World = C.World();
			if (!World || World->GetTimeSeconds() < After || Done.Contains(World->GetMapName())) return true;
			Done.Add(World->GetMapName());
			Write(World);
			return true;
		}));
	});
}
