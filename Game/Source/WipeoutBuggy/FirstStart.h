#pragma once

#include "CoreMinimal.h"

class UWorld;

/**
 * The very first start on a computer: measures it once, for about a second, and picks a picture quality that runs well there. Whoever has played before keeps
 * everything exactly as it is, and the player can change the choice at any time in Settings > Picture.
 *
 * Which computer gets what is a table in DefaultGame.ini under [WipeoutBuggy.FirstStart], so it changes without touching code. It has Ultra, Ultra drawn smaller, and Fast for now:
 * High comes without look 1, and Low and Medium still draw the expensive shadows. The limits are shares of one PC, an RTX 4060 with a Ryzen 5 5500.
 * F1 > First start shows them and tries others.
 *
 *   -FirstStart    does it although -ProfileDir= or -unattended is there. For tests, with an empty -ProfileDir= and a -GameUserSettingsINI= of their own.
 */
class FFirstStart
{
public:
	struct FMeasured
	{
		/** Unreal's own marks. A graphics card from 2012 (GTX 670) has 100, and 0 means that it couldn't be measured. */
		float Gpu = 0.f, Cpu = 0.f;
		/** The graphics card's own memory. 0 when Windows doesn't say. */
		int32 MemoryMB = 0;
		FIntPoint Screen = FIntPoint(1920, 1080);
		/** False on a card that can't do all of DirectX 12. */
		bool bFull = true;
	};
	/** What goes into the settings: "qual" and "rend". */
	struct FPick { int32 Quality = 3, RenderSize = 100; };

	/** One row of the table: a quality, and what a computer needs for it. Shares are in percent of the PC in FLimits, and 0 asks for nothing. */
	struct FStep
	{
		int32 Quality = 4, RenderSize = 100;
		float Card = 0.f, Processor = 0.f, MemoryMB = 0.f;
		/** Only for cards that can do all of DirectX 12. */
		bool bFull = false;
	};
	/** The table, best quality first. The first row that fits counts. A computer too weak for every row gets the last one, drawn even smaller inside. */
	struct FLimits
	{
		/** What that one PC measures: the middle of 367 and 377, and of 204 and 209. */
		float Gpu = 372.f, Cpu = 206.f;
		TArray<FStep> Steps;
	};
	static FLimits& Limits();
	static const FLimits& UsualLimits();

	/** Right at the start, before anything of the player's is written: has anybody played here before? */
	static void Look();
	/** Nobody has, and this isn't a test. */
	static bool IsNew() { return bNew; }
	/** Whether this run may measure and change the picture at all. */
	static bool IsAllowed();
	static void Done() { bNew = false; }

	/** Takes about a second, and the picture stands still meanwhile. */
	static FMeasured Measure();
	static FPick Pick(const FMeasured& M);
	/** For a computer where measuring didn't come to an end. */
	static FPick Careful() { return { 4, 75 }; }
	static FString Words(const FPick& P);

	/** The last measurement of this session, for F1. */
	static inline TOptional<FMeasured> Last;

private:
	static inline bool bNew = false;
};
