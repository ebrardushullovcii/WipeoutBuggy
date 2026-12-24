#include "FrameBlackBox.h"
#include "FrameCost.h"
#include "Misc/CoreDelegates.h"
#include "Modules/ModuleManager.h"
#include "SpeedSwitches.h"

class FWipeoutBuggyModule : public FDefaultGameModuleImpl
{
	FDelegateHandle BeginFrame;

public:
	virtual void StartupModule() override
	{
		FFrameBlackBox::RegisterDelegates();
		BeginFrame = FCoreDelegates::OnBeginFrame.AddLambda([]
		{
			FFrameCost::NextFrame();
			FSpeedLab::NextFrame();
		});
	}
	virtual void ShutdownModule() override
	{
		FCoreDelegates::OnBeginFrame.Remove(BeginFrame);
		FFrameBlackBox::UnregisterDelegates();
	}
};

IMPLEMENT_PRIMARY_GAME_MODULE(FWipeoutBuggyModule, WipeoutBuggy, "WipeoutBuggy");
