#pragma once

#include "TideBoard.h"
#include "TowerSigns.h"

/** Names of the pictures, and one line that never runs out of its box. For every page of the tower defense. */
namespace TideArt
{
	inline FString Art(int Type, int A = 0, int B = 0, int Merge = -1)
	{
		if (Merge >= 0) return FString(TEXT("tower-")) + UTF8_TO_TCHAR(Tide::Recipes[Merge].Art);
		return FString(UTF8_TO_TCHAR(Tide::Kits[Type].Art)) + (A+B == 0 ? TEXT("-0") : FString::Printf(TEXT("-%s%d"), A>=B ? TEXT("a") : TEXT("b"), FMath::Max(A,B)));
	}
	inline FString ArtOf(const Tide::Structure& T) { return T.Star >= 0 ? FString(UTF8_TO_TCHAR(Tide::Cast[T.Star].Art)) : Art(T.Type,T.A,T.B,T.Merge); }
	inline FString RiderArt(int Type) { return FString(TEXT("enemy-")) + UTF8_TO_TCHAR(Tide::Visitors[Type].Art); }
	/** The five signs of the rounds, and two more for what only helps: a plus for other towers, a star for XP. */
	inline void Mark(const Sign::FPainter& P, int Kind, FVector2f C, float R)
	{
		if (Kind < 0) return;
		if (Kind < TowerSigns::Count) { TowerSigns::Draw(P,Kind,C,R); return; }
		P.Circle(C,R,Kind == Tide::ForXp ? Sign::Mustard : Sign::Hex(0xF08FB6),FMath::Max(1.7f,R*.15f),Sign::Ink);
		if (Kind == Tide::ForXp) { P.Star(C,R*.68f,Sign::Ink); return; }
		P.Fill(C-FVector2f(R*.58f,R*.19f),{R*1.16f,R*.38f},Sign::Ink,2); P.Fill(C-FVector2f(R*.19f,R*.58f),{R*.38f,R*1.16f},Sign::Ink,2);
	}
	inline void Fitted(const Sign::FPainter& P, const FString& Words, FVector2f At, float Width, Sign::EFont Face, float Px, FLinearColor Color, Sign::EAlign Align = Sign::EAlign::Center)
	{
		// A little less than it takes: small letters come out a hair wider than big ones.
		const float Long = Sign::Measure(Words, Sign::Font(Face, Px)).X, Fits = Long <= Width ? 1.f : .96f * Width / Long;
		P.Text(Words, At + FVector2f(0, Px * (1 - Fits) * .6f), Face, Px * Fits, Color, Align);
	}
}
