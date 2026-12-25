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
#include "Materials/MaterialInterface.h"
#include "StaticMeshResources.h"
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
 * With -Census= it also watches five times a second what comes into the camera's view until then, and lists what never did.
 * It only counts. Nothing in the game changes.
 */
namespace Census
{
	struct FKind
	{
		int32 Parts = 0, Moving = 0, Shadow = 0, Slots = 0, Orders = 0, Paints = 0, Levels = 1, Copies = 0;
		int64 Tris = 0;
		bool bNanite = false;
		/** Longest side of a group of copies on the ground, in metres. */
		float Span = 0.f;
	};

	/** The nearest each part came while it was in view, in cm. A group of copies also has which of its copies were. */
	struct FSight { float Nearest = BIG_NUMBER; TBitArray<> Copies; };
	static TMap<TWeakObjectPtr<UPrimitiveComponent>, FSight> Sights;
	static int32 Looks = 0;

	static bool IsSeen(const UPrimitiveComponent& Part) { return Part.IsRegistered() && Part.IsVisible() && Part.GetOwner() && !Part.GetOwner()->IsHidden(); }

	/** Inside a cone of 60 degrees around the view, which is wider than any picture the game shows. Gives the distance to its nearest side, or less than zero. */
	static float InView(const FVector& Eye, const FVector& Ahead, const FVector& At, float Radius)
	{
		const FVector To = At - Eye;
		const float Far = To.Size();
		if (Far > Radius && (To | Ahead) < Far * 0.5f - Radius) return -1.f;
		return FMath::Max(Far - Radius, 0.f);
	}

	/** One look at what is in view right now. */
	static void Look(UWorld* World)
	{
		FVector Eye = FVector::ZeroVector; FRotator Aim;
		const APlayerController* PC = World->GetFirstPlayerController();
		if (!PC) return;
		PC->GetPlayerViewPoint(Eye, Aim);
		const FVector Ahead = Aim.Vector();
		++Looks;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			TInlineComponentArray<UPrimitiveComponent*> Parts(*It);
			for (UPrimitiveComponent* Part : Parts)
			{
				if (!IsSeen(*Part)) continue;
				FSight& Sight = Sights.FindOrAdd(Part);
				const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(Part);
				if (!Many)
				{
					const float Near = InView(Eye, Ahead, Part->Bounds.Origin, Part->Bounds.SphereRadius);
					if (Near >= 0.f) Sight.Nearest = FMath::Min(Sight.Nearest, Near);
					continue;
				}
				const int32 Count = Many->GetInstanceCount();
				const float Radius = Many->GetStaticMesh() ? Many->GetStaticMesh()->GetBounds().SphereRadius : 100.f;
				if (Sight.Copies.Num() != Count) Sight.Copies.Init(false, Count);
				for (int32 Copy = 0; Copy < Count; ++Copy)
				{
					FTransform Place;
					Many->GetInstanceTransform(Copy, Place, true);
					const float Near = InView(Eye, Ahead, Place.GetLocation(), Radius * Place.GetMaximumAxisScale());
					if (Near < 0.f) continue;
					Sight.Nearest = FMath::Min(Sight.Nearest, Near);
					Sight.Copies[Copy] = true;
				}
			}
		}
	}

	FString Write(UWorld* World)
	{
		if (!World) return FString();
		FVector Eye = FVector::ZeroVector; FRotator Aim;
		if (const APlayerController* PC = World->GetFirstPlayerController()) PC->GetPlayerViewPoint(Eye, Aim);
		const FVector Ahead = Aim.Vector();

		TMap<FString, int32> ActorKinds, TickKinds, PartKinds, HiddenBusy, Doubles, Unseen, FarOff;
		TMap<FString, FKind> Meshes;
		TMap<FString, FString> Spots;
		int32 Actors = 0, ActorTicks = 0, PartTicks = 0, Parts = 0, Prims = 0, Seen = 0, Moving = 0, MovingSeen = 0, Skinned = 0, Bodies = 0, Simulated = 0, Hits = 0, Overlaps = 0;
		int32 Slots = 0, Orders = 0, OrdersPlain = 0, OrdersMoving = 0, ShadowOrders = 0, Repeats = 0, Groups = 0, Copies = 0, InFront = 0, OrdersInFront = 0, NearOrders = 0;
		int32 UnseenParts = 0, UnseenOrders = 0, UnseenCopies = 0;
		int64 Tris = 0, TrisMoving = 0, UnseenTris = 0;
		const auto Spot = [&Spots, &Doubles](const FString& Name, const FTransform& Where)
		{
			const FVector At = Where.GetLocation(); const FRotator Turn = Where.Rotator();
			const FString Key = FString::Printf(TEXT("%s %d %d %d %d %d %d"), *Name, FMath::RoundToInt32(At.X), FMath::RoundToInt32(At.Y), FMath::RoundToInt32(At.Z),
				FMath::RoundToInt32(Turn.Pitch), FMath::RoundToInt32(Turn.Yaw), FMath::RoundToInt32(Where.GetScale3D().X * 100));
			if (Spots.Contains(Key)) Doubles.FindOrAdd(Name)++; else Spots.Add(Key, Name);
		};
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
				const bool bTicks = C->PrimaryComponentTick.IsTickFunctionRegistered() && C->PrimaryComponentTick.IsTickFunctionEnabled();
				if (bTicks) { ++PartTicks; TickKinds.FindOrAdd(C->GetClass()->GetName() + TEXT(" (part)"))++; }
				UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C);
				if (!P) continue;
				++Prims;
				if (P->IsCollisionEnabled()) { ++Bodies; if (P->IsSimulatingPhysics()) ++Simulated; if (P->BodyInstance.bNotifyRigidBodyCollision) ++Hits; }
				if (P->GetGenerateOverlapEvents()) ++Overlaps;
				const bool bSeen = IsSeen(*P);
				const bool bMoves = P->Mobility == EComponentMobility::Movable;
				if (!bSeen)
				{
					// Hidden, and still thinking every frame.
					if (bTicks) HiddenBusy.FindOrAdd(C->GetClass()->GetName() + TEXT(" of ") + A->GetClass()->GetName())++;
					continue;
				}
				++Seen;
				if (bMoves) ++Moving;
				const bool bFront = ((P->Bounds.Origin - Eye) | Ahead) > -P->Bounds.SphereRadius;
				const bool bNear = FVector::DistSquared(P->Bounds.Origin, Eye) < FMath::Square(15000.0 + P->Bounds.SphereRadius);
				if (bFront) ++InFront;
				const FSight* Sight = Looks ? Sights.Find(P) : nullptr;
				if (USkeletalMeshComponent* Sk = Cast<USkeletalMeshComponent>(P))
				{
					++Skinned;
					const int32 N = Sk->GetNumMaterials();
					Slots += N; Orders += N; OrdersPlain += N; if (bMoves) OrdersMoving += N; if (Sk->CastShadow) ShadowOrders += N; if (bFront) OrdersInFront += N; if (bFront && bNear) NearOrders += N;
					FKind& K = Meshes.FindOrAdd(TEXT("skinned ") + GetNameSafe(Sk->GetSkeletalMeshAsset()));
					++K.Parts; K.Slots = K.Orders = K.Paints = N; if (bMoves) ++K.Moving; if (Sk->CastShadow) ++K.Shadow;
					continue;
				}
				UStaticMeshComponent* S = Cast<UStaticMeshComponent>(P);
				UStaticMesh* M = S ? S->GetStaticMesh() : nullptr;
				if (!M || !M->GetRenderData() || M->GetRenderData()->LODResources.IsEmpty()) continue;
				const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(S);
				const int32 Count = Many ? Many->GetInstanceCount() : 1;
				if (Many && !Count) continue;
				// What is drawn at full detail: one order for each section. Sections that wear the same paint could be one.
				TSet<const UMaterialInterface*> Worn;
				const FStaticMeshSectionArray& Sections = M->GetRenderData()->LODResources[0].Sections;
				for (const FStaticMeshSection& Section : Sections) Worn.Add(S->GetMaterial(Section.MaterialIndex));
				const int32 N = Sections.Num();
				const int64 T = M->GetNumTriangles(0);
				const bool bNanite = M->HasValidNaniteData();
				if (Many) { ++Groups; Copies += Count; }
				Slots += M->GetStaticMaterials().Num();
				Orders += N; Repeats += N - Worn.Num();
				if (!bNanite) OrdersPlain += N;
				if (bMoves) { OrdersMoving += N; TrisMoving += T * Count; if (bFront) ++MovingSeen; }
				if (S->CastShadow) ShadowOrders += N;
				if (bFront) OrdersInFront += N;
				if (bFront && bNear) NearOrders += N;
				Tris += T * Count;
				FKind& K = Meshes.FindOrAdd(M->GetName());
				++K.Parts; K.Slots = M->GetStaticMaterials().Num(); K.Orders = N; K.Paints = Worn.Num(); K.Levels = M->GetNumLODs(); K.Copies += Count; K.Tris = T; K.bNanite = bNanite;
				if (bMoves) ++K.Moving;
				if (S->CastShadow) ++K.Shadow;
				// Twice on the same spot.
				if (!Many) Spot(M->GetName(), S->GetComponentTransform());
				else
				{
					// Bounds of a group can be empty when nothing is drawn, so its copies say how wide it is.
					FBox Wide(ForceInit);
					for (int32 Copy = 0; Copy < Count; ++Copy) { FTransform Place; Many->GetInstanceTransform(Copy, Place, true); Spot(M->GetName(), Place); Wide += Place.GetLocation(); }
					K.Span = FMath::Max(K.Span, float(FMath::Max(Wide.GetSize().X, Wide.GetSize().Y) / 100.0));
				}
				if (!Sight) continue;
				// Never in view on the way here, or only from far away.
				const int32 Missed = Many ? Sight->Copies.Num() - Sight->Copies.CountSetBits() : Sight->Nearest >= BIG_NUMBER ? 1 : 0;
				if (Missed)
				{
					Unseen.FindOrAdd(M->GetName()) += Missed;
					UnseenTris += T * Missed;
					if (Many) UnseenCopies += Missed;
					if (!Many || Missed == Count) { ++UnseenParts; UnseenOrders += N; }
				}
				else if (Sight->Nearest > 30000.f) FarOff.FindOrAdd(FString::Printf(TEXT("%s, nearest %d m, %lld triangles"), *M->GetName(), FMath::RoundToInt32(Sight->Nearest / 100.f), T * Count))++;
			}
		}
		FString Out;
		const FString Level = World->GetMapName().Replace(*World->StreamingLevelsPrefix, TEXT(""));
		Out += FString::Printf(TEXT("Census of %s at %.1f s\n"), *Level, World->GetTimeSeconds());
		Out += FString::Printf(TEXT("actors %d, of which tick %d\nparts %d, of which tick %d\n"), Actors, ActorTicks, Parts, PartTicks);
		Out += FString::Printf(TEXT("drawable parts %d, seen %d, in front of the camera %d\nmovable and seen %d (in front %d), skinned %d\n"), Prims, Seen, InFront, Moving, MovingSeen, Skinned);
		Out += FString::Printf(TEXT("draw orders of seen parts at full detail %d (one for each section, per pass), not Nanite %d, movable %d, casting shadow %d, in front %d, in front within 150 m %d\n"),
			Orders, OrdersPlain, OrdersMoving, ShadowOrders, OrdersInFront, NearOrders);
		Out += FString::Printf(TEXT("paint slots %d, orders that repeat a paint of the same model %d\n"), Slots, Repeats);
		Out += FString::Printf(TEXT("groups of copies %d with %d copies\ntriangles at full detail %lld, movable %lld\n"), Groups, Copies, Tris, TrisMoving);
		Out += FString::Printf(TEXT("bodies with collision %d, simulated %d, reporting hits %d, parts that report overlaps %d\n"), Bodies, Simulated, Hits, Overlaps);
		if (Looks) Out += FString::Printf(TEXT("never in view in %d looks: %d whole parts with %d draw orders, %d copies in groups, %lld triangles\n"), Looks, UnseenParts, UnseenOrders, UnseenCopies, UnseenTris);
		const auto List = [&Out](const TCHAR* Title, TMap<FString, int32>& Map, int32 Most)
		{
			if (Map.IsEmpty()) return;
			Map.ValueSort([](int32 A, int32 B) { return A > B; });
			Out += FString::Printf(TEXT("\n%s\n"), Title);
			int32 i = 0;
			for (const TPair<FString, int32>& P : Map) { if (i++ >= Most) break; Out += FString::Printf(TEXT("%6d  %s\n"), P.Value, *P.Key); }
		};
		List(TEXT("Actors by kind"), ActorKinds, 30);
		List(TEXT("What ticks every frame"), TickKinds, 40);
		List(TEXT("Hidden and still ticking"), HiddenBusy, 40);
		List(TEXT("Parts by kind"), PartKinds, 30);
		List(TEXT("Twice on the same spot: how many too many, model"), Doubles, 60);
		List(TEXT("Never in view on the way here: parts or copies, model"), Unseen, 200);
		List(TEXT("In view, but never nearer than 300 m"), FarOff, 100);
		Meshes.ValueSort([](const FKind& A, const FKind& B) { return A.Parts * A.Orders > B.Parts * B.Orders; });
		Out += TEXT("\nModels by draw orders: parts, orders each, different paints, paint slots, lighter versions, copies, triangles each, movable parts, shadow parts, Nanite, widest group in m, name\n");
		int32 i = 0;
		for (const TPair<FString, FKind>& P : Meshes)
		{
			if (i++ >= 400) break;
			Out += FString::Printf(TEXT("%5d %3d %3d %3d %2d %6d %8lld %4d %4d %s %5d %s\n"), P.Value.Parts, P.Value.Orders, P.Value.Paints, P.Value.Slots, P.Value.Levels - 1, P.Value.Copies, P.Value.Tris,
				P.Value.Moving, P.Value.Shadow, P.Value.bNanite ? TEXT("N") : TEXT("-"), FMath::RoundToInt32(P.Value.Span), *P.Key);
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
		static float NextLook = 0.f;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([After](float)
		{
			UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			if (!World && GEngine) for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.WorldType == EWorldType::Game) World = C.World();
			if (!World || Done.Contains(World->GetMapName())) return true;
			if (World->GetTimeSeconds() < NextLook - 1.f) { NextLook = 0.f; Sights.Reset(); Looks = 0; } // a new level
			if (World->GetTimeSeconds() >= NextLook) { NextLook = World->GetTimeSeconds() + 0.2f; Look(World); }
			if (World->GetTimeSeconds() < After) return true;
			Done.Add(World->GetMapName());
			Write(World);
			return true;
		}));
	});
}
