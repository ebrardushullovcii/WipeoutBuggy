#include "TripBook.h"
#include "TripHabits.h"
#include "Crossing.h"
#include "ModeTrophies.h"
#include "SignKit.h"
#include "Dom/JsonObject.h"
#include "GameData.h"
#include "Loadout.h"
#include "SafeFile.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TripCards.h"
#include "TripDares.h"
#include "TripLaps.h"
#include "TripRoute.h"
#include "TripShop.h"
#include "TripSets.h"
#include "TripSpecial.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TripTrims.h"

struct FTripGoalInfo
{
	FName Name, Count, Kind, Opens, After;
	FString Title, What;
	/** What it opens, in words. Put together once, because the garage asks for hundreds of them in every picture. */
	FString Says;
	float Need = 1.f;
	bool bTotal = false;
	/** Not in the list before the one in After is met. A secret one hides its words. WasOpen: everybody had it before there was a challenge for it. */
	bool bSecret = false, bWasOpen = false;
};

namespace
{
	const TCHAR* const BookName = TEXT("RoadTripBook");
	TArray<FTripGoalInfo> Infos;
	bool bInfos = false;
	FString SaysOf(FName Kind, FName Opens);

	const TArray<FTripGoalInfo>& All()
	{
		if (bInfos) return Infos;
		Infos.Reset();
		for (const TCHAR* File : { TEXT("trip_challenges.csv"), TEXT("trip_goals.csv") }) TripTables::Read(File, [](const FDataRow& R)
		{
			FTripGoalInfo G;
			G.Name = FName(*R.Cells[0]); G.Count = R.Name("Count"); G.Kind = R.Name("OpensKind"); G.Opens = R.Name("Opens");
			G.Title = R.Text("DisplayName"); G.What = R.Text("What");
			G.Need = FMath::Max(R.Num("Amount"), .01f); G.bTotal = R.Text("Scope") == TEXT("Total");
			if (R.Columns->Contains("After")) { G.After = R.Name("After"); if (G.After == "None") G.After = NAME_None; G.bSecret = R.Flag("Secret"); G.bWasOpen = R.Flag("WasOpen"); }
			Infos.Add(G);
		});
		// The same again for every route, car, set and super weapon, so there is always something left to do for somebody who has seen most of it.
		struct FEach { FName Name; FString Title; };
		TMap<FName, TArray<FEach>> Of;
		const auto Titles = [&Of](FName Key, const TCHAR* File) { TripTables::Read(File, [&, Key](const FDataRow& R) { Of.FindOrAdd(Key).Add({ FName(*R.Cells[0]), R.Text("DisplayName") }); }); };
		Titles("Routes", TEXT("trip_routes.csv"));
		Titles("Sets", TEXT("trip_sets.csv"));
		TripTables::Read(TEXT("trip_cars.csv"), [&Of](const FDataRow& R) { const FName N(*R.Cells[0]); if (const FDataRow* Car = FGameData::Get().Table(TEXT("cars")).Find(N)) Of.FindOrAdd("Cars").Add({ N, Car->Text("DisplayName") }); });
		for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows) if (R.Text("Kind") == TEXT("Super") && R.Flag("Ready") && !TripCards::NeedsTowers(FName(*R.Cells[0]))) Of.FindOrAdd("Supers").Add({ FName(*R.Cells[0]), R.Text("DisplayName") });
		TripTables::Read(TEXT("trip_awards.csv"), [&Of](const FDataRow& R)
		{
			if (const TArray<FEach>* Each = Of.Find(R.Name("For"))) for (const FEach& E : *Each)
			{
				const auto Fill = [&E](const FString& S) { return S.Replace(TEXT("{N}"), *E.Name.ToString()).Replace(TEXT("{T}"), *E.Title); };
				FTripGoalInfo G;
				G.Count = FName(*Fill(R.Text("Count"))); G.Name = G.Count; G.Kind = R.Name("OpensKind"); G.Opens = FName(*Fill(R.Text("Opens")));
				G.Title = Fill(R.Text("DisplayName")); G.What = Fill(R.Text("What"));
				G.Need = FMath::Max(R.Num("Amount"), .01f); G.bTotal = R.Text("Scope") == TEXT("Total");
				Infos.Add(G);
			}
		});
		// Every dare has a trophy.
		TripTables::Read(TEXT("trip_dares.csv"), [](const FDataRow& R)
		{
			FTripGoalInfo G;
			G.Name = G.Count = FName(*(TEXT("Dare@") + R.Cells[0])); G.Kind = "Trophy"; G.Opens = FName(*R.Cells[0]);
			G.Title = TEXT("Dare: ") + R.Text("DisplayName"); G.What = R.Text("What");
			if (R.Int("Needs") > 0) G.After = FName(*FString::Printf(TEXT("Dares%d"), R.Int("Needs")));
			Infos.Add(G);
		});
		for (FTripGoalInfo& G : Infos) G.Says = SaysOf(G.Kind, G.Opens);
		// Before the game's own tables are there, a goal only knows the code name of what it opens. Then the next one who asks reads again.
		bInfos = Infos.Num() > 0 && FGameData::Get().TripTable(TEXT("weapons")).Rows.Num() > 0;
		return Infos;
	}

	/** data/trip_features.csv: parts of the garage and of a trip that have to be opened. Its name, or what it's good for. */
	FString TripFeature(FName Name, bool bWhat)
	{
		FString Out = bWhat ? FString() : Name.ToString();
		TripTables::Read(TEXT("trip_features.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Name) Out = R.Text(bWhat ? FName("What") : FName("DisplayName")); });
		return Out;
	}

	FString NameOf(FName Kind, FName Name)
	{
		if (Kind == "Feature") return TripFeature(Name, false);
		if (FString Title, What; Kind == "Trophy" && (TripDares::Trophy(Name, Title, What) || TripLaps::Trophy(Name, Title, What))) return Title;
		if (Kind == "Target") { const FDataRow* R = FGameData::Get().Table(TEXT("enemies")).Find(Name); return R ? R->Text("DisplayName") : Name.ToString(); }
		if (Kind == "Local" || Kind == "Ware")
		{
			FString Out = Name.ToString();
			TripTables::Read(Kind == "Ware" ? TEXT("trip_shop.csv") : TEXT("trip_zones.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Name) Out = R.Text("DisplayName"); });
			return Out;
		}
		if (Kind == "Trim") { const TripTrims::FTrim* T = TripTrims::Find(Name); return T ? T->Title : Name.ToString(); }
		if (Kind == "Habit") { const TripHabits::FHabit* H = TripHabits::Find(Name); return H ? H->Title : Name.ToString(); }
		if (Kind == "Badge") { const FTripSet* Set = FTripSets::Find(Name); return Set ? Set->Title : Name.ToString(); }
		if (Kind == "Car" || Kind == "Driver")
		{
			const FDataRow* R = FGameData::Get().Table(Kind == "Car" ? TEXT("cars") : TEXT("drivers")).Find(Name);
			return R ? R->Text("DisplayName") : Name.ToString();
		}
		if (const FTripPart* P = TripCards::Find(Name)) return P->Title;
		for (const TCHAR* T : { TEXT("weapons"), TEXT("effects") }) if (const FDataRow* R = FGameData::Get().TripTable(T).Find(Name)) return R->Text("DisplayName");
		return Name.ToString();
	}

	const TCHAR* WordFor(FName Kind, FName Name)
	{
		if (Kind == "Car") return TEXT("Car");
		if (Kind == "Driver") return TEXT("Driver");
		if (Kind == "Badge") return TEXT("Badge");
		if (Kind == "Feature") return TEXT("Garage");
		if (Kind == "Trophy") return TEXT("Trophy");
		if (Kind == "Dare") return TEXT("Dare");
		if (Kind == "Look") return TEXT("Look");
		if (Kind == "Trim") return TEXT("Car stuff");
		if (Kind == "Habit") return TEXT("Bad habit");
		if (const FTripPart* P = TripCards::Find(Name)) return TripCards::KindName(P->Kind);
		return FGameData::Get().TripTable(TEXT("weapons")).Find(Name) ? TEXT("Weapon") : TEXT("Effect");
	}

	/** "Weapon: Shark pack", "At level 2: Squirt gun", "300 gas money". */
	FString SaysOf(FName Kind, FName Opens)
	{
		if (Kind == "Money") return Opens.ToString() + TEXT(" gas money");
		const FString Name = NameOf(Kind, Opens);
		if (Kind == "Skill" || Kind == "Skill3") return (Kind == "Skill" ? TEXT("At level 2: ") : TEXT("At level 3: ")) + Name;
		if (Kind == "Target") return FString::Printf(TEXT("%d%% harder: %s"), FMath::RoundToInt(FTripBook::TargetMore * 100.f), *Name);
		if (Kind == "Local") return FString::Printf(TEXT("%d%% more XP and money: %s"), FMath::RoundToInt(FTripBook::LocalMore * 100.f), *Name);
		if (Kind == "Ware") return TEXT("In the shop: ") + Name;
		return FString::Printf(TEXT("%s: %s"), WordFor(Kind, Opens), *Name);
	}

	void Put(const TSharedRef<FJsonObject>& Root, const TCHAR* Field, const TMap<FName, float>& Of)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		for (const TPair<FName, float>& P : Of) O->SetNumberField(P.Key.ToString(), P.Value);
		Root->SetObjectField(Field, O);
	}
	void Take(const TSharedPtr<FJsonObject>& Root, const TCHAR* Field, TMap<FName, float>& Of)
	{
		Of.Reset();
		const TSharedPtr<FJsonObject>* O = nullptr;
		if (Root->TryGetObjectField(Field, O)) for (const auto& P : (*O)->Values) { double V = 0.; if (P.Value.IsValid() && P.Value->TryGetNumber(V)) Of.Add(FName(*FString(P.Key)), float(V)); }
	}
	void Put(const TSharedRef<FJsonObject>& Root, const TCHAR* Field, const TSet<FName>& Of)
	{
		TMap<FName, float> M; for (const FName N : Of) M.Add(N, 1.f);
		Put(Root, Field, M);
	}
	void Take(const TSharedPtr<FJsonObject>& Root, const TCHAR* Field, TSet<FName>& Of)
	{
		TMap<FName, float> M; Take(Root, Field, M);
		Of.Reset(); for (const TPair<FName, float>& P : M) Of.Add(P.Key);
	}

	FString Clock(float Minutes)
	{
		const int32 S = FMath::Max(0, FMath::FloorToInt(Minutes * 60.f));
		return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60);
	}

	/** What an award pays, as it is written and as a number. */
	FString Pays(const FTripGoalInfo& G) { return G.Kind == "Money" ? G.Opens.ToString() : FString(); }

	TSharedRef<FJsonObject> Loaded()
	{
		FSafeFile File(BookName, FSafeFile::IsTest());
		FSafeFile::EFound Found;
		return File.Load(Found);
	}
}

FString FTripBook::TitleOf(FName Kind, FName Name) { return NameOf(Kind, Name); }

FTripBook& FTripBook::Get()
{
	static FTripBook Book;
	return Book;
}

FTripBook::FTripBook() { Read(FSafeFile::MakeText(Loaded())); }

void FTripBook::Reload() { bInfos = false; TripShop::Reload(); TripCards::Reload(); TripRoutes::Reload(); TripLaps::Reload(); }

FString FTripBook::Text() const
{
	return WriteJson(Loaded());
}

FString FTripBook::WriteJson(const TSharedRef<FJsonObject>& Root) const
{
	double Ver = 0.;
	if (!Root->TryGetNumberField(TEXT("version"), Ver) || !FMath::IsFinite(Ver) || Ver < 1.) Root->SetNumberField(TEXT("version"), 1.);
	Put(Root, TEXT("Totals"), Totals); Put(Root, TEXT("Bests"), Bests); Put(Root, TEXT("Done"), Done); Put(Root, TEXT("Tricks"), Tricks);
	Put(Root, TEXT("CarBest"), CarBest); Put(Root, TEXT("CarWins"), CarWins); Put(Root, TEXT("Bought"), Bought); Put(Root, TEXT("Paid"), Paid);
	Put(Root, TEXT("Home"), Home); Put(Root, TEXT("Unseen"), Unseen); Put(Root, TEXT("Notes"), Notes);
	Root->SetNumberField(TEXT("Hand"), bOldHand ? 1. : 2.);
	Root->SetNumberField(TEXT("Money"), Purse);
	Root->SetStringField(TEXT("Car"), PickedCar.ToString()); Root->SetStringField(TEXT("Driver"), PickedDriver.ToString()); Root->SetStringField(TEXT("Weapon"), PickedWeapon.ToString()); Root->SetStringField(TEXT("Badge"), PickedBadge.ToString());
	Root->SetStringField(TEXT("Route"), PickedRoute.ToString()); Root->SetStringField(TEXT("Level"), PickedLevel.ToString());
	return FSafeFile::MakeText(Root);
}

bool FTripBook::Read(const FString& From)
{
	TSharedPtr<FJsonObject> Root;
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(From);
	if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid()) return false;
	Take(Root, TEXT("Totals"), Totals); Take(Root, TEXT("Bests"), Bests); Take(Root, TEXT("Done"), Done); Take(Root, TEXT("Tricks"), Tricks);
	for (TMap<FName, float>* Of : { &Totals, &Bests }) for (TPair<FName, float>& P : *Of) if (!(P.Value >= 0.f) || !FMath::IsFinite(P.Value)) P.Value = 0.f;
	Take(Root, TEXT("CarBest"), CarBest); Take(Root, TEXT("CarWins"), CarWins); Take(Root, TEXT("Bought"), Bought); Take(Root, TEXT("Paid"), Paid);
	Take(Root, TEXT("Home"), Home); Take(Root, TEXT("Unseen"), Unseen); Take(Root, TEXT("Notes"), Notes);
	double Hand = 0.; Root->TryGetNumberField(TEXT("Hand"), Hand);
	bOldHand = Hand == 1. || (Hand == 0. && Totals.FindRef("Trips") > 0.f);
	double Has = 0.; Root->TryGetNumberField(TEXT("Money"), Has); Purse = FMath::Max(float(Has), 0.f);
	const auto Name = [&Root](const TCHAR* Field) { FString S; return Root->TryGetStringField(Field, S) ? FName(*S) : FName(); };
	PickedCar = Name(TEXT("Car")); PickedDriver = Name(TEXT("Driver")); PickedWeapon = Name(TEXT("Weapon")); PickedBadge = Name(TEXT("Badge")); PickedRoute = Name(TEXT("Route")); PickedLevel = Name(TEXT("Level"));
	Added.Reset(); Running.Reset(); New.Reset(); Had.Reset(); NewRecords.Reset();
	return true;
}

void FTripBook::Save() const
{
	if (FSafeFile::IsTest()) return;
	FSafeFile File(BookName, false);
	FSafeFile::EFound Found;
	File.SaveText(WriteJson(File.Load(Found)));
	FModeTrophies::Saved();
}

void FTripBook::Forget()
{
	Totals.Reset(); Bests.Reset(); Done.Reset(); Tricks.Reset(); CarBest.Reset(); CarWins.Reset(); Bought.Reset(); Paid.Reset(); Home.Reset(); Unseen.Reset(); Notes.Reset(); bOldHand = false; Purse = 0.f; Won = 0.f; Running.Reset(); New.Reset(); Had.Reset(); NewRecords.Reset(); Added.Reset();
	PickedCar = PickedDriver = PickedWeapon = PickedBadge = PickedRoute = PickedLevel = NAME_None;
	Loan = FLoan();
	Save();
}

void FTripBook::OpenAll()
{
	for (const FTripGoalInfo& G : All()) Done.Add(G.Name);
	for (const FName Land : TripTables::Lands()) { float& Was = Totals.FindOrAdd(FName(*(TEXT("Land@") + Land.ToString()))); Was = FMath::Max(Was, 1.f); } // that opens the routes
	Notes.Add("Tab.All", 1.f); // and every page of the garage, see TripTabs.h
	Save();
}

void FTripBook::Meet(FName Goal)
{
	const FTripGoalInfo* G = All().FindByPredicate([Goal](const FTripGoalInfo& X) { return X.Name == Goal; });
	if (!G || Done.Contains(Goal)) return;
	Meet(*G);
	Save();
}

// ---------------------------------------------------------------- challenges

float FTripBook::NowOf(const FTripGoalInfo& G) const
{
	const float Here = Running.FindRef(G.Count);
	return G.bTotal ? Totals.FindRef(G.Count) + Here - Added.FindRef(G.Count) : FMath::Max(Bests.FindRef(G.Count), Here);
}

FTripGoal FTripBook::Show(const FTripGoalInfo& G) const
{
	FTripGoal Out;
	Out.Name = G.Name; Out.Title = G.Title; Out.What = G.What; Out.Need = G.Need;
	Out.bDone = Done.Contains(G.Name); Out.bNew = New.Contains(G.Name); Out.Kind = G.Kind; Out.Thing = G.Opens; Out.bHad = Had.Contains(G.Name); Out.bSecret = G.bSecret && !Out.bDone;
	if (Out.bSecret) { Out.Title = TEXT("A secret"); Out.What = TEXT("Nobody says what it is"); }
	Out.Now = Out.bDone ? G.Need : FMath::Min(NowOf(G), G.Need);
	Out.Opens = G.Says;
	return Out;
}

TArray<FTripGoal> FTripBook::Goals() const
{
	TArray<FTripGoal> Out;
	for (const FTripGoalInfo& G : All()) if (G.After.IsNone() || Done.Contains(G.Name) || Done.Contains(G.After)) Out.Add(Show(G));
	Out.StableSort([](const FTripGoal& A, const FTripGoal& B)
	{
		if (A.bDone != B.bDone) return B.bDone;
		if (A.bSecret != B.bSecret) return B.bSecret;
		return !A.bDone && A.Now / A.Need > B.Now / B.Need;
	});
	return Out;
}

TArray<FTripGoal> FTripBook::Next(int32 Many) const
{
	// Numbers that grow in every trip, whatever somebody does. They are always the closest, so a list of the closest would never say what to do.
	static const TSet<FString> ByItself = { TEXT("With"), TEXT("Beat"), TEXT("Kills"), TEXT("Rammed"), TEXT("BoostRammed"), TEXT("Chests"), TEXT("Metres"), TEXT("TopSpeedSeconds"), TEXT("Money"), TEXT("Stars"), TEXT("AirSeconds"), TEXT("Flips"), TEXT("Shaves"), TEXT("Souvenirs"), TEXT("Evolutions"), TEXT("Gold"), TEXT("Damage"), TEXT("LowSeconds"), TEXT("Ranks"), TEXT("Trips"), TEXT("Minutes") };
	TArray<FTripGoal> Deeds, Numbers;
	bool bMoney = false;
	for (const FTripGoal& G : Goals())
	{
		if (G.bDone || Deeds.Num() >= Many) break;
		if (G.bSecret || G.Kind == "Trophy") continue; // dares have a page of their own
		const FTripGoalInfo* Info = All().FindByPredicate([&G](const FTripGoalInfo& X) { return X.Name == G.Name; });
		if (!Info) continue;
		FString Of = Info->Count.ToString(), Rest; Of.Split(TEXT("@"), &Of, &Rest);
		const bool bNumber = Info->bTotal && ByItself.Contains(Of);
		// Something new comes before money, so only one of them pays.
		if (Info->Kind == "Money") { if (bMoney || (bNumber && Numbers.Num())) continue; bMoney = true; }
		if (!bNumber) Deeds.Add(G); else if (Numbers.Num() < Many) Numbers.Add(G);
	}
	if (Many < 2) { Deeds.Append(Numbers); Deeds.StableSort([](const FTripGoal& A, const FTripGoal& B) { return A.Now / FMath::Max(A.Need, .001f) > B.Now / FMath::Max(B.Need, .001f); }); Deeds.SetNum(FMath::Min(Deeds.Num(), Many)); return Deeds; }
	// One thing to do, one that is nearly there by itself, and one for a longer while.
	TArray<FTripGoal> Out;
	FTripGoal Long; const bool bLong = TripHabits::Nearest(Long);
	if (Deeds.Num()) { Out.Add(Deeds[0]); Deeds.RemoveAt(0); }
	if (Numbers.Num()) { Out.Add(Numbers[0]); Numbers.RemoveAt(0); }
	if (bLong && Out.Num() < Many) Out.Add(Long);
	for (TArray<FTripGoal>* From : { &Deeds, &Numbers }) for (const FTripGoal& G : *From) if (Out.Num() < Many) Out.Add(G);
	return Out;
}

TArray<FTripGoal> FTripBook::Fresh() const
{
	TArray<FTripGoal> Out;
	for (const FTripGoalInfo& G : All()) if (New.Contains(G.Name)) Out.Add(Show(G));
	return Out;
}

bool FTripBook::Closest(FTripGoal& Out) const
{
	float Best = 0.f;
	for (const FTripGoalInfo& G : All())
	{
		if (Done.Contains(G.Name) || G.bSecret || (!G.After.IsNone() && !Done.Contains(G.After)) || !Running.Contains(G.Count)) continue;
		const float Share = (G.bTotal ? NowOf(G) : Running.FindRef(G.Count)) / G.Need;
		if (Share > Best) { Best = Share; Out = Show(G); }
	}
	return Best > 0.f;
}

bool FTripBook::Look(const TMap<FName, float>& Trip, FTripGoal& Out)
{
	Running = Trip;
	for (const FTripGoalInfo& G : All())
	{
		if (Done.Contains(G.Name) || NowOf(G) < G.Need) continue;
		Meet(G);
		Out = Show(G);
		return true;
	}
	return false;
}

void FTripBook::Meet(const FTripGoalInfo& G)
{
	const bool bHad = G.Kind != "Money" && IsOpenAlways(G.Kind, G.Opens); // by another challenge, from the shop or from before
	Done.Add(G.Name); New.Add(G.Name);
	if (bHad)
	{
		// It opens something that was there already, so it pays instead.
		Had.Add(G.Name);
		if (G.Kind == "Car" || G.Kind == "Driver") { Purse += HadPays; Won += HadPays; }
	}
	else if (G.Kind != "Money") Unseen.Add(FName(*(G.Kind.ToString() + TEXT(".") + G.Opens.ToString())));
	if (G.Kind == "Money") { Purse += FCString::Atof(*Pays(G)); Won += FCString::Atof(*Pays(G)); }
}

bool FTripBook::MeetNext()
{
	const TArray<FTripGoal> Close = Next(1);
	if (Close.IsEmpty()) return false;
	for (const FTripGoalInfo& G : All()) if (G.Name == Close[0].Name) { Meet(G); Save(); return true; }
	return false;
}

TArray<FName> FTripBook::CountsIn(FName Zone)
{
	TArray<FName> Out;
	const FString End = TEXT("@") + Zone.ToString();
	for (const FTripGoalInfo& G : All()) if (G.Count.ToString().EndsWith(End)) Out.AddUnique(G.Count);
	return Out;
}

bool FTripBook::IsOpen(FName Kind, FName Name) const
{
	if (Loan.bFair && (Kind == "Feature" || Kind == "Card")) return Kind == "Card";
	return IsOpenAlways(Kind, Name);
}

bool FTripBook::IsOpenAlways(FName Kind, FName Name) const
{
	if (!TripSettings::bChallenges) return true;
	if (Kind == "Car" && Bought.Contains(FName(*(TEXT("Car.") + Name.ToString())))) return true;
	if ((Kind == "Car" || Kind == "Driver") && Crossing::Owns(Kind, Name)) return true; // from the main game's garage
	bool bFree = true;
	for (const FTripGoalInfo& G : All()) if (G.Kind == Kind && G.Opens == Name) { if (Done.Contains(G.Name) || (bOldHand && G.bWasOpen)) return true; bFree = false; }
	return bFree;
}

TArray<FName> FTripBook::Earned(FName Kind) const
{
	TArray<FName> Out;
	if (Loan.bFair) return Out;
	for (const FTripGoalInfo& G : All()) if (G.Kind == Kind && Done.Contains(G.Name)) Out.AddUnique(G.Opens);
	return Out;
}

bool FTripBook::HowToOpen(FName Kind, FName Name, FTripGoal& Out) const
{
	if (IsOpen(Kind, Name)) return false;
	for (const FTripGoalInfo& G : All()) if (G.Kind == Kind && G.Opens == Name) { Out = Show(G); return true; }
	return false;
}

// ---------------------------------------------------------------- the garage

namespace { FName Both(FName Kind, FName Name) { return FName(*(Kind.ToString() + TEXT(".") + Name.ToString())); } }

bool FTripBook::IsNew(FName Kind, FName Name) const { return Unseen.Num() && Unseen.Contains(Both(Kind, Name)); }
void FTripBook::Seen(FName Kind, FName Name) { if (Unseen.Num() && Unseen.Remove(Both(Kind, Name))) Save(); }
int32 FTripBook::News(FName Kind) const
{
	const FString Front = Kind.ToString() + TEXT(".");
	int32 N = 0;
	for (const FName U : Unseen) N += U.ToString().StartsWith(Front);
	return N;
}

void FTripBook::Begin()
{
	Added.Reset(); Running.Reset(); New.Reset(); Had.Reset(); NewRecords.Reset(); Won = 0.f;
}

void FTripBook::Resume(const TMap<FName, float>& Before) { Begin(); Added = Before; }

void FTripBook::Finish(const TMap<FName, float>& Trip, FName Car, FName Driver, bool bWon)
{
	Running = Trip;
	for (const TPair<FName, float>& P : Trip)
	{
		float& Sum = Totals.FindOrAdd(P.Key);
		Sum += FMath::Max(P.Value - Added.FindRef(P.Key), 0.f); // a trip can be written down more than once, and nothing in it counts twice
		float& Best = Bests.FindOrAdd(P.Key);
		if (P.Value > Best) { if (Best > 0.f) NewRecords.Add(P.Key); Best = P.Value; }
	}
	Purse += FMath::Max(Trip.FindRef("Money") - Added.FindRef("Money"), 0.f);
	const float Minutes = Trip.FindRef("Minutes");
	CarBest.FindOrAdd(Car) = FMath::Max(CarBest.FindRef(Car), Minutes);
	if (bWon && Added.FindRef("Wins") < .5f) CarWins.FindOrAdd(Car) += 1.f;
	for (const TPair<FName, float>& P : Trip) { float& Was = Added.FindOrAdd(P.Key); Was = FMath::Max(Was, P.Value); }
	Save();
}

void FTripBook::LearnedTrick(FName Weapon) { Tricks.Add(Weapon); }

// ---------------------------------------------------------------- before a trip

namespace
{
	/** The challenge for something that is locked. */
	const FTripGoalInfo* GoalFor(FName Kind, FName Name) { return All().FindByPredicate([=](const FTripGoalInfo& G) { return G.Kind == Kind && G.Opens == Name; }); }

	/** What a driver's bonus and first souvenir are, in words. */
	FString DriverWords(FName Driver, FName Souvenir)
	{
		const FDataRow* R = FGameData::Get().Table(TEXT("drivers")).Find(Driver);
		const FTripPart* P = TripCards::Find(Souvenir);
		const FString Bonus = Driver == "Kevin" ? FString(TEXT("Has the bonus of somebody else in every trip")) : Driver == "SirFloats" ? FString(TEXT("Doesn't feel the first hit of a trip")) : R ? R->Text("What") : FString();
		const FString Does = FTripSpecial::Say(Driver);
		return (Does.IsEmpty() ? FString() : Does + TEXT(". ")) + Bonus + (P ? TEXT(". Brings along: ") + P->Title : FString());
	}
}

TArray<FTripChoice> FTripBook::Cars() const
{
	TArray<FTripChoice> Out;
	const FName Picked = Car();
	TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R)
	{
		const FName Name(*R.Cells[0]);
		const FDataRow* Base = FGameData::Get().Table(TEXT("cars")).Find(Name);
		if (!Base) return;
		FTripChoice C;
		C.Name = Name; C.Title = Base->Text("DisplayName");
		const FName Own = R.Name("Weapon"), Gun = Own == "None" ? Base->Name("StartingWeapon") : Own;
		C.What = FString::Printf(TEXT("%s. Starts with %s%s and %s"), *R.Text("What"), *TitleOf("Card", Gun).ToLower(), R.Num("Rank") > 1.f ? *FString::Printf(TEXT(" at level %d"), int32(R.Num("Rank"))) : TEXT(""), *TitleOf("Card", R.Name("Stunt")).ToLower());
		if (const FTripSet* Set = FTripSets::Find(R.Name("Set"))) C.What += TEXT(". Counts as one of ") + Set->Title;
		C.bPicked = Name == Picked; C.bOpen = IsOpen("Car", Name);
		if (const FTripGoalInfo* G = C.bOpen ? nullptr : GoalFor("Car", Name)) { C.How = G->What; C.Now = FMath::Min(NowOf(*G), G->Need); C.Need = G->Need; }
		Out.Add(C);
	});
	return Out;
}

TArray<FTripChoice> FTripBook::Drivers() const
{
	TArray<FTripChoice> Out;
	const FName Picked = Driver();
	TripTables::Read(TEXT("trip_drivers.csv"), [&](const FDataRow& R)
	{
		const FName Name(*R.Cells[0]);
		FTripChoice C;
		C.Name = Name; C.Title = TitleOf("Driver", Name); C.What = DriverWords(Name, R.Name("Souvenir"));
		C.bPicked = Name == Picked; C.bOpen = IsOpen("Driver", Name);
		if (const FTripGoalInfo* G = C.bOpen ? nullptr : GoalFor("Driver", Name)) { C.How = G->What; C.Now = FMath::Min(NowOf(*G), G->Need); C.Need = G->Need; }
		Out.Add(C);
	});
	return Out;
}

TArray<FTripChoice> FTripBook::Weapons() const
{
	TArray<FTripChoice> Out;
	const FName Picked = Weapon();
	FTripChoice Own;
	Own.Title = TEXT("The car's own"); Own.What = TEXT("Every car brings a weapon"); Own.bPicked = Picked.IsNone();
	Out.Add(Own);
	for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows)
	{
		const FName Name(*R.Cells[0]);
		if (R.Text("Kind") == TEXT("Super") || !R.Flag("Ready") || TripCards::NeedsTowers(Name)) continue;
		FTripChoice C;
		C.Name = Name; C.Title = R.Text("DisplayName"); C.What = R.Text("What");
		C.bPicked = Name == Picked; C.bOpen = !TripSettings::bChallenges || Tricks.Contains(Name);
		if (!C.bOpen) { C.How = TEXT("Teach it its trick in a trip"); C.Need = 1.f; }
		Out.Add(C);
	}
	return Out;
}

TArray<FTripChoice> FTripBook::Badges() const
{
	TArray<FTripChoice> Out;
	const FName Picked = Badge();
	FTripChoice None;
	None.Title = TEXT("No badge"); None.What = TEXT("Carry six cards of one set at once to win its badge"); None.bPicked = Picked.IsNone();
	Out.Add(None);
	for (const FTripSet& S : FTripSets::All())
	{
		FTripChoice C;
		C.Name = S.Name; C.Title = S.Title; C.What = FString::Printf(TEXT("Every trip starts with one of this set. With two: %s. With four: %s. With six: %s"), *S.What[0], *S.What[1], *S.What[2]);
		C.bPicked = S.Name == Picked; C.bOpen = IsOpen("Badge", S.Name);
		if (const FTripGoalInfo* G = C.bOpen ? nullptr : GoalFor("Badge", S.Name)) { C.How = G->What; C.Now = FMath::Min(NowOf(*G), G->Need); C.Need = G->Need; }
		Out.Add(C);
	}
	return Out;
}

FName FTripBook::Badge() const { return (!Loan.Dare.IsNone() && !Loan.bOwn) || PickedBadge.IsNone() || PickedBadge == "None" || !IsOpen("Badge", PickedBadge) ? FName() : PickedBadge; }

bool FTripBook::Pick(FName Kind, FName Name)
{
	if (Kind == "Badge")
	{
		if (!Name.IsNone() && (!FTripSets::Find(Name) || !IsOpen(Kind, Name))) return false;
		PickedBadge = Name;
		Save();
		return true;
	}
	if (Kind == "Car" || Kind == "Driver")
	{
		if (!FGameData::Get().Table(Kind == "Car" ? TEXT("cars") : TEXT("drivers")).Find(Name) || !IsOpen(Kind, Name)) return false;
		(Kind == "Car" ? PickedCar : PickedDriver) = Name;
	}
	else if (Kind == "Weapon")
	{
		if (!Name.IsNone() && TripSettings::bChallenges && !Tricks.Contains(Name)) return false;
		if (!Name.IsNone() && (!FGameData::Get().TripTable(TEXT("weapons")).Find(Name) || TripCards::NeedsTowers(Name))) return false;
		PickedWeapon = Name;
	}
	else if (Kind == "Route") { if (!IsRouteOpen(Name)) return false; PickedRoute = Name; }
	else if (Kind == "Level") PickedLevel = TripRoutes::Level(Name).Name;
	else return false;
	Save();
	return true;
}

FName FTripBook::Car() const { if (!Loan.Car.IsNone()) return Loan.Car; return PickedCar.IsNone() || PickedCar == "None" || !IsOpen("Car", PickedCar) ? FName("Buggy") : PickedCar; }
FName FTripBook::Driver() const { if (!Loan.Driver.IsNone()) return Loan.Driver; return PickedDriver.IsNone() || PickedDriver == "None" || !IsOpen("Driver", PickedDriver) ? FName("NanaNitro") : PickedDriver; }
FName FTripBook::Weapon() const { if (!Loan.Dare.IsNone() && !Loan.bOwn) return Loan.Gun; return PickedWeapon == "None" || (TripSettings::bChallenges && !Tricks.Contains(PickedWeapon)) ? FName() : PickedWeapon; }

// ---------------------------------------------------------------- routes

namespace
{
	FString LandTitle(FName Land)
	{
		FString Out = Land.ToString();
		TripTables::Read(TEXT("trip_zones.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Land) Out = R.Text("DisplayName"); });
		return Out;
	}
}

bool FTripBook::IsRouteOpen(FName Name) const
{
	const FTripRoute& R = TripRoutes::Route(Name);
	if (R.Name != Name) return false;
	if (!TripSettings::bChallenges || R.Opens.IsNone() || R.Opens == "None") return true;
	const auto Was = [this](FName Land) { const FName Key(*(TEXT("Land@") + Land.ToString())); return Totals.FindRef(Key) > 0.f || Running.FindRef(Key) > 0.f; };
	if (R.Opens != "All") return Was(R.Opens);
	for (const FName L : TripTables::Lands()) if (!Was(L)) return false;
	return true;
}

TArray<FTripChoice> FTripBook::Routes() const
{
	TArray<FTripChoice> Out;
	const FName Picked = Route();
	for (const FTripRoute& R : TripRoutes::All())
	{
		FTripChoice C;
		C.Name = R.Name; C.Title = R.Title; C.What = R.Line; C.bPicked = R.Name == Picked; C.bOpen = IsRouteOpen(R.Name);
		if (!C.bOpen && R.Opens == "All")
		{
			C.How = FString::Printf(TEXT("Drive through all %d lands"), TripTables::Lands().Num()); C.Need = float(TripTables::Lands().Num());
			for (const FName L : TripTables::Lands()) C.Now += Totals.FindRef(FName(*(TEXT("Land@") + L.ToString()))) > 0.f;
		}
		else if (!C.bOpen) { C.How = TEXT("Take an exit to ") + LandTitle(R.Opens); C.Need = 1.f; }
		Out.Add(C);
	}
	return Out;
}

FName FTripBook::Route() const { if (!Loan.Route.IsNone()) return Loan.Route; return PickedRoute.IsNone() || PickedRoute == "None" || !IsRouteOpen(PickedRoute) ? TripRoutes::All()[0].Name : PickedRoute; }
FName FTripBook::Hardness() const { if (!Loan.Level.IsNone()) return Loan.Level; return TripRoutes::Level(PickedLevel.IsNone() ? FName("Medium") : PickedLevel).Name; }
bool FTripBook::Finished(FName OfRoute, FName OnLevel) const { return Totals.FindRef(FName(*FString::Printf(TEXT("Route@%s@%s"), *OfRoute.ToString(), *OnLevel.ToString()))) > 0.f; }
int32 FTripBook::BossesOn(FName OfRoute, FName OnLevel) const { return FMath::RoundToInt(Bests.FindRef(FName(*FString::Printf(TEXT("Bosses@%s@%s"), *OfRoute.ToString(), *OnLevel.ToString())))); }

TArray<FTripRecord> FTripBook::Records() const
{
	TArray<FTripRecord> Out;
	const auto Add = [&](const TCHAR* Title, FName Of, const TFunctionRef<FString(float)> Say) { const float V = Bests.FindRef(Of); Out.Add({ Title, V > 0.f ? Say(V) : FString(TEXT("not yet")), NewRecords.Contains(Of), V <= 0.f }); };
	const auto Whole = [](float V) { return Sign::Number(FMath::RoundToInt(V)); };
	const auto Seconds = [](float V) { return FString::Printf(TEXT("%.1f s"), V); };
	Add(TEXT("Longest trip"), "Minutes", [](float V) { return Clock(V); });
	Add(TEXT("Most surfers beaten"), "Kills", Whole);
	Add(TEXT("Highest level"), "Level", Whole);
	Add(TEXT("Most bosses beaten"), "Bosses", Whole);
	Add(TEXT("Farthest"), "Metres", [](float V) { return FString::Printf(TEXT("%.1f km"), V * .001f); });
	Add(TEXT("Longest jump"), "BestAir", Seconds);
	Add(TEXT("Longest drift"), "BestDrift", Seconds);
	Add(TEXT("Most flips in one jump"), "BestFlips", Whole);
	Add(TEXT("Most jumps in a row"), "BestHops", Whole);
	Add(TEXT("Most near misses"), "Shaves", Whole);
	Add(TEXT("Most circles"), "Doughnuts", Whole);
	Add(TEXT("Most souvenirs"), "Souvenirs", Whole);
	Add(TEXT("Most jobs in one trip"), "Jobs", Whole);
	Add(TEXT("Best endless lap"), "BestLap", Whole);
	if (const float Trips = Totals.FindRef("Trips"); Trips > 0.f) Out.Add({ TEXT("Trips"), FString::Printf(TEXT("%d, %d finished"), FMath::RoundToInt(Trips), FMath::RoundToInt(Totals.FindRef("Wins"))), false });
	FName Best; float Most = 0.f;
	for (const TPair<FName, float>& P : CarBest) if (P.Value > Most) { Most = P.Value; Best = P.Key; }
	if (Most > 0.f) Out.Add({ TEXT("Best car"), FString::Printf(TEXT("%s, %s"), *TitleOf("Car", Best), *Clock(Most)), false });
	return Out;
}
