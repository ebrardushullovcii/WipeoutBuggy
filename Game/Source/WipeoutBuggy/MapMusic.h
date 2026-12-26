#pragma once

#include "CoreMinimal.h"

/** Which battle music and which background sound belong to a map or a race. The names are the ones of art/sound/sounds.csv. */
struct FMapMusic
{
	static constexpr int32 Pieces = 18, Layers = 5, NewerMaps = 5;
	/** Each map has two pieces and starts with its first. The other one plays in every second wave, and the last wave is always the first piece. */
	static int32 PieceFor(FName Map, int32 Wave, bool bLast);
	/** What plays while a piece isn't imported yet: for a new song the piece it replaces, on the newer maps the one they borrowed before they had their own, everywhere else the coast's. */
	static int32 Instead(FName Map, int32 Piece);
	/** The five layers of a piece from the calm one to the boss's. All pieces have the same length, tempo and loudness. */
	static FName Layer(int32 Piece, int32 Which);
	/** What you hear under everything. */
	static FName Surroundings(FName Map);
	static const TArray<FName>& AllSurroundings();
	/** What plays in the menus and after a race: the new song, or the earlier one while F1 asks for it or the new one isn't imported. */
	static FName Title();
	static const TArray<FName>& Titles();
	/** False for music and backgrounds of other maps, so nobody loads them for nothing. */
	static bool IsFor(FName Sound, FName Map);

	// ---- from the F1 menu
	/** 0 is the map's own, then the pieces in their order. */
	static inline int32 OnlyPiece = 0;
	static inline bool bSecondPiece = true;
	/** The ship, the corn field, the airport, the ski valley and the moon play what they borrowed from the first three maps, as before: all of them, or one by one. */
	static inline bool bBorrowAll = false;
	static inline bool bBorrow[NewerMaps] = {};
	/** True brings back the pieces that a map had before its new songs. The order is the one of the F1 menu: coast, Redwater, dam, ship, corn field, airport, ski valley, moon. */
	static inline bool bEarlier[3 + NewerMaps] = {};
	/** The same for the menus. */
	static inline bool bEarlierTitle = false;
	/** 0 is the map's own, then the ones of AllSurroundings. */
	static inline int32 OnlySurroundings = 0;
	static inline float Volume = 1.f;
};
