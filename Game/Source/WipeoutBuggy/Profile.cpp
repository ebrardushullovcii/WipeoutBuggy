#include "Profile.h"
#include "PhoneApp.h"
#include "Arsenal.h"
#include "MapActors.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "FirstHour.h"
#include "GameData.h"
#include "GameSettings.h"
#include "HAL/PlatformTime.h"
#include "Misc/PackageName.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "RoundGame.h"
#include "RaceDirector.h"
#include "RaceData.h"
#include "RoundSave.h"
#include "SaveSteps.h"
#include "SaveWriter.h"
#include "TankHats.h"
#include "Newcomers.h"
#include "CloudSaves.h"
#include "Trophies.h"

namespace
{
	const FName KCar("Car"), KDriver("Driver"), KTower("Tower"), KMap("Map"), KSpot("TowerSpot");
	const TCHAR* FieldOf(FName Kind) { return Kind == KCar ? TEXT("cars") : Kind == KDriver ? TEXT("drivers") : Kind == KTower ? TEXT("towers") : Kind == KSpot ? TEXT("towerSpots") : TEXT("maps"); }

	TSharedRef<FJsonObject> Child(const TSharedRef<FJsonObject>& Of, const FString& Name)
	{
		const TSharedPtr<FJsonObject>* Is = nullptr;
		if (Of->TryGetObjectField(Name, Is)) return Is->ToSharedRef();
		const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
		Of->SetObjectField(Name, New);
		return New;
	}
	const TSharedPtr<FJsonObject> Look(const TSharedPtr<FJsonObject>& Of, const TCHAR* Name)
	{
		const TSharedPtr<FJsonObject>* Is = nullptr;
		return Of && Of->TryGetObjectField(Name, Is) ? *Is : nullptr;
	}
	// The first occurrence of each name owns its number key. Keep the array in file order.
	TArray<FName> ReadTowers(const TSharedPtr<FJsonObject>& Of, const TCHAR* Field)
	{
		TArray<FName> Result;
		const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
		if (Of && Of->TryGetArrayField(Field, Values)) for (const auto& V : *Values)
		{
			FString S;
			if (V && V->Type == EJson::String && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE)
				Result.AddUnique(FName(*S));
		}
		return Result;
	}
	void WriteProfileNames(const TSharedRef<FJsonObject>& Into, const TCHAR* Field, TArray<FName> Names, bool bSort = true)
	{
		if (bSort) Names.Sort(FNameLexicalLess());
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FName N : Names) Out.Add(MakeShared<FJsonValueString>(N.ToString()));
		Into->SetArrayField(Field, Out);
	}
	/** Numbers from a file can be anything. */
	int32 Whole(const TSharedPtr<FJsonObject>& Of, const TCHAR* Name, int32 Most = 100000000)
	{
		double V = 0;
		return Of && Of->TryGetNumberField(Name, V) && FMath::IsFinite(V) ? FMath::RoundToInt32(FMath::Clamp(V, 0.0, (double)Most)) : 0;
	}
	/** Accept missing fields and future additions. Only a known field of the wrong type
	 * sends us to the next copy. Keep usable siblings for the last-resort recovery. */
	bool CheckProfile(const TSharedPtr<FJsonObject>& Root)
	{
		bool bGood = true;
		const auto Check = [&bGood](const TSharedPtr<FJsonObject>& Object, const TCHAR* Key, EJson Type)
		{
			if (!Object) return;
			const TSharedPtr<FJsonValue> V = Object->TryGetField(Key);
			if (!V) return;
			if (V->Type != Type) { bGood = false; Object->RemoveField(Key); return; }
			// All known arrays are lists of names. ReadAll keeps their valid entries.
			if (Type == EJson::Array) for (const auto& Entry : V->AsArray())
				if (!Entry || Entry->Type != EJson::String) { bGood = false; break; }
		};
		const auto Section = [&Check](const TSharedPtr<FJsonObject>& Object, const TCHAR* Key)
		{
			Check(Object, Key, EJson::Object);
			return Look(Object, Key);
		};
		Check(Root, TEXT("points"), EJson::Number);
		Check(Root, TEXT("finishTipSeen"), EJson::Boolean);
		for (const TCHAR* K : { TEXT("racesWon"), TEXT("stickers"), TEXT("newDrivers") }) Check(Root, K, EJson::Array);
		const auto Owned = Section(Root, TEXT("unlocked"));
		for (const FName K : { KCar, KDriver, KTower, KMap, KSpot }) Check(Owned, FieldOf(K), EJson::Array);
		const auto Totals = Section(Root, TEXT("totals"));
		for (const TCHAR* K : { TEXT("rounds"), TEXT("endlessPaid"), TEXT("wins"), TEXT("surfers"), TEXT("flips"), TEXT("pointsEarned"), TEXT("seconds") }) Check(Totals, K, EJson::Number);
		const auto Last = Section(Root, TEXT("lastChoice"));
		for (const TCHAR* K : { TEXT("map"), TEXT("difficulty"), TEXT("car"), TEXT("driver") }) Check(Last, K, EJson::String);
		Check(Last, TEXT("towers"), EJson::Array);
		const auto First = Section(Root, TEXT("firstHour"));
		for (const TCHAR* K : { TEXT("shortRoundDone"), TEXT("tutorialOffered"), TEXT("tutorialSkipped") }) Check(First, K, EJson::Boolean);
		for (const TCHAR* K : { TEXT("shortRounds"), TEXT("lostInRow"), TEXT("easyTips") }) Check(First, K, EJson::Number);

		const FGameData& Data = FGameData::Get();
		if (const auto Garage = Section(Root, TEXT("garage")))
			for (const FDataRow& Car : Data.Table("cars").Rows)
				if (const auto Parts = Section(Garage, *Car.Cells[0]))
					for (const FName Part : UProfile::Parts()) Check(Parts, *Part.ToString(), EJson::Number);
		if (const auto Tried = Section(Root, TEXT("challenges")))
			for (const FDataRow& Driver : Data.Table("drivers").Rows) Check(Tried, *Driver.Cells[0], EJson::Number);
		const auto Extras = Section(Root, TEXT("endless")), Records = Section(Root, TEXT("records"));
		for (const FDataRow& Map : Data.Table("maps").Rows)
		{
			Check(Extras, *Map.Cells[0], EJson::Number);
			if (const auto Scores = Section(Records, *Map.Cells[0]))
				for (const auto& Difficulty : Data.Difficulties)
					if (const auto Score = Section(Scores, *Difficulty.Key.ToString()))
					{
						Check(Score, TEXT("won"), EJson::Boolean);
						for (const TCHAR* K : { TEXT("bestWave"), TEXT("ofWaves"), TEXT("bestSeconds") }) Check(Score, K, EJson::Number);
					}
		}
		return bGood;
	}

	float Rate(FName Difficulty) { const FDifficultyInfo* D = FGameData::Get().Difficulties.Find(Difficulty); return D ? D->GaragePoints : 1.f; }
	float PointsOf(const TCHAR* Row) { return FGameData::Get().Table("garage_points").Get(Row).Num("Points"); }
	/** The fourth lost wheel and the shopping cart go into the same save. Only wheels in the save count, the ones from F1 are gone when the game closes. */
	void CompleteShoppingCart(TSet<FName>& Cars)
	{
		if (Cars.Contains("CartWheel_01") && Cars.Contains("CartWheel_02") && Cars.Contains("CartWheel_03") && Cars.Contains("CartWheel_04")) Cars.Add("ShoppingCart");
	}
	/** Rows without a Ready column count as ready. */
	bool Ready(FName Table, FName Name)
	{
		const FDataRow* R = FGameData::Get().Table(Table).Find(Name);
		return R && (!R->Columns->Contains("Ready") || R->Flag("Ready"));
	}
}

const TArray<FName>& UProfile::Parts() { static const TArray<FName> List = { "Engine", "Suspension", "Tires", "Armor" }; return List; }

UProfile* UProfile::Get(const UObject* Anything)
{
	const UWorld* W = Anything ? Anything->GetWorld() : nullptr;
	const UGameInstance* G = W ? W->GetGameInstance() : nullptr;
	return G ? G->GetSubsystem<UProfile>() : nullptr;
}

void UProfile::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	File = MakeUnique<FSafeFile>(TEXT("Profile"), FSafeFile::IsTest());
	FSafeFile::EFound Found;
	FSaveWriter::Get().Wait(); // whatever the last one still had on its way
	Raw = File->Load(Found, CheckProfile);
	// What other computers have done comes in before anybody reads it. See CloudSaves.h.
	FCloudSaves& Cloud = FCloudSaves::Get();
	const bool bCame = Cloud.Join(Raw.ToSharedRef());
	ReadAll();
	SavedPayouts = Payouts();
	if (File->bFromNewer) Notice = TEXT("Your saved game comes from a newer version of the game. A copy of it is in the save folder.");
	else if (!Cloud.Notice.IsEmpty()) Notice = Cloud.Notice;
	if (Found == FSafeFile::EFound::Backup) { Notice = TEXT("Your saved game was damaged. We went back to the last good one."); Save(); }
	else if (Found == FSafeFile::EFound::Partial) Notice = TEXT("Your saved game was damaged. We kept the parts we could read. The original is in the save folder.");
	else if (Found == FSafeFile::EFound::Lost) Notice = TEXT("Your saved game was damaged and has no good copy. The damaged files are still in the save folder.");
	if (bCame && Found != FSafeFile::EFound::Backup) Save(); // Backup has saved already
	else { FTrophies::Get().ProfileSaved(*this); Cloud.Post(Raw.ToSharedRef()); }
}

bool UProfile::TakeInCloud()
{
	FCloudSaves& Cloud = FCloudSaves::Get();
	if (!Cloud.IsOn()) return false;
	FSaveWriter::Get().Wait();
	Hear();
	Save(); // what is only in memory goes into Raw first
	const bool bCame = Cloud.Join(Raw.ToSharedRef());
	if (!Cloud.Notice.IsEmpty()) Notice = Cloud.Notice;
	if (!bCame)
	{
		// The letter can still have brought achievements, or a trip and an island that earn some.
		FTrophies::Get().Look();
		FTrophies::Get().Keep(false);
		return false;
	}
	const FMenuPick Was = Choice;
	ReadAll();
	Choice = Was; Fix();
	Save();
	return true;
}

double UProfile::CostOf(const FJsonObject& Root)
{
	double Sum = 0.;
	const TSharedPtr<FJsonObject>* Is = nullptr;
	if (Root.TryGetObjectField(TEXT("garage"), Is) && *Is)
		for (const FDataRow& R : FGameData::Get().Table("garage_upgrades").Rows)
			if (R.Int("Level") <= Whole(Look(*Is, *R.Text("Car")), *R.Text("Part"), MostLevels)) Sum += R.Int("Cost");
	const TArray<TSharedPtr<FJsonValue>>* Cars = nullptr;
	FString S;
	TSet<FName> Free;
	if (Root.TryGetArrayField(TEXT("crossed"), Cars)) for (const TSharedPtr<FJsonValue>& V : *Cars) if (V && V->TryGetString(S) && S.Len() < NAME_SIZE) Free.Add(FName(*S));
	if (Root.TryGetObjectField(TEXT("unlocked"), Is) && *Is && (*Is)->TryGetArrayField(TEXT("cars"), Cars))
		for (const TSharedPtr<FJsonValue>& V : *Cars)
			if (V && V->TryGetString(S) && S.Len() < NAME_SIZE && !Free.Contains(FName(*S)) && !FGameData::Get().Table("secret_cars").Find(FName(*S))) Sum += FMath::Max(PriceOf(FName(*S)), 0);
	return Sum;
}

// ---------------------------------------------------------------- the file

void UProfile::ReadAll()
{
	Bank = Whole(Raw, TEXT("points"));
	PlayedElsewhere = FCloudSaves::PlayedElsewhere(*Raw); // or a round that waits here would count as paid
	Garage.Reset(); Open.Reset(); Records.Reset(); RacesWon.Reset(); PendingTimes.Reset(); Album.Reset(); Challenges.Reset(); Welcome.Reset(); Extras.Reset();
	const auto Names = [](const TSharedPtr<FJsonObject>& Of, const TCHAR* Field, TSet<FName>& Into)
	{
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		FString S;
		if (Of && Of->TryGetArrayField(Field, List)) for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->TryGetString(S) && S.Len() < NAME_SIZE && !S.IsEmpty()) Into.Add(FName(*S));
	};
	const TSharedPtr<FJsonObject> Owned = Look(Raw, TEXT("unlocked"));
	for (const FName Kind : { KCar, KDriver, KTower, KMap, KSpot }) Names(Owned, FieldOf(Kind), Open.Add(Kind));
	CompleteShoppingCart(Open.FindOrAdd(KCar)); // for a save from before both went in together, if the PC went off between the two
	if (const TSharedPtr<FJsonObject> Cars = Look(Raw, TEXT("garage")))
		for (const FDataRow& Car : FGameData::Get().Table("cars").Rows)
			if (const TSharedPtr<FJsonObject> One = Look(Cars, *Car.Cells[0]))
				for (const FName Part : Parts()) Garage.FindOrAdd(FName(*Car.Cells[0])).Add(Part, Whole(One, *Part.ToString(), MostLevels));
	if (const TSharedPtr<FJsonObject> Maps = Look(Raw, TEXT("records")))
		for (const auto& Map : Maps->Values)
		{
			if (Map.Key.IsEmpty() || Map.Key.Len() >= NAME_SIZE) continue;
			for (const TPair<FName, FDifficultyInfo>& D : FGameData::Get().Difficulties)
				if (const TSharedPtr<FJsonObject> One = Look(Look(Maps, *FString(Map.Key)), *D.Key.ToString()))
				{
					FRecord& R = Records.FindOrAdd(FName(*FString(Map.Key))).Add(D.Key);
					One->TryGetBoolField(TEXT("won"), R.bWon); R.Wave = Whole(One, TEXT("bestWave"), 10000); R.Of = Whole(One, TEXT("ofWaves"), 1000);
					// Compare the same time after a restart, even for wins less than a second apart.
					double Time = 0.;
					if (One->TryGetNumberField(TEXT("bestSeconds"), Time) && FMath::IsFinite(Time)) R.Seconds = float(FMath::Clamp(Time, 0., 1.e8));
				}
		}
	Names(Raw, TEXT("racesWon"), RacesWon);
	// A finish and its best time are committed together. If the program closed
	// before the separate time file was replaced, finish that write on retry.
	// Use only known route names for file access. A previous version may have
	// set a better time in the meantime.
	if (const auto Times = Look(Raw, TEXT("raceTimesToWrite")))
		for (const auto& Track : FRaceData::Get().Tracks)
			for (const TCHAR* Suffix : { TEXT(""), TEXT("Long"), TEXT("Fast") })
			{
				const FString Key = Track.Name.ToString() + Suffix;
				double Value = 0.;
				if (!Times->TryGetNumberField(Key, Value) || !(Value > 0. && Value <= 86400.)) continue;
				const FName Route(*Key);
				const float Best = ARaceDirector::BestOn(Route);
				if (Best <= 0.f || float(Value) < Best) PendingTimes.Add(Route, float(Value));
			}
	Names(Raw, TEXT("stickers"), Album);
	ChestRound = ChestPaid = 0;
	if (const TSharedPtr<FJsonObject> Paid = Look(Raw, TEXT("chestPoints")))
	{
		// This is the saved round's signed random seed, not a point total.
		double Seed = 0.;
		if (Paid->TryGetNumberField(TEXT("round"), Seed) && Seed >= MIN_int32 && Seed <= MAX_int32)
		{
			ChestRound = int32(Seed);
			ChestPaid = Whole(Paid, TEXT("paid"));
		}
	}
	if (const TSharedPtr<FJsonObject> Tried = Look(Raw, TEXT("challenges")))
		for (const FDataRow& R : FGameData::Get().Table("drivers").Rows)
		{
			// Jump records and time spent drifting can include fractions of a second.
			double Value = 0.;
			if (Tried->TryGetNumberField(*R.Cells[0], Value) && FMath::IsFinite(Value) && Value > 0.)
				Challenges.Add(FName(*R.Cells[0]), float(FMath::Min(Value, 1.e8)));
		}
	if (const TSharedPtr<FJsonObject> Most = Look(Raw, TEXT("endless")))
		for (const FDataRow& R : FGameData::Get().Table("maps").Rows) if (const int32 N = Whole(Most, *R.Cells[0], 100000)) Extras.Add(FName(*R.Cells[0]), N);
	TSet<FName> New; Names(Raw, TEXT("newDrivers"), New);
	for (const FName N : New) if (CanUse(KDriver, N)) Welcome.Add(N);
	const TSharedPtr<FJsonObject> All = Look(Raw, TEXT("totals"));
	Played = Whole(All, TEXT("rounds")); EndlessPaid = Whole(All, TEXT("endlessPaid")); Wins = Whole(All, TEXT("wins")); Kills = Whole(All, TEXT("surfers")); Flips = Whole(All, TEXT("flips")); Earned = Whole(All, TEXT("pointsEarned")); Seconds = Whole(All, TEXT("seconds"));
	{
		const TSharedPtr<FJsonObject> Start = Look(Raw, TEXT("firstHour"));
		bGentle = Start.IsValid(); bShortDone = bOffered = bSkipped = false; ShortPlayed = Whole(Start, TEXT("shortRounds"), 1000); GivenNow = 0;
		LostInRow = Whole(Start, TEXT("lostInRow"), 1000); TipsSeen = Whole(Start, TEXT("easyTips"), 1000); bTipNow = bTipOwed = false;
		// Saves from before the tutorial had its name say the same with these: a short round that was won, or lost twice, brought its points.
		if (Start) { Start->TryGetBoolField(TEXT("shortRoundDone"), bShortDone); Start->TryGetBoolField(TEXT("tutorialOffered"), bOffered); Start->TryGetBoolField(TEXT("tutorialSkipped"), bSkipped); }
	}
	BuildLessons = Whole(Raw, TEXT("buildLessons"), 7);
	bFinishSeen = bFinishNow = bFinishOwed = false;
	if (Raw) Raw->TryGetBoolField(TEXT("finishTipSeen"), bFinishSeen);
	Adopt();
	Choice = FMenuPick();
	if (const TSharedPtr<FJsonObject> L = Look(Raw, TEXT("lastChoice")))
	{
		const auto Word = [&L](const TCHAR* Field, FName& Into) { FString S; if (L->TryGetStringField(Field, S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Into = FName(*S); };
		Word(TEXT("map"), Choice.Map); Word(TEXT("difficulty"), Choice.Difficulty); Word(TEXT("driver"), Choice.Driver); Word(TEXT("car"), Choice.Car);
		Choice.Towers = ReadTowers(L, TEXT("towers"));
		// The only map an older save can tell us about. Keep it when the next round is elsewhere.
		if (!Raw->TryGetField(TEXT("towersByMap")) && !Choice.Towers.IsEmpty() && CanUse(KMap, Choice.Map))
			WriteProfileNames(Child(Raw.ToSharedRef(), TEXT("towersByMap")), *Choice.Map.ToString(), Choice.Towers, false);
	}
	Fix();
}

/** Whatever the file said, what comes out of here can be played. */
void UProfile::Fix()
{
	if (!CanUse(KMap, Choice.Map)) Choice.Map = "Coast";
	if (!FGameData::Get().Difficulties.Contains(Choice.Difficulty)) Choice.Difficulty = "Medium";
	if (!CanUse(KDriver, Choice.Driver)) Choice.Driver = "NanaNitro";
	if (!CanUse(KCar, Choice.Car)) Choice.Car = "Buggy";
	FilterTowers(Choice.Towers);
	// New players, and anyone whose towers are gone, get the first ones that work.
	if (Choice.Towers.IsEmpty()) for (const FName T : FGameData::Get().TowerOrder) if (Choice.Towers.Num() < TowerSpots() && CanUse(KTower, T)) Choice.Towers.Add(T);
}

void UProfile::FilterTowers(TArray<FName>& Towers) const
{
	Towers.RemoveAll([this](FName T) { return !CanUse(KTower, T); });
	// A save from before there were more spots has four, and keeps them. Fewer than there are spots is fine.
	if (const int32 Spots = TowerSpots(); Towers.Num() > Spots) Towers.SetNum(Spots);
}

TArray<FName> UProfile::TowersFor(FName Map) const
{
	TArray<FName> Result;
	if (bMapTowers)
	{
		Result = ReadTowers(Look(Raw, TEXT("towersByMap")), *Map.ToString());
		FilterTowers(Result);
	}
	if (Result.IsEmpty()) { Result = Choice.Towers; FilterTowers(Result); }
	return Result;
}

void UProfile::Deinitialize()
{
	FSaveWriter::Get().Wait(); // it still holds the file
	Hear();
	if (bUnsaved) Save();
	RetryTimes();
	FTankHats::RetrySave();
	FTrophies::Get().Keep(false);
	FCloudSaves::Get().Post(Raw.ToSharedRef());
	Super::Deinitialize();
}

void UProfile::Hear()
{
	FSaveWriter::FDone Done;
	if (!File || !FSaveWriter::Get().Take(*File, Done)) return;
	bUnsaved = !Done.bGood;
	// Changes to the payout count always save synchronously, draining earlier jobs first.
	if (Done.bGood) SavedPayouts = Payouts();
	UE_LOG(LogTemp, Display, TEXT("Profile %s: %.2f ms for the text (%d characters), %.2f ms for the files%s"), bUnsaved ? TEXT("NOT saved") : TEXT("saved"), TextMs, Done.Characters, Done.Ms, bWroteBeside ? TEXT(" beside the game") : TEXT(""));
}

void UProfile::Save(bool bWritesBeside)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Profile_Save);
	const double From = FPlatformTime::Seconds();
	++Changes;
	const TSharedRef<FJsonObject> Root = Raw.ToSharedRef();
	Root->SetNumberField(TEXT("version"), FMath::Max(Whole(Raw, TEXT("version")), FSaveSteps::Now(TEXT("Profile"))));
	Root->SetNumberField(TEXT("points"), Bank);
	const TSharedRef<FJsonObject> Owned = Child(Root, TEXT("unlocked"));
	for (const TPair<FName, TSet<FName>>& O : Open) WriteProfileNames(Owned, FieldOf(O.Key), O.Value.Array());
	const TSharedRef<FJsonObject> Cars = Child(Root, TEXT("garage"));
	for (const auto& Car : Garage) for (const auto& Part : Car.Value) Child(Cars, Car.Key.ToString())->SetNumberField(Part.Key.ToString(), Part.Value);
	const TSharedRef<FJsonObject> Maps = Child(Root, TEXT("records"));
	for (const auto& Map : Records) for (const auto& D : Map.Value)
	{
		const TSharedRef<FJsonObject> One = Child(Child(Maps, Map.Key.ToString()), D.Key.ToString());
		One->SetBoolField(TEXT("won"), D.Value.bWon); One->SetNumberField(TEXT("bestWave"), D.Value.Wave); One->SetNumberField(TEXT("ofWaves"), D.Value.Of); One->SetNumberField(TEXT("bestSeconds"), D.Value.Seconds);
	}
	WriteProfileNames(Root, TEXT("racesWon"), RacesWon.Array());
	if (PendingTimes.IsEmpty()) Root->RemoveField(TEXT("raceTimesToWrite"));
	else
	{
		const auto Times = MakeShared<FJsonObject>();
		for (const auto& Pair : PendingTimes) Times->SetNumberField(Pair.Key.ToString(), Pair.Value);
		Root->SetObjectField(TEXT("raceTimesToWrite"), Times);
	}
	WriteProfileNames(Root, TEXT("stickers"), Album.Array());
	if (ChestPaid) { const TSharedRef<FJsonObject> Paid = Child(Root, TEXT("chestPoints")); Paid->SetNumberField(TEXT("round"), ChestRound); Paid->SetNumberField(TEXT("paid"), ChestPaid); }
	const TSharedRef<FJsonObject> Tried = Child(Root, TEXT("challenges"));
	// What is gone here has to go there too. Names this version doesn't know stay.
	for (const FDataRow& R : FGameData::Get().Table("drivers").Rows) Tried->RemoveField(*R.Cells[0]);
	for (const TPair<FName, float>& C : Challenges) Tried->SetNumberField(C.Key.ToString(), C.Value);
	WriteProfileNames(Root, TEXT("newDrivers"), Welcome, false);
	const TSharedRef<FJsonObject> Most = Child(Root, TEXT("endless"));
	for (const FDataRow& R : FGameData::Get().Table("maps").Rows) Most->RemoveField(*R.Cells[0]);
	for (const TPair<FName, int32>& E : Extras) Most->SetNumberField(E.Key.ToString(), E.Value);
	const TSharedRef<FJsonObject> All = Child(Root, TEXT("totals"));
	All->SetNumberField(TEXT("rounds"), Played); All->SetNumberField(TEXT("wins"), Wins); All->SetNumberField(TEXT("surfers"), Kills); All->SetNumberField(TEXT("flips"), Flips);
	if (EndlessPaid) All->SetNumberField(TEXT("endlessPaid"), EndlessPaid); // only for telling a paid round from a waiting one, and not before there is one
	All->SetNumberField(TEXT("pointsEarned"), Earned); All->SetNumberField(TEXT("seconds"), FMath::RoundToInt(Seconds));
	const TSharedRef<FJsonObject> L = Child(Root, TEXT("lastChoice"));
	L->SetStringField(TEXT("map"), Choice.Map.ToString()); L->SetStringField(TEXT("difficulty"), Choice.Difficulty.ToString()); L->SetStringField(TEXT("driver"), Choice.Driver.ToString()); L->SetStringField(TEXT("car"), Choice.Car.ToString());
	WriteProfileNames(L, TEXT("towers"), Choice.Towers, false); // their order is their number key
	// An empty object distinguishes a new profile that only browsed maps from a legacy pick.
	if (!Root->TryGetField(TEXT("towersByMap"))) Child(Root, TEXT("towersByMap"));
	// Only a new start has this. Every other file stays as it always was.
	if (bGentle) { const TSharedRef<FJsonObject> Start = Child(Root, TEXT("firstHour")); Start->SetBoolField(TEXT("shortRoundDone"), bShortDone); Start->SetNumberField(TEXT("shortRounds"), ShortPlayed); if (bOffered) Start->SetBoolField(TEXT("tutorialOffered"), true); else Start->RemoveField(TEXT("tutorialOffered")); if (bSkipped) Start->SetBoolField(TEXT("tutorialSkipped"), true); else Start->RemoveField(TEXT("tutorialSkipped")); if (LostInRow) Start->SetNumberField(TEXT("lostInRow"), LostInRow); else Start->RemoveField(TEXT("lostInRow")); if (TipsSeen) Start->SetNumberField(TEXT("easyTips"), TipsSeen); else Start->RemoveField(TEXT("easyTips")); }
	else Root->RemoveField(TEXT("firstHour"));
	if (BuildLessons) Root->SetNumberField(TEXT("buildLessons"), BuildLessons); else Root->RemoveField(TEXT("buildLessons"));
	if (bFinishSeen) Root->SetBoolField(TEXT("finishTipSeen"), true); else Root->RemoveField(TEXT("finishTipSeen"));
	// Whose part is whose has to be in the file too, or after a crash the next meeting counts it twice.
	if (FCloudSaves& Cloud = FCloudSaves::Get(); Cloud.IsOn()) FCloudSaves::Stamp(*Root, Cloud.Device());
	FString ForFile = FSafeFile::MakeText(Root);
	TextMs = float((FPlatformTime::Seconds() - From) * 1000.0);
	bWroteBeside = bWritesBeside && FSaveWriter::bBeside;
	SinceTry = 0.f;
	FSaveWriter::Get().Give(*File, MoveTemp(ForFile));
	FTrophies::Get().ProfileSaved(*this);
	if (bWroteBeside) return;
	FSaveWriter::Get().Wait();
	Hear();
	if (!bUnsaved) FCloudSaves::Get().Post(Root);
}

float UProfile::RaceTime(FName Track) const
{
	if (const float* Waiting = PendingTimes.Find(Track)) return *Waiting;
	return ARaceDirector::BestOn(Track);
}

void UProfile::RememberTime(FName Track, float SecondsTaken)
{
	if (ARaceDirector::WriteBest(Track, SecondsTaken)) PendingTimes.Remove(Track);
	else PendingTimes.Add(Track, SecondsTaken);
}

bool UProfile::HasUnwrittenProgress() const
{
	return bUnsaved || PendingTimes.Num() > 0 || FTankHats::Unsaved();
}

void UProfile::RetryTimes()
{
	for (auto It = PendingTimes.CreateIterator(); It; ++It)
		if (ARaceDirector::WriteBest(It.Key(), It.Value())) It.RemoveCurrent();
}

void UProfile::TryAgain(float RealDt)
{
	Hear();
	SinceTry += RealDt;
	if (SinceTry < 5.f || FSaveWriter::Get().IsBusy()) return;
	SinceTry = 0.f;
	if (bUnsaved) Save(true);
	RetryTimes();
	FTankHats::RetrySave();
	if (FGameSettings::Get().bUnsaved) FGameSettings::Get().Keep();
}

// ---------------------------------------------------------------- the garage

int32 UProfile::Level(FName Car, FName Part) const { const TMap<FName, int32>* C = Garage.Find(Car); return C ? C->FindRef(Part) : 0; }

TMap<FName, int32> UProfile::Levels(FName Car) const
{
	TMap<FName, int32> Out;
	for (const FName Part : Parts()) Out.Add(Part, Level(Car, Part));
	return Out;
}

FGarageOffer UProfile::Offer(FName Car, FName Part) const
{
	FGarageOffer O;
	O.Part = Part;
	const int32 Next = Level(Car, Part) + 1;
	for (const FDataRow& R : FGameData::Get().Table("garage_upgrades").Rows)
		if (R.Name("Car") == Car && R.Name("Part") == Part && R.Int("Level") == Next) { O.Level = Next; O.Cost = R.Int("Cost"); O.What = R.Text("What"); }
	return O;
}

FGarageOffer UProfile::Cheapest(FName Car) const
{
	FGarageOffer Best;
	for (const FName Part : Parts()) if (const FGarageOffer O = Offer(Car, Part); O.Level && (!Best.Level || O.Cost < Best.Cost)) Best = O;
	return Best;
}

int32 UProfile::CanAfford(FName Car) const
{
	int32 N = 0;
	for (const FName Part : Parts()) if (const FGarageOffer O = Offer(Car, Part); O.Level && O.Cost <= Bank) ++N;
	return N;
}

bool UProfile::Buy(FName Car, FName Part)
{
	const FGarageOffer O = Offer(Car, Part);
	if (!O.Level || O.Cost > Bank) return false;
	Bank -= O.Cost;
	Garage.FindOrAdd(Car).Add(Part, O.Level);
	Save();
	return true;
}

int32 UProfile::PriceOf(FName Car) { const FDataRow* R = FGameData::Get().Table("cars").Find(Car); return R ? R->Int("UnlockCost") : 0; }

bool UProfile::IsSecret(FName Car) const { return FGameData::Get().Table("secret_cars").Find(Car) && !Owns(KCar, Car); }

bool UProfile::BuyCar(FName Car)
{
	const int32 Cost = PriceOf(Car);
	if (Cost <= 0 || Cost > Bank || Owns(KCar, Car) || !InGame(KCar, Car)) return false;
	Bank -= Cost;
	Open.FindOrAdd(KCar).Add(Car);
	Save();
	return true;
}

// ---------------------------------------------------------------- what is open

bool UProfile::InGame(FName Kind, FName Name)
{
	// Cars and towers follow the Ready columns of car_extras and towers, and a map is in once its level is.
	if (Kind == KCar) return Name == "Buggy" || Pretend.Contains(Name) || Ready("car_extras", Name);
	if (Kind == KDriver)
	{
		// A driver is in the game once the model is.
		static TMap<FName, bool> Has;
		if (const bool* b = Has.Find(Name)) return *b;
		return Has.Add(Name, FPackageName::DoesPackageExist(ABuggyPawn::DriverFolder(Name) + TEXT("Driver")));
	}
	if (Kind == KMap) return ADriveMap::Exists(Name);
	return Ready("towers", Name);
}

bool UProfile::Owns(FName Kind, FName Name) const
{
	if ((Kind == KCar && Name == "Buggy") || (Kind == KDriver && Name == "NanaNitro") || (Kind == KMap && Name == "Coast")) return true;
	// A win opens the next map. It follows from the wins themselves, so it also counts for those from before, when a race stood in between. The list below still has the maps that were won in races.
	if (Kind == KMap) if (const FName Before = MapBefore(Name); !Before.IsNone() && !StarsToOpen(Name) && Owns(KMap, Before)) return true;
	// Four towers are there from the start, the others come with stars.
	// A new start gets them handed over after a round, a few at a time, and then they're in its list below.
	if (Kind == KTower) if (const int32 Need = StarsForTower(Name); Need ? !IsGentle() && Stars() >= Need : FGameData::Get().TowerOrder.Contains(Name)) return true;
	const TSet<FName>* Set = Open.Find(Kind);
	return Set && Set->Contains(Name);
}

void UProfile::Unlock(FName Kind, FName Name)
{
	if (Owns(Kind, Name)) return;
	TSet<FName>& Owned = Open.FindOrAdd(Kind);
	Owned.Add(Name);
	if (Kind == KCar) CompleteShoppingCart(Owned);
	Save(true);
}

void UProfile::UnlockFree(FName Kind, FName Name)
{
	if (Owns(Kind, Name)) return;
	if (Kind == KCar)
	{
		TArray<TSharedPtr<FJsonValue>> All;
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if (Raw->TryGetArrayField(TEXT("crossed"), List)) All = *List;
		All.Add(MakeShared<FJsonValueString>(FSpelled::Of(Name)));
		Raw->SetArrayField(TEXT("crossed"), All);
	}
	Unlock(Kind, Name);
}

void UProfile::WelcomeDriver(FName Driver)
{
	if (Owns(KDriver, Driver)) return;
	Open.FindOrAdd(KDriver).Add(Driver);
	if (InGame(KDriver, Driver)) Welcome.AddUnique(Driver);
	Save(true);
}

void UProfile::Met(FName Driver) { if (Welcome.Remove(Driver)) Save(); }

bool UProfile::HasWon(FName Map, FName Difficulty) const
{
	const TMap<FName, FRecord>* M = Records.Find(Map);
	if (M) for (const auto& D : *M) if (D.Value.bWon && (Difficulty.IsNone() || D.Key == Difficulty)) return true;
	return false;
}

namespace
{
	const FDataRow* UnlockOf(FName Kind, FName Name) { return FGameData::Get().Table("unlocks").Rows.FindByPredicate([&](const FDataRow& R) { return R.Name("Kind") == Kind && R.Name("Unlocks") == Name; }); }
}

int32 UProfile::StarsOn(FName Map) const
{
	const bool bHard = HasWon(Map, "Hard"), bMedium = bHard || HasWon(Map, "Medium"), bEasy = bMedium || HasWon(Map);
	return (bEasy ? 1 : 0) | (bMedium ? 2 : 0) | (bHard ? 4 : 0) | (BestExtra(Map) >= EndlessForStar ? 8 : 0);
}

int32 UProfile::Stars() const { int32 N = 0; for (const FDataRow& R : FGameData::Get().Table("maps").Rows) N += FMath::CountBits(StarsOn(FName(*R.Cells[0]))); return N; }
int32 UProfile::StarsForTower(FName Tower) { const FDataRow* R = UnlockOf(KTower, Tower); return R ? R->Int("Amount") : 0; }
int32 UProfile::MostStars() { return FGameData::Get().Table("maps").Rows.Num() * 4; }

int32 UProfile::MostTowerSpots() { return FMath::Clamp(SpotsAsked ? SpotsAsked : FMath::RoundToInt(FGameData::Get().Rule("TowerKinds")), 1, 12); }
int32 UProfile::StarsForSpot(int32 Spot) { const FDataRow* R = UnlockOf(KSpot, FName(*FString::FromInt(Spot))); return R ? R->Int("Amount") : 0; }

int32 UProfile::TowerSpots() const
{
	const int32 Most = MostTowerSpots();
	if (bAllSpots) return Most;
	const TSet<FName>* Mine = Open.Find(KSpot);
	const int32 Have = IsGentle() ? 0 : Stars(); // a new start gets its spots handed over like its towers
	int32 N = 0;
	for (int32 Spot = 1; Spot <= Most; ++Spot) N += StarsForSpot(Spot) <= Have || (Mine && Mine->Contains(FName(*FString::FromInt(Spot))));
	return FMath::Max(N, 1);
}

FName UProfile::MapBefore(FName Map) { const FDataRow* R = UnlockOf(KMap, Map); return R ? R->Name("OpensWith") : NAME_None; }

int32 UProfile::StarsForMap() { return FMath::Clamp(MapStars ? MapStars : FMath::RoundToInt(FGameData::Get().Rule("StarsForMap")), 1, 4); }
int32 UProfile::StarsToOpen(FName Map) const { return FMath::Max(StarsForMap() - (int32)FMath::CountBits(StarsOn(MapBefore(Map))), 0); }

static bool IsTowerReward(const FDataRow& R)
{
	return R.Name("Kind") == KSpot || (R.Name("Kind") == KTower && UProfile::InGame(KTower, R.Name("Unlocks")));
}

const FDataRow* UProfile::NextForStars() const
{
	const FDataRow* Next = nullptr;
	// For a new start it's the next one it doesn't have, which may be earned already and come after the next round.
	const bool bHanded = IsGentle();
	const auto Has = [this](const FDataRow& R) { const TSet<FName>* Mine = Open.Find(R.Name("Kind")); return Mine && Mine->Contains(R.Name("Unlocks")); };
	const int32 Have = bHanded ? 0 : Stars();
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows)
	{
		if (R.Name("Needs") != "Stars") continue;
		if (bHanded ? Has(R) || !IsTowerReward(R) : R.Int("Amount") <= Have) continue;
		if (!Next || R.Int("Amount") < Next->Int("Amount")) Next = &R;
	}
	return Next;
}

/** The maps that this win has just opened. Somebody who raced there earlier has them already. */
void UProfile::AddMaps(FPay& Pay, FName Map) const
{
	const TSet<FName>* Had = Open.Find(KMap);
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows)
		if (R.Name("Kind") == KMap && R.Name("OpensWith") == Map && (int32)FMath::CountBits(Pay.StarsBefore) < StarsForMap() && Owns(KMap, R.Name("Unlocks")) && !(Had && Had->Contains(R.Name("Unlocks")))) Pay.Opened.Add(FName(*R.Cells[0]));
}

void UProfile::Compare(FPay& Pay, FName Map, int32 Before) const
{
	Pay.Stars = StarsOn(Map);
	const int32 Now = Stars();
	AddMaps(Pay, Map);
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows) if (R.Name("Needs") == "Stars" && R.Int("Amount") > Before && R.Int("Amount") <= Now) Pay.Opened.Add(FName(*R.Cells[0]));
}

int32 UProfile::BestWave(FName Map, FName Difficulty) const { const auto* M = Records.Find(Map); const FRecord* R = M ? M->Find(Difficulty) : nullptr; return R ? R->Wave : 0; }
float UProfile::BestSeconds(FName Map, FName Difficulty) const { const auto* M = Records.Find(Map); const FRecord* R = M ? M->Find(Difficulty) : nullptr; return R ? R->Seconds : 0.f; }

// ---------------------------------------------------------------- earning

FRoundResult UProfile::Read(const ARoundGame& Round, FName Map)
{
	FRoundResult R;
	R.Map = Map; R.Difficulty = Round.DifficultyName();
	R.Waves = Round.WaveCount();
	R.bShort = Round.PlayedList() == FFirstHour::Waves();
	R.bWon = Round.GetPhase() == ERoundPhase::Won;
	const bool bAll = R.bWon || Round.GetPhase() == ERoundPhase::Ready;
	R.Cleared = FMath::Max(bAll ? Round.Wave() : Round.Wave() - 1, 0);
	// Which bosses come is written with the map.
	const FDataRow* Place = FGameData::Get().Table("maps").Find(Map);
	if (Place) for (const FWaveInfo& W : Round.AllWaves()) if (W.Number <= R.Cleared) for (const FWaveGroup& G : W.Groups) { R.bMidBoss |= G.Enemy == Place->Name("MidBoss"); R.bEndBoss |= G.Enemy == Place->Name("EndBoss"); }
	if (const AArsenal* Arms = Round.Arms()) R.bSpreadThin = Arms->Load.IsSpreadThin();
	R.Kills = Round.News.Kills; R.Flips = Round.News.TricksLanded; R.Seconds = Round.News.RoundSeconds;
	return R;
}

/** See "Points for a round" in data/README.md. */
int32 UProfile::PointsFor(const FRoundResult& R, bool bFirstWin)
{
	float Sum = PointsOf(TEXT("WaveCleared")) * FMath::Min(R.Cleared, R.Waves);
	if (R.Cleared > 0) Sum += PointsOf(TEXT("RoundPlayed"));
	if (R.bMidBoss) Sum += PointsOf(TEXT("MidBoss"));
	if (R.bEndBoss) Sum += PointsOf(TEXT("EndBoss"));
	if (R.bWon) Sum += PointsOf(TEXT("Win"));
	if (R.bWon && bFirstWin) Sum += PointsOf(TEXT("FirstWinOnMap"));
	return FMath::RoundToInt(Sum * Rate(R.Difficulty));
}

FPay UProfile::FinishRound(const FRoundResult& R, const ARoundGame* Source)
{
	const bool bOwed = OwesStart(); // before the switch counts: a tutorial that was started with it on still pays
	Adopt(); Settle();
	GivenNow = 0; bTipNow = bTipOwed = bFinishNow = bFinishOwed = false;
	if (R.bShort) return FinishShort(R, bOwed);
	FPay Pay;
	const int32 Had = Stars();
	Pay.StarsBefore = StarsOn(R.Map);
	FRecord& Best = Records.FindOrAdd(R.Map).FindOrAdd(R.Difficulty);
	Pay.Before = Bank;
	Pay.bFirstWin = R.bWon && !Best.bWon;
	if (R.Waves > Best.Of) { Best.Of = R.Waves; Best.Wave = 0; Best.Seconds = 0.f; }
	const bool bCounts = R.Waves == Best.Of;
	Pay.bBestWave = bCounts && R.Cleared > Best.Wave;
	Pay.bBestTime = bCounts && R.bWon && (Best.Seconds <= 0.f || R.Seconds < Best.Seconds);
	Pay.Points = PointsFor(R, Pay.bFirstWin);
	// Somebody who left the tutorial before it could pay, or never answered the question.
	if (bGentle && !bShortDone) Pay.Points += FFirstHour::StartPoints();
	Best.bWon |= R.bWon;
	{
		FPay New; New.StarsBefore = Pay.StarsBefore; AddMaps(New, R.Map);
		Pay.Points += New.Opened.Num() * FMath::RoundToInt(PointsOf(TEXT("NewMap")));
	}
	if (bCounts) Best.Wave = FMath::Max(Best.Wave, R.Cleared);
	if (Pay.bBestTime) Best.Seconds = R.Seconds;
	Bank += Pay.Points; Earned += Pay.Points;
	++Played; Wins += R.bWon; Kills += R.Kills; Flips += R.Flips; Seconds += R.Seconds;
	bShortDone |= bGentle;
	WeighTip(R);
	// F1 can ask for it on any save. That one isn't counted. It still has to be true.
	if (!R.bWon && R.bSpreadThin)
	{
		bFinishOwed = FFirstHour::FinishTip() && !bFinishSeen && Wins == 0;
		bFinishNow = bFinishOwed || FFirstHour::bFinishNext;
	}
	if (IsGentle()) HandOut(Pay, R.Map, FFirstHour::MostPerRound()); else Compare(Pay, R.Map, Had);
	if (Source && R.bWon) FRoundSave::KeepFinish(*Source, *this, Pay.Points);
	Save();
	return Pay;
}

/**
 * The tutorial brings the first points and the first new tower, won or lost. The map's records and stars never hear of it.
 * After that it can be played as often as somebody likes, for nothing. Then it isn't a round played either, because that would use up what the first whole rounds bring.
 */
FPay UProfile::FinishShort(const FRoundResult& R, bool bOwed)
{
	FPay Pay;
	Pay.StarsBefore = Pay.Stars = StarsOn(R.Map);
	Pay.Before = Bank;
	++ShortPlayed; Kills += R.Kills; Flips += R.Flips; Seconds += R.Seconds;
	if (bOwed)
	{
		Pay.Points = FFirstHour::StartPoints();
		Bank += Pay.Points; Earned += Pay.Points;
		++Played;
		bShortDone = true;
		if (IsGentle()) HandOut(Pay, R.Map, FFirstHour::MostPerRound());
	}
	else ++EndlessPaid; // so its saved round is known to be over
	Save();
	return Pay;
}

// ---------------------------------------------------------------- the gentler first hour

// An empty save counts from the moment the switch is on, also when F1 turned it on after the save was read: the menu asks before anything is played or picked.
bool UProfile::IsNewStart() const { return bGentle || (FFirstHour::On() && IsFresh()); }
bool UProfile::IsGentle() const { return FFirstHour::On() && (bGentle || IsFresh()); }

int32 UProfile::StartPoints() const { return OwesStart() ? FFirstHour::StartPoints() : 0; }

bool UProfile::OffersTutorial() const { return FFirstHour::bOfferNext || (IsGentle() && !bShortDone && !bOffered && !Stars()); }

void UProfile::AnswerOffer()
{
	FFirstHour::bOfferNext = false;
	Adopt();
	if (!bGentle || bOffered) return;
	bOffered = true;
	Save();
}

FPay UProfile::SkipTutorial()
{
	AnswerOffer();
	FPay Pay;
	Pay.Before = Bank;
	Pay.StarsBefore = Pay.Stars = StarsOn("Coast");
	if (!OwesStart()) return Pay;
	Pay.Points = FFirstHour::StartPoints();
	bShortDone = bSkipped = true;
	Bank += Pay.Points; Earned += Pay.Points;
	GivenNow = 0;
	if (IsGentle()) HandOut(Pay, "Coast", FFirstHour::MostPerRound());
	Save();
	return Pay;
}

FName UProfile::EarlyGift() const
{
	if (IsGentle() && GiftsUsed() < FFirstHour::GiftRounds())
		if (const FDataRow* Next = NextForStars()) return FName(*Next->Cells[0]);
	return NAME_None;
}

bool UProfile::IsFresh() const
{
	if (Played || Bank || Earned || Wins || Records.Num() || RacesWon.Num() || Album.Num() || Extras.Num() || Challenges.Num() || Welcome.Num()) return false;
	for (const auto& Kind : Open) if (Kind.Value.Num()) return false;
	for (const auto& Car : Garage) for (const auto& Part : Car.Value) if (Part.Value) return false;
	return true;
}

void UProfile::Adopt() { if (!bGentle && FFirstHour::On() && IsFresh()) bGentle = true; }

void UProfile::Settle() { if (bGentle && !FFirstHour::On()) { bGentle = false; GivenNow = 0; LostInRow = 0; TipsSeen = 0; } }

void UProfile::WeighTip(const FRoundResult& R)
{
	// F1 asked to see it. That one isn't counted, and no save hears of it.
	bTipNow = FFirstHour::bTipNext && !R.bWon && R.Difficulty != "Easy";
	if (bTipNow) FFirstHour::bTipNext = false;
	if (!IsGentle()) return;
	// Whole rounds lost in a row above Easy. A win or a round on Easy starts the count again, and after a first win the tip never comes.
	if (R.bWon || R.Difficulty == "Easy" || Wins > 0) { LostInRow = 0; return; }
	++LostInRow;
	const int32 After = FFirstHour::TipAfter();
	if (After <= 0 || LostInRow < After || TipsSeen >= FFirstHour::MostTips()) return;
	bTipNow = bTipOwed = true;
}

void UProfile::SawEasyTip()
{
	if (!bTipOwed) return;
	bTipOwed = false;
	++TipsSeen;
	LostInRow = 0;
	Save();
}

void UProfile::LearnedBuild(EBuildLesson Lesson)
{
	if (KnowsBuild(Lesson)) return;
	BuildLessons |= static_cast<int32>(Lesson);
	Save(true);
}

void UProfile::SawFinishTip()
{
	FFirstHour::bFinishNext = false;
	if (!bFinishOwed) return;
	bFinishOwed = false; bFinishSeen = true;
	Save();
}

void UProfile::HandOut(FPay& Pay, FName Map, int32 Most)
{
	Pay.Stars = StarsOn(Map);
	const FDataTableFile& Table = FGameData::Get().Table("unlocks");
	// A map is earned on the spot and never waits or counts against the round's cap.
	AddMaps(Pay, Map);
	// Everything stars open, in the order of its stars.
	TArray<const FDataRow*> Order;
	for (const FDataRow& R : Table.Rows) if (R.Name("Needs") == "Stars" && IsTowerReward(R)) Order.Add(&R);
	Order.StableSort([](const FDataRow& A, const FDataRow& B) { return A.Int("Amount") < B.Int("Amount"); });
	const int32 Have = Stars();
	const auto Give = [this, &Pay](const FDataRow& R) { Open.FindOrAdd(R.Name("Kind")).Add(R.Name("Unlocks")); Pay.Opened.Add(FName(*R.Cells[0])); ++GivenNow; };
	const auto Has = [this](const FDataRow& R) { const TSet<FName>* Mine = Open.Find(R.Name("Kind")); return Mine && Mine->Contains(R.Name("Unlocks")); };
	for (const FDataRow* R : Order) if (R->Int("Amount") <= Have && !Has(*R) && (Most < 0 || GivenNow < Most)) Give(*R);
	// The first rounds never end empty-handed: the next one in line comes early, also after a loss.
	if (Most >= 0 && !GivenNow && GiftsUsed() <= FFirstHour::GiftRounds()) for (const FDataRow* R : Order) if (!Has(*R)) { Give(*R); break; }
}

int32 UProfile::PointsForExtra(int32 Extra, FName Difficulty) { return FMath::RoundToInt((PointsOf(TEXT("EndlessWave")) * Extra + PointsOf(TEXT("EndlessEveryFive")) * (Extra / 5)) * Rate(Difficulty)); }

FPay UProfile::FinishEndless(FName Map, FName Difficulty, int32 Extra)
{
	Settle();
	FPay Pay;
	const int32 Had = Stars();
	Pay.StarsBefore = StarsOn(Map);
	Pay.Before = Bank;
	Pay.bBestWave = Extra > BestExtra(Map);
	Pay.Points = PointsForExtra(Extra, Difficulty);
	if (Pay.bBestWave) Extras.Add(Map, Extra);
	++EndlessPaid;
	Bank += Pay.Points; Earned += Pay.Points;
	// For a new start the extra waves share the round's few new things with the win before them.
	if (IsGentle()) HandOut(Pay, Map, FFirstHour::MostPerRound()); else Compare(Pay, Map, Had);
	Save();
	return Pay;
}

TSharedPtr<FJsonObject> UProfile::Club() const { return Child(Raw.ToSharedRef(), TEXT("raceClub")); }

/** With rules of its own it pays like any race, but is no first win. */
FPay UProfile::FinishRace(FName Race, bool bWon, int32 StyleHits, FName Record, float SecondsTaken, bool bPlain)
{
	FPay Pay;
	Pay.Before = Bank;
	Pay.bFirstWin = bPlain && bWon && !RacesWon.Contains(Race);
	Pay.Points = FMath::RoundToInt(PointsOf(TEXT("RaceFinish")) + PointsOf(TEXT("RaceStyleHit")) * FMath::Clamp((float)StyleHits, 0.f, PointsOf(TEXT("RaceMostStyleHits"))) + (bWon ? PointsOf(TEXT("RaceWin")) : 0.f) + (Pay.bFirstWin ? PointsOf(TEXT("RaceFirstWin")) : 0.f));
	Bank += Pay.Points; Earned += Pay.Points;
	if (bWon && bPlain) RacesWon.Add(Race);
	if (!Record.IsNone() && SecondsTaken > 0.f && SecondsTaken <= 86400.f) PendingTimes.Add(Record, SecondsTaken);
	Save();
	if (!bUnsaved)
	{
		RetryTimes();
		FCloudSaves::Get().Post(Raw.ToSharedRef()); // the letter reads the best time from its own file, and that one is only written now
	}
	return Pay;
}

int32 UProfile::GiveSticker(FName What)
{
	if (What.IsNone() || Album.Contains(What)) return 0;
	Album.Add(What);
	const int32 Points = FMath::RoundToInt(PointsOf(TEXT("NewSticker")));
	Bank += Points; Earned += Points;
	Save(true);
	return Points;
}

int32 UProfile::PayChests(int32 Seed, int32 Total)
{
	if (Seed != ChestRound) { ChestRound = Seed; ChestPaid = 0; }
	const int32 More = FMath::Max(Total - ChestPaid, 0);
	if (!More) return 0;
	ChestPaid = Total;
	Bank += More; Earned += More;
	Save(true);
	return More;
}

void UProfile::Choose(const FMenuPick& L, bool bRememberTowers)
{
	Adopt();
	Choice = L;
	Fix();
	if (bMapTowers && bRememberTowers && Choice.Map == L.Map && !L.Towers.IsEmpty())
	{
		const auto ByMap = Child(Raw.ToSharedRef(), TEXT("towersByMap"));
		// A temporary F1 limit must not erase the rest of a remembered lineup.
		auto Previous = ReadTowers(ByMap, *Choice.Map.ToString());
		FilterTowers(Previous);
		if (Previous != Choice.Towers) WriteProfileNames(ByMap, *Choice.Map.ToString(), Choice.Towers, false);
	}
	Save();
}

// ---------------------------------------------------------------- trying things out

void UProfile::KeepCopy() { FTrophies::Get().NextIsF1(); if (!bCopied) { bCopied = true; FSaveWriter::Get().Wait(); File->SetAside(TEXT("before-f1")); } }

int32 UProfile::InFile(const TCHAR* Field) const { const TSharedPtr<FJsonObject> O = Look(Raw, Field); return O ? O->Values.Num() : 0; }

void UProfile::SetPoints(int32 To) { Bank = FMath::Clamp(To, 0, 1000000); Save(); }

void UProfile::ForgetStickers() { Album.Reset(); Save(); }

void UProfile::UnlockEverything()
{
	for (const FDataRow& R : FGameData::Get().Table("drivers").Rows) Open.FindOrAdd(KDriver).Add(FName(*R.Cells[0]));
	for (const FDataRow& R : FGameData::Get().Table("cars").Rows) Open.FindOrAdd(KCar).Add(FName(*R.Cells[0]));
	for (const FName T : FGameData::Get().TowerOrder) Open.FindOrAdd(KTower).Add(T);
	for (const FDataRow& R : FGameData::Get().Table("maps").Rows) Open.FindOrAdd(KMap).Add(FName(*R.Cells[0]));
	for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows) if (R.Name("Kind") == KSpot) Open.FindOrAdd(KSpot).Add(R.Name("Unlocks"));
	Save();
}

void UProfile::WinMap(FName Map, FName Difficulty)
{
	Adopt(); Settle(); // an empty save that F1 switched on is a new start here too, as after a round
	Records.FindOrAdd(Map).FindOrAdd(Difficulty).bWon = true;
	if (IsGentle()) { FPay Pay; HandOut(Pay, Map, -1); } // from the F1 menu, so nothing waits
	Save();
}

void UProfile::ReturnCars()
{
	Open.FindOrAdd(KCar).Reset();
	Fix();
	Save();
}

void UProfile::SetStars(int32 Many)
{
	// One after the other, the way a player would get them.
	static const FName Order[3] = { "Easy", "Medium", "Hard" };
	Adopt(); Settle();
	Extras.Reset(); for (auto& M : Records) for (auto& D : M.Value) D.Value.bWon = false;
	for (const FDataRow& R : FGameData::Get().Table("maps").Rows)
	{
		const FName Map(*R.Cells[0]);
		for (int32 i = 0; i < 4 && Many > 0; ++i, --Many) if (i < 3) Records.FindOrAdd(Map).FindOrAdd(Order[i]).bWon = true; else Extras.Add(Map, EndlessForStar);
	}
	if (IsGentle()) { FPay Pay; HandOut(Pay, "Coast", -1); } // from the F1 menu, so nothing waits
	Fix(); Save();
}

void UProfile::LockDrivers()
{
	Open.FindOrAdd(KDriver).Reset(); Welcome.Reset(); Challenges.Reset();
	Fix();
	Save();
}

void UProfile::StartFresh()
{
	FSaveWriter::Get().Wait();
	File->SetAside(TEXT("before-fresh-start"));
	FRoundSave::Get().ClearWaiting();
	FRaceResume::Get().Clear();
	FTankHats::ForgetAll();
	FNewcomers::ForgetAll();
	const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
	FCloudSaves::Get().StartOver(*Raw, *New); // so the cloud doesn't bring everything right back
	Raw = New;
	ReadAll();
	Save();
}
