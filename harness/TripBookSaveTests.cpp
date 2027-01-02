// Nothing that was earned is ever lost: FTripBook persistence across 200 random careers of 10 trips,
// mid-file truncation, table row add/remove/reorder, full disk, unwritable files, and same-second saves.
// Run with: play tripmore <repo> booksave
#include "TripMore.h"
#include "GameData.h"
#include "SafeFile.h"
#include "TripDares.h"
#include "TripRoute.h"
#include "TripSave.h"
#include "TripSets.h"
#include "TripShop.h"
#include "TripTables.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <map>
#include <random>
#include <set>
#include <string>
#include <sys/stat.h>
#include <unistd.h>
#include <vector>

namespace
{
	namespace fs = std::filesystem;

	std::string Str(const FString& S) { return ToUtf8(*S); }
	std::string Str(FName N) { return Str(N.ToString()); }

	std::string ReadBytes(const std::string& Path)
	{
		std::ifstream In(Path, std::ios::binary);
		if (!In) return {};
		return std::string((std::istreambuf_iterator<char>(In)), std::istreambuf_iterator<char>());
	}

	void WriteBytes(const std::string& Path, const std::string& Bytes)
	{
		std::ofstream Out(Path, std::ios::binary | std::ios::trunc);
		Out.write(Bytes.data(), std::streamsize(Bytes.size()));
	}

	std::vector<std::string> ReadLines(const std::string& Path)
	{
		std::vector<std::string> Out;
		std::ifstream In(Path);
		std::string Line;
		while (std::getline(In, Line))
		{
			if (!Line.empty() && Line.back() == '\r') Line.pop_back();
			if (!Line.empty()) Out.push_back(Line);
		}
		return Out;
	}

	void WriteLines(const std::string& Path, const std::vector<std::string>& Lines)
	{
		std::ofstream Out(Path, std::ios::binary | std::ios::trunc);
		for (const std::string& L : Lines) Out << L << "\n";
	}

	int CountBroken(const std::string& Dir)
	{
		int N = 0;
		std::error_code Ec;
		for (const auto& E : fs::directory_iterator(Dir, Ec))
			if (E.path().filename().string().find(".broken-") != std::string::npos) ++N;
		return N;
	}

	void SetDirs(const std::string& DataDir, const std::string& ProfileDir)
	{
		const std::string Cmd = "-DataDir=\"" + DataDir + "\" -ProfileDir=\"" + ProfileDir + "\"";
		FCommandLine::Set(FString(Cmd.c_str()));
	}

	void ReloadTables()
	{
		TripTables::Forget();
		FTripSets::Reload();
		FTripBook::Reload();
	}

	/** Closes and reopens RoadTripBook from disk through FSafeFile, matching startup. */
	FSafeFile::EFound ReopenFromDisk(FTripBook& Book)
	{
		FSafeFile File(TEXT("RoadTripBook"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Root = File.Load(Found);
		const FString Json = FSafeFile::MakeText(Root);
		// Wipe memory without calling Save() on disk, then read back what FSafeFile gave us.
		Book.Read(TEXT("{}"));
		Book.Read(Json);
		return Found;
	}

	struct FGoalMeta
	{
		std::string Name, Kind, Opens;
		int Pay = 0;
	};

	std::map<std::string, FGoalMeta> LoadGoalMeta(const std::string& DataDir)
	{
		std::map<std::string, FGoalMeta> Out;
		const auto Scan = [&](const std::string& File)
		{
			TripTables::Read(FString(File.c_str()).GetCharArray().GetData(), [&](const FDataRow& R)
			{
				FGoalMeta M;
				M.Name = Str(R.Cells[0]);
				M.Kind = Str(R.Name("OpensKind"));
				M.Opens = Str(R.Name("Opens"));
				M.Pay = M.Kind == "Money" ? std::atoi(M.Opens.c_str()) : 0;
				Out[M.Name] = M;
			});
		};
		(void)DataDir;
		Scan("trip_challenges.csv");
		Scan("trip_goals.csv");
		return Out;
	}
}

static FTripMore BookSave("booksave", [](FTripCheck& Say)
{
	const FString OrigCmd = FCommandLine::Get();
	const std::string OrigData = Str(FGameData::Folder());
	const std::string BaseRoot = "/tmp/wb-tripbook-" + std::to_string(getpid());
	std::error_code Ec;
	fs::remove_all(BaseRoot, Ec);
	fs::create_directories(BaseRoot, Ec);

	struct FRestore
	{
		FString Cmd;
		std::string Root;
		~FRestore()
		{
			FSafeFile::bPretendFull = false;
			std::error_code E;
			for (const auto& Entry : fs::recursive_directory_iterator(Root, E))
				chmod(Entry.path().c_str(), Entry.is_directory() ? 0755 : 0644);
			chmod(Root.c_str(), 0755);
			FCommandLine::Set(*Cmd);
			ReloadTables();
			FTripBook::Get().Read(TEXT("{}"));
			fs::remove_all(Root, E);
		}
	} Guard{ OrigCmd, BaseRoot };

	FTripBook& Book = FTripBook::Get();

	// ---------------------------------------------------------------- 1. Disk round-trip smoke check
	{
		const std::string Dir = BaseRoot + "/smoke";
		fs::create_directories(Dir, Ec);
		SetDirs(OrigData, Dir);
		Book.Forget();
		Book.Pay(500);
		Book.Begin();
		TMap<FName, float> Did;
		Did.Add("Trips", 1.f);
		Did.Add("Kills", 1200.f);
		Did.Add("Sights", 1000.f);
		Did.Add("Money", 320.f);
		Did.Add("Land@Redwater", 1.f);
		Did.Add("Dare@BumperCars", 1.f);
		FTripGoal Goal;
		while (Book.Look(Did, Goal)) {}
		Book.LearnedTrick("SquirtGun");
		Book.Finish(Did, "Buggy", "NanaNitro", true);
		const bool bBought = Book.Buy("Bumper");
		Book.SetNote("Ladder.Buggy", 4.f);
		Book.Pick("Route", "RedDust");
		const int32 MoneyBefore = Book.Money();
		const float KillsBefore = Book.Total("Kills");
		const bool bSnowOpen = Book.IsOpen("Card", "SnowGlobe");
		const bool bTrophyOpen = Book.IsOpen("Trophy", "BumperCars");

		const FSafeFile::EFound Found = ReopenFromDisk(Book);
		const bool bKept = Found == FSafeFile::EFound::Good
			&& Book.Money() == MoneyBefore
			&& FMath::IsNearlyEqual(Book.Total("Kills"), KillsBefore, .01f)
			&& bBought && Book.Level("Bumper") == 1
			&& bSnowOpen && Book.IsOpen("Card", "SnowGlobe")
			&& bTrophyOpen && Book.IsOpen("Trophy", "BumperCars")
			&& Book.Route() == "RedDust"
			&& FMath::IsNearlyEqual(Book.Note("Ladder.Buggy"), 4.f, .01f);
		Say(bKept, "FTripBook saves to disk with a valid version and reopens intact (found=" + std::to_string(int(Found)) + ", money=" + std::to_string(Book.Money()) + "/" + std::to_string(MoneyBefore) + ")");
	}

	// ---------------------------------------------------------------- 2. 200 random careers of 10 quick trips
	{
		// Gather valid tables once so random careers exercise real cars, drivers, routes, dares, goals, weapons.
		std::vector<std::string> Cars, Drivers, Routes, Dares, Weapons, Lands = { "Coast", "Redwater", "Dam", "Corn", "Ship", "Airport", "Ski", "Moon" };
		TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R) { Cars.push_back(Str(R.Cells[0])); });
		TripTables::Read(TEXT("trip_drivers.csv"), [&](const FDataRow& R) { Drivers.push_back(Str(R.Cells[0])); });
		TripTables::Read(TEXT("trip_routes.csv"), [&](const FDataRow& R) { Routes.push_back(Str(R.Cells[0])); });
		TripTables::Read(TEXT("trip_dares.csv"), [&](const FDataRow& R) { Dares.push_back(Str(R.Cells[0])); });
		for (const FDataRow& R : FGameData::Get().Table(TEXT("weapons")).Rows)
			if (R.Text("Kind") != TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(FName(*R.Cells[0])))
				Weapons.push_back(Str(R.Cells[0]));
		std::vector<std::string> MoneyGoals;
		std::map<std::string, int> MoneyGoalPay;
		const auto ScanGoals = [&](const TCHAR* File)
		{
			TripTables::Read(File, [&](const FDataRow& R)
			{
				if (R.Name("OpensKind") == "Money")
				{
					const std::string N = Str(R.Cells[0]);
					MoneyGoals.push_back(N);
					MoneyGoalPay[N] = std::atoi(Str(R.Name("Opens")).c_str());
				}
			});
		};
		ScanGoals(TEXT("trip_challenges.csv"));
		ScanGoals(TEXT("trip_goals.csv"));

		int CareersOk = 0, CutsRecovered = 0, DoubleFinishOk = 0;
		std::string FirstErr;
		constexpr int TotalCareers = 200, TripsPerCareer = 10;

		for (int Career = 1; Career <= TotalCareers; ++Career)
		{
			const std::string Dir = BaseRoot + "/c_" + std::to_string(Career);
			fs::create_directories(Dir, Ec);
			SetDirs(OrigData, Dir);
			Book.Forget();

			std::mt19937 Rng(uint32(Career * 2654435761u + 17u));
			const auto PickInt = [&](int Lo, int Hi) { return Lo + int(Rng() % uint32(Hi - Lo + 1)); };

			std::map<std::string, double> MinTotals, MinBests;
			std::set<std::pair<std::string, std::string>> Opened;
			std::map<std::string, int32> BoughtLv;
			std::set<std::string> BoughtCars, Tricks, PaidGoals;
			std::map<std::string, float> Notes;
			double ExpectedPurse = 0.;
			bool bCareerGood = true;

			const auto RecordGoal = [&](const FTripGoal& G)
			{
				const std::string GName = Str(G.Name);
				const std::string Kind = Str(G.Kind);
				const std::string Thing = Str(G.Thing);
				if (Kind == "Money")
				{
					if (!PaidGoals.insert(GName).second)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": money goal paid twice: " + GName;
					}
					else
					{
						ExpectedPurse += std::atof(Thing.c_str());
					}
				}
				else if (!Kind.empty() && !Thing.empty())
				{
					Opened.insert({ Kind, Thing });
				}
			};

			for (int Step = 0; Step < TripsPerCareer && bCareerGood; ++Step)
			{
				Book.Begin();
				const std::string Car = Cars[Rng() % Cars.size()];
				const std::string Driver = Drivers[Rng() % Drivers.size()];
				const std::string Route = Routes[Rng() % Routes.size()];
				const std::string Land = Lands[Rng() % Lands.size()];
				const bool bWon = (Rng() % 3) == 0;

				TMap<FName, float> Did;
				const auto Put = [&](const std::string& K, float V)
				{
					Did.Add(FName(K.c_str()), V);
					MinTotals[K] += double(V);
					MinBests[K] = std::max(MinBests[K], double(V));
				};
				Put("Trips", 1.f);
				Put("Kills", float(PickInt(50, 2500)));
				Put("Rammed", float(PickInt(10, 600)));
				Put("Metres", float(PickInt(500, 15000)));
				Put("Minutes", float(PickInt(1, 20)));
				Put("Sights", float(PickInt(1, 20)));
				Put("Bosses", float(PickInt(0, 6)));
				Put("Chests", float(PickInt(0, 12)));
				const int TripMoney = PickInt(40, 600);
				Put("Money", float(TripMoney));
				Put("Land@" + Land, 1.f);
				if (bWon)
				{
					Put("Wins", 1.f);
					Put("Route@" + Route, 1.f);
					Put("Route@" + Route + "@Medium", 1.f);
					Put("Car@" + Car, 1.f);
				}
				if ((Rng() % 2) == 0 && !Dares.empty())
				{
					const std::string Dare = Dares[Rng() % Dares.size()];
					Put("Dare@" + Dare, 1.f);
					Put("Dares", 1.f);
				}

				FTripGoal Goal;
				while (Book.Look(Did, Goal)) RecordGoal(Goal);

				if ((Rng() % 3) == 0 && !Weapons.empty())
				{
					const std::string W = Weapons[Rng() % Weapons.size()];
					Book.LearnedTrick(FName(W.c_str()));
					Tricks.insert(W);
				}

				if ((Rng() % 4) == 0 && !MoneyGoals.empty())
				{
					const std::string MG = MoneyGoals[Rng() % MoneyGoals.size()];
					if (!PaidGoals.count(MG))
					{
						// Check whether already done via Look() earlier.
						bool bAlready = false;
						for (const FTripGoal& G : Book.Goals()) if (Str(G.Name) == MG && G.bDone) bAlready = true;
						if (!bAlready)
						{
							const int32 PurseBefore = Book.Money();
							Book.Meet(FName(MG.c_str()));
							PaidGoals.insert(MG);
							ExpectedPurse += double(MoneyGoalPay[MG]);
							if (Book.Money() != PurseBefore + MoneyGoalPay[MG])
							{
								bCareerGood = false;
								if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": Meet(" + MG + ") did not pay " + std::to_string(MoneyGoalPay[MG]);
							}
						}
					}
				}

				ExpectedPurse += double(TripMoney);
				Book.Finish(Did, FName(Car.c_str()), FName(Driver.c_str()), bWon);

				// Every 4th trip, call Finish() again (either identical or with a smaller/partial map) to verify no double money & totals never fall.
				if ((Step % 4) == 3)
				{
					const int32 MoneyAfter1 = Book.Money();
					const float KillsAfter1 = Book.Total("Kills");
					TMap<FName, float> Smaller = Did;
					Smaller.FindOrAdd("Kills") = std::max(0.f, Did.FindRef("Kills") - 30.f);
					Smaller.FindOrAdd("Money") = std::max(0.f, Did.FindRef("Money") - 20.f);
					Book.Finish(Smaller, FName(Car.c_str()), FName(Driver.c_str()), bWon);
					// And once more with original Did: must still not pay Money twice!
					Book.Finish(Did, FName(Car.c_str()), FName(Driver.c_str()), bWon);
					if (Book.Money() == MoneyAfter1 && Book.Total("Kills") >= KillsAfter1 - .01f) ++DoubleFinishOk;
					else
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": second Finish changed money (" + std::to_string(MoneyAfter1) + "->" + std::to_string(Book.Money()) + ") or dropped Kills (" + std::to_string(KillsAfter1) + "->" + std::to_string(Book.Total("Kills")) + ")";
					}
				}

				// Shop purchases & occasional refund.
				const TArray<FTripWare> Wares = Book.Shop();
				std::vector<int32> Affordable;
				for (int32 i = 0; i < Wares.Num(); ++i) if (Wares[i].bCanBuy) Affordable.push_back(i);
				for (int b = 0; b < 2 && !Affordable.empty(); ++b)
				{
					const int32 Idx = Affordable[Rng() % Affordable.size()];
					const FTripWare& W = Wares[Idx];
					if (Book.Buy(W.Key))
					{
						ExpectedPurse -= double(W.Price);
						const std::string K = Str(W.Key);
						if (W.Kind == "Car") BoughtCars.insert(K.substr(4));
						else BoughtLv[K] += 1;
					}
					break;
				}
				if (Step == 6 && (Career % 5) == 0 && Book.Spent() > 0)
				{
					const int32 Back = Book.Refund();
					ExpectedPurse += double(Back);
					BoughtLv.clear();
				}

				// Notes & picks.
				const std::string NoteKey = "Ladder." + Car;
				const float NoteVal = float(Step + 1);
				Book.SetNote(FName(NoteKey.c_str()), NoteVal);
				Notes[NoteKey] = NoteVal;

				// On 20% of trips, cut RoadTripBook.json off in the middle before reopening!
				bool bDidCut = false;
				const std::string MainFile = Dir + "/RoadTripBook.json";
				if ((Rng() % 5) == 0)
				{
					const std::string Raw = ReadBytes(MainFile);
					if (Raw.size() > 8)
					{
						const size_t Cut = size_t(PickInt(1, int(Raw.size() - 1)));
						WriteBytes(MainFile, Raw.substr(0, Cut));
						bDidCut = true;
					}
				}

				const FSafeFile::EFound Found = ReopenFromDisk(Book);
				if (bDidCut)
				{
					if (Found != FSafeFile::EFound::Backup)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + " trip " + std::to_string(Step) + ": cut file did not recover from backup (found=" + std::to_string(int(Found)) + ")";
					}
					else ++CutsRecovered;
				}
				else if (Found != FSafeFile::EFound::Good)
				{
					bCareerGood = false;
					if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + " trip " + std::to_string(Step) + ": reopen failed (found=" + std::to_string(int(Found)) + ")";
				}

				// Verify every oracle invariant after reopening!
				if (bCareerGood && Book.Money() != FMath::FloorToInt(float(ExpectedPurse)))
				{
					bCareerGood = false;
					if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + " trip " + std::to_string(Step) + ": money mismatch got " + std::to_string(Book.Money()) + " expected " + std::to_string(FMath::FloorToInt(float(ExpectedPurse)));
				}
				for (const auto& KV : MinTotals)
				{
					if (!bCareerGood) break;
					if (double(Book.Total(FName(KV.first.c_str()))) + .5 < KV.second)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": total fell for " + KV.first;
					}
				}
				for (const auto& KV : MinBests)
				{
					if (!bCareerGood) break;
					if (double(Book.Best(FName(KV.first.c_str()))) + .5 < KV.second)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": best fell for " + KV.first;
					}
				}
				for (const auto& Pair : Opened)
				{
					if (!bCareerGood) break;
					if (!Book.IsOpen(FName(Pair.first.c_str()), FName(Pair.second.c_str())))
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": lost open " + Pair.first + "." + Pair.second;
					}
				}
				for (const std::string& CName : BoughtCars)
				{
					if (!bCareerGood) break;
					if (!Book.IsOpen("Car", FName(CName.c_str())))
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": lost bought car " + CName;
					}
				}
				for (const auto& KV : BoughtLv)
				{
					if (!bCareerGood) break;
					if (Book.Level(FName(KV.first.c_str())) < KV.second)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": lost bought ware " + KV.first;
					}
				}
				for (const std::string& W : Tricks)
				{
					if (!bCareerGood) break;
					const TArray<FTripChoice> List = Book.Weapons();
					const FTripChoice* FoundW = List.FindByPredicate([&W](const FTripChoice& C) { return Str(C.Name) == W; });
					if (!FoundW || !FoundW->bOpen)
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": lost learned trick " + W;
					}
				}
				for (const auto& KV : Notes)
				{
					if (!bCareerGood) break;
					if (!FMath::IsNearlyEqual(Book.Note(FName(KV.first.c_str())), KV.second, .01f))
					{
						bCareerGood = false;
						if (FirstErr.empty()) FirstErr = "career " + std::to_string(Career) + ": lost note " + KV.first;
					}
				}
			}
			CareersOk += bCareerGood;
			fs::remove_all(Dir, Ec);
		}
		Say(CareersOk == TotalCareers, "200 random careers of 10 quick trips keep every open, bought, total, trophy and money (" + std::to_string(CareersOk) + "/" + std::to_string(TotalCareers) + ", cuts recovered=" + std::to_string(CutsRecovered) + ", double-finish ok=" + std::to_string(DoubleFinishOk) + (FirstErr.empty() ? "" : "; first: " + FirstErr) + ")");
	}

	// ---------------------------------------------------------------- 3. Mid-file cuts & corrupt payloads
	{
		const std::string Dir = BaseRoot + "/cuts";
		fs::create_directories(Dir, Ec);
		SetDirs(OrigData, Dir);
		Book.Forget();
		Book.Pay(100); // Save #1 -> becomes .previous after Save #2
		Book.Pay(250); // Save #2 -> .json & .copy have 350, .previous has 100
		const std::string Main = Dir + "/RoadTripBook.json";
		const std::string Copy = Dir + "/RoadTripBook.copy.json";
		const std::string GoodBytes = ReadBytes(Main);
		bool bAllCuts = !GoodBytes.empty();
		for (size_t Cut : { size_t(0), size_t(1), size_t(12), GoodBytes.size() / 3, GoodBytes.size() / 2, GoodBytes.size() - 1 })
		{
			WriteBytes(Main, GoodBytes.substr(0, Cut));
			const FSafeFile::EFound F = ReopenFromDisk(Book);
			bAllCuts &= F == FSafeFile::EFound::Backup && Book.Money() == 350;
		}
		Say(bAllCuts && CountBroken(Dir) >= 6, "cutting RoadTripBook.json at 0/1/12/third/half/last-1 recovers 100% from .copy and keeps every .broken copy");

		// Cut BOTH main and .copy -> must fall back to .previous (100).
		WriteBytes(Main, GoodBytes.substr(0, GoodBytes.size() / 2));
		WriteBytes(Copy, GoodBytes.substr(0, 5));
		const FSafeFile::EFound PrevFound = ReopenFromDisk(Book);
		Say(PrevFound == FSafeFile::EFound::Backup && Book.Money() == 100, "cutting both main and .copy falls back to .previous");

		// Direct Book.Read on truncated text must fail without wiping in-memory state.
		const int32 KeptMoney = Book.Money();
		const bool bBadRead = Book.Read(FString(GoodBytes.substr(0, GoodBytes.size() / 2).c_str()));
		Say(!bBadRead && Book.Money() == KeptMoney, "Book.Read on truncated JSON returns false and keeps in-memory state");

		// Negative/non-finite numbers in a crafted JSON must never make totals or purse negative.
		Book.Read(TEXT("{\"version\":1,\"Money\":-999,\"Totals\":{\"Kills\":-40,\"Bosses\":1e309},\"Bests\":{\"Kills\":-10}}"));
		Say(Book.Money() == 0 && Book.Total("Kills") == 0.f && Book.Total("Bosses") == 0.f && Book.Best("Kills") == 0.f, "negative and non-finite values in JSON are clamped safely");
	}

	// ---------------------------------------------------------------- 4. Table mutations: reorder, add, remove & replace rows
	{
		const std::string DataCopy = BaseRoot + "/data_mut";
		const std::string Dir = BaseRoot + "/tables";
		fs::create_directories(DataCopy, Ec);
		fs::create_directories(Dir, Ec);
		for (const auto& Entry : fs::directory_iterator(OrigData, Ec))
			if (Entry.is_regular_file()) fs::copy_file(Entry.path(), fs::path(DataCopy) / Entry.path().filename(), fs::copy_options::overwrite_existing, Ec);

		SetDirs(DataCopy, Dir);
		ReloadTables();
		Book.Forget();
		Book.Pay(2000);
		Book.Begin();
		TMap<FName, float> Did;
		Did.Add("Trips", 2.f);
		Did.Add("Kills", 5000.f);
		Did.Add("Sights", 1000.f);
		Did.Add("Money", 300.f);
		Did.Add("Land@Redwater", 1.f);
		Did.Add("Route@CoastRoad", 1.f);
		Did.Add("Set@Water", 6.f);
		Did.Add("Dare@BumperCars", 1.f);
		FTripGoal Goal;
		while (Book.Look(Did, Goal)) {}
		Book.Finish(Did, "Buggy", "NanaNitro", true);
		Book.Buy("Bumper");
		Book.Buy("Bumper");
		Book.Buy("Car.Dragster");
		Book.Pick("Car", "Dragster");
		Book.Pick("Route", "RedDust");
		Book.Pick("Badge", "Water");

		const int32 BaseMoney = Book.Money();
		const float BaseKills = Book.Total("Kills");
		const int32 BaseBumper = Book.Level("Bumper");
		const bool bBaseSnow = Book.IsOpen("Card", "SnowGlobe");
		const bool bBaseTrophy = Book.IsOpen("Trophy", "BumperCars");

		// 4a. Shuffle rows in every trip_*.csv table.
		std::mt19937 Rng(4242u);
		for (const char* Name : { "trip_challenges.csv", "trip_goals.csv", "trip_awards.csv", "trip_dares.csv", "trip_shop.csv", "trip_routes.csv", "trip_cars.csv", "trip_drivers.csv", "trip_sets.csv" })
		{
			std::vector<std::string> Lines = ReadLines(DataCopy + "/" + Name);
			if (Lines.size() > 2) std::shuffle(Lines.begin() + 1, Lines.end(), Rng);
			WriteLines(DataCopy + "/" + Name, Lines);
		}
		ReloadTables();
		const FSafeFile::EFound FShuf = ReopenFromDisk(Book);
		// Re-running Look() after shuffle must not pay any money goal a second time.
		Book.Begin();
		int32 ExtraGoals = 0;
		while (Book.Look(Did, Goal)) ++ExtraGoals;
		Say(FShuf == FSafeFile::EFound::Good && Book.Money() == BaseMoney && FMath::IsNearlyEqual(Book.Total("Kills"), BaseKills, .01f) && Book.Level("Bumper") == BaseBumper && Book.IsOpen("Card", "SnowGlobe") == bBaseSnow && Book.IsOpen("Trophy", "BumperCars") == bBaseTrophy && Book.IsOpen("Car", "Dragster") && Book.Car() == "Dragster" && Book.Route() == "RedDust" && Book.Badge() == "Water", "reordering all trip tables keeps every open, bought, picked, total and money intact (extra goals=" + std::to_string(ExtraGoals) + ")");

		// 4b. Add new rows (new goal, new shop ware, new route, new dare).
		{
			auto Goals = ReadLines(DataCopy + "/trip_goals.csv");
			Goals.push_back("ExtraMoneyGoal,Extra payday,Kills,Total,999999,Money,500,None,False,False,Beat 999999 surfers");
			WriteLines(DataCopy + "/trip_goals.csv", Goals);
			auto Shop = ReadLines(DataCopy + "/trip_shop.csv");
			Shop.push_back("ExtraMug,Coffee mug,Body,All,MaxHealth,0.02,3,100,1.5,shop-bumper,2% more health");
			WriteLines(DataCopy + "/trip_shop.csv", Shop);
			ReloadTables();
			ReopenFromDisk(Book);
			Say(Book.Money() == BaseMoney && Book.Level("Bumper") == BaseBumper && Book.IsOpen("Card", "SnowGlobe") && Book.IsOpen("Car", "Dragster") && FMath::IsNearlyEqual(Book.Total("Kills"), BaseKills, .01f), "adding new rows to trip tables keeps everything open, bought and counted");
		}

		// 4c. Remove a completed goal row and replace it with a brand-new goal for the same card; remove a bought ware row; remove picked car/route/badge rows.
		{
			// Remove whichever goal opened SnowGlobe, and insert a brand-new goal locking SnowGlobe.
			for (const char* File : { "trip_challenges.csv", "trip_goals.csv" })
			{
				auto Lines = ReadLines(DataCopy + "/" + File);
				std::vector<std::string> Kept;
				for (const std::string& L : Lines)
					if (L.find(",SnowGlobe,") == std::string::npos) Kept.push_back(L);
				WriteLines(DataCopy + "/" + File, Kept);
			}
			auto Goals = ReadLines(DataCopy + "/trip_goals.csv");
			Goals.push_back("RenamedSnowGlobe,New snow goal,Kills,Total,999999,Card,SnowGlobe,None,False,False,Beat 999999 surfers");
			WriteLines(DataCopy + "/trip_goals.csv", Goals);

			// Remove bought shop ware Bumper, picked route RedDust, picked set Water, picked car Dragster.
			const auto DropPrefix = [&](const char* File, const std::string& Prefix)
			{
				auto Lines = ReadLines(DataCopy + "/" + File);
				std::vector<std::string> Kept;
				for (const std::string& L : Lines)
					if (L.rfind(Prefix, 0) != 0) Kept.push_back(L);
				WriteLines(DataCopy + "/" + File, Kept);
			};
			DropPrefix("trip_shop.csv", "Bumper,");
			DropPrefix("trip_routes.csv", "RedDust,");
			DropPrefix("trip_sets.csv", "Water,");
			DropPrefix("trip_cars.csv", "Dragster,");

			ReloadTables();
			ReopenFromDisk(Book);
			const bool bSnowStayed = Book.IsOpen("Card", "SnowGlobe");
			const bool bWareStayed = Book.Level("Bumper") == BaseBumper && Book.Spent() > 0;
			const bool bCarStayed = Book.IsOpen("Car", "Dragster");
			const bool bPickedSafe = Book.Car() != "Dragster" && Book.Route() != "RedDust" && Book.Badge().IsNone();
			Say(bSnowStayed, "replacing a completed goal row with a new goal keeps what was already opened (SnowGlobe)");
			Say(bWareStayed && bCarStayed && FMath::IsNearlyEqual(Book.Total("Kills"), BaseKills, .01f), "removing bought ware/car rows keeps bought levels, spent refund value, and totals");
			Say(bPickedSafe, "removing picked car/route/badge rows falls back cleanly (car=" + Str(Book.Car()) + ", route=" + Str(Book.Route()) + ", badge=" + Str(Book.Badge()) + ")");
		}

		// Restore original data dir before next section.
		SetDirs(OrigData, Dir);
		ReloadTables();
	}

	// ---------------------------------------------------------------- 5. Full disk, unwritable file/dir, two saves in the same second
	{
		// 5a. Full disk
		const std::string DirFull = BaseRoot + "/full";
		fs::create_directories(DirFull, Ec);
		SetDirs(OrigData, DirFull);
		Book.Forget();
		Book.Pay(400);
		FSafeFile::bPretendFull = true;
		Book.Pay(300); // in-memory becomes 700, disk must keep intact 400
		const int32 InMemMoney = Book.Money();
		FSafeFile CheckFull(TEXT("RoadTripBook"), false);
		FSafeFile::EFound FFull = FSafeFile::EFound::Nothing;
		const FString DiskWhileFull = FSafeFile::MakeText(CheckFull.Load(FFull));
		FTripBook Probe = Book; // verify disk independently via Read
		Probe.Read(TEXT("{}"));
		Probe.Read(DiskWhileFull);
		const int32 DiskMoneyWhileFull = Probe.Money();
		FSafeFile::bPretendFull = false;
		Book.Pay(1); // triggers save -> now 701 must reach disk
		const FSafeFile::EFound FAfterFull = ReopenFromDisk(Book);
		Say(InMemMoney == 700 && FFull == FSafeFile::EFound::Good && DiskMoneyWhileFull == 400 && FAfterFull == FSafeFile::EFound::Good && Book.Money() == 701, "full disk leaves prior save intact on disk (400), keeps memory (700), and saves cleanly once space returns (701)");

		// 5b. Unwritable directory / read-only file
		const std::string DirRO = BaseRoot + "/readonly";
		fs::create_directories(DirRO, Ec);
		SetDirs(OrigData, DirRO);
		Book.Forget();
		Book.Pay(550);
		const std::string MainRO = DirRO + "/RoadTripBook.json";
		chmod(MainRO.c_str(), 0444);
		chmod(DirRO.c_str(), 0555);
		Book.Pay(250); // cannot write to read-only dir; must keep 550 intact on disk
		FSafeFile CheckRO(TEXT("RoadTripBook"), false);
		FSafeFile::EFound FRO = FSafeFile::EFound::Nothing;
		const FString DiskWhileRO = FSafeFile::MakeText(CheckRO.Load(FRO));
		chmod(DirRO.c_str(), 0755);
		chmod(MainRO.c_str(), 0644);
		Book.Pay(1); // now writable -> 801 must land on disk
		const FSafeFile::EFound FAfterRO = ReopenFromDisk(Book);
		Probe.Read(TEXT("{}"));
		Probe.Read(DiskWhileRO);
		Say(FRO == FSafeFile::EFound::Good && Probe.Money() == 550 && FAfterRO == FSafeFile::EFound::Good && Book.Money() == 801, "unwritable save folder keeps prior save intact (550) and saves cleanly once writable (801)");

		// 5c. Two saves in the same second (normal + double corrupt recovery)
		const std::string DirFast = BaseRoot + "/samesec";
		fs::create_directories(DirFast, Ec);
		SetDirs(OrigData, DirFast);
		Book.Forget();
		// Align just after a second tick if needed so all 5 saves happen within one wall-clock second.
		bool bSameSec = false;
		for (int Try = 0; Try < 3 && !bSameSec; ++Try)
		{
			const time_t T0 = std::time(nullptr);
			Book.Pay(10);
			Book.Pay(20);
			Book.Pay(30);
			Book.Pay(40);
			Book.Pay(50);
			const time_t T1 = std::time(nullptr);
			bSameSec = (T0 == T1);
		}
		const int32 ExpectedFast = Book.Money();
		const FSafeFile::EFound FFast = ReopenFromDisk(Book);
		const std::string PrevBytes = ReadBytes(DirFast + "/RoadTripBook.previous.json");
		const std::string CopyBytes = ReadBytes(DirFast + "/RoadTripBook.copy.json");
		const std::string MainBytes = ReadBytes(DirFast + "/RoadTripBook.json");
		Say(bSameSec && FFast == FSafeFile::EFound::Good && Book.Money() == ExpectedFast && MainBytes == CopyBytes && !PrevBytes.empty() && PrevBytes != MainBytes, "five saves in the same second keep latest in main/.copy and prior in .previous");

		// Two corrupt-file recoveries in the same second must keep BOTH .broken files.
		const int BrokenBefore = CountBroken(DirFast);
		for (int k = 0; k < 2; ++k)
		{
			const std::string Raw = ReadBytes(DirFast + "/RoadTripBook.json");
			WriteBytes(DirFast + "/RoadTripBook.json", Raw.substr(0, Raw.size() / 2));
			ReopenFromDisk(Book);
		}
		Say(CountBroken(DirFast) >= BrokenBefore + 2 && Book.Money() == ExpectedFast, "two broken-file recoveries in the same second preserve both .broken files without data loss");
	}
});
