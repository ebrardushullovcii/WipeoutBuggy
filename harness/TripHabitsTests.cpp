// Bad habits, wrong turns and bucket lists (TripHabits.cpp): the tables, the page, what each rule does to a trip, what a win brings, and that none of it touches anybody who has nothing on.
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "TripDares.h"
#include "TripHabits.h"
#include "TripRules.h"
#include "TripSave.h"

static FTripMore Habits("habits", [](FTripCheck& Say)
{
	using namespace TripHabits;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const auto Key = [](const TCHAR* Front, FName Of) { return FName(*(FString(Front) + Of.ToString())); };
	const FString Was = Book.Text();
	Book.Forget(); FTripSave::Forget(); Reload();
	FTripTilePage* Page = TripExtras::Page(ETripShelf::Habits);

	// ---- the tables
	int32 Turns = 0, Shop = 0; TSet<FName> Ways;
	for (const FHabit& H : All())
	{
		Turns += !H.Route.IsNone(); Shop += H.Price > 0; if (!H.Route.IsNone()) Ways.Add(H.Route);
		if (H.Rules.IsEmpty() && H.Stats.IsEmpty()) Say(false, Str(H.Title) + " does something");
		if (H.Route.IsNone() == (H.Price <= 0)) Say(false, Str(H.Title) + " is either won or bought");
		if (!H.Route.IsNone() && (H.TurnRules.IsEmpty() || !TripRoutes::All().ContainsByPredicate([&H](const FTripRoute& R) { return R.Name == H.Route; }))) Say(false, Str(H.Turn) + " belongs to a route and has a rule");
	}
	Say(Turns == 12 && Ways.Num() == 12 && Shop == 8, "12 wrong turns on 12 routes, and 8 habits in the shop");
	for (const FTripChoice& C : Book.Cars()) Say(Version(C.Name) && DeedsOf(C.Name).Num() == Deeds, Str(C.Title) + " has a bucket list and another version");

	// ---- somebody new
	Say(!IsHere() && TurnsWon() == 0 && Places() == 1, "a new player knows nothing of it");
	ARoadTrip* T = Say.Open(3); Say.Drive(T, 3.f);
	Say(Harder() == 0.f && Faster() == 0.f && TripDares::Habits().IsEmpty(), "and drives as before");
	Book.Totals.FindOrAdd("Route@Cruise@Easy") = 1.f; Say(!IsHere(), "a win on easy opens nothing");
	Book.Totals.FindOrAdd("Route@Cruise@Medium") = 1.f; Say(IsHere(), "a win on medium opens the wrong turn");
	const FHabit& Show = *Find("ShowOff"); const FHabit& Crab = *Find("CrabWalk");
	Say(IsTurnOpen(Show) && !IsTurnOpen(Crab) && Page->Tiles(0).Num() == 20 && Page->Tiles(1).Num() == 12 && Page->Tiles(2).Num() == Book.Cars().Num(), "the page has habits, turns and lists");
	FTripGoal Far; Say(Nearest(Far) && Far.Kind == "Habit" && Far.Thing == "ShowOff", "the garage points to it");
	{ const TArray<FTripGoal> Next = Book.Next(3); Say(Next.Num() == 3 && Next[2].Thing == "ShowOff", "as the third of the nearest goals"); }

	// ---- switching on
	Say(!Turn(Show, true), "what isn't won can't be switched on");
	Book.Pay(3000 - Book.Money()); const FHabit& Light = *Find("Featherweight"); const FHabit& Heavy = *Find("Heavyweight");
	Say(Buy(Light) && Has(Light) && Book.Money() == 500 && !Buy(Heavy), "one is bought, and there's no money for another");
	Say(Turn(Light, true) && IsOn(Light), "it goes on");
	Book.SetNote(Key(TEXT("Habit.Has."), "CrabWalk"), 1.f); Say(Turn(Crab, true) && IsOn(Crab) && !IsOn(Light), "the next one takes its only place");
	for (const TCHAR* N : { TEXT("LeadFoot"), TEXT("ShortFuse"), TEXT("Misfortune") }) Book.SetNote(Key(TEXT("Habit.Has."), N), 1.f);
	Say(Places() == 2 && Turn(Light, true) && HowManyOn() == 2 && !Turn(*Find("LeadFoot"), true), "four wrong turns make room for two, and not for three");
	{ const TGuardValue<int32> More(MorePlaces, 1); Say(Turn(*Find("LeadFoot"), true) && HowManyOn() == 3, "F1 makes more room"); }
	for (const FHabit& H : All()) Turn(H, false);
	Say(HowManyOn() == 0, "and all go off again");

	// ---- each rule alone. Nobody hurts the car meanwhile.
	const auto With = [&](const TCHAR* Name, float Seconds = 1.f) { Book.SetNote(Key(TEXT("Habit.Has."), Name), 1.f); for (const FHabit& H : All()) Turn(H, H.Name == FName(Name)); T = Say.Open(5); Say.Drive(T, Seconds); for (const FHabit& H : All()) Turn(H, false); };
	const auto Hold = [&](bool bStop) { T->Car()->bAutoDrive = true; T->Car()->AutoInput = FBuggyInput(); if (!bStop) T->Car()->AutoInput.Throttle = 1.f; };
	With(TEXT("LeadFoot")); Hold(true); Say.Drive(T, 4.f); const float Slow = Harder(); Hold(false); Say.Drive(T, 6.f);
	Say(Slow < -.2f && Harder() > Slow + .3f, "lead foot: standing is weak and driving is strong");
	With(TEXT("CrabWalk")); Hold(false); Say.Drive(T, 3.f); Say(Faster() < 0.f, "crab walk: straight on is slow");
	With(TEXT("WrongSide")); T->Health = T->MaxHealth; Say.Drive(T, .05f, false); const float Fine = Harder(); T->Health = T->MaxHealth * .3f; Say.Drive(T, .05f, false); Say(Fine < .05f && Harder() > .6f, "the wrong side of the bed: dents make it stronger");
	With(TEXT("Perfectionist")); for (int i = 0; i < 40; ++i) { Say.Drive(T, 1.f); } const float Long = Harder(); T->Health = T->MaxHealth; Say.Drive(T, .1f, false); T->Health *= .9f; Say.Drive(T, .05f, false);
	Say(Long > Harder() && Harder() < .05f, "perfectionist: a hit starts it all over");
	With(TEXT("DeepBreath")); float Least = 9.f, Most = -9.f; for (int i = 0; i < 60; ++i) { Say.Drive(T, .2f); Least = FMath::Min(Least, Faster()); Most = FMath::Max(Most, Faster()); } Say(Least < -.5f && Most > 1.5f, "deep breath: asleep and wild");
	With(TEXT("ShowOff")); T->Meta.Count("Money", 30.f); Say.Drive(T, .05f, false); const float Rich = Harder(); T->Health = T->MaxHealth; Say.Drive(T, .05f, false); T->Health *= .8f; Say.Drive(T, .05f, false); Say(Rich > .25f && Harder() < Rich, "show off: coins help and a hit shakes them out");
	With(TEXT("SharpTeeth")); T->Health = T->MaxHealth * .5f; T->News.Rammed += 5; const float Hungry = T->Health; Say.Drive(T, 1.f / 60.f, false); Say(T->Health > Hungry + T->MaxHealth * .02f, "sharp teeth: ramming repairs");
	With(TEXT("FindersKeepers"), 6.f); { const int32 Boxes = T->Loot()->Boxes.Num(), Rank = T->Rank; T->Xp += 4; Say.Drive(T, .1f); const int32 Stars = T->Xp; T->Loot()->Opened += 1; T->Meta.ChestsWas = T->Loot()->Opened; Say.Drive(T, 4.f); Say(Boxes > 0 && Stars == 0 && T->Rank > Rank, "finders keepers: stars are worth nothing and a chest is a level"); }
	With(TEXT("Misfortune"), 2.f); { std::string Seen; for (int i = 0; i < 300; ++i) { Say.Drive(T, .5f); if (T->Health < T->MaxHealth * .5f) T->Health = T->MaxHealth; } Say(T->News.RoundSeconds > 60.f && !T->IsOver(), "the wheel spins and the trip goes on"); }
	With(TEXT("HotHands"), 1.f); Hold(true); { float Worst = 1.f; T->News.Rammed = 0; for (int i = 0; i < 40; ++i) { Say.Drive(T, 1.f, false); Worst = FMath::Min(Worst, T->Health / T->MaxHealth); T->Health = FMath::Max(T->Health, T->MaxHealth * .6f); } Say(!T->IsOver(), "a hot potato never ends a trip"); }
	With(TEXT("LightPacker")); Say(T->Arms()->Load.MoreWeapons == -3, "the light packer has less room"); TripDares::TryNow(*T, {}, {}); Say.Drive(T, .1f); Say(T->Arms()->Load.MoreWeapons == -3, "trying nothing in F1 leaves it as it is");
	With(TEXT("NoGuns")); Say(T->Arms()->Load.Weapons.IsEmpty(), "look no hands: no weapons");
	With(TEXT("InAHurry"), 2.f); for (int i = 0; i < 70 && !T->BossId; ++i) { Say.Drive(T, 1.f); T->Health = T->MaxHealth; } Say(T->BossId != 0 && T->News.RoundSeconds < 75.f, "in a hurry: the first boss is there within 75 seconds");
	With(TEXT("None")); TripDares::TryNow(*T, Crab.Rules, Crab.Stats); Say.Drive(T, 1.f); Say(Faster() < 0.f, "F1 tries one in the middle of a trip"); TripDares::TryNow(*T, {}, {}); Say.Drive(T, .1f); Say(Faster() == 0.f, "and stops it");

	// ---- away and back
	With(TEXT("CrabWalk")); { FJsonObject Kept; TripExtras::Keep(Kept); TripExtras::Start(*T); Say(TripDares::Habits().IsEmpty(), "the next trip has none"); TripExtras::Resume(*T, Kept); Say(TripDares::Habits() == TEXT("CrabWalk") && TripDares::RuleNow("Sidewinder"), "a trip that goes on has the habit it began with"); }

	// ---- a wrong turn
	Book.Forget(); Book.Totals.FindOrAdd("Route@Cruise@Medium") = 1.f; Book.Pick("Level", "Easy");
	Say(NameOf(Show) == "Wrong@Cruise@Medium", "nobody takes a wrong turn on easy");
	{ const int32 i = Page->Tiles(1).IndexOfByPredicate([](const FTripTile& X) { return X.Name == "ShowOff"; }); const FTripTile Tile = Page->Tiles(1)[i]; Say(Tile.bOpen && Str(Page->Verb(Tile)) == "Take the wrong turn", "its button"); }
	TripDares::Want(NameOf(Show)); T = Say.Open(5); Say.Drive(T, 1.f);
	Say(T->Journey.Route.Name == "Cruise" && T->Journey.Level.Name == "Medium" && TripDares::RuleNow("Purse") && T->Meta.Sum("DamageTaken") > .1f, "it's the route with a rule of its own");
	const int32 Before = Book.Money(); T->bWonTrip = true; T->BossCount = 6; T->SaveTrip();
	Say(IsTurnWon(Show) && Has(Show) && Book.Total("WrongTurns") == 1.f && Book.Money() >= Before + 800, "winning it brings the habit and money");
	Say(IsDone(T->Setup.Car, 2) && IsDone(T->Setup.Car, 3) && !IsDone(T->Setup.Car, 4), "and two lines of the car's list");
	TripDares::Want(NAME_None);

	// ---- a bucket list
	Book.Pick("Level", "Medium");
	const FName Car = Book.Car(); const TArray<FDeed> List = DeedsOf(Car);
	T = Say.Open(5); Say.Drive(T, .5f); T->Meta.Best(List[0].Count, List[0].Amount); Say.Drive(T, .6f); Say(IsDone(Car, 0) && DoneOf(Car) == 3, "a deed counts while driving");
	Say(Nearest(Far) && Far.Name == "BucketList" && Far.Now == 3.f, "the garage points to the list now");
	T->Meta.Best(List[1].Count, List[1].Amount); Say.Drive(T, .6f);
	Turn(Show, true); Book.Pick("Level", "Hard"); T = Say.Open(5); Say.Drive(T, .5f); T->bWonTrip = true; T->SaveTrip();
	Say(DoneOf(Car) == Deeds && Book.Total("BucketLists") == 1.f && Book.Total("HabitWins") == 1.f, "all five");
	Turn(Show, false); { const FTripTile* Mine = nullptr; const TArray<FTripTile> Tiles = Page->Tiles(2); for (const FTripTile& X : Tiles) if (X.Name == Car) Mine = &X; Say(Mine && Page->Take(*T, *Mine) && IsVersionOn(Car), "the other version can be driven"); }
	T = Say.Open(5); Say.Drive(T, .5f); Say(T->Meta.Sum("FireRate") > .25f && T->Meta.Sum("MaxHealth") < -.2f, "and it's different");
	TripDares::Want("Barefoot"); T = Say.Open(5); Say.Drive(T, .5f); Say(TripDares::Habits().IsEmpty(), "barefoot has none of it"); TripDares::Want(NAME_None);

	// ---- terrible ideas, and what is second nature
	for (const FIdea& I : Ideas()) if (!Find(I.One) || !Find(I.Two) || I.One == I.Two) Say(false, Str(I.Title) + " has two bad habits");
	Book.Forget(); for (const FHabit& H : All()) if (!H.Route.IsNone() && TurnsWon() < 4) Book.SetNote(Key(TEXT("Habit.Has."), H.Name), 1.f);
	Book.SetNote("Habit.Has.Featherweight", 1.f); const FHabit& Lead = *Find("LeadFoot");
	Say(Ideas().Num() == 14 && Page->Tiles(3).Num() == 14 && Places() == 2, "14 terrible ideas");
	{ const FTripTile Plane = Page->Tiles(3)[0]; Say(Plane.bOpen && Page->Take(*T, Plane) && IsOn(Light) && IsOn(Lead) && Taken() == 2, "one button switches both on"); }
	Say(Page->Verb(Page->Tiles(3)[0]).IsEmpty() && !Turn(Crab, true), "and then there's no place left");
	Book.Pick("Level", "Medium"); T = Say.Open(5); Say.Drive(T, .5f); Say(T->Meta.Sum("Money") >= 2 * Pays - .001f, "each habit pays"); T->bWonTrip = true; T->SaveTrip();
	Say(IsHad(Ideas()[0]) && Taken() == 1 && Book.Total("Ideas") == 1.f && Turn(Crab, true) && HowManyOn() == 3, "after a win they share one place");
	Book.SetNote("Detour.RedDust", float(NatureStep)); Say(IsNature(Lead) && Taken() == 2 && !IsNature(Light), "a habit that is second nature takes none");

	Book.Forget(); Book.Read(Was); TripDares::Want(NAME_None);
});
