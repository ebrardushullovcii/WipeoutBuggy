#pragma once
// Counts how full it is around the car, and where everybody went who stood there shortly before it came. By heads, not by damage.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include <algorithm>
#include <deque>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

struct FFloodWatch
{
	static constexpr double Look = 0.5, Back = 10.0;
	struct FPlace { FVector2f At; bool bRides; };
	struct FShot { double T; FVector2f Car; std::unordered_map<int32, FPlace> Who; };
	struct FEnd { double T; FVector2f At; std::string By; float ToCar, ToTower; };
	/** Seconds somebody has been in the picture, until he falls or is gone from it. */
	struct FSight { double First, Last; };
	struct FWave { std::map<std::string, double> Sums; std::map<std::string, std::map<std::string, double>> By; std::vector<int32> Near; std::vector<float> Seen; };
	std::deque<FShot> Shots;
	std::unordered_map<int32, FEnd> Ends;
	std::unordered_map<int32, FSight> Sights;
	std::map<int32, FWave> Waves;
	std::set<int32> Boards;
	double Next = 0;

	static bool InPicture(const FVector2f& To, const FVector2f& Ahead) { const float Far = To.Size(); return Far < 9000.f && FVector2f::DotProduct(To, Ahead) > .7f * Far; }

	void Beaten(const ARoundGame& Game, const ABuggyPawn& Car, const FSurfer& S, const FDamageFrom& From)
	{
		const FVector2f C(Car.GetActorLocation().X, Car.GetActorLocation().Y);
		std::string By = "map"; float ToTower = -1.f;
		if (!From.Item.IsNone()) By = "item " + ToUtf8(*From.Item.ToString());
		else if (From.Tower != INDEX_NONE)
		{
			const ATowerActor* T = Game.Tower(From.Tower);
			By = "tower " + (T ? ToUtf8(*T->Info->Name.ToString()) : std::string("gone"));
			if (T) ToTower = float(FVector::Dist2D(T->GetActorLocation(), S.Pos)) / 100.f;
		}
		else if (!From.bEnvironment) By = "car " + ToUtf8(*From.Weapon.ToString());
		const double Now = Game.News.RoundSeconds;
		FWave& W = Waves[Game.Wave()];
		const float ToCar = FVector2f::Distance(C, S.Flat()) / 100.f;
		Ends[S.Id] = { Now, S.Flat(), By, ToCar, ToTower };
		++W.Sums["beaten"]; W.Sums["beaten within 40"] += ToCar < 40.f; W.Sums["beaten within 20"] += ToCar < 20.f;
		if (const auto It = Sights.find(S.Id); It != Sights.end())
		{
			W.Seen.push_back(float(It->second.Last - It->second.First + Look));
			++W.Sums["beaten in view"];
			Sights.erase(It);
		}
	}

	void See(const ARoundGame& Game, const ABuggyPawn& Car)
	{
		const double Now = Game.News.RoundSeconds;
		if (Now < Next) return;
		Next = Now + Look;
		const FVector2f C(Car.GetActorLocation().X, Car.GetActorLocation().Y), Ahead = FVector2f(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y).GetSafeNormal();
		FShot Shot{ Now, C, {} };
		FWave& W = Waves[Game.Wave()];
		int32 Lost = 0, In20 = 0, In40 = 0, Seen = 0, All = 0;
		for (const FSurfer& S : Game.Crowd()->Surfers)
		{
			if (S.bDead || S.bOurs || S.bUnder) continue;
			++All;
			const FVector2f To = S.Flat() - C;
			In20 += To.Size() < 2000.f; In40 += To.Size() < 4000.f;
			Shot.Who.emplace(S.Id, FPlace{ S.Flat(), S.bRidesIn && S.Mood == ESurferMood::Ride });
			if (InPicture(To, Ahead))
			{
				++Seen; Lost += S.BoardUntil > 0.; if (S.BoardUntil > 0. && Boards.insert(S.Id).second) ++W.Sums["boards in view"];
				FSight& Has = Sights.try_emplace(S.Id, FSight{ Now, Now }).first->second;
				if (Now - Has.Last > 3.0) Has.First = Now; // looked away for longer: he comes into the picture anew
				Has.Last = Now;
			}
		}
		++W.Sums["looks"]; W.Sums["alive"] += All; W.Sums["near 20"] += In20; W.Sums["near 40"] += In40; W.Sums["in view"] += Seen; W.Sums["in view, board gone"] += Lost;
		W.Sums["speed"] += Car.GetState().Velocity.Size() / 100.f;
		W.Near.push_back(In40);
		// The circle the car is in now, as it was ten seconds ago.
		while (Shots.size() > 1 && Shots[1].T <= Now - Back) Shots.pop_front();
		if (!Shots.empty() && Shots.front().T <= Now - Back && Now - Shots.front().T < Back + 1.5)
		{
			const FShot& Old = Shots.front();
			++W.Sums["pairs"]; W.Sums["way"] += FVector2f::Distance(Old.Car, C) / 100.f;
			for (const auto& [Id, Was] : Old.Who)
			{
				if (FVector2f::Distance(Was.At, C) >= 4000.f) continue;
				++W.Sums["stood there"]; W.Sums["stood there, riding in"] += Was.bRides;
				if (const auto E = Ends.find(Id); E != Ends.end())
				{
					++W.By["by"][E->second.By];
					W.By["from car m"][E->second.By] += E->second.ToCar;
					if (E->second.ToTower >= 0.f) W.By["from tower m"][E->second.By] += E->second.ToTower;
					W.By["seconds before"][E->second.By] += Now - E->second.T;
					++W.Sums["fell"];
				}
				else if (const auto Is = Shot.Who.find(Id); Is == Shot.Who.end()) ++W.Sums["gone home"];
				else if (FVector2f::Distance(Is->second.At, C) < 4000.f) ++W.Sums["still there"];
				else { ++W.Sums["walked out"]; W.Sums["walked out m"] += FVector2f::Distance(Is->second.At, Was.At) / 100.f; }
			}
			for (const auto& [Id, Is] : Shot.Who) if (FVector2f::Distance(Is.At, C) < 4000.f)
			{
				const auto Was = Old.Who.find(Id);
				if (Was == Old.Who.end()) ++W.Sums["came in new"];
				else if (FVector2f::Distance(Was->second.At, C) >= 4000.f) ++W.Sums["came in"];
			}
		}
		Shots.push_back(std::move(Shot));
		for (auto It = Ends.begin(); It != Ends.end();) It = Now - It->second.T > Back + 3.0 ? Ends.erase(It) : std::next(It);
		for (auto It = Sights.begin(); It != Sights.end();) It = Now - It->second.Last > 3.0 ? (++W.Sums["left the view"], Sights.erase(It)) : std::next(It);
	}

	TSharedRef<FJsonObject> Json()
	{
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		for (auto& [Wave, W] : Waves)
		{
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			for (const auto& X : W.Sums) O->SetNumberField(FString(X.first.c_str()), std::round(X.second * 10) / 10);
			for (const auto& X : W.By)
			{
				const TSharedRef<FJsonObject> P = MakeShared<FJsonObject>();
				for (const auto& Y : X.second) P->SetNumberField(FString(Y.first.c_str()), std::round(Y.second * 10) / 10);
				O->SetObjectField(FString(X.first.c_str()), P);
			}
			TArray<TSharedPtr<FJsonValue>> Near, Seen;
			for (const int32 N : W.Near) Near.Add(MakeShared<FJsonValueNumber>(N));
			std::sort(W.Seen.begin(), W.Seen.end());
			for (int32 i = 1; i < 10 && !W.Seen.empty(); ++i) Seen.Add(MakeShared<FJsonValueNumber>(W.Seen[W.Seen.size() * i / 10]));
			O->SetArrayField(TEXT("near list"), Near); O->SetArrayField(TEXT("seen tenths"), Seen);
			Out->SetObjectField(FString::FromInt(Wave), O);
		}
		return Out;
	}
};
