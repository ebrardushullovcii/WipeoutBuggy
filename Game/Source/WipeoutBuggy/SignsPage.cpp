// The F1 page "Signs": which signs are on the screen while driving, in a round and in a race.
#include "CalmScreen.h"
#include "CrowdArrow.h"
#include "EdgeGuide.h"
#include "RoadTrip.h"
#include "RaceGameMode.h"
#include "RoundController.h"
#include "TunePanel.h"

namespace SignsPage
{
	static bool InRace(const UWorld* W) { return W && W->GetAuthGameMode<ARaceGameMode>(); }
	static bool InRound(const UWorld* W) { return W && (Cast<ARoundController>(W->GetFirstPlayerController()) || Cast<ATripController>(W->GetFirstPlayerController())); }

	static FTunePageMaker Page(TEXT("Signs"), 39, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		// The same as in the settings, which also save it.
		P.Choice(TEXT("Signs while driving"), NAME_None, [] { return TArray<FString>{ TEXT("Few"), TEXT("Everything") }; }, [] { return FGameSettings::Get().Num("signs"); }, [Me](int32 I) { FGameSettings::Get().Set("signs", FMath::Clamp(I, 0, 1), Me->World()); }).Starts(0);
		P.Action(TEXT("Show every sign for 5 seconds"), [Me] { FCalmScreen::ShowAll(5.f); Me->Say(TEXT("Every sign. While driving, hold Tab for this")); });
		P.Number(TEXT("Few: how big they are"), TEXT("%"), "SignsSize", 5, 40, 100, 0, [] { return FMath::RoundToDouble(FCalmScreen::Size * 100.0); }, [](double V) { FCalmScreen::Size = float(V / 100.0); }).Starts(65).EveryCar();
		P.Number(TEXT("Few: how long a sign stays"), TEXT(" s"), "SignsStay", 0.5, 1, 15, 1, [] { return (double)FCalmScreen::Stay; }, [](double V) { FCalmScreen::Stay = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("Few: edge arrows (up to two plus the boss in rounds)"), TEXT(""), "SignsArrows", 1, 0, 3, 0, [] { return (double)FCalmScreen::Arrows; }, [](double V) { FCalmScreen::Arrows = FMath::RoundToInt(V); }).Starts(2).EveryCar();
		P.Switch(TEXT("Edge arrows follow the camera"), "SignsCameraArrows", [] { return EdgeGuide::bFollowCamera; }, [](bool b) { EdgeGuide::bFollowCamera = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Gold chests on the road, map and edge"), "SignsGoldChests", [] { return FCalmScreen::bGoldChests; }, [](bool b) { FCalmScreen::bGoldChests = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Keep a tower hit marked for"), TEXT("s"), "SignsTowerHit", .5, 0, 6, 1, [] { return double(FCrowdArrow::HitSeconds); }, [](double V) { FCrowdArrow::HitSeconds = float(V); }).Starts(3).EveryCar();
		P.Number(TEXT("Look for stragglers when this many are left"), TEXT(""), "SignsLastFew", 1, 1, 12, 0, [] { return double(FCrowdArrow::LastFew); }, [](double V) { FCrowdArrow::LastFew = FMath::RoundToInt(V); }).Starts(5).EveryCar();
		P.Switch(TEXT("Find the last distant surfers"), "SignsCrowd", [] { return FCrowdArrow::bOn; }, [](bool b) { FCrowdArrow::bOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Hide their arrow when surfers are closer than"), TEXT("m"), "SignsCrowdNear", 5, 20, 200, 0, [] { return (double)FCrowdArrow::Near; }, [](double V) { FCrowdArrow::Near = float(V); }).Starts(60).EveryCar();
		P.Number(TEXT("Share of the last group needed nearby"), TEXT("%"), "SignsCrowdShare", 5, 0, 100, 0, [] { return FMath::RoundToDouble(FCrowdArrow::Share * 100.0); }, [](double V) { FCrowdArrow::Share = float(V / 100.0); }).Starts(25).EveryCar();
		P.Number(TEXT("Few: throws and trick come from wave"), TEXT(""), "SignsButtonsFrom", 1, 1, 15, 0, [] { return (double)FCalmScreen::ButtonsFrom; }, [](double V) { FCalmScreen::ButtonsFrom = FMath::RoundToInt(V); }).Starts(2).EveryCar();
		P.Number(TEXT("Few: the small map comes from wave"), TEXT(""), "SignsMapFrom", 1, 1, 15, 0, [] { return (double)FCalmScreen::MapFrom; }, [](double V) { FCalmScreen::MapFrom = FMath::RoundToInt(V); }).Starts(3).EveryCar();
		P.Number(TEXT("Trick button: outline of its name while the trick runs"), TEXT("px"), "SignsTrickOutline", 1, 0, 8, 0, [] { return (double)FCalmScreen::TrickOutline; }, [](double V) { FCalmScreen::TrickOutline = float(V); }).Starts(4).EveryCar();
		P.Number(TEXT("Race end card: room for the duck above the buttons"), TEXT("px"), "SignsDuckRoom", 4, 0, 80, 0, [] { return (double)FCalmScreen::DuckRoom; }, [](double V) { FCalmScreen::DuckRoom = float(V); }).Starts(36).EveryCar();
		static const struct { FCalmScreen::EPiece Piece; const TCHAR* Name; const TCHAR* Key; } Pieces[] = {
			{ FCalmScreen::Health, TEXT("Few: health"), TEXT("SignHealth") }, { FCalmScreen::Boost, TEXT("Few: boost"), TEXT("SignBoost") },
			{ FCalmScreen::Tank, TEXT("Few: the tank"), TEXT("SignTank") }, { FCalmScreen::Wave, TEXT("Few: wave and how many are left"), TEXT("SignWave") }, { FCalmScreen::Map, TEXT("Few: small map"), TEXT("SignMap") },
			{ FCalmScreen::Weapons, TEXT("Few: weapons"), TEXT("SignWeapons") }, { FCalmScreen::Throws, TEXT("Few: the two throws"), TEXT("SignThrows") }, { FCalmScreen::Trick, TEXT("Few: the car's trick"), TEXT("SignTrick") },
			{ FCalmScreen::Xp, TEXT("Few: XP"), TEXT("SignXp") }, { FCalmScreen::Build, TEXT("Few: the build key"), TEXT("SignBuild") },
			{ FCalmScreen::Place, TEXT("Few, in a race: your place"), TEXT("SignPlace") }, { FCalmScreen::Course, TEXT("Few, in a race: how far it is"), TEXT("SignCourse") }, { FCalmScreen::Points, TEXT("Few, in a race: style points"), TEXT("SignPoints") }, { FCalmScreen::Item, TEXT("Few, in a race: your item"), TEXT("SignItem") } };
		for (const auto& One : Pieces)
			P.Choice(One.Name, One.Key, [] { return TArray<FString>{ TEXT("When it matters"), TEXT("Always"), TEXT("Only with Tab") }; }, [Is = One.Piece] { return FCalmScreen::When[Is]; }, [Is = One.Piece](int32 I) { FCalmScreen::When[Is] = FMath::Clamp(I, 0, 2); })
				.Starts(One.Piece == FCalmScreen::Health || One.Piece == FCalmScreen::Place ? 1 : 0).EveryCar();
	}, [](UWorld* W) { return InRound(W) || InRace(W); });
}
