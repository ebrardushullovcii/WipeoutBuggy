#include "FightBeat.h"
#include "Crowd.h"
#include "HAL/FileManager.h"
#include "InstancePool.h"
#include "MapTrick.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
	/** Nobody runs this far in one step, in cm. Whoever does was put somewhere else. */
	constexpr double Jump = 400.0;

	bool IsFree(const FSurfer& S) { return S.bDead || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::Ride; }
}

int32 FFightBeat::TurnOf(const FSurfer& S) { return S.Info->bBoss ? 0 : S.Id & (Turns - 1); }

void FFightBeat::Reset()
{
	Time = 0.0;
	for (int32 i = 0; i < Turns; ++i) { Last[i] = 0.0; DueNow[i] = 0.f; Steps[i] = 0; }
	Usual = 1.f / 60.f;
	bGlides = bAnyDue = false;
	FInstancePool::Thinks.Forget();
}

void FFightBeat::Take(float Dt)
{
	static bool bAsked = false;
	if (!bAsked)
	{
		bAsked = true;
		FParse::Value(FCommandLine::Get(), TEXT("FightBeat="), PerSecond); // for tests: -FightBeat=0 is as before
		FParse::Bool(FCommandLine::Get(), TEXT("FightSpread="), bSpread);
	}
	const float Step = PerSecond > 1.f ? 1.f / PerSecond : 0.f;
	Usual += (Dt - Usual) * 0.1f;
	Time += Dt;
	FPoolThinks& Thinks = FInstancePool::Thinks;
	// Two limits, so a rate right between them doesn't switch back and forth.
	bGlides = Step > 0.f && Usual < Step * (bGlides ? 0.97f : 0.92f);
	bAnyDue = false;
	for (int32 i = 0; i < Turns; ++i)
	{
		DueNow[i] = 0.f;
		if (!bGlides) { DueNow[i] = float(Time - Last[i]); Last[i] = Time; }
		else
		{
			// Every turn has its own moment in each step. A slow picture in between makes one longer step instead of several, and right after a change nobody gets a very short one.
			const double Off = bSpread ? double(Step) * i / Turns : 0.0;
			const double Then = (FMath::FloorToDouble((Time - Off) / Step + 0.001) * Step) + Off;
			if (Then - Last[i] > Step * 0.5) { DueNow[i] = float(Then - Last[i]); Last[i] = Then; }
		}
		if (DueNow[i] > 0.f) { bAnyDue = true; ++Steps[i]; Thinks.Next(i, DueNow[i]); }
		Thinks.Turns[i].Since = float(Time - Last[i]); Thinks.Turns[i].Before = Thinks.Turns[i].Since - Dt;
	}
	Thinks.bNow = bAnyDue && bGlides; Thinks.bShown = bGlides;
	Thinks.Who = 0;
}

void FFightBeat::Moves(FSurfer& S, float Dt, float Next) const
{
	FSurferGlide& G = S.Glide;
	G.From = S.Pos; G.FromYaw = S.Yaw;
	G.Long = Dt; G.Next = Next; G.At = Last[TurnOf(S)]; G.bNew = true;
}

void FFightBeat::End(ACrowd& Crowd) const
{
	FInstancePool::Thinks.bNow = false;
	for (FSurfer& S : Crowd.Surfers)
	{
		FSurferGlide& G = S.Glide;
		if (!G.bNew) continue;
		G.bNew = false;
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
		const float Since = float(Time - G.At), Left = float(Time - Last[TurnOf(S)]);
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
	static int32 SnapGoal = -1;
	static int32 Snapped = 0;
	if (SnapGoal < 0) { SnapGoal = 0; FParse::Value(FCommandLine::Get(), TEXT("BeatSnap="), SnapGoal); }
	if (SnapGoal > 0 && Snapped < SnapGoal && bGlides && Time > 4.0 && FApp::CanEverRender())
	{
		const FString Dir = FPaths::ProjectSavedDir() / TEXT("SpeedTests/beat-snaps");
		if (Snapped == 0) IFileManager::Get().MakeDirectory(*Dir, true);
		const FString File = FPaths::ConvertRelativePathToFull(Dir / FString::Printf(TEXT("beat_f%02d.png"), Snapped));
		FScreenshotRequest::RequestScreenshot(File, false, false);
		UE_LOG(LogTemp, Display, TEXT("FightBeat snap %02d: gliding=%d steps=%u at=%.4f left=%.4f usual_ms=%.2f"),
			Snapped, bGlides ? 1 : 0, Steps[0], Time, float(Time - Last[0]), Usual * 1000.f);
		++Snapped;
	}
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
