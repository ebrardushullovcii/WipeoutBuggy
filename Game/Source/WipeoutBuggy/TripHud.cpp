// What's on the screen during a trip. Everything a normal round also has is painted by the round's own signs, in the same places and by the same rules
// (SRoundScreens, docs/calm-screen.md). Only what a trip alone has is painted here: the clock and the next boss, the level, the land ahead, stunts, the chain, gas money and the sights.
#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "EndlessLand.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "LootField.h"
#include "LootScreen.h"
#include "MenuWay.h"
#include "RoundScreens.h"
#include "Settle.h"
#include "SignKit.h"
#include "SpeedSwitches.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTips.h"
#include "TripExtras.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SLeafWidget.h"

using namespace Sign;

using TripSigns::KeyFor;

namespace
{
	float FitSign(const FString& Text, EFont Face, float Px, float Width) { return FMath::Min(Px, Px * Width / FMath::Max(1.f, Measure(Text, Font(Face, Px)).X)); }
}

namespace
{
	FString Stopwatch(float Seconds)
	{
		const int32 N = FMath::Max(0, FMath::CeilToInt(Seconds));
		return FString::Printf(TEXT("%d:%02d"), N / 60, N % 60);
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
		Signs = SNew(SRoundScreens, (ARoundController*)nullptr);
		SetCanTick(true);
		SetVisibility(EVisibility::HitTestInvisible);
	}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }

	virtual void Tick(const FGeometry& Geo, const double Time, const float InDt) override
	{
		if (!Trip.IsValid() && Owner.IsValid()) Trip = ARoadTrip::In(Owner->GetWorld());
		Invalidate(EInvalidateWidgetReason::Paint);
		SRoundScreens& S = *Signs;
		S.Round = Trip.Get();
		if (!IsReady()) return;
		ARoadTrip& R = *Trip.Get();
		// Nobody drives through the first pictures of a level. They come slowly, and things are still missing in them.
		if (!bSettled) { bSettled = true; Settle.Begin(true); if (Settle.IsUp()) Curtain = 1.f; }
		else Settle.Step(FMenuWay::NameOf("RoadTrip"));
		R.bSettling = Settle.IsUp();
		if (!R.bSettling) Curtain = FMath::Max(Curtain - Sign::FrameStep(InDt) / .45f, 0.f);
		S.Viewer = Owner.IsValid() ? Owner->GetOwningPlayerController() : nullptr;
		S.Now = Sign::Clock(Time); S.Dt = Sign::FrameStep(InDt);
		S.W = Geo.GetLocalSize().X; S.H = Geo.GetLocalSize().Y; S.Scale = Geo.Scale;
		S.ShownBoost = FMath::FInterpTo(S.ShownBoost, R.Car()->GetState().Boost, S.Dt, 12.f);
		const float Level = R.Rank + FMath::Clamp(float(R.Xp) / FMath::Max(R.Need(), 1), 0.f, 1.f);
		ShownLevel = Level < ShownLevel || ShownLevel <= 0.f ? Level : FMath::FInterpTo(ShownLevel, Level, S.Dt, 7.f);
		FrameTime = FMath::Lerp(FrameTime, float(FApp::GetDeltaTime()), .05f);
		R.Pages.Tick(R, S.Now);
		Watch(R);
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		if (!IsReady() || (FSpeedLab::bNoHud && !Trip->Pages.WantsMouse(*Trip))) return Layer;
		ARoadTrip& R = *Trip.Get();
		SRoundScreens& S = *Signs;
		FPainter P(Out, Geo, Layer, R.Car()->UsingGamepad());
		const float W = Geo.GetLocalSize().X, H = Geo.GetLocalSize().Y;
		FSpots& Spots = R.Pages.Spots;
		const bool bPicks = R.Loot()->IsPicking();
		if (R.Pages.IsOpen() || IsStopped(R) || bPicks)
		{
			Spots.Begin();
			// The pages are as wide as a 16:9 screen. On a narrower one, such as a laptop's, they get smaller instead of losing their edges.
			const float K = R.Pages.Smaller = FMath::Min(1.f, W / 1840.f);
			FPainter Page = K < 1.f ? P.Group({ 0, 0 }, { W / K, H / K }, K, 0.f, { 0, 0 }) : P;
			PaintPages(Page, R, W / K, H / K);
			P.Layer = Page.Layer;
		}
		else if (R.Journey.IsBetween()) R.Pages.Between(P, R, W, H);
		else
		{
			S.Lens = S.MakeLens();
			// The player's own size for the signs, like in a round.
			const float K = FMath::Min(FGameSettings::Live.Hud, FMath::Max(1.f, W * .5f / 779.f));
			S.W = W / K; S.H = H / K; S.HudScale = K;
			const FPainter Q = P.Group({ 0, 0 }, { W, H }, K, 0.f, { 0, 0 });
			Drive(Q, R);
			S.W = W; S.H = H; S.HudScale = 1.f;
			S.Lens.Reset();
			P.Layer = Q.Layer;
			R.Pages.Deck.PaintGone(P, R, W, H, S.Dt);
		}
		FTripPages::Arriving(P, R, W, H, Curtain);
		if (FGameSettings::Live.bFrames) P.Text(FString::FromInt(FMath::RoundToInt(1.f / FMath::Max(FrameTime, .001f))), { W * .5f, H - 27 }, EFont::Black, 22, Cream, EAlign::Center, 3.f);
		return P.Layer + 1;
	}

private:
	using ESign = FCalmScreen;
	TWeakObjectPtr<ATripHud> Owner;
	TWeakObjectPtr<ARoadTrip> Trip;
	/** The round's signs. Nobody sees this one itself: it only lends its paint. */
	TSharedPtr<SRoundScreens> Signs;
	FTripTips Tips;
	float FrameTime = .016f, ShownLevel = 0.f, ForecastLeft = 0.f, ForecastQuiet = 0.f;
	FSettle Settle;
	float Curtain = 0.f;
	bool bBorderWas = false, bSettled = false;
	mutable FName CardWas;

	/** The garage, the pause, the end and the cards. */
	void PaintPages(FPainter& P, ARoadTrip& R, float W, float H) const
	{
		FSpots& Spots = R.Pages.Spots;
		const SRoundScreens& S = *Signs;
		if (R.Pages.Settings.IsOpen()) R.Pages.Settings.Paint(P, W, H, S.Dt);
		else if (R.Pages.IsOpen()) R.Pages.Paint(P, R, W, H);
		else if (IsStopped(R)) R.Pages.Stop(P, R, W, H);
		else
		{
			R.Pages.Deck.Paint(P, R, Spots, W, H, S.Dt);
			{
				// In a column beside the slots, clear of the third card.
				const FPainter Q = P.Group({ 0, 0 }, { W, H }, .62f, 0.f, { 0, 0 });
				Stunts(Q, R, (H - 28.f - 178.f + 27.f) / .62f, 1.f, (W - 28.f - 516.f - 40.f) / .62f);
				P.Layer = Q.Layer;
			}
			// The keys move the card, and the mouse may also be on one of the buttons.
			const FName Card(*FString::Printf(TEXT("Card%d"), R.SelectedCard));
			if (Card != CardWas || Spots.Current.ToString().StartsWith(TEXT("Card"))) Spots.Focus(CardWas = Card);
		}
		Spots.End();
		if (!R.Pages.Settings.IsOpen()) Spots.DrawDuck(P, S.Dt, FGameSettings::Live.bCalm ? 0. : S.Now);
	}

	bool IsReady() const { return Trip.IsValid() && Trip->Land && Trip->Car() && Trip->Loot() && Trip->Arms(); }
	static bool IsStopped(const ARoadTrip& R) { return FTripPages::IsStopped(R); }
	/** Seconds until the next boss, and how long the wait for that one is. */
	static float NextBoss(const ARoadTrip& R, float& Wait)
	{
		const float Now = R.News.RoundSeconds;
		Wait = R.bWonTrip ? 70.f : FMath::Max(R.BossTime(R.BossCount) - R.LastBoss, 1.f);
		return FMath::Max(R.bWonTrip ? R.LastBoss + 70.f - Now : R.BossTime(R.BossCount) - Now, 0.f);
	}
	/** From 0 to 1: how close a stunt is to going off. -1: it has nothing to fill. */
	static float Charge(const FTripMeta& Meta, FName Stunt)
	{
		return FMath::Min(1.f, Stunt == "CloseShave" ? float(Meta.Stunts.Shaves) / FMath::Max(Meta.Stunts.ShavesNeeded, 1) : Stunt == "Doughnut" ? Meta.Stunts.Circle : Stunt == "Snowball" ? Meta.Stunts.Snow : Stunt == "BunnyHop" ? Meta.Stunts.Damage() / 2.2f : -1.f);
	}

	/** What brings each sign. The car's follow the round's rules. */
	void Watch(const ARoadTrip& R)
	{
		SRoundScreens& S = *Signs;
		if (S.SeenSerial != R.Serial) { S.SeenSerial = R.Serial; S.Signs.Reset(); S.BoostWas = R.Car()->GetState().Boost; bBorderWas = R.bBorder; ForecastLeft = 0.f; Tips.Reset(); }
		S.WatchCar();
		float Wait;
		const float Next = NextBoss(R, Wait);
		S.Signs.Want(ESign::Wave, TripSettings::bClock || Next < 20.f || FMath::Fmod(R.News.RoundSeconds, 60.f) < 1.f);
		S.Signs.Want(ESign::Xp, TripSettings::bClock);
		S.Signs.Watch(ESign::Xp, R.Rank);
		// Gas money trickles in with everybody who falls over. It only shows when it was a good deal at once.
		S.Signs.Watch(ESign::Points, R.Meta.MoneyNow() / 25);
		uint32 Stunts = 0;
		for (const FTripHas& One : R.Meta.Stunted) Stunts = HashCombine(Stunts, HashCombine(GetTypeHash(One.Name), One.Count));
		S.Signs.Watch(ESign::Item, Stunts);
		if (R.bBorder != bBorderWas) { bBorderWas = R.bBorder; if (!bBorderWas) ForecastLeft = FMath::Min(ForecastLeft, .5f); else if (R.BossId == 0 && ForecastQuiet <= 0.f) { ForecastLeft = ESign::Stay; ForecastQuiet = 40.f; } } // only where there is something to choose
		const bool bDrives = !IsStopped(R) && !R.Pages.IsOpen() && !R.Loot()->IsPicking();
		if (bDrives) { ForecastLeft -= S.Dt; ForecastQuiet -= S.Dt; Tips.Step(R, S.Dt, R.StopHeld <= 0.f && R.BossId == 0 && !R.Jobs.IsRunning() && R.Moment.SignLeft <= 0.f); } // nobody reads tips while a boss is after them, and a job's sign stands in the same place
		S.Signs.Step(S.Viewer.Get(), S.Dt, bDrives);

		S.MoreArrows.Reset();
		if (const FSurfer* Thief = R.Crowd()->Find(R.HuntId)) S.MoreArrows.Add({ { 100, Thief->Id }, Thief->Pos, 100.f, 220.f, TEXT("edge-warn"), TEXT("chest"), TEXT("Thief"), 1 });
		// A plate that is on the screen needs no arrow on top of it.
		const auto HasPlate = [&S](const FVector& At) { FVector2f On; return S.Project(At, On) && On.X >= 0.f && On.X <= S.W && On.Y <= S.H; };
		for (int32 i = 0; i < R.Journey.Exits.Num(); ++i) if (!HasPlate(R.Journey.Exits[i].At + FVector(0, 0, 1100)))
			S.MoreArrows.Add({ { 110 + i, R.Journey.Exits[i].Zone }, R.Journey.Exits[i].At, 500.f, 900.f, TEXT("edge-loot"), R.Journey.Exits[i].Perk == ETripPerk::Repair ? TEXT("repair") : TEXT("chest"), TEXT("Exit"), 3 });
		if (const FTripJobInfo* J = R.Jobs.Info(); J && (R.Jobs.IsOffered() || R.Jobs.IsRunning()))
			for (int32 i = 0; i < R.Jobs.Places.Num() && (i == 0 || J->Kind == ETripTask::Collect); ++i)
				if (!R.Jobs.IsOffered() || !HasPlate(R.Jobs.Places[i] + FVector(0, 0, 900))) S.MoreArrows.Add({ { 120, i }, R.Jobs.Places[i], 400.f, 700.f, TEXT("edge-loot"), *J->Icon, R.Jobs.IsOffered() ? TEXT("Job") : TEXT("Go"), 2 });
		if (!R.Journey.IsOpen() && !R.Jobs.IsRunning() && !R.StopName.IsEmpty() && R.StopHeld <= 0.f && (R.BossId == 0 || R.bNeedsFix))
		{
			const float Way = FMath::DegreesToRadians(float(R.Car()->GetActorRotation().Yaw) + R.StopTurn);
			S.MoreArrows.Add({ { 101, 0 }, R.Car()->GetActorLocation() + FVector(FMath::Cos(Way), FMath::Sin(Way), 0.) * (R.StopMetres * 100.f + 1500.f), 900.f, 900.f, R.bNeedsFix ? TEXT("edge-warn") : TEXT("edge-loot"), R.bNeedsFix ? TEXT("repair") : TEXT("scenic-route"), (R.bNeedsFix ? TEXT("Repairs ") : TEXT("")) + FString::Printf(TEXT("%d m"), FMath::RoundToInt(R.StopMetres)), R.bNeedsFix ? 0 : 5 });
		}
	}

	void Drive(const FPainter& P, const ARoadTrip& R) const
	{
		SRoundScreens& S = *Signs;
		const FCalmScreen& Few = S.Signs;
		const float W = S.W, H = S.H, K = ESign::IsOn() ? ESign::Size : 1.f;
		const bool bAll = Few.IsPeeking() || !ESign::IsOn();
		const FVector2f TopLeft(0.f, 0.f), Top(.5f, 0.f), LowLeft(0.f, 1.f), LowRight(1.f, 1.f);
		const auto On = [&](FVector2f Corner, float Down, float Alpha, TFunctionRef<void(const FPainter&)> Paint) { S.InCorner(P, Corner, Down, Alpha, Paint, K); };
		S.SignsWere = S.SignsNow; S.SignsNow = FVector2f(0.f, 0.f);
		S.SignsCovered = MoveTemp(S.SignsCover); S.SignsCover.Reset();
		S.LearnedWide = S.TallyWide = 0.f; S.ChestTagBoxes.Reset(); S.MarkedBosses.Reset(); S.NoteLow = 0.f; S.bHelpCovers = false;

		Hits(P, R);
		// Top left: the clock and the next boss, and one note below
		if (!FSpeedLab::bHideHudWave) On(TopLeft, 0.f, Few.Shown(ESign::Wave), [&](const FPainter& Q) { Clock(Q, R); });
		if (!FSpeedLab::bHideHudBoss && R.Moment.SignLeft > 0.f) Boss(P, R);
		else if (!FSpeedLab::bHideHudChests) Note(P, R, (28.f + 76.f * Few.Room(ESign::Wave)) * K, Few.IsPeeking());
		// Top middle: the boss, where a round has him below the tank
		if (!FSpeedLab::bHideHudBoss) On(Top, -(R.TankLook() >= 2 ? 216.f : 144.f), 1.f, [&](const FPainter& Q) { S.BossBar(Q); });
		// Bottom left: the car
		if (!FSpeedLab::bHideHudCar) On(LowLeft, 0.f, Few.Shown(ESign::Health), [&](const FPainter& Q) { S.LifeRing(Q); S.Covers({ 26.f, H - 234.f }, { 208.f, 234.f }); });
		if (!FSpeedLab::bHideHudCar) On(LowLeft, 0.f, 1.f, [&](const FPainter& Q) { Lost(Q, R); });
		if (!FSpeedLab::bHideHudBoost)
		{
			const float Lower = 84.f * (1.f - Few.Room(ESign::Boost));
			On(LowLeft, 0.f, Few.Shown(ESign::Boost), [&](const FPainter& Q) { S.BoostBoard(Q); S.Covers({ 248.f, H - 118.f }, { 362.f, 90.f }); });
			On(LowLeft, Lower, Few.Shown(ESign::Xp), [&](const FPainter& Q) { Level(Q, R); S.Covers({ 248.f, H - 206.f }, { 362.f, 88.f }); });
			On(LowLeft, Lower, Few.Shown(ESign::Points), [&](const FPainter& Q) { Money(Q, R); S.Covers({ 248.f, H - 266.f }, { 362.f, 56.f }); });
		}
		if (!FSpeedLab::bHideHudBuild)
		{
			// Nobody builds here, so the trick has the build key's place.
			On(LowLeft, 86.f, Few.Shown(ESign::Trick), [&](const FPainter& Q) { S.TrickButton(Q); });
			if (!FSpeedLab::bNoNumbers) On(LowLeft, 86.f, 1.f, [&](const FPainter& Q) { if (S.HasCall()) S.TrickCall(Q); else Chain(Q, R); });
		}
		// Bottom right: the weapons, and the stunts where a round has the things to throw
		const float Rows = bAll ? 178.f + 28.f : FMath::Lerp(28.f, 118.f, Few.Room(ESign::Weapons));
		if (!FSpeedLab::bHideHudWeapons)
		{
			On(LowRight, 0.f, Few.Shown(ESign::Weapons), [&](const FPainter& Q) { if (bAll) FLootScreen::Slots(Q, R, W, H, S.Now); else S.WeaponRow(Q); });
			On(LowRight, 0.f, 1.f, [&](const FPainter& Q) { Stunts(Q, R, H - Rows - 44.f, Few.Shown(ESign::Item)); });
			if (!FSpeedLab::bNoNumbers) On(LowRight, 206.f - Rows - (R.Meta.Stunted.Num() ? 104.f : 0.f), 1.f, [&](const FPainter& Q) { S.Evolved(Q); });
		}
		CarMark(P, R);
		Exits(P, R);
		TripExtras::Paint(P, R, W, H, FMath::Max(S.NoteLow + 12.f, 28.f + 76.f * Few.Room(ESign::Wave) * K));
		for (const FBox2f& B : TripExtras::Covered()) S.Covers(B.Min, B.Max - B.Min);
		Offer(P, R);
		if (R.Jobs.IsRunning() && R.Moment.SignLeft <= 0.f) On({ .5f, 1.f }, 0.f, 1.f, [&](const FPainter& Q) { Job(Q, R); });
		else if (R.StopHeld > 0.f) On({ .5f, 1.f }, 0.f, 1.f, [&](const FPainter& Q) { S.Underway(Q, R.StopName.Left(1).ToUpper() + R.StopName.Mid(1), TripSettings::Hold - R.StopHeld, R.StopHeld / FMath::Max(TripSettings::Hold, .1f)); });
		else if (!Tips.Now().IsEmpty() && R.Moment.SignLeft <= 0.f) On({ .5f, 1.f }, 0.f, 1.f, [&](const FPainter& Q) { Tip(Q, Tips.Now()); });
		if (bAll) On({ 0.f, .5f }, 0.f, 1.f, [&](const FPainter& Q) { Rules(Q, R); });
		if (bAll) On({ 1.f, .5f }, 0.f, 1.f, [&](const FPainter& Q) { Sets(Q, R); });
		if (!FSpeedLab::bHideHudWeapons && TripSettings::bSpecials && !R.Meta.Special.Who.IsNone()) On(LowRight, 0.f, 1.f, [&](const FPainter& Q) { Special(Q, R, H - Rows - 50.f); });

		// What stands in the world and where to find it, exactly like in a round
		if (S.NoteLow > 0.f) S.ChestTagBoxes.Add(FBox2f(FVector2f(0, 0), FVector2f(S.NoteRight + 8.f, S.NoteLow + 8.f)));
		S.ChestTagBoxes.Append(S.SignsCovered);
		if (!FSpeedLab::bHideHudChests) S.CarrierTags(P);
		S.MostChestTags = R.BossId ? 0 : TripSettings::ChestTags;
		if (!FSpeedLab::bHideHudChests && !FSpeedLab::bNoNumbers) S.ChestTags(P);
		if (!FSpeedLab::bHideHudEdges) S.Edges(P);
	}

	/** Over each exit: where it leads and what waits there. At the edge of the picture an arrow of the round's kind takes over. */
	/** Late in a trip the car's own weapons hide it. This stands over them. */
	void CarMark(const FPainter& P, const ARoadTrip& R) const
	{
		const float Shown = FMath::Clamp((R.CarCrowd - .35f) * 2.5f, 0.f, 1.f) * FMath::Min(TripSettings::CarMark, 1.f);
		FVector2f At;
		if (Shown <= .02f || !S().Project(R.Car()->GetActorLocation() + FVector(0, 0, 360), At)) return;
		const float K = FMath::Max(TripSettings::CarMark, .5f); At.Y += FMath::Sin(S().Now * 5.) * 3.f;
		const auto Arrow = [&](float Grow, const FLinearColor& Color)
		{
			const FVector2f Points[] = { At + FVector2f(-20.f - Grow, -26.f - Grow * .7f) * K, At + FVector2f(20.f + Grow, -26.f - Grow * .7f) * K, At + FVector2f(0.f, Grow * 1.3f) * K };
			P.Faded(Shown * .9f).Shape(Points, Color);
		};
		Arrow(6.f, Ink); Arrow(0.f, Mustard);
	}

	void Exits(const FPainter& P, const ARoadTrip& R) const
	{
		const SRoundScreens& S0 = S();
		for (int32 i = 0; i < R.Journey.Exits.Num(); ++i)
		{
			const FTripExit& X = R.Journey.Exits[i];
			FVector2f At;
			if (!S0.Project(X.At + FVector(0, 0, 1100), At) || At.X < 0.f || At.X > S0.W || At.Y > S0.H) continue;
			const float Metres = float(FVector::Dist2D(X.At, R.Car()->GetActorLocation())) * .01f, Size = FMath::GetMappedRangeValueClamped(FVector2f(30.f, 160.f), FVector2f(1.05f, .72f), Metres);
			const FString Land = R.Land->AllZones()[X.Zone].DisplayName, Perk = FTripJourney::PerkTitle(X.Perk);
			const float Wide = FMath::Max(Measure(Land, Font(EFont::Sign, 38)).X, Measure(Perk, Font(EFont::ExtraBold, 27)).X + 44.f) + 56.f, High = 112.f;
			FVector2f Mid(FMath::Clamp(At.X, Wide * Size * .5f + 12.f, S0.W - Wide * Size * .5f - 12.f), FMath::Clamp(At.Y, 250.f, S0.H * .55f));
			const float In = Pop(R.Journey.OpenFor / .35f);
			// Up close the gate's own sign says the same.
			const float There = FMath::GetMappedRangeValueClamped(FVector2f(38.f, 60.f), FVector2f(0.f, 1.f), Metres);
			if (There <= 0.f) continue;
			const FPainter Q = P.Faded(There).Group(Mid - FVector2f(Wide, High) * .5f, { Wide, High }, Size * In, i ? 1.f : -1.f, { .5f, .5f });
			Q.Plate(i ? EPlate::Mustard : EPlate::Teal, { 0, 0 }, { Wide, High });
			Q.Text(Land, { Wide * .5f, 12 }, EFont::Sign, 38, i ? Ink : Cream, EAlign::Center);
			const float Pw = Measure(Perk, Font(EFont::ExtraBold, 27)).X + 44.f;
			const FString Icon = FTripJourney::PerkIcon(X.Perk);
			if (X.Perk == ETripPerk::Money || X.Perk == ETripPerk::Stars) Q.Piece(*Icon, { (Wide - Pw) * .5f, 62 }, { 36, 36 }); else Q.Image(Icon, { (Wide - Pw) * .5f, 62 }, { 36, 36 });
			Q.Text(Perk, { (Wide - Pw) * .5f + 44.f, 62 }, EFont::ExtraBold, 27, i ? Ink : Cream);
			P.Layer = Q.Layer;
		}
	}

	/** Over the light of an offer: what it is and what it pays. Short, because there's a crowd to look at. */
	void Offer(const FPainter& P, const ARoadTrip& R) const
	{
		const FTripJobInfo* J = R.Jobs.Info();
		if (!J || !R.Jobs.IsOffered() || R.Jobs.Places.IsEmpty()) return;
		const SRoundScreens& S0 = S();
		FVector2f At;
		const FVector Spot = R.Jobs.Places[0];
		if (!S0.Project(Spot + FVector(0, 0, 900), At) || At.X < 0.f || At.X > S0.W || At.Y > S0.H) return;
		const FString Pays = FTripJobs::PrizeTitle(J->Prize, R.Jobs.NextIsBig());
		const float Metres = float(FVector::Dist2D(Spot, R.Car()->GetActorLocation())) * .01f, Size = FMath::GetMappedRangeValueClamped(FVector2f(20.f, 120.f), FVector2f(.9f, .62f), Metres);
		const float Wide = FMath::Max(Measure(J->Title, Font(EFont::Sign, 34)).X, Measure(Pays, Font(EFont::ExtraBold, 26)).X) + 130.f, High = 104.f;
		const FVector2f Mid(FMath::Clamp(At.X, Wide * Size * .5f + 12.f, S0.W - Wide * Size * .5f - 12.f), FMath::Clamp(At.Y, 230.f, S0.H * .6f));
		const FPainter Q = P.Group(Mid - FVector2f(Wide, High) * .5f, { Wide, High }, Size * Pop(R.Jobs.Since / .3f), 0.f, { .5f, .5f });
		Q.Plate(EPlate::Navy, { 0, 0 }, { Wide, High });
		Q.Image(J->Icon, { 20, 16 }, { 72, 72 });
		Q.Text(J->Title, { 106, 12 }, EFont::Sign, 34, Mustard);
		Q.Text(Pays, { 106, 58 }, EFont::ExtraBold, 26, Cream);
		P.Layer = Q.Layer;
	}

	/** The running job, where a round says that something is under way: what to do, how far it is, and the time. */
	void Job(const FPainter& P, const ARoadTrip& R) const
	{
		const FTripJobInfo* J = R.Jobs.Info();
		if (!J) return;
		const float Wide = 700.f, High = 132.f, Left = FMath::Max(R.Jobs.Left, 0.f), Share = Left / FMath::Max(R.Jobs.Full, .1f);
		const bool bNarrow = S().W * .5f < (Wide * .5f + 630.f) * (ESign::IsOn() ? ESign::Size : 1.f), bHurry = Left < 6.f && J->Kind != ETripTask::Clean;
		const FVector2f A((S().W - Wide) * .5f, S().H - (bNarrow ? 370.f : 64.f) - High);
		S().Covers(A, { Wide, High });
		P.Plate(bHurry ? EPlate::Red : EPlate::Teal, A, { Wide, High });
		P.Image(J->Icon, A + FVector2f(24, 22), { 88, 88 });
		const FString Far = J->Kind == ETripTask::Deliver && R.Jobs.Places.Num() ? FString::Printf(TEXT("%d m"), FMath::RoundToInt(float(FVector::Dist2D(R.Jobs.Places[0], R.Car()->GetActorLocation())) * .01f)) : R.Jobs.Progress();
		const float Fw = Far.IsEmpty() ? 0.f : Measure(Far, Font(EFont::Black, 36)).X + 20.f;
		P.Text(J->Title, A + FVector2f(130, 14), EFont::Sign, FitSign(J->Title, EFont::Sign, 34, Wide - 160.f - Fw), Mustard);
		if (Fw > 0.f) P.Text(Far, A + FVector2f(Wide - 28.f, 12), EFont::Black, 36, Cream, EAlign::Right);
		// How it's done stays there for the first seconds, then it's only the bar.
		P.Text(R.Jobs.Since < 7.f ? J->Line : FString::Printf(TEXT("%d seconds"), FMath::CeilToInt(Left)), A + FVector2f(130, 56), EFont::Bold, FitSign(J->Line, EFont::Bold, 27, Wide - 160.f), Cream);
		P.Bar(A + FVector2f(130, 94), { Wide - 158.f, 20 }, FMath::Clamp(Share, 0.f, 1.f), bHurry ? Cream : Mustard, 7, true);
	}

	/** Like the wave's counter: how long you've been driving, when the next boss comes, and a thin bar for him. Teal once the trip is won. */
	void Clock(const FPainter& P, const ARoadTrip& R) const
	{
		float Wait;
		const float Left = NextBoss(R, Wait);
		const FSurfer* Boss = R.Crowd()->Find(R.BossId);
		const FString Now = Stopwatch(FMath::FloorToFloat(R.News.RoundSeconds)), Of = R.bWonTrip ? FString() : TEXT("/") + FString::FromInt(FMath::RoundToInt(TripSettings::GoalSeconds / 60.f));
		const float Nw = FMath::Max(Measure(Now, Font(EFont::Sign, 34)).X, Measure(TEXT("00:00"), Font(EFont::Sign, 34)).X * (R.News.RoundSeconds < 600.f ? .82f : 1.f)), Ow = Of.IsEmpty() ? 0.f : Measure(Of, Font(EFont::ExtraBold, 26)).X;
		const float X = 22.f + Nw + Ow + 20.f, Wide = X + 54.f + Measure(TEXT("0:00"), Font(EFont::Black, 36)).X + 24.f;
		const FVector2f At(30.f, 28.f);
		P.Plate(R.bWonTrip ? EPlate::Teal : EPlate::Navy, At, { Wide, 66.f });
		S().Covers(At, { Wide, 66.f });
		P.Text(Now, At + FVector2f(22.f, 8.f), EFont::Sign, 34, Mustard);
		if (!Of.IsEmpty()) P.Text(Of, At + FVector2f(23.f + Nw, 17.f), EFont::ExtraBold, 26);
		P.Image(Boss ? SRoundScreens::EnemyIcon(Boss->Info->Name) : TEXT("enemy-boss"), At + FVector2f(X, 7.f), { 46.f, 46.f });
		P.Text(Boss ? FString(TEXT("here")) : Stopwatch(Left), At + FVector2f(X + 54.f, 7.f), EFont::Black, 36, !Boss && Left < 15.f ? Mustard : Cream);
		const float Here = Boss ? 1.f : FMath::Clamp(1.f - Left / Wait, 0.f, 1.f), Full = Wide - 28.f;
		if (R.bWonTrip) { P.Fill(At + FVector2f(14.f, 55.f), { Full * Here, 4.f }, Boss ? Red : Mustard, 2.f); return; }
		// One piece of road for every stretch: those behind you are full, and this one fills up until its boss comes.
		const int32 Of6 = FMath::Max(TripSettings::BossGoal, 1);
		const float Each = (Full - (Of6 - 1) * 5.f) / Of6;
		for (int32 i = 0; i < Of6; ++i)
		{
			const FVector2f B = At + FVector2f(14.f + i * (Each + 5.f), 54.f);
			P.Fill(B, { Each, 5.f }, Hex(0x0B1620), 2.5f);
			if (const float Share = i < R.BossCount ? 1.f : i == R.BossCount ? Here : 0.f; Share > 0.f) P.Fill(B, { Each * Share, 5.f }, i == R.BossCount && Boss ? Red : Mustard, 2.5f);
		}
	}

	/** A boss comes or is beaten: the one sign in a trip that is big and in the middle. It drops in below the car, because the boss himself is above it, stays two seconds and goes. */
	void Boss(const FPainter& P, const ARoadTrip& R) const
	{
		const auto& M = R.Moment;
		const float W = S().W, Age = (M.bGood ? 2.2f : 2.6f) - M.SignLeft, In = Pop(Age / .3f), Out = FMath::Clamp(M.SignLeft / .22f, 0.f, 1.f);
		const FString Title = M.Title.ToUpper();
		const float Wide = FMath::Max(Measure(Title, Font(EFont::Sign, 84)).X, Measure(M.Line, Font(EFont::Black, 38)).X) + 290.f, High = 196.f;
		// Beside the health and the level, however narrow the window is.
		const float Size = FMath::Min(.8f, (W - 660.f) / Wide);
		const FVector2f Middle(FMath::Max(W * .5f, 640.f + Wide * Size * .5f), S().H - 40.f - High * .5f), At = Middle - FVector2f(Wide, High) * .5f;
		S().Covers(Middle - FVector2f(Wide, High) * (Size * .5f), FVector2f(Wide, High) * Size);
		const FPainter Q = P.Group(At, { Wide, High }, Size * FMath::Lerp(1.7f, 1.f, In) * (.9f + .1f * Out), M.bGood ? -1.2f : 1.2f, { .5f, .5f }).Faded(FMath::Min(FMath::Clamp(Age / .12f, 0.f, 1.f), Out));
		Q.Plate(M.bMerge ? EPlate::Navy : M.bGood ? EPlate::Teal : EPlate::Red, { 0.f, 0.f }, { Wide, High });
		Q.Image(M.bMerge ? FLootScreen::Icon(M.Who) : SRoundScreens::EnemyIcon(M.Who), { 34.f, 18.f }, { 160.f, 160.f });
		Q.Text(Title, { 224.f, 28.f }, EFont::Sign, 84, M.bMerge ? Hex(0xD3AEFF) : Mustard);
		Q.Text(M.Line, { 228.f, 130.f }, EFont::Black, 38, Cream);
		P.Layer = Q.Layer;
	}

	/** One thing to say, on the round's plate in the corner: news first, otherwise the land that comes. */
	void Note(const FPainter& P, const ARoadTrip& R, float Top, bool bAll) const
	{
		SRoundScreens::FNote N;
		if (R.NoticeLeft > 0.f && !IsLanding(R.Notice))
		{
			if (!R.Notice.Split(TEXT("   /   "), &N.Title, &N.Text)) N.Title = R.Notice;
			N.Left = R.NoticeLeft;
			const FSurfer* Boss = R.Crowd()->Find(R.BossId);
			if (Boss && N.Title.StartsWith(Boss->Info->DisplayName)) { N.Icon = SRoundScreens::EnemyIcon(Boss->Info->Name); N.Plate = EPlate::Red; N.bBig = N.bStripes = true; }
			else if (N.Title.Contains(TEXT("thief"))) N.Icon = TEXT("chest");
			else if (N.Title.StartsWith(TEXT("Boss down"))) { N.Icon = TEXT("trophy"); N.Plate = EPlate::Teal; }
			else if (N.Title == R.Land->AllZones()[R.ZoneIndex].DisplayName) { N.Plate = EPlate::Teal; if (N.Text.IsEmpty() && Ahead(R, N.Text) && !N.Text.StartsWith(TEXT("Left"))) N.Text = TEXT("Then ") + N.Text; else if (N.Text == N.Title) N.Text.Reset(); }
			else if (N.Text.Contains(TEXT("Challenge done")) || N.Title.EndsWith(TEXT("!"))) N.bStar = N.Text.Contains(TEXT("Challenge done"));
		}
		else if ((ForecastLeft > 0.f || bAll) && Ahead(R, N.Text)) { N.Title = TEXT("The road ahead"); N.Left = bAll ? 10.f : ForecastLeft; }
		else { S().NoteSeen = FString(); return; }
		S().PaintNote(P, Top, N);
	}
	static bool IsLanding(const FString& Said) { return Said.StartsWith(TEXT("Clean landing")); }
	/** "Left: Moon. Right: Snow" */
	static bool Ahead(const ARoadTrip& R, FString& Out)
	{
		FString A, B;
		if (R.Forecast.IsEmpty()) return false;
		if (R.Forecast.Split(TEXT("/"), &A, &B)) Out = TEXT("Left: ") + A.Replace(TEXT("<"), TEXT("")).TrimStartAndEnd() + TEXT(". Right: ") + B.Replace(TEXT(">"), TEXT("")).TrimStartAndEnd();
		else Out = R.Forecast.Replace(TEXT("Ahead   "), TEXT("")).TrimStartAndEnd();
		// The land you are already in is no news.
		if (Out == R.Land->AllZones()[R.ZoneIndex].DisplayName) return false;
		return true;
	}

	/** The XP star with the level instead of a sum, because here XP buys nothing. The bar beside it runs to the next one. */
	void Level(const FPainter& P, const ARoadTrip& R) const
	{
		const FVector2f Stack(248, S().H - 36 - 74);
		const float Bump = R.Crowd()->Clock() - R.News.XpGained < .16 ? 1.2f : 1.f;
		const FString N = FString::FromInt(FMath::FloorToInt(ShownLevel));
		P.Piece(TEXT("xp-star"), Stack + FVector2f(40 - 40 * Bump, -92 + 40 - 40 * Bump), FVector2f(80, 80) * Bump);
		P.Text(N, Stack + FVector2f(90, -92), EFont::Black, 66, Cream, EAlign::Left, 5);
		const float X = 90.f + Measure(N, Font(EFont::Black, 66)).X + 18.f, Wide = FMath::Max(356.f - X, 120.f);
		P.Text(TEXT("LEVEL"), Stack + FVector2f(X, -88), EFont::Black, 26, Cream, EAlign::Left, 4);
		P.Outlined(Stack + FVector2f(X + 3, -51), { Wide, 24 }, Empty, 8, 5);
		P.Fill(Stack + FVector2f(X + 3, -51), { FMath::Max(Wide * FMath::Frac(ShownLevel), 6.f), 24 }, Mustard, 8);
	}

	void Money(const FPainter& P, const ARoadTrip& R) const
	{
		const FVector2f At(248, S().H - 36 - 74 - 92 - 62);
		TripSigns::Gas(P, At + FVector2f(40, 26), 26.f);
		P.Text(Number(R.Meta.MoneyNow()) + TEXT(" gas money"), At + FVector2f(90, 4), EFont::Black, 36, Mustard, EAlign::Left, 4);
	}

	/** What a landing is about to bank, where the round calls its tricks. */
	void Chain(const FPainter& P, const ARoadTrip& R) const
	{
		FString What, Worth;
		if (R.NoticeLeft > 0.f && IsLanding(R.Notice)) { R.Notice.Split(TEXT("   /   "), &What, &Worth); What += TEXT("!"); }
		else if (R.Feel.CallLeft > 0.f) { What = R.Feel.Call + TEXT("!"); Worth = R.Chain > 1 ? FString::Printf(TEXT("%d in a row   +%d XP"), R.Chain, R.Feel.Paid) : FString::Printf(TEXT("+%d XP"), R.Feel.Paid); }
		else if (R.Chain > 1) { What = FString::Printf(TEXT("%d in a row"), R.Chain); Worth = TEXT("Land on your wheels to keep the points"); }
		else return;
		const FPainter C = P.Group({ 34, S().H - 446 - 110 }, { 900, 110 }, SRoundScreens::CallSize, -4.f, { 0, 1 }).Faded(FMath::Min(1.f, FMath::Max3(R.NoticeLeft, R.ChainLeft, R.Feel.CallLeft) * 4.f));
		C.Text(What, { 0, -6 }, EFont::Sign, 68, Mustard, EAlign::Left, 7, 6);
		C.Text(Worth, { 8, 76 }, EFont::Black, 40, Cream, EAlign::Left, 5);
		P.Layer = C.Layer;
		// Arrows stay out of it. It leans up to the right, so its end stands a little higher than its start.
		const float Wide = FMath::Max(Measure(What, Font(EFont::Sign, 68)).X, 8.f + Measure(Worth, Font(EFont::Black, 40)).X) * SRoundScreens::CallSize, High = 130.f * SRoundScreens::CallSize + Wide * .07f;
		S().Covers({ 34.f, S().H - 440.f - High }, { Wide, High });
	}

	/** Discs like the ones for the things to throw, with a ring for how close each stunt is. One that fills up shows by itself. */
	void Stunts(const FPainter& P, const ARoadTrip& R, float Y, float Shown, float Column = 0.f) const
	{
		const TArray<FTripHas>& All = R.Meta.Stunted;
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const float Full = Charge(R.Meta, All[i].Name), Alpha = FMath::Max(Shown, FMath::Clamp(Full * 8.f, 0.f, 1.f));
			if (Alpha < .01f) continue;
			const FPainter Q = P.Faded(Alpha);
			const FVector2f C = Column > 0.f ? FVector2f(Column, Y + 100.f * i) : FVector2f(S().W - 28.f - 44.f - 102.f * (All.Num() - 1 - i), Y);
			Q.Circle(C, 43.f, Ink); Q.Circle(C, 38.f, Orange, 4.f, Cream);
			const auto Around = [&](float Share)
			{
				TArray<FVector2f, TInlineAllocator<48>> Rim;
				const int32 Dots = FMath::Max(FMath::CeilToInt(40.f * Share), 1);
				for (int32 k = 0; k <= Dots; ++k) { const float A = -PI * .5f + 2.f * PI * Share * k / Dots; Rim.Add(C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 43.f); }
				return Rim;
			};
			if (Full >= 0.f) { Q.Line(Around(1.f), Ink, 17.f); if (Full > .02f) Q.Line(Around(Full), Mustard, 10.f); }
			Q.Image(FLootScreen::Icon(All[i].Name), C - FVector2f(37, 37), { 74, 74 });
			if (All[i].Count > 1) { Q.Circle(C + FVector2f(-30, -30), 18.f, Red, 4.f, Cream); Q.Text(FString::FromInt(All[i].Count), C + FVector2f(-30, -48), EFont::Black, 29, Cream, EAlign::Center); }
			P.Layer = Q.Layer;
		}
	}

	/** The driver's face with a ring that fills up, left of the stunts, and its key once it's ready. */
	void Special(const FPainter& P, const ARoadTrip& R, float Y) const
	{
		const FTripSpecial& One = R.Meta.Special;
		const bool bRuns = One.Left > 0.f, bReady = One.IsReady();
		const float Full = bRuns ? One.Left / FMath::Max(One.Lasts, .1f) : One.Charge, Hop = bReady ? 1.f + .05f * FMath::Abs(FMath::Sin(float(S().Now) * 4.f)) : 1.f;
		const FVector2f C(S().W - 28.f - 54.f - 102.f * R.Meta.Stunted.Num(), Y);
		const FPainter Q = P.Faded(bReady || bRuns ? 1.f : .7f);
		const float Rim = 50.f * Hop;
		const auto Around = [&](float Share)
		{
			TArray<FVector2f, TInlineAllocator<48>> Out;
			const int32 Dots = FMath::Max(FMath::CeilToInt(40.f * Share), 1);
			for (int32 k = 0; k <= Dots; ++k) { const float A = -PI * .5f + 2.f * PI * Share * k / Dots; Out.Add(C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Rim); }
			return Out;
		};
		Q.Circle(C, Rim, Ink); Q.Circle(C, Rim - 5.f, bRuns ? Red : bReady ? Teal : Navy, 4.f, Cream);
		Q.Line(Around(1.f), Ink, 18.f);
		if (Full > .02f) Q.Line(Around(Full), bRuns ? Red : Mustard, 11.f);
		Q.Image(FChallenges::Icon(One.Who), C - FVector2f(42, 42) * Hop, FVector2f(84, 84) * Hop);
		if (bReady)
		{
			const FKeyName Key = KeyFor(EAct::Item1);
			Q.Key(Key, C + FVector2f(-FPainter::KeyWidth(Key, P.bPad) * .5f, 30.f));
		}
		S().Covers(C - FVector2f(60, 60), { 120.f, 130.f });
		P.Layer = Q.Layer;
	}

	/** With every sign on the screen: how far each set is, and what it does by now. */
	void Sets(const FPainter& P, const ARoadTrip& R) const
	{
		const FTripSets& Has = R.Meta.Sets;
		TArray<int32, TInlineAllocator<8>> Show;
		for (int32 i = 0; i < FTripSets::All().Num(); ++i) if (Has.Has(i) >= 2) Show.Add(i);
		Show.Sort([&](int32 A, int32 B) { return Has.Has(A) > Has.Has(B); });
		if (Show.Num() > 4) Show.SetNum(4);
		if (Show.IsEmpty()) return;
		constexpr float Wide = 520.f, Row = 104.f;
		const float High = 66.f + Show.Num() * Row;
		const FVector2f At(S().W - 30.f - Wide, S().H * .5f - High * .5f - 60.f);
		P.Plate(EPlate::Navy, At, { Wide, High });
		P.Text(TEXT("Your sets"), At + FVector2f(28, 14), EFont::Sign, 30, Mustard);
		for (int32 i = 0; i < Show.Num(); ++i)
		{
			const FTripSet& Set = FTripSets::All()[Show[i]];
			const int32 N = Has.Has(Show[i]), Tier = FTripSets::TierOf(N);
			const FVector2f L = At + FVector2f(28, 58 + i * Row);
			P.Circle(L + FVector2f(12, 18), 12.f, Set.Color, 3.f, Cream);
			P.Text(Set.Title, L + FVector2f(36, 0), EFont::ExtraBold, 28);
			P.Text(FString::Printf(TEXT("%d"), N), L + FVector2f(Wide - 56.f, -3), EFont::Black, 32, Mustard, EAlign::Right);
			P.Wrapped(Set.What[FMath::Max(Tier - 1, 0)], L + FVector2f(36, 36), Wide - 100.f, EFont::Bold, 22, Cream, 1.1f);
		}
	}

	/** What a new player should know now, where the tutorial of a normal round says it. The arrows make room for it in the same way. */
	void Tip(const FPainter& P, const FTripTips::FLine& Line) const
	{
		constexpr float Px = 38.f, Most = 720.f;
		const FKeyName Key = Line.Key == EAct::Count ? FKeyName{ TEXT(""), TEXT("") } : KeyFor(Line.Key);
		const float Kw = *(P.bPad ? Key.Pad : Key.Key) ? FPainter::KeyWidth(Key, P.bPad) + 18.f : 0.f, Iw = Line.Icon.IsEmpty() || !HasPicture(Line.Icon) ? 0.f : 104.f;
		const float Room = FMath::Min(FMath::Max(Measure(Line.Text, Font(EFont::Bold, Px)).X, Kw + Measure(Line.Title, Font(EFont::Sign, 32)).X) + 4.f, Most);
		const float High = FMath::Max(84.f + P.Faded(0.f).Wrapped(Line.Text, { 0, 0 }, Room, EFont::Bold, Px), Iw > 0.f ? 136.f : 0.f), Wide = Iw + Room + 60.f;
		// In a narrow window it stands above the car's signs and the weapons instead of between them.
		const bool bNarrow = S().W * .5f < (Wide * .5f + 630.f) * (ESign::IsOn() ? ESign::Size : 1.f);
		const FVector2f A((S().W - Wide) * .5f, S().H - (bNarrow ? 370.f : 64.f) - High);
		S().RaceSignAt = A; S().RaceSignSize = { Wide, High }; S().RaceSignSeen = S().Now; S().bRaceHasIt = false;
		S().Covers(A, { Wide, High }); // a stop's metres stand beside its arrow, and they stay out of here too
		P.Plate(EPlate::Teal, A, { Wide, High });
		if (Iw > 0.f) P.Image(Line.Icon, A + FVector2f(26.f, High * .5f - 46.f), { 92, 92 });
		if (Kw > 0.f) P.Key(Key, A + FVector2f(30.f + Iw, 16.f));
		P.Text(Line.Title, A + FVector2f(30.f + Iw + Kw, 17.f), EFont::Sign, 32, Mustard);
		P.Wrapped(Line.Text, A + FVector2f(30.f + Iw, 66.f), Room, EFont::Bold, Px);
	}

	void Rules(const FPainter& P, const ARoadTrip& R) const
	{
		const TArray<FTripHas>& All = R.Meta.Rules;
		if (All.IsEmpty()) return;
		float Wide = 300.f;
		for (const FTripHas& One : All) Wide = FMath::Max(Wide, Measure(TripCards::Title(R.Arms()->Load, One.Name), Font(EFont::Bold, 30)).X + 60.f);
		const float High = 74.f + All.Num() * 40.f;
		const FVector2f At(30.f, S().H * .5f - High * .5f);
		P.Plate(EPlate::Navy, At, { Wide, High });
		P.Text(TEXT("House rules"), At + FVector2f(28, 14), EFont::Sign, 30, Mustard);
		for (int32 i = 0; i < All.Num(); ++i) P.Text(TripCards::Title(R.Arms()->Load, All[i].Name), At + FVector2f(28, 58 + i * 40), EFont::Bold, 30);
	}

	/** A hit: an arc on the side it came from, and the edge of the screen for a big one. */
	void Hits(const FPainter& P, const ARoadTrip& R) const
	{
		const float Clear = TripSettings::HitShows;
		if (Clear <= 0.f) return;
		const FLinearColor Danger = FGameSettings::Live.Danger;
		float Sum = 0.f, Fresh = 0.f;
		for (const ARoadTrip::FCarHurt& Hit : R.Hurts)
		{
			const float Left = 1.f - float(R.Crowd()->Clock() - Hit.At) / ARoadTrip::HurtLasts;
			if (Left <= 0.f || Left > 1.f) continue;
			Sum += Hit.Share; Fresh = FMath::Max(Fresh, Left);
			if (!Hit.bFrom) continue;
			const FVector To = Hit.From - R.Car()->GetActorLocation();
			const float Way = FMath::DegreesToRadians(FMath::UnwindDegrees(float(To.Rotation().Yaw - R.Car()->GetActorRotation().Yaw)) - 90.f), Half = .22f + FMath::Min(Hit.Share * 4.f, .4f);
			TArray<FVector2f> Arc;
			for (int32 i = 0; i <= 12; ++i) { const float A = Way + Half * (i / 6.f - 1.f); Arc.Add({ S().W * .5f + 330.f * FMath::Cos(A), S().H * .6f + 210.f * FMath::Sin(A) }); }
			const float Thick = (12.f + 160.f * FMath::Min(Hit.Share, .15f)) * Clear;
			const FPainter Q = P.Faded(FMath::Min(1.f, Left * 1.6f) * FMath::Min(Clear, 1.f));
			Q.Line(Arc, Ink, Thick + 8.f); Q.Line(Arc, Danger, Thick);
			P.Layer = Q.Layer;
		}
		if (Sum > .03f) P.EdgeGlow({ S().W, S().H }, 190.f, Danger.CopyWithNewOpacity(FMath::Min((Sum - .03f) * 3.f, .6f) * Fresh * FMath::Min(Clear, 1.f)));
	}
	/** How much the last hits took, right at the life ring. */
	void Lost(const FPainter& P, const ARoadTrip& R) const
	{
		float Sum = 0.f, Fresh = 0.f;
		for (const ARoadTrip::FCarHurt& Hit : R.Hurts)
			if (const float Left = 1.f - float(R.Crowd()->Clock() - Hit.At) / ARoadTrip::HurtLasts; Left > 0.f && Left <= 1.f) { Sum += Hit.Share; Fresh = FMath::Max(Fresh, Left); }
		if (Sum > 0.f && TripSettings::HitShows > 0.f) P.Faded(FMath::Min(1.f, Fresh * 2.f)).Text(FString::Printf(TEXT("-%d"), FMath::Max(FMath::RoundToInt32(Sum * R.CarMax()), 1)), { 130, S().H - 26 - 104 - 40 - 18.f * (1.f - Fresh) }, EFont::Sign, 58, FGameSettings::Live.Danger, EAlign::Center, 6);
	}
	SRoundScreens& S() const { return *Signs; }
};

/** For pictures of the screens, see harness/trip_screens.py. */
TSharedRef<SWidget> TripScreen(ATripHud* Hud) { return SNew(STripHud, Hud); }

void ATripHud::BeginPlay()
{
	Super::BeginPlay();
	UGameViewportClient* View = GetWorld()->GetGameViewport();
	if (!View) return;
	// The game's screen already scales with the window, like in a round. Scaling here too would make everything a quarter as big at half the size.
	Holder = SNew(SBox).Visibility(EVisibility::HitTestInvisible)[SNew(STripHud, this)];
	View->AddViewportWidgetContent(Holder.ToSharedRef(), 5);
}

void ATripHud::EndPlay(const EEndPlayReason::Type Reason)
{
	if (UGameViewportClient* View = GetWorld()->GetGameViewport(); View && Holder) View->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset();
	Super::EndPlay(Reason);
}
