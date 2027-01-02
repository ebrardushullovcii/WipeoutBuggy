#include "FinaleScreen.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "FrameCost.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "DamFinale.h"
#include "FinalePlan.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundGame.h"

using namespace Sign;

namespace
{
	/** The design is 1920 wide and 1080 high, in the middle of whatever window there is. */
	struct FFit { float Scale; FVector2f At; };
	FFit Fit(FVector2f Window)
	{
		const float S = FMath::Max(FMath::Min(Window.X / 1920.f, Window.Y / 1080.f), .01f);
		return { S, (Window - FVector2f(1920, 1080) * S) * .5f };
	}
	const TCHAR* Labels[3] = { TEXT("Endless tide"), TEXT("Garage"), TEXT("Main menu") };
	constexpr float ButtonW = 316.f, ButtonH = 84.f, ButtonY = 958.f;
	// On a phone they stay above the bar at the bottom.
	FVector2f ButtonPlace(int32 i) { return FVector2f(884.f + i * (ButtonW + 18.f), Fingers::Used() ? 918.f : ButtonY); }
	const FVector2f SkipPlace(1560.f, 880.f), SkipSize(320.f, 110.f);
	const TCHAR* Stamps[6] = { TEXT("card-stamp-kip"), TEXT("card-stamp-coco"), TEXT("card-stamp-finn"), TEXT("card-stamp-luna"), TEXT("card-stamp-bo"), TEXT("card-stamp-june") };
}

void SFinaleScreen::Construct(const FArguments&, ADamFinale* InOf)
{
	Of = InOf;
	SetVisibility(EVisibility::HitTestInvisible);
}

int32 SFinaleScreen::ButtonAt(FVector2f Mouse, FVector2f Window)
{
	const FFit F = Fit(Window);
	const FVector2f M = (Mouse - F.At) / F.Scale;
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2f A = ButtonPlace(i);
		if (M.X >= A.X && M.Y >= A.Y && M.X < A.X + ButtonW && M.Y < A.Y + ButtonH) return i;
	}
	return INDEX_NONE;
}

bool SFinaleScreen::SkipAt(FVector2f Finger, FVector2f Window)
{
	const FFit F = Fit(Window);
	const FVector2f M = (Finger - F.At) / F.Scale - SkipPlace;
	return M.X >= -20.f && M.Y >= -20.f && M.X < SkipSize.X + 20.f && M.Y < SkipSize.Y + 20.f;
}

int32 SFinaleScreen::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SFinaleScreen_OnPaint);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud) return Layer;
	const ADamFinale* F = Of.Get();
	const ARoundController* PC = F && F->GetRound() ? F->Player() : nullptr;
	if (!PC || (PC->Menu() && PC->Menu()->IsOpen())) return Layer;
	const FPainter P(Out, Geo, Layer, PC->UsingGamepad());
	const FVector2f Size(Geo.GetLocalSize());
	Arrow(P, Size);
	if (const float White = F->White(); White > 0.f) P.Fill({ 0, 0 }, Size, FLinearColor(.93f, .98f, 1.f, White));
	const FFit In = Fit(Size);
	if (F->CanSkip())
	{
		const FPainter D = P.Group(In.At, { 1920, 1080 }, In.Scale, 0.f, { 0, 0 });
		if (Fingers::Used())
		{
			D.Plate(EPlate::Navy, SkipPlace, SkipSize);
			D.Text(F->SkipsAtOnce() ? TEXT("Skip") : TEXT("Hold to skip"), SkipPlace + FVector2f(SkipSize.X * .5f, 30.f), EFont::Sign, 36, Cream, EAlign::Center);
			if (F->SkipShare() > 0.f) D.Bar(SkipPlace + FVector2f(30.f, 84.f), { SkipSize.X - 60.f, 12 }, F->SkipShare(), Mustard, 6.f);
			// Nobody has steered this before.
			if (const float Since = F->EndSeconds() - FFinalePlan::Get().Rule("ClearAt"); Since > 0.f && Since < 5.f) D.Text(TEXT("Slide your thumb to steer"), { 960, 900 }, EFont::Sign, 44, Mustard, EAlign::Center, 6.f);
		}
		else
		{
			const float W = D.Key(FGameSettings::Get().Hint(EAct::Accept), { 1650, 992 }, .8f);
			D.Text(TEXT("Skip"), { 1664.f + W, 1000 }, EFont::Bold, 28, Cream, EAlign::Left, 4.f);
			if (F->SkipShare() > 0.f) D.Bar({ 1650, 1052 }, { 200, 10 }, F->SkipShare(), Mustard, 5.f);
		}
		P.Layer = D.Layer;
	}
	if (F->ShowsCard()) Card(P, Size);
	if (F->Holds())
	{
		P.Layer += 1;
		P.Fill({ 0, 0 }, Size, FLinearColor(.02f, .05f, .12f, .55f));
		const FPainter D = P.Group(In.At, { 1920, 1080 }, In.Scale, 0.f, { 0, 0 });
		D.Text(TEXT("Paused"), { 960, 420 }, EFont::Sign, 110, Cream, EAlign::Center, 8.f);
		const float W = D.Key(FGameSettings::Get().Hint(EAct::Accept), { 840, 592 }, .9f);
		D.Text(TEXT("Go on"), { 856.f + W, 600 }, EFont::Bold, 34, Cream, EAlign::Left, 4.f);
		P.Layer = D.Layer;
	}
	return P.Layer + 1;
}

void SFinaleScreen::Arrow(const FPainter& P, FVector2f Size) const
{
	FVector Where;
	const ADamFinale* F = Of.Get();
	const ARoundController* PC = F->Player();
	if (!F->KingComes(Where) || F->GetRound()->bQuiet) return;
	// Keep it on the screen, and let it point the right way when he is behind you.
	FVector Eye; FRotator Turn;
	PC->GetPlayerViewPoint(Eye, Turn);
	const FVector D = Turn.UnrotateVector(Where - Eye);
	const float Half = FMath::Tan(FMath::DegreesToRadians((PC->PlayerCameraManager ? PC->PlayerCameraManager->GetFOVAngle() : 90.f) * .5f)), Unit = Size.Y / 1080.f;
	FVector2f To(D.Y, -D.Z);
	bool bEdge = D.X < 50.f;
	if (!bEdge) To = FVector2f(D.Y, -D.Z) / (float)D.X / Half;
	else To = FVector2f(To.X, FMath::Abs(To.Y)).GetSafeNormal() * 10.f;
	const FVector2f Middle = Size * .5f, Most = Middle - FVector2f(130, 150) * Unit;
	FVector2f At = To * Size.X * .5f; // the field of view is the width of the picture
	const float Over = FMath::Max(FMath::Abs(At.X) / Most.X, FMath::Abs(At.Y) / Most.Y);
	if (Over > 1.f) { At /= Over; bEdge = true; }
	const float Pulse = 1.f + .08f * FMath::Sin(FApp::GetCurrentTime() * 7.0);
	const FVector2f Tip = Middle + At, Way = bEdge ? At.GetSafeNormal() : FVector2f(0, 1), Across(-Way.Y, Way.X);
	const float L = 46.f * Unit * Pulse;
	const FVector2f A = Tip - Way * L - Across * L * .7f, B = Tip - Way * L + Across * L * .7f;
	const TArray<FVector2f> Line = { A, Tip, B };
	P.Line(Line, Ink, 17.f * Unit);
	P.Line(Line, Mustard, 9.f * Unit);
	P.Star(Tip - Way * L * 1.55f, 20.f * Unit * Pulse, Mustard);
	const float Metres = FVector::Dist(Eye, Where) * .01f;
	P.Text(FString::Printf(TEXT("%d m"), FMath::RoundToInt(Metres / 10.f) * 10), Tip - Way * L * 2.6f - FVector2f(0, 14.f * Unit), EFont::Black, 26.f * Unit, Cream, EAlign::Center, 4.f * Unit);
}

void SFinaleScreen::Photo(const FPainter& P, UTexture2D* Texture, FVector2f At, FVector2f Size, const FLinearColor& Tint) const
{
	FSlateBrush& B = Brushes[Texture == Of->PhotoSoft() ? 1 : 0];
	if (B.GetResourceObject() != Texture)
	{
		B = FSlateBrush(); B.SetResourceObject(Texture); B.DrawAs = ESlateBrushDrawType::Image; B.ImageSize = FVector2f(Texture->GetSizeX(), Texture->GetSizeY());
		// Cut to the shape of its frame, whatever the window is.
		const float Is = (float)Texture->GetSizeX() / FMath::Max(Texture->GetSizeY(), 1), Want = Size.X / FMath::Max(Size.Y, 1.f);
		const FVector2f Keep(FMath::Min(Want / Is, 1.f), FMath::Min(Is / Want, 1.f));
		B.SetUVRegion(FBox2f((FVector2f(1, 1) - Keep) * .5f, (FVector2f(1, 1) + Keep) * .5f));
	}
	FLinearColor C = Tint; C.A *= P.Fade;
	FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At)), &B, ESlateDrawEffect::None, C);
}

/** The picture in its paper frame, 1920 wide. */
void SFinaleScreen::Front(const FPainter& P, bool bWin) const
{
	// His card is one finished picture: nobody else took a photo of that.
	if (!bWin) { P.Image(TEXT("card-he-wins"), { 50, 8 }, { 1820, 1064 }); return; }
	if (UTexture2D* T = Of->Photo())
		Photo(P, T, { 96, 54 }, { 1728, 972 }, FLinearColor::White);
	P.Image(TEXT("card-frame"), { 50, 8 }, { 1820, 1064 });
	P.Image(TEXT("card-win-words"), { 50, 8 }, { 1820, 1064 });
}

void SFinaleScreen::Card(const FPainter& P, FVector2f Size) const
{
	const ADamFinale* F = Of.Get();
	const bool bWin = F->Act() != EFinaleAct::Lose;
	const float T = F->CardSeconds(), R = F->ResultSeconds();
	const FFit In = Fit(Size);
	if (UTexture2D* S = F->PhotoSoft()) Photo(P, S, { 0, 0 }, Size, FLinearColor(.42f, .46f, .5f));
	else P.Fill({ 0, 0 }, Size, Hex(0x0E1B28, bWin ? .55f : .92f));
	// Jumps from 111% to its size in a third of a second. Later it shrinks to the lower left, and the back slides in beside it.
	const float Away = R < 0.f ? 0.f : EaseOut(R / .55f), Scale = FMath::Lerp(FMath::Lerp(1.11f, 1.f, EaseOut(T / .33f)), .462f, Away);
	const FVector2f Middle = FMath::Lerp(FVector2f(960, 540), FVector2f(454, 602), Away);
	const FPainter D = P.Group(In.At, { 1920, 1080 }, In.Scale, 0.f, { 0, 0 });
	if (R >= 0.f) Results(D, R);
	const FPainter C = D.Group(Middle - FVector2f(960, 540), { 1920, 1080 }, Scale, -4.f * Away);
	C.Layer = D.Layer;
	Front(C, bWin);
	P.Layer = C.Layer;
}

/** The back of your postcard, with everything the round brought. */
void SFinaleScreen::Results(const FPainter& P, float T) const
{
	const ADamFinale* F = Of.Get();
	const ARoundGame* Round = F->GetRound();
	const float In = EaseOut((T - .15f) / .6f);
	const FPainter B = P.Group({ 868 + (1.f - In) * 1200.f, 56 }, { 1010, 800 }, 1.f, 1.4f);
	B.Image(TEXT("card-back-win"), { -10, -10 }, { 1030, 820 });
	const FLinearColor Pen = Navy;
	const auto Row = [&](int32 i, const FString& What, const FString& Worth)
	{
		if (T < .7f + i * .12f) return;
		const FVector2f At(528, 334 + i * 62.f);
		B.Text(What, At, EFont::Bold, 32, Pen);
		B.Text(Worth, At + FVector2f(440, 0), EFont::Black, 34, Pen, EAlign::Right);
	};
	const int32 Seconds = FMath::RoundToInt(Round->News.RoundSeconds);
	Row(0, TEXT("Surfers wiped out"), Number(Round->News.Kills));
	Row(1, TEXT("Time"), FString::Printf(TEXT("%d:%02d"), Seconds / 60, Seconds % 60));
	Row(2, TEXT("The round"), TEXT("+") + Number(F->PointsForRound()));
	Row(3, TEXT("The last ride"), TEXT("+") + Number(F->PointsForRide()));
	const float Count = FMath::Clamp((T - 1.3f) / .8f, 0.f, 1.f);
	if (Count > 0.f) B.Text(TEXT("+") + Number(FMath::RoundToInt((F->PointsForRound() + F->PointsForRide()) * Count)), { 968, 612 }, EFont::Sign, 58, Red, EAlign::Right);
	// One after the other, the rings and then the passengers.
	const auto Small = [&](const TCHAR* Name, FVector2f At, float Since) { if (Since <= 0.f) return; const float S = Pop(Since / .3f); B.Image(Name, At + FVector2f(34, 39) * (1.f - S), FVector2f(68, 78) * S); };
	const TArray<bool>& Rings = F->Rings(); const TArray<bool>& Lifts = F->Lifts();
	for (int32 i = 0; i < Rings.Num(); ++i) Small(Rings[i] ? TEXT("card-ring-on") : TEXT("card-empty-ring"), { 44.f + i * 76.f, 528 }, T - 1.f - i * .1f);
	for (int32 i = 0; i < Lifts.Num() && i < 6; ++i) Small(Lifts[i] ? Stamps[i] : TEXT("card-empty-lift"), { 44.f + i * 76.f, 668 }, T - 1.7f - i * .1f);
	P.Layer = FMath::Max(P.Layer, B.Layer);
	if (T < .5f) return;
	const FPainter K = P.Faded(FMath::Clamp((T - .5f) * 3.f, 0.f, 1.f));
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2f At = ButtonPlace(i), Size(ButtonW, ButtonH);
		if (F->Choice() == i) K.FocusRing(At - FVector2f(7, 7), Size + FVector2f(14, 14)); // first, because it is filled
		K.Plate(i ? EPlate::Cream : EPlate::Mustard, At, Size);
		K.Text(Labels[i], At + FVector2f(ButtonW * .5f, 22), EFont::Sign, 28, i ? Navy : Ink, EAlign::Center);
	}
	P.Layer = K.Layer;
}
