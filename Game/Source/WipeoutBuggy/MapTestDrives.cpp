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
		Stop(P, Panel, TEXT("Pool sign from the pool"), -71.7, -54.6, 40);
		Stop(P, Panel, TEXT("Pool sign from the deck"), -57.04, -37.86, 220);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Ship"; });

	static FTunePageMaker Airport(TEXT("Airport test drives"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Runway jump markings"), 252, -132, 180);
		Stop(P, Panel, TEXT("Engine test circle"), -258, -132, 0);
		Stop(P, Panel, TEXT("Home sign from behind"), -42.9, 10.42, -32);
		Stop(P, Panel, TEXT("Terminal name from the garage"), 0, 29, 90);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Airport"; });

	static FTunePageMaker Moon(TEXT("Moon test drives"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Earth above the crater"), 135, 110, 69.5);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Moon"; });

	static FTunePageMaker Ski(TEXT("Ski test drives"), 8, [](FTunePage& P, UTunePanel& Panel)
	{
		Stop(P, Panel, TEXT("Blue piste above the valley"), 139, 118, 38);
		Stop(P, Panel, TEXT("Red piste beside the garage"), 25, 5, 11);
	}, [](UWorld* W) { return W && ADriveMap::NameOf(W) == "Ski"; });
}
