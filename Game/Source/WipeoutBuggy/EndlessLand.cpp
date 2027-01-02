#include "EndlessLand.h"
#include <atomic>

namespace
{
	/** Zone centres stand up to this share of a zone away from the middle of their square. More, and a zone two squares away could matter, which MixAt doesn't look at. */
	constexpr double Jitter = .25;
	/** Every trip starts on level ground: flat up to the first distance, the full hills from the second. In metres. */
	constexpr double StartFlat = 25., StartFull = 110.;

	enum ESalt : uint32 { SaltX = 11, SaltY = 23, SaltKind = 37, SaltWarpX = 41, SaltWarpY = 53, SaltPaint = 67, SaltHills = 1000, SaltFine = 2000, SaltDune = 3000, SaltCrater = 4000, SaltMesa = 5000, SaltChannel = 6000, SaltKicker = 7000, SaltField = 8000, SaltPlank = 8100, SaltDeck = 8200 };
	constexpr float KickerRadius = FEndlessLand::HumpRadius;

	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** The higher one of both, without a kink where they meet. */
	float SmoothMax(float A, float B, float Round) { const float H = FMath::Max(Round - FMath::Abs(A - B), 0.f) / Round; return FMath::Max(A, B) + H * H * Round * .25f; }
	/** How far a place is from the middle of its strip. */
	double FromMiddle(double At, double Strip) { return FMath::Abs(At - (FMath::FloorToDouble(At / Strip) + .5) * Strip); }
}

FEndlessLand::FEndlessLand(int32 InSeed, TArray<FLandZone> InZones, int32 InMain) : Seed(InSeed), Zones(MoveTemp(InZones))
{
	check(Zones.Num() > 0);
	static std::atomic<uint32> Made{ 0 };
	Number = ++Made;
	Main = Zones.IsValidIndex(InMain) ? InMain : 0;
	for (int32 i = 0; i < Zones.Num(); ++i) if (i != Main && (Zones[Main].Fits.Contains(Zones[i].Name) || Zones.Num() == 2)) Guests.Add(i);
}

FTransform FEndlessLand::Start() const
{
	// The line of the roads always runs through the very middle.
	FVector2D At(0., 0.);
	float Yaw = 0.f;
	if (ToRoad(At, 0., Yaw) && FMath::Cos(FMath::DegreesToRadians(Yaw)) < 0.) Yaw += 180.f; // the start's sight stands on this side
	return FTransform(FRotator(0., Yaw, 0.), FVector(At.X, At.Y, Height(At) + 145.f));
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
	if (Guests.IsEmpty() || (CellX == 0 && CellY == 0) || Roll(CellX, CellY, SaltKind) * 100.f >= Others) return Main;
	// Guests close to each other are mostly the same land, so the trip passes a region and not a patchwork.
	return Guests[int32(Hash(CellX >> 2, CellY >> 2, SaltKind + 1) % uint32(Guests.Num()))];
}

FVector2D FEndlessLand::Warp(double MX, double MY) const
{
	if (IsCity()) return FVector2D::ZeroVector; // the blocks are in line
	return FVector2D(45. * Noise(MX / 170., MY / 170., SaltWarpX), 45. * Noise(MX / 170., MY / 170., SaltWarpY));
}

FVector2D FEndlessLand::Middle(FIntPoint Patch) const
{
	if (Patch == FIntPoint(0, 0)) return IsCity() ? FVector2D(14400., 4800.) : FVector2D(11500., 5200.);
	const FVector2D Wanted((Patch.X + (Roll(Patch.X, Patch.Y, SaltX) * 2. - 1.) * Jitter) * ZoneSize, (Patch.Y + (Roll(Patch.X, Patch.Y, SaltY) * 2. - 1.) * Jitter) * ZoneSize);
	if (IsCity()) return FVector2D(Snap(Wanted.X), Snap(Wanted.Y)) * 100.;
	// The borders wander, and so does the middle. Undo that by walking towards it.
	FVector2D P = Wanted;
	for (int32 i = 0; i < 12; ++i) P = P + (Wanted - (P + Warp(P.X, P.Y))) * .7;
	return P * 100.;
}

FLandMix FEndlessLand::MixAt(const FVector2D& At) const
{
	const double MX = At.X / 100., MY = At.Y / 100.;
	// The borders wander, or they'd be straight lines. The start stays in the middle of its zone.
	const FVector2D Off = Warp(MX, MY);
	const double X = MX + Off.X, Y = MY + Off.Y;
	const int32 CX = int32(FMath::FloorToDouble(X / ZoneSize + .5)), CY = int32(FMath::FloorToDouble(Y / ZoneSize + .5));
	double Far[FLandMix::Most], Near = TNumericLimits<double>::Max();
	int32 Kind[FLandMix::Most], Closest = 0;
	for (int32 i = 0; i < FLandMix::Most; ++i)
	{
		const int32 A = CX + i % 3 - 1, B = CY + i / 3 - 1;
		const bool bStart = A == 0 && B == 0;
		double SX = (A + (bStart ? 0. : (Roll(A, B, SaltX) * 2. - 1.) * Jitter)) * ZoneSize, SY = (B + (bStart ? 0. : (Roll(A, B, SaltY) * 2. - 1.) * Jitter)) * ZoneSize;
		if (!bStart) { SX = Snap(SX); SY = Snap(SY); }
		Far[i] = FMath::Sqrt(FMath::Square(X - SX) + FMath::Square(Y - SY));
		Kind[i] = KindOf(A, B);
		if (Far[i] < Near) { Near = Far[i]; Closest = i; }
	}
	FLandMix Mix;
	Mix.Main = Kind[Closest];
	Mix.Patch = FIntPoint(CX + Closest % 3 - 1, CY + Closest / 3 - 1);
	Mix.ToMiddle = float(Near);
	double Next = TNumericLimits<double>::Max();
	for (int32 i = 0; i < FLandMix::Most; ++i) if (i != Closest) Next = FMath::Min(Next, Far[i]);
	Mix.ToEdge = float((Next - Near) * .5);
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

bool FEndlessLand::Kicker(const FLandZone& Z, int32 Index, double X, double Y, FVector2D& Middle) const
{
	if (Z.Kickers <= 0.f) return false;
	const uint32 Own = SaltKicker + uint32(Index) * 16u;
	const double Square = FMath::Max(double(Z.KickerSize), 40.), Room = Square - 2. * KickerRadius;
	const int32 CX = int32(FMath::FloorToDouble(X / Square)), CY = int32(FMath::FloorToDouble(Y / Square));
	if (Roll(CX, CY, Own) > .72f) return false;
	Middle = FVector2D(CX * Square + KickerRadius + Room * Roll(CX, CY, Own + 1), CY * Square + KickerRadius + Room * Roll(CX, CY, Own + 2));
	return true;
}

double FEndlessLand::DeckPool(double X, double Y) const
{
	constexpr double Square = 132.;
	const int32 CX = int32(FMath::FloorToDouble(X / Square)), CY = int32(FMath::FloorToDouble(Y / Square));
	if (Roll(CX, CY, SaltDeck) > .75f) return -100.;
	// None under a sight and its ground.
	struct FKnown { uint32 Land = 0; int32 X = 0, Y = 0; bool bFree = true; };
	static thread_local FKnown Kept[4];
	FKnown& K = Kept[(CX & 1) | (CY & 1) << 1];
	if (K.Land != Number || K.X != CX || K.Y != CY)
	{
		const FLandMix Mix = MixAt(FVector2D((CX + .5) * Square, (CY + .5) * Square) * 100.);
		bool bFree = Mix.Patch == FIntPoint(0, 0) || Mix.ToMiddle > YardWide(Mix.Patch) + 20.f;
		// Nor in the road.
		for (int32 i = 0; i < 25 && bFree; ++i) bFree = FMath::Abs(PisteAt((CX + .5) * Square + (i % 5 - 2) * 14., (CY + .5) * Square + (i / 5 - 2) * 14.)) > 13.;
		K = { Number, CX, CY, bFree };
	}
	if (!K.bFree) return -100.;
	// Long ones and round ones, never closer than 24 m to the edge of their square.
	const double PX = (CX + .5) * Square + 24. * (Roll(CX, CY, SaltDeck + 1) - .5), PY = (CY + .5) * Square + 24. * (Roll(CX, CY, SaltDeck + 2) - .5);
	const float Kind = Roll(CX, CY, SaltDeck + 3);
	if (Kind < .4f) return 17. - FMath::Sqrt(FMath::Square(X - PX) + FMath::Square(Y - PY));
	const double HX = Kind < .7f ? 27. : 13.5, HY = Kind < .7f ? 13.5 : 27.;
	return FMath::Min(HX - FMath::Abs(X - PX), HY - FMath::Abs(Y - PY));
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
	if (Z.Mesas > 0.f)
	{
		const double Far = FMath::Max(double(Z.MesaSize), 30.);
		const float N = .85f * Noise(X / Far, Y / Far, SaltMesa + Own) + .15f * Noise(X / 31., Y / 31., SaltMesa + 1 + Own);
		H += Z.Mesas * (Smooth((N + .02f) / .26f) + .8f * Smooth((N - .40f) / .24f));
	}
	if (Z.Channels > 0.f)
	{
		H -= Z.Channels * Smooth(float((21. - FromMiddle(AcrossRivers(Index, X, Y), FMath::Max(double(Z.ChannelSize), 50.))) / 14.));
	}
	if (Z.Pool > -99.f) H = SmoothMax(H, Z.Base + Z.Pool, 1.2f);
	if (Z.Pattern == ELandPattern::Planks)
	{
		// Level around a pool, and the water lies a little lower than its rim.
		const float In = float(DeckPool(X, Y));
		H = FMath::Lerp(H, Z.Base + Z.Dunes * .5f, Smooth((In + 15.f) / 10.f)) - .7f * Smooth(In / 4.f);
	}
	FVector2D Hump;
	if (Kicker(Z, Index, X, Y, Hump))
	{
		const float D = float(FVector2D(X - Hump.X, Y - Hump.Y).Size()) / KickerRadius;
		if (D < 1.f) H += Z.Kickers * (1.f - D * D);
	}
	if (Z.Pattern > ELandPattern::Pistes) H = NewHeight(Z, Index, X, Y, H);
	return H;
}

int32 FEndlessLand::YardOf(FIntPoint Patch) const
{
	const int32 Many = Zones[KindOf(Patch.X, Patch.Y)].Yards.Num();
	if (Many == 0) return INDEX_NONE;
	// In turn, so that neighbours don't show the same one.
	const int32 Turn = Patch.X + (Many % 2 == 0 ? Many / 2 + (Many == 2 ? 0 : 1) : 2) * Patch.Y + int32(Chance(0, 0, 1) * 60.f);
	return ((Turn % Many) + Many) % Many;
}

const FEndlessLand::FYardAt& FEndlessLand::YardAt(FIntPoint Patch) const
{
	// Every point of the ground asks for this, and the answer is dear. Each thread keeps its own last ones, so nobody waits.
	static thread_local FYardAt Kept[16];
	FYardAt& Y = Kept[(Patch.X & 3) | (Patch.Y & 3) << 2];
	if (Y.Land == Number && Y.Patch == Patch) return Y;
	Y.Land = Number; Y.Patch = Patch; Y.bRoad = false; Y.Form = EYardForm::Flat; Y.High = 0.f;
	Y.Middle = Middle(Patch) / 100.;
	const double Turn = FMath::DegreesToRadians(double(YardTurn(Patch)));
	Y.Along = FVector2D(FMath::Cos(Turn), FMath::Sin(Turn));
	// The start has a yard of its own, and its sight stands beside it.
	if (Patch == FIntPoint(0, 0)) return Y;
	const FLandZone& Z = Zones[KindOf(Patch.X, Patch.Y)];
	if (const int32 Yard = YardOf(Patch); Yard != INDEX_NONE) { Y.Form = Z.Yards[Yard].Form; Y.High = Z.Yards[Yard].High; }
	if (!HasRoad(Z)) return Y;
	// A way to the nearest road, if one is near.
	for (double Far = 34.; Far < 190. && !Y.bRoad; Far += 7.) for (int32 i = 0; i < 24; ++i)
	{
		const double A = i * UE_PI / 12.;
		const FVector2D P = Y.Middle + FVector2D(FMath::Cos(A), FMath::Sin(A)) * Far;
		if (FMath::Abs(PisteAt(P.X, P.Y)) > 5.) continue;
		const FLandMix There = MixAt(P * 100.);
		if (There.Patch != Patch || There.ToEdge < 14.f) continue;
		Y.Road = P; Y.bRoad = true;
		break;
	}
	return Y;
}

double FEndlessLand::RoadLine(const FLandMix& Mix, double X, double Y) const
{
	const double Road = PisteAt(X, Y);
	if (Mix.Patch == FIntPoint(0, 0) || Zones[Mix.Main].Yards.IsEmpty()) return Road;
	const FYardAt& Yard = YardAt(Mix.Patch);
	const FVector2D P = FVector2D(X, Y) - Yard.Middle;
	const double Far = P.Size();
	double Best = FMath::Abs(Far - YardRoad);
	if (Yard.bRoad)
	{
		// The way begins at the round road and ends in the middle of the big one.
		const FVector2D End = Yard.Road - Yard.Middle;
		const double Long = End.Size(), T = FMath::Clamp((P.X * End.X + P.Y * End.Y) / (Long * Long), YardRoad / Long, 1.);
		Best = FMath::Min(Best, (P - End * T).Size());
	}
	// It keeps the side of the big road, so nothing jumps where one becomes the other.
	return Best < FMath::Abs(Road) ? (Road < 0. ? -Best : Best) : Road;
}

float FEndlessLand::MixHeight(const FLandMix& Mix, double X, double Y) const
{
	float H = 0.f;
	for (int32 i = 0; i < Mix.Num; ++i) H += Mix.Share[i] * ZoneHeight(Zones[Mix.Zone[i]], Mix.Zone[i], X, Y);
	return H;
}

float FEndlessLand::YardHeight(const FLandMix& Mix, double X, double Y, float H) const
{
	if (Mix.Patch == FIntPoint(0, 0) || Mix.ToEdge <= 0.f) return H;
	const FYardAt& Yard = YardAt(Mix.Patch);
	const FLandZone& Z = Zones[Mix.Main];
	const FVector2D P = FVector2D(X, Y) - Yard.Middle;
	// X along its own front, Y to its side.
	const double Far = P.Size(), A = P.X * Yard.Along.X + P.Y * Yard.Along.Y, B = P.Y * Yard.Along.X - P.X * Yard.Along.Y;
	const float R = float(Far), High = Yard.High, Side = float(FMath::Abs(B)), Slope = FMath::Max(High * 1.45f, 6.f);
	float Up = 0.f, Level = YardFlat, Full = YardFull;
	switch (Yard.Form)
	{
	case EYardForm::Hill: Level = 30.f + High * 3.6f; Up = High * (1.f - Smooth((R - 36.f) / (High * 3.6f))); break;
	case EYardForm::Crater:
	{
		const float Wide = High * 3.6f, T = (R - 36.f) / Wide;
		Level = 30.f + Wide;
		Up = T < 1.f ? High * (1.25f * Smooth(T) - 1.f) : High * .25f * (1.f - Smooth((T - 1.f) * Wide / 18.f));
		break;
	}
	case EYardForm::Ring:
		Level = 88.f;
		Up = High * Smooth((R - 42.f) / (High * 2.2f)) * (1.f - Smooth((R - 46.f - High * 2.2f) / (High * 2.6f))) * Smooth((Side - 8.f) / (High * 1.6f));
		break;
	case EYardForm::Jump:
		Level = 95.f;
		for (int32 Lane = -1; Lane <= 1; Lane += 2)
		{
			const float Run = float(A * Lane), Off = FMath::Abs(float(B * Lane) - 62.f);
			if (Off > 9.f + Slope) continue;
			const float T = FMath::Clamp((Run + 78.f) / 84.f, 0.f, 1.f);
			Up += High * FMath::Pow(T, 2.1f) * (1.f - Smooth((Run - 6.f) / Slope)) * (1.f - Smooth((Off - 9.f) / Slope));
		}
		break;
	case EYardForm::Canyon:
		Level = 100.f;
		Up = High * Smooth((Side - 31.f) / Slope) * (1.f - Smooth((Side - 47.f - Slope) / (High * 2.2f))) * (1.f - Smooth((float(FMath::Abs(A)) - 48.f) / (High * 2.6f)));
		break;
	case EYardForm::Island:
		Level = 90.f;
		Up = -High * Smooth((R - 39.f) / 11.f) * (1.f - Smooth((R - 74.f) / 12.f)) * Smooth((Side - 7.f) / 8.f);
		break;
	case EYardForm::Dam:
	{
		Level = 118.f;
		const float Long = float(FMath::Abs(A)), Wall = float(FMath::Abs(B - 58.));
		Up = High * (1.f - Smooth((Wall - 7.f) / Slope)) * (1.f - Smooth((Long - 62.f) / (High * 4.f)));
		Up -= 7.f * Smooth((float(B) - 64.f - Slope) / 8.f) * (1.f - Smooth((float(B) - 102.f - Slope) / 9.f)) * (1.f - Smooth((Long - 66.f) / 14.f));
		break;
	}
	default: break;
	}
	if (Yard.Form == EYardForm::Flat) { const float T = Mix.ToMiddle; if (T >= Full) return H; return FMath::Lerp(H, FMath::Max(Z.Base + .4f * Z.Hills + .5f * Z.Mesas, Z.Base + Z.Pool + .8f), 1.f - Smooth((T - Level) / (Full - Level))); }
	Full = Level + 42.f;
	const float Edge = Smooth(Mix.ToEdge / 24.f);
	if (R >= Full && Up == 0.f) return H;
	const float Floor = FMath::Max(Z.Base + .4f * Z.Hills + .5f * Z.Mesas, Z.Base + Z.Pool + .8f);
	H = FMath::Lerp(H, Floor, Edge * (1.f - Smooth((R - Level) / (Full - Level)))) + Up * Edge;
	return Z.Pool > -99.f && Up < 0.f ? SmoothMax(H, Z.Base + Z.Pool, FMath::Clamp(-Up * Edge * .6f, .01f, 1.2f)) : H;
}

float FEndlessLand::Height(const FVector2D& At) const
{
	const double X = At.X / 100., Y = At.Y / 100.;
	const FLandMix Mix = MixAt(At);
	float H = MixHeight(Mix, X, Y);
	// A road is level from side to side and goes up and down with the land along it. Its edges rise and fall to the ground beside it.
	if (HasRoad(Zones[Mix.Main]) && !IsCity())
	{
		// The roads follow where this noise is 0, see PisteAt. Its slope says which way the middle lies and how far away.
		const auto Run = [this](double AX, double AY) { return double(Noise(AX / 90., AY / 260., SaltField)); };
		const double Value = Run(X, Y);
		const FVector2D Way((Run(X + 1., Y) - Run(X - 1., Y)) * .5, (Run(X, Y + 1.) - Run(X, Y - 1.)) * .5);
		const double Steep = Way.Size(), Off = Value / FMath::Max(Steep, .004);
		if (FMath::Abs(Off) < 19. && Steep > .004)
		{
			// At a steep side it cuts in only so far, or there would be a wall.
			const float Cut = MixHeight(Mix, X - Way.X / Steep * Off, Y - Way.Y / Steep * Off) - H;
			H += Cut / (1.f + FMath::Abs(Cut) / 4.f) * ((1.f - Smooth(float(FMath::Abs(Off) - 6.) / 13.f)) * Smooth((Mix.ShareOf(Mix.Main) - .5f) * 2.5f) * Smooth(float(Steep - .004) / .004f));
		}
		// Banks along it, like on the maps: here one side, there the other, and nothing in between.
		const FLandZone& Z = Zones[Mix.Main];
		if (const float Far = float(FMath::Abs(Off)); Z.Banks > 0.f && Far > 8.5f && Far < 36.f && Steep > .006)
		{
			float High = Smooth((Noise(X / 44., Y / 44., SaltField + 40) + .08f) / .36f) * Smooth((Far - 8.5f) / 12.f) * (1.f - Smooth((Far - 20.f) / 16.f));
			// Where the slope of the noise changes quickly, the way to the road is only a guess.
			High *= Smooth(float(Steep - .006) / .009f);
			if (Z.Pattern == ELandPattern::Airfield) High *= Smooth(float(FromMiddle(X, RunwayStrip) - RunwayWide * .5 - 1.) / 10.f) * Smooth(float(FromMiddle(Y, BeltStrip) - BeltWide * .5 - 1.) / 10.f);
			if (High > 0.f) H += Z.Banks * High * Smooth((H - Z.Base - Z.Pool - .8f) / 3.f) * Smooth((Mix.ShareOf(Mix.Main) - .5f) * 2.f);
		}

	}
	if (!IsCity()) H = YardHeight(Mix, X, Y, H);
	const double FromStart = FMath::Sqrt(X * X + Y * Y);
	if (FromStart < StartFull) H = FMath::Lerp(Zones[Main].Base, H, Smooth(float((FromStart - StartFlat) / (StartFull - StartFlat))));
	return H * 100.f;
}

FVector FEndlessLand::Normal(const FVector2D& At) const
{
	constexpr double Step = 50.;
	const double DX = double(Height(At + FVector2D(Step, 0.))) - Height(At - FVector2D(Step, 0.)), DY = double(Height(At + FVector2D(0., Step))) - Height(At - FVector2D(0., Step));
	return FVector(-DX, -DY, 2. * Step).GetSafeNormal();
}

void FEndlessLand::HumpsIn(const FVector2D& From, double Wide, TArray<TPair<FVector2D, int32>>& Out) const
{
	const double X = From.X / 100., Y = From.Y / 100., Size = Wide / 100.;
	for (int32 i = 0; i < Zones.Num(); ++i)
	{
		const FLandZone& Z = Zones[i];
		if (Z.Kickers <= 0.f) continue;
		const double Square = FMath::Max(double(Z.KickerSize), 40.);
		for (int32 CY = int32(FMath::FloorToDouble(Y / Square)); CY * Square < Y + Size; ++CY) for (int32 CX = int32(FMath::FloorToDouble(X / Square)); CX * Square < X + Size; ++CX)
		{
			FVector2D Hump;
			if (!Kicker(Z, i, (CX + .5) * Square, (CY + .5) * Square, Hump) || Hump.X < X || Hump.Y < Y || Hump.X >= X + Size || Hump.Y >= Y + Size) continue;
			// Where two lands meet a hump is only half there, and a sight's yard and the start have none.
			const FLandMix Mix = MixAt(Hump * 100.);
			if (Mix.ShareOf(i) < .85f || (Mix.Patch != FIntPoint(0, 0) && Mix.ToMiddle < YardWide(Mix.Patch)) || Hump.Size() < StartFull * .8) continue;
			Out.Emplace(Hump * 100., i);
		}
	}
}

float FEndlessLand::PoolShare(const FVector2D& At, const FLandMix& Mix, float HeightCm) const
{
	float Sum = 0.f;
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Zones[Mix.Zone[i]];
		const float Enough = Smooth((Mix.Share[i] - .5f) / .3f);
		if (Z.Pool > -99.f) Sum += Smooth((.75f - (HeightCm / 100.f - Z.Base - Z.Pool)) / .4f) * Enough;
		else if (Z.Pattern == ELandPattern::Planks && Enough > 0.f) Sum += Smooth(float(DeckPool(At.X / 100., At.Y / 100.)) / 3.f) * Enough;
	}
	return FMath::Min(Sum, 1.f);
}

float FEndlessLand::WaterAt(const FVector2D& At, const FLandMix& Mix, float HeightCm) const
{
	const float Under = HeightCm - 60.f;
	float Best = Under;
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Zones[Mix.Zone[i]];
		const float Enough = Smooth((Mix.Share[i] - .55f) / .25f);
		if (Enough <= 0.f) continue;
		if (Z.Pool > -99.f) Best = FMath::Lerp(Under, (Z.Base + Z.Pool + .45f) * 100.f, Enough);
		else if (Z.Pattern == ELandPattern::Planks && DeckPool(At.X / 100., At.Y / 100.) > -5.) Best = FMath::Lerp(Under, (Z.Base + Z.Dunes * .5f - .25f) * 100.f, Enough);
	}
	return Best;
}

double FEndlessLand::AcrossRivers(int32 Index, double X, double Y) const
{
	const double Turn = Roll(Index, 9, SaltChannel) * 2. * UE_PI;
	return X * FMath::Cos(Turn) + Y * FMath::Sin(Turn) + 26. * Noise(X / 210., Y / 210., SaltChannel + 1 + uint32(Index) * 16u);
}

FVector2f FEndlessLand::River(const FVector2D& At, const FLandMix& Mix) const
{
	const FLandZone& Z = Zones[Mix.Main];
	if (Z.Channels <= 0.f) return FVector2f::ZeroVector;
	const double X = At.X / 100., Y = At.Y / 100.;
	const float Deep = Smooth(float((19. - FromMiddle(AcrossRivers(Mix.Main, X, Y), FMath::Max(double(Z.ChannelSize), 50.))) / 9.)) * Smooth((Mix.ShareOf(Mix.Main) - .5f) / .3f);
	if (Deep <= 0.f) return FVector2f::ZeroVector;
	const FVector2D Up = FVector2D(AcrossRivers(Mix.Main, X + 1., Y) - AcrossRivers(Mix.Main, X - 1., Y), AcrossRivers(Mix.Main, X, Y + 1.) - AcrossRivers(Mix.Main, X, Y - 1.)).GetSafeNormal();
	return FVector2f(float(-Up.Y), float(Up.X)) * Deep;
}

FVector2f FEndlessLand::Belt(const FVector2D& At, const FLandMix& Mix) const
{
	if (Zones[Mix.Main].Pattern != ELandPattern::Airfield || FromMiddle(At.Y / 100., BeltStrip) > BeltWide * .5) return FVector2f::ZeroVector;
	// Neighbouring belts run opposite ways.
	const bool bBack = int32(FMath::FloorToDouble(At.Y / 100. / BeltStrip)) & 1;
	return FVector2f((bBack ? -1.f : 1.f) * Smooth((Mix.ShareOf(Mix.Main) - .5f) / .3f), 0.f);
}

FVector2f FEndlessLand::Belt(const FVector2D& At) const
{
	return FromMiddle(At.Y / 100., BeltStrip) > BeltWide * .5 ? FVector2f::ZeroVector : Belt(At, MixAt(At));
}

float FEndlessLand::Runway(const FVector2D& At, const FLandMix& Mix) const
{
	if (Zones[Mix.Main].Pattern != ELandPattern::Airfield || FromMiddle(At.X / 100., RunwayStrip) > RunwayWide * .5) return 0.f;
	return Smooth((Mix.ShareOf(Mix.Main) - .5f) / .3f);
}

double FEndlessLand::FieldEdge(const FVector2D& At, bool bLanes) const
{
	const double X = At.X / 100., Y = At.Y / 100.;
	constexpr double Square = 60.;
	const int32 CX = int32(FMath::FloorToDouble(X / Square)), CY = int32(FMath::FloorToDouble(Y / Square));
	// Lanes between the squares, wide enough for a crowd.
	double Lane = bLanes ? 24. - FMath::Max(FromMiddle(X, Square), FromMiddle(Y, Square)) : 10.;
	if (Lane <= 0.) return Lane;
	const float Kind = Roll(CX, CY, SaltField);
	if (Kind < .3f) return -10.;
	// Cut for the road and around a sight.
	const FLandMix Mix = MixAt(At);
	Lane = FMath::Min3(Lane, FMath::Abs(RoadLine(Mix, X, Y)) - 9., Mix.Patch == FIntPoint(0, 0) ? 10. : Mix.ToMiddle - YardWide(Mix.Patch) + 26.);
	if (Lane <= -10.) return -10.;
	if (Kind > .55f) return FMath::Min(Lane, 10.);
	// Somebody was here at night: rings, with a round place in the middle.
	const double Away = FMath::Sqrt(FMath::Square(X - (CX + .5) * Square) + FMath::Square(Y - (CY + .5) * Square));
	return FMath::Clamp(FMath::Min(Lane, FMath::Max(Away - 21., 2.5 - FMath::Abs(Away - 11.5))), -10., 10.);
}

double FEndlessLand::PisteAt(double X, double Y) const
{
	if (IsCity())
	{
		const double DX = X - FMath::FloorToDouble(X / Block + .5) * Block, DY = Y - FMath::FloorToDouble(Y / Block + .5) * Block;
		return FMath::Abs(DX) < FMath::Abs(DY) ? DX : DY;
	}
	const auto Run = [this](double AX, double AY) { return double(Noise(AX / 90., AY / 260., SaltField)); };
	const double Here = Run(X, Y), DX = (Run(X + 1., Y) - Run(X - 1., Y)) * .5, DY = (Run(X, Y + 1.) - Run(X, Y - 1.)) * .5;
	return FMath::Clamp(Here / FMath::Max(FMath::Sqrt(DX * DX + DY * DY), .004), -90., 90.);
}

bool FEndlessLand::ToRoad(FVector2D& At, double Beside, float& Yaw) const
{
	FVector2D P = At / 100.;
	for (int32 i = 0; i < 4; ++i)
	{
		const double Here = PisteAt(P.X, P.Y);
		if (FMath::Abs(Here) > 45.) return false;
		const FVector2D Up = FVector2D(PisteAt(P.X + 1., P.Y) - PisteAt(P.X - 1., P.Y), PisteAt(P.X, P.Y + 1.) - PisteAt(P.X, P.Y - 1.)).GetSafeNormal();
		if (Up.IsNearlyZero()) return false;
		P += Up * FMath::Clamp(Beside - Here, -30., 30.);
		Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(Up.X, -Up.Y)));
	}
	At = P * 100.;
	return FMath::Abs(PisteAt(P.X, P.Y) - Beside) < 1.5 && HasRoad(ZoneAt(At));
}

float FEndlessLand::RedGround(double X, double Y) const
{
	// Broad tongues of bare red rock between the sand. Both the paint and the sand's edge follow them.
	return Smooth((Noise(X / 64., Y / 38., SaltPaint + 5) + .3f * Noise(X / 17., Y / 17., SaltPaint + 6) + .16f) / .22f);
}

FLandLook FEndlessLand::LookAt(const FLandMix& Mix, const FVector2D& At, float HeightCm, const FVector& Up) const
{
	FLandLook L;
	const double X = At.X / 100., Y = At.Y / 100.;
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Zones[Mix.Zone[i]];
		const float Share = Mix.Share[i], Over = HeightCm / 100.f - Z.Base;
		if (Z.Pattern != ELandPattern::Planks && Zones[Mix.Main].Pattern != ELandPattern::Planks) L.PoolAirport.X += Share * Z.RoadPale * 10.f;
		if (Z.AirGravity < .9f) L.DesertMoon.Y += Share;
		if (HasRoad(Z)) L.Piste.X = FMath::Clamp(RoadLine(Mix, X, Y), -90., 90.);
		switch (Z.Pattern)
		{
		case ELandPattern::Strata:
			// Sand lies in the valleys, and the wind leaves patches of it on the tops.
			L.DesertMoon.X += Share;
			L.Own += Share * Smooth(.5f - (Over - .22f * Z.Mesas - 1.2f * Noise(X / 37., Y / 37., SaltPaint + 1)) / FMath::Max(.3f * Z.Mesas, 1.f)) * Smooth(float(Up.Z - .86) / .08f) * (1.f - Z.SpotShare * RedGround(X, Y));
			break;
		case ELandPattern::Pistes: L.SnowDeck.X += Share; break;
		case ELandPattern::Planks: L.SnowDeck.Y += Share; L.PoolAirport.X = FMath::Clamp(DeckPool(X, Y), -20., 20.); break;
		case ELandPattern::Airfield: L.PoolAirport.Y += Share; break;
		case ELandPattern::Fields: if (Share > .55f) L.Piste.Y = FieldEdge(At, false); break;
		default: NewLook(Z, X, Y, L); break;
		}
		if (Z.Pool > -99.f && Z.Pattern != ELandPattern::Pistes)
		{
			const float Slope = float(FMath::Sqrt(FMath::Max(0., 1. - Up.Z * Up.Z)) / FMath::Max(Up.Z, .2));
			L.Own += Share * Smooth((Z.Pool + 1.05f + Slope * 2.f - Over) / (.55f + Slope * 2.f));
		}
	}
	return L;
}

FLinearColor FEndlessLand::Paint(const FLandMix& Mix, const FVector2D& At, float HeightCm, const FVector& Up, bool bPatterns) const
{
	const double X = At.X / 100., Y = At.Y / 100.;
	const float Patches = .5f * Noise(X / 23., Y / 23., SaltPaint), Cliff = Smooth(float(.90 - Up.Z) / .16f);
	FLinearColor Sum(0.f, 0.f, 0.f, 0.f);
	for (int32 i = 0; i < Mix.Num; ++i)
	{
		const FLandZone& Z = Zones[Mix.Zone[i]];
		const float Over = HeightCm / 100.f - Z.Base;
		const float Tall = FMath::Max(Z.Hills + Z.Dunes + Z.Craters + Z.Mesas * 1.4f + Z.Channels * .5f, 1.f), T = Smooth(.5f + .5f * Over / Tall + Patches);
		FLinearColor C = FMath::Lerp(Z.Low, Z.High, T);
		float Grown = 1.f;
		if (Z.TopFrom > -99.f)
		{
			// Grass, darker here and drier there, with an edge that runs in and out.
			const float Dry = .5f + .5f * Noise(X / 41., Y / 41., SaltPaint + 2);
			const FLinearColor Grass = FMath::Lerp(FLinearColor(Z.Top.R * .45f, Z.Top.G * .82f, Z.Top.B * .8f), FLinearColor(FMath::Min(Z.Top.R * 1.75f, 1.f), FMath::Min(Z.Top.G * 1.25f, 1.f), Z.Top.B), Dry);
			Grown = Smooth((Over - Z.TopFrom + 2.2f * Patches) / 1.1f);
			C = FMath::Lerp(C, Grass, Grown);
		}
		if (Z.SpotShare > 0.f) C = FMath::Lerp(C, Z.Spot, Grown * Z.SpotShare * (Z.Pattern == ELandPattern::Strata ? RedGround(X, Y) : Smooth((Noise(X / 31., Y / 31., SaltPaint + 3) - .12f) / .3f)));
		if (Z.RareShare > 0.f) C = FMath::Lerp(C, Z.Rare, Grown * Z.RareShare * Smooth((Noise(X / 19., Y / 19., SaltPaint + 4) - .38f) / .22f));
		float Rock = Cliff;
		switch (bPatterns ? Z.Pattern : ELandPattern::Plain)
		{
		case ELandPattern::Strata:
		{
			// Every slope shows the same layers at the same height, like cut cake.
			static const float Layers[] = { .55f, 1.f, .72f, 1.35f, .62f, .9f };
			const float L = Layers[(int32(FMath::FloorToFloat(HeightCm / 100.f / 1.7f)) % 6 + 6) % 6];
			C = FMath::Lerp(C, Z.Steep * L + FLinearColor(.10f, .045f, .02f) * FMath::Max(0.f, L - 1.f), Smooth(float(.985 - Up.Z) / .07f));
			Rock = 0.f;
			break;
		}
		case ELandPattern::Planks:
		{
			// Boards 12 m wide with a dark seam between them: the ground has a colour every 3 m, and anything finer would blur.
			const int32 Board = int32(FMath::FloorToDouble(Y / 12. + .125));
			C = FMath::Lerp(Z.Low, Z.High, Roll(Board, int32(FMath::FloorToDouble(X / 60. + .5 * (Board & 1))), SaltPlank));
			if (Y - (Board - .125) * 12. < 3.) C = Z.Steep;
			// The road is a red running track.
			const double Track = FMath::Abs(RoadLine(Mix, X, Y));
			if (Track < 6.5) C = FLinearColor(.62f, .07f, .05f);
			else if (Track < 8.) C = FLinearColor(.06f, .016f, .018f);
			const float In = float(DeckPool(X, Y));
			C = FMath::Lerp(C, FLinearColor(.93f, .95f, .93f), Smooth((In + 6.f) / 2.f));
			C = FMath::Lerp(C, Z.Water * (1.f + .5f * Patches), Smooth(In / 3.f));
			break;
		}
		case ELandPattern::Airfield:
		{
			const double Side = FromMiddle(Y, BeltStrip), Way = FromMiddle(X, RunwayStrip);
			if (Side < BeltWide * .5)
			{
				const bool bBack = int32(FMath::FloorToDouble(Y / BeltStrip)) & 1;
				const double Arrow = (bBack ? X : -X) - Side * .9;
				const bool bYellow = Arrow - FMath::FloorToDouble(Arrow / 15.) * 15. < 5.5;
				C = Side > BeltWide * .5 - 2.8 ? FLinearColor(.80f, .32f, .03f) : bYellow ? FLinearColor(.95f, .62f, .05f) : FLinearColor(.05f, .055f, .07f);
			}
			else if (Way < RunwayWide * .5)
			{
				const bool bDash = Way < 2. && Y - FMath::FloorToDouble(Y / 24.) * 24. < 13.;
				C = bDash || Way > RunwayWide * .5 - 2.6 ? FLinearColor(.9f, .9f, .88f) : FLinearColor(.075f, .08f, .10f);
			}
			break;
		}
		case ELandPattern::Fields:
			if (InField(At)) C = FMath::Lerp(FLinearColor(.17f, .20f, .03f), FLinearColor(.30f, .30f, .05f), T);
			break;
		case ELandPattern::Pistes:
		{
			// Groomed runs between the powder.
			const float Run = Noise(X / 90., Y / 260., SaltField);
			if (FMath::Abs(Run) < .16f) C = FMath::Lerp(C, (int32(FMath::FloorToDouble(X / 3.)) & 1) ? FLinearColor(.55f, .74f, .95f) : FLinearColor(.80f, .90f, 1.f), .75f);
			break;
		}
		default: if (bPatterns && NewPaint(Z, X, Y, C)) Rock = 0.f; break;
		}
		C = FMath::Lerp(C, Z.Steep, Rock);
		if (Z.Pool > -99.f && (bPatterns || Z.Pattern == ELandPattern::Pistes))
		{
			const float Above = Over - Z.Pool, Enough = Smooth((Mix.Share[i] - .4f) / .3f);
			// Wet ground at the shore, about as wide on a steep one as on a flat one, or it would fall between the points of the ground.
			const float Slope = float(FMath::Sqrt(FMath::Max(0., 1. - Up.Z * Up.Z)) / FMath::Max(Up.Z, .2)), Soft = FMath::Max(.4f, Slope * 3.f), Foam = FMath::Max(.6f, Slope * 5.f);
			C = FMath::Lerp(C, C * .72f, Enough * Smooth((.75f + Foam + .25f - Above) / Foam));
			C = FMath::Lerp(C, Z.Water * (1.f + .5f * Patches), Enough * Smooth((.55f + Soft * .5f - Above) / Soft));
		}
		Sum = Sum + C * Mix.Share[i];
	}
	Sum.A = 1.f;
	return Sum;
}
