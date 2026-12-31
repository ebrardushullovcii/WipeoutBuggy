#include "WeaponTells.h"
#include "WeaponAlienAbduction.h"
#include "WeaponKraken.h"
#include "WeaponLightningLink.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponStormGrid.h"

void FWeaponTells::Clear()
{
	FSecondPlace::Now.Reset();
	FCarSafe::Until = -1.0;
	FMoonTime::Clear();
	FTheDrop::Clear();
	FPluggedIn::Unplug();
	FStripped::Until.Reset();
	FBouncer::Shut = INDEX_NONE;
	FLinkLook::Feet.Reset();
	FBigWaveShow::Clear();
	FSoundStep::Now.Reset();
}

FString FWeaponTells::Left()
{
	TArray<FString> Out;
	if (FSecondPlace::Now) Out.Add(TEXT("a second place to fire from"));
	if (FCarSafe::Until >= 0.) Out.Add(TEXT("the car is safe"));
	if (FMoonTime::Until >= 0.) Out.Add(TEXT("moon time"));
	if (FTheDrop::bNow || FTheDrop::At > -100.) Out.Add(TEXT("the drop"));
	if (FPluggedIn::Exits.Num() || FPluggedIn::Sent.Num()) Out.Add(TEXT("towers plugged together"));
	if (FStripped::Until.Num()) Out.Add(TEXT("a boss without its hat"));
	if (FBouncer::Shut != INDEX_NONE) Out.Add(TEXT("a closed landing place"));
	if (FLinkLook::Feet.Num()) Out.Add(TEXT("a lightning link"));
	if (FBigWaveShow::bOn || FBigWaveShow::Taken.Num()) Out.Add(TEXT("the big wave"));
	if (FSoundStep::Now.Num()) Out.Add(TEXT("a climbing sound"));
	return FString::Join(Out, TEXT(", "));
}
