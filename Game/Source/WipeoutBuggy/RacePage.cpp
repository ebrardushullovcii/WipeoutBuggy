// The race's page of the F1 menu, and the way to the race from the coast.
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Misc/PackageName.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceScreens.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace RacePage
{
	// The menus' "Go race for it" and "Race to Redwater" start the course that opens this map.
	static const bool bHooked = []
	{
		FMenuHooks::Race = [](UWorld* W, FName OpensMap)
		{
			for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (T.OpensMap == OpensMap) { UGameplayStatics::OpenLevel(W, FName(*T.Level())); return; }
			UE_LOG(LogTemp, Error, TEXT("Race: no course opens %s"), *OpensMap.ToString());
		};
		FMenuHooks::HasRace = [](FName OpensMap)
		{
			return FRaceData::Get().Tracks.ContainsByPredicate([OpensMap](const FRaceTrackRow& T) { return T.OpensMap == OpensMap && FPackageName::DoesPackageExist(T.Level()); });
		};
		return true;
	}();

	static ARaceDirector* Race(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
	static const TArray<TPair<FString, float>>& Places(const ARaceDirector* R)
	{
		static const TArray<TPair<FString, float>> None;
		return R ? R->Course().Places : None;
	}
	static const TCHAR* Items[] = { TEXT("Water balloon"), TEXT("Banana board"), TEXT("Mini wave"), TEXT("Seagull thief") };
	static int32 From = 0, Item = 0;

	static FTunePageMaker Page(TEXT("Race"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Race(Me->World()); };
		const auto Share = [&P](const TCHAR* Name, FName Key, double Most, float& Value)
		{
			float* V = &Value;
			P.Number(Name, TEXT("%"), Key, 5, 0, Most, 0, [V] { return *V * 100.0; }, [V](double New) { *V = New / 100.0; }).Starts(100).EveryCar();
		};
		P.Choice(TEXT("Start from (Enter)"), NAME_None, [G] { TArray<FString> L; for (const auto& X : Places(G())) L.Add(X.Key); return L; }, [] { return From; }, [](int32 I) { From = I; })
			.OnEnter([G] { if (ARaceDirector* R = G(); R && Places(R).IsValidIndex(From)) R->StartFrom(Places(R)[From].Value); });
		P.Choice(TEXT("Take an item (Enter)"), NAME_None, [] { TArray<FString> L; for (const TCHAR* X : Items) L.Add(X); return L; }, [] { return Item; }, [](int32 I) { Item = I; })
			.OnEnter([G, Me] { if (ARaceDirector* R = G()) { R->GiveItem((ERaceItem)(Item + 1)); Me->Say(FString(Items[Item]) + TEXT(": press E")); } });
		Share(TEXT("How fast the rivals are"), "RaceSpeed", 130, ARaceDirector::RivalSpeed);
		Share(TEXT("How much they fight"), "RaceFight", 300, ARaceDirector::RivalFight);
		Share(TEXT("How many mistakes they make"), "RaceMistakes", 500, ARaceDirector::RivalMistakes);
		Share(TEXT("How much the pack waits and catches up"), "RaceCatchUp", 300, ARaceDirector::CatchUp);
		Share(TEXT("How long item boxes stay away"), "RaceBoxes", 400, ARaceDirector::BoxWait);
		P.Switch(TEXT("Rivals back out when stuck"), "RaceBackOut", [] { return ARaceDirector::bRivalBackOut; }, [](bool b) { ARaceDirector::bRivalBackOut = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Seconds rivals back up"), TEXT(" s"), "RaceBackSeconds", 0.1, 0.3, 2.0, 1, [] { return (double)ARaceDirector::BackOutSeconds; }, [](double V) { ARaceDirector::BackOutSeconds = V; }).Starts(0.7).EveryCar();
		P.Number(TEXT("Seconds before a stuck car is rescued"), TEXT(" s"), "RaceStuckWait", 0.5, 1.5, 10.0, 1, [] { return (double)ARaceDirector::StuckSeconds; }, [](double V) { ARaceDirector::StuckSeconds = V; }).Starts(3.0).EveryCar();
		P.Number(TEXT("Rivals, from the next race on"), TEXT(""), "RaceRivals", 1, 0, 7, 0, [] { return (double)ARaceDirector::RivalCount; }, [](double V) { ARaceDirector::RivalCount = FMath::RoundToInt(V); }).Starts(7).EveryCar();
		P.Switch(TEXT("Bridges can be dropped"), "RaceBridges", [] { return ARaceDirector::bDropBridges; }, [](bool b) { ARaceDirector::bDropBridges = b; });
		P.Switch(TEXT("Your life ring never runs out"), NAME_None, [] { return ARaceDirector::bEndlessHealth; }, [](bool b) { ARaceDirector::bEndlessHealth = b; });
		P.Choice(TEXT("Small map"), "RaceMapSpot", [] { return TArray<FString>{ TEXT("On the right, under the points"), TEXT("At the top, in the middle"), TEXT("Nowhere") }; },
			[] { return SRaceScreens::MapSpot; }, [](int32 I) { SRaceScreens::MapSpot = FMath::Clamp(I, 0, 2); }).Starts(0).EveryCar();
		P.Number(TEXT("Small map: size"), TEXT("%"), "RaceMapSize", 5, 50, 100, 0, [] { return FMath::RoundToDouble(SRaceScreens::MapSize * 100.0); }, [](double V) { SRaceScreens::MapSize = float(V / 100.0); }).Starts(70).EveryCar();
		P.Action(TEXT("Wipe out right now"), [G] { if (ARaceDirector* R = G()) R->WipeOutPlayer(); });
		P.Action(TEXT("Race again"), [G, Me]
		{
			// Another number of rivals needs a fresh level. Everything else starts at once.
			ARaceDirector* R = G();
			if (R && R->GetRacers().Num() != ARaceDirector::RivalCount + 1) UGameplayStatics::OpenLevel(Me->World(), FName(*R->Course().Level()));
			else if (R) R->Restart();
		});
		P.Action(TEXT("Back to the coast"), [Me] { UGameplayStatics::OpenLevel(Me->World(), TEXT("/Game/Maps/Coast")); });
	}, [](UWorld* W) { return Race(W) != nullptr; });

	static FTunePageMaker Way(TEXT("Go racing"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		// Every course in race_tracks.csv whose level has been imported
		for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (FPackageName::DoesPackageExist(T.Level()))
			P.Action(*(TEXT("Race: ") + T.Title), [Me, Level = T.Level()] { UGameplayStatics::OpenLevel(Me->World(), FName(*Level)); }, [] { return FString(TEXT("Press Enter")); });
	}, [](UWorld* W) { return !Race(W); });
}
