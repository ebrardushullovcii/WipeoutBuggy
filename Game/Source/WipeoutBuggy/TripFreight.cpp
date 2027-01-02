// Freight: pick one of three things to deliver before a trip, and keep it whole on the way. What there is stands in data/trip_freight.csv, and who sends it in data/trip_customers.csv.
// A new one needs a line in the table and a picture. Its rules are explained in TripFreight.h.
#include "TripFreight.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "MenuKit.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripFreight;

namespace
{
	TArray<FPiece> KeptPieces;
	TArray<FCustomer> KeptCustomers;

	FTripBook& Book() { return FTripBook::Get(); }
	FName Key(const TCHAR* What, FName Of) { return FName(*(FString(TEXT("Freight.")) + What + TEXT(".") + Of.ToString())); }
	int32 PlaceOf(FName Piece) { return All().IndexOfByPredicate([Piece](const FPiece& P) { return P.Name == Piece; }); }
	FString Percent(float Share) { return FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Share * 100.f)); }
	FString Bosses(int32 N) { return N == 1 ? FString(TEXT("1 boss")) : FString::Printf(TEXT("%d bosses"), N); }
	FLinearColor ColorOf(FName Customer)
	{
		static const FLinearColor Colors[] = { Sign::Hex(0xC8507A), Sign::Hex(0x2F7DB8), Sign::Hex(0x3C8F3F), Sign::Hex(0x8A5A2B), Sign::Hex(0xD9620F), Sign::Hex(0x5B4AA0) };
		const int32 i = Customers().IndexOfByPredicate([Customer](const FCustomer& C) { return C.Name == Customer; });
		return Colors[FMath::Max(i, 0) % UE_ARRAY_COUNT(Colors)];
	}
	/** What all of it pays on the level that was picked. */
	int32 Worth(const FPiece& P, float Level) { return FMath::RoundToInt(P.Pay * PayMore * Level / 10.f) * 10; }
	bool IsGold(FName Customer) { return For(Customer) >= GoldAt; }
}

const TArray<FPiece>& TripFreight::All()
{
	if (KeptPieces.Num()) return KeptPieces;
	TripTables::Read(TEXT("trip_freight.csv"), [](const FDataRow& R)
	{
		FPiece P;
		P.Name = FName(*R.Cells[0]); P.Customer = R.Name("Customer"); P.Title = R.Text("DisplayName"); P.What = R.Text("What"); P.Good = R.Text("Good"); P.Bad = R.Text("Bad"); P.Ouch = R.Text("Ouch"); P.Icon = R.Text("Icon");
		P.Stops = FMath::Max(R.Int("Stops"), 1); P.Pay = R.Int("Pay"); P.Rules = TripRules::In(R.Text("Rules")); P.Stats = TripRules::In(R.Text("Stats"));
		P.Trim.Name = P.Name; P.Trim.Piece = R.Name("Piece"); P.Trim.Clip = R.Name("Clip"); P.Trim.Kind = TripTrims::EKind::Tow; P.Trim.Move = TripTrims::EMove::Wheels; P.Trim.Title = P.Title; P.Trim.Icon = P.Icon;
		P.Trim.Scale = R.Num("Scale"); P.Trim.Up = R.Num("Up");
		KeptPieces.Add(P);
	});
	return KeptPieces;
}

const TArray<FCustomer>& TripFreight::Customers()
{
	if (KeptCustomers.Num()) return KeptCustomers;
	TripTables::Read(TEXT("trip_customers.csv"), [](const FDataRow& R)
	{
		KeptCustomers.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), R.Text("Sign"), R.Text("Good"), R.Text("Bad"), R.Text("What"), R.Text("Icon"), TripRules::In(R.Text("Better")), TripRules::In(R.Text("Worse")) });
	});
	return KeptCustomers;
}

const FPiece* TripFreight::Find(FName Name) { return Name.IsNone() ? nullptr : All().FindByPredicate([Name](const FPiece& P) { return P.Name == Name; }); }
const FCustomer* TripFreight::Customer(FName Name) { return Name.IsNone() ? nullptr : Customers().FindByPredicate([Name](const FCustomer& C) { return C.Name == Name; }); }
int32 TripFreight::For(FName Customer) { return FMath::RoundToInt(Book().Note(Key(TEXT("For"), Customer))); }
float TripFreight::Best(FName Piece) { return Book().Note(Key(TEXT("Best"), Piece)); }
void TripFreight::Reload() { KeptPieces.Reset(); KeptCustomers.Reset(); }
bool TripFreight::IsOpen() { return bFreight && Book().IsOpenAlways("Feature", "Freight"); }

bool TripFreight::IsKnown(const FPiece& P)
{
	int32 Before = 0;
	for (const FPiece& X : All()) { if (&X == &P) break; Before += X.Customer == P.Customer; }
	static constexpr int32 After[] = { 0, 1, 3 };
	return For(P.Customer) >= After[FMath::Min(Before, 2)];
}

/** Always the same for the same number, so a look into the garage changes nothing. No two are from the same customer. */
TArray<FName> TripFreight::Board()
{
	FRandomStream Dice(FMath::RoundToInt(Book().Note("Freight.Board")) * 7919 + 101);
	TArray<const FPiece*> Can;
	for (const FPiece& P : All()) if (IsKnown(P)) Can.Add(&P);
	TArray<FName> Out;
	while (Out.Num() < Offers && Can.Num())
	{
		const FPiece* P = Can[Dice.RandHelper(Can.Num())];
		Out.Add(P->Name);
		Can.RemoveAll([P](const FPiece* X) { return X->Customer == P->Customer; });
	}
	return Out;
}

FName TripFreight::Picked()
{
	const int32 i = FMath::RoundToInt(Book().Note("Freight.Pick")) - 1;
	return All().IsValidIndex(i) ? All()[i].Name : NAME_None;
}

bool TripFreight::Pick(FName Piece)
{
	if (!Piece.IsNone() && !Board().Contains(Piece)) return false;
	Book().SetNote("Freight.Pick", float(PlaceOf(Piece) + 1));
	return true;
}

void TripFreight::NewBoard() { Book().SetNote("Freight.Pick", 0.f); Book().SetNote("Freight.Board", Book().Note("Freight.Board") + 1.f); }

FName TripFreight::Sign()
{
	const int32 i = FMath::RoundToInt(Book().Note("Freight.Sign")) - 1;
	return Customers().IsValidIndex(i) && For(Customers()[i].Name) >= SignAt ? Customers()[i].Name : NAME_None;
}

bool TripFreight::WearSign(FName Of)
{
	if (!Of.IsNone() && For(Of) < SignAt) return false;
	Book().SetNote("Freight.Sign", float(Customers().IndexOfByPredicate([Of](const FCustomer& C) { return C.Name == Of; }) + 1));
	return true;
}

/** The trip calls it like every other extra. */
struct FTripFreight : FTripExtra
{
	FNow Now;
	/** The rules of this one, or of whatever the surprise is. */
	TArray<FTripRule> Rules;
	FTripMoves Did;
	/** What was picked only counts once the trip drives off, because the one behind the garage is there before that. */
	bool bLoaded = false, bOnTheWay = false, bEnded = false;
	float Look = 0.f, Ring = 0.f, Kills = 0.f, Usual = 0.f, Cry = 0.f, Fall = 0.f, Gone = 0.f;
	int32 Close = 0;
	FString Shout;
	TripTrims::FTrim Hangs;

	virtual FName Name() const override { return "Freight"; }
	virtual void Start(ARoadTrip& Trip) override { Leave(); *this = FTripFreight(); Did.Reset(); }
	virtual void Leave() override { TripTrims::Haul(nullptr); }

	const FPiece* Piece() const { return Now.bDelivered || Now.bLost ? nullptr : Find(Now.Piece); }

	void Load(ARoadTrip& Trip)
	{
		bLoaded = true;
		if (!TripDares::IsOrdinary() || Book().Loan.bFair || (!IsOpen() && Try.IsNone())) return;
		bOnTheWay = true;
		const FPiece* P = Find(!Try.IsNone() ? Try : Picked());
		if (P) { Now = FNow(); Now.Piece = P->Name; Now.ToGo = P->Stops; Unpack(*P, FMath::RoundToInt(Book().Note("Freight.Board")) * 31 + Trip.Journey.Lands.Num() * 7 + PlaceOf(P->Name)); }
		Trip.Meta.Refresh(Trip);
		if (P) Trip.Say(P->Title + TEXT("   /   ") + Bosses(P->Stops) + TEXT(" to go"));
	}

	int32 Chance = 0;
	void Unpack(const FPiece& P, int32 With)
	{
		Chance = With; Rules = P.Rules; Ring = 0.f;
		if (Rules.ContainsByPredicate([](const FTripRule& R) { return R.What == "Surprise"; }))
		{
			TArray<const FPiece*> Can;
			for (const FPiece& X : All()) if (X.Name != P.Name && !X.Rules.ContainsByPredicate([](const FTripRule& R) { return R.What == "Blast" || R.What == "Ring"; })) Can.Add(&X);
			if (Can.Num()) { const FPiece* X = Can[With % Can.Num()]; Rules = X->Rules; }
		}
		Hangs = P.Trim;
		TripTrims::Haul(&Hangs);
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		if (!bOnTheWay) return;
		if (const FPiece* P = Piece()) for (const FTripRule& S : P->Stats) Put(S.What, S.Num(0));
		if (const FCustomer* C = Customer(TripFreight::Sign()))
		{
			const bool bGold = IsGold(C->Name);
			for (const FTripRule& S : C->Better) Put(S.What, S.Num(0) * (bGold ? 1.5f : 1.f));
			for (const FTripRule& S : C->Worse) Put(S.What, S.Num(0) * (bGold ? .5f : 1.f));
		}
	}

	/** So much of it goes in this step. Less than nothing mends it. */
	float Cost(ARoadTrip& Trip, const TArray<FTripRule>& Of, bool bFair, float Dt) const
	{
		float Out = 0.f;
		const float Kmh = Did.Speed * 3.6f;
		for (const FTripRule& R : Of)
		{
			const FName W = R.What;
			if (W == "Hurt") Out += Did.Hurt * R.Num(0);
			else if (W == "Land") { if (Did.bLanded && Did.Air > .55f) Out += R.Num(0) * FMath::Clamp(Did.Air, .6f, 2.f); }
			else if (W == "Ram") Out += R.Num(0) * Did.Rams;
			else if (!bFair) continue;
			else if (W == "Always") Out += R.Num(0) * Dt;
			else if (W == "Drift") { if (Trip.Car()->GetState().bDrifting) Out += R.Num(0) * Dt; }
			else if (W == "Boost") { if (Did.bBoost) Out += R.Num(0) * Dt; }
			else if (W == "Slow") { if (Kmh < R.Num(0) && !Did.bAir) Out += R.Num(1) * Dt; }
			else if (W == "Fast") { if (Kmh > R.Num(0)) Out += R.Num(1) * Dt; }
			else if (W == "Near") { if (Close >= R.Num(0)) Out += R.Num(1) * Dt; }
			else if (W == "Quiet") { if (Kills < R.Num(0) * Usual && Trip.News.RoundSeconds > 30.f) Out += R.Num(1) * Dt; }
		}
		return Out;
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (!bLoaded) Load(Trip);
		Gone -= Dt;
		const FPiece* P = Piece();
		if ((!P && !bMeter) || Trip.IsOver()) return;
		Did.Read(Trip, Dt);
		const float Time = Trip.News.RoundSeconds;
		// The start and the second after a boss aren't anybody's fault.
		const bool bFair = Time > 6.f && Trip.Moment.HoldLeft <= 0.f;
		Kills = FMath::Lerp(Kills, float(Did.Kills) / FMath::Max(Dt, .001f), 1.f - FMath::Exp(-Dt / 1.5f)); Usual = FMath::Lerp(Usual, Kills, 1.f - FMath::Exp(-Dt / 45.f));
		if ((Look -= Dt) <= 0.f) { Look = .25f; Close = 0; for (const FSurfer* S : Trip.Crowd()->Gather(Did.C, 700.f)) Close += !S->bDead; }
		if (bMeter) for (const FPiece& X : All()) if (Trip.BossCount < X.Stops) { float& Left = Meter.FindOrAdd(X.Name, 1.f); Left = FMath::Min(Left - Cost(Trip, X.Rules, bFair, Dt), 1.f); }
		if (!P) return;
		const float Less = Cost(Trip, Rules, bFair, Dt);
		if (Less > 0.f) { Now.Whole -= Less * Fragile; Fall += Less * Fragile; }
		else Now.Whole = FMath::Min(Now.Whole - Less, 1.f);
		if (const FTripRule* R = Rules.FindByPredicate([](const FTripRule& X) { return X.What == "Ring"; }); R && bFair && (Ring += Dt) > R->Num(0)) { Ring = 0.f; Rings(Trip); }
		if (P->Name == "Snowman") { const float Left = .45f + .55f * Now.Whole; Hangs.Scale = P->Trim.Scale * Left; Hangs.Up = P->Trim.Up * Left; }
		// It says so, but not all the time.
		Cry -= Dt; Fall = FMath::Max(Fall - Dt * .002f, 0.f);
		if (Fall > .03f && Cry <= 0.f) { Fall = 0.f; Cry = 5.f; Shout = P->Ouch; Trip.Noise2D("TripSwap", .5f); }
		if (Now.Whole > 0.f) return;
		Now.Whole = 0.f; Now.bLost = true; Gone = 5.f;
		TripTrims::Haul(nullptr);
		Trip.Meta.Count("FreightLost", 1.f);
		const FTripRule* Blast = Rules.FindByPredicate([](const FTripRule& R) { return R.What == "Blast"; });
		if (Blast)
		{
			const FVector At = Did.At - FVector(Did.Way.X, Did.Way.Y, 0.) * 250.;
			Trip.Meta.Stunts.Bang(Trip, Trip.Meta, At, 22.f, 400.f, .8f, "Freight", FLinearColor(1.f, .42f, .05f), 1500.f);
			Trip.Fx()->Confetti(At + FVector(0, 0, 200), 90);
			Trip.Noise2D("ChainBoom");
			Trip.HurtCar(FMath::Min(Blast->Num(0) * Trip.CarMax(), Trip.CarHealth() * .5f) / FMath::Max(Trip.Journey.Level.Hits, .1f), TEXT("Freight"));
		}
		else Trip.Noise2D("TripJobFails");
		Trip.Say((Blast ? TEXT("Happy birthday   /   ") : TEXT("Nothing left to deliver   /   ")) + P->Title, true);
		Trip.Meta.Refresh(Trip);
	}

	void Rings(ARoadTrip& Trip)
	{
		const double Clock = Trip.GetWorld()->GetTimeSeconds();
		for (FSurfer* S : Trip.Crowd()->Gather(Did.C, 1500.f)) if (!S->bDead && !S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Clock + 2.5); S->StopClip = ESurferClip::Cheer; }
		Trip.Fx()->Ring(Did.At, 1500.f, FLinearColor(1.f, .25f, .2f), .6f);
		Trip.Noise2D("SpeakerLoud", .6f);
		Shout = TEXT("Ring ring!"); Cry = 3.f;
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		const FPiece* P = Piece();
		if (!P || --Now.ToGo > 0) return;
		Now.ToGo = 0; Now.bDelivered = true; Gone = 6.f;
		TripTrims::Haul(nullptr);
		const bool bWhole = Now.Whole >= .8f;
		Now.Paid = FMath::Max(FMath::RoundToInt(Worth(*P, Trip.Journey.Level.Money) * Now.Whole * (bWhole ? 1.25f : 1.f)), 1);
		const int32 Did4 = For(P->Customer) + 1;
		const bool bFirst = Best(P->Name) <= 0.f;
		Book().SetNote(Key(TEXT("For"), P->Customer), float(Did4));
		Book().SetNote(Key(TEXT("Best"), P->Name), FMath::Max(Best(P->Name), Now.Whole));
		FTripMeta& Meta = Trip.Meta;
		Meta.Count("Money", float(Now.Paid));
		Meta.Count("Freight", 1.f);
		if (bWhole) Meta.Count("FreightWhole", 1.f);
		if (bWhole && (Trip.Journey.Level.Name == "Hard" || Trip.Journey.Level.Name == "Wipeout")) Meta.Count("FreightHard", 1.f);
		if (bFirst) Meta.Count("FreightKinds", 1.f);
		if (Did4 == SignAt) Meta.Count("FreightSigns", 1.f);
		if (Did4 == GoldAt) Meta.Count("FreightGold", 1.f);
		Meta.Refresh(Trip);
		Trip.Fx()->Confetti(Trip.Car()->GetActorLocation() + FVector(0, 0, 180), 60);
		Trip.Noise2D("TripJobDone");
	}

	virtual void End(ARoadTrip& Trip) override
	{
		if (!bOnTheWay || bEnded || !Try.IsNone()) return;
		// Whoever wrecks on the way can try the same again. Otherwise there are three new ones.
		if (Piece() && !Trip.bWonTrip) return;
		bEnded = true; NewBoard();
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		if (!bOnTheWay) return;
		Out.SetStringField(TEXT("piece"), Now.Piece.ToString()); Out.SetNumberField(TEXT("whole"), Now.Whole); Out.SetNumberField(TEXT("toGo"), Now.ToGo); Out.SetNumberField(TEXT("paid"), Now.Paid); Out.SetNumberField(TEXT("chance"), Chance);
		Out.SetBoolField(TEXT("delivered"), Now.bDelivered); Out.SetBoolField(TEXT("lost"), Now.bLost);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		bLoaded = true;
		FString Which; double V = 0.;
		if (!From.TryGetStringField(TEXT("piece"), Which)) return;
		const auto Num = [&](const TCHAR* Of) { V = 0.; From.TryGetNumberField(Of, V); return float(V); };
		bOnTheWay = true;
		Now.Piece = FName(*Which); Now.Whole = Num(TEXT("whole")); Now.ToGo = int32(Num(TEXT("toGo"))); Now.Paid = int32(Num(TEXT("paid")));
		From.TryGetBoolField(TEXT("delivered"), Now.bDelivered); From.TryGetBoolField(TEXT("lost"), Now.bLost);
		if (const FPiece* P = Piece()) Unpack(*P, int32(Num(TEXT("chance"))));
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		const FPiece* Of = Find(Now.Piece);
		if (!Of || (!Piece() && Gone <= 0.f)) return;
		const FVector2f Size(330.f, 92.f), At(30.f, TripExtras::PlaceLeft(Size.Y));
		TripExtras::Cover(At, Size);
		const bool bCries = Piece() && Cry > 3.4f && !Shout.IsEmpty();
		P.Plate(EPlate::Navy, At, Size);
		P.Circle(At + FVector2f(46, 46), 35.f, ColorOf(Of->Customer), 3.f, Ink);
		const float Shake = bCries && !FGameSettings::Live.bCalm ? 3.f * FMath::Sin(Trip.News.RoundSeconds * 40.f) : 0.f;
		P.Standing(Of->Icon, At + FVector2f(17.f + Shake, 17.f), { 58, 58 });
		const FString Line = Now.bDelivered ? FString::Printf(TEXT("Delivered! +%d"), Now.Paid) : Now.bLost ? FString(TEXT("Nothing left")) : bCries ? Shout : Of->Title;
		P.Text(Line, At + FVector2f(92, 12), EFont::Sign, Fit(Line, EFont::Sign, 24, 222.f), Now.bLost || bCries ? Hex(0xFF8A70) : Mustard);
		P.Bar(At + FVector2f(92, 48), { 222, 24 }, Now.Whole, Now.Whole > .6f ? Teal : Now.Whole > .3f ? Mustard : Red, 8, true);
		P.Text(Percent(Now.Whole), At + FVector2f(104, 48), EFont::Black, 19, Cream, EAlign::Left, 3);
		if (Piece()) P.Text(Now.ToGo == 1 ? FString(TEXT("next boss")) : Bosses(Now.ToGo), At + FVector2f(304, 48), EFont::Black, 19, Cream, EAlign::Right, 3);
	}

	// ---------------------------------------------------------------- the page

	struct FShelf : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("Today's board"), TEXT("Signs"), TEXT("Delivered") }; }
		virtual int32 Columns() const override { return 3; }
		static float Level() { return TripRoutes::Level(Book().Hardness()).Money; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			if (Filter == 0)
				for (const FName N : Board())
				{
					const FPiece& Of = *Find(N);
					FTripTile T;
					T.Name = N; T.Title = Of.Title; T.Icon = Of.Icon; T.Color = ColorOf(Of.Customer); T.bDisc = true; T.bPicked = Picked() == N;
					T.Note = Sign::Number(Worth(Of, Level())); T.bCosts = true;
					T.What = Of.What + TEXT("\nGood: ") + Of.Good + TEXT("\nBad: ") + Of.Bad + TEXT("\nIt arrives when ") + Bosses(Of.Stops) + (Of.Stops == 1 ? TEXT(" is beaten") : TEXT(" are beaten"));
					Out.Add(T);
				}
			else if (Filter == 1)
				for (const FCustomer& C : Customers())
				{
					FTripTile T;
					const int32 N = For(C.Name); const bool bGold = N >= GoldAt;
					T.Name = C.Name; T.Title = C.Sign; T.Icon = C.Icon; T.Color = bGold ? Sign::Hex(0xD89A12) : ColorOf(C.Name); T.bDisc = true; T.bPicked = TripFreight::Sign() == C.Name; T.bOpen = N >= SignAt;
					T.Note = bGold ? FString(TEXT("Golden")) : FString::Printf(TEXT("%d of %d"), N, N >= SignAt ? GoldAt : SignAt);
					T.What = C.Title + TEXT(". ") + C.What + TEXT("\nGood: ") + C.Good + TEXT("\nBad: ") + C.Bad + (bGold ? TEXT("\nGolden: the good side is half as much again, and the bad side only half") : TEXT("\nOnly one sign fits on the door"));
					T.How = FString::Printf(TEXT("Deliver %d things for %s"), SignAt, *C.Title); T.Now = float(N); T.Need = float(SignAt);
					Out.Add(T);
				}
			else
				for (const FPiece& Of : All())
				{
					FTripTile T;
					const float Most = Best(Of.Name);
					T.Name = Of.Name; T.Title = Of.Title; T.Icon = Of.Icon; T.Color = ColorOf(Of.Customer); T.bDisc = true; T.bOpen = Most > 0.f; T.bHidden = !IsKnown(Of);
					if (Most > 0.f) { T.Note = Percent(Most); T.What = Of.What + TEXT("\nGood: ") + Of.Good + TEXT("\nBad: ") + Of.Bad + TEXT("\nAt best ") + Percent(Most) + TEXT(" of it arrived"); }
					else T.What = T.bHidden ? TEXT("Another thing from ") + Customer(Of.Customer)->Title : Of.What;
					T.How = T.bHidden ? TEXT("Deliver more for ") + Customer(Of.Customer)->Title : FString(TEXT("Take it along when it's on the board"));
					Out.Add(T);
				}
			return Out;
		}
		virtual FString Verb(const FTripTile& Tile) const override
		{
			if (Customer(Tile.Name)) return !Tile.bOpen ? FString() : Tile.bPicked ? TEXT("Take it off") : TEXT("Put it on the door");
			return !Board().Contains(Tile.Name) || !Tile.bCosts ? FString() : Tile.bPicked ? TEXT("Leave it here") : TEXT("Take it along");
		}
		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			if (Customer(Tile.Name)) return WearSign(Tile.bPicked ? NAME_None : Tile.Name);
			if (!Tile.bCosts || !Pick(Tile.bPicked ? NAME_None : Tile.Name)) return false;
			Trip.Noise2D("TripSwap", .7f);
			return true;
		}
		virtual FString Line() const override
		{
			const FPiece* P = Find(Picked());
			return P ? P->Title + TEXT(" comes along. New offers after the trip") : FString(TEXT("One of them can come along. New offers after every trip"));
		}
	} Shelf;
	virtual FTripTilePage* Page(ETripShelf Of) override { return Of == ETripShelf::Freight && bFreight && All().Num() ? &Shelf : nullptr; }
};

FTripExtra& TheTripFreight() { static FTripFreight Only; return Only; }
namespace { FTripFreight& Mine() { return static_cast<FTripFreight&>(TheTripFreight()); } }
const FNow& TripFreight::Now() { return Mine().Now; }

namespace
{
	bool OnRoad(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowFreightPage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnRoad(World); }

	FTunePageMaker FreightTunePage(TEXT("Survival freight"), 54, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Things to deliver"), "TripFreight", [] { return bFreight; }, [](bool b) { bFreight = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How quickly they break"), TEXT("x"), "TripFreightFragile", .1, 0, 5, 1, [] { return Fragile; }, [](double V) { Fragile = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How well they pay"), TEXT("x"), "TripFreightPay", .1, .1, 5, 1, [] { return PayMore; }, [](double V) { PayMore = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Carry the next one right now"), [Me]
		{
			const int32 i = PlaceOf(Now().Piece) + 1;
			Try = All().IsValidIndex(i) ? All()[i].Name : All().Num() ? All()[0].Name : NAME_None;
			if (ARoadTrip* T = ARoadTrip::In(Me->World())) Mine().Load(*T);
			Try = NAME_None;
		}, [] { const FPiece* Of = Find(Now().Piece); return Of ? FString::Printf(TEXT("%s, %s, %d to go"), *Of->Title, *Percent(Now().Whole), Now().ToGo) : FString(TEXT("Nothing")); }).Live().When(OnRoad);
		P.Action(TEXT("As if it just arrived"), [Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) { Mine().Now.ToGo = 1; Mine().BossDown(*T, NAME_None); } }).Live().When(OnRoad);
		P.Action(TEXT("Break it"), [] { Mine().Now.Whole = 0.f; }).Live().When(OnRoad);
		P.Action(TEXT("Three new offers"), [] { NewBoard(); }, [] { FString Out; for (const FName N : Board()) Out += (Out.IsEmpty() ? TEXT("") : TEXT(", ")) + Find(N)->Title; return Out; }).Live();
		P.Action(TEXT("One more delivery for everybody"), [] { for (const FCustomer& C : Customers()) Book().SetNote(Key(TEXT("For"), C.Name), float(For(C.Name) + 1)); }, [] { FString Out; for (const FCustomer& C : Customers()) Out += FString::Printf(TEXT("%d "), For(C.Name)); return Out; }).Live();
		P.Action(TEXT("Forget all deliveries"), [] { Book().Prune([](FName K) { return K.ToString().StartsWith(TEXT("Freight.")); }); }).Live();
	}, ShowFreightPage);
}
