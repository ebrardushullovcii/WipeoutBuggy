// The pause menu and the end of a round. See MenuScreens.h.
#include "MenuScreens.h"
#include "Fingers.h"
#include "PhoneHeat.h"
#include "CalmScreen.h"
#include "Arsenal.h"
#include "LootField.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FirstHour.h"
#include "Tutorial.h"
#include "GameData.h"
#include "LootScreen.h"
#include "RoundScreens.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "TankHats.h"

using namespace Sign;

namespace
{
	FString ClockOf(float Seconds) { const int32 S = FMath::RoundToInt(Seconds); return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60); }
	FString Few(int32 N, const TCHAR* One, const TCHAR* Many) { return FString::Printf(TEXT("%s %s"), *Number(N), N == 1 ? One : Many); }
}

// ---------------------------------------------------------------- pause

void SMenuScreens::PauseGame(bool bGone)
{
	if (IsOpen() || !Round || Round->IsOver()) return;
	bWasBuilding = Round->IsBuilding();
	Open(EMenu::Pause);
	if (!bGone) return;
	FAsk Q;
	Q.Title = TEXT("Your gamepad is gone!");
	Q.Text = Fingers::Has() ? TEXT("Turn it back on and press any button. Or go on with your fingers.") : TEXT("Plug it back in and press any button. Or go on with mouse and keyboard.");
	Q.No = Fingers::Has() ? TEXT("Use my fingers") : TEXT("Use the keyboard"); Q.NoKey = TEXT("Enter"); Q.NoPad = TEXT("A"); Q.bPad = true;
	Q.OnNo = [this] { Resume(); };
	Ask(MoveTemp(Q));
}

void SMenuScreens::Resume()
{
	Open(EMenu::None);
}

/** Leaving counts as a lost round: the waves that are done still pay. */
void SMenuScreens::LeaveRound()
{
	const bool bGuest = Round->FromMoment(); // somebody else's round pays nothing, and the player's own one keeps waiting
	if (bGuest) {}
	else if (Round->IsEndless() && !Round->IsOver()) Me().FinishEndless(Round->MapName(), Round->DifficultyName(), Round->ExtraCleared());
	else if (Round->Wave() > 0 && !Round->IsOver()) Me().FinishRound(UProfile::Read(*Round, Round->MapName()));
	FRoundSave::Get().Forget(&Me());
	bPaidOut = false;
	Round->Mood = 2; // quietly, the menu is next
	Round->Restart();
}

void SMenuScreens::SaveUnfinished()
{
	if (Round && Round->IsOver() && Round->HasSetup() && !Round->bQuiet && !Round->FromMoment() && !bPaidOut)
	{
		// Closing between the final hit and Watch must keep the drivers too.
		Goals.Watch(*Round, Me(), 0.f);
		PayResult();
	}
	else Me().Keep(); // challenges count, however the round ends
	if (!Round || Round->FromMoment() || KeepForLater()) return;
	if (!Round->IsOver())
	{
		if (Round->IsEndless()) Me().FinishEndless(Round->MapName(), Round->DifficultyName(), Round->ExtraCleared());
		else if (!CoversWorld() && !Round->bQuiet && UProfile::Read(*Round, Round->MapName()).Cleared > 0) Me().FinishRound(UProfile::Read(*Round, Round->MapName()));
	}
	if (FRoundSave::Get().IsOf(*Round)) FRoundSave::Get().Forget(&Me());
}

void SMenuScreens::ExplainForfeit(FAsk& Q) const
{
	const FName Gift = Me().EarlyGift();
	if (!Gift.IsNone()) Q.Keep += TEXT(" ") + OpensText(Gift) + TEXT(".");
}

FString SMenuScreens::TutorialGift() const
{
	const FName Gift = Me().OwesStart() ? Me().EarlyGift() : NAME_None;
	return Gift.IsNone() ? FString() : OpensText(Gift, true);
}

/** Left before its first wave it pays nothing by itself, so skipping hands over what it would have brought. */
void SMenuScreens::LeaveTutorial()
{
	LeaveRound();
	Me().SkipTutorial();
	Pick = Me().Loadout(); ShowMap(Pick.Map);
	Open(EMenu::Map);
}

void SMenuScreens::Pause(FPainter& P)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .5f));
	const int32 Left = Round->SurfersLeft();
	const bool bTutorial = FTutorial::Is(Round) && !Round->FromMoment(); // one from a report pays nothing and hands over nothing
	const FString Note = (bTutorial ? TEXT("Tutorial on ") : TEXT("On ")) + Round->DifficultyInfo().DisplayName + TEXT(". ") + (Round->IsEndless() ? FString::Printf(TEXT("%s extra. Your win is safe"), *Few(Round->ExtraCleared(), TEXT("wave"), TEXT("waves"))) : Round->Wave() == 0 ? FString(TEXT("The surfers haven't landed yet"))
		: Round->GetPhase() == ERoundPhase::Ready ? FString::Printf(TEXT("%d of %d waves done"), Round->Wave(), Round->WaveCount())
		: FString::Printf(TEXT("Wave %d of %d. %s waiting politely"), Round->Wave(), Round->WaveCount(), *Few(Left, TEXT("surfer is"), TEXT("surfers are"))));
	const float TW = FMath::Max(Measure(TEXT("TIME OUT!"), Font(EFont::Sign, 42)).X, Measure(Note, Font(EFont::Bold, 26)).X) + 76;
	P.Plate(EPlate::Navy, { (W - TW) * .5f, -20 }, { TW, 134 });
	P.Text(TEXT("TIME OUT!"), { W * .5f, 8 }, EFont::Sign, 42, Mustard, EAlign::Center);
	P.Text(Note, { W * .5f, 66 }, EFont::Bold, 26, Cream, EAlign::Center);
	if (const FString Curse = SRoundScreens::CurseLine(Round); !Curse.IsEmpty()) P.Text(Curse, { W * .5f, 124 }, EFont::Bold, 26, Mustard, EAlign::Center, 4);

	const FKeyName Build = FGameSettings::Get().HintOnPage(EAct::Build, { TEXT(""), TEXT("") }); // no key on the sign when that key chooses here
	const bool bExtra = Round->IsEndless();
	const int32 Worth = bExtra ? UProfile::PointsForExtra(Round->ExtraCleared(), Round->DifficultyName()) : Round->Wave() > 0 ? Me().WouldPay(UProfile::Read(*Round, Round->MapName())) : 0, Done = bExtra ? Round->ExtraCleared() : UProfile::Read(*Round, Round->MapName()).Cleared;
	const FString Lose = TEXT("This round: your towers and your XP."), Stays = Worth && !Done ? Number(Worth) + TEXT(" garage points.") : Worth ? FString::Printf(TEXT("%s garage points for the %s you cleared."), *Number(Worth), *Few(Done, TEXT("wave"), TEXT("waves"))) : FString(TEXT("Everything in your garage."));
	const bool bTouch = Fingers::Used();
	if (bTouch) Grid = FGrid{ { 14, 128 }, 640, 106, 0 };
	float Y = 234;
	Y = Plank(P, "Resume", 58, Y, 430, bWasBuilding ? TEXT("Keep building") : TEXT("Keep driving"), [this] { Resume(); }, true, EPlate::Mustard, FString(), nullptr, 360);
	if (!Round->IsPicking()) Y = Plank(P, "Build", 58, Y, 430, bWasBuilding ? TEXT("Back to driving") : TEXT("Build towers"), [this] { const bool b = !bWasBuilding; Open(EMenu::None); Round->SetBuilding(b); }, false, EPlate::Teal, FString(), bWasBuilding ? nullptr : *(P.bPad ? Build.Pad : Build.Key) ? &Build : nullptr);
	Y = Plank(P, "Book", 58, Y, 430, TEXT("All upgrades"), [this] { OpenBook(); });
	Y = Plank(P, "Settings", 58, Y, 430, TEXT("Settings"), [this] { OpenSettings(); });
	if (bTouch && FPhoneHeat::On()) Y = Plank(P, "Picture", 58, Y, 430, TEXT("Picture"), [this] { OpenSettings(3); });
	if (!bTouch) Y = Plank(P, "Controls", 58, Y, 430, TEXT("Controls"), [this] { OpenSettings(2, "Controls"); }); // every button for both devices. A gamepad has no H
	// Only once there was such a chest. Enter goes through the three and back to asking.
	if (ALootField* Chests = Round->Loot(); Chests && !bTutorial && (Chests->FullOnes > 0 || Chests->Always != EFullPrize::None))
		Y = Plank(P, "FullChests", 58, Y, 430, bTouch ? FString(TEXT("Full chests")) : FString(TEXT("Full chests: ")) + ALootField::NameOf(Chests->Always), [this, Chests] { Sound(TEXT("ui_click"), 3); Chests->Always = EFullPrize((int32(Chests->Always) + 1) % 4); }, false, Chests->Always == EFullPrize::None ? EPlate::Navy : EPlate::Teal, bTouch ? FString(ALootField::NameOf(Chests->Always)) : FString());
	Y = Plank(P, "Restart", 58, Y, 430, TEXT("Start over"), [this, Lose, Stays, bTutorial]
	{
		FAsk Q;
		if (bTutorial)
		{
			Q.Title = TEXT("Start the tutorial over?"); Q.Lose = Lose; Q.Yes = TEXT("Start over"); Q.No = TEXT("Keep playing");
			// Before the first wave nothing is paid yet, and it's still to come.
			Q.Keep = Round->Wave() > 0 ? FTutorial::Keeps(Me().StartPoints(), TutorialGift()) : FTutorial::Keeps(0, FString());
			Q.OnYes = [this] { LeaveRound(); StartTutorial(); };
			Ask(MoveTemp(Q));
			return;
		}
		Q.Title = TEXT("Start this round over?"); Q.Lose = Lose; Q.Keep = Stays; Q.Yes = TEXT("Start over"); Q.No = TEXT("Keep playing");
		if (Round->Wave() > 0 && !Round->IsEndless() && !Round->FromMoment()) ExplainForfeit(Q);
		Q.OnYes = [this] { LeaveRound(); StartRound(); };
		Ask(MoveTemp(Q));
	});
	if (bTutorial)
	{
		// It's always one press away from the maps. Closing the game keeps it like any other round.
		const bool bOwed = Me().OwesStart();
		Plank(P, "LeaveRound", 58, Y, 430, bOwed ? TEXT("Skip tutorial") : TEXT("Leave tutorial"), [this, Lose, bOwed]
		{
			FAsk Q;
			Q.Title = bOwed ? TEXT("Skip the tutorial?") : TEXT("Leave the tutorial?"); Q.Text = TEXT("You can play it again from the main menu."); Q.Lose = Lose;
			Q.Keep = FTutorial::Keeps(Me().StartPoints(), TutorialGift()); Q.Yes = bOwed ? TEXT("Skip it") : TEXT("Leave"); Q.No = TEXT("Keep playing");
			Q.OnYes = [this] { LeaveTutorial(); };
			Ask(MoveTemp(Q));
		});
	}
	const bool bWaits = CanWait();
	if (!bTutorial) Plank(P, "LeaveRound", 58, Y, 430, bWaits ? TEXT("Save and leave") : TEXT("Leave round"), [this, Lose, Stays, bWaits]
	{
		if (bWaits) { AskSaveAndLeave(); return; }
		FAsk Q;
		Q.Title = TEXT("Leave the tank alone?"); Q.Lose = Lose; Q.Keep = Stays; Q.Yes = TEXT("Leave"); Q.No = TEXT("Keep playing");
		if (Round->Wave() > 0 && !Round->IsEndless() && !Round->FromMoment()) ExplainForfeit(Q);
		Q.OnYes = [this] { LeaveRound(); Open(EMenu::Garage); };
		Ask(MoveTemp(Q));
	});

	Grid.Reset();
	if (bTouch && Fingers::MayF1()) Button(P, "F1", EPlate::Teal, { W - 214, 14 }, { 200, 92 }, TEXT("F1 menu"), 32, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
	// Beside it: how to drive. The keys are the player's own.
	const FVector2f At(bTouch ? 690.f : 548.f, bTouch ? 128.f : 186.f), Size(W - At.X - (bTouch ? 14.f : 34.f), bTouch ? H - 142.f : H - 230);
	P.Plate(EPlate::Rivets, At, Size);
	if (!bTouch) P.Text(TEXT("How to drive this thing"), At + FVector2f(46, 34), EFont::Sign, 34, Mustard);
	const FGameSettings& S = FGameSettings::Get();
	struct FLine { TArray<EAct> Acts; const TCHAR* What; };
	TArray<FLine, TInlineAllocator<13>> Lines = { { { EAct::Go }, TEXT("Go. Hold it in the air to flip") }, { { EAct::Left, EAct::Right }, TEXT("Steer") }, { { EAct::Brake }, TEXT("Brake and reverse") }, { { EAct::Boost }, TEXT("Boost") },
		{ { EAct::Drift }, TEXT("Brake. With steering: drift") }, { { EAct::Trick }, Round->Trick.Exists() ? Round->Trick.Title() : TEXT("The car's trick") }, { { EAct::Build }, TEXT("Build or upgrade towers") }, { { EAct::Wave }, TEXT("Start the next wave") }, { { EAct::Reset }, TEXT("Back on track") }, { { EAct::Camera, EAct::Watch }, TEXT("Camera. Hold: watch surfers") }, { { EAct::Behind }, TEXT("Hold: look behind") }, { { EAct::Item1, EAct::Item2 }, TEXT("Hold: aim. Let go: throw") } };
	const FKeyName Every = FCalmScreen::Key();
	if (FCalmScreen::IsOn() && *(P.bPad ? Every.Pad : Every.Key)) Lines.Add({ {}, TEXT("Hold: show every sign") }); // the only line whose key isn't in the settings
	const float High = FMath::Min(56.f, 326.f / ((Lines.Num() + 1) / 2)); // above "Good to know"
	const float Col = (Size.X - 132) * .5f;
	if (!bTouch) for (int32 i = 0; i < Lines.Num(); ++i)
	{
		const FVector2f R = At + FVector2f(46 + (i % 2) * (Col + 40), 98 + (i / 2) * High);
		float X = Lines[i].Acts.Num() ? 0.f : P.Key(Every, R + FVector2f(0, 6)) + 10;
		for (const EAct A : Lines[i].Acts) { if (P.bPad && A == EAct::Right && S.KeyOf(EAct::Left,true) == S.KeyOf(A,true)) continue; X += P.Key(S.Hint(A), R + FVector2f(X, 6)) + 10; }
		X = FMath::Max(X + 8, 176.f);
		const float Room = Col - X, TW2 = Measure(Lines[i].What, Font(EFont::Bold, 30)).X;
		P.Text(Lines[i].What, R + FVector2f(X, 8), EFont::Bold, FMath::Min(30.f, 30.f * Room / FMath::Max(TW2, 1.f)));
		for (float x = 0; x < Col; x += 9) P.Fill(R + FVector2f(x, High - 3), { 4, 4 }, Hex(0xFBF0D0, .25f), 2);
	}
	// What driving only says in short: who comes next, how the last wave went, and the next boss. Tips fill what's left.
	struct FRow { FString Icon, Text; TArray<TPair<FName, int32>> Coming; };
	TArray<FRow> Rows;
	if (!bTutorial && !Round->IsOver())
	{
		const FWaveInfo* After = SRoundScreens::NextWave(*Round);
		if (After) { const FString Words = SRoundScreens::WaveWords(*Round, *After); Rows.Add({ TEXT("enemy-surfer"), FString::Printf(TEXT("Wave %d"), After->Number) + (Words.IsEmpty() ? TEXT("") : TEXT(": ")) + Words, SRoundScreens::WhoComes(*Round, *After) }); }
		const TArray<TPair<FName, int32>> Bosses = SRoundScreens::BossesIn(Round->AllWaves());
		if (const TPair<FName, int32>* Boss = After ? Bosses.FindByPredicate([After](const TPair<FName, int32>& B) { return B.Value >= After->Number; }) : nullptr)
			Rows.Add({ SRoundScreens::EnemyIcon(Boss->Key), FString::Printf(TEXT("%s in wave %d. "), *FGameData::Get().Enemy(Boss->Key).DisplayName, Boss->Value) + FGameData::Get().Table("boss_tips").Get(Boss->Key).Text("Tip"), {} });
		if (const FString Told = SRoundScreens::StoryWords(*Round); !Told.IsEmpty()) Rows.Add({ TEXT("tank-face-calm"), TEXT("Last wave: ") + Told, {} });
	}
	P.Text(Rows.Num() ? TEXT("What's coming") : TEXT("Good to know"), At + FVector2f(46, bTouch ? 30 : 440), EFont::Sign, bTouch ? 42 : 34, Mustard);
	const FString RepairTip = FString::Printf(TEXT("The tank's garage fixes your car. Wait %d s between visits."), FMath::RoundToInt(Round->Rule("RepairCooldown")));
	const TPair<const TCHAR*, const TCHAR*> Tips[] = { { TEXT("air-time"), TEXT("Land a trick to fill your boost. Bigger tricks fill more.") }, { TEXT("driver-tina-torque"), *RepairTip }, { TEXT("garage-bolt"), FTutorial::Is(Round) ? TEXT("Losing costs nothing here. The maps wait in the main menu.") : TEXT("Every cleared wave pays garage points, even when you lose.") } };
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2f T = At + FVector2f(46, 500 + i * 104);
		if (bTouch)
		{
			// Three tall fields, so the words can stay big.
			const bool bCarries = Round->Arms() && Round->Arms()->Load.Weapons.Num();
			const float Tall = (Size.Y - (bCarries ? 214.f : 116.f)) / 3.f;
			if (bCarries && !i) PhoneCarries(P, At + FVector2f(24, Size.Y - 112.f), Size.X - 48.f);
			const FVector2f F = At + FVector2f(24, 100 + i * Tall), Box(Size.X - 48, Tall - 14);
			P.Fill(F, Box, NavyLight, 12);
			const bool bRow = Rows.IsValidIndex(i);
			P.Image(bRow ? Rows[i].Icon : FString(Tips[i].Key), F + FVector2f(14, 14), { 84, 84 });
			const float Down = P.Wrapped(bRow ? Rows[i].Text : FString(Tips[i].Value), F + FVector2f(114, 14), Box.X - 134, EFont::Bold, 31, Cream, 1.14f);
			if (bRow && Rows[i].Coming.Num() && Down < Tall - 90.f) SRoundScreens::Chips(P, F + FVector2f(114, Tall - 14 - 66), Rows[i].Coming, 52.f, 32.f, 22.f);
			continue;
		}
		P.Fill(T, { Size.X - 92, 90 }, NavyLight, 12);
		if (!Rows.IsValidIndex(i))
		{
			P.Image(Tips[i].Key, T + FVector2f(22, 8), { 74, 74 });
			P.Text(Tips[i].Value, T + FVector2f(118, 26), EFont::Bold, 30);
			continue;
		}
		const FRow& R = Rows[i];
		P.Image(R.Icon, T + FVector2f(22, 8), { 74, 74 });
		const float Right = R.Coming.Num() ? SRoundScreens::Chips(P.Faded(0.f), { 0, 0 }, R.Coming, 52.f, 32.f, 22.f) + 30.f : 0.f, Free = Size.X - 92 - 118 - 30 - Right;
		if (Right > 0.f) SRoundScreens::Chips(P, T + FVector2f(Size.X - 92 - Right, 19), R.Coming, 52.f, 32.f, 22.f);
		P.Text(R.Text, T + FVector2f(118, 26), EFont::Bold, FMath::Min(30.f, 30.f * Free / FMath::Max(Measure(R.Text, Font(EFont::Bold, 30)).X, 1.f)));
	}
}

// ---------------------------------------------------------------- the end of a round

void SMenuScreens::Result(FPainter& P)
{
	const FKeyName KeyHome = FGameSettings::Get().Hint(EAct::Back);
	if (Round->IsEndless()) ResultEndless(P); else if (Last.bWon) ResultWon(P); else ResultLost(P);
	// Not before "Try again" is there, or the duck would sit down here and Enter would lead away.
	if (!ResultReady()) return;
	const FVector2f At(Last.bWon && !Round->IsEndless() ? W - 326 : 30, 28);
	Button(P, "Home", EPlate::Cream, At, { 296, 66 }, TEXT("Main menu"), 26, [this] { Sound(TEXT("ui_back"), 2); Open(EMenu::Title); }, &KeyHome, true, true);
}

/** What the car carries, in one row: the weapons, the effects, and how far each is. */
void SMenuScreens::PhoneCarries(FPainter& P, FVector2f At, float Wide, FName Star)
{
	const FLoadout& Load = Round->Arms()->Load;
	const float Cell = Wide / 12.f, Box = Cell - 8.f;
	for (int32 i = 0; i < 12; ++i)
	{
		const TArray<FCarried>& Of = i < 6 ? Load.Weapons : Load.Effects;
		const FVector2f A = At + FVector2f(i * Cell + (i < 6 ? 0.f : 8.f), 0);
		const bool bStar = !Star.IsNone() && Of.IsValidIndex(i % 6) && Of[i % 6].Name == Star;
		P.Outlined(A, { Box, 92 }, Ink, 10, bStar ? 4.f : 0.f, bStar ? Mustard : Ink);
		if (!Of.IsValidIndex(i % 6)) continue;
		const FCarried& C = Of[i % 6];
		const float S = FMath::Min(Box - 6.f, 62.f);
		P.Image(FLootScreen::Icon(C.Name), A + FVector2f((Box - S) * .5f, 2), { S, S });
		P.Text(FString::FromInt(C.Level), A + FVector2f(Box * .5f, 58), EFont::Black, 28, C.bEvolved ? Mustard : Cream, EAlign::Center, 3);
	}
}

/** The six weapons and effects you ended up with, and which weapon did the most. */
void SMenuScreens::Found(FPainter& P, FVector2f At, bool bBelow)
{
	const AArsenal* Arms = Round->Arms();
	if (!Arms || (Fingers::Used() && !bBelow)) return; // no room for it on a phone
	FLootScreen::Slots(P, *Round, At.X + 544.f, At.Y + 206.f, Now);
	float Sum = 0.f, Most = 0.f; FName Best;
	for (const TPair<FName, float>& D : Arms->Dealt) { Sum += D.Value; if (D.Value > Most && Arms->Load.Weapon(D.Key)) { Most = D.Value; Best = D.Key; } } // ramming counts for the total, but isn't a weapon
	const FWeaponInfo* Info = Arms->Load.Weapon(Best);
	if (!Info || Most <= 0.f) return;
	if (!bBelow && !Round->WholeRound().Best.IsNone()) return; // the sign above already names what helped most
	const FVector2f T = bBelow ? At + FVector2f(0, 190) : At - FVector2f(344, 0), Size = bBelow ? FVector2f(516, 116) : FVector2f(332, 178);
	P.Plate(EPlate::Navy, T, Size);
	P.Image(FLootScreen::Icon(Best), T + (bBelow ? FVector2f(20, 16) : FVector2f(20, 14)), { 84, 84 });
	const float Room = Size.X - 140.f, NW = Measure(Info->DisplayName, Font(EFont::Sign, 28)).X;
	P.Text(TEXT("Did the most"), T + FVector2f(120, 18), EFont::Bold, 26);
	P.Text(Info->DisplayName, T + FVector2f(120, 52), EFont::Sign, FMath::Min(28.f, 28.f * Room / FMath::Max(NW, 1.f)), Mustard);
	if (!bBelow) P.Wrapped(FString::Printf(TEXT("%d%% of your car's damage"), FMath::RoundToInt(Most / Sum * 100.f)), T + FVector2f(24, 112), Size.X - 48.f, EFont::Bold, 26);
}

float SMenuScreens::Thrown(const FPainter& P, FVector2f At, float Width) const
{
	const int32 Hits = Round->News.ItemHits;
	return Hits > 0 ? Dotted(P, At, Width, TEXT("Grandpa and the goat"), Few(Hits, TEXT("hit"), TEXT("hits"))) : 0.f;
}

void SMenuScreens::ResultWon(FPainter& P)
{
	const float T = Now - PageAt;
	float Y, An; Drop(T / .75f, Y, An);
	const FPainter S = P.Group({ W * .5f - 488, -14 + Y }, { 976, 206 }, 1, An, { .5f, -1.1f });
	S.Rope(120, 0); S.Rope(838, 0); S.Plate(EPlate::Rivets, { 0, 0 }, { 976, 206 });
	S.Text(Last.bShort ? TEXT("TUTORIAL DONE!") : TEXT("THE TANK LIVES!"), { 488, 24 }, EFont::Sign, 92, Mustard, EAlign::Center);
	S.Text(FString::Printf(TEXT("Won on %s. All %d waves sent home soaking wet"), *Round->DifficultyInfo().DisplayName, Last.Waves), { 488, 138 }, EFont::Bold, 34, Cream, EAlign::Center);
	P.Layer = S.Layer;

	const FDifficultyInfo& D = Round->DifficultyInfo();
	const bool bShort = Last.bShort; // the tutorial, see Tutorial.h
	if (const float A = EaseOut((T - .5f) / .35f); A > 0.f)
	{
		const FPainter Q = P.Faded(A); const FVector2f At(40, 232 + (1 - A) * 60);
		Q.Plate(EPlate::Navy, At, { 560, 486.f });
		FVector2f L = At + FVector2f(32, 20);
		L.Y += Dotted(Q, L, 496, TEXT("Surfers wiped out"), Number(Last.Kills));
		L.Y += Dotted(Q, L, 496, TEXT("Water saved"), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Round->TankShare() * 100)));
		L.Y += Dotted(Q, L, 496, TEXT("Your time"), ClockOf(Last.Seconds));
		L.Y += Dotted(Q, L, 496, D.DisplayName + TEXT(" difficulty"), FString::Printf(TEXT("×%s"), *FString::SanitizeFloat(D.GaragePoints, 0)));
		const int32 Shown = FMath::RoundToInt(Pay.Points * FMath::Clamp((T - .7f) / .9f, 0.f, 1.f));
		Q.Text(TEXT("Garage points"), L + FVector2f(0, 18), EFont::Sign, 30);
		Q.Text(TEXT("+") + Number(Shown), L + FVector2f(436, 4), EFont::Black, 54, Mustard, EAlign::Right); Bolt(Q, L + FVector2f(446, 12), 50);
		// The tutorial brings no star, and four empty ones right after a win look like something went wrong.
		if (bShort) Q.Text(Pay.Points > 0 ? TEXT("The maps are where you win stars.") : TEXT("The tutorial pays only once."), L + FVector2f(248, 106), EFont::Bold, 28, Cream, EAlign::Center);
		else StarRow(Q, L + FVector2f(248, 108), 56, Pay.Stars, Pay.StarsBefore, T - .6f);
		FPainter R = P.Faded(A);
		Found(R, { W - 556, 232 + (1 - A) * 60 }, true);
		// Between the garage and the two cards there is room for one line. After the tutorial it stands where the garage button would be.
		const float HitsY = (bShort ? 560.f : 658.f) + (1 - A) * 60;
		if (Round->News.ItemHits > 0) { R.Plate(EPlate::Navy, { W - 556, HitsY }, { 516, 74 }); Thrown(R, { W - 532, HitsY + 6 }, 468); }
		// What the new stars opened, right under the title.
		TArray<FString> Wins = FTankHats::NewLines();
		for (const FName U : Pay.Opened) Wins.Add(OpensText(U));
		if (const float B = EaseOut((T - .5f) / .35f); Wins.Num() && B > 0.f)
		{
			const FPainter O = P.Faded(B);
			// The duck on the left action reaches 69 px above the card. Leave it room even
			// when a first win pays several towers, a race and another slot at once.
			const float Step = FMath::Min(90.f, (H - 428.f - 214.f) / Wins.Num());
			const float Height = Step - 14.f;
			float Down = 214 + (1 - B) * 30;
			for (const FString& Line : Wins)
			{
				// Between the two signs at the sides there is room for this much.
				const float Px = FMath::Min(FMath::Min(32.f, Height * .56f), 32.f * (W - 1368.f) / FMath::Max(Measure(Line, Font(EFont::Sign, 32)).X, 1.f));
				const float SW = Measure(Line, Font(EFont::Sign, Px)).X, Left = (W - SW) * .5f, Mid = Down + Height * .5f;
				O.Plate(EPlate::Mustard, { Left - 62, Down }, { SW + 124, Height });
				O.Star({ Left - 26, Mid }, FMath::Min(21.f, Height * .32f), Cream);
				O.Text(Line, { Left + 14, Mid - Px * .66f }, EFont::Sign, Px, Ink);
				Down += Step;
			}
			P.Layer = O.Layer;
		}
		P.Layer = FMath::Max(P.Layer, FMath::Max(Q.Layer, R.Layer));
	}

	// Left: onward. Right: something to spend the points on, or once more.
	static const FName Order[] = { "Easy", "Medium", "Hard" };
	const int32 I = FMath::Max(MakeArrayView(Order).Find(Last.Difficulty), 0);
	const bool bHardest = I == 2;
	const FDifficultyInfo* Harder = FGameData::Get().Difficulties.Find(Order[FMath::Min(I + 1, 2)]);
	const FGarageOffer Offer = Me().Cheapest(Pick.Car);
	const int32 Can = Me().CanAfford(Pick.Car);
	struct FCard { EPlate Kind; const TCHAR* Shot; FString Title, What, Go; FKeyName K; TFunction<void()> Act; };
	// The next map that a race from here opens, and that isn't open yet
	FName Onward;
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows)
		if (const FName To = R.Name("Unlocks"); Onward.IsNone() && R.Name("Kind") == "Race" && R.Name("OpensWith") == Round->MapName() && FMenuHooks::Races(To) && Me().IsRaceOpen(To) && !Me().Owns("Map", To)) Onward = To;
	const bool bRace = !Onward.IsNone();
	const bool bReplay = !Harder || bHardest || (Pay.Stars & (1 << (I + 1)));
	// One of these two begins from nothing and the other goes on, and both have to say so: towers that are gone without a word feel like a mistake.
	const FString Goal = (bReplay
		? FString::Printf(TEXT("%d of %d stars. Can you save more water?"), Me().Stars(), UProfile::MostStars())
		: FString::Printf(TEXT("%d of %d stars. Win on %s for another one."), Me().Stars(), UProfile::MostStars(), *Harder->DisplayName)) + TEXT(" A new round, so you build new towers.");
	// After the tutorial there is no race and no endless: the player's own map is next, and the garage has its first points.
	const FMenuPick& Own = Me().Loadout();
	const FString OwnLevel = FGameData::Get().LevelName(Own.Difficulty);
	// Only the first payout leads through the garage to map setup. Replays keep their usual way back.
	const bool bFirstWin = bShort && (FFirstHour::bPreviewTutorialWin || (Me().IsGentle() && (Pay.Points || Pay.Opened.Num())));
	const int32 OwnWaves = bShort ? FGameData::Get().Waves(ARoundGame::WaveList(Own.Map), Own.Map).Num() : 0;
	const FCard Cards[2] = {
		bShort
			? FCard{ EPlate::Red, TEXT("late"), TEXT("Now play ") + MapInWords(Own.Map), bFirstWin ? FString::Printf(TEXT("%d waves on %s. Pick a map to change difficulty or swap towers."), OwnWaves, *OwnLevel) : FString::Printf(TEXT("All %d waves on %s. It's a new round, so you build new towers."), OwnWaves, *OwnLevel), TEXT("Start on ") + OwnLevel, FGameSettings::Get().FirstResult(), [this] { StartOwnRound(); } }
		: bRace
			? FCard{ EPlate::Red, TEXT("race-start"), TEXT("Race to ") + MapInWords(Onward), FString(TEXT("Finish first to open the map. ")) + RaceTip(Onward), TEXT("Race now"), FGameSettings::Get().FirstResult(), [this, Onward] { Open(EMenu::None); FMenuHooks::Race(Round->GetWorld(), Onward); } }
			: FCard{ EPlate::Red, TEXT("late"), bHardest ? FString(TEXT("Hard, once more")) : (bReplay ? TEXT("Replay ") : TEXT("Now try ")) + (Harder ? Harder->DisplayName : FString()), Goal, TEXT("Bring it on"), FGameSettings::Get().FirstResult(),
				[this, To = Order[FMath::Min(I + 1, 2)]] { Pick.Difficulty = To; StartRound(); } },
		bShort
			? FCard{ EPlate::Teal, TEXT("buggy-side"), TEXT("Upgrade your car"), bFirstWin ? TEXT("Spend points on parts. They stay on this car between rounds.") : TEXT("Choose your car and driver or spend points on upgrades."), TEXT("To the garage"), FGameSettings::Get().Hint(EAct::Result2), [this, bFirstWin]
				{
					Sound(TEXT("ui_click"), 3);
					if (bFirstWin) { Pick = Me().Loadout(); ShowMap(Pick.Map); ShownRace = Racing = NAME_None; }
					Open(EMenu::Garage);
					if (bFirstWin) GarageFrom = EMenu::Map;
				} }
		: FCard{ EPlate::Teal, TEXT("attack"), TEXT("Go on in Endless"), FString(TEXT("You keep your car, weapons and all towers. Your win is safe. ")) + (Me().StarsOn(Round->MapName()) & 8 ? FString::Printf(TEXT("Your record: %s extra waves."), *Number(Me().BestExtra(Round->MapName()))) : FString(TEXT("Five more waves bring a star."))), TEXT("Keep going"), FGameSettings::Get().Hint(EAct::Result2), [this] { Stay(); } } };
	// The garage is always one key away, and glows when there is something to buy. After the tutorial the second card leads there already.
	if (T > 1.1f && !bShort)
	{
		const FKeyName KeyGarage = FGameSettings::Get().Hint(EAct::Result3);
		Button(P, "Third", Can > 0 ? EPlate::Mustard : EPlate::Cream, { W - 556, 560 }, { 516, 92 }, Can > 0 && Offer.Level ? FString::Printf(TEXT("Garage: %s %d"), *FSpelled::Of(Offer.Part), Offer.Level) : FString(TEXT("Garage")), 32, [this] { Sound(TEXT("ui_click"), 3); Open(EMenu::Garage); }, &KeyGarage);
	}
	// The tutorial was on Easy and the map isn't, so another difficulty is one key away too. Below the line about what was thrown.
	if (T > 1.1f && bShort)
	{
		const FKeyName KeyLevel = FGameSettings::Get().Hint(EAct::Result3);
		Button(P, "Third", EPlate::Cream, { W - 556, 644 }, { 516, 82 }, TEXT("Pick a map"), 32, [this] { Pick = Me().Loadout(); ShowMap(Pick.Map); ShownRace = NAME_None; Sound(TEXT("ui_click"), 3); Open(EMenu::Map); Spots.Focus(LastLevel()); }, &KeyLevel);
	}
	const float Cw = (W - 80 - 32) * .5f;
	for (int32 i = 0; i < 2; ++i)
	{
		const float B = EaseOut((T - .75f - i * .13f) / .35f);
		if (B <= 0.f) continue;
		const FName Id = i ? FName("Second") : FName("First");
		const FVector2f At(40 + i * (Cw + 32), H - 340 + (1 - B) * 60), Size(Cw, 300);
		const FPainter Q = P.Faded(B);
		if (On(Id)) Q.FocusRing(At, Size);
		Q.Plate(Cards[i].Kind, At, Size);
		// The pictures are wider than the frame, so only their middle shows.
		Q.Fill(At + FVector2f(10, 10), { 348, 280 }, Ink, 11);
		{
			static TMap<FString, TSharedPtr<FSlateBrush>> Shots;
			TSharedPtr<FSlateBrush>& Shot = Shots.FindOrAdd(Cards[i].Shot);
			if (!Shot) { Shot = MakeShared<FSlateBrush>(PictureToKeep(Cards[i].Shot)); Shot->SetUVRegion(FBox2f(FVector2f(.11f, 0), FVector2f(.89f, 1))); }
			FSlateDrawElement::MakeBox(Q.Out, ++Q.Layer, Q.Geo.ToPaintGeometry(FVector2f(340, 272), FSlateLayoutTransform(At + FVector2f(14, 14))), Shot.Get(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, Q.Fade));
		}
		const float TW = Measure(Cards[i].Title, Font(EFont::Sign, 42)).X;
		Q.Text(Cards[i].Title, At + FVector2f(384, 26), EFont::Sign, FMath::Min(42.f, 42.f * (Cw - 410) / FMath::Max(TW, 1.f)));
		Q.Wrapped(Cards[i].What, At + FVector2f(384, 88), Cw - 410, EFont::Bold, 29);
		// The usual accept button only activates the focused card. A separate shortcut always works.
		const bool ShowKey = !P.bPad || i || On(Id) || FGameSettings::Get().KeyOf(EAct::Result1,true).IsValid();
		const float KeyRoom = ShowKey ? 14 + Q.Key(Cards[i].K, At + FVector2f(384, 226)) : 0.f;
		Q.Text(Cards[i].Go, At + FVector2f(384 + KeyRoom, 230), EFont::ExtraBold, 28);
		P.Layer = Q.Layer;
		Add(Id, At, Size, Cards[i].Act, false, .8f); // the stars are on the left
	}
}

void SMenuScreens::SkipToEndless()
{
	if (!Round || Round->IsEndless() || FTutorial::Is(Round) || (IsOpen() && Page != EMenu::Result)) return;
	// The win pays, also when a lost round was just paid out. And nothing starts while somebody builds.
	if (Round->GetPhase() != ERoundPhase::Won) { Round->SetBuilding(false); bPaidOut = false; Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); RoundClock::SendHome(*Round->Crowd()); Round->CheckEnd(); }
	Watch(0.f); // pays for the win
	Stay();
}

void SMenuScreens::Stay()
{
	Sound(TEXT("ui_click"), 3);
	Open(EMenu::None);
	bPaidOut = false;
	Round->KeepGoing();
}

FString SMenuScreens::OpensText(FName Unlock, bool bInSentence) const
{
	const FDataRow& R = FGameData::Get().Table("unlocks").Get(Unlock);
	if (R.Name("Kind") == "TowerSpot")
	{
		// One more kind of tower to bring. The row's Unlocks is the number of the spot.
		static const TCHAR* const Nth[] = { TEXT("a second"), TEXT("a third"), TEXT("a fourth"), TEXT("a fifth"), TEXT("a sixth"), TEXT("a seventh"), TEXT("an eighth"), TEXT("a ninth"), TEXT("a tenth"), TEXT("an eleventh"), TEXT("a twelfth") };
		const int32 N = R.Int("Unlocks");
		const FString Which = N >= 2 && N <= 12 ? FString(Nth[N - 2]) : FString(TEXT("one more"));
		return bInSentence ? Which + TEXT(" kind of tower to bring") : TEXT("Bring ") + Which + TEXT(" kind of tower");
	}
	const FString Tower = R.Name("Kind") == "Tower" ? FGameData::Get().Table("towers").Get(R.Name("Unlocks")).Text("DisplayName") : FString();
	// In a sentence the names need a word beside them: nobody new knows that Sublet is a tower.
	if (!Tower.IsEmpty()) return (!bInSentence ? TEXT("New tower: ") : Tower.Contains(TEXT("tower")) ? TEXT("the ") : TEXT("the tower ")) + Tower + (UProfile::InGame("Tower", R.Name("Unlocks")) ? TEXT("") : TEXT(", coming soon"));
	return (bInSentence ? TEXT("the race to ") : TEXT("The race to ")) + MapInWords(R.Name("Unlocks")) + (!FMenuHooks::Races(R.Name("Unlocks")) ? TEXT(", coming soon") : bInSentence ? TEXT("") : TEXT(" is open"));
}

void SMenuScreens::StarRow(const FPainter& P, FVector2f At, float Size, int32 Has, int32 Had, float T) const
{
	static const TCHAR* Names[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Endless") };
	const float NamePx = Fingers::Used() ? FMath::Max(Size * .36f, 25.f) : Size * .36f;
	int32 New = 0;
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector2f C(At.X + (i - 1.5f) * Size * 2.f, At.Y);
		const bool bHas = Has >> i & 1, bNew = bHas && Had >= 0 && !(Had >> i & 1);
		P.Star(C, Size * .56f, Hex(0x0E1B28, .75f));
		float K = 1.f, Turn = 0.f;
		if (bNew)
		{
			const float N = T - .45f * New++;
			if (N <= 0.f) { P.Text(Names[i], C + FVector2f(0, Size * .62f), EFont::ExtraBold, NamePx, Hex(0xFBF0D0, .6f), EAlign::Center); continue; }
			K = FGameSettings::Live.bCalm ? 1.f : 1.f + 1.4f * FMath::Square(1.f - FMath::Min(N / .22f, 1.f)); Turn = (1.f - FMath::Min(N / .3f, 1.f)) * 90.f;
			if (LastStar < New) { LastStar = New; SMenuScreens* My = const_cast<SMenuScreens*>(this); My->Sound(TEXT("pick_difficulty"), 3, FMath::Min(New, 3)); My->Confetti({ W * .5f, H * .3f }, 18); }
		}
		if (bHas) P.Star(C, Size * .5f * K, Mustard, Turn);
		P.Text(Names[i], C + FVector2f(0, Size * .62f), EFont::ExtraBold, NamePx, bHas ? Cream : Hex(0xFBF0D0, .6f), EAlign::Center);
	}
}

/** Endless always ends in a wreck or a burst tank, so this one is a cheer and not a loss. */
void SMenuScreens::ResultEndless(FPainter& P)
{
	const float T = Now - PageAt;
	const int32 Extra = Round->ExtraCleared();
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .42f * FMath::Min(T * 3.f, 1.f)));
	P.Image(TEXT("tank-3"), { -190, H + 60 - 702 }, { 1420, 702 });
	float Y, An; Drop(T / .75f, Y, An);
	const FVector2f At(W - 920, 56);
	const FPainter S = P.Group(At + FVector2f(0, Y), { 860, 806 }, 1, An, { .5f, -.25f });
	S.Rope(130, 0); S.Rope(712, 0); S.Plate(EPlate::Navy, { 0, 0 }, { 860, 806 });
	S.Text(TEXT("WHAT A TIDE!"), { 430, 36 }, EFont::Sign, 84, Mustard, EAlign::Center);
	S.Text(Extra ? FString::Printf(TEXT("%s past the end. Your win is safe."), *Few(Extra, TEXT("wave"), TEXT("waves"))) : FString(TEXT("Your win is safe.")), { 430, 158 }, EFont::Bold, 34, Cream, EAlign::Center);
	float L = 226;
	L += Dotted(S, { 50, L }, 760, TEXT("Surfers wiped out"), Number(Last.Kills));
	L += Dotted(S, { 50, L }, 760, TEXT("Extra waves"), Number(Extra) + (Pay.bBestWave && Extra ? TEXT(", your record") : TEXT("")));
	L += Thrown(S, { 50, L }, 760);
	S.Text(TEXT("On top of your win"), { 50, L + 18 }, EFont::Sign, 30);
	S.Text(TEXT("+") + Number(FMath::RoundToInt(Pay.Points * FMath::Clamp((T - .7f) / .7f, 0.f, 1.f))), { 750, L + 4 }, EFont::Black, 54, Mustard, EAlign::Right); Bolt(S, { 760, L + 12 }, 50);
	StarRow(S, { 430, L + 140 }, 62, Pay.Stars, Pay.StarsBefore, T - 1.1f);
	TArray<FString> Rewards = FTankHats::NewLines();
	for (const FName Unlock : Pay.Opened) Rewards.Add(OpensText(Unlock));
	for (int32 i = 0; i < Rewards.Num(); ++i)
	{
		const float Px = FMath::Min(32.f, 32.f * 420.f / FMath::Max(Measure(Rewards[i], Font(EFont::Sign, 32)).X, 1.f));
		P.Text(Rewards[i], { 52, 124.f + i * 54.f }, EFont::Sign, Px, Mustard, EAlign::Left, 5);
	}
	P.Layer = S.Layer;
	if (T < .5f) return;
	Found(P, { W - 576, 884 }, false);
	const float By = 686;
	Button(P, "First", EPlate::Mustard, At + FVector2f(50, By), { 370, 92 }, TEXT("Play again"), 30, [this] { StartRound(); });
	Button(P, "Second", Me().CanAfford(Pick.Car) > 0 ? EPlate::Teal : EPlate::Cream, At + FVector2f(440, By), { 370, 92 }, TEXT("Garage"), 30, [this] { Sound(TEXT("ui_click"), 3); Open(EMenu::Garage); });
}

void SMenuScreens::ResultLost(FPainter& P)
{
	const float T = Now - PageAt;
	const bool bCar = Round->LostByCar(), bCalm = FGameSettings::Live.bCalm;
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .42f * FMath::Min(T * 3.f, 1.f)));
	const float R = EaseOut(T / .5f);
	if (bCar)
	{
		for (int32 i = 0; i < 3; ++i) { const float A = bCalm ? .4f : FMath::Frac(Now / 2.4 + i / 3.); P.Circle({ 330.f + i * 170, H - 480 - A * 420 }, (70 + 25 * i) * (.4f + A * 1.3f), Hex(0x33424F, .8f * (1 - A))); }
		// The same driver and car as the round, including a test drive or a continued game.
		const FPainter Wreck = P.Group({ 74, H - 730 + (1 - R) * 60 }, { 850, 650 }, 1.f, 172.f);
		const FVector2f Room(850, 650);
		const float Half = TitleCar.PairSize(Room, false).Y * .5f;
		if (TitleCar.DrawPair(Wreck, { 425, 325 + Half }, Room)) P.Layer = Wreck.Layer;
		else if (Round->Car() && Round->Car()->Model().Name == "Buggy")
			P.Image(TEXT("buggy"), { 60, H - 30 - 769 + (1 - R) * 60 }, { 900, 769 }, FLinearColor::White, 172);
	}
	else P.Image(TEXT("tank-3"), { -190, H + 60 - 702 + (1 - R) * 60 }, { 1420, 702 });

	// Early gifts and queued unlocks also arrive on a loss. Leave the tip and buttons in place.
	float RewardY = 124.f;
	TArray<FString> Rewards = FTankHats::NewLines();
	for (const FName Unlock : Pay.Opened) Rewards.Add(OpensText(Unlock));
	for (const FString& Line : Rewards)
	{
		const float Px = FMath::Min(34.f, 34.f * 760.f / FMath::Max(Measure(Line, Font(EFont::Sign, 34)).X, 1.f));
		P.Text(Line, { 52, RewardY }, EFont::Sign, Px, Mustard, EAlign::Left, 5);
		RewardY += 54.f;
	}

	const FGarageOffer Offer = Me().Cheapest(Pick.Car);
	const int32 Can = Me().CanAfford(Pick.Car);
	float Y, An; Drop(T / .75f, Y, An);
	const FWaveStory Story = Round->WholeRound();
	const float More = !Story.Worst.IsNone() && !Story.Best.IsNone() ? 68.f : 0.f;
	const FVector2f At(W - 920, More ? 28 : 56);
	const FPainter S = P.Group(At + FVector2f(0, Y), { 860, 806 + More }, 1, An, { .5f, -.25f });
	S.Rope(130, 0); S.Rope(712, 0); S.Plate(EPlate::Navy, { 0, 0 }, { 860, 806 + More });
	for (const FVector2f& O : { FVector2f(-6, 0), FVector2f(6, 0), FVector2f(0, -6), FVector2f(0, 6), FVector2f(-4, -4), FVector2f(4, 4), FVector2f(-4, 4), FVector2f(4, -4) }) S.Text(TEXT("WIPEOUT!"), FVector2f(50, 30) + O, EFont::Sign, 108, Cream);
	S.Text(TEXT("WIPEOUT!"), { 50, 30 }, EFont::Sign, 108, Red);
	const FString Why = bCar ? FString::Printf(TEXT("Your car got wrecked on wave %d of %d, on %s."), Round->Wave(), Last.Waves, *Round->DifficultyInfo().DisplayName) : FString::Printf(TEXT("The tank burst on wave %d of %d, on %s."), Round->Wave(), Last.Waves, *Round->DifficultyInfo().DisplayName);
	float L = 168 + S.Wrapped(Why, { 50, 168 }, 764, EFont::Sign, FMath::Min(36.f, 36.f * 750.f / FMath::Max(Measure(Why, Font(EFont::Sign, 36)).X, 1.f))) + 14;
	if (Story.Worst.IsNone() && Story.Best.IsNone()) L += Dotted(S, { 50, L }, 760, TEXT("Surfers wiped out"), Number(Last.Kills));
	L += Dotted(S, { 50, L }, 760, TEXT("Waves cleared"), FString::FromInt(Last.Cleared) + (Pay.bBestWave && Last.Cleared > 0 ? TEXT(", your best") : TEXT("")));
	// Where it went wrong and what worked, because this is where people decide what to do differently.
	if (!Story.Worst.IsNone()) L += Dotted(S, { 50, L }, 760, TEXT("Hurt the tank most"), FString::Printf(TEXT("%s, %d%%"), *SRoundScreens::Many(Story.Worst), FMath::RoundToInt(Story.WorstShare * 100)));
	if (!Story.Best.IsNone()) L += Dotted(S, { 50, L }, 760, TEXT("Helped you most"), FString::Printf(TEXT("%s, %d%%"), *Round->NameOf(Story), FMath::RoundToInt(Story.BestShare * 100)));
	L += Thrown(S, { 50, L }, 760);
	S.Text(TEXT("You keep"), { 50, L + 18 }, EFont::Sign, 30);
	S.Text(TEXT("+") + Number(FMath::RoundToInt(Pay.Points * FMath::Clamp((T - .7f) / .7f, 0.f, 1.f))), { 750, L + 4 }, EFont::Black, 54, Mustard, EAlign::Right); Bolt(S, { 760, L + 12 }, 50);
	L += 84;
	// What the points are good for, so the next round starts in your head right here.
	S.Fill({ 50, L }, { 760, 116 }, Ink, 12);
	// A new start that keeps losing above Easy is told, as one of the choices, that Easy is one click away. See FirstHour.h.
	const bool bPractice = Round->FromMoment();
	const bool bEasy = !bPractice && Me().OffersEasy() && Last.Difficulty != "Easy";
	const float EasyAt = L;
	if (bEasy) Me().SawEasyTip();
	const bool bFinish = !bPractice && !bEasy && Me().OffersFinishTip(); // in the place of the usual tip, so there is never more to read
	if (bFinish) Me().SawFinishTip();
	const bool bTip = !Offer.Level || Pay.Points == 0;
	FString Picture;
	if (bFinish)
	{
		// The weapon that got the farthest is the one to finish.
		int32 Best = 0;
		for (const FCarried& C : Round->Arms()->Load.Weapons) if (C.Level > Best) { Best = C.Level; Picture = FLootScreen::Icon(C.Name); }
	}
	S.Image(bFinish ? *Picture : bTip ? (bCar ? TEXT("driver-tina-torque") : TEXT("enemy-surfer")) : *(FString(TEXT("part-")) + Offer.Part.ToString().ToLower()), { 66, L + 16 }, { 84, 84 });
	const FString Tip = bFinish ? FFirstHour::FinishText() : !bTip && Can > 0 ? FString::Printf(TEXT("You can afford %s %d in the garage."), *FSpelled::Of(Offer.Part), Offer.Level)
		: !bTip ? FString::Printf(TEXT("%s more points buy %s %d in the garage."), *Number(Offer.Cost - Me().Points()), *FSpelled::Of(Offer.Part), Offer.Level)
		: bCar ? FString::Printf(TEXT("Drive through the tank's garage for repairs. It resets in %d s."), FMath::RoundToInt(Round->Rule("RepairCooldown"))) : FString(TEXT("When a new road opens, keep some XP for a tower there."));
	if (bEasy) S.Wrapped(FFirstHour::TipText(), { 170, L + 24 }, 356, EFont::Bold, 24);
	else S.Wrapped(Tip, { 170, L + 22 }, 620, EFont::Bold, 28);
	L += 182; // room for the duck
	const struct { FName Id; FString Text; EPlate Kind; float X, Wide; TFunction<void()> Act; } Row[3] = {
		{ "First", TEXT("Try again"), EPlate::Mustard, 50, 246, [this] { if (Last.bShort) StartTutorial(); else StartRound(); } },
		// Losing the tutorial never keeps anybody from the maps.
		{ "Second", Last.bShort ? TEXT("Pick a map") : TEXT("Change towers"), EPlate::Cream, 330, 270, [this] { Sound(TEXT("ui_click"), 3); Open(Last.bShort ? EMenu::Map : EMenu::Towers); } },
		{ "Third", TEXT("Garage"), Can > 0 ? EPlate::Teal : EPlate::Cream, 618, 192, [this] { Sound(TEXT("ui_click"), 3); Open(EMenu::Garage); } } };
	P.Layer = S.Layer;
	if (T < .5f) return;
	const FPainter Small = P.Group({ 0, 0 }, { W, H }, More ? .85f : 1.f, 0.f, { 1, 1 });
	{ FPainter G = Small; Found(G, { W - 576, 884 }, false); P.Layer = G.Layer; }
	for (const auto& B : Row) Button(P, B.Id, B.Kind, At + FVector2f(B.X, L), { B.Wide, 92 }, B.Text, 27, B.Act);
	// One click starts the same round on Easy. "Try again" stays the button Enter presses, and the difficulty stays as picked for anybody who doesn't take it.
	if (bEasy) Button(P, "Easy", EPlate::Teal, At + FVector2f(546, EasyAt + 14), { 252, 88 }, TEXT("Try it on Easy"), 27, [this] { Pick.Difficulty = "Easy"; StartRound(); });
}
