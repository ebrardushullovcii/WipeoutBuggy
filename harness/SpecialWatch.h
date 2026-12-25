// What the special enemies did in a round, for the round's JSON ("specials"): how many came, how long each spent in every
// step of their job, and what came of it (melons, castles, naps, riders, gear, sacks). Harness only, reads and changes nothing.
// Needs -fno-access-control, like Rounds.cpp, because the jobs are private to FSpecialEnemies.
#pragma once
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EnemyDress.h"
#include "SpecialEnemies.h"
#include <map>
#include <set>
#include <string>

struct FSpecialWatch
{
	struct FKind
	{
		std::set<int32> Came, Beaten, Found, Built, NoTire, Tent, Rode, Fled, Bowlers, Hung;
		std::map<int32, double> Phase; // seconds in each step of the job, all of them together
		std::map<std::string, double> Clips;
		double SackMost = 0; int32 BowledMost = 0;
		/** Every change from one step to the next ("0>1"): how often, and the least and most of what was true then. */
		struct FChange { int32 Times = 0; double Left[2] = { 1e9, 0 }, CarFar[2] = { 1e9, 0 }, CarSpeed[2] = { 1e9, 0 }, Lasted[2] = { 1e9, 0 }, Moved[2] = { 1e9, 0 }; };
		std::map<std::string, FChange> Changes;
	};
	struct FOne { std::string Kind; int32 Phase = 0; double Since = 0; FVector From = FVector::ZeroVector; };
	std::map<int32, FOne> Ones;
	std::map<std::string, FKind> Kinds;
	int32 MelonsWas = 0, Melons = 0, MelonsAtCar = 0, CastlesMost = 0, Guests = 0, RidersMost = 0, Dressed = 0, NapsBegun = 0;
	double NapSeconds = 0, RiderSeconds = 0;
	std::map<const void*, int32> CastleLeft; std::set<const void*> NapSeen; std::map<int32, int32> GearWas;
	TMap<TWeakObjectPtr<ATowerActor>, double> NapSince;

	void See(ACrowd* Crowd, const AActor* Car, float Dt)
	{
		FSpecialEnemies& E = Crowd->Special;
		const double Now = Crowd->Now;
		const FVector CarAt = Car ? Car->GetActorLocation() : FVector::ZeroVector;
		const double Speed = Car ? Car->GetVelocity().Size() / 100. : 0.;
		for (FSurfer& S : Crowd->Surfers)
		{
			if (S.bDead) { if (const auto Known = Ones.find(S.Id); Known != Ones.end()) Kinds[Known->second.Kind].Beaten.insert(S.Id); continue; }
			const FSpecialEnemies::FJob* J = E.Jobs.Find(S.Id);
			if (!J || J->Is == ESpecialJob::None || !S.Info) continue;
			const std::string Name = TCHAR_TO_UTF8(*S.Info->Name.ToString());
			FKind& K = Kinds[Name];
			K.Came.insert(S.Id);
			FOne& One = Ones[S.Id];
			if (One.Kind.empty()) { One.Kind = Name; One.Phase = J->Phase; One.Since = Now; One.From = S.Pos; }
			if (One.Phase != J->Phase)
			{
				FKind::FChange& C = K.Changes[std::to_string(One.Phase) + ">" + std::to_string(J->Phase)];
				const auto Both = [](double* V, double X) { V[0] = FMath::Min(V[0], X); V[1] = FMath::Max(V[1], X); };
				++C.Times; Both(C.Left, S.Left); Both(C.CarFar, FVector::Dist(S.Pos, CarAt) / 100.); Both(C.CarSpeed, Speed); Both(C.Lasted, Now - One.Since); Both(C.Moved, FVector::Dist2D(S.Pos, One.From) / 100.);
				One.Phase = J->Phase; One.Since = Now; One.From = S.Pos;
			}
			K.Phase[J->Phase] += Dt;
			if (!J->Shown.IsNone()) K.Clips[TCHAR_TO_UTF8(*J->Shown.ToString())] += Dt;
			if (J->bFound) K.Found.insert(S.Id);
			if (J->bBuilt) K.Built.insert(S.Id);
			if (J->bNoTire) K.NoTire.insert(S.Id);
			if (J->bTent) K.Tent.insert(S.Id);
			if (J->bHangs) K.Hung.insert(S.Id);
			if (J->Is == ESpecialJob::Hitcher && J->Phase > 0) K.Rode.insert(S.Id);
			if (J->Ran > 0.f) K.Fled.insert(S.Id);
			if (J->Bowled.Num()) { K.Bowlers.insert(S.Id); K.BowledMost = FMath::Max(K.BowledMost, J->Bowled.Num()); }
			K.SackMost = FMath::Max(K.SackMost, double(J->Sack));
		}
		// A melon is counted when the list grows. One that lands in the same step as another is thrown is missed.
		if (E.Melons.Num() > MelonsWas) { Melons += E.Melons.Num() - MelonsWas; for (int32 i = MelonsWas; i < E.Melons.Num(); ++i) MelonsAtCar += E.Melons[i].bAtCar; }
		MelonsWas = E.Melons.Num();
		CastlesMost = FMath::Max(CastlesMost, E.Castles.Num());
		const int32 Riding = E.Riders(); RidersMost = FMath::Max(RidersMost, Riding); RiderSeconds += Riding * Dt;
		for (const FSpecialEnemies::FNap& N : E.Naps)
		{
			if (!N.Who.IsValid() || N.bAwake) continue;
			NapSeconds += Dt;
			double& Since = NapSince.FindOrAdd(N.Who, -1.);
			if (Since != N.Since) { Since = N.Since; ++NapsBegun; }
		}
		if (E.Dress) for (const TPair<int32, int32>& O : E.Dress->Outfits) { int32& Was = GearWas[O.Key]; if (O.Value > Was) { Dressed += O.Value - Was; Was = O.Value; } }
	}

	TSharedRef<FJsonObject> Json() const
	{
		const auto R1 = [](double V) { return FMath::RoundToDouble(V * 10.) / 10.; };
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		for (const auto& X : Kinds)
		{
			const FKind& K = X.second;
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>(), P = MakeShared<FJsonObject>(), C = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("came"), int32(K.Came.size())); O->SetNumberField(TEXT("beaten"), int32(K.Beaten.size()));
			for (const auto& Y : K.Phase) P->SetNumberField(FString::FromInt(Y.first), R1(Y.second));
			for (const auto& Y : K.Clips) C->SetNumberField(UTF8_TO_TCHAR(Y.first.c_str()), R1(Y.second));
			O->SetObjectField(TEXT("step_seconds"), P); O->SetObjectField(TEXT("clip_seconds"), C);
			const auto Put = [&O](const TCHAR* Name, size_t N) { if (N) O->SetNumberField(Name, int32(N)); };
			Put(TEXT("found"), K.Found.size()); Put(TEXT("built"), K.Built.size()); Put(TEXT("lost_tire"), K.NoTire.size()); Put(TEXT("tent"), K.Tent.size()); Put(TEXT("rode"), K.Rode.size());
			Put(TEXT("fled"), K.Fled.size()); Put(TEXT("bowlers"), K.Bowlers.size()); Put(TEXT("hung"), K.Hung.size()); Put(TEXT("bowled_most"), K.BowledMost);
			if (K.SackMost > 0) O->SetNumberField(TEXT("sack_most"), R1(K.SackMost));
			// [times, then least and most of: road left (m), car's distance (m), car's speed (m/s), seconds the step before took, metres moved in it]
			const TSharedRef<FJsonObject> Ch = MakeShared<FJsonObject>();
			for (const auto& Y : K.Changes)
			{
				TArray<TSharedPtr<FJsonValue>> L; const FKind::FChange& C = Y.second;
				L.Add(MakeShared<FJsonValueNumber>(C.Times));
				for (const double* V : { C.Left, C.CarFar, C.CarSpeed, C.Lasted, C.Moved }) { L.Add(MakeShared<FJsonValueNumber>(R1(V[0]))); L.Add(MakeShared<FJsonValueNumber>(R1(V[1]))); }
				Ch->SetArrayField(UTF8_TO_TCHAR(Y.first.c_str()), L);
			}
			O->SetObjectField(TEXT("changes"), Ch);
			Out->SetObjectField(UTF8_TO_TCHAR(X.first.c_str()), O);
		}
		const TSharedRef<FJsonObject> A = MakeShared<FJsonObject>();
		A->SetNumberField(TEXT("melons"), Melons); A->SetNumberField(TEXT("melons_at_car"), MelonsAtCar); A->SetNumberField(TEXT("castles_most"), CastlesMost);
		A->SetNumberField(TEXT("riders_most"), RidersMost); A->SetNumberField(TEXT("rider_seconds"), R1(RiderSeconds)); A->SetNumberField(TEXT("gear_handed_out"), Dressed);
		A->SetNumberField(TEXT("naps"), NapsBegun); A->SetNumberField(TEXT("nap_seconds"), R1(NapSeconds));
		Out->SetObjectField(TEXT("all"), A);
		return Out;
	}
};
