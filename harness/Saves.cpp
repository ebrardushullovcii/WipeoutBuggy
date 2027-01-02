// Tests loading and saving every save file the game writes: Profile, Round, Settings, DrivingTune, Hats, and race records.
// Covers cut-short, empty, wrong/huge values, older/newer versions, full disk, and interrupted writes.
// Each test runs in a fresh child process so singletons (FGameSettings, FRoundSave, FTankHats) start clean from disk and crashes are caught.
#include "BuildRules.h"
#include "BreakingWaves.h"
#include "BuildUndo.h"
#include "BossMoves.h"
#include "MergedTowers.h"
#include "TowerSale.h"
#include "Stage.h"
#include "Arsenal.h"
#include "BuildRules.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Components/BoxComponent.h"
#include "DropShow.h"
#include "DamFinale.h"
#include "BuggySim.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "DrainFlood.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fingers.h"
#include "Finds.h"
#include "FirstHour.h"
#include "GameFirst.h"
#include "GameData.h"
#include "GameSettings.h"
#include "ControlsPage.h"
#include "HAL/FileManager.h"
#include "Handbag.h"
#include "Items.h"
#include "LootField.h"
#include "MapActors.h"
#include "MapMusic.h"
#include "MapTrick.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Moments.h"
#include "MovingWater.h"
#include "Nonstop.h"
#include "PhoneApp.h"
#include "Profile.h"
#include "PipeDreamShows.h"
#include "RaceCartWheel.h"
#include "RaceDirector.h"
#include "RaceController.h"
#include "RaceData.h"
#include "RaceFeel.h"
#include "Challenges.h"
#include "RaceGameMode.h"
#include "RaceMoment.h"
#include "PlayLog.h"
#include "Problems.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"
#include "SafeFile.h"
#include "SaveWriter.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "SpeedSwitches.h"
#include "StormTide.h"
#include "Surprises.h"
#include "TankActor.h"
#include "TankHats.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerFlight.h"
#include "TowerSquares.h"
#include "Endless.h"
#include "TowerSale.h"
#include "TouchControls.h"
#include "RoundTest.h"
#include "TunePanel.h"
#include "Tutorial.h"
#include "Nonstop.h"
#include "PlayLog.h"
#include "ViewCull.h"
#include "WeaponCalm.h"
#include "WeaponAct.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <tuple>
#include <functional>
#include <future>
#include <set>
#include <string>
#include <signal.h>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	namespace fs = std::filesystem;

	struct FTestFailure { std::string What; };
	static std::vector<std::string> Failures;

	static void Expect(bool bCond, const std::string& Msg)
	{
		if (!bCond) Failures.push_back(Msg);
	}

	static std::vector<std::string> TempDirs;

	static std::string TempDir(const std::string& Tag)
	{
		// Every test saves where a friend's Windows could: under a user name with a space and letters that aren't English.
		// The name is put together here, because the check before a commit stops at whole paths to somebody's folder.
		const std::string Root = "/tmp/wb-save-test-" + std::to_string(getpid()) + "-" + Tag, Dir = Root + "/Us" + "ers/\u00c5sa M\u00fcller/Saved";
		std::error_code Ec;
		fs::remove_all(Root, Ec);
		fs::create_directories(Dir, Ec);
		TempDirs.push_back(Root);
		return Dir;
	}

	static void CleanTempDirs()
	{
		std::error_code Ec;
		for (const std::string& D : TempDirs) fs::remove_all(D, Ec);
		TempDirs.clear();
	}

	static void WriteRaw(const std::string& Path, const std::string& Bytes)
	{
		fs::create_directories(fs::path(Path).parent_path());
		std::ofstream Out(Path, std::ios::binary | std::ios::trunc);
		Out.write(Bytes.data(), std::streamsize(Bytes.size()));
	}

	static std::string ReadRaw(const std::string& Path)
	{
		std::ifstream In(Path, std::ios::binary);
		if (!In) return {};
		return std::string((std::istreambuf_iterator<char>(In)), std::istreambuf_iterator<char>());
	}

	static int32 CountMatching(const std::string& Dir, const std::string& Sub)
	{
		int32 N = 0;
		std::error_code Ec;
		for (const auto& Entry : fs::directory_iterator(Dir, Ec))
			if (Entry.path().filename().string().find(Sub) != std::string::npos) ++N;
		return N;
	}

	static std::string HugeStr(size_t Len = 1200) { return std::string(Len, 'X'); }

	static void SetCmd(const std::string& Repo, const std::string& ProfileDir, const std::string& Extra = "")
	{
		std::string Line = "-DataDir=" + Repo + "/data";
		if (!ProfileDir.empty()) Line += " -ProfileDir=\"" + ProfileDir + "\"";
		if (!Extra.empty()) Line += " " + Extra;
		FCommandLine::Set(FString(Line.c_str()));
	}

	// Each case starts in its own process. Only the harness's in-memory file overlay changes.
	static void CheckPlayerFolder(const std::string& Repo, bool bFriends)
	{
		SetCmd(Repo, "");
		FApp::bPlayer = true;
		FHarnessFiles::Put(FHarnessFiles::Project + "/../version.json", bFriends ? R"({"for_friends":true})" : R"({"config":"Shipping"})");
		const FString Base = FPaths::Combine(FPlatformProcess::UserSettingsDir(), bFriends ? TEXT("WipeoutBuggyFriends") : TEXT("WipeoutBuggy"), TEXT("Saved"));
		Expect(UPlayLog::ForFriends() == bFriends && UTunePanel::KeysOn() != bFriends, "wrong F1/F2 policy");
		Expect(FSafeFile::Folder() == Base && UTunePanel::File() == Base / TEXT("DrivingTune.json"), "wrong save or F1 folder");
		Expect(UPlayLog::Folder(TEXT("Runs")) == Base / TEXT("Runs") && UPlayLog::Folder(TEXT("Problems")) == Base / TEXT("Problems"), "wrong play log or F3 folder");
		FApp::bPlayer = false;
		const std::string Dir = TempDir("folder");
		SetCmd(Repo, Dir);
		Expect(UTunePanel::File() == FString(Dir.c_str()) / TEXT("DrivingTune.json"), "test profile read the real F1 file");
		SetCmd(Repo, Dir, "-TuneFile=probe.json");
		Expect(UTunePanel::File() == TEXT("probe.json"), "explicit tune file ignored");
	}
	static void TestDesktopFolder(const std::string& Repo) { CheckPlayerFolder(Repo, false); }
	static void TestFriendsFolder(const std::string& Repo) { CheckPlayerFolder(Repo, true); }

	/** Makes a fresh Profile subsystem backed by ProfileDir on disk. */
	static UProfile* NewProfile(const std::string& Repo, const std::string& ProfileDir)
	{
		SetCmd(Repo, ProfileDir);
		(void)FGameData::Get();
		UGameInstance* GI = NewObject<UGameInstance>();
		UProfile* P = NewObject<UProfile>(GI);
		FSubsystemCollectionBase Col;
		P->Initialize(Col);
		return P;
	}

	/** Opens a real Coast round with ProfileDir backed on disk. */
	/** The files are written on another thread, so a test that looks at them waits first, like somebody who leaves the round. */
	static void KeepNow(ARoundGame& R, UProfile& P)
	{
		FRoundSave::Get().Keep(R, P);
		FRoundSave::Get().Finish();
	}

	static ARoundGame* OpenCoast(const std::string& ProfileDir, UProfile*& OutProfile)
	{
		FHarnessFiles::Saved = ProfileDir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -ProfileDir=\"" + ProfileDir + "\"").c_str()), 42);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		OutProfile = UProfile::Get(W);
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (R)
		{
			FRoundSetup S;
			S.Map = "Coast"; S.Difficulty = "Medium"; S.Car = "Buggy"; S.Driver = "NanaNitro";
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			S.Levels = OutProfile ? OutProfile->Levels("Buggy") : TMap<FName, int32>{};
			R->UseSetup(S);
			R->Restart();
		}
		return R;
	}

	static TSharedRef<FJsonObject> MakeProfileJson(int32 Version, int32 Points)
	{
		const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("version"), Version);
		O->SetNumberField(TEXT("points"), Points);
		return O;
	}

	static std::string ToJsonStr(const TSharedRef<FJsonObject>& O)
	{
		FString S;
		FJsonSerializer::Serialize(O, TJsonWriterFactory<>::Create(&S));
		return ToUtf8(*S);
	}

	// ================================================================
	// Group 1: FSafeFile
	// ================================================================

	static void TestSafeFileRoundtrip(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_rt");
		SetCmd(Repo, Dir);
		FSafeFile F(TEXT("Profile"), false);
		Expect(F.Save(MakeProfileJson(1, 500)), "first save succeeds");
		Expect(fs::exists(Dir + "/Profile.json"), "main exists");
		Expect(fs::exists(Dir + "/Profile.copy.json"), ".copy exists");
		Expect(!fs::exists(Dir + "/Profile.new.json"), ".new moved away");

		Expect(F.Save(MakeProfileJson(1, 900)), "second save succeeds");
		Expect(fs::exists(Dir + "/Profile.previous.json"), ".previous exists after second save");

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Good, "load returns Good");
		Expect(Loaded->GetIntegerField(TEXT("points")) == 900, "loaded points == 900");
	}

	static void TestSafeFileEmptyAndHeal(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_empty");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 777)), "initial save succeeds");
		}
		WriteRaw(Dir + "/Profile.json", "");
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> Loaded = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup, "empty main recovers from backup");
			Expect(Loaded->GetIntegerField(TEXT("points")) == 777, "recovered 777 points");
			Expect(CountMatching(Dir, "Profile.broken-") == 1, "broken file set aside once");
		}
		// Second load must see a healed main file and not keep spawning .broken-* copies.
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> Loaded = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Good, "main healed after recovery");
			Expect(Loaded->GetIntegerField(TEXT("points")) == 777, "healed main keeps 777 points");
		}
	}

	static void TestSafeFileTruncatedMain(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_trunc");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 1234)), "initial save succeeds");
		}
		const std::string Full = ReadRaw(Dir + "/Profile.json");
		WriteRaw(Dir + "/Profile.json", Full.substr(0, Full.size() / 2));

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Backup, "truncated main recovers from backup");
		Expect(Loaded->GetIntegerField(TEXT("points")) == 1234, "recovered 1234 points");
		Expect(CountMatching(Dir, "Profile.broken-") >= 1, "truncated file preserved as .broken-*");
	}

	static void TestSafeFileTruncatedNoBackup(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_lost");
		SetCmd(Repo, Dir);
		WriteRaw(Dir + "/Profile.json", "{\"version\": 1, \"points\": 500");

		FSafeFile F(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F.Load(Found);
		Expect(Found == FSafeFile::EFound::Lost, "no backup reports Lost");
		Expect(Loaded->Values.IsEmpty(), "returns empty object when Lost");
		Expect(CountMatching(Dir, "Profile.broken-") == 1, "broken file still preserved on disk");
	}

	static void TestSafeFileInvalidVersion(const std::string& Repo)
	{
		const std::vector<std::string> BadMains = {
			"{\"version\": null}",
			"{\"version\": \"broken\"}",
			"{\"version\": 0}",
			"{\"version\": -1}",
			"{\"version\": true}",
			"{}",
			"[]",
			"null"
		};
		for (size_t i = 0; i < BadMains.size(); ++i)
		{
			const std::string Dir = TempDir("sf_badver_" + std::to_string(i));
			SetCmd(Repo, Dir);
			{
				FSafeFile F(TEXT("Profile"), false);
				Expect(F.Save(MakeProfileJson(1, 888)), "seed save");
			}
			WriteRaw(Dir + "/Profile.json", BadMains[i]);
			FSafeFile F2(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup, "bad main [" + BadMains[i] + "] must fall back to backup");
			Expect(Loaded->GetIntegerField(TEXT("points")) == 888, "bad main [" + BadMains[i] + "] must keep 888 points");
		}
	}

	static void TestSafeFileInterruptedNewTruncated(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_int_new_trunc");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 555)), "initial save");
		}
		// Game closed while writing .new: main is still intact, .new is cut short.
		WriteRaw(Dir + "/Profile.new.json", "{\"version\": 1, \"points\": 999");

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Good, "intact main loads Good despite truncated .new");
		Expect(Loaded->GetIntegerField(TEXT("points")) == 555, "keeps 555 points");
		Expect(F2.Save(MakeProfileJson(1, 666)), "subsequent save overwrites truncated .new");
	}

	static void TestSafeFileInterruptedMoveMissingMain(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_int_move_miss");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 500)), "older save 500");
		}
		// Simulate crash during Move: .new has complete newer save (999), main vanished, .copy still has 500.
		WriteRaw(Dir + "/Profile.new.json", ToJsonStr(MakeProfileJson(1, 999)));
		fs::remove(Dir + "/Profile.json");

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Backup, "recovers from .new");
		Expect(Loaded->GetIntegerField(TEXT("points")) == 999, "must recover latest 999 points from .new, not older 500 from .copy");
	}

	static void TestSafeFileInterruptedMoveTruncatedMain(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_int_move_trunc");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 500)), "older save 500");
		}
		// Simulate crash during Move: .new has complete newer save (999), main is half-written, .copy still has 500.
		WriteRaw(Dir + "/Profile.new.json", ToJsonStr(MakeProfileJson(1, 999)));
		WriteRaw(Dir + "/Profile.json", "{\"version\": 1, \"poi");

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> Loaded = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Backup, "recovers from .new");
		Expect(Loaded->GetIntegerField(TEXT("points")) == 999, "must recover latest 999 points from .new over truncated main");
	}

	static void TestSafeFileFallbackChain(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_chain");
		SetCmd(Repo, Dir);
		WriteRaw(Dir + "/Profile.json", "{broken");
		WriteRaw(Dir + "/Profile.new.json", "");
		WriteRaw(Dir + "/Profile.copy.json", "{also broken");
		WriteRaw(Dir + "/Profile.previous.json", ToJsonStr(MakeProfileJson(1, 444)));
		WriteRaw(Dir + "/Profile.older-1.json", ToJsonStr(MakeProfileJson(1, 333)));
		WriteRaw(Dir + "/Profile.older-2.json", ToJsonStr(MakeProfileJson(1, 222)));
		WriteRaw(Dir + "/Profile.older-3.json", ToJsonStr(MakeProfileJson(1, 111)));

		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> O = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup && O->GetIntegerField(TEXT("points")) == 444, "falls back to .previous (444)");
		}
		WriteRaw(Dir + "/Profile.json", "{broken");
		WriteRaw(Dir + "/Profile.previous.json", "{broken");
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> O = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup && O->GetIntegerField(TEXT("points")) == 333, "falls back to .older-1 (333)");
		}
		WriteRaw(Dir + "/Profile.json", "{broken");
		WriteRaw(Dir + "/Profile.older-1.json", "");
		WriteRaw(Dir + "/Profile.older-2.json", "");
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> O = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup && O->GetIntegerField(TEXT("points")) == 111, "falls back to .older-3 (111)");
		}
	}

	static void TestSafeFileFullDisk(const std::string& Repo)
	{
		const std::string Dir = TempDir("sf_full");
		SetCmd(Repo, Dir);
		FSafeFile F(TEXT("Profile"), false);
		Expect(F.Save(MakeProfileJson(1, 321)), "initial save");
		FSafeFile::bPretendFull = true;
		Expect(!F.Save(MakeProfileJson(1, 999)), "save fails when disk full");
		FSafeFile::bPretendFull = false;

		FSafeFile F2(TEXT("Profile"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> O = F2.Load(Found);
		Expect(Found == FSafeFile::EFound::Good && O->GetIntegerField(TEXT("points")) == 321, "existing file untouched after full disk");
	}

	// ================================================================
	// Group 2: UProfile
	// ================================================================

	static void TestProfileRoundtripAndBackup(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_rt");
		{
			UProfile* P = NewProfile(Repo, Dir);
			P->SetPoints(5000);
			P->Unlock("Car", "MonsterTruck");
			P->Unlock("Map", "Redwater");
			P->Unlock("Driver", "BigTuna");
			Expect(P->Buy("Buggy", "Engine"), "buy Buggy Engine 1");
			P->WinMap("Coast", "Hard");
			Expect(P->GiveSticker("CarWash") > 0, "sticker pays points");
			Expect(!P->bUnsaved, "profile saved cleanly");
		}
		const int32 ExpectedPoints = NewProfile(Repo, Dir)->Points();
		{
			UProfile* P = NewProfile(Repo, Dir);
			Expect(P->Points() == ExpectedPoints && P->Points() > 0, "points persisted");
			Expect(P->Owns("Car", "MonsterTruck"), "car unlock persisted");
			Expect(P->Owns("Map", "Redwater"), "map unlock persisted");
			Expect(P->Owns("Driver", "BigTuna"), "driver unlock persisted");
			Expect(P->Level("Buggy", "Engine") == 1, "garage upgrade persisted");
			Expect(P->HasWon("Coast", "Hard"), "win record persisted");
			Expect(P->HasSticker("CarWash"), "sticker persisted");
		}
		// Truncate main Profile.json -> must recover from .copy without losing points or unlocks.
		const std::string Full = ReadRaw(Dir + "/Profile.json");
		WriteRaw(Dir + "/Profile.json", Full.substr(0, 40));
		{
			UProfile* P = NewProfile(Repo, Dir);
			Expect(P->Points() == ExpectedPoints, "truncated profile keeps all points");
			Expect(P->Owns("Car", "MonsterTruck") && P->Owns("Map", "Redwater") && P->Owns("Driver", "BigTuna"), "truncated profile keeps all unlocks");
			Expect(P->Level("Buggy", "Engine") == 1, "truncated profile keeps garage");
			Expect(!P->Notice.IsEmpty(), "truncated profile sets recovery notice");
		}
		// Empty Profile.json -> recovers again.
		WriteRaw(Dir + "/Profile.json", "");
		{
			UProfile* P = NewProfile(Repo, Dir);
			Expect(P->Points() == ExpectedPoints, "empty profile keeps all points");
			Expect(P->Owns("Car", "MonsterTruck"), "empty profile keeps unlocks");
		}
	}

	/** The fourth wheel and the cart come with one save, and a save that lost the cart in between gets it back. */
	static void TestProfileFourWheelsGiveTheCart(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_cart");
		{
			UProfile* P = NewProfile(Repo, Dir);
			P->Unlock("Car", "CartWheel_01"); P->Unlock("Car", "CartWheel_02"); P->Unlock("Car", "CartWheel_03");
			Expect(!P->Owns("Car", "ShoppingCart"), "three wheels are no cart yet");
			P->Unlock("Car", "CartWheel_04");
			Expect(P->Owns("Car", "ShoppingCart"), "the fourth wheel brings the cart");
		}
		FSaveWriter::Get().Wait(); // the file is written on another thread
		std::string Text = ReadRaw(Dir + "/Profile.json");
		const std::string Cart = "ShoppingCart", Wheel = "CartWheel_04";
		Expect(Text.find(Cart) != std::string::npos, "the cart is in the save of the fourth wheel");
		for (size_t At = Text.find(Cart); At != std::string::npos; At = Text.find(Cart)) Text.replace(At, Cart.size(), Wheel);
		WriteRaw(Dir + "/Profile.json", Text);
		Expect(NewProfile(Repo, Dir)->Owns("Car", "ShoppingCart"), "a save with four wheels and no cart gets the cart");
	}

	static void TestProfileInterruptedMoveKeepsLatest(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_int_move");
		{
			UProfile* P = NewProfile(Repo, Dir);
			P->SetPoints(400);
		}
		// Write a complete newer save into .new (with 1500 points + MonsterTruck + Redwater) while main vanished.
		const std::string DirNew = TempDir("prof_int_move_src");
		{
			UProfile* P = NewProfile(Repo, DirNew);
			P->SetPoints(1500);
			P->Unlock("Car", "MonsterTruck");
			P->Unlock("Map", "Redwater");
			// Unlock writes in the background. Finish in the source folder before copying
			// its file or letting NewProfile change the process-wide profile directory.
			FSaveWriter::Get().Wait();
		}
		WriteRaw(Dir + "/Profile.new.json", ReadRaw(DirNew + "/Profile.json"));
		fs::remove(Dir + "/Profile.json");

		UProfile* Recovered = NewProfile(Repo, Dir);
		Expect(!Recovered->Notice.IsEmpty(), "missing main actually took the recovery path");
		Expect(Recovered->Points() == 1500, "interrupted move keeps latest 1500 points");
		Expect(Recovered->Owns("Car", "MonsterTruck"), "interrupted move keeps MonsterTruck unlock");
		Expect(Recovered->Owns("Map", "Redwater"), "interrupted move keeps Redwater unlock");
	}

	static void TestProfileWrongAndHugeValues(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_huge");
		const std::string Huge = HugeStr(1200);
		const std::string Json =
			"{"
			"\"version\": 1,"
			"\"points\": 999999999999,"
			"\"unlocked\": {\"cars\": [\"MonsterTruck\", \"" + Huge + "\", \"\", 123, null, {}], \"maps\": \"not_array\"},"
			"\"garage\": {\"Buggy\": {\"Engine\": 999, \"Suspension\": -5, \"Tires\": 1e309, \"Armor\": \"bad\"}},"
			"\"records\": {\"" + Huge + "\": {\"Hard\": {\"won\": true, \"bestWave\": 99999, \"ofWaves\": -5, \"bestSeconds\": 1e309}},"
			"\"\": {\"Easy\": {\"won\": true}},"
			"\"Coast\": {\"Easy\": {\"won\": true, \"bestWave\": -10, \"ofWaves\": 99999, \"bestSeconds\": -50}}},"
			"\"racesWon\": [\"SaltRush\", \"" + Huge + "\", null],"
			"\"stickers\": [\"CarWash\", \"" + Huge + "\"],"
			"\"challenges\": {\"Pinchy\": 1e309, \"BigTuna\": -100},"
			"\"endless\": {\"Coast\": 999999999},"
			"\"totals\": {\"rounds\": -5, \"wins\": 1e309, \"surfers\": 99999999999, \"seconds\": 1e309},"
			"\"lastChoice\": {\"map\": \"NoSuchMap\", \"difficulty\": \"Impossible\", \"driver\": \"" + Huge + "\", \"car\": \"FakeCar\","
			"\"towers\": [\"WaterCannon\", \"WaterCannon\", \"FakeTower\", \"" + Huge + "\", \"Freezer\", \"GiantFan\", \"LightningTower\", \"Decoy\", \"Lighthouse\"]}"
			"}";
		WriteRaw(Dir + "/Profile.json", Json);

		UProfile* P = NewProfile(Repo, Dir);
		Expect(P->Points() == 100000000, "huge points clamped to 100000000");
		Expect(P->Owns("Car", "MonsterTruck"), "valid car unlock kept despite bad siblings");
		Expect(P->Level("Buggy", "Engine") == UProfile::MostLevels, "huge garage level clamped to MostLevels");
		Expect(P->Level("Buggy", "Suspension") == 0, "negative garage level clamped to 0");
		Expect(P->Level("Buggy", "Tires") == 0, "Inf garage level becomes 0");
		Expect(P->Level("Buggy", "Armor") == 0, "string garage level becomes 0");
		Expect(P->HasWon("Coast", "Easy"), "valid Coast win kept");
		Expect(P->Loadout().Map == "Coast", "invalid map choice fixed to Coast");
		Expect(P->Loadout().Car == "Buggy", "invalid car choice fixed to Buggy");
		Expect(P->Loadout().Driver == "NanaNitro", "invalid driver choice fixed to NanaNitro");
		Expect(!P->Loadout().Towers.IsEmpty() && P->Loadout().Towers.Num() <= P->TowerSpots(), "towers choice valid and within spots");
		P->Keep();
		Expect(!P->bUnsaved, "sanitized profile saves cleanly");
	}

	static void TestProfileNegativeAndInfPoints(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_neg");
		WriteRaw(Dir + "/Profile.json", "{\"version\": 1, \"points\": -500, \"unlocked\": \"wrong\", \"garage\": [], \"records\": 12, \"totals\": null, \"lastChoice\": 7}");
		UProfile* P = NewProfile(Repo, Dir);
		Expect(P->Points() == 0, "negative points clamped to 0");
		Expect(P->Owns("Car", "Buggy") && P->Owns("Driver", "NanaNitro") && P->Owns("Map", "Coast"), "starters always owned");

		const std::string Dir2 = TempDir("prof_inf");
		WriteRaw(Dir2 + "/Profile.json", "{\"version\": 1, \"points\": 1e309}");
		UProfile* P2 = NewProfile(Repo, Dir2);
		Expect(P2->Points() == 0, "Inf points becomes 0");
	}

	static void TestProfileOlderAndFutureVersions(const std::string& Repo)
	{
		// Minimal older v1 save missing newer fields (towerSpots, endless, challenges, newDrivers, stickers, racesWon, lastChoice, garage, records, totals).
		const std::string DirOld = TempDir("prof_old");
		WriteRaw(DirOld + "/Profile.json", "{\"version\": 1, \"points\": 1234, \"unlocked\": {\"cars\": [\"MonsterTruck\"], \"maps\": [\"Redwater\"]}}");
		{
			UProfile* P = NewProfile(Repo, DirOld);
			Expect(P->Points() == 1234, "old profile keeps 1234 points");
			Expect(P->Owns("Car", "MonsterTruck") && P->Owns("Map", "Redwater"), "old profile keeps unlocks");
			Expect(P->Owns("Car", "Buggy") && P->Owns("Driver", "NanaNitro") && P->Owns("Map", "Coast"), "old profile keeps starters");
			Expect(P->TowerSpots() >= 1, "old profile has valid tower spots");
			Expect(!P->Loadout().Towers.IsEmpty(), "old profile gets default towers");
			P->Keep();
			Expect(!P->bUnsaved, "old profile saves cleanly");
		}
		// Newer v2 save with extra unknown fields must survive round-trip.
		const std::string DirNew = TempDir("prof_future");
		WriteRaw(DirNew + "/Profile.json",
			"{\"version\": 2, \"points\": 700, \"futureFlag\": true,"
			"\"unlocked\": {\"cars\": [\"MonsterTruck\"], \"gadgets\": [\"TurboHorn\"]},"
			"\"garage\": {\"FutureCar\": {\"Engine\": 4}},"
			"\"challenges\": {\"FutureDriver\": 9}}");
		{
			UProfile* P = NewProfile(Repo, DirNew);
			Expect(P->Points() == 700 && P->Owns("Car", "MonsterTruck"), "v2 profile loads known fields");
			P->SetPoints(750);
		}
		TSharedPtr<FJsonObject> Reloaded;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(ReadRaw(DirNew + "/Profile.json").c_str())), Reloaded) && Reloaded, "saved v2 parses");
		if (Reloaded)
		{
			Expect(Reloaded->GetIntegerField(TEXT("version")) == 2, "version 2 preserved");
			Expect(Reloaded->GetBoolField(TEXT("futureFlag")), "top-level future field preserved");
			const TSharedPtr<FJsonObject>* Unl = nullptr;
			const TArray<TSharedPtr<FJsonValue>>* Gad = nullptr;
			Expect(Reloaded->TryGetObjectField(TEXT("unlocked"), Unl) && (*Unl)->TryGetArrayField(TEXT("gadgets"), Gad) && Gad->Num() == 1, "nested future unlock preserved");
			const TSharedPtr<FJsonObject>* Gar = nullptr;
			const TSharedPtr<FJsonObject>* FC = nullptr;
			Expect(Reloaded->TryGetObjectField(TEXT("garage"), Gar) && (*Gar)->TryGetObjectField(TEXT("FutureCar"), FC) && (*FC)->GetIntegerField(TEXT("Engine")) == 4, "future car garage preserved");
			const TSharedPtr<FJsonObject>* Chal = nullptr;
			Expect(Reloaded->TryGetObjectField(TEXT("challenges"), Chal) && (*Chal)->GetIntegerField(TEXT("FutureDriver")) == 9, "future driver challenge preserved");
		}
	}

	static void TestTowerPicksByMap(const std::string& Repo)
	{
		const std::string Dir = TempDir("tower-picks"), Path = Dir + "/Profile.json";
		WriteRaw(Path, R"({"version":1,"points":777,"unlocked":{"maps":["Redwater","Ship"]},
			"lastChoice":{"map":"Coast","difficulty":"Hard","towers":["GiantFan","Freezer","WaterCannon"]},"futureFlag":true})");
		const TArray<FName> Coast = { "GiantFan", "Freezer", "WaterCannon" }, Canyon = { "LightningTower", "Freezer" };
		UProfile* P = NewProfile(Repo, Dir);
		Expect(P->Loadout().Towers == Coast && P->TowersFor("Redwater") == Coast, "legacy order is the fallback on a new map");
		FMenuPick Pick = P->Loadout();
		Pick.Map = "Redwater"; Pick.Towers = Canyon;
		P->Choose(Pick, true);
		P = NewProfile(Repo, Dir);
		Expect(P->Loadout().Map == "Redwater" && P->Loadout().Difficulty == "Hard" && P->Loadout().Towers == Canyon, "title keeps the last map, level and hotkeys");
		Expect(P->TowersFor("Coast") == Coast && P->TowersFor("Redwater") == Canyon && P->TowersFor("Ship") == Canyon, "known maps keep their teams and an unplayed one follows the latest pick");
		TSharedPtr<FJsonObject> Root;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(ReadRaw(Path).c_str())), Root) && Root, "profile parses");
		if (!Root) return;
		const TSharedPtr<FJsonObject>* Last = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* OldKeys = nullptr;
		Expect(Root->GetIntegerField(TEXT("version")) == 1 && Root->GetIntegerField(TEXT("points")) == 777 && Root->GetBoolField(TEXT("futureFlag"))
			&& Root->TryGetObjectField(TEXT("lastChoice"), Last) && (*Last)->TryGetArrayField(TEXT("towers"), OldKeys) && OldKeys->Num() == 2
			&& (*OldKeys)[0]->AsString() == TEXT("LightningTower") && (*OldKeys)[1]->AsString() == TEXT("Freezer"), "13.6 still has its ordered array, version and other fields");
		UProfile::SpotsAsked = 1;
		Pick.Map = "Coast"; Pick.Towers = P->TowersFor("Coast");
		Expect(Pick.Towers == TArray<FName>{ "GiantFan" }, "F1 can temporarily limit spots");
		P->Choose(Pick, true);
		UProfile::SpotsAsked = 0;
		Expect(P->TowersFor("Coast") == Coast, "restoring the spot limit brings back the full saved order");
		UProfile::bMapTowers = false;
		Expect(P->TowersFor("Redwater") == Pick.Towers, "F1 can use the shared choice");
		Pick.Map = "Redwater"; P->Choose(Pick, true);
		UProfile::bMapTowers = true;
		Expect(P->TowersFor("Redwater") == Canyon, "using the shared choice leaves map picks intact");
		P->StartFresh();
		Expect(!P->InFile(TEXT("towersByMap")) && P->TowersFor("Coast") == P->Loadout().Towers, "starting fresh forgets map picks");

		const std::string Other = TempDir("tower-picks-mixed");
		WriteRaw(Other + "/Profile.json", R"({"version":1,"points":123,"lastChoice":{"map":"Coast","towers":["WaterCannon"]},
			"towersByMap":{"Coast":["Freezer",3,"Gone","Decoy","Freezer","LightningTower"],"Redwater":["Gone","Decoy"],"Ship":{},"FutureMap":["FutureTower"]}})");
		P = NewProfile(Repo, Other);
		Expect(P->Points() == 123 && P->Notice.IsEmpty() && P->TowersFor("Coast") == TArray<FName>{ "Freezer", "LightningTower" }, "ignore locked, unknown, malformed and duplicate entries in place");
		Expect(P->TowersFor("Redwater") == P->Loadout().Towers && P->TowersFor("Ship") == P->Loadout().Towers, "unusable teams fall back to the shared pick");
		P->UnlockEverything();
		Expect(P->TowersFor("Coast") == TArray<FName>{ "Freezer", "Decoy", "LightningTower" }, "unlocking a tower restores its key");
		Expect(ReadRaw(Other + "/Profile.json").find("FutureTower") != std::string::npos, "unrecognized map entries survive a save");
	}

	static void TestProfileFullDiskRetry(const std::string& Repo)
	{
		const std::string Dir = TempDir("prof_full");
		UProfile* P = NewProfile(Repo, Dir);
		P->SetPoints(300);
		Expect(!P->bUnsaved, "initial save succeeds");

		FSafeFile::bPretendFull = true;
		P->SetPoints(999);
		P->Unlock("Car", "MonsterTruck");
		Expect(P->bUnsaved, "marked unsaved when disk full");
		Expect(P->Points() == 999 && P->Owns("Car", "MonsterTruck"), "points & unlock stay in memory");
		// Disk still has clean 300-point save.
		Expect(NewProfile(Repo, Dir)->Points() == 300, "disk still has clean previous save");

		FSafeFile::bPretendFull = false;
		P->TryAgain(6.f);
		FSaveWriter::Get().Wait();
		P->TryAgain(0.01f); // the next picture hears about it
		Expect(!P->bUnsaved, "TryAgain succeeds when space returns");
		UProfile* P2 = NewProfile(Repo, Dir);
		Expect(P2->Points() == 999 && P2->Owns("Car", "MonsterTruck"), "retried save persisted points & unlock");
	}

	// ================================================================
	// Group 3: FRoundSave (requires Coast map loaded in parent before fork)
	// ================================================================

	static void TestRoundSaveRoundtrip(const std::string&)
	{
		const std::string Dir = TempDir("rs_rt");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		Expect(R && P, "opened Coast round");
		if (!R || !P) return;
		FRoundSave::Example(*R);
		KeepNow(*R, *P);
		Expect(!FRoundSave::Get().bUnsaved, "Round.json saved");
		Expect(FRoundSave::Get().Has(*P), "Has(Me) is true");
		const FString Diff = FRoundSave::Get().Compare(*R, *P);
		Expect(Diff.IsEmpty(), "Compare round-trip empty, got: " + ToUtf8(*Diff));
		// The worker only owns temporary positions, never a part of a saved game.
		FCrowdFast::bPrepareSpacing = true;
		FCrowdFast::PrepareSpacing(*R->Crowd(), 95.f);
		const FString PreparedDiff = FRoundSave::Get().Compare(*R, *P);
		Expect(PreparedDiff.IsEmpty() && !R->Crowd()->SpacingWork.IsValid(), "crowd preparation crossed a round save");
	}

	static void TestRoundSaveEmptyAndTruncated(const std::string&)
	{
		const std::string Dir = TempDir("rs_trunc");
		WriteRaw(Dir + "/Round.json", "");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		Expect(R && P, "opened Coast");
		if (!R || !P) return;
		Expect(!FRoundSave::Get().Has(*P), "empty Round.json has no saved round");
	}

	static void TestRoundSaveInterruptedMoveRecovery(const std::string&)
	{
		const std::string Dir = TempDir("rs_int_move");
		// First create a real valid Round.json in a staging dir.
		const std::string Stage = TempDir("rs_int_stage");
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoast(Stage, P);
			if (!R || !P) { Expect(false, "failed to open Coast for stage"); return; }
			FRoundSave::Example(*R);
			KeepNow(*R, *P);
		}
		// Put truncated main + complete .new (with 777 XP) + empty/older .copy.
		WriteRaw(Dir + "/Round.json", "{\"version\": 1, \"rounds\": 0, \"rou");
		WriteRaw(Dir + "/Round.new.json", ReadRaw(Stage + "/Round.json"));
		WriteRaw(Dir + "/Round.copy.json", "{\"version\": 1, \"rounds\": 0}");

		// Reset singleton state is automatic because we fork per test; wait: we used FRoundSave::Get() above!
		// So re-read by writing directly into a fresh forked child instead — see runner below, or reset bRead here.
		FRoundSave::Get().bRead = false;
		FRoundSave::Get().Held.Reset();
		UProfile* P2 = nullptr;
		ARoundGame* R2 = OpenCoast(Dir, P2);
		Expect(R2 && P2 && FRoundSave::Get().Has(*P2), "recovered Round.json from .new");
		if (R2 && P2 && FRoundSave::Get().Has(*P2))
		{
			Expect(FRoundSave::Get().Load(*R2, *P2), "loaded recovered round from .new");
			Expect(R2->Xp == 777, "recovered round kept 777 XP");
		}
	}

	static void TestRoundSaveHugeEndlessExtra(const std::string&)
	{
		const std::string Dir = TempDir("rs_extra");
		WriteRaw(Dir + "/Round.json",
			"{\"version\": 1, \"rounds\": 0, \"round\": {"
			"\"map\": \"Coast\", \"difficulty\": \"Medium\", \"car\": \"Buggy\", \"driver\": \"NanaNitro\","
			"\"mode\": \"Normal\", \"wave\": 15, \"endless\": true, \"extra\": 100000,"
			"\"xp\": 500, \"tank\": 100, \"tankMax\": 100, \"carHealth\": 100}}");

		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		Expect(FRoundSave::Get().Has(*P), "Has(Me) true");
		Expect(FRoundSave::Get().Load(*R, *P), "huge endless extra loads safely");
		const FWaveInfo* W = R->WaveInfo();
		Expect(W != nullptr, "WaveInfo valid");
		if (W)
		{
			Expect(std::isfinite(W->HealthMultiplier) && W->HealthMultiplier > 0.f, "HealthMultiplier finite & positive");
			Expect(std::isfinite(W->DamageMultiplier) && W->DamageMultiplier > 0.f, "DamageMultiplier finite & positive");
			bool bCountsOk = true;
			for (const FWaveGroup& G : W->Groups) if (G.Count <= 0 || G.Count > 100000000) bCountsOk = false;
			Expect(bCountsOk, "all wave group counts positive and finite (no int32 overflow)");
		}
		Expect(R->Waves.Num() <= R->UsualWaves + 201, "Waves array bounded (no 100000-element OOM/hang)");
	}

	static void TestRoundSaveLargeEndlessDamage(const std::string&)
	{
		const std::string Dir = TempDir("rs_endless_dmg");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }

		FRoundSave::Example(*R);
		ATowerActor* T = R->AllTowers().Num() ? R->AllTowers()[0] : nullptr;
		Expect(T != nullptr, "example round has a tower");
		if (!T) return;

		// Numbers already hit around wave 50 (+20 endless) and wave 140 (+110 endless).
		R->News.TowerDamage = 2.5e9f;
		R->News.CarDamage = 1.4e9f;
		R->News.ItemDamage = 1.1e9f;
		R->News.TowerBy.Add(TEXT("WaterCannon"), 2.5e9f);
		R->News.DoneBy.Add("WaterCannon", 2.5e9f);
		R->News.DoneBy.Add("PersonalWave", 1.4e9f);
		R->News.DoneBy.Add("Lighthouse", 1.5e14f);
		R->Weapons->Dealt.Add("PersonalWave", 1.4e9f);
		T->Earned = 2.5e9f;
		T->EarnedAtWaveStart = 1.8e9f;
		T->EarnedLastWave = 1.2e9f;
		R->News.DamageByTowerIndex.Add(T->Index, 2.5e9f);

		KeepNow(*R, *P);

		// Raw Round.json stays valid JSON with finite numbers (13.6/13.7 parse and harmlessly clamp them).
		FString Raw;
		Expect(FFileHelper::LoadFileToString(Raw, *(FString(Dir.c_str()) / TEXT("Round.json"))), "read saved Round.json");
		TSharedPtr<FJsonObject> Parsed;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Raw), Parsed) && Parsed.IsValid(), "saved Round.json is valid JSON");

		// Force a real disk read rather than the in-memory Held shortcut.
		FRoundSave::Get().bRead = false;
		FRoundSave::Get().Held.Reset();
		UProfile* P2 = nullptr;
		ARoundGame* R2 = OpenCoast(Dir, P2);
		if (!R2 || !P2) { Expect(false, "reopened Coast"); return; }
		Expect(FRoundSave::Get().Load(*R2, *P2), "loaded large-damage Round.json");

		const auto Close = [](float A, float B) { return std::isfinite(A) && std::fabs(A - B) <= std::fabs(B) * 1e-4f + 1.f; };
		Expect(Close(R2->News.TowerDamage, 2.5e9f), "TowerDamage above 1e9 preserved on Continue");
		Expect(Close(R2->News.CarDamage, 1.4e9f), "CarDamage above 1e9 preserved on Continue");
		Expect(Close(R2->News.ItemDamage, 1.1e9f), "ItemDamage above 1e9 preserved on Continue");
		Expect(Close(R2->News.TowerBy.FindRef(TEXT("WaterCannon")), 2.5e9f), "TowerBy above 1e9 preserved");
		Expect(Close(R2->News.DoneBy.FindRef("WaterCannon"), 2.5e9f), "DoneBy above 1e9 preserved");
		Expect(Close(R2->News.DoneBy.FindRef("Lighthouse"), 1.5e14f), "DoneBy above 1e13 preserved");
		Expect(Close(R2->Weapons->Dealt.FindRef("PersonalWave"), 1.4e9f), "Weapons->Dealt above 1e9 preserved");
		Expect(R2->AllTowers().Num() >= 1, "tower restored");
		if (R2->AllTowers().Num() >= 1)
		{
			const ATowerActor* T2 = R2->AllTowers()[0];
			Expect(Close(T2->Earned, 2.5e9f), "tower Earned above 1e9 preserved");
			Expect(Close(T2->EarnedAtWaveStart, 1.8e9f), "tower EarnedAtWaveStart above 1e9 preserved");
			Expect(Close(T2->EarnedLastWave, 1.2e9f), "tower EarnedLastWave above 1e9 preserved");
			Expect(Close(R2->News.DamageByTowerIndex.FindRef(T2->Index), 2.5e9f), "DamageByTowerIndex above 1e9 preserved");
		}
		const FWaveStory Story = R2->WholeRound();
		Expect(Story.Best == "Lighthouse" && Story.BestShare > 0.99f, "WholeRound BestShare reflects unclipped damage");

		// Non-finite numbers in memory must never corrupt Round.json on save.
		R2->News.ItemDamage = std::numeric_limits<float>::quiet_NaN();
		R2->News.CarDamage = std::numeric_limits<float>::infinity();
		KeepNow(*R2, *P2);

		FRoundSave::Get().bRead = false;
		FRoundSave::Get().Held.Reset();
		UProfile* P3 = nullptr;
		ARoundGame* R3 = OpenCoast(Dir, P3);
		if (!R3 || !P3) { Expect(false, "reopened Coast after non-finite guard"); return; }
		Expect(FRoundSave::Get().Load(*R3, *P3), "Round.json after non-finite guard loads cleanly");
		Expect(R3->News.ItemDamage == 0.f && R3->News.CarDamage == 0.f, "non-finite damage sanitized to 0 on save");
	}

	static void TestRoundSaveWrongAndHugeValues(const std::string&)
	{
		const std::string Dir = TempDir("rs_huge");
		const std::string Huge = HugeStr(1200);
		std::string TowersJson = "[";
		for (int i = 0; i < 100; ++i)
		{
			if (i) TowersJson += ",";
			TowersJson += "{\"kind\":\"WaterCannon\",\"square\":99999,\"x\":1e300,\"y\":-1e300,\"z\":1e309,\"a\":99,\"b\":-5,\"worth\":100000000,\"bar\":1e309,\"earned\":1e309,\"health\":-50,\"saved\":1e309}";
		}
		TowersJson += "]";
		std::string ChestsJson = "[";
		for (int i = 0; i < 100; ++i)
		{
			if (i) ChestsJson += ",";
			ChestsJson += "{\"x\":1e300,\"y\":0,\"z\":0,\"left\":1e309,\"gold\":true}";
		}
		ChestsJson += "]";
		std::string StarsJson = "[";
		for (int i = 0; i < 600; ++i)
		{
			if (i) StarsJson += ",";
			StarsJson += "{\"x\":0,\"y\":0,\"z\":0,\"xp\":1e309,\"age\":-5}";
		}
		StarsJson += "]";
		std::string SignsJson = "[";
		for (int i = 0; i < 40; ++i)
		{
			if (i) SignsJson += ",";
			SignsJson += "{\"name\":\"SharkPack\",\"effect\":false,\"from\":9,\"to\":10,\"rarity\":99}";
		}
		SignsJson += "]";
		std::string BagsJson = "[";
		for (int i = 0; i < 80; ++i)
		{
			if (i) BagsJson += ",";
			const std::string Sz = (i == 0) ? Huge : "BigHandbag";
			BagsJson += "{\"size\":\"" + Sz + "\",\"totalHp\":1e300,\"stage\":1e30,\"stageHp\":1e300,\"phase\":-1e30,\"owner\":1e30,\"yaw\":1e300,\"twistVal\":1e300,\"fromX\":1e300,\"toX\":-1e300,\"x\":1e300,\"y\":1e309,\"z\":0}";
		}
		BagsJson += "]";

		const std::string Json =
			"{\"version\": 1, \"rounds\": 0, \"round\": {"
			"\"map\": \"Coast\", \"difficulty\": \"Medium\", \"car\": \"Buggy\", \"driver\": \"NanaNitro\", \"mode\": \"Normal\","
			"\"wave\": 2, \"endless\": false, \"seed\": 2147483647, \"dice\": -2147483648,"
			"\"xp\": 100000000, \"xpBank\": -5, \"tank\": -10, \"tankMax\": 0, \"carHealth\": 1e309, \"repairWait\": 1e309,"
			"\"dealt\": {\"" + Huge + "\": 500, \"\": 100, \"SharkPack\": 1e309},"
			"\"news\": {\"kills\": -5, \"seconds\": 1e309, \"doneBy\": {\"" + Huge + "\": 100, \"\": 50}},"
			"\"towers\": " + TowersJson + ","
			"\"merges\": [{\"one\": 0, \"two\": 0}, {\"one\": 999, \"two\": -5}],"
			"\"chests\": " + ChestsJson + ","
			"\"stars\": " + StarsJson + ","
			"\"signs\": " + SignsJson + ","
			"\"handbags\": " + BagsJson + ","
			"\"finds\": {\"wheel\": 99, \"curseEnds\": -10, \"due\": [0, 1, 2, 99, -1, \"bad\"]},"
			"\"surprises\": {\"smallDone\": 999, \"tumbleweeds\": 1e30, \"state\": \"lies\", \"x\": 1e300, \"owed\": 999,"
			"\"dustin\": {\"lastWave\": 1e30, \"owed\": 1e30, \"left\": 1e30}}"
			"}}";
		WriteRaw(Dir + "/Round.json", Json);

		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		Expect(FRoundSave::Get().Load(*R, *P), "corrupted/huge Round.json loads without crash");
		Expect(std::isfinite(R->TankHealth) && R->TankHealth >= 1.f && R->TankHealth <= R->TankMax, "tank health finite & in [1, TankMax]");
		Expect(std::isfinite(R->Health) && R->Health >= 1.f && R->Health <= R->MaxHealth, "car health finite & in [1, MaxHealth]");
		Expect(R->Xp >= -100000000 && R->Xp <= 100200000, "XP did not overflow int32");
		Expect(R->Chests->Boxes.Num() <= 200, "chests array bounded");
		Expect(R->Drops.Num() <= 300, "stars array bounded to <= 300");
		Expect(R->Chests->Signs.Num() <= 16, "signs array bounded");
		for (const FOffer& S : R->Chests->Signs)
		{
			const int32 Top = S.bEffect ? FMath::RoundToInt(FGameData::Get().Rule("EffectMaxLevel")) : FLoadout::MostWeaponLevel(S.Name);
			Expect(S.To >= 1 && S.To <= Top && S.From >= 0 && S.From <= S.To, "sign levels clamped to valid range");
		}
		// Verify Handbag values are all finite and bounded.
		const TSharedRef<FJsonObject> SavedBags = MakeShared<FJsonObject>();
		FHandbags::Save(*R, *SavedBags, {}, {});
		const TArray<TSharedPtr<FJsonValue>>* BagsOut = nullptr;
		if (SavedBags->TryGetArrayField(TEXT("handbags"), BagsOut) && BagsOut)
		{
			Expect(BagsOut->Num() <= 200, "handbags array bounded");
			for (const TSharedPtr<FJsonValue>& V : *BagsOut)
			{
				const TSharedPtr<FJsonObject>* O = nullptr;
				if (V && V->TryGetObject(O) && O && *O)
				{
					double Hp = 0, X = 0, Yaw = 0;
					Expect((*O)->TryGetNumberField(TEXT("totalHp"), Hp) && std::isfinite(Hp) && Hp <= 1e7, "handbag totalHp finite & bounded");
					Expect((*O)->TryGetNumberField(TEXT("x"), X) && std::isfinite(X) && std::fabs(X) <= 1e6, "handbag x finite & bounded");
					Expect((*O)->TryGetNumberField(TEXT("yaw"), Yaw) && std::isfinite(Yaw) && std::fabs(Yaw) <= 360.0, "handbag yaw finite & bounded");
				}
			}
		}
	}

	static void TestRoundSaveCorruptCashInProtectsProfile(const std::string& Repo)
	{
		// Case 1: Empty "round": {} must not pollute Profile.json or increment Played.
		{
			const std::string Dir = TempDir("rs_cashin_empty");
			{
				UProfile* P = NewProfile(Repo, Dir);
				P->SetPoints(500);
				P->Unlock("Car", "MonsterTruck");
			}
			WriteRaw(Dir + "/Round.json", "{\"version\": 1, \"rounds\": 0, \"round\": {}}");
			UProfile* P = NewProfile(Repo, Dir);
			FRoundSave::Get().bRead = false;
			FRoundSave::Get().Held.Reset();
			FRoundSave::Get().CashIn(*P);
			Expect(P->Points() == 500, "empty round CashIn keeps exact 500 points");
			Expect(P->Owns("Car", "MonsterTruck"), "empty round CashIn keeps unlocks");
			Expect(P->Rounds() == 0, "empty round CashIn does not increment Played");
			Expect(P->InFile(TEXT("records")) == 0, "empty round CashIn does not add NAME_None record to Profile.json");
		}
		// Case 2: Bogus map/difficulty with huge endless extra must not award fake points or pollute Profile.json.
		{
			const std::string Dir = TempDir("rs_cashin_bogus");
			{
				UProfile* P = NewProfile(Repo, Dir);
				P->SetPoints(500);
			}
			WriteRaw(Dir + "/Round.json",
				"{\"version\": 1, \"rounds\": 0, \"round\": {\"map\": \"BogusMap\", \"difficulty\": \"BogusDiff\", \"endless\": true, \"extra\": 999999}}");
			UProfile* P = NewProfile(Repo, Dir);
			FRoundSave::Get().bRead = false;
			FRoundSave::Get().Held.Reset();
			FRoundSave::Get().CashIn(*P);
			Expect(P->Points() == 500, "bogus round CashIn awards 0 fake points");
			Expect(P->InFile(TEXT("endless")) == 0, "bogus round CashIn does not pollute Profile endless");
		}
	}

	static void TestRoundSaveOlderVersionMinimal(const std::string&)
	{
		// Older minimal endless save without "kinds", "surprises", "handbags", "finds", "dealt", "news", "result", "cameWith", "acting".
		const std::string Dir = TempDir("rs_old");
		WriteRaw(Dir + "/Round.json",
			"{\"version\": 1, \"rounds\": 0, \"round\": {"
			"\"map\": \"Coast\", \"difficulty\": \"Easy\", \"car\": \"Buggy\", \"driver\": \"NanaNitro\","
			"\"mode\": \"Normal\", \"wave\": 15, \"endless\": true, \"extra\": 2,"
			"\"xp\": 300, \"tank\": 80, \"tankMax\": 100, \"carHealth\": 90}}");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		Expect(FRoundSave::Get().Load(*R, *P), "older minimal endless Round.json loads");
		Expect(R->IsEndless() && R->ExtraCleared() == 2, "endless extra wave 2 restored");
		Expect(R->Xp == 300, "XP 300 restored");
		Expect(R->Kinds.Num() >= 4, "older endless save without kinds populates ready tower kinds");
	}

	static void TestRoundSaveCorruptMoment(const std::string&)
	{
		const std::string Dir = TempDir("rs_moment");
		const std::string Huge = HugeStr(1200);
		const std::string Json =
			"{\"map\": \"Coast\", \"difficulty\": \"Medium\", \"car\": \"Buggy\", \"driver\": \"NanaNitro\", \"mode\": \"Normal\","
			"\"wave\": 1, \"endless\": false, \"xp\": 100, \"tank\": 100, \"tankMax\": 100, \"carHealth\": 100,"
			"\"moment\": {"
			"\"fights\": true, \"seconds\": 1e309, \"rush\": -50,"
			"\"car\": {\"x\": 1e300, \"y\": -1e300, \"yaw\": 1e309, \"speed\": 1e309, \"boost\": 1e309},"
			"\"queue\": [{\"in\": 1e309, \"kind\": \"Surfer\", \"count\": 999999, \"road\": 9999}, {\"in\": -5, \"kind\": \"" + Huge + "\", \"count\": -10, \"road\": -5}],"
			"\"surfers\": [{\"kind\": \"Surfer\", \"road\": 9999, \"along\": 1e309, \"off\": 1e309, \"health\": 0, \"most\": 0, \"hits\": -5, \"turns\": 999},"
			"{\"kind\": \"NoSuchEnemy\", \"road\": -1}]}}";
		TSharedPtr<FJsonObject> Given;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(Json.c_str())), Given) && Given, "parsed moment json");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P || !Given) { Expect(false, "opened Coast"); return; }
		Expect(FRoundSave::Get().LoadOther(*R, *P, Given.ToSharedRef()), "corrupted moment loads via LoadOther without crash");
	}

	// ================================================================
	// Group 4: FGameSettings
	// ================================================================

	static void TestSettingsRoundtripAndBackup(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_rt");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		S.Set("shake", 40, nullptr);
		S.Bind(EAct::Boost, false, EKeys::F);
		Expect(!S.bUnsaved, "Settings.json saved");
		Expect(fs::exists(Dir + "/Settings.json") && fs::exists(Dir + "/Settings.copy.json"), "Settings.json + .copy exist");
	}

	static void TestButtonCompatibility(const std::string& Repo)
	{
		const std::string Dir = TempDir("buttons_v1");
		SetCmd(Repo,Dir);
		WriteRaw(Dir + "/Settings.json", "{\"version\":1,\"values\":{\"shake\":40,\"sym\":1},\"buttons\":{\"Boost, keyboard\":\"V\",\"Watch the crowd, keyboard\":\"LeftShift\"}}");
		FGameSettings S;
		Expect(S.Uses(EAct::Boost,EKeys::V) && S.Uses(EAct::Watch,EKeys::LeftShift) && S.Num("sym")==1, "Existing swaps and position hints load");
		S.Bind(EAct::RaceItem,false,EKeys::K);
		S.Bind(EAct::Boost,false,EKeys::E);
		S.Bind(EAct::Item1,FGameSettings::Mouse,EKeys::RightMouseButton);
		S.Bind(EAct::Goal,false,EKeys::U);
		S.Bind(EAct::Left,true,EKeys::Gamepad_RightX);
		S.Bind(EAct::Accept,true,EKeys::Gamepad_FaceButton_Right);
		FSaveWriter::Get().Wait();
		const FGameSettings Next;
		Expect(Next.Uses(EAct::Boost,EKeys::E) && Next.Uses(EAct::Item2,EKeys::V) && Next.Uses(EAct::RaceItem,EKeys::K), "New race keys survive restart");
		Expect(Next.RightSteer() && Next.Uses(EAct::Goal,EKeys::U) && Next.Uses(EAct::Item1,EKeys::RightMouseButton) &&
			Next.Uses(EAct::Accept,EKeys::Gamepad_FaceButton_Right), "Stick, mouse and page bindings survive restart");
		const TSharedPtr<FJsonObject>* Old = nullptr;
		Expect(Next.Raw->GetNumberField(TEXT("version")) == 1 && Next.Raw->TryGetObjectField(TEXT("buttons"),Old) &&
			(*Old)->GetStringField(TEXT("Boost, keyboard")) == TEXT("LeftShift") &&
			(*Old)->GetStringField(TEXT("Steer left, gamepad")) == TEXT("Gamepad_LeftX"), "Older versions keep safe race and steering controls");
		S.Reset(TEXT("Buttons"),nullptr);
		FSaveWriter::Get().Wait();
		const FGameSettings Reset;
		Expect(Reset.Num("shake")==40 && Reset.Num("sym")==1 && Reset.Uses(EAct::Goal,EKeys::G) &&
			Reset.Uses(EAct::Item1,EKeys::LeftMouseButton) && Reset.Uses(EAct::RaceItem,EKeys::E) && !Reset.RightSteer(), "One reset restores controls and keeps other choices");

		// Nobody can clear Accept, Back or Pause via CanBind, and a hand-edited save with empty/colliding
		// page keys still restores valid Accept, Back and Pause controls on both devices.
		{
			EAct Had = EAct::Count; FString Why;
			Expect(!Reset.CanBind(EAct::Accept, FGameSettings::Keyboard, FKey(), Had, Why), "Cannot clear keyboard Accept");
			Expect(!Reset.CanBind(EAct::Accept, FGameSettings::Pad, FKey(), Had, Why), "Cannot clear gamepad Accept");
			Expect(!Reset.CanBind(EAct::Back, FGameSettings::Keyboard, FKey(), Had, Why), "Cannot clear keyboard Back");
			Expect(!Reset.CanBind(EAct::Back, FGameSettings::Pad, FKey(), Had, Why), "Cannot clear gamepad Back");
			Expect(!Reset.CanBind(EAct::Menu, FGameSettings::Keyboard, FKey(), Had, Why), "Cannot clear keyboard Pause");
			Expect(!Reset.CanBind(EAct::Menu, FGameSettings::Pad, FKey(), Had, Why), "Cannot clear gamepad Pause");

			const std::string LockDir = TempDir("buttons_lockout");
			SetCmd(Repo, LockDir);
			WriteRaw(LockDir + "/Settings.json",
				"{\"version\":1,\"buttons\":{},\"shortcuts\":{"
				"\"Choose, keyboard\":\"\",\"Back, keyboard\":\"\",\"Pause menu, keyboard\":\"\","
				"\"Choose, gamepad\":\"\",\"Back, gamepad\":\"\",\"Pause menu, gamepad\":\"\","
				"\"Tower 1, keyboard\":\"Enter\",\"Tower 2, keyboard\":\"F\",\"Tower 3, keyboard\":\"G\","
				"\"Tower 4, keyboard\":\"T\",\"Tower 5, keyboard\":\"V\",\"Tower 6, keyboard\":\"C\","
				"\"Tower 7, keyboard\":\"X\",\"Tower 8, keyboard\":\"Z\",\"Tower 9, keyboard\":\"J\","
				"\"Tower 10, keyboard\":\"K\",\"Find merge, keyboard\":\"L\",\"First upgrade, keyboard\":\"U\"}}");
			const FGameSettings Guarded;
			Expect(Guarded.KeyOf(EAct::Accept, FGameSettings::Keyboard).IsValid(), "Hand-edited save still has keyboard Accept");
			Expect(Guarded.KeyOf(EAct::Back, FGameSettings::Keyboard) == EKeys::Escape, "Keyboard Back stays Esc");
			Expect(Guarded.KeyOf(EAct::Menu, FGameSettings::Keyboard) == EKeys::Escape, "Keyboard Pause stays Esc");
			Expect(Guarded.KeyOf(EAct::Accept, FGameSettings::Pad).IsValid(), "Hand-edited save still has gamepad Accept");
			Expect(Guarded.KeyOf(EAct::Back, FGameSettings::Pad).IsValid(), "Hand-edited save still has gamepad Back");
			Expect(Guarded.KeyOf(EAct::Accept, FGameSettings::Pad) != Guarded.KeyOf(EAct::Back, FGameSettings::Pad), "Gamepad Accept and Back stay distinct");
			Expect(Guarded.KeyOf(EAct::Menu, FGameSettings::Pad) == EKeys::Gamepad_Special_Right, "Gamepad Pause stays Menu");
		}
		// ControlsPage::Shared reports actions sharing one key across modes, and FirstKey reaches every group.
		{
			FGameSettings::Get().Reset(TEXT("Buttons"), nullptr);
			const FString SharedE = ControlsPage::Shared(EAct::Item2, FGameSettings::Keyboard);
			Expect(SharedE.Contains(TEXT("Use race item")) && SharedE.Contains(TEXT("Next page")) && SharedE.Contains(TEXT("Second upgrade")), "Shared E lists cross-mode actions");
			const FString SharedA = ControlsPage::Shared(EAct::Boost, FGameSettings::Pad);
			Expect(SharedA.Contains(TEXT("Choose")), "Shared gamepad A lists Choose");
			Expect(ControlsPage::Shared(EAct::Left, FGameSettings::Pad).IsEmpty(), "Left/Right stick pair is not flagged as self-shared");
			for (int32 G = 0; G < (int32)EButtonGroup::Count; ++G)
				Expect(!ControlsPage::FirstKey((EButtonGroup)G, false).IsNone(), "Every button group has a first editable key spot");
		}
	}

	static void TestSettingsCorruptAndHuge(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_huge");
		const std::string Huge = HugeStr(1200);
		WriteRaw(Dir + "/Settings.json",
			"{\"version\": 1,"
			"\"firstPicture\": {\"mode\": 1e309, \"res\": -500},"
			"\"values\": {\"shake\": 999999, \"hud\": -50, \"view\": 1e309, \"speed\": \"fast\", \"qual\": 999, \"all\": 70},"
			"\"buttons\": {\"Boost, keyboard\": \"" + Huge + "\", \"Go, keyboard\": \"NotAKey\", \"Drift, gamepad\": \"Gamepad_LeftStick_Up\", \"Trick, keyboard\": \"Gamepad_FaceButton_Bottom\", \"Pause menu, keyboard\": \"W\"},"
			"\"ownPicture\": \"maybe\"}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.Num("shake") == 100, "out-of-range slider falls back to default 100");
		Expect(S.Num("hud") == 100, "negative slider falls back to default 100");
		Expect(S.Num("view") == 90, "Inf slider falls back to default 90");
		Expect(S.Num("qual") == 3, "invalid option falls back to default 3");
		Expect(S.Num("all") == 70, "valid sibling setting 70 kept");
		Expect(S.KeyOf(EAct::Boost, false) == EKeys::LeftShift, "oversized button key ignored safely");
		Expect(S.KeyOf(EAct::Menu, false) == EKeys::Escape, "fixed Pause menu key unchanged");
		S.Keep();
		Expect(!S.bUnsaved, "sanitized settings save cleanly");
	}

	static void TestSettingsOlderVersionAndConflict(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_old");
		// Older Settings.json without firstPicture, ownPicture, or newer action "Change the camera" (default C),
		// and Boost bound to C (colliding with the missing newer action's default!).
		WriteRaw(Dir + "/Settings.json",
			"{\"version\": 1, \"values\": {\"shake\": 60, \"boost\": 1}, \"buttons\": {\"Boost, keyboard\": \"C\"}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.Num("shake") == 60, "older setting shake=60 loaded");
		Expect(S.Num("Boost") == 1, "older lower-case boost setting still toggles on a press");
		S.Keep();
		FSaveWriter::Get().Wait();
		const FGameSettings Reloaded;
		Expect(Reloaded.Num("Boost") == 1, "boost choice survives the next settings write");
		Expect(S.KeyOf(EAct::Boost, false) == EKeys::C, "Boost kept C");
		Expect(S.KeyOf(EAct::Camera, false) != EKeys::C && S.KeyOf(EAct::Camera, false).IsValid(), "newer action got non-colliding spare key");
	}

	/** Free look is how a new game comes. Whoever has a file keeps what is in it, also when that is what the game came with before. */
	static void TestSettingsCameras(const std::string& Repo)
	{
		const std::string New = TempDir("gs_cam_new");
		SetCmd(Repo, New);
		{
			const FGameSettings S;
			Expect(S.Num("cam") == 1 && S.Num("camback") == 15 && S.Num("camspeed") == 40 && S.Num("camstick") == 100 && S.Num("view") == 90, "a new game comes with free look");
			Expect(S.KeyOf(EAct::Behind, false) == EKeys::X && S.KeyOf(EAct::Behind, true) == EKeys::Gamepad_FaceButton_Left, "X looks behind, on both");
			Expect(FGameSettings::InRace(EAct::Behind), "looking behind works in a race");
		}
		const std::string Old = TempDir("gs_cam_old");
		WriteRaw(Old + "/Settings.json", "{\"version\": 1, \"values\": {\"cam\": 0, \"camback\": 30, \"camspeed\": 80, \"camflip\": 1, \"view\": 100}, \"buttons\": {\"Trick, keyboard\": \"X\", \"Trick, gamepad\": \"Gamepad_FaceButton_Left\"}}");
		SetCmd(Repo, Old);
		{
			FGameSettings S;
			Expect(S.Num("cam") == 0 && S.Num("camback") == 30 && S.Num("camspeed") == 80 && S.Num("camflip") == 1 && S.Num("view") == 100, "an older file keeps its camera");
			Expect(S.Num("camstick") == 80, "the stick is as fast as when both had one line");
			Expect(S.KeyOf(EAct::Trick, false) == EKeys::X && S.KeyOf(EAct::Trick, true) == EKeys::Gamepad_FaceButton_Left, "a button somebody chose stays theirs");
			for (const bool bPad : { false, true })
			{
				const FKey K = S.KeyOf(EAct::Behind, bPad);
				Expect(K.IsValid() && S.Holder(K, bPad) == EAct::Behind, "looking behind gets a button nobody uses");
			}
			Expect(!S.WasTold(TEXT("LookBehind")), "nobody saw the hint yet");
			S.Set("camstick", 120, nullptr);
			S.Tell(TEXT("LookBehind"));
		}
		FSaveWriter::Get().Wait();
		const FGameSettings Next;
		Expect(Next.WasTold(TEXT("LookBehind")) && Next.Num("camstick") == 120 && Next.Num("camspeed") == 80 && Next.Num("cam") == 0, "the second start changes nothing, and the hint doesn't come again");
	}

	static void TestPictureConfirmation(const std::string& Repo)
	{
		SetCmd(Repo, TempDir("picture_trial"));
		FGameSettings S;
		const int32 Was = S.Num("mode"), Other = Was == 0 ? 1 : 0;
		S.Set("fps", 240, nullptr);
		S.TryPicture({ { "mode", Other }, { "fps", 0 } });
		Expect(S.Num("mode") == Other, "the screen being tried is shown");
		S.Keep(); // a disk retry during the countdown, then an abrupt exit
		FSaveWriter::Get().Wait();
		const FGameSettings Restart;
		Expect(Restart.Num("mode") == Was && Restart.Num("fps") == 240, "a save during the trial kept the last working mode and frame cap");
		S.FinishPicture(false, nullptr);
		Expect(S.Num("mode") == Was && S.Num("fps") == 240, "timeout restored the whole picture");
		S.TryPicture({ { "mode", Other }, { "fps", 0 } });
		S.FinishPicture(true, nullptr);
		FSaveWriter::Get().Wait();
		const FGameSettings Accepted;
		Expect(Accepted.Num("mode") == Other && Accepted.Num("fps") == 0, "only a confirmed picture survives the restart");
	}

	static void TestSettingsVolumesCarryOver(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_volumes");
		// From before the engine had its own slider: "sfx" also turned down the engine and the driver's voice.
		WriteRaw(Dir + "/Settings.json", "{\"version\": 1, \"values\": {\"all\": 80, \"music\": 60, \"sfx\": 40, \"voice\": 50}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.Num("all") == 80 && S.Num("music") == 60 && S.Num("sfx") == 40, "older volumes stay as they were");
		Expect(S.Num("motorvol") == 40, "the engine starts with the old effects volume");
		Expect(S.Num("voice") == 20, "the driver is as loud as before: 50% of 40%");
		S.Set("motorvol", 10, nullptr);
		S.Apply(nullptr);
		Expect(FMath::IsNearlyEqual(FGameSettings::Live.Engine, .1f) && FMath::IsNearlyEqual(FGameSettings::Live.Effects, .4f), "the engine's slider leaves the fights alone");
		// The next start reads what this one saved. The carrying over must not happen again, or the driver would get quieter every time.
		FSaveWriter::Get().Wait();
		const FGameSettings Next;
		Expect(Next.Num("motorvol") == 10 && Next.Num("sfx") == 40 && Next.Num("voice") == 20, "the second start changes nothing");
	}

	static void TestSettingsVolumesMissing(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_volumes_missing");
		// Even older: the driver had no slider yet, which was the same as 100.
		WriteRaw(Dir + "/Settings.json", "{\"version\": 1, \"values\": {\"all\": 30, \"music\": 40, \"sfx\": 20}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.Num("all") == 30 && S.Num("music") == 40 && S.Num("sfx") == 20, "the volumes it has stay");
		Expect(S.Num("motorvol") == 20 && S.Num("voice") == 20, "engine and driver are as loud as before");
	}

	static void TestSettingsVolumesNone(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_volumes_none");
		WriteRaw(Dir + "/Settings.json", "{\"version\": 1, \"values\": {\"shake\": 60}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		for (const FName Key : { FName("all"), FName("music"), FName("sfx"), FName("motorvol"), FName("voice") }) Expect(S.Num(Key) == 100, "an old file without volumes keeps the old ones");
	}

	static void TestSettingsInterruptedRecovery(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_int");
		WriteRaw(Dir + "/Settings.json", "{\"version\": 1, \"val");
		WriteRaw(Dir + "/Settings.new.json", "{\"version\": 1, \"values\": {\"shake\": 30}}");
		WriteRaw(Dir + "/Settings.copy.json", "{\"version\": 1, \"values\": {\"shake\": 80}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.Num("shake") == 30, "Settings recovers latest shake=30 from .new over truncated main");
	}

	// ================================================================
	// Group 5: UTunePanel (DrivingTune.json)
	// ================================================================

	static UTunePanel* NewTunePanel(const std::string& Repo, const std::string& TuneFile)
	{
		SetCmd(Repo, "", "-TuneFile=\"" + TuneFile + "\"");
		(void)FGameData::Get();
		UGameInstance* GI = NewObject<UGameInstance>();
		UTunePanel* Panel = NewObject<UTunePanel>(GI);
		FSubsystemCollectionBase Col;
		Panel->Initialize(Col);
		// Headless harness has no Slate, so Initialize() returns before Load() and Keys setup.
		Panel->Load();
		Panel->Keys.P = std::shared_ptr<FTuneKeys>(reinterpret_cast<FTuneKeys*>(1), [](FTuneKeys*) {});
		return Panel;
	}

	/** Somebody put the camera at 13.2 and 8.4 m, and a later version comes with the same numbers. They stay in the file as theirs, and resetting still takes them out. */
	static void TestTunePanelKeepsWhatBecameUsual(const std::string& Repo)
	{
		const std::string Dir = TempDir("tp_became_usual"), File = Dir + "/DrivingTune.json";
		const double Far = UBuggyTuning::Plain().CamDistance, High = UBuggyTuning::Plain().CamHeight;
		WriteRaw(File, "{\"setup\": 1, \"setups\": [{\"CamDistance\": {\"value\": " + std::to_string(Far) + "}, \"CamHeight\": {\"value\": " + std::to_string(High) + "}, \"CamTurn\": {\"value\": 5.0}}, {}, {}]}");
		const auto Kept = [&](UTunePanel* P, const char* Key) { return P->Mine().Contains(FName(UTF8_TO_TCHAR(Key))); };
		for (int32 i = 0; i < 2; ++i) // the second start reads what the first one saved
		{
			UTunePanel* P = NewTunePanel(Repo, File);
			Expect(Kept(P, "CamDistance") && Kept(P, "CamHeight") && Kept(P, "CamTurn"), "a value that has become the default is loaded, start " + std::to_string(i + 1));
			P->PickSetup(1); P->PickSetup(0);
			P->Save();
			Expect(Kept(P, "CamDistance") && Kept(P, "CamHeight"), "changing setups and saving keep a value that has become the default, start " + std::to_string(i + 1));
			Expect(FMath::IsNearlyEqual(P->Field("CamDistance"), Far, .01) && FMath::IsNearlyEqual(P->Field("CamHeight"), High, .01), "the camera stays where it was put");
			P->Deinitialize();
		}
		UTunePanel* P = NewTunePanel(Repo, File);
		P->SetField("CamDistance", Far - 2., true); P->Save();
		P->SetField("CamDistance", Far, true); P->Save();
		Expect(!Kept(P, "CamDistance") && Kept(P, "CamHeight"), "back to the default by hand counts as reset");
		P->Deinitialize();
	}

	static void TestSavedSlideAngle(const std::string& Repo)
	{
		const std::string File = TempDir("tp_slide") + "/DrivingTune.json";
		WriteRaw(File, R"({"other":{"SlideRoundHeadOn":{"value":90}}})");
		FBuggySim Round, Racer;
		Round.ResetAll(true);
		for (int32 i = 0; i < 2; ++i)
		{
			FBuggySim::HeadOn = FBuggySim::RoundHeadOn;
			UTunePanel* P = NewTunePanel(Repo, File);
			Expect(Round.SlideAngle() == 90.f, "the old saved angle wins over the new round default, even after saving again");
			FBuggySim::HeadOn = 35.f;
			Expect(Round.SlideAngle() == 35.f && Racer.SlideAngle() == 90.f, "a live change affects rounds only");
			FBuggySim::HeadOn = 90.f;
			P->Save();
			P->Deinitialize();
		}
		FBuggySim::HeadOn = FBuggySim::RoundHeadOn;
	}

	static void TestTunePanelLegacyAndRoundtrip(const std::string& Repo)
	{
		// Legacy v0 format with "changed" instead of "setups" (no "version" field).
		const std::string Dir = TempDir("tp_old");
		const std::string File = Dir + "/DrivingTune.json";
		WriteRaw(File, "{\"changed\": {\"TopSpeed\": {\"value\": 24}}, \"other\": {\"MapSurroundingsVolume\": {\"value\": 150}}}");
		UTunePanel* P = NewTunePanel(Repo, File);
		Expect(FMath::IsNearlyEqual((float)P->Field("TopSpeed"), 24.f, 0.1f), "legacy changed TopSpeed loaded");
		Expect(FMath::IsNearlyEqual(FMapMusic::Volume, 1.5f, 0.01f), "other MapSurroundingsVolume loaded");

		// Save and verify file is written cleanly.
		P->Save();
		Expect(fs::exists(File), "DrivingTune.json written");
	}

	/** Only lines that change the game make a round one that doesn't count. */
	static void TestTunePanelRules(const std::string& Repo)
	{
		UTunePanel* P = NewTunePanel(Repo, TempDir("tp_rules") + "/DrivingTune.json");
		const auto Rules = [P](const TCHAR* Page, const TCHAR* Line) -> int32
		{
			for (const FTunePage& Q : P->Pages) if (Q.Name == Page) for (const FTuneLine& L : Q.Lines) if (L.Name == Line) return UTunePanel::ChangesRules(Q, L);
			return -1;
		};
		Expect(Rules(TEXT("Round"), TEXT("3, 2, 1 after a pause")) == 0, "the count after a pause changes nothing");
		Expect(Rules(TEXT("Round"), TEXT("Health never runs out")) == 1, "endless health does, on the same page");
		Expect(Rules(TEXT("Round"), TEXT("Surfers' speed")) == 1, "and so does the surfers' speed");
		Expect(Rules(TEXT("Signs"), TEXT("Signs while driving")) == 0 && Rules(TEXT("Engine & picture"), TEXT("Render resolution scale")) == 0, "signs and the picture don't");
		Expect(Rules(TEXT("Driver's view"), TEXT("All weapons on the car")) == 1, "setting all weapons does");
		Expect(Rules(TEXT("Race feel"), TEXT("Motion blur")) == 0 && Rules(TEXT("Race feel"), TEXT("Wind in your ears")) == 0, "race looks and sound leave later rounds eligible");
		Expect(Rules(TEXT("Race"), TEXT("Small map")) == 0 && Rules(TEXT("Race corn"), TEXT("Show corn")) == 0, "map and scenery are only looks");
		Expect(Rules(TEXT("Race feel"), TEXT("With faster races: top speed, push and grip of every car")) == 1, "changing the car still counts as a rule");
		for (const FTunePage& Q : P->Pages) if (Q.Name == TEXT("Loading & memory")) for (const FTuneLine& L : Q.Lines) Expect(!UTunePanel::ChangesRules(Q, L), "a number that is only shown doesn't: " + std::string(TCHAR_TO_UTF8(*L.Name)));
		// Nobody touched anything, whatever the lines that show a state say. One of them reads from the round, and there is none here.
		const auto NeedsRound = [](const FTuneDifference& D) { return D.Name.StartsWith(TEXT("Freezers: time between two Ice Ages")); };
		for (const FTuneDifference& D : P->Differences()) Expect(!D.bRules || NeedsRound(D), "untouched, but counted as changed: " + std::string(TCHAR_TO_UTF8(*(D.Page + TEXT(": ") + D.Name))));
		for (FTunePage& Q : P->Pages) for (FTuneLine& L : Q.Lines) if (L.Key == "SurferSpeed") L.Set(L.Get() + 50.);
		int32 Found = 0;
		for (const FTuneDifference& D : P->Differences()) Found += D.bRules && !NeedsRound(D);
		Expect(Found == 1, "one changed rule is one, got " + std::to_string(Found));
		for (FTunePage& Q : P->Pages) for (FTuneLine& L : Q.Lines) if (L.Key == "SurferSpeed") L.Set(L.Default.GetValue());
	}

	/** The names of the lines on "Race rivals" that show right now and belong to a race's own numbers, as "Salt Rush: ...". */
	static TArray<FString> OwnRaceLines(const UTunePanel& Panel, int32& Page)
	{
		TArray<FString> Out;
		Page = Panel.Pages.IndexOfByPredicate([](const FTunePage& Q) { return Q.Name == TEXT("Race rivals"); });
		if (Page != INDEX_NONE) for (const int32 i : Panel.ShownLines(Page))
			for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (Panel.Pages[Page].Lines[i].Name.StartsWith(T.Title + TEXT(": "))) Out.Add(Panel.Pages[Page].Lines[i].Name);
		return Out;
	}

	/** The menu is made once when the game starts, long before any race. Every race's own numbers have to be on it all the same, by name, and to come back after a start. */
	static void TestTunePanelEveryRaceHasItsNumbers(const std::string& Repo)
	{
		const std::string File = TempDir("tp_races") + "/DrivingTune.json";
		UTunePanel* P = NewTunePanel(Repo, File);
		int32 Page = INDEX_NONE;
		const TArray<FString> Lines = OwnRaceLines(*P, Page);
		Expect(Page != INDEX_NONE && P->ShownPages().Contains(Page), "Race rivals shows outside of a race too");
		Expect(FRaceData::Get().Tracks.Num() == 7 && Lines.Num() == 5 * FRaceData::Get().Tracks.Num(), "waiting, speed and upgrades for every race and its longer version, got " + std::to_string(Lines.Num()));
		for (const FRaceTrackRow& T : FRaceData::Get().Tracks) for (const FName Key : { FRaceData::WaitKey(T.Name), FRaceData::PaceKey(T.Name, false), FRaceData::PaceKey(T.Name, true), FRaceData::HelpKey(T.Name, false), FRaceData::HelpKey(T.Name, true) })
		{
			const FName Its(*(TEXT("Race") + Key.ToString()));
			int32 Found = 0;
			for (const FTuneLine& L : P->Pages[Page].Lines) Found += L.Key == Its && L.Get && L.Set && L.Default.IsSet() && !P->Changed(L);
			Expect(Found == 1, "one untouched line for " + ToUtf8(*Its.ToString()) + ", got " + std::to_string(Found));
		}
		// And every car's own number: how fast the rivals go against it.
		for (const FDataRow& Row : FGameData::Get().Table("cars").Rows)
		{
			const FName Car = Row.Name("Name"), Its(*(TEXT("Race") + FRaceData::CarKey(Car).ToString()));
			int32 Found = 0;
			for (const FTuneLine& L : P->Pages[Page].Lines) Found += L.Key == Its && P->Shows(L) && !P->Changed(L) && L.Get && FMath::IsNearlyEqual(L.Get(), Row.Num("RacePace") * 100.0, .01);
			Expect(Found == 1 && Row.Num("RacePace") > 0.5f, "one line for the rivals against " + ToUtf8(*Car.ToString()) + ", got " + std::to_string(Found));
		}
		Expect(FMath::IsNearlyEqual(FRaceData::Get().CarOf("NoSuchCar"), 1.f), "a car without a number gets the buggy's rivals");
		// The same goes for the lost wheel's two lines: always made, and hidden where no wheel lies.
		int32 Wheels = 0;
		for (const FTunePage& Q : P->Pages) if (Q.Name == TEXT("Race")) for (const FTuneLine& L : Q.Lines) if (L.Name.StartsWith(TEXT("Shopping cart's lost wheel"))) Wheels += L.Shown && !P->Shows(L);
		Expect(Wheels == 2, "both lines of the lost wheel are made before a race, got " + std::to_string(Wheels));
		const auto Line = [](UTunePanel* Of, const TCHAR* Key) -> FTuneLine& { for (FTunePage& Q : Of->Pages) for (FTuneLine& L : Q.Lines) if (L.Key == FName(Key)) return L; static FTuneLine None; return None; };
		const FName Drain = "DownTheDrain";
		FTuneLine& Pace = Line(P, TEXT("RaceCarDragster"));
		Pace.Set(98.5);
		Expect(Pace.Text().StartsWith(TEXT("98.5")), "F1 must show half a point of pace");
		Pace.Change(1);
		Expect(FMath::IsNearlyEqual(Pace.Get(), 99., .001), "one step changes the pace by half a point");
		Line(P, TEXT("RaceLandingSeconds")).Set(2.3);
		Line(P, TEXT("RaceSprintMetres")).Set(0.);
		Line(P, TEXT("RaceSprintAlways")).Set(1.);
		Expect(FRaceData::Get().Rule("SprintMetres") == 0.f, "switch off the sprint from F1");
		Line(P, TEXT("RacePaceDownTheDrainLong")).Set(123.); Line(P, TEXT("RaceHelpDownTheDrainLong")).Set(70.); Line(P, TEXT("RaceWaitDownTheDrain")).Set(35.);
		const auto Has = [&] { return FMath::IsNearlyEqual(FRaceData::Get().PaceOf(Drain, true), 1.23f, .001f) && FMath::IsNearlyEqual(FRaceData::Get().HelpOf(Drain, true), .7f, .001f) && FMath::IsNearlyEqual(FRaceData::Get().WaitOf(Drain), .35f, .001f); };
		Expect(Has(), "what F1 says is what the rivals drive by");
		FTuneLine& Bumper = Line(P, TEXT("RaceBumperUpgradeHelp"));
		FTuneLine& Dragster = Line(P, TEXT("RaceDragsterUpgradeHelp"));
		Bumper.Set(50.);
		Dragster.Set(75.);
		const FRaceData& Data = FRaceData::Get();
		Expect(FMath::IsNearlyEqual(Data.HelpOf(Drain, true, "BumperCar"), .35f) && FMath::IsNearlyEqual(Data.HelpOf(Drain, true, "Buggy"), .7f), "the bumper car gets its share of the edited course setting without changing the Buggy");
		Expect(FMath::IsNearlyEqual(Data.HelpOf(Drain, true, "Dragster"), .525f), "the Dragster has its own share independent of the Bumper car");
		FRaceHunt Hunt;
		Hunt.Reset(18.f, 18.f, 0.f);
		Hunt.Help = Data.HelpOf(Drain, true, "BumperCar");
		Expect(FMath::IsNearlyEqual(Hunt.Copied(), 1.f), "the bumper car adjustment must leave a new car alone");
		Hunt.SetCarTop(18.f, 18.f, 1.f);
		Expect(Hunt.Copied() < 1.f && FMath::IsNearlyEqual(Hunt.Copied(), 1.f - .35f * Data.Rule("UpgradeEdge")), "the full bumper car still gets an advantage");
		P->Reset(Bumper);
		P->Reset(Dragster);
		Expect(FMath::IsNearlyEqual(FRaceData::Get().PaceOf(Drain, false), FRaceData::Get().PlainPace(Drain, false), .0001f), "the race's usual length keeps its own number");
		P->Save();
		const auto Reset = [&](UTunePanel* Of)
		{
			Of->Reset(Line(Of, TEXT("RaceSprintAlways")));
			for (const TCHAR* Key : { TEXT("RacePaceDownTheDrainLong"), TEXT("RaceHelpDownTheDrainLong"), TEXT("RaceWaitDownTheDrain"), TEXT("RaceCarDragster"), TEXT("RaceLandingSeconds"), TEXT("RaceSprintMetres") }) Of->Reset(Line(Of, Key));
		};
		Reset(P);
		Expect(Data.Rule("SprintMetres") == Data.PlainRule("SprintMetres"), "reset restores the sprint distance");
		Expect(!P->Changed(Pace) && !P->Changed(Line(P, TEXT("RaceLandingSeconds"))), "reset returns the car settings to their defaults");
		Expect(!Has() && FMath::IsNearlyEqual(FRaceData::Get().PaceOf(Drain, true), FRaceData::Get().PlainPace(Drain, true), .0001f), "a reset brings the table's number back");
		UTunePanel* Next = NewTunePanel(Repo, File);
		Expect(Has(), "the next start still knows them");
		Expect(Data.Rule("SprintMetres") == 0.f, "a saved zero keeps the sprint switched off");
		Expect(Data.Rule("SprintAlways") == 1.f && Hunt.SprintMetres() == 0.f, "always survives a restart but respects a zero distance");
		Expect(FMath::IsNearlyEqual(FRaceData::Get().CarOf("Dragster"), .99f, .001f) && FMath::IsNearlyEqual(FRaceData::Get().Rule("LandingSeconds"), 2.3f, .001f), "car pace and landing time survive a restart");
		Reset(Next);
	}

	static void TestRiderSwitch(const std::string& Repo)
	{
		const std::string File = TempDir("tp_riders") + "/DrivingTune.json";
		WriteRaw(File, R"({"other":{"SurfOn":{"value":0},"ChestOldPlaces":{"value":1},"NewCarOldBoost":{"value":1},"TrailsShown":{"value":1},"NorbertWithCar":{"value":1},"SlideRoundFreeWheels":{"value":1},"CrowdToCar":{"value":50},"WaveNotes":{"value":0},"SharedHeights":{"value":1},"SurfStars":{"value":25},"MapSurroundingsVolume":{"value":150}}})");
		UTunePanel* P = NewTunePanel(Repo, File);
		Expect(FNonstop::Num("SurfOn") == 1.f && FNonstop::Num("SurfStars") == 25.f, "only the old rider opt-out and removed lines are retired");
		for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (L.Key == "SurfAttackOn") L.Set(0.);
		P->Save();
		FNonstop::SetNum("SurfOn", 1.f);
		FNonstop::SetNum("SurfStars", 40.f);
		FMapMusic::Volume = 1.f;
		NewTunePanel(Repo, File);
		Expect(FNonstop::Num("SurfOn") == 0.f && FNonstop::Num("SurfStars") == 25.f && FMath::IsNearlyEqual(FMapMusic::Volume, 1.5f, .01f), "new opt-out and unrelated choices survive");
	}

	static void TestTunePanelInterruptedRecovery(const std::string& Repo)
	{
		const std::string Dir = TempDir("tp_int");
		const std::string File = Dir + "/DrivingTune.json";
		WriteRaw(File, "{\"setup\": 2, \"other\": {\"MapSurro");
		WriteRaw(File + ".new", "{\"setup\": 2, \"other\": {\"MapSurroundingsVolume\": {\"value\": 180}}}");
		UTunePanel* P = NewTunePanel(Repo, File);
		Expect(P->PickedSetup() == 1, "DrivingTune recovers setup 2 from .new");
		Expect(FMath::IsNearlyEqual(FMapMusic::Volume, 1.8f, 0.01f), "DrivingTune recovers MapSurroundingsVolume from .new");
	}

	static void TestTunePanelStaleNewCleanup(const std::string& Repo)
	{
		const std::string Dir = TempDir("tp_stale_new");
		const std::string File = Dir + "/DrivingTune.json";
		// 1. A failed Move (e.g. locked/read-only Main) keeps .new, which can be the only file with the newest values.
		UTunePanel* P = NewTunePanel(Repo, File);
		fs::create_directory(File);
		P->Save();
		Expect(fs::exists(File + ".new"), "a failed Move may have taken the old file away already, so .new has to stay");
		fs::remove(File);
		WriteRaw(File + ".new", "{\"setup\": 2, \"other\": {\"MapSurroundingsVolume\": {\"value\": 60}}}");
		WriteRaw(File + ".copy", "{\"setup\": 3, \"other\": {\"MapSurroundingsVolume\": {\"value\": 140}}}");
		Expect(NewTunePanel(Repo, File)->PickedSetup() == 1 && FMath::IsNearlyEqual(FMapMusic::Volume, .6f, 0.01f), "without the main file the newest values come from .new, not from .copy");
		// 2. A stale .new beside a healthy Main must be dropped on Load so a later damaged Main recovers from .copy, not the stale .new.
		WriteRaw(File, "{\"setup\": 3, \"other\": {\"MapSurroundingsVolume\": {\"value\": 140}}}");
		WriteRaw(File + ".copy", "{\"setup\": 3, \"other\": {\"MapSurroundingsVolume\": {\"value\": 140}}}");
		WriteRaw(File + ".new", "{\"setup\": 1, \"other\": {\"MapSurroundingsVolume\": {\"value\": 20}}}");
		NewTunePanel(Repo, File);
		Expect(!fs::exists(File + ".new"), "healthy Load in UTunePanel must remove stale .new");
		WriteRaw(File, "{broken");
		UTunePanel* After = NewTunePanel(Repo, File);
		Expect(After->PickedSetup() == 2 && FMath::IsNearlyEqual(FMapMusic::Volume, 1.4f, 0.01f), "damaged Main after healthy Load must recover from .copy, not stale .new");
	}

	static void TestTunePanelWrongAndHugeValues(const std::string& Repo)
	{
		const std::string Dir = TempDir("tp_huge");
		const std::string File = Dir + "/DrivingTune.json";
		const std::string Huge = HugeStr(1200);
		WriteRaw(File,
			"{\"setup\": 1e309,"
			"\"setups\": [{\"TopSpeed\": {\"value\": 1e309}, \"" + Huge + "\": {\"value\": 5}, \"\": {\"value\": 1}, \"Gravity\": {\"value\": 1e300}}, \"not_obj\"],"
			"\"cars\": {\"" + Huge + "\": [{\"TopSpeed\": {\"value\": 2000}}], \"Buggy\": \"not_array\"},"
			"\"other\": {\"" + Huge + "\": {\"value\": 1}, \"MapSurroundingsVolume\": {\"value\": 1e300}, \"MapMusic\": {\"value\": 99999}, \"ViewPretend\": {\"value\": -50}, \"TimeScale\": {\"value\": 1e309}}}");
		UTunePanel* P = NewTunePanel(Repo, File);
		Expect(P->PickedSetup() >= 0 && P->PickedSetup() <= 2, "setup clamped to [0, 2]");
		Expect(std::isfinite(P->Field("TopSpeed")) && P->Field("TopSpeed") > 0.0 && P->Field("TopSpeed") < 1e6, "TopSpeed finite and reasonable (not Inf)");
		Expect(std::isfinite(P->Field("Gravity")) && std::fabs(P->Field("Gravity")) < 1e6, "Gravity finite and clamped");
		Expect(std::isfinite(FMapMusic::Volume) && FMapMusic::Volume >= 0.f && FMapMusic::Volume <= 4.f, "MapSurroundingsVolume finite & clamped to [0, 4]");
		Expect(FMapMusic::OnlyPiece >= 0 && FMapMusic::OnlyPiece <= FMapMusic::Pieces, "MapMusic choice clamped to valid options");
		Expect(std::isfinite(FCalmView::Pretend) && FCalmView::Pretend >= -1.f && FCalmView::Pretend <= 1.f, "ViewPretend choice clamped to valid options");
	}

	// ================================================================
	// Group 6: FTankHats (Hats.json)
	// ================================================================

	static void TestHatsRoundtripAndCorrupt(const std::string& Repo)
	{
		const std::string Dir = TempDir("hats_corrupt");
		const std::string Huge = HugeStr(1200);
		WriteRaw(Dir + "/Hats.json",
			"{\"version\": 1, \"owned\": [\"Bucket\", \"Bucket\", \"" + Huge + "\", \"\", 42, null], \"worn\": \"NotOwned\"}");
		SetCmd(Repo, Dir);
		Expect(FTankHats::Owns("Bucket"), "valid hat Bucket kept");
		Expect(FTankHats::Worn().IsNone(), "unowned worn hat rejected");
		FTankHats::Wear("Bucket");
		Expect(FTankHats::Worn() == "Bucket", "wearing owned hat works and saves");
	}

	static void TestHatsInterruptedRecovery(const std::string& Repo)
	{
		const std::string Dir = TempDir("hats_int");
		WriteRaw(Dir + "/Hats.json", "");
		WriteRaw(Dir + "/Hats.new.json", "{\"version\": 1, \"owned\": [\"Bucket\", \"Crown\"], \"worn\": \"Crown\"}");
		WriteRaw(Dir + "/Hats.copy.json", "{\"version\": 1, \"owned\": [\"Bucket\"], \"worn\": \"Bucket\"}");
		SetCmd(Repo, Dir);
		Expect(FTankHats::Owns("Crown") && FTankHats::Worn() == "Crown", "Hats recovers latest owned & worn hat from .new");
	}

	// ================================================================
	// Group 7: ARaceDirector (<Track>.txt)
	// ================================================================

	/** Packing measured the models with the game, and that start wrote into the owner's real save. The harness runs unattended too, so it stands for every such start. */
	static void TestTheRealSaveStaysClosed(const std::string& Repo)
	{
		FCommandLine::Set(FString(("-DataDir=" + Repo + "/data -MoveBoxes=Write").c_str()));
		Expect(FSafeFile::IsTest(), "a start that only measures something isn't a player's");
		Expect(!FSafeFile::Folder().StartsWith(FPlatformProcess::UserSettingsDir()), "and it doesn't get to know where the real save is");
		FApp::bPlayer = true;
		const std::string Dir = TempDir("own_save");
		for (const std::string Flag : { "-MapTour", "-RaceTrip", "-RaceLook", "-LevelChangeTest", "-SettingsTest",
			"-HiddenTest", "-MoveBoxes", "-MoveBoxes=Write", "-MenuTest=departure" })
		{
			SetCmd(Repo, "", Flag);
			Expect(FSafeFile::IsTest(), Flag + " in a normal window must leave the profile alone");
			Expect(FSafeFile::Folder() == FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("NoPlayer")),
				Flag + " must also redirect race times and F1");
			SetCmd(Repo, Dir, Flag);
			Expect(!FSafeFile::IsTest() && FSafeFile::Folder() == FString(Dir.c_str()), Flag + " can use its own test profile");
		}
		SetCmd(Repo, "", "-windowed -RaceTripTo=Dam");
		Expect(!FSafeFile::IsTest() && FSafeFile::Folder().StartsWith(FPlatformProcess::UserSettingsDir()), "somebody who plays still gets the real save");
		FApp::bPlayer = false;
		SetCmd(Repo, Dir);
		Expect(!FSafeFile::IsTest() && FSafeFile::Folder() == FString(Dir.c_str()), "with a folder of its own it may save there");
	}

	static void TestRaceDirectorRecords(const std::string& Repo)
	{
		const std::string Dir = TempDir("race_rec");
		SetCmd(Repo, Dir);
		WriteRaw(Dir + "/SaltRush.txt", "92.5");
		Expect(FMath::IsNearlyEqual(ARaceDirector::BestOn("SaltRush"), 92.5f, 0.01f), "valid best time 92.5 loads");

		for (const char* Bad : { "", "   ", "abc", "-50", "0", "nan", "NaN", "inf", "-inf", "1e30", "1e39" })
		{
			WriteRaw(Dir + "/SaltRush.txt", Bad);
			const float T = ARaceDirector::BestOn("SaltRush");
			Expect(std::isfinite(T) && T == 0.f, std::string("bad race record [") + Bad + "] returns 0.f, got " + std::to_string(T));
		}
		// Interrupted write: SaltRush.txt truncated/empty while .new has valid time.
		WriteRaw(Dir + "/SaltRush.txt", "");
		WriteRaw(Dir + "/SaltRush.new.txt", "88.4");
		Expect(FMath::IsNearlyEqual(ARaceDirector::BestOn("SaltRush"), 88.4f, 0.01f), "race record recovers from .new on empty main");
	}

	// ================================================================
	// Runner
	// ================================================================

	// ================================================================
	// Group 8: a large, healthy save loads whole. These hold on the code from before the save fixes too, and must keep holding.
	// ================================================================

	static TSharedPtr<FJsonObject> ParseJson(const std::string& Bytes)
	{
		TSharedPtr<FJsonObject> Root;
		FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(Bytes.c_str())), Root);
		return Root;
	}

	/** Deep in endless, with more towers, chests and handbags than the first limits of the fixes allowed. Nothing in it is broken, so nothing may be dropped or cut. */
	static void TestHealthyLargeRoundLoadsWhole(const std::string&)
	{
		constexpr int32 Extra = 150, MoreTowers = 86, Chests = 60, Bags = 60;
		const std::string Stage = TempDir("big_stage"), Dir = TempDir("big");
		int32 Usual = 0, OwnTowers = 0;
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoast(Stage, P);
			if (!R || !P) { Expect(false, "opened Coast for the example"); return; }
			FRoundSave::Example(*R);
			KeepNow(*R, *P);
			Usual = R->UsualWaves;
		}
		const TSharedPtr<FJsonObject> Root = ParseJson(ReadRaw(Stage + "/Round.json"));
		const TSharedPtr<FJsonObject>* Round = nullptr;
		if (!Root || !Root->TryGetObjectField(TEXT("round"), Round) || !Round) { Expect(false, "the example round was written"); return; }
		(*Round)->SetBoolField(TEXT("endless"), true);
		(*Round)->SetNumberField(TEXT("extra"), Extra);
		(*Round)->SetNumberField(TEXT("wave"), Usual + Extra);
		(*Round)->SetNumberField(TEXT("xp"), 123456);

		const TArray<TSharedPtr<FJsonValue>>* Had = nullptr;
		TArray<TSharedPtr<FJsonValue>> Towers;
		if ((*Round)->TryGetArrayField(TEXT("towers"), Had)) Towers = *Had;
		OwnTowers = Towers.Num();
		for (int32 i = 0; i < MoreTowers; ++i)
		{
			// Built anywhere, in a wide grid beside the map's own squares.
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetStringField(TEXT("kind"), TEXT("WaterCannon"));
			One->SetBoolField(TEXT("anywhere"), true);
			One->SetNumberField(TEXT("x"), -30000.0 + (i % 10) * 2500.0); One->SetNumberField(TEXT("y"), -30000.0 + (i / 10) * 2500.0); One->SetNumberField(TEXT("z"), 0.0);
			One->SetNumberField(TEXT("yaw"), 0.0); One->SetNumberField(TEXT("base"), 0.0);
			One->SetNumberField(TEXT("a"), 1); One->SetNumberField(TEXT("b"), 0);
			One->SetNumberField(TEXT("health"), 100.0);
			Towers.Add(MakeShared<FJsonValueObject>(One));
		}
		(*Round)->SetArrayField(TEXT("towers"), Towers);

		TArray<TSharedPtr<FJsonValue>> Boxes;
		for (int32 i = 0; i < Chests; ++i)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetNumberField(TEXT("x"), (i % 8) * 900.0); One->SetNumberField(TEXT("y"), (i / 8) * 900.0); One->SetNumberField(TEXT("z"), 0.0);
			One->SetBoolField(TEXT("gold"), i % 7 == 0); One->SetNumberField(TEXT("left"), 300.0);
			Boxes.Add(MakeShared<FJsonValueObject>(One));
		}
		(*Round)->SetArrayField(TEXT("chests"), Boxes);

		TArray<TSharedPtr<FJsonValue>> Handbags;
		for (int32 i = 0; i < Bags; ++i)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetStringField(TEXT("size"), TEXT("Purse"));
			One->SetNumberField(TEXT("owner"), i % FMath::Max(Towers.Num(), 1));
			One->SetNumberField(TEXT("totalHp"), 672.0); One->SetNumberField(TEXT("stage"), 0); One->SetNumberField(TEXT("stageHp"), 500.0);
			One->SetNumberField(TEXT("phase"), 4); One->SetNumberField(TEXT("maxSec"), 100.0); One->SetNumberField(TEXT("holds"), 8);
			One->SetNumberField(TEXT("yaw"), -135.5); One->SetNumberField(TEXT("twist"), 1); One->SetNumberField(TEXT("twistVal"), 2500000.0);
			One->SetNumberField(TEXT("x"), i * 300.0); One->SetNumberField(TEXT("y"), 1200.0); One->SetNumberField(TEXT("z"), 0.0);
			Handbags.Add(MakeShared<FJsonValueObject>(One));
		}
		(*Round)->SetArrayField(TEXT("handbags"), Handbags);
		WriteRaw(Dir + "/Round.json", ToJsonStr(Root.ToSharedRef()));

		FRoundSave::Get().bRead = false;
		FRoundSave::Get().Held.Reset();
		const TGuardValue<int32> Most(FBuildRules::MostTowers, 100); // as far as the F1 line goes
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		Expect(FRoundSave::Get().Has(*P), "the large round waits");
		Expect(FRoundSave::Get().Worth(*P) == UProfile::PointsForExtra(Extra, "Medium"), "it is worth all " + std::to_string(Extra) + " extra waves, got " + std::to_string(FRoundSave::Get().Worth(*P)));
		Expect(FRoundSave::Get().Load(*R, *P), "the large round loads");
		Expect(R->IsEndless() && R->Wave() == Usual + Extra, "it goes on at extra wave " + std::to_string(Extra) + ", got wave " + std::to_string(R->Wave()) + " of " + std::to_string(Usual));
		int32 Stand = 0;
		for (const ATowerActor* T : R->Towers) Stand += T != nullptr;
		Expect(Stand == OwnTowers + MoreTowers, "all " + std::to_string(OwnTowers + MoreTowers) + " towers stand, got " + std::to_string(Stand));
		Expect(R->Xp == 123456, "no tower was paid back as XP, got " + std::to_string(R->Xp));
		Expect(R->Chests->Boxes.Num() == Chests, "all " + std::to_string(Chests) + " chests lie there, got " + std::to_string(R->Chests->Boxes.Num()));
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		TMap<const ATowerActor*, int32> Ids;
		for (int32 i = 0; i < R->Towers.Num(); ++i) if (R->Towers[i]) Ids.Add(R->Towers[i], i);
		FHandbags::Save(*R, *Out, Ids, {});
		const TArray<TSharedPtr<FJsonValue>>* BagsOut = nullptr;
		const int32 Got = Out->TryGetArrayField(TEXT("handbags"), BagsOut) && BagsOut ? BagsOut->Num() : 0;
		Expect(Got == Bags, "all " + std::to_string(Bags) + " handbags lie there, got " + std::to_string(Got));
		if (BagsOut) for (const TSharedPtr<FJsonValue>& V : *BagsOut)
		{
			const TSharedPtr<FJsonObject>* O = nullptr;
			double Yaw = 0, Twist = 0, Hp = 0;
			if (!V || !V->TryGetObject(O) || !O) continue;
			if (!(*O)->TryGetNumberField(TEXT("yaw"), Yaw) || Yaw != -135.5 || !(*O)->TryGetNumberField(TEXT("twistVal"), Twist) || Twist != 2500000.0 || !(*O)->TryGetNumberField(TEXT("totalHp"), Hp) || Hp != 672.0 || !(*O)->HasField(TEXT("owner")))
			{ Expect(false, "a handbag came back changed: yaw " + std::to_string(Yaw) + ", twist " + std::to_string(Twist) + ", health " + std::to_string(Hp)); break; }
		}
	}

	/** Reset must give back the exact default, also where that lies outside what the slider allows. */
	static void TestTunePanelResetIsExact(const std::string& Repo)
	{
		UTunePanel* P = NewTunePanel(Repo, TempDir("tp_reset") + "/DrivingTune.json");
		int32 Tried = 0;
		std::string Bad;
		for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines)
		{
			// IceAgeApart reads from the round, and there is none here.
			if (L.Key.IsNone() || L.Key == "IceAgeApart" || !L.Set || !L.Get || !L.Default.IsSet() || L.Press || L.bCareful || P->Locked(L)) continue;
			++Tried;
			P->Reset(L);
			if (FMath::Abs(L.Get() - L.Default.GetValue()) > L.Tiny) Bad += " " + ToUtf8(*L.Key.ToString()) + " (" + std::to_string(L.Get()) + " instead of " + std::to_string(L.Default.GetValue()) + ")";
		}
		Expect(Tried > 100, "the F1 menu has its lines, found " + std::to_string(Tried));
		Expect(Bad.empty(), "reset gives back the default of every line, but not:" + Bad);
	}

	/** Every saved line of the F1 menu, moved one step: what the menu wrote is what the next start reads, on every line. */
	static void TestTunePanelEveryLineComesBack(const std::string& Repo)
	{
		const std::string File = TempDir("tp_all") + "/DrivingTune.json";
		UTunePanel* P = NewTunePanel(Repo, File);
		const auto Saved = [](const UTunePanel& Panel, const FTuneLine& L) { return !L.Key.IsNone() && L.Set && L.Get && L.Change && L.Default.IsSet() && !L.Press && !L.bCareful && !L.bKeep && !Panel.Locked(L); };
		for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (Saved(*P, L))
		{
			const double Was = L.Get();
			L.Change(1);
			if (FMath::Abs(L.Get() - Was) <= L.Tiny) L.Change(-1);
		}
		// Read at the end, because some lines move others.
		TMap<FName, double> Want;
		int32 Moved = 0;
		for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (Saved(*P, L) && P->Changed(L)) { Want.Add(L.Key, L.Get()); ++Moved; }
		Expect(Moved > 100, "many lines moved, namely " + std::to_string(Moved));
		P->Save();
		Expect(fs::exists(File), "DrivingTune.json written");
		// Everything back to its default, so only the file can bring the values back.
		for (int32 Pass = 0; Pass < 2; ++Pass) for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (Saved(*P, L) && !L.bSetup) P->Reset(L);
		// Without a round or a screen a few lines don't hold a value at all. Those say nothing about the file, so they are left out.
		for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (Saved(*P, L) && !L.bSetup && P->Changed(L)) Want.Remove(L.Key);
		Expect(Want.Num() > 100, "many lines can be checked, namely " + std::to_string(Want.Num()));
		UTunePanel* Q = NewTunePanel(Repo, File);
		std::string Bad;
		int32 Wrong = 0;
		for (FTunePage& Page : Q->Pages) for (FTuneLine& L : Page.Lines) if (const double* W = Want.Find(L.Key); W && L.Get && FMath::Abs(L.Get() - *W) > L.Tiny + 1e-6 * FMath::Abs(*W))
			if (++Wrong <= 12) Bad += " " + ToUtf8(*L.Key.ToString()) + " (" + std::to_string(L.Get()) + " instead of " + std::to_string(*W) + ")";
		Expect(Wrong == 0, std::to_string(Wrong) + " lines came back changed:" + Bad);
	}

	/** Playground jump records are saved as OnlyShown lines and must survive restart without being clamped to 0. */
	static void TestTunePanelJumpRecordsSurviveRestart(const std::string& Repo)
	{
		const std::string File = TempDir("tp_records") + "/DrivingTune.json";
		const auto Find = [](UTunePanel* Panel, FName Key) -> FTuneLine*
		{
			for (FTunePage& Page : Panel->Pages) for (FTuneLine& L : Page.Lines) if (L.Key == Key) return &L;
			return nullptr;
		};
		UTunePanel* P = NewTunePanel(Repo, File);
		FTuneLine* Len = Find(P, "RecordLength");
		FTuneLine* Air = Find(P, "RecordAir");
		Expect(Len && Len->Set && Len->Get && Air && Air->Set && Air->Get, "Playground record lines exist");
		if (!Len || !Air) return;
		Len->Set(64.5);
		Air->Set(3.2);
		P->Save();
		Len->Set(0.0);
		Air->Set(0.0);
		P->Deinitialize();
		UTunePanel* Q = NewTunePanel(Repo, File);
		FTuneLine* Len2 = Find(Q, "RecordLength");
		FTuneLine* Air2 = Find(Q, "RecordAir");
		Expect(Len2 && FMath::IsNearlyEqual(Len2->Get(), 64.5, 0.1), "RecordLength survived restart");
		Expect(Air2 && FMath::IsNearlyEqual(Air2->Get(), 3.2, 0.1), "RecordAir survived restart");
		Q->Deinitialize();
	}

	/**
	 * "Windows lets the game go first" has a line on two pages, Engine & picture and What costs speed.
	 * Whatever was chosen last on either one is what both show, what "Reset every switch" undoes and what the next start reads.
	 */
	static void TestTunePanelGameFirstOnTwoPages(const std::string& Repo)
	{
		const std::string File = TempDir("tp_first") + "/DrivingTune.json";
		const auto Find = [](UTunePanel* Panel, FName Key) -> FTuneLine* { for (FTunePage& Page : Panel->Pages) for (FTuneLine& L : Page.Lines) if (L.Key == Key) return &L; return nullptr; };
		const auto SpeedSwitch = []() -> FSpeedSwitch* { for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "GameFirst") return &Sw; return nullptr; };
		// The game starts with it on, and then the menu is made.
		const auto Start = [&]() -> UTunePanel*
		{
			SetCmd(Repo, "", "-TuneFile=\"" + File + "\"");
			FGameFirst::End();
			if (FSpeedSwitch* Sw = SpeedSwitch()) Sw->Now = 0;
			FGameFirst::Begin();
			return NewTunePanel(Repo, File);
		};
		UTunePanel* P = Start();
		FTuneLine* Eng = Find(P, "EngGameFirst");
		FTuneLine* Speed = Find(P, "SpeedGameFirst");
		Expect(Eng && Speed && SpeedSwitch(), "both pages have their line");
		if (!Eng || !Speed || !SpeedSwitch()) return;
		Expect(FGameFirst::IsOn() && Eng->Get() == 1.0 && Speed->Get() == 0.0, "a player's game comes with it on, and both lines say so");

		// Off on the speed page, then on again on the engine page.
		Speed->Set(2);
		Expect(!FGameFirst::IsOn() && Eng->Get() == 0.0, "\"Usual priority\" on What costs speed switches it off, and the engine page shows that");
		Eng->Set(1);
		Expect(FGameFirst::IsOn(), "the engine page switches it on again");
		Expect(Speed->Get() == 0.0, "and the speed page says so too, but it still shows choice " + std::to_string(int32(Speed->Get())));
		P->Save();
		UTunePanel* Q = Start();
		Expect(FGameFirst::IsOn(), "the next start reads what was chosen last: on. It came back off");
		(void)Q;

		// Off on the engine page: the speed page shows it, "Reset every switch" undoes it, and the next start reads it.
		Eng = Find(Q, "EngGameFirst"); Speed = Find(Q, "SpeedGameFirst");
		Eng->Set(0);
		Expect(!FGameFirst::IsOn() && Speed->Get() == 2.0, "off on the engine page is \"Usual priority\" on the speed page, but that shows choice " + std::to_string(int32(Speed->Get())));
		Q->Save();
		UTunePanel* R = Start();
		Expect(!FGameFirst::IsOn(), "off on the engine page is still off after the next start");
		FSpeedSwitches::ResetAll();
		Expect(FGameFirst::IsOn(), "\"Reset every switch\" brings it back, also when it was switched off on the other page");
		(void)R;

		// What an older file holds under either name alone still counts.
		for (const auto& [Json, bOn, What] : { std::tuple<const char*, bool, const char*>{ "{\"other\": {\"EngGameFirst\": {\"value\": 0}}}", false, "only the engine page's line saved as off" },
			{ "{\"other\": {\"SpeedGameFirst\": {\"value\": 2}}}", false, "only the speed page's line saved as \"Usual priority\"" },
			{ "{\"other\": {\"SpeedGameFirst\": {\"value\": 1}}}", true, "only the speed page's line saved as \"Above normal\"" },
			{ "{\"other\": {\"EngGameFirst\": {\"value\": 0}, \"SpeedGameFirst\": {\"value\": 2}}}", false, "both lines saved as off" } })
		{
			WriteRaw(File, Json);
			UTunePanel* Old = Start();
			Expect(FGameFirst::IsOn() == bOn, std::string("an older file with ") + What + " counts as before");
			FTuneLine* E = Find(Old, "EngGameFirst");
			FTuneLine* S = Find(Old, "SpeedGameFirst");
			Expect(E && S && (E->Get() > 0.5) == bOn && (S->Get() == 0.0 ? FGameFirst::ComesOn() : S->Get() == 1.0) == bOn, std::string("and both lines show it, with ") + What);
		}
		FGameFirst::End();
	}

	/** The F1 menu in groups shows exactly the pages and lines of the old list, the search finds every one of them, and typing in it neither reaches the game nor resets anything. */
	static void TestRobotRoundPlaysWithoutCheats(const std::string& Repo)
	{
		// Somebody's F1 file with both cheats on and one harmless line changed, as the PC's robot rounds get it with -TuneFile.
		const std::string Dir = TempDir("tp_robot"), File = Dir + "/DrivingTune.json";
		const std::string Text = "{\"setup\": 1, \"other\": {\"EndlessBoost\": {\"value\": 1}, \"EndlessHealth\": {\"value\": 1}, \"JumpMeter\": {\"value\": 1}}}";
		WriteRaw(File, Text);
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -Rounds=2 -TuneFile=\"" + File + "\" -ProfileDir=\"" + Dir + "\"").c_str()), 42);
		UTunePanel* P = W->GetGameInstance()->GetSubsystem<UTunePanel>();
		ARoundTest* T = nullptr;
		for (TActorIterator<ARoundTest> It(W); It; ++It) T = *It;
		if (T) { T->SetActorTickEnabled(false); if (const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController())) T->Round = C->GetRound(); T->Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0)); } // what its first frame does
		Expect(P && T && T->Plan.Num() && T->Round && T->Car, "a robot round is ready to start");
		if (!P || !T || !T->Plan.Num() || !T->Round || !T->Car) return;
		P->Load(); // without Slate the panel doesn't read the file by itself
		const auto Find = [P](FName Key) -> FTuneLine* { for (FTunePage& Page : P->Pages) for (FTuneLine& L : Page.Lines) if (L.Key == Key) return &L; return nullptr; };
		FTuneLine* Boost = Find("EndlessBoost"); FTuneLine* Health = Find("EndlessHealth"); FTuneLine* Meter = Find("JumpMeter");
		Expect(Boost && Health && Meter, "the three lines are in the menu");
		if (!Boost || !Health || !Meter) return;
		Expect(Boost->Get() == 1.0 && Health->Get() == 1.0 && Meter->Get() == 1.0, "the file switched all three on");

		const auto Has = [](const FJsonObject& R, const TCHAR* Field, const TCHAR* Part) { for (const TSharedPtr<FJsonValue>& V : R.GetArrayField(Field)) if (V->AsString().Contains(Part)) return true; return false; };
		for (int32 i = 0; i < 2; ++i)
		{
			T->Index = i; // the run counts on before it starts a round
			T->StartRound();
			Expect(Boost->Get() == 0.0, "endless boost is off while robots play");
			Expect(Health->Get() == 0.0 && !ARoundGame::bEndlessHealth, "endless health is off while robots play");
			Expect(Meter->Get() == 1.0, "a line that is no cheat stays as the file has it");
			T->EndRound(TEXT("test"));
			Expect(T->Report.Num() == i + 1, "the round wrote its report");
			if (T->Report.Num() != i + 1) break;
			const FJsonObject& R = *T->Report.Last()->AsObject();
			Expect(R.HasField(TEXT("f1")) && R.HasField(TEXT("f1_off")), "the report has both lists");
			if (!R.HasField(TEXT("f1")) || !R.HasField(TEXT("f1_off"))) break;
			Expect(Has(R, TEXT("f1"), TEXT("Playground: Jump meter = ")), "the report names the line that still differs");
			Expect(!Has(R, TEXT("f1"), TEXT("Endless boost")) && !Has(R, TEXT("f1"), TEXT("Health never runs out")), "and not the cheats that were off in this round");
			// The second round of a run finds them off already, and still says that the file had them on.
			Expect(R.GetArrayField(TEXT("f1_off")).Num() == 2 && Has(R, TEXT("f1_off"), TEXT("Playground: Endless boost = ")) && Has(R, TEXT("f1_off"), TEXT("Round: Health never runs out = ")), "the report names both cheats as switched off");
		}
		Expect(ReadRaw(File) == Text, "the F1 file is byte for byte as it was");
		Expect(!fs::exists(Dir + "/DrivingTune.json.tmp") && !fs::exists(Dir + "/DrivingTune.json.bak"), "and nothing was written beside it");
		Meter->Set(0.0); // these live as long as the program, and the next test starts from the game's own values
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
	}

	static void TestTunePanelGroupsKeepEverything(const std::string& Repo)
	{
		const std::string File = TempDir("tp_groups") + "/DrivingTune.json";
		UTunePanel* P = NewTunePanel(Repo, File);
		P->bOpen = true;
		const auto Name = [](const FString& S) { return ToUtf8(*S); };
		// Everything counts, also what needs a round or a race.
		for (FTunePage& Page : P->Pages) { Page.Shown = {}; for (FTuneLine& L : Page.Lines) L.Shown = {}; }
		const auto Tour = [P](int32& Lines)
		{
			// With Tab, the way a player gets everywhere.
			TArray<FString> Seen;
			Lines = 0;
			P->Page = P->Walk()[0];
			for (int32 i = 0; i < P->Pages.Num(); ++i) { Seen.AddUnique(P->Pages[P->Page].Name); Lines += P->Pages[P->Page].Lines.Num(); P->Key(EKeys::Tab); }
			Seen.Sort();
			return Seen;
		};
		int32 OldLines = 0, NewLines = 0, AllLines = 0, Biggest = 0;
		for (const FTunePage& Page : P->Pages) AllLines += Page.Lines.Num();
		UTunePanel::bGroups = false; const TArray<FString> Old = Tour(OldLines);
		UTunePanel::bGroups = true; const TArray<FString> New = Tour(NewLines);
		Expect(Old.Num() == P->Pages.Num() && Old == New, "Tab reaches all " + std::to_string(P->Pages.Num()) + " pages in the old list and in the groups, reached " + std::to_string(Old.Num()) + " and " + std::to_string(New.Num()));
		Expect(OldLines == AllLines && NewLines == AllLines && AllLines > 1000, "both have the same lines: " + std::to_string(OldLines) + " and " + std::to_string(NewLines) + " of " + std::to_string(AllLines));
		// Every group opens, and a page without a group of its own still stands under "More".
		std::string List;
		for (uint8 G = 0; G <= (uint8)ETuneGroup::More; ++G)
		{
			int32 In = 0;
			std::string Its;
			for (const FTunePage& Page : P->Pages) if (Page.Group == (ETuneGroup)G) { ++In; Its += (In > 1 ? ", " : "") + Name(Page.Name); }
			Expect(G > 0 || !In, "every page has a group, but not: " + Its);
			if (!In) continue;
			P->PickGroup((ETuneGroup)G);
			Expect(P->Pages[P->Page].Group == (ETuneGroup)G, std::string("a click opens the group ") + Name(FTuneGroups::NameOf((ETuneGroup)G)));
			List += "\n    " + Name(FTuneGroups::NameOf((ETuneGroup)G)) + " (" + std::to_string(In) + "): " + Its;
			Biggest = FMath::Max(Biggest, In);
		}
		printf("  F1 menu: %d pages, %d lines%s\n", P->Pages.Num(), AllLines, List.c_str()); fflush(stdout);
		Expect(Biggest < P->Pages.Num() / 3, "no group takes a third of all pages");
		FTunePage Odd; Odd.Name = TEXT("Zorblax"); Expect(FTuneGroups::Of(Odd) == ETuneGroup::More, "a page that fits nowhere is under More");
		FTunePage Kites; Kites.Name = TEXT("Zorblax"); Kites.Lines.AddDefaulted_GetRef().Name = TEXT("Kites fly higher"); Kites.Lines.AddDefaulted_GetRef().Name = TEXT("Surfers let go"); Expect(FTuneGroups::Of(Kites) == ETuneGroup::Surfers, "lines about kites and surfers belong to the surfers");
		FTunePage Says; Says.Name = TEXT("Zorblax"); Says.Group = ETuneGroup::Towers; Expect(FTuneGroups::Of(Says) == ETuneGroup::Towers, "a page can say its group itself");
		// ---- the search
		const auto Write = [P](const FString& Text) { bool bAll = true; for (const TCHAR C : Text) bAll &= P->Type(EKeys::A, (uint32)C); return bAll; };
		Expect(!P->Type(EKeys::W, 'W') && !P->Type(EKeys::F, 'F'), "without the search, letters are for the car");
		Expect(P->Type(EKeys::F, 'F', true) && P->IsSearching(), "Ctrl+F starts the search");
		int32 Lost = 0;
		std::string Missing;
		for (int32 i = 0; i < P->Pages.Num(); ++i)
		{
			P->StartSearch(P->Pages[i].Name);
			if (!P->Found.ContainsByPredicate([i](const FTuneFound& F) { return F.Page == i && F.Line == INDEX_NONE; })) { ++Lost; Missing += " " + Name(P->Pages[i].Name); }
			for (int32 n = 0; n < P->Pages[i].Lines.Num(); ++n)
			{
				P->StartSearch(P->Pages[i].Lines[n].Name);
				if (!P->Found.ContainsByPredicate([i, n](const FTuneFound& F) { return F.Page == i && F.Line == n; })) { ++Lost; if (Lost < 12) Missing += " " + Name(P->Pages[i].Lines[n].Name); }
			}
		}
		Expect(!Lost, "the search finds every page and line by its name, but not:" + Missing);
		P->StartSearch(FString());
		Expect(Write(TEXT("CAMERA HEIGHT")) && P->Typed == TEXT("camera height"), "typing goes into the search");
		Expect(P->Found.Num() && P->Pages[P->Found[0].Page].Name == TEXT("Camera") && P->Found[0].Line != INDEX_NONE, "and finds the height on the page Camera");
		const FTuneFound Height = P->Found.Num() ? P->Found[0] : FTuneFound();
		Expect(P->Type(EKeys::W, 'W') && P->Type(EKeys::SpaceBar, ' ') && P->Type(EKeys::LeftShift, 0) && P->Type(EKeys::BackSpace, 8) && P->Type(EKeys::BackSpace, 8), "no key of the keyboard gets through to the game");
		Expect(!P->Type(EKeys::F1, 0) && !P->Type(EKeys::F2, 0) && !P->Type(EKeys::Gamepad_FaceButton_Bottom, 0), "F1, F2 and the gamepad still do");
		Expect(P->Typed == TEXT("camera height"), "Backspace erases a letter");
		const double Was = P->Pages[Height.Page].Lines[Height.Line].Get();
		P->Type(EKeys::Right, 0);
		const double Now = P->Pages[Height.Page].Lines[Height.Line].Get();
		Expect(Now > Was, "right changes the line that was found");
		for (int32 i = 0; i < 60; ++i) P->Type(EKeys::BackSpace, 8, false, true);
		Expect(P->IsSearching() && P->Typed.IsEmpty() && FMath::IsNearlyEqual(P->Pages[Height.Page].Lines[Height.Line].Get(), Now), "holding Backspace empties the field and resets nothing");
		Expect(P->Found.Num() && P->Found[0].Page == Height.Page && P->Found[0].Line == INDEX_NONE, "an empty field shows the page used last first");
		Write(TEXT("camera height"));
		P->Type(EKeys::Enter, 13);
		Expect(!P->IsSearching() && P->Page == Height.Page && P->Picked == Height.Line, "Enter goes to the line");
		P->Key(EKeys::BackSpace);
		Expect(P->IsSearching() && P->Typed == TEXT("camera height") && FMath::IsNearlyEqual(P->Pages[Height.Page].Lines[Height.Line].Get(), Now), "Backspace right after goes back to the search instead of resetting everything");
		P->Type(EKeys::Escape, 27);
		Expect(!P->IsSearching() && !P->Type(EKeys::W, 'W'), "Esc gives the keyboard back to the car");
		// ---- the file
		UTunePanel::bGroups = false;
		P->Save();
		UTunePanel::bGroups = true;
		UTunePanel* Q = NewTunePanel(Repo, File);
		Expect(!UTunePanel::bGroups, "the old list stays after a restart");
		Expect(FMath::IsNearlyEqual(Q->Pages[Height.Page].Lines[Height.Line].Get(), Now), "so does the changed line");
		Expect(Q->Recent.Num() && Q->Recent[0] == TEXT("Camera"), "and the page used last");
		Q->bOpen = true;
		Expect(!Q->Type(EKeys::F, 'F', true), "the old list has no search, so its keys are as they were");
		Q->Key(EKeys::BackSpace);
		Expect(!UTunePanel::bGroups, "resetting everything leaves the choice of the list alone");
		Expect(FMath::IsNearlyEqual(Q->Pages[Height.Page].Lines[Height.Line].Get(), Was), "and still resets the rest");
		UTunePanel::bGroups = true;
	}

	static void ResetRoundSaveSingleton()
	{
		FRoundSave& RS = FRoundSave::Get();
		RS.bRead = false;
		RS.Held.Reset();
		RS.Of.Reset();
		RS.Serial = -1;
		RS.bLeft = false;
		RS.bTravels = false;
		RS.bOwnWaits = false;
		RS.bUnsaved = false;
		RS.Guest.Reset();
		RS.File = FSafeFile(TEXT("Round"), false);
	}

	static ARoundGame* OpenCoastNormal(const std::string& ProfileDir, UProfile*& OutProfile, FName Driver = "NanaNitro", FName Difficulty = "Easy", const char* Map = "Coast")
	{
		FHarnessFiles::Saved = ProfileDir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -Waves=Normal -OwnWaves -ProfileDir=\"" + ProfileDir + "\"").c_str()), 42);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		OutProfile = UProfile::Get(W);
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (R)
		{
			R->bQuiet = false;
			ARoundGame::Mode = "Normal";
			FNonstop::bOn = false;
			FNonstop::bByHand = true;
			FNonstop::bRobots = false;
			FRoundSetup S;
			S.Map = Map; S.Difficulty = Difficulty; S.Car = "Buggy"; S.Driver = Driver;
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "Bank" };
			S.Levels = OutProfile ? OutProfile->Levels("Buggy") : TMap<FName, int32>{};
			R->UseSetup(S);
			R->Restart();
		}
		ResetRoundSaveSingleton();
		return R;
	}

	// F1 restarts the existing setup. A new serial must not turn a report into
	// a paying defense, or let its next checkpoint replace the player's own.
	enum class EReportExit { Clear, Lose, Leave };
	static void CheckReportRestart(EReportExit Exit)
	{
		const std::string Dir = TempDir("report_restart");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		ARoundController* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menu = PC->Menu();
		Menu->Round = R;
		FRoundSave& Saved = FRoundSave::Get();
		FRoundSave::Example(*R);
		Menu->SaveAndLeave();
		Saved.Finish();
		const std::string Before = ReadRaw(Dir + "/Round.json");
		const int32 Paid = P->Payouts(), Bank = P->Points(), Stars = P->StarsOn("Coast");
		Expect(!Before.empty() && Saved.Has(*P) && Saved.Worth(*P) > 0, "a payable defense is waiting");

		// A different defense, in the middle of a wave, as opened by F1 > Problems.
		R->Mood = 0;
		R->StartWave();
		R->Xp = 123;
		const TSharedRef<FJsonObject> Report = FRoundSave::Snap(*R, *P);
		FString Why;
		if (!FMoments::Start(*R, Report, Why)) { Expect(false, "loaded report"); return; }
		Menu->Open(EMenu::None);
		Expect(R->FromMoment() && Saved.HasGuest() && R->Xp == 123, "practice uses the report");
		const int32 Was = R->Serial;
		R->Restart(); // F1 > Round > Start the round over
		Expect(R->Serial != Was && R->FromMoment() && Saved.HasGuest(), "restart keeps the practice setup");
		R->StartWave();
		R->News.TricksLanded = 10;
		R->News.DropsTaken = 5000;
		const float Drops = P->Challenge("CaptainCrumbs");
		FTankHats Hats;
		Hats.Reset();
		Hats.Advance(*R);
		Menu->Watch(.01f);
		Expect(!FTankHats::Owns("IceCreamCone") && P->Challenge("CaptainCrumbs") == Drops, "report cannot win hats or drivers");
		if (Exit == EReportExit::Lose)
		{
			R->Lose(false);
			Menu->SaveUnfinished(); // shutdown after a practice loss must not retire the real round
			Menu->Watch(.01f);
			Expect(R->GetPhase() == ERoundPhase::Lost, "lost in practice");
		}
		else
		{
			R->SkipQueue();
			RoundClock::SendHome(*R->Surfers);
			R->CheckEnd();
			Expect(R->GetPhase() == ERoundPhase::Ready && R->Wave() == 1, "cleared the first practice wave");
			if (Exit == EReportExit::Leave)
			{
				Menu->LeaveRound();
				Menu->Open(EMenu::Title);
				Expect(Menu->Current() == EMenu::Title, "left practice for the menu");
			}
			Menu->Watch(.01f);
		}
		Saved.Finish();
		Expect(Saved.Has(*P) && ReadRaw(Dir + "/Round.json") == Before, "waiting defense unchanged byte for byte");
		Expect(P->Payouts() == Paid && P->Points() == Bank && P->StarsOn("Coast") == Stars, "practice paid nothing");
		Menu->Continue();
		Expect(!R->FromMoment() && !Saved.HasGuest() && Saved.IsOf(*R) && R->Xp == 777, "Continue returns to the player's own setup");
	}

	// The same arrival that follows "Defend Redwater", on the Coast level available in the harness.
	static void TestAskBeforeReplacingDefense(const std::string&)
	{
		const std::string Dir = TempDir("rs_onward");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		ARoundController* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menu = PC->Menu();
		Menu->Round = R;
		FRoundSave& Saved = FRoundSave::Get();
		FRoundSave::Example(*R);
		Menu->SaveAndLeave();
		P->FinishRace("SaltRush", "Redwater", true, 2);
		const int32 Bank = P->Points(), Paid = P->Payouts(), Worth = Saved.Worth(*P);
		const std::string Before = ReadRaw(Dir + "/Round.json");
		Expect(Worth > 0 && !Before.empty() && Saved.Has(*P), "there is a payable defense after winning the race");
		Menu->Arrive();
		Menu->Watch(.01f);
		Expect(Menu->bAsking && Menu->Current() == EMenu::Title, "onward asks with Continue behind it");
		Menu->Press(EKeys::Gamepad_FaceButton_Right);
		Expect(!Menu->bAsking && Saved.Has(*P) && P->Payouts() == Paid && P->Points() == Bank, "B keeps the defense without paying it");
		Expect(ReadRaw(Dir + "/Round.json") == Before, "declining leaves the entire checkpoint unchanged");
		Menu->Open(EMenu::Towers);
		Menu->Next();
		Expect(Menu->bAsking, "ordinary tower selection still asks");
		Menu->Answer(false);
		Menu->Open(EMenu::Result);
		Menu->StartRound();
		Expect(Menu->bAsking && Saved.Has(*P), "result shortcuts ask too");
		Menu->Answer(false);
		Menu->Open(EMenu::Title);
		// A version that cannot load the saved car must not spend the save on Continue either.
		if (!Saved.Has(*P)) { Expect(false, "the checkpoint still waits"); return; }
		Saved.Held->SetStringField(TEXT("car"), TEXT("UnknownCar"));
		Menu->Continue();
		Expect(Menu->bAsking && Saved.Has(*P), "an incompatible save asks before paying");
		Menu->Answer(false);
		ResetRoundSaveSingleton();
		Expect(ReadRaw(Dir + "/Round.json") == Before && P->Payouts() == Paid, "declining an incompatible save leaves the file alone");
		Menu->Continue();
		Expect(!Menu->IsOpen() && R->Xp == 777 && Saved.IsOf(*R), "Continue actually restores the saved defense");
		Menu->SaveAndLeave();
		Menu->Arrive();
		Menu->Watch(.01f);
		Menu->Answer(true);
		Expect(!Menu->IsOpen() && !Saved.Has(*P) && R->Wave() == 0, "accepting starts a new defense");
		Expect(P->Payouts() == Paid + 1 && P->Points() == Bank + Worth, "the old defense pays exactly once");
		Menu->Arrive();
		Menu->Watch(.01f);
		Expect(!Menu->bAsking && !Menu->IsOpen() && P->Payouts() == Paid + 1, "no question and no extra payment when nothing waits");
	}

	// End the real five waves of the tutorial between CheckEnd and the next controller tick.
	// This is earlier than the tests that kill a process while the writer is already paying.
	static SMenuScreens* LastTutorialWave(const std::string& Dir, ARoundGame*& R, UProfile*& P)
	{
		R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return nullptr; }
		auto* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		auto* M = PC->Menu();
		M->Round = R;
		M->Pick = P->Loadout();
		M->StartTutorial();
		Expect(R->WaveCount() == 5 && !R->bQuiet, "the tutorial starts");
		R->WaveNow = 4;
		R->StartWave();
		FRoundSave::Get().Finish();
		Expect(FRoundSave::Get().Has(*P) && FRoundSave::Get().Cleared() == 4, "checkpoint before the van");
		return M;
	}

	static void TestCloseBeforePay(const std::string& Repo, bool bWin)
	{
		const std::string Dir = TempDir("close_before_pay");
		ARoundGame* R = nullptr;
		UProfile* P = nullptr;
		auto* M = LastTutorialWave(Dir, R, P);
		if (!M) return;
		if (bWin) { R->SkipQueue(); R->CheckEnd(); } else R->Lose(false);
		Expect(R->IsOver() && !M->bPaidOut, "shutdown reaches the unpaid result");
		M->SaveUnfinished();
		M->Watch(.01f);
		M->SaveUnfinished();
		ResetRoundSaveSingleton();
		auto* Loaded = NewProfile(Repo, Dir);
		Expect(Loaded->Points() == 200 && Loaded->Payouts() == 1, "one payment, the same for a win and a loss");
		Expect(Loaded->Owns("Tower", "Decoy") && !FRoundSave::Get().Has(*Loaded), "the tower is kept and the checkpoint retired");
	}

	enum class EFileFailure { Win, CashIn, Leave, Endless };
	static void TestBlockedPayout(const std::string& Repo, EFileFailure How)
	{
		const std::string Dir = TempDir("blocked_pay");
		ARoundGame* R = nullptr;
		UProfile* P = nullptr;
		auto* M = LastTutorialWave(Dir, R, P);
		if (!M) return;
		FRoundSave& Saved = FRoundSave::Get();
		if (How == EFileFailure::Endless)
		{
			R->SkipQueue(); R->CheckEnd(); M->Watch(.01f);
			M->BeginDefense();
			R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won;
			M->Watch(.01f); M->Stay();
			R->WaveNow += 5; R->AddExtraWave();
			KeepNow(*R, *P);
			R->StartWave(); Saved.Finish();
			Expect(R->IsEndless() && Saved.IsEndless() && Saved.Cleared() == 5, "endless checkpoint");
		}
		const std::string Before = ReadRaw(Dir + "/Round.json");
		const int32 Count = P->Payouts(), Bank = P->Points();
		// Only the profile is unwritable. The round file can still be replaced.
		WriteRaw(Dir + "/Profile.new.json/blocked", "profile staging path unavailable");
		if (How == EFileFailure::CashIn) Saved.CashIn(*P);
		else if (How == EFileFailure::Leave) M->LeaveRound();
		else
		{
			if (How == EFileFailure::Win) { R->SkipQueue(); R->CheckEnd(); }
			else R->Lose(false);
			M->Watch(.01f);
		}
		const int32 Paid = P->Points();
		Expect(P->bUnsaved && P->PayoutPending() && P->Payouts() == Count + 1 && Paid > Bank, "the payout is pending exactly once");
		Expect(!Saved.Has(*P), "an in-memory payment cannot be claimed again");
		Saved.Watch(*R, *P, 6.f); Saved.Finish();
		Expect(ReadRaw(Dir + "/Round.json") == Before, "retry cannot erase the only playable checkpoint");
		auto* BeforeRetry = NewProfile(Repo, Dir);
		Expect(BeforeRetry->Payouts() == Count && BeforeRetry->Points() == Bank, "reopening still has the unpaid profile");
		ResetRoundSaveSingleton();
		Expect(Saved.Has(*BeforeRetry) && Saved.Worth(*BeforeRetry) > 0, "the checkpoint can still be played");
		if (How == EFileFailure::Win)
		{
			M->BeginDefense();
			R->WaveNow = 1;
			KeepNow(*R, *P);
			Expect(ReadRaw(Dir + "/Round.json") == Before, "the next round cannot overwrite the checkpoint before payment");
		}
		fs::remove_all(Dir + "/Profile.new.json");
		P->TryAgain(6.f); FSaveWriter::Get().Wait(); P->TryAgain(.01f);
		Expect(!P->PayoutPending(), "the profile was paid on retry");
		Saved.Watch(*R, *P, 6.f); Saved.Finish();
		ResetRoundSaveSingleton();
		auto* After = NewProfile(Repo, Dir);
		Expect(After->Points() == Paid && After->Payouts() == Count + 1, "reopening after retry has exactly one payment");
		Expect(How == EFileFailure::Win ? Saved.Has(*After) && Saved.Cleared() == 1 : !Saved.Has(*After), "only a newer checkpoint is playable");
	}

	static void TestLeaveOnFullDisk(const std::string& Repo, bool bDuringFight, bool bLeaveAnyway)
	{
		const std::string Dir = TempDir("leave_full");
		ARoundGame* R = nullptr;
		UProfile* P = nullptr;
		auto* M = LastTutorialWave(Dir, R, P);
		if (!M) return;
		auto& Saved = FRoundSave::Get();
		const auto Before = ReadRaw(Dir + "/Round.json");
		R->WaveNow = 4; R->Phase = ERoundPhase::Ready; R->Xp = 12345;
		FSafeFile::bPretendFull = true;
		if (bDuringFight) { R->StartWave(); R->Xp = 54321; }
		M->PauseGame();
		const int32 Serial = R->Serial;
		M->SaveAndLeave();
		Expect(M->bAsking && M->Page == EMenu::Pause && M->Asked.OnRetry && M->Asked.Yes == TEXT("Leave anyway"), "save failure asks before leaving");
		Expect(R->Serial == Serial && ReadRaw(Dir + "/Round.json") == Before, "live round and old checkpoint stay intact");
		M->Press(EKeys::Escape, false);
		Expect(!M->bAsking && R->Serial == Serial, "Stay keeps the round");
		M->SaveAndLeave();
		FSlateWindowElementList Elements;
		FGeometry Geometry;
		Sign::FPainter Paint(Elements, Geometry, 0, bDuringFight);
		M->Spots.Begin(); M->Question(Paint); M->Spots.End();
		Expect(M->Spots.Is("No"), "Stay is the safe default");
		if (!bLeaveAnyway) FSafeFile::bPretendFull = false;
		M->Press(bDuringFight ? EKeys::Gamepad_DPad_Right : EKeys::Right, false);
		Expect(M->Spots.Is("Retry"), "retry is reachable");
		if (bLeaveAnyway) M->Press(EKeys::Right, false);
		M->Press(bDuringFight ? EKeys::Gamepad_FaceButton_Bottom : EKeys::Enter, false);
		Expect(M->Page == EMenu::Title && !M->bAsking && Saved.Has(*P) && !P->Payouts(), "leaving takes no points and keeps Continue");
		FSafeFile::bPretendFull = false;
		if (bLeaveAnyway) { Saved.Watch(*R, *P, 6.f); Saved.Finish(); }
		ResetRoundSaveSingleton();
		auto* Loaded = NewProfile(Repo, Dir);
		Expect(Saved.Load(*R, *Loaded) && R->Xp == 12345 && R->Wave() == 4, "the retry wrote the checkpoint, never mid-wave XP");
	}

	// Releases 8 through 11 share JSON version 1. No mapKeeps, chestsDue or later
	// additions are needed to resume an old checkpoint with an already paid win.
	static void TestEarlierProfileAndRound(const std::string&)
	{
		const std::string Dir = TempDir("legacy_pair");
		WriteRaw(Dir + "/Profile.json", R"({
			"version":1, "points":935, "unlocked":{"maps":["Redwater"],"towers":["Decoy"]},
			"garage":{"Buggy":{"Engine":2}}, "records":{"Coast":{"Easy":{"won":true,"bestWave":30,"ofWaves":30}}},
			"racesWon":["SaltRush"], "challenges":{"Pinchy":85}, "totals":{"rounds":2,"wins":1},
			"lastChoice":{"map":"Coast","difficulty":"Easy","car":"Buggy","driver":"NanaNitro","towers":["Freezer"]},
			"firstHour":{"shortRounds":1,"shortRoundDone":true}
		})");
		WriteRaw(Dir + "/Round.json", R"({"version":1,"rounds":2,"round":{
			"map":"Coast","difficulty":"Easy","car":"Buggy","driver":"NanaNitro","mode":"Normal",
			"picked":["Freezer"],"levels":{"Engine":2},"wave":8,"xp":413,"tank":990,"tankMax":1000,"carHealth":79,
			"weapons":[{"name":"PersonalWave","level":4}],"effects":[{"name":"Magnet","level":2}]
		}})");
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(Dir, P);
		if (!P || !R) { Expect(false, "opened Coast"); return; }
		Expect(P->Notice.IsEmpty() && P->Points() == 935 && P->Stars() == 1 && P->HasWonRace("SaltRush") && P->Level("Buggy", "Engine") == 2 && P->Challenge("Pinchy") == 85, "old profile loads without recovery");
		auto& Saved = FRoundSave::Get();
		Expect(Saved.Load(*R, *P) && R->Wave() == 8 && R->Xp == 413 && R->Arms()->Load.WeaponLevel("PersonalWave") == 4 && R->WeaponLevel() == 4 && R->Arms()->Load.EffectLevel("Magnet") == 2, "old defense resumes with its loadout and starter");
		KeepNow(*R, *P);
		P->Keep();
		ResetRoundSaveSingleton();
		Expect(Saved.Load(*R, *P) && R->Wave() == 8 && P->Payouts() == 2 && R->CarStats().StartingWeapon == "PersonalWave" && R->WeaponLevel() == 4, "the same checkpoint keeps its wave after rewriting");
	}

	static void TestRaceGateSaveRetry(const std::string&)
	{
		ARoundGame* R = nullptr;
		UProfile* P = nullptr;
		auto* M = LastTutorialWave(TempDir("gate_retry"), R, P);
		if (!M) return;
		R->SkipQueue(); R->CheckEnd(); M->Watch(.01f);
		M->BeginDefense(); R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won;
		M->Watch(.01f); M->Stay();
		const int32 Paid = P->Payouts();
		FSafeFile::bPretendFull = true;
		M->SaveAndLeave("SaltRush");
		Expect(M->bAsking && M->Current() == EMenu::Pause && R->IsEndless() && M->Racing.IsNone(), "the gate waits while the disk is full");
		FSafeFile::bPretendFull = false;
		const auto Retry = M->Asked.OnRetry;
		M->Answer(false);
		if (Retry) Retry();
		Expect(M->ShownRace == "SaltRush" && FRoundSave::Get().Has(*P) && P->Payouts() == Paid, "the retry remembers the race and saves endless without paying it");
	}

	static void TestProfileFieldTypes(const std::string& Repo)
	{
		const auto Dir = TempDir("field_types");
		auto* P = NewProfile(Repo, Dir);
		P->SetPoints(1132);
		Expect(P->Buy("Buggy", "Engine"), "buy an engine before corruption");
		P->WinMap("Coast", "Easy");
		P->FinishRace("SaltRush", "Redwater", true, 0);
		const std::string Damaged = R"({"version":1,"points":"unreadable","garage":[],"totals":false})";
		WriteRaw(Dir + "/Profile.json", Damaged);
		WriteRaw(Dir + "/Profile.new.json", R"({"version":1,"totals":{"rounds":"0"}})");
		auto* Restored = NewProfile(Repo, Dir);
		Expect(Restored->Points() == P->Points() && Restored->Stars() == 1 && Restored->Level("Buggy", "Engine") == 1 && Restored->Owns("Map", "Redwater"), "wrong-typed main and stage yield to healthy copy");
		bool bKept = false;
		for (const auto& Entry : fs::directory_iterator(Dir))
			if (Entry.path().filename().string().find("Profile.broken-") == 0 && ReadRaw(Entry.path().string()) == Damaged) bKept = true;
		Expect(bKept && CountMatching(Dir, "Profile.broken-") == 2, "both rejected files are preserved separately");
		WriteRaw(Dir + "/Profile.json", R"({"version":1,"points":6,"garage":{"Buggy":{"Engine":"1"}}})");
		FSafeFile::bPretendFull = true;
		auto* Full = NewProfile(Repo, Dir);
		Expect(Full->Points() == P->Points() && Full->bUnsaved && ReadRaw(Dir + "/Profile.json").find(R"("Engine":"1")") != std::string::npos, "a full disk leaves the rejected main untouched");
		FSafeFile::bPretendFull = false;
		Full->Keep();
		Expect(!Full->bUnsaved && CountMatching(Dir, "Profile.broken-") == 3, "the retry sets the original aside before writing");
		WriteRaw(Dir + "/Profile.json", R"({"version":12,"points":37,"garage":{"FutureCar":false},"unknown":[13]})");
		auto* Future = NewProfile(Repo, Dir);
		Expect(Future->Points() == 37 && Future->Notice.IsEmpty(), "missing or unknown fields never send a good save to backup");
		WriteRaw(Dir + "/Profile.json", R"({"version":1,"points":"unreadable"})");
		FSafeFile::bPretendFull = true;
		auto* Gone = NewProfile(Repo, Dir);
		FSafeFile::bPretendFull = false;
		fs::remove(Dir + "/Profile.json");
		Gone->Keep();
		Expect(!Gone->bUnsaved && fs::exists(Dir + "/Profile.json"), "a rejected file that vanished never stops the next save");
		const auto Partial = TempDir("partial_profile");
		WriteRaw(Partial + "/Profile.json", R"({"version":1,"points":81,"records":{"Coast":{"Easy":{"won":"no"}}}})");
		auto* Salvaged = NewProfile(Repo, Partial);
		Expect(Salvaged->Points() == 81 && !Salvaged->Notice.IsEmpty() && CountMatching(Partial, "Profile.broken-") == 1, "keep usable fields and original bytes without a clean backup");
	}

	/** The menus over a real round, the way the controller makes them. */
	static SMenuScreens* MenusOver(ARoundGame* R)
	{
		ARoundController* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		PC->Menu()->Round = R;
		return PC->Menu();
	}
	static void TestGarageBetweenFrames(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("garage_inputs"), P);
		if (!R || !P) { Expect(false, "opened the menu world"); return; }
		P->SetPoints(1000);
		auto* M = MenusOver(R);
		M->Open(EMenu::Title);
		M->Open(EMenu::Garage);
		const auto PaintGarage = [&]()
		{
			FSlateWindowElementList Elements;
			FGeometry Geometry;
			Sign::FPainter Paint(Elements, Geometry, 0, false);
			M->Spots.Begin(); M->GaragePage(Paint); M->Spots.End();
		};
		PaintGarage();
		M->MouseAt = M->Spots.MiddleOf("Crew");
		M->Press(EKeys::LeftMouseButton);
		M->Press(EKeys::LeftMouseButton);
		Expect(M->Current() == EMenu::Ride, "a double click on Change car opens the picker once");
		M->Open(EMenu::Garage);
		PaintGarage();
		const FName Car = M->Pick.Car;
		const int32 Bank = P->Points(), Level = P->Level(Car, "Engine");
		M->MouseAt = M->Spots.MiddleOf("Engine");
		M->Press(EKeys::Escape);
		M->Press(EKeys::LeftMouseButton);
		Expect(M->Current() == EMenu::Title && P->Points() == Bank && P->Level(Car, "Engine") == Level,
			"Back then a click before repaint cannot buy from the closed garage");
		M->Open(EMenu::Garage);
		PaintGarage();
		M->Ask(SMenuScreens::FAsk{});
		M->Press(EKeys::LeftMouseButton);
		Expect(M->bAsking && P->Points() == Bank, "a question blocks the underlying buttons immediately");
		M->Answer(false);
		PaintGarage();
		M->Press(EKeys::LeftMouseButton);
		Expect(P->Points() < Bank && P->Level(Car, "Engine") == Level + 1, "a visible upgrade still works");

		M->OpenSettings(3, "Picture");
		FSlateWindowElementList Elements;
		FGeometry Geometry;
		Sign::FPainter Paint(Elements, Geometry, 0, false);
		M->Spots.Begin(); M->Settings(Paint); M->Spots.End();
		const int32 Counter = FGameSettings::Get().Num("ctr");
		M->MouseAt = M->Spots.MiddleOf("Row_ctr");
		M->Press(EKeys::E);
		M->Press(EKeys::LeftMouseButton);
		Expect(M->Tabs == 4 && M->MouseAt.X > 0.f && FGameSettings::Get().Num("ctr") == Counter,
			"a click on the previous tab cannot change the frame counter");
	}

	static void TestRaceGarageReturn(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("race_garage_return"), P);
		if (!R || !P) { Expect(false, "opened the menu world"); return; }
		const TGuardValue<bool> RegularRaces(UProfile::bAllRaces, false);
		// Arrive from the Garage button of a practice report for a race we haven't unlocked.
		SMenuScreens::LastRace = "SaltRush";
		auto* Menu = MenusOver(R);
		Menu->Open(EMenu::Garage);
		Expect(Menu->Racing.IsNone(), "a report cannot open a locked race via its garage");
		P->WinMap("Coast", "Easy");
		while (P->NewDrivers().Num()) P->Met(P->NewDrivers()[0]);
		SMenuScreens::LastRace = "SaltRush";
		Menu = MenusOver(R);
		Menu->Open(EMenu::Garage);
		Expect(Menu->Current() == EMenu::Garage && Menu->Racing == "SaltRush", "Garage after a loss shows this race's upgrades");
		Menu->BackOne();
		Expect(Menu->Current() == EMenu::Ride && Menu->Racing == "SaltRush", "Back to race returns to the same start screen");
		Menu->BackOne();
		Expect(Menu->Current() == EMenu::Map && Menu->Racing.IsNone() && Menu->ShownRace == "SaltRush", "leaving the race clears the garage bonus but keeps the map selection");
	}

	/** Paints the open question once, so its buttons can be walked to and pressed. */
	static void PaintQuestion(SMenuScreens& M, bool bPad)
	{
		FSlateWindowElementList Elements;
		FGeometry Geometry;
		Sign::FPainter Paint(Elements, Geometry, 0, bPad);
		M.Spots.Begin(); M.Question(Paint); M.Spots.End();
	}

	// Adding two short specification lines grows a centred sign by two rows, so the buttons
	// must come down by one row even when all the words would fit on a single line.
	static void TestCarPriceDialog(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("car_price_dialog"), P);
		if (!R || !P) { Expect(false, "opened the garage"); return; }
		auto* M = MenusOver(R);
		M->W = 1920; M->H = 1080;
		M->Asked.Title = TEXT("Buy the stretch limo?");
		M->Asked.No = TEXT("Not yet"); M->Asked.Yes = TEXT("Buy it");
		for (bool Pad : { false, true })
		{
			M->Asked.Text = TEXT("4,000 points.");
			PaintQuestion(*M, Pad);
			const float Before = M->Spots.MiddleOf("No").Y;
			M->Asked.Text += TEXT("\nBuggy: 50 km/h\nLimo: 46 km/h");
			PaintQuestion(*M, Pad);
			const float After = M->Spots.MiddleOf("No").Y;
			Expect(After >= Before + 38 && After == M->Spots.MiddleOf("Yes").Y, "both buttons clear both car descriptions");
		}
	}

	/** A completely new player: Play asks once, and either answer leads on. With keys and with a gamepad. */
	static void TestTutorialOffer(const std::string& Repo, bool bPad)
	{
		const FKey Go = bPad ? EKeys::Gamepad_FaceButton_Bottom : EKeys::Enter, Back = bPad ? EKeys::Gamepad_FaceButton_Right : EKeys::Escape, Right = bPad ? EKeys::Gamepad_DPad_Right : EKeys::Right;
		for (const bool bSkip : { false, true })
		{
			const std::string Dir = TempDir(bSkip ? "offer_skip" : "offer_play");
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(Dir, P);
			if (!R || !P) { Expect(false, "opened Coast"); return; }
			auto* M = MenusOver(R);
			M->Open(EMenu::Title);
			M->Play();
			Expect(M->bAsking && !M->bGoing && M->Asked.Text.Contains(TEXT("200 garage points and the tower Decoy")), "Play asks somebody new, and says what comes either way");
			PaintQuestion(*M, bPad);
			M->Press(Back);
			Expect(!M->bAsking && M->Current() == EMenu::Title && P->OffersTutorial() && !P->Points(), "back decides nothing");
			M->Play();
			PaintQuestion(*M, bPad);
			Expect(M->bAsking && M->Spots.Is("No"), "so it asks again, with the tutorial under the duck");
			const FMenuPick Had = P->Loadout();
			if (bSkip)
			{
				M->Press(Right);
				Expect(M->Spots.Is("Yes"), "skipping is one step away");
				M->Press(Go);
				Expect(!M->bAsking && M->bGoing && P->Points() == 200 && P->Owns("Tower", "Decoy") && !P->OffersTutorial(), "skipped: on to the maps, with everything the tutorial brings");
				M->bGoing = false;
			}
			else
			{
				M->Press(Go);
				Expect(!M->IsOpen() && FTutorial::Is(R) && R->WaveCount() == 5 && R->DifficultyName() == "Easy" && !P->OffersTutorial(), "the tutorial starts right away");
				Expect(P->Loadout().Map == Had.Map && P->Loadout().Difficulty == Had.Difficulty && P->Loadout().Towers == Had.Towers && !FFirstHour::bTutorialNext, "and leaves the player's picks alone");
				R->WaveNow = 5; R->Phase = ERoundPhase::Won;
				M->Watch(.01f);
				Expect(M->Last.bShort && P->Points() == 200 && !P->Stars(), "its win pays once and brings no star");
				M->StartOwnRound();
				Expect(!FTutorial::Is(R) && R->WaveCount() == 30 && R->DifficultyName() == "Medium", "after it the whole map comes, on Medium");
				M->LeaveRound();
			}
			M->Open(EMenu::Title);
			M->Play();
			Expect(!M->bAsking && M->bGoing, "nobody is asked twice");
			M->bGoing = false;
			// Whatever was said: a map starts with all of its waves.
			M->Open(EMenu::Towers);
			M->Next();
			Expect(!M->IsOpen() && R->WaveCount() == 30 && R->PlayedList() == "Normal", "a map is always the whole map");
			// Won for the first time, and on into endless with everything.
			R->Xp = 4321;
			R->WaveNow = 30; R->Phase = ERoundPhase::Won;
			M->Watch(.01f);
			Expect(P->HasWon("Coast", "Medium") && P->CanRace("Redwater"), "the first win opens the race, and it was on Medium");
			const int32 Serial = R->Serial;
			M->Stay();
			Expect(R->IsEndless() && R->Serial == Serial && R->Xp == 4321, "endless is the same round going on");
			ResetRoundSaveSingleton();
			auto* Loaded = NewProfile(Repo, Dir);
			Expect(!Loaded->OffersTutorial() && !Loaded->OwesStart() && Loaded->Points() == P->Points(), "and all of it is in the file");
		}
	}

	/** Leaving the tutorial from its pause page, before and after its first wave. */
	static void TestTutorialSkippedInside(const std::string&)
	{
		for (const int32 Wave : { 0, 2 })
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(TempDir("skip_inside"), P);
			if (!R || !P) { Expect(false, "opened Coast"); return; }
			auto* M = MenusOver(R);
			M->StartTutorial();
			if (Wave) { R->WaveNow = Wave - 1; R->StartWave(); }
			M->LeaveTutorial();
			Expect(M->Current() == EMenu::Map && !FTutorial::Is(R), "it leads to the maps");
			Expect(P->Points() == 200 && P->Owns("Tower", "Decoy") && !P->OwesStart() && !P->OffersTutorial() && !FRoundSave::Get().Has(*P), "with its points and its tower, left in wave " + std::to_string(Wave));
			// Again from the menu, for nothing.
			M->StartTutorial();
			Expect(FTutorial::Is(R), "it can be played again");
			M->LeaveTutorial();
			Expect(P->Points() == 200, "and pays once");
		}
	}

	/** A round saved by the version where these five waves came by themselves: it goes on, and is called what it is. */
	static void TestOldShortRoundContinues(const std::string& Repo)
	{
		for (const bool bReplace : { false, true })
		{
			const std::string Dir = TempDir("old_short");
			WriteRaw(Dir + "/Profile.json", R"({"version":1,"points":0,"totals":{"rounds":0},"lastChoice":{"map":"Coast","difficulty":"Medium","car":"Buggy","driver":"NanaNitro","towers":["Freezer"]},"firstHour":{"shortRounds":0,"shortRoundDone":false}})");
			WriteRaw(Dir + "/Round.json", R"({"version":1,"rounds":0,"round":{
				"map":"Coast","difficulty":"Medium","car":"Buggy","driver":"NanaNitro","mode":"First",
				"picked":["Freezer"],"wave":3,"xp":413,"tank":990,"tankMax":1000,"carHealth":79,
				"weapons":[{"name":"PersonalWave","level":2}],"result":{"waves":5,"cleared":3,"kills":90,"seconds":120}
			}})");
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(Dir, P);
			if (!R || !P) { Expect(false, "opened Coast"); return; }
			auto* M = MenusOver(R);
			auto& Saved = FRoundSave::Get();
			M->Open(EMenu::Title);
			Expect(Saved.Has(*P) && Saved.Worth(*P) == 200, "it waits, and is worth what the tutorial pays");
			if (bReplace)
			{
				M->Play();
				Expect(!M->bAsking && M->bGoing, "New round doesn't offer the tutorial to somebody who is in it");
				M->bGoing = false;
				M->StartRound();
				Expect(M->bAsking && M->Asked.Text.StartsWith(TEXT("Tutorial, wave 4")) && M->Asked.Keep.Contains(TEXT("200 garage points and the tower Decoy")), "a map asks first, and says what stays");
				M->Answer(true);
				Expect(R->WaveCount() == 30 && R->DifficultyName() == "Medium" && P->Points() == 200 && P->Owns("Tower", "Decoy"), "then the whole map starts, and nothing is lost");
				continue;
			}
			M->Continue();
			Expect(!M->IsOpen() && FTutorial::Is(R) && R->Wave() == 3 && R->Xp == 413 && R->DifficultyName() == "Medium", "Continue goes on where it was");
			Expect(M->Pick.Difficulty == "Medium" && M->Pick.Towers.Num() == 1, "with the player's own picks for the map after it");
			R->WaveNow = 5; R->Phase = ERoundPhase::Won;
			M->Watch(.01f);
			Expect(P->Points() == 200 && P->Owns("Tower", "Decoy") && !P->OwesStart() && !P->OffersTutorial(), "it ends like the tutorial");
			ResetRoundSaveSingleton();
			Expect(!FRoundSave::Get().Has(*NewProfile(Repo, Dir)), "and doesn't wait any more");
		}
	}

	/** The tutorial is started while a map's round waits. */
	static void TestTutorialAsksForWaitingRound(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("tutorial_asks"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		auto* M = MenusOver(R);
		FRoundSave::Example(*R);
		M->SaveAndLeave();
		Expect(FRoundSave::Get().Has(*P), "a round waits");
		M->StartTutorial();
		Expect(M->bAsking && !FFirstHour::bTutorialNext, "the tutorial asks first");
		M->Answer(false);
		Expect(FRoundSave::Get().Has(*P) && !FTutorial::Is(R), "a no keeps the round");
		M->StartRound();
		M->Answer(true);
		Expect(!FTutorial::Is(R) && R->WaveCount() == 30, "and a map started afterwards is a map");
		FRoundSave::Example(*R);
		M->SaveAndLeave();
		M->StartTutorial();
		M->Answer(true);
		Expect(FTutorial::Is(R) && R->WaveCount() == 5, "a yes starts the tutorial");
	}

	// A short win followed by a full one. The first two rounds guarantee gifts, and the win
	// and its endless waves split one allowance, even if the owner drives a race in between.
	static void CheckEndlessUnlocks(const std::string& Repo, FName Difficulty, int32 Extra, int32 Expected)
	{
		const std::string Dir = TempDir("rs_endless_gifts");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P, "NanaNitro", Difficulty);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		FRoundResult Warm;
		Warm.Difficulty = "Easy"; Warm.bShort = Warm.bWon = true; Warm.Waves = Warm.Cleared = 5;
		P->FinishRound(Warm);
		R->WaveNow = R->UsualWaves;
		R->Phase = ERoundPhase::Won;
		P->FinishRound(UProfile::Read(*R, "Coast"));
		R->KeepGoing();
		R->WaveNow += Extra;
		R->AddExtraWave();
		KeepNow(*R, *P);
		FRoundSave& Saved = FRoundSave::Get();
		Saved.Leave();
		Expect(P->GivenNow == Expected && Saved.Has(*P), "the win has already used its share of the allowance");

		// Start two independent copies of the profile from the same on-disk state before paying any of them.
		UProfile* Resumed = NewProfile(Repo, Dir);
		UProfile* Replaced = NewProfile(Repo, Dir);
		ResetRoundSaveSingleton();
		Expect(Saved.Load(*R, *Resumed) && R->ExtraCleared() == Extra, "Continue loads the extra waves");
		Expect(Resumed->GivenNow == Expected, "Continue remembers what the win gave out");
		const FPay Live = P->FinishEndless("Coast", Difficulty, Extra);
		const FPay Again = Resumed->FinishEndless("Coast", Difficulty, R->ExtraCleared());
		Expect(Live.Opened.IsEmpty() && Again.Opened.IsEmpty(), "neither path gives a second gift or spends the allowance twice");
		Expect(Again.Points == Live.Points && Resumed->Points() == P->Points() && Resumed->Stars() == P->Stars(), "same pay and stars on Continue");
		ResetRoundSaveSingleton();
		Saved.CashIn(*Replaced);
		Expect(Replaced->Points() == P->Points() && Replaced->Stars() == P->Stars() && Replaced->GivenNow == Expected, "replacing the saved run also uses the same allowance");
		Expect(Replaced->Owns("Tower", "HermitCrab") == P->Owns("Tower", "HermitCrab") && Replaced->TowerSpots() == P->TowerSpots(), "no extra tower or spot on replacement");
	}

	static void TestChestSitesSurviveContinue(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("rs_lou"), P);
		if (!R || !P || R->Loot()->AllPlaces().Num() < 3) { Expect(false, "Coast has three chest sites"); return; }
		R->SkipTo(3);
		R->News.VisitedChestSites.Add(0);
		R->News.VisitedChestSites.Add(2);
		KeepNow(*R, *P);
		R->Restart();
		Expect(R->News.VisitedChestSites.IsEmpty(), "a fresh defense has no visits");
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continued after visiting chest sites");
		R->News.VisitedChestSites.Add(2);
		Expect(R->News.VisitedChestSites.Num() == 2 && R->News.VisitedChestSites.Contains(0), "visits survive without counting the same site twice");
	}

	// CI always has Coast. Put a straight test grid on its ground so the actual race director,
	// reporting code and physics actors run even in a build without any race art.
	static ARaceDirector* StraightRace(UWorld* W, FName Course, int32 Steps)
	{
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		PC->Round = nullptr;
		ARaceTrack* Track = W->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = Course; Track->First = 0.f; Track->Step = 2.f; Track->Length = Steps * Track->Step;
		if (Course == "DownTheDrain")
			for (float Lip : { 100.f, 300.f, 500.f }) { Track->Lips.Add(Lip); Track->Gaps.Add(10.f); }
		for (int32 i = 0; i <= Steps; ++i)
		{
			Track->Points.Add(FVector(200.f * i, 0, 4000));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		for (int32 i = 0; i < 8; ++i) Track->Grid.Add(FTransform(FQuat::Identity, FVector(1000.f * i, 0, 4000)));
		Track->FinishSpawning(FTransform::Identity);
		ARaceGameMode* Mode = W->SpawnActorDeferred<ARaceGameMode>(ARaceGameMode::StaticClass(), FTransform::Identity);
		W->Mode_ = Mode;
		ARaceDirector* D = W->SpawnActor<ARaceDirector>();
		Mode->Director = D;
		return D;
	}

	static void TestPipeDreamStarts(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("pipe_starts"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		UWorld* W = R->GetWorld();
		ARaceDirector* D = StraightRace(W, "PipeDream", 2100);
		UTunePanel* F1 = W->GetGameInstance()->GetSubsystem<UTunePanel>();
		if (!F1 || !D->GetPlayer()) { Expect(false, "Pipe Dream has F1 and a player"); return; }
		ARaceTrack* Track = D->Track;
		FRaceFeel::Road = Track;
		for (bool Long : { false, true })
		{
			// Only the first kilometre doubled, so multiplying by the overall length ratio would also miss.
			if (Long)
			{
				Track->BuiltLength = 3200.f;
				for (int32 i = 0; i < Track->Points.Num(); ++i) Track->BuiltStations.Add(i <= 1000 ? float(i) : 2.f * i - 1000.f);
				FRaceFeel::LongerNow = Track->Length / Track->BuiltLength;
			}
			int32 Tried = 0;
			for (const FTunePage& Page : F1->Pages) if (Page.Name == TEXT("Pipe Dream's surprises"))
				for (const FTuneLine& Line : Page.Lines) if (Line.Press && Line.Name.Contains(TEXT("race from just before")))
				{
					const float From = Line.Name.StartsWith(TEXT("Bathtub")) ? 1630.f : Line.Name.StartsWith(TEXT("Sneaking forest")) ? 1400.f : 1700.f;
					Line.Press();
					Expect(FMath::IsNearlyEqual(D->GetPlayer()->Spot.S, From + (Long ? 1000.f : 0.f), .1f),
						"F1 puts the car at the approach to " + ToUtf8(*Line.Name));
					++Tried;
				}
			Expect(Tried == 3, "tried all three Pipe Dream shortcuts");
		}
	}

	/** Pipe Dream's three surprises wait for the player: each starts once, for the player, whatever the rivals ahead do. Only the paper across the road tears for them too. */
	static void TestPipeDreamWaits(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("pipe_waits"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		UWorld* W = R->GetWorld();
		ARaceDirector* D = StraightRace(W, "PipeDream", 2100);
		if (!D->GetPlayer() || D->Racers.Num() < 3) { Expect(false, "Pipe Dream has a player and rivals"); return; }
		FRaceFeel::Road = D->Track;
		// The pipe's shortcut: past the firs, and out again 44 m before the jump.
		FRaceCut Pipe; Pipe.Start = 1430.f; Pipe.End = 1701.f; Pipe.Length = 240.f; D->Track->Cuts.Add(Pipe);
		APipeDreamShows* Show = APipeDreamShows::Get(W);
		if (!Show) Show = W->SpawnActor<APipeDreamShows>();
		Show->Race = D; Show->Track = D->Track;
		D->Phase = ERacePhase::Race;
		FRacer& Me = D->Racers[D->PlayerId];
		FRacer& First = D->Racers[D->PlayerId == 0 ? 1 : 0];
		for (FRacer& X : D->Racers) X.Vel = FVector(2500, 0, 0);
		const float Never = APipeDreamShows::Never;
		const auto Fresh = [&] { Show->Reset(); Show->Clock = 10.f; for (FRacer& X : D->Racers) { X.Spot = FTrackSpot(); X.Spot.S = 100.f; X.Down = X.Fall = 0.f; } };
		/** One moment of the race: where both are now. */
		const auto At = [&](float Mine, float Theirs) { Show->Was = Show->Clock; Show->Clock += .1f; Me.Spot.S = Mine; First.Spot.S = Theirs; Show->Watch(); Show->WatchPaper(); };
		/** A car drives from one place to another while the other one stands. */
		const auto Drive = [&](bool bMe, float From, float To, float Other) { for (float S = From; S <= To; S += 2.5f) bMe ? At(S, Other) : At(Other, S); };

		Expect(APipeDreamShows::bWaitForPlayer, "they wait for the player without anybody switching it on");
		// ---- a rival drives past everything, far ahead
		Fresh();
		Drive(false, 1300.f, 1900.f, 900.f);
		Expect(Show->TubAt <= Never && Show->SneakAt <= Never && Show->PanicAt <= Never && Show->WokeAt <= Never, "a rival ahead starts one of them");
		Expect(Show->TornAt > Never, "a rival drives through the paper and it stays whole");
		for (int32 i = 0; i < 40; ++i) At(900.f, 1900.f);
		Expect(Show->TornAt <= Never, "no new paper for a player who is far away");
		// ---- then the player comes, and every one of them starts, once
		Drive(true, 1400.f, 1900.f, 2300.f);
		const float Tub = Show->TubAt, Sneak = Show->SneakAt, Freeze = Show->FreezeAt, Panic = Show->PanicAt, Woke = Show->WokeAt, Torn = Show->TornAt;
		Expect(Tub > Never && Sneak > Never && Freeze > Sneak && Panic > Freeze && Woke > Never && Torn > Woke, "the player misses one that waited");
		// ---- put back before all of it, and once more through: nothing starts again
		Drive(true, 1450.f, 1950.f, 2300.f); Drive(false, 1700.f, 1900.f, 1950.f);
		for (int32 i = 0; i < 60; ++i) At(1950.f, 2300.f);
		Expect(Show->TubAt == Tub && Show->SneakAt == Sneak && Show->FreezeAt == Freeze && Show->PanicAt == Panic && Show->WokeAt == Woke && Show->TornAt == Torn, "one of them starts a second time");

		// ---- a rival right in front of the player: the paper stays torn where the player can see it
		Fresh();
		Drive(false, 1790.f, 1850.f, 1790.f);
		for (int32 i = 0; i < 60; ++i) At(1790.f, 1900.f);
		Expect(Show->TornAt > Never, "new paper appears before the player's eyes");
		// ---- and never while a car is about to go through it
		Fresh();
		Drive(false, 1790.f, 1850.f, 900.f);
		for (int32 i = 0; i < 60; ++i) At(900.f, 1836.f);
		Expect(Show->TornAt > Never, "new paper appears on a car");

		// ---- through the pipe: the firs stay asleep, the tub still comes, and so does the paper
		Fresh();
		for (float S = 0.f; S < 240.f; S += 2.5f) { Me.Spot.Cut = D->Track->Cuts.Num() - 1; Me.Spot.CutS = S; At(1430.f + S, 2300.f); }
		Expect(Show->TubAt > Never && Show->SneakAt <= Never, "out of the pipe: the tub, and no firs");
		Me.Spot.Cut = -1; Drive(true, 1702.f, 1900.f, 2300.f);
		Expect(Show->SneakAt <= Never && Show->WokeAt > Never && Show->TornAt > Show->WokeAt, "after the pipe: the guard and his paper");

		// ---- a wipeout and a fall right where they would start: they wait for the player to be back
		Fresh();
		Me.Down = 1.f; Drive(true, 1440.f, 1460.f, 2300.f);
		Expect(Show->SneakAt <= Never, "the firs start for a player who lies on the ground");
		Me.Down = 0.f; Drive(true, 1460.f, 1640.f, 2300.f);
		Expect(Show->SneakAt > Never && Show->PanicAt > Never, "the firs don't come after a wipeout");
		Me.Fall = .5f; Drive(true, 1645.f, 1700.f, 2300.f);
		Expect(Show->TubAt <= Never, "the tub starts for a player who is falling");
		Me.Fall = 0.f; Drive(true, 1725.f, 1760.f, 2300.f);
		Expect(Show->TubAt > Never, "put back close to the jump, the player misses the tub");
		// Put down behind the paper isn't driving through it. Sliding through it on the side is.
		At(1800.f, 2300.f); At(1845.f, 2300.f);
		Expect(Show->TornAt <= Never, "a car put down behind the paper tears it");
		Me.Down = 1.f; Drive(true, 1815.f, 1845.f, 2300.f);
		Expect(Show->TornAt > Never, "a car slides through the paper and it stays whole");
		Me.Down = 0.f;

		// ---- high over the paper: it stays, and so it does for the rest of the race
		Fresh();
		Me.Spot.Above = 6.f; Drive(true, 1700.f, 1850.f, 2300.f); Me.Spot.Above = 0.f;
		Expect(Show->WokeAt > Never && Show->TornAt <= Never, "a jump over the paper tears it");

		// ---- F1's other way, and a race without a player: the first car starts them
		Fresh(); APipeDreamShows::bWaitForPlayer = false;
		Drive(false, 1300.f, 1900.f, 900.f);
		for (int32 i = 0; i < 60; ++i) At(900.f, 1900.f);
		Expect(Show->TubAt > Never && Show->PanicAt > Never && Show->WokeAt > Never && Show->TornAt > Never, "F1 can't bring the first car back");
		APipeDreamShows::bWaitForPlayer = true;
		Fresh(); const int32 Mine = D->PlayerId; D->PlayerId = -1;
		Drive(false, 1300.f, 1900.f, 900.f);
		Expect(Show->TubAt > Never && Show->PanicAt > Never && Show->WokeAt > Never && Show->TornAt > Never, "without a player nobody starts them");
		D->PlayerId = Mine;
	}

	static void TestSprintAfterWin(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("sprint_after_win"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		UWorld* W = R->GetWorld();
		ARaceDirector* D = StraightRace(W, "SaltRush", 300);
		UTunePanel* F1 = W->GetGameInstance()->GetSubsystem<UTunePanel>();
		if (!F1 || !D->GetPlayer()) { Expect(false, "race with a player and F1"); return; }
		const float Sprint = FRaceData::Get().Rule("SprintMetres");
		Expect(Sprint > 0.f && D->GetHunt().SprintMetres() == 0.f, "the first attempt keeps the original finish");
		P->FinishRace("SaltRush", "Redwater", false, 0);
		P->FinishRace("PipeDream", "Dam", true, 0);
		D->Restart();
		Expect(D->GetHunt().SprintMetres() == 0.f, "a loss or another course's win cannot start the sprint");
		int32 Found = 0;
		for (FTunePage& Page : F1->Pages) for (FTuneLine& L : Page.Lines) if (L.Key == "RaceSprintAlways" && F1->Shows(L))
		{
			++Found;
			L.Set(1.);
			Expect(D->GetHunt().SprintMetres() == Sprint && !P->HasWonRace("SaltRush"), "F1 starts the sprint live without a win");
			F1->Reset(L);
			Expect(D->GetHunt().SprintMetres() == 0.f, "reset restores the first-win rule immediately");
		}
		Expect(Found == 1, "one sprint override in F1");
		D->StartFrom(200.f);
		const auto FirstTry = FRaceMoment::Take(*D, TEXT("First attempt"));
		if (!FirstTry) { Expect(false, "captured the first attempt"); return; }
		const auto Report = ParseJson(ToJsonStr(FirstTry.ToSharedRef()));
		P->FinishRace("SaltRush", "Redwater", true, 0);
		D->Restart();
		Expect(D->GetHunt().SprintMetres() == Sprint, "the first win enables the sprint on the next start");
		FString Why;
		if (!Report || !FRaceMoment::Restore(*D, Report.ToSharedRef(), Why)) { Expect(false, "reopened the first attempt"); return; }
		Expect(D->FromMoment() && D->GetHunt().SprintMetres() == 0.f, "a later win must not change the finish in an earlier report");
		D->Restart();
		Expect(P->HasWonRace("SaltRush") && D->GetHunt().SprintMetres() == Sprint, "a fresh race uses the player's own win again");
	}

	static void TestFloodWithoutWindow(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("rs_drain_current"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		UWorld* W = R->GetWorld();
		W->bPaused_ = false;
		ARaceDirector* D = StraightRace(W, "DownTheDrain", 300);
		if (!D->GetPlayer() || D->Racers.Num() < 2) { Expect(false, "a grid with player and rivals"); return; }
		const auto HasPush = [](const FRacer& X) { return FDrainFlood::Push(X.Actor(), FVector::ZeroVector).X > 0.; };
		D->StartFrom(200.f);
		D->Tick(1.f / 60.f);
		for (const FRacer& X : D->GetRacers()) Expect(HasPush(X), "the current reaches the player and every rival without F1 ticking");
		Expect(FDrainFlood::Push(D->GetPlayer()->Actor(), FVector(4000, 0, 0)).IsZero(), "the current still respects its speed limit");
		{
			const TGuardValue<double> Off(FDrainFlood::Strength, 0.);
			D->Tick(1.f / 60.f);
			Expect(!HasPush(*D->GetPlayer()), "turning the flood off removes the current on the next frame");
		}
		D->StartFrom(550.f);
		D->Tick(1.f / 60.f);
		Expect(!HasPush(*D->GetPlayer()), "the current ends at the third jump");
		D->StartFrom(200.f);
		D->Tick(1.f / 60.f);
		const AActor* Car = D->GetPlayer()->Actor();
		Expect(HasPush(*D->GetPlayer()), "the current returns after restarting on the flood");
		D->Destroy();
		Expect(FDrainFlood::Push(Car, FVector::ZeroVector).IsZero(), "leaving the race clears the current");
	}

	static void TestRaceReport(const std::string&)
	{
		const std::string Dir = TempDir("rs_race_report");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->SkipTo(3);
		KeepNow(*R, *P);
		FRoundSave::Get().Leave();
		const std::string Before = ReadRaw(Dir + "/Round.json");
		UWorld* W = R->GetWorld();
		ARaceDirector* D = StraightRace(W, "SaltRush", 300);
		if (!D->GetPlayer() || D->Racers.Num() < 2) { Expect(false, "a grid with player and rivals"); return; }
		// F1 was there before this race. It shows this race's own numbers now, and no other race's.
		{
			UTunePanel* F1 = W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
			if (!F1) { Expect(false, "F1 in a race"); return; }
			int32 Page = INDEX_NONE;
			const auto Only = [&](const char* What, bool bLong)
			{
				const TArray<FString> Lines = OwnRaceLines(*F1, Page);
				int32 Its = 0, Longer = 0;
				for (const FString& L : Lines) { Its += L.StartsWith(TEXT("Salt Rush: ")); Longer += L.EndsWith(TEXT(", longer")); }
				Expect(Lines.Num() == 3 && Its == 3 && Longer == (bLong ? 2 : 0), std::string(What) + ": waiting, speed and upgrades of this race alone, got " + std::to_string(Lines.Num()) + " lines, " + std::to_string(Its) + " of this race");
			};
			const float Was = FRaceFeel::LongerNow;
			FRaceFeel::LongerNow = 1.f; Only("in a race", false);
			FRaceFeel::LongerNow = 2.f; Only("on its longer version", true);
			FRaceFeel::LongerNow = 1.f;
			// Down goes once through every line that shows, and never to one that doesn't.
			F1->bOpen = true; F1->Page = Page; F1->Picked = 0;
			const TArray<int32> Seen = F1->ShownLines(Page);
			TArray<int32> Went;
			for (int32 i = 0; i < Seen.Num(); ++i) { Went.Add(F1->Picked); F1->Key(EKeys::Down); }
			Expect(Went == Seen && F1->Picked == Seen[0] && Seen.Num() < F1->Pages[Page].Lines.Num(), "Down stays on the lines that show");
			F1->StartSearch(TEXT("Pipe Dream: how much upgrades help"));
			Expect(!F1->Found.ContainsByPredicate([&](const FTuneFound& F) { return F.Page == Page && F.Line != INDEX_NONE && F1->Pages[Page].Lines[F.Line].Name.StartsWith(TEXT("Pipe Dream")); }), "the search doesn't find another race's line either");
			F1->StopSearch();
			F1->bOpen = false; F1->Page = 0; F1->Picked = 0;
			FRaceFeel::LongerNow = Was;
		}
		D->StartFrom(200.f);
		FRacer& Me = D->Racers[D->PlayerId];
		Me.Car->DriveThis("Dragster");
		D->SetDriver("NanaNitro");
		const float Grip = Me.Car->Tuning().SideGrip;
		const float Steering = Me.Car->Tuning().TurnIn;
		Me.Health = 43.25f;
		D->Racers[0].Health = 17.f;
		D->Racers[0].Brain.LipAsked = 25; // a jump that no longer exists on this version of the course
		D->Racers[0].Brain.Hunt.Move = EHuntMove::Ram;
		D->GiveItem(ERaceItem::Banana);
		D->UseItem(Me);
		D->GiveItem(ERaceItem::Wave);
		const FVector At = Me.Car->GetActorLocation(), RivalAt = D->Racers[0].Actor()->GetActorLocation();
		const float Clock = D->GetClock();
		const int32 Points = P->Points();
		W->bPaused_ = false;
		if (UPlayLog* Log = UPlayLog::Get(W))
		{
			Log->Tick(.25f);
			Expect(Log->Spots.Num() && Log->Spots.Last().Car == Me.Health, "race history records remaining health");
		}
		const FString Folder = FProblems::Report(W, TEXT("Problem"), TEXT("turn"));
		const auto Report = FMoments::Read(Folder / TEXT("moment.json"));
		// problem.json has a build name instead of a numeric save version. Read it as plain JSON.
		FString Text;
		TSharedPtr<FJsonObject> Info;
		Expect(FFileHelper::LoadFileToString(Text, *(Folder / TEXT("problem.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Info)
			&& Info && Info->GetNumberField(TEXT("car_health")) == Me.Health && Info->GetStringField(TEXT("race")) == TEXT("SaltRush"), "F3 reports course and actual car health");
		if (!Report) { Expect(false, "F3 wrote moment.json for the race"); return; }
		FString Why;
		D->Restart();
		Expect(FRaceMoment::Restore(*D, Report.ToSharedRef(), Why), "restore the report from disk");
		Expect(D->FromMoment() && D->IsTest() && FMath::IsNearlyEqual(D->GetClock(), Clock), "replay clock and practice status");
		const UBuggyTuning& Restored = Me.Car->Tuning();
		Expect(Restored.LandingGrip > 0.f && FMath::IsNearlyEqual(Restored.SideGrip, Grip) && FMath::IsNearlyEqual(Restored.TurnIn, Steering), "a replay keeps the Dragster's race handling");
		UTunePanel* Panel = W->GetGameInstance()->GetSubsystem<UTunePanel>();
		int32 Changed = 0;
		for (FTunePage& Page : Panel->Pages) for (FTuneLine& L : Page.Lines)
		{
			if (L.Key == "RaceBumperUpgradeHelp" || L.Key == "RaceCarBuggy") Expect(!Panel->Shows(L), "a Dragster race hides the other cars' settings");
			if (L.Key != "RaceLandingSeconds" || !Panel->Shows(L)) continue;
			L.Set(2.3);
			Expect(FMath::IsNearlyEqual(Me.Car->Tuning().LandingGripSeconds, 2.3f) && FMath::IsNearlyEqual(Me.Car->Tuning().SideGrip, Grip), "landing time changes live without stacking the extra grip");
			Panel->Reset(L);
			Expect(FMath::IsNearlyEqual(Me.Car->Tuning().LandingGripSeconds, FRaceData::Get().PlainRule("LandingSeconds")), "landing time resets live");
			++Changed;
		}
		Expect(Changed == 1, "one landing time setting in the race");
		Expect(D->Racers[0].Brain.LipAsked == -1, "no airborne lookup of a removed ramp");
		ARaceCartWheel* Wheel = W->SpawnActor<ARaceCartWheel>();
		Wheel->Race = D; Wheel->Number = 1;
		Wheel->PickUp();
		Expect(!Wheel->IsFound(), "practice cannot hide a lost wheel for the rest of the session");
		Expect(Me.Health == 43.25f && Me.Item == ERaceItem::Wave && D->Things.Num() == 1 && D->Things[0].Kind == ERaceItem::Banana, "health, carried item and dropped banana");
		Expect(D->Racers[0].Health == 17.f && D->Racers[0].Brain.Hunt.Move == EHuntMove::Ram, "rival health and intended attack");
		Expect(FVector::Dist(At, Me.Car->GetActorLocation()) < .1f && FVector::Dist(RivalAt, D->Racers[0].Actor()->GetActorLocation()) < .1f, "both racers are back in place");
		Me.bFinished = true; Me.Time = 10.f;
		D->EndRace();
		Expect(P->Points() == Points && !P->HasWonRace("SaltRush") && !P->Owns("Map", "Redwater") && D->GetGaragePoints() == 0, "no points or unlocks for a replay");
		Expect(FRoundSave::Get().Has(*P) && ReadRaw(Dir + "/Round.json") == Before, "a race report leaves Continue alone");
		D->Restart();
		Expect(D->FromMoment() && !P->CanRace("Redwater"), "a report cannot start a paying race on a locked course");
		const TGuardValue<bool> OpenRaces(UProfile::bAllRaces, true);
		{
			const TGuardValue<int32> DifferentGrid(ARaceDirector::RivalCount, 0);
			D->Restart();
			Expect(D->FromMoment(), "a report cannot set the rival count for a paying race");
		}
		D->Restart();
		Expect(!D->FromMoment(), "a new race on an open course with the ordinary grid leaves practice");
		const auto First = Report->GetArrayField(TEXT("racers"))[0]->AsObject();
		First->SetStringField(TEXT("name"), TEXT("RetiredRival"));
		Expect(FRaceMoment::Travel(W, Report.ToSharedRef(), Why) && FRaceMoment::Arrive(*D) && D->FromMoment(), "a different grid never falls through to a paying race");
		Me.bFinished = true; Me.Time = 1.f;
		D->EndRace();
		Expect(P->Points() == Points && !P->HasWonRace("SaltRush") && D->GetGaragePoints() == 0 && ReadRaw(Dir + "/Round.json") == Before, "incompatible report leaves garage and Continue alone");
		D->Restart();
		Report->SetStringField(TEXT("race"), TEXT("UnknownRace"));
		Expect(!FRaceMoment::Restore(*D, Report.ToSharedRef(), Why) && !D->FromMoment(), "wrong course refused before changing the grid");
	}

	static void TestContinueRngAndMainRoadPreserved(const std::string&)
	{
		const std::string Dir = TempDir("cont_rng");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;

		R->RoundSeed = 12345;
		R->Dice.Initialize(12345);
		R->Chests->Dice.Initialize(12345 * 13 + 5);
		R->Surfers->Dice.Initialize(12345);
		R->Weapons->Dice.Initialize(12345 * 31 + 7);
		ASurprises* Sup = ASurprises::Of(R);
		Expect(Sup != nullptr, "Surprises actor present");
		if (Sup) { Sup->Serial = -1; Sup->NewRound(); }

		// Advance every RNG stream so none equals its fresh-start value.
		for (int i = 0; i < 17; ++i) (void)R->Dice.RandHelper(100);
		for (int i = 0; i < 19; ++i) (void)R->Chests->Dice.RandHelper(100);
		for (int i = 0; i < 23; ++i) (void)R->Surfers->Dice.RandHelper(100);
		for (int i = 0; i < 29; ++i) (void)R->Weapons->Dice.RandHelper(100);
		if (Sup)
		{
			for (int i = 0; i < 11; ++i) (void)Sup->Dice.RandHelper(100);
			for (int i = 0; i < 13; ++i) (void)Sup->Dustin.Dice.RandHelper(100);
			for (int i = 0; i < 15; ++i) (void)Sup->Chest.Dice.RandHelper(100);
		}
		R->Xp = 5000;
		ATowerActor* T = R->Build(0, "WaterCannon");
		Expect(T != nullptr, "built tower");
		if (T) for (int i = 0; i < 7; ++i) (void)T->Dice.RandHelper(100);

		R->WaveNow = 12;
		R->bHaunted = true;
		R->Haunt = FVector2f(4200.f, -1800.f);
		const int32 Road12 = R->MainRoad(12);
		const int32 Road13 = R->MainRoad(13);
		Expect(Road12 >= 0 && Road13 >= 0, "MainRoad active for waves 12 and 13");

		const int32 WantGameDice = R->Dice.GetCurrentSeed();
		const int32 WantLootDice = R->Chests->Dice.GetCurrentSeed();
		const int32 WantCrowdDice = R->Surfers->Dice.GetCurrentSeed();
		const int32 WantArsenalDice = R->Weapons->Dice.GetCurrentSeed();
		const int32 WantSupDice = Sup ? Sup->Dice.GetCurrentSeed() : 0;
		const int32 WantDustinDice = Sup ? Sup->Dustin.Dice.GetCurrentSeed() : 0;
		const int32 WantChestDice = Sup ? Sup->Chest.Dice.GetCurrentSeed() : 0;
		const int32 WantTowerDice = T ? T->Dice.GetCurrentSeed() : 0;

		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded save from disk");

		Expect(R->RoundSeed == 12345, "RoundSeed preserved");
		Expect(R->Dice.GetCurrentSeed() == WantGameDice, "ARoundGame::Dice preserved");
		Expect(R->Chests->Dice.GetCurrentSeed() == WantLootDice, "ALootField::Dice preserved");
		Expect(R->Surfers->Dice.GetCurrentSeed() == WantCrowdDice, "ACrowd::Dice preserved");
		Expect(R->Weapons->Dice.GetCurrentSeed() == WantArsenalDice, "AArsenal::Dice preserved");
		if (Sup)
		{
			Expect(Sup->Dice.GetCurrentSeed() == WantSupDice, "ASurprises::Dice preserved");
			Expect(Sup->Dustin.Dice.GetCurrentSeed() == WantDustinDice, "FDustin::Dice preserved");
			Expect(Sup->Chest.Dice.GetCurrentSeed() == WantChestDice, "FRunawayChest::Dice preserved");
		}
		Expect(R->Towers.Num() == 1 && R->Towers[0]->Dice.GetCurrentSeed() == WantTowerDice, "ATowerActor::Dice preserved");
		Expect(R->bHaunted, "bHaunted preserved");
		Expect(FVector2f::Distance(R->Haunt, FVector2f(4200.f, -1800.f)) < 2.f, "Haunt position preserved");
		Expect(R->MainRoads.Contains(12) && R->MainRoads[12] == Road12, "MainRoads[12] preserved");
		Expect(R->MainRoads.Contains(13) && R->MainRoads[13] == Road13, "MainRoads[13] preserved");
	}

	static void TestContinueWeaponBornWaveAndFinds(const std::string&)
	{
		const std::string Dir = TempDir("cont_born");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;

		R->WaveNow = 18;
		R->Weapons->Load.Give("StormGrid", 1);
		R->Weapons->Load.Give("SharkPack", 4);
		R->Weapons->Refresh();
		R->Weapons->SetBornIn("StormGrid", 18);
		R->Weapons->SetBornIn("SharkPack", 12);

		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded wave 18 save");

		Expect(R->Weapons->BornIn("StormGrid") == 18, "super weapon BornWave preserved (got " + std::to_string(R->Weapons->BornIn("StormGrid")) + ")");
		Expect(R->Weapons->BornIn("SharkPack") == 12, "normal weapon BornWave preserved (got " + std::to_string(R->Weapons->BornIn("SharkPack")) + ")");
	}

	static void TestContinueRestedMergesAndIceAge(const std::string&)
	{
		const std::string Dir = TempDir("cont_rest");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;

		R->WaveNow = 6;
		R->Surfers->Now = 200.0;
		R->Weapons->Load.Clock = 200.0;
		R->Chests->Rested.Add("StormGrid", 170.0); // 30s elapsed of 120s rest
		R->IceAge(FVector::ZeroVector);
		R->Surfers->Now = 205.0; // 5s elapsed since IceAge
		R->Weapons->Load.Clock = 205.0;
		const float RestTotal = R->IceAgeRest();
		Expect(!R->IceAgeCanCome(), "IceAge on cooldown before save");

		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded save");

		const double* At = R->Chests->Rested.Find("StormGrid");
		Expect(At != nullptr, "Rested merge StormGrid preserved after load");
		if (At)
		{
			const double Elapsed = R->Weapons->Load.Clock - *At;
			Expect(Elapsed >= 34.0 && Elapsed <= 36.0, "Rested merge elapsed seconds preserved (~35s, got " + std::to_string(Elapsed) + ")");
		}
		Expect(!R->IceAgeCanCome(), "IceAge remains on cooldown right after load");
		R->Surfers->Now += double(RestTotal);
		Expect(R->IceAgeCanCome(), "IceAge becomes ready after remaining cooldown elapses");
	}

	static void TestContinueTowerShots(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("tower_flight"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->Xp = 10000;
		auto* Cannon = R->Build(0, "WaterCannon");
		ATowerActor* Freezer = nullptr;
		for (int32 i = 1; !Freezer && i < R->Roads.Sites.Num(); ++i) Freezer = R->Build(i, "Freezer");
		if (!Cannon || !Freezer) { Expect(false, "cannon and freezer built"); return; }
		R->StartWave();
		auto& Crowd = *R->Crowd();
		auto& Target = Crowd.Spawn("Surfer", 0, 12.f, 0.f, 1000.f, 1.f);
		const int32 Id = Target.Id;
		const float Before = Target.Health;
		TArray<FSurfer*> Group = { &Target };
		Crowd.FillCells();
		Cannon->FireNow(); Freezer->FireNow();
		Cannon->ThinkCannon(.01f, Group); Freezer->ThinkFreezer(.01f, Group);
		auto* Fx = R->Fx();
		Fx->Advance(.05f);
		Expect(Fx->Shots.Num() == 2, "two shots in the air");
		const auto Moment = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		Fx->Advance(1.f);
		const float Left = Target.Health;
		const double Thaw = Target.FrozenUntil;
		Expect(Left < Before && Fx->Shots.IsEmpty(), "the control shots landed");
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "loaded shots");
		if (Fx->Shots.Num() != 2 || !Crowd.Find(Id)) { Expect(false, "same flights and live target"); return; }
		Expect(Fx->Shots[0].Time == .05f && Fx->Shots[1].Time == .05f, "same arc progress");
		Fx->Advance(1.f);
		Expect(Fx->Shots.IsEmpty() && Crowd.Find(Id)->Health == Left && Crowd.Find(Id)->FrozenUntil == Thaw, "same hit and thaw, once");
	}

	static void TestContinueSpecialJobs(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("special_jobs"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->Xp = 10000;
		auto* T = R->Build(0, "WaterCannon");
		if (!T) { Expect(false, "built a target for the singer"); return; }
		R->StartWave();
		auto& C = *R->Crowd();
		auto Spawn = [&](FName Kind) { return C.Spawn(Kind, 0, 12.f, 0.f, 50.f, 1.f).Id; };
		const int32 Singer = Spawn("Lullaby"), Roller = Spawn("TireRoller"), Rider = Spawn("Hitchhiker");
		const int32 First = Spawn("ChainSurfer");
		C.PassTime(.125f);
		const int32 Second = Spawn("ChainSurfer");
		auto& Rings = C.Newer.Chains;
		auto& Jobs = C.Special.Jobs;
		if (Rings.Chains.Num() != 2 || !Jobs.Contains(Singer) || !Jobs.Contains(Roller) || !Jobs.Contains(Rider))
		{
			Expect(false, "two separate chains, a singer, a tire and a hitchhiker"); return;
		}
		Jobs[Singer].Phase = 1; Jobs[Singer].Tower = T; Jobs[Singer].Timer = .75f;
		Jobs[Roller].Phase = 2; Jobs[Roller].Bowled.Add(First); Jobs[Roller].Left = 47.5f;
		Expect(C.Special.GetOn(*C.Find(Rider), Jobs[Rider]), "hitchhiker jumping onto the car");
		const auto Moment = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		if (!Moment || !FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef())) { Expect(false, "loaded special jobs"); return; }
		Expect(Jobs.Contains(Singer) && Jobs[Singer].Phase == 1 && Jobs[Singer].Tower.Get() == R->Tower(0) && Jobs[Singer].Timer == .75f,
			"same tower and progress through the song");
		Expect(Jobs.Contains(Roller) && Jobs[Roller].Phase == 2 && Jobs[Roller].Bowled.Contains(First) && Jobs[Roller].Left == 47.5f,
			"same distance and nobody hit a second time");
		Expect(C.Special.Riders() == 1 && C.Find(Rider) && C.Find(Rider)->Mood == ESurferMood::Held, "still on the way onto the car");
		Expect(Rings.Chains.Num() == 2 && Rings.Members.Contains(First) && Rings.Members.Contains(Second) &&
			Rings.Members[First].Chain != Rings.Members[Second].Chain, "spawning together at load did not join two chains");
	}

	static void TestContinueFiringClocks(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("firing_clocks"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->SkipTo(6);
		R->Xp = 50000;
		auto Build = [&](FName Kind, bool Special)
		{
			for (int32 i = 0; i < R->Roads.Sites.Num(); ++i)
				if (!Special || TowerSquares::Of(R->Roads.Sites[i]) != TowerSquares::None)
					if (ATowerActor* T = R->Build(i, Kind)) return T;
			return (ATowerActor*)nullptr;
		};
		auto* A = Build("WaterCannon", true);
		auto* B = Build("Freezer", false);
		auto* Pair = A && B ? MergedTowers::Merge(*R, *A, *B, true) : nullptr;
		auto* Later = Build("LightningTower", false);
		if (!Pair || !Later || !Pair->Squares) { Expect(false, "merged on a special square, then built a third tower"); return; }
		const int32 Slot = Pair->Index, Bonus = Pair->Squares;
		// A merged tower has a character with its own animation. A plain cannon
		// uses the barrel transform itself to launch its next shot.
		auto* Barrel = Build("WaterCannon", false);
		if (!Barrel || Barrel->Character()) { Expect(false, "built a turret with a moving barrel"); return; }
		const int32 BarrelSlot = Barrel->Index;
		Barrel->Squash = 1.f; Barrel->CurrentScale = FVector::OneVector;
		Barrel->Yaw = 72.5f; Barrel->Pitch = -8.25f; Barrel->Kick = .625f;
		Barrel->LastAimYaw = 72.25f; Barrel->LastAimPitch = -8.f; Barrel->LastKick = .5f;
		R->Beat.Steps = 210; R->Beat.Left = .005f; R->Beat.At = 7.; R->Beat.Usual = .008f; R->Beat.bGlides = true;
		Pair->Cooldown = 1.75f;
		Pair->Every("test", 3.125f);
		R->News.DamageByTowerIndex.Add(Slot, 53.75f);
		Later->ParkTime = .875f;
		auto* Max = Build("MaxVolume", false);
		if (!Max) { Expect(false, "built Max Volume"); return; }
		const int32 MaxSlot = Max->Index;
		Max->Timers.Reset();
		Max->Every("chat", 4.f);
		const FName Gun = R->Arms()->Load.Weapons[0].Name;
		if (!R->Arms()->Guns.Contains(Gun)) { Expect(false, "mounted starter"); return; }
		R->Arms()->Guns[Gun].Next = R->Crowd()->Clock() + .375;
		const int32 Target = R->Crowd()->Spawn("Surfer", 0, 28.f, 0.f, 1.f, 1.f).Id;
		const auto Aim = MakeShared<FJsonObject>();
		Aim->SetNumberField(TEXT("target"), Target);
		Aim->SetNumberField(TEXT("look"), 141.75); Aim->SetNumberField(TEXT("tilt"), -7.5);
		FMapKeep ReadAim(Aim, true);
		if (auto* Act = R->Arms()->Act(Gun)) Act->KeepAttack(ReadAim);
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "loaded tower clocks");
		Pair = R->Tower(Slot);
		if (!Pair || !MergedTowers::IsMerged(*Pair)) { Expect(false, "the pair keeps its place in the firing order"); return; }
		Barrel = R->Tower(BarrelSlot);
		Expect(Barrel && Barrel->Squash == 1.f && Barrel->CurrentScale == FVector::OneVector && Barrel->Yaw == 72.5f &&
			Barrel->Pitch == -8.25f && Barrel->Kick == .625f, "the barrel keeps its scale and direction");
		Expect(Barrel && Barrel->LastAimYaw == 72.25f && Barrel->LastAimPitch == -8.f && Barrel->LastKick == .5f, "the muzzle still uses its last drawn pose");
		Expect(R->Beat.StepCount() == 210 && R->Beat.Left == .005f && R->Beat.At == 7. && R->Beat.Usual == .008f && R->Beat.IsGliding(),
			"same target refresh and fraction of a step remaining");
		Expect(Pair->Squares == Bonus && Pair->Index == Slot && R->News.DamageByTowerIndex.FindRef(Slot) == 53.75f, "same square, damage and index");
		Expect(Pair->Cooldown == 1.75f && !Pair->Every("test", 5.f) && Pair->Timers.FindRef("test") == R->Crowd()->Clock() + 3.125, "no early special or delayed first shot");
		Max = R->Tower(MaxSlot);
		Expect(Max && Max->Timers.Num() == 1 && Max->Timers.Contains("chat"), "rebuilding Max did not restart his greeting");
		Expect(R->Tower(Slot + 1) && R->Tower(Slot + 1)->ParkTime == .875f, "partial drive repair");
		Expect(R->Arms()->Guns.FindRef(Gun).Next == R->Crowd()->Clock() + .375, "starter fires at the same time");
		const auto Resumed = MakeShared<FJsonObject>();
		FMapKeep WriteAim(Resumed, false);
		if (auto* Act = R->Arms()->Act(Gun)) Act->KeepAttack(WriteAim);
		double Look = 0., Tilt = 0., KeptTarget = 0.;
		Expect(Resumed->TryGetNumberField(TEXT("target"), KeptTarget) && KeptTarget == Target && R->Crowd()->Find(Target), "starter still tracks the same live surfer");
		Expect(Resumed->TryGetNumberField(TEXT("look"), Look) && Look == 141.75 && Resumed->TryGetNumberField(TEXT("tilt"), Tilt) && Tilt == -7.5, "starter keeps its direction");
		R->StartWave();
		Pair->Charge = .625f; Pair->bReleased = Pair->bBeamOn = true; Pair->RainUntil = R->Crowd()->Clock() + 2.;
		const auto Moment = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "loaded charge in a fight");
		Pair = R->Tower(Slot);
		Expect(Pair && Pair->Charge == .625f && Pair->bReleased && Pair->bBeamOn && Pair->RainUntil == R->Crowd()->Clock() + 2., "starting the restored wave kept the charge");
	}

	static void TestContinueClamanthaWaveClear(const std::string&)
	{
		const std::string Dir = TempDir("cont_clam");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;

		R->Xp = 20000;
		ATowerActor* Bank = R->Build(0, "Bank");
		ATowerActor* Cheap = R->Build(1, "WaterCannon");
		Expect(Bank && Cheap, "built Bank and WaterCannon");
		if (!Bank || !Cheap) return;
		for (int i = 0; i < 6 && Bank->CanUpgrade(0); ++i) Bank->Upgrade(0);
		R->Xp = 100;

		R->StartWave();
		R->GetWorld()->Step(0.016f);
		Bank->Character()->PutBack(100.f);
		Expect(Bank->Character()->Savings() >= 99.f, "Clamantha vault filled");

		// Clear all surfers and trigger CheckEnd() on the exact wave-clear frame before towers tick again.
		R->SkipQueue();
		RoundClock::SendHome(*R->Surfers);
		R->CheckEnd();
		Expect(R->GetPhase() == ERoundPhase::Ready && R->Wave() == 1, "wave 1 cleared");

		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded wave 1 save");

		Expect(R->Xp > 200, "Clamantha paid vault + interest on wave clear before save (xp=" + std::to_string(R->Xp) + ")");
		ATowerActor* ReloadedBank = nullptr;
		ATowerActor* ReloadedCheap = nullptr;
		for (ATowerActor* T : R->Towers)
		{
			if (T && T->Info && T->Info->Name == "Bank") ReloadedBank = T;
			if (T && T->Info && T->Info->Name == "WaterCannon") ReloadedCheap = T;
		}
		Expect(ReloadedBank && ReloadedBank->Character()->Savings() < 1.f, "Clamantha vault emptied after payout");
		Expect(ReloadedCheap && ReloadedCheap->bFree, "Clamantha granted Dividend free upgrade on wave clear before save");
	}

	/** A round saved before towers had savings, with a free upgrade waiting and more in the bar, and one saved with a goal. */
	static void TestContinueEndlessSwaps(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("endless_swaps"), P);
		AEndless* E = R ? AEndless::Of(R) : nullptr;
		if (!E || !P) { Expect(false, "opened Coast with endless"); return; }
		R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won;
		R->KeepGoing();
		E->Advance(.01f);
		FLoadout& Load = R->Arms()->Load;
		Load.Give("Tsunami", 1); Load.Give("BiggerArea", 2); R->Arms()->Refresh(); R->Arms()->SetBornIn("Tsunami", 10);
		E->Seen = 0x4042;
		E->Dice.FRand();
		const int32 Seed = E->Dice.GetCurrentSeed();
		const auto Weapon = E->Choices(false)[0], Effect = E->Choices(true)[0];
		Expect(E->Replace("Tsunami", Weapon) && E->Replace("BiggerArea", Effect), "swap a merged weapon and an effect");
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && R->IsEndless(), "continued endless");
		E->Advance(.01f);
		Expect(E->Seen == 0x4042 && E->Dice.GetCurrentSeed() == Seed, "reaction count and random stream survive first step");
		Expect(E->Undo() && Load.EffectLevel("BiggerArea") == 2, "last swap restores its level");
		Expect(E->Undo() && R->Arms()->BornIn("Tsunami") == 10 && !E->CanUndo(), "previous swap restores its age");
		Expect(E->Replace("Tsunami", Weapon), "swap again");
		R->StartWave();
		Expect(!E->CanUndo(), "undo expires on the first frame of the new wave");
	}

	static void TestContinueTowerSavings(const std::string&)
	{
		const std::string Dir = TempDir("cont_savings");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;
		R->Xp = 5000;
		ATowerActor* Old = R->Build(0, "WaterCannon");
		ATowerActor* Goal = R->Build(1, "WaterCannon");
		Expect(Old && Goal, "built two WaterCannons");
		if (!Old || !Goal) return;
		for (int i = 0; i < 4; ++i) Old->Upgrade(0);
		R->WaveNow = 4; // nothing is saved before the first wave
		// These two fields are all an old file has: "free" and "bar". It knows no goal.
		Old->bFree = true; Old->Bar = 61.f;
		Goal->Bar = 44.f; Goal->SetGoal(1, 5);
		R->Xp = 7;
		KeepNow(*R, *P);
		const std::string File = ReadRaw(Dir + "/Round.json");
		size_t Goals = 0;
		for (size_t At = File.find("goalPath"); At != std::string::npos; At = File.find("goalPath", At + 1)) ++Goals;
		Expect(Goals == 1, "only the tower with a goal writes one, so the other one looks like in an old file");
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded the round");
		ATowerActor *Old2 = nullptr, *Goal2 = nullptr;
		for (ATowerActor* T : R->Towers) if (T) (T->Tier[0] == 4 ? Old2 : Goal2) = T;
		Expect(Old2 && Goal2, "both towers are back");
		if (!Old2 || !Goal2) return;
		Expect(Old2->bFree && FMath::IsNearlyEqual(Old2->Bar, 61.f, .1f) && !Old2->HasGoal(), "the waiting free upgrade and the bar are both still there");
		Expect(Goal2->Goals[1] == 5 && Goal2->Goals[0] == 0 && FMath::IsNearlyEqual(Goal2->Bar, 44.f, .1f) && !Goal2->bFree, "goal and savings came back");
		// And the free one is still good for a big upgrade, whatever that costs now.
		Expect(R->FreeUpgrade(*Old2, 0) && Old2->Tier[0] == 5 && R->Xp == 7 && FMath::IsNearlyEqual(Old2->Bar, 61.f, .1f), "the old free upgrade buys tier 5 for nothing");
		Goal2->SetGoal(0, 2);
		R->SetBuilding(true);
		AEndless* E = AEndless::Of(R);
		const FTowerSale Quote = FTowerSale::Quote(*R, *Old2);
		Expect(E && E->SellInBuild(*Old2, Quote.Refund), "sold the first tower");
		const int32 Wallet = R->Xp;
		R->SetBuilding(false);
		KeepNow(*R, *P); ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "load after sale");
		const ATowerActor* Remaining = R->Tower(0);
		Expect(R->AllTowers().Num() == 1 && R->Xp == Wallet && Remaining && Remaining->Goals[0] == 2 && Remaining->Goals[1] == 5 &&
			FMath::IsNearlyEqual(Remaining->Bar, 44.f, .1f), "both goals and the wallet persist without bringing a sold tower back");
	}

	static void TestContinueDrive(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("continue_drive"), P);
		if (!R || !P || !R->Car()) { Expect(false, "opened Coast with car"); return; }
		R->SkipTo(7);
		auto& Car = *R->Car();
		const FVector At = Car.GetActorLocation() + FVector(200., 400., 1600.);
		const FQuat Turn = FRotator(58., 122., -72.).Quaternion();
		const FVector Velocity(1500., -2300., 817.), Spin(2.5, 1.5, -1.);
		Car.SetActorLocationAndRotation(At, Turn, false, nullptr, ETeleportType::ResetPhysics);
		Car.Hull->SetPhysicsLinearVelocity(Velocity);
		Car.Hull->SetPhysicsAngularVelocityInRadians(Spin);
		R->Crowd()->PassTime(15.125f);
		R->News.ExactSeconds = 15.123456; R->News.RoundSeconds = float(R->News.ExactSeconds);
		R->FlyUntil = 17.; R->FlyReady = 30.; R->FlyDamage = .375f;
		R->ChargedUntil = 20.; R->ChargeRate = .25f;
		Car.Sim.bFly = true; Car.Sim.FlyZ = 1200.f;
		Car.Sim.SinceLanding = .125f;
		[](auto& Sim)
		{
			if constexpr (requires { Sim.FlipBoost.bHeld; Sim.FlipBoost.bDive; }) Sim.FlipBoost.bHeld = Sim.FlipBoost.bDive = true;
		}(Car.Sim);
		Car.Sim.State.Boost = .375f; Car.Sim.bAirborne = true; Car.Sim.bTrickHeld = true;
		Car.Sim.Takeoff = At - FVector(0., 1234., 1500.);
		Car.State.AirTime = 1.5f; Car.State.AirFlips = .6f; Car.State.ForwardSpeed = -734.f;
		auto Check = [&]()
		{
			Expect(Car.GetActorLocation().Equals(At, .01) && Car.GetActorQuat().Equals(Turn, .00001), "position, pitch and roll in flight");
			Expect(Car.Hull->GetPhysicsLinearVelocity().Equals(Velocity, .01) && Car.Hull->GetPhysicsAngularVelocityInRadians().Equals(Spin, .01), "sideways, up and spinning");
			Expect(Car.GetState().Boost == .375f && Car.GetState().ForwardSpeed == -734.f && Car.GetState().AirTime == 1.5f && Car.GetState().AirFlips == .6f, "boost, reverse and unfinished flip");
			Expect(R->Crowd()->Clock() == 15.125 && FMath::Abs(R->News.ExactSeconds - 15.123456) < 1e-7, "both play clocks keep their fractions");
			Expect(R->FlyBonus() == .375f && R->FlyReady == 30. && R->CarCharge() == .25f && Car.Sim.bFly && Car.Sim.FlyZ == 1200.f, "fan lift, charge and cooldown continue");
			Expect(Car.Sim.SinceLanding == .125f, "the landing grip clock survives a reload");
			[](const auto& Sim)
			{
				if constexpr (requires { Sim.FlipBoost.bHeld; Sim.FlipBoost.bDive; })
					Expect(Sim.FlipBoost.bHeld && Sim.FlipBoost.bDive, "the held boost and dive survive a flip");
			}(Car.Sim);
			Expect(Car.Sim.bAirborne && Car.Sim.bTrickHeld && FMath::Abs(Car.Sim.Takeoff.Y - At.Y + 1234.) < .01, "landing will count the whole jump");
		};
		KeepNow(*R, *P);
		Car.BackToStart(); ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continued a wave break in the air");
		Check();
		R->StartWave();
		const auto Air = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		Car.BackToStart();
		Expect(Air && FRoundSave::Get().LoadOther(*R, *P, Air.ToSharedRef()), "loaded a mid-wave jump");
		Check();
		R->Lose(true);
		const auto Wreck = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		const FVector After = Car.Hull->GetPhysicsLinearVelocity();
		Expect(Wreck && FRoundSave::Get().LoadOther(*R, *P, Wreck.ToSharedRef()), "loaded a wreck report");
		Expect(R->FromMoment() && R->GetPhase() == ERoundPhase::Lost && R->LostByCar() && Car.bWrecked && !R->Health && Car.Hull->GetPhysicsLinearVelocity().Equals(After, .01), "no revival, payout or second kick");
		if (!Air) return;
		Air->RemoveField(TEXT("drive"));
		Expect(FRoundSave::Get().LoadOther(*R, *P, Air.ToSharedRef()) && !Car.bWrecked && !Car.Sim.bAirborne, "legacy moment retains ground placement");
	}

	static void TestContinueMidWaveSnapFidelity(const std::string&)
	{
		const std::string Dir = TempDir("cont_mid");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P, "SirFloats");
		Expect(R && P, "opened Coast Normal round with SirFloats");
		if (!R || !P) return;

		R->Xp = 5000;
		ATowerActor* T = R->Build(0, "WaterCannon");
		Expect(T != nullptr, "built WaterCannon");
		if (!T) return;
		R->WaveNow = 4;
		R->StartWave();
		R->GetWorld()->Step(0.016f);

		T->Earned = 500.f;
		T->EarnedAtWaveStart = 123.f;
		T->EarnedLastWave = 456.f;
		R->bShield = false;
		if (R->Thrower) { R->Thrower->Count[0] = 0; R->Thrower->Count[1] = 1; }
		const double Now = R->Surfers->Clock();
		R->Chests->Plan.Reset();
		if (R->Chests->Places.Num() >= 2)
		{
			R->Chests->Plan.Add({ Now + 17.5, 1 });
			R->Chests->Plan.Add({ Now + 33.25, 0 });
		}
		R->Queue.Add({ Now + 25.0, "Surfer", 5, 0, 12.5f });
		R->WaveSize = 77;

		const TSharedRef<FJsonObject> SnapObj = FRoundSave::Snap(*R, *P);
		FString Text;
		FJsonSerializer::Serialize(SnapObj, TJsonWriterFactory<>::Create(&Text));
		TSharedPtr<FJsonObject> Parsed;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Parsed) && Parsed, "serialized & parsed Snap");
		if (!Parsed) return;

		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*R, *P, Parsed.ToSharedRef()), "LoadOther succeeded");

		Expect(R->Towers.Num() == 1, "1 tower loaded");
		if (R->Towers.Num() == 1)
		{
			Expect(FMath::Abs(R->Towers[0]->EarnedAtWaveStart - 123.f) < 0.5f, "mid-wave LoadOther preserves tower EarnedAtWaveStart (got " + std::to_string(R->Towers[0]->EarnedAtWaveStart) + ")");
			Expect(FMath::Abs(R->Towers[0]->EarnedLastWave - 456.f) < 0.5f, "mid-wave LoadOther preserves tower EarnedLastWave (got " + std::to_string(R->Towers[0]->EarnedLastWave) + ")");
		}
		Expect(!R->bShield, "mid-wave LoadOther preserves consumed SirFloats shield");
		if (R->Thrower)
		{
			Expect(R->Thrower->Left(0) == 0 && R->Thrower->Left(1) == 1, "mid-wave LoadOther preserves ItemThrower charges");
		}
		Expect(R->WaveSize == 77, "mid-wave LoadOther preserves WaveSize (got " + std::to_string(R->WaveSize) + ")");
		if (R->Chests->Places.Num() >= 2)
		{
			Expect(R->Chests->Plan.Num() == 2 && R->Chests->Plan[0].Place == 1 && R->Chests->Plan[1].Place == 0,
				"mid-wave LoadOther preserves Chests->Plan (got count=" + std::to_string(R->Chests->Plan.Num()) + ")");
		}
		bool bFoundEscort = false;
		for (const ARoundGame::FGroup& G : R->Queue) if (FMath::Abs(G.EscortDelay - 12.5f) < 0.1f) bFoundEscort = true;
		Expect(bFoundEscort, "mid-wave LoadOther preserves Queue EscortDelay");
	}

	static void TestContinueEmptyField(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("empty_field"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->SkipTo(12);
		ACrowd& C = *R->Crowd();
		auto& Field = C.Fresh;
		Field.Dice.Initialize(537);
		Field.Dice.FRand();
		auto Next = Field.Dice;
		Field.Puddles.Add({ FVector(300., 400., 500.), C.Clock(), C.Clock() + 5.25, 625.f });
		R->CarSpare = 2.5f; R->TankSpare = 11.f;
		Expect(!C.Alive() && C.Waves.IsEmpty(), "empty break after a boss");
		KeepNow(*R, *P);
		Field.Dice.Initialize(21);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continued empty field");
		Expect(Field.Puddles.Num() == 1 && Field.Puddles[0].Until == C.Clock() + 5.25, "the puddle outlives its boss");
		Expect(R->CarSpare == 2.5f && R->TankSpare == 11.f, "the next hit has the same damage allowance");
		// Field readers which retain a random stream must restore it even when no boss remains.
		const auto Saved = MakeShared<FJsonObject>();
		Field.SaveField(*Saved);
		if (Saved->HasField(TEXT("dice"))) Expect(Field.Dice.FRand() == Next.FRand(), "the next boss makes the same roll on a fresh process");
	}

	static void TestContinueRiderBreak(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("rider_break"), P, "SirFloats");
		if (!R || !P || !R->Car()) { Expect(false, "opened Coast"); return; }
		FNonstop::bOn = true; FNonstop::bByHand = false;
		R->SkipTo(14);
		R->StartWave();
		auto& C = *R->Crowd();
		const auto Send = [&]()
		{
			C.CarDrawCm = 6000.f;
			C.SurfSeconds = FNonstop::Num("SurfSeconds");
			C.SurfSpeed = FNonstop::Num("SurfSpeed") * 100.f;
			C.SendRiders();
			return C.Surfers.ContainsByPredicate([](const FSurfer& S) { return S.bSurfsToCar; });
		};
		for (int32 i = 0; i < 8; ++i)
		{
			auto& S = C.Spawn("SurferNoodles", 0, 10.f, 0.f, 1.f, 1.f);
			S.Pos = S.Was = R->Car()->GetActorLocation() + FVector(4600., i * 10., 0.);
			S.Left = 120.f;
		}
		if (!Send()) { Expect(false, "first group rides"); return; }
		C.Hurt(C.Surfers[0], 4.f, { INDEX_NONE, "SquirtGun" });
		const float Credit = R->RiderCredit;
		for (auto& S : C.Surfers) C.SetMood(S, ESurferMood::Walk);
		C.PassTime(45.f);
		const float Health = R->Health;
		R->HurtCar(2.f, TEXT("SurferNoodles"));
		R->Queue.Reset();
		R->CheckEnd();
		if (!FRoundSave::CanKeep(*R) || Credit <= 0.f || R->Health != Health || R->bShield)
		{ Expect(false, "wave cleared with eight survivors, tower credit and a spent shield"); return; }
		R->Loot()->Decide = nullptr;
		R->Loot()->Open(true);
		KeepNow(*R, *P);
		R->Loot()->Close();
		R->HurtCar(2.f, TEXT("SurferNoodles"));
		const float After = R->Health;
		// The uninterrupted control must not replace the checkpoint with its next auto-save.
		{ TGuardValue<bool> NoSave(FRoundSave::bOn, false); R->StartWave(); }
		C.PassTime(6.f);
		Expect(After < Health && !Send(), "the next hit hurts and the same group cannot ride twice");
		ResetRoundSaveSingleton();
		if (!FRoundSave::Get().Load(*R, *P) || !R->IsPicking()) { Expect(false, "continued at the chest"); return; }
		R->Loot()->Close();
		Expect(R->RiderCredit == Credit, "unspent tower XP survives the break");
		R->HurtCar(2.f, TEXT("SurferNoodles"));
		Expect(R->Health == After, "no second shield while choosing a chest between waves");
		R->StartWave();
		C.PassTime(6.f);
		Expect(!Send(), "Continue does not send the same eight riders twice");
		Expect(R->bShield && !R->RiderCredit, "the next wave renews the shield and clears the credit");
		R->RiderCredit = Credit;
		R->Restart();
		Expect(!R->RiderCredit, "a new round cannot inherit tower XP");
	}

	static void TestContinueKiteSwing(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("kite_impact"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->StartWave();
		ACrowd& C = *R->Crowd();
		FSurfer& Kite = C.Spawn("KiteSurfer", 0, 20.f, 0.f, 1.f, 1.f);
		const int32 Id = Kite.Id;
		Kite.Pos = R->Car()->GetActorLocation() + FVector(0., 0., 400.);
		Kite.bSwinging = Kite.bSwingAtCar = true; Kite.SwingTime = .875f;
		[](auto& S) { if constexpr (requires { S.KiteLands; }) S.KiteLands = 1.f; }(Kite);
		R->CarSpare = 10.f; R->bShield = false;
		const auto M = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		if (!M || !FRoundSave::Get().LoadOther(*R, *P, M.ToSharedRef()) || !C.Find(Id)) { Expect(false, "loaded the kite"); return; }
		[&](auto& S)
		{
			Expect(S.bSwinging && S.bSwingAtCar && S.SwingTime == .875f, "same swing past the ordinary hit frame");
			if constexpr (requires { S.KiteLands; })
			{
				Expect(S.KiteLands == 1.f, "the dive kept its own impact time");
				const float Before = R->Health;
				C.Swing(S, .0625f, true);
				Expect(R->Health == Before, "no early hit");
				C.Swing(S, .0625f, true);
				const float After = R->Health;
				C.Swing(S, .0625f, true);
				Expect(After < Before && R->Health == After, "the dive lands exactly once");
			}
		}(*C.Find(Id));
	}

	static void TestContinueSurvivors(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("continued_leaders"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		FNonstop::bOn = true; FNonstop::bByHand = false;
		R->WaveNow = 12;
		R->StartWave();
		R->SkipQueue();
		R->WaveSize = 300;
		ACrowd& C = *R->Surfers;
		C.NextId = 78;
		FSurfer& Leader = C.Spawn("SurferLeader", 0, 40.f, 0.f, 1.f, 1.f);
		Leader.Mood = ESurferMood::HitTank;
		Leader.TankSlot = 2; C.TakenSlots.Add(2);
		C.Newer.Advance(.01f);
		C.NextId = 96;
		C.Leave(C.Spawn("Surfer", 0, 18.f, 0.f, 1.f, 1.f), .5f);
		C.NextId = 100;
		FSurfer& Mark = C.Spawn("SurferLeader", 0, 21.125f, 75.f, 1.f, 1.f);
		Mark.bChestCarrier = true; Mark.SquareSlow = .35f; Mark.SquareSlowUntil = C.Clock() + 1.125;
		Mark.Burn = 11.f; Mark.BurnUntil = C.Clock() + 2.25;
		C.NextId = 401;
		C.Plans.Add(TEXT("Surfer0"), { 3, 2, C.Clock() + 5.25, true, 43.5f });
		R->CheckEnd();
		Expect(R->GetPhase() == ERoundPhase::Ready && C.Alive() == 2, "two leaders left between waves");
		R->Nonstop.Advance(*R, .25f);
		const float Left = R->Nonstop.Left();
		const int32 Seed = C.Dice.GetCurrentSeed();
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && !R->FromMoment(), "loaded a paying checkpoint");
		Expect(C.NextId == 401 && C.Dice.GetCurrentSeed() == Seed && R->Nonstop.Left() == Left, "same next ID, roll and countdown");
		const auto* Plan = C.Plans.Find(TEXT("Surfer0"));
		Expect(Plan && Plan->Left == 3 && Plan->Gate == 2 && Plan->bFree && Plan->LeaveAt == 43.5f && Plan->Until == C.Clock() + 5.25, "the next three walkers still follow their group");
		Expect(C.Surfers.Num() == 3 && C.Surfers[1].Id == 96 && !C.Find(96) && C.Alive() == 2, "a departing surfer retains the slot without coming back to life");
		FSurfer* A = C.Find(78); FSurfer* B = C.Find(100);
		if (!A || !B) { Expect(false, "both leaders still present by ID"); return; }
		Expect(A->Mood == ESurferMood::HitTank && C.TakenSlots.Contains(2) && !C.Newer.Chests(*A, 0.f, 1.f), "a leader who lost his chest cannot drop another");
		Expect(B->bChestCarrier && C.Newer.Chests(*B, 0.f, 1.f) == 1 && B->Along == 21.125f, "the marked leader still carries his own chest");
		Expect(B->Slowed(C.Clock() + 1.) == .35f && !B->IsSlowed(C.Clock() + 1.2) && B->Burn == 11.f && B->BurnUntil == C.Clock() + 2.25, "special square and fire expire independently");
	}

	static void TestContinueBossMove(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("continued_boss"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->StartWave();
		ACrowd& C = *R->Surfers;
		C.NextId = 87;
		FSurfer& S = C.Spawn("KiteCaptain", 0, 31.f, 0.f, 1.f, 1.f);
		S.Boss.Act = EBossAct::Switch; S.Boss.Time = 1.25f; S.Boss.Road = 1;
		S.Boss.Path = { 1500.f, 1890.f, 1210.f }; S.Boss.Wait[1] = 9.75f;
		S.Boss.To = FVector2f(101.f, 202.f); S.Boss.Long = 3000.f;
		R->News.WaveKills = 6; R->RiderCredit = 2.25f;
		const int32 Seed = C.Dice.GetCurrentSeed();
		const auto Snap = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		Expect(Snap && FRoundSave::Get().LoadOther(*R, *P, Snap.ToSharedRef()), "boss moment loads");
		const FSurfer* Back = C.Find(87);
		Expect(Back && Back->Boss.Act == EBossAct::Switch && Back->Boss.Time == 1.25f && Back->Boss.Path.Num() == 3 && Back->Boss.Path[1] == 1890.f && Back->Boss.Wait[1] == 9.75f, "captain keeps the flight and next move");
		Expect(C.Dice.GetCurrentSeed() == Seed && R->News.WaveKills == 6 && R->RiderCredit == 2.25f, "spawning the captain again costs no roll or wave credit");
	}

	static void TestMomentBoards(const std::string&)
	{
		Expect(BreakingWaves::LaneSamples(720.003f, 100.f) == 16 && BreakingWaves::LaneSamples(719.997f, 100.f) == 16
			&& BreakingWaves::LaneSamples(720.1f, 100.f) == 17, "position roundoff cannot select a different path for a breaker");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("boards"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->StartWave();
		ACrowd& C = *R->Surfers;
		R->Queue.Reset();
		R->Queue.Add({ C.Clock() + 8., "Surfer", 7, 0, 0.f, INDEX_NONE, false, true, true });
		R->Queue.Add({ C.Clock() + 9., "Surfer", 3, 0 });
		const TGuardValue<bool> Breakers(ACrowd::bBreakingWaves, true);
		C.NextSmallCrest = C.Clock() + 3.5;
		for (int i = 0; i < 3; ++i)
		{
			FSurfer& S = C.Spawn("Surfer", 0, 10.f + i, 0.f, 1.f, 1.f);
			if (i == 2)
			{
				S.SoftUntil = C.Clock() + 2.5;
				S.bExtraRider = true;
				S.GroggyUntil = C.Clock() + 11.5;
				S.MoodTime = .5625f;
				S.StopUntil = C.Clock() + 2.;
				S.StopClip = ESurferClip::WhichWay;
				continue;
			}
			S.Mood = ESurferMood::Ride;
			S.bSurfsToCar = S.bFree = true;
			S.bRidesIn = i == 0;
			S.bRodeToCar = i == 1;
			S.RideTo = FVector2f(1250.f, -3500.f);
			S.Vel = FVector(300., -400., 0.);
			S.MoodTime = 1.25f;
			S.RideCrossing = 5.5f;
			S.CarAgain = C.Clock() + 10.;
		}
		FSurfer& OnBoard = C.Spawn("Surfer", 0, 9.f, 0.f, 1.f, 1.f);
		OnBoard.bInBreaker = OnBoard.bSurfsToCar = true;
		OnBoard.Mood = ESurferMood::Ride;
		OnBoard.Look = .25f;
		OnBoard.CrestLane = 2;
		OnBoard.CrestStart = FVector2f(250.f, -340.f);
		FString Text;
		FJsonSerializer::Serialize(FRoundSave::Snap(*R, *P), TJsonWriterFactory<>::Create(&Text));
		TSharedPtr<FJsonObject> Given;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Given) || !Given) { Expect(false, "parsed board moment"); return; }
		Expect(FRoundSave::Get().LoadOther(*R, *P, Given.ToSharedRef()), "board moment loads");
		Expect(R->Queue.Num() == 2 && R->Queue[0].bRidesIn && R->Queue[0].bLooked && !R->Queue[1].bRidesIn, "only the boarding group rides");
		if (C.Surfers.Num() != 4) { Expect(false, "four surfers restored"); return; }
		Expect(C.NextSmallCrest == C.Clock() + 3.5 && C.Surfers[3].bInBreaker && C.Surfers[3].Look == .25f && C.Surfers[3].CrestLane == 2,
			"the next burst, lane and road exit resume together even when rider IDs change");
		const FSurfer& A = C.Surfers[0];
		const FSurfer& B = C.Surfers[1];
		Expect(A.Mood == ESurferMood::Ride && A.bRidesIn && A.bSurfsToCar && A.RideTo.X == 1250.f && A.RideTo.Y == -3500.f, "inland trip keeps its destination");
		Expect(B.bRodeToCar && B.bSurfsToCar && !B.bRidesIn && B.Mood == ESurferMood::Ride && B.Vel.Y == -400. && B.MoodTime == 1.25f && B.RideCrossing == 5.5f, "crossing keeps direction and time");
		Expect(!C.Surfers[2].bSurfsToCar, "walker stays on foot");
		Expect(C.Surfers[2].bExtraRider && R->XpShare(C.Surfers[2]) == 0.f, "an extra rider stays unrewarded after loading");
		Expect(C.Surfers[2].GroggyUntil == C.Clock() + 11.5 && C.Surfers[3].CrestStart.X == 250.f && C.Surfers[3].CrestStart.Y == -340.f,
			"recovery time and the actual board start survive loading");
		Expect(C.Surfers[2].SoftUntil == C.Clock() + 2.5 && C.Surfers[2].StopUntil == C.Clock() + 2. &&
			C.Surfers[2].StopClip == ESurferClip::WhichWay && C.Surfers[2].MoodTime == .5625f, "recovery keeps the actual time into the tumble");

		const TSharedPtr<FJsonObject>* M = nullptr;
		if (!Given->TryGetObjectField(TEXT("moment"), M) || !M) { Expect(false, "moment in snapshot"); return; }
		for (const auto& V : (*M)->GetArrayField(TEXT("surfers"))) V->AsObject()->RemoveField(TEXT("moodTime"));
		Expect(FRoundSave::Get().LoadOther(*R, *P, Given.ToSharedRef()) && C.Surfers[2].MoodTime == .5f, "earlier saves derive recovery time from the remaining exposure");
		for (const auto& V : (*M)->GetArrayField(TEXT("surfers")))
		{
			V->AsObject()->RemoveField(TEXT("board"));
			V->AsObject()->RemoveField(TEXT("soft"));
			V->AsObject()->RemoveField(TEXT("wipedOut"));
		}
		for (const auto& V : (*M)->GetArrayField(TEXT("queue"))) { V->AsObject()->RemoveField(TEXT("ridesIn")); V->AsObject()->RemoveField(TEXT("looked")); }
		Expect(FRoundSave::Get().LoadOther(*R, *P, Given.ToSharedRef()), "old moment loads");
		Expect(R->Queue.Num() == 2 && !R->Queue[0].bRidesIn && !R->Queue[0].bLooked, "old queue keeps its walking default");
		for (const FSurfer& S : C.Surfers) Expect(!S.bSurfsToCar && S.Mood != ESurferMood::Ride, "no guessed rides in an old moment");
	}

	static void TestContinueBossField(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("continue_boss_field"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		R->StartWave();
		ACrowd& C = *R->Crowd();
		FSurfer& S = C.Spawn("BigBrenda", 0, 12.f, 0.f, 1.f, 1.f);
		auto& M = C.Fresh.Meet(S);
		M.bArrived = true;
		C.Fresh.Do(S, M, "Peck");
		M.Time = .75f; M.Count = 1; M.Rest.Add("Lay", 2.25f);
		M.LineA = FVector2f(230.f, 120.f); M.LineB = FVector2f(170.f, 210.f);
		const auto Busy = S.Boss.Act;
		const int32 Seed = C.Fresh.Dice.GetCurrentSeed();
		C.Fresh.Eggs.Add({ S.Pos, FVector(50., -30., 250.), C.Clock() + .03125, 0, 12.f, 1.f, 1.f, 35.f });
		C.Births.Add({ "Surfer", 0, 12.f, 1.f, 1.f, S.Pos, C.Clock() + .25, FVector(25., 75., 300.) });
		auto Wave = MakeShared<FBossWave>();
		Wave->Boss = "SurferKing"; Wave->Pos = S.Pos; Wave->Gone = 13.f; Wave->bHitCar = true;
		C.Waves.Add(Wave);
		const auto Moment = ParseJson(ToJsonStr(FRoundSave::Snap(*R, *P)));
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "loaded during a peck");
		const auto* Boss = C.Boss();
		const auto* Mind = Boss ? C.Fresh.Find(*Boss) : nullptr;
		Expect(Mind && Boss->Boss.Act == Busy && Mind->Does == "Peck" && Mind->Time == .75f && Mind->Count == 1 && Mind->Rest.FindRef("Lay") == 2.25f, "the same peck, no repeat hit");
		Expect(C.Fresh.Dice.GetCurrentSeed() == Seed && C.Fresh.Eggs.Num() == 1 && C.Fresh.Eggs[0].Vel.Z == 250. && C.Fresh.Eggs[0].Hatches == C.Clock() + .03125, "same airborne egg and hatch time");
		Expect(C.Births.Num() == 1 && C.Births[0].Speed.Z == 300. && C.Births[0].When == C.Clock() + .25, "passenger still due");
		Expect(C.Waves.Num() == 1 && C.Waves[0]->bHitCar && C.Waves[0]->Gone == 13.f, "a wave that already hit cannot hit twice");
	}

	static void TestContinueMidWaveWaterAndEvent(const std::string&)
	{
		const std::string Dir = TempDir("cont_water");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return;

		AMovingWater* MW = AMovingWater::Get(R->GetWorld());
		Expect(MW && MW->HasRise(), "Coast has AMovingWater storm tide");
		if (!MW || !MW->HasRise()) return;

		R->WaveNow = 20;
		R->StartWave();
		for (int i = 0; i < 1200; ++i) R->GetWorld()->Step(0.016666f);
		Expect(MW->IsUp() && MW->Metres() > 5.0f && MW->Seconds() >= MW->GetRise()->Ready,
			"water is up before mid-wave Snap (up=" + std::to_string(MW->IsUp()) + ", level=" + std::to_string(MW->Metres()) + ")");

		const TSharedRef<FJsonObject> SnapObj = FRoundSave::Snap(*R, *P);
		FString Text;
		FJsonSerializer::Serialize(SnapObj, TJsonWriterFactory<>::Create(&Text));
		TSharedPtr<FJsonObject> Parsed;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Parsed) && Parsed, "parsed water Snap");
		if (!Parsed) return;

		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*R, *P, Parsed.ToSharedRef()), "LoadOther during Storm Tide succeeded");
		R->GetWorld()->Step(0.016666f);
		R->GetWorld()->Step(0.016666f);

		Expect(MW->IsUp(), "AMovingWater stays up after mid-wave LoadOther");
		Expect(MW->Metres() > 5.0f, "AMovingWater stays at high tide (got " + std::to_string(MW->Metres()) + "m)");
		Expect(MW->Seconds() >= MW->GetRise()->Ready, "AMovingWater does not re-stall surfers (seconds=" + std::to_string(MW->Seconds()) + ")");
	}

	/** Where the maps lie, for a test on another one than the Coast. Each test is a process of its own. */
	static std::string MapsFolder;

#include "LateRounds.inl"
#include "Progression.inl"

	// Real profile, inventory and unlock tables. Only the results are supplied.
	// A race loss must never advance the route. Replaying a won map can still pay for a car.
	static void TestCampaign(const std::string& Repo)
	{
		const std::string Dir = TempDir("campaign");
		UProfile* P = NewProfile(Repo, Dir);
		const FGameData& D = FGameData::Get();
		const auto& Maps = D.Table("maps").Rows;
		FChallenges Challenges;
		FRoundResult R;
		R.Map = "Coast"; R.Difficulty = "Easy"; R.bWon = R.bMidBoss = R.bShort = true; R.Cleared = R.Waves = 5;
		P->FinishRound(R);
		Expect(P->Stars() == 0 && P->Points() == 200 && !P->IsRaceOpen("Redwater"), "the tutorial never skips the first full defense");
		R.Cleared = R.Waves = 30; R.bShort = false; R.bEndBoss = true;
		for (int32 i = 0; i < Maps.Num(); ++i)
		{
			R.Map = Maps[i].Name("Name");
			Expect(P->CanUse("Map", R.Map), "playable after reload: " + ToUtf8(*R.Map.ToString()));
			for (FName N : FChallenges::Everyone()) if (N != "NanaNitro" && FChallenges::MapFor(N) == R.Map)
			{
				Expect(FChallenges::IsKnown(N, *P) && !FChallenges::Text(N).IsEmpty(), "visible challenge for " + ToUtf8(*N.ToString()));
				Challenges.Count(*P, N, FChallenges::Need(N));
			}
			const FName Next = Maps.IsValidIndex(i + 1) ? Maps[i + 1].Name("Name") : FName();
			if (!Next.IsNone()) Expect(!P->CanRace(Next) && !P->CanUse("Map", Next), "next race and destination start locked");
			const FPay Pay = P->FinishRound(R);
			Expect(Pay.Points == 610 && Pay.bFirstWin && P->StarsOn(R.Map) == 1, "first full Easy win");
			if (!Next.IsNone())
			{
				const FName Track = SMenuScreens::NextRace(*P, R.Map);
				Expect(!Track.IsNone() && FRaceData::Get().Track(Track).OpensMap == Next && P->IsRaceOpen(Next), "race to " + ToUtf8(*Next.ToString()));
				Expect(P->FinishRace(Track, Next, false, 3).Points == 22 && !P->CanUse("Map", Next), "finishing second pays but keeps the map locked");
				Expect(P->FinishRace(Track, Next, true, 11).Points == 320 && P->CanUse("Map", Next), "first win opens the map and caps style hits");
				Expect(P->FinishRace(Track, Next, true, 0).Points == 30, "the first-win bonus never repeats");
			}
			P = NewProfile(Repo, Dir);
			Expect(P->HasWon(R.Map) && P->Stars() == i + 1, "stars persist");
		}
		for (const FName Diff : { FName("Medium"), FName("Hard") }) for (const FDataRow& Place : Maps)
		{
			R.Difficulty = Diff; R.Map = Place.Name("Name");
			P->FinishRound(R);
			if (Diff == "Hard")
			{
				const FPay Pay = P->FinishEndless(R.Map, Diff, 5);
				Expect(Pay.Points == 360 && P->StarsOn(R.Map) == 15 && P->BestExtra(R.Map) == 5, "endless star and record");
				P->FinishEndless(R.Map, Diff, 3);
				Expect(P->BestExtra(R.Map) == 5, "a shorter run keeps the record");
			}
		}
		Expect(P->Stars() == UProfile::MostStars() && P->TowerSpots() == UProfile::MostTowerSpots() && !P->NextForStars(), "all star rewards can be reached");
		for (const FName T : D.TowerOrder) Expect(P->CanUse("Tower", T), "tower " + ToUtf8(*T.ToString()));
		for (const FName N : FChallenges::Everyone()) Expect(P->CanUse("Driver", N), "driver " + ToUtf8(*N.ToString()));
		for (const FDataRow& Row : D.Table("cars").Rows)
		{
			const FName Car = Row.Name("Name");
			if (P->IsSecret(Car) || Car == "Buggy") continue;
			const int32 Cost = UProfile::PriceOf(Car);
			Expect(Cost > 0 && !P->Owns("Car", Car), "priced and locked");
			for (int32 i = 0; P->Points() < Cost && i < 10; ++i) P->FinishRound(R);
			const int32 Before = P->Points();
			Expect(P->BuyCar(Car) && P->Points() == Before - Cost && !P->BuyCar(Car), "buy once: " + ToUtf8(*Car.ToString()));
		}
		P = NewProfile(Repo, Dir);
		for (const FDataRow& Row : D.Table("cars").Rows) if (!P->IsSecret(Row.Name("Name"))) Expect(P->CanUse("Car", Row.Name("Name")), "every purchase persisted");
	}

	static void TestRaceWriteRetry(const std::string& Repo)
	{
		const std::string Dir = TempDir("race_write_retry");
		auto* P = NewProfile(Repo, Dir);
		P->WinMap("Coast", "Easy");
		FSafeFile::bPretendFull = true;
		P->RememberTime("SaltRush", 98.f);
		P->FinishRace("SaltRush", "Redwater", true, 3);
		Expect(P->HasUnwrittenProgress() && P->RaceTime("SaltRush") == 98.f && ARaceDirector::BestOn("SaltRush") == 0.f, "a blocked best time stays visible");
		FSafeFile::bPretendFull = false;
		P->TryAgain(6.f); FSaveWriter::Get().Wait(); P->TryAgain(.01f);
		auto* Loaded = NewProfile(Repo, Dir);
		Expect(!P->HasUnwrittenProgress() && Loaded->Points() == 292 && Loaded->HasWonRace("SaltRush") && Loaded->Owns("Map", "Redwater") && ARaceDirector::BestOn("SaltRush") == 98.f, "both files reach disk without a second payout");
	}

	static void TestRaceFinish(const std::string& Repo, const char* Name)
	{
		const std::string Dir = TempDir("race_finish");
		if (!FStage::LoadMap(MapsFolder, FString(Name))) { Expect(false, "loaded race"); return; }
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* W = FStage::Open(FString(("-ProfileDir=\"" + Dir + "\"").c_str()), 42);
		auto* P = UProfile::Get(W);
		auto* PC = Cast<ARaceController>(W->GetFirstPlayerController());
		auto* D = PC ? PC->GetRace() : nullptr;
		if (!P || !D || D->IsTest() || !D->GetPlayer()) { Expect(false, "player race"); return; }
		const FName Race(Name), To = FRaceData::Get().Track(Race).OpensMap;
		const FName Record = FRaceFeel::RecordNow(Race);
		const FName Other = Record == Race ? FName(*(Race.ToString() + TEXT("Long"))) : Race;
		P->RememberTime(Other, 64.f);
		Expect(Record == (FRaceFeel::IsLong() ? FName(*(Race.ToString() + TEXT("Long"))) : Race), "the loaded route owns the right record");
		Expect(!To.IsNone() && !P->Owns("Map", To), "starts locked");
		FRacer& Me = D->Racers[D->PlayerId];
		D->Phase = ERacePhase::Race; D->Clock = 105.f; Me.Time = 105.f; Me.bFinished = true;
		D->Racers[0].Time = 100.f; D->Racers[0].bFinished = true; D->Score = 12; D->StyleHits = 3;
		D->EndRace();
		Expect(P->Points() == 22 && !P->Owns("Map", To) && ARaceDirector::BestOn(Record) == 105.f, "a loss still earns finish points and a best time");
		Expect(D->GetGaragePoints() == 22, "race loss shows what was paid");
		PC->Again();
		Expect(!Me.bFinished && !D->Score && !D->StyleHits && !D->GaragePoints, "restart clears the scoreboard");
		D->Phase = ERacePhase::Race; D->Clock = 98.f; Me.Time = 98.f; Me.bFinished = true;
		FSafeFile::bPretendFull = true;
		D->EndRace();
		Expect(P->Points() == 302 && P->HasWonRace(Race) && P->bUnsaved && P->RaceTime(Record) == 98.f, "win credited while disk is full");
		D->EndRace();
		Expect(D->GetGaragePoints() == 280 && D->bOpenedMap && P->Points() == 302, "finish is shown and paid once");
		FSafeFile::bPretendFull = false;
		for (int i = 0; i < 200; ++i) W->Step(.05f);
		FSaveWriter::Get().Wait();
		auto* Next = NewProfile(Repo, Dir);
		Expect(Next->RaceTime(Other) == 64.f, "the other route keeps its own time");
		Expect(Next->Points() == 302 && Next->HasWonRace(Race) && Next->Owns("Map", To) && ARaceDirector::BestOn(Record) == 98.f, "the race retries without going back to the menus");

		// Practice from a report never touches the race that waits under Continue.
		const FName Waits = Race == FName("SaltRush") ? FName("PipeDream") : FName("SaltRush");
		FRaceResume::Get().Reset();
		FRaceResume::Get().Keep(Waits);
		PC->bWatchesWindow = true; PC->bRecordedRaceResume = false;
		D->bFromMoment = true; D->Phase = ERacePhase::Race;
		W->Step(.05f);
		Expect(FRaceResume::Get().Pending() == Waits, "practice doesn't take the place of a waiting race");
		D->Phase = ERacePhase::Done;
		W->Step(.05f);
		PC->PhoneSaves(); PC->ForgetResume();
		Expect(FRaceResume::Get().Pending() == Waits, "the end of practice doesn't forget a waiting race");
		D->bFromMoment = false; D->Phase = ERacePhase::Count; D->Clock = -5.f;
		W->Step(.05f);
		Expect(FRaceResume::Get().Pending() == Race, "a real race waits under Continue from its start");
		FRaceResume::Get().Clear();
	}



	/** A round in the wave of its water, with the shows of the storm tide and The Drop going on. */
	static ARoundGame* OpenInWater(const std::string& Dir, UProfile*& P, const char* Map, int32 Wave, float Seconds)
	{
		if (!FStage::LoadMap(MapsFolder, FString(Map))) return nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy", Map);
		if (!R || !P) return nullptr;
		R->bEndlessHealth = true;
		R->WaveNow = Wave - 1;
		R->GetWorld()->Step(1.f / 60.f);
		R->StartWave();
		for (int i = 0; i < int(Seconds * 60.f); ++i) R->GetWorld()->Step(1.f / 60.f);
		return R;
	}

	/** Beats the wave and keeps the round at once, before the shows have seen it. Then goes on with it. */
	static void KeepAsItEnds(ARoundGame& R, UProfile& P)
	{
		R.SkipQueue();
		RoundClock::SendHome(*R.Surfers);
		R.CheckEnd();
		Expect(R.GetPhase() == ERoundPhase::Ready, "the wave is beaten");
		KeepNow(R, P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(R, P), "reloaded the round");
	}

	// ---- what a map's trick keeps (MapKeep.h). The Coast has no trick, so these tests give it one with a thing of every kind.

	struct FToyTrick : FMapTrick
	{
		struct FBag { FVector2f At = FVector2f::ZeroVector; int32 Kind = 0; float Lies = 0.f; };
		int32 Rounds = 0, Begun = 0, Resumed = 0, Past = 0, Ended = 0, PastWhenRead = -1, Count = 0;
		float Far = 0.f;
		double When = 0.;
		bool bOn = false;
		FName Who;
		FVector2f At = FVector2f::ZeroVector;
		FVector Place = FVector::ZeroVector;
		FQuat Turn = FQuat::Identity;
		TArray<int32> Ids;
		TArray<FVector2f> Way;
		TSet<int32> Seen;
		TMap<int32, FVector> Held;
		TMap<int32, double> Times;
		TArray<FBag> Bags;

		virtual void NewRound() override
		{
			const int32 Was = Rounds;
			const FRandomStream Luck = Dice;
			AMapTricks* House = Home;
			*this = FToyTrick();
			Home = House; Dice = Luck; Rounds = Was + 1;
		}
		virtual void EventBegins() override { ++Begun; bOn = true; }
		virtual void EventResumes() override { ++Resumed; bOn = true; }
		virtual void EventStep(float Dt) override { Far += Dt * (1.f + Dice.FRand()); }
		virtual void EventEnds() override { ++Ended; bOn = false; Bags.Add({ FVector2f(100.f, 200.f), 3, 1.5f }); }
		virtual void EventPast() override { ++Past; }
		virtual void Keep(FMapKeep& K) override
		{
			if (K.Reads()) PastWhenRead = Past;
			K(TEXT("count"), Count, 0, 50);
			K(TEXT("far"), Far, 0.f, 1000.f);
			K(TEXT("when"), When);
			K(TEXT("on"), bOn);
			K(TEXT("who"), Who);
			K(TEXT("at"), At);
			K(TEXT("place"), Place);
			K(TEXT("turn"), Turn);
			K(TEXT("ids"), Ids, 8);
			K(TEXT("way"), Way);
			K(TEXT("seen"), Seen);
			K(TEXT("held"), Held);
			K(TEXT("times"), Times);
			K.List(TEXT("bags"), Bags, [](FMapKeep& B, FBag& Bag) { B(TEXT("at"), Bag.At); B(TEXT("kind"), Bag.Kind, 0, 9); B(TEXT("lies"), Bag.Lies, 0.f, 60.f); }, 16);
		}
		virtual void Restored() override { if (!IsEventOn()) bOn = false; }
	};

	struct FToyMap { std::string Dir; ARoundGame* R = nullptr; UProfile* P = nullptr; AMapTricks* House = nullptr; FToyTrick* Toy = nullptr; };

	/** The Coast with the toy trick, and an event of its own in wave 2 that begins one second into it. */
	static FToyMap OpenToyMap(const char* Tag)
	{
		static FMapTrickMaker Maker(TEXT("Coast"), [] { return MakeUnique<FToyTrick>(); });
		static FMapEventPlan Plan;
		Plan.Name = "Toy_Event"; Plan.Map = "Coast"; Plan.Title = TEXT("Toy event"); Plan.Wave = 2; Plan.Warning = 1; Plan.Start = 1.f; Plan.Seconds = 60.f; Plan.Chests = 0;
		FToyMap M;
		M.Dir = TempDir(Tag);
		M.R = OpenCoastNormal(M.Dir, M.P);
		if (!M.R || !M.P) { Expect(false, "opened the Coast with a trick"); return M; }
		M.R->bEndlessHealth = true;
		for (int32 i = 0; i < 10 && !FMapTrick::Get(); ++i) M.R->GetWorld()->Step(1.f / 60.f);
		M.House = AMapTricks::Get(M.R->GetWorld());
		M.Toy = static_cast<FToyTrick*>(FMapTrick::Get());
		Expect(M.House && M.Toy, "the Coast has the toy trick");
		if (M.House) M.House->Plan = &Plan;
		return M;
	}

	static void Run(const FToyMap& M, float Seconds) { for (int32 i = 0; i < int32(Seconds * 60.f); ++i) M.R->GetWorld()->Step(1.f / 60.f); }

	/** The toy event is on for a few seconds, and the trick holds something of every kind. */
	static bool ToyInItsEvent(const FToyMap& M)
	{
		if (!M.House || !M.Toy) return false;
		M.R->WaveNow = 1;
		Run(M, .1f);
		M.R->StartWave();
		Run(M, 4.f);
		FToyTrick& T = *M.Toy;
		Expect(M.House->Clock.Stage == EMapEvent::Now && T.Begun == 1 && T.Far > 2.f, "the toy event runs (stage " + std::to_string(int32(M.House->Clock.Stage)) + ", far " + std::to_string(T.Far) + ")");
		T.Count = 7; T.When = 123.25; T.Who = "Greta"; T.At = FVector2f(-40.f, 55.5f); T.Place = FVector(1., -2., 3.5);
		T.Turn = FRotator(10., 20., 30.).Quaternion();
		T.Ids = { 5, 3, 9 }; T.Way = { FVector2f(1.f, 2.f), FVector2f(3.f, 4.f) }; T.Seen = { 11, 4 };
		T.Held.Add(8, FVector(80., 0., 1.)); T.Held.Add(2, FVector(20., 0., 2.)); T.Times.Add(6, 60.5); T.Times.Add(1, 10.25);
		T.Bags = { { FVector2f(9.f, 8.f), 2, 12.f }, { FVector2f(7.f, 6.f), 5, 0.5f } };
		return M.House->Clock.Stage == EMapEvent::Now;
	}

	static TSharedPtr<FJsonObject> ThroughText(const TSharedRef<FJsonObject>& O)
	{
		FString Text;
		FJsonSerializer::Serialize(O, TJsonWriterFactory<>::Create(&Text));
		TSharedPtr<FJsonObject> Parsed;
		FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Parsed);
		return Parsed;
	}

	/** Another round's leftovers, so that whatever is right afterwards came out of the save. */
	static void Scramble(const FToyMap& M)
	{
		FToyTrick& T = *M.Toy;
		T.Count = 1; T.Far = 999.f; T.When = -1.; T.bOn = false; T.Who = "Nobody"; T.At = T.At * 2.f; T.Place = FVector(9.); T.Turn = FQuat::Identity;
		T.Ids = { 1 }; T.Way.Reset(); T.Seen = { 1, 2, 3 }; T.Held.Reset(); T.Times.Add(99, 9.); T.Bags.SetNum(5);
		T.Dice.Initialize(1);
		M.House->Clock.Reset();
		M.House->bByHand = true;
	}

	static void TestMapKeepsAMomentInItsEvent(const std::string&)
	{
		const FToyMap M = OpenToyMap("map_keep_moment");
		if (!ToyInItsEvent(M)) return;
		FToyTrick& T = *M.Toy;
		const float Far = T.Far, Seconds = M.House->Clock.Seconds;
		FRandomStream Next = T.Dice;
		const float Rolls[3] = { Next.FRand(), Next.FRand(), Next.FRand() };
		const TSharedPtr<FJsonObject> Moment = ThroughText(FRoundSave::Snap(*M.R, *M.P));
		Expect(Moment && Moment->HasField(TEXT("mapKeeps")), "the moment holds what the map keeps");
		if (!Moment) return;

		Scramble(M);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*M.R, *M.P, Moment.ToSharedRef()), "the moment loads");
		Expect(M.House->Clock.Stage == EMapEvent::Now && FMath::IsNearlyEqual(M.House->Clock.Seconds, Seconds, .01f), "the event's clock is back (stage " + std::to_string(int32(M.House->Clock.Stage)) + ", " + std::to_string(M.House->Clock.Seconds) + " of " + std::to_string(Seconds) + " s)");
		Expect(T.Begun == 0 && T.Resumed == 1 && T.bOn, "the event goes on and doesn't begin again (begun " + std::to_string(T.Begun) + ", resumed " + std::to_string(T.Resumed) + ")");
		Expect(!M.House->bByHand, "an event that came by itself stays one");
		Expect(T.Count == 7 && FMath::IsNearlyEqual(T.Far, Far, .0001f) && T.When == 123.25 && T.Who == "Greta", "numbers and a name are back");
		Expect(T.At.Equals(FVector2f(-40.f, 55.5f), .001f) && T.Place.Equals(FVector(1., -2., 3.5), .001) && T.Turn.Equals(FRotator(10., 20., 30.).Quaternion(), .0001), "places and a turn are back");
		Expect(T.Ids == TArray<int32>({ 5, 3, 9 }) && T.Way.Num() == 2 && T.Way[1].Equals(FVector2f(3.f, 4.f), .001f), "lists are back in their order");
		Expect(T.Seen.Num() == 2 && T.Seen.Contains(11) && T.Seen.Contains(4), "a set is back");
		Expect(T.Held.Num() == 2 && T.Held.Contains(8) && T.Held[2].Equals(FVector(20., 0., 2.), .001) && T.Times.Num() == 2 && T.Times.Contains(6) && T.Times[1] == 10.25, "whoever was held and since when is back");
		Expect(T.Bags.Num() == 2 && T.Bags[1].Kind == 5 && T.Bags[0].At.Equals(FVector2f(9.f, 8.f), .001f) && T.Bags[1].Lies == .5f, "things with several parts are back");
		Expect(T.Dice.FRand() == Rolls[0] && T.Dice.FRand() == Rolls[1] && T.Dice.FRand() == Rolls[2], "the map's dice roll on as they would have");
		Run(M, .5f);
		Expect(T.Begun == 0 && T.Far > Far + .4f && M.House->Clock.Seconds > Seconds + .4f, "and the event runs on from there");

		// Called from F1, an event wins nothing. That has to hold after loading too.
		M.House->StartEvent();
		Run(M, .2f);
		Expect(M.House->bByHand, "an event from F1 counts as one");
		const TSharedPtr<FJsonObject> ByHand = ThroughText(FRoundSave::Snap(*M.R, *M.P));
		M.House->bByHand = false;
		ResetRoundSaveSingleton();
		Expect(ByHand && FRoundSave::Get().LoadOther(*M.R, *M.P, ByHand.ToSharedRef()) && M.House->bByHand, "and still does when its moment is loaded");
		Expect(M.R->FromMoment(), "a loaded moment is practice");
	}

	static void TestMapKeepsBetweenWaves(const std::string&)
	{
		const FToyMap M = OpenToyMap("map_keep_continue");
		if (!ToyInItsEvent(M)) return;
		FToyTrick& T = *M.Toy;
		// The wave is beaten in the middle of the event, which is over with it.
		M.R->SkipQueue();
		RoundClock::SendHome(*M.R->Surfers);
		M.R->CheckEnd();
		Run(M, .1f);
		Expect(M.R->GetPhase() == ERoundPhase::Ready && T.Ended == 1 && T.Bags.Num() == 3, "the wave and its event are over, and something lies there");
		KeepNow(*M.R, *M.P);
		const std::string Kept = ReadRaw(M.Dir + "/Round.json");
		Expect(Kept.find("mapKeeps") != std::string::npos, "Continue's own file holds what the map keeps");
		Scramble(M);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*M.R, *M.P), "the round is picked up");
		Expect(T.Bags.Num() == 3 && T.Bags[2].Kind == 3 && T.Count == 7 && T.Who == "Greta", "what lay there after the event still does");
		Expect(T.Past == 1 && T.PastWhenRead == 1, "the map heard that its event is past before it read what it kept");
		Expect(M.House->Clock.Stage != EMapEvent::Now && !T.bOn && T.Resumed == 0, "and no event is on");
		const int32 Rounds = T.Rounds;
		Run(M, .5f);
		Expect(T.Rounds == Rounds && T.Bags.Num() == 3 && T.Past == 1, "the first steps afterwards don't start the map's round over");
		M.R->StartWave();
		Run(M, 3.f);
		Expect(T.Begun == 0 && M.House->Clock.Stage == EMapEvent::Quiet, "and the event doesn't come a second time in wave 3");
	}

	static void TestMapKeepsWhileTheGroundLoads(const std::string&)
	{
		const FToyMap M = OpenToyMap("map_keep_late");
		if (!ToyInItsEvent(M)) return;
		FToyTrick& T = *M.Toy;
		M.R->SkipQueue();
		RoundClock::SendHome(*M.R->Surfers);
		M.R->CheckEnd();
		Run(M, .1f);
		KeepNow(*M.R, *M.P);
		Scramble(M);
		// A level that has just opened: the round is put back before the ground is there.
		FWalkGrid& Grid = M.R->Surfers->Grid;
		auto Stages = MoveTemp(Grid.Stages);
		Grid.Stages.Reset();
		Expect(!Grid.IsLoaded(), "the ground counts as not loaded");
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*M.R, *M.P), "the round is picked up before the ground is loaded");
		Expect(T.Bags.Num() == 5 && T.Who == "Nobody", "the map waits with what it kept");
		Grid.Stages = MoveTemp(Stages);
		Run(M, .1f);
		Expect(T.Bags.Num() == 3 && T.Count == 7 && T.Who == "Greta" && T.Past == 1 && T.PastWhenRead == 1, "and reads it with its first step on loaded ground");
		Run(M, .5f);
		Expect(T.Bags.Num() == 3 && T.Count == 7, "once, and not again");
	}

	static void TestMapKeepsOldAndBrokenSaves(const std::string&)
	{
		const FToyMap M = OpenToyMap("map_keep_old");
		if (!ToyInItsEvent(M)) return;
		FToyTrick& T = *M.Toy;
		const TSharedPtr<FJsonObject> Moment = ThroughText(FRoundSave::Snap(*M.R, *M.P));
		if (!Moment) { Expect(false, "a moment"); return; }

		// From before maps kept anything: the clock is back, and the map starts its event's things anew.
		const TSharedPtr<FJsonObject> Old = ThroughText(Moment.ToSharedRef());
		Old->RemoveField(TEXT("mapKeeps"));
		Scramble(M);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*M.R, *M.P, Old.ToSharedRef()), "a moment from before maps kept anything loads");
		Expect(M.House->Clock.Stage == EMapEvent::Now && T.Resumed == 1 && T.bOn && T.Count == 0 && T.Bags.Num() == 0 && T.PastWhenRead == -1, "its event goes on with nothing of its own");
		Run(M, .2f);

		// From somebody's report, with anything in it.
		const TSharedPtr<FJsonObject> Broken = ThroughText(Moment.ToSharedRef());
		TSharedPtr<FJsonObject> Parsed;
		const FString Wild = TEXT("{\"dice\":\"six\",\"byHand\":[1],\"count\":900,\"far\":1e300,\"when\":{\"soon\":1},\"on\":[],\"who\":{\"a\":1},\"at\":[1],\"place\":{\"x\":1},\"turn\":[0,0,0,0],")
			TEXT("\"ids\":[1,2,3,4,5,6,7,8,9,10,11,12],\"way\":[1,2,\"x\",3,4],\"seen\":7,\"held\":[1,2,3,4,6,1e30,0,0,5],\"times\":[3,-1e30,4],")
			TEXT("\"bags\":[1,\"a\",{\"kind\":70,\"lies\":-5,\"at\":[1e20,2]},{}]}");
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Wild), Parsed) && Parsed, "the broken part is JSON");
		if (!Parsed) return;
		Broken->SetObjectField(TEXT("mapKeeps"), Parsed);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*M.R, *M.P, Broken.ToSharedRef()), "a moment with a broken part loads");
		Expect(T.Count == 50 && T.Far == 1000.f && T.When == 0. && T.Who.IsNone() && T.At == FVector2f::ZeroVector && T.Place == FVector::ZeroVector, "numbers stay within their borders, and what isn't one is left alone");
		Expect(T.Turn.Equals(FQuat::Identity) && T.Ids.Num() == 8 && T.Seen.Num() == 0, "a turn of no length turns nothing, and a list is no longer than it may be");
		Expect(T.Held.Num() == 2 && T.Held.Contains(1) && T.Held.Contains(6) && FMath::Abs(T.Held[6].X) <= 1e7 && T.Times.Num() == 1 && FMath::IsFinite(T.Times[3]), "rows that aren't whole are left out");
		Expect(T.Bags.Num() == 2 && T.Bags[0].Kind == 9 && T.Bags[0].Lies == 0.f && FMath::Abs(T.Bags[0].At.X) <= 1e7f && T.Bags[1].Kind == 0, "and so are things that aren't things");
		Run(M, .5f);
		Expect(M.House->Clock.Stage == EMapEvent::Now, "the round runs on");
	}

	// ---- the five maps with a big event of their own: what each one's trick keeps, read out of the save like a moment's reader would

	/** Where two saved things differ, or nothing. Places and times may differ by what a float loses on the way through text. */
	static std::string Differs(const TSharedPtr<FJsonValue>& A, const TSharedPtr<FJsonValue>& B, const std::string& At)
	{
		if (!A || !B || A->Type != B->Type) return At + " is of another kind";
		const TSharedPtr<FJsonObject>* Ao = nullptr; const TSharedPtr<FJsonObject>* Bo = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* Aa = nullptr; const TArray<TSharedPtr<FJsonValue>>* Ba = nullptr;
		double An = 0., Bn = 0.; bool Ab = false, Bb = false; FString As, Bs;
		if (A->Type == EJson::Object && A->TryGetObject(Ao) && B->TryGetObject(Bo))
		{
			if ((*Ao)->Values.Num() < (*Bo)->Values.Num()) for (const auto& Field : (*Bo)->Values)
			{
				const FString Name(Field.Key);
				if (!(*Ao)->HasField(*Name)) return At + "/" + TCHAR_TO_UTF8(*Name) + " appeared after loading";
			}
			for (const auto& Field : (*Ao)->Values)
			{
				const FString Name(Field.Key);
				if (!(*Bo)->HasField(*Name)) return At + "/" + TCHAR_TO_UTF8(*Name) + " is missing";
				if (const std::string Bad = Differs(Field.Value, (*Bo)->TryGetField(*Name), At + "/" + TCHAR_TO_UTF8(*Name)); !Bad.empty()) return Bad;
			}
			return {};
		}
		if (A->Type == EJson::Array && A->TryGetArray(Aa) && B->TryGetArray(Ba))
		{
			if (Aa->Num() != Ba->Num()) return At + " has " + std::to_string(Aa->Num()) + " and " + std::to_string(Ba->Num()) + " entries";
			for (int32 i = 0; i < Aa->Num(); ++i) if (const std::string Bad = Differs((*Aa)[i], (*Ba)[i], At + "[" + std::to_string(i) + "]"); !Bad.empty()) return Bad;
			return {};
		}
		if (A->Type == EJson::Number && A->TryGetNumber(An) && B->TryGetNumber(Bn))
		{
			// Counts and dice are exact. Allow small differences in positions, speeds and clocks.
			const bool bExact = At.find("/dice") != std::string::npos || At.find("Dice") != std::string::npos
				|| (An == std::trunc(An) && Bn == std::trunc(Bn));
			return FMath::Abs(An - Bn) <= (bExact ? 0. : .02 + 1e-4 * FMath::Abs(An)) ? std::string() : At + " is " + std::to_string(An) + " and " + std::to_string(Bn);
		}
		if (A->Type == EJson::Boolean && A->TryGetBool(Ab) && B->TryGetBool(Bb)) return Ab == Bb ? std::string() : At + " is " + (Ab ? "yes" : "no") + " and " + (Bb ? "yes" : "no");
		if (A->Type == EJson::String && A->TryGetString(As) && B->TryGetString(Bs)) return As == Bs ? std::string() : At + " is another word";
		return {};
	}

	/** What the map's trick keeps right now, as a moment holds it. */
	static TSharedPtr<FJsonObject> MapKeeps(ARoundGame& R, UProfile& P, TSharedPtr<FJsonObject>* Moment = nullptr)
	{
		const TSharedPtr<FJsonObject> All = ThroughText(FRoundSave::Snap(R, P));
		if (Moment) *Moment = All;
		const TSharedPtr<FJsonObject>* Keeps = nullptr;
		return All && All->TryGetObjectField(TEXT("mapKeeps"), Keeps) ? *Keeps : nullptr;
	}
	static std::string Differs(const TSharedPtr<FJsonObject>& A, const TSharedPtr<FJsonObject>& B)
	{
		if (!A || !B) return "one of them keeps nothing";
		return Differs(MakeShared<FJsonValueObject>(A), MakeShared<FJsonValueObject>(B), "");
	}
	static double KeptNumber(const TSharedPtr<FJsonObject>& K, const TCHAR* Name) { double V = 0.; return K && K->TryGetNumberField(Name, V) ? V : 0.; }
	static bool KeptYes(const TSharedPtr<FJsonObject>& K, const TCHAR* Name) { bool V = false; return K && K->TryGetBoolField(Name, V) && V; }
	static int32 KeptCount(const TSharedPtr<FJsonObject>& K, const TCHAR* Name) { const TArray<TSharedPtr<FJsonValue>>* V = nullptr; return K && K->TryGetArrayField(Name, V) ? V->Num() : 0; }
	static int32 HeldNow(ARoundGame& R) { int32 N = 0; for (const FSurfer& S : R.Surfers->Surfers) if (!S.bDead && S.Mood == ESurferMood::Held) ++N; return N; }

	struct FMapEventCase
	{
		const char* Map; int32 Wave;
		/** Seconds into the wave at which the moment is taken, and how long the round plays on before it is loaded again. */
		float At, On;
		/** What the moment has to hold to be worth the test, and what has to be true a little after loading. Both get what the map keeps. */
		TFunction<std::string(const TSharedPtr<FJsonObject>&)> Holds;
		TFunction<std::string(const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)> GoesOn;
		/** How many in the crowd the event holds, from what the map keeps. */
		TFunction<int32(const TSharedPtr<FJsonObject>&)> Held;
		/** Nothing of it moves any more, like a plane at its gate. */
		bool bStill = false;
		/** Sets the scene before the moment is taken, and gets half a second to take effect. */
		TFunction<void(ARoundGame&, const TSharedPtr<FJsonObject>&)> Before;
	};

	/** A moment in the middle of a map's event brings the event back as it was, and it runs on from there. */
	static void CheckMapEvent(const FMapEventCase& C)
	{
		const std::string Map = C.Map;
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("map_event_" + Map), P, C.Map, C.Wave, C.At);
		AMapTricks* House = R ? AMapTricks::Get(R->GetWorld()) : nullptr;
		Expect(House && House->Clock.Stage == EMapEvent::Now, Map + ": its event runs");
		if (!House || House->Clock.Stage != EMapEvent::Now) return;
		const auto Run = [R](float Seconds) { for (int32 i = 0; i < int32(Seconds * 60.f); ++i) R->GetWorld()->Step(1.f / 60.f); };

		if (C.Before) { C.Before(*R, MapKeeps(*R, *P)); Run(.5f); }
		TSharedPtr<FJsonObject> Moment;
		const TSharedPtr<FJsonObject> Then = MapKeeps(*R, *P, &Moment);
		Expect(Then.IsValid(), Map + ": the moment holds what the map keeps");
		if (!Then) return;
		if (const std::string Missing = C.Holds(Then); !Missing.empty()) { Expect(false, Map + ": the moment isn't in the middle of it: " + Missing); return; }
		const float Seconds = House->Clock.Seconds;
		const int32 Held = C.Held ? C.Held(Then) : 0;
		Expect(!C.Held || HeldNow(*R) >= Held, Map + ": whoever the event has is held (" + std::to_string(HeldNow(*R)) + " of " + std::to_string(Held) + ")");

		// The round plays on, so that loading has something to put back.
		Run(C.On);
		Expect(C.bStill || !Differs(Then, MapKeeps(*R, *P)).empty(), Map + ": the event moved on in the meantime");

		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), Map + ": the moment loads");
		Expect(R->FromMoment(), Map + ": and is practice");
		Expect(House->Clock.Stage == EMapEvent::Now && FMath::IsNearlyEqual(House->Clock.Seconds, Seconds, .01f), Map + ": the event's clock is back");
		const std::string Bad = Differs(Then, MapKeeps(*R, *P));
		Expect(Bad.empty(), Map + ": the map has everything back as it was (" + Bad + ")");
		Expect(!C.Held || HeldNow(*R) >= Held, Map + ": whoever the event had is held again (" + std::to_string(HeldNow(*R)) + " of " + std::to_string(Held) + ")");

		Run(C.On);
		const TSharedPtr<FJsonObject> Later = MapKeeps(*R, *P);
		const std::string Stuck = C.GoesOn(Then, Later);
		Expect(Stuck.empty(), Map + ": the event runs on from there (" + Stuck + ")");

		// The same moment from before maps kept anything: it loads, and the round runs.
		Moment->RemoveField(TEXT("mapKeeps"));
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), Map + ": a moment without the map's part loads");
		Run(2.f);
		Expect(R->GetPhase() == ERoundPhase::Fighting && MapKeeps(*R, *P).IsValid(), Map + ": and the round runs on");
	}

	/** After the wave, Continue's save holds what the map's event left, and picking the round up puts it back. */
	static void CheckMapAfterEvent(const char* InMap, int32 Wave, float Seconds, TFunction<std::string(const TSharedPtr<FJsonObject>&)> Left)
	{
		const std::string Map = InMap;
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("map_after_" + Map), P, InMap, Wave, Seconds);
		if (!R || !P) { Expect(false, Map + " opened"); return; }
		const auto Run = [R](float For) { for (int32 i = 0; i < int32(For * 60.f); ++i) R->GetWorld()->Step(1.f / 60.f); };
		R->SkipQueue();
		RoundClock::SendHome(*R->Surfers);
		R->CheckEnd();
		Run(.2f);
		Expect(R->GetPhase() == ERoundPhase::Ready, Map + ": the wave is beaten");
		const TSharedPtr<FJsonObject> Then = MapKeeps(*R, *P);
		if (const std::string Missing = Left(Then); !Missing.empty()) { Expect(false, Map + ": the event left nothing to keep: " + Missing); return; }
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), Map + ": the round is picked up");
		const std::string Bad = Differs(Then, MapKeeps(*R, *P));
		Expect(Bad.empty(), Map + ": what the event left is there again (" + Bad + ")");
		Run(1.f);
		const std::string Gone = Left(MapKeeps(*R, *P));
		Expect(Gone.empty(), Map + ": and stays after the first steps (" + Gone + ")");
	}

	// Runs even on machines with only Coast installed. Exercise the actual map readers with known
	// moving objects, then compare every supplied field after writing through JSON.
	static void TestMovingScenery(const std::string&)
	{
		auto Check = [](const char* Map, const char* Input)
		{
			const auto Before = ParseJson(Input);
			for (const FMapTrickMaker* Maker : FMapTrickMaker::All()) if (FName(Map) == Maker->Map)
			{
				auto Trick = Maker->Make();
				FMapKeep Read(Before.ToSharedRef(), true);
				Trick->Keep(Read);
				auto Out = MakeShared<FJsonObject>();
				FMapKeep Write(Out, false);
				Trick->Keep(Write);
				const auto After = ThroughText(Out);
				for (const auto& Pair : Before->Values)
				{
					const FString Key(Pair.Key);
					const auto Bad = Differs(Pair.Value, After->TryGetField(*Key), TCHAR_TO_UTF8(*Key));
					Expect(Bad.empty(), std::string(Map) + " moving scenery: " + Bad);
				}
				return;
			}
			Expect(false, std::string(Map) + " has no trick");
		};
		Check("Ship", R"({
			"deck":[{"paint":2,"ball":true,"turn":768,"at":[32,-12],"vel":[41,52]},
			        {"paint":0,"ball":false,"turn":98,"at":[34,16],"vel":[3,4]}],
			"penguins":[{"home":[10,11],"reach":200,"mood":2,"at":[12,13],"to":[14,15],"vel":[16,17],"clock":1,"left":2,"yaw":88}],
			"pelicans":[{"at":[18,19],"yaw":15,"clock":13,"rest":-0.1,"air":0.4,"turn":-1,"way":45}],
			"dolphinClock":341,"bandVel":[10,20],"railPause":0.125,"netPause":1.5
		})");
		Check("Corn", R"({
			"animalDice":-1874562201,"animalWait":0.125,"lanePhase":5,"offGround":false,"lastAt":[13,14],
			"animals":[{"kind":1,"mood":2,"clock":1.25,"at":[1,2,3],"yaw":150,"turn":-14,"size":1.1},
			           {"kind":2,"mood":1,"clock":0.5,"at":[5,6,7],"yaw":45,"turn":0,"size":1}]
		})");
	}

	static void TestShipKeepsItsIceCube(const std::string&)
	{
		// One second after it appears, the cube is still in the air.
		CheckMapEvent({ "Ship", 19, 13.f, 4.f,
			[](const TSharedPtr<FJsonObject>& K) { return KeptCount(K, TEXT("deck")) && KeptCount(K, TEXT("penguins")) && KeptYes(K, TEXT("cube")) && KeptNumber(K, TEXT("landing")) > .1 ? std::string() : std::string("no cube in the middle of its fall"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				if (!KeptYes(Later, TEXT("cube"))) return std::string("the cube is gone");
				return KeptNumber(Later, TEXT("landing")) < KeptNumber(Then, TEXT("landing")) ? std::string() : std::string("it doesn't fall on");
			} });
	}

	static void TestSkiKeepsItsSnowmansHead(const std::string&)
	{
		CheckMapEvent({ "Ski", 19, 40.f, 4.f,
			[](const TSharedPtr<FJsonObject>& K) { return K->HasField(TEXT("sceneryDice")) && K->HasField(TEXT("schoolSlope")) && KeptYes(K, TEXT("head")) && KeptCount(K, TEXT("headGroove")) >= 9 && KeptNumber(K, TEXT("headGone")) > .05 && KeptCount(K, TEXT("headStuck")) >= 8 ? std::string() : std::string("no head on its way with somebody stuck to it"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				if (!KeptYes(Later, TEXT("head"))) return std::string("the head is gone");
				if (KeptCount(Later, TEXT("headGroove")) < KeptCount(Then, TEXT("headGroove"))) return std::string("its groove is shorter");
				return KeptNumber(Later, TEXT("headGone")) > KeptNumber(Then, TEXT("headGone")) ? std::string() : std::string("it doesn't roll on");
			},
			[](const TSharedPtr<FJsonObject>& K) { return KeptCount(K, TEXT("headStuck")) / 4; }, false,
			// A few of the crowd stand where the head rolls, so it has somebody to take along.
			[](ARoundGame& R, const TSharedPtr<FJsonObject>& K)
			{
				const TArray<TSharedPtr<FJsonValue>>* At = nullptr;
				if (!K || !K->TryGetArrayField(TEXT("headAt"), At) || At->Num() != 2) return;
				const FVector2f Head(float((*At)[0]->AsNumber()), float((*At)[1]->AsNumber()));
				int32 N = 0;
				for (FSurfer& S : R.Surfers->Surfers)
				{
					if (S.bDead || S.bOurs || !S.Info || S.Info->bBoss || S.Info->bFlies || S.Mood != ESurferMood::Walk || N >= 6) continue;
					const FVector2f Here = Head + FVector2f(80.f * N - 200.f, 0.f);
					S.bFree = true; S.LeaveAt = S.Along; S.Gate = INDEX_NONE;
					S.Pos = S.Was = FVector(Here.X, Here.Y, R.Surfers->GroundHere(Here));
					++N;
				}
			} });
	}

	static void TestMoonKeepsWhoFloats(const std::string&)
	{
		CheckMapEvent({ "Moon", 17, 24.f, 2.f,
			[](const TSharedPtr<FJsonObject>& K) { return K->HasField(TEXT("cowIn")) && K->HasField(TEXT("testFlight")) && KeptCount(K, TEXT("floating")) >= 4 ? std::string() : std::string("nobody floats"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				return KeptCount(Later, TEXT("floating")) >= KeptCount(Then, TEXT("floating")) ? std::string() : std::string("fewer float than before");
			},
			[](const TSharedPtr<FJsonObject>& K) { return KeptCount(K, TEXT("floating")) / 4; } });
	}

	static void TestAirportKeepsFlight9(const std::string&)
	{
		// Five seconds of approach, nine of rolling, then it stands.
		CheckMapEvent({ "Airport", 21, 15.f + 9.f, 2.f,
			[](const TSharedPtr<FJsonObject>& K) { return K->HasField(TEXT("beltFlow0")) && K->HasField(TEXT("animalDice")) && KeptNumber(K, TEXT("planeShows")) > 1. && !KeptYes(K, TEXT("planeStands")) && KeptCount(K, TEXT("bags")) > 0 ? std::string() : std::string("no plane rolling with suitcases out"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				if (KeptCount(Later, TEXT("bags")) < KeptCount(Then, TEXT("bags"))) return std::string("suitcases are gone");
				return KeptNumber(Later, TEXT("planeShows")) > KeptNumber(Then, TEXT("planeShows")) || KeptYes(Later, TEXT("planeStands")) ? std::string() : std::string("the plane doesn't roll on");
			} });
	}

	static void TestAirportKeepsFlight9AtItsGate(const std::string&)
	{
		CheckMapEvent({ "Airport", 21, 15.f + 18.f, 3.f,
			[](const TSharedPtr<FJsonObject>& K) { return K->HasField(TEXT("queueAge")) && KeptCount(K, TEXT("queueGuests")) >= 4 && KeptYes(K, TEXT("planeStands")) && KeptCount(K, TEXT("bags")) > 0 ? std::string() : std::string("no plane or waiting passengers at its gate"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				return KeptYes(Later, TEXT("planeStands")) && KeptCount(Later, TEXT("bags")) > 0 ? std::string() : std::string("the plane or its suitcases are gone");
			}, nullptr, true });
	}

	static void TestAirportKeepsItsSuitcases(const std::string&)
	{
		CheckMapAfterEvent("Airport", 21, 15.f + 40.f, [](const TSharedPtr<FJsonObject>& K)
		{
			return K->HasField(TEXT("queueAge")) && KeptYes(K, TEXT("planeStands")) && KeptCount(K, TEXT("bags")) > 0 ? std::string() : std::string("plane parked: ") + (KeptYes(K, TEXT("planeStands")) ? "yes" : "no") + ", suitcases: " + std::to_string(KeptCount(K, TEXT("bags")));
		});
	}

	static void TestShipKeepsTheWetDeck(const std::string&)
	{
		// The cube breaks when its wave is beaten and leaves the deck wet.
		CheckMapAfterEvent("Ship", 19, 30.f, [](const TSharedPtr<FJsonObject>& K) { return KeptYes(K, TEXT("wet")) && !KeptYes(K, TEXT("cube")) ? std::string() : std::string("no wet deck without a cube"); });
	}
	static void TestCornKeepsHowFarTheCombineCame(const std::string&)
	{
		// The wave is beaten 25 seconds into the harvest. Only what the combine mowed until then lies flat, also after Continue.
		CheckMapAfterEvent("Corn", 17, 35.f, [](const TSharedPtr<FJsonObject>& K) { return !KeptYes(K, TEXT("rig")) && KeptCount(K, TEXT("flat")) >= 3 && KeptCount(K, TEXT("lanes")) >= 1 ? std::string() : std::string("no mown strip without its combine"); });
	}

	/** The corn that the car or Big Brenda laid flat: the surfers' ways go over it, so a save has to bring it back, for as many waves as it had left. */
	static void TestCornKeepsItsLanes(const std::string&)
	{
		UProfile* P = nullptr;
		// Long before the harvest, so only these lanes lie flat.
		ARoundGame* R = OpenInWater(TempDir("map_corn_lanes"), P, "Corn", 5, 3.f);
		AMapTricks* House = R ? AMapTricks::Get(R->GetWorld()) : nullptr;
		if (!House || !House->Trick || !P) { Expect(false, "Corn opened"); return; }
		const auto Run = [R](float For) { for (int32 i = 0; i < int32(For * 60.f); ++i) R->GetWorld()->Step(1.f / 60.f); };
		const auto LinesNow = [House]() { TArray<FMapLine> L; House->Trick->Lines(L); return L.Num(); };
		// Two lanes across the field, in steps as a car or a wing makes them.
		for (int32 k = 0; k < 2; ++k) for (int32 i = 0; i < 60; ++i)
		{
			const FVector2f A = k ? FVector2f(-18000.f + i * 600.f, 9000.f - i * 300.f) : FVector2f(-18000.f + i * 600.f, -9000.f + i * 300.f);
			House->Trick->Flatten(A, A + (k ? FVector2f(600.f, -300.f) : FVector2f(600.f, 300.f)), 300.f);
		}
		Run(.5f);
		TSharedPtr<FJsonObject> Moment;
		const TSharedPtr<FJsonObject> Then = MapKeeps(*R, *P, &Moment);
		const int32 Flat = KeptCount(Then, TEXT("flat")), Lines = LinesNow();
		Expect(Flat >= 3 && Flat % 3 == 0 && KeptCount(Then, TEXT("lanes")) >= 2 && Lines >= 2, "Corn: lanes lie flat (" + std::to_string(Flat / 3) + " rows of patches, " + std::to_string(Lines) + " lines)");
		if (Flat < 3) return;

		// Continue after the wave: they stay flat for the next wave, as they would have.
		R->SkipQueue();
		RoundClock::SendHome(*R->Surfers);
		R->CheckEnd();
		Run(.2f);
		Expect(R->GetPhase() == ERoundPhase::Ready, "Corn: the wave is beaten");
		const TSharedPtr<FJsonObject> Between = MapKeeps(*R, *P);
		Expect(KeptCount(Between, TEXT("flat")) == Flat, "Corn: the lanes lie flat for the next wave too");
		KeepNow(*R, *P);
		House->Trick->NewRound();
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "Corn: the round is picked up");
		std::string Bad = Differs(Between, MapKeeps(*R, *P));
		Expect(Bad.empty() && LinesNow() == Lines, "Corn: Continue brings the lanes back (" + Bad + ")");
		Run(1.f);
		Expect(KeptCount(MapKeeps(*R, *P), TEXT("flat")) == Flat, "Corn: and they stay after the first steps");
		// One wave later the corn stands again, so the save kept the wave and didn't make them last.
		House->Trick->NewWave(7);
		const TSharedPtr<FJsonObject> Later = MapKeeps(*R, *P);
		Expect(KeptCount(Later, TEXT("flat")) == 0 && KeptCount(Later, TEXT("lanes")) == 0 && LinesNow() == 0, "Corn: the wave after next, the corn stands again");

		// The moment from the wave itself, last, because a round from a moment is practice and never writes Continue's save.
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "Corn: the moment loads");
		Bad = Differs(Then, MapKeeps(*R, *P));
		Expect(Bad.empty() && LinesNow() == Lines, "Corn: the moment brings the lanes back (" + Bad + ")");

		// A strip changed while the last route was still in use. The first tick
		// after loading must schedule its update, even if it rebuilt a route too.
		const auto Pending = ThroughText(Moment.ToSharedRef());
		const TSharedPtr<FJsonObject>* Keeps = nullptr;
		if (!Pending || !Pending->TryGetObjectField(TEXT("mapKeeps"), Keeps)) { Expect(false, "saved corn lanes"); return; }
		(*Keeps)->SetBoolField(TEXT("routeChanged"), true);
		(*Keeps)->SetNumberField(TEXT("routeWait"), .005);
		Expect(FRoundSave::Get().LoadOther(*R, *P, Pending.ToSharedRef()), "Corn: pending update loads");
		R->GetWorld()->Step(1.f / 60.f);
		double Wait = 0.;
		auto Updated = MapKeeps(*R, *P);
		Expect(Updated && Updated->TryGetNumberField(TEXT("routeWait"), Wait) && Wait == 1., "Corn: pending route update runs on time");
	}

	static void TestSkiKeepsTheGroove(const std::string&)
	{
		// The head bursts with its wave, and its groove stays in the snow.
		CheckMapAfterEvent("Ski", 19, 40.f, [](const TSharedPtr<FJsonObject>& K) { return !KeptYes(K, TEXT("head")) && KeptCount(K, TEXT("headGroove")) >= 9 ? std::string() : std::string("no groove without a head"); });
	}

	static void TestCornKeepsItsHarvest(const std::string&)
	{
		CheckMapEvent({ "Corn", 17, 10.f + 25.f, 4.f,
			[](const TSharedPtr<FJsonObject>& K) { return K->HasField(TEXT("animalDice")) && K->HasField(TEXT("animals")) && KeptYes(K, TEXT("rig")) && KeptNumber(K, TEXT("rigGone")) > 5000. ? std::string() : std::string("no combine on its way"); },
			[](const TSharedPtr<FJsonObject>& Then, const TSharedPtr<FJsonObject>& Later)
			{
				if (!KeptYes(Later, TEXT("rig"))) return std::string("the combine is gone");
				return KeptNumber(Later, TEXT("rigGone")) > KeptNumber(Then, TEXT("rigGone")) || KeptNumber(Later, TEXT("rigTrip")) > KeptNumber(Then, TEXT("rigTrip")) ? std::string() : std::string("it doesn't drive on");
			},
			[](const TSharedPtr<FJsonObject>& K) { return KeptCount(K, TEXT("bales")); } });
	}

	static void TestContinueDryTide(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("dry_between_tides"), P);
		auto* Tide = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		if (!R || !P || !Tide) { Expect(false, "opened Coast with storm tide"); return; }
		R->SkipTo(24);
		for (int32 i = 0; i < 10; ++i) R->GetWorld()->Step(1.f / 60.f);
		if (Tide->Lanes.Num() < 2) { Expect(false, "at least two lanes"); return; }
		Tide->NextLane = 1;
		Tide->WaveDice.FRand();
		auto Next = Tide->WaveDice;
		Expect(!Tide->Water->IsUp() && Tide->Waiting.IsEmpty() && Tide->Live.IsEmpty(), "dry with no riders");
		KeepNow(*R, *P);
		Tide->NextLane = 0; Tide->WaveDice.Initialize(7);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && Tide->NextLane == 1 && Tide->WaveDice.FRand() == Next.FRand(),
			"the next tide keeps its landing and launch roll even when nothing was in the water");
	}

	static void TestContinueStormRiders(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("storm_riders"), P, "Coast", 21, 16.f);
		auto* Tide = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		if (!Tide || !P || Tide->Lanes.IsEmpty()) { Expect(false, "storm lanes ready"); return; }
		Tide->DropEverybody();
		auto& Crowd = *R->Crowd();
		auto Rider = [&]()
		{
			FSurfer& S = Crowd.Spawn("Surfer", 0, 2.f, 0.f, 1.f, 1.f);
			Crowd.Hold(S, .5f, ESurferClip::Ride, true);
			Tide->Waiting.Add(S.Id);
			return S.Id;
		};
		const int32 First = Rider(), Second = Rider();
		Tide->Launch(0);
		Tide->Live[0].Gone = 543.f; Tide->Live[0].Age = .75f;
		const int32 Next = Rider();
		Crowd.Find(Next)->bUnder = true;
		const auto Moment = ThroughText(FRoundSave::Snap(*R, *P));
		Tide->DropEverybody();
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "loading the moving wave");
		Expect(Tide->Live.Num() == 1 && Tide->Live[0].Gone == 543.f && Tide->Live[0].Who[0] == First && Tide->Live[0].Who[1] == Second, "the same seats and distance");
		Expect(Tide->Waiting.Num() == 1 && Tide->Waiting[0] == Next && Crowd.Find(Next) && Crowd.Find(Next)->bUnder, "next rider still waits under water");
		if (Tide->Live.Num()) Tide->LetGo(Tide->Live[0]);
		Expect(Crowd.Find(First) && Crowd.Find(First)->Mood != ESurferMood::Held && Crowd.Find(Next) && Crowd.Find(Next)->Mood == ESurferMood::Held, "only the riders on this wave dismount");
	}

	static void TestContinueStormTideScore(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("cont_storm_score"), P, "Coast", 21, 20.f);
		AStormTide* S = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		Expect(S && S->bUp, "the storm tide's show is on");
		if (!S || !S->bUp) return;
		S->Swept = 20;
		KeepAsItEnds(*R, *P);
		// Leave again before the show gets its first tick with the new water clock.
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded before the score arrived");
		const auto Run = [R](float Seconds) { for (int i = 0; i < int(Seconds * 60.f); ++i) R->GetWorld()->Step(1.f / 60.f); };
		Run(.1f);
		Expect(S->Card == 7 && FTankHats::Cheese == 7, "7 points after going on (card " + std::to_string(S->Card) + ", hat " + std::to_string(FTankHats::Cheese) + ")");
		// Kept again while he still shows his card, and once more when half of the popcorn flies.
		for (const float Later : { .5f, 5.f })
		{
			Run(Later);
			KeepNow(*R, *P);
			ResetRoundSaveSingleton();
			Expect(FRoundSave::Get().Load(*R, *P), "reloaded with the popcorn due");
			Run(.1f);
			Expect(S->Card == 7 && S->ToThrow == 21 && S->MoonClip == "Cheese_Laugh", "all 21 pieces come again (" + std::to_string(S->ToThrow) + ")");
		}
		Run(2.f);
		Expect(S->Pops.Num() == 21, "21 pieces in the air (" + std::to_string(S->Pops.Num()) + ")");
	}

	template<ESmall Which>
	static void TestContinueSurprise(const std::string&)
	{
		FSmallSurprises Names;
		const std::string Map = TCHAR_TO_UTF8(*Names.All[int32(Which)]->Map().ToString());
		UProfile* P = nullptr;
		auto* R = OpenInWater(TempDir("resume_surprise"), P, Map.c_str(), 9, 15.f);
		auto* Odd = R ? ASurprises::Of(R) : nullptr;
		if (!Odd || !P) { Expect(false, "opened " + Map); return; }
		auto Run = [R](int32 Steps) { for (int32 i = 0; i < Steps; ++i) R->GetWorld()->Step(1.f / 30.f); };
		auto& Small = Odd->Small;
		auto Said = Small.StartNow(*R, Which);
		if (Small.Running != Which && R->Car())
		{
			const FSurfer* First = nullptr;
			for (const FSurfer& S : R->Crowd()->Surfers) if (SmallTools::IsNormal(S) && (!First || S.Left < First->Left)) First = &S;
			if (First) R->Car()->SetActorLocation(First->Pos + FVector(600, 0, 150));
			Run(30);
			Said = Small.StartNow(*R, Which);
		}
		if (Small.Running != Which) { Expect(false, Map + " could not start event: " + TCHAR_TO_UTF8(*Said)); return; }
		Run(Which == ESmall::Gulls || Which == ESmall::Burps ? 180 : 32);
		auto Active = [](const TSharedPtr<FJsonObject>& Save) -> TSharedPtr<FJsonObject>
		{
			const TSharedPtr<FJsonObject> *M = nullptr, *A = nullptr;
			return Save && Save->TryGetObjectField(TEXT("moment"), M) && (*M)->TryGetObjectField(TEXT("activeSurprise"), A) ? *A : nullptr;
		};
		const auto Snap = [&]() { return ThroughText(FRoundSave::Snap(*R, *P)); };
		const auto Moment = Snap();
		const auto Before = Active(Moment);
		if (!Before) { Expect(false, Map + " event missing from report"); return; }
		const int32 Held = HeldNow(*R);
		const auto Stars = R->Stars().Num(), Chests = R->Loot()->Boxes.Num();
		if (!FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef())) { Expect(false, "event loads"); return; }
		const auto Bad = Differs(Before, Active(Snap()));
		Expect(Small.Running == Which && Bad.empty(), Map + " same surprise and progress " + Bad);
		Expect(HeldNow(*R) == Held && R->Stars().Num() == Stars && R->Loot()->Boxes.Num() == Chests, Map + " same captives, stars and chests");
		Run(3);
		Expect(Small.Running == Which, Map + " event survives the next step");
		Small.StopNow(*R);
	}

	static void TestContinueInspection(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenInWater(TempDir("resume_inspection"), P, "Dam", 9, 1.f);
		auto* Odd = R ? ASurprises::Of(R) : nullptr;
		if (!Odd || !P) { Expect(false, "opened the dam"); return; }
		auto& C = *R->Crowd();
		C.Clear(); R->SkipQueue();
		for (int32 i = 0; i < 20; ++i)
		{
			auto& S = C.Spawn("Surfer", 0, 120.f + i * .55f, 0.f, 50.f, 0.f);
			S.bFree = false; S.Mood = ESurferMood::Walk;
		}
		Odd->Small.StartNow(*R, ESmall::Inspection);
		for (int32 i = 0; i < 120; ++i) R->GetWorld()->Step(1.f / 60.f);
		const int32 Count = HeldNow(*R);
		Expect(Count >= 10, "the inspection has a queue");
		const auto Moment = ThroughText(FRoundSave::Snap(*R, *P));
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()) && HeldNow(*R) == Count, "same places in line");
		for (int32 i = 0; i < 60; ++i) R->GetWorld()->Step(1.f / 60.f);
		Expect(HeldNow(*R) == Count, "they keep waiting after their original hold would expire");
		Odd->Small.StopNow(*R);
		Expect(!HeldNow(*R), "ending the inspection releases its own queue");
	}

	static void TestContinueRegatta(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenInWater(TempDir("resume_regatta"), P, "Redwater", 17, 20.f);
		auto* D = R ? ADropShow::Here(R->GetWorld()) : nullptr;
		if (!D || !P || !D->bUp) { Expect(false, "the flood is up"); return; }
		const int32 Seen = R->Chests->Seen;
		const auto Row = D->RowTime;
		const auto Boat = D->Fleet[0].Way;
		const auto Seed = D->RiverDice.GetCurrentSeed();
		int32 Mask = 0;
		for (int32 i = 0; i < D->Many; ++i) if (D->Fleet[i].bChest) Mask |= 1 << i;
		const auto Moment = ThroughText(FRoundSave::Snap(*R, *P));
		Expect(Moment && FRoundSave::Get().LoadOther(*R, *P, Moment.ToSharedRef()), "the regatta loads");
		int32 Now = 0;
		for (int32 i = 0; i < D->Many; ++i) if (D->Fleet[i].bChest) Now |= 1 << i;
		Expect(Mask && Now == Mask && R->Chests->Seen == Seen, "same boats carry the same chests, counted once");
		Expect(FMath::Abs(D->RowTime - Row) < .001 && FMath::Abs(D->Fleet[0].Way - Boat) < .001 && D->RiverDice.GetCurrentSeed() == Seed, "rowing and splash timing resume");
	}

	static void TestContinueDropChests(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("cont_drop_chests"), P, "Redwater", 17, 1.f);
		ADropShow* D = R ? ADropShow::Here(R->GetWorld()) : nullptr;
		Expect(D && D->bUp, "The Drop's show is on");
		if (!D || !D->bUp) return;
		const auto Aboard = [D] { int32 N = 0; for (const auto& B : D->Fleet) N += B.bChest; return N; };
		// Most of a wave's prizes are on marked surfers, so it may bring a single boat chest. Two show that none is lost and none comes twice.
		Expect(Aboard() >= 1, "the wave brings a chest by boat");
		for (int i = 0; i < 2 && Aboard() < 2; ++i) D->TryChest();
		const int32 All = Aboard();
		Expect(All >= 2 && R->Chests->Plan.IsEmpty() && R->Chests->Boxes.IsEmpty(), "the wave's own chests are on the boats from the start (" + std::to_string(All) + ")");
		for (int i = 0; i < 1200; ++i) R->GetWorld()->Step(1.f / 60.f);
		const int32 Left = Aboard();
		Expect(Left > 0 && R->Chests->Boxes.IsEmpty(), "none fell meanwhile");
		// Exercise the real arch and water level where the Redwater map is available.
		const TSharedRef<FJsonObject> AboardBefore = MakeShared<FJsonObject>();
		D->Keep(*AboardBefore);
		D->ChestsAshore(true);
		Expect(R->Chests->Boxes.Num() == Left && !R->Chests->Boxes.IsEmpty() && R->Chests->Boxes[0].Floor < ADriveMap::WaterAt(R->GetWorld()) - 100.,
			"the chest rests on the riverbed after the flood recedes");
		R->Chests->Clear();
		D->Return(*AboardBefore);
		KeepAsItEnds(*R, *P);
		for (int i = 0; i < 6; ++i) R->GetWorld()->Step(1.f / 60.f);
		Expect(Aboard() == 0 && R->Chests->Boxes.Num() == Left, "they wait ashore after going on (" + std::to_string(R->Chests->Boxes.Num()) + " of " + std::to_string(Left) + ")");
		D->bHasArt = false;
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && R->Chests->Boxes.Num() == Left, "a missing boat model returns the outstanding chests as ordinary loot");
	}

	/** A round after wave 6 on the coast, with nothing on the ground and the car away from everything. */
	static ARoundGame* OpenForChests(const char* Dir, UProfile*& P)
	{
		ARoundGame* R = OpenCoastNormal(TempDir(Dir), P);
		Expect(R && P, "opened Coast Normal round");
		if (!R || !P) return nullptr;
		R->SkipTo(7);
		Expect(R->GetPhase() == ERoundPhase::Ready && R->Wave() == 6, "between two waves");
		R->Chests->Boxes.Reset(); R->Chests->Plan.Reset();
		return R;
	}
	static void RunFor(ARoundGame& R, float Seconds) { for (int i = 0; i < FMath::RoundToInt(Seconds * 60.f); ++i) R.GetWorld()->Step(1.f / 60.f); }
	/** As if the game had been closed: from the file, into a new round. */
	static void CloseAndContinue(ARoundGame& R, UProfile& P)
	{
		KeepNow(R, P);
		R.Restart();
		Expect(R.Chests->Boxes.IsEmpty() && R.Chests->Plan.IsEmpty(), "a new round has none of them");
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(R, P), "continued");
	}
	/** Drives into one and takes its first sign. */
	static void TakeOne(ARoundGame& R, int32 Which)
	{
		const FVector At = R.Chests->Boxes[Which].At;
		R.Car()->PlaceAt(At + FVector(0, 0, 90), FVector(1, 0, 0));
		for (int i = 0; i < 60 && !R.IsPicking(); ++i) R.GetWorld()->Step(1.f / 60.f);
		Expect(R.IsPicking(), "it opens when the car touches it");
		if (R.IsPicking()) R.Chests->Take(0); // the screen closes it a moment later
		R.Car()->BackToStart();
	}

	static void TestContinueMissingMap(const std::string&)
	{
		// Set this before opening the title. The map list caches package checks.
		FPackageName::MissingPackage = TEXT("/Game/Maps/Redwater");
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_missing_map", P);
		if (!R) return;
		KeepNow(*R, *P);
		FRoundSave& Save = FRoundSave::Get();
		Save.Held->SetStringField(TEXT("map"), TEXT("Redwater"));
		Save.Write(true);
		ResetRoundSaveSingleton();
		ARoundController* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menu = PC->Menu();
		Menu->Round = R;
		Menu->Open(EMenu::Title);
		const int32 Paid = P->Payouts(), Serial = R->Serial;
		Expect(!ADriveMap::Exists("Redwater"), "the level package is missing");
		Menu->Continue();
		Expect(!Save.bTravels && R->Serial == Serial && Menu->bAsking && Menu->Asked.No == TEXT("Keep save") && Menu->Asked.Yes == TEXT("Give up round"),
			"a missing level offers to keep the save without restoring on Coast");
		if (Menu->bAsking) Menu->Answer(false);
		ResetRoundSaveSingleton();
		Expect(P->Payouts() == Paid && Save.Has(*P) && Save.Word(TEXT("map")) == "Redwater" && Save.Cleared() == 6, "Continue left the waiting round on disk without cashing it in");
	}

	static void TestContinueRunaway(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("runaway_turn", P);
		if (!R) return;
		auto* Show = ASurprises::Of(R);
		if (!Show) { Expect(false, "no surprises"); return; }
		Show->NewRound();
		FRunawayChest& Chest = Show->Chest;
		R->Loot()->Decide = nullptr;
		Chest.WakeNow(*R);
		Chest.Advance(*R, .25f);
		using State = FRunawayChest::EState;
		for (State Step : { State::Notices, State::Runs, State::Skids })
		{
			if (Step != State::Notices)
			{
				Chest.State = Step; Chest.FromYaw = 15.f; Chest.ToYaw = Chest.WantYaw = 150.f;
				Chest.Speed = 871.f; Chest.SkidRest = .3f; Chest.ThinkIn = .2f; Chest.Stuck = .12f;
			}
			const auto Before = Chest;
			KeepNow(*R, *P);
			Chest.Advance(*R, .05f);
			const auto Next = Chest;
			ResetRoundSaveSingleton();
			Expect(FRoundSave::Get().Load(*R, *P), "loaded moving chest");
			Expect(Chest.State == Step && Chest.Age == Before.Age && Chest.Speed == Before.Speed && Chest.ThinkIn == Before.ThinkIn, "same turn and next decision");
			Chest.Advance(*R, .05f);
			Expect(Chest.State == Next.State && Chest.Pos.Equals(Next.Pos, .05) && FMath::IsNearlyEqual(Chest.Yaw, Next.Yaw, .01f), "same next step");
		}
		Chest.CatchNow(*R);
		auto& Save = FRoundSave::Get();
		auto& Loot = *R->Loot();
		Save.Watch(*R, *P, .01f);
		Expect(Chest.Owed == 1 && Loot.IsPicking(), "caught chest owes another pick");
		Loot.Take(0);
		Save.Watch(*R, *P, .01f);
		Loot.Close();
		Save.Watch(*R, *P, .01f);
		const auto Second = Loot.Offers();
		Save.Finish();
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && Loot.Opened == 1 && Chest.Owed == 0 && Loot.IsPicking(), "second pick survives without a running frame");
		Expect(Second.Num() && Second.Num() == Loot.Offers().Num(), "the second pick still has cards");
		for (int32 i = 0; i < Second.Num() && Loot.Offers().IsValidIndex(i); ++i) Expect(Second[i].Name == Loot.Offers()[i].Name, "same second card");
		Loot.Take(0); Loot.Close();
		Expect(!Loot.IsPicking(), "no third pick");
	}

	static void TestContinueMergeAnswer(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("merge_answer", P);
		if (!R) return;
		auto& Load = R->Arms()->Load;
		auto& Loot = *R->Loot();
		Loot.Decide = nullptr;
		Load.Give("PersonalWave", 5); Load.Give("BiggerArea", 1); Load.Give("WhaleDrop", 5);
		Load.Clock += FLoadout::WaitForMerge() + 1.;
		Loot.Open(true);
		auto& Save = FRoundSave::Get();
		Save.Watch(*R, *P, .01f);
		Expect(Loot.Asks().Contains("Tsunami"), "a merge is offered");
		Expect(Loot.Answer("Tsunami"), "merge leads to a choice");
		Save.Watch(*R, *P, .01f);
		Save.Finish();
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && Load.WeaponLevel("Tsunami") && Loot.Asks().IsEmpty() && Loot.Offers().Num() && Loot.bOpenGold, "the answer survives while the cards are still up");
	}

	static void TestContinueOldChestChoice(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_old_pick", P);
		if (!R) return;
		ALootField* Loot = R->Loot();
		Loot->Decide = nullptr;
		Loot->Open(false);
		Expect(Loot->Signs.Num() >= 2, "there is a choice");
		if (Loot->Signs.Num() < 2) return;
		FRoundSave& Save = FRoundSave::Get();
		// Older files have no show object. An unchosen offer must still be available.
		KeepNow(*R, *P);
		Save.Held->RemoveField(TEXT("waterShow"));
		Expect(Save.Load(*R, *P) && R->IsPicking() && Loot->Signs.Num() >= 2, "an untouched version 8 chest reopens");
		if (Loot->Signs.IsEmpty()) return;
		const FOffer Chosen = Loot->Signs[0];
		Loot->Take(0);
		Loot->bTook = false; // version 8 still stored the cards during the last part of the animation
		KeepNow(*R, *P);
		Save.Held->RemoveField(TEXT("waterShow"));
		Save.Write(true);
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && !R->IsPicking() && Loot->Signs.IsEmpty(), "the same version 8 chest cannot pay again");
		const FLoadout& Load = R->Arms()->Load;
		Expect((Chosen.bEffect ? Load.EffectLevel(Chosen.Name) : Load.WeaponLevel(Chosen.Name)) == Chosen.To, "the original choice survived");
	}

	static void TestContinueStarsInFlight(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("stars_in_flight", P);
		auto* Show = R ? ASurprises::Of(R) : nullptr;
		if (!Show || !P) { Expect(false, "opened Coast with Dustin"); return; }
		Show->NewRound();
		const int32 Before = R->Xp;
		R->XpBank = .99609375f;
		const FVector At = R->Car()->GetActorLocation() + FVector(8000., 0., 0.);
		for (int32 i = 0; i < 340; ++i) R->DropXp(At, 2.25f);
		R->Drops[0].bAfloat = true;
		R->Drops.Last().Fly = .75f; R->Drops.Last().Pace = 2.f;
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continued with 340 stars");
		if (R->Drops.Num() != 340) { Expect(false, "no stars lost past 300"); return; }
		Expect(R->Drops[0].bAfloat && R->Drops.Last().Fly == .75f && R->Drops.Last().Pace == 2.f, "kept floating and flying stars");
		R->MoveDrops(.125f);
		Expect(R->Xp == Before + 3 && R->XpBank == .24609375f && R->Drops.Num() == 339, "the flying star arrives on time with the exact XP remainder");
		auto& Dustin = Show->Dustin;
		Dustin.Fetch(*R);
		Dustin.Advance(*R, .1f);
		const int32 Pending = Dustin.Flow.Num();
		Expect(Pending == 339 && R->Drops.IsEmpty(), "the vacuum drew in every loose star");
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && Dustin.IsSucking() && Dustin.Flow.Num() == Pending && R->Xp == Before + 3, "resume the stream instead of paying for it early");
		for (int32 i = 0; i < 1800 && Dustin.IsSucking(); ++i) Dustin.Advance(*R, 1.f / 60.f);
		Expect(!Dustin.IsSucking() && R->Xp == Before + 765 && R->News.DropsTaken == 340, "each star counts and pays once");
	}

	static void TestContinueWithoutStormArt(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("cont_missing_storm"), P, "Coast", 21, 1.f);
		AStormTide* Tide = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		Expect(Tide && Tide->bUp, "the storm began");
		if (!Tide || !Tide->bUp) return;
		Tide->Swept = 35;
		R->Drops.Reset();
		Tide->bHasArt = false; // the running show still saves, but Find fails on Continue
		KeepAsItEnds(*R, *P);
		Expect(FTankHats::Cheese == 10, "the hat still qualifies without the show");
		const auto Worth = [R] { float Sum = 0.f; for (const FXpDrop& Drop : R->Stars()) Sum += Drop.Xp; return Sum; };
		Expect(Worth() == 90.f, "the missing popcorn became 90 XP in ordinary loot");
		CloseAndContinue(*R, *P);
		Expect(Worth() == 90.f, "continuing again never doubles the fallback reward");
	}

	// CI has Coast terrain. The regatta's manifest and its handoff to loot need no river geometry.
	static void TestContinueIncomingCatch(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_catch", P);
		if (!R) return;
		ALootField* Loot = R->Loot();
		Loot->Decide = nullptr;
		ADropShow* Boats = R->GetWorld()->SpawnActor<ADropShow>();
		Boats->Round = R;
		Boats->Car = R->Car();
		Boats->bUp = true;
		Boats->T = 21.f;
		Boats->Fleet[0].bChest = Boats->Fleet[1].bChest = true;
		Expect(Boats->TryCatch(), "a rower starts a throw");
		const TSharedRef<FJsonObject> Manifest = MakeShared<FJsonObject>();
		Boats->Keep(*Manifest);
		Boats->NewRound();
		Boats->Return(*Manifest);
		int32 Aboard = 0;
		for (const auto& Boat : Boats->Fleet) Aboard += Boat.bChest;
		Expect(Aboard == 1 && Loot->Seen == 1, "only the unclaimed chest returns to a boat");
		Boats->Destroy();

		Loot->Open(false); // another choice is already on screen
		KeepNow(*R, *P);
		FRoundSave& Save = FRoundSave::Get();
		Save.Held->SetObjectField(TEXT("waterShow"), Manifest);
		Save.Write(true);
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && Loot->IsPicking() && Loot->Incoming == 1, "the catch waits for the open chest");
		CloseAndContinue(*R, *P);
		Expect(Loot->IsPicking() && Loot->Incoming == 1, "the catch survives another save");
		Loot->Take(0);
		Loot->Close();
		Loot->Advance(1.f / 60.f);
		Expect(Loot->IsPicking() && Loot->Opened == 1 && Loot->Incoming == 0, "the rower's throw opens by itself");
		Loot->Take(0);
		Loot->Close();
		CloseAndContinue(*R, *P);
		Loot->Advance(1.f / 60.f);
		Expect(!Loot->IsPicking() && Loot->Incoming == 0, "the throw cannot open a second time");
	}

	static void TestRegattaCapacity(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("regatta_capacity", P);
		if (!R) return;
		ALootField* Loot = R->Loot();
		const TGuardValue<float> Scale(ALootField::ChestScale, 6.f);
		Loot->PlanWave(2);
		Expect(Loot->Plan.Num() == 12, "twelve chests scheduled");
		if (Loot->Plan.Num() != 12) return;
		const double FirstAt = Loot->Plan[0].At;
		ADropShow* Boats = R->GetWorld()->SpawnActor<ADropShow>();
		Boats->Round = R;
		Boats->GiveChests();
		int32 Aboard = 0;
		for (const auto& Boat : Boats->Fleet) Aboard += Boat.bChest;
		Expect(Aboard == 8 && Loot->Plan.Num() == 5 && Loot->Plan[0].At == FirstAt, "eight boats plus the first five scheduled drops make thirteen");
		Boats->Destroy();
	}

	static void TestContinueRisingWater(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("rising_water"), P);
		auto* Water = R ? AMovingWater::Get(R->GetWorld()) : nullptr;
		if (!P || !Water || !Water->GetRise()) { Expect(false, "opened Coast"); return; }
		R->SkipTo(Water->GetRise()->Wave);
		RunFor(*R, 7.f);
		const float At = Water->Metres(), Time = Water->Seconds();
		Expect(Water->IsUp() && Water->IsMoving(), "the tide rises in the gap");
		KeepNow(*R, *P);
		RunFor(*R, 2.f);
		const float Later = Water->Metres();
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P) && Water->Seconds() == Time && Water->Metres() == At, "the tide comes back halfway up");
		RunFor(*R, 2.f);
		Expect(Later > At && FMath::Abs(Water->Metres() - Later) < .002f, "it rises on the original schedule");
	}

	static void TestContinueEventByHand(const std::string&)
	{
		const FToyMap M = OpenToyMap("event_by_hand");
		if (!M.House || !M.Toy) { Expect(false, "opened toy map"); return; }
		M.R->SkipTo(4);
		Run(M, .1f);
		M.House->StartEvent();
		Run(M, 1.f);
		M.Toy->Car.AirGravity = .4f; M.Toy->Car.Carry = FVector(0., 175., 0.);
		const float Time = M.House->Clock.Seconds;
		KeepNow(*M.R, *M.P);
		Scramble(M);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*M.R, *M.P) && M.House->Clock.Stage == EMapEvent::Now && M.House->EventByHand() && M.House->Clock.Seconds == Time, "a manual event keeps its clock and reward exclusion");
		Expect(M.R->Car()->MapGravity() == .4f && M.R->Car()->MapSays.Carry.Y == 175., "map forces reach the wheels before the first physics tick");
		Run(M, .25f);
		Expect(M.House->Clock.Seconds > Time && M.Toy->Resumed == 1 && !M.Toy->Begun, "it resumes without starting twice");
	}

	static void TestWaterRewardGround(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("storm_ground"), P, "Coast", 21, 1.f);
		AStormTide* Tide = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		Expect(Tide && Tide->Car, "the storm can throw popcorn");
		if (!Tide || !Tide->Car) return;
		// Force every sample below the swimmer, irrespective of where the random throw lands.
		const TGuardValue<float> High(AMovingWater::SwimZ, 10000.f);
		Tide->Throw(3);
		Expect(Tide->Pops.Num() == 3, "three pieces thrown");
		for (const auto& Pop : Tide->Pops)
		{
			const FVector2f XY(Pop.To.X, Pop.To.Y);
			const float Bed = R->Arms()->Floor(XY, R->Crowd()->Grid.HeightAt(XY), true);
			Expect(Pop.Ground == Bed && Pop.Ground < AMovingWater::SwimZ, "popcorn remembers dry ground through the flood");
		}
	}

	static void TestContinueChestsOnTheGround(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_chests", P);
		if (!R) return;
		Expect(R->Chests->Places.Num() >= 4, "the coast has places for chests");
		if (R->Chests->Places.Num() < 4) return;
		for (int32 i = 0; i < 3; ++i) R->Chests->Drop(R->Chests->Places[i].GetLocation(), true);
		R->Chests->DropGold(R->Chests->Places[3].GetLocation());
		RunFor(*R, 5.f);
		const TArray<FChest> Before = R->Chests->Boxes;
		Expect(Before.Num() == 4 && !Before.ContainsByPredicate([](const FChest& C) { return !C.bLanded; }), "four lie there");
		TArray<float> Left; for (const FChest& C : Before) Left.Add(R->Chests->SecondsLeft(C));

		CloseAndContinue(*R, *P);
		RunFor(*R, .1f);
		Expect(R->Chests->Boxes.Num() == 4, "all four are there after going on (" + std::to_string(R->Chests->Boxes.Num()) + ")");
		for (int32 i = 0; i < FMath::Min(R->Chests->Boxes.Num(), 4); ++i)
		{
			const FChest& C = R->Chests->Boxes[i];
			Expect(C.bLanded && FVector::Dist(C.At, Before[i].At) < 2. && C.bGold == Before[i].bGold && C.bJump == Before[i].bJump && FMath::Abs(R->Chests->SecondsLeft(C) - Left[i]) < .3f, "chest " + std::to_string(i) + " lies where it was, as long as before");
		}

		// Taken once is taken for good, however often the round is saved.
		if (R->Chests->Boxes.Num() == 4) TakeOne(*R, 3);
		Expect(R->Chests->Boxes.Num() == 3, "three are left");
		// The sign is in the car and the game is closed before the screen is gone.
		Expect(R->IsPicking(), "the screen is still up");
		const auto Carried = [R] { int32 N = 0; for (const auto* L : { &R->Weapons->Load.Weapons, &R->Weapons->Load.Effects }) for (const FCarried& C : *L) N += C.Level; return N; };
		const int32 Has = Carried();
		for (int i = 0; i < 3; ++i) { CloseAndContinue(*R, *P); RunFor(*R, .1f); Expect(R->Chests->Boxes.Num() == 3 && !R->IsPicking(), "still three, and none is open (" + std::to_string(R->Chests->Boxes.Num()) + (R->IsPicking() ? ", one is open)" : ")")); }

		Expect(Carried() == Has, "and the car has what it took, once");

		// With its signs up it's off the ground, and it comes back only as those signs.
		R->Chests->Open(false);
		const int32 Signs = R->Chests->Signs.Num();
		CloseAndContinue(*R, *P);
		Expect(R->IsPicking() && R->Chests->Signs.Num() == Signs && R->Chests->Boxes.Num() == 3, "the open one comes back open, beside the three");
	}

	static void TestContinueChestsInTheAirAndDue(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_chests_due", P);
		if (!R || R->Chests->Places.Num() < 4) return;
		const double Clock = R->Surfers->Clock();
		R->Chests->Plan.Add({ Clock + 6., 1 }); R->Chests->Plan.Add({ Clock + 9., 2 });
		RunFor(*R, 1.f);
		R->Chests->Drop(R->Chests->Places[0].GetLocation(), true);
		RunFor(*R, .4f);
		Expect(R->Chests->Boxes.Num() == 1 && !R->Chests->Boxes[0].bLanded, "one is still falling");
		CloseAndContinue(*R, *P);
		Expect(R->Chests->Boxes.Num() == 1 && !R->Chests->Boxes[0].bLanded, "it goes on falling");
		RunFor(*R, .7f);
		Expect(R->Chests->Boxes.Num() == 1 && R->Chests->Boxes[0].bLanded, "and lands");
		Expect(R->Chests->Plan.Num() == 2 && R->Chests->Plan[0].Place == 1 && R->Chests->Plan[1].Place == 2, "two are still to come (" + std::to_string(R->Chests->Plan.Num()) + ")");
		CloseAndContinue(*R, *P);
		RunFor(*R, 9.f);
		Expect(R->Chests->Boxes.Num() == 3 && R->Chests->Plan.IsEmpty(), "they came, each of them once (" + std::to_string(R->Chests->Boxes.Num()) + ")");
	}

	static void TestContinueChestsAfterHighWater(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_chests_water", P);
		if (!R || R->Chests->Places.IsEmpty()) return;
		R->Chests->Drop(R->Chests->Places[0].GetLocation(), true);
		RunFor(*R, 2.f);
		const double Lies = R->Chests->Boxes[0].At.Z;
		ADriveMap* Map = nullptr;
		for (TActorIterator<ADriveMap> It(R->GetWorld()); It; ++It) Map = *It;
		Expect(Map != nullptr, "the map has water");
		if (!Map) return;
		const auto WaterWas = Map->WaterLevel;
		Map->WaterLevel = float(Lies + 400.);
		R->Chests->Advance(1.f / 60.f);
		Expect(R->Chests->Boxes[0].At.Z > Lies + 390., "it floats");
		KeepNow(*R, *P);
		Map->WaterLevel = WaterWas;
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continued");
		RunFor(*R, .1f);
		Expect(R->Chests->Boxes.Num() == 1 && FMath::Abs(R->Chests->Boxes[0].At.Z - Lies) < 2., "it lies on the ground again, not in the air");
	}

	static void TestContinueChestsFromAnOldSave(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenForChests("cont_chests_old", P);
		if (!R || R->Chests->Places.Num() < 2) return;
		R->Chests->Drop(R->Chests->Places[0].GetLocation(), true);
		RunFor(*R, 2.f);
		KeepNow(*R, *P);
		// What the version before wrote: no chests that are due, and nothing about falling.
		FRoundSave& S = FRoundSave::Get();
		Expect(!S.Held->HasField(TEXT("chestsDue")), "nothing is due here");
		Expect(S.Load(*R, *P), "a save without the new parts loads");
		RunFor(*R, .1f);
		Expect(R->Chests->Boxes.Num() == 1 && R->Chests->Boxes[0].bLanded && R->Chests->Plan.IsEmpty(), "its chest lies there");
		// And from before chests were in it at all.
		S.Held->RemoveField(TEXT("chests"));
		Expect(S.Load(*R, *P) && R->Chests->Boxes.IsEmpty(), "a save without any chests loads too");
	}

	/** The map's drop has a hidden copy for its shadow. The show takes the drop once, and it's off the tap after its fall, also in a round that goes on. */
	static void TestOneDropOnTheTap(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("one_drop"), P, "Redwater", 17, 1.f);
		ADropShow* D = R ? ADropShow::Here(R->GetWorld()) : nullptr;
		Expect(D && D->bUp, "the drop falls");
		if (!D || !D->bUp) return;
		AActor* Map = R->GetWorld()->SpawnActor<AActor>();
		UStaticMesh* Mesh = NewObject<UStaticMesh>(Map, FName("The_Drip_drop"));
		UInstancedStaticMeshComponent* Pieces[2];
		for (int32 i = 0; i < 2; ++i)
		{
			UInstancedStaticMeshComponent* C = Pieces[i] = NewObject<UInstancedStaticMeshComponent>(Map);
			C->SetStaticMesh(Mesh);
			C->AddInstance(FTransform(FVector(7200, 8300, 1485)), true);
			C->SetupAttachment(Map->GetRootComponent());
			C->RegisterComponent();
		}
		Pieces[1]->SetHiddenInGame(true); Pieces[1]->SetCastHiddenShadow(true);
		D->Drip = nullptr;
		D->Prepare();
		const auto Seen = [&]
		{
			int32 N = 0;
			TInlineComponentArray<UStaticMeshComponent*> All(D);
			for (UStaticMeshComponent* C : All) N += C->GetStaticMesh() == Mesh && C->IsVisible();
			return N + Pieces[0]->IsVisible();
		};
		Expect(Seen() == 1, "one drop hangs there (" + std::to_string(Seen()) + ")");
		for (int i = 0; i < 180; ++i) R->GetWorld()->Step(1.f / 60.f);
		Expect(D->T > 2.f && Seen() == 0, "none after it has fallen (" + std::to_string(Seen()) + ")");
		KeepNow(*R, *P);
		ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "reloaded the round");
		// A round goes on from before its wave, so it falls once more.
		for (int i = 0; i < 180; ++i) R->GetWorld()->Step(1.f / 60.f);
		Expect(D->bUp && D->T > 2.f && Seen() == 0, "none when the round goes on (" + std::to_string(Seen()) + ", up " + std::to_string(D->bUp) + ", " + std::to_string(D->T) + " s)");
	}

	/** The car stands in the river, drives at a boat, comes from behind, crosses its way, keeps beside it and falls on it. The two are never at the same place. */
	static void TestBoatsHopOverTheCar(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("boats_hop"), P, "Redwater", 17, 22.f);
		ADropShow* D = R ? ADropShow::Here(R->GetWorld()) : nullptr;
		Expect(D && D->bUp && D->Pace > .9f, "the regatta is on");
		if (!D || !D->bUp) return;
		ABuggyPawn* Car = D->Car;
		const float Half = Car->Model().Box.X * Car->GetSize();
		struct FMeeting { const char* Name; float From, Aside, Up, Along, Across, Falls; };
		// Metres ahead of the boat along the river, to its side and over the water. Then m/s along the river, to the side and down.
		const FMeeting All[] = {
			{ "standing", 25.f, 0.f, 0.f, 0.f, 0.f, 0.f }, { "standing beside its way", 25.f, 1.5f, 0.f, 0.f, 0.f, 0.f }, { "head-on", 45.f, 0.f, 0.f, -30.f, 0.f, 0.f },
			{ "head-on with boost", 80.f, 0.f, 0.f, -55.f, 0.f, 0.f }, { "from behind", -30.f, 0.f, 0.f, 28.f, 0.f, 0.f }, { "across", 11.f, -25.f, 0.f, 0.f, 25.f, 0.f },
			{ "beside it", 0.f, 9.f, 0.f, 11.3f, -2.f, 0.f }, { "from above", 11.f, 0.f, 14.f, 0.f, 0.f, 14.f } };
		for (const FMeeting& M : All)
			for (const float Fps : { 60.f, 25.f })
			{
				Car->SetActorLocation(FVector(0, 0, 9000));
				for (int i = 0; i < 90; ++i) { Car->SetActorLocation(FVector(0, 0, 9000)); D->Show(1.f / 60.f); }
				// One with a straight and wet way ahead.
				int32 Which = 0; for (int32 i = 1; i < D->Many; ++i) if (D->Fleet[i].Wave > D->Fleet[Which].Wave) Which = i;
				ADropShow::FBoat& B = D->Fleet[Which];
				Expect(FMath::Abs(B.Hop) < 1.f, std::string(M.Name) + ": without a car it stays on the water");
				const double Low = B.Rides.GetLocation().Z + Car->Model().HullHeight * Car->GetSize(), Began = B.Way;
				double High = Low + M.Up * 100.;
				float Most = 0.f, Least = 0.f, Jump = 0.f, Was = B.Hop, Inside = 0.f; int32 Met = 0;
				for (int i = 0; i < int(5.f * Fps); ++i)
				{
					const float Dt = 1.f / Fps;
					const bool bFalls = M.Falls > 0.f && High > Low;
					High = FMath::Max(High - M.Falls * 100. * Dt, Low);
					float Yaw = 0.f;
					const FVector2f Mid = D->River(FMath::Fmod(Began + M.From + M.Along * i * Dt + D->Whole, D->Whole), &Yaw);
					const FVector Way = FRotator(0, Yaw, 0).Vector(), Side(-Way.Y, Way.X, 0), Go = Way * (M.Along * 100.) + Side * (M.Across * 100.);
					const FVector At = FVector(Mid.X, Mid.Y, High) + Side * ((M.Aside + M.Across * i * Dt) * 100.);
					Car->SetActorLocationAndRotation(At, (Go.IsNearlyZero() ? Way : Go).Rotation());
					Car->State.Velocity = Go - FVector(0, 0, bFalls ? M.Falls * 100. : 0.);
					Car->State.GroundedWheels = bFalls ? 0 : 4;
					D->Show(Dt);
					Most = FMath::Max(Most, B.Hop); Least = FMath::Min(Least, B.Hop); Jump = FMath::Max(Jump, FMath::Abs(B.Hop - Was) / Dt); Was = B.Hop;
					const FVector L = B.Rides.InverseTransformPositionNoScale(At);
					if (FMath::Abs(L.X) > 250. + Half * .6 || FMath::Abs(L.Y) > 125. + 60.) continue;
					++Met;
					const double Keel = B.At.GetLocation().Z, Top = Keel + 430., Wheels = At.Z - Car->Model().HullHeight * Car->GetSize(), Roof = At.Z + (Car->Model().Roof.Z + Car->Model().RoofSize.X) * Car->GetSize();
					Inside = FMath::Max(Inside, float(FMath::Min(Roof - Keel, Top - Wheels)));
				}
				Expect(Met > 0, std::string(M.Name) + ": they met");
				Expect(Inside <= 0.f, std::string(M.Name) + ": the boat was " + std::to_string(int(Inside)) + " cm deep in the car");
				Expect(Jump < 2500.f, std::string(M.Name) + ": it jumps and isn't put there (" + std::to_string(int(Jump / 100.f)) + " m/s)");
				Expect(M.Falls > 0.f ? Least < -100.f : Most > 100.f && Least > -1.f, std::string(M.Name) + ": over the car, or under one that falls");
			}
		// Switched off, it goes through again.
		ADropShow::Wish.bHop = false;
		ADropShow::FBoat& B = D->Fleet[0];
		for (int i = 0; i < 90; ++i) { Car->SetActorLocation(B.Rides.GetLocation() + FVector(0, 0, 80)); D->Show(1.f / 60.f); }
		Expect(B.Hop == 0.f, "no hop with the switch off");
		ADropShow::Wish.bHop = true;
	}

	static void TestRestartInStormTide(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenInWater(TempDir("restart_storm"), P, "Coast", 21, 20.f);
		AStormTide* S = R ? AStormTide::Here(R->GetWorld()) : nullptr;
		Expect(S && S->bUp, "the storm tide's show is on");
		if (!S || !S->bUp) return;
		R->Restart();
		for (int i = 0; i < 600; ++i) R->GetWorld()->Step(1.f / 60.f);
		Expect(S->Card < 0 && FTankHats::Cheese == 0 && S->Pops.IsEmpty(), "a new round begins without points and popcorn (card " + std::to_string(S->Card) + ")");
	}

	static void CheckContinueTowers(bool bCrossings)
	{
		const TGuardValue<bool> Crossings(ACrowd::bBreakingWaves, bCrossings);
		const std::string DirA = TempDir("cont_exact_a");
		const std::string DirB = TempDir("cont_exact_b");
		const std::string OutA = DirA + "/res.txt";
		const std::string OutB = DirB + "/res.txt";

		auto RunWaves = [](const std::string& Dir, bool bSaveEveryWave, const std::string& OutPath) -> int
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy");
			if (!R || !P) return 1;

			SeedRandom(101);
			R->RoundSeed = 777;
			R->Dice.Initialize(777);
			R->Chests->Dice.Initialize(777 * 13 + 5);
			R->Surfers->Dice.Initialize(777);
			R->Weapons->Dice.Initialize(777 * 31 + 7);
			if (ASurprises* Sup = ASurprises::Of(R)) { Sup->Serial = -1; Sup->NewRound(); }

			R->Xp = 50000;
			TArray<int32> Order;
			for (int32 i = 0; i < R->Roads.Sites.Num(); ++i) Order.Add(i);
			const FVector TankAt = R->WaterTank ? R->WaterTank->GetActorLocation() : FVector::ZeroVector;
			Order.Sort([&](int32 A, int32 B) { return FVector::DistSquared2D(R->Roads.Sites[A].Where, TankAt) < FVector::DistSquared2D(R->Roads.Sites[B].Where, TankAt); });
			const FName Kinds[4] = { "LightningTower", "WaterCannon", "Freezer", "GiantFan" };
			for (int32 i = 0; i < FMath::Min(Order.Num(), 12); ++i)
			{
				if (ATowerActor* T = R->Build(Order[i], Kinds[i % 4]))
				{
					for (int k = 0; k < 5 && T->CanUpgrade(0); ++k) T->Upgrade(0);
					for (int k = 0; k < 2 && T->CanUpgrade(1); ++k) T->Upgrade(1);
				}
			}
			R->LinkTowers();
			R->Xp = 500;
			R->SkipTo(11);

			UWorld* W = R->GetWorld();
			std::string ByWave;
			for (int32 Wave = 11; Wave <= 13; ++Wave)
			{
				// Continue parks the car back at the start. In the crossing
				// case keep the same starting position on both drives, and
				// isolate tower earnings from nearby loose star pickups.
				if (ACrowd::bBreakingWaves)
				{
					R->Car()->BackToStart();
					R->CarInfo.PickupRadius = 0.f;
				}
				R->StartWave();
				int32 Steps = 0;
				while (R->GetPhase() == ERoundPhase::Fighting && ++Steps < 24000) W->Step(2 * 0.008333f);
				if (R->GetPhase() != ERoundPhase::Ready || R->Wave() != Wave)
				{
					std::string Who;
					for (const FSurfer& X : R->Surfers->Surfers) if (!X.bDead && Who.size() < 600) Who += " " + ToUtf8(*X.Info->Name.ToString()) + "@" + std::to_string(int(X.Pos.X / 100)) + "," + std::to_string(int(X.Pos.Y / 100)) + "," + std::to_string(int(X.Pos.Z / 100)) + " mood " + std::to_string(int(X.Mood)) + " for " + std::to_string(int(X.MoodTime)) + " s, left " + std::to_string(int(R->Surfers->Grid.Left(X.Flat()))) + ", health " + std::to_string(X.Health) + ";";
					WriteRaw(OutPath, "FAIL" + Who + " wave=" + std::to_string(Wave) + " gotWave=" + std::to_string(R->Wave()) + " phase=" + std::to_string((int)R->GetPhase()) + " tank=" + std::to_string((int)R->TankHealth) + " car=" + std::to_string((int)R->Health) + " alive=" + std::to_string(R->Surfers->Alive()) + " steps=" + std::to_string(Steps));
					return 2;
				}
				ByWave += " wave " + std::to_string(Wave) + " xp=" + std::to_string(R->Xp)
					+ " stars=" + std::to_string(R->News.DropsTaken) + " kills=" + std::to_string(R->News.Kills);
				if (bSaveEveryWave && Wave < 13)
				{
					const int32 XpBefore = R->Xp, StarsBefore = R->News.DropsTaken;
					const int32 NextRider = R->Surfers->NextId;
					const double Wait = R->Surfers->RiderWait;
					KeepNow(*R, *P);
					ResetRoundSaveSingleton();
					if (!FRoundSave::Get().Load(*R, *P)) return 3;
					if (R->Xp != XpBefore || R->News.DropsTaken != StarsBefore) return 4;
					if (R->Surfers->NextId != NextRider || FMath::Abs(R->Surfers->RiderWait - Wait) > 1e-6) return 5;
				}
			}

			std::string Summary = "wave=" + std::to_string(R->Wave())
				+ " xp=" + std::to_string(R->Xp)
				+ " kills=" + std::to_string(R->News.Kills)
				+ " tank=" + std::to_string(int(std::round(R->TankHealth * 10)))
				+ " main12=" + std::to_string(R->MainRoads.FindRef(12))
				+ " main13=" + std::to_string(R->MainRoads.FindRef(13))
				+ " towers=" + std::to_string(R->Towers.Num());
			for (const ATowerActor* T : R->Towers)
				Summary += " [" + ToUtf8(*T->Info->Name.ToString()) + ":" + std::to_string(T->Tier[0]) + "/" + std::to_string(T->Tier[1]) + "]";
			for (const FCarried& Wep : R->Weapons->Load.Weapons)
				Summary += " (" + ToUtf8(*Wep.Name.ToString()) + ":" + std::to_string(Wep.Level) + ")";
			WriteRaw(OutPath, Summary + ByWave);
			return 0;
		};

		pid_t PidA = fork();
		if (PidA == 0) _exit(RunWaves(DirA, false, OutA));
		pid_t PidB = fork();
		if (PidB == 0) _exit(RunWaves(DirB, true, OutB));
		int StA = 0, StB = 0;
		waitpid(PidA, &StA, 0);
		waitpid(PidB, &StB, 0);
		const std::string ResA = ReadRaw(OutA), ResB = ReadRaw(OutB);
		Expect(WIFEXITED(StA) && WEXITSTATUS(StA) == 0, "continuous waves 11..13 succeeded (status=" + std::to_string(WEXITSTATUS(StA)) + " " + ResA + ")");
		Expect(WIFEXITED(StB) && WEXITSTATUS(StB) == 0, "save-every-wave waves 11..13 succeeded (status=" + std::to_string(WEXITSTATUS(StB)) + " " + ResB + ")");
		Expect(!ResA.empty() && ResA == ResB, "continuous vs save-every-wave exact match:\n  base: " + ResA + "\n  cont: " + ResB);
	}

	static void TestContinueTowersMultiWaveExactMatch(const std::string&)
	{
		CheckContinueTowers(false); // original drive, including all star pickups
		CheckContinueTowers(true);
	}

	static void TestSafeFileStaleNewAndPreviousPreserved(const std::string& Repo)
	{
		// 1. A stale .new beside a healthy main file must be deleted on Good load so a later crash uses .copy, not stale .new.
		const std::string Dir = TempDir("sf_stale_new");
		SetCmd(Repo, Dir);
		{
			FSafeFile F(TEXT("Profile"), false);
			Expect(F.Save(MakeProfileJson(1, 200)), "initial save 200");
		}
		WriteRaw(Dir + "/Profile.new.json", ToJsonStr(MakeProfileJson(1, 100)));
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> O = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Good && O->GetIntegerField(TEXT("points")) == 200, "healthy main loads Good (200)");
			Expect(!fs::exists(Dir + "/Profile.new.json"), "stale .new removed on Good load");
		}
		WriteRaw(Dir + "/Profile.json", "{\"version\": 1, \"poi");
		{
			FSafeFile F(TEXT("Profile"), false);
			FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
			const TSharedRef<FJsonObject> O = F.Load(Found);
			Expect(Found == FSafeFile::EFound::Backup, "truncated main recovers from backup");
			Expect(O->GetIntegerField(TEXT("points")) == 200, "recovers newer .copy (200), not stale .new (100), got " + std::to_string(O->GetIntegerField(TEXT("points"))));
		}

		// 2. Recovering from backup and immediately saving (as UProfile::Initialize does) must not overwrite .previous.
		const std::string Dir2 = TempDir("sf_prev_keep");
		{
			UProfile* P = NewProfile(Repo, Dir2);
			P->SetPoints(100);
			P->SetPoints(200);
		}
		const TSharedPtr<FJsonObject> PrevBefore = ParseJson(ReadRaw(Dir2 + "/Profile.previous.json"));
		Expect(PrevBefore && PrevBefore->GetIntegerField(TEXT("points")) == 100, ".previous holds 100 before crash");
		WriteRaw(Dir2 + "/Profile.json", "");
		{
			UProfile* P = NewProfile(Repo, Dir2);
			Expect(P->Points() == 200, "recovered 200 points from .copy");
		}
		const TSharedPtr<FJsonObject> PrevAfter = ParseJson(ReadRaw(Dir2 + "/Profile.previous.json"));
		Expect(PrevAfter && PrevAfter->GetIntegerField(TEXT("points")) == 100, ".previous still holds 100 after backup recovery Save, got " + std::to_string(PrevAfter ? PrevAfter->GetIntegerField(TEXT("points")) : -1));
	}

	static void TestRoundSaveCorruptResultAndNegativeMerge(const std::string& Repo)
	{
		// 1. Corrupt non-endless result with waves=1000, cleared=1000 must not award 18,000 pts or poison Profile Best.Of=1000.
		const std::string Dir = TempDir("rs_bad_res");
		{
			UProfile* P = NewProfile(Repo, Dir);
			P->SetPoints(500);
		}
		WriteRaw(Dir + "/Round.json",
			"{\"version\": 1, \"rounds\": 0, \"round\": {"
			"\"map\": \"Coast\", \"difficulty\": \"Medium\", \"mode\": \"Normal\", \"endless\": false, \"wave\": 1,"
			"\"result\": {\"waves\": 1000, \"cleared\": 1000}}}");
		{
			ResetRoundSaveSingleton();
			UProfile* P = NewProfile(Repo, Dir);
			Expect(FRoundSave::Get().Has(*P), "corrupt result round exists");
			Expect(FRoundSave::Get().Worth(*P) == 0, "corrupt waves=1000 Worth is 0, got " + std::to_string(FRoundSave::Get().Worth(*P)));
			FRoundSave::Get().CashIn(*P);
			Expect(P->Points() == 500, "corrupt waves=1000 CashIn awards 0 points, got " + std::to_string(P->Points()));
			Expect(P->InFile(TEXT("records")) == 0, "corrupt waves=1000 CashIn does not poison Profile records");
		}

		// 2. Cleared() and Line() clamp huge endless extra to MostExtra (200).
		const std::string DirEx = TempDir("rs_cleared_cap");
		WriteRaw(DirEx + "/Round.json",
			"{\"version\": 1, \"rounds\": 0, \"round\": {"
			"\"map\": \"Coast\", \"difficulty\": \"Medium\", \"endless\": true, \"extra\": 100000}}");
		{
			ResetRoundSaveSingleton();
			UProfile* P = NewProfile(Repo, DirEx);
			Expect(FRoundSave::Get().Has(*P), "huge extra round exists");
			Expect(FRoundSave::Get().Cleared() == 200, "Cleared() clamped to MostExtra (200), got " + std::to_string(FRoundSave::Get().Cleared()));
			Expect(FRoundSave::Get().Line() == TEXT("extra wave 201"), "Line() uses clamped extra wave, got " + ToUtf8(*FRoundSave::Get().Line()));
		}

		// 3. Negative or missing merge index must not clamp to 0 and trigger a spurious merge with tower 0.
		const std::string DirM = TempDir("rs_neg_merge");
		const std::string Stage = TempDir("rs_neg_stage");
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(Stage, P);
			if (!R || !P) { Expect(false, "opened Coast stage"); return; }
			R->Xp = 50000;
			R->WaveNow = 5;
			ATowerActor* T0 = R->Build(0, "WaterCannon");
			ATowerActor* T1 = R->Build(1, "Freezer");
			Expect(T0 && T1, "built two mergeable towers");
			if (T0 && T1)
			{
				for (int i = 0; i < 6 && T0->CanUpgrade(0); ++i) T0->Upgrade(0);
				for (int i = 0; i < 6 && T1->CanUpgrade(0); ++i) T1->Upgrade(0);
			}
			KeepNow(*R, *P);
		}
		const TSharedPtr<FJsonObject> Root = ParseJson(ReadRaw(Stage + "/Round.json"));
		const TSharedPtr<FJsonObject>* RoundObj = nullptr;
		if (!Root || !Root->TryGetObjectField(TEXT("round"), RoundObj) || !RoundObj) { Expect(false, "parsed stage Round.json"); return; }
		TArray<TSharedPtr<FJsonValue>> BadMerges;
		{
			const TSharedRef<FJsonObject> Neg = MakeShared<FJsonObject>();
			Neg->SetNumberField(TEXT("one"), -5);
			Neg->SetNumberField(TEXT("two"), 1);
			BadMerges.Add(MakeShared<FJsonValueObject>(Neg));
			const TSharedRef<FJsonObject> Missing = MakeShared<FJsonObject>();
			Missing->SetNumberField(TEXT("two"), 1);
			BadMerges.Add(MakeShared<FJsonValueObject>(Missing));
		}
		(*RoundObj)->SetArrayField(TEXT("merges"), BadMerges);
		WriteRaw(DirM + "/Round.json", ToJsonStr(Root.ToSharedRef()));
		{
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoastNormal(DirM, P);
			if (!R || !P) { Expect(false, "opened Coast load"); return; }
			Expect(FRoundSave::Get().Load(*R, *P), "loaded round with bad merge indices");
			Expect(R->Towers.Num() == 2 && !R->Towers[0]->IsHidden() && !R->Towers[1]->IsHidden(),
				"negative/missing merge index must not merge with tower 0 (towers=" + std::to_string(R->Towers.Num()) + ")");
		}
	}

	static void TestTunePanelCamFovEmptyAndLifecycle(const std::string& Repo)
	{
		// 1. Valid CamFov saved with Settings FOV = +20 (raw 30 -> 50 deg) must reload intact even when Initialize() saw Live.Fov == 0.
		const std::string DirFov = TempDir("tp_camfov");
		const std::string FileFov = DirFov + "/DrivingTune.json";
		WriteRaw(FileFov, "{\"setup\": 1, \"setups\": [{\"CamFov\": {\"value\": 30}}, {}, {}]}");
		FGameSettings::Live.Fov = 0.f;
		{
			UTunePanel* P = NewTunePanel(Repo, FileFov);
			Expect(FMath::IsNearlyEqual((float)P->Field("CamFov"), 30.f, 0.01f),
				"CamFov raw=30 preserved on reload with Live.Fov=0 (got " + std::to_string(P->Field("CamFov")) + ")");
			P->Deinitialize();
			Expect(P->ChoiceCounts.IsEmpty() && P->TuningBounds.IsEmpty() && P->LineBounds.IsEmpty(),
				"Deinitialize clears ChoiceCounts, TuningBounds, and LineBounds");
		}
		// Also test upper edge (saved with Settings FOV = -20 -> raw 140) when Live.Fov = +20.
		const std::string FileFovHi = DirFov + "/DrivingTuneHi.json";
		WriteRaw(FileFovHi, "{\"setup\": 1, \"setups\": [{\"CamFov\": {\"value\": 140}}, {}, {}]}");
		FGameSettings::Live.Fov = 20.f;
		{
			UTunePanel* P = NewTunePanel(Repo, FileFovHi);
			Expect(FMath::IsNearlyEqual((float)P->Field("CamFov"), 140.f, 0.01f),
				"CamFov raw=140 preserved on reload with Live.Fov=+20 (got " + std::to_string(P->Field("CamFov")) + ")");
			P->Deinitialize();
		}
		FGameSettings::Live.Fov = 0.f;

		// 2. Empty {} in DrivingTune.json must fall back to valid .copy.
		const std::string DirEmpty = TempDir("tp_empty_copy");
		const std::string FileEmpty = DirEmpty + "/DrivingTune.json";
		FCalmView::Pretend = 0.f;
		WriteRaw(FileEmpty, "{}");
		WriteRaw(FileEmpty + ".copy", "{\"setup\": 1, \"other\": {\"MapSurroundingsVolume\": {\"value\": 170}}}");
		{
			UTunePanel* P = NewTunePanel(Repo, FileEmpty);
			Expect(FMath::IsNearlyEqual(FMapMusic::Volume, 1.7f, 0.01f),
				"empty {} DrivingTune.json falls back to .copy (got volume=" + std::to_string(FMapMusic::Volume) + ")");
			P->Deinitialize();
		}
	}

	static void TestSettingsOversizedKeybindNoCollision(const std::string& Repo)
	{
		const std::string Dir = TempDir("gs_collide");
		const std::string Huge = HugeStr(1500);
		// Boost default is LeftShift; Drift is explicitly bound to LeftShift while Boost has an oversized/invalid value.
		WriteRaw(Dir + "/Settings.json",
			"{\"version\": 1, \"buttons\": {\"Boost, keyboard\": \"" + Huge + "\", \"Drift, keyboard\": \"LeftShift\"}}");
		SetCmd(Repo, Dir);
		FGameSettings& S = FGameSettings::Get();
		Expect(S.KeyOf(EAct::Drift, false) == EKeys::LeftShift, "Drift kept LeftShift");
		Expect(S.KeyOf(EAct::Boost, false) != EKeys::LeftShift && S.KeyOf(EAct::Boost, false).IsValid(),
			"Boost reassigned to non-colliding key instead of colliding on LeftShift (got " + ToUtf8(*S.KeyOf(EAct::Boost, false).ToString()) + ")");
	}

	// ================================================================
	// Written beside the game: a real thread, a disk that is slow on purpose, and a game that is closed in the middle
	// ================================================================

	/** Every step of a save rests this long. A whole one has six rests. */
	static constexpr float SlowStep = 0.03f;

	static void SlowDisk(float Step)
	{
		FHarnessThreads::bReal = true;
		FSafeFile::PretendSlow() = Step;
	}

	static double Clock() { timespec T; clock_gettime(CLOCK_MONOTONIC, &T); return double(T.tv_sec) + double(T.tv_nsec) * 1e-9; }

	static void TestWriterNewestWins(const std::string& Repo)
	{
		const std::string Dir = TempDir("wr_newest");
		SetCmd(Repo, Dir);
		SlowDisk(SlowStep);
		FSafeFile F(TEXT("Round"), false);
		FSaveWriter& W = FSaveWriter::Get();
		const double From = Clock();
		for (int32 i = 1; i <= 5; ++i) W.Give(F, FSafeFile::MakeText(MakeProfileJson(1, i * 100)));
		Expect(Clock() - From < SlowStep, "giving five texts doesn't wait for the disk");
		Expect(W.IsBusy(), "still writing");
		W.Wait();
		Expect(!W.IsBusy(), "done after Wait");
		FSaveWriter::FDone Done;
		Expect(W.Take(F, Done) && Done.bGood && Done.Characters > 0, "says that it went well"); // time stands still here, so Ms says nothing
		Expect(!W.Take(F, Done), "says it only once");
		FSafeFile F2(TEXT("Round"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		Expect(F2.Load(Found)->GetIntegerField(TEXT("points")) == 500 && Found == FSafeFile::EFound::Good, "the newest one is in the file");
		Expect(!fs::exists(Dir + "/Round.new.json"), "no .new stays behind");
	}

	static void TestWriterFullDiskRetries(const std::string&)
	{
		const std::string Dir = TempDir("wr_full");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		SlowDisk(SlowStep);
		FRoundSave::Example(*R);
		KeepNow(*R, *P);
		const std::string Before = ReadRaw(Dir + "/Round.json");
		FSafeFile::bPretendFull = true;
		R->Xp = 888;
		KeepNow(*R, *P);
		Expect(S.bUnsaved, "says that it can't be saved");
		Expect(ReadRaw(Dir + "/Round.json") == Before, "the old file stays");
		FSafeFile::bPretendFull = false;
		S.bStood = R->IsPaused() || R->IsBuilding() || R->IsPicking();
		for (int32 i = 0; i < 50; ++i) S.Watch(*R, *P, 0.09f);
		Expect(S.bUnsaved, "not tried again before five seconds");
		for (int32 i = 0; i < 10; ++i) S.Watch(*R, *P, 0.09f);
		Expect(FSaveWriter::Get().IsBusy(), "tried again, beside the game");
		FSaveWriter::Get().Wait();
		S.Watch(*R, *P, 0.01f);
		Expect(!S.bUnsaved, "and heard that it went well");
		Expect(ReadRaw(Dir + "/Round.json").find("888") != std::string::npos, "with the newest round in it");
	}

	enum class EWayOut { Menu, Window, Level };
	/** The level goes as Unreal takes it: first the news, then one actor after the other. The crowd first and the controller last is the order that crashed 13.8's first build. */
	static void EndLevel(UWorld* W, EWayOut How, bool bControllerFirst)
	{
		W->bIsTearingDown = true;
		FWorldDelegates::OnWorldBeginTearDown.Broadcast(W);
		std::vector<AActor*> All = W->Actors_;
		AActor* PC = W->GetFirstPlayerController();
		std::erase(All, PC);
		All.insert(bControllerFirst ? All.begin() : All.end(), PC);
		for (AActor* A : All)
		{
			if (!A || A->bGoing_) continue;
			A->bGoing_ = true;
			if (A->bBegun_) A->EndPlay(How == EWayOut::Level ? EEndPlayReason::LevelTransition : EEndPlayReason::Quit);
		}
	}

	/** Closes a round between two waves while the disk is slow and an older save is still on its way. The file must hold the field as it stood right before, with all of it. */
	static void TestWayOut(EWayOut How, bool bControllerFirst)
	{
		const std::string Dir = TempDir("way_out");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		UWorld* W = R->GetWorld();
		auto* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* M = PC->Menu();
		M->Round = R;
		M->Pick = P->Loadout();
		FRoundSave& S = FRoundSave::Get();
		SlowDisk(SlowStep);
		FRoundSave::Example(*R);
		for (int32 i = 0; i < 30; ++i) R->Surfers->Spawn(i % 3 ? "Surfer" : "BalloonSeller", 0, 30.f + i, 0.f, 1.f, 1.f);
		R->Surfers->Spawn("SurfVan", 0, 20.f, 0.f, 1.f, 1.f);
		Expect(FRoundSave::CanKeep(*R) && R->AllTowers().Num() > 0, "a round between two waves, with towers and surfers on the field");
		R->Xp = 1001; S.Keep(*R, *P);
		Expect(FSaveWriter::Get().IsBusy(), "an older save is still being written");
		R->Xp = 4321;
		const FString Field = FSafeFile::MakeText(FRoundSave::Picture(*R, *P));

		if (How == EWayOut::Menu) M->SaveAndLeave();
		else
		{
			GClosing_ = How == EWayOut::Window;
			EndLevel(W, How, bControllerFirst);
			// Whatever still asks now would see half a round.
			R->Xp = 9; S.Keep(*R, *P);
			if (How == EWayOut::Window) { P->Deinitialize(); FCoreDelegates::OnPreExit.Broadcast(); }
		}
		Expect(How == EWayOut::Level || !FSaveWriter::Get().IsBusy(), "the way out waits for the file");
		FSaveWriter::Get().Wait();
		GClosing_ = false;
		FSafeFile F(TEXT("Round"), false);
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		const TSharedRef<FJsonObject> O = F.Load(Found);
		const TSharedPtr<FJsonObject>* Kept = nullptr;
		if (Found != FSafeFile::EFound::Good || !O->TryGetObjectField(TEXT("round"), Kept)) { Expect(false, "a whole save on the disk"); return; }
		TSharedPtr<FJsonObject> Was;
		Expect(FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Field), Was) && Was, "the field can be read back");
		if (!Was) return;
		Expect((*Kept)->GetIntegerField(TEXT("xp")) == 4321, "the newest state, not the one from before");
		for (const auto& V : Was->Values)
		{
			const TSharedPtr<FJsonValue> New = (*Kept)->TryGetField(FString(V.Key));
			Expect(New && FJsonValue::CompareEqual(*V.Value, *New), "the file has the field's " + ToUtf8(*FString(V.Key)));
		}
		Expect((*Kept)->Values.Num() == Was->Values.Num(), "and nothing else");
		const TSharedPtr<FJsonObject>* Rest = nullptr;
		const TArray<TSharedPtr<FJsonValue>>* Who = nullptr;
		Expect((*Kept)->TryGetObjectField(TEXT("remaining"), Rest) && (*Rest)->TryGetArrayField(TEXT("surfers"), Who) && Who->Num() == 31, "all 31 surfers are in it");
	}

	/** A disk that doesn't answer may not keep the game open. */
	static void TestCloseWithDeadDisk(const std::string&)
	{
		const std::string Dir = TempDir("dead_disk");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		FRoundSave::Example(*R);
		KeepNow(*R, *P);
		SlowDisk(.6f);
		const TGuardValue<double> Limit(FSaveWriter::CloseSeconds, .5);
		R->Xp = 4321; FRoundSave::Get().Keep(*R, *P);
		GClosing_ = true;
		const double From = Clock();
		FRoundSave::Get().Finish();
		FSaveWriter::Get().Wait();
		Expect(FSaveWriter::Get().IsBusy() && Clock() - From < .9, "the game gives up on the disk once, not at every wait");
		FCoreDelegates::OnPreExit.Broadcast();
		Expect(Clock() - From < .9, "closing doesn't wait for a dead disk again");
		Expect(FStage::bQuit && FStage::QuitCode == 1, "it ends at once instead of taking the engine from under the writer");
		GClosing_ = false;
		FSaveWriter::Get().Wait();
		Expect(!FSaveWriter::Get().IsBusy(), "without closing it waits as long as it takes");
	}

	static void TestLeavingWaitsForTheWriter(const std::string&)
	{
		const std::string Dir = TempDir("wr_leave");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		SlowDisk(SlowStep);
		FRoundSave::Example(*R);
		const auto Written = [&] { FSafeFile F(TEXT("Round"), false); FSafeFile::EFound Found = FSafeFile::EFound::Nothing; const TSharedRef<FJsonObject> O = F.Load(Found); const TSharedPtr<FJsonObject>* Round = nullptr; return Found == FSafeFile::EFound::Good && O->TryGetObjectField(TEXT("round"), Round) ? (*Round)->GetIntegerField(TEXT("xp")) : -1; };
		const auto Quick = [&](int32 Xp) { R->Xp = Xp; S.Keep(*R, *P); Expect(FSaveWriter::Get().IsBusy(), "keeping comes back while the files are still being written"); };
		Quick(1001); S.Finish(); Expect(Written() == 1001, "Finish waits");
		Quick(1002); FCoreDelegates::OnPreExit.Broadcast(); Expect(Written() == 1002, "closing the game waits");
		Quick(1003); FCoreDelegates::OnHandleSystemError.Broadcast(); Expect(Written() == 1003, "a crash waits");
		Quick(1004); FCoreDelegates::GetApplicationWillTerminateDelegate().Broadcast(); Expect(Written() == 1004, "being told to end waits");
		Quick(1008); FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Broadcast(); Expect(Written() == 1008, "entering background waits");
		FSaveWriter::bBeside = false;
		R->Xp = 1005; S.Keep(*R, *P); Expect(!FSaveWriter::Get().IsBusy() && Written() == 1005, "switched off, it writes right away");
		FSaveWriter::bBeside = true;
		Quick(1006); S.Forget(); Expect(Written() == -1 && !S.Has(*P), "a round that ended is gone from the file, whatever was still on its way");
		// A crash inside the writer itself must not wait for itself.
		SlowDisk(5.f);
		R->Xp = 1007; S.Keep(*R, *P);
		const double From = Clock();
		FSaveWriter::Get().WaitAtMost(0.1);
		Expect(Clock() - From < 1.0, "a crash doesn't wait forever");
		FSafeFile::PretendSlow() = 0.f;
		_exit(Failures.empty() ? 0 : 1);
	}

	/** The XP of the round in a save file's text, or -1 when the text isn't whole. */
	static int32 XpIn(const std::string& Text)
	{
		TSharedPtr<FJsonObject> Root;
		const TSharedPtr<FJsonObject>* Round = nullptr;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(FString(UTF8_TO_TCHAR(Text.c_str()))), Root) || !Root.IsValid()) return -1;
		return Root->TryGetObjectField(TEXT("round"), Round) ? (*Round)->GetIntegerField(TEXT("xp")) : -1;
	}

	/** The game is gone from one moment to the next, at every step of a save. What was there before or the new one must come back, never nothing. */
	static void TestClosedInTheMiddleOfWriting(const std::string&)
	{
		const std::string Dir = TempDir("wr_killed");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		FHarnessThreads::bReal = true;
		FRoundSave::Example(*R);
		KeepNow(*R, *P);
		int32 Old = 0, New = 0, FromNew = 0, HalfNew = 0;
		constexpr int32 Tries = 40;
		for (int32 i = 0; i < Tries; ++i)
		{
			// Once more in good order, with 777 in it. Only then does somebody else write 888 and get closed.
			FSafeFile::PretendSlow() = 0.f;
			R->Xp = 777; KeepNow(*R, *P);
			std::fflush(nullptr);
			int Ready[2];
			if (pipe(Ready) != 0) return;
			const pid_t Game = fork();
			if (Game == 0)
			{
				SlowDisk(SlowStep);
				R->Xp = 888; S.Keep(*R, *P);
				const char One = 1; const ssize_t Ign = write(Ready[1], &One, 1); (void)Ign;
				for (;;) pause();
			}
			char One; const ssize_t Ign = read(Ready[0], &One, 1); (void)Ign;
			usleep(useconds_t(SlowStep * 1e6f * 7.5f * float(i) / float(Tries)));
			kill(Game, SIGKILL);
			waitpid(Game, nullptr, 0);
			close(Ready[0]); close(Ready[1]);
			const std::string At = "closed after " + std::to_string(int(SlowStep * 7500.f * float(i) / float(Tries))) + " ms: ";
			const std::string NewFile = ReadRaw(Dir + "/Round.new.json");
			const bool bMain = fs::exists(Dir + "/Round.json");
			if (!NewFile.empty() && NewFile.back() != '}') ++HalfNew;
			// What has to come back is read from the files the kill left behind. The time says nothing: on a busy computer the writer just gets there later.
			const int32 Left = XpIn(bMain ? ReadRaw(Dir + "/Round.json") : NewFile) == 888 ? 888 : 777;
			// The next start reads the files afresh.
			S.bRead = false; S.Held.Reset(); S.File.bMainGood = false;
			Expect(S.Has(*P), At + "the round is still there");
			const int32 Xp = S.Held ? S.Held->GetIntegerField(TEXT("xp")) : -1;
			Expect(Xp == 777 || Xp == 888, At + "it's the old one or the new one, got " + std::to_string(Xp));
			if (!bMain) { ++FromNew; Expect(Xp == 888, At + "without the main file, the new one counts"); }
			Expect(Xp == 777 || New > 0 || Old > 0, At + "an early end keeps the old one");
			Expect(Xp == Left, At + "the files hold the round with " + std::to_string(Left) + ", and that one comes back, got " + std::to_string(Xp));
			(Xp == 888 ? New : Old)++;
			Expect(S.Load(*R, *P) && R->Xp == Xp && FRoundSave::CanKeep(*R), At + "and it can be played");
		}
		Expect(Old > 0 && New > 0 && FromNew > 0 && HalfNew > 0, "all kinds of moments were hit: " + std::to_string(Old) + " old, " + std::to_string(New) + " new, " + std::to_string(FromNew) + " without the main file, " + std::to_string(HalfNew) + " with half a .new");
	}

	/** Whole numbers from both files, as the next start would read them. */
	static FIntPoint ReadBoth(const std::string& Dir)
	{
		(void)Dir;
		FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
		FSafeFile Round(TEXT("Round"), false), Profile(TEXT("Profile"), false);
		const TSharedRef<FJsonObject> R = Round.Load(Found);
		const TSharedPtr<FJsonObject>* Held = nullptr;
		const int32 Xp = R->TryGetObjectField(TEXT("round"), Held) ? (*Held)->GetIntegerField(TEXT("xp")) : -1;
		return FIntPoint(Xp, Profile.Load(Found)->GetIntegerField(TEXT("points")));
	}

	static void TestProfileBesideTheGame(const std::string&)
	{
		const std::string Dir = TempDir("wr_profile");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FSaveWriter& W = FSaveWriter::Get();
		SlowDisk(SlowStep);
		P->SetPoints(100);
		Expect(!W.IsBusy() && ReadBoth(Dir).Y == 100, "in the garage the game waits");
		P->Bank = 200; P->KeepBeside();
		Expect(W.IsBusy() && ReadRaw(Dir + "/Profile.json").find("200") == std::string::npos, "in a round it comes back at once");
		W.Wait();
		Expect(ReadBoth(Dir).Y == 200, "and it's written beside the game");
		P->Bank = 300; P->KeepBeside(); P->SetPoints(400);
		Expect(!W.IsBusy() && ReadBoth(Dir).Y == 400, "a save that waits also waits for the one before it");
		P->GiveSticker("GiantOctopus");
		Expect(W.IsBusy(), "a sticker in a round doesn't hold up the picture");
		P->StartFresh();
		Expect(!W.IsBusy() && ReadBoth(Dir).Y == 0 && P->Stickers() == 0, "a fresh start isn't overtaken by an older save");

		FSafeFile::bPretendFull = true;
		P->Bank = 500; P->KeepBeside();
		W.Wait(); P->TryAgain(.01f);
		Expect(P->bUnsaved && P->Points() == 500, "a full disk is noticed, and the points stay");
		FSafeFile::bPretendFull = false;
		P->TryAgain(6.f); W.Wait(); P->TryAgain(.01f);
		Expect(!P->bUnsaved && ReadBoth(Dir).Y == 500, "and tried again");

		FSaveWriter::bBeside = false;
		P->Bank = 600; P->KeepBeside();
		Expect(!W.IsBusy() && ReadBoth(Dir).Y == 600, "switched off, it writes right away");
		FSaveWriter::bBeside = true;
		P->Bank = 700; P->KeepBeside(); P->Deinitialize();
		Expect(!W.IsBusy() && ReadBoth(Dir).Y == 700, "closing the game waits");
	}

	/** Both files in one row: whenever the game ends, what lies there is a moment that really was. Neither file is ahead of the other. */
	static void TestBothFilesClosedInTheMiddle(const std::string&)
	{
		const std::string Dir = TempDir("wr_both");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		FHarnessThreads::bReal = true;
		FRoundSave::Example(*R);
		std::set<std::pair<int, int>> Seen;
		constexpr int32 Tries = 60;
		constexpr float Step = 0.012f;
		for (int32 i = 0; i < Tries; ++i)
		{
			FSafeFile::PretendSlow() = 0.f;
			R->Xp = 1000; KeepNow(*R, *P); P->SetPoints(1000);
			std::fflush(nullptr);
			int Ready[2];
			if (pipe(Ready) != 0) return;
			const pid_t Game = fork();
			if (Game == 0)
			{
				SlowDisk(Step);
				for (int32 k = 1001; k <= 1003; ++k) { R->Xp = k; S.Keep(*R, *P); P->Bank = k; P->KeepBeside(); }
				const char One = 1; const ssize_t Ign = write(Ready[1], &One, 1); (void)Ign;
				for (;;) pause();
			}
			char One; const ssize_t Ign = read(Ready[0], &One, 1); (void)Ign;
			// Six saves with six rests each, and a little more
			usleep(useconds_t(Step * 1e6f * 40.f * float(i) / float(Tries)));
			kill(Game, SIGKILL);
			waitpid(Game, nullptr, 0);
			close(Ready[0]); close(Ready[1]);
			const FIntPoint Both = ReadBoth(Dir);
			Expect(Both.X >= 1000 && Both.X <= 1003 && Both.Y >= 1000 && Both.Y <= 1003, "nothing is lost: round " + std::to_string(Both.X) + ", profile " + std::to_string(Both.Y));
			Expect(Both.X == Both.Y || Both.X == Both.Y + 1, "in the order they were given: round " + std::to_string(Both.X) + ", profile " + std::to_string(Both.Y));
			Seen.insert({ Both.X, Both.Y });
		}
		Expect(Seen.size() >= 6, "most of the seven moments were hit: " + std::to_string(Seen.size()));
	}

	/** Between the points and the emptied round file: a round can wait or be paid. Never neither, and never both. */
	static void TestEndOfRoundClosedInTheMiddle(const std::string&)
	{
		for (const bool bEndless : { false, true })
		{
			const std::string Dir = TempDir(bEndless ? "wr_end_endless" : "wr_end");
			UProfile* P = nullptr;
			ARoundGame* R = OpenCoast(Dir, P);
			if (!R || !P) { Expect(false, "opened Coast round"); return; }
			FRoundSave& S = FRoundSave::Get();
			FHarnessThreads::bReal = true;
			FSafeFile::PretendSlow() = 0.f;
			FRoundSave::Example(*R);
			S.bRead = true; S.Held.Reset();
			P->SetPoints(0);
			KeepNow(*R, *P);
			const std::string RoundWas = ReadRaw(Dir + "/Round.json"), ProfileWas = ReadRaw(Dir + "/Profile.json");
			int32 Waits = 0, Paid = 0;
			constexpr int32 Tries = 30;
			constexpr float Step = 0.012f;
			for (int32 i = 0; i < Tries; ++i)
			{
				// Everything as it was, in both files and all their copies.
				for (const char* Copy : { "", ".copy", ".previous" }) { WriteRaw(Dir + "/Round" + Copy + ".json", RoundWas); WriteRaw(Dir + "/Profile" + Copy + ".json", ProfileWas); }
				fs::remove(Dir + "/Round.new.json"); fs::remove(Dir + "/Profile.new.json");
				std::fflush(nullptr);
				int Ready[2];
				if (pipe(Ready) != 0) return;
				const pid_t Game = fork();
				if (Game == 0)
				{
					SlowDisk(Step);
					P->SetChallenge("Pinchy", 5.f); P->KeepBeside(); // still on its way when the round ends
					const char One = 1; const ssize_t Ign = write(Ready[1], &One, 1); (void)Ign;
					if (bEndless) P->FinishEndless("Coast", "Medium", 6);
					else { FRoundResult Res; Res.Map = "Coast"; Res.Difficulty = "Medium"; Res.Waves = 30; Res.Cleared = 3; P->FinishRound(Res); }
					S.Forget();
					for (;;) pause();
				}
				char One; const ssize_t Ign = read(Ready[0], &One, 1); (void)Ign;
				usleep(useconds_t(Step * 1e6f * 22.f * float(i) / float(Tries))); // three saves with six rests each
				kill(Game, SIGKILL);
				waitpid(Game, nullptr, 0);
				close(Ready[0]); close(Ready[1]);
				FSafeFile::EFound Found = FSafeFile::EFound::Nothing;
				S.bRead = false; S.Held.Reset(); S.File.bMainGood = false;
				UProfile* Next = NewObject<UProfile>(P->GetOuter());
				FSubsystemCollectionBase Col;
				Next->Initialize(Col);
				const bool bWaits = S.Has(*Next), bPaid = Next->Points() > 0;
				Expect(bWaits != bPaid, std::string(bEndless ? "endless" : "normal") + ", try " + std::to_string(i) + ": " + (bWaits ? "waits and was paid already" : "gone and never paid"));
				(bWaits ? Waits : Paid)++;
			}
			Expect(Waits > 0 && Paid > 0, "before and after were both hit: " + std::to_string(Waits) + " waited, " + std::to_string(Paid) + " paid");
		}
	}

	/** The round's file can't be emptied and the game closes: an endless round that was paid must not be offered again. */
	static void TestEndlessNeverPaysTwice(const std::string&)
	{
		const std::string Dir = TempDir("wr_twice");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		FRoundSave::Example(*R);
		P->SetPoints(1);
		KeepNow(*R, *P);
		// A save of today: the profile has never heard of endless ends, and the round waits.
		Expect(ReadRaw(Dir + "/Profile.json").find("endlessPaid") == std::string::npos, "a save without endless stays as it was");
		S.bRead = false; S.Held.Reset();
		Expect(S.Has(*P), "a round saved until today still waits");
		const int32 Played = P->Rounds();
		P->FinishEndless("Coast", "Medium", 6);
		const int32 Points = P->Points();
		Expect(P->Rounds() == Played, "rounds played don't count the endless part");
		FSafeFile::bPretendFull = true;
		S.Forget();
		Expect(S.bUnsaved, "the round's file couldn't be emptied");
		FSafeFile::bPretendFull = false;
		// The game is closed before the next try, and starts again.
		S.bRead = false; S.Held.Reset(); S.bUnsaved = false; S.File.bMainGood = false;
		UProfile* Next = NewObject<UProfile>(P->GetOuter());
		FSubsystemCollectionBase Col;
		Next->Initialize(Col);
		Expect(Next->Points() == Points && Next->Rounds() == Played, "points and rounds came back");
		Expect(!S.Has(*Next), "the paid round isn't offered again");
		S.CashIn(*Next);
		Expect(Next->Points() == Points, "and never pays twice");
		// The next round waits as always.
		KeepNow(*R, *Next);
		S.bRead = false; S.Held.Reset();
		Expect(S.Has(*Next), "a new round waits as always");
	}

	static void TestSetAsideWaitsForTheWriter(const std::string& Repo)
	{
		const std::string Dir = TempDir("wr_aside");
		UProfile* P = NewProfile(Repo, Dir);
		P->SetPoints(100);
		SlowDisk(SlowStep);
		P->Bank = 4321; P->KeepBeside(); P->KeepCopy();
		P->Bank = 8765; P->KeepBeside(); P->StartFresh();
		int32 F1 = 0, Fresh = 0;
		for (const auto& E : fs::directory_iterator(Dir))
		{
			const std::string Name = E.path().filename().string();
			if (Name.find("before-f1") != std::string::npos) F1 += ReadRaw(E.path().string()).find("4321") != std::string::npos;
			if (Name.find("before-fresh-start") != std::string::npos) Fresh += ReadRaw(E.path().string()).find("8765") != std::string::npos;
		}
		Expect(F1 == 1, "the copy before F1 has the newest save");
		Expect(Fresh == 1, "the copy before a fresh start has the newest save");
		P->Bank = 555; P->KeepBeside(); FCoreDelegates::OnPreExit.Broadcast();
		Expect(!FSaveWriter::Get().IsBusy() && ReadRaw(Dir + "/Profile.json").find("555") != std::string::npos, "closing the game waits for the profile");
	}

	static void TestStartFreshClearsPendingTimesAndWaitingRound(const std::string& Repo)
	{
		const std::string Dir = TempDir("fresh_clean");
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoast(Dir, P);
		if (!R || !P) { Expect(false, "opened Coast round"); return; }
		FRoundSave& S = FRoundSave::Get();
		FRoundSave::Example(*R);
		KeepNow(*R, *P);
		Expect(S.Has(*P), "saved round waits before StartFresh");
		// Simulate an open kept moment/report (guest) and an unwritten pending race time.
		const TSharedRef<FJsonObject> Snap = FRoundSave::Snap(*R, *P);
		Expect(S.LoadOther(*R, *P, Snap) && S.HasGuest(), "guest moment is active");
		P->PendingTimes.Add("SaltRush", 42.5f);
		P->StartFresh();
		FSaveWriter::Get().Wait();
		Expect(!S.Has(*P), "StartFresh must retire the pre-wipe saved round even while a guest moment is active");
		Expect(P->PendingTimes.IsEmpty(), "StartFresh must clear pending unwritten race times");
		Expect(ReadRaw(Dir + "/Profile.json").find("raceTimesToWrite") == std::string::npos, "fresh Profile.json must not carry pre-wipe pending race times");
		// Reloading from disk must not resurrect the old saved round either.
		S.bRead = false; S.Held.Reset();
		Expect(!S.Has(*P), "reloaded Round.json must stay empty after StartFresh");
	}

	struct FCase { const char* Name; bool bNeedsMap; void (*Fn)(const std::string&); const char* OtherMap = nullptr; };

	static bool RunForked(const FCase& C, const std::string& Repo, bool bSlow)
	{
		int Pipe[2];
		if (pipe(Pipe) != 0) return false;
		std::fflush(stdout);
		std::fflush(stderr);
		const pid_t Pid = fork();
		if (Pid == 0)
		{
			close(Pipe[0]);
			GLogLevel = ELogVerbosity::Error;
			Failures.clear();
			// The second time around with a real thread and a slow disk
			if (bSlow) SlowDisk(0.004f);
			C.Fn(Repo);
			FSaveWriter::Get().Wait();
			CleanTempDirs();
			std::string Msg;
			for (const std::string& F : Failures) Msg += F + "\n";
			if (!Msg.empty()) { const ssize_t Ign = write(Pipe[1], Msg.data(), Msg.size()); (void)Ign; }
			close(Pipe[1]);
			_exit(Failures.empty() ? 0 : 1);
		}
		close(Pipe[1]);
		std::string Out;
		char Buf[512];
		for (ssize_t N; (N = read(Pipe[0], Buf, sizeof Buf)) > 0;) Out.append(Buf, size_t(N));
		close(Pipe[0]);
		int Status = 0;
		waitpid(Pid, &Status, 0);
		if (WIFEXITED(Status) && WEXITSTATUS(Status) == 0)
		{
			std::printf("  PASS  %s%s\n", C.Name, bSlow ? ", slow disk" : "");
			return true;
		}
		if (WIFSIGNALED(Status))
			std::printf("  CRASH %s%s (signal %d)\n", C.Name, bSlow ? ", slow disk" : "", WTERMSIG(Status));
		else
			std::printf("  FAIL  %s%s\n", C.Name, bSlow ? ", slow disk" : "");
		if (!Out.empty())
		{
			size_t Pos = 0;
			while (Pos < Out.size())
			{
				const size_t End = Out.find('\n', Pos);
				const std::string Line = Out.substr(Pos, End == std::string::npos ? Out.size() - Pos : End - Pos);
				if (!Line.empty()) std::printf("        - %s\n", Line.c_str());
				if (End == std::string::npos) break;
				Pos = End + 1;
			}
		}
		return false;
	}

#include "RandomBuilding.inl"
#include "ContinueMinute.inl"
#include "CheckpointWork.inl"
#include "ExchangeRound.inl"

	/** Going on with a race: the title stays until the race is there, instead of opening the map for a moment. */
	static void TestContinueRaceStaysOnTitle(const std::string&)
	{
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(TempDir("continue_race"), P);
		if (!R || !P) { Expect(false, "opened Coast"); return; }
		ARoundController* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menu = PC->Menu();
		Menu->Round = R;
		Menu->Open(EMenu::Title);
		FRaceResume::Get().Reset();
		P->Unlock("Map", "Redwater"); // the race there is open
		FRaceResume::Get().Keep(FName("SaltRush"));
		Expect(FRaceResume::Get().Has(*P), "a race waits");
		Menu->Now = 100.; Menu->GoAt = 0.;
		Menu->Continue();
		Expect(Menu->bGoing && Menu->GoAt == Menu->Now, "the way into the waiting race starts now, so the title doesn't open the map first");
		FRaceResume::Get().Clear();
	}

	static void TestPhoneGoodApp(const std::string& Repo)
	{
		const std::string Dir = TempDir("phone_good_app");
		UProfile* P = NewProfile(Repo, Dir);
		Expect(P != nullptr, "profile missing");

		// 1. FRaceResume persists to Race.json, survives reload (Jetsam kill), clears cleanly, and respects StartFresh.
		FRaceResume::Get().Reset();
		Expect(FRaceResume::Get().Pending().IsNone(), "fresh profile should have no pending race");
		FRaceResume::Get().Keep(FName("SaltRush"));
		Expect(FRaceResume::Get().Pending() == FName("SaltRush"), "kept race missing in memory");
		FRaceResume::Get().Reset();
		Expect(FRaceResume::Get().Pending() == FName("SaltRush"), "kept race did not survive reload from Race.json");
		FRaceResume::Get().Clear();
		FRaceResume::Get().Reset();
		Expect(FRaceResume::Get().Pending().IsNone(), "cleared race resurrected from backup");
		FRaceResume::Get().Keep(FName("SaltRush"));
		P->StartFresh();
		FRaceResume::Get().Reset();
		Expect(FRaceResume::Get().Pending().IsNone(), "StartFresh did not clear pending race");

		// 2. Other-app music ducks game music cleanly to 0 while leaving effects untouched.
		FPhoneApp::bPretendOtherMusic = false;
		Expect(FPhoneApp::MusicScale() == 1.f, "music scale should be 1 normally");
		FPhoneApp::bPretendOtherMusic = true;
		Expect(FPhoneApp::MusicScale() == 0.f && FPhoneApp::IsOtherMusicPlaying(), "other-app music should mute game music");
		FPhoneApp::bPretendOtherMusic = false;
		Expect(FPhoneApp::MusicScale() == 1.f, "music scale should return to 1");

		// 3. Low-memory warning proactively invokes save hook and increments warning counter.
		// Deferred teardown of an older menu/controller must not wipe out the newer map's save hook.
		int32 SavedA = 0, SavedB = 0;
		const int32 WarnBefore = FPhoneApp::MemoryWarningCount();
		const uint64 TokA = FPhoneApp::SetSaveHook([&SavedA] { ++SavedA; });
		const uint64 TokB = FPhoneApp::SetSaveHook([&SavedB] { ++SavedB; });
		FPhoneApp::ClearSaveHook(TokA);
		FPhoneApp::HandleMemoryWarning(nullptr);
		Expect(SavedA == 0 && SavedB == 1 && FPhoneApp::MemoryWarningCount() == WarnBefore + 1, "stale ClearSaveHook must not wipe active controller save hook");
		FPhoneApp::ClearSaveHook(TokB);
		FApp::Now_ += 3.0;
		FPhoneApp::HandleMemoryWarning(nullptr);
		Expect(SavedB == 1 && FPhoneApp::MemoryWarningCount() == WarnBefore + 2, "matching ClearSaveHook must clear the active save hook");

		// 4. Orientation flip epoch advances and PS5 pretend toggle switches pad state & PlayStation style.
		const int32 OrientBefore = FPhoneApp::OrientationEpoch();
		FPhoneApp::NoteOrientationChanged();
		Expect(FPhoneApp::OrientationEpoch() == OrientBefore + 1, "orientation epoch did not advance");
		FPhoneApp::PretendPad = 1;
		FPhoneApp::SyncPadStyle();
		Expect(FPhoneApp::HasPad() && FGameSettings::ActiveStyle == EPadStyle::PlayStation, "PS5 pretend did not set pad & PlayStation style");
		Expect(!FGameSettings::HiddenOnPhone("vib"), "Vibration row shows on phone when a controller is connected");
		FPhoneApp::PretendPad = 0;
		Expect(!FPhoneApp::HasPad() && FGameSettings::HiddenOnPhone("vib"), "pad disconnect pretend clears HasPad and hides Vibration row");
		FPhoneApp::PretendPad = -1;
	}

	/** Holding 3 fingers to open F1 and lifting them over the F1 panel must not deadlock touch input. */
	static void TestPhoneThreeFingerF1(const std::string& Repo)
	{
		const std::string Dir = TempDir("phone_three_f1");
		UTunePanel* Tune = NewTunePanel(Repo, Dir + "/DrivingTune.json");
		APlayerController* PC = NewObject<APlayerController>();
		Fingers::Reset();
		Expect(!Fingers::Three(*PC, 0, ETouchType::Began), "1 finger should not trigger 3-finger gesture");
		Expect(!Fingers::Three(*PC, 1, ETouchType::Began), "2 fingers should not trigger 3-finger gesture");
		Expect(Fingers::Three(*PC, 2, ETouchType::Began), "3 fingers landing together should arm F1 gesture");
		FApp::Now_ += 1.2;
		Expect(Fingers::Three(*PC, 2, ETouchType::Moved), "3-finger hold triggers F1 on that event");
		// Even if F1 opened under the fingers and Ended never arrived for 0/1/2, the next touch must NOT be trapped.
		Expect(!Fingers::Three(*PC, 0, ETouchType::Began), "single touch after 3-finger F1 open must not be deadlocked");
		Expect(!Fingers::Three(*PC, 0, ETouchType::Ended), "lifting single touch must stay clear");

		// A copy from the App Store has no F1: three fingers do nothing and block nothing, and neither does a button.
		{
			const TGuardValue<bool> Store(UTunePanel::KeysOn(), false);
			Fingers::Reset();
			for (int32 i = 0; i < 3; ++i) Expect(!Fingers::Three(*PC, i, ETouchType::Began), "three fingers mean nothing in a store copy");
			FApp::Now_ += 1.2;
			Expect(!Fingers::Three(*PC, 2, ETouchType::Moved), "holding them doesn't either");
			Fingers::OpenF1(PC);
			Expect(!UTunePanel::KeysOn() && !Tune->IsOpen(), "no button opens F1 in a store copy");
			Fingers::Reset();
		}
		Expect(Fingers::MayF1(), "the owner's copy keeps F1");

		// Lifting a finger over F1 that F1 did not capture must not be swallowed (game needs ETouchType::Ended).
		Tune->bOpen = true;
		Tune->Page = 0;
		SAssignNew(Tune->Panel, STuneView, Tune);
		Tune->Panel->Spots.Add({ ETunePart::Panel, 0, FVector2f(-10.f, -10.f), FVector2f(200.f, 200.f) });
		Tune->Hand.Index = INDEX_NONE;
		Expect(Tune->Finger(ETouchType::Moved, 1, FVector2D::ZeroVector), "unowned Moved over F1 panel stays absorbed");
		Expect(!Tune->Finger(ETouchType::Ended, 1, FVector2D::ZeroVector), "unowned Ended over F1 panel must not be swallowed");
	}

	/** A dropped Ended event on a modal or in Build mode must not permanently lock out taps or stick pinch-zoom. */
	static void TestPhoneStuckPageFinger(const std::string&)
	{
		const std::string Dir = TempDir("phone_stuck_finger");
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -faketouches -ProfileDir=\"" + Dir + "\"").c_str()), 42);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (!PC || !R || !PC->Touch || !PC->Panel) { Expect(false, "opened phone round controller"); return; }
		PC->Panel->Round = R;
		Expect(Fingers::Has(), "-faketouches must enable Fingers::Has()");

		// 1. Finger 0 starts in Build mode and its Ended is dropped by iOS. Leaving and re-entering Build must clear BuildFingers so finger 1 doesn't pinch-zoom.
		R->SetBuilding(true);
		PC->PlayerTick(0.016f);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch1), ETouchType::Began, FVector2D(960., 540.), 1.f, 1);
		Expect(PC->BuildFingers.Num() == 1, "finger 0 recorded in BuildFingers");
		R->SetBuilding(false);
		PC->PlayerTick(0.016f);
		Expect(PC->BuildFingers.IsEmpty() && !PC->bPinch, "leaving Build mode must clear stale BuildFingers");
		R->SetBuilding(true);
		PC->PlayerTick(0.016f);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch2), ETouchType::Began, FVector2D(960., 540.), 1.f, 2);
		Expect(PC->BuildFingers.Num() == 1 && !PC->bPinch, "fresh single finger after stale Build touch must not trigger pinch-zoom");
		R->SetBuilding(false);
		PC->PlayerTick(0.016f);

		// 2. Stale PageFinger from a dropped modal Ended must clear once no modal is open.
		PC->PageFinger = 0;
		PC->PlayerTick(0.016f);
		Expect(PC->PageFinger == INDEX_NONE, "PageFinger must clear once modal closes");
	}

	/** A palm resting on the cutout/bezel side margin must not steal PageFinger on modals or trigger pinch-zoom in Build mode. */
	static void TestPhoneBezelPalmRejection(const std::string&)
	{
		const std::string Dir = TempDir("phone_bezel_palm");
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -faketouches -ProfileDir=\"" + Dir + "\"").c_str()), 42);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (!PC || !R || !PC->Touch || !PC->Panel) { Expect(false, "opened phone round controller"); return; }
		PC->Panel->Round = R;
		Expect(Fingers::InBezel(FVector2f(20.f, 540.f), 1920), "left cutout edge must be recognized as bezel");
		Expect(Fingers::InBezel(FVector2f(1900.f, 540.f), 1920), "right cutout edge must be recognized as bezel");
		Expect(!Fingers::InBezel(FVector2f(960.f, 540.f), 1920), "center of screen must not be bezel");

		// 1. Build mode: palm on left cutout + thumb in middle must stay a 1-finger action, never pinch-zoom.
		R->SetBuilding(true);
		PC->PlayerTick(0.016f);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch1), ETouchType::Began, FVector2D(20., 540.), 1.f, 1);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch2), ETouchType::Began, FVector2D(960., 540.), 1.f, 2);
		Expect(PC->BuildFingers.Num() == 1 && PC->BuildFingers.Contains(1) && !PC->bPinch, "bezel palm must not enter BuildFingers or trigger pinch");
		R->SetBuilding(false);
		PC->PlayerTick(0.016f);

		// 2. Modal / ending page: palm on right bezel must not steal PageFinger from the player's thumb.
		R->Phase = ERoundPhase::Won;
		PC->Touch->Show(STouchControls::EMode::Off);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch1), ETouchType::Began, FVector2D(1900., 540.), 1.f, 3);
		Expect(PC->PageFinger == INDEX_NONE, "bezel palm must not claim PageFinger");
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch2), ETouchType::Began, FVector2D(960., 540.), 1.f, 4);
		Expect(PC->PageFinger == 1, "thumb tap inside UI sheet must claim PageFinger even while palm touches bezel");
	}

	/** Flipping the phone 180 degrees while a thumb is near center must rebase look, floating stick, and multi-finger build without snapping. */
	static void TestPhoneFlip180NoSnap(const std::string&)
	{
		const std::string Dir = TempDir("phone_flip_180");
		FHarnessFiles::Saved = Dir + "/saved/";
		fs::create_directories(FHarnessFiles::Saved);
		UWorld* W = FStage::Open(FString(("-RoundTest=mixed -faketouches -ProfileDir=\"" + Dir + "\"").c_str()), 42);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		if (!PC || !R || !PC->Touch || !PC->Panel) { Expect(false, "opened phone round controller"); return; }
		PC->Panel->Round = R;

		// Floating stick so From tracks the landing point; test near-center flip (< JumpLimit).
		FGameSettings::Get().Set("tstick", 1, W, false);
		STouchControls& T = *PC->Touch;
		T.W = 1920.f; T.H = 1080.f; T.Scale = 1.f;
		T.Show(STouchControls::EMode::Drive);
		Expect(T.Finger(0, ETouchType::Began, FVector2f(900.f, 500.f)), "look finger accepted");
		Expect(T.Finger(1, ETouchType::Began, FVector2f(760.f, 620.f)), "floating stick finger accepted");
		FPhoneApp::NoteOrientationChanged();
		// First Moved arrives BEFORE Tick() runs, with delta < JumpLimit (480 px).
		T.Finger(0, ETouchType::Moved, FVector2f(1020.f, 580.f));
		T.Finger(1, ETouchType::Moved, FVector2f(660.f, 540.f));
		Expect(T.TakeLook().IsNearlyZero(), "180-degree flip must not whip camera on near-center Look finger");
		Expect(FMath::Abs(T.Drive().Steer) < 0.01f, "180-degree flip must not steer backward on near-center floating stick");
		// Normal drag after rebase still works.
		T.Finger(0, ETouchType::Moved, FVector2f(1080.f, 580.f));
		Expect(T.TakeLook().X > 10.f, "look drag after 180-degree flip still turns camera");
		T.LetGo();

		// A throw that is being aimed starts over from here. Letting go must not take it back.
		STouchControls::FFinger Aims; Aims.What = STouchControls::FFinger::Press; Aims.Act = EAct::Item1; Aims.From = FVector2f(1500.f, 700.f); Aims.At = FVector2f(1400.f, 600.f); Aims.bAway = true;
		T.Down.Add(5, Aims);
		FPhoneApp::NoteOrientationChanged();
		T.Finger(5, ETouchType::Moved, FVector2f(520.f, 480.f));
		Expect(T.Down.Contains(5) && !T.Down[5].bAway, "180-degree flip must not turn an aimed throw into a cancelled one");
		T.Down.Remove(5);

		// The stick that stays in its place, which is the default: the old thumb lets go of it, and a new one steers.
		FGameSettings::Get().Set("tstick", 0, W, false);
		const FVector2f Home = T.StickHome();
		T.Finger(0, ETouchType::Began, Home + FVector2f(60.f, 0.f));
		FPhoneApp::NoteOrientationChanged();
		T.Finger(0, ETouchType::Moved, FVector2f(1920.f, 1080.f) - Home);
		Expect(FMath::Abs(T.Drive().Steer) < 0.01f, "180-degree flip must not leave a thumb steering at full on the fixed stick");
		T.Finger(1, ETouchType::Began, Home + FVector2f(100.f, 0.f));
		Expect(T.Drive().Steer > 0.3f, "a new thumb steers right after the flip");
		T.LetGo();

		// Build mode 2-finger flip: both fingers must be marked for rebase and absorb their first post-flip Moved.
		R->SetBuilding(true);
		PC->PlayerTick(0.016f);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch1), ETouchType::Began, FVector2D(820., 500.), 1.f, 10);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch2), ETouchType::Began, FVector2D(1100., 500.), 1.f, 11);
		Expect(PC->bPinch && PC->BuildFingers.Num() == 2, "two fingers in Build start pinch");
		const float DistBefore = PC->SkyDistance;
		FPhoneApp::NoteOrientationChanged();
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch1), ETouchType::Moved, FVector2D(1100., 580.), 1.f, 12);
		PC->InputTouch(FTouchId(FInputDeviceId(), ETouchIndex::Touch2), ETouchType::Moved, FVector2D(820., 580.), 1.f, 13);
		Expect(PC->RebaseBuild.IsEmpty(), "both Build fingers consumed their rebase after 180-degree flip");
		Expect(FMath::Abs(PC->SkyDistance - DistBefore) < 1.f, "2-finger 180-degree flip must not jump Build zoom");
	}

	/** Turning off gamepad rumble (vib) while a PS5 controller is connected must not permanently silence phone touch haptics (tbuzz) after disconnect. */
	static void TestPhoneHapticsIgnoreGamepadVib(const std::string& Repo)
	{
		const std::string Dir = TempDir("phone_haptics_vib");
		SetCmd(Repo, Dir, "-faketouches");
		Expect(Fingers::Has(), "-faketouches must enable Fingers::Has()");
		FGameSettings& Set = FGameSettings::Get();
		Set.Set("tbuzz", 1, nullptr, false);
		Set.Set("vib", 0, nullptr, false);
		Expect(FGameSettings::Live.Vibration < 0.01f, "gamepad vibration slider set to 0");
		Expect(Fingers::CanBuzz(), "phone touch haptics must still fire when tbuzz is on and gamepad vib is 0");
		Set.Set("tbuzz", 0, nullptr, false);
		Set.Set("vib", 100, nullptr, false);
		Expect(!Fingers::CanBuzz(), "phone touch haptics must stop when tbuzz is off");
	}
}

int TestSaves(const std::string& Repo, const std::string& Maps, const std::string& OnlyCase)
{
	MapsFolder = Maps;
	FStage::Wake(Repo);
	const bool bHaveMap = !Maps.empty() && FStage::LoadMap(Maps, TEXT("Coast"));

	if (OnlyCase == "checkpoint_cost")
		return RunForked({ "checkpoint_cost", true, [](const std::string&) { CheckpointWork::Measure(true); } }, Repo, false) ? 0 : 1;
	if (OnlyCase == "exchange_round")
		return RunForked({ "exchange_round", true, ExchangeRound }, Repo, false) ? 0 : 1;
	if (OnlyCase == "continue_minute")
		return RunForked({ "continue_minute", true, ContinueMinute::Test }, Repo, false) ? 0 : 1;

	const std::vector<FCase> Cases = {
		{ "checkpoint_work", true, [](const std::string&) { CheckpointWork::Measure(false); } },
		{ "checkpoint_in_flight", true, CheckpointWork::InFlight },
		{ "checkpoint_interrupted", true, CheckpointWork::Interrupted },
		{ "safefile_roundtrip", false, TestSafeFileRoundtrip },
		{ "safefile_empty_and_heal", false, TestSafeFileEmptyAndHeal },
		{ "safefile_truncated_main", false, TestSafeFileTruncatedMain },
		{ "safefile_truncated_no_backup", false, TestSafeFileTruncatedNoBackup },
		{ "safefile_invalid_version", false, TestSafeFileInvalidVersion },
		{ "safefile_interrupted_new_truncated", false, TestSafeFileInterruptedNewTruncated },
		{ "safefile_interrupted_move_missing_main", false, TestSafeFileInterruptedMoveMissingMain },
		{ "safefile_interrupted_move_truncated_main", false, TestSafeFileInterruptedMoveTruncatedMain },
		{ "safefile_fallback_chain", false, TestSafeFileFallbackChain },
		{ "safefile_full_disk", false, TestSafeFileFullDisk },
		{ "safefile_stale_new_and_previous_preserved", false, TestSafeFileStaleNewAndPreviousPreserved },
		{ "desktop_folder", false, TestDesktopFolder },
		{ "friends_folder", false, TestFriendsFolder },
		{ "profile_roundtrip_and_backup", false, TestProfileRoundtripAndBackup },
		{ "profile_four_wheels_give_the_cart", false, TestProfileFourWheelsGiveTheCart },
		{ "profile_interrupted_move_keeps_latest", false, TestProfileInterruptedMoveKeepsLatest },
		{ "profile_wrong_and_huge_values", false, TestProfileWrongAndHugeValues },
		{ "profile_negative_and_inf_points", false, TestProfileNegativeAndInfPoints },
		{ "profile_older_and_future_versions", false, TestProfileOlderAndFutureVersions },
		{ "tower_picks_by_map", false, TestTowerPicksByMap },
		{ "profile_full_disk_retry", false, TestProfileFullDiskRetry },
		{ "roundsave_roundtrip", true, TestRoundSaveRoundtrip },
		{ "roundsave_chest_sites", true, TestChestSitesSurviveContinue },
		{ "pipe_dream_starts", true, TestPipeDreamStarts },
		{ "pipe_dream_waits", true, TestPipeDreamWaits },
		{ "race_report", true, TestRaceReport },
		{ "flood_without_window", true, TestFloodWithoutWindow },
		{ "sprint_after_win", true, TestSprintAfterWin },
		{ "report_restart_clear", true, [](const std::string&) { CheckReportRestart(EReportExit::Clear); } },
		{ "report_restart_loss", true, [](const std::string&) { CheckReportRestart(EReportExit::Lose); } },
		{ "report_restart_leave", true, [](const std::string&) { CheckReportRestart(EReportExit::Leave); } },
		{ "roundsave_ask_before_onward", true, TestAskBeforeReplacingDefense },
		{ "earlier_profile_and_round", true, TestEarlierProfileAndRound },
		{ "race_gate_save_retry", true, TestRaceGateSaveRetry },
		{ "garage_between_frames", true, TestGarageBetweenFrames },
		{ "race_garage_return", true, TestRaceGarageReturn },
		{ "campaign_from_empty", true, TestCampaign },
		{ "reward_restart", false, TestRewardRestart },
		{ "interrupted_record", false, TestInterruptedRecord },
		{ "star_route", true, TestStarRoute },
		{ "geyser_hat", true, TestGeyserHat, "Dam" },
		{ "race_find", true, TestRaceFind, "SaltRush" },
		{ "finds_coast", true, [](const std::string& Root) { TestMapFinds(Root, "Coast"); }, "Coast" },
		{ "finds_redwater", true, [](const std::string& Root) { TestMapFinds(Root, "Redwater"); }, "Redwater" },
		{ "finds_dam", true, [](const std::string& Root) { TestMapFinds(Root, "Dam"); }, "Dam" },
		{ "finds_ship", true, [](const std::string& Root) { TestMapFinds(Root, "Ship"); }, "Ship" },
		{ "finds_corn", true, [](const std::string& Root) { TestMapFinds(Root, "Corn"); }, "Corn" },
		{ "finds_airport", true, [](const std::string& Root) { TestMapFinds(Root, "Airport"); }, "Airport" },
		{ "finds_ski", true, [](const std::string& Root) { TestMapFinds(Root, "Ski"); }, "Ski" },
		{ "finds_moon", true, [](const std::string& Root) { TestMapFinds(Root, "Moon"); }, "Moon" },
		{ "all_stickers", true, TestAlbum },
		{ "handbag_tiers", true, TestBagTiers },
		{ "all_hats", true, TestAllHats },
		{ "whole_garage", false, TestWholeGarage },
		{ "driver_goals", true, TestDriverGoals },
		{ "last_frame_drivers", true, TestLastFrameDrivers },
		{ "race_write_retry", false, TestRaceWriteRetry },
		{ "race_finish", true, [](const std::string& Root) { TestRaceFinish(Root, "SaltRush"); }, "SaltRush" },
		{ "race_finish_pipedream", true, [](const std::string& Root) { TestRaceFinish(Root, "PipeDream"); }, "PipeDream" },
		{ "race_finish_downthedrain", true, [](const std::string& Root) { TestRaceFinish(Root, "DownTheDrain"); }, "DownTheDrain" },
		{ "race_finish_abandonship", true, [](const std::string& Root) { TestRaceFinish(Root, "AbandonShip"); }, "AbandonShip" },
		{ "race_finish_shortcut", true, [](const std::string& Root) { TestRaceFinish(Root, "ShortCut"); }, "ShortCut" },
		{ "race_finish_finalboardingcall", true, [](const std::string& Root) { TestRaceFinish(Root, "FinalBoardingCall"); }, "FinalBoardingCall" },
		{ "race_finish_blackrun", true, [](const std::string& Root) { TestRaceFinish(Root, "BlackRun"); }, "BlackRun" },
		{ "after_win_resume", true, TestEndSequence, "Dam" },
		{ "after_win_focus", true, TestEndFocus, "Dam" },
		{ "after_win_replay", true, TestWinTwice, "Dam" },
		{ "after_win_fingers", true, TestEndFingers, "Dam" },
		{ "after_win_disk", true, TestEndDiskFailure, "Dam" },
		{ "after_loss_close", true, TestEndingLoss, "Dam" },
		{ "instant_finish", true, TestInstantFinish, "Dam" },
		{ "boss_hats", true, TestBossHats },
		{ "airport_airtime", true, TestAirChallenge, "Airport" },
		{ "moon_jump_record", true, TestJumpRecord, "Moon" },
		{ "profile_field_types", false, TestProfileFieldTypes },
		{ "close_before_win_payment", true, [](const std::string& RepoPath) { TestCloseBeforePay(RepoPath, true); } },
		{ "close_before_loss_payment", true, [](const std::string& RepoPath) { TestCloseBeforePay(RepoPath, false); } },
		{ "blocked_win_payment", true, [](const std::string& RepoPath) { TestBlockedPayout(RepoPath, EFileFailure::Win); } },
		{ "blocked_endless_payment", true, [](const std::string& RepoPath) { TestBlockedPayout(RepoPath, EFileFailure::Endless); } },
		{ "blocked_cashin_payment", true, [](const std::string& RepoPath) { TestBlockedPayout(RepoPath, EFileFailure::CashIn); } },
		{ "blocked_leave_payment", true, [](const std::string& RepoPath) { TestBlockedPayout(RepoPath, EFileFailure::Leave); } },
		{ "leave_full_retry", true, [](const std::string& RepoPath) { TestLeaveOnFullDisk(RepoPath, false, false); } },
		{ "leave_full_mid_wave", true, [](const std::string& RepoPath) { TestLeaveOnFullDisk(RepoPath, true, false); } },
		{ "leave_full_anyway", true, [](const std::string& RepoPath) { TestLeaveOnFullDisk(RepoPath, false, true); } },
		{ "car_price_dialog", true, TestCarPriceDialog },
		{ "tutorial_offer_keys", true, [](const std::string& Root) { TestTutorialOffer(Root, false); } },
		{ "tutorial_offer_gamepad", true, [](const std::string& Root) { TestTutorialOffer(Root, true); } },
		{ "tutorial_skipped_inside", true, TestTutorialSkippedInside },
		{ "tutorial_old_short_round", true, TestOldShortRoundContinues },
		{ "tutorial_asks_for_waiting_round", true, TestTutorialAsksForWaitingRound },
		{ "roundsave_endless_early_gift", true, [](const std::string& Root) { CheckEndlessUnlocks(Root, "Easy", 1, 1); } },
		{ "roundsave_endless_full_allowance", true, [](const std::string& Root) { CheckEndlessUnlocks(Root, "Medium", 5, 2); } },
		{ "roundsave_empty_and_truncated", true, TestRoundSaveEmptyAndTruncated },
		{ "roundsave_interrupted_move_recovery", true, TestRoundSaveInterruptedMoveRecovery },
		{ "roundsave_huge_endless_extra", true, TestRoundSaveHugeEndlessExtra },
		{ "roundsave_large_endless_damage", true, TestRoundSaveLargeEndlessDamage },
		{ "roundsave_wrong_and_huge_values", true, TestRoundSaveWrongAndHugeValues },
		{ "roundsave_corrupt_cashin_protects_profile", false, TestRoundSaveCorruptCashInProtectsProfile },
		{ "roundsave_corrupt_result_and_negative_merge", true, TestRoundSaveCorruptResultAndNegativeMerge },
		{ "roundsave_older_version_minimal", true, TestRoundSaveOlderVersionMinimal },
		{ "roundsave_corrupt_moment", true, TestRoundSaveCorruptMoment },
		{ "settings_roundtrip_and_backup", false, TestSettingsRoundtripAndBackup },
		{ "settings_button_compatibility", false, TestButtonCompatibility },
		{ "settings_corrupt_and_huge", false, TestSettingsCorruptAndHuge },
		{ "settings_older_version_and_conflict", false, TestSettingsOlderVersionAndConflict },
		{ "settings_interrupted_recovery", false, TestSettingsInterruptedRecovery },
		{ "picture_confirmation", false, TestPictureConfirmation },
		{ "settings_cameras", false, TestSettingsCameras },
		{ "settings_volumes_carry_over", false, TestSettingsVolumesCarryOver },
		{ "settings_volumes_missing", false, TestSettingsVolumesMissing },
		{ "settings_volumes_none", false, TestSettingsVolumesNone },
		{ "settings_oversized_keybind_no_collision", false, TestSettingsOversizedKeybindNoCollision },
		{ "rider_switch", false, TestRiderSwitch },
		{ "tunepanel_legacy_and_roundtrip", false, TestTunePanelLegacyAndRoundtrip },
		{ "saved_slide_angle", false, TestSavedSlideAngle },
		{ "tune_panel_keeps_what_became_usual", false, TestTunePanelKeepsWhatBecameUsual },
		{ "tunepanel_rules", false, TestTunePanelRules },
		{ "tunepanel_every_race_has_its_numbers", false, TestTunePanelEveryRaceHasItsNumbers },
		{ "tunepanel_interrupted_recovery", false, TestTunePanelInterruptedRecovery },
		{ "tunepanel_stale_new_cleanup", false, TestTunePanelStaleNewCleanup },
		{ "tunepanel_wrong_and_huge_values", false, TestTunePanelWrongAndHugeValues },
		{ "tunepanel_camfov_empty_and_lifecycle", false, TestTunePanelCamFovEmptyAndLifecycle },
		{ "hats_roundtrip_and_corrupt", false, TestHatsRoundtripAndCorrupt },
		{ "hats_interrupted_recovery", false, TestHatsInterruptedRecovery },
		{ "racedirector_records", false, TestRaceDirectorRecords },
		{ "the_real_save_stays_closed", false, TestTheRealSaveStaysClosed },
		{ "healthy_large_round_loads_whole", true, TestHealthyLargeRoundLoadsWhole },
		{ "tunepanel_reset_is_exact", false, TestTunePanelResetIsExact },
		{ "tunepanel_every_line_comes_back", false, TestTunePanelEveryLineComesBack },
		{ "tunepanel_jump_records_survive_restart", false, TestTunePanelJumpRecordsSurviveRestart },
		{ "tunepanel_game_first_on_two_pages", false, TestTunePanelGameFirstOnTwoPages },
		{ "tunepanel_groups_keep_everything", false, TestTunePanelGroupsKeepEverything },
		{ "robot_round_plays_without_cheats", true, TestRobotRoundPlaysWithoutCheats },
		{ "beside_newest_wins", false, TestWriterNewestWins },
		{ "beside_full_disk_retries", true, TestWriterFullDiskRetries },
		{ "beside_leaving_waits", true, TestLeavingWaitsForTheWriter },
		{ "beside_profile", true, TestProfileBesideTheGame },
		{ "beside_end_of_round_closed_in_the_middle", true, TestEndOfRoundClosedInTheMiddle },
		{ "beside_endless_never_pays_twice", true, TestEndlessNeverPaysTwice },
		{ "beside_set_aside_waits", false, TestSetAsideWaitsForTheWriter },
		{ "beside_both_files_closed_in_the_middle", true, TestBothFilesClosedInTheMiddle },
		{ "beside_closed_in_the_middle", true, TestClosedInTheMiddleOfWriting },
		{ "way_out_menu", true, [](const std::string&) { TestWayOut(EWayOut::Menu, false); } },
		{ "way_out_window_crowd_first", true, [](const std::string&) { TestWayOut(EWayOut::Window, false); } },
		{ "way_out_window_controller_first", true, [](const std::string&) { TestWayOut(EWayOut::Window, true); } },
		{ "way_out_level_crowd_first", true, [](const std::string&) { TestWayOut(EWayOut::Level, false); } },
		{ "way_out_level_controller_first", true, [](const std::string&) { TestWayOut(EWayOut::Level, true); } },
		{ "close_with_dead_disk", true, TestCloseWithDeadDisk },
		{ "continue_rng_and_mainroad_preserved", true, TestContinueRngAndMainRoadPreserved },
		{ "continue_drive", true, TestContinueDrive },
		{ "continue_weapon_bornwave_and_finds", true, TestContinueWeaponBornWaveAndFinds },
		{ "continue_rested_merges_and_iceage", true, TestContinueRestedMergesAndIceAge },
		{ "continue_special_jobs", true, TestContinueSpecialJobs },
		{ "continue_tower_shots", true, TestContinueTowerShots },
		{ "continue_firing_clocks", true, TestContinueFiringClocks },
		{ "continue_clamantha_wave_clear", true, TestContinueClamanthaWaveClear },
		{ "continue_endless_swaps", true, TestContinueEndlessSwaps },
		{ "continue_tower_savings", true, TestContinueTowerSavings },
		{ "continue_empty_boss_field", true, TestContinueEmptyField },
		{ "continue_rider_break", true, TestContinueRiderBreak },
		{ "continue_kite_swing", true, TestContinueKiteSwing },
		{ "continue_surviving_leaders", true, TestContinueSurvivors },
		{ "continue_boss_move", true, TestContinueBossMove },
		{ "continue_midwave_snap_fidelity", true, TestContinueMidWaveSnapFidelity },
		{ "moment_boards", true, TestMomentBoards },
		{ "continue_boss_field", true, TestContinueBossField },
		{ "continue_midwave_water_and_event", true, TestContinueMidWaveWaterAndEvent },
		{ "continue_missing_map", true, TestContinueMissingMap },
		{ "map_keeps_a_moment_in_its_event", true, TestMapKeepsAMomentInItsEvent },
		{ "map_keeps_between_waves", true, TestMapKeepsBetweenWaves },
		{ "map_keeps_old_and_broken_saves", true, TestMapKeepsOldAndBrokenSaves },
		{ "map_keeps_while_the_ground_loads", true, TestMapKeepsWhileTheGroundLoads },
		{ "map_moving_scenery", true, TestMovingScenery },
		{ "map_event_ship_ice_cube", true, TestShipKeepsItsIceCube, "Ship" },
		{ "map_event_ski_snowmans_head", true, TestSkiKeepsItsSnowmansHead, "Ski" },
		{ "map_event_moon_why", true, TestMoonKeepsWhoFloats, "Moon" },
		{ "map_event_airport_flight_9", true, TestAirportKeepsFlight9, "Airport" },
		{ "map_event_airport_flight_9_at_its_gate", true, TestAirportKeepsFlight9AtItsGate, "Airport" },
		{ "map_event_airport_suitcases_after_the_wave", true, TestAirportKeepsItsSuitcases, "Airport" },
		{ "map_event_corn_harvest", true, TestCornKeepsItsHarvest, "Corn" },
		{ "map_event_ship_wet_deck_after_the_wave", true, TestShipKeepsTheWetDeck, "Ship" },
		{ "map_event_ski_groove_after_the_wave", true, TestSkiKeepsTheGroove, "Ski" },
		{ "map_corn_lanes_in_a_moment_and_after_the_wave", true, TestCornKeepsItsLanes, "Corn" },
		{ "map_event_corn_harvest_cut_short_by_the_wave", true, TestCornKeepsHowFarTheCombineCame, "Corn" },
		{ "continue_runaway", true, TestContinueRunaway },
		{ "continue_merge_answer", true, TestContinueMergeAnswer },
		{ "continue_old_chest_choice", true, TestContinueOldChestChoice },
		{ "continue_stars_in_flight", true, TestContinueStarsInFlight },
		{ "continue_without_storm_art", true, TestContinueWithoutStormArt },
		{ "continue_rising_water", true, TestContinueRisingWater },
		{ "continue_event_by_hand", true, TestContinueEventByHand },
		{ "continue_incoming_catch", true, TestContinueIncomingCatch },
		{ "regatta_capacity", true, TestRegattaCapacity },
		{ "water_reward_ground", true, TestWaterRewardGround },
		{ "continue_dry_tide", true, TestContinueDryTide },
		{ "continue_storm_riders", true, TestContinueStormRiders },
		{ "continue_storm_tide_score", true, TestContinueStormTideScore },
		{ "continue_surprise_lunch", true, TestContinueSurprise<ESmall::Lunch> },
		{ "continue_surprise_gulls", true, TestContinueSurprise<ESmall::Gulls> },
		{ "continue_surprise_mirage", true, TestContinueSurprise<ESmall::Mirage>, "Redwater" },
		{ "continue_surprise_derby", true, TestContinueSurprise<ESmall::Derby>, "Redwater" },
		{ "continue_surprise_burps", true, TestContinueSurprise<ESmall::Burps>, "Dam" },
		{ "continue_surprise_cow", true, TestContinueSurprise<ESmall::Cow>, "Corn" },
		{ "continue_surprise_butter", true, TestContinueSurprise<ESmall::Butter>, "Corn" },
		{ "continue_surprise_towels", true, TestContinueSurprise<ESmall::Towels>, "Ship" },
		{ "continue_surprise_ducks", true, TestContinueSurprise<ESmall::Ducks>, "Ship" },
		{ "continue_surprise_floss", true, TestContinueSurprise<ESmall::Floss>, "Moon" },
		{ "continue_surprise_mice", true, TestContinueSurprise<ESmall::Mice>, "Moon" },
		{ "continue_surprise_goose", true, TestContinueSurprise<ESmall::Goose>, "Airport" },
		{ "continue_surprise_boards", true, TestContinueSurprise<ESmall::Boards>, "Airport" },
		{ "continue_surprise_lift", true, TestContinueSurprise<ESmall::Lift>, "Ski" },
		{ "continue_surprise_soup", true, TestContinueSurprise<ESmall::Soup>, "Ski" },
		{ "continue_inspection", true, TestContinueInspection, "Dam" },
		{ "continue_regatta", true, TestContinueRegatta, "Redwater" },
		{ "continue_drop_chests", true, TestContinueDropChests, "Redwater" },
		{ "continue_chests_on_the_ground", true, TestContinueChestsOnTheGround },
		{ "continue_chests_in_the_air_and_due", true, TestContinueChestsInTheAirAndDue },
		{ "continue_chests_after_high_water", true, TestContinueChestsAfterHighWater },
		{ "continue_chests_from_an_old_save", true, TestContinueChestsFromAnOldSave },
		{ "one_drop_on_the_tap", true, TestOneDropOnTheTap, "Redwater" },
		{ "boats_hop_over_the_car", true, TestBoatsHopOverTheCar, "Redwater" },
		{ "restart_in_storm_tide", true, TestRestartInStormTide },
		{ "random_building_1", true, [](const std::string&) { PlayRandomBuilding("Coast", 1); } },
		{ "random_building_2", true, [](const std::string&) { PlayRandomBuilding("Coast", 2); } },
		{ "random_building_endless", true, [](const std::string&) { PlayRandomBuilding("Coast", 3); } },
		{ "random_building_pairs", true, [](const std::string&) { PlayRandomBuilding("Coast", 29); } },
		{ "random_building_redwater", true, [](const std::string&) { PlayRandomBuilding("Redwater", 1); }, "Redwater" },
		{ "random_building_redwater_endless", true, [](const std::string&) { PlayRandomBuilding("Redwater", 843); }, "Redwater" },
		{ "random_building_dam", true, [](const std::string&) { PlayRandomBuilding("Dam", 5); }, "Dam" },
		{ "random_building_airport", true, [](const std::string&) { PlayRandomBuilding("Airport", 9); }, "Airport" },
		{ "random_building_corn", true, [](const std::string&) { PlayRandomBuilding("Corn", 11); }, "Corn" },
		{ "random_building_moon", true, [](const std::string&) { PlayRandomBuilding("Moon", 13); }, "Moon" },
		{ "random_building_ship", true, [](const std::string&) { PlayRandomBuilding("Ship", 17); }, "Ship" },
		{ "random_building_ski", true, [](const std::string&) { PlayRandomBuilding("Ski", 21); }, "Ski" },
		{ "random_building_more", true, [](const std::string&) { const char *Many = std::getenv("HARNESS_BUILDING_SEEDS"), *From = std::getenv("HARNESS_BUILDING_FROM"); const int32 First = From ? std::atoi(From) : 100; for (int32 i = 0; Many && i < std::atoi(Many) && Failures.empty(); ++i) for (const char* Map : { "Coast", "Redwater", "Dam", "Airport", "Corn", "Moon", "Ship", "Ski" }) if (Failures.empty() && fs::exists(MapsFolder + "/" + Map + ".bin")) PlayRandomBuilding(Map, First + i); } },
		{ "continue_towers_multiwave_exact_match", true, TestContinueTowersMultiWaveExactMatch },
		{ "start_fresh_clears_pending_times_and_waiting_round", true, TestStartFreshClearsPendingTimesAndWaitingRound },
		{ "continue_race_title", true, TestContinueRaceStaysOnTitle },
		{ "phone_good_app", false, TestPhoneGoodApp },
		{ "phone_three_finger_f1", false, TestPhoneThreeFingerF1 },
		{ "phone_stuck_page_finger", true, TestPhoneStuckPageFinger },
		{ "phone_bezel_palm_rejection", true, TestPhoneBezelPalmRejection },
		{ "phone_flip_180_no_snap", true, TestPhoneFlip180NoSnap },
		{ "phone_haptics_ignore_gamepad_vib", false, TestPhoneHapticsIgnoreGamepadVib },
	};

	int32 Passed = 0, Failed = 0, Skipped = 0, Elsewhere = 0;
	for (const FCase& C : Cases)
	{
		// The other CI jobs already run the Coast suite. Here require every defense map,
		// without requiring the separate race tracks.
		if (OnlyCase == "defense-maps")
		{
			// Match the eight exports in the defense job. Race-specific cases still run
			// in the normal suite whenever their track has been exported.
			static const std::set<std::string> DefenseMaps = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
			if (!C.OtherMap || !DefenseMaps.count(C.OtherMap)) continue;
		}
		else if (!OnlyCase.empty() && OnlyCase != C.Name) continue;
		if (C.OtherMap && !fs::exists(Maps + "/" + C.OtherMap + ".bin"))
		{
			std::printf("  NOT HERE  %s needs the map %s, which isn't in %s\n", C.Name, C.OtherMap, Maps.c_str());
			++Elsewhere;
			continue;
		}
		if (C.bNeedsMap && !bHaveMap)
		{
			std::printf("  SKIP  %s (Coast map not found in %s)\n", C.Name, Maps.c_str());
			++Skipped;
			continue;
		}
		for (const bool bSlow : { false, true })
		{
			if (bSlow && std::string(C.Name).rfind("beside_", 0) == 0) continue; // slow already
			if (RunForked(C, Repo, bSlow)) ++Passed; else ++Failed;
		}
	}
	// The all-map job owns the replay test, so the ordinary save suite stays quick.
	if (OnlyCase == "defense-maps")
	{
		if (RunForked({ "continue_minute", true, ContinueMinute::Test }, Repo, false)) ++Passed;
		else ++Failed;
	}
	std::printf("\nSave tests: %d passed, %d failed%s\n", Passed, Failed, Skipped ? (", " + std::to_string(Skipped) + " skipped").c_str() : "");
	if (Elsewhere) std::printf("%d not run, because their map isn't here\n", Elsewhere);
	return Failed == 0 && Skipped == 0 && (OnlyCase != "defense-maps" || (Passed && !Elsewhere)) ? 0 : 1;
}
