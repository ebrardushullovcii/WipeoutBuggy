#pragma once

#include "Crowd.h"
#include "MapKeep.h"

// Rejoin a running event without making the surfer fall for it twice.
// The event has already recreated the attraction and its callbacks.
namespace SmallProgress
{
	inline void Guests(ACrowd& Crowd, int32 Id, FMapKeep& K)
	{
		FAttraction* A = Crowd.Attraction(Id);
		if (!A) return;
		K(TEXT("began"), A->Began); K(TEXT("nextCall"), A->Next);
		K(TEXT("coming"), A->Coming, 0, 1600); K(TEXT("there"), A->There, 0, 1600);
		struct FGuest { int32 Who = INDEX_NONE; };
		TArray<FGuest> Guests;
		if (!K.Reads()) for (const FSurfer& S : Crowd.Surfers) if (!S.bDead && S.Lure == Id) Guests.Add({ S.Id });
		K.List(TEXT("guests"), Guests, [&Crowd, Id](FMapKeep& One, FGuest& G)
		{
			One.Who(TEXT("who"), G.Who);
			FSurfer* S = Crowd.Find(G.Who, true);
			if (!S || S->Info->bBoss || S->bOurs) return;
			One(TEXT("until"), S->LureUntil); One(TEXT("stay"), S->LureStay, 0.f, 600.f);
			One(TEXT("there"), S->bLureThere);
			bool bGather = S->Mood == ESurferMood::Gather;
			One(TEXT("gather"), bGather);
			if (One.Reads()) { S->Lure = Id; if (bGather) S->Mood = ESurferMood::Gather; }
		}, 1600);
	}

	inline void Rider(ACrowd& Crowd, int32 Id, FMapKeep& K)
	{
		FSurfer* S = Crowd.Find(Id, true);
		if (!S || S->Info->bBoss || S->bOurs) return;
		bool bHeld = S->Mood == ESurferMood::Held;
		K(TEXT("held"), bHeld);
		if (!bHeld) return;
		int32 Clip = int32(S->HoldClip);
		K(TEXT("pose"), Clip, 0, int32(ESurferClip::Num) - 1);
		K(TEXT("until"), S->HoldUntil, 0., Crowd.Clock() + 600.);
		K(TEXT("tilt"), S->Tilt);
		if (K.Reads()) { S->Mood = ESurferMood::Held; S->HoldClip = ESurferClip(Clip); }
	}
}
