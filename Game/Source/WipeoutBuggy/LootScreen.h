#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"
#include "Loadout.h"
#include "SignKit.h"

class ARoundGame;

/** Merge or keep both, pick 1 of 3, the moment a super weapon is made, and the slots in the corner. Rebuilt from loot.html in the art's screens folder. */
class FLootScreen
{
public:
	void Paint(Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots, float W, float H, double Now, float Dt);
	/** Returns true when the key was used. */
	bool Press(const FKey& Key, ARoundGame& Round, Sign::FSpots& Spots);
	/** The next card that's chosen goes out instead of coming along. */
	bool IsThrowing() const { return bThrowing; }
	/** The signs or the question about a merge are up, so a click has to hit one of them. */
	bool IsChoosing() const { return Step == EStep::Signs || Step == EStep::Ask || Step == EStep::Full; }
	/** Mouse, Enter and gamepad A. */
	void Act(ARoundGame& Round, Sign::FSpots& Spots);
	/** How high the page is on a phone. Less means bigger. */
	float PhoneHigh() const { return Step == EStep::Merge ? 1040.f : Step == EStep::Ask || Step == EStep::Full || Step == EStep::FullChosen ? 880.f : IsShort() ? 856.f : 934.f; }
	float PhoneLeast() const { return 1580.f; }
	/** The player's choice on a phone, with the button in the corner of the page or in the settings. Full cards are the same as on the PC. Small ones have bigger letters and leave out the small signs about how a thing works. */
	static inline bool bSmallCards = false;
	bool IsShort() const;
	/** Nobody is picking. Also when a round was left in the middle of it, so the next chest starts from the beginning. */
	void Reset() { Step = EStep::Closed; bThrowing = bAgain = bAlways = false; Newest = INDEX_NONE; NewestSince = 0; Gone.Reset(); }

	/** Six weapons and six effects, bottom right. The slot a sign would fill glows. */
	static void Slots(const Sign::FPainter& P, const ARoundGame& Round, float W, float H, double Now, const FOffer* Hot = nullptr);
	/** Around the picture of an evolved weapon. */
	static void TrickRing(const Sign::FPainter& P, FVector2f Mid, float Radius);
	/** Name of a weapon's or effect's sticker: SharkPack becomes shark-pack. */
	static FString Icon(FName Name);

	/** The number under a chest card and in All upgrades. */
	static bool Change(const FLoadout& Load, const FOffer& O, FString& What, FString& By);

private:
	friend struct FUpgradeBook;
	friend struct FTripDeck;
	enum class EStep : uint8 { Closed, Ask, Signs, Chosen, Merge, Full, FullChosen };
	void Choose(int32 Sign, ARoundGame& Round);
	/** Yes to one of the merges, or none to keep both weapons. */
	void Answer(FName Super, ARoundGame& Round);
	void Ask(Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots);
	/** Three other cards when nothing on the car can get better, and the switch that takes one of them for the rest of the round. */
	void Full(Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots);
	void FullCard(const Sign::FPainter& P, const struct FFullOffer& O, int32 Number, bool bFocus) const;
	void ChooseFull(int32 Card, ARoundGame& Round);
	void TurnAlways(ARoundGame& Round);
	void AskCard(const Sign::FPainter& P, const ARoundGame& Round, FName Super, int32 Number, bool bFocus) const;
	/** The world behind it goes soft, light comes from below, and the chest looks up. Returns the painter for what fades with it. */
	Sign::FPainter Behind(const Sign::FPainter& P, ARoundGame& Round, float Soft, float Lid) const;
	void Leave(ARoundGame& Round);
	/** New signs from the same chest: the old ones tumble off and it jumps once more. */
	void RollAgain(ARoundGame& Round);
	/** Asks which one goes, or never mind. */
	void Throwing(bool bOn, ARoundGame& Round, Sign::FSpots& Spots);
	void ThrowOut(int32 Sign, ARoundGame& Round);
	/** The two buttons beside the chest, and the line about full slots over them. */
	void Buttons(const Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots, bool bReady);
	/** How tall the cards are, and how much smaller they get so that all of them fit into a narrow window. */
	float CardHigh() const;
	bool ShowsSigns() const;
	float Fit(int32 Cards) const;
	static float GapOf(int32 Cards);
	void Card(const Sign::FPainter& P, const ARoundGame& Round, const FOffer& O, int32 Number, bool bFocus, bool bIcon) const;
	void Merge(Sign::FPainter& P, const ARoundGame& Round);
	void Carries(const Sign::FPainter& P, const ARoundGame& Round, const FOffer* Hot) const;
	void Confetti(FVector2f At, int32 Count);
	void DrawConfetti(const Sign::FPainter& P, float Dt);
	static FVector2f SlotMiddle(const FLoadout& Load, const FOffer& O, float W, float H, float& Size);
	/** The purple line of a sign: which trick this leads to. */
	static FString TrickLine(const FLoadout& Load, const FOffer& O);

	EStep Step = EStep::Closed;
	double Since = 0;
	int32 Chosen = INDEX_NONE;
	bool bTaken = false, bTold = false;
	/** The next card for a full car counts for the rest of the round. */
	bool bAlways = false;
	/** Choosing what goes instead of what comes along. */
	bool bThrowing = false;
	/** The signs hang a second time, so the chest is already up. */
	bool bAgain = false;
	/** Cards on their way out: the ones before a new roll, or the one that was thrown out. */
	struct FGone { FOffer Offer; int32 Place = 0, Of = 3; double Since = 0; bool bThrown = false; };
	TArray<FGone> Gone;
	/** The card that came for one that was thrown out, and when. Nobody can choose until it hangs. */
	int32 Newest = INDEX_NONE;
	double NewestSince = 0;
	FName Made;
	float W = 1920, H = 1080;
	double Now = 0;
	struct FBit { FVector2f At, Speed; float Size, Turn, Age; int32 Color; };
	TArray<FBit> Bits;
};
