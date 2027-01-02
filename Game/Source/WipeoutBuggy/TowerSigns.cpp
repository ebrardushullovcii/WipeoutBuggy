#include "TowerSigns.h"
#include "Crowd.h"
#include "GameData.h"
#include "MaxAct.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "SignKit.h"
#include "TowerActor.h"

namespace TowerSigns
{
	using namespace Sign;

	static int32 ReadSign(FName Value)
	{
		if (!Value.IsNone()) for (int32 I = 0; I < Count; ++I) if (Value == Name(I)) return I;
		return None;
	}

	int32 Path(const FTowerInfo& Info, int32 Side, bool bAlso)
	{
		const FName Id(*(Info.Name.ToString() + TEXT("_") + Info.Paths[Side].ToString()));
		const FDataRow* Row = FGameData::Get().Table("path_lines").Find(Id);
		return Row ? ReadSign(Row->Name(bAlso ? "Also" : "Sign")) : None;
	}

	int32 Enemy(FName Who)
	{
		const FDataRow* Row = FGameData::Get().Table("enemies").Find(Who);
		return Row ? ReadSign(Row->Name("BuildSign")) : None;
	}

	FName Button(int32 Kind) { return FName(*FString::Printf(TEXT("Role%d"), Kind)); }

	int32 Main(const ATowerActor& T)
	{
		return T.Tier[1] > T.Tier[0] ? 1 : 0;
	}

	bool Matches(const ATowerActor& T, int32 Kind)
	{
		if (Kind < 0 || Kind >= Count || T.IsKnockedOut()) return false;
		return Path(*T.Info, Main(T)) == Kind || Path(*T.Info, Main(T), true) == Kind;
	}

	void FBoard::Read(ARoundGame& R)
	{
		uint32 Stamp = HashCombine(GetTypeHash(R.Serial), GetTypeHash(R.Wave()));
		for (const ATowerActor* T : R.AllTowers()) if (T)
		{
			Stamp = HashCombine(Stamp, PointerHash(T));
			Stamp = HashCombine(Stamp, GetTypeHash(T->Tier[0] * 10 + T->Tier[1] + (T->IsKnockedOut() ? 100 : 0)));
		}
		const double Time = FPlatformTime::Seconds();
		if (Previous == Stamp && Time < NextUpdate) return;
		*this = FBoard();
		Previous = Stamp; NextUpdate = Time + .25;
		const auto& Waves = R.AllWaves();
		const FWaveInfo* Next = Waves.IsValidIndex(R.Wave()) ? &Waves[R.Wave()] : R.WaveInfo();
		if (!Next) return;
		Wave = Next->Number;
		TArray<int32> Landings;
		Landings.Init(0, Next->RoadsOpen);
		ExtraRiders = R.PreviewArrivals(*Next, [this, &Landings](FName NameOfEnemy, int32 Many, int32 Lane)
		{
			if (Landings.IsValidIndex(Lane)) Landings[Lane] += Many;
			if (FArrival* Found = Coming.FindByPredicate([NameOfEnemy](const FArrival& X) { return X.Name == NameOfEnemy; })) Found->Many += Many;
			else Coming.Add({ NameOfEnemy, Many });
			const int32 Kind = Enemy(NameOfEnemy);
			if (Kind != None) Traffic[Kind] += Many;
		});
		// Assigned groups and rerouting can send more people elsewhere than to the nominal main road.
		// When the runner-up is within five percent of the leader, no single road gets the spotlight.
		int32 Second = 0;
		for (int32 I = 0; I < Landings.Num(); ++I)
		{
			if (Landings[I] > LandingCount)
			{
				Second = LandingCount;
				LandingCount = Landings[I];
				MainRoad = I;
			}
			else Second = FMath::Max(Second, Landings[I]);
		}
		if (int64(Second) * 100 >= int64(LandingCount) * 95) { MainRoad = INDEX_NONE; LandingCount = 0; }
		RoadName = R.Map().Roads.IsValidIndex(MainRoad) ? R.Map().Roads[MainRoad].DisplayName : FString(TEXT("All roads"));
		Coming.StableSort([](const FArrival& A, const FArrival& B)
		{
			const auto Priority = [](const FArrival& X)
			{
				const auto& E = FGameData::Get().Enemy(X.Name);
				return E.bBoss ? 2 : E.bFlies ? 1 : 0;
			};
			return Priority(A) == Priority(B) ? A.Many > B.Many : Priority(A) > Priority(B);
		});
		for (int32 I = Wave - 1; Waves.IsValidIndex(I) && !(NextFlyers && NextBoss); ++I)
		{
			for (const FWaveGroup& G : Waves[I].Groups)
			{
				const FEnemyInfo& E = FGameData::Get().Enemy(G.Enemy);
				if (E.bFlies && !NextFlyers) NextFlyers = Waves[I].Number;
				if (E.bBoss && !NextBoss) { NextBoss = Waves[I].Number; Boss = G.Enemy; }
			}
		}

		if (R.AllTowers().IsEmpty()) return;
		const auto InScope = [&](int32 Lane)
		{
			return Landings.IsValidIndex(Lane) && Landings[Lane] > 0 && (MainRoad == INDEX_NONE || MainRoad == Lane);
		};
		const auto& Trails = R.Crowd()->Trails(Wave);
		for (const ATowerActor* T : R.AllTowers())
		{
			if (!T || T->IsKnockedOut() || MergedTowers::IsMerged(*T)) continue;
			const FVector Where = FShore::Middle(*T);
			const FVector2f Centre(Where.X, Where.Y);
			const float Radius = FMax::Reach(*T);
			// The trails and their road associations come from the walking grid at every screen size.
			bool bOn = false;
			for (const ACrowd::FTrail& Trail : Trails)
			{
				if (!InScope(Trail.Road)) continue;
				if (Trail.Points.ContainsByPredicate([&](const FVector& V) { return FVector2f::DistSquared(Centre, FVector2f(V.X, V.Y)) <= Radius * Radius; }))
				{ bOn = true; break; }
			}
			if (!bOn && T->Site) for (int32 I = 0; I < T->Site->Near.Num(); ++I)
				if (InScope(I) && T->Site->Near[I].X * 100.f <= Radius) { bOn = true; break; }
			for (int32 K : { Path(*T->Info, Main(*T)), Path(*T->Info, Main(*T), true) }) if (K != None)
			{
				++Island[K]; if (bOn) ++Road[K];
			}
		}
	}
}
