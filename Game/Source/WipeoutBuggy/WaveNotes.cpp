// What a round says about its waves while you drive: one small plate under the wave's counter, top left, and never two at once.
// The road and the middle of the screen stay free. Everything there is to know is in the pause menu, in the building view and behind Tab. How it's meant is in docs/calm-screen.md.
#include "RoundScreens.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FlyerFacts.h"
#include "GameData.h"
#include "GameSettings.h"
#include "LootScreen.h"
#include "Nonstop.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	/** Seconds each kind stays. After a wave they share the time until the next one, so nothing is cut off when that is short. */
	constexpr float StartStays = 2.6f, RushStays = 4.f, BossStays = 3.5f, GuestStays = 4.5f, StoryFrom = .4f, StoryStays2 = 4.5f, ToGoStays = 3.5f, NextStays = 5.f, FlyerStays = 6.f;
	const TCHAR* DustinSays() { return TEXT("Dustin is here"); }
}

bool SRoundScreens::IsArrival() const { return CornerNotes() && Round->News.TrickText == DustinSays(); }

float SRoundScreens::Chips(const FPainter& P, FVector2f At, const TArray<TPair<FName, int32>>& Coming, float Icon, float Px, float Space)
{
	float X = 0.f;
	for (const TPair<FName, int32>& C : Coming)
	{
		if (X > 0.f) X += Space;
		P.Image(EnemyIcon(C.Key), At + FVector2f(X, 0.f), { Icon, Icon }); X += Icon;
		if (C.Value) X += 6.f + P.Text(FString::Printf(TEXT("×%d"), C.Value), At + FVector2f(X + 6.f, Icon * .5f - Px * .62f), EFont::Black, Px);
	}
	return X;
}

/** What one kind of note says. False when there's nothing to say. */
bool SRoundScreens::FillNote(ENote Kind, FNote& N) const
{
	const FWaveInfo* Info = Round->WaveInfo();
	if (!Info) return false;
	N = FNote();
	N.Kind = Kind;
	const FGameData& Data = FGameData::Get();
	const TArray<TPair<FName, int32>> Bosses = BossesIn({ *Info });
	switch (Kind)
	{
	case ENote::Rush:
	{
		const FWaveGroup* Rush = Info->Rush();
		if (!Rush) return false;
		N.Icon = EnemyIcon(Rush->Enemy); N.Title = TEXT("Last rush!"); N.Text = FString::Printf(TEXT("%d more, all for the tank"), Round->HowMany(*Rush, Info->Number)); N.Plate = EPlate::Red; N.bBig = true;
		return true;
	}
	case ENote::Start:
	{
		N.bBig = !Round->IsEndless() && Info->Number >= Round->WaveCount();
		N.Icon = TEXT("enemy-surfer"); N.Title = N.bBig ? FString(TEXT("Last wave!")) : FString::Printf(TEXT("Wave %d"), Info->Number); N.Text = WaveWords(*Round, *Info); N.bStripes = true;
		return true;
	}
	case ENote::Boss:
	case ENote::NextBoss:
	{
		if (Bosses.IsEmpty() || !bBossShown) return false;
		const FName Who = Bosses[0].Key;
		N.Icon = EnemyIcon(Who); N.Title = (Kind == ENote::NextBoss ? TEXT("Next: ") : TEXT("")) + Data.Enemy(Who).DisplayName; N.Text = Data.Table("boss_tips").Get(Who).Text("Tip"); N.Plate = EPlate::Red; N.bBig = true;
		return true;
	}
	case ENote::Next:
		N.Coming = WhoComes(*Round, *Info);
		N.Title = FString::Printf(TEXT("Next: wave %d"), Info->Number); N.Text = WaveWords(*Round, *Info);
		return true;
	case ENote::Story:
	{
		const FWaveStory& S = Round->LastWave();
		if (!bStoryShown || !S.Wave || S.Best.IsNone()) return false;
		N.Icon = S.Worst.IsNone() ? FString(TEXT("tank-face-calm")) : FString(EnemyIcon(S.Worst)); N.Title = FString::Printf(TEXT("Wave %d: done!"), S.Wave);
		N.Text = StoryWords(*Round);
		return true;
	}
	case ENote::ToGo:
	{
		const UProfile* Me = Round->IsEndless() ? UProfile::Get(Round) : nullptr;
		if (!Me) return false;
		const int32 Best = Me->BestExtra(Round->MapName()), Extra = Round->ExtraCleared(), Star = UProfile::EndlessForStar, Goal = UProfile::EndlessGoal(Best, Extra);
		if (!Goal) return false;
		N.Icon = TEXT("garage-bolt"); N.Title = FString::Printf(TEXT("%d to go!"), Goal - Extra); N.Plate = EPlate::Teal;
		N.Text = Extra < Star && Best < Star ? FString(TEXT("Then the endless star is yours")) : FString::Printf(TEXT("New record at wave %d"), Round->WaveCount() + Goal);
		return true;
	}
	case ENote::Flyers:
		N.Title = TEXT("They fly!"); N.Text = FFlyerFacts::TipText(*Round); N.bKite = true;
		return true;
	case ENote::Dustin:
		N.Title = TEXT("Dustin is here!"); N.Text = Round->News.TrickText == DustinSays() ? Round->News.TrickWorth : FString(TEXT("Fetch him, and he sucks in all XP")); N.bStar = true; N.Plate = EPlate::Teal;
		return true;
	case ENote::Newcomer:
	{
		const FName Who = Newcomers.Now(*Round, *Info, Now), Mine = Who.IsNone() ? Newcomers.Weapon(*Round) : FName();
		if (Who.IsNone() && Mine.IsNone()) return false;
		const FWeaponInfo* Tool = Mine.IsNone() ? nullptr : Round->Arms()->Load.Weapon(Mine);
		N.Icon = Mine.IsNone() ? FString(EnemyIcon(Who)) : FString(FLootScreen::Icon(Mine));
		N.Title = TEXT("New: ") + (Mine.IsNone() ? Data.Enemy(Who).DisplayName : Tool ? Tool->DisplayName : Mine.ToString());
		N.Text = Mine.IsNone() ? FNewcomers::Tip(Who) : FString(FNewcomers::WeaponTip()); N.Plate = EPlate::Teal;
		return true;
	}
	case ENote::Key:
		N.Title = Round->Wave() ? FString::Printf(TEXT("Start wave %d"), Info->Number) : FString(TEXT("Bring them on"));
		return true;
	default: return false;
	}
}

/** The most important thing there is to say right now. */
bool SRoundScreens::PickNote(FNote& N) const
{
	const FWaveInfo* Info = Round->WaveInfo();
	if (!Info || Round->IsOver() || (bHelp && HelpFade > 0.f)) return false; // the keys have the corner for themselves
	if (Now < DemoUntil && FillNote(ENote(Demo), N)) { N.Left = float(DemoUntil - Now); return true; }
	const double Clock = Round->Crowd()->Clock();
	const auto Between = [&N](double T, double From, double Seconds, float& Left) { Left = float(From + Seconds - T); return T >= From && Left > 0.f; };
	float Left = 0.f;
	const auto Say = [&](ENote Kind) { if (!FillNote(Kind, N)) return false; N.Left = Left; return true; };
	if (Round->GetPhase() == ERoundPhase::Fighting)
	{
		const double T = Clock - Round->News.WaveStarted;
		if (const FWaveGroup* Rush = Info->Rush(); Rush && Between(T, Rush->StartSecond, RushStays, Left) && Say(ENote::Rush)) return true;
		if (Between(T, 0., StartStays, Left) && Say(ENote::Start)) return true;
		if (Between(T, StartStays, BossStays, Left) && Say(ENote::Boss)) return true;
	}
	if (IsArrival() && Between(Clock, Round->News.Trick, GuestStays, Left) && Say(ENote::Dustin)) return true;
	Left = 10.f;
	if (Round->GetPhase() == ERoundPhase::Fighting) return Say(ENote::Newcomer);
	if (Round->GetPhase() != ERoundPhase::Ready) return false;
	if (Now < FFlyerFacts::ShowUntil && Say(ENote::Flyers)) return true;
	if (Round->Wave() > 0)
	{
		// One after the other. With little time until the next wave each gets its share of it.
		struct FTurn { ENote Kind; float Seconds; };
		TArray<FTurn, TInlineAllocator<4>> Turns;
		FNote Try;
		if (FillNote(ENote::Story, Try)) Turns.Add({ ENote::Story, StoryStays2 });
		if (FillNote(ENote::ToGo, Try)) Turns.Add({ ENote::ToGo, ToGoStays });
		Turns.Add({ FillNote(ENote::NextBoss, Try) ? ENote::NextBoss : ENote::Next, NextStays });
		if (FFlyerFacts::WantsTip(*Round)) Turns.Add({ ENote::Flyers, FlyerStays });
		float All = StoryFrom;
		for (const FTurn& Turn : Turns) All += Turn.Seconds;
		const double T = Clock - Round->News.WaveCleared;
		const float K = FNonstop::Runs(*Round) ? FMath::Clamp((float(T) + Round->Nonstop.Left()) / All, .2f, 1.f) : 1.f;
		double From = StoryFrom * K;
		for (const FTurn& Turn : Turns)
		{
			if (Between(T, From, Turn.Seconds * K, Left)) return Say(Turn.Kind);
			From += Turn.Seconds * K;
		}
		if (T < StoryFrom * K) return false;
	}
	Left = 10.f;
	return Say(Round->Wave() ? ENote::Key : ENote::Next);
}

/** Paints it with its upper edge at Top. Returns how low it reaches. */
float SRoundScreens::Notes(const FPainter& P, float Top) const
{
	NoteLow = 0.f;
	FNote N;
	if (!PickNote(N)) { NoteSeen = FString(); return 0.f; }
	const FString Id = FString::FromInt(int32(N.Kind)) + N.Title;
	if (Id != NoteSeen) { NoteSeen = Id; NoteAt = Now; }
	// Small, but never too small to read: 14 real pixels for the words, on small screens too.
	const float By = FMath::Clamp(FMath::Max(NoteSize, 14.f / (26.f * FMath::Max(HudScale * Scale, .1f))), .4f, 1.3f) * (N.bBig ? 1.12f : 1.f);
	const FPainter G = P.Group({ 0.f, Top }, { W, H }, By, 0.f, { 0.f, 0.f });
	const float X0 = 30.f / By, Wide = 520.f, Gap = 18.f;
	const float In = FGameSettings::Live.bCalm ? 1.f : EaseOut(float(Now - NoteAt) / .22f), Out = FMath::Clamp(N.Left / .25f, 0.f, 1.f);
	const FPainter Q = G.Faded(FMath::Min(In, Out));
	const FVector2f At(X0 - (1.f - In) * 60.f, 0.f);
	if (N.Kind == ENote::Key)
	{
		const FKeyName K = FGameSettings::Get().Hint(EAct::Wave);
		const float KW = FPainter::KeyWidth(K, P.bPad);
		Q.Plate(EPlate::Navy, At, { KW + Measure(N.Title, Font(EFont::Bold, 26)).X + 56.f, 62.f });
		Q.Key(K, At + FVector2f(18, 10));
		Q.Text(N.Title, At + FVector2f(32 + KW, 14), EFont::Bold, 26);
		NoteLow = Top + 62.f * By;
		P.Layer = Q.Layer;
		return NoteLow;
	}
	const bool bPicture = N.bKite || N.bStar || !N.Icon.IsEmpty();
	const float TextX = bPicture ? 98.f : 24.f, Room = Wide - TextX - 24.f;
	const float Words = N.Text.IsEmpty() ? 0.f : P.Faded(0.f).Wrapped(N.Text, { 0, 0 }, Room, EFont::Bold, 26, Cream, 1.1f);
	const float Row = N.Coming.Num() ? 50.f : 0.f, High = FMath::Max(16.f + 38.f + Words + Row + (N.bStripes ? 24.f : 14.f), bPicture ? 92.f : 0.f);
	Q.Plate(N.Plate, At, { Wide, High });
	const FVector2f Mid = At + FVector2f(54.f, FMath::Min(High * .5f, 58.f));
	if (N.bKite) FFlyerFacts::Kite(Q, Mid - FVector2f(0, 4), 36.f);
	else if (N.bStar) { Q.Circle(Mid, 30.f, Cream, 0); Q.Circle(Mid, 26.f, Hex(0xFF4FA8), 0); Q.Star(Mid, 19.f, Mustard); }
	else if (bPicture) Q.Image(N.Icon, Mid - FVector2f(34, 34), { 68, 68 });
	Q.Text(N.Title, At + FVector2f(TextX, 12), EFont::Sign, FMath::Min(29.f, 29.f * Room / FMath::Max(Measure(N.Title, Font(EFont::Sign, 29)).X, 1.f)), Mustard);
	if (Words > 0.f) Q.Wrapped(N.Text, At + FVector2f(TextX, 52), Room, EFont::Bold, 26, Cream, 1.1f);
	if (Row > 0.f)
	{
		// Three kinds with four digits are wider than the plate, and get smaller then.
		const float Need = Chips(P.Faded(0.f), { 0, 0 }, N.Coming, 42.f, 28.f, Gap), K = FMath::Min(1.f, Room / FMath::Max(Need, 1.f));
		Chips(Q, At + FVector2f(TextX, 54.f + Words), N.Coming, 42.f * K, 28.f * K, Gap * K);
	}
	if (N.bStripes) Q.Hazard(At + FVector2f(16, High - 19.f), { Wide - 32.f, 8.f });
	P.Layer = Q.Layer;
	NoteLow = Top + High * By;
	return NoteLow;
}

/** For the building view: who comes next, beside the sign at the top. */
void SRoundScreens::NextLine(const FPainter& P, FVector2f At, float Room) const
{
	const FWaveInfo* Info = NextWave(*Round);
	if (!Info || Room < 200.f) return;
	const TArray<TPair<FName, int32>> Coming = WhoComes(*Round, *Info);
	const FString Words = FString::Printf(TEXT("Wave %d: "), Info->Number) + WaveWords(*Round, *Info);
	P.Plate(EPlate::Navy, At, { Room, 104.f });
	P.Text(Words, At + FVector2f(22, 12), EFont::Bold, FMath::Min(25.f, 25.f * (Room - 44.f) / FMath::Max(Measure(Words, Font(EFont::Bold, 25)).X, 1.f)), Mustard);
	const float K = FMath::Min(1.f, (Room - 44.f) / FMath::Max(Chips(P.Faded(0.f), { 0, 0 }, Coming, 42.f, 28.f, 18.f), 1.f));
	Chips(P, At + FVector2f(22, 48), Coming, 42.f * K, 28.f * K, 18.f * K);
}

const FWaveInfo* SRoundScreens::NextWave(const ARoundGame& Game)
{
	const FWaveInfo* Info = Game.WaveInfo();
	if (!Info || Game.GetPhase() != ERoundPhase::Fighting) return Info;
	return Game.AllWaves().FindByPredicate([Info](const FWaveInfo& One) { return One.Number == Info->Number + 1; });
}

FString SRoundScreens::StoryWords(const ARoundGame& Game)
{
	const FWaveStory& S = Game.LastWave();
	if (!S.Wave || S.Best.IsNone()) return FString();
	return (S.Worst.IsNone() ? FString(TEXT("Nobody got to the tank.")) : FString::Printf(TEXT("%s did %d%% of the damage."), *Many(S.Worst), FMath::RoundToInt(S.WorstShare * 100))) + FString::Printf(TEXT(" %s helped most."), *Game.NameOf(S));
}

static FTunePageMaker WaveNoteLines(TEXT("Signs"), 39, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Choice(TEXT("What a wave says while you drive"), "WaveNotes", [] { return TArray<FString>{ TEXT("Big, in the middle, as until 28 December"), TEXT("Small, in the corner") }; }, [] { return SRoundScreens::bCorner ? 1 : 0; }, [](int32 I) { SRoundScreens::bCorner = I != 0; }).Starts(1).EveryCar();
	P.Number(TEXT("Corner: how big it is"), TEXT("%"), "WaveNoteSize", 5, 50, 130, 0, [] { return SRoundScreens::NoteSize * 100.0; }, [](double V) { SRoundScreens::NoteSize = float(V / 100.0); }).Starts(80).EveryCar();
	P.Number(TEXT("Calls after a trick or an arrival: how big"), TEXT("%"), "CallSize", 5, 30, 100, 0, [] { return SRoundScreens::CallSize * 100.0; }, [](double V) { SRoundScreens::CallSize = float(V / 100.0); }).Starts(70).EveryCar();
	P.Action(TEXT("Corner: show the next kind of message now (Enter)"), [Me] { SRoundScreens::ShowNextNote(); Me->Say(TEXT("It's top left for five seconds, while you drive"), 3.f); });
}, [](UWorld* W) { return W && Cast<ARoundController>(W->GetFirstPlayerController()) != nullptr; });
