#include "FirstStart.h"
#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "GameSettings.h"
#include "HAL/FileManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "OldCard.h"
#include "RHI.h"
#include "RHIGlobals.h"
#include "SafeFile.h"
#include "Scalability.h"
#include "TunePanel.h"

namespace FirstStartLocal
{
	/** By their number in the setting "qual". */
	static const TCHAR* const Names[] = { TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Ultra"), TEXT("Fast") };
	static bool Asked() { return FParse::Param(FCommandLine::Get(), TEXT("FirstStart")); }

	static FFirstStart::FLimits Read()
	{
		FFirstStart::FLimits L;
		const TCHAR* const Section = TEXT("WipeoutBuggy.FirstStart");
		if (!GConfig) return L;
		GConfig->GetFloat(Section, TEXT("Gpu"), L.Gpu, GGameIni);
		GConfig->GetFloat(Section, TEXT("Cpu"), L.Cpu, GGameIni);
		TArray<FString> Rows;
		GConfig->GetArray(Section, TEXT("Step"), Rows, GGameIni);
		for (const FString& Row : Rows)
		{
			FFirstStart::FStep Step;
			if (!FParse::Value(*Row, TEXT("Quality="), Step.Quality) || Step.Quality < 0 || Step.Quality >= int32(UE_ARRAY_COUNT(Names)))
			{
				UE_LOG(LogTemp, Warning, TEXT("FirstStart: this row in DefaultGame.ini has no quality from 0 to 4: %s"), *Row);
				continue;
			}
			if (FParse::Value(*Row, TEXT("RenderSize="), Step.RenderSize)) Step.RenderSize = FMath::Clamp(Step.RenderSize / 5 * 5, 50, 100);
			FParse::Value(*Row, TEXT("Card="), Step.Card);
			FParse::Value(*Row, TEXT("Processor="), Step.Processor);
			FParse::Value(*Row, TEXT("MemoryMB="), Step.MemoryMB);
			FParse::Bool(*Row, TEXT("DirectX12="), Step.bFull);
			L.Steps.Add(Step);
		}
		return L;
	}
}

const FFirstStart::FLimits& FFirstStart::UsualLimits() { static const FLimits L = FirstStartLocal::Read(); return L; }
FFirstStart::FLimits& FFirstStart::Limits() { static FLimits L = UsualLimits(); return L; }

bool FFirstStart::IsAllowed()
{
	if (GIsEditor || !FApp::CanEverRender() || FSafeFile::IsTest()) return false;
	if (FirstStartLocal::Asked()) return true;
	FString Given;
	return !FApp::IsUnattended() && !FParse::Value(FCommandLine::Get(), TEXT("ProfileDir="), Given);
}

void FFirstStart::Look()
{
	// Anything there counts, also a damaged file or an old copy: then somebody has played here, and their picture is none of our business.
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(FSafeFile::Folder() / TEXT("*.json")), true, false);
	bNew = Files.IsEmpty();
}

FFirstStart::FMeasured FFirstStart::Measure()
{
	FMeasured M;
#if PLATFORM_IOS
	const Scalability::FQualityLevels Marks; // measuring needs a shader that Unreal's phone renderer doesn't have, and crashes without it
#else
	const Scalability::FQualityLevels Marks = Scalability::BenchmarkQualityLevels();
#endif
	const auto Good = [](float V) { return FMath::IsFinite(V) && V > 0.f ? V : 0.f; };
	M.Gpu = Good(Marks.GPUBenchmarkResults);
	M.Cpu = Good(Marks.CPUBenchmarkResults);
	FTextureMemoryStats Memory;
	RHIGetTextureMemoryStats(Memory);
	if (Memory.DedicatedVideoMemory > 0) M.MemoryMB = int32(Memory.DedicatedVideoMemory / (1024 * 1024));
	if (const UGameUserSettings* S = GEngine ? GEngine->GetGameUserSettings() : nullptr)
	{
		// Borderless always fills the screen, whatever size is set.
		const FIntPoint Size = S->GetFullscreenMode() == EWindowMode::WindowedFullscreen ? S->GetDesktopResolution() : S->GetScreenResolution();
		if (Size.X > 0 && Size.Y > 0) M.Screen = Size;
	}
	M.bFull = GMaxRHIFeatureLevel >= ERHIFeatureLevel::SM6;
	Last = M;
	return M;
}

FFirstStart::FPick FFirstStart::Pick(const FMeasured& M)
{
	const FLimits& L = Limits();
#if PLATFORM_IOS
	if (!L.Steps.IsEmpty()) return { L.Steps.Last().Quality, L.Steps.Last().RenderSize }; // a phone always gets the row in IOSGame.ini
#endif
	if (M.Gpu <= 0.f) return Careful();
	// The marks don't know the screen, but four times as many dots are four times the work.
	const float Dots = float(M.Screen.X) * M.Screen.Y / (1920.f * 1080.f);
	const float Card = M.Gpu / FMath::Max(L.Gpu, 1.f) * 100.f / FMath::Max(Dots, .25f), Processor = M.Cpu / FMath::Max(L.Cpu, 1.f) * 100.f;
	// Something that Windows doesn't say counts as too little. A lower quality is easier to forgive than a first round that stutters.
	for (const FStep& Step : L.Steps)
		if (Card >= Step.Card && Processor >= Step.Processor && M.MemoryMB >= Step.MemoryMB && (M.bFull || !Step.bFull)) return { Step.Quality, Step.RenderSize };
	if (L.Steps.IsEmpty()) return Careful();
	// In steps of 5, like the setting. Half the width and height is a quarter of the dots.
	const FStep& Least = L.Steps.Last();
	const float Share = FMath::Sqrt(FMath::Clamp(Card / FMath::Max(Least.Card, 1.f), 0.f, 1.f));
	return { Least.Quality, FMath::Clamp(FMath::FloorToInt32(Share * Least.RenderSize / 5.f + .01f) * 5, 50, 100) };
}

FString FFirstStart::Words(const FPick& P)
{
	const FString Name = FirstStartLocal::Names[FMath::Clamp(P.Quality, 0, 4)];
	return P.RenderSize < 100 ? FString::Printf(TEXT("%s, drawn at %d%%"), *Name, P.RenderSize) : Name;
}

namespace FirstStartLocal
{
	/** F1: what this computer would get, and the limits to try with other numbers. */
	static FTunePageMaker Page(TEXT("First start"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Mine = &Panel;
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Measure this computer (about a second)"), [] { FFirstStart::Measure(); }, []
		{
			if (!FFirstStart::Last) return FString(TEXT("Not measured yet"));
			const FFirstStart::FMeasured& M = *FFirstStart::Last;
			return FString::Printf(TEXT("Card %.0f, processor %.0f, %.1f GB, %d x %d"), M.Gpu, M.Cpu, M.MemoryMB / 1024.f, M.Screen.X, M.Screen.Y);
		});
		// Only shown, because Enter here would change the owner's own picture. Settings > Picture has the same choices.
		P.Action(TEXT("What a new player gets here"), [] {}, [] { return FFirstStart::Last ? FFirstStart::Words(FFirstStart::Pick(*FFirstStart::Last)) : FString(TEXT("Measure first")); }).OnlyShown();
		const auto Mark = [&P](const TCHAR* Name, FName Key, float FFirstStart::FLimits::* Which)
		{
			P.Number(Name, TEXT(""), Key, 10, 50, 3000, 0, [Which] { return double(FFirstStart::Limits().*Which); }, [Which](double V) { FFirstStart::Limits().*Which = float(V); }).Starts(double(FFirstStart::UsualLimits().*Which)).EveryCar();
		};
		Mark(TEXT("What an RTX 4060 measures"), "FirstGpu", &FFirstStart::FLimits::Gpu);
		Mark(TEXT("What a Ryzen 5 5500 measures"), "FirstCpu", &FFirstStart::FLimits::Cpu);
		// One line for everything a row of the table asks for. The number of rows never changes while the game runs.
		const auto Limit = [&P](int32 Row, const TCHAR* Key, const TCHAR* What, const TCHAR* Unit, double Step, double Most, float FFirstStart::FStep::* Which)
		{
			const FFirstStart::FStep& Usual = FFirstStart::UsualLimits().Steps[Row];
			if (Usual.*Which <= 0.f) return;
			// Two rows may have the same quality with different render sizes, and each needs a line of its own.
			const bool bSmaller = Usual.RenderSize < 100;
			const FString Quality = bSmaller ? FString::Printf(TEXT("%s at %d%%"), Names[Usual.Quality], Usual.RenderSize) : FString(Names[Usual.Quality]);
			const FString Id = bSmaller ? FString::Printf(TEXT("%s%d"), Names[Usual.Quality], Usual.RenderSize) : Quality;
			P.Number(*FString::Printf(TEXT("%s from this %s"), *Quality, What), Unit, FName(FString::Printf(TEXT("First%s%s"), *Id, Key)), Step, 0, Most, 0,
				[Row, Which] { return double(FFirstStart::Limits().Steps[Row].*Which); }, [Row, Which](double V) { FFirstStart::Limits().Steps[Row].*Which = float(V); }).Starts(double(Usual.*Which)).EveryCar();
		};
		for (int32 Row = 0; Row < FFirstStart::UsualLimits().Steps.Num(); ++Row)
		{
			Limit(Row, TEXT("Card"), TEXT("much of that card"), TEXT("%"), 5, 200, &FFirstStart::FStep::Card);
			Limit(Row, TEXT("Processor"), TEXT("much of that processor"), TEXT("%"), 5, 200, &FFirstStart::FStep::Processor);
			Limit(Row, TEXT("Memory"), TEXT("much memory on the card"), TEXT("MB"), 500, 24000, &FFirstStart::FStep::MemoryMB);
		}
		P.Action(TEXT("Show the message for a graphics card that is too old"), [Mine] { Mine->Say(FOldCard::Ask() ? TEXT("They'd play with DirectX 11 now") : TEXT("The game would close now"), 3.f); }, [] { return FString(TEXT("Only shows it")); });
	});
}
