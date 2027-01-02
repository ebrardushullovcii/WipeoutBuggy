#include "RaceScreens.h"
#include "PhoneScreen.h"
#include "Misc/CoreDelegates.h"
#include "FrameCost.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "SceneView.h"
#include "Challenges.h"
#include "GameData.h"
#include "MapActors.h"
#include "Fingers.h"
#include "TouchControls.h"
#include "MenuScreens.h"
#include "PhoneHeat.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceFlight.h"
#include "RaceNet.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "ShaderPrep.h"
#include "PhoneHeat.h"
#include "WorldOff.h"
#include "Engine/World.h"

using namespace Sign;

namespace
{
	const TCHAR* Ends[] = { TEXT(""), TEXT("st"), TEXT("nd"), TEXT("rd"), TEXT("th"), TEXT("th"), TEXT("th"), TEXT("th"), TEXT("th") };
	const TCHAR* Places[] = { TEXT(""), TEXT("FIRST PLACE!"), TEXT("SECOND PLACE"), TEXT("THIRD PLACE"), TEXT("FOURTH PLACE"), TEXT("FIFTH PLACE"), TEXT("SIXTH PLACE"), TEXT("SEVENTH PLACE"), TEXT("EIGHTH PLACE") };
	const TCHAR* ItemPicture(ERaceItem I) { static const TCHAR* N[] = { TEXT(""), TEXT("water-balloon"), TEXT("banana-board"), TEXT("mini-wave"), TEXT("seagull-thief") }; return N[(int32)I]; }
	FString Face(const ARaceDirector& Race, const FRacer& X) { return X.Slot >= 0 && !X.bPlayer ? FChallenges::Icon(X.Row.Name, true) : X.bPlayer ? FChallenges::Icon(Race.GetDriver(), true) : TEXT("rival-") + X.Row.Name.ToString().ToLower(); }
	const FLinearColor RoadSand = Hex(0xD9BF8B);
	const FLinearColor CornGreen = Hex(0x7FB04A);
	/** Seconds after the finish. By then the sign hangs still, and nobody is still holding boost from the race. */
	constexpr float ResultTakesKeys = 2.3f;
}

FString SRaceScreens::FaceOf(const ARaceDirector& Of, const FRacer& X) { return Face(Of, X); }

void SRaceScreens::Construct(const FArguments&, ARaceController* InOwner)
{
	Owner = InOwner;
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
}

bool SRaceScreens::IsModal() const { return Owner.IsValid() && (Owner->IsStopped() || (Race && Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > ResultTakesKeys)); }

void SRaceScreens::Tick(const FGeometry& Geo, const double Time, const float InDt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SRaceScreens_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud) return;
	Now = Time; Dt = FMath::Min(InDt, .1f);
	FrameTime = FMath::Lerp(FrameTime, InDt, .05f);
	Settings.Tick(Time);
	Race = Owner.IsValid() ? Owner->GetRace() : nullptr;
	Me = Race ? Race->GetPlayer() : nullptr;
	W = Geo.GetLocalSize().X; H = Geo.GetLocalSize().Y;
	if (Me) ShownBoost = FMath::FInterpTo(ShownBoost, Me->State().Boost, Dt, 12.f);
	if (Me && Race->GetTrack()) Watch();
	if (Owner.IsValid() && FWorldOff::Enabled())
	{
		FWorldOff::Update(Owner->GetWorld());
		const bool bDone = Race && Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > ResultTakesKeys;
		if (!FWorldOff::Is() || (bDone && Race->GetDoneAge() < 4.f) || Settings.IsOpen()) FWorldOff::Busy(.3);
	}
}

void SRaceScreens::Watch()
{
	using ESign = FCalmScreen;
	const float Clock = Race->GetClock(), Length = FMath::Max(Race->GetTrack()->Length, 1.f), Left = Length - Me->Spot.S;
	Signs.Want(ESign::Health, Race->GetHurtAge() < .3f || Me->Health < Me->MostHealth * .5f);
	Signs.Want(ESign::Place, Race->GetPlaceAge() < .35f);
	const float Boost = Me->State().Boost;
	Signs.Want(ESign::Boost, Boost < BoostWas - .0001f || (Boost > .99f && BoostWas <= .99f));
	BoostWas = Boost;
	// The course: before the start, after every quarter, and on the last stretch
	Signs.Watch(ESign::Course, FMath::Clamp(FMath::FloorToInt(Me->Spot.S / Length * 4.f), 0, 3));
	Signs.Want(ESign::Course, Clock < 0.f || Left < 300.f || Race->IsWrongWay());
	Signs.Want(ESign::Points, Race->GetScoreAge() < .3f);
	Signs.Want(ESign::Item, Me->Item != ERaceItem::None);
	Signs.Step(Owner.Get(), Dt, !IsModal());

	// Once, in the first race: somebody is close behind, and there's a key to see them. After 25 seconds also with nobody there.
	if (IsModal() || Race->GetPhase() != ERacePhase::Race) return;
	if (BehindFor < 0.f)
	{
		const bool bClose = Race->GetRacers().ContainsByPredicate([this](const FRacer& X) { const float Gap = Me->Spot.S - X.Spot.S; return !X.bPlayer && Gap > 3.f && Gap < 25.f; });
		if ((Clock > 8.f && bClose) || Clock > 25.f) if (!Me->bFinished && Left > 200.f && !FGameSettings::Get().WasTold(BehindHint)) { BehindFor = 0.f; BehindHeld = 0.f; }
		return;
	}
	BehindFor += Dt;
	if (Me->Car->View.IsBehind()) BehindHeld += Dt;
	if (BehindFor > 9.f || BehindHeld > 1.f || Me->bFinished) { BehindFor = -1.f; FGameSettings::Get().Tell(BehindHint); }
}

int32 SRaceScreens::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SRaceScreens_OnPaint);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud) return Layer;
	if (!Race || !Me || !Race->GetTrack()) return Layer;
	FPainter P(Out, Geo, Layer, Owner.IsValid() && Owner->UsingGamepad());
	Spots.Begin();
	if (Race->GetWipe() > 0.f)
	{
		// A wave washes over the screen while the car is put back.
		const float K = Race->GetWipe(), Top = H * (1.f - K) - 60.f;
		P.Fill({ 0, Top + 40 }, { W, H + 200 }, Water);
		for (int32 i = 0; i < 26; ++i) P.Circle({ i * W / 25.f, Top + 50.f + 14.f * FMath::Sin(i * 1.9f + (float)Now * 9.f) }, 52, i % 2 ? WaterLight : Foam);
	}
	const bool bFlight = !Settings.IsOpen() && ARaceFlight::Paint(P, Race->GetWorld(), W, H);
	if (Race->GetPhase() != ERacePhase::Done)
	{
		if (!bFlight && !Settings.IsOpen())
		{
			SpeedLines(P);
			NameTags(P);
			// The player's own HUD size, as in RoundScreens.
			SRaceScreens* Self = const_cast<SRaceScreens*>(this);
			const float Full = W, FullH = H, K = Fingers::Used() ? 1.f : FMath::Min(FGameSettings::Live.Hud, FMath::Max(1.f, W * .5f / 779.f));
			Self->W = Full / K; Self->H = FullH / K;
			FPainter Q = P.Group({ 0, 0 }, { W, H }, K, 0.f, { 0, 0 });
			Q.Thin = K;
			if (FCalmScreen::IsOn()) RacingCalm(Q); else Racing(Q);
			ClubHud(Q);
			Self->W = Full; Self->H = FullH;
			P.Layer = Q.Layer;
		}
	}
	else if (Race->GetDoneAge() > 1.2f && FRaceNet::Now() && !Fingers::Used()) ResultTogether(P);
	else if (Race->GetDoneAge() > 1.2f && !Fingers::Used()) Result(P);
	if (FShaderPrep::HoldsRace())
	{
		// Behind this the graphics card gets ready for the race.
		P.Fill({ 0, 0 }, { W, H }, Water);
		P.Text(TEXT("The race is about to start"), { W * .5f, H * .5f - 80 }, EFont::Sign, 84, Mustard, EAlign::Center, 9, 7);
		FShaderPrep::Paint(P, { W * .5f, H * .5f + 80 });
	}
	if (FGameSettings::Live.bFrames && !IsModal())
		P.Text(FPhoneScreen::Counter(FrameTime), { W * .5f, H - 34 }, EFont::Black, 22, Cream, EAlign::Center, 3.f);
	const bool bResult = Race->GetPhase() == ERacePhase::Done && Race->GetDoneAge() > 1.2f, bStopped = Owner.IsValid() && Owner->IsStopped();
	Sheet = FPhoneSheet();
	if (Fingers::Used() && (Settings.IsOpen() || bStopped || bResult))
	{
		int32 VX = 0, VY = 0; if (Owner.IsValid()) Owner->GetViewportSize(VX, VY);
		if (Settings.IsOpen())
		{
			Settings.PaintPhone(P, { W, H }, VY / 1080.f, Sheet, Dt);
			Spots.End();
			return P.Layer + 1;
		}
		Sheet = FPhoneSheet({ W, H }, VY / 1080.f, bStopped || ClubSheet ? 820.f : 1000.f, 1400.f);
		SRaceScreens* Self = const_cast<SRaceScreens*>(this);
		const FVector2f Full(W, H);
		FPainter Q = Sheet.Painter(P);
		Self->W = Sheet.Size.X; Self->H = Sheet.Size.Y;
		if (bStopped) Pause(Q); else if (FRaceNet::Now()) ResultTogether(Q); else Result(Q);
		Self->W = Full.X; Self->H = Full.Y;
		FPhoneSheet::Done();
		Spots.End();
		return Q.Layer + 1;
	}
	if (Settings.IsOpen()) Settings.Paint(P, W, H, Dt);
	else if (Owner.IsValid() && Owner->IsStopped()) Pause(P);
	Spots.End();
	if (IsModal() && !Settings.IsOpen()) Spots.DrawDuck(P, Dt, FGameSettings::Live.bCalm ? 0.0 : Now);
	if (const UProfile* Mine = UProfile::Get(Race); Mine && Mine->HasUnwrittenProgress())
	{
		const FString Line = TEXT("Can't save. Check free space and folder permissions. The game will retry.");
		const float Wide = Measure(Line, Font(EFont::Bold, 27)).X + 44.f;
		P.Plate(EPlate::Red, { (W - Wide) * .5f, H - 74.f }, { Wide, 60.f });
		P.Text(Line, { W * .5f, H - 62.f }, EFont::Bold, 27, Cream, EAlign::Center);
	}
	return P.Layer;
}

// ================================================================ racing

void SRaceScreens::SpeedLines(const FPainter& P) const
{
	const float Show = Me && Me->Car ? FRaceFeel::LinesNow(*Me->Car) : 0.f;
	if (Show < .02f || Race->GetPhase() != ERacePhase::Race) return;
	// They run out from where the road goes. The middle of the picture stays free: they begin past two thirds of the way to the edge.
	const FVector2f Mid(W * .5f, H * .42f);
	const float Clock = float(FMath::Fmod(Now, 600.0)); // the engine's own clock is so big that a float only holds whole seconds of it
	for (int32 i = 0; i < 44; ++i)
	{
		const float Seed = FMath::Frac(FMath::Sin(i * 12.9898f) * 43758.547f), Beat = Clock * (1.7f + Seed) + Seed * 7.f, T = FMath::Frac(Beat);
		// Every time it comes back it takes another direction.
		const float Angle = (i + FMath::Frac(FMath::Sin((i + FMath::FloorToFloat(Beat) * 44.f) * 78.233f) * 9631.7f)) * 2.f * PI / 44.f;
		const FVector2f Way(FMath::Cos(Angle), FMath::Sin(Angle));
		const float Edge = FMath::Min(Way.X != 0.f ? (Way.X > 0 ? W - Mid.X : Mid.X) / FMath::Abs(Way.X) : 1e9f, Way.Y != 0.f ? (Way.Y > 0 ? H - Mid.Y : Mid.Y) / FMath::Abs(Way.Y) : 1e9f);
		const float From = Edge * FMath::Lerp(.62f, 1.f, T), To = From + Edge * FMath::Lerp(.08f, .34f, T);
		// Pointed at the end they come from, and paler above the horizon: thin white lines in the sky look like rain.
		FLinearColor C = Cream; C.A = FMath::Min(Show * .4f, .6f) * FMath::Sin(T * PI) * FMath::Lerp(1.f, .4f, FMath::SmoothStep(-.1f, .6f, -Way.Y));
		if (C.A <= .01f) continue;
		const FVector2f A = Mid + Way * From, B = Mid + Way * To, Side = FVector2f(-Way.Y, Way.X) * (1.5f + 5.f * T * (.4f + Seed));
		P.Shape({ A, B + Side, B + Way * Side.Size(), B - Side }, C);
	}
}

void SRaceScreens::Racing(const FPainter& P) const
{
	PlaceSign(P);
	TrackSign(P);
	Points(P);
	CarCorner(P);
	Item(P);
	Edges(P);
	Count(P);
	Call(P);
	DriverNote(P, 390.f, false);
	Behind(P);
	WrongWay(P);
}

void SRaceScreens::RacingCalm(const FPainter& P) const
{
	using ESign = FCalmScreen;
	const bool bTouch = Fingers::Drive();
	const FMargin Safe = Fingers::Safe();
	int32 Vx = 0, Vy = 0;
	if (Owner.IsValid()) Owner->GetViewportSize(Vx, Vy);
	const float K = bTouch ? STouchControls::SignSize : FCalmScreen::Size, Unit = H / FMath::Max(Vy, 1);
	// As in SRoundScreens::DriveCalm: the whole sheet shrinks into the corner a sign belongs to.
	const auto On = [&](FVector2f Corner, float Down, float Alpha, TFunctionRef<void(const FPainter&)> Paint, float By)
	{
		if (Alpha < .01f) return;
		const FVector2f In((Corner.X == 0.f ? Safe.Left : Corner.X == 1.f ? -Safe.Right * .65f : 0.f) * Unit, (Corner.Y == 1.f ? -Safe.Bottom * .5f : Corner == FVector2f(1.f, 0.f) && bTouch ? 118.f * STouchControls::ButtonSize : 0.f) * (Corner.Y == 1.f ? Unit : 1.f));
		FPainter Q = P.Group(FVector2f(0.f, Down * By) + In, { W, H }, By, 0.f, Corner).Faded(Alpha);
		Q.Thin = P.Thin * By;
		Paint(Q);
		P.Layer = Q.Layer;
	};
	if (bTouch)
	{
		// The places are the same as in a round, see RoundPhone.cpp.
		const auto Put = [&](FVector2f From, FVector2f To, float By, float Alpha, TFunctionRef<void(const FPainter&)> Paint)
		{
			FPainter Q = P.Group(To - From * By, { W, H }, By, 0.f, { 0.f, 0.f }).Faded(Alpha);
			Q.Thin = P.Thin * By;
			Paint(Q);
			P.Layer = Q.Layer;
		};
		const float Left = FMath::Max(Safe.Left * Unit, 24.f), Top = FMath::Max(Safe.Top * Unit, 10.f), Right = W - FMath::Max(Safe.Right * Unit, 24.f);
		Put({ 30.f, 28.f }, { Left, Top }, .62f, 1.f, [this](const FPainter& Q) { PlaceSign(Q); });
		Put({ 26.f, H - 234.f }, { Left + 222.f, Top + 6.f }, .5f, 1.f, [this](const FPainter& Q) { LifeRing(Q); });
		if (MapSpot != MapNowhere) { const FMapSign M = MapSign(); constexpr float By = .7f; Put(M.At, { Right - 296.f - M.Size.X * By, Top + 2.f }, By, .7f, [this](const FPainter& Q) { TrackSign(Q); }); }
		if (bPhoneMore)
		{
			// Style points beside the life, the last two things that happened under both, and what you just did in the sky.
			const FString N = FString::FromInt(Race->GetScore());
			const FVector2f A(Left + 352.f, Top + 14.f);
			const float Nw = Measure(N, Font(EFont::Black, 42)).X;
			P.Piece(TEXT("garage-bolt"), A, { 50.f, 46.f });
			P.Text(N, A + FVector2f(58.f, -4.f), EFont::Black, 42, Cream, EAlign::Left, 5);
			P.Text(FString::Printf(TEXT("/%d"), Race->StyleMost()), A + FVector2f(62.f + Nw, 11.f), EFont::ExtraBold, 27, Cream, EAlign::Left, 4);
			P.Text(TEXT("Style"), A + FVector2f(2.f, 46.f), EFont::ExtraBold, 27, Cream, EAlign::Left, 4);
			float Y = Top + 130.f; int32 Shown = 0;
			for (const FRaceFeed& F : Race->GetFeed())
			{
				if (++Shown > 2) break;
				const float Tw = Measure(F.Text, Font(EFont::ExtraBold, 27)).X, Vw = F.Worth.IsEmpty() ? 0.f : Measure(F.Worth, Font(EFont::Black, 29)).X + 12.f;
				const FPainter Q = P.Faded(FMath::Clamp(FMath::Min(F.Age * 8.f, (3.5f - F.Age) * 4.f), 0.f, 1.f));
				Q.Fill({ Left, Y }, { Tw + Vw + 32.f, 46.f }, Navy.CopyWithNewOpacity(.85f), 12);
				Q.Text(F.Text, { Left + 16.f, Y + 6.f }, EFont::ExtraBold, 27);
				if (Vw) Q.Text(F.Worth, { Left + 28.f + Tw, Y + 4.f }, EFont::Black, 29, Mustard);
				P.Layer = Q.Layer;
				Y += 52.f;
			}
			FString Call = Race->GetCall().ToUpper();
			if (!Race->IsWrongWay()) PhoneCall(P, { W * .5f, Top + 92.f }, FMath::Min(780.f, W * .38f), Call, Race->GetCallSub(), Race->GetCallAge(), Race->GetCallStay(), FGameSettings::Live.bCalm);
		}
		Put({ W * .5f, 0.f }, { W * .5f, 40.f }, .8f, 1.f, [this](const FPainter& Q) { WrongWay(Q); });
		Edges(P);
		DriverNote(P, Top + 110.f, true);
		Count(P);
		return;
	}
	const FVector2f TopLeft(0.f, 0.f), TopRight(1.f, 0.f), LowLeft(0.f, 1.f), LowRight(1.f, 1.f);
	On(TopLeft, 0.f, Signs.Shown(ESign::Place), [this](const FPainter& Q) { PlaceSign(Q); }, K * .85f);
	// Top right, one under the other: points, course, and the last two things that happened
	const float PointsIn = Signs.Room(ESign::Points), CourseIn = MapSpot == MapNowhere ? 0.f : Signs.Room(ESign::Course), CourseSeen = MapSpot == MapNowhere ? 0.f : Signs.Shown(ESign::Course), CourseDown = 128.f * (PointsIn - 1.f);
	On(TopRight, 0.f, Signs.Shown(ESign::Points), [this](const FPainter& Q) { Points(Q); }, K);
	if (MapSpot == MapMiddle) On({ .5f, 0.f }, 0.f, CourseSeen, [this](const FPainter& Q) { TrackSign(Q); }, K);
	else On(TopRight, CourseDown, CourseSeen, [this](const FPainter& Q) { TrackSign(Q); }, K);
	const float FeedTop = 28.f + 128.f * PointsIn + (MapSpot == MapRight ? (MapSign().Size.Y + 16.f) * CourseIn : 0.f);
	On(TopRight, 0.f, 1.f, [this, FeedTop](const FPainter& Q) { Feed(Q, W - 30.f, FeedTop, false, 2); }, K);

	On(LowLeft, 0.f, Signs.Shown(ESign::Health), [this](const FPainter& Q) { LifeRing(Q); }, K);
	if (!bTouch) On(LowLeft, 0.f, Signs.Shown(ESign::Boost), [this](const FPainter& Q) { BoostBoard(Q); }, K);
	On(LowLeft, 0.f, 1.f, [this](const FPainter& Q) { Call(Q); }, K);
	On({ .5f, 0.f }, 60.f, 1.f, [this](const FPainter& Q) { WrongWay(Q); }, K);
	if (!bTouch) On(LowRight, 0.f, Signs.Shown(ESign::Item), [this](const FPainter& Q) { Item(Q); }, K * .9f);
	Edges(P);
	DriverNote(P, FeedTop, false);
	Behind(P);
	Count(P);
}

void SRaceScreens::Behind(const FPainter& P) const
{
	if (BehindFor < 0.f || Fingers::Used()) return;
	const FKeyName K = FGameSettings::Get().Hint(EAct::Behind);
	const TCHAR* const What = TEXT("Hold to look behind");
	constexpr float Px = 34.f;
	const float Kw = FPainter::KeyWidth(K, P.bPad), Wide = Kw + Measure(What, Font(EFont::Bold, Px)).X + 74.f;
	// At the top: at the bottom are the car, whoever is behind it, and the arrows that warn of them.
	const FVector2f A((W - Wide) * .5f, FCalmScreen::IsOn() && MapSpot != MapMiddle ? 40.f : 300.f);
	const FPainter Q = P.Faded(FMath::Clamp(FMath::Min(BehindFor, 9.f - BehindFor) * 4.f, 0.f, 1.f));
	Q.Plate(EPlate::Teal, A, { Wide, 78 });
	Q.Key(K, A + FVector2f(28, 18));
	Q.Text(What, A + FVector2f(46 + Kw, 16), EFont::Bold, Px);
	P.Layer = Q.Layer;
}

void SRaceScreens::DriverNote(const FPainter& P, float Y, bool bTouch) const
{
	if (!Race || Race->GetDriver() != "Kevin" || Race->GetRacePick().IsNone() || !FRaceBonuses::bDrivers) return;
	const float Age = Race->GetClock() + 3.f;
	constexpr float Lasts = 4.f;
	if (Age < 0.f || Age >= Lasts) return;
	const FString Text = TEXT("Today: ") + FRaceBonuses::DriverText(Race->GetRacePick());
	const float In = EaseOut(Age / .25f), Out = FMath::Clamp((Lasts - Age) / .25f, 0.f, 1.f), Slide = (1.f - In * Out) * 640.f;
	const float Px = bTouch ? 30.f : 28.f, FaceSz = bTouch ? 54.f : 72.f, High = bTouch ? 66.f : 88.f;
	const float TW = Measure(Text, Font(EFont::Bold, Px)).X, Most = 600.f, Fit = FMath::Min(1.f, (Most - FaceSz - 70.f) / FMath::Max(TW, 1.f)), Wide = FaceSz + 70.f + TW * Fit;
	const FVector2f At = bTouch ? FVector2f((W - Wide) * .5f, Y - Slide * .6f) : FVector2f(W - 30.f - Wide + Slide, Y);
	P.Plate(EPlate::Navy, At, { Wide, High });
	P.Image(FChallenges::Icon("Kevin", true), At + FVector2f(22, (High - FaceSz) * .5f), { FaceSz, FaceSz });
	P.Text(Text, At + FVector2f(FaceSz + 42, (High - Px * 1.25f) * .5f), EFont::Bold, Px * Fit, Cream);
}

void SRaceScreens::Call(const FPainter& P) const
{
	const float T = Race->GetCallAge(), Stay = Race->GetCallStay();
	if (T < Stay && !Race->GetCall().IsEmpty())
	{
		float An = 0.f; const float Sc = FGameSettings::Live.bCalm ? 1.f : Slam(T / .32f, An);
		const FPainter C = P.Group({ 34, H - 282 - 118 }, { 900, 118 }, Sc, An - 4.f, { 0, 1 }).Faded(FMath::Clamp((Stay - T) * 5.f, 0.f, 1.f));
		C.Text(Race->GetCall(), { 0, -8 }, EFont::Sign, 68, Mustard, EAlign::Left, 7, 6);
		if (T > .18f) C.Text(Race->GetCallSub(), { 8, 74 }, EFont::Black, 40, Cream, EAlign::Left, 5);
		P.Layer = C.Layer;
	}
}

void SRaceScreens::WrongWay(const FPainter& P) const
{
	if (Race->IsWrongWay())
	{
		const FVector2f At(W * .5f - 230, 330);
		P.Plate(EPlate::Red, At, { 460, 110 });
		P.Text(TEXT("WRONG WAY!"), At + FVector2f(230, 26), EFont::Sign, 50, Cream, EAlign::Center);
	}
}

void SRaceScreens::PlaceSign(const FPainter& P0) const
{
	if (Race->GetRacers().Num() < 2) return; // first of one is no news, there the clock hangs instead
	const bool bFirst = Me->Place == 1;
	float An = 0.f; const float Sc = FGameSettings::Live.bCalm ? 1.f : Race->GetPlaceAge() < .35f ? FMath::Lerp(1.f, Slam(Race->GetPlaceAge() / .35f, An), .25f) : 1.f;
	const FPainter P = P0.Group({ 30, 28 }, { 330, 226 }, Sc, 0.f);
	const FLinearColor C = bFirst ? Ink : Cream;
	const bool bFew = FCalmScreen::IsOn();
	P.Plate(bFirst ? EPlate::Mustard : EPlate::Red, { 0, 0 }, { 330.f, bFew ? 184.f : 226.f });
	if (!bFew) for (int32 y = 0; y < 2; ++y) for (int32 x = 0; x < 18; ++x) P.Fill({ 12.f + x * 17, 180.f + y * 17 }, { 17, 17 }, (x + y) % 2 ? Cream : Ink);
	P.Text(FString::FromInt(Me->Place), { 30, -18 }, EFont::Sign, 164, C);
	const float Nx = bFirst ? 140 : 164;
	P.Text(Ends[FMath::Clamp(Me->Place, 0, 8)], { Nx, 22 }, EFont::Sign, 50, C);
	P.Text(FString::Printf(TEXT("of %d"), Race->GetRacers().Num()), { Nx, 100 }, EFont::ExtraBold, 40, C);
	P0.Layer = P.Layer;
}

SRaceScreens::FMapSign SRaceScreens::MapSign() const
{
	const float K = FMath::Clamp(MapSize, .5f, 1.f), Side = 36 * K + 10 * (1 - K);
	FMapSign M;
	M.Px = Fingers::Drive() ? 40.f : FMath::Max(32 * K, 26.f); // a phone shows the whole sign smaller, and this has to stay readable
	M.Face = FMath::Max(24 * K, 19.f);
	M.Rival = FMath::Max(14 * K, 12.f);
	M.Part = FMath::Max(K, .75f);
	M.RoomAt = FVector2f(Side, 42 + 20 * (1 - K));
	M.Room = FVector2f(640 * K - 2 * Side, 154 * K);
	M.TextAt = M.RoomAt.Y + M.Room.Y + M.Face + 6.f;
	M.Size = FVector2f(640 * K, M.TextAt + M.Px * 1.2f + 12);
	M.At = MapSpot == MapMiddle ? FVector2f(W * .5f - M.Size.X * .5f, 26) : FVector2f(W - 30 - M.Size.X, 28 + 112 + 16); // right below the style points
	return M;
}

FVector2f SRaceScreens::OnMap(float S) const
{
	// Any course is fitted into the sign, north up.
	const ARaceTrack& T = *Race->GetTrack();
	if (!MapBox.bIsValid) for (int32 i = 0; i <= 200; ++i) MapBox += FVector2f(FVector2D(T.At(T.Length * i / 200.f)));
	const FMapSign M = MapSign();
	const FVector2f Size = MapBox.GetSize();
	const float K = FMath::Min(M.Room.X / FMath::Max(Size.X, 1.f), M.Room.Y / FMath::Max(Size.Y, 1.f));
	return M.RoomAt + (M.Room - Size * K) * .5f + (FVector2f(FVector2D(T.At(FMath::Clamp(S, 0.f, T.Length)))) - MapBox.Min) * K;
}

void SRaceScreens::Head(const FPainter& P, const FRacer& X, FVector2f C, float R, const FLinearColor& Ring, float Line) const
{
	P.Circle(C, R + Line, Ring);
	if (X.bPlayer) P.Circle(C, R, Mustard);
	const float K = X.bPlayer ? R * .96f : R;
	P.Image(Face(*Race, X), C - FVector2f(K, K), { K * 2, K * 2 });
}

void SRaceScreens::TrackSign(const FPainter& P0) const
{
	if (MapSpot == MapNowhere) return;
	const ARaceTrack& T = *Race->GetTrack();
	const FMapSign M = MapSign();
	const float K = M.Part, Thick = K * P0.Geo.Scale; // lines are as many real pixels wide as you say, on small screens too
	const FPainter P = P0.Group(M.At, M.Size);
	P.Plate(EPlate::Navy, { 0, 0 }, M.Size);
	if (RoadSize != MapSize) { RoadSize = MapSize; Road.Reset(); }
	if (Road.IsEmpty()) for (int32 i = 0; i <= 120; ++i) Road.Add(OnMap(T.Length * i / 120.f));
	for (int32 c = 0; c < T.Cuts.Num(); ++c)
	{
		const FVector2f A = OnMap(T.Cuts[c].Start), B = OnMap(T.Cuts[c].End);
		for (int32 i = 1; i < 6; ++i)
		{
			// Small and green where corn still stands, so a flat lane shows.
			const bool bStands = Race->CornStands(T.At(T.Cuts[c].Length * i / 6.f, 0.f, c));
			P.Circle(FMath::Lerp(A, B, i / 6.f), (bStands ? 2.4f : Race->HasCorn() ? 4.6f : 3.2f) * K, bStands ? CornGreen : Mustard);
		}
	}
	// Every lap starts with an empty road.
	const int32 Lap = T.LapAt(Me->Spot.S), Begun = Lap > 1 ? FMath::Clamp(FMath::FloorToInt((T.LapFrom + (Lap - 1) * T.Lap) / T.Length * 120), 0, 119) : 0;
	const int32 Done = FMath::Clamp(FMath::CeilToInt(Me->Spot.S / T.Length * 120), Begun + 1, 120);
	P.Line(Road, Ink, 20 * Thick); P.Line(Road, RoadSand, 12 * Thick);
	P.Line(TConstArrayView<FVector2f>(Road.GetData() + Begun, Done - Begun + 1), Mustard, 12 * Thick);
	for (int32 i = 0; i < T.Bridges.Num(); ++i)
	{
		if (!Race->BridgeUp(i)) continue;
		const FVector2f C = OnMap(T.Bridges[i]);
		P.Group(C - FVector2f(12, 12), { 24, 24 }, K, 45.f).Fill({ 0, 0 }, { 24, 24 }, Ink);
		P.Layer += 1;
		P.Group(C - FVector2f(8, 8), { 16, 16 }, K, 45.f).Fill({ 0, 0 }, { 16, 16 }, Red);
		P.Layer += 1;
	}
	const FVector2f F = OnMap(FMath::Min(Race->LineFor(*Me), T.Length));
	P.Fill(F + FVector2f(-3, -44) * K, FVector2f(7, 48) * K, Ink);
	P.Outlined(F + FVector2f(0, -44) * K, FVector2f(33, 24) * K, Cream, 0, 3);
	for (int32 y = 0; y < 3; ++y) for (int32 x = 0; x < 3; ++x) if ((x + y) % 2 == 0) P.Fill(F + FVector2f(x * 11, -44 + y * 8) * K, FVector2f(11, 8) * K, Ink);
	TArray<int32> Order = Race->GetOrder();
	for (int32 i = Order.Num() - 1; i >= 0; --i) if (const FRacer& X = Race->GetRacers()[Order[i]]; !X.bPlayer) Head(P, X, OnMap(X.Spot.S), M.Rival, Ink, 3 * K);
	const FVector2f C = OnMap(Me->Spot.S);
	P.Group(C - FVector2f(9, M.Face + 9 + 16 * K), { 18, 18 }, K, 45.f).Outlined({ 0, 0 }, { 18, 18 }, Mustard, 2, 4);
	P.Layer += 2;
	Head(P, *Me, C, M.Face, Ink, 4 * K);
	const float Left = FMath::Max(FMath::Min(Race->LineFor(*Me), T.Length) - Me->Spot.S, 0.f);
	P.Text(Left < 140.f ? FString::Printf(TEXT("%d m!"), FMath::CeilToInt(Left)) : FString::Printf(TEXT("%.1f km"), Left / 1000.f) + (Fingers::Drive() && T.Laps() > 1 ? TEXT("") : TEXT(" to go")), { 26 * K, M.TextAt }, EFont::Black, M.Px, Left < 140.f ? Mustard : Cream);
	if (T.Laps() > 1) P.Text(Fingers::Drive() ? FString::Printf(TEXT("Lap %d/%d"), Lap, T.Laps()) : FString::Printf(TEXT("Lap %d of %d"), Lap, T.Laps()), { M.Size.X - 26 * K, M.TextAt }, EFont::Black, M.Px, Cream, EAlign::Right);
	P0.Layer = P.Layer;
}

void SRaceScreens::Points(const FPainter& P) const
{
	const float Bump = FGameSettings::Live.bCalm ? 1.f : Race->GetScoreAge() < .26f ? 1.f + .35f * FMath::Sin(Race->GetScoreAge() / .26f * PI) : 1.f;
	const FString N = FString::FromInt(Race->GetScore()), Of = FString::Printf(TEXT("of %d"), Race->StyleMost());
	const float Nw = Measure(N, Font(EFont::Black, 56)).X, Ow = Measure(Of, Font(EFont::ExtraBold, 28)).X, Lw = Measure(TEXT("STYLE POINTS"), Font(EFont::ExtraBold, 24)).X;
	const float Wd = 18 + 74 + 12 + FMath::Max(Nw + Ow + 12, Lw) + 28;
	const FVector2f At(W - 30 - Wd, 28);
	P.Plate(EPlate::Navy, At, { Wd, 112 });
	P.Piece(TEXT("garage-bolt"), At + FVector2f(18 + 37, 56) - FVector2f(37, 34) * Bump, FVector2f(74, 68) * Bump);
	P.Text(TEXT("STYLE POINTS"), At + FVector2f(104, 14), EFont::ExtraBold, 24);
	P.Text(N, At + FVector2f(104, 36), EFont::Black, 56);
	P.Text(Of, At + FVector2f(104 + Nw + 12, 63), EFont::ExtraBold, 28);
	if (FCalmScreen::IsOn()) return;
	// News hangs under the points. With the map there, it hangs beside both and drops in from above.
	const bool bBeside = MapSpot == MapRight;
	Feed(P, bBeside ? FMath::Min(MapSign().At.X, At.X) - 16 : W - 30, bBeside ? 28 : 28 + 112 + 24, bBeside, 3);
}

void SRaceScreens::Feed(const FPainter& P, float Right, float Top, bool bBeside, int32 Most) const
{
	float Y = Top;
	for (const FRaceFeed& F : Race->GetFeed())
	{
		if (--Most < 0) break;
		const float Tw = Measure(F.Text, Font(EFont::ExtraBold, 28)).X, Vw = F.Worth.IsEmpty() ? 0.f : Measure(F.Worth, Font(EFont::Black, 32)).X + 14;
		const float Pw = Tw + Vw + 40, In = 1.f - EaseOut(F.Age / .3f);
		const FPainter Q = P.Faded(FMath::Clamp((3.5f - F.Age) * 4.f, 0.f, 1.f));
		const FVector2f A(Right - Pw + (bBeside ? 0.f : In * 420.f), Y - (bBeside ? In * 160.f : 0.f));
		Q.Plate(EPlate::Navy, A, { Pw, 58 });
		Q.Text(F.Text, A + FVector2f(20, 11), EFont::ExtraBold, 28);
		if (Vw) Q.Text(F.Worth, A + FVector2f(20 + Tw + 14, 8), EFont::Black, 32, Mustard);
		P.Layer = Q.Layer;
		Y += 70;
	}
}

void SRaceScreens::CarCorner(const FPainter& P) const { LifeRing(P); BoostBoard(P); }

void SRaceScreens::LifeRing(const FPainter& P) const
{
	const float Hp = FMath::Max(Me->Health, 0.f) / FMath::Max(Me->MostHealth, 1.f) * 100.f;
	const bool bLow = Hp <= 30.f;
	const float Jolt = FGameSettings::Live.bCalm ? 0.f : Race->GetHurtAge() < .3f ? FMath::Sin(Now * 90.0) * 6.f : bLow ? FMath::Sin(Now * 24.0) * 2.f : 0.f;
	const FVector2f Ring(26 + Jolt, H - 26 - 208);
	P.Piece(FString::Printf(TEXT("life-ring-%d"), FMath::Clamp(FMath::CeilToInt(Hp / 12.5f), 0, 8)), Ring, { 208, 208 });
	if (bLow) P.Circle(Ring + FVector2f(104, 104), 58, DarkRed);
	P.Image(FChallenges::Icon(Race->GetDriver(), true, bLow || Race->GetHurtAge() < .8f), Ring + FVector2f(44, 40), { 121, 121 });
	P.Text(FString::FromInt(FMath::CeilToInt(Hp - .01f)), Ring + FVector2f(104, 156), EFont::Black, 58, Cream, EAlign::Center, 5);
}

void SRaceScreens::BoostBoard(const FPainter& P) const
{
	const FVector2f Stack(248, H - 36 - 74);
	const float Grow = FGameSettings::Live.bCalm ? 1.f : ShownBoost > .99f ? 1.f + .03f * FMath::Sin(Now * 9.0) : 1.f;
	const FPainter B = P.Group(Stack, { 356, 74 }, Grow);
	B.Piece(TEXT("boost-empty"), { 0, 0 }, { 356, 75 });
	if (ShownBoost > .01f)
	{
		// The full board, cut off where the boost ends.
		const FVector2f Whole = PictureSize(TEXT("boost-full"));
		const float K = 356.f / (Whole.X - 104.f), Cut = FMath::Clamp((52.f + (Whole.X - 104.f) * ShownBoost) / Whole.X, 0.f, 1.f);
		static TSharedPtr<FSlateBrush> Part;
		if (!Part) Part = MakeShared<FSlateBrush>(PictureToKeep(TEXT("boost-full")));
		static const FVector2f StartUV = PictureStart(TEXT("boost-full"));
		Part->SetUVRegion(FBox2f(StartUV, FVector2f(FMath::Lerp(StartUV.X, 1.f, Cut), 1.f)));
		FSlateDrawElement::MakeBox(B.Out, ++B.Layer, B.Geo.ToPaintGeometry(FVector2f(Whole.X * K * Cut, Whole.Y * K), FSlateLayoutTransform(FVector2f(-52 * K, -52 * K))), Part.Get(), ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, B.Fade));
	}
	B.Text(TEXT("BOOST"), { 50, 19 }, EFont::Black, 30, Cream, EAlign::Left, 4);
	P.Layer = B.Layer;
}

void SRaceScreens::Item(const FPainter& P) const
{
	const bool bHas = Me->Item != ERaceItem::None;
	const FVector2f At(W - 28 - 252, H - 28 - 286);
	if (!bHas && FCalmScreen::IsOn() && !Signs.IsPeeking() && FCalmScreen::When[FCalmScreen::Item] != FCalmScreen::Always) return; // an empty box says nothing
	const FPainter Q = P.Faded(bHas ? 1.f : .6f);
	Q.Fill(At + FVector2f(-5, 4), { 262, 262 }, Hex(0x0E1B28, .6f), 31);
	Q.Fill(At - FVector2f(5, 5), { 262, 262 }, Ink, 31);
	// Slanted cream stripes, only on the four sides, so the see-through empty box stays dark inside.
	const struct { FVector2f From, Size; } Sides[4] = { { { 4, 4 }, { 244, 14 } }, { { 4, 234 }, { 244, 14 } }, { { 4, 18 }, { 14, 216 } }, { { 234, 18 }, { 14, 216 } } };
	for (const auto& [From, Size] : Sides)
	{
		Q.Fill(At + From, Size, Mustard);
		Q.Out.PushClip(FSlateClippingZone(Q.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At + From))));
		for (int32 i = 0; i < 7; ++i) Q.Line({ At + FVector2f(i * 85.f - 10.f, -10.f), At + FVector2f(i * 85.f - 282.f, 262.f) }, Cream, 30);
		Q.Out.PopClip();
	}
	Q.Fill(At + FVector2f(18, 18), { 216, 216 }, Hex(0x142638));
	for (const FVector2f& C : { FVector2f(9, 9), FVector2f(243, 9), FVector2f(9, 243), FVector2f(243, 243) }) Q.Circle(At + C, 19, Red, 4, Ink);
	P.Layer = Q.Layer;
	if (!bHas) return;
	const float Pop2 = FGameSettings::Live.bCalm ? 1.f : Me->ItemAge < 0.f ? FMath::Max(Pop((Me->ItemAge + .35f) / .3f), .05f) : 1.f + .05f * FMath::Sin(Now * 3.9);
	const float S = 180.f * Pop2;
	P.Image(ItemPicture(Me->Item), At + FVector2f(126 - S * .5f, 122 - S * .5f), { S, S });
	const FString Name = FRaceData::Get().Items[(int32)Me->Item].Title;
	const FKeyName K = FGameSettings::Get().Hint(EAct::RaceItem);
	const float Kw = FPainter::KeyWidth(K, P.bPad), Tw = Measure(Name, Font(EFont::ExtraBold, 28)).X, Wd = Kw + Tw + 12 + 40;
	const FVector2f A(FMath::Min(At.X + 126 - Wd * .5f, W - 28 - Wd), At.Y + 286 - 66);
	P.Plate(EPlate::Navy, A, { Wd, 68 });
	P.Key(K, A + FVector2f(20, 12));
	P.Text(Name, A + FVector2f(32 + Kw, 16), EFont::ExtraBold, 28);
}

void SRaceScreens::Edges(const FPainter& P) const
{
	const FMapSign M = MapSign();
	// Few signs are smaller, and so is the room they need in the corners. What's about to hit goes before who's merely close.
	const bool bFew = FCalmScreen::IsOn(), bMap = MapSpot == MapRight && (!bFew || Signs.Shown(FCalmScreen::Course) > .01f);
	const float K = bFew ? FCalmScreen::Size : 1.f;
	TArray<FRaceWarning> List = Race->GetWarnings();
	EdgeHistory.Begin();
	if (!List.IsEmpty())
	{
		// Use this paint's view, including a cut to the rear camera. Filter before
		// taking the first three so a visible rival doesn't spend a warning slot.
		const ULocalPlayer* Player = Owner->GetLocalPlayer();
		const APlayerCameraManager* Cam = Owner->PlayerCameraManager;
		FSceneViewProjectionData Data;
		if (!Cam || !Player || !Player->ViewportClient || !Player->GetProjectionData(Player->ViewportClient->Viewport, Data)) return;
		const FMatrix Matrix = Data.ComputeViewProjectionMatrix();
		const EdgeGuide::FView Camera{ Matrix, Cam->GetCameraLocation(), Me->Pos, Cam->GetCameraRotation().Yaw };
		List.Reset();
		for (FRaceWarning Warning : Race->GetWarnings())
		{
			const bool bCar = Warning.Racer >= 0, bWave = Warning.Item == ERaceItem::Wave;
			const float Half = bCar ? 210.f : bWave ? 350.f : 55.f;
			const auto Body = EdgeGuide::Body(Warning.At - FVector(0, 0, bCar ? 70 : bWave ? 0 : 55), Half, bCar || bWave ? 240 : 110);
			if (Camera.Arrow(Body, EdgeHistory, { int32(Warning.Item), Warning.Source }, Warning.Angle)) List.Add(Warning);
		}
		if (List.Num() > 3) List.SetNum(3);
	}
	if (bFew)
	{
		List.StableSort([](const FRaceWarning& X, const FRaceWarning& Y) { return X.bRed && !Y.bRed; });
		if (List.Num() > FCalmScreen::Arrows) List.SetNum(FCalmScreen::Arrows);
	}
	TArray<FBox2f> Told; // on a phone: where words stand already
	for (const FRaceWarning& E : List)
	{
		const float Angle = FRotator::ClampAxis(E.Angle);
		const float A = FMath::DegreesToRadians(Angle), Dx = FMath::Sin(A), Dy = -FMath::Cos(A), X0 = W * .5f, Y0 = H * .5f, L = 104 * K, R = W - 104 * K, Tp = 330 * K, B = H - 104 * K;
		float T = 1e9f;
		if (Dx > 0) T = FMath::Min(T, (R - X0) / Dx); if (Dx < 0) T = FMath::Min(T, (L - X0) / Dx); if (Dy > 0) T = FMath::Min(T, (B - Y0) / Dy); if (Dy < 0) T = FMath::Min(T, (Tp - Y0) / Dy);
		float X = X0 + Dx * T, Y = Y0 + Dy * T;
		if (Y > H - 330 && FMath::Abs(X - X0) < 330) X = X0 + (X <= X0 + 1 ? -200 : 330);
		if (Y > H - 330 * K && X >= 590 * K && X < 710 * K) X = 710 * K;
		if (X < 590 * K && Y > H - 470 * K) Y = H - 470 * K;
		if (X > W - 420 * K && Y > H - 440 * K) Y = H - 440 * K;
		if (X > W - 420 * K && Y < 430 * K) Y = 430 * K;
		if (bMap && X > W - (W - M.At.X + 95) * K) Y = FMath::Max(Y, (M.At.Y + M.Size.Y + 95) * K); // never on the map
		if (X < 430 * K && Y < 370 * K) Y = 370 * K;
		if (Angle == 180.f || Angle == 0.f) { X = X0; Y = Angle == 180.f ? H - 80.f * K : Tp; }
		// Straight behind it lies below the car, smaller, and to another place it glides.
		float Size = Angle == 180.f ? .75f : 1.f, Turn = Angle;
		{ const FVector2f Place = EdgeGlide.Move({ int32(E.Item), E.Source }, FVector2f(X, Y), Size, Turn, Now); X = Place.X; Y = Place.Y; }
		// On a phone it's bigger, its words have 11 points, and it keeps off the round corners and every button.
		const bool bTouch = Fingers::Drive();
		const float By = K * Size * (bTouch ? 1.35f : 1.f), TagPx = bTouch ? FMath::Max(26.f, 30.f / FMath::Max(By, .2f)) : 26.f;
		if (bTouch)
		{
			int32 Vx = 0, Vy = 0;
			Owner->GetViewportSize(Vx, Vy);
			const float Unit = H / FMath::Max(Vy, 1);
			const FMargin Safe = Fingers::Safe();
			const float Half = FMath::Max(96.f * By, E.Tag.IsEmpty() ? 0.f : Measure(E.Tag, Font(EFont::Black, TagPx)).X * By * .5f) + 8.f, Tall = 120.f * By;
			X = FMath::Clamp(X, Safe.Left * Unit + Half, W - Safe.Right * Unit - Half);
			Y = FMath::Min(Y, H - Safe.Bottom * Unit - Tall);
			TArray<FBox2f> Thumbs = STouchControls::Covered();
			Thumbs.Append(STouchControls::CoveredByHint());
			for (const FBox2f& Box : Thumbs)
			{
				const FBox2f There(Box.Min * Unit, Box.Max * Unit);
				if (Y + Tall < There.Min.Y || Y - Tall > There.Max.Y || X + Half < There.Min.X || X - Half > There.Max.X) continue;
				X = X > W * .5f ? There.Min.X - Half : There.Max.X + Half; // towards the middle, away from the thumb
			}
		}
		const float Pulse = FGameSettings::Live.bCalm ? 1.f : E.bRed ? 1.f + .07f * FMath::Sin(Now * 14.0) : 1.f;
		const FPainter Q = P.Group({ X, Y }, { 0, 0 }, By);
		const FVector2f C(0, 0);
		Q.Piece(E.bRed ? TEXT("edge-hit") : TEXT("edge-warn"), C - FVector2f(89, 89) * Pulse, FVector2f(178, 178) * Pulse, FLinearColor::White, Turn);
		if (E.Racer >= 0) Q.Image(Face(*Race, Race->GetRacers()[E.Racer]), C - FVector2f(37, 37), { 74, 74 });
		else Q.Image(ItemPicture(E.Item), C - FVector2f(39, 41), { 78, 78 });
		bool bSays = !E.Tag.IsEmpty();
		if (bSays && bTouch)
		{
			// Two right behind you would write over each other. One of them says it, and both show their faces.
			const float Wide = Measure(E.Tag, Font(EFont::Black, TagPx)).X * By * .5f + 6.f, Mid = Y + (Angle > 120 && Angle < 240 ? -100.f : 80.f) * By;
			const FBox2f Here(FVector2f(X - Wide, Mid - 20.f), FVector2f(X + Wide, Mid + 20.f));
			bSays = !Told.ContainsByPredicate([&Here](const FBox2f& Other) { return Other.Intersect(Here); });
			if (bSays) Told.Add(Here);
		}
		if (bSays) Q.Text(E.Tag, C + FVector2f(0, Angle > 120 && Angle < 240 ? -116 - (TagPx - 26.f) * 1.2f : 66), EFont::Black, TagPx, Cream, EAlign::Center, 4);
		P.Layer = Q.Layer;
	}
}

void SRaceScreens::Count(const FPainter& P) const
{
	const float Clock = Race->GetClock();
	const float Back = Owner.IsValid() ? Owner->ResumeLeft() : 0.f;
	if (Back > 0.f)
	{
		float An = 0.f; const float Sc = FGameSettings::Live.bCalm ? 1.f : Slam((1.f - FMath::Frac(Back / .6f)) * 2.f, An);
		const FPainter G = P.Group({ W * .5f - 300, H * .36f }, { 600, 300 }, Sc, An);
		G.Text(FString::FromInt(FMath::CeilToInt(Back / .6f)), { 300, 0 }, EFont::Sign, 230, Mustard, EAlign::Center, 13, 10);
		P.Layer = G.Layer;
	}
	if (Clock >= 1.f || Clock < -3.f || (Clock >= 0.f && Race->GetPhase() != ERacePhase::Race) || Race->GetPlayer()->Spot.S > 60.f) return;
	const int32 N = Clock >= 0.f ? 4 : 3 - FMath::FloorToInt(-Clock - .0001f); // lights that are on: 1, 2, 3, then all green
	const FPainter F = P.Faded(FMath::Clamp((1.f - Clock) * 4.f, 0.f, 1.f));
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2f C(W * .5f + (i - 1) * 138.f, 276 + 56);
		F.Circle(C, 52, Ink); F.Circle(C, 46, i < N ? N == 4 ? Green : Red : NavyLight);
		F.Circle(C, 27, Ink); F.Circle(C, 23, Navy);
	}
	const float Since = FMath::Frac(Clock + 10.f);
	float An = 0.f; const float Sc = FGameSettings::Live.bCalm ? 1.f : Slam(Since / .35f, An);
	const FPainter G = F.Group({ W * .5f - 500, 380 }, { 1000, 330 }, Sc, An);
	G.Text(N == 4 ? TEXT("GO!") : *FString::FromInt(4 - N), { 500, 0 }, EFont::Sign, 270, N == 4 ? Mustard : Cream, EAlign::Center, 18, 12);
	P.Layer = G.Layer;
}

// ================================================================ pause and result

void SRaceScreens::Pause(const FPainter& P) const
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .55f));
	P.Rope(W * .5f - 150, 40); P.Rope(W * .5f + 140, 40);
	P.Plate(EPlate::Navy, { W * .5f - 330, 40 }, { 660, 156 });
	const bool bOnline = FRaceNet::Now() != nullptr;
	P.Text(bOnline ? TEXT("STILL RACING!") : TEXT("TIME OUT!"), { W * .5f, 58 }, EFont::Sign, 52, Mustard, EAlign::Center);
	P.Text(Owner.IsValid() && Owner->LostPad() ? FString(Fingers::Has() ? TEXT("Gamepad lost. Your fingers can drive too.") : TEXT("Gamepad lost. Reconnect or use the keyboard.")) : bOnline ? FString(TEXT("Your friends don't wait for you")) : Race->GetRacers().Num() == 8 ? FString(TEXT("Seven surfers are revving politely")) : Race->GetRacers().Num() < 2 ? FString(TEXT("The bedsheet is waiting too")) : Race->GetRacers().Num() == 2 ? Race->GetRacers()[0].Row.Title + TEXT(" is checking their hair") : FString(TEXT("The surfers are revving politely")), { W * .5f, 134 }, EFont::Bold, 28, Cream, EAlign::Center);
	SRaceScreens* Self = const_cast<SRaceScreens*>(this);
	ARaceController* C = Owner.Get();
	struct FButton { FName Id; const TCHAR* Text; EPlate Kind; TFunction<void()> Act; };
	TArray<FButton> Buttons;
	const bool bAsk = Asking != EAsk::Nothing, bLeave = Asking == EAsk::Leave;
	if (bAsk)
	{
		const FVector2f At(W * .5f - 380, 260);
		P.Plate(EPlate::Navy, At, { 760, 190 });
		P.Text(bLeave ? TEXT("Leave the race?") : TEXT("Restart the race?"), At + FVector2f(380, 32), EFont::Sign, 44, Cream, EAlign::Center);
		const int32 Again = C ? C->AgainLeft() : 99;
		P.Text(bOnline ? FString(TEXT("A Tank Chaser drives your car home.")) : Again == 99 || Race->GetPhase() == ERacePhase::Count ? FString(TEXT("This race won't count.")) : bLeave ? FString(TEXT("The cup waits for you at the club.")) : Again < 0 ? FString(TEXT("No second tries left in this cup.")) : FString::Printf(TEXT("That's one of your %d second tries in this cup."), Again), At + FVector2f(380, 108), EFont::Bold, 31, Cream, EAlign::Center);
		Buttons = { { "Resume", TEXT("Cancel"), EPlate::Mustard, [Self] { Self->PausePage(EAsk::Nothing); } } };
		if (bLeave) Buttons.Add({ "Leave", TEXT("Back to the club"), EPlate::Red, [C] { C->Leave(); } });
		else if (Again > 0 || Race->GetPhase() == ERacePhase::Count) Buttons.Add({ "Leave", TEXT("Race again"), EPlate::Red, [C] { C->Again(); } });
	}
	else Buttons = { { "Resume", TEXT("Keep racing"), EPlate::Mustard, [C] { C->Stop(false); } }, { "Settings", TEXT("Settings"), EPlate::Navy, [Self, C] { Self->Settings.Open(C); } }, { "Picture", TEXT("Picture"), EPlate::Navy, [Self, C] { Self->Settings.Open(C, FFingerSettings::PicturePage); } }, { "Again", TEXT("Race again"), EPlate::Teal, [Self] { Self->PausePage(EAsk::Again); } }, { "Leave", TEXT("Leave race"), EPlate::Navy, [Self] { Self->PausePage(EAsk::Leave); } } };
	if (bOnline) Buttons.RemoveAll([](const FButton& B) { return B.Id == "Again"; });
	const bool bTouch = Fingers::Used();
	float Y = bAsk ? 538.f : bTouch ? 230.f : 280.f;
	for (const FButton& B : Buttons)
	{
		// On a phone the picture has a button of its own, beside the settings, like in a round.
		const bool bPicture = bTouch && FPhoneHeat::On() && !bAsk, bHalf = bPicture && (B.Id == "Settings" || B.Id == "Picture");
		if (B.Id == "Picture" && !bPicture) continue;
		const FVector2f At(W * .5f - 260 + (bHalf && B.Id == "Picture" ? 266 : 0), Y), Size(bHalf ? 254 : 520, bTouch ? 112 : 100);
		if (Spots.Is(B.Id)) P.FocusRing(At, Size);
		P.Plate(B.Kind, At, Size);
		P.Text(B.Text, At + FVector2f(Size.X * .5f, 27), EFont::Sign, 38, B.Kind == EPlate::Mustard ? Ink : Cream, EAlign::Center);
		Spots.Add({ B.Id, At, Size, B.Act });
		if (!bHalf || B.Id == "Picture") Y += 128;
	}
	if (!bAsk && !bTouch) Controls(P, { W * .5f + 310, 240 }, .9f);
	if (!bAsk && bTouch)
	{
		const FVector2f At(W - 214, 14), Size(200, 92);
		if (Spots.Is("F1")) P.FocusRing(At, Size);
		P.Plate(EPlate::Teal, At, Size);
		P.Text(TEXT("F1 menu"), At + FVector2f(100, 24), EFont::Sign, 32, Cream, EAlign::Center);
		Spots.Add({ "F1", At, Size, [C] { Fingers::OpenF1(C); } });
	}
}

TArray<FString> SRaceScreens::DriftPadLabels()
{
	const FGameSettings& S = FGameSettings::Get();
	// X and RB drift as well while nothing else has them in a race, see ABuggyPawn::MapKeys.
	TArray<FString> Drifts = { S.Hint(EAct::Drift).Pad };
	if (S.Holder(EKeys::Gamepad_FaceButton_Left, true, true) == EAct::Count) Drifts.Add(TEXT("X"));
	if (S.Holder(EKeys::Gamepad_RightShoulder, true, true) == EAct::Count) Drifts.Add(TEXT("RB"));
	return Drifts;
}

/** How to race, with the player's own keys. As big as art/screens/controls-sign.html, which used to be here as a picture and only knew the first ones. */
void SRaceScreens::Controls(const FPainter& P, FVector2f At, float Size) const
{
	const FGameSettings& S = FGameSettings::Get();
	struct FRow { const TCHAR* What; TArray<FString> Pc, Con; bool bOr = true; };
	const auto Two = [&S](EAct A, EAct B, bool bPad) { return TArray<FString>{ bPad ? S.Hint(A).Pad : S.Hint(A).Key, bPad ? S.Hint(B).Pad : S.Hint(B).Key }; };
	const auto One = [&S](EAct A, bool bPad) { return TArray<FString>{ bPad ? S.Hint(A).Pad : S.Hint(A).Key }; };
	const TArray<FString> Drifts = DriftPadLabels();
	const TArray<FRow> Rows = {
		{ TEXT("Gas"), One(EAct::Go, false), One(EAct::Go, true) }, { TEXT("Brake, reverse"), One(EAct::Brake, false), One(EAct::Brake, true) },
		{ TEXT("Steer"), Two(EAct::Left, EAct::Right, false), S.KeyOf(EAct::Left,true) == S.KeyOf(EAct::Right,true) ? One(EAct::Left,true) : Two(EAct::Left,EAct::Right,true), false }, { TEXT("Boost"), One(EAct::Boost, false), One(EAct::Boost, true) },
		{ TEXT("Brake and drift"), One(EAct::Drift, false), Drifts }, { TEXT("Hold to flip in the air"), Two(EAct::Go, EAct::Brake, false), Two(EAct::Go, EAct::Brake, true) },
		{ TEXT("Use your item"), One(EAct::RaceItem, false), Two(EAct::RaceItem, EAct::RaceAlt, true) }, { TEXT("Hold to look behind"), One(EAct::Behind, false), One(EAct::Behind, true) }, { TEXT("Back on track"), One(EAct::Reset, false), One(EAct::Reset, true) },
		{ TEXT("Pause"), One(EAct::Menu, false), One(EAct::Menu, true) }, { TEXT("Race again"), One(EAct::RaceAgain, false), One(EAct::RaceAgain, true) } };
	constexpr int32 ItemRow = 6;
	const float High = 582.f / Rows.Num();
	const FPainter Q = P.Group(At, { 660, 744 }, Size, 0.f, { 0.f, 0.f });
	Q.Plate(EPlate::Rivets, { 0, 0 }, { 660, 744 });
	Q.Text(TEXT("How to race"), { 48, 22 }, EFont::Sign, 44, Mustard);
	Q.Image(TEXT("duck"), { 532, 18 }, { 66, 62 });
	Q.Text(TEXT("KEYBOARD"), { 393, 92 }, EFont::ExtraBold, 24, Cream, EAlign::Center);
	Q.Text(TEXT("GAMEPAD"), { 546, 92 }, EFont::ExtraBold, 24, Cream, EAlign::Center);
	const auto Put = [&Q](const TArray<FString>& Names, bool bPad, bool bOr, FVector2f Mid, float Room, const FLinearColor& Ink2)
	{
		FPainter K = Q; K.bPad = bPad;
		constexpr float Gap = 9.f;
		const float OrW = Measure(TEXT("or"), Font(EFont::ExtraBold, 25)).X + Gap;
		float Wide = -Gap;
		for (int32 i = 0; i < Names.Num(); ++i) Wide += FPainter::KeyWidth({ *Names[i], *Names[i] }, bPad) + Gap + (i && bOr ? OrW : 0.f);
		// Long names, like "Right shift", get smaller instead of leaving their column.
		const float Fit = FMath::Min(1.f, Room / Wide);
		float X = Mid.X - Wide * Fit * .5f;
		for (int32 i = 0; i < Names.Num(); ++i)
		{
			if (i && bOr) { K.Text(TEXT("or"), { X, Mid.Y - 17.f * Fit }, EFont::ExtraBold, 25.f * Fit, Ink2); X += OrW * Fit; }
			X += K.Key({ *Names[i], *Names[i] }, { X, Mid.Y - 21.f * Fit }, Fit) + Gap * Fit;
		}
		Q.Layer = K.Layer;
	};
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		const float Y = 130.f + i * High;
		const bool bItem = i == ItemRow;
		if (bItem) Q.Outlined({ 34, Y }, { 592, High }, Mustard, 12, 4); else if (i % 2 == 0) Q.Fill({ 34, Y }, { 592, High }, Hex(0x0E1B28, .34f), 12);
		const FLinearColor C = bItem ? Ink : Cream;
		const EFont Face = bItem ? EFont::Sign : EFont::Bold;
		const float Px = bItem ? 27.f : 30.f;
		Q.Text(Rows[i].What, { 50, Y + High * .5f - Px * .66f }, Face, FMath::Min(Px, Px * 264.f / FMath::Max(Measure(Rows[i].What, Font(Face, Px)).X, 1.f)), C);
		Put(Rows[i].Pc, false, Rows[i].bOr, { 393, Y + High * .5f - 1 }, 138, C);
		Put(Rows[i].Con, true, Rows[i].bOr, { 546, Y + High * .5f - 1 }, 152, C);
	}
	P.Layer = Q.Layer;
}

void SRaceScreens::Result(const FPainter& P) const
{
	const bool bClub = Race->GetSetup() && FRaceClub::IsOn();
	if (bClub && ClubSheet > 0) { ClubTable(P); return; }
	const float T = Race->GetDoneAge() - 1.2f;
	const TArray<int32>& Order = Race->GetFinal();
	const int32 Place = FMath::Clamp(Order.Find(Me->Id) + 1, 1, 8);
	const bool bWon = Place == 1 && Me->bFinished;
	for (int32 i = 0; i < 12; ++i) P.Fill({ W * (.4f + .05f * i), -SheetRim.Top }, { W * .05f + 1 + (i == 11 ? SheetRim.Right : 0.f), H + SheetRim.Top + SheetRim.Bottom }, Hex(0x0E1B28, .03f * i * FMath::Min(T * 3.f, 1.f)));
	float Y, An; Drop(T / .75f, Y, An);
	const FVector2f Base(W - 70 - 860, 64);
	const FPainter S = P.Group(Base + FVector2f(0, Y), { 860, 850 }, 1, An, { .5f, -.25f });
	S.Rope(130, 0); S.Rope(712, 0);
	// As tall as what's on it: a first win has more to say than an eighth place.
	// Out of time with no rival at the finish either: then nobody "got there first".
	const bool bNobody = !Me->bFinished && !Race->IsMissed() && !Race->GetRacers().ContainsByPredicate([](const FRacer& X) { return X.bFinished; });
	const bool bAlone = Order.Num() < 2;
	const FString Words = bClub ? ClubWords() : Race->FromMoment() ? FString(TEXT("Practice from a report. Your garage and records are unchanged.")) : Race->IsMissed() ? FString(TEXT("No points for a missed flight. Boost to the door before it shuts."))
		: bWon ? Race->Course().Won : FString(bNobody ? TEXT("Time ran out. ") : TEXT("Finish first. ")) + SMenuScreens::RaceTip(Race->Course().Name);
	const float Rest = (bAlone ? 0 : 150) + P.Faded(0.f).Wrapped(Words, { 0, 0 }, 756, EFont::Sign, 38, Cream, 1.15f) + 34 + 150 + 104 + FCalmScreen::DuckRoom + 92 + 40;
	// A first win that also opens something has so many lines that they move closer together.
	const int32 Lines = Race->GetResultLines().Num();
	const float LineH = FMath::Min(66.f, (H - 64 - 14 - Rest) / FMath::Max(Lines, 1)), Tall = Rest + LineH * Lines;
	S.Plate(EPlate::Navy, { 0, 0 }, { 860, Tall });
	// "SEVENTH PLACE" is wider than the sign in full size. A smaller one stands on the same line.
	const FString Head = bClub && !ClubHead().IsEmpty() ? ClubHead() : ShowPlace > 0 ? Places[FMath::Clamp(ShowPlace, 1, 8)] : Me->bFinished ? Places[Place] : Race->IsMissed() ? TEXT("TOO LATE") : TEXT("OUT OF TIME");
	const float HeadPx = FMath::Min(92.f, 92.f * 756.f / FMath::Max(Measure(Head, Font(EFont::Sign, 92)).X, 1.f));
	S.Text(Head, { 52, 26 + (92.f - HeadPx) * .7f }, EFont::Sign, HeadPx, Mustard);
	float L = 150;
	L += S.Wrapped(Words, { 52, L }, 756, EFont::Sign, 38, Cream, 1.15f) + 34;

	TArray<int32> Heads;
	for (int32 i = 0; i < FMath::Min(4, Order.Num()); ++i) Heads.Add(i);
	if (Place > 4) Heads.Add(Place - 1);
	const float Wide = 756.f / Heads.Num();
	if (bAlone) { Heads.Reset(); L -= 150; }
	for (int32 k = 0; k < Heads.Num(); ++k)
	{
		const FRacer& X = Race->GetRacers()[Order[Heads[k]]];
		const FVector2f C(52 + Wide * (k + .5f), L + 44);
		S.Circle(C, X.bPlayer ? 54 : 52, X.bPlayer ? Mustard : Cream); S.Circle(C, 48, Ink); S.Circle(C, 44, Teal);
		S.Image(Face(*Race, X), C - FVector2f(44, 44), { 88, 88 });
		S.Circle(C + FVector2f(-42, -32), 20, Mustard, 3, Ink);
		S.Text(FString::FromInt(Heads[k] + 1), C + FVector2f(-42, -53), EFont::Sign, 26, Ink, EAlign::Center);
		S.Text(X.Row.Title, C + FVector2f(0, 58), EFont::ExtraBold, Fingers::Used() ? 27 : 24, Cream, EAlign::Center);
	}
	L += 150;
	for (const FRaceResultLine& R : Race->GetResultLines())
	{
		S.Text(R.Text, { 52, L + 6 }, EFont::Bold, 32);
		if (R.Plain.IsEmpty()) { S.Text(FString::FromInt(R.Points), { 52 + 756 - 50, L + 1 }, EFont::Black, 38, Cream, EAlign::Right); S.Piece(TEXT("garage-bolt"), { 52 + 756 - 40, L + 6 }, { 40, 37 }); }
		else S.Text(R.Plain, { 52 + 756, L + 1 }, EFont::Black, 38, Cream, EAlign::Right);
		for (float x = 0; x < 756; x += 9) S.Fill({ 52 + x, L + LineH - 12 }, { 4, 4 }, Hex(0xFBF0D0, .3f), 2);
		L += LineH;
	}
	S.Text(TEXT("Garage points"), { 52, L + 18 }, EFont::Sign, 36);
	S.Text(FString::Printf(TEXT("+%d"), Race->GetGaragePoints()), { 52 + 756 - 70, L + 4 }, EFont::Black, 60, Mustard, EAlign::Right);
	S.Piece(TEXT("garage-bolt"), { 52 + 756 - 58, L + 14 }, { 58, 53 });
	L += 104 + FCalmScreen::DuckRoom; // the duck sits 66 px above the chosen button, and used to sit on these words
	ARaceController* C = Owner.Get();
	// Onward first, then once more, then the menus.
	TArray<FResultButton> Buttons;
	if (bClub) Buttons = ClubButtons();
	if (!bClub) Buttons.Add({ "Again", TEXT("Race again"), [C] { C->Again(); } });
	if (!bClub && Buttons.Num() < 2) Buttons.Add({ "Garage", TEXT("Garage"), [C] { C->Leave(true); } });
	if (!bClub) Buttons.Add({ "Menu", TEXT("Club"), [C] { C->Leave(); } });
	const float Wides[3] = { 316, 230, 178 };
	for (int32 i = 0; i < Buttons.Num(); ++i)
	{
		const FVector2f A(52 + (i > 0 ? Wides[0] + 16 : 0) + (i > 1 ? Wides[1] + 16 : 0), L), Size(Wides[i], 92);
		if (Spots.Is(Buttons[i].Id)) S.FocusRing(A, Size);
		S.Plate(i ? EPlate::Cream : EPlate::Mustard, A, Size);
		// Give long map and track names a second line before shrinking the letters.
		const FString& Label = Buttons[i].Text;
		const float Room = Size.X - 40.f;
		float Px = i ? 27.f : 31.f;
		const float One = Px * Room / FMath::Max(Measure(Label, Font(EFont::Sign, Px)).X, 1.f);
		if (One >= 22.f) Px = FMath::Min(Px, One);
		else
		{
			Px = 25.f;
			while (Px > 16.f && LineCount(Label, Room, Font(EFont::Sign, Px)) > 2) --Px;
		}
		const float High = LineCount(Label, Room, Font(EFont::Sign, Px)) * Px * 1.16f;
		S.Wrapped(Label, A + FVector2f(20, (Size.Y - High) * .5f - 3), Room, EFont::Sign, Px, Ink, 1.16f, EAlign::Center);
		Spots.Add({ Buttons[i].Id, Base + A, Size, Buttons[i].Act });
	}
	P.Layer = S.Layer;
}

// ================================================================ keys

void SRaceScreens::Step(FVector2f D) { if (Settings.IsOpen()) { Settings.Step(D); return; } Spots.Step(D); if (Race && Race->GetSound()) Race->GetSound()->Say("ui_hop", nullptr, .6f); }

void SRaceScreens::MouseMoved(FVector2f At)
{
	At = Sheet.Point(At);
	MouseAt = At;
	if (Settings.IsOpen()) { Settings.MouseMoved(At); return; }
	const FName Was = Spots.Current;
	if (Spots.Hover(At) && Was != Spots.Current && Race && Race->GetSound()) Race->GetSound()->Say("ui_hop", nullptr, .5f);
}

bool SRaceScreens::Press(const FKey& K)
{
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Spots.Act(); return true; }
	if (Owner.IsValid() && Owner->IsStopped() && (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::Gamepad_Special_Right))
	{
		if (Asking != EAsk::Nothing) PausePage(EAsk::Nothing); else Owner->Stop(false);
		return true;
	}
	// The result: back to the menus, like after a round
	if (Owner.IsValid() && !Owner->IsStopped() && IsModal() && (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right)) { if (FRaceNet::Now()) Owner->LeaveTogether(true); else Owner->Leave(); return true; }
	return false;
}

FVector2f SRaceScreens::PixelsOf(FName Id) const
{
	int32 X = 0, Y = 0; if (Owner.IsValid()) Owner->GetViewportSize(X, Y);
	const FVector2f Middle = Settings.IsOpen() ? Settings.MiddleOf(Id) : Spots.MiddleOf(Id);
	return Middle.X < 0.f ? Middle : (Middle * Sheet.Fit + Sheet.At) * (Y / 1080.f);
}

void SRaceScreens::Finger(ETouchType::Type Type, FVector2f Pixels)
{
	if (!Owner.IsValid()) return;
	FWorldOff::Busy(1.5);
	FPhoneHeat::Busy(1.5);
	if (Type == ETouchType::Began) { FingerFrom = Pixels; bFingerMoved = false; }
	int32 X = 0, Y = 0; Owner->GetViewportSize(X, Y);
	bFingerMoved |= FVector2f::Distance(Pixels, FingerFrom) > Y * .02f;
	const FVector2f At = Sheet.Point(Pixels * (1080.f / FMath::Max(Y, 1)));
	if (!Settings.IsOpen()) MouseMoved(Pixels * (1080.f / FMath::Max(Y, 1)));
	if (Settings.IsOpen())
	{
		Settings.Finger(Type, At, 1.f / FMath::Max(Sheet.Fit, .01f));
		bFingerMoved = true; // the page behind it must not hear the rest of this finger
		return;
	}
	if (Type == ETouchType::Ended && !bFingerMoved) { if (Spots.Hover(MouseAt)) { Fingers::Tick(); Spots.Act(); } }
}
