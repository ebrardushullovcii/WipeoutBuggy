#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FKey;
namespace Sign { class FPainter; }

/** The pages of Road Trip besides driving: the garage before a trip, with the challenges and records. ARoadTrip holds one as Pages. The painting is in TripScreens.cpp too. */
struct FTripPages
{
	enum EPage : uint8 { Cars, Drivers, Weapons, Shop, Goals, Records, Count };

	/** Set by the menu: the next trip opens with the garage. Whoever restarts goes straight back on the road. */
	static inline bool bFirst = false;

	bool IsOpen() const { return bOpen; }
	void Open(ARoadTrip& Trip, EPage At = Cars);
	/** True when the page took the key. */
	bool Press(ARoadTrip& Trip, const FKey& Key);
	void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) const;

	/** The cards on the table, and what the car carries: these two are for the screen while driving. */
	static void Cards(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H);
	static void Carried(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H, bool bAll);
	/** The pause and the end of a trip. */
	static void Stop(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H);

private:
	void Turn(int32 Way);
	int32 Many() const;
	int32 Columns() const;
	void Drive(ARoadTrip& Trip);

	EPage Page = Cars;
	int32 Selected = 0;
	bool bOpen = false;
};
