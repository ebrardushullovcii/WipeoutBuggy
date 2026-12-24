#pragma once

#include "CoreMinimal.h"

/**
 * How long loading takes and what lies in memory, map after map. The F1 page "Loading" shows it, and this measures it on its own and then quits:
 *
 *   WipeoutBuggy.exe -LoadTest=Coast+Redwater+Dam+Coast -LoadTag=new
 *
 * It opens the levels one after the other, waits on each, and writes Saved/LoadTests/new.json. The last map being the first one again shows what stays behind.
 */
class FLoadBook
{
public:
	/** Put one at the top of a block that loads something: it counts as this step of the current map. */
	struct FStep
	{
		explicit FStep(const TCHAR* InName) : Name(InName), From(FPlatformTime::Seconds()) {}
		~FStep() { Add(Name, (FPlatformTime::Seconds() - From) * 1000.0); }
		const TCHAR* Name;
		double From;
	};
	struct FFolder { int32 Count = 0; double Mb = 0.0; };
	/** What one map took and what was in memory once everything had come. */
	struct FVisit
	{
		FString Map;
		/** Milliseconds from asking for the level to its first picture. */
		double Open = 0.0;
		/** The longest picture after that, and how many took over 33 ms. */
		double Longest = 0.0;
		int32 Slow = 0;
		/** The files that the whole game stopped and waited for after the level had opened. */
		TArray<FString> Waited;
		TArray<TPair<FString, double>> Steps;
		/** The whole game, in MB. */
		double Used = 0.0;
		int32 Objects = 0, Components = 0;
		/** Pictures, models and sounds by the folder they lie in. */
		TMap<FString, FFolder> Folders;
		/** The biggest ones, in MB, with the size and kind of pictures. */
		TArray<TPair<FString, double>> Biggest;
		double Total() const { double Sum = 0.0; for (const TPair<FString, FFolder>& F : Folders) Sum += F.Value.Mb; return Sum; }
	};

	static void Begin();
	static void End();
	static void Add(const TCHAR* Step, double Ms);
	/** Counts what is in memory right now. Takes a moment. */
	static void Count(FVisit& To);
	static const FVisit& Now();
	static void Write(const TArray<FVisit>& Visits, const FString& Tag);
};
