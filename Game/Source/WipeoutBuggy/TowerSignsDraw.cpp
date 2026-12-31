// How the signs look. Apart from what they are read from, so that the tower defense in the browser can paint them too.
#include "TowerSigns.h"
#include "SignKit.h"

namespace TowerSigns
{
	using namespace Sign;

	const TCHAR* Name(int32 Kind)
	{
		static const TCHAR* Names[] = { TEXT("Crowds"), TEXT("Strong"), TEXT("Slow"), TEXT("Flyers"), TEXT("Far") };
		return Kind >= 0 && Kind < Count ? Names[Kind] : TEXT("");
	}

	FLinearColor Color(int32 Kind)
	{
		static const FLinearColor Colors[] = { Water, Red, Hex(0x17A7B8), Green, Hex(0x8D6BE8) };
		return Kind >= 0 && Kind < Count ? Colors[Kind] : NavyLight;
	}

	void Draw(const FPainter& P, int32 Kind, FVector2f Centre, float Radius, bool bDisc)
	{
		if (Kind < 0 || Kind >= Count) return;
		const auto At = [Centre, Radius](float X, float Y) { return Centre + FVector2f(X, Y) * (Radius / 20.f); };
		const float Stroke = FMath::Max(1.7f, Radius * .15f);
		if (bDisc) P.Circle(Centre, Radius, Color(Kind), Stroke, Ink);
		if (Kind == Crowds)
		{
			for (float X : { -8.f, 8.f, 0.f })
			{
				const float Y = X == 0.f ? -2.f : 0.f;
				P.Circle(At(X, Y - 4), Radius * .225f, Cream, X == 0.f ? Stroke * .4f : 0.f, Color(Kind));
				P.Fill(At(X - 5, Y + 2), { Radius * .5f, Radius * .4f }, Cream, Stroke);
			}
		}
		else if (Kind == Strong || Kind == Flyers)
		{
			const auto Triangle = [&](FVector2f A, FVector2f B, FVector2f C) { P.Shape(TArray<FVector2f>{ A, B, C }, Cream); };
			if (Kind == Strong)
			{
				P.Fill(At(-10, 2), { Radius, Radius * .32f }, Cream, 1.f);
				Triangle(At(-10, 6), At(-13, -8), At(4, 6));
				Triangle(At(10, 6), At(13, -8), At(-4, 6));
				Triangle(At(-9, 6), At(0, -12), At(9, 6));
			}
			else
			{
				// Three separated flight feathers and the rounded shoulder of the wing.
				P.Circle(At(-7, 5), Radius * .30f, Cream);
				for (int32 I = 0; I < 3; ++I)
				{
					const float Y = -12.f + 7.f * I, X = 14.f - 2.f * I;
					P.Shape(TArray<FVector2f>{ At(-11, 3 + 3 * I), At(-6, Y + 4), At(X, Y), At(X - 4, Y + 5), At(-3, Y + 8) }, Cream);
					if (I < 2) P.Line(TArray<FVector2f>{ At(-2, Y + 8), At(X - 2, Y + 5) }, Color(Kind), Stroke * .8f);
				}
			}
		}
		else
		{
			if (Kind == Far) P.Circle(Centre, Radius * .52f, Color(Kind), Stroke, Cream);
			for (int32 K = 0; K < (Kind == Far ? 4 : 6); ++K)
			{
				const float A = K * PI / (Kind == Far ? 2.f : 3.f);
				const FVector2f F(FMath::Cos(A), FMath::Sin(A)), S(-F.Y, F.X);
				P.Line(TArray<FVector2f>{ Centre + F * (Kind == Far ? Radius * .31f : 0.f), Centre + F * (Radius * .74f) }, Cream, Stroke);
				if (Kind == Slow)
				{
					const FVector2f Tip = Centre + F * (Radius * .58f);
					P.Line(TArray<FVector2f>{ Tip - S * (.18f * Radius), Centre + F * (.36f * Radius), Tip + S * (.18f * Radius) }, Cream, Stroke * .7f);
				}
			}
		}
	}
}
