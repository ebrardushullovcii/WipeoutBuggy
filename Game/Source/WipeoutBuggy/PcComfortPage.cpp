// The player's settings own these values. F1 edits the same rows, including their reset values.
#include "GameSettings.h"
#include "MenuScreens.h"
#include "TunePanel.h"
#include "Engine/World.h"
#include "RaceController.h"
#include "RoadTrip.h"
#include "RoundController.h"

namespace PcComfortPage
{
	static FTunePageMaker Page(TEXT("PC comfort"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Picture;
		const auto Player = [Me]() { return Me->World() ? Me->World()->GetFirstPlayerController() : nullptr; };
		const auto Interrupt = [Player](bool bPad)
		{
			if (ARoundController* C = Cast<ARoundController>(Player())) { if (bPad) C->PauseForPad(); else C->PauseForWindow(); }
			if (ATripController* C = Cast<ATripController>(Player())) C->PauseAway();
			if (ARaceController* C = Cast<ARaceController>(Player())) { if (bPad) C->PauseForPad(); else C->PauseForWindow(); }
		};
		P.Action(TEXT("Try losing focus while driving"), [Interrupt] { Interrupt(false); }).Looks();
		P.Action(TEXT("Try losing the gamepad while driving"), [Interrupt] { Interrupt(true); }, [Player]
		{
			const ARoundController* Round = Cast<ARoundController>(Player());
			const ARaceController* Race = Cast<ARaceController>(Player());
			return FString((Round && Round->UsingGamepad()) || (Race && Race->UsingGamepad()) ? TEXT("Gamepad") : TEXT("Keyboard / mouse"));
		}).Looks();
		P.Action(TEXT("Ask about flashing lights again, on the title"), [] { SMenuScreens::bFlashesAnyway = true; FGameSettings::Get().Tell(SMenuScreens::FlashHint, false); },
			[] { return FString(FGameSettings::Get().WasTold(SMenuScreens::FlashHint) ? TEXT("Answered") : TEXT("Asks on the title")); }).Looks();
		for (const FName Key : { FName("sym"), FName("fps"), FName("ctr"), FName("sync"), FName("calm"), FName("danger"), FName("level") })
		{
			const FSettingRow* R = FGameSettings::Get().Row(Key);
			const auto Index = [R](int32 V) { return R->Options.IndexOfByPredicate([V](const auto& O) { return O.Key == V; }); };
			P.Choice(R->Label, NAME_None, [R]
			{
				TArray<FString> Names;
				for (const auto& O : R->Options) Names.Add(O.Value);
				return Names;
			}, [Key, Index] { return Index(FGameSettings::Get().Num(Key)); }, [Key, R, Me](int32 I)
			{
				if (R->Options.IsValidIndex(I)) FGameSettings::Get().Set(Key, R->Options[I].Key, Me->World());
			}).Starts(Index(R->Default)).Looks();
		}
		for (const FName Key : { FName("shake"), FName("hud"), FName("music"), FName("sfx") })
		{
			const FSettingRow* R = FGameSettings::Get().Row(Key);
			P.Number(R->Label, R->Unit, NAME_None, R->Step, R->Least, R->Most, 0,
				[Key] { return double(FGameSettings::Get().Num(Key)); },
				[Key, Me](double V) { FGameSettings::Get().Set(Key, FMath::RoundToInt(V), Me->World()); }).Starts(R->Default).Looks();
		}
	});
}
