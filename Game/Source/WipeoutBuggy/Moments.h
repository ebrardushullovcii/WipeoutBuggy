#pragma once

#include "CoreMinimal.h"

class ARoundGame;
class FJsonObject;

/**
 * Moments of a round as files. Each is a saved round like Round.json, with a part "moment" that says where the car and every surfer are, so it also works in the middle of a wave.
 * The game, the robot and the simulations all read and write the same thing, see docs/moments.md. A player's own Round.json works too.
 */
class FMoments
{
public:
	/** The round in a file: a whole Round.json, or only what's inside its "round". Nothing when it can't be read. */
	static TSharedPtr<FJsonObject> Read(const FString& File);
	static bool Write(const FString& File, const TSharedRef<FJsonObject>& Round);
	/** The round as it is right now. What says in a word or two why it's worth looking at. */
	static TSharedPtr<FJsonObject> Take(const ARoundGame& Round, const FString& What);
	/** Goes on from there. The map has to be open already. Otherwise false, and Why says what's wrong. */
	static bool Start(ARoundGame& Round, const TSharedRef<FJsonObject>& From, FString& Why);
	static FName MapOf(const FJsonObject& Round);
	/** Every .json in a folder by name, or the one file itself. */
	static TArray<FString> Find(const FString& FileOrFolder);
};
