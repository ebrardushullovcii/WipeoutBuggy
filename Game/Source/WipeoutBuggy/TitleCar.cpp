#include "TitleCar.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TuneMenu.h"

namespace TitleCarDetail
{
	using namespace Sign;

	// The same numbers as in art/screens/work/title_motion.py, in seconds and metres. Lands hard, hops, lands softly, ducks, jumps high.
	constexpr int32 Frames = 52;
	constexpr float Fps = 30.f, Loop = Frames / Fps, Pull = 9.81f, Held = .21f;
	constexpr float Air1 = .413828f, Up1 = .32f, Down1 = Up1 + Air1, Up2 = 1.08f, Air2 = Loop - Up2;
	constexpr float V1 = Pull * Air1 * .5f, V2 = Pull * Air2 * .5f;
	/** The top of the hop, which is the old still picture. */
	constexpr float Still = Up1 + Air1 * .5f;
	/** Dots on a 1920 × 1080 screen for one metre, where the car is. */
	constexpr float Dots = 137.5f;
	/** The ground between the front wheels, where the honk's splash grows from. */
	const FVector2f Ground(1440.f, 1046.f);

	float Bend(float U, float T, float From, float To) { return T * (From * (U * U * U - 2.f * U * U + U) + To * (U * U * U - U * U)); }
	float Height(float T)
	{
		if (T < Up1) return .8f * Bend(T / Up1, Up1, -V2, V1);
		if (T < Down1) { const float Q = T - Up1; return V1 * Q - .5f * Pull * Q * Q; }
		if (T < Up2) return .8f * Bend((T - Down1) / (Up2 - Down1), Up2 - Down1, -V1, V2);
		const float Q = T - Up2; return V2 * Q - .5f * Pull * Q * Q;
	}
	bool InAir(float T) { return (T >= Up1 && T < Down1) || T >= Up2; }

	struct FSheet { FVector2f At = FVector2f::ZeroVector, Size = FVector2f::ZeroVector; int32 Cols = 1, Rows = 1; };
	struct FPlan { FSheet Ground, Back, Car, Front; bool bGood = false; };

	/** Where the layers go, as title-alive-pack.py wrote it. */
	const FPlan& Plan()
	{
		static const FPlan P = []
		{
			FPlan Out; FString Text; TSharedPtr<FJsonObject> Root;
			if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/title-alive.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return Out;
			const auto Read = [&Root](const TCHAR* Name, FSheet& S)
			{
				const TSharedPtr<FJsonObject>* O = nullptr; const TArray<TSharedPtr<FJsonValue>>* At = nullptr; const TArray<TSharedPtr<FJsonValue>>* Size = nullptr;
				if (!Root->TryGetObjectField(Name, O) || !(*O)->TryGetArrayField(TEXT("at"), At) || !(*O)->TryGetArrayField(TEXT("size"), Size) || At->Num() != 2 || Size->Num() != 2) return false;
				S.At = FVector2f(float((*At)[0]->AsNumber()), float((*At)[1]->AsNumber())); S.Size = FVector2f(float((*Size)[0]->AsNumber()), float((*Size)[1]->AsNumber()));
				(*O)->TryGetNumberField(TEXT("cols"), S.Cols); (*O)->TryGetNumberField(TEXT("rows"), S.Rows);
				return S.Cols > 0 && S.Rows > 0;
			};
			int32 N = 0;
			Out.bGood = Root->TryGetNumberField(TEXT("frames"), N) && N == Frames && Read(TEXT("ground"), Out.Ground) && Read(TEXT("back"), Out.Back) && Read(TEXT("car"), Out.Car) && Read(TEXT("front"), Out.Front)
				&& FMath::Min3(Out.Back.Cols * Out.Back.Rows, Out.Car.Cols * Out.Car.Rows, Out.Front.Cols * Out.Front.Rows) >= Frames;
			if (!Out.bGood) UE_LOG(LogTemp, Warning, TEXT("Title: title-alive.json doesn't fit this version, so the car stands still"));
			return Out;
		}();
		return P;
	}

	/** One picture of a sheet. Every use has a brush of its own, because each one shows another part. */
	void Cell(const FPainter& P, FSlateBrush& Brush, const TCHAR* Name, const FSheet& S, int32 Frame, FVector2f At, FVector2f Size, float Alpha = 1.f)
	{
		Brush = *Picture(Name);
		if (Brush.DrawAs == ESlateBrushDrawType::NoDrawType) return; // still on its way
		const FVector2f One(1.f / S.Cols, 1.f / S.Rows), From(One.X * (Frame % S.Cols), One.Y * (Frame / S.Cols));
		Brush.SetUVRegion(FBox2f(From, From + One));
		FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), &Brush, ESlateDrawEffect::None, FLinearColor(1, 1, 1, Alpha * P.Fade));
	}
}

bool FTitleCar::Ready()
{
	using namespace TitleCarDetail;
	return bAlive && Plan().bGood && HasPicture(TEXT("title-alive-ground")) && HasPicture(TEXT("title-alive-back")) && HasPicture(TEXT("title-alive-car")) && HasPicture(TEXT("title-alive-front"));
}

void FTitleCar::Step(double Now, bool bCalm)
{
	using namespace TitleCarDetail;
	const float Dt = FMath::Clamp(float(Now - Last), 0.f, .1f);
	Last = Now;
	if (At < 0.f || bCalm) { At = Still; HighFrom = HighTo = Splash = -1.f; bWants = false; return; } // it starts as the old picture
	if (Splash >= 0.f && (Splash += Dt * Speed) > 1.3f) Splash = -1.f;
	if (bWants && HighTo < 0.f && InAir(At))
	{
		// Too late in this jump: it lands first, and goes up with the next one.
		const float From = At < Down1 ? Up1 : Up2, To = At < Down1 ? Down1 : Loop;
		if ((At - From) / (To - From) < .6f) { HighFrom = At; HighTo = To; bWants = false; }
	}
	// Higher takes longer. And whoever honks doesn't want to wait until it has ducked.
	At += Dt * Speed * (HighTo > 0.f ? .67f : bWants ? 3.f : 1.f);
	if (HighTo > 0.f && At >= HighTo) { HighFrom = HighTo = -1.f; Splash = 0.f; }
	while (At >= Loop) At -= Loop;
}

void FTitleCar::Paint(Sign::FPainter& P, FVector2f Pic, float Z, float Go, const TCHAR* Vehicle) const
{
	using namespace TitleCarDetail;
	const FPlan& L = Plan();
	const float T = FMath::Clamp(At, 0.f, Loop - .0001f);
	const int32 Frame = FMath::Min(FMath::FloorToInt32(T * Fps), Frames - 1);
	static FSlateBrush BackBrush, CarBrush, FrontBrush, SplashBrush[2];
	const auto Put = [&](FVector2f Where) { return Pic + Where * Z; };

	// The old picture's ground wears the old car's shadow. This one doesn't.
	P.Image(TEXT("title-alive-ground"), Put(L.Ground.At), L.Ground.Size * Z);
	Cell(P, BackBrush, TEXT("title-alive-back"), L.Back, Frame, Put(L.Back.At), L.Back.Size * Z);

	const auto DrawWater = [&]
	{
		Cell(P, FrontBrush, TEXT("title-alive-front"), L.Front, Frame, Put(L.Front.At), L.Front.Size * Z);
		// The honk's splash: the same water once more, bigger, and a second one a moment later.
		if (Splash >= 0.f) for (int32 i = 0; i < 2; ++i)
		{
			const float Age = Splash - i * .06f, Alpha = FMath::Clamp(Age / .07f, 0.f, 1.f) * FMath::Clamp((1.15f - Age) / .3f, 0.f, 1.f);
			if (Alpha <= 0.f) continue;
			const FPainter Q = P.Group(Put(L.Front.At), L.Front.Size * Z, i ? 1.f + (HonkSplash - 1.f) * .45f : HonkSplash, 0.f, (Ground - L.Front.At) / L.Front.Size);
			Cell(Q, SplashBrush[i], TEXT("title-alive-front"), L.Front, FMath::Clamp(FMath::FloorToInt32(Age * Fps), 0, Frames - 1), { 0, 0 }, L.Front.Size * Z, Alpha);
			P.Layer = Q.Layer;
		}
	};
	const auto DrawCar = [&]
	{
		// In the air it glides at any frame rate. On the ground it keeps to the pictures, because the wheels are pressed in as far as this picture says.
		const float Live = Height(T), Then = Height(Frame / Fps);
		float Up = FMath::Lerp(Then, Live, FMath::Clamp((Live - .05f) / .08f, 0.f, 1.f)) - Held;
		if (HighTo > 0.f)
		{
			const float U = FMath::Clamp((T - HighFrom) / (HighTo - HighFrom), 0.f, 1.f), Left = HighTo > Down1 ? (HighTo - HighFrom) / Air2 : (HighTo - HighFrom) / Air1;
			Up += HonkHeight * Left * 4.f * U * (1.f - U);
		}
		FVector2f Move(0, 0); float Grow = 1.f, Turn = 0.f;
		if (Go >= 0.f)
		{
			if (Go < .25f) { const float A = Go / .25f; Move = FVector2f(30, 14) * A; Grow = 1.f - .04f * A; }
			else { const float A = FMath::Pow((Go - .25f) / .75f, 2.2f); Move = FMath::Lerp(FVector2f(30, 14), FVector2f(-620, 240), A); Grow = FMath::Lerp(.96f, 3.1f, A); Turn = -4.f * A; }
		}
		Move.Y -= Up * Dots;
		const FPainter Q = P.Group(Put(L.Car.At + Move), L.Car.Size * Z, Grow, Turn, { .5f, .7f });
		if (Vehicle)
		{
			const FVector2f Feet = (Ground - L.Car.At) * Z;
			if (!DrawPair(Q, Feet, FVector2f(748, 522) * Z)) Q.Image(Vehicle, Feet - FVector2f(270, 514) * Z, FVector2f(540, 540) * Z);
		}
		else Cell(Q, CarBrush, TEXT("title-alive-car"), L.Car, Frame, { 0, 0 }, L.Car.Size * Z);
		P.Layer = Q.Layer;
	};
	// When it charges at the camera, it leaves the water behind.
	if (Go > .25f) { DrawWater(); DrawCar(); } else { DrawCar(); DrawWater(); }
}

static FTunePageMaker TitlePage(TEXT("Title screen"), 58, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Picture;
	P.Switch(TEXT("The car jumps and splashes (off: still picture)"), "TitleCarAlive", [] { return FTitleCar::bAlive; }, [](bool b) { FTitleCar::bAlive = b; });
	P.Number(TEXT("Its speed"), TEXT("%"), "TitleCarSpeed", 5, 10, 200, 0, [] { return FTitleCar::Speed * 100.0; }, [](double V) { FTitleCar::Speed = float(V / 100.0); });
	P.Number(TEXT("Higher jump when you honk"), TEXT("m"), "TitleCarHonk", .05, 0, 1.5, 2, [] { return FTitleCar::HonkHeight; }, [](double V) { FTitleCar::HonkHeight = float(V); });
	P.Number(TEXT("Splash after a honk"), TEXT("%"), "TitleCarSplash", 5, 100, 250, 0, [] { return FTitleCar::HonkSplash * 100.0; }, [](double V) { FTitleCar::HonkSplash = float(V / 100.0); });
	P.Action(TEXT("Honk now (only on the title)"), [] { FTitleCar::bTryHonk = true; });
});
