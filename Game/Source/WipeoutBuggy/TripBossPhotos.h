#pragma once

#include "CoreMinimal.h"

class ARoadTrip;

/** Three photos of every boss for the scrapbook: of a fight without being hit, of a quick one, and of one where the boss was beaten at the own game. In TripBossPhotos.cpp, and data/trip_boss_photos.csv says what each wants. */
namespace TripBossPhotos
{
	enum class EShot : uint8 { Untouched, Fast, Own, Count };
	constexpr int32 Shots = int32(EShot::Count);
	struct FRow
	{
		FName Boss;
		FString Titles[Shots];
		/** What to do for the last one. */
		FString Ask;
		/** As fast as this, and this often the boss's trick or a ram while the boss is open. */
		float Seconds = 60.f;
		int32 Need = 2;
		bool bRam = false;
	};
	const TArray<FRow>& All();
	bool Has(FName Boss, EShot Shot);
	int32 Taken();
	inline int32 Most() { return All().Num() * Shots; }
	void Reload();

	/** One fight, for F1, the tests and the counts. */
	struct FFight { FName Boss, Level; float Seconds = 0.f, Hurt = 0.f; int32 Tricks = 0, Rams = 0, Got = 0; };
	const TArray<FFight>& Fights();
	/** What this fight is good for, one bit for each shot, whether the scrapbook has it or not. */
	int32 Worth(const FFight& Of);
	void Show(FName Boss, EShot Shot);
	inline bool bPhotos = true;
	/** F1: how much time the quick ones have, compared to the table. */
	inline float Slower = 1.f;
}
