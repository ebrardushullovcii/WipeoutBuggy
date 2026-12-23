// Just enough of Unreal's maths and names to compile the game's own driving code, Game/Source/WipeoutBuggy/BuggySim.cpp, without Unreal.
// The world is one height per point (see car.cpp). Not used by the game.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <type_traits>
#include <vector>
typedef int32_t int32; typedef uint32_t uint32; typedef uint8_t uint8;
#ifndef PI
#define PI 3.1415926535897932
#endif
#define USTRUCT(...)
#define UCLASS(...)
#define UPROPERTY(...)
#define GENERATED_BODY()
#define SCENE_QUERY_STAT(x) 0
struct UObject {};
struct AActor {};
template <class T> const T* GetDefault() { static T V; return &V; }

struct FMath
{
	template <class A, class B> using C = std::common_type_t<A, B>;
	template <class A, class B> static C<A, B> Max(A a, B b) { return a > b ? C<A, B>(a) : C<A, B>(b); }
	template <class A, class B> static C<A, B> Min(A a, B b) { return a < b ? C<A, B>(a) : C<A, B>(b); }
	template <class X, class A, class B> static X Clamp(X x, A a, B b) { return X(x < a ? a : x > b ? b : x); }
	template <class A> static A Abs(A a) { return a < 0 ? -a : a; }
	template <class A> static A Sign(A a) { return a > 0 ? A(1) : a < 0 ? A(-1) : A(0); }
	template <class A> static A Square(A a) { return a * a; }
	template <class A> static A Exp(A a) { return std::exp(a); }
	template <class A> static A Sin(A a) { return std::sin(a); }
	template <class A> static A Tan(A a) { return std::tan(a); }
	template <class A> static A Asin(A a) { return std::asin(a); }
	template <class A, class B> static C<A, B> Atan2(A a, B b) { return std::atan2(C<A, B>(a), C<A, B>(b)); }
	template <class A> static A RadiansToDegrees(A a) { return A(a * (180. / PI)); }
	template <class A> static A DegreesToRadians(A a) { return A(a * (PI / 180.)); }
	static float FloorToFloat(float a) { return std::floor(a); }
	template <class V, class F> static V Lerp(const V& a, const V& b, F t) { return V(a + (b - a) * t); }
	static float Lerp(float a, float b, float t) { return a + (b - a) * t; }
	static float FInterpConstantTo(float Now, float To, float Dt, float Speed) { const float D = To - Now, S = Speed * Dt; return Now + (D > S ? S : D < -S ? -S : D); }
};

struct FVector
{
	double X = 0, Y = 0, Z = 0;
	FVector() {}
	FVector(double x, double y, double z) : X(x), Y(y), Z(z) {}
	bool IsZero() const { return X == 0 && Y == 0 && Z == 0; }
	static const FVector ZeroVector, UpVector;
	FVector operator+(const FVector& b) const { return { X + b.X, Y + b.Y, Z + b.Z }; }
	FVector operator-(const FVector& b) const { return { X - b.X, Y - b.Y, Z - b.Z }; }
	FVector operator-() const { return { -X, -Y, -Z }; }
	FVector operator*(double s) const { return { X * s, Y * s, Z * s }; }
	FVector operator/(double s) const { return *this * (1. / s); }
	FVector& operator+=(const FVector& b) { X += b.X; Y += b.Y; Z += b.Z; return *this; }
	FVector& operator-=(const FVector& b) { X -= b.X; Y -= b.Y; Z -= b.Z; return *this; }
	double operator|(const FVector& b) const { return X * b.X + Y * b.Y + Z * b.Z; }
	FVector operator^(const FVector& b) const { return { Y * b.Z - Z * b.Y, Z * b.X - X * b.Z, X * b.Y - Y * b.X }; }
	double Size() const { return std::sqrt(*this | *this); }
	double Size2D() const { return std::sqrt(X * X + Y * Y); }
	FVector GetSafeNormal() const { const double S = Size(); return S < 1e-4 ? FVector() : *this * (1. / S); }
	static FVector VectorPlaneProject(const FVector& V, const FVector& N) { return V - N * (V | N); }
	FVector RotateAngleAxis(double Deg, const FVector& A) const { const double S = std::sin(Deg * PI / 180.), C = std::cos(Deg * PI / 180.); return *this * C + (A ^ *this) * S + A * ((A | *this) * (1. - C)); }
};
inline FVector operator*(double s, const FVector& v) { return v * s; }

struct FRotator { double Pitch, Yaw, Roll; FRotator(double p, double y, double r) : Pitch(p), Yaw(y), Roll(r) {} };

struct FQuat
{
	double X = 0, Y = 0, Z = 0, W = 1;
	FQuat() {}
	FQuat(double x, double y, double z, double w) : X(x), Y(y), Z(z), W(w) {}
	explicit FQuat(const FRotator& R)
	{
		const double k = PI / 360., SP = std::sin(R.Pitch * k), CP = std::cos(R.Pitch * k), SY = std::sin(R.Yaw * k), CY = std::cos(R.Yaw * k), SR = std::sin(R.Roll * k), CR = std::cos(R.Roll * k);
		X = CR * SP * SY - SR * CP * CY; Y = -CR * SP * CY - SR * CP * SY; Z = CR * CP * SY - SR * SP * CY; W = CR * CP * CY + SR * SP * SY;
	}
	static const FQuat Identity;
	FQuat operator*(const FQuat& b) const { return { W * b.X + X * b.W + Y * b.Z - Z * b.Y, W * b.Y - X * b.Z + Y * b.W + Z * b.X, W * b.Z + X * b.Y - Y * b.X + Z * b.W, W * b.W - X * b.X - Y * b.Y - Z * b.Z }; }
	FQuat Inverse() const { return { -X, -Y, -Z, W }; }
	FVector RotateVector(const FVector& v) const { const FVector Q(X, Y, Z), T = (Q ^ v) * 2.; return v + T * W + (Q ^ T); }
	FVector GetForwardVector() const { return RotateVector({ 1, 0, 0 }); }
	FVector GetRightVector() const { return RotateVector({ 0, 1, 0 }); }
	FVector GetUpVector() const { return RotateVector({ 0, 0, 1 }); }
	void ToAxisAndAngle(FVector& A, double& Angle) const { Angle = 2. * std::acos(std::min(1., std::max(-1., W))); const double S = std::sqrt(std::max(1. - W * W, 0.)); A = S < 1e-4 ? FVector(1, 0, 0) : FVector(X / S, Y / S, Z / S); }
	void Normalize() { const double S = 1. / std::sqrt(X * X + Y * Y + Z * Z + W * W); X *= S; Y *= S; Z *= S; W *= S; }
};

struct FRotationMatrix
{
	FVector A, B, C; // where X, Y and Z point
	static FRotationMatrix MakeFromZX(const FVector& Z, const FVector& X) { FRotationMatrix M; M.C = Z.GetSafeNormal(); M.B = (M.C ^ X).GetSafeNormal(); M.A = M.B ^ M.C; return M; }
	FQuat ToQuat() const
	{
		const double a = A.X, b = B.Y, c = C.Z, T = a + b + c; FQuat q;
		if (T > 0) { const double s = std::sqrt(T + 1.) * 2.; q = { (B.Z - C.Y) / s, (C.X - A.Z) / s, (A.Y - B.X) / s, s / 4. }; }
		else if (a > b && a > c) { const double s = std::sqrt(1. + a - b - c) * 2.; q = { s / 4., (B.X + A.Y) / s, (C.X + A.Z) / s, (B.Z - C.Y) / s }; }
		else if (b > c) { const double s = std::sqrt(1. + b - a - c) * 2.; q = { (B.X + A.Y) / s, s / 4., (C.Y + B.Z) / s, (C.X - A.Z) / s }; }
		else { const double s = std::sqrt(1. + c - a - b) * 2.; q = { (C.X + A.Z) / s, (C.Y + B.Z) / s, s / 4., (A.Y - B.X) / s }; }
		q.Normalize(); return q;
	}
};

template <class T> struct TArray : std::vector<T>
{
	bool IsEmpty() const { return this->empty(); }
	int32 Num() const { return int32(this->size()); }
	void Add(const T& V) { this->push_back(V); }
	void RemoveAt(int32 i) { this->erase(this->begin() + i); }
	void Reset() { this->clear(); }
};

enum { SurfaceType_Default, SurfaceType1, SurfaceType2, SurfaceType3, SurfaceType4, SurfaceType5 };
enum { ECC_Vehicle };
struct FSurface { int V; int GetValue() const { return V; } };
struct UPhysicalMaterial { FSurface SurfaceType; };
struct FMatRef { const UPhysicalMaterial* P = nullptr; const UPhysicalMaterial* Get() const { return P; } };
struct FHitResult { double Time = 1., Distance = 0.; FVector ImpactPoint, ImpactNormal = { 0, 0, 1 }; FMatRef PhysMaterial; };
struct FCollisionQueryParams { bool bReturnPhysicalMaterial = false; FCollisionQueryParams(int, bool, const AActor*) {} void AddIgnoredActors(const TArray<const AActor*>&) {} };
struct FCollisionShape { double R; static FCollisionShape MakeSphere(double r) { return { r }; } };
struct UWorld
{
	bool SweepSingleByChannel(FHitResult&, const FVector& From, const FVector& To, const FQuat&, int, const FCollisionShape&, const FCollisionQueryParams&) const;
	bool LineTraceSingleByChannel(FHitResult&, const FVector& From, const FVector& To, int, const FCollisionQueryParams&) const;
};
namespace Chaos
{
	/** One rigid body: the car. */
	struct FRigidBodyHandle_Internal
	{
		FVector Pos, Vel, Spin, Com, Force, Torque; FQuat Rot; double Mass = 900.;
		FQuat R() const { return Rot; } FVector X() const { return Pos; } FVector CenterOfMass() const { return Com; } FVector V() const { return Vel; } FVector W() const { return Spin; } double M() const { return Mass; }
		void AddForce(const FVector& F) { Force += F; } void AddTorque(const FVector& T) { Torque += T; } void SetV(const FVector& v) { Vel = v; } void SetW(const FVector& w) { Spin = w; }
	};
}
