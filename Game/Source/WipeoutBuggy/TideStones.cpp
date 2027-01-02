// A rock is what is left of a block when some flat cuts have gone through it, with every edge cut once more so that it catches the light.
#include "TideStones.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "PlainMesh.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/ConvexElem.h"
#include "StaticMeshResources.h"

namespace TideStonesLocal
{
	struct FCut { FVector N; double D; bool bEdge; };
	struct FFace { TArray<FVector> Round; int32 Cut; };

	/** The corners of each cut's face, in order. */
	TArray<FFace> Faces(const TArray<FCut>& Cuts)
	{
		TArray<FFace> Out;
		for (int32 I = 0; I < Cuts.Num(); ++I)
		{
			const FVector N = Cuts[I].N, U = (FMath::Abs(N.Z) < .9 ? FVector::UpVector ^ N : FVector::ForwardVector ^ N).GetSafeNormal(), V = N ^ U, C = N * Cuts[I].D;
			TArray<FVector> P = { C - U * 900 - V * 900, C + U * 900 - V * 900, C + U * 900 + V * 900, C - U * 900 + V * 900 };
			for (int32 K = 0; K < Cuts.Num() && P.Num() > 2; ++K)
			{
				if (K == I) continue;
				TArray<FVector> Q;
				for (int32 J = 0; J < P.Num(); ++J)
				{
					const FVector A = P[J], B = P[(J + 1) % P.Num()]; const double Da = (A | Cuts[K].N) - Cuts[K].D, Db = (B | Cuts[K].N) - Cuts[K].D;
					if (Da <= 0) Q.Add(A);
					if ((Da < 0 && Db > 0) || (Da > 0 && Db < 0)) Q.Add(A + (B - A) * (Da / (Da - Db)));
				}
				P = MoveTemp(Q);
			}
			if (P.Num() > 2) Out.Add({ P, I });
		}
		return Out;
	}

	/** The same stone twice: with worn edges from close up, and only its big faces from far away. */
	struct FPicture
	{
		FPlainMesh Mesh;
		FPicture() { Mesh.Triangles.SetNum(1); }

		uint32 Corner(const FVector& P, const FVector& N, FLinearColor C)
		{
			const FVector T = (FMath::Abs(N.X) < .9 ? N ^ FVector::ForwardVector : N ^ FVector::RightVector).GetSafeNormal();
			FStaticMeshBuildVertex& V = Mesh.Corners.AddDefaulted_GetRef();
			V.Position = FVector3f(P); V.TangentX = FVector3f(T); V.TangentZ = FVector3f(N); V.TangentY = FVector3f::CrossProduct(V.TangentZ, V.TangentX).GetSafeNormal();
			C.A = 1.f; V.Color = C.ToFColor(true); V.UVs[0] = FVector2f(P.X * .01f, P.Y * .01f + P.Z * .013f);
			return Mesh.Corners.Num() - 1;
		}
	};

	struct FBuild
	{
		FPicture Close, Away; TArray<TArray<FVector>> Hulls;
		FLinearColor Low, High, Cap; bool bCap = false; FRandomStream Dice;

		/** One block. Soft is how wide its edges are cut, in cm. */
		void Block(const TArray<FCut>& Rough, double Soft, const FVector& Foot, const FQuat& Lean, double Tall)
		{
			TArray<FCut> Cuts = Rough; const TArray<FFace> Plain = Faces(Rough);
			// Where two faces share an edge, a narrow third one goes along it.
			for (int32 A = 0; A < Plain.Num(); ++A) for (int32 B = A + 1; B < Plain.Num(); ++B)
			{
				int32 Shared = 0; double Reach = 0;
				const FCut& Ca = Rough[Plain[A].Cut]; const FCut& Cb = Rough[Plain[B].Cut];
				for (const FVector& P : Plain[A].Round) if (FMath::Abs((P | Cb.N) - Cb.D) < .01) { ++Shared; Reach = FMath::Max(Reach, P | (Ca.N + Cb.N).GetSafeNormal()); }
				if (Shared < 2 || (Ca.N | Cb.N) > .93) continue;
				Cuts.Add({ (Ca.N + Cb.N).GetSafeNormal(), Reach - Soft * (1. - (Ca.N | Cb.N)) * .6, true });
			}
			TArray<FVector>& Hull = Hulls.AddDefaulted_GetRef();
			const auto Show = [&](FPicture& On, const FFace& F, bool bFar)
			{
				const FCut& Cut = Cuts[F.Cut]; const FVector N = Lean.RotateVector(Cut.N);
				const float Own = Dice.FRandRange(-.16f, .16f), Flat = bCap ? FMath::SmoothStep(.5, .8, N.Z) : 0.f;
				const auto Dye = [&](const FVector& P, float More)
				{
					const float Up = FMath::Clamp(P.Z / FMath::Max(Tall, 1.), -1., 1.);
					FLinearColor C = FMath::Lerp(Low, High, FMath::Clamp(.42f + .36f * Up + .22f * float(N.Z) + Own + More + (Cut.bEdge ? .3f : 0.f), 0.f, 1.f));
					if (Cut.bEdge) C = C * 1.12f;
					C = FMath::Lerp(C, Cap, Flat);
					C = C * FMath::Lerp(.62f, 1.f, FMath::SmoothStep(-1.f, -.1f, Up)); // the foot lies in the shade of everything around it
					return FLinearColor(C.GetClamped().ToFColor(false)); // one step deeper than written, like the ground
				};
				FVector Mid = FVector::ZeroVector; for (const FVector& P : F.Round) Mid += P / F.Round.Num();
				TArray<uint32> Ring;
				for (const FVector& P : F.Round)
				{
					FVector Bend = Cut.N;
					// The narrow faces turn from one neighbour to the other, so that an edge looks worn and not cut.
					if (Cut.bEdge) for (const FCut& Near : Rough) if (FMath::Abs((P | Near.N) - Near.D) < .05) { Bend = (Cut.N + Near.N * 1.5).GetSafeNormal(); break; }
					const FVector Q = Foot + Lean.RotateVector(P); Ring.Add(On.Corner(Q, Lean.RotateVector(Bend), Dye(Q, 0.f))); if (!bFar) Hull.Add(Q);
				}
				if (Cut.bEdge || bFar) { for (int32 K = 1; K + 1 < Ring.Num(); ++K) On.Mesh.Triangles[0].Append({ Ring[0], Ring[K + 1], Ring[K] }); return; }
				const FVector Q = Foot + Lean.RotateVector(Mid); const uint32 M = On.Corner(Q, N, Dye(Q, Dice.FRandRange(-.14f, .1f)));
				for (int32 K = 0; K < Ring.Num(); ++K) On.Mesh.Triangles[0].Append({ M, Ring[(K + 1) % Ring.Num()], Ring[K] });
			};
			for (const FFace& F : Faces(Cuts)) Show(Close, F, false);
			for (const FFace& F : Plain) Show(Away, F, true);
		}
	};

	FLinearColor Ink(uint32 C) { return FLinearColor(FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)).ToFColor(false)); } // as deep as the rocks

	/** Makes smooth things: turned on a lathe, sheets and boxes. Round is how many corners a turned one has on the way round. */
	struct FShaper
	{
		FPicture& On; int32 Round;
		struct FRing { double Z, Wide, Deep; };

		void Tri(const FTransform& T, const FVector (&P)[3], const FVector (&N)[3], const FLinearColor& C)
		{
			uint32 V[3]; for (int32 I = 0; I < 3; ++I) V[I] = On.Corner(T.TransformPosition(P[I]), T.TransformVectorNoScale(N[I]), C);
			const bool bTurned = (((P[1] - P[0]) ^ (P[2] - P[0])) | (N[0] + N[1] + N[2])) > 0;
			On.Mesh.Triangles[0].Append({ V[0], V[bTurned ? 2 : 1], V[bTurned ? 1 : 2] });
		}
		void Quad(const FTransform& T, const FVector& A, const FVector& B, const FVector& C, const FVector& D, const FVector& N, const FLinearColor& Dye) { Tri(T, { A, B, C }, { N, N, N }, Dye); Tri(T, { A, C, D }, { N, N, N }, Dye); }
		/** A shell around the Z axis from the first ring to the last, which has a lid. Square 2 is round, more has flatter sides. */
		void Turned(const FTransform& T, TConstArrayView<FRing> R, double Square, const FLinearColor& C, bool bInside = false)
		{
			const auto At = [&](int32 I, int32 K)
			{
				const double A = 2. * PI * K / Round, X = FMath::Cos(A), Y = FMath::Sin(A), Far = FMath::Pow(FMath::Pow(FMath::Abs(X), Square) + FMath::Pow(FMath::Abs(Y), Square), -1. / Square);
				return FVector(X * Far * R[I].Wide, Y * Far * R[I].Deep, R[I].Z);
			};
			const auto Out = [&](int32 I, int32 K) { const FVector Side = At(I, K + 1) - At(I, K - 1), Up = At(FMath::Min(I + 1, R.Num() - 1), K) - At(FMath::Max(I - 1, 0), K); return (Side ^ Up).GetSafeNormal() * (bInside ? -1. : 1.); };
			for (int32 K = 0; K < Round; ++K)
			{
				for (int32 I = 0; I + 1 < R.Num(); ++I)
				{
					Tri(T, { At(I, K), At(I, K + 1), At(I + 1, K + 1) }, { Out(I, K), Out(I, K + 1), Out(I + 1, K + 1) }, C);
					Tri(T, { At(I, K), At(I + 1, K + 1), At(I + 1, K) }, { Out(I, K), Out(I + 1, K + 1), Out(I + 1, K) }, C);
				}
				const int32 Top = R.Num() - 1; const FVector Up = FVector::UpVector; Tri(T, { FVector(0, 0, R[Top].Z), At(Top, K), At(Top, K + 1) }, { Up, Up, Up }, C);
			}
		}
		void Ball(const FTransform& T, double R, const FLinearColor& C)
		{
			TArray<FRing> Rings; for (int32 K = 0; K <= 7; ++K) { const double A = -PI * .5 + PI * (K + .15) / 7.3; Rings.Add({ FMath::Sin(A) * R, FMath::Cos(A) * R, FMath::Cos(A) * R }); }
			Turned(T, Rings, 2., C);
		}
		/** A box with slightly cut edges, around its middle. */
		void Box(const FTransform& T, const FVector& Half, double Soft, const FLinearColor& C)
		{
			Turned(T, { { -Half.Z, Half.X - Soft, Half.Y - Soft }, { -Half.Z + Soft, Half.X, Half.Y }, { Half.Z - Soft, Half.X, Half.Y }, { Half.Z, Half.X - Soft, Half.Y - Soft } }, 9., C);
		}
	};
	FTransform Stood(const FVector& At, double Pitch = 0., double Yaw = 0., double Roll = 0.) { return FTransform(FRotator(Pitch, Yaw, Roll), At); }

	/** A bottle of sunscreen, 3 m high and leaning a little, with a dollop next to it. */
	void Lotion(FShaper S)
	{
		const FTransform Lean(FQuat(FVector(1, 0, 0), FMath::DegreesToRadians(30.)) * FQuat(FVector(0, 1, 0), FMath::DegreesToRadians(-12.)));
		const FLinearColor Orange = Ink(0xffa02c), White = Ink(0xfffaf0), Sunny = Ink(0xffe04a), Teal = Ink(0x40c8c0), Cream = Ink(0xfff2d8);
		S.Turned(Lean, { { -60, 66, 38 }, { -8, 70, 41 }, { 90, 70, 41 }, { 178, 69, 40 }, { 196, 63, 37 }, { 208, 50, 32 }, { 214, 36, 28 }, { 217, 30, 26 } }, 3.2, Orange);
		S.Turned(Lean, { { 214, 37, 31 }, { 258, 33, 28 }, { 266, 30, 25 }, { 270, 24, 20 } }, 2.4, White);
		// The label on both sides: a cream sheet with a sun and two waves
		for (const double Side : { -1., 1. })
		{
			const auto Spot = [&](double X, double Z, double Above) { return FVector(X, Side * (41. * FMath::Pow(1. - FMath::Pow(FMath::Abs(X) / 70., 3.2), 1. / 3.2) + Above), Z); };
			const FVector N(0, Side, 0);
			const auto Sheet = [&](TFunctionRef<double(double)> From, TFunctionRef<double(double)> To, double Above, const FLinearColor& C)
			{
				for (int32 K = 0; K < 12; ++K) { const double A = -54. + 9. * K, B = A + 9.; S.Quad(Lean, Spot(A, From(A), Above), Spot(B, From(B), Above), Spot(B, To(B), Above), Spot(A, To(A), Above), N, C); }
			};
			Sheet([](double) { return 22.; }, [](double) { return 166.; }, 1.2, Cream);
			Sheet([](double) { return 22.; }, [](double X) { return 50. + 5. * FMath::Sin(X * .14); }, 2.2, Teal);
			Sheet([](double X) { return 56. + 5. * FMath::Sin(X * .14); }, [](double X) { return 64. + 5. * FMath::Sin(X * .14); }, 2.2, Orange);
			for (int32 K = 0; K < 24; ++K)
			{
				const auto Ray = [&](double A, double R) { return Spot(FMath::Cos(A) * R, 114. + FMath::Sin(A) * R, 2.6); };
				const double A = 2. * PI * K / 24., B = A + 2. * PI / 24.;
				S.Tri(Lean, { Ray(0, 0), Ray(A, 24), Ray(B, 24) }, { N, N, N }, Sunny);
				if (K % 2 == 0) S.Tri(Lean, { Ray(A - .02, 29), Ray(B + .02, 29), Ray((A + B) * .5, 44) }, { N, N, N }, Orange);
			}
		}
		S.Turned(Stood(FVector(104, 52, 0)), { { -12, 50, 50 }, { 4, 54, 54 }, { 16, 46, 46 }, { 20, 34, 34 }, { 30, 37, 37 }, { 40, 28, 28 }, { 43, 18, 18 }, { 52, 19, 19 }, { 62, 9, 9 }, { 72, 2, 2 } }, 2., White);
	}

	/** The binoculars of a viewpoint, the kind that wants a coin. They look towards +Y and a little down. */
	void Binoculars(FShaper S)
	{
		const FLinearColor Teal = Ink(0x3cb8b0), Dark = Ink(0x2c5a78), Cream = Ink(0xfff2d8), Glass = Ink(0x9ce8ff), Shine = Ink(0xffffff), Gold = Ink(0xffc83c), Red = Ink(0xf0583c);
		S.Turned(Stood(FVector::ZeroVector), { { -60, 62, 62 }, { 8, 60, 60 }, { 18, 54, 54 }, { 22, 30, 30 }, { 40, 20, 20 }, { 128, 17, 17 }, { 134, 27, 27 }, { 146, 27, 27 } }, 2., Dark);
		S.Turned(Stood(FVector::ZeroVector), { { 18, 56, 56 }, { 25, 54, 54 }, { 27, 46, 46 } }, 2., Cream);
		const FTransform Head = Stood(FVector(0, 0, 190), 0, 0, 14.); const auto In = [&](const FTransform& T) { return T * Head; };
		S.Box(In(Stood(FVector(0, -8, -4))), FVector(40, 42, 34), 7, Teal);
		for (const double Side : { -1., 1. })
		{
			// The lathe's axis lies along +Y
			const FTransform Tube(FQuat::FindBetweenNormals(FVector::UpVector, FVector::RightVector), FVector(Side * 44., 0, 8));
			S.Turned(In(Tube), { { -78, 16, 16 }, { -74, 24, 24 }, { -62, 25, 25 }, { -56, 30, 30 }, { -20, 36, 36 }, { 46, 42, 42 }, { 52, 42, 42 } }, 2., Teal);
			S.Turned(In(Tube), { { 50, 49, 49 }, { 54, 52, 52 }, { 70, 52, 52 }, { 74, 49, 49 } }, 2., Cream);
			S.Turned(In(Tube), { { 73, 43, 43 }, { 75.5, 42, 42 } }, 2., Glass);
			S.Turned(In(Tube), { { -84, 20, 20 }, { -76, 22, 22 } }, 2., Dark);
			S.Turned(In(FTransform(Tube.GetRotation(), FVector(Side * 44. - 14., 0, 24))), { { 75, 9, 9 }, { 77, 9, 9 } }, 2., Shine);
			S.Turned(In(FTransform(Tube.GetRotation(), FVector(Side * 44., 0, 8))), { { -6, 41, 41 }, { 4, 42, 42 } }, 2., Gold);
		}
		// Where the coin goes in
		S.Box(In(Stood(FVector(0, 36, -12))), FVector(20, 12, 22), 4, Red);
		S.Box(In(Stood(FVector(0, 49, -6))), FVector(3, 2, 11), .6, Dark);
		S.Turned(In(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector::RightVector), FVector(0, 0, 62))), { { 30, 24, 24 }, { 33, 26, 26 }, { 37, 26, 26 }, { 40, 24, 24 } }, 2., Gold);
	}

	/** A bucket full of suds, with a brush in it and a sponge next to it. */
	void Suds(FShaper S, FRandomStream& Dice)
	{
		const FLinearColor Blue = Ink(0x3c9cf0), Pale = Ink(0xbfe8ff), Foam = Ink(0xffffff), Wood = Ink(0xf0b468), Hair = Ink(0xfff0c8), Yellow = Ink(0xffdc3c), Pink = Ink(0xff8cb0);
		const FTransform Foot = Stood(FVector::ZeroVector, 0, 0, 7.);
		S.Turned(Foot, { { -40, 66, 66 }, { 0, 70, 70 }, { 8, 71, 71 }, { 130, 92, 92 } }, 2., Blue);
		S.Turned(Foot, { { 52, 79.5, 79.5 }, { 54, 82, 82 }, { 72, 85, 85 }, { 74, 82.5, 82.5 } }, 2., Foam);
		S.Turned(Foot, { { 126, 96, 96 }, { 130, 100, 100 }, { 138, 100, 100 }, { 141, 95, 95 } }, 2., Blue);
		for (int32 K = 0; K < 26; ++K)
		{
			const double A = K * 137.5 * PI / 180., R = 84. * FMath::Sqrt((K + .5) / 26.), Big = Dice.FRandRange(17, 31) * (1.25 - R / 190.);
			S.Ball(Stood(FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 146. + (84. - R) * .32)) * Foot, Big, K % 5 == 2 ? Pale : Foam);
		}
		// Suds that ran over, down to the water
		for (int32 K = 0; K < 15; ++K) { const double T = K / 14., A = 1.2 + .5 * FMath::Sin(K * 2.1); S.Ball(Stood(FVector(FMath::Cos(A) * (98. - 14. * T + 40. * FMath::Max(0., T - .8) * 5.), FMath::Sin(A) * (98. - 14. * T + 40. * FMath::Max(0., T - .8) * 5.), 138. - 134. * T)) * Foot, Dice.FRandRange(17, 26) + 7. * FMath::Square(T), K % 4 == 1 ? Pale : Foam); }
		const FTransform Brush = Stood(FVector(-38, -10, 186), 0, 0, -16.) * Stood(FVector::ZeroVector, 24, 0, 0);
		S.Box(Stood(FVector(0, 0, 40)) * Brush, FVector(13, 9, 74), 5, Wood);
		S.Box(Stood(FVector(0, 0, 122)) * Brush, FVector(24, 13, 40), 6, Wood);
		for (int32 K = 0; K < 12; ++K) S.Box(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector::RightVector), FVector(K % 3 * 15. - 15., 22, 94. + K / 3 * 18.)) * Brush, FVector(6.5, 8, 13), 2, Hair);
		S.Box(Stood(FVector(138, 34, 16), 0, 24, 8), FVector(54, 34, 20), 9, Yellow);
		S.Box(Stood(FVector(138, 34, 40), 0, 24, 8), FVector(54, 34, 7), 3, Pink);
	}

	/** A lemon squeezer full of juice, with half a lemon leaning on it and a whole one floating next to it. */
	void Squeezer(FShaper S)
	{
		const FLinearColor Green = Ink(0x58d0b8), Pale = Ink(0xc8fff0), Juice = Ink(0xffe868), Peel = Ink(0xffd21c), Pith = Ink(0xfffbe0), Flesh = Ink(0xffe23c), Leaf = Ink(0x4cb848), Stem = Ink(0x8a6a3c);
		const FTransform Foot = Stood(FVector::ZeroVector, 0, 0, 6.);
		S.Turned(Foot, { { -50, 60, 60 }, { -6, 64, 64 }, { 10, 84, 84 }, { 34, 100, 100 }, { 62, 108, 108 } }, 2., Green);
		S.Turned(Foot, { { 58, 109, 109 }, { 62, 114, 114 }, { 70, 114, 114 }, { 74, 109, 109 } }, 2., Pale);
		S.Turned(Foot, { { 74, 101, 101 }, { 75.5, 100, 100 } }, 2., Juice);
		// The cone in the middle, with ridges from its foot to its tip
		const int32 Ridges = 9, Steps = Ridges * (S.Round > 20 ? 6 : 4), Floors = 7;
		const auto Cone = [&](int32 I, int32 K)
		{
			const double Up = double(I) / Floors, A = 2. * PI * K / Steps, Wide = 60. * FMath::Pow(1. - Up * .96, .62) * (1. + .15 * FMath::Cos(A * Ridges));
			return FVector(FMath::Cos(A) * Wide, FMath::Sin(A) * Wide, 72. + 118. * Up);
		};
		for (int32 I = 0; I < Floors; ++I) for (int32 K = 0; K < Steps; ++K)
		{
			const auto N = [&](int32 F, int32 C) { return ((Cone(F, C + 1) - Cone(F, C - 1)) ^ (Cone(FMath::Min(F + 1, Floors), C) - Cone(FMath::Max(F - 1, 0), C))).GetSafeNormal(); };
			S.Tri(Foot, { Cone(I, K), Cone(I, K + 1), Cone(I + 1, K + 1) }, { N(I, K), N(I, K + 1), N(I + 1, K + 1) }, Green);
			S.Tri(Foot, { Cone(I, K), Cone(I + 1, K + 1), Cone(I + 1, K) }, { N(I, K), N(I + 1, K + 1), N(I + 1, K) }, Green);
		}
		S.Ball(Stood(FVector(0, 0, 189)) * Foot, 9, Pale);
		// The handle: a ring that lies flat
		for (int32 K = 0; K < 9; ++K)
		{
			const double A = FMath::DegreesToRadians(-112. + 28. * K); const FVector At(-136. - 34. * FMath::Cos(A), 34. * FMath::Sin(A), 58);
			S.Ball(Stood(At) * Foot, 15, Green);
		}
		// Half a lemon: its cut side looks up and to the camera
		const FTransform Half(FQuat::FindBetweenNormals(FVector::UpVector, FVector(-.12, .68, .72).GetSafeNormal()), FVector(-34, 146, 44));
		S.Turned(Half, { { -74, 6, 6 }, { -66, 15, 15 }, { -56, 34, 34 }, { -36, 56, 56 }, { -14, 67, 67 }, { 0, 70, 70 } }, 2., Peel);
		S.Turned(Half, { { -1, 69, 69 }, { 1, 66, 66 } }, 2., Pith);
		for (int32 K = 0; K < 9; ++K)
		{
			const double A = 2. * PI * K / 9., Wide = PI / 9. - .075; const FVector Up = FVector::UpVector, Mid(FMath::Cos(A) * 9., FMath::Sin(A) * 9., 2.5);
			const auto Edge = [&](double B, double R) { return FVector(FMath::Cos(A + B) * R, FMath::Sin(A + B) * R, 2.5); };
			S.Tri(Half, { Mid, Edge(-Wide, 52), Edge(-Wide * .5, 58) }, { Up, Up, Up }, Flesh); S.Tri(Half, { Mid, Edge(-Wide * .5, 58), Edge(Wide * .5, 58) }, { Up, Up, Up }, Flesh); S.Tri(Half, { Mid, Edge(Wide * .5, 58), Edge(Wide, 52) }, { Up, Up, Up }, Flesh);
		}
		// A whole one, on its side
		const FTransform Whole(FQuat::FindBetweenNormals(FVector::UpVector, FVector(.86, .42, .28).GetSafeNormal()), FVector(128, 78, 22));
		S.Turned(Whole, { { -84, 7, 7 }, { -76, 15, 15 }, { -64, 31, 31 }, { -42, 50, 50 }, { -14, 59, 59 }, { 14, 59, 59 }, { 42, 50, 50 }, { 62, 31, 31 }, { 72, 17, 17 }, { 80, 11, 11 } }, 2., Peel);
		S.Turned(Whole, { { 78, 5, 5 }, { 94, 4, 4 } }, 2., Stem);
		S.Turned(Stood(FVector(0, 0, 86)) * Stood(FVector::ZeroVector, 0, 40, 0) * Whole, { { -2, 2, 2 }, { 0, 4, 4 } }, 2., Stem);
		S.Turned(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector(.1, .9, .42).GetSafeNormal()), FVector(206, 116, 48)), { { 0, 3, 3 }, { 14, 17, 5 }, { 32, 22, 5 }, { 52, 14, 4 }, { 66, 2, 2 } }, 2., Leaf);
	}

	/** Where the fruit hangs in the three citrus trees, as art/plants/source/canopy.py puts it there. */
	const FVector3f Hanging[3][34] = {
		{ { 190,-5,425 }, { 309,-37,341 }, { 327,36,397 }, { 305,-86,468 }, { 105,-98,466 }, { 174,-195,364 }, { 250,-155,401 }, { 132,-241,488 }, { -64,-112,393 }, { -131,-236,316 }, { -25,-262,350 }, { -199,-212,412 }, { -169,-66,458 }, { -280,-87,363 }, { -256,-158,421 }, { -313,-44,502 }, { -155,48,461 }, { -262,112,374 }, { -299,51,401 }, { -245,162,473 }, { -49,138,403 }, { -89,270,328 }, { -189,242,371 }, { -22,283,432 }, { 100,119,411 }, { 171,188,306 }, { 103,240,362 }, { 236,170,453 }, { -49,-47,567 }, { -154,-148,478 }, { -53,62,599 }, { -101,167,519 }, { 71,-3,564 }, { 198,-10,462 } },
		{ { 143,-72,453 }, { 237,-165,360 }, { 305,-101,421 }, { 199,-211,500 }, { -24,-120,467 }, { -52,-231,364 }, { 35,-248,402 }, { -121,-239,489 }, { -151,-83,415 }, { -283,-149,339 }, { -216,-220,372 }, { -321,-98,434 }, { -171,27,453 }, { -288,82,347 }, { -330,4,412 }, { -278,140,503 }, { -64,116,467 }, { -106,240,368 }, { -193,209,398 }, { -46,273,481 }, { 94,120,463 }, { 182,234,384 }, { 86,278,429 }, { 241,200,493 }, { 175,46,425 }, { 283,50,323 }, { 277,125,378 }, { 314,2,466 }, { -92,-6,583 }, { -238,-26,495 }, { 16,93,565 }, { 90,209,480 }, { 58,-53,568 }, { 157,-125,455 } },
		{ { 52,-116,450 }, { 62,-230,368 }, { 161,-218,422 }, { -1,-243,492 }, { -148,-98,394 }, { -261,-178,281 }, { -190,-240,323 }, { -335,-146,418 }, { -186,19,417 }, { -317,51,355 }, { -328,-22,382 }, { -303,99,432 }, { -112,114,435 }, { -164,230,329 }, { -270,197,393 }, { -103,266,485 }, { 87,129,448 }, { 158,230,355 }, { 69,261,384 }, { 231,216,460 }, { 184,66,457 }, { 314,105,393 }, { 267,170,429 }, { 339,60,482 }, { 163,-76,447 }, { 250,-157,342 }, { 327,-105,398 }, { 220,-208,489 }, { -115,51,568 }, { -226,104,492 }, { 66,41,581 }, { 236,89,498 }, { 9,-93,558 }, { 26,-196,440 } } };
	/** Lemons for a tree that came with oranges: one over each of them, and a little bigger. */
	void Lemons(FShaper S, int32 Tree)
	{
		const FLinearColor Peel = Ink(0xffdc28); const bool bFine = S.Round > 20; S.Round = bFine ? 7 : 5;
		for (const FVector3f& At : Hanging[Tree])
		{
			const FTransform T = Stood(FVector(At) - FVector(0, 0, 5), FMath::Fmod(At.X, 16.), 0, FMath::Fmod(At.Y, 16.));
			if (bFine) S.Turned(T, { { -56, 5, 5 }, { -45, 15, 15 }, { -20, 35, 35 }, { 14, 36, 36 }, { 38, 18, 18 }, { 46, 6, 6 } }, 2., Peel);
			else S.Turned(T, { { -54, 5, 5 }, { -16, 39, 39 }, { 16, 39, 39 }, { 46, 6, 6 } }, 2., Peel);
		}
	}

	/** Everything that isn't a stone. Which: 0 sunscreen, 1 binoculars, 2 suds, 3 a lemon squeezer, 10 to 12 the lemons of a tree. */
	void Giant(FPicture& On, int32 Which, int32 Round)
	{
		FRandomStream Dice(77); const FShaper S{ On, Round };
		if (Which >= 10) Lemons(S, Which - 10); else if (Which == 0) Lotion(S); else if (Which == 1) Binoculars(S); else if (Which == 3) Squeezer(S); else Suds(S, Dice);
	}
}
using namespace TideStonesLocal;

UStaticMesh* TideGround::CutStone(UObject* Owner, EStone Kind, int32 Which, uint32 Low, uint32 High, uint32 Cap, bool bWall)
{
	const auto Hex = [](uint32 C) { return FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)); };
	FBuild B; B.Low = Hex(Low); B.High = Hex(High); B.Cap = Hex(Cap); B.bCap = Cap != 0; B.Dice.Initialize(7700 + 31 * int32(Kind) + Which);
	FRandomStream& Dice = B.Dice; const auto Any = [&Dice](double A, double C) { return double(Dice.FRandRange(float(A), float(C))); };
	const auto Around = [](double Degrees, double Up) { const double A = FMath::DegreesToRadians(Degrees); return FVector(FMath::Cos(A), FMath::Sin(A), Up).GetSafeNormal(); };
	TArray<FCut> Cuts;
	if (Kind == EStone::Giant)
	{
		Giant(B.Close, Which, 28); Giant(B.Away, Which, 16);
		FBox Size(ForceInit); for (const FStaticMeshBuildVertex& V : B.Away.Mesh.Corners) Size += FVector(V.Position);
		TArray<FVector>& Hull = B.Hulls.AddDefaulted_GetRef(); for (int32 I = 0; I < 8; ++I) Hull.Add(FVector(I & 1 ? Size.Max.X : Size.Min.X, I & 2 ? Size.Max.Y : Size.Min.Y, I & 4 ? Size.Max.Z : Size.Min.Z));
	}
	// A piece of cliff, three metres wide, that looks towards +X and leans back with the slope behind it
	else if (bWall)
	{
		if (Kind == EStone::Slab)
			for (int32 I = 0; I < 3; ++I) for (int32 K = 0; K < 2; ++K)
			{
				B.bCap = Cap != 0 && I == 2; // what grows or lies on the rock only covers its top layer
				const double Thick = Any(31, 37), Half = Any(88, 112), Front = Any(52, 84);
				Cuts = { { FVector(Any(-.05, .08), Any(-.05, .05), 1).GetSafeNormal(), Thick, false }, { FVector::DownVector, I ? Thick : 190., false }, { FVector(-1, 0, 0), I == 2 ? 62. : 150., false }, // the lowest one reaches deep into the slope
					{ Around(Any(-14, 14), Any(-.1, .12)), Front, false }, { Around(Any(38, 62), 0), Half * .98, false }, { Around(Any(-62, -38), 0), Half * .98, false }, { FVector(0, 1, 0), Half, false }, { FVector(0, -1, 0), Half, false } };
				B.Block(Cuts, 10, FVector(-34. * I, (K ? 84. : -84.) + Any(-10, 10) + (I % 2 ? 30. : -14.), -48. + I * 62. + Any(-4, 4)), FQuat::Identity, 120);
			}
		else if (Kind == EStone::Column)
			// Four rows like the pipes of an organ, each higher than the one in front of it
			for (int32 Row = 0; Row < 4; ++Row) for (int32 K = 0; K < 5 - Row % 2; ++K)
			{
				const double Tall = 30. + Row * 62. + Any(-30, 40), Wide = Any(38, 42);
				Cuts = { { FVector(Any(-.16, .2), Any(-.16, .16), 1).GetSafeNormal(), Tall, false }, { FVector::DownVector, Row ? 60. : 220., false } };
				for (int32 E = 0; E < 6; ++E) Cuts.Add({ Around(E * 60., 0), Wide, false });
				B.Block(Cuts, 5, FVector(-62. * Row + Any(-8, 8), (K - (Row % 2 ? 1.5 : 2.)) * 76., 0), FQuat::Identity, 190);
			}
		else
			// Three big ones in front, two behind and above them, and three at the foot that go down into the ground
			for (int32 K = 0; K < 8; ++K)
			{
				const int32 Row = K < 3 ? 0 : K < 5 ? 1 : 2, Many = Kind == EStone::Ice ? 9 : 12; const double Big = Any(.92, 1.16);
				Cuts.Reset();
				for (int32 E = 0; E < Many; ++E) { const double Z = 1. - 2. * (E + .5) / Many; Cuts.Add({ (Around(E * 137.5 + Any(-24, 24), 0) * FMath::Sqrt(1. - Z * Z) + FVector(0, 0, Z * 1.1 + Any(-.15, .15))).GetSafeNormal(), Any(66, 86) * Big, false }); }
				Cuts.Add({ FVector::UpVector, Any(46, 62) * Big, false }); Cuts.Add({ FVector::DownVector, 66 * Big, false });
				for (int32 E = 0; E < 4; ++E) Cuts.Add({ Around(E * 90. + Any(-20, 20), Any(-.1, .2)), Any(64, 82) * Big, false });
				const FVector At = Row == 0 ? FVector(Any(-14, 8), (K - 1.) * 100., -6.) : Row == 1 ? FVector(-58, (K - 3.5) * 108., 68.) : FVector(Any(14, 32), (K - 6.) * 102. + 40., -88.);
				B.Block(Cuts, 11, At + FVector(0, Any(-10, 10), 0), FQuat::Identity, 100);
			}
	}
	else switch (Kind)
	{
	case EStone::Slab:
		// Layers that the wind has pushed a little to the side, each smaller than the one below
		for (int32 I = 0, Many = 2 + Which % 3; I < Many; ++I)
		{
			const double High_ = Any(20, 34), Wide = Any(86, 112) * (1. - .2 * I), Start = Any(0, 360); const int32 Sides = 6 + Dice.RandHelper(3);
			Cuts = { { FVector(Any(-.06, .06), Any(-.06, .06), 1).GetSafeNormal(), High_, false }, { FVector::DownVector, High_, false } };
			for (int32 K = 0; K < Sides; ++K) Cuts.Add({ Around(Start + 360. * (K + Any(-.25, .25)) / Sides, Any(-.12, .2)), Wide * Any(.72, 1.), false });
			B.Block(Cuts, 9, FVector(Any(-16, 16), Any(-16, 16), -42. + I * 47.), FQuat::Identity, 90);
		}
		break;
	case EStone::Column:
		// A bundle of six-sided columns, the tall ones in the middle
		for (int32 I = 0, Many = 5 + Which % 3; I < Many; ++I)
		{
			const double Far = I ? 54. : 0., Tall = (I ? Any(50, 120) : Any(120, 165)), Wide = Any(27, 33);
			Cuts = { { FVector(Any(-.22, .22), Any(-.22, .22), 1).GetSafeNormal(), Tall, false }, { FVector::DownVector, 70, false } };
			for (int32 K = 0; K < 6; ++K) Cuts.Add({ Around(K * 60., 0), Wide, false });
			B.Block(Cuts, 5, I ? FVector(Around(I * 60. + 30., 0)) * Far : FVector::ZeroVector, FQuat::Identity, 130);
		}
		break;
	case EStone::Crystal:
		for (int32 I = 0, Many = 4 + Which % 2; I < Many; ++I)
		{
			const double Tall = I ? Any(95, 150) : Any(175, 225), Wide = I ? Any(24, 34) : Any(40, 50), Start = Any(0, 60), Turn = I * 360. / (Many - 1) + Any(-20, 20);
			Cuts = { { FVector::DownVector, 40, false } };
			for (int32 K = 0; K < 6; ++K) { Cuts.Add({ Around(Start + K * 60., -.05), Wide, false }); Cuts.Add({ Around(Start + K * 60., .75), (Tall * .75 + Wide * .1) / FMath::Sqrt(1. + .5625) * Any(.94, 1.06), false }); }
			B.Block(Cuts, 3, I ? Around(Turn, 0) * 38. : FVector::ZeroVector, FQuat(Around(Turn + 90., 0), FMath::DegreesToRadians(I ? Any(22, 42) : Any(0, 8))), 140);
		}
		break;
	case EStone::Plinth:
	{
		// A lid, and below it either columns side by side or rows of big stones that get wider towards the foot
		const bool bColumns = Which % 2 != 0; const int32 Rows = bColumns ? 1 : 6, Many = bColumns ? 13 : 8;
		Cuts = { { FVector::UpVector, 0, false }, { FVector::DownVector, 120, false } }; for (int32 K = 0; K < 10; ++K) Cuts.Add({ Around(K * 36., 0), 345, false });
		B.Block(Cuts, 8, FVector(0, 0, -3), FQuat::Identity, 2600);
		for (int32 Row = 0; Row < Rows; ++Row) for (int32 K = 0; K < Many; ++K)
		{
			const double Turn = (K + Row * .5 + Any(-.08, .08)) * 360. / Many, Half = PI * 345. / Many * 1.12 + Row * 9.; B.bCap = Cap != 0 && Row == 0;
			Cuts = { { FVector(Any(0, .12), Any(-.06, .06), 1).GetSafeNormal(), bColumns ? Any(0, 70) : 118., false }, { FVector::DownVector, bColumns ? 1400. : 124., false }, { FVector(-1, 0, 0), 150, false },
				{ Around(Any(-9, 9), bColumns ? 0. : Any(-.12, .16)), Any(72, 104), false }, { Around(Any(40, 58), 0), Half * .98, false }, { Around(Any(-58, -40), 0), Half * .98, false }, { FVector(0, 1, 0), Half, false }, { FVector(0, -1, 0), Half, false } };
			B.Block(Cuts, bColumns ? 9 : 16, FVector(Around(Turn, 0)) * (325. + Row * 16.) - FVector(0, 0, bColumns ? 74. : 124. + Row * 226.), FQuat(FVector::UpVector, FMath::DegreesToRadians(Turn)), 2600);
		}
		break;
	}
	case EStone::Floe:
		// A wide flat plate with a thinner one on it, which lies low in the water
		for (int32 I = 0; I < 2; ++I)
		{
			const double Thick = I ? 5. : 9., Wide = I ? 74. : 100., Start = Any(0, 360); const int32 Sides = 9 + Dice.RandHelper(3);
			Cuts = { { FVector::UpVector, Thick, false }, { FVector::DownVector, Thick, false } };
			for (int32 K = 0; K < Sides; ++K) Cuts.Add({ Around(Start + 360. * (K + Any(-.25, .25)) / Sides, Any(-.1, .25)), Wide * Any(.8, 1.), false });
			B.Block(Cuts, 2, FVector(I * Any(-14, 14), I * Any(-14, 14), I * 13.), FQuat::Identity, 24);
		}
		break;
	case EStone::Ice:
	case EStone::Boulder:
	default:
	{
		const bool bIce = Kind == EStone::Ice; const int32 Many = bIce ? 9 : 15;
		// Cuts from all sides, spread like seeds in a sunflower, so that no side stays open
		for (int32 K = 0; K < Many; ++K)
		{
			const double Z = 1. - 2. * (K + .5) / Many, A = K * 137.5 + Any(-24, 24);
			Cuts.Add({ (Around(A, 0) * FMath::Sqrt(1. - Z * Z) + FVector(0, 0, Z * (bIce ? .8 : 1.25) + Any(-.15, .15))).GetSafeNormal(), Any(bIce ? 58 : 76, 100), false });
		}
		Cuts.Add({ FVector::UpVector, Any(48, 78), false }); Cuts.Add({ FVector::DownVector, 62, false });
		for (int32 K = 0; K < 4; ++K) Cuts.Add({ Around(K * 90. + Any(-20, 20), Any(-.1, .3)), Any(78, 108), false });
		B.Block(Cuts, bIce ? 5 : 15, FVector::ZeroVector, FQuat(FVector::UpVector, Any(0, 6.28)), 75);
		if (!bIce && Which % 3 == 1)
		{
			// Some have a small one leaning on them.
			TArray<FCut> Small; for (const FCut& C : Cuts) Small.Add({ C.N, C.D * .46, false });
			B.Block(Small, 8, FVector(Around(Any(0, 360), 0) * 92.) - FVector(0, 0, 24), FQuat(FVector::UpVector, 2.), 75);
		}
	}
	}

	UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Tuff_sun_bleached.MI_Tuff_sun_bleached")).TryLoad());
	UStaticMesh* Made = NewObject<UStaticMesh>(Owner, NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
	Made->GetStaticMaterials().Add(FStaticMaterial(Paint, "Stone", "Stone"));
#else
	Made->GetStaticMaterials().Add(FStaticMaterial(Paint, "Stone"));
#endif
	Made->bAllowCPUAccess = true;
	if (!FPlainMesh::Make(*Made, { &B.Close.Mesh, &B.Away.Mesh })) return nullptr;
	if (FStaticMeshRenderData* Drawn = Made->GetRenderData()) { Drawn->ScreenSize[0] = 1.f; Drawn->ScreenSize[1] = .045f; } // about as far away as the camera above the island
	for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
	// A car can climb on it.
	if (!Made->GetBodySetup()) Made->CreateBodySetup();
	if (UBodySetup* Body = Made->GetBodySetup())
	{
		Body->InvalidatePhysicsData(); Body->BodySetupGuid = FGuid::NewGuid(); // or Unreal takes another stone's shape from its cache
		Body->AggGeom.EmptyElements();
		for (const TArray<FVector>& Hull : B.Hulls) { FKConvexElem E; E.VertexData = Hull; E.UpdateElemBox(); Body->AggGeom.ConvexElems.Add(E); }
		Body->CollisionTraceFlag = CTF_UseSimpleAsComplex; Body->InvalidatePhysicsData(); // the island cooks it
	}
	return Made;
}
