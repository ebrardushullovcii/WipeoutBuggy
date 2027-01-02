// Everything about islands that players draw: drawing, help, codes, and that no code can break the game.
//   bash harness/tide/check.sh builds it with the rest. By itself: maker [codes=6000] [games=60]
//   maker show    writes a picture of every ready-made island and some surprises as text
#include "TideMaker.h"
#include "TideShape.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <set>
#include <string>

using namespace Tide;
static int Bad = 0;
static void Must(bool bGood, const std::string& What) { if (!bGood) { ++Bad; std::printf("BAD  %s\n", What.c_str()); } }

/** Codes that are out there. They have to give the same island for ever: never change one, only add more. */
struct Golden { const char* Code; const char* Name; int Roads, Corners, Water, Waves; };
static const Golden Old[] = {
#include "maker_codes.inc"
};

static void Sound(const Draft& D, const std::string& Who)
{
	// Everything the game does with an island as soon as it's there
	Install(D);
	const Island& I = Islands[Homemade];
	Must(!I.Roads.empty() && I.Roads.size() == Reliefs[Homemade].Corners.size(), Who + ": hills for every road");
	Must(std::isfinite(I.Health) && I.Health > 0, Who + ": health");
	for (size_t R = 0; R < I.Roads.size(); ++R) Must(I.Roads[R].size() == Reliefs[Homemade].Corners[R].size() && I.Roads[R].size() >= 2, Who + ": corners");
	Shape S; S.Lay(Homemade);
	for (const auto& C : S.Climb) for (const float H : C) if (!std::isfinite(H) || H < -5 || H > 60) { Must(false, Who + ": a height of " + std::to_string(H)); break; }
	Match G; G.Begin(Homemade, D.Get(Dial::Hard));
	Must(G.Fresh(), Who + ": nothing has come yet, whatever wave it begins with"); ++G.Wave; Must(!G.Fresh(), Who + ": and after the first one it has"); --G.Wave;
	if (!D.bSquares) { Draft Missed = D; Missed.bProven = true; Must(!Mark(Missed, { -500, -500 }, 0) && !Missed.bSquares && Missed.Squares.empty() && Missed.bProven, Who + ": a press beside the island changes nothing"); }
	Must(G.Life == D.Get(Dial::Lives), Who + ": lives"); Must(G.Wave == D.Get(Dial::First) - 1, Who + ": first wave"); Must(G.Coins >= 0, Who + ": coins");
	for (size_t Q = 0; Q < I.Squares.size(); ++Q) if (!D.bSquares) Must(G.Free(int(Q)), Who + ": nobody can build on a square");
	for (int W = OwnFirst; W <= OwnWaves + 30; W += W > 60 ? 7 : 1)
	{
		const Set& Next = WaveAt(W, Homemade); int Count = 0;
		for (const Group& T : Next.Groups) { Count += T.Count; Must(T.Type >= 0 && T.Type < Riders && T.Count > 0 && T.Gap > 0, Who + ": wave " + std::to_string(W)); }
		Must(Count > 0 && Count < 420 && Next.Name && *Next.Name, Who + ": wave " + std::to_string(W) + " has " + std::to_string(Count));
	}
}
/** Somebody who builds at random and lets it run, to see that nothing breaks. */
static void Quick(const Draft& D, unsigned Seed, const std::string& Who, int Most)
{
	std::mt19937 Dice(Seed); Match G; Install(D); G.Begin(Homemade, D.Get(Dial::Hard), 0, Seed);
	for (int Step = 0; Step < Most && !G.Finished(); ++Step)
	{
		if (Dice() % 40 == 0) G.Build(int(Dice() % Kinds), { 128.f + float(Dice() % 1225), 178.f + float(Dice() % 735) });
		if (Dice() % 60 == 0 && !G.Towers.empty()) G.Upgrade(int(Dice() % G.Towers.size()), int(Dice() % 2));
		if (G.Choosing()) G.Take(int(Dice() % 3));
		if (G.State == Phase::Ready && Dice() % 8 == 0) G.Send();
		G.Advance(.1f);
		if (!std::isfinite(G.Time) || G.Life < 0 || G.Pack.size() > 3000) { Must(false, Who + ": the game broke"); return; }
		for (const Structure& T : G.Towers) if (T.Star < 0) { Must(!(G.Rule().Banned >> T.Type & 1), Who + ": a tower that isn't allowed"); Must(T.Top() <= G.Rule().Roof, Who + ": a step too high"); }
	}
}
static std::string Broken(std::string C, std::mt19937& Dice)
{
	static const char L[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
	for (int K = 1 + int(Dice() % 4); K > 0 && !C.empty(); --K) switch (Dice() % 7)
	{
	case 0: C[Dice() % C.size()] = L[Dice() % 62]; break;
	case 1: C.erase(Dice() % C.size(), 1 + Dice() % 9); break;
	case 2: C.insert(Dice() % C.size(), std::string(1 + Dice() % 5, L[Dice() % 62])); break;
	case 3: C.resize(Dice() % C.size()); break;
	case 4: C[Dice() % C.size()] = char(Dice() % 256); break;
	case 5: std::swap(C[Dice() % C.size()], C[Dice() % C.size()]); break;
	default: C += C.substr(Dice() % C.size()); break;
	}
	return C;
}
// The same as in TideMakerCode.cpp, to make codes with a good check sum and nonsense inside.
static std::string Signed(std::vector<uint8_t> Inside, int Version = 1)
{
	static const char L[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"; static const int Chars[9] = { 0, 2, 3, 5, 6, 7, 9, 10, 11 };
	std::vector<uint8_t> B{ uint8_t(Version), uint8_t(Inside.size() >> 8), uint8_t(Inside.size() & 255) };
	uint32_t H = 2166136261u; for (const uint8_t V : B) { H ^= V; H *= 16777619u; } for (const uint8_t V : Inside) { H ^= V; H *= 16777619u; }
	H = (H ^ H >> 24) & 0xFFFFFF; B.push_back(uint8_t(H >> 16)); B.push_back(uint8_t(H >> 8)); B.push_back(uint8_t(H)); B.insert(B.end(), Inside.begin(), Inside.end());
	std::string Out = "ISLE";
	for (size_t At = 0; At < B.size(); At += 8)
	{
		const size_t N = std::min<size_t>(8, B.size() - At); uint64_t V = 0; for (size_t I = 0; I < N; ++I) V = V << 8 | B[At + I];
		std::string W; W.resize(size_t(Chars[N])); for (size_t I = W.size(); I-- > 0;) { W[I] = L[V % 62]; V /= 62; } Out += W;
	}
	return Out;
}
static std::vector<uint8_t> Inside(const std::string& Code)
{
	static const char L[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"; static const int Bytes[12] = { 0, 0, 1, 2, 2, 3, 4, 5, 5, 6, 7, 8 };
	std::vector<uint8_t> B;
	for (size_t At = 4; At < Code.size(); At += 11) { const std::string W = Code.substr(At, 11); uint64_t V = 0; for (const char C : W) V = V * 62 + uint64_t(std::strchr(L, C) - L); for (int N = Bytes[W.size()], I = N-1; I >= 0; --I) B.push_back(uint8_t(V >> (8 * I))); }
	return { B.begin() + 6, B.end() };
}
/** A drawing with everything in it that a maker can turn. */
static Draft Wild(unsigned Seed)
{
	std::mt19937 Dice(Seed); Draft D = Surprise(Seed);
	for (int I = 0; I < Dials; ++I) if (Dice() % 3 == 0) D.Knob[I] = int(Dice() % DialOf(Dial(I)).Values.size());
	D.bNonstop = Dice() % 4 == 0; D.bBoxes = Dice() % 4 == 0; D.bPure = Dice() % 4 == 0; D.bApart = Dice() % 4 == 0; D.bProven = Dice() % 2;
	if (Dice() % 2) D.Towers = unsigned(Dice()) | 1;
	if (Dice() % 2) D.Invited = unsigned(Dice());
	if (Dice() % 2) D.Kings = unsigned(Dice());
	if (Dice() % 3 == 0) Mark(D, { float(Dice() % 1400), float(Dice() % 900) }, int(Dice() % 7));
	if (Dice() % 2) D.By = "Zoë & Çiçek";
	for (int N = int(Dice() % 3 ? 0 : Dice() % 40); N > 0; --N)
	{
		HandWave W; W.Number = 1 + int(Dice() % 60);
		for (int K = 1 + int(Dice() % 4); K > 0; --K) W.Troops.push_back({ int(Dice() % 4 ? Dice() % GuestKinds : 32 + Dice() % ChiefKinds), 1 + int(Dice() % 60), int(Dice() % 8), int(Dice() % 8) });
		D.ByHand.push_back(W);
	}
	Mend(D);
	return D;
}

int main(int N, char** Args)
{
	if (N > 1 && !std::strcmp(Args[1], "golden"))
	{
		// For a new version of the codes only: lines to put at the end of maker_codes.inc
		for (const unsigned S : { 0u, 1u, 2u, 3u }) { const Draft D = S ? Wild(S * 77) : Pattern(0); std::printf("{ \"%s\", \"%s\", %d, %d, %d, %d },\n", WriteCode(D).c_str(), D.Name.c_str(), int(D.Roads.size()), int(D.Roads[0].size()), int(D.Water.size()), D.Get(Dial::Waves)); }
		return 0;
	}
	const int Codes = N > 1 ? std::atoi(Args[1]) : 6000, Games = N > 2 ? std::atoi(Args[2]) : 60;
	// Ready-made and surprising ones
	size_t Longest = 0;
	for (int I = 0; I < Patterns; ++I)
	{
		const Draft D = Pattern(I); const std::string Who = PatternNames[I].Name;
		for (const Worry& W : Worries(D)) { std::printf("note %s: %s\n", Who.c_str(), W.Text); Must(!W.bStops, Who + " can't be played"); }
		Must(D.Name == Who, Who + ": its name"); Must(HappeningFits(D, D.Happens), Who + ": its event"); Must(WriteCode(D).size() < 220, Who + ": a long code"); Sound(D, Who); Quick(D, unsigned(I), Who, 6000);
		std::printf("     %-18s road %5.0f  room %2d  squares %d  code %3d letters\n", Who.c_str(), double([&] { Trail T; T.Lay(D.Roads[0]); return T.Length; }()), RoomFor(D), int(Islands[Homemade].Squares.size()), int(WriteCode(D).size()));
	}
	// Every rule and every event, where they fit and where they don't
	for (int L = 0; L < HabitKinds; ++L) for (int E = 0; E < HappeningKinds; ++E) for (const int I : { 0, 2 })
	{
		Draft D = Pattern(I); D.Law = L; D.Happens = E; const std::string Who = std::string(HabitOf(L).Name) + " with " + HappeningOf(E).Name + " on " + PatternNames[I].Name;
		Draft Back; Must(ReadCode(WriteCode(D), Back) == Reading::Good && Back == D, Who + ": its code"); Install(D);
		Must(CustomOf(Homemade).What == (HabitFits(D, L) ? HabitOf(L).Rule.What : Quirk::None), Who + ": the rule holds"); Must(Events[Homemade].What == (HappeningFits(D, E) ? HappeningOf(E).What : Happens::Nothing), Who + ": the event comes");
		if (E % 3 == 0) Quick(D, unsigned(L * 100 + E), Who, 4000);
	}
	{
		// The view goes with the hills of this drawing, not of the one before.
		Draft D = Pattern(0); D.Law = 3; D.Hills = 3; Install(D); const float High = HeightAt(Homemade, { 700, 200 }); D.Hills = 1; Install(D);
		Must(HeightAt(Homemade, { 700, 200 }) < High - .5f, "the view keeps old hills");
	}
	int Plain = 0; for (unsigned S = 1; S <= 80; ++S) { const Draft D = Surprise(S); Must(Playable(D), "a surprise that can't be played"); Plain += D.Roads[0].size() == Pattern(0).Roads[0].size() && D.Name == Pattern(0).Name; if (S < 25) Sound(D, "surprise " + std::to_string(S)); }
	Must(!Plain, "surprises gave up " + std::to_string(Plain) + " times");

	// Drawing by hand
	{
		std::mt19937 Dice(5);
		const auto Hand = [&Dice](std::vector<Point> Corners) { std::vector<Point> L; for (size_t I = 1; I < Corners.size(); ++I) for (float T = 0; T < 1; T += 9 / std::max(9.f, Distance(Corners[I-1], Corners[I]))) L.push_back(Corners[I-1] + (Corners[I] - Corners[I-1]) * T + Point{ float(Dice() % 7) - 3, float(Dice() % 7) - 3 }); return L; };
		Draft D; D.Roads.clear();
		Must(!Playable(D), "no road can't be played");
		Must(Trace(D, Hand({ {300,400}, {700,300}, {900,700}, {500,800} })) == 0 && D.Roads[0].size() >= 4 && D.Roads[0].size() < 12, "a simple line has " + std::to_string(D.Roads.empty() ? 0 : D.Roads[0].size()) + " corners");
		Must(D.Roads[0][0].X == WestSea, "it begins in the sea");
		Must(Distance(D.Roads[0].back(), { 500, 800 }) < 16, "and the tank stands where it ends");
		Draft B; Trace(B, Hand({ {700,500}, {1000,300}, {1100,700}, {1395,720} })); Must(B.Roads[0][0].X == EastSea && Distance(B.Roads[0].back(), { 700, 500 }) < 16, "drawn from the tank to the sea, it's turned round");
		for (int I = 0, Good = 0; I < DressKinds; ++I) { const Draft K = Known(I); if (!K.Roads.empty()) { ++Good; Must(Playable(K) && Worries(K).empty(), std::string(Dresses[I]) + " can be changed"); } if (I + 1 == DressKinds) Must(Good >= DressKinds - 1, "nearly every island of the game can be changed"); }
		const int Second = Trace(D, Hand({ {1380,300}, {1100,350}, {800,500} })); Must(Second == 1 && D.Roads[1].back().X == D.Roads[0].back().X && D.Roads[1].back().Y == D.Roads[0].back().Y, "a second road ends at the same tank");
		{ Draft C; Trace(C, Hand({ {40,300}, {700,300}, {700,800}, {1200,800} })); Trace(C, Hand({ {1400,560}, {900,560}, {560,560} })); const auto& Long = C.Roads[0]; Must(C.Roads.size() == 2 && C.Roads[1].size() < 7 && Distance(C.Roads[1][C.Roads[1].size()-2], Long[Long.size()-2]) < 1, "a line that stops a little behind a road joins it"); }
		Must(D.Roads[1].size() >= 4, "and runs into the first one");
		const Point Was = D.Roads[1][D.Roads[1].size()-2]; int R = 0, C = 0; Must(CornerAt(D, Was, 20, R, C), "a corner under the hand"); MoveCorner(D, R, C, Was + Point{ 40, 0 });
		for (const auto& Road : D.Roads) for (const Point P : Road) Must(P.X != Was.X || P.Y != Was.Y, "roads that share a corner move together");
		Must(Trace(D, {}) < 0 && Trace(D, { { NAN, 4 }, { 4, INFINITY } }) < 0, "no line, no road");
		for (int T = 0; T < 400; ++T)
		{
			// Scribbles of all kinds, moved and poured over
			Draft S; std::vector<Point> L; for (int I = int(Dice() % 400); I >= 0; --I) L.push_back({ float(Dice() % 2400) - 400, float(Dice() % 1600) - 200 });
			Trace(S, L); if (T % 3 == 0) { std::reverse(L.begin(), L.end()); L.resize(L.size() / 2 + 1); Trace(S, L); Trace(S, L); Trace(S, L, int(Dice() % 3)); }
			for (int I = 0; I < 20; ++I) { const Point P{ float(Dice() % 1900) - 200, float(Dice() % 1400) - 100 }; switch (Dice() % 6) { case 0: MoveCorner(S, int(Dice() % 4) - 1, int(Dice() % 30) - 1, P); break; case 1: AddCorner(S, int(Dice() % 3), P); break; case 2: DropCorner(S, int(Dice() % 3), int(Dice() % 26)); break; case 3: AddWater(S, P, int(Dice() % 3)); break; case 4: DropWater(S, P); break; default: Mark(S, P, int(Dice() % 7)); } }
			if (T % 7 == 0) DropRoad(S, int(Dice() % 3));
			Mend(S); { Draft M = S; Mend(M); Must(M == S, "once mended is mended for good"); }
			if (!S.Roads.empty() && Playable(S)) { Draft Q; const std::string Code = WriteCode(S); Must(ReadCode(Code, Q) == Reading::Good && Q == S, "a scribble comes back from its code"); if (T % 20 == 0) Sound(S, "scribble"); }
		}
	}

	// Codes there and back
	std::vector<std::string> Good;
	for (unsigned S = 1; S <= 400; ++S)
	{
		const Draft D = Wild(S); if (!Playable(D)) continue;
		const std::string C = WriteCode(D); Draft Back; Longest = std::max(Longest, C.size());
		Must(ReadCode(C, Back) == Reading::Good && Back == D && Back.bProven == D.bProven, "code " + std::to_string(S) + " comes back the same");
		Must(WriteCode(Back) == C, "and gives the same code again");
		if (S < 60) { Sound(D, "wild " + std::to_string(S)); }
		Good.push_back(C);
	}
	std::printf("     %d codes of up to %d letters\n", int(Good.size()), int(Longest));
	{
		Draft D; const std::string C = Good[0];
		Must(ReadCode("Play this!! \xF0\x9F\x8F\x9D  " + C + "  it's hard :)", D) == Reading::Good, "a code in the middle of a message");
		std::string Lines; for (size_t I = 0; I < C.size(); ++I) { Lines += C[I]; if (I % 40 == 39) Lines += "\r\n> "; } Must(ReadCode(Lines, D) == Reading::Good, "a code in several lines");
		Must(ReadCode("", D) == Reading::NoCode && ReadCode("hello ISLE of sand", D) != Reading::Good && ReadCode(std::string(300000, 'I'), D) == Reading::NoCode, "no code at all");
		std::string Many; for (int I = 0; I < 60000; ++I) Many += "ISLE"; Must(ReadCode(Many, D) != Reading::Good, "the same word again and again");
		Must(ReadCode(Signed(Inside(C), 2), D) == Reading::Newer, "a code from a newer game"); Must(ReadCode(Signed(Inside(C)), D) == Reading::Good, "the test makes real codes");
		Must(ReadCode("ISLE" + C + " " + C, D) == Reading::Good, "a broken one in front of a good one");
	}
	for (const Golden& G : Old) { Draft D; Must(ReadCode(G.Code, D) == Reading::Good && D.Name == G.Name && int(D.Roads.size()) == G.Roads && int(D.Roads[0].size()) == G.Corners && int(D.Water.size()) == G.Water && D.Get(Dial::Waves) == G.Waves, std::string("an old code: ") + G.Name); if (!D.Roads.empty()) Must(WriteCode(D) == G.Code, std::string("an old code is written the same: ") + G.Name); }

	// Broken and made-up ones
	std::mt19937 Dice(11); int Through = 0, Played = 0;
	for (int I = 0; I < Codes; ++I)
	{
		std::string C = Good[Dice() % Good.size()];
		if (I % 3 == 0) C = Broken(C, Dice);
		else
		{
			// A good check sum, so that the reader itself has to notice
			std::vector<uint8_t> B = Inside(C);
			if (I % 3 == 1) for (int K = 1 + int(Dice() % 6); K > 0; --K) B[Dice() % B.size()] ^= uint8_t(1u << Dice() % 8);
			else { B.resize(8 + Dice() % 700); for (uint8_t& V : B) V = uint8_t(Dice() % 7 ? Dice() : 0); }
			C = Signed(B);
		}
		Draft D = Pattern(0);
		const Reading R = ReadCode(C, D);
		if (R != Reading::Good) { Must(D == Pattern(0), "a bad code leaves everything as it was"); continue; }
		++Through; Draft M = D; Mend(M); Must(M == D && Playable(D), "what gets through is whole");
		if (I % 3 && Played < Games) { ++Played; Sound(D, "made-up " + std::to_string(I)); Quick(D, unsigned(I), "made-up " + std::to_string(I), 5000); }
	}
	std::printf("     %d broken codes: %d were still good islands, %d of them played\n", Codes, Through, Played);
	std::printf(Bad ? "%d things are wrong\n" : "all good\n", Bad);
	return Bad ? 1 : 0;
}
