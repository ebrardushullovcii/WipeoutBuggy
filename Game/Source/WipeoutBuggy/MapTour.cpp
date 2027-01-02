#include "MapTour.h"
#include "BuggyPawn.h"
#include "Containers/Ticker.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/Texture2D.h"
#include "GameData.h"
#include "InTheWay.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceRival.h"
#include "RaceTrack.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SafeFile.h"

namespace
{
	enum class EStop : uint8 { MapComes, MapWaits, MapRuns, RaceComes, RaceRuns, Over };

	struct FTourist
	{
		TWeakObjectPtr<UGameInstance> Game;
		/** The maps after the first one, in the order in which their races open them. */
		TArray<FName> Ahead;
		FName Map = "Coast";
		EStop Stop = EStop::MapComes;
		float Wait = 6.f, Been = 0.f, Farthest = 0.f;
		int32 Most = 0, Wrong = 0, Maps = 0, Races = 0, MapsInAll = 0;
		/** The last map has run. Without it the tour stopped on the way. */
		bool bEnd = false;
		/** Where it is, or where it stopped: in the race to Map, or in Map itself. */
		bool bInRace = false;
		/** From -TourResult=. Shipping has no log, so this file is all it leaves. */
		FString File;
		TArray<FString> MapsRan, RacesRan, Failed;

		/** After every step, so a crash leaves how far it got. */
		void Write(bool bFinished)
		{
			if (File.IsEmpty()) return;
			const auto List = [](const TArray<FString>& From) { TArray<TSharedPtr<FJsonValue>> Out; for (const FString& S : From) Out.Add(MakeShared<FJsonValueString>(S)); return Out; };
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetBoolField(TEXT("finished"), bFinished);
			O->SetStringField(TEXT("last"), (bInRace ? TEXT("race to ") : TEXT("map ")) + Map.ToString());
			O->SetNumberField(TEXT("maps_in_all"), MapsInAll);
			O->SetNumberField(TEXT("races_in_all"), MapsInAll - 1);
			O->SetArrayField(TEXT("maps"), List(MapsRan));
			O->SetArrayField(TEXT("races"), List(RacesRan));
			O->SetArrayField(TEXT("failed"), List(Failed));
			if (FFileHelper::SaveStringToFile(FSafeFile::MakeText(O), *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) return;
			++Wrong; // the exit status still tells
			File.Reset();
		}
		void Say(bool bOk, const FString& What)
		{
			if (!bOk) { ++Wrong; Failed.Add(Map.ToString() + TEXT(": ") + What); }
			UE_LOG(LogTemp, Display, TEXT("MapTour: %s %s: %s"), bOk ? TEXT("ok   ") : TEXT("WRONG"), *Map.ToString(), *What);
		}
		void Go(EStop To, float Seconds) { Stop = To; if (To != EStop::Over) bInRace = To == EStop::RaceComes || To == EStop::RaceRuns; Write(false); Wait = Seconds; Been = 0.f; Farthest = 0.f; Most = 0; }

		bool Step(float Dt)
		{
			UWorld* W = Game.IsValid() ? Game->GetWorld() : nullptr;
			Been += Dt;
			if (!W || (Wait -= Dt) > 0.f) return true;
			UProfile& Me = *Game->GetSubsystem<UProfile>();
			const ARoundController* Player = Cast<ARoundController>(W->GetFirstPlayerController());
			ARoundGame* Round = Player ? Player->GetRound() : nullptr;
			const ARaceGameMode* Mode = W->GetAuthGameMode<ARaceGameMode>();
			ARaceDirector* Race = Mode ? Mode->GetDirector() : nullptr;
			switch (Stop)
			{
			case EStop::MapComes:
				Say(ADriveMap::NameOf(W) == Map && Round && Round->Car() && Round->Crowd(), TEXT("the map opened, with a car and a round"));
				if (!Round) { Go(EStop::Over, 0.f); break; }
				++Maps;
				{
					const FString Small = Map == "Coast" ? FString(TEXT("base")) : Map.ToString().ToLower();
					Say(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/Art/Screens/minimap-%s.minimap-%s"), *Small, *Small), nullptr, LOAD_NoWarn | LOAD_Quiet) != nullptr, TEXT("it has a small map"));
				}
				if (int32 Total = 0, Findable = 0; UInTheWay::CountFindable(W, Total, Findable))
					Say(Findable == Total, FString::Printf(TEXT("the camera finds %d of %d big pieces without a wall"), Findable, Total));
				if (Player->Menu()) Player->Menu()->Open(EMenu::None);
				Go(EStop::MapWaits, 1.f);
				break;
			case EStop::MapWaits:
				if (Round->CanStartWave()) { Round->StartWave(); Go(EStop::MapRuns, 0.f); }
				else if (Been > 30.f) { Say(false, TEXT("the first wave can't start")); Go(EStop::MapRuns, 0.f); }
				break;
			case EStop::MapRuns:
				Most = FMath::Max(Most, Round->Crowd()->Alive());
				if (Been < 20.f) break;
				Say(Most > 0, FString::Printf(TEXT("the first wave runs, %d surfers at once"), Most));
				if (Most > 0) MapsRan.Add(Map.ToString());
				Me.WinMap(Map, "Medium");
				if (Ahead.IsEmpty()) { bEnd = true; Go(EStop::Over, 0.f); break; }
				Say(!Me.Owns("Map", Ahead[0]) && Me.IsRaceOpen(Ahead[0]), FString::Printf(TEXT("winning it opens the race to %s, but not the map yet"), *Ahead[0].ToString()));
				Say(Ahead.Num() < 2 || !Me.IsRaceOpen(Ahead[1]), TEXT("the race after that stays closed"));
				if (!FMenuHooks::Races(Ahead[0])) { Say(false, FString::Printf(TEXT("the menus don't know the race to %s"), *Ahead[0].ToString())); Go(EStop::Over, 0.f); break; }
				Map = Ahead[0]; Ahead.RemoveAt(0);
				Go(EStop::RaceComes, 6.f);
				FMenuHooks::Race(W, Map);
				break;
			case EStop::RaceComes:
				Say(Race && Race->Course().OpensMap == Map && Race->GetRacers().Num() == ARaceDirector::RivalCount + 1, FString::Printf(TEXT("its race opened: %s"), Race ? *Race->Course().Title : TEXT("none")));
				if (!Race) { Go(EStop::Over, 0.f); break; }
				++Races;
				Go(EStop::RaceRuns, 0.f);
				break;
			case EStop::RaceRuns:
				for (const FRacer& X : Race->GetRacers()) if (!X.bPlayer) Farthest = FMath::Max(Farthest, X.Spot.S);
				if (Been < 25.f) break;
				Say(Farthest > 100.f, FString::Printf(TEXT("the rivals drive, the first one is at %.0f m of %.0f"), Farthest, Race->GetTrack()->Length));
				if (Farthest > 100.f) RacesRan.Add(Race->Course().Title);
				Me.Unlock("Map", Map); // what winning does, see ARaceTest::Trip
				if (!ADriveMap::Exists(Map)) { Say(false, TEXT("there is no such level")); Go(EStop::Over, 0.f); break; }
				Go(EStop::MapComes, 8.f);
				ADriveMap::Travel(W, Map, true);
				break;
			default:
				UE_LOG(LogTemp, Display, TEXT("MapTour: %s, %d maps and %d races, %d things wrong"), bEnd ? TEXT("finished") : TEXT("stopped on the way"), Maps, Races, Wrong);
				Write(bEnd);
				FPlatformMisc::RequestExitWithStatus(false, bEnd && !Wrong ? 0 : 1);
				return false;
			}
			return true;
		}
	};
}

void FMapTour::Start(UWorld* World)
{
	static bool bRunning = false;
	if (bRunning || !FParse::Param(FCommandLine::Get(), TEXT("MapTour"))) return; // every map on the way leads through here as well
	bRunning = true;
	const TSharedRef<FTourist> T = MakeShared<FTourist>();
	T->Game = World->GetGameInstance();
	const auto Next = [](FName After) { for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows) if (R.Name("Kind") == "Race" && R.Name("OpensWith") == After) return R.Name("Unlocks"); return FName(); };
	for (FName To = Next(T->Map); !To.IsNone() && !T->Ahead.Contains(To); To = Next(To)) T->Ahead.Add(To);
	T->MapsInAll = T->Ahead.Num() + 1;
	FParse::Value(FCommandLine::Get(), TEXT("TourResult="), T->File);
	T->Write(false);
	// Outside of any level, because it goes through all of them.
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([T](float Dt) { return T->Step(FMath::Min(Dt, .1f)); }));
}
