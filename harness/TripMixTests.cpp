// What a Road Trip sounds like, without speakers.
// play triptape <repo> <out file> [route] [seconds] [from] [bot] [seed]    a bot drives, and every sound, loop and layer of music is written down. harness/sound_mix.py makes a WAV of it and measures it
// play armtape <repo> <out file> [seconds each] [BusLine ...]               the same with nothing on the car but one weapon or merge of Road Trip's own, one after the other
#include "MapMusic.h"
#include "ModeMusic.h"
#include "Stage.h"
#include "SoundTape.h"
#include "TripBot.h"
#include "TripArms.h"
#include "TripBook.h"
#include "Arsenal.h"
#include "GameData.h"
#include "SoundBoard.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TripSound.h"
#include "TripTables.h"
#include "Crowd.h"
#include "Kismet/GameplayStatics.h"
#include <cstdio>
#include <filesystem>
#include <regex>
#include <set>
#include <fstream>
#include <map>
#include <sstream>
#include <unistd.h>

namespace
{
	/** A trip whose sounds are written down. */
	struct FQuietTrip
	{
		FSoundTape Tape;
		std::vector<FSoundTape::FNote>& Notes;
		UWorld* W = nullptr;
		ARoadTrip* T = nullptr;
		static const std::string& Woken(const std::string& Repo)
		{
			FHarnessFiles::Saved = "/tmp/tripsound/" + std::to_string(getpid()) + "/";
			FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
			return Repo;
		}
		FQuietTrip(const std::string& Repo, const std::string& Route, int Seed) : Tape(Woken(Repo)), Notes(Tape.Notes)
		{
			FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
			FTripBook::Get().Totals.FindOrAdd(FName(*(FString(TEXT("Land@")) + Route.c_str()))) += 1.f;
			for (const char* L : { "Park", "City", "Nap" }) FTripBook::Get().Totals.FindOrAdd(FName(*(FString(TEXT("Land@")) + L))) += 1.f; // their routes have names of their own
			FTripBook::Get().Pick("Route", FName(Route.c_str()));
			W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); T = ARoadTrip::In(W);
		}
		void Step(float Dt) { W->Step(Dt); Tape.Step(W, Dt); }
	};
}

// play tripsound <repo>: every sound a trip asks for exists and is heard, no boss or warning is silent, and the crowd never buries them
int TestTripSound(const std::string& Repo)
{
	int Wrong = 0, Names = 0;
	const auto Expect = [&](bool bRight, const std::string& What) { if (!bRight) { ++Wrong; std::printf("WRONG: %s\n", What.c_str()); } };
	FQuietTrip Q(Repo, "Coast", 3); if (!Q.T) return 1;
	ARoadTrip& T = *Q.T;
	TripSettings::Density = 0.f; // nobody else makes a noise
	T.Meta.Decide = [](const TArray<FTripCard>&) { return 0; };
	for (int i = 0; i < 120; ++i) Q.Step(1 / 60.f);
	// The garage has the calm tune, before a trip and in the middle of one, and the road has the battle.
	{
		const auto Plays = [&](const TCHAR* Of) { float Most = 0.f; for (const auto& S : T.GetSounds()->All) if (S.Key.ToString().StartsWith(Of)) Most = FMath::Max(Most, S.Value.Level); return Most; };
		const auto Battle = [&] { float Most = 0.f; for (int k = 0; k < FMapMusic::Layers; ++k) if (const auto* S = T.GetSounds()->All.Find(FMapMusic::Layer(T.Song(), k))) Most = FMath::Max(Most, S->Level); return Most; };
		for (int k = 0; k < 400; ++k) Q.Step(1 / 60.f);
		Expect(Plays(TEXT("music_trip_garage")) == 0.f && Battle() > .3f, "the road has no music");
		T.Screens().Open(T); UGameplayStatics::SetGamePaused(Q.W, true); for (int k = 0; k < 240; ++k) Q.Step(1 / 60.f);
		Expect(Plays(TEXT("music_trip_garage")) > .5f, "the garage has no music"); Expect(Battle() < .01f, "the battle goes on in the garage");
		T.Screens().bOpen = false; UGameplayStatics::SetGamePaused(Q.W, false); for (int k = 0; k < 120; ++k) Q.Step(1 / 60.f);
		Expect(Plays(TEXT("music_trip_garage")) == 0.f, "the garage's tune goes on on the road");
		// A long stay in one land brings other songs, one after another.
		std::set<int> Heard; for (int k = 0; k < 5; ++k) { Heard.insert(T.Song()); T.SongTime = 1000.f; for (int n = 0; n < 4; ++n) Q.Step(1 / 60.f); }
		Expect(Heard.size() == 4, "a land has " + std::to_string(Heard.size()) + " songs, not 4");
	}
	// Every name in quotes after one of the calls that play something, and those in the table of shows.
	std::set<std::string> All;
	for (const auto& File : std::filesystem::directory_iterator(Repo + "/Game/Source/WipeoutBuggy"))
	{
		const std::string Name = File.path().filename().string();
		if ((Name.rfind("Trip", 0) != 0 && Name != "RoadTrip.cpp") || File.path().extension() != ".cpp") continue;
		std::ifstream In(File.path()); std::stringstream Read; Read << In.rdbuf(); const std::string Text = Read.str();
		static const std::regex Calls(R"re((?:Noise2?D?\(|Sounds->Play\(|L\.Sound = |TripSound::Near\(Trip, |\? |: )(?:[^"();]{0,40}\? )?"([A-Za-z][A-Za-z_]+)"(?= :|[,);]))re");
		static const std::regex Lines(R"re(.*(?:Noise|Sounds->Play|Sound =|TripSound::Near).*)re");
		std::istringstream Each(Text); std::string Line;
		while (std::getline(Each, Line)) if (std::regex_match(Line, Lines)) for (std::sregex_iterator It(Line.begin(), Line.end(), Calls), End; It != End; ++It) All.insert((*It)[1]);
	}
	TripTables::Read(TEXT("trip_shows.csv"), [&](const FDataRow& R) { All.insert(TCHAR_TO_UTF8(*R.Name("Sound").ToString())); });
	for (const TripSound::FMoment& M : TripSound::Moments()) All.insert(TCHAR_TO_UTF8(*M.Sound.ToString()));
	for (const TripSound::FMoment& M : TripSound::Weapons()) All.insert(TCHAR_TO_UTF8(*M.Sound.ToString()));
	for (const std::string& Name : All)
	{
		if (Name == "None" || Name == "Badge" || Name == "Driver" || Name == "Weapon" || Name == "Car" || Name == "Route" || Name == "Level") continue;
		if (Q.W->IsPaused()) UGameplayStatics::SetGamePaused(Q.W, false);
		++Names; for (int i = 0; i < 12; ++i) Q.Step(1 / 60.f);
		const size_t Was = Q.Notes.size(); bool bHeard = false;
		for (int i = 0; i < 12 && !bHeard; ++i) { T.Noise2D(FName(Name.c_str())); for (int k = 0; k < 30; ++k) Q.Step(1 / 60.f); bHeard = Q.Notes.size() > Was; }
		Expect(bHeard, "nothing is heard of " + Name + (Q.W->IsPaused() ? ", and the trip stands still" : ""));
	}
	// Something is always heard on a road, so that isn't enough: every sound in the trip's list of cues is in sounds.csv.
	{
		std::ifstream In(Repo + "/Game/Source/WipeoutBuggy/TripCues.inl"); std::stringstream Read; Read << In.rdbuf(); const std::string Text = Read.str();
		static const std::regex Sound(R"re(TEXT\("([a-z0-9_]+)"\))re"); int Of = 0;
		for (std::sregex_iterator It(Text.begin(), Text.end(), Sound), End; It != End; ++It, ++Of) Expect(T.GetSounds()->All.Contains(FName((*It)[1].str().c_str())), "there is no sound " + (*It)[1].str());
		Expect(Of > 100, "the list of cues can't be read");
	}
	// Each boss comes with his own sound, and each of his moves says what it is.
	const TCHAR* Bosses[] = { TEXT("SurfVan"), TEXT("SharkRider"), TEXT("BoardGiant"), TEXT("KiteCaptain"), TEXT("LordThermidor"), TEXT("BigBrenda"), TEXT("ExcessBaggage"), TEXT("CuckooKlaus"), TEXT("PlanetGouda"), TEXT("SurferKing") };
	std::set<std::string> Comes;
	for (const TCHAR* Who : Bosses)
	{
		Q.Notes.clear(); TripSound::Comes(T, Who);
		Expect(Q.Notes.size() == 2, std::string("no entrance for ") + TCHAR_TO_UTF8(Who)); if (Q.Notes.size() == 2) Comes.insert(Q.Notes[1].File);
		for (int k = 0; k < 400; ++k) Q.Step(1 / 60.f);
		FSurfer& S = T.Enemies().SendBoss(T, 58.f, Who); const int Id = S.Id;
		const FTripBoss* B = nullptr; for (const FTripBoss& X : T.Enemies().BossesHere()) if (X.Id == Id) B = &X;
		TSet<FName> Moves; if (B) for (const auto& Act : B->Acts) for (const FName M : Act) Moves.Add(M);
		Expect(Moves.Num() >= 3, std::string("no moves for ") + TCHAR_TO_UTF8(Who));
		for (const FName Move : Moves)
		{
			FSurfer* Him = T.Crowd()->Find(Id); if (!Him) break;
			for (int k = 0; k < 90; ++k) Q.Step(1 / 60.f);
			Him = T.Crowd()->Find(Id); if (!Him) break;
			// In the fight that goes on he may just have done it.
			bool bWarned = false;
			for (int Try = 0; Try < 4 && !bWarned; ++Try)
			{
				for (int k = 0; k < 60; ++k) Q.Step(1 / 60.f);
				Him = T.Crowd()->Find(Id); if (!Him) break;
				Q.Notes.clear(); TripSound::Warns(T, *Him, Move); for (const auto& N : Q.Notes) bWarned |= N.Volume > .5f;
			}
			if (!Him) break;
			Expect(bWarned, std::string(TCHAR_TO_UTF8(Who)) + " gives no warning before " + TCHAR_TO_UTF8(*Move.ToString()));
		}
		if (FSurfer* Him = T.Crowd()->Find(Id)) { Q.Notes.clear(); TripSound::Angry(T, *Him); Expect(!Q.Notes.empty(), std::string(TCHAR_TO_UTF8(Who)) + " gets angry without a sound"); T.Crowd()->Hurt(*Him, Him->MaxHealth * 100.f, { INDEX_NONE, "Ram" }); }
		for (int k = 0; k < 120; ++k) Q.Step(1 / 60.f);
	}
	Expect(Comes.size() == UE_ARRAY_COUNT(Bosses), "two bosses come with the same sound");
	// A hundred shots a second on top of it: what matters is heard, the rest is thinned out and steps back.
	{
		for (int k = 0; k < 120; ++k) Q.Step(1 / 60.f);
		Q.Notes.clear(); int Asked = 0; const FVector At = T.Car()->GetActorLocation();
		static const FName Shots[] = { "FlopSlap", "WaterHit", "Wipeout", "DuckBoom", "BoardCatch", "GooseHit", "SmallDown", "KiteHit" };
		for (int k = 0; k < 180; ++k) { for (int j = 0; j < 2; ++j) { T.Noise(Shots[(k * 2 + j) % 8], At); ++Asked; } if (k == 120) T.Noise2D("CarHit"); Q.Step(1 / 60.f); }
		// The last boss is still fighting, so only what was asked for counts.
		size_t Car = 0, Many = 0; for (const auto& N : Q.Notes) { Car += N.File.rfind("car_hit", 0) == 0; for (const char* Of : { "flop_", "surfer_", "small_", "duck_boom", "boomerang_", "goose_hit", "kite_hit" }) Many += N.File.rfind(Of, 0) == 0; }
		Expect(Car > 0, "a hit on the car gets lost in the crowd"); Expect(Many < 3 * TripSound::Most * 1.4f, "the crowd isn't thinned out: " + std::to_string(Many) + " of " + std::to_string(Asked));
	}
	if (Wrong) std::printf("%d sounds of Road Trip are wrong\n", Wrong); else std::printf("the sounds of Road Trip: %d names, all right\n", Names);
	return Wrong ? 1 : 0;
}

int TapeTrip(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More)
{
	const auto Arg = [&](size_t I, const char* Without) { return I < More.size() ? More[I] : std::string(Without); };
	const std::string Route = Arg(0, "Coast"), Who = Arg(3, "player"); const double Seconds = std::atof(Arg(1, "180").c_str()), From = std::atof(Arg(2, "0").c_str()); const int Seed = std::atoi(Arg(4, "1").c_str());
	FQuietTrip Q(Repo, Route, Seed); if (!Q.T) return 1;
	FTripBot Bot; Bot.Who = FName(FString(Who.c_str())); Bot.Dice.Initialize(Seed);
	double Real = 0; if (From <= 0) Q.Tape.Open(Out);
	while (Q.T->News.RoundSeconds < From + Seconds && !Q.T->IsOver() && Real < (From + Seconds) * 4)
	{
		if (From > 0 && Q.T->News.RoundSeconds >= From && Q.Tape.Now == Real) Q.Tape.Open(Out);
		Bot.Drive(*Q.T, 1 / 60.f); Q.Step(1 / 60.f); Real += double(1 / 60.f);
	}
	std::printf("%s, %.0f s from %.0f, %zu sounds, level %d, %s\n", Route.c_str(), Q.Tape.Now, From, Q.Notes.size(), Q.T->Rank, Q.T->IsOver() ? "over" : "still going");
	return 0;
}

int TapeArms(const std::string& Repo, const std::string& Out, const std::vector<std::string>& More)
{
	TripSettings::XpRate = 0.f; TripSettings::Prizes = 0; TripSettings::BossPeriod = 1e6f;
	FQuietTrip Q(Repo, "Coast", 5); if (!Q.T) return 1;
	const double Each = More.empty() ? 12. : std::atof(More[0].c_str());
	TArray<FName> Names;
	if (More.size() > 1) for (size_t i = 1; i < More.size(); ++i) Names.Add(FName(FString(More[i].c_str()))); else for (const TCHAR* N : FTripArms::Names()) Names.Add(FName(N));
	FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(5);
	FLoadout& L = Q.T->Arms()->Load;
	const auto Drive = [&](double Seconds) { for (; Seconds > 0.; Seconds -= 1 / 60.) { Q.T->HealCar(Q.T->CarMax()); Bot.Drive(*Q.T, 1 / 60.f); Q.Step(1 / 60.f); } };
	L.Clear(); Q.T->Arms()->Refresh(); Drive(2.);
	Q.T->News.ExactSeconds = Q.T->News.RoundSeconds = 360.f;
	Q.Tape.Open(Out);
	for (const FName Name : Names)
	{
		const bool bSuper = FGameData::Get().TripTable("weapons").Get(Name).Text("Kind") == TEXT("Super");
		L.Clear(); L.Merged.Reset(); L.Give(Name, bSuper ? 1 : 6); Q.T->Arms()->Refresh(); Q.T->Arms()->Welcome(Name);
		const size_t Was = Q.Notes.size(); const double At = Q.Tape.Now;
		Drive(Each);
		std::map<std::string, int> Own; for (size_t i = Was; i < Q.Notes.size(); ++i) { const std::string N = Q.Notes[i].File; if (N.rfind("trip_", 0) == 0) ++Own[N.substr(0, N.find_last_not_of("0123456789_") + 1)]; }
		std::printf("%5.1f s %-16s", At, TCHAR_TO_UTF8(*Name.ToString())); for (const auto& O : Own) std::printf(" %s %d", O.first.c_str(), O.second); std::puts("");
	}
	return 0;
}
