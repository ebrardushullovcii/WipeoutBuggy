// Detours: whoever wins a route on hard can go on there. Ten steps, each with one more rule on top of all the ones before, as in data/trip_detours.csv.
// A step is an ordinary trip with what was picked in the garage. TripDares.cpp plays its rules.
#include "TripDetours.h"
#include "Dom/JsonObject.h"
#include "GameModes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	struct FDetourStep { FString Title, What; TArray<FTripRule> Rules, Stats; float Pay = 0.f; };

	const TArray<FDetourStep>& AllSteps()
	{
		static TArray<FDetourStep> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_detours.csv"), [](const FDataRow& R) { Out.Add({ R.Text("DisplayName"), R.Text("What"), TripRules::In(R.Text("Rules")), TripRules::In(R.Text("Stats")), R.Num("Pay") }); });
		return Out;
	}

	FName DetourKey(FName Route) { return FName(*(TEXT("Detour.") + Route.ToString())); }

	bool SplitDetour(FName Name, FName& Route, int32& Step)
	{
		FString Kind, Rest, Which, Number;
		if (!Name.ToString().Split(TEXT("@"), &Kind, &Rest) || Kind != TEXT("Detour") || !Rest.Split(TEXT("@"), &Which, &Number)) return false;
		Route = FName(*Which); Step = FCString::Atoi(*Number);
		return true;
	}

	int32 AllDone() { int32 N = 0; for (const FTripRoute& R : TripRoutes::All()) N += TripDetours::Done(R.Name); return N; }
	int32 TestRoute = 0, TestStep = 1;
}

int32 TripDetours::Steps() { return AllSteps().Num(); }
int32 TripDetours::Done(FName Route) { return FMath::Clamp(FMath::RoundToInt(FTripBook::Get().Note(DetourKey(Route))), 0, Steps()); }
bool TripDetours::IsOpen(FName Route) { const FTripBook& Book = FTripBook::Get(); return !TripSettings::bChallenges || Done(Route) > 0 || Book.Total(FName(*FString::Printf(TEXT("Route@%s@Hard"), *Route.ToString()))) > 0.f || Book.Total(FName(*FString::Printf(TEXT("Route@%s@Wipeout"), *Route.ToString()))) > 0.f; }
FName TripDetours::NameOf(FName Route, int32 Step) { return FName(*FString::Printf(TEXT("Detour@%s@%d"), *Route.ToString(), Step)); }
FName TripDetours::Next(FName Route) { return NameOf(Route, FMath::Min(Done(Route) + 1, Steps())); }

FName TripDetours::After(FName Name)
{
	FName Route; int32 Step = 0;
	if (!SplitDetour(Name, Route, Step)) return Name;
	return Step == Done(Route) ? Next(Route) : Name;
}

bool TripDetours::Make(FName Name, FTripDare& Out)
{
	FName Route; int32 Step = 0;
	if (!SplitDetour(Name, Route, Step) || Step < 1 || Step > Steps() || !TripRoutes::All().ContainsByPredicate([Route](const FTripRoute& R) { return R.Name == Route; })) return false;
	Out.bWhole = true; Out.Route = Route; Out.Level = "Hard";
	Out.Title = FString::Printf(TEXT("Detour %d of %d"), Step, Steps());
	Out.What = AllSteps()[Step - 1].What;
	for (int32 i = 0; i < Step; ++i) { Out.Rules.Append(AllSteps()[i].Rules); Out.Stats.Append(AllSteps()[i].Stats); }
	return true;
}

TArray<FTripTile> TripDetours::Tiles()
{
	TArray<FTripTile> Out;
	for (const FTripRoute& R : TripRoutes::All())
	{
		FTripTile T; T.Name = NameOf(R.Name, FMath::Min(Done(R.Name) + 1, Steps())); T.Title = R.Title; T.Icon = TEXT("trip-") + R.Start.ToString().ToLower();
		T.Level = Done(R.Name); T.Most = Steps();
		T.bPicked = T.Level >= T.Most;
		if (!IsOpen(R.Name)) { T.bOpen = false; T.How = TEXT("Win ") + R.Title.Left(1).ToLower() + R.Title.RightChop(1) + TEXT(" on hard"); T.What = TEXT("Ten steps, each with one more rule on top. Take any car you like"); Out.Add(T); continue; }
		if (T.bPicked) T.What = TEXT("All ten steps done. There is nothing harder here. You can drive the last one again");
		else
		{
			const FDetourStep& S = AllSteps()[T.Level];
			T.What = FString::Printf(TEXT("Step %d: "), T.Level + 1) + S.Title + TEXT("\n") + S.What + FString::Printf(TEXT("\n%d gas money for the first win"), FMath::RoundToInt(S.Pay));
			if (T.Level > 0) { T.What += TEXT("\nStill there: "); for (int32 i = 0; i < T.Level; ++i) T.What += (i ? TEXT(", ") : TEXT("")) + AllSteps()[i].Title.ToLower(); }
		}
		Out.Add(T);
	}
	return Out;
}

FString TripDetours::Line() { return FString::Printf(TEXT("%d of %d steps done"), AllDone(), Steps() * TripRoutes::All().Num()); }

/** What detours have opened for every trip. None of it on a dare or a trip of the day. */
struct FTripDetours : FTripExtra
{
	virtual FName Name() const override { return "Detours"; }

	int32 LevelsLeft = 0, LandsWas = 1;
	bool bGolden = false, bWind = false;

	static bool Has(const TCHAR* Feature) { return TripSettings::bChallenges && FTripBook::Get().IsOpen("Feature", FName(Feature)); }

	virtual void Start(ARoadTrip& Trip) override
	{
		*this = FTripDetours();
		if (!TripDares::IsOrdinary()) return;
		if (Has(TEXT("Veteran"))) LevelsLeft = 3;
		bGolden = Has(TEXT("GoldenStart")); bWind = Has(TEXT("TailWind"));
		if (Has(TEXT("OldHand")) && !TripDares::HasRule("NoRolls")) { ++Trip.Meta.Rolls; ++Trip.Meta.Throws; }
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		const float Time = Trip.News.RoundSeconds;
		if (LevelsLeft > 0 && Time > .5f && Trip.Xp < Trip.Need()) { --LevelsLeft; Trip.Xp = Trip.Need(); }
		if (bGolden && Time > 2.f)
		{
			bGolden = false;
			const FVector2f At = Trip.Ahead(45.f, 6.f);
			Trip.Chests->DropGold(FVector(At.X, At.Y, Trip.FloorAt(At)));
			Trip.Say(TEXT("A golden start   /   It's right ahead")); Trip.Noise2D("TripMail");
		}
		if (const int32 Lands = Trip.Journey.Lands.Num(); Lands > LandsWas)
		{
			LandsWas = Lands;
			if (bWind) { Trip.HealCar(Trip.MaxHealth * .3f); Trip.Say(TEXT("Tail wind   /   Repairs +30%")); Trip.Noise2D("TripLane"); }
		}
	}

	static void Won(ARoadTrip& Trip, const FTripDare& D)
	{
		FName Route; int32 Step = 0;
		if (!SplitDetour(D.Name, Route, Step) || Step != TripDetours::Done(Route) + 1) return;
		FTripBook::Get().SetNote(DetourKey(Route), float(Step));
		Trip.Meta.Count("Detours", 1.f);
		Trip.Meta.Best("DetourTop", float(Step));
		Trip.Meta.Count("Money", AllSteps()[Step - 1].Pay);
	}

	virtual void Leave() override { *this = FTripDetours(); }

	virtual void Keep(FJsonObject& Out) const override
	{
		Out.SetNumberField(TEXT("levels"), LevelsLeft); Out.SetNumberField(TEXT("lands"), LandsWas); Out.SetBoolField(TEXT("golden"), bGolden);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		double V = 0.;
		LevelsLeft = From.TryGetNumberField(TEXT("levels"), V) ? int32(V) : 0;
		LandsWas = From.TryGetNumberField(TEXT("lands"), V) ? int32(V) : Trip.Journey.Lands.Num();
		bGolden = false; From.TryGetBoolField(TEXT("golden"), bGolden);
		bWind = TripDares::IsOrdinary() && Has(TEXT("TailWind"));
	}
};

void TripDetours::Won(ARoadTrip& Trip, const FTripDare& D) { FTripDetours::Won(Trip, D); }

FTripExtra& TheTripDetours() { static FTripDetours Only; return Only; }

namespace
{
	FTunePageMaker DetoursPage(TEXT("Road Trip detours"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Choice(TEXT("Which route"), NAME_None, [] { TArray<FString> All; for (const FTripRoute& R : TripRoutes::All()) All.Add(R.Title); return All; }, [] { return TestRoute; }, [](int32 I) { TestRoute = I; }).Starts(0);
		P.Choice(TEXT("Start this step (Enter)"), NAME_None, [] { TArray<FString> All; int32 N = 0; for (const FDetourStep& S : AllSteps()) All.Add(FString::Printf(TEXT("%d: "), ++N) + S.Title + TEXT(" / ") + S.What); return All; }, [] { return TestStep - 1; }, [](int32 I) { TestStep = I + 1; })
			.OnEnter([Me] { if (!ARoadTrip::In(Me->World()) || !TripRoutes::All().IsValidIndex(TestRoute)) return; TripDares::Want(TripDetours::NameOf(TripRoutes::All()[TestRoute].Name, TestStep)); if (Me->IsOpen()) Me->Key(EKeys::F1); ARoadTrip::StartTrip(Me->World()); }).When(OnTrip);
		P.Number(TEXT("Steps done on that route"), TEXT("steps"), NAME_None, 1, 0, 10, 0, [] { return TripRoutes::All().IsValidIndex(TestRoute) ? float(TripDetours::Done(TripRoutes::All()[TestRoute].Name)) : 0.f; }, [](double V) { if (TripRoutes::All().IsValidIndex(TestRoute)) FTripBook::Get().SetNote(DetourKey(TripRoutes::All()[TestRoute].Name), float(V)); }).Starts(0);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
