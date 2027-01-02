// An online race without a network: every player is a process of its own, and sockets between them carry the packets. See online_races.py.
// One clock for all of them, and nobody runs ahead of it, so a delay is exactly what the test asks for, however slow this computer is.
#include "CoreMinimal.h"
#include "Files.h"
#include "Stage.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "MenuScreens.h"
#include "RaceDirector.h"
#include "RaceHomeLink.h"
#include "RaceNet.h"
#include "RaceRival.h"
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <map>
#include <random>
#include <sstream>
#include <string>
#include <vector>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

namespace
{
	struct FWishes
	{
		std::map<std::string, std::string> L;
		std::string Text(const std::string& K, const std::string& Or) const { const auto It = L.find(K); return It == L.end() ? Or : It->second; }
		double Num(const std::string& K, double Or) const { const auto It = L.find(K); return It == L.end() ? Or : std::atof(It->second.c_str()); }
		/** One value for everybody, or one for each with commas between. */
		std::string For(const std::string& K, int I, const std::string& Or) const
		{
			std::istringstream In(Text(K, Or)); std::string One, Last;
			for (int i = 0; std::getline(In, One, ','); ++i) { Last = One; if (i == I) break; }
			return Last;
		}
	};

	class FTestLink : public IRaceLink
	{
	public:
		int I = 0;
		std::vector<int> To;
		std::vector<double> Seen;
		double Time = 0., Skew = 0., Delay = 0., Uneven = 0., Lost = 0., CutFrom = 1e18, CutTo = 1e18;
		/** How many packets arrive with wrong bytes on top, which nobody can do on the way but a broken or hostile game can. */
		double Garbage = 0.;
		std::mt19937_64 Dice;
		struct FPacket { double At; int From; TArray<uint8> Bytes; };
		std::vector<FPacket> In;
		EState Is = EState::Off; FString Goal;

		virtual FString Name() const override { return TEXT("Test"); }
		virtual double Now() const override { return Time + Skew; }
		virtual void Host() override { Is = EState::Open; }
		virtual void Join(const FString& Code) override { Goal = TEXT("p0"); Is = EState::Open; }
		virtual void Stop() override { Is = EState::Off; }
		virtual EState State() const override { return Is; }
		virtual FString GetCode() const override { return TEXT("TEST"); }
		virtual FString HostAddress() const override { return Goal; }
		double Roll() { return std::uniform_real_distribution<double>(0, 1)(Dice); }
		void Write(int P, const void* B, size_t N) { if (To[P] >= 0 && send(To[P], B, N, MSG_NOSIGNAL) < 0) { close(To[P]); To[P] = -1; Seen[P] = 1e18; } }
		virtual void Send(const FString& Who, const TArray<uint8>& Bytes) override
		{
			const int P = FCString::Atoi(*Who.Mid(1));
			if (Who.IsEmpty() || P < 0 || P >= int(To.size()) || P == I) return;
			if (Roll() < Lost || (Time >= CutFrom && Time < CutTo)) return;
			const double At = Time + std::max(Delay + (Roll() * 2 - 1) * Uneven, 0.) * 0.001;
			std::vector<uint8_t> B(9 + size_t(Bytes.Num())); B[0] = 1; std::memcpy(&B[1], &At, 8); std::memcpy(&B[9], Bytes.GetData(), size_t(Bytes.Num()));
			Write(P, B.data(), B.size());
		}
		virtual bool Receive(FString& From, TArray<uint8>& Bytes) override
		{
			size_t Best = In.size();
			for (size_t i = 0; i < In.size(); ++i) if (In[i].At <= Time && (Best == In.size() || In[i].At < In[Best].At)) Best = i;
			if (Best == In.size()) return false;
			From = FString::Printf(TEXT("p%d"), In[Best].From); Bytes = In[Best].Bytes;
			if (Garbage > 0. && Roll() < Garbage) { for (int n = 1 + int(Dice() % 6); n > 0; --n) Bytes[int32(size_t(Dice() % 3 ? Dice() % 20 + 14 : Dice()) % size_t(Bytes.Num()))] = uint8(Dice()); if (Dice() % 4 == 0) Bytes.SetNum(int32(Dice() % uint64(Bytes.Num())) + 1); return true; }
			In.erase(In.begin() + long(Best));
			return true;
		}
		/** On to this moment, as soon as everybody else has said all they had to say before it. */
		void Until(double T)
		{
			uint8_t M[9]; M[0] = 0; std::memcpy(M + 1, &T, 8);
			for (size_t P = 0; P < To.size(); ++P) if (int(P) != I) Write(int(P), M, 9);
			std::vector<uint8_t> B(4096);
			for (size_t P = 0; P < To.size(); ++P) while (int(P) != I && To[P] >= 0 && Seen[P] < T)
			{
				const ssize_t N = recv(To[P], B.data(), B.size(), 0);
				if (N < 9) { close(To[P]); To[P] = -1; Seen[P] = 1e18; break; }
				double At; std::memcpy(&At, &B[1], 8);
				if (B[0] == 0) Seen[P] = At; else { FPacket K; K.At = At; K.From = int(P); K.Bytes.Append(&B[9], int32(N - 9)); In.push_back(std::move(K)); }
			}
			Time = T;
		}
	};

	int PlayOne(const FWishes& W, const std::string& Map, int I, int Players, std::vector<int> Sockets)
	{
		TSharedRef<FTestLink> Link = MakeShared<FTestLink>();
		Link->I = I; Link->To = std::move(Sockets); Link->Seen.assign(size_t(Players), -1.);
		Link->Delay = std::atof(W.For("delay", I, "0").c_str()); Link->Uneven = std::atof(W.For("uneven", I, "0").c_str()); Link->Lost = std::atof(W.For("lost", I, "0").c_str()); Link->Garbage = std::atof(W.For("garbage", I, "0").c_str());
		if (const std::string Cut = W.For("cut", I, ""); !Cut.empty()) std::sscanf(Cut.c_str(), "%lf-%lf", &Link->CutFrom, &Link->CutTo);
		const uint64 Seed = uint64(W.Num("seed", 1));
		Link->Dice.seed(Seed * 1000 + uint64(I));
		Link->Skew = std::atof(W.For("skew", I, std::to_string(1000. + I * 137.31)).c_str()); // how long this computer has been on
		// Somebody who comes in while the others race. Waits in the lobby, and only says who the host is.
		const double Late = std::atof(W.For("late", I, "0").c_str());
		int OnTime = 0; for (int P = 0; P < Players; ++P) OnTime += std::atof(W.For("late", P, "0").c_str()) <= 0.;
		const double Fps = std::atof(W.For("fps", I, "60").c_str()), Leave = std::atof(W.For("leave", I, "0").c_str()), Crash = std::atof(W.For("crash", I, "0").c_str());
		FRaceNet::SendRate = float(W.Num("rate", FRaceNet::SendRate)); FRaceNet::RivalRate = float(W.Num("rivalrate", FRaceNet::RivalRate)); FRaceTape::Soft = float(W.Num("soft", FRaceTape::Soft));

		FRaceNet& Net = FRaceNet::Get();
		FRacePerson Me;
		Me.Name = FString::Printf(TEXT("Player %d"), I + 1);
		Me.Car = FName(W.For("car", I, "Buggy").c_str()); Me.Driver = FName(W.For("driver", I, "NanaNitro").c_str()); Me.Levels = FCarModel::Levels(2);
		FRaceSetup Race = FRaceNet::Usual(); Race.Course = FName(Map.c_str()); Race.Rule = FName(W.Text("rule", "Classic").c_str()); Race.Class = FName(W.Text("class", "Salty").c_str()); Race.Rivals = int32(W.Num("rivals", 4)); Race.Seed = int32(Seed);
		bool bOpen = false;
		Net.Open = [&](const FString&) { bOpen = true; };
		double T = 0.;
		const auto Wait = [&](double Dt) { T += Dt; ++GFrameCounter; Link->Until(T); Net.Tick(); };
		if (I == 0) Net.Host(Link, Me, Race);
		for (int i = 0; i < 5; ++i) Wait(1 / 60.);
		if (Late > 0.)
		{
			while (T < Late) { T += 1 / 60.; Link->Until(T); }
			// Every game can be the host by now, so it asks each of them until one answers.
			for (int P = 0; P < Players && Net.GetState() != FRaceNet::EState::Lobby; ++P)
			{
				if (P == I || Link->To[size_t(P)] < 0) continue;
				Net.Join(Link, Me, TEXT("TEST")); Link->Goal = FString::Printf(TEXT("p%d"), P);
				for (int i = 0; i < 120 && Net.GetState() == FRaceNet::EState::Joining; ++i) Wait(1 / 60.);
			}
			std::string Events; int Was = -1;
			const int Slot = Net.GetMe(); const bool bWaits = Net.IsWaitingForNext();
			while (T < W.Num("seconds", 400) && Net.GetState() == FRaceNet::EState::Lobby && std::any_of(Link->To.begin(), Link->To.end(), [](int S) { return S >= 0; }))
			{
				if (Net.GetHost() != Was) { Was = Net.GetHost(); Events += (Events.empty() ? "" : ",") + std::to_string(Was); }
				Wait(1 / 60.);
			}
			std::ofstream(FHarnessFiles::Saved + "late.json") << "{\"slot\":" << Slot << ",\"waits\":" << bWaits << ",\"hosts\":[" << Events << "]}";
			return Slot < 0 ? 2 : 0;
		}
		if (I > 0) Net.Join(Link, Me, TEXT("TEST"));
		while (!bOpen && T < 20.)
		{
			Wait(1 / 60.);
			if (Net.GetState() == FRaceNet::EState::Lobby && Net.GetPeople().Num() == OnTime && !Net.Person(Net.GetMe())->bReady) Net.SetReady(true);
			bool bAll = Net.GetPeople().Num() == OnTime; for (const FRacePerson& P : Net.GetPeople()) bAll &= P.bReady;
			if (I == 0 && bAll && T > 1.) Net.Start();
			if (Net.GetState() == FRaceNet::EState::Off) { std::fprintf(stderr, "off: %s\n", TCHAR_TO_UTF8(*Net.GetProblem())); return 2; }
		}
		if (!bOpen) { std::fprintf(stderr, "never started, state %d, %d people\n", int(Net.GetState()), Net.GetPeople().Num()); return 2; }
		const double LobbyTook = T;
		for (double Load = 0.2 + 0.5 * I; Load > 0.; Load -= 1 / 60.) { T += 1 / 60.; Link->Until(T); } // a level loads, and nothing else happens

		const std::string Who = W.For("who", I, "good"), Switches = " -RaceTest=1 -RacePlayer=" + Who + " -RaceTag=race -RaceGarage=" + W.For("car", I, "Buggy") + ":full -RaceDriver=" + W.For("driver", I, "NanaNitro") + " " + W.Text("more", "");
		// hands=keys: somebody on a keyboard, who only knows all the way left, straight and all the way right, and taps now and then for no reason.
		if (W.For("hands", I, "") == "keys")
			ARaceDirector::Hands = [Dice = std::mt19937_64(Seed * 31 + uint64(I)), Left = 0, Steer = 0.f](FBuggyInput& In) mutable
			{
				const auto Roll = [&] { return float(Dice() % 1000) * 0.001f; };
				if (--Left < 0) { Left = 4 + int(Dice() % 6); Steer = Roll() < 0.06f ? (Roll() < 0.5f ? -1.f : 1.f) : Roll() < FMath::Abs(In.Steer) * 1.3f ? FMath::Sign(In.Steer) : 0.f; }
				In.Steer = Steer;
			};
		UWorld* World = FStage::Open(FString(Switches.c_str()), Seed * 100 + uint64(I));
		ARaceDirector* Director = nullptr;
		for (TActorIterator<ARaceDirector> It(World); It; ++It) Director = *It;
		if (!Director || Net.GetState() != FRaceNet::EState::Racing) { std::fprintf(stderr, "no race\n"); return 2; }
		const double Begin = T, Most = W.Num("seconds", 400);
		std::ofstream Cars(FHarnessFiles::Saved + "cars.bin", std::ios::binary);
		double Over = -1., PingSum = 0.; int PingCount = 0;
		int64 BytesAtGo = -1; double GoneAt = 0.;
		std::string Events; int WasHost = Net.GetHost();
		float ClockWas = -1000.f, Jump = 0.f;
		for (int Frame = 0; T - Begin < Most; ++Frame)
		{
			const double Dt = 1. / Fps;
			T += Dt; Link->Until(T);
			if (Leave > 0. && Director->GetClock() > Leave) { Net.Leave(); Link->Until(T + 1. / Fps); break; }
			if (Crash > 0. && Director->GetClock() > Crash) break; // gone without a word
			World->Step(float(Dt));
			if (ClockWas > -999.f && ClockWas > -3.f) Jump = FMath::Max(Jump, FMath::Abs(Director->GetClock() - ClockWas - float(Dt)));
			ClockWas = Director->GetClock();
			if (Net.GetHost() != WasHost) { WasHost = Net.GetHost(); Events += "[\"host\"," + std::to_string(Director->GetClock()) + "," + std::to_string(WasHost) + "],"; }
			if (BytesAtGo < 0 && Director->GetClock() > 0.f) { BytesAtGo = Net.Counts.BytesOut; GoneAt = T; }
			for (const FRacer& X : Director->Racers)
			{
				const FVector P = X.Actor()->GetActorLocation(), V = X.Vel; const FQuat Q = X.Actor()->GetActorQuat();
				const float Row[18] = { float(T), float(X.Id), float(P.X), float(P.Y), float(P.Z), float(Q.X), float(Q.Y), float(Q.Z), float(Q.W), float(V.Size()), X.bAway ? 1.f : 0.f, float(X.Spot.S), float(X.Spot.U),
					float((X.Down > 0.f ? 1 : 0) | (X.Fall > 0.f ? 2 : 0) | (X.Ghost > 0.f ? 4 : 0) | (X.bFinished ? 8 : 0) | (X.State().bSpinning ? 16 : 0) | (X.State().GroundedWheels ? 32 : 0) | (X.State().bBoosting ? 64 : 0) | (X.State().bDrifting ? 128 : 0)), float(X.Hits), float(X.HitsTaken), Director->GetClock(), float(int(X.Item)) };
				Cars.write(reinterpret_cast<const char*>(Row), sizeof(Row));
			}
			for (const FRacePerson& P : Net.GetPeople()) if (const float Ms = Net.PingOf(P.Slot); Ms >= 0.f) { PingSum += Ms; ++PingCount; }
			const bool bDone = Director->GetPhase() == ERacePhase::Done && !Net.AnyoneDriving(*Director);
			if (bDone && Over < 0.) Over = T;
			if (Over > 0. && T > Over + 2.) break;
		}
		std::ofstream F(FHarnessFiles::Saved + "result.json");
		const double Ran = T - GoneAt;
		F << "{\"me\":" << I << ",\"lobby\":" << LobbyTook << ",\"clock\":" << Director->GetClock() << ",\"clockjump\":" << Jump << ",\"ping\":" << (PingCount ? PingSum / PingCount : -1) << ",\"kbit_out\":" << (Net.Counts.BytesOut - std::max<int64>(BytesAtGo, 0)) * 8 / std::max(Ran, 1.) / 1000
			<< ",\"packets_out\":" << Net.Counts.PacketsOut << ",\"refused\":" << Net.Counts.Refused << ",\"rams\":" << Net.Counts.Rams << ",\"rams_heard\":" << Net.Counts.RamsHeard << ",\"rams_counted\":" << Net.Counts.RamsCounted << ",\"host\":" << Net.GetHost()
			<< ",\"problem\":\"" << TCHAR_TO_UTF8(*Net.GetProblem()) << "\",\"events\":[" << (Events.empty() ? "" : Events.substr(0, Events.size() - 1)) << "],\"order\":[";
		bool bFirst = true;
		for (const int32 Id : Director->GetOrder())
		{
			const FRacer& X = Director->Racers[Id]; const FRaceTape* Tape = X.Rival ? X.Rival->GetTape() : nullptr;
			F << (bFirst ? "" : ",") << "{\"id\":" << Id << ",\"name\":\"" << TCHAR_TO_UTF8(*X.Row.Title) << "\",\"slot\":" << X.Slot << ",\"away\":" << X.bAway << ",\"left\":" << X.bLeft << ",\"gone\":" << X.bGone << ",\"finished\":" << X.bFinished << ",\"time\":" << X.Time << ",\"hits\":" << X.Hits << ",\"taken\":" << X.HitsTaken
				<< ",\"wipeouts\":" << X.Wipeouts << ",\"falls\":" << X.Falls << ",\"rammed\":" << X.Rammed << ",\"s\":" << X.Spot.S;
			if (Tape && X.bAway) F << ",\"off\":" << Tape->OffSum / std::max(Tape->OffCount, 1) << ",\"offmost\":" << Tape->OffMost << ",\"jumps\":" << Tape->Jumps;
			F << "}"; bFirst = false;
		}
		F << "]}";
		return 0;
	}
}

/** The home network for real: games in processes of their own find each other through this computer's sockets, meet, talk and leave. In real time, a few seconds. */
struct FRealHome : FRaceHomeLink { virtual double Now() const override { return Clock(); } static double Clock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); } };
static int PlayHome()
{
	constexpr int Games = 4;
	int P[2]; if (pipe(P)) return 1;
	std::fflush(stdout);
	std::vector<pid_t> Kids;
	for (int I = 0; I < Games; ++I)
	{
		const pid_t Kid = fork();
		if (Kid) { Kids.push_back(Kid); continue; }
		FRaceNet& Net = FRaceNet::Get();
		TSharedRef<FRaceHomeLink> Link = MakeShared<FRealHome>();
		const auto Check = [I](bool b, const char* What) { if (!b) { std::printf("game %d: NOT %s\n", I, What); std::fflush(stdout); _exit(1); } };
		const auto Until = [&](double Most, auto&& Is) { for (const double End = FRealHome::Clock() + Most; FRealHome::Clock() < End;) { ++GFrameCounter; Link->Tick(); Net.Tick(); if (Is()) return true; usleep(5000); } return false; };
		FRacePerson Me; Me.Name = TEXT("Nana Nitro"); Me.Levels = FCarModel::Levels(2);
		if (I == 0)
		{
			Net.Host(Link, Me, FRaceNet::Usual());
			Check(Until(1, [&] { return Net.GetState() == FRaceNet::EState::Lobby; }), "open");
			const std::string Code = TCHAR_TO_UTF8(*Net.GetCode());
			Check(Link->IsCode(Net.GetCode()) && write(P[1], (Code + Code).data(), 8) == 8, "a good code");
			Check(Until(8, [&] { return Net.GetPeople().Num() == Games; }), "everybody here");
			Check(Until(8, [&] { int N = 0; for (const FRacePerson& X : Net.GetPeople()) N += X.bReady; return N == Games - 1; }), "everybody ready");
			Check(Until(8, [&] { return Net.GetPeople().Num() == 2; }), "one left after two went");
			Net.Leave();
			_exit(0);
		}
		if (I == 1)
		{
			// From the list
			Link->Look(true);
			Check(Until(4, [&] { return Link->Nearby().Num() == 1; }), "one race nearby");
			const IRaceLink::FOpenRace R = Link->Nearby()[0];
			std::printf("nearby: %s \"%s\" with %d\n", TCHAR_TO_UTF8(*R.Code), TCHAR_TO_UTF8(*R.About), R.People); std::fflush(stdout);
			Net.Join(Link, Me, R.Code);
		}
		else if (I == 2) { char C[5] = {}; Check(read(P[0], C, 4) == 4, "a code"); Net.Join(Link, Me, FString(C).ToLower()); }
		else { usleep(300000); Net.Join(Link, Me, TEXT("127.0.0.1")); } // the host is the first to take a port, so it's the first one
		Check(Until(6, [&] { return Net.GetState() == FRaceNet::EState::Lobby && Net.GetPeople().Num() == Games; }), "in the lobby with everybody");
		// Everybody hears everybody, and not only the host.
		Check(Until(4, [&] { int N = 0; for (const FRacePerson& X : Net.GetPeople()) N += Net.PingOf(X.Slot) >= 0.f; return N == Games - 1; }), "in touch with everybody");
		for (const FRacePerson& X : Net.GetPeople()) for (const FRacePerson& Y : Net.GetPeople()) Check(&X == &Y || X.Name != Y.Name, "told apart");
		if (I == 1) { for (const FRacePerson& X : Net.GetPeople()) std::printf("  %d %s at %s, %.1f ms\n", X.Slot, TCHAR_TO_UTF8(*X.Name), TCHAR_TO_UTF8(*X.Address), Net.PingOf(X.Slot)); std::fflush(stdout); }
		Net.SetReady(true);
		Until(I == 3 ? 3.5 : 2., [] { return false; });
		if (I < 3) { Net.Leave(); _exit(0); }
		Check(Until(4, [&] { return Net.GetPeople().Num() == 1 && Net.IsHost(); }), "the host now");
		FRealHome Late; Late.Look(true);
		Check(Until(4, [&] { Late.Tick(); return Late.Nearby().Num() == 1; }) && Late.Nearby()[0].Code == Net.GetCode() && Late.Nearby()[0].People == 1, "still found by others, under the same code");
		// And by address, although it isn't the first door there any more.
		FRaceNet& Net2 = *new FRaceNet; TSharedRef<FRaceHomeLink> Link2 = MakeShared<FRealHome>();
		Net2.Join(Link2, Me, TEXT("127.0.0.1"));
		Check(Until(4, [&] { Link2->Tick(); Net2.Tick(); return Net2.GetState() == FRaceNet::EState::Lobby && Net.GetPeople().Num() == 2; }), "joined at the address of somebody who became the host");
		_exit(0);
	}
	int Bad = 0;
	for (const pid_t K : Kids) { int C = 0; waitpid(K, &C, 0); Bad += C != 0; }
	std::puts(Bad ? "home network: FAILED" : "home network: all good");
	return Bad ? 1 : 0;
}

/** Races over Epic's service, against a stand-in for it. Only there after `make epic`, see epic/Service.cpp. */
__attribute__((weak)) int PlayEpic();

/** The pages for racing with friends, with made-up friends, for the pictures of race_club_screens.py. */
void DrawTogether(SMenuScreens& M, const std::function<void(const char*)>& Save)
{
	struct FNoLink : IRaceLink
	{
		virtual FString Name() const override { return TEXT("Home network"); }
		virtual void Host() override {} virtual void Join(const FString&) override {} virtual void Stop() override {}
		virtual EState State() const override { return EState::Open; }
		virtual FString GetCode() const override { return TEXT("WXKB"); }
		virtual FString HostAddress() const override { return FString(); }
		virtual void Send(const FString&, const TArray<uint8>&) override {}
		virtual bool Receive(FString&, TArray<uint8>&) override { return false; }
	};
	FRaceNet& Net = FRaceNet::Get();
	M.Open(EMenu::Races); M.OpenTogether(); Save("80-friends");
	FRacePerson Me; Me.Name = TEXT("Nana Nitro"); Me.Driver = "NanaNitro"; Me.Car = "Buggy"; Me.Levels = FCarModel::Levels(2);
	Net.Host(MakeShared<FNoLink>(), Me, FRaceNet::Usual()); ++GFrameCounter; Net.Tick();
	const struct { const char* Who; const char* Name; const char* Car; bool bReady; } Friends[] = { { "BigTuna", "Big Tuna", "MonsterTruck", true }, { "NanaNitro", "Nana Nitro 2", "Buggy", false } };
	for (const auto& F : Friends) { FRacePerson P = Me; P.Slot = Net.People.Num(); P.Key = uint32(P.Slot); P.Name = F.Name; P.Driver = F.Who; P.Car = F.Car; P.bReady = F.bReady; Net.People.Add(P); Net.Talks.Add(P.Slot).Heard = Net.Link->Now(); Net.Talks[P.Slot].Trip = 0.021 * P.Slot; }
	Save("81-lobby");
	// Eight of them start, for the page after the race. See EndTogether.
	for (const char* Who : { "BigTuna", "NanaNitro", "BigTuna", "NanaNitro", "BigTuna" }) { FRacePerson P = Me; P.Slot = Net.People.Num(); P.Key = uint32(P.Slot); P.Driver = Who; P.Name = FString::Printf(TEXT("Friend %d"), P.Slot); Net.People.Add(P); Net.Talks.Add(P.Slot).Heard = Net.Link->Now() + 1e6; }
	Net.Start();
}

/** The race of DrawTogether has loaded, and is over at once. bAll: for everybody, or some still drive. */
void EndTogether(ARaceDirector* Race, bool bAll)
{
	int32 n = 0;
	Race->Phase = ERacePhase::Done; Race->DoneAge = 3.f; Race->Clock = 130.f; Race->FirstFinish = 110.f;
	for (FRacer& X : Race->Racers) { ++n; X.bFinished = bAll ? n != 3 : n % 3 != 0; X.bGone = n == 4; X.bLeft = n == 5; X.Time = X.bFinished ? 110.f + n * 1.7f : 0.f; X.Spot.S = 900.f; }
	Race->FirstFinish = bAll ? 60.f : 110.f;
}

int PlayNet(const std::string& Repo, const std::string& Maps, const std::string& Map, const std::vector<std::string>& Args)
{
	FWishes W;
	for (const std::string& A : Args) { const size_t E = A.find('='); if (E == std::string::npos) { std::printf("not a wish: %s\n", A.c_str()); return 1; } W.L[A.substr(0, E)] = A.substr(E + 1); }
	const int Players = std::max(1, std::min(int(W.Num("players", 2)), 16));
	const std::string Out = W.Text("out", "saved") + "/";
	FStage::Wake(Repo);
	FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
	if (Map == "home") return PlayHome();
	if (Map == "epic") { if (PlayEpic) return PlayEpic(); std::puts("build it with make epic first"); return 1; }
	if (!FStage::LoadMap(Maps, FString(Map.c_str()))) { std::puts("no such map"); return 1; }
	std::vector<std::vector<int>> S(size_t(Players), std::vector<int>(size_t(Players), -1));
	for (int A = 0; A < Players; ++A) for (int B = A + 1; B < Players; ++B)
	{
		int P[2]; if (socketpair(AF_UNIX, SOCK_SEQPACKET, 0, P)) { std::perror("socketpair"); return 1; }
		S[size_t(A)][size_t(B)] = P[0]; S[size_t(B)][size_t(A)] = P[1];
	}
	mkdir(Out.c_str(), 0777); std::fflush(stdout); std::fflush(stderr);
	std::vector<pid_t> Kids;
	for (int I = 0; I < Players; ++I)
	{
		const pid_t P = fork();
		if (P < 0) { std::perror("fork"); return 1; }
		if (P) { Kids.push_back(P); continue; }
		for (int A = 0; A < Players; ++A) if (A != I) for (const int F : S[size_t(A)]) if (F >= 0) close(F);
		FHarnessFiles::Saved = Out + std::to_string(I) + "/"; mkdir(FHarnessFiles::Saved.c_str(), 0777);
		if (!std::freopen((FHarnessFiles::Saved + "log.txt").c_str(), "w", stderr)) _exit(3);
		const int Code = PlayOne(W, Map, I, Players, S[size_t(I)]);
		std::fflush(nullptr); _exit(Code);
	}
	for (const auto& L : S) for (const int F : L) if (F >= 0) close(F);
	int Bad = 0;
	for (size_t i = 0; i < Kids.size(); ++i) { int C = 0; waitpid(Kids[i], &C, 0); if (!WIFEXITED(C) || WEXITSTATUS(C)) { std::printf("player %zu ended with %d\n", i, WIFEXITED(C) ? WEXITSTATUS(C) : -WTERMSIG(C)); ++Bad; } }
	return Bad ? 1 : 0;
}
