#include "TripCards.h"
#include "TripSets.h"
#include "TripTables.h"

namespace
{
	TArray<FTripPart> Parts;
	bool bRead = false;

	void ReadParts()
	{
		Parts.Reset();
		TripTables::Read(TEXT("trip_cards.csv"), [](const FDataRow& R)
		{
			if (!R.Flag("Ready")) return;
			FTripPart P;
			P.Name = FName(*R.Cells[0]);
			P.Title = R.Text("DisplayName"); P.What = R.Text("What");
			const FString Kind = R.Text("Kind");
			P.Kind = Kind == TEXT("Souvenir") ? ETripCard::Souvenir : Kind == TEXT("Rule") ? ETripCard::Rule : Kind == TEXT("TuneUp") ? ETripCard::TuneUp : ETripCard::Stunt;
			P.Stat = R.Name("Stat"); P.Stat2 = R.Name("Stat2");
			P.Value = R.Num("Value"); P.Value2 = R.Num("Value2");
			P.Rarity = R.Int("Rarity");
			Parts.Add(P);
		});
		bRead = Parts.Num() > 0; // an empty answer isn't kept: whoever asks before the folder is known would leave every trip without stunts, souvenirs and rules
	}
}

const TArray<FTripPart>& TripCards::All()
{
	if (!bRead) ReadParts();
	return Parts;
}

void TripCards::Reload() { ReadParts(); }

const FTripPart* TripCards::Find(FName Name) { return All().FindByPredicate([Name](const FTripPart& P) { return P.Name == Name; }); }

int32 TripCards::Count(const TArray<FTripHas>& In, FName Name)
{
	for (const FTripHas& H : In) if (H.Name == Name) return H.Count;
	return 0;
}

const TCHAR* TripCards::KindName(ETripCard Kind)
{
	switch (Kind)
	{
	case ETripCard::Weapon: return TEXT("Weapon");
	case ETripCard::Effect: return TEXT("Effect");
	case ETripCard::Stunt: return TEXT("Stunt");
	case ETripCard::Souvenir: return TEXT("Souvenir");
	case ETripCard::Rule: return TEXT("New rule");
	case ETripCard::TuneUp: return TEXT("Tune-up");
	case ETripCard::Merge: return TEXT("Merge");
	case ETripCard::Keep: return TEXT("Keep both");
	case ETripCard::Gold: return TEXT("Gold");
	case ETripCard::Lap: return TEXT("Lap");
	}
	return TEXT("");
}

FString TripCards::What(const FLoadout& Load, FName Name)
{
	if (Name == "RoofTower") return TEXT("A tiny tower rides on your roof and shoots at everybody");
	if (const FWeaponInfo* W = Load.Weapon(Name)) return W->What;
	if (const FEffectInfo* E = Load.Effect(Name)) return E->What;
	const FTripPart* P = Find(Name);
	return P ? P->What : FString();
}

FString TripCards::Title(const FLoadout& Load, FName Name)
{
	if (const FWeaponInfo* W = Load.Weapon(Name)) return W->DisplayName;
	if (const FEffectInfo* E = Load.Effect(Name)) return E->DisplayName;
	if (const FTripPart* P = Find(Name)) return P->Title;
	// What a set did is counted under its name, and the driver's special under that one.
	if (const FTripSet* S = FTripSets::Find(Name)) return S->Title;
	return Name == "Special" ? FString(TEXT("Your special")) : Name == "Ranks" ? FString(TEXT("Your car's own rule")) : Name.ToString();
}

bool TripCards::NeedsTowers(FName Weapon) { return Weapon == "LightningLink" || Weapon == "StormGrid"; }
