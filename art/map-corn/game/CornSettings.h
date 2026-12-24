#pragma once
/** What the F1 page "Corn" changes. The corn field reads these every frame, so everything works right away. */
struct FCornSettings
{
	double Height = 1.5;      // m
	double LaneWidth = 6;     // m, twice FCornLanes::Half
	int Waves = 2;            // FCornLanes::Waves
	bool bFollow = true;
	double Share = 100;       // % of the surfers who follow lanes
	double Detour = 3.5;      // FCornLanes::Detour
	bool bShowWays = false;
	bool bShow = true;        // the whole field, to see what it costs
	double Whole = 35;        // m, whole plants up to here
	double Spikes = 110;      // m, fat spikes up to here, blocks behind it
	int FlattenAll = 0;       // counts presses. The field remembers the last one it did
	int StandAll = 0;
};
inline FCornSettings Corn;
