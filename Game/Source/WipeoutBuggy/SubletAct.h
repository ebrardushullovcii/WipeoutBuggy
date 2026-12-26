#pragma once

#include "CoreMinimal.h"

/** What the F1 menu can change about Sublet, and what test drives want to know. */
struct FSublet
{
	/** In percent of what his tier gives: how far he goes from home, how fast he walks, and how long he follows you. */
	static inline float Lease = 100.f, Pace = 100.f, Keys = 100.f;
	/** In endless, the hotel may still be the visible building after buying Worldwide Shipping. */
	static inline bool bShipWithHotel = true;
	/** A line along his way, and a circle as far as he goes. */
	static inline bool bWay = false;
	/** Off: his feet go where the move has them, also on a slope. */
	static inline bool bFeet = true;
	/** The move that the F1 menu plays, in the order of SubletAct.cpp. */
	static inline int32 Move = 0;
	static TArray<FString> Moves();
	/** Half as wide as what he stands on at home, in cm. */
	static constexpr float Foot = 520.f;
	/** Metres walked, how often he followed you, and guests in his hotel. */
	static inline float Walked = 0.f;
	static inline int32 Follows = 0, Guests = 0;
};
