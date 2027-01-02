#include "Arsenal.h"
#include "BuggyPawn.h"
#include "GameModes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TripTips.h"
#include "TunePanel.h"

namespace
{
	using namespace TripSettings;
	int32 Picks[4] = {}, PickSet = 0, PickGoal = 0, PickWare = 0;
	bool OnTrip(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowTrip(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnTrip(World); }

	TArray<const FTripPart*> Of(ETripCard Kind)
	{
		TArray<const FTripPart*> Out;
		for (const FTripPart& P : TripCards::All()) if (P.Kind == Kind) Out.Add(&P);
		return Out;
	}

	ARoadTrip* TripOf(UTunePanel* Me) { return ARoadTrip::In(Me->World()); }

	void FillUpgradeCards(FTunePage& P, UTunePanel* Me)
	{
		const auto Trip = [Me] { return TripOf(Me); };
		// Left and right go through the list, and Enter puts one more on the car.
		const auto Give = [&](const TCHAR* Line, ETripCard Kind, int32 Slot)
		{
			P.Choice(Line, NAME_None, [Kind, Trip]
			{
				TArray<FString> Out;
				for (const FTripPart* X : Of(Kind))
				{
					ARoadTrip* T = Trip();
					const FTripMeta* M = T ? &T->Upgrades() : nullptr;
					const int32 Has = !M ? 0 : Kind == ETripCard::Stunt ? M->Stunt(X->Name) : Kind == ETripCard::Souvenir ? M->Souvenir(X->Name) : Kind == ETripCard::Rule ? int32(M->Rule(X->Name)) : TripCards::Count(M->TuneUps, X->Name);
					Out.Add(X->Title + (Has ? FString::Printf(TEXT(" (has %d)"), Has) : FString()));
				}
				return Out;
			}, [Slot] { return Picks[Slot]; }, [Slot](int32 I) { Picks[Slot] = I; })
				.OnEnter([Kind, Slot, Trip] { const auto All = Of(Kind); if (ARoadTrip* T = Trip(); T && All.IsValidIndex(Picks[Slot])) T->Upgrades().Give(*T, All[Picks[Slot]]->Name); })
				.When(OnTrip);
		};
		Give(TEXT("Give a stunt or its next level (Enter)"), ETripCard::Stunt, 0);
		Give(TEXT("Give a souvenir (Enter)"), ETripCard::Souvenir, 1);
		Give(TEXT("Give a rule (Enter)"), ETripCard::Rule, 2);
		Give(TEXT("Give a small tune-up (Enter)"), ETripCard::TuneUp, 3);
		P.Action(TEXT("Take all of these off the car"), [Trip] { if (ARoadTrip* T = Trip()) T->Upgrades().Strip(*T); }).When(OnTrip);
		P.Action(TEXT("Pick a new rule, as after a boss"), [Trip] { if (ARoadTrip* T = Trip(); T && !T->Loot()->IsPicking()) T->OfferRule(); }).When(OnTrip);
		P.Switch(TEXT("Sets: cards that belong together wake up more"), "TripSets", [] { return bSets; }, [](bool b) { bSets = b; }).Starts(1).EveryCar();
		P.Choice(TEXT("One more of this set, just to try it (Enter)"), NAME_None, [Trip]
		{
			TArray<FString> Out;
			for (const FTripSet& S : FTripSets::All()) { ARoadTrip* T = Trip(); Out.Add(S.Title + FString::Printf(TEXT(" (%d)"), T ? T->Upgrades().Sets.Has(S.Name) : 0)); }
			return Out;
		}, [] { return PickSet; }, [](int32 I) { PickSet = I; }).OnEnter([] { const auto& All = FTripSets::All(); if (All.IsValidIndex(PickSet)) ++FTripSets::Extra.FindOrAdd(All[PickSet].Name); }).When(OnTrip);
		P.Action(TEXT("Only what the car really has counts again"), [] { FTripSets::Extra.Reset(); }).When(OnTrip);
		P.Number(TEXT("How often a card fits the biggest set"), TEXT("x"), "TripSetShare", .05, 0, 1, 2, [] { return SetShare; }, [](double V) { SetShare = float(V); }).Starts(.35).EveryCar();
		P.Switch(TEXT("The driver's special"), "TripSpecials", [] { return bSpecials; }, [](bool b) { bSpecials = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("The special fires by itself"), "TripSpecialAuto", [] { return bSpecialAuto; }, [](bool b) { bSpecialAuto = b; }).Starts(0).EveryCar();
		P.Number(TEXT("How fast the special charges"), TEXT("x"), "TripSpecialRate", .5, 0, 50, 1, [] { return SpecialRate; }, [](double V) { SpecialRate = float(V); }).Starts(1).EveryCar();
		P.Choice(TEXT("Whose special it is, from now on"), NAME_None, []
		{
			TArray<FString> Out;
			TripTables::Read(TEXT("trip_specials.csv"), [&Out](const FDataRow& R) { Out.Add(R.Text("DisplayName")); });
			return Out;
		}, [Trip] { int32 N = 0, At = 0; ARoadTrip* T = Trip(); TripTables::Read(TEXT("trip_specials.csv"), [&](const FDataRow& R) { if (T && FName(*R.Cells[0]) == T->Upgrades().Special.Who) At = N; ++N; }); return At; },
			[Trip](int32 I) { int32 N = 0; TripTables::Read(TEXT("trip_specials.csv"), [&](const FDataRow& R) { if (ARoadTrip* T = Trip(); T && N++ == I) { T->Upgrades().Special.Start(FName(*R.Cells[0])); T->Upgrades().Special.Charge = 1.f; } }); }).When(OnTrip);
		P.Switch(TEXT("Weapons go on in gold after their last level"), "TripGold", [] { return bGold; }, [](bool b) { bGold = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How often a card is gold"), TEXT("x"), "TripGoldShare", .05, 0, 1, 2, [] { return GoldShare; }, [](double V) { GoldShare = float(V); }).Starts(.4).EveryCar();
		P.Number(TEXT("What a gold card is worth"), TEXT("x"), "TripGoldWorth", .1, 0, 10, 1, [] { return GoldWorth; }, [](double V) { GoldWorth = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("One gold level for every weapon"), [Trip] { if (ARoadTrip* T = Trip()) for (const FCarried& C : TArray<FCarried>(T->Arms()->Load.Weapons)) T->Upgrades().GiveGold(*T, C.Name); }).When(OnTrip);
	}

	void FillUpgradeFeel(FTunePage& P)
	{
		P.Number(TEXT("Shots that go for the boss first"), TEXT("x"), "TripBossFirst", .1, 0, 1, 1, [] { return BossFirst; }, [](double V) { BossFirst = float(V); }).Starts(.5).EveryCar();
		P.Number(TEXT("Weapons find a boss in front within"), TEXT("m"), "TripBossSight", 4, 0, 120, 0, [] { return BossSight; }, [](double V) { BossSight = float(V); }).Starts(48).EveryCar();
		P.Switch(TEXT("Weapons are balanced for a trip"), "TripWeaponTable", [] { return bWeaponTable; }, [](bool b) { bWeaponTable = b; }).Starts(1).EveryCar();
		P.Number(TEXT("A drift calls the tornado after"), TEXT("s"), "TripDriftFor", .1, .3, 3, 1, [] { return DriftFor; }, [](double V) { DriftFor = float(V); }).Starts(.9).EveryCar();
		P.Number(TEXT("Help for a small first weapon"), TEXT("x"), "TripFirstHelp", .25, 0, 4, 2, [] { return FirstHelp; }, [](double V) { FirstHelp = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Light under the car"), TEXT("x"), "TripCarLight", .1, 0, 3, 1, [] { return CarLight; }, [](double V) { CarLight = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Arrow over the car in a thick crowd"), TEXT("x"), "TripCarMark", .25, 0, 2, 2, [] { return CarMark; }, [](double V) { CarMark = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("A crowd turns its noise down"), TEXT("%"), "TripCrowdEase", 10, 0, 100, 0, [] { return CrowdEase * 100.0; }, [](double V) { CrowdEase = float(V / 100.0); }).Starts(100).EveryCar();
		P.Number(TEXT("Effects stay calm around the car for"), TEXT("m"), "TripCalmNear", 1, 0, 30, 0, [] { return CalmNear; }, [](double V) { CalmNear = float(V); }).Starts(6).EveryCar();
		P.Number(TEXT("What is left of them right beside it"), TEXT("x"), "TripCalmLeft", .1, 0, 1, 1, [] { return CalmLeft; }, [](double V) { CalmLeft = float(V); }).Starts(.4).EveryCar();
		P.Number(TEXT("Most of the picture one thing near the camera may fill"), TEXT("%"), "TripOneThing", .5, 0, 30, 1, [] { return OneThing; }, [](double V) { OneThing = float(V); }).Starts(2.5).EveryCar();
		P.Number(TEXT("How hard the car rams"), TEXT("x"), "TripRamPower", .25, 0, 20, 2,
			[] { return RamPower; }, [](double V) { RamPower = float(V); }).Starts(2.5).EveryCar();
		P.Number(TEXT("Dents from ramming"), TEXT("x"), "TripRamDents", .05, 0, 3, 2,
			[] { return RamDents; }, [](double V) { RamDents = float(V); }).Starts(.35).EveryCar();
		P.Number(TEXT("How much hits with the car shake"), TEXT("x"), "TripRamShows", .25, 0, 4, 2,
			[] { return RamShows; }, [](double V) { RamShows = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("What a streak of hits pays"), TEXT("x"), "TripStreaks", .25, 0, 5, 2,
			[] { return Streaks; }, [](double V) { Streaks = float(V); }).Starts(1).EveryCar();
		P.Switch(TEXT("Stars ring higher in a row"), "TripStarScale", [] { return bStarScale; }, [](bool b) { bStarScale = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Nothing hurts after the cards for"), TEXT("s"), "TripBreather", .1, 0, 5, 1,
			[] { return Breather; }, [](double V) { Breather = float(V); }).Starts(.8).EveryCar();
		P.Number(TEXT("How hard stunts hit"), TEXT("x"), "TripStuntPower", .1, 0, 10, 1,
			[] { return StuntPower; }, [](double V) { StuntPower = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How often a stunt is on the cards"), TEXT("x"), "TripStuntShare", .25, 0, 3, 2,
			[] { return StuntShare; }, [](double V) { StuntShare = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("New cards per trip, from the next trip on"), TEXT(""), "TripRolls", 1, 0, 50, 0,
			[] { return Rolls; }, [](double V) { Rolls = int32(V); }).Starts(2).EveryCar();
		P.Number(TEXT("Cards to throw out per trip, from the next trip on"), TEXT(""), "TripThrows", 1, 0, 50, 0,
			[] { return Throws; }, [](double V) { Throws = int32(V); }).Starts(2).EveryCar();
		P.Number(TEXT("Prizes in a chest at least"), TEXT(""), "TripPrizes", 1, 1, 5, 0,
			[] { return Prizes; }, [](double V) { Prizes = int32(V); }).Starts(1).EveryCar();
		P.Switch(TEXT("Clock and level always on the screen"), "TripClock",
			[] { return bClock; }, [](bool b) { bClock = b; }).Starts(1).EveryCar();
	}

	void FillUpgradeGarage(FTunePage& P, UTunePanel* Me)
	{
		const auto Trip = [Me] { return TripOf(Me); };
		P.Switch(TEXT("Tips for somebody new: the star, the trick, each stunt"), "TripTips",
			[] { return FTripTips::bOn; }, [](bool b) { FTripTips::bOn = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Show the next tip for 8 seconds"), [Me] { FTripTips::ShowNext(); Me->Say(TEXT("It's at the bottom of the screen")); }).When(OnTrip);
		P.Action(TEXT("Forget all tips, so they come again"), [] { FTripTips::ForgetAll(); }, [] { return FString::Printf(TEXT("%d of %d known"), FTripTips::Known(), FTripTips::Count()); }).Live();
		P.Action(TEXT("Open the garage: car, driver, first weapon, challenges"), [Trip, Me] { if (ARoadTrip* T = Trip()) { if (Me->IsOpen()) Me->Key(EKeys::F1); T->Screens().Open(*T); } }, []
		{
			const FTripBook& Book = FTripBook::Get();
			for (const FTripChoice& C : Book.Cars()) if (C.bPicked) return C.Title;
			return Book.Car().ToString();
		}).Live().When(OnTrip);
		P.Switch(TEXT("Challenges open new cars, drivers and cards. Off: all are open"), "TripChallenges",
			[] { return bChallenges; }, [](bool b) { bChallenges = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Meet every challenge"), [] { FTripBook::Get().OpenAll(); }, []
		{
			int32 N = 0;
			const TArray<FTripGoal> All = FTripBook::Get().Goals();
			for (const FTripGoal& G : All) N += G.bDone;
			return FString::Printf(TEXT("%d of %d"), N, All.Num());
		}).Live();
		P.Action(TEXT("Meet the next challenge now. The end of the trip shows what it opens"), [] { FTripBook::Get().MeetNext(); }, [] { const TArray<FTripGoal> Next = FTripBook::Get().Next(1); return Next.Num() ? Next[0].Title : FString(TEXT("All done")); }).Live();
		P.Choice(TEXT("Meet this one, the closest first (Enter)"), NAME_None, []
		{
			TArray<FString> Out;
			for (const FTripGoal& G : FTripBook::Get().Goals()) if (!G.bDone) Out.Add(G.Title + TEXT(" / ") + G.Opens);
			return Out;
		}, [] { return PickGoal; }, [](int32 I) { PickGoal = I; })
			.OnEnter([] { TArray<FTripGoal> All = FTripBook::Get().Goals(); All.RemoveAll([](const FTripGoal& G) { return G.bDone; }); if (All.IsValidIndex(PickGoal)) FTripBook::Get().Meet(All[PickGoal].Name); });
		P.Action(TEXT("All cards that stay at home come along again"), [] { FTripBook::Get().AllAlong(); }, [] { return FString::Printf(TEXT("%d at home"), FTripBook::Get().AtHome()); }).Live();
	}

	void FillUpgradeShop(FTunePage& P, UTunePanel* Me)
	{
		const auto Trip = [Me] { return TripOf(Me); };
		P.Switch(TEXT("What was bought in the shop counts, from the next trip on"), "TripShop", [] { return bShop; }, [](bool b) { bShop = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Shop prices"), TEXT("x"), "TripPrices", .1, .1, 10, 1,
			[] { return Prices; }, [](double V) { Prices = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Gas money for each coin"), TEXT("x"), "TripMoney", .25, 0, 20, 2,
			[] { return MoneyRate; }, [](double V) { MoneyRate = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("A ring of coins around the car"), [Trip] { if (ARoadTrip* T = Trip()) T->Upgrades().Money.Burst(*T, T->Car()->GetActorLocation(), 24, 12.f); }).When(OnTrip);
		P.Action(TEXT("1000 gas money for the shop"), [] { FTripBook::Get().Pay(1000); }, [] { return FString::Printf(TEXT("You have %d"), FTripBook::Get().Money()); }).Live();
		P.Choice(TEXT("One more of this from the shop, for nothing (Enter)"), NAME_None, []
		{
			TArray<FString> Out;
			for (const FTripWare& W : FTripBook::Get().Shop()) if (W.Kind != "Car") Out.Add(W.Title + (W.IsEndless() ? FString::Printf(TEXT(" (%d)"), W.Level) : FString::Printf(TEXT(" (%d of %d)"), W.Level, W.Most)));
			return Out;
		}, [] { return PickWare; }, [](int32 I) { PickWare = I; })
			.OnEnter([] { TArray<FTripWare> All = FTripBook::Get().Shop(); All.RemoveAll([](const FTripWare& W) { return W.Kind == "Car"; }); if (All.IsValidIndex(PickWare) && !All[PickWare].IsFull()) FTripBook::Get().Gift(All[PickWare].Key); });
		P.Action(TEXT("Buy every upgrade for nothing"), [] { FTripBook::Get().BuyAll(); });
		P.Action(TEXT("Give all upgrades back"), [Me] { Me->Say(FString::Printf(TEXT("%d gas money back"), FTripBook::Get().Refund())); });
		P.Action(TEXT("Forget all challenges, records and what was bought (Enter twice)"), [Me]
		{
			static double Asked = -10.;
			const double Now = FPlatformTime::Seconds();
			if (Now - Asked < 3.) { FTripBook::Get().Forget(); Me->Say(TEXT("Forgotten")); Asked = -10.; }
			else { Asked = Now; Me->Say(TEXT("Enter again to forget them all")); }
		});
	}

	/** How stunts, souvenirs, rules, challenges and starts can be tried out. */
	FTunePageMaker UpgradePage(TEXT("Survival upgrades"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		FillUpgradeCards(P, &Panel);
		FillUpgradeFeel(P);
		FillUpgradeGarage(P, &Panel);
		FillUpgradeShop(P, &Panel);
	}, ShowTrip);
}
