// The F1 pages of the five newest cars, one for each. Every number they have in data/car_extras.csv is here and works right away, and so is everything that
// can be tried out: the trick on any car, the parts that move, and the bumps. How they drive is on the page "Driving", which always shows the car you're in.
#include "NewCars.h"

#if defined(WB_NEW_CARS)
#include "NewCarLines.h"

namespace NewCarPages
{
	static FTunePageMaker Lawnmower(TEXT("Lawnmower"), 44, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("Lawnmower");
		Start(P, Me, Car, TEXT("FreshCut"));
		P.Action(TEXT("One hay bale to the right. It needs its trick on the button"), [Me] { if (ARoundGame* G = TowerTry::Round(Me->World()); G && !FNewCars::DropBale(*G)) Me->Say(TEXT("Pick Fresh cut on the page Trick, or drive the lawnmower")); });
		P.Action(TEXT("Grass bag: full, and one more makes it burp"), [] { FNewCars::FillBag(1.f); }, [] { return FString::Printf(TEXT("%d%% full"), FMath::RoundToInt(FNewCarMoves::Get().Bag * 100.f)); });
		P.Action(TEXT("Grass bag: empty it with a burp"), [] { FNewCars::FillBag(0.f); });
		Line(P, FNewCars::BagHolds, "MowerBagHolds", TEXT("Grass bag: surfers until it's full"), TEXT(""), 1, 1, 100, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Fresh cut: how long it mows"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Fresh cut: how far ahead it sucks them in"), TEXT("m"), 0.5, 0, 20, 1);
		Flag(P, FNewCars::bNormalOnesToo, "MowerNormalOnes", TEXT("Fresh cut: normal surfers fit in too, not only small ones"));
		Line(P, Car, TEXT("HabitValue"), TEXT("Mown down: a bale at most every, 0 is off"), TEXT("s"), 0.1, 0, 10, 1);
		Line(P, Car, TEXT("HabitHealthShare"), TEXT("Mown down: how much of their health a bale costs"), TEXT("%"), 5, 0, 100, 0);
		Line(P, FNewCars::BaleSpeed, "MowerBaleSpeed", TEXT("Hay bales: how fast they shoot out"), TEXT("m/s"), 1, 2, 40, 0);
		Line(P, FNewCars::StripeStays, "MowerStripe", TEXT("Mown stripe: how long it stays"), TEXT("s"), 1, 0, 60, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Compost: health a bale gives a tower"), TEXT("%"), 1, 0, 100, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Compost: how close it has to roll"), TEXT("m"), 0.5, 1, 15, 1);
		Rest(P, Me, Car);
		Line(P, FNewCarTry::Deck, "MowerDeck", TEXT("Look: mowing deck down and flap open"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Bag, "MowerBag", TEXT("Look: grass bag at least this full"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Wild, "NewCarsWild", TEXT("Look: how wild loose parts wobble, on all new cars"), TEXT("%"), 10, 0, 300, 0);
		P.Switch(TEXT("Favorite grounds also count for the older cars"), "NewCarsOlder", [] { return FNewCars::bOlderCars; }, [](bool b) { FNewCars::bOlderCars = b; }).Starts(1);
	}, Works);

	static FTunePageMaker BumperCar(TEXT("Bumper car"), 45, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("BumperCar");
		Start(P, Me, Car, TEXT("DingDing"));
		const auto Bump = [&P, Me](const TCHAR* Text, float X, float Y) { P.Action(Text, [Me, X, Y] { if (ARoundGame* G = TowerTry::Round(Me->World())) FNewCars::TryBump(*G, FVector2f(X, Y)); }); };
		Bump(TEXT("Bump from the front"), 1, 0);
		Bump(TEXT("Bump from the back"), -1, 0);
		Bump(TEXT("Bump from the left"), 0, -1);
		Bump(TEXT("Bump from the right"), 0, 1);
		Line(P, FNewCars::BounceKeep, "BumperKeeps", TEXT("Walls: speed it keeps when it bounces off"), TEXT("%"), 5, 0, 150, 0);
		Line(P, FNewCars::BounceFrom, "BumperFrom", TEXT("Walls: slowest bump that still bounces"), TEXT("m/s"), 0.5, 0.5, 20, 1);
		Line(P, FNewCars::BounceTurn, "BumperTurns", TEXT("Walls: how much it turns to its new way"), TEXT("%"), 10, 0, 200, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Ding ding: how long the ride is"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickValue"), TEXT("Ding ding: faster and harder with each of five bumps"), TEXT("%"), 1, 0, 50, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Bouncy castle: how hard a tower throws surfers back"), TEXT("%"), 10, 0, 300, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Bouncy castle: how close counts as touching"), TEXT("m"), 0.5, 1, 20, 1);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Bouncy castle: how long it stays"), TEXT("s"), 1, 0, 60, 0);
		Rest(P, Me, Car);
		const TCHAR* const Sides[] = { TEXT("Look: ring pressed in at the front"), TEXT("Look: ring pressed in at the back"), TEXT("Look: ring pressed in on the left"), TEXT("Look: ring pressed in on the right"), TEXT("Look: ring puffed up") };
		for (int32 i = 0; i < 5; ++i) Line(P, FNewCarTry::Ring[i], FName(*FString::Printf(TEXT("BumperRing%d"), i)), Sides[i], TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::PoleLean, "BumperPoleLean", TEXT("Look: how far the pole leans, 0 lets it swing"), TEXT("°"), 1, 0, 30, 0);
		Line(P, FNewCarTry::PoleWay, "BumperPoleWay", TEXT("Look: which way, 0 is ahead and 90 is right"), TEXT("°"), 15, 0, 360, 0);
		Flag(P, FNewCarTry::bBulbs, "BumperBulbs", TEXT("Look: light bulbs"));
		Flag(P, FNewCarTry::bRacks, "BumperRacks", TEXT("Look: all weapon racks, on the lawnmower, the swan, the dragster and the piano too"));
		Flag(P, FNewCarTry::bBoard, "NewCarsBoard", TEXT("Look: surfboard under it, on all new cars"));
		Flag(P, FNewCarTry::bGhost, "NewCarsGhost", TEXT("Look: its ghost 7 m behind it, on all new cars"));
	}, Works);

	static FTunePageMaker SwanBoat(TEXT("Swan pedal boat"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("SwanBoat");
		Start(P, Me, Car, TEXT("UglyTakeoff"));
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Ugly takeoff: how long it glides"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Ugly takeoff: how far its wings blow them away"), TEXT("m"), 1, 1, 30, 0);
		Line(P, FNewCars::FlyHigh, "SwanHigh", TEXT("Ugly takeoff: how high it flies"), TEXT("m"), 0.5, 1, 15, 1);
		Line(P, FNewCars::FlyDownhill, "SwanDownhill", TEXT("Ugly takeoff: how closely it follows a road that goes downhill"), TEXT("%"), 10, 0, 150, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Long neck: extra reach for towers"), TEXT("%"), 5, 0, 200, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Long neck: how close they have to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
		Line(P, FNewCarTry::Wings, "SwanWings", TEXT("Look: wings open"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Flap, "SwanFlap", TEXT("Look: how hard they flap"), TEXT("%"), 10, 0, 100, 0);
		P.Choice(TEXT("Look: its face"), "SwanFace", [] { return TArray<FString>{ TEXT("Whatever fits"), TEXT("Insulted"), TEXT("Eyes shut"), TEXT("Shocked"), TEXT("Honk") }; }, [] { return FNewCarTry::Face; }, [](int32 To) { FNewCarTry::Face = To; }).Starts(0);
		Line(P, FNewCarTry::Pedals, "SwanPedals", TEXT("Look: how fast it pedals"), TEXT("%"), 10, 0, 300, 0);
		Flag(P, FNewCarTry::bLilyPad, "SwanLilyPad", TEXT("On water: rides on its lily pad with the frog, and sinks when it is slow"));
	}, Works);

	static FTunePageMaker Dragster(TEXT("Dragster"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("Dragster");
		Start(P, Me, Car, TEXT("ParasolBrake"));
		Line(P, FNewCars::ParasolStop, "DragsterStop", TEXT("Parasol brake: how long it takes to stop"), TEXT("s"), 0.05, 0.1, 3, 2);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Parasol brake: how long it stays fast afterwards"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Parasol brake: how far the exhaust reaches"), TEXT("m"), 1, 1, 40, 0);
		Line(P, Car, TEXT("HabitValue"), TEXT("Slipstream: from which speed"), TEXT("m/s"), 1, 0, 40, 0);
		Line(P, Car, TEXT("HabitRadius"), TEXT("Slipstream: how far to each side, 0 is off"), TEXT("m"), 0.5, 0, 20, 1);
		Line(P, Car, TEXT("HabitHealthShare"), TEXT("Slipstream: how much of their health it costs"), TEXT("%"), 1, 0, 100, 0);
		Line(P, FNewCars::SlipPull, "DragsterSlipPull", TEXT("Slipstream: how hard it pulls"), TEXT("%"), 10, 0, 300, 0);
		Line(P, FNewCars::SlipGhosts, "DragsterSlipGhosts", TEXT("Slipstream of its ghost cars, 0 is off"), TEXT("%"), 10, 0, 300, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Burnt rubber: how much slower surfers walk on it"), TEXT("%"), 5, 0, 90, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Burnt rubber: how close to a tower it leaves marks"), TEXT("m"), 5, 0, 200, 0);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Burnt rubber: how long the marks stay"), TEXT("s"), 1, 0, 60, 0);
		Rest(P, Me, Car);
		Line(P, FNewCarTry::NoseUp, "DragsterNoseUp", TEXT("Look: how high the nose comes up when it boosts"), TEXT("°"), 1, 0, 8, 0);
		Line(P, FNewCarTry::Nose, "DragsterNose", TEXT("Look: hold the nose up"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Umbrella, "DragsterUmbrella", TEXT("Look: umbrella open"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Blown, "DragsterBlown", TEXT("Look: umbrella blown inside out"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Mouth, "DragsterMouth", TEXT("Look: the engine's mouth open"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Hat, "DragsterHat", TEXT("Look: the hat off the engine"), TEXT("%"), 10, 0, 100, 0);
	}, Works);

	static FTunePageMaker StretchLimo(TEXT("Stretch limo"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("StretchLimo");
		Start(P, Me, Car, TEXT("RedCarpet"));
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Red carpet: how long it lies there"), TEXT("s"), 0.5, 1.5, 20, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Red carpet: how long it is"), TEXT("m"), 1, 8, 80, 0);
		Line(P, Car, TEXT("TrickValue"), TEXT("Red carpet: how much faster the limo is on it"), TEXT("%"), 10, 0, 200, 0);
		Flag(P, FNewCars::bSweep, "LimoSweeps", TEXT("Drifting: the back end sweeps surfers off the road"));
		Line(P, FNewCars::SweepPower, "LimoSweepPower", TEXT("Drifting: how far they fly"), TEXT("%"), 10, 0, 300, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("VIP tower: extra XP for everyone it beats"), TEXT("%"), 10, 0, 500, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("VIP tower: how close it has to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
		Line(P, FNewCarTry::Unrolled, "LimoUnrolled", TEXT("Look: carpet rolled off its roll"), TEXT("%"), 10, 0, 100, 0);
		Flag(P, FNewCarTry::bFamous, "LimoFamous", TEXT("Look: the star in the hot tub"));
	}, Works);
}
#endif
