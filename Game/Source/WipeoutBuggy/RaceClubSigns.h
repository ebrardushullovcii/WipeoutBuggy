#pragma once

#include "CoreMinimal.h"
#include "RaceClub.h"
#include "SignKit.h"

/** What the race club's menu page and the sign at the end of its races both paint. */
namespace ClubSigns
{
	using namespace Sign;
	/** One line that shrinks until it fits. */
	void Fit(const FPainter& P, const FString& Text, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& Color = Cream, EAlign Align = EAlign::Left);
	/** 3 is the golden duck, 2 and 1 the other two. 0 is the place where one could stand. */
	void Trophy(const FPainter& P, int32 Trophy, FVector2f At, float Size);
	void Medal(const FPainter& P, int32 Medal, FVector2f Middle, float Radius);
	/** Somebody's face in a ring. Driver is the player's own, for "You". */
	void Face(const FPainter& P, FName Who, FName Driver, FVector2f Middle, float Radius, bool bHere = false, bool bDark = false);
	/** The picture on a course's card, or nothing while there is none. */
	FString CoursePicture(FName Course);
	void CourseShot(const FPainter& P, FName Course, FVector2f At, FVector2f Size, bool bDark = false);
	/** Everybody with their points, in rows that fill the height. */
	void Table(const FPainter& P, const TArray<FRaceStanding>& Table, FName Driver, FVector2f At, FVector2f Size, bool bLast = true);
	/** The best three on their steps, and the trophy for the player. T is how many seconds it has been up. */
	void Podium(const FPainter& P, const FRaceClub::FPrize& Prize, FName Driver, FVector2f At, FVector2f Size, float T);
	FString PrizeTitle(const FRaceClub::FPrize& Prize);
	FString PrizeText(const FRaceClub::FPrize& Prize);
	/** What is left of today until the next race of the day. */
	FString UntilTomorrow();
}
