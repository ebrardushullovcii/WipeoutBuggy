#include "CarGround.h"
#include "GameData.h"
#include "Misc/Compression.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

bool FCarGround::Load(FName Map)
{
	*this = FCarGround();
	const FString File = FGameData::Folder() / FString::Printf(TEXT("reach-%s.bin.gz"), *Map.ToString().ToLower());
	TArray<uint8> Packed, Raw;
	if (!FFileHelper::LoadFileToArray(Packed, *File) || Packed.Num() < 18) { UE_LOG(LogTemp, Warning, TEXT("Car ground: %s is missing, chests only ask where surfers walk"), *File); return false; }
	int32 Size = 0;
	FMemory::Memcpy(&Size, Packed.GetData() + Packed.Num() - 4, 4);
	const auto Bad = [&](const TCHAR* Why) { UE_LOG(LogTemp, Error, TEXT("Car ground: %s %s"), *File, Why); return false; };
	if (Size < 28 || Size > 64 * 1024 * 1024) return Bad(TEXT("has a strange size"));
	Raw.SetNumUninitialized(Size);
	if (!FCompression::UncompressMemory(NAME_Gzip, Raw.GetData(), Size, Packed.GetData(), Packed.Num())) return Bad(TEXT("can't be unpacked"));
	int32 Head[6];
	FMemory::Memcpy(Head, Raw.GetData() + 4, sizeof(Head));
	const int64 Cells = (int64)Head[1] * Head[2];
	if (FMemory::Memcmp(Raw.GetData(), "WBCG", 4) != 0 || Head[0] != 1) return Bad(TEXT("isn't a file this version can read"));
	if (Head[1] < 3 || Head[2] < 3 || Head[3] <= 0 || Cells > Size || 28 + Cells * 3 != Size) return Bad(TEXT("has invalid dimensions or is cut short"));
	Kind.SetNumUninitialized(Cells); FMemory::Memcpy(Kind.GetData(), Raw.GetData() + 28, Cells);
	Way.SetNumUninitialized(Cells); FMemory::Memcpy(Way.GetData(), Raw.GetData() + 28 + Cells, Cells * 2);
	W = Head[1]; H = Head[2]; Cell = Head[3]; X0 = Head[4]; Y0 = Head[5];
	return true;
}

void FCarGround::UseWater(float Water, TFunctionRef<float(const FVector2f&)> Height)
{
	Open.Reset();
	if (!IsLoaded()) return;
	TArray<uint8> Dry; Dry.Init(0, Kind.Num());
	int32 First = INDEX_NONE;
	for (int32 i = 0; i < Kind.Num(); ++i)
	{
		if (!(Kind[i] & Main) || Height(Middle(i)) < Water - 30.f) continue;
		Dry[i] = 1;
		if (First == INDEX_NONE || Way[i] < Way[First]) First = i;
	}
	Open.Init(0, Kind.Num());
	if (First == INDEX_NONE) return;
	// Two squares side by side that are both part of it always have a way between them.
	TArray<int32> Todo{ First }; Open[First] = 1;
	while (Todo.Num())
	{
		const int32 i = Todo.Pop(), X = i % W, Y = i / W;
		for (const FIntPoint& To : { FIntPoint(X + 1, Y), FIntPoint(X - 1, Y), FIntPoint(X, Y + 1), FIntPoint(X, Y - 1) })
		{
			if (To.X < 0 || To.Y < 0 || To.X >= W || To.Y >= H) continue;
			if (const int32 j = To.Y * W + To.X; Dry[j] && !Open[j]) { Open[j] = 1; Todo.Add(j); }
		}
	}
}

bool FCarGround::Save(const FString& File) const
{
#if defined(WB_HARNESS) || UE_BUILD_SHIPPING
	return false; // only the real game measures
#else
	TArray<uint8> Raw;
	const int32 Head[6] = { 1, W, H, FMath::RoundToInt(Cell), FMath::RoundToInt(X0), FMath::RoundToInt(Y0) };
	Raw.Append((const uint8*)"WBCG", 4);
	Raw.Append((const uint8*)Head, sizeof(Head));
	Raw.Append(Kind.GetData(), Kind.Num());
	Raw.Append((const uint8*)Way.GetData(), Way.Num() * 2);
	int32 Size = FCompression::CompressMemoryBound(NAME_Gzip, Raw.Num());
	TArray<uint8> Packed;
	Packed.SetNumUninitialized(Size);
	if (!FCompression::CompressMemory(NAME_Gzip, Packed.GetData(), Size, Raw.GetData(), Raw.Num())) return false;
	Packed.SetNum(Size);
	return FFileHelper::SaveArrayToFile(Packed, *File);
#endif
}

bool FCarGround::Nearest(const FVector2f& At, FVector2f& Out, TFunctionRef<bool(const FVector2f&)> Ok, float Home) const
{
	if (!IsLoaded()) return false;
	const int32 X = FMath::Clamp(FMath::FloorToInt((At.X - X0) / Cell), 0, W - 1), Y = FMath::Clamp(FMath::FloorToInt((At.Y - Y0) / Cell), 0, H - 1);
	// From outside of the map the closest square of its edge counts.
	const FVector2f From(FMath::Clamp(At.X, X0, X0 + W * Cell), FMath::Clamp(At.Y, Y0, Y0 + H * Cell));
	float Best = MAX_flt;
	// Ring by ring, until no further ring can hold anything closer.
	for (int32 R = 0; R <= FMath::Max(W, H) && FMath::Max(R - 1, 0) * Cell <= Best; ++R)
		for (int32 B = Y - R; B <= Y + R; ++B)
			for (int32 A = X - R; A <= X + R; A += B == Y - R || B == Y + R ? 1 : FMath::Max(2 * R, 1))
			{
				if (A < 0 || B < 0 || A >= W || B >= H || !(Kind[B * W + A] & Good)) continue;
				const FVector2f M = Middle(B * W + A);
				if (const float D = FVector2f::Distance(M, From) + Home * 100.f * Way[B * W + A]; D < Best && Ok(M)) { Best = D; Out = M; }
			}
	return Best < MAX_flt;
}
