// Numbers from a table that code asks for by name in every picture, read once. See KeptNumbers.h.
#include "KeptNumbers.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SpeedSwitches.h"

FKeptNumbers::FOne* FKeptNumbers::One(const ANSICHAR* Text)
{
	if (!IsInGameThread()) return nullptr;
	++Asked;
	if (bEveryTime) return nullptr;
	if (FOne* Known = Seen.Find(Text)) return Known;
	FOne& New = Seen.Add(Text);
	New.Name = FName(Text);
	return &New;
}

namespace KeptNumbersLocal
{
	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "TableNumbersOnce";
		Sw.Category = TEXT("MapSpeed");
		Sw.Title = TEXT("Table numbers by name (shrines, Gnorman, leaning ship)");
		Sw.Choices = { { TEXT("Read once"), 0.f }, { TEXT("Every time (as before)"), 1.f } };
		Sw.bOptimization = true;
		Sw.Apply = [](float Val) { FKeptNumbers::bEveryTime = Val > 0.5f; };
		FCoreDelegates::OnBeginFrame.AddStatic(&FKeptNumbers::NextPicture);
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
