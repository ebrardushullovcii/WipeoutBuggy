#include "Physics.h"
#include <algorithm>
#include <cstdlib>
#include <numeric>

static FVector D3(const FVector3f& V) { return FVector(V.X, V.Y, V.Z); }
static FVector3f F3(const FVector& V) { return FVector3f(float(V.X), float(V.Y), float(V.Z)); }

// ---- the tree
void FTriMesh::Build()
{
	Nodes.clear(); const int32 N = int32(Tris.size()); if (!N) return;
	std::vector<int32> Order(N); std::iota(Order.begin(), Order.end(), 0); std::vector<FVector3f> Mid(N), Lo(N), Hi(N);
	for (int32 i = 0; i < N; ++i) { const FTri& T = Tris[i]; Lo[i] = FVector3f(FMath::Min3(T.A.X, T.B.X, T.C.X), FMath::Min3(T.A.Y, T.B.Y, T.C.Y), FMath::Min3(T.A.Z, T.B.Z, T.C.Z)); Hi[i] = FVector3f(FMath::Max3(T.A.X, T.B.X, T.C.X), FMath::Max3(T.A.Y, T.B.Y, T.C.Y), FMath::Max3(T.A.Z, T.B.Z, T.C.Z)); Mid[i] = FVector3f((Lo[i].X + Hi[i].X) / 2, (Lo[i].Y + Hi[i].Y) / 2, (Lo[i].Z + Hi[i].Z) / 2); }
	const auto Axis = [](const FVector3f& V, int k) { return k == 0 ? V.X : k == 1 ? V.Y : V.Z; };
	const auto Grow = [](FVector3f& A, FVector3f& B, const FVector3f& L, const FVector3f& H) { A.X = std::min(A.X, L.X); A.Y = std::min(A.Y, L.Y); A.Z = std::min(A.Z, L.Z); B.X = std::max(B.X, H.X); B.Y = std::max(B.Y, H.Y); B.Z = std::max(B.Z, H.Z); };
	const auto Area = [](const FVector3f& A, const FVector3f& B) { const double x = B.X - A.X, y = B.Y - A.Y, z = B.Z - A.Z; return x < 0 ? 0. : x * y + y * z + z * x; };
	const FVector3f Far(1e30f, 1e30f, 1e30f), Deep(-1e30f, -1e30f, -1e30f);
	Nodes.reserve(size_t(N)); Nodes.push_back({}); struct FJob { int32 Node, From, To; }; std::vector<FJob> Jobs{ { 0, 0, N } };
	while (!Jobs.empty())
	{
		const FJob J = Jobs.back(); Jobs.pop_back(); FVector3f A = Far, B = Deep, CA = Far, CB = Deep;
		for (int32 i = J.From; i < J.To; ++i) { Grow(A, B, Lo[Order[i]], Hi[Order[i]]); Grow(CA, CB, Mid[Order[i]], Mid[Order[i]]); }
		Nodes[J.Node].Min = A; Nodes[J.Node].Max = B; const int32 Count = J.To - J.From;
		int BestAxis = -1, BestBin = 0; double Best = 1e300; constexpr int Bins = 16;
		if (Count > 3) for (int k = 0; k < 3; ++k)
		{
			const float L = Axis(CA, k), Size = Axis(CB, k) - L; if (Size <= 0) continue;
			FVector3f BA[Bins], BB[Bins]; int C[Bins] = {}; for (int b = 0; b < Bins; ++b) { BA[b] = Far; BB[b] = Deep; }
			for (int32 i = J.From; i < J.To; ++i) { const int b = std::min(Bins - 1, int((Axis(Mid[Order[i]], k) - L) / Size * Bins)); ++C[b]; Grow(BA[b], BB[b], Lo[Order[i]], Hi[Order[i]]); }
			double Right[Bins]; int RC[Bins]; FVector3f RA = Far, RB = Deep; int c = 0; for (int b = Bins - 1; b > 0; --b) { Grow(RA, RB, BA[b], BB[b]); c += C[b]; Right[b] = Area(RA, RB); RC[b] = c; }
			FVector3f LA = Far, LB = Deep; c = 0; for (int b = 1; b < Bins; ++b) { Grow(LA, LB, BA[b - 1], BB[b - 1]); c += C[b - 1]; if (!c || !RC[b]) continue; const double Cost = Area(LA, LB) * c + Right[b] * RC[b]; if (Cost < Best) { Best = Cost; BestAxis = k; BestBin = b; } }
		}
		if (BestAxis < 0 || (Count <= 8 && Best >= Area(A, B) * Count)) { Nodes[J.Node].Left = J.From; Nodes[J.Node].Count = Count; continue; }
		const float L = Axis(CA, BestAxis), Size = Axis(CB, BestAxis) - L;
		const int32 Cut = int32(std::partition(Order.begin() + J.From, Order.begin() + J.To, [&](int32 i) { return std::min(Bins - 1, int((Axis(Mid[i], BestAxis) - L) / Size * Bins)) < BestBin; }) - Order.begin());
		const int32 Kid = int32(Nodes.size()); Nodes[J.Node].Left = Kid; Nodes[J.Node].Count = 0; Nodes.push_back({}); Nodes.push_back({}); Jobs.push_back({ Kid, J.From, Cut }); Jobs.push_back({ Kid + 1, Cut, J.To });
	}
	const auto Sort = [&](auto& V) { if (V.empty()) return; auto S = V; for (int32 i = 0; i < N; ++i) S[i] = V[Order[i]]; V.swap(S); }; Sort(Tris); Sort(Piece); Sort(Surface);
}
FBox FTriMesh::Bounds() const { return Nodes.empty() ? FBox(ForceInit) : FBox(D3(Nodes[0].Min), D3(Nodes[0].Max)); }

// ---- single shapes
FVector NearestOnLine(const FVector& A, const FVector& B, const FVector& P) { const FVector D = B - A; const double L = D | D; return L < 1e-12 ? A : A + D * FMath::Clamp(((P - A) | D) / L, 0., 1.); }
FVector NearestOnTri(const FTri& T, const FVector& P)
{
	const FVector A = D3(T.A), B = D3(T.B), C = D3(T.C), AB = B - A, AC = C - A, AP = P - A; const double d1 = AB | AP, d2 = AC | AP; if (d1 <= 0 && d2 <= 0) return A;
	const FVector BP = P - B; const double d3 = AB | BP, d4 = AC | BP; if (d3 >= 0 && d4 <= d3) return B; const double vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return A + AB * (d1 - d3 > 0 ? d1 / (d1 - d3) : 0);
	const FVector CP = P - C; const double d5 = AB | CP, d6 = AC | CP; if (d6 >= 0 && d5 <= d6) return C; const double vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return A + AC * (d2 - d6 > 0 ? d2 / (d2 - d6) : 0);
	const double va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return B + (C - B) * ((d4 - d3) + (d5 - d6) > 0 ? (d4 - d3) / ((d4 - d3) + (d5 - d6)) : 0);
	const double S = va + vb + vc; return S > 0 ? A + AB * (vb / S) + AC * (vc / S) : A;
}
/** A ray against a ball at the line's ends and the tube between them. */
bool SweepCapsule(const FVector& P, const FVector& Q, double R, const FVector& A, const FVector& Way, double Radius, FTouch& Best)
{
	const double Rr = R + Radius; const FVector Near = NearestOnLine(P, Q, A), Off = A - Near; const double D2 = Off | Off;
	if (D2 < Rr * Rr) { const double D = std::sqrt(D2), Deep = Rr - D; if (Best.bInside && Best.Depth >= Deep) return false; Best.Time = 0; Best.bInside = true; Best.Depth = Deep; Best.Center = A; Best.Normal = D > 1e-6 ? Off / D : FVector(0, 0, 1); Best.Point = Near + Best.Normal * R; return true; }
	const FVector E = Q - P, M = A - P; const double EE = E | E, EW = E | Way, EM = E | M, WW = Way | Way; double Hit = 2;
	const auto Ball = [&](const FVector& C) { const FVector O = A - C; const double b = O | Way, c = (O | O) - Rr * Rr, d = b * b - WW * c; if (WW > 0 && d >= 0 && b < 0) { const double t = (-b - std::sqrt(d)) / WW; if (t >= 0 && t < Hit) Hit = t; } };
	if (EE > 1e-12) { const double a = EE * WW - EW * EW, b = EE * (M | Way) - EM * EW, c = EE * ((M | M) - Rr * Rr) - EM * EM, d = b * b - a * c; if (a > 1e-12 && d >= 0) { const double t = (-b - std::sqrt(d)) / a, s = EM + t * EW; if (t >= 0 && s > 0 && s < EE) Hit = t; } Ball(Q); } Ball(P);
	if (Hit > 1 || Hit >= Best.Time) return false;
	Best.Time = Hit; Best.bInside = false; Best.Depth = 0; Best.Center = A + Way * Hit; const FVector On = NearestOnLine(P, Q, Best.Center); Best.Normal = (Best.Center - On).GetSafeNormal(); Best.Point = On + Best.Normal * R; return true;
}
bool SweepTri(const FTri& T, const FVector& A, const FVector& Way, double Radius, FTouch& Best, bool bOneSide)
{
	const FVector P = D3(T.A), Q = D3(T.B), R = D3(T.C); FVector N = (Q - P) ^ (R - P); const double L = N.Size(); if (L < 1e-9) return false; N = N / L;
	// Unreal's rule for a map's triangles: whatever moves the way the face looks comes from behind, and passes. A ball gets a little slack, a ray none.
	if (bOneSide && (Way | N) > (Radius > 0 ? 1e-4 * Way.Size() : 0.)) return false;
	double Dist = (A - P) | N; if (Dist < 0) { N = -N; Dist = -Dist; }
	// Whatever hits exactly the line between two triangles belongs to both. Without this little bit it would belong to neither, and fall through the ground.
	const double Edge = -1e-7 * L * L;
	const auto Inside = [&](const FVector& X) { const FVector n = (Q - P) ^ (R - P); const double u = ((Q - P) ^ (X - P)) | n, v = ((R - Q) ^ (X - Q)) | n, w = ((P - R) ^ (X - R)) | n; return u >= Edge && v >= Edge && w >= Edge; };
	const double Down = Way | N;
	if (Radius <= 0) { if (Down >= 0) return false; const double t = Dist / -Down; if (t > 1 || t >= Best.Time) return false; const FVector X = A + Way * t; if (!Inside(X)) return false; Best.Time = t; Best.Center = Best.Point = X; Best.Normal = N; Best.bInside = false; return true; }
	if (Dist < Radius)
	{
		const FVector Near = NearestOnTri(T, A), Off = A - Near; const double D2 = Off | Off;
		if (D2 < Radius * Radius) { const double D = std::sqrt(D2), Deep = Radius - D; if (Best.bInside && Best.Depth >= Deep) return false; Best.Time = 0; Best.bInside = true; Best.Depth = Deep; Best.Center = A; Best.Point = Near; Best.Normal = D > 1e-6 ? Off / D : N; return true; }
	}
	else { if (Down >= 0) return false; const double t = (Dist - Radius) / -Down; if (t >= Best.Time || t > 1) return false; const FVector X = A + Way * t - N * Radius; if (Inside(X)) { Best.Time = t; Best.bInside = false; Best.Depth = 0; Best.Center = A + Way * t; Best.Point = X; Best.Normal = N; return true; } }
	bool b = SweepCapsule(P, Q, 0, A, Way, Radius, Best); b |= SweepCapsule(Q, R, 0, A, Way, Radius, Best); b |= SweepCapsule(R, P, 0, A, Way, Radius, Best); return b;
}
bool BoxMeetsTri(const FVector& Center, const FQuat& R, const FVector& H, const FTri& T)
{
	const FVector V[3] = { R.UnrotateVector(D3(T.A) - Center), R.UnrotateVector(D3(T.B) - Center), R.UnrotateVector(D3(T.C) - Center) }, E[3] = { V[1] - V[0], V[2] - V[1], V[0] - V[2] };
	const auto Apart = [&](const FVector& X) { const double a = V[0] | X, b = V[1] | X, c = V[2] | X, r = H.X * std::abs(X.X) + H.Y * std::abs(X.Y) + H.Z * std::abs(X.Z); return std::min({ a, b, c }) > r || std::max({ a, b, c }) < -r; };
	const FVector Ax[3] = { FVector(1, 0, 0), FVector(0, 1, 0), FVector(0, 0, 1) }; for (const FVector& X : Ax) { if (Apart(X)) return false; for (const FVector& Y : E) if (Apart(X ^ Y)) return false; } return !Apart(E[0] ^ E[1]);
}

// ---- a thing's shape
void FSolid::AddBox(const FVector& C, const FVector& H, const FQuat& R)
{
	Boxes.push_back({ C, H, R }); if (!Mesh) Mesh = std::make_shared<FTriMesh>(); FVector V[8]; for (int i = 0; i < 8; ++i) V[i] = C + R.RotateVector(FVector(i & 1 ? H.X : -H.X, i & 2 ? H.Y : -H.Y, i & 4 ? H.Z : -H.Z));
	static const int F[6][4] = { { 0, 2, 3, 1 }, { 4, 5, 7, 6 }, { 0, 1, 5, 4 }, { 2, 6, 7, 3 }, { 0, 4, 6, 2 }, { 1, 3, 7, 5 } }; for (const auto& Q : F) { Mesh->Tris.push_back({ F3(V[Q[0]]), F3(V[Q[1]]), F3(V[Q[2]]) }); Mesh->Tris.push_back({ F3(V[Q[0]]), F3(V[Q[2]]), F3(V[Q[3]]) }); }
}
void FSolid::AddCapsule(const FVector& A, const FVector& B, double R) { Capsules.push_back({ A, B, R }); }
/** The skin around a few points: every plane through three of them that has all others on one side. */
void FSolid::AddHull(const TArray<FVector>& P)
{
	if (!Mesh) Mesh = std::make_shared<FTriMesh>(); const int N = P.Num(); std::vector<std::pair<FVector, double>> Done;
	for (int a = 0; a < N; ++a) for (int b = a + 1; b < N; ++b) for (int c = b + 1; c < N; ++c)
	{
		FVector X = (P[b] - P[a]) ^ (P[c] - P[a]); const double L = X.Size(); if (L < 1e-3) continue; X = X / L; double Lo = 0, Hi = 0; for (int i = 0; i < N; ++i) { const double d = (P[i] - P[a]) | X; Lo = std::min(Lo, d); Hi = std::max(Hi, d); }
		if (Lo < -0.05 && Hi > 0.05) continue; if (Hi > 0.05) X = -X; const double At = P[a] | X; if (std::any_of(Done.begin(), Done.end(), [&](const auto& D) { return (D.first | X) > 0.9999 && std::abs(D.second - At) < 0.2; })) continue; Done.push_back({ X, At });
		std::vector<int> On; FVector Mid; for (int i = 0; i < N; ++i) if (std::abs((P[i] | X) - At) < 0.1) { On.push_back(i); Mid += P[i]; } Mid = Mid / double(On.size()); const FVector U = (P[On[0]] - Mid).GetSafeNormal(), V = X ^ U; std::sort(On.begin(), On.end(), [&](int i, int j) { return std::atan2((P[i] - Mid) | V, (P[i] - Mid) | U) < std::atan2((P[j] - Mid) | V, (P[j] - Mid) | U); });
		for (size_t i = 2; i < On.size(); ++i) Mesh->Tris.push_back({ F3(P[On[0]]), F3(P[On[i - 1]]), F3(P[On[i]]) });
	}
}
void FSolid::Finish() { if (Mesh) { if (Mesh->Nodes.empty()) Mesh->Build(); Local += Mesh->Bounds(); } for (const auto& C : Capsules) { Local += FBox(FVector(std::min(C.A.X, C.B.X) - C.R, std::min(C.A.Y, C.B.Y) - C.R, std::min(C.A.Z, C.B.Z) - C.R), FVector(std::max(C.A.X, C.B.X) + C.R, std::max(C.A.Y, C.B.Y) + C.R, std::max(C.A.Z, C.B.Z) + C.R)); } Reach = std::max(Local.Min.GetAbsMax(), Local.Max.GetAbsMax()) * 1.7321; }
// Questions are turned into the thing's own space. Its size is already in the shape, so only place and turn are left.
bool FSolid::Sweep(const FTransform& At, const FVector& A, const FVector& B, double Radius, FTouch& Best) const
{
	const FVector a = At.R.UnrotateVector(A - At.T), w = At.R.UnrotateVector(B - A); FTouch T = Best; bool b = Mesh && Mesh->Sweep(a, a + w, Radius, T, [](int) { return true; }); for (const auto& C : Capsules) b |= SweepCapsule(C.A, C.B, C.R, a, w, Radius, T);
	if (!b) return false; T.Center = At.T + At.R.RotateVector(T.Center); T.Point = At.T + At.R.RotateVector(T.Point); T.Normal = At.R.RotateVector(T.Normal); Best = T; return true;
}
bool FSolid::Meets(const FTransform& At, const FVector& Pw, const FQuat& Rw, const FVector& Half, bool bBall) const
{
	const FVector P = At.R.UnrotateVector(Pw - At.T); const FQuat R = At.R.Inverse() * Rw; const double Reach = bBall ? Half.X : Half.Size(); bool bHit = false;
	if (Mesh) Mesh->Near(P - FVector(Reach), P + FVector(Reach), [&](int32 i) { bHit = bBall ? FVector::DistSquared(NearestOnTri(Mesh->Tris[i], P), P) < Half.X * Half.X : BoxMeetsTri(P, R, Half, Mesh->Tris[i]); return !bHit; });
	if (bHit) return true; for (const auto& B : Boxes) { const FVector D = B.R.UnrotateVector(P - B.Center); if (std::abs(D.X) <= B.Half.X && std::abs(D.Y) <= B.Half.Y && std::abs(D.Z) <= B.Half.Z) return true; }
	for (const auto& C : Capsules) { if (bBall) { if (FVector::DistSquared(NearestOnLine(C.A, C.B, P), P) < FMath::Square(C.R + Half.X)) return true; continue; } FVector X = NearestOnLine(C.A, C.B, P); for (int k = 0; k < 4; ++k) { const FVector L = R.UnrotateVector(X - P), Q(FMath::Clamp(L.X, -Half.X, Half.X), FMath::Clamp(L.Y, -Half.Y, Half.Y), FMath::Clamp(L.Z, -Half.Z, Half.Z)), W = P + R.RotateVector(Q); X = NearestOnLine(C.A, C.B, W); if (FVector::DistSquared(X, W) < C.R * C.R) return true; } }
	return false;
}

// ---- the car's body
FVector FRigid::InvI(const FVector& T) const { const FVector L = R.UnrotateVector(T); return R.RotateVector(FVector(InvRow[0] | L, InvRow[1] | L, InvRow[2] | L)); }
void FRigid::SetInertia(const double (&T)[3][3])
{
	const FVector A(T[0][0], T[0][1], T[0][2]), B(T[1][0], T[1][1], T[1][2]), C(T[2][0], T[2][1], T[2][2]); const double Det = A | (B ^ C); if (!(Det > 0)) return;
	InvRow[0] = (B ^ C) / Det; InvRow[1] = (C ^ A) / Det; InvRow[2] = (A ^ B) / Det; I = FVector(A.X, B.Y, C.Z);
}
void FRigid::Forces(double Dt)
{
	V += Force / M * Dt; if (bGravity) V.Z -= 981 * Dt; W += InvI(Torque) * Dt; Force = Torque = FVector(); V *= std::max(0., 1 - Linear * Dt); W *= std::max(0., 1 - Angular * Dt); const double S = W.Size(); if (S > MaxSpin) W *= MaxSpin / S;
}
/** Pushes and rubs at every touching point, a few times round, until none of them moves into anything any more. */
void FRigid::Solve(std::vector<FContact>& L, double Dt)
{
	// Two bodies share what happens between them, each by its own weight.
	const auto Gives = [](const FRigid& B, const FVector& P, const FVector& n) { const FVector r = P - B.Center(); return 1 / B.M + ((B.InvI(r ^ n) ^ r) | n); };
	const auto Mass = [&](const FContact& K, const FVector& n) { return 1 / (Gives(*this, K.Point, n) + (K.Mate ? Gives(*K.Mate, K.Point, n) : 0)); };
	const auto Speed = [&](const FContact& K) { return K.Mate ? At(K.Point) - K.Mate->At(K.Point) : At(K.Point); };
	const auto Push = [&](const FContact& K, const FVector& J) { Impulse(J, K.Point); if (K.Mate) K.Mate->Impulse(-J, K.Point); };
	for (FContact& K : L) { const double Vn = Speed(K) | K.Normal; K.Want = K.Gap > 0 ? -K.Gap / Dt : 0; if (Vn < -200 && Vn * Dt + K.Gap < 0) K.Want = std::max(K.Want, -Vn * Bounce); }
	for (int Round = 0; Round < 8; ++Round) for (FContact& K : L)
	{
		const double Vn = Speed(K) | K.Normal, Was = K.Push; K.Push = std::max(0., Was + (K.Want - Vn) * Mass(K, K.Normal)); if (K.Push != Was) Push(K, K.Normal * (K.Push - Was));
		if (K.Push <= 0) continue; FVector S = Speed(K); S -= K.Normal * (S | K.Normal); const double Sp = S.Size(); if (Sp < 1e-3) continue; const FVector t = S / Sp; const double Old = K.Slide1; K.Slide1 = std::min(Friction * K.Push, Old + Sp * Mass(K, t)); Push(K, t * (Old - K.Slide1));
	}
	// Whatever is already inside something is lifted out, without giving it speed. Out of another body, each goes half the way.
	FVector Out; for (int Round = 0; Round < 4; ++Round) for (const FContact& K : L) { const double Left = -K.Gap * (K.Mate ? 0.5 : 1) - (Out | K.Normal) - 0.5; if (Left > 0) Out += K.Normal * Left * 0.5; } const double S = Out.Size(), Most = 1000 * Dt; if (S > Most) Out *= Most / S; X += Out;
}
void FRigid::Move(double Dt) { const FVector C = Center() + V * Dt; const double S = W.Size(); if (S > 1e-9) { R = FQuat(W / S, S * Dt) * R; R.Normalize(); } X = C - R.RotateVector(Com); }
/** Share is how far the time that is left over has already gone towards the next step. */
void FRigid::Look(double Share)
{
	// A separate save test samples the actual physics step on both drives. This isolates
	// lost game state from the two previous frames that only the renderer knows.
	static const char* Sync = std::getenv("HARNESS_SYNC_PHYSICS");
	static const bool AtStep = Sync && *Sync == '1';
	if (Past.empty() || AtStep) { Seen = { X, V, W, R }; return; }
	const FPast& A = Past.front(), & B = Past[std::min<size_t>(1, Past.size() - 1)]; Seen.X = A.X + (B.X - A.X) * Share; Seen.V = A.V + (B.V - A.V) * Share; Seen.W = A.W + (B.W - A.W) * Share; Seen.R = Share > 0 ? FQuat::Slerp(A.R, B.R, Share) : A.R;
}
