// Detours: Hard-win gate, all 10 cumulative driving-changing rules in play, one-time gas money pay, save/resume, and coexistence with Dares. play tripmore <repo> detours
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripDares.h"
#include "TripDetours.h"
#include "TripSave.h"

static FTripMore Detours("detours", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	const int32 PrevForced = TripDetours::Forced;
	TripDetours::Forced = INDEX_NONE;

	// 1. Table loaded cleanly: 10 steps in order with pays and rules.
	const TArray<TripDetours::FStep>& All = TripDetours::All();
	bool bTableOk = All.Num() == 10;
	for (int32 i = 0; i < All.Num(); ++i)
		bTableOk &= All[i].Step == i + 1 && !All[i].Name.IsNone() && !All[i].Title.IsEmpty() && !All[i].What.IsEmpty() && All[i].Pay > 0 && !All[i].Rule.IsNone();
	Say(bTableOk, "data/trip_detours.csv has all 10 steps with rules, text and one-time gas money pay");

	// 2. Hard-win gating: locked until the route is finished on Hard.
	Book.Pick("Route", "CoastRoad");
	Book.Pick("Level", "Easy");
	Say(!TripDetours::IsOpen("CoastRoad") && TripDetours::MaxOpen("CoastRoad") == 0 && !TripDetours::Pick("CoastRoad", 1), "detours stay locked on CoastRoad before winning it on Hard");
	{
		TMap<FName, float> Did;
		Did.Add("Route@CoastRoad@Hard", 1.f);
		Book.Finish(Did, "Buggy", "NanaNitro", true);
	}
	Say(TripDetours::IsOpen("CoastRoad") && TripDetours::MaxOpen("CoastRoad") == 1 && !TripDetours::IsOpen("RedDust"), "winning CoastRoad on Hard opens detour 1 on CoastRoad alone");
	Say(TripDetours::Pick("CoastRoad", 1) && TripDetours::Picked("CoastRoad") == 1 && Book.Hardness() == "Hard", "picking detour 1 succeeds and switches Easy up to Hard");

	// 3. Step 1 (NoWrench): sights do not repair the car.
	{
		ARoadTrip* T0 = Say.Open(5, TEXT("-TripDetour=0"));
		Say(T0 && TripDetours::Active() == 0 && !TripDetours::NoWrench(), "detour 0 leaves NoWrench off");
		if (T0)
		{
			T0->Health = T0->MaxHealth * .25f;
			T0->StopStep(1.f / 60.f);
			const bool bFixed0 = T0->bNeedsFix;
			const float Before0 = T0->Health;
			T0->PayStop("Repair", TEXT("Test sight"));
			Say(bFixed0 && T0->Health > Before0 + 1.f, "without a detour, sights mark bNeedsFix and Repair prize heals");
		}
		ARoadTrip* T1 = Say.Open(5, TEXT("-TripDetour=1"));
		Say(T1 && TripDetours::Active() == 1 && TripDetours::NoWrench(), "detour 1 activates NoWrench");
		if (T1)
		{
			T1->Health = T1->MaxHealth * .25f;
			T1->StopStep(1.f / 60.f);
			const bool bFixed1 = T1->bNeedsFix;
			const float Before1 = T1->Health;
			T1->PayStop("Repair", TEXT("Test sight"));
			Say(!bFixed1 && FMath::IsNearlyEqual(T1->Health, Before1, .01f), "Step 1 (NoWrench): sights never mark bNeedsFix or heal on Repair");
		}
	}

	// 4. Step 2 (NoRolls): no rerolls or throws at start or after boss down.
	{
		ARoadTrip* T2 = Say.Open(6, TEXT("-TripDetour=2"));
		if (T2)
		{
			Say.Drive(T2, .2f);
			const bool bStartZero = T2->Meta.RollsLeft() == 0 && T2->Meta.ThrowsLeft() == 0;
			T2->BossCount = 1;
			Say.Drive(T2, .1f);
			Say(bStartZero && T2->Meta.RollsLeft() == 0 && T2->Meta.ThrowsLeft() == 0, "Step 2 (NoRolls): zero rolls and throws at start and after boss down");
		}
	}

	// 5. Step 3 (LevelThief): escaping chest thief steals a weapon level.
	{
		ARoadTrip* T3 = Say.Open(7, TEXT("-TripDetour=3"));
		if (T3)
		{
			Say.Drive(T3, .2f);
			FLoadout& Load = T3->Arms()->Load;
			const FName Gun = Load.Weapons.Num() ? Load.Weapons[0].Name : FName("SquirtGun");
			Load.Give(Gun, 4);
			const int32 LvBefore = Load.WeaponLevel(Gun);
			T3->SendPrize();
			const int32 ThiefId = T3->HuntId;
			Say.Drive(T3, .1f);
			// Let the thief run out the clock while staying alive.
			if (FSurfer* Thief = T3->Crowd()->Find(ThiefId)) Thief->Health = Thief->MaxHealth = 999999.f;
			T3->RushLeft = .02f;
			Say.Drive(T3, .2f);
			Say(ThiefId != 0 && Load.WeaponLevel(Gun) == LvBefore - 1 && TripDetours::StolenLevels() == 1, "Step 3 (LevelThief): escaping chest thief steals a weapon level");
		}
	}

	// 6. Step 4 (NoExits): exits stay closed after bosses.
	{
		ARoadTrip* T4 = Say.Open(8, TEXT("-TripDetour=4"));
		if (T4)
		{
			Say.Drive(T4, .2f);
			T4->BossCount = 1;
			Say.Drive(T4, 6.f);
			Say(TripDetours::NoExits() && !T4->Journey.IsOpen(), "Step 4 (NoExits): no exits open after beating a boss");
		}
	}

	// 7. Step 5 (ExtraElites): spawns an elite automatically on cadence.
	{
		ARoadTrip* T5 = Say.Open(9, TEXT("-TripDetour=5"));
		if (T5)
		{
			Say.Drive(T5, .2f);
			T5->News.ExactSeconds = 40.; T5->News.RoundSeconds = 40.f;
			Say.Drive(T5, .5f);
			int32 Elites = 0;
			for (const FSurfer& S : T5->Crowd()->Surfers) if (!S.bDead && !S.Info->bBoss && T5->Enemies().TwistOf(S.Id) != ETripTwist::None) ++Elites;
			Say(Elites >= 1, "Step 5 (ExtraElites): extra elite visibly joins the road");
		}
	}

	// 8. Step 6 (KeepRolling): standing still past 6s damages the car.
	{
		ARoadTrip* T6 = Say.Open(10, TEXT("-TripDetour=6"));
		if (T6)
		{
			Say.Drive(T6, .2f);
			T6->News.ExactSeconds = 10.; T6->News.RoundSeconds = 10.f;
			T6->Health = T6->MaxHealth;
			const float StartHp = T6->Health;
			T6->Car()->AutoInput = FBuggyInput();
			for (float S = 0.f; S < 4.5f; S += 1.f / 60.f) { if (T6->IsPicking()) T6->Choose(0); Say.World->Step(1.f / 60.f); }
			Say(T6->Health < StartHp - 1.f && T6->News.CarBy.FindRef(TEXT("Detour")) > 0.f, "Step 6 (KeepRolling): standing still hurts the car");
		}
	}

	// 9. Step 7 (BossPairs): every boss spawns a second boss.
	{
		ARoadTrip* T7 = Say.Open(11, TEXT("-TripDetour=7"));
		if (T7)
		{
			Say.Drive(T7, .2f);
			T7->SkipToBoss();
			Say.Drive(T7, .2f);
			Say(T7->Enemies().BossesAlive() >= 2, "Step 7 (BossPairs): calling a boss brings a second boss along");
		}
	}

	// 10. Step 8 (WatchPaint): unboosted rams scrape health, boosted rams do not.
	{
		ARoadTrip* T8 = Say.Open(12, TEXT("-TripDetour=8"));
		if (T8)
		{
			Say.Drive(T8, 1.5f);
			T8->Health = T8->MaxHealth;
			T8->News.CarBy.Reset();
			T8->News.Rammed += 4;
			for (float S = 0.f; S < .7f; S += 1.f / 60.f) { if (T8->IsPicking()) T8->Choose(0); Say.World->Step(1.f / 60.f); }
			Say(T8->News.CarBy.FindRef(TEXT("Detour")) > 0.f, "Step 8 (WatchPaint): unboosted rams scrape car health");
		}
	}

	// 11. Step 9 (RoadBlocks): spawns extra roadblocks on cadence.
	{
		ARoadTrip* T9 = Say.Open(13, TEXT("-TripDetour=9"));
		if (T9)
		{
			Say.Drive(T9, .2f);
			const int32 AliveBefore = T9->Crowd()->Alive();
			T9->News.ExactSeconds = 40.; T9->News.RoundSeconds = 40.f;
			Say.Drive(T9, .4f);
			Say(T9->Crowd()->Alive() > AliveBefore + 10, "Step 9 (RoadBlocks): extra crossing formation blocks the road");
		}
	}

	// 12. Step 10 (ElitesOnly): nonstop elites + promoted twisted crowd.
	{
		ARoadTrip* T10 = Say.Open(14, TEXT("-TripDetour=10"));
		if (T10)
		{
			Say.Drive(T10, .2f);
			for (int32 k = 0; k < 4; ++k) T10->Send("SurferKitchen", T10->Ahead(28.f, float(k - 1) * 4.f));
			T10->News.ExactSeconds = 25.; T10->News.RoundSeconds = 25.f;
			Say.Drive(T10, .5f);
			int32 Elites = 0;
			for (const FSurfer& S : T10->Crowd()->Surfers) if (!S.bDead && !S.Info->bBoss && T10->Enemies().TwistOf(S.Id) != ETripTwist::None) ++Elites;
			Say(Elites >= 3, "Step 10 (ElitesOnly): road fills with twisted elites (" + std::to_string(Elites) + " live)");
		}
	}

	// 13. One-time gas money payout & progression (and no double pay on second End or replay).
	{
		const int32 PurseBefore = Book.Money();
		const int32 Pay1 = TripDetours::Find(1)->Pay;
		ARoadTrip* W1 = Say.Open(15, TEXT("-TripDetour=1"));
		Say.Drive(W1, .2f);
		W1->bWonTrip = true;
		W1->Meta.End(*W1);
		const int32 PurseAfter1 = Book.Money();
		// Second End() after continuing into endless must not pay again.
		W1->Meta.End(*W1);
		const int32 PurseAfterEnd2 = Book.Money();
		// Replaying and winning Step 1 a second time must not pay again.
		ARoadTrip* W1b = Say.Open(16, TEXT("-TripDetour=1"));
		Say.Drive(W1b, .2f);
		W1b->bWonTrip = true;
		W1b->Meta.End(*W1b);
		const int32 PurseAfterReplay = Book.Money();
		Say(TripDetours::Best("CoastRoad") == 1 && TripDetours::MaxOpen("CoastRoad") == 2 && TripDetours::IsPaid("CoastRoad", 1), "winning detour 1 advances best to 1 and opens detour 2");
		Say(PurseAfter1 >= PurseBefore + Pay1 && PurseAfterEnd2 == PurseAfter1 && PurseAfterReplay == PurseAfter1, "detour 1 pays its one-time gas money exactly once");
	}

	// 14. Save/resume preserves active Detour state cleanly.
	{
		FTripSave::Forget();
		ARoadTrip* S1 = Say.Open(17, TEXT("-TripDetour=7"));
		Say.Drive(S1, 32.f);
		Say(FTripSave::Keep(*S1) && FTripSave::Has(), "a detour trip can be saved");
		FTripSave::GoOnNext();
		ARoadTrip* S2 = Say.Open(18, TEXT("-TripDetour=0"));
		Say.Drive(S2, .2f);
		Say(TripDetours::Active() == 7 && TripDetours::NoWrench() && TripDetours::NoExits(), "resuming restores detour step 7 and its cumulative rules");
		FTripSave::Forget();
	}

	// 15. Coexistence with Dares: dares run without Detours active.
	{
		TripDetours::Pick("CoastRoad", 2);
		TripDares::Want("BumperCars");
		ARoadTrip* TD = Say.Open(19);
		Say.Drive(TD, .3f);
		Say(TripDetours::Active() == 0, "a dare runs without detours interfering");
		TripDares::Want(NAME_None);
		TripDetours::Pick("CoastRoad", 0);
	}

	TripDetours::Forced = PrevForced;
});
