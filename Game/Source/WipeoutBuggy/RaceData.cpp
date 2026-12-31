#include "RaceData.h"
#include "BuggyTuning.h"
#include "RaceFeel.h"
#include "GameData.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/Csv/CsvParser.h"

namespace
{
	/** Calls Row with a lookup by column name for every line of data/<File>.csv. */
	void Read(const TCHAR* File, TFunctionRef<void(TFunctionRef<FString(const TCHAR*)>)> Row)
	{
		FString Text; const FString Path = FGameData::Folder() / File + TEXT(".csv");
		if (!FFileHelper::LoadFileToString(Text, *Path)) { UE_LOG(LogTemp, Error, TEXT("Race: cannot read %s"), *Path); return; }
		const FCsvParser Csv(Text);
		const FCsvParser::FRows& Rows = Csv.GetRows();
		if (Rows.IsEmpty()) return;
		TMap<FString, int32> Head;
		for (int32 i = 0; i < Rows[0].Num(); ++i) Head.Add(Rows[0][i], i);
		for (int32 r = 1; r < Rows.Num(); ++r)
		{
			if (Rows[r].IsEmpty() || !*Rows[r][0]) continue;
			Row([&](const TCHAR* Name) -> FString
			{
				const int32* i = Head.Find(Name);
				if (!i) UE_LOG(LogTemp, Error, TEXT("Race: %s has no column %s"), File, Name);
				return i && Rows[r].IsValidIndex(*i) ? FString(Rows[r][*i]) : FString();
			});
		}
	}
	using FGet = TFunctionRef<FString(const TCHAR*)>;
	float N(FGet G, const TCHAR* C) { return FCString::Atof(*G(C)); }
}

FRaceData& FRaceData::Get()
{
	static FRaceData Data;
	if (Data.Types.IsEmpty()) Data.Load();
	return Data;
}

float FRaceData::Rule(FName Name) const
{
	if (const float* Mine = Tried.Find(Name)) return *Mine;
	return PlainRule(Name);
}

float FRaceData::PlainRule(FName Name) const
{
	const float* V = Rules.Find(Name);
	if (!V) UE_LOG(LogTemp, Error, TEXT("Race: no rule %s"), *Name.ToString());
	return V ? *V : 0.f;
}

float FRaceData::HelpOf(FName Course, bool bLong, FName Car) const
{
	const float* Mine = Tried.Find(HelpKey(Course, bLong));
	const float Help = Mine ? *Mine : PlainHelp(Course, bLong);
	if (Car == "BumperCar") return Help * Rule("BumperUpgradeHelp");
	if (Car == "Dragster") return Help * Rule("DragsterUpgradeHelp");
	return Help;
}

void FRaceData::Steady(UBuggyTuning& T, FName Car) const
{
	T.SideGrip *= FMath::Clamp(GripOf(Car), 0.3f, 3.f);
	T.LandingGrip = FMath::Clamp(LandingOf(Car), 0.f, 5.f);
	T.LandingGripSeconds = FMath::Max(Rule("LandingSeconds"), 0.1f);
	T.LandingMinAir = Rule("LandingMinAir");
	// Mostly how fast the nose comes round. A car that's late for every bend is off its line before the next crest throws it.
	const float More = FMath::Clamp(SteeringOf(Car), 0.3f, 4.f) - 1.f;
	T.TurnIn *= 1.f + More;
	T.SteerResponse *= 1.f + More * Rule("SteeringResponse");
	T.SteerAngleFast *= 1.f + More * Rule("SteeringFast");
}

float FRaceData::PlainOf(FName Key, FName Car, FName Column, float Or) const
{
	if (const float* Set = Rules.Find(Key)) return *Set;
	const FDataRow* R = FGameData::Get().Table("cars").Find(Car);
	return R && R->Columns->Contains(Column) ? R->Num(Column) : Or;
}

float FRaceData::PlainCar(FName Car) const { const float Is = PlainOf(CarKey(Car), Car, "RacePace", 1.f); return Is > 0.f ? Is : 1.f; }

const FRaceTrackRow& FRaceData::Track(FName Name) const
{
	static const FRaceTrackRow Unknown;
	const FRaceTrackRow* T = Tracks.FindByPredicate([Name](const FRaceTrackRow& X) { return X.Name == Name; });
	if (!T) UE_LOG(LogTemp, Error, TEXT("Race: no track %s in race_tracks.csv"), *Name.ToString());
	return T ? *T : Unknown;
}

void FRaceData::Load()
{
	Types.Reset(); Rivals.Reset(); Points.Reset(); Rules.Reset(); Tracks.Reset();
	Read(TEXT("race_types"), [this](FGet G)
	{
		FRaceType T;
		T.Name = *G(TEXT("Name")); T.Title = G(TEXT("DisplayName"));
		T.Mass = N(G, TEXT("Mass")); T.TopSpeed = N(G, TEXT("TopSpeed")); T.Accel = N(G, TEXT("Accel")); T.BoostSpeed = N(G, TEXT("BoostSpeed"));
		T.BoostSeconds = N(G, TEXT("BoostSeconds")); T.BoostPerSecond = N(G, TEXT("BoostPerSecond")); T.SideGrip = N(G, TEXT("SideGrip"));
		T.Toughness = N(G, TEXT("Toughness")); T.RamPower = N(G, TEXT("RamPower")); T.RamDamage = N(G, TEXT("RamDamage"));
		Types.Add(T.Name, T);
	});
	Read(TEXT("race_rivals"), [this](FGet G)
	{
		FRaceRivalRow R;
		R.Name = *G(TEXT("Name")); R.Title = G(TEXT("DisplayName")); R.Type = *G(TEXT("Type"));
		R.Number = N(G, TEXT("Number")); R.Grid = N(G, TEXT("Grid")); R.Pace = N(G, TEXT("Pace")); R.Fight = N(G, TEXT("Fight")); R.Brave = N(G, TEXT("Brave"));
		R.Slips = N(G, TEXT("SlipsPerMinute")); R.ItemWait = N(G, TEXT("ItemWait")); R.Lane = N(G, TEXT("Lane")); R.Tricks = N(G, TEXT("Tricks"));
		R.Ram = N(G, TEXT("Ram")); R.Squeeze = N(G, TEXT("Squeeze")); R.Block = N(G, TEXT("Block")); R.Brake = N(G, TEXT("Brake"));
		Rivals.Add(R);
	});
	static const TCHAR* Order[] = { TEXT(""), TEXT("Balloon"), TEXT("Banana"), TEXT("Wave"), TEXT("Gull") };
	Read(TEXT("race_items"), [this](FGet G)
	{
		for (int32 i = 1; i < 5; ++i) if (G(TEXT("Name")) == Order[i])
		{
			FRaceItemRow& R = Items[i];
			R.Title = G(TEXT("DisplayName")); R.Damage = N(G, TEXT("Damage")); R.SpinSeconds = N(G, TEXT("SpinSeconds")); R.Reach = N(G, TEXT("Reach"));
			R.Speed = N(G, TEXT("Speed")); R.Radius = N(G, TEXT("Radius")); R.Seconds = N(G, TEXT("Seconds"));
			R.Front = N(G, TEXT("FrontWeight")); R.Middle = N(G, TEXT("MiddleWeight")); R.Back = N(G, TEXT("BackWeight"));
		}
	});
	Read(TEXT("race_points"), [this](FGet G) { Points.Add(*G(TEXT("Name")), { G(TEXT("DisplayName")), G(TEXT("Call")), (int32)N(G, TEXT("StyleHits")) }); });
	Read(TEXT("race_rules"), [this](FGet G) { Rules.Add(*G(TEXT("Name")), N(G, TEXT("Value"))); });
	Read(TEXT("race_tracks"), [this](FGet G)
	{
		FRaceTrackRow& T = Tracks.AddDefaulted_GetRef();
		T.Name = *G(TEXT("Name")); T.Title = G(TEXT("DisplayName")); T.OpensMap = *G(TEXT("OpensMap")); T.Won = G(TEXT("WonText")); T.Lost = G(TEXT("LostText")); T.RivalPace = N(G, TEXT("RivalPace")); T.RivalPaceLong = N(G, TEXT("RivalPaceLong")); T.UpgradeHelp = N(G, TEXT("UpgradeHelp")); T.UpgradeHelpLong = N(G, TEXT("UpgradeHelpLong"));
		T.RivalWait = N(G, TEXT("RivalWait")); if (T.RivalWait <= 0.f) T.RivalWait = 1.f; // a table from before this column
	});
	Read(TEXT("race_places"), [this](FGet G)
	{
		const FName Of = *G(TEXT("Track"));
		if (FRaceTrackRow* T = Tracks.FindByPredicate([Of](const FRaceTrackRow& X) { return X.Name == Of; })) T->Places.Add({ G(TEXT("DisplayName")), N(G, TEXT("Station")) });
	});
	// For balancing: -RaceSet=LevelPace:1.02,PackHold:0.05 changes rules without touching the file.
	FString Set;
	if (FParse::Value(FCommandLine::Get(), TEXT("RaceSet="), Set, false))
	{
		TArray<FString> Parts; Set.ParseIntoArray(Parts, TEXT(","));
		for (const FString& P : Parts) { FString K, V; if (P.Split(TEXT(":"), &K, &V)) Rules.Add(*K, FCString::Atof(*V)); }
	}
}

FString FRaceTrackRow::Level() const
{
	const bool bWantLong = FRaceFeel::bFast && FRaceFeel::HasLong(Name);
	// Phone builds omit the legacy short race tracks; fall back to the long track if the short one isn't packaged.
	if (!bWantLong && !FPackageName::DoesPackageExist(LevelOf(false)) && FRaceFeel::HasLong(Name)) return LevelOf(true);
	return LevelOf(bWantLong);
}
FString FRaceTrackRow::LevelOf(bool bLong) const { return TEXT("/Game/Maps/") + Name.ToString() + (bLong ? TEXT("Long") : TEXT("")); }
