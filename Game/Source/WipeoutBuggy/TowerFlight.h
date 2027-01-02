#pragma once

#include "CoreMinimal.h"
#include "MapKeep.h"
#include "FxField.h"

/** Save/load serializer for FTowerFlight (defined inline in FxField.h). */
namespace TowerFlightKeep
{
	inline void Keep(FTowerFlight& Flight, FFxShot& Shot, FMapKeep& K, int32 LastRoad)
	{
		K(TEXT("from"), Shot.From); K(TEXT("to"), Shot.To);
		K(TEXT("time"), Shot.Time, 0.f, 10.f); K(TEXT("flight"), Shot.Flight, .001f, 10.f);
		K(TEXT("arch"), Shot.Arch, 0.f, 10000.f); K(TEXT("size"), Shot.Size, 0.f, 1000.f);
		K(TEXT("trail"), Shot.Trail, 0, 32); K(TEXT("of"), Shot.Of); K(TEXT("show"), Shot.Show, 0.f, 10.f);
		K(TEXT("target"), Flight.Target, 0, 100000000); K(TEXT("road"), Flight.Road, 0, LastRoad); K(TEXT("along"), Flight.Along, 0.f, 10000.f);
		K(TEXT("damage"), Flight.Damage, 0.f, 1e9f); K(TEXT("radius"), Flight.Radius, 0.f, 1e5f); K(TEXT("push"), Flight.Push, 0.f, 1000.f);
		K(TEXT("wet"), Flight.Wet, 0.f, 600.f); K(TEXT("slide"), Flight.Slide, 0.f, 600.f); K(TEXT("burn"), Flight.Burn, 0.f, 1000.f);
		K(TEXT("burnFor"), Flight.BurnFor, 0.f, 600.f); K(TEXT("strong"), Flight.Strong, 0.f, 1000.f); K(TEXT("length"), Flight.WaveLength, 0.f, 10000.f);
		K(TEXT("slow"), Flight.Slow, 0.f, 1.f); K(TEXT("slowFor"), Flight.SlowFor, 0.f, 600.f); K(TEXT("freezeFor"), Flight.FreezeFor, 0.f, 600.f);
		K(TEXT("frozenTaken"), Flight.FrozenTaken, 0.f, 1000.f); K(TEXT("shatter"), Flight.ShatterShare, 0.f, 1000.f);
		K(TEXT("shatterRadius"), Flight.ShatterRad, 0.f, 1000.f); K(TEXT("giant"), Flight.bGiant);
	}
}
