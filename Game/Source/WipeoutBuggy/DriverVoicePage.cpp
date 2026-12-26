// F1 lines for the driver's voice, on the page about sound. See DriverVoice.h.
#include "DriverVoice.h"
#include "GameSettings.h"
#include "RaceGameMode.h"
#include "TowerTry.h"
#include "TunePanel.h"

namespace DriverVoicePage
{
	static int32 Which = 1;

	static FTunePageMaker Lines(TEXT("Sound"), 53, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Share = [&P](const TCHAR* Text, FName Key, float& Value, double Usual)
		{
			float* V = &Value;
			P.Number(Text, TEXT("%"), Key, 5, 0, 100, 0, [V] { return *V * 100.0; }, [V](double New) { *V = float(New / 100.0); }).Starts(Usual);
		};
		P.Switch(TEXT("Your driver talks"), NAME_None, [] { return FGameSettings::Live.bTalk; }, [Me](bool b) { FGameSettings::Get().Set("talk", b, Me->World()); }).Starts(1); // the settings keep it
		P.Number(TEXT("Your driver's voice, on top of the settings"), TEXT("%"), "DriverLoud", 10, 0, 300, 0, [] { return UDriverVoice::Loud * 100.0; }, [](double V) { UDriverVoice::Loud = V / 100.0; }).Starts(100);
		Share(TEXT("Boosts with a shout"), "DriverBoosts", UDriverVoice::BoostShare, 50);
		Share(TEXT("Hits with an ouch, always at 30 health or less"), "DriverOuches", UDriverVoice::OuchShare, 33);
		P.Number(TEXT("Pause between two ouches"), TEXT("s"), "DriverOuchPause", 1, 0, 60, 0, [] { return UDriverVoice::OuchPause; }, [](double V) { UDriverVoice::OuchPause = V; }).Starts(12);
		P.Number(TEXT("Jumps with a shout last at least"), TEXT("s"), "DriverJump", 0.1, 0.2, 5, 1, [] { return UDriverVoice::JumpSeconds; }, [](double V) { UDriverVoice::JumpSeconds = V; }).Starts(1.2);
		P.Choice(TEXT("Hear your driver now (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Start"), TEXT("Boost"), TEXT("Jump"), TEXT("Ouch"), TEXT("Won"), TEXT("Lost") }; }, [] { return Which; }, [](int32 I) { Which = I; }).Starts(1)
			.OnEnter([Me]
			{
				UDriverVoice* Voice = Me->World() ? Me->World()->GetSubsystem<UDriverVoice>() : nullptr;
				if (Voice && !Voice->Now((EDriverLine)Which)) Me->Say(TEXT("This driver has no voice yet"));
			});
	}, [](UWorld* W) { return TowerTry::Round(W) || (W && W->GetAuthGameMode<ARaceGameMode>()); });
}
