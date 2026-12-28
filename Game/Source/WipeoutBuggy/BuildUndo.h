#pragma once
#include "CoreMinimal.h"

class ARoundGame;
class ATowerActor;

/** One history per open build map. Undo never crosses a return to driving. */
struct FBuildUndo
{
	static inline bool bEnabled = true;
	enum class EAction { Build, Upgrade, Fix, Merge, Sell };
	struct FEntry;
	using FBefore = TSharedPtr<FEntry>;
	TArray<FBefore> History;
	void Clear() { History.Reset(); }
	FBefore Before(ARoundGame& R, EAction Action, ATowerActor& T, ATowerActor* Partner = nullptr);
	void Done(FBefore Snapshot);
	void Placed(ARoundGame& R, ATowerActor& T);
	bool Restore(ARoundGame& R, ATowerActor*& Select);
	bool Available() const { return bEnabled && !History.IsEmpty(); }
};
