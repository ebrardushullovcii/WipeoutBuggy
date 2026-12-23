// Drives the game's cars over a ramp with the game's own driving code. drive.py builds and starts it.
// In: world file, car number, stage, test. Out: one line of JSON per run.
#include "engine.h"
#include "BuggySim.cpp"
#include "CarModels.h"
#include "cars.inl" // cut out of CarModels.cpp and GameData.cpp by drive.py, with the numbers from data/
#include <fstream>

static UWorld load(const char* file) {
	UWorld W; std::ifstream in(file); std::string name; int n, ramp;
	while (in >> name >> ramp >> n) { Shape s; s.name = name; s.ramp = ramp; s.lo = {1e9, 1e9, 1e9}; s.hi = {-1e9, -1e9, -1e9}; for (int i = 0; i < n; ++i) { FVector p[3]; for (auto& q : p) { in >> q.X >> q.Y >> q.Z; s.corners.push_back(q); s.lo = {std::min(s.lo.X, q.X), std::min(s.lo.Y, q.Y), std::min(s.lo.Z, q.Z)}; s.hi = {std::max(s.hi.X, q.X), std::max(s.hi.Y, q.Y), std::max(s.hi.Z, q.Z)}; } Tri t{p[0], p[1], p[2], ((p[1] - p[0]) ^ (p[2] - p[0])).GetSafeNormal()}; if (t.n.Size() > .5) s.tris.push_back(t); } W.shapes.push_back(s); }
	W.build(); return W;
}

struct Contact { FVector at, n; double deep; const std::string* what; };
static const std::string GROUND = "ground";

struct Car {
	const UWorld& W; const FCarModel& C; UBuggyTuning T; Chaos::FRigidBodyHandle_Internal B; FBuggySim S; std::map<std::string, double> hits; std::vector<FVector> box; std::vector<FVector> balls;
	Car(const UWorld& w, const FCarModel& c, const UBuggyTuning& t) : W(w), C(c), T(t) {
		for (int i = 0; i < 4; ++i) { S.Mounts[i] = C.Wheels[i] - FVector(0, 0, C.HullHeight); S.Radii[i] = C.Radius[i]; } S.World = &W; S.WaterLevel = -100000;
		// Hull and roof are one body in the game: their weight goes by volume, and CentreOfMass moves the result
		const FVector h = C.Hull; const double r = C.RoofSize.X, l = std::max(0., double(C.RoofSize.Y) - r), v0 = 8*h.X*h.Y*h.Z, v1 = 3.14159*r*r*(2*l + 4*r/3), m0 = C.Mass*v0/(v0 + v1), m1 = C.Mass - m0;
		const FVector mid = C.Roof*(m1/C.Mass); B.m = C.Mass; B.com = mid + FVector(0, 0, C.CentreOfMass);
		FVector I = FVector(h.Y*h.Y + h.Z*h.Z, h.X*h.X + h.Z*h.Z, h.X*h.X + h.Y*h.Y)*(m0/3) + FVector(1, 0, 0)*(m1*(r*r*.4 + l*l/3 + l*r*.5)) + FVector(0, 1, 0)*(m1*r*r*.45) + FVector(0, 0, 1)*(m1*(r*r*.4 + l*l/3 + l*r*.5));
		const FVector d = C.Roof - mid; I += FVector(d.Z*d.Z + d.Y*d.Y, d.X*d.X + d.Z*d.Z, d.X*d.X + d.Y*d.Y)*m1 + FVector(mid.Z*mid.Z, mid.X*mid.X + mid.Z*mid.Z, mid.X*mid.X)*m0; B.inertia = I*C.Inertia;
		for (double x : {-1., -.5, 0., .5, 1.}) for (double y : {-1., 0., 1.}) for (double z : {-1., 1.}) box.push_back(h*FVector(x, y, z));
		for (double y : {-1., 0., 1.}) balls.push_back(C.Roof + FVector(0, y*l, 0));
	}
	void contacts(std::vector<Contact>& out) const {
		const auto low = [&](const FVector& p, double r) {
			if (p.Z - r < 0) out.push_back({{p.X, p.Y, 0}, {0, 0, 1}, r - p.Z, &GROUND});
			for (auto& s : W.shapes) {
				if (p.X + r < s.lo.X || p.X - r > s.hi.X || p.Y + r < s.lo.Y || p.Y - r > s.hi.Y || p.Z - r > s.hi.Z) continue;
				if (s.ramp) { FHitResult H; FCollisionQueryParams q(0, true, nullptr); if (W.sweepRamp(s, H, p + FVector(0, 0, 60), 400)) { const double d = (H.ImpactPoint.Z - p.Z)*H.ImpactNormal.Z + r; if (d > 0 && d < 60) out.push_back({p, H.ImpactNormal, d, &s.name}); } }
				else { double most = -1e9; FVector n; for (auto& t : s.tris) { const double d = ((p - t.a) | t.n) - r; if (d > most) { most = d; n = t.n; } } if (most < 0) out.push_back({p, n, -most, &s.name}); }
			}
		};
		for (auto& p : box) low(B.x + B.q.RotateVector(p), 0); for (auto& p : balls) low(B.x + B.q.RotateVector(p), C.RoofSize.X);
		// corners of the shapes that poke into the box
		for (auto& s : W.shapes) if (!s.ramp && (B.x - (s.lo + s.hi)*.5).Size() < 400 + (s.hi - s.lo).Size()*.5) for (auto& c : s.corners) {
			const FVector p = B.q.UnrotateVector(c - B.x); const FVector o(C.Hull.X - std::abs(p.X), C.Hull.Y - std::abs(p.Y), C.Hull.Z - std::abs(p.Z)); if (o.X <= 0 || o.Y <= 0 || o.Z <= 0) continue;
			FVector n = o.X < o.Y && o.X < o.Z ? FVector(p.X > 0 ? -1 : 1, 0, 0) : o.Y < o.Z ? FVector(0, p.Y > 0 ? -1 : 1, 0) : FVector(0, 0, p.Z > 0 ? -1 : 1); out.push_back({c, B.q.RotateVector(n), std::min({o.X, o.Y, o.Z}), &s.name});
		}
	}
	void step(const FBuggyInput& In, double dt) {
		B.force = B.torque = {}; S.Step(dt, B, In, T); B.v += (B.force/B.m + FVector(0, 0, -981))*dt; B.w += B.turn(B.torque)*dt; B.w *= 1 - .05*dt; if (B.w.Size() > 14) B.w = B.w.GetSafeNormal()*14;
		std::vector<Contact> K; contacts(K); const FVector com = B.x + B.q.RotateVector(B.com);
		std::vector<double> first(K.size()), sum(K.size()); for (size_t i = 0; i < K.size(); ++i) first[i] = (B.v + (B.w ^ (K[i].at - com))) | K[i].n;
		for (int k = 0; k < 12; ++k) for (size_t i = 0; i < K.size(); ++i) {
			const Contact& c = K[i]; const FVector r = c.at - com, v = B.v + (B.w ^ r); const double vn = v | c.n, want = (first[i] < -100 ? -.15*first[i] : 0) + std::min(c.deep*8, 150.), e = 1/B.m + ((B.turn(r ^ c.n) ^ r) | c.n); double j = (want - vn)/e; const double before = sum[i]; sum[i] = std::max(0., before + j); j = sum[i] - before; FVector J = c.n*j;
			const FVector slide = v - c.n*vn; const double sv = slide.Size(); if (sv > 1) { const FVector t = slide/sv; const double f = 1/B.m + ((B.turn(r ^ t) ^ r) | t); J -= t*std::min(sv/f, .12*std::abs(j)); }
			B.v += J/B.m; B.w += B.turn(r ^ J);
		}
		int worst = -1; for (size_t i = 0; i < K.size(); ++i) if (sum[i] > 0) { hits[*K[i].what] += sum[i]/B.m/100; if (worst < 0 || sum[i] > sum[worst]) worst = i; } if (worst >= 0) S.Scrape(K[worst].n);
		const FVector next = com + B.v*dt; const double a = B.w.Size()*dt; if (a > 1e-9) { const FVector x = B.w.GetSafeNormal()*std::sin(a/2); B.q = FQuat(x.X, x.Y, x.Z, std::cos(a/2))*B.q; B.q.Normalize(); } B.x = next - B.q.RotateVector(B.com);
	}
};

struct Run { double kmh = 60, off = 0, deg = 0, from = 40; int way = 1, boost = 0, gas = 1; double boostAt = 25, seconds = 9; bool trace = false; };

static void go(const UWorld& W, const FCarModel& C, const UBuggyTuning& T, const Run& R, const char* tag) {
	Car c(W, C, T); const double turn = (R.way > 0 ? 0 : 180) + R.deg, a = turn*3.14159265358979/180, dt = 1/120.; c.B.q = FQuat(FRotator(0, turn, 0)); const FVector ahead(std::cos(a), std::sin(a), 0);
	c.B.x = FVector(0, R.off*100, 0) - ahead*(R.from*100) + FVector(0, 0, C.HullHeight); c.B.v = ahead*(R.kmh/3.6*100); c.S.State.Boost = R.boost ? 1 : 0;
	double lip = 0, room = 99, air = 0, far = 0, high = 0, roof = 0, bestAir = 0, hard = 0, lean = 0, nose = 0, after = 0, stuck = 0, flips = 0, slowest = 1e9, end = 0; bool flew = false, landed = false, flying = false; FVector left; int clean = -1; double up0 = 1, flyT = 0, landT = 0, tipped = 0;
	for (int i = 0; i < R.seconds*120; ++i) {
		const double t = i*dt, along = c.B.x | ahead; FBuggyInput In; In.Throttle = R.gas == 2 ? (c.S.State.GroundedWheels > 0 || !lip) : R.gas; In.bBoost = R.boost && along > -R.boostAt*100 && (R.boost == 1 || along < 0);
		c.step(In, dt); const double wheels = c.B.x.Z - C.HullHeight, v = c.B.v.Size2D()/100; const FVector up = c.B.q.GetUpVector(); const int ate = c.S.State.GroundedWheels;
		if (std::abs(c.B.x.X) < 100 && !lip) lip = v*3.6;
		for (auto& s : W.shapes) if (s.name == "GB_Col_Body") { for (auto& p : c.box) { const FVector q = c.B.x + c.B.q.RotateVector(p); if (q.X > s.lo.X && q.X < s.hi.X && std::abs(q.Y) < 500) room = std::min(room, (s.lo.Z - q.Z)/100); } for (auto& p : c.balls) { const FVector q = c.B.x + c.B.q.RotateVector(p); if (q.X > s.lo.X && q.X < s.hi.X && std::abs(q.Y) < 500) room = std::min(room, (s.lo.Z - q.Z - C.RoofSize.X)/100); } }
		if (ate == 0) { if (!flying) { flying = true; left = c.B.x; flyT = t; } } else if (flying) { flying = false; const double len = t - flyT; if (len > bestAir) { bestAir = len; far = (c.B.x - left).Size2D()/100; } }
		if (flying && std::abs(c.B.x.X) < 9000) { high = std::max(high, wheels/100); roof = std::max(roof, (c.B.x.Z + C.Roof.Z + C.RoofSize.X)/100); if (t - flyT > .3) flew = true; }
		FBuggyLanding L; while (c.S.TakeLanding(L)) if (L.AirTime > .3) { landed = true; if (L.Impact > hard) hard = L.Impact; if (clean < 0 || !L.bClean) clean = L.bClean; flips += std::abs(L.Flips) > .7 ? std::round(std::abs(L.Flips)) : 0; if (!landT) { landT = t; const FVector rt = c.B.q.GetRightVector(), f = c.B.q.GetForwardVector(); lean = std::asin(std::clamp(rt.Z, -1., 1.))*57.3; nose = std::asin(std::clamp(f.Z, -1., 1.))*57.3; } }
		if (landT && t > landT + 1 && !after) after = v*3.6;
		if (up.Z < .3 && ate < 3 && !(ate == 0 && flying && t - flyT < 6 && c.hits.empty())) tipped += dt; if (t > 1 && v < 1) stuck += dt; else if (stuck < 1.5) stuck = 0; slowest = std::min(slowest, v*3.6);
		if (R.trace && i % 6 == 0) printf("{\"t\":%.2f,\"x\":%.2f,\"y\":%.2f,\"wheels\":%.2f,\"v\":%.1f,\"nose\":%.0f,\"lean\":%.0f,\"n\":%d,\"boost\":%d}\n", t, c.B.x.X/100, c.B.x.Y/100, wheels/100, v*3.6, std::asin(std::clamp(c.B.q.GetForwardVector().Z, -1., 1.))*57.3, std::asin(std::clamp(c.B.q.GetRightVector().Z, -1., 1.))*57.3, ate, c.S.State.bBoosting);
		up0 = up.Z; end = v*3.6; if (landT && t > landT + 2.5) break;
	}
	printf("{\"tag\":\"%s\",\"kmh\":%.0f,\"off\":%.2f,\"deg\":%.0f,\"way\":%d,\"boost\":%d,\"gas\":%d,\"lip\":%.0f,\"flew\":%d,\"landed\":%d,\"air\":%.2f,\"far\":%.1f,\"high\":%.1f,\"roof\":%.1f,\"room\":%.2f,\"impact\":%.1f,\"clean\":%d,\"flips\":%.0f,\"lean\":%.0f,\"nose\":%.0f,\"after\":%.0f,\"slowest\":%.0f,\"end\":%.0f,\"stuck\":%.1f,\"upright\":%d,\"tipped\":%.2f,\"x\":%.1f,\"y\":%.1f,\"hits\":{", tag, R.kmh, R.off, R.deg, R.way, R.boost, R.gas, lip, flew, landed, bestAir, far, high, roof, room, hard, clean, flips, lean, nose, after, slowest, end, stuck, up0 > .7, tipped, c.B.x.X/100, c.B.x.Y/100);
	bool first = true; for (auto& h : c.hits) { printf("%s\"%s\":%.1f", first ? "" : ",", h.first.c_str(), h.second); first = false; } printf("}}\n");
}

// boost: 1 holds it all the way, 2 lets go at the top. gas: 1 holds it all the way, 2 only on the ground
// world  car  stage  then per line on stdin: tag kmh off deg way boost gas from boostAt trace
int main(int, char** v) {
	const UWorld W = load(v[1]); const FCarModel& C = shapeOf(v[2]); const UBuggyTuning T = numbersOf(v[2], atoi(v[3])); char tag[64]; Run R; int trace;
	if (!strcmp(v[2], "?")) return 0;
	fprintf(stderr, "%s stage %s: top %.1f boost %.1f m/s gravity %.2f\n", v[2], v[3], T.TopSpeed, T.BoostTopSpeed, T.Gravity);
	while (scanf("%63s %lf %lf %lf %d %d %d %lf %lf %d", tag, &R.kmh, &R.off, &R.deg, &R.way, &R.boost, &R.gas, &R.from, &R.boostAt, &trace) == 10) { R.trace = trace; go(W, C, T, R, tag); }
}
