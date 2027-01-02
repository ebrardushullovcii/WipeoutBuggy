#include "FirstStart.h"
#include "FrameBlackBox.h"
#include "FrameCost.h"
#include "GameFirst.h"
#if PLATFORM_WINDOWS && !defined(WB_HARNESS)
#include "LegacyPad.h"
#endif
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformStackWalk.h"
#include "HAL/PlatformProcess.h"
#if PLATFORM_WINDOWS && UE_BUILD_SHIPPING
#include "Misc/DelayedAutoRegister.h"
#endif
#include "HAL/PlatformTime.h"
#include "LoadBook.h"
#include "PhoneQuickStart.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "OldCard.h"
#include "PlayLog.h"
#include "Problems.h"
#if PLATFORM_IOS
#include "RHIGlobals.h"
#endif
#include "SafeFile.h"
#include "SoundFile.h"
#include "SpeedSwitches.h"

namespace ShippingSupport
{
#if PLATFORM_WINDOWS && UE_BUILD_SHIPPING
	// UE sets the project name and command line before this callback. Module startup is too late:
	// by then the engine has already cached the directory containing GameUserSettings.ini.
	static FDelayedAutoRegisterHelper ChooseSaved(EDelayedRegisterRunPhase::StartOfEnginePreInit, []
	{
		FCoreDelegates::OnOutputDevicesInit.AddLambda([]
		{
			const TCHAR* Line = FCommandLine::Get();
			FString Given;
			if (FParse::Value(Line, TEXT("UserDir="), Given) && !Given.IsEmpty()) return;
			if (UPlayLog::ForOthers())
			{
				const FString Root = FPaths::Combine(FPlatformProcess::UserSettingsDir(), FSafeFile::ProfileName());
				FCommandLine::Append(*FString::Printf(TEXT(" -UserDir=\"%s\""), *Root));
			}
			else if (!FParse::Param(Line, TEXT("NotInstalled")) && !FParse::Param(Line, TEXT("SaveToUserDir")))
				FCommandLine::Append(TEXT(" -NotInstalled"));
		});
	});
#endif

	// Unreal skips -ExecCmds=, -vsync and -novsync in Shipping; apply CVar overrides so speed tests and tools work identically.
	static void ApplyCmdLine()
	{
		const TCHAR* CmdLine = FCommandLine::Get();
		if (FParse::Param(CmdLine, TEXT("novsync")))
		{
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync")))
				Var->Set(TEXT("0"), ECVF_SetByConsole);
		}
		else if (FParse::Param(CmdLine, TEXT("vsync")))
		{
			if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.VSync")))
				Var->Set(TEXT("1"), ECVF_SetByConsole);
		}

		FString ExecStr;
		if (!FParse::Value(CmdLine, TEXT("ExecCmds="), ExecStr, false)) return;
		ExecStr = ExecStr.TrimQuotes();

		TArray<FString> Entries;
		ExecStr.ParseIntoArray(Entries, TEXT(","), true);
		for (const FString& RawEntry : Entries)
		{
			TArray<FString> SubEntries;
			RawEntry.ParseIntoArray(SubEntries, TEXT(";"), true);
			for (const FString& Sub : SubEntries)
			{
				FString Trimmed = Sub.TrimStartAndEnd();
				if (Trimmed.IsEmpty()) continue;

				FString VarName, VarVal;
				if (!Trimmed.Split(TEXT(" "), &VarName, &VarVal))
				{
					if (!Trimmed.Split(TEXT("="), &VarName, &VarVal)) continue;
				}
				VarName.TrimStartAndEndInline();
				VarVal.TrimStartAndEndInline();
				if (VarName.IsEmpty() || VarVal.IsEmpty()) continue;

				if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(*VarName))
				{
#if UE_BUILD_SHIPPING
					if (Var->TestFlags(ECVF_ReadOnly) || Var->TestFlags(ECVF_Cheat)) continue;
#endif
					Var->Set(*VarVal, ECVF_SetByConsole);
					if (VarName.Equals(TEXT("sg.ResolutionQuality"), ESearchCase::IgnoreCase))
					{
						const float QualityPct = FCString::Atof(*VarVal);
						if (QualityPct > 0.f)
						{
							if (IConsoleVariable* SpVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))
								SpVar->Set(FMath::Clamp(QualityPct, 10.f, 200.f), ECVF_SetByScalability);
						}
					}
				}
			}
		}
	}

#if UE_BUILD_SHIPPING
	static void AfterEngineInit()
	{
		ApplyCmdLine();
		FString File;
		if (FParse::Value(FCommandLine::Get(), TEXT("abslog="), File) && !File.IsEmpty())
		{
			const FString Line = FString::Printf(TEXT("WipeoutBuggy: Engine is initialized (Shipping), version %s, friends %d\n"),
				*UPlayLog::GameVersion(), UPlayLog::ForFriends());
			FFileHelper::SaveStringToFile(Line, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
		}
	}
#endif

	// UE_LOG is compiled out in Shipping, so write a readable summary and stack trace on crash.
	// Friends get no debug file, so the stack is only addresses there, and Windows moves the program at every start. WriteCrash's own address says how far:
	// its place in the .pdb of that build, compared with this line, turns every other address into a place in the code.
	static void WriteCrash()
	{
		static bool bWritten = false;
		if (bWritten) return;
		bWritten = true;

		const FString Stamp = FDateTime::UtcNow().ToString(TEXT("%Y-%m-%d_%H-%M-%S"));
		const FString Hist = (GErrorHist[0] != TEXT('\0')) ? FString(GErrorHist).TrimStartAndEnd() : FString(TEXT("Unhandled crash in Shipping build"));

		ANSICHAR StackBuf[16384] = {};
		FPlatformStackWalk::StackWalkAndDump(StackBuf, UE_ARRAY_COUNT(StackBuf), 1);

		const FString Report = FString::Printf(
			TEXT("Fatal error: %s\nTimeUTC: %s\nWhere: %s\nCommandLine: %s\nWriteCrash: 0x%016llx\n[Callstack]\n%s\n"),
			*Hist, *Stamp, FProblems::Where, FCommandLine::Get(), uint64(reinterpret_cast<UPTRINT>(&WriteCrash)), ANSI_TO_TCHAR(StackBuf));

		FString AbsLog;
		if (FParse::Value(FCommandLine::Get(), TEXT("abslog="), AbsLog) && !AbsLog.IsEmpty())
		{
			AbsLog = AbsLog.TrimQuotes();
			IFileManager::Get().MakeDirectory(*FPaths::GetPath(AbsLog), true);
			FFileHelper::SaveStringToFile(Report, *AbsLog, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
		}

		const FString CrashDir = FPaths::ProjectSavedDir() / TEXT("Crashes");
		IFileManager::Get().MakeDirectory(*CrashDir, true);
		const FString CrashFile = CrashDir / FString::Printf(TEXT("ShippingCrash_%s.txt"), *Stamp);
		FFileHelper::SaveStringToFile(Report, *CrashFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}
}

class FWipeoutBuggyModule : public FDefaultGameModuleImpl
{
	FDelegateHandle BeginFrame;
	FDelegateHandle PostEngineInit;
	FDelegateHandle SystemError;
	FDelegateHandle CrashTest;

public:
	virtual void StartupModule() override
	{
#if PLATFORM_IOS
		// Unreal takes 8192 for every iPhone, but all that can run this game draw 16384. The finale keeps its movements in a picture 9565 high.
		GMaxTextureDimensions = FMath::Max<int32>(GMaxTextureDimensions, 16384);
#endif
		FSoundFile::Begin();
		FOldCard::Check();
		FFirstStart::Look();
		FFrameBlackBox::RegisterDelegates();
		FPhoneQuickStart::Begin();
		FLoadBook::Begin();
		FGameFirst::Begin();
		BeginFrame = FCoreDelegates::OnBeginFrame.AddLambda([]
		{
			FFrameCost::NextFrame();
			FSpeedLab::NextFrame();
#if PLATFORM_WINDOWS && !defined(WB_HARNESS)
			LegacyPad::Tick();
#endif
		});
		// -CrashAfter=20 stops the game the hard way after that many seconds, also in Shipping. The only way to see what a crash leaves behind for a friend's problem report.
		// Never by accident: it needs a test's own -ProfileDir= as well, and the copy that make_zip.py packs for friends doesn't do it at all.
		FString TestFolder;
		if (float After = 0.f; FParse::Value(FCommandLine::Get(), TEXT("CrashAfter="), After) && After > 0.f && FParse::Value(FCommandLine::Get(), TEXT("ProfileDir="), TestFolder) && !UPlayLog::ForOthers())
			CrashTest = FCoreDelegates::OnBeginFrame.AddLambda([After, Began = FPlatformTime::Seconds()]
			{
				if (FPlatformTime::Seconds() - Began < After) return;
				volatile int32* Nowhere = nullptr;
				*Nowhere = 1;
			});
#if UE_BUILD_SHIPPING
		ShippingSupport::ApplyCmdLine();
		PostEngineInit = FCoreDelegates::GetOnPostEngineInit().AddStatic(&ShippingSupport::AfterEngineInit);
		SystemError = FCoreDelegates::OnHandleSystemError.AddStatic(&ShippingSupport::WriteCrash);
#else
		(void)&ShippingSupport::ApplyCmdLine;
		(void)&ShippingSupport::WriteCrash;
#endif
	}

	virtual void ShutdownModule() override
	{
		FCoreDelegates::OnBeginFrame.Remove(BeginFrame);
#if PLATFORM_WINDOWS && !defined(WB_HARNESS)
		LegacyPad::Shutdown();
#endif
		if (PostEngineInit.IsValid()) FCoreDelegates::GetOnPostEngineInit().Remove(PostEngineInit);
		if (SystemError.IsValid()) FCoreDelegates::OnHandleSystemError.Remove(SystemError);
		if (CrashTest.IsValid()) FCoreDelegates::OnBeginFrame.Remove(CrashTest);
		FGameFirst::End();
		FLoadBook::End();
		FPhoneQuickStart::End();
		FFrameBlackBox::UnregisterDelegates();
	}
};

IMPLEMENT_PRIMARY_GAME_MODULE(FWipeoutBuggyModule, WipeoutBuggy, "WipeoutBuggy");
