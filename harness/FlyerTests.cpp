// Tests for FlyerFacts.h: that the game reads data/tower_flyers.csv the way the table means it, and when the tip before the first flyers comes.
// Whether the table itself is true is harness/flyer_check.py's job. Run with: python3 harness/harness.py flyers
#include "Stage.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FlyerFacts.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowerAct.h"
#include <cstdio>
#include <functional>
#include <string>
#include <vector>

namespace
{
	std::vector<std::string> Failed;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failed.push_back(Msg); }
	std::string Str(const FString& S) { return TCHAR_TO_UTF8(*S); }

	void Facts()
	{
		const FGameData& D = FGameData::Get();
		for (const FDataRow& R : D.Table("towers").Rows)
		{
			const FName Tower(*R.Cells[0]);
			const FTowerInfo* I = D.Tower(Tower);
			if (!I || !I->bReady) continue;
			const FDataRow* Row = D.Table("tower_flyers").Find(Tower);
			Expect(Row != nullptr, "every tower has a row in tower_flyers: " + Str(Tower.ToString()));
			if (!Row) continue;
			const FFlyerFacts::FFact F = FFlyerFacts::Of(Tower);
			const FName Says = Row->Name("HitsFlyers");
			Expect((Says == "Always") == (F.Hits == FFlyerFacts::EHits::Always) && (Says == "Never") == (F.Hits == FFlyerFacts::EHits::Never) && (Says == "Path") == (F.Hits == FFlyerFacts::EHits::Path), "the game reads the row of " + Str(Tower.ToString()) + " as the table means it");
			if (F.Hits == FFlyerFacts::EHits::Path) Expect(F.Path >= 0 && I->Paths[F.Path] == Row->Name("Path") && F.FromTier == Row->Int("FromTier"), "the path and tier of " + Str(Tower.ToString()));
		}
		Expect(FFlyerFacts::Always("WaterCannon") && FFlyerFacts::HitsNow("WaterCannon", 0, 0) && FFlyerFacts::HitsNow("WaterCannon", 0, 6), "the water cannon always hits them");
		Expect(!FFlyerFacts::Always("Bank") && !FFlyerFacts::HitsNow("Bank", 6, 2) && !FFlyerFacts::HitsNow("Bank", 2, 6), "Clamantha never does");
		Expect(!FFlyerFacts::Always("Whirlpool") && !FFlyerFacts::HitsNow("Whirlpool", 0, 0) && !FFlyerFacts::HitsNow("Whirlpool", 6, 2) && !FFlyerFacts::HitsNow("Whirlpool", 2, 3) && FFlyerFacts::HitsNow("Whirlpool", 2, 4) && FFlyerFacts::HitsNow("Whirlpool", 0, 6), "the whirlpool does from Plughole 4 on");
		Expect(FFlyerFacts::TierOnPath("Whirlpool", 1) == 4 && FFlyerFacts::TierOnPath("Whirlpool", 0) == 0 && FFlyerFacts::TierOnPath("WaterCannon", 0) == 0, "the kite sits on Plughole's fourth tile and nowhere else");
		Expect(!FFlyerFacts::HitsNow("HermitCrab", 3, 2) && FFlyerFacts::HitsNow("HermitCrab", 4, 0) && !FFlyerFacts::HitsNow("HermitCrab", 2, 6) && FFlyerFacts::TierOnPath("HermitCrab", 0) == 4, "the hermit crab does from PropertyLadder 4 on");
		Expect(!FFlyerFacts::HitsNow("NoSuchTower", 6, 6), "a tower without a row never does");
	}

	int32 FreeSite(const ARoundGame& R, FName Type, int32 Not = INDEX_NONE)
	{
		for (int32 s = 0; s < R.Map().Sites.Num(); ++s) if (s != Not && TowerFit::Fits(R, R.Map().Sites[s], Type)) return s;
		return INDEX_NONE;
	}

	void Tip(bool bHaveMap)
	{
		if (!bHaveMap) { std::puts("        (no coast map here, so the tip wasn't tried in a round)"); return; }
		FFlyerFacts::bTip = true;
		UWorld* W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 7);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		Expect(R != nullptr, "a round on the coast");
		if (!R) return;
		FRoundSetup S;
		S.Difficulty = "Medium"; S.Towers = { "WaterCannon", "Bank", "Whirlpool", "Signpost" };
		R->UseSetup(S);
		R->Restart();
		// The first wave with somebody who flies.
		int32 First = 0;
		for (const FWaveInfo& Wave : R->AllWaves()) { for (const FWaveGroup& G : Wave.Groups) if (G.Count > 0 && FGameData::Get().Enemy(G.Enemy).bFlies && !First) First = Wave.Number; }
		Expect(First > 1, "the coast has a wave with flyers, and it isn't the first");
		if (First <= 1) return;
		Expect(R->GetPhase() == ERoundPhase::Ready && R->WaveInfo() && R->WaveInfo()->Number == 1 && !FFlyerFacts::WantsTip(*R), "no tip before wave 1, where nobody flies");
		R->SkipTo(First);
		Expect(R->GetPhase() == ERoundPhase::Ready && R->WaveInfo() && R->WaveInfo()->Number == First, "waiting for wave " + std::to_string(First) + ", the first with flyers");
		Expect(FFlyerFacts::WantsTip(*R), "no tower stands: the tip comes");
		const FString Both = FFlyerFacts::TipText(*R);
		Expect(Both.Contains(TEXT("Water cannon")) && Both.Contains(TEXT("Whirlpool")) && Both.Contains(TEXT("tier 4")) && !Both.Contains(TEXT("Clamantha")) && !Both.Contains(TEXT("Norbert")) && !Both.Contains(TEXT("weapons")), "it names the two of the four towers that can, and what the whirlpool needs: " + Str(Both));
		FFlyerFacts::bTip = false;
		Expect(!FFlyerFacts::WantsTip(*R), "switched off in F1: no tip");
		FFlyerFacts::bTip = true;

		R->Xp = 100000;
		const int32 Bank = FreeSite(*R, "Bank");
		ATowerActor* B = Bank != INDEX_NONE ? R->Build(Bank, "Bank") : nullptr;
		Expect(B != nullptr && FFlyerFacts::WantsTip(*R), "with only Clamantha standing the tip still comes");
		const int32 PoolAt = FreeSite(*R, "Whirlpool", Bank);
		ATowerActor* Pool = PoolAt != INDEX_NONE ? R->Build(PoolAt, "Whirlpool") : nullptr;
		Expect(Pool != nullptr && FFlyerFacts::WantsTip(*R), "a whirlpool without Plughole 4 doesn't count either");
		if (Pool)
		{
			while (Pool->Tier[1] < 4 && Pool->CanUpgrade(1)) Pool->Upgrade(1);
			Expect(Pool->Tier[1] == 4 && !FFlyerFacts::WantsTip(*R), "with Plughole 4 it does, and the tip is gone");
		}

		// Somebody who brought no tower that can is told about the car.
		S.Towers = { "Bank", "Signpost", "UrchinNursery", "LifeguardPost" };
		R->UseSetup(S);
		R->Restart();
		R->SkipTo(First);
		const FString Car = FFlyerFacts::TipText(*R);
		Expect(FFlyerFacts::WantsTip(*R) && Car.Contains(TEXT("Your car's weapons do")), "with four towers that can't, it says the car's weapons do: " + Str(Car));

		// With a tower that can, built before the wave: no tip at all.
		S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		R->UseSetup(S);
		R->Restart();
		R->Xp = 100000;
		const int32 Cannon = FreeSite(*R, "WaterCannon");
		Expect(Cannon != INDEX_NONE && R->Build(Cannon, "WaterCannon") != nullptr, "a water cannon is built");
		R->SkipTo(First);
		Expect(R->WaveInfo() && R->WaveInfo()->Number == First && !FFlyerFacts::WantsTip(*R), "with a water cannon standing there's no tip");
		// And not before the second wave with flyers.
		int32 Second = 0;
		for (const FWaveInfo& Wave : R->AllWaves()) for (const FWaveGroup& G : Wave.Groups) if (Wave.Number > First && G.Count > 0 && FGameData::Get().Enemy(G.Enemy).bFlies && !Second) Second = Wave.Number;
		if (Second)
		{
			S.Towers = { "Bank", "Signpost", "UrchinNursery", "LifeguardPost" };
			R->UseSetup(S); R->Restart(); R->SkipTo(Second);
			Expect(R->WaveInfo() && R->WaveInfo()->Number == Second && !FFlyerFacts::WantsTip(*R), "only before the first wave with flyers, not before wave " + std::to_string(Second));
		}
	}
}

int TestFlyers(const std::string& Repo, const std::string& Maps)
{
	GLogLevel = ELogVerbosity::Error;
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	const bool bHaveMap = !Maps.empty() && FStage::LoadMap(Maps, TEXT("Coast"));
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = { { "the_game_reads_the_table", [] { Facts(); } }, { "tip_before_the_first_flyers", [&] { Tip(bHaveMap); } } };
	int32 Bad = 0;
	for (const FCase& C : Cases)
	{
		Failed.clear();
		C.Run();
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	std::printf("\nFlyer tests: %d passed, %d failed\n", int32(Cases.size()) - Bad, Bad);
	return Bad ? 1 : 0;
}
