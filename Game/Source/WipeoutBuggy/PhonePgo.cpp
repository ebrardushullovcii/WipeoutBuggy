#include "CoreMinimal.h"

/**
 * Profile-Guided Optimization (PGO) raw profile writer for iOS builds using the installed UE 5.9 engine.
 *
 * Why this exists: UBT supports -PGOProfile / -PGOOptimize on iOS for our game C++ module (WipeoutBuggy),
 * passing -fprofile-generate / -fprofile-use via ClangToolChain and defining ENABLE_PGO_PROFILE=1.
 * However, the installed engine's precompiled Core library was built with ENABLE_PGO_PROFILE=0, so
 * Engine/Source/Runtime/Core/Private/IOS/IOSPlatformPGO.cpp is compiled out! Without a game-side writer,
 * LLVM's default atexit handler tries to write default.profraw inside the read-only .app bundle and fails.
 *
 * Compiled to nothing (0 bytes) unless built with -PGOProfile on iOS. See Game/Tools/pgo-ios.sh.
 */
#if PLATFORM_IOS && ENABLE_PGO_PROFILE && !defined(WB_HARNESS)
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Paths.h"
#include <atomic>

extern "C" void __llvm_profile_set_filename(const char* Name);
extern "C" int __llvm_profile_write_file(void);
extern "C" void __llvm_profile_reset_counters(void);

namespace PhonePgoLocal
{
	static std::atomic<int32> DumpIndex{ 0 };

	static FString OutputDir()
	{
		FString Dir = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("PGO")));
		Dir = IFileManager::Get().ConvertToAbsolutePathForExternalAppForWrite(*Dir);
		IFileManager::Get().MakeDirectory(*Dir, true);
		return Dir;
	}

	static FString NextFilePath()
	{
		const int32 Seq = DumpIndex.fetch_add(1, std::memory_order_relaxed) + 1;
		return FPaths::Combine(OutputDir(), FString::Printf(TEXT("WipeoutBuggy-%03d.profraw"), Seq));
	}

	static void DumpNow(const TCHAR* Reason)
	{
		const FString FilePath = NextFilePath();
		FTCHARToUTF8 Utf8(*FilePath);
		__llvm_profile_set_filename(Utf8.Get());
		const int Res = __llvm_profile_write_file();
		if (Res == 0)
		{
			UE_LOG(LogTemp, Display, TEXT("PhonePgo: wrote %s (%s)"), *FilePath, Reason);
			__llvm_profile_reset_counters();
		}
		else
		{
			UE_LOG(LogTemp, Error, TEXT("PhonePgo: failed (%d) writing %s (%s)"), Res, *FilePath, Reason);
		}
	}

	static void Init()
	{
		// Point LLVM's default atexit dump at the writable Saved/PGO directory right away.
		const FString ExitPath = FPaths::Combine(OutputDir(), TEXT("WipeoutBuggy-exit.profraw"));
		FTCHARToUTF8 Utf8(*ExitPath);
		__llvm_profile_set_filename(Utf8.Get());
		UE_LOG(LogTemp, Display, TEXT("PhonePgo: active, writing profiles to %s"), *OutputDir());

		FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([] { DumpNow(TEXT("background")); });
		FCoreDelegates::ApplicationWillTerminateDelegate.AddLambda([] { DumpNow(TEXT("terminate")); });

		IConsoleManager::Get().RegisterConsoleCommand(
			TEXT("wb.pgo.dump"),
			TEXT("Write a PGO .profraw file into Saved/PGO right now and reset counters."),
			FConsoleCommandDelegate::CreateLambda([] { DumpNow(TEXT("console")); }),
			ECVF_Default);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddStatic(&Init);
	});
}
#endif
