#pragma once

#include "CoreMinimal.h"
#include "MapKeep.h"
#include "FxField.h"

class ATowerActor;
struct FSurfer;

/** What a cannonball or snowball carried when fired. The tower can be upgraded before it lands. */
struct FTowerFlight
{
	int32 Target = 0, Road = 0;
	float Along = 0.f, Damage = 0.f, Radius = 0.f, Push = 0.f;
	float Wet = 0.f, Slide = 0.f, Burn = 0.f, BurnFor = 0.f, Strong = 1.f, WaveLength = 0.f;
	float Slow = 0.f, SlowFor = 0.f, FreezeFor = 0.f, FrozenTaken = 1.f, ShatterShare = 0.f, ShatterRad = 0.f;
	bool bGiant = false;

	void Keep(FFxShot& Shot, FMapKeep& K, int32 LastRoad)
	{
		K(TEXT("from"), Shot.From); K(TEXT("to"), Shot.To);
		K(TEXT("time"), Shot.Time, 0.f, 10.f); K(TEXT("flight"), Shot.Flight, .001f, 10.f);
		K(TEXT("arch"), Shot.Arch, 0.f, 10000.f); K(TEXT("size"), Shot.Size, 0.f, 1000.f);
		K(TEXT("trail"), Shot.Trail, 0, 32); K(TEXT("of"), Shot.Of); K(TEXT("show"), Shot.Show, 0.f, 10.f);
		K(TEXT("target"), Target, 0, 100000000); K(TEXT("road"), Road, 0, LastRoad); K(TEXT("along"), Along, 0.f, 10000.f);
		K(TEXT("damage"), Damage, 0.f, 1e9f); K(TEXT("radius"), Radius, 0.f, 1e5f); K(TEXT("push"), Push, 0.f, 1000.f);
		K(TEXT("wet"), Wet, 0.f, 600.f); K(TEXT("slide"), Slide, 0.f, 600.f); K(TEXT("burn"), Burn, 0.f, 1000.f);
		K(TEXT("burnFor"), BurnFor, 0.f, 600.f); K(TEXT("strong"), Strong, 0.f, 1000.f); K(TEXT("length"), WaveLength, 0.f, 10000.f);
		K(TEXT("slow"), Slow, 0.f, 1.f); K(TEXT("slowFor"), SlowFor, 0.f, 600.f); K(TEXT("freezeFor"), FreezeFor, 0.f, 600.f);
		K(TEXT("frozenTaken"), FrozenTaken, 0.f, 1000.f); K(TEXT("shatter"), ShatterShare, 0.f, 1000.f);
		K(TEXT("shatterRadius"), ShatterRad, 0.f, 1000.f); K(TEXT("giant"), bGiant);
	}

	void Strike(ATowerActor& Tower, FSurfer& S, bool bMain, const FVector2f& Dir) const;
	void ApplyFreezeStats(FSurfer& S, bool bWasFrozen, double FreezeNow) const;
	/** Recreate exactly the same callbacks for a new or a restored shot. */
	static void Bind(ATowerActor& Tower, FFxShot& Shot);
private:
	void LandWater(ATowerActor& Tower, const FVector& At) const;
	void LandSnow(ATowerActor& Tower, const FVector& At) const;
};
