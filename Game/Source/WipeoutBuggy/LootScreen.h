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
	/** The signs or the question about a merge are up, so a click has to hit one of them. */
	bool IsChoosing() const { return Step == EStep::Signs || Step == EStep::Ask; }
	/** Mouse, Enter and gamepad A. */
	void Act(ARoundGame& Round, Sign::FSpots& Spots);
	/** Nobody is picking. Also when a round was left in the middle of it, so the next chest starts from the beginning. */
	void Reset() { Step = EStep::Closed; }

	/** Six weapons and six effects, bottom right. The slot a sign would fill glows. */
	static void Slots(const Sign::FPainter& P, const ARoundGame& Round, float W, float H, double Now, const FOffer* Hot = nullptr);
	/** Around the picture of an evolved weapon. */
	static void TrickRing(const Sign::FPainter& P, FVector2f Mid, float Radius);
	/** Name of a weapon's or effect's sticker: SharkPack becomes shark-pack. */
	static FString Icon(FName Name);

private:
	friend struct FUpgradeBook;
	enum class EStep : uint8 { Closed, Ask, Signs, Chosen, Merge };
	void Choose(int32 Sign, ARoundGame& Round);
	/** Yes to one of the merges, or none to keep both weapons. */
	void Answer(FName Super, ARoundGame& Round);
	void Ask(Sign::FPainter& P, ARoundGame& Round, Sign::FSpots& Spots);
	void AskCard(const Sign::FPainter& P, const ARoundGame& Round, FName Super, int32 Number, bool bFocus) const;
	/** The world behind it goes soft, light comes from below, and the chest looks up. Returns the painter for what fades with it. */
	Sign::FPainter Behind(const Sign::FPainter& P, ARoundGame& Round, float Soft, float Lid) const;
	void Leave(ARoundGame& Round);
	void Card(const Sign::FPainter& P, const ARoundGame& Round, const FOffer& O, int32 Number, bool bFocus, bool bIcon) const;
	void Merge(Sign::FPainter& P, const ARoundGame& Round);
	void Confetti(FVector2f At, int32 Count);
	void DrawConfetti(const Sign::FPainter& P, float Dt);
	static FVector2f SlotMiddle(const FLoadout& Load, const FOffer& O, float W, float H, float& Size);
	/** The purple line of a sign: which trick this leads to. */
	static FString TrickLine(const FLoadout& Load, const FOffer& O);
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
