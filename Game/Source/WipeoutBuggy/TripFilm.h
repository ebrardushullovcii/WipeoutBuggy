#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "TripDriver.h"

class ARoadTrip;

/**
 * -TripFilm=<file.mp4> -FFmpeg=<ffmpeg>: about a minute of Road Trip from the real game. The start on the beach with the first cards, three more lands while the crowd grows,
 * a big fight with a merge in it, the last boss and the finish. Start it on /Game/Maps/Blank with -UseFixedTimeStep -FPS=30.
 * The seconds between two scenes, in which the crowd gathers, are played without being drawn. <file>.cuts.csv says when each scene was, for the sound from -SoundFile=.
 * -FilmOnly=2+4 draws only those scenes, and -FilmLand=6 has the big fight in another land.
 *
 * -TripWhole=<folder>: a whole trip from the first second to the finish or the last bit of health, by the same driver and with nothing changed. A picture every -WholeEvery=30 seconds and of every boss,
 * and a line in the log every ten seconds with who is there and what a frame costs. Only the pictures are drawn, so that it takes about as long as the trip. -WholeHeals keeps the car alive, to see the end.
 * -TripPlaces=<folder>: one picture of every kind of small place.
 * -TripShows=<folder>: every land with a crowd, its own events as they arrive, and the gates to two other lands. -ShowsOf=Ski takes only one land.
 */
class FTripFilm
{
public:
	static TSharedPtr<FTripFilm> Begin(ARoadTrip& Trip);
	/** Every frame, also while the trip stands still. */
	void Step(ARoadTrip& Trip, float Dt);

private:
	struct FScene
	{
		FString Name;
		int32 Land = 0;
		/** Seconds before it that nobody sees, and seconds of film. */
		float Warm = 0.f, Seconds = 0.f;
		TFunction<void()> Start;
		/** Every frame of the film, with the seconds so far. */
		TFunction<void(float)> During;
	};
	TArray<FScene> Scenes;
	int32 At = -1, Moved = 0, Drawn = 0;
	float Age = 0.f, AtEnd = 0.f, Air = 0.f, Boosted = 0.f, Thinking = 0.f, Lowest = 1.f;
	/** A level comes when the scene asks for one, and none in between. */
	bool bFilms = false, bDone = false, bWantsCards = false;
	double Clock = 0., Began = 0.;
	FString File, Cuts;
	FFilmTape Tape;
	FTripDriver Driver;
	void Next(ARoadTrip& Trip);
	void Cards(ARoadTrip& Trip, float Dt);

	// ---- -TripWhole
	FString Folder;
	float Every = 30.f, NextShot = 3.f, NextLine = 10.f, Late = 0.f;
	bool bHeals = false;
	int32 Warmed = 0, BossSeen = 0, Frames = 0, Worst = 0, Healed = 0;
	double Cost = 0., Slowest = 0., BossGap = 0.;
	int32 Row = 0, Rows = 0;
	float NextRow = 0.f;
	/** Pictures of a gate from afar and from close by, of the one between two lands, and of the first seconds after it. Extra is the next one's name. */
	int32 GateStep = 0;
	float SinceGate = 0.f, NextLook = 0.f;
	FString Extra;
	/** Pictures of the bands on the ground, up to three for each boss. */
	int32 BandShots = 0;
	float NextBand = 0.f;
	void Gates(ARoadTrip& Trip);
	void Whole(ARoadTrip& Trip, float Dt);
	// ---- -TripPlaces
	int32 Sight = INDEX_NONE;
	FString PlacesOf;
	/** -Postcards: without anything over the picture. */
	bool bPostcards = false;
	/** -LandShots: so many pictures of each land along its roads instead, to lay beside the main maps' (MapShots.h). */
	bool bLandShots = false;
	/** -Sights: seen from another side, in degrees, and from farther away, in metres. */
	float SightFrom = 0.f, SightBack = 0.f;
	/** -Sights: its big sights instead of its roads. -Try: console commands, each with a picture of its own. */
	bool bSightShots = false;
	FString TryOut, ShotName;
	int32 Spots = 4;
	void AlongRoads(ARoadTrip& Trip);
	// ---- -TripShows
	int32 Act = INDEX_NONE, ActShots = 0, ShotAt = 0;
	float ActTime = 0.f;
	void Acts(ARoadTrip& Trip, float Dt);
	/** -ShowsLate: minute 13 with six weapons in a crowd instead, with calm effects around the car, without, and after the driver's special. */
	bool bLate = false;
	/** -ShowsStill: one frozen moment of minute 13 in the corn, seven times: what makes the crowd pale? */
	bool bStill = false;
	/** -ShowsBosses: only the boss who lives in each land, with his own move. */
	bool bBosses = false, bSecond = false;
	double SeenDanger = 0.;
	void Still(ARoadTrip& Trip, float Dt);
	// ---- -TripArms: pictures of single weapons in a late crowd
	bool bArms = false;
	float ArmsAt = 13.f;
	void Arms(ARoadTrip& Trip, float Dt);
	void LateFight(ARoadTrip& Trip, float Dt);
	void Places(ARoadTrip& Trip);
};
