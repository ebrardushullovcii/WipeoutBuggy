#pragma once

#include "CoreMinimal.h"

/**
 * Two or more games race each other by themselves, through the real menus, over the real network. Start one with each:
 *   -Together=host -TogetherPeople=2      opens a race and starts it when this many people are ready
 *   -Together=join                        takes the first race that shows up at home
 *   -Together=BCDF                        types this code
 * -TogetherRaces=2     how many races in a row, with Race again in between
 * -TogetherOut=folder  pictures and together.txt. -TogetherLeave=30 leaves that many seconds into the race, -TogetherCut=30 just stops the program
 * -TogetherPace=folder  for a computer too slow for two games at once: every picture counts as 1/30 second, and the games wait for each other after each one. All need the same empty folder
 * -TogetherNoMenus     meets without the menus, so it can begin in any level, such as an empty one. Needs a good deal less memory
 * -TogetherFilm=10,15  every picture of 15 seconds, from second 10 of the first race on, into the folder film
 */
struct FTogetherTest
{
	static bool IsOn();

private:
	void Step(float Dt);
	void Say(const FString& What);
	void Shot(const TCHAR* Name);
	void Done(bool bGood, const FString& Why);
	void Pace();
	static bool Pressed(class SMenuScreens& Menu, FName What);
	FString Role, Out, Last, PaceIn, PaceMine;
	int64 Steps = 0;
	float FilmFrom = -1.f, FilmFor = 0.f;
	int32 Filmed = 0;
	TArray<FString> Lines, Shots;
	int32 People = 2, Races = 1, Ran = 0;
	float Time = 0.f, Waited = 0.f, Leave = 0.f, Cut = 0.f, Frames = 0.f, Driven = 0.f, WorstFrame = 0.f;
	bool bCounted = false, bNoMenus = false;
	TSharedPtr<class IRaceLink> Link;
	friend struct FTogetherTestStart;
	friend struct FFriendTest;
	friend struct FFriendTestStart;
};
