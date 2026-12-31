#pragma once

#include "GameSettings.h"

// Names of the lights on the controller picture. A binding has the same meaning in
// the Buttons page and the live previews, whether opened in a round or in a race.
namespace SettingsDiagram
{
	inline FString Button(EAct Act)
	{
		const FString Label = FGameSettings::Label(FGameSettings::Get().KeyOf(Act, true)).ToLower();
		if (Label == TEXT("left stick") || Label == TEXT("l3")) return TEXT("ls");
		if (Label == TEXT("right stick") || Label == TEXT("r3")) return TEXT("rs");
		if (Label.StartsWith(TEXT("d-pad"))) return TEXT("d");
		return Label;
	}

	// The source picture includes Xbox letters. Replace them at the centres of the
	// original 1040 x 722 button lights so the diagram and the key caps agree.
	inline void Symbols(const Sign::FPainter& P, FVector2f At, float Width, const TCHAR* Lit)
	{
		using namespace Sign;
		const EPadStyle Style = FGameSettings::Style();
		if (Style == EPadStyle::Xbox) return;
		const float Unit = Width / 1040.f;
		const FString Selected = Lit ? FString(Lit).ToUpper() : FString();
		const struct { const TCHAR* Key; FVector2f Centre; } Faces[] = {
			{ TEXT("A"), {780,420} }, { TEXT("B"), {856,344} }, { TEXT("X"), {704,344} }, { TEXT("Y"), {780,268} } };
		FPainter Q = P;
		Q.bPad = true;
		for (const auto& Face : Faces)
		{
			const FVector2f Mid = At + Face.Centre * Unit;
			Q.Circle(Mid, 40.f * Unit, Ink);
			if (Selected == Face.Key) Q.Circle(Mid, 51.f * Unit, Mustard, 6.f*Unit, Ink);
			Q.Key({ Face.Key,Face.Key }, Mid - FVector2f(34,34)*Unit, 68.f*Unit/42.f);
		}
		const struct { const TCHAR* Key; FVector2f Centre; } Shoulders[] = {
			{ TEXT("LT"), {276,60} }, { TEXT("RT"), {764,60} }, { TEXT("LB"), {270,152} }, { TEXT("RB"), {770,152} } };
		for (const auto& Shoulder : Shoulders)
		{
			const bool bOn = Selected == Shoulder.Key;
			const FVector2f Mid = At + Shoulder.Centre * Unit;
			Q.Fill(Mid - FVector2f(70,34)*Unit, FVector2f(140,68)*Unit, bOn ? Mustard : NavyLight, 7.f*Unit);
			Q.Text(FGameSettings::PadLabel(Shoulder.Key), Mid - FVector2f(0,30)*Unit, EFont::Black, 46.f*Unit, bOn ? Ink : Cream, EAlign::Center);
		}
		P.Layer = Q.Layer;
	}

	inline FString Driving(FName Row)
	{
		if (Row == "gas") return Button(EAct::Go);
		if (Row == "boost") return Button(EAct::Boost);
		if (Row == "cam") return Button(EAct::Camera);
		if (Row == "camstick" || Row == "camflip" || Row == "camback") return FGameSettings::Get().RightSteer() ? TEXT("ls") : TEXT("rs");
		return FString();
	}
}
