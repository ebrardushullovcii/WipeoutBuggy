#pragma once
#include "CoreMinimal.h"
#include "Physics.h"
#include <string>
#include <vector>

class UWorld;

/** What happens in a race, second by second: where everybody is, every flight, and everything that happens to the player. See RaceWatch.cpp. */
class FRaceWatch
{
public:
	~FRaceWatch() { if (GPairPushes == &Pushes) GPairPushes = nullptr; }
	void Step(UWorld* W, float Dt);
	void Save(const std::string& File);
	/** How far two cars are inside each other sideways, in cm. */
	static double Depth(const class UPrimitiveComponent* A, const class UPrimitiveComponent* B);

private:
	struct FFlight { float Air = 0.f, S = 0.f, U = 0.f, Speed = 0.f; int32 Cut = -1; bool bHit = false; };
	struct FSeen { int32 Place = 0, Hits = 0, Taken = 0, Wipeouts = 0, Falls = 0, Stuck = 0; bool bItem = false, bCut = false, bAir = false; };
	void Event(const char* Kind, float T, float S);
	/** What a car that hardly moves is doing: its wheels, its ground, what its driver wants and what stands next to it. */
	/** Rivals that overlap the player's car: how it began, how deep and how long, and step by step for the longest one. */
	void Overlaps(const TArray<struct FRacer>& All, const struct FRacer& Me, float T, float Dt);
	void EndOverlap(int32 Id);
	void Crawl(UWorld* W, const struct FRacer& Me, float T);
	struct FOverlap { bool bIn = false, bGhost = false; int32 How = 0; float GhostFrom = 0.f, GhostS = 0.f, From = 0.f, S = 0.f, Until = 0.f, Seconds = 0.f, Deepest = 0.f, Closing = 0.f; int32 Together = 0, Frames = 0; std::string Name; std::vector<std::string> Before, Rows; };
	std::vector<FOverlap> Pairs;
	std::vector<FPairPush> Pushes;
	std::string Inside, Longest, Ghosts;
	float LongestSeconds = 0.f, BackAt = -99.f;
	std::vector<FFlight> Flights;
	FSeen Was;
	bool bStarted = false;
	bool bMissed = false;
	float NextSample = 0.f, NextLong = 0.f, NextSlow = 0.f;
	std::string Road, Top, Who, Samples, Air, Events, Slow;
};
