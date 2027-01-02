#pragma once

#include "CoreMinimal.h"

class FJsonObject;

/**
 * Tower Defense and Road Trip among the achievements and the cloud saves. Both keep their own files, Tide.json and RoadTripBook.json, and only this knows
 * what the numbers in them are called in data/trophies.csv, and how the files of two computers become one. See docs/store-features.md.
 */
struct FModeTrophies
{
	/** One of the two has just written its file. */
	static void Saved();

	// ---- the rules, on their own. True when Mine has changed
	/** Everything in it is a best or a yes, so the better one of each. The shells are counted from those. */
	static bool MergeTide(FJsonObject& Mine, const FJsonObject& Theirs);
	/** What all trips have added up is kept for each computer. Everything else is a best or a yes. */
	static bool MergeBook(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Me);
	/** Writes down which part of every sum is this computer's own, and what was paid so far. True when something was bought or taken back since the last time. */
	static bool StampBook(FJsonObject& Mine, const FString& Me);
};
