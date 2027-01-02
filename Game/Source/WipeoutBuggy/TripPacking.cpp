// What a trip takes along: see TripPacking.h. The garage pins cards on the page TripAlbum.cpp makes.
#include "TripPacking.h"
#include "Arsenal.h"
#include "Dom/JsonObject.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TunePanel.h"

namespace
{
	TSet<FName> In;
	FTripBook& Book() { return FTripBook::Get(); }
	FName PinKey(FName Card) { return FName(*(TEXT("Pin.") + Card.ToString())); }
	FName HadKey(FName Card) { return FName(*(TEXT("Had@") + Card.ToString())); }

	ETripCard KindOf(FName Card)
	{
		if (const FTripPart* P = TripCards::Find(Card)) return P->Kind;
		return FGameData::Get().TripTable(TEXT("effects")).Find(Card) ? ETripCard::Effect : ETripCard::Weapon;
	}

	/** One kind of card while the trunk gets filled. */
	struct FHeap
	{
		TArray<FName> All;
		TSet<FName>& To;
		FRandomStream& Dice;
		int32 Most = 0, Has = 0;

		bool Full() const { return Has >= Most; }
		bool Put(FName N, bool bForce = false)
		{
			if (To.Contains(N) || !All.Contains(N) || (Full() && !bForce)) return false;
			To.Add(N); ++Has;
			return true;
		}
		/** Any one that isn't in yet. */
		FName Any() const
		{
			TArray<FName> Left;
			for (const FName N : All) if (!To.Contains(N)) Left.Add(N);
			return Left.Num() ? Left[Dice.RandHelper(Left.Num())] : FName();
		}
		/** What the player wants for sure, then what the car has never had. */
		void Wanted()
		{
			if (Book().Loan.bFair) return;
			for (const FName N : All) if (TripPacking::IsPinned(N)) Put(N);
			TArray<FName> New;
			for (const FName N : All) if (!To.Contains(N) && Book().Total(HadKey(N)) <= 0.f) New.Add(N);
			for (int32 i = 0; i < TripPacking::Fresh && New.Num(); ++i) { const int32 At = Dice.RandHelper(New.Num()); Put(New[At]); New.RemoveAt(At); }
		}
		void Rest() { while (!Full()) { const FName N = Any(); if (N.IsNone()) break; Put(N); } }
	};
}

int32 TripPacking::Most(ETripCard Kind) { return Kind == ETripCard::Weapon ? Weapons : Kind == ETripCard::Effect ? Effects : Kind == ETripCard::Souvenir ? Souvenirs : 0; }
bool TripPacking::IsPinned(FName Card) { return Book().Note(PinKey(Card)) > 0.f; }
const TSet<FName>& TripPacking::Packed() { return In; }

int32 TripPacking::Pinned(ETripCard Kind)
{
	int32 N = 0;
	for (const TPair<FName, float>& X : Book().AllNotes()) { FString S = X.Key.ToString(); if (S.RemoveFromStart(TEXT("Pin.")) && KindOf(FName(*S)) == Kind) ++N; }
	return N;
}

bool TripPacking::Pin(FName Card, ETripCard Kind, bool bPin)
{
	if (bPin && Most(Kind) <= 0) return false;
	if (bPin && Pinned(Kind) >= Pins) return false;
	Book().SetNote(PinKey(Card), bPin ? 1.f : 0.f);
	return true;
}

struct FTripPacking : FTripExtra
{
	virtual FName Name() const override { return "Packing"; }
	virtual void Leave() override { In.Reset(); }

	virtual bool Allows(FName Card) const override
	{
		if (In.IsEmpty() || In.Contains(Card)) return true;
		const ETripCard Kind = KindOf(Card);
		return Kind == ETripCard::Weapon ? !bGuns : Kind == ETripCard::Effect ? !bHelps : Kind != ETripCard::Souvenir || !bGifts;
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		In.Reset();
		const FLoadout& Load = Trip.Arms()->Load;
		FRandomStream Dice(Trip.Seed() * 41 + 23);
		TSet<FName> Now;
		FHeap Guns{ {}, Now, Dice, TripPacking::Weapons }, Helps{ {}, Now, Dice, TripPacking::Effects }, Gifts{ {}, Now, Dice, TripPacking::Souvenirs };
		for (const FName N : Load.WeaponNames()) if (const FWeaponInfo* W = Load.Weapon(N); W && !W->bSuper && (W->bReady || Load.WeaponLevel(N)) && Trip.Meta.Allowed(N)) Guns.All.Add(N);
		for (const FName N : Load.EffectNames()) if (Trip.Meta.Allowed(N)) Helps.All.Add(N);
		for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Souvenir && Trip.Meta.Allowed(P.Name)) Gifts.All.Add(P.Name);
		bGuns = Guns.Most > 0 && Guns.All.Num() > Guns.Most; bHelps = Helps.Most > 0 && Helps.All.Num() > Helps.Most; bGifts = Gifts.Most > 0 && Gifts.All.Num() > Gifts.Most;
		if (bGuns)
		{
			for (const FCarried& C : Load.Weapons) Guns.Put(C.Name, true);
			const TSet<FName> Own = Now;
			Guns.Wanted();
			// A partner for what the player wants, and now and then for what the car starts with, or every trip would end in the same merge. Then more pairs, and a single one where a pair doesn't fit any more.
			for (const FName N : Now.Array()) if (!Own.Contains(N) || TripPacking::IsPinned(N) || Dice.FRand() < TripPacking::OwnPartner) Partner(Load, Guns, N, Dice);
			while (!Guns.Full())
			{
				const FName N = Guns.Any();
				if (!Guns.Put(N)) break;
				Partner(Load, Guns, N, Dice);
			}
		}
		else for (const FName N : Guns.All) Now.Add(N);
		if (bHelps)
		{
			for (const FName N : Load.EffectNames()) if (Load.EffectLevel(N)) Helps.Put(N, true);
			Helps.Wanted();
			// The key of every merge that the weapons in the trunk can make.
			for (const FRecipe& R : Load.AllRecipes())
				if (R.bReady && Now.Contains(R.Weapon1) && Now.Contains(R.Weapon2) && !(R.HasTwoKeys() && Now.Contains(R.Effect2))) Helps.Put(R.Effect);
			// And one for the last trick of everybody who goes alone.
			for (const FName W : Guns.All)
			{
				if (!Now.Contains(W)) continue;
				const TArray<FName> Keys = Load.KeysOf(W);
				if (Keys.Num() && !Keys.ContainsByPredicate([&Now](FName K) { return Now.Contains(K); })) Helps.Put(Keys[Dice.RandHelper(Keys.Num())]);
			}
			Helps.Rest();
		}
		if (bGifts) { for (const FTripHas& H : Trip.Meta.Souvenirs) Gifts.Put(H.Name, true); Gifts.Wanted(); Gifts.Rest(); }
		In = Now;
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		if (In.IsEmpty()) return;
		FString All;
		TArray<FName> Names = In.Array();
		Names.Sort([](const FName& A, const FName& B) { return A.ToString() < B.ToString(); });
		for (const FName N : Names) All += (All.IsEmpty() ? TEXT("") : TEXT(" ")) + N.ToString();
		Out.SetStringField(TEXT("in"), All);
		Out.SetNumberField(TEXT("kinds"), int32(bGuns) + 2 * int32(bHelps) + 4 * int32(bGifts));
	}
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		FString All; double Kinds = 0.;
		if (!From.TryGetStringField(TEXT("in"), All) || !From.TryGetNumberField(TEXT("kinds"), Kinds)) return;
		TArray<FString> Names; All.ParseIntoArray(Names, TEXT(" "));
		In.Reset(); for (const FString& S : Names) In.Add(FName(*S));
		bGuns = int32(Kinds) & 1; bHelps = int32(Kinds) & 2; bGifts = int32(Kinds) & 4;
	}

private:
	bool bGuns = false, bHelps = false, bGifts = false;

	/** One that this weapon can merge with, unless one is there already. */
	static void Partner(const FLoadout& Load, FHeap& Guns, FName Of, FRandomStream& Dice)
	{
		TArray<FName> Can;
		for (const FRecipe& R : Load.AllRecipes())
		{
			if (!R.bReady || (R.Weapon1 != Of && R.Weapon2 != Of)) continue;
			const FName Other = R.Weapon1 == Of ? R.Weapon2 : R.Weapon1;
			if (Guns.To.Contains(Other)) return;
			if (Guns.All.Contains(Other)) Can.Add(Other);
		}
		if (Can.Num()) Guns.Put(Can[Dice.RandHelper(Can.Num())]);
	}
};

FTripExtra& TheTripPacking() { static FTripPacking Only; return Only; }

namespace
{
	FTunePageMaker PackingPage(TEXT("Survival packing"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		const auto Many = [&P](const TCHAR* Says, const TCHAR* Key, int32& Of) { P.Number(Says, TEXT(""), Key, 1, 0, 60, 0, [&Of] { return Of; }, [&Of](double V) { Of = int32(V); }).Starts(Of).EveryCar(); };
		Many(TEXT("Weapons a trip takes along (0 takes all)"), TEXT("TripPackWeapons"), TripPacking::Weapons);
		Many(TEXT("Effects a trip takes along (0 takes all)"), TEXT("TripPackEffects"), TripPacking::Effects);
		Many(TEXT("Souvenirs a trip takes along (0 takes all)"), TEXT("TripPackSouvenirs"), TripPacking::Souvenirs);
		Many(TEXT("How many of a kind can be pinned"), TEXT("TripPackPins"), TripPacking::Pins);
		Many(TEXT("How many you never had come along by themselves"), TEXT("TripPackFresh"), TripPacking::Fresh);
		P.Number(TEXT("The first weapon brings a partner to merge with"), TEXT("%"), "TripPackPartner", 5, 0, 100, 0,
			[] { return TripPacking::OwnPartner * 100.; }, [](double V) { TripPacking::OwnPartner = float(V) * .01f; }).Starts(50).EveryCar();
		P.Action(TEXT("What is in the trunk"), [] {}, [] { return In.Num() ? FString::Printf(TEXT("%d cards"), In.Num()) : FString(TEXT("Everything")); }).Live();
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
