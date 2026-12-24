// One car: the game's driving code on a rigid body that bumps into the map, and the rules around it that get a car going again.
#pragma once
#include "unreal.h"
#include "BuggySim.h"
#include "CarModels.h"

const FCarModel& ShapeOf(const std::string& Name);            // cars.inl, made by drive.py
UBuggyTuning NumbersOf(const std::string& Name, int Stage);   // 0 new, 1 today's with two thirds of its upgrades, 2 everything

/** Everything about a level besides its triangles. drive.py writes it as text. All in centimetres. */
struct Level {
	Mesh M; double water = -1e9, deepest = 110, air = 1, flipAfter = 0; FVector low, high;
	struct Spot { std::string kind; FVector at, ahead; }; std::vector<Spot> spots;
	struct Jet { FVector at; double radius; FVector speed; bool cannon; FVector target; double seconds; }; std::vector<Jet> jets;
	std::map<std::string, double> over; // how high each car's wheels are above the water on its board
	std::vector<std::string> names;
	/** A race: the middle of the road every two metres, shortcuts, and where the jumps are, in metres along it. */
	struct Mark { FVector at; double half; }; struct Lane { double start, end; std::vector<Mark> marks; }; std::vector<Mark> road; std::vector<Lane> cuts; std::vector<std::pair<double, double>> jumps; double first = 0, length = 0;
};

struct Contact { FVector at, n; double deep; int piece; };

struct Body {
	const Level& L; UWorld W; const FCarModel& C; UBuggyTuning T; Chaos::FRigidBodyHandle_Internal B; FBuggySim S; std::string name;
	std::vector<Contact> K; std::vector<double> sum, first; std::vector<FVector> ball; double radius = 0;
	FVector pushed; double pushedMost = 0; Contact worst{}; // what bumping did to the speed since the last look, and the hardest one
	double now = 0; FBuggyInput In;

	Body(const Level& l, const std::string& Name, int Stage) : L(l), W(l.M), C(ShapeOf(Name)), T(NumbersOf(Name, Stage)), name(Name) {
		for (int i = 0; i < 4; ++i) { S.Mounts[i] = C.Wheels[i] - FVector(0, 0, C.HullHeight); S.Radii[i] = C.Radius[i]; }
		S.World = &W; S.WaterLevel = L.water; S.State.Boost = T.StartBoost; S.Place.AirGravity = L.air; S.Place.FlipMinAir = L.flipAfter;
		// Hull and roof are one body in the game: their weight goes by volume, and CentreOfMass moves the result.
		const FVector h = C.Hull; const double r = C.RoofSize.X, l1 = std::max(0., double(C.RoofSize.Y) - r), v0 = 8 * h.X * h.Y * h.Z, v1 = 3.14159 * r * r * (2 * l1 + 4 * r / 3), m0 = C.Mass * v0 / (v0 + v1), m1 = C.Mass - m0;
		const FVector mid = C.Roof * (m1 / C.Mass), d = C.Roof - mid; B.m = C.Mass; B.com = mid + FVector(0, 0, C.CentreOfMass);
		FVector I = FVector(h.Y * h.Y + h.Z * h.Z, h.X * h.X + h.Z * h.Z, h.X * h.X + h.Y * h.Y) * (m0 / 3) + FVector(1, 0, 1) * (m1 * (r * r * .4 + l1 * l1 / 3 + l1 * r * .5)) + FVector(0, 1, 0) * (m1 * r * r * .45);
		I += FVector(d.Z * d.Z + d.Y * d.Y, d.X * d.X + d.Z * d.Z, d.X * d.X + d.Y * d.Y) * m1 + FVector(mid.Z * mid.Z, mid.X * mid.X + mid.Z * mid.Z, mid.X * mid.X) * m0; B.inertia = I * C.Inertia;
		for (double y : {-1., 0., 1.}) ball.push_back(C.Roof + FVector(0, y * l1, 0)); radius = r;
	}
	FVector up() const { return B.q.GetUpVector(); } FVector nose() const { return B.q.GetForwardVector(); }
	double foot() const { return B.x.Z - C.HullHeight; }

	/** The box against one triangle: cut the triangle to the box, then push the shortest way out that the triangle's front allows. */
	void touchBox(const Tri& t) {
		const FVector h = C.Hull; FVector p[12], q[12]; int n = 3; p[0] = B.q.UnrotateVector(t.a - B.x); p[1] = B.q.UnrotateVector(t.b - B.x); p[2] = B.q.UnrotateVector(t.c - B.x);
		const FVector tn = B.q.UnrotateVector(t.n); if ((p[0] | tn) > 0) return; // the middle of the car is behind it
		for (int a = 0; a < 3; ++a) for (int s = -1; s <= 1; s += 2) {
			const double most = a == 0 ? h.X : a == 1 ? h.Y : h.Z; const auto away = [&](const FVector& v) { return s * (a == 0 ? v.X : a == 1 ? v.Y : v.Z) - most; }; int m = 0;
			for (int i = 0; i < n; ++i) { const FVector &u = p[i], &v = p[(i + 1) % n]; const double du = away(u), dv = away(v); if (du <= 0) q[m++] = u; if ((du < 0) != (dv < 0) && du != dv && du != 0 && dv != 0) q[m++] = u + (v - u) * (du / (du - dv)); if (m > 10) break; }
			n = m; if (!n) return; std::copy(q, q + n, p);
		}
		// the ways out: along the triangle's front, or off one side of the box
		double best = (std::abs(tn.X) * h.X + std::abs(tn.Y) * h.Y + std::abs(tn.Z) * h.Z + (p[0] | tn)) * .9; FVector out = tn;
		for (int a = 0; a < 3; ++a) for (int s = -1; s <= 1; s += 2) {
			const FVector side(a == 0 ? s : 0, a == 1 ? s : 0, a == 2 ? s : 0); if ((side | tn) < .15) continue; // the car goes this way, so the obstacle leaves through the other side
			double far = -1e9; for (int i = 0; i < n; ++i) far = std::max(far, p[i] | side); const double d = far + (a == 0 ? h.X : a == 1 ? h.Y : h.Z); if (d < best) { best = d; out = side; }
		}
		const FVector world = B.q.RotateVector(out);
		for (int i = 0; i < n; ++i) { // how deep each corner is: the way back along the push until the box ends
			double d = 1e9; for (int a = 0; a < 3; ++a) { const double o = a == 0 ? out.X : a == 1 ? out.Y : out.Z, v = a == 0 ? p[i].X : a == 1 ? p[i].Y : p[i].Z, m = a == 0 ? h.X : a == 1 ? h.Y : h.Z; if (std::abs(o) > 1e-6) d = std::min(d, (m + v * (o > 0 ? 1 : -1)) / std::abs(o)); }
			if (d > 0) K.push_back({B.x + B.q.RotateVector(p[i]), world, d, t.piece});
		}
	}
	void contacts() {
		K.clear(); const FVector X = B.q.RotateVector({C.Hull.X, 0, 0}), Y = B.q.RotateVector({0, C.Hull.Y, 0}), Z = B.q.RotateVector({0, 0, C.Hull.Z});
		const double e[3] = {std::abs(X.X) + std::abs(Y.X) + std::abs(Z.X), std::abs(X.Y) + std::abs(Y.Y) + std::abs(Z.Y), std::abs(X.Z) + std::abs(Y.Z) + std::abs(Z.Z)}, c[3] = {B.x.X, B.x.Y, B.x.Z};
		FVector b[3]; for (int i = 0; i < 3; ++i) b[i] = B.x + B.q.RotateVector(ball[i]);
		const double r = radius, lo[3] = {std::min({b[0].X, b[1].X, b[2].X}) - r, std::min({b[0].Y, b[1].Y, b[2].Y}) - r, std::min({b[0].Z, b[1].Z, b[2].Z}) - r}, hi[3] = {std::max({b[0].X, b[1].X, b[2].X}) + r, std::max({b[0].Y, b[1].Y, b[2].Y}) + r, std::max({b[0].Z, b[1].Z, b[2].Z}) + r};
		for (const auto& f : W.close) {
			const Tri& t = L.M.tris[f.tri];
			if (f.lo[0] < c[0] + e[0] && f.hi[0] > c[0] - e[0] && f.lo[1] < c[1] + e[1] && f.hi[1] > c[1] - e[1] && f.lo[2] < c[2] + e[2] && f.hi[2] > c[2] - e[2]) touchBox(t);
			if (f.lo[0] < hi[0] && f.hi[0] > lo[0] && f.lo[1] < hi[1] && f.hi[1] > lo[1] && f.lo[2] < hi[2] && f.hi[2] > lo[2])
				for (int i = 0; i < 3; ++i) { const double a = (b[i] - t.a) | t.n; if (a < 0 || a > r) continue; const FVector p = closest(b[i], t), d = b[i] - p; const double k = d.Size(); if (k < r) K.push_back({p, k > 1 ? d / k : t.n, r - k, t.piece}); }
		}
		if (K.size() > 40) { std::partial_sort(K.begin(), K.begin() + 40, K.end(), [](auto& p, auto& q) { return p.deep > q.deep; }); K.resize(40); }
	}
	void step(double dt) {
		W.gather(B.x); B.force = B.torque = {}; S.Step(dt, B, In, T);
		B.v += (B.force / B.m + FVector(0, 0, -981)) * dt; B.w += B.Turn(B.torque) * dt; B.w *= 1 - .05 * dt; if (B.w.Size() > 14) B.w = B.w.GetSafeNormal() * 14;
		contacts(); const FVector com = B.x + B.q.RotateVector(B.com), before = B.v; const size_t n = K.size(); first.assign(n, 0); sum.assign(n, 0);
		for (size_t i = 0; i < n; ++i) first[i] = (B.v + (B.w ^ (K[i].at - com))) | K[i].n;
		for (int k = 0; k < 12 && n; ++k) for (size_t i = 0; i < n; ++i) {
			const Contact& c = K[i]; const FVector r = c.at - com, v = B.v + (B.w ^ r); const double vn = v | c.n, want = (first[i] < -100 ? -.15 * first[i] : 0) + std::min(c.deep * 8, 150.), e = 1 / B.m + ((B.Turn(r ^ c.n) ^ r) | c.n);
			double j = (want - vn) / e; const double had = sum[i]; sum[i] = std::max(0., had + j); j = sum[i] - had; if (j == 0) continue; FVector J = c.n * j;
			const FVector slide = v - c.n * vn; const double sv = slide.Size(); if (sv > 1) { const FVector t = slide / sv; const double f = 1 / B.m + ((B.Turn(r ^ t) ^ r) | t); J -= t * std::min(sv / f, .12 * std::abs(j)); }
			B.v += J / B.m; B.w += B.Turn(r ^ J);
		}
		int w = -1; for (size_t i = 0; i < n; ++i) if (sum[i] > 0 && (w < 0 || sum[i] > sum[w])) w = (int)i;
		if (w >= 0) { pushed += B.v - before; if (sum[w] / B.m > pushedMost) { pushedMost = sum[w] / B.m; worst = K[w]; } if (!bounce(K[w].n, before)) S.Scrape(K[w].n); }
		const FVector next = com + B.v * dt; const double a = B.w.Size() * dt; if (a > 1e-9) { const FVector x = B.w.GetSafeNormal() * std::sin(a / 2); B.q = FQuat(x.X, x.Y, x.Z, std::cos(a / 2)) * B.q; B.q.Normalize(); } B.x = next - B.q.RotateVector(B.com); now += dt;
	}
	/** The bumper car bounces off walls, as in NewCars.cpp. */
	double bounceRest = 0;
	bool bounce(const FVector& Away, const FVector& V) {
		if (name != "BumperCar") return false; const FVector wall = Away.GetSafeNormal2D(); const double into = -(V | wall); if (Away.Z > .55 || wall.Size() < .5 || into < 250 || now < bounceRest) return false;
		bounceRest = now + .22; const double v = V.Size2D(); const FVector back = (FVector(V.X, V.Y, 0) + wall * (2 * into)).GetSafeNormal() * v * .9; B.v = {back.X, back.Y, std::max(V.Z, 60.)};
		B.w = {0, 0, FMath::Clamp(FMath::FindDeltaAngleDegrees(nose().Rotation().Yaw, back.Rotation().Yaw) * RAD * 2.2, -4.5, 4.5)}; return true;
	}

	// ---- on the water: WaterSkin.cpp. Fast cars surf, a boat floats
	bool surfs = false;
	void water(double dt) {
		if (L.water <= -5000) return; const double deck = L.water + (C.bFloats ? -C.Draft : over()), pace = B.v.Size() * .01; const bool was = surfs;
		surfs = C.bFloats ? foot() > L.water - 150 : was ? pace > 7 : pace > 9 && foot() > L.water - 30;
		if (surfs && !was) W.skin = std::min(deck, foot() - 5); if (surfs) W.skin = W.skin > deck ? deck : std::min(deck, W.skin + 700 * dt); else W.skin = -1e9; S.WaterLevel = surfs ? deck + 6 : L.water;
	}
	double over() const { const auto i = L.over.find(name); return i == L.over.end() ? 20 : i->second; }

	/** ABuggyPawn::PlaceAt */
	void place(const FVector& Where, const FVector& Heading, double Speed) {
		FHitResult H; FVector g = Where, u(0, 0, 1); const double skin = W.skin; W.skin = -1e9; if (W.below(H, Where + FVector(0, 0, 250), 20250)) { g = H.ImpactPoint; u = H.ImpactNormal; } W.skin = skin;
		B.q = FRotationMatrix::MakeFromZX(u, Heading.GetSafeNormal2D()).ToQuat(); B.x = g + u * (C.HullHeight + 14); B.v = nose() * Speed * 100; B.w = {}; S.ClearAir(); S.State.WaterDepth = 0; still = lying = hard = 0; pushed = {}; pushedMost = 0;
	}

	// ---- ABuggyPawn::WatchForTrouble, at the game's own pace
	struct Safe { FVector at, ahead; double when; }; std::vector<Safe> safe; double safeTimer = 0, still = 0, lying = 0, hard = 0, hopRest = 0, lastRescue = -99; int hops = 0;
	const char* trouble = nullptr; // set in the moment it happens: hop, lying, or why it was put back
	bool rescued = false;
	void rescue(const char* why) {
		trouble = why; rescued = true; while (safe.size() > 1 && now - safe.back().when < 1) safe.pop_back(); const bool again = now - lastRescue < 5; lastRescue = now;
		if (!safe.empty() && !again) { const Safe s = safe.back(); safe.pop_back(); place(s.at, s.ahead, 5); return; }
		const Level::Spot* best = nullptr; double near = 1e30; for (auto& s : L.spots) if (s.kind == "Recovery") { const double d = FVector::DistSquared(s.at, B.x); if (d < near) { near = d; best = &s; } }
		safe.clear(); if (best) place(best->at, best->ahead, 0);
	}
	void watch(double dt) {
		trouble = nullptr; rescued = false; const FBuggyState& s = S.State; const double v = B.v.Size(); const FVector u = up(); safeTimer -= dt;
		if (safeTimer <= 0 && s.GroundedWheels == 4 && s.GroundNormal.Z > .88 && u.Z > .85 && v > 300 && s.WaterDepth < 5 && !s.bDrifting) { safeTimer = .45; safe.push_back({B.x, nose(), now}); if (safe.size() > 12) safe.erase(safe.begin()); }
		const bool out = B.x.X < L.low.X || B.x.Y < L.low.Y || B.x.X > L.high.X || B.x.Y > L.high.Y || B.x.Z < L.low.Z; if (out || s.WaterDepth > L.deepest) { rescue(out ? "left the map" : "deep water"); return; }
		const bool hangs = L.air < .9 && s.AirTime > .3 && (u.Z >= .4 || v > 50); lying = s.GroundedWheels < 2 && v < 350 && !hangs ? lying + dt : 0; if (lying > .55) { lying = -.6; B.v.Z += 520; S.ClearAir(); trouble = "lying"; }
		hard = (u.Z < .4 || s.GroundedWheels == 0) && v < 500 && !hangs ? hard + dt : 0; still = std::abs(In.Throttle) > .5 && v < 90 && (!In.bDrift || std::abs(In.Steer) > .25) ? still + dt : 0; hopRest -= dt;
		if (still > .9 && hops < 2) {
			still = 0; ++hops; hopRest = 4; const FVector go = nose().GetSafeNormal2D() * FMath::Sign(In.Throttle), side(-go.Y, go.X, 0); const double lean = std::abs(In.Steer) > .2 ? FMath::Sign(In.Steer) : hops % 2 ? .35 : -1;
			B.v = FVector(0, 0, 430 + 90 * hops) + go * (hops == 1 ? 330 : 120) + side * (lean * (hops == 1 ? 120 : 330)); S.ClearAir(); trouble = "hop";
		} else if (hopRest <= 0) hops = 0;
		if (still > .9 || hard > 2.6) { rescue(still > .9 ? "stuck" : "on its roof"); hops = 0; }
	}
	/** Boost for what it did in the air, ABuggyPawn::HandleLanding. */
	bool landed(FBuggyLanding& l) {
		if (!S.TakeLanding(l)) return false; const int f = FMath::FloorToInt(std::abs(l.Flips) + .3), p = FMath::FloorToInt(std::abs(l.Spins) + .3), n = f + p; double got = 0;
		if (l.bClean) { if (l.AirTime > .7) got += T.AirReward * l.AirTime; if (n) got += (f * T.FlipReward + p * T.SpinReward) * std::pow(n, T.ComboPower - 1); } if (got > 0) S.AddBoost(got); return true;
	}
	double jetRest = 0;
	bool jets(double dt) {
		jetRest -= dt; if (jetRest > 0) return false;
		for (auto& j : L.jets) { const FVector to = B.x - j.at; if (to.Size2D() >= j.radius || to.Z <= -100 || to.Z >= 260) continue; jetRest = 1.5; const double g = 981 * T.Gravity / 9.81; B.v = j.cannon ? (j.target + FVector(0, 0, C.HullHeight) - B.x) / j.seconds + FVector(0, 0, .5 * g * j.seconds) : j.speed; B.w = {}; return true; }
		return false;
	}
	/** One tick of the game: two steps of physics. */
	void tick() { S.World = &W; step(1 / 120.); step(1 / 120.); }
};
