#pragma once
// Solid shapes, and one kind of body that moves by forces: the car. Lengths in cm, like in Unreal.
#include "Core.h"
#include <memory>
#include <vector>

struct FTri { FVector3f A, B, C; };
/** Where a moving ball or a ray first touches something. */
struct FTouch { double Time = 1; FVector Center, Point, Normal; double Depth = 0; bool bInside = false; int32 Face = -1, Piece = 0; uint8 Surface = 0; };

/** Triangles with a tree over them, so that a question only looks at the few that are near. */
class FTriMesh
{
public:
	std::vector<FTri> Tris; std::vector<int32> Piece; std::vector<uint8> Surface;
	/** A map's ground, like in Unreal: a triangle stops only what comes at the side its face looks to. From behind, cars, rays and shots go through. */
	bool bOneSide = false;
	/** Pieces that stop from every side all the same, one flag for each piece: in Unreal a plant's hull and a palm's trunk are real shapes, not triangles. */
	std::vector<uint8> BothSides;
	bool OneSide(int32 P) const { return bOneSide && !(size_t(P) < BothSides.size() && BothSides[P]); }
	struct FNode { FVector3f Min, Max; int32 Left = 0, Count = 0; }; std::vector<FNode> Nodes;
	void Build(); FBox Bounds() const;
	/** Moves a ball from A to B. Take(piece) says which pieces count. Finds the first touch before Best.Time. */
	template <class F> bool Sweep(const FVector& A, const FVector& B, double Radius, FTouch& Best, F&& Take) const;
	/** Do(triangle index) for every triangle whose box meets this one. Stops when Do returns false. */
	template <class F> void Near(const FVector& Min, const FVector& Max, F&& Do) const;
};
bool SweepTri(const FTri& T, const FVector& A, const FVector& Way, double Radius, FTouch& Best, bool bOneSide = false);
bool SweepCapsule(const FVector& P, const FVector& Q, double R, const FVector& A, const FVector& Way, double Radius, FTouch& Best);
FVector NearestOnTri(const FTri& T, const FVector& P); FVector NearestOnLine(const FVector& A, const FVector& B, const FVector& P);
bool BoxMeetsTri(const FVector& Center, const FQuat& R, const FVector& Half, const FTri& T);

/** One thing's solid shape, in its own space. */
struct FSolid
{
	struct FBoxPart { FVector Center, Half; FQuat R; }; struct FCapsulePart { FVector A, B; double R; };
	std::vector<FBoxPart> Boxes; std::vector<FCapsulePart> Capsules; std::shared_ptr<FTriMesh> Mesh; FBox Local = FBox(ForceInit); /** How far it reaches from its middle, however it's turned. */ double Reach = 0;
	void AddBox(const FVector& Center, const FVector& Half, const FQuat& R = FQuat()); void AddCapsule(const FVector& A, const FVector& B, double R); void AddHull(const TArray<FVector>& Points); void Finish();
	bool Empty() const { return Boxes.empty() && Capsules.empty() && (!Mesh || Mesh->Tris.empty()); }
	bool Sweep(const FTransform& At, const FVector& A, const FVector& B, double Radius, FTouch& Best) const;
	/** Whether a box or ball (Half.X its radius) in the world touches this. */
	bool Meets(const FTransform& At, const FVector& P, const FQuat& R, const FVector& Half, bool bBall) const;
};

struct FContact { FVector Point, Normal; double Gap = 0; class UPrimitiveComponent* Other = nullptr; double Push = 0, Slide1 = 0, Slide2 = 0, Want = 0; FTouch T; /** The other one, when it moves by forces too. */ struct FRigid* Mate = nullptr; };
/** For tests and records: every push between two moving bodies, while Pairs points somewhere. Push is what the first one got from the other. */
struct FPairPush { const class UPrimitiveComponent* Of, * From; FVector Push; };
inline std::vector<FPairPush>* GPairPushes = nullptr;
/** A body that forces move. X is where its component is, V the speed of its centre of mass. */
struct FRigid
{
	FVector X, V, W, Force, Torque, I = FVector(1, 1, 1), Com; FQuat R, MassR; /** One over the inertia, in the body's own space, as three rows. */ FVector InvRow[3] = { FVector(1, 0, 0), FVector(0, 1, 0), FVector(0, 0, 1) }; void SetInertia(const double (&T)[3][3]); double M = 1, Linear = 0.01, Angular = 0, MaxSpin = 60, Friction = 0.7, Bounce = 0.3; bool bGravity = true;
	struct FBall { FVector At; double R; }; std::vector<FBall> Balls; double Reach = 0;
	/** Its last places, the newest at the end. Unreal's game never sees the newest one: with async physics it looks two steps back and blends (p.AsyncInterpolationMultiplier). Seen is that place and speed, and what the game sets counts at once. */
	struct FPast { FVector X, V, W; FQuat R; }; std::vector<FPast> Past; FPast Seen; static constexpr int LookBack = 2;
	void Remember() { Past.push_back({ X, V, W, R }); if (int(Past.size()) > LookBack + 1) Past.erase(Past.begin()); } void Look(double Share);
	void GivePlace(const FVector& x, const FQuat& r) { X = Seen.X = x; R = Seen.R = r; for (FPast& P : Past) { P.X = x; P.R = r; } } void GiveSpeed(const FVector& v) { V = Seen.V = v; for (FPast& P : Past) P.V = v; } void GiveSpin(const FVector& w) { W = Seen.W = w; for (FPast& P : Past) P.W = w; }
	/** The ground's triangles around the car, kept while it stays near, because the same ones are asked for 120 times a second. */
	struct FHere { int32 Piece, Tri; FVector3f Lo, Hi; FVector A, N; }; std::vector<FHere> Here; FVector HereMid; double HereFar = -1; const void* HereOf = nullptr;
	FVector Center() const { return X + R.RotateVector(Com); } FVector At(const FVector& P) const { return V + (W ^ (P - Center())); } FVector InvI(const FVector& T) const; void Impulse(const FVector& J, const FVector& P) { V += J / M; W += InvI((P - Center()) ^ J); }
	void Forces(double Dt); void Solve(std::vector<FContact>&, double Dt); void Move(double Dt);
};

template <class F> bool FTriMesh::Sweep(const FVector& A, const FVector& B, double Radius, FTouch& Best, F&& Take) const
{
	if (Nodes.empty()) return false;
	const FVector Way = B - A; const double Inv[3] = { Way.X ? 1 / Way.X : 1e30, Way.Y ? 1 / Way.Y : 1e30, Way.Z ? 1 / Way.Z : 1e30 }, From[3] = { A.X, A.Y, A.Z };
	const auto Enter = [&](const FNode& N) { const double Lo[3] = { N.Min.X - Radius, N.Min.Y - Radius, N.Min.Z - Radius }, Hi[3] = { N.Max.X + Radius, N.Max.Y + Radius, N.Max.Z + Radius }; double T0 = 0, T1 = Best.Time; for (int k = 0; k < 3; ++k) { double a = (Lo[k] - From[k]) * Inv[k], b = (Hi[k] - From[k]) * Inv[k]; if (a > b) std::swap(a, b); if (a > T0) T0 = a; if (b < T1) T1 = b; } return T0 <= T1 ? T0 : 2.; };
	bool bAny = false; struct { int32 N; double T; } Stack[96]; int Top = 0; Stack[Top++] = { 0, Enter(Nodes[0]) };
	while (Top)
	{
		const auto S = Stack[--Top]; if (S.T > Best.Time) continue;
		const FNode& N = Nodes[S.N];
		if (N.Count) { for (int32 i = N.Left; i < N.Left + N.Count; ++i) if (Take(Piece.empty() ? 0 : Piece[i]) && SweepTri(Tris[i], A, Way, Radius, Best, OneSide(Piece.empty() ? 0 : Piece[i]))) { Best.Face = i; Best.Piece = Piece.empty() ? 0 : Piece[i]; Best.Surface = Surface.empty() ? 0 : Surface[i]; bAny = true; } continue; }
		const double L = Enter(Nodes[N.Left]), R = Enter(Nodes[N.Left + 1]);
		if (L <= R) { if (R <= 1) Stack[Top++] = { N.Left + 1, R }; if (L <= 1) Stack[Top++] = { N.Left, L }; } else { if (L <= 1) Stack[Top++] = { N.Left, L }; if (R <= 1) Stack[Top++] = { N.Left + 1, R }; }
	}
	return bAny;
}
template <class F> void FTriMesh::Near(const FVector& Min, const FVector& Max, F&& Do) const
{
	if (Nodes.empty()) return;
	int32 Stack[96]; int Top = 0; Stack[Top++] = 0;
	while (Top)
	{
		const FNode& N = Nodes[Stack[--Top]]; if (N.Min.X > Max.X || N.Max.X < Min.X || N.Min.Y > Max.Y || N.Max.Y < Min.Y || N.Min.Z > Max.Z || N.Max.Z < Min.Z) continue;
		if (!N.Count) { Stack[Top++] = N.Left + 1; Stack[Top++] = N.Left; continue; }
		for (int32 i = N.Left; i < N.Left + N.Count; ++i) { const FTri& T = Tris[i]; if (FMath::Min3(T.A.X, T.B.X, T.C.X) <= Max.X && FMath::Max3(T.A.X, T.B.X, T.C.X) >= Min.X && FMath::Min3(T.A.Y, T.B.Y, T.C.Y) <= Max.Y && FMath::Max3(T.A.Y, T.B.Y, T.C.Y) >= Min.Y && FMath::Min3(T.A.Z, T.B.Z, T.C.Z) <= Max.Z && FMath::Max3(T.A.Z, T.B.Z, T.C.Z) >= Min.Z && !Do(i)) return; }
	}
}
