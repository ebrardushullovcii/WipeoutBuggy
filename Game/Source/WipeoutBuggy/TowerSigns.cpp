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

	const TCHAR* Name(int32 Kind)
	{
		static const TCHAR* Names[] = { TEXT("Crowds"), TEXT("Strong"), TEXT("Slow"), TEXT("Flyers"), TEXT("Far") };
		return Kind >= 0 && Kind < Count ? Names[Kind] : TEXT("");
	}

	FLinearColor Color(int32 Kind)
	{
		static const FLinearColor Colors[] = { Water, Red, Hex(0x17A7B8), Green, Hex(0x8D6BE8) };
		return Kind >= 0 && Kind < Count ? Colors[Kind] : NavyLight;
	}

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

	void Draw(const FPainter& P, int32 Kind, FVector2f Centre, float Radius, bool bDisc)
	{
		if (Kind < 0 || Kind >= Count) return;
		const auto At = [Centre, Radius](float X, float Y) { return Centre + FVector2f(X, Y) * (Radius / 20.f); };
		const float Stroke = FMath::Max(1.7f, Radius * .15f);
		if (bDisc) P.Circle(Centre, Radius, Color(Kind), Stroke, Ink);
		if (Kind == Crowds)
		{
			for (float X : { -8.f, 8.f, 0.f })
			{
				const float Y = X == 0.f ? -2.f : 0.f;
				P.Circle(At(X, Y - 4), Radius * .225f, Cream, X == 0.f ? Stroke * .4f : 0.f, Color(Kind));
				P.Fill(At(X - 5, Y + 2), { Radius * .5f, Radius * .4f }, Cream, Stroke);
			}
		}
		else if (Kind == Strong || Kind == Flyers)
		{
			const auto Triangle = [&](FVector2f A, FVector2f B, FVector2f C) { P.Shape(TArray<FVector2f>{ A, B, C }, Cream); };
			if (Kind == Strong)
			{
				P.Fill(At(-10, 2), { Radius, Radius * .32f }, Cream, 1.f);
				Triangle(At(-10, 6), At(-13, -8), At(4, 6));
				Triangle(At(10, 6), At(13, -8), At(-4, 6));
				Triangle(At(-9, 6), At(0, -12), At(9, 6));
			}
			else
			{
				// Three separated flight feathers and the rounded shoulder of the wing.
				P.Circle(At(-7, 5), Radius * .30f, Cream);
				for (int32 I = 0; I < 3; ++I)
				{
					const float Y = -12.f + 7.f * I, X = 14.f - 2.f * I;
					P.Shape(TArray<FVector2f>{ At(-11, 3 + 3 * I), At(-6, Y + 4), At(X, Y), At(X - 4, Y + 5), At(-3, Y + 8) }, Cream);
					if (I < 2) P.Line(TArray<FVector2f>{ At(-2, Y + 8), At(X - 2, Y + 5) }, Color(Kind), Stroke * .8f);
				}
			}
		}
		else
		{
			if (Kind == Far) P.Circle(Centre, Radius * .52f, Color(Kind), Stroke, Cream);
			for (int32 K = 0; K < (Kind == Far ? 4 : 6); ++K)
			{
				const float A = K * PI / (Kind == Far ? 2.f : 3.f);
				const FVector2f F(FMath::Cos(A), FMath::Sin(A)), S(-F.Y, F.X);
				P.Line(TArray<FVector2f>{ Centre + F * (Kind == Far ? Radius * .31f : 0.f), Centre + F * (Radius * .74f) }, Cream, Stroke);
				if (Kind == Slow)
				{
					const FVector2f Tip = Centre + F * (Radius * .58f);
					P.Line(TArray<FVector2f>{ Tip - S * (.18f * Radius), Centre + F * (.36f * Radius), Tip + S * (.18f * Radius) }, Cream, Stroke * .7f);
				}
			}
		}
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
