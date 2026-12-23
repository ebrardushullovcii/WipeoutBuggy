#include "CarVoice.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/Csv/CsvParser.h"

namespace
{
	FString Folder() { return FPaths::ProjectContentDir() / TEXT("Data"); }

	/** Plain 16-bit files with one channel, which is all art/sound has. */
	bool ReadWav(const FString& Name, FSoundClip& Out)
	{
		TArray<uint8> B;
		if (!FFileHelper::LoadFileToArray(B, *(Folder() / TEXT("engines") / Name)) || B.Num() < 44) return false;
		const auto Four = [&B](int32 At) { uint32 V; FMemory::Memcpy(&V, B.GetData() + At, 4); return V; };
		int32 Channels = 1, Bits = 16;
		for (int32 At = 12; At + 8 <= B.Num();)
		{
			const int32 Size = (int32)FMath::Min<uint32>(Four(At + 4), B.Num() - At - 8);
			if (FMemory::Memcmp(B.GetData() + At, "fmt ", 4) == 0) { Channels = B[At + 10]; Out.Rate = Four(At + 12); Bits = B[At + 22]; }
			else if (FMemory::Memcmp(B.GetData() + At, "data", 4) == 0)
			{
				if (Bits != 16 || Channels != 1) return false;
				const int16* S = reinterpret_cast<const int16*>(B.GetData() + At + 8);
				Out.Samples.SetNumUninitialized(Size / 2);
				for (int32 i = 0; i < Out.Samples.Num(); ++i) Out.Samples[i] = S[i] / 32768.f;
				return Out.Samples.Num() > 1;
			}
			At += 8 + Size + (Size & 1);
		}
		return false;
	}
}

float& FCarVoice::Gears(FName Car)
{
	static TMap<FName, float> All;
	static float Usual = 3.f;
	if (All.IsEmpty())
	{
		All.Add(NAME_None, Usual);
		if (FString Text; FFileHelper::LoadFileToString(Text, *(Folder() / TEXT("engines.csv"))))
		{
			const FCsvParser Csv(MoveTemp(Text));
			const FCsvParser::FRows& Rows = Csv.GetRows();
			for (int32 r = 1; r < Rows.Num(); ++r) if (Rows[r].Num() > 14) All.Add(FName(Rows[r][0]), FCString::Atof(Rows[r][14]));
		}
	}
	float* Has = All.Find(Car);
	return Has ? *Has : Usual;
}

TSharedPtr<const FCarVoice, ESPMode::ThreadSafe> FCarVoice::Of(FName Car)
{
	static TMap<FName, TSharedPtr<const FCarVoice, ESPMode::ThreadSafe>> Known;
	if (const auto* Had = Known.Find(Car)) return *Had;
	Known.Add(Car, nullptr);
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *(Folder() / TEXT("engines.csv")))) return nullptr;
	const FCsvParser Csv(MoveTemp(Text));
	const FCsvParser::FRows& Rows = Csv.GetRows();
	for (int32 r = 1; r < Rows.Num(); ++r)
	{
		if (Rows[r].Num() < 14 || FName(Rows[r][0]) != Car) continue;
		const auto N = [&](int32 C) { return FCString::Atof(Rows[r][C]); };
		const FString Prefix = Rows[r][1];
		TSharedPtr<FCarVoice, ESPMode::ThreadSafe> V = MakeShared<FCarVoice, ESPMode::ThreadSafe>();
		V->FiresBase = N(2); V->FiresPerRpm = N(3); V->LoopRpm[0] = N(4); V->LoopRpm[1] = N(5); V->LoopRpm[2] = N(6);
		V->From[0] = N(7); V->To[0] = N(8); V->From[1] = N(9); V->To[1] = N(10); V->VolumeNoGas = N(11); V->LowPassNoGas = N(12); V->LowPassGas = N(13);
		bool bAll = ReadWav(Prefix + TEXT("_boost_loop.wav"), V->Boost);
		static const TCHAR* Names[3] = { TEXT("idle"), TEXT("drive"), TEXT("full") };
		for (int32 i = 0; i < 3; ++i) bAll &= ReadWav(FString::Printf(TEXT("%s_%s_loop.wav"), *Prefix, Names[i]), V->Loops[i]);
		if (!bAll) { UE_LOG(LogTemp, Warning, TEXT("%s: its engine sounds are missing"), *Car.ToString()); return nullptr; }
		static const TCHAR* CueNames[NumCues][2] = { { TEXT("boost_start"), nullptr }, { TEXT("land"), nullptr }, { TEXT("weight"), nullptr }, { TEXT("lid"), TEXT("pop") } };
		for (int32 c = 0; c < NumCues; ++c) for (const TCHAR* Name : CueNames[c])
		{
			TArray<FString> Files;
			if (Name) IFileManager::Get().FindFiles(Files, *(Folder() / TEXT("engines") / Prefix + TEXT("_") + Name + TEXT("_*.wav")), true, false);
			for (const FString& F : Files) if (FSoundClip One; ReadWav(F, One)) V->Cues[c].Add(MoveTemp(One));
		}
		return Known.Add(Car, V);
	}
	return nullptr;
}
