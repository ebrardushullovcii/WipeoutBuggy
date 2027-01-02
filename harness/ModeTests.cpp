// Goes from one way to play into another in one process, like somebody who never closes the game: play modes <repo> <maps> [round | race | statics | tide | trip | files | curtain]
// A round and a race have to play the very same after Road Trip and Tower Defense as before them, and nothing that belongs to the whole game may still be changed.
#include <iterator>
#include <fstream>
#include <filesystem>
#include "Stage.h"
#include "GiftShow.h"
#include "PassportGifts.h"
#include "RoundOfWeek.h"
#include "Passport.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Checksum.h"
#include "Crowd.h"
#include "GameModes.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundTest.h"
#include "Profile.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideWorld.h"
#include "TowerActor.h"
#include "TripBook.h"
#include "TripBot.h"
#include <cstdio>
#include <cstring>
#include <cxxabi.h>
#include <map>
#include <set>
#include <string>
#include <unistd.h>
#include <vector>

void CloseLevel();
std::string HashRaceWorld(UWorld* W);
TSharedRef<SWidget> TripScreen(ATripHud* Hud);

namespace
{
	std::string Repo, Maps;
	int Failed = 0;
	/** More for every command line, for example where the saves go. Without a folder of their own nothing is written. */
	FString Always;
	void Say(bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); }

	UWorld* Go(const TCHAR* Map, const FString& Switches, uint64 Seed)
	{
		CloseLevel();
		if (!FStage::LoadMap(Maps, Map)) return nullptr;
		return FStage::Open(Switches + Always, Seed);
	}

	/** The robot plays so many seconds of a round. What comes back is different as soon as anything in it went another way. */
	std::string Round(double Seconds, int Wave = 6)
	{
		UWorld* W = Go(TEXT("Coast"), TEXT("-RoundTest=mixed -Waves=Normal -Seed=5 -Difficulty=Medium"), 5);
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; ARoundGame* R = C ? C->GetRound() : nullptr;
		ABuggyPawn* Car = W ? Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0)) : nullptr;
		if (!R || !Car) return "no round";
		for (TActorIterator<ARoundTest> It(W); It; ++It) It->Destroy();
		FRoundSetup Setup; Setup.Map = "Coast"; Setup.Difficulty = "Medium"; Setup.Car = "Buggy"; Setup.Driver = "NanaNitro"; Setup.Towers = { "WaterCannon", "LightningTower", "Freezer", "Lighthouse" };
		R->RoundSeed = 5; R->UseSetup(Setup); R->Restart();
		ARoundTest* Bot = W->SpawnActor<ARoundTest>(); Bot->bGuest = true; Bot->Begin(TEXT("mixed")); Bot->Round = R; Bot->Car = Car; Bot->Index = 0; Bot->StartRound();
		R->Xp += 600; for (const TCHAR* N : { TEXT("SharkPack"), TEXT("BeachBall"), TEXT("FireTrail"), TEXT("InflatableFlamingo") }) { R->Arms()->Load.Give(FName(N), 3); R->Arms()->Welcome(FName(N)); }
		R->Arms()->Refresh();
		FStateHash H;
		for (double T = 0; T < Seconds && !FStage::bQuit && !R->IsOver(); T += 1. / 60.)
		{
			W->Step(1.f / 60.f);
			if (R->Loot()->IsPicking()) R->Loot()->Take(0);
			if (int(T * 60) % 30) continue;
			H.Add(R->News.RoundSeconds); H.Add(R->Xp); H.Add(R->CarHealth()); H.Add(R->TankHealth); H.Add(R->News.Kills); H.Add(Car->GetActorLocation());
			for (const FSurfer& S : R->Crowd()->Surfers) { H.Add(S.Id); H.Add(S.Pos); H.Add(S.Health); }
			for (const ATowerActor* X : R->AllTowers()) if (X) { H.Add(X->Health); H.Add(X->Earned); }
			H.Add(R->Dice.GetCurrentSeed()); H.Add(RandomState_());
		}
		return ToUtf8(*H.Hex()) + " wave " + std::to_string(R->Wave()) + ", " + std::to_string(R->News.Kills) + " beaten";
	}

	std::string Race(double Seconds)
	{
		UWorld* W = Go(TEXT("PipeDream"), TEXT("-RaceTest=1 -RacePlayer=average -RaceSeed=5 -RaceTag=modes"), 5);
		if (!W) return "no race";
		FStateHash H;
		for (double T = 0; T < Seconds && !FStage::bQuit; T += 1. / 60.) { W->Step(1.f / 60.f); if (int(T * 60) % 30 == 0) { const std::string X = HashRaceWorld(W); H.Bytes(X.data(), X.size()); } }
		return ToUtf8(*H.Hex());
	}

	bool Trip(double Seconds)
	{
		UWorld* W = Go(TEXT("Blank"), TEXT("-TripSeed=3"), 3); ARoadTrip* T = W ? ARoadTrip::In(W) : nullptr;
		if (!T) return false;
		FTripBot Bot; Bot.Who = "good";
		for (double S = 0; S < Seconds && !T->IsOver(); S += 1. / 60.) { T->HealCar(T->CarMax()); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f); }
		return T->News.Kills > 50;
	}

	/** A game on the real island with every kind of tower that fits, and somebody at the wheel for the second half. */
	bool Defense(double Seconds, int Island = 0)
	{
		UWorld* W = Go(TEXT("Tide"), TEXT(""), 3); ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		SMenuScreens* M = C ? C->Menu() : nullptr;
		const FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
		const auto Step = [&] { W->Step(1.f / 30.f); if (M) { M->Tick(Geo, FApp::Now_, 1.f / 30.f); FSlateWindowElementList List; M->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true); } };
		for (int i = 0; i < 30; ++i) Step();
		FTideBoard* B = FTideBoard::Live;
		if (!M || !B || !B->bSetup || M->Current() != EMenu::Defense || !FTideBoard::Eye) return false;
		B->Begin(Island, 0); B->bAuto = true; B->Game.Coins = 30000;
		for (int Type = 0; Type < Tide::Kinds; ++Type)
			for (bool bStood = false; const float Y : { 300.f, 420.f, 540.f, 660.f, 780.f }) { for (float X = 200; X < 1400 && !bStood; X += 90) { const size_t Was = B->Game.Towers.size(); B->Pick(Type); B->Cursor = { X, Y }; B->Place(*M); bStood = B->Game.Towers.size() > Was; } if (bStood) break; }
		const int Built = B->Game.Built();
		B->Launch(*M);
		for (double S = 0; S < Seconds && !B->Game.Finished(); S += 1. / 30.) { if (S > Seconds * .5 && !B->bWheel && B->Game.State == Tide::Phase::Running) B->AtWheel(*M, true); Step(); }
		ATideCrew* Crew = nullptr; for (TActorIterator<ATideCrew> It(W); It; ++It) Crew = *It;
		std::printf("      tower defense: %d towers, wave %d, %d beaten\n", Built, B->Game.Wave, B->Game.Popped);
		return Built >= 10 && B->Game.Popped > 10 && Crew && Crew->Stage();
	}

	// ---------------------------------------------------------------- everything that belongs to the whole game

	struct FStatic { std::string Name; const unsigned char* At; size_t Size; };

	/** All variables of the program itself, from its own list of names. */
	const std::vector<FStatic>& Statics()
	{
		static std::vector<FStatic> All;
		if (All.size()) return All;
		char Exe[4096] = {}; if (readlink("/proc/self/exe", Exe, sizeof Exe - 1) < 1) return All;
		FILE* F = popen(("nm -S --defined-only '" + std::string(Exe) + "'").c_str(), "r"); if (!F) return All;
		struct FRow { unsigned long long At, Size; std::string Name; }; std::vector<FRow> Rows; unsigned long long Anchor = 0;
		char Line[16384];
		while (std::fgets(Line, sizeof Line, F))
		{
			unsigned long long At, Size; char Kind, Name[16000];
			if (std::sscanf(Line, "%llx %llx %c %15999s", &At, &Size, &Kind, Name) != 4 || !std::strchr("bBdDuV", Kind)) continue;
			if (!std::strcmp(Name, "_ZN6FStage5WorldE")) Anchor = At;
			if (!std::strncmp(Name, "_ZTV", 4) || !std::strncmp(Name, "_ZTI", 4) || !std::strncmp(Name, "_ZTS", 4) || !std::strncmp(Name, "_ZGV", 4)) continue;
			Rows.push_back({ At, Size, Name });
		}
		pclose(F);
		const long long Base = (long long)(&FStage::World) - (long long)Anchor;
		for (const FRow& R : Rows)
		{
			int Bad = 0; char* Plain = abi::__cxa_demangle(R.Name.c_str(), nullptr, nullptr, &Bad);
			All.push_back({ Plain ? Plain : R.Name, (const unsigned char*)(R.At + Base), size_t(R.Size) }); std::free(Plain);
		}
		return All;
	}

	/** Every file the game has written, by name. */
	std::map<std::string, std::string> Files()
	{
		std::map<std::string, std::string> Out;
		for (const auto& E : std::filesystem::recursive_directory_iterator(FHarnessFiles::Saved))
			if (E.is_regular_file()) { std::ifstream In(E.path(), std::ios::binary); Out[std::filesystem::relative(E.path(), FHarnessFiles::Saved).string()] = std::string(std::istreambuf_iterator<char>(In), {}); }
		return Out;
	}

	using FShot = std::vector<std::string>;
	FShot Shot() { FShot S; for (const FStatic& X : Statics()) S.emplace_back(X.Size <= 4096 ? std::string((const char*)X.At, X.Size) : std::string()); return S; }

	std::string Shown(const std::string& V)
	{
		char Out[160] = {};
		if (V.size() == 1) std::snprintf(Out, sizeof Out, "%d", int((signed char)V[0]));
		else if (V.size() == 4) { float F; int I; std::memcpy(&F, V.data(), 4); std::memcpy(&I, V.data(), 4); std::snprintf(Out, sizeof Out, "%g or %d", F, I); }
		else if (V.size() == 8) { double D; long long I; std::memcpy(&D, V.data(), 8); std::memcpy(&I, V.data(), 8); std::snprintf(Out, sizeof Out, "%g or %llx", D, I); }
		else std::snprintf(Out, sizeof Out, "%zu bytes", V.size());
		return Out;
	}

	/** Where in a bigger one the changed bytes are. */
	std::string Where(const std::string& A, const std::string& B)
	{
		std::string Out; if (A.size() <= 8 || A.size() > 200) return Out;
		for (size_t i = 0; i < A.size(); ++i) if (A[i] != B[i]) Out += (Out.empty() ? " at " : " ") + std::to_string(i);
		return Out;
	}

	/** What a mode leaves changed although a round and a race don't touch it. */
	void Left(const char* Who, TFunctionRef<bool()> Mode, const std::set<std::string>& Fine)
	{
		Round(5); const FShot A = Shot(); Round(5); const FShot B = Shot();
		if (!Mode()) { Say(false, std::string(Who) + " plays"); return; }
		CloseLevel(); const FShot After = Shot(); Round(5); const FShot D = Shot();
		int Count = 0;
		for (size_t i = 0; i < A.size(); ++i)
		{
			const std::string& Name = Statics()[i].Name;
			if (A[i] != B[i] || B[i] == After[i]) continue;
			bool bFine = Name.find("Tide") != std::string::npos || Name.find("Trip") != std::string::npos;
			for (const std::string& F : Fine) bFine |= Name.find(F) != std::string::npos;
			if (bFine) continue;
			++Count; std::printf("      %s left %s: %s, was %s%s\n", Who, Name.c_str(), Shown(After[i]).c_str(), (Shown(B[i]) + Where(After[i], B[i])).c_str(), D[i] == B[i] ? " (a round puts it back)" : "");
		}
		std::printf("      %s left %d changed. Caches and things the next level sets itself are fine, settings of the whole game are not\n", Who, Count);
	}

	/** -Settle says that somebody plays. Then a trip waits behind its loading screen, and nothing moves and no key counts until it goes. */
	void Curtain()
	{
		UWorld* W = Go(TEXT("Blank"), TEXT("-TripSeed=1 -Settle"), 1); ARoadTrip* T = W ? ARoadTrip::In(W) : nullptr; ABuggyPawn* Car = T ? T->Car() : nullptr;
		if (!Car) { Say(false, "a trip opens"); return; }
		APlayerController* C = W->GetFirstPlayerController(); ATripHud* Hud = W->SpawnActor<ATripHud>(); Hud->SetOwner(C);
		const TSharedRef<SWidget> Screen = TripScreen(Hud); const FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
		const auto Step = [&] { W->Step(1.f / 60.f); FSlateWindowElementList List; Screen->Tick(Geo, FApp::Now_, 1.f / 60.f); Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true); };
		Step(); Say(T->bSettling, "a trip starts behind its loading screen");
		const float Clock = T->News.RoundSeconds; const FVector At = Car->GetActorLocation();
		C->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.f));
		C->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Escape, IE_Pressed, 1.f));
		for (int i = 0; i < 10; ++i) Step();
		Say(T->bSettling && T->News.RoundSeconds == Clock && FVector::Dist2D(At, Car->GetActorLocation()) < 50. && !T->Pages.WantsMouse(*T), "nothing moves and no key counts behind it");
		const double Until = FPlatformTime::Seconds() + 8.;
		while (T->bSettling && FPlatformTime::Seconds() < Until) { Step(); usleep(4000); }
		Say(!T->bSettling, "it goes by itself");
		for (int i = 0; i < 60; ++i) Step();
		Say(T->News.RoundSeconds > Clock + .5f, "and then the trip runs");
	}
}

int TestModes(const std::string& InRepo, const std::string& InMaps, const std::string& Only)
{
	Repo = InRepo; Maps = InMaps;
	const auto Runs = [&Only](const char* N) { return Only.empty() || Only == N; };
	FHarnessFiles::Saved = "/tmp/modes/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo);
	FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
	if (Only == "curtain") { Curtain(); std::printf("%d failed\n", Failed); return Failed ? 1 : 0; } // on its own, because only the first level of a run can say that somebody plays
	if (Runs("tide")) Say(Defense(40), "tower defense plays in its own level, with its towers, crowd and car");
	if (Runs("trip")) Say(Trip(60), "a road trip plays");
	if (Runs("passport"))
	{
		// The passport finds out by itself what is being played.
		const auto Sees = [](const char* Mode) { for (int i = 0; i < 3; ++i) Passport::Watch(FStage::World, .5f); Say(Passport::Running() == FName(Mode), std::string("the passport sees ") + Mode + ", got " + std::string(TCHAR_TO_UTF8(*Passport::Running().ToString()))); };
		Round(8); Sees("Wipeout");
		Trip(8); Sees("Survival");
		Defense(20); Sees("TowerDefense");
		Always = TEXT(" -RaceTrip"); Race(12); Sees("Races"); Always.Reset();
		CloseLevel(); Passport::Watch(nullptr, .5f); Passport::Watch(nullptr, .5f); Passport::Watch(nullptr, .5f);
		Say(Passport::Running().IsNone(), "and nothing once it's over");
	}
	if (Runs("gifts"))
	{
		// Every figure, horn and show from the passport in every mode. They only look and sound: a round plays the same with and without them.
		const std::string Plain = Round(40);
		PassportGifts::Try[int32(EGift::Roof)] = "Duck"; PassportGifts::Try[int32(EGift::Horn)] = "HornGoose";
		const std::string With = Round(40);
		Say(Plain == With, "a round plays the same with somebody on the roof: " + Plain + " and " + With);
		const auto All = [](const char* Mode)
		{
			UWorld* W = FStage::World; AGiftShow* Show = AGiftShow::Make(W); ABuggyPawn* Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(W, 0));
			int Shows = 0, Ends = 0, Roofs = 0, Horns = 0;
			for (const FPassportGift& G : PassportGifts::All())
			{
				PassportGifts::Try[int32(G.Kind)] = G.Name;
				if (G.Kind == EGift::Show)
				{
					if (Car) Show->Celebrate(); else Show->Celebrate(FVector(0, 0, 500), 0.f, 3.f);
					Shows += Show->IsCelebrating();
					for (int i = 0; i < 60 * 12 && Show->IsCelebrating(); ++i) W->Step(1.f / 60.f);
					Ends += !Show->IsCelebrating();
				}
				else if (G.Kind != EGift::Title) { Horns += G.Kind == EGift::Horn && AGiftShow::Honk(W); for (int i = 0; i < 40; ++i) W->Step(1.f / 60.f); Roofs += G.Kind == EGift::Roof; }
			}
			Say(Shows == 8 && Ends == 8 && Roofs == 20 && Horns == 12, std::string(Mode) + ": 20 figures, 12 horns and 8 shows play, got " + std::to_string(Roofs) + ", " + std::to_string(Horns) + ", " + std::to_string(Shows) + " and " + std::to_string(Ends) + " ended");
		};
		Round(4); All("Wipeout");
		Trip(4); All("Survival");
		Defense(6); All("Tower Defense");
		Race(6); All("Races");
		for (FName& N : PassportGifts::Try) N = NAME_None;
	}
	if (Runs("week"))
	{
		Round(1);
		ARoundGame* R = Cast<ARoundController>(FStage::World->GetFirstPlayerController())->GetRound(); R->bQuiet = false;
		const FMenuPick P = RoundOfWeek::Pick();
		FRoundSetup S; S.Map = P.Map; S.Difficulty = P.Difficulty; S.Car = P.Car; S.Driver = P.Driver; S.Towers = P.Towers;
		R->UseSetup(S); Say(RoundOfWeek::Is(*R), "the week's round is known when it's played");
		S.Levels.Add("Engine", 2); R->UseSetup(S); Say(!RoundOfWeek::Is(*R), "and with an upgrade it isn't that round");
		S.Levels.Reset(); S.Car = S.Car == "Buggy" ? FName("SnowCat") : FName("Buggy"); R->UseSetup(S); Say(!RoundOfWeek::Is(*R), "nor in another car");
		S.Car = P.Car; R->UseSetup(S);
		FRoundResult Lost; Lost.Cleared = 12; RoundOfWeek::Ended(*R, Lost);
		Say(!RoundOfWeek::Done() && RoundOfWeek::BestWave() == 12, "a lost one keeps how far it got");
		FRoundResult Won; Won.bWon = true; Won.Cleared = 30; RoundOfWeek::Ended(*R, Won); RoundOfWeek::Ended(*R, Won);
		Say(RoundOfWeek::Done() && RoundOfWeek::Won() == 1 && Passport::DidToday(), "a won one counts once, and for today");
		const int32 Last = RoundOfWeek::Week() - 1; const FMenuPick Q = RoundOfWeek::Pick(Last);
		S.Map = Q.Map; S.Difficulty = Q.Difficulty; S.Car = Q.Car; S.Driver = Q.Driver; S.Towers = Q.Towers; R->UseSetup(S);
		Say(RoundOfWeek::WeekOf(*R) == Last, "last week's still counts when it's finished after midnight");
		RoundOfWeek::Ended(*R, Won); Say(RoundOfWeek::Won() == 1, "but not once this week's is won");
	}
	if (Runs("round"))
	{
		const std::string Before = Round(75), Again = Round(75);
		Say(Before == Again, "a round plays the same twice: " + Before + (Before == Again ? "" : " and then " + Again));
		Trip(100); const std::string AfterTrip = Round(75);
		Say(AfterTrip == Again, "and the same after a road trip: " + AfterTrip);
		Defense(40); const std::string AfterTide = Round(75);
		Say(AfterTide == Again, "and the same after tower defense: " + AfterTide);
	}
	if (Runs("race"))
	{
		const std::string Before = Race(45), Again = Race(45);
		Say(Before == Again && Before.size() > 10, "a race goes the same twice: " + Before);
		Trip(100); const std::string AfterTrip = Race(45); Say(AfterTrip == Again, "and the same after a road trip: " + AfterTrip);
		Defense(40); const std::string AfterTide = Race(45); Say(AfterTide == Again, "and the same after tower defense: " + AfterTide);
	}
	if (Runs("files"))
	{
		// Points, stars and a round somebody has left in the middle belong to the main game.
		std::filesystem::create_directories(FHarnessFiles::Saved);
		Always = FString((" -ProfileDir=\"" + FHarnessFiles::Saved + "player\"").c_str());
		Round(40);
		for (TActorIterator<ARoundGame> It(FStage::World); It; ++It) if (UProfile* P = UProfile::Get(FStage::World)) { P->Keep(); FRoundSave::Get().Keep(**It, *P); FRoundSave::Get().Finish(); break; }
		CloseLevel(); const auto Before = Files();
		Trip(60); CloseLevel(); Defense(40); CloseLevel(); FRoundSave::Get().Finish();
		std::string Changed, Own;
		for (const auto& [Name, Text] : Files())
		{
			const auto Was = Before.find(Name);
			if (Was != Before.end() && Was->second == Text) continue;
			if (Name.find(".previous") != std::string::npos || Name.find(".older-") != std::string::npos || Name.rfind("player/Runs/", 0) == 0) continue; // copies of the same, and the log of the round that was left
			const bool bOwn = Name.find("Trip") != std::string::npos || Name.find("Tide") != std::string::npos || Name.rfind("player/Trophies", 0) == 0; // achievements and the passport belong to all modes
			(bOwn ? Own : Changed) += " " + Name;
		}
		std::string Kept; for (const auto& [Name, Text] : Before) Kept += " " + Name + " (" + std::to_string(Text.size()) + ")";
		std::printf("      the main game has:%s\n      the modes wrote:%s\n", Kept.c_str(), Own.c_str());
		Say(!Before.empty() && Changed.empty(), "both modes leave every file of the main game alone" + (Changed.empty() ? "" : ", but not" + Changed));
		Say(Own.find(".broken") == std::string::npos, "and can read back what they wrote while they play");
		for (const TCHAR* Name : { TEXT("RoadTripBook"), TEXT("Tide"), TEXT("TideGame"), TEXT("RoadTripGoing") })
		{
			FSafeFile File(Name, false); FSafeFile::EFound Found; File.Load(Found);
			Say(Found == FSafeFile::EFound::Good, ToUtf8(Name) + " is a good file for the next start");
		}
	}
	if (Runs("statics"))
	{
		Left("a road trip", [] { return Trip(100); }, {});
		Left("tower defense", [] { return Defense(40); }, {});
	}
	CloseLevel();
	std::printf("%d failed\n", Failed);
	return Failed ? 1 : 0;
}
