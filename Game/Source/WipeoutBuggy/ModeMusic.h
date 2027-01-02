#pragma once

#include "CoreMinimal.h"

/** The songs of Tower Defense and Road Trip. Every one was made with the code in art/sound/source (tide.py, trip.py, trip_lands.py) and has the same five layers, length and beat as the maps' music, so the game plays them alike.
    They only play together with the maps' pieces that were made with code too. */
struct FModeMusic
{
	static constexpr int32 First = 100, Pieces = 17;
	/** TripCoast and the eight behind it are Road Trip's lands, in the order of Lands(). */
	enum EPiece : int32 { Tide = First, TideB, TideKing, Trip, TripB, TripLast, TripCoast };
	static const TArray<FName>& Lands();

	/** The songs of a wave take turns: the mode's first, the place's first, the mode's second, the place's second. The king brings his own. */
	static int32 TidePiece(FName Place, int32 Wave, bool bKing);
	/** The same for a land: its own song, a road song, the map's piece, the other road song. Turn starts at 1. */
	static int32 TripPiece(FName Land, int32 Turn, bool bLast);

	// ---- what MapMusic asks
	static bool IsPiece(int32 Piece) { return Piece >= First && Piece < First + Pieces; }
	static FName Layer(int32 Piece, int32 Which);
	static bool Has(FName Sound);
	/** What plays while a song isn't imported yet. */
	static int32 Instead(int32 Piece);

	/** The tunes around the fights, or the main game's while they aren't imported yet. */
	enum class ETune : uint8 { TideBuild, TideWin, TideLose, TripGarage, TripWin, TripLose };
	static FName Tune(ETune Which);

	// ---- from the F1 menu. 0 takes turns
	static inline int32 OnlyTide = 0, OnlyTrip = 0;
	/** How often a song goes round before the next one comes, while the car stays in one land. */
	static inline float TripRounds = 2.f;
	/** Tower Defense: a wave brings the next part of its song. Otherwise every wave starts at the beginning. */
	static inline bool bGoesOn = true;
	/** A song has six parts of twelve seconds. Where it goes on when it stopped after this many: with the next part, or with the same one if that had only just begun. */
	static float GoesOnAt(float Played);
};
