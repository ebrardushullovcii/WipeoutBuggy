#include "TripSave.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "SafeFile.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripGround.h"
#include "TripLadders.h"

namespace
{
	/** Goes up when an older trip can't go on any more. */
	constexpr int32 Kind = 1;

	struct FGoing
	{
		FSafeFile File{ TEXT("RoadTripGoing"), FSafeFile::IsTest() };
		TSharedPtr<FJsonObject> Held;
		FGoing()
		{
			FSafeFile::EFound Found;
			const TSharedRef<FJsonObject> Read = File.Load(Found);
			int32 Is = 0;
			if (Read->TryGetNumberField(TEXT("kind"), Is) && Is == Kind) Held = Read;
		}
		/** Once, for the next trip: FTripSave::GoOnFrom. */
		TSharedPtr<FJsonObject> Next;
		static FGoing& Get() { static FGoing Only; return Only; }
	};

	using FJson = FJsonObject;
	float Num(const FJson& O, const TCHAR* Of, float Or = 0.f) { double V = Or; return O.TryGetNumberField(Of, V) ? float(V) : Or; }
	int32 Whole(const FJson& O, const TCHAR* Of, int32 Or = 0) { int32 V = Or; return O.TryGetNumberField(Of, V) ? V : Or; }
	bool Flag(const FJson& O, const TCHAR* Of) { bool V = false; return O.TryGetBoolField(Of, V) && V; }
	FName Word(const FJson& O, const TCHAR* Of) { FString V; return O.TryGetStringField(Of, V) && !V.IsEmpty() ? FName(*V) : NAME_None; }
	void Put(FJson& O, const TCHAR* Of, FName V) { O.SetStringField(Of, V.ToString()); }

	void Put(FJson& O, const TCHAR* Of, const TArray<FName>& All)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FName N : All) Out.Add(MakeShared<FJsonValueString>(N.ToString()));
		O.SetArrayField(Of, Out);
	}
	TArray<FName> Words(const FJson& O, const TCHAR* Of)
	{
		TArray<FName> Out;
		const TArray<TSharedPtr<FJsonValue>>* All = nullptr;
		FString S;
		if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetString(S) && !S.IsEmpty()) Out.Add(FName(*S));
		return Out;
	}
	TArray<FName> Sorted(const TSet<FName>& All) { TArray<FName> Out = All.Array(); Out.Sort([](const FName& A, const FName& B) { return A.ToString() < B.ToString(); }); return Out; }
	void Put(FJson& O, const TCHAR* Of, const TArray<int32>& All)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const int32 N : All) Out.Add(MakeShared<FJsonValueNumber>(N));
		O.SetArrayField(Of, Out);
	}
	TArray<int32> Wholes(const FJson& O, const TCHAR* Of)
	{
		TArray<int32> Out;
		const TArray<TSharedPtr<FJsonValue>>* All = nullptr;
		double N = 0.;
		if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetNumber(N)) Out.Add(int32(N));
		return Out;
	}

	template<class T> void PutMap(FJson& O, const TCHAR* Of, const TMap<FName, T>& All)
	{
		const auto Out = MakeShared<FJsonObject>();
		for (const auto& P : All) Out->SetNumberField(P.Key.ToString(), double(P.Value));
		O.SetObjectField(Of, Out);
	}
	template<class T> TMap<FName, T> Map(const FJson& O, const TCHAR* Of)
	{
		TMap<FName, T> Out;
		const TSharedPtr<FJsonObject>* In = nullptr;
		double V = 0.;
		if (O.TryGetObjectField(Of, In)) for (const auto& P : (*In)->Values) if (P.Value.IsValid() && P.Value->TryGetNumber(V)) Out.Add(FName(*FString(P.Key)), T(V));
		return Out;
	}

	void PutRows(FJson& O, const TCHAR* Of, TFunctionRef<void(TFunctionRef<void(const TSharedRef<FJsonObject>&)>)> Each)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		Each([&Out](const TSharedRef<FJsonObject>& Row) { Out.Add(MakeShared<FJsonValueObject>(Row)); });
		O.SetArrayField(Of, Out);
	}
	void Rows(const FJson& O, const TCHAR* Of, TFunctionRef<void(const FJson&)> Do)
	{
		const TArray<TSharedPtr<FJsonValue>>* All = nullptr;
		const TSharedPtr<FJsonObject>* One = nullptr;
		if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetObject(One)) Do(**One);
	}

	void PutHas(FJson& O, const TCHAR* Of, const TArray<FTripHas>& All)
	{
		PutRows(O, Of, [&All](TFunctionRef<void(const TSharedRef<FJsonObject>&)> Add) { for (const FTripHas& H : All) { const auto Row = MakeShared<FJsonObject>(); Put(*Row, TEXT("name"), H.Name); Row->SetNumberField(TEXT("count"), H.Count); Add(Row); } });
	}
	TArray<FTripHas> Has_(const FJson& O, const TCHAR* Of)
	{
		TArray<FTripHas> Out;
		Rows(O, Of, [&Out](const FJson& Row) { if (const FName N = Word(Row, TEXT("name")); TripCards::Find(N)) Out.Add({ N, FMath::Max(Whole(Row, TEXT("count"), 1), 1) }); });
		return Out;
	}

	void PutCarried(FJson& O, const TCHAR* Of, const TArray<FCarried>& All)
	{
		PutRows(O, Of, [&All](TFunctionRef<void(const TSharedRef<FJsonObject>&)> Add)
		{
			for (const FCarried& C : All) { const auto Row = MakeShared<FJsonObject>(); Put(*Row, TEXT("name"), C.Name); Row->SetNumberField(TEXT("level"), C.Level); Row->SetBoolField(TEXT("evolved"), C.bEvolved); Add(Row); }
		});
	}
	TArray<FCarried> Carried(const FJson& O, const TCHAR* Of, TFunctionRef<int32(FName)> Most)
	{
		TArray<FCarried> Out;
		Rows(O, Of, [&](const FJson& Row)
		{
			FCarried C;
			C.Name = Word(Row, TEXT("name"));
			const int32 Top = Most(C.Name);
			if (Top < 1) return;
			C.Level = FMath::Clamp(Whole(Row, TEXT("level"), 1), 1, Top);
			C.bEvolved = Flag(Row, TEXT("evolved"));
			Out.Add(C);
		});
		return Out;
	}
}

TSharedRef<FJsonObject> FTripSave::Picture(const ARoadTrip& R)
{
	const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
	FJsonObject& O = *Out;
	const FTripMeta& M = R.Meta;
	const FTripJourney& J = R.Journey;
	const TArray<FLandZone>& Zones = R.Land->AllZones();
	// Left in front of cards: what they were for comes again, so nobody loses a level or a chest.
	const ETripPick Up = R.Chests->IsPicking() ? R.Wanted : ETripPick::None;
	const bool bLevelUp = Up == ETripPick::Level && R.Rank > 1;
	O.SetNumberField(TEXT("kind"), Kind);
	O.SetNumberField(TEXT("seed"), R.RoundSeed); O.SetNumberField(TEXT("moves"), R.Moves);
	::Put(O, TEXT("car"), R.Setup.Car); ::Put(O, TEXT("driver"), R.Setup.Driver);
	::Put(O, TEXT("route"), J.Route.Name); ::Put(O, TEXT("level"), J.Level.Name);
	::Put(O, TEXT("land"), Zones[FMath::Clamp(R.Land->MainLand(), 0, Zones.Num() - 1)].Name);
	// The way so far
	::Put(O, TEXT("lands"), J.Lands);
	O.SetNumberField(TEXT("stretch"), J.StretchNow); O.SetBoolField(TEXT("crowded"), J.bCrowded);
	O.SetBoolField(TEXT("exits"), J.Exits.Num() > 0 || J.OpenIn >= 0.f || (J.IsBetween() && !J.bMoved));
	O.SetNumberField(TEXT("seenLands"), R.SeenZones);
	// The clock and the numbers
	O.SetNumberField(TEXT("seconds"), R.News.ExactSeconds);
	O.SetNumberField(TEXT("rank"), R.Rank - bLevelUp); O.SetNumberField(TEXT("xp"), R.Xp + (bLevelUp ? R.LevelCost : 0)); ::Put(O, TEXT("pocket"), bLevelUp && R.Pocket.IsNone() ? R.Meta.FromPocket : R.Pocket); O.SetNumberField(TEXT("travelXp"), R.TravelXp);
	O.SetNumberField(TEXT("health"), R.Health / FMath::Max(R.MaxHealth, 1.f));
	O.SetNumberField(TEXT("bosses"), R.BossCount); O.SetNumberField(TEXT("lastBoss"), R.LastBoss); O.SetBoolField(TEXT("won"), R.bWonTrip);
	O.SetNumberField(TEXT("kills"), R.News.Kills); O.SetNumberField(TEXT("rammed"), R.News.Rammed); O.SetNumberField(TEXT("earned"), R.News.XpEarned);
	O.SetNumberField(TEXT("stars"), R.News.DropsTaken); O.SetNumberField(TEXT("peak"), R.News.Peak);
	PutMap(O, TEXT("doneBy"), R.News.DoneBy);
	// What lies there and nobody has opened yet (an open chest screen was already applied when the lid opened).
	int32 Plain = FMath::Max(R.Chests->Incoming, 0), Gold = 0;
	for (const FChest& C : R.Chests->Boxes) if (!C.bLeaving) ++(C.bGold ? Gold : Plain);
	// On the way to the next land: what comes along, and what the exit had promised.
	if (J.IsBetween() && J.bMoved)
	{
		Plain += FMath::Min(J.Chests, 6); Gold += FMath::Min(J.GoldChests, 4) + (J.Next.Perk == ETripPerk::Chest);
		if (J.Next.Perk == ETripPerk::Repair) O.SetNumberField(TEXT("health"), 1.);
		if (J.Next.Perk == ETripPerk::Stars) O.SetNumberField(TEXT("xp"), FMath::Max(R.Xp, R.Need()));
	}
	// A merge asks before the chest is dealt.
	if (Up == ETripPick::Chest && M.About() == ETripPick::Merge) ++(R.Chests->IsGold() ? Gold : Plain);
	O.SetNumberField(TEXT("opened"), R.Chests->Opened); O.SetNumberField(TEXT("chests"), Plain); O.SetNumberField(TEXT("goldChests"), Gold);
	// The car
	const FLoadout& Load = R.Weapons->Load;
	PutCarried(O, TEXT("weapons"), Load.Weapons); PutCarried(O, TEXT("effects"), Load.Effects);
	::Put(O, TEXT("merged"), Sorted(Load.Merged)); ::Put(O, TEXT("thrownOut"), Sorted(Load.ThrownOut));
	PutRows(O, TEXT("own"), [&Load](TFunctionRef<void(const TSharedRef<FJsonObject>&)> Add)
	{
		for (const auto& P : Load.Own)
		{
			const auto Row = MakeShared<FJsonObject>();
			::Put(*Row, TEXT("name"), P.Key);
			Row->SetNumberField(TEXT("damage"), P.Value.Damage); Row->SetNumberField(TEXT("area"), P.Value.Area); Row->SetNumberField(TEXT("rate"), P.Value.Rate); Row->SetNumberField(TEXT("count"), P.Value.Count);
			Add(Row);
		}
	});
	PutHas(O, TEXT("stunts"), M.Stunted); PutHas(O, TEXT("souvenirs"), M.Souvenirs); PutHas(O, TEXT("rules"), M.Rules); PutHas(O, TEXT("tuneUps"), M.TuneUps);
	PutMap(O, TEXT("golds"), M.Golds); PutMap(O, TEXT("counted"), M.Counted); PutMap(O, TEXT("paid"), FTripBook::Get().PaidSoFar());
	::Put(O, TEXT("out"), Sorted(M.Out)); ::Put(O, TEXT("evolvedOnes"), Sorted(M.Evolved));
	O.SetNumberField(TEXT("rolls"), M.Rolls); O.SetNumberField(TEXT("throws"), M.Throws); O.SetNumberField(TEXT("rulesOwed"), M.RulesOwed + (M.About() == ETripPick::Rule ? 1 : 0));
	::Put(O, TEXT("gun"), M.PickedGun); ::Put(O, TEXT("badge"), M.Badge);
	O.SetNumberField(TEXT("special"), M.Special.Charge); O.SetNumberField(TEXT("specials"), M.Special.Used);
	TripExtras::Keep(O);
	O.SetNumberField(TEXT("jobs"), R.Jobs.Done); O.SetNumberField(TEXT("jobsFailed"), R.Jobs.Failed);
	// Who has been here, and how far it is after the win. A boss who is here right now comes again unless already in his second half.
	TArray<FName> Met = R.Foes.Met;
	for (const FTripBoss& B : R.Foes.Alive) if (const FSurfer* S = R.Surfers->Find(B.Id)) if (!B.SecondHalf.bActive) Met.Remove(S->Info->Name);
	::Put(O, TEXT("met"), Met); ::Put(O, TEXT("coming"), R.Foes.Coming);
	::Put(O, TEXT("minutes"), R.Foes.Played.Array()); ::Put(O, TEXT("told"), Sorted(R.Foes.Told));
	PutMap(O, TEXT("curses"), R.Foes.Curses); PutMap(O, TEXT("cursesIn"), R.Foes.CurseIn);
	O.SetNumberField(TEXT("wonAt"), R.Foes.WonAt); O.SetNumberField(TEXT("lateMinutes"), R.Foes.LateMinutes);
	FTripSecondHalf::Keep(R, O);
	return Out;
}

bool FTripSave::Keep(const ARoadTrip& R)
{
	if (!bOn || !R.Land || !R.Weapons || !R.Chests || !R.Surfers || R.News.RoundSeconds < Shortest || R.IsOver() || R.bAtFinish) return false;
	FGoing& G = FGoing::Get();
	G.Held = Picture(R);
	return G.File.Save(G.Held.ToSharedRef());
}

void FTripSave::KeepIfSoon(const ARoadTrip& R) { if (bSoon && R.News.RoundSeconds >= Shortest && !R.Journey.IsBetween()) { bSoon = false; Keep(R); } }

bool FTripSave::Has()
{
	const TSharedPtr<FJsonObject>& O = FGoing::Get().Held;
	if (!bOn || !O) return false;
	const FGameData& D = FGameData::Get();
	return D.Table(TEXT("cars")).Find(Word(*O, TEXT("car"))) && D.Table(TEXT("drivers")).Find(Word(*O, TEXT("driver"))) && TripRoutes::Route(Word(*O, TEXT("route"))).Name == Word(*O, TEXT("route"));
}

void FTripSave::GoOnFrom(const TSharedRef<FJsonObject>& From) { PayOut(); FGoing::Get().Next = From; }

TSharedPtr<FJsonObject> FTripSave::Take()
{
	if (const TSharedPtr<FJsonObject> Next = MoveTemp(FGoing::Get().Next)) { FGoing::Get().Next.Reset(); bGoesOn = false; return Next; }
	const bool bWants = bGoesOn && Has();
	bGoesOn = false;
	return bWants ? FGoing::Get().Held : nullptr;
}

void FTripSave::Forget()
{
	FGoing& G = FGoing::Get();
	if (!G.Held) return;
	G.Held.Reset();
	G.File.Save(MakeShared<FJsonObject>());
}

FName FTripSave::WaitingDare()
{
	const TSharedPtr<FJsonObject>& O = FGoing::Get().Held;
	const TSharedPtr<FJsonObject>* Extras = nullptr; const TSharedPtr<FJsonObject>* Dares = nullptr;
	return O && O->TryGetObjectField(TEXT("extras"), Extras) && (*Extras)->TryGetObjectField(TEXT("Dares"), Dares) ? Word(**Dares, TEXT("dare")) : FName();
}

void FTripSave::PayOut()
{
	const TSharedPtr<FJsonObject> O = FGoing::Get().Held;
	if (!O) return;
	FTripBook& Book = FTripBook::Get();
	const TMap<FName, float> Counted = Map<float>(*O, TEXT("counted")), Before = Map<float>(*O, TEXT("paid"));
	Book.Resume(Before);
	TripLadders::Settle(); // the steps of the ladders are paid with this
	Book.Finish(Counted, Word(*O, TEXT("car")), Word(*O, TEXT("driver")), Flag(*O, TEXT("won")));
	Book.Begin();
	Forget();
}

FTripSave::FWaits FTripSave::Waits()
{
	FWaits W;
	const TSharedPtr<FJsonObject>& O = FGoing::Get().Held;
	if (!O) return W;
	W.Route = Word(*O, TEXT("route")); W.Level = Word(*O, TEXT("level")); W.Car = Word(*O, TEXT("car")); W.Driver = Word(*O, TEXT("driver")); W.Land = Word(*O, TEXT("land"));
	W.Seconds = Num(*O, TEXT("seconds")); W.Rank = Whole(*O, TEXT("rank"), 1); W.Bosses = Whole(*O, TEXT("bosses")); W.bWon = Flag(*O, TEXT("won"));
	Rows(*O, TEXT("weapons"), [&W](const FJsonObject& Row) { W.Weapons.Add(Word(Row, TEXT("name"))); });
	return W;
}

void FTripSave::Before(ARoadTrip& R, const FJsonObject& O, int32& Zone)
{
	// Before the trip asks what counts: a dare or a trip of the day goes on as what it is.
	{
		const TSharedPtr<FJsonObject>* Each = nullptr; const TSharedPtr<FJsonObject>* Own = nullptr; FString Dare;
		if (O.TryGetObjectField(TEXT("extras"), Each) && (*Each)->TryGetObjectField(TEXT("Dares"), Own)) (*Own)->TryGetStringField(TEXT("dare"), Dare);
		TripDares::Want(Dare.IsEmpty() ? NAME_None : FName(*Dare));
	}
	R.RoundSeed = Whole(O, TEXT("seed"), R.RoundSeed);
	R.Moves = Whole(O, TEXT("moves"));
	// Not the same people in the same places again.
	R.Dice.Initialize(R.RoundSeed * 17 + Whole(O, TEXT("seconds")));
	R.Setup.Car = Word(O, TEXT("car")); R.Setup.Driver = Word(O, TEXT("driver"));
	R.Journey.Route = TripRoutes::Route(Word(O, TEXT("route")));
	R.Journey.Level = TripRoutes::Level(Word(O, TEXT("level")));
	const FName Land = Word(O, TEXT("land"));
	const TArray<FLandZone> Zones = FEndlessLand::ReadZones(TripSettings::bPair);
	if (const int32 At = Zones.IndexOfByPredicate([Land](const FLandZone& Z) { return Z.Name == Land; }); At >= 0) Zone = At;
}

void FTripSave::Put(ARoadTrip& R, const FJsonObject& O)
{
	FTripMeta& M = R.Meta;
	FTripJourney& J = R.Journey;
	FRoundNews& N = R.News;
	O.TryGetNumberField(TEXT("seconds"), N.ExactSeconds);
	N.RoundSeconds = float(N.ExactSeconds);
	R.WaveNow = 1 + int32(N.RoundSeconds / 60.f);
	R.LastMinute = int32(N.RoundSeconds / 60.f);
	N.Kills = Whole(O, TEXT("kills")); N.Rammed = Whole(O, TEXT("rammed")); N.XpEarned = Num(O, TEXT("earned")); N.DropsTaken = Whole(O, TEXT("stars")); N.Peak = Whole(O, TEXT("peak"));
	N.DoneBy = Map<float>(O, TEXT("doneBy"));
	R.Rank = FMath::Max(Whole(O, TEXT("rank"), 1), 1); R.TravelXp = Num(O, TEXT("travelXp")); R.Pocket = Word(O, TEXT("pocket"));
	R.BossCount = Whole(O, TEXT("bosses")); R.LastBoss = Num(O, TEXT("lastBoss")); R.bWonTrip = Flag(O, TEXT("won"));
	R.SeenZones = Whole(O, TEXT("seenLands"));
	R.NextRow = N.RoundSeconds + 12.f; R.NextPrize = N.RoundSeconds + 15.f;
	R.Chests->Opened = Whole(O, TEXT("opened"));

	J.Lands = Wholes(O, TEXT("lands")); J.Lands.RemoveAll([&R](int32 Z) { return !R.Land->AllZones().IsValidIndex(Z); });
	if (J.Lands.IsEmpty()) J.Lands.Add(R.Land->MainLand());
	J.StretchNow = Whole(O, TEXT("stretch")); J.bCrowded = Flag(O, TEXT("crowded")); J.BossesWas = R.BossCount;
	if (Flag(O, TEXT("exits"))) J.OpenIn = J.OpensAfter;

	FLoadout& Load = R.Weapons->Load;
	const TArray<FCarried> Guns = Carried(O, TEXT("weapons"), [&Load](FName W) { return Load.Weapon(W) ? FLoadout::MostWeaponLevel(W) : 0; });
	if (Guns.Num()) Load.Weapons = Guns;
	Load.Effects = Carried(O, TEXT("effects"), [&Load](FName E) { return Load.Effect(E) ? FMath::RoundToInt(FGameData::Get().Rule("EffectMaxLevel")) : 0; });
	for (TArray<FCarried>* List : { &Load.Weapons, &Load.Effects }) for (FCarried& C : *List) C.Since = Load.Clock - 60.;
	Load.Merged.Append(Words(O, TEXT("merged"))); Load.ThrownOut = TSet<FName>(); Load.ThrownOut.Append(Words(O, TEXT("thrownOut"))); // all of them: what stayed out of the trunk is in there as well
	Rows(O, TEXT("own"), [&Load](const FJsonObject& Row)
	{
		FOwnPower P;
		P.Damage = Num(Row, TEXT("damage")); P.Area = Num(Row, TEXT("area")); P.Rate = Num(Row, TEXT("rate")); P.Count = Whole(Row, TEXT("count"));
		if (const FName W = Word(Row, TEXT("name")); Load.Weapon(W)) Load.Own.Add(W, P);
	});
	M.Stunted = Has_(O, TEXT("stunts")); M.Souvenirs = Has_(O, TEXT("souvenirs")); M.Rules = Has_(O, TEXT("rules")); M.TuneUps = Has_(O, TEXT("tuneUps"));
	M.Golds = Map<int32>(O, TEXT("golds")); M.Counted = Map<float>(O, TEXT("counted"));
	FTripBook::Get().Resume(Map<float>(O, TEXT("paid")));
	M.Out.Append(Words(O, TEXT("out"))); M.Evolved.Append(Words(O, TEXT("evolvedOnes")));
	M.Rolls = Whole(O, TEXT("rolls")); M.Throws = Whole(O, TEXT("throws")); M.RulesOwed = Whole(O, TEXT("rulesOwed"));
	M.PickedGun = Word(O, TEXT("gun")); M.Badge = Word(O, TEXT("badge"));
	M.Special.Charge = Num(O, TEXT("special")); M.Special.Used = Whole(O, TEXT("specials"));
	R.Jobs.Done = Whole(O, TEXT("jobs")); R.Jobs.Failed = Whole(O, TEXT("jobsFailed"));
	// Everything that looks for what has changed begins from here, or the whole trip would count once more.
	R.WasRammed = M.Sets.RammedWas = M.Special.RammedWas = M.Stunts.RammedWas = N.Rammed;
	M.KillsWas = M.Sets.KillsWas = N.Kills; M.RankWas = R.Rank; M.XpWas = N.XpEarned; M.StarsWas = N.DropsTaken; M.ChestsWas = R.Chests->Opened;
	M.BossesWas = M.Money.Bosses = R.BossCount; M.Money.Chests = R.Chests->Opened;

	R.Foes.Met = Words(O, TEXT("met")); R.Foes.Coming = Words(O, TEXT("coming"));
	R.Foes.Played.Append(Wholes(O, TEXT("minutes"))); R.Foes.Told.Append(Words(O, TEXT("told")));
	R.Foes.Curses = Map<int32>(O, TEXT("curses")); R.Foes.CurseIn = Map<float>(O, TEXT("cursesIn"));
	R.Foes.WonAt = Num(O, TEXT("wonAt"), -1.f); R.Foes.LateMinutes = Whole(O, TEXT("lateMinutes"));
	R.Foes.PlannedMinute = -1;

	TripExtras::Resume(R, O);
	M.Sets.Recount(R, M);
	M.AddUp(R);
	R.Weapons->Refresh();
	R.Xp = FMath::Max(Whole(O, TEXT("xp")), 0);
	R.Health = R.MaxHealth * FMath::Clamp(Num(O, TEXT("health"), 1.f), .05f, 1.f);
	M.HealthWas = R.Health;
	R.Breathe();
	const auto Box = [&R](int32 Many, float Side, bool bGold)
	{
		for (int32 i = 0; i < Many; ++i)
		{
			const FVector2f P = R.Ahead(50.f + 10.f * i, Side);
			const FVector At(P.X, P.Y, R.FloorAt(P));
			if (bGold) R.Chests->DropGold(At); else R.Chests->Drop(At, false, 0.f, true);
		}
	};
	Box(FMath::Min(Whole(O, TEXT("chests")), 6), -7.f, false);
	Box(FMath::Min(Whole(O, TEXT("goldChests")), 4), 7.f, true);
	FTripSecondHalf::Resume(R, O);
	R.bBegan = true;
}
