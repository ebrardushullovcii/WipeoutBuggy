// The push on the run-up to a race's jumps, for cars that would fall short.
#include "RaceRunUp.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "RaceDirector.h"
#include "RaceRival.h"
#include "RaceTrack.h"

float FRaceRunUp::Help = 1.f;

namespace
{
	/** How long the run-up is, in metres, and how hard it pushes there, in m/s2. The most is for a car that somebody has just knocked back. */
	constexpr float RunUp = 45.f, Gently = 2.5f, Most = 9.f;
	/** How far behind the gap the car should come down, in metres. */
	constexpr float Spare = 3.f;
}

float FRaceRunUp::Needed(const ARaceTrack& Track, int32 Jump, float Gravity)
{
	const float Lip = Track.Lips[Jump], Far = Track.Gaps[Jump] + Spare;
	const FVector Edge = Track.At(Lip - 0.5f), Before = Track.At(Lip - 3.5f);
	const float Climb = float((Edge.Z - Before.Z) / FMath::Max(FVector::Dist2D(Edge, Before), 1.));
	const float Drop = float(Edge.Z - Track.At(Lip + Far).Z) / 100.f;
	// Where a throw comes down: Drop + Far * Climb = Gravity / 2 * (Far / speed over ground)^2.
	const float Room = FMath::Max(Drop + Far * Climb, 0.5f);
	const float Flat = Far * FMath::Sqrt(Gravity / (2.f * Room));
	return FMath::Min(Flat, 30.f) * FMath::Sqrt(1.f + Climb * Climb);
}

void FRaceRunUp::Push(const ARaceDirector& Race, float Dt)
{
	const ARaceTrack* Track = Race.GetTrack();
	if (!Track || Help <= 0.f || Dt <= 0.f || Race.GetPhase() != ERacePhase::Race) return;
	for (const FRacer& X : Race.GetRacers())
	{
		if (X.Fall > 0.f || X.Down > 0.f || X.Spot.Cut >= 0 || X.State().GroundedWheels < 2 || X.State().bSpinning) continue;
		const float Gas = X.Rival ? X.Rival->Input.Throttle : X.Car ? X.Car->AppliedInput().Throttle : 0.f;
		if (Gas < 0.5f) continue;
		for (int32 i = 0; i < Track->Lips.Num(); ++i)
		{
			const float Left = Track->Lips[i] - X.Spot.S;
			if (Left < -0.5f || Left > RunUp) continue;
			// Along the road, so a car that drives across it or backwards isn't dragged to the edge.
			const FVector Ahead = (Track->At(X.Spot.S + 2.f) - Track->At(X.Spot.S)).GetSafeNormal();
			const float Speed = float(X.Vel | Ahead) / 100.f;
			if (Speed < 3.f || Speed < X.Vel.Size() / 100.f * 0.85f) continue;
			const float Gravity = X.Rival || !X.Car ? 9.81f : X.Car->Tuning().Gravity;
			const float Goal = Needed(*Track, i, Gravity) * Help;
			const float Now = FMath::Sqrt(FMath::Max(Goal * Goal - 2.f * Gently * FMath::Max(Left, 0.f), 0.f));
			if (Speed >= Now) continue;
			const FVector More = Ahead * FMath::Min((Now - Speed) * 100.f, Most * 100.f * Dt);
			if (X.Rival) X.Rival->Knock(More); else if (X.Car) X.Car->Knock(More);
		}
	}
}
