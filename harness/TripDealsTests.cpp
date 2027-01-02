// Deals at the roadside: all six kinds, skipping without force, clever choices, save/resume, feature perks, and clean reset. play tripmore <repo> deals
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "LootField.h"
#include "TripDeals.h"
#include "TripSave.h"

static FTripMore Deals("deals", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	Book.Forget();
	TripDeals::bOn = true;
	TripDeals::RewardScale = 1.f;
	TripDeals::RiskScale = 1.f;
	TripDeals::OnlyKind = NAME_None;

	// 1. Table loaded cleanly with all 6 distinct deals.
	TripDeals::Reload();
	const TArray<FTripDealInfo>& All = TripDeals::All();
	Say(All.Num() == 6, "trip_deals.csv loads all 6 roadside deals");
	bool bTextsOk = All.Num() == 6;
	for (const FTripDealInfo& D : All)
		if (D.Title.IsEmpty() || D.Get.IsEmpty() || D.Cost.IsEmpty() || D.Icon.IsEmpty()) bTextsOk = false;
	Say(bTextsOk, "every deal has title, reward, cost, and existing icon");

	// 2. Skipping a deal: offered beside the road, driving past skips it without forcing acceptance.
	ARoadTrip* T = Say.Open(11);
	if (!T) { Say(false, "a trip opens"); return; }
	Say.Drive(T, 2.f);
	TripDeals::FOfferState S;
	Say(TripDeals::OfferNow(*T, "BloodChest", false) && TripDeals::State(S) && S.bOffered && S.Name == "BloodChest", "a roadside deal can be offered beside the road");
	const float HpBeforeSkip = T->CarHealth();
	// Drive without touching the offset marker until the offer expires cleanly.
	Say.Drive(T, 38.f, false);
	Say(!TripDeals::State(S) && S.Skipped >= 1 && S.Taken == 0 && T->Meta.Counts().FindRef("DealBlood") == 0.f && T->CarHealth() <= HpBeforeSkip, "leaving a deal behind skips it with zero forced acceptance");

	// 3. Deal 1: CursedCard (Shady upgrade) gives weapon/souvenir upgrade and applies persistent curse stats.
	T = Say.Open(12); Say.Drive(T, 2.f);
	const float FoeHitsBefore = T->Meta.Sum("FoeHits");
	const int32 WeaponLvlBefore = T->Arms()->Load.Weapons.Num() ? T->Arms()->Load.Weapons[0].Level : 0;
	const int32 SouvBefore = T->Meta.Souvenirs.Num();
	Say(TripDeals::OfferNow(*T, "CursedCard", true) && TripDeals::AcceptNow(*T), "CursedCard can be accepted");
	TripDeals::State(S);
	const int32 WeaponLvlAfter = T->Arms()->Load.Weapons.Num() ? T->Arms()->Load.Weapons[0].Level : 0;
	Say(S.Curses == 1 && T->Meta.Sum("FoeHits") > FoeHitsBefore + .15f && (WeaponLvlAfter > WeaponLvlBefore || T->Meta.Souvenirs.Num() > SouvBefore), "CursedCard grants immediate upgrade and adds a persistent curse");

	// 4. Deal 2: BloodChest costs health and drops a golden chest.
	T = Say.Open(13); Say.Drive(T, 2.f);
	const float HpFull = T->CarMax();
	T->Health = HpFull;
	const int32 BoxesBefore = T->Loot()->Boxes.Num();
	Say(TripDeals::OfferNow(*T, "BloodChest", true) && TripDeals::AcceptNow(*T), "BloodChest can be accepted");
	Say(T->CarHealth() < HpFull * .75f && T->CarHealth() >= 1.f && T->Loot()->Boxes.Num() > BoxesBefore && T->Loot()->Boxes.Last().bGold, "BloodChest takes health and drops a golden chest");
	// Low health never insta-kills on the spot (clamped to 1 HP).
	T->Health = 5.f;
	Say(TripDeals::OfferNow(*T, "BloodChest", true) && TripDeals::AcceptNow(*T) && T->CarHealth() >= 1.f && !T->IsOver(), "BloodChest at low health leaves the car alive at 1 HP");

	// 5. Deal 3: EliteBet spawns marked elite, rewards on kill in time, punishes on timeout.
	T = Say.Open(14); Say.Drive(T, 2.f);
	T->Meta.Count("Money", 30.f);
	const int32 MoneyBeforeBet = T->Meta.MoneyNow();
	Say(TripDeals::OfferNow(*T, "EliteBet", true) && TripDeals::AcceptNow(*T), "EliteBet can be accepted");
	TripDeals::State(S);
	Say(S.bBetActive && S.BetLeft > 20.f && T->Meta.MoneyNow() < MoneyBeforeBet, "EliteBet stakes gas money and starts a timed hunt");
	// Kill every non-boss elite to win the bet.
	for (int32 i = T->Crowd()->Surfers.Num() - 1; i >= 0; --i) if (T->Crowd()->Surfers[i].bChestCarrier) T->Crowd()->Beat(T->Crowd()->Surfers[i], {});
	Say.Drive(T, .5f);
	TripDeals::State(S);
	Say(!S.bBetActive && T->Meta.Counts().FindRef("DealBetsWon") >= 1.f && T->Meta.MoneyNow() > MoneyBeforeBet, "beating the marked elite in time pays out the bet");
	// Test losing the bet on timeout.
	Say(TripDeals::OfferNow(*T, "EliteBet", true) && TripDeals::AcceptNow(*T), "a second EliteBet starts");
	const float HpBeforeLose = T->CarHealth();
	// Let the bet timer run out without killing the elite (keep elite alive).
	for (int32 i = 0; i < 30 * 60; ++i)
	{
		for (FSurfer& One : T->Crowd()->Surfers) if (One.bChestCarrier) One.Health = One.MaxHealth;
		Say.World->Step(1.f / 60.f);
		if (T->IsPicking()) T->Choose(0);
		TripDeals::State(S);
		if (!S.bBetActive) break;
	}
	Say(!S.bBetActive && T->Meta.Counts().FindRef("DealBetsWon") == 1.f && T->CarHealth() < HpBeforeLose, "missing the elite bet timer loses the stake and costs health");

	// 6. Deal 4: EarlyBoss wakes a boss early and grants double prize when beaten.
	T = Say.Open(15); Say.Drive(T, 2.f);
	const int32 RulesBefore = T->Meta.Rules.Num() + T->Meta.RulesOwed;
	const int32 BoxesBeforeBoss = T->Loot()->Boxes.Num();
	Say(TripDeals::OfferNow(*T, "EarlyBoss", true) && TripDeals::AcceptNow(*T), "EarlyBoss wakes a boss right away");
	TripDeals::State(S);
	Say(S.bEarlyBossPending && T->BossId != 0, "boss is awake and double prize is armed");
	if (FSurfer* Boss = T->Crowd()->Find(T->BossId)) T->Crowd()->Beat(*Boss, {});
	Say.Drive(T, 6.f);
	TripDeals::State(S);
	const int32 RulesAfter = T->Meta.Rules.Num() + T->Meta.RulesOwed;
	const bool bEarlyOk = !S.bEarlyBossPending && T->Meta.Counts().FindRef("DealBossesWon") >= 1.f && RulesAfter >= RulesBefore + 2 && T->Loot()->Boxes.Num() + T->Loot()->Opened > BoxesBeforeBoss;
	if (!bEarlyOk) std::printf("      earlyBoss: pending=%d won=%.0f rules=%d->%d boxes=%d->%d+%d bossId=%d\n", S.bEarlyBossPending, T->Meta.Counts().FindRef("DealBossesWon"), RulesBefore, RulesAfter, BoxesBeforeBoss, T->Loot()->Boxes.Num(), T->Loot()->Opened, T->BossId);
	Say(bEarlyOk, "beating the early boss grants double rule pick and golden chest");

	// 7. Deal 5: ScrapSwap lowers max health and boosts damage/fire rate + gives a level.
	T = Say.Open(16); Say.Drive(T, 2.f);
	const float MaxHpBefore = T->CarMax();
	const float DmgBefore = T->Meta.Sum("Damage");
	const int32 RankBefore = T->Rank;
	Say(TripDeals::OfferNow(*T, "ScrapSwap", true) && TripDeals::AcceptNow(*T), "ScrapSwap can be accepted");
	Say.Drive(T, 1.f);
	TripDeals::State(S);
	Say(S.Swaps == 1 && T->CarMax() < MaxHpBefore * .9f && T->Meta.Sum("Damage") > DmgBefore + .15f && T->Rank > RankBefore, "ScrapSwap cuts max health for permanent weapon power and a level");

	// 8. Deal 6: RushHour boosts crowd and XP/money for its duration and pays a survival bonus.
	T = Say.Open(17); Say.Drive(T, 2.f);
	const float XpBefore = T->Meta.Sum("XpGain");
	const float CrowdBefore = T->Meta.Sum("Crowd");
	Say(TripDeals::OfferNow(*T, "RushHour", true) && TripDeals::AcceptNow(*T), "RushHour starts");
	TripDeals::State(S);
	Say(S.bRushActive && T->Meta.Sum("XpGain") > XpBefore + .8f && T->Meta.Sum("Crowd") > CrowdBefore + .5f, "RushHour doubles XP and swells the crowd while active");
	Say.Drive(T, 42.f);
	TripDeals::State(S);
	Say(!S.bRushActive && T->Meta.Counts().FindRef("DealRushesWon") >= 1.f && FMath::Abs(T->Meta.Sum("Crowd") - CrowdBefore) < .05f, "surviving RushHour pays the bonus and clears the surge");

	// 8b. Unlocked Deal features soften costs and boost rewards.
	Book.OpenAll();
	T = Say.Open(171); Say.Drive(T, 2.f);
	const float FoeHitsClean = T->Meta.Sum("FoeHits");
	TripDeals::OfferNow(*T, "CursedCard", true); TripDeals::AcceptNow(*T);
	const float FoeHitsInsured = T->Meta.Sum("FoeHits") - FoeHitsClean;
	TripDeals::OfferNow(*T, "EliteBet", true); TripDeals::AcceptNow(*T);
	TripDeals::State(S);
	Say(FoeHitsInsured > .14f && FoeHitsInsured < .19f && S.BetLeft > 31.f, "DealInsurance softens curses and DealGrace adds 6s to elite bets");
	Book.Forget();

	// 9. Clever decision helper says yes when healthy/ready and no when hurt/stacked.
	T = Say.Open(18); Say.Drive(T, 2.f);
	T->Health = T->CarMax();
	TripDeals::OfferNow(*T, "BloodChest", true);
	const bool bCleverFull = TripDeals::ShouldTakeClever(*T);
	T->Health = T->CarMax() * .35f;
	const bool bCleverLow = TripDeals::ShouldTakeClever(*T);
	Say(bCleverFull && !bCleverLow, "clever policy accepts BloodChest at full health and rejects it at low health");

	// 10. Save & Resume (TripSave) preserves curses, swaps, timers, and offered state identically.
	FTripSave::Forget();
	T = Say.Open(19); Say.Drive(T, 22.f);
	TripDeals::OfferNow(*T, "CursedCard", true); TripDeals::AcceptNow(*T);
	TripDeals::OfferNow(*T, "ScrapSwap", true); TripDeals::AcceptNow(*T);
	TripDeals::OfferNow(*T, "RushHour", true); TripDeals::AcceptNow(*T);
	TripDeals::OfferNow(*T, "BloodChest", false);
	const FString PicBefore = FSafeFile::MakeText(FTripSave::Picture(*T));
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "a trip with active deals can be saved");
	FTripSave::GoOnNext();
	ARoadTrip* R = Say.Open(20);
	TripDeals::State(S);
	const FString PicAfter = FSafeFile::MakeText(FTripSave::Picture(*R));
	Say(S.Curses == 1 && S.Swaps == 1 && S.bRushActive && S.bOffered && S.Name == "BloodChest", "resuming restores curses, swaps, rush timer, and roadside offer");
	Say(PicAfter == PicBefore, "TripSave snapshot matches byte-for-byte after resume");
	FTripSave::Forget();

	// 11. Leaving clears all state so ordinary rounds are untouched.
	TheTripDeals().Leave();
	TripDeals::State(S);
	Say(!S.bOffered && S.Curses == 0 && S.Swaps == 0 && !S.bBetActive && !S.bRushActive && !S.bEarlyBossPending, "Leave clears all deal state cleanly");
	Book.Forget();
});
