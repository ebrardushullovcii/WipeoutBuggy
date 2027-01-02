#pragma once

// What the islands of Tower Defense look like: light, colours, plants, houses and landmarks, one table for each island. All of it is in TideLooks.cpp, and nothing there changes the rules.
#include "CoreMinimal.h"
#include "TideStones.h"

namespace TideGround
{
	/** Something that can stand on an island. In a name, # is the number of the variant and ## the same with two digits. Sink is in cm at size 1. */
	struct FKind { const TCHAR* Name; int32 Count; float Low, High, Sink; };
	/** Meadow is open grass, where towers may stand: what lies there makes room for them. */
	enum class EWhere : uint8 { Sand, Water, Rim, Meadow };
	/** Things people left lying around: how many, how much room each needs in metres, whether it turns its face to the player. */
	struct FFind { TArray<const TCHAR*> Parts; float Size; int32 Many; float Room; EWhere Where; bool bFace = false; float Sink = 0.f, Turn = 0.f; };
	struct FHome { TArray<const TCHAR*> Parts; float Size, Sink, Room, Yaw; };
	/** What the sun, sky, haze and colours of a map are, from Tools/map_settings.json and Tools/maps. */
	struct FMood { float Sun; FLinearColor SunColour; float Sky; FLinearColor SkyColour, Bounce, Horizon, Middle, Top; float MiddleAt, Power, Haze; FLinearColor HazeColour; float Exposure, Warmth, Tint, Saturation, Pitch, Yaw; };
	/** One thing at one place on the board. Sink is in cm. On Rim, Sink is how many metres above the flat board it floats. */
	struct FMark { TArray<const TCHAR*> Parts; FVector2D At; float Yaw = 0.f, Size = 1.f, Sink = 0.f, Room = 5.f; EWhere On = EWhere::Sand; };
	/** Plants in rows: the middle, half of its length and width in board units, how far apart in a row and from row to row, and how it's turned. */
	struct FPatch { FKind What; FVector2D At, Half; float Step, Row, Turn = 0.f; bool bFace = false; };
	/** Something that spans a road: which road, how far along from 0 to 1. Its thin side faces the way people walk. Sink is in cm. */
	struct FGate { TArray<const TCHAR*> Parts; int32 Road; float Share, Size = 1.f, Sink = 0.f, Turn = 0.f; };
	/** One thing in a small scene: metres to the right of its middle and away from the player. */
	struct FPiece { TArray<const TCHAR*> Parts; float Right = 0.f, Back = 0.f, Size = 1.f, Yaw = 0.f, Sink = 0.f; };
	/** A few things that belong together, on open grass: a picnic, a sandpit, a cow with her hay. They find their own places, and go away where a tower is built. Room is half of what it needs, in metres. */
	struct FNook { float Room; TArray<FPiece> Pieces; int32 Most = 3; };
	/** A big pattern painted on the ground, in metres across. */
	enum class EDraw : uint8 { Ring, Target, Star, Sun, Compass, Spiral, Checks, Stripes, Waves, Landing, Heart, Crown };
	struct FDrawn { EDraw What; FVector2D At; float Wide; uint32 Dye; float Strong = .7f, Turn = 0.f; };
	/** Something that goes around: boats (Reach 0) keep off the shore by themselves, everything else flies an oval of Reach board units around Middle. High is in metres above the water, Speed in metres a second, Turn is how its nose has to be turned to go first. */
	struct FMover { const TCHAR* Mesh; int32 Many; float Speed, Size = 1.f, Turn = 0.f, High = 0.f; FVector2D Middle = FVector2D::ZeroVector, Reach = FVector2D::ZeroVector; float Bob = .12f; };
	/** Something on the horizon, which mostly the driver sees: its bottom is High metres above the water, it's Wide metres wide and Away metres from the middle of the island. Stone/# is a whole little island of the theme's own rocks. */
	struct FFar { TArray<const TCHAR*> Parts; int32 Many; float Wide, Away = 750.f, High = 0.f, Yaw = 0.f; };
	struct FPlanks { uint32 Wood = 0xa86a3c, Pale = 0xd09a5c, Posts = 0x6e4028; };
	struct FTheme
	{
		const TCHAR* Ground;
		// Pairs that the noise mixes: meadow and its shade, sand dry, wet and deep, road and its tracks. Alpha is what the ground material asks for: sandy in the desert, groomed in the snow.
		uint32 LawnA, LawnB, Shade, SandA, SandB, WetA, WetB, DeepC, TrailA, TrailB, MudA, MudB;
		float Shady, LawnAlpha, SandAlpha, RoadAlpha;
		FMood Mood;
		TArray<FKind> Trees, Bushes, Dune, Cover, Flowers, Rocks, Stacks;
		TArray<FHome> Homes;
		TArray<FFind> Finds;
		/** What the island is known by. */
		TArray<FMark> Marks;
		TArray<FGate> Gates;
		TArray<FPatch> Fields;
		/** Whether its citrus trees carry lemons instead of oranges. */
		bool bLemons = false;
		/** What stands on the outside of bends. */
		const TCHAR* Stakes = TEXT("Map/Course_stake");
		float StakeSize = 1.9f;
		FPlanks Bridge;
		/** Where a big stage stands, in board units, or nowhere. */
		FVector2D Stage = FVector2D::ZeroVector;
		/** What the whole picture is multiplied with, for a mood of its own. */
		FLinearColor Gain = FLinearColor::White;
		/** How late it already is when the first wave comes, from 0 for the morning to 1 for the last light. */
		float Starts = 0.f;
		/** How late it is in the last wave. Less than 1 where violet light on violet ground would hide who is coming. */
		float Ends = 1.f;
		/** The cliffs, in layers of these two. */
		uint32 RockA = 0x9a6a48, RockB = 0xe2b27c;
		/** The rocks of cliffs, banks and shores. Anything but Model is cut by the game in RockA and RockB, with StoneTop lying on it (0 for nothing). */
		EStone Stone = EStone::Model;
		uint32 StoneTop = 0;
		/** How many of them lie on steep ground, and how big they are. */
		float Rubble = 1.f, Chunk = 1.f;
		/** What fills open lawns. */
		TArray<FNook> Scenes;
		TArray<FDrawn> Drawn;
		/** More houses, smaller and bigger ones, that stand around those in Homes. */
		TArray<FHome> Hamlet;
		TArray<FMover> Movers;
		/** Clouds and far islands. */
		TArray<FFar> Beyond;
		/** What the surfers arrive on, Size times as big. Nothing stands for the Coast's landing ship. */
		TArray<FPiece> Ship;
		/** Groups of gulls over the land. */
		int32 Flocks = 2;
		/** The sea: how high its waves are, how clear it is, and what grows on its floor in dark patches. */
		float Waves = 1.5f, Clear = 1.f;
		/** How brightly the open water shines back: 1 is deep blue, 3 a light turquoise, .4 nearly black. */
		float Glow = 1.f;
		uint32 Weed = 0x5b7a52;
		int32 Groves = 20, Blades = 2300, Drifts = 26;
		/** Another material for the road, where the ground's own would hide it. */
		const TCHAR* Road = nullptr;
	};

	const FTheme& Theme(int32 Map);
}
