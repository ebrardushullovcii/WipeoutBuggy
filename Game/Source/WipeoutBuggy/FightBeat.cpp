#include "FightBeat.h"
#include "Crowd.h"
#include "InstancePool.h"
#include "MapTrick.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	/** Nobody runs this far in one step, in cm. Whoever does was put somewhere else. */
	constexpr double Jump = 400.0;

	bool IsFree(const FSurfer& S) { return S.bDead || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::Ride; }
}

float FFightBeat::Take(float Dt)
{
	static const bool bAsked = FParse::Value(FCommandLine::Get(), TEXT("FightBeat="), PerSecond); // for tests: -FightBeat=0 is as before
	const float Step = PerSecond > 1.f ? 1.f / PerSecond : 0.f;
	Usual += (Dt - Usual) * 0.1f;
	FPoolThinks& Thinks = FInstancePool::Thinks;
	// Two limits, so a rate right between them doesn't switch back and forth.
	const bool bWant = Step > 0.f && Usual < Step * (bGlides ? 0.97f : 0.92f);
	if (!bWant)
	{
		const float All = Dt + Left;
		Left = 0.f; bGlides = false; At += All;
		++Thinks.Count; Thinks.bNow = Thinks.bShown = false;
		return All;
	}
	bGlides = true;
	Left += Dt;
	// A slow picture in between makes one longer step instead of several.
	const float Now = FMath::FloorToFloat(Left / Step + 0.001f) * Step;
	if (Now > 0.f)
	{
		Left = FMath::Max(Left - Now, 0.f);
		At += Now;
		++Thinks.Count; Thinks.Long = Now;
	}
	Thinks.bNow = Now > 0.f; Thinks.bShown = true;
	Thinks.Since = Left; Thinks.Before = Left - Dt;
	return Now;
}

void FFightBeat::Moves(FSurfer& S, float Dt, float Next) const
{
	FSurferGlide& G = S.Glide;
	G.From = S.Pos; G.FromYaw = S.Yaw;
	G.Long = Dt; G.Next = Next; G.At = At;
}

void FFightBeat::End(ACrowd& Crowd) const
{
	FInstancePool::Thinks.bNow = false;
	for (FSurfer& S : Crowd.Surfers)
	{
		FSurferGlide& G = S.Glide;
		if (G.At != At) continue;
		if (G.From != S.Was) G.Long = 0.f; // put somewhere else on the way
		G.To = S.Pos; G.ToYaw = S.Yaw;
	}
}

void FFightBeat::Show(ACrowd& Crowd) const
{
	const float Step = PerSecond > 1.f ? 1.f / PerSecond : 0.f, Falls = 1500.f * FMapTrick::Falls();
	for (FSurfer& S : Crowd.Surfers)
	{
		FSurferGlide& G = S.Glide;
		if (!bGlides) { G.bSeen = false; continue; }
		FVector P = S.Pos;
		float Yaw = S.Yaw;
		const bool bCut = G.At < 0.0 || G.Long <= 0.f || G.From != S.Was || FVector::DistSquared(G.From, G.To) > FMath::Square(Jump);
		const float Since = float(At - G.At) + Left;
		if (IsFree(S))
		{
			// Whoever flies is shown where they are now and not a step later, or a fast car would drive through them. The same sum as the next step will do, see MoveFlying().
			FVector V = S.Vel;
			if (V.Z != 0. && S.Mood != ESurferMood::Ride) V.Z -= Falls * Step;
			if (S.Mood == ESurferMood::Slide && !bCut) V.Z = (G.To.Z - G.From.Z) / G.Long; // along the ground
			P += V * (bCut ? Left : Since);
			if (V.Z < 0.) P.Z = FMath::Max(P.Z, FMath::Min(S.Pos.Z, (double)Crowd.Ground(FVector2f(P.X, P.Y), S.Pos.Z)));
		}
		else if (!bCut)
		{
			// What moved them since that step, like the car or a weapon, counts at once.
			const float Share = 1.f - FMath::Clamp((FMath::Max(G.Next, Step) - Since) / G.Long, 0.f, 1.f);
			P += (G.From - G.To) * (1.f - Share);
			Yaw += FMath::FindDeltaAngleDegrees(G.ToYaw, G.FromYaw) * (1.f - Share);
		}
		G.Pos = S.Pos; G.Was = S.Was; G.Yaw = S.Yaw;
		// The picture before, for everything that smooths over time. Someone who was put somewhere else doesn't blur across the map.
		S.Was = G.bSeen && FVector::DistSquared(G.Seen, P) < FMath::Square(Jump) ? G.Seen : P;
		S.Pos = G.Seen = P;
		S.Yaw = G.SeenYaw = Yaw;
		G.bShown = G.bSeen = true;
	}
}

void FFightBeat::Hide(ACrowd& Crowd) const
{
	FInstancePool::Thinks.bShown = false; // while nothing runs, nobody says what they draw
	if (!bGlides) return;
	for (FSurfer& S : Crowd.Surfers)
	{
		FSurferGlide& G = S.Glide;
		if (!G.bShown) continue;
		G.bShown = false;
		// Should somebody have been moved while drawing, that stays.
		S.Pos = G.Pos + (S.Pos - G.Seen);
		S.Yaw = G.Yaw + (S.Yaw - G.SeenYaw);
		S.Was = G.Was;
	}
}
