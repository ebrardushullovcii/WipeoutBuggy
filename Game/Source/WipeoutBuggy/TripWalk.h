#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"

class ARoadTrip;
struct FKey;

/**
 * -MenuTest=trip: one whole Road Trip with real keys. From the title over the page with the other modes into the garage, through every land,
 * cards, a big fight, a pause, a boss, the end of the trip and back to the title. A picture of each stop lands in Saved/MenuTests.
 * It counts in the game's own time, so it also works where a picture takes seconds: -benchmark -UseFixedTimeStep -FPS=20
 * -TripLands=2+5 visits only those, -TripStay=6 is how long it stays in each, -TripFight=10 how long the big fight lasts, -MenuVideo=file.mp4 -FFmpeg=... films the drive.
 * -TripStuff looks at the things for the car first and drives with some of them, only together with a -ProfileDir of its own.
 */
class FTripWalk
{
public:
	/** Survives the change of levels: before the trip, in it, and back at the title. */
	static inline int32 Leg = 0;
	static inline int32 Failed = 0;
	static TSharedPtr<FTripWalk> Begin(ARoadTrip& Trip);
	/** Once per picture, also while the game stands still. */
	void Step(ARoadTrip& Trip, float Dt);

private:
	struct FStop { FString Name; float Seconds; TFunction<void()> Do; TFunction<bool()> Check; /** Goes on as soon as the check says yes. */ bool bUntil = false; bool bShot = true; };
	void Press(ARoadTrip& Trip, const FKey& Key);
	void Steer(ARoadTrip& Trip);
	TArray<FStop> Stops;
	int32 At = -1;
	float Age = 0.f;
	/** Cards that nobody looks at are answered after a moment. */
	float Thinking = 0.f;
	bool bHold = false, bLast = false, bShot = false;
	FString Tag = TEXT("trip");
	FFilmTape Tape;
};
