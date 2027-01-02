#pragma once
// What RaceEpicLink needs of Unreal's plugin EOSShared, in front of the stand-in service in Service.cpp.
#include "CoreMinimal.h"
#include "eos_sdk.h"

struct FEOSSDKPlatformConfig { FString Name, ProductId, SandboxId, DeploymentId, ClientId, ClientSecret; bool bDisableOverlay = false, bDisableSocialOverlay = false, bEnableRTC = true; };
struct IEOSPlatformHandle { operator EOS_HPlatform() const { return nullptr; } };
using IEOSPlatformHandlePtr = TSharedPtr<IEOSPlatformHandle>;
struct IEOSSDKManager
{
	static IEOSSDKManager* Get() { static IEOSSDKManager One; return &One; }
	bool AddPlatformConfig(const FEOSSDKPlatformConfig&, bool) { return true; }
	IEOSPlatformHandlePtr CreatePlatform(const FString&) { return MakeShared<IEOSPlatformHandle>(); }
};
