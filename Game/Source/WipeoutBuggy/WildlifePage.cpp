// The animals' page of the F1 menu.
#include "TunePanel.h"
#include "Wildlife.h"

namespace WildlifePage
{
	static int32 Shown = 0, Move = 0;
	static TWeakObjectPtr<AWildlife> Done;

	static FTunePageMaker Page(TEXT("Animals"), 37, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto W = [Me] { return AWildlife::Get(Me->World()); };
		const auto Percent = [&P](const TCHAR* Name, FName Key, double Most, float& Value)
		{
			float* V = &Value;
			P.Number(Name, TEXT("%"), Key, 10, 0, Most, 0, [V] { return *V * 100.0; }, [V](double New) { *V = (float)(New / 100.0); }).Starts(100).EveryCar();
		};
		P.Switch(TEXT("Animals"), "WildOn", [] { return AWildlife::bOn; }, [](bool b) { AWildlife::bOn = b; }).EveryCar();
		Percent(TEXT("How many"), "WildMany", 1000, AWildlife::Many);
		Percent(TEXT("How shy they are"), "WildShy", 400, AWildlife::Shy);
		P.Switch(TEXT("Surfers startle them too"), "WildSurfers", [] { return AWildlife::bFearSurfers; }, [](bool b) { AWildlife::bFearSurfers = b; }).EveryCar();
		Percent(TEXT("Wind for the tumbleweeds"), "WildWind", 500, AWildlife::Wind);
		Percent(TEXT("Tumbleweeds with a gopher"), "WildGophers", 400, AWildlife::Gophers);
		Percent(TEXT("How far away they stay detailed"), "WildSharp", 400, AWildlife::Sharp);
		P.Action(TEXT("Scare them all"), [W] { if (AWildlife* A = W()) A->Scare(FVector::ZeroVector, 1e7f); },
			[W] { const AWildlife* A = W(); return FString::Printf(TEXT("%d are resting"), A ? A->CountResting() : 0); });
		static const TCHAR* const Names[] = { TEXT("Bring a vulture"), TEXT("Bring a tumbleweed with a gopher"), TEXT("Bring a heron"), TEXT("Bring a beaver") };
		static const FName Rows[] = { "Vulture", "Tumbleweed", "Heron", "Beaver" };
		const auto Kind = [W](FName Row) { const AWildlife* A = W(); return A ? A->Kinds().IndexOfByPredicate([Row](const FWildInfo& I) { return I.Name == Row; }) : INDEX_NONE; };
		for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Rows); ++i)
		{
			const FName Row = Rows[i];
			P.Action(Names[i], [W, Kind, Row, Me] { AWildlife* A = W(); if (!A || !A->Bring(Kind(Row))) Me->Say(TEXT("Animals are off, or their models aren't imported yet")); },
				[W, Kind, Row] { const AWildlife* A = W(); return FString::Printf(TEXT("%d around"), A ? A->CountAll(Kind(Row)) : 0); });
		}
		const auto Again = [W, Kind] { if (AWildlife* A = W()) A->Show(Shown > 0 ? Kind(Rows[Shown - 1]) : INDEX_NONE, Move); };
		P.Choice(TEXT("Show every move"), NAME_None, [] { return TArray<FString>{ TEXT("Off"), TEXT("Vulture"), TEXT("Tumbleweed"), TEXT("Heron"), TEXT("Beaver") }; }, [] { return Shown; }, [Again](int32 I) { Shown = I; Move = 0; Again(); });
		P.Action(TEXT("Next move"), [Again] { ++Move; Again(); }, [W] { const AWildlife* A = W(); return A ? A->Showing() : FString(); });
		P.Action(TEXT("New animals, with the numbers from wildlife.csv"), [W] { if (AWildlife* A = W()) A->StartOver(); });
		// The one that shows every move comes along to the next level.
		Panel.EveryFrame([W, Again](float) { if (AWildlife* A = W(); A && A->Works() && Done != A) { Done = A; if (Shown > 0) Again(); } });
	}, [](UWorld* W) { const AWildlife* A = AWildlife::Get(W); return A && A->Works(); });
}
