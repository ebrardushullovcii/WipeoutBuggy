// The tutorial's words, and which of them is on the screen when. See Tutorial.h.
#include "Tutorial.h"
#include "Fingers.h"
#include "BuggyPawn.h"
#include "ClamAct.h"
#include "FirstHour.h"
#include "GameData.h"
#include "LootField.h"
#include "Profile.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TowerActor.h"

// ---------------------------------------------------------------- every word of it

const TCHAR* FTutorial::Text(ETip Tip)
{
	// What a line depends on is behind it. Whoever changes that rule changes the line.
	switch (Tip)
	{
	case ETip::Repair: return TEXT("Your car is hurt. Drive into the tank's garage to fix it.");
	case ETip::Fight: return TEXT("Ram the surfers! Your car fires on its own."); // every starting weapon shoots by itself
	case ETip::Chest: return TEXT("Drive over the chest. Pick one for this round.");     // where chests come from isn't said
	case ETip::Build: return TEXT("Pause to build a tower beside the road.");
	case ETip::Upgrade: return TEXT("Select your tower. Upgrade either path.");                // how an upgrade is paid isn't said
	case ETip::Boost: return TEXT("Boost! Drift or land a trick to earn more.");        // how the boost fills
	case ETip::Flip: if (Fingers::Used()) return TEXT("Jump and push the stick up or down to flip."); return TEXT("Jump and hold this in the air to flip.");
	case ETip::Goal: if (Fingers::Has()) return TEXT("Tap your tower. It can upgrade itself."); return TEXT("Set goals on both paths. Towers use their own XP first.");     // the panel says which button
	case ETip::Last: return TEXT("Last wave! Keep them away from the tank.");
	case ETip::Start: return TEXT("Start wave 1. Guard the tank above the garage!");
	default: return TEXT("");
	}
}

bool FTutorial::Button(ETip Tip, EAct& Out)
{
	switch (Tip)
	{
	case ETip::Build: case ETip::Upgrade: case ETip::Goal: Out = EAct::Build; return true;
	case ETip::Start: Out = EAct::Wave; return true;
	case ETip::Boost: Out = EAct::Boost; return true;
	case ETip::Flip: if (Fingers::Used()) return false; Out = EAct::Go; return true;
	default: return false;
	}
}

FString FTutorial::OfferTitle() { return TEXT("Play the tutorial first?"); }

namespace
{
	FString RewardWords(int32 Points, const FString& Gift)
	{
		const FString P = Points > 0 ? Sign::Number(Points) + TEXT(" garage points") : FString();
		return Gift.IsEmpty() ? P : P.IsEmpty() ? Gift : P + TEXT(" and ") + Gift;
	}
}

FString FTutorial::OfferText(int32 Points, const FString& Gift)
{
	const FString Get = RewardWords(Points, Gift);
	return TEXT("Learn to ram, build and grab chests in five short waves (about 7 minutes).") + (Get.IsEmpty() ? FString() : TEXT(" Either way you get ") + Get + TEXT(".")) + TEXT(" Always on the main menu.");
}

FString FTutorial::Keeps(int32 Points, const FString& Gift)
{
	const FString Get = RewardWords(Points, Gift);
	return Get.IsEmpty() ? FString(TEXT("Everything in your garage.")) : Get.Left(1).ToUpper() + Get.Mid(1) + TEXT(".");
}

// ---------------------------------------------------------------- the round

bool FTutorial::Is(const ARoundGame* Round) { return Round && Round->PlayedList() == FFirstHour::Waves(); }

FMenuPick FTutorial::Pick()
{
	FMenuPick P; // the coast with Nana and the buggy
	P.Difficulty = "Easy";
	for (const FName T : FGameData::Get().TowerOrder) if (P.Towers.Num() < 4 && UProfile::InGame("Tower", T)) P.Towers.Add(T);
	return P;
}

int32 FTutorial::Waves() { return FGameData::Get().Waves(FFirstHour::Waves(), "Coast").Num(); }

// ---------------------------------------------------------------- which tip

float FTutorial::Longest(ETip Tip) { return Tip == ETip::Chest || Tip == ETip::Start ? 8.f : Tip == ETip::Last ? 7.f : 14.f; }

FTutorial::ETip FTutorial::Wanted(const ARoundGame& Round) const
{
	const auto Open = [this](ETip T) { return Told[int32(T)] < Longest(T); };
	const bool bFight = Round.GetPhase() == ERoundPhase::Fighting;
	const int32 Wave = Round.Wave();
	if (Open(ETip::Repair) && !Round.News.Repairs && Round.CarHealth() < Round.CarMax() * .5f) return ETip::Repair;
	// The first carrier can go down in the opening group. Teach pickup as soon as the prize is reachable.
	if (Open(ETip::Chest) && !Round.Loot()->Opened && Round.Loot()->Chests().ContainsByPredicate([](const FChest& C) { return C.bLanded && !C.bLeaving; })) return ETip::Chest;
	// Let the driver start immediately. The usual build button still works during the countdown.
	if (Wave == 0) return Open(ETip::Start) && Round.CanStartWave() ? ETip::Start : ETip::None;
	if (Open(ETip::Fight) && bFight && Wave == 1 && Round.News.Kills < 10) return ETip::Fight;
	bool bTower = false, bUpgraded = false, bCan = false, bGoal = false;
	for (const ATowerActor* T : Round.AllTowers())
	{
		if (!T) continue;
		bTower = true;
		bUpgraded |= T->Tier[0] + T->Tier[1] > 0;
		for (int32 p = 0; p < 2; ++p) bCan |= T->CanUpgrade(p) && (T->bFree || !T->Missing(p) || FClam::Purse(Round) >= T->Missing(p));
		bGoal |= T->HasGoal();
	}
	if (Open(ETip::Build) && !bTower && (!bFight || Wave > 1 || Round.News.Kills > 0)) return ETip::Build;
	if (Open(ETip::Upgrade) && Wave >= 2 && !bUpgraded && bCan) return ETip::Upgrade;
	if (Open(ETip::Boost) && bFight && Wave >= 2 && !bBoosted && Round.Car()->GetState().Boost >= .5f) return ETip::Boost;
	if (Open(ETip::Flip) && bFight && Wave >= 3 && !Round.News.TricksLanded) return ETip::Flip;
	// Late, when all the others had their turn, and only for somebody who knows upgrades by now.
	if (Open(ETip::Goal) && Wave == Round.WaveCount() - 1 && bUpgraded && !bGoal) return ETip::Goal;
	if (Open(ETip::Last) && bFight && Wave == Round.WaveCount()) return ETip::Last;
	return ETip::None;
}

FTutorial::ETip FTutorial::Now(const ARoundGame& Round, double Time)
{
	if (bShowNext)
	{
		bShowNext = false; ShowUntil = Time + 8.;
		Example = Example % (int32(ETip::Count) - 1) + 1;
	}
	if (Time < ShowUntil) return ETip(Example);
	if (OfRound != Round.Serial)
	{
		OfRound = Round.Serial;
		for (float& T : Told) T = 0.f;
		Up = ETip::None; bBoosted = false; Last = Time;
	}
	// A pause, a chest or the building view in between doesn't count as time to read.
	const float Dt = float(FMath::Clamp(Time - Last, 0., .1));
	Last = Time;
	if (!bTips || !Is(&Round) || Round.IsOver() || !Round.Car()) return ETip::None;
	bBoosted |= Round.Car()->GetState().bBoosting;
	const ETip Want = Wanted(Round);
	if (Want != Up) { Up = Want; Since = Time; }
	// A short rest between two of them, so a new one is seen as new.
	if (Up == ETip::None || Time - Since < .6) return ETip::None;
	Told[int32(Up)] += Dt;
	return Up;
}
