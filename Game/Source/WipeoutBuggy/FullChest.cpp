// A chest when nothing on the car can get better any more: one of three cards that are always worth something. XP for towers, garage points, or repairs.
// Whoever doesn't want to choose every time picks one for the rest of the round. A new place or level still brings the usual cards, because ALootField::Deal asks for those first.
#include "LootField.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	float Said(float Asked, const TCHAR* Rule) { return Asked >= 0.f ? Asked : FGameData::Get().Rule(Rule); }
	int32 Percent(float Share) { return FMath::RoundToInt(FMath::Clamp(Share, 0.f, 1.f) * 100.f); }

	/** Towers a repair does something for, each merged one once. */
	TArray<ATowerActor*> Hurt(const ARoundGame& Game)
	{
		TArray<ATowerActor*> Out;
		for (ATowerActor* T : Game.AllTowers())
		{
			if (!T) continue;
			if (ATowerActor* Whole = MergedTowers::Whole(Game, *T)) T = Whole;
			if (T->IsBroken() || T->Health < T->MaxHealth - .5f) Out.AddUnique(T);
		}
		return Out;
	}
}

const TCHAR* ALootField::NameOf(EFullPrize Kind) { return Kind == EFullPrize::Xp ? TEXT("XP for towers") : Kind == EFullPrize::Points ? TEXT("Garage points") : Kind == EFullPrize::Repair ? TEXT("Repairs") : TEXT("Ask me"); }

int32 ALootField::XpNow() const
{
	// Upgrades cost more and more, and so a later chest brings more.
	return FMath::RoundToInt(Said(FullXp, TEXT("FullChestXp")) + FGameData::Get().Rule("FullChestXpMore") * FMath::Max(WaveNow() - FGameData::Get().Rule("FullChestXpFrom"), 0.f));
}

int32 ALootField::PointsNow() const
{
	// Somebody else's round and a test pay nothing, like everywhere else.
	if (!Round || !Round->HasSetup() || Round->FromMoment() || Round->bQuiet) return 0;
	return FMath::RoundToInt((FullPoints >= 0.f ? FullPoints : FGameData::Get().Table("garage_points").Get(TEXT("FullChest")).Num("Points")) * Round->DifficultyInfo().GaragePoints);
}

EFullPrize ALootField::BestFull() const
{
	if (Round->TankShare() < .75f || Round->CarHealth() < Round->CarMax() * .4f) return EFullPrize::Repair;
	return EFullPrize::Xp;
}

TArray<FFullOffer> ALootField::FullOffers() const
{
	TArray<FFullOffer> Out;
	const EFullPrize Best = BestFull();
	{
		FFullOffer O; O.Kind = EFullPrize::Xp; O.Name = TEXT("XP for towers"); O.What = TEXT("Build and upgrade towers with it.");
		O.Lines = { FString::Printf(TEXT("+%d XP"), XpNow()), FString::Printf(TEXT("%d XP to %d XP"), Round->Xp, Round->Xp + XpNow()) };
		Out.Add(O);
	}
	{
		FFullOffer O; O.Kind = EFullPrize::Points; O.Name = TEXT("Garage points"); O.What = TEXT("For your cars. You keep them, even if you lose this round.");
		const int32 More = PointsNow();
		O.Lines = More ? TArray<FString>{ FString::Printf(TEXT("+%d garage points"), More), FString::Printf(TEXT("%d from chests this round"), Points) } : TArray<FString>{ TEXT("Practice pays none") };
		Out.Add(O);
	}
	{
		FFullOffer O; O.Kind = EFullPrize::Repair; O.Name = TEXT("Repairs"); O.What = TEXT("Fixes the tank, your car and your towers a bit.");
		const float Tank = Round->TankShare(), Car = Round->CarHealth() / FMath::Max(Round->CarMax(), 1.f);
		const float TankTo = FMath::Min(Tank + Said(FullTank, TEXT("FullChestTank")) * .01f, 1.f), CarTo = FMath::Min(Car + Said(FullCar, TEXT("FullChestCar")) * .01f, 1.f);
		const int32 Towers = Hurt(*Round).Num();
		if (Percent(TankTo) > Percent(Tank)) O.Lines.Add(FString::Printf(TEXT("Tank %d%% to %d%%"), Percent(Tank), Percent(TankTo)));
		if (Percent(CarTo) > Percent(Car)) O.Lines.Add(FString::Printf(TEXT("Car %d%% to %d%%"), Percent(Car), Percent(CarTo)));
		if (Towers) O.Lines.Add(FString::Printf(TEXT("%d damaged tower%s"), Towers, Towers == 1 ? TEXT("") : TEXT("s")));
		if (O.Lines.IsEmpty()) O.Lines.Add(TEXT("Everything is whole"));
		Out.Add(O);
	}
	for (FFullOffer& O : Out) O.bBest = O.Kind == Best;
	return Out;
}

void ALootField::GiveFull(EFullPrize Kind)
{
	FString Got;
	const double Clock = Now();
	if (Kind == EFullPrize::Points)
	{
		const int32 More = PointsNow();
		Points += More;
		// Paid right away, so a lost round keeps them. The profile knows how much this round has had: going on from an older save doesn't pay twice.
		UProfile* Me = More ? UProfile::Get(Round) : nullptr;
		if (Me) Me->PayChests(Round->Seed(), Points);
		Got = More ? FString::Printf(TEXT("+%d garage points"), More) : FString(TEXT("Practice pays no garage points"));
	}
	else if (Kind == EFullPrize::Repair)
	{
		const int32 TankWas = Percent(Round->TankShare());
		const float CarWas = Round->CarHealth();
		Round->FillTank(Round->TankNow() / FMath::Max(Round->TankShare(), .0001f) * Said(FullTank, TEXT("FullChestTank")) * .01f);
		Round->HealCar(Round->CarMax() * Said(FullCar, TEXT("FullChestCar")) * .01f);
		const TArray<ATowerActor*> Towers = Hurt(*Round);
		const float Share = Said(FullTowers, TEXT("FullChestTowers")) * .01f;
		if (Share > 0.f) for (ATowerActor* T : Towers) if (T->IsBroken()) T->Repair(); else T->Health = FMath::Min(T->Health + T->MaxHealth * Share, T->MaxHealth);
		if (Share > 0.f && Towers.Num()) Round->LinkTowers();
		const auto Add = [&Got](const FString& S) { Got += (Got.IsEmpty() ? TEXT("") : TEXT(", ")) + S; };
		if (Percent(Round->TankShare()) > TankWas) Add(FString::Printf(TEXT("Tank %d%% to %d%%"), TankWas, Percent(Round->TankShare())));
		if (Round->CarHealth() > CarWas + .5f) Add(FString::Printf(TEXT("car +%d health"), FMath::RoundToInt(Round->CarHealth() - CarWas)));
		if (Share > 0.f && Towers.Num()) Add(FString::Printf(TEXT("%d tower%s fixed"), Towers.Num(), Towers.Num() == 1 ? TEXT("") : TEXT("s")));
		if (Got.IsEmpty()) Got = TEXT("Everything was whole");
	}
	else
	{
		const int32 More = XpNow();
		Round->Xp += More;
		Round->News.XpEarned += More; Round->News.XpGained = Clock;
		Got = FString::Printf(TEXT("+%d XP for towers"), More);
	}
	// In the line where tricks show up.
	Round->News.Trick = Clock; Round->News.TrickText = TEXT("Chest: everything is maxed"); Round->News.TrickWorth = Got;
	Picks.Add(FString::Printf(TEXT("%d full chest, %s"), WaveNow(), *Got));
	Round->Noise2D("RepairDone");
}

void ALootField::TakeFull(EFullPrize Kind, bool bAlways)
{
	if (!IsFullChest() || bTook || Kind == EFullPrize::None) return;
	bTook = true;
	if (bAlways) Always = Kind;
	GiveFull(Kind);
}
