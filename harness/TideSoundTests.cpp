// What Tower Defense sounds like, without speakers.
// play tidesound <repo>                                     every sound exists, and what the player has to know is heard
// play tidetape <repo> <out file> [island] [level] [seed] [speed] [first wave] [last wave]
//                                                           a bot plays, and every sound, loop and piece of music is written down. harness/sound_mix.py makes a WAV of it and measures it
#include "Stage.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"
#include "MenuScreens.h"
#include "MapMusic.h"
#include "ModeMusic.h"
#include "SoundBoard.h"
#include "TideBoard.h"
#include "TideSound.h"
#include "TunePanel.h"
#include "TideCareer.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include "TideMoreIslands.h"
#include <algorithm>
#include <atomic>
#include <cassert>
#include <deque>
#include <random>
#include <thread>
#include <cstdio>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <unistd.h>
#define main TidePlayMain
#define Check TidePlayCheck
#define Cast Tide::Cast // Unreal has one too
#include "tide/play.cpp"
#undef main
#undef Check
#undef Cast

extern bool bSoundsThere_;

namespace
{
	/** The board, its menus and the island's ears, as ATideWorld puts them together. */
	struct FQuietIsland
	{
		UWorld* W = nullptr;
		TSharedPtr<SMenuScreens> Menus;
		FTideBoard* B = nullptr;
		USoundBoard* Ears = nullptr;
		struct FNote { double At; std::string File; float Volume, Pitch; };
		std::vector<FNote> Notes;
		double Now = 0;

		explicit FQuietIsland(const std::string& Repo)
		{
			FHarnessFiles::Saved = "/tmp/tidesound/" + std::to_string(getpid()) + "/";
			bSoundsThere_ = true;
			FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
			W = FStage::Open(TEXT("-TripSeed=3"), 3);
			Menus = MakeShared<SMenuScreens>(); Menus->Page = EMenu::Defense;
			Menus->Defense = MakeShared<FTideBoard>(); B = Menus->Defense.Get(); FTideBoard::Live = B;
			// The table lies with the sounds. In the game an import script copies it.
			{ std::ifstream In(Repo + "/art/sound/sounds.csv"); std::stringstream All; All << In.rdbuf(); FHarnessFiles::Put(FHarnessFiles::Project + "Content/Data/sounds.csv", All.str()); }
			Ears = NewObject<USoundBoard>(W); Ears->AddToRoot();
			Ears->OpenFor(W->GetWorldSettings(), FTideSound::Used()); FTideSound::Ears = Ears;
			USoundBoard::Heard = [this](const FString& File, const FVector*, float Volume, float Pitch) { Notes.push_back({ Now, TCHAR_TO_UTF8(*File), Volume, Pitch }); };
		}
		~FQuietIsland() { USoundBoard::Heard = nullptr; FTideSound::Ears = nullptr; }
		void Step(float Dt) { Now += Dt; FApp::Now_ += Dt; Menus->Now = FApp::Now_; B->Update(*Menus, Dt); }
		void Run(float Seconds) { for (float T = 0; T < Seconds; T += 1 / 60.f) Step(1 / 60.f); }
		int Count(const char* Family, size_t From = 0) const { int N = 0; for (size_t I = From; I < Notes.size(); ++I) N += Notes[I].File.rfind(Family, 0) == 0; return N; }
		float Loop(const TCHAR* Name) const { const auto* S = Ears->All.Find(Name); return S ? S->Level : -1.f; }
	};
	int Wrong = 0;
	void Expect(bool bRight, const std::string& What) { if (!bRight) { ++Wrong; std::printf("WRONG: %s\n", What.c_str()); } }
}

int TestTideSound(const std::string& Repo)
{
	FQuietIsland Q(Repo);
	FTideBoard& B = *Q.B; SMenuScreens& M = *Q.Menus;
	// Every name is in the table, with as many versions as this file says: the browser picks one by that number.
	int Names = 0;
	FTideSound::Each([&](const FString& Name, int32 Versions)
	{
		++Names;
		const auto* S = Q.Ears->All.Find(*Name);
		Expect(S != nullptr, std::string("no sound called ") + TCHAR_TO_UTF8(*Name));
		if (S && Versions) Expect(S->Files.Num() == Versions, std::string(TCHAR_TO_UTF8(*Name)) + " has " + std::to_string(S->Files.Num()) + " versions, not " + std::to_string(Versions));
	});
	// Every wave has a song that is there and that nobody else has a say in, the next wave has another one, and the king brings his own.
	std::set<std::string> Songs;
	const auto SongName = [](int Piece) { return std::string(TCHAR_TO_UTF8(*FMapMusic::Layer(Piece, 0).ToString())); };
	for (const FName& Place : FModeMusic::Lands())
		for (int Wave = 1, Before = -1; Wave < 9; ++Wave)
		{
			const int Piece = FModeMusic::TidePiece(Place, Wave, false), Road = FModeMusic::TripPiece(Place, Wave, false), Next = FModeMusic::TripPiece(Place, Wave + 1, false);
			Expect(Piece != Before, "two waves in a row have the same song"); Expect(Road != Next, "a land plays the same song twice in a row"); Before = Piece;
			for (const int P : { Piece, Road }) for (int L = 0; L < FMapMusic::Layers; ++L) { const FName N = FMapMusic::Layer(P, L); Expect(N.ToString().Find(TEXT("_new_")) == INDEX_NONE, "a mode plays a song from Flow Music"); Songs.insert(TCHAR_TO_UTF8(*N.ToString())); }
		}
	Expect(SongName(FModeMusic::TidePiece("Coast", 10, true)) == "music_tide_king_1_groove" && SongName(FModeMusic::TripPiece("Dam", 3, true)) == "music_trip_last_1_groove", "the last boss has no song of his own");
	{
		std::ifstream In(Repo + "/art/sound/sounds.csv"); std::stringstream Table; Table << In.rdbuf(); const std::string Rows = Table.str();
		for (const auto& N : Songs) Expect(Rows.find("\n" + N + ",") != std::string::npos, "not in the table: " + N);
		for (const char* N : { "music_tide_build", "music_tide_win", "music_tide_lose", "music_trip_garage", "music_trip_win", "music_trip_lose" }) Expect(Rows.find(std::string("\n") + N + ",") != std::string::npos, std::string("not in the table: ") + N);
	}
	for (const auto& [Played, Then] : { std::pair{ 0.f, 0.f }, { 3.f, 0.f }, { 5.f, 12.f }, { 30.f, 36.f }, { 66.f, 0.f }, { 73.f, 0.f }, { 80.5f, 12.f } }) Expect(FModeMusic::GoesOnAt(Played) == Then, "a song goes on in the wrong place after " + std::to_string(Played) + " s");
	for (int P = FModeMusic::First; P < FModeMusic::First + FModeMusic::Pieces; ++P) { int Goes = P, Steps = 0; while (FModeMusic::IsPiece(Goes) && Steps++ < 3) Goes = FMapMusic::Instead("Coast", Goes); Expect(!FModeMusic::IsPiece(Goes), "a song has nothing behind it"); }
	Expect(FTideSound::Moments().Num() > 40, "the F1 page has too few moments");
	std::set<std::string> Legends;
	for (const auto& One : FTideSound::Moments()) if (FString(One.Label).StartsWith(TEXT("Legend"))) Legends.insert(TCHAR_TO_UTF8(One.Name));
	Expect(Legends.size() == size_t(Tide::Kinds), "two legends sound the same");

	const auto Fresh = [&](int Map = 0) { B.bSetup = false; B.Begin(Map, 1, 0, 5); B.Met = ~0u; B.Learned = ~0; B.Crew = Tide::Kinds; B.Game.Coins = 100000; Q.Run(8); Q.Notes.clear(); };
	const auto Heard = [&](const char* Family, const char* When, int Least = 1, int Most = 100000) { const int N = Q.Count(Family); Expect(N >= Least && N <= Most, std::string(When) + ": " + Family + " was heard " + std::to_string(N) + " times"); };
	const auto Settle = [&](float Seconds) { Q.Run(Seconds); };
	const auto Spots = [&] { std::vector<Tide::Point> L; for (float Y = 190; Y < 900; Y += 12) for (float X = 140; X < 1340; X += 12) { const Tide::Point P{ X, Y }; bool bFree = B.Game.Ground(P) == Tide::Site::Clear; for (const auto& O : L) bFree &= Tide::Distance(O, P) > 125; if (bFree && B.Game.From(P) < 150) L.push_back(P); } return L; };
	const auto Put = [&](int Type, Tide::Point P) { B.Pick(Type); B.Cursor = P; B.Place(M); return int(B.Game.Towers.size()) - 2; /* the driver stays the last */ };

	Fresh(); Settle(6);
	Expect(Q.Notes.empty(), "an island on which nothing happens makes " + std::to_string(Q.Notes.size()) + " sounds, such as " + (Q.Notes.empty() ? "" : Q.Notes[0].File));

	// ---- buttons
	{
		Fresh(); const auto At = Spots(); Expect(At.size() > 6, "no room for towers");
		const int A = Put(Tide::Cannon, At[0]); Settle(1); Heard("tower_build", "a tower is built", 1, 1);
		B.Selected = A; for (int I = 0; I < Tide::Steps; ++I) { B.Buy(M, 0); Settle(1.5f); }
		Heard("tower_upgrade", "six steps", 4, 4); Heard("tower_transform_3", "six steps", 1, 1); Heard("tower_transform_6", "six steps", 1, 1);
		Q.Notes.clear(); for (int I = 0; I < 6; ++I) { B.Undo(M); Settle(.5f); } Heard("tower_", "taking it all back", 0, 0);
		B.Game.Coins = 0; B.Pick(Tide::Zap); Settle(.5f); Heard("ui_denied", "not enough XP", 1, 1);
		B.Game.Coins = 100000; Q.Notes.clear(); B.Selected = A; B.Sell(); Settle(.5f); Heard("xp_large", "a tower is sold", 1, 1);
		Q.Notes.clear(); B.bPaused = true; Settle(.5f); B.bPaused = false; Settle(.5f); Heard("ui_pause", "pause", 1, 1); Heard("ui_resume", "pause", 1, 1);
	}
	{
		Fresh(); const Tide::Recipe R = Tide::Recipes[0]; const auto At = Spots(); Tide::Point Y = At[0]; for (size_t I = 1; I < At.size(); ++I) if (const float D = Tide::Distance(At[I], At[0]); D > 130 && D < 260) Y = At[I];
		const int P = Put(R.A, At[0]), O = Put(R.B, Y); Expect(O > P, "no room beside the first tower");
		for (int I = 0; I < Tide::MergeNeeds; ++I) { B.Selected = P; B.Buy(M, 0); B.Selected = O; B.Buy(M, 0); } Settle(3); Q.Notes.clear();
		B.Selected = P; B.Merge(); B.Cursor = B.Game.Towers[O].Pos; B.Place(M); Settle(3); Heard("towers_merge", "two towers become one", 1, 1);
	}
	{
		Fresh(); const auto At = Spots(); for (int I = 0; I < 3; ++I) { Put(Tide::Ice, At[I]); for (int J = 0; J < Tide::Steps; ++J) B.Game.Upgrade(I, I == 2 ? 0 : 1); } Settle(3); Q.Notes.clear();
		B.Selected = 2; B.Ascend(M); Settle(3);
		Heard("tower_transform_6", "a legend", 1, 1); Heard("loot_epic", "a legend", 1, 1);
	}

	// ---- while a wave runs
	FTideBoard::Settings.Invincible = true;
	struct FChief { int Who; const char* Comes; std::vector<const char*> Warns; };
	const FChief Chiefs[] = { { Tide::Van, "van_entrance", { "van_doors_open", "van_drop" } }, { Tide::Captain, "kite_captain_entrance", { "kite_captain_switch" } }, { Tide::Shark, "shark_rider_entrance", { "shark_rider_dive", "shark_rider_rise" } },
		{ Tide::Giant, "tiny_entrance", { } }, { Tide::Thermidor, "thermidor_entrance", { "thermidor_pour", "thermidor_butter" } }, { Tide::Brenda, "brenda_entrance", { } }, { Tide::Baggage, "baggage_entrance", { } },
		{ Tide::Klaus, "klaus_entrance", { "klaus_door", "klaus_cuckoo" } }, { Tide::Gouda, "gouda_entrance", { "gouda_flat", "gouda_land" } }, { Tide::King, "king_entrance", { "king_plug", "king_wave" } } };
	for (const FChief& C : Chiefs)
	{
		Fresh(); const auto At = Spots(); for (size_t I = 0; I < 5 && I < At.size(); ++I) Put(Tide::Volume, At[I]); Settle(3); Q.Notes.clear();
		B.Game.Only(C.Who, 1); Settle(45);
		const std::string Who = Tide::Visitors[C.Who].Name;
		Heard(C.Comes, Who.c_str(), 1, 1); for (const char* Name : C.Warns) Heard(Name, Who.c_str());
	}
	FTideBoard::Settings.Invincible = false;
	{
		Fresh(); B.Game.Charge = B.Game.SeaAt(); Settle(1); Heard("boost_full", "the Backwash is full", 1, 1);
		B.Game.Only(Tide::Surfer, 30); Settle(4); B.Press(M, EKeys::F); Settle(1); Heard("tsunami_wave", "Backwash", 1, 1);
		Q.Notes.clear(); B.Press(M, EKeys::F); Settle(.5f); Heard("ui_denied", "an empty Backwash", 1, 1);
		B.Game.Drop(); Settle(1); Heard("loot_drop", "a crate", 1, 1);
		Q.Notes.clear(); Settle(60); Heard("tank_hit", "surfers at the tank");
	}
	{
		Fresh(); B.Game.Only(Tide::Surfer, 60); Settle(3); B.Game.Life = B.Game.Full / 3; Settle(1);
		Heard("tank_crack", "little water left", 1, 2); Expect(Q.Loop(TEXT("tank_alarm_loop")) > .5f, "the tank's alarm is silent"); Expect(Q.Loop(TEXT("crowd_far")) > 0, "the crowd is silent");
		B.bSetup = true; Settle(2); Expect(Q.Loop(TEXT("tank_alarm_loop")) == 0.f && Q.Loop(TEXT("crowd_far")) == 0.f, "a loop goes on after the game");
	}
	{
		// A driver whose talents go off ten times a second doesn't rattle, and each step of a journey has a sound of its own.
		using EWork = FTideSound::EWork; using EStep = FTideSound::EStep;
		Fresh(); for (int I = 0; I < 50; ++I) { FTideSound::Works(EWork(I % 2)); Settle(.1f); } Heard("tide_talent_", "talents all the time", 8, 16);
		Q.Notes.clear(); FTideSound::Works(EWork::Grow); FTideSound::Works(EWork::Pays); Heard("tide_talent_grow", "a trick with a talent", 1, 1);
		for (const auto& [Step, Name] : { std::pair{ EStep::SetsOut, "tide_journey_go" }, { EStep::Ashore, "tide_ashore" }, { EStep::Shop, "tide_shop" }, { EStep::Garage, "tide_garage" }, { EStep::Event, "tide_event" }, { EStep::Well, "tide_luck" }, { EStep::Badly, "tide_mishap" }, { EStep::Buys, "tide_buys" }, { EStep::Won, "tide_journey_won" } })
		{ Settle(2); Q.Notes.clear(); FTideSound::Travels(M, Step); Heard(Name, "a step of the journey", 1, 1); }
	}
	std::printf(Wrong ? "%d sounds of Tower Defense are wrong\n" : "the sounds of Tower Defense: %d names, all right\n", Wrong ? Wrong : Names);
	return Wrong ? 1 : 0;
}

/** One line for each thing: N time file volume pitch, or B time and the level of every loop and every part of the music, ten times a second. */
int TapeTide(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More)
{
	const auto Arg = [&](size_t I, int Without) { return I < More.size() ? std::atoi(More[I].c_str()) : Without; };
	const int Map = Arg(0, 0), Level = Arg(1, 1), Seed = Arg(2, 1), Speed = Arg(3, 1), First = Arg(4, 1), Last = Arg(5, First + 2);
	FQuietIsland Q(Repo); FTideBoard& B = *Q.B; SMenuScreens& M = *Q.Menus;
	B.bSetup = false; B.Begin(Map, Level, 0, unsigned(Seed)); B.Met = ~0u; B.Learned = ~0; B.Crew = Tide::Kinds;
	Player P{ B.Game, 2, std::mt19937(unsigned(Seed)), unsigned(Seed) };
	std::ofstream F(Out); char Line[400];
	size_t Written = 0; double NextLook = 0;
	// The waves before the first one are only played, not written down, so that the island is as full as it would be.
	const auto Step = [&](bool bTape)
	{
		Q.Step(1 / 60.f);
		if (!bTape) { Q.Notes.clear(); Written = 0; Q.Now = 0; NextLook = 0; return; }
		for (; Written < Q.Notes.size(); ++Written) { const auto& N = Q.Notes[Written]; std::snprintf(Line, sizeof Line, "N %.3f %s %.4f %.4f\n", N.At, N.File.c_str(), N.Volume, N.Pitch); F << Line; }
		if (Q.Now < NextLook) return;
		NextLook += .1; std::snprintf(Line, sizeof Line, "B %.2f", Q.Now); F << Line;
		F << " beach_loop=.35";
		for (int I = 0; I < FTideBoard::Parts; ++I) if (B.Mixed[I] > 0) { std::snprintf(Line, sizeof Line, " %s=%.3f", TCHAR_TO_UTF8(*(I ? FMapMusic::Layer(B.Song(), I - 1) : FModeMusic::Tune(FModeMusic::ETune::TideBuild)).ToString()), B.Mixed[I] * FTideBoard::Tunes * FTideSound::Song()); F << Line; }
		for (const auto& S : Q.Ears->All) if (S.Value.bLoop && S.Value.Level > 0) { std::snprintf(Line, sizeof Line, " %s=%.3f", TCHAR_TO_UTF8(*S.Key.ToString()), S.Value.Level); F << Line; }
		F << "\n";
	};
	B.Speed = Speed;
	while (!B.Game.Finished() && B.Game.Wave < Last)
	{
		const bool bTape = B.Game.Wave + 1 >= First;
		const auto Rest = [&](float For) { for (float T = 0; T < For && !B.Game.Finished(); T += 1 / 60.f) Step(bTape); };
		// The bot talks to the rules. What the buttons would have said is said for it, at the pace of a player.
		const std::vector<Tide::Structure> Was = B.Game.Towers;
		P.Shop(); P.PickWaitingTalents();
		if (B.Game.Choosing()) B.Game.Take(0);
		int Said = 0;
		for (const auto& T : B.Game.Towers) if (Said < 6)
		{
			const auto Old = std::find_if(Was.begin(), Was.end(), [&](const auto& O) { return O.Id == T.Id; });
			if (Old == Was.end()) { if (T.Star < 0) { FTideSound::Built(M, T.Type); ++Said; Rest(.8f); } }
			else if (T.A != Old->A || T.B != Old->B) { FTideSound::Better(M, *Old, T); ++Said; Rest(.8f); }
		}
		Rest(2); B.Launch(M);
		for (int N = 0; B.Game.State == Tide::Phase::Running && N < 60 * 300; ++N)
		{
			if (N % 30 == 0)
			{
				const std::vector<Tide::Structure> Before = B.Game.Towers; P.Act();
				for (size_t I = 0; I < Before.size() && I < B.Game.Towers.size(); ++I)
				{
					const auto& A = Before[I]; const auto& T = B.Game.Towers[I];
					for (int Slot = 0; Slot < 2; ++Slot) if ((Slot ? T.Again : T.Ready) > (Slot ? A.Again : A.Ready) + 1)
						if (T.Star >= 0) FTideSound::HeroAbility(M, T, Slot); else if (const Tide::Rung* R = B.Game.Ability(int(I), Slot)) FTideSound::Ability(M, int(R - &Tide::Rungs[0][0][0]) / Tide::Steps);
				}
			}
			Step(bTape);
		}
		if (B.Game.Finished()) { for (int N = 0; N < 60 * 6; ++N) Step(bTape); break; }
		Rest(3);
	}
	std::printf("island %d, waves %d to %d, %.0f s, %zu sounds, %zu towers, life %d of %d\n", Map, First, B.Game.Wave, Q.Now, Q.Notes.size(), B.Game.Towers.size(), B.Game.Life, B.Game.Full);
	return 0;
}
