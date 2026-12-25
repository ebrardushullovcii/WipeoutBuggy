#include "RouteFinder.h"
#include "Algo/Reverse.h"
#include "CollisionQueryParams.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"

namespace { constexpr float Nowhere = -1e6f; }

void FRouteFinder::Measure(const UWorld* World, const FVector& Min, const FVector& Max, float WaterLevel, float MaxWater)
{
	Low = FVector2f(Min.X, Min.Y);
	Wide = FMath::Max(FMath::CeilToInt((Max.X - Min.X) / Cell), 1); Tall = FMath::Max(FMath::CeilToInt((Max.Y - Min.Y) / Cell), 1);
	High.Init(Nowhere, Wide * Tall); Risk.Init(0.f, Wide * Tall);
	for (int32 I = 0; I < High.Num(); ++I)
	{
		// The highest of three points, because a single one can fall between the planks of a bridge.
		const FVector M = Middle(I);
		for (const FVector2D O : { FVector2D(0, 0), FVector2D(60, 35), FVector2D(-45, 60) })
		{
			FHitResult Hit;
			if (World->LineTraceSingleByObjectType(Hit, FVector(M.X + O.X, M.Y + O.Y, 12000), FVector(M.X + O.X, M.Y + O.Y, -1500), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(RouteFinder), true)))
				High[I] = FMath::Max(High[I], (float)Hit.ImpactPoint.Z);
		}
		if (High[I] < WaterLevel - MaxWater * 0.7f) High[I] = Nowhere;
	}
	// Stay away from edges and walls where there is room, which also keeps the car in the middle of a bridge.
	for (int32 I = 0; I < High.Num(); ++I)
	{
		const int32 X = I % Wide, Y = I / Wide;
		for (int32 dy = -1; dy <= 1; ++dy) for (int32 dx = -1; dx <= 1; ++dx)
			if (const int32 U = X + dx, V = Y + dy; U >= 0 && V >= 0 && U < Wide && V < Tall && FMath::Abs(High[V * Wide + U] - High[I]) > 330.f) Risk[I] += 0.5f;
	}
}

float FRouteFinder::Step(int32 A, int32 B, float Length) const
{
	if (High[A] == Nowhere || High[B] == Nowhere) return -1.f;
	const float Up = (High[B] - High[A]) / Length;
	if (Up > 0.85f || Up < -1.1f) return -1.f;
	return Length / Cell * (1.f + FMath::Max(Up, 0.f) * 1.5f + Risk[B]);
}

TArray<FVector> FRouteFinder::Find(const FVector& From, const FVector2f& To, const TArray<FVector2f>& Blocked) const
{
	TArray<FVector> Out;
	if (!IsReady()) return Out;
	const int32 NumCells = High.Num();
	const int32 Start = At(FVector2f(From.X, From.Y)), End = At(To);

	struct FOpen { float Total; int32 I; };
	struct FScratch
	{
		TArray<float> Cost;
		TArray<int32> Before;
		TArray<uint32> Seen;
		TArray<uint32> Block;
		TArray<FOpen> Open;
		uint32 Gen = 0;
	};
	thread_local FScratch Scratch;
	if (Scratch.Seen.Num() < NumCells)
	{
		Scratch.Cost.SetNumUninitialized(NumCells);
		Scratch.Before.SetNumUninitialized(NumCells);
		Scratch.Seen.SetNumZeroed(NumCells);
		Scratch.Block.SetNumZeroed(NumCells);
		Scratch.Gen = 0;
	}
	if (++Scratch.Gen == 0)
	{
		FMemory::Memzero(Scratch.Seen.GetData(), Scratch.Seen.Num() * sizeof(uint32));
		FMemory::Memzero(Scratch.Block.GetData(), Scratch.Block.Num() * sizeof(uint32));
		Scratch.Gen = 1;
	}
	const uint32 Gen = Scratch.Gen;
	float* CostPtr = Scratch.Cost.GetData();
	int32* BeforePtr = Scratch.Before.GetData();
	uint32* SeenPtr = Scratch.Seen.GetData();
	uint32* BlockPtr = Scratch.Block.GetData();
	const bool bHasBlocked = Blocked.Num() > 0;
	if (bHasBlocked)
	{
		for (const FVector2f& P : Blocked)
			for (int32 dy = -1; dy <= 1; ++dy)
				for (int32 dx = -1; dx <= 1; ++dx)
					BlockPtr[At(P + FVector2f(dx, dy) * Cell)] = Gen;
	}

	const float GoalX = float(End % Wide), GoalY = float(End / Wide);
	const auto LeftXY = [GoalX, GoalY](int32 X, int32 Y)
	{
		return FVector2f::Distance(FVector2f(float(X), float(Y)), FVector2f(GoalX, GoalY));
	};
	const auto Sooner = [](const FOpen& A, const FOpen& B) { return A.Total < B.Total; };
	TArray<FOpen>& Open = Scratch.Open;
	Open.Reset();
	SeenPtr[Start] = Gen;
	CostPtr[Start] = 0.f;
	BeforePtr[Start] = INDEX_NONE;
	const float StartLeft = LeftXY(Start % Wide, Start / Wide);
	Open.HeapPush({ StartLeft, Start }, Sooner);
	int32 Best = Start; float Near = StartLeft;
	while (Open.Num())
	{
		FOpen N; Open.HeapPop(N, Sooner);
		const int32 X = N.I % Wide, Y = N.I / Wide;
		const float L = LeftXY(X, Y);
		const float CostN = CostPtr[N.I];
		if (N.Total > CostN + L + 0.01f) continue;
		if (L < Near) { Near = L; Best = N.I; }
		if (N.I == End) break;
		const int32 RowN = Y * Wide;
		for (int32 dy = -1; dy <= 1; ++dy)
		{
			const int32 V = Y + dy;
			if (V < 0 || V >= Tall) continue;
			const int32 RowV = V * Wide;
			for (int32 dx = -1; dx <= 1; ++dx)
			{
				const int32 U = X + dx;
				if ((!dx && !dy) || U < 0 || U >= Wide) continue;
				const int32 J = RowV + U;
				float C = Step(N.I, J, dx && dy ? Cell * UE_SQRT_2 : Cell);
				// Around a corner only when both sides of it are free.
				if (C < 0.f || (dx && dy && (Step(N.I, RowN + U, Cell) < 0.f || Step(N.I, RowV + X, Cell) < 0.f))) continue;
				if (bHasBlocked && BlockPtr[J] == Gen) C += 12.f;
				const float NewCost = CostN + C;
				if (SeenPtr[J] != Gen || NewCost < CostPtr[J])
				{
					SeenPtr[J] = Gen;
					CostPtr[J] = NewCost;
					BeforePtr[J] = N.I;
					Open.HeapPush({ NewCost + LeftXY(U, V), J }, Sooner);
				}
			}
		}
	}
	for (int32 I = Best; I != INDEX_NONE; I = BeforePtr[I]) Out.Add(Middle(I));
	Algo::Reverse(Out);
	return Out;
}

bool FRouteFinder::Straight(const FVector& From, const FVector& To) const
{
	const float Length = FVector::Dist2D(From, To);
	int32 Was = At(FVector2f(From.X, From.Y));
	for (float D = Cell * 0.5f; D < Length; D += Cell * 0.5f)
	{
		const FVector P = FMath::Lerp(From, To, D / Length);
		const int32 I = At(FVector2f(P.X, P.Y));
		if (I == Was) continue;
		if (Step(Was, I, Cell) < 0.f || Risk[I] > 1.2f) return false;
		Was = I;
	}
	return true;
}

bool FRouteFinder::Roofed(const FVector& From) const
{
	return IsReady() && High[At(FVector2f(From.X, From.Y))] >= From.Z + 400.f;
}

bool FRouteFinder::Under(const FVector& From, FVector2f& Out) const
{
	if (!Roofed(From)) return false;
	const int32 Here = At(FVector2f(From.X, From.Y)), Reach = 8;
	double Near = MAX_dbl;
	for (int32 dy = -Reach; dy <= Reach; ++dy) for (int32 dx = -Reach; dx <= Reach; ++dx)
	{
		const int32 X = Here % Wide + dx, Y = Here / Wide + dy;
		if (X < 0 || Y < 0 || X >= Wide || Y >= Tall) continue;
		const FVector M = Middle(Y * Wide + X);
		const double D = FVector::DistSquared2D(M, From);
		if (FMath::Abs(M.Z - From.Z) > 250. || D < FMath::Square(450.)) continue; // too close to turn towards it
		if (D < Near) { Near = D; Out = FVector2f(M.X, M.Y); }
	}
	return Near < MAX_dbl;
}
