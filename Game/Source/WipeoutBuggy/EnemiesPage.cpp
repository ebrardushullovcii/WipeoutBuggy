// The page of the F1 menu for the newer enemies: the rubber surfer, the leader, the chain and the tough ones. The ten with a job of their own add theirs in SpecialsPage.cpp.
#include "Crowd.h"
#include "CrowdClothes.h"
#include "GameData.h"
#include "NewerEnemies.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace EnemiesPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	/** Only those the data knows, so this page never drops in somebody else. */
	static TArray<FName> Known()
	{
		TArray<FName> L;
		for (const FName N : { FName("RubberSurfer"), FName("SurferLeader"), FName("ChainSurfer"), FName("SurferNoodles"), FName("SurferKitchen") }) if (FGameData::Get().Enemies.Contains(N)) L.Add(N);
#ifdef WITH_SPECIAL_ENEMIES
		L.Append(FSpecialEnemies::Known());
#endif
		return L;
	}
	static int32 Who = 0, Many = 1;
	static const int32 Counts[4] = { 1, 10, 50, 300 };

	static FTunePageMaker Newer(TEXT("Newer enemies"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		const auto Drop = [G, Me]
		{
			const TArray<FName> L = Known();
			ARoundGame* R = G();
			if (!R || !L.IsValidIndex(Who)) { Me->Say(TEXT("They aren't in data/enemies.csv yet")); return; }
			R->DropSurfers(Counts[Many], L[Who]);
		};
		P.Choice(TEXT("Who to drop in"), NAME_None, [] { TArray<FString> L; for (const FName N : Known()) L.Add(FGameData::Get().Enemy(N).DisplayName); return L; }, [] { return Who; }, [](int32 I) { Who = I; }).OnEnter(Drop);
		P.Choice(TEXT("Drop them in ahead of you (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("1"), TEXT("10"), TEXT("50"), TEXT("300") }; }, [] { return Many; }, [](int32 I) { Many = I; }).OnEnter(Drop);
		P.Action(TEXT("The closest chain closes in now"), [Me] { FNewerEnemies* N = FNewerEnemies::Get(); if (!N || !N->Chains.Hurry()) Me->Say(TEXT("No chain close enough, or the car can't be caught right now")); }, [] { const FNewerEnemies* N = FNewerEnemies::Get(); return N ? N->Chains.Say() : FString(); });
		P.Switch(TEXT("Chains close in on the car"), "ChainsOn", [] { return FChainRings::bOn; }, [](bool b) { FChainRings::bOn = b; });
		P.Switch(TEXT("Mark the weak link in yellow"), "ChainWeakMark", [] { return FChainRings::bMarkWeak; }, [](bool b) { FChainRings::bMarkWeak = b; }).Starts(1);
		P.Number(TEXT("Time a chain takes to close"), TEXT("%"), "ChainTime", 10, 40, 300, 0, [] { return FChainRings::CloseTime * 100.0; }, [](double V) { FChainRings::CloseTime = V / 100.0; }).Starts(100);
		P.Number(TEXT("How fast a chain runs up at most"), TEXT("x"), "ChainSprint", 0.5, 1, 8, 1, [] { return FChainRings::Sprint; }, [](double V) { FChainRings::Sprint = V; }).Starts(4);
		P.Switch(TEXT("Rubber shrugs off small hits"), "RubberOn", [] { return FNewerEnemies::bRubber; }, [](bool b) { FNewerEnemies::bRubber = b; });
		P.Number(TEXT("Gets through kitchen armor without any upgrades"), TEXT("%"), "ArmorLeast", 5, 0, 100, 0, [] { return FNewerEnemies::ArmorLeast() * 100.0; }, [](double V)
		{
			// The number from the table isn't kept, so later changes there still count.
			FNewerEnemies::ArmorShare = FMath::IsNearlyEqual(float(V / 100.0), FGameData::Get().Rule("ArmorLeast"), 0.001f) ? -1.f : float(V / 100.0);
		}).Starts(FGameData::Get().Rule("ArmorLeast") * 100.0);
		P.Switch(TEXT("Kitchen armor comes off when washed or carried away (Heavy duty, Repo men, Mom tidies up)"), "ArmorWashOff", [] { return FEnemyDress::bWashOff; }, [](bool b) { FEnemyDress::bWashOff = b; });
		P.Switch(TEXT("Surfers dress for the map (where it has clothes of its own; off: the coast's)"), "CrowdClothes", [] { return FCrowdClothes::bOn; }, [](bool b) { FCrowdClothes::Set(b); });
		P.Switch(TEXT("The boss who comes back halfway wears new clothes, where the map has some"), "BossClothes", [] { return FCrowdClothes::bBosses; }, [](bool b) { FCrowdClothes::SetBosses(b); });
		P.Switch(TEXT("Surfers' faces: frozen, screaming and dizzy"), "CrowdFaces", [] { return ACrowd::bFaces; }, [](bool b) { ACrowd::bFaces = b; }).Starts(true);
		P.Choice(TEXT("Surfers' faces: everybody wears"), "CrowdFaceAll", [] { return TArray<FString>{ TEXT("What happens to them"), TEXT("As always"), TEXT("Frozen"), TEXT("Screaming"), TEXT("Dizzy") }; },
			[] { return ACrowd::FaceAll; }, [](int32 i) { ACrowd::FaceAll = FMath::Clamp(i, 0, 4); }).Starts(0);
		P.Switch(TEXT("Tough surfers wear their gear"), "ToughGear", [] { return FEnemyDress::bGear; }, [](bool b) { FEnemyDress::bGear = b; });
	}, [](UWorld* W) { return Round(W) != nullptr && FNewerEnemies::Get() != nullptr; });
}
