// Tests the gentler first hour (FirstHour.h): that a save which wasn't empty never changes, with the switch on or off,
// that nothing a player has is ever taken away, and what a new start gets instead. Run with: python3 harness/harness.py firsthour
#include "Stage.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FirstHour.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <functional>
#include <string>
#include <unistd.h>
#include <vector>

namespace
{
	namespace fs = std::filesystem;
	std::vector<std::string> Failures;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failures.push_back(Msg); }

	std::string TempDir(const std::string& Tag)
	{
		const std::string Dir = "/tmp/wb-first-hour-" + std::to_string(getpid()) + "-" + Tag;
		std::error_code Ec;
		fs::remove_all(Dir, Ec);
		fs::create_directories(Dir, Ec);
		return Dir;
	}
	std::string FileOf(const std::string& Dir)
	{
		std::ifstream In(Dir + "/Profile.json", std::ios::binary);
		return In ? std::string((std::istreambuf_iterator<char>(In)), std::istreambuf_iterator<char>()) : std::string();
	}
	/** A profile on the files in this folder, read the way the game reads it when it starts. */
	UProfile* Open(const std::string& Repo, const std::string& Dir)
	{
		FCommandLine::Set(FString(("-DataDir=" + Repo + "/data -ProfileDir=" + Dir).c_str()));
		if (!FGameData::Get().Table("rules").Rows.Num()) FGameData::Reload();
		UProfile* P = NewObject<UProfile>(NewObject<UGameInstance>());
		FSubsystemCollectionBase Col;
		P->Initialize(Col);
		return P;
	}
	void Switch(int32 To) { FFirstHour::AskedOn = To; FFirstHour::AskedMost = FFirstHour::AskedGifts = FFirstHour::AskedTries = FFirstHour::AskedRace = -1; FFirstHour::AskedShare = -1.f; FFirstHour::bShortNext = false; }

	FRoundResult Full(FName Difficulty, bool bWon, int32 Cleared = 30)
	{
		FRoundResult R;
		R.Map = "Coast"; R.Difficulty = Difficulty; R.Waves = 30; R.Cleared = bWon ? 30 : Cleared; R.bWon = bWon; R.bMidBoss = R.Cleared >= 16; R.bEndBoss = bWon; R.Kills = 500; R.Seconds = 1200;
		return R;
	}
	FRoundResult Short(bool bWon, int32 Cleared = 2)
	{
		FRoundResult R;
		R.Map = "Coast"; R.Difficulty = "Easy"; R.Waves = 5; R.Cleared = bWon ? 5 : Cleared; R.bWon = bWon; R.bMidBoss = bWon; R.bShort = true; R.Kills = 100; R.Seconds = 260;
		return R;
	}
	/** Every tower and tower spot the stars open, by the name of its row. */
	TArray<FName> StarRows(int32 UpTo)
	{
		TArray<FName> Out;
		for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows) if (R.Name("Needs") == "Stars" && (R.Name("Kind") == "Tower" || R.Name("Kind") == "TowerSpot") && R.Int("Amount") <= UpTo) Out.Add(FName(*R.Cells[0]));
		return Out;
	}
	bool Has(const UProfile& P, FName Row)
	{
		const FDataRow& R = FGameData::Get().Table("unlocks").Get(Row);
		return R.Name("Kind") == "Tower" ? P.Owns("Tower", R.Name("Unlocks")) : P.TowerSpots() >= R.Int("Unlocks");
	}
	std::string Names(const TArray<FName>& L) { std::string S; for (const FName N : L) S += std::string(S.empty() ? "" : ", ") + TCHAR_TO_UTF8(*N.ToString()); return S; }

	// ---------------------------------------------------------------- the tests

	/** The table ships with the switch off. Then an empty save is what it always was. */
	void OffIsAsAlways(const std::string& Repo)
	{
		Switch(-1);
		Expect(!FFirstHour::On(), "FirstHour in data/rules.csv is off");
		const std::string Dir = TempDir("off");
		UProfile* P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->IsGentle() && !P->WantsShortRound("Coast"), "off: an empty save is no new start and gets no short round");
		Expect(P->Loadout().Difficulty == "Easy", "an empty save has Easy picked, got " + std::string(TCHAR_TO_UTF8(*P->Loadout().Difficulty.ToString())));
		Expect(P->PriceFor("MonsterTruck") == UProfile::PriceOf("MonsterTruck"), "off: cars cost what the table says");
		const FPay Lost = P->FinishRound(Full("Medium", false, 23));
		Expect(Lost.Opened.IsEmpty() && Lost.Points == 336, "off: a lost first round opens nothing and pays 336, got " + std::to_string(Lost.Points) + " and " + Names(Lost.Opened));
		const FPay Won = P->FinishRound(Full("Medium", true));
		Expect(Won.Points == 915 && Won.bFirstWin, "off: the first win on medium pays 915, got " + std::to_string(Won.Points));
		Expect(Won.Opened.Num() == 4 && Won.Opened.Contains("Race_Redwater") && Won.Opened.Contains("Tower_Decoy") && Won.Opened.Contains("Tower_RampTower") && Won.Opened.Contains("Tower_HermitCrab"), "off: that win opens the same four things as always, got " + Names(Won.Opened));
		Expect(P->Owns("Tower", "HermitCrab") && !P->Owns("Tower", "UrchinNursery") && P->TowerSpots() == 4 && P->Stars() == 2, "off: towers follow the stars");
		Expect(FileOf(Dir).find("firstHour") == std::string::npos, "off: the file has nothing new in it");
	}

	/** A save that has anything in it stays as it is when the switch comes on. */
	void OldSaveNeverChanges(const std::string& Repo)
	{
		const std::string Dir = TempDir("old");
		Switch(0);
		{
			UProfile* P = Open(Repo, Dir);
			P->FinishRound(Full("Medium", false, 12));
		}
		const std::string Before = FileOf(Dir);
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->IsGentle() && !P->WantsShortRound("Coast"), "on: a save with one lost round is no new start");
		Expect(P->PriceFor("MonsterTruck") == UProfile::PriceOf("MonsterTruck"), "on: an old save pays the full price for its first car");
		const FPay Won = P->FinishRound(Full("Medium", true));
		Expect(Won.Points == 915 && Won.Opened.Num() == 4, "on: an old save's first win pays and opens what it always did, got " + std::to_string(Won.Points) + " and " + Names(Won.Opened));
		Expect(P->Owns("Tower", "HermitCrab") && P->Stars() == 2, "on: an old save's towers follow the stars");
		P->SetStars(6);
		for (const FName Row : StarRows(6)) Expect(Has(*P, Row), "on: an old save with 6 stars has " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		Expect(Before.find("firstHour") == std::string::npos && FileOf(Dir).find("firstHour") == std::string::npos, "on: an old save's file has nothing new in it");
		// Points alone, a car or a garage level also mean somebody has played.
		for (int32 Kind = 0; Kind < 3; ++Kind)
		{
			const std::string Other = TempDir("old" + std::to_string(Kind));
			Switch(0);
			{ UProfile* Q = Open(Repo, Other); if (Kind == 0) Q->SetPoints(40); else if (Kind == 1) Q->Unlock("Car", "MonsterTruck"); else { Q->SetPoints(40); Q->Buy("Buggy", "Engine"); } }
			Switch(1);
			Expect(!Open(Repo, Other)->IsNewStart(), "on: a save with points, a car or a garage level is no new start, kind " + std::to_string(Kind));
		}
	}

	/** What a new start gets in its first rounds. */
	void NewStart(const std::string& Repo)
	{
		const std::string Dir = TempDir("new");
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		Expect(P->IsNewStart() && P->IsGentle(), "on: an empty save is a new start");
		Expect(P->Loadout().Difficulty == "Easy", "a new start has Easy picked");
		Expect(P->WantsShortRound("Coast") && !P->WantsShortRound("Redwater"), "a new start's first round on the coast is the short one");
		Expect(P->Loadout().Towers.Num() == 4 && P->TowerSpots() == 4 && !P->Owns("Tower", "Decoy"), "a new start begins with the same four towers");

		const FPay Lost = P->FinishRound(Short(false));
		Expect(Lost.Opened.Num() == 1 && Lost.Opened[0] == "Tower_Decoy" && P->Owns("Tower", "Decoy"), "the first round brings one tower, also when it's lost, got " + Names(Lost.Opened));
		Expect(Lost.Points == 16, "two short waves pay 16, got " + std::to_string(Lost.Points));
		Expect(P->Stars() == 0 && !P->HasWon("Coast") && P->BestWave("Coast", "Easy") == 0 && P->Rounds() == 1, "the short round is no record and no star");
		Expect(!P->ShortRoundDone() && P->WantsShortRound("Coast"), "a lost short round comes once more");

		const FPay Won = P->FinishRound(Short(true));
		Expect(Won.Points == 180 && !Won.bFirstWin, "the short round's win pays 180, got " + std::to_string(Won.Points));
		Expect(Won.Opened.Num() == 1 && Won.Opened[0] == "Tower_RampTower", "the second round brings the next tower, got " + Names(Won.Opened));
		Expect(P->Stars() == 0 && !P->HasWon("Coast") && !P->CanRace("Redwater") && Won.Stars == 0, "winning the short round is no win on the map: no star, no race");
		Expect(P->ShortRoundDone() && !P->WantsShortRound("Coast"), "after its win the short round is over for good");

		// It's all in the file, and comes back.
		Expect(FileOf(Dir).find("firstHour") != std::string::npos, "a new start is written into its file");
		P = Open(Repo, Dir);
		Expect(P->IsNewStart() && P->ShortRoundDone() && P->Owns("Tower", "Decoy") && P->Owns("Tower", "RampTower") && !P->Owns("Tower", "HermitCrab"), "a new start comes back from its file as it was");

		const FPay Easy = P->FinishRound(Full("Easy", true));
		Expect(Easy.Points == 610 && Easy.bFirstWin && P->Stars() == 1, "the first real win on easy pays 610 and is a star, got " + std::to_string(Easy.Points));
		Expect(Easy.Opened.Num() == 1 && Easy.Opened[0] == "Race_Redwater" && P->CanRace("Redwater"), "it opens the race, and the tower of the first star came earlier, got " + Names(Easy.Opened));
		const FPay Medium = P->FinishRound(Full("Medium", true));
		Expect(Medium.Opened.Num() == 1 && Medium.Opened[0] == "Tower_HermitCrab", "the second star brings the one tower that's left of it, got " + Names(Medium.Opened));
		const FPay Nothing = P->FinishRound(Full("Medium", false, 20));
		Expect(Nothing.Opened.IsEmpty(), "from the third round on a round without a new star brings nothing, got " + Names(Nothing.Opened));

		// Two short losses, and the real rounds begin.
		Switch(1);
		UProfile* Q = Open(Repo, TempDir("new2"));
		Q->FinishRound(Short(false, 1)); Q->FinishRound(Short(false, 3));
		Expect(Q->ShortRoundDone() && !Q->WantsShortRound("Coast") && Q->Owns("Tower", "Decoy") && Q->Owns("Tower", "RampTower"), "after two lost short rounds the real ones begin, with one tower from each");
	}

	/** Many stars at once: never more than two new things after one round, nothing lost, and all of it comes. */
	void BurstsSpread(const std::string& Repo)
	{
		const std::string Dir = TempDir("burst");
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		P->FinishRound(Short(true));
		// Hard on the first try is three stars: without the switch that's the race, four towers and a spot at once.
		const FPay Hard = P->FinishRound(Full("Hard", true));
		Expect(P->Stars() == 3 && Hard.Opened.Num() == 3 && Hard.Opened.Contains("Race_Redwater"), "three stars at once bring the race and two more things, got " + Names(Hard.Opened));
		int32 Rounds = 0, Most = 0;
		TArray<FName> Got = Hard.Opened;
		while (P->NextForStars() && P->NextForStars()->Int("Amount") <= 3 && Rounds < 20) { const FPay Next = P->FinishRound(Full("Hard", false, 10)); Most = FMath::Max(Most, Next.Opened.Num()); Got.Append(Next.Opened); ++Rounds; }
		Expect(Most <= 2 && Rounds == 1, "what's left comes two at a time over the next rounds, took " + std::to_string(Rounds) + " rounds with up to " + std::to_string(Most));
		for (const FName Row : StarRows(3)) Expect(Has(*P, Row), "after that, everything three stars open is there: " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		Expect(P->TowerSpots() == 5, "the fifth tower spot was handed over too");
		TSet<FName> Once(Got);
		Expect(Once.Num() == Got.Num(), "nothing was announced twice: " + Names(Got));

		// The endless star shares the round's two with the win before it.
		const FPay Win = P->FinishRound(Full("Hard", true));
		const FPay Extra = P->FinishEndless("Coast", "Hard", 5);
		Expect(P->Stars() == 4 && Win.Opened.Num() + Extra.Opened.Num() <= 2, "a win and its endless waves bring two things together at most, got " + Names(Win.Opened) + " and " + Names(Extra.Opened));

		// With the race as one of the two.
		Switch(1);
		FFirstHour::AskedRace = 1;
		UProfile* Q = Open(Repo, TempDir("burst2"));
		Q->FinishRound(Short(true));
		const FPay Strict = Q->FinishRound(Full("Hard", true));
		Expect(Strict.Opened.Num() == 2 && Strict.Opened.Contains("Race_Redwater"), "when the race counts, three stars bring the race and one more thing, got " + Names(Strict.Opened));
		FFirstHour::AskedRace = -1;

		// The F1 menu's stars don't wait.
		P->SetStars(8);
		for (const FName Row : StarRows(8)) Expect(Has(*P, Row), "F1's stars bring everything at once: " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
	}

	/** Switching it off again takes nothing away, and neither does switching it back on. */
	void NothingIsTakenAway(const std::string& Repo)
	{
		const std::string Dir = TempDir("keep");
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		P->FinishRound(Short(false)); P->FinishRound(Short(false)); // two towers ahead of any star
		P->FinishRound(Full("Hard", true));                          // three stars, most of it still waiting
		TArray<FName> Mine;
		for (const FName Row : StarRows(100)) if (Has(*P, Row)) Mine.Add(Row);
		Expect(Mine.Num() >= 3, "a new start with three stars has some towers: " + Names(Mine));

		Switch(0);
		Expect(P->IsNewStart() && !P->IsGentle(), "switched off, a new start plays as always");
		for (const FName Row : Mine) Expect(Has(*P, Row), "switched off, it still has " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		for (const FName Row : StarRows(3)) Expect(Has(*P, Row), "switched off, the stars open everything at once again: " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		P = Open(Repo, Dir);
		for (const FName Row : StarRows(3)) Expect(Has(*P, Row), "and after loading: " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		P->FinishRound(Full("Easy", false, 5));
		Expect(!P->IsNewStart() && FileOf(Dir).find("firstHour") == std::string::npos, "a round played with the switch off makes it a save like any other");

		Switch(1);
		P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->IsGentle(), "switched on again, it stays a save like any other");
		for (const FName Row : Mine) Expect(Has(*P, Row), "switched on again, it still has " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		for (const FName Row : StarRows(3)) Expect(Has(*P, Row), "switched on again, three stars still open " + std::string(TCHAR_TO_UTF8(*Row.ToString())));
		Expect(P->PriceFor("MonsterTruck") == UProfile::PriceOf("MonsterTruck"), "and it pays the full price for a car");
	}

	void FirstCarHalfPrice(const std::string& Repo)
	{
		Switch(1);
		UProfile* P = Open(Repo, TempDir("car"));
		const int32 Truck = UProfile::PriceOf("MonsterTruck"), Cat = UProfile::PriceOf("SnowCat");
		Expect(Truck == 1800 && P->PriceFor("MonsterTruck") == 900 && P->PriceFor("SnowCat") == Cat / 2, "a new start's first car costs half, got " + std::to_string(P->PriceFor("MonsterTruck")));
		Expect(P->PriceFor("Buggy") == 0, "the buggy stays free");
		P->SetPoints(899);
		Expect(!P->BuyCar("MonsterTruck"), "899 points don't buy it");
		P->SetPoints(1000);
		Expect(P->BuyCar("MonsterTruck") && P->Points() == 100 && P->Owns("Car", "MonsterTruck"), "900 points do, and 100 are left");
		Expect(P->PriceFor("SnowCat") == Cat, "the second car costs the full price");
		FFirstHour::AskedShare = 1.f;
		UProfile* Q = Open(Repo, TempDir("car2"));
		Expect(Q->IsNewStart() && Q->PriceFor("MonsterTruck") == Truck, "with the share at 1 the first car costs the full price too");
	}

	/** The short round itself, in a real round on the coast. */
	void ShortRoundPlays(const std::string& Repo, bool bHaveMap)
	{
		Switch(-1);
		const FGameData& D = FGameData::Get();
		const TArray<FWaveInfo> First = D.Waves(FFirstHour::Waves(), "Coast");
		Expect(First.Num() == 5 && D.Waves(ARoundGame::WaveList("Coast", "Normal"), "Coast").Num() == 30, "the short round has 5 waves and the coast still has 30");
		bool bBoss = false;
		if (First.Num()) for (const FWaveGroup& G : First.Last().Groups) bBoss |= G.Enemy == D.Table("maps").Get("Coast").Name("MidBoss");
		Expect(bBoss, "the short round ends with the coast's halfway boss");
		if (!bHaveMap) { std::puts("        (no coast map here, so the short round wasn't started)"); return; }
		const std::string Dir = TempDir("round");
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=idle -Waves=Normal -Difficulty=Easy -ProfileDir=" + Dir).c_str()), 7);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		Expect(R != nullptr, "a round on the coast");
		if (!R) return;
		Expect(R->WaveCount() == 30 && R->PlayedList() == "Normal" && !UProfile::Read(*R, "Coast").bShort, "a usual round has 30 waves and isn't the short one");
		// The way the menu starts it: the list counts for this one round.
		FRoundSetup S;
		S.Difficulty = "Easy"; S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		R->UseSetup(S);
		{ const TGuardValue<FName> List(ARoundGame::Mode, FFirstHour::Waves()); R->Restart(); }
		Expect(ARoundGame::Mode == "Normal", "the list for the next round is the usual one again");
		Expect(R->WaveCount() == 5 && R->PlayedList() == FFirstHour::Waves() && UProfile::Read(*R, "Coast").bShort, "the short round has 5 waves and says so");
		R->NumbersChanged();
		Expect(R->WaveCount() == 5 && R->AllWaves().Num() == 5, "new numbers from F1 leave it at its 5 waves");
		for (int32 i = 0; i < 600 && R->Wave() < 1; ++i) W->Step(1.0 / 30.0);
		Expect(R->Wave() == 1, "its first wave starts by itself");
		R->Restart();
		Expect(R->WaveCount() == 30 && R->PlayedList() == "Normal", "and the round after it is a usual one");
	}
}

int TestFirstHour(const std::string& Repo, const std::string& Maps)
{
	GLogLevel = ELogVerbosity::Error;
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	const bool bHaveMap = !Maps.empty() && FStage::LoadMap(Maps, TEXT("Coast"));
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = {
		{ "off_is_as_always", [&] { OffIsAsAlways(Repo); } },
		{ "old_save_never_changes", [&] { OldSaveNeverChanges(Repo); } },
		{ "new_start", [&] { NewStart(Repo); } },
		{ "bursts_spread", [&] { BurstsSpread(Repo); } },
		{ "nothing_is_taken_away", [&] { NothingIsTakenAway(Repo); } },
		{ "first_car_half_price", [&] { FirstCarHalfPrice(Repo); } },
		{ "short_round_plays", [&] { ShortRoundPlays(Repo, bHaveMap); } } };
	int32 Failed = 0;
	for (const FCase& C : Cases)
	{
		Failures.clear();
		C.Run();
		std::printf("  %s  %s\n", Failures.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failures) std::printf("        - %s\n", F.c_str());
		Failed += !Failures.empty();
	}
	Switch(-1);
	std::error_code Ec;
	for (const auto& E : fs::directory_iterator("/tmp", Ec)) if (E.path().filename().string().rfind("wb-first-hour-" + std::to_string(getpid()) + "-", 0) == 0) fs::remove_all(E.path(), Ec);
	std::printf("\nFirst hour tests: %d passed, %d failed\n", int32(Cases.size()) - Failed, Failed);
	return Failed ? 1 : 0;
}
