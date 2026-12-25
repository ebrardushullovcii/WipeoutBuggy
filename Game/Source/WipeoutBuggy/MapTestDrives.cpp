// Quick approaches to the landmarks. PlaceAt finds the road under the car and resets the camera.
#include "BuggyPawn.h"
#include "MapActors.h"
#include "TunePanel.h"

namespace MapTestDrives
{
	static void Stop(FTunePage& P, UTunePanel& Panel, const TCHAR* Label, double X, double Y, double Degrees)
	{
		P.Action(Label, [Me = &Panel, X, Y, Degrees]
		{
			if (ABuggyPawn* Car = Me->Buggy())
				Car->PlaceAt(FVector(X * 100., -Y * 100., 6000.), FRotator(0., -Degrees, 0.).Vector());
		});
	}

	static FTunePageMaker Garage(TEXT("Garage test drive"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Approach the front doors"), 0, -23, 90);
		Stop(P, Panel, TEXT("Approach the back doors"), 0, 23, -90);
	}, [](UWorld* W)
	{
		if (!W) return false;
		const FName Map = ADriveMap::NameOf(W);
		return Map == "Ship" || Map == "Corn" || Map == "Airport" || Map == "Ski" || Map == "Moon";
	});

	static FTunePageMaker Ship(TEXT("Ship test drives"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Round jump from the high side"), -25, 30, 180);
		Stop(P, Panel, TEXT("Round jump from the low side"), -76, 30, 0);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Ship"; });

	static FTunePageMaker Airport(TEXT("Airport test drives"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Runway jump markings"), 252, -132, 180);
		Stop(P, Panel, TEXT("Engine test circle"), -258, -132, 0);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Airport"; });
}
