#pragma once

#include "CoreMinimal.h"
#include "TuneGroups.h"

class UTunePanel;
class UWorld;

/** One line of the F1 menu. Make them with the functions of FTunePage below. */
struct FTuneLine
{
	FString Name;
	/** Name in the saved file. None means the line starts fresh every time. */
	FName Key;
	TFunction<FString()> Text;
	/** Left is -1, right is 1. */
	TFunction<void(int32)> Change;
	/** Enter. */
	TFunction<void()> Press;
	TFunction<double()> Get;
	TFunction<void(double)> Set;
	/** For numbers: where it is between least and most, from 0 to 1, and going there. The mouse drags it with these. */
	TFunction<double()> Where;
	TFunction<void(double)> Slide;
	bool bSwitch = false;
	TOptional<double> Default;
	/** Smallest difference that counts as changed. */
	double Tiny = 0.0001;
	/** Part of the three driving setups, so it switches with F2. */
	bool bSetup = false;
	/** A driving number that belongs to every buggy, like the camera. The others only count for today's buggy. */
	bool bAnyCar = false;
	/** Reset all leaves it alone, like a record. */
	bool bKeep = false;
	/** Changes the real save, so neither the wheel nor any reset touches it by accident. */
	bool bCareful = false;
	/** Whether it can change how a round goes. Unset: what its page says, see UTunePanel::ChangesRules. */
	TOptional<bool> bRules;
	/** Lines can hide while they make no sense, like a page: the pages are made once when the game starts. Hidden ones are still saved, loaded and reset. */
	TFunction<bool(UWorld*)> Shown;
	/** Shows how something is right now, so it moves away from its start without anybody touching it. */
	bool bLive = false;

	FTuneLine& Starts(double V) { Default = V; return *this; }
	FTuneLine& OnEnter(TFunction<void()> Do) { Press = MoveTemp(Do); return *this; }
	FTuneLine& Kept() { bKeep = true; return *this; }
	FTuneLine& Careful() { bKeep = bCareful = true; return *this; }
	/** Only looks, sound or signs, on a page where other lines change the game. */
	FTuneLine& Looks() { bRules = false; return *this; }
	/** Changes the game, on a page where the others are only for the eye. */
	FTuneLine& Rules() { bRules = true; return *this; }
	FTuneLine& Live() { bLive = true; return *this; }
	FTuneLine& When(TFunction<bool(UWorld*)> Is) { Shown = MoveTemp(Is); return *this; }
	FTuneLine& EveryCar() { bAnyCar = true; return *this; }
	/** Nobody can change it, only reset it. */
	FTuneLine& OnlyShown() { Change = nullptr; Slide = nullptr; Where = nullptr; return *this; }
};

/**
 * A page of the F1 menu. To add one, put this in any .cpp file:
 *
 *   static FTunePageMaker Birds(TEXT("Birds"), 60, [](FTunePage& P, UTunePanel& Panel)
 *   {
 *       P.Number(TEXT("How many"), TEXT(""), "BirdCount", 5, 0, 200, 0, [] { return Flock.Count; }, [](double V) { Flock.Count = V; });
 *       P.Switch(TEXT("Seagulls laugh"), "BirdLaugh", [] { return bLaugh; }, [](bool b) { bLaugh = b; });
 *       P.Action(TEXT("Scare them all"), [] { Flock.Scare(); });
 *   });
 *
 * Numbers in BuggyTuning.h only need P.Tuning(name, unit, field, step, least, most, digits).
 * Everything with a key is saved, shows when it differs from the default, and can be reset.
 *
 * The page finds its group at the top of the menu by itself: from the game's tables, if it's called like a tower, car, boss, weapon, map or race, or else from the
 * words in its name and its lines. If that goes wrong, say it on the page: P.Group = ETuneGroup::Maps; A page that fits nowhere shows up under "More".
 */
class FTunePage
{
public:
	/** A number of UBuggyTuning. Show and Hide turn it into the unit people read, and back. */
	FTuneLine& Tuning(const TCHAR* Name, const TCHAR* Unit, FName Field, double Step, double Least, double Most, int32 Digits, TFunction<double(double)> Show = {}, TFunction<double(double)> Hide = {});
	FTuneLine& Number(const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, TFunction<double()> Get, TFunction<void(double)> Set);
	/** Get and Set use the place in the list. */
	FTuneLine& Choice(const TCHAR* Name, FName Key, TFunction<TArray<FString>()> Options, TFunction<int32()> Get, TFunction<void(int32)> Set);
	FTuneLine& Switch(const TCHAR* Name, FName Key, TFunction<bool()> Get, TFunction<void(bool)> Set);
	/** Does something when you press Enter. */
	FTuneLine& Action(const TCHAR* Name, TFunction<void()> Do, TFunction<FString()> Text = {});

	FString Name;
	int32 Order = 0;
	/** Only for a page that lands in the wrong group by itself. */
	ETuneGroup Group = ETuneGroup::ByItself;
	/** Pages can hide while they make no sense, like the round's page without a round. */
	TFunction<bool(UWorld*)> Shown;
	TArray<FTuneLine> Lines;
	UTunePanel* Panel = nullptr;
};

/** Registers a page. Lower orders come first: driving 10, camera 20, playground 30, round 40, sound 50. */
struct FTunePageMaker
{
	FTunePageMaker(const TCHAR* InName, int32 InOrder, TFunction<void(FTunePage&, UTunePanel&)> InFill, TFunction<bool(UWorld*)> InShown = {})
		: Name(InName), Order(InOrder), Fill(MoveTemp(InFill)), Shown(MoveTemp(InShown)) { All().Add(this); }
	static TArray<FTunePageMaker*>& All() { static TArray<FTunePageMaker*> List; return List; }

	const TCHAR* Name;
	int32 Order;
	TFunction<void(FTunePage&, UTunePanel&)> Fill;
	TFunction<bool(UWorld*)> Shown;
};
