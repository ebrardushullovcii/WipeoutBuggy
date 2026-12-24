// The few pieces of Unreal that the game's driving and race code need, so that code runs unchanged without Unreal.
// Centimetres, X ahead, Y right, Z up, as in the game. The world itself, what a wheel or a ray meets, is in world.h.
#pragma once
#include <algorithm>
#include <climits>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <thread>
#include <atomic>
#include <vector>
using uint8 = uint8_t; using int32 = int32_t; using uint32 = uint32_t; using TCHAR = char;
#define TEXT(x) x
#define PI 3.1415926535897932f
#define UPROPERTY(...)
#define UFUNCTION(...)
#define USTRUCT(...)
#define UCLASS(...)
#define GENERATED_BODY(...) using Super = AActor;
#define SCENE_QUERY_STAT(x) 0
enum { INDEX_NONE = -1 };
constexpr double RAD = 3.14159265358979 / 180;

struct FRotator;
struct FVector {
    bool IsZero() const { return X == 0 && Y == 0 && Z == 0; }
	double X = 0, Y = 0, Z = 0;
	FVector() {} FVector(double x, double y, double z) : X(x), Y(y), Z(z) {}
	FVector operator+(const FVector& b) const { return {X + b.X, Y + b.Y, Z + b.Z}; }
	FVector operator-(const FVector& b) const { return {X - b.X, Y - b.Y, Z - b.Z}; }
	FVector operator-() const { return {-X, -Y, -Z}; }
	FVector operator*(double s) const { return {X * s, Y * s, Z * s}; }
	FVector operator*(const FVector& b) const { return {X * b.X, Y * b.Y, Z * b.Z}; }
	FVector operator/(double s) const { return {X / s, Y / s, Z / s}; }
	FVector& operator+=(const FVector& b) { return *this = *this + b; }
	FVector& operator-=(const FVector& b) { return *this = *this - b; }
	FVector& operator*=(double s) { return *this = *this * s; }
	FVector& operator/=(double s) { return *this = *this / s; }
	double operator|(const FVector& b) const { return X * b.X + Y * b.Y + Z * b.Z; }
	FVector operator^(const FVector& b) const { return {Y * b.Z - Z * b.Y, Z * b.X - X * b.Z, X * b.Y - Y * b.X}; }
	double Size() const { return std::sqrt(*this | *this); }
	double Size2D() const { return std::hypot(X, Y); }
	FVector GetSafeNormal() const { const double l = Size(); return l > 1e-4 ? *this / l : FVector(); }
	FVector GetSafeNormal2D() const { const double l = Size2D(); return l > 1e-4 ? FVector(X / l, Y / l, 0) : FVector(); }
	FVector RotateAngleAxis(double Deg, const FVector& A) const { const double a = Deg * RAD, c = std::cos(a), s = std::sin(a); return *this * c + (A ^ *this) * s + A * ((A | *this) * (1 - c)); }
	FRotator Rotation() const;
	static FVector VectorPlaneProject(const FVector& V, const FVector& N) { return V - N * (V | N); }
	static double Dist2D(const FVector& a, const FVector& b) { return (a - b).Size2D(); }
	static double DistSquared(const FVector& a, const FVector& b) { return (a - b) | (a - b); }
	static const FVector ZeroVector, UpVector, OneVector, ForwardVector, RightVector;
};
inline const FVector FVector::ZeroVector{0, 0, 0}, FVector::UpVector{0, 0, 1}, FVector::OneVector{1, 1, 1}, FVector::ForwardVector{1, 0, 0}, FVector::RightVector{0, 1, 0};
inline FVector operator*(double s, const FVector& v) { return v * s; }
struct FVector2f { float X = 0, Y = 0; FVector2f() {} FVector2f(float x, float y) : X(x), Y(y) {} };
struct FVector2D {
	double X = 0, Y = 0;
	FVector2D() {} FVector2D(double x, double y) : X(x), Y(y) {} explicit FVector2D(const FVector& v) : X(v.X), Y(v.Y) {}
	FVector2D operator+(const FVector2D& b) const { return {X + b.X, Y + b.Y}; } FVector2D operator-(const FVector2D& b) const { return {X - b.X, Y - b.Y}; } FVector2D operator*(double s) const { return {X * s, Y * s}; }
	double operator|(const FVector2D& b) const { return X * b.X + Y * b.Y; } double operator^(const FVector2D& b) const { return X * b.Y - Y * b.X; }
	double SizeSquared() const { return X * X + Y * Y; }
	FVector2D GetSafeNormal() const { const double l = std::hypot(X, Y); return l > 1e-4 ? FVector2D(X / l, Y / l) : FVector2D(); }
	static double Distance(const FVector2D& a, const FVector2D& b) { return std::hypot(a.X - b.X, a.Y - b.Y); }
};
struct FRotator { double Pitch, Yaw, Roll; FRotator(double p, double y, double r) : Pitch(p), Yaw(y), Roll(r) {} };
inline FRotator FVector::Rotation() const { return FRotator(std::atan2(Z, Size2D()) / RAD, std::atan2(Y, X) / RAD, 0); }
struct FQuat {
	double X = 0, Y = 0, Z = 0, W = 1;
	FQuat() {} FQuat(double x, double y, double z, double w) : X(x), Y(y), Z(z), W(w) {}
	FQuat(const FVector& A, double Angle) { const double s = std::sin(Angle / 2); X = A.X * s; Y = A.Y * s; Z = A.Z * s; W = std::cos(Angle / 2); }
	FQuat(const FRotator& R) {
		const double d = RAD / 2, SP = std::sin(R.Pitch * d), CP = std::cos(R.Pitch * d), SY = std::sin(R.Yaw * d), CY = std::cos(R.Yaw * d), SR = std::sin(R.Roll * d), CR = std::cos(R.Roll * d);
		X = CR * SP * SY - SR * CP * CY; Y = -CR * SP * CY - SR * CP * SY; Z = CR * CP * SY - SR * SP * CY; W = CR * CP * CY + SR * SP * SY;
	}
	FQuat operator*(const FQuat& b) const { return {W * b.X + X * b.W + Y * b.Z - Z * b.Y, W * b.Y - X * b.Z + Y * b.W + Z * b.X, W * b.Z + X * b.Y - Y * b.X + Z * b.W, W * b.W - X * b.X - Y * b.Y - Z * b.Z}; }
	FVector RotateVector(const FVector& v) const { const FVector q(X, Y, Z), t = (q ^ v) * 2; return v + t * W + (q ^ t); }
	FVector UnrotateVector(const FVector& v) const { return Inverse().RotateVector(v); }
	FQuat Inverse() const { return {-X, -Y, -Z, W}; }
	void Normalize() { const double l = std::sqrt(X * X + Y * Y + Z * Z + W * W); X /= l; Y /= l; Z /= l; W /= l; }
	FVector GetForwardVector() const { return RotateVector({1, 0, 0}); } FVector GetRightVector() const { return RotateVector({0, 1, 0}); } FVector GetUpVector() const { return RotateVector({0, 0, 1}); }
	void ToAxisAndAngle(FVector& A, double& Angle) const { Angle = 2 * std::acos(std::clamp(W, -1., 1.)); const double s = std::sqrt(std::max(1 - W * W, 0.)); A = s < 1e-4 ? FVector(1, 0, 0) : FVector(X / s, Y / s, Z / s); }
	static const FQuat Identity;
};
inline const FQuat FQuat::Identity{};
struct FTransform { FVector At; FQuat Turn; FVector GetLocation() const { return At; } FQuat GetRotation() const { return Turn; } };
struct FRotationMatrix {
	FVector A, B, C;
	static FRotationMatrix MakeFromZX(const FVector& Z, const FVector& X) { FRotationMatrix m; m.C = Z.GetSafeNormal(); m.B = (m.C ^ X).GetSafeNormal(); m.A = m.B ^ m.C; return m; }
	FQuat ToQuat() const {
		const double t = A.X + B.Y + C.Z; FQuat q;
		if (t > 0) { const double s = std::sqrt(t + 1) * 2; q = {(B.Z - C.Y) / s, (C.X - A.Z) / s, (A.Y - B.X) / s, s / 4}; }
		else if (A.X > B.Y && A.X > C.Z) { const double s = std::sqrt(1 + A.X - B.Y - C.Z) * 2; q = {s / 4, (B.X + A.Y) / s, (C.X + A.Z) / s, (B.Z - C.Y) / s}; }
		else if (B.Y > C.Z) { const double s = std::sqrt(1 + B.Y - A.X - C.Z) * 2; q = {(B.X + A.Y) / s, s / 4, (C.Y + B.Z) / s, (C.X - A.Z) / s}; }
		else { const double s = std::sqrt(1 + C.Z - A.X - B.Y) * 2; q = {(C.X + A.Z) / s, (C.Y + B.Z) / s, s / 4, (A.Y - B.X) / s}; }
		return q;
	}
};
struct FMath {
	template <class T, class U> static auto Max(T a, U b) { using C = std::common_type_t<T, U>; return std::max<C>(a, b); }
	template <class T, class U> static auto Min(T a, U b) { using C = std::common_type_t<T, U>; return std::min<C>(a, b); }
	template <class T, class A, class B> static T Clamp(T v, A lo, B hi) { return v < lo ? T(lo) : v > hi ? T(hi) : v; }
	template <class T> static T Abs(T v) { return v < 0 ? -v : v; }
	template <class T> static T Sign(T v) { return v > 0 ? T(1) : v < 0 ? T(-1) : T(0); }
	template <class T> static T Square(T v) { return v * v; }
	static float Lerp(double a, double b, double t) { return a + (b - a) * t; }
	static FVector Lerp(const FVector& a, const FVector& b, double t) { return a + (b - a) * t; }
	static float Exp(double v) { return std::exp(v); } static float Sin(double v) { return std::sin(v); } static float Cos(double v) { return std::cos(v); } static float Tan(double v) { return std::tan(v); }
	static float Asin(double v) { return std::asin(v); } static float Atan2(double a, double b) { return std::atan2(a, b); } static double Sqrt(double v) { return std::sqrt(v); } static float Pow(double a, double b) { return std::pow(a, b); }
	static float FloorToFloat(double v) { return std::floor(v); }
	static int32 FloorToInt(double v) { return (int32)std::floor(v); } static int32 CeilToInt(double v) { return (int32)std::ceil(v); } static int32 RoundToInt(double v) { return (int32)std::floor(v + .5); }
	static float DegreesToRadians(double v) { return v * RAD; } static float RadiansToDegrees(double v) { return v / RAD; }
	static float GetMappedRangeValueClamped(const FVector2f& in, const FVector2f& out, float v) { return Lerp(out.X, out.Y, Clamp((v - in.X) / (in.Y - in.X), 0.f, 1.f)); }
	static float FInterpConstantTo(float a, float b, float dt, float rate) { const float d = b - a, s = rate * dt; return a + Clamp(d, -s, s); }
	static float FInterpTo(float a, float b, float dt, float rate) { return rate <= 0 ? b : a + (b - a) * Clamp(dt * rate, 0.f, 1.f); }
	static float SmoothStep(float a, float b, float x) { if (x < a) return 0; if (x >= b) return 1; const float f = (x - a) / (b - a); return f * f * (3 - 2 * f); }
	static double FindDeltaAngleDegrees(double a, double b) { double d = std::fmod(b - a, 360.); return d > 180 ? d - 360 : d < -180 ? d + 360 : d; }
	/** Smooth noise between -1 and 1 like Unreal's, though not the same numbers. */
	static float PerlinNoise1D(float x) {
		const auto grad = [](int i) { uint32 h = uint32(i) * 2654435761u; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; return (h & 0xffff) / 32767.5f - 1.f; };
		const int i = (int)std::floor(x); const float f = x - i, u = f * f * f * (f * (f * 6 - 15) + 10); return 2.f * ((1 - u) * grad(i) * f + u * grad(i + 1) * (f - 1));
	}
};
/** The same dice as in the game. */
struct FRandomStream {
	int32 Seed = 0; void Initialize(int32 s) { Seed = s; }
	uint32 GetUnsignedInt() { Seed = int32(uint32(Seed) * 196314165u + 907633515u); return (uint32)Seed; }
	float FRand() { const uint32 b = 0x3F800000u | (GetUnsignedInt() >> 9); float f; std::memcpy(&f, &b, 4); return f - 1.f; }
	float FRandRange(float a, float b) { return a + (b - a) * FRand(); }
};
template <class T> struct TArray : std::vector<T> {
	using std::vector<T>::vector;
	void Add(const T& v) { this->push_back(v); } bool IsEmpty() const { return this->empty(); } int32 Num() const { return (int32)this->size(); } void Reset() { this->clear(); } void RemoveAt(int32 i) { this->erase(this->begin() + i); }
	bool IsValidIndex(int32 i) const { return i >= 0 && i < Num(); } T& Last() { return this->back(); } const T& Last() const { return this->back(); } void SetNumZeroed(int32 n) { this->assign(n, T()); } void Init(const T& v, int32 n) { this->assign(n, v); }
	T Pop() { T v = this->back(); this->pop_back(); return v; }
};
struct FString : std::string { using std::string::string; FString() {} FString(const std::string& s) : std::string(s) {} };
struct FName : std::string { using std::string::string; FName() {} FName(const std::string& s) : std::string(s) {} FString ToString() const { return *this; } };
inline const FName NAME_None;
template <class K, class V> struct TMap : std::map<K, V> { void Add(const K& k, const V& v) { (*this)[k] = v; } const V* Find(const K& k) const { auto i = this->find(k); return i == this->end() ? nullptr : &i->second; } };
template <class A, class B> using TPair = std::pair<A, B>;
template <class T> using TObjectPtr = T*;
template <class T> struct TNumericLimits { static T Max() { return std::numeric_limits<T>::max(); } };
struct UObject {}; struct USceneComponent {}; struct UStaticMesh {}; struct AStaticMeshActor;
struct UPrimitiveComponent : USceneComponent { float Mass = 0; float GetMass() const { return Mass; } };
struct AActor {
	USceneComponent* RootComponent = nullptr;
	virtual ~AActor() {} virtual void BeginPlay() {} virtual void Tick(float) {}
	virtual FVector GetActorForwardVector() const { return {1, 0, 0}; } FRotator GetActorRotation() const { return GetActorForwardVector().Rotation(); }
	template <class T> T* CreateDefaultSubobject(const char*) { return nullptr; }
};
template <class T> T* Cast(USceneComponent* c) { return static_cast<T*>(c); }
template <class T> const T* GetDefault() { static const T Copy; return &Copy; }

enum ECollisionChannel { ECC_Vehicle, ECC_Camera };
enum { SurfaceType_Default, SurfaceType1, SurfaceType2, SurfaceType3, SurfaceType4, SurfaceType5 };
struct FSurfaceValue { int V = 0; int GetValue() const { return V; } };
struct UPhysicalMaterial { FSurfaceValue SurfaceType; };
struct FMatRef { const UPhysicalMaterial* Is = nullptr; const UPhysicalMaterial* Get() const { return Is; } };
struct FHitResult { double Time = 1, Distance = 0; FVector ImpactPoint, ImpactNormal; FMatRef PhysMaterial; bool bStartPenetrating = false; int Piece = -1; };
struct FCollisionQueryParams { bool bReturnPhysicalMaterial = false; FCollisionQueryParams(int, bool, const AActor*) {} void AddIgnoredActors(const TArray<const AActor*>&) {} };
struct FCollisionShape { double r; static FCollisionShape MakeSphere(double r) { return {r}; } };

namespace Chaos {
	/** One rigid body, with the calls the driving model makes. */
	struct FRigidBodyHandle_Internal {
		FVector x, v, w, com, inertia, force, torque; FQuat q; double m = 1;
		FQuat R() const { return q; } FVector X() const { return x; } FVector V() const { return v; } FVector W() const { return w; } double M() const { return m; } FVector CenterOfMass() const { return com; }
		void AddForce(const FVector& f) { force += f; } void AddTorque(const FVector& t) { torque += t; } void SetV(const FVector& n) { v = n; } void SetW(const FVector& n) { w = n; }
		FVector Turn(const FVector& t) const { const FVector l = q.UnrotateVector(t); return q.RotateVector({l.X / inertia.X, l.Y / inertia.Y, l.Z / inertia.Z}); }
	};
}
#include "world.h"
