// Things on the car that only look good (TripTrims.cpp): buying and wearing them, where they are while driving, and that they change nothing else.
#include "TripMore.h"
#include "BuggyPawn.h"
#include "PropArt.h"
#include "TripSave.h"
#include "TripTables.h"
#include "TripTrims.h"
#include <filesystem>

static FTripMore Trims("trims", [](FTripCheck& Say)
{
	using namespace TripTrims;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	const FString Was = Book.Text();
	Book.Forget(); FTripSave::Forget(); Reload();

	// The tables.
	int32 Each[int32(EKind::Count)] = {};
	ARoadTrip* T = Say.Open(3); Say.Drive(T, .5f);
	FPropArt Art; Art.Setup(T, TEXT("props.json"), true);
	for (const FTrim& X : All())
	{
		++Each[int32(X.Kind)];
		if (!Art.Has(X.Piece, X.Clip)) Say(false, Str(X.Name.ToString()) + " is a model with that move");
		if (const std::string Png = "art/screens/img/icons/" + Str(X.Icon) + ".png"; !std::filesystem::exists(Png) && !std::filesystem::exists("../" + Png)) Say(false, Str(X.Name.ToString()) + " has a picture");
		if (X.What.IsEmpty() || X.Scale <= 0.f || (X.Kind == EKind::Horn && X.Sound.IsNone())) Say(false, Str(X.Name.ToString()) + " is complete");
	}
	Say(Each[0] >= 15 && Each[1] >= 10 && Each[2] >= 12 && Each[3] >= 8 && Each[4] >= 8, "there is enough of every kind");
	int32 Cars = 0, Masts = 0;
	TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R) { ++Cars; TripTables::Read(TEXT("trip_masts.csv"), [&](const FDataRow& M) { Masts += M.Cells[0] == R.Cells[0] && M.Num("Top") >= M.Num("Up") - .01f && M.Num("Tail") > .5f; }); });
	Say(Cars && Masts == Cars, "every car has a place for an antenna");

	// Buying and wearing.
	const auto Page = [] { return TripExtras::Page(ETripShelf::Trims); };
	const auto Tile = [&](const TCHAR* Name) { const FTrim* X = Find(Name); for (const FTripTile& Of : Page()->Tiles(int32(X->Kind))) if (Of.Name == FName(Name)) return Of; return FTripTile(); };
	Say(Page() && Page()->Filters().Num() == int32(EKind::Count), "the page has a shelf for each kind");
	Say(!Worn(EKind::Top) && Drawn == 0, "a new car wears nothing");
	Say(Owned() == 1 && Page()->Take(*T, Tile(TEXT("TopDuck"))) && Worn(EKind::Top) == Find("TopDuck"), "the duck is for nothing");
	Say(Tile(TEXT("TopSock")).bFaint && !Page()->Take(*T, Tile(TEXT("TopSock"))) && !Has(*Find("TopSock")), "nothing can be had without money");
	Book.Pay(1000);
	Say(Page()->Take(*T, Tile(TEXT("TopSock"))) && Book.Money() == 200 && Worn(EKind::Top) == Find("TopSock"), "the sock costs 800 and is on the car at once");
	Say(Page()->Take(*T, Tile(TEXT("TopDuck"))) && Worn(EKind::Top) == Find("TopDuck") && Page()->Take(*T, Tile(TEXT("TopSock"))) && Book.Money() == 200, "changing back and forth costs nothing");
	Page()->Take(*T, Tile(TEXT("TopSock")));
	Say(!Worn(EKind::Top), "and it can be taken off");
	Say(!Tile(TEXT("TopCrown")).bOpen && !Tile(TEXT("TopCrown")).How.IsEmpty() && !Page()->Take(*T, Tile(TEXT("TopCrown"))), "the crown has to be won, and says how");
	Book.Meet("TheCrown");
	Say(Has(*Find("TopCrown")) && Tile(TEXT("TopCrown")).bOpen, "and then it's there for nothing");
	const FString Saved = Book.Text(); Book.Forget(); Book.Read(Saved);
	Say(Has(*Find("TopSock")) && Has(*Find("TopCrown")) && !Has(*Find("TopPin")), "all of it is still there the next day");

	// The challenges.
	for (const TCHAR* N : { TEXT("TopDuck"), TEXT("AirGull"), TEXT("TowCans") }) { Book.SetNote(FName(*(FString(TEXT("Trim.Own.")) + N)), 1.f); Wear(*Find(N), true); }
	T = Say.Open(3); Say.Drive(T, .5f); T->Journey.Level.Name = "Wipeout"; T->bWonTrip = true; T->Meta.End(*T); T->Meta.End(*T);
	Say(Book.Total("Trims") == 3.f && Book.Total("DressedUp") == 1.f && Book.Total("WonHard") == 1.f && Book.Total("WonWipeout") == 1.f, "what was bought and a win in full dress count once");

	// On the road, with every car.
	Book.Forget(); Book.OpenAll();
	for (const FTrim& X : All()) Book.SetNote(FName(*(TEXT("Trim.Own.") + X.Name.ToString())), 1.f);
	for (const TCHAR* N : { TEXT("TopDuck"), TEXT("AirGull"), TEXT("TowDucklings") }) Wear(*Find(N), true);
	for (const FTripChoice& C : Book.Cars())
	{
		Book.Pick("Car", C.Name); T = Say.Open(5); Say.Drive(T, 3.f);
		const FVector At = T->Car()->GetActorLocation();
		const FVector Top = T->Car()->GetActorTransform().InverseTransformPosition(TripTrims::Now().Top), Tow = T->Car()->GetActorTransform().InverseTransformPosition(TripTrims::Now().Tow);
		const float High = float(TripTrims::Now().Top.Z) - T->FloorAt(FVector2f(At.X, At.Y));
		const bool b = Top.X < 30. && Top.X > -360. && FMath::Abs(Top.Y) < 260. && High > 150.f && High < 480.f && Tow.X < -150. && Tow.X > -700. && FVector::Dist(TripTrims::Now().Air, At) < 700.;
		if (!b) { printf("  %s: top %.0f %.0f high %.0f, tow %.0f %.0f, air %.0f\n", Str(C.Name.ToString()).c_str(), Top.X, Top.Y, High, Tow.X, Tow.Y, FVector::Dist(TripTrims::Now().Air, At)); Say(false, Str(C.Name.ToString()) + " has all of it in the right place"); }
	}
	Book.Pick("Car", "Buggy");
	float Most = 0.f, Least = 99.f, Rope = 0.f, Fast = 0.f; int32 Many = 0;
	for (const FTrim& X : All())
	{
		if (X.Kind != EKind::Tow) continue;
		for (const FTrim& Y : All()) if (Y.Kind == X.Kind) Wear(Y, &Y == &X);
		T = Say.Open(7); Say.Drive(T, 1.f);
		for (int32 i = 0; i < 12; ++i)
		{
			{ FBuggyInput In; In.Throttle = i % 6 < 4 ? 1.f : -1.f; In.Steer = i % 4 < 2 ? .5f : -.5f; for (int32 k = 0; k < 15; ++k) { T->Car()->bAutoDrive = true; T->Car()->AutoInput = In; Say.Drive(T, 1.f / 61.f); } Fast = FMath::Max(Fast, float(T->Car()->GetState().Velocity.Size2D())); }
			const FNow& N = TripTrims::Now();
			Most = FMath::Max(Most, N.Lean); Least = FMath::Min(Least, N.Lean); Rope = FMath::Max(Rope, N.Rope); Many = FMath::Max(Many, Drawn);
			if (N.Tow.ContainsNaN() || N.Rope > 260.f || N.Tow.Z < T->FloorAt(FVector2f(N.Tow.X, N.Tow.Y)) - 2.f) { printf("  rope %.0f\n", N.Rope); Say(false, Str(X.Name.ToString()) + " stays on its string and above the ground"); break; }
		}
	}
	printf("  the antenna leans %.1f to %.1f degrees, the string is at most %.0f cm, at most %d pieces, %.0f m/s\n", Least, Most, Rope, Many, Fast * .01f);
	Say(Most > 2.f && Most < 36.f, "the antenna swings");
	Say(Many > 8 && Many < 60, "it is never more than a handful of pieces");

	// A boss falls.
	Wear(*Find("FallDucks"), true); Wear(*Find("HornGoose"), true);
	T = Say.Open(7); Say.Drive(T, 2.f);
	const int32 H = Honked;
	TripExtras::BossDown(*T, "Gary"); Say.Drive(T, .6f);
	Say(Flying == 18 && Honked == H + 1, "ducks fly when a boss falls, and the horn honks");
	Say.Drive(T, 5.f);
	Say(Flying == 0, "and they are gone again soon");
	Say(Honk(*T) && Honked == H + 2, "the horn can be honked");
	Wear(*Find("HornGoose"), false); Say(!Honk(*T), "not without one");

	// Nothing gets stronger.
	const auto Ride = [&](bool b) { bTrims = b; T = Say.Open(11); Say.Drive(T, 20.f); return std::tuple(T->News.Kills, T->CarMax(), T->Car()->GetActorLocation().X, T->News.RoundSeconds); };
	Wear(*Find("HornGoose"), true);
	const auto Without = Ride(false); Say(Drawn == 0, "the switch in F1 takes all of it off"); const auto With = Ride(true);
	Say(Drawn > 0 && With == Without, "a trip with all of it is exactly the trip without it");

	// The walk for a look on a real graphics card: each thing on the car in the garage, and then on the road with three of them.
	{
		T = Say.Open(5, TEXT(" -MenuTest=trip -TripStuff -TripLands=0 -ProfileDir=/tmp/trip-walk "));
		TSet<FName> Seen;
		for (int32 i = 0; i < 1200 && !(Try[0] == FName("TopCob")); ++i) { Say.Drive(T, 1.f / 61.f); T->Pages.Tick(*T, i / 60.); if (T->Pages.bModel) Seen.Add(T->Pages.ModelOf); }
		printf("  %d looks in the garage\n", Seen.Num());
		Say(Seen.Num() >= 4 && Try[int32(EKind::Air)] == FName("AirGull") && Try[int32(EKind::Tow)] == FName("TowDucklings"), "the walk for a real graphics card shows four of them in the garage and then drives with three");
		for (FName& X : Try) X = NAME_None;
	}

	Book.Read(Was); bTrims = true;
});
