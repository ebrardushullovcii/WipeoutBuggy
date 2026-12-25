// -SettingsTest: do Fast mode, the speed switches, sun shadows, soft spots and the cascades for low quality give every engine setting back, in any order?
//
// They share settings (FSharedSettings). This switches them on and off in the orders that used to leave settings wrong, all in one
// game and one after the other, so each order also starts from what the one before left. After each it compares every "r.", "wb.",
// "foliage." and "grass." setting and every switch with the fresh start, and names what differs.
//
//   <level> -game -SettingsTest [-nullrhi]     "SettingsTest: all 32 checks clean" and exit code 0, or the settings that differ and exit code 1
//
// It needs no picture. To add an order, add a line to Orders below.
//
//   <level> -game -SettingsTest=QuitAtLow      sets F1's "Overall quality preset" to Low and ends the game the way a player quits. Unreal saves the quality
//                                              levels at that moment, so look at [ScalabilityGroups] in Saved/Config/<platform>/GameUserSettings.ini afterwards:
//                                              the player's own levels belong there, and the log names each one that was put back.
#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "FastMode.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "QualityShadows.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "SunShadows.h"

namespace SettingsTestLocal
{
	using FSnap = TMap<FString, FString>;

	static FSnap Take()
	{
		FSnap Snap;
		for (const TCHAR* Start : { TEXT("r."), TEXT("wb."), TEXT("foliage."), TEXT("grass.") })
		{
			IConsoleManager::Get().ForEachConsoleObjectThatStartsWith(FConsoleObjectVisitor::CreateLambda([&Snap](const TCHAR* Name, IConsoleObject* Object)
			{
				if (const IConsoleVariable* Var = Object->AsVariable()) Snap.Add(Name, Var->GetString());
			}), Start);
		}
		for (const FSpeedSwitch& Sw : FSpeedSwitches::All()) Snap.Add(TEXT("switch ") + Sw.Key.ToString(), FString::FromInt(Sw.Now));
		Snap.Add(TEXT("sun shadows kept"), FSunShadows::bKeepStill ? TEXT("1") : TEXT("0"));
		Snap.Add(TEXT("sun shadows near"), FString::FromInt(int32(FSunShadows::NearOnlyMode)));
		Snap.Add(TEXT("sun shadows frozen"), FSunShadows::bKeepMapFrozen ? TEXT("1") : TEXT("0"));
		Snap.Add(TEXT("sun shadows shapes"), FSunShadows::bBigProxies ? TEXT("1") : TEXT("0"));
		Snap.Add(TEXT("sun shadows size"), FString::FromInt(FSunShadows::Resolution));
		return Snap;
	}

	static int32 Checks = 0, Failed = 0;

	static void Check(const TCHAR* What, const FSnap& Should, bool bSwitchesToo = true)
	{
		const FSnap Is = Take();
		int32 Differ = 0;
		for (const TPair<FString, FString>& Pair : Should)
		{
			if (!bSwitchesToo && Pair.Key.StartsWith(TEXT("switch "))) continue;
			const FString* Value = Is.Find(Pair.Key);
			if (!Value || *Value == Pair.Value) continue;
			++Differ;
			UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s: %s is %s, should be %s"), What, *Pair.Key, **Value, *Pair.Value);
		}
		++Checks;
		if (Differ) { ++Failed; UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s: %d settings differ"), What, Differ); }
		else { UE_LOG(LogTemp, Display, TEXT("SettingsTest: %s: clean"), What); }
	}

	static void Fast(bool bOn) { FFastMode::SetEnabled(bOn); }
	static void All(bool bOn) { FSpeedSwitches::SetAllPerfOff(!bOn); }
	static void Sun(bool bOn) { FSunShadows::SetKeepStill(bOn); }
	static void Switch(FName Key, int32 Choice)
	{
		for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == Key) FSpeedSwitches::Set(Sw, Choice);
	}
	/** F1's "OPT ALL". */
	static void OptAll(bool bOn) { Switch("AllOpts", bOn ? 0 : 1); }
	static void Soft(bool bOn) { Switch("SoftSpots", bOn ? 1 : 0); }
	/** The quality preset. 0 is the player's own, 3 is Low. The kind of shadow follows in the next picture, and here at once. */
	static void Preset(int32 Choice) { Switch("Preset", Choice); FQualityShadows::Refresh(); }
	static void LowCascades(bool bOn) { Switch("LowCascades", bOn ? 1 : 0); }

	/** Is it this kind of shadow now? 0 is cascades, 1 the virtual ones. */
	static void Kind(const TCHAR* What, int32 Should)
	{
		FQualityShadows::Refresh();
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable"));
		const int32 Is = Var ? Var->GetInt() : -1;
		++Checks;
		if (Is != Should) { ++Failed; UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s: r.Shadow.Virtual.Enable is %d, should be %d"), What, Is, Should); }
		else { UE_LOG(LogTemp, Display, TEXT("SettingsTest: %s: clean"), What); }
	}

	static void Run()
	{
		if (FFastMode::IsEnabled()) UE_LOG(LogTemp, Warning, TEXT("SettingsTest: Fast mode is on at the start, so the start isn't the player's own settings"));
		if (const IConsoleVariable* Quality = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ShadowQuality")); Quality && Quality->GetInt() < 2)
			UE_LOG(LogTemp, Warning, TEXT("SettingsTest: this computer's own shadow quality is Low or Medium, so the checks of the cascades fail. Set it to High or Ultra first"));
		const FSnap Start = Take();

		// What each gives alone, for the orders that stop halfway.
		Fast(true); const FSnap FastAlone = Take(); Fast(false);
		Check(TEXT("Fast on, Fast off"), Start);
		All(false); const FSnap OffAlone = Take(); All(true);
		Check(TEXT("all speed work off, all on"), Start);

		struct FOrder { const TCHAR* Name; TFunction<void()> Do; };
		const FOrder Orders[] =
		{
			{ TEXT("Fast on, all off, Fast off, all on"), [&] { Fast(true); All(false); Fast(false); Check(TEXT("Fast on, all off, Fast off: the same as all off alone"), OffAlone); All(true); } },
			{ TEXT("all off, Fast on, all on, Fast off"), [&] { All(false); Fast(true); All(true); Check(TEXT("all off, Fast on, all on: the same as Fast alone"), FastAlone, false); Fast(false); } },
			{ TEXT("OPT ALL off, OPT ALL on"), [] { OptAll(false); OptAll(true); } },
			{ TEXT("Fast on, OPT ALL off, Fast off, OPT ALL on"), [] { Fast(true); OptAll(false); Fast(false); OptAll(true); } },
			{ TEXT("OPT ALL off, Fast on, OPT ALL on, Fast off"), [] { OptAll(false); Fast(true); OptAll(true); Fast(false); } },
			{ TEXT("sun shadows on, sun shadows off"), [] { Sun(true); Sun(false); } },
			{ TEXT("sun shadows on, Fast on, sun shadows off, Fast off"), [] { Sun(true); Fast(true); Sun(false); Fast(false); } },
			{ TEXT("Fast on, sun shadows on, Fast off, sun shadows off"), [] { Fast(true); Sun(true); Fast(false); Sun(false); } },
			{ TEXT("sun shadows on, all off, sun shadows off, all on"), [] { Sun(true); All(false); Sun(false); All(true); } },
			{ TEXT("all off, sun shadows on, all on, sun shadows off"), [] { All(false); Sun(true); All(true); Sun(false); } },
			{ TEXT("soft spots on, soft spots off"), [] { Soft(true); Soft(false); } },
			{ TEXT("soft spots on, Fast on, soft spots off, Fast off"), [] { Soft(true); Fast(true); Soft(false); Fast(false); } },
			{ TEXT("Fast on, soft spots on, Fast off, soft spots off"), [] { Fast(true); Soft(true); Fast(false); Soft(false); } },
			{ TEXT("quality preset Low, back to the player's own"), [] { Switch("Preset", 3); Switch("Preset", 0); } },
			{ TEXT("quality preset Low, Fast on, preset back, Fast off"), [] { Switch("Preset", 3); Fast(true); Switch("Preset", 0); Fast(false); } },
			{ TEXT("cascades for Low on, Low, Medium, High, Low, back to the player's own, off"), []
				{
					Preset(3); Kind(TEXT("Low without the switch: virtual shadows, as before"), 1);
					LowCascades(true); Kind(TEXT("Low with the switch: cascades"), 0);
					Preset(2); Kind(TEXT("Medium with the switch: cascades"), 0);
					Preset(1); Kind(TEXT("High with the switch: virtual shadows are back"), 1);
					Preset(3); Kind(TEXT("Low again: cascades"), 0);
					Preset(0); LowCascades(false);
				} },
			{ TEXT("cascades for Low on, Low, Fast on, Fast off, back, off"), []
				{
					const int32 Own = FFastMode::ShadowPreset;
					Preset(3); LowCascades(true);
					FFastMode::ShadowPreset = 4; Fast(true); Kind(TEXT("Fast mode with virtual shadows at Low: they stay virtual"), 1);
					Fast(false); Kind(TEXT("Fast mode off at Low: cascades again"), 0);
					FFastMode::ShadowPreset = Own;
					LowCascades(false); Kind(TEXT("the switch off at Low: virtual shadows are back"), 1);
					Preset(0);
				} },
			{ TEXT("cascades for Low on, Low, sun shadows on, sun shadows off, back, off"), []
				{
					Preset(3); LowCascades(true); Sun(true); Preset(0); Kind(TEXT("sun shadows keep their cascades at the player's own quality"), 0);
					Sun(false); Kind(TEXT("sun shadows off: virtual shadows are back"), 1);
					LowCascades(false);
				} },
		};
		for (const FOrder& Order : Orders)
		{
			Order.Do();
			Check(Order.Name, Start);
			if (FSharedSettings::Held() != 0)
			{
				++Failed;
				UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s: everything is off, but %s"), Order.Name, *FSharedSettings::Summary());
				FSharedSettings::Tell();
			}
		}

		if (Failed) { UE_LOG(LogTemp, Error, TEXT("SettingsTest: %d of %d checks FAILED"), Failed, Checks); }
		else { UE_LOG(LogTemp, Display, TEXT("SettingsTest: all %d checks clean"), Checks); }
		FPlatformMisc::RequestExitWithStatus(false, Failed ? 1 : 0);
	}

	static bool Tick(float)
	{
		// Two seconds into the level, when its own settings and the saved F1 lines are in.
		static int32 Frames = 0;
		if (!GWorld || !GWorld->HasBegunPlay() || ++Frames < 120) return true;
		FString Mode;
		if (FParse::Value(FCommandLine::Get(), TEXT("SettingsTest="), Mode) && Mode.Equals(TEXT("QuitAtLow"), ESearchCase::IgnoreCase))
		{
			Switch("Preset", 3);
			UE_LOG(LogTemp, Display, TEXT("SettingsTest: quitting at quality preset Low, %s"), *FSharedSettings::Summary());
			FPlatformMisc::RequestExit(false);
		}
		else Run();
		return false;
	}

	static void Start()
	{
		FString Mode;
		if (FParse::Param(FCommandLine::Get(), TEXT("SettingsTest")) || FParse::Value(FCommandLine::Get(), TEXT("SettingsTest="), Mode)) FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
