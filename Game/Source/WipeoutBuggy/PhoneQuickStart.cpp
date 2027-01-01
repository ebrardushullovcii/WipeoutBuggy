#include "PhoneQuickStart.h"
#include "Fingers.h"
#include "HAL/PlatformMemory.h"
#include "HAL/PlatformTime.h"
#include "LoadBook.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RoundArt.h"
#include "ShaderPrep.h"
#include "TowerActor.h"
#include "TuneMenu.h"
#include "TunePanel.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"

#if !defined(WB_HARNESS)
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "FirstLook.h"
#include "Engine/StaticMesh.h"
#endif

namespace PhoneQuickStartLocal
{
	static bool bStarted = false;
	static double ModuleAt = 0.0;
	static double FirstMapLoadedAt = 0.0;
	static bool bTitleMeasured = false;

	static double MapLoadAskAt = 0.0;
	static double PlayBeginAt = 0.0;
	static bool bPlayTracking = false;
	static bool bPlaySameMap = false;

	static double RestartBeginAt = 0.0;
	static double GarageOpenAt = 0.0;
	static double GarageBackAt = 0.0;

	static double BackgroundAt = 0.0;
	static double ResumeBeginAt = 0.0;
	static bool bWaitingResumeFrame = false;

	static FDelegateHandle PreLoadHandle;
	static FDelegateHandle PostLoadHandle;
	static FDelegateHandle EndFrameHandle;
	static FDelegateHandle BgHandle;
	static FDelegateHandle FgHandle;
	static FDelegateHandle ReactivateHandle;
	static FDelegateHandle LowMemHandle;

	static TArray<TFunction<void()>> MemoryReleasers;

#if !defined(WB_HARNESS)
	struct FMapBundle
	{
		FName Map = NAME_None;
		TSharedPtr<FStreamableHandle> Handle;
		double LastUsed = 0.0;
		int32 AssetCount = 0;
		bool bShadersAsked = false;
	};

	static TArray<FMapBundle> ResidentMaps;
	static FName ActivePrewarmMap = NAME_None;
	static FName CurrentWorldMap = NAME_None;

	static bool IsPreloadablePackage(const FString& PkgName)
	{
		if (!PkgName.StartsWith(TEXT("/Game/"))) return false;
		if (PkgName.StartsWith(TEXT("/Game/Maps/"))) return false; // Never LoadPackage on .umap itself before OpenLevel
		return FPackageName::DoesPackageExist(PkgName);
	}

	static void GatherMapDependencyPaths(FName MapName, TArray<FSoftObjectPath>& OutPaths)
	{
		IAssetRegistry* Reg = IAssetRegistry::Get();
		if (!Reg) return;
		const FName MapPkg(*FString::Printf(TEXT("/Game/Maps/%s"), *MapName.ToString()));
		TArray<FName> Deps;
		Reg->GetDependencies(MapPkg, Deps, UE::AssetRegistry::EDependencyCategory::Package, UE::AssetRegistry::FDependencyQuery(UE::AssetRegistry::EDependencyQuery::Hard));
		TSet<FName> Seen;
		Seen.Reserve(Deps.Num() * 2);
		OutPaths.Reserve(Deps.Num());
		for (const FName Dep : Deps)
		{
			if (Seen.Contains(Dep)) continue;
			Seen.Add(Dep);
			const FString Pkg = Dep.ToString();
			if (!IsPreloadablePackage(Pkg)) continue;
			const FString Short = FPackageName::GetShortName(Pkg);
			OutPaths.Emplace(Pkg + TEXT(".") + Short);
		}
	}

	static void EvictOldMaps(FName KeepA, FName KeepB)
	{
		const int32 Cap = FMath::Max(FPhoneQuickStart::MaxResidentMaps, 1);
		if (ResidentMaps.Num() <= Cap) return;
		ResidentMaps.Sort([KeepA, KeepB](const FMapBundle& A, const FMapBundle& B)
		{
			const int32 RankA = (A.Map == KeepA) ? 2 : (A.Map == KeepB ? 1 : 0);
			const int32 RankB = (B.Map == KeepA) ? 2 : (B.Map == KeepB ? 1 : 0);
			if (RankA != RankB) return RankA > RankB;
			return A.LastUsed > B.LastUsed;
		});
		ResidentMaps.SetNum(Cap);
	}

	static void FeedPrewarmShaders()
	{
		if (!FPhoneQuickStart::FastShaders()) return;
		for (FMapBundle& B : ResidentMaps)
		{
			if (B.bShadersAsked || !B.Handle.IsValid() || !B.Handle->HasLoadCompleted()) continue;
			B.bShadersAsked = true;
			TArray<UObject*> Assets;
			B.Handle->GetLoadedAssets(Assets);
			if (Assets.Num()) FShaderPrep::Want(Assets);
			if (FPhoneQuickStart::FastFirstLook())
			{
				for (UObject* Obj : Assets)
				{
					if (const UStaticMesh* Mesh = Cast<UStaticMesh>(Obj))
						FFirstLook::Wear(*Mesh, 12.f);
				}
			}
		}
	}
#endif

	static bool ReadDefault()
	{
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoQuickSettle"))) FPhoneQuickStart::bFastSettle = false;
		if (FParse::Param(Cmd, TEXT("NoQuickFirstLook"))) FPhoneQuickStart::bFastFirstLook = false;
		if (FParse::Param(Cmd, TEXT("NoQuickDefer"))) FPhoneQuickStart::bDeferTitle = false;
		if (FParse::Param(Cmd, TEXT("NoQuickPrewarm"))) FPhoneQuickStart::bPrewarmMaps = false;
		if (FParse::Param(Cmd, TEXT("NoQuickMemory"))) FPhoneQuickStart::bKeepMemory = false;
		if (FParse::Param(Cmd, TEXT("NoQuickGarage"))) FPhoneQuickStart::bFastGarage = false;
		if (FParse::Param(Cmd, TEXT("NoQuickShaders"))) FPhoneQuickStart::bFastShaders = false;
		if (FParse::Param(Cmd, TEXT("NoPhoneQuickStart"))) return false;
		int32 Val = -1;
		if (FParse::Value(Cmd, TEXT("PhoneQuickStart="), Val)) return Val > 0;
		if (FParse::Param(Cmd, TEXT("PhoneQuickStart"))) return true;
		bool bIni = false;
		if (GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("QuickStart"), bIni, GGameIni)) return bIni;
#if PLATFORM_IOS
		return true;
#else
		return false;
#endif
	}

	static void OnPreLoadMap(const FString&)
	{
		FPhoneQuickStart::Refresh();
		MapLoadAskAt = FPlatformTime::Seconds();
		if (bPlayTracking && PlayBeginAt > 0.0)
		{
			FPhoneQuickStart::PlayWashMs = (MapLoadAskAt - PlayBeginAt) * 1000.0;
		}
	}

	static void OnPostLoadMap(UWorld* World)
	{
		const double Now = FPlatformTime::Seconds();
		if (FirstMapLoadedAt == 0.0)
		{
			FirstMapLoadedAt = Now;
			if (ModuleAt > 0.0) FPhoneQuickStart::ModuleToMapMs = (Now - ModuleAt) * 1000.0;
		}
		if (MapLoadAskAt > 0.0)
		{
			const double MapMs = (Now - MapLoadAskAt) * 1000.0;
			if (bPlayTracking) FPhoneQuickStart::PlayMapLoadMs = MapMs;
			MapLoadAskAt = 0.0;
		}
#if !defined(WB_HARNESS)
		if (World)
		{
			const FString Short = FPackageName::GetShortName(UWorld::RemovePIEPrefix(World->GetOutermost()->GetName()));
			CurrentWorldMap = FName(*Short);
			if (FPhoneQuickStart::KeepMemory()) FPhoneQuickStart::RememberMap(CurrentWorldMap);
		}
#else
		(void)World;
#endif
	}

	static void OnEndFrame()
	{
#if !defined(WB_HARNESS)
		FeedPrewarmShaders();
#endif
		if (bWaitingResumeFrame && ResumeBeginAt > 0.0)
		{
			bWaitingResumeFrame = false;
			FPhoneQuickStart::LastResumeMs = (FPlatformTime::Seconds() - ResumeBeginAt) * 1000.0;
			ResumeBeginAt = 0.0;
			UE_LOG(LogTemp, Display, TEXT("QuickStart: resumed from background in %.1f ms"), FPhoneQuickStart::LastResumeMs);
		}
	}

	static void OnEnterBackground()
	{
		BackgroundAt = FPlatformTime::Seconds();
		bWaitingResumeFrame = false;
	}

	static void OnEnterForeground()
	{
		if (BackgroundAt <= 0.0) return;
		ResumeBeginAt = FPlatformTime::Seconds();
		bWaitingResumeFrame = true;
		BackgroundAt = 0.0;
	}

	static void OnMemoryWarning()
	{
		++FPhoneQuickStart::MemoryWarnings;
		FPhoneQuickStart::ReleaseMemoryCache(TEXT("iOS memory warning"));
	}

	static FString FormatReport()
	{
		const double UsedMb = FPlatformMemory::GetStats().UsedPhysical / 1048576.0;
		FString Out;
		Out += FString::Printf(TEXT("QuickStart: %s | RAM %.0f MB | resident maps %d | warnings %d\n"),
			FPhoneQuickStart::On() ? TEXT("ON") : TEXT("OFF"), UsedMb, FPhoneQuickStart::ResidentMapCount(), FPhoneQuickStart::MemoryWarnings);
		Out += FString::Printf(TEXT("  Cold -> Title: %.0f ms (boot->mod %.0f + mod->map %.0f + prep->title %.0f)\n"),
			FPhoneQuickStart::ColdToTitleMs, FPhoneQuickStart::BootToModuleMs, FPhoneQuickStart::ModuleToMapMs, FPhoneQuickStart::MapToTitleMs);
		Out += FString::Printf(TEXT("  Play -> Drive (%s): %.0f ms (wash %.0f + map %.0f + prep %.0f + tex %.0f + pso %.0f + settle %.0f)\n"),
			*FPhoneQuickStart::LastPlayMap.ToString(), FPhoneQuickStart::PlayTotalMs, FPhoneQuickStart::PlayWashMs, FPhoneQuickStart::PlayMapLoadMs,
			FPhoneQuickStart::PlayPrepMs, FPhoneQuickStart::PlayFirstLookMs, FPhoneQuickStart::PlayShaderMs, FPhoneQuickStart::PlaySettleMs);
		Out += FString::Printf(TEXT("  Restart: %.0f ms | Garage open: %.0f ms (portrait %.0f ms) | Garage back: %.0f ms | Resume: %.1f ms\n"),
			FPhoneQuickStart::LastRestartMs, FPhoneQuickStart::GarageOpenMs, FPhoneQuickStart::GaragePortraitMs, FPhoneQuickStart::GarageBackMs, FPhoneQuickStart::LastResumeMs);
		const FLoadBook::FVisit& Visit = FLoadBook::Now();
		if (Visit.Steps.Num())
		{
			Out += TEXT("  Round prep steps:");
			for (const TPair<FString, double>& S : Visit.Steps) Out += FString::Printf(TEXT(" %s=%.0fms"), *S.Key, S.Value);
			Out += TEXT("\n");
		}
		return Out;
	}

	static FTunePageMaker Page(TEXT("Quick start"), 56, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Status right now"), [] {}, [] { return FPhoneQuickStart::SummaryLine(); }).OnlyShown();

		P.Switch(TEXT("Fast phone startup, transitions & cache"), "PhoneQuickStartOn",
			[] { return FPhoneQuickStart::On(); },
			[](bool b) { FPhoneQuickStart::Mode = b ? 1 : 0; FPhoneQuickStart::Refresh(); })
			.Starts(FPhoneQuickStart::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Switch(TEXT("Skip 3 s menu/VSM settle wait on phone"), "QuickFastSettle",
			[] { return FPhoneQuickStart::bFastSettle; },
			[](bool b) { FPhoneQuickStart::bFastSettle = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Short texture-stream cap behind loading screen"), "QuickFastFirstLook",
			[] { return FPhoneQuickStart::bFastFirstLook; },
			[](bool b) { FPhoneQuickStart::bFastFirstLook = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Show Title right away (defer round loading)"), "QuickDeferTitle",
			[] { return FPhoneQuickStart::bDeferTitle; },
			[](bool b) { FPhoneQuickStart::bDeferTitle = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Start loading a map when touched on Map page"), "QuickPrewarmMaps",
			[] { return FPhoneQuickStart::bPrewarmMaps; },
			[](bool b) { FPhoneQuickStart::bPrewarmMaps = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Keep assets in RAM until iOS asks to free them"), "QuickKeepMemory",
			[] { return FPhoneQuickStart::bKeepMemory; },
			[](bool b) { FPhoneQuickStart::bKeepMemory = b; if (!b) FPhoneQuickStart::ReleaseMemoryCache(TEXT("F1 switch off")); })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Cache garage car portraits & faster capture"), "QuickFastGarage",
			[] { return FPhoneQuickStart::bFastGarage; },
			[](bool b) { FPhoneQuickStart::bFastGarage = b; })
			.Starts(1.0).EveryCar();
		P.Switch(TEXT("Remember precached shaders & warm crowd PSOs"), "QuickFastShaders",
			[] { return FPhoneQuickStart::bFastShaders; },
			[](bool b) { FPhoneQuickStart::bFastShaders = b; })
			.Starts(1.0).EveryCar();

		P.Number(TEXT("Phone settle smooth window"), TEXT("s"), "QuickSettleSmooth", 0.05, 0.05, 1.0, 2,
			[] { return double(FPhoneQuickStart::SettleSmoothSec); },
			[](double V) { FPhoneQuickStart::SettleSmoothSec = FMath::Clamp(float(V), 0.05f, 1.0f); })
			.Starts(0.25).EveryCar();
		P.Number(TEXT("Phone settle max wait"), TEXT("s"), "QuickSettleMost", 0.1, 0.2, 3.0, 2,
			[] { return double(FPhoneQuickStart::SettleMostSec); },
			[](double V) { FPhoneQuickStart::SettleMostSec = FMath::Clamp(float(V), 0.2f, 3.0f); })
			.Starts(0.90).EveryCar();
		P.Number(TEXT("Phone sharp-texture max wait"), TEXT("s"), "QuickFirstLookMost", 0.05, 0.0, 2.0, 2,
			[] { return double(FPhoneQuickStart::FirstLookMostSec); },
			[](double V) { FPhoneQuickStart::FirstLookMostSec = FMath::Clamp(float(V), 0.0f, 2.0f); })
			.Starts(0.35).EveryCar();
		P.Number(TEXT("Maps kept warm in RAM"), TEXT(""), "QuickResidentMaps", 1, 1, 4, 0,
			[] { return double(FPhoneQuickStart::MaxResidentMaps); },
			[](double V) { FPhoneQuickStart::MaxResidentMaps = FMath::Clamp(FMath::RoundToInt(V), 1, 4); })
			.Starts(2.0).EveryCar();

		const auto Show = [&P](const TCHAR* Name, const TCHAR* Unit, int32 Digits, TFunction<double()> Get)
		{
			P.Number(Name, Unit, NAME_None, 1, 0, 1e6, Digits, MoveTemp(Get), [](double) {}).OnlyShown();
		};
		Show(TEXT("Cold start -> Title (total)"), TEXT("s"), 2, [] { return FPhoneQuickStart::ColdToTitleMs / 1000.0; });
		Show(TEXT("  Boot -> module startup"), TEXT("s"), 2, [] { return FPhoneQuickStart::BootToModuleMs / 1000.0; });
		Show(TEXT("  Engine + packages + first map"), TEXT("s"), 2, [] { return FPhoneQuickStart::ModuleToMapMs / 1000.0; });
		Show(TEXT("  Round prep -> first Title frame"), TEXT("s"), 2, [] { return FPhoneQuickStart::MapToTitleMs / 1000.0; });
		Show(TEXT("Play -> Driving (total)"), TEXT("s"), 2, [] { return FPhoneQuickStart::PlayTotalMs / 1000.0; });
		Show(TEXT("  Wash before map load"), TEXT("s"), 2, [] { return FPhoneQuickStart::PlayWashMs / 1000.0; });
		Show(TEXT("  Map load (OpenLevel)"), TEXT("s"), 2, [] { return FPhoneQuickStart::PlayMapLoadMs / 1000.0; });
		Show(TEXT("  Round prep (tables, crowd, sounds)"), TEXT("s"), 2, [] { return FPhoneQuickStart::PlayPrepMs / 1000.0; });
		Show(TEXT("  Textures + shaders + settle"), TEXT("s"), 2, [] { return (FPhoneQuickStart::PlayFirstLookMs + FPhoneQuickStart::PlayShaderMs + FPhoneQuickStart::PlaySettleMs) / 1000.0; });
		Show(TEXT("Restart on same map"), TEXT("s"), 2, [] { return FPhoneQuickStart::LastRestartMs / 1000.0; });
		Show(TEXT("Garage open"), TEXT("ms"), 0, [] { return FPhoneQuickStart::GarageOpenMs; });
		Show(TEXT("Garage car portrait capture"), TEXT("ms"), 0, [] { return FPhoneQuickStart::GaragePortraitMs; });
		Show(TEXT("Garage -> back"), TEXT("ms"), 0, [] { return FPhoneQuickStart::GarageBackMs; });
		Show(TEXT("Resume after phone call / background"), TEXT("ms"), 0, [] { return FPhoneQuickStart::LastResumeMs; });
		Show(TEXT("Memory used right now"), TEXT("MB"), 0, [] { return FPlatformMemory::GetStats().UsedPhysical / 1048576.0; });
		Show(TEXT("iOS memory warnings received"), TEXT(""), 0, [] { return double(FPhoneQuickStart::MemoryWarnings); });
		P.Action(TEXT("Map prewarm right now"), [] {}, [] { return FPhoneQuickStart::PrewarmStatus(); }).OnlyShown();

		UTunePanel* Me = &Panel;
		P.Action(TEXT("Write full timing breakdown to Saved/Logs/QuickStart.txt"), [Me]
		{
			const FString Report = FormatReport();
			UE_LOG(LogTemp, Display, TEXT("%s"), *Report);
			const FString File = FPaths::ProjectSavedDir() / TEXT("Logs/QuickStart.txt");
			const bool bOk = FFileHelper::SaveStringToFile(Report, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			Me->Say(bOk ? TEXT("Saved to Saved/Logs/QuickStart.txt") : TEXT("Could not save timing report"), 3.f);
		}, [] { return FString::Printf(TEXT("Title %.1fs · Play %.1fs · Restart %.2fs"), FPhoneQuickStart::ColdToTitleMs / 1000.0, FPhoneQuickStart::PlayTotalMs / 1000.0, FPhoneQuickStart::LastRestartMs / 1000.0); });

		P.Action(TEXT("Free cached maps & portraits now"), [Me]
		{
			FPhoneQuickStart::ReleaseMemoryCache(TEXT("F1 manual clear"));
			Me->Say(TEXT("Cleared cached maps, portraits, and extra crowds"), 2.f);
		}, [] { return FString::Printf(TEXT("%d maps cached"), FPhoneQuickStart::ResidentMapCount()); });
	}, [](UWorld*) { return FPhoneQuickStart::PlatformDefault() || Fingers::Has() || FPhoneQuickStart::Mode > 0; });
}

bool FPhoneQuickStart::PlatformDefault()
{
	return PhoneQuickStartLocal::ReadDefault();
}

void FPhoneQuickStart::Refresh()
{
	bActive = Mode >= 0 ? (Mode > 0) : PhoneQuickStartLocal::ReadDefault();
	bReady = true;
}

void FPhoneQuickStart::Begin()
{
	using namespace PhoneQuickStartLocal;
	if (bStarted) return;
	bStarted = true;
	Refresh();
	ModuleAt = FPlatformTime::Seconds();
	if (GStartTime > 0.0 && ModuleAt >= GStartTime)
	{
		BootToModuleMs = (ModuleAt - GStartTime) * 1000.0;
	}
	PreLoadHandle = FCoreUObjectDelegates::PreLoadMap.AddStatic(&OnPreLoadMap);
	PostLoadHandle = FCoreUObjectDelegates::PostLoadMapWithWorld.AddStatic(&OnPostLoadMap);
	EndFrameHandle = FCoreDelegates::OnEndFrame.AddStatic(&OnEndFrame);
	BgHandle = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddStatic(&OnEnterBackground);
#if !defined(WB_HARNESS)
	FgHandle = FCoreDelegates::ApplicationHasEnteredForegroundDelegate.AddStatic(&OnEnterForeground);
	ReactivateHandle = FCoreDelegates::ApplicationHasReactivatedDelegate.AddStatic(&OnEnterForeground);
	LowMemHandle = FCoreDelegates::ApplicationShouldUnloadResourcesDelegate.AddStatic(&OnMemoryWarning);
#endif
}

void FPhoneQuickStart::End()
{
	using namespace PhoneQuickStartLocal;
	if (!bStarted) return;
	bStarted = false;
	FCoreUObjectDelegates::PreLoadMap.Remove(PreLoadHandle);
	FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(PostLoadHandle);
	FCoreDelegates::OnEndFrame.Remove(EndFrameHandle);
	FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(BgHandle);
#if !defined(WB_HARNESS)
	FCoreDelegates::ApplicationHasEnteredForegroundDelegate.Remove(FgHandle);
	FCoreDelegates::ApplicationHasReactivatedDelegate.Remove(ReactivateHandle);
	FCoreDelegates::ApplicationShouldUnloadResourcesDelegate.Remove(LowMemHandle);
	CurrentWorldMap = NAME_None;
	ResidentMaps.Reset();
#endif
	// This only runs when the program ends. Unreal has already taken the models and pictures apart by then, so giving them back would crash.
	MemoryReleasers.Reset();
}

bool FPhoneQuickStart::SkipRedundantTableReload()
{
	if (!On()) return false;
#if WITH_EDITOR
	return false;
#else
	FString Given;
	return !FParse::Value(FCommandLine::Get(), TEXT("DataDir="), Given);
#endif
}

void FPhoneQuickStart::PrewarmMap(FName MapName, FName CarName, const TArray<FName>& Towers)
{
#if !defined(WB_HARNESS)
	using namespace PhoneQuickStartLocal;
	if (!PrewarmMaps() || MapName.IsNone() || !FApp::CanEverRender()) return;
	const double Now = FPlatformTime::Seconds();

	// Fast O(1) path when already prewarming this map (Map/PhoneMap calls this while painting).
	if (ActivePrewarmMap == MapName)
	{
		for (FMapBundle& B : ResidentMaps) if (B.Map == MapName) { B.LastUsed = Now; return; }
	}
	ActivePrewarmMap = MapName;

	// Warm the map's crowd meshes asynchronously in the background.
	FRoundArt::PrewarmCrowd(MapName);

	for (FMapBundle& B : ResidentMaps)
	{
		if (B.Map == MapName)
		{
			B.LastUsed = Now;
			return;
		}
	}

	TArray<FSoftObjectPath> Paths;
	GatherMapDependencyPaths(MapName, Paths);

	// Also include tower base and chosen tower parts so the first build on this map never stalls.
	const FString BasePkg = TEXT("/Game/Art/Towers/Bases/TowerBase_") + MapName.ToString();
	if (FPackageName::DoesPackageExist(BasePkg)) Paths.Emplace(BasePkg + TEXT(".TowerBase_") + MapName.ToString());
	TArray<FString> TowerParts;
	for (const FName Kind : Towers) ATowerActor::ArtOf(Kind, TowerParts);
	for (const FString& Part : TowerParts)
	{
		if (FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Part))) Paths.Emplace(Part);
	}
	(void)CarName;

	if (Paths.IsEmpty()) return;
	FMapBundle Bundle;
	Bundle.Map = MapName;
	Bundle.LastUsed = Now;
	Bundle.AssetCount = Paths.Num();
	Bundle.Handle = UAssetManager::GetStreamableManager().RequestAsyncLoad(
		MoveTemp(Paths), FStreamableDelegate(), FStreamableManager::DefaultAsyncLoadPriority);
	ResidentMaps.Add(MoveTemp(Bundle));
	EvictOldMaps(CurrentWorldMap, ActivePrewarmMap);
	UE_LOG(LogTemp, Display, TEXT("QuickStart: prewarming map %s (%d assets) in background"), *MapName.ToString(), ResidentMaps.Last().AssetCount);
#else
	(void)MapName; (void)CarName; (void)Towers;
#endif
}

void FPhoneQuickStart::RememberMap(FName MapName)
{
#if !defined(WB_HARNESS)
	using namespace PhoneQuickStartLocal;
	if (!KeepMemory() || MapName.IsNone()) return;
	const double Now = FPlatformTime::Seconds();
	for (FMapBundle& B : ResidentMaps)
	{
		if (B.Map == MapName)
		{
			B.LastUsed = Now;
			return;
		}
	}
	TArray<FSoftObjectPath> Paths;
	GatherMapDependencyPaths(MapName, Paths);
	if (Paths.IsEmpty()) return;
	FMapBundle Bundle;
	Bundle.Map = MapName;
	Bundle.LastUsed = Now;
	Bundle.AssetCount = Paths.Num();
	Bundle.bShadersAsked = true; // Current map already asked for its shaders via normal load
	Bundle.Handle = UAssetManager::GetStreamableManager().RequestAsyncLoad(
		MoveTemp(Paths), FStreamableDelegate(), FStreamableManager::DefaultAsyncLoadPriority);
	ResidentMaps.Add(MoveTemp(Bundle));
	EvictOldMaps(CurrentWorldMap, ActivePrewarmMap);
#else
	(void)MapName;
#endif
}

void FPhoneQuickStart::RegisterMemoryReleaser(TFunction<void()> Fn)
{
	if (Fn) PhoneQuickStartLocal::MemoryReleasers.Add(MoveTemp(Fn));
}

void FPhoneQuickStart::ReleaseMemoryCache(const TCHAR* Reason)
{
	using namespace PhoneQuickStartLocal;
#if !defined(WB_HARNESS)
	int32 FreedMaps = 0;
	for (int32 i = ResidentMaps.Num() - 1; i >= 0; --i)
	{
		if (ResidentMaps[i].Map == CurrentWorldMap) continue;
		ResidentMaps.RemoveAt(i);
		++FreedMaps;
	}
	ActivePrewarmMap = NAME_None;
#else
	const int32 FreedMaps = 0;
#endif
	for (const TFunction<void()>& Fn : MemoryReleasers) if (Fn) Fn();
	UE_LOG(LogTemp, Display, TEXT("QuickStart: released resident caches (%s, freed %d maps, RAM %.0f MB)"),
		Reason ? Reason : TEXT("unknown"), FreedMaps, FPlatformMemory::GetStats().UsedPhysical / 1048576.0);
}

void FPhoneQuickStart::NoteTitlePainted()
{
	using namespace PhoneQuickStartLocal;
	if (bTitleMeasured) return;
	bTitleMeasured = true;
	const double Now = FPlatformTime::Seconds();
	if (FirstMapLoadedAt > 0.0) MapToTitleMs = (Now - FirstMapLoadedAt) * 1000.0;
	if (GStartTime > 0.0 && Now >= GStartTime) ColdToTitleMs = (Now - GStartTime) * 1000.0;
	else if (ModuleAt > 0.0) ColdToTitleMs = (Now - ModuleAt) * 1000.0;
	UE_LOG(LogTemp, Display, TEXT("QuickStart: Title ready in %.0f ms (boot->mod %.0f, mod->map %.0f, map->title %.0f)"),
		ColdToTitleMs, BootToModuleMs, ModuleToMapMs, MapToTitleMs);
}

void FPhoneQuickStart::NotePlayPressed(FName TargetMap, bool bSameMap)
{
	using namespace PhoneQuickStartLocal;
	LastPlayMap = TargetMap;
	PlayBeginAt = FPlatformTime::Seconds();
	bPlayTracking = true;
	bPlaySameMap = bSameMap;
	PlayWashMs = PlayMapLoadMs = PlayPrepMs = PlayFirstLookMs = PlayShaderMs = PlaySettleMs = PlayTotalMs = 0.0;
}

void FPhoneQuickStart::NoteRoundPrepDone(double PrepMs)
{
	if (PhoneQuickStartLocal::bPlayTracking) PlayPrepMs = PrepMs;
}

void FPhoneQuickStart::NoteSettleDone(double FirstLookMs, double ShaderMs, double SettleMs)
{
	if (PhoneQuickStartLocal::bPlayTracking)
	{
		PlayFirstLookMs = FirstLookMs;
		PlayShaderMs = ShaderMs;
		PlaySettleMs = SettleMs;
	}
}

void FPhoneQuickStart::NoteDrivingVisible()
{
	using namespace PhoneQuickStartLocal;
	if (!bPlayTracking || PlayBeginAt <= 0.0) return;
	bPlayTracking = false;
	PlayTotalMs = (FPlatformTime::Seconds() - PlayBeginAt) * 1000.0;
	UE_LOG(LogTemp, Display, TEXT("QuickStart: Play -> Driving (%s, same=%d) in %.0f ms (wash %.0f, map %.0f, prep %.0f, tex %.0f, pso %.0f, settle %.0f)"),
		*LastPlayMap.ToString(), bPlaySameMap ? 1 : 0, PlayTotalMs, PlayWashMs, PlayMapLoadMs, PlayPrepMs, PlayFirstLookMs, PlayShaderMs, PlaySettleMs);
}

void FPhoneQuickStart::NoteRestartBegin()
{
	PhoneQuickStartLocal::RestartBeginAt = FPlatformTime::Seconds();
}

void FPhoneQuickStart::NoteRestartEnd()
{
	using namespace PhoneQuickStartLocal;
	if (RestartBeginAt <= 0.0) return;
	LastRestartMs = (FPlatformTime::Seconds() - RestartBeginAt) * 1000.0;
	RestartBeginAt = 0.0;
	UE_LOG(LogTemp, Display, TEXT("QuickStart: same-map Restart in %.0f ms"), LastRestartMs);
}

void FPhoneQuickStart::NoteGarageOpenBegin()
{
	PhoneQuickStartLocal::GarageOpenAt = FPlatformTime::Seconds();
}

void FPhoneQuickStart::NoteGaragePainted()
{
	using namespace PhoneQuickStartLocal;
	if (GarageOpenAt <= 0.0) return;
	GarageOpenMs = (FPlatformTime::Seconds() - GarageOpenAt) * 1000.0;
	GarageOpenAt = 0.0;
	UE_LOG(LogTemp, Display, TEXT("QuickStart: Garage opened in %.1f ms"), GarageOpenMs);
}

void FPhoneQuickStart::NoteGaragePortraitDone(double Ms)
{
	GaragePortraitMs = Ms;
}

void FPhoneQuickStart::NoteGarageBackBegin()
{
	PhoneQuickStartLocal::GarageBackAt = FPlatformTime::Seconds();
}

void FPhoneQuickStart::NoteGarageBackPainted()
{
	using namespace PhoneQuickStartLocal;
	if (GarageBackAt <= 0.0) return;
	GarageBackMs = (FPlatformTime::Seconds() - GarageBackAt) * 1000.0;
	GarageBackAt = 0.0;
}

FString FPhoneQuickStart::SummaryLine()
{
	return FString::Printf(TEXT("%s · Title %.2fs · Play %.2fs · Restart %.2fs · Resume %.0fms"),
		On() ? TEXT("ON") : TEXT("OFF"), ColdToTitleMs / 1000.0, PlayTotalMs / 1000.0, LastRestartMs / 1000.0, LastResumeMs);
}

FString FPhoneQuickStart::PrewarmStatus()
{
#if !defined(WB_HARNESS)
	using namespace PhoneQuickStartLocal;
	if (ResidentMaps.IsEmpty()) return TEXT("None yet");
	TArray<FString> Parts;
	for (const FMapBundle& B : ResidentMaps)
	{
		int32 Here = 0, All = B.AssetCount;
		if (B.Handle.IsValid()) B.Handle->GetLoadedCount(Here, All);
		Parts.Add(FString::Printf(TEXT("%s %d/%d"), *B.Map.ToString(), Here, All));
	}
	return FString::Join(Parts, TEXT(", "));
#else
	return TEXT("Harness");
#endif
}

int32 FPhoneQuickStart::ResidentMapCount()
{
#if !defined(WB_HARNESS)
	return PhoneQuickStartLocal::ResidentMaps.Num();
#else
	return 0;
#endif
}
