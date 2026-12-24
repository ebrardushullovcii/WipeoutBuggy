#pragma once

#include "CoreMinimal.h"

/** Which battle music and which background sound belong to a map or a race. The names are the ones of art/sound/sounds.csv. */
struct FMapMusic
{
	static constexpr int32 Pieces = 6, Layers = 5;
	/** Each map has two pieces and starts with its first. The other one plays in every second wave, and the last wave is always the first piece. */
	static int32 PieceFor(FName Map, int32 Wave, bool bLast);
	/** The five layers of a piece from the calm one to the boss's. All pieces have the same length, tempo and loudness. */
	static FName Layer(int32 Piece, int32 Which);
	/** What you hear under everything. */
	static FName Surroundings(FName Map);
	static const TArray<FName>& AllSurroundings();
	/** False for music and backgrounds of other maps, so nobody loads them for nothing. */
	static bool IsFor(FName Sound, FName Map);

	// ---- from the F1 menu
	/** 0 is the map's own, 1 to 6 a piece. */
	static inline int32 OnlyPiece = 0;
	static inline bool bSecondPiece = true;
	/** 0 is the map's own, then the ones of AllSurroundings. */
	static inline int32 OnlySurroundings = 0;
	static inline float Volume = 1.f;
};
