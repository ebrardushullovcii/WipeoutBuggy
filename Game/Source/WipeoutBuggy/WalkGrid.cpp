#include "WalkGrid.h"
#include "GameData.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	constexpr float Wade = 90.f; // they walk through water up to their hips
	constexpr float Ring = 80.f; // metres from the tank to the gates
	const FIntPoint Steps8[8] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } };
}

// ---------------------------------------------------------------- one layer of squares

int32 FWalkGrid::FLayer::Of(const FVector2f& At) const
{
	const int32 X = FMath::FloorToInt((At.X - X0) / Cell), Y = FMath::FloorToInt((-At.Y - Y0) / Cell);
	return X < 0 || Y < 0 || X >= W || Y >= H ? INDEX_NONE : Y * W + X;
}

FVector2f FWalkGrid::FLayer::Middle(int32 i) const { return FVector2f(X0 + (i % W + 0.5f) * Cell, -(Y0 + (i / W + 0.5f) * Cell)); }

template <class F> void FWalkGrid::FLayer::Around(int32 i, F&& Do) const
{
	const int32 X = i % W, Y = i / W;
	for (const FIntPoint& D : Steps8)
	{
		const int32 A = X + D.X, B = Y + D.Y;
		if (A < 0 || B < 0 || A >= W || B >= H) continue;
		const int32 j = B * W + A;
		const bool bSlant = D.X && D.Y;
		const float Long = bSlant ? Cell * UE_SQRT_2 : Cell;
		if (!Linked(i, j, Long) || (bSlant && (!Linked(i, Y * W + A, Cell) || !Linked(i, B * W + X, Cell)))) continue;
		Do(j, D, Long);
	}
}

TArray<uint16> FWalkGrid::FLayer::Spread(const TArray<int32>& Seeds) const
{
	const int32 N = W * H;
	TArray<uint16> Far;
	Far.Init(None, N);
	if (N <= 0 || Seeds.IsEmpty()) return Far;

	// Distances are whole numbers and steps are short, so a ring of buckets does the job of a sorted list. Steep ground counts as longer.
	constexpr int32 Many = 256;
	static_assert((Many & (Many - 1)) == 0, "Many must be a power of two");
	constexpr int32 Mask = Many - 1;
	thread_local TArray<int32> Buckets[Many];
	for (TArray<int32>& B : Buckets) B.Reset();

	const float Long0 = Cell;
	const float Long1 = Cell * UE_SQRT_2;
	const int32 MaxDz0 = FMath::FloorToInt(FMath::Max(0.84f * Long0, 35.f));
	const int32 MaxDz1 = FMath::FloorToInt(FMath::Max(0.84f * Long1, 35.f));
	TArray<uint16, TInlineAllocator<512>> Step0, Step1;
	Step0.SetNumUninitialized(MaxDz0 + 1);
	Step1.SetNumUninitialized(MaxDz1 + 1);
	for (int32 dz = 0; dz <= MaxDz0; ++dz)
		Step0[dz] = (uint16)FMath::Max(FMath::RoundToInt(Long0 * 0.1f * (1.f + 0.8f * (float)dz / Long0)), 1);
	for (int32 dz = 0; dz <= MaxDz1; ++dz)
		Step1[dz] = (uint16)FMath::Max(FMath::RoundToInt(Long1 * 0.1f * (1.f + 0.8f * (float)dz / Long1)), 1);
	const uint16* Step0Ptr = Step0.GetData();
	const uint16* Step1Ptr = Step1.GetData();
	const int32 MinStep0 = Step0Ptr[0];
	const int32 MinStep1 = Step1Ptr[0];

	const int16* ZPtr = Z.GetData();
	const uint8* DryPtr = Dry.GetData();
	uint16* FarPtr = Far.GetData();

	int32 Waiting = Seeds.Num();
	for (const int32 s : Seeds) { FarPtr[s] = 0; Buckets[0].Add(s); }

	const int32 WMinus1 = W - 1;
	const int32 HMinus1 = H - 1;
	for (int32 d = 0; Waiting > 0 && d < None; ++d)
	{
		TArray<int32>& Here = Buckets[d & Mask];
		const int32 Count = Here.Num();
		const int32* HerePtr = Here.GetData();
		const int32 Cut0 = d + MinStep0;
		const int32 Cut1 = d + MinStep1;
		for (int32 k = 0; k < Count; ++k)
		{
			const int32 i = HerePtr[k];
			--Waiting;
			if (FarPtr[i] != d || !DryPtr[i]) continue;
			const int32 Zi = ZPtr[i];
			const int32 Y = i / W;
			const int32 X = i - Y * W;

			// Evaluate the 4 orthogonal neighbors once and reuse their link booleans for the 4 diagonals.
			const auto TryOrth = [&](int32 j) -> bool
			{
				if (!DryPtr[j]) return false;
				const int32 Dz = FMath::Abs(Zi - (int32)ZPtr[j]);
				if (Dz > MaxDz0) return false;
				if (FarPtr[j] > Cut0)
				{
					const int32 To = d + Step0Ptr[Dz];
					if (To < FarPtr[j] && To < None) { FarPtr[j] = (uint16)To; Buckets[To & Mask].Add(j); ++Waiting; }
				}
				return true;
			};
			const auto TryDiag = [&](int32 j)
			{
				if (FarPtr[j] <= Cut1 || !DryPtr[j]) return;
				const int32 Dz = FMath::Abs(Zi - (int32)ZPtr[j]);
				if (Dz > MaxDz1) return;
				const int32 To = d + Step1Ptr[Dz];
				if (To < FarPtr[j] && To < None) { FarPtr[j] = (uint16)To; Buckets[To & Mask].Add(j); ++Waiting; }
			};

			if (X > 0 && X < WMinus1 && Y > 0 && Y < HMinus1)
			{
				const bool bXp = TryOrth(i + 1);
				const bool bXm = TryOrth(i - 1);
				const bool bYp = TryOrth(i + W);
				const bool bYm = TryOrth(i - W);
				if (bXp && bYp) TryDiag(i + W + 1);
				if (bXp && bYm) TryDiag(i - W + 1);
				if (bXm && bYp) TryDiag(i + W - 1);
				if (bXm && bYm) TryDiag(i - W - 1);
			}
			else
			{
				const bool bXp = X < WMinus1 && TryOrth(i + 1);
				const bool bXm = X > 0 && TryOrth(i - 1);
				const bool bYp = Y < HMinus1 && TryOrth(i + W);
				const bool bYm = Y > 0 && TryOrth(i - W);
				if (bXp && bYp) TryDiag(i + W + 1);
				if (bXp && bYm) TryDiag(i - W + 1);
				if (bXm && bYp) TryDiag(i + W - 1);
				if (bXm && bYm) TryDiag(i - W - 1);
			}
		}
		Here.Reset();
	}
	return Far;
}

FVector2f FWalkGrid::FLayer::Down(const TArray<uint16>& Far, const FVector2f& At) const
{
	const int32 i = Of(At);
	if (i == INDEX_NONE || Far[i] == None) return FVector2f::ZeroVector;
	FVector2f Sum = FVector2f::ZeroVector;
	Around(i, [&](int32 j, const FIntPoint& D, float Long)
	{
		if (Far[j] >= Far[i]) return;
		const float Long1 = Long / Cell, G = FMath::Square((Far[i] - Far[j]) / Long1);
		Sum += FVector2f(D.X, -D.Y) / Long1 * G;
	});
	return Sum.IsNearlyZero() ? Lowest(Far, At) : Sum.GetSafeNormal();
}

FVector2f FWalkGrid::FLayer::Lowest(const TArray<uint16>& Far, const FVector2f& At) const
{
	const int32 i = Of(At);
	if (i == INDEX_NONE) return FVector2f::ZeroVector;
	int32 Best = INDEX_NONE;
	uint16 Least = Far[i];
	Around(i, [&](int32 j, const FIntPoint&, float) { if (Far[j] < Least) { Least = Far[j]; Best = j; } });
	// Quantizing heights to whole centimetres in ground-*.bin.gz can nudge a steep link just past 0.84 * Long.
	if (Best == INDEX_NONE && Far[i] != None)
	{
		const int32 X = i % W, Y = i / W;
		for (const FIntPoint& D : Steps8)
		{
			const int32 A = X + D.X, B = Y + D.Y;
			if (A < 0 || B < 0 || A >= W || B >= H) continue;
			const int32 j = B * W + A;
			const bool bSlant = D.X && D.Y;
			if (!Dry[j] || (bSlant && (!Dry[Y * W + A] || !Dry[B * W + X]))) continue;
			const float Long = bSlant ? Cell * UE_SQRT_2 : Cell;
			if (FMath::Abs(Z[i] - Z[j]) <= FMath::Max(0.84f * Long, 35.f) + 2.f && Far[j] < Least) { Least = Far[j]; Best = j; }
		}
	}
	return Best == INDEX_NONE ? FVector2f::ZeroVector : (Middle(Best) - At).GetSafeNormal();
}

// ---------------------------------------------------------------- the map's file

bool FWalkGrid::Load(FName Map, const FVector2f& InTank)
{
	// A second grid can replace the runway in mid-round. Keep the live one
	// until the replacement has been read and validated, including its cell size.
	const FString File = FGameData::Folder() / FString::Printf(TEXT("ground-%s.bin.gz"), *Map.ToString().ToLower());
	TArray<uint8> Packed, Raw;
	if (!FFileHelper::LoadFileToArray(Packed, *File) || Packed.Num() < 18) { UE_LOG(LogTemp, Warning, TEXT("Walking grid: %s is missing, everybody stays on the roads"), *File); return false; }
	// A gzip file ends with its unpacked size.
	int32 Size = 0;
	FMemory::Memcpy(&Size, Packed.GetData() + Packed.Num() - 4, 4);
	const auto Bad = [&](const TCHAR* Why) { UE_LOG(LogTemp, Error, TEXT("Walking grid: %s %s"), *File, Why); return false; };
	if (Size < 32 || Size > 256 * 1024 * 1024) return Bad(TEXT("has a strange size"));
	Raw.SetNumUninitialized(Size);
	if (!FCompression::UncompressMemory(NAME_Gzip, Raw.GetData(), Size, Packed.GetData(), Packed.Num())) return Bad(TEXT("can't be unpacked"));
	int32 Head[7];
	FMemory::Memcpy(Head, Raw.GetData() + 4, sizeof(Head));
	if (FMemory::Memcmp(Raw.GetData(), "WBGR", 4) != 0 || Head[0] != 1) return Bad(TEXT("isn't a file this version can read"));
	const int64 Cells = (int64)Head[1] * Head[2];
	if (Head[1] < 3 || Head[2] < 3 || Head[3] <= 0 || Head[6] < 1 || Cells > Size / 3 || 32 + Cells * 3 + Head[6] * (8 + Cells * 2) != Size) return Bad(TEXT("has invalid dimensions or is cut short"));
	Wait();
	Fine = FLayer(); Solid.Reset(); Stages.Reset(); Ways.Reset(); Work = {}; Now = INDEX_NONE; Farthest = 0.f;
	Tank = InTank;
	Fine.W = Head[1]; Fine.H = Head[2]; Fine.Cell = Head[3]; Fine.X0 = Head[4]; Fine.Y0 = Head[5];
	const uint8* At = Raw.GetData() + 32;
	Fine.Z.SetNumUninitialized(Cells); FMemory::Memcpy(Fine.Z.GetData(), At, Cells * 2); At += Cells * 2;
	Solid.SetNumUninitialized(Cells); FMemory::Memcpy(Solid.GetData(), At, Cells); At += Cells;
	for (int32 s = 0; s < Head[6]; ++s)
	{
		FStage& S = Stages.AddDefaulted_GetRef();
		int32 Two[2];
		FMemory::Memcpy(Two, At, 8); At += 8;
		S.FromWave = Two[0]; S.Water = Two[1];
		S.Far.SetNumUninitialized(Cells); FMemory::Memcpy(S.Far.GetData(), At, Cells * 2); At += Cells * 2;
	}
	UseWave(1);
	return true;
}

void FWalkGrid::SwapWith(FWalkGrid& Other)
{
	Swap(Fine, Other.Fine);
	Swap(Solid, Other.Solid);
	Swap(Stages, Other.Stages);
	Swap(Now, Other.Now);
	Swap(Tank, Other.Tank);
	Swap(Farthest, Other.Farthest);
	Swap(Ways, Other.Ways);
	Swap(Work, Other.Work);
}

void FWalkGrid::Dry(int32 Stage)
{
	const TArray<uint16>& Far = Stages[Stage].Far;
	const float Level = Stages[Stage].Water - Wade;
	Fine.Dry.SetNumUninitialized(Fine.Z.Num());
	uint16 Most = 0;
	int32 Open = 0;
	for (int32 i = 0; i < Fine.Z.Num(); ++i)
	{
		// Around the tank there's a way although the tank itself is solid.
		Fine.Dry[i] = Far[i] != None && (Far[i] == 0 || (!Solid[i] && Fine.Z[i] >= Level - 1.f));
		if (Far[i] != None) { Most = FMath::Max(Most, Far[i]); ++Open; }
	}
	Farthest = Most * 0.1f;
	UE_LOG(LogTemp, Display, TEXT("Walking grid: %d x %d squares, %.0f%% can be walked on, the longest way is %.0f m"), Fine.W, Fine.H, 100.f * Open / Fine.Z.Num(), Farthest);
}

void FWalkGrid::UseWave(int32 Wave)
{
	int32 Want = 0;
	for (int32 s = 0; s < Stages.Num(); ++s) if (Stages[s].FromWave <= Wave) Want = s;
	if (!Stages.Num() || Want == Now) return;
	Wait();
	Now = Want;
	Dry(Now);
	// The thread works on its own copy. Until it's done, everybody keeps using the ways from before.
	Work = UE::Tasks::Launch(TEXT("Ways to the gates"), [From = Fine, To = Tank] { return FindWays(From, To); });
}

void FWalkGrid::Update()
{
	if (!Work.IsValid() || !Work.IsCompleted()) return;
	Ways = Work.GetResult();
	Work = {};
}

TSharedPtr<FWalkGrid::FWays> FWalkGrid::FindWays(const FLayer& From, const FVector2f& Tank)
{
	const double Began = FPlatformTime::Seconds();
	const TSharedPtr<FWays> Out = MakeShared<FWays>();
	// Squares of two metres are plenty for a direction, and four times as quick.
	FLayer& R = Out->Rough;
	R.W = From.W / 2; R.H = From.H / 2; R.Cell = From.Cell * 2.f; R.X0 = From.X0; R.Y0 = From.Y0;
	R.Z.SetNumZeroed(R.W * R.H); R.Dry.SetNumZeroed(R.W * R.H);
	for (int32 y = 0; y < R.H; ++y) for (int32 x = 0; x < R.W; ++x)
	{
		int32 Many = 0, High = 0;
		for (int32 k = 0; k < 4; ++k) if (const int32 i = (y * 2 + k / 2) * From.W + x * 2 + k % 2; From.Dry[i]) { ++Many; High += From.Z[i]; }
		R.Dry[y * R.W + x] = Many >= 2;
		if (Many) R.Z[y * R.W + x] = High / Many;
	}
	// Only ground that is connected to the tank counts.
	TArray<int32> Middle;
	for (int32 i = 0; i < R.Dry.Num(); ++i) if (R.Dry[i] && FVector2f::Distance(R.Middle(i), Tank) < 1200.f) Middle.Add(i);
	const TArray<uint16> Far = R.Spread(Middle);
	for (int32 g = 0; g < Gates; ++g)
	{
		const float A = (g + 0.5f) / Gates * UE_TWO_PI;
		const FVector2f Want = Tank + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring * 100.f;
		int32 Best = INDEX_NONE;
		float Least = TNumericLimits<float>::Max();
		// The nearest reachable centre is usually right at the gate. Expand in
		// squares until even the nearest edge of the next ring is farther away.
		// Resolve equal distances in row order, just like scanning the whole map.
		const int32 X = FMath::Clamp(FMath::FloorToInt((Want.X - R.X0) / R.Cell), 0, R.W - 1);
		const int32 Y = FMath::Clamp(FMath::FloorToInt((-Want.Y - R.Y0) / R.Cell), 0, R.H - 1);
		const auto Try = [&](int32 x, int32 y)
		{
			const int32 i = y * R.W + x;
			if (Far[i] == None) return;
			const float D = FVector2f::DistSquared(R.Middle(i), Want);
			if (D < Least || (D == Least && i < Best)) { Least = D; Best = i; }
		};
		for (int32 r = 0; r < FMath::Max(R.W, R.H); ++r)
		{
			if (r > 1 && Least < FMath::Square((r - 1) * R.Cell)) break;
			const int32 Lo = FMath::Max(X - r, 0), Hi = FMath::Min(X + r, R.W - 1);
			for (int32 x = Lo; x <= Hi; ++x)
			{
				if (Y >= r) Try(x, Y - r);
				if (r && Y + r < R.H) Try(x, Y + r);
			}
			for (int32 y = FMath::Max(Y - r + 1, 0); y <= FMath::Min(Y + r - 1, R.H - 1); ++y)
			{
				if (X >= r) Try(X - r, y);
				if (X + r < R.W) Try(X + r, y);
			}
		}
		if (Best == INDEX_NONE) return nullptr;
		Out->At[g] = R.Middle(Best);
		Out->Far[g] = R.Spread({ Best });
	}
	UE_LOG(LogTemp, Display, TEXT("Walking grid: ways to %d gates in %.2f s"), Gates, FPlatformTime::Seconds() - Began);
	return Out;
}

// ---------------------------------------------------------------- questions

bool FWalkGrid::CanWalk(const FVector2f& At) const { const int32 i = Fine.Of(At); return i != INDEX_NONE && Fine.Dry.IsValidIndex(i) && Fine.Dry[i]; }

bool FWalkGrid::HeightQuad(int32 CX, int32 CY, float FromZ, float MaxDiff, float& H00, float& H10, float& H01, float& H11) const
{
	if (!IsLoaded()) return false;
	const auto Sample = [&](int32 X, int32 Y, float& Out) -> bool
	{
		const int32 i = Fine.Of(FVector2f(X * 100.f + 11.f, Y * 100.f + 7.f));
		if (i == INDEX_NONE || !Fine.Dry.IsValidIndex(i) || !Fine.Dry[i]) return false;
		const float Z = float(Fine.Z[i]);
		if (FMath::Abs(Z - FromZ) > MaxDiff) return false;
		Out = Z;
		return true;
	};
	if (!Sample(CX, CY, H00) || !Sample(CX + 1, CY, H10) || !Sample(CX, CY + 1, H01) || !Sample(CX + 1, CY + 1, H11)) return false;
	const float Lo = FMath::Min(FMath::Min(H00, H10), FMath::Min(H01, H11));
	const float Hi = FMath::Max(FMath::Max(H00, H10), FMath::Max(H01, H11));
	return (Hi - Lo) <= 180.f;
}

float FWalkGrid::Left(const FVector2f& At) const
{
	const int32 i = Fine.Of(At);
	return i == INDEX_NONE || Now == INDEX_NONE || Stages[Now].Far[i] == None ? -1.f : Stages[Now].Far[i] * 0.1f;
}

float FWalkGrid::LeftTo(int32 Gate, const FVector2f& At) const
{
	if (!Ways) return -1.f;
	const int32 i = Ways->Rough.Of(At);
	return i == INDEX_NONE || Ways->Far[Gate][i] == None ? -1.f : Ways->Far[Gate][i] * 0.1f;
}

FVector2f FWalkGrid::Way(int32 Gate, const FVector2f& At) const
{
	if (Now == INDEX_NONE) return FVector2f::ZeroVector;
	return Gate >= 0 && Ways ? Ways->Rough.Down(Ways->Far[Gate], At) : Fine.Down(Stages[Now].Far, At);
}

bool FWalkGrid::Nearest(const FVector2f& At, float Reach, FVector2f& Out) const
{
	if (Now == INDEX_NONE || Fine.W <= 0) return false;
	const TArray<uint16>& Far = Stages[Now].Far;
	const int32 X = FMath::Clamp(FMath::FloorToInt((At.X - Fine.X0) / Fine.Cell), 0, Fine.W - 1), Y = FMath::Clamp(FMath::FloorToInt((-At.Y - Fine.Y0) / Fine.Cell), 0, Fine.H - 1);
	const int32 Rings = FMath::Min(FMath::CeilToInt(Reach / Fine.Cell) + 1, FMath::Max(Fine.W, Fine.H));
	float Best = FMath::Square(Reach);
	bool bFound = false;
	// Ring by ring around the cell, until no further ring can hold anything closer.
	for (int32 R = 0; R <= Rings && FMath::Square(FMath::Max(R - 1, 0) * Fine.Cell) <= Best; ++R)
		for (int32 B = Y - R; B <= Y + R; ++B)
			for (int32 A = X - R; A <= X + R; A += B == Y - R || B == Y + R ? 1 : FMath::Max(2 * R, 1))
			{
				if (A < 0 || B < 0 || A >= Fine.W || B >= Fine.H || Far[B * Fine.W + A] == None) continue;
				const FVector2f M = Fine.Middle(B * Fine.W + A);
				if (const float D = FVector2f::DistSquared(M, At); D <= Best) { Best = D; Out = M; bFound = true; }
			}
	return bFound;
}

FVector2f FWalkGrid::Escape(int32 Gate, const FVector2f& At) const
{
	if (Now == INDEX_NONE) return FVector2f::ZeroVector;
	return Gate >= 0 && Ways ? Ways->Rough.Lowest(Ways->Far[Gate], At) : Fine.Lowest(Stages[Now].Far, At);
}
