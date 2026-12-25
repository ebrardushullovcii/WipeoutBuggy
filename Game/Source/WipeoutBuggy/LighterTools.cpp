#include "LighterTools.h"

#if WITH_EDITOR
#include "Algo/Sort.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Async/ParallelFor.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Misc/ScopeExit.h"
#include "Rendering/SkeletalMeshLODModel.h"
#include "Rendering/SkeletalMeshModel.h"
#include "SkeletalMeshAttributes.h"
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

	/** A triangle that may be in the way of a look. What is painted on one side only hides nothing from behind. */
	struct FWall { FVector3f At, A, B, Out; int32 Id; bool bBoth; };

	/** Boxes in boxes around triangles, to find quickly whether any of them is in the way. */
	struct FBlockers
	{
		/** Num is 0 for a box with two smaller ones in it, the first right behind it and the other at First. */
		struct FNode { FBox3f Box; int32 First = 0, Num = 0; };
		TArray<FWall>& Walls;
		TArray<FNode> Nodes;

		explicit FBlockers(TArray<FWall>& In) : Walls(In) { if (Walls.Num()) Split(0, Walls.Num()); }

		int32 Split(int32 First, int32 Num)
		{
			const int32 Me = Nodes.AddDefaulted();
			FBox3f Box(ForceInit), Mids(ForceInit);
			const auto Mid = [](const FWall& W) { return W.At + (W.A + W.B) / 3.f; };
			for (int32 i = First; i < First + Num; ++i) { const FWall& W = Walls[i]; Box += W.At; Box += W.At + W.A; Box += W.At + W.B; Mids += Mid(W); }
			Nodes[Me].Box = Box.ExpandBy(.001f);
			if (Num <= 4) { Nodes[Me].First = First; Nodes[Me].Num = Num; return Me; }
			const FVector3f Size = Mids.GetSize();
			const int32 Axis = Size.X > Size.Y && Size.X > Size.Z ? 0 : Size.Y > Size.Z ? 1 : 2;
			Algo::Sort(MakeArrayView(&Walls[First], Num), [&](const FWall& L, const FWall& R) { return Mid(L)[Axis] < Mid(R)[Axis]; });
			Split(First, Num / 2);
			const int32 Other = Split(First + Num / 2, Num - Num / 2);
			Nodes[Me].First = Other;
			return Me;
		}

		static bool Hits(const FWall& W, const FVector3f& From, const FVector3f& To, int32 Not)
		{
			if (W.Id == Not || (!W.bBoth && (W.Out | To) <= 0)) return false;
			const FVector3f P = To ^ W.B; const float Det = W.A | P;
			if (FMath::Abs(Det) < 1e-12f) return false;
			const FVector3f T = From - W.At; const float U = (T | P) / Det;
			if (U < 0 || U > 1) return false;
			const FVector3f Q = T ^ W.A; const float V = (To | Q) / Det;
			return V >= 0 && U + V <= 1 && (W.B | Q) / Det > 0;
		}

		/** What lies right under a spot of the surface, at most so many cm below. For stripes, stars and letters that lie on a body, and for the two sides of a thin sheet. */
		int32 Under(const FVector3f& At, const FVector3f& Out, int32 Not, float& Deep) const
		{
			int32 Best = INDEX_NONE;
			TArray<int32, TInlineAllocator<64>> Stack;
			if (!Nodes.IsEmpty()) Stack.Add(0);
			while (!Stack.IsEmpty())
			{
				const int32 Me = Stack.Pop(EAllowShrinking::No); const FNode& N = Nodes[Me];
				if (N.Box.ComputeSquaredDistanceToPoint(At) > Deep * Deep) continue;
				if (!N.Num) { Stack.Add(N.First); Stack.Add(Me + 1); continue; }
				for (int32 i = N.First; i < N.First + N.Num; ++i)
				{
					const FWall& W = Walls[i];
					if (W.Id == Not || (W.bBoth ? FMath::Abs(W.Out | Out) : W.Out | Out) < .7f) continue;
					const FVector3f P = Out ^ W.B; const float Det = W.A | P;
					if (FMath::Abs(Det) < 1e-12f) continue;
					const FVector3f T = At - W.At; const float U = (T | P) / Det;
					const FVector3f Q = T ^ W.A; const float V = (Out | Q) / Det, Far = -(W.B | Q) / Det;
					if (U >= 0 && V >= 0 && U + V <= 1 && Far > .005f && Far < Deep) { Deep = Far; Best = i; }
				}
			}
			return Best;
		}

		bool Blocks(const FVector3f& From, const FVector3f& To, int32 Not, int32& Last) const
		{
			if (Last != INDEX_NONE && Hits(Walls[Last], From, To, Not)) return true;
			if (Nodes.IsEmpty()) return false;
			const FVector3f Per(1.f / (FMath::Abs(To.X) > 1e-9f ? To.X : 1e-9f), 1.f / (FMath::Abs(To.Y) > 1e-9f ? To.Y : 1e-9f), 1.f / (FMath::Abs(To.Z) > 1e-9f ? To.Z : 1e-9f));
			int32 Stack[64], Num = 0;
			Stack[Num++] = 0;
			while (Num)
			{
				const int32 Me = Stack[--Num]; const FNode& N = Nodes[Me];
				const FVector3f A = (N.Box.Min - From) * Per, B = (N.Box.Max - From) * Per;
				const float In = FMath::Max3(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y), FMath::Min(A.Z, B.Z)), Out = FMath::Min3(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y), FMath::Max(A.Z, B.Z));
				if (Out < 0 || In > Out) continue;
				if (!N.Num) { Stack[Num++] = N.First; Stack[Num++] = Me + 1; continue; }
				for (int32 i = N.First; i < N.First + N.Num; ++i) if (Hits(Walls[i], From, To, Not)) { Last = i; return true; }
			}
			return false;
		}
	};

	/** A model as plain triangles, by their number in the mesh. */
	struct FShape
	{
		struct FFlat { FVector3d P[3], Out; double Size = 0; bool bBoth = false; };
		TArray<FFlat> All;
		TArray<int32> Real;
		/** The ones something can hide behind. Glass and cut-out paint hide nothing. */
		TArray<FWall> Walls;
		TUniquePtr<FBlockers> Tree;

		/** PaintOf says which material a slot wears. Where is empty for a model as it stands, or has the place of every point in the middle of a move. */
		FShape(const FMeshDescription& Mesh, TFunctionRef<const UMaterialInterface*(FName)> PaintOf, const TArray<FVector3f>& Moved = {})
		{
			const FStaticMeshConstAttributes Attr(Mesh);
			const auto Where = Attr.GetVertexPositions(); const auto Out = Attr.GetVertexInstanceNormals(); const auto Slots = Attr.GetPolygonGroupMaterialSlotNames();
			All.SetNum(Mesh.Triangles().GetArraySize());
			double Way = 0;
			for (const FTriangleID Id : Mesh.Triangles().GetElementIDs())
			{
				FFlat& T = All[Id.GetValue()];
				FVector3d Lit(0);
				for (int32 k = 0; k < 3; ++k) { const FVertexInstanceID V = Mesh.GetTriangleVertexInstance(Id, k); const FVertexID At = Mesh.GetVertexInstanceVertex(V); T.P[k] = FVector3d(Moved.IsEmpty() ? Where[At] : Moved[At.GetValue()]); Lit += FVector3d(Out[V]); }
				T.Out = (T.P[1] - T.P[0]) ^ (T.P[2] - T.P[0]);
				T.Size = T.Out.Size() * .5;
				if (!T.Out.Normalize(1e-12)) continue;
				Way += (T.Out | Lit) * T.Size;
				const UMaterialInterface* Paint = PaintOf(Slots[Mesh.GetTrianglePolygonGroup(Id)]);
				T.bBoth = !Paint || Paint->IsTwoSided();
				Real.Add(Id.GetValue());
				if (Paint && Paint->GetBlendMode() == BLEND_Opaque) Walls.Add({ FVector3f(T.P[0]), FVector3f(T.P[1] - T.P[0]), FVector3f(T.P[2] - T.P[0]), FVector3f(T.Out), Id.GetValue(), T.bBoth });
			}
			if (Way < 0) { for (FFlat& T : All) T.Out *= -1; for (FWall& W : Walls) W.Out *= -1; }
			Tree = MakeUnique<FBlockers>(Walls);
		}
	};

	/** Moments of everything a model with bones does, and where each of its points is then. */
	struct FMoves
	{
		TArray<TArray<FVector3f>> At;
		/** A number for the bones a point follows and how much. Points with the same one always move together. */
		TArray<int32> Follows;

		FMoves(const FMeshDescription& Mesh, const USkeletalMesh& Model, const TArray<UAnimSequence*>& Clips)
		{
			const FSkeletalMeshConstAttributes Attr(Mesh);
			const auto Where = Attr.GetVertexPositions(); const auto Weights = Attr.GetVertexSkinWeights();
			const FReferenceSkeleton& Bones = Model.GetRefSkeleton();
			const int32 Num = Bones.GetRawBoneNum();
			// The model's own list of bones can have another order.
			TArray<int32> Real;
			if (Attr.HasBones() && Attr.HasBoneNameAttribute()) for (const FBoneID B : Attr.Bones().GetElementIDs()) { if (Real.Num() <= B.GetValue()) Real.SetNumZeroed(B.GetValue() + 1); Real[B.GetValue()] = FMath::Max(Bones.FindRawBoneIndex(Attr.GetBoneNames()[B]), 0); }
			const auto BoneOf = [&](int32 B) { return Real.IsValidIndex(B) ? Real[B] : B; };

			Follows.SetNumZeroed(Mesh.Vertices().GetArraySize());
			TMap<FString, int32> Known;
			for (const FVertexID V : Mesh.Vertices().GetElementIDs())
			{
				TArray<TPair<int32, int32>> List;
				for (const UE::AnimationCore::FBoneWeight W : Weights.Get(V)) if (W.GetRawWeight()) List.Emplace(W.GetBoneIndex(), W.GetRawWeight());
				List.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
				FString Name;
				for (const auto& L : List) Name += FString::Printf(TEXT("%d:%d "), L.Key, L.Value);
				Follows[V.GetValue()] = Known.FindOrAdd(Name, Known.Num());
			}

			TArray<FMatrix44f> Start; Start.SetNum(Num);
			TArray<FTransform> Whole; Whole.SetNum(Num);
			const auto Pose = [&](TFunctionRef<FTransform(int32)> Bone)
			{
				for (int32 b = 0; b < Num; ++b) { const int32 Up = Bones.GetRawParentIndex(b); Whole[b] = Up == INDEX_NONE ? Bone(b) : Bone(b) * Whole[Up]; }
			};
			Pose([&](int32 b) { return Bones.GetRawRefBonePose()[b]; });
			for (int32 b = 0; b < Num; ++b) Start[b] = FMatrix44f(Whole[b].ToMatrixWithScale().Inverse());
			for (const UAnimSequence* Clip : Clips)
			{
				if (!Clip || !Clip->GetSkeleton()) continue;
				const FReferenceSkeleton& Theirs = Clip->GetSkeleton()->GetReferenceSkeleton();
				const int32 Steps = FMath::Clamp(FMath::CeilToInt32(Clip->GetPlayLength() / .1), 6, 24);
				for (int32 n = 0; n < Steps; ++n)
				{
					const FAnimExtractContext When(Clip->GetPlayLength() * n / (Steps - 1));
					Pose([&](int32 b)
					{
						FTransform T = Bones.GetRawRefBonePose()[b];
						if (const int32 There = Theirs.FindRawBoneIndex(Bones.GetBoneName(b)); There != INDEX_NONE) Clip->GetBoneTransform(T, FSkeletonPoseBoneIndex(There), When, true);
						return T;
					});
					TArray<FMatrix44f> Go; Go.SetNum(Num);
					for (int32 b = 0; b < Num; ++b) Go[b] = Start[b] * FMatrix44f(Whole[b].ToMatrixWithScale());
					TArray<FVector3f>& Out = At.AddDefaulted_GetRef(); Out.SetNumZeroed(Mesh.Vertices().GetArraySize());
					for (const FVertexID V : Mesh.Vertices().GetElementIDs())
					{
						float All = 0;
						for (const UE::AnimationCore::FBoneWeight W : Weights.Get(V)) if (const int32 b = BoneOf(W.GetBoneIndex()); b < Num) { Out[V.GetValue()] += FVector3f(Go[b].TransformPosition(Where[V])) * W.GetWeight(); All += W.GetWeight(); }
						if (All > 0) Out[V.GetValue()] /= All; else Out[V.GetValue()] = Where[V];
					}
				}
			}
		}
	};

	/**
	 * Which triangles nobody can see from outside the model, from any side, because the rest of it is always in the way: the inside of a body, the far end of a pipe, the ground plate of a bolt.
	 * It looks out from many spots on every triangle in many directions, and one free look is enough to be seen.
	 * Only: the ones worth asking about, all if it's empty. bQuick: from half as many spots in half as many directions, for another moment of the same model.
	 * Deep: a triangle this many cm behind the surface still counts as seen, so no gap opens where the lighter surface moves a little.
	 */
	TBitArray<> Unseen(const FShape& Shape, float Deep, const TBitArray<>& Only = {}, bool bQuick = false)
	{
		const TArray<FShape::FFlat>& All = Shape.All; const TArray<int32>& Real = Shape.Real;
		constexpr int32 Most = 384;
		const int32 Ways = bQuick ? Most / 2 : Most;
		TArray<uint8> Hidden; Hidden.SetNumZeroed(All.Num());
		ParallelFor(Real.Num(), [&](int32 Index)
		{
			const int32 Me = Real[Index]; const FShape::FFlat& T = All[Me];
			if (!Only.IsEmpty() && !Only[Me]) return;
			// What was in the way last time is often in the way again.
			TArray<int32, TInlineAllocator<Most>> Last; Last.Init(INDEX_NONE, Ways);
			const int32 Spots = FMath::Clamp(FMath::CeilToInt32(T.Size / 1.5), 6, 96) / (bQuick ? 2 : 1);
			for (int32 s = 0; s < Spots * 2; ++s)
			{
				double A = FMath::Frac(.5 + (s / 2) * .7548776662466927), B = FMath::Frac(.5 + (s / 2) * .5698402909980532);
				if (A + B > 1) { A = 1 - A; B = 1 - B; }
				if (s < 6) { A = s / 2 == 0 ? .96 : .02; B = s / 2 == 1 ? .96 : .02; }
				const FVector3d At = T.P[0] * (1 - A - B) + T.P[1] * A + T.P[2] * B;
				const double Turn = FMath::Frac(Me * .6180339887) * UE_DOUBLE_TWO_PI + FMath::Frac(s * .6180339887) * .5;
				for (int32 w = 0; w < Ways; ++w)
				{
					// Leaps through the ways, so that very different ones come first and most triangles are done after a few.
					const int32 k = (w * 157) % Ways;
					const double Z = 1 - (2 * k + 1.) / Ways, Side = FMath::Sqrt(1 - Z * Z), Round = k * 2.399963229728653 + Turn;
					const FVector3d To(Side * FMath::Cos(Round), Side * FMath::Sin(Round), Z);
					const double Up = To | T.Out;
					if (!T.bBoth && Up < .02) continue;
					const FVector3d From = At + T.Out * ((Up > 0 ? 1 : -1) * (s % 2 ? Deep : .01));
					if (!Shape.Tree->Blocks(FVector3f(From), FVector3f(To), Me, Last[k])) return;
				}
			}
			Hidden[Me] = 1;
		});
		TBitArray<> Answer(false, All.Num());
		for (int32 i = 0; i < All.Num(); ++i) if (Hidden[i]) Answer[i] = true;
		return Answer;
	}

	/**
	 * Takes points out of a model one by one, always the one that changes least. A point moves onto a neighbour, so nothing new is ever made up.
	 * Every point of the full model stays behind as a mark on the triangle that covers it now, and knows how far that is from where it was. That is measured anew with every step, so small changes can't add up unseen.
	 */
	struct FThinner
	{
		/** One point in space that moves with certain bones. Parts that touch but move apart are two. */
		struct FPoint { FVector3f At; FVector2f AB, W, C; TArray<int32> Tris; float Edge = 0; int32 Turn = 0; bool bGone = false; FVertexID Was; };
		/** A point as one triangle paints and lights it. */
		struct FCorner { int32 Point; FVector2f Paint; FVector3f Out; FVertexInstanceID Was; FVector2f Look = FVector2f::ZeroVector; };
		struct FTri { FIntVector3 C; int32 Id, Slot, Group; TArray<int32> Marks; bool bGone = false; };
		/** Stretch: how many cm of the model one length of its picture covers here. Without a corner it's just a spot, At. Room: how far it may move, in cm, before what lies on it would sink in. Wide: how many cm around it have the light of Out, 0 if it's only about the place. */
		struct FMark { int32 Corner; float Stretch; FVector3f At = FVector3f::ZeroVector; float Room = 1e9f; FVector3f Out = FVector3f::ZeroVector; float Wide = 0; };
		struct FStep { float Cost; int32 From, To, Turn; bool operator<(const FStep& O) const { return Cost < O.Cost; } };

		TArray<FPoint> Points;
		/** Only grows. What Cost adds to try something is taken off again. */
		mutable TArray<FCorner> Corners;
		TArray<FTri> Tris;
		TArray<FMark> Marks;
		TArray<FStep> Heap;
		int32 Left = 0;
		/** Where the picture ends, a corner that moves takes everything it wears along. Not for models with bones, whose numbers belong to the place. */
		bool bKeepOwn = false;
		/** What may be off right now, in cm. */
		float Most = 0;
		/** From here on nobody sees any more whether a stripe is whole. */
		static constexpr float Fine = 1.f;
		/** And from here on whether a picture that lies flat on something, less than 2.5 mm above it, has sunk into it. */
		float Flush = Fine;
		bool bMatters(const FMark& M) const { return Most < Fine || (Most < Flush && M.Room < .1f); }
		float RoomShare(const FMark& M) const { return M.Room < Most && bMatters(M) ? Most / M.Room : 1.f; }

		/** Where every point is in each moment of the model's moves, one moment after the other. Empty for models without bones. */
		TArray<TArray<FVector3f>> Moved;

		int32 PointOf(int32 Corner) const { return Corners[Corner].Point; }
		const FVector3f& At(int32 Corner) const { return Points[PointOf(Corner)].At; }
		int32 SideOf(const FTri& T, int32 Point) const { for (int32 k = 0; k < 3; ++k) if (PointOf(T.C[k]) == Point) return k; return INDEX_NONE; }
		FVector3f Facing(const FIntVector3& C) const { return (At(C[1]) - At(C[0])) ^ (At(C[2]) - At(C[0])); }

		bool Read(const FMeshDescription& Mesh, bool bStiff, const TBitArray<>& Skip, const FMoves* Moves = nullptr)
		{
			const FStaticMeshConstAttributes Attr(Mesh);
			const auto Where = Attr.GetVertexPositions();
			const auto Out = Attr.GetVertexInstanceNormals();
			const auto Maps = Attr.GetVertexInstanceUVs();
			const int32 Num = Maps.GetNumChannels();
			struct FKey { FVector3f P; FVector2f A, B, C; bool operator==(const FKey& O) const { return P == O.P && A == O.A && B == O.B && C == O.C; } };
			struct FCornerKey { int32 Point; FVector2f Paint; FIntVector3 Out; bool operator==(const FCornerKey& O) const { return Point == O.Point && Paint == O.Paint && Out == O.Out; } };
			TMultiMap<uint32, int32> KnownPoints, KnownCorners;
			bKeepOwn = bStiff;
			// A car with one paint has the number of its look in the second map, the same for all three corners. Different looks still touch, so they stay together.
			bool bLooks = bStiff && Num > 1;
			const auto LookOf = [&](FTriangleID Id, int32 k) { return Maps.Get(Mesh.GetTriangleVertexInstance(Id, k), 1); };
			if (bLooks) for (const FTriangleID Id : Mesh.Triangles().GetElementIDs()) if (LookOf(Id, 0) != LookOf(Id, 1) || LookOf(Id, 0) != LookOf(Id, 2)) { bLooks = false; break; }
			TMap<TPair<int32, FVector2f>, int32> Kinds;
			const auto CornerOf = [&](FVertexInstanceID V)
			{
				const auto Map = [&](int32 k) { return k < Num && !bStiff ? Maps.Get(V, k) : FVector2f::ZeroVector; };
				const FVertexID Id = Mesh.GetVertexInstanceVertex(V);
				const FKey Key{ Where[Id], Moves ? FVector2f(float(Moves->Follows[Id.GetValue()]), 0) : Map(1), Map(2), Map(3) };
				const uint32 Hash = HashCombine(HashCombine(GetTypeHash(Key.P), GetTypeHash(Key.A)), HashCombine(GetTypeHash(Key.B), GetTypeHash(Key.C)));
				int32 Point = INDEX_NONE;
				for (auto It = KnownPoints.CreateConstKeyIterator(Hash); It && Point == INDEX_NONE; ++It) { const FPoint& P = Points[It.Value()]; if (FKey{ P.At, P.AB, P.W, P.C } == Key) Point = It.Value(); }
				if (Point == INDEX_NONE) { Point = Points.Add({ Key.P, Key.A, Key.B, Key.C }); KnownPoints.Add(Hash, Point); Points[Point].Was = Id; }
				const FVector2f Paint = Num ? Maps.Get(V, 0) : FVector2f::ZeroVector; const FVector3f N = Out[V].GetSafeNormal();
				// Two looks that touch can share the place, the paint and the light. As one corner they'd share the number of the look too, and a triangle between two numbers shows every look in between, in stripes.
				const FVector2f Look = bLooks ? Maps.Get(V, 1) : FVector2f::ZeroVector;
				const uint32 Again = HashCombine(GetTypeHash(Point), GetTypeHash(Paint));
				for (auto It = KnownCorners.CreateConstKeyIterator(Again); It; ++It) { const FCorner& C = Corners[It.Value()]; if (C.Point == Point && C.Paint == Paint && C.Look == Look && (C.Out | N) > .9995f) return It.Value(); }
				const int32 New = Corners.Add({ Point, Paint, N, V, Look });
				KnownCorners.Add(Again, New);
				return New;
			};
			for (const FTriangleID Id : Mesh.Triangles().GetElementIDs())
			{
				if (Skip.IsValidIndex(Id.GetValue()) && Skip[Id.GetValue()]) continue;
				FTri T;
				for (int32 k = 0; k < 3; ++k) T.C[k] = CornerOf(Mesh.GetTriangleVertexInstance(Id, k));
				if (PointOf(T.C[0]) == PointOf(T.C[1]) || PointOf(T.C[1]) == PointOf(T.C[2]) || PointOf(T.C[0]) == PointOf(T.C[2])) continue;
				T.Id = Id.GetValue();
				T.Slot = Mesh.GetTrianglePolygonGroup(Id).GetValue();
				T.Group = Kinds.FindOrAdd({ T.Slot, bLooks ? LookOf(Id, 0) : FVector2f::ZeroVector }, Kinds.Num());
				const int32 Index = Tris.Add(MoveTemp(T));
				for (int32 k = 0; k < 3; ++k) Points[PointOf(Tris[Index].C[k])].Tris.Add(Index);
			}
			if (Moves) for (const TArray<FVector3f>& Then : Moves->At) { TArray<FVector3f>& M = Moved.AddDefaulted_GetRef(); M.Reserve(Points.Num()); for (const FPoint& P : Points) M.Add(Then[P.Was.GetValue()]); }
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
			// The middle of a big flat triangle has no corner that would notice when the light on it changes.
			if (bStiff) for (FTri& T : Tris)
			{
				const float Size = Facing(T.C).Size() * .5f;
				if (Size < 1.f) continue;
				for (int32 k = Size > 20.f ? 0 : 3; k < 4; ++k)
				{
					const FVector3f S = k == 3 ? FVector3f(1.f / 3.f) : FVector3f(k == 0 ? .7f : .15f, k == 1 ? .7f : .15f, k == 2 ? .7f : .15f);
					const auto Mix = [&](auto Get) { return Get(T.C[0]) * S.X + Get(T.C[1]) * S.Y + Get(T.C[2]) * S.Z; };
					T.Marks.Add(Marks.Add({ INDEX_NONE, 0.f, Mix([&](int32 c) { return At(c); }), 1e9f, Mix([&](int32 c) { return Corners[c].Out; }).GetSafeNormal(), FMath::Sqrt(Size) }));
				}
			}
			return Left > 0;
		}

		/** Finds the stripes, stars and letters that lie on a surface, and thin sheets, and says how much room both have, so that neither comes through the other. */
		void Layers(const FShape& Shape)
		{
			TMap<int32, int32> ById;
			for (int32 i = 0; i < Tris.Num(); ++i) ById.Add(Tris[i].Id, i);
			TArray<float> Room; Room.Init(1e9f, Corners.Num());
			for (int32 i = 0; i < Tris.Num(); ++i)
			{
				const FShape::FFlat& Flat = Shape.All[Tris[i].Id];
				const auto Ask = [&](const FVector3f& Spot, int32 A, int32 B)
				{
					float Deep = .6f;
					const int32 Wall = Shape.Tree->Under(Spot, FVector3f(Flat.Out), Tris[i].Id, Deep);
					const int32* Below = Wall == INDEX_NONE ? nullptr : ById.Find(Shape.Walls[Wall].Id);
					if (!Below) return;
					const float Free = FMath::Max(Deep * .4f, .02f);
					Tris[*Below].Marks.Add(Marks.Add({ INDEX_NONE, 0.f, Spot - FVector3f(Flat.Out) * Deep, Free }));
					Room[A] = FMath::Min(Room[A], Free); Room[B] = FMath::Min(Room[B], Free);
				};
				for (int32 k = 0; k < 3; ++k)
				{
					const int32 A = Tris[i].C[k], B = Tris[i].C[(k + 1) % 3];
					const int32 Steps = FMath::Clamp(FMath::CeilToInt32(FVector3f::Dist(At(A), At(B)) / 2.f), 1, 40);
					for (int32 n = 0; n < Steps; ++n) Ask(FMath::Lerp(At(A), At(B), float(n) / Steps), A, B);
				}
			}
			for (FMark& M : Marks) if (M.Corner != INDEX_NONE) M.Room = Room[M.Corner];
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
			if (M.Corner == INDEX_NONE)
			{
				if (M.Wide == 0 && !bMatters(M)) return 0.f;
				const FVector3f S = Closest(M.At, At(C[0]), At(C[1]), At(C[2]));
				const float Away = FVector3f::Dist(M.At, At(C[0]) * S.X + At(C[1]) * S.Y + At(C[2]) * S.Z) * RoomShare(M);
				if (M.Wide == 0) return Away;
				const FVector3f Lit = (Corners[C[0]].Out * S.X + Corners[C[1]].Out * S.Y + Corners[C[2]].Out * S.Z).GetSafeNormal();
				return FMath::Max(Away, FMath::Acos(FMath::Clamp(Lit | M.Out, -1.f, 1.f)) * M.Wide * .5f);
			}
			const FCorner& Old = Corners[M.Corner];
			const FPoint& P = Points[Old.Point];
			const FVector3f S = Closest(P.At, At(C[0]), At(C[1]), At(C[2]));
			const auto Mix = [&](auto Get) { return Get(C[0]) * S.X + Get(C[1]) * S.Y + Get(C[2]) * S.Z; };
			float Off = FVector3f::Dist(P.At, Mix([&](int32 k) { return At(k); })) * RoomShare(M);
			Off = FMath::Max(Off, FVector2f::Distance(Old.Paint, Mix([&](int32 k) { return Corners[k].Paint; })) * M.Stretch * .5f);
			for (const TArray<FVector3f>& Then : Moved) Off = FMath::Max(Off, FVector3f::Dist(Then[Old.Point], Mix([&](int32 k) { return Then[PointOf(k)]; })));
			const FVector3f N = Mix([&](int32 k) { return Corners[k].Out; }).GetSafeNormal();
			Off = FMath::Max(Off, FMath::Acos(FMath::Clamp(N | Old.Out, -1.f, 1.f)) * Long * (bKeepOwn ? .25f : .1f)); // cars shine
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
				if (Best == INDEX_NONE && bKeepOwn && Most < Fine && Long > Most) return Never; // it would be a smear across the letters of a number plate
				if (Best == INDEX_NONE) Best = Corners.Add({ To, Old.Paint, Old.Out, bKeepOwn ? Old.Was : Corners[Tris[Q.Tris[0]].C[SideOf(Tris[Q.Tris[0]], To)]].Was });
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
			Most = Stop;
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
		TArray<FVector3f> Bellies(float Up) const
		{
			TArray<FVector3f> Out; TArray<float> Sum, Weight;
			Out.SetNumZeroed(Points.Num()); Sum.SetNumZeroed(Points.Num()); Weight.SetNumZeroed(Points.Num());
			for (const FTri& T : Tris)
			{
				if (T.bGone) continue;
				for (int32 k = 0; k < 3; ++k) Out[PointOf(T.C[k])] += Corners[T.C[k]].Out;
				for (const int32 M : T.Marks)
				{
					if (Marks[M].Corner == INDEX_NONE) continue;
					const FCorner& Old = Corners[Marks[M].Corner];
					const FVector3f P = Points[Old.Point].At, S = Closest(P, At(T.C[0]), At(T.C[1]), At(T.C[2]));
					const float Off = (P - At(T.C[0]) * S.X - At(T.C[1]) * S.Y - At(T.C[2]) * S.Z) | (Corners[T.C[0]].Out * S.X + Corners[T.C[1]].Out * S.Y + Corners[T.C[2]].Out * S.Z).GetSafeNormal();
					for (int32 k = 0; k < 3; ++k) { Sum[PointOf(T.C[k])] += Off * S[k]; Weight[PointOf(T.C[k])] += S[k]; }
				}
			}
			for (int32 i = 0; i < Out.Num(); ++i) Out[i] = Out[i].GetSafeNormal() * (Weight[i] > 0 ? FMath::Clamp(Sum[i] / Weight[i], -Up, Up) : 0.f);
			return Out;
		}

		void Write(const FMeshDescription& Full, FMeshDescription& Out, float Stop) const
		{
			const TArray<FVector3f> Belly = Bellies(bKeepOwn && Stop < Fine ? 0.f : Stop * .5f);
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
				Out.CreateTriangle(Groups[T.Slot], Three);
			}
		}

		/** The same for a model with bones. Out starts as the full model, so that bones and everything else a point carries stay as they are. */
		void WriteBones(FMeshDescription& Out, float Stop) const
		{
			const TArray<FVector3f> Belly = Bellies(Stop < Fine ? 0.f : Stop * .5f);
			TArray<FPolygonID> Before;
			for (const FPolygonID P : Out.Polygons().GetElementIDs()) Before.Add(P);
			FSkeletalMeshAttributes To(Out);
			const int32 Maps = To.GetVertexInstanceUVs().GetNumChannels();
			TMap<int32, FVertexInstanceID> NewCorners;
			TSet<int32> Placed;
			for (const FTri& T : Tris)
			{
				if (T.bGone) continue;
				FVertexInstanceID Three[3];
				for (int32 k = 0; k < 3; ++k)
				{
					if (const FVertexInstanceID* Known = NewCorners.Find(T.C[k])) { Three[k] = *Known; continue; }
					const FCorner& C = Corners[T.C[k]];
					const FVertexID V = Points[C.Point].Was;
					bool bPlaced = false; Placed.Add(C.Point, &bPlaced);
					if (!bPlaced) To.GetVertexPositions()[V] = Points[C.Point].At + Belly[C.Point];
					const FVertexInstanceID N = Out.CreateVertexInstance(V);
					To.GetVertexInstanceNormals()[N] = C.Out;
					To.GetVertexInstanceTangents()[N] = To.GetVertexInstanceTangents()[C.Was];
					To.GetVertexInstanceBinormalSigns()[N] = To.GetVertexInstanceBinormalSigns()[C.Was];
					To.GetVertexInstanceColors()[N] = To.GetVertexInstanceColors()[C.Was];
					for (int32 m = 0; m < Maps; ++m) To.GetVertexInstanceUVs().Set(N, m, m == 0 ? C.Paint : To.GetVertexInstanceUVs().Get(C.Was, m));
					Three[k] = NewCorners.Add(T.C[k], N);
				}
				Out.CreateTriangle(FPolygonGroupID(T.Slot), Three);
			}
			Out.DeletePolygons(Before);
			FElementIDRemappings Same;
			Out.Compact(Same);
		}
	};
}
#endif

TArray<int32> ULighterTools::Lighten(UStaticMesh* Mesh, const TArray<float>& Off, float Dots, bool bStiff)
{
	TArray<int32> Out;
#if WITH_EDITOR
	const FMeshDescription* Source = Mesh ? Mesh->GetMeshDescription(0) : nullptr;
	if (!Source) return Out;
	const FMeshDescription Full = *Source;
	FThinner Work;
	TBitArray<> Skip;
	TUniquePtr<FShape> Shape;
	if (bStiff)
	{
		Shape = MakeUnique<FShape>(Full, [Mesh](FName Slot) -> const UMaterialInterface*
		{
			const FStaticMaterial* Look = Mesh->GetStaticMaterials().FindByPredicate([Slot](const FStaticMaterial& M) { return M.ImportedMaterialSlotName == Slot; });
			return Look ? Look->MaterialInterface.Get() : nullptr;
		});
		Skip = Unseen(*Shape, .5f);
		UE_LOG(LogTemp, Display, TEXT("WB: %s: nobody can see %d of %d triangles"), *Mesh->GetName(), Skip.CountSetBits(), Full.Triangles().Num());
	}
	if (!Work.Read(Full, bStiff, Skip)) return Out;
	if (Shape) Work.Layers(*Shape);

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

TArray<int32> ULighterTools::LightenPerson(USkeletalMesh* Mesh, const TArray<UAnimSequence*>& Clips, const TArray<float>& Off, float Dots)
{
	TArray<int32> Out;
#if WITH_EDITOR
	FMeshDescription Full;
	if (!Mesh || !Mesh->CloneMeshDescription(0, Full) || Clips.IsEmpty()) return Out;
	const FMoves Moves(Full, *Mesh, Clips);
	if (Moves.At.IsEmpty()) return Out;
	const auto PaintOf = [Mesh](FName Slot) -> const UMaterialInterface*
	{
		const TArray<FSkeletalMaterial>& Looks = Mesh->GetMaterials();
		const FSkeletalMaterial* Look = Looks.FindByPredicate([Slot](const FSkeletalMaterial& M) { return M.ImportedMaterialSlotName == Slot || M.MaterialSlotName == Slot; });
		return Look ? Look->MaterialInterface.Get() : Looks.Num() == 1 ? Looks[0].MaterialInterface.Get() : nullptr;
	};
	// Left out is only what is hidden all the time, whatever the arms and legs do.
	TBitArray<> Skip;
	constexpr int32 Looks = 10;
	for (int32 n = 0; n < Looks; ++n)
	{
		// The first and the last moment of a loop are the same, so the middle comes early.
		Skip = Unseen(FShape(Full, PaintOf, Moves.At[(n * 3 % Looks) * (Moves.At.Num() - 1) / (Looks - 1)]), .5f, Skip, n > 1);
	}
	UE_LOG(LogTemp, Display, TEXT("WB: %s: nobody can see %d of %d triangles in %d moments"), *Mesh->GetPathName(), Skip.CountSetBits(), Full.Triangles().Num(), Moves.At.Num());
	FThinner Work;
	Work.Flush = 2.5f; // a badge or a pair of glasses is most of what somebody looks like from 30 m away
	if (!Work.Read(Full, true, Skip, &Moves)) return Out;
	Work.Layers(FShape(Full, PaintOf));

	FScopedSkeletalMeshPostEditChange Whole(Mesh);
	Mesh->PreEditChange(nullptr);
	Mesh->Modify();
	FSkeletalMeshModel* Models = Mesh->GetImportedModel();
	while (Models->LODModels.Num() > 1) Models->LODModels.RemoveAt(Models->LODModels.Num() - 1);
	Mesh->SetNumSourceModels(1);
	Out.Add(Full.Triangles().Num());
	const float Radius = float(Mesh->GetBounds().SphereRadius);
	const FSkeletalMeshBuildSettings Same = Mesh->GetLODInfo(0)->BuildSettings;
	float Before = 8.f;
	for (const float Cm : Off)
	{
		Work.Thin(Cm);
		if (Work.Left < Few) break;
		if (Work.Left > Out.Last() * (1.f - Worth)) continue;
		FMeshDescription Lighter = Full;
		Work.WriteBones(Lighter, Cm);
		const int32 Count = Lighter.Triangles().Num();
		const int32 Lod = Models->LODModels.Num();
		FSkeletalMeshLODInfo& Info = Mesh->AddSourceModel(false);
		Info.BuildSettings = Same;
		Info.BuildSettings.bRecomputeNormals = false;
		Info.ReductionSettings.NumOfTrianglesPercentage = Info.ReductionSettings.NumOfVertPercentage = 1.f;
		Info.ReductionSettings.MaxDeviationPercentage = 0.f;
		// On a screen 1440 dots high, so many cm are so many dots from where the whole model is this much of its height.
		Before = FMath::Min(2.f * Radius * Dots / (Cm * 1440.f), Before * .95f);
		Info.ScreenSize = Before;
		Info.LODHysteresis = Before * .05f;
		Models->LODModels.Add(new FSkeletalMeshLODModel);
		Mesh->CreateMeshDescription(Lod, MoveTemp(Lighter));
		Mesh->CommitMeshDescription(Lod);
		Out.Add(Count);
	}
	Mesh->MarkPackageDirty();
#endif
	return Out;
}
