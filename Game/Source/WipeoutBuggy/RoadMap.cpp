#include "RoadMap.h"
#include "GameData.h"
#include "TowerSquares.h"

FVector2f FRoad::At(float Metres, float SideCm) const
{
	const float M = FMath::Clamp(Metres, 0.f, Length());
	const int32 i = FMath::Min(FMath::FloorToInt(M), Points.Num() - 2);
	const float F = M - i;
	const FVector2f Center = FMath::Lerp(Points[i], Points[i + 1], F);
	return SideCm == 0.f ? Center : Center + FMath::Lerp(Side[i], Side[i + 1], F).GetSafeNormal() * SideCm;
}

FVector2f FRoad::Forward(float Metres) const
{
	const int32 i = FMath::Clamp(FMath::RoundToInt(Metres), 1, Points.Num() - 2);
	return ForwardDir.IsValidIndex(i) ? ForwardDir[i] : (Points[i + 1] - Points[i - 1]).GetSafeNormal();
}

float FRoad::Closest(const FVector2f& To, float Guess, float Window) const
{
	int32 From = 0, Until = Points.Num() - 1;
	if (Guess >= 0.f) { From = FMath::Clamp(FMath::FloorToInt(Guess - Window), 0, Until); Until = FMath::Clamp(FMath::CeilToInt(Guess + Window), From, Until); }
	float Best = TNumericLimits<float>::Max();
	int32 At = From;
	for (int32 i = From; i <= Until; ++i) if (const float D = FVector2f::DistSquared(Points[i], To); D < Best) { Best = D; At = i; }
	return (float)At;
}

bool FRoadMap::Load(FName Map)
{
	const FGameData& D = FGameData::Get();
	Name = Map;
	Roads.Reset(); Sites.Reset();
	const FDataRow& Info = D.Table("maps").Get(Map);
	Tank = ToGame(Info.Num("TankX"), Info.Num("TankY"));
	for (const FDataRow& R : D.Table("map_roads").Rows)
	{
		if (R.Name("Map") != Map) continue;
		FRoad Road;
		Road.Id = R.Int("Road"); Road.DisplayName = R.Text("DisplayName");
		if (R.Columns->Contains("StartZ")) Road.StartZ = R.Num("StartZ");
		TArray<TPair<int32, FVector2f>> Raw;
		for (const FDataRow& P : D.Table("map_road_points").Rows) if (P.Name("Map") == Map && P.Int("Road") == Road.Id) Raw.Add({ P.Int("Point"), ToGame(P.Num("X"), P.Num("Y")) });
		Raw.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		if (Raw.Num() < 2) return false;
		TArray<float> Sum = { 0.f };
		for (int32 i = 1; i < Raw.Num(); ++i) Sum.Add(Sum.Last() + FVector2f::Distance(Raw[i].Value, Raw[i - 1].Value));
		// One sample per metre of LengthM, so that column alone sets how long the walk takes.
		const int32 N = FMath::Max(FMath::RoundToInt(R.Num("LengthM")), 2);
		int32 k = 1;
		for (int32 i = 0; i <= N; ++i)
		{
			const float T = Sum.Last() * i / N;
			while (k < Raw.Num() - 1 && Sum[k] < T) ++k;
			Road.Points.Add(FMath::Lerp(Raw[k - 1].Value, Raw[k].Value, (T - Sum[k - 1]) / FMath::Max(Sum[k] - Sum[k - 1], 1.f)));
		}
		Road.Side.Reserve(N + 1);
		Road.ForwardDir.SetNumUninitialized(N + 1);
		for (int32 i = 0; i <= N; ++i)
		{
			const FVector2f F = (Road.Points[FMath::Min(i + 2, N)] - Road.Points[FMath::Max(i - 2, 0)]).GetSafeNormal();
			Road.Side.Add(FVector2f(-F.Y, F.X));
			Road.ForwardDir[i] = (i > 0 && i < N) ? (Road.Points[i + 1] - Road.Points[i - 1]).GetSafeNormal() : F;
		}
		Roads.Add(MoveTemp(Road));
	}
	Roads.Sort([](const FRoad& A, const FRoad& B) { return A.Id < B.Id; });
	for (const FDataRow& R : D.Table("map_sites").Rows)
	{
		if (R.Name("Map") != Map) continue;
		FTowerSite S;
		S.Id = R.Int("Site"); S.Group = R.Int("Group"); S.Kind = TowerSquares::Read(R.Name("Kind"));
		const FVector2f P = ToGame(R.Num("X"), R.Num("Y"));
		S.Where = FVector(P.X, P.Y, 0);
		Measure(S);
		Sites.Add(MoveTemp(S));
	}
	OwnSites = Sites.Num();
	Sites.Reserve(OwnSites + 128);
	return Roads.Num() && Sites.Num();
}

void FRoadMap::Measure(FTowerSite& S) const
{
	const FVector2f P(S.Where.X, S.Where.Y);
	S.Near.Reset();
	for (const FRoad& Road : Roads) { const float M = Road.Closest(P); S.Near.Add(FVector2f(FVector2f::Distance(Road.At(M), P) / 100.f, M)); }
}

void FRoadMap::ReuseSite(int32 Site, const FVector& Where, float Yaw, float Base)
{
	FTowerSite& S = Sites[Site];
	S.Where = Where; S.Yaw = Yaw; S.Base = Base;
	Measure(S);
}

int32 FRoadMap::AddSite(const FVector& Where, float Yaw, float Base)
{
	if (Sites.Num() >= Sites.Max()) return INDEX_NONE;
	FTowerSite S;
	S.Id = 1000 + Sites.Num(); S.Where = Where; S.Yaw = Yaw; S.Base = Base; S.bAdded = true;
	Measure(S);
	return Sites.Add(MoveTemp(S));
}
