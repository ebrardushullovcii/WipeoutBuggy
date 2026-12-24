// The few pieces of Unreal that BuggySim.cpp, BuggyTuning.h and CarModels.h need, so the game's own driving code runs without Unreal.
// Centimetres, X ahead, Y right, Z up, as in the game. Written for this test only: it has a ground, a ramp and some solid shapes.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <set>
#include <string>
#include <vector>
using uint8 = uint8_t; using int32 = int32_t; using uint32 = uint32_t; using TCHAR = char;
#define TEXT(x) x
#define PI 3.1415926535897932f
#define UPROPERTY(...)
#define USTRUCT(...)
#define UCLASS(...)
#define GENERATED_BODY(...)
#define SCENE_QUERY_STAT(x) 0
enum { INDEX_NONE = -1 };

struct FVector {
	double X = 0, Y = 0, Z = 0; FVector() {} FVector(double x, double y, double z) : X(x), Y(y), Z(z) {}
	FVector operator+(const FVector& b) const { return {X + b.X, Y + b.Y, Z + b.Z}; } FVector operator-(const FVector& b) const { return {X - b.X, Y - b.Y, Z - b.Z}; } FVector operator-() const { return {-X, -Y, -Z}; }
	FVector operator*(double s) const { return {X*s, Y*s, Z*s}; } FVector operator*(const FVector& b) const { return {X*b.X, Y*b.Y, Z*b.Z}; } FVector operator/(double s) const { return {X/s, Y/s, Z/s}; }
	FVector& operator+=(const FVector& b) { return *this = *this + b; } FVector& operator-=(const FVector& b) { return *this = *this - b; } FVector& operator*=(double s) { return *this = *this * s; }
	double operator|(const FVector& b) const { return X*b.X + Y*b.Y + Z*b.Z; } FVector operator^(const FVector& b) const { return {Y*b.Z - Z*b.Y, Z*b.X - X*b.Z, X*b.Y - Y*b.X}; }
	double Size() const { return std::sqrt(*this | *this); } double Size2D() const { return std::hypot(X, Y); }
	FVector GetSafeNormal() const { const double l = Size(); return l > 1e-6 ? *this / l : FVector(); }
	FVector RotateAngleAxis(double Deg, const FVector& A) const { const double a = Deg*3.14159265358979/180, c = std::cos(a), s = std::sin(a); return *this*c + (A ^ *this)*s + A*((A | *this)*(1 - c)); }
	static FVector VectorPlaneProject(const FVector& V, const FVector& N) { return V - N*(V | N); }
	static const FVector ZeroVector, UpVector, OneVector;
};
inline const FVector FVector::ZeroVector{0, 0, 0}, FVector::UpVector{0, 0, 1}, FVector::OneVector{1, 1, 1};
inline FVector operator*(double s, const FVector& v) { return v*s; }
struct FVector2f { float X = 0, Y = 0; FVector2f() {} FVector2f(float x, float y) : X(x), Y(y) {} };
struct FRotator { double Pitch, Yaw, Roll; FRotator(double p, double y, double r) : Pitch(p), Yaw(y), Roll(r) {} };
struct FQuat {
	double X = 0, Y = 0, Z = 0, W = 1; FQuat() {} FQuat(double x, double y, double z, double w) : X(x), Y(y), Z(z), W(w) {}
	FQuat(const FRotator& R) { const double d = 3.14159265358979/360, SP = std::sin(R.Pitch*d), CP = std::cos(R.Pitch*d), SY = std::sin(R.Yaw*d), CY = std::cos(R.Yaw*d), SR = std::sin(R.Roll*d), CR = std::cos(R.Roll*d); X = CR*SP*SY - SR*CP*CY; Y = -CR*SP*CY - SR*CP*SY; Z = CR*CP*SY - SR*SP*CY; W = CR*CP*CY + SR*SP*SY; }
	FQuat operator*(const FQuat& b) const { return {W*b.X + X*b.W + Y*b.Z - Z*b.Y, W*b.Y - X*b.Z + Y*b.W + Z*b.X, W*b.Z + X*b.Y - Y*b.X + Z*b.W, W*b.W - X*b.X - Y*b.Y - Z*b.Z}; }
	FVector RotateVector(const FVector& v) const { const FVector q(X, Y, Z), t = (q ^ v)*2; return v + t*W + (q ^ t); } FVector UnrotateVector(const FVector& v) const { return Inverse().RotateVector(v); }
	FQuat Inverse() const { return {-X, -Y, -Z, W}; } void Normalize() { const double l = std::sqrt(X*X + Y*Y + Z*Z + W*W); X /= l; Y /= l; Z /= l; W /= l; }
	FVector GetForwardVector() const { return RotateVector({1, 0, 0}); } FVector GetRightVector() const { return RotateVector({0, 1, 0}); } FVector GetUpVector() const { return RotateVector({0, 0, 1}); }
	void ToAxisAndAngle(FVector& A, double& Angle) const { Angle = 2*std::acos(std::clamp(W, -1., 1.)); const double s = std::sqrt(std::max(1 - W*W, 0.)); A = s < 1e-4 ? FVector(1, 0, 0) : FVector(X/s, Y/s, Z/s); }
	static const FQuat Identity;
};
inline const FQuat FQuat::Identity{};
struct FRotationMatrix {
	FVector A, B, C;
	static FRotationMatrix MakeFromZX(const FVector& Z, const FVector& X) { FRotationMatrix m; m.C = Z.GetSafeNormal(); m.B = (m.C ^ X).GetSafeNormal(); m.A = m.B ^ m.C; return m; }
	FQuat ToQuat() const {
		const double t = A.X + B.Y + C.Z; FQuat q;
		if (t > 0) { const double s = std::sqrt(t + 1)*2; q = {(B.Z - C.Y)/s, (C.X - A.Z)/s, (A.Y - B.X)/s, s/4}; }
		else if (A.X > B.Y && A.X > C.Z) { const double s = std::sqrt(1 + A.X - B.Y - C.Z)*2; q = {s/4, (B.X + A.Y)/s, (C.X + A.Z)/s, (B.Z - C.Y)/s}; }
		else if (B.Y > C.Z) { const double s = std::sqrt(1 + B.Y - A.X - C.Z)*2; q = {(B.X + A.Y)/s, s/4, (C.Y + B.Z)/s, (C.X - A.Z)/s}; }
		else { const double s = std::sqrt(1 + C.Z - A.X - B.Y)*2; q = {(C.X + A.Z)/s, (C.Y + B.Z)/s, s/4, (A.Y - B.X)/s}; }
		return q;
	}
};
struct FMath {
	template <class T, class U> static auto Max(T a, U b) { using C = std::common_type_t<T, U>; return std::max<C>(a, b); }
	template <class T, class U> static auto Min(T a, U b) { using C = std::common_type_t<T, U>; return std::min<C>(a, b); }
	template <class T, class A, class B> static T Clamp(T v, A lo, B hi) { return v < lo ? T(lo) : v > hi ? T(hi) : v; }
	template <class T> static T Abs(T v) { return v < 0 ? -v : v; } template <class T> static T Sign(T v) { return v > 0 ? T(1) : v < 0 ? T(-1) : T(0); } template <class T> static T Square(T v) { return v*v; }
	static float Lerp(double a, double b, double t) { return a + (b - a)*t; } static FVector Lerp(const FVector& a, const FVector& b, double t) { return a + (b - a)*t; }
	static float Exp(double v) { return std::exp(v); } static float Sin(double v) { return std::sin(v); } static float Tan(double v) { return std::tan(v); } static float Asin(double v) { return std::asin(v); } static float Atan2(double a, double b) { return std::atan2(a, b); }
	static float FloorToFloat(double v) { return std::floor(v); } static float DegreesToRadians(double v) { return v*3.14159265358979/180; } static float RadiansToDegrees(double v) { return v*180/3.14159265358979; }
	static float FInterpConstantTo(float a, float b, float dt, float rate) { const float d = b - a, s = rate*dt; return a + Clamp(d, -s, s); }
};
template <class T> struct TArray : std::vector<T> { using std::vector<T>::vector; void Add(const T& v) { this->push_back(v); } bool IsEmpty() const { return this->empty(); } int32 Num() const { return (int32)this->size(); } void Reset() { this->clear(); } void RemoveAt(int32 i) { this->erase(this->begin() + i); } };
struct FName : std::string { using std::string::string; FName() {} };
template <class K, class V> struct TMap : std::map<std::string, V> { const V* Find(const std::string& k) const { auto i = this->find(k); return i == this->end() ? nullptr : &i->second; } };
struct UObject {};
struct AActor {};
template <class T> const T* GetDefault() { static const T Copy; return &Copy; }

// ---- the world: a flat ground at 0, a ramp the wheels touch, and convex shapes
struct Tri { FVector a, b, c, n; };
struct Shape { std::string name; std::vector<Tri> tris; bool ramp = false; std::vector<FVector> corners; FVector lo, hi; };
enum ECollisionChannel { ECC_Vehicle }; enum { SurfaceType_Default, SurfaceType1, SurfaceType2, SurfaceType3, SurfaceType4, SurfaceType5 };
struct FSurface { int GetValue() const { return 0; } }; struct UPhysicalMaterial { FSurface SurfaceType; }; struct FMatRef { const UPhysicalMaterial* Get() const { return nullptr; } };
struct FHitResult { double Time = 1, Distance = 0; FVector ImpactPoint, ImpactNormal; FMatRef PhysMaterial; };
struct FCollisionQueryParams { bool bReturnPhysicalMaterial = false; FCollisionQueryParams(int, bool, const AActor*) {} void AddIgnoredActors(const TArray<const AActor*>&) {} };
struct FCollisionShape { double r; static FCollisionShape MakeSphere(double r) { return {r}; } };
struct UWorld {
	std::vector<Shape> shapes; std::vector<Tri> all; static constexpr double CELL = 100; double x0 = 0, y0 = 0; int nx = 0, ny = 0; std::vector<std::vector<int>> cells; mutable std::vector<int> seen; mutable int stamp = 0;
	void build() {
		size_t n = 0; for (auto& s : shapes) n += s.tris.size(); all.reserve(n); for (auto& s : shapes) for (auto& t : s.tris) { all.push_back(t); if (s.ramp) ramps.insert(&all.back()); }
		double x1 = -1e9, y1 = -1e9; x0 = y0 = 1e9; for (auto& t : all) for (auto& p : {t.a, t.b, t.c}) { x0 = std::min(x0, p.X); y0 = std::min(y0, p.Y); x1 = std::max(x1, p.X); y1 = std::max(y1, p.Y); }
		nx = int((x1 - x0)/CELL) + 1; ny = int((y1 - y0)/CELL) + 1; cells.resize(nx*ny); seen.assign(all.size(), 0);
		for (int i = 0; i < (int)all.size(); ++i) { const Tri& t = all[i]; const int a = (std::min({t.a.X, t.b.X, t.c.X}) - x0)/CELL, b = (std::max({t.a.X, t.b.X, t.c.X}) - x0)/CELL, c = (std::min({t.a.Y, t.b.Y, t.c.Y}) - y0)/CELL, d = (std::max({t.a.Y, t.b.Y, t.c.Y}) - y0)/CELL; for (int x = a; x <= b; ++x) for (int y = c; y <= d; ++y) cells[y*nx + x].push_back(i); }
	}
	template <class F> void near(const FVector& A, const FVector& B, double r, F f) const {
		const int a = std::max(0, (int)std::floor((std::min(A.X, B.X) - r - x0)/CELL)), b = std::min(nx - 1, (int)std::floor((std::max(A.X, B.X) + r - x0)/CELL)), c = std::max(0, (int)std::floor((std::min(A.Y, B.Y) - r - y0)/CELL)), d = std::min(ny - 1, (int)std::floor((std::max(A.Y, B.Y) + r - y0)/CELL)); ++stamp;
		for (int y = c; y <= d; ++y) for (int x = a; x <= b; ++x) for (int i : cells[y*nx + x]) if (seen[i] != stamp) { seen[i] = stamp; f(all[i]); }
	}
	static bool inside(const Tri& t, const FVector& p) { return (((t.b - t.a) ^ (p - t.a)) | t.n) >= -1e-9 && (((t.c - t.b) ^ (p - t.b)) | t.n) >= -1e-9 && (((t.a - t.c) ^ (p - t.c)) | t.n) >= -1e-9; }
	// a ball that moves from A by D, r 0 is a ray. The first thing it meets
	bool sweep(FHitResult& H, const FVector& A, const FVector& D, double r) const {
		double best = 2; FVector n, at; const double len2 = D | D;
		if (D.Z < 0) { const double t = (r - A.Z)/D.Z; if (t >= 0 && t <= 1) { best = t; n = {0, 0, 1}; at = A + D*t; at.Z = 0; } }
		const auto ball = [&](const FVector& c, const Tri& t) { const FVector m = A - c; const double b = m | D, q = (m | m) - r*r; if (b >= 0 || q < 0) return; const double e = b*b - len2*q; if (e < 0) return; const double s = (-b - std::sqrt(e))/len2; if (s >= 0 && s < best && s <= 1) { best = s; n = t.n; at = c; } };
		near(A, A + D, r + 1, [&](const Tri& t) {
			const double dn = D | t.n; if (dn >= 0) return; // only from outside
			const double s = (r - ((A - t.a) | t.n))/dn; if (s >= 0 && s <= 1 && s < best) { const FVector p = A + D*s - t.n*r; if (inside(t, p)) { best = s; n = t.n; at = p; return; } }
			if (r <= 0) return;
			for (auto& e : {std::pair(t.a, t.b), std::pair(t.b, t.c), std::pair(t.c, t.a)}) {
				const FVector d = e.second - e.first, m = A - e.first; const double dd = d | d, md = m | d, nd = D | d, a = dd*len2 - nd*nd, k = (m | m) - r*r, c = dd*k - md*md, b = dd*(m | D) - nd*md; if (a > 1e-9 && b < 0) { const double q = b*b - a*c; if (q >= 0) { const double s2 = (-b - std::sqrt(q))/a, u = (md + s2*nd)/dd; if (s2 >= 0 && s2 < best && s2 <= 1 && u >= 0 && u <= 1) { best = s2; n = t.n; at = e.first + d*u; } } }
				ball(e.first, t);
			}
		});
		if (best > 1) return false;
		H.Time = best; H.Distance = std::sqrt(len2)*best; H.ImpactNormal = n; H.ImpactPoint = at; return true;
	}
	// the top of one shape right below a point
	bool sweepRamp(const Shape& s, FHitResult& H, const FVector& A, double down) const { const UWorld& w = *this; (void)s; const FVector D(0, 0, -down); double best = 2; w.near(A, A, 1, [&](const Tri& t) { if (t.n.Z <= .05) return; const double k = (-((A - t.a) | t.n))/(D | t.n); if (k >= 0 && k < best && k <= 1 && inside(t, A + D*k) && ramps.count(&t)) { best = k; H.ImpactNormal = t.n; H.ImpactPoint = A + D*k; } }); return best <= 1; }
	std::set<const Tri*> ramps;
	bool SweepSingleByChannel(FHitResult& H, const FVector& A, const FVector& B, const FQuat&, ECollisionChannel, const FCollisionShape& S, const FCollisionQueryParams&) const { return sweep(H, A, B - A, S.r); }
	bool LineTraceSingleByChannel(FHitResult& H, const FVector& A, const FVector& B, ECollisionChannel, const FCollisionQueryParams&) const { return sweep(H, A, B - A, 0); }
};

namespace Chaos {
	struct FRigidBodyHandle_Internal {
		FVector x, v, w, com, inertia, force, torque; FQuat q; double m = 1;
		FQuat R() const { return q; } FVector X() const { return x; } FVector V() const { return v; } FVector W() const { return w; } double M() const { return m; } FVector CenterOfMass() const { return com; }
		void AddForce(const FVector& f) { force += f; } void AddTorque(const FVector& t) { torque += t; } void SetV(const FVector& n) { v = n; } void SetW(const FVector& n) { w = n; }
		FVector turn(const FVector& t) const { const FVector l = q.UnrotateVector(t); return q.RotateVector({l.X/inertia.X, l.Y/inertia.Y, l.Z/inertia.Z}); }
	};
}
