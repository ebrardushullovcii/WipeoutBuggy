// Checks for the islands with a rule of their own (TideQuirks.h): that each rule does what its line promises, and that it can't trap a player.
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O2 -pthread -Wshadow -I$S harness/tide/quirks.cpp $(bash harness/tide/rules.sh) -o /tmp/quirks
#include "TideDefense.h"
#include "TideFarIslands.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

using namespace Tide;

static int Bad = 0;
static void Want(bool bOk, const std::string& What) { if (!bOk) { std::printf("FAIL: %s\n", What.c_str()); ++Bad; } }

static int IslandOf(Quirk Q) { for (int I = 0; I < Maps; ++I) if (CustomOf(I).What == Q) return I; return -1; }
/** The clear place nearest to a wish. */
static Point Spot(const Match& G, Point Wish, float Most = 2000)
{
	Point Best{ -1, -1 }; float Near = Most;
	for (float X = 20; X < 1900; X += 10) for (float Y = 180; Y < 912; Y += 10) if (const float D = Distance({ X, Y }, Wish); D < Near && Distance(G.Snap({ X, Y }), { X, Y }) < 1 && G.Ground({ X, Y }) == Site::Clear) { Near = D; Best = { X, Y }; }
	return Best;
}
static Match New(Quirk Q, int Level = 1) { Match G; G.Begin(IslandOf(Q), Level); G.Coins = 100000; return G; }
/** Plays a wave to its end, or as far as the seconds go. Nobody can lose. */
static void Wave(Match& G, float Most = 400)
{
	G.Send();
	for (float T = 0; T < Most && G.State == Phase::Running; T += .05f) { G.Life = TankLife; G.Advance(.05); while (G.Choosing()) G.Take(0); }
}

int main()
{
	for (int I = 0; I < Maps; ++I)
	{
		const Custom& C = CustomOf(I);
		if (C.What == Quirk::None) continue;
		int Words = 1; for (const char* P = C.Line; *P; ++P) Words += *P == ' ';
		Want(*C.Line && Words <= 10, std::string(Islands[I].Name) + ": its rule has ten words at most");
	}
	{
		// A tower on the turntable goes round with it, and after four waves it's back. None ends up on a road or in another.
		Match G = New(Quirk::Turntable); const Pool T = CustomOf(G.Map).Where[0];
		const Point On = Spot(G, T.At + Point{ 90, 0 }), Off = Spot(G, T.At + Point{ 300, 0 });
		const int A = G.Build(0, On), B = G.Build(0, Off); Want(A >= 0 && B >= 0, "turntable: towers fit on it and beside it");
		const auto All = Stations(G.Map, On);
		for (size_t K = 1; K <= 4; ++K)
		{
			Wave(G); for (int S = 0; S < 200; ++S) G.Advance(.05);
			Want(Distance(G.Towers[size_t(A)].Pos, All[K % 4]) < 2, "turntable: after wave " + std::to_string(K) + " it stands where the picture said");
			Want(G.From(G.Towers[size_t(A)].Pos) > 76, "turntable: never on the road");
		}
		Want(Distance(G.Towers[size_t(B)].Pos, Off) < .01f, "turntable: whoever stands beside it stays");
	}
	{
		// Each rock holds one tower, and there are enough of them.
		Match G = New(Quirk::Rocks); int Many = 0;
		for (;;) { const Point P = Spot(G, { 740, 540 }); if (P.X < 0 || G.Build(0, P) < 0) break; ++Many; }
		Want(Many >= 9 && Many <= 24, "rocks: room for " + std::to_string(Many) + " towers");
		// The driver gets onto every bridge, or the best road would be out of reach.
		Match H = New(Quirk::Rocks); H.Hire(0, { 271, 700 }); int Sea = 0, Goes = 0;
		for (float X = 200; X < H.Road.Length - 200; X += 60) if (const Point P = H.Road.At(X); Inland(H.Map, P) < 0) { ++Sea; Goes += H.Go(P); }
		Want(H.Hired() >= 0 && Sea > 5 && Goes == Sea, "rocks: the driver gets onto " + std::to_string(Goes) + " of " + std::to_string(Sea) + " places on bridges");
	}
	{
		Match G = New(Quirk::Gold); const Custom& C = CustomOf(G.Map); const float L = G.Road.Length;
		Want(G.Worth(0, L * (C.From - .02f)) == C.Less && G.Worth(0, L * (C.From + .02f)) == C.Much && C.Much > 1 && C.Less < 1, "gold: little before it, much on it");
	}
	{
		// Away from a socket nobody builds, with a neighbour they do, and selling the first one leaves the second at work.
		Match G = New(Quirk::Cord); const Custom& C = CustomOf(G.Map);
		const int A = G.Build(0, Spot(G, C.Where[0].At + Point{ -150, 0 })); Want(A >= 0, "cord: a tower beside the socket");
		Point Far{ -1, -1 };
		for (float X = 100; X < 1700 && Far.X < 0; X += 10) for (float Y = 180; Y < 912; Y += 10) if (Distance({ X, Y }, G.Towers[0].Pos) > 110 && Distance({ X, Y }, G.Towers[0].Pos) < CableLong && Distance({ X, Y }, C.Where[0].At) > C.Where[0].Radius + 20 && Distance({ X, Y }, C.Where[1].At) > C.Where[1].Radius + 20 && Distance(G.Snap({ X, Y }), { X, Y }) < 1 && G.Ground({ X, Y }) == Site::Clear) { Far = { X, Y }; break; }
		Want(Far.X > 0, "cord: a place that only a neighbour powers");
		Match Alone = New(Quirk::Cord); Want(Alone.Ground(Far) == Site::Loose && Alone.Build(0, Far) < 0, "cord: without the neighbour it has no power");
		const int B = G.Build(0, Far); Want(B >= 0, "cord: with the neighbour it has");
		Want(G.Sell(A) && G.Built() == 1, "cord: the first one can go");
		Wave(G); Want(G.Towers[0].Asleep <= 0, "cord: who is left still works");
	}
	{
		Match G = New(Quirk::Lookout); float Low = 9, High = 0;
		for (float X = 20; X < 1900; X += 20) for (float Y = 180; Y < 912; Y += 20) if (G.Ground({ X, Y }) == Site::Clear) { const float V = G.View({ X, Y }); Low = std::min(Low, V); High = std::max(High, V); }
		Want(Low < .9f && High > 1.25f, "lookout: the best place sees much more than the worst");
	}
	{
		// The driver clears a heap within a wave or two, it pays, and then a tower fits there.
		Match G = New(Quirk::Junk); const Custom& C = CustomOf(G.Map); G.Tune.Invincible = true;
		for (const Pool& W : C.Where) Want(G.Ground(W.At) == Site::Junk, "junk: every heap lies where a tower would fit");
		Match Tidy = G; Tidy.Odd.Tidy = 255; for (const Pool& W : C.Where) Want(Tidy.Ground(W.At) == Site::Clear, "junk: under every heap there is room");
		for (size_t I = 0; I < C.Where.size(); ++I)
		{
			Match H = New(Quirk::Junk); bool bThere = false;
			for (int K = 0; K < 24 && !bThere; ++K) { const Point P = C.Where[I].At + Point{ 84 * std::cos(K * .2618f), 84 * std::sin(K * .2618f) }; if (H.Ground(P) != Site::Clear) continue; bThere = H.Hire(0, P) >= 0; }
			Want(bThere, "junk: a driver can stand next to heap " + std::to_string(I));
			if (!bThere) continue;
			for (int W = 0; W < 3 && !(H.Odd.Tidy >> I & 1); ++W) Wave(H);
			Want(H.Odd.Tidy >> I & 1, "junk: three waves clear heap " + std::to_string(I));
		}
	}
	{
		// Every floe takes a tower, and when it drifts away all XP comes back.
		Match G = New(Quirk::Floes); const Custom& C = CustomOf(G.Map); int Stands = 0;
		for (const Pool& W : C.Where) Stands += G.Build(0, W.At) >= 0;
		Want(Stands == int(C.Where.size()), "floes: a tower fits on each");
		G.Upgrade(0, 0); const int Paid = G.Towers[0].Paid, Inner = G.Build(0, Spot(G, { 740, 540 })); Want(Inner >= 0, "floes: and one on land");
		Want(Paid > 0, "floes: it knows what was paid");
		int Breaking = 0;
		for (int W = 1; W <= FloeFirst; ++W) { const int Had = G.Built(); Wave(G); if (G.Built() < Had) Breaking = W; }
		Want(Breaking == FloeFirst && G.Odd.Broken == 1 && G.Built() == Stands, "floes: the first goes after wave four, and only that one");
		Want(G.Ground(C.Where[0].At) == Site::Beach, "floes: then there's only water");
		Match H = New(Quirk::Floes); H.Build(0, C.Where[0].At); for (int K = 0; K < 6; ++K) H.Upgrade(0, 0);
		const int Was = H.Towers[0].Paid; int Back = 0;
		for (int W = 1; W <= FloeFirst; ++W) { H.Send(); for (int K = 0; K < 8000 && H.State == Phase::Running; ++K) { const int Had = H.Coins; H.Life = TankLife; H.Advance(.05); if (!H.Built() && !Back) Back = H.Coins - Had; while (H.Choosing()) H.Take(0); } }
		Want(Was > 1000 && Back >= Was && Back < Was + 400, "floes: the refund is full, " + std::to_string(Back) + " of " + std::to_string(Was));
	}
	{
		// Who stands in the light is faster, and the light finds whoever is in front.
		Match G = New(Quirk::Beam); const Point L = CustomOf(G.Map).Where[0].At; G.Odd.bLit = true; G.Odd.Ray = 0;
		Want(G.Lit(L + Point{ 300, 0 }) && !G.Lit(L + Point{ -300, 0 }) && !G.Lit(L + Point{ 0, 300 }), "beam: one side only");
		G.Tune.Invincible = true; G.Send(); float Off = 9; for (int K = 0; K < 400; ++K) { G.Advance(.05); const Unit* F = nullptr; for (const Unit& U : G.Pack) if (!U.Away() && (!F || G.Roads[size_t(U.Way)].Length - U.Along < G.Roads[size_t(F->Way)].Length - F->Along)) F = &U; if (F && K > 200) Off = std::min(Off, std::abs(float(std::remainder(std::atan2(F->Pos.Y - L.Y, F->Pos.X - L.X) - G.Odd.Ray, 6.283185f)))); }
		Want(Off < .1f, "beam: it follows the first surfer");
	}
	{
		// Every kind has its day within as many waves as there are kinds, and never costs more than half then.
		Match G = New(Quirk::Sale); unsigned Seen = 0;
		for (int W = 0; W < Kinds; ++W) { G.Wave = W; int Many = 0; for (int K = 0; K < Kinds; ++K) if (G.Halved(K)) { ++Many; Seen |= 1u << K; } Want(Many == 1, "sale: one kind a wave"); }
		Want(Seen == (1u << Kinds) - 1, "sale: everybody gets a turn");
		G.Wave = 0; int On = 0; while (!G.Halved(On)) ++On;
		const int Price = G.Cost(On), Had = G.Coins, A = G.Build(On, Spot(G, { 740, 540 })); G.Wave = 1;
		Want(A >= 0 && Had - G.Coins == Price && G.Cost(On) > Price * 1.7f, "sale: half price is what is paid, and only then");
		// Buying cheap and selling a wave later must not make XP.
		const int Mid = G.Coins; G.Sell(A); Want(G.Coins - Mid <= Price, "sale: selling gives back no more than was paid");
	}
	{
		// Corn hides surfers, and every square in the maze still sees some road.
		Match G = New(Quirk::Maze); const Custom& C = CustomOf(G.Map); const Point A = C.Where[0].At, B = C.Where[1].At, M = (A + B) * .5f, D = B - A; const float L = std::sqrt(D.X * D.X + D.Y * D.Y);
		const Point Side{ -D.Y / L * 60, D.X / L * 60 }; Want(G.Hidden(M + Side, M - Side) && !G.Hidden(M + Side, M + Side * 2), "maze: nobody sees through a hedge");
		for (const auto& Q : Islands[G.Map].Squares) { int Sees = 0; for (float X = 0; X < G.Road.Length; X += 10) Sees += Distance(G.Road.At(X), Q.At) < 200 && !G.Hidden(Q.At, G.Road.At(X)); Want(Sees >= 8, "maze: the square at " + std::to_string(int(Q.At.X)) + " sees some road"); }
	}
	{
		// Everybody comes along one road, and at the fork they go for the tank with more in it.
		Match G = New(Quirk::Fork); const float At = G.ForkAt(); const Point T[2] = { G.Roads[0].Nodes.back(), G.Roads[1].Nodes.back() };
		Want(G.Tanks() == 2 && At > 600 && Distance(T[0], T[1]) > 200, "fork: two tanks, well apart");
		for (float A = 0; A < At; A += 9) if (Distance(G.Roads[0].At(A), G.Roads[1].At(A)) > 1) { Want(false, "fork: one road up to the fork"); break; }
		for (const Point& P : T) { Want(G.Ground(P + Point{ 0, 100 }) != Site::Clear, "fork: nobody builds at a tank"); bool bCar = false; for (int K = 0; K < 24; ++K) { Match D = G; D.Hire(0, Spot(D, { 740, 480 })); bCar |= D.Go(P + Point{ 125 * std::cos(K * .2618f), 125 * std::sin(K * .2618f) }); } Want(bCar, "fork: the driver gets to both"); }
		const auto Goes = [At](Match& M, int (&Ways)[2], bool bOnce = true) { M.Tune.Invincible = true; std::vector<unsigned> Seen; M.Send(); for (int K = 0; K < 4000 && M.State == Phase::Running; ++K) { M.Advance(.05); while (M.Choosing()) M.Take(0); for (const Unit& U : M.Pack) { if (U.Along < At - 1 && U.Way != 0) Ways[0] = -999; if (!U.bTurned || (bOnce && std::find(Seen.begin(), Seen.end(), U.Id) != Seen.end())) continue; Seen.push_back(U.Id); ++Ways[U.Way]; } } };
		int Left[2] = {}, Right[2] = {}, Even[2] = {}, Sour[2] = {};
		{ Match M = G; M.Odd.Had = M.Life; M.Odd.Tilt = 6; Goes(M, Left); } { Match M = G; M.Odd.Had = M.Life; M.Odd.Tilt = -6; Goes(M, Right); } { Match M = G; Goes(M, Even); }
		Want(Left[0] > 5 && !Left[1] && Right[1] > 5 && !Right[0], "fork: all go for the fuller one");
		Want(Even[0] > 2 && std::abs(Even[0] - Even[1]) <= 1, "fork: two equals take turns");
		// Lemonade beats water.
		{ Match M = G; M.Wave = 2; M.Odd.Had = M.Life; const int Way = M.Chosen(3); Want(Way == 0 || Way == 1, "lemonade: the sign knows the tank"); M.Odd.Tilt = Way ? 6.f : -6.f; Goes(M, Sour); Want(Sour[Way] > 5 && !Sour[1 - Way], "lemonade: everybody wants some"); }
		// What is lost comes out of the right tank, and both together are the lives.
		const int Full = G.Life; const float One = G.Filled(0); G.Spill(1, 4);
		Want(G.Life == Full - 4 && std::abs(G.Filled(0) - One) < .001f && G.Filled(1) < One && G.Thirsty() == 0, "fork: a hit empties its own tank");
		Want(std::abs(G.Filled(0) + G.Filled(1) - 2 * G.Life / float(G.Full)) < .001f, "fork: both tanks are all the lives");
		for (int K = 0; K < 200 && G.Life > 0; ++K) { G.Spill(K % 3 ? 0 : 1, 1); Want(G.Filled(0) >= 0 && G.Filled(1) >= 0 && G.Filled(0) <= 1 && G.Filled(1) <= 1, "fork: no tank is less than empty"); }
		Want(G.Life == 0 && G.Filled(0) == 0 && G.Filled(1) == 0, "fork: over when both are empty");
	}
	if (!Bad) std::printf("all rules of the islands hold\n");
	return Bad ? 1 : 0;
}
