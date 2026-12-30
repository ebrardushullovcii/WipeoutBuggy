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
		P.Text(TEXT("CAR"), {54, H - 116}, EFont::Black, 21);
		P.Bar({151, H - 111}, {277, 21}, R.CarHealth() / FMath::Max(R.CarMax(), 1.f), R.CarHealth() < R.CarMax() * .35f ? Red : Green, 8, true);
		P.Text(TEXT("BOOST"), {54, H - 76}, EFont::Black, 21);
		P.Bar({151, H - 70}, {277, 21}, State.Boost, State.bBoosting ? Mustard : WaterLight, 8, true);
		if (R.Chain > 0) P.Text(FString::Printf(TEXT("%d  /  Land clean to bank it"), R.Chain), {44, H - 260}, EFont::Sign, 32, Mustard, EAlign::Left, 5);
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
		if (R.IsOver() || R.bAtFinish || R.bPauseTrip)
		{
			P.Fill({0,0}, {W,H}, Ink.CopyWithNewOpacity(.62f));
			const float Y = H * .5f - 225.f;
			P.Plate(EPlate::Rivets, {Mid - 510, Y}, {1020, 450});
			P.Text(R.bPauseTrip ? TEXT("PIT STOP") : R.bAtFinish ? TEXT("ROAD TRIP COMPLETE!") : TEXT("WIPED OUT!"),
				{Mid, Y + 42}, EFont::Sign, 73, Mustard, EAlign::Center, 5);
			P.Text(FString::Printf(TEXT("%s    /    %d KOs    /    Level %d"), *Stopwatch(R.News.RoundSeconds), R.News.Kills, R.Rank),
				{Mid, Y + 166}, EFont::Black, 37, Cream, EAlign::Center);
			P.Text(FString::Printf(TEXT("%d bosses    /    %d postcards    /    Best %d"), R.BossCount, Cards, R.Record), {Mid, Y + 239}, EFont::Bold, 28, Foam, EAlign::Center);
			const FString Action = R.IsOver() ? TEXT("New trip") : R.bAtFinish ? TEXT("Drive forever") : TEXT("Resume");
			P.Text((Pad ? TEXT("A  ") : TEXT("Enter  ")) + Action + (Pad ? TEXT("       Y  Restart       B  Title") : TEXT("       R  Restart       Esc  Title")),
				{Mid, Y + 342}, EFont::ExtraBold, 28, Cream, EAlign::Center);
		}
		else if (R.Loot()->IsPicking()) PaintCards(P, R, W, H);
		FLootScreen::Slots(P, R, W, H, R.News.RoundSeconds, R.Loot()->Offers().IsValidIndex(R.SelectedCard) ? &R.Loot()->Offers()[R.SelectedCard] : nullptr);
		return P.Layer;
	}
private:
	void PaintCards(FPainter& P, const ARoadTrip& R, float W, float H) const
	{
		const ALootField& Chest = *R.Loot();
		const FLoadout& Load = R.Arms()->Load;
		const bool Merge = !Chest.Asks().IsEmpty(), Full = Chest.IsFullChest();
		const int32 N = Merge ? FMath::Min(Chest.Asks().Num(), 3) + 1 : Full ? 3 : Chest.Offers().Num();
		const float Mid = W * .5f, Y = H * .5f - 266.f, Width = N > 3 ? 403.f : 464.f;
		P.Fill({0,0}, {W,H}, Ink.CopyWithNewOpacity(.74f));
		P.Text(Merge ? TEXT("MERGE WEAPONS?") : Full ? TEXT("ONE FOR THE ROAD") : R.bLevelPick ? TEXT("LEVEL UP!") : TEXT("TREASURE!"),
			{Mid, Y - 130}, EFont::Sign, 81, Mustard, EAlign::Center, 7, 5);
		for (int32 i = 0; i < N; ++i)
		{
			FString Title, What, Detail;
			FName Icon;
			if (Merge)
			{
				if (i < N - 1) Icon = Chest.Asks()[i];
				else { Title = TEXT("Keep both"); What = TEXT("Leave the weapons separate and pick an upgrade."); }
				Detail = TEXT("MERGE");
			}
			else if (Full)
			{
				static const TCHAR* Prizes[] = { TEXT("Repair 28%"), TEXT("Refill boost"), TEXT("Clear the road") };
				static const TCHAR* Help[] = { TEXT("Patch the car up here and now."), TEXT("Fill the boost tank for your next escape."), TEXT("Hit every enemy within 32 metres.") };
				Title = Prizes[i]; What = Help[i]; Detail = TEXT("ONE USE");
			}
			else
			{
				const FOffer& O = Chest.Offers()[i];
				Icon = O.Name;
				Detail = FString::Printf(TEXT("%s   /   LEVEL %d"), O.bEffect ? TEXT("EFFECT") : TEXT("WEAPON"), O.To);
				if (O.bEvolves) Detail = TEXT("EVOLVES NOW");
				else if (O.bCompletes) Detail = TEXT("MERGE READY");
			}
			if (const FWeaponInfo* Info = Load.Weapon(Icon)) { Title = Info->DisplayName; What = Info->What; }
			if (const FEffectInfo* Effect = Load.Effect(Icon)) { Title = Effect->DisplayName; What = Effect->What; }
			const float X = Mid + (i - (N - 1) * .5f) * (Width + 30.f), Left = X - Width * .5f;
			const bool Hot = i == R.SelectedCard;
			P.Plate(EPlate::Cream, {Left, Y}, {Width, 504});
			if (Hot) P.FocusRing({Left, Y}, {Width, 504}, 22);
			P.Text(Detail, {X, Y + 26}, EFont::Black, 23, Teal, EAlign::Center);
			if (!Icon.IsNone()) P.Image(FLootScreen::Icon(Icon), {X - 74, Y + 66}, {148,148});
			else P.Star({X, Y + 143}, 63, Mustard);
			const float TitlePx = FMath::Min(38.f, 38.f * (Width - 50.f) / FMath::Max(1.f, Measure(Title, Font(EFont::Sign, 38.f)).X));
			P.Text(Title, {X, Y + 226}, EFont::Sign, TitlePx, Navy, EAlign::Center);
			P.Wrapped(What, {Left + 32.f, Y + 293.f}, Width - 64.f, EFont::Bold, 23, Ink, 1.19f, EAlign::Center);
			P.Circle({X, Y + 500}, 34, Hot ? Mustard : Navy, 5, Ink);
			P.Text(FString::FromInt(i + 1), {X, Y + 478}, EFont::Black, 33, Hot ? Ink : Cream, EAlign::Center);
			if (!R.Pocket.IsNone() && R.Pocket == Icon) P.Text(TEXT("HELD"), {X, Y + 425}, EFont::Black, 22, DarkRed, EAlign::Center);
		}
		P.Text(P.bPad ? TEXT("D-pad to browse      A to take      X to hold for next time") : TEXT("1–4 to take      Arrows to browse      P to hold for next time"),
			{Mid, Y + 571}, EFont::ExtraBold, 26, Cream, EAlign::Center);
	}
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
