#pragma once

#include "CoreMinimal.h"

class APlayerController;

/**
 * Shared short-pulse gamepad rumble for rounds and races (PC and phones).
 * Uses Unreal's dynamic force feedback for XInput / iOS / macOS pads, and mirrors
 * to LegacyPad's direct USB DualSense HID path when no XInput wrapper is active.
 */
namespace PadRumble
{
	enum class EKind : uint8 { Hit, Landing, Crash, ItemHit, Boost, Count };

	struct FSpec
	{
		float Seconds = 0.12f;
		bool bLL = true, bLS = false, bRL = true, bRS = false;
		float LeftScale = 1.f, RightScale = 1.f;
	};

	struct FState
	{
		EKind LastKind = EKind::Hit;
		float LastLevel = 0.f, LastLeft = 0.f, LastRight = 0.f, LastSeconds = 0.f;
		float Remaining = 0.f;
		bool bActive = false;
		int32 Pulses = 0, Stops = 0;
		uint64 ActiveHandle = 0;
	};

	/** Shipping defaults for each event strength (0..1), editable live in F1 ("Gamepad rumble"). */
	inline float Strengths[(int32)EKind::Count] = { 0.55f, 1.00f, 0.90f, 0.75f, 0.22f };

	const FSpec& Spec(EKind Kind);
	float Strength(EKind Kind);
	void SetStrength(EKind Kind, float Value);

	/** Fire a short event pulse if the player is on a gamepad and both vibration and the event strength are above zero. */
	void Pulse(APlayerController* PC, bool bPad, EKind Kind, float Scale = 1.f);

	/** Immediately stop all motors (pause, leave, focus loss, unplug, quit). */
	void Stop(APlayerController* PC = nullptr);

	/** Advance the active pulse timer so state stays accurate between events. */
	void Tick(float Dt);

	const FState& State();
	void ResetState();
}
