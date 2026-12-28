// Can every chest on the maps be fetched without a trap? A new buggy drives at each spot from all sides, with the game's own driving, and has to stay on the map after it.
// Run with: python3 harness/harness.py chests [maps] [--find]. --find looks for the nearest better place for each spot that fails.
// The limits are the ones in Judge(). What passed is written down in data/loot_checked.csv, and sim/check-data.mjs holds the table of spots against it, on every map.
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "LootField.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Nonstop.h"
#include "RouteFinder.h"
#include "RoundController.h"
#include "RoundGame.h"
#include <cstdio>
#include <fstream>
#include <map>
#include <string>
#include <vector>

namespace
{
	constexpr float Dt = 1.f / 60.f;
	/** How a chest is touched, see ALootField::Advance. */
	constexpr double TouchFlat = 500., TouchHigh = 420.;

	struct FTally
	{
		int32 Starts = 0, Reached = 0, Stayed = 0, Fast = 0, FastStayed = 0;
		float Border = 0.f, High = 0.f;
		std::string Why() const
		{
			std::string Out;
			if (Border < 60.f) Out += " border";
			if (Starts < 8) Out += " few-ways";
			if (Reached < 6 || Reached * 4 < Starts) Out += " reach";
			if (Stayed * 10 < Reached * 9) Out += " stay";
			if (FastStayed * 10 < Fast * 8) Out += " stay-with-boost";
			return Out;
		}
	};

	struct FDrive
	{
		UWorld* W = nullptr; ARoundGame* R = nullptr; ABuggyPawn* Car = nullptr; const ADriveMap* Map = nullptr;
		FRouteFinder Ways; FVector Home = FVector::ZeroVector;
		bool bBack = false; std::string Why;

		bool Open(const std::string& Maps, const FString& Name)
		{
			if (!std::ifstream(Maps + "/" + TCHAR_TO_UTF8(*Name) + ".json") || !FStage::LoadMap(Maps, Name)) return false;
			W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 5);
			for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
			const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
			R = PC ? PC->GetRound() : nullptr;
			if (!R) return false;
			FNonstop::bByHand = true; // nobody comes while the car is being tried
			FRoundSetup S; S.Map = FName(*Name); S.Difficulty = "Medium"; S.Car = "Buggy"; // no garage levels at all
			R->UseSetup(S); R->Restart();
			Car = R->Car();
			for (TActorIterator<ADriveMap> It(W); It; ++It) Map = *It;
			if (!Car || !Map) return false;
			Ways.Measure(W, Map->PlayMin, Map->PlayMax, Map->WaterLevel, Map->MaxWaterDepth);
			for (int32 i = 0; i < 30; ++i) W->Step(Dt);
			Home = Map->Start.GetLocation();
			Car->OnRecover = [this](const TCHAR* Say) { bBack = true; Why = TCHAR_TO_UTF8(Say); return true; };
			return true;
		}
		float BorderOf(const FVector& P) const { return float(FMath::Min(FMath::Min(P.X - Map->PlayMin.X, Map->PlayMax.X - P.X), FMath::Min(P.Y - Map->PlayMin.Y, Map->PlayMax.Y - P.Y))) / 100.f; }
		/** Solid, dry and not too steep, seen from above. */
		bool Ground(double X, double Y, double FromZ, FVector& Out, float Least = 0.8f) const
		{
			FHitResult Hit;
			if (!W->LineTraceSingleByObjectType(Hit, FVector(X, Y, FromZ), FVector(X, Y, Map->PlayMin.Z), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(FName("ChestTest"), true))) return false;
			Out = Hit.ImpactPoint;
			return Hit.ImpactNormal.Z > Least && Out.Z > Map->WaterLevel - 20. && BorderOf(Out) > 8.f;
		}
		bool Leads(const FVector& From, const FVector& To) const
		{
			const TArray<FVector> Way = Ways.Find(From, FVector2f(To.X, To.Y), {});
			return Way.Num() && FVector::Dist2D(Way.Last(), To) < 700. && FMath::Abs(Way.Last().Z - To.Z) < 500.;
		}

		/** One try. 0 didn't touch it, 1 touched it and got into trouble, 2 touched it and could drive on. */
		int32 Try(const FVector& Chest, const FVector& From, bool bBoost)
		{
			const FVector Dir = (Chest - From).GetSafeNormal2D();
			Car->PlaceAt(From + FVector(0, 0, 90), Dir, bBoost ? 12.f : 8.f);
			Car->AddBoost(-1.f); if (bBoost) Car->AddBoost(1.f);
			bBack = false;
			Car->bAutoDrive = true;
			bool bTouched = false;
			float Rest = 5.f;
			for (float T = 0.f; T < 9.f && Rest > 0.f; T += Dt)
			{
				const FVector P = Car->GetActorLocation(), To = Chest - P;
				if (!bTouched && To.Size2D() < TouchFlat && FMath::Abs(To.Z) < TouchHigh) { bTouched = true; T = 0.f; }
				if (bBack) return bTouched ? 1 : 0;
				FBuggyInput In;
				const FVector Fwd = Car->GetActorForwardVector();
				if (!bTouched)
				{
					if (To.Size2D() > 1000. && (To | Dir) < 0.) return 0; // went past
					In.Throttle = 1.f; In.bBoost = bBoost;
					In.Steer = FMath::Clamp(float(FMath::FindDeltaAngleDegrees(Fwd.Rotation().Yaw, To.Rotation().Yaw)) / 25.f, -1.f, 1.f);
				}
				else
				{
					// Somebody who has the chest and wants to stay: on the brake until it's slow.
					Rest -= Dt;
					In.Throttle = Car->GetState().ForwardSpeed > 300.f ? -1.f : 0.f;
				}
				Car->AutoInput = In;
				W->Step(Dt);
			}
			if (!bTouched) return 0;
			return !bBack && BorderOf(Car->GetActorLocation()) > 0.f && Leads(Car->GetActorLocation(), Home) ? 2 : 1;
		}

		FTally Judge(const FVector& Chest, bool bQuick = false)
		{
			FTally T;
			T.Border = BorderOf(Chest);
			FVector Below; T.High = Ground(Chest.X, Chest.Y, Chest.Z + 50., Below, 0.f) ? float(Chest.Z - Below.Z) / 100.f : 99.f;
			for (const double Far : { 3500., 6500. }) for (int32 i = 0; i < 16; ++i)
			{
				if (bQuick && (i % 2 || Far > 4000.)) continue;
				const double A = (i + (Far > 4000. ? 0.5 : 0.)) * PI / 8.;
				FVector From;
				if (!Ground(Chest.X + FMath::Cos(A) * Far, Chest.Y + FMath::Sin(A) * Far, 20000., From, 0.85f) || !Leads(Home, From)) continue;
				++T.Starts;
				if (const int32 Got = Try(Chest, From, false)) { ++T.Reached; T.Stayed += Got == 2; }
				if (Far > 4000.) if (const int32 Got = Try(Chest, From, true)) { ++T.Fast; T.FastStayed += Got == 2; }
			}
			return T;
		}
	};
}

int TestChests(const std::string& Repo, const std::string& Maps, const std::vector<std::string>& Args)
{
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	bool bFind = false; std::vector<std::string> Names;
	for (const std::string& A : Args) if (A == "--find") bFind = true; else Names.push_back(A);
	if (Names.empty()) Names = { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" };
	int32 Bad = 0, Looked = 0;
	std::printf("map,spot,x,y,z,high,border,starts,reached,stayed,fast,fast_stayed,problem\n");
	for (const std::string& Name : Names)
	{
		FDrive D;
		if (!D.Open(Maps, FString(Name.c_str()))) { std::fprintf(stderr, "no map file for %s, skipped\n", Name.c_str()); continue; }
		TArray<FVector> All;
		for (const FTransform& P : D.R->Loot()->Places) All.Add(P.GetLocation());
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const auto Say = [&](const char* Kind, const FVector& At, const FTally& T, const std::string& Why)
			{ std::printf("%s,%s%d,%.1f,%.1f,%.1f,%.1f,%.0f,%d,%d,%d,%d,%d,%s\n", Name.c_str(), Kind, i + 1, At.X / 100, -At.Y / 100, At.Z / 100, T.High, T.Border, T.Starts, T.Reached, T.Stayed, T.Fast, T.FastStayed, Why.c_str()); std::fflush(stdout); };
			const FTally T = D.Judge(All[i]);
			const std::string Why = T.Why();
			++Looked; Bad += !Why.empty();
			Say("", All[i], T, Why);
			if (!bFind || Why.empty()) continue;
			for (int32 Ring = 0; Ring < 14; ++Ring)
			{
				bool bFound = false;
				for (int32 k = 0; k < (Ring ? 12 : 1) && !bFound; ++k)
				{
					const double A = (k + Ring * 0.37) * PI / 6., Far = Ring * 700.;
					FVector P, Q; bool bFlat = true;
					if (!D.Ground(All[i].X + FMath::Cos(A) * Far, All[i].Y + FMath::Sin(A) * Far, 20000., P, 0.92f) || D.BorderOf(P) < 70.f || FVector::Dist2D(P, D.Home) < 3500.) continue;
					for (int32 s = 0; s < 8 && bFlat; ++s) bFlat = D.Ground(P.X + FMath::Cos(s * PI / 4.) * 450., P.Y + FMath::Sin(s * PI / 4.) * 450., P.Z + 300., Q, 0.85f) && FMath::Abs(Q.Z - P.Z) < 160.;
					for (int32 o = 0; o < All.Num() && bFlat; ++o) bFlat = o == i || FVector::Dist2D(P, All[o]) > 3000.;
					if (!bFlat || !D.Leads(D.Home, P)) continue;
					const FTally Fast = D.Judge(P, true);
					if (Fast.Starts < 3 || Fast.Reached * 2 < Fast.Starts || Fast.Stayed < Fast.Reached) continue;
					const FTally Whole = D.Judge(P);
					if (!Whole.Why().empty()) continue;
					Say("better", P, Whole, "");
					All[i] = P; bFound = true;
				}
				if (bFound) break;
			}
		}
	}
	std::fprintf(stderr, "Chests: %d spots looked at, %d fail\n", Looked, Bad);
	return Bad || !Looked ? 1 : 0;
}
