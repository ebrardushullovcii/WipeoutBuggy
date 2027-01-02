#pragma once
// Tests for the pieces between trips, one file each: harness/Trip<Piece>Tests.cpp. A line at the end of the file is enough, and Main.cpp stays as it is:
//   static FTripMore Mine("dares", [](FTripCheck& Say) { Say(1 + 1 == 2, "sums work"); });
// play tripmore <repo>          runs all of them
// play tripmore <repo> dares    runs one
#include "Stage.h"
#include "InputCoreTypes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripSettings.h"
#include <cstdio>
#include <functional>
#include <string>
#include <vector>

struct FTripCheck
{
	int Failed = 0;
	void operator()(bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); }
	/** A new trip with what the book has picked. The first card is taken by itself, and the car can't break. Seed 0 leaves it to the trip. */
	ARoadTrip* Open(int Seed = 3, const TCHAR* More = TEXT("")) { World = FStage::Open(*((Seed ? FString::Printf(TEXT("-TripSeed=%d "), Seed) : FString()) + More), Seed); ARoadTrip* T = ARoadTrip::In(World); if (T) T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; }; return T; }
	void Drive(ARoadTrip* T, float Seconds, bool bHeal = true) { for (; Seconds > 0.f; Seconds -= 1.f / 60.f) { if (bHeal) T->HealCar(T->CarMax()); if (T->IsPicking()) T->Choose(0); World->Step(1.f / 60.f); } }
	UWorld* World = nullptr;
};

struct FTripMore
{
	std::string Name; std::function<void(FTripCheck&)> Run;
	static std::vector<FTripMore*>& All() { static std::vector<FTripMore*> List; return List; }
	FTripMore(const char* N, std::function<void(FTripCheck&)> R) : Name(N), Run(std::move(R)) { All().push_back(this); }
};
