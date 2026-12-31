// Tests the gentler first hour (FirstHour.h): that a save which wasn't empty never changes, with the switch on or off,
// that nothing a player has is ever taken away, and what a new start gets instead. Run with: python3 harness/harness.py firsthour
#include "Stage.h"
#include "Arsenal.h"
#include "LootField.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FirstHour.h"
#include "GameData.h"
#include "Loadout.h"
#include "Misc/CommandLine.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "Tutorial.h"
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
	void Switch(int32 To) { FFirstHour::AskedOn = To; FFirstHour::AskedMost = FFirstHour::AskedGifts = FFirstHour::AskedPoints = FFirstHour::AskedRace = FFirstHour::AskedTipAfter = FFirstHour::AskedTips = -1; FFirstHour::bTipNext = false; FFirstHour::bTutorialNext = FFirstHour::bOfferNext = false; }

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

	/** The table ships with the switch on, since the owner said so on 25 December: an empty save is a new start without anybody asking for it. */
	void ShipsOn(const std::string& Repo)
	{
		Switch(-1); // what the table says
		Expect(FFirstHour::On(), "FirstHour in data/rules.csv is on");
		const std::string Dir = TempDir("ships");
		const UProfile* P = Open(Repo, Dir);
		Expect(P->IsNewStart() && P->IsGentle() && P->OffersTutorial() && P->StartPoints() == 200, "as it ships: an empty save is a new start, is offered the tutorial, and has 200 points to come");
		Switch(0);
	}

	/** With the switch off, an empty save is what it always was. */
	void OffIsAsAlways(const std::string& Repo)
	{
		Switch(0);
		Expect(!FFirstHour::On(), "the switch is off");
		const std::string Dir = TempDir("off");
		UProfile* P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->IsGentle() && !P->OffersTutorial(), "off: an empty save is no new start and is offered no tutorial");
		Expect(P->Loadout().Difficulty == "Medium", "an empty save has Medium picked, got " + std::string(TCHAR_TO_UTF8(*P->Loadout().Difficulty.ToString())));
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
		Expect(!P->IsNewStart() && !P->IsGentle() && !P->OffersTutorial() && !P->StartPoints(), "on: a save with one lost round is no new start");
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
		Expect(P->Loadout().Difficulty == "Medium", "a new start has Medium picked");
		Expect(P->OffersTutorial() && P->OwesStart(), "a new start is offered the tutorial");
		Expect(P->Loadout().Towers.Num() == 4 && P->TowerSpots() == 4 && !P->Owns("Tower", "Decoy"), "a new start begins with the same four towers");
		P->AnswerOffer();
		Expect(!P->OffersTutorial() && P->OwesStart() && P->EarlyGift() == "Tower_Decoy", "the question comes once, and what it promises is still to come");
		Expect(!Open(Repo, Dir)->OffersTutorial(), "also after loading");

		// Lost or won, it brings all of it the first time, and is over for good.
		const FPay Lost = P->FinishRound(Short(false));
		Expect(Lost.Opened.Num() == 1 && Lost.Opened[0] == "Tower_Decoy" && P->Owns("Tower", "Decoy"), "the tutorial brings the first tower, also when it's lost, got " + Names(Lost.Opened));
		Expect(Lost.Points == 200 && P->Points() == 200, "and its 200 points, got " + std::to_string(Lost.Points));
		Expect(P->BeforeFirstMapResult(), "the first map still gets the short card explanations after the tutorial");
		Expect(P->Stars() == 0 && !P->HasWon("Coast") && P->BestWave("Coast", "Easy") == 0 && P->Rounds() == 1, "the tutorial is no record and no star");
		Expect(!P->OwesStart() && !P->StartPoints() && !P->OffersTutorial(), "nothing of it is still to come");

		// Again, as often as somebody likes: no points, no tower, and it takes nothing from the first whole rounds.
		for (int32 i = 0; i < 3; ++i)
		{
			const int32 Payouts = P->Payouts();
			const FPay Again = P->FinishRound(Short(true));
			Expect(!Again.Points && Again.Opened.IsEmpty() && P->Points() == 200 && P->Rounds() == 1, "played again it brings nothing and counts as nothing");
			Expect(P->Payouts() == Payouts + 1, "but its saved round is known to be over");
		}
		Expect(P->EarlyGift() == "Tower_RampTower" && P->Stars() == 0 && !P->CanRace("Redwater"), "the first whole round still has its tower to bring");
		const FPay Next = P->FinishRound(Full("Medium", false, 12));
		Expect(!P->BeforeFirstMapResult(), "the first loss ends the card explanations");
		Expect(Next.Opened.Num() == 1 && Next.Opened[0] == "Tower_RampTower" && Next.Points == UProfile::PointsFor(Full("Medium", false, 12), false), "and brings it, also when it's lost, with its own points only, got " + Names(Next.Opened));

		// It's all in the file, and comes back.
		Expect(FileOf(Dir).find("firstHour") != std::string::npos, "a new start is written into its file");
		P = Open(Repo, Dir);
		Expect(!P->BeforeFirstMapResult(), "the explanations stay off after loading");
		Expect(P->IsNewStart() && !P->OwesStart() && P->Owns("Tower", "Decoy") && P->Owns("Tower", "RampTower") && !P->Owns("Tower", "HermitCrab"), "a new start comes back from its file as it was");

		const FPay Easy = P->FinishRound(Full("Easy", true));
		Expect(Easy.Points == 610 && Easy.bFirstWin && P->Stars() == 1, "the first real win on easy pays 610 and is a star, got " + std::to_string(Easy.Points));
		Expect(Easy.Opened.Num() == 1 && Easy.Opened[0] == "Race_Redwater" && P->CanRace("Redwater"), "it opens the race, and the tower of the first star came earlier, got " + Names(Easy.Opened));
		const FPay Medium = P->FinishRound(Full("Medium", true));
		Expect(Medium.Opened.Num() == 1 && Medium.Opened[0] == "Tower_HermitCrab", "the second star brings the one tower that's left of it, got " + Names(Medium.Opened));
		const FPay Nothing = P->FinishRound(Full("Medium", false, 20));
		Expect(Nothing.Opened.IsEmpty(), "from the third round on a round without a new star brings nothing, got " + Names(Nothing.Opened));

	}

	/** The question before the first map: skipping leaves the same save as playing, and nobody misses anything, whatever they do instead. */
	void SkippedTutorial(const std::string& Repo)
	{
		Switch(1);
		const std::string Dir = TempDir("skip");
		UProfile* S = Open(Repo, Dir);
		const FPay Skip = S->SkipTutorial();
		Expect(S->Rounds() == 0 && S->IsGentle() && !S->OffersTutorial() && !S->OwesStart(), "skipping is no round played, and the question is over");
		Expect(S->SkipTutorial().Points == 0 && S->Points() == 200, "skipping twice brings nothing more");
		S = Open(Repo, Dir);
		Expect(S->Points() == 200 && S->Owns("Tower", "Decoy") && !S->OffersTutorial() && !S->OwesStart() && S->EarlyGift() == "Tower_RampTower", "all of it comes back from the file");
		// Whoever plays it instead. Only now, because every open profile saves into the folder that was opened last.
		UProfile* W = Open(Repo, TempDir("skip-not"));
		const FPay Won = W->FinishRound(Short(true));
		Expect(Skip.Points == 200 && Won.Points == 200 && S->Points() == W->Points(), "skipped or won, the same points");
		Expect(Skip.Opened == Won.Opened && Skip.Opened.Num() == 1 && S->Owns("Tower", "Decoy"), "and the same tower, got " + Names(Skip.Opened));
		// From here on both saves get the same from the same rounds.
		for (const FRoundResult& R : { Full("Easy", false, 20), Full("Easy", true), Full("Easy", false, 10) })
		{
			const FPay A = S->FinishRound(R), B = W->FinishRound(R);
			Expect(A.Points == B.Points && A.Opened == B.Opened, "the same round brings the same: " + Names(A.Opened) + " and " + Names(B.Opened));
		}
		// The tutorial afterwards, out of curiosity.
		const int32 Had = S->Points();
		Expect(S->FinishRound(Short(true)).Points == 0 && S->Points() == Had, "played after skipping it pays nothing");

		// Started and quit before it could pay, and then a whole round: it brings the first points on top of its own.
		UProfile* Q = Open(Repo, TempDir("skip-quit"));
		Q->AnswerOffer();
		const FPay Whole = Q->FinishRound(Full("Easy", true));
		Expect(Whole.Points == 610 + 200 && Whole.bFirstWin && Whole.Opened.Contains("Race_Redwater") && Whole.Opened.Contains("Tower_Decoy") && !Q->OwesStart(), "the first whole round brings what the tutorial would have, got " + std::to_string(Whole.Points) + " and " + Names(Whole.Opened));
		Expect(Q->FinishRound(Full("Easy", true)).Points == UProfile::PointsFor(Full("Easy", true), false), "once");

		// The number is a rule, and F1 can change it.
		UProfile* F = Open(Repo, TempDir("skip-f1"));
		FFirstHour::AskedPoints = 50;
		Expect(F->StartPoints() == 50 && F->SkipTutorial().Points == 50, "F1's points count");
		FFirstHour::bOfferNext = true;
		Expect(F->OffersTutorial() && !F->StartPoints(), "F1 asks again, and promises nothing");
		Expect(F->SkipTutorial().Points == 0 && !F->OffersTutorial(), "once");

		// What F1 won for a save isn't a reason to ask a beginner's question.
		Switch(1);
		UProfile* C = Open(Repo, TempDir("skip-star"));
		C->WinMap("Coast", "Easy");
		Expect(!C->OffersTutorial(), "a save with a star isn't asked");
	}

	/** Files from the version where the first five waves came by themselves. */
	void FilesFromBefore(const std::string& Repo)
	{
		Switch(1);
		const auto Save = [&](const char* Tag, const std::string& Points, const std::string& Towers, const std::string& Rounds, const std::string& First)
		{
			const std::string Dir = TempDir(Tag);
			std::ofstream(Dir + "/Profile.json") << "{\"version\":1,\"points\":" << Points << ",\"unlocked\":{\"towers\":[" << Towers << "]},\"totals\":{\"rounds\":" << Rounds << ",\"pointsEarned\":" << Points << "},\"firstHour\":{" << First << "}}";
			return Open(Repo, Dir);
		};
		// Opened once, never played.
		UProfile* A = Save("before-new", "0", "", "0", "\"shortRoundDone\":false,\"shortRounds\":0");
		Expect(A->Notice.IsEmpty() && A->IsGentle() && A->OffersTutorial() && A->StartPoints() == 200, "before its first round: it's asked like a new save");
		// Lost the first try, the second was still to come. Nobody has asked this player anything yet.
		UProfile* B = Save("before-lost", "16", "\"Decoy\"", "1", "\"shortRoundDone\":false,\"shortRounds\":1");
		Expect(B->OffersTutorial() && B->OwesStart() && B->Owns("Tower", "Decoy") && B->EarlyGift() == "Tower_RampTower", "after one lost try: it's asked, and keeps its tower");
		const FPay Rest = B->SkipTutorial();
		Expect(B->Points() == 216 && Rest.Opened.Num() == 1 && Rest.Opened[0] == "Tower_RampTower", "and skipping brings what the second try would have, got " + Names(Rest.Opened));
		// Won, or lost twice: that player is through.
		for (const char* Tries : { "1", "2" })
		{
			UProfile* D = Save("before-done", "180", "\"Decoy\"", Tries, std::string("\"shortRoundDone\":true,\"shortRounds\":") + Tries);
			Expect(!D->OffersTutorial() && !D->OwesStart() && D->Points() == 180, "a finished short round is a finished tutorial");
			Expect(D->FinishRound(Full("Easy", true)).Points == 610, "and the first whole win pays its own points");
		}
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
		Expect(UProfile::EndlessGoal(2, 1) == 5 && UProfile::EndlessGoal(2, 5) == 0, "a partial record leaves the star as the goal");
		Expect(UProfile::EndlessGoal(5, 4) == 6 && UProfile::EndlessGoal(5, 5) == 6, "tying a five-wave record cannot beat it or earn the same star");
		Expect(UProfile::EndlessGoal(8, 8) == 9 && UProfile::EndlessGoal(8, 9) == 0, "one more wave than the record");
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
		P->FinishRound(Short(false)); P->FinishRound(Full("Easy", false, 8)); // two towers ahead of any star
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
	}

	/** Everything a player does between rounds and after them, the same on two saves. */
	void PlayOn(UProfile& P)
	{
		P.FinishRound(Full("Easy", true));
		P.FinishEndless("Coast", "Easy", 7);
		P.Buy("Buggy", "Engine");
		P.FinishRound(Full("Medium", false, 23));
		P.FinishRound(Full("Hard", true));
		FRoundResult Next = Full("Medium", true);
		Next.Map = "Redwater";
		P.WinMap("Coast", "Hard");
		P.FinishRound(Next);
		P.BuyCar("MonsterTruck");
		P.FinishRound(Full("Hard", false, 9));
	}

	/** The same save, played on the same way with the switch off and with it on, ends as the same file, byte for byte. */
	void OldSaveSameFile(const std::string& Repo)
	{
		const std::string Off = TempDir("same-off"), On = TempDir("same-on");
		Switch(0);
		{ UProfile* P = Open(Repo, Off); P->FinishRound(Full("Medium", false, 12)); P->Buy("Buggy", "Engine"); }
		std::error_code Ec;
		fs::copy(Off, On, fs::copy_options::recursive | fs::copy_options::overwrite_existing, Ec);
		Expect(!FileOf(Off).empty() && FileOf(Off) == FileOf(On), "two copies of a save with one lost round and a garage level");
		TArray<int32> Paid[2];
		for (int32 Side = 0; Side < 2; ++Side)
		{
			Switch(Side);
			UProfile* P = Open(Repo, Side ? On : Off);
			Expect(!P->IsNewStart() && !P->OffersTutorial(), "a save with progress is no new start, switch " + std::to_string(Side));
			PlayOn(*P);
			Paid[Side] = { P->Points(), P->Stars(), P->TowerSpots(), P->Rounds() };
			// Read once more with the switch as it is, and written again by a choice in the menu.
			P = Open(Repo, Side ? On : Off);
			FMenuPick Pick = P->Loadout();
			Pick.Difficulty = "Hard";
			P->Choose(Pick);
		}
		Expect(Paid[0] == Paid[1] && Paid[0][0] > 0 && Paid[0][1] >= 3, "the same points, stars and tower spots either way");
		Expect(FileOf(Off) == FileOf(On), "after ten more steps the two files are the same, byte for byte");
		Expect(FileOf(On).find("firstHour") == std::string::npos, "and nothing of the first hour is in them");
	}

	/** The switch flipped in the middle of a new save's first round: the round is finished and paid either way, and the save stays whole. */
	void FlippedHalfway(const std::string& Repo)
	{
		// On to off, in the middle of the short round.
		const std::string Dir = TempDir("flip-off");
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		Expect(P->OffersTutorial(), "a new start is about to play the tutorial");
		Switch(0);
		const FPay Won = P->FinishRound(Short(true));
		Expect(Won.Points == 200 && P->Points() == 200 && P->Rounds() == 1, "switched off halfway, the tutorial still pays its 200, got " + std::to_string(Won.Points));
		Expect(Won.Opened.IsEmpty() && P->Stars() == 0 && !P->HasWon("Coast") && P->BestWave("Coast", "Easy") == 0, "it's still no win on the map, and brings nothing early");
		Expect(!P->IsNewStart() && !P->OffersTutorial() && FileOf(Dir).find("firstHour") == std::string::npos, "from then on it's a save like any other, with the whole coast next");
		Expect(P->TowerSpots() == 4 && P->Loadout().Towers.Num() == 4, "with its four towers");
		P = Open(Repo, Dir);
		const FPay Easy = P->FinishRound(Full("Easy", true));
		Expect(Easy.Points == 610 && Easy.bFirstWin && Easy.Opened.Num() == 2 && Easy.Opened.Contains("Race_Redwater") && Easy.Opened.Contains("Tower_Decoy"), "and its first win is what it always was, got " + Names(Easy.Opened));
		Switch(1);
		P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->OffersTutorial() && P->Owns("Tower", "Decoy") && P->Points() == 810, "switched on again, it stays that save");

		// Lost instead of won, and off before the menu ever showed the short round again.
		Switch(1);
		UProfile* L = Open(Repo, TempDir("flip-lost"));
		Switch(0);
		const FPay Lost = L->FinishRound(Short(false, 3));
		Expect(Lost.Points == 200 && Lost.Opened.IsEmpty() && L->Rounds() == 1 && !L->OffersTutorial(), "a tutorial lost after the switch went off still pays its points");
		Expect(L->FinishRound(Short(true)).Points == 0, "once");

		// Off to on, in the middle of a usual first round.
		const std::string Other = TempDir("flip-on");
		Switch(0);
		UProfile* Q = Open(Repo, Other);
		Expect(!Q->IsNewStart() && !Q->OffersTutorial(), "off: an empty save starts a usual round");
		Switch(1);
		const FPay Usual = Q->FinishRound(Full("Easy", true));
		Expect(Usual.Points == 610 + 200 && Usual.bFirstWin && Q->Stars() == 1 && Q->HasWon("Coast") && Q->CanRace("Redwater"), "switched on halfway, the usual round is a win with its star, its 610, the first 200 and its race, got " + std::to_string(Usual.Points));
		Expect(Usual.Opened.Contains("Race_Redwater") && Usual.Opened.Contains("Tower_Decoy") && Q->Owns("Tower", "Decoy"), "and the tower of that star, got " + Names(Usual.Opened));
		Expect(!Q->OwesStart() && !Q->OffersTutorial(), "and nobody is asked about the tutorial after a whole round");
		Q = Open(Repo, Other);
		Expect(Q->Stars() == 1 && Q->Points() == 610 + 200 && Q->Owns("Tower", "Decoy") && Q->CanRace("Redwater"), "and all of it comes back from the file");
	}

	/** Without a cheaper first car: what a new start has earned by the time the report's clock says an hour and a half. */
	void FirstCarInTime(const std::string& Repo)
	{
		const int32 Bike = UProfile::PriceOf("Motorcycle");
		Expect(Bike == 1200, "the motorcycle costs 1,200, got " + std::to_string(Bike));
		// On Medium, losing every whole round at wave 23 (18 minutes each in the report): the short round and three losses, 62 minutes.
		Switch(1);
		UProfile* M = Open(Repo, TempDir("bike-medium"));
		FRoundResult First = Short(true);
		First.Difficulty = "Medium";
		M->FinishRound(First);
		for (int32 i = 0; i < 3; ++i) M->FinishRound(Full("Medium", false, 23));
		Expect(M->Points() >= Bike, "medium, every whole round lost: " + std::to_string(M->Points()) + " points after 62 minutes");
		// On Easy, winning (24 minutes a round): the short round, the coast and Redwater, without a point from the race between them. 64 minutes.
		UProfile* E = Open(Repo, TempDir("bike-easy"));
		E->FinishRound(Short(true));
		E->FinishRound(Full("Easy", true));
		FRoundResult Red = Full("Easy", true);
		Red.Map = "Redwater";
		E->FinishRound(Red);
		Expect(E->Points() >= Bike, "easy, winning: " + std::to_string(E->Points()) + " points after 64 minutes");
		Expect(UProfile::PriceOf("MonsterTruck") == 1800, "cars cost what the table says, for everybody");
	}

	/** The tip that Easy is one click away: who gets it, how often, and that nobody else ever hears of it. */
	void EasyTip(const std::string& Repo)
	{
		const std::string Dir = TempDir("tip");
		Switch(1);
		UProfile* P = Open(Repo, Dir);
		FRoundResult First = Short(true);
		First.Difficulty = "Medium";
		P->FinishRound(First);
		Expect(!P->OffersEasy(), "no tip after the short round");
		P->FinishRound(Full("Medium", false, 20));
		Expect(!P->OffersEasy(), "no tip after one lost round");
		P->FinishRound(Full("Medium", false, 22));
		Expect(P->OffersEasy() && P->EasyTipsSeen() == 0, "two whole rounds lost in a row on Medium: the tip, and it isn't counted before it was shown");
		P->SawEasyTip(); P->SawEasyTip();
		Expect(P->EasyTipsSeen() == 1, "shown once, counted once, got " + std::to_string(P->EasyTipsSeen()));
		// It comes back from the file, and the count goes on.
		P = Open(Repo, Dir);
		Expect(P->EasyTipsSeen() == 1 && !P->OffersEasy(), "the count is in the file, and the tip itself isn't there after loading");
		P->FinishRound(Full("Hard", false, 9));
		Expect(!P->OffersEasy(), "after the tip the count of lost rounds starts again");
		// A round that was left counts as lost, but the page never showed, so no tip is used up.
		P->FinishRound(Full("Medium", false, 3));
		Expect(P->OffersEasy(), "two more lost rounds, the second tip");
		P->FinishRound(Full("Medium", false, 12));
		Expect(P->OffersEasy() && P->EasyTipsSeen() == 1, "a tip that was never shown comes after the next loss");
		P->SawEasyTip();
		Expect(P->EasyTipsSeen() == 2, "the second one, shown");
		for (int32 i = 0; i < 4; ++i) { P->FinishRound(Full("Medium", false, 15)); Expect(!P->OffersEasy(), "never a third time"); }
		Expect(FileOf(Dir).find("\"easyTips\"") != std::string::npos, "the count is written into the new start's part of the file");

		// Never on Easy, and a round on Easy between two losses starts the count again.
		Switch(1);
		UProfile* E = Open(Repo, TempDir("tip-easy"));
		E->FinishRound(Short(true));
		for (int32 i = 0; i < 3; ++i) { E->FinishRound(Full("Easy", false, 20)); Expect(!E->OffersEasy(), "no tip for somebody who plays on Easy"); }
		E->FinishRound(Full("Medium", false, 20)); E->FinishRound(Full("Easy", false, 20)); E->FinishRound(Full("Medium", false, 20));
		Expect(!E->OffersEasy(), "a round on Easy in between starts the count again");

		// Never again after a win.
		Switch(1);
		UProfile* W = Open(Repo, TempDir("tip-won"));
		W->FinishRound(Short(true));
		W->FinishRound(Full("Medium", false, 20));
		W->FinishRound(Full("Easy", true));
		for (int32 i = 0; i < 3; ++i) { W->FinishRound(Full("Hard", false, 8)); Expect(!W->OffersEasy() && W->EasyTipsSeen() == 0, "no tip after a first win, however often a harder round is lost"); }

		// Not for a save that wasn't empty, and not with the switch off.
		const std::string Old = TempDir("tip-old");
		Switch(0);
		{ UProfile* Q = Open(Repo, Old); Q->FinishRound(Full("Medium", false, 12)); }
		Switch(1);
		UProfile* Q = Open(Repo, Old);
		for (int32 i = 0; i < 3; ++i) { Q->FinishRound(Full("Medium", false, 12)); Expect(!Q->OffersEasy(), "a save that wasn't empty never gets the tip"); }
		Q->SawEasyTip();
		Expect(Q->EasyTipsSeen() == 0 && FileOf(Old).find("firstHour") == std::string::npos && FileOf(Old).find("easyTips") == std::string::npos, "and its file has nothing new in it");
		Switch(1);
		UProfile* O = Open(Repo, TempDir("tip-off"));
		O->FinishRound(Short(true));
		O->FinishRound(Full("Medium", false, 20));
		Switch(0);
		O->FinishRound(Full("Medium", false, 20));
		Expect(!O->OffersEasy() && !O->IsNewStart(), "switched off before the second loss: no tip");

		// The rules: after three instead of two, at most once, and 0 for never.
		Switch(1);
		FFirstHour::AskedTipAfter = 3; FFirstHour::AskedTips = 1;
		UProfile* R = Open(Repo, TempDir("tip-rules"));
		R->FinishRound(Full("Medium", false, 20)); R->FinishRound(Full("Medium", false, 20));
		Expect(!R->OffersEasy(), "with the rule at 3, two losses aren't enough");
		R->FinishRound(Full("Medium", false, 20));
		Expect(R->OffersEasy(), "the third is");
		R->SawEasyTip();
		for (int32 i = 0; i < 4; ++i) R->FinishRound(Full("Medium", false, 20));
		Expect(!R->OffersEasy() && R->EasyTipsSeen() == 1, "and with at most one tip there's no second");
		FFirstHour::AskedTipAfter = 0; FFirstHour::AskedTips = -1;
		UProfile* N = Open(Repo, TempDir("tip-never"));
		for (int32 i = 0; i < 4; ++i) { N->FinishRound(Full("Medium", false, 20)); Expect(!N->OffersEasy(), "with the rule at 0 it never comes"); }

		// F1 can show it once on any save, and that one is never counted.
		Switch(0);
		UProfile* F = Open(Repo, Old);
		const std::string Was = FileOf(Old);
		FFirstHour::bTipNext = true;
		F->FinishRound(Full("Easy", false, 5));
		Expect(!F->OffersEasy() && FFirstHour::bTipNext, "F1's tip waits for a round above Easy");
		F->FinishRound(Full("Medium", false, 5));
		Expect(F->OffersEasy() && !FFirstHour::bTipNext, "F1's tip comes after the next lost round above Easy, on any save");
		F->SawEasyTip();
		Expect(F->EasyTipsSeen() == 0 && FileOf(Old).find("easyTips") == std::string::npos, "and it's never counted or written down");
		F->FinishRound(Full("Medium", false, 5));
		Expect(!F->OffersEasy(), "and comes once");

		// What the tip says is true after Medium and after Hard: the same map, fewer surfers, and much weaker ones.
		const FGameData& D = FGameData::Get();
		Expect(FFirstHour::TipText() == TEXT("Too hard? On Easy, surfers are fewer and much weaker."), "the tip's words");
		Expect(D.Waves(ARoundGame::WaveList("Coast", "Normal"), "Coast").Num() == 30, "every difficulty plays the same 30 waves of a map");
		const FDifficultyInfo* Easy = D.Difficulties.Find("Easy");
		for (const FName Above : { FName("Medium"), FName("Hard") })
		{
			const FDifficultyInfo* Was = D.Difficulties.Find(Above);
			Expect(Easy && Was && Easy->EnemyCount <= Was->EnemyCount * .5f + .001f, "\"fewer\": Easy has at most half the surfers of " + std::string(TCHAR_TO_UTF8(*Above.ToString())));
			Expect(Easy && Was && Easy->EnemyHealth <= Was->EnemyHealth * .5f && Easy->BossHealth <= Was->BossHealth * .5f && Easy->EnemyDamage <= Was->EnemyDamage * .5f, "\"much weaker\": at most half the health and half the damage of " + std::string(TCHAR_TO_UTF8(*Above.ToString())));
		}
	}

	/** The switch comes from the F1 menu after the save was read, the way the PC tried it: the menu's first question already gets the right answer. */
	void SwitchedInF1(const std::string& Repo)
	{
		const std::string Dir = TempDir("f1");
		Switch(0);
		const UProfile* P = Open(Repo, Dir);
		Expect(!P->IsNewStart() && !P->OffersTutorial(), "read with the switch off: an empty save like always");
		FFirstHour::AskedOn = 1; // what the F1 line does
		Expect(P->IsNewStart() && P->IsGentle() && P->OffersTutorial(), "switched on in F1, before anything was played or picked: Play asks about the tutorial");
		Expect(FileOf(Dir).find("firstHour") == std::string::npos, "asking writes nothing");
		FFirstHour::AskedOn = 0;
		Expect(!P->IsNewStart() && !P->OffersTutorial(), "switched off again before anything happened: an empty save like always");
		FFirstHour::AskedOn = 1;
		UProfile* Q = Open(Repo, Dir);
		const FPay Won = Q->FinishRound(Short(true));
		Expect(Won.Points == 200 && Won.Opened.Num() == 1 && Q->IsNewStart() && FileOf(Dir).find("firstHour") != std::string::npos, "and the short round it then plays is a new start's, written down");
		// A save with anything in it still isn't one, whenever the switch comes.
		const std::string Old = TempDir("f1-old");
		Switch(0);
		{ UProfile* O = Open(Repo, Old); O->FinishRound(Full("Medium", false, 12)); }
		const UProfile* O = Open(Repo, Old);
		FFirstHour::AskedOn = 1;
		Expect(!O->IsNewStart() && !O->IsGentle() && !O->OffersTutorial(), "a save with one round in it stays as it is when F1 switches it on");
	}

	/** F1's "win this map" and its stars, on an empty save that F1 switched on after it was read: a new start, as after a round or a pick in the menu. */
	void F1WinsOnNewStart(const std::string& Repo)
	{
		for (const bool bStars : { false, true })
		{
			const std::string What = bStars ? "F1 set three stars" : "F1 won the coast on Easy";
			const std::string Dir = TempDir(bStars ? "f1-stars" : "f1-win");
			Switch(0);
			UProfile* P = Open(Repo, Dir);
			FFirstHour::AskedOn = 1; // what the F1 line does
			Expect(P->IsNewStart() && FileOf(Dir).find("firstHour") == std::string::npos, "an empty save, switched on in F1 and nothing written yet");
			if (bStars) P->SetStars(3); else P->WinMap("Coast", "Easy");
			Expect(P->Stars() == (bStars ? 3 : 1), What + ": the stars are there");
			Expect(P->IsNewStart() && P->IsGentle(), What + ": it is still a new start");
			Expect(FileOf(Dir).find("firstHour") != std::string::npos, What + ": and that is written down");
			for (const FName Row : StarRows(P->Stars())) Expect(Has(*P, Row), What + ": nothing waits, but " + std::string(TCHAR_TO_UTF8(*Row.ToString())) + " isn't there");
			// The next start reads the same.
			const UProfile* Q = Open(Repo, Dir);
			Expect(Q->IsNewStart() && Q->IsGentle() && Q->Stars() == P->Stars(), What + ": the next start reads a new start with those stars");
		}
		// With the switch off, the same two leave a save that plays as always.
		Switch(0);
		const std::string Off = TempDir("f1-win-off");
		UProfile* O = Open(Repo, Off);
		O->WinMap("Coast", "Easy");
		Expect(!O->IsNewStart() && FileOf(Off).find("firstHour") == std::string::npos, "switched off, F1's win leaves a save like always");
	}

	/** The short round itself, in a real round on the coast. */
	void ShortRoundPlays(const std::string& Repo, bool bHaveMap)
	{
		Switch(0);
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
		const FMenuPick Pick = FTutorial::Pick();
		FRoundSetup S;
		S.Map = Pick.Map; S.Car = Pick.Car; S.Driver = Pick.Driver; S.Difficulty = Pick.Difficulty; S.Towers = Pick.Towers;
		R->UseSetup(S);
		Switch(1);
		{ const TGuardValue<FName> List(ARoundGame::Mode, FFirstHour::Waves()); R->Restart(); }
		// The switch goes off in the middle of it: the round stays the short one to its end.
		Switch(0);
		Expect(ARoundGame::Mode == "Normal", "the list for the next round is the usual one again");
		Expect(R->WaveCount() == 5 && R->PlayedList() == FFirstHour::Waves() && UProfile::Read(*R, "Coast").bShort, "the short round has 5 waves and says so");
		R->NumbersChanged();
		Expect(R->WaveCount() == 5 && R->AllWaves().Num() == 5, "new numbers from F1 leave it at its 5 waves");
		for (int32 i = 0; i < 600 && R->Wave() < 1; ++i) W->Step(1.0 / 30.0);
		Expect(R->Wave() == 1, "its first wave starts by itself");
		Expect(R->CarStats().Name == "Buggy" && R->CarStats().StartingWeapon == "SquirtGun" && R->Arms()->Load.WeaponLevel("SquirtGun") == 1, "the tutorial buggy has its level one squirt gun");
		for (int32 i = 0; i < 30 && !R->Crowd()->Surfers.Num(); ++i) W->Step(1.0 / 30.0);
		FSurfer* Carrier = R->Crowd()->Surfers.FindByPredicate([](const FSurfer& Surfer) { return Surfer.bChestCarrier && !Surfer.bDead; });
		Expect(Carrier != nullptr, "the first landing brings a chest carrier");
		if (Carrier)
		{
			const FVector At = Carrier->Pos;
			R->Crowd()->Hurt(*Carrier, Carrier->MaxHealth * 100.f, { INDEX_NONE, "SquirtGun" });
			FTutorial Tips;
			Tips.Now(*R, 0.);
			Expect(Tips.Now(*R, 1.) == FTutorial::ETip::Fight, "the pickup tip waits for the chest to land");
			for (int32 i = 0; i < 45; ++i) W->Step(1.0 / 30.0);
			const auto& Boxes = R->Loot()->Chests();
			Expect(Boxes.Num() == 1 && Boxes[0].bLanded && FVector::Dist2D(Boxes[0].At, At) < 1. && R->Loot()->SecondsLeft(Boxes[0]) > 100.f, "the first prize lands at the fight with time to fetch it");
			Tips.Now(*R, 2.);
			Expect(Tips.Now(*R, 3.) == FTutorial::ETip::Chest, "the first chest is explained even before ten wipeouts");
			for (int i = 1; i <= 270; ++i) Tips.Now(*R, 3. + i / 30.);
			Expect(Tips.Now(*R, 13.) != FTutorial::ETip::Chest, "a chest the driver passes up gives the other tips a turn");
		}
		R->Restart();
		Expect(R->WaveCount() == 30 && R->PlayedList() == "Normal", "and the round after it is a usual one");
	}

	/** The tips of the tutorial: each one when it helps, gone once it's done, and never in another round. */
	void TutorialTips(const std::string& Repo, bool bHaveMap)
	{
		using ETip = FTutorial::ETip;
		for (int32 i = 1; i < int32(ETip::Count); ++i)
		{
			const FString Says = FTutorial::Text(ETip(i));
			Expect(!Says.IsEmpty() && Says.Len() <= 60, "tip " + std::to_string(i) + " says something short");
		}
		Expect(FTutorial::Waves() == 5 && FTutorial::OfferText(0, FString()).Contains(TEXT("five short waves")), "the question's five waves are five");
		Expect(FTutorial::OfferText(180, TEXT("the tower Decoy")).Contains(TEXT("180 garage points and the tower Decoy")) && !FTutorial::OfferText(0, FString()).Contains(TEXT("you get")), "it promises what comes, and nothing to a save that has had it");
		if (!bHaveMap) return;
		Switch(0);
		const std::string Dir = TempDir("tips");
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* World = FStage::Open(FString(("-RoundTest=idle -Waves=Normal -Difficulty=Easy -ProfileDir=" + Dir).c_str()), 7);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (!R) { Expect(false, "a round on the coast"); return; }
		const FMenuPick Pick = FTutorial::Pick();
		Expect(Pick.Map == "Coast" && Pick.Difficulty == "Easy" && Pick.Car == "Buggy" && Pick.Towers.Num() == 4, "the tutorial brings its own picks");
		FRoundSetup S;
		S.Difficulty = Pick.Difficulty; S.Towers = Pick.Towers;
		R->UseSetup(S);
		FTutorial Tips;
		double Time = 100.;
		const auto See = [&](double Seconds) { ETip Up = ETip::None; for (double Until = Time + Seconds; Time < Until; Time += 1. / 30.) Up = Tips.Now(*R, Time); return Up; };
		R->Restart();
		Expect(!FTutorial::Is(R) && See(2.) == ETip::None, "a usual round has no tips");
		{ const TGuardValue<FName> List(ARoundGame::Mode, FFirstHour::Waves()); R->Restart(); }
		EAct Key = EAct::Count;
		Expect(FTutorial::Is(R) && See(2.) == ETip::Start && FTutorial::Button(ETip::Start, Key) && Key == EAct::Wave, "the first sign offers the bound wave key before asking for a tower");
		FTutorial::bTips = false;
		Expect(See(1.) == ETip::None, "F1 switches them off");
		FTutorial::bTips = true;
		Expect(See(2.) == ETip::Start && See(9.) == ETip::None, "the countdown stays quiet once the start sign has had a turn");
		R->StartWave();
		Expect(See(2.) == ETip::Fight, "the first wave: drive at them");
		Expect(See(15.) == ETip::None, "no build instruction while still looking for the first surfer");
		R->News.Kills = 10;
		Expect(See(2.) == ETip::Build && FTutorial::Button(ETip::Build, Key) && Key == EAct::Build, "after the first fight the build button has a job");
		R->HurtCar(R->CarMax() * .6f);
		Expect(See(2.) == ETip::Repair, "a hurt car goes first");
		R->News.Repairs = 1;
		Expect(See(2.) != ETip::Repair, "and is done after a repair");
		// The tower's own savings are enough for the tip about upgrades, and the one about goals waits for wave 4.
		R->Xp = 1000;
		ATowerActor* T = R->Build(0, "WaterCannon");
		if (!T) { Expect(false, "a tower for the tips"); return; }
		R->Xp = 0; R->SkipTo(3);
		Expect(See(2.) == ETip::None, "a tower stands already and there is nothing to pay for an upgrade");
		T->Bar = float(T->Price(0));
		Expect(See(2.) == ETip::Upgrade, "the tower's savings can pay it: upgrade it");
		T->Upgrade(0);
		R->News.TricksLanded = 1;
		Expect(See(2.) != ETip::Upgrade && See(2.) != ETip::Goal, "upgraded, and goals don't come up yet");
		R->SkipTo(5);
		Expect(R->Wave() == 4 && See(2.) == ETip::Goal, "wave 4: a tower can have a goal");
		R->ToggleGoal(*T, 0, 6);
		Expect(See(2.) != ETip::Goal, "and it's done once one has");
		FTutorial::ShowNext();
		R->Restart();
		Expect(!FTutorial::Is(R) && See(2.) != ETip::None && See(8.) == ETip::None, "F1 shows one in a usual round, for eight seconds");
	}

	/** The tip to finish one weapon first: only when it's true, once, and never for somebody who has won. */
	void FinishTip(const std::string& Repo)
	{
		const std::string Dir = TempDir("finish");
		Switch(1);
		FFirstHour::AskedFinish = -1; FFirstHour::bFinishNext = false;
		UProfile* P = Open(Repo, Dir);
		// What counts as spread thin, with the real tables.
		const auto Thin = [](std::vector<int32> Levels)
		{
			static const char* const Names[] = { "SharkPack", "BeachBall", "PersonalWave", "SquirtGun" };
			FLoadout L;
			L.Reset("SharkPack");
			L.Clear();
			for (size_t i = 0; i < Levels.size(); ++i) L.Give(Names[i], Levels[i]);
			Expect(size_t(L.Weapons.Num()) == Levels.size(), "the test's weapons are on the car");
			return L.IsSpreadThin();
		};
		Expect(Thin({ 3, 2, 2 }) && Thin({ 2, 2, 1 }) && Thin({ 3, 3, 3, 3 }), "several weapons, none near the top: spread thin");
		Expect(!Thin({ 4, 2, 2 }) && !Thin({ 5, 1, 1 }) && !Thin({ 3, 3, 3, 4 }), "one near its last level: not spread thin");
		Expect(!Thin({ 3, 3 }) && !Thin({ 3 }) && !Thin({}), "two weapons aren't several");
		Expect(!Thin({ 1, 1, 1 }), "too few levels to finish even one: nothing to tell");

		const auto Lost = [](bool bThin) { FRoundResult R = Full("Medium", false, 20); R.bSpreadThin = bThin; return R; };
		FRoundResult First = Short(false);
		First.bSpreadThin = true;
		P->FinishRound(First);
		Expect(!P->OffersFinishTip(), "never after the tutorial");
		P->FinishRound(Lost(false));
		Expect(!P->OffersFinishTip(), "not when it isn't true");
		Expect(FileOf(Dir).find("finishTipSeen") == std::string::npos, "nothing in the file before it was shown");
		P->FinishRound(Lost(true));
		Expect(P->OffersFinishTip() && !P->HasSeenFinishTip(), "lost and spread thin: the tip");
		P->FinishRound(Lost(true));
		Expect(P->OffersFinishTip(), "a page nobody saw doesn't use it up");
		P->SawFinishTip();
		Expect(P->OffersFinishTip() && P->HasSeenFinishTip(), "it stays up while its page is open");
		P->FinishRound(Lost(true));
		Expect(!P->OffersFinishTip(), "only once");
		P = Open(Repo, Dir);
		P->FinishRound(Lost(true));
		Expect(P->HasSeenFinishTip() && !P->OffersFinishTip(), "also after loading");
		// F1 brings it back, but only for a round where it's true.
		FFirstHour::bFinishNext = true;
		P->FinishRound(Lost(false));
		Expect(!P->OffersFinishTip() && FFirstHour::bFinishNext, "F1's tip waits for a round where it's true");
		P->FinishRound(Lost(true));
		Expect(P->OffersFinishTip(), "F1's tip comes on any save");
		P->SawFinishTip();
		Expect(!FFirstHour::bFinishNext, "and once");

		UProfile* W = Open(Repo, TempDir("finish-won"));
		FRoundResult Win = Full("Easy", true);
		Win.bSpreadThin = true;
		W->FinishRound(Win);
		Expect(!W->OffersFinishTip(), "never after a win");
		W->FinishRound(Lost(true));
		Expect(!W->OffersFinishTip(), "nor for a save that has won before");
		FFirstHour::AskedFinish = 0;
		UProfile* O = Open(Repo, TempDir("finish-off"));
		O->FinishRound(Lost(true));
		Expect(!O->OffersFinishTip(), "switched off it never comes");
		FFirstHour::AskedFinish = -1;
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
		{ "ships_on", [&] { ShipsOn(Repo); } },
		{ "off_is_as_always", [&] { OffIsAsAlways(Repo); } },
		{ "old_save_never_changes", [&] { OldSaveNeverChanges(Repo); } },
		{ "new_start", [&] { NewStart(Repo); } },
		{ "skipped_tutorial", [&] { SkippedTutorial(Repo); } },
		{ "files_from_before", [&] { FilesFromBefore(Repo); } },
		{ "bursts_spread", [&] { BurstsSpread(Repo); } },
		{ "nothing_is_taken_away", [&] { NothingIsTakenAway(Repo); } },
		{ "old_save_same_file", [&] { OldSaveSameFile(Repo); } },
		{ "flipped_halfway", [&] { FlippedHalfway(Repo); } },
		{ "first_car_in_time", [&] { FirstCarInTime(Repo); } },
		{ "easy_tip", [&] { EasyTip(Repo); } },
		{ "finish_tip", [&] { FinishTip(Repo); } },
		{ "switched_in_f1", [&] { SwitchedInF1(Repo); } },
		{ "f1_wins_on_new_start", [&] { F1WinsOnNewStart(Repo); } },
		{ "short_round_plays", [&] { ShortRoundPlays(Repo, bHaveMap); } },
		{ "tutorial_tips", [&] { TutorialTips(Repo, bHaveMap); } } };
	int32 Failed = 0;
	for (const FCase& C : Cases)
	{
		Failures.clear();
		C.Run();
		std::printf("  %s  %s\n", Failures.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failures) std::printf("        - %s\n", F.c_str());
		Failed += !Failures.empty();
	}
	Switch(0);
	std::error_code Ec;
	for (const auto& E : fs::directory_iterator("/tmp", Ec)) if (E.path().filename().string().rfind("wb-first-hour-" + std::to_string(getpid()) + "-", 0) == 0) fs::remove_all(E.path(), Ec);
	std::printf("\nFirst hour tests: %d passed, %d failed\n", int32(Cases.size()) - Failed, Failed);
	return Failed ? 1 : 0;
}
