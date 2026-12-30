#pragma once

/**
 * The rolling plane of Final Boarding Call without anything from Unreal, so that art/race-airport/source/plane_code.py can test it on its own.
 * Metres, seconds and m/s. Stations count along the race road, everything about the plane from the middle of its tail: X to the nose, Y to the right, Z up from the runway.
 */
#include <cmath>

namespace RacePlane
{
	/** Where the track says it starts, from art/race-airport/source/route.py. The runway is straight and level from there on. */
	constexpr float Call = 2106.85f, Length = 2468.85f;
	/** Without rolling it stands this far behind the last line, and the race ends at the line as in every other race. */
	constexpr float ParkedAfter = 4.f;
	/** At the latest here the door closes, however fast it rolls. */
	constexpr float LastTail = Length - 12.f;

	/** The ramp, the hold behind it, how high its floor is, and half its width in there. */
	constexpr float Ramp = 14.f, Hold = 46.f, Floor = 2.f, Half = 6.8f;

	inline float Clamp01(float V) { return V < 0.f ? 0.f : V > 1.f ? 1.f : V; }
	inline float Smooth(float V) { V = Clamp01(V); return V * V * (3.f - 2.f * V); }
	/** Half the width of the floor and its height, X metres behind the tail. */
	inline float HalfAt(float X) { return 10.f - (10.f - Half) * Smooth(X / Ramp); }
	inline float FloorAt(float X) { return .03f + (Floor - .03f) * Clamp01(X / Ramp); }
	inline float WallAt(float X) { return std::fmin(3.f, .25f + X * .22f); }

	/** What the F1 menu can change. */
	struct FNumbers
	{
		float Head = 100.f;  // how far past the call it waits
		float Roll = 7.f;    // how fast it rolls
		float Go = 2.5f;     // how quickly it gets there, m/s2
		float Door = 37.1f;  // seconds from the call until the door closes
		float Lift = 4.f;    // m/s2 from then on
		float Grace = 30.f;  // at most this many extra seconds to catch the plane
	};

	/** What it does right now. */
	struct FState
	{
		/** Seconds since the call and since the door closed. Below zero: not yet. */
		float Rolling = -1.f, Away = -1.f;
		float Tail = Length + ParkedAfter, Speed = 0.f, High = 0.f, Climb = 0.f;
		float Window = 0.f, Extra = 0.f; // usual boarding time and how much longer the player needs

		bool IsRolling() const { return Rolling >= 0.f; }
		bool IsShut() const { return Away >= 0.f; }

		/** Measure once at the player's usual pace. Braking or crashing during the chase can't hold the plane up. */
		void Start(float MetresToCall, float UsualSpeed, float AverageSpeed, const FNumbers& N)
		{
			Rolling = 0.f;
			Window = LeftFor(N);
			// A fast jump or a boost just before the call isn't a speed the car can keep up.
			// Use the race average as a ceiling, but don't let an earlier stop drag it arbitrarily low.
			const float Pace = std::fmax(1.f, std::fmax(.7f * UsualSpeed, std::fmin(UsualSpeed, AverageSpeed)));
			// Give back the approach if a rival got here first. Leave a quarter of the usual
			// boarding time to spare on the runway (about 9 seconds, or 7 with faster cars).
			const float Runway = Tail + Rolled(Window, N) - Call;
			Extra = std::fmax(MetresToCall, 0.f) / Pace + std::fmax(Runway / Pace - .75f * Window, 0.f);
		}

		/** Roll from the first call over the same stretch of runway. Extending only the timer
		 * would still shut the door early when the plane runs out of road. */
		FNumbers Chase(FNumbers N) const
		{
			if (Window > 0.f && Extra > 0.f && N.Grace > 0.f)
			{
				const float Rate = Window / (Window + std::fmin(Extra, N.Grace));
				N.Roll *= Rate;
				N.Go *= Rate * Rate;
				N.Door /= Rate;
			}
			return N;
		}

		void Step(float Dt, const FNumbers& N)
		{
			if (!IsRolling()) return;
			Rolling += Dt;
			if (!IsShut())
			{
				const float Was = Speed, Most = N.Go * Dt;
				Speed += std::fmin(std::fmax(N.Roll - Speed, -Most), Most);
				Tail += (Was + Speed) * .5f * Dt;
				if (Rolling >= N.Door || Tail >= LastTail) Away = 0.f;
				return;
			}
			Away += Dt;
			const float Was = Speed, Below = High;
			Speed = std::fmin(Speed + N.Lift * Dt, 45.f);
			Tail += (Was + Speed) * .5f * Dt;
			// Off the ground in the first second, over the hill at the end of the runway in the sixth, and level at 300 m.
			High = 300.f * Smooth(Away / 24.f);
			Climb = Dt > 0.f ? (High - Below) / Dt : 0.f;
		}

		/** How far it rolls in the next T seconds. As in Step: it gets to its rolling speed and keeps it. */
		float Rolled(float T, const FNumbers& N) const
		{
			const float Gets = N.Go > 0.f ? std::fabs(N.Roll - Speed) / N.Go : 0.f, Push = Gets > 0.f ? (N.Roll - Speed) / Gets : 0.f;
			return T < Gets ? (Speed + Push * T * .5f) * T : (Speed + N.Roll) * .5f * Gets + N.Roll * (T - Gets);
		}

		/** Seconds until the door closes: by the clock or at the end of the runway, whichever comes first. The warning, the menu and the rivals all go by this. */
		float LeftFor(const FNumbers& N) const
		{
			if (!IsRolling() || IsShut()) return 0.f;
			const float Runway = LastTail - Tail, Gets = N.Go > 0.f ? std::fabs(N.Roll - Speed) / N.Go : 0.f, Push = Gets > 0.f ? (N.Roll - Speed) / Gets : 0.f;
			float Left = N.Door - Rolling;
			if (Rolled(Left, N) > Runway)
			{
				if (Rolled(Gets, N) < Runway) Left = Gets + (Runway - Rolled(Gets, N)) / N.Roll;
				else Left = std::fabs(Push) > 1e-3f ? (std::sqrt(std::fmax(Speed * Speed + 2.f * Push * Runway, 0.f)) - Speed) / Push : Runway / std::fmax(Speed, .01f);
			}
			return std::fmax(Left, 0.f);
		}

		/**
		 * How fast somebody at station S has to drive from now on to be at the door Spare seconds before it closes.
		 * Zero while it waits, once it's shut and for whoever is there already. Very much if there's no time left.
		 */
		float SpeedFor(float S, float Spare, const FNumbers& N) const
		{
			if (!IsRolling() || IsShut() || S >= Tail) return 0.f;
			const float Left = LeftFor(N) - Spare;
			return Left > .05f ? (Tail + Rolled(Left, N) - S) / Left : 1000.f;
		}
	};

	/** Seats in the order of arrival: the first one goes all the way to the front. */
	constexpr int Seats = 8;
	inline float SeatX(int Seat) { return 42.5f - 7.f * float(Seat / 2 % 4); }
	inline float SeatY(int Seat) { return Seat % 2 ? 3.3f : -3.3f; }

	/** What cars bump into. Turned by Yaw and then Pitch, in radians: a positive yaw turns the front to the right, a positive pitch lifts it. */
	enum class EPart { Slope, Cabin, Wall, Unseen };
	struct FBox { EPart Part; float X, Y, Z, HalfX, HalfY, HalfZ, Yaw, Pitch; };

	template <class TDo> void Boxes(TDo Do)
	{
		constexpr float Thin = .1f;
		const float Pitch = std::atan2(Floor - .03f, Ramp), Along = std::sqrt(Ramp * Ramp + (Floor - .03f) * (Floor - .03f));
		for (int i = 0; i < 4; ++i)
		{
			const float A = Ramp * i / 4.f, B = Ramp * (i + 1) / 4.f, M = (A + B) * .5f;
			// The top of the box is the floor, so its middle lies half its thickness below, at a right angle to it.
			Do(FBox{ EPart::Slope, M + std::sin(Pitch) * Thin, 0.f, FloorAt(M) - std::cos(Pitch) * Thin, Along / 8.f, HalfAt(A), Thin, 0.f, Pitch });
			// No walls at the very end: a car that hits one with its nose has to be over the line by then, or the wall would push it along in front of the finish.
			for (int k = i ? -1 : 2; k <= 1; k += 2)
			{
				const float Tall = WallAt(B), Dx = B - A, Dy = HalfAt(B) - HalfAt(A), Yaw = std::atan2(Dy, Dx), Out = .3f;
				Do(FBox{ EPart::Wall, M, k * ((HalfAt(A) + HalfAt(B)) * .5f + Out), FloorAt(M) + Tall * .5f, std::sqrt(Dx * Dx + Dy * Dy) * .5f, Out, Tall * .5f, k * Yaw, 0.f });
			}
		}
		const float M = (Ramp + Hold) * .5f, H = (Hold - Ramp) * .5f;
		Do(FBox{ EPart::Cabin, M + .5f, 0.f, Floor - Thin, H + .5f, Half + .5f, Thin, 0.f, 0.f });
		for (int k = -1; k <= 1; k += 2)
		{
			Do(FBox{ EPart::Wall, M, k * (Half + .4f), Floor + 1.5f, H, .3f, 1.5f, 0.f, 0.f });
			Do(FBox{ EPart::Unseen, M, k * (Half + .6f), Floor + 6.f, H, .3f, 3.f, 0.f, 0.f }); // only the camera stops there, so nobody looks at the plane from outside while they are in it
		}
		Do(FBox{ EPart::Wall, Hold + .5f, 0.f, Floor + 3.5f, .4f, Half + .5f, 3.5f, 0.f, 0.f }); // the net
	}
}
