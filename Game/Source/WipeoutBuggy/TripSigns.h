#pragma once

#include "CoreMinimal.h"
#include "GameSettings.h"
#include "SoundBoard.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "SignKit.h"
#include "Sound/SoundWave.h"
#include "TripCards.h"

/**
 * The boards the trip's own screens are made of. They have the measures of a round's menus (Plank, Button and Dotted in MenuScreens.cpp), so nobody can tell which of the two screens is up.
 * Those belong to ARoundController, which a trip doesn't have.
 */
namespace TripSigns
{
	using namespace Sign;

	/** The special is on the mouse like a round's throws, and its keyboard key is only for whoever has changed that. */
	inline FKeyName KeyFor(EAct Act)
	{
		const FKeyName Key = FGameSettings::Get().Hint(Act);
		const FKey Mouse = FGameSettings::Get().KeyOf(Act, FGameSettings::Mouse);
		return Mouse == EKeys::LeftMouseButton ? FKeyName{ TEXT("Click"), Key.Pad } : Mouse == EKeys::RightMouseButton ? FKeyName{ TEXT("Right click"), Key.Pad } : Key;
	}

	/** As large as it fits, and never larger than Px. */
	inline float Fit(const FString& S, EFont Face, float Px, float Width) { return FMath::Min(Px, Px * Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X)); }

	/** Wrapped text that gets smaller before it runs out of its box. */
	/** As big as it fits, and a new line in the text starts a paragraph. */
	inline void Block(const FPainter& P, const FString& S, FVector2f At, FVector2f Box, EFont Face, float Px, const FLinearColor& Color, EAlign Align)
	{
		TArray<FString> Parts;
		S.ParseIntoArray(Parts, TEXT("\n"));
		const auto High = [&](float Size) { float H = 0.f; for (const FString& Part : Parts) H += LineCount(Part, Box.X, Font(Face, Size)) * Size * 1.2f; return H + FMath::Max(Parts.Num() - 1, 0) * Size * .45f; };
		while (Px > 15.f && High(Px) > Box.Y) Px -= 1.f;
		for (const FString& Part : Parts) At.Y += P.Wrapped(Part, At, Box.X, Face, Px, Color, 1.2f, Align) + Px * .45f;
	}

	inline FString Watch(float Seconds)
	{
		const int32 N = FMath::Max(0, int32(Seconds));
		return FString::Printf(TEXT("%d:%02d"), N / 60, N % 60);
	}

	inline FLinearColor KindColor(ETripCard Kind)
	{
		switch (Kind)
		{
		case ETripCard::Weapon: return Red;
		case ETripCard::Effect: return Teal;
		case ETripCard::Stunt: return Hex(0xD9620F);
		case ETripCard::Rule: return DarkRed;
		case ETripCard::Gold: return Hex(0xD89A12);
		case ETripCard::Souvenir: case ETripCard::Merge: return Hex(0x7A3FC0);
		case ETripCard::TuneUp: case ETripCard::Keep: return NavyLight;
		case ETripCard::Lap: return Hex(0xC88A14);
		}
		return Navy;
	}

	/** Its picture, or a badge in the colour of its kind until it has one. */
	inline void Badge(const FPainter& P, FName Name, ETripCard Kind, FVector2f Mid, float Size)
	{
		if (const FString Icon = FLootScreen::Icon(Name); !Name.IsNone() && HasPicture(Icon)) { P.Image(Icon, Mid - FVector2f(Size, Size) * .5f, { Size, Size }); return; }
		P.Circle(Mid, Size * .46f, KindColor(Kind), Size * .035f, Ink);
		P.Star(Mid, Size * .28f, Kind == ETripCard::Keep ? Cream : Mustard);
	}

	/** Gas money: a coin with a can of gas on it. */
	inline void Gas(const FPainter& P, FVector2f Mid, float R)
	{
		P.Circle(Mid, R, Hex(0xC9820C), R * .13f, Ink);
		P.Circle(Mid, R * .8f, Mustard);
		P.Standing(TEXT("jerry-can"), Mid - FVector2f(R, R) * .62f, { R * 1.24f, R * 1.24f });
	}

	/** Small round lights: this many of so many. */
	inline void Dots(const FPainter& P, FVector2f At, int32 On, int32 Of, float R = 6.5f) { for (int32 i = 0; i < Of; ++i) P.Circle(At + FVector2f(i * R * 2.9f, 0.f), R, i < On ? Mustard : Empty, 2.f, Ink); }

	inline float Dotted(const FPainter& P, FVector2f At, float Width, const FString& Left, const FString& Right)
	{
		P.Text(Left, At + FVector2f(0, 6), EFont::Bold, 30);
		P.Text(Right, At + FVector2f(Width, 2), EFont::Black, 36, Cream, EAlign::Right);
		for (float x = 0; x < Width; x += 9) P.Fill(At + FVector2f(x, 56), { 4, 4 }, Hex(0xFBF0D0, .3f), 2);
		return 68.f;
	}

	/** A sign you can press. Grows a little when it's selected. */
	inline void Button(const FPainter& P, FSpots& Spots, FName Id, EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const FKeyName* Key = nullptr, bool bNoDuck = false)
	{
		const bool bOn = Spots.Is(Id);
		const FPainter B = P.Group(At, Size, bOn ? 1.04f : 1.f);
		if (bOn) B.FocusRing({ 0, 0 }, Size);
		B.Plate(Kind, { 0, 0 }, Size);
		const float KW = Key ? FPainter::KeyWidth(*Key, P.bPad) + 16.f : 0.f;
		Px = Fit(Text, EFont::Sign, Px, Size.X - 44.f - KW);
		const float TW = Measure(Text, Font(EFont::Sign, Px)).X, X = (Size.X - TW - KW) * .5f;
		B.Text(Text, { X, Size.Y * .5f - Px * .70f }, EFont::Sign, Px, Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : Cream);
		if (Key) B.Key(*Key, { X + TW + 16.f, Size.Y * .5f - 21.f });
		P.Layer = B.Layer;
		Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck });
	}

	/** One plank of a hanging menu. Returns the next y. */
	inline float Plank(const FPainter& P, FSpots& Spots, FName Id, float X, float Y, float Width, const FString& Text, TFunction<void()> Act, EPlate Kind = EPlate::Navy, float RopeLength = 28.f)
	{
		const bool bBig = Kind == EPlate::Mustard, bOn = Spots.Is(Id);
		const float High = bBig ? 112.f : 82.f, Px = Fit(Text, EFont::Sign, bBig ? 54.f : 34.f, Width - 56.f);
		const FVector2f Size(Width, High);
		const FPainter B = P.Group({ X, Y }, Size, bOn ? 1.04f : 1.f, FMath::RoundToInt(Y / 40.f) % 2 ? .8f : -.9f);
		for (const float Rx : { 46.f, Width - 55.f }) { B.Fill({ Rx - 2.5f, -RopeLength - 2 }, { 14, RopeLength }, Ink); B.Fill({ Rx, -RopeLength }, { 9, RopeLength }, Hex(0xC99B55)); }
		if (bOn) B.FocusRing({ 0, 0 }, Size);
		B.Plate(Kind, { 0, 0 }, Size);
		B.Text(Text, { 28, High * .5f - Px * .70f }, EFont::Sign, Px, bBig ? Ink : Cream);
		P.Layer = B.Layer;
		FSpot Spot{ Id, { X, Y }, Size, MoveTemp(Act), false };
		if (!bBig) { Spot.DuckAt = FVector2f(-56.f, High * .5f - 19.f); Spot.DuckSize = .54f; }
		Spots.Add(MoveTemp(Spot));
		return Y + High + 20.f;
	}

	/** The sounds of the menus. With more than one version of it, any of them. */
	inline void Say(const UObject* World, const TCHAR* Name, int32 Versions = 1)
	{
		const FString File = Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Versions)) : FString(Name);
#if defined(WB_HARNESS)
		if (USoundBoard::Heard) USoundBoard::Heard(File, nullptr, FGameSettings::Live.Effects, 1.f);
#endif
		if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet)) UGameplayStatics::PlaySound2D(World, S, FGameSettings::Live.Effects);
	}
}
