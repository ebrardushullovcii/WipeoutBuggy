// The page of the F1 menu for Max Volume.
#include "MaxAct.h"
#include "TowerTry.h"

namespace MaxPage
{
	static TowerTry::FPick Pick;

	static FTunePageMaker Max(TEXT("Max Volume"), 45, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		TowerTry::Start(P, Panel, "MaxVolume", TEXT("Big Talk"), TEXT("Audiobook"), Pick);
		const auto Ask = [Me](bool& bWhat) { if (TowerTry::Closest(TowerTry::Round(Me->World()), "MaxVolume")) bWhat = true; else Me->Say(TEXT("Put him somewhere first")); };
		P.Action(TEXT("Throw me a tape"), [Ask] { Ask(FMax::bThrow); }, [] { return FString::Printf(TEXT("%d tapes handed out"), FMax::Handed()); });
		P.Action(TEXT("Every tower listens to a tape"), [Ask] { Ask(FMax::bEverybody); });
		P.Action(TEXT("Turn him all the way up"), [Ask] { Ask(FMax::bLoud); });
		P.Action(TEXT("Next sheet on his flip chart"), [Ask] { Ask(FMax::bTurn); });
		P.Action(TEXT("Put 25 surfers on the closest road"), [Me] { if (ARoundGame* R = TowerTry::Round(Me->World())) R->DropSurfers(25); }, [] { return FString::Printf(TEXT("%d%% of all tower damage came from him"), FMath::RoundToInt(FMax::Share() * 100.f)); });
		const auto Percent = [&P](const TCHAR* Name, FName Key, float& Of, double Most) { float* It = &Of; P.Number(Name, TEXT("%"), Key, 10, 0, Most, 0, [It] { return *It; }, [It](double V) { *It = V; }).Starts(100); };
		Percent(TEXT("Boost for towers near him"), "MaxNear", FMax::Near, 500);
		Percent(TEXT("Boost by a tape"), "MaxTape", FMax::Tape, 500);
		Percent(TEXT("How far he reaches"), "MaxFar", FMax::Far, 300);
		Percent(TEXT("How long a tape plays"), "MaxLength", FMax::Length, 400);
		Percent(TEXT("Wait between two tapes for you"), "MaxStopEvery", FMax::StopEvery, 400);
		Percent(TEXT("How close you have to pass"), "MaxPass", FMax::Pass, 300);
		Percent(TEXT("Wait until he turns all the way up again"), "MaxLoudEvery", FMax::LoudEvery, 400);
		P.Switch(TEXT("Boosts add up"), "MaxAdd", [] { return FMax::bAdd; }, [](bool b) { FMax::bAdd = b; });
		P.Choice(TEXT("Sweatbands"), "MaxBands", [] { return TArray<FString>{ TEXT("Nobody"), TEXT("Towers that hear him"), TEXT("Every tower") }; }, [] { return FMax::Bands; }, [](int32 V) { FMax::Bands = V; });
		P.Number(TEXT("How high sweatbands sit"), TEXT("%"), "MaxBandHigh", 5, 50, 150, 0, [] { return FMax::BandHigh; }, [](double V) { FMax::BandHigh = V; }).Starts(100);
		P.Number(TEXT("How wide sweatbands are"), TEXT("%"), "MaxBandWide", 2, 50, 200, 0, [] { return FMax::BandWide; }, [](double V) { FMax::BandWide = V; }).Starts(100);
		P.Switch(TEXT("Show who he reaches"), "MaxLines", [] { return FMax::bLines; }, [](bool b) { FMax::bLines = b; });
		Percent(TEXT("How loud he talks"), "MaxVoice", FMax::Voice, 200);
	}, [](UWorld* W) { return TowerTry::Round(W) != nullptr; });
}
