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
};
