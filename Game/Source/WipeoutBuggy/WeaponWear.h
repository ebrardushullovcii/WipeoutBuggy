#pragma once

#include "RoundGame.h"
#include "WeaponMerge.h"

/** For merged weapons that put something on surfers: a tutu, or a whole racing car. The piece follows the clip of its own file, so it only fits while they play that one. */
class FWearAct : public FMergeAct
{
protected:
	/** Call it in Draw(). Without the clip in ESurferClip (see WeaponClips) it shows nothing. The closest ones to the car get theirs first.
	 *  Enemies with bones of their own only get something if there is a piece for each of them: Others is its name without the enemy's own at the end, OthersClip its clip. */
	void Wear(FName Piece, ESurferClip OnClip, FName ClipName, int32 Most, const TCHAR* Others = nullptr, FName OthersClip = NAME_None) const
	{
		if (OnClip == ESurferClip::Num) return;
		TArray<TPair<float, const FSurfer*>> All;
		const FVector C = CarAt();
		for (const FSurfer& S : Crowd().Surfers) if (S.Clip == OnClip && (S.Kind == 0 || Others)) All.Add({ float(FVector::DistSquared(S.Pos, C)), &S });
		if (All.Num() > Most) All.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		for (int32 i = 0; i < FMath::Min(All.Num(), Most); ++i)
		{
			// The same place and turn as in ACrowd::Draw.
			const FSurfer& S = *All[i].Value;
			Put(S.Kind ? FName(*(FString(Others) + S.Info->Name.ToString())) : Piece, FTransform(FPropArt::Facing(S.Yaw + (S.Mood == ESurferMood::Fly ? S.Spin * 0.35f : 0.f)), S.Pos, FVector(S.Size)), S.Kind ? OthersClip : ClipName, S.ClipTime);
		}
	}
};
