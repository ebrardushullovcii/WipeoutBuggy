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
	const int32 Start = At(FVector2f(From.X, From.Y)), End = At(To);
	TMap<int32, float> Extra;
	for (const FVector2f& P : Blocked) for (int32 dy = -1; dy <= 1; ++dy) for (int32 dx = -1; dx <= 1; ++dx) Extra.Add(At(P + FVector2f(dx, dy) * Cell), 12.f);
	const FVector2f Goal(End % Wide, End / Wide);
	const auto Left = [&](int32 I) { return FVector2f::Distance(FVector2f(I % Wide, I / Wide), Goal); };
	TArray<float> Cost; Cost.Init(MAX_flt, High.Num());
	TArray<int32> Before; Before.Init(INDEX_NONE, High.Num());
	struct FOpen { float Total; int32 I; };
	const auto Sooner = [](const FOpen& A, const FOpen& B) { return A.Total < B.Total; };
	TArray<FOpen> Open;
	Cost[Start] = 0.f; Open.HeapPush({ Left(Start), Start }, Sooner);
	int32 Best = Start; float Near = Left(Start);
	while (Open.Num())
	{
		FOpen N; Open.HeapPop(N, Sooner);
		if (N.Total > Cost[N.I] + Left(N.I) + 0.01f) continue;
		if (const float L = Left(N.I); L < Near) { Near = L; Best = N.I; }
		if (N.I == End) break;
		const int32 X = N.I % Wide, Y = N.I / Wide;
		for (int32 dy = -1; dy <= 1; ++dy) for (int32 dx = -1; dx <= 1; ++dx)
		{
			const int32 U = X + dx, V = Y + dy;
			if ((!dx && !dy) || U < 0 || V < 0 || U >= Wide || V >= Tall) continue;
			const int32 J = V * Wide + U;
			float C = Step(N.I, J, dx && dy ? Cell * UE_SQRT_2 : Cell);
			// Around a corner only when both sides of it are free.
			if (C < 0.f || (dx && dy && (Step(N.I, Y * Wide + U, Cell) < 0.f || Step(N.I, V * Wide + X, Cell) < 0.f))) continue;
			if (const float* E = Extra.Find(J)) C += *E;
			if (Cost[N.I] + C < Cost[J]) { Cost[J] = Cost[N.I] + C; Before[J] = N.I; Open.HeapPush({ Cost[J] + Left(J), J }, Sooner); }
		}
	}
	for (int32 I = Best; I != INDEX_NONE; I = Before[I]) Out.Add(Middle(I));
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
