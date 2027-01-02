#include "TripMeta.h"
#include "TripTabs.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Finds.h"
#include "FxField.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripGround.h"
#include "TripLaps.h"
#include "TripRecipes.h"
#include "TripSettings.h"
#include "TripVacation.h"
#include "TripTables.h"
#include "TunePanel.h"
#include "Engine/GameInstance.h"

static int32 RollsOf(const FTripPart& P);

namespace
{
	/** One line of a table by its first column. False when there is none. */
	bool Line(const TCHAR* File, FName Of, TFunctionRef<void(const FDataRow&)> Do)
	{
		bool bFound = false;
		TripTables::Read(File, [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Of) { bFound = true; Do(R); } });
		return bFound;
	}

	void Add(TArray<FTripHas>& To, FName Name, int32 Many)
	{
		if (FTripHas* H = To.FindByPredicate([Name](const FTripHas& X) { return X.Name == Name; })) H->Count += Many;
		else To.Add({ Name, Many });
	}

	FString Nth(int32 N)
	{
		const TCHAR* End = N % 100 / 10 == 1 ? TEXT("th") : N % 10 == 1 ? TEXT("st") : N % 10 == 2 ? TEXT("nd") : N % 10 == 3 ? TEXT("rd") : TEXT("th");
		return FString::Printf(TEXT("%d%s"), N, End);
	}
}

FName FTripMeta::Car() { return FTripBook::Get().Car(); }
FName FTripMeta::Driver() { return FTripBook::Get().Driver(); }

int32 FTripMeta::FirstLevel(FName Gun, int32 Rank) const { return FMath::Min(Rank + FMath::RoundToInt(Shop.FindRef("GunLevel")) + Skills.FindRef(Gun), 4); }

void FTripMeta::Start(ARoadTrip& Trip)
{
	*this = FTripMeta();
	Dice.Initialize(Trip.Seed() * 31 + 7);
	FTripBook& Book = FTripBook::Get();
	Shop = Book.Extras(Trip.Setup.Car);
	Rolls = TripSettings::Rolls + FMath::RoundToInt(Shop.FindRef("Rolls")); Throws = TripSettings::Throws + FMath::RoundToInt(Shop.FindRef("Throws"));
	Book.Begin(); TripTabs::Begin(); Badge = Book.Badge();
	for (const FName W : Book.Earned("Skill")) Skills.FindOrAdd(W) = 1;
	for (const FName W : Book.Earned("Skill3")) Skills.FindOrAdd(W) = 2;
	Targets.Append(Book.Earned("Target")); Locals.Append(Book.Earned("Local"));
	Counted.Add("Trips", 1.f);
	int32 GunRank = 1;
	FName FirstStunt, Gun = PickedGun = Book.Weapon();
	Line(TEXT("trip_cars.csv"), Trip.Setup.Car, [&](const FDataRow& R)
	{
		FirstStunt = R.Name("Stunt"); CarStat = R.Name("Stat"); PerLevel = R.Num("PerLevel"); MostOfIt = R.Num("Most"); SetOfCar = R.Name("Set");
		GunRank = FMath::Clamp(int32(R.Num("Rank")), 1, 4); CarHealth = FMath::Max(R.Num("Health"), .1f);
		if (Gun.IsNone() && R.Name("Weapon") != "None") Gun = R.Name("Weapon");
	});
	if (!Gun.IsNone() && Gun != Trip.CarInfo.StartingWeapon) Trip.Weapons->Start(Gun);
	GunRankHere = GunRank;
	if (TArray<FCarried>& Has = Trip.Weapons->Load.Weapons; Has.Num()) Has[0].Level = FirstLevel(Has[0].Name, GunRank); // some cars have a first weapon that needs a hand to be any good
	if (const FTripPart* P = TripCards::Find(FirstStunt)) Add(Stunted, P->Name, FMath::Min(1 + FMath::RoundToInt(Shop.FindRef("StuntLevel")), StuntLevels));
	Line(TEXT("trip_drivers.csv"), Trip.DriverName(), [&](const FDataRow& R) { if (const FTripPart* P = TripCards::Find(R.Name("Souvenir"))) Add(Souvenirs, P->Name, 1); });
	if (const int32 Spares = FMath::Max(FMath::RoundToInt(Shop.FindRef("SecondSpare")), int32(TripSettings::bFirstSpare && Book.IsBeginner()))) Add(Souvenirs, "SecondSpare", Spares);
	for (int32 i = FMath::RoundToInt(Shop.FindRef("StartSouvenirs")); i > 0; --i) if (const FTripPart* P = RandomSouvenir(0.f, false)) { Add(Souvenirs, P->Name, 1); Rolls += RollsOf(*P); }
	Trip.Weapons->Load.MoreWeapons = FMath::RoundToInt(Shop.FindRef("WeaponPlace")); Trip.Weapons->Load.MoreEffects = FMath::RoundToInt(Shop.FindRef("EffectPlace"));
	if (Shop.FindRef("FirstRule") > 0.f) RulesOwed = 1;
	// Every level costs more than the last, so they are added up one by one.
	for (int32 i = 0, N = FMath::RoundToInt(Shop.FindRef("HeadStart")), Was = Trip.Rank; i <= N; ++i) if (i < N) { Trip.Xp += Trip.Need(); ++Trip.Rank; } else Trip.Rank = Was;
	RankWas = Trip.Rank; KillsWas = Trip.News.Kills; ChestsWas = Trip.Chests->Opened; XpWas = Trip.News.XpEarned;
	HealthWas = Trip.Health; LastAt = Trip.Buggy->GetActorLocation();
	Special.Start(Trip.DriverName());
	TripExtras::Start(Trip);
	// What needs towers never comes, and neither does what is still locked.
	for (const FName W : Trip.Weapons->Load.WeaponNames()) if (!Allowed(W)) Trip.Weapons->Load.ThrownOut.Add(W);
	for (const FName E : Trip.Weapons->Load.EffectNames()) if (!Allowed(E)) Trip.Weapons->Load.ThrownOut.Add(E);
	for (const FCarried& C : Trip.Weapons->Load.Weapons) Have(C.Name);
	for (const TArray<FTripHas>* List : { &Stunted, &Souvenirs }) for (const FTripHas& H : *List) Have(H.Name);
	Sets.Recount(Trip, *this);
	AddUp(Trip);
	Trip.Weapons->Refresh();
}

bool FTripMeta::Allowed(FName Name) const { return !TripCards::NeedsTowers(Name) && FTripBook::Get().IsOpen("Card", Name) && !FTripBook::Get().StaysHome(Name) && TripExtras::Allows(Name); }

void FTripMeta::Leave()
{
	// These belong to the class, so an ordinary round after the trip would have them too.
	AFinds::Blessings.Reset();
	TripExtras::Leave();
	Close();
}

void FTripMeta::End(ARoadTrip& Trip)
{
	const FName Route = Trip.Journey.Route.Name, Level = Trip.Journey.Level.Name;
	// A dare brings its own rules, so it opens no routes.
	if (TripDares::FOver Dare; !TripDares::Is(Dare)) Best(FName(*FString::Printf(TEXT("Bosses@%s@%s"), *Route.ToString(), *Level.ToString())), float(Trip.BossCount));
	const bool bWon = Trip.bWonTrip && !TripVacation::IsStop(TripDares::Running()); // the king at the end of a vacation gives a stamp
	if (bWon)
	{
		Counted.FindOrAdd("Wins") = 1.f;
		Counted.FindOrAdd(FName(*FString::Printf(TEXT("Route@%s"), *Route.ToString()))) = 1.f;
		Counted.FindOrAdd(FName(*FString::Printf(TEXT("Route@%s@%s"), *Route.ToString(), *Level.ToString()))) = 1.f;
		const FString Mine = TEXT("Car@") + Trip.Setup.Car.ToString();
		Counted.FindOrAdd(FName(*Mine)) = 1.f;
		Counted.FindOrAdd(FName(*(Mine + TEXT("@") + Level.ToString()))) = 1.f;
	}
	TripExtras::End(Trip);
	// What only the end of a trip decides, such as the first win, counts right away and is on the page of the end.
	for (FTripGoal Goal; FTripBook::Get().Look(Counted, Goal);) {}
	FTripBook::Get().Finish(Counted, Trip.Setup.Car, Trip.DriverName(), bWon);
	TripTabs::Grow(Trip);
}

// ---------------------------------------------------------------- numbers

FName FTripMeta::OnRoad(const ARoadTrip& Trip) { return Trip.Setup.Car; }

void FTripMeta::AddUp(ARoadTrip& Trip)
{
	Sums.Reset();
	const auto Put = [this](FName Stat, float V) { if (!Stat.IsNone() && Stat != "None") Sums.FindOrAdd(Stat) += V; };
	for (const TArray<FTripHas>* List : { &Souvenirs, &Rules, &TuneUps })
		for (const FTripHas& H : *List) if (const FTripPart* P = TripCards::Find(H.Name)) { Put(P->Stat, P->Value * H.Count); Put(P->Stat2, P->Value2 * H.Count); }
	for (const TPair<FName, float>& X : Shop) Put(X.Key, X.Value);
	const float Grown = PerLevel * (Trip.Rank - 1);
	Put(CarStat, MostOfIt < 0.f ? FMath::Max(Grown, MostOfIt) : FMath::Min(Grown, MostOfIt));
	Sets.Put(Put);
	TripExtras::Stats(Trip, Put);
	AFinds::Blessings = Sums;
	Trip.Weapons->Load.Recount();
	// Only what sits on the car needs a new look, and Refresh looks for it all again.
	if (Trip.Buggy) { SizeNow = -1.f; Trip.Weapons->RefreshBoost(); }
	TuneCar(Trip);
}

void FTripMeta::TuneCar(ARoadTrip& Trip)
{
	Trip.TakeCar(); // the car's own numbers, fresh from the tables
	SumSpeed = Sum("TopSpeed");
	if (SumSpeed != 0.f)
	{
		for (const TCHAR* K : { TEXT("TopSpeed"), TEXT("BoostSpeed"), TEXT("Acceleration") }) if (float* V = Trip.CarInfo.Stats.Find(K)) *V *= 1.f + SumSpeed;
	}
	const UTunePanel* Panel = Trip.GetGameInstance() ? Trip.GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	Trip.Buggy->SetTuning([&Trip, Panel](UBuggyTuning& T) { Trip.CarInfo.Drive(T); T.SoftGround *= TripSettings::SoftGround; if (Panel) Panel->AddChanges(T); });
	const float More = CarHealth * FMath::Max(1.f + Sum("MaxHealth") + (Rule("WideLoad") ? .35f : 0.f), .3f); // there is more car to hit
	Trip.MaxHealth *= More; Trip.Health *= More;
	MostHealth = Trip.MaxHealth;
	TopSpeed = Trip.CarInfo.Stats.FindRef("TopSpeed");
	RamDamage = Trip.CarInfo.RamDamage; RamSlowdown = Trip.CarInfo.RamSlowdown; RamTaken = Trip.CarInfo.RamDamageTaken;
}

bool FTripMeta::UseUp(FName Of)
{
	const int32 At = Souvenirs.IndexOfByPredicate([Of](const FTripHas& H) { return H.Name == Of; });
	if (At == INDEX_NONE) return false;
	if (--Souvenirs[At].Count <= 0) Souvenirs.RemoveAt(At);
	return true;
}

void FTripMeta::Count(FName What, float More)
{
	Counted.FindOrAdd(What) += More;
	if (const TArray<FName>* H = Here.Find(What)) for (const FName N : *H) Counted.FindOrAdd(N) += More;
}

void FTripMeta::Best(FName What, float Value)
{
	float& B = Counted.FindOrAdd(What); B = FMath::Max(B, Value);
	if (const TArray<FName>* H = Here.Find(What)) for (const FName N : *H) { float& C = Counted.FindOrAdd(N); C = FMath::Max(C, Value); }
}

void FTripMeta::WentDown(const ARoadTrip& Trip, const FSurfer& S, const FDamageFrom& From)
{
	// Thousands a minute, so each name is put together only once.
	static TMap<FName, FName> Beat, With;
	const auto Key = [](TMap<FName, FName>& In, const TCHAR* Front, FName Of) { const FName* Has = In.Find(Of); return Has ? *Has : In.Add(Of, FName(*(Front + Of.ToString()))); };
	Count(Key(Beat, TEXT("Beat@"), S.Info->Name), 1.f);
	if (!From.Weapon.IsNone())
	{
		Count(Key(With, TEXT("With@"), From.Weapon), 1.f);
		// Two weapons that became one still count as both.
		if (Trip.Weapons->Load.Merged.Num()) if (const FRecipe* R = Trip.Weapons->Load.Recipe(From.Weapon)) for (const FName Part : { R->Weapon1, R->Weapon2 }) Count(Key(With, TEXT("With@"), Part), 1.f);
	}
	if (S.Info->bBoss) BossGone = S.Info->Name;
}

/** For the album: the car had one of these. */
void FTripMeta::Have(FName Name) { Counted.FindOrAdd(FName(*(TEXT("Had@") + Name.ToString()))) += 1.f; }

void FTripMeta::Step(ARoadTrip& Trip, float Dt)
{
	const FRoundNews& News = Trip.News;
	FLoadout& Load = Trip.Weapons->Load;
	if (HereZone != Trip.ZoneIndex)
	{
		HereZone = Trip.ZoneIndex;
		Counted.FindOrAdd(FName(*(TEXT("Land@") + Trip.Land->AllZones()[HereZone].Name.ToString()))) = 1.f; // opens routes
		LandMore = Locals.Contains(Trip.Land->AllZones()[HereZone].Name) ? FTripBook::LocalMore : 0.f;
		Here.Reset();
		for (const FName Place : { Trip.Land->AllZones()[HereZone].Name, Trip.Setup.Car, Trip.DriverName(), Trip.Journey.Route.Name, Trip.Journey.Level.Name })
			for (const FName N : FTripBook::CountsIn(Place)) { FString Plain, Zone; if (N.ToString().Split(TEXT("@"), &Plain, &Zone)) Here.FindOrAdd(FName(*Plain)).AddUnique(N); }
	}
	if (RankWas != Trip.Rank) { RankWas = Trip.Rank; AddUp(Trip); }
	// Another car from the F1 menu, or its page has changed: what the trip adds goes on top again.
	else if (Trip.CarInfo.Stats.FindRef("TopSpeed") != TopSpeed || Trip.MaxHealth != MostHealth) TuneCar(Trip);

	// ---- what happened since the last step
	if (const int32 N = News.Kills - KillsWas) { Count("Kills", float(N)); KillsWas = News.Kills; }
	if (const int32 N = Trip.Chests->Opened - ChestsWas; N > 0) { Count("Chests", float(N)); ChestsWas = Trip.Chests->Opened; }
	if (const int32 N = News.DropsTaken - StarsWas) { Count("Stars", float(N)); StarsWas = News.DropsTaken; }
	if (Trip.BossCount > BossesWas)
	{
		Count("Bosses", float(Trip.BossCount - BossesWas));
		RulesOwed += Trip.BossCount - BossesWas; Rolls += Trip.BossCount - BossesWas;
		BossesWas = Trip.BossCount;
		if (const float Mends = Sum("BossHeal"); Mends > 0.f) Trip.HealCar(Trip.MaxHealth * Mends);
		TripExtras::BossDown(Trip, BossGone);
		AddUp(Trip);
	}
	if (ThiefWas && !Trip.Surfers->Find(ThiefWas)) { if (Trip.RushLeft > 0.f) Count("Thieves", 1.f); ThiefWas = 0; }
	else if (Trip.HuntId && Trip.Surfers->Find(Trip.HuntId)) ThiefWas = Trip.HuntId;
	else ThiefWas = 0;
	for (const FCarried& C : Load.Weapons) if (C.bEvolved && !Evolved.Contains(C.Name)) { Evolved.Add(C.Name); Count("Evolutions", 1.f); Count(FName(*(TEXT("Trick@") + C.Name.ToString())), 1.f); FTripBook::Get().LearnedTrick(C.Name); }
	const FVector At = Trip.Buggy->GetActorLocation();
	if (const float Way = float(FVector::Dist2D(At, LastAt)) * .01f; Way < 5.f) Count("Metres", Way);
	LastAt = At;
	Unhurt = Trip.Health < HealthWas - .05f || News.RoundSeconds < 60.f ? 0.f : Unhurt + Dt;
	HealthWas = Trip.Health;
	Best("BestUnhurt", Unhurt);
	if (Trip.Health < Trip.MaxHealth * .25f) Count("LowSeconds", Dt);
	Best("Minutes", News.RoundSeconds / 60.f); Best("Level", float(Trip.Rank)); Best("Zones", float(FMath::CountBits64(uint64(Trip.SeenZones))));

	// ---- the more XP
	if (const float Gain = Sum("XpGain") + Special.Xp() + Trip.Journey.XpNow() - 1.f + LandMore; Gain != 0.f)
	{
		XpRest += FMath::Max(News.XpEarned - XpWas, 0.f) * FMath::Max(Gain, -1.f);
		const int32 Whole = FMath::FloorToInt(XpRest);
		Trip.Xp = FMath::Max(Trip.Xp + Whole, 0); XpRest -= Whole;
	}
	XpWas = News.XpEarned;

	Deliver(Trip);
	Stunts.Step(Trip, *this, Dt);
	Money.Step(Trip, *this, Dt);
	Sets.Step(Trip, *this, Dt);
	Special.Step(Trip, *this, Dt);
	TripExtras::Step(Trip, Dt);

	// ---- what changes while driving
	Harder = Sum("Damage") + Stunts.Damage() + .12f * Souvenir("Trophy") * Trip.BossCount + (Rule("ScenicRoute") ? .1f * FMath::CountBits64(uint64(Trip.SeenZones)) : 0.f);
	Load.Power.Harder = Harder;
	Load.Power.Faster = (Rule("SlipperyRoad") && Trip.Buggy->GetState().bDrifting ? 1.f + Load.Power.FireRate : 0.f) + Special.Faster() * (1.f + Load.Power.FireRate);
	Trip.CarInfo.RamDamage = RamDamage * TripSettings::RamPower * (1.f + .065f * (Trip.Rank - 1)) * (1.f + 5.f * Stunts.Snow) * (1.f + Harder + Sum("Ram")) * Special.Ram();
	const float Easy = (1.f - .8f * Stunts.Snow) * (Stunts.bRamming ? .3f : 1.f);
	Trip.CarInfo.RamSlowdown = RamSlowdown * Easy * (Trip.Buggy->GetState().bBoosting ? .3f : 1.f); // boost ploughs through a crowd
	 Trip.CarInfo.RamDamageTaken = RamTaken * Easy * TripSettings::RamDents;
	if (const float Size = Load.Power.CarSize * (1.f + .3f * Stunts.Snow); FMath::Abs(Size - SizeNow) > .02f) { SizeNow = Size; Trip.Buggy->SetSize(Size); }
	if (Rule("LowGravity")) { FMapForces F = Trip.Buggy->GetMapForces(); F.AirGravity *= .55f; Trip.Buggy->SetPlace(F); }

	// ---- challenges
	if ((NextLook -= Dt) <= 0.f)
	{
		NextLook = .5f;
		for (int32 i = 0; i < Sets.Real.Num(); ++i) Best(FName(*(TEXT("Set@") + FTripSets::All()[i].Name.ToString())), float(Sets.Real[i]));
		if (FTripGoal Goal; FTripBook::Get().Look(Counted, Goal))
		{
			Trip.Say(Goal.Title + (TripSettings::bChallenges ? TEXT("!   /   ") + Goal.Opens : FString(TEXT("!   /   Challenge done"))), true);
			Trip.Noise2D("TripGoal");
			Trip.Effects->Confetti(At + FVector(0, 0, 150), 40);
		}
	}
}

void FTripMeta::Deliver(ARoadTrip& Trip)
{
	static constexpr float At[] = { 180.f, 480.f, 780.f };
	const int32 Ordered = FMath::Min(FMath::RoundToInt(Shop.FindRef("Delivery")), int32(UE_ARRAY_COUNT(At)));
	const float Clock = Trip.News.RoundSeconds;
	if (Delivered >= Ordered || Clock < At[Delivered] || Trip.Journey.IsBetween()) return;
	// A trip that goes on after a break has had the earlier ones already.
	if (++Delivered; Clock > At[Delivered - 1] + 20.f) return;
	const FVector2f P = Trip.Ahead(30.f, 0.f);
	Trip.Chests->Drop(FVector(P.X, P.Y, Trip.FloorAt(P)), false, 0.f, true);
	Trip.Say(TEXT("Your mail order is here!   /   Sign for it with the bumper"), true);
	Trip.Noise2D("TripMail");
}

// ---------------------------------------------------------------- cards

FString FTripMeta::Heading() const
{
	switch (Now)
	{
	case ETripPick::Level: return TEXT("Level up!");
	case ETripPick::Chest: return Deck.Num() >= 5 ? TEXT("Jackpot!") : Deck.Num() >= 3 ? TEXT("A full chest!") : TEXT("Treasure!");
	case ETripPick::Rule: return TEXT("Boss down! Change the rules");
	case ETripPick::Merge: return TEXT("Merge weapons?");
	case ETripPick::Lap: return TripLaps::Heading();
	case ETripPick::None: break;
	}
	return FString();
}

FTripCard FTripMeta::Card(const ARoadTrip& Trip, const FOffer& O) const
{
	const FLoadout& Load = Trip.Weapons->Load;
	FTripCard C;
	C.Name = O.Name; C.Kind = O.bEffect ? ETripCard::Effect : ETripCard::Weapon; C.Offer = O;
	C.Title = TripCards::Title(Load, O.Name); C.What = TripCards::What(Load, O.Name);
	C.Rarity = O.Rarity; C.Level = O.To; C.From = O.From; C.bEvolves = O.bEvolves;
	const FString Word = TripCards::KindName(C.Kind);
	C.Detail = O.From ? FString::Printf(TEXT("%s, level %d"), *Word, O.To) : TEXT("New ") + Word.ToLower() + (O.To > 1 ? FString::Printf(TEXT(", level %d"), O.To) : FString());
	if (!O.bEffect && O.From) if (const FString& New = FGameData::Get().Weapon(O.Name, O.To).New; !New.IsEmpty()) C.What = New;
	if (O.bEvolves)
	{
		C.Detail = TEXT("Learns its trick now");
		if (const FEvolution* E = FLoadout::Evolution(O.Evolves)) { C.GoesWith = E->DisplayName; C.What = O.bEffect ? TripCards::Title(Load, O.Evolves) + TEXT(": ") + E->What : E->What; }
	}
	else if (!O.Evolves.IsNone() && O.bEffect) C.GoesWith = TEXT("Gives ") + TripCards::Title(Load, O.Evolves) + TEXT(" its trick");
	else if (!O.Evolves.IsNone() && !O.Key.IsNone()) C.GoesWith = (Load.EffectLevel(O.Key) ? TEXT("Trick at level 5, with ") : TEXT("Its trick needs ")) + TripCards::Title(Load, O.Key);
	if (const FString Recipe = O.From || O.bEffect ? FString() : TripRecipes::ForCard(O.Name); !Recipe.IsEmpty()) C.Detail = Recipe;
	return C;
}

FTripCard FTripMeta::Card(const FTripPart& P) const
{
	FTripCard C;
	C.Name = P.Name; C.Kind = P.Kind; C.Title = P.Title; C.What = P.What; C.Rarity = P.Rarity;
	const FString Word = TripCards::KindName(P.Kind);
	if (P.Kind == ETripCard::Stunt) { C.From = Stunt(P.Name); C.Level = C.From + 1; C.Detail = C.From ? FString::Printf(TEXT("%s, level %d"), *Word, C.Level) : FString(TEXT("New stunt")); if (C.From) C.What = P.What + TEXT(". Now bigger and stronger"); }
	else if (P.Kind == ETripCard::Souvenir) { C.From = Souvenir(P.Name); C.Level = C.From + 1; C.Detail = C.From ? FString::Printf(TEXT("%s, your %s"), *Word, *Nth(C.Level)) : Word; }
	else C.Detail = Word;
	if (const FString Recipe = TripRecipes::ForCard(P.Name); !Recipe.IsEmpty()) C.Detail = Recipe;
	return C;
}

/** A stunt the car doesn't have yet, or the next level of one it has. */
bool FTripMeta::FindStunt(ARoadTrip& Trip, FTripCard& To, TConstArrayView<FName> NotThese, bool bOwnedOnly)
{
	TArray<const FTripPart*> Pool;
	for (const FTripPart& P : TripCards::All())
	{
		if (P.Kind != ETripCard::Stunt || Out.Contains(P.Name) || NotThese.Contains(P.Name)) continue;
		const int32 L = Stunt(P.Name);
		if (L ? L < StuntLevels : !bOwnedOnly && Stunted.Num() < StuntPlaces() && Allowed(P.Name)) { Pool.Add(&P); if (L) Pool.Add(&P); }
	}
	if (Pool.IsEmpty()) return false;
	To = Card(*Pool[Dice.RandHelper(Pool.Num())]);
	if (To.Level < StuntLevels && Dice.FRand() < .12f + .3f * (Trip.Weapons->Power().Luck + TripSettings::CardLuck)) { ++To.Level; To.Rarity = 1; To.Detail = FString::Printf(TEXT("Stunt, level %d"), To.Level); }
	return true;
}

void FTripMeta::Lift(const ARoadTrip& Trip, FOffer& O) const
{
	if (O.From || O.bEffect) return;
	// Somebody new late in the trip has to keep up with the others.
	O.To = FMath::Max(O.To, FMath::Min(1 + FMath::Max(Trip.Rank - 12, 0) / 5 + Skills.FindRef(O.Name), 4));
}

float FTripMeta::Known(const FSurfer& S) const
{
	return (Targets.Num() && Targets.Contains(S.Info->Name) ? 1.f + FTripBook::TargetMore : 1.f) * (S.Info->bBoss ? 1.f + Sum("BossDamage") : 1.f);
}

void FTripMeta::DealLevel(ARoadTrip& Trip, TConstArrayView<FName> NotThese)
{
	const FLoadout& Load = Trip.Weapons->Load;
	const float Luck = Load.Power.Luck;
	const int32 Want = FMath::RoundToInt(FGameData::Get().Rule("LootChoices")) + int32(Trip.Rank - 1 <= FMath::RoundToInt(Shop.FindRef("FirstCards"))) + (Dice.FRand() < FMath::Min(Luck * .4f, .6f) ? 1 : 0);
	Deck.Reset();
	for (FOffer O : Load.Roll(Dice, TripSettings::CardLuck, false, MAX_int32, NotThese, Want))
	{
		if (const int32 Was = O.To; Lift(Trip, O), O.To != Was) Load.Describe(O);
		Deck.Add(Card(Trip, O));
	}
	const auto Has = [this](FName N) { return Deck.ContainsByPredicate([N](const FTripCard& C) { return C.Name == N; }); };
	const auto Instead = [this, Want](const FTripCard& C, int32 At) { if (Deck.IsValidIndex(At) && Deck.Num() >= Want) Deck[At] = C; else Deck.Add(C); };

	// The first picks show what this mode is about: a way of driving, then an effect that rewards one.
	FTripCard Extra;
	const bool bSure = Trip.Rank == 2 || Trip.Rank == 4;
	if ((bSure || Dice.FRand() < TripSettings::StuntShare * (Stunted.Num() < StuntPlaces() ? .45f : .3f)) && FindStunt(Trip, Extra, NotThese)) Instead(Extra, Dice.RandHelper(FMath::Max(Deck.Num(), 1)));
	if (Trip.Rank == 3)
	{
		static const FName Early[] = { "SpeedIsPower", "ShowOff", "GiantMode", "AirTime" };
		const FName N = Early[Dice.RandHelper(UE_ARRAY_COUNT(Early))];
		const TArray<FOffer> Can = Load.Possible();
		if (const FOffer* Found = Can.FindByPredicate([N](const FOffer& O) { return O.Name == N; }); Found && !Has(N) && !NotThese.Contains(N))
		{
			FOffer O = *Found; O.To = O.From + 1; Load.Describe(O);
			Instead(Card(Trip, O), 0);
		}
	}
	ForTheSet(Trip, NotThese);
	// A weapon at its last level goes on in gold, so there is something to choose until the end.
	for (int32 i = 0; i < Want; ++i)
	{
		if (Deck.IsValidIndex(i) && (Deck[i].bEvolves || Dice.FRand() >= TripSettings::GoldShare + Sum("GoldShare"))) continue;
		FTripCard Gold;
		if (FindGold(Trip, Gold, NotThese)) { if (Deck.IsValidIndex(i)) Deck[i] = Gold; else Deck.Add(Gold); }
	}
	// Whatever was put aside last time.
	const bool bStays = !Trip.Pocket.IsNone() && NotThese.Contains(Trip.Pocket); // put aside just now, and the other cards are dealt again
	if (!Trip.Pocket.IsNone() && !bStays && !Has(Trip.Pocket))
	{
		const FName N = Trip.Pocket;
		const TArray<FOffer> Can = Load.Possible();
		if (const FTripPart* P = Out.Contains(N) ? nullptr : TripCards::Find(N))
		{
			const int32 L = Stunt(N);
			if (P->Kind != ETripCard::Stunt || (L ? L < StuntLevels : Stunted.Num() < StuntPlaces())) Instead(Card(*P), Deck.Num() - 1);
		}
		else if (const FOffer* Found = Can.FindByPredicate([N](const FOffer& O) { return O.Name == N; }))
		{
			FOffer O = *Found; O.To = O.From + 1; Lift(Trip, O); Load.Describe(O);
			Instead(Card(Trip, O), Deck.Num() - 1);
		}
	}
	if (!bStays) { FromPocket = Trip.Pocket; Trip.Pocket = NAME_None; }
	// When the car is full: souvenirs to choose from and small things, neither with an end, so a level is never for nothing.
	if (Deck.Num() < 3)
	{
		TArray<const FTripPart*> Pool;
		for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::TuneUp) Pool.Add(&P);
		for (int32 Try = 0; Deck.Num() < 3 && Try < 30; ++Try)
		{
			const FTripPart* P = Dice.FRand() < .6f ? RandomSouvenir(Luck, false) : Pool.Num() ? Pool[Dice.RandHelper(Pool.Num())] : nullptr;
			if (P && !Has(P->Name) && !NotThese.Contains(P->Name)) Deck.Add(Card(*P));
		}
	}
}

const FTripPart* FTripMeta::RandomSouvenir(float Luck, bool bRare)
{
	// Luck stops counting somewhere. Without an end, lucky pennies brought more pennies, and every chest was the one rare thing a new garage has.
	const float L = FMath::Min(Luck, TripSettings::MostLuck), Gold = .06f + .1f * L, Rest = .28f + .2f * L;
	const float Shares[3] = { bRare ? 0.f : 1.f - Gold - Rest, bRare ? 1.f - Gold : Rest, Gold };
	TArray<const FTripPart*> Any; int32 Of[3] = {};
	for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir && Allowed(P.Name)) { Any.Add(&P); ++Of[FMath::Clamp(P.Rarity, 0, 2)]; }
	// What is on the car several times already comes up less and less often.
	TArray<float> Weights; float All = 0.f;
	for (const FTripPart* P : Any) { const int32 R = FMath::Clamp(P->Rarity, 0, 2); All += Weights.Add_GetRef(Shares[R] / Of[R] / (1.f + Souvenir(P->Name))); }
	float X = Dice.FRand() * All;
	for (int32 i = 0; i < Any.Num(); ++i) if (Weights[i] > 0.f && (X -= Weights[i]) <= 0.f) return Any[i];
	return Any.Num() ? Any.Last() : nullptr;
}

/** A chest has one prize, sometimes three, rarely five. Most are souvenirs, and the others make something better that is on the car already. */
void FTripMeta::OpenChest(ARoadTrip& Trip)
{
	FLoadout& Load = Trip.Weapons->Load;
	const bool bGold = Trip.Chests->IsGold();
	const float Luck = Load.Power.Luck + (bGold ? .5f : 0.f), X = Dice.FRand();
	const int32 Many = FMath::Min((X < .02f + .05f * Luck ? 5 : X < .14f + .16f * Luck ? 3 : 1) + (Rule("TollRoad") ? 1 : 0) + TripSettings::Prizes - 1, 5);
	Deck.Reset();
	for (int32 i = 0; i < Many; ++i)
	{
		FTripCard C;
		bool bFound = false;
		if (Dice.FRand() < .4f)
		{
			TArray<FOffer> Mine = Load.Possible();
			Mine.RemoveAll([](const FOffer& O) { return O.From == 0; });
			if (Mine.Num() && Dice.FRand() < .8f)
			{
				FOffer O = Mine[Dice.RandHelper(Mine.Num())];
				O.To = O.From + 1; Load.Describe(O);
				C = Card(Trip, O); bFound = true;
			}
			else bFound = FindStunt(Trip, C, {}, true);
		}
		if (!bFound)
		{
			const FTripPart* P = RandomSouvenir(Luck, bGold && i == 0);
			if (!P) break;
			C = Card(*P);
		}
		Apply(Trip, C); // at once, so the next prize knows about it
		Deck.Add(C);
	}
}

void FTripMeta::Deal(ARoadTrip& Trip, ETripPick What)
{
	const FLoadout& Load = Trip.Weapons->Load;
	++Dealt; Threw = INDEX_NONE;
	Deck.Reset();
	const TArray<FName>& Asks = Trip.Chests->Asks();
	if (!Asks.IsEmpty())
	{
		Now = ETripPick::Merge;
		for (int32 i = 0; i < FMath::Min(Asks.Num(), 3); ++i)
		{
			FTripCard C; C.Name = Asks[i]; C.Kind = ETripCard::Merge; C.Title = TripCards::Title(Load, Asks[i]); C.What = TripCards::What(Load, Asks[i]); C.Rarity = 2;
			if (const FRecipe* R = Load.Recipe(Asks[i])) C.Detail = TripCards::Title(Load, R->Weapon1) + TEXT(" and ") + TripCards::Title(Load, R->Weapon2);
			Deck.Add(C);
		}
		FTripCard Keep; Keep.Kind = ETripCard::Keep; Keep.Title = TEXT("Keep both"); Keep.What = TEXT("Leave them as two weapons for now"); Keep.Detail = TEXT("Ask me later");
		Deck.Add(Keep);
		return;
	}
	Now = What;
	if (What == ETripPick::Lap)
	{
		TripLaps::Deal(Trip, Deck);
		if (Deck.Num()) return;
		Now = ETripPick::Level;
	}
	if (What == ETripPick::Rule)
	{
		TArray<const FTripPart*> Pool;
		for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Rule && !Rule(P.Name) && Allowed(P.Name)) Pool.Add(&P);
		while (Deck.Num() < 3 && Pool.Num()) { const int32 i = Dice.RandHelper(Pool.Num()); Deck.Add(Card(*Pool[i])); Pool.RemoveAt(i); }
		RulesOwed = FMath::Max(RulesOwed - 1, 0);
		if (Deck.Num()) return;
		Now = ETripPick::Level; // all of them are in force
	}
	if (What == ETripPick::Chest)
	{
		OpenChest(Trip);
		if (Deck.Num()) return;
		Now = ETripPick::Level; // nothing was in it, so it is worth a level's pick
	}
	DealLevel(Trip, {});
}

void FTripMeta::Apply(ARoadTrip& Trip, const FTripCard& C)
{
	Taken.Add(FString::Printf(TEXT("%d %s %d"), int32(Trip.News.RoundSeconds), *C.Name.ToString(), C.Level));
	if (C.Kind == ETripCard::Lap) { TripLaps::Paid(); TripLaps::Take(Trip, C); return; }
	if (C.Kind != ETripCard::Gold) Have(C.Name);
	if (C.Kind == ETripCard::Gold) { GiveGold(Trip, C.Name, C.Way); return; }
	if (C.Kind == ETripCard::Weapon || C.Kind == ETripCard::Effect)
	{
		Trip.Weapons->Load.Take(C.Offer);
		if (C.Kind == ETripCard::Effect) Trip.Weapons->Refresh(); else Trip.Weapons->Welcome(C.Name);
		return;
	}
	Give(Trip, C.Name, C.Kind == ETripCard::Stunt ? C.Level - C.From : 1);
}

/** How many more times a souvenir lets somebody ask for new cards. */
static int32 RollsOf(const FTripPart& P) { return FMath::RoundToInt((P.Stat == "Rolls" ? P.Value : 0.f) + (P.Stat2 == "Rolls" ? P.Value2 : 0.f)); }

/** Also for F1: one more of whatever this is. */
void FTripMeta::Give(ARoadTrip& Trip, FName Name, int32 Many)
{
	const FTripPart* P = TripCards::Find(Name);
	if (!P) return;
	if (P->Kind == ETripCard::Stunt)
	{
		const int32 L = Stunt(Name);
		if (L >= StuntLevels || (!L && Stunted.Num() >= StuntPlaces())) return;
		Add(Stunted, Name, FMath::Min(Many, StuntLevels - L));
	}
	else if (P->Kind == ETripCard::Souvenir)
	{
		Add(Souvenirs, Name, Many); Count("Souvenirs", float(Many));
		Rolls += RollsOf(*P) * Many;
	}
	else if (P->Kind == ETripCard::Rule) { if (!Rule(Name)) Add(Rules, Name, 1); }
	else { Add(TuneUps, Name, Many); if (Name == "TuneHealth") Trip.HealCar(Trip.MaxHealth * .25f); }
	AddUp(Trip);
}

bool FTripMeta::Take(ARoadTrip& Trip, int32 Index)
{
	if (!Deck.IsValidIndex(Index)) return false;
	Took = Index;
	if (Now == ETripPick::Chest) return true; // yours since the lid opened
	const FTripCard C = Deck[Index];
	Apply(Trip, C);
	Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0, 0, 160), C.bEvolves || C.Kind == ETripCard::Rule ? 90 : 24);
	return true;
}

bool FTripMeta::Roll(ARoadTrip& Trip)
{
	if (!CanRoll()) return false;
	--Rolls;
	++Dealt; Took = Threw = INDEX_NONE;
	TArray<FName> Were;
	for (const FTripCard& C : Deck) Were.Add(C.Name);
	DealLevel(Trip, Were);
	return true;
}

bool FTripMeta::CanRoll() const { return Now == ETripPick::Level && RollsLeft() > 0; }
/** Bosses and keys go on giving them, but with this rule nobody may use any. */
int32 FTripMeta::RollsLeft() const { return TripDares::HasRule("NoRolls") ? 0 : Rolls; }
int32 FTripMeta::ThrowsLeft() const { return TripDares::HasRule("NoRolls") ? 0 : Throws; }

bool FTripMeta::CanThrow(int32 Index) const
{
	return Now == ETripPick::Level && ThrowsLeft() > 0 && Deck.Num() > 1 && Deck.IsValidIndex(Index) && Deck[Index].Kind != ETripCard::TuneUp && Deck[Index].Kind != ETripCard::Souvenir && Deck[Index].Kind != ETripCard::Gold;
}

/** Never again in this trip. What the car has of it already stays. */
bool FTripMeta::Throw(ARoadTrip& Trip, int32 Index)
{
	if (!CanThrow(Index)) return false;
	--Throws;
	++Dealt; Took = INDEX_NONE; Threw = Index;
	const FTripCard Gone = Deck[Index];
	FLoadout& Load = Trip.Weapons->Load;
	if (Trip.Pocket == Gone.Name) Trip.Pocket = NAME_None;
	if (Gone.Kind == ETripCard::Stunt) Out.Add(Gone.Name); else Load.ThrownOut.Add(Gone.Name);
	TArray<FName> Here_;
	for (const FTripCard& C : Deck) Here_.Add(C.Name);
	const TArray<FOffer> New = Load.Roll(Dice, 0.f, false, MAX_int32, Here_, 1);
	if (New.Num() && !Here_.Contains(New[0].Name)) { FOffer O = New[0]; Lift(Trip, O); Load.Describe(O); Deck[Index] = Card(Trip, O); } else Deck.RemoveAt(Index);
	for (FTripCard& C : Deck) if (C.Kind == ETripCard::Weapon || C.Kind == ETripCard::Effect) { FOffer O = C.Offer; Load.Describe(O); C = Card(Trip, O); }
	return true;
}
