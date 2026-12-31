#include "DriveHud.h"
#include "BuggyPawn.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/GameViewportClient.h"
#include "Engine/UserInterfaceSettings.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameSettings.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SLeafWidget.h"

/** Speed, boost and trick popups. Drawn relative to the window size, so it fits any screen. */
class SDriveHud : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SDriveHud) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&, ADriveHud* InOwner)
	{
		Owner = InOwner;
		SetCanTick(true);
		SetVisibility(EVisibility::HitTestInvisible);
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }

	virtual void Tick(const FGeometry&, const double, const float Dt) override
	{
		Clock += Dt;
		PopAge += Dt;
		if (const ABuggyPawn* Car = GetCar())
		{
			const FBuggyState& S = Car->GetState();
			Shown = FMath::FInterpTo(Shown, S.Boost, Dt, 10.f);
			Flash = S.Boost > Last + 0.03f ? 1.f : FMath::Max(Flash - Dt * 2.f, 0.f);
			Last = S.Boost;
			if (Car->HasDriven()) HelpFade = FMath::Max(HelpFade - Dt / 14.f, 0.f);
		}
		Invalidate(EInvalidateWidgetReason::Paint);
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const ABuggyPawn* Car = GetCar();
		if (!Car) return Layer;
		const FBuggyState& S = Car->GetState();
		const FVector2D Size = Geo.GetLocalSize();

		// Speed and boost, bottom right
		const FVector2D At(Size.X - 420, Size.Y - 150);
		const FString Speed = FString::Printf(TEXT("%d"), FMath::RoundToInt((S.GroundedWheels ? FMath::Abs(S.ForwardSpeed) : (float)S.Velocity.Size2D()) * 0.036f));
		Text(Out, Layer + 2, Geo, Speed, At + FVector2D(196, -66), 64, FLinearColor::White, true, 1.f);
		Text(Out, Layer + 2, Geo, TEXT("km/h"), At + FVector2D(296, -20), 20, FLinearColor(1, .93f, .75f), false, 1.f);

		const FVector2D Bar(370, 40);
		Box(Out, Layer, Geo, At + FVector2D(-5, 35), Bar + FVector2D(10, 10), FLinearColor(0.02f, 0.05f, 0.08f, 0.72f), 25);
		const FLinearColor Cool(1.0f, 0.42f, 0.03f), Full(0.0f, 0.75f, 0.68f);
		FLinearColor Fill = FMath::Lerp(Cool, Full, FMath::Clamp((Shown - .55f) * 3.f, 0.f, 1.f));
		if (S.bBoosting) Fill = FMath::Lerp(Fill, FLinearColor(1, .85f, .3f), .5f + .5f * FMath::Sin(Clock * 30.f));
		Fill = FMath::Lerp(Fill, FLinearColor::White, Flash * .6f);
		if (Shown > .01f) Box(Out, Layer + 1, Geo, At + FVector2D(0, 40), FVector2D(FMath::Max(Bar.X * Shown, Bar.Y), Bar.Y), Fill, 20);
		Text(Out, Layer + 3, Geo, TEXT("BOOST"), At + FVector2D(20, 43), 18, FLinearColor(1, 1, 1, .95f), true, 1.f);

		// Trick popup
		if (PopAge < 1.9f)
		{
			const float In = FMath::Clamp(PopAge * 7.f, 0.f, 1.f), OutA = FMath::Clamp((1.9f - PopAge) * 3.f, 0.f, 1.f);
			const float Punch = 1.f + .35f * FMath::Exp(-PopAge * 9.f) * FMath::Cos(PopAge * 22.f);
			const float Y = Size.Y * .20f - 18.f * FMath::Square(FMath::Max(PopAge - 1.4f, 0.f) * 2.f);
			Centered(Out, Layer + 4, Geo, Pop, FVector2D(Size.X * .5f, Y), 58 * Punch * In + 1, Tint.CopyWithNewOpacity(OutA));
			Centered(Out, Layer + 4, Geo, PopSub, FVector2D(Size.X * .5f, Y + 84), 24, FLinearColor(1, 1, 1, OutA * In));
		}
		else if (S.AirTime > .7f)
		{
			Centered(Out, Layer + 4, Geo, FString::Printf(TEXT("%.1f s"), S.AirTime), FVector2D(Size.X * .5f, Size.Y * .16f), 34, FLinearColor(1, 1, 1, .8f));
		}

		// Controls, faded once the player gets going. H brings them back.
		if (HelpFade > 0.f)
		{
			const bool Pad = Car->UsingGamepad();
			const FGameSettings& Set = FGameSettings::Get();
			const auto Of = [&](EAct A) { return Set.Caption(A,Pad); };
			const FString GasKeys = Of(EAct::Go) + TEXT(" / ") + Of(EAct::Brake), SteerKeys = Pad && Set.KeyOf(EAct::Left,true) == Set.KeyOf(EAct::Right,true) ? Of(EAct::Left) : Of(EAct::Left) + TEXT(" / ") + Of(EAct::Right), BoostKey = Of(EAct::Boost), DriftKey = Of(EAct::Drift), ResetKey = Of(EAct::Reset);
			const TCHAR* Keys[][2] = {
				{ *GasKeys, TEXT("Gas / brake. Hold in the air to flip") },
				{ *SteerKeys, TEXT("Steer") },
				{ *BoostKey, TEXT("Boost") },
				{ *DriftKey, TEXT("Brake. With steering: drift") },
				{ *ResetKey, TEXT("Back on track") } };
			const float A = FMath::Clamp(HelpFade * 3.f, 0.f, 1.f);
			const float H = UE_ARRAY_COUNT(Keys) * 36.f + 30.f;
			const FVector2D P(44, Size.Y - H - 44);
			Box(Out, Layer, Geo, P, FVector2D(610, H), FLinearColor(0.02f, 0.05f, 0.08f, 0.6f * A), 18);
			for (int32 i = 0; i < UE_ARRAY_COUNT(Keys); ++i)
			{
				Text(Out, Layer + 2, Geo, Keys[i][0], P + FVector2D(24, 16 + i * 36), 18, FLinearColor(1, .62f, .1f, A), true, 0.f);
				Text(Out, Layer + 2, Geo, Keys[i][1], P + FVector2D(158, 16 + i * 36), 18, FLinearColor(1, 1, 1, A), false, 0.f);
			}
		}
		return Layer + 5;
	}

	TWeakObjectPtr<ADriveHud> Owner;
	FString Pop, PopSub;
	FLinearColor Tint = FLinearColor::White;
	float PopAge = 99.f, HelpFade = 1.f;

private:
	const ABuggyPawn* GetCar() const { return Owner.IsValid() ? Cast<ABuggyPawn>(Owner->GetOwningPawn()) : nullptr; }

	static FSlateFontInfo Font(float Px, bool Bold)
	{
		FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(Bold ? "Black" : "Bold", FMath::Max(FMath::RoundToInt(Px * .75f), 1));
		F.OutlineSettings = FFontOutlineSettings(FMath::Max(FMath::RoundToInt(Px / 16.f), 1), FLinearColor(0.01f, 0.04f, 0.07f, 0.85f));
		return F;
	}
	static void Text(FSlateWindowElementList& Out, int32 L, const FGeometry& G, const FString& S, FVector2D P, float Px, FLinearColor C, bool Bold, float RightAlign)
	{
		FSlateFontInfo F = Font(Px, Bold);
		F.OutlineSettings.OutlineColor.A *= C.A;
		if (RightAlign > 0.f && Px > 40) P.X += 90.f - Measure(S, F).X * .5f - 60.f;
		FSlateDrawElement::MakeText(Out, L, G.ToPaintGeometry(FVector2D(1200, Px * 2), FSlateLayoutTransform(P)), S, F, ESlateDrawEffect::None, C);
	}
	static void Centered(FSlateWindowElementList& Out, int32 L, const FGeometry& G, const FString& S, FVector2D P, float Px, FLinearColor C)
	{
		FSlateFontInfo F = Font(Px, true);
		F.OutlineSettings.OutlineColor.A *= C.A;
		P.X -= Measure(S, F).X * .5f;
		FSlateDrawElement::MakeText(Out, L, G.ToPaintGeometry(FVector2D(1600, Px * 2), FSlateLayoutTransform(P)), S, F, ESlateDrawEffect::None, C);
	}
	static FVector2D Measure(const FString& S, const FSlateFontInfo& F)
	{
		return FVector2D(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, F));
	}
	static void Box(FSlateWindowElementList& Out, int32 L, const FGeometry& G, FVector2D P, FVector2D Sz, FLinearColor C, float Round)
	{
		static TMap<int32, TSharedPtr<FSlateRoundedBoxBrush>> Brushes;
		TSharedPtr<FSlateRoundedBoxBrush>& B = Brushes.FindOrAdd(FMath::RoundToInt(Round));
		if (!B) B = MakeShared<FSlateRoundedBoxBrush>(FLinearColor::White, Round);
		FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(Sz, FSlateLayoutTransform(P)), B.Get(), ESlateDrawEffect::None, C);
	}

	float Clock = 0.f, Shown = 0.f, Flash = 0.f, Last = 1.f;
};

void ADriveHud::BeginPlay()
{
	Super::BeginPlay();
	UGameViewportClient* View = GetWorld()->GetGameViewport();
	if (!View || FParse::Param(FCommandLine::Get(), TEXT("NoDriveHud"))) return;
	SAssignNew(Panel, SDriveHud, this);
	TWeakObjectPtr<UGameViewportClient> Weak(View);
	Holder = SNew(SDPIScaler).Visibility(EVisibility::HitTestInvisible).DPIScale_Lambda([Weak]
	{
		FVector2D Size(1920, 1080);
		if (Weak.IsValid()) Weak->GetViewportSize(Size);
		return FMath::Max((float)FMath::Min(Size.X / 1920.0, Size.Y / 1080.0), 0.4f);
	})[Panel.ToSharedRef()];
	View->AddViewportWidgetContent(Holder.ToSharedRef(), 5);
}

void ADriveHud::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameViewportClient* View = GetWorld()->GetGameViewport(); View && Holder) View->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Super::EndPlay(Reason);
}

void ADriveHud::Popup(const FString& Text, const FString& Sub, const FLinearColor& Color)
{
	if (!Panel) return;
	Panel->Pop = Text; Panel->PopSub = Sub; Panel->Tint = Color; Panel->PopAge = 0.f;
}

void ADriveHud::ToggleHelp()
{
	if (Panel) Panel->HelpFade = Panel->HelpFade > 0.f ? 0.f : 1.f;
}
