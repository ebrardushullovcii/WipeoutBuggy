// Two games of tower defense played by two robots over a made-up network, in one process and on a clock of their own. See docs/tower-defense-together.md.
// play tidefriends                               everything: good and bad connections, coming in late, leaving, wrong bytes, and computers that calculate a little differently
// play tidefriends one <ms one way> <ms uneven> <share lost> <minutes> [seed]
#include "CoreMinimal.h"
#include "TideFriends.h"
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <random>
#include <string>

namespace
{
	struct FAir
	{
		struct FPacket { double At; int To; FString From; TArray<uint8> Bytes; };
		std::vector<FPacket> Way;
		std::mt19937 Dice;
		double Time = 0., Delay = 0., Uneven = 0., Lost = 0., Wrong = 0., CutFrom = 1e18, CutTo = 1e18;
		double Roll() { return std::uniform_real_distribution<double>(0, 1)(Dice); }
	};
	struct FAirLink : IRaceLink
	{
		FAir& Air; int I; EState Is = EState::Off;
		FAirLink(FAir& A, int N) : Air(A), I(N) {}
		virtual FString Name() const override { return TEXT("Air"); }
		virtual double Now() const override { return Air.Time + 100. + I * 77.7; }
		virtual void Host() override { Is = EState::Open; }
		virtual void Join(const FString&) override { Is = EState::Open; }
		virtual void Stop() override { Is = EState::Off; }
		virtual EState State() const override { return Is; }
		virtual FString GetCode() const override { return TEXT("TEST"); }
		virtual FString HostAddress() const override { return TEXT("p0"); }
		virtual void Send(const FString& To, const TArray<uint8>& Bytes) override
		{
			if (Bytes.Num() > MostBytes) { std::printf("a packet of %d bytes is too big\n", Bytes.Num()); std::abort(); }
			if (Air.Roll() < Air.Lost || (Air.Time >= Air.CutFrom && Air.Time < Air.CutTo) || To.Len() < 2) return;
			TArray<uint8> B = Bytes;
			if (Air.Roll() < Air.Wrong) for (int n = 0; n < 3; ++n) B[int(Air.Dice() % unsigned(B.Num()))] = uint8(Air.Dice());
			Air.Way.push_back({ Air.Time + std::max(0., Air.Delay + (Air.Roll() * 2 - 1) * Air.Uneven), FCString::Atoi(*To.Mid(1)), FString::Printf(TEXT("p%d"), I), B });
		}
		virtual bool Receive(FString& From, TArray<uint8>& Bytes) override
		{
			if (Is != EState::Open) return false;
			size_t Best = Air.Way.size();
			for (size_t i = 0; i < Air.Way.size(); ++i) if (Air.Way[i].To == I && Air.Way[i].At <= Air.Time && (Best == Air.Way.size() || Air.Way[i].At < Air.Way[Best].At)) Best = i;
			if (Best == Air.Way.size()) return false;
			From = Air.Way[Best].From; Bytes = Air.Way[Best].Bytes;
			Air.Way.erase(Air.Way.begin() + long(Best));
			return true;
		}
	};
	/** A player who isn't good at it, but never stops. */
	struct FRobot
	{
		FTideFriends Net; Tide::Match G; std::mt19937 Dice; double Next = 2., WheelTo = -1., Breath = 0.; int Did = 0, Refused = 0;
		Tide::Point Car; bool bHadCar = false; double Jump = 0., JumpSum = 0.; int Jumps = 0;
		int Do(const Tide::Order& O) { const int R = Net.Do(G, O); R < 0 ? ++Refused : ++Did; return R; }
		void Act(double T)
		{
			using Tide::Order;
			if (G.Towers.empty() || G.Finished()) return;
			Order O;
			if (WheelTo > T)
			{
				O.What = Order::Steer; const double Go = std::sin(T * 1.3 + Net.Seat) + .3 * std::sin(T * 7.1);
				O.A = int(100 + 27 * std::sin(T)) * 256 + (std::fmod(T, 7.) < 1. ? 1 : 0); O.B = int(127 * std::clamp(Go, -1., 1.));
				Net.Do(G, O);
			}
			else if (WheelTo > 0.) { O.What = Order::Park; Do(O); WheelTo = -1.; }
			if (T < Next) return;
			Next = T + .25 + (Dice() % 100) * .01;
			if (G.Choosing()) { O.What = Order::Take; O.A = int(Dice() % 3); Do(O); return; }
			if (const int Tier = G.TalentWaiting(Net.Seat); Tier >= 0) { O.What = Order::Talent; O.A = Tier; O.B = int(Dice() % 2); Do(O); return; }
			if (G.State == Tide::Phase::Ready && (Breath += 1.) > 6.) { Breath = 0.; O.What = Order::Send; Do(O); return; }
			const int What = int(Dice() % 12);
			if (What < 4)
			{
				O.What = Order::Build; O.A = int(Dice() % Tide::Kinds);
				const Tide::Trail& R = G.Roads[Dice() % G.Roads.size()];
				const float Along = R.Length * (.3f + .5f * float(Dice() % 100) * .01f);
				O.At = R.At(Along) + R.Side(Along) * (Dice() % 2 ? 95.f : -95.f);
				if (G.Ground(O.At) == Tide::Site::Clear) Do(O);
			}
			else if (What < 8 && G.Built()) { O.What = Order::Upgrade; O.At = G.Towers[Dice() % size_t(G.Built())].Pos; O.A = int(Dice() % 8 == 0); Do(O); }
			else if (What == 8 && G.Built()) { O.What = Order::Plan; O.At = G.Towers[Dice() % size_t(G.Built())].Pos; O.A = 0; O.B = 5; Do(O); }
			else if (What == 9) { if (!G.Parcels.empty()) { O.What = Order::Go; O.At = G.Parcels[0].Pos; Do(O); } else WheelTo = T + 6.; }
			else if (What == 10 && G.State == Tide::Phase::Ready && Dice() % 3 == 0) { O.What = Order::Undo; Do(O); }
			else if (What == 11) { O.What = Dice() % 2 ? Order::Backwash : Order::Use; O.B = 1; Do(O); if (Dice() % 6 == 0) { O.What = Order::Speed; O.A = 1 + int(Dice() % 3); Do(O); } }
			if (Dice() % 40 == 0) { O = Order(); O.What = Order::Pause; O.A = Net.IsPaused() ? 0 : 1; Do(O); }
			else if (Net.IsPaused() && Dice() % 4 == 0) { O = Order(); O.What = Order::Pause; Do(O); }
		}
		void Frame(double T, double Dt)
		{
			Net.Poll(G);
			Act(T);
			if (G.Towers.empty()) return;
			const bool bStands = Net.IsPaused() || G.Finished() || G.Choosing() || (G.State == Tide::Phase::Ready && (G.TalentWaiting(0) >= 0 || G.TalentWaiting(1) >= 0));
			const int H = G.Hired(Net.Seat);
			// Nobody is at the wheel faster than the clock.
			bool bWheel = false; for (const auto& S : G.Towers) bWheel |= S.bWheel;
			if (!bStands || Net.IsGuest()) Net.Advance(G, Dt, bWheel ? 1 : Net.Speed());
			if (H >= 0 && G.Hired(Net.Seat) >= 0)
			{
				const Tide::Structure& C = G.Towers[size_t(G.Hired(Net.Seat))];
				if (bHadCar && C.bWheel && !bStands)
				{
					// How far it went in this picture, without what its speed accounts for.
					const double Odd = std::max(0., double(Tide::Distance(C.Pos, Car)) - std::abs(C.Pace) * Dt * 1.05);
					Jump = std::max(Jump, Odd); JumpSum += Odd; ++Jumps;
				}
				Car = C.Pos; bHadCar = true;
			}
			for (auto& E : G.Effects) E.bHeard = true;
		}
	};
	struct FCase { const char* Name; double Delay = 0., Uneven = 0., Lost = 0.; double Minutes = 6.; double Comes = 1.; double HostGoes = 1e9, GuestGoes = 1e9; double Wrong = 0., Drift = 0.; double CutFrom = 1e18, CutTo = 1e18; double Fps[2] = { 60., 60. }; };

	bool Play(const FCase& C, unsigned Seed, bool bSay = true)
	{
		FAir Air; Air.Dice.seed(Seed); Air.Delay = C.Delay * .001; Air.Uneven = C.Uneven * .001; Air.Lost = C.Lost; Air.Wrong = C.Wrong; Air.CutFrom = C.CutFrom; Air.CutTo = C.CutTo;
		auto A = std::make_unique<FRobot>(), B = std::make_unique<FRobot>();
		A->Dice.seed(Seed * 3 + 1); B->Dice.seed(Seed * 5 + 2);
		A->G.Tune.Income = 1.5f; A->G.Tune.Invincible = true;
		A->G.Begin(int(Seed % Tide::Maps), 1, 0, Seed); A->G.Hire(int(Seed % 9), A->G.Door());
		A->Net.Host(MakeShared<FAirLink>(Air, 0), TEXT("Tower defense"));
		double NextA = 0., NextB = C.Comes; bool bHost = true, bGuest = false, bCame = false, bGood = true, bLeft = false;
		double Behind = 0., Most = 0., Lag = 0.; int N = 0; int64 Out[2] = {};
		for (double T = 0.; T < C.Minutes * 60.;)
		{
			T = std::min(bHost ? NextA : 1e18, bGuest || !bCame ? NextB : 1e18); if (T > 1e17) break;
			Air.Time = T;
			if (!bCame && T >= C.Comes) { bCame = bGuest = true; B->Net.Join(MakeShared<FAirLink>(Air, 1), TEXT("TEST"), int(Seed % 9)); }
			if (bHost && T >= NextA)
			{
				if (T > C.HostGoes) { A->Net.Leave(); bHost = false; continue; }
				A->Frame(T, 1. / C.Fps[0]); NextA = T + 1. / C.Fps[0];
				Out[0] = A->Net.Counts.BytesOut;
				if (A->G.Finished()) break;
			}
			if (bGuest && T >= NextB)
			{
				if (T > C.GuestGoes) { B->Net.Leave(); bGuest = false; bLeft = true; continue; }
				B->Frame(T, 1. / C.Fps[1]); NextB = T + 1. / C.Fps[1];
				// A computer that rounds differently: everybody stands a hair beside where they should.
				if (C.Drift > 0. && B->Net.IsGuest() && !B->Net.Truth.Pack.empty() && Air.Roll() < .2) { auto& U = B->Net.Truth.Pack[Air.Dice() % B->Net.Truth.Pack.size()]; U.Along = std::max(0.f, U.Along + float(C.Drift)); U.Health *= 1.f + float(C.Drift) * .01f; }
				if (B->Net.IsGuest() && B->Net.Counts.Behind > 0.) { Behind += B->Net.Counts.Behind; Most = std::max(Most, B->Net.Counts.Behind); Lag += B->Net.Counts.Lag; ++N; }
				Out[1] = B->Net.Counts.BytesOut;
				if (B->Net.State() == FTideFriends::EState::Failed) { std::printf("  the guest gave up: %s\n", TCHAR_TO_UTF8(*B->Net.Problem())); bGood = false; break; }
			}
		}
		const auto& Ca = A->Net.Counts; const auto& Cb = B->Net.Counts;
		const double Span = C.Minutes * 60.;
		if (bHost && bGuest)
		{
			// Everything that was still on the way arrives, and then both have to be the very same game.
			A->WheelTo = B->WheelTo = -1.; A->Next = B->Next = 1e18;
			Tide::Order Stop; Stop.What = Tide::Order::Pause; Stop.A = 1; A->Net.Do(A->G, Stop); Air.Lost = Air.Wrong = 0.; Air.CutFrom = 1e18;
			for (int i = 0; i < 600; ++i) { Air.Time += 1. / 60.; A->Frame(Air.Time, 1. / 60.); B->Frame(Air.Time, 1. / 60.); }
			const bool bSame = A->Net.Step() == B->Net.Step() && Tide::Snapshot::Sum(A->G) == Tide::Snapshot::Sum(B->Net.Real(B->G));
			if (!bSame && C.Drift <= 0.) { std::printf("  they ended in different games: step %u and %u\n", A->Net.Step(), B->Net.Step()); bGood = false; }
			if (C.Drift <= 0. && C.Wrong <= 0. && Cb.Apart) { std::printf("  they came apart %lld times\n", (long long)Cb.Apart); bGood = false; }
			if (A->G.Seats != 2 || B->G.Hired(1) < 0) { std::printf("  somebody has no driver\n"); bGood = false; }
		}
		if (!bHost) { if (B->Net.IsGuest() || B->G.Seats != 1 || B->G.Hired(0) < 0 || B->G.Time < C.HostGoes * .3) { std::printf("  the guest didn't go on alone\n"); bGood = false; } }
		if (bLeft) { if (A->G.Seats != 1 || A->Net.State() != FTideFriends::EState::Open) { std::printf("  the host didn't go on alone\n"); bGood = false; } }
		if (bSay) std::printf("%s %-34s wave %2d, %2d towers, did %3d+%3d | behind %3.0f ms, at most %4.0f | from click to both %3.0f ms | car odd %4.1f cm, at most %4.0f (host %4.1f, %4.0f) | sent %4.1f and %4.1f kbit/s | whole games %lld, apart %lld\n", bGood ? "good" : "BAD ", C.Name, std::max(A->G.Wave, B->G.Wave), std::max(A->G.Built(), B->G.Built()), A->Did, B->Did,
			N ? Behind / N * 1000. : 0., Most * 1000., N ? Lag / N * 1000. : 0., B->Jumps ? B->JumpSum / B->Jumps * 12. : 0., B->Jump * 12., A->Jumps ? A->JumpSum / A->Jumps * 12. : 0., A->Jump * 12., Out[0] * 8. / Span / 1000., Out[1] * 8. / Span / 1000., (long long)Ca.Whole, (long long)Cb.Apart);
		std::fflush(stdout);
		return bGood;
	}
}

int TestTideFriends(const std::vector<std::string>& W)
{
	if (W.size() >= 5 && W[0] == "one")
	{
		FCase C{ "one" }; C.Delay = std::atof(W[1].c_str()); C.Uneven = std::atof(W[2].c_str()); C.Lost = std::atof(W[3].c_str()); C.Minutes = std::atof(W[4].c_str());
		return Play(C, W.size() > 5 ? unsigned(std::atoi(W[5].c_str())) : 1) ? 0 : 1;
	}
	std::vector<FCase> All = {
		{ "No delay at all" }, { "At home", 2., 1. }, { "Same city", 17., 3. }, { "Same country", 33., 6. }, { "Across Europe", 58., 8. }, { "Bad Wi-Fi", 49., 25., .05 }, { "Across the Atlantic", 82., 10., .01 }, { "Terrible", 120., 40., .1 } };
	FCase C{ "Comes in the middle of the game", 33., 6. }; C.Comes = 170.; All.push_back(C);
	C = { "The host leaves", 33., 6. }; C.HostGoes = 200.; All.push_back(C);
	C = { "The guest leaves", 33., 6. }; C.GuestGoes = 200.; All.push_back(C);
	C = { "Nothing gets through for 4 s", 33., 6. }; C.CutFrom = 100.; C.CutTo = 104.; All.push_back(C);
	C = { "Slow guest, 25 pictures a second", 33., 6. }; C.Fps[1] = 25.; All.push_back(C);
	C = { "Slow host, 20 pictures a second", 33., 6. }; C.Fps[0] = 20.; All.push_back(C);
	C = { "Every 50th packet has wrong bytes", 33., 6. }; C.Wrong = .02; All.push_back(C);
	C = { "Computers that round differently", 33., 6. }; C.Drift = .001; All.push_back(C);
	int Bad = 0; unsigned Seed = 1;
	for (const FCase& One : All) { Bad += !Play(One, Seed); ++Seed; }
	std::printf("%s\n", Bad ? "SOMETHING IS WRONG" : "all good");
	return Bad ? 1 : 0;
}
