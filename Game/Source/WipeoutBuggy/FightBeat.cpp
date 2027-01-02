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

void FFightBeat::Reset()
{
	Left = 0.f;
	RealLeft = 0.f;
	SimStep = 1.f / 60.f;
	At = 0.0;
	Usual = 1.f / 60.f;
	Steps = 0;
	bGlides = false;
	FPoolThinks& Thinks = FInstancePool::Thinks;
	++Thinks.Count;
	Thinks.bNow = Thinks.bShown = false;
	Thinks.Long = Thinks.Since = Thinks.Before = 0.f;
}

float FFightBeat::Take(float Dt, float RealDt)
{
	static bool bAsked = false;
	if (!bAsked)
	{
		bAsked = true;
		FParse::Value(FCommandLine::Get(), TEXT("FightBeat="), PerSecond); // for tests: -FightBeat=0 is as before
	}
	const float Step = PerSecond > 1.f ? 1.f / PerSecond : 0.f;
	// Track undilated display frame rate so slow-mo at 60 fps never trips gliding and fast-forward at 120 fps stays at 60 Hz.
	const float Wall = RealDt > 0.f ? RealDt : Dt;
	Usual += (FMath::Min(Wall, 0.034f) - Usual) * 0.1f;
	FPoolThinks& Thinks = FInstancePool::Thinks;
	// Two limits, so a rate right between them doesn't switch back and forth.
	const bool bWant = Step > 0.f && Usual < Step * (bGlides ? 0.97f : 0.92f);
	if (!bWant)
	{
		const float All = Dt + Left;
		Left = 0.f; RealLeft = 0.f; SimStep = Step > 0.f ? Step : 1.f / 60.f; bGlides = false; At += All;
		++Steps;
		++Thinks.Count; Thinks.bNow = Thinks.bShown = false;
		return All;
	}
	bGlides = true;
	const float Scale = Wall > 1e-6f ? FMath::Clamp(Dt / Wall, 0.01f, 10.f) : 1.f;
	SimStep = Step * Scale;
	RealLeft = FMath::Min(RealLeft + Wall, 0.05f);
	Left = FMath::Min(Left + Dt, 0.05f * FMath::Max(Scale, 1.f));
	// A slow picture in between makes one longer step instead of several.
	const float RealNow = FMath::FloorToFloat(RealLeft / Step + 0.001f) * Step;
	float Now = 0.f;
	if (RealNow > 0.f)
	{
		const float Share = RealLeft > 1e-6f ? FMath::Clamp(RealNow / RealLeft, 0.f, 1.f) : 1.f;
		Now = Left * Share;
		Left = FMath::Max(Left - Now, 0.f);
		RealLeft = FMath::Max(RealLeft - RealNow, 0.f);
		At += Now;
		++Steps;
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
	const float Step = PerSecond > 1.f ? 1.f / PerSecond : 0.f, GlideStep = SimStep > 0.f ? SimStep : Step, Falls = 1500.f * FMapTrick::Falls();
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
			if (V.Z != 0. && S.Mood != ESurferMood::Ride) V.Z -= Falls * GlideStep;
			if (S.Mood == ESurferMood::Slide && !bCut) V.Z = (G.To.Z - G.From.Z) / G.Long; // along the ground
			P += V * (bCut ? Left : Since);
			if (V.Z < 0.) P.Z = FMath::Max(P.Z, FMath::Min(S.Pos.Z, (double)Crowd.Ground(FVector2f(P.X, P.Y), S.Pos.Z)));
		}
		else if (!bCut)
		{
			// What moved them since that step, like the car or a weapon, counts at once.
			const float Share = 1.f - FMath::Clamp((FMath::Max(G.Next, GlideStep) - Since) / G.Long, 0.f, 1.f);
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
	if (SnapGoal > 0 && Snapped < SnapGoal && bGlides && At > 4.0 && FApp::CanEverRender())
	{
		const FString Dir = FPaths::ProjectSavedDir() / TEXT("SpeedTests/beat-snaps");
		if (Snapped == 0) IFileManager::Get().MakeDirectory(*Dir, true);
		const FString File = FPaths::ConvertRelativePathToFull(Dir / FString::Printf(TEXT("beat_f%02d.png"), Snapped));
		FScreenshotRequest::RequestScreenshot(File, false, false);
		UE_LOG(LogTemp, Display, TEXT("FightBeat snap %02d: gliding=%d steps=%u at=%.4f left=%.4f usual_ms=%.2f"),
			Snapped, bGlides ? 1 : 0, Steps, At, Left, Usual * 1000.f);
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
