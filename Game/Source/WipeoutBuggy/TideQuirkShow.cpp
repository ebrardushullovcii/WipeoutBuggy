// What the islands with a rule of their own show of it: see TideQuirks.h for the rules. Whoever looks at the island should see its rule without reading it.
#include "TideIslandShow.h"
#include "FxField.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "RoundGame.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideFarIslands.h"
#include "TideLand.h"
#include "TideMaker.h"
#include "TideShape.h"
#include "TunePanel.h"

using Tide::Happens;
using Tide::Quirk;

namespace TideQuirkShowLocal
{
	// For F1
	float Beamed = 1.f, Heap = 1.f, Cable = 1.f, Hang = 1.f, Shine = 1.f, Lines = 1.f, Clouds = 1.f, Jumps = 1.f, Stalks = 1.f, Arrow = 1.f, Lemon = 1.f;
	bool bSeen = true, bRule = true, bNext = true;
	/** How high a floe stands out of the water, in cm. */
	constexpr float FloeHigh = 330.f;
	/** Goes up when a model has to be made again. */
	int32 Edition = 1;

	const FLinearColor Cream(1.f, .9f, .74f), Red(.85f, .06f, .05f), Yellow(1.f, .56f, .04f), Teal(.02f, .5f, .5f), Pink(.95f, .24f, .4f), Wood(.2f, .07f, .03f), Gold(1.f, .52f, .03f), Black(.03f, .03f, .035f);
}

void ATideIslandShow::Model(FName Key, int32 Version, const FTransform& Where, TFunctionRef<void(FShell&)> Make)
{
	FStream& S = Streams.FindOrAdd(Key);
	if (!S.Mesh)
	{
		S.Mesh = NewObject<UProceduralMeshComponent>(this);
		S.Mesh->SetupAttachment(RootComponent); S.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision); S.Mesh->SetCanEverAffectNavigation(false);
		S.Mesh->RegisterComponent(); Wet.Add(S.Mesh); S.Points = 0;
	}
	if (S.Points != Version)
	{
		FShell M; Make(M);
		S.Points = Version;
		S.Mesh->ClearAllMeshSections();
		if (!M.Faces.IsEmpty())
		{
			// Seen from both sides, whichever way round its corners go
			const int32 Half = M.Faces.Num(); for (int32 I = 0; I < Half; I += 3) M.Faces.Append({ M.Faces[I], M.Faces[I + 2], M.Faces[I + 1] });
			TArray<FVector2D> Uv; for (const FVector& A : M.At) Uv.Add(FVector2D(A.X, A.Y) * .002);
			S.Mesh->CreateMeshSection_LinearColor(0, M.At, M.Faces, M.Up, Uv, M.Dye, TArray<FProcMeshTangent>(), false);
			S.Mesh->SetMaterial(0, Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Salted_cedar.MI_Salted_cedar")).TryLoad()));
		}
	}
	S.Seen = Frame; S.Mesh->SetWorldTransform(Where); S.Mesh->SetVisibility(true);
}

namespace TideQuirkShowLocal
{
	template <class T> void Quad(T& M, const FVector& A, const FVector& B, const FVector& C, const FVector& D, const FVector& Up, const FLinearColor& Color)
	{
		const int32 N = M.At.Num();
		M.At.Append({ A, B, C, D }); for (int32 I = 0; I < 4; ++I) { M.Up.Add(Up); M.Dye.Add(Color); }
		M.Faces.Append({ N, N + 1, N + 2, N, N + 2, N + 3 });
	}
	/** A part of a flat ring, from one angle to another, in so many steps. */
	template <class T> void Ring(T& M, float In, float Out, float From, float To, float Z, const FLinearColor& Color, int32 Steps = 1)
	{
		const auto At = [&](float R, float A) { return FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, Z); };
		for (int32 I = 0; I < Steps; ++I) { const float A = FMath::Lerp(From, To, float(I) / Steps), B = FMath::Lerp(From, To, float(I + 1) / Steps); Quad(M, At(In, A), At(Out, A), At(Out, B), At(In, B), FVector::UpVector, Color); }
	}
	/** The wall of a drum. */
	template <class T> void Wall(T& M, float R, float Low, float High, const FLinearColor& Color, FVector Mid = FVector::ZeroVector, int32 Steps = 64)
	{
		for (int32 I = 0; I < Steps; ++I)
		{
			const float A = 2 * PI * I / Steps, B = 2 * PI * (I + 1) / Steps; const FVector P(FMath::Cos(A), FMath::Sin(A), 0), Q(FMath::Cos(B), FMath::Sin(B), 0);
			Quad(M, Mid + P * R + FVector(0, 0, Low), Mid + Q * R + FVector(0, 0, Low), Mid + Q * R + FVector(0, 0, High), Mid + P * R + FVector(0, 0, High), (P + Q).GetSafeNormal(), Color);
		}
	}
	template <class T> void Plate(T& M, FVector Mid, float R, const FLinearColor& Color, int32 Steps = 40)
	{
		for (int32 I = 0; I < Steps; ++I)
		{
			const float A = 2 * PI * I / Steps, B = 2 * PI * (I + 1) / Steps; const int32 N = M.At.Num();
			M.At.Append({ Mid, Mid + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R, Mid + FVector(FMath::Cos(B), FMath::Sin(B), 0) * R });
			for (int32 K = 0; K < 3; ++K) { M.Up.Add(FVector::UpVector); M.Dye.Add(Color); }
			M.Faces.Append({ N, N + 1, N + 2 });
		}
	}
	/** Roads, land and everything else change with the island, the hills in F1 and this file's own values. */
	int32 Version(int32 Map) { return Edition * 1000 + Map * 10 + 1 + int32(ATideLand::Hills * 7.f) % 10 + (Map == Tide::Homemade ? Tide::Grounds * 100000 : 0); }

	/** Just over the highest ground under it. */
	float Top(const ATideLand& Land, const Tide::Pool& P)
	{
		static TMap<FIntVector, float> Known; static int32 For = 0;
		if (For != Version(Land.Which())) { For = Version(Land.Which()); Known.Reset(); }
		float& Z = Known.FindOrAdd({ int32(P.At.X), int32(P.At.Y), 0 }, -1.e6f);
		if (Z < -1.e5f) for (int32 I = 0; I < 81; ++I) { const float X = float(I % 9 - 4) / 4.f, Y = float(I / 9 - 4) / 4.f; if (X * X + Y * Y <= 1.05f) Z = FMath::Max(Z, Land.Height({ P.At.X + X * P.Radius, P.At.Y + Y * P.Radius }) + 14.f); }
		return Z;
	}

	/** A cable from one place to another: it isn't straight, and each one lies a little differently. */
	TArray<Tide::Point> Lay(Tide::Point A, Tide::Point B)
	{
		TArray<Tide::Point> Line; const Tide::Point D = B - A; const float L = FMath::Max(Tide::Distance(A, B), 1.f); const Tide::Point Side{ -D.Y / L, D.X / L };
		const float Way = FMath::Frac((A.X * .37f + B.Y * .61f)) * 2.f - 1.f; const int32 N = FMath::Max(6, int32(L / 7.f));
		for (int32 I = 0; I <= N; ++I) { const float T = float(I) / N, Off = Hang * L * (.13f * Way * FMath::Sin(T * PI) + .07f * FMath::Sin(T * 2 * PI)); Line.Add(A + D * T + Side * Off); }
		return Line;
	}
	/** One corn plant: a stem, leaves that bow outwards, a golden tassel and a fat cob or two. */
	template <class T> void CornPlant(T& M, const FVector& Foot, float High, FRandomStream& R)
	{
		const auto Way = [](float A) { return FVector(FMath::Cos(A), FMath::Sin(A), 0); };
		const auto Mix = [&R](const FLinearColor& A, const FLinearColor& B) { return FMath::Lerp(A, B, R.FRand()); };
		const FVector Top = Foot + FVector(R.FRandRange(-45, 45), R.FRandRange(-45, 45), High); const float Turn = R.FRandRange(0, 2 * PI);
		const FLinearColor Stem(.09f, .26f, .03f), Husk(.3f, .52f, .06f);
		for (int32 I = 0; I < 2; ++I) { const FVector S = Way(Turn + I * PI / 2) * 9.f, N = Way(Turn + (I + 1) * PI / 2); Quad(M, Foot - S, Foot + S, Top + S * .6f, Top - S * .6f, N, Stem); }
		for (int32 I = 0; I < 7; ++I)
		{
			const float A = Turn + I * 2.4f, Long = High * R.FRandRange(.26f, .36f); const FVector D = Way(A), S = Way(A + PI / 2);
			const FVector At = FMath::Lerp(Foot, Top, .2f + .11f * I); const FLinearColor Color = Mix(FLinearColor(.05f, .27f, .025f), FLinearColor(.2f, .46f, .04f));
			const float Out[4] = { 0, .42f, .8f, 1.f }, Up[4] = { 0, .34f, .24f, -.12f }, Wide[4] = { 13, 27, 19, 3 };
			for (int32 K = 0; K < 3; ++K)
			{
				const FVector P = At + D * (Out[K] * Long) + FVector(0, 0, Up[K] * Long), Q = At + D * (Out[K + 1] * Long) + FVector(0, 0, Up[K + 1] * Long);
				Quad(M, P - S * Wide[K], P + S * Wide[K], Q + S * Wide[K + 1], Q - S * Wide[K + 1], (FVector(0, 0, 1) - D * (Up[K + 1] - Up[K])).GetSafeNormal(), K == 2 ? Color * 1.25f : Color);
			}
		}
		for (int32 I = 0; I < 5; ++I) { const FVector D = Way(Turn + I * 1.257f), S = Way(Turn + I * 1.257f + PI / 2) * 8.f, End = Top + D * 42.f + FVector(0, 0, 78); Quad(M, Top - S, Top + S, End + S * .5f, End - S * .5f, FVector(0, 0, 1), FLinearColor(.95f, .6f, .12f)); }
		for (int32 I = 0, N = R.FRand() < .45f ? 2 : 1; I < N; ++I)
		{
			const FVector D = Way(Turn + 1.f + I * 2.9f), S = Way(Turn + 1.f + I * 2.9f + PI / 2), Axis = (D * .75f + FVector(0, 0, 1)).GetSafeNormal(), Cross = FVector::CrossProduct(Axis, S);
			const FVector At = FMath::Lerp(Foot, Top, .66f + .12f * I) + D * 12.f; const float Fat[4] = { 17, 30, 26, 5 }, Along[4] = { 0, 38, 92, 132 };
			for (int32 K = 0; K < 3; ++K) for (int32 E = 0; E < 6; ++E)
			{
				const auto Rim = [&](int32 J, int32 V) { const float B = V * PI / 3; return At + Axis * Along[J] + (S * FMath::Cos(B) + Cross * FMath::Sin(B)) * Fat[J]; };
				const float B = (E + .5f) * PI / 3; Quad(M, Rim(K, E), Rim(K, E + 1), Rim(K + 1, E + 1), Rim(K + 1, E), S * FMath::Cos(B) + Cross * FMath::Sin(B), K == 0 ? Husk : FLinearColor(1.f, .52f, .03f));
			}
		}
	}
	/** The sockets, or a tower that gives its power on. */
	Tide::Point SourceOf(const Tide::Match& G, int From) { return From < 0 ? Tide::CustomOf(G.Map).Where[size_t(-1 - From)].At : G.Towers[size_t(From)].Pos; }
}

float ATideIslandShow::Raised(const ATideLand& Land, Tide::Point At)
{
	if (Land.Which() < 0) return -1.e6f;
	const Tide::Custom& C = Tide::CustomOf(Land.Which());
	if (C.What == Quirk::Turntable && Tide::Distance(At, C.Where[0].At) < C.Where[0].Radius) return TideQuirkShowLocal::Top(Land, C.Where[0]);
	if (C.What == Quirk::Floes) for (const Tide::Pool& F : C.Where) if (Tide::Distance(At, F.At) < F.Radius) return FMath::Max(TideQuirkShowLocal::Top(Land, F), ATideLand::Level + TideQuirkShowLocal::FloeHigh);
	return -1.e6f;
}

void ATideIslandShow::Quirks(FTideBoard* B, float Dt)
{
	using namespace TideQuirkShowLocal;
	if (!Land() || Land()->Which() < 0) return;
	const int32 Map = Land()->Which(); const Tide::Custom& C = Tide::CustomOf(Map);
	if (C.What == Quirk::None) return;
	const bool bGame = B && !B->bSetup && B->Game.Map == Map && !B->Game.Finished();
	if (bGame && Ruled != FTideBoard::Games)
	{
		Ruled = FTideBoard::Games; bTurned = false; Plugged = 99;
		Broke = B->Game.Odd.Broken; Warned = 0; Cleared = B->Game.Odd.Tidy; for (float& D : Drift) D = 1e3f;
		if (bRule && B->Game.Fresh()) { B->Tell(UTF8_TO_TCHAR(C.Line)); B->Toast = 8.f; }
	}
	const bool bBuilds = bGame && B->Tool >= 0; const Tide::Point Aim = bBuilds ? B->Aimed() : Tide::Point{};
	constexpr float Cm = ATideLand::Unit;
	switch (C.What)
	{
	case Quirk::Turntable:
	{
		const Tide::Pool& T = C.Where[0]; const float R = T.Radius * Cm;
		const FVector Mid(ATideLand::ToWorld({ T.At.X, T.At.Y }), Top(*Land(), T));
		// The board's angles run clockwise from above, and so do the world's.
		const float Angle = bGame ? B->Game.Odd.Angle : 0.f;
		Model("Turntable", Version(Map), FTransform(FRotator(0, FMath::RadiansToDegrees(Angle), 0), Mid), [&](FShell& M)
		{
			// Four quarters in four colours, so that everybody sees where theirs goes.
			const FLinearColor Four[] = { Red, Yellow, Teal, Pink };
			for (int32 Q = 0; Q < 4; ++Q)
			{
				const float A = Q * PI / 2 - PI / 4;
				for (int32 K = 0; K < 6; ++K) Ring(M, R * .2f, R * .86f, A + K * PI / 12, A + (K + 1) * PI / 12, 0, K % 2 ? Cream : Four[Q], 3);
				Ring(M, R * .86f, R * .9f, A, A + PI / 2, 0, Wood, 18); Ring(M, R * .9f, R, A, A + PI / 2, 0, Four[Q], 18);
				for (int32 K = 0; K < 6; ++K) { const float At = A + (K + .5f) * PI / 12; Plate(M, FVector(FMath::Cos(At) * R * .95f, FMath::Sin(At) * R * .95f, 9), R * .024f, Cream, 10); }
			}
			Plate(M, FVector{ 0, 0, 0 }, R * .2f, Wood); Plate(M, FVector{ 0, 0, 8 }, R * .16f, Gold);
			Wall(M, R, -500, 0, Wood);
		});
		// What stands still around it, with arrows for the way it goes
		Model("TurntableRim", Version(Map), FTransform(Mid), [&](FShell& M)
		{
			Ring(M, R + 24, R + 210, 0, 2 * PI, -4, FLinearColor(.34f, .3f, .32f), 72); Wall(M, R + 210, -500, -4, FLinearColor(.24f, .2f, .22f));
			for (int32 I = 0; I < 12; ++I) for (int32 K = 0; K < 2; ++K)
			{
				const float A = I * PI / 6, Long = .075f; const auto At = [&](float Out, float On) { return FVector(FMath::Cos(A + On) * (R + Out), FMath::Sin(A + On) * (R + Out), 6.f); };
				const float In = K ? 190.f : 44.f; Quad(M, At(117, Long), At(In, 0), At(In, -.035f), At(117, Long - .035f), FVector::UpVector, Cream);
			}
		});
		if (!bGame) break;
		const bool bGoes = B->Game.Odd.Pace > 0;
		if (bGoes && !bTurned) Noise("tide_turn_go", .7f);
		if (!bGoes && bTurned) Noise("tide_turn_stop", .7f);
		bTurned = bGoes;
		if (bGoes && Fx) for (int32 I = 0; I < 12; ++I) { const float A = I * PI / 6 + Angle; Fx->Disc(Mid + FVector(FMath::Cos(A) * R * .95f, FMath::Sin(A) * R * .95f, 20), 190.f, int32(Clock * 6.f + I) % 2 ? Yellow : Cream, .8f); }
		// Where whoever is built here will stand later
		if (bBuilds && bNext && Fx && B->Game.Ground(Aim) == Tide::Site::Clear)
		{
			const auto All = Tide::Stations(Map, Aim);
			for (size_t I = 1; I < All.size(); ++I) { Fx->Disc(Place(All[I], .4f), 760.f - 110.f * I, Black, .75f); Fx->Disc(Place(All[I], .5f), 620.f - 110.f * I, FLinearColor(.1f, 1.f, .7f), .95f); }
		}
		break;
	}
	case Quirk::Gold:
	{
		// A road of bricks, each in its own gold
		const Tide::Trail Own = [&] { Tide::Trail R; if (!bGame) R.Layout(Map); return R; }(); const Tide::Trail& Road = bGame ? B->Game.Road : Own;
		const auto Bricks = [&](FShell& M, float From, float To)
		{
			constexpr float Row = 11.f, Half = 43.f; constexpr int32 Across = 5; FRandomStream D(7);
			int32 N = 0;
			for (float A = From; A < To - Row; A += Row, ++N) for (int32 K = 0; K <= Across; ++K)
			{
				const float Shift = N % 2 ? .5f : 0.f, L = FMath::Clamp((K - Shift) / Across, 0.f, 1.f) * 2 - 1, E = FMath::Clamp((K + 1 - Shift) / Across, 0.f, 1.f) * 2 - 1; if (E - L < .05f) continue;
				const auto At = [&](float On, float Off) { const Tide::Point P = Road.At(On), S = Road.Side(On); return Place({ P.X + S.X * Off * Half, P.Y + S.Y * Off * Half }, .14f); };
				const FLinearColor Color = FMath::Lerp(FLinearColor(.9f, .36f, .01f), FLinearColor(1.f, .72f, .14f), D.FRand());
				Quad(M, At(A + .5f, L + .016f), At(A + .5f, E - .016f), At(A + Row - .5f, E - .016f), At(A + Row - .5f, L + .016f), (FVector::UpVector + FVector(D.FRandRange(-.12f, .12f), D.FRandRange(-.12f, .12f), 0)).GetSafeNormal(), Color);
			}
			const auto Kerb = [&](float Off) { for (float A = From; A < To - 12; A += 12) { const auto At = [&](float On, float O) { const Tide::Point P = Road.At(On), S = Road.Side(On); return Place({ P.X + S.X * O, P.Y + S.Y * O }, .2f); }; Quad(M, At(A, Off), At(A, Off + 5), At(A + 12, Off + 5), At(A + 12, Off), FVector::UpVector, Cream); } };
			Kerb(Half); Kerb(-Half - 5);
		};
		const float Starts = Road.Length * C.From, Ends = Road.Length - 60;
		Model("Gold", Version(Map), FTransform::Identity, [&](FShell& M) { Bricks(M, Starts, Ends); });
		const bool bAll = bGame && B->Game.Act.On();
		if (bAll) Model("GoldAll", Version(Map), FTransform::Identity, [&](FShell& M) { Bricks(M, 20, Starts); });
		if (Fx && bGame && Dt > 0) for (float N = Dt * Shine * (bAll ? 26.f : 8.f); N > Dice.FRand(); N -= 1.f)
		{
			const float On = Any(bAll ? 20 : Starts, Ends), Off = Any(-38, 38); const Tide::Point P = Road.At(On), S = Road.Side(On);
			Fx->Puff(Place({ P.X + S.X * Off, P.Y + S.Y * Off }, .5f), Any(40, 90), FLinearColor(1.f, .9f, .5f), .5f, .9f, 1.6f, FVector(0, 0, 160));
		}
		break;
	}
	case Quirk::Cord:
	{
		const auto Socket = [&](FShell& M)
		{
			const FLinearColor Plastic(.92f, .84f, .7f), In(.66f, .58f, .48f), Brass(.9f, .5f, .1f);
			Wall(M, 620, -500, 130, Plastic); Ring(M, 430, 620, 0, 2 * PI, 130, Plastic, 48); Wall(M, 430, 40, 130, In); Plate(M, FVector{ 0, 0, 40 }, 430, In, 48);
			for (const float Y : { -190.f, 190.f }) { Plate(M, FVector{ 0, Y, 46 }, 96, Black, 20); Wall(M, 104, 40, 60, Brass, { 0, Y, 0 }, 20); }
			for (const float X : { -400.f, 400.f }) { const FVector P(X, 0, 90); Quad(M, P + FVector(-45, -70, 0), P + FVector(45, -70, 0), P + FVector(45, 70, 0), P + FVector(-45, 70, 0), FVector::UpVector, Brass); }
		};
		for (size_t S = 0; S < C.Where.size(); ++S)
		{
			const FVector At = Place(C.Where[S].At, .2f);
			Model(FName("Socket", int32(S)), Version(Map), FTransform(FRotator(0, 24.f - 50.f * S, 0), At), Socket);
			if (Fx && bBuilds) Fx->Disc(At + FVector(0, 0, 320), C.Where[S].Radius * Cm, Yellow, .22f);
		}
		if (!bGame) break;
		const Tide::Match& G = B->Game; std::vector<int> Links; const std::vector<int> From = G.Cables(&Links);
		const bool bCut = G.Act.On();
		int32 Now = 0; for (const int From_ : From) Now += From_ != -1000;
		if (Now == Plugged + 1) Noise("tide_plug", .8f);
		Plugged = Now;
		uint32 Hash = uint32(Version(Map)) ^ (bCut ? 77u : 0u);
		for (size_t I = 0; I < G.Towers.size(); ++I) if (From[I] != -1000) { const Tide::Point P = G.Towers[I].Pos, Q = SourceOf(G, From[I]); for (const float V : { P.X, P.Y, Q.X, Q.Y }) Hash = HashCombine(Hash, GetTypeHash(int32(V))); }
		Wires = int32(Hash | 1u);
		Model("Cables", Wires, FTransform::Identity, [&](FShell& M)
		{
			for (size_t I = 0; I < G.Towers.size(); ++I) if (From[I] != -1000)
			{
				const TArray<Tide::Point> Line = Lay(SourceOf(G, From[I]), G.Towers[I].Pos); const FLinearColor Color = bCut && Links[I] > Tide::SafeLinks ? FLinearColor(.08f, .07f, .08f) : FLinearColor(.01f, .42f, 1.f);
				const float Thick = 105.f * Cable; constexpr int32 Sides = 7; const int32 First = M.At.Num();
				for (int32 K = 0; K < Line.Num(); ++K)
				{
					const Tide::Point D = Line[FMath::Min(K + 1, Line.Num() - 1)] - Line[FMath::Max(K - 1, 0)]; const FVector Way = FVector(ATideLand::ToWorld({ D.X, D.Y }) - ATideLand::ToWorld({ 0, 0 }), 0).GetSafeNormal(), Side(-Way.Y, Way.X, 0), Mid = Place(Line[K], .75f);
					for (int32 S = 0; S < Sides; ++S) { const float A = 2 * PI * S / Sides; const FVector Out = Side * FMath::Cos(A) + FVector::UpVector * FMath::Sin(A); M.At.Add(Mid + Out * Thick); M.Up.Add(Out); M.Dye.Add(Color); }
				}
				for (int32 K = 0; K + 1 < Line.Num(); ++K) for (int32 S = 0; S < Sides; ++S) { const int32 A = First + K * Sides + S, D = First + K * Sides + (S + 1) % Sides; M.Faces.Append({ A, D, A + Sides, D, D + Sides, A + Sides }); }
			}
		});
		if (!Fx) break;
		// Power runs along every cable, away from the socket.
		for (size_t I = 0; I < G.Towers.size(); ++I) if (From[I] != -1000 && !(bCut && Links[I] > Tide::SafeLinks))
		{
			const TArray<Tide::Point> Line = Lay(SourceOf(G, From[I]), G.Towers[I].Pos); const float T = FMath::Frac(Clock * .8f - Links[I] * .31f) * (Line.Num() - 1);
			const Tide::Point P = Line[int32(T)] + (Line[FMath::Min(int32(T) + 1, Line.Num() - 1)] - Line[int32(T)]) * FMath::Frac(T);
			Fx->Disc(Place(P, 1.8f), 300.f, Cream, .95f);
		}
		// The cable that whoever stands here would get
		if (bBuilds && G.Ground(Aim) == Tide::Site::Clear)
		{
			float Near = 1e9f; Tide::Point Best{};
			for (const Tide::Pool& S : C.Where) if (const float D = Tide::Distance(Aim, S.At); D <= S.Radius && D * .7f < Near) { Near = D * .7f; Best = S.At; }
			for (const auto& T : G.Towers) if (T.Star < 0) if (const float D = Tide::Distance(Aim, T.Pos); D <= Tide::CableLong && D < Near) { Near = D; Best = T.Pos; }
			if (Near < 1e8f) { const TArray<Tide::Point> Line = Lay(Best, Aim); for (int32 K = 0; K + 2 < Line.Num(); K += 3) Fx->Beam(Place(Line[K], .9f), Place(Line[K + 2], .9f), 60.f, Yellow, 1.f); }
		}
		break;
	}
	case Quirk::Lookout:
	{
		// Lines of the same height, as on a map for hikers, from blue at the bottom to gold at the top. While somebody builds they say who will see farthest.
		if (Lines <= 0 || !bBuilds) break;
		Model("Heights", Version(Map), FTransform::Identity, [&](FShell& M)
		{
			constexpr float Cell = 9.f; constexpr int32 W = 148, H = 96;
			float Low = 1e6f, Peak = -1e6f; TArray<float> Up; Up.SetNum(W * H);
			const auto Spot = [&](int32 I, int32 J) { return Tide::Point{ 75.f + I * Cell, 115.f + J * Cell }; };
			for (int32 J = 0; J < H; ++J) for (int32 I = 0; I < W; ++I) { const Tide::Point P = Spot(I, J); float& Z = Up[J * W + I]; Z = Tide::HeightAt(Map, P); if (Tide::Inland(Map, P) > 20) { Low = FMath::Min(Low, Z); Peak = FMath::Max(Peak, Z); } else Z = -99.f; }
			for (int32 N = 1; N <= 6; ++N)
			{
				const float Z = FMath::Lerp(Low, Peak, N / 7.f), T = (N - 1) / 5.f; const FLinearColor Color = FMath::Lerp(FLinearColor(.05f, .5f, .95f), FLinearColor(1.f, .6f, .04f), T);
				for (int32 J = 0; J + 1 < H; ++J) for (int32 I = 0; I + 1 < W; ++I)
				{
					const int32 K[4] = { J * W + I, J * W + I + 1, (J + 1) * W + I + 1, (J + 1) * W + I }; const Tide::Point Q[4] = { Spot(I, J), Spot(I + 1, J), Spot(I + 1, J + 1), Spot(I, J + 1) };
					if (Up[K[0]] < -90 || Up[K[1]] < -90 || Up[K[2]] < -90 || Up[K[3]] < -90) continue;
					TArray<Tide::Point, TInlineAllocator<4>> Cut;
					for (int32 E = 0; E < 4; ++E) { const float A = Up[K[E]], D = Up[K[(E + 1) % 4]]; if ((A < Z) != (D < Z)) Cut.Add(Q[E] + (Q[(E + 1) % 4] - Q[E]) * ((Z - A) / (D - A))); }
					for (int32 E = 0; E + 1 < Cut.Num(); E += 2)
					{
						const FVector A = Place(Cut[E], .6f), D = Place(Cut[E + 1], .6f), Side = FVector::CrossProduct(D - A, FVector::UpVector).GetSafeNormal() * (58.f + 22.f * T) * Lines;
						Quad(M, A - Side, A + Side, D + Side, D - Side, FVector::UpVector, Color);
					}
				}
			}
		});
		break;
	}
	case Quirk::Junk:
	{
		// What nobody wants any more, piled up
		static const TCHAR* const Things_[] = { TEXT("fridge"), TEXT("armchair"), TEXT("tv"), TEXT("toilet"), TEXT("bicycle"), TEXT("chest"), TEXT("gramophone"), TEXT("suitcase"), TEXT("piano"), TEXT("clock"), TEXT("boot"), TEXT("umbrella") };
		for (int32 I = 0; I < int32(C.Where.size()); ++I)
		{
			const Tide::Point P = C.Where[I].At; const float Work = bGame ? B->Game.Odd.Work[I] : 0.f; const bool bGone = bGame && B->Game.Odd.Tidy >> I & 1;
			if (bGone)
			{
				if (!(Cleared >> I & 1)) { Cleared |= 1u << I; if (Fx) { Fx->Confetti(Place(P, 3.f), 30); Fx->Ring(Place(P, .4f), 1100.f, Yellow, .8f); } Noise("tide_tidy", .9f); B->Tell(TEXT("All clear! This spot is yours now")); }
				continue;
			}
			const bool bWorks = bGame && B->Game.State == Tide::Phase::Running && B->Game.Hired() >= 0 && Tide::Distance(B->Game.Towers[size_t(B->Game.Hired())].Pos, P) < Tide::TidyNear;
			constexpr int32 Many = 9;
			for (int32 K = 0; K < Many; ++K)
			{
				// The pile gets smaller from the top.
				if (K >= Many * (1.f - Work) + 1.f) continue;
				const int32 Low = Many - 1 - K; const bool bTop = Low < 3; const float A = K * 2.4f + I, R = bTop ? 9.f : 31.f; const TCHAR* What = Things_[(K * 5 + I * 3) % UE_ARRAY_COUNT(Things_)];
				const float Shake = bWorks ? 5.f * FMath::Sin(Clock * 19.f + K * 2.f) : 0.f;
				Piece(FName(*FString::Printf(TEXT("Junk%d_%d"), I, K)), *FString::Printf(TEXT("Maps/Dam/Meshes/Drum_lost_%s"), What), Place({ P.X + R * FMath::Cos(A), P.Y + R * FMath::Sin(A) }, bTop ? 2.2f : 0.f), FRotator(bTop ? 20.f + Shake : Shake, A * 57.f, bTop ? 14.f : 0.f), 2.1f * Heap);
			}
			if (bWorks && Fx)
			{
				Fx->Disc(Place(P, .5f), (C.Where[I].Radius + 24) * Cm * (.35f + .65f * Work), Yellow, .55f);
				if (Dice.FRand() < Dt * 14.f) Fx->Puff(Place({ P.X + Any(-40, 40), P.Y + Any(-40, 40) }, 1.5f), Any(160, 300), FLinearColor(.8f, .7f, .55f), .8f, .5f, .05f, FVector(0, 0, 220));
			}
			else if (Fx && bGame && B->Game.Wave < 4) Fx->Disc(Place(P, .4f), (C.Where[I].Radius + 30) * Cm, Cream, .22f + .1f * FMath::Sin(Clock * 3.f + I));
		}
		break;
	}
	case Quirk::Floes:
	{
		const int32 Gone = bGame ? B->Game.Odd.Broken : 0;
		if (bGame && Gone > Broke) { for (int32 I = Broke; I < Gone && I < 8; ++I) Drift[I] = 0.f; Broke = Gone; B->Selected = -1; Noise("tide_floe_off"); }
		const int32 Next = bGame ? B->Game.Breaks(B->Game.Wave + (B->Game.State == Tide::Phase::Ready ? 1 : 0)) : -1;
		if (Next >= 0 && Warned != Next + 1) { Warned = Next + 1; B->Tell(TEXT("Crack! The red floe drifts away after this wave. You get back all you paid")); B->Toast = 6.f; Noise("tide_floe_crack", .9f); }
		for (int32 I = 0; I < int32(C.Where.size()) && I < 8; ++I)
		{
			const Tide::Pool& F = C.Where[I]; if (bGame && I < Gone) Drift[I] += B->bPaused ? 0.f : Dt;
			const float T = bGame && I < Gone ? Drift[I] : 0.f; if (T > 16.f) continue;
			// It drifts away from the middle of the island, rocks, and sinks a little in the end.
			const FVector2D Out = (ATideLand::ToWorld({ F.At.X, F.At.Y }) - ATideLand::ToWorld({ 740, 540 })).GetSafeNormal(); const float Far = 26.f * T * T + 60.f * T, Up = Raised(*Land(), F.At);
			const FVector At(ATideLand::ToWorld({ F.At.X, F.At.Y }) + Out * Far, Up - FMath::Square(FMath::Max(0.f, T - 8.f)) * 9.f + (T > 0 ? 18.f * FMath::Sin(T * 2.f) : 0.f));
			const float Rock = T > 0 ? 5.f * FMath::Min(T, 1.f) * FMath::Sin(T * 1.7f) : I == Next ? .7f * FMath::Sin(Clock * 9.f) : 0.f;
			Model(FName("Floe", I), Version(Map), FTransform(FRotator(Rock, 0, Rock * .7f), At), [&](FShell& M)
			{
				// A thick piece of broken ice: snow on top, a bright edge, and sides in rough steps that get darker towards the water
				constexpr int32 N = 15, Rows = 5; const double Down[Rows] = { -26, -130, -250, -390, -900 };
				FVector In[N], Side[Rows][N]; FRandomStream D(31 + I * 7); const float R = F.Radius * Cm;
				for (int32 K = 0; K < N; ++K)
				{
					const float A = 2 * PI * (K + D.FRandRange(-.25f, .25f)) / N, L = R * D.FRandRange(.93f, 1.08f); In[K] = FVector(FMath::Cos(A), FMath::Sin(A), 0) * L * .87f;
					for (int32 Row = 0; Row < Rows; ++Row)
					{
						const float Turn = A + (Row ? D.FRandRange(-.1f, .1f) : 0.f), Wide = L * (Row ? D.FRandRange(.95f, 1.07f) : 1.f);
						Side[Row][K] = FVector(FMath::Cos(Turn) * Wide, FMath::Sin(Turn) * Wide, Down[Row] + (Row && Row < Rows - 1 ? D.FRandRange(-45.f, 45.f) : 0.f));
					}
				}
				const FLinearColor Snow(.86f, .94f, 1.f), Edge(.5f, .8f, .96f), Deep(.05f, .36f, .6f);
				for (int32 K = 0; K < N; ++K)
				{
					const int32 L = (K + 1) % N; Quad(M, FVector::ZeroVector, In[K], In[L], In[L], FVector::UpVector, Snow);
					Quad(M, In[K], Side[0][K], Side[0][L], In[L], (Side[0][K].GetSafeNormal() + FVector(0, 0, 1.4f)).GetSafeNormal(), FMath::Lerp(Edge, Snow, .4f));
					for (int32 Row = 0; Row + 1 < Rows; ++Row)
					{
						// Two flat triangles that catch the light differently
						const FVector A = Side[Row][K], B2 = Side[Row][L], C2 = Side[Row + 1][L], E = Side[Row + 1][K], Away = (A + B2).GetSafeNormal2D(); const FLinearColor Ice = FMath::Lerp(Edge, Deep, FMath::Clamp(Row * .3f + D.FRandRange(-.1f, .14f), 0.f, 1.f));
						auto Flat = [&](const FVector& X, const FVector& Y, const FVector& Z) { FVector Up2 = FVector::CrossProduct(Y - X, Z - X).GetSafeNormal(); if (FVector::DotProduct(Up2, Away) < 0) Up2 = -Up2; Quad(M, X, Y, Z, Z, Up2, Ice); };
						if ((K + Row) % 2) { Flat(A, E, C2); Flat(A, C2, B2); } else { Flat(A, E, B2); Flat(B2, E, C2); }
					}
				}
			});
			if (!Fx) continue;
			if (I == Next) for (int32 K = 0; K < 2; ++K) Fx->Disc(At + FVector(0, 0, 40 + K * 4), F.Radius * Cm * (K ? .72f : .98f), Red, (K ? .22f : .5f) * (.7f + .3f * FMath::Sin(Clock * 5.f)));
			if (T > 0 && T < 10.f && Dice.FRand() < Dt * 18.f) { const float A = Any(0, 2 * PI); Fx->Splash(FVector(At.X + FMath::Cos(A) * F.Radius * Cm, At.Y + FMath::Sin(A) * F.Radius * Cm, ATideLand::Level + 40), 2.f); }
		}
		break;
	}
	case Quirk::Beam:
	{
		if (!bGame || !Fx || !B->Game.Odd.bLit || Beamed <= 0) break;
		// From the lamp down to the road, and a path of light on the ground as wide as the rule says
		const Tide::Match& G = B->Game; const float X = FMath::Cos(G.Odd.Ray), Y = FMath::Sin(G.Odd.Ray), Wide = Tide::BeamWide * (G.Act.On() ? 2.2f : 1.f); const Tide::Point M = C.Where[0].At;
		const FVector Lamp = Place(M, 21.f);
		float Far = 60.f; while (Far < 700.f && Tide::Inland(Map, { M.X + X * Far, M.Y + Y * Far }) > 10.f) Far += 20.f;
		// A path of light in lanes, so that it follows the hills in both directions. It is strongest in the middle and fades to both sides.
		const FVector Side = FVector(ATideLand::ToWorld({ -Y, X }) - ATideLand::ToWorld({ 0, 0 }), 0).GetSafeNormal();
		constexpr int32 Lanes = 9; const float Lane = Wide * 2 / Lanes;
		for (int32 I = 0; I < Lanes; ++I)
		{
			const float Off = (I - Lanes / 2) * Lane, Mid = 1.f - FMath::Square(FMath::Abs(float(I - Lanes / 2)) / (Lanes / 2 + 1)), Bright = .95f * FMath::Sqrt(Mid) * Beamed;
			const auto On = [&](float A) { return Place({ M.X + X * A - Y * Off, M.Y + Y * A + X * Off }, .7f); };
			FVector From = On(46.f);
			for (float A = 46.f; A < Far; A += 20.f)
			{
				// The last part runs out softly.
				const FVector To = On(FMath::Min(A + 20.f, Far));
				Fx->Band(From, To, Side, Lane * Cm, FLinearColor(1.f, .8f, .24f), Bright * FMath::Min(1.f, (Far - A) / 80.f + .2f)); From = To;
			}
		}
		// A fan of rays from the lamp to the far end. A cylinder would show its round lid to the camera.
		const FVector End = Place({ M.X + X * Far * .85f, M.Y + Y * Far * .85f }, 1.f);
		for (int32 I = -3; I <= 3; ++I) Fx->Band(Lamp, End + Side * (I / 3.5 * Wide * Cm), Side, Wide * .3f * Cm, FLinearColor(1.f, .84f, .4f), (.42f - .07f * FMath::Abs(I)) * Beamed);
		Fx->Puff(Lamp, 110.f, FLinearColor(1.f, .92f, .6f), .1f, .6f, 2.5f);
		break;
	}
	case Quirk::Sale:
	{
		if (!bGame) break;
		const Tide::Match& G = B->Game; const int32 Now = G.Wave + (G.State == Tide::Phase::Ready ? 1 : 0);
		if (Warned != Now && !G.Choosing())
		{
			Warned = Now;
			B->Tell(FString::Printf(TEXT("Half price: %s!  Next time: %s"), UTF8_TO_TCHAR(Tide::Kits[G.Bargain(Now)].Name), UTF8_TO_TCHAR(Tide::Kits[G.Bargain(Now + 1)].Name))); B->Toast = 6.f; Noise("tide_half_price", .7f);
		}
		// Whoever is cheap today stands in gold: their upgrades cost half as well.
		if (Fx) for (const auto& T : G.Towers) if (T.Star < 0 && (G.Halved(T.Type) || (T.Merge >= 0 && G.Halved(T.Mate.Type)))) { Fx->Disc(Place(T.Pos, .4f), 760.f, Gold, .5f + .2f * FMath::Sin(Clock * 4.f)); if (Dice.FRand() < Dt * 3.f) Fx->Puff(Place({ T.Pos.X + Any(-30, 30), T.Pos.Y + Any(-30, 30) }, 2.f), Any(50, 100), Yellow, .7f, .9f, 1.5f, FVector(0, 0, 300)); }
		break;
	}
	case Quirk::Maze:
	{
		// Tall corn, until something presses it flat
		const bool bFlat = bGame && B->Game.Act.On(); Pressed = FMath::FInterpConstantTo(Pressed, bFlat ? 1.f : 0.f, Dt, .9f);
		for (int32 I = 0; I + 1 < int32(C.Where.size()); I += 2)
		{
			const Tide::Point A = C.Where[I].At, D = C.Where[I + 1].At - A, Mid = A + D * .5f; const float Long = FMath::Max(Tide::Distance(A, C.Where[I + 1].At), 1.f), Half = C.Where[I].Radius - 4.f; const Tide::Point Side{ -D.Y / Long, D.X / Long };
			const FVector Base = Place(Mid);
			Model(FName("Corn", I), Version(Map), FTransform(FQuat::Identity, Base, FVector(1, 1, FMath::Lerp(1.f, .13f, Pressed))), [&](FShell& M)
			{
				FRandomStream R(I * 31 + 7); const int32 Rows = 4, Many = FMath::Max(2, int32((Long + Half * 2) / 10.f));
				for (int32 K = 0; K <= Many; ++K) for (int32 N = 0; N < Rows; ++N)
				{
					const float Along = -Half + (Long + Half * 2) * K / Many + R.FRandRange(-2.5f, 2.5f), Off = (N / float(Rows - 1) * 2 - 1) * Half + R.FRandRange(-2.5f, 2.5f);
					const Tide::Point P = A + D * (Along / Long) + Side * Off; if (Tide::ToPool(Map, P) < 1.02f) continue;
					CornPlant(M, Place(P) - Base - FVector(0, 0, 20), R.FRandRange(560, 720) * Stalks, R);
				}
			});
		}
		// The part of the road that a tower sees from there lights up, the rest stays dark behind the corn.
		if (!bGame || !Fx || !bSeen) break;
		const Tide::Match& G = B->Game; const bool bPicked = B->Tool < 0 && G.Valid(B->Selected);
		if (!bBuilds && !bPicked) break;
		if (bBuilds && G.Ground(Aim) != Tide::Site::Clear) break;
		const Tide::Point From = bBuilds ? Aim : G.Towers[size_t(B->Selected)].Pos;
		const float Reach = bBuilds ? (B->Tool < Tide::Kinds ? Tide::Kits[B->Tool].Reach : Tide::Cast[B->Tool - Tide::Kinds].Reach) : G.Towers[size_t(B->Selected)].Reach();
		for (float A = 20; A < G.Road.Length - 50; A += 15.f) if (const Tide::Point P = G.Road.At(A); Tide::Distance(P, From) < Reach) { const bool bHid = G.Hidden(From, P); Fx->Disc(Place(P, .3f), bHid ? 300.f : 520.f, bHid ? Black : Yellow, bHid ? .5f : .6f); }
		break;
	}
	case Quirk::Fork:
	{
		if (!bGame) break;
		// A big arrow over the fork: whoever gets there next goes that way. It turns as the tanks empty.
		const Tide::Match& G = B->Game; const bool bWarned = G.State == Tide::Phase::Ready && G.Stirs(G.Wave + 1), bSour = bWarned || G.Act.On();
		const int32 Likes = bWarned ? G.Chosen(G.Wave + 1) : G.Thirsty(), To = FMath::Clamp(Likes < 0 ? G.Odd.Next : Likes, 0, 1); const float At = G.ForkAt();
		const Tide::Point Mid = G.Road.At(At), Ahead_ = G.Roads[size_t(To)].At(At + 70.f); const FVector2D Way = ATideLand::ToWorld({ Ahead_.X, Ahead_.Y }) - ATideLand::ToWorld({ Mid.X, Mid.Y });
		// It lies along the slope, or a steep road would swallow its tip.
		const Tide::Point Back = G.Road.At(At - 50.f); const FVector Rise = Place(Ahead_) - Place(Back); const float Climbs = FMath::RadiansToDegrees(FMath::Atan2(Rise.Z, Rise.Size2D()));
		Points += FMath::FindDeltaAngleDegrees(Points, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))) * (1.f - FMath::Exp(-7.f * Dt));
		if (Arrow > 0) Model(bSour ? "ArrowSour" : "Arrow", Edition, FTransform(FRotator(Climbs, Points, 0), (Place(Mid) + Place(Ahead_)) * .5 + FVector(0, 0, 900 + 50 * FMath::Sin(Clock * 2.5f)), FVector(1.3f * Arrow)), [&](FShell& M)
		{
			const FLinearColor Face = bSour ? Pink : Teal; // yellow would be lost on a road of sand
			for (int32 Row = 0; Row < 2; ++Row)
			{
				// A cream edge with the colour on top of it
				const float G2 = Row ? 0.f : 70.f, High = Row ? 190.f : 130.f;
				const FVector2D Line[7] = { { -620 - G2, -130 - G2 }, { 60 - G2 * .4f, -130 - G2 }, { 60 - G2 * .4f, -370 - G2 * 1.7f }, { 620 + G2 * 1.6f, 0 }, { 60 - G2 * .4f, 370 + G2 * 1.7f }, { 60 - G2 * .4f, 130 + G2 }, { -620 - G2, 130 + G2 } };
				const FVector Middle(100, 0, High);
				for (int32 I = 0; I < 7; ++I)
				{
					const FVector P(Line[I], High), Q(Line[(I + 1) % 7], High), Down_(0, 0, High); const FVector Out = FVector::CrossProduct(Q - P, FVector::UpVector).GetSafeNormal();
					Quad(M, Middle, P, Q, Q, FVector::UpVector, Row ? Face : Cream); Quad(M, P, P - Down_, Q - Down_, Q, Out, Row ? Face * .6f : Cream * .8f);
				}
			}
		});
		// Small waves of light run from the fork towards that tank.
		if (Fx && Arrow > 0) for (float A = FMath::Fmod(Clock * 90.f, 60.f); A < 300.f; A += 60.f) Fx->Disc(Place(G.Roads[size_t(To)].At(At + A), .3f), 330.f, bSour ? Pink : FLinearColor(.1f, .8f, .9f), 1.1f * FMath::Min3(A / 60.f, (300.f - A) / 90.f, 1.f));
		// The arrow turns to the other tank. While both are equal they only take turns, and nothing is heard.
		static int32 Liked = -1; if (G.Wave < 1 && G.State == Tide::Phase::Ready) Liked = -1;
		if (Likes >= 0 && Likes != Liked) { if (Liked >= 0 && !bSour && G.State == Tide::Phase::Running) Noise("tide_fork", .7f); Liked = Likes; }
		// Lemonade: a straw and a slice of lemon that nobody could carry alone
		static int32 Last = 0; if (bSour) { Last = To; if (Straw <= 0.f) Noise("tide_far#11", .9f); }
		Straw = FMath::FInterpConstantTo(Straw, bSour ? 1.f : 0.f, Dt, 1.1f);
		if (Straw > 0.f && Lemon > 0)
		{
			const Tide::Point Tank = G.Roads[size_t(Last)].Nodes.back(); const float Drop = FMath::InterpEaseIn(1.f, 0.f, FMath::Min(Straw * 1.3f, 1.f), 2.f) * 30.f - .9f * FMath::Sin(FMath::Clamp(Straw * 4.3f - 3.3f, 0.f, 1.f) * PI);
			const FVector Top = Place(Tank, ATideCrew::TankSize * 19.f + Drop);
			Model("Straw", Edition, FTransform(FRotator(-16, 30, 0), Top + FVector(0, 260, 0), FVector(Lemon)), [&](FShell& M) { for (int32 I = 0; I < 9; ++I) Wall(M, 75.f, -500.f + I * 190.f, -310.f + I * 190.f, I % 2 ? Cream : Pink, FVector::ZeroVector, 14); });
			Model("Lemon", Edition, FTransform(FRotator(48, 0, 6.f * FMath::Sin(Clock * 1.6f)), Top + FVector(-120, -330, 330), FVector(Lemon)), [&](FShell& M)
			{
				constexpr float R = 560.f; const FLinearColor Rind(1.f, .62f, .02f), White(1.f, .94f, .7f), Flesh(1.f, .8f, .1f);
				Wall(M, R, -60.f, 60.f, Rind); Ring(M, R * .9f, R, 0, 2 * PI, 60.f, Rind, 48); Ring(M, 0, R * .9f, 0, 2 * PI, 60.f, White, 48); Ring(M, 0, R, 0, 2 * PI, -60.f, Rind, 48);
				for (int32 I = 0; I < 9; ++I) { const float A = 2 * PI * I / 9; Ring(M, R * .13f, R * .82f, A + .05f, A + 2 * PI / 9 - .05f, 66.f, Flesh, 5); }
			});
		}
		break;
	}
	default: break;
	}
}

void ATideIslandShow::QuirkEvent(const FTideBoard& B, float Dt)
{
	using namespace TideQuirkShowLocal;
	const Tide::Match& G = B.Game; const Tide::Event& E = Tide::Events[G.Map]; const Tide::Happening& A = G.Act; const Tide::Custom& C = Tide::CustomOf(G.Map);
	// The first look at it: Play has just set the beat to nothing.
	const bool bFirst = !bHeard, bBeat = Beat <= 0.f && Dt > 0.f;
	bHeard = true;
	switch (E.What)
	{
	case Happens::FreeRide:
		if (bFirst) { Noise("tide_far#1", .9f); Fx->Confetti(Place(C.Where[0].At, 9.f), 40); }
		if (bBeat) { Beat = .5f; Noise("SpeakerBeat", .35f); const float T = Any(0, 2 * PI); Fx->Confetti(Place({ C.Where[0].At.X + 150.f * FMath::Cos(T), C.Where[0].At.Y + 150.f * FMath::Sin(T) }, 7.f), 8); }
		break;
	case Happens::Whale:
	{
		if (bFirst) Noise("tide_far#2", .9f);
		// From one splash to the next, high over the road and back into the sea
		const float Hop = 290.f, On = A.Gone, T = FMath::Frac(On / Hop), High = (-4.f + 26.f * FMath::Sin(T * PI)) * Jumps;
		size_t I = 1; float Left = On; for (; I + 1 < E.Path.size() && Left > Tide::Distance(E.Path[I - 1], E.Path[I]); ++I) Left -= Tide::Distance(E.Path[I - 1], E.Path[I]);
		const Tide::Point D = E.Path[I] - E.Path[I - 1]; const float L = FMath::Max(Tide::Distance(E.Path[I - 1], E.Path[I]), 1.f), Share = Left / L; if (Share > 1.f) break;
		const Tide::Point P = E.Path[I - 1] + D * Share; const FVector Way = FVector(ATideLand::ToWorld({ D.X, D.Y }) - ATideLand::ToWorld({ 0, 0 }), 0);
		const FVector At(ATideLand::ToWorld({ P.X, P.Y }), ATideLand::Level + High * 100.f);
		Piece("Whale", TEXT("Props/Whale"), At, FRotator(FMath::RadiansToDegrees(FMath::Atan2(26.f * PI * FMath::Cos(T * PI) * Jumps, Hop * .12f)) * .8f, Way.Rotation().Yaw, 10.f * FMath::Sin(Clock * 2.f)), 2.2f * Big);
		Fx->Disc(Place(P, .3f), 900.f * Big, Black, .35f);
		if (const int32 Now = int32(On / Hop); Now != Laps || bFirst) { Laps = Now; Noise("WhaleFlop", .9f); for (int32 K = 0; K < 9; ++K) Fx->Splash(FVector(At.X + Any(-600, 600), At.Y + Any(-600, 600), ATideLand::Level + 60), 3.4f * Big); Fx->Ring(FVector(At.X, At.Y, ATideLand::Level + 80), 2200.f * Big, Cream, .9f); }
		if (bBeat) { Beat = .05f; Fx->Splash(At + FVector(Any(-300, 300), Any(-300, 300), -200), 1.5f * Big); }
		break;
	}
	case Happens::HappyHour:
		if (bFirst) { Noise("tide_far#3", .9f); Fx->Confetti(Place({ 740, 480 }, 14.f), 50); }
		if (bBeat) { Beat = .22f; const float On = Any(40, G.Road.Length - 120); const Tide::Point P = G.Road.At(On); Fx->Burst(Place(P, 1.f), 8, 1.3f, Gold, Cream, .8f); }
		break;
	case Happens::PowerCut:
		if (bFirst) { Noise("tide_far#4", .9f); for (const Tide::Pool& S : C.Where) { Fx->Burst(Place(S.At, 2.f), 40, 2.4f, Yellow, Cream, 1.5f); Fx->Ring(Place(S.At, .6f), 1500.f, Yellow, .7f); } }
		if (bBeat)
		{
			Beat = .12f; std::vector<int> Links; const std::vector<int> From = G.Cables(&Links);
			if (!From.empty()) if (const size_t I = size_t(Dice.RandHelper(int32(From.size()))); From[I] != -1000 && Links[I] > Tide::SafeLinks) { const FVector P = Place(G.Towers[I].Pos, 3.f); Fx->Bolt(P + FVector(Any(-200, 200), Any(-200, 200), 500), P, 30.f, Yellow, int32(Clock * 50.f)); Fx->Puff(P, 220.f, FLinearColor(.1f, .1f, .12f), 1.2f, .6f, 0.f, FVector(0, 0, 300)); }
		}
		break;
	case Happens::FleaMarket:
		if (bFirst) Noise("tide_far#6", .9f);
		for (int32 L = 0; L < int32(G.Roads.size()); ++L) for (int32 I = 0; I < 3; ++I)
		{
			const Tide::Trail& Lane = G.Roads[L];
			const float On = Lane.Length * Tide::Stalls[I], Up = FMath::Min3(A.Age * 2.f - I * .3f, (E.Lasts - A.Age) * 2.f, 1.f); if (Up <= 0) continue;
			for (const float Side : { -1.f, 1.f })
			{
				const Tide::Point P = Lane.At(On), S = Lane.Side(On), Q{ P.X + S.X * 56.f * Side, P.Y + S.Y * 56.f * Side }; const FVector2D Way = ATideLand::ToWorld({ S.X, S.Y }) - ATideLand::ToWorld({ 0, 0 }); const int32 K = L * 6 + I * 2 + (Side > 0);
				Piece(FName("Shade", K), K % 2 ? TEXT("Map/Parasol_1") : TEXT("Map/Parasol_2"), Place(Q), FRotator(0, K * 40.f, 0), 2.f * Up * Big);
				Piece(FName("Stall", K), K % 3 == 0 ? TEXT("Maps/Dam/Meshes/Drum_lost_gramophone") : K % 3 == 1 ? TEXT("Maps/Dam/Meshes/Drum_lost_clock") : TEXT("Maps/Dam/Meshes/Drum_lost_chest"), Place({ Q.X - S.X * 12.f * Side, Q.Y - S.Y * 12.f * Side }, .6f * FMath::Abs(FMath::Sin(Clock * 4.f + K))), FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)), 0), 2.2f * Up * Big);
			}
			Fx->Disc(Place(Lane.At(On), .3f), 620.f, Yellow, .5f * Up);
		}
		break;
	case Happens::BlackIce:
	{
		if (bFirst) Noise("tide_far#7", .9f);
		const float Cold = FMath::Min3(A.Age * 1.2f, (E.Lasts - A.Age) * 1.2f, 1.f);
		for (const Tide::Trail& Lane : G.Roads) for (float On = 30; On < Lane.Length - 60; On += 30.f) Fx->Disc(Place(Lane.At(On), .25f), 640.f, FLinearColor(.25f, .7f, 1.f), .4f * Cold);
		for (float N = Dt * 22.f; N > Dice.FRand(); N -= 1.f) { const Tide::Trail& Lane = G.Roads[Dice.RandHelper(int32(G.Roads.size()))]; const Tide::Point P = Lane.At(Any(20, Lane.Length - 80)); Fx->Puff(Place({ P.X + Any(-40, 40), P.Y + Any(-40, 40) }, .5f), Any(40, 80), FLinearColor(.9f, .97f, 1.f), .5f, .9f, 1.4f, FVector(0, 0, 120)); }
		break;
	}
	case Happens::FullBeam: if (bFirst) { Noise("tide_far#8", .9f); Fx->Burst(Place(C.Where[0].At, 20.f), 40, 2.4f, Yellow, Cream, 1.5f); } break;
	case Happens::Closing:
		if (bFirst) Noise("tide_far#9", .9f);
		if (bBeat) { Beat = .3f; Fx->Confetti(Place({ Any(200, 1280), Any(230, 880) }, 9.f), 10); }
		break;
	case Happens::Saucer:
	{
		if (bFirst) Noise("tide_far#10", .9f);
		// It flies from hedge to hedge and shines on each.
		const int32 Many = int32(C.Where.size()) / 2; const float At = A.Age * 1.3f; const int32 I = int32(At) % Many, K = (I + 1) % Many; const float T = FMath::SmoothStep(.55f, 1.f, FMath::Frac(At));
		const auto Mid = [&](int32 N) { return (C.Where[N * 2].At + C.Where[N * 2 + 1].At) * .5f; }; const Tide::Point P = Mid(I) + (Mid(K) - Mid(I)) * T;
		const float Off = FMath::Max(0.f, 1.f - A.Age) + FMath::Max(0.f, A.Age - E.Lasts + 1.f); const FVector Ship = Place(P, 20.f + 50.f * Off * Off);
		Piece("Saucer", TEXT("Maps/Corn/Meshes/UFO"), Ship, FRotator(5.f * FMath::Sin(Clock * 3.f), Clock * 90.f, 0), .5f * Big);
		Fx->LightBeam(Ship, Place(P, .5f), 900.f, FLinearColor(.35f, 1.f, .6f), 1.6f, .25f);
		break;
	}
	case Happens::Lemonade:
		if (bBeat && A.Road >= 0) { Beat = .25f; const Tide::Point T = G.Roads[size_t(A.Road)].Nodes.back(); Fx->Burst(Place({ T.X + Any(-30, 30), T.Y + Any(-30, 30) }, ATideCrew::TankSize * 18.f), 5, 1.6f, Yellow, Cream, .9f); }
		break;
	case Happens::LowCloud:
	{
		if (bFirst) Noise("tide_far#5", .9f);
		const float Thick = FMath::Min3(A.Age * .5f, (E.Lasts - A.Age) * .5f, 1.f) * Clouds;
		// A few small clouds of seven puffs each: they hang on the hills, leave the valley and the road free, and whoever stands or surfs there can still be seen.
		for (float N = Dt * 7.f * Thick; N > Dice.FRand(); N -= 1.f)
		{
			const Tide::Point P{ Any(120, 1380), Any(150, 920) };
			if (Tide::HeightAt(G.Map, P) <= 12.f) continue;
			bool bRoad = false;
			for (const auto& Way : G.Roads) for (const Tide::Point& Q : Way.Spots) if (Tide::Distance(P, Q) < 78.f) { bRoad = true; break; }
			if (bRoad) continue;
			const FVector Mid = Place(P, Any(5, 9)), Blown(Any(-30, 30), Any(130, 240), 0);
			for (int32 I = 0; I < 7; ++I)
			{
				const float Out = (I - 3) / 3.f; // flat below, a round back above, the big ones in the middle
				Fx->Puff(Mid + FVector(Any(-60, 60), Out * 260.f, (1.f - Out * Out) * 50.f), Any(190, 230) * (1.f - .45f * FMath::Abs(Out)), FLinearColor(.86f, .91f, 1.f), 3.f, .5f, .05f, Blown);
			}
		}
		break;
	}
	default: break;
	}
}

static FTunePageMaker TideQuirkPage(TEXT("Tower Defense: islands with a rule"), 76, [](FTunePage& P, UTunePanel&)
{
	using namespace TideQuirkShowLocal;
	P.Group = ETuneGroup::Modes;
	P.Switch(TEXT("Says the island's rule when a game begins"), "TideRuleTold", [] { return bRule; }, [](bool V) { bRule = V; }).Starts(1);
	P.Action(TEXT("Carousel: turn a quarter right now"), [] { if (auto* B = FTideBoard::Live; B && !B->bSetup && Tide::CustomOf(B->Game.Map).What == Quirk::Turntable) B->Game.Odd.Owes += PI / 2; });
	P.Switch(TEXT("Carousel: shows where a tower will stand later"), "TideTurnNext", [] { return bNext; }, [](bool V) { bNext = V; }).Starts(1);
	P.Number(TEXT("Stepping Stones: how high the whale jumps"), TEXT("%"), "TideWhaleLeap", 10, 30, 250, 0, [] { return Jumps * 100.; }, [](double V) { Jumps = float(V * .01); }).Starts(100);
	P.Number(TEXT("Gold Mile: how much the gold glitters"), TEXT("%"), "TideGoldShine", 20, 0, 400, 0, [] { return Shine * 100.; }, [](double V) { Shine = float(V * .01); }).Starts(100);
	P.Number(TEXT("Extension Cord: how thick the cables are"), TEXT("%"), "TideCableThick", 10, 30, 300, 0, [] { return Cable * 100.; }, [](double V) { Cable = float(V * .01); ++Edition; }).Starts(100);
	P.Number(TEXT("Extension Cord: how crooked the cables lie"), TEXT("%"), "TideCableCurl", 10, 0, 300, 0, [] { return Hang * 100.; }, [](double V) { Hang = float(V * .01); ++Edition; }).Starts(100);
	P.Number(TEXT("Spring Cleaning: how big the junk is"), TEXT("%"), "TideHeapSize", 10, 40, 250, 0, [] { return Heap * 100.; }, [](double V) { Heap = float(V * .01); }).Starts(100);
	P.Action(TEXT("Spring Cleaning: clear the next heap"), [] { if (auto* B = FTideBoard::Live; B && !B->bSetup) if (const Tide::Custom& C = Tide::CustomOf(B->Game.Map); C.What == Quirk::Junk) for (size_t I = 0; I < C.Where.size(); ++I) if (!(B->Game.Odd.Tidy >> I & 1)) { B->Game.Odd.Tidy |= 1u << I; break; } });
	P.Number(TEXT("Lighthouse Point: how bright the beam is"), TEXT("%"), "TideBeamBright", 10, 0, 300, 0, [] { return Beamed * 100.; }, [](double V) { Beamed = float(V * .01); }).Starts(100);
	P.Number(TEXT("Lost in the Corn: how high the corn stands"), TEXT("%"), "TideCornHigh", 10, 30, 200, 0, [] { return Stalks * 100.; }, [](double V) { Stalks = float(V * .01); ++Edition; }).Starts(100);
	P.Switch(TEXT("Lost in the Corn: lights up the road a tower sees"), "TideCornSeen", [] { return bSeen; }, [](bool V) { bSeen = V; }).Starts(1);
	P.Number(TEXT("Twin Tanks: how big the arrow over the fork is, 0 is none"), TEXT("%"), "TideForkArrow", 10, 0, 250, 0, [] { return Arrow * 100.; }, [](double V) { Arrow = float(V * .01); }).Starts(100);
	P.Number(TEXT("Twin Tanks: how big the lemon is"), TEXT("%"), "TideLemonBig", 10, 0, 250, 0, [] { return Lemon * 100.; }, [](double V) { Lemon = float(V * .01); }).Starts(100);
	P.Action(TEXT("Twin Tanks: pour half of the fuller tank into the other"), [] { if (auto* B = FTideBoard::Live; B && !B->bSetup && Tide::CustomOf(B->Game.Map).What == Quirk::Fork) B->Game.Odd.Tilt *= -.5f; });
	P.Number(TEXT("Lookout: lines of height while you build, 0 is none"), TEXT("%"), "TideHeightLines", 10, 0, 300, 0, [] { return Lines * 100.; }, [](double V) { Lines = float(V * .01); ++Edition; }).Starts(100);
	P.Number(TEXT("Lookout: how thick the low clouds are"), TEXT("%"), "TideLowClouds", 10, 0, 300, 0, [] { return Clouds * 100.; }, [](double V) { Clouds = float(V * .01); }).Starts(100);
});
