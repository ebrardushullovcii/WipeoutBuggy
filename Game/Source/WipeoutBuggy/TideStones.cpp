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

	/** A bottle of sunscreen, 3 m high and leaning a little. Around is how many corners it has on the way round. */
	void Lotion(FPicture& On, int32 Round)
	{
		const auto Ink = [](uint32 C) { return FLinearColor(FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)).ToFColor(false)); }; // as deep as the rocks
		const FQuat Lean = FQuat(FVector(1, 0, 0), FMath::DegreesToRadians(30.)) * FQuat(FVector(0, 1, 0), FMath::DegreesToRadians(-12.));
		const auto Tri = [&](const FVector (&P)[3], const FVector (&N)[3], const FLinearColor& C, bool bLeans)
		{
			uint32 V[3]; for (int32 I = 0; I < 3; ++I) V[I] = On.Corner(bLeans ? Lean.RotateVector(P[I]) : P[I], bLeans ? Lean.RotateVector(N[I]) : N[I], C);
			const bool bTurned = (((P[1] - P[0]) ^ (P[2] - P[0])) | (N[0] + N[1] + N[2])) > 0;
			On.Mesh.Triangles[0].Append({ V[0], V[bTurned ? 2 : 1], V[bTurned ? 1 : 2] });
		};
		struct FRing { double Z, Wide, Deep; };
		const auto Edge = [](double A, double Wide, double Deep, double Square) { const double X = FMath::Cos(A), Y = FMath::Sin(A), R = FMath::Pow(FMath::Pow(FMath::Abs(X), Square) + FMath::Pow(FMath::Abs(Y), Square), -1. / Square); return FVector(X * R * Wide, Y * R * Deep, 0); };
		// A shell around the middle, closed at the top
		const auto Turned = [&](TConstArrayView<FRing> R, double Square, const FLinearColor& C, const FVector& Foot, bool bLeans)
		{
			const auto At = [&](int32 I, int32 K) { return Foot + Edge(2. * PI * K / Round, R[I].Wide, R[I].Deep, Square) + FVector(0, 0, R[I].Z); };
			const auto Out = [&](int32 I, int32 K) { const FVector Side = At(I, K + 1) - At(I, K - 1), Up = At(FMath::Min(I + 1, R.Num() - 1), K) - At(FMath::Max(I - 1, 0), K); return (Side ^ Up).GetSafeNormal(); };
			for (int32 K = 0; K < Round; ++K)
			{
				for (int32 I = 0; I + 1 < R.Num(); ++I)
				{
					Tri({ At(I, K), At(I, K + 1), At(I + 1, K + 1) }, { Out(I, K), Out(I, K + 1), Out(I + 1, K + 1) }, C, bLeans);
					Tri({ At(I, K), At(I + 1, K + 1), At(I + 1, K) }, { Out(I, K), Out(I + 1, K + 1), Out(I + 1, K) }, C, bLeans);
				}
				const int32 Top = R.Num() - 1; const FVector Up = FVector::UpVector; Tri({ Foot + FVector(0, 0, R[Top].Z), At(Top, K), At(Top, K + 1) }, { Up, Up, Up }, C, bLeans);
			}
		};
		const FLinearColor Orange = Ink(0xffa02c), White = Ink(0xfffaf0), Sunny = Ink(0xffe04a), Teal = Ink(0x40c8c0), Cream = Ink(0xfff2d8);
		Turned({ { -60, 66, 38 }, { -8, 70, 41 }, { 90, 70, 41 }, { 178, 69, 40 }, { 196, 63, 37 }, { 208, 50, 32 }, { 214, 36, 28 }, { 217, 30, 26 } }, 3.2, Orange, FVector::ZeroVector, true);
		Turned({ { 214, 37, 31 }, { 258, 33, 28 }, { 266, 30, 25 }, { 270, 24, 20 } }, 2.4, White, FVector::ZeroVector, true);
		// The label on both sides: a cream sheet with a sun and two waves
		for (const double Side : { -1., 1. })
		{
			const auto On2 = [&](double X, double Z, double Above) { return FVector(X, Side * (41. * FMath::Pow(1. - FMath::Pow(FMath::Abs(X) / 70., 3.2), 1. / 3.2) + Above), Z); };
			const FVector N(0, Side, 0);
			const auto Sheet = [&](TFunctionRef<double(double)> From, TFunctionRef<double(double)> To, double Above, const FLinearColor& C)
			{
				for (int32 K = 0; K < 12; ++K)
				{
					const double A = -54. + 9. * K, B = A + 9.; const FVector P[4] = { On2(A, From(A), Above), On2(B, From(B), Above), On2(B, To(B), Above), On2(A, To(A), Above) };
					Tri({ P[0], P[1], P[2] }, { N, N, N }, C, true); Tri({ P[0], P[2], P[3] }, { N, N, N }, C, true);
				}
			};
			Sheet([](double) { return 22.; }, [](double) { return 166.; }, 1.2, Cream);
			Sheet([](double) { return 22.; }, [](double X) { return 50. + 5. * FMath::Sin(X * .14); }, 2.2, Teal);
			Sheet([](double X) { return 56. + 5. * FMath::Sin(X * .14); }, [](double X) { return 64. + 5. * FMath::Sin(X * .14); }, 2.2, Orange);
			for (int32 K = 0; K < 24; ++K)
			{
				const auto Spot = [&](double A, double R) { return On2(FMath::Cos(A) * R, 114. + FMath::Sin(A) * R, 2.6); };
				const double A = 2. * PI * K / 24., B = A + 2. * PI / 24.;
				Tri({ Spot(0, 0), Spot(A, 24), Spot(B, 24) }, { N, N, N }, Sunny, true);
				if (K % 2 == 0) Tri({ Spot(A - .02, 29), Spot(B + .02, 29), Spot((A + B) * .5, 44) }, { N, N, N }, Orange, true);
			}
		}
		// A dollop that came out
		Turned({ { -12, 50, 50 }, { 4, 54, 54 }, { 16, 46, 46 }, { 20, 34, 34 }, { 30, 37, 37 }, { 40, 28, 28 }, { 43, 18, 18 }, { 52, 19, 19 }, { 62, 9, 9 }, { 72, 2, 2 } }, 2., White, FVector(104, 52, 0), false);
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
	if (Kind == EStone::Lotion)
	{
		Lotion(B.Close, 32); Lotion(B.Away, 16);
		TArray<FVector>& Hull = B.Hulls.AddDefaulted_GetRef(); for (int32 I = 0; I < 8; ++I) Hull.Add(FVector((I & 1 ? 66 : -66) - (I & 4 ? 50 : 0), (I & 2 ? 40 : -40) - (I & 4 ? 125 : 0), I & 4 ? 215 : -40));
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
			for (int32 Row = 0; Row < 2; ++Row) for (int32 K = 0; K < 5 - Row; ++K)
			{
				const double Tall = (Row ? 118. : 52.) + Any(-34, 46), Wide = Any(33, 38);
				Cuts = { { FVector(Any(-.16, .2), Any(-.16, .16), 1).GetSafeNormal(), Tall, false }, { FVector::DownVector, 200, false } };
				for (int32 E = 0; E < 6; ++E) Cuts.Add({ Around(E * 60., 0), Wide, false });
				B.Block(Cuts, 5, FVector(Row ? -58. : Any(-8, 8), (K - (Row ? 1.5 : 2.)) * 68., 0), FQuat::Identity, 120);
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
	Made->GetRenderData()->ScreenSize[0] = 1.f; Made->GetRenderData()->ScreenSize[1] = .045f; // about as far away as the camera above the island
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
