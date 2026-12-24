#pragma once

#include "WeaponWear.h"

/**
 * For merged weapons that send a boss back along his road: Slip and slide a little, Crab bombers a lot.
 * Crowd().Push() can't do it. The Surfer king takes no push at all, and the others only a small part of it.
 * This is the one place where a weapon asks for S.Road. Once surfers leave the roads, only GoBack() has to change.
 */
class FSendBackAct : public FWearAct
{
protected:
	/** Left is in metres, Speed in metres a second. */
	struct FWayBack { int32 Id = 0; float Left = 0, Speed = 10; };

	/** Not in the air, and not while he makes his entrance. */
	bool CanSendBack(const FSurfer& S) const
	{
		return S.Info->bBoss && !S.bDead && !S.bUnder && !Crowd().InAir(S) && S.Boss.Act != EBossAct::Arrive && S.Mood != ESurferMood::Fly && S.Mood != ESurferMood::Held && Round().Map().Roads.IsValidIndex(S.Road);
	}

	/** Call it once before the first GoBack(): he forgets about the tank or the tower he was at. */
	void TurnAround(FSurfer& S) const
	{
		if (S.Mood != ESurferMood::Walk) { S.Along = Round().Map().Roads[S.Road].Closest(S.Flat()); Crowd().MarkRoadDirty(); }
		S.Mood = ESurferMood::Walk; S.MoodTime = 0.f; S.bSwinging = false; S.Tower = INDEX_NONE;
	}

	/** One frame of the way. False once he is there, or gone. */
	bool GoBack(FWayBack& B, float Dt) const
	{
		FSurfer* S = Who(B.Id);
		if (!S || S->bDead || B.Left <= 0.f || !Round().Map().Roads.IsValidIndex(S->Road)) return false;
		const FRoad& R = Round().Map().Roads[S->Road];
		const float Step = FMath::Min(B.Speed * Dt, B.Left);
		B.Left = S->Along > Step ? B.Left - Step : 0.f; // the road starts here, farther back there is only the sea
		S->Along = FMath::Max(S->Along - Step, 0.f);
		Crowd().MarkRoadDirty();
		const FVector2f Dir = R.Forward(S->Along), To = R.At(S->Along, S->Off);
		const float Pull = FMath::Min(Dt * 9.f, 1.f);
		S->Pos.X += (To.X - S->Pos.X) * Pull; S->Pos.Y += (To.Y - S->Pos.Y) * Pull;
		S->Pos.Z = FMath::FInterpTo(float(S->Pos.Z), Floor(S->Flat(), S->Pos.Z), Dt, 14.f);
		// He still looks where he wanted to go.
		S->Yaw += FMath::FindDeltaAngleDegrees(S->Yaw, FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X))) * FMath::Min(Dt * 6.f, 1.f);
		S->StaggerUntil = FMath::Max(S->StaggerUntil, Now() + 0.15); // no swings and no charges on the way
		return B.Left > 0.f;
	}
};
