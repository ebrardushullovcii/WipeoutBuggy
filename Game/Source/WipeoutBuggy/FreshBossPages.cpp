// Five pages of the F1 menu, one for every boss of the new maps: bring him in, start any of his moves, wear him down, and every number of his from data/boss_moves.csv.
#include "Crowd.h"
#if defined(WB_FRESH_BOSSES)
#include "FreshBosses.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace FreshBossPages
{
	struct FMoveButton { const TCHAR* Text; const TCHAR* Move; };

	static ARoundGame* Game(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static bool Shown(UWorld* W) { return Game(W) != nullptr && FFreshBosses::Get() != nullptr; }

	static void Fill(FTunePage& P, UTunePanel& Panel, EFreshBoss Who, TConstArrayView<FMoveButton> Moves)
	{
		UTunePanel* Me = &Panel;
		const FName Name = FFreshBosses::NameOf(Who);
		P.Action(TEXT("Bring one in ahead of you"), [Me, Name]
		{
			ARoundGame* R = Game(Me->World());
			if (R && FGameData::Get().Table("enemies").Find(Name)) R->DropSurfers(1, Name); else Me->Say(TEXT("Not in data/enemies.csv yet"));
		}, [Who] { const FFreshBosses* F = FFreshBosses::Get(); return F ? F->Say(Who) : FString(); });
		const auto Tell = [Me](bool bDone) { if (!bDone) Me->Say(TEXT("Bring one in first")); };
		for (const FMoveButton& B : Moves)
			P.Action(*FString::Printf(TEXT("Do it now: %s"), B.Text), [Tell, Who, Move = FName(B.Move)] { FFreshBosses* F = FFreshBosses::Get(); Tell(F && F->Ask(Who, Move)); });
		const bool bCase = Who == EFreshBoss::Baggage;
		P.Action(bCase ? TEXT("Wear down until the middle one comes out") : TEXT("Wear down to 60%"), [Tell, Who, bCase] { FFreshBosses* F = FFreshBosses::Get(); Tell(F && F->WearDown(Who, bCase ? FFreshBosses::Num(Who, TEXT("BigUntil"), .5f) : .6f)); });
		P.Action(bCase ? TEXT("Wear down until the small one comes out") : TEXT("Wear down to 30%"), [Tell, Who, bCase] { FFreshBosses* F = FFreshBosses::Get(); Tell(F && F->WearDown(Who, bCase ? FFreshBosses::Num(Who, TEXT("MiddleUntil"), .18f) : .3f)); });
		P.Switch(TEXT("All five: red spots show where a hit lands"), "FreshWarnings", [] { return FFreshBosses::bWarnings; }, [](bool b) { FFreshBosses::bWarnings = b; }).Starts(1);
		P.Switch(TEXT("All five: they push and slow down the car"), "FreshCarFeels", [] { return FFreshBosses::bCarFeels; }, [](bool b) { FFreshBosses::bCarFeels = b; }).Starts(1);

		// One line for every number in the table, in its order. So a new row there is a new line here.
		for (const FDataRow& Row : FGameData::Get().Table("boss_moves").Rows)
		{
			if (Row.Name("Boss") != Name) continue;
			const FName Key = Row.Name("Name");
			const double Usual = Row.Num("Value");
			FString Text = Row.Text("What"), Unit;
			for (const TCHAR* U : { TEXT("(m/s2)"), TEXT("(m/s)"), TEXT("(m)"), TEXT("(degrees)") })
				if (const int32 At = Text.Find(U); At != INDEX_NONE)
				{
					Unit = FString(U).Mid(1, FCString::Strlen(U) - 2);
					Text = Text.Left(At).TrimEnd() + Text.Mid(At + FCString::Strlen(U));
					break;
				}
			const bool bDegrees = Unit == TEXT("degrees"), bShare = !bDegrees && Usual > 0. && Usual < 1.;
			const double Step = bDegrees ? 5. : bShare ? (Usual < .1 ? .005 : .05) : Usual < 5. ? .1 : Usual < 40. ? 1. : 5.;
			const double Most = bDegrees ? 360. : bShare ? 1. : FMath::Max(Usual * 4., 10.);
			P.Number(*Text, *Unit, FName(*(TEXT("Fresh") + Key.ToString())), Step, 0., Most, bDegrees ? 0 : bShare ? (Usual < .1 ? 3 : 2) : Usual < 5. || FMath::Frac(Usual) > .001 ? 1 : 0,
				[Key] { return double(FFreshBosses::Num(Key)); }, [Key](double V) { FFreshBosses::SetNum(Key, float(V)); }).Starts(Usual);
		}
	}

	static const FMoveButton LobsterMoves[] = { { TEXT("snip"), TEXT("Snip") }, { TEXT("butter"), TEXT("Butter") }, { TEXT("ring for waiters"), TEXT("Ring") }, { TEXT("tip over"), TEXT("Tip") } };
	static const FMoveButton HenMoves[] = { { TEXT("lay eggs"), TEXT("Lay") }, { TEXT("peck"), TEXT("Peck") }, { TEXT("flap"), TEXT("Flap") }, { TEXT("stare at a line"), TEXT("Stare_In") }, { TEXT("a UFO takes her"), TEXT("Lifted") } };
	static const FMoveButton CaseMoves[] = { { TEXT("pack a tower"), TEXT("Check_In") }, { TEXT("fall over, the big one"), TEXT("Timber") }, { TEXT("laundry, the middle one"), TEXT("Laundry") }, { TEXT("bite, the small one"), TEXT("Bite") } };
	static const FMoveButton ClockMoves[] = { { TEXT("strike"), TEXT("Door") }, { TEXT("stomp"), TEXT("Boot") }, { TEXT("backfire"), TEXT("Backfire") }, { TEXT("midnight"), TEXT("Midnight") } };
	static const FMoveButton MouseMoves[] = { { TEXT("breathe in and burp"), TEXT("Inhale") }, { TEXT("hop"), TEXT("Flat") }, { TEXT("hold her belly"), TEXT("Belly_In") } };

	static FTunePageMaker Thermidor(TEXT("Lord Thermidor"), 52, [](FTunePage& P, UTunePanel& Panel) { Fill(P, Panel, EFreshBoss::Lobster, LobsterMoves); }, Shown);
	static FTunePageMaker Brenda(TEXT("Big Brenda"), 53, [](FTunePage& P, UTunePanel& Panel) { Fill(P, Panel, EFreshBoss::Hen, HenMoves); }, Shown);
	static FTunePageMaker Baggage(TEXT("Excess Baggage"), 54, [](FTunePage& P, UTunePanel& Panel) { Fill(P, Panel, EFreshBoss::Baggage, CaseMoves); }, Shown);
	static FTunePageMaker Klaus(TEXT("Cuckoo Klaus"), 55, [](FTunePage& P, UTunePanel& Panel) { Fill(P, Panel, EFreshBoss::Clock, ClockMoves); }, Shown);
	static FTunePageMaker Gouda(TEXT("Planet Gouda"), 56, [](FTunePage& P, UTunePanel& Panel) { Fill(P, Panel, EFreshBoss::Mouse, MouseMoves); }, Shown);
}
#endif
