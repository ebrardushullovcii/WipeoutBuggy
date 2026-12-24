// The F1 pages of the five cars that are at home somewhere, one for each. At the top is what makes them at home, and what that is worth where the car stands right now.
#include "HomeCars.h"

#if defined(WB_NEW_CARS)
#include "NewCarLines.h"

namespace HomeCarPages
{
	using namespace NewCarPages;

	/** What every one of the five pages starts with. */
	static void Begin(FTunePage& P, UTunePanel* Me, FName Car, const TCHAR* Trick)
	{
		Start(P, Me, Car, Trick);
		P.Action(TEXT("At home: what it feels here, and what every other car feels"), [] {}, [Me] { return FHomeCars::Say(Me->Buggy()); });
	}
	static FTunePageMaker SnowCat(TEXT("Snow Cat"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("SnowCat");
		Begin(P, Me, Car, TEXT("Hairball"));
		Line(P, FHomeCars::CatIce, "CatIce", TEXT("Claws: how much of the grip that ice takes comes back"), TEXT("%"), 5, 0, 100, 0);
		Line(P, FHomeCars::BallSpeed, "CatBallSpeed", TEXT("Hairball: how fast it rolls, on top of the car"), TEXT("m/s"), 1, 4, 40, 0);
		Line(P, FHomeCars::BallGrows, "CatBallGrows", TEXT("Hairball: how much it grows with every metre"), TEXT("cm"), 0.5, 0, 30, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Hairball: the biggest it gets, from the middle"), TEXT("m"), 0.1, 0.4, 5, 1);
		Line(P, Car, TEXT("TrickValue"), TEXT("Hairball: how long it rolls"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Purring: health towers near it get back every second"), TEXT("%"), 0.1, 0, 20, 1);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Purring: how close they have to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
		Line(P, FHomeMoves::Hold, "HomeHold", TEXT("Look, this one, harvester, piano, suitcase and saucer: hold what the trick moves"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FHomeMoves::Wild, "HomeWild", TEXT("Look, the same five: how wild loose parts wobble"), TEXT("%"), 10, 0, 300, 0);
	}, Works);

	static FTunePageMaker PopcornHarvester(TEXT("Popcorn Harvester"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("PopcornHarvester");
		Begin(P, Me, Car, TEXT("HotPopcorn"));
		Line(P, FHomeCars::HarvesterCorn, "HarvesterCorn", TEXT("Reel: how much less standing corn slows it than other cars"), TEXT("%"), 5, 0, 100, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Hot popcorn: how long it sprays"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Hot popcorn: how far it flies"), TEXT("m"), 1, 2, 40, 0);
		Line(P, FHomeCars::PopcornAmount, "PopcornAmount", TEXT("Hot popcorn: how much of it you see"), TEXT("%"), 10, 0, 300, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Free samples: how long surfers at a tower stop for a snack"), TEXT("s"), 0.1, 0, 6, 1);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Free samples: time between two at the same tower"), TEXT("s"), 1, 1, 60, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Free samples: how close the tower has to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
	}, Works);

	static FTunePageMaker RunawayPiano(TEXT("Runaway Piano"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("RunawayPiano");
		Begin(P, Me, Car, TEXT("HighNote"));
		Line(P, FHomeCars::PianoLean, "PianoLean", TEXT("Heavy strings: how much of the ship's lean it feels"), TEXT("%"), 5, 0, 100, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("High note: how long she holds it, breath included"), TEXT("s"), 0.1, 0.6, 8, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("High note: how far it carries"), TEXT("m"), 1, 2, 40, 0);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Encore: time between two extra shots of a tower near it"), TEXT("s"), 0.5, 0.5, 60, 1);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Encore: how close the tower has to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
	}, Works);

	static FTunePageMaker LostLuggage(TEXT("Lost Luggage"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("LostLuggage");
		Begin(P, Me, Car, TEXT("DirtyLaundry"));
		Line(P, FHomeCars::LuggageWith, "LuggageWith", TEXT("Belts that go its way: how much of them it feels"), TEXT("%"), 10, 0, 300, 0);
		Line(P, FHomeCars::LuggageAgainst, "LuggageAgainst", TEXT("Belts that go against it: how much of them it feels"), TEXT("%"), 5, 0, 100, 0);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Dirty laundry: how long they fight with the laundry"), TEXT("s"), 0.5, 0.5, 10, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Dirty laundry: how far it flies"), TEXT("m"), 1, 2, 40, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Lost and found: how much of a tower's bar fills when it races past"), TEXT("%"), 1, 0, 100, 0);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Lost and found: time until the same tower gets more"), TEXT("s"), 1, 1, 120, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Lost and found: how close it has to race past"), TEXT("m"), 1, 1, 100, 0);
		Rest(P, Me, Car);
	}, Works);

	static FTunePageMaker FlyingSaucer(TEXT("Flying Saucer"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("FlyingSaucer");
		Begin(P, Me, Car, TEXT("TeaTime"));
		Line(P, FHomeCars::SaucerAir, "SaucerAir", TEXT("Gliding: gravity it feels in the air, compared to other cars"), TEXT("%"), 5, 20, 150, 0);
		Line(P, FHomeCars::TeaHop, "SaucerHop", TEXT("Tea time: how high it hops"), TEXT("m"), 0.2, 0.5, 12, 1);
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Tea time: how long the tea stays hot"), TEXT("s"), 0.5, 0.5, 20, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Tea time: how far it spills"), TEXT("m"), 0.5, 1, 20, 1);
		Line(P, Car, TEXT("TrickValue"), TEXT("Tea time: how much slower they walk in it"), TEXT("%"), 5, 0, 95, 0);
		Line(P, Car, TEXT("TowerBonusSeconds"), TEXT("Beam: time between two surfers it lifts at the same tower"), TEXT("s"), 0.5, 0.5, 60, 1);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Beam: how high they fly"), TEXT("%"), 10, 0, 300, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Beam: how close the tower has to be"), TEXT("m"), 5, 0, 200, 0);
		Rest(P, Me, Car);
	}, Works);
}
#endif
