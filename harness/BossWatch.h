// What every boss did in a round, for the round's JSON ("bosses"): which moves and how long, how far he got, whether he
// stood still anywhere, and what the tank, the towers and the car lost while he was there. Harness only, reads and changes nothing.
#pragma once
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FreshBosses.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include <map>
#include <string>

struct FBossWatch
{
	struct FMove { int32 Times = 0; double Seconds = 0; };
	struct FSeen
	{
		FString Name; int32 Wave = 0; double Born = 0, Last = 0, Health = 1, LeftFirst = 0, LeftLeast = 1e9, AtTank = 0;
		bool bBeaten = false, bGone = false;
		std::map<std::string, FMove> Moves; std::string Was;
		// The longest time within 2 m of one place while not at the tank, and where and in which move that was.
		FVector Anchor = FVector::ZeroVector; double Stood = 0, StoodMost = 0; FVector StoodAt = FVector::ZeroVector; std::string StoodIn;
		double Tank = 0, Car = 0, Towers = 0; int32 Knocked = 0, TowerHits = 0;
	};
	std::map<int32, FSeen> Seen;
	TMap<const ATowerActor*, float> TowerWas; TMap<const ATowerActor*, bool> OutWas;
	float TankWas = -1.f, CarWas = -1.f;

	static const char* ActName(EBossAct A)
	{
		static const char* N[] = { "Arrive", "Walk", "DoorsOpen", "Unload", "DoorsClose", "Warn", "Charge", "Shield", "Smash", "Show", "Switch", "Fall", "Crash", "Down", "TakeOff", "Dive", "Under", "Pop", "BigWave", "Drop", "Tantrum" };
		return int32(A) < int32(sizeof(N) / sizeof(N[0])) ? N[int32(A)] : "?";
	}

	void See(ARoundGame* Game, ACrowd* Crowd, float Dt)
	{
		const double Now = Game->News.RoundSeconds;
		// What was lost since the last step, shared out to every boss alive.
		const float Tank = Game->TankNow(), Car = Game->Health;
		double TankLost = TankWas >= 0.f ? FMath::Max(TankWas - Tank, 0.f) : 0., CarLost = CarWas >= 0.f ? FMath::Max(CarWas - Car, 0.f) : 0., TowerLost = 0; int32 NewOut = 0, Hits = 0;
		TankWas = Tank; CarWas = Car;
		for (const ATowerActor* T : Game->AllTowers())
		{
			if (!T) continue;
			if (const float* W = TowerWas.Find(T); W && *W > T->Health + 0.01f) { TowerLost += *W - T->Health; ++Hits; }
			if (const bool* W = OutWas.Find(T); W && !*W && T->IsKnockedOut()) ++NewOut;
			TowerWas.Add(T, T->Health); OutWas.Add(T, T->IsKnockedOut());
		}
		for (auto& X : Seen) if (!X.second.bBeaten && !X.second.bGone) X.second.bGone = true; // set back below for whoever is still there
		for (FSurfer& S : Crowd->Surfers)
		{
			if (!S.Info || !S.Info->bBoss || S.bOurs) continue;
			auto It = Seen.find(S.Id);
			if (It == Seen.end())
			{
				if (S.bDead) continue;
				FSeen N; N.Name = S.Info->Name.ToString(); N.Wave = Game->Wave(); N.Born = Now; N.LeftFirst = S.Left; N.Anchor = S.Pos;
				It = Seen.emplace(S.Id, N).first;
			}
			FSeen& B = It->second;
			if (B.bBeaten) continue;
			if (S.bDead) { B.bBeaten = true; B.bGone = false; B.Health = 0; B.Last = Now; continue; }
			B.bGone = false; B.Last = Now; B.Health = S.Health / FMath::Max(S.MaxHealth, 1.f);
			B.LeftLeast = FMath::Min(B.LeftLeast, double(S.Left));
			std::string Move;
			if (const FFreshBosses::FMind* M = Crowd->Fresh.Find(S)) Move = M->Does.IsNone() ? (M->bArrived ? "Walk" : "Arriving") : std::string(TCHAR_TO_UTF8(*M->Does.ToString()));
			else Move = ActName(S.Boss.Act);
			if (S.Mood == ESurferMood::HitTank) { Move = Move == "Walk" ? "AtTank" : Move; B.AtTank += Dt; }
			else if (S.Mood == ESurferMood::HitTower && Move == "Walk") Move = "HitsTower";
			else if (Crowd->Clock() < S.StopUntil && Move == "Walk") Move = "Stopped by towers";
			FMove& M = B.Moves[Move]; M.Seconds += Dt; if (Move != B.Was) { ++M.Times; B.Was = Move; }
			if (S.Mood == ESurferMood::HitTank || FVector::Dist(S.Pos, B.Anchor) > 200.) { B.Anchor = S.Pos; B.Stood = 0; }
			else if ((B.Stood += Dt) > B.StoodMost) { B.StoodMost = B.Stood; B.StoodAt = S.Pos; B.StoodIn = Move; }
			B.Tank += TankLost; B.Car += CarLost; B.Towers += TowerLost; B.Knocked += NewOut; B.TowerHits += Hits;
		}
	}

	TArray<TSharedPtr<FJsonValue>> Json() const
	{
		const auto R1 = [](double V) { return FMath::RoundToDouble(V * 10.) / 10.; };
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const auto& X : Seen)
		{
			const FSeen& B = X.second;
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>(), Moves = MakeShared<FJsonObject>();
			O->SetStringField(TEXT("boss"), B.Name); O->SetNumberField(TEXT("wave"), B.Wave); O->SetNumberField(TEXT("came"), R1(B.Born)); O->SetNumberField(TEXT("seconds"), R1(B.Last - B.Born));
			O->SetStringField(TEXT("end"), B.bBeaten ? TEXT("beaten") : B.bGone ? TEXT("gone without being beaten") : TEXT("still there"));
			O->SetNumberField(TEXT("health_left"), R1(B.Health * 100)); O->SetNumberField(TEXT("road_first"), R1(B.LeftFirst)); O->SetNumberField(TEXT("road_least"), R1(B.LeftLeast)); O->SetNumberField(TEXT("at_tank_seconds"), R1(B.AtTank));
			O->SetNumberField(TEXT("stood_most"), R1(B.StoodMost)); O->SetStringField(TEXT("stood_in"), UTF8_TO_TCHAR(B.StoodIn.c_str()));
			O->SetStringField(TEXT("stood_at"), FString::Printf(TEXT("%.0f %.0f %.0f"), B.StoodAt.X / 100, -B.StoodAt.Y / 100, B.StoodAt.Z / 100));
			O->SetNumberField(TEXT("tank_lost"), R1(B.Tank)); O->SetNumberField(TEXT("car_lost"), R1(B.Car)); O->SetNumberField(TEXT("towers_lost"), R1(B.Towers)); O->SetNumberField(TEXT("towers_knocked"), B.Knocked); O->SetNumberField(TEXT("tower_hits"), B.TowerHits);
			for (const auto& M : B.Moves) { TArray<TSharedPtr<FJsonValue>> L; L.Add(MakeShared<FJsonValueNumber>(M.second.Times)); L.Add(MakeShared<FJsonValueNumber>(R1(M.second.Seconds))); Moves->SetArrayField(UTF8_TO_TCHAR(M.first.c_str()), L); }
			O->SetObjectField(TEXT("moves"), Moves);
			Out.Add(MakeShared<FJsonValueObject>(O));
		}
		return Out;
	}
};
