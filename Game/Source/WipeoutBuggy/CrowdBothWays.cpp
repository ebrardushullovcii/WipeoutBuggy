// The crowd is drawn in two ways: ACrowd::Draw, and FCrowdFast::DrawCrowd, which the game uses. Whatever one of them sends to the graphics card, the other one has to send too.
// This draws both from the same crowd, so a test can compare them. Nothing in the game calls it.
#include "Crowd.h"
#include "CrowdFast.h"

void ACrowd::DrawBothWays(float Dt, TFunctionRef<void(bool bFast, int32 PoolIndex, const FInstancePool& Pool)> Show)
{
	const TArray<FSurfer> Before = Surfers; // drawing remembers each surfer's last frame, so the second way would start from another crowd
	const TGuardValue<bool> Way(FCrowdFast::bEnabled, false);
	for (const bool bFast : { false, true })
	{
		Surfers = Before;
		FCrowdFast::bEnabled = bFast;
		Draw(Dt);
		int32 Index = 0;
		ForEachCrowdPool([&](FInstancePool& Pool) { Show(bFast, Index++, Pool); });
	}
	Surfers = Before;
}
