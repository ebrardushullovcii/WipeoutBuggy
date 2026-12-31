// Pipe Dream's F1 page appears while the race runs and at least one surprise is available.
#include "PipeDreamShows.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceGameMode.h"
#include "TunePanel.h"

namespace PipeDreamPage
{
	static void From(const UWorld* W, float Station)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		if (ARaceDirector* R = M ? M->GetDirector() : nullptr) R->StartFrom(FRaceFeel::Station(Station));
	}
	/** A number from data/race_rules.csv. */
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		P.Number(Text, Unit, FName(*(TEXT("PipeDream") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(APipeDreamShows::Num(Name)); }, [Name](double V) { APipeDreamShows::SetNum(Name, float(V)); })
			.Starts(FRaceData::Get().Rule(Name)).EveryCar();
	}

	static FTunePageMaker Page(TEXT("Pipe Dream's surprises"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Do = [Me](TFunction<void(APipeDreamShows&)> What) { return TFunction<void()>([Me, What] { if (APipeDreamShows* S = APipeDreamShows::Get(Me->World())) What(*S); }); };
		const auto Share = [&P](const TCHAR* Text, FName Key, float& Value)
		{
			float* V = &Value;
			P.Number(Text, TEXT("times"), Key, 0.05, 0.3, 2, 2, [V] { return double(*V); }, [V](double New) { *V = float(New); }).Starts(1).EveryCar();
		};
		P.Switch(TEXT("They wait for you, not for the first car"), "PipeDreamWait", [] { return APipeDreamShows::bWaitForPlayer; }, [](bool b) { APipeDreamShows::bWaitForPlayer = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How loud all three are"), TEXT("%"), "PipeDreamLoud", 10, 0, 300, 0, [] { return APipeDreamShows::Loud * 100.0; }, [](double V) { APipeDreamShows::Loud = float(V / 100.0); }).Starts(100).EveryCar();

		const auto HasCrossing = [](UWorld* W) { const APipeDreamShows* S = APipeDreamShows::Get(W); return S && S->HasCrossing(); };
		P.Switch(TEXT("Duck crossing above the second drop"), "PipeDreamCrossing", [] { return APipeDreamShows::bCrossingOn; },
			[](bool b) { APipeDreamShows::bCrossingOn = b; }).Starts(1).EveryCar().Looks().When(HasCrossing);
		P.Action(TEXT("Duck crossing: start on the bend before it"), [Me] { From(Me->World(), 1810.f); }).When(HasCrossing);
		P.Action(TEXT("Duck crossing: send them across again"), Do([](APipeDreamShows& S) { S.CrossNow(); })).When(HasCrossing);

		P.Switch(TEXT("Bathtub: on"), "PipeDreamTub", [] { return APipeDreamShows::bTubOn; }, [](bool b) { APipeDreamShows::bTubOn = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Bathtub: race from just before it"), [Me] { From(Me->World(), 1630.f); });
		P.Action(TEXT("Bathtub: launch it now"), Do([](APipeDreamShows& S) { S.TubNow(); }));
		Line(P, TEXT("Bathtub: starts so long before the jump"), TEXT("s"), "TubSeconds", 0.1, 0, 8, 1);
		Line(P, TEXT("Bathtub: but at least so far before"), TEXT("m"), "TubMetresLeast", 5, 0, 200, 0);
		Line(P, TEXT("Bathtub: and at most so far before"), TEXT("m"), "TubMetresMost", 5, 0, 200, 0);
		Share(TEXT("Bathtub: size"), "PipeDreamTubSize", APipeDreamShows::TubSize);

		P.Switch(TEXT("Sneaking forest: on"), "PipeDreamFirs", [] { return APipeDreamShows::bFirsOn; }, [](bool b) { APipeDreamShows::bFirsOn = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Sneaking forest: race from just before it (stay out of the pipe)"), [Me] { From(Me->World(), 1400.f); });
		P.Action(TEXT("Sneaking forest: set it off now"), Do([](APipeDreamShows& S) { S.FirsNow(); }));
		Line(P, TEXT("Sneaking forest: they set off when you're this close"), TEXT("m"), "FirsSneakMetres", 4, 20, 260, 0);
		Line(P, TEXT("Sneaking forest: they freeze from"), TEXT("m"), "FirsFreezeMetres", 2, 0, 200, 0);
		Line(P, TEXT("Sneaking forest: they run from"), TEXT("m"), "FirsPanicMetres", 1, 0, 150, 0);
		P.Number(TEXT("Sneaking forest: how many firs"), TEXT(""), "PipeDreamFirCount", 1, 0, 5, 0, [] { return double(APipeDreamShows::FirCount); }, [](double V) { APipeDreamShows::FirCount = FMath::RoundToInt(V); }).Starts(5).EveryCar();
		Share(TEXT("Sneaking forest: size"), "PipeDreamFirSize", APipeDreamShows::FirSize);

		P.Switch(TEXT("Toll booth: on"), "PipeDreamToll", [] { return APipeDreamShows::bTollOn; }, [](bool b) { APipeDreamShows::bTollOn = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Toll booth: race from just before it"), [Me] { From(Me->World(), 1700.f); });
		P.Action(TEXT("Toll booth: wake the guard now"), Do([](APipeDreamShows& S) { S.WakeNow(); }));
		P.Action(TEXT("Toll booth: tear the paper now"), Do([](APipeDreamShows& S) { S.TearNow(); }));
		P.Action(TEXT("Toll booth: new paper"), Do([](APipeDreamShows& S) { S.NewPaper(); }));
		Line(P, TEXT("Toll booth: he wakes up so long before the paper"), TEXT("s"), "TollWakeSeconds", 0.1, 0, 6, 1);
		Line(P, TEXT("Toll booth: new paper after a rival, always when you're farther than"), TEXT("m"), "TollUnseenMetres", 10, 60, 1000, 0);
		P.Switch(TEXT("Toll booth: the booth stops a car"), "PipeDreamBooth", [] { return APipeDreamShows::bBoothSolid; }, [](bool b) { APipeDreamShows::bBoothSolid = b; }).Starts(1).EveryCar();
	}, [](UWorld* W)
	{
		const APipeDreamShows* S = APipeDreamShows::Get(W);
		return S && (S->HasTub() || S->HasFirs() || S->HasToll() || S->HasCrossing());
	});
}
