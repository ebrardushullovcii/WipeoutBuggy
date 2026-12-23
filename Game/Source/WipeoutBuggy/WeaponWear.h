#pragma once

#include "RoundGame.h"
#include "WeaponMerge.h"

/** For merged weapons that put something on surfers: a tutu, or a whole racing car. The piece follows the clip of its own file, so it only fits while they play that one. */
class FWearAct : public FMergeAct
{
protected:
	/** Call it in Draw(). Without the clip in ESurferClip (see WeaponClips) it shows nothing. The closest ones to the car get theirs first. */
	void Wear(FName Piece, ESurferClip OnClip, FName ClipName, int32 Most) const
	{
		if (OnClip == ESurferClip::Num) return;
		TArray<TPair<float, const FSurfer*>> All;
		const FVector C = CarAt();
		// The other kinds of enemies have bones of their own.
		for (const FSurfer& S : Crowd().Surfers) if (S.Clip == OnClip && S.Kind == 0) All.Add({ float(FVector::DistSquared(S.Pos, C)), &S });
		if (All.Num() > Most) All.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		for (int32 i = 0; i < FMath::Min(All.Num(), Most); ++i)
		{
			// The same place and turn as in ACrowd::Draw.
			const FSurfer& S = *All[i].Value;
			Put(Piece, FTransform(FPropArt::Facing(S.Yaw + (S.Mood == ESurferMood::Fly ? S.Spin * 0.35f : 0.f)), S.Pos, FVector(S.Size)), ClipName, S.ClipTime);
		}
	}
};
