#pragma once

// Two people in one game of tower defense: what each of them may do, and the whole game as bytes, for the other computer.
// Both computers play the same game and only send each other orders, see docs/tower-defense-together.md. Plain C++, no Unreal.
#include "TideDefense.h"
#include <cstdint>

namespace Tide
{
	/** How much stronger surfers are when two play. Two cars and two heads are worth that much, counted with harness/tide/pair.cpp. */
	inline float ForTwo = 1.25f;
	inline float Together(int Seats) { return Seats > 1 ? ForTwo : 1.f; }

	/** Everything a player can do to a game. Towers go by the place they stand on, because their number changes when the other one builds. */
	struct Order
	{
		enum Kind : uint8_t { None, Build, Upgrade, Plan, Aim, Sell, Fuse, Ascend, Use, Backwash, Hire, Go, Steer, Park, Take, Talent, Send, Endless, Tune, Join, Leave,
			/** These belong to the clock and not to the rules. Whoever keeps the clock does them, and Obey doesn't know them. */
			Pause, Speed, Undo, Orders };
		Kind What = None;
		int A = 0, B = 0;
		Point At, To;
		/** Only for Tune. */
		std::vector<float> Numbers;
	};
	/** Does it. What comes back is what the game's own function says, or -1 if it didn't work. Seat is who asks for it. */
	int Obey(Match& G, const Order& O, int Seat);
	/** Whether it can be taken back before the wave begins. */
	bool Undoes(const Order& O);
	/** The tower that stands exactly here, or -1. */
	int Standing(const Match& G, Point P);
	std::vector<float> Numbers(const Rules& R);
	Rules FromNumbers(const std::vector<float>& N);

	/** A whole game as bytes, the same on every kind of computer. Without shots and splashes, which nobody misses. */
	struct Snapshot
	{
		static std::vector<uint8_t> Take(const Match& G);
		/** False and G as it was, if these bytes are no game. */
		static bool Put(Match& G, const std::vector<uint8_t>& Bytes);
		/** One number for all of it: two games with the same number are the same game. */
		static uint32_t Sum(const Match& G);
		/** Drives a car on from where G has it, one step for each of these orders to steer, and writes only where it gets to. Nobody is hit. */
		static void Foresee(const Match& G, Structure& Car, int Seat, const std::vector<Order>& Hands);
	private:
		struct Inside;
	};
}
