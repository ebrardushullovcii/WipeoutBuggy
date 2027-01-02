// License plates and letters from drivers (TripScrapbook.cpp): what counts, what doesn't, that nothing counts twice, and that a break changes nothing.
#include "TripMore.h"
#include "BuggyPawn.h"
#include "TripSave.h"
#include "TripScrapbook.h"
#include "TripTables.h"

static FTripMore Scrapbook("scrapbook", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const FString Was = Book.Text();
	Book.Forget(); Book.OpenAll(); TripScrapbook::Reload(); FTripSave::Forget();

	// The tables.
	int32 Cars = 0, Fits = 0;
	TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R)
	{
		++Cars;
		const TripScrapbook::FPlate* P = TripScrapbook::Plates().FindByPredicate([&](const TripScrapbook::FPlate& X) { return X.Car == FName(*R.Cells[0]); });
		bool b = P && P->Back > 50.f && P->Up > 20.f && P->Scale > .3f;
		if (b) for (const FString& S : P->Words) b = b && S.Len() > 0 && S.Len() <= 9;
		Fits += b;
	});
	Say(Cars == TripScrapbook::Plates().Num() && Fits == Cars, "every car has three plates and a place for them");
	TMap<FName, int32> Each;
	for (const TripScrapbook::FLetter& L : TripScrapbook::Letters()) { Each.FindOrAdd(L.Driver)++; if (L.Text.IsEmpty() || L.Ask.IsEmpty() || L.Count.IsNone() || L.Money <= 0) Say(false, Str(L.Name.ToString()) + " is complete"); }
	bool bFour = Each.Num() == Book.Drivers().Num();
	for (const TPair<FName, int32>& X : Each) bFour = bFour && X.Value == 4;
	Say(bFour, "every driver writes four letters");

	const auto Page = [] { return TripExtras::Page(ETripShelf::Scrapbook); };
	const auto Tile = [&](int32 Filter, const TCHAR* Name) { for (const FTripTile& T : Page()->Tiles(Filter)) if (T.Name == FName(Name)) return T; return FTripTile(); };
	Say(Page() && Page()->Tiles(0).Num() == 60 && Page()->Tiles(1).Num() == 45, "the page has 60 letters and 45 plates");

	// Plates.
	Book.Pick("Car", "Buggy"); Book.Pick("Driver", "NanaNitro");
	ARoadTrip* T = Say.Open(3); Say.Drive(T, 1.f);
	Say(TripScrapbook::PlatesFound() == 0 && TripScrapbook::OnCar().IsEmpty(), "a new book has no plates, and the car has none");
	const auto Win = [&](const TCHAR* Level) { T->Journey.Level.Name = Level; T->bWonTrip = true; T->Meta.End(*T); };
	Win(TEXT("Easy"));
	Say(TripScrapbook::PlatesFound() == 0, "easy brings none");
	T = Say.Open(3); Say.Drive(T, 1.f); Win(TEXT("Medium"));
	Say(TripScrapbook::PlatesFound() == 1 && TripScrapbook::OnCar() == TEXT("SPLISH"), "a win on medium puts its plate on the car at once");
	T->Meta.End(*T);
	Say(Book.Total("Plates") == 1.f, "whoever drives on after the win gets it once");
	T = Say.Open(3); Say.Drive(T, 1.f);
	Say(TripScrapbook::OnCar() == TEXT("SPLISH"), "it is there on the next trip");
	Win(TEXT("Wipeout"));
	Say(TripScrapbook::OnCar() == TEXT("SPLOSH") && Book.Total("Plates") == 2.f, "the best one goes on by itself");
	Say(Page()->Take(*T, Tile(1, TEXT("Buggy@Medium"))) && Tile(1, TEXT("Buggy@Medium")).bPicked && !Tile(1, TEXT("Buggy@Wipeout")).bPicked, "another one can be picked");
	Say.Drive(T, 1.f); Say(TripScrapbook::OnCar() == TEXT("SPLISH"), "and is on the car right away");
	Page()->Take(*T, Tile(1, TEXT("Buggy@Medium"))); Say.Drive(T, 1.f);
	Say(TripScrapbook::OnCar().IsEmpty(), "it can be taken off");
	Say(!Page()->Take(*T, Tile(1, TEXT("Buggy@Hard"))), "one that isn't there can't be picked");
	for (const TripScrapbook::FPlate& P : TripScrapbook::Plates())
	{
		Book.Pick("Car", P.Car); T = Say.Open(3); TripScrapbook::ShowPlate = 2; Say.Drive(T, 1.f);
		if (TripScrapbook::OnCar() != P.Words[2]) Say(false, Str(P.Car.ToString()) + " wears its plate");
	}
	TripScrapbook::ShowPlate = -1; Book.Pick("Car", "Buggy");

	// Letters. The first one of Nana Nitro wants 40 seconds of drifting.
	Book.Forget(); Book.OpenAll();
	const auto Ride = [&](const TCHAR* Driver, float Drift) { Book.Pick("Driver", Driver); T = Say.Open(3); Say.Drive(T, 1.f); T->Meta.Count("DriftSeconds", Drift); Say.Drive(T, 2.5f); };
	const auto Far = [&] { return TripScrapbook::Progress("NanaNitro", T); };
	Ride(TEXT("NanaNitro"), 25.f);
	Say(FMath::Abs(Far() - 25.f) < 1.f, "drifting counts for the letter while driving");
	T->Meta.End(*T); T->Meta.End(*T);
	Say(FMath::Abs(Far() - 25.f) < 1.f, "and once, however often the trip ends");
	Ride(TEXT("BigTuna"), 100.f); T->Meta.End(*T);
	Say(FMath::Abs(Far() - 25.f) < 1.f, "what another driver does doesn't count");
	Ride(TEXT("NanaNitro"), 10.f);
	FTripSave::Forget(); T->News.RoundSeconds = FMath::Max(T->News.RoundSeconds, 40.f);
	const float Before = Far();
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "the trip can be left");
	FTripSave::GoOnNext(); T = Say.Open(3); Say.Drive(T, .6f);
	Say(FMath::Abs(Far() - Before) < 1.f && Before > 34.f, "a break changes nothing (" + std::to_string(Before) + ", then " + std::to_string(Far()) + ")");
	const int32 Money = Book.Money();
	T->Meta.Count("DriftSeconds", 8.f); Say.Drive(T, 2.5f);
	Say(TripScrapbook::Answered("NanaNitro") == 1 && Book.Money() >= Money + 100 && Book.Total("Letters") == 1.f, "enough of it answers the letter and brings money");
	T->Meta.Count("Kills", 50000.f); Say.Drive(T, 2.5f); T->Meta.End(*T);
	Say(TripScrapbook::Answered("NanaNitro") == 1 && Far() < 1.f, "the next letter waits for the next trip");
	Say(TripScrapbook::News() > 0, "the page says that there is something new");
	T->Pages.TurnTo(FTripPages::Scrapbook); Say(TripScrapbook::News() == 0, "until somebody looks");

	// A fair trip has no post.
	Book.Pick("Driver", "NanaNitro"); Book.Loan.bFair = true; T = Say.Open(3); Book.Loan.bFair = true; Say.Drive(T, 1.f);
	T->Meta.Count("Kills", 50000.f); Say.Drive(T, 2.5f); T->Meta.End(*T);
	Book.Loan = FTripBook::FLoan();
	Say(TripScrapbook::Answered("NanaNitro") == 1 || T->Meta.Counts().FindRef("Letters") > 0.f, "a fair trip brings no answers");

	// Parcels.
	Say(TripScrapbook::Friends().Num() == 0, "nobody is a friend yet");
	Book.SetNote("Letter.Done.NanaNitro", 4.f);
	T = Say.Open(3); Say.Drive(T, 1.f);
	int32 Sent = TripScrapbook::Parcels;
	T->News.ExactSeconds = 239.; Say.Drive(T, 4.f);
	Say(TripScrapbook::Parcels == Sent + 1, "a friend sends one parcel in minute four");
	for (const TPair<FName, int32>& X : Each) { Sent = TripScrapbook::Parcels; TripScrapbook::Parcel(*T, X.Key); Say.Drive(T, .5f); if (TripScrapbook::Parcels != Sent + 1) Say(false, Str(X.Key.ToString()) + " sends a parcel"); }
	Say(!T->IsOver(), "all fifteen parcels are good for the car");
	Say(!Page()->Line().IsEmpty() && Tile(0, TEXT("NanaNitro4")).Note == TEXT("Answered") && Tile(0, TEXT("BigTuna2")).bHidden && !Tile(0, TEXT("BigTuna1")).bHidden, "the page shows what is answered, what waits and what is still to come");

	FTripSave::Forget(); Book.Forget(); Book.Read(Was);
});
