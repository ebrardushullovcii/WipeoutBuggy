#pragma once
// How open a race's shortcuts are: which patches of corn lie on the way through each, and how many of them are flat. Plain C++ without Unreal, so art/race-corn/source/test-corn.cpp can run it.
// Metres, in the art's directions: X east, Y north.
#include "CornLanes.h"

/** What the F1 page "Race corn" changes. */
struct FRaceCornRules
{
	bool bOpen = false;       // rivals go into standing corn, too
	float Share = 0.5f;       // otherwise they want this much of a shortcut's corn flat
	float LaneWidth = 6.f;    // m
	float Leaves = 0.55f;     // of top speed and push, in standing corn
	float Height = 1.5f;      // m
	bool bShow = true;
	bool bStraw = true;       // flat corn is combed straw, otherwise plants lying down
	bool bTracks = true;      // on the next lap, show the wheel tracks in last lap's straw
	bool bScenery = true;     // everything beside the road that nobody can touch
};
inline FRaceCornRules RaceCorn;

class FRaceLanes
{
public:
	/** Adds a shortcut: the way through it as X, Y, X, Y and so on. What grows within Side metres of it counts as its corn. Grows has a byte per patch. */
	void Add(const FCornLanes& Corn, const uint8_t* Grows, std::vector<float> Way, float Side = 1.5f)
	{
		FLane& L = All.emplace_back();
		for (size_t k = 0; k + 3 < Way.size(); k += 2)
		{
			const float Ax = Way[k], Ay = Way[k + 1], Dx = Way[k + 2] - Ax, Dy = Way[k + 3] - Ay, Far = std::hypot(Dx, Dy);
			if (Far < 1e-3f) continue;
			for (const float U : { -Side, 0.f, Side })
				if (const int i = Corn.Of(Ax + Dy / Far * U, Ay - Dx / Far * U); i >= 0 && Grows[i] && std::find(L.Cells.begin(), L.Cells.end(), i) == L.Cells.end()) L.Cells.push_back(i);
		}
		L.Way = std::move(Way);
	}
	int Num() const { return (int)All.size(); }

	/** How much of a shortcut's corn is flat, from 0 to 1. One without corn is open. */
	float Open(const FCornLanes& Corn, int Lane) const
	{
		if (Lane < 0 || Lane >= Num() || All[Lane].Cells.empty()) return 1.f;
		int N = 0;
		for (const int i : All[Lane].Cells) N += Corn.IsFlat(i);
		return (float)N / (float)All[Lane].Cells.size();
	}

	/** Lays every shortcut flat, as if a car had gone through each. */
	void OpenAll(FCornLanes& Corn, float Half) const
	{
		for (const FLane& L : All) for (size_t k = 0; k + 3 < L.Way.size(); k += 2) Corn.Mow(L.Way[k], L.Way[k + 1], L.Way[k + 2], L.Way[k + 3], Half);
	}

private:
	struct FLane { std::vector<float> Way; std::vector<int> Cells; };
	std::vector<FLane> All;
};
