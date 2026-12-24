#pragma once

// What the F1 pages of the newest cars share: lines for numbers of the table and of the code, the trick, and the car's own sounds. For NewCarPages.cpp and HomeCarPages.cpp.
#include "NewCars.h"

#if defined(WB_NEW_CARS)
#include "EngineSound.h"
#include "NewCarLooks.h"
#include "TowerTry.h"

namespace NewCarPages
{
	/** A line for one number of the table. Shares are shown as percent. */
	inline void Line(FTunePage& P, FName Car, const TCHAR* Column, const TCHAR* Text, const TCHAR* Unit, double Step, double Least, double Most, int32 Digits)
	{
		const FName Of(Column);
		const double As = FCString::Strcmp(Unit, TEXT("%")) == 0 ? 100. : 1.;
		P.Number(Text, Unit, FName(*(Car.ToString() + Column)), Step, Least, Most, Digits, [Car, Of, As] { return FNewCars::Num(Car, Of) * As; }, [Car, Of, As](double V) { FNewCars::Set(Car, Of, float(V / As)); }).Starts(FNewCars::Usual(Car, Of) * As);
	}
	/** What a value in the code was before the menu changed it. The editor plays more than once without starting again, so ask only the first time. */
	inline double First(FName Key, double Is) { static TMap<FName, double> All; return All.FindOrAdd(Key, Is); }
	/** A line for a value in the code. Mine has to be static. */
	inline void Line(FTunePage& P, float& Mine, FName Key, const TCHAR* Text, const TCHAR* Unit, double Step, double Least, double Most, int32 Digits)
	{
		float* It = &Mine;
		const double As = FCString::Strcmp(Unit, TEXT("%")) == 0 ? 100. : 1.;
		P.Number(Text, Unit, Key, Step, Least, Most, Digits, [It, As] { return *It * As; }, [It, As](double V) { *It = float(V / As); }).Starts(First(Key, FMath::RoundToDouble(Mine * As * 1000.) / 1000.));
	}
	inline void Flag(FTunePage& P, bool& Mine, FName Key, const TCHAR* Text)
	{
		bool* It = &Mine;
		P.Switch(Text, Key, [It] { return *It; }, [It](bool b) { *It = b; }).Starts(First(Key, Mine ? 1 : 0));
	}

	/** On whatever car this is, right now. "Trick on the button" on the page "Trick" shows it, and brings the car's own back. */
	inline void Do(UTunePanel* Me, FName Trick)
	{
		ARoundGame* G = TowerTry::Round(Me->World());
		if (!G || !G->Car()) return;
		if (FCarTrick::Forced != Trick) { G->Trick.Drop(*G); FCarTrick::Forced = Trick; G->ResetTrick(); }
		if (G->Trick.IsOn()) return;
		G->Trick.MakeReady();
		if (!G->Trick.Press(*G)) Me->Say(TEXT("Not here. It needs wheels on the ground, and the carpet needs room ahead"));
	}

	/** What every one of the five pages starts with. */
	inline void Start(FTunePage& P, UTunePanel* Me, FName Car, const TCHAR* Trick)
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
	inline void Hear(FTunePage& P, UTunePanel* Me, FName Car)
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
	inline void Rest(FTunePage& P, UTunePanel* Me, FName Car)
	{
		Line(P, Car, TEXT("TrickEvery"), TEXT("Trick: rest until the next one"), TEXT("s"), 1, 0, 60, 0);
		Line(P, Car, TEXT("TrickHealthShare"), TEXT("Trick: health it takes from surfers"), TEXT("%"), 5, 0, 200, 0);
		Line(P, Car, TEXT("TrickBossShare"), TEXT("Trick: health it takes from bosses"), TEXT("%"), 0.5, 0, 50, 1);
		Line(P, Car, TEXT("FavoriteBoost"), TEXT("Favorite ground: how much boost fills there"), TEXT("%"), 10, 100, 400, 0);
		P.Action(TEXT("What it stands on right now"), [] {}, [Me] { return FNewCars::Say(TowerTry::Round(Me->World())); });
		Hear(P, Me, Car);
	}
	inline bool Works(UWorld* W) { return TowerTry::Round(W) != nullptr; }
}
#endif
