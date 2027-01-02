// Nothing without collision fills the picture in a race. See LensClear.h.
#include "LensClear.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "RaceGameMode.h"
#include "TunePanel.h"

namespace LensClearLocal
{
	constexpr double Cell = 1000.;
	/** So close to the lens is too close, in cm. And it looks so far ahead, in seconds, or a fast camera is through before anything happens. */
	constexpr double Most = 300., Ahead = 0.1;
	/** What's lower than this can't fill the picture, and what's bigger is a building, in cm. */
	constexpr double Low = 90., Big = 1500.;

	struct FThing { TWeakObjectPtr<UInstancedStaticMeshComponent> Of; int32 Index = 0; FTransform At; FBox Box; bool bGone = false; };
	static TWeakObjectPtr<UWorld> Where;
	static TArray<FThing> Things;
	static TMap<FIntPoint, TArray<int32>> Cells;
	static TArray<int32> Gone;
	static int32 Told = 0;

	static FIntPoint CellOf(double X, double Y) { return FIntPoint(FMath::FloorToInt32(X / Cell), FMath::FloorToInt32(Y / Cell)); }

	static void Gather(UWorld* World)
	{
		Where = World; Things.Reset(); Cells.Reset(); Gone.Reset(); Told = 0;
		for (TActorIterator<AArtInstances> It(World); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* C : All)
			{
				const UStaticMesh* Mesh = C->GetStaticMesh();
				// The camera keeps away from everything it can bump into by itself.
				if (!Mesh || !C->IsVisible() || (C->GetCollisionEnabled() != ECollisionEnabled::NoCollision && C->GetCollisionResponseToChannel(ECC_Camera) == ECR_Block)) continue;
				const FBox Box = Mesh->GetBoundingBox();
				for (int32 i = 0; i < C->GetInstanceCount(); ++i)
				{
					FThing T; T.Of = C; T.Index = i; T.Box = Box;
					if (!C->GetInstanceTransform(i, T.At, true)) continue;
					const FBox In = Box.TransformBy(T.At);
					if (In.GetSize().Z < Low || In.GetSize().GetMax() > Big) continue;
					const int32 Mine = Things.Add(T);
					const FIntPoint A = CellOf(In.Min.X - Most, In.Min.Y - Most), B = CellOf(In.Max.X + Most, In.Max.Y + Most);
					for (int32 X = A.X; X <= B.X; ++X) for (int32 Y = A.Y; Y <= B.Y; ++Y) Cells.FindOrAdd(FIntPoint(X, Y)).Add(Mine);
				}
			}
		}
		UE_LOG(LogTemp, Display, TEXT("LensClear: %d flags, plants and other things the camera could fly into"), Things.Num());
	}

	static bool Touches(const FThing& T, const FVector& From, const FVector& To, double Room)
	{
		// In its own directions, so a flag is as thin as it is. How big it's drawn counts for the room around it.
		const FVector Size = T.At.GetScale3D().GetAbs().ComponentMax(FVector(0.001)), A = T.At.InverseTransformPosition(From), Way = T.At.InverseTransformPosition(To) - A;
		double In = 0., Out = 1.;
		for (int32 i = 0; i < 3; ++i)
		{
			const double Low_ = T.Box.Min[i] - Room / Size[i], High = T.Box.Max[i] + Room / Size[i];
			if (FMath::Abs(Way[i]) < 1e-6) { if (A[i] < Low_ || A[i] > High) return false; continue; }
			double T0 = (Low_ - A[i]) / Way[i], T1 = (High - A[i]) / Way[i];
			if (T0 > T1) Swap(T0, T1);
			In = FMath::Max(In, T0); Out = FMath::Min(Out, T1);
			if (In > Out) return false;
		}
		return true;
	}

	static bool Draw(FThing& T, bool bShown)
	{
		UInstancedStaticMeshComponent* C = T.Of.Get();
		if (!C || T.Index >= C->GetInstanceCount()) return false;
		FTransform To = T.At;
		if (!bShown) To.SetScale3D(To.GetScale3D() * 0.001);
		T.bGone = !bShown;
		return C->UpdateInstanceTransform(T.Index, To, true, FInstancePool::bRebuild, true);
	}
}

void FLensClear::Look(UWorld* World, const FVector& Lens, const FVector& Moves)
{
	using namespace LensClearLocal;
	if (!World) return;
	if (Where.Get() != World) { if (!bOn) return; Gather(World); }
	const FVector To = Lens + Moves * Ahead;
	for (int32 i = Gone.Num() - 1; i >= 0; --i)
		if (FThing& T = Things[Gone[i]]; !bOn || !Touches(T, Lens, To, Near * 1.6)) { Draw(T, true); Gone.RemoveAtSwap(i); }
	if (!bOn) return;
	const TArray<int32>* Here[2] = { Cells.Find(CellOf(Lens.X, Lens.Y)), Cells.Find(CellOf(To.X, To.Y)) };
	if (Here[1] == Here[0]) Here[1] = nullptr;
	for (const TArray<int32>* L : Here) if (L) for (const int32 k : *L)
	{
		FThing& T = Things[k];
		if (T.bGone || !Touches(T, Lens, To, Near) || !Draw(T, false)) continue;
		Gone.Add(k);
		if (++Told <= 40) UE_LOG(LogTemp, Display, TEXT("LensClear: the camera flew through %s at %.0f, %.0f"), *GetNameSafe(T.Of->GetStaticMesh()), T.At.GetLocation().X * .01, -T.At.GetLocation().Y * .01);
	}
}

void FLensClear::GiveBack()
{
	using namespace LensClearLocal;
	for (const int32 i : Gone) Draw(Things[i], true);
	Gone.Reset();
}

static FTunePageMaker LensClearLine(TEXT("Race feel"), 39, [](FTunePage& P, UTunePanel& Panel)
{
	P.Switch(TEXT("Flags and plants the camera would fly into aren't drawn until it's past"), "RaceLensClear", [] { return FLensClear::bOn; }, [](bool b) { FLensClear::bOn = b; }).Starts(1).EveryCar();
}, [](UWorld* W) { return W && W->GetAuthGameMode<ARaceGameMode>() != nullptr; });
