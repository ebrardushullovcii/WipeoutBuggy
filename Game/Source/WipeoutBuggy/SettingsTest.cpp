// -SettingsTest: do Fast mode, the speed switches, sun shadows, soft spots, look 1 and the cascades for low quality give every engine setting back, in any order?
//
// They share settings (FSharedSettings). This switches them on and off in the orders that used to leave settings wrong, all in one
// game and one after the other, so each order also starts from what the one before left. After each it compares every "r.", "wb.",
// "foliage." and "grass." setting and every switch with the fresh start, and names what differs.
//
//   <level> -game -SettingsTest [-nullrhi]     "SettingsTest: all 87 checks clean" and exit code 0, or the settings that differ and exit code 1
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
#include "HiddenChoice.h"
#include "LookOne.h"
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

	static void Fast(bool bOn) { FFastMode::SetEnabled(bOn); FLookOne::Refresh(); }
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
	static void Preset(int32 Choice) { Switch("Preset", Choice); FQualityShadows::Refresh(); FLookOne::Refresh(); }
	static void Look(bool bOn) { Switch("LookOne", bOn ? 2 : 1); }
	/** On, unless somebody says otherwise. */
	static void LookAsItComes() { Switch("LookOne", 0); }
	static void Is(const TCHAR* What, const TCHAR* Setting, int32 Should)
	{
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Setting);
		const int32 Value = Var ? Var->GetInt() : -999;
		++Checks;
		if (Value != Should) { ++Failed; UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s: %s is %d, should be %d"), What, Setting, Value, Should); }
		else { UE_LOG(LogTemp, Display, TEXT("SettingsTest: %s, %s: clean"), What, Setting); }
	}
	/** Everything look 1 is made of, the way it was measured. */
	static void IsLook(const TCHAR* What)
	{
		Is(What, TEXT("r.Shadow.Virtual.Enable"), 0);
		Is(What, TEXT("r.Shadow.LODDistanceFactor"), 1); // finer far shadows
		Is(What, TEXT("r.VRS.NaniteEmitGBuffer"), 1);
		Is(What, TEXT("r.Nanite.Streaming.GPURequestsBufferMinSize"), 4096);
		Is(What, TEXT("r.HZBOcclusion"), 1);
		Is(What, TEXT("r.AmbientOcclusionLevels"), 1);
	}
	/** Who skips hidden things: the three settings always go together. */
	static void IsHidden(const TCHAR* What, bool bAsk)
	{
		Is(What, TEXT("r.AllowOcclusionQueries"), bAsk);
		Is(What, TEXT("r.InstanceCulling.OcclusionCull"), !bAsk);
		Is(What, TEXT("r.GTSyncType"), !bAsk);
	}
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
		if (const IConsoleVariable* Quality = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ShadowQuality")); Quality && Quality->GetInt() < 3)
			UE_LOG(LogTemp, Warning, TEXT("SettingsTest: this computer's own quality isn't Ultra, so the checks of look 1 and of the cascades fail. Set it to Ultra first"));
		// Look 1 comes with every quality. Everything else is compared without it.
		Look(false);
		const FSnap Start = Take();

		// Who skips hidden things: the card alone, also for everybody whose saved F1 line says 1 or 2 from before that was the start.
		IsHidden(TEXT("the start"), false);
		for (const int32 Saved : { 1, 2 }) { FHiddenChoice::Set(Saved); IsHidden(TEXT("an older saved choice"), false); }
		Check(TEXT("older saved choices change nothing"), Start);
		FHiddenChoice::Set(FHiddenChoice::Ask); IsHidden(TEXT("asking by hand"), true);
		Fast(true); FHiddenChoice::Set(FHiddenChoice::Get()); Fast(false); IsHidden(TEXT("asking by hand, Fast on and off"), true);
		FHiddenChoice::Set(FHiddenChoice::CardAlone); Check(TEXT("asking by hand and back"), Start);
		Switch("AskHidden", 1); IsHidden(TEXT("the speed switch AskHidden"), true);
		++Checks;
		if (FHiddenChoice::Get() != FHiddenChoice::CardAlone) { ++Failed; UE_LOG(LogTemp, Error, TEXT("SettingsTest: the speed switch AskHidden would be saved as the player's own choice")); }
		Switch("AskHidden", 0); Check(TEXT("AskHidden on and off"), Start);

		// What each gives alone, for the orders that stop halfway.
		Fast(true); const FSnap FastAlone = Take(); Fast(false);
		Check(TEXT("Fast on, Fast off"), Start);
		All(false); const FSnap OffAlone = Take(); All(true);
		Check(TEXT("all speed work off, all on"), Start);

		Look(true); const FSnap LookAlone = Take(); IsLook(TEXT("look 1")); Look(false);
		Check(TEXT("look 1 on, look 1 off"), Start);

		LookAsItComes(); IsLook(TEXT("Ultra as the game comes"));
		// High, Medium and Low have it too, and each asks for less than the one above it: a lower quality must never be slower.
		const auto Reach = [] { return FSunShadows::ProfileFor(GWorld, 45.f).DynamicDistanceCm; };
		const auto Number = [](const TCHAR* Setting) { const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Setting); return Var ? Var->GetFloat() : -1.f; };
		const auto Dots = [&Number] { const float Wide = Number(TEXT("r.Shadow.MaxCSMResolution")); return Number(TEXT("r.Shadow.CSM.MaxCascades")) * Wide * Wide; };
		float ReachAbove = Reach(), DotsAbove = Dots(), SmallAbove = Number(TEXT("r.Shadow.RadiusThreshold"));
		for (const int32 Lower : { 1, 2, 3 })
		{
			const FString Name = FString::Printf(TEXT("preset %d as the game comes"), Lower);
			Preset(Lower);
			if (Lower < 3) IsLook(*Name);
			else { Is(*Name, TEXT("r.Shadow.Virtual.Enable"), 0); Is(*Name, TEXT("r.HZBOcclusion"), 1); }
			const float ReachNow = Reach(), DotsNow = Dots(), SmallNow = Number(TEXT("r.Shadow.RadiusThreshold"));
			const bool bLess = ReachNow < ReachAbove && DotsNow <= DotsAbove && SmallNow > SmallAbove;
			++Checks; if (!bLess) ++Failed;
			const FString Says = FString::Printf(TEXT("SettingsTest: %s: shadows reach %.0f m, %.1f million dots, small things from %.3f: %s"), *Name, ReachNow / 100.f, DotsNow / 1.e6f, SmallNow, bLess ? TEXT("clean") : TEXT("NOT less than the quality above"));
			if (bLess) { UE_LOG(LogTemp, Display, TEXT("%s"), *Says); } else { UE_LOG(LogTemp, Error, TEXT("%s"), *Says); }
			ReachAbove = ReachNow; DotsAbove = DotsNow; SmallAbove = SmallNow;
		}
		Preset(0);
		IsLook(TEXT("back at Ultra")); Fast(true); Check(TEXT("Fast has no look 1"), FastAlone, false); Fast(false);

		// What the player set by hand in F1 stays, and look 1 comes back once it's as it was.
		for (const TPair<const TCHAR*, const TCHAR*>& Hand : { TPair<const TCHAR*, const TCHAR*>{ TEXT("r.AmbientOcclusionLevels"), TEXT("-1") }, { TEXT("r.Shadow.RadiusThreshold"), TEXT("0.05") } })
		{
			const FString Own = Start.FindRef(Hand.Key);
			const auto Now = [&Hand] { return IConsoleManager::Get().FindConsoleVariable(Hand.Key)->GetFloat(); };
			const auto Say = [&](const TCHAR* When, bool bGood) { ++Checks; if (bGood) { UE_LOG(LogTemp, Display, TEXT("SettingsTest: %s by hand, %s: clean"), Hand.Key, When); } else { ++Failed; UE_LOG(LogTemp, Error, TEXT("SettingsTest: %s by hand, %s: is %f"), Hand.Key, When, Now()); } };
			const auto Set = [&Hand](const TCHAR* Value) { FSharedSettings::SetOwn(Hand.Key, Value); FLookOne::Refresh(); FSunShadows::RefreshAllWorlds(false); };
			const float By = FCString::Atof(Hand.Value), With = Now();
			Say(TEXT("shows the player's own"), FSharedSettings::Own(Hand.Key, TEXT("")) == Own);
			Set(Hand.Value); Say(TEXT("counts at once"), FMath::IsNearlyEqual(Now(), By));
			Look(false); Say(TEXT("look 1 off"), FMath::IsNearlyEqual(Now(), By));
			LookAsItComes(); Say(TEXT("look 1 on"), FMath::IsNearlyEqual(Now(), By));
			Fast(true); Fast(false); Say(TEXT("Fast on and off"), FMath::IsNearlyEqual(Now(), By));
			Set(*Own); Say(TEXT("set back: look 1's again"), FMath::IsNearlyEqual(Now(), With));
		}
		Look(false); Check(TEXT("set by hand and back, look 1 off"), Start);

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
			{ TEXT("look 1 on, Low, Medium, back, off"), [&]
				{
					Look(true);
					Preset(3); Is(TEXT("look 1 at Low: no dark corners, as before"), TEXT("r.AmbientOcclusionLevels"), 0);
					Is(TEXT("look 1 at Low"), TEXT("r.HZBOcclusion"), 1); Is(TEXT("look 1 at Low"), TEXT("r.Shadow.Virtual.Enable"), 0);
					Preset(2); IsLook(TEXT("look 1 at Medium"));
					Preset(0); Check(TEXT("look 1, Low, back: the same as look 1 alone"), LookAlone); Look(false);
				} },
			{ TEXT("look 1 on, Fast on, look 1 off, Fast off"), [&] { Look(true); Fast(true); Check(TEXT("look 1 on, Fast on: the same as Fast alone"), FastAlone, false); Look(false); Fast(false); } },
			{ TEXT("Fast on, look 1 on, Fast off, look 1 off"), [&] { Fast(true); Look(true); Fast(false); Check(TEXT("Fast on, look 1 on, Fast off: the same as look 1 alone"), LookAlone); Look(false); } },
			{ TEXT("sun shadows on, look 1 on, sun shadows off, look 1 off"), [&] { Sun(true); Look(true); Sun(false); Check(TEXT("sun shadows on, look 1 on, sun shadows off: the same as look 1 alone"), LookAlone); Look(false); } },
			{ TEXT("look 1 on, all off, look 1 off, all on"), [&] { Look(true); All(false); Look(false); Check(TEXT("look 1 on, all off, look 1 off: the same as all off alone"), OffAlone); All(true); } },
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
