// "Continue" on the title, "Save and leave" in the pause menu, and the F1 page about it. The saving itself is in RoundSave.cpp.
#include "MenuScreens.h"
#include "RoundGame.h"

// Empty until docs/round-save/hooks.patch is in.
#if defined(WB_ROUND_SAVE)

#include "Engine/World.h"
#include "GameData.h"
#include "FirstHour.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuWay.h"
#include "RoundOfWeek.h"
#include "PhoneApp.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RoundController.h"
#include "RoundSave.h"
#include "SaveWriter.h"
#include "TankHats.h"
#include "TunePanel.h"
#include "Tutorial.h"

using namespace Sign;

namespace
{
	/** What waits: "Sunbreak Cay, wave 9", "Tutorial, wave 3", or an interrupted race ("Salt Rush, race"). */
	bool TutorialWaits() { return FRoundSave::Get().Word(TEXT("mode")) == FFirstHour::Waves(); }
	FString SavedRoundWaits()
	{
		return (TutorialWaits() ? FString(TEXT("Tutorial")) : SMenuScreens::MapTitle(FRoundSave::Get().Word(TEXT("map"))) + TEXT(", ") + FGameData::Get().LevelName(FRoundSave::Get().Word(TEXT("difficulty")))) + TEXT(", ") + FRoundSave::Get().Line();
	}
	FString WhatWaits(const UProfile& Me)
	{
		if (FRaceResume::Get().Has(Me))
		{
			const FRaceStart Race = FRaceResume::Get().Start(Me);
			return FRaceData::Get().Track(Race.Setup.Course).Title + TEXT(", ") + (Race.For == ERaceFor::Free ? FString(TEXT("race")) : FRaceClub::TitleOf(Race));
		}
		return SavedRoundWaits();
	}
}

bool SMenuScreens::HasContinue() const { return FRaceResume::Get().Has(Me()) || FRoundSave::Get().Has(Me()); }
bool SMenuScreens::CanWait() const { return Round && FRoundSave::Get().CanWait(*Round, Me()); }

/** The title's first plank while a round is waiting. Returns the next y. */
float SMenuScreens::ContinuePlank(FPainter& P, float Y, float Wide)
{
	return Plank(P, "Continue", 58, Y, Wide, TEXT("Continue"), [this] { Continue(); }, true, EPlate::Mustard, WhatWaits(Me()));
}

void SMenuScreens::Continue()
{
	if (!Round || bGoing) return;
	FMenuWay::Forget();
	// An interrupted race returns straight to the start of that race, leaving any saved defense round intact underneath.
	if (FRaceResume::Get().Has(Me()))
	{
		const FRaceStart Race = FRaceResume::Get().Start(Me());
		if (Owner.IsValid() && IsRaceThere(Race.Setup.Course))
		{
			Sound(TEXT("ui_click"), 3);
			bGoing = bTravels = true;
			FRaceClub::Next = Race;
			UGameplayStatics::OpenLevel(Owner.Get(), FName(*Race.Setup.Level()));
			return;
		}
	}
	FRoundSave& Saved = FRoundSave::Get();
	if (!Saved.Has(Me())) return;
	const FName Where = Saved.Word(TEXT("map"));
	Sound(TEXT("ui_click"), 3);
	if (Where != Round->MapName())
	{
		// Another level. The menus there go on with it, see WatchSave.
		Saved.bTravels = true;
		if (ADriveMap::Travel(Round->GetWorld(), Where)) return;
		Saved.bTravels = false;
	}
	bPaidOut = false;
	Round->Mood = 0;
	if (!Saved.Load(*Round, Me()))
	{
		// Made with a version of the game that had other maps, cars or waves. Its waves still count.
		Round->Mood = 2;
		Open(EMenu::Title);
		AskToReplace(true);
		return;
	}
	if (Saved.IsFinish(Me()))
	{
		bPaidOut = true;
		OverAt = Now;
		Last = UProfile::Read(*Round, Where);
		Pay = NoPay();
	}
	// "Try again" at the end means the same map, car and towers. The tutorial brings its own, and the player's picks stay.
	if (FTutorial::Is(Round)) { Pick = Me().Loadout(); Open(EMenu::None); return; }
	Pick.Map = Where; Pick.Difficulty = Saved.Word(TEXT("difficulty")); Pick.Driver = Saved.Word(TEXT("driver")); Pick.Car = Saved.Word(TEXT("car"));
	if (const TArray<FName> Towers4 = Saved.Towers(); Towers4.Num()) Pick.Towers = Towers4;
	Open(EMenu::None);
}

/** All starts come through here, including a race win, a retry and the result cards. */
void SMenuScreens::StartRound() { FFirstHour::bTutorialNext = RoundOfWeek::bNext = false; StartOrAsk(); }
void SMenuScreens::StartTutorial() { FFirstHour::bTutorialNext = true; RoundOfWeek::bNext = false; StartOrAsk(); }
void SMenuScreens::StartWeek() { FFirstHour::bTutorialNext = false; RoundOfWeek::bNext = true; StartOrAsk(); }
void SMenuScreens::PlaySame() { if (Last.bShort) StartTutorial(); else if (Round && RoundOfWeek::Is(*Round)) StartWeek(); else StartRound(); }

void SMenuScreens::StartOrAsk()
{
	if (!Round) return;
	FRoundSave& Saved = FRoundSave::Get();
	if (Saved.Has(Me()) && !Saved.IsOf(*Round))
	{
		AskToReplace(false);
		return;
	}
	if (Saved.IsOf(*Round)) Saved.Forget(&Me());
	BeginDefense();
}

void SMenuScreens::AskToReplace(bool bIncompatible)
{
	FRoundSave& Saved = FRoundSave::Get();
	// A race arrives without a page behind the question. Cancel lands on Continue.
	const FMenuPick Requested = Pick;
	const bool bTutorial = FFirstHour::bTutorialNext, bWeek = RoundOfWeek::bNext;
	FFirstHour::bTutorialNext = RoundOfWeek::bNext = false; // a no, or any other way out of the question, starts nothing
	if (!IsOpen() || Page == EMenu::Pause) Open(EMenu::Title);
	const int32 Worth = Saved.Worth(Me());
	FAsk Q;
	Q.Title = bIncompatible ? TEXT("This save doesn't fit this version") : TEXT("Another round is waiting!");
	Q.Text = bIncompatible ? FString(TEXT("Keep the save for another version or give up the round?")) : SavedRoundWaits() + TEXT(". There is room for one.");
	Q.Lose = TEXT("That round: its towers, its weapons and its XP.");
	Q.Keep = Worth ? Number(Worth) + TEXT(" garage points for its waves.") : FString(TEXT("Everything in your garage."));
	if (Saved.IsFinish(Me())) { Q.Lose = TEXT("The rest of the ending."); Q.Keep = TEXT("Your win, stars and garage points."); }
	if (TutorialWaits()) Q.Keep = FTutorial::Keeps(Worth, TutorialGift());
	else if (Worth && !Saved.IsEndless()) ExplainForfeit(Q);
	Q.Yes = bIncompatible ? TEXT("Give up round") : TEXT("Start a new one");
	Q.No = bIncompatible ? TEXT("Keep save") : Page == EMenu::Title ? TEXT("Keep saved round") : TEXT("Go back");
	Q.OnYes = [this, bIncompatible, Requested, bTutorial, bWeek]
	{
		FRoundSave::Get().CashIn(Me());
		if (bIncompatible) { Open(EMenu::Title); return; }
		Pick = Requested;
		ShowMap(Pick.Map);
		FFirstHour::bTutorialNext = bTutorial;
		RoundOfWeek::bNext = bWeek;
		BeginDefense();
	};
	Ask(MoveTemp(Q));
}

void SMenuScreens::AskSaveAndLeave()
{
	FAsk Q;
	Q.Title = TEXT("Save this round and leave?");
	if (FRoundSave::CanKeep(*Round)) Q.Text = TEXT("It waits for you on the title, under Continue.");
	else
	{
		Q.Lose = TEXT("This wave. It starts again from the beginning.");
		Q.Keep = TEXT("Everything from before it. It waits on the title, under Continue.");
	}
	Q.YesKind = EPlate::Teal; Q.Yes = TEXT("Save and leave"); Q.No = TEXT("Keep playing");
	Q.OnYes = [this] { SaveAndLeave(); };
	Ask(MoveTemp(Q));
}

/** Nothing is paid yet: that comes when the round ends. */
void SMenuScreens::SaveAndLeave(FName ToRace)
{
	if (!Round || !CanWait()) return;
	Me().Keep(); // challenges count too, and a previous payout may need another try
	if (!KeepForLater()) return;
	FTankHats::RetrySave();
	if (FRoundSave::Get().bUnsaved || Me().HasUnwrittenProgress())
	{
		if (!IsOpen()) { bWasBuilding = Round->IsBuilding(); Open(EMenu::Pause); }
		FAsk Q;
		Q.Title = TEXT("Couldn't save your progress");
		Q.Text = TEXT("Check free space and folder permissions. The game will retry. Leaving now may cost you recent progress.");
		Q.Yes = TEXT("Leave anyway"); Q.No = TEXT("Stay");
		Q.OnRetry = [this, ToRace] { SaveAndLeave(ToRace); };
		Q.OnYes = [this, ToRace] { LeaveSavedRound(ToRace); };
		Ask(MoveTemp(Q));
		return;
	}
	LeaveSavedRound(ToRace);
}

void SMenuScreens::LeaveSavedRound(FName ToRace)
{
	FRoundSave::Get().Leave();
	bPaidOut = false;
	Round->Mood = 2; // quietly, the menu is next
	Round->Restart();
	Open(EMenu::Title);
	if (!ToRace.IsNone() && Page == EMenu::Title) PickRace(ToRace);
}

/** Also when the game closes. False when this round can't wait, so it has to be paid. */
bool SMenuScreens::KeepForLater()
{
	FRoundSave& Saved = FRoundSave::Get();
	if (Saved.HasGuest()) return true; // a round from a report or a test. The player's own one is safe in its file
	if (!CanWait()) return false;
	if (FRoundSave::CanKeep(*Round)) { Saved.Keep(*Round, Me()); Saved.Finish(); }
	else Saved.FlushCheckpoint(Me());
	return true;
}

void SMenuScreens::WatchSave(float RealDt)
{
	FRoundSave& Saved = FRoundSave::Get();
	Saved.Watch(*Round, Me(), RealDt);
	if (Saved.bTravels && bPainted && Saved.Word(TEXT("map")) == Round->MapName()) { Saved.bTravels = false; Continue(); }
}

// ---------------------------------------------------------------- the F1 page

namespace SavePage
{
	static SMenuScreens* Menu(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->Menu() : nullptr;
	}
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}

	static FTunePageMaker Page(TEXT("Saved round"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return UProfile::Get(Me->World()); };
		// Most lines only make sense while you drive, and between two waves.
		const auto Driving = [Me]() -> ARoundGame* { const SMenuScreens* M = Menu(Me->World()); ARoundGame* R = Round(Me->World()); if (M && !M->IsOpen() && R && R->HasSetup() && !R->IsOver()) return R; Me->Say(TEXT("Start a round first")); return nullptr; };
		P.Switch(TEXT("Rounds can wait"), "RoundsWait", [] { return FRoundSave::bOn; }, [](bool b) { FRoundSave::bOn = b; });
		P.Action(TEXT("Save now"), [G, Me, Driving]
		{
			const ARoundGame* R = Driving(); const UProfile* F = G();
			if (!R || !F) return;
			if (!FRoundSave::bOn || !FRoundSave::CanKeep(*R)) { Me->Say(TEXT("Only between waves, after the first one")); return; }
			FRoundSave::Get().Keep(*R, *F);
			FRoundSave::Get().Finish();
			Me->Say(FRoundSave::Get().bUnsaved ? TEXT("The file can't be written") : TEXT("Saved"));
		}, [G] { const UProfile* F = G(); return F ? FRoundSave::Get().Told(*F) : FString(); });
		P.Switch(TEXT("The files are written beside the game"), "SaveBeside", [] { return FSaveWriter::bBeside; }, [](bool b) { FSaveWriter::bBeside = b; });
		P.Number(TEXT("Pretend the disk is slow: rests before every step"), TEXT("s"), NAME_None, .1, 0, 2, 1, [] { return FSafeFile::PretendSlow().load(); }, [](double V) { FSafeFile::PretendSlow() = float(V); }).Starts(0);
		P.Switch(TEXT("Simulate a full disk until switched off"), NAME_None, [] { return FSafeFile::bPretendFull.load(); }, [](bool b) { FSafeFile::bPretendFull = b; }).Starts(0);
		P.Action(TEXT("Something to save: wave 4 with towers, weapons and damage"), [Driving] { if (ARoundGame* R = Driving()) FRoundSave::Example(*R); });
		P.Action(TEXT("The same with a merged tower on a slope, a ramp, and long paths in endless"), [Driving, Me] { if (ARoundGame* R = Driving()) { const FString Got = FRoundSave::Tricky(*R); Me->Say(Got.IsEmpty() ? FString(TEXT("Only between waves")) : Got, 4.f); } });
		P.Action(TEXT("Save, load and compare"), [G, Me, Driving]
		{
			ARoundGame* R = Driving(); const UProfile* F = G();
			if (!R || !F) return;
			const FString Off = FRoundSave::Get().Compare(*R, *F);
			Me->Say(Off.IsEmpty() ? FString(TEXT("All of it came back")) : TEXT("Look at: ") + Off, 4.f);
		});
		P.Action(TEXT("Save and leave"), [Driving, Me] { if (Driving()) { SMenuScreens* M = Menu(Me->World()); if (M->CanWait()) M->SaveAndLeave(); else Me->Say(TEXT("Only after the first wave")); } });
		P.Action(TEXT("Continue"), [G, Me] { SMenuScreens* M = Menu(Me->World()); const UProfile* F = G(); if (M && F && FRoundSave::Get().Has(*F)) M->Continue(); else Me->Say(TEXT("Nothing is waiting")); });
		P.Action(TEXT("Throw the saved round away"), [G, Me]
		{
			FRoundSave& Saved = FRoundSave::Get();
			if (UProfile* F = G(); F && Saved.Has(*F) && Saved.IsFinish(*F)) Saved.CompleteFinish(*F, 0);
			else Saved.Forget();
			Me->Say(TEXT("Gone, without points"));
		});
	}, [](UWorld* W) { return Menu(W) != nullptr; });
}

#endif
