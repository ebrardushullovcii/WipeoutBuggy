#include "FinalePlan.h"
#include "GameData.h"
#include "Misc/FileHelper.h"
#include "Serialization/Csv/CsvParser.h"

namespace
{
	/** Calls Do for every line of a table. Do gets a function that reads a cell by the name of its column. */
	using FCells = TFunctionRef<FString(const TCHAR*)>;
	bool Read(const TCHAR* Name, TFunctionRef<void(FCells)> Do)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / Name + TEXT(".csv")))) { UE_LOG(LogTemp, Error, TEXT("Finale: %s.csv is missing"), Name); return false; }
		const FCsvParser Csv(MoveTemp(Text));
		const FCsvParser::FRows& Rows = Csv.GetRows();
		for (int32 i = 1; i < Rows.Num(); ++i)
		{
			if (Rows[i].Num() < 2) continue;
			Do([&](const TCHAR* Column)
			{
				const int32 C = Rows[0].IndexOfByPredicate([Column](const TCHAR* Head) { return FCString::Stricmp(Head, Column) == 0; });
				return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]).TrimStartAndEnd() : FString();
			});
		}
		return true;
	}
	float Num(const FString& S) { return FCString::Atof(*S); }
}

int32 FFinaleTrack::Before(float T, float& Share) const
{
	int32 i = 0;
	while (i + 2 < Keys.Num() && T >= Keys[i + 1].At) ++i;
	Share = FMath::Clamp((T - Keys[i].At) / FMath::Max(Keys[i + 1].At - Keys[i].At, .001f), 0.f, 1.f);
	return i;
}

FVector FFinaleTrack::Line(float T) const
{
	if (Keys.Num() < 2) return Keys.Num() ? Keys[0].Is : FVector::ZeroVector;
	float K; const int32 i = Before(T, K);
	return FMath::Lerp(Keys[i].Is, Keys[i + 1].Is, K);
}

FVector FFinaleTrack::Curve(float T) const
{
	if (Keys.Num() < 4) return Line(T);
	float K; const int32 i = Before(T, K);
	const FVector& A = Keys[i].Is; const FVector& B = Keys[i + 1].Is;
	const float Long = Keys[i + 1].At - Keys[i].At;
	// How fast it goes at both ends, from the points around them.
	const auto Speed = [this](int32 j) { const int32 P = FMath::Max(j - 1, 0), N = FMath::Min(j + 1, Keys.Num() - 1); return (Keys[N].Is - Keys[P].Is) / FMath::Max(Keys[N].At - Keys[P].At, .001f); };
	return FMath::CubicInterp(A, Speed(i) * Long, B, Speed(i + 1) * Long, K);
}

FFinalePlan& FFinalePlan::Get()
{
	static FFinalePlan Plan;
	static bool bRead = false;
	if (!bRead) { bRead = true; Plan.Load(); }
	return Plan;
}

void FFinalePlan::Load()
{
	Rules.Reset(); Stages.Reset(); Things.Reset(); Seats.Reset(); Bosses.Reset(); Cars.Reset(); Sites.Reset();
	for (FFinaleTrack* T : { &Water, &Foot, &LoseFoot, &Ride, &King }) T->Keys.Reset();
	const auto Place = [](FCells C) { return FVector(Num(C(TEXT("X"))), Num(C(TEXT("Y"))), Num(C(TEXT("Z")))); };
	Read(TEXT("finale"), [&](FCells C) { Rules.Add(FName(*C(TEXT("Name"))), Num(C(TEXT("Value")))); });
	Read(TEXT("finale_stages"), [&](FCells C)
	{
		FFinaleStage S;
		FString Left, Wave;
		if (C(TEXT("Name")).Split(TEXT("_"), &Left, &Wave)) S.Wave = FCString::Atoi(*Wave);
		S.Water = Num(C(TEXT("Water"))); S.WaveHeight = Num(C(TEXT("WaveHeight"))); S.Road = FCString::Atoi(*C(TEXT("Road")));
		Stages.Add(S);
	});
	Read(TEXT("finale_tracks"), [&](FCells C)
	{
		const FString Which = C(TEXT("Track"));
		FFinaleTrack& T = Which == TEXT("Water") ? Water : Which == TEXT("Foot") ? Foot : LoseFoot;
		T.Keys.Add({ Num(C(TEXT("Second"))), FVector(Num(C(TEXT("A"))), Num(C(TEXT("B"))), Num(C(TEXT("C")))) });
	});
	Read(TEXT("finale_ride"), [&](FCells C) { Ride.Keys.Add({ Num(C(TEXT("Second"))), Place(C) }); });
	Read(TEXT("finale_king_path"), [&](FCells C) { King.Keys.Add({ Num(C(TEXT("Second"))), Place(C) }); });
	Read(TEXT("finale_things"), [&](FCells C)
	{
		FFinaleThing T;
		T.bLift = C(TEXT("Kind")) == TEXT("Lift"); T.Piece = FName(*C(TEXT("Piece"))); T.Surfer = FName(*C(TEXT("Surfer")));
		T.Second = Num(C(TEXT("Second"))); T.X = Num(C(TEXT("X"))); T.Y = Num(C(TEXT("Y"))); T.Yaw = Num(C(TEXT("Yaw")));
		Things.Add(T);
	});
	Read(TEXT("finale_seats"), [&](FCells C)
	{
		// Unreal mirrors the map's Y, so both turns go the other way round.
		const FVector P = Place(C);
		const FQuat Yaw(FVector::UpVector, -FMath::DegreesToRadians(Num(C(TEXT("Yaw"))))), Pitch(FVector::ForwardVector, -FMath::DegreesToRadians(Num(C(TEXT("Pitch")))));
		Seats.Emplace(Yaw * Pitch, FVector(P.X, -P.Y, P.Z) * 100.);
	});
	Read(TEXT("finale_bosses"), [&](FCells C)
	{
		FFinaleBack B;
		B.Enemy = FName(*C(TEXT("Enemy"))); B.Road = FCString::Atoi(*C(TEXT("Road"))); B.Second = Num(C(TEXT("Second"))); B.Share = Num(C(TEXT("HealthShare")));
		Bosses.Add(B);
	});
	Read(TEXT("finale_cars"), [&](FCells C)
	{
		FFinaleCar K;
		K.OnGoldBoard = Num(C(TEXT("OnGoldBoard"))); K.OverWater = Num(C(TEXT("OverWater"))); K.bFirstSeat = C(TEXT("FirstSeat")).ToBool();
		Cars.Add(FName(*C(TEXT("Name"))), K);
	});
	Read(TEXT("map_sites"), [&](FCells C) { if (C(TEXT("Map")) == TEXT("Dam")) Sites.Add(FCString::Atoi(*C(TEXT("Site"))), FMath::Max(FCString::Atoi(*C(TEXT("FromWave"))), 1)); });
}

float FFinalePlan::Rule(FName Name) const
{
	if (const float* V = Changed.Find(Name)) return *V;
	const float* V = Rules.Find(Name);
	ensureMsgf(V, TEXT("Finale: no %s in finale.csv"), *Name.ToString());
	return V ? *V : 0.f;
}

FFinaleCar FFinalePlan::Car(FName Name) const
{
	const FFinaleCar* C = Cars.Find(Name);
	return C ? *C : FFinaleCar();
}

int32 FFinalePlan::OpensAt(int32 Site) const
{
	const int32* W = Sites.Find(Site);
	return W ? *W : 1;
}
