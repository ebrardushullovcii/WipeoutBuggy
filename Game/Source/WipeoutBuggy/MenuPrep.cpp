// The pages before a round: map, driver and car, towers, and the garage. See MenuScreens.h.
#include "MenuScreens.h"
#include "PhoneApp.h"
#include "PhoneQuickStart.h"
#include "Algo/Find.h"
#include "DriverVoice.h"
#include "Fingers.h"
#include "NewCars.h"
#include "BuildRules.h"
#include "FirstHour.h"
#include "FlyerFacts.h"
#include "LootScreen.h"
#include "PhoneSheet.h"
#include "MapActors.h"
#include "GameData.h"
#include "Misc/PackageName.h"
#include "RaceData.h"
#include "RaceBonuses.h"
#include "MenuRaceCar.h"
#include "RaceFeel.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "Engine/GameInstance.h"
#include "UObject/StrongObjectPtr.h"
#include "CarStart.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TunePanel.h"
#include "Tutorial.h"

using namespace Sign;

namespace
{

	/** What the screens say about a map. Numbers come from the data once the map is in the game. */
	struct FMapCard { FName Name; const TCHAR* Title; const TCHAR* Text; const TCHAR* Small; const TCHAR* Big; };
	const FMapCard Maps[] = {
		{ "Coast", TEXT("Sunbreak Cay"), TEXT("Defend the tank. Build towers and ram the surfers."), TEXT("overview"), TEXT("overview") },
		{ "Redwater", TEXT("Redwater"), TEXT("A hot red canyon with a tall tank and nowhere to hide."), TEXT("map-redwater"), TEXT("map-redwater") },
		{ "Dam", TEXT("The giant dam"), TEXT("The biggest tank of all, and the Surfer king is on his way."), TEXT("map-dam"), TEXT("map-dam") },
		{ "Ship", TEXT("Unsinkable 7"), TEXT("A cruise ship that leans, and everything on deck slides along."), TEXT("map-ship"), TEXT("map-ship") },
		{ "Corn", TEXT("Crop Circle County"), TEXT("Drive the tall corn flat, and the surfers follow your lanes."), TEXT("map-corn"), TEXT("map-corn") },
		{ "Airport", TEXT("Lost Luggage International"), TEXT("Turn the luggage belts around, and stay off the runway for Flight 9."), TEXT("map-airport"), TEXT("map-airport") },
		{ "Ski", TEXT("Off-Piste"), TEXT("Land a long jump on a snowy slope to start an avalanche."), TEXT("map-ski"), TEXT("map-ski") },
		{ "Moon", TEXT("Moon Beach"), TEXT("Hardly any gravity and very long jumps. Mind the edge."), TEXT("map-moon"), TEXT("map-moon") } };
	/** The first three are always there, also while they are locked. The others show up once their level is in the game. */
	TArray<int32> MapTiles()
	{
		TArray<int32> Out;
		for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Maps); ++i) if (i < 3 || UProfile::InGame("Map", Maps[i].Name)) Out.Add(i);
		return Out;
	}
	/** A new map can be in the game before its picture is. Then its card stays plain. */
	bool HasPicture(const FMapCard& M)
	{
		static TMap<FName, bool> Known;
		if (const bool* Had = Known.Find(M.Name)) return *Had;
		return Known.Add(M.Name, FPackageName::DoesPackageExist(FString(TEXT("/Game/Art/Screens/")) + M.Small));
	}
	/** A map by the name on its card. */
	FString TitleOf(FName Map) { for (const FMapCard& M : Maps) if (M.Name == Map) return M.Title; return FGameData::Get().Table("maps").Get(Map).Text("DisplayName"); }
	const FName Difficulties[] = { "Easy", "Medium", "Hard" };
	const TCHAR* HowHardText[] = { TEXT("Fewer surfers. Good for a first try."), TEXT("A flood of surfers. Any car will do."), TEXT("Best with an upgraded car.") };

	struct FFace { FName Name; const TCHAR* Icon; const TCHAR* Who; };
	const FFace Drivers[] = {
		{ "NanaNitro", TEXT("driver-nana-nitro"), TEXT("A speed-obsessed grandma in racing goggles.") }, { "CaptainCrumbs", TEXT("driver-captain-crumbs"), TEXT("A seagull who can barely reach the wheel.") },
		{ "BigTuna", TEXT("driver-big-tuna"), TEXT("All his gear is far too large.") }, { "DJCoconut", TEXT("driver-dj-coconut"), TEXT("Never stops dancing. Wears a coconut.") }, { "Pinchy", TEXT("driver-pinchy"), TEXT("A crab steering with both claws.") },
		{ "ProfessorPuddle", TEXT("driver-professor-puddle"), TEXT("A scientist in a leaking diving suit.") }, { "TinaTorque", TEXT("driver-tina-torque"), TEXT("Fixes everything with tape.") }, { "LuckyLou", TEXT("driver-lucky-lou"), TEXT("A lost tourist with a terrible sunburn.") },
		{ "SirFloats", TEXT("driver-sir-floats"), TEXT("A knight in pool-float armor.") }, { "Kevin", TEXT("driver-kevin-the-intern"), TEXT("Has no idea what is going on.") },
		{ "ScaredyCrow", TEXT("driver-scaredy-crow"), TEXT("A scarecrow who is afraid of crows. One moved in.") }, { "BellaForte", TEXT("driver-bella-forte"), TEXT("Sings everything. Even directions.") }, { "CaptainJetlag", TEXT("driver-captain-jetlag"), TEXT("Is still on yesterday's time.") },
		{ "Brrnard", TEXT("driver-brrnard"), TEXT("The only yeti who is always cold.") }, { "AuntieGravity", TEXT("driver-auntie-gravity"), TEXT("Three eyes, and none of them on the road.") } };

	struct FCarFace { FName Name; const TCHAR* Title; const TCHAR* Icon; const TCHAR* Feel; };
	const FCarFace Cars[] = {
		{ "Buggy", TEXT("Buggy"), TEXT("buggy"), TEXT("Good at everything") }, { "Motorcycle", TEXT("Motorcycle"), TEXT("car-motorcycle"), TEXT("Very fast, very fragile") },
		{ "MonsterTruck", TEXT("Monster truck"), TEXT("car-monster-truck"), TEXT("Slow and tough") }, { "TowTruck", TEXT("Tow truck"), TEXT("car-tow-truck"), TEXT("Heavy, drags surfers") },
		{ "IceCreamTruck", TEXT("Ice cream truck"), TEXT("car-ice-cream-truck"), TEXT("Its music attracts surfers") },
		{ "Lawnmower", TEXT("Lawnmower"), TEXT("car-lawnmower"), TEXT("Small, slow and hungry") }, { "BumperCar", TEXT("Bumper car"), TEXT("car-bumper-car"), TEXT("Bounces off everything") },
		{ "SwanBoat", TEXT("Swan pedal boat"), TEXT("car-swan-boat"), TEXT("Slides a lot, loves water") }, { "Dragster", TEXT("Dragster"), TEXT("car-dragster"), TEXT("Fastest of all, hates corners") },
		{ "StretchLimo", TEXT("Stretch limo"), TEXT("car-stretch-limo"), TEXT("Long, tough, sweeps in drifts") },
		{ "SnowCat", TEXT("Snow cat"), TEXT("car-snow-cat"), TEXT("Slow, but never slips on ice") }, { "PopcornHarvester", TEXT("Popcorn harvester"), TEXT("car-popcorn-harvester"), TEXT("Corn and mud don't slow it") },
		{ "RunawayPiano", TEXT("Runaway piano"), TEXT("car-runaway-piano"), TEXT("Drifts well, even on a tilting ship") }, { "LostLuggage", TEXT("Lost luggage"), TEXT("car-lost-luggage"), TEXT("Races on belts, hates sand") },
		{ "FlyingSaucer", TEXT("Flying saucer"), TEXT("car-flying-saucer"), TEXT("Glides far, lands softly") },
		{ "ShoppingCart", TEXT("Shopping cart"), TEXT("car-shopping-cart"), TEXT("One wheel pulls to the left") } };
	/** The first five are always there, also while they are still coming soon. The others show up once they are in the game, and a secret one once this player has found it. */
	TArray<int32> CarTiles(const UProfile& Me)
	{
		TArray<int32> Out;
		for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Cars); ++i) if (i < 5 || (UProfile::InGame("Car", Cars[i].Name) && !Me.IsSecret(Cars[i].Name))) Out.Add(i);
		// By price, so the next car to save for is the next tile. A tile keeps the name it has for keys and tests, which is its place in the list above.
		Out.StableSort([](int32 A, int32 B) { return UProfile::PriceOf(Cars[A].Name) < UProfile::PriceOf(Cars[B].Name); });
		return Out;
	}
	/** What a car's row in data/car_extras.csv says: its trick's name, what the trick does, the ground it likes and what it does for towers. "UglyTakeoff" reads as "Ugly takeoff". */
	struct FCarWords { FString Trick, What, Ground, Towers; };
	FCarWords WordsOfCar(FName Car)
	{
		FCarWords Out;
		const FDataRow* R = FGameData::Get().Table("car_extras").Find(Car);
		if (!R || R->Name("Trick").IsNone()) return Out;
		for (const TCHAR C : R->Text("Trick")) { if (Out.Trick.Len() && FChar::IsUpper(C)) { Out.Trick += TEXT(' '); Out.Trick += FChar::ToLower(C); } else Out.Trick += C; }
		Out.What = R->Text("TrickWhat"); Out.Ground = FNewCars::GroundText(Car); Out.Towers = R->Text("TowerWhat");
		return Out;
	}

	/** Keep the action in the short line too. Some cars only earn extra boost on landings or drifts. */
	FString GroundInShort(const FString& Sentence)
	{
		return Sentence.Replace(TEXT(" fill a lot more boost"), TEXT(" give extra boost"));
	}

	/** Where the lines from the four signs end on each car, in the order of PartCards. */
	struct FCarView { FName Name; FVector2f Dot[4], Bend[4]; };
	const FCarView Views[] = {
		{ "Buggy", { { 600, 640 }, { 1330, 600 }, { 705, 690 }, { 1345, 835 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "Motorcycle", { { 640, 545 }, { 1065, 710 }, { 822, 655 }, { 1395, 860 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "MonsterTruck", { { 580, 545 }, { 1166, 490 }, { 720, 585 }, { 1365, 815 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		// The tow truck's armor line comes down behind the crane, and its suspension line passes under the hook. The ice cream truck's go around the cones, the scoop at the back and the banana.
		{ "TowTruck", { { 876, 692 }, { 1185, 672 }, { 596, 772 }, { 1318, 800 } }, { { 876, 300 }, { 1410, 300 }, { 468, 778 }, { 1410, 700 } } },
		{ "IceCreamTruck", { { 692, 660 }, { 1100, 702 }, { 596, 760 }, { 1318, 878 } }, { { 720, 300 }, { 1410, 300 }, { 468, 770 }, { 1442, 868 } } },
		{ "Lawnmower", { { 600, 540 }, { 1270, 628 }, { 730, 636 }, { 1330, 858 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "BumperCar", { { 576, 732 }, { 1200, 672 }, { 684, 919 }, { 1212, 919 } }, { { 500, 300 }, { 1390, 300 }, { 510, 700 }, { 1410, 740 } } },
		// The swan's engine is its pedals. The line comes down behind the crown, clear of head and beak.
		{ "SwanBoat", { { 640, 705 }, { 1125, 690 }, { 755, 850 }, { 1290, 912 } }, { { 510, 300 }, { 1230, 300 }, { 510, 700 }, { 1410, 700 } } },
		// The dragster's armor sits low at the back, so the suspension's line goes around under it.
		{ "Dragster", { { 550, 722 }, { 935, 663 }, { 712, 812 }, { 1411, 872 } }, { { 510, 300 }, { 1390, 300 }, { 470, 790 }, { 1420, 700 } } },
		{ "StretchLimo", { { 806, 702 }, { 1225, 765 }, { 634, 788 }, { 1335, 885 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "SnowCat", { { 760, 650 }, { 1200, 640 }, { 700, 716 }, { 1195, 840 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "PopcornHarvester", { { 542, 600 }, { 935, 682 }, { 640, 798 }, { 1112, 830 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "RunawayPiano", { { 820, 540 }, { 1325, 670 }, { 735, 752 }, { 1384, 872 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "LostLuggage", { { 700, 580 }, { 1290, 610 }, { 655, 838 }, { 1372, 872 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } },
		{ "FlyingSaucer", { { 840, 564 }, { 1176, 655 }, { 672, 821 }, { 1313, 821 } }, { { 520, 300 }, { 1390, 300 }, { 500, 700 }, { 1420, 700 } } },
		{ "ShoppingCart", { { 690, 520 }, { 795, 735 }, { 668, 800 }, { 1318, 885 } }, { { 510, 300 }, { 1410, 300 }, { 510, 700 }, { 1410, 700 } } } };
	const FCarView& ViewOf(FName Car) { for (const FCarView& V : Views) if (V.Name == Car) return V; return Views[0]; }

	/** What the sign on the picking page says about a car. The F1 menu can hold one of them to look at it, and that never buys or picks anything. */
	enum class ECarSign : uint8 { Driving, Mine, Sale, Short, Soon };
	static int32 SignToSee = 0;

	struct FTowerFace { FName Name; const TCHAR* Title; const TCHAR* Picture; const TCHAR* Role; };
	const FTowerFace TowerFaces[] = {
		{ "WaterCannon", TEXT("Water cannon"), TEXT("cannon-0"), TEXT("Pushes surfers back") }, { "Freezer", TEXT("Freezer"), TEXT("freezer-0"), TEXT("Slows and freezes surfers") },
		{ "GiantFan", TEXT("Giant fan"), TEXT("gusto-0"), TEXT("Drops flyers, lifts your car") }, { "LightningTower", TEXT("Lightning tower"), TEXT("livewire-0"), TEXT("Zaps groups, loves wet surfers") },
		{ "Decoy", TEXT("Decoy"), TEXT("decoy-0"), TEXT("Throws a bag surfers fight over") }, { "Whirlpool", TEXT("Whirlpool"), TEXT("whirlpool-0"), TEXT("Pulls surfers together") }, { "RampTower", TEXT("Ramp tower"), TEXT("ramp-0"), TEXT("Her ramp makes you fly") },
		{ "Lighthouse", TEXT("Lighthouse"), TEXT("lighthouse-0"), TEXT("Sets surfers on fire") }, { "LifeguardPost", TEXT("Lifeguard post"), TEXT("lifeguard-0"), TEXT("Blocks roads, repairs towers") },
		{ "MaxVolume", TEXT("Max Volume"), TEXT("max-0"), TEXT("Makes other towers hit harder") }, { "UrchinNursery", TEXT("Auntie Ouch"), TEXT("ouch-0"), TEXT("Puts sleeping urchins in the sand") },
		{ "HermitCrab", TEXT("Sublet"), TEXT("sublet-0"), TEXT("Walks over to the surfers") }, { "ShirtCannon", TEXT("Tank Topps"), TEXT("topps-0"), TEXT("His shirts turn surfers into friends") },
		{ "Signpost", TEXT("Norbert"), TEXT("norbert-0"), TEXT("Sends surfers the long way") }, { "Bank", TEXT("Clamantha"), TEXT("clamantha-0"), TEXT("Saves lost XP and pays it back") } };
	const FTowerFace* FaceOf(FName Name) { for (const FTowerFace& T : TowerFaces) if (T.Name == Name) return &T; return nullptr; }

	struct FPartCard { FName Name; const TCHAR* Icon; const TCHAR* Finished; FVector2f At; };
	const FPartCard PartCards[] = {
		{ "Armor", TEXT("part-armor"), TEXT("car health and ramming"), { 28, 160 } }, { "Engine", TEXT("part-engine"), TEXT("top speed"), { 1468, 160 } },
		{ "Suspension", TEXT("part-suspension"), TEXT("smoother landings"), { 28, 560 } }, { "Tires", TEXT("part-tires"), TEXT("grip on sand and mud"), { 1468, 560 } } };

	FName SpotId(const TCHAR* Kind, int32 N) { return FName(*FString::Printf(TEXT("%s%d"), Kind, N)); }
	const FLinearColor Shadow(0, 0, 0, .42f);
	/** "Top speed 62 to 67 km/h" reads as "top speed..." after "Next: ". */
	FString Small(const FString& S) { return S.IsEmpty() ? S : S.Left(1).ToLower() + S.Mid(1); }
	void Fitted(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C, EAlign Align = EAlign::Left, int32 Outline = 0)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		P.Text(S, At + FVector2f(0, Px * (1.f - K) * .7f), Face, Px * K, C, Align, Outline);
	}
	/** One line, or two of about the same length, so no single word is left over. Letters only shrink when two lines aren't enough. */
	void OneOrTwoLines(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C)
	{
		const FSlateFontInfo Letters = Font(Face, Px);
		if (Measure(S, Letters).X <= Room) { P.Text(S, At + FVector2f(0, Px * .5f), Face, Px, C); return; }
		int32 Cut = INDEX_NONE;
		float Widest = TNumericLimits<float>::Max();
		for (int32 i = 1; i < S.Len() - 1; ++i)
		{
			if (S[i] != TEXT(' ')) continue;
			const float Both = FMath::Max(Measure(S.Left(i), Letters).X, Measure(S.Mid(i + 1), Letters).X);
			if (Both < Widest) { Widest = Both; Cut = i; }
		}
		if (Cut == INDEX_NONE) { Fitted(P, S, At, Room, Face, Px, C); return; }
		const float K = FMath::Min(1.f, Room / Widest);
		P.Text(S.Left(Cut), At, Face, Px * K, C);
		P.Text(S.Mid(Cut + 1), At + FVector2f(0, Px * 1.14f), Face, Px * K, C);
	}
}

// ---------------------------------------------------------------- around all pages

const TCHAR* SMenuScreens::TitleVehicle() const
{
	for (const FCarFace& K : Cars) if (K.Name == Pick.Car && (K.Name != "Buggy" || Pick.Driver != "NanaNitro")) return K.Icon;
	return nullptr; // the animated picture has Nana at the wheel
}

void SMenuScreens::DriverBadge(FPainter& P)
{
	const FVector2f At(W - 616, 58), Size(558, 158);
	if (On("Crew")) P.FocusRing(At, Size);
	P.Plate(EPlate::Navy, At, Size);
	for (const FFace& D : Drivers) if (D.Name == Pick.Driver) P.Image(D.Icon, At + FVector2f(-44, -22), { 202, 202 });
	Fitted(P, FGameData::Get().Table("drivers").Get(Pick.Driver).Text("DisplayName"), At + FVector2f(170, 17), 362, EFont::Sign, 46, Mustard);
	Fitted(P, FGameData::Get().Table("cars").Get(Pick.Car).Text("DisplayName"), At + FVector2f(170, 84), 362, EFont::ExtraBold, 36, Cream);
	Add("Crew", At, Size, [this] { GarageDoor(); }, true);
}

void SMenuScreens::Shell(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	const FKeyName KeyRight = FGameSettings::Get().Hint(EAct::Next);
	const bool bShop = Page == EMenu::Ride || Page == EMenu::Garage;
	const bool bTouch = Fingers::Used(); // bigger to hit
	const bool bHome = Page == EMenu::Map || (Page == EMenu::Garage && Racing.IsNone() && GarageFrom == EMenu::Title);
	Button(P, "Home", EPlate::Cream, { 30, bTouch ? 14.f : 30.f }, { 270, bTouch ? 90.f : 66.f }, bHome ? TEXT("Main menu") : TEXT("Back"), 26, [this] { BackOne(); }, &KeyBack, true, true);
	if (!bShop)
	{
		const FString Where = Page == EMenu::Towers ? FString(TEXT("Towers for ")) + TitleOf(Pick.Map) : Page == EMenu::Hard ? TitleOf(Pick.Map) : FString(TEXT("Choose a map"));
		const bool bTowers = bTouch && Page == EMenu::Map && Me().CanUse("Map", Maps[ShownMap].Name) && ShownRace.IsNone();
		if (bTowers) Button(P, "MyTowers", EPlate::Navy, { W - 588, 14 }, { 274, 90 }, TEXT("Towers"), 30, [this] { PickMap(Maps[ShownMap].Name); Keep(); Sound(TEXT("ui_click"), 3); Open(EMenu::Towers); }, nullptr, true);
		if (bTouch && Page == EMenu::Map) Fitted(P, Where, { 310, 24 }, W - 920, EFont::Sign, 50, Mustard, EAlign::Left, 6);
		else Fitted(P, Where, { W * .5f, 24 }, W - 690, EFont::Sign, 52, Mustard, EAlign::Center, 6);
		if (Page != EMenu::Hard) Button(P, "Garage", EPlate::Navy, { W - 300, bTouch ? 14.f : 30.f }, { 270, bTouch ? 90.f : 66.f }, TEXT("Garage"), 30, [this] { GarageDoor(); }, nullptr, true);
		return;
	}
	const FString N = Number(FMath::RoundToInt(ShownPoints));
	const float NW = Measure(N, Font(EFont::Black, 52)).X, Purse = 16 + 62 + 12 + NW + 12 + 92 + 26;
	const FVector2f At(W - 30 - Purse, 26);
	P.Plate(EPlate::Navy, At, { Purse, 82 });
	Bolt(P, At + FVector2f(16, 10), 62);
	P.Text(N, At + FVector2f(90, 10), EFont::Black, 52);
	P.Text(TEXT("garage"), At + FVector2f(102 + NW, 14), EFont::ExtraBold, 24); P.Text(TEXT("points"), At + FVector2f(102 + NW, 38), EFont::ExtraBold, 24);
	if (!bTouch || Page != EMenu::Ride) P.Text(Racing.IsNone() ? TEXT("Garage") : TEXT("Race garage"), { W * .5f, 22 }, EFont::Sign, 52, Mustard, EAlign::Center, 6);
	if (Page == EMenu::Ride) Button(P, "Parts", EPlate::Teal, { 322, bTouch ? 14.f : 30.f }, { 318, bTouch ? 90.f : 66.f }, TEXT("Upgrades"), 30, [this] { GarageDoor(); }, &KeyRight, true);
}

void SMenuScreens::GarageDoor()
{
	Sound(TEXT("ui_click"), 3);
	if (Page != EMenu::Title) Keep();
	Open(Page == EMenu::Garage ? EMenu::Ride : EMenu::Garage);
}

/** Remembers the picks. Fewer towers than there are spots is a choice like any other. Only with none at all the last good ones stay. */
void SMenuScreens::Keep()
{
	FMenuPick Now2 = Pick;
	if (Pick.Towers.IsEmpty()) Now2.Towers = Me().TowersFor(Pick.Map);
	const bool Edited = Page == EMenu::Towers && !Pick.Towers.IsEmpty() && Pick.Towers != Me().TowersFor(Pick.Map);
	Me().Choose(Now2, Edited);
}

void SMenuScreens::PickMap(FName Map)
{
	Pick.Map = Map;
	Pick.Towers = Me().TowersFor(Map);
	FPhoneQuickStart::PrewarmMap(Map, Pick.Car, Pick.Towers);
}

void SMenuScreens::Next()
{
	if (Page == EMenu::Map)
	{
		if (!ShownRace.IsNone()) { PickRace(ShownRace); return; }
		if (!Me().CanUse("Map", Maps[ShownMap].Name)) { Shake("Info"); return; }
		PickMap(Maps[ShownMap].Name);
		if (!On("Hard0") && !On("Hard1") && !On("Hard2"))
		{
			Keep(); Spots.Focus(LastLevel()); Sound(TEXT("ui_click"), 3); return;
		}
	}
	if (Page == EMenu::Hard || Page == EMenu::Map)
	{
		for (int32 i = 0; i < 3; ++i) if (On(SpotId(TEXT("Hard"), i))) { ChooseLevel(i); return; }
	}
	else if (Page == EMenu::Ride && !Racing.IsNone()) GoRace();
	else if (Page == EMenu::Towers) { if (Pick.Towers.Num() && Pick.Towers.Num() <= Me().TowerSpots()) StartRound(); else Shake("Go"); }
	else BackOne();
}

void SMenuScreens::BackOne()
{
	Sound(TEXT("ui_back"), 2);
	Keep();
	if (Page == EMenu::Garage) Open(Racing.IsNone() ? GarageFrom : EMenu::Ride);
	else if (Page == EMenu::Ride && Racing.IsNone()) Open(EMenu::Garage);
	else if (Page == EMenu::Ride && ClubRace) Open(EMenu::Races);
	else Open(Page == EMenu::Map ? EMenu::Title : EMenu::Map);
}

FString SMenuScreens::MapTitle(FName Map) { return TitleOf(Map); }
FString SMenuScreens::MapInWords(FName Map) { return Map == "Dam" ? FString(TEXT("the giant dam")) : TitleOf(Map); }
void SMenuScreens::ShowMap(FName Map) { for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Maps); ++i) if (Maps[i].Name == Map) { ShownMap = i; bFollow = true; } }

/** The next map's level opens while everything is under water, and there the round starts by itself. */
void SMenuScreens::Arrive()
{
	bArriving = bSeen = true; ArrivedAt = -1;
	Page = EMenu::None;
}

float SMenuScreens::Washed() const
{
	if (bArriving || (Settle.IsUp() && !CoversWorld())) return 1.f;
	const bool bFast = FPhoneQuickStart::FastSettle();
	if (!LeaveTo.IsNone()) return FMath::Clamp(float(Now - LeftAt) / (bFast ? FMath::Max(FPhoneQuickStart::LeaveWashSec, 0.08f) : .45f), 0.f, 1.f);
	const float Hold = bFast ? FPhoneQuickStart::RevealHoldSec : .35f;
	const float Fade = bFast ? FMath::Max(FPhoneQuickStart::RevealFadeSec, 0.05f) : .55f;
	return ArrivedAt > 0 ? 1.f - FMath::Clamp((float(Now - ArrivedAt) - Hold) / Fade, 0.f, 1.f) : 0.f;
}

void SMenuScreens::Wash(const FPainter& P, float T, FName To) const
{
	if (T <= 0.f) return;
	const float Y = FMath::Lerp(H * 1.05f, -60.f, T * T * (3.f - 2.f * T));
	P.Fill({ -SheetRim.Left, Y - 44 }, { W + SheetRim.Left + SheetRim.Right, 60 }, Cream);
	P.Fill({ -SheetRim.Left, Y }, { W + SheetRim.Left + SheetRim.Right, H - Y + 10 + SheetRim.Bottom }, Water);
	if (To.IsNone()) return;
	const FPainter Q = P.Faded(FMath::Clamp(T * 4.f - 3.f, 0.f, 1.f));
	Q.Text(TEXT("Next stop"), { W * .5f, H * .5f - 130 }, EFont::Bold, 40, Cream, EAlign::Center, 4);
	Q.Text(TitleOf(To), { W * .5f, H * .5f - 80 }, EFont::Sign, 110, Mustard, EAlign::Center, 9, 7);
	FShaderPrep::Paint(Q, { W * .5f, H * .5f + 110 });
}

void SMenuScreens::BeginDefense()
{
	FRaceResume::Get().Clear();
	const bool bTutorial = FFirstHour::bTutorialNext;
	// The tutorial never changes what the player has picked for the maps.
	if (!bTutorial)
	{
		// Play again keeps the round's selection, subject to the current unlocks and F1 spot limit.
		Me().Choose(Pick, true);
		Pick.Towers = Me().Loadout().Towers;
	}
	const FMenuPick Go = bTutorial ? FTutorial::Pick() : Pick;
	const bool bSameMap = !(Go.Map != ADriveMap::NameOf(Round->GetWorld()) && ADriveMap::Exists(Go.Map));
	FPhoneQuickStart::NotePlayPressed(Go.Map, bSameMap);
	if (!bSameMap)
	{
		// Another map is another level. The choice is saved, so it's still known over there. See Watch.
		if (LeaveTo.IsNone()) { LeaveTo = Go.Map; LeftAt = Now; Sound(TEXT("ui_click"), 3); }
		return;
	}
	FFirstHour::bTutorialNext = false;
	FRoundSetup S;
	S.Map = Go.Map; S.Difficulty = Go.Difficulty; S.Car = Go.Car; S.Driver = Go.Driver; S.Towers = Go.Towers;
	S.Levels = Me().Levels(Go.Car);
	if (bTutorial) { Me().AnswerOffer(); Pick = Me().Loadout(); }
	Open(EMenu::None);
	bPaidOut = false;
	Round->Mood = 0;
	Round->UseSetup(S);
	// The tutorial's list counts for this round only, like the one a saved round comes back with.
	const TGuardValue<FName> List(ARoundGame::Mode, bTutorial ? FFirstHour::Waves() : ARoundGame::Mode);
	Round->Restart();
}

// ---------------------------------------------------------------- map

int32 SMenuScreens::DriverCount() { return UE_ARRAY_COUNT(Drivers); }
int32 SMenuScreens::CarCount() { return UE_ARRAY_COUNT(Cars); }
int32 SMenuScreens::MapCount() { return UE_ARRAY_COUNT(Maps); }

/** What all the stars together open next. */
FString SMenuScreens::StarsSay()
{
	const FDataRow* Next = Me().NextForStars();
	const int32 Short = Next ? Next->Int("Amount") - Me().Stars() : 0;
	// The early gift also comes after a loss, even on the first full round.
	const bool bGift = Next && !Me().EarlyGift().IsNone();
	FString Text = FString::Printf(TEXT("%d of %d stars. "), Me().Stars(), UProfile::MostStars());
	if (Next)
	{
		const FString Reward = Next->Name("Kind") == "TowerSpot" ? FString(TEXT("another tower slot")) : OpensText(FName(*Next->Cells[0]), true);
		if (bGift) Text = TEXT("Win or lose, you get ") + Reward;
		else Text += Short > 0 ? FString::Printf(TEXT("%d more for %s"), Short, *Reward) : TEXT("Next round: ") + Reward;
	}
	else if (Me().Stars() == UProfile::MostStars()) Text += TEXT("That's all of them!");
	return Text;
}

void SMenuScreens::Map(FPainter& P)
{
	const TArray<int32> Tiles = MapTiles();
	if (!bPointing) for (const int32 i : Tiles) if (On(SpotId(TEXT("Map"), i))) { ShownMap = i; ShownRace = NAME_None; }
	if (!bPointing) for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (On(RaceSpot(T.Name))) ShownRace = T.Name;
	TArray<FName> Names;
	for (const int32 i : Tiles) Names.Add(Maps[i].Name);
	const TArray<FName> Races = RacesUnder(Names);
	if (!Races.Contains(ShownRace)) ShownRace = NAME_None;
	const bool bRace = !ShownRace.IsNone();
	const FMapCard& M = Maps[ShownMap];
	const bool bOpen = Me().CanUse("Map", M.Name), bSoon = !bOpen && Me().Owns("Map", M.Name);
	static FName LastPrewarmedMap = NAME_None;
	if (!bRace && bOpen && LastPrewarmedMap != M.Name) { LastPrewarmedMap = M.Name; FPhoneQuickStart::PrewarmMap(M.Name, Pick.Car, Me().TowersFor(M.Name)); }
	const bool bBig = M.Big && HasPicture(M);
	if (bRace) RaceBackdrop(P); else Backdrop(P, bBig ? M.Big : TEXT("race-map"), !bBig, bBig ? 0.f : .3f);

	// Cards first, so the duck starts there. Maps on top, and below each one the race that starts there.
	const int32 Beyond = FMath::Max(Races.Num() - MostColumns, 0);
	if (bFollow)
	{
		bFollow = false;
		const int32 Up = bRace ? Races.Find(ShownRace) : Tiles.Find(ShownMap);
		if (Up != INDEX_NONE) FirstColumn = FMath::Clamp(FirstColumn, Up - MostColumns + 1, Up);
	}
	FirstColumn = FMath::Clamp(FirstColumn, 0, Beyond);
	MapRow.Reset();
	for (int32 n = 0; n < Races.Num(); ++n) MapRow.Add({ Tiles.IsValidIndex(n) ? SpotId(TEXT("Map"), Tiles[n]) : NAME_None, Races[n].IsNone() ? NAME_None : RaceSpot(Races[n]) });
	const float RaceY = H - 236, MapY = RaceY - 268; // the card that's up doesn't rise, or it would cover the words
	P.Text(TEXT("Maps"), { 34, MapY - 58 }, EFont::Sign, 32, Cream, EAlign::Left, 5);
	P.Text(TEXT("Races"), { 34, RaceY - 58 }, EFont::Sign, 32, Cream, EAlign::Left, 5);
	for (int32 n = FirstColumn; n < FMath::Min(Races.Num(), FirstColumn + MostColumns); ++n)
	{
		if (!Tiles.IsValidIndex(n)) continue;
		const int32 i = Tiles[n];
		const FMapCard& C = Maps[i];
		const bool bHere = !bRace && i == ShownMap, bLocked = !Me().CanUse("Map", C.Name);
		const FName Id = SpotId(TEXT("Map"), i);
		const FVector2f At(30 + (n - FirstColumn) * 260, MapY), Size(240, 206);
		const FPainter Q = P.Group(At, Size, 1, bHere ? 0.f : n % 2 ? 1.f : -1.2f);
		if (On(Id)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(bHere ? EPlate::Mustard : EPlate::Cream, { 0, 0 }, Size);
		Q.Outlined({ 12, 12 }, { 216, 134 }, Hex(0x5D7387), 9, 3);
		if (C.Small && HasPicture(C)) Q.Image(C.Small, { 12, 12 }, { 216, 134 }, bLocked ? FLinearColor(.35f, .37f, .42f) : FLinearColor::White);
		if (bLocked) Lock(Q, { 120, 79 }, 66);
		FString Title = C.Title;
		if (Measure(Title, Font(EFont::Sign, 24)).X > 297.f) Title.Split(TEXT(" "), &Title, nullptr, ESearchCase::CaseSensitive, ESearchDir::FromEnd); // too long to read here, and the sign above has it whole
		Fitted(Q, Title, { 120, 158 }, CardWords, EFont::Sign, 24, Ink, EAlign::Center);
		P.Layer = Q.Layer;
		Add(Id, At, Size, [this, i] { ShownMap = i; ShownRace = NAME_None; Next(); }, false, .78f); // the duck sits beside the words above the row
	}
	for (int32 n = FirstColumn; n < FMath::Min(Races.Num(), FirstColumn + MostColumns); ++n)
		if (!Races[n].IsNone()) RaceCard(P, Races[n], { 30.f + (n - FirstColumn) * 260, RaceY }, n % 2 ? -1.f : 1.2f);
	if (Beyond > 0)
		for (const int32 Way : { -1, 1 })
		{
			const bool bMore = Way < 0 ? FirstColumn > 0 : FirstColumn < Beyond;
			Button(P, Way < 0 ? "MapsLeft" : "MapsRight", bMore ? EPlate::Teal : EPlate::Off, { Way < 0 ? 1156.f : 1236.f, MapY - 80 }, { 64, 64 }, Way < 0 ? TEXT("<") : TEXT(">"), 34, [this, Way] { FirstColumn += Way; Hop(); }, nullptr, true);
		}
	if (bRace) { RaceInfo(P); Shell(P); return; }

	// Which bosses wait there, so nobody brings the wrong towers.
	{
		const FName List = ARoundGame::WaveList(M.Name);
		const TArray<TPair<FName, int32>> Bosses = SRoundScreens::bBossShown ? SRoundScreens::BossesIn(FGameData::Get().Waves(List, M.Name)) : TArray<TPair<FName, int32>>();
		if (Bosses.Num() && Me().Owns("Map", M.Name))
		{
			const FVector2f B(30, 128);
			P.Plate(EPlate::Navy, B, { 600, 74.f + Bosses.Num() * 106.f });
			P.Text(Bosses.Num() == 1 ? TEXT("The boss") : TEXT("The bosses"), B + FVector2f(28, 16), EFont::Sign, 32, Cream);
			for (int32 i = 0; i < Bosses.Num(); ++i) SRoundScreens::BossLine(P, B + FVector2f(28, 66 + i * 106), 544, Bosses[i].Key, FString::Printf(TEXT("Wave %d"), Bosses[i].Value));
		}
	}

	const bool bSquares = !FBuildRules::bAnywhere; // towers can stand nearly anywhere, so the squares would say little
	const float High = !bOpen ? 340.f : bSquares ? 364.f : 320.f;
	const FVector2f At(W - 590 + ShakeOf("Info"), 128), In = At + FVector2f(34, 26);
	P.Plate(EPlate::Rivets, At, { 560, High });
	Fitted(P, M.Title, In, 492, EFont::Sign, 58, Mustard);
	float Y = In.Y + 76;
	if (M.Text[0]) Y += P.Wrapped(M.Text, { In.X, Y }, 492, EFont::Bold, 29, Cream, 1.2f) + 14;
	if (bOpen)
	{
		// From the data, because the level of this map may not be the one that's open.
		const auto Rows = [&M](FName Table) { int32 N = 0; for (const FDataRow& R : FGameData::Get().Table(Table).Rows) N += R.Name("Map") == M.Name; return N; };
		const int32 Waves = FGameData::Get().Waves(ARoundGame::WaveList(M.Name), M.Name).Num(), Roads = Rows("map_roads"), Squares = Rows("map_sites");
		const TPair<FString, FString> Facts[] = { { FString::FromInt(Waves), TEXT("waves") }, { FString::FromInt(Roads), TEXT("roads") }, { FString::FromInt(Squares), TEXT("build squares") } };
		for (int32 i = 0; i < (bSquares ? 3 : 2); ++i)
		{
			const FVector2f F(In.X + (i % 2) * 254, Y + (i / 2) * 46);
			const float FW = P.Text(Facts[i].Key, F, EFont::Black, 36);
			P.Text(Facts[i].Value, F + FVector2f(FW + 9, 6), EFont::ExtraBold, 28);
		}
		Y += bSquares ? 112 : 66;
		// Three stars live beside their difficulties. The fourth comes from endless.
		const bool bEndless = (Me().StarsOn(M.Name) & 8) != 0;
		P.Star({ In.X + 22, Y + 14 }, 22, bEndless ? Mustard : Ink);
		Fitted(P, bEndless ? FString::Printf(TEXT("Endless best: %d extra waves"), Me().BestExtra(M.Name)) : FString(TEXT("Endless: clear 5 extra waves")), { In.X + 60, Y - 4 }, 434, EFont::ExtraBold, 26, Cream);
		// What all the stars together open next.
		{
			const FString Text = StarsSay();
			const FVector2f Award(W - 590, At.Y + High + 12);
			P.Plate(EPlate::Navy, Award, { 560, 82 });
			P.Star(Award + FVector2f(44, 41), 24, Mustard);
			const float Lines = LineCount(Text, 456, Font(EFont::ExtraBold, 25));
			P.Wrapped(Text, Award + FVector2f(84, 41 - Lines * 14.5f), 456, EFont::ExtraBold, 25, Cream, 1.16f);
		}
		DifficultyButtons(P);
	}
	else
	{
		Lock(P, { In.X + 27, Y + 30 }, 54);
		const FName OpenedBy = UProfile::RaceFrom(M.Name);
		const FString First = OpenedBy.IsNone() ? FString() : MapInWords(OpenedBy), LockedText = OpenedBy.IsNone() ? FString(TEXT("Win the earlier maps and races to open the road here.")) : Me().IsRaceOpen(M.Name) ? FString::Printf(TEXT("Win the race from %s to open this map."), *First)
			: UProfile::StarsForRace() == 1 ? FString::Printf(TEXT("Win on %s, then win the race from there."), *First) : FString::Printf(TEXT("Get %d stars on %s, then win the race from there."), UProfile::StarsForRace(), *First);
		P.Wrapped(bSoon ? TEXT("The road there is open. The map is coming soon.") : *LockedText, { In.X + 68, Y + (bSoon ? 0 : 12) }, 424, EFont::ExtraBold, 29, Mustard, 1.2f);
		if (!bSoon)
		{
			const FName To = M.Name;
			if (OpenedBy.IsNone() || !Me().Owns("Map", OpenedBy)) {}
			else if (!Me().IsRaceOpen(To))
			{
				const int32 Short = Me().StarsToRace(To);
				Button(P, "Go", EPlate::Off, { W - 570, H - 134 }, { 540, 104 }, UProfile::StarsForRace() == 1 ? FString::Printf(TEXT("Win on %s first"), *First) : FString::Printf(TEXT("%d more star%s on %s"), Short, Short == 1 ? TEXT("") : TEXT("s"), *First), 32, [this] { Shake("Go"); });
			}
			else if (FMenuHooks::Races(To)) Button(P, "Go", EPlate::Red, { W - 450, H - 134 }, { 420, 104 }, TEXT("Go race for it"), 38, [this, To] { PickRace(RaceTo(To)); });
			else Button(P, "Go", EPlate::Off, { W - 510, H - 134 }, { 480, 104 }, TEXT("Race: coming soon"), 34, [this] { Shake("Go"); });
		}
	}
	Shell(P);
}

// ---------------------------------------------------------------- the map page and the towers on a phone

/** Cards that move along with a finger, and beside them one sign with everything about the map and its three buttons. */
void SMenuScreens::PhoneMap(FPainter& P)
{
	const TArray<int32> Tiles = MapTiles();
	if (!bPointing)
	{
		for (const int32 i : Tiles) if (On(SpotId(TEXT("Map"), i))) { ShownMap = i; ShownRace = NAME_None; }
		for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (On(RaceSpot(T.Name))) ShownRace = T.Name;
	}
	TArray<FName> Names;
	for (const int32 i : Tiles) Names.Add(Maps[i].Name);
	const TArray<FName> Races = RacesUnder(Names);
	if (!Races.Contains(ShownRace)) ShownRace = NAME_None;
	const bool bRace = !ShownRace.IsNone();
	const FMapCard& M = Maps[ShownMap];
	const bool bOpen = Me().CanUse("Map", M.Name), bBig = M.Big && HasPicture(M);
	static FName LastPhonePrewarmedMap = NAME_None;
	if (!bRace && bOpen && LastPhonePrewarmedMap != M.Name) { LastPhonePrewarmedMap = M.Name; FPhoneQuickStart::PrewarmMap(M.Name, Pick.Car, Me().TowersFor(M.Name)); }
	if (bRace) RaceBackdrop(P); else Backdrop(P, bBig ? M.Big : TEXT("race-map"), !bBig, bBig ? 0.f : .3f);

	constexpr float Big = 1.22f, Pitch = 312.f;
	const FVector2f Card = FVector2f(240, 206) * Big;
	const float InfoX = W - 600.f, Room = InfoX - 24.f, Most = FMath::Max(Races.Num() * Pitch - Room, 0.f);
	if (bFollow)
	{
		bFollow = false;
		const int32 Up = bRace ? Races.Find(ShownRace) : Tiles.Find(ShownMap);
		if (Up != INDEX_NONE) MapScroll = FMath::Clamp(MapScroll, (Up + 1) * Pitch - Room, Up * Pitch);
	}
	MapScroll = FMath::Clamp(MapScroll, 0.f, Most);
	MapRow.Reset();
	for (int32 n = 0; n < Races.Num(); ++n) MapRow.Add({ Tiles.IsValidIndex(n) ? SpotId(TEXT("Map"), Tiles[n]) : NAME_None, Races[n].IsNone() ? NAME_None : RaceSpot(Races[n]) });
	const float MapY = 172.f, RaceY = H - Card.Y - 24.f;
	for (int32 n = 0; n < Races.Num(); ++n)
	{
		const float X = 14.f + n * Pitch - MapScroll;
		if (X < -SheetRim.Left - Card.X || X > Room + 20.f) continue;
		if (Tiles.IsValidIndex(n))
		{
			const int32 i = Tiles[n];
			const FMapCard& C = Maps[i];
			const bool bHere = !bRace && i == ShownMap, bLocked = !Me().CanUse("Map", C.Name);
			const FName Id = SpotId(TEXT("Map"), i);
			const FPainter Q = P.Group({ X, MapY }, { 240, 206 }, Big, 0.f, { 0, 0 });
			if (On(Id)) Q.FocusRing({ 0, 0 }, { 240, 206 });
			Q.Plate(bHere ? EPlate::Mustard : EPlate::Cream, { 0, 0 }, { 240, 206 });
			Q.Outlined({ 12, 12 }, { 216, 134 }, Hex(0x5D7387), 9, 3);
			if (C.Small && HasPicture(C)) Q.Image(C.Small, { 12, 12 }, { 216, 134 }, bLocked ? FLinearColor(.35f, .37f, .42f) : FLinearColor::White);
			if (bLocked) Lock(Q, { 120, 79 }, 66);
			FString Title = C.Title;
			if (Measure(Title, Font(EFont::Sign, 24)).X > 297.f) Title.Split(TEXT(" "), &Title, nullptr, ESearchCase::CaseSensitive, ESearchDir::FromEnd);
			Fitted(Q, Title, { 120, 156 }, 208, EFont::Sign, 26, Ink, EAlign::Center);
			P.Layer = Q.Layer;
			Add(Id, { X, MapY }, Card, [this, i] { ShownMap = i; ShownRace = NAME_None; Next(); }, true);
		}
		if (!Races[n].IsNone() && !(bRace && X + Card.X > InfoX)) // beside an open race its button needs that place
		{
			FPainter Q = P.Group({ X, RaceY }, { 240, 206 }, Big, 0.f, { 0, 0 });
			const bool bWas = bUnder;
			bUnder = true; // only its picture: the place to press is as big as it looks
			RaceCard(Q, Races[n], { 0, 0 }, 0.f);
			bUnder = bWas;
			P.Layer = Q.Layer;
			Add(RaceSpot(Races[n]), { X, RaceY }, Card, [this, Race = Races[n]] { if (ShownRace == Race) { PickRace(Race); return; } ShownRace = Race; if (!WhyClosed(Race).IsEmpty()) Shake("Info"); else Hop(); }, true);
		}
	}
	// More to the right or to the left: said with an arrow, which also brings it.
	if (MapScroll < Most - 20.f) PhoneMore(P, "MoreRight", { Room - 92, (MapY + RaceY + Card.Y) * .5f - 62 }, { 84, 124 }, 0, MapScroll, Pitch * 2.f);
	if (MapScroll > 20.f) PhoneMore(P, "MoreLeft", { 8, (MapY + RaceY + Card.Y) * .5f - 62 }, { 84, 124 }, 2, MapScroll, -Pitch * 2.f);
	P.Text(TEXT("Maps"), { 20, MapY - 50 }, EFont::Sign, 34, Cream, EAlign::Left, 5);
	{
		const float X = 20.f + Measure(TEXT("Maps"), Font(EFont::Sign, 34)).X + 60.f;
		P.Star({ X, MapY - 28 }, 20, Mustard);
		Fitted(P, StarsSay(), { X + 30, MapY - 46 }, Room - X - 40.f, EFont::ExtraBold, 30, Cream, EAlign::Left, 5);
	}
	P.Text(TEXT("Races"), { MapScroll > 20.f ? 112.f : 20.f, RaceY - 50 }, // beside the arrow to the left, when there is one
		 EFont::Sign, 34, Cream, EAlign::Left, 5);
	if (bRace) { RaceInfo(P); Shell(P); return; }

	const FVector2f At(InfoX + ShakeOf("Info"), 122), Size(590, H - 146), In = At + FVector2f(30, 18);
	constexpr float Wide = 530.f;
	P.Plate(EPlate::Rivets, At, Size);
	Fitted(P, M.Title, In, Wide, EFont::Sign, 54, Mustard);
	float Y = In.Y + 72;
	// Below it stand the facts and the three difficulties, or why it's still locked.
	Y += PhoneText(P, M.Text, { In.X, Y }, Wide, At.Y + Size.Y - 18.f - 3 * 118.f - 130.f - Y, 29, Cream, 1.13f) + 6; // with room for the bosses
	if (!bOpen)
	{
		const bool bSoon = Me().Owns("Map", M.Name);
		const FName To = M.Name, From2 = UProfile::RaceFrom(To);
		const FString First = From2.IsNone() ? FString() : MapInWords(From2);
		const FString Why = bSoon ? FString(TEXT("The road there is open. The map is coming soon.")) : From2.IsNone() ? FString(TEXT("Win the earlier maps and races to open the road here."))
			: Me().IsRaceOpen(To) ? FString::Printf(TEXT("Win the race from %s to open this map."), *First)
			: UProfile::StarsForRace() == 1 ? FString::Printf(TEXT("Win on %s, then win the race from there."), *First) : FString::Printf(TEXT("Get %d stars on %s, then win the race from there."), UProfile::StarsForRace(), *First);
		Lock(P, { In.X + 32, Y + 44 }, 60);
		PhoneText(P, Why, { In.X + 78, Y + 12 }, Wide - 78, At.Y + Size.Y - 150.f - Y - 12.f, 32, Mustard, 1.16f);
		if (!bSoon && !From2.IsNone() && Me().IsRaceOpen(To) && FMenuHooks::Races(To)) Button(P, "Go", EPlate::Red, { In.X, At.Y + Size.Y - 134 }, { Wide, 110 }, TEXT("Go race for it"), 42, [this, To] { PickRace(RaceTo(To)); });
		Shell(P);
		return;
	}
	const FName List = ARoundGame::WaveList(M.Name);
	FString Facts = FString::Printf(TEXT("%d waves"), FGameData::Get().Waves(List, M.Name).Num());
	{
		int32 Roads = 0;
		for (const FDataRow& R : FGameData::Get().Table("map_roads").Rows) Roads += R.Name("Map") == M.Name;
		Facts += FString::Printf(TEXT("  ·  %d %s"), Roads, Roads == 1 ? TEXT("road") : TEXT("roads"));
	}
	// The bosses have a line of their own, as wide as the sign: beside the button it would get too small to read.
	FString Bosses;
	if (SRoundScreens::bBossShown) for (const TPair<FName, int32>& B : SRoundScreens::BossesIn(FGameData::Get().Waves(List, M.Name))) Bosses += (Bosses.IsEmpty() ? TEXT("") : TEXT("  ·  ")) + FString::Printf(TEXT("%s in %d"), *FGameData::Get().Enemy(B.Key).DisplayName, B.Value);
	if (!Bosses.IsEmpty()) Fitted(P, Bosses, { In.X, Y + 85 }, Wide, EFont::ExtraBold, 29, Mustard);
	// How the three difficulties differ, number by number.
	constexpr float CompareWide = 176.f;
	Button(P, "Compare", EPlate::Teal, { In.X + Wide - CompareWide + 8, Y - 2 }, { CompareWide, 84 }, TEXT("Compare"), 29, [this] { PickMap(Maps[ShownMap].Name); Sound(TEXT("ui_click"), 3); Open(EMenu::Hard); }, nullptr, true);
	Fitted(P, Facts, { In.X, Y }, Wide - CompareWide - 8, EFont::ExtraBold, 29, Mustard);
	const bool bEndless = (Me().StarsOn(M.Name) & 8) != 0;
	P.Star({ In.X + 18, Y + 62 }, 18, bEndless ? Mustard : Ink);
	Fitted(P, bEndless ? FString::Printf(TEXT("Endless best: %d extra waves"), Me().BestExtra(M.Name)) : FString(TEXT("Endless: clear 5 extra waves")), { In.X + 48, Y + 44 }, Wide - 48 - CompareWide - 8, EFont::ExtraBold, 28, Cream);
	constexpr float RowHigh = 106.f, RowStep = 118.f;
	for (int32 i = 0; i < 3; ++i)
	{
		const FName Id = SpotId(TEXT("Hard"), i);
		const FVector2f Row(In.X - 8, At.Y + Size.Y - 18 - (3 - i) * RowStep), Box(Wide + 16, RowHigh);
		const bool bLast = Id == LastLevel(), bWon = (Me().StarsOn(M.Name) >> i) & 1;
		if (On(Id)) P.FocusRing(Row, Box);
		P.Plate(bLast ? EPlate::Teal : EPlate::Cream, Row, Box);
		const FLinearColor Color = bLast ? Cream : Ink;
		P.Star(Row + FVector2f(56, RowHigh * .5f), 34, Ink);
		if (bWon) P.Star(Row + FVector2f(56, RowHigh * .5f), 28, Mustard);
		P.Text(FGameData::Get().LevelName(Difficulties[i]), Row + FVector2f(108, 4), EFont::Sign, 42, Color);
		Fitted(P, HowHardText[i], Row + FVector2f(108, 60), Box.X - 128, EFont::Bold, 28, Color);
		Add(Id, Row, Box, [this, i] { ChooseLevel(i); }, true);
	}
	Shell(P);
}

/** Drivers on the left, cars on the right, and above both what the one that was touched last can do. */
void SMenuScreens::PhoneRide(FPainter& P)
{
	const int32 Crew = UE_ARRAY_COUNT(Drivers);
	for (int32 i = 0; i < Crew; ++i) if (On(SpotId(TEXT("Driver"), i))) { ShownDriver = i; bCarInfo = false; }
	const TArray<int32> Tiles = CarTiles(Me());
	for (const int32 i : Tiles) if (On(SpotId(TEXT("Car"), i))) { ShownCar = i; bCarInfo = true; }
	Backdrop(P, TEXT("title"), true, .3f);
	const float Half = (W - 44.f) * .5f, Top = 118.f;

	// Who
	{
		const FName Name = bCarInfo ? Pick.Driver : Drivers[ShownDriver].Name;
		const FFace* D = Algo::FindBy(Drivers, Name, &FFace::Name);
		const bool bUse = Me().CanUse("Driver", Name), bInGame = UProfile::InGame("Driver", Name);
		const FVector2f At(14 + (bCarInfo ? 0.f : ShakeOf("Info")), Top), Size(Half, 196);
		P.Plate(EPlate::Navy, At, Size);
		if (D) P.Image(D->Icon, At + FVector2f(14, 12), { 158, 158 }, bUse ? FLinearColor::White : Shadow);
		const float X = 190.f, Room = Size.X - X - 24.f;
		Fitted(P, FGameData::Get().Table("drivers").Get(Name).Text("DisplayName"), At + FVector2f(X, 12), Room, EFont::Sign, 44, Mustard);
		// One line, or two when one would get too small to read. The professor's is the longest.
		const FString Gives = Racing.IsNone() ? FGameData::Get().Table("drivers").Get(Name).Text("What") : FRaceBonuses::DriverText(Name);
		if (Measure(Gives, Font(EFont::ExtraBold, 31)).X <= Room * 1.2f) Fitted(P, Gives, At + FVector2f(X, 74), Room, EFont::ExtraBold, 31, Cream);
		else PhoneText(P, Gives, At + FVector2f(X, 63), Room, 51, 31, Cream, 1.02f);
		const FString More = bUse ? FString(D ? D->Who : TEXT("")) : !bInGame ? FString(TEXT("Coming soon")) : !FChallenges::IsKnown(Name, Me()) ? FString::Printf(TEXT("Waits for you here: %s"), *FChallenges::MapOf(Name)) : FChallenges::Text(Name) + TEXT(" ") + FChallenges::Progress(Name, Me());
		PhoneText(P, More, At + FVector2f(X, 112), Room, Size.Y - 112.f - 12.f, 29, bUse ? Cream : Mustard, 1.08f);
	}
	const float DTop = Top + 210.f, DX = (Half + 12.f) / 5.f, DY = (H - 10.f - DTop + 12.f) / 3.f;
	for (int32 i = 0; i < Crew; ++i)
	{
		const FFace& D = Drivers[i];
		const FName Id = SpotId(TEXT("Driver"), i);
		const FVector2f C(14 + i % 5 * DX, DTop + i / 5 * DY), Size(DX - 12, DY - 12);
		const bool bMine = Pick.Driver == D.Name, bUse = Me().CanUse("Driver", D.Name);
		if (On(Id)) P.FocusRing(C, Size, 14, Cream);
		P.Outlined(C, Size, bMine ? Mustard : NavyLight, 14, 3);
		const float S = FMath::Min(Size.X, Size.Y) - 10.f;
		P.Image(D.Icon, C + (Size - FVector2f(S, S)) * .5f, { S, S }, bUse ? FLinearColor::White : Shadow);
		if (!bUse) Lock(P, C + Size - FVector2f(26, 26), 46);
		if (bMine) P.Piece(TEXT("check"), C + FVector2f(Size.X - 42, 4), { 38, 38 });
		Add(Id, C, Size, [this, i, bUse] { if (!bUse) { Shake("Info"); return; } if (Pick.Driver == Drivers[i].Name) return; Pick.Driver = Drivers[i].Name; Keep(); if (!UDriverVoice::Hello(Owner.Get(), Pick.Driver)) Sound(TEXT("pick_driver"), 10, i % 10 + 1); }, true);
	}

	// What they drive
	const float RX = 30.f + Half;
	int32 Driving = 0;
	for (const int32 i : Tiles) if (Cars[i].Name == Pick.Car) Driving = i;
	{
		const int32 Car = bCarInfo ? ShownCar : Driving;
		const FCarFace& K = Cars[Car];
		const FVector2f At(RX + (bCarInfo ? ShakeOf("Info") : 0.f), Top), Size(Half, 296), In = At + FVector2f(26, 0);
		const float Room = Size.X - 52.f;
		const bool bUse = Me().CanUse("Car", K.Name);
		P.Plate(EPlate::Navy, At, Size);
		const int32 Cost = UProfile::PriceOf(K.Name), Missing = Cost - Me().Points();
		const FString State = bUse ? Car == Driving ? FString(TEXT("You drive it")) : FString(TEXT("Yours")) : !UProfile::InGame("Car", K.Name) ? FString(TEXT("Soon")) : Missing > 0 ? FString::Printf(TEXT("%s more points"), *Number(Missing)) : FString::Printf(TEXT("%s points"), *Number(Cost));
		const float SW = P.Text(State, In + FVector2f(Room, 20), EFont::ExtraBold, 30, Cream, EAlign::Right);
		Fitted(P, K.Title, In + FVector2f(0, 10), Room - SW - 24, EFont::Sign, 44, Mustard);
		if (Racing.IsNone())
		{
			const FCarWords Says = WordsOfCar(K.Name);
			Fitted(P, K.Feel, In + FVector2f(0, 72), Room, EFont::ExtraBold, 31, Cream);
			const FString Trick = Says.Trick.IsEmpty() ? FString() : Says.Trick + TEXT(": ") + Says.What;
			PhoneText(P, Trick, In + FVector2f(0, 113), Room, 69, 29, Mustard, 1.08f);
			Fitted(P, GroundInShort(Says.Ground), In + FVector2f(0, 182), Room, EFont::Bold, 28, Cream);
			Fitted(P, Says.Towers, In + FVector2f(0, 217), Room, EFont::Bold, 28, Cream);
			const FName FirstWeapon = FGameData::Get().Table("cars").Get(K.Name).Name("StartingWeapon");
			P.Image(FLootScreen::Icon(FirstWeapon), In + FVector2f(-2, 250), { 38, 38 });
			Fitted(P, FString(TEXT("Starts with: ")) + FGameData::Get().Table("weapons").Get(FirstWeapon).Text("DisplayName"), In + FVector2f(44, 252), Room - 44, EFont::Bold, 28, Cream);
		}
		else
		{
			const FMenuRaceCar R = RaceCarFor(K.Name);
			Fitted(P, FString::Printf(TEXT("Top speed %.0f km/h"), R.Top), In + FVector2f(0, 74), Room, EFont::Sign, 35, Cream);
			Fitted(P, FString::Printf(TEXT("Boost %.0f km/h for %.1f s"), R.Boost, R.Seconds), In + FVector2f(0, 128), Room, EFont::ExtraBold, 31, Cream);
			Fitted(P, FString::Printf(TEXT("Health %.0f. A ram does %.1f, and you take %.0f%%"), R.Health, R.Bonuses.Ram, R.HitTaken() * 100.f), In + FVector2f(0, 172), Room, EFont::Bold, 29, Cream);
			Fitted(P, FRaceData::Get().Track(Racing).Title, In + FVector2f(0, 214), Room, EFont::Bold, 29, Mustard);
		}
	}
	const float CTop = Top + 308.f, Low = H - 116.f;
	const int32 Across = 6, Lines = FMath::Max((Tiles.Num() + Across - 1) / Across, 1);
	const float CX = (Half + 10.f) / Across, CY = (Low - CTop) / Lines;
	for (int32 Tile = 0; Tile < Tiles.Num(); ++Tile)
	{
		const int32 i = Tiles[Tile];
		const FCarFace& K = Cars[i];
		const FName Id = SpotId(TEXT("Car"), i);
		const FVector2f C(RX + Tile % Across * CX, CTop + Tile / Across * CY), Size(CX - 10, CY - 10);
		const bool bMine = Pick.Car == K.Name, bUse = Me().CanUse("Car", K.Name), bSale = !bUse && UProfile::InGame("Car", K.Name);
		if (On(Id)) P.FocusRing(C, Size, 14, Cream);
		P.Outlined(C, Size, bMine ? Mustard : NavyLight, 14, 3);
		const float S = FMath::Min(Size.X - 8.f, Size.Y - (bSale ? 26.f : 6.f));
		P.Image(K.Icon, C + FVector2f((Size.X - S) * .5f, 2), { S, i ? S : S * .86f }, bUse || bSale ? FLinearColor::White : Shadow);
		if (bSale)
		{
			const bool bCan = Me().Points() >= UProfile::PriceOf(K.Name);
			P.Outlined(C + FVector2f(6, Size.Y - 34), { Size.X - 12, 30 }, bCan ? Mustard : Hex(0x46586A), 9, 3);
			Fitted(P, Number(UProfile::PriceOf(K.Name)), C + FVector2f(Size.X * .5f, Size.Y - 36), Size.X - 20, EFont::Black, 26, bCan ? Ink : Cream, EAlign::Center);
		}
		else if (!bUse) Lock(P, C + Size - FVector2f(24, 24), 42);
		if (bMine) P.Piece(TEXT("check"), C + FVector2f(Size.X - 38, 3), { 34, 34 });
		Add(Id, C, Size, [this, i, bUse, bSale] { if (bSale) { BuyCar(i); return; } if (!bUse) { Shake("Info"); return; } if (Pick.Car == Cars[i].Name) return; Pick.Car = Cars[i].Name; Keep(); Sound(TEXT("pick_car"), 10, i % 10 + 1); }, true);
	}
	Button(P, "Go", Racing.IsNone() ? EPlate::Mustard : EPlate::Red, { RX, H - 112 }, { Half, 102 }, Racing.IsNone() ? FString(TEXT("Done")) : FString(TEXT("Race with the ")) + Cars[Driving].Title + TEXT("!"), 42, [this] { Next(); }, nullptr, true);
	Shell(P);
}

/** The car on the left, its four parts on the right. The whole sign of a part is its button. */
void SMenuScreens::PhoneGarage(FPainter& P)
{
	Backdrop(P, TEXT("title"), true, .3f);
	constexpr float Left = 540.f, Top = 118.f;
	const FVector2f Feet(14 + Left * .5f, H - 60.f), Space(Left + 30.f, 440);
	if (!TitleCar.DrawPair(P, Feet, Space, true, true))
		for (const FCarFace& K : Cars) if (K.Name == Pick.Car) P.Image(K.Icon, Feet - FVector2f(220, 430), { 440, 440 });
	for (const FCarFace& K : Cars)
	{
		if (K.Name != Pick.Car) continue;
		const FCarWords Details = WordsOfCar(K.Name);
		Fitted(P, K.Title, { 14 + Left * .5f, Top }, Left - 20, EFont::Sign, 54, Mustard, EAlign::Center, 6);
		if (!Details.Trick.IsEmpty()) Fitted(P, TEXT("Trick: ") + Details.Trick, { 14 + Left * .5f, Top + 78 }, Left - 20, EFont::ExtraBold, 32, Cream, EAlign::Center, 4);
		if (!Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { 14 + Left * .5f, Top + 120 }, Left - 20, EFont::ExtraBold, 29, Mustard, EAlign::Center, 4);
	}
	const float X0 = Left + 34.f, Wide = (W - X0 - 14.f - 14.f) * .5f, High = 238.f;
	const FMenuRaceCar BeforeUpgrade = Racing.IsNone() ? FMenuRaceCar{} : RaceCarFor(Pick.Car);
	for (int32 n = 0; n < 4; ++n)
	{
		const FPartCard& C = PartCards[n];
		const int32 Level = Me().Level(Pick.Car, C.Name);
		const FGarageOffer O = Me().Offer(Pick.Car, C.Name);
		const bool bFull = !O.Level, bCan = !bFull && O.Cost <= Me().Points();
		const FVector2f Home(X0 + n % 2 * (Wide + 14.f), Top + n / 2 * (High + 12.f)), At = Home + FVector2f(ShakeOf(C.Name), 0), Size(Wide, High);
		if (On(C.Name)) P.FocusRing(At, Size);
		P.Plate(EPlate::Navy, At, Size);
		P.Image(C.Icon, At + FVector2f(16, 10), { 72, 72 });
		P.Text(FSpelled::Of(C.Name), At + FVector2f(98, 22), EFont::Sign, 34);
		P.Text(FString::Printf(TEXT("%d/%d"), Level, UProfile::MostLevels), At + FVector2f(Wide - 24, 20), EFont::Black, 36, Cream, EAlign::Right);
		FString Says = bFull ? FString(TEXT("Fully upgraded: ")) + C.Finished : TEXT("Next: ") + Small(O.What);
		if (!Racing.IsNone() && !bFull)
		{
			Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
			if (Says.IsEmpty()) Says = TEXT("In rounds: ") + Small(O.What);
		}
		PhoneText(P, Says, At + FVector2f(24, 84), Wide - 48, 65, 30, bFull ? Cream : Mustard, 1.05f);
		const float Bar = (Wide - 48.f) / UProfile::MostLevels;
		for (int32 i = 0; i < UProfile::MostLevels; ++i) P.Fill(At + FVector2f(24 + i * Bar, 154), { Bar - 5, 14 }, i < Level ? Cream : i == Level ? Mustard : Ink, 4);
		P.Outlined(At + FVector2f(20, 176), { Wide - 40, 50 }, bFull ? Teal : bCan ? Mustard : Hex(0x46586A), 11);
		const FLinearColor T = bFull || !bCan ? Cream : Ink;
		if (bFull) P.Text(TEXT("As good as it gets"), At + FVector2f(Wide * .5f, 180), EFont::Sign, 30, T, EAlign::Center);
		else
		{
			const float CW = P.Text(Number(O.Cost), At + FVector2f(Wide - 36, 178), EFont::Black, 38, T, EAlign::Right);
			Bolt(P, At + FVector2f(Wide - 80 - CW, 182), 38);
			Fitted(P, bCan ? FString(TEXT("Upgrade")) : FString::Printf(TEXT("Need %s more"), *Number(O.Cost - Me().Points())), At + FVector2f(38, 180), Wide - 134 - CW, EFont::Sign, 30, T);
		}
		Add(C.Name, Home, Size, [this, Part = C.Name, Middle = At + Size * .5f] { BuyPart(Part, Middle); }, true);
	}
	const float LowY = Top + 2 * (High + 12.f);
	HatSign(P, { X0, LowY });
	const float BX = X0 + 438.f, BWide = W - 14.f - BX;
	Button(P, "Crew", EPlate::Teal, { BX, LowY }, { BWide, 88 }, TEXT("Change car & driver"), 36, [this] { GarageDoor(); }, nullptr, true);
	const TCHAR* Done = !Racing.IsNone() ? TEXT("Back to race") : GarageFrom == EMenu::Map ? TEXT("Back to maps") : GarageFrom == EMenu::Towers ? TEXT("Back to towers") : TEXT("Done");
	Button(P, "Go", EPlate::Mustard, { BX, LowY + 98 }, { BWide, 88 }, Done, 38, [this] { BackOne(); }, nullptr, true);
	Shell(P);
}

void SMenuScreens::PhoneTowers(FPainter& P)
{
	Backdrop(P, TEXT("drive-jump"), true);
	const int32 Most = UProfile::MostTowerSpots(), Room = Me().TowerSpots();
	Pick.Towers.RemoveAll([this](FName Type) { return !Me().CanUse("Tower", Type); });
	if (Pick.Towers.Num() > Room) Pick.Towers.SetNum(Room);
	const bool bNone = Pick.Towers.IsEmpty();

	// What comes along, and the button that starts.
	const float GoWide = 430.f, Row = W - 28.f - GoWide - 20.f, Step = FMath::Min(Row / Most, 210.f), Wide = Step - 12.f, Top = 122.f, High = 176.f;
	for (int32 i = 0; i < Most; ++i)
	{
		const FVector2f At(14 + i * Step, Top);
		const FTowerFace* T = Pick.Towers.IsValidIndex(i) ? FaceOf(Pick.Towers[i]) : nullptr;
		const int32 Stars = UProfile::StarsForSpot(i + 1);
		P.Fill(At, { Wide, High }, Hex(0x0E1B28, T ? .45f : .3f), 16);
		if (T)
		{
			const FVector2f S = PictureSize(T->Picture);
			const FVector2f K = S * FMath::Min(Wide / FMath::Max(S.X, 1.f), 128.f / FMath::Max(S.Y, 1.f));
			P.Image(T->Picture, At + FVector2f((Wide - K.X) * .5f, 132 - K.Y), K);
		}
		else if (i < Room) P.Text(TEXT("?"), At + FVector2f(Wide * .5f, 14), EFont::Sign, 76, Cream, EAlign::Center);
		else Lock(P, At + FVector2f(Wide * .5f, 68), 58);
		const FString Says = T ? FString(T->Title) : i < Room ? FString(TEXT("Free")) : Stars > 0 && Me().Stars() >= Stars ? FString(TEXT("Next round")) : FString::Printf(TEXT("%d %s"), Stars, Stars == 1 ? TEXT("star") : TEXT("stars"));
		Fitted(P, Says, At + FVector2f(Wide * .5f, 134), Wide - 12, EFont::ExtraBold, 28, T || i < Room ? Cream : Mustard, EAlign::Center);
	}
	Button(P, "Go", bNone ? EPlate::Off : EPlate::Red, { W - 14 - GoWide, Top + 14 }, { GoWide, 122 }, bNone ? FString(TEXT("Pick a tower")) : FString::Printf(TEXT("Start on %s!"), *FGameData::Get().LevelName(Pick.Difficulty)), 42, [this] { Next(); }, nullptr, true);

	// One line about the tower that was touched last.
	const int32 Count = UE_ARRAY_COUNT(TowerFaces);
	FString Line = Pick.Towers.Num() >= Room ? FString(TEXT("Tap one of yours to swap it")) : FString::Printf(TEXT("%d free. Tap a tower to bring it"), Room - Pick.Towers.Num());
	for (int32 i = 0; i < Count; ++i) if (On(SpotId(TEXT("Tower"), i))) Line = FString(TowerFaces[i].Title) + TEXT(": ") + TowerFaces[i].Role;
	const bool bKites = FFlyerFacts::bSymbol;
	Fitted(P, Line, { 20, Top + High + 12 }, W - (bKites ? 300.f : 40.f), EFont::ExtraBold, 34, Mustard, EAlign::Left, 5);
	if (bKites)
	{
		FFlyerFacts::Kite(P, { W - 214, Top + High + 34 }, 22);
		P.Text(TEXT("Hits flyers"), { W - 180, Top + High + 16 }, EFont::ExtraBold, 29, Cream, EAlign::Left, 4);
	}

	const int32 Across = (Count + 1) / 2;
	const float TileTop = Top + High + 66.f, CellX = (W - 28.f) / Across, CellY = (H - TileTop - 10.f) / 2.f;
	for (int32 i = 0; i < Count; ++i)
	{
		const FTowerFace& T = TowerFaces[i];
		const FName Id = SpotId(TEXT("Tower"), i);
		const bool bUse = Me().CanUse("Tower", T.Name), bIn = Pick.Towers.Contains(T.Name);
		const FVector2f Home(14 + i % Across * CellX, TileTop + i / Across * CellY), At = Home + FVector2f(ShakeOf(Id), 0), Size(CellX - 12, CellY - 12);
		if (On(Id)) P.FocusRing(At, Size);
		P.Plate(bIn ? EPlate::Teal : EPlate::Navy, At, Size);
		const FVector2f S = PictureSize(T.Picture);
		const float Tall = Size.Y - 78.f, K = FMath::Min((Size.X - 24.f) / FMath::Max(S.X, 1.f), Tall / FMath::Max(S.Y, 1.f));
		P.Image(T.Picture, At + FVector2f((Size.X - S.X * K) * .5f, 10 + (Tall - S.Y * K) * .5f), S * K, bUse ? FLinearColor::White : Shadow);
		if (!bUse) Lock(P, At + FVector2f(Size.X * .5f, 10 + Tall * .5f), 60);
		else if (FFlyerFacts::bSymbol && FFlyerFacts::Always(T.Name)) FFlyerFacts::Kite(P, At + FVector2f(28, 32), 26);
		const int32 Need = UProfile::StarsForTower(T.Name);
		const FString When = bUse ? FString() : !UProfile::InGame("Tower", T.Name) ? FString(TEXT("Soon")) : Need <= Me().Stars() ? FString(TEXT("Earned")) : FString::Printf(TEXT("%d %s"), Need, Need == 1 ? TEXT("star") : TEXT("stars"));
		Fitted(P, T.Title, At + FVector2f(Size.X * .5f, Size.Y - (bUse ? 52 : 68)), Size.X - 20, EFont::ExtraBold, 29, Cream, EAlign::Center);
		if (!bUse) Fitted(P, When, At + FVector2f(Size.X * .5f, Size.Y - 38), Size.X - 20, EFont::ExtraBold, 26, Mustard, EAlign::Center);
		if (bIn) P.Piece(TEXT("check"), At + FVector2f(Size.X - 50, 4), { 46, 46 });
		Add(Id, Home, Size, [this, Id, bUse, Room, Name = T.Name]
		{
			if (!bUse) { Shake(Id); return; }
			if (Pick.Towers.Contains(Name)) { Pick.Towers.Remove(Name); Sound(TEXT("ui_back"), 2); }
			else if (Pick.Towers.Num() < Room) { Pick.Towers.Add(Name); Sound(TEXT("ui_click"), 3); }
			else Shake(Id);
		}, true);
	}
	Shell(P);
}

// ---------------------------------------------------------------- difficulty

FName SMenuScreens::LastLevel() const
{
	return Pick.Difficulty == "Easy" ? FName("Hard0") : Pick.Difficulty == "Hard" ? FName("Hard2") : FName("Hard1");
}

void SMenuScreens::ChooseLevel(int32 Which)
{
	if (Page == EMenu::Map)
	{
		if (!ShownRace.IsNone() || !Me().CanUse("Map", Maps[ShownMap].Name)) { Shake("Info"); return; }
		PickMap(Maps[ShownMap].Name);
	}
	Pick.Difficulty = Difficulties[Which];
	Sound(TEXT("pick_difficulty"), 3, Which + 1);
	Keep();
	// A finger that picks how hard wants to play. Towers, car and driver are the last ones, and each has its button on the map page.
	if (Fingers::Used() && Pick.Towers.Num() && Pick.Towers.Num() <= Me().TowerSpots()) { StartRound(); return; }
	Open(EMenu::Towers);
}

void SMenuScreens::DifficultyButtons(FPainter& P)
{
	const FKeyName KeyNext = FKeyName{ FGameSettings::Get().Hint(EAct::Accept).Key, TEXT("Menu") };
	const FVector2f At(W - 590, H - 496);
	P.Plate(EPlate::Navy, At, { 560, 354 });
	P.Text(TEXT("Difficulty"), At + FVector2f(26, 20), EFont::Sign, 36, Mustard);
	Button(P, "Compare", EPlate::Teal, At + FVector2f(320, 16), { 218, 58 }, TEXT("Compare"), 25, [this]
	{
		PickMap(Maps[ShownMap].Name);
		Sound(TEXT("ui_click"), 3); Open(EMenu::Hard);
	}, nullptr, true);
	for (int32 i = 0; i < 3; ++i)
	{
		const FName Id = SpotId(TEXT("Hard"), i);
		const FVector2f Row = At + FVector2f(24, 86 + i * 84), Size(512, 74);
		const bool bLast = Id == LastLevel(), bWon = (Me().StarsOn(Maps[ShownMap].Name) >> i) & 1;
		if (On(Id)) P.FocusRing(Row, Size);
		P.Plate(bLast ? EPlate::Teal : EPlate::Cream, Row, Size);
		const FLinearColor Color = bLast ? Cream : Ink;
		P.Star(Row + FVector2f(48, 37), 27, Ink);
		if (bWon) P.Star(Row + FVector2f(48, 37), 22, Mustard);
		P.Text(FGameData::Get().LevelName(Difficulties[i]), Row + FVector2f(92, 0), EFont::Sign, 30, Color);
		Fitted(P, HowHardText[i], Row + FVector2f(92, 34), 390, EFont::Bold, 23, Color);
		if (bLast) P.Piece(TEXT("check"), Row + FVector2f(447, 11), { 38, 38 });
		Add(Id, Row, Size, [this, i] { ChooseLevel(i); }, true);
	}
	Button(P, "Go", EPlate::Mustard, { W - 590, H - 128 }, { 560, 98 }, TEXT("Choose towers"), 40, [this]
	{
		ChooseLevel(FMath::Max(0, MakeArrayView(Difficulties).Find(Pick.Difficulty)));
	}, P.bPad || On("Go") ? &KeyNext : nullptr, true);
}

/** Left and right only ever walk through the three. */
void SMenuScreens::StepHard(int32 Way)
{
	int32 At = FMath::Max(MakeArrayView(Difficulties).Find(Pick.Difficulty), 0);
	for (int32 i = 0; i < 3; ++i) if (Spots.Is(SpotId(TEXT("Hard"), i))) At = i;
	const int32 To = FMath::Clamp(At + Way, 0, 2);
	Spots.Focus(SpotId(TEXT("Hard"), To));
	if (To != At) Hop();
}

void SMenuScreens::HowHard(FPainter& P)
{
	const FMapCard* M = &Maps[0];
	for (const FMapCard& C : Maps) if (C.Name == Pick.Map) M = &C;
	Backdrop(P, M->Big ? M->Big : TEXT("race-map"), true, .35f);
	const bool bTouch = Fingers::Used(); // a phone has the room only for one title, and a tap on a card starts
	if (!bTouch) P.Text(TEXT("How hard?"), { W * .5f, 116 }, EFont::Sign, 62, Mustard, EAlign::Center, 6, 5);
	const FVector2f Size(540, 690);
	const auto Compared = [](float V) { const int32 By = FMath::RoundToInt((V - 1.f) * 100.f); return By ? FString::Printf(TEXT("%s%d%%"), By > 0 ? TEXT("+") : TEXT("-"), FMath::Abs(By)) : FString(TEXT("Normal")); };
	// Medium is what the other two are compared with, so the numbers in its row can be anything.
	const FDifficultyInfo* Middle = FGameData::Get().Difficulties.Find("Medium");
	const FDifficultyInfo Usual = Middle ? *Middle : FDifficultyInfo();
	for (int32 i = 0; i < 3; ++i)
	{
		const FDifficultyInfo* Info = FGameData::Get().Difficulties.Find(Difficulties[i]);
		if (!Info) continue;
		const FName Id = SpotId(TEXT("Hard"), i);
		const FVector2f At((W - 3 * Size.X - 2 * 34) * .5f + i * (Size.X + 34), bTouch ? 146.f : 226.f);
		const bool bOn = On(Id);
		const FPainter Q = P.Group(At, Size, bOn ? 1.03f : 1.f);
		if (bOn) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(EPlate::Navy, { 0, 0 }, Size);
		// One wave, two waves, three waves
		for (int32 w = 0; w <= i; ++w)
		{
			TArray<FVector2f> Wave;
			for (int32 k = 0; k <= 32; ++k) Wave.Add({ 158 + k * 7.f, 104 - w * 26 + 9.f * FMath::Sin(k * PI / 4.f) });
			Q.Line(Wave, Ink, 20); Q.Line(Wave, WaterLight, 11);
		}
		Q.Text(Info->DisplayName, { Size.X * .5f, 130 }, EFont::Sign, 66, Mustard, EAlign::Center);
		Q.Wrapped(HowHardText[i], { 40, 218 }, Size.X - 80, EFont::Bold, 30, Cream, 1.2f, EAlign::Center);
		FVector2f L(40, 278);
		L.Y += Dotted(Q, L, Size.X - 80, TEXT("Surfers"), Compared(Info->EnemyCount / Usual.EnemyCount));
		L.Y += Dotted(Q, L, Size.X - 80, TEXT("Their health at first"), Compared(Info->EnemyHealth / Usual.EnemyHealth));
		L.Y += Dotted(Q, L, Size.X - 80, TEXT("Their damage at first"), Compared(Info->EnemyDamage / Usual.EnemyDamage));
		L.Y += Dotted(Q, L, Size.X - 80, TEXT("Garage points"), FString::Printf(TEXT("\u00D7%s"), *FString::SanitizeFloat(Info->GaragePoints, 0)));
		// What you did there so far
		const bool bWon = Me().StarsOn(M->Name) >> i & 1;
		const float Time = Me().BestSeconds(M->Name, Difficulties[i]);
		const int32 Best = Me().BestWave(M->Name, Difficulties[i]);
		Q.Star({ 78, 618 }, 31, bWon ? Mustard : Hex(0x0E1B28, .75f));
		Q.Text(Time > 0.f ? FString::Printf(TEXT("Won in %d:%02d"), FMath::RoundToInt(Time) / 60, FMath::RoundToInt(Time) % 60) : bWon ? FString(TEXT("Won")) : Best ? FString::Printf(TEXT("Your best: wave %d"), Best) : FString(TEXT("Not won yet")), { 126, 598 }, EFont::ExtraBold, 31, bWon ? Mustard : Cream);
		P.Layer = Q.Layer;
		Add(Id, At, Size, [this, i] { ChooseLevel(i); }, false, .93f); // clear of the title
	}
	if (bTouch) { P.Text(TEXT("Tap one to play it"), { W * .5f, 872 }, EFont::ExtraBold, 38, Cream, EAlign::Center, 5); Shell(P); return; }
	const FString Hint = TEXT("Choose towers");
	const FKeyName Go = FGameSettings::Get().Hint(EAct::Accept);
	const float KW = FPainter::KeyWidth(Go, P.bPad), TW = Measure(Hint, Font(EFont::ExtraBold, 28)).X, X = (W - KW - 16 - TW) * .5f;
	P.Key(Go, { X, H - 92 }); P.Text(Hint, { X + KW + 16, H - 88 }, EFont::ExtraBold, 28, Cream, EAlign::Left, 4);
	Shell(P);
}

// ---------------------------------------------------------------- driver and car

FMenuRaceCar FMenuRaceCar::Preview(FName Race, FName Car, FName Driver, const TMap<FName, int32>& Levels, const UTunePanel* Panel)
{
	const int32 Stage = Panel ? Panel->PickedCar() : 1;
	FCarInfo Info = FGameData::Get().Car(Car, Stage == 1 ? FCarStart::Levels(Levels) : FCarModel::Levels(Stage));
	// Kevin's bonus isn't drawn until the start. Show the car before that draw.
	if (!Driver.IsNone() && FGameData::Get().Table("drivers").Get(Driver).Name("Stat") == "Random") Driver = NAME_None;
	FName Picked;
	FRandomStream Dice(1);
	const FRaceBonuses Stats = FRaceBonuses::Apply(Info, Driver, Picked, Dice);
	const bool bFaster = FRaceFeel::FastFor(Race);
	FRaceFeel::Lift(Info, bFaster);
	// A private copy of the same plain tuning as SetTuning. Painting never changes the live car or allocates a UObject per frame.
	static TStrongObjectPtr<UBuggyTuning> T;
	if (!T) T.Reset(NewObject<UBuggyTuning>());
	FCarModel::Numbers("Buggy", 1, *T);
	Info.Drive(*T);
	if (Panel && Stage == 1) Panel->PreviewChanges(Car, *T);
	FRaceFeel::MakeFaster(*T, bFaster);
	FRaceData::Get().Steady(*T, Car);
	return { T->TopSpeed * 3.6f, T->BoostTopSpeed * 3.6f, T->BoostSeconds, T->EngineAccel, T->BoostAccel, Info.Health,
		T->SideGrip, T->SteerResponse, T->BrakeAccel, T->DriftBoostPerSecond, T->Sand.TopSpeed, T->Sand.Grip,
		T->DampingIn, T->FlipReward, T->AirSteer, T->Gravity, Stats };
}

FString FMenuRaceCar::UpgradeOffer(const FMenuRaceCar& Next) const
{
	TArray<FString> Gains;
	const auto Gain = [&Gains](const TCHAR* Label, float Before, float After)
	{
		if (Before != After && Before > 0.f) Gains.Add(FString::Printf(TEXT("%s %s%.1f%%"), Label, After > Before ? TEXT("+") : TEXT(""), (After / Before - 1.f) * 100.f));
	};
	if (Top != Next.Top) Gains.Add(FString::Printf(TEXT("Top %.1f to %.1f km/h"), Top, Next.Top));
	if (Boost != Next.Boost) Gains.Add(FString::Printf(TEXT("Boost %.1f to %.1f km/h"), Boost, Next.Boost));
	if (Seconds != Next.Seconds) Gains.Add(FString::Printf(TEXT("Boost %.1f to %.1f s"), Seconds, Next.Seconds));
	Gain(TEXT("Acceleration"), Pull, Next.Pull);
	Gain(TEXT("Boost power"), Kick, Next.Kick);
	Gain(TEXT("Grip"), Grip, Next.Grip);
	Gain(TEXT("Steering"), Steering, Next.Steering);
	Gain(TEXT("Braking"), Brakes, Next.Brakes);
	Gain(TEXT("Boost from drifts"), Drift, Next.Drift);
	Gain(TEXT("Speed on sand"), SandSpeed, Next.SandSpeed);
	Gain(TEXT("Grip on sand"), SandGrip, Next.SandGrip);
	Gain(TEXT("Landing damping"), Damping, Next.Damping);
	Gain(TEXT("Boost from tricks"), Tricks, Next.Tricks);
	Gain(TEXT("Air steering"), AirSteer, Next.AirSteer);
	Gain(TEXT("Gravity"), Gravity, Next.Gravity);
	Gain(TEXT("Ram damage"), Bonuses.Ram, Next.Bonuses.Ram);
	Gain(TEXT("Damage taken from rams"), HitTaken(), Next.HitTaken());
	if (Health != Next.Health) Gains.Add(FString::Printf(TEXT("Health %.0f to %.0f"), Health, Next.Health));
	return Gains.IsEmpty() ? FString() : TEXT("This race: ") + FString::Join(Gains, TEXT(", "));
}

FMenuRaceCar SMenuScreens::RaceCarFor(FName Car, FName Part, int32 Level) const
{
	TMap<FName, int32> Levels = ClubRace && ClubRace->Setup.bFullCar ? FCarModel::Levels(2) : Me().Levels(Car);
	if (!Part.IsNone()) Levels.Add(Part, Level);
	const UGameInstance* Game = Owner.IsValid() ? Owner->GetGameInstance() : nullptr;
	return FMenuRaceCar::Preview(Racing, Car, Pick.Driver, Levels, Game ? Game->GetSubsystem<UTunePanel>() : nullptr);
}

void SMenuScreens::Ride(FPainter& P)
{
	const FKeyName KeyNext = FKeyName{ FGameSettings::Get().Hint(EAct::Accept).Key, TEXT("Menu") };
	const int32 Crew = UE_ARRAY_COUNT(Drivers);
	for (int32 i = 0; i < Crew; ++i) if (On(SpotId(TEXT("Driver"), i))) { ShownDriver = i; bCarInfo = false; }
	const TArray<int32> Tiles = CarTiles(Me());
	for (const int32 i : Tiles) if (On(SpotId(TEXT("Car"), i))) { ShownCar = i; bCarInfo = true; }
	Backdrop(P, TEXT("title"), true, .26f);
	const FVector2f Feet(bCarInfo ? 626 : 922, H - 390);
	if (!TitleCar.DrawPair(P, Feet, { bCarInfo ? 886.f : 540.f, 490 }, false, true))
		for (const FCarFace& K : Cars) if (K.Name == Pick.Car) P.Image(K.Icon, Feet - FVector2f(232, 464), { 464, 464 });
	const auto Bonus = [this](FName D) { return Racing.IsNone() ? FGameData::Get().Table("drivers").Get(D).Text("What") : FRaceBonuses::DriverText(D); };

	// Two rows of eight, and the plate grows upwards.
	const FVector2f A(30, H - 370);
	P.Plate(EPlate::Navy, A, { 1164, 340 });
	P.Text(TEXT("Driver"), A + FVector2f(24, 16), EFont::Sign, 38, Mustard);
	const float DW = Measure(TEXT("Driver"), Font(EFont::Sign, 38)).X;
	// The sign above already says it about whoever it shows.
	if (bCarInfo || Drivers[ShownDriver].Name != Pick.Driver) Fitted(P, FGameData::Get().Table("drivers").Get(Pick.Driver).Text("DisplayName") + TEXT(": ") + Small(Bonus(Pick.Driver)), A + FVector2f(42 + DW, 25), 1080 - DW, EFont::Bold, 28, Cream);
	for (int32 i = 0; i < Crew; ++i)
	{
		const FFace& D = Drivers[i];
		const FName Id = SpotId(TEXT("Driver"), i);
		const FVector2f C = A + FVector2f(24 + i % 8 * 140, 80 + i / 8 * 124), Size(132, 116);
		const bool bMine = Pick.Driver == D.Name, bUse = Me().CanUse("Driver", D.Name);
		if (On(Id)) P.FocusRing(C, Size, 14, Cream);
		P.Outlined(C, Size, bMine ? Mustard : NavyLight, 14, 3);
		P.Image(D.Icon, C + FVector2f(16, 8), { 100, 100 }, bUse ? FLinearColor::White : Shadow);
		if (!bUse) Lock(P, C + FVector2f(114, 98), 42);
		Add(Id, C, Size, [this, i, bUse, bMine] { if (!bUse) { Shake("Info"); return; } if (bMine) { Next(); return; } Pick.Driver = Drivers[i].Name; Keep(); if (!UDriverVoice::Hello(Owner.Get(), Pick.Driver)) Sound(TEXT("pick_driver"), 10, i % 10 + 1); }, true);
	}
	const FVector2f B(1216 + (W - 1920), H - 292);
	// Five in a row, and more rows grow upwards. A sixteenth car, the secret one, makes it six narrower ones, because a fourth row would cover the card above.
	const int32 Across = Tiles.Num() > 15 ? 6 : 5, Rows = (Tiles.Num() + Across - 1) / Across;
	const float Step = Across > 5 ? 107.f : 128.f, Side = Across > 5 ? 98.f : 116.f, Px = Across > 5 ? 19.f : 22.f;
	constexpr float RowStep = 120;
	P.Plate(EPlate::Navy, B - FVector2f(0, (Rows - 1) * RowStep), { 674, 146.f + (Rows - 1) * RowStep });
	int32 Driving = 0;
	for (int32 Tile = 0; Tile < Tiles.Num(); ++Tile)
	{
		const int32 i = Tiles[Tile];
		const FCarFace& K = Cars[i];
		const FName Id = SpotId(TEXT("Car"), i);
		const FVector2f C = B + FVector2f(20 + Tile % Across * Step, 18 - (Rows - 1 - Tile / Across) * RowStep), Size(Side, 104);
		const bool bMine = Pick.Car == K.Name, bUse = Me().CanUse("Car", K.Name), bSale = !bUse && UProfile::InGame("Car", K.Name);
		if (bMine) Driving = i;
		if (On(Id)) P.FocusRing(C, Size, 14, Cream);
		P.Outlined(C, Size, bMine ? Mustard : NavyLight, 14, 3);
		if (i == 0) P.Image(K.Icon, C + FVector2f(Side * .5f - 46, 0), { 92, 79 }); else P.Image(K.Icon, C + FVector2f(Side * .5f - 40, 0), { 80, 80 }, bUse || bSale ? FLinearColor::White : Shadow);
		// A price, or whose it is: every car says one of the two, inside its tile so the ring around another one never covers it.
		if (bUse || bSale)
		{
			const FString Says = bUse ? FString(TEXT("Yours")) : Number(UProfile::PriceOf(K.Name));
			const bool bCan = bUse || Me().Points() >= UProfile::PriceOf(K.Name);
			const float Coin = bUse ? 0.f : Px + 5.f, Wide = Measure(Says, Font(EFont::Black, Px)).X + Coin + Px - 4.f, X = (Side - Wide) * .5f;
			P.Outlined(C + FVector2f(X, 70), { Wide, 30 }, bUse ? Teal : bCan ? Mustard : Hex(0x46586A), 10, 3, Ink);
			if (bSale) Bolt(P, C + FVector2f(X + Px * .5f - 3, 73), 24);
			P.Text(Says, C + FVector2f(X + Px * .5f - 2 + Coin, 70 + (22 - Px) * .7f), EFont::Black, Px, bSale && bCan ? Ink : Cream);
		}
		else Lock(P, C + FVector2f(Side - 18, 86), 40);
		if (bMine) P.Piece(TEXT("check"), C + FVector2f(Side - 38, 3), { 34, 34 });
		Add(Id, C, Size, [this, i, bUse, bMine, bSale] { if (bSale) { BuyCar(i); return; } if (!bUse) { Shake("Info"); return; } if (bMine) { Next(); return; } Pick.Car = Cars[i].Name; Keep(); Sound(TEXT("pick_car"), 10, i % 10 + 1); }, true);
	}
	// While looking at a different car, Enter buys or picks it.
	bool bEnterGoes = On("Go") || On(SpotId(TEXT("Car"), Driving));
	for (int32 i = 0; i < Crew; ++i) bEnterGoes |= Drivers[i].Name == Pick.Driver && On(SpotId(TEXT("Driver"), i));
	const FString Label = Racing.IsNone() ? FString(TEXT("Done")) : FString(TEXT("Race with the ")) + Cars[Driving].Title + TEXT("!");
	Button(P, "Go", Racing.IsNone() ? EPlate::Mustard : EPlate::Red, { B.X, H - 126 }, { 674, 96 }, Label, 42, [this] { Next(); }, bEnterGoes ? &KeyNext : nullptr);

	// The right side is always about a car: the one the duck looks at, or else the one they drive. As wide as the tiles under it.
	{
		const int32 Car = bCarInfo ? ShownCar : Driving;
		const FCarFace& K = Cars[Car];
		const bool bUse = Me().CanUse("Car", K.Name), bInGame = UProfile::InGame("Car", K.Name);
		const int32 Cost = UProfile::PriceOf(K.Name), Missing = Cost - Me().Points();
		ECarSign State = bUse ? (Car == Driving ? ECarSign::Driving : ECarSign::Mine) : !bInGame ? ECarSign::Soon : Missing > 0 ? ECarSign::Short : ECarSign::Sale;
		const bool bOnlyLook = SignToSee > 0;
		if (bOnlyLook) State = ECarSign(SignToSee - 1);
		const FCarWords Says = WordsOfCar(K.Name);
		const FVector2f Card(B.X + (bCarInfo ? ShakeOf("Info") : 0.f), 116), CardSize(674, FMath::Min(420.f, B.Y - (Rows - 1) * RowStep - 12 - 116)), L = Card + FVector2f(28, 0);
		const float Room = CardSize.X - 56;
		P.Plate(EPlate::Navy, Card, CardSize);
		Fitted(P, K.Title, L + FVector2f(0, 8), Room, EFont::Sign, 46, Mustard);
		if (!Racing.IsNone())
		{
			const FMenuRaceCar RaceCar = RaceCarFor(K.Name);
			const FRaceBonuses& RaceStats = RaceCar.Bonuses;
			const FString Note = Pick.Driver == "Kevin" && FRaceBonuses::bDrivers ? TEXT("before Kevin's draw") : FRaceFeel::FastFor(Racing) ? TEXT("race speed bonus included") : TEXT("standard speed");
			Fitted(P, FRaceData::Get().Track(Racing).Title + TEXT("  ·  ") + Note, L + FVector2f(0, 66), Room, EFont::Bold, 27, Cream);
			P.Fill(L + FVector2f(-6, 104), { Room + 12, 122 }, Ink, 12);
			Fitted(P, FString::Printf(TEXT("Top speed  %.0f km/h"), RaceCar.Top), L + FVector2f(12, 113), Room - 24, EFont::Sign, 33, Mustard);
			Fitted(P, FString::Printf(TEXT("Boost  %.0f km/h for %.1f s"), RaceCar.Boost, RaceCar.Seconds), L + FVector2f(12, 165), Room - 24, EFont::Bold, 28, Cream);
			Fitted(P, FString::Printf(TEXT("Car health  %.0f"), RaceCar.Health), L + FVector2f(0, 234), Room, EFont::Bold, 27, Cream);
			Fitted(P, FString::Printf(TEXT("Damage from a normal ram  %.1f"), RaceStats.Ram), L + FVector2f(0, 269), Room, EFont::Bold, 27, Cream);
			Fitted(P, FString::Printf(TEXT("Damage you take when rammed  %.0f%%"), RaceCar.HitTaken() * 100.f), L + FVector2f(0, 304), Room, EFont::Bold, 27, Cream);
		}
		else
		{
			Fitted(P, K.Feel, L + FVector2f(0, 66), Room, EFont::Bold, 27, Cream);

			// What you buy it for, with the button that does it, like the sign that shows the trick during a round.
			const FKeyName TrickKey = FGameSettings::Get().Hint(EAct::Trick);
			P.Fill(L + FVector2f(-6, 104), { Room + 12, 122 }, Ink, 12);
			const float KW = P.Key(TrickKey, L + FVector2f(12, 114)), LabelWidth = P.Text(TEXT("Its trick"), L + FVector2f(Room - 12, 120), EFont::ExtraBold, 24, Hex(0xAAB4B9), EAlign::Right);
			Fitted(P, Says.Trick, L + FVector2f(26 + KW, 112), Room - 58 - KW - LabelWidth, EFont::Sign, 31, Mustard);
			OneOrTwoLines(P, Says.What, L + FVector2f(12, 163), Room - 24, EFont::Bold, 25, Cream);

			// The same three pictures as in the book of all upgrades.
			const FName FirstWeapon = FGameData::Get().Table("cars").Get(K.Name).Name("StartingWeapon");
			const TPair<FString, FString> Facts[] = { { FLootScreen::Icon(FirstWeapon), FString(TEXT("Starts with: ")) + FGameData::Get().Table("weapons").Get(FirstWeapon).Text("DisplayName") }, { TEXT("big-tank"), GroundInShort(Says.Ground) }, { TEXT("tower-lighthouse"), Says.Towers } };
			for (int32 i = 0; i < 3; ++i)
			{
				const FVector2f At = L + FVector2f(0, 234 + i * 35);
				if (Facts[i].Value.IsEmpty()) continue;
				P.Image(Facts[i].Key, At + FVector2f(-4, -1), { 36, 36 });
				Fitted(P, Facts[i].Value, At + FVector2f(44, 0), Room - 44, EFont::Bold, 27, Cream);
			}
		}

		// Whose it is and what it costs, always in the same place.
		const FVector2f Foot = L + FVector2f(-2, 344), FootSize(Room + 4, 56);
		if (State == ECarSign::Sale || State == ECarSign::Short)
		{
			// Looks like the garage's own buttons. Not the duck's business: the car's tile buys it too.
			const bool bCan = State == ECarSign::Sale;
			if (On("BuyCar")) P.FocusRing(Foot, FootSize);
			P.Outlined(Foot, FootSize, bCan ? Teal : Hex(0x46586A), 11);
			const FKeyName Buy = FGameSettings::Get().Hint(EAct::Accept);
			const float BuyKey = bCan && (On("BuyCar") || On(SpotId(TEXT("Car"), Car))) ? P.Key(Buy, Foot + FVector2f(14, 7)) + 14.f : 0.f;
			const float Price = P.Text(Number(Cost), Foot + FVector2f(FootSize.X - 18, 6), EFont::Black, 36, Cream, EAlign::Right);
			Bolt(P, Foot + FVector2f(FootSize.X - 60 - Price, 10), 36);
			// With nothing at all, "1,200 short" of 1,200 says nothing new. Where points come from does.
			Fitted(P, bCan ? FString(TEXT("Buy it")) : Me().Points() <= 0 ? FString(TEXT("Clear a wave to earn points")) : FString::Printf(TEXT("Need %s more points"), *Number(FMath::Max(Missing, 1))), Foot + FVector2f(18 + BuyKey, 8), FootSize.X - 96 - Price - BuyKey, EFont::Sign, 28, Cream);
			if (!bOnlyLook) Add("BuyCar", Foot, FootSize, [this, Car] { BuyCar(Car); }, true);
		}
		else if (State == ECarSign::Soon)
		{
			Lock(P, Foot + FVector2f(24, 26), 40);
			P.Text(TEXT("Coming soon"), Foot + FVector2f(60, 9), EFont::Sign, 27, Mustard); // nobody should save up for something that can't be driven yet
		}
		else
		{
			P.Piece(TEXT("check"), Foot + FVector2f(6, 8), { 40, 40 });
			P.Text(State == ECarSign::Driving ? TEXT("You drive this one") : TEXT("It's yours"), Foot + FVector2f(60, 9), EFont::Sign, 27, Cream);
			if (State == ECarSign::Mine)
			{
				const FKeyName Take = FGameSettings::Get().Hint(EAct::Accept);
				const float Drive = P.Text(TEXT("Drive it"), Foot + FVector2f(FootSize.X - 8, 11), EFont::ExtraBold, 28, Cream, EAlign::Right);
				P.Key(Take, Foot + FVector2f(FootSize.X - 22 - Drive - FPainter::KeyWidth(Take, P.bPad), 7));
			}
		}
	}
	if (!bCarInfo)
	{
		const FName Name = Drivers[ShownDriver].Name;
		const bool bUse = Me().CanUse("Driver", Name), bInGame = UProfile::InGame("Driver", Name);
		const FVector2f At(30 + ShakeOf("Info"), 130), Size(610, bUse ? 214.f : !bInGame ? 268.f : FChallenges::IsKnown(Name, Me()) ? 356.f : 292.f);
		P.Plate(EPlate::Navy, At, Size);
		Fitted(P, FGameData::Get().Table("drivers").Get(Name).Text("DisplayName"), At + FVector2f(30, 18), 550, EFont::Sign, 50, Mustard);
		Fitted(P, Drivers[ShownDriver].Who, At + FVector2f(30, 90), 550, EFont::Bold, 29, Cream);
		const FString Good = Bonus(Name);
		const float GW = FMath::Min(Measure(Good, Font(EFont::ExtraBold, 29)).X, 514.f);
		P.Fill(At + FVector2f(30, 138), { GW + 36, 52 }, Ink, 10);
		Fitted(P, Good, At + FVector2f(48, 144), 514, EFont::ExtraBold, 29, Mustard);
		if (!bUse)
		{
			Lock(P, At + FVector2f(52, 226), 44);
			if (!bInGame) P.Text(TEXT("Coming soon"), At + FVector2f(88, 208), EFont::ExtraBold, 29, Mustard);
			else if (!FChallenges::IsKnown(Name, Me())) P.Wrapped(FString::Printf(TEXT("Waits for you here: %s"), *FChallenges::MapOf(Name)), At + FVector2f(88, 206), 492, EFont::Bold, 27, Cream, 1.15f);
			else
			{
				const float Down = P.Wrapped(Racing.IsNone() ? FChallenges::Text(Name) : FString(TEXT("In a round: ")) + FChallenges::Text(Name), At + FVector2f(88, 206), 492, EFont::Bold, 27, Cream, 1.15f);
				P.Text(FChallenges::Progress(Name, Me()), At + FVector2f(88, 214 + Down), EFont::ExtraBold, 27, Mustard);
			}
		}
	}
	Shell(P);
}

namespace CarPagesTune
{
	static FTunePageMaker Page(TEXT("Car pages"), 49, [](FTunePage& P, UTunePanel&)
	{
		P.Choice(TEXT("Picking a car: what its sign says, only to look at"), NAME_None, [] { return TArray<FString>{ TEXT("As it is"), TEXT("You drive it"), TEXT("It's yours"), TEXT("Buy it"), TEXT("Points missing"), TEXT("Coming soon") }; }, [] { return SignToSee; }, [](int32 To) { SignToSee = To; }).Starts(0);
	});
}

// ---------------------------------------------------------------- towers

void SMenuScreens::Towers(FPainter& P)
{
	const FKeyName KeyNext = FKeyName{ FGameSettings::Get().Hint(EAct::Accept).Key, TEXT("Menu") };
	Backdrop(P, TEXT("drive-jump"), true);
	// One row with as many spots as there can ever be. The ones that still take stars show their lock, so everybody sees that more are coming.
	const int32 Most = UProfile::MostTowerSpots(), Room = Me().TowerSpots();
	Pick.Towers.RemoveAll([this](FName Type) { return !Me().CanUse("Tower", Type); });
	if (Pick.Towers.Num() > Room) Pick.Towers.SetNum(Room); // the F1 menu took spots away
	// Up to four have all the room they had when four was all there was. More of them move together and get smaller.
	const float Pitch = FMath::Min(1150.f / 3.f, (W - 60.f) / Most), Wide = FMath::Min(350.f, Pitch - 12.f), High = 400.f * FMath::Min(1.f, Wide / 300.f), Mid = Wide * .5f;
	const float X0 = (W - Pitch * Most) * .5f + (Pitch - Wide) * .5f;
	const bool bSmall = Wide < 300.f;
	for (int32 i = 0; i < Most; ++i)
	{
		const bool bOpen = i < Room;
		const FTowerFace* T = Pick.Towers.IsValidIndex(i) ? FaceOf(Pick.Towers[i]) : nullptr;
		const FVector2f At(X0 + i * Pitch, 128);
		const int32 Stars = UProfile::StarsForSpot(i + 1);
		if (T)
		{
			const FVector2f Full = PictureSize(T->Picture);
			const FVector2f S = Full * FMath::Min(High / FMath::Max(Full.Y, 1.f), (Pitch + 40.f) / FMath::Max(Full.X, 1.f));
			P.Image(T->Picture, At + FVector2f(Mid - S.X * .5f, 428 - S.Y), S);
		}
		else
		{
			// A dashed frame where a tower would stand
			const FVector2f Frame(FMath::Min(210.f, Wide - 50.f), High - 100.f), Corner = At + FVector2f(Mid - Frame.X * .5f, 390 - Frame.Y);
			const FLinearColor Dash = bOpen ? Cream : Cream.CopyWithNewOpacity(.45f);
			for (float X = 0; X + 14 <= Frame.X + 1; X += 24) { P.Fill(Corner + FVector2f(X, 0), { 14, 7 }, Dash); P.Fill(Corner + FVector2f(X, Frame.Y - 7), { 14, 7 }, Dash); }
			for (float Y = 0; Y + 14 <= Frame.Y + 1; Y += 24) { P.Fill(Corner + FVector2f(0, Y), { 7, 14 }, Dash); P.Fill(Corner + FVector2f(Frame.X - 7, Y), { 7, 14 }, Dash); }
			if (bOpen) P.Text(TEXT("?"), Corner + FVector2f(Frame.X * .5f, Frame.Y * .5f - (bSmall ? 50 : 70)), EFont::Sign, bSmall ? 66 : 90, Cream, EAlign::Center);
			else Lock(P, Corner + Frame * .5f, bSmall ? 46 : 56);
		}
		P.Plate(EPlate::Navy, At + FVector2f(0, 416), { Wide, 124 });
		const bool bEarned = !bOpen && Stars > 0 && Me().Stars() >= Stars;
		const FString Head = T ? FString(T->Title) : bOpen ? FString(TEXT("Empty spot")) : bEarned ? FString(TEXT("Earned")) : FString::Printf(TEXT("%d %s"), Stars, Stars == 1 ? TEXT("star") : TEXT("stars"));
		const FString Role = T ? FString(T->Role) : bOpen ? FString(TEXT("Pick a tower below")) : bEarned ? FString(TEXT("Opens after a round")) : FString(TEXT("One more kind of tower"));
		Fitted(P, Head, At + FVector2f(Mid, bSmall ? 426 : 430), Wide - (bSmall ? 44 : 30), EFont::Sign, bSmall ? 27 : 31, T || bOpen ? Cream : Mustard, EAlign::Center);
		if (bSmall) P.Wrapped(Role, At + FVector2f(20, 464), Wide - 40, EFont::Bold, 21, Cream, 1.05f, EAlign::Center);
		else Fitted(P, Role, At + FVector2f(Mid, 480), Wide - 30, EFont::Bold, 25, Cream, EAlign::Center);
	}
	// Fewer than there are spots is allowed, so the button says what is still free instead of waiting for it.
	int32 Left = 0;
	for (const FTowerFace& T : TowerFaces) Left += Me().CanUse("Tower", T.Name) && !Pick.Towers.Contains(T.Name);
	const int32 Free = FMath::Min(Room - Pick.Towers.Num(), Left);
	const bool bNone = Pick.Towers.IsEmpty();
	if (Left > 0 && !bNone)
	{
		P.Plate(EPlate::Navy, { W - 390, H - 274 }, { 360, 66 }); // above the head that looks over the button
		Fitted(P, Free == 0 ? FString(TEXT("Uncheck one to swap")) : FString::Printf(TEXT("%d %s still free"), Free, Free == 1 ? TEXT("spot is") : TEXT("spots are")), { W - 210, H - 259 }, 320, EFont::ExtraBold, 26, Mustard, EAlign::Center);
	}
	else if (!bNone && !Me().Stars())
	{
		// Every lock here asks for stars, and somebody new has never seen one.
		P.Plate(EPlate::Navy, { W - 390, H - 274 }, { 360, 66 });
		Fitted(P, TEXT("Win a map to earn stars"), { W - 210, H - 259 }, 320, EFont::ExtraBold, 26, Mustard, EAlign::Center);
	}
	// What the kite on the tiles means, in the place after the last tile
	if (constexpr int32 After = (int32)UE_ARRAY_COUNT(TowerFaces); FFlyerFacts::bSymbol && After % 8)
	{
		const FVector2f At(30 + After % 8 * 160, H - 396 + After / 8 * 188);
		FFlyerFacts::Kite(P, At + FVector2f(24, 90), 24);
		P.Text(TEXT("Hits flyers"), At + FVector2f(46, 73), EFont::ExtraBold, 26, Cream, EAlign::Left, 4.5f);
	}
	Button(P, "Go", bNone ? EPlate::Off : EPlate::Red, { W - 530, H - 134 }, { 500, 104 }, bNone ? FString(TEXT("Pick a tower")) : FString::Printf(TEXT("Start on %s!"), *FGameData::Get().LevelName(Pick.Difficulty)), bNone ? 34 : 42, [this] { Next(); }, bNone || (!P.bPad && !On("Go")) ? nullptr : &KeyNext);
	for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(TowerFaces); ++i)
	{
		const FTowerFace& T = TowerFaces[i];
		const FName Id = SpotId(TEXT("Tower"), i);
		const bool bUse = Me().CanUse("Tower", T.Name), bIn = Pick.Towers.Contains(T.Name);
		// Two rows, so there is room for all of them beside the button.
		const FVector2f At(30 + i % 8 * 160 + ShakeOf(Id), H - 396 + i / 8 * 188), Size(144, 180);
		if (On(Id)) P.FocusRing(At, Size);
		P.Plate(bIn ? EPlate::Teal : EPlate::Navy, At, Size);
		const FVector2f S = PictureSize(T.Picture);
		const float K = FMath::Min(118.f / S.X, 106.f / S.Y);
		P.Image(T.Picture, At + FVector2f(72 - S.X * K * .5f, 65 - S.Y * K * .5f), S * K, bUse ? FLinearColor::White : Shadow);
		if (!bUse) Lock(P, At + FVector2f(72, 66), 56);
		else if (FFlyerFacts::bSymbol && FFlyerFacts::Always(T.Name)) FFlyerFacts::Kite(P, At + FVector2f(24, 30), 24); // hits flyers, see FlyerFacts.h
		if (bUse) P.Wrapped(T.Title, At + FVector2f(10, 121), 124, EFont::ExtraBold, 24, Cream, 1.02f, EAlign::Center);
		else
		{
			Fitted(P, T.Title, At + FVector2f(72, 119), 124, EFont::ExtraBold, 24, Cream, EAlign::Center);
			const int32 Need = UProfile::StarsForTower(T.Name);
			const FString When = !UProfile::InGame("Tower", T.Name) ? FString(TEXT("Soon")) : Need <= Me().Stars() ? FString(TEXT("Earned")) : FString::Printf(TEXT("%d %s"), Need, Need == 1 ? TEXT("star") : TEXT("stars"));
			Fitted(P, When, At + FVector2f(72, 144), 124, EFont::ExtraBold, 24, Mustard, EAlign::Center);
		}
		if (bIn) P.Piece(TEXT("check"), At + FVector2f(106, -10), { 46, 46 });
		Add(Id, { At.X - ShakeOf(Id), At.Y }, Size, [this, Id, bUse, Room, Name = T.Name]
		{
			if (!bUse) { Shake(Id); return; }
			if (Pick.Towers.Contains(Name)) { Pick.Towers.Remove(Name); Sound(TEXT("ui_back"), 2); }
			else if (Pick.Towers.Num() < Room) { Pick.Towers.Add(Name); Sound(TEXT("ui_click"), 3); }
			else Shake(Id);
		}, true);
	}
	Shell(P);
}

// ---------------------------------------------------------------- garage

void SMenuScreens::BuyPart(FName Part, FVector2f Middle)
{
	const FGarageOffer O = Me().Offer(Pick.Car, Part);
	if (!O.Level) { Sound(TEXT("ui_click"), 3); return; }
	// Never for a car that isn't theirs, however this page was opened.
	if (!Me().CanUse("Car", Pick.Car)) { Shake(Part); return; }
	if (!Me().Buy(Pick.Car, Part)) { Shake(Part); return; }
	Sound(TEXT("garage_buy"), 4, UProfile::Parts().Find(Part) + 1);
	Confetti(Middle, 24);
}

void SMenuScreens::BuyCar(int32 Which)
{
	const FCarFace& K = Cars[Which];
	const int32 Cost = UProfile::PriceOf(K.Name);
	if (Me().Points() < Cost) { Shake("Info"); return; }
	FAsk Q;
	Q.Title = FString(TEXT("Buy the ")) + FString(K.Title).ToLower() + TEXT("?");
	const auto Specs = [this](FName Car)
	{
		if (!Racing.IsNone())
		{
			const FMenuRaceCar Card = RaceCarFor(Car);
			return FString::Printf(TEXT("%s: %.0f km/h, boost %.0f km/h, %.0f health."), *FGameData::Get().Table("cars").Get(Car).Text("DisplayName"), Card.Top, Card.Boost, Card.Health);
		}
		const FCarInfo Info = FGameData::Get().Car(Car, FCarStart::Levels(Me().Levels(Car)));
		return FString::Printf(TEXT("%s: %.0f km/h, %.0f health."), *FGameData::Get().Table("cars").Get(Car).Text("DisplayName"), Info.Stats.FindRef("TopSpeed") * 3.6f, Info.Health);
	};
	Q.Text = FString::Printf(TEXT("%s of your %s garage points. You keep both cars. Upgrades don't move over.\n%s\n%s"), *Number(Cost), *Number(Me().Points()), *Specs(Pick.Car), *Specs(K.Name));
	Q.Yes = TEXT("Buy it"); Q.No = TEXT("Not yet"); Q.YesKind = EPlate::Teal;
	Q.OnYes = [this, Which]
	{
		if (!Me().BuyCar(Cars[Which].Name)) { Shake("Info"); return; }
		Pick.Car = Cars[Which].Name; ShownCar = Which; bCarInfo = true;
		Keep();
		Sound(TEXT("unlock_new")); Sound(TEXT("pick_car"), 10, Which % 10 + 1);
		for (const float X : { .25f, .5f, .75f }) Confetti({ W * X, H * .35f }, 40);
	};
	Ask(MoveTemp(Q));
}

void SMenuScreens::GaragePage(FPainter& P)
{
	const FKeyName KeyLeft = FGameSettings::Get().Hint(EAct::Previous);
	const FCarView& View = ViewOf(Pick.Car);
	Backdrop(P, TEXT("title"), true, .28f);
	const FVector2f Off((W - 1920) * .5f, (H - 1080) * .5f);
	const FVector2f Feet = Off + FVector2f(960, 862);
	const FVector2f RoomForCar(982, 542), CarSize = TitleCar.PairSize(RoomForCar, true);
	if (!TitleCar.DrawPair(P, Feet, RoomForCar, true, true))
		for (const FCarFace& K : Cars) if (K.Name == Pick.Car) P.Image(K.Icon, Feet - FVector2f(264, 528), { 528, 528 });
	for (int32 i = 0; i < 4; ++i)
	{
		const FPartCard& C = PartCards[i];
		const bool bLeft = C.At.X < 960;
		if (CarSize.IsZero()) continue;
		FVector2f Anchor = View.Dot[i] - FVector2f(960, 862);
		if (i == 2 && Pick.Car == "Buggy") Anchor.X = -CarSize.X * .21f;
		const FVector2f Dot = Feet + FVector2f(FMath::Clamp(Anchor.X, -CarSize.X * .34f, CarSize.X * .34f),
			FMath::Clamp(Anchor.Y, -CarSize.Y * .66f, -CarSize.Y * .18f));
		const TArray<FVector2f> Wire = { Off + C.At + FVector2f(bLeft ? 424 : 0, 140), Off + FVector2f(View.Bend[i].X, FMath::Min(View.Bend[i].Y, 744.f)), Dot };
		P.Line(Wire, Ink, 13); P.Line(Wire, Mustard, 6);
		P.Circle(Dot, 17, Mustard, 6, Ink);
	}
	// Which car this is and what its trick is called, over the car like the headline of the difficulty page.
	for (const FCarFace& K : Cars)
	{
		if (K.Name != Pick.Car) continue;
		const float Room = PartCards[1].At.X - PartCards[0].At.X - 424 - 60;
		const float Px = FMath::Min(56.f, 56.f * Room / FMath::Max(Measure(K.Title, Font(EFont::Sign, 56)).X, 1.f));
		P.Text(K.Title, { W * .5f, 104 }, EFont::Sign, Px, Mustard, EAlign::Center, 6, 5);
		const FCarWords Details = WordsOfCar(K.Name);
		if (!Details.Trick.IsEmpty()) P.Text(TEXT("Trick: ") + Details.Trick, { W * .5f, 192 }, EFont::ExtraBold, 30, Cream, EAlign::Center, 4);
		if (!Details.Ground.IsEmpty()) Fitted(P, Details.Ground, { W * .5f, 234 }, Room, EFont::ExtraBold, 26, Mustard, EAlign::Center, 4); // outlined like the line above, because the sky behind it is light
	}
	const FMenuRaceCar BeforeUpgrade = Racing.IsNone() ? FMenuRaceCar{} : RaceCarFor(Pick.Car);
	for (const FPartCard& C : PartCards)
	{
		const int32 Level = Me().Level(Pick.Car, C.Name);
		const FGarageOffer O = Me().Offer(Pick.Car, C.Name);
		const bool bFull = !O.Level, bCan = !bFull && O.Cost <= Me().Points();
		const FVector2f At = Off + C.At + FVector2f(ShakeOf(C.Name), 0), Size(424, 272);
		if (On(C.Name)) P.FocusRing(At, Size);
		P.Plate(EPlate::Navy, At, Size);
		P.Image(C.Icon, At + FVector2f(18, 14), { 78, 78 });
		P.Text(FSpelled::Of(C.Name), At + FVector2f(106, 34), EFont::Sign, 30);
		P.Text(FString::Printf(TEXT("%d/%d"), Level, UProfile::MostLevels), At + FVector2f(396, 32), EFont::Black, 32, Cream, EAlign::Right);
		// The two lines keep their room, so the four signs stay the same size.
		FString Says = bFull ? FString(TEXT("Fully upgraded: ")) + C.Finished : TEXT("Next: ") + Small(O.What);
		if (!Racing.IsNone() && !bFull)
		{
			Says = BeforeUpgrade.UpgradeOffer(RaceCarFor(Pick.Car, C.Name, O.Level));
			if (Says.IsEmpty()) Says = TEXT("In rounds: ") + Small(O.What);
		}
		float Px = 28.f;
		while (Px > 16.f && LineCount(Says, 368, Font(EFont::Bold, Px)) * Px * 1.1f > 68.f) Px -= 1.f; // a long one gets three smaller lines and never runs behind the bar
		P.Wrapped(Says, At + FVector2f(28, 96), 368, EFont::Bold, Px, bFull ? Cream : Mustard, 1.1f);
		for (int32 i = 0; i < UProfile::MostLevels; ++i)
		{
			FLinearColor L = i < Level ? Cream : i == Level ? Mustard : Ink;
			if (i == Level && !FGameSettings::Live.bCalm) L.A = .6f + .4f * FMath::Cos(Now * 7.0);
			P.Fill(At + FVector2f(28 + i * 37.3f, 168), { 32, 20 }, i == Level ? Ink : L, 4);
			if (i == Level) P.Fill(At + FVector2f(28 + i * 37.3f, 168), { 32, 20 }, L, 4);
		}
		P.Outlined(At + FVector2f(28, 200), { 368, 50 }, bFull ? Teal : bCan ? Mustard : Hex(0x46586A), 11);
		const FLinearColor T = bFull || !bCan ? Cream : Ink;
		if (bFull) P.Text(TEXT("As good as it gets"), At + FVector2f(212, 205), EFont::Sign, 27, T, EAlign::Center);
		else
		{
			const float CW = P.Text(Number(O.Cost), At + FVector2f(380, 203), EFont::Black, 36, T, EAlign::Right);
			Fitted(P, bCan ? FString(TEXT("Upgrade")) : FString::Printf(TEXT("Need %s more"), *Number(O.Cost - Me().Points())), At + FVector2f(44, 206), 280 - CW, EFont::Sign, 27, T);
			Bolt(P, At + FVector2f(338 - CW, 207), 36);
		}
		Add(C.Name, Off + C.At, Size, [this, Part = C.Name, Middle = At + Size * .5f] { BuyPart(Part, Middle); });
	}
	HatSign(P, Off + FVector2f(28, 858));
	const FVector2f Crew(W * .5f - 388, H - 132);
	Button(P, "Crew", EPlate::Teal, Crew, { 550, 102 }, TEXT("Change car & driver"), 32, [this] { GarageDoor(); }, &KeyLeft, true);
	for (const FFace& D : Drivers) if (D.Name == Pick.Driver) P.Image(D.Icon, Crew + FVector2f(-113, -6), { 112, 112 });
	const TCHAR* Done = !Racing.IsNone() ? TEXT("Back to race") : GarageFrom == EMenu::Map ? TEXT("Back to maps") : GarageFrom == EMenu::Towers ? TEXT("Back to towers") : TEXT("Done");
	Button(P, "Go", EPlate::Mustard, { Crew.X + 578, Crew.Y }, { 342, 102 }, Done, 36, [this] { BackOne(); }, nullptr, true);
	if (IsNew()) Fitted(P, TEXT("Clear waves to earn points"), { W - 211, H - 102 }, 370, EFont::ExtraBold, 28, Cream, EAlign::Center, 4);
	Shell(P);
}
