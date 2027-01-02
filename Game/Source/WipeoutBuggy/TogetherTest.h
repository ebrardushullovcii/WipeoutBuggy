#pragma once

#include "CoreMinimal.h"

/**
 * Two or more games race each other by themselves, through the real menus, over the real network. Start one with each:
 *   -Together=host -TogetherPeople=2      opens a race and starts it when this many people are ready
 *   -Together=join                        takes the first race that shows up at home
 *   -Together=BCDF                        types this code
 * -TogetherRaces=2     how many races in a row, with Race again in between
 * -TogetherOut=folder  pictures and together.json. -TogetherLeave=30 leaves that many seconds into the race, -TogetherCut=30 just stops the program
 */
struct FTogetherTest
{
	static bool IsOn();

private:
	void Step(float Dt);
	void Say(const FString& What);
	void Shot(const TCHAR* Name);
	void Done(bool bGood, const FString& Why);
	static bool Pressed(class SMenuScreens& Menu, FName What);
	FString Role, Out, Last;
	TArray<FString> Lines, Shots;
	int32 People = 2, Races = 1, Ran = 0;
	float Time = 0.f, Waited = 0.f, Leave = 0.f, Cut = 0.f, Frames = 0.f, Driven = 0.f, WorstFrame = 0.f;
	bool bCounted = false;
	friend struct FTogetherTestStart;
};
