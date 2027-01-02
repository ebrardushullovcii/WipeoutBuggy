// How much health makes a drawn island as hard as the others: for every island, the health at which the average robot wins about 60% on Medium, next to what its road looks like.
//   S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/fair.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/fair
//   /tmp/fair SEED [games=32]           one surprise. Seeds below 0 are the ready-made ones: -1 is the first
//   Seeds from 1000, 2000 and 3000 on are surprises with a second road that runs into the first one early, in the middle or late.
//   /tmp/fair win SEED [games=100]      how often the robot wins there as it is, on every level
#define main PlayMain
#include "play.cpp"
#undef main
#include "TideMaker.h"
#include <cstdlib>
#include <cstring>

static Draft Which(int Seed)
{
	Draft D = Seed < 0 ? Pattern(-1 - Seed) : Surprise(unsigned(Seed % 1000));
	// From 1000 on: a second road that runs into the first one early, in the middle or late.
	if (Seed >= 1000 && D.Roads.size() == 1)
	{
		const auto R = D.Roads[0]; const size_t Into = std::clamp<size_t>(R.size() * size_t(1 + Seed / 1000) / 5, 1, R.size() - 2); const float Side = R[0].X == WestSea ? EastSea : WestSea;
		std::vector<Point> More{ { Side, R[Into].Y }, { (Side + R[Into].X) / 2, R[Into].Y + (Seed % 2 ? 80.f : -80.f) } }; More.insert(More.end(), R.begin() + std::ptrdiff_t(Into), R.end()); D.Roads.push_back(More); Mend(D);
	}
	if (const char* Law = std::getenv("LAW")) D.Law = std::atoi(Law); // one of the rules from HabitOf
	D.Invited = (1u << GuestKinds) - 1; D.Knob[int(Dial::Waves)] = 6; return D;
}
static int Wins(int Level, int Games, float Health)
{
	Rules Tune; Tune.Health = Health; WaveAt(1, Homemade);
	std::atomic<int> Job{0}, Won{0}; std::vector<std::thread> Crew;
	for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N) Crew.emplace_back([&] { for (int J; (J = Job++) < Games;) Won += Play(Homemade, 1, Level, 8119 + J, Tune).State == Phase::Won; });
	for (auto& T : Crew) T.join();
	return Won;
}
int main(int N, char** Args)
{
	if (N > 2 && !std::strcmp(Args[1], "win"))
	{
		const int Seed = std::atoi(Args[2]), Games = N > 3 ? std::atoi(Args[3]) : 100;
		std::printf("%-22s", Which(Seed).Name.c_str());
		for (int L = 0; L < 3; ++L) { Draft D = Which(Seed); D.Knob[0] = L; D.Knob[1] = L == 0 ? 3 : L == 1 ? 5 : 7; Install(D); std::printf("  level %d: %3d%%", L, 100 * Wins(L, Games, 1) / Games); }
		std::puts("");
		return 0;
	}
	const int Seed = N > 1 ? std::atoi(Args[1]) : 1, Games = N > 2 ? std::atoi(Args[2]) : 32;
	Draft D = Which(Seed); Install(D);
	const float Had = Islands[Homemade].Health;
	float Low = .4f, High = 2.6f;
	for (int Step = 0; Step < 5; ++Step) { const float Try = std::sqrt(Low * High); (Wins(1, Games, Try) * 100 > 60 * Games ? Low : High) = Try; }
	// What a tower in a good place sees of each road
	std::vector<Trail> Roads(D.Roads.size()); float Long = 0, Short = 1.e9f, Sum = 0; for (size_t I = 0; I < Roads.size(); ++I) { Roads[I].Lay(D.Roads[I]); Sum += Roads[I].Length; Long = std::max(Long, Roads[I].Length); Short = std::min(Short, Roads[I].Length); }
	std::vector<float> Sees; Match G; G.Begin(Homemade, 1);
	for (float Y = 180; Y < 914; Y += 24) for (float X = 130; X < 1354; X += 24) if (G.Ground({ X, Y }) == Site::Clear) { float C = 0; for (const Trail& R : Roads) for (float A = 0; A < R.Length; A += 10) C += Distance({ X, Y }, R.At(A)) < 213 ? 10 : 0; Sees.push_back(C); }
	std::sort(Sees.rbegin(), Sees.rend()); const auto Top = [&Sees](size_t K) { float S = 0; K = std::min(K, Sees.size()); for (size_t I = 0; I < K; ++I) S += Sees[I]; return K ? S / float(K) : 0; };
	std::printf("%4d %d %d %5.0f %5.0f %5.0f room %2d sees %4.0f %4.0f %4.0f water %2d had %.2f wants %.3f  event %d\n", Seed, int(Roads.size()), D.bTide, Short, Long, Sum, RoomFor(D), Top(20), Top(80), Top(200), int(D.Water.size()), Had, Had * std::sqrt(Low * High), D.Happens);
	return 0;
}
