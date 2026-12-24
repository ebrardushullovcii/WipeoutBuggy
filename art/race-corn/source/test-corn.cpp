// Runs the game's own rule for open shortcuts (Game/Source/WipeoutBuggy/RaceCorn.h) on this race's corn, without Unreal. From race-corn, after an export (see the README):
//   gzip -dc data/corn-cells.bin.gz > work/corn.bin
//   python -c "import json; [print(*(v for p in c['points'] for v in p[:2])) for c in json.load(open('work/race_ShortCut/layout.json'))['route']['cuts']]" > work/cuts.txt
//   g++ -std=c++20 -O2 -Wall -Wextra source/test-corn.cpp -o work/test-corn && work/test-corn work/corn.bin work/cuts.txt
#include "../../../Game/Source/WipeoutBuggy/RaceCorn.h"
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <sstream>
#include <string>

static int Wrong = 0;
static void Check(bool bOk, const char* What, double Is) { std::printf("%-58s %6.2f  %s\n", What, Is, bOk ? "ok" : "WRONG"); Wrong += !bOk; }

int main(int, char** Files)
{
	std::ifstream In(Files[1], std::ios::binary);
	const std::vector<char> Raw((std::istreambuf_iterator<char>(In)), {});
	int32_t Head[6]; std::memcpy(Head, Raw.data() + 4, sizeof(Head));
	const uint8_t* Grows = reinterpret_cast<const uint8_t*>(Raw.data()) + 28;
	FCornLanes Corn; Corn.Lay(Head[1], Head[2], Head[4] / 100.f, Head[5] / 100.f);
	FRaceLanes Lanes;
	Check(Lanes.Open(Corn, 0) == 1.f, "a race without corn: every shortcut is open", Lanes.Open(Corn, 0));

	std::vector<std::vector<float>> Ways;
	std::ifstream Cuts(Files[2]);
	for (std::string Line; std::getline(Cuts, Line);) { std::istringstream S(Line); Ways.emplace_back(std::istream_iterator<float>(S), std::istream_iterator<float>()); Lanes.Add(Corn, Grows, Ways.back()); }
	Check(Lanes.Num() == 4, "shortcuts", Lanes.Num());

	// A car that goes through U metres beside the middle
	const auto Go = [&](int Lane, float U) { const std::vector<float>& W = Ways[Lane]; for (size_t k = 0; k + 3 < W.size(); k += 2)
	{
		const float Dx = W[k + 2] - W[k], Dy = W[k + 3] - W[k + 1], L = std::hypot(Dx, Dy), X = Dy / L * U, Y = -Dx / L * U;
		Corn.Mow(W[k] + X, W[k + 1] + Y, W[k + 2] + X, W[k + 3] + Y, RaceCorn.LaneWidth / 2);
	} };
	for (int c = 0; c < 2; ++c)
	{
		std::printf("Shortcut %d\n", c + 1);
		Check(Lanes.Open(Corn, c) == 0.f, "nobody has been here: rivals stay on the road", Lanes.Open(Corn, c));
		Go(c, 0.f);
		Check(Lanes.Open(Corn, c) >= RaceCorn.Share, "one car through the middle opens it", Lanes.Open(Corn, c));
		Check(Lanes.Open(Corn, c) == Lanes.Open(Corn, c + 2), "and in lap 2 it is the same lane", Lanes.Open(Corn, c + 2));
		Corn.StandUp();
		Go(c, 1.f);
		Check(Lanes.Open(Corn, c) >= RaceCorn.Share, "1 m beside the middle is enough, too", Lanes.Open(Corn, c));
		Corn.StandUp();
		Go(c, 2.f);
		std::printf("%-58s %6.2f  close to the limit\n", "2 m beside it", Lanes.Open(Corn, c));
		Corn.StandUp();
		Go(c, 7.f);
		Check(Lanes.Open(Corn, c) < RaceCorn.Share, "7 m beside it isn't", Lanes.Open(Corn, c));
		Corn.StandUp();
	}
	Lanes.OpenAll(Corn, RaceCorn.LaneWidth / 2);
	Check(Lanes.Open(Corn, 0) >= RaceCorn.Share && Lanes.Open(Corn, 3) >= RaceCorn.Share, "F1, flatten all shortcuts", Lanes.Open(Corn, 3));
	std::puts(Wrong ? "SOMETHING IS WRONG" : "all good");
	return Wrong;
}
