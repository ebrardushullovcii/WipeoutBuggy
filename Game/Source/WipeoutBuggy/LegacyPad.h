#pragma once

#include "GameSettings.h"

// DirectInput button numbers are not Xbox positions. Keep the translation independent of the OS
// so that a captured set of buttons, sticks and hat can be tested without a physical controller.
namespace LegacyPad
{
	struct FReading
	{
		uint32 Buttons = 0;
		int32 Hat = -1; // hundredths of a degree clockwise, or -1 for centred
		float X = 0, Y = 0, Z = 0, Rz = 0, Rx = 0, Ry = 0; // [-1, 1], zero at rest
		bool bHasZ = false, bHasRz = false, bHasRx = false, bHasRy = false;
	};

	struct FState
	{
		enum
		{
			South, East, West, North, L1, R1, L2, R2, View, Menu, L3, R3,
			Up, Right, Down, Left, StickLeft, StickRight, StickUp, StickDown,
			LookLeft, LookRight, LookUp, LookDown, Count
		};
		bool DownNow[Count] = {};
		float Axes[6] = {};
	};

	inline EPadStyle Detect(uint32 Vendor, uint32 Product)
	{
		if (Vendor == 0x054c && (Product == 0x05c4 || Product == 0x09cc || Product == 0x0ba0 || Product == 0x0ce6 || Product == 0x0df2)) return EPadStyle::PlayStation;
		if (Vendor == 0x057e && Product == 0x2009) return EPadStyle::Switch;
		return EPadStyle::Positions;
	}

	inline FState Translate(const FReading& R, EPadStyle Kind)
	{
		FState S;
		// DualShock 4 and DualSense report square first. The Pro Controller in simple HID
		// mode reports B, A, Y, X. Many older USB pads report the same four positions.
		const bool Sony = Kind == EPadStyle::PlayStation;
		const int32 SonyOrder[] = { 1, 2, 0, 3, 4, 5, 6, 7, 8, 9, 10, 11 };
		for (int32 I = 0; I < 12; ++I) S.DownNow[I] = (R.Buttons & (1u << (Sony ? SonyOrder[I] : I))) != 0;
		if (R.Hat >= 0 && R.Hat < 36000)
		{
			const int32 Dir = ((R.Hat + 2250) / 4500) % 8;
			S.DownNow[FState::Up] = Dir == 7 || Dir <= 1;
			S.DownNow[FState::Right] = Dir >= 1 && Dir <= 3;
			S.DownNow[FState::Down] = Dir >= 3 && Dir <= 5;
			S.DownNow[FState::Left] = Dir >= 5 && Dir <= 7;
		}
		const auto Stick = [](float V) { return FMath::Abs(V) < .035f ? 0.f : FMath::Clamp(V, -1.f, 1.f); };
		S.Axes[0] = Stick(R.X);
		S.Axes[1] = Stick(-R.Y);
		S.Axes[2] = Stick(R.bHasZ && R.bHasRz ? R.Z : R.bHasRx ? R.Rx : 0.f);
		S.Axes[3] = Stick(-(R.bHasZ && R.bHasRz ? R.Rz : R.bHasRy ? R.Ry : 0.f));
		// Don't treat an absent or centred stick axis on a generic pad as half throttle.
		// DualSense over USB and Bluetooth reports analog L2/R2 on Rx/Ry (-1 at rest, +1 full pull);
		// if a driver leaves them at rest while reporting the digital trigger bits, fall back to those.
		const float L2 = Sony && R.bHasRx ? (R.Rx + 1.f) * .5f : 0.f;
		const float R2 = Sony && R.bHasRy ? (R.Ry + 1.f) * .5f : 0.f;
		S.Axes[4] = L2 > .02f ? L2 : float(S.DownNow[FState::L2]);
		S.Axes[5] = R2 > .02f ? R2 : float(S.DownNow[FState::R2]);
		for (int32 I = 0; I < 2; ++I)
		{
			S.DownNow[FState::L2 + I] |= S.Axes[4 + I] > .12f;
			const int32 Start = FState::StickLeft + 4*I;
			S.DownNow[Start] = S.Axes[I*2] < -.55f;
			S.DownNow[Start+1] = S.Axes[I*2] > .55f;
			S.DownNow[Start+2] = S.Axes[I*2+1] > .55f;
			S.DownNow[Start+3] = S.Axes[I*2+1] < -.55f;
		}
		return S;
	}

	// After a device-change event, Windows HID/Bluetooth may take a moment to expose a waking pad.
	// Scan right away, then retry at 0.5, 1.5 and 4 s while no pad is open, then stay quiet.
	struct FScanRetry
	{
		static constexpr int32 Tries = 4;
		static constexpr double Delays[Tries] = { 0.0, 0.5, 1.5, 4.0 };
		double Since = 0.0;
		int32 Step = Tries;

		void Arm(double Now) { Since = Now; Step = 0; }
		void Clear() { Step = Tries; }
		bool Pending() const { return Step < Tries; }
		bool Consume(double Now)
		{
			if (Step >= Tries || Now < Since + Delays[Step]) return false;
			++Step;
			return true;
		}
	};

#if PLATFORM_WINDOWS && !defined(WB_HARNESS)
	void Tick();
	void Shutdown();
#endif
}
