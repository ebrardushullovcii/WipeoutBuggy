#if WITH_EDITOR
#include "PhoneCrowd.h"
#include "MeshDescription.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "StaticMeshAttributes.h"

int32 FPhoneCrowd::Wanted(const FString& Name, int32 Has)
{
	if (!Name.EndsWith(TEXT("_3"))) return 0;
	int32 Most = 80;
	FParse::Value(FCommandLine::Get(), TEXT("PhoneCrowd="), Most);
	if (Most <= 0) return 0;
	// What they wear or carry has fewer from the start.
	const bool bThing = Name.StartsWith(TEXT("Gear")) || Name.Contains(TEXT("_Goods")) || Name.Contains(TEXT("_Stuff")) || Name.Contains(TEXT("_Wears")) || Name.Contains(TEXT("_Holds")) || Name.Contains(TEXT("_Sack"));
	const int32 Want = bThing ? Most / 2 : Most;
	return Has > Want * 5 / 4 ? Want : 0;
}

int32 FPhoneCrowd::Lighten(FMeshDescription& Mesh, int32 Goal)
{
	FStaticMeshAttributes Has(Mesh);
	const auto Places = Has.GetVertexPositions();
	const auto Normals = Has.GetVertexInstanceNormals();
	const auto UVs = Has.GetVertexInstanceUVs();
	const int32 Sets = UVs.GetNumChannels();

	struct FPoint { FVector3d At; FVector3f Normal = FVector3f::ZeroVector; FVertexInstanceID From; double Q[10] = {}; int32 Bone = 0; bool bGone = false; TArray<FVertexInstanceID> All; };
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
		for (const int32 P : F.P) Plane(Points[P], N, -(N | Points[P].At), Area);
		for (int32 k = 0; k < 3; ++k) if (Edges[EdgeKey(F.P[k], F.P[(k + 1) % 3])] == 1)
		{
			FPoint& A = Points[F.P[k]]; FPoint& B = Points[F.P[(k + 1) % 3]];
			const FVector3d Along = B.At - A.At, Side = (Along ^ N).GetSafeNormal();
			for (FPoint* P : { &A, &B }) Plane(*P, Side, -(Side | A.At), Along.SizeSquared() * .5);
		}
	}

	int32 Left = Faces.Num();
	while (Left > Goal)
	{
		// Few enough points to simply look at all of them every time.
		int32 BestFrom = INDEX_NONE, BestTo = INDEX_NONE;
		double Best = MAX_dbl;
		for (int32 Try = 0; Try < 2 && BestFrom == INDEX_NONE; ++Try)
			for (const FFace& F : Faces) if (!F.bGone) for (int32 k = 0; k < 3; ++k) for (int32 Way = 0; Way < 2; ++Way)
			{
				const int32 From = F.P[Way ? k : (k + 1) % 3], To = F.P[Way ? (k + 1) % 3 : k];
				const FPoint& A = Points[From]; const FPoint& B = Points[To];
				const double Cost = (Error(A, B, B.At) + 1e-3 * (A.At - B.At).SizeSquared()) * (A.Bone == B.Bone ? 1. : 1.5) + 1e-9;
				if (Cost >= Best) continue;
				bool bFlips = false;
				if (!Try) for (const FFace& O : Faces)
				{
					if (O.bGone || (O.P[0] != From && O.P[1] != From && O.P[2] != From) || O.P[0] == To || O.P[1] == To || O.P[2] == To) continue;
					FFace New = O;
					for (int32& P : New.P) if (P == From) P = To;
					const FVector3d Was = Across(O), Is = Across(New);
					if ((Was | Is) < .15 * Was.Length() * Is.Length()) { bFlips = true; break; }
				}
				if (!bFlips) { Best = Cost; BestFrom = From; BestTo = To; }
			}
		if (BestFrom == INDEX_NONE) break;
		for (int32 i = 0; i < 10; ++i) Points[BestTo].Q[i] += Points[BestFrom].Q[i];
		Points[BestFrom].bGone = true;
		for (FFace& F : Faces)
		{
			if (F.bGone) continue;
			for (int32& P : F.P) if (P == BestFrom) P = BestTo;
			if (F.P[0] == F.P[1] || F.P[1] == F.P[2] || F.P[2] == F.P[0]) { F.bGone = true; --Left; }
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
