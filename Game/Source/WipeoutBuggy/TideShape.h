#pragma once

// How high the overhead game's islands are. No Unreal in here, so the counting tools can draw them too. All heights are metres above the flat board.
#include "TideIslands.h"

namespace Tide
{
	/** A place the land between the roads follows. */
	struct Hill { Point At; float High; };
	struct Relief
	{
		/** For every road, how high it lies at each of its corners. */
		std::vector<std::vector<float>> Corners;
		std::vector<Hill> Tops;
		/** 6 makes terraces with walls between them, 3 makes soft slopes. */
		float Steps = 6;
		/** Every road starts on a pier instead of a beach. */
		bool bPiers = false;
	};
	extern const Relief (&Reliefs)[Places];
	Relief& DrawnRelief();

	/** One island with its roads laid out and its heights worked out. */
	struct Shape
	{
		static constexpr float Metre = .12f; // metres in one unit of the board
		std::vector<Trail> Roads;
		/** For every road, one value for each metre. */
		std::vector<std::vector<float>> Climb;
		std::vector<std::vector<char>> Bridge;
		std::vector<Hill> Pegs;
		float Steps = 6;
		void Lay(int Map);
		/** The height of the road close to a place. Where roads meet, it flows from one into the other. */
		float Way(Point P) const;
		/** The height of the land between the roads, and the bridge at a place on a road. */
		float Land(Point P) const;
		float ClimbAt(int Road, float Metres) const;
		bool BridgeAt(int Road, float Metres) const;
	};
	/** Metres from a place to the closest water that belongs to the island, and below 0 in it. */
	float ToPool(int Map, Point P);
}
