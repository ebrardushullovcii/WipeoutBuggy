// The F1 pages of the five newest cars, one for each. Every number they have in data/car_extras.csv is here and works right away, and so is everything that
// can be tried out: the trick on any car, the parts that move, and the bumps. How they drive is on the page "Driving", which always shows the car you're in.
#include "NewCars.h"

#if defined(WB_NEW_CARS)
#include "EngineSound.h"
#include "NewCarLooks.h"
#include "TowerTry.h"

namespace NewCarPages
{
	/** A line for one number of the table. Shares are shown as percent. */
	static void Line(FTunePage& P, FName Car, const TCHAR* Column, const TCHAR* Text, const TCHAR* Unit, double Step, double Least, double Most, int32 Digits)
	{
		const FName Of(Column);
		const double As = FCString::Strcmp(Unit, TEXT("%")) == 0 ? 100. : 1.;
		P.Number(Text, Unit, FName(*(Car.ToString() + Column)), Step, Least, Most, Digits, [Car, Of, As] { return FNewCars::Num(Car, Of) * As; }, [Car, Of, As](double V) { FNewCars::Set(Car, Of, float(V / As)); }).Starts(FNewCars::Usual(Car, Of) * As);
	}
	/** What a value in the code was before the menu changed it. The editor plays more than once without starting again, so ask only the first time. */
	static double First(FName Key, double Is) { static TMap<FName, double> All; return All.FindOrAdd(Key, Is); }
	/** A line for a value in the code. Mine has to be static. */
	static void Line(FTunePage& P, float& Mine, FName Key, const TCHAR* Text, const TCHAR* Unit, double Step, double Least, double Most, int32 Digits)
	{
		float* It = &Mine;
		const double As = FCString::Strcmp(Unit, TEXT("%")) == 0 ? 100. : 1.;
		P.Number(Text, Unit, Key, Step, Least, Most, Digits, [It, As] { return *It * As; }, [It, As](double V) { *It = float(V / As); }).Starts(First(Key, FMath::RoundToDouble(Mine * As * 1000.) / 1000.));
	}
	static void Flag(FTunePage& P, bool& Mine, FName Key, const TCHAR* Text)
	{
		bool* It = &Mine;
		P.Switch(Text, Key, [It] { return *It; }, [It](bool b) { *It = b; }).Starts(First(Key, Mine ? 1 : 0));
	}

	/** On whatever car this is, right now. "Trick on the button" on the page "Trick" shows it, and brings the car's own back. */
	static void Do(UTunePanel* Me, FName Trick)
	{
		ARoundGame* G = TowerTry::Round(Me->World());
		if (!G || !G->Car()) return;
		if (FCarTrick::Forced != Trick) { G->Trick.Drop(*G); FCarTrick::Forced = Trick; G->ResetTrick(); }
		if (G->Trick.IsOn()) return;
		G->Trick.MakeReady();
		if (!G->Trick.Press(*G)) Me->Say(TEXT("Not here. It needs wheels on the ground, and the carpet needs room ahead"));
	}

	/** What every one of the five pages starts with. */
	static void Start(FTunePage& P, UTunePanel* Me, FName Car, const TCHAR* Trick)
	{
		P.Action(TEXT("Drive it now, and back"), [Me, Car]
		{
			ABuggyPawn* Mine = Me->Buggy();
			if (!Mine) return;
			if (FCarModel::Of(Car).Name != Car) { Me->Say(TEXT("This car isn't in yet")); return; }
			Mine->DriveThis(Mine->Model().Name == Car ? FName("Buggy") : Car);
		}, [Me, Car]
		{
			const ABuggyPawn* Mine = Me->Buggy();
			return !Mine || Mine->Model().Name != Car ? FString() : FString(Mine->HasPlainLooks() ? TEXT("you're in it, plain shapes until its model is imported") : TEXT("you're in it"));
		});
		const FName Kind(Trick);
		P.Action(TEXT("Its trick: now, on any car"), [Me, Kind] { Do(Me, Kind); }, [Car] { const FDataRow* R = FGameData::Get().Table("car_extras").Find(Car); return R ? R->Text("TrickWhat") : FString(); });
		P.Action(TEXT("A crowd ahead"), [Me] { if (ARoundGame* G = TowerTry::Round(Me->World())) G->DropSurfers(60, "SmallSurfer"); });
		P.Action(TEXT("A crowd of normal ones ahead"), [Me] { if (ARoundGame* G = TowerTry::Round(Me->World())) G->DropSurfers(40); });
	}
	/** The car's own sounds that you'd have to drive for. Its engine runs anyway, and the trick brings its own. */
	static void Hear(FTunePage& P, UTunePanel* Me, FName Car)
	{
		const auto Once = [&P, Me, Car](const TCHAR* Text, FCarVoice::ECue Cue)
		{
			P.Action(Text, [Me, Car, Cue]
			{
				ABuggyPawn* Mine = Me->Buggy();
				if (!Mine || Mine->Model().Name != Car) Me->Say(TEXT("Drive it first, with the line at the top"));
				else if (!Mine->GetSound()->HasVoice()) Me->Say(TEXT("Its sounds aren't imported yet"));
				else Mine->GetSound()->Cue(Cue, 1.f);
			});
		};
		Once(TEXT("Sound: landing"), FCarVoice::Land);
		Once(TEXT("Sound: boost lights up"), FCarVoice::BoostStart);
		Once(TEXT("Sound: you let go of the gas"), FCarVoice::Lid);
#if defined(WB_CAR_GEARS)
		P.Number(TEXT("Sound: gears you hear, 0 is none"), TEXT(""), FName(*(Car.ToString() + TEXT("Gears"))), 1, 0, 8, 0, [Car] { return FCarVoice::Gears(Car); }, [Car](double V) { FCarVoice::Gears(Car) = float(V); }).Starts(First(FName(*(Car.ToString() + TEXT("Gears"))), FCarVoice::Gears(Car)));
#endif
	}
	/** And what they all end with: favorite ground, and the numbers every trick has. */
	static void Rest(FTunePage& P, UTunePanel* Me, FName Car)
	{
		Line(P, Car, TEXT("TrickEvery"), TEXT("Trick: rest until the next one"), TEXT("s"), 1, 0, 60, 0);
		Line(P, Car, TEXT("TrickHealthShare"), TEXT("Trick: health it takes from surfers"), TEXT("%"), 5, 0, 200, 0);
		Line(P, Car, TEXT("TrickBossShare"), TEXT("Trick: health it takes from bosses"), TEXT("%"), 0.5, 0, 50, 1);
		Line(P, Car, TEXT("FavoriteBoost"), TEXT("Favorite ground: how much boost fills there"), TEXT("%"), 10, 100, 400, 0);
		P.Action(TEXT("What it stands on right now"), [] {}, [Me] { return FNewCars::Say(TowerTry::Round(Me->World())); });
		Hear(P, Me, Car);
	}
	static bool Works(UWorld* W) { return TowerTry::Round(W) != nullptr; }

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
		Line(P, FNewCars::BaleSpeed, "MowerBaleSpeed", TEXT("Hay bales: how fast they shoot out"), TEXT("m/s"), 1, 2, 40, 0);
		Line(P, FNewCars::StripeStays, "MowerStripe", TEXT("Mown stripe: how long it stays"), TEXT("s"), 1, 0, 60, 0);
		Line(P, Car, TEXT("TowerBonusValue"), TEXT("Compost: health a bale gives a tower"), TEXT("%"), 1, 0, 100, 0);
		Line(P, Car, TEXT("TowerBonusRadius"), TEXT("Compost: how close it has to roll"), TEXT("m"), 0.5, 1, 15, 1);
		Rest(P, Me, Car);
		Line(P, FNewCarTry::Deck, "MowerDeck", TEXT("Look: mowing deck down and flap open"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Bag, "MowerBag", TEXT("Look: grass bag at least this full"), TEXT("%"), 10, 0, 100, 0);
		Line(P, FNewCarTry::Wild, "NewCarsWild", TEXT("Look: how wild loose parts wobble, on all five new cars"), TEXT("%"), 10, 0, 300, 0);
		Flag(P, FNewCars::bOlderCars, "NewCarsOlder", TEXT("Favorite grounds also count for the older cars"));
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
		Flag(P, FNewCarTry::bRacks, "BumperRacks", TEXT("Look: all weapon racks, on the lawnmower, the swan and the dragster too"));
		Flag(P, FNewCarTry::bBoard, "NewCarsBoard", TEXT("Look: surfboard under it, on all five new cars"));
		Flag(P, FNewCarTry::bGhost, "NewCarsGhost", TEXT("Look: its ghost 7 m behind it, on all five new cars"));
	}, Works);

	static FTunePageMaker SwanBoat(TEXT("Swan boat"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const FName Car("SwanBoat");
		Start(P, Me, Car, TEXT("UglyTakeoff"));
		Line(P, Car, TEXT("TrickSeconds"), TEXT("Ugly takeoff: how long it glides"), TEXT("s"), 0.5, 0.5, 15, 1);
		Line(P, Car, TEXT("TrickRadius"), TEXT("Ugly takeoff: how far its wings blow them away"), TEXT("m"), 1, 1, 30, 0);
		Line(P, FNewCars::FlyHigh, "SwanHigh", TEXT("Ugly takeoff: how high it flies"), TEXT("m"), 0.5, 1, 15, 1);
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
