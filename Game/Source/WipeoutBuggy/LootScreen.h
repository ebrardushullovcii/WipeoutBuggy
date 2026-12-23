#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"
#include "Loadout.h"
#include "SignKit.h"

class ARoundGame;

/** Pick 1 of 3, the moment a super weapon is made, and the slots in the corner. Rebuilt from loot.html in the art's screens folder. */
class FLootScreen
{
public:
	void Paint(Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots, float W, float H, double Now, float Dt);
	/** Returns true when the key was used. */
	bool Press(const FKey& Key, ARoundGame& Round, Sign::FSpots& Spots);
	/** The three signs are up, so a click has to hit one of them. */
	bool IsChoosing() const { return Step == EStep::Signs; }
	/** Mouse, Enter and gamepad A. */
	void Act(ARoundGame& Round, Sign::FSpots& Spots);
	/** Nobody is picking. Also when a round was left in the middle of it, so the next chest starts from the beginning. */
	void Reset() { Step = EStep::Closed; }

	/** Six weapons and six effects, bottom right. The slot a sign would fill glows. */
	static void Slots(const Sign::FPainter& P, const ARoundGame& Round, float W, float H, double Now, const FOffer* Hot = nullptr);
	/** Name of a weapon's or effect's sticker: SharkPack becomes shark-pack. */
	static FString Icon(FName Name);

private:
	enum class EStep : uint8 { Closed, Signs, Chosen, Merge };
	void Choose(int32 Sign, ARoundGame& Round);
	void Card(const Sign::FPainter& P, const ARoundGame& Round, const FOffer& O, int32 Number, bool bFocus, bool bIcon) const;
	void Merge(Sign::FPainter& P, const ARoundGame& Round);
	void Confetti(FVector2f At, int32 Count);
	void DrawConfetti(const Sign::FPainter& P, float Dt);
	static FVector2f SlotMiddle(const FLoadout& Load, const FOffer& O, float W, float H, float& Size);
	static bool Change(const FLoadout& Load, const FOffer& O, FString& What, FString& By);

	EStep Step = EStep::Closed;
	double Since = 0;
	int32 Chosen = INDEX_NONE;
	bool bTaken = false, bTold = false;
	FName Made;
	float W = 1920, H = 1080;
	double Now = 0;
	struct FBit { FVector2f At, Speed; float Size, Turn, Age; int32 Color; };
	TArray<FBit> Bits;
};
