// Test drivers for the maps: many kinds of drivers in every car, with the game's own driving code, and a note of everything that goes wrong.
//   drive level.txt level.bin out < jobs         every job is: seed car stage driver seconds [from to], and with from and to it writes the car's path instead
#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <string>
#include <thread>
#include "BuggySim.cpp"
#include "cars.inl" // the cars, cut out of the game's code by drive.py
#include "car.h"
#include "ways.h"
#include "camera.h"

static bool read(Level& L, const char* text, const char* tris) {
	FILE* f = fopen(text, "r"); if (!f) return false; char kind[64], name[128]; L.low = {-1e9, -1e9, -1e9}; L.high = {1e9, 1e9, 1e9}; const auto v3 = [&](FVector& v) { return fscanf(f, "%lf %lf %lf", &v.X, &v.Y, &v.Z) == 3; };
	while (fscanf(f, "%63s", kind) == 1) {
		const std::string k = kind;
		if (k == "water") { if (fscanf(f, "%lf", &L.water) != 1) return false; } else if (k == "low") v3(L.low); else if (k == "high") v3(L.high);
		else if (k == "piece") { int role; if (fscanf(f, "%d %127s", &role, name) != 2) return false; L.M.role.push_back(role); L.names.push_back(name); }
		else if (k == "spot") { Level::Spot s; if (fscanf(f, "%127s", name) != 1) return false; s.kind = name; v3(s.at); v3(s.ahead); L.spots.push_back(s); }
		else if (k == "jet") { Level::Jet j{}; int c; if (fscanf(f, "%d %lf %lf", &c, &j.radius, &j.seconds) != 3) return false; j.cannon = c; v3(j.at); v3(j.speed); j.target = j.speed; L.jets.push_back(j); }
		else if (k == "race") { if (fscanf(f, "%lf %lf", &L.first, &L.length) != 2) return false; }
		else if (k == "road" || k == "cut") { Level::Mark m; v3(m.at); if (fscanf(f, "%lf", &m.half) != 1) return false; (k == "cut" ? L.cuts.back().marks : L.road).push_back(m); }
		else if (k == "shortcut") { Level::Lane c; if (fscanf(f, "%lf %lf", &c.start, &c.end) != 2) return false; L.cuts.push_back(c); }
		else if (k == "jump") { double a, b; if (fscanf(f, "%lf %lf", &a, &b) != 2) return false; L.jumps.push_back({a, b}); }
		else if (k == "air") { if (fscanf(f, "%lf %lf", &L.air, &L.flipAfter) != 2) return false; }
		else if (k == "over") { double h; if (fscanf(f, "%127s %lf", name, &h) != 2) return false; L.over[name] = h; }
	}
	fclose(f); std::erase_if(L.spots, [&](const Level::Spot& s) { return s.kind == "Recovery" && s.at.Z < L.water + 50; }); // the game leaves those out as well while the water is that high
	return L.M.load(tris);
}

/** Dice that give the same drive for the same seed. */
struct Dice { uint64_t s; explicit Dice(uint64_t x) : s(x * 0x9E3779B97F4A7C15ull + 0x1234567) {} double operator()() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 11) * (1. / 9007199254740992.); } double operator()(double a, double b) { return a + (b - a) * (*this)(); } int pick(int n) { return std::min(n - 1, int((*this)() * n)); } };

enum Kind { Careful, Fast, Jumper, Offroad, Explorer, Random, Racer, KINDS }; static const char* KindNames[] = {"careful", "fast", "jumper", "offroad", "explorer", "random", "racer"};

struct Plan { const Ways& G; std::vector<std::vector<float>> field; std::vector<int> goal, dry, corners, any; std::vector<FVector> fun, look; }; // fun: things to drive at. look: what counts as something to do

struct Driver {
	Kind kind; Dice& R; const Plan& P; int field = -1; FVector target; bool straight = false; double best = 1e18, sinceBest = 0, sinceMove = 0, back = 0, backSteer = 0, next = 0, turn = 0, room = 99, hold = 0, sinceTry = 99; int tries = 0; FVector from, tryAt; FBuggyInput In;
	Driver(Kind k, Dice& r, const Plan& p) : kind(k), R(r), P(p) {}
	void choose(const Body& c) {
		best = 1e18; sinceBest = 0; const double x = R(); straight = false; field = R.pick((int)P.field.size()); target = P.G.place(P.goal[field]);
		const auto to = [&](const FVector& p) { target = p; straight = true; };
		if (kind == Offroad || (kind == Jumper && x < .35)) to(P.G.place(P.any[R.pick((int)P.any.size())]));
		else if (kind == Jumper && x < .7 && !P.fun.empty()) to(P.fun[R.pick((int)P.fun.size())]);
		else if (kind == Explorer) { // the nearest of a few corners, or now and then a far one
			int b = -1; double d = 1e18; for (int i = 0; i < 30; ++i) { const int j = P.corners[R.pick((int)P.corners.size())]; const double e = (P.G.place(j) - c.B.x).Size2D(); if (e > 900 && e < d) { d = e; b = j; } } if (b >= 0 && x < .85) to(P.G.place(b));
		}
	}
	/** Rays like the eyes of a driver: how far it is to the nearest wall in a direction, along the ground. */
	double free(const Body& c, const FVector& g, double deg, double far) const {
		FVector d = FVector::VectorPlaneProject(c.nose().RotateAngleAxis(deg, FVector::UpVector), g).GetSafeNormal(), a = c.B.x + FVector(0, 0, 25); FHitResult H; const double skin = c.W.skin; const_cast<UWorld&>(c.W).skin = -1e9; double gone = 0, out = far;
		for (; gone < far; gone += 450) { if (c.W.sweep(H, a + d * gone, d * std::min(450., far - gone), 0)) { if ((H.ImpactNormal | g) < .55) out = gone + H.Distance; break; } } const_cast<UWorld&>(c.W).skin = skin; return out;
	}
	void decide(const Body& c, double dt) {
		const FBuggyState& s = c.S.State; const double v = s.ForwardSpeed * .01, fast = c.B.v.Size() * .01; sinceTry += dt; In.bDrift = false;
		// ---- no progress for two seconds: back out, and steer the other way
		if ((c.B.x - from).Size() > 150) { from = c.B.x; sinceMove = 0; } else if (std::abs(In.Throttle) > .3 || In.bBoost) sinceMove += dt;
		if (tries && (c.B.x - tryAt).Size() > 700) tries = 0;
		if (back > 0) { back -= dt; In.Throttle = -1; In.Steer = backSteer; In.bBoost = false; if (back <= 0) { sinceMove = 0; from = c.B.x; hold = .8; } return; }
		if (sinceMove > 2) { sinceMove = 0; from = c.B.x; if (In.Throttle < 0) { In.Throttle = 1; } else { back = 1.5; if (!tries) tryAt = c.B.x; ++tries; const double l = free(c, s.GroundNormal, -120, 600), r = free(c, s.GroundNormal, 120, 600); backSteer = tries % 2 ? (l > r ? 1 : -1) * (In.Steer * (l > r ? 1 : -1) > .3 ? -1 : 1) : R(-1, 1); return; } }
		if (kind == Random) { // like the random driver of the game's own drive test
			if ((next -= dt) <= 0) { next = R(.4, 2.2); In.Steer = R() < .4 ? 0 : R(-1, 1); In.Throttle = R() < .88 ? 1 : R() < .5 ? 0 : -1; In.bBoost = R() < .22; turn = R() < .12; } In.bDrift = turn > .5 && std::abs(In.Steer) > .3; return;
		}
		if ((field < 0 && !straight) || (target - c.B.x).Size2D() < (kind == Explorer ? 350 : 900)) choose(c);
		const double left = straight ? (target - c.B.x).Size2D() * .01 : [&] { const int i = P.G.at(c.B.x); return i >= 0 && P.field[field][i] < 1e8 ? double(P.field[field][i]) : (target - c.B.x).Size2D() * .01 + 500; }();
		if (left < best - 2) { best = left; sinceBest = 0; } else if ((sinceBest += dt) > (straight ? 7 : 14)) choose(c);
		if ((next -= dt) > 0) return; next = kind == Careful ? .1 : .13; hold -= .13;
		FVector aim = target; if (!straight) { int i = P.G.at(c.B.x); if (!P.G.open(i) || P.field[field][i] > 1e8) i = P.G.nearOpen(c.B.x); if (i >= 0 && P.field[field][i] < 1e8) aim = P.G.place(P.G.ahead(P.field[field], i, 6 + .75 * fast)); }
		const FVector to = (aim - c.B.x).GetSafeNormal2D(); const double err = FMath::FindDeltaAngleDegrees(c.nose().Rotation().Yaw, to.Rotation().Yaw);
		const double far = (5 + fast * (kind == Explorer ? .55 : kind == Offroad ? .8 : 1.1)) * 100, near = std::max(far, 300.); double way = err, cost = 1e18; room = free(c, s.GroundNormal, 0, near) * .01;
		if (s.GroundedWheels) for (double a : {0., -8., 8., -18., 18., -32., 32., -50., 50., -80., 80.}) { const double f = std::min(free(c, s.GroundNormal, a, near), a == 0 ? 1e9 : free(c, s.GroundNormal, a * 1.12 + (a > 0 ? 4 : -4), near) + 150), k = std::abs(FMath::FindDeltaAngleDegrees(a, FMath::Clamp(err, -90., 90.))) + 130 * std::pow(1 - std::min(f / near, 1.), 1.5) + std::abs(a) * .1; if (k < cost) { cost = k; way = a; } }
		if (std::abs(err) > 90) way = err; In.Steer = FMath::Clamp(way / (kind == Careful ? 16. : 13.), -1., 1.); if (hold > 0) In.Steer *= .5;
		const double wide = std::abs(err), corner = std::max(wide - 25, 0.);
		if (kind == Careful) { const double want = std::min({12.5, 13 - corner * .11, 3.5 + room * .8}); In.Throttle = FMath::Clamp((std::max(want, 4.) - v) * .5, -1., 1.); In.bBoost = false; }
		else if (kind == Explorer) { const double want = std::min(15., 7 + left * .4); In.Throttle = FMath::Clamp((std::max(want, 5.) - v) * .6, -.6, 1.); In.bBoost = false; }
		else { In.Throttle = room < fast * .45 && v > 9 && kind != Offroad ? -1 : 1; In.bBoost = kind == Jumper ? s.Boost > .08 && wide < 35 : kind == Fast && s.Boost > .3 && wide < 9 && room > near * .0095; In.bDrift = kind != Offroad && wide > 38 && v > 11; }
		if (s.GroundedWheels == 0 && kind != Jumper) { In.Steer *= .4; } if (s.GroundedWheels == 0 && kind == Careful) In.Throttle = 0;
	}
};

/** Follows a race's road, or a shortcut. Style 0 is careful, 1 only uses the gas, 2 boosts whenever it can, 3 wanders over the whole width. */
struct Follow {
	const Level& L; Dice& R; int style; double s = -20, lane = 0, want = 0, next = 0, off = 0, mark = -20, markAge = 0, u = 0; int cut = -1, asked = -1; size_t i = 0; const char* lost = nullptr; double back = 0;
	Follow(const Level& l, Dice& r, int k) : L(l), R(r), style(k) {}
	const std::vector<Level::Mark>& line() const { return cut < 0 ? L.road : L.cuts[cut].marks; }
	FVector at(double k, double side, FVector* way = nullptr) const { const auto& q = line(); const size_t j = std::min(q.size() - 2, size_t(std::max(k, 0.))); const double f = FMath::Clamp(k - j, 0., 1.); const FVector d = (q[j + 1].at - q[j].at).GetSafeNormal2D(); if (way) *way = d; return q[j].at + (q[j + 1].at - q[j].at) * f + FVector(-d.Y, d.X, 0) * side * 100; }
	double k() const { return cut < 0 ? (s - L.first) / 2 : double(i); }
	void decide(const Body& c, FBuggyInput& In, double dt) {
		lost = nullptr; const auto near = [&] { const auto& q = line(); size_t b = i; double d = 1e18; for (size_t j = i > 4 ? i - 4 : 0; j < std::min(q.size(), i + 14); ++j) if (const double e = (q[j].at - c.B.x).Size2D(); e < d) { d = e; b = j; } i = b; }; near();
		if (cut < 0) { FVector d; at(i, 0, &d); s = L.first + i * 2 + ((c.B.x - L.road[i].at) | d) * .01; for (int j = 0; j < (int)L.cuts.size(); ++j) if (asked < j && s > L.cuts[j].start - 6 && s < L.cuts[j].start + 10) { asked = j; if (R() < .45) { cut = j; i = 0; near(); break; } } }
		else { s = L.cuts[cut].start + (L.cuts[cut].end - L.cuts[cut].start) * i / line().size(); if (i + 4 >= line().size()) { i = size_t((L.cuts[cut].end - L.first) / 2); cut = -1; near(); } }
		const auto& q = line(); FVector d; const double kk = i, v = c.B.v.Size() * .01; at(kk, 0, &d); const FVector gap = c.B.x - q[i].at; u = (gap | FVector(-d.Y, d.X, 0)) * .01; const double above = (c.foot() - q[i].at.Z) * .01;
		double lip = -1; for (auto& j : L.jumps) if (cut < 0 && s > j.first - 55 && s < j.first + j.second + 4) lip = j.first;
		if ((next -= dt) < 0) { next = R(1.5, 4); want = style == 3 ? R(-1, 1) : style == 2 ? R(-.6, .6) : R(-.35, .35); } const double room = std::max(q[std::min(q.size() - 1, i + 8)].half - 2.4, .5); lane += FMath::Clamp((lip > 0 ? FMath::Clamp(want, -.5, .5) : want) * room - lane, -3 * dt, 3 * dt); lane = FMath::Clamp(lane, -room, room);
		const FVector aim = at(kk + (6 + .62 * v) / 2, lane), to = (aim - c.B.x).GetSafeNormal2D(); const double err = FMath::FindDeltaAngleDegrees(c.nose().Rotation().Yaw, to.Rotation().Yaw); FVector a, b; at(kk + 5 + v * .35, 0, &a); at(kk + 13 + v * .45, 0, &b); const double bend = std::acos(FMath::Clamp(a | b, -1., 1.)), most = std::sqrt((style == 0 ? 11 : 17) * (16 + v * .2) / std::max(bend, .02));
		In.bDrift = false; In.Steer = FMath::Clamp(err / 13, -1., 1.); if (c.S.State.GroundedWheels == 0) In.Steer *= .3; const double limit = std::min(most, style == 0 ? c.T.TopSpeed * .8 : 99.); In.Throttle = FMath::Clamp((limit - v) * .7, -1., 1.); In.bBoost = style >= 2 && c.S.State.Boost > .1 && most > 28 && std::abs(err) < 12;
		// ---- what the race watches for: RaceDirector.cpp
		off = std::abs(u) > q[i].half + 22 ? off + dt : 0; if (s > mark + 3 || s < mark - 30) { mark = s; markAge = 0; } else markAge += dt; back = s;
		for (auto& j : L.jumps) if (cut < 0 && s > j.first && s < j.first + j.second + 6 && c.B.x.Z < L.road[size_t((j.first + j.second - L.first) / 2)].at.Z - 160) { lost = "missed the jump"; back = j.first + j.second + 7; }
		if (!lost && (off > .7 || above < -7 || c.S.State.WaterDepth > 90)) lost = "off the course"; if (!lost && markAge > 3 && s > 0) lost = "stuck";
	}
	void put(Body& c) { cut = -1; i = size_t(std::max(0., (back - L.first) / 2)); FVector d; const FVector p = at((back - L.first) / 2, lane, &d); c.place(p + FVector(0, 0, 60), d, 15); s = mark = back; off = markAge = 0; }
};

struct Seen { double time = 0, fast = 0, pace = 0; };

struct Job { int id, seed, stage; std::string car; Kind kind; double seconds, from, to; };

/** Drives one job and writes what happened. */
static void run(const Level& L, const Plan& P, const Job& J, std::vector<Seen>& grid, std::string& out) {
	Dice R(J.seed); Body c(L, J.car, J.stage); Driver D(J.kind, R, P); char line[900]; const bool film = J.to > J.from; Camera cam;
	{ const Level::Spot* s = nullptr; for (int i = 0; i < 40 && !L.spots.empty(); ++i) { const auto& q = L.spots[R.pick((int)L.spots.size())]; if (q.kind == "Recovery" || q.kind == "PlayerStart" || q.kind == "Loot") { s = &q; break; } } if (!s) { if (L.road.empty()) return; } else c.place(s->at, s->ahead, 5); }
	const bool race = !L.road.empty(); Follow F(L, R, J.seed % 4); if (race) F.put(c); std::vector<uint8> flown(L.jumps.size(), 0); double lipV = 0; F.back = -20; if (race) F.put(c);
	struct Past { FVector v, at; double z; int wheels; double lean; }; std::vector<Past> past(64); // about a second, for looking back
	double rest = 0, air = 0, slide = 0, dull = 0, wheelsZ = 0, afterJet = 9, landT = -9, landAir = 0; FVector up1 = c.B.x, dullAt = c.B.x, dryAt = c.B.x; bool small = false; double kick = 0, rise = 0, takeV = 0; FVector takeAt; int steps = int(J.seconds * 60); double pushSum[16] = {}; Contact hit{}; double hitWhen = -9; double hopAt = -99; FVector hopWhere;
	const auto say = [&](const char* what, const FVector& at, double v0, double v1, const char* extra) {
		const FVector n = c.nose(); const double t = c.now; snprintf(line, sizeof line, "{\"job\":%d,\"what\":\"%s\",\"t\":%.2f,\"x\":%.2f,\"y\":%.2f,\"z\":%.2f,\"cx\":%.2f,\"cy\":%.2f,\"cz\":%.2f,\"yaw\":%.1f,\"v0\":%.1f,\"v1\":%.1f,\"wheels\":%d,\"straight\":%d,\"up\":%.2f%s}\n", J.id, what, t, at.X * .01, -at.Y * .01, at.Z * .01, c.B.x.X * .01, -c.B.x.Y * .01, c.foot() * .01, -n.Rotation().Yaw, v0, v1, c.S.State.GroundedWheels, D.straight || J.kind == Random, c.up().Z, extra); if (!film) out += line;
	};
	const auto about = [&](const Contact& k) { // what it hit: its name, and how high it stands over the ground the car is on
		static thread_local char e[400]; const FVector in = k.at - FVector(k.n.X, k.n.Y, 0).GetSafeNormal() * 25; FHitResult H; double top = 9; const double skin = c.W.skin; c.W.skin = -1e9; if (c.W.below(H, in + FVector(0, 0, 500), 1200)) top = (H.ImpactPoint.Z - c.foot()) * .01; double under = -99; if (c.W.below(H, k.at + FVector(k.n.X, k.n.Y, 0) * 40 + FVector(0, 0, 30), 1500)) under = (H.ImpactPoint.Z - c.foot()) * .01; c.W.skin = skin;
		snprintf(e, sizeof e, ",\"hit\":\"%s\",\"piece\":%d,\"nx\":%.2f,\"ny\":%.2f,\"nz\":%.2f,\"top\":%.2f,\"under\":%.2f,\"low\":%.2f,\"air\":%.2f,\"after\":%.2f", k.piece >= 0 ? L.names[k.piece].c_str() : "", k.piece, k.n.X, -k.n.Y, k.n.Z, top, under, (k.at.Z - c.foot()) * .01, landAir, std::min(c.now - landT, 99.)); return (const char*)e;
	};
	for (int i = 0; i < steps; ++i) {
		const double dt = 1 / 60.; if (race) F.decide(c, c.In, dt); else { D.decide(c, dt); c.In = D.In; } c.pushed = {}; c.pushedMost = 0; c.tick(); const FBuggyState& s = c.S.State; if (!std::isfinite(c.B.x.X) || std::abs(c.B.x.X) > 1e7) { out += "{\"job\":" + std::to_string(J.id) + ",\"what\":\"broken\"}\n"; return; }
		const double v = c.B.v.Size() * .01; if (c.pushedMost > 60) { hit = c.worst; hitWhen = c.now; } pushSum[i % 16] = c.pushed.Size2D() * .01; rest -= dt; afterJet += dt;
		double contactZ = 0; int nw = 0; for (auto& w : s.Wheels) if (w.bGrounded) { contactZ += w.Contact.Z; ++nw; } if (nw) wheelsZ = contactZ / nw;
		past[i % 64] = {c.B.v, c.B.x, wheelsZ, s.GroundedWheels, c.up().Z}; const auto ago = [&](int n) -> const Past& { return past[(std::max(i - n, 0)) % 64]; };
		if (film && c.now >= J.from) { cam.move(c, dt); if (c.now <= J.to) { const FQuat& q = c.B.q; snprintf(line, sizeof line, "{\"job\":%d,\"t\":%.3f,\"at\":[%.3f,%.3f,%.3f],\"q\":[%.5f,%.5f,%.5f,%.5f],\"lift\":[%.3f,%.3f,%.3f,%.3f],\"steer\":%.1f,\"v\":%.2f,\"eye\":[%.3f,%.3f,%.3f],\"look\":[%.3f,%.3f,%.3f],\"fov\":%.1f,\"boost\":%d,\"gas\":%.2f}\n", J.id, c.now, c.B.x.X * .01, c.B.x.Y * .01, c.B.x.Z * .01, q.X, q.Y, q.Z, q.W, s.Wheels[0].Lift * .01 - c.T.TravelDown, s.Wheels[1].Lift * .01 - c.T.TravelDown, s.Wheels[2].Lift * .01 - c.T.TravelDown, s.Wheels[3].Lift * .01 - c.T.TravelDown, s.SteerAngle, v, cam.eye.X * .01, cam.eye.Y * .01, cam.eye.Z * .01, cam.look.X * .01, cam.look.Y * .01, cam.look.Z * .01, cam.fov, s.bBoosting, c.In.Throttle); out += line; } else return; }

		if (race) { // jumps, falling off, and the end
			for (size_t j = 0; j < L.jumps.size(); ++j) { const double lip = L.jumps[j].first, end = lip + L.jumps[j].second; if (!flown[j] && F.cut < 0 && F.s > lip - 1.5 && F.s < end) { flown[j] = 1; lipV = v; } if (flown[j] == 1 && !F.lost && F.s > end + 2 && s.GroundedWheels > 1) { flown[j] = 2; char e[120]; snprintf(e, sizeof e, ",\"jump\":%zu,\"lip\":%.1f,\"past\":%.1f,\"style\":%d", j + 1, lipV, F.s - end, F.style); say("landed", c.B.x, lipV, v, e); } }
			if (F.lost) { char e[900]; snprintf(e, sizeof e, ",\"why\":\"%s\",\"s\":%.0f,\"u\":%.1f,\"lip\":%.1f,\"style\":%d%s", F.lost, F.s, F.u, lipV, F.style, about(c.now - hitWhen < 2.5 ? hit : Contact{c.B.x, {0, 0, 1}, 0, -1})); say(F.lost[0] == 'm' ? "missed" : F.lost[0] == 's' ? "stuck" : "fell", c.B.x, lipV, v, e); F.put(c); for (size_t j = 0; j < L.jumps.size(); ++j) if (F.s > L.jumps[j].first) flown[j] = 2; past.assign(64, {c.B.v, c.B.x, wheelsZ, 4, 1}); std::fill(pushSum, pushSum + 16, 0); rest = 1; air = 0; hitWhen = -9; }
			if (F.s > L.length - 5) { char e[60]; snprintf(e, sizeof e, ",\"style\":%d", F.style); say("finish", c.B.x, 0, v, e); return; }
		}

		// ---- the ground under it, for the map of speeds
		if (s.GroundedWheels >= 2) { const int g = int((c.B.x.Y - P.G.y0) / 400) * (P.G.nx / 4 + 1) + int((c.B.x.X - P.G.x0) / 400); if (g >= 0 && g < (int)grid.size()) { Seen& a = grid[g]; a.time += dt; if (J.kind == Fast && D.back <= 0 && c.In.Throttle > .5) { a.fast += dt; a.pace += dt * std::max(v, 0.) / c.T.TopSpeed; } } }

		// ---- jumps
		if (s.GroundedWheels == 0) { if (air == 0) { takeAt = c.B.x; takeV = c.B.v.Z * .01; double low = wheelsZ; for (int k = 3; k < 22; k += 3) if (ago(k).wheels) low = std::min(low, ago(k).z); rise = (wheelsZ - low) * .01; kick = takeV; small = rise < .7 && kick > 2.6 && afterJet > 2 && c.now - hitWhen > .5 && c.B.v.Size2D() > 800; if (race) for (auto& j : L.jumps) if (F.s > j.first - 12 && F.s < j.first + 4) small = false; } air += dt; }
		else if (air > 0) { landAir = air; landT = c.now; if (small && air > .5) { char e[160]; snprintf(e, sizeof e, ",\"air\":%.2f,\"kick\":%.1f,\"rise\":%.2f,\"far\":%.1f", air, kick, rise, (c.B.x - takeAt).Size2D() * .01); say("launch", takeAt, takeAt.X ? ago(0).v.Size2D() * .01 : 0, v, e); } air = 0; small = false; }
		FBuggyLanding l; while (c.landed(l)) {}

		// ---- sudden losses of speed
		double by = 0; for (double p : pushSum) by += p; const double was = ago(15).v.Size2D() * .01, is = c.B.v.Size2D() * .01, loss = was - is;
		if (rest <= 0 && was >= 8 && i > 30 && D.back <= 0) {
			const bool bumped = by > loss * .4 && c.now - hitWhen < .3;
			if (bumped && is < was * .35) { say("stop", c.B.x, was, is, about(hit)); rest = 1.5; }
			else if (bumped && loss > 3.5 && loss > was * .25) { say("bump", c.B.x, was, is, about(hit)); rest = 1; }
			else if (!bumped && loss > 6.5 && c.In.Throttle > 0 && !c.In.bDrift && s.GroundedWheels) { char e[120]; snprintf(e, sizeof e, ",\"slope\":%.2f,\"depth\":%.2f,\"air\":%.2f", s.GroundNormal.Z, s.WaterDepth * .01, c.now - landT < .4 ? landAir : 0.); say("snag", c.B.x, was, is, e); rest = 1.5; }
		}
		// ---- steep ground it can't hold on to
		const FVector down = FVector::VectorPlaneProject(FVector(0, 0, -1), s.GroundNormal).GetSafeNormal();
		slide = s.GroundedWheels >= 3 && s.GroundNormal.Z < .82 && c.In.Throttle > .5 && (c.nose() | down) < -.1 && (c.B.v | down) > 80 ? slide + dt : 0; if (slide > .6) { char e[80]; snprintf(e, sizeof e, ",\"slope\":%.2f", s.GroundNormal.Z); say("slide", c.B.x, 0, v, e); slide = -4; }

		// ---- the game helps it back
		if (s.GroundedWheels >= 3 && c.up().Z > .5) up1 = c.B.x; if (s.WaterDepth < 30 && s.GroundedWheels >= 2 && c.W.skin < -1e8) dryAt = c.B.x;
		const FVector at = c.B.x; if (race) { c.trouble = nullptr; const double r = c.still; c.watch(dt); (void)r; if (c.rescued) { F.back = F.s; F.put(c); } } else c.watch(dt);
		if (c.trouble) {
			const std::string w = c.trouble;
			if (w == "hop") { if (c.now - hopAt > 6 || (at - hopWhere).Size() > 500) say("hop", at, 0, v, about(c.now - hitWhen < 2.5 ? hit : Contact{at, {0, 0, 1}, 0, -1})); hopAt = c.now; hopWhere = at; }
			else if (w == "lying") say("flip", up1, 0, v, about(c.now - hitWhen < 2.5 ? hit : Contact{at, {0, 0, 1}, 0, -1}));
			else { const bool swim = w == "deep water", left = w == "left the map"; char e[700]; snprintf(e, sizeof e, ",\"why\":\"%s\",\"px\":%.1f,\"py\":%.1f,\"pz\":%.1f,\"tries\":%d%s", c.trouble, at.X * .01, -at.Y * .01, at.Z * .01, D.tries, about(c.now - hitWhen < 2.5 && !swim ? hit : Contact{at, {0, 0, 1}, 0, -1})); say(swim ? "deep" : left ? "left" : "trapped", swim || left ? dryAt : at, 0, v, e); }
			if (race && c.rescued) { past.assign(64, {c.B.v, c.B.x, wheelsZ, 4, 1}); std::fill(pushSum, pushSum + 16, 0); air = 0; rest = 1; hitWhen = -9; } else if (c.rescued) { D.choose(c); D.tries = 0; D.back = 0; D.sinceMove = 0; D.from = c.B.x; past.assign(64, {c.B.v, c.B.x, wheelsZ, 4, 1}); std::fill(pushSum, pushSum + 16, 0); air = 0; rest = 1; dull = 0; dullAt = c.B.x; hitWhen = -9; }
		}
		if (D.tries >= 4) { say("trapped", c.B.x, 0, v, (std::string(",\"why\":\"reversing does not help\",\"tries\":4") + about(c.now - hitWhen < 2.5 ? hit : Contact{at, {0, 0, 1}, 0, -1})).c_str()); c.rescue("stuck"); D.choose(c); D.tries = 0; D.back = 0; D.sinceMove = 0; past.assign(64, {c.B.v, c.B.x, wheelsZ, 4, 1}); rest = 1; }
		if (c.jets(dt)) { afterJet = 0; dull = 0; dullAt = c.B.x; }
		c.water(dt);

		// ---- long stretches with nothing to do
		bool fun = air > .7 || s.bDrifting || c.surfs || D.back > 0 || v < 4; for (auto& q : P.look) if (std::abs(q.X - c.B.x.X) < 2000 && std::abs(q.Y - c.B.x.Y) < 2000) fun = true; dull = fun ? 0 : dull + dt; if (fun) dullAt = c.B.x;
		if (dull > 8 && J.kind <= Jumper && !race) { char e[120]; snprintf(e, sizeof e, ",\"x0\":%.1f,\"y0\":%.1f", dullAt.X * .01, -dullAt.Y * .01); say("dull", c.B.x, 0, v, e); dull = 0; dullAt = c.B.x; }
	}
}

static int workerCount(unsigned detected) {
	const char* ci = std::getenv("CI");
	std::string ciValue = ci ? ci : "";
	for (char& c : ciValue) c = std::tolower(static_cast<unsigned char>(c));
	const bool inCI = ciValue == "1" || ciValue == "true" || ciValue == "yes" || ciValue == "on";
	const int available = detected ? detected : (inCI ? 4 : 1);
	const int defaultWorkers = inCI ? available : std::clamp(available / 2, 1, 4);
	const char* setting = std::getenv("DRIVE_WORKERS");
	const long requested = setting ? std::strtol(setting, nullptr, 10) : 0;
	return requested > 0 ? int(std::min<long>(requested, available)) : defaultWorkers;
}

int main(int n, char** v) {
	Level L; if (n < 4 || !read(L, v[1], v[2])) { fprintf(stderr, "drive level.txt level.bin out < jobs\n"); return 1; }
	const int cores = workerCount(std::thread::hardware_concurrency());
	const bool race = !L.road.empty(); const Ways G(L); Plan P{G}; std::vector<int> goals; Dice R(7);
	const auto add = [&](const FVector& p) { const int i = G.nearOpen(p); if (i >= 0) goals.push_back(i); };
	for (auto& s : L.spots) { if (s.kind == "Recovery" || s.kind == "Loot" || s.kind == "Spawn" || s.kind == "TowerSquare" || s.kind == "Shrine") add(s.at); if (s.kind == "Fun") P.fun.push_back(s.at); if (s.kind == "Loot" || s.kind == "TowerSquare" || s.kind == "Shrine" || s.kind == "Fun" || s.kind == "Jet" || s.kind == "Path") P.look.push_back(s.at); }
	for (int i = 0; i < (int)G.nodes.size(); ++i) { if (G.open(i)) P.dry.push_back(i); if (!G.nodes[i].wet) P.any.push_back(i); }
	if (!race) {
	// places far from anything too, and only the part of the map that hangs together with the start
	for (int i = 0; i < 24; ++i) goals.push_back(P.dry[R.pick((int)P.dry.size())]);
	const std::vector<float> home = G.to(goals[0]); { std::vector<int> q; for (int g : goals) if (home[g] < 1e8) q.push_back(g); goals = q; for (int i : P.dry) if (home[i] < 1e8 && G.nodes[i].room <= 2) P.corners.push_back(i); }
	{ P.field.resize(goals.size()); std::atomic<int> k{0}; std::vector<std::thread> T; for (int t = 0; t < cores; ++t) T.emplace_back([&] { for (int i; (i = k++) < (int)goals.size();) P.field[i] = G.to(goals[i]); }); for (auto& t : T) t.join(); P.goal = goals; }
	fprintf(stderr, "%zu triangles, %zu places a car can stand, %zu of them joined to the start, %zu goals\n", L.M.tris.size(), G.nodes.size(), (size_t)std::count_if(home.begin(), home.end(), [](float d) { return d < 1e8; }), goals.size()); }
	std::vector<Job> jobs; { char car[64], kind[32], rest[200]; int id = 0; Job j; while (fgets(rest, sizeof rest, stdin)) { j.from = 0; j.to = -1; if (sscanf(rest, "%d %d %63s %d %31s %lf %lf %lf", &id, &j.seed, car, &j.stage, kind, &j.seconds, &j.from, &j.to) < 6) continue; j.id = id; j.car = car; for (int k = 0; k < KINDS; ++k) if (!strcmp(kind, KindNames[k])) j.kind = Kind(k); jobs.push_back(j); } }
	const size_t cells = size_t(G.nx / 4 + 1) * (G.ny / 4 + 1); std::vector<Seen> all(cells); std::vector<std::string> outs(jobs.size()); std::atomic<int> k{0}; std::mutex lock; std::vector<std::thread> T;
	for (int t = 0; t < cores; ++t) T.emplace_back([&] { std::vector<Seen> mine(cells); for (int i; (i = k++) < (int)jobs.size();) run(L, P, jobs[i], mine, outs[i]); std::lock_guard<std::mutex> g(lock); for (size_t i = 0; i < cells; ++i) { all[i].time += mine[i].time; all[i].fast += mine[i].fast; all[i].pace += mine[i].pace; } });
	for (auto& t : T) t.join();
	FILE* f = fopen(v[3], "w"); for (auto& o : outs) fputs(o.c_str(), f); fclose(f);
	f = fopen((std::string(v[3]) + ".grid").c_str(), "w"); fprintf(f, "%d %d %.1f %.1f 4\n", G.nx / 4 + 1, G.ny / 4 + 1, G.x0 * .01, G.y0 * .01); for (auto& s : all) fprintf(f, "%.2f %.2f %.3f\n", s.time, s.fast, s.pace); fclose(f);
}
