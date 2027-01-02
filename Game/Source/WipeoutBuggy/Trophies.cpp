#include "Trophies.h"
#include "Arsenal.h"
#include "Barefoot.h"
#include "BuggyPawn.h"
#include "Crossing.h"
#include "Dom/JsonObject.h"
#include "FirstHour.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "Misc/DateTime.h"
#include "Newcomers.h"
#include "Profile.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RoadTrip.h"
#include "RoundGame.h"
#include "SaveSteps.h"
#include "SaveWriter.h"
#include "TankHats.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

namespace
{
	TMap<FName, TFunction<void(FTrophyNumbers&)>>& Providers() { static TMap<FName, TFunction<void(FTrophyNumbers&)>> Map; return Map; }

	const TSharedPtr<FJsonObject> Part(const FJsonObject& Of, const TCHAR* Name)
	{
		const TSharedPtr<FJsonObject>* Is = nullptr;
		return Of.TryGetObjectField(Name, Is) ? *Is : nullptr;
	}
	/** Every number in an object, by name. Files can say anything. */
	void Each(const TSharedPtr<FJsonObject>& Of, TFunctionRef<void(FName, double)> Do)
	{
		if (!Of) return;
		for (const auto& One : Of->Values)
		{
			const FString Key(*FString(One.Key));
			double V = 0.;
			if (!Key.IsEmpty() && Key.Len() < NAME_SIZE && One.Value && One.Value->TryGetNumber(V) && FMath::IsFinite(V)) Do(FName(*Key), FMath::Clamp(V, 0., 1.e15));
		}
	}
	template <class T> TSharedRef<FJsonObject> Written(const TMap<FName, T>& Map)
	{
		const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		TArray<FName> Names;
		Map.GenerateKeyArray(Names);
		Names.Sort(FNameLexicalLess());
		for (const FName N : Names) O->SetNumberField(N.ToString(), double(Map.FindRef(N)));
		return O;
	}
	int32 ReadyRows(FName Table)
	{
		int32 N = 0;
		for (const FDataRow& R : FGameData::Get().Table(Table).Rows) N += !R.Columns->Contains("Ready") || R.Flag("Ready");
		return N;
	}

	/** What the main game has counted all along. */
	void FromProfile(const UProfile& Me, FTrophyNumbers& N)
	{
		const FGameData& D = FGameData::Get();
		N.Put("Rounds", Me.Rounds());
		N.Put("Kills", Me.AllKills());
		N.Put("Flips", Me.AllFlips());
		N.Put("Stars", Me.Stars(), UProfile::MostStars());
		int32 Hard = 0, Extra = 0;
		for (const FDataRow& R : D.Table("maps").Rows)
		{
			const FName Map(*R.Cells[0]);
			N.Put(FName(*(TEXT("Won_") + Map.ToString())), Me.HasWon(Map) ? 1. : 0.);
			Hard += Me.HasWon(Map, "Hard");
			Extra = FMath::Max(Extra, Me.BestExtra(Map));
		}
		N.Put("MapsWonHard", Hard, D.Table("maps").Rows.Num());
		N.Put("BestEndless", Extra);
		int32 Races = 0;
		const TArray<FRaceTrackRow>& Tracks = FRaceData::Get().Tracks;
		for (const FRaceTrackRow& T : Tracks) Races += Me.HasWonRace(T.Name);
		N.Put("RacesWon", Races, Tracks.Num());
		int32 Cups = 0, Gold = 0, StormGold = 0, Duels = 0, Medals = 0, Best = 0;
		for (const FRaceCupRow& C : FRaceCupRow::All()) { const int32 T = FRaceClub::Trophy(Me, C.Name); Cups += T > 0; Gold += T == 3; StormGold += FRaceClub::Trophy(Me, C.Name, "Storm") == 3; }
		for (const FRaceDuelRow& W : FRaceDuelRow::All()) Duels += FRaceClub::HasBeaten(Me, W.Rival);
		for (const FRaceTrackRow& T : Tracks) { const int32 M = FRaceClub::Medal(Me, T.Name); Medals += M > 0; Best += M == 3; }
		N.Put("RaceTrophies", Cups); N.Put("RaceGoldCups", Gold); N.Put("RaceStormCups", StormGold); N.Put("RaceWholeTank", FRaceClub::Trophy(Me, "WholeTank") == 3);
		N.Put("RaceDuels", Duels, FRaceDuelRow::All().Num()); N.Put("RaceMedals", Medals, Tracks.Num()); N.Put("RaceGoldMedals", Best);

		int32 Cars = 0, Shop = 0, ForSale = 0, Done = 0, Levels = 0, Carts = 0;
		for (const FDataRow& R : D.Table("cars").Rows)
		{
			const FName Car(*R.Cells[0]);
			if (!UProfile::InGame("Car", Car)) continue;
			const bool bOwned = Me.Owns("Car", Car), bFound = D.Table("secret_cars").Find(Car) != nullptr;
			Cars += bOwned;
			if (bFound) Carts += bOwned; else { ++ForSale; Shop += bOwned; }
			int32 Full = 0;
			for (const FName P : UProfile::Parts()) { const int32 L = Me.Level(Car, P); Levels += L; Full += L >= UProfile::MostLevels; }
			Done += Full == UProfile::Parts().Num();
		}
		N.Put("CarsOwned", Cars); N.Put("ShopCars", Shop, ForSale); N.Put("ShoppingCarts", Carts); N.Put("FinishedCars", Done); N.Put("GarageLevels", Levels);
		int32 Drivers = 0;
		for (const FDataRow& R : D.Table("drivers").Rows) Drivers += Me.Owns("Driver", FName(*R.Cells[0]));
		N.Put("DriversOwned", Drivers, D.Table("drivers").Rows.Num());

		int32 Supers = 0, Merged = 0;
		for (const FDataRow& R : D.Table("super_weapons").Rows) Supers += Me.HasSticker(FName(*R.Cells[0]));
		for (const FDataRow& R : D.Table("merged_towers").Rows) Merged += Me.HasSticker(FName(*R.Cells[0]));
		N.Put("SuperWeapons", Supers, ReadyRows("super_weapons"));
		N.Put("MergedTowers", Merged, ReadyRows("merged_towers"));
		int32 Hats = 0;
		for (const FHatInfo& H : FTankHats::All()) Hats += H.bReady;
		N.Put("Hats", FTankHats::Owned(), Hats);
		// The plain surfer needs no introduction, and the small ones only ever jump off somebody, so nobody notes those.
		int32 Met = 0, Kinds = 0;
		for (const FDataRow& R : D.Table("enemy_tips").Rows) if (const FName E(*R.Cells[0]); E != "Surfer" && E != "SmallSurfer") { ++Kinds; Met += FNewcomers::Met(E); }
		N.Put("EnemiesMet", Met, Kinds);
	}
}

// ---------------------------------------------------------------- the lists

const TArray<FTrophy>& FTrophies::All()
{
	// Again after the tables were read again.
	static TArray<FTrophy> List;
	static const FDataRow* Of = nullptr;
	static int32 Rows = -1;
	const FDataTableFile& Table = FGameData::Get().Table("trophies");
	if (Of == Table.Rows.GetData() && Rows == Table.Rows.Num()) return List;
	Of = Table.Rows.GetData(); Rows = Table.Rows.Num();
	List.Reset();
	for (const FDataRow& R : Table.Rows)
	{
		FTrophy T;
		T.Name = FName(*R.Cells[0]); T.Mode = R.Name("Mode"); T.Group = R.Name("Group"); T.Stat = R.Name("Stat");
		T.bAll = R.Text("Amount") == TEXT("All"); T.Amount = T.bAll ? 0. : FMath::Max(double(R.Num("Amount")), 1.);
		T.bHidden = R.Flag("Hidden"); T.Points = R.Int("Points");
		T.Title = R.Text("DisplayName"); T.What = R.Text("What"); T.Icon = R.Text("Icon");
		List.Add(MoveTemp(T));
	}
	return List;
}

const FTrophy* FTrophies::Find(FName Name) { return All().FindByPredicate([Name](const FTrophy& T) { return T.Name == Name; }); }

const TArray<FBoard>& FTrophies::Boards()
{
	static TArray<FBoard> List;
	static int32 Rows = -1;
	const FDataTableFile& Table = FGameData::Get().Table("boards");
	if (Rows == Table.Rows.Num()) return List;
	Rows = Table.Rows.Num();
	List.Reset();
	for (const FDataRow& R : Table.Rows)
	{
		FBoard B;
		B.Name = FName(*R.Cells[0]); B.Kind = R.Name("Kind"); B.Of = R.Name("Of"); B.Title = R.Text("DisplayName"); B.bTime = B.Kind == "Time";
		List.Add(MoveTemp(B));
	}
	return List;
}

const FBoard* FTrophies::Board(FName Name) { return Boards().FindByPredicate([Name](const FBoard& B) { return B.Name == Name; }); }

FString FBoard::Say(int32 Score) const
{
	if (!bTime) return Score == 1 ? FString(TEXT("1 wave")) : FString::Printf(TEXT("%d waves"), Score);
	return FString::Printf(TEXT("%d:%02d.%03d"), Score / 60000, Score / 1000 % 60, Score % 1000);
}

// ---------------------------------------------------------------- the file

FTrophies& FTrophies::Get() { static FTrophies One; return One; }

FTrophies::FTrophies()
{
	FSafeFile::EFound Found_ = FSafeFile::EFound::Nothing;
	FSaveWriter::Get().Wait();
	const TSharedRef<FJsonObject> O = File.Load(Found_);
	bFirst = Found_ == FSafeFile::EFound::Nothing || Found_ == FSafeFile::EFound::Lost;
	Read(*O);
}

void FTrophies::Read(const FJsonObject& O)
{
	Earned.Reset(); Counts.Reset(); Bests.Reset(); Given.Reset(); Scores.Reset(); Sent.Reset(); Owner.Reset(); Era = 0;
	Each(Part(O, TEXT("earned")), [this](FName N, double V) { Earned.Add(N, int64(V)); });
	if (const TSharedPtr<FJsonObject> All_ = Part(O, TEXT("counts")))
		for (const auto& One : All_->Values)
		{
			const FString Device(*FString(One.Key));
			if (!Device.IsEmpty() && Device.Len() < 64) Each(Part(*All_, *Device), [this, &Device](FName N, double V) { Counts.FindOrAdd(Device).Add(N, V); });
		}
	Each(Part(O, TEXT("bests")), [this](FName N, double V) { Bests.Add(N, V); });
	Each(Part(O, TEXT("given")), [this](FName N, double V) { Given.Add(N, V); });
	Each(Part(O, TEXT("scores")), [this](FName N, double V) { if (V >= 1. && V <= MAX_int32) Scores.Add(N, int32(V)); });
	Each(Part(O, TEXT("sent")), [this](FName N, double V) { if (V >= 1. && V <= MAX_int32) Sent.Add(N, int32(V)); });
	O.TryGetStringField(TEXT("owner"), Owner);
	double E = 0.;
	if (O.TryGetNumberField(TEXT("era"), E) && FMath::IsFinite(E)) Era = int32(FMath::Clamp(E, 0., 1000000.));
}

TSharedRef<FJsonObject> FTrophies::ToJson() const
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("version"), FSaveSteps::Now(TEXT("Trophies")));
	O->SetObjectField(TEXT("earned"), Written(Earned));
	const TSharedRef<FJsonObject> All_ = MakeShared<FJsonObject>();
	for (const auto& Device : Counts) All_->SetObjectField(Device.Key, Written(Device.Value));
	O->SetObjectField(TEXT("counts"), All_);
	O->SetObjectField(TEXT("bests"), Written(Bests));
	if (Given.Num()) O->SetObjectField(TEXT("given"), Written(Given));
	O->SetObjectField(TEXT("scores"), Written(Scores));
	O->SetObjectField(TEXT("sent"), Written(Sent));
	if (!Owner.IsEmpty()) O->SetStringField(TEXT("owner"), Owner);
	if (Era) O->SetNumberField(TEXT("era"), Era);
	return O;
}

void FTrophies::Keep(bool bBeside)
{
	Hear();
	if (!bDirty) return;
	bDirty = false;
	FSaveWriter::Get().Give(File, FSafeFile::MakeText(ToJson()));
	if (!bBeside) { FSaveWriter::Get().Wait(); Hear(); }
}

void FTrophies::Hear()
{
	FSaveWriter::FDone Done;
	if (FSaveWriter::Get().Take(File, Done) && !Done.bGood) bDirty = true; // the desk tries again in a while
}

void FTrophies::CallMe(const FString& Device)
{
	if (Device.IsEmpty() || Device == Me) return;
	// What was counted before this computer had a name is its own.
	if (const TMap<FName, double>* Was = Counts.Find(Me); Was && Me == TEXT("here"))
	{
		const TMap<FName, double> Copy = *Was;
		for (const auto& One : Copy) Counts.FindOrAdd(Device).FindOrAdd(One.Key) += One.Value;
		Counts.Remove(Me);
		bDirty = true;
	}
	Me = Device;
}

bool FTrophies::BelongsTo(const FString& Player)
{
	if (Player.IsEmpty()) return false;
	if (Owner.IsEmpty()) { Owner = Player; bDirty = true; }
	return Owner == Player;
}

void FTrophies::TakeIn(const FJsonObject& Theirs)
{
	double E = 0.;
	Theirs.TryGetNumberField(TEXT("era"), E);
	if (!FMath::IsFinite(E) || E < Era) return;
	if (E > Era)
	{
		// F1 on another computer has forgotten all of them. Only for testing, so nobody is asked.
		Earned.Reset(); Counts.Reset(); Bests.Reset(); Scores.Reset(); Sent.Reset(); News.Reset(); Found = 0;
		// As in ForgetAll(): what this profile has now doesn't bring them right back. At the start it isn't read yet.
		Given = Numbers.Has; bGiveAll = !bAsked;
		Era = int32(FMath::Min(E, 1000000.)); bDirty = true;
	}
	const auto More = [this](auto& Into, FName N, auto V) { auto& Is = Into.FindOrAdd(N); if (V > Is) { Is = V; bDirty = true; } };
	Each(Part(Theirs, TEXT("earned")), [&](FName N, double V)
	{
		// The earlier day is when it happened.
		int64& Is = Earned.FindOrAdd(N);
		if (!Is || (V > 0. && int64(V) < Is)) { Is = FMath::Max<int64>(int64(V), 1); bDirty = true; }
	});
	if (const TSharedPtr<FJsonObject> All_ = Part(Theirs, TEXT("counts")))
		for (const auto& One : All_->Values)
		{
			const FString Device(*FString(One.Key));
			if (Device.IsEmpty() || Device.Len() >= 64 || Device == TEXT("here")) continue;
			Each(Part(*All_, *Device), [&](FName N, double V) { More(Counts.FindOrAdd(Device), N, V); });
		}
	Each(Part(Theirs, TEXT("bests")), [&](FName N, double V) { More(Bests, N, V); });
	// Two computers can have left footprints in different places.
	if (const int32 Feet = BestsLike(TEXT("Foot_"))) More(Bests, "Footprints", double(Feet));
	const auto Better = [&](TMap<FName, int32>& Into, FName N, double V)
	{
		const FBoard* B = Board(N);
		if (!B || V < 1. || V > MAX_int32) return;
		int32& Is = Into.FindOrAdd(N);
		if (!Is || B->IsBetter(int32(V), Is)) { Is = int32(V); bDirty = true; }
	};
	Each(Part(Theirs, TEXT("scores")), [&](FName N, double V) { Better(Scores, N, V); });
	++Changes;
}

// ---------------------------------------------------------------- counting

void FTrophies::Provide(FName Mode, TFunction<void(FTrophyNumbers&)> Ask_) { Providers().Add(Mode, MoveTemp(Ask_)); }

void FTrophies::Add(FName Stat, double More)
{
	if (bSpoiled || !(More > 0.)) return;
	Counts.FindOrAdd(Me).FindOrAdd(Stat) += More;
	bDirty = true;
}

void FTrophies::Best(FName Stat, double Value)
{
	if (bSpoiled || !(Value > Bests.FindRef(Stat))) return;
	Bests.Add(Stat, Value);
	bDirty = true;
}

double FTrophies::Counted(FName Stat) const
{
	double Sum = 0.;
	for (const auto& Device : Counts) Sum += Device.Value.FindRef(Stat);
	return Sum;
}

int32 FTrophies::BestsLike(const FString& Begin) const
{
	int32 N = 0;
	for (const auto& B : Bests) N += B.Value > 0. && B.Key.ToString().StartsWith(Begin);
	return N;
}

void FTrophies::ForgetBests(const FString& Begin)
{
	TArray<FName> Names;
	Bests.GenerateKeyArray(Names);
	for (const FName N : Names) if (N.ToString().StartsWith(Begin)) { Bests.Remove(N); bDirty = true; }
}

void FTrophies::Ask()
{
	FTrophyNumbers New = Numbers;
	for (const auto& P : Providers()) P.Value(New);
	Numbers = MoveTemp(New);
}

void FTrophies::ProfileSaved(const UProfile& Who)
{
	Crossing::Hear(Who);
	FTrophyNumbers New;
	FromProfile(Who, New);
	if (bGiveAll) { Given = New.Has; bGiveAll = false; bDirty = true; }
	// What F1 has given since the last time doesn't count, and what it has taken away again isn't held against anybody.
	if (bAsked && !bF1Counts)
		for (const auto& One : New.Has)
		{
			const double Was = Numbers.Has.FindRef(One.Key), By = One.Value - Was;
			double* Is = Given.Find(One.Key);
			if (By > 0. && (bNextIsF1 || bSpoiled)) { Given.FindOrAdd(One.Key) += By; bDirty = true; }
			else if (By < 0. && Is) { *Is = FMath::Max(*Is + By, 0.); if (*Is <= 0.) Given.Remove(One.Key); bDirty = true; }
		}
	bNextIsF1 = false;
	for (const auto& One : New.Has) Numbers.Has.Add(One.Key, One.Value);
	for (const auto& One : New.Totals) Numbers.Totals.Add(One.Key, One.Value);
	if (!bAsked && bFirst)
		for (const FBoard& B : Boards())
		{
			// Records from before there were leaderboards. A race time was never kept with other numbers than the usual ones.
			const int32 Old = B.bTime ? FMath::RoundToInt32(Who.RaceTime(FRaceFeel::BoardRecord(B.Of)) * 1000.f) : Who.BestExtra(B.Of);
			const int32 Is = Scores.FindRef(B.Name); // another computer may have brought a better one already
			if (Old > 0 && (!Is || B.IsBetter(Old, Is))) { Scores.Add(B.Name, Old); bDirty = true; }
		}
	bAsked = true;
	Look();
}

double FTrophies::Need(const FTrophy& T) const { return T.bAll ? Numbers.Totals.FindRef(T.Stat) : T.Amount; }

double FTrophies::Now(const FTrophy& T) const
{
	const double Most = Need(T);
	if (Has(T.Name)) return Most;
	double V = FMath::Max(Numbers.Has.FindRef(T.Stat) - (bF1Counts ? 0. : Given.FindRef(T.Stat)), FMath::Max(Counted(T.Stat), Bests.FindRef(T.Stat)));
	return FMath::Clamp(V, 0., Most);
}

FString FTrophies::Progress(const FTrophy& T) const
{
	const double Most = Need(T);
	if (Most <= 1. || (T.bHidden && !Has(T.Name))) return FString();
	const auto Say = [](double V)
	{
		// 1,234,567, and rounded down: nobody should read "100 of 100" and have nothing.
		FString S = FString::Printf(TEXT("%lld"), static_cast<long long>(FMath::FloorToDouble(V)));
		for (int32 i = S.Len() - 3; i > 0; i -= 3) S.InsertAt(i, TEXT(','));
		return S;
	};
	if (T.Stat.ToString().EndsWith(TEXT("Seconds")) && Most >= 600.) return Say(FMath::Min(Now(T), Most) / 60.) + TEXT(" of ") + Say(Most / 60.) + TEXT(" min");
	return Say(Now(T)) + TEXT(" of ") + Say(Most);
}

int32 FTrophies::HowMany() const { int32 N = 0; for (const FTrophy& T : All()) N += Has(T.Name); return N; }

void FTrophies::Earn(const FTrophy& T, bool bSay)
{
	if (Has(T.Name)) return;
	Earned.Add(T.Name, FMath::Max<int64>(FDateTime::UtcNow().ToUnixTimestamp(), 1));
	bDirty = true; ++Changes;
	if (bSay) News.Add(T.Name);
	UE_LOG(LogTemp, Display, TEXT("Achievement: %s"), *T.Name.ToString());
}

void FTrophies::Look()
{
	Ask();
	TArray<const FTrophy*> New;
	for (const FTrophy& T : All()) if (!Has(T.Name)) if (const double Most = Need(T); Most > 0. && Now(T) >= Most) New.Add(&T);
	if (New.IsEmpty() && !bFirst) return;
	// The first time with a save that has been played: one sign for all of them, and not one after the other for minutes.
	const bool bMany = bFirst && New.Num() > 1;
	for (const FTrophy* T : New) Earn(*T, !bMany);
	if (bMany) Found += New.Num();
	if (bAsked) bFirst = false;
	if (New.Num()) Keep();
}

void FTrophies::Take(FName Name)
{
	// Earned on another computer, or before this one lost its file. Nothing to celebrate twice.
	if (const FTrophy* T = Find(Name)) Earn(*T, false);
}

void FTrophies::Give(FName Name) { if (const FTrophy* T = Find(Name)) { Earned.Remove(Name); Earn(*T, true); } }
void FTrophies::TakeBack(FName Name) { if (Earned.Remove(Name)) { bDirty = true; ++Changes; } }

void FTrophies::ForgetAll()
{
	FSaveWriter::Get().Wait();
	File.SetAside(TEXT("before-f1"));
	Earned.Reset(); Counts.Reset(); Bests.Reset(); Scores.Reset(); Sent.Reset(); News.Reset();
	// Start from here: what the profile has now would bring most of them right back.
	Given = Numbers.Has;
	++Era; ++Changes; Found = 0;
	bDirty = true;
	Keep(false);
}

// ---------------------------------------------------------------- leaderboards

void FTrophies::Score(FName Name, int32 Value)
{
	const FBoard* B = Board(Name);
	if (bSpoiled || !B || Value <= 0) return;
	const int32 Was = BestScore(Name);
	if (Was && !B->IsBetter(Value, Was)) return;
	Scores.Add(Name, Value);
	bDirty = true; ++Changes;
}

const FBoard* FTrophies::ToSend() const
{
	for (const FBoard& B : Boards())
		if (const int32 Is = BestScore(B.Name); Is && (!Sent.FindRef(B.Name) || B.IsBetter(Is, Sent.FindRef(B.Name)))) return &B;
	return nullptr;
}

void FTrophies::WasSent(FName Name, int32 Value) { Sent.Add(Name, Value); bDirty = true; }

// ---------------------------------------------------------------- watching a round

namespace
{
	/** Deep enough for a dip and not a puddle, in cm. The professor's number. */
	constexpr float Deep = 40.f;
	bool OtherRules(const UObject& Anything)
	{
		const UGameInstance* G = Anything.GetWorld() ? Anything.GetWorld()->GetGameInstance() : nullptr;
		const UTunePanel* F1 = G ? G->GetSubsystem<UTunePanel>() : nullptr;
		if (F1) for (const FTuneDifference& D : F1->Differences()) if (D.bRules) return true;
		return false;
	}
}

void FTrophyWatch::Watch(ARoundGame& Round, float Dt, bool bCovered)
{
	FTrophies& All = FTrophies::Get();
	const ABuggyPawn* Car = Round.Car();
	// Without a round of the player's own nothing is spoiled: buying something in the garage counts.
	if (bCovered || !Round.HasSetup() || Round.bQuiet || !Car || Round.FromMoment()) { All.Spoil(false); return; }
	const FRoundNews& N = Round.News;
	int32 Standing = 0;
	for (const ATowerActor* T : Round.AllTowers()) Standing += T != nullptr;
	if (Serial != Round.Serial)
	{
		*this = FTrophyWatch();
		Serial = Round.Serial; Touched = UTunePanel::RulesTouched;
		bCheated = OtherRules(Round);
		// A round that goes on from its file has done some of this already.
		Up = Built = Standing; Hits = N.ItemHits; Dips = Car->Dips; Wave = Round.Wave(); bBoss = N.bOnBoss; Extra = Round.ExtraCleared();
		bOver = Round.IsOver();
	}
	if (Touched != UTunePanel::RulesTouched) { Touched = UTunePanel::RulesTouched; bCheated = true; }
	All.Spoil(bCheated);

	bool bNews = false;
	const auto Add = [&](FName Stat, double More = 1.) { All.Add(Stat, More); bNews = true; };
	const bool bReal = Round.PlayedList() != FFirstHour::Waves() && Round.WaveCount() >= 10; // not the tutorial, and not the short list for trying things out

	if (Standing > Up) { Add("TowersBuilt", Standing - Up); Built += Standing - Up; }
	Up = Standing;
	if (N.bOnBoss && !bBoss) Add("BossLandings");
	bBoss = N.bOnBoss;
	if (N.ItemHits > Hits) All.Add("ItemHits", N.ItemHits - Hits);
	Hits = N.ItemHits;

	// A wave that is over, and whether anybody did anything in it.
	const bool bFight = Round.GetPhase() == ERoundPhase::Fighting;
	if (bFight && (!bFighting || Wave != Round.Wave())) { if (bFighting) Add("WavesCleared"); bIdle = true; Wave = Round.Wave(); IdleUp = Standing; IdlePaid = N.Paid; IdleFree = N.Free; }
	if (bFight && (Car->IsTouched() || Standing > IdleUp || N.Paid != IdlePaid || N.Free != IdleFree)) bIdle = false;
	if (bFighting && !bFight && Round.GetPhase() != ERoundPhase::Lost)
	{
		Add("WavesCleared");
		if (bIdle && Round.Wave() == Wave) Add("IdleWaves");
	}
	bFighting = bFight;
	if (const int32 Now = Round.ExtraCleared(); Now > Extra)
	{
		Extra = Now;
		All.Best("BestEndless", Now);
		All.Score(FName(*(TEXT("Endless_") + Round.MapName().ToString())), Now);
		bNews = true;
	}

	const auto Bests = [&]
	{
		All.Best("FlipsInRound", N.TricksLanded); All.Best("RamsInRound", N.Rammed); All.Best("BiggestCrowd", N.Peak);
		if (N.Landings) All.Best("LongestAir", N.LastAir);
		if (const AArsenal* Arms = Round.Arms())
		{
			int32 Tricks = 0;
			for (const FCarried& W : Arms->Load.Weapons) Tricks += W.bEvolved && !W.bForced && Arms->Load.IsEvolved(W.Name);
			All.Best("EvolvedAtOnce", Tricks);
		}
	};

	if (Round.IsOver())
	{
		if (!bOver)
		{
			bOver = true;
			Bests();
			if (bReal && Round.GetPhase() == ERoundPhase::Won)
			{
				if (N.TankLost <= 0.f) Add("CleanWins");
				if (Built <= 3) Add("SmallWins");
				int32 Bought = 0;
				for (const auto& L : Round.GetSetup().Levels) Bought += L.Value;
				if (!Bought && Round.DifficultyName() != "Easy" && !Round.IsA<ARoadTrip>()) Barefoot::Win("Wipeout", Round.MapName());
			}
			else if (bReal)
			{
				if (!Round.IsEndless()) Add("RoundsLost"); // endless waves come after a win, and always end like this
				if (Round.Wave() <= 1) Add("FirstWaveLosses");
				if (Round.Wave() == Round.WaveCount()) Add("LastWaveLosses");
			}
			All.Look(); All.Keep();
		}
		return;
	}
	bOver = false;
	if (Dt <= 0.f) return;

	const FBuggyState& S = Car->GetState();
	if (S.bDrifting) Drift += Dt;
	if (S.GroundedWheels) Metres += FMath::Abs(S.ForwardSpeed) / 100. * Dt;
	const bool bIn = S.WaterDepth > Deep || Car->Dips != Dips;
	Dips = Car->Dips;
	Dry = bIn || S.GroundedWheels < 2 ? 0.f : Dry + Dt;
	if (Dry >= 1.5f) bWet = false;
	if (bIn && !bWet) { bWet = true; Add("SeaDives"); }

	// The rest can wait a moment. Looking at everything takes longer than adding something up.
	Slow += Dt; Unsaved += Dt;
	if (Slow < 1.f && !bNews) return;
	Slow = 0.f;
	Bests();
	All.Add("DriftSeconds", Drift); All.Add("Kilometres", Metres / 1000.);
	Drift = Metres = 0.;
	All.Look();
	if (!bFight || Unsaved > 90.f) { Unsaved = 0.f; All.Keep(); }
}

void FTrophyWatch::RaceEnds(const ARaceDirector& Race, bool bOtherNumbers) { FTrophies::Get().Spoil(bOtherNumbers || !FRaceFeel::Counts() || OtherRules(Race)); }

void FTrophyWatch::RaceEnded(FName Track, FName Car, bool bWon, bool bLast, int32 StyleHits, float Seconds, bool bNewBest)
{
	FTrophies& All = FTrophies::Get();
	All.Best("StyleInRace", StyleHits);
	if (bLast) All.Add("LastPlaces", 1.);
	if (bWon && Car == "ShoppingCart") All.Add("CartRaces", 1.);
	// The same rule as for the record on the sign, and only on the road everybody else drives.
	if (bNewBest && FRaceFeel::RecordNow(Track) == FRaceFeel::BoardRecord(Track)) All.Score(FName(*(TEXT("Race_") + Track.ToString())), FMath::RoundToInt32(Seconds * 1000.f));
	All.Look();
	All.Keep();
	All.Spoil(false);
}
