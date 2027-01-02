// The ground of the lands that no map of the game has: the amusement park. Each has a pattern of its own and a recipe in Tools/shaders, which draws the same paths and plazas pixel by pixel.
// They lie alone: none of them fits another land, and none fits them.
#include "EndlessLand.h"

namespace
{
	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** The park's plazas stand in rows like bottles in a crate, so straight paths lead from each one to the six around it. Shaders/trip_park.hlsl has the same numbers. */
	constexpr double PlazaStep = 150., PlazaRow = 129.9038;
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

bool FEndlessLand::OnPath(double X, double Y)
{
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
	return H;
}

void FEndlessLand::NewLook(const FLandZone& Z, double X, double Y, FLandLook& L) const
{
	if (Z.Pattern == ELandPattern::Park) L.Own = Smooth(.5f + .8f * Noise(X / 27., Y / 27., 9200u));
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
	return false;
}
