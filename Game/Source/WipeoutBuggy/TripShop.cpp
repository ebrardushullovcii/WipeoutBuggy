// The shop between trips: what can be bought, what it adds, and its page in the garage. What there is stands in data/trip_shop.csv.
#include "TripShop.h"
#include "GameData.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	struct FShelf
	{
		FName Name, Group, Stat;
		FString Title, What, Icon;
		float PerLevel = 0.f, Growth = 1.f;
		int32 Levels = 1, Price = 0;
		/** Bought for one car alone. */
		bool bForCar = false;
	};

	TArray<FShelf> Kept;

	/** The garage asks in every picture, so the table is read only once. */
	const TArray<FShelf>& Shelves()
	{
		if (Kept.Num()) return Kept;
		TripTables::Read(TEXT("trip_shop.csv"), [](const FDataRow& R)
		{
			FShelf S;
			S.Name = FName(*R.Cells[0]); S.Group = R.Name("Group"); S.Stat = R.Name("Stat"); S.Title = R.Text("DisplayName"); S.What = R.Text("What"); S.Icon = R.Text("Icon");
			S.PerLevel = R.Num("PerLevel"); S.Growth = R.Num("Growth"); S.Levels = R.Int("Levels"); S.Price = R.Int("Price"); S.bForCar = R.Text("For") == TEXT("Car");
			Kept.Add(S);
		});
		return Kept;
	}

	/** Prices are round numbers. Something without an end stops getting dearer at some point, so nobody has to count zeros. */
	int32 Costs(const FShelf& S, int32 Has) { return FMath::RoundToInt(FMath::Min(S.Price * FMath::Pow(FMath::Max(S.Growth, 1.f), float(Has)), 50000.f) * TripSettings::Prices / 10.f) * 10; }
	FName KeyOf(const FShelf& S, FName Car) { return S.bForCar ? FName(*(S.Name.ToString() + TEXT(".") + Car.ToString())) : S.Name; }

	struct FGroup { FName Name; const TCHAR* Title; FLinearColor Color; };
	const FGroup Groups[] =
	{
		{ NAME_None, TEXT("All"), FLinearColor::White },
		{ "Body", TEXT("Body"), FLinearColor(.75f, .17f, .1f) }, { "Weapons", TEXT("Weapons"), FLinearColor(.9f, .5f, .08f) }, { "Driving", TEXT("Driving"), FLinearColor(.1f, .45f, .5f) },
		{ "Cards", TEXT("Cards"), FLinearColor(.42f, .25f, .7f) }, { "Road", TEXT("On the road"), FLinearColor(.2f, .5f, .18f) }, { "ThisCar", TEXT("This car"), FLinearColor(.13f, .33f, .7f) },
		{ "Cars", TEXT("Cars"), FLinearColor(.3f, .33f, .36f) }, { "NoEnd", TEXT("No end"), FLinearColor(.8f, .6f, .1f) }
	};

	struct FShopPage : FTripTilePage
	{
		/** The first press on the last tile only asks. */
		mutable double Asked = -10.;
		bool bAsks() const { return FPlatformTime::Seconds() - Asked < 3.; }

		virtual TArray<FString> Filters() const override { TArray<FString> Out; for (const FGroup& G : Groups) Out.Add(G.Title); return Out; }
		virtual int32 Columns() const override { return 6; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			const FTripBook& Book = FTripBook::Get();
			const FName Only = Filter > 0 && Filter < UE_ARRAY_COUNT(Groups) ? Groups[Filter].Name : NAME_None;
			for (const FTripWare& W : Book.Shop())
			{
				if (!Only.IsNone() && W.Group != Only) continue;
				FTripTile T;
				T.Name = W.Key; T.Title = W.Title; T.Icon = W.Icon; T.bCar = W.Kind == "Car"; T.bOpen = W.bOpen; T.bPicked = W.IsFull();
				for (const FGroup& G : Groups) if (G.Name == W.Group) T.Color = G.Color;
				T.Level = W.Level; T.Most = W.Kind == "Car" || W.IsEndless() ? 0 : W.Most;
				T.What = W.What;
				if (!W.bOpen) { T.How = W.How; T.Now = W.Now; T.Need = W.Need; }
				else if (W.IsFull()) T.What += TEXT(". You have all of it");
				else
				{
					T.Note = Sign::Number(W.Price); T.bCosts = true;
					if (W.IsEndless() && W.Level) T.What += FString::Printf(TEXT(". You have %d"), W.Level);
					T.What += FString::Printf(TEXT(". Costs %s"), *Sign::Number(W.Price));
					if (!W.bCanBuy) T.What += FString::Printf(TEXT(", and %s are still missing"), *Sign::Number(W.Price - Book.Money()));
				}
				T.bFaint = W.bOpen && !W.IsFull() && !W.bCanBuy;
				T.bNew = Book.IsNew("Ware", Base(W.Key));
				Out.Add(T);
			}
			if (const int32 Back = Book.Spent(); Back > 0 && Only != "Cars")
			{
				FTripTile T;
				T.Name = "GiveBack"; T.Title = TEXT("Give it all back"); T.Icon = TEXT("toll-road");
				T.What = FString::Printf(TEXT("All upgrades go back for what you paid: %s gas money. Cars stay"), *Sign::Number(Back));
				if (bAsks()) T.What += TEXT(". Sure? Once more, then");
				Out.Add(T);
			}
			return Out;
		}

		static FName Base(FName Key) { FString Front, Car; return Key.ToString().Split(TEXT("."), &Front, &Car) ? FName(*Front) : Key; }

		virtual bool Take(ARoadTrip& Trip, const FTripTile& T) override
		{
			FTripBook& Book = FTripBook::Get();
			if (T.Name != "GiveBack") return Book.Buy(T.Name);
			if (!bAsks()) { Asked = FPlatformTime::Seconds(); return true; }
			Asked = -10.;
			return Book.Refund() > 0;
		}
		virtual FString Verb(const FTripTile& T) const override { return T.Name == "GiveBack" ? bAsks() ? TEXT("Yes, all of it") : TEXT("Give back") : T.bOpen && !T.bPicked ? TEXT("Buy") : FString(); }

		virtual FString Line() const override
		{
			const FTripBook& Book = FTripBook::Get();
			int32 Has = 0, All = 0;
			for (const FShelf& S : Shelves()) if (!S.bForCar && S.Levels > 0) { Has += FMath::Min(Book.Level(S.Name), S.Levels); All += S.Levels; }
			return FString::Printf(TEXT("%d of %d levels bought"), Has, All);
		}
	};
}

FTripTilePage& TripShop::Page() { static FShopPage Only; return Only; }
void TripShop::Reload() { Kept.Reset(); }

TArray<FTripWare> FTripBook::Shop() const
{
	TArray<FTripWare> Out;
	const FName Mine = Car();
	const FDataRow* MyCar = FGameData::Get().Table(TEXT("cars")).Find(Mine);
	const auto Add = [&](FTripWare W) { W.bCanBuy = W.bOpen && !W.IsFull() && Money() >= W.Price; Out.Add(MoveTemp(W)); };
	for (const FShelf& S : Shelves())
	{
		FTripWare W;
		W.Key = KeyOf(S, Mine); W.Kind = S.bForCar ? "Tuning" : "Upgrade"; W.Group = S.Group; W.Title = S.Title; W.What = S.What; W.Icon = S.Icon;
		if (S.bForCar && MyCar) W.What = MyCar->Text("DisplayName") + TEXT(": ") + W.What.Left(1).ToLower() + W.What.Mid(1);
		W.Level = Level(W.Key); W.Most = S.Levels; W.Price = W.IsFull() ? 0 : Costs(S, W.Level);
		if (FTripGoal How; HowToOpen("Ware", S.Name, How)) { W.bOpen = false; W.How = How.What; W.Now = How.Now; W.Need = How.Need; }
		Add(W);
	}
	if (!TripSettings::bChallenges) return Out; // every car is there
	const TArray<FTripChoice> All = Cars();
	TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R)
	{
		const FName Name(*R.Cells[0]);
		const FTripChoice* C = All.FindByPredicate([Name](const FTripChoice& X) { return X.Name == Name; });
		if (!C || C->bOpen) return;
		FTripWare W;
		W.Key = FName(*(TEXT("Car.") + Name.ToString())); W.Kind = "Car"; W.Group = "Cars"; W.Title = C->Title; W.What = C->What; W.Icon = TEXT("car-") + FLootScreen::Icon(Name);
		W.Price = FMath::RoundToInt(R.Num("Price") * TripSettings::Prices / 10.f) * 10;
		Add(W);
	});
	return Out;
}

bool FTripBook::Buy(FName Key)
{
	const TArray<FTripWare> All = Shop();
	const FTripWare* W = All.FindByPredicate([Key](const FTripWare& X) { return X.Key == Key; });
	if (!W || !W->bCanBuy) return false;
	Purse -= W->Price;
	Bought.FindOrAdd(Key) += 1.f;
	if (W->Kind != "Car") Paid.FindOrAdd(Key) += W->Price;
	Save();
	return true;
}

int32 FTripBook::Spent() const
{
	float Out = 0.f;
	for (const TPair<FName, float>& P : Paid) Out += P.Value;
	return FMath::RoundToInt(Out);
}

int32 FTripBook::Refund()
{
	const int32 Back = Spent();
	for (const TPair<FName, float>& P : Paid) Bought.Remove(P.Key);
	Paid.Reset();
	Purse += Back;
	Save();
	return Back;
}

void FTripBook::BuyAll()
{
	for (const FTripWare& W : Shop()) if (W.Kind != "Car" && !W.IsEndless()) Bought.FindOrAdd(W.Key) = float(W.Most);
	Save();
}

TMap<FName, float> FTripBook::Extras(FName ForCar) const
{
	TMap<FName, float> Out;
	if (!TripSettings::bShop || Loan.bFair) return Out;
	for (const FShelf& S : Shelves())
	{
		const int32 L = Level(KeyOf(S, ForCar));
		if (!L) continue;
		if (S.Stat != "Tuning") { Out.FindOrAdd(S.Stat) += S.PerLevel * L; continue; }
		Out.FindOrAdd("MaxHealth") += .03f * L; Out.FindOrAdd("Damage") += .03f * L; Out.FindOrAdd("TopSpeed") += .01f * L;
	}
	return Out;
}
