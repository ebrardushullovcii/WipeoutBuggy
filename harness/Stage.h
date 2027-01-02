#pragma once
// Puts the game on its feet without Unreal: loads a map's solid ground, builds the level the way the import tools do, and starts the game mode.
#include "CoreMinimal.h"

struct FStage
{
	/** Everything that every round needs: the engine, the game's classes, its settings. Repo is the folder with Game and data. */
	static void Wake(const std::string& Repo);
	/** The solid ground and named places of a map, from the folder that export_maps writes. Loaded once and shared. */
	static bool LoadMap(const std::string& Folder, const FString& Map);
	/** The loaded map as it came from the file: every triangle with its piece, and the pieces and named places. For tests that look at the file itself. */
	static const class FTriMesh& MapMesh(); static const class FJsonObject& MapInfo();
	/** Opens the loaded map and starts the game on it, with these command-line switches. */
	static UWorld* Open(const FString& Switches, uint64 Seed);
	/** The loaded map from above, as heights and slopes for a picture. Metre is how many pixels a metre gets. */
	static bool Above(const std::string& File, double Metre);
	static UWorld* World;
	/** Set when the game asks to quit. */
	static bool bQuit; static int32 QuitCode;
	/** The level the game asked for when it ended. */ static inline FName Wanted;
};
