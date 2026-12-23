// The world's page of the F1 menu: water, wind and birds.
#include "Birds.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Sea.h"
#include "TunePanel.h"

namespace WorldPage
{
	// Kept here, so they survive a new level and can be read from the saved file before there is one.
	static double Waves = 100, Clear = 100, Wind = 100, Shy = 100, Gulls = 64;
	constexpr double UsualGulls = 64;
	/** As many as the map asks for. That counts until somebody picks another number in F1. */
	static int32 MapGulls = 64;
	static TWeakObjectPtr<UWorld> Done;

	template <class T> static T* First(UWorld* W) { if (W) for (TActorIterator<T> It(W); It; ++It) return *It; return nullptr; }

	static void Apply(UWorld* W)
	{
		if (!W) return;
		if (ASea* S = First<ASea>(W)) { S->Waves = Waves / 100.0; S->Clear = Clear / 100.0; S->Refresh(); }
		if (ABirds* B = First<ABirds>(W)) { B->Shy = Shy / 100.0; B->SetCount(Gulls == UsualGulls ? MapGulls : FMath::RoundToInt(Gulls)); }
		for (TActorIterator<AArtInstances> It(W); It; ++It) It->SetWind(Wind / 100.0);
	}

	static FTunePageMaker Page(TEXT("World"), 35, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Line = [&P, Me](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, double& Value)
		{
			const double Start = Value;
			double* V = &Value;
			P.Number(Name, Unit, Key, Step, Least, Most, 0, [V] { return *V; }, [V, Me](double New) { *V = New; Apply(Me->World()); }).Starts(Start).EveryCar();
		};
		Line(TEXT("Height of the waves"), TEXT("%"), "WorldWaves", 10, 0, 400, Waves);
		Line(TEXT("How clear the water is"), TEXT("%"), "WorldClear", 10, 20, 400, Clear);
		Line(TEXT("Wind in the plants"), TEXT("%"), "WorldWind", 10, 0, 500, Wind);
		Line(TEXT("Seagulls"), TEXT(""), "WorldGulls", 8, 0, 240, Gulls);
		Line(TEXT("How shy they are"), TEXT("%"), "WorldShy", 10, 0, 400, Shy);
		P.Action(TEXT("Scare them all"), [Me] { if (ABirds* B = First<ABirds>(Me->World())) B->Scare(FVector::ZeroVector, 1e7f); },
			[Me] { const ABirds* B = First<ABirds>(Me->World()); return FString::Printf(TEXT("%d are sitting"), B ? B->CountSitting() : 0); });
		// A level that has just opened gets the values too.
		Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && W->HasBegunPlay() && Done != W) { Done = W; if (const ABirds* B = First<ABirds>(W)) MapGulls = B->Count; Apply(W); } });
	}, [](UWorld* W) { return First<ASea>(W) != nullptr; });
}
