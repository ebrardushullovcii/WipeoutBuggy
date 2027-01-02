// The signs while driving on a phone: only what matters, along the top, and nothing where a thumb is or where the road is. On a PC RoundCalm.cpp and RoundScreens.cpp do this.
// The places are agreed with TouchControls.cpp, on a sheet that is 1080 high:
//   top left       the wave, and under it the car's life and the XP; under those, now and then, who comes, how the wave went or a tip
//   top middle     the tank, the boss under it, and for a moment what you just did
//   top right      the small map, left of the buttons for building and the pause
//   bottom middle  a repair, the race at the gate, and the tutorial's tip
//   never          the left third below 330 (steering), the right third below 480 (buttons), and the middle of the picture
#include "RoundScreens.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "Crowd.h"
#include "Fingers.h"
#include "Finds.h"
#include "FlyerFacts.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SpeedSwitches.h"
#include "TouchControls.h"
#include "Arsenal.h"
#include "GameSettings.h"
#include "Items.h"
#include "Loadout.h"
#include "PhoneSheet.h"
#include "Profile.h"
#include "RaceScreens.h"
#include "TunePanel.h"

using namespace Sign;

/** What the left corner says: the same as on the PC, without the key for the next wave, which has its own button here. In endless the record waits there between two waves. */
bool SRoundScreens::PhoneNote(FNote& N) const
{
	if (PickNote(N) && N.Kind != ENote::Key) return true;
	if (!Round->IsEndless() || Round->GetPhase() != ERoundPhase::Ready) return false;
	const UProfile* Me = UProfile::Get(Round);
	if (!Me) return false;
	const int32 Best = Me->BestExtra(Round->MapName()), Extra = Round->ExtraCleared(), Star = UProfile::EndlessForStar;
	N = FNote();
	N.Kind = ENote::ToGo; N.Left = 6.f; N.Icon = TEXT("garage-bolt"); N.Plate = EPlate::Teal;
	N.Title = FString::Printf(TEXT("%s wave %d"), Best >= Star ? TEXT("Your record:") : TEXT("For the star:"), Round->WaveCount() + (Best >= Star ? Best : Star));
	N.Text = FString::Printf(TEXT("%s points earned so far"), *Number(UProfile::PointsForExtra(Extra, Round->DifficultyName())));
	return true;
}

static FTunePageMaker PhoneSigns(TEXT("Signs"), 41, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Phone: the corner says who comes and how the wave went"), "PhoneWords", [] { return SRoundScreens::bPhoneWords; }, [](bool b) { SRoundScreens::bPhoneWords = b; }).Starts(1);
	P.Switch(TEXT("Phone: style points, news and calls in races"), "PhoneRaceMore", [] { return SRaceScreens::bPhoneMore; }, [](bool b) { SRaceScreens::bPhoneMore = b; }).Starts(1);
	P.Switch(TEXT("Phone: calls for tricks, combos and throws under the tank"), "PhoneCalls", [] { return SRoundScreens::bPhoneCalls; }, [](bool b) { SRoundScreens::bPhoneCalls = b; }).Starts(1);
}, [](UWorld*) { return Fingers::Has(); });

void SRoundScreens::DrivePhone(const FPainter& P)
{
	const float Px = FMath::Max(Owner->ViewScale(), .01f);
	const FMargin S = Fingers::Safe();
	const float Left = FMath::Max(S.Left / Px, 24.f), Top = FMath::Max(S.Top / Px, 10.f), Right = W - FMath::Max(S.Right / Px, 24.f), Low = H - FMath::Max(S.Bottom / Px * .5f, 16.f);
	const FRoundNews& News = Round->News;
	const double Clock = Round->Crowd()->Clock();

	// A sign that is painted for the big sheet: its corner From goes to To, this much smaller.
	const auto Put = [&](FVector2f From, FVector2f To, float By, float Alpha, TFunctionRef<void(const FPainter&)> Paint)
	{
		const FVector2f Move = To - From * By;
		FPainter Q = P.Group(Move, { W, H }, By, 0.f, { 0.f, 0.f }).Faded(Alpha);
		Q.Thin = P.Thin * By;
		const int32 First = SignsCover.Num();
		Paint(Q);
		for (int32 i = First; i < SignsCover.Num(); ++i) SignsCover[i] = FBox2f(SignsCover[i].Min * By + Move, SignsCover[i].Max * By + Move);
		P.Layer = Q.Layer;
	};
	// Chests' tags, faces and arrows keep off the thumbs too.
	const TArray<FBox2f>& Thumbs = STouchControls::Covered();
	for (const FBox2f& B : Thumbs) Covers(B.Min / Px, (B.Max - B.Min) / Px);
	for (const FBox2f& B : STouchControls::CoveredByHint()) Covers(B.Min / Px, (B.Max - B.Min) / Px);
	// Players can move their buttons. A sign that would lie under one stands somewhere else.
	const auto IsFree = [&](FVector2f At, FVector2f Size) { const FBox2f Box(At, At + Size); return !Thumbs.ContainsByPredicate([&](const FBox2f& B) { return FBox2f(B.Min / Px, B.Max / Px).Intersect(Box); }); };

	// ---- top left
	if (!FSpeedLab::bHideHudWave) Put({ 30.f, 28.f }, { Left, Top }, 1.05f, 1.f, [this](const FPainter& Q) { WaveLine(Q); });
	const float RowY = Top + 78.f;
	// As wide as the XP really is: with five digits a chest's label would run into it.
	Covers({ Left, Top }, { FMath::Max(370.f, 268.f + Measure(Number(FMath::RoundToInt(ShownXp)), Font(EFont::Black, 46)).X), 184.f });
	if (!FSpeedLab::bHideHudCar)
	{
		const float Hp = Round->CarHealth() / FMath::Max(Round->CarMax(), 1.f) * 100.f;
		const bool bLow = Hp <= 30.f, bHit = Clock >= News.CarHit && Clock - News.CarHit < .3;
		const float Size = 92.f, Jolt = FGameSettings::Live.bCalm ? 0.f : bHit ? 4.f * FMath::Sin(Now * 90.0) : 0.f;
		const FVector2f At(Left + Jolt, RowY);
		P.Piece(FString::Printf(TEXT("life-ring-%d"), FMath::Clamp(FMath::CeilToInt(Hp / 12.5f), 0, 8)), At, { Size, Size });
		if (bLow) P.Circle(At + FVector2f(Size, Size) * .5f, Size * .28f, DarkRed);
		P.Image(FChallenges::Icon(Round->DriverName(), true, bLow), At + FVector2f(Size, Size) * .21f, { Size * .58f, Size * .58f });
		P.Text(FString::FromInt(FMath::CeilToInt(Hp - .01f)), At + FVector2f(Size + 8.f, 18.f), EFont::Black, 46, bLow || bHit ? Hex(0xFF8A70) : Cream, EAlign::Left, 5);
	}
	if (!FSpeedLab::bHideHudBoost)
	{
		const float Bump = Clock >= News.XpGained && Clock - News.XpGained < .16 ? 1.2f : 1.f, Star = 52.f * Bump;
		const FVector2f Mid(Left + 218.f, RowY + 46.f);
		P.Piece(TEXT("xp-star"), Mid - FVector2f(Star, Star) * .5f, { Star, Star });
		P.Text(Number(FMath::RoundToInt(ShownXp)), { Mid.X + 34.f, RowY + 18.f }, EFont::Black, 46, Cream, EAlign::Left, 5);
	}
	const float LineY = RowY + 104.f;
	const AFinds* Finds = AFinds::Of(Round);
	if (Finds && Finds->CurseLeft() && AFinds::bShowCurse) Put({ 30.f, 392.f }, { Left, LineY }, 1.f, 1.f, [this](const FPainter& Q) { CurseNote(Q); });
	else if (FNote N; !FSpeedLab::bHideHudChests && PhoneNote(N))
	{
		const FString Id = FString::FromInt(int32(N.Kind)) + N.Title;
		if (Id != NoteSeen) { NoteSeen = Id; NoteAt = Now; }
		// A headline, and below it either who comes or one short sentence. It ends above the place where the left thumb steers.
		const bool bMore = bPhoneWords && (N.Coming.Num() || !N.Text.IsEmpty());
		const float Broad = 470.f, TextX = N.Icon.IsEmpty() && !N.bKite && !N.bStar ? 22.f : 84.f, Room = Broad - TextX - 18.f;
		const int32 Rows = N.Coming.Num() || !bMore ? 0 : FMath::Min(LineCount(N.Text, Room, Font(EFont::Bold, 27)), 2);
		const float Tall = bMore ? (N.Coming.Num() ? 112.f : 58.f + Rows * 31.f) : 60.f, Stays = FMath::Min(bMore ? 6.f : 4.f, float(Now - NoteAt) + FMath::Max(N.Left, 0.f));
		if (const float T = float(Now - NoteAt); T < Stays && bMore && IsFree({ Left, LineY }, { Broad, Tall }))
		{
			const FPainter Q = P.Faded(FMath::Clamp(FMath::Min(T * 5.f, (Stays - T) * 4.f), 0.f, 1.f));
			Q.Plate(N.Plate, { Left, LineY }, { Broad, Tall });
			const FVector2f Face(Left + 46.f, LineY + Tall * .5f);
			if (N.bKite) FFlyerFacts::Kite(Q, Face, 30.f);
			else if (N.bStar) Q.Star(Face, 24.f, Mustard);
			else if (!N.Icon.IsEmpty()) Q.Image(N.Icon, Face - FVector2f(30.f, 30.f), { 60.f, 60.f });
			const float Px2 = 30.f * FMath::Min(1.f, Room / FMath::Max(Measure(N.Title, Font(EFont::Sign, 30)).X, 1.f));
			Q.Text(N.Title, { Left + TextX, LineY + 8.f }, EFont::Sign, Px2, Mustard);
			if (N.Coming.Num())
			{
				const float Need = Chips(P.Faded(0.f), { 0, 0 }, N.Coming, 46.f, 31.f, 16.f), By = FMath::Min(1.f, Room / FMath::Max(Need, 1.f));
				Chips(Q, { Left + TextX, LineY + 54.f }, N.Coming, 46.f * By, 31.f * By, 16.f * By);
			}
			else
			{
				float Small = 27.f;
				const auto TextTall = [&](float Sz) { return (LineCount(N.Text, Room, Font(EFont::Bold, Sz)) - 1) * Sz * 1.08f + Sz * 1.28f; };
				while (Small > 16.f && TextTall(Small) > Tall - 54.f) Small -= 1.f;
				Q.Wrapped(N.Text, { Left + TextX, LineY + 46.f }, Room, EFont::Bold, Small, Cream, 1.08f);
			}
			P.Layer = Q.Layer;
			Covers({ Left, LineY }, { Broad, Tall });
		}
		else if (T < 4.f && (N.Kind == ENote::Boss || N.Kind == ENote::NextBoss || N.Kind == ENote::Rush || N.Kind == ENote::Dustin || N.Kind == ENote::Start))
		{
			const float Wide = Measure(N.Title, Font(EFont::Sign, 30)).X + (N.Icon.IsEmpty() ? 44.f : 92.f);
			if (IsFree({ Left, LineY }, { Wide, 60.f }))
			{
				const FPainter Q = P.Faded(FMath::Clamp(FMath::Min(T * 5.f, (4.f - T) * 4.f), 0.f, 1.f));
				Q.Plate(N.Plate, { Left, LineY }, { Wide, 60.f });
				if (!N.Icon.IsEmpty()) Q.Image(N.Icon, { Left + 14.f, LineY + 6.f }, { 48.f, 48.f });
				Q.Text(N.Title, { Left + (N.Icon.IsEmpty() ? 22.f : 70.f), LineY + 8.f }, EFont::Sign, 30);
				P.Layer = Q.Layer;
				Covers({ Left, LineY }, { Wide, 60.f });
			}
		}
	}
	else NoteSeen.Reset();

	// ---- top middle
	constexpr float Two = .66f;
	const bool bLeaks = Round->TankLook() >= 2;
	if (!FSpeedLab::bHideHudTank) Put({ W * .5f - 305.f, 18.f }, { W * .5f - 203.f, Top }, Two, 1.f, [this](const FPainter& Q) { TankBar(Q); });
	const float Under = Top + (bLeaks ? 142.f : 96.f);
	if (!FSpeedLab::bHideHudBoss && Round->Crowd()->Boss()) Put({ W * .5f - 324.f, bLeaks ? 228.f : 156.f }, { W * .5f - 214.f, Under }, Two, 1.f, [this](const FPainter& Q) { BossBar(Q); });
	SignsNow = FVector2f(224.f, Round->Crowd()->Boss() ? Under + 72.f : Under);

	// Under the tank and the boss, still in the sky: a learned trick, who was sent flying, or what you just did. One at a time.
	if (bPhoneCalls && !FSpeedLab::bNoNumbers && !Round->IsOver())
	{
		const FVector2f Spot(W * .5f, Under + (Round->Crowd()->Boss() ? 76.f : 6.f));
		const float Room = FMath::Min(820.f, W * .4f), Learned = float(Clock - News.Evolved);
		const bool bCalm = FGameSettings::Live.bCalm;
		const FEvolution* Trick = Learned >= 0.f && Learned < 4.f ? FLoadout::Evolution(News.EvolvedWhat) : nullptr;
		const FWeaponInfo* Whose = Trick && Round->Arms() ? Round->Arms()->Load.Weapon(News.EvolvedWhat) : nullptr;
		const AItemThrower* T = Round->Items();
		const int32 Tells = T && T->IsTelling(0) ? 0 : T && T->IsTelling(1) ? 1 : INDEX_NONE;
		if (Whose) PhoneCall(P, Spot, Room, Trick->DisplayName + (Trick->DisplayName.EndsWith(TEXT("!")) ? TEXT("") : TEXT("!")), Whose->DisplayName + TEXT(" learned it"), Learned, 4.f, bCalm, Hex(0xD3AEFF));
		else if (Tells != INDEX_NONE)
		{
			// It counts up while they're still at it, so it mustn't drop in again with every one.
			const FString Who = FString(Tells ? TEXT("Goat") : TEXT("Grandpa")) + (AItemThrower::CrewOf(Tells) > 1 ? TEXT("s") : TEXT(""));
			PhoneCall(P, Spot, Room, Number(T->Told(Tells)), Who + (Tells ? TEXT(" butted them away") : TEXT(" sent them flying")), T->SinceTold(Tells) + .2f, AItemThrower::TellsFor + .2f, bCalm);
		}
		else if (HasCall() && !IsArrival()) PhoneCall(P, Spot, Room, CallText(), News.TrickWorth, float(Clock - News.Trick), CallStay(), bCalm);
	}

	// ---- top right: left of the two buttons
	float Beside = Right; // the left edge of whatever buttons are up there
	for (const FBox2f& B : Thumbs) if (B.Min.Y / Px < Top + 180.f && B.Min.X / Px > W * .5f) Beside = FMath::Min(Beside, B.Min.X / Px);
	for (const float MapX : { Beside - 224.f, Right - 210.f, Left + 400.f })
	{
		if (FSpeedLab::bHideHudMinimap || FMath::Abs(MapX + 105.f - W * .5f) < 330.f || !IsFree({ MapX, Top + 2.f }, { 210.f, 175.f })) continue;
		Put({ W - 380.f, 28.f }, { MapX, Top + 2.f }, .6f, .6f, [this](const FPainter& Q) { Minimap(Q); });
		break;
	}

	// ---- bottom middle
	const FVector2f Floor(W * .5f, H), Up(W * .5f, Low + 40.f);
	Put(Floor, Up, .85f, 1.f, [this](const FPainter& Q) { Fixing(Q); });
	Put(Floor, Up, .85f, 1.f, [this](const FPainter& Q) { RaceSign(Q); });
	Put(Floor, Up, .9f, 1.f, [this](const FPainter& Q) { TutorialTip(Q); });
}
