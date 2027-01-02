// What goes on when a weapon has no levels left: gold, one way at a time. Also the cards that come more often because they belong to the car's set.
#include "TripMeta.h"
#include "Arsenal.h"
#include "FxField.h"
#include "BuggyPawn.h"
#include "RoadTrip.h"
#include "TripSettings.h"
#include "TripSound.h"

namespace
{
	struct FWay { FName Name; const TCHAR* Title; float Damage, Rate, Area; int32 Count; };
	const FWay Ways[] = { { "Heavy", TEXT("Heavy"), .5f, 0.f, 0.f, 0 }, { "Quick", TEXT("Quick"), 0.f, .35f, 0.f, 0 }, { "Wide", TEXT("Wide"), .15f, 0.f, .22f, 0 }, { "Double", TEXT("Double"), .1f, 0.f, 0.f, 1 } };
	/** A rare one gives half as much again, an epic one twice as much. */
	float Times(int32 Rarity) { return TripSettings::GoldWorth * (Rarity == 2 ? 2.f : Rarity == 1 ? 1.5f : 1.f); }
	const FWay* Of(FName Name) { for (const FWay& W : Ways) if (W.Name == Name) return &W; return nullptr; }
	int32 Percent(float Share) { return FMath::RoundToInt(Share * 100.f); }
	constexpr float LastOne = .75f;

	/** More of them only helps where the weapon counts them. The others hit harder for it, and so does this. */
	bool Adds(const FLoadout& Load, FName Weapon) { const FWeaponInfo* W = Load.Weapon(Weapon); return W && W->MoreDamage <= 0.f; }

	FString Words(const FLoadout& Load, FName Weapon, const FWay& W, float T)
	{
		if (W.Name == "Heavy") return FString::Printf(TEXT("Hits %d%% harder"), Percent(W.Damage * T));
		if (W.Name == "Quick") return FString::Printf(TEXT("Fires %d%% faster"), Percent(W.Rate * T));
		if (W.Name == "Wide") return FString::Printf(TEXT("Covers %d%% more ground and hits %d%% harder"), Percent(W.Area * T), Percent(W.Damage * T));
		return FString::Printf(TEXT("One more at a time and hits %d%% harder"), Percent(W.Damage * T));
	}
}

TArray<FName> FTripMeta::CanGold(const ARoadTrip& Trip) const
{
	TArray<FName> Out_;
	if (!TripSettings::bGold) return Out_;
	const FLoadout& Load = Trip.Weapons->Load;
	const int32 Most = FMath::RoundToInt(FGameData::Get().Rule("WeaponMaxLevel"));
	for (const FCarried& C : Load.Weapons)
	{
		const FWeaponInfo* W = Load.Weapon(C.Name);
		if (W && (W->bSuper || C.Level >= Most) && Gold(C.Name) < GoldLevels) Out_.Add(C.Name);
	}
	return Out_;
}

FTripCard FTripMeta::GoldCard(ARoadTrip& Trip, FName Weapon)
{
	const FLoadout& Load = Trip.Weapons->Load;
	const float Luck = Load.Power.Luck, R = Dice.FRand();
	const FWay& W = Ways[Dice.RandHelper(Adds(Load, Weapon) ? 4 : 3)];
	FTripCard C;
	C.Name = Weapon; C.Kind = ETripCard::Gold; C.Way = W.Name;
	C.Rarity = R < .06f + .08f * Luck ? 2 : R < .28f + .25f * Luck ? 1 : 0;
	C.From = Gold(Weapon); C.Level = C.From + 1;
	C.Title = TripCards::Title(Load, Weapon);
	C.What = Words(Load, Weapon, W, Times(C.Rarity));
	if (C.Level == GoldLevels) C.What += FString::Printf(TEXT(". The last one adds %d%% more"), Percent(LastOne));
	C.Detail = FString::Printf(TEXT("Gold %d of %d"), C.Level, GoldLevels);
	return C;
}

bool FTripMeta::FindGold(ARoadTrip& Trip, FTripCard& To, TConstArrayView<FName> NotThese)
{
	TArray<FName> Can = CanGold(Trip);
	Can.RemoveAll([&](FName N) { return NotThese.Contains(N) || Deck.ContainsByPredicate([N](const FTripCard& C) { return C.Name == N; }); });
	if (Can.IsEmpty()) return false;
	To = GoldCard(Trip, Can[Dice.RandHelper(Can.Num())]);
	return true;
}

void FTripMeta::GiveGold(ARoadTrip& Trip, FName Weapon, FName Way)
{
	const FTripCard* On = Deck.FindByPredicate([&](const FTripCard& C) { return C.Kind == ETripCard::Gold && C.Name == Weapon && C.Way == Way; });
	const FWay* W = Of(Way);
	if (!W) W = &Ways[Dice.RandHelper(3)];
	if (!Trip.Weapons->Load.WeaponLevel(Weapon) || Gold(Weapon) >= GoldLevels) return;
	const float T = Times(On ? On->Rarity : 0);
	FOwnPower& P = Trip.Weapons->Load.Own.FindOrAdd(Weapon);
	P.Damage += W->Damage * T; P.Rate += W->Rate * T; P.Area += W->Area * T; P.Count += W->Count;
	const int32 NowGold = ++Golds.FindOrAdd(Weapon);
	if (NowGold == GoldLevels) P.Damage += LastOne;
	TripSound::Play2D(Trip, NowGold == GoldLevels ? FName("GoldMax") : FName("GoldPick"));
	Count("Gold", 1.f);
	Trip.Effects->Burst(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), 14, 1.1f, FLinearColor(1.f, .78f, .1f), FLinearColor(1.f, .95f, .6f), 2.f);
}

/** Its power comes along in FLoadout::Merge. The gold starts again, because this is a new weapon. */
void FTripMeta::Merged(ARoadTrip& Trip, FName Super)
{
	if (const FRecipe* R = Trip.Weapons->Load.Recipe(Super)) { Golds.Remove(R->Weapon1); Golds.Remove(R->Weapon2); }
}

/** A car on its way to a set finds more of it, or nobody would ever see what six of them do. */
void FTripMeta::ForTheSet(ARoadTrip& Trip, TConstArrayView<FName> NotThese)
{
	const int32 Lead = TripSettings::bSets ? Sets.Leading() : INDEX_NONE;
	if (Lead == INDEX_NONE || Sets.Has(Lead) >= FTripSets::Needs[2] || Deck.IsEmpty() || Dice.FRand() >= TripSettings::SetShare) return;
	const TArray<FName>& Members = FTripSets::All()[Lead].Members;
	const auto New = [&](const FTripCard& C) { return Members.Contains(C.Name) && !C.From; };
	if (Deck.ContainsByPredicate(New)) return;
	const FLoadout& Load = Trip.Weapons->Load;
	TArray<FOffer> Can = Load.Possible();
	Can.RemoveAll([&](const FOffer& O) { return O.From || !Members.Contains(O.Name) || NotThese.Contains(O.Name); });
	if (Can.IsEmpty()) return;
	FOffer O = Can[Dice.RandHelper(Can.Num())];
	O.To = 1; Lift(Trip, O);
	Load.Describe(O);
	// Never in the place of something that teaches a trick.
	for (int32 i = Deck.Num() - 1; i >= 0; --i) if (!Deck[i].bEvolves && Deck[i].Kind != ETripCard::Stunt) { Deck[i] = Card(Trip, O); return; }
}

float FTripMeta::BossRam() const
{
	return (1.f + .25f * Sets.Tier("Ram")) * (1.f + .25f * Stunts.Snow) * (1.f + .25f * FMath::Min(Sum("Ram"), 1.f)) * (Rule("WideLoad") ? 1.15f : 1.f) * (Special.Ram() > 1.f ? 1.5f : 1.f);
}
