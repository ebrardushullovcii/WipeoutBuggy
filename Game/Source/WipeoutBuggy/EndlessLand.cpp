#include "EndlessLand.h"

namespace
{
	/** Zone centres stand up to this share of a zone away from the middle of their square. More, and a zone two squares away could matter, which MixAt doesn't look at. */
	constexpr double Jitter = .25;
	/** Every trip starts on level ground: flat up to the first distance, the full hills from the second. In metres. */
	constexpr double StartFlat = 25., StartFull = 110.;

	enum ESalt : uint32 { SaltX = 11, SaltY = 23, SaltKind = 37, SaltWarpX = 41, SaltWarpY = 53, SaltPaint = 67, SaltHills = 1000, SaltFine = 2000, SaltDune = 3000, SaltCrater = 4000 };

	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

FEndlessLand::FEndlessLand(int32 InSeed, TArray<FLandZone> InZones) : Seed(InSeed), Zones(MoveTemp(InZones))
{
	check(Zones.Num() > 0);
	// The start's zone is always in the first group, which is the start's own. The others are dealt out anew for every seed.
	TArray<int32> Order;
	for (int32 i = 1; i < Zones.Num(); ++i) Order.Add(i);
	for (int32 i = Order.Num() - 1; i > 0; --i) Order.Swap(i, int32(Hash(i, 0, SaltKind) % uint32(i + 1)));
	Groups[0].Add(0);
	for (int32 i = 0; i < Order.Num(); ++i) Groups[(i + 1) % 4].Add(Order[i]);
}

uint32 FEndlessLand::Hash(int32 X, int32 Y, uint32 Salt) const
{
	uint32 H = uint32(Seed) * 0x9E3779B1u + Salt * 0x85EBCA77u;
	H ^= uint32(X) * 0xC2B2AE3Du; H = (H << 13) | (H >> 19); H *= 0x27D4EB2Fu;
	H ^= uint32(Y) * 0x165667B1u; H = (H << 17) | (H >> 15); H *= 0x9E3779B1u;
	H ^= H >> 15; H *= 0x85EBCA77u; H ^= H >> 13;
	return H;
}

float FEndlessLand::Noise(double X, double Y, uint32 Salt) const
{
	const double FloorX = FMath::FloorToDouble(X), FloorY = FMath::FloorToDouble(Y);
	const int32 IX = int32(FloorX), IY = int32(FloorY);
	const float U = float(X - FloorX), V = float(Y - FloorY);
	// A slope at every corner, and the height between them. Its curve has no kinks, so neither the wheels nor the light see the squares.
	const auto Corner = [&](int32 DX, int32 DY)
	{
		const float A = Roll(IX + DX, IY + DY, Salt) * 2.f * UE_PI;
		return FMath::Cos(A) * (U - DX) + FMath::Sin(A) * (V - DY);
	};
	const auto Ease = [](float T) { return T * T * T * (T * (T * 6.f - 15.f) + 10.f); };
	const float A = Ease(U), B = Ease(V);
	return FMath::Clamp(FMath::Lerp(FMath::Lerp(Corner(0, 0), Corner(1, 0), A), FMath::Lerp(Corner(0, 1), Corner(1, 1), A), B) * 1.5f, -1.f, 1.f);
}

int32 FEndlessLand::KindOf(int32 CellX, int32 CellY) const
{
	if (CellX == 0 && CellY == 0) return 0;
	const int32 N = Zones.Num();
	// Too few for four groups: a chessboard, where only corners can meet their own kind.
	if (N < 4) return int32(uint32(CellX + CellY) % uint32(N));
	const TArray<int32>& Group = Groups[(CellX & 1) + 2 * (CellY & 1)];
	return Group[int32(Hash(CellX, CellY, SaltKind) % uint32(Group.Num()))];
}

FLandMix FEndlessLand::MixAt(const FVector2D& At) const
{
	const double MX = At.X / 100., MY = At.Y / 100.;
	// The borders wander, or they'd be straight lines. The start stays in the middle of its zone.
	const double X = MX + 45. * Noise(MX / 170., MY / 170., SaltWarpX), Y = MY + 45. * Noise(MX / 170., MY / 170., SaltWarpY);
	const int32 CX = int32(FMath::FloorToDouble(X / ZoneSize + .5)), CY = int32(FMath::FloorToDouble(Y / ZoneSize + .5));
	double Far[FLandMix::Most], Near = TNumericLimits<double>::Max();
	int32 Kind[FLandMix::Most], Closest = 0;
	for (int32 i = 0; i < FLandMix::Most; ++i)
	{
		const int32 A = CX + i % 3 - 1, B = CY + i / 3 - 1;
		const bool bStart = A == 0 && B == 0;
		const double SX = (A + (bStart ? 0. : (Roll(A, B, SaltX) * 2. - 1.) * Jitter)) * ZoneSize, SY = (B + (bStart ? 0. : (Roll(A, B, SaltY) * 2. - 1.) * Jitter)) * ZoneSize;
		Far[i] = FMath::Sqrt(FMath::Square(X - SX) + FMath::Square(Y - SY));
		Kind[i] = KindOf(A, B);
		if (Far[i] < Near) { Near = Far[i]; Closest = i; }
	}
	FLandMix Mix;
	Mix.Main = Kind[Closest];
	float Sum = 0.f;
	for (int32 i = 0; i < FLandMix::Most; ++i)
	{
		const float Share = Smooth(float(1. - (Far[i] - Near) / Border));
		if (Share <= 0.f) continue;
		Sum += Share;
		int32 Slot = 0;
		while (Slot < Mix.Num && Mix.Zone[Slot] != Kind[i]) ++Slot;
		if (Slot == Mix.Num) { Mix.Zone[Slot] = Kind[i]; Mix.Share[Slot] = 0.f; ++Mix.Num; }
		Mix.Share[Slot] += Share;
	}
	for (int32 i = 0; i < Mix.Num; ++i) Mix.Share[i] /= Sum; // the closest one always has a full share, so this is never 0
	return Mix;
}

float FEndlessLand::ZoneHeight(const FLandZone& Z, int32 Index, double X, double Y) const
{
	const uint32 Own = uint32(Index) * 16u;
	const double Size = FMath::Max(double(Z.HillSize), 10.);
	float H = Z.Base;
	if (Z.Hills > 0.f) H += Z.Hills * (.8f * Noise(X / Size, Y / Size, SaltHills + Own) + .2f * Noise(X / Size * 2.7, Y / Size * 2.7, SaltFine + Own));
	if (Z.Dunes > 0.f)
	{
		// All dunes of a zone look one way. They bend a little, and here and there they run out.
		const float Turn = Roll(Index, 7, SaltDune) * 2.f * UE_PI;
		const double Along = (X * FMath::Cos(Turn) + Y * FMath::Sin(Turn)) / FMath::Max(double(Z.DuneSize), 10.) + .9 * Noise(X / 130., Y / 130., SaltDune + 1 + Own);
		const float T = float(Along - FMath::FloorToDouble(Along));
		const float Up = T < .68f ? Smooth(T / .68f) : Smooth((1.f - T) / .32f);
		H += Z.Dunes * Up * Smooth(.5f + 1.2f * Noise(X / 95., Y / 95., SaltDune + 2 + Own));
	}
	if (Z.Craters > 0.f)
	{
		const double Square = FMath::Max(double(Z.CraterSize), 20.);
		const int32 CX = int32(FMath::FloorToDouble(X / Square)), CY = int32(FMath::FloorToDouble(Y / Square));
		// A crater with its rim always stays inside its own square, so looking at one square is enough.
		const float Radius = float(Square) * FMath::Lerp(.16f, .30f, Roll(CX, CY, SaltCrater + Own)), Whole = Radius * 1.5f;
		const double Room = Square - 2. * Whole;
		const double MX = CX * Square + Whole + Room * Roll(CX, CY, SaltCrater + 1 + Own), MY = CY * Square + Whole + Room * Roll(CX, CY, SaltCrater + 2 + Own);
		const float Away = float(FMath::Sqrt(FMath::Square(X - MX) + FMath::Square(Y - MY))) / Radius;
		if (Away < 1.5f)
		{
			const float Deep = Z.Craters * Radius / (float(Square) * .3f), Rim = Deep * .3f;
			H += Away < 1.f ? FMath::Lerp(-Deep, Rim, Smooth(Away)) : Rim * (1.f - Smooth((Away - 1.f) * 2.f));
		}
	}
	return H;
}

float FEndlessLand::Height(const FVector2D& At) const
{
	const double X = At.X / 100., Y = At.Y / 100.;
	const FLandMix Mix = MixAt(At);
	float H = 0.f;
	for (int32 i = 0; i < Mix.Num; ++i) H += Mix.Share[i] * ZoneHeight(Zones[Mix.Zone[i]], Mix.Zone[i], X, Y);
	const double FromStart = FMath::Sqrt(X * X + Y * Y);
	if (FromStart < StartFull) H = FMath::Lerp(Zones[0].Base, H, Smooth(float((FromStart - StartFlat) / (StartFull - StartFlat))));
	return H * 100.f;
}

FVector FEndlessLand::Normal(const FVector2D& At) const
{
	constexpr double Step = 50.;
	const double DX = double(Height(At + FVector2D(Step, 0.))) - Height(At - FVector2D(Step, 0.)), DY = double(Height(At + FVector2D(0., Step))) - Height(At - FVector2D(0., Step));
	return FVector(-DX, -DY, 2. * Step).GetSafeNormal();
}

FLinearColor FEndlessLand::Paint(const FVector2D& At, float HeightCm, const FVector& Up) const
{
	const FLandMix Mix = MixAt(At);
	const double X = At.X / 100., Y = At.Y / 100.;
	const float Patches = .5f * Noise(X / 23., Y / 23., SaltPaint), Cliff = Smooth(float(.90 - Up.Z) / .16f);
	FLinearColor Sum(0.f, 0.f, 0.f, 0.f);
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Zones[Mix.Zone[i]];
		const float Tall = FMath::Max(Z.Hills + Z.Dunes + Z.Craters, 1.f), T = Smooth(.5f + .5f * (HeightCm / 100.f - Z.Base) / Tall + Patches);
		Sum = Sum + FMath::Lerp(FMath::Lerp(Z.Low, Z.High, T), Z.Steep, Cliff) * Mix.Share[i];
	}
	Sum.A = 1.f;
	return Sum;
}
