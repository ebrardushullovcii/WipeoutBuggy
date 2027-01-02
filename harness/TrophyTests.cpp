// Achievements, leaderboards and cloud saves, without any store: what was earned is never lost or given twice, and two computers never lose each other's save.
// Every "computer" is a process of its own with its own save folder, and they share one cloud folder, as with Steam. Run with: python3 harness/harness.py trophies
#include "Stage.h"
#include "CloudSaves.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "ModeTrophies.h"
#include "Newcomers.h"
#include "Barefoot.h"
#include "Crossing.h"
#include "PassportGifts.h"
#include "RoundOfWeek.h"
#include "TripLadders.h"
#include "Passport.h"
#include "Profile.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "SaveSteps.h"
#include "SaveWriter.h"
#include "Stores.h"
#include "TankHats.h"
#include "Trophies.h"
#include "TideBoard.h"
#include "TripBook.h"
#include "TripVacation.h"
#include "TrophyDesk.h"
#include "steam/steam_api.h"
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <functional>
#include <random>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

TUniquePtr<IGameStore> MakeSteamStoreForTest();

namespace
{
	namespace fs = std::filesystem;
	std::string Repo, Root;
	std::vector<std::string> Failures;
	void Expect(bool bGood, const std::string& What) { if (!bGood) Failures.push_back(What); }
	std::string S(const FString& T) { return TCHAR_TO_UTF8(*T); }
	std::string Read(const std::string& File) { std::ifstream In(File, std::ios::binary); return std::string((std::istreambuf_iterator<char>(In)), std::istreambuf_iterator<char>()); }
	void Write(const std::string& File, const std::string& Text) { fs::create_directories(fs::path(File).parent_path()); std::ofstream(File, std::ios::binary) << Text; }
	void Swap(std::string& In, const std::string& Old, const std::string& New) { const size_t At = In.find(Old); if (At != std::string::npos) In.replace(At, Old.size(), New); }
	int Files(const std::string& Dir, const std::string& With) { int N = 0; for (const auto& E : fs::directory_iterator(Dir)) N += E.path().filename().string().find(With) != std::string::npos; return N; }

	struct FOn { std::string Cloud; const TCHAR* Who = TEXT("anna"); bool bOnline = true; };
	/** The game is started on this computer, somebody does something, and it's closed again. What the child says it returns, by the names in Say. */
	std::vector<double> Start(const std::string& Pc, const FOn& On, std::function<void(UProfile&, std::vector<double>&)> Do)
	{
		const std::string Dir = Root + "/" + Pc, Out = Root + "/" + Pc + ".said";
		fs::create_directories(Dir);
		fs::remove(Out);
		std::fflush(stdout);
		const pid_t Child = fork();
		if (!Child)
		{
			Failures.clear();
			FHarnessFiles::Saved = Dir + "/saved/";
			FCommandLine::Set(FString(("-DataDir=" + Repo + "/data -ProfileDir=\"" + Dir + "\"").c_str()));
			if (!On.Cloud.empty())
			{
				FPretendStore::Folder = FString((Root + "/" + On.Cloud).c_str());
				FPretendStore::bPlugged = On.bOnline;
				FStores::Pretend(true);
				static_cast<FPretendStore&>(FStores::Get()).Who = On.Who;
			}
			{ FSafeFile Book(TEXT("RoadTripBook"), false); FSafeFile::EFound How; FTripBook::Get().Read(FSafeFile::MakeText(Book.Load(How))); }
			UProfile* P = NewObject<UProfile>(NewObject<UGameInstance>());
			FSubsystemCollectionBase Col;
			P->Initialize(Col);
			std::vector<double> Said;
			if (Do) Do(*P, Said);
			P->Deinitialize();
			FTrophies::Get().Keep(false);
			FSaveWriter::Get().Wait();
			std::ofstream File(Out);
			File.precision(17);
			for (const double V : Said) File << "v " << V << "\n";
			for (const std::string& F : Failures) File << "f " << Pc << ": " << F << "\n";
			File << "end\n";
			File.close();
			_exit(0);
		}
		int Status = 0;
		waitpid(Child, &Status, 0);
		std::vector<double> Said;
		std::ifstream In(Out);
		std::string Line;
		bool bEnd = false;
		while (std::getline(In, Line)) { if (Line == "end") bEnd = true; else if (Line[0] == 'v') Said.push_back(std::stod(Line.substr(2))); else Failures.push_back(Line.substr(2)); }
		if (!bEnd) Failures.push_back(Pc + ": the game crashed");
		return Said;
	}
	FRoundResult Round(FName Map, FName Difficulty, bool bWon, int32 Cleared = 12)
	{
		FRoundResult R;
		R.Map = Map; R.Difficulty = Difficulty; R.Waves = 30; R.Cleared = bWon ? 30 : Cleared; R.bWon = bWon; R.bMidBoss = R.Cleared >= 16; R.bEndBoss = bWon; R.Kills = 30000; R.Seconds = 1200;
		return R;
	}
	double Gross(const UProfile& P) { return P.Points() + UProfile::CostOf(*P.Raw); }
	const FOn Cloud{ "cloud" };

	// ---------------------------------------------------------------- achievements

	void TheList()
	{
		Start("list", {}, [](UProfile&, std::vector<double>&)
		{
			const TSet<FName> Counted = { "WavesCleared", "TowersBuilt", "RoundsLost", "CleanWins", "SmallWins", "LongestAir", "FlipsInRound", "RamsInRound", "BiggestCrowd", "BossLandings", "EvolvedAtOnce", "StyleInRace",
				"DriftSeconds", "Kilometres", "CartRaces", "SeaDives", "IdleWaves", "FirstWaveLosses", "LastWaveLosses", "Honks", "LastPlaces", "ModesPlayed", "Footprints" };
			const FTrophies& All = FTrophies::Get();
			Expect(FTrophies::All().Num() == 94, "the list has 94 lines, got " + std::to_string(FTrophies::All().Num()));
			for (const FTrophy& T : FTrophies::All())
			{
				Expect(All.Numbers.Has.Contains(T.Stat) || Counted.Contains(T.Stat), "somebody counts " + S(T.Stat.ToString()) + " for " + S(T.Name.ToString()));
				Expect(All.Need(T) >= 1., S(T.Name.ToString()) + " can be reached");
				if (T.bAll) Expect(All.Need(T) >= 2., S(T.Name.ToString()) + " wants more than one thing, got " + std::to_string(All.Need(T)));
				Expect(!All.Has(T.Name), "an empty save has nothing yet, but it has " + S(T.Name.ToString()));
			}
			for (const FBoard& B : FTrophies::Boards()) Expect(B.bTime ? FRaceData::Get().Tracks.ContainsByPredicate([&](const FRaceTrackRow& T) { return T.Name == B.Of; }) : FGameData::Get().Table("maps").Find(B.Of) != nullptr, S(B.Name.ToString()) + " is about something in the game");
		});
	}

	void CountsFromBefore()
	{
		Start("before", {}, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Hard", true)); for (int i = 0; i < 3; ++i) P.FinishRound(Round("Coast", "Easy", false)); P.Buy("Buggy", "Engine"); P.FinishRace("SaltRush", true, 3, FRaceFeel::RecordOf("SaltRush"), 95.5f); });
		fs::remove(Root + "/before/Trophies.json"); fs::remove(Root + "/before/Trophies.previous.json");
		for (const auto& E : fs::directory_iterator(Root + "/before")) if (E.path().filename().string().rfind("Trophies", 0) == 0) fs::remove(E.path());
		Start("before", {}, [](UProfile&, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			for (const FName N : { FName("WinCoast"), FName("HardOnce"), FName("FirstUpgrade"), FName("FirstRace") }) Expect(T.Has(N), "what was done before counts right away: " + S(N.ToString()));
			Expect(T.Found >= 4 && T.News.IsEmpty(), "one sign for all of them, got " + std::to_string(T.Found) + " and " + std::to_string(T.News.Num()) + " signs");
			Expect(T.BestScore("Race_SaltRush") == 95500, "the old race record is on the leaderboard, got " + std::to_string(T.BestScore("Race_SaltRush")));
		});
		Start("before", {}, [](UProfile& P, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			Expect(!T.Found && T.News.IsEmpty() && T.Has("WinCoast"), "the next start says nothing again");
			for (int i = 0; i < 2; ++i) P.BuyCar("MonsterTruck");
			P.Unlock("Car", "MonsterTruck");
			T.Add("WavesCleared", 1); T.Look();
			Expect(T.Has("FirstWave") && T.News.Num() == 1, "a new one gets its sign");
		});
	}

	/** One passport for all modes: play, achievements and games of the day, on two computers together. */
	void ThePassport()
	{
		const FOn Shared{ "passport-cloud" };
		const auto Say = [](const FPassportCount& C) { return std::to_string(C.Play) + "+" + std::to_string(C.Trophies) + "+" + std::to_string(C.Days); };
		Start("pass-a", Shared, [&](UProfile& P, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			Expect(Passport::Count().Stamps() == 0, "a new player's passport is empty, got " + Say(Passport::Count()));
			// A usual game: something happens every few seconds.
			Passport::Play("Races", 0, 1); for (int i = 1; i <= 600; ++i) Passport::Play("Races", i / 5, 1);
			Expect(Passport::Count().Play == 1, "ten minutes of racing are a stamp, got " + Say(Passport::Count()));
			// Somebody leaves the game standing for an hour and then goes on.
			const double Was = T.Counted("PlaySeconds");
			for (int i = 0; i < 3600; ++i) Passport::Play("Races", 120, 1);
			Expect(T.Counted("PlaySeconds") == Was, "a game that stands around brings nothing");
			Passport::Play("Races", 121, 1);
			Expect(FMath::IsNearlyEqual(T.Counted("PlaySeconds") - Was, 180., .01), "and never more than three minutes of it afterwards, got " + std::to_string(T.Counted("PlaySeconds") - Was));
			// Another mode goes into the same passport.
			Passport::Play("TowerDefense", 0, 1); for (int i = 1; i <= 420; ++i) Passport::Play("TowerDefense", i, 1);
			Expect(Passport::Count().Play == 2, "minutes of two modes add up, got " + Say(Passport::Count()));
			T.Spoil(true); Passport::Play("TowerDefense", 9999, 1); for (int i = 0; i < 1200; ++i) Passport::Play("TowerDefense", 10000 + i, 1); Passport::DayDone("TowerDefense"); T.Spoil(false);
			Expect(Passport::Count().Stamps() == 2, "a game with changed F1 rules doesn't count, got " + Say(Passport::Count()));
			Passport::DayDone("Survival"); Passport::DayDone("Races"); Passport::DayDone("TowerDefense");
			Expect(Passport::Count().Days == 2, "only the first game of the day brings something, got " + Say(Passport::Count()));
			P.FinishRound(Round("Coast", "Easy", true));
			int32 Worth = 0;
			for (const FTrophy& X : FTrophies::All()) if (T.Has(X.Name)) Worth += X.Points <= 5 ? 1 : X.Points <= 10 ? 2 : X.Points <= 20 ? 3 : 4;
			Expect(Worth > 0 && Passport::Count().Trophies == Worth, "achievements are stamps, got " + Say(Passport::Count()) + " instead of " + std::to_string(Worth));
			P.Save();
		});
		Start("pass-b", Shared, [&](UProfile& P, std::vector<double>&)
		{
			P.TakeInCloud();
			const FPassportCount C = Passport::Count();
			Expect(C.Play == 2 && C.Days == 2 && C.Trophies > 0, "the other computer has the same passport, got " + Say(C));
			FTrophies::Get().Add("PlaySeconds", 48000);
			const FPassportCount D = Passport::Count();
			Expect(D.Play >= 82 && D.Pages() == D.Stamps() / 10 && D.Gifts() == D.Pages(), "a page has ten stamps, got " + Say(D));
			FTrophies::Get().Add("PlaySeconds", 600000);
			Expect(Passport::Count().Gifts() == 48 && Passport::Count().Pages() > 48, "after the last gift the pages go on");
		});
	}

	/** Every full page is one pick out of three, and the cloud knows what was picked. */
	void TheGifts()
	{
		const FOn Shared{ "gifts-cloud" };
		const int32 All = PassportGifts::All().Num();
		Expect(All == 48, "there are 48 gifts, got " + std::to_string(All));
		FName First;
		Start("gift-a", Shared, [&](UProfile& P, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			Expect(PassportGifts::Waiting() == 0 && PassportGifts::HowMany() == 0, "nobody begins with a gift");
			T.Add("PlaySeconds", 6000);
			Expect(PassportGifts::Waiting() == 1, "a full page is a gift to pick, got " + std::to_string(PassportGifts::Waiting()));
			const TArray<FName> Three = PassportGifts::Offers();
			Expect(Three.Num() == 3 && Three == PassportGifts::Offers(), "it's always the same three");
			if (Three.Num() != 3) return;
			TSet<EGift> Kinds;
			for (const FName N : Three) if (const FPassportGift* G = PassportGifts::Find(N)) Kinds.Add(G->Kind);
			Expect(Kinds.Num() == 3, "of three different kinds");
			FName Not;
			for (const FPassportGift& G : PassportGifts::All()) if (!Three.Contains(G.Name)) { Not = G.Name; break; }
			Expect(!PassportGifts::Take(Not) && !PassportGifts::Owns(Not), "nobody takes one that wasn't offered");
			First = Three[0];
			Expect(PassportGifts::Take(First) && PassportGifts::Owns(First) && !PassportGifts::Waiting(), "one is taken");
			Expect(!PassportGifts::Take(Three[1]), "and only one");
			const EGift Kind = PassportGifts::Find(First)->Kind;
			Expect(PassportGifts::Worn(Kind) && PassportGifts::Worn(Kind)->Name == First, "and it's on right away");
			PassportGifts::Wear(Kind, NAME_None);
			Expect(!PassportGifts::Worn(Kind), "it comes off again");
			P.Save();
		});
		Start("gift-b", Shared, [&](UProfile& P, std::vector<double>&)
		{
			P.TakeInCloud();
			Expect(PassportGifts::HowMany() == 1 && PassportGifts::Waiting() == 0, "the other computer has it too, and no second pick for the same page, waiting " + std::to_string(PassportGifts::Waiting()) + ", owned " + std::to_string(PassportGifts::HowMany()));
			// Everything there is, one page after the other.
			FTrophies::Get().Add("PlaySeconds", 600000);
			int32 Picks = 0;
			while (PassportGifts::Waiting() && Picks < 60) { const TArray<FName> Three = PassportGifts::Offers(); if (!Three.Num() || !PassportGifts::Take(Three.Last())) break; ++Picks; }
			Expect(Picks == All - 1 && PassportGifts::HowMany() == All && !PassportGifts::Waiting() && !PassportGifts::Offers().Num(), "and at the end somebody has them all, after " + std::to_string(Picks) + " picks");
		});
	}

	/** The same round for everybody, whatever they have, and a different one next week. */
	void TheWeek()
	{
		TSet<FName> Maps, Cars;
		for (int32 W = 2900; W < 3010; ++W)
		{
			const FMenuPick A = RoundOfWeek::Pick(W), B = RoundOfWeek::Pick(W);
			Expect(A.Map == B.Map && A.Car == B.Car && A.Driver == B.Driver && A.Towers == B.Towers, "a week is always the same round");
			Expect(A.Difficulty == "Medium", "it's on Medium");
			Expect(A.Towers.Num() == FMath::Min(6, UProfile::MostTowerSpots()) && TSet<FName>(A.Towers).Num() == A.Towers.Num(), "six different towers");
			Expect(UProfile::InGame("Map", A.Map) && UProfile::InGame("Car", A.Car) && UProfile::InGame("Driver", A.Driver), "all of it is in the game");
			for (const FName T : A.Towers) Expect(UProfile::InGame("Tower", T), "every tower is in the game");
			Maps.Add(A.Map); Cars.Add(A.Car);
		}
		Expect(Maps.Num() == FGameData::Get().Table("maps").Rows.Num(), "two years of weeks see every map, got " + std::to_string(Maps.Num()));
		Expect(Cars.Num() > 10, "and many cars, got " + std::to_string(Cars.Num()));
	}

	TSharedRef<FJsonObject> Json(const char* Text);

	/** What was bought once is there in the other modes, and footprints are counted once. */
	void NobodyPaysTwice()
	{
		Start("cross", {}, [](UProfile& P, std::vector<double>&)
		{
			FName Car;
			for (const FName C : TripLadders::Cars()) if (!P.Owns("Car", C) && UProfile::InGame("Car", C)) { Car = C; break; }
			Expect(!Car.IsNone() && !Crossing::Owns("Car", Car), "a new player has few cars");
			P.Unlock("Car", Car); P.Save();
			Expect(Crossing::Owns("Car", Car), "a car from the garage is known to Survival");
			Expect(!P.Owns("Tower", "Gnorman"), "Gnorman is still hiding");
			FSafeFile Tide(TEXT("Tide"), false); FSafeFile::EFound How; Tide.Load(How);
			Tide.SaveText(TEXT(R"({"version":1,"Crew":2,"Gnorman":true})"));
			FModeTrophies::Saved();
			Expect(Crossing::Settle(P) && P.Owns("Tower", "Gnorman"), "found in Tower Defense, he comes along to Wipeout");
			Expect(!Crossing::Settle(P), "and only once");
			Barefoot::Win("Wipeout", "Coast"); Barefoot::Win("Wipeout", "Coast"); Barefoot::Win("Races", "Coast");
			FTrophies::Get().Look();
			Expect(Barefoot::Count() == 2 && Barefoot::Count("Wipeout") == 1 && Barefoot::Has("Races", "Coast"), "one footprint for each place, got " + std::to_string(Barefoot::Count()));
			Expect(FTrophies::Get().Has("Barefoot"), "and the achievement for the first one");
			FTrophies::Get().TakeIn(*Json(R"({"bests":{"Foot_Wipeout_Dunes":1,"Footprints":1}})"));
			Expect(Barefoot::Count() == 3 && FTrophies::Get().BestOf("Footprints") == 3., "two other places from another computer add up, got " + std::to_string(Barefoot::Count()) + " and " + std::to_string(FTrophies::Get().BestOf("Footprints")));
			Barefoot::TakeBack();
			Expect(Barefoot::Count() == 0, "F1 washes them away");
		});
	}

	/** Somebody who had the longer races off when they came from an older version has a time for the short track too, which nobody else races for. */
	void ShortTrackStaysOff()
	{
		Start("short", {}, [](UProfile& P, std::vector<double>&) { P.FinishRace("SaltRush", true, 3, FRaceFeel::BoardRecord("SaltRush"), 95.5f); P.FinishRace("SaltRush", true, 3, "SaltRush", 45.f); });
		std::vector<fs::path> Gone; for (const auto& E : fs::directory_iterator(Root + "/short")) if (E.path().filename().string().rfind("Trophies", 0) == 0) Gone.push_back(E.path());
		for (const auto& E : Gone) fs::remove(E);
		FRaceFeel::bFast = false;
		Start("short", {}, [](UProfile&, std::vector<double>&) { const int Is = FTrophies::Get().BestScore("Race_SaltRush"); Expect(Is == 95500, "the time on the short track stays off the leaderboard, got " + std::to_string(Is)); });
		FRaceFeel::bFast = true;
	}

	/** Nobody is there for days. Then everything goes over once, and again when the store has lost it. */
	void HandedOverLater()
	{
		Start("later", {}, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); FTrophies::Get().Add("WavesCleared", 5); FTrophies::Get().Add("Kills", 170000); FTrophies::Get().Look(); FTrophies::Get().Score("Endless_Coast", 7); });
		Start("later", { "later-cloud", TEXT("anna"), false }, [](UProfile&, std::vector<double>&)
		{
			FPretendStore& Store = static_cast<FPretendStore&>(FStores::Get());
			Expect(!UTrophyDesk::HandOver(Store) && !Store.Gifts && !UTrophyDesk::SendScore(Store), "offline nothing goes over");
			FPretendStore::bPlugged = true;
			UTrophyDesk::HandOver(Store);
			const int32 Many = FTrophies::Get().HowMany();
			Expect(Many >= 2 && Store.Gifts == Many && Store.Given.Contains("FirstWave") && Store.Given.Contains("WinCoast"), "online all of them go over, got " + std::to_string(Store.Gifts) + " of " + std::to_string(Many));
			Expect(!UTrophyDesk::HandOver(Store) && Store.Gifts == Many, "and only once");
			Expect(UTrophyDesk::SendScore(Store) && Store.Scores.FindRef("Endless_Coast") == 7 && !UTrophyDesk::SendScore(Store), "the score goes up once");
			FTrophies::Get().Score("Endless_Coast", 5);
			Expect(!UTrophyDesk::SendScore(Store), "a worse score stays home");
			Expect(Store.Far.FindRef("Kills1M") == 170000., "the store knows how far it is, got " + std::to_string(Store.Far.FindRef("Kills1M")));
			Store.Given.Remove("WinCoast"); Store.Given.Add("HatTrickNoSuchThing"); Store.Given.Add("FirstFlip");
			UTrophyDesk::HandOver(Store);
			Expect(Store.Given.Contains("WinCoast"), "what the store has lost it gets again");
			Expect(FTrophies::Get().Has("FirstFlip") && FTrophies::Get().News.IsEmpty(), "what the store has is earned here too, without a sign");
		});
		Start("later", { "later-cloud", TEXT("ben") }, [](UProfile&, std::vector<double>&)
		{
			FPretendStore& Store = static_cast<FPretendStore&>(FStores::Get());
			Expect(!UTrophyDesk::HandOver(Store) && !Store.Gifts && !UTrophyDesk::SendScore(Store), "somebody else's account gets nothing");
			Expect(!FCloudSaves::Get().IsOn(), "and their cloud doesn't get this save");
		});
	}

	void F1DoesntCount()
	{
		Start("f1", {}, [](UProfile& P, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			P.KeepCopy(); P.UnlockEverything();
			const int32 Free = T.HowMany();
			Expect(Free == 0, "what F1 gives isn't earned, got " + std::to_string(Free));
			P.FinishRound(Round("Coast", "Easy", true));
			T.Spoil(true); T.Add("WavesCleared", 1); T.Score("Endless_Coast", 50); T.Look(); T.Spoil(false);
			Expect(!T.Has("FirstWave") && !T.BestScore("Endless_Coast"), "a round with changed rules doesn't count");
			T.Give("LastPlace"); Expect(T.Has("LastPlace") && T.News.Contains("LastPlace"), "F1 can give one"); T.TakeBack("LastPlace"); Expect(!T.Has("LastPlace"), "and take it back");
			T.ForgetAll(); T.Look();
			Expect(!T.HowMany(), "forgotten ones don't come right back");
		});
		Start("f1", {}, [](UProfile& P, std::vector<double>&)
		{
			FTrophies& T = FTrophies::Get();
			T.Look();
			Expect(!T.HowMany(), "and not after the next start either, got " + std::to_string(T.HowMany()));
			T.Add("WavesCleared", 1); T.Look();
			Expect(T.Has("FirstWave"), "after that it counts again");
		});
	}

	// ---------------------------------------------------------------- the cloud

	/** Nothing in any save file changes without a cloud. */
	void NoCloudNoTrace()
	{
		Start("alone", {}, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		Expect(Read(Root + "/alone/Profile.json").find("\"cloud\"") == std::string::npos, "without a cloud the save has nothing new in it");
		Expect(!fs::exists(Root + "/alone/ThisDevice.json"), "and no file for it");
	}

	void TwoComputers()
	{
		double Points = 0, Cost = 0;
		const auto Say = [](UProfile& P, std::vector<double>& Out) { Out = { double(P.Points()), double(P.Rounds()), double(P.Stars()), UProfile::CostOf(*P.Raw), double(P.AllKills()) }; };
		const auto First = Start("a", Cloud, [&](UProfile& P, std::vector<double>& Out) { P.FinishRound(Round("Coast", "Medium", true)); Say(P, Out); });
		const auto OnB = Start("b", Cloud, [&](UProfile& P, std::vector<double>& Out) { Expect(P.HasWon("Coast"), "a new computer has the other one's win"); Say(P, Out); });
		Expect(First == OnB, "and everything else: points, rounds and stars");
		// Both play without the internet.
		const auto A = Start("a", { "cloud", TEXT("anna"), false }, [&](UProfile& P, std::vector<double>& Out) { const double Was = Gross(P); P.FinishRound(Round("Coast", "Hard", true)); P.FinishRound(Round("Coast", "Easy", false)); P.Buy("Buggy", "Engine"); Out = { Gross(P) - Was, UProfile::CostOf(*P.Raw) }; FTrophies::Get().Add("TowersBuilt", 4); });
		const auto B = Start("b", { "cloud", TEXT("anna"), false }, [&](UProfile& P, std::vector<double>& Out) { const double Was = Gross(P); P.FinishRound(Round("Coast", "Easy", true, 30)); P.Buy("Buggy", "Engine"); P.Buy("Buggy", "Tires"); P.FinishRace("SaltRush", true, 2, NAME_None, 90.f); Out = { Gross(P) - Was, UProfile::CostOf(*P.Raw) }; FTrophies::Get().Add("TowersBuilt", 3); });
		// Online again: each has to be there twice at most.
		Start("a", Cloud, nullptr); Start("b", Cloud, nullptr);
		std::vector<double> EndA, EndB;
		const auto Check = [&](UProfile& P, std::vector<double>& Out)
		{
			Say(P, Out);
			Expect(P.Level("Buggy", "Engine") == 1 && P.Level("Buggy", "Tires") == 1, "both upgrades are there");
			Expect(P.HasWon("Coast", "Hard") && P.HasWonRace("SaltRush"), "both wins are there");
			Out.push_back(FTrophies::Get().Counted("TowersBuilt"));
		};
		EndA = Start("a", Cloud, Check); EndB = Start("b", Cloud, Check);
		Expect(EndA == EndB, "both computers have the same");
		Points = First[0] + First[3] + A[0] + B[0]; Cost = EndA[3];
		Expect(EndA[0] == Points - Cost, "points: everything earned on both, and the engine that both bought is paid once. Expected " + std::to_string(Points - Cost) + ", got " + std::to_string(EndA[0]));
		Expect(EndA[1] == 4, "four rounds in total, got " + std::to_string(EndA[1]));
		Expect(EndA[5] == 7, "seven towers in total, got " + std::to_string(EndA[5]));
		const std::string Was = Read(Root + "/a/Profile.json");
		for (int i = 0; i < 3; ++i) { Start("a", Cloud, nullptr); Start("b", Cloud, nullptr); }
		Expect(Read(Root + "/a/Profile.json") == Was, "starting it again and again changes nothing");
		Expect(Files(Root + "/cloud", ".json") == 2, "one letter for each computer");
	}

	/** Three computers, a few hundred steps in any order, half of them offline. At the end all three must have everything. */
	void AnyOrder(int Seed)
	{
		std::mt19937 Dice(Seed);
		const std::string Name = "mix" + std::to_string(Seed);
		const auto Roll = [&](int N) { return int(Dice() % N); };
		double Earned = 0, Kills = 0; int Rounds = 0;
		for (int i = 0; i < 40; ++i)
		{
			const int What = Roll(5), Which = Roll(4), Pc = Roll(3);
			const bool bOnline = Roll(2);
			const auto Got = Start(Name + "-" + std::to_string(Pc), { Name, TEXT("anna"), bOnline }, [&](UProfile& P, std::vector<double>& Out)
			{
				static const FName Parts[] = { "Engine", "Tires", "Boost", "Armor" }, Hards[] = { "Easy", "Medium", "Hard", "Easy" };
				const double Was = Gross(P); const int R = P.Rounds(), K = P.AllKills();
				if (What <= 2) P.FinishRound(Round("Coast", Hards[Which], What != 2));
				else if (What == 3) P.Buy("Buggy", Parts[Which]);
				else P.FinishEndless("Coast", "Easy", 3 + Which);
				Out = { Gross(P) - Was, double(P.Rounds() - R), double(P.AllKills() - K) };
			});
			if (Got.size() == 3) { Earned += Got[0]; Rounds += int(Got[1]); Kills += Got[2]; }
		}
		std::vector<std::vector<double>> End(3);
		for (int Lap = 0; Lap < 2; ++Lap) for (int Pc = 0; Pc < 3; ++Pc)
			End[Pc] = Start(Name + "-" + std::to_string(Pc), { Name }, [](UProfile& P, std::vector<double>& Out) { Out = { double(P.Points()), double(P.Rounds()), double(P.AllKills()), double(P.Stars()), UProfile::CostOf(*P.Raw), double(P.BestExtra("Coast")), double(FTrophies::Get().HowMany()) }; });
		Expect(End[0] == End[1] && End[1] == End[2], Name + ": all three have the same");
		Expect(End[0][1] == Rounds && End[0][2] == Kills, Name + ": no round is lost or counted twice: " + std::to_string(Rounds) + " played, " + std::to_string(End[0][1]) + " there");
		Expect(End[0][0] >= Earned - End[0][4], Name + ": no point is lost: " + std::to_string(Earned - End[0][4]) + " due, " + std::to_string(End[0][0]) + " there");
	}

	void OldAndBroken()
	{
		const std::string Dir = Root + "/broken-cloud/";
		Start("x", { "broken-cloud" }, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		std::string Old;
		for (const auto& E : fs::directory_iterator(Dir)) Old = E.path().string();
		const std::string Early = Read(Old);
		Start("x", { "broken-cloud" }, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Hard", true)); });
		Write(Old, Early); // Steam has put back an older one
		Write(Dir + "half.json", Early.substr(0, Early.size() / 2));
		Write(Dir + "rubbish.json", "\xff\xfe nothing");
		Write(Dir + "list.json", "[1,2,3]");
		Write(Dir + "odd.json", R"({"version":1,"profile":{"points":-50,"garage":7,"records":{"Coast":[]},"unlocked":{"cars":[5,null,"NoSuchCar"]},"totals":{"rounds":1e300},"cloud":{"era":1,"me":4,"shares":{"z":{"points":"x"}}}},"times":{"SaltRush":-4},"trophies":{"earned":{"NoSuch":1}}})");
		Start("x", { "broken-cloud" }, [](UProfile& P, std::vector<double>&) { Expect(P.HasWon("Coast", "Hard") && P.Rounds() == 2, "an older letter of its own and broken ones change nothing, got " + std::to_string(P.Rounds()) + " rounds"); Expect(P.Points() > 0, "points stay, got " + std::to_string(P.Points())); Expect(P.Loadout().Car != "NoSuchCar", "nobody drives a car that isn't there"); });
		// A letter from a newer game waits.
		std::string New = Early; Swap(New, "\"version\":1", "\"version\":9"); Swap(New, "\"version\": 1", "\"version\": 9");
		Write(Dir + "newer.json", New);
		Start("x", { "broken-cloud" }, [](UProfile& P, std::vector<double>&) { Expect(P.Notice.Contains(TEXT("newer version")), "a newer letter is left alone and the title says so"); });
		Expect(Read(Dir + "newer.json") == New, "and stays as it is");
		// A disk that's full
		Start("x", { "broken-cloud" }, [](UProfile& P, std::vector<double>&)
		{
			FSafeFile::bPretendFull = true; P.FinishRound(Round("Coast", "Easy", false)); FSaveWriter::Get().Wait();
			FSafeFile::bPretendFull = false; P.FinishRound(Round("Coast", "Easy", false));
		});
		Start("y", { "broken-cloud" }, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 4, "after a full disk everything gets there, got " + std::to_string(P.Rounds())); });
	}

	void OldSaveMeetsCloud()
	{
		// A save from before any of this existed, on a computer that joins a cloud somebody has already played in.
		const FOn On{ "old-cloud" };
		Start("o1", {}, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Hard", true)); P.Buy("Buggy", "Engine"); });
		const std::string Before = Read(Root + "/o1/Profile.json");
		for (const char* New : { "\"cloud\"", "\"shares\"", "\"device\"" }) Expect(Before.find(New) == std::string::npos, std::string("the old save doesn't know ") + New);
		double Old = 0, Other = 0;
		Old = Start("o1", {}, [](UProfile& P, std::vector<double>& Out) { Out = { Gross(P) }; })[0];
		Other = Start("o2", On, [](UProfile& P, std::vector<double>& Out) { P.FinishRound(Round("Coast", "Easy", true)); P.FinishRace("SaltRush", true, 3, FRaceFeel::RecordOf("SaltRush"), 95.5f); Out = { Gross(P) }; })[0];
		const auto Both = [&](UProfile& P, std::vector<double>&)
		{
			Expect(!FCloudSaves::Get().Asks(), "there is nothing to ask: both are kept");
			Expect(P.HasWon("Coast", "Hard") && P.HasWonRace("SaltRush") && P.Level("Buggy", "Engine") == 1 && P.Rounds() == 2, "the old save and the cloud are both there, got " + std::to_string(P.Rounds()) + " rounds");
			Expect(Gross(P) == Old + Other, "with all points: " + std::to_string(Old + Other) + ", got " + std::to_string(Gross(P)));
		};
		Start("o1", On, Both); Start("o2", On, Both);
	}

	void NoNetwork()
	{
		// Days without a network: everything stays on this computer, nothing is asked, and it all goes up later.
		const FOn On{ "far-cloud" }, Off{ "far-cloud", TEXT("anna"), false };
		for (int i = 1; i <= 3; ++i) Start("n1", Off, [i](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); Expect(P.Rounds() == i && !FCloudSaves::Get().Asks(), "played without a network"); });
		Expect(!fs::exists(Root + "/far-cloud") || !Files(Root + "/far-cloud", "json"), "nothing has gone up yet");
		Start("n1", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 3, "it's all still there"); });
		Start("n2", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 3 && P.HasWon("Coast"), "and another computer gets it, got " + std::to_string(P.Rounds())); });
		// The network goes away in the middle.
		Start("n1", On, [](UProfile& P, std::vector<double>&) { FPretendStore::bPlugged = false; P.FinishRound(Round("Coast", "Hard", true)); });
		Start("n1", On, nullptr);
		Start("n2", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 4 && P.HasWon("Coast", "Hard"), "also what was done after it went away, got " + std::to_string(P.Rounds())); });
	}

	void AtTheSameTime()
	{
		// The same player has the game open on two devices at once: both start, both finish rounds, and only then is either closed.
		const FOn On{ "same-cloud" };
		const auto Flag = [](const char* Name) { return Root + "/" + Name + ".flag"; };
		const auto Wait = [Flag](const char* Name) { for (int i = 0; i < 2000 && !fs::exists(Flag(Name)); ++i) usleep(10000); Expect(fs::exists(Flag(Name)), std::string("waited for ") + Name); };
		Start("s1", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		std::fflush(stdout);
		const pid_t Other = fork();
		if (!Other)
		{
			Failures.clear();
			Start("s2", On, [&](UProfile& P, std::vector<double>&)
			{
				Expect(P.Rounds() == 1, "the second device starts with what the first had");
				Write(Flag("open"), "1"); Wait("played");
				const double Had = Gross(P);
				P.FinishRound(Round("Coast", "Hard", true)); P.Buy("Buggy", "Engine");
				Write(Root + "/gained", std::to_string(Gross(P) - Had));
				FSaveWriter::Get().Wait();
				Write(Flag("both"), "1"); Wait("closed");
			});
			for (const std::string& F : Failures) std::printf("        - %s\n", F.c_str());
			std::fflush(stdout);
			_exit(Failures.empty() ? 0 : 1);
		}
		const auto All = Start("s1", On, [&](UProfile& P, std::vector<double>& Out)
		{
			Wait("open");
			P.FinishRound(Round("Coast", "Medium", true));
			FSaveWriter::Get().Wait();
			Write(Flag("played"), "1"); Wait("both");
			P.FinishRound(Round("Coast", "Easy", false)); // it doesn't know yet what the other one did, and saves
			const double Mine = Gross(P);
			P.TakeInCloud();
			Expect(P.Rounds() == 4 && P.HasWon("Coast", "Hard") && P.HasWon("Coast", "Medium") && P.Level("Buggy", "Engine") == 1, "the first one has both while it's still open, got " + std::to_string(P.Rounds()));
			Expect(Gross(P) == Mine + std::atof(Read(Root + "/gained").c_str()), "and every point once");
			Out = { Gross(P) };
		});
		Write(Flag("closed"), "1");
		int Status = 0;
		waitpid(Other, &Status, 0);
		Expect(WIFEXITED(Status) && !WEXITSTATUS(Status), "the second device was fine");
		for (const char* Pc : { "s2", "s1", "s2" }) Start(Pc, On, [&](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 4 && P.HasWon("Coast", "Medium") && P.HasWon("Coast", "Hard") && All.size() == 1 && Gross(P) == All[0], "both end with the same, got " + std::to_string(P.Rounds()) + " rounds and " + std::to_string(Gross(P))); });
	}

	void ForgottenOnTwo()
	{
		const FOn On{ "forgotten-cloud" };
		Start("fv", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Hard", true)); Expect(FTrophies::Get().Has("WinCoast"), "earned"); });
		Start("fw", On, [](UProfile& P, std::vector<double>&) { Expect(FTrophies::Get().Has("WinCoast"), "on both"); });
		Start("fv", On, [](UProfile& P, std::vector<double>&) { FTrophies::Get().ForgetAll(); P.Keep(); FTrophies::Get().Keep(false); });
		for (const char* Pc : { "fw", "fv", "fw" }) Start(Pc, On, [](UProfile& P, std::vector<double>&) { FTrophies::Get().Look(); Expect(!FTrophies::Get().Has("WinCoast"), "forgotten on one is forgotten on the other, and the save doesn't bring it back"); P.Keep(); });
	}

	void StartingFresh()
	{
		const FOn On{ "fresh-cloud" };
		Start("f", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Hard", true)); });
		Start("g", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		Start("f", On, [](UProfile& P, std::vector<double>&) { P.StartFresh(); });
		Start("f", On, [](UProfile& P, std::vector<double>&) { Expect(!P.Rounds() && !P.HasWon("Coast"), "the cloud doesn't bring back what was started over"); P.FinishRound(Round("Coast", "Easy", false)); });
		Start("g", On, [](UProfile& P, std::vector<double>&) { Expect(FCloudSaves::Get().Asks() && P.Rounds() == 2, "the other computer asks, and keeps everything until then, got " + std::to_string(P.Rounds())); });
		Start("new", On, [](UProfile& P, std::vector<double>&) { Expect(!FCloudSaves::Get().Asks() && P.Rounds() == 1 && !P.HasWon("Coast"), "an empty one just follows"); });
		fs::copy(Root + "/g", Root + "/h", fs::copy_options::recursive);
		Start("g", On, [](UProfile& P, std::vector<double>&)
		{
			FCloudSaves::Get().Accept(true); P.StartFresh(); P.TakeInCloud();
			Expect(P.Rounds() == 1 && !P.HasWon("Coast"), "yes: it has the new save, got " + std::to_string(P.Rounds()));
			Expect(FTrophies::Get().Has("WinCoast"), "and the achievements stay");
		});
		Expect(Files(Root + "/g", "Profile.") >= 2, "the old save is still in the folder");
		Start("h", On, [](UProfile& P, std::vector<double>&) { Expect(FCloudSaves::Get().Asks(), "it asks"); FCloudSaves::Get().Accept(false); });
		Start("h", On, [](UProfile& P, std::vector<double>&) { Expect(!FCloudSaves::Get().Asks() && P.Rounds() == 2, "no: it isn't asked again and keeps its save"); });
		Start("f", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 1, "and the old save doesn't come back to the others, got " + std::to_string(P.Rounds())); });
	}

	void CopiedFolder()
	{
		const FOn On{ "copy-cloud" };
		Start("p", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		fs::copy(Root + "/p", Root + "/q", fs::copy_options::recursive);
		std::string Text = Read(Root + "/q/ThisDevice.json");
		const size_t At = Text.find("machine"); Text[Text.find(':', At) + 4] = 'z';
		Write(Root + "/q/ThisDevice.json", Text); // as if another computer had written it
		Start("q", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		Start("p", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		Start("q", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 3, "a save folder copied by hand counts once, got " + std::to_string(P.Rounds())); });
		Expect(Files(Root + "/copy-cloud", ".json") == 2, "and both have a letter of their own");
	}

	void SmallFilesToo()
	{
		const FOn On{ "small-cloud" };
		Start("m", On, [](UProfile& P, std::vector<double>&) { ARaceDirector::WriteBest("SaltRush", 91.5f); FTankHats::SetOwned(FTankHats::All()[0].Name, true); FNewcomers::Meet("SurferNoodles"); P.FinishRound(Round("Coast", "Easy", true)); });
		Start("n", On, [](UProfile& P, std::vector<double>&)
		{
			Expect(FMath::Abs(ARaceDirector::BestOn("SaltRush") - 91.5f) < .01f, "the race time is here too");
			Expect(FTankHats::Owns(FTankHats::All()[0].Name), "and the hat"); Expect(FNewcomers::Met("SurferNoodles"), "and who was met");
			ARaceDirector::WriteBest("SaltRush", 88.f); P.FinishRound(Round("Coast", "Easy", true));
		});
		Start("m", On, [](UProfile&, std::vector<double>&) { Expect(FMath::Abs(ARaceDirector::BestOn("SaltRush") - 88.f) < .01f, "the better time wins"); });
		// Everything there is, as large as a letter gets
		Start("m", On, [](UProfile& P, std::vector<double>&) { P.UnlockEverything(); for (const FTrophy& T : FTrophies::All()) FTrophies::Get().Give(T.Name); P.FinishRound(Round("Coast", "Easy", true)); });
		size_t Most = 0;
		for (const auto& E : fs::directory_iterator(Root + "/small-cloud")) Most = std::max(Most, size_t(fs::file_size(E.path())));
		std::printf("        the largest letter has %zu bytes\n", Most);
		Expect(Most > 1000 && Most < 60000, "a full save fits into iCloud many times over, got " + std::to_string(Most));
	}

	void AnotherMode()
	{
		// A mode with a file of its own: its best wave, and what both have found.
		const auto Play = [](const std::string& Pc, int32 Wave, int32 Found, int32 WantWave, int32 WantFound)
		{
			Start(Pc, { "mode-cloud" }, [=](UProfile& P, std::vector<double>&)
			{
				FSafeFile File(TEXT("Arcade"), false);
				FSafeFile::EFound How;
				static int32 Best, Has;
				const auto Num = [](const FJsonObject& O, const TCHAR* N) { double V = 0.; O.TryGetNumberField(N, V); return int32(V); };
				const TSharedRef<FJsonObject> Was = File.Load(How);
				Best = Num(*Was, TEXT("wave")); Has = Num(*Was, TEXT("found"));
				FCloudSaves::Provide("Arcade", [] { const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>(); O->SetNumberField(TEXT("wave"), Best); O->SetNumberField(TEXT("found"), Has); return TSharedPtr<FJsonObject>(O); },
					[Num](const FJsonObject& O) { Best = FMath::Max(Best, Num(O, TEXT("wave"))); Has |= Num(O, TEXT("found")); });
				P.TakeInCloud();
				Best = FMath::Max(Best, Wave); Has |= Found;
				Expect(Best == WantWave && Has == WantFound, "the other mode has wave " + std::to_string(WantWave) + " and " + std::to_string(WantFound) + ", got " + std::to_string(Best) + " and " + std::to_string(Has));
				const TSharedRef<FJsonObject> Now = MakeShared<FJsonObject>();
				Now->SetNumberField(TEXT("wave"), Best); Now->SetNumberField(TEXT("found"), Has);
				File.Save(Now);
			});
		};
		Play("m1", 9, 1, 9, 1); Play("m2", 4, 2, 9, 3); Play("m1", 0, 0, 9, 3); Play("m2", 12, 4, 12, 7); Play("m1", 0, 0, 12, 7);
	}

	TSharedRef<FJsonObject> Json(const char* Text)
	{
		TSharedPtr<FJsonObject> O;
		const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(FString(UTF8_TO_TCHAR(Text)));
		const bool bGood = FJsonSerializer::Deserialize(R, O) && O;
		Expect(bGood, std::string("reads ") + Text);
		return bGood ? O.ToSharedRef() : MakeShared<FJsonObject>();
	}
	double N(const FJsonObject& O, const char* Path)
	{
		FString P(UTF8_TO_TCHAR(Path)), First;
		const FJsonObject* At = &O;
		const TSharedPtr<FJsonObject>* In = nullptr;
		while (P.Split(TEXT("/"), &First, &P)) { if (!At->TryGetObjectField(First, In)) return -1.; At = In->Get(); }
		double V = -1.; bool b = false;
		if (At->TryGetNumberField(P, V)) return V;
		return At->TryGetBoolField(P, b) ? double(b) : -1.;
	}
	void Same(const FJsonObject& O, const char* Path, double Want, const char* Of) { Expect(N(O, Path) == Want, std::string(Of) + ": " + Path + " is " + std::to_string(Want) + ", got " + std::to_string(N(O, Path))); }

	void TideOfTwo()
	{
		// 3 bought steps on the first bench cost 14 shells, and 3 on the second 14 more. Each computer has earned them once.
		const char* A = R"({"Met":5,"Crew":4,"Learned":1,"Glued":3,"Shop":3,"Beaten":"5,0,7","DayLast":100,"DayRow":4,"DayLongest":4,"DayWins":4,"Driver":2,"SunscreenBay_0_stars":3,"SunscreenBay_0_jobs":3})";
		const char* B = R"({"Met":10,"Crew":9,"Learned":6,"Glued":4,"Shop":12,"Beaten":"1,2,3,4","DayLast":101,"DayRow":1,"DayLongest":2,"DayWins":2,"Driver":7,"Gnorman":true,"Crowned":1})";
		for (int i = 0; i < 2; ++i)
		{
			const TSharedRef<FJsonObject> Mine = Json(i ? B : A), Theirs = Json(i ? A : B);
			Expect(FModeTrophies::MergeTide(*Mine, *Theirs), "something is new");
			for (const auto& [Name, Want] : std::initializer_list<std::pair<const char*, double>>{ { "Met", 15 }, { "Crew", 9 }, { "Learned", 7 }, { "Glued", 7 }, { "Shop", 15 }, { "DayLast", 101 }, { "DayRow", 1 }, { "DayLongest", 4 }, { "DayWins", 4 }, { "Gnorman", 1 }, { "Crowned", 1 }, { "Driver", i ? 7. : 2. } })
				Same(*Mine, Name, Want, "Tower Defense");
			FString Beaten; Mine->TryGetStringField(TEXT("Beaten"), Beaten);
			Expect(Beaten == TEXT("5,2,7,4"), "every rider's best count, got " + S(Beaten));
			Expect(N(*Mine, "Gifted") + 4 >= 28 - 9, "nobody owes shells, given " + std::to_string(N(*Mine, "Gifted")));
			Expect(!FModeTrophies::MergeTide(*Mine, *Theirs), "the same letter twice changes nothing");
		}
		// The workshop can be taken back too. The newer round of buying counts, and the older one doesn't bring its steps along.
		const auto Old = Json(R"({"Shop":15,"ShopRound":0})"), New = Json(R"({"Shop":1,"ShopRound":1})");
		FModeTrophies::MergeTide(*New, *Old); Same(*New, "Shop", 1, "taken back");
		FModeTrophies::MergeTide(*Old, *New); Same(*Old, "Shop", 1, "the other one"); Same(*Old, "ShopRound", 1, "the other one");
	}

	/** Whose rounds are whose: in the file, and for telling a paid round from a waiting one. */
	void WhoseRounds()
	{
		const FOn On{ "whose-cloud" };
		Start("w1", On, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Medium", true)); P.FinishRound(Round("Coast", "Medium", true)); });
		Start("w2", On, [](UProfile& P, std::vector<double>&)
		{
			Expect(P.Rounds() == 2 && P.Payouts() == 0, "rounds of the other computer aren't payouts of this one");
			P.FinishRound(Round("Coast", "Easy", true));
			Expect(P.Payouts() == 1, "and its own round is one");
		});
		Start("w2", On, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 3 && P.Payouts() == 1, "also after the next start, got " + std::to_string(P.Payouts())); });
	}

	/** What the modes write down the moment it happens, because the trip or the island may end without a better result. */
	void ModesKeep()
	{
		Start("keep", {}, [](UProfile&, std::vector<double>&) { FTripBook::Get().LearnedTrick("Bubbles"); });
		Expect(Read(Root + "/keep/RoadTripBook.json").find("Bubbles") != std::string::npos, "a weapon's trick is written down when it is learned");

		Write(Root + "/keep/RoadTripVacation.json", R"({"version":1,"name":"LongWeekend","seed":1,"row":-1,"phase":2})");
		Start("keep", {}, [](UProfile&, std::vector<double>&) { Expect(TripVacation::IsOn() && TripVacation::Phase() == TripVacation::EPhase::Way && TripVacation::Choices() > 0, "a vacation with nothing left to pick goes on"); });

		Tide::Effect Pop; Pop.What = Tide::Cue::Pop; Pop.Type = Tide::Kid;
		Start("keep", {}, [&](UProfile&, std::vector<double>&)
		{
			FTideBoard B; B.Begin(0, 0); B.Game.Wave = 1;
			B.Discover(B.Glued, 3); B.Note(Pop); B.Keep();
			B.bPretend = true; B.Discover(B.Glued, 4); B.Note(Pop); B.Keep();
		});
		Start("keep", {}, [](UProfile&, std::vector<double>&)
		{
			FTideBoard B;
			Expect(B.Glued == 1u << 3, "a merge is in the book without a better game, and one from free play isn't");
			Expect(B.Toll[Tide::Kid] == 1, "the same for surfers that were beaten, got " + std::to_string(B.Toll[Tide::Kid]));
		});
	}

	void BookOfTwo()
	{
		const auto A = Json(R"({"Money":100,"Totals":{"Wins":3,"Kills":1000},"Bests":{"Minutes":12},"Done":{"First":1,"Mine":1},"Paid":{"Skill.X":50},"Home":{"Coast":2},"Notes":{"Ladder.Buggy":3,"Packed":1},"CarWins":{"Buggy":3},"Hand":2})");
		const auto B = Json(R"({"Money":30,"Totals":{"Wins":2,"Kills":500,"Trips":4},"Bests":{"Minutes":20},"Done":{"First":1,"Theirs":1},"Tricks":{"Cannon":1},"Paid":{"Skill.X":80},"Notes":{"Ladder.Buggy":2,"Ladder.Van":1,"Packed":0,"Recipe.X":1,"Day@20000":2,"Plate.Wear.Buggy":2},"Hand":1})");
		FModeTrophies::StampBook(*B, TEXT("b"));
		const auto Check = [](const FJsonObject& O, const char* Of)
		{
			for (const auto& [Name, Want] : std::initializer_list<std::pair<const char*, double>>{ { "Totals/Wins", 5 }, { "Totals/Kills", 1500 }, { "Totals/Trips", 4 }, { "Bests/Minutes", 20 }, { "Notes/Ladder.Buggy", 3 }, { "Notes/Ladder.Van", 1 }, { "CarWins/Buggy", 3 }, { "Paid/Skill.X", 80 }, { "Hand", 1 } }) Same(O, Name, Want, Of);
			// 150 and 110 were earned, and 80 of it is spent.
			Same(O, "Money", 180, Of);
			const TSharedPtr<FJsonObject>* Done = nullptr;
			Expect(O.TryGetObjectField(TEXT("Done"), Done) && (*Done)->Values.Num() == 3, std::string(Of) + ": three goals are done");
			Same(O, "Tricks/Cannon", 1, Of); Same(O, "Notes/Recipe.X", 1, Of); Same(O, "Notes/Day@20000", 2, Of);
		};
		Expect(FModeTrophies::MergeBook(*A, *B, TEXT("a")), "something is new");
		Check(*A, "first"); Same(*A, "Notes/Packed", 1, "first"); Same(*A, "Home/Coast", 2, "first");
		Expect(!FModeTrophies::MergeBook(*A, *B, TEXT("a")), "the same letter twice adds nothing");
		Check(*A, "again");
		FModeTrophies::MergeBook(*B, *A, TEXT("b"));
		Check(*B, "back at the other one"); Same(*B, "Notes/Packed", 0, "back");
		// One more trip there, and then on a third computer that has never played.
		for (const TSharedPtr<FJsonObject>* T = nullptr; B->TryGetObjectField(TEXT("Totals"), T);) { (*T)->SetNumberField(TEXT("Wins"), 6); break; }
		B->SetNumberField(TEXT("Money"), 200);
		FModeTrophies::StampBook(*B, TEXT("b"));
		const auto C = MakeShared<FJsonObject>();
		FModeTrophies::MergeBook(*C, *B, TEXT("c")); FModeTrophies::MergeBook(*C, *A, TEXT("c"));
		Same(*C, "Totals/Wins", 6, "a new computer"); Same(*C, "Money", 200, "a new computer");
		// Everything taken back in the shop stays taken back, although the other computer still has it, and it follows. A present stays.
		const auto D = Json(R"({"Money":20,"Totals":{"Wins":1},"Paid":{"Skill.X":80},"Bought":{"Skill.X":2,"Gift.Y":1}})"), E = MakeShared<FJsonObject>();
		FModeTrophies::StampBook(*D, TEXT("d"));
		FModeTrophies::MergeBook(*E, *D, TEXT("e"));
		Same(*E, "Bought/Skill.X", 2, "bought"); Same(*E, "Money", 20, "bought");
		D->SetObjectField(TEXT("Paid"), MakeShared<FJsonObject>()); D->SetObjectField(TEXT("Bought"), Json(R"({"Gift.Y":1})")); D->SetNumberField(TEXT("Money"), 100);
		FModeTrophies::MergeBook(*D, *E, TEXT("d"));
		Same(*D, "Money", 100, "taken back"); Same(*D, "Bought/Skill.X", -1, "taken back"); Same(*D, "Bought/Gift.Y", 1, "taken back");
		Expect(FModeTrophies::MergeBook(*E, *D, TEXT("e")), "the other one hears of it");
		Same(*E, "Money", 100, "the other one"); Same(*E, "Bought/Skill.X", -1, "the other one"); Same(*E, "Bought/Gift.Y", 1, "the other one");
	}

	/** A car from Survival costs nothing in the garage. It must not come out as points when two computers meet. */
	void CrossedOfTwo()
	{
		const char* Free = R"({"version":1,"points":100,"unlocked":{"cars":["MonsterTruck"]},"crossed":["MonsterTruck"]})";
		const char* Bought = R"({"version":1,"points":100,"unlocked":{"cars":["MonsterTruck"]}})";
		const char* None = R"({"version":1,"points":100})";
		const double Price = UProfile::CostOf(*Json(Bought));
		Expect(Price > 0. && UProfile::CostOf(*Json(Free)) == 0., "a car from Survival costs nothing, a bought one " + std::to_string(Price));
		const auto Meet = [&](const char* One, const char* Two, const char* What)
		{
			const auto A = Json(One), B = Json(Two);
			FCloudSaves::Stamp(*A, TEXT("a")); FCloudSaves::Stamp(*B, TEXT("b"));
			FCloudSaves::Merge(*A, *B, TEXT("a")); FCloudSaves::Merge(*B, *A, TEXT("b"));
			Same(*A, "points", 200, What); Same(*B, "points", 200, What);
			FCloudSaves::Stamp(*A, TEXT("a")); FCloudSaves::Stamp(*B, TEXT("b"));
			Expect(!FCloudSaves::Merge(*A, *B, TEXT("a")) && !FCloudSaves::Merge(*B, *A, TEXT("b")), std::string(What) + ": nothing more the second time");
			Same(*A, "points", 200, What); Same(*B, "points", 200, What);
		};
		Meet(Free, Free, "both have it from Survival"); Meet(Free, None, "one has it from Survival"); Meet(None, Free, "the other has it from Survival");
		Meet(Free, Bought, "one has bought it"); Meet(Bought, Free, "the other has bought it");
	}

	void RaceClubOfTwo()
	{
		const char* A = R"({"version":1,"points":10,"raceClub":{"marks":{"count.races":5,"count.wins":2,"count.trophies":1,"cup.Sun.Easy":1,"rank":2,"daily.day":100,"daily.place":1,"daily.time":80,"daily.won":100,"shoes":1},"trials":{"SaltRush":93.5,"Sluice":70},"cup":{"name":"Mine"}}})";
		const char* B = R"({"version":1,"points":20,"raceClub":{"marks":{"count.races":3,"count.trophies":2,"cup.Sun.Easy":3,"cup.Rain.Hard":1,"duel.Norbert":1,"rank":1,"daily.day":101,"daily.place":4,"daily.time":99},"trials":{"SaltRush":91.25,"Dunes":0}}})";
		for (int i = 0; i < 2; ++i)
		{
			const auto Mine = Json(i ? B : A), Theirs = Json(i ? A : B);
			FCloudSaves::Stamp(*Theirs, i ? TEXT("a") : TEXT("b"));
			for (int Twice = 0; Twice < 2; ++Twice)
			{
				Expect(FCloudSaves::Merge(*Mine, *Theirs, i ? TEXT("b") : TEXT("a")) == !Twice, "something new the first time only");
				for (const auto& [Name, Want] : std::initializer_list<std::pair<const char*, double>>{ { "count.races", 8 }, { "count.wins", 2 }, { "count.trophies", 2 }, { "cup.Sun.Easy", 3 }, { "cup.Rain.Hard", 1 }, { "duel.Norbert", 1 }, { "rank", 2 }, { "daily.day", 101 }, { "daily.place", 4 }, { "daily.time", 99 }, { "daily.won", 100 } })
					Same(*Mine, (std::string("raceClub/marks/") + Name).c_str(), Want, "Race club");
				Same(*Mine, "raceClub/trials/SaltRush", 91.25, "Race club"); Same(*Mine, "raceClub/trials/Sluice", 70, "Race club"); Same(*Mine, "points", 30, "Race club");
				Expect(Mine->GetObjectField(TEXT("raceClub"))->HasField(TEXT("cup")) == !i, "a running cup stays where it is");
				Expect(Mine->GetObjectField(TEXT("raceClub"))->GetObjectField(TEXT("marks"))->HasField(TEXT("shoes")) == !i, "and so does whether it was driven with upgrades");
			}
		}
	}

	void ModesCount()
	{
		Start("modes", {}, [](UProfile&, std::vector<double>&)
		{
			FSafeFile Tide(TEXT("Tide"), false);
			FSafeFile::EFound How;
			Tide.Load(How);
			Tide.SaveText(TEXT(R"({"version":1,"Crew":2,"Gnorman":true,"DayWins":1,"Glued":5})"));
			Expect(FTripBook::Get().Read(TEXT(R"({"Totals":{"Trips":2,"Wins":1,"Bosses":1}})")), "the book reads");
			FModeTrophies::Saved();
			for (const char* Id : { "GnormanMet", "DayOne", "MergeOne", "TripFirst", "TripWin", "TripBossOne" }) Expect(FTrophies::Get().Has(FName(Id)), std::string(Id) + " is there");
			for (const char* Id : { "MergeAll", "TideFirst", "StarsAll", "JobsAll", "TripWins10", "RoutesAll", "DaresAll", "ChallengesAll", "AlbumAll", "HardestAll" }) Expect(!FTrophies::Get().Has(FName(Id)), std::string(Id) + " is not");
		});
	}

	void ModesCloud()
	{
		// Both modes have been played on two computers, and each gets what the other one has when it starts.
		const FOn Cloud_{ "modes-cloud" };
		const auto Put = [](const std::string& Pc, const char* Tide, const char* Trip) { Write(Root + "/" + Pc + "/Tide.json", Tide); Write(Root + "/" + Pc + "/RoadTripBook.json", Trip); };
		const auto Look = [](const std::string& Pc, double Stars, double Wins, double Money)
		{
			const auto Tide = Json(Read(Root + "/" + Pc + "/Tide.json").c_str()), Trip = Json(Read(Root + "/" + Pc + "/RoadTripBook.json").c_str());
			Same(*Tide, "SunscreenBay_0_stars", Stars, Pc.c_str()); Same(*Trip, "Totals/Wins", Wins, Pc.c_str()); Same(*Trip, "Money", Money, Pc.c_str());
		};
		Put("t1", R"({"version":1,"Crew":3,"SunscreenBay_0_stars":1})", R"({"version":1,"Money":100,"Totals":{"Wins":1}})");
		Put("t2", R"({"version":1,"Crew":2,"SunscreenBay_0_stars":3})", R"({"version":1,"Money":40,"Totals":{"Wins":2}})");
		Start("t1", Cloud_, {}); Look("t1", 1, 1, 100);
		Start("t2", Cloud_, {}); Look("t2", 3, 3, 140);
		Start("t1", Cloud_, [](UProfile&, std::vector<double>&) { Expect(FTripBook::Get().Total("Wins") == 3.f, "the open book has the other's wins too"); FTripBook::Get().Save(); });
		Look("t1", 3, 3, 140);
		// The same letters over and over add nothing, and a computer that is new gets it all.
		for (int i = 0; i < 2; ++i) { Start("t2", Cloud_, {}); Start("t1", Cloud_, {}); }
		Look("t1", 3, 3, 140); Look("t2", 3, 3, 140);
		Start("t3", Cloud_, {}); Look("t3", 3, 3, 140);
	}

	void SaveVersions()
	{
		Start("v", {}, [](UProfile& P, std::vector<double>&) { P.FinishRound(Round("Coast", "Easy", true)); });
		const std::string One = Read(Root + "/v/Profile.json");
		FSaveSteps::List().Add({ TEXT("Profile"), 2, [](FJsonObject& O) { O.SetStringField(TEXT("lifted"), TEXT("yes")); } });
		Start("v", {}, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 1 && P.Raw->HasField(TEXT("lifted")), "an old save goes through the step"); P.Save(); });
		FSaveSteps::List().Pop();
		Expect(Files(Root + "/v", "before-v2") == 1, "a copy of the old file stays");
		Expect(Read(Root + "/v/Profile.json").find("lifted") != std::string::npos, "the new one is written");
		// And now the older game again
		Start("v", {}, [](UProfile& P, std::vector<double>&) { Expect(P.Rounds() == 1 && P.Notice.Contains(TEXT("newer version")), "an older game reads what it can and says so"); P.FinishRound(Round("Coast", "Easy", true)); });
		Expect(Files(Root + "/v", "from-newer") == 1, "and keeps a copy of the newer file");
	}

	// ---------------------------------------------------------------- Steam, on a stand-in for it

	void OnSteam()
	{
		Start("steam", {}, [](UProfile& P, std::vector<double>&)
		{
			P.FinishRound(Round("Coast", "Easy", true));
			FTrophies::Get().Add("Kills", 170000);
			FFakeSteam& Valve = FFakeSteam::Get();
			Valve.bRuns = false;
			Expect(!MakeSteamStoreForTest(), "without Steam there is no store, and the game goes on");
			Valve.bRuns = true;
			TUniquePtr<IGameStore> Store = MakeSteamStoreForTest();
			Expect(Store.IsValid() && !Store->IsReady(), "a number without achievements isn't ready");
			if (!Store) return;
			for (const FTrophy& T : FTrophies::All()) if (T.Name != "WinMoon") Valve.Listed.insert(S(T.Name.ToString()));
			Valve.Stats["n_Kills1M"] = 0;
			Expect(Store->IsReady() && S(Store->Player()) == "76561190000000001", "now it is, and knows who plays");
			UTrophyDesk::HandOver(*Store);
			Expect(Valve.Earned.count("WinCoast") && !Valve.Stores, "handed over, and nothing is sent yet");
			Store->Tick(.016f);
			Expect(Valve.Stores == 1 && Valve.Stored.count("WinCoast"), "sent with the next picture");
			Expect(Valve.Stats["n_Kills1M"] == 170000, "Steam draws its own bar, got " + std::to_string(Valve.Stats["n_Kills1M"]));
			for (int i = 0; i < 600; ++i) { UTrophyDesk::HandOver(*Store); Store->Tick(.016f); }
			Expect(Valve.Stores == 1, "ten seconds without news send nothing");
			FTrophies::Get().Give("WinMoon");
			for (int i = 0; i < 60; ++i) { UTrophyDesk::HandOver(*Store); Store->Tick(.016f); }
			Expect(Valve.Stores == 1, "one that isn't set up in Steamworks yet isn't sent over and over");
			P.FinishRound(Round("Coast", "Easy", true)); FTrophies::Get().Add("Kills", 60000); UTrophyDesk::HandOver(*Store);
			for (int i = 0; i < 60; ++i) Store->Tick(1.f);
			Expect(Valve.Stores == 1, "how far it is waits two minutes");
			for (int i = 0; i < 70; ++i) Store->Tick(1.f);
			Expect(Valve.Stores == 2, "and goes then, got " + std::to_string(Valve.Stores));

			FTrophies::Get().Score("Race_SaltRush", 91500); FTrophies::Get().Score("Endless_Coast", 6);
			for (int i = 0; i < 8; ++i) { UTrophyDesk::SendScore(*Store); Store->Tick(.016f); }
			Expect(Valve.Uploads == 2 && Valve.Tables.size() == 2, "both scores went up, one after the other, got " + std::to_string(Valve.Uploads));
			Expect(Valve.Tables.size() == 2 && Valve.Tables[0].bLowIsBest && !Valve.Tables[1].bLowIsBest, "less is better in a race, and more in Endless");
			Valve.Tables[0].Best[5] = 90000; Valve.Tables[0].Best[6] = 99000;
			TArray<FStoreRow> Rows; bool bCame = false;
			Expect(Store->Ask("Race_SaltRush", true, false, [&](bool b, const TArray<FStoreRow>& R) { bCame = b; Rows = R; }), "it can be asked");
			Expect(!Store->Ask("Race_SaltRush", true, false, nullptr), "one question at a time");
			for (int i = 0; i < 3; ++i) Store->Tick(.016f);
			Expect(bCame && Rows.Num() == 3 && Rows[1].bMe && Rows[1].Rank == 2 && Rows[1].Score == 91500, "the list is right, got " + std::to_string(Rows.Num()));
			Valve.bFails = true;
			FTrophies::Get().Score("Race_SaltRush", 80000);
			for (int i = 0; i < 4; ++i) { UTrophyDesk::SendScore(*Store); Store->Tick(.016f); }
			Expect(FTrophies::Get().ToSend() != nullptr, "a score that didn't arrive waits");
			Valve.bFails = false;
			for (int i = 0; i < 4; ++i) { UTrophyDesk::SendScore(*Store); Store->Tick(.016f); }
			Expect(Valve.Tables[0].Best[Valve.Me] == 80000 && !FTrophies::Get().ToSend(), "and goes up later");

			Expect(Store->HasCloud() && Store->PutLetter(TEXT("pc"), TEXT("{}")) && Store->Letters().Num() == 1, "its cloud folder works");
			Expect(fs::exists(Root + "/steam/Cloud/76561190000000001/pc.json"), "and lies where stores/steam/cloud.md says");
			Valve.bCloud = false;
			Expect(!Store->HasCloud() && !Store->PutLetter(TEXT("pc"), TEXT("{}")), "switched off in Steam, it's off");
			Store->Forget(); Expect(Valve.Earned.empty(), "F1 can take everything back");
		});
	}
}

int TestTrophies(const std::string& InRepo, const std::string& Only)
{
	GLogLevel = ELogVerbosity::Error;
	Repo = InRepo;
	Root = "/tmp/wb-trophies-" + std::to_string(getpid());
	std::error_code Ec;
	fs::create_directories(Root, Ec);
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = {
		{ "the_list", TheList }, { "counts_from_before", CountsFromBefore }, { "short_track_stays_off", ShortTrackStaysOff }, { "the_passport", ThePassport }, { "the_gifts", TheGifts }, { "the_week", TheWeek }, { "nobody_pays_twice", NobodyPaysTwice }, { "handed_over_later", HandedOverLater }, { "f1_doesnt_count", F1DoesntCount }, { "forgotten_on_two", ForgottenOnTwo }, { "no_cloud_no_trace", NoCloudNoTrace },
		{ "two_computers", TwoComputers }, { "any_order", [] { for (int i = 1; i <= 6; ++i) AnyOrder(i); } }, { "old_and_broken", OldAndBroken }, { "old_save_meets_cloud", OldSaveMeetsCloud }, { "no_network", NoNetwork }, { "at_the_same_time", AtTheSameTime }, { "starting_fresh", StartingFresh }, { "copied_folder", CopiedFolder },
		{ "small_files_too", SmallFilesToo }, { "another_mode", AnotherMode }, { "tide_of_two", TideOfTwo }, { "whose_rounds", WhoseRounds }, { "modes_keep", ModesKeep }, { "book_of_two", BookOfTwo }, { "race_club_of_two", RaceClubOfTwo }, { "crossed_of_two", CrossedOfTwo }, { "modes_count", ModesCount }, { "modes_cloud", ModesCloud }, { "save_versions", SaveVersions }, { "on_steam", OnSteam } };
	int Failed = 0, Ran = 0;
	for (const FCase& C : Cases)
	{
		if (!Only.empty() && Only != C.Name) continue;
		Failures.clear();
		C.Run();
		++Ran;
		std::printf("  %s  %s\n", Failures.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failures) std::printf("        - %s\n", F.c_str());
		Failed += !Failures.empty();
	}
	fs::remove_all(Root, Ec);
	std::printf("\nAchievement and cloud tests: %d passed, %d failed\n", Ran - Failed, Failed);
	return Failed || !Ran ? 1 : 0;
}
