// The scrapbook: license plates for finished trips, and letters from drivers who want something. See TripScrapbook.h.
// data/trip_plates.csv says what is on a plate and where it sits, data/trip_letters.csv has the letters and data/trip_parcels.csv what a friend sends.
#include "TripScrapbook.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "GameModes.h"
#include "LootField.h"
#include "LootScreen.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "SignKit.h"
#include "TripBook.h"
#include "TripBossPhotos.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripRecipes.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripScrapbook;

const FName TripScrapbook::PlateLevel[PlateLevels] = { "Medium", "Hard", "Wipeout" };

namespace
{
	const TCHAR* const LevelWords[PlateLevels] = { TEXT("medium"), TEXT("hard"), TEXT("storm") };
	const FLinearColor Frames[PlateLevels] = { FLinearColor(.95f, .6f, .06f), FLinearColor(.9f, .12f, .08f), FLinearColor(.32f, .08f, .75f) };
	constexpr int32 PerDriver = 4;
	struct FGift { FString Title; FName Kind; };

	TArray<FPlate> PlateRows;
	TArray<FLetter> LetterRows;
	TMap<FName, FGift> Gifts;

	FTripBook& Book() { return FTripBook::Get(); }
	FName Key(const TCHAR* Front, FName Who, const TCHAR* End = TEXT("")) { return FName(*(FString(Front) + Who.ToString() + End)); }
	const FPlate* PlateOf(FName Car) { return Plates().FindByPredicate([Car](const FPlate& P) { return P.Car == Car; }); }
	FString Count(float V) { return Sign::Number(FMath::FloorToInt(V)); }

	void Read()
	{
		if (PlateRows.Num()) return;
		TripTables::Read(TEXT("trip_plates.csv"), [](const FDataRow& R)
		{
			FPlate P; P.Car = FName(*R.Cells[0]);
			for (int32 i = 0; i < PlateLevels; ++i) P.Words[i] = R.Text(*PlateLevel[i].ToString());
			P.Back = R.Num("Back"); P.Left = R.Num("Left"); P.Up = R.Num("Up"); P.Scale = R.Num("Scale");
			PlateRows.Add(P);
		});
		TripTables::Read(TEXT("trip_letters.csv"), [](const FDataRow& R)
		{
			FLetter L; L.Name = FName(*R.Cells[0]); L.Driver = R.Name("Driver"); L.Number = R.Int("Number"); L.Count = R.Name("Count"); L.Money = R.Int("Money");
			L.Title = R.Text("DisplayName"); L.Text = R.Text("Text"); L.Ask = R.Text("Ask"); L.Need = FMath::Max(R.Num("Need"), 1.f); L.bTotal = R.Text("Scope") == TEXT("Total");
			LetterRows.Add(L);
		});
		TripTables::Read(TEXT("trip_parcels.csv"), [](const FDataRow& R) { Gifts.Add(FName(*R.Cells[0]), { R.Text("DisplayName"), R.Name("Kind") }); });
	}
}

const TArray<FPlate>& TripScrapbook::Plates() { Read(); return PlateRows; }
const TArray<FLetter>& TripScrapbook::Letters() { Read(); return LetterRows; }
void TripScrapbook::Reload() { PlateRows.Reset(); LetterRows.Reset(); Gifts.Reset(); }

bool TripScrapbook::HasPlate(FName Car, int32 Level)
{
	if (Level < 0 || Level >= PlateLevels) return false;
	const FString End = TEXT("@") + PlateLevel[Level].ToString();
	return Book().Total(Key(TEXT("Car@"), Car, *End)) > 0.f || Book().Note(Key(TEXT("Plate.Given."), Car, *End)) > 0.f;
}

int32 TripScrapbook::PlatesFound()
{
	int32 N = 0;
	for (const FPlate& P : Plates()) for (int32 i = 0; i < PlateLevels; ++i) N += HasPlate(P.Car, i);
	return N;
}

int32 TripScrapbook::Worn(FName Car)
{
	const int32 Pick = FMath::RoundToInt(Book().Note(Key(TEXT("Plate.Wear."), Car)));
	if (Pick < 0) return -1;
	if (Pick > 0 && HasPlate(Car, Pick - 1)) return Pick - 1;
	for (int32 i = PlateLevels - 1; i >= 0; --i) if (HasPlate(Car, i)) return i;
	return -1;
}

int32 TripScrapbook::Answered(FName Driver) { return FMath::Clamp(FMath::RoundToInt(Book().Note(Key(TEXT("Letter.Done."), Driver))), 0, PerDriver); }

int32 TripScrapbook::LettersAnswered()
{
	int32 N = 0;
	for (const FLetter& L : Letters()) N += Answered(L.Driver) >= L.Number;
	return N;
}

TArray<FName> TripScrapbook::Friends()
{
	TArray<FName> Out;
	for (const FLetter& L : Letters()) if (L.Number == PerDriver && Answered(L.Driver) >= PerDriver) Out.Add(L.Driver);
	return Out;
}

const FLetter* TripScrapbook::Open(FName Driver)
{
	const int32 Next = Answered(Driver) + 1;
	return Letters().FindByPredicate([&](const FLetter& L) { return L.Driver == Driver && L.Number == Next; });
}

int32 TripScrapbook::News() { return FMath::RoundToInt(Book().Note("Scrap.News")); }
void TripScrapbook::Seen() { if (News()) Book().SetNote("Scrap.News", 0.f); }

struct FTripScrapbook : FTripExtra
{
	TWeakObjectPtr<UStaticMeshComponent> Frame, Face;
	TWeakObjectPtr<UTextRenderComponent> Words;
	FString Shown;
	float Look = 0.f;
	/** The driver of this trip, or none when the trip has nothing to do with letters. */
	FName Who;
	/** One letter in a trip, so that the next one is something to come back for. */
	bool bAnswered = false, bFresh = false, bTold = false;
	int32 Sent = 0;

	virtual FName Name() const override { return "Scrapbook"; }

	// ---------------------------------------------------------------- plates

	void Unscrew()
	{
		if (UStaticMeshComponent* C = Frame.Get()) C->DestroyComponent();
		if (UStaticMeshComponent* C = Face.Get()) C->DestroyComponent();
		if (UTextRenderComponent* C = Words.Get()) C->DestroyComponent();
		Frame = nullptr; Face = nullptr; Words = nullptr; Shown.Reset();
	}

	static UStaticMeshComponent* Board(ABuggyPawn& Car, const FVector& At, const FVector& Size, const FLinearColor& Color)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Car);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->SetupAttachment(Car.GetBody());
		C->SetRelativeLocation(At);
		C->SetRelativeScale3D(Size / 100.);
		C->RegisterComponent();
		if (UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")))
		{
			UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Paint, C);
			M->SetVectorParameterValue("Color", Color);
			C->SetMaterial(0, M);
		}
		return C;
	}

	void Screw(ARoadTrip& Trip)
	{
		ABuggyPawn* Car = Trip.Car();
		const FPlate* P = Car && bPlates ? PlateOf(FTripMeta::OnRoad(Trip)) : nullptr;
		const int32 Level = !P ? -1 : ShowPlate >= 0 ? FMath::Min(ShowPlate, PlateLevels - 1) : Worn(P->Car);
		const FString Want = Level < 0 ? FString() : P->Words[Level] + FString::Printf(TEXT("/%d/%.2f"), Level, PlateSize);
		if (Want == Shown && (Want.IsEmpty() || (Face.IsValid() && Face->GetOwner() == Car))) return;
		Unscrew();
		if (Want.IsEmpty()) return;
		const float S = P->Scale * PlateSize;
		const auto Behind = [P](float Out) { return FVector(P->Left, -(P->Back + Out), P->Up); };
		Frame = Board(*Car, Behind(1.f), FVector(68., 2.5, 22.) * FVector(S, 1., S), Frames[Level]);
		Face = Board(*Car, Behind(2.f), FVector(63., 2.5, 17.) * FVector(S, 1., S), FLinearColor(.9f, .82f, .62f));
		UTextRenderComponent* T = NewObject<UTextRenderComponent>(Car);
		T->SetMobility(EComponentMobility::Movable);
		T->SetHorizontalAlignment(EHTA_Center);
		T->SetVerticalAlignment(EVRTA_TextCenter);
		// Nine letters have to fit on it as well as two.
		T->SetWorldSize(FMath::Min(17.f, 58.f / FMath::Max(P->Words[Level].Len(), 1) * 1.55f) * S);
		T->SetTextRenderColor(FColor(12, 32, 60));
		T->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		T->SetCastShadow(false);
		T->SetupAttachment(Car->GetBody());
		T->SetRelativeLocation(Behind(3.8f));
		T->SetRelativeRotation(FRotator(0., -90., 0.)); // readable from behind
		T->RegisterComponent();
		T->SetText(FText::FromString(P->Words[Level]));
		Words = T;
		Shown = Want;
	}

	/** A trip that was won just now may have brought one. */
	void CountPlates(ARoadTrip& Trip)
	{
		const int32 Now = PlatesFound(), Was = FMath::RoundToInt(Book().Note("Plate.Counted"));
		if (Now <= Was) return;
		Trip.Upgrades().Count("Plates", float(Now - Was));
		Book().SetNote("Plate.Counted", float(Now));
		Book().SetNote("Scrap.News", float(News() + Now - Was));
		const FPlate* P = PlateOf(FTripMeta::OnRoad(Trip));
		if (const int32 L = P ? Worn(P->Car) : -1; L >= 0) Trip.Say(TEXT("New license plate: ") + P->Words[L]);
	}

	// ---------------------------------------------------------------- letters

	static float At(FName Driver) { return Book().Note(Key(TEXT("Letter.At."), Driver)); }

	float Done(const FLetter& L, const ARoadTrip* Trip) const
	{
		const bool bHere = Trip && Who == L.Driver && !bFresh && !bAnswered;
		if (!L.bTotal) return bHere ? Trip->Meta.Counts().FindRef(L.Count) : 0.f;
		return At(L.Driver) + (bHere ? FMath::Max(Book().Total(L.Count) - Book().Note(Key(TEXT("Letter.From."), L.Driver)), 0.f) : 0.f);
	}

	/** Puts what this trip has done so far into the book. Twice is no harm, because it only counts from the last time on. */
	void Commit(const ARoadTrip& Trip)
	{
		const FLetter* L = Who.IsNone() || bFresh || bAnswered ? nullptr : Open(Who);
		if (!L || !L->bTotal) return;
		Book().SetNote(Key(TEXT("Letter.At."), Who), Done(*L, &Trip));
		Book().SetNote(Key(TEXT("Letter.From."), Who), Book().Total(L->Count));
	}

	void Answer(ARoadTrip& Trip, const FLetter& L)
	{
		bAnswered = true;
		Book().SetNote(Key(TEXT("Letter.Done."), L.Driver), float(L.Number));
		Book().SetNote(Key(TEXT("Letter.At."), L.Driver), 0.f);
		Book().SetNote("Scrap.News", float(News() + 1));
		Book().Pay(L.Money);
		Trip.Upgrades().Count("Letters", 1.f);
		FTripSave::Soon();
		const FString From = FTripBook::TitleOf("Driver", L.Driver);
		Trip.Say(L.Number < PerDriver ? FString::Printf(TEXT("%s says thank you and sends %d in gas money"), *From, L.Money) : From + TEXT(" is a friend now and sends parcels"), true);
		Trip.Noise2D("LootEpic");
		if (Trip.Fx() && Trip.Car()) Trip.Fx()->Confetti(Trip.Car()->GetActorLocation() + FVector(0., 0., 260.), 40);
	}

	void CheckLetter(ARoadTrip& Trip)
	{
		if (!bLetters || Who.IsNone() || bAnswered) return;
		const FLetter* L = Open(Who);
		if (!L) return;
		if (bFresh) { bFresh = false; Book().SetNote(Key(TEXT("Letter.From."), Who), Book().Total(L->Count)); }
		if (!bTold && Trip.News.RoundSeconds > 6.f) { bTold = true; Trip.Say(TEXT("Letter from ") + FTripBook::TitleOf("Driver", Who) + TEXT(": ") + L->Ask); }
		if (Done(*L, &Trip) >= L->Need) Answer(Trip, *L);
	}

	// ---------------------------------------------------------------- the trip

	virtual void Start(ARoadTrip& Trip) override
	{
		Unscrew();
		Road = &Trip;
		Look = 0.f; Sent = 0; bAnswered = bTold = false; bFresh = true;
		// A fair trip is the same for everybody, so nobody gets post there.
		Who = Book().Loan.bFair ? FName() : Trip.DriverName();
		Screw(Trip);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if ((Look -= Dt) > 0.f) return;
		Look = .5f;
		Screw(Trip);
		CheckLetter(Trip);
		if (!bParcels || Who.IsNone()) return;
		const float Minute = Trip.News.RoundSeconds / 60.f;
		const TArray<FName> All = Friends();
		// One parcel, and a second one later for somebody with many friends.
		const int32 Due = !All.Num() || Minute < ParcelMinute ? 0 : All.Num() >= 8 && Minute >= ParcelMinute * 3.f ? 2 : 1;
		if (Sent < Due) { ++Sent; Parcel(Trip, All[int32((uint32(Trip.Seed()) * 7u + uint32(Sent) * 5u) % uint32(All.Num()))]); }
	}

	virtual void End(ARoadTrip& Trip) override
	{
		// The book has to know the very end of the trip first, such as the win.
		for (FTripGoal Goal; Book().Look(Trip.Meta.Counts(), Goal);) {}
		CountPlates(Trip);
		CheckLetter(Trip);
		Commit(Trip);
		Screw(Trip);
	}

	virtual void Leave() override { Unscrew(); Road = nullptr; Who = FName(); Look = 0.f; Sent = 0; bAnswered = bTold = bFresh = false; }

	virtual void Keep(FJsonObject& Out) const override
	{
		// A trip that waits may be paid out without going on, and then the letter keeps what it has.
		if (Road.IsValid()) const_cast<FTripScrapbook*>(this)->Commit(*Road);
		Out.SetBoolField(TEXT("answered"), bAnswered);
		Out.SetNumberField(TEXT("sent"), Sent);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		From.TryGetBoolField(TEXT("answered"), bAnswered);
		From.TryGetNumberField(TEXT("sent"), Sent);
		// What was counted before the break is in the book already, and where it stopped too.
		bFresh = false; bTold = true;
	}

	/** Something from a friend. */
	static void Send(ARoadTrip& Trip, FName From)
	{
		Read();
		const FGift* G = Gifts.Find(From);
		if (!G || !Trip.Car()) return;
		++Parcels;
		const FVector At = Trip.Car()->GetActorLocation();
		const FVector2f Front = Trip.Ahead(16.f);
		const FVector There(Front.X, Front.Y, Trip.FloorAt(Front));
		if (G->Kind == "Snack") Trip.HealCar(Trip.CarMax() * .3f);
		else if (G->Kind == "Fuel") Trip.Car()->AddBoost(1.f);
		else if (G->Kind == "Money") Trip.Upgrades().Money.Burst(Trip, There, 14, 7.f);
		else if (G->Kind == "Gold" && Trip.Loot()) Trip.Loot()->DropGold(There);
		else if (G->Kind == "Box" && Trip.Loot()) Trip.Loot()->Drop(There, false);
		else if (G->Kind == "Bang") Trip.Blast(26.f, 90.f + 30.f * Trip.Wave());
		if (Trip.Fx()) { Trip.Fx()->Ring(At + FVector(0., 0., 40.), G->Kind == "Bang" ? 2600.f : 1200.f, FLinearColor(1.f, .82f, .2f), .7f); Trip.Fx()->Confetti(At + FVector(0., 0., 260.), 24); }
		Trip.Noise2D("LootRare");
		Trip.Say(FString::Printf(TEXT("A parcel from %s: %s"), *FTripBook::TitleOf("Driver", From), *G->Title));
	}

	// ---------------------------------------------------------------- the page

	struct FShelf : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("Letters"), TEXT("License plates"), TEXT("Recipes"), TEXT("Bosses") }; }
		virtual int32 Columns() const override { return 6; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override { return Filter == 1 ? PlateTiles() : Filter == 2 ? RecipeTiles() : Filter == 3 ? TripScrapbook::PhotoTiles() : LetterTiles(); }

		static TArray<FTripTile> PlateTiles()
		{
			TArray<FTripTile> Out;
			for (const FPlate& P : Plates()) for (int32 i = 0; i < PlateLevels; ++i)
			{
				FTripTile T;
				const FString Car = FTripBook::TitleOf("Car", P.Car);
				T.Name = Key(TEXT(""), P.Car, *(TEXT("@") + PlateLevel[i].ToString()));
				T.bOpen = HasPlate(P.Car, i); T.bCar = true; T.Color = Frames[i];
				T.Icon = P.Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(P.Car);
				T.Title = T.bOpen ? P.Words[i] : Car;
				T.What = T.bOpen ? FString::Printf(TEXT("%s, finished on %s. It hangs at the back of this car for everybody to see"), *Car, LevelWords[i]) : FString(TEXT("A license plate for the back of this car"));
				T.How = FString::Printf(TEXT("Finish a trip on %s with this car: %s"), LevelWords[i], *Car);
				T.Note = FString(LevelWords[i]).Left(1).ToUpper() + FString(LevelWords[i]).Mid(1);
				T.bPicked = T.bOpen && Worn(P.Car) == i;
				Out.Add(T);
			}
			return Out;
		}

		static TArray<FTripTile> LetterTiles()
		{
			TArray<FTripTile> Out;
			const FTripScrapbook& Me = static_cast<const FTripScrapbook&>(TheTripScrapbook());
			for (const FLetter& L : Letters())
			{
				FTripTile T;
				const FString From = FTripBook::TitleOf("Driver", L.Driver);
				const int32 N = Answered(L.Driver);
				const bool bHere = Book().IsOpenAlways("Driver", L.Driver);
				T.Name = L.Name; T.Icon = FChallenges::Icon(L.Driver); T.Title = L.Title;
				T.Note = N >= L.Number ? FString(TEXT("Answered")) : N + 1 == L.Number && bHere ? FString(TEXT("Waiting")) : FString();
				if (N >= L.Number) T.What = L.Text + TEXT("\n\n") + (L.Number == PerDriver ? From + TEXT(" is a friend now and sends a parcel on some trips") : TEXT("Answered. ") + From + TEXT(" sent ") + Count(float(L.Money)) + TEXT(" in gas money"));
				else if (N + 1 == L.Number && bHere)
				{
					T.What = L.Text + TEXT("\n\n") + L.Ask + TEXT(" with ") + From;
					if (L.Need > 1.f) T.What += FString::Printf(TEXT(". %s of %s"), *Count(FMath::Min(Me.Done(L, Me.Trip()), L.Need)), *Count(L.Need));
				}
				else { T.bHidden = true; T.bOpen = false; T.What = !bHere ? From + TEXT(" writes as soon as you have met") : From + TEXT(" writes again when the last letter is answered"); }
				Out.Add(T);
			}
			// Those that wait for an answer come first.
			Out.StableSort([](const FTripTile& A, const FTripTile& B) { return (A.Note == TEXT("Waiting")) > (B.Note == TEXT("Waiting")); });
			return Out;
		}

		static TArray<FTripTile> RecipeTiles()
		{
			TArray<FTripTile> Out;
			for (const TripRecipes::FRow& R : TripRecipes::All())
			{
				FTripTile T;
				T.Name = R.Name; T.Title = R.Title; T.Color = R.Color; T.Icon = FLootScreen::Icon(R.A);
				T.bOpen = TripRecipes::Known(R.Name); T.bHidden = !T.bOpen;
				T.What = T.bOpen ? FTripBook::TitleOf("Card", R.A) + TEXT(" and ") + FTripBook::TitleOf("Card", R.B).ToLower() + TEXT("\n\n") + R.What : R.Hint + TEXT("\n\nCarry the right two things at once to find this recipe");
				Out.Add(T);
			}
			return Out;
		}

		static bool Split(const FTripTile& T, FName& Car, int32& Level)
		{
			FString A, B;
			if (!T.Name.ToString().Split(TEXT("@"), &A, &B)) return false;
			Car = FName(*A); Level = -1;
			for (int32 i = 0; i < PlateLevels; ++i) if (PlateLevel[i] == FName(*B)) Level = i;
			return Level >= 0 && T.bOpen;
		}

		virtual FString Verb(const FTripTile& T) const override { FName Car; int32 L; return !Split(T, Car, L) ? FString() : T.bPicked ? TEXT("Take it off") : TEXT("Put it on"); }

		virtual bool Take(ARoadTrip& Trip, const FTripTile& T) override
		{
			FName Car; int32 L;
			if (!Split(T, Car, L)) return false;
			Book().SetNote(Key(TEXT("Plate.Wear."), Car), T.bPicked ? -1.f : float(L + 1));
			return true;
		}

		virtual FString Line() const override
		{
			return FString::Printf(TEXT("%d of %d letters answered, %d of %d license plates, %d of %d recipes, %d of %d bosses"), LettersAnswered(), Letters().Num(), PlatesFound(), Plates().Num() * PlateLevels, TripRecipes::Found(), TripRecipes::All().Num(), TripBossPhotos::Taken(), TripBossPhotos::Most());
		}
	} Shelf;

	/** The one on the road, for the page. */
	TWeakObjectPtr<ARoadTrip> Road;
	const ARoadTrip* Trip() const { return Road.Get(); }

	virtual FTripTilePage* Page(ETripShelf Of) override { return Of == ETripShelf::Scrapbook && Letters().Num() ? &Shelf : nullptr; }
};

FTripExtra& TheTripScrapbook() { static FTripScrapbook Only; return Only; }

namespace { FTripScrapbook& Mine() { return static_cast<FTripScrapbook&>(TheTripScrapbook()); } }

float TripScrapbook::Progress(FName Driver, const ARoadTrip* Trip) { const FLetter* L = Open(Driver); return L ? Mine().Done(*L, Trip) : 0.f; }
FString TripScrapbook::OnCar() { FString Words = Mine().Shown, Rest; Words.Split(TEXT("/"), &Words, &Rest); return Words; }

void TripScrapbook::Parcel(ARoadTrip& Trip, FName From) { FTripScrapbook::Send(Trip, From); }

namespace
{
	bool OnRoad(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowScrapbookPage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnRoad(World); }

	FTunePageMaker ScrapbookTunePage(TEXT("Survival scrapbook"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		P.Switch(TEXT("License plates on the cars"), "TripPlates", [] { return bPlates; }, [](bool b) { bPlates = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Size of a license plate"), TEXT("x"), "TripPlateSize", .1, .5, 3, 1, [] { return PlateSize; }, [](double V) { PlateSize = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Try the next license plate"), [] { ShowPlate = ShowPlate >= PlateLevels - 1 ? -1 : ShowPlate + 1; }, [] { return ShowPlate < 0 ? FString(TEXT("The one you earned")) : FString(LevelWords[ShowPlate]); }).Live();
		P.Action(TEXT("Get all license plates"), [] { for (const FPlate& X : Plates()) for (const FName L : PlateLevel) Book().SetNote(Key(TEXT("Plate.Given."), X.Car, *(TEXT("@") + L.ToString())), 1.f); },
			[] { return FString::Printf(TEXT("%d of %d"), PlatesFound(), Plates().Num() * PlateLevels); }).Live();
		P.Switch(TEXT("Letters from drivers"), "TripLetters", [] { return bLetters; }, [](bool b) { bLetters = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Answer this driver's letter now"), [Trip] { if (ARoadTrip* T = Trip()) if (const FLetter* L = Open(T->DriverName())) Mine().Answer(*T, *L); },
			[Trip] { const ARoadTrip* T = Trip(); const FLetter* L = T ? Open(T->DriverName()) : nullptr; return L ? L->Title + FString::Printf(TEXT(" (%s of %s)"), *Count(Mine().Done(*L, T)), *Count(L->Need)) : FString(TEXT("None")); }).Live().When(OnRoad);
		P.Action(TEXT("Answer all letters"), [] { for (const FLetter& L : Letters()) Book().SetNote(Key(TEXT("Letter.Done."), L.Driver), float(PerDriver)); },
			[] { return FString::Printf(TEXT("%d of %d"), LettersAnswered(), Letters().Num()); }).Live();
		P.Switch(TEXT("Parcels from friends"), "TripParcels", [] { return bParcels; }, [](bool b) { bParcels = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Minute of the first parcel"), TEXT("min"), "TripParcelMinute", .5, .5, 15, 1, [] { return ParcelMinute; }, [](double V) { ParcelMinute = float(V); }).Starts(4).EveryCar();
		P.Action(TEXT("Send a parcel now"), [Trip] { static int32 Next = 0; if (ARoadTrip* T = Trip()) { TArray<FName> All; for (const FLetter& L : Letters()) All.AddUnique(L.Driver); Parcel(*T, All[Next++ % All.Num()]); } },
			[] { return FString::Printf(TEXT("%d sent"), Parcels); }).Live().When(OnRoad);
		P.Action(TEXT("Forget all letters and given plates"), []
		{
			Book().Prune([](FName K) { const FString S = K.ToString(); return S.StartsWith(TEXT("Letter.")) || S.StartsWith(TEXT("Plate.")) || S.StartsWith(TEXT("Scrap.")); });
		}).Live();
	}, ShowScrapbookPage);
}
