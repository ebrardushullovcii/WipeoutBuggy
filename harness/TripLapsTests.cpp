// Endless laps: 5-minute laps with names and lasting twists, paired bosses from lap 2, lap-only great prizes, own records board, album trophies, features, and TripSave persistence. play tripmore <repo> laps
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "LootField.h"
#include "SafeFile.h"
#include "TripAlbum.h"
#include "TripLaps.h"
#include "TripSave.h"
#include <set>

static FTripMore Laps("laps", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	Book.Forget();
	FTripSave::Forget();
	TripLaps::bEnabled = true;
	TripLaps::LapMinutes = 5.f;
	TripLaps::LapBite = 1.f;
	TripLaps::bShowBoard = true;

	// 1. Table integrity and lap-only prize exclusivity.
	const auto& AllL = TripLaps::AllLaps();
	const auto& AllP = TripLaps::AllPrizes();
	bool bLapsWhole = AllL.Num() == 10;
	for (int32 i = 0; i < AllL.Num(); ++i)
		bLapsWhole &= AllL[i].Number == i + 1 && !AllL[i].Title.IsEmpty() && !AllL[i].Trophy.IsEmpty() && !AllL[i].Icon.IsEmpty() && !AllL[i].Twist.IsNone() && !AllL[i].What.IsEmpty();
	bool bPrizesOnly = AllP.Num() == 12;
	for (const TripLaps::FPrizeInfo& P : AllP)
		bPrizesOnly &= !P.Title.IsEmpty() && !P.Icon.IsEmpty() && !P.What.IsEmpty() && TripCards::Find(P.Name) == nullptr;
	Say(bLapsWhole, "data/trip_laps.csv has 10 complete laps with names, twists, icons and trophies");
	Say(bPrizesOnly, "data/trip_laps.csv has 12 lap-only great prizes that do not exist in trip_cards.csv");

	// 2. Pre-win isolation: nothing runs or writes save state before the trip is won.
	ARoadTrip* T = Say.Open(11);
	if (!T) { Say(false, "a trip opens"); return; }
	Say.Drive(T, 3.f);
	FJsonObject PreSave;
	TheTripLaps().Keep(PreSave);
	Say(TripLaps::LapNow() == 0 && TripLaps::CompletedNow() == 0 && !TripLaps::OwesPrize() && TripLaps::ActiveTwists().IsEmpty() && PreSave.Values.IsEmpty(),
		"before the win, endless laps stay quiet and leave normal saves untouched");

	// 3. Entering endless starts Lap 1, queues a lap-only prize choice, and records own best.
	T->Meta.Decide = nullptr;
	T->bWonTrip = true;
	T->bAtFinish = false;
	for (int32 i = 0; i < 120 && !T->IsPicking(); ++i) { T->HealCar(T->CarMax()); Say.World->Step(1.f / 60.f); }
	const TArray<FTripCard> Offer1 = T->Meta.Cards(*T);
	bool bAllLapCards = Offer1.Num() == 3 && T->Meta.About() == ETripPick::Lap;
	for (const FTripCard& C : Offer1) bAllLapCards &= C.Kind == ETripCard::Lap && TripLaps::FindPrize(C.Name) != nullptr;
	Say(TripLaps::LapNow() == 1 && TripLaps::ActiveTwists().Contains(FName("HotTail")),
		"winning and driving on starts Lap 1 (Overtime) with its lasting twist");
	Say(bAllLapCards, "Lap 1 deals 3 exclusive lap-only great prizes to choose from");
	Say(TripLaps::BestOverall() >= 1 && TripLaps::BestForCar(T->Setup.Car) >= 1 && TripLaps::BestForRoute(T->Journey.Route.Name) >= 1,
		"entering a lap updates own records for overall, car and route");

	const FName FirstPrize = Offer1.Num() ? Offer1[0].Name : NAME_None;
	T->Choose(0);
	Say(!T->IsPicking() && TripLaps::TakenPrizes().Contains(FirstPrize) && T->Meta.Counts().FindRef("LapPrizes") == 1.f,
		"choosing a lap prize applies it and counts for challenges");

	// 4. Five minutes later -> completes Lap 1 (awards trophy), starts Lap 2 with paired bosses.
	T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; };
	T->News.ExactSeconds += 300.5;
	T->News.RoundSeconds = float(T->News.ExactSeconds);
	Say.Drive(T, .5f);
	Say(TripLaps::LapNow() == 2 && TripLaps::CompletedNow() == 1 && TripLaps::ActiveTwists().Contains(FName("HotTail")) && TripLaps::ActiveTwists().Contains(FName("TwinBoss")),
		"after 5 minutes Lap 1 finishes, Lap 2 begins, and Lap 1's twist lasts alongside Lap 2's");
	Say(T->Meta.Counts().FindRef("LapDone") == 1.f && T->Meta.Counts().FindRef("LapTrophy@Overtime") == 1.f && T->Meta.Counts().FindRef("LapTrophies") == 1.f,
		"finishing Lap 1 awards its trophy and counts LapDone and LapTrophies");

	// Paired bosses from Lap 2 onward.
	T->BeatBoss();
	Say.Drive(T, 2.5f);
	T->SkipToBoss();
	Say.Drive(T, .4f);
	Say(T->Enemies().BossesAlive() >= 2, "from Lap 2 onward bosses arrive in pairs (" + std::to_string(T->Enemies().BossesAlive()) + " alive)");

	// Album shows the won lap trophy and hides un-won ones.
	T->Meta.End(*T);
	FTripTilePage& Album = TripAlbum::Album();
	const int32 LapsFilter = Album.Filters().IndexOfByKey(FString(TEXT("Laps")));
	const TArray<FTripTile> LapTiles = LapsFilter >= 0 ? Album.Tiles(LapsFilter) : TArray<FTripTile>();
	Say(LapsFilter >= 0 && LapTiles.Num() == 10 && !LapTiles[0].bHidden && LapTiles[1].bHidden,
		"album Laps tab shows all 10 trophies, with Lap 1's trophy unlocked and Lap 2's still hidden");

	// 5. Lap 5 ThinRepairs, Lap 7 crowd cap, and jumping through all 10 laps cleanly.
	TripLaps::JumpToLap(*T, 5);
	Say.Drive(T, 1.f);
	Say(TripLaps::LapNow() == 5 && T->Meta.Sum("Repairs") < -.3f && TripLaps::ActiveTwists().Num() == 5,
		"Lap 5 stacks all 5 lasting twists and cuts repairs by a third");

	TripLaps::JumpToLap(*T, 10);
	bool bSound = true;
	int32 Peak = 0;
	for (int32 i = 0; i < 180; ++i)
	{
		T->HealCar(T->CarMax());
		if (T->IsPicking()) T->Choose(0);
		Say.World->Step(1.f / 60.f);
		Peak = FMath::Max(Peak, T->Crowd()->Alive());
		bSound &= !T->Car()->GetActorLocation().ContainsNaN() && FMath::IsFinite(T->CarHealth());
	}
	Say(bSound && TripLaps::ActiveTwists().Num() == 10 && Peak <= TripSettings::Limit + 200,
		"all 10 laps and twists run without NaN and respect the crowd cap (peak " + std::to_string(Peak) + ")");

	// 6. All 12 lap-only prizes apply cleanly and produce real effects.
	T = Say.Open(12);
	TripLaps::JumpToLap(*T, 1);
	Say.Drive(T, .2f);
	const int32 SparesBefore = T->Meta.Souvenir("SecondSpare");
	const FName FirstGun = T->Arms()->Load.Weapons.Num() ? T->Arms()->Load.Weapons[0].Name : NAME_None;
	const int32 GoldBefore = FirstGun.IsNone() ? 0 : T->Meta.Gold(FirstGun);
	for (const TripLaps::FPrizeInfo& Pr : AllP)
	{
		FTripCard C; C.Name = Pr.Name; C.Kind = ETripCard::Lap;
		TripLaps::Take(*T, C);
	}
	Say.Drive(T, 1.f);
	Say(TripLaps::TakenPrizes().Num() == 12 && T->Meta.Souvenir("SecondSpare") == SparesBefore + 1 && (!FirstGun.IsNone() && T->Meta.Gold(FirstGun) == GoldBefore + 1) && T->Meta.Sum("ExtraCount") >= 2.f,
		"all 12 lap-only prizes apply cleanly (spare tire, free gold upgrade, extra barrels and stats)");

	// 7. Opened lap features (4th shelf, trophy shelf bonus, veto rolls/throws, lap bounty).
	Book.OpenAll();
	T = Say.Open(13);
	T->Meta.Decide = nullptr;
	const float BossDmgWithTrophy = T->Meta.Sum("BossDamage");
	TripLaps::JumpToLap(*T, 1);
	const int32 RollsAfter1 = T->Meta.RollsLeft();
	for (int32 i = 0; i < 120 && !T->IsPicking(); ++i) { T->HealCar(T->CarMax()); Say.World->Step(1.f / 60.f); }
	const int32 DealCountWithFeat = T->Meta.Cards(*T).Num();
	if (T->IsPicking()) T->Choose(0);
	const float MoneyBeforeLap2 = T->Meta.Counts().FindRef("Money");
	TripLaps::JumpToLap(*T, 2);
	Say(DealCountWithFeat == 4 && BossDmgWithTrophy > 0.f && T->Meta.RollsLeft() > RollsAfter1 && T->Meta.Counts().FindRef("Money") >= MoneyBeforeLap2 + 50.f,
		"lap features work: 4 lap prizes offered, trophy shelf boss damage, extra roll per lap, and lap purse");

	// 8. Leave and continue mid-lap (TripSave round-trip).
	T = Say.Open(14);
	Say.Drive(T, 25.f);
	TripLaps::JumpToLap(*T, 3);
	Say.Drive(T, .5f);
	const int32 SavedLap = TripLaps::LapNow();
	const int32 SavedComp = TripLaps::CompletedNow();
	const TArray<FName> SavedTwists = TripLaps::ActiveTwists();
	const TArray<FName> SavedPrizes = TripLaps::TakenPrizes();
	const auto SavePic = [](const ARoadTrip& A)
	{
		TSharedRef<FJsonObject> O = FTripSave::Picture(A);
		for (const TCHAR* Not : { TEXT("special"), TEXT("chests"), TEXT("goldChests") }) O->RemoveField(Not);
		return FSafeFile::MakeText(O);
	};
	const bool bKept = FTripSave::Keep(*T);
	const FString PicBefore = SavePic(*T);
	TheTripLaps().Leave();
	Say(TripLaps::LapNow() == 0 && TripLaps::ActiveTwists().IsEmpty(), "Leave clears all endless lap state for normal rounds");

	FTripSave::GoOnNext();
	ARoadTrip* R = Say.Open(15);
	const FString PicAfter = R ? SavePic(*R) : FString();
	Say(bKept && R && TripLaps::LapNow() == SavedLap && TripLaps::CompletedNow() == SavedComp && TripLaps::ActiveTwists() == SavedTwists && TripLaps::TakenPrizes() == SavedPrizes,
		"leaving and continuing mid-lap restores lap number, completed laps, lasting twists and lap prizes");
	Say(PicBefore == PicAfter, "TripSave picture before and after mid-lap resume matches cleanly");

	TheTripLaps().Leave();
	FTripSave::Forget();
	Book.Forget();
});
