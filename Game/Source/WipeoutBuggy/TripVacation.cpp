// Vacations: seven stops, a map with a way to choose, keepsakes, and a stamp for the passport at the end.
// What a hitchhiker or the motel gives is in words, as in data/trip_meetings.csv, and several of them with | between:
//   Heal .3, Hurt .2        so much of the whole car
//   Cash 40, Cash -40       vacation money. Whoever hasn't got it can't choose this
//   Keep 1, Lose 1          a random keepsake more or less
//   Pick 1                  one keepsake of three
//   Spare 1                 one more wreck that doesn't end the vacation
//   Up 2, Chest 1, Gold 1   levels and chests at the start of the next drive
//   Luck .5 Heal 1          the rest of it only happens so often. All Luck of one choice is one throw: .5 and .5 are either the one or the other
#include "TripVacation.h"
#include "Misc/ScopeExit.h"
#include "Arsenal.h"
#include "Dom/JsonObject.h"
#include "GameModes.h"
#include "Kismet/GameplayStatics.h"
#include "InputCoreTypes.h"
#include "RoadTrip.h"
#include "SafeFile.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSave.h"
#include "TripScreens.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

using namespace TripSigns;
using TripVacation::EPhase;
using TripVacation::FStop;
using TripVacation::FMap;
using TripVacation::Rows;
using TripVacation::Lanes;

namespace
{
	struct FVacationInfo { FName Name, Car, Driver, Route; int32 Needs = 0; float Pay = 0.f; FString Title, What, Icon; TArray<FName> Lands; TArray<FTripRule> Rules, Stats; };
	struct FStopInfo { FName Name, Kind, Count; float Weight = 0.f, Amount = 0.f, PerRow = 0.f; int32 From = 0, Cash = 0; FString Title, What, Icon; FLinearColor Color; TArray<FTripRule> Rules, Stats; };
	struct FKeepsake { FName Name, Stat, Stat2; float Value = 0.f, Value2 = 0.f; int32 Price = 0; FString Title, What, Icon; };
	struct FMeeting { FName Name; FString Title, Story, Option[2], Get[2], Says[2]; };

	TArray<FName> NamesIn(const FString& Text) { TArray<FString> Each; Text.ParseIntoArray(Each, TEXT("|")); TArray<FName> Out; for (const FString& E : Each) Out.Add(FName(*E)); return Out; }
	FLinearColor ColorIn(const FString& Text) { uint32 V = 0; for (const TCHAR C : Text) V = V * 16 + (C >= 'a' ? C - 'a' + 10 : C >= 'A' ? C - 'A' + 10 : C - '0'); return Hex(V); }

	const TArray<FVacationInfo>& Vacations()
	{
		static TArray<FVacationInfo> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_vacations.csv"), [](const FDataRow& R)
		{
			FVacationInfo V; V.Name = FName(*R.Cells[0]); V.Title = R.Text("DisplayName"); V.Needs = R.Int("Needs"); V.Car = R.Name("Car"); V.Driver = R.Name("Driver"); V.Route = R.Name("Route"); V.Pay = R.Num("Pay");
			V.Lands = NamesIn(R.Text("Lands")); V.Rules = TripRules::In(R.Text("Rules")); V.Stats = TripRules::In(R.Text("Stats")); V.Icon = R.Text("Icon"); V.What = R.Text("What");
			Out.Add(V);
		});
		return Out;
	}
	const TArray<FStopInfo>& StopKinds()
	{
		static TArray<FStopInfo> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_stops.csv"), [](const FDataRow& R)
		{
			FStopInfo S; S.Name = FName(*R.Cells[0]); S.Title = R.Text("DisplayName"); S.Kind = R.Name("Kind"); S.Weight = R.Num("Weight"); S.From = R.Int("From"); S.Count = R.Name("Count"); S.Amount = R.Num("Amount"); S.PerRow = R.Num("PerRow");
			S.Rules = TripRules::In(R.Text("Rules")); S.Stats = TripRules::In(R.Text("Stats")); S.Cash = R.Int("Cash"); S.Icon = R.Text("Icon"); S.Color = ColorIn(R.Text("Color")); S.What = R.Text("What");
			Out.Add(S);
		});
		return Out;
	}
	const TArray<FKeepsake>& Keepsakes()
	{
		static TArray<FKeepsake> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_keepsakes.csv"), [](const FDataRow& R)
		{
			FKeepsake K; K.Name = FName(*R.Cells[0]); K.Title = R.Text("DisplayName"); K.Stat = R.Name("Stat"); K.Value = R.Num("Value"); K.Stat2 = R.Name("Stat2"); K.Value2 = R.Num("Value2"); K.Price = R.Int("Price"); K.Icon = R.Text("Icon"); K.What = R.Text("What");
			Out.Add(K);
		});
		return Out;
	}
	const TArray<FMeeting>& Meetings()
	{
		static TArray<FMeeting> Out;
		if (Out.Num()) return Out;
		TripTables::Read(TEXT("trip_meetings.csv"), [](const FDataRow& R)
		{
			Out.Add({ FName(*R.Cells[0]), R.Text("DisplayName"), R.Text("Story"), { R.Text("OptionA"), R.Text("OptionB") }, { R.Text("GetA"), R.Text("GetB") }, { R.Text("SaysA"), R.Text("SaysB") } });
		});
		return Out;
	}

	template<class T> const T* Named(const TArray<T>& All, FName Name) { return All.FindByPredicate([Name](const T& X) { return X.Name == Name; }); }
	const FVacationInfo* VacationOf(FName N) { return Named(Vacations(), N); }
	const FStopInfo* KindOf(FName N) { return Named(StopKinds(), N); }

	bool Has(FName Feature) { return FTripBook::Get().IsOpenAlways("Feature", Feature); }
	const TCHAR* LevelNames[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
	constexpr int32 MostStamps = 4, FirstSpare = 2;
	FName StampKey(FName Vacation) { return FName(*(TEXT("Stamp.") + Vacation.ToString())); }

	FString CarIcon(FName Car) { return Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Car); }
	FString LandTitle(FName Land) { FString Out; TripTables::Read(TEXT("trip_zones.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Land) Out = R.Text("DisplayName"); }); return Out; }

	int32 FullSpare() { return FirstSpare + Has("LatePass"); }

	/** The vacation that is under way, in a file of its own. */
	struct FTour
	{
		FName Name;
		int32 Level = 0, Seed = 1, Row = -1, Lane = 0, Spare = FirstSpare, Cash = 0, Step = 0;
		EPhase Phase = EPhase::None;
		TArray<int32> Way;
		TArray<FName> Keeps, Offer;
		FName Met;
		/** For the next drive. */
		int32 Ups = 0, Chests = 0, Golds = 0;
		float Heal = 0.f;
		/** What the last choice did, for the line under the map. */
		FString News;
		/** The car as it left the last stop, as FTripSave keeps it. */
		TSharedPtr<FJsonObject> Car;

		FSafeFile File{ TEXT("RoadTripVacation"), FSafeFile::IsTest() };

		static FTour& Get() { static FTour Only; static bool bRead = false; if (!bRead) { bRead = true; Only.Read(); } return Only; }
		const FVacationInfo* Info() const { return VacationOf(Name); }
		bool IsOn() const { return Phase != EPhase::None && Info(); }
		const FStop* Here() const { const FMap& M = TripVacation::MapOf(Name, Seed); return M.IsValidIndex(Row * Lanes + Lane) && Row >= 0 ? &M[Row * Lanes + Lane] : nullptr; }
		FRandomStream Dice() { return FRandomStream(Seed * 131 + ++Step * 7919); }

		void Clear() { Name = NAME_None; Level = 0; Seed = 1; Row = -1; Lane = 0; Spare = FirstSpare; Cash = Step = Ups = Chests = Golds = 0; Heal = 0.f; Phase = EPhase::None; Way.Reset(); Keeps.Reset(); Offer.Reset(); Met = NAME_None; News.Reset(); Car.Reset(); }

		static void PutNames(FJsonObject& O, const TCHAR* Of, const TArray<FName>& All) { TArray<TSharedPtr<FJsonValue>> Out; for (const FName N : All) Out.Add(MakeShared<FJsonValueString>(N.ToString())); O.SetArrayField(Of, Out); }
		static TArray<FName> Names(const FJsonObject& O, const TCHAR* Of) { TArray<FName> Out; const TArray<TSharedPtr<FJsonValue>>* All = nullptr; FString S; if (O.TryGetArrayField(Of, All)) for (const auto& V : *All) if (V.IsValid() && V->TryGetString(S) && !S.IsEmpty()) Out.Add(FName(*S)); return Out; }

		void Write()
		{
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			if (IsOn())
			{
				O->SetStringField(TEXT("name"), Name.ToString()); O->SetNumberField(TEXT("level"), Level); O->SetNumberField(TEXT("seed"), Seed); O->SetNumberField(TEXT("row"), Row); O->SetNumberField(TEXT("lane"), Lane);
				O->SetNumberField(TEXT("spare"), Spare); O->SetNumberField(TEXT("cash"), Cash); O->SetNumberField(TEXT("step"), Step); O->SetNumberField(TEXT("phase"), int32(Phase)); O->SetStringField(TEXT("met"), Met.ToString());
				O->SetNumberField(TEXT("ups"), Ups); O->SetNumberField(TEXT("chests"), Chests); O->SetNumberField(TEXT("golds"), Golds); O->SetNumberField(TEXT("heal"), Heal); O->SetStringField(TEXT("news"), News);
				TArray<TSharedPtr<FJsonValue>> Ways; for (const int32 W : Way) Ways.Add(MakeShared<FJsonValueNumber>(W)); O->SetArrayField(TEXT("way"), Ways);
				PutNames(*O, TEXT("keeps"), Keeps); PutNames(*O, TEXT("offer"), Offer);
				if (Car) O->SetObjectField(TEXT("car"), Car);
			}
			File.Save(O);
		}

		void Read()
		{
			FSafeFile::EFound Found;
			const TSharedRef<FJsonObject> O = File.Load(Found);
			const auto Num = [&O](const TCHAR* Of, double Or = 0.) { double V = Or; O->TryGetNumberField(Of, V); return V; };
			FString S;
			Clear();
			if (!O->TryGetStringField(TEXT("name"), S) || !VacationOf(FName(*S))) return;
			Name = FName(*S); Level = FMath::Clamp(int32(Num(TEXT("level"))), 0, MostStamps - 1); Seed = FMath::Max(int32(Num(TEXT("seed"), 1.)), 1); Row = FMath::Clamp(int32(Num(TEXT("row"), -1.)), -1, Rows - 1); Lane = FMath::Clamp(int32(Num(TEXT("lane"))), 0, Lanes - 1);
			Spare = FMath::Clamp(int32(Num(TEXT("spare"))), 0, 9); Cash = FMath::Max(int32(Num(TEXT("cash"))), 0); Step = FMath::Max(int32(Num(TEXT("step"))), 0); Phase = EPhase(FMath::Clamp(int32(Num(TEXT("phase"))), 0, int32(EPhase::Over)));
			Ups = FMath::Clamp(int32(Num(TEXT("ups"))), 0, 20); Chests = FMath::Clamp(int32(Num(TEXT("chests"))), 0, 6); Golds = FMath::Clamp(int32(Num(TEXT("golds"))), 0, 4); Heal = float(Num(TEXT("heal")));
			if (O->TryGetStringField(TEXT("met"), S)) Met = FName(*S);
			O->TryGetStringField(TEXT("news"), News);
			const TArray<TSharedPtr<FJsonValue>>* Ways = nullptr; double N = 0.; if (O->TryGetArrayField(TEXT("way"), Ways)) for (const auto& V : *Ways) if (V.IsValid() && V->TryGetNumber(N)) Way.Add(FMath::Clamp(int32(N), 0, Lanes - 1));
			for (const FName K : Names(*O, TEXT("keeps"))) if (Named(Keepsakes(), K)) Keeps.AddUnique(K);
			for (const FName K : Names(*O, TEXT("offer"))) if (Named(Keepsakes(), K)) Offer.AddUnique(K);
			const TSharedPtr<FJsonObject>* Has = nullptr; if (O->TryGetObjectField(TEXT("car"), Has)) Car = *Has;
			// A car that has driven is kept with the stop. Without it there's nothing to go on with.
			if ((Row >= 0) != Car.IsValid() || (Phase == EPhase::Meet && !Named(Meetings(), Met))) Clear();
			if (Phase == EPhase::Prize && Offer.IsEmpty()) Phase = EPhase::Way; // nothing left to pick, so the road goes on
		}
	};
	FTour& Tour() { return FTour::Get(); }

	TArray<FName> Deal(int32 Many)
	{
		FTour& T = Tour();
		FRandomStream Dice = T.Dice();
		TArray<FName> Can, Out;
		for (const FKeepsake& K : Keepsakes()) if (!T.Keeps.Contains(K.Name)) Can.Add(K.Name);
		while (Out.Num() < Many && Can.Num()) { const int32 i = Dice.RandHelper(Can.Num()); Out.Add(Can[i]); Can.RemoveAt(i); }
		return Out;
	}

	float CarHealth() { double V = 1.; if (Tour().Car) Tour().Car->TryGetNumberField(TEXT("health"), V); return FMath::Clamp(float(V) + Tour().Heal, .05f, 1.f); }
	void Repair(float Share) { FTour& T = Tour(); double V = 1.; if (T.Car) T.Car->TryGetNumberField(TEXT("health"), V); T.Heal = FMath::Clamp(float(V) + T.Heal + Share, .1f, 1.f) - float(V); }

	/** Cash that a choice costs for certain. */
	int32 CostOf(const FString& Get) { int32 Out = 0; for (const FTripRule& R : TripRules::In(Get)) if (R.What == "Cash" && R.Num(0) < 0.f) Out -= FMath::RoundToInt(R.Num(0)); return Out; }

	void Give(FName What, float N)
	{
		FTour& T = Tour();
		if (What == "Heal") Repair(N);
		else if (What == "Hurt") Repair(-N);
		else if (What == "Cash") T.Cash = FMath::Max(T.Cash + FMath::RoundToInt(N), 0);
		else if (What == "Keep") for (const FName K : Deal(FMath::RoundToInt(N))) { T.Keeps.Add(K); T.News += (T.News.IsEmpty() ? TEXT("") : TEXT("  ")) + FString(TEXT("You got: ")) + Named(Keepsakes(), K)->Title; }
		else if (What == "Lose") { if (T.Keeps.Num()) { FRandomStream Dice = T.Dice(); const int32 i = Dice.RandHelper(T.Keeps.Num()); T.News = TEXT("They kept: ") + Named(Keepsakes(), T.Keeps[i])->Title; T.Keeps.RemoveAt(i); } }
		else if (What == "Spare") T.Spare += FMath::RoundToInt(N);
		else if (What == "Up") T.Ups += FMath::RoundToInt(N);
		else if (What == "Chest") T.Chests += FMath::RoundToInt(N);
		else if (What == "Gold") T.Golds += FMath::RoundToInt(N);
	}

	/** True when a keepsake has to be picked now. */
	bool GiveAll(const FString& Get)
	{
		FTour& T = Tour();
		bool bPick = false;
		T.News.Reset();
		FRandomStream Dice = T.Dice();
		const float Throw = Dice.FRand(); float Passed = 0.f;
		for (const FTripRule& R : TripRules::In(Get))
		{
			if (R.What == "Luck" && R.Args.Num() > 2)
			{
				const bool bHit = Throw >= Passed && Throw < Passed + R.Num(0);
				Passed += R.Num(0);
				if (!bHit) continue;
				Give(FName(*R.Args[1]), R.Num(2));
				T.News = (R.Num(2) < 0.f || R.Args[1] == TEXT("Hurt") ? TEXT("That went badly. ") : TEXT("Lucky! ")) + T.News;
			}
			else if (R.What == "Pick") bPick = true;
			else Give(R.What, R.Num(0));
		}
		if (T.News.IsEmpty() && Passed > 0.f) T.News = TEXT("Nothing happened. ");
		return bPick;
	}

	/** At the last stop of the way so far: where the roads lead. */
	TArray<int32> NextLanes()
	{
		const FTour& T = Tour();
		TArray<int32> Out;
		const FMap& M = TripVacation::MapOf(T.Name, T.Seed);
		if (T.Row < 0) { for (int32 i = 0; i < Lanes; ++i) if (M[i].IsThere()) Out.Add(i); }
		else if (const FStop* S = T.Here()) Out = S->To;
		return Out;
	}

	FName StopName(const FTour& T, int32 Row, int32 Lane) { return FName(*FString::Printf(TEXT("Stop@%s@%d@%d@%d@%d"), *T.Name.ToString(), T.Level, T.Seed, Row, Lane)); }

	bool SplitStop(FName Name, FName& Vacation, int32 (&N)[4])
	{
		TArray<FString> Parts; Name.ToString().ParseIntoArray(Parts, TEXT("@"));
		if (Parts.Num() != 6 || Parts[0] != TEXT("Stop") || !VacationOf(FName(*Parts[1]))) return false;
		Vacation = FName(*Parts[1]);
		for (int32 i = 0; i < 4; ++i) N[i] = FCString::Atoi(*Parts[i + 2]);
		return N[0] >= 0 && N[0] < MostStamps && N[1] > 0 && N[2] >= 0 && N[2] < Rows && N[3] >= 0 && N[3] < Lanes;
	}

	FString GoalOf(const FStopInfo& S, int32 Row)
	{
		const float N = S.Amount + S.PerRow * Row;
		const int32 Sec = FMath::RoundToInt(N * 60.f);
		const int32 Min = Sec / 60;
		const FString Time = Sec % 60 ? FString::Printf(TEXT("%d:%02d minutes"), Min, Sec % 60) : FString::Printf(TEXT("%d %s"), Min, Min == 1 ? TEXT("minute") : TEXT("minutes"));
		return S.What.Replace(TEXT("{T}"), *Time).Replace(TEXT("{N}"), *Number(FMath::RoundToInt(N)));
	}

	// Two doors of the trip that only FTripVacation may open.
	FTripMeta& MetaOf(ARoadTrip& Trip);
	void Restart(ARoadTrip& Trip);

	void EndTour(bool bWon, ARoadTrip* Trip)
	{
		FTour& T = Tour();
		const FVacationInfo* V = T.Info();
		if (!V) { T.Clear(); return; }
		FTripBook& Book = FTripBook::Get();
		// Every stop is worth something, also when the king wins.
		const float Share = float(FMath::Max(T.Row + (bWon ? 1 : 0), 0)) / Rows, Pays = V->Pay * (1.f + .5f * T.Level) * (bWon ? 1.f : .5f * Share);
		if (bWon)
		{
			if (T.Level + 1 > TripVacation::Stamps(V->Name)) { Book.SetNote(StampKey(V->Name), float(T.Level + 1)); if (Trip) MetaOf(*Trip).Count("Stamps", 1.f); }
			if (Trip) { MetaOf(*Trip).Count("Vacations", 1.f); MetaOf(*Trip).Best("StampTop", float(T.Level + 1)); MetaOf(*Trip).Best("Keepsakes", float(T.Keeps.Num())); if (T.Spare >= FullSpare()) MetaOf(*Trip).Count("CleanVacations", 1.f); }
		}
		if (Trip) MetaOf(*Trip).Count("Money", Pays);
		T.Cash = FMath::RoundToInt(Pays);
		T.Phase = bWon ? EPhase::Done : EPhase::Over;
		if (Trip) Trip->Noise2D(bWon ? "trip_stamp" : "trip_tow_truck");
	}

	int32 TestVacation = 0, TestStop = 0;
}

// ---------------------------------------------------------------- the map

const FMap& TripVacation::MapOf(FName Vacation, int32 Seed)
{
	static TMap<FString, FMap> All;
	const FString Key = Vacation.ToString() + FString::FromInt(Seed);
	if (const FMap* Has = All.Find(Key)) return *Has;
	FMap M; M.SetNum(Rows * Lanes);
	const FVacationInfo* V = VacationOf(Vacation);
	FRandomStream Dice(Seed * 977 + 5);
	if (V && StopKinds().Num())
	{
		FName LastLand;
		const auto Land = [&]() { FName L = V->Lands.Num() ? V->Lands[Dice.RandHelper(V->Lands.Num())] : FName("Coast"); for (int32 i = 0; i < 4 && L == LastLand && V->Lands.Num() > 1; ++i) L = V->Lands[Dice.RandHelper(V->Lands.Num())]; LastLand = L; return L; };
		for (int32 R = 0; R < Rows - 1; ++R)
		{
			TArray<FName> Used;
			// Once in the middle there is always somewhere to rest, and right before the king too.
			const int32 Rest = R == 3 || R == Rows - 2 ? Dice.RandHelper(Lanes) : -1;
			for (int32 L = 0; L < Lanes; ++L)
			{
				if (R == 0 && L == 1) continue;
				float Sum = 0.f;
				const auto May = [&](const FStopInfo& S) { return S.Weight > 0.f && S.From <= R && !Used.Contains(S.Name) && (L == Rest ? S.Kind == "Inn" || S.Kind == "Shop" : R != 1 || S.Kind == "Drive") && (S.Kind == "Drive" || R == 0 || !(M[(R - 1) * Lanes + L].IsThere() && KindOf(M[(R - 1) * Lanes + L].Kind)->Kind != "Drive")); };
				const auto Just = [&](const FStopInfo& S) { return L == Rest ? S.Weight > 0.f && (S.Kind == "Inn" || S.Kind == "Shop") : May(S); };
				for (const FStopInfo& S : StopKinds()) if (Just(S)) Sum += S.Weight;
				float Pick = Dice.FRand() * Sum; FName Kind = "Highway";
				for (const FStopInfo& S : StopKinds()) if (Just(S)) { Kind = S.Name; if ((Pick -= S.Weight) <= 0.f) break; }
				Used.Add(Kind);
				M[R * Lanes + L] = { Kind, Land(), {} };
			}
		}
		M[(Rows - 1) * Lanes + 1] = { "TheKing", TripRoutes::Route(V->Route).End, {} };
		for (int32 L = 0; L < Lanes; ++L) M[(Rows - 2) * Lanes + L].To = { 1 };
		M[0].To = { 0, 1 }; M[2].To = { 1, 2 };
		for (int32 R = 1; R < Rows - 2; ++R)
		{
			for (int32 L = 0; L < Lanes; ++L) M[R * Lanes + L].To = { L };
			// One road up and one down. They never cross, because each pair of lanes gets one at most.
			for (int32 L = 0; L + 1 < Lanes; ++L) { const float D = Dice.FRand(); if (D < .45f) M[R * Lanes + L].To.AddUnique(L + 1); else if (D < .9f) M[R * Lanes + L + 1].To.AddUnique(L); }
			for (int32 L = 0; L < Lanes; ++L) M[R * Lanes + L].To.Sort();
		}
	}
	return All.Add(Key, M);
}

// ---------------------------------------------------------------- a stop as a trip

bool TripVacation::IsStop(FName Name) { FName V; int32 N[4]; return SplitStop(Name, V, N); }

bool TripVacation::Make(FName Name, FTripDare& Out)
{
	FName Which; int32 N[4];
	if (!SplitStop(Name, Which, N)) return false;
	const FVacationInfo* V = VacationOf(Which);
	const FStop& S = MapOf(Which, N[1])[N[2] * Lanes + N[3]];
	const FStopInfo* K = KindOf(S.Kind);
	if (!K || (K->Kind != "Drive" && K->Kind != "King")) return false;
	const int32 Row = N[2];
	Out.bFair = Out.bStop = true;
	Out.Route = V->Route; Out.Land = S.Land; Out.Level = LevelNames[N[0]]; Out.Car = V->Car; Out.Driver = V->Driver; Out.Seed = 1 + (N[1] * 31 + Row * 7 + N[3]) % 1000003;
	Out.Title = K->Title; Out.What = GoalOf(*K, Row); Out.Icon = K->Icon;
	Out.Count = K->Count; Out.Amount = K->Amount + K->PerRow * Row;
	// Somewhere in the seven stops is a trip of twenty minutes, so the crowd of each row is that of its time.
	Out.Rules = V->Rules; Out.Rules.Append(K->Rules);
	Out.Stats = V->Stats; Out.Stats.Append(K->Stats);
	return true;
}

bool TripVacation::HoldsTheKing() { FName V; int32 N[4]; return SplitStop(TripDares::Running(), V, N) && N[2] < Rows - 1; }

void TripVacation::Arrive(ARoadTrip& Trip, const FTripDare& D, bool bWon)
{
	FTour& T = Tour();
	FName Which; int32 N[4];
	if (!SplitStop(D.Name, Which, N) || !T.IsOn() || T.Name != Which || T.Seed != N[1] || T.Level != N[0] || N[2] != T.Row + 1 || T.Phase != EPhase::Way) return;
	T.News.Reset();
	if (!bWon)
	{
		if (--T.Spare < 0) { T.Spare = 0; EndTour(false, &Trip); }
		else T.News = TEXT("The tow truck brought you back. One spare day gone");
		T.Write();
		return;
	}
	const FStopInfo* K = KindOf(MapOf(Which, N[1])[N[2] * Lanes + N[3]].Kind);
	T.Row = N[2]; T.Lane = N[3]; T.Way.Add(N[3]);
	T.Ups = T.Chests = T.Golds = 0; T.Heal = 0.f;
	MetaOf(Trip).Count("Stops", 1.f);
	if (T.Row == Rows - 1) { EndTour(true, &Trip); T.Car = FTripSave::Picture(Trip); T.Write(); return; }
	T.Cash += K ? K->Cash : 0;
	T.Car = FTripSave::Picture(Trip);
	T.Offer = Deal(Has("SideTrip") ? 4 : 3);
	T.Phase = T.Offer.Num() ? EPhase::Prize : EPhase::Way;
	T.Write();
}

void TripVacation::LeaveWaiting(ARoadTrip& Trip)
{
	FTripDare D;
	D.Name = FTripSave::WaitingDare();
	if (Make(D.Name, D)) Arrive(Trip, D, false);
}

void TripVacation::Words(bool bWon, FString& Head, FString& Line)
{
	const FTour& T = Tour();
	const FVacationInfo* V = T.Info();
	const int32 Left = Rows - 1 - T.Row;
	if (T.Phase == EPhase::Done) { Head = TEXT("HOME AGAIN!"); Line = (V ? V->Title : FString()) + TEXT(" is over and there is a new stamp in your passport"); }
	else if (T.Phase == EPhase::Over) { Head = TEXT("VACATION OVER"); Line = FString::Printf(TEXT("No spare days left. You made it past %d of %d stops"), T.Row + 1, Rows); }
	else if (bWon) { Head = TEXT("NICE STOP!"); Line = FString::Printf(TEXT("A keepsake is waiting. %d %s to the sandcastle"), Left, Left == 1 ? TEXT("stop") : TEXT("stops")); }
	else { Head = TEXT("WIPEOUT!"); Line = T.Spare ? FString::Printf(TEXT("You are still on vacation. %d spare %s left."), T.Spare, T.Spare == 1 ? TEXT("day") : TEXT("days")) : FString(TEXT("You are still on vacation. That was the last spare day.")); }
}

int32 TripVacation::Stamps(FName Vacation) { return FMath::Clamp(FMath::RoundToInt(FTripBook::Get().Note(StampKey(Vacation))), 0, MostStamps); }
int32 TripVacation::AllStamps() { int32 N = 0; for (const FVacationInfo& V : Vacations()) N += Stamps(V.Name); return N; }
EPhase TripVacation::Phase() { return Tour().IsOn() ? Tour().Phase : EPhase::None; }
bool TripVacation::IsOn() { return Tour().IsOn(); }

// ---------------------------------------------------------------- what somebody does

void TripVacation::Begin(FName Vacation, int32 Seed)
{
	if (!VacationOf(Vacation)) return;
	FTour& T = Tour();
	T.Clear();
	T.Name = Vacation; T.Level = FMath::Min(Stamps(Vacation), MostStamps - 1); T.Seed = Seed > 0 ? Seed : FMath::RandRange(1, 999999); T.Phase = EPhase::Way; T.Cash = Has("Allowance") ? 90 : 30; T.Spare = FullSpare();
	T.Write();
}

void TripVacation::GoHome() { Tour().Clear(); Tour().Write(); }

int32 TripVacation::Choices()
{
	const FTour& T = Tour();
	switch (Phase())
	{
	case EPhase::Way: return NextLanes().Num();
	case EPhase::Prize: return T.Offer.Num();
	case EPhase::Meet: return 2;
	case EPhase::Inn: return 3;
	case EPhase::Shop: return T.Offer.Num() + 2;
	case EPhase::Done: case EPhase::Over: return 1;
	default: return 0;
	}
}

namespace
{
	/** A stop without driving, or the drive itself. */
	bool GoTo(ARoadTrip& Trip, int32 Lane)
	{
		FTour& T = Tour();
		const int32 Row = T.Row + 1;
		const FStop& S = TripVacation::MapOf(T.Name, T.Seed)[Row * Lanes + Lane];
		const FStopInfo* K = KindOf(S.Kind);
		if (!K) return false;
		if (K->Kind == "Inn" || K->Kind == "Shop" || K->Kind == "Meet")
		{
			T.Row = Row; T.Lane = Lane; T.Way.Add(Lane); T.News.Reset();
			T.Phase = K->Kind == "Inn" ? EPhase::Inn : K->Kind == "Shop" ? EPhase::Shop : EPhase::Meet;
			if (T.Phase == EPhase::Shop) T.Offer = Deal(3);
			if (T.Phase == EPhase::Meet) { FRandomStream Dice = T.Dice(); T.Met = Meetings()[Dice.RandHelper(Meetings().Num())].Name; }
			T.Write();
			return true;
		}
		const FName Name = StopName(T, Row, Lane);
		TripDares::Want(Name);
		if (T.Car)
		{
			// The car goes on from where it was, in another land and a little later in the day.
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>(*T.Car);
			const auto Num = [&O](const TCHAR* Of) { double V = 0.; O->TryGetNumberField(Of, V); return V; };
			const TSharedPtr<FJsonObject>* Counted = nullptr; O->TryGetObjectField(TEXT("counted"), Counted);
			FTripDare D; TripVacation::Make(Name, D);
			double From = 0.; if (Counted) (*Counted)->TryGetNumberField(D.Count.ToString(), From);
			O->SetStringField(TEXT("land"), S.Land.ToString()); O->SetStringField(TEXT("level"), D.Level.ToString());
			O->SetNumberField(TEXT("moves"), Num(TEXT("moves")) + 1.); O->SetBoolField(TEXT("exits"), false); O->SetBoolField(TEXT("won"), false);
			O->RemoveField(TEXT("secondHalfBosses")); // nobody follows the car to the next stop
			const double Goal = FMath::Max(double(TripSettings::GoalSeconds), 60.), Starts = Goal * (Row == Rows - 1 ? .87 : .13 * Row);
			const double Seconds = FMath::Max(Num(TEXT("seconds")), Starts);
			if (D.Count == "Minutes") From = Seconds / 60.; // the clock jumps ahead between two stops
			O->SetNumberField(TEXT("seconds"), Seconds); O->SetNumberField(TEXT("lastBoss"), Seconds);
			const int32 Bosses = Row == Rows - 1 ? TripSettings::BossGoal - 1 : FMath::Clamp(FMath::Max(int32(Num(TEXT("bosses"))), FMath::FloorToInt(float(Seconds / Goal) * TripSettings::BossGoal)), 0, TripSettings::BossGoal - 2);
			O->SetNumberField(TEXT("bosses"), Bosses);
			O->SetNumberField(TEXT("health"), FMath::Max(CarHealth(), Row == Rows - 1 ? .5f : .25f));
			O->SetNumberField(TEXT("chests"), T.Chests); O->SetNumberField(TEXT("goldChests"), T.Golds);
			if (Counted) O->SetObjectField(TEXT("paid"), *Counted); // all of it has been paid at the end of the last stop
			const TSharedPtr<FJsonObject>* Had = nullptr;
			const TSharedRef<FJsonObject> Extras = O->TryGetObjectField(TEXT("extras"), Had) ? MakeShared<FJsonObject>(**Had) : MakeShared<FJsonObject>();
			const TSharedRef<FJsonObject> Dare = MakeShared<FJsonObject>();
			Dare->SetStringField(TEXT("dare"), Name.ToString()); Dare->SetNumberField(TEXT("dareFrom"), From); Dare->SetNumberField(TEXT("dareLevels"), T.Ups); Dare->SetBoolField(TEXT("dareFresh"), true);
			Extras->SetObjectField(TEXT("Dares"), Dare);
			O->SetObjectField(TEXT("extras"), Extras);
			FTripSave::GoOnFrom(O);
		}
		Restart(Trip);
		return true;
	}
}

struct FTripVacation : FTripExtra
{
	virtual FName Name() const override { return "Vacation"; }

	TArray<FName> Keeps;

	virtual void Start(ARoadTrip& Trip) override { Keeps.Reset(); if (TripVacation::IsStop(TripDares::Running())) Keeps = Tour().Keeps; else Souvenir(Trip); }
	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override { Keeps.Reset(); if (TripVacation::IsStop(TripDares::Running())) Keeps = Tour().Keeps; else Keeps = FTour::Names(From, TEXT("vacation")); }
	virtual void Keep(FJsonObject& Out) const override { FTour::PutNames(Out, TEXT("vacation"), Keeps); }
	virtual void Leave() override { Keeps.Reset(); }

	/** Whoever has been around takes a keepsake along on ordinary trips too. */
	void Souvenir(ARoadTrip& Trip)
	{
		const FTripBook& Book = FTripBook::Get();
		if (!TripDares::IsOrdinary() || !TripSettings::bChallenges) return;
		const int32 Many = int32(Book.IsOpen("Feature", "KeepOne")) + int32(Book.IsOpen("Feature", "KeepTwo"));
		while (Keeps.Num() < Many && Keepsakes().Num() > Many) Keeps.AddUnique(Keepsakes()[FMath::RandHelper(Keepsakes().Num())].Name);
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		for (const FName N : Keeps) if (const FKeepsake* K = Named(Keepsakes(), N)) { Put(K->Stat, K->Value); if (!K->Stat2.IsNone() && K->Stat2 != "None") Put(K->Stat2, K->Value2); }
	}

	static bool Choose(ARoadTrip& Trip, int32 Which);
	static FTripMeta& MetaOf(ARoadTrip& Trip) { return Trip.Meta; }
	static void Restart(ARoadTrip& Trip) { Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld()); }

	// ---------------------------------------------------------------- the page

	struct FPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return TripVacation::IsOn() ? TArray<FString>{ TEXT("Under way"), TEXT("All vacations") } : TArray<FString>{ TEXT("All vacations") }; }
		virtual bool CanDriveOff(int32 Filter) const override { return !IsMap(Filter); }
		static bool IsMap(int32 Filter) { return Filter == 0 && TripVacation::IsOn(); }
		virtual int32 Columns() const override { return 4; }

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			const FTripBook& Book = FTripBook::Get();
			if (IsMap(Filter)) { for (int32 i = 0; i < TripVacation::Choices(); ++i) Out.Add(Choice(i)); if (TripVacation::Phase() == EPhase::Way) { FTripTile T; T.Name = "Home"; T.Title = TEXT("End the vacation"); T.What = TEXT("Everything so far stays yours but there's no stamp"); Out.Add(T); } return Out; }
			for (const FVacationInfo& V : Vacations())
			{
				FTripTile T; T.Name = V.Name; T.Title = V.Title; T.Level = TripVacation::Stamps(V.Name); T.Most = MostStamps;
				T.Icon = HasPicture(V.Icon) ? V.Icon : CarIcon(V.Car); T.bCar = !HasPicture(V.Icon); T.bPicked = T.Level >= MostStamps;
				T.bOpen = Has("Vacations") && (TripVacation::AllStamps() >= V.Needs || !TripSettings::bChallenges);
				T.What = V.What + TEXT("\n") + FTripBook::TitleOf("Car", V.Car) + TEXT(" with ") + FTripBook::TitleOf("Driver", V.Driver);
				if (T.bOpen) T.What += FString::Printf(TEXT("\nSeven stops, %s\nThe stamp pays %s gas money"), *TripRoutes::Level(LevelNames[FMath::Min(T.Level, MostStamps - 1)]).Title.ToLower(), *Number(FMath::RoundToInt(V.Pay * (1.f + .5f * FMath::Min(T.Level, MostStamps - 1)))));
				else if (!Has("Vacations")) { T.How = TEXT("Beat 6 bosses"); T.Now = Book.Total("Bosses"); T.Need = 6.f; }
				else { T.How = FString::Printf(TEXT("Collect %d stamps"), V.Needs); T.Now = float(TripVacation::AllStamps()); T.Need = float(V.Needs); }
				if (T.bOpen && TripVacation::IsOn()) T.What += TEXT("\nOne is under way already. Finish it or end it first");
				Out.Add(T);
			}
			return Out;
		}

		static FTripTile Of(const FKeepsake& K) { FTripTile T; T.Name = K.Name; T.Title = K.Title; T.What = K.What; T.Icon = K.Icon; T.Color = Hex(0x12938C); return T; }

		static FTripTile Choice(int32 i)
		{
			const FTour& T = Tour();
			FTripTile Out; Out.Name = FName(*FString::Printf(TEXT("Choice%d"), i));
			switch (T.Phase)
			{
			case EPhase::Way:
			{
				const TArray<int32> Ways = NextLanes(); if (!Ways.IsValidIndex(i)) break;
				const FStop& S = TripVacation::MapOf(T.Name, T.Seed)[(T.Row + 1) * Lanes + Ways[i]];
				if (const FStopInfo* K = KindOf(S.Kind)) { Out.Title = K->Title; Out.Icon = K->Icon; Out.Color = K->Color; Out.What = GoalOf(*K, T.Row + 1); if (K->Kind == "Drive" || K->Kind == "King") Out.What += TEXT("\n") + LandTitle(S.Land); if (K->Cash) Out.What += FString::Printf(TEXT("\n%d vacation money and a keepsake"), K->Cash); }
				break;
			}
			case EPhase::Prize: if (T.Offer.IsValidIndex(i)) if (const FKeepsake* K = Named(Keepsakes(), T.Offer[i])) Out = Of(*K); break;
			case EPhase::Meet: if (const FMeeting* M = Named(Meetings(), T.Met)) { Out.Title = M->Option[i & 1]; Out.What = M->Says[i & 1]; Out.Icon = TEXT("stop-stranger"); Out.Color = i ? Hex(0x6A4C93) : Hex(0xB8860B); Out.bFaint = CostOf(M->Get[i & 1]) > T.Cash; } break;
			case EPhase::Inn:
				Out.Title = i == 0 ? TEXT("Sleep in") : i == 1 ? TEXT("Night shift") : TEXT("Breakfast buffet"); Out.Color = Hex(0x3C8F3F); Out.Icon = i == 0 ? TEXT("stop-motel") : i == 1 ? TEXT("xp-star") : TEXT("keep-key-card");
				Out.What = i == 0 ? TEXT("Repairs 60% of the car") : i == 1 ? TEXT("Two levels at the next start. Nobody sleeps") : TEXT("One more spare day for 60 vacation money"); Out.bFaint = i == 2 && T.Cash < 60;
				break;
			case EPhase::Shop:
				if (T.Offer.IsValidIndex(i)) { if (const FKeepsake* K = Named(Keepsakes(), T.Offer[i])) { Out = Of(*K); Out.Note = FString::FromInt(K->Price); Out.bFaint = K->Price > T.Cash; } }
				else if (i == T.Offer.Num()) { Out.Title = TEXT("Duct tape"); Out.What = TEXT("Repairs 30% of the car"); Out.Icon = TEXT("repair"); Out.Color = Hex(0x3C8F3F); Out.Note = TEXT("30"); Out.bFaint = T.Cash < 30 || CarHealth() >= 1.f; }
				else { Out.Title = TEXT("Drive on"); Out.What = TEXT("Just looking, thanks"); Out.Icon = TEXT("stop-highway"); }
				break;
			default: Out.Title = TEXT("Unpack"); Out.What = TEXT("Back to the list. The next vacation is never far away"); break;
			}
			return Out;
		}

		virtual FString Verb(const FTripTile& Tile) const override
		{
			if (Tile.Name == "Home") return TEXT("Go home");
			if (Tile.Name.ToString().StartsWith(TEXT("Choice"))) return Tile.bFaint ? FString() : TripVacation::Phase() == EPhase::Way ? FString(TEXT("Go there")) : FString(TEXT("Take it"));
			if (Named(Keepsakes(), Tile.Name)) return Tile.bFaint ? FString() : FString(TEXT("Take it"));
			return Tile.bOpen && !TripVacation::IsOn() ? FString(TEXT("Pack for it")) : FString();
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			if (Tile.Name == "Home") { TripVacation::GoHome(); return true; }
			if (VacationOf(Tile.Name)) { if (!Tile.bOpen || TripVacation::IsOn()) return false; TripVacation::Begin(Tile.Name); return true; }
			const TArray<FTripTile> All = Tiles(0);
			const int32 i = All.IndexOfByPredicate([&Tile](const FTripTile& T) { return T.Name == Tile.Name; });
			return i >= 0 && FTripVacation::Choose(Trip, i);
		}

		virtual FString Line() const override { return FString::Printf(TEXT("%d of %d stamps"), TripVacation::AllStamps(), Vacations().Num() * MostStamps); }

		virtual bool Draw(const FPainter& P, int32 Filter, int32 Selected, FVector2f At, FVector2f Size, TFunctionRef<void(int32, FVector2f, FVector2f)> Spot) const override;
	} Shown;

	virtual FTripTilePage* Page(ETripShelf Shelf) override { return Shelf == ETripShelf::Vacation && Vacations().Num() ? &Shown : nullptr; }
};

namespace
{
	FTripMeta& MetaOf(ARoadTrip& Trip) { return FTripVacation::MetaOf(Trip); }
	void Restart(ARoadTrip& Trip) { FTripVacation::Restart(Trip); }
}

namespace { FName Chosen = "TripBuys"; }
FName TripVacation::ChoiceSound() { return Chosen; }

bool FTripVacation::Choose(ARoadTrip& Trip, int32 i)
{
	FTour& T = Tour();
	const int32 Had = T.Keeps.Num();
	ON_SCOPE_EXIT { Chosen = T.Keeps.Num() > Had ? FName("trip_keepsake") : T.Phase == EPhase::Meet ? FName("trip_meeting") : FName("TripBuys"); };
	if (i < 0 || i >= TripVacation::Choices()) return false;
	const auto OnTheRoad = [&T] { T.Phase = EPhase::Way; T.Offer.Reset(); T.Met = NAME_None; T.Write(); return true; };
	switch (T.Phase)
	{
	case EPhase::Way:
	{
		const int32 Lane = NextLanes()[i], Spare = T.Spare;
		// Somebody who goes somewhere else in the middle of a stop has given it up.
		if (TripDares::GiveUpStop(Trip) && (T.Phase != EPhase::Way || T.Spare < Spare)) { if (T.Phase != EPhase::Way) return true; }
		// The same for a stop that was left and still waits to be continued.
		if (Trip.News.RoundSeconds < 1.f && TripVacation::IsStop(FTripSave::WaitingDare()))
		{
			TripVacation::LeaveWaiting(Trip);
			FTripSave::PayOut();
			if (T.Phase != EPhase::Way) return true;
		}
		return GoTo(Trip, Lane);
	}
	case EPhase::Prize: T.Keeps.AddUnique(T.Offer[i]); T.News.Reset(); return OnTheRoad();
	case EPhase::Meet:
	{
		const FMeeting* M = Named(Meetings(), T.Met);
		if (!M || CostOf(M->Get[i]) > T.Cash) return false;
		if (GiveAll(M->Get[i])) { T.Offer = Deal(3); T.Phase = T.Offer.Num() ? EPhase::Prize : EPhase::Way; T.Met = NAME_None; T.Write(); return true; }
		const FString News = T.News; OnTheRoad(); T.News = News; T.Write();
		return true;
	}
	case EPhase::Inn:
		if (i == 2 && T.Cash < 60) return false;
		if (i == 0) Repair(.6f); else if (i == 1) T.Ups += 2; else { T.Cash -= 60; ++T.Spare; }
		return OnTheRoad();
	case EPhase::Shop:
		if (T.Offer.IsValidIndex(i)) { const FKeepsake* K = Named(Keepsakes(), T.Offer[i]); if (!K || K->Price > T.Cash) return false; T.Cash -= K->Price; T.Keeps.AddUnique(K->Name); T.Offer.RemoveAt(i); T.Write(); return true; }
		if (i == T.Offer.Num()) { if (T.Cash < 30 || CarHealth() >= 1.f) return false; T.Cash -= 30; Repair(.3f); T.Write(); return true; }
		return OnTheRoad();
	case EPhase::Done: case EPhase::Over: TripVacation::GoHome(); return true;
	default: return false;
	}
}

bool TripVacation::Choose(ARoadTrip& Trip, int32 Which) { return FTripVacation::Choose(Trip, Which); }
FString TripVacation::State() { const FTour& T = Tour(); return FString::Printf(TEXT("%s level %d row %d lane %d phase %d spare %d cash %d keeps %d health %.2f"), *T.Name.ToString(), T.Level, T.Row, T.Lane, int32(T.Phase), T.Spare, T.Cash, T.Keeps.Num(), CarHealth()); }

// ---------------------------------------------------------------- how it looks

bool FTripVacation::FPage::Draw(const FPainter& P, int32 Filter, int32 Selected, FVector2f At, FVector2f Size, TFunctionRef<void(int32, FVector2f, FVector2f)> Spot) const
{
	if (!IsMap(Filter)) return false;
	const FTour& T = Tour();
	const FVacationInfo& V = *T.Info();
	const TArray<FTripTile> All = Tiles(Filter);
	const auto Disc = [&P](const FTripTile& C, FVector2f Mid, float R) { P.Circle(Mid, R, C.Color, R * .09f, Ink); if (!C.Icon.IsEmpty() && HasPicture(C.Icon)) P.Image(C.Icon, Mid - FVector2f(R, R) * .78f, FVector2f(R, R) * 1.56f); else P.Star(Mid, R * .55f, Mustard); };

	// The strip at the bottom: what is packed.
	const float Strip = 96.f;
	const FVector2f Low(At.X, At.Y + Size.Y - Strip);
	P.Plate(EPlate::Navy, Low, { Size.X, Strip });
	P.Text(TEXT("Car"), Low + FVector2f(26, 14), EFont::ExtraBold, 22, Foam); P.Bar(Low + FVector2f(26, 48), { 190, 22 }, CarHealth(), CarHealth() < .35f ? Red : Teal, 8, true);
	P.Text(TEXT("Spare days"), Low + FVector2f(246, 14), EFont::ExtraBold, 22, Foam);
	for (int32 i = 0; i < FMath::Min(FMath::Max(T.Spare, FullSpare()), 5); ++i) { P.Circle(Low + FVector2f(262 + i * 34, 60), 13.f, i < T.Spare ? Mustard : Ink, 3.f, Cream); }
	P.Text(TEXT("Vacation money"), Low + FVector2f(436, 14), EFont::ExtraBold, 22, Foam); P.Text(T.Phase == EPhase::Done || T.Phase == EPhase::Over ? FString(TEXT("All spent")) : Number(T.Cash), Low + FVector2f(436, 40), EFont::Black, 34, Mustard);
	P.Text(TEXT("Keepsakes"), Low + FVector2f(626, 14), EFont::ExtraBold, 22, Foam);
	if (T.Keeps.IsEmpty()) P.Text(TEXT("None yet"), Low + FVector2f(626, 48), EFont::Bold, 24, Cream);
	const float Step = FMath::Min(54.f, (Size.X - 660.f) / FMath::Max(T.Keeps.Num(), 1));
	for (int32 i = 0; i < T.Keeps.Num(); ++i) if (const FKeepsake* K = Named(Keepsakes(), T.Keeps[i])) Disc(Of(*K), Low + FVector2f(648 + i * Step, 64), 23.f);

	const FVector2f Box(Size.X, Size.Y - Strip - 12.f);
	if (T.Phase == EPhase::Way)
	{
		P.Plate(EPlate::Cream, At, Box);
		P.Text(V.Title, At + FVector2f(34, 22), EFont::Sign, 36, Navy);
		P.Text(FString::Printf(TEXT("%s, stop %d of %d"), *TripRoutes::Level(LevelNames[T.Level]).Title, T.Row + 2, Rows), At + FVector2f(Box.X - 34, 28), EFont::ExtraBold, 27, Navy, EAlign::Right);
		if (!T.News.IsEmpty()) P.Text(T.News, At + FVector2f(Box.X * .5f, Box.Y - 48), EFont::ExtraBold, Fit(T.News, EFont::ExtraBold, 26, Box.X - 60), DarkRed, EAlign::Center);
		const FMap& M = TripVacation::MapOf(T.Name, T.Seed);
		// Places on a drawn map don't stand in rows, so each is a little off.
		const auto Where = [&](int32 R, int32 L) { const float A = FMath::Frac(FMath::Sin(float(R * 37 + L * 91 + T.Seed % 97)) * 43758.f) - .5f, B = FMath::Frac(FMath::Sin(float(R * 71 + L * 29 + T.Seed % 89)) * 24634.f) - .5f; return At + FVector2f(96.f + R * (Box.X - 200.f) / (Rows - 1) + (R && R < Rows - 1 ? A * 38.f : 0.f), 186.f + L * (Box.Y - 356.f) * .5f + B * 34.f); };
		const TArray<int32> Ways = NextLanes();
		for (int32 R = 0; R + 1 < Rows; ++R) for (int32 L = 0; L < Lanes; ++L) for (const int32 To : M[R * Lanes + L].To)
		{
			if (!M[R * Lanes + L].IsThere()) continue;
			const bool bBeen = T.Way.IsValidIndex(R + 1) && T.Way[R] == L && T.Way[R + 1] == To, bNext = R == T.Row && L == T.Lane, bGone = R < T.Row && !bBeen;
			const FVector2f A = Where(R, L), B = Where(R + 1, To), D = (B - A).GetSafeNormal();
			const float Long = FVector2f::Distance(A, B) - 92.f;
			if (bBeen) { P.Line(TArray<FVector2f>{ A + D * 46.f, B - D * 46.f }, Hex(0xC8361F), 7.f); continue; }
			for (float S = 8.f; S < Long; S += 22.f) P.Circle(A + D * (46.f + S), bNext ? 5.5f : 4.f, bNext ? Hex(0xC8361F) : Navy.CopyWithNewOpacity(bGone ? .16f : .45f));
		}
		for (int32 R = 0; R < Rows; ++R) for (int32 L = 0; L < Lanes; ++L)
		{
			const FStop& S = M[R * Lanes + L];
			const FStopInfo* K = S.IsThere() ? KindOf(S.Kind) : nullptr;
			if (!K) continue;
			const bool bBeen = T.Way.IsValidIndex(R) && T.Way[R] == L, bLost = R <= T.Row && !bBeen;
			const int32 Pick = R == T.Row + 1 ? Ways.IndexOfByKey(L) : INDEX_NONE;
			const float Big = R == Rows - 1 ? 52.f : Pick >= 0 ? 46.f : 38.f;
			const FVector2f Mid = Where(R, L);
			FTripTile Face; Face.Icon = K->Icon; Face.Color = K->Color;
			if (Pick >= 0 && Pick == Selected) P.Circle(Mid, Big + 13.f, Mustard, 4.f, Ink);
			else if (Pick >= 0) P.Circle(Mid, Big + 7.f, Cream, 4.f, Hex(0xC8361F));
			Disc(Face, Mid, Big);
			if (bLost) P.Circle(Mid, Big, Cream.CopyWithNewOpacity(.72f));
			if (bBeen) P.Piece(TEXT("check"), Mid + FVector2f(12, -46), { 38, 38 });
			if (Pick >= 0) Spot(Pick, Mid - FVector2f(56, 56), { 112, 130 });
		}
		// The names come last, so no other stop lies on them.
		for (int32 R : { FMath::Max(T.Row + 1, 0), Rows - 1 }) for (int32 L = 0; L < Lanes; ++L)
		{
			const FStop& S = M[R * Lanes + L];
			const FStopInfo* K = S.IsThere() ? KindOf(S.Kind) : nullptr;
			const int32 Pick = R == T.Row + 1 ? Ways.IndexOfByKey(L) : INDEX_NONE;
			const float Big = R == Rows - 1 ? 52.f : 46.f;
			const FVector2f Mid = Where(R, L);
			if (K && (Pick >= 0 || R == Rows - 1))
			{
				// Above in the first lane and below in the others, on a strip of its own so that the road doesn't run through it.
				const float TW = Measure(K->Title, Font(EFont::ExtraBold, 23)).X, Up = L ? Big + 15.f : -Big - 47.f;
				P.Fill(Mid + FVector2f(-TW * .5f - 10.f, Up), { TW + 20.f, 32.f }, Ink, 10.f);
				P.Text(K->Title, Mid + FVector2f(0, Up + 3.f), EFont::ExtraBold, 23, Pick >= 0 && Pick == Selected ? Mustard : Cream, EAlign::Center);
			}
		}
		// The car stands where the last stop was.
		if (T.Row >= 0) { const FVector2f Mid = Where(T.Row, T.Lane); P.Standing(CarIcon(V.Car), Mid + FVector2f(-54, 20), { 108, 62 }); }
		const FVector2f Out(At.X + Box.X - 280, At.Y + Box.Y - 74), Plank(250, 52);
		if (Selected == Ways.Num()) P.FocusRing(Out, Plank);
		P.Plate(EPlate::Red, Out, Plank); P.Text(TEXT("End the vacation"), Out + FVector2f(125, 11), EFont::Sign, 21, Cream, EAlign::Center);
		Spot(Ways.Num(), Out, Plank);
		return true;
	}

	// Somebody or something wants an answer: a story, and a card for every choice.
	FString Head, Story;
	switch (T.Phase)
	{
	case EPhase::Prize: Head = TEXT("Something to remember it by"); Story = TEXT("Pick one. It counts until the vacation is over."); break;
	case EPhase::Meet: if (const FMeeting* M = Named(Meetings(), T.Met)) { Head = M->Title; Story = M->Story + TEXT("."); } break;
	case EPhase::Inn: Head = TEXT("Motel"); Story = TEXT("The ice machine hums all night and the pool is closed until further notice. One thing fits into a night."); break;
	case EPhase::Shop: Head = TEXT("Gift shop"); Story = TEXT("Everything says I love it here. Nobody can say where here is."); break;
	case EPhase::Done: Head = TEXT("Home again!"); Story = FString::Printf(TEXT("%s is over. A new stamp in the passport, %s gas money, and sand in places nobody will ever find."), *V.Title, *Number(T.Cash)); break;
	default: Head = TEXT("Vacation over"); Story = FString::Printf(TEXT("No spare days left. You made it past %d of %d stops, and that pays %s gas money. The postcards will say it was great."), T.Row + 1, Rows, *Number(T.Cash)); break;
	}
	P.Plate(EPlate::Navy, At, Box);
	P.Text(Head, At + FVector2f(Box.X * .5f, 30), EFont::Sign, Fit(Head, EFont::Sign, 46, Box.X - 80), Mustard, EAlign::Center);
	Block(P, Story, At + FVector2f(90, 100), { Box.X - 180, 84 }, EFont::Bold, 29, Cream, EAlign::Center);
	if (!T.News.IsEmpty() && T.Phase != EPhase::Done && T.Phase != EPhase::Over) P.Text(T.News, At + FVector2f(Box.X * .5f, 180), EFont::ExtraBold, 25, Foam, EAlign::Center);
	if (T.Phase == EPhase::Done || T.Phase == EPhase::Over)
	{
		const FVector2f Mid = At + FVector2f(Box.X * .5f, 200.f + (Box.Y - 320.f) * .5f);
		if (HasPicture(V.Icon)) P.Image(V.Icon, Mid - FVector2f(112, 112), { 224, 224 }, T.Phase == EPhase::Done ? FLinearColor::White : FLinearColor(.3f, .32f, .36f, .8f), -9.f);
		else { P.Circle(Mid, 110.f, T.Phase == EPhase::Done ? Hex(0x12938C) : Hex(0x33465C), 10.f, Cream); P.Star(Mid, 64.f, Mustard); }
		const FVector2f B(Mid.X - 150, At.Y + Box.Y - 104), BS(300, 68);
		P.FocusRing(B, BS); P.Plate(EPlate::Mustard, B, BS); P.Text(TEXT("Unpack"), B + FVector2f(150, 15), EFont::Sign, 30, Ink, EAlign::Center);
		Spot(0, B, BS);
		return true;
	}
	const int32 N = All.Num();
	const float Wide = FMath::Min((Box.X - 60.f - (N - 1) * 16.f) / FMath::Max(N, 1), 380.f), High = Box.Y - 244.f, X0 = At.X + (Box.X - N * Wide - (N - 1) * 16.f) * .5f;
	for (int32 i = 0; i < N; ++i)
	{
		const FTripTile& C = All[i];
		const FVector2f B(X0 + i * (Wide + 16.f), At.Y + 218.f), BS(Wide, High);
		if (i == Selected) P.FocusRing(B, BS);
		P.Plate(EPlate::Cream, B, BS);
		Disc(C, B + FVector2f(Wide * .5f, 74), 52.f);
		const FPainter Q = C.bFaint ? P.Faded(.5f) : P;
		Block(Q, C.Title, B + FVector2f(16, 138), { Wide - 32, 62 }, EFont::Sign, 27, Navy, EAlign::Center);
		Block(Q, C.What, B + FVector2f(18, 206), { Wide - 36, FMath::Max(High - 216.f - (C.Note.IsEmpty() ? 0.f : 52.f), 40.f) }, EFont::Bold, 24, Ink, EAlign::Center);
		if (!C.Note.IsEmpty()) P.Text(C.Note, B + FVector2f(Wide * .5f, High - 52), EFont::Black, 34, C.bFaint ? DarkRed : Navy, EAlign::Center);
		Spot(i, B, BS);
	}
	return true;
}

FTripExtra& TheTripVacation() { static FTripVacation Only; return Only; }

namespace
{
	FTunePageMaker VacationsPage(TEXT("Survival vacations"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		P.Choice(TEXT("Pack for this one now (Enter)"), NAME_None, [] { TArray<FString> All; for (const FVacationInfo& V : Vacations()) All.Add(V.Title); return All; }, [] { return TestVacation; }, [](int32 I) { TestVacation = I; }).Starts(0)
			.OnEnter([] { if (Vacations().IsValidIndex(TestVacation)) TripVacation::Begin(Vacations()[TestVacation].Name); });
		P.Number(TEXT("Stamps on that one"), TEXT("stamps"), NAME_None, 1, 0, MostStamps, 0, [] { return Vacations().IsValidIndex(TestVacation) ? float(TripVacation::Stamps(Vacations()[TestVacation].Name)) : 0.f; }, [](double V) { if (Vacations().IsValidIndex(TestVacation)) FTripBook::Get().SetNote(StampKey(Vacations()[TestVacation].Name), float(V)); });
		P.Number(TEXT("Spare days"), TEXT("days"), NAME_None, 1, 0, 9, 0, [] { return float(Tour().Spare); }, [](double V) { Tour().Spare = int32(V); Tour().Write(); }).Starts(FirstSpare);
		P.Number(TEXT("Vacation money"), TEXT(""), NAME_None, 10, 0, 999, 0, [] { return float(Tour().Cash); }, [](double V) { Tour().Cash = int32(V); Tour().Write(); }).Starts(30);
		P.Action(TEXT("One more keepsake"), [] { if (Tour().IsOn()) { Give("Keep", 1.f); Tour().Write(); } }, [] { return Number(Tour().Keeps.Num()); });
		P.Choice(TEXT("Meet somebody at the roadside now (Enter)"), NAME_None, [] { TArray<FString> All; for (const FMeeting& M : Meetings()) All.Add(M.Title); return All; }, [] { return TestStop; }, [](int32 I) { TestStop = I; }).Starts(0)
			.OnEnter([] { if (Tour().IsOn() && Tour().Car && Meetings().IsValidIndex(TestStop)) { Tour().Met = Meetings()[TestStop].Name; Tour().Phase = EPhase::Meet; Tour().Write(); } });
		P.Action(TEXT("End the vacation"), [] { TripVacation::GoHome(); }, [] { return Tour().IsOn() ? Tour().Info()->Title : FString(TEXT("None")); });
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
