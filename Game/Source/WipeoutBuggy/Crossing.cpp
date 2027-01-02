#include "Crossing.h"
#include "Challenges.h"
#include "GameData.h"
#include "LootScreen.h"
#include "Profile.h"
#include "TripBook.h"
#include "TripLadders.h"
#include "Trophies.h"
#include "TrophyDesk.h"

namespace CrossingLocal
{
	TMap<FName, TSet<FName>> Mine;
}

void Crossing::Hear(const UProfile& Me)
{
	using namespace CrossingLocal;
	Mine.Reset();
	const auto Look = [&](FName Kind, const TCHAR* Table)
	{
		TSet<FName>& Has = Mine.FindOrAdd(Kind);
		for (const FDataRow& R : FGameData::Get().Table(Table).Rows) if (const FName N(*R.Cells[0]); Me.Owns(Kind, N)) Has.Add(N);
	};
	Look("Car", TEXT("cars")); Look("Driver", TEXT("drivers"));
	if (Me.Owns("Tower", "Gnorman")) Mine.FindOrAdd("Tower").Add("Gnorman");
}

bool Crossing::Owns(FName Kind, FName Name)
{
	const TSet<FName>* Has = CrossingLocal::Mine.Find(Kind);
	return Has && Has->Contains(Name);
}

bool Crossing::Settle(UProfile& Me)
{
	bool bAny = false;
	const auto Give = [&](FName Kind, FName Name, const TCHAR* Table)
	{
		if (Me.Owns(Kind, Name) || !UProfile::InGame(Kind, Name)) return;
		Me.UnlockFree(Kind, Name);
		bAny = true;
		const FDataRow* R = FGameData::Get().Table(Table).Find(Name);
		UTrophyDesk::Tell(TEXT("From Survival to your garage"), R ? R->Text("DisplayName") : Name.ToString(), Kind == "Driver" ? FChallenges::Icon(Name) : Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Name));
	};
	// What was driven, not what F1 pretends.
	const auto AtTop = [](FName Who) { const int32 Most = TripLadders::Most(Who); return Most > 0 && TripLadders::Miles(Who) >= TripLadders::Needs(Who, Most); };
	for (const FName C : TripLadders::Cars()) if (AtTop(C)) Give("Car", C, TEXT("cars"));
	for (const FName D : TripLadders::Drivers()) if (AtTop(D)) Give("Driver", D, TEXT("drivers"));
	if (!Me.Owns("Tower", "Gnorman") && FTrophies::Get().Number("TideGnorman") > 0.)
	{
		Me.Unlock("Tower", "Gnorman");
		bAny = true;
		UTrophyDesk::Tell(TEXT("He comes along to Wipeout too"), TEXT("Gnorman"), TEXT("tower-gnorman"));
	}
	return bAny;
}
