// From map-moon/source/car, with gravity that changes along the way and a driver who follows a road.
// Drives the game's own car over a height map. BuggySim.cpp is compiled straight from the game, so the springs, the steering, the flips, the boost
// and the low gravity in the air are the real ones. Only the body bumping into things is simpler than in Unreal: eight corners of its box, no roof.
//   car.py compiles and runs this.
#include "unreal.h"
#include "BuggySim.h"
const FVector FVector::ZeroVector(0, 0, 0), FVector::UpVector(0, 0, 1);
const FQuat FQuat::Identity;
#include "BuggySim.cpp"

namespace
{
	const float* H; const float* Fade = nullptr; int NX, NY; double LX, LY, CELL; int Kind; // heights in metres, map axes: +Y is north. Unreal's Y points the other way
	const UPhysicalMaterial Mats[6] = { {{0}}, {{1}}, {{2}}, {{3}}, {{4}}, {{5}} };

	double Height(double x, double y) // cm in, cm out
	{
		double u = (x / 100. - LX) / CELL, v = (-y / 100. - LY) / CELL; const int i = std::min(std::max(int(u), 0), NX - 2), j = std::min(std::max(int(v), 0), NY - 2); u = std::min(std::max(u - i, 0.), 1.); v = std::min(std::max(v - j, 0.), 1.);
		const float* p = H + size_t(j) * NX + i; return ((p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[NX] * (1 - u) + p[NX + 1] * u) * v) * 100.;
	}
	double FadeAt(double mx, double my) { const int i = std::min(std::max(int((mx - LX) / CELL + .5), 0), NX - 1), j = std::min(std::max(int((my - LY) / CELL + .5), 0), NY - 1); return Fade[size_t(j) * NX + i]; }
	FVector NormalAt(double x, double y) { const double e = 25.; return FVector(Height(x - e, y) - Height(x + e, y), Height(x, y - e) - Height(x, y + e), 2 * e).GetSafeNormal(); }
	double Gap(const FVector& P, double R) { const FVector N = NormalAt(P.X, P.Y); return (P.Z - Height(P.X, P.Y)) * N.Z - R; }

	bool Trace(FHitResult& Hit, const FVector& A, const FVector& B, double R, int Steps)
	{
		double t0 = 0., g0 = Gap(A, R);
		if (g0 <= 0) { Hit.Time = 0; }
		else
		{
			bool bFound = false; double t1 = 1.;
			for (int k = 1; k <= Steps; ++k) { t1 = double(k) / Steps; if (Gap(A + (B - A) * t1, R) <= 0) { bFound = true; break; } t0 = t1; }
			if (!bFound) return false;
			for (int k = 0; k < 9; ++k) { const double m = (t0 + t1) / 2; (Gap(A + (B - A) * m, R) <= 0 ? t1 : t0) = m; }
			Hit.Time = t1;
		}
		const FVector C = A + (B - A) * Hit.Time, N = NormalAt(C.X, C.Y);
		Hit.ImpactNormal = N; Hit.ImpactPoint = C - N * R; Hit.Distance = (C - A).Size(); Hit.PhysMaterial.P = &Mats[Kind]; return true;
	}
}
bool UWorld::SweepSingleByChannel(FHitResult& Hit, const FVector& A, const FVector& B, const FQuat&, int, const FCollisionShape& S, const FCollisionQueryParams&) const { return Trace(Hit, A, B, S.R, 6); }
bool UWorld::LineTraceSingleByChannel(FHitResult& Hit, const FVector& A, const FVector& B, int, const FCollisionQueryParams&) const { return Trace(Hit, A, B, 0., std::min(24, 1 + int((B - A).Size() / 60.))); }

extern "C" void world(const float* h, int nx, int ny, double lx, double ly, double cell, int kind) { H = h; NX = nx; NY = ny; LX = lx; LY = ly; CELL = cell; Kind = kind; }

/** Share of gravity in the air at every point of the height map, or null for the same everywhere. */
extern "C" void fade(const float* g) { Fade = g; }

/** Settings of one drive. Metres, seconds, map axes. car: 0 a new buggy, 1 today's, 2 with every upgrade. */
struct Drive
{
	double x, y, heading, speed;      // heading in radians, counter-clockwise from east
	double seconds, gravity;          // share of gravity in the air
	double edge_a, edge_b, edge_in, edge_up;  // the oval where the dust cloud stands, and how fast it throws cars back in and up. edge_in 0 is no cloud. edge_up below 0: no throwing, the car comes back over the other side, that many metres inside
	double why_from, why_to, why_height;          // the lever: seconds without gravity, and how high the car floats. Height 0 only sets gravity to zero
	double flip_min_air;              // 0 leaves it as it is
	double vx, vy, vz;                // speed at the start, instead of speed, if any of them isn't 0
	int car, npath, reached;          // reached: how many points of the path it got to
	const double* path;               // points to steer for, or none: then steer is held
	double throttle, steer, boost_from, boost_to, fill;   // boost button between two times. fill keeps the tank full if 1
	int wander;                       // seed for a player who steers and boosts at random, 0 is off
	double spend;                     // starts to boost whenever the tank is this full, until it's empty. 0 is off
	double gain;                      // share of the tank that fills up by itself every second: tricks, drifts and item boxes in the game
	double air_gas;                   // the gas pedal in the air, if it isn't the same as on the ground. 9 is the same
};

/** out: reason, metres driven, seconds in the air, metres flown, jumps over 6 m, longest jump, landings, bad landings, hardest hit, flips, seconds on side or roof, x, y, z at the end, farthest out in the oval (1 is the edge), highest above ground, body touches, slowest after 3 s, seconds slower than 2 m/s, speed lost in landings, fastest, seconds it lasted, times the cloud threw it back, times it hung in the air so slowly that the game would call it stuck */
extern "C" int drive(Drive* D, double* out, double* trace, int most, double* land, int mostland, int* nland)
{
	UBuggyTuning T;
	T.Dirt = {1.f, 1.f, 1.f, 1.6f, .4f}; T.Grass = {.9f, .94f, .94f, 2.f, .7f}; T.Sand = {.76f, .84f, .87f, 3.4f, .5f};            // Config/DefaultBuggy.ini
	const struct { float Top, Acc, Boost, BoostAcc, Sec, Damp, Trick, Drift, Jump, Brake, Grip; } Stage[3] = { {17.2f, 10, 20.8f, 14, 2, .7f, .7f, .64f, 1, 1, 1}, {21, 13, 26.4f, 19, 3.2f, 1, 1, 1, 1, 1, 1}, {22, 16.5f, 27.5f, 21, 4, 1.45f, 1.4f, 1.4f, 1.15f, 1.15f, 1.1f} }; // data/cars.csv and garage_stats.csv
	const auto& S = Stage[D->car]; T.TopSpeed = S.Top; T.EngineAccel = S.Acc; T.BoostTopSpeed = S.Boost; T.BoostAccel = S.BoostAcc; T.BoostSeconds = S.Sec;
	T.SteerAngleFast = T.SteerAngleSlow - (T.SteerAngleSlow - T.SteerAngleFast) * S.Top / 21.f; T.DriftHoldSpeed *= S.Top / 21.f; T.DampingIn *= S.Damp; T.DampingOut *= S.Damp; T.LandingAbsorb *= S.Damp; T.Gravity /= S.Jump; T.SideGrip *= S.Grip;
	if (D->flip_min_air > 0) T.FlipMinAir = float(D->flip_min_air);

	UWorld World; AActor Me; FBuggySim Sim; Chaos::FRigidBodyHandle_Internal B;
	const double Wheels[4][3] = { {104.5, -98.8, 49.3}, {104.5, 98.8, 49.3}, {-104, -98.8, 56.9}, {-104, 98.8, 56.9} };                 // CarModels.h
	for (int i = 0; i < 4; ++i) Sim.Mounts[i] = FVector(Wheels[i][0], Wheels[i][1], Wheels[i][2] - 82.);
	Sim.World = &World; Sim.Self = &Me; Sim.WaterLevel = -1e7f; Sim.State.Boost = float(D->fill > 0 ? 1. : .5); Sim.AirGravity = float(D->gravity);
	const FVector Half(158, 78, 26); B.Mass = 900.; B.Com = FVector(0, 0, -16);
	const FVector I(B.Mass / 3. * (Half.Y * Half.Y + Half.Z * Half.Z) * 1.5, B.Mass / 3. * (Half.X * Half.X + Half.Z * Half.Z) * 1.25, B.Mass / 3. * (Half.X * Half.X + Half.Y * Half.Y) * 1.15);
	{
		const double x = D->x * 100., y = -D->y * 100.; const FVector N = NormalAt(x, y), F(std::cos(D->heading), -std::sin(D->heading), 0);
		B.Rot = FRotationMatrix::MakeFromZX(N, F).ToQuat(); B.Pos = FVector(x, y, Height(x, y)) + N * 86.; B.Vel = B.Rot.GetForwardVector() * (D->speed * 100.); if (D->vx || D->vy || D->vz) { B.Vel = FVector(D->vx, -D->vy, D->vz) * 100.; B.Pos.Z += 60.; }
	}
	const double Dt = 1. / 120.; double Dist = 0, Air = 0, Flown = 0, Long = 0, Hard = 0, Flips = 0, Lying = 0, Far = 0, High = 0, Slowest = 99, Slow = 0, Lost = 0, Fast = 0; int Hops = 0, Lands = 0, Bad = 0, Touch = 0, Thrown = 0, Why = 0, Leg = 0, Rec = 0; FVector Off; bool bUp = false, bTouched = false; double Watch = -1, Before = 0, Worst = 1; uint32 Seed = uint32(D->wander) * 2654435761u; double WSteer = 0, WGas = 1; bool WBoost = false, bSpend = false; double Roof = 0, Time = 0, Hang = 0; int Hung = 0;
	auto Rand = [&Seed] { Seed ^= Seed << 13; Seed ^= Seed >> 17; Seed ^= Seed << 5; return double(Seed) / 4294967296.; };
	*nland = 0;
	const int Steps = int(D->seconds * 120);
	for (int k = 0; k < Steps; ++k)
	{
		const double t = k * Dt; FBuggyInput In; Time = t; In.Throttle = float(D->throttle); In.Steer = float(D->steer); In.bBoost = t >= D->boost_from && t < D->boost_to;
		if (D->fill > 0) Sim.State.Boost = 1.f;
		const double mx = B.Pos.X / 100., my = -B.Pos.Y / 100.;
		if (D->wander)
		{
			if (k % 90 == 0) { const double r = Rand(); WSteer = r < .4 ? 0 : r < .7 ? -Rand() : Rand(); WBoost = Rand() < .25; WGas = Rand() < .06 ? -1 : 1; }
			In.Steer = float(WSteer); In.bBoost = WBoost; if (D->throttle > 0) In.Throttle = float(WGas);
		}
		if (D->npath)
		{
			while (Leg < D->npath - 1 && (std::hypot(D->path[2 * Leg] - mx, D->path[2 * Leg + 1] - my) < 11. || (Leg + 1 < D->npath && (D->path[2 * Leg + 2] - D->path[2 * Leg]) * (mx - D->path[2 * Leg]) + (D->path[2 * Leg + 3] - D->path[2 * Leg + 1]) * (my - D->path[2 * Leg + 1]) > 0))) ++Leg;
			const double dx = D->path[2 * Leg] - mx, dy = D->path[2 * Leg + 1] - my;
			if (Leg == D->npath - 1 && std::hypot(dx, dy) < 6.) { Why = 4; break; }
			const FVector Go = Sim.State.GroundedWheels ? B.Rot.GetForwardVector() : B.Vel; const double Want = std::atan2(dy, dx), Is = std::atan2(-Go.Y, Go.X), E = std::remainder(Want - Is, 2 * PI);
			In.Steer = float(std::min(1., std::max(-1., -E * 2.4)));                                            // + is right in the game
		}
		Sim.State.Boost = std::min(1.f, Sim.State.Boost + float(D->gain * Dt));
		if (D->spend > 0) { if (Sim.State.Boost > D->spend) bSpend = true; else if (Sim.State.Boost < .05) bSpend = false; In.bBoost = bSpend; }
		if (D->air_gas < 8 && !Sim.State.GroundedWheels) In.Throttle = float(D->air_gas);
		const bool bWhy = t >= D->why_from && t < D->why_to; Sim.AirGravity = float(bWhy ? 0. : Fade ? FadeAt(mx, my) : D->gravity); Sim.bFly = bWhy && D->why_height > 0;
		if (Sim.bFly) { const FVector A = B.Pos + FVector(B.Vel.X, B.Vel.Y, 0).GetSafeNormal() * 900.; Sim.FlyZ = float(std::max(Height(B.Pos.X, B.Pos.Y), Height(A.X, A.Y)) + D->why_height * 100.); }
		B.Force = B.Torque = FVector(); Sim.Step(float(Dt), B, In, T);
		// ---- the dust cloud at the edge of the moon: whoever drives or flies in gets thrown back in a bow. The game turns the nose along the flight by itself
		if (D->edge_in > 0 && D->edge_up < 0 && std::hypot(mx / D->edge_a, my / D->edge_b) > 1.)
		{
			const double R = std::hypot(mx / D->edge_a, my / D->edge_b), F = -(1. + D->edge_up / std::hypot(mx, my)) / R, Up = B.Pos.Z - Height(B.Pos.X, B.Pos.Y);
			B.Pos.X *= F; B.Pos.Y *= F; B.Pos.Z = Height(B.Pos.X, B.Pos.Y) + std::max(Up, 90.); ++Thrown;       // same speed, same height above the ground
		}
		else if (D->edge_in > 0 && std::hypot(mx / D->edge_a, my / D->edge_b) > 1.)
		{
			FVector Out(mx / D->edge_a / D->edge_a, -my / D->edge_b / D->edge_b, 0); Out = Out.GetSafeNormal(); const double V = B.Vel | Out;
			if (V > -D->edge_in * 50.) { FVector Along = B.Vel - Out * V; Along.Z = 0; B.Vel = Along * .6 - Out * (D->edge_in * 100.) + FVector(0, 0, D->edge_up * 100.); Sim.ClearAir(); ++Thrown; }
		}
		// ---- move the body
		B.Force.Z -= 981. * B.Mass; B.Vel += B.Force * (Dt / B.Mass);
		const FQuat Q = B.Rot; FVector w = Q.Inverse().RotateVector(B.Spin), q = Q.Inverse().RotateVector(B.Torque); const FVector Iw(I.X * w.X, I.Y * w.Y, I.Z * w.Z); q = q - (w ^ Iw); w += FVector(q.X / I.X, q.Y / I.Y, q.Z / I.Z) * Dt; B.Spin = Q.RotateVector(w) * (1. - .05 * Dt); if (B.Spin.Size() > 14.) B.Spin = B.Spin * (14. / B.Spin.Size());
		// ---- the box against the ground: friction .12, a bounce of .15
		bool bBody = false; FVector Away;
		for (int c = 0; c < 8; ++c)
		{
			const FVector Corner = Q.RotateVector(FVector(c & 1 ? Half.X : -Half.X, c & 2 ? Half.Y : -Half.Y, c & 4 ? Half.Z : -Half.Z)), P = B.Pos + Corner; const double g = P.Z - Height(P.X, P.Y); if (g > 0) continue;
			const FVector N = NormalAt(P.X, P.Y), Com = B.Pos + Q.RotateVector(B.Com), r = P - Com, V = B.Vel + (B.Spin ^ r); const double Vn = V | N; bBody = true; Away = N; B.Pos += N * std::min(-g * N.Z * .3, 6.);
			if (Vn >= 0) continue;
			auto Inv = [&](const FVector& a) { FVector b = Q.Inverse().RotateVector(a); return Q.RotateVector(FVector(b.X / I.X, b.Y / I.Y, b.Z / I.Z)); };
			const double J = -Vn * 1.15 / (1. / B.Mass + (N | (Inv(r ^ N) ^ r))); FVector P2 = N * J; const FVector Side = V - N * Vn; if (Side.Size() > 1.) P2 -= Side.GetSafeNormal() * (.12 * J); B.Vel += P2 / B.Mass; B.Spin += Inv(r ^ P2);
		}
		if (bBody) { Sim.Scrape(Away); if (!bTouched) ++Touch; }
		bTouched = bBody;
		{ const FVector Was = B.Pos + B.Rot.RotateVector(B.Com); const double a = B.Spin.Size() * Dt; if (a > 1e-9) { const FVector A = B.Spin.GetSafeNormal() * std::sin(a / 2); B.Rot = FQuat(A.X, A.Y, A.Z, std::cos(a / 2)) * B.Rot; B.Rot.Normalize(); } B.Pos = Was + B.Vel * Dt - B.Rot.RotateVector(B.Com); }
		// ---- what happened
		const double Flat = B.Vel.Size2D() / 100., Above = (B.Pos.Z - Height(B.Pos.X, B.Pos.Y)) / 100. - .8, Z = B.Rot.GetUpVector().Z; Dist += Flat * Dt; Far = std::max(Far, std::hypot(mx / std::max(D->edge_a, 1.), my / std::max(D->edge_b, 1.))); High = std::max(High, Above); Fast = std::max(Fast, B.Vel.Size() / 100.);
		if (t > 3) Slowest = std::min(Slowest, B.Vel.Size() / 100.);
		if (B.Vel.Size() < 200.) Slow += Dt;
		const bool bAir = Sim.State.GroundedWheels == 0;
		if (bAir && !bUp) { Off = B.Pos; bUp = true; Before = Flat; }
		if (bAir) { Air += Dt; if (!bBody) Before = Flat; }
		if (Z < .4 && !bAir) Lying += Dt;
		if (Z < .4 && B.Vel.Size() < 500.) Roof += Dt; else Roof = 0;
		if (bAir && B.Vel.Size() < 500.) { Hang += Dt; if (Hang > 2.6 && Hang - Dt <= 2.6) ++Hung; } else Hang = 0;        // the game takes this for a car on its roof and puts it back on the ground, see WatchForTrouble in BuggyPawn.cpp
		if (Watch >= 0) { Watch += Dt; Worst = std::min(Worst, Z); if (Watch >= .8) { const double Keep = Flat / std::max(1., land[8 * (Rec - 1) + 4]); land[8 * (Rec - 1) + 5] = Worst; land[8 * (Rec - 1) + 6] = Keep; land[8 * (Rec - 1) + 7] = Touch; Watch = -1; if (Worst < .5) ++Bad; Lost += std::max(0., 1. - Keep); } }
		FBuggyLanding L;
		while (Sim.TakeLanding(L))
		{
			const double F = std::hypot(B.Pos.X - Off.X, B.Pos.Y - Off.Y) / 100.; bUp = false; Flips += std::abs(L.Flips);
			if (L.AirTime > .25) { Flown += F; Long = std::max(Long, F); Hops += F > 6.; ++Lands; }
			if (F > 6. && Rec < mostland && Watch < 0) { const FVector N = NormalAt(B.Pos.X, B.Pos.Y); double* q = land + 8 * Rec++; q[0] = B.Pos.X / 100.; q[1] = -B.Pos.Y / 100.; q[2] = F; q[3] = L.AirTime; q[4] = Before; q[5] = Z; q[6] = 1; q[7] = N.Z; Watch = 0; Worst = 1; Hard = std::max(Hard, double(L.Impact)); }
		}
		if (!bAir) bUp = false;
		if (trace && k % 4 == 0 && k / 4 < most) { double* q = trace + 10 * (k / 4); q[0] = B.Pos.X / 100.; q[1] = -B.Pos.Y / 100.; q[2] = B.Pos.Z / 100. - .82; q[3] = Flat; q[4] = Above; q[5] = bAir; q[6] = std::atan2(-B.Rot.GetForwardVector().Y, B.Rot.GetForwardVector().X); q[7] = std::asin(std::min(1., std::max(-1., B.Rot.GetForwardVector().Z))); q[8] = Z; q[9] = Sim.State.AirFlips; }
		if (Roof > 2.6) { Why = 2; break; }                                                                      // the game puts it back on its wheels
		if (mx < LX + 6 || my < LY + 6 || mx > LX + (NX - 1) * CELL - 6 || my > LY + (NY - 1) * CELL - 6) { Why = 3; break; }
	}
	D->reached = Leg + (Why == 4); *nland = Watch >= 0 ? Rec - 1 : Rec;
	const double R[24] = { double(Why), Dist, Air, Flown, double(Hops), Long, double(Lands), double(Bad), Hard, Flips, Lying, B.Pos.X / 100., -B.Pos.Y / 100., B.Pos.Z / 100., Far, High, double(Touch), Slowest, Slow, Lost, Fast, Time, double(Thrown), double(Hung) };
	std::copy(R, R + 24, out); return Why;
}
