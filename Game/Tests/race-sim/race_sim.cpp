// Full 8-racer standalone race simulator using the game's actual BuggySim.cpp, RaceTrack.cpp, RaceBrain.cpp, and RaceHunt.cpp.
#include "sim_headers.h"
#include "BuggySim.cpp"
#include "RaceTrack.cpp"
#include "RaceBrain.cpp"
#include "RaceHunt.cpp"

#include <fstream>
#include <iostream>
#include <random>
#include <numeric>

// ---- CSV helper
static std::vector<std::vector<std::string>> ReadCSV(const std::string& path) {
    std::vector<std::vector<std::string>> rows;
    std::ifstream f(path);
    std::string line;
    bool first = true;
    while (std::getline(f, line)) {
        if (first && line.size() >= 3 && (unsigned char)line[0] == 0xEF && (unsigned char)line[1] == 0xBB) line = line.substr(3);
        first = false;
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        std::vector<std::string> cols;
        std::string cur;
        for (char c : line) {
            if (c == ',') { cols.push_back(cur); cur.clear(); }
            else cur.push_back(c);
        }
        cols.push_back(cur);
        rows.push_back(std::move(cols));
    }
    return rows;
}

static FRaceData GlobalRaceData;
static std::string GlobalRepoPath;
FRaceData& FRaceData::Get() { return GlobalRaceData; }
float FRaceData::Rule(FName Name) const {
    const float* v = Rules.Find(Name);
    return v ? *v : 0.f;
}
const FRaceTrackRow& FRaceData::Track(FName Name) const {
    for (const auto& track : Tracks) if (track.Name == Name) return track;
    static const FRaceTrackRow unknown;
    return unknown;
}
void FRaceData::Load() {
    Rules.clear(); Types.clear(); Rivals.Reset(); Tracks.Reset();
    auto tracks = ReadCSV(GlobalRepoPath + "/data/race_tracks.csv");
    for (size_t i = 1; i < tracks.size(); ++i) {
        const auto& r = tracks[i];
        if (r.size() < 5) continue;
        FRaceTrackRow track;
        track.Name = FName(r[0]);
        track.RivalPace = std::stof(r[4]);
        if (r.size() > 5 && !r[5].empty()) {
            float wait = std::stof(r[5]);
            if (wait > 0.f) track.RivalWait = wait;
        }
        Tracks.Add(track);
    }
    auto rules = ReadCSV(GlobalRepoPath + "/data/race_rules.csv");
    for (size_t i = 1; i < rules.size(); ++i) {
        if (rules[i].size() >= 2) Rules[FName(rules[i][0])] = std::stof(rules[i][1]);
    }
    auto types = ReadCSV(GlobalRepoPath + "/data/race_types.csv");
    for (size_t i = 1; i < types.size(); ++i) {
        auto& r = types[i];
        if (r.size() < 12) continue;
        FRaceType t;
        t.Name = FName(r[0]); t.Title = r[1];
        t.Mass = std::stof(r[2]); t.TopSpeed = std::stof(r[3]); t.Accel = std::stof(r[4]);
        t.BoostSpeed = std::stof(r[5]); t.BoostSeconds = std::stof(r[6]); t.BoostPerSecond = std::stof(r[7]);
        t.SideGrip = std::stof(r[8]); t.Toughness = std::stof(r[9]); t.RamPower = std::stof(r[10]); t.RamDamage = std::stof(r[11]);
        Types[t.Name] = t;
    }
    auto rivals = ReadCSV(GlobalRepoPath + "/data/race_rivals.csv");
    for (size_t i = 1; i < rivals.size(); ++i) {
        auto& r = rivals[i];
        if (r.size() < 12) continue;
        FRaceRivalRow w;
        w.Name = FName(r[0]); w.Title = r[1]; w.Type = FName(r[2]);
        w.Number = std::stoi(r[3]); w.Grid = std::stoi(r[4]);
        w.Pace = std::stof(r[5]); w.Fight = std::stof(r[6]); w.Brave = std::stof(r[7]);
        w.Slips = std::stof(r[8]); w.ItemWait = std::stof(r[9]); w.Lane = std::stof(r[10]); w.Tricks = std::stof(r[11]);
        if (r.size() >= 16) { w.Ram = std::stof(r[12]); w.Squeeze = std::stof(r[13]); w.Block = std::stof(r[14]); w.Brake = std::stof(r[15]); }
        Rivals.Add(w);
    }
    auto items = ReadCSV(GlobalRepoPath + "/data/race_items.csv");
    for (size_t i = 1; i < items.size() && i < 5; ++i) {
        auto& r = items[i];
        if (r.size() < 11) continue;
        FRaceItemRow it;
        it.Title = r[1]; it.Damage = std::stof(r[2]); it.SpinSeconds = std::stof(r[3]);
        it.Reach = std::stof(r[4]); it.Speed = std::stof(r[5]); it.Radius = std::stof(r[6]);
        it.Seconds = std::stof(r[7]); it.Front = std::stof(r[8]); it.Middle = std::stof(r[9]); it.Back = std::stof(r[10]);
        Items[i] = it;
    }
}

static void LoadRaceData(const std::string& repo) {
    GlobalRepoPath = repo;
    GlobalRaceData.Load();
}

static UBuggyTuning DefaultBuggyTuning() {
    UBuggyTuning T;
    // From Game/Config/DefaultBuggy.ini
    T.Dirt  = {1.0f,  1.0f,  1.0f,  1.6f, 0.4f};
    T.Grass = {0.9f,  0.94f, 0.94f, 2.0f, 0.7f};
    T.Sand  = {0.76f, 0.84f, 0.87f, 3.4f, 0.5f};
    T.Mud   = {0.5f,  0.76f, 0.74f, 3.2f, 1.1f};
    T.Water = {0.7f,  0.82f, 0.78f, 4.2f, 0.3f};
    T.Wood  = {1.05f, 1.0f,  1.0f,  1.4f, 0.9f};
    return T;
}

struct RaceWorld {
    Mesh M;
    std::vector<std::string> PieceNames;
    ARaceTrack Track;
    double SeaZ = 0.0;
    std::string Name;

    bool Load(const std::string& txtPath, const std::string& binPath) {
        if (!M.load(binPath.c_str())) return false;
        std::ifstream f(txtPath);
        if (!f) return false;
        std::string kind;
        while (f >> kind) {
            if (kind == "name") { f >> Name; Track.TrackName = FName(Name); }
            else if (kind == "water") { f >> SeaZ; }
            else if (kind == "step") { f >> Track.Step >> Track.First >> Track.Length; }
            else if (kind == "pt") {
                FVector p; float h, b, sh;
                f >> p.X >> p.Y >> p.Z >> h >> b >> sh;
                Track.Points.Add(p); Track.Half.Add(h); Track.Bank.Add(b); Track.Shoulder.Add(sh);
            }
            else if (kind == "jump") { float l, g; f >> l >> g; Track.Lips.Add(l); Track.Gaps.Add(g); }
            else if (kind == "bridge") { float b; f >> b; Track.Bridges.Add(b); }
            else if (kind == "cut") {
                FRaceCut c; f >> c.Start >> c.End >> c.Length;
                Track.Cuts.Add(c);
            }
            else if (kind == "cpt") {
                FVector p; float h; f >> p.X >> p.Y >> p.Z >> h;
                Track.Cuts.Last().Points.Add(p); Track.Cuts.Last().Half.Add(h);
            }
            else if (kind == "grid") {
                FVector at, hd; f >> at.X >> at.Y >> at.Z >> hd.X >> hd.Y >> hd.Z;
                FTransform t; t.At = at;
                t.Turn = FRotationMatrix::MakeFromZX(FVector::UpVector, hd.GetSafeNormal2D()).ToQuat();
                Track.Grid.Add(t);
            }
            else if (kind == "box") {
                FVector p; f >> p.X >> p.Y >> p.Z;
                Track.Boxes.Add(p);
            }
            else if (kind == "piece") {
                int role; std::string pn; f >> role >> pn;
                M.role.push_back(role);
                PieceNames.push_back(pn);
            }
        }
        Track.BeginPlay();
        return true;
    }
};

// ---- Rigid body + BuggySim wrapper for both BuggyPawn and RaceRival
struct Contact { FVector at, n; double deep; int piece; };

struct SimVehicle {
    UWorld W;
    const Mesh& M;
    Chaos::FRigidBodyHandle_Internal B;
    FBuggySim Sim;
    UBuggyTuning T;
    FVector HullBox = {158, 78, 26};
    float HullHeight = 82.f;
    FVector RoofCenter = {-25, 0, 62};
    float RoofR = 48.f, RoofH = 78.f;
    std::vector<FVector> Balls;
    float BaseTop = 21.f, BaseBoost = 26.4f;
    bool bHold = false, bDown = false, bGhost = false, bPlayer = false;
    FBuggyInput Input;
    std::vector<Contact> K;
    std::vector<double> sum, first;
    int LastHitPiece = -1;
    FVector LastHitNormal = FVector::UpVector;
    double LastHitTime = -99.0;
    double Now = 0.0;
    // WatchForTrouble (player buggy only, matching BuggyPawn.cpp)
    float LyingTime = 0.f, HardTime = 0.f, StuckTime = 0.f, HopRest = 0.f;
    int32 Hops = 0;
    const char* PlayerTrouble = nullptr;
    UPrimitiveComponent RootPrim;

    SimVehicle(const Mesh& m, double seaZ) : W(m), M(m) {
        Sim.World = &W;
        Sim.WaterLevel = (float)seaZ;
    }

    USceneComponent* GetRootComponent() const { return const_cast<UPrimitiveComponent*>(&RootPrim); }
    FVector GetActorForwardVector() const { return B.q.GetForwardVector(); }
    FVector GetActorUpVector() const { return B.q.GetUpVector(); }
    FVector GetActorLocation() const { return B.x; }
    FVector GetVelocity() const { return B.v; }
    const FBuggyState& GetState() const { return Sim.State; }

    void SetupPlayer() {
        bPlayer = true;
        T = DefaultBuggyTuning();
        HullBox = {158, 78, 26}; HullHeight = 82.f;
        RoofCenter = {-25, 0, 62}; RoofR = 48.f; RoofH = 78.f;
        RootPrim.Mass = 900.f;
        InitBody(900.f, {1.5, 1.25, 1.15}, -16.f);
        FVector wh[4] = {{104.5, -98.8, 49.3}, {104.5, 98.8, 49.3}, {-104.0, -98.8, 56.9}, {-104.0, 98.8, 56.9}};
        float rad[4] = {49.f, 49.f, 57.f, 57.f};
        for (int i = 0; i < 4; ++i) { Sim.Mounts[i] = wh[i] - FVector(0, 0, HullHeight); Sim.Radii[i] = rad[i]; }
        BaseTop = T.TopSpeed; BaseBoost = T.BoostTopSpeed;
    }

    void SetupRival(const FRaceType& What) {
        bPlayer = false;
        T = DefaultBuggyTuning();
        T.SpringHz = 1.9f; T.DampingIn = 0.4f; T.DampingOut = 0.34f;
        struct Build { FVector Box; float Height, Base, PhysTrack, PhysRadius; };
        Build bd = What.Name == "Board" ? Build{{138, 58, 26}, 72, 163.8f, 156, 36}
                 : What.Name == "Boat"  ? Build{{168, 112, 30}, 80, 185.6f, 226, 49}
                                        : Build{{160, 88, 28}, 76, 149.4f, 184, 38};
        HullBox = bd.Box; HullHeight = bd.Height;
        RoofCenter = {-10, 0, 60}; RoofR = 34.f; RoofH = 55.f;
        RootPrim.Mass = What.Mass;
        InitBody(What.Mass, {1.6, 1.4, 1.2}, -20.f);
        float X = bd.Base * 0.5f, Y = bd.PhysTrack * 0.5f, Z = bd.PhysRadius - HullHeight;
        Sim.Mounts[0] = {X, -Y, Z}; Sim.Mounts[1] = {X, Y, Z};
        Sim.Mounts[2] = {-X, -Y, Z}; Sim.Mounts[3] = {-X, Y, Z};
        for (float& r : Sim.Radii) r = bd.PhysRadius;
        Sim.WaterLevel = 2.f; // matches RaceRival.cpp
        const UBuggyTuning Car = DefaultBuggyTuning();
        BaseTop = What.TopSpeed * Car.TopSpeed;
        BaseBoost = What.BoostSpeed * Car.BoostTopSpeed;
        T.TopSpeed = BaseTop; T.BoostTopSpeed = BaseBoost;
        T.EngineAccel = What.Accel * Car.EngineAccel;
        T.BoostAccel = What.Accel * Car.BoostAccel;
        T.BoostSeconds = What.BoostSeconds;
        T.DriftHoldSpeed = Car.DriftHoldSpeed;
        T.SideGrip = What.SideGrip;
    }

    void InitBody(double mass, const FVector& inertiaScale, double comZ) {
        const FVector h = HullBox;
        const double r = RoofR, l1 = std::max(0.0, (double)RoofH - r);
        const double v0 = 8 * h.X * h.Y * h.Z;
        const double v1 = 3.14159 * r * r * (2 * l1 + 4 * r / 3);
        const double m0 = mass * v0 / (v0 + v1), m1 = mass - m0;
        const FVector mid = RoofCenter * (m1 / mass), d = RoofCenter - mid;
        B.m = mass; B.com = mid + FVector(0, 0, comZ);
        FVector I = FVector(h.Y * h.Y + h.Z * h.Z, h.X * h.X + h.Z * h.Z, h.X * h.X + h.Y * h.Y) * (m0 / 3)
                  + FVector(1, 0, 1) * (m1 * (r * r * 0.4 + l1 * l1 / 3 + l1 * r * 0.5))
                  + FVector(0, 1, 0) * (m1 * r * r * 0.45);
        I += FVector(d.Z * d.Z + d.Y * d.Y, d.X * d.X + d.Z * d.Z, d.X * d.X + d.Y * d.Y) * m1
           + FVector(mid.Z * mid.Z, mid.X * mid.X + mid.Z * mid.Z, mid.X * mid.X) * m0;
        B.inertia = I * inertiaScale;
        Balls.clear();
        for (double y : {-1.0, 0.0, 1.0}) Balls.push_back(RoofCenter + FVector(0, y * l1, 0));
    }

    void PlaceAt(const FVector& Where, const FVector& Heading, float Speed) {
        FHitResult H; FVector g = Where, u(0, 0, 1);
        if (W.below(H, Where + FVector(0, 0, 250), 3250)) { g = H.ImpactPoint; u = H.ImpactNormal; }
        B.q = FRotationMatrix::MakeFromZX(u, Heading.GetSafeNormal2D()).ToQuat();
        B.x = g + u * (HullHeight + (bPlayer ? 14.f : 10.f));
        B.v = B.q.GetForwardVector() * (Speed * 100.0);
        B.w = FVector::ZeroVector;
        Sim.ClearAir();
        Sim.SpinOut(0.f, 0, 1.f);
        Sim.State.WaterDepth = 0.f;
        LyingTime = HardTime = StuckTime = 0.f; Hops = 0;
        LastHitPiece = -1; LastHitTime = -99.0;
    }

    void Knock(const FVector& Push, float SpinSeconds, float Side) {
        B.v += Push;
        if (SpinSeconds > 0.f) Sim.SpinOut(SpinSeconds, FMath::Max(1, FMath::RoundToInt(SpinSeconds * 1.6f)), Side);
    }

    void AddBoost(float Amount) { Sim.AddBoost(Amount); }
    void SetSpeed(float Top, float BoostTop) { T.TopSpeed = Top; T.BoostTopSpeed = BoostTop; }
    void SetGhost(bool g) { bGhost = g; }

    void touchBox(const Tri& t) {
        const FVector h = HullBox; FVector p[12], q[12]; int n = 3;
        p[0] = B.q.UnrotateVector(t.a - B.x); p[1] = B.q.UnrotateVector(t.b - B.x); p[2] = B.q.UnrotateVector(t.c - B.x);
        const FVector tn = B.q.UnrotateVector(t.n); if ((p[0] | tn) > 0) return;
        for (int a = 0; a < 3; ++a) for (int s = -1; s <= 1; s += 2) {
            const double most = a == 0 ? h.X : a == 1 ? h.Y : h.Z;
            const auto away = [&](const FVector& v) { return s * (a == 0 ? v.X : a == 1 ? v.Y : v.Z) - most; };
            int m = 0;
            for (int i = 0; i < n; ++i) {
                const FVector &u = p[i], &v = p[(i + 1) % n];
                const double du = away(u), dv = away(v);
                if (du <= 0) q[m++] = u;
                if ((du < 0) != (dv < 0) && du != dv && du != 0 && dv != 0) q[m++] = u + (v - u) * (du / (du - dv));
                if (m > 10) break;
            }
            n = m; if (!n) return;
            std::copy(q, q + n, p);
        }
        double best = (std::abs(tn.X) * h.X + std::abs(tn.Y) * h.Y + std::abs(tn.Z) * h.Z + (p[0] | tn)) * 0.9;
        FVector out = tn;
        for (int a = 0; a < 3; ++a) for (int s = -1; s <= 1; s += 2) {
            const FVector side(a == 0 ? s : 0, a == 1 ? s : 0, a == 2 ? s : 0);
            if ((side | tn) < 0.15) continue;
            double far = -1e9; for (int i = 0; i < n; ++i) far = std::max(far, p[i] | side);
            const double d = far + (a == 0 ? h.X : a == 1 ? h.Y : h.Z);
            if (d < best) { best = d; out = side; }
        }
        const FVector world = B.q.RotateVector(out);
        for (int i = 0; i < n; ++i) {
            double d = 1e9;
            for (int a = 0; a < 3; ++a) {
                const double o = a == 0 ? out.X : a == 1 ? out.Y : out.Z;
                const double v = a == 0 ? p[i].X : a == 1 ? p[i].Y : p[i].Z;
                const double m = a == 0 ? h.X : a == 1 ? h.Y : h.Z;
                if (std::abs(o) > 1e-6) d = std::min(d, (m + v * (o > 0 ? 1 : -1)) / std::abs(o));
            }
            if (d > 0) K.push_back({B.x + B.q.RotateVector(p[i]), world, d, t.piece});
        }
    }

    void contacts() {
        K.clear();
        const FVector X = B.q.RotateVector({HullBox.X, 0, 0}), Y = B.q.RotateVector({0, HullBox.Y, 0}), Z = B.q.RotateVector({0, 0, HullBox.Z});
        const double e[3] = {std::abs(X.X) + std::abs(Y.X) + std::abs(Z.X), std::abs(X.Y) + std::abs(Y.Y) + std::abs(Z.Y), std::abs(X.Z) + std::abs(Y.Z) + std::abs(Z.Z)};
        const double c[3] = {B.x.X, B.x.Y, B.x.Z};
        FVector b[3]; for (int i = 0; i < 3; ++i) b[i] = B.x + B.q.RotateVector(Balls[i]);
        const double r = RoofR;
        const double lo[3] = {std::min({b[0].X, b[1].X, b[2].X}) - r, std::min({b[0].Y, b[1].Y, b[2].Y}) - r, std::min({b[0].Z, b[1].Z, b[2].Z}) - r};
        const double hi[3] = {std::max({b[0].X, b[1].X, b[2].X}) + r, std::max({b[0].Y, b[1].Y, b[2].Y}) + r, std::max({b[0].Z, b[1].Z, b[2].Z}) + r};
        for (const auto& f : W.close) {
            const Tri& t = M.tris[f.tri];
            if (f.lo[0] < c[0] + e[0] && f.hi[0] > c[0] - e[0] && f.lo[1] < c[1] + e[1] && f.hi[1] > c[1] - e[1] && f.lo[2] < c[2] + e[2] && f.hi[2] > c[2] - e[2]) touchBox(t);
            if (!bDown && f.lo[0] < hi[0] && f.hi[0] > lo[0] && f.lo[1] < hi[1] && f.hi[1] > lo[1] && f.lo[2] < hi[2] && f.hi[2] > lo[2]) {
                for (int i = 0; i < 3; ++i) {
                    const double a = (b[i] - t.a) | t.n;
                    if (a < 0 || a > r) continue;
                    const FVector p = closest(b[i], t), d = b[i] - p;
                    const double k = d.Size();
                    if (k < r) K.push_back({p, k > 1 ? d / k : t.n, r - k, t.piece});
                }
            }
        }
        if (K.size() > 40) { std::partial_sort(K.begin(), K.begin() + 40, K.end(), [](auto& p, auto& q) { return p.deep > q.deep; }); K.resize(40); }
    }

    void StepPhysics(double dt) {
        W.gather(B.x);
        B.force = FVector::ZeroVector; B.torque = FVector::ZeroVector;
        FBuggyInput eff = (bHold || bDown) ? FBuggyInput() : Input;
        if (bHold && bPlayer) eff.Steer = Input.Steer;
        Sim.Step((float)dt, B, eff, T);
        B.v += (B.force / B.m + FVector(0, 0, -981)) * dt;
        B.w += B.Turn(B.torque) * dt;
        B.w *= 1.0 - 0.05 * dt;
        if (B.w.Size() > 14.0) B.w = B.w.GetSafeNormal() * 14.0;
        contacts();
        const FVector com = B.x + B.q.RotateVector(B.com);
        const size_t n = K.size();
        first.assign(n, 0); sum.assign(n, 0);
        for (size_t i = 0; i < n; ++i) first[i] = (B.v + (B.w ^ (K[i].at - com))) | K[i].n;
        for (int k = 0; k < 12 && n; ++k) {
            for (size_t i = 0; i < n; ++i) {
                const Contact& c = K[i];
                const FVector r = c.at - com, v = B.v + (B.w ^ r);
                const double vn = v | c.n;
                const double want = (first[i] < -100 ? -0.18 * first[i] : 0.0) + std::min(c.deep * 8.0, 150.0);
                const double e = 1.0 / B.m + ((B.Turn(r ^ c.n) ^ r) | c.n);
                double j = (want - vn) / e;
                const double had = sum[i]; sum[i] = std::max(0.0, had + j); j = sum[i] - had;
                if (j == 0) continue;
                FVector J = c.n * j;
                const FVector slide = v - c.n * vn;
                const double sv = slide.Size();
                if (sv > 1.0) {
                    const FVector t = slide / sv;
                    const double f = 1.0 / B.m + ((B.Turn(r ^ t) ^ r) | t);
                    J -= t * std::min(sv / f, 0.12 * std::abs(j));
                }
                B.v += J / B.m; B.w += B.Turn(r ^ J);
            }
        }
        int w = -1;
        for (size_t i = 0; i < n; ++i) if (sum[i] > 0 && (w < 0 || sum[i] > sum[w])) w = (int)i;
        if (w >= 0) {
            Sim.Scrape(K[w].n);
            if (K[w].n.Z < 0.72) {
                LastHitPiece = K[w].piece;
                LastHitNormal = K[w].n;
                LastHitTime = Now;
            }
        }
        const FVector next = com + B.v * dt;
        const double a = B.w.Size() * dt;
        if (a > 1e-9) {
            const FVector x = B.w.GetSafeNormal() * std::sin(a / 2);
            B.q = FQuat(x.X, x.Y, x.Z, std::cos(a / 2)) * B.q;
            B.q.Normalize();
        }
        B.x = next - B.q.RotateVector(B.com);
        Now += dt;
    }

    void WatchRival(float Dt) {
        if (bPlayer || bHold || bDown) { LyingTime = 0.f; return; }
        const bool bLying = Sim.State.GroundedWheels < 2 && B.v.Size() < 350.0;
        LyingTime = bLying ? LyingTime + Dt : 0.f;
        if (LyingTime > 0.55f) {
            LyingTime = -0.6f;
            B.v.Z += 520.0;
            Sim.ClearAir();
        }
    }

    void WatchPlayer(float Dt) {
        PlayerTrouble = nullptr;
        if (!bPlayer || bHold || bDown) { LyingTime = HardTime = StuckTime = 0.f; return; }
        const float Speed = (float)B.v.Size();
        const FVector Up = GetActorUpVector();
        const bool bLying = Sim.State.GroundedWheels < 2 && Speed < 350.f;
        LyingTime = bLying ? LyingTime + Dt : 0.f;
        if (LyingTime > 0.55f) {
            LyingTime = -0.6f;
            B.v.Z += 520.f;
            Sim.ClearAir();
        }
        HardTime = (Up.Z < 0.4f || Sim.State.GroundedWheels == 0) && Speed < 500.f ? HardTime + Dt : 0.f;
        StuckTime = FMath::Abs(Input.Throttle) > 0.5f && Speed < 90.f && (!Input.bDrift || FMath::Abs(Input.Steer) > 0.25f) ? StuckTime + Dt : 0.f;
        HopRest -= Dt;
        if (StuckTime > 0.9f && Hops < 2) {
            StuckTime = 0.f; ++Hops; HopRest = 4.f;
            const FVector Go = GetActorForwardVector().GetSafeNormal2D() * FMath::Sign(Input.Throttle);
            const FVector Side(-Go.Y, Go.X, 0);
            const float Lean = FMath::Abs(Input.Steer) > 0.2f ? FMath::Sign(Input.Steer) : (Hops % 2 ? 0.35f : -1.f);
            B.v = FVector(0, 0, 430.f + 90.f * Hops) + Go * (Hops == 1 ? 330.f : 120.f) + Side * (Lean * (Hops == 1 ? 120.f : 330.f));
            Sim.ClearAir();
        } else if (HopRest <= 0.f) Hops = 0;
        if (StuckTime > 0.9f || HardTime > 2.6f) {
            PlayerTrouble = StuckTime > 0.9f ? "stuck" : "on its roof";
            Hops = 0;
        }
    }
};

struct SimBuggyPawn : public ABuggyPawn {
    SimVehicle V;
    SimBuggyPawn(const Mesh& m, double seaZ) : V(m, seaZ) {}
    FVector GetActorForwardVector() const override { return V.GetActorForwardVector(); }
    const FBuggyState& GetState() const override { return V.GetState(); }
    void PlaceAt(const FVector& Where, const FVector& Heading, float Speed) override { V.PlaceAt(Where, Heading, Speed); }
    void Knock(const FVector& Push, float SpinSeconds, float Side) override { V.Knock(Push, SpinSeconds, Side); }
    void AddBoost(float Amount) override { V.AddBoost(Amount); }
    USceneComponent* GetRootComponent() const override { return V.GetRootComponent(); }
};
struct SimRaceRival : public ARaceRival {
    SimVehicle V;
    SimRaceRival(const Mesh& m, double seaZ) : V(m, seaZ) {}
    FVector GetActorForwardVector() const override { return V.GetActorForwardVector(); }
    const FBuggyState& GetState() const override { return V.GetState(); }
    void PlaceAt(const FVector& Where, const FVector& Heading, float Speed) override { V.PlaceAt(Where, Heading, Speed); }
    void Knock(const FVector& Push, float SpinSeconds, float Side) override { V.Knock(Push, SpinSeconds, Side); }
    void AddBoost(float Amount) override { V.AddBoost(Amount); }
};

// ---- Forensic history snapshot per racer
struct Snap {
    float Clock, S, U, CutS, Speed, FwdSpeed, UpZ, Yaw, OffDeg, Thr, Steer, Mark, MarkAge, HitAge;
    int Cut, Grounded, HitBy, Slip, Target, HitPiece;
    bool bSpin, bDrift, bBoost, bTakeCut, bWantBox;
    std::string HitReason;
};

struct StuckEvent {
    std::string Track, Racer, Type, Why;
    int RaceSeed;
    float Clock, S, U, Mark, HitAge;
    int Cut, Grounded;
    float UpZ, Speed, OffDeg;
    std::string HitReason, HitPiece;
    std::string CauseBucket;
    std::vector<Snap> Trail;
};

// ---- ARaceDirector implementation
struct FSimThing {
    ERaceItem Kind = ERaceItem::None;
    int32 Owner = -1, Target = -1, Stage = 0, Cut = -1;
    FVector From, To, Pos;
    float Age = 0.f, Life = 1.f, S = 0.f, U = 0.f;
    TSet<int32> Hit;
};
struct FSimBridge {
    int Stage = 0; // 0 Ready, 1 Creak, 2 Fall, 3 Gone
    float Time = 0.f;
    int32 By = -1;
    TSet<int32> Hit;
};
struct FSimBox { FVector Pos; float S = 0.f, U = 0.f, Away = 0.f; };

struct SimDirector : public ARaceDirector {
    const RaceWorld& RW;
    std::vector<std::unique_ptr<SimRaceRival>> RivalActors;
    std::unique_ptr<SimBuggyPawn> PlayerActor;
    std::vector<SimVehicle*> Vehicles;
    FRaceHunt Hunt;
    std::vector<FSimBox> Boxes;
    std::vector<FSimThing> Things;
    std::vector<FSimBridge> Bridges;
    std::map<uint32, float> Bumped;
    FRandomStream Dice;
    float FirstFinish = -1.f;
    int32 PlayerId = -1;
    bool bIncludePlayer = true;
    std::vector<std::string> LastHitReason;
    std::vector<std::vector<Snap>> Hist;
    std::vector<int> HistPos;
    std::vector<StuckEvent> Events;
    int BackOutTriggers = 0;
    int RaceSeed = 1;
    bool bDone = false;

    static float R(FName n) { return FRaceData::Get().Rule(n); }

    SimDirector(const RaceWorld& rw, int seed, bool withPlayer) : RW(rw), RaceSeed(seed), bIncludePlayer(withPlayer) {
        Track = const_cast<ARaceTrack*>(&RW.Track);
        Dice.Initialize(seed);
        // Boxes
        for (const FVector& P : Track->Boxes) {
            FTrackSpot Sp = Track->Find(P);
            Boxes.push_back({Track->At(Sp.S, Sp.U) + FVector(0, 0, 105), Sp.S, Sp.U, 0.f});
        }
        Bridges.resize(Track->Bridges.Num());

        const FRaceData& Data = FRaceData::Get();
        for (const FRaceRivalRow& Row : Data.Rivals) {
            if (Racers.Num() >= RivalCount) break;
            auto a = std::make_unique<SimRaceRival>(RW.M, RW.SeaZ);
            const FRaceType& Type = *Data.Types.Find(Row.Type);
            a->V.SetupRival(Type);
            FRacer X;
            X.Id = Racers.Num();
            X.Rival = a.get();
            X.Row = Row; X.Type = Type;
            Racers.Add(X);
            Vehicles.push_back(&a->V);
            RivalActors.push_back(std::move(a));
        }
        if (bIncludePlayer) {
            PlayerActor = std::make_unique<SimBuggyPawn>(RW.M, RW.SeaZ);
            PlayerActor->V.SetupPlayer();
            FRacer X;
            X.Id = PlayerId = Racers.Num();
            X.bPlayer = true;
            X.Car = PlayerActor.get();
            X.Row.Name = "You"; X.Row.Title = "You"; X.Row.Grid = 8;
            X.Row.Pace = 1.f; X.Row.Fight = 0.35f; X.Row.Brave = 0.45f; X.Row.Slips = 1.4f; X.Row.ItemWait = 1.6f; X.Row.Tricks = 0.45f;
            X.Type.Name = "Buggy"; X.Type.Mass = 900; X.Type.RamPower = 1.f; X.Type.RamDamage = 10.f; X.Type.Toughness = R("CarHealth");
            Racers.Add(X);
            Vehicles.push_back(&PlayerActor->V);
        }
        LastHitReason.assign(Racers.Num(), "none");
        Hist.assign(Racers.Num(), std::vector<Snap>(30)); // 6s at 5 Hz
        HistPos.assign(Racers.Num(), 0);

        for (FRacer& X : Racers) {
            const FTransform& At = Track->Grid[FMath::Clamp(X.Row.Grid - 1, 0, Track->Grid.Num() - 1)];
            SimVehicle* V = Vehicles[X.Id];
            V->bHold = false; V->bDown = false; V->SetGhost(false);
            if (!X.bPlayer) { X.CarTop = V->BaseTop; X.CarBoost = V->BaseBoost; X.Want = 0.f; X.Keeps = 0.93f; V->SetSpeed(X.CarTop, X.CarBoost); }
            X.PutAt(At.GetLocation(), At.GetRotation().GetForwardVector(), 0.f);
            X.AddBoost(-1.f);
            X.AddBoost(X.bPlayer ? 0.35f : 0.3f);
            X.MostHealth = X.Type.Toughness; X.Health = X.MostHealth;
            X.Pos = V->GetActorLocation(); X.Vel = FVector::ZeroVector;
            X.Spot = Track->Find(X.Pos);
            X.Mark = X.Spot.S; X.Place = X.Row.Grid;
            X.Brain = FRaceBrain();
            X.Brain.Dice.Initialize(Dice.GetUnsignedInt() & 0x7fffffff);
            X.Brain.Lane = X.Spot.U;
            X.Brain.Human = X.bPlayer ? 1.f : 0.f;
            X.Brain.FightRest = X.Brain.Dice.FRandRange(5.f, 9.f);
            X.Brain.ItemWait = X.Row.ItemWait;
        }
        Clock = 0.f;
        Hunt.Reset(DefaultBuggyTuning().TopSpeed);
    }

    // Methods called by RaceBrain.cpp
    int32 BoxAhead(float From, float To, float Lane, float& OutS) const override {
        int32 Best = -1; float Near = 1e9f;
        for (int32 i = 0; i < (int32)Boxes.size(); ++i) {
            const FSimBox& B = Boxes[i];
            if (B.Away > 0.f || B.S < From || B.S > To) continue;
            const float Far = FMath::Abs(B.U - Lane) + (B.S - From) * 0.5f;
            if (Far < Near) { Near = Far; Best = i; OutS = B.S; }
        }
        return Best;
    }
    float BoxLane(int32 Box) const override { return Boxes[Box].U; }
    int32 PlateAhead(float S, float Reach) const override {
        for (int32 i = 0; i < (int32)Bridges.size(); ++i)
            if (const float To = Track->Bridges[i] - 6.f - S; Bridges[i].Stage == 0 && To > 0.f && To < Reach) return i;
        return -1;
    }
    int32 CountBehind(const FRacer& Me, float Near, float Far, bool& bPlayer) const override {
        int32 N = 0;
        for (const FRacer& O : Racers) {
            const float D = Me.Spot.S - O.Spot.S;
            if (O.Id == Me.Id || D < Near || D > Far || O.Down > 0.f || O.Fall > 0.f) continue;
            ++N; bPlayer |= O.bPlayer;
        }
        return N;
    }
    float BananaAhead(const FRacer& Me, float Near, float Far) const override {
        for (const FSimThing& T : Things) {
            if (T.Kind != ERaceItem::Banana || T.S - Me.Spot.S < Near || T.S - Me.Spot.S > Far || FMath::Abs(T.U - Me.Spot.U) > 2.2f) continue;
            if (FMath::Abs(FMath::Sin(Me.Id * 12.9f + T.S * 7.7f) * 4375.5f) - std::floor(FMath::Abs(FMath::Sin(Me.Id * 12.9f + T.S * 7.7f) * 4375.5f)) < 0.45f) continue;
            return T.U + (T.U > 0.f ? -3.2f : 3.2f);
        }
        return 0.f;
    }
    bool WorthUsing(const FRacer& Me) const override {
        bool bP = false;
        auto Ahead = [&](float Reach) {
            for (const FRacer& O : Racers) {
                const float D = O.Spot.S - Me.Spot.S;
                if (O.Id != Me.Id && !O.bFinished && O.Down <= 0.f && O.Mercy <= 0.f && D > 8.f && D < Reach) return true;
            }
            return false;
        };
        switch (Me.Item) {
            case ERaceItem::Balloon: return Ahead(FRaceData::Get().Items[1].Reach * 0.75f);
            case ERaceItem::Banana: return CountBehind(Me, 5.f, 30.f, bP) > 0;
            case ERaceItem::Wave: return Ahead(38.f);
            case ERaceItem::Gull: return Me.Place > 2;
            default: return false;
        }
    }

    void UseItem(FRacer& X) {
        if (X.Item == ERaceItem::None || X.ItemAge < 0.f || X.Down > 0.f || X.Fall > 0.f) return;
        const FRaceItemRow& Row = FRaceData::Get().Items[(int32)X.Item];
        FSimThing T;
        T.Kind = X.Item; T.Owner = X.Id;
        T.From = T.Pos = X.Pos + FVector(0, 0, 130);
        T.S = X.Spot.S; T.U = X.Spot.U; T.Cut = X.Spot.Cut;
        X.Item = ERaceItem::None;
        switch (T.Kind) {
        case ERaceItem::Balloon: {
            float Best = 1e9f;
            const FVector Fwd = X.Vel.Size2D() > 300.f ? X.Vel.GetSafeNormal2D() : X.Actor()->GetActorForwardVector();
            for (const FRacer& O : Racers) {
                const FVector To = O.Pos - X.Pos;
                const float D = (float)To.Size2D() * 0.01f;
                if (O.Id == X.Id || O.bFinished || O.Fall > 0.f || O.Down > 0.f || D > Row.Reach || (To.GetSafeNormal2D() | Fwd) < 0.75f) continue;
                const float Far = D * (O.Mercy > 0.f ? 3.f : 1.f) * (O.bPlayer ? 0.5f : 1.f);
                if (Far < Best) { Best = Far; T.Target = O.Id; }
            }
            const float Dist = T.Target >= 0 ? (float)FVector::Dist2D(Racers[T.Target].Pos, X.Pos) * 0.01f : 38.f;
            T.Life = FMath::Clamp(Dist / Row.Speed + 0.35f, 0.5f, 1.7f);
            T.To = T.Target >= 0 ? Racers[T.Target].Pos : Track->At(X.Spot.S + 38.f + (float)X.Vel.Size2D() * 0.006f, X.Spot.U * 0.8f);
            break;
        }
        case ERaceItem::Banana: {
            const FVector Back = X.Pos - X.Actor()->GetActorForwardVector().GetSafeNormal2D() * 330.f;
            FTrackSpot Spot = X.Spot;
            Track->Follow(Back, Spot);
            T.S = Spot.S; T.U = Spot.U; T.Cut = Spot.Cut;
            T.Pos = Spot.Cut >= 0 ? Track->At(Spot.CutS, Spot.U, Spot.Cut) : Track->At(Spot.S, Spot.U);
            T.Life = Row.Seconds;
            if (Track->GapAt(T.S, 2.f) >= 0) T.Life = 0.f;
            break;
        }
        case ERaceItem::Wave:
            T.Life = Row.Seconds; T.S += 4.5f; T.Cut = -1;
            break;
        case ERaceItem::Gull: {
            float Best = 1e9f;
            for (const FRacer& O : Racers) {
                if (O.Id == X.Id || O.bFinished) continue;
                const float D = O.Spot.S - X.Spot.S;
                const float Far = (D < 0.f ? 1000.f - D : D) + (O.Item == ERaceItem::None ? 300.f : 0.f);
                if (Far < Best) { Best = Far; T.Target = O.Id; }
            }
            if (T.Target < 0) { X.Item = ERaceItem::Gull; return; }
            T.Life = 9.f;
            break;
        }
        default: return;
        }
        Things.push_back(T);
    }

    bool Hit(FRacer& V, int32 By, float Damage, const FVector& Push, float SpinSeconds, const char* Reason) {
        if (V.Down > 0.f || V.Fall > 0.f || V.bFinished || V.Mercy > 0.f) return false;
        V.Health -= Damage;
        V.HitBy = By; V.HitAge = 0.f;
        LastHitReason[V.Id] = Reason;
        ++V.HitsTaken;
        if (SpinSeconds > 0.f || Damage > 8.f) V.Mercy = V.bPlayer ? R("MercySeconds") + SpinSeconds : 0.7f + SpinSeconds;
        const float Side = (Push | V.Spot.Right) >= 0.f ? 1.f : -1.f;
        V.Brain.Anger = 0.f; V.Brain.DriftSide = 0.f;
        if (Racers.IsValidIndex(By) && By != V.Id) {
            ++Racers[By].Hits;
            if (Reason[0]) Racers[By].AddBoost(R("HitBoost"));
            if (!V.bPlayer && By == PlayerId) V.Brain.Hunt.Grudge = 12.f;
            else if (!V.bPlayer && V.Brain.Dice.FRand() < V.Row.Fight) { V.Brain.Target = By; V.Brain.Anger = 1.4f + SpinSeconds; }
        }
        if (V.Health <= 0.f) {
            ++V.Wipeouts;
            V.Down = R("WipeoutSeconds") * (V.bPlayer ? 0.8f : 1.f);
            V.BackS = V.Spot.Cut >= 0 ? V.Spot.CutS : V.Spot.S;
            V.BackU = 0.f; V.BackCut = V.Spot.Cut;
            V.Mercy = V.Down + 1.f;
            Vehicles[V.Id]->bDown = true;
            V.Knock(Push * (V.bPlayer ? 0.5f : 0.35f) + FVector(0, 0, V.bPlayer ? 560 : 180), V.bPlayer ? 1.6f : 2.f, Side);
        } else {
            V.Knock(Push, SpinSeconds, Side);
        }
        return true;
    }

    void CarCollisions() {
        for (int32 i = 0; i < Racers.Num(); ++i) {
            FRacer& A = Racers[i]; SimVehicle* VA = Vehicles[i];
            if (A.Down > 0.f || A.Fall > 0.f || A.bFinished || VA->bGhost) continue;
            for (int32 j = i + 1; j < Racers.Num(); ++j) {
                FRacer& B = Racers[j]; SimVehicle* VB = Vehicles[j];
                if (B.Down > 0.f || B.Fall > 0.f || B.bFinished || VB->bGhost) continue;
                FVector d = VB->B.x - VA->B.x;
                const double rA = std::hypot(VA->HullBox.X * 0.65, VA->HullBox.Y);
                const double rB = std::hypot(VB->HullBox.X * 0.65, VB->HullBox.Y);
                const double dist2 = d.Size2D();
                if (dist2 >= (rA + rB) || std::abs(d.Z) > 130.0) continue;

                FVector N = dist2 > 1.0 ? FVector(d.X / dist2, d.Y / dist2, 0) : FVector(1, 0, 0);
                // Separate overlap & basic collision impulse
                const double pen = (rA + rB) - dist2;
                const double invA = 1.0 / VA->B.m, invB = 1.0 / VB->B.m;
                VA->B.x -= N * (pen * invA / (invA + invB));
                VB->B.x += N * (pen * invB / (invA + invB));
                const double relV = (VA->B.v - VB->B.v) | N;
                if (relV > 0) {
                    const double imp = (1.2 * relV) / (invA + invB);
                    VA->B.v -= N * (imp * invA);
                    VB->B.v += N * (imp * invB);
                }

                // RaceDirector::Touch logic
                const uint32 Pair = (uint32)i * 16u + (uint32)j;
                auto it = Bumped.find(Pair);
                if (it != Bumped.end() && Clock - it->second < 0.45f) continue;

                const float PushA = (float)(A.Vel | N) * 0.01f, PushB = -(float)(B.Vel | N) * 0.01f;
                const float Closing = PushA + PushB;
                if (Closing < R("RamMinSpeed")) continue;
                Bumped[Pair] = Clock;
                // A rival in the middle of an attack always did it, the same as in RaceDirector::Touch.
                const auto Struck = [](const FRacer& X) { return X.Brain.Hunt.IsOn() && !X.Brain.Hunt.IsWarning() && (X.Brain.Hunt.Move == EHuntMove::Ram || X.Brain.Hunt.Move == EHuntMove::Tail); };
                const bool bByA = A.bPlayer && Struck(B) ? false : B.bPlayer && Struck(A) ? true : PushA >= PushB;
                FRacer& By = bByA ? A : B;
                FRacer& To = bByA ? B : A;
                const FVector Way = bByA ? N : -N;
                const float Weight = 2.f * By.Mass() / (By.Mass() + To.Mass());
                const float Power = Closing * R("RamPush") * Weight * By.Type.RamPower * (By.State().bBoosting ? R("BoostRam") : 1.f) * (To.bPlayer && By.Brain.Hunt.IsOn() ? R("HuntPower") : 1.f);
                const FVector Side = To.Spot.Right * ((Way | To.Spot.Right) != 0.f ? FMath::Sign(Way | To.Spot.Right) : 1.f);
                const float Along = FMath::Abs((float)(Way | To.Spot.Dir));
                const FVector Shove = FMath::Lerp(Way, Side, Along * 0.75f).GetSafeNormal2D();
                const float SpinS = Power > R("RamSpin") ? FMath::Clamp(Power / 7.f, 0.8f, 1.4f) : 0.f;
                if (Power > 1.2f) {
                    Hit(To, By.Id, By.Type.RamDamage * FMath::Clamp(Power / 5.f, 0.35f, 1.8f),
                        Shove * FMath::Min(Power, 11.f) * 100.f + FVector(0, 0, FMath::Min(Power, 8.f) * 28.f),
                        SpinS, SpinS > 0 ? "ram_spin" : "ram");
                }
            }
        }
    }

    void RecordStuck(const FRacer& X, const char* Why) {
        SimVehicle* V = Vehicles[X.Id];
        StuckEvent ev;
        ev.Track = RW.Name; ev.Racer = X.Row.Title; ev.Type = X.Type.Name; ev.Why = Why;
        ev.RaceSeed = RaceSeed; ev.Clock = Clock; ev.S = X.Spot.S; ev.U = X.Spot.U; ev.Mark = X.Mark;
        ev.HitAge = X.HitAge; ev.Cut = X.Spot.Cut; ev.Grounded = X.State().GroundedWheels;
        ev.UpZ = (float)V->GetActorUpVector().Z; ev.Speed = (float)X.Vel.Size2D() * 0.01f;
        ev.HitReason = LastHitReason[X.Id];
        ev.HitPiece = (V->LastHitPiece >= 0 && V->LastHitPiece < (int)RW.PieceNames.size() && V->Now - V->LastHitTime < 3.5)
                    ? RW.PieceNames[V->LastHitPiece] : "none";
        // Gather chronological trail
        int n = (int)Hist[X.Id].size();
        for (int k = 0; k < n; ++k) {
            const Snap& s = Hist[X.Id][(HistPos[X.Id] + k) % n];
            if (s.Clock > 0.f && Clock - s.Clock <= 5.5f) ev.Trail.push_back(s);
        }
        ev.OffDeg = ev.Trail.empty() ? 0.f : ev.Trail.back().OffDeg;

        // Classify primary cause
        bool hadSpin = false, hadHit = (X.HitAge < 5.0f), hadWide = false, hadCut = false, flipped = (ev.Grounded < 2 || ev.UpZ < 0.6f);
        bool hitWall = (ev.HitPiece != "none");
        int oscCount = 0, deadZeroTicks = 0, revWalkTicks = 0, blockedFwdTicks = 0;
        float prevThr = 0;
        for (const auto& s : ev.Trail) {
            if (Clock - s.Clock > 3.5f) continue;
            if (s.bSpin) hadSpin = true;
            if (s.Slip == 1) hadWide = true;
            if (s.Cut >= 0 || s.bTakeCut) hadCut = true;
            if (s.Speed < 0.6f && !s.bSpin) ++deadZeroTicks;
            if (s.FwdSpeed < -1.0f && s.Speed < 4.5f && std::abs(s.OffDeg) < 100.f && !s.bSpin) ++revWalkTicks;
            if (s.Speed < 2.0f && s.Thr > 0.5f && !s.bSpin) ++blockedFwdTicks;
            if (prevThr * s.Thr < -0.2f && !s.bSpin) ++oscCount;
            prevThr = s.Thr;
        }
        if (flipped) ev.CauseBucket = "flipped_or_airborne";
        else if (deadZeroTicks >= 5 || (oscCount >= 3 && deadZeroTicks >= 2)) ev.CauseBucket = "dir_vel_zero_deadlock";
        else if (revWalkTicks >= 4) ev.CauseBucket = "dir_vel_reverse_walkaway";
        else if (hitWall && blockedFwdTicks >= 3) ev.CauseBucket = "nose_blocked_no_backout";
        else if (hitWall) ev.CauseBucket = "hit_obstacle_other";
        else if (hadSpin) ev.CauseBucket = "spinout_recovery_too_slow";
        else if (hadCut) ev.CauseBucket = "shortcut_edge_or_miss";
        else if (hadWide) ev.CauseBucket = "wide_slip_offroad";
        else ev.CauseBucket = "other";

        Events.push_back(std::move(ev));
    }

    std::map<std::string, int> FallWhy;
    void StartFall(FRacer& X, float S, float U, int32 Cut, const char* Why) {
        if (X.Fall > 0.f || X.Down > 0.f || X.bFinished) return;
        ++X.Falls;
        FallWhy[Why]++;
        if (strcmp(Why, "stuck") == 0 || strcmp(Why, "on its roof") == 0) RecordStuck(X, Why);
        X.Fall = R("FallSeconds");
        X.BackS = S; X.BackU = U; X.BackCut = Cut;
    }

    void PutBack(FRacer& X, float Speed) {
        X.Fall = 0.f; X.OffCut = -1;
        float S = X.BackS;
        if (X.BackCut >= 0) S = FMath::Clamp(S, 20.f, Track->Cuts[X.BackCut].Length - 20.f);
        else {
            S = FMath::Max(S, -20.f);
            for (int32 j = 0; j < Track->Lips.Num(); ++j)
                if (S > Track->Lips[j] - 36.f && S < Track->Lips[j] + Track->Gaps[j] + 7.f)
                    S = S > Track->Lips[j] ? Track->Lips[j] + Track->Gaps[j] + 7.f : Track->Lips[j] - 36.f;
        }
        float U = X.BackU;
        if (X.BackCut < 0) {
            float Best = -1.f;
            for (const float Try : {X.BackU, X.BackU - 4.f, X.BackU + 4.f}) {
                float Room = 30.f;
                for (const FRacer& O : Racers) if (O.Id != X.Id) Room = FMath::Min(Room, (float)FVector::Dist2D(O.Pos, Track->At(S, Try)) * 0.01f);
                if (Room > Best + 0.5f) { Best = Room; U = Try; }
            }
        }
        FVector Dir;
        const FVector At = Track->At(S, U, X.BackCut, &Dir);
        X.PutAt(At + FVector(0, 0, 20), Dir, Speed);
        X.Pos = At;
        X.Spot.S = X.BackCut >= 0 ? FMath::Lerp(Track->Cuts[X.BackCut].Start, Track->Cuts[X.BackCut].End, S / Track->Cuts[X.BackCut].Length) : S;
        X.Spot.Cut = X.BackCut; X.Spot.CutS = X.BackCut >= 0 ? S : 0.f;
        Track->Follow(At + FVector(0, 0, 80), X.Spot);
        X.Mercy = FMath::Max(X.Mercy, 1.2f);
        X.MarkAge = 0.f; X.Mark = X.Spot.S;
        X.Brain.Lane = U; X.Brain.DriftSide = 0.f; X.Brain.Slip = FRaceBrain::ESlip::None; X.Brain.bTakeCut = X.BackCut >= 0;
        X.Brain.BlockTime = X.Brain.BackTime = X.Brain.BackRest = X.Brain.BackStall = 0.f; X.Brain.BackTries = 0; X.Brain.BlockFrom = FVector::ZeroVector;
        if (X.BackCut >= 0) X.Brain.CutAsked = X.BackCut;
        if (!X.bPlayer) { Vehicles[X.Id]->SetGhost(true); X.Ghost = 1.1f; }
    }

    void Run() {
        const float Dt = 1.f / 60.f;
        int tickCount = 0;
        while (!bDone && Clock < 300.f) {
            Clock += Dt;
            ++tickCount;
            // Look
            for (FRacer& X : Racers) {
                SimVehicle* V = Vehicles[X.Id];
                X.Pos = V->GetActorLocation(); X.Vel = V->GetVelocity();
                if (X.Fall > 0.f || X.Down > 0.f) continue;
                const FTrackSpot Old = X.Spot;
                Track->Follow(X.Pos, X.Spot);
                if (X.Spot.Cut >= 0 && Old.Cut < 0) ++X.Cuts;
                const bool bLeft = Old.Cut >= 0 && X.Spot.Cut < 0 && Old.CutS < Track->Cuts[Old.Cut].Length - 14.f;
                if (bLeft) { X.OffCut = Old.Cut; X.OffCutS = Old.CutS; X.OffUntil = Clock + 2.f; }
                if (X.Spot.Cut >= 0 || Clock > X.OffUntil) X.OffCut = -1;
                if (X.OffCut >= 0 && (bLeft || FMath::Abs(X.Spot.U) > X.Spot.Half + 2.f) && X.Pos.Z < Track->At(X.OffCutS, 0.f, X.OffCut).Z - 150.f)
                    StartFall(X, X.OffCutS + 3.f, 0.f, X.OffCut, "fell off the shortcut");
            }
            // Rank
            std::vector<int32> Order(Racers.Num());
            std::iota(Order.begin(), Order.end(), 0);
            std::sort(Order.begin(), Order.end(), [&](int32 A, int32 B) {
                const FRacer& X = Racers[A]; const FRacer& Y = Racers[B];
                if (X.bFinished != Y.bFinished) return X.bFinished;
                if (X.bFinished) return X.Time < Y.Time;
                return X.Spot.S != Y.Spot.S ? X.Spot.S > Y.Spot.S : A < B;
            });
            for (int32 i = 0; i < (int32)Order.size(); ++i) {
                FRacer& X = Racers[Order[i]];
                if (i + 1 < X.Place && Clock > 4.f) ++X.Overtakes;
                X.Place = i + 1;
            }
            // Drive
            const float Me = PlayerId >= 0 ? Racers[PlayerId].Spot.S : 0.f, Close = R("CatchUpMetres") * 0.1f;
            Hunt.Step(Racers, *Track, PlayerId, Clock, Dt, R("Aggression") * RivalFight, R("LevelPace"));
            for (FRacer& X : Racers) {
                FBuggyInput In;
                if (X.Fall <= 0.f && X.Down <= 0.f) {
                    const bool wasBack = X.Brain.BackTime > 0.f;
                    In = RaceThink(*this, X, Dt);
                    if (!wasBack && X.Brain.BackTime > 0.f) ++BackOutTriggers;
                    if (X.Brain.bUseItem) UseItem(X);
                }
                Vehicles[X.Id]->Input = In;
                if (!X.bPlayer) {
                    if (X.bFinished) Vehicles[X.Id]->SetSpeed(X.CarTop, X.CarBoost);
                    else Vehicles[X.Id]->SetSpeed(X.Top * RivalSpeed, X.BoostTop * RivalSpeed);
                    const float Gap = PlayerId >= 0 ? X.Spot.S - Me : 0.f;
                    if (!X.bFinished && !X.State().bBoosting) X.AddBoost(X.Type.BoostPerSecond * Dt * (Gap < -Close ? 1.6f : Gap > Close ? 0.6f : 1.f));
                }
            }
            // Snapshot every 0.2s (every 12 ticks)
            if (tickCount % 12 == 0) {
                for (FRacer& X : Racers) {
                    SimVehicle* V = Vehicles[X.Id];
                    const FBuggyState& S = X.State();
                    const float spd = (float)S.Velocity.Size2D() * 0.01f;
                    const FVector aim = Track->At(X.Spot.S + 4.5f + spd * 0.42f, X.Brain.Lane);
                    const float offDeg = (float)FMath::FindDeltaAngleDegrees(V->GetActorForwardVector().Rotation().Yaw, (aim - X.Pos).Rotation().Yaw);
                    Snap sn;
                    sn.Clock = Clock; sn.S = X.Spot.S; sn.U = X.Spot.U; sn.CutS = X.Spot.CutS;
                    sn.Speed = spd; sn.FwdSpeed = S.ForwardSpeed * 0.01f; sn.UpZ = (float)V->GetActorUpVector().Z;
                    sn.Yaw = (float)V->GetActorForwardVector().Rotation().Yaw; sn.OffDeg = offDeg;
                    sn.Thr = V->Input.Throttle; sn.Steer = V->Input.Steer;
                    sn.Mark = X.Mark; sn.MarkAge = X.MarkAge; sn.HitAge = X.HitAge;
                    sn.Cut = X.Spot.Cut; sn.Grounded = S.GroundedWheels; sn.HitBy = X.HitBy;
                    sn.Slip = (int)X.Brain.Slip; sn.Target = X.Brain.Target;
                    sn.HitPiece = (V->Now - V->LastHitTime < 0.5) ? V->LastHitPiece : -1;
                    sn.bSpin = V->Sim.IsSpinning(); sn.bDrift = V->Input.bDrift; sn.bBoost = V->Input.bBoost;
                    sn.bTakeCut = X.Brain.bTakeCut; sn.bWantBox = X.Brain.bWantBox;
                    sn.HitReason = LastHitReason[X.Id];
                    Hist[X.Id][HistPos[X.Id]] = sn;
                    HistPos[X.Id] = (HistPos[X.Id] + 1) % (int)Hist[X.Id].size();
                }
            }
            // Physics: 2 substeps at 120Hz
            for (int sub = 0; sub < 2; ++sub) {
                for (FRacer& X : Racers) Vehicles[X.Id]->StepPhysics(1.0 / 120.0);
                CarCollisions();
            }
            // Landings -> boost
            for (FRacer& X : Racers) {
                FBuggyLanding L;
                while (Vehicles[X.Id]->Sim.TakeLanding(L)) {
                    if (X.bFinished) continue;
                    const int32 Tricks = FMath::FloorToInt(FMath::Abs(L.Flips) + 0.3f) + FMath::FloorToInt(FMath::Abs(L.Spins) + 0.3f);
                    if (!L.bClean || !Tricks) continue;
                    if (X.bPlayer) X.AddBoost(0.13f * Tricks);
                    else X.AddBoost(0.25f * Tricks);
                }
                if (X.bPlayer) {
                    Vehicles[X.Id]->WatchPlayer(Dt);
                    if (Vehicles[X.Id]->PlayerTrouble && X.Fall <= 0.f && X.Down <= 0.f && !X.bFinished) {
                        if (strcmp(Vehicles[X.Id]->PlayerTrouble, "stuck") == 0) ++X.StuckCount;
                        StartFall(X, X.Spot.Cut >= 0 ? X.Spot.CutS : X.Spot.S, 0.f, X.Spot.Cut, Vehicles[X.Id]->PlayerTrouble);
                    }
                } else {
                    Vehicles[X.Id]->WatchRival(Dt);
                }
            }
            // Watch
            for (FRacer& X : Racers) {
                X.Mercy -= Dt; X.HitAge += Dt; X.ItemAge += Dt;
                if (X.Ghost > 0.f) { X.Ghost -= Dt; if (X.Ghost <= 0.f && !X.bPlayer && !X.bFinished) Vehicles[X.Id]->SetGhost(false); }
                if (X.Down > 0.f) {
                    X.Down -= Dt;
                    if (X.Down <= 0.f) { Vehicles[X.Id]->bDown = false; X.Health = X.MostHealth; PutBack(X, R("RespawnSpeed")); }
                    continue;
                }
                if (X.Fall > 0.f) {
                    X.Fall -= Dt;
                    if (X.Fall <= 0.f) PutBack(X, R("RespawnSpeed"));
                    continue;
                }
                if (X.bFinished) continue;
                const FTrackSpot& P = X.Spot;
                if (P.Cut < 0) {
                    if (const int32 G = Track->GapAt(P.S, 1.f); G >= 0) {
                        const float Land = Track->Lips[G] + Track->Gaps[G];
                        if (X.Pos.Z < Track->At(Land).Z - 160.f) { StartFall(X, Land + 7.f, 0.f, -1, "missed the jump"); continue; }
                    }
                    X.Away = FMath::Abs(P.U) > Track->EdgeAt(P.S) ? X.Away + Dt : 0.f;
                    const bool bWet = X.State().WaterDepth > 90.f && X.State().GroundedWheels > 0;
                    if (P.Above < -7.f || X.Away > 0.7f || bWet || X.Pos.Z < RW.SeaZ - 120.f) {
                        StartFall(X, P.S, 0.f, -1, bWet ? "in the water" : "off the course"); continue;
                    }
                }
                if (P.S > X.Mark + 3.f) { X.Mark = P.S; X.MarkAge = 0.f; }
                else if (!X.State().bSpinning) X.MarkAge += Dt;
                if (P.S < X.Mark - 20.f) X.Mark = P.S;
                if (X.MarkAge > StuckSeconds && ((X.Vel | P.Dir) < 600.f || X.MarkAge > StuckSeconds + 3.f)) {
                    ++X.StuckCount;
                    StartFall(X, P.Cut >= 0 ? P.CutS : P.S, 0.f, P.Cut, "stuck");
                    continue;
                }
                if (P.S >= Track->Length) {
                    X.bFinished = true;
                    X.Time = Clock - FMath::Clamp((P.S - Track->Length) / FMath::Max((float)X.Vel.Size() * 0.01f, 1.f), 0.f, 0.05f);
                    if (FirstFinish < 0.f) FirstFinish = Clock;
                    if (!X.bPlayer) Vehicles[X.Id]->SetGhost(true);
                    if (X.bPlayer) bDone = true;
                }
            }
            // MoveItems (Boxes + Things)
            const FRaceData& Data = FRaceData::Get();
            for (FSimBox& B : Boxes) {
                B.Away -= Dt;
                if (B.Away <= 0.f) for (FRacer& X : Racers) {
                    if (X.bFinished || X.Fall > 0.f || X.Down > 0.f || FVector::Dist2D(X.Pos, B.Pos) > 210.f || std::abs(X.Pos.Z - B.Pos.Z) > 220.f) continue;
                    B.Away = R("BoxSeconds") * BoxWait;
                    X.AddBoost(R("BoxBoost"));
                    if (X.Item == ERaceItem::None) {
                        const float Back = Racers.Num() > 1 ? (X.Place - 1.f) / (Racers.Num() - 1.f) : 0.f;
                        float Weights[5] = {}, Sum = 0.f;
                        for (int32 k = 1; k < 5; ++k) { const FRaceItemRow& W = Data.Items[k]; Weights[k] = Back < 0.25f ? W.Front : Back < 0.65f ? W.Middle : W.Back; Sum += Weights[k]; }
                        float Roll = Dice.FRand() * Sum;
                        for (int32 k = 1; k < 5; ++k) { Roll -= Weights[k]; if (Roll <= 0.f) { X.Item = (ERaceItem)k; break; } }
                        if (X.Item == ERaceItem::None) X.Item = ERaceItem::Banana;
                        X.ItemAge = -0.35f;
                        X.Brain.ItemWait = X.Row.ItemWait * X.Brain.Dice.FRandRange(0.6f, 1.6f);
                    }
                    break;
                }
            }
            for (FSimThing& T : Things) {
                const FRaceItemRow& Row = Data.Items[(int32)T.Kind];
                T.Age += Dt;
                switch (T.Kind) {
                case ERaceItem::Balloon: {
                    const float K = FMath::Min(T.Age / T.Life, 1.f);
                    if (T.Target >= 0 && K < (Racers[T.Target].bPlayer ? 0.6f : 0.85f)) T.To = Racers[T.Target].Pos + Racers[T.Target].Vel * (T.Life - T.Age);
                    T.Pos = FMath::Lerp(T.From, T.To, K);
                    if (K >= 1.f) {
                        for (FRacer& X : Racers)
                            if (X.Id != T.Owner && (X.Pos - T.Pos).Size() < Row.Radius * 100.f)
                                Hit(X, T.Owner, Row.Damage, (X.Pos - T.Pos).GetSafeNormal2D() * 260.f + FVector(0, 0, 240), Row.SpinSeconds, "balloon");
                        T.Kind = ERaceItem::None;
                    }
                    break;
                }
                case ERaceItem::Banana: {
                    for (FRacer& X : Racers) {
                        if (X.Fall > 0.f || X.Down > 0.f || X.bFinished || (X.Id == T.Owner && T.Age < 1.5f)) continue;
                        if (FVector::Dist2D(X.Pos, T.Pos) > Row.Radius * 100.f || std::abs(X.Pos.Z - T.Pos.Z) > 190.f) continue;
                        Hit(X, X.Id == T.Owner ? -1 : T.Owner, Row.Damage, X.Spot.Right * (X.Spot.U > 0 ? -120.f : 120.f), Row.SpinSeconds, "banana");
                        T.Kind = ERaceItem::None; break;
                    }
                    if (T.Kind != ERaceItem::None && T.Age > T.Life) T.Kind = ERaceItem::None;
                    break;
                }
                case ERaceItem::Wave: {
                    T.S += Row.Speed * Dt;
                    for (const FRacer& X : Racers) if (X.Id != T.Owner && !T.Hit.Contains(X.Id) && X.Spot.S - T.S > 0.f && X.Spot.S - T.S < 25.f && X.Spot.Cut < 0) { T.U = FMath::FInterpConstantTo(T.U, X.Spot.U, Dt, 1.6f); break; }
                    for (FRacer& X : Racers) {
                        if (X.Id == T.Owner || T.Hit.Contains(X.Id) || X.Spot.Cut >= 0 || FMath::Abs(X.Spot.S - T.S) > 2.6f || FMath::Abs(X.Spot.U - T.U) > Row.Radius || X.Spot.Above > 2.6f) continue;
                        T.Hit.Add(X.Id);
                        const float Side = X.Spot.U >= T.U ? 1.f : -1.f;
                        Hit(X, T.Owner, Row.Damage, X.Spot.Right * Side * 420.f + FVector(0, 0, 520), Row.SpinSeconds, "wave");
                    }
                    if (T.Age > T.Life || T.S > Track->Length + 10.f) T.Kind = ERaceItem::None;
                    break;
                }
                case ERaceItem::Gull: {
                    FRacer& Goal = Racers[T.Stage == 0 ? T.Target : T.Owner];
                    const FVector To = Goal.Pos + FVector(0, 0, 210.f) - T.Pos;
                    const float Reach = (float)To.Size(), StepLen = (Row.Speed * 100.f + (float)Goal.Vel.Size() * 0.5f) * Dt;
                    T.Pos += To.GetSafeNormal() * FMath::Min(StepLen, Reach);
                    if (Reach < 200.f) {
                        FRacer& Me = Racers[T.Owner];
                        if (T.Stage == 0) {
                            T.Stage = 1;
                            if (Goal.Item != ERaceItem::None) Goal.Item = ERaceItem::None;
                            else Goal.AddBoost(-0.45f);
                        } else {
                            Me.AddBoost(0.45f);
                            T.Kind = ERaceItem::None;
                        }
                    } else if (T.Age > T.Life) T.Kind = ERaceItem::None;
                    break;
                }
                default: break;
                }
            }
            Things.erase(std::remove_if(Things.begin(), Things.end(), [](const FSimThing& t) { return t.Kind == ERaceItem::None; }), Things.end());

            // MoveBridges
            const float Creak = R("BridgeWarn"), FallS = R("BridgeFall"), Reach = R("BridgeReach");
            for (int32 i = 0; i < (int32)Bridges.size(); ++i) {
                FSimBridge& B = Bridges[i];
                const float At = Track->Bridges[i];
                B.Time += Dt;
                if (B.Stage == 0) {
                    for (const FRacer& X : Racers) {
                        if (FMath::Abs(X.Spot.S - (At - 6.f)) > 2.f || FMath::Abs(X.Spot.U - PlateLane(i)) > 2.7f || X.Spot.Above > 1.8f || X.Down > 0.f || X.Fall > 0.f) continue;
                        B.Stage = 1; B.Time = 0.f; B.By = X.Id; break;
                    }
                } else if (B.Stage == 1 && B.Time > Creak) { B.Stage = 2; B.Time = 0.f; }
                else if (B.Stage == 2 && B.Time >= FallS) { B.Stage = 3; B.Time = 0.f; }
                if (B.Stage == 3 && B.Time < 0.4f) {
                    for (FRacer& X : Racers) {
                        if (X.Id == B.By || B.Hit.Contains(X.Id) || FMath::Abs(X.Spot.S - At) > Reach || FMath::Abs(X.Spot.U) > 9.f || X.Spot.Above > 4.f) continue;
                        B.Hit.Add(X.Id);
                        Hit(X, B.By, X.bPlayer ? R("BridgeDamage") : 200.f, X.Spot.Right * 150.f - X.Vel * 0.6f, 1.3f, "bridge");
                    }
                }
            }
            // Check end
            bool allFin = true;
            for (const FRacer& X : Racers) if (!X.bFinished) allFin = false;
            if (allFin || (FirstFinish >= 0.f && Clock - FirstFinish > R("GiveUpSeconds"))) bDone = true;
        }
    }
};

int main(int argc, char** argv) {
    if (argc < 5) {
        fprintf(stderr, "Usage: race_sim <repo> <world.race.txt> <world.bin> <num_races> [threads=2] [seed0=1] [dump_stuck=10] [with_player=1]\n");
        return 1;
    }
    std::string repo = argv[1], txt = argv[2], bin = argv[3];
    int numRaces = std::stoi(argv[4]);
    int threads = argc > 5 ? std::stoi(argv[5]) : 2;
    int seed0 = argc > 6 ? std::stoi(argv[6]) : 1;
    int dumpStuck = argc > 7 ? std::stoi(argv[7]) : 10;
    bool withPlayer = argc > 8 ? std::stoi(argv[8]) != 0 : true;

    LoadRaceData(repo);
    RaceWorld RW;
    if (!RW.Load(txt, bin)) { fprintf(stderr, "Failed to load %s / %s\n", txt.c_str(), bin.c_str()); return 1; }

    struct RaceSummary {
        int starts = 0, rivalStarts = 0, finished = 0, falls = 0, rivalFalls = 0, stuck = 0, rivalStuck = 0, wipeouts = 0, cuts = 0, hits = 0, backOuts = 0;
        double sumWinnerTime = 0, sumFinishTime = 0;
        int winnerCount = 0;
        std::vector<StuckEvent> events;
        std::map<std::string, int> byRacerStuck, byWhy;
    };

    std::vector<RaceSummary> results(numRaces);
    std::atomic<int> nextRace{0};
    std::vector<std::thread> workers;
    for (int t = 0; t < threads; ++t) {
        workers.emplace_back([&]() {
            for (int r; (r = nextRace++) < numRaces;) {
                SimDirector D(RW, seed0 + r, withPlayer);
                D.Run();
                RaceSummary& S = results[r];
                float bestT = 1e9f;
                for (const FRacer& X : D.Racers) {
                    ++S.starts;
                    S.falls += X.Falls; S.stuck += X.StuckCount; S.wipeouts += X.Wipeouts; S.cuts += X.Cuts; S.hits += X.Hits;
                    if (!X.bPlayer) { ++S.rivalStarts; S.rivalFalls += X.Falls; S.rivalStuck += X.StuckCount; }
                    S.byRacerStuck[X.Row.Title] += X.StuckCount;
                    if (X.bFinished) {
                        ++S.finished; S.sumFinishTime += X.Time;
                        if (X.Time < bestT) bestT = X.Time;
                    }
                }
                S.byWhy = D.FallWhy;
                S.backOuts = D.BackOutTriggers;
                if (bestT < 1e8f) { S.sumWinnerTime = bestT; S.winnerCount = 1; }
                S.events = std::move(D.Events);
            }
        });
    }
    for (auto& w : workers) w.join();

    int totalStarts = 0, totalRivalStarts = 0, totalFin = 0, totalFalls = 0, totalRivalFalls = 0, totalStuck = 0, totalRivalStuck = 0, totalWipe = 0, totalCuts = 0, totalWinners = 0, totalBackOuts = 0;
    double sumWinT = 0, sumFinT = 0;
    std::map<std::string, int> byBucket, byRacer, byPiece, byHitReason, byFallWhy;
    int uBuckets[5] = {}; // <6, 6-10, 10-15, 15-20, 20+
    std::vector<StuckEvent> allEvents;
    for (auto& S : results) {
        totalStarts += S.starts; totalRivalStarts += S.rivalStarts; totalFin += S.finished;
        totalFalls += S.falls; totalRivalFalls += S.rivalFalls; totalStuck += S.stuck; totalRivalStuck += S.rivalStuck;
        totalWipe += S.wipeouts; totalCuts += S.cuts; totalWinners += S.winnerCount; totalBackOuts += S.backOuts;
        sumWinT += S.sumWinnerTime; sumFinT += S.sumFinishTime;
        for (auto& [k, v] : S.byRacerStuck) byRacer[k] += v;
        for (auto& [k, v] : S.byWhy) byFallWhy[k] += v;
        for (auto& e : S.events) {
            byBucket[e.CauseBucket]++;
            byPiece[e.HitPiece]++;
            byHitReason[e.HitReason]++;
            float au = std::abs(e.U);
            if (au < 6) uBuckets[0]++; else if (au < 10) uBuckets[1]++; else if (au < 15) uBuckets[2]++; else if (au < 20) uBuckets[3]++; else uBuckets[4]++;
            allEvents.push_back(e);
        }
    }

    printf("=== %s (%d races, %d starts, %d rival starts) ===\n", RW.Name.c_str(), numRaces, totalStarts, totalRivalStarts);
    printf("Stuck total: %d  (%.3f / start, %.2f / race) | Rivals only: %d (%.3f / rival-start, %.2f / race)\n",
           totalStuck, (double)totalStuck / totalStarts, (double)totalStuck / numRaces,
           totalRivalStuck, totalRivalStarts ? (double)totalRivalStuck / totalRivalStarts : 0.0, (double)totalRivalStuck / numRaces);
    printf("Falls/Rescues total: %d  (%.3f / start, %.2f / race, stuck share: %.1f%%) | Rivals only: %d (%.3f / rival-start)\n",
           totalFalls, (double)totalFalls / totalStarts, (double)totalFalls / numRaces, totalFalls ? 100.0 * totalStuck / totalFalls : 0.0,
           totalRivalFalls, totalRivalStarts ? (double)totalRivalFalls / totalRivalStarts : 0.0);
    printf("Rescues by reason:");
    for (auto& [k, v] : byFallWhy) printf("  %s=%d", k.c_str(), v);
    printf("\n");
    printf("Wipeouts: %d (%.2f / race) | Cuts: %d (%.2f / race) | Self back-outs: %d (%.2f / race)\n", totalWipe, (double)totalWipe / numRaces, totalCuts, (double)totalCuts / numRaces, totalBackOuts, (double)totalBackOuts / numRaces);
    printf("Finished: %d/%d (%.1f%%) | Avg winner time: %.2fs | Avg finish time: %.2fs\n",
           totalFin, totalStarts, 100.0 * totalFin / totalStarts,
           totalWinners ? sumWinT / totalWinners : 0.0, totalFin ? sumFinT / totalFin : 0.0);

    printf("\nStuck by cause bucket (%zu events):\n", allEvents.size());
    std::vector<std::pair<int, std::string>> sorted;
    for (auto& [k, v] : byBucket) sorted.push_back({-v, k});
    std::sort(sorted.begin(), sorted.end());
    for (auto& [nv, k] : sorted) printf("  %-28s %4d  (%5.1f%%)\n", k.c_str(), -nv, allEvents.empty() ? 0.0 : -100.0 * nv / allEvents.size());

    printf("\nStuck by |U|:\n");
    const char* uLabels[5] = {"<6m (on road)", "6-10m (edge)", "10-15m (shoulder)", "15-20m (far)", "20m+ (very far)"};
    for (int i = 0; i < 5; ++i) printf("  %-20s %4d  (%5.1f%%)\n", uLabels[i], uBuckets[i], allEvents.empty() ? 0.0 : 100.0 * uBuckets[i] / allEvents.size());

    printf("\nStuck by racer:\n");
    for (auto& [k, v] : byRacer) printf("  %-8s %4d\n", k.c_str(), v);

    printf("\nTop hit pieces before stuck:\n");
    sorted.clear();
    for (auto& [k, v] : byPiece) sorted.push_back({-v, k});
    std::sort(sorted.begin(), sorted.end());
    for (size_t i = 0; i < std::min<size_t>(12, sorted.size()); ++i)
        printf("  %-36s %4d\n", sorted[i].second.c_str(), -sorted[i].first);

    if (dumpStuck > 0 && !allEvents.empty()) {
        printf("\n--- Sample stuck event timelines (first %d) ---\n", std::min(dumpStuck, (int)allEvents.size()));
        for (int i = 0; i < std::min(dumpStuck, (int)allEvents.size()); ++i) {
            const auto& e = allEvents[i];
            printf("\n[Event %d] seed=%d t=%.1fs %s(%s) why=%s S=%.0fm U=%+.1fm cut=%d grd=%d upZ=%.2f spd=%.1f off=%.0fdeg hitAge=%.1fs(%s) piece=%s bucket=%s\n",
                   i + 1, e.RaceSeed, e.Clock, e.Racer.c_str(), e.Type.c_str(), e.Why.c_str(), e.S, e.U, e.Cut, e.Grounded, e.UpZ, e.Speed, e.OffDeg, e.HitAge, e.HitReason.c_str(), e.HitPiece.c_str(), e.CauseBucket.c_str());
            for (const auto& s : e.Trail) {
                printf("   t=%5.1f S=%6.1f U=%+5.1f spd=%4.1f fwd=%+5.1f off=%+4.0f thr=%+4.1f str=%+4.1f grd=%d up=%.2f spin=%d slip=%d cut=%d/%d mAge=%.1f hitA=%.1f(%s)\n",
                       s.Clock, s.S, s.U, s.Speed, s.FwdSpeed, s.OffDeg, s.Thr, s.Steer, s.Grounded, s.UpZ, s.bSpin, s.Slip, s.Cut, s.bTakeCut, s.MarkAge, s.HitAge, s.HitReason.c_str());
            }
        }
    }
    return 0;
}
