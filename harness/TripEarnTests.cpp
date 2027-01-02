// What is there at the start of Road Trip, what opens the rest, and the shop between trips. Part of play tripkeys.
#include "Stage.h"
#include "Arsenal.h"
#include "GameData.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripSettings.h"
#include "TripShop.h"
#include "TripTables.h"
#include <cstdio>
#include <set>

int TestTripEarn()
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); };
	const bool bLocks = TripSettings::bChallenges; TripSettings::bChallenges = true;
	FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.Pick("Route", "CoastRoad"); Book.Begin();
	// How many cards of each kind are open.
	const auto Pool = [&Book]
	{
		TArray<int32> N; N.Init(0, 5);
		for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows) { const FName W(*R.Cells[0]); N[0] += R.Text("Kind") != TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(W) && Book.IsOpen("Card", W); }
		for (const FDataRow& R : FGameData::Get().Table(TEXT("effects")).Rows) N[1] += Book.IsOpen("Card", FName(*R.Cells[0]));
		for (const FTripPart& P : TripCards::All()) if (Book.IsOpen("Card", P.Name)) { if (P.Kind == ETripCard::Stunt) ++N[2]; if (P.Kind == ETripCard::Souvenir) ++N[3]; if (P.Kind == ETripCard::Rule) ++N[4]; }
		return N;
	};
	const TArray<int32> New = Pool();
	Say(New[0] == 9 && New[1] == 9 && New[2] == 4 && New[3] == 8 && New[4] == 3, "somebody new has 9 weapons, 9 effects, 4 stunts, 8 souvenirs and 3 rules: " + std::to_string(New[0]) + " " + std::to_string(New[1]) + " " + std::to_string(New[2]) + " " + std::to_string(New[3]) + " " + std::to_string(New[4]));
	// At least two pairs of weapons can merge from the first trip on.
	int32 Pairs = 0; for (const FDataRow& R : FGameData::Get().TripTable(TEXT("super_weapons")).Rows) Pairs += Book.IsOpen("Card", R.Name("Weapon1")) && Book.IsOpen("Card", R.Name("Weapon2")) && (Book.IsOpen("Card", R.Name("EffectNeeded")) || (R.Name("Effect2") != "None" && Book.IsOpen("Card", R.Name("Effect2"))));
	Say(Pairs >= 2, std::to_string(Pairs) + " pairs of them can merge");
	// Whoever played before there were locks keeps what was open then.
	Book.Read(TEXT("{\"Totals\":{\"Trips\":4}}")); const TArray<int32> Old = Pool();
	Say(Old[0] == 23 && Old[1] == 18 && Old[2] == 8 && Old[3] == 20 && Old[4] == 3, "an old hand keeps 23, 18, 8, 20 and 3: " + std::to_string(Old[0]) + " " + std::to_string(Old[1]) + " " + std::to_string(Old[2]) + " " + std::to_string(Old[3]) + " " + std::to_string(Old[4]));
	Book.Forget();

	// Every line of the table asks for something that is counted and opens something that is there.
	std::set<std::string> Names, Shop; int32 Wrong = 0, Goals = 0;
	TripTables::Read(TEXT("trip_shop.csv"), [&](const FDataRow& R) { Shop.insert(ToUtf8(*R.Cells[0])); if (R.Text("Icon").IsEmpty() || R.Int("Price") < 10 || R.Num("PerLevel") == 0.f) { ++Wrong; Say(false, "shop: " + ToUtf8(*R.Cells[0])); } });
	TripTables::Read(TEXT("trip_goals.csv"), [&](const FDataRow& R)
	{
		++Goals; const FName Kind = R.Name("OpensKind"), Opens = R.Name("Opens"); FString Front, Of; const FString Count = R.Text("Count"); const bool bOf = Count.Split(TEXT("@"), &Front, &Of);
		const auto Has = [](const TCHAR* T, FName N) { return FGameData::Get().Table(T).Find(N) != nullptr; };
		const auto Land = [](FName N) { bool b = false; TripTables::Read(TEXT("trip_zones.csv"), [&](const FDataRow& Z) { b |= FName(*Z.Cells[0]) == N; }); return b; };
		bool bGood = Names.insert(ToUtf8(*R.Cells[0])).second && !R.Text("What").IsEmpty();
		if (Kind == "Card") bGood &= TripCards::Find(Opens) || Has(TEXT("weapons"), Opens) || Has(TEXT("effects"), Opens);
		if (Kind == "Skill" || Kind == "Skill3") bGood &= Has(TEXT("weapons"), Opens);
		if (Kind == "Target") bGood &= Has(TEXT("enemies"), Opens);
		if (Kind == "Local") bGood &= Land(Opens);
		if (Kind == "Ware") bGood &= Shop.count(ToUtf8(*Opens.ToString())) > 0;
		if (bOf && Front == TEXT("Beat")) bGood &= Has(TEXT("enemies"), FName(*Of));
		if (bOf && Front == TEXT("With")) bGood &= Has(TEXT("weapons"), FName(*Of));
		if (!bGood) { ++Wrong; Say(false, "goal " + ToUtf8(*R.Cells[0])); }
	});
	TripTables::Read(TEXT("trip_goals.csv"), [&](const FDataRow& R) { if (R.Name("After") != "None" && !Names.count(ToUtf8(*R.Text("After")))) { bool b = false; TripTables::Read(TEXT("trip_challenges.csv"), [&](const FDataRow& C) { b |= C.Cells[0] == R.Text("After"); }); if (!b) { ++Wrong; Say(false, "after what? " + ToUtf8(*R.Cells[0])); } } });
	Say(!Wrong && Goals > 150, std::to_string(Goals) + " goals open something real");

	// The shop.
	const auto Ware = [&Book](FName Key) { for (const FTripWare& W : Book.Shop()) if (W.Key == Key) return W; return FTripWare(); };
	Book.Pay(1000000);
	Say(!Ware("RoofBox").bOpen && !Ware("RoofBox").How.IsEmpty() && !Book.Buy("RoofBox"), "something in the shop has to be opened first and says how");
	Book.Meet("Matchmaker"); Say(Book.IsNew("Ware", "RoofBox") && Book.Buy("RoofBox") && !Book.Buy("RoofBox"), "then it can be bought, and only as often as there are levels");
	Say(Book.Buy("Practice.Buggy") == false, "parts for one car are locked too"); Book.Meet("BarnDoor"); Book.Meet("ReadTheManual"); Book.Meet("NoRoomLeft");
	Say(Book.Buy("Practice.Buggy") && Book.Buy("Practice.Buggy") && Book.Buy("BigGun.Buggy") && Book.Buy("RoofCargo.Buggy") && Book.Extras("Motorcycle").FindRef("StuntLevel") == 0.f && Book.Extras("Buggy").FindRef("StuntLevel") == 2.f, "and count for this car alone");
	Book.Meet("ShinyEnough"); const int32 Cheap = Ware("Wax").Price; for (int i = 0; i < 40; ++i) Book.Buy("Wax"); Say(Book.Level("Wax") == 40 && Ware("Wax").Price > Cheap && !Ware("Wax").IsFull() && Book.Extras("Buggy").FindRef("Damage") > .15f, "one thing has no end and gets dearer");
	for (const char* Goal : { "KingDown", "OldDogs", "Licensed", "PackedLunch", "BaggageDown", "OwnPlan" }) Book.Meet(Goal);
	for (const char* W : { "HouseRules", "BackSeat", "StuntPlace", "LunchBox", "MailOrder", "RoadMap" }) if (!Book.Buy(W)) Say(false, std::string("buys ") + W);
	Book.Meet("GoodSquirtGun"); Book.Meet("KnowSurfer"); Book.Meet("LocalCoast");
	{
		const float Density = TripSettings::Density, Rate = TripSettings::XpRate; TripSettings::Density = .05f; TripSettings::XpRate = 0.f;
		UWorld* W = FStage::Open(TEXT("-TripSeed=4"), 4); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
		const auto Go = [&](float S) { for (; S > 0.f; S -= 1.f / 60.f) { T->HealCar(T->CarMax()); W->Step(1.f / 60.f); } };
		FLoadout& Load = T->Arms()->Load;
		Say(Load.WeaponLevel("SquirtGun") == 3, "the first weapon starts higher, by the shop and by a challenge: " + std::to_string(Load.WeaponLevel("SquirtGun")));
		Say(T->Meta.Stunt("SidewaysSplash") == 3 && T->Meta.StuntPlaces() == 4, "so does the car's stunt, and there is room for a fourth");
		int32 Things = 0; for (const FTripHas& H : T->Meta.Souvenirs) Things += H.Count; Say(Things >= 4, "souvenirs come along: " + std::to_string(Things));
		Go(3.f); Say(T->IsPicking() && T->Meta.About() == ETripPick::Rule && T->Meta.Cards(*T).Num() == 3, "the trip begins with a rule to choose"); while (T->IsPicking()) T->Choose(0); Go(1.f);
		Say(T->Meta.AtHome() > .1f, "the beach is a place the player knows");
		for (const FName N : Load.WeaponNames()) if (Load.Weapons.Num() < 6 && !Load.WeaponLevel(N) && Load.Weapon(N)->bReady && !Load.Weapon(N)->bSuper) Load.Give(N, 1);
		const auto NewOnes = [&Load] { int32 N = 0; for (const FOffer& O : Load.Possible()) N += !O.bEffect && !O.From; return N; };
		const int32 Six = NewOnes(); for (const FOffer& O : Load.Possible()) if (!O.bEffect && !O.From) { Load.Give(O.Name, 1); break; }
		Say(Six > 0 && Load.Weapons.Num() == 7 && NewOnes() == 0, "a seventh weapon fits and an eighth doesn't");
		int32 Boxes = T->Loot()->Boxes.Num(); T->News.RoundSeconds = T->News.ExactSeconds = 181.; Go(.3f); Say(T->Loot()->Boxes.Num() > Boxes || T->IsPicking(), "the mail order comes at minute 3");
		TripSettings::Density = Density; TripSettings::XpRate = Rate;
	}
	const int32 Had = Book.Money(), Cost = Book.Spent(); Say(Cost > 0 && Book.Refund() == Cost && Book.Money() == Had + Cost && !Book.Level("RoofBox") && !Book.Spent(), "everything can be given back");
	// The page shows every group, and its last tile asks once more.
	FTripTilePage& Page = TripShop::Page(); bool bAll = true; for (int i = 1; i < Page.Filters().Num(); ++i) bAll &= Page.Tiles(i).Num() > 0; Say(bAll && Page.Tiles(0).Num() > 50, "every group in the shop has something in it");
	Book.Forget(); TripSettings::bChallenges = bLocks;
	return Failed;
}
