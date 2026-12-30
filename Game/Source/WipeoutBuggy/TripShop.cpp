#include "GameData.h"
#include "TripBook.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	struct FShelf { FName Name, Stat; FString Title, What; float PerLevel = 0.f, Growth = 1.f; int32 Levels = 1, Price = 0; };

	TArray<FShelf> Shelves()
	{
		TArray<FShelf> Out;
		TripTables::Read(TEXT("trip_shop.csv"), [&Out](const FDataRow& R)
		{
			FShelf S;
			S.Name = FName(*R.Cells[0]); S.Stat = R.Name("Stat"); S.Title = R.Text("DisplayName"); S.What = R.Text("What");
			S.PerLevel = R.Num("PerLevel"); S.Growth = R.Num("Growth"); S.Levels = R.Int("Levels"); S.Price = R.Int("Price");
			Out.Add(S);
		});
		return Out;
	}

	/** Prices are round numbers. */
	int32 Costs(const FShelf& S, int32 Has) { return FMath::RoundToInt(S.Price * FMath::Pow(FMath::Max(S.Growth, 1.f), float(Has)) * TripSettings::Prices / 10.f) * 10; }
	FName Tuned(FName Car) { return FName(*(TEXT("Tuning.") + Car.ToString())); }
}

TArray<FTripWare> FTripBook::Shop() const
{
	TArray<FTripWare> Out;
	const FName Mine = Car();
	const auto Add = [&](FTripWare W) { W.bCanBuy = !W.IsFull() && Money() >= W.Price; Out.Add(MoveTemp(W)); };
	for (const FShelf& S : Shelves())
	{
		FTripWare W;
		const bool bTuning = S.Name == "Tuning";
		W.Key = bTuning ? Tuned(Mine) : S.Name; W.Kind = bTuning ? "Tuning" : "Upgrade"; W.Title = S.Title; W.What = S.What;
		if (bTuning) if (const FDataRow* R = FGameData::Get().Table(TEXT("cars")).Find(Mine)) W.Title += TEXT(": ") + R->Text("DisplayName");
		W.Level = Level(W.Key); W.Most = S.Levels; W.Price = W.IsFull() ? 0 : Costs(S, W.Level);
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
		W.Key = FName(*(TEXT("Car.") + Name.ToString())); W.Kind = "Car"; W.Title = C->Title; W.What = C->What;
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

int32 FTripBook::Refund()
{
	float Back = 0.f;
	for (const TPair<FName, float>& P : Paid) { Back += P.Value; Bought.Remove(P.Key); }
	Paid.Reset();
	Purse += Back;
	Save();
	return FMath::RoundToInt(Back);
}

void FTripBook::BuyAll()
{
	for (const FTripWare& W : Shop()) if (W.Kind != "Car") Bought.FindOrAdd(W.Key) = float(W.Most);
	Save();
}

TMap<FName, float> FTripBook::Extras(FName ForCar) const
{
	TMap<FName, float> Out;
	if (!TripSettings::bShop) return Out;
	for (const FShelf& S : Shelves())
	{
		if (S.Name != "Tuning") { if (const int32 L = Level(S.Name)) Out.FindOrAdd(S.Stat) += S.PerLevel * L; continue; }
		if (const int32 L = Level(Tuned(ForCar))) { Out.FindOrAdd("MaxHealth") += .03f * L; Out.FindOrAdd("Damage") += .03f * L; Out.FindOrAdd("TopSpeed") += .01f * L; }
	}
	return Out;
}
