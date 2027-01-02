// The ground of the lands that no map of the game has: the amusement park, the city and the bed. Each has a pattern of its own and a recipe in Tools/shaders, which draws the same paths and plazas pixel by pixel.
// They lie alone: none of them fits another land, and none fits them.
#include "EndlessLand.h"

namespace
{
	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** The park's plazas stand in rows like bottles in a crate, so straight paths lead from each one to the six around it. Shaders/trip_park.hlsl has the same numbers. */
	constexpr double PlazaStep = 150., PlazaRow = 129.9038;
	/** How wide a square of the quilt is. Shaders/trip_nap.hlsl has the same number. */
	constexpr double SquareMetres = 24.;
	double ToLine(double At, double Every) { return FMath::Abs(At - FMath::FloorToDouble(At / Every + .5) * Every); }
}

int32 FEndlessLand::BlockKind(int32 X, int32 Y) const
{
	const float K = Chance(X, Y, 61);
	return K < .58f ? 0 : K < .82f ? 1 : 2;
}

double FEndlessLand::Plaza(double X, double Y, FVector2D& Middle)
{
	const auto Try = [&](double Row, double& Best)
	{
		const double Shift = FMath::Abs(FMath::Fmod(Row, 2.)) > .5 ? PlazaStep * .5 : 0., PX = (FMath::FloorToDouble((X - Shift) / PlazaStep + .5)) * PlazaStep + Shift, PY = Row * PlazaRow;
		const double Far = FMath::Square(X - PX) + FMath::Square(Y - PY);
		if (Far < Best) { Best = Far; Middle = FVector2D(PX, PY); }
	};
	const double Row = FMath::FloorToDouble(Y / PlazaRow);
	double Best = TNumericLimits<double>::Max();
	Try(Row, Best); Try(Row + 1., Best);
	return FMath::Sqrt(Best);
}

double FEndlessLand::SpeedBump(double X, double Y, bool bAcross) const
{
	// Of the streets along Y, or of those across.
	const double Side = bAcross ? Y : X, Along = bAcross ? X : Y;
	if (ToLine(Side, Block) > 11. || Chance(FMath::FloorToInt32(Side / Block + .5), FMath::FloorToInt32(Along / Block), bAcross ? 63 : 62) > .4f) return -10.;
	return FMath::Max(8. - FMath::Abs(Along - (FMath::FloorToDouble(Along / Block) + .5) * Block), -10.);
}

bool FEndlessLand::OnPath(double X, double Y) const
{
	if (IsCity())
	{
		const int32 BX = FMath::FloorToInt32(X / Block), BY = FMath::FloorToInt32(Y / Block);
		return BlockKind(BX, BY) != 1 || FMath::Max(FMath::Abs(X - (BX + .5) * Block), FMath::Abs(Y - (BY + .5) * Block)) > 24.;
	}
	FVector2D Middle;
	if (Plaza(X, Y, Middle) < 21.5) return true;
	// Also where a path was never finished: then there's a gap in the trees, and nobody knows why.
	for (const FVector2D& D : { FVector2D(0., 1.), FVector2D(-.8660254, .5), FVector2D(-.8660254, -.5) })
	{
		const double Off = X * D.X + Y * D.Y;
		if (FMath::Abs(Off - FMath::FloorToDouble(Off / PlazaRow + .5) * PlazaRow) < 4.4) return true;
	}
	return false;
}

float FEndlessLand::NewHeight(const FLandZone& Z, int32 Index, double X, double Y, float H) const
{
	if (Z.Pattern == ELandPattern::Park)
	{
		// The roads are roller coasters: long soft humps that come and go, and never one on a plaza.
		const double Road = FMath::Abs(PisteAt(X, Y));
		const float On = Smooth(float(15. - Road) / 8.f) * Smooth(.25f + 1.3f * Noise(X / 150., Y / 150., 9100u));
		if (On > 0.f) H += On * 1.5f * (1.f - FMath::Cos(float(FMath::Fmod((X * .35 + Y) / 38., 1.)) * UE_TWO_PI));
		FVector2D Middle;
		const double Far = Plaza(X, Y, Middle);
		if (Far < 40.) H = FMath::Lerp(Z.Base + Z.Hills * .8f * Noise(Middle.X / FMath::Max(double(Z.HillSize), 10.), Middle.Y / FMath::Max(double(Z.HillSize), 10.), 1000u + uint32(Index) * 16u), H, Smooth(float(Far - 21.) / 19.f));
	}
	else if (Z.Pattern == ELandPattern::City)
	{
		// Every block lies level, and the streets between them take care of the difference.
		const double BX = FMath::FloorToDouble(X / Block - .5), BY = FMath::FloorToDouble(Y / Block - .5);
		const auto Level = [&](double I, double J) { return Z.Hills * .8f * Noise((I + .5) * Block / FMath::Max(double(Z.HillSize), 10.), (J + .5) * Block / FMath::Max(double(Z.HillSize), 10.), 1000u + uint32(Index) * 16u); };
		const float U = Smooth(float(.5 + (X / Block - .5 - BX - .5) * Block / 25.)), V = Smooth(float(.5 + (Y / Block - .5 - BY - .5) * Block / 25.));
		H = Z.Base + FMath::Lerp(FMath::Lerp(Level(BX, BY), Level(BX + 1., BY), U), FMath::Lerp(Level(BX, BY + 1.), Level(BX + 1., BY + 1.), U), V);
		// Speed bumps. Somebody mixed up centimetres and metres.
		for (const bool bAcross : { false, true })
			if (const double In = SpeedBump(X, Y, bAcross); In > 0.) H += Z.Mesas * .5f * (1.f - FMath::Cos(float(FMath::Min(In / 8., 1.)) * UE_PI)) * Smooth(float(11. - ToLine(bAcross ? Y : X, Block)) / 2.5f);
	}
	else if (Z.Pattern == ELandPattern::Nap)
	{
		// Stuffed squares with a seam between them, and the legs of somebody tall. The road is ironed flat.
		const float Seam = float(FMath::Min(ToLine(X, SquareMetres), ToLine(Y, SquareMetres))), Road = Smooth(float(FMath::Abs(PisteAt(X, Y)) - 5.) / 7.f);
		H += .9f * Road * (Smooth(Seam / 7.f) - .6f);
		const double Across = X * .9211 + Y * .3894 + 22. * Noise(X / 240., Y / 240., 9300u), Leg = FMath::Abs(FMath::Abs(Across - (FMath::FloorToDouble(Across / 330.) + .5) * 330.) - 27.);
		H += 7.5f * Smooth(float(20. - Leg) / 18.f) * Smooth(.35f + 1.2f * Noise(X / 210., Y / 210., 9301u));
	}
	return H;
}

void FEndlessLand::NewLook(const FLandZone& Z, double X, double Y, FLandLook& L) const
{
	if (Z.Pattern == ELandPattern::Park) L.Own = Smooth(.5f + .8f * Noise(X / 27., Y / 27., 9200u));
	else if (Z.Pattern == ELandPattern::City) {
		L.Own = BlockKind(FMath::FloorToInt32(X / Block), FMath::FloorToInt32(Y / Block)) * .5f;
		L.Piste.Y = FMath::Max(SpeedBump(X, Y, false), SpeedBump(X, Y, true));
	}
}

bool FEndlessLand::NewPaint(const FLandZone& Z, double X, double Y, FLinearColor& C) const
{
	if (Z.Pattern == ELandPattern::Park)
	{
		FVector2D Middle;
		const double Far = Plaza(X, Y, Middle), Road = FMath::Abs(PisteAt(X, Y));
		if (Road < 9.) C = Road > 7.8 ? FLinearColor(.75f, .55f, .2f) : FLinearColor(.10f, .07f, .17f);
		else if (Far < 20.) C = (int32(Far / 4.) & 1) ? FLinearColor(.42f, .16f, .2f) : FLinearColor(.5f, .42f, .3f);
		return true;
	}
	if (Z.Pattern == ELandPattern::City)
	{
		const double Road = FMath::Abs(PisteAt(X, Y));
		const int32 Kind = BlockKind(FMath::FloorToInt32(X / Block), FMath::FloorToInt32(Y / Block));
		C = Road < 8. ? (Road < .25 ? FLinearColor(.8f, .6f, .2f) : FLinearColor(.07f, .075f, .1f)) : Road < 12.5 ? FLinearColor(.42f, .36f, .3f) : Kind == 1 ? Z.High : Kind == 2 ? FLinearColor(.12f, .12f, .15f) : FLinearColor(.5f, .36f, .26f);
		return true;
	}
	if (Z.Pattern == ELandPattern::Nap)
	{
		static const FLinearColor Cloth[] = { FLinearColor(.72f, .25f, .25f), FLinearColor(.75f, .55f, .28f), FLinearColor(.25f, .45f, .5f), FLinearColor(.65f, .6f, .48f), FLinearColor(.4f, .3f, .55f), FLinearColor(.35f, .5f, .3f) };
		C = FMath::Abs(PisteAt(X, Y)) < 5. ? FLinearColor(.25f, .3f, .36f) : Cloth[int32(Chance(FMath::FloorToInt32(X / SquareMetres), FMath::FloorToInt32(Y / SquareMetres), 64) * 6.f) % 6];
		return true;
	}
	return false;
}
