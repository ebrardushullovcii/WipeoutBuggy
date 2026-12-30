#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "LootField.h"
#include "LootScreen.h"
#include "SignKit.h"
#include "TripSettings.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SLeafWidget.h"

using namespace Sign;

namespace
{
	FString Stopwatch(float Seconds)
	{
		const int32 N = FMath::Max(0, int32(Seconds));
		return FString::Printf(TEXT("%02d:%02d"), N / 60, N % 60);
	}

	FString GoalLine(const ARoadTrip& Trip, int32 Beaten, int32 Cards, int32 Available)
	{
		const int32 Needed = FMath::Min(TripSettings::CardsGoal, Available);
		FString Line = FString::Printf(TEXT("%d / %d bosses"), Beaten, TripSettings::BossGoal);
		if (Needed) Line += FString::Printf(TEXT("     %d / %d postcards"), Cards, Needed);
		return Line;
	}
}

class STripHud : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STripHud) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ATripHud* Hud)
	{
		Owner = Hud;
		SetCanTick(true);
		SetVisibility(EVisibility::HitTestInvisible);
	}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920,1080); }
	virtual void Tick(const FGeometry&, const double, const float) override
	{
		if (!Trip.IsValid() && Owner.IsValid()) Trip = ARoadTrip::In(Owner->GetWorld());
		Invalidate(EInvalidateWidgetReason::Paint);
	}
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		if (!Trip.IsValid() || !Trip->Land || !Trip->Car() || !Trip->Loot()) return Layer;
		const ARoadTrip& R = *Trip.Get();
		const float W = Geo.GetLocalSize().X, H = Geo.GetLocalSize().Y, Mid = W * .5f;
		const bool Pad = R.Car()->UsingGamepad();
		FPainter P(Out, Geo, Layer, Pad);
		const FBuggyState& State = R.Car()->GetState();
		const int32 Cards = FMath::CountBits(uint32(R.SeenZones));
		const FString Goals = GoalLine(R, R.BossCount, Cards, R.Land->AllZones().Num());
		P.Plate(EPlate::Navy, {28, 26}, {438, 123});
		P.Text(FString::Printf(TEXT("LEVEL %d"), R.Rank), {53, 38}, EFont::Sign, 39, Mustard);
		P.Text(FString::Printf(TEXT("%d / %d XP"), R.Xp, R.Need()), {437, 48}, EFont::ExtraBold, 25, Cream, EAlign::Right);
		P.Bar({54, 100}, {382, 22}, FMath::Clamp(float(R.Xp) / R.Need(), 0.f, 1.f), Mustard, 8, true);
		P.Text(R.Land->AllZones()[R.ZoneIndex].DisplayName, {Mid, 23}, EFont::Sign, 49, Cream, EAlign::Center, 6, 4);
		P.Text(R.Forecast, {Mid, 87}, EFont::ExtraBold, 25, Foam, EAlign::Center, 4);
		P.Plate(EPlate::Navy, {W - 470, 26}, {442, 123});
		P.Text(Stopwatch(R.News.RoundSeconds) + (R.bWonTrip ? TEXT("   OVERTIME") : TEXT("   /   ") + Stopwatch(TripSettings::GoalSeconds)),
			{W - 249, 34}, EFont::Sign, 39, Cream, EAlign::Center);
		P.Text(Goals, {W - 249, 92}, EFont::Bold, 23, Mustard, EAlign::Center);
		P.Plate(EPlate::Navy, {28, H - 198}, {432, 170});
		P.Text(FString::Printf(TEXT("%d km/h"), FMath::RoundToInt32(State.Velocity.Size2D() * .036)), {54, H - 184}, EFont::Sign, 40);
		P.Text(FString::Printf(TEXT("%d KOs"), R.News.Kills), {432, H - 171}, EFont::ExtraBold, 25, Mustard, EAlign::Right);
		P.Text(FString::Printf(TEXT("%d gas money"), R.Meta.MoneyNow()), {44, H - 236}, EFont::ExtraBold, 25, Mustard, EAlign::Left, 4);
		P.Text(TEXT("CAR"), {54, H - 116}, EFont::Black, 21);
		P.Bar({151, H - 111}, {277, 21}, R.CarHealth() / FMath::Max(R.CarMax(), 1.f), R.CarHealth() < R.CarMax() * .35f ? Red : Green, 8, true);
		P.Text(TEXT("BOOST"), {54, H - 76}, EFont::Black, 21);
		P.Bar({151, H - 70}, {277, 21}, State.Boost, State.bBoosting ? Mustard : WaterLight, 8, true);
		if (R.Chain > 0) P.Text(FString::Printf(TEXT("%d  /  Land clean to bank it"), R.Chain), {44, H - 280}, EFont::Sign, 32, Mustard, EAlign::Left, 5);
		if (R.NoticeLeft > 0) P.Faded(FMath::Min(1.f, R.NoticeLeft * 3.f)).Text(R.Notice, {Mid, 156}, EFont::Sign, 35, Mustard, EAlign::Center, 5, 3);
		if (const FSurfer* Boss = R.Crowd()->Find(R.BossId))
		{
			P.Text(Boss->Info->DisplayName, {Mid, H - 139}, EFont::Sign, 34, Cream, EAlign::Center, 5);
			P.Bar({Mid - 284, H - 81}, {568, 26}, Boss->Health / Boss->MaxHealth, Red, 10, true);
		}
		const FSurfer* Thief = R.Crowd()->Find(R.HuntId);
		const FChest* Box = nullptr;
		const FVector Here = R.Car()->GetActorLocation();
		for (const FChest& B : R.Loot()->Chests())
			if (!B.bLeaving && (!Box || FVector::DistSquared2D(Here, B.At) < FVector::DistSquared2D(Here, Box->At))) Box = &B;
		if (Thief || Box)
		{
			const FVector To = (Thief ? Thief->Pos : Box->At) - Here;
			const float Angle = FMath::UnwindDegrees(float(To.Rotation().Yaw - R.Car()->GetActorRotation().Yaw));
			const FString Way = FMath::Abs(Angle) < 12.f ? TEXT("AHEAD") : FMath::Abs(Angle) > 150.f ? TEXT("BEHIND") : Angle < 0.f ? TEXT("< LEFT") : TEXT("RIGHT >");
			P.Text(FString::Printf(TEXT("%s    %d m    %s"), Thief ? TEXT("THIEF") : TEXT("CHEST"), int32(To.Size2D() / 100.), *Way),
				{W - 48, 173}, EFont::ExtraBold, 26, Mustard, EAlign::Right, 4);
		}
		const bool bStop = R.IsOver() || R.bAtFinish || R.bPauseTrip;
		FTripPages::Carried(P, R, W, H, bStop || R.Loot()->IsPicking());
		if (R.Pages.IsOpen()) { R.Pages.Paint(P, R, W, H); return P.Layer; }
		if (bStop) FTripPages::Stop(P, R, W, H);
		else if (R.Loot()->IsPicking()) FTripPages::Cards(P, R, W, H);
		FLootScreen::Slots(P, R, W, H, R.News.RoundSeconds, R.Meta.OfferAt(R.SelectedCard));
		return P.Layer;
	}
private:
	TWeakObjectPtr<ATripHud> Owner;
	TWeakObjectPtr<ARoadTrip> Trip;
};

void ATripHud::BeginPlay()
{
	Super::BeginPlay();
	UGameViewportClient* View = GetWorld()->GetGameViewport();
	if (!View) return;
	TWeakObjectPtr<UGameViewportClient> Weak(View);
	Holder = SNew(SDPIScaler).Visibility(EVisibility::HitTestInvisible).DPIScale_Lambda([Weak]
	{
		FVector2D Size(1920, 1080);
		if (Weak.IsValid()) Weak->GetViewportSize(Size);
		return FMath::Max(.4f, float(FMath::Min(Size.X / 1920., Size.Y / 1080.)));
	})[SNew(STripHud, this)];
	View->AddViewportWidgetContent(Holder.ToSharedRef(), 5);
}

void ATripHud::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameViewportClient* View = GetWorld()->GetGameViewport(); View && Holder) View->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset();
	Super::EndPlay(Reason);
}
