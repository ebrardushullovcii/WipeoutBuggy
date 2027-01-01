#if WITH_EDITOR
#include "PhoneCrowd.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"

int32 FPhoneCrowd::Lighten(FMeshDescription& Mesh, int32 Goal)
{
	FStaticMeshAttributes Has(Mesh);
	const auto Places = Has.GetVertexPositions();
	const auto Normals = Has.GetVertexInstanceNormals();
	const auto UVs = Has.GetVertexInstanceUVs();
	const int32 Sets = UVs.GetNumChannels();

	struct FPoint { FVector3d At; FVector3f Normal = FVector3f::ZeroVector; FVertexInstanceID From; double Q[10] = {}, Area = 0.; int32 Part = 0, Bone = 0; bool bGone = false; TArray<FVertexInstanceID> All; };
	struct FFace { int32 P[3]; FVertexInstanceID Was[3]; FPolygonGroupID Group; int32 Chart = 0; bool bGone = false; };
	TArray<FPoint> Points;
	TArray<FFace> Faces;

	// Points that lie on each other are one, whatever their picture says.
	TMap<FIntVector, int32> At;
	TMap<FVertexInstanceID, int32> PointOf;
	for (const FTriangleID T : Mesh.Triangles().GetElementIDs())
	{
		FFace F;
		const auto Corners = Mesh.GetTriangleVertexInstances(T);
		for (int32 k = 0; k < 3; ++k)
		{
			const FVector3f V = Places[Mesh.GetVertexInstanceVertex(Corners[k])];
			const FIntVector Key(FMath::RoundToInt(V.X * 50.f), FMath::RoundToInt(V.Y * 50.f), FMath::RoundToInt(V.Z * 50.f));
			int32* Found = At.Find(Key);
			if (!Found)
			{
				Found = &At.Add(Key, Points.Num());
				FPoint& New = Points.AddDefaulted_GetRef();
				New.At = FVector3d(V); New.From = Corners[k];
				New.Bone = Sets > 1 ? FMath::RoundToInt(UVs.Get(Corners[k], 1).X) : 0;
			}
			F.P[k] = *Found; F.Was[k] = Corners[k];
			PointOf.Add(Corners[k], *Found);
			Points[*Found].All.AddUnique(Corners[k]);
			Points[*Found].Normal += Normals[Corners[k]];
		}
		F.Group = Mesh.GetTrianglePolygonGroup(T);
		if (F.P[0] != F.P[1] && F.P[1] != F.P[2] && F.P[2] != F.P[0]) Faces.Add(F);
	}
	const int32 Before = Faces.Num();

	// Which parts of the painted picture hang together
	TArray<int32> Up;
	for (int32 i = 0; i < Faces.Num(); ++i) Up.Add(i);
	const auto Root = [&Up](int32 i) { while (Up[i] != i) i = Up[i] = Up[Up[i]]; return i; };
	TMap<TTuple<int32, int32, int32>, int32> Seen;
	for (int32 i = 0; i < Faces.Num(); ++i) for (int32 k = 0; k < 3; ++k)
	{
		const FVector2f UV = UVs.Get(Faces[i].Was[k], 0);
		const auto Key = MakeTuple(Faces[i].P[k], FMath::RoundToInt(UV.X * 4096.f), FMath::RoundToInt(UV.Y * 4096.f));
		if (const int32* Other = Seen.Find(Key)) Up[Root(i)] = Root(*Other); else Seen.Add(Key, i);
	}
	TMap<FVertexInstanceID, int32> ChartOf;
	for (int32 i = 0; i < Faces.Num(); ++i) { Faces[i].Chart = Root(i); for (const FVertexInstanceID V : Faces[i].Was) ChartOf.Add(V, Faces[i].Chart); }

	// How far a point would be from the surfaces it belonged to (Garland and Heckbert)
	const auto Plane = [](FPoint& P, const FVector3d& N, double D, double W)
	{
		const double V[4] = { N.X, N.Y, N.Z, D };
		for (int32 a = 0, i = 0; a < 4; ++a) for (int32 b = a; b < 4; ++b) P.Q[i++] += W * V[a] * V[b];
	};
	const auto Error = [](const FPoint& A, const FPoint& B, const FVector3d& X)
	{
		double Q[10]; for (int32 i = 0; i < 10; ++i) Q[i] = A.Q[i] + B.Q[i];
		return Q[0] * X.X * X.X + 2 * Q[1] * X.X * X.Y + 2 * Q[2] * X.X * X.Z + 2 * Q[3] * X.X + Q[4] * X.Y * X.Y + 2 * Q[5] * X.Y * X.Z + 2 * Q[6] * X.Y + Q[7] * X.Z * X.Z + 2 * Q[8] * X.Z + Q[9];
	};
	TMap<uint64, int32> Edges;
	const auto EdgeKey = [](int32 A, int32 B) { return (uint64(FMath::Min(A, B)) << 32) | uint32(FMath::Max(A, B)); };
	const auto Across = [&Points](const FFace& F) { return (Points[F.P[1]].At - Points[F.P[0]].At) ^ (Points[F.P[2]].At - Points[F.P[0]].At); };
	for (const FFace& F : Faces) for (int32 k = 0; k < 3; ++k) ++Edges.FindOrAdd(EdgeKey(F.P[k], F.P[(k + 1) % 3]));
	for (const FFace& F : Faces)
	{
		const FVector3d C = Across(F), N = C.GetSafeNormal();
		const double Area = C.Length() * .5;
		for (const int32 P : F.P) { Plane(Points[P], N, -(N | Points[P].At), Area); Points[P].Area += Area; }
		for (int32 k = 0; k < 3; ++k) if (Edges[EdgeKey(F.P[k], F.P[(k + 1) % 3])] == 1)
		{
			FPoint& A = Points[F.P[k]]; FPoint& B = Points[F.P[(k + 1) % 3]];
			const FVector3d Along = B.At - A.At, Side = (Along ^ N).GetSafeNormal();
			for (FPoint* P : { &A, &B }) Plane(*P, Side, -(Side | A.At), Along.SizeSquared() * .5);
		}
	}

	// Fingers, straps and teeth are parts of their own. None of them may disappear, unless it's tiny.
	TArray<int32> Same;
	for (int32 i = 0; i < Points.Num(); ++i) Same.Add(i);
	const auto PartOf = [&Same](int32 i) { while (Same[i] != i) i = Same[i] = Same[Same[i]]; return i; };
	for (const FFace& F : Faces) { Same[PartOf(F.P[1])] = PartOf(F.P[0]); Same[PartOf(F.P[2])] = PartOf(F.P[0]); }
	for (int32 i = 0; i < Points.Num(); ++i) Points[i].Part = PartOf(i);
	TArray<double> PartArea; PartArea.SetNumZeroed(Points.Num());
	TArray<int32> PartFaces, Least; PartFaces.SetNumZeroed(Points.Num()); Least.SetNumZeroed(Points.Num());
	double All = 0.;
	for (const FFace& F : Faces) { const double A = Across(F).Length() * .5; All += A; PartArea[Points[F.P[0]].Part] += A; ++PartFaces[Points[F.P[0]].Part]; }
	for (int32 i = 0; i < Points.Num(); ++i) Least[i] = FMath::Min(PartFaces[i], PartArea[i] > All * .01 ? 8 : PartArea[i] > All * .002 ? 4 : 0);

	// Every way to drop a point onto its neighbour, the one that changes the least first
	TArray<TArray<int32>> FacesOf;
	FacesOf.SetNum(Points.Num());
	for (int32 i = 0; i < Faces.Num(); ++i) for (const int32 P : Faces[i].P) FacesOf[P].Add(i);
	struct FStep { double Cost; int32 From, To, FromAge, ToAge; bool operator<(const FStep& O) const { return Cost < O.Cost; } };
	TArray<FStep> Steps;
	TArray<int32> Age;
	Age.SetNumZeroed(Points.Num());
	const auto Offer = [&](int32 From, int32 To)
	{
		const FPoint& A = Points[From]; const FPoint& B = Points[To];
		// By the root of the surface, or thin things such as arms would go first
		Steps.HeapPush({ (Error(A, B, B.At) / FMath::Sqrt(FMath::Max(A.Area + B.Area, 1e-6)) + 1e-3 * (A.At - B.At).SizeSquared()) * (A.Bone == B.Bone ? 1. : 1.5), From, To, Age[From], Age[To] });
	};
	int32 Left = Faces.Num();
	// The second time around a triangle may turn over, if nothing else is left to do.
	for (int32 Try = 0; Try < 2 && Left > Goal; ++Try)
	{
		Steps.Reset();
		for (const FFace& F : Faces) if (!F.bGone) for (int32 k = 0; k < 3; ++k) { Offer(F.P[k], F.P[(k + 1) % 3]); Offer(F.P[(k + 1) % 3], F.P[k]); }
		while (Left > Goal && !Steps.IsEmpty())
		{
			FStep S;
			Steps.HeapPop(S, EAllowShrinking::No);
			if (Points[S.From].bGone || Points[S.To].bGone || Age[S.From] != S.FromAge || Age[S.To] != S.ToAge) continue;
			int32 Goes = 0;
			for (const int32 i : FacesOf[S.From]) { const FFace& F = Faces[i]; Goes += !F.bGone && (F.P[0] == S.To || F.P[1] == S.To || F.P[2] == S.To); }
			if (PartFaces[Points[S.From].Part] - Goes < Least[Points[S.From].Part]) continue;
			bool bFlips = false;
			if (!Try) for (const int32 i : FacesOf[S.From])
			{
				const FFace& O = Faces[i];
				if (O.bGone || O.P[0] == S.To || O.P[1] == S.To || O.P[2] == S.To) continue;
				FFace New = O;
				for (int32& P : New.P) if (P == S.From) P = S.To;
				const FVector3d Was = Across(O), Is = Across(New);
				if ((Was | Is) < .15 * Was.Length() * Is.Length()) { bFlips = true; break; }
			}
			if (bFlips) continue;
			for (int32 i = 0; i < 10; ++i) Points[S.To].Q[i] += Points[S.From].Q[i];
			Points[S.To].Area += Points[S.From].Area;
			Points[S.From].bGone = true;
			++Age[S.To];
			for (const int32 i : FacesOf[S.From])
			{
				FFace& F = Faces[i];
				if (F.bGone) continue;
				for (int32& P : F.P) if (P == S.From) P = S.To;
				if (F.P[0] == F.P[1] || F.P[1] == F.P[2] || F.P[2] == F.P[0]) { F.bGone = true; --Left; --PartFaces[Points[S.To].Part]; }
				else FacesOf[S.To].Add(i);
			}
			FacesOf[S.To].RemoveAll([&Faces](int32 i) { return Faces[i].bGone; });
			TSet<int32> Near;
			for (const int32 i : FacesOf[S.To]) for (const int32 P : Faces[i].P) if (P != S.To) Near.Add(P);
			for (const int32 P : Near) { Offer(S.To, P); Offer(P, S.To); }
		}
	}

	// Write it down anew, with everything the kept points knew.
	FMeshDescription Out;
	FStaticMeshAttributes New(Out);
	New.Register();
	auto OutUVs = New.GetVertexInstanceUVs();
	OutUVs.SetNumChannels(Sets);
	TMap<FPolygonGroupID, FPolygonGroupID> Groups;
	for (const FPolygonGroupID G : Mesh.PolygonGroups().GetElementIDs())
	{
		const FPolygonGroupID N = Out.CreatePolygonGroup();
		New.GetPolygonGroupMaterialSlotNames()[N] = Has.GetPolygonGroupMaterialSlotNames()[G];
		Groups.Add(G, N);
	}
	TMap<int32, FVertexID> Made;
	for (const FFace& F : Faces)
	{
		if (F.bGone) continue;
		// The painted picture stays where all three points still know a place in this part of it. Elsewhere the triangle gets the one color it had in its middle.
		FVector2f UV[3], Middle = FVector2f::ZeroVector;
		bool bWhole = true;
		for (int32 k = 0; k < 3; ++k)
		{
			Middle += UVs.Get(F.Was[k], 0) / 3.f;
			const FVertexInstanceID* Same = Points[F.P[k]].All.FindByPredicate([&](FVertexInstanceID V) { return ChartOf.FindRef(V) == F.Chart; });
			if (Same) UV[k] = UVs.Get(*Same, 0); else bWhole = false;
		}
		TArray<FVertexInstanceID, TInlineAllocator<3>> Corners;
		for (int32 k = 0; k < 3; ++k)
		{
			const FPoint& P = Points[F.P[k]];
			FVertexID* V = Made.Find(F.P[k]);
			if (!V) { V = &Made.Add(F.P[k], Out.CreateVertex()); New.GetVertexPositions()[*V] = FVector3f(P.At); }
			const FVertexInstanceID I = Out.CreateVertexInstance(*V);
			New.GetVertexInstanceNormals()[I] = P.Normal.GetSafeNormal();
			New.GetVertexInstanceColors()[I] = FVector4f(1, 1, 1, 1);
			OutUVs.Set(I, 0, bWhole ? UV[k] : Middle);
			for (int32 s = 1; s < Sets; ++s) OutUVs.Set(I, s, UVs.Get(P.From, s));
			Corners.Add(I);
		}
		Out.CreateTriangle(Groups[F.Group], Corners);
	}
	Mesh = MoveTemp(Out);
	return Left < Before ? Left : Before;
}
#endif
