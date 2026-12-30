#pragma once
#include "CoreMinimal.h"
#include <string>
#include <vector>

class UWorld;

/** What happens in a race, second by second: where everybody is, every flight, and everything that happens to the player. See RaceWatch.cpp. */
class FRaceWatch
{
public:
	void Step(UWorld* W, float Dt);
	void Save(const std::string& File) const;

private:
	struct FFlight { float Air = 0.f, S = 0.f, U = 0.f, Speed = 0.f; int32 Cut = -1; bool bHit = false; };
	struct FSeen { int32 Place = 0, Hits = 0, Taken = 0, Wipeouts = 0, Falls = 0, Stuck = 0; bool bItem = false, bCut = false, bAir = false; };
	void Event(const char* Kind, float T, float S);
	/** What a car that hardly moves is doing: its wheels, its ground, what its driver wants and what stands next to it. */
	void Crawl(UWorld* W, const struct FRacer& Me, float T);
	std::vector<FFlight> Flights;
	FSeen Was;
	bool bStarted = false;
	bool bMissed = false;
	float NextSample = 0.f, NextLong = 0.f, NextSlow = 0.f;
	std::string Road, Top, Who, Samples, Air, Events, Slow;
};
