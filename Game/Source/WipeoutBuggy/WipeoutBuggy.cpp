#include "FrameCost.h"
#include "Misc/CoreDelegates.h"
#include "Modules/ModuleManager.h"

class FWipeoutBuggyModule : public FDefaultGameModuleImpl
{
	FDelegateHandle BeginFrame;

public:
	virtual void StartupModule() override { BeginFrame = FCoreDelegates::OnBeginFrame.AddStatic(&FFrameCost::NextFrame); }
	virtual void ShutdownModule() override { FCoreDelegates::OnBeginFrame.Remove(BeginFrame); }
};

IMPLEMENT_PRIMARY_GAME_MODULE(FWipeoutBuggyModule, WipeoutBuggy, "WipeoutBuggy");
