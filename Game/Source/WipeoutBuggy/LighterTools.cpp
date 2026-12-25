#include "LighterTools.h"

#if WITH_EDITOR
#include "Engine/StaticMesh.h"
#include "MeshDescription.h"
#include "Misc/ScopeExit.h"
#include "StaticMeshAttributes.h"

namespace
{
	/** A version has to save at least this share of the one before, or it isn't worth its memory. */
	constexpr float Worth = .25f;
	/** A model with fewer than this draws as fast as it gets, and falls apart. */
	constexpr int32 Few = 60;

	/** Where on a triangle the point closest to P is, as the shares of its three corners. */
	FVector3f Closest(const FVector3f& P, const FVector3f& A, const FVector3f& B, const FVector3f& C)
	{
		const FVector3f AB = B - A, AC = C - A, AP = P - A, BP = P - B, CP = P - C;
		const float D1 = AB | AP, D2 = AC | AP, D3 = AB | BP, D4 = AC | BP, D5 = AB | CP, D6 = AC | CP;
		if (D1 <= 0 && D2 <= 0) return { 1, 0, 0 };
		if (D3 >= 0 && D4 <= D3) return { 0, 1, 0 };
		const float VC = D1 * D4 - D3 * D2;
		if (VC <= 0 && D1 >= 0 && D3 <= 0) { const float T = D1 / FMath::Max(D1 - D3, 1e-12f); return { 1 - T, T, 0 }; }
		if (D6 >= 0 && D5 <= D6) return { 0, 0, 1 };
		const float VB = D5 * D2 - D1 * D6;
		if (VB <= 0 && D2 >= 0 && D6 <= 0) { const float T = D2 / FMath::Max(D2 - D6, 1e-12f); return { 1 - T, 0, T }; }
		const float VA = D3 * D6 - D5 * D4;
		if (VA <= 0 && D4 - D3 >= 0 && D5 - D6 >= 0) { const float T = (D4 - D3) / FMath::Max(D4 - D3 + D5 - D6, 1e-12f); return { 0, 1 - T, T }; }
		const float Sum = FMath::Max(VA + VB + VC, 1e-20f);
		return { VA / Sum, VB / Sum, VC / Sum };
	}

	/**
	 * Takes points out of a model one by one, always the one that changes least. A point moves onto a neighbour, so nothing new is ever made up.
	 * Every point of the full model stays behind as a mark on the triangle that covers it now, and knows how far that is from where it was. That is measured anew with every step, so small changes can't add up unseen.
	 */
	struct FThinner
	{
		/** One point in space that moves with certain bones. Parts that touch but move apart are two. */
		struct FPoint { FVector3f At; FVector2f AB, W, C; TArray<int32> Tris; float Edge = 0; int32 Turn = 0; bool bGone = false; };
		/** A point as one triangle paints and lights it. */
		struct FCorner { int32 Point; FVector2f Paint; FVector3f Out; FVertexInstanceID Was; };
		struct FTri { FIntVector3 C; int32 Group; TArray<int32> Marks; bool bGone = false; };
		/** Stretch: how many cm of the model one length of its picture covers here. */
		struct FMark { int32 Corner; float Stretch; };
		struct FStep { float Cost; int32 From, To, Turn; bool operator<(const FStep& O) const { return Cost < O.Cost; } };

		TArray<FPoint> Points;
		/** Only grows. What Cost adds to try something is taken off again. */
		mutable TArray<FCorner> Corners;
		TArray<FTri> Tris;
		TArray<FMark> Marks;
		TArray<FStep> Heap;
		int32 Left = 0;

		int32 PointOf(int32 Corner) const { return Corners[Corner].Point; }
		const FVector3f& At(int32 Corner) const { return Points[PointOf(Corner)].At; }
		int32 SideOf(const FTri& T, int32 Point) const { for (int32 k = 0; k < 3; ++k) if (PointOf(T.C[k]) == Point) return k; return INDEX_NONE; }
		FVector3f Facing(const FIntVector3& C) const { return (At(C[1]) - At(C[0])) ^ (At(C[2]) - At(C[0])); }

		bool Read(const FMeshDescription& Mesh)
		{
			const FStaticMeshConstAttributes Attr(Mesh);
			const auto Where = Attr.GetVertexPositions();
			const auto Out = Attr.GetVertexInstanceNormals();
			const auto Maps = Attr.GetVertexInstanceUVs();
			const int32 Num = Maps.GetNumChannels();
			struct FKey { FVector3f P; FVector2f A, B, C; bool operator==(const FKey& O) const { return P == O.P && A == O.A && B == O.B && C == O.C; } };
			struct FCornerKey { int32 Point; FVector2f Paint; FIntVector3 Out; bool operator==(const FCornerKey& O) const { return Point == O.Point && Paint == O.Paint && Out == O.Out; } };
			TMultiMap<uint32, int32> KnownPoints, KnownCorners;
			const auto CornerOf = [&](FVertexInstanceID V)
			{
				const auto Map = [&](int32 k) { return k < Num ? Maps.Get(V, k) : FVector2f::ZeroVector; };
				const FKey Key{ Where[Mesh.GetVertexInstanceVertex(V)], Map(1), Map(2), Map(3) };
				const uint32 Hash = HashCombine(HashCombine(GetTypeHash(Key.P), GetTypeHash(Key.A)), HashCombine(GetTypeHash(Key.B), GetTypeHash(Key.C)));
				int32 Point = INDEX_NONE;
				for (auto It = KnownPoints.CreateConstKeyIterator(Hash); It && Point == INDEX_NONE; ++It) { const FPoint& P = Points[It.Value()]; if (FKey{ P.At, P.AB, P.W, P.C } == Key) Point = It.Value(); }
				if (Point == INDEX_NONE) { Point = Points.Add({ Key.P, Key.A, Key.B, Key.C }); KnownPoints.Add(Hash, Point); }
				const FVector2f Paint = Map(0); const FVector3f N = Out[V].GetSafeNormal();
				const uint32 Again = HashCombine(GetTypeHash(Point), GetTypeHash(Paint));
				for (auto It = KnownCorners.CreateConstKeyIterator(Again); It; ++It) { const FCorner& C = Corners[It.Value()]; if (C.Point == Point && C.Paint == Paint && (C.Out | N) > .9995f) return It.Value(); }
				const int32 New = Corners.Add({ Point, Paint, N, V });
				KnownCorners.Add(Again, New);
				return New;
			};
			for (const FTriangleID Id : Mesh.Triangles().GetElementIDs())
			{
				FTri T;
				for (int32 k = 0; k < 3; ++k) T.C[k] = CornerOf(Mesh.GetTriangleVertexInstance(Id, k));
				if (PointOf(T.C[0]) == PointOf(T.C[1]) || PointOf(T.C[1]) == PointOf(T.C[2]) || PointOf(T.C[0]) == PointOf(T.C[2])) continue;
				T.Group = Mesh.GetTrianglePolygonGroup(Id).GetValue();
				const int32 Index = Tris.Add(MoveTemp(T));
				for (int32 k = 0; k < 3; ++k) Points[PointOf(Tris[Index].C[k])].Tris.Add(Index);
			}
			Left = Tris.Num();
			TSet<int32> Marked;
			for (FTri& T : Tris)
			{
				const FVector2f E = Corners[T.C[1]].Paint - Corners[T.C[0]].Paint, F = Corners[T.C[2]].Paint - Corners[T.C[0]].Paint;
				const float Flat = FMath::Abs(E.X * F.Y - E.Y * F.X), Size = Facing(T.C).Size();
				const float Stretch = Flat > 1e-12f ? FMath::Min(FMath::Sqrt(Size / Flat), 2000.f) : 0.f;
				for (int32 k = 0; k < 3; ++k)
				{
					bool bKnown = false;
					Marked.Add(T.C[k], &bKnown);
					if (!bKnown) T.Marks.Add(Marks.Add({ T.C[k], Stretch }));
				}
			}
			return Left > 0;
		}

		/** Neighbours of a point, and with how many triangles it shares each. */
		void Around(int32 Point, TArray<TPair<int32, int32>, TInlineAllocator<24>>& Out) const
		{
			for (const int32 T : Points[Point].Tris) for (int32 k = 0; k < 3; ++k)
			{
				const int32 O = PointOf(Tris[T].C[k]);
				if (O == Point) continue;
				if (auto* Known = Out.FindByPredicate([O](const auto& P) { return P.Key == O; })) ++Known->Value;
				else Out.Emplace(O, 1);
			}
		}

		static float BoneShare(const FPoint& P, float Bone) { return (P.AB.X == Bone ? P.W.X : 0.f) + (P.AB.Y == Bone ? P.W.Y : 0.f) + (P.C.X == Bone ? P.C.Y : 0.f); }

		/** How far, in cm, a mark is off on this triangle: in place, in paint, in light and in how it moves. */
		float OffOn(const FMark& M, const FIntVector3& C, float Long) const
		{
			const FCorner& Old = Corners[M.Corner];
			const FPoint& P = Points[Old.Point];
			const FVector3f S = Closest(P.At, At(C[0]), At(C[1]), At(C[2]));
			const auto Mix = [&](auto Get) { return Get(C[0]) * S.X + Get(C[1]) * S.Y + Get(C[2]) * S.Z; };
			float Off = FVector3f::Dist(P.At, Mix([&](int32 k) { return At(k); }));
			Off = FMath::Max(Off, FVector2f::Distance(Old.Paint, Mix([&](int32 k) { return Corners[k].Paint; })) * M.Stretch * .5f);
			const FVector3f N = Mix([&](int32 k) { return Corners[k].Out; }).GetSafeNormal();
			Off = FMath::Max(Off, FMath::Acos(FMath::Clamp(N | Old.Out, -1.f, 1.f)) * Long * .1f);
			const float Bones[] = { P.AB.X, P.AB.Y, P.C.X };
			float Same = 0;
			for (int32 b = 0; b < 3; ++b)
			{
				if ((b > 0 && Bones[b] == Bones[0]) || (b > 1 && Bones[b] == Bones[1])) continue;
				Same += FMath::Min(BoneShare(P, Bones[b]), Mix([&](int32 k) { return BoneShare(Points[PointOf(k)], Bones[b]); }));
			}
			const float All = P.W.X + P.W.Y + P.C.Y;
			return FMath::Max(Off, FMath::Max(All - Same, 0.f) * Long * .7f);
		}

		/** What it costs to move one point onto another, in cm. Also how the triangles look afterwards, if somebody wants to know. */
		float Cost(int32 From, int32 To, const TArray<TPair<int32, int32>, TInlineAllocator<24>>& Near, float Stop, TArray<TPair<int32, FIntVector3>, TInlineAllocator<24>>* Changed = nullptr, float* Edge = nullptr) const
		{
			constexpr float Never = 1e9f;
			const FPoint& P = Points[From];
			const FPoint& Q = Points[To];
			const float Long = FVector3f::Dist(P.At, Q.At);
			// An edge of the model stays an edge: a point on it only moves along it.
			int32 Edges = 0, Shared = 0, Other = INDEX_NONE; bool bAlong = false;
			for (const auto& N : Near)
			{
				if (N.Key == To) Shared = N.Value;
				if (N.Value == 1) { ++Edges; if (N.Key == To) bAlong = true; else Other = N.Key; }
				if (N.Value > 2) return Never;
			}
			if (Edges != 0 && (Edges != 2 || !bAlong || Other == INDEX_NONE)) return Never;
			float Off = 0;
			if (Edges)
			{
				Off = P.Edge + FMath::PointDistToSegment(FVector(P.At), FVector(Q.At), FVector(Points[Other].At));
				if (Edge) *Edge = Off;
			}
			// Both ends may only know the same points on the triangles between them, or the surface folds onto itself.
			int32 Both = 0;
			for (const auto& N : Near) if (N.Key != To) for (const int32 T : Q.Tris) if (SideOf(Tris[T], N.Key) != INDEX_NONE) { ++Both; break; }
			if (Both != Shared || Off > Stop) return Never;

			TArray<TPair<int32, FIntVector3>, TInlineAllocator<24>> New;
			TArray<int32, TInlineAllocator<64>> Loose;
			const int32 Known = Corners.Num();
			ON_SCOPE_EXIT { if (!Changed) Corners.SetNum(Known, EAllowShrinking::No); };
			for (const int32 Index : P.Tris)
			{
				const FTri& T = Tris[Index];
				Loose.Append(T.Marks);
				if (SideOf(T, To) != INDEX_NONE) continue;
				const int32 Side = SideOf(T, From);
				const FCorner Old = Corners[T.C[Side]];
				// The corner of the other point that goes on with the same paint: the one from a triangle between the two.
				int32 Best = INDEX_NONE; float BestOff = Never;
				const auto Try = [&](int32 C)
				{
					const float O = FVector2f::DistSquared(Corners[C].Paint, Old.Paint) * 100.f + (1.f - (Corners[C].Out | Old.Out));
					if (O < BestOff) { BestOff = O; Best = C; }
				};
				for (const int32 Between : P.Tris)
				{
					const FTri& B = Tris[Between];
					const int32 There = SideOf(B, To);
					if (There == INDEX_NONE || B.Group != T.Group || Corners[B.C[SideOf(B, From)]].Paint != Old.Paint) continue;
					const FVector2f Paint = Corners[B.C[There]].Paint;
					for (const int32 R : Q.Tris) { const int32 C = Tris[R].C[SideOf(Tris[R], To)]; if (Corners[C].Paint == Paint && Tris[R].Group == T.Group) Try(C); }
				}
				// Where the picture of the model ends, the triangle keeps the paint it had. What that squeezes is measured below.
				if (Best == INDEX_NONE) Best = Corners.Add({ To, Old.Paint, Old.Out, Corners[Tris[Q.Tris[0]].C[SideOf(Tris[Q.Tris[0]], To)]].Was });
				FIntVector3 C = T.C; C[Side] = Best;
				const FVector3f Was = Facing(T.C), Is = Facing(C);
				if ((Was | Is) <= .2f * Was.Size() * Is.Size() && Is.Size() > Stop * Stop) return Never;
				New.Emplace(Index, C);
			}
			if (New.IsEmpty()) return Never;
			for (const int32 M : Loose)
			{
				float Least = Never;
				for (const auto& N : New) if (Tris[N.Key].Group >= 0) Least = FMath::Min(Least, OffOn(Marks[M], N.Value, Long));
				Off = FMath::Max(Off, Least);
				if (Off > Stop) return Never;
			}
			if (Changed) *Changed = MoveTemp(New);
			return Off + Long * 1e-3f;
		}

		void Look(int32 Point, float Stop)
		{
			FPoint& P = Points[Point];
			++P.Turn;
			if (P.bGone || P.Tris.IsEmpty()) return;
			TArray<TPair<int32, int32>, TInlineAllocator<24>> Near;
			Around(Point, Near);
			FStep Best{ 1e8f, Point, INDEX_NONE, P.Turn };
			for (const auto& N : Near) if (const float C = Cost(Point, N.Key, Near, FMath::Min(Stop, Best.Cost)); C < Best.Cost) { Best.Cost = C; Best.To = N.Key; }
			if (Best.To != INDEX_NONE) Heap.HeapPush(Best);
		}

		void Move(int32 From, int32 To, float Stop)
		{
			TArray<TPair<int32, int32>, TInlineAllocator<24>> Near;
			Around(From, Near);
			TArray<TPair<int32, FIntVector3>, TInlineAllocator<24>> New;
			float Edge = 0;
			if (Cost(From, To, Near, Stop, &New, &Edge) >= 1e8f) return;
			const float Long = FVector3f::Dist(Points[From].At, Points[To].At);
			TArray<int32, TInlineAllocator<64>> Loose;
			for (const int32 T : Points[From].Tris) { Loose.Append(Tris[T].Marks); Tris[T].Marks.Reset(); }
			for (const int32 T : TArray<int32>(Points[From].Tris))
			{
				const auto* Stays = New.FindByPredicate([T](const auto& N) { return N.Key == T; });
				if (Stays) { Tris[T].C = Stays->Value; Points[To].Tris.Add(T); continue; }
				for (int32 k = 0; k < 3; ++k) if (const int32 O = PointOf(Tris[T].C[k]); O != From) Points[O].Tris.RemoveSwap(T);
				Tris[T].bGone = true; --Left;
			}
			for (const int32 M : Loose)
			{
				int32 Best = INDEX_NONE; float Least = 1e30f;
				for (const auto& N : New) if (const float O = OffOn(Marks[M], N.Value, Long); O < Least) { Least = O; Best = N.Key; }
				Tris[Best].Marks.Add(M);
			}
			Points[From].bGone = true; Points[From].Tris.Reset();
			Points[To].Edge = FMath::Max(Points[To].Edge, Edge);
			Look(To, Stop);
			for (const auto& N : Near) if (N.Key != To) Look(N.Key, Stop);
		}

		/** Leaves out pieces that are smaller than what may be off. */
		void DropCrumbs(float Stop)
		{
			TSet<int32> Seen;
			for (int32 First = 0; First < Tris.Num(); ++First)
			{
				if (Tris[First].bGone || Seen.Contains(First)) continue;
				TArray<int32> Piece = { First }; Seen.Add(First);
				FBox3f Box(ForceInit);
				for (int32 i = 0; i < Piece.Num(); ++i) for (int32 k = 0; k < 3; ++k)
				{
					const FPoint& P = Points[PointOf(Tris[Piece[i]].C[k])];
					Box += P.At;
					for (const int32 T : P.Tris) { bool bKnown = false; Seen.Add(T, &bKnown); if (!bKnown) Piece.Add(T); }
				}
				if (Box.GetSize().Size() > Stop || Piece.Num() == Left) continue;
				for (const int32 T : Piece) { Tris[T].bGone = true; --Left; for (int32 k = 0; k < 3; ++k) { FPoint& P = Points[PointOf(Tris[T].C[k])]; P.Tris.Reset(); P.bGone = true; } }
			}
		}

		void Thin(float Stop)
		{
			DropCrumbs(Stop * .5f);
			Heap.Reset();
			for (int32 i = 0; i < Points.Num(); ++i) Look(i, Stop);
			while (!Heap.IsEmpty())
			{
				FStep S;
				Heap.HeapPop(S, EAllowShrinking::No);
				if (Points[S.From].bGone || Points[S.From].Turn != S.Turn || Points[S.To].bGone) continue;
				Move(S.From, S.To, Stop);
			}
		}

		/** Round shapes lose their belly when points go, because the flat triangles between the ones that are left lie further in. This says how far to move each point outwards to make up for it. */
		TArray<FVector3f> Bellies(float Most) const
		{
			TArray<FVector3f> Out; TArray<float> Sum, Weight;
			Out.SetNumZeroed(Points.Num()); Sum.SetNumZeroed(Points.Num()); Weight.SetNumZeroed(Points.Num());
			for (const FTri& T : Tris)
			{
				if (T.bGone) continue;
				for (int32 k = 0; k < 3; ++k) Out[PointOf(T.C[k])] += Corners[T.C[k]].Out;
				for (const int32 M : T.Marks)
				{
					const FCorner& Old = Corners[Marks[M].Corner];
					const FVector3f P = Points[Old.Point].At, S = Closest(P, At(T.C[0]), At(T.C[1]), At(T.C[2]));
					const float Off = (P - At(T.C[0]) * S.X - At(T.C[1]) * S.Y - At(T.C[2]) * S.Z) | (Corners[T.C[0]].Out * S.X + Corners[T.C[1]].Out * S.Y + Corners[T.C[2]].Out * S.Z).GetSafeNormal();
					for (int32 k = 0; k < 3; ++k) { Sum[PointOf(T.C[k])] += Off * S[k]; Weight[PointOf(T.C[k])] += S[k]; }
				}
			}
			for (int32 i = 0; i < Out.Num(); ++i) Out[i] = Out[i].GetSafeNormal() * (Weight[i] > 0 ? FMath::Clamp(Sum[i] / Weight[i], -Most, Most) : 0.f);
			return Out;
		}

		void Write(const FMeshDescription& Full, FMeshDescription& Out, float Stop) const
		{
			const TArray<FVector3f> Belly = Bellies(Stop * .5f);
			FStaticMeshAttributes To(Out);
			To.Register();
			const FStaticMeshConstAttributes Old(Full);
			const int32 Maps = Old.GetVertexInstanceUVs().GetNumChannels();
			To.GetVertexInstanceUVs().SetNumChannels(Maps);
			TMap<int32, FPolygonGroupID> Groups;
			for (const FPolygonGroupID G : Full.PolygonGroups().GetElementIDs()) { const FPolygonGroupID N = Out.CreatePolygonGroup(); To.GetPolygonGroupMaterialSlotNames()[N] = Old.GetPolygonGroupMaterialSlotNames()[G]; Groups.Add(G.GetValue(), N); }
			TMap<int32, FVertexID> NewPoints;
			TMap<int32, FVertexInstanceID> NewCorners;
			for (const FTri& T : Tris)
			{
				if (T.bGone) continue;
				FVertexInstanceID Three[3];
				for (int32 k = 0; k < 3; ++k)
				{
					if (const FVertexInstanceID* Known = NewCorners.Find(T.C[k])) { Three[k] = *Known; continue; }
					const FCorner& C = Corners[T.C[k]];
					const FVertexID* Point = NewPoints.Find(C.Point);
					if (!Point) { const FVertexID V = Out.CreateVertex(); To.GetVertexPositions()[V] = Points[C.Point].At + Belly[C.Point]; Point = &NewPoints.Add(C.Point, V); }
					const FVertexInstanceID N = Out.CreateVertexInstance(*Point);
					To.GetVertexInstanceNormals()[N] = C.Out;
					To.GetVertexInstanceTangents()[N] = Old.GetVertexInstanceTangents()[C.Was];
					To.GetVertexInstanceBinormalSigns()[N] = Old.GetVertexInstanceBinormalSigns()[C.Was];
					To.GetVertexInstanceColors()[N] = Old.GetVertexInstanceColors()[C.Was];
					for (int32 m = 0; m < Maps; ++m) To.GetVertexInstanceUVs().Set(N, m, m == 0 ? C.Paint : Old.GetVertexInstanceUVs().Get(C.Was, m));
					Three[k] = NewCorners.Add(T.C[k], N);
				}
				Out.CreateTriangle(Groups[T.Group], Three);
			}
		}
	};
}
#endif

TArray<int32> ULighterTools::Lighten(UStaticMesh* Mesh, const TArray<float>& Off, float Dots)
{
	TArray<int32> Out;
#if WITH_EDITOR
	const FMeshDescription* Source = Mesh ? Mesh->GetMeshDescription(0) : nullptr;
	if (!Source) return Out;
	const FMeshDescription Full = *Source;
	FThinner Work;
	if (!Work.Read(Full)) return Out;

	Mesh->Modify();
	Mesh->SetNumSourceModels(1);
	Mesh->SetAutoComputeLODScreenSize(false);
	Mesh->GetSourceModel(0).ScreenSize = 8.f; // more than the graphics card can count
	Out.Add(Full.Triangles().Num());
	const float Radius = float(Mesh->GetBounds().BoxExtent.Length());
	const FMeshBuildSettings Same = Mesh->GetSourceModel(0).BuildSettings;
	// Which material goes with which slot. Groups that a version has lost aren't counted.
	const TArray<FStaticMaterial>& Looks = Mesh->GetStaticMaterials();
	for (const float Cm : Off)
	{
		Work.Thin(Cm);
		if (Work.Left < Few) break;
		if (Work.Left > Out.Last() * (1.f - Worth)) continue;
		const int32 Lod = Out.Num();
		Mesh->AddSourceModel();
		FStaticMeshSourceModel& Model = Mesh->GetSourceModel(Lod);
		Model.BuildSettings = Same;
		Model.BuildSettings.bRecomputeNormals = false;
		Model.BuildSettings.bRecomputeTangents = false;
		Model.BuildSettings.bGenerateLightmapUVs = false;
		Model.ReductionSettings.PercentTriangles = 1.f;
		// On a screen 1440 dots high, so many cm are so many dots from where the whole model is this much of its height.
		Model.ScreenSize = FMath::Min(2.f * Radius * Dots / (Cm * 1440.f), Mesh->GetSourceModel(Lod - 1).ScreenSize.Default * .95f);
		FMeshDescription* Lighter = Mesh->CreateMeshDescription(Lod);
		Work.Write(Full, *Lighter, Cm);
		int32 Section = 0;
		const auto Slots = FStaticMeshConstAttributes(*Lighter).GetPolygonGroupMaterialSlotNames();
		for (const FPolygonGroupID G : Lighter->PolygonGroups().GetElementIDs())
		{
			if (Lighter->GetNumPolygonGroupTriangles(G) == 0) continue;
			const int32 Look = Looks.IndexOfByPredicate([&](const FStaticMaterial& M) { return M.ImportedMaterialSlotName == Slots[G]; });
			FMeshSectionInfo Info(Look == INDEX_NONE ? G.GetValue() : Look);
			Info.bEnableCollision = false;
			Mesh->GetSectionInfoMap().Set(Lod, Section++, Info);
		}
		Mesh->CommitMeshDescription(Lod);
		Out.Add(Lighter->Triangles().Num());
	}
	Mesh->GetOriginalSectionInfoMap().CopyFrom(Mesh->GetSectionInfoMap());
	Mesh->Build(true);
	Mesh->PostEditChange();
	Mesh->MarkPackageDirty();
#endif
	return Out;
}
