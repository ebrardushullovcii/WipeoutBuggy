#pragma once

#include "CoreMinimal.h"
#include "PropArt.h"

/**
 * King Kelvin in the airport's security line. The gate beeps, so he takes off his crown, then his cape, then another crown, and still it beeps. Drive into him and he goes over, and starts again from the top.
 * Only to look at: he stops nobody, and surfers walk past him. His models are in art/map-airport/airport-king, his place is in data/map_zones.csv. AirportTrick.cpp runs him.
 */
class FAirportKing
{
public:
	/** F1, the airport's page. */
	static inline bool bOn = true;
	/** Beyond this nobody sees him, so nothing about him is worked out, in metres. */
	static constexpr float Seen = 170.f;
	/** The gate only beeps at him while the car is this close, in metres. Farther away it would beep all round long, 60 m from the tank. F1. */
	static inline float Hear = 30.f;

	/** What there is to hear, and where. */
	enum class ESound : uint8 { None, Beep, Bonk };

	void Begin(const FVector& InAt, float InYaw) { At = InAt; Yaw = InYaw; bThere = true; Clock = 0.f; bDown = false; }
	void Reset() { Clock = Rest = 0.f; bNear = bDown = bKnock = bWasIn = false; Beeps = 0; Memo = GateMemo = TableMemo = FPropMemo(); }
	/** bFree: nobody has built there. */
	ESound Step(float Dt, const FVector& Eye, const FVector& Car, TFunctionRef<bool()> Free);
	void Draw(FPropArt& Art);
	/** By hand: over he goes. */
	void Knock() { bKnock = true; }
	FVector Where() const { return At + FVector(0, 0, 250); }

private:
	/** A place beside him: metres to his left and to his front. */
	FVector Beside(float Left, float Front) const { return At + FRotator(0, Yaw, 0).RotateVector(FVector(-Left, Front, 0) * 100.); }
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, Clock = 0.f, Rest = 0.f;
	int32 Beeps = 0;
	bool bThere = false, bNear = false, bDown = false, bKnock = false, bWasIn = false;
	FPropMemo Memo, GateMemo, TableMemo;
};
