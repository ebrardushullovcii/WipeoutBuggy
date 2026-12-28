// The finds' page of the F1 menu: go to each one, start it without waiting for a wave, and change its numbers. Numbers come from data/finds.csv.
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Finds.h"
#include "GameData.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace FindsPage
{
	static AFinds* Get(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return AFinds::Of(C ? C->GetRound() : nullptr);
	}
	static bool Shown(UWorld* W) { return Get(W) != nullptr; }

	static int32 Place = 0;
	struct FPlace { const TCHAR* Text; FName Kind; };
	static const TArray<FPlace>& Places()
	{
		static const TArray<FPlace> List = { { TEXT("Golden Duck: her nest"), "GoldenDuck" }, { TEXT("Golden Duck: her pond"), "DuckPond" }, { TEXT("Wheel of Misfortune"), "Wheel" }, { TEXT("King of the Sandcastle"), "Sandcastle" },
			{ TEXT("Leap of Shame"), "LeapOfShame" }, { TEXT("Lost cart wheel"), "CartWheel" }, { TEXT("Gnorman's first garden"), "Gnorman" } };
		return List;
	}
	static TArray<FString> PlaceNames() { TArray<FString> Out; for (const FPlace& P : Places()) Out.Add(P.Text); return Out; }

	/** The six blessings or the six curses, by name. */
	static TArray<FString> FieldNames(bool bCurse, const TCHAR* First)
	{
		TArray<FString> Out;
		if (First) Out.Add(First);
		const TArray<FWheelField>& All = AFinds::Fields();
		for (int32 i = bCurse ? 1 : 0; i < All.Num(); i += 2) Out.Add(All[i].DisplayName);
		return Out;
	}

	/** A number from data/finds.csv. It counts right away, and its key is its name in the table. */
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		const FDataRow* R = FGameData::Get().Table("finds").Find(Name);
		P.Number(Text, Unit, FName(*(TEXT("Find") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(AFinds::Num(Name)); }, [Name](double V) { AFinds::SetNum(Name, float(V)); }).Starts(R ? R->Num("Value") : Least);
	}

	static FTunePageMaker Lines(TEXT("Finds"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Get(Me->World()); };

		// ---- for all of them
		P.Choice(TEXT("Go there (Enter)"), NAME_None, [] { return PlaceNames(); }, [] { return Place; }, [](int32 i) { Place = i; })
			.OnEnter([G] { if (AFinds* F = G()) F->GoTo(Places()[FMath::Clamp(Place, 0, Places().Num() - 1)].Kind); });
		P.Switch(TEXT("A column of light on every place"), "FindShowAll", [] { return AFinds::bShowAll; }, [](bool b) { AFinds::bShowAll = b; }).Starts(0);
		P.Switch(TEXT("Shrines start any time and as often as you like"), "FindAlways", [] { return AFinds::bAlways; }, [](bool b) { AFinds::bAlways = b; }).Starts(0);
		P.Action(TEXT("All shrines work once more this round"), [G] { if (AFinds* F = G()) F->Refill(); });

		// ---- the Golden Duck
		P.Action(TEXT("Golden Duck: onto the roof"), [G] { if (AFinds* F = G()) F->DuckOnRoof(); }, [G] { const AFinds* F = G(); return F ? F->DuckText() : FString(); });
		P.Action(TEXT("Golden Duck: her reward, three epic choices"), [G] { if (AFinds* F = G()) F->WinDuck(); });
		Line(P, TEXT("Golden Duck: who hears her"), TEXT("m"), "DuckCallRadius", 5, 0, 200, 0);
		Line(P, TEXT("Golden Duck: a bump that offends her"), TEXT("m/s"), "DuckBump", 0.5, 1, 15, 1);

		// ---- the Wheel of Misfortune
		P.Action(TEXT("Wheel of Misfortune: spin now"), [G] { if (AFinds* F = G()) F->SpinNow(); }, [G] { const AFinds* F = G(); return F ? F->WheelText() : FString(); });
		P.Choice(TEXT("Wheel: next blessing (Enter takes it now)"), NAME_None, [] { return FieldNames(false, TEXT("Any")); }, [] { return AFinds::NextBlessing < 0 ? 0 : AFinds::NextBlessing / 2 + 1; }, [](int32 i) { AFinds::NextBlessing = i > 0 ? (i - 1) * 2 : -1; })
			.OnEnter([G] { if (AFinds* F = G(); F && AFinds::NextBlessing >= 0) F->Take(AFinds::NextBlessing); });
		P.Choice(TEXT("Wheel: next curse (Enter takes it now)"), NAME_None, [] { return FieldNames(true, TEXT("Any")); }, [] { return AFinds::NextCurse < 0 ? 0 : AFinds::NextCurse / 2 + 1; }, [](int32 i) { AFinds::NextCurse = i > 0 ? (i - 1) * 2 + 1 : -1; })
			.OnEnter([G] { if (AFinds* F = G(); F && AFinds::NextCurse >= 0) F->Take(AFinds::NextCurse); });
		P.Action(TEXT("Wheel: end the blessing and the curse"), [G] { if (AFinds* F = G()) F->EndWheel(); });
		Line(P, TEXT("Wheel: seconds per spin"), TEXT("s"), "WheelSpinSeconds", 0.5, 1, 12, 1);
		Line(P, TEXT("Wheel: waves until the curse is over"), TEXT(""), "WheelCurseWaves", 1, 1, 10, 0);
		Line(P, TEXT("Wheel: waves until mirrored steering is over"), TEXT(""), "WheelMirrorWaves", 1, 1, 10, 0);
		P.Switch(TEXT("Wheel: a small plate at the left edge while a curse is on"), "ShowCurse", [] { return AFinds::bShowCurse; }, [](bool b) { AFinds::bShowCurse = b; }).Starts(1);

		P.Switch(TEXT("Fit the sandcastle, wheel and nest to the ground"), "FindFitGround", [] { return AFinds::bFitGround; }, [G](bool b) { AFinds::bFitGround = b; if (AFinds* F = G()) F->FitGround(); }).Starts(1);
		// ---- the King of the Sandcastle
		P.Action(TEXT("Sandcastle: its reward, a free tower upgrade"), [G] { if (AFinds* F = G()) F->WinCastle(); }, [G] { const AFinds* F = G(); return F ? F->CastleText() : FString(); });
		Line(P, TEXT("Sandcastle: seconds on top"), TEXT("s"), "CastleSeconds", 5, 5, 90, 0);
		Line(P, TEXT("Sandcastle: who comes for you"), TEXT("m"), "CastleCallRadius", 5, 0, 150, 0);
		Line(P, TEXT("Sandcastle: how hard they shove"), TEXT("m/s"), "CastleShovePower", 0.1, 0, 6, 1);

		// ---- the Leap of Shame
		P.Action(TEXT("Leap of Shame: its reward, a weapon at the highest level"), [G] { if (AFinds* F = G()) F->WinLeap(); }, [G] { const AFinds* F = G(); return F ? F->LeapText() : FString(); });
		Line(P, TEXT("Leap: the hoops are made for this speed"), TEXT("km/h"), "LeapSpeed", 2, 20, 120, 0);
		Line(P, TEXT("Leap: distance between hoops"), TEXT("m"), "LeapEvery", 0.5, 2, 15, 1);
		Line(P, TEXT("Leap: size of the hoops"), TEXT("m"), "LeapHoopRadius", 0.2, 2, 8, 1);

		// ---- the shopping cart. Found or hidden here only counts until the game closes
		P.Number(TEXT("Shopping cart: wheels found, until the game closes"), TEXT("of 4"), NAME_None, 1, 0, 4, 0, [G] { return double(AFinds::WheelsFound(G())); }, [G](double V) { if (AFinds* F = G()) F->SetWheels(FMath::RoundToInt(V)); });
		P.Action(TEXT("Shopping cart: drive it"), [Me]
		{
			ABuggyPawn* Car = Me->Buggy();
			if (!Car) return;
			const bool bCart = Car->Model().Name == "ShoppingCart";
			if (bCart || FCarModel::Of("ShoppingCart").Name == "ShoppingCart") Car->DriveThis(bCart ? "Buggy" : "ShoppingCart");
		}, [] { return FCarModel::Of("ShoppingCart").Name == "ShoppingCart" ? FString(TEXT("and back again")) : FString(TEXT("its model is missing")); });
		Line(P, TEXT("Shopping cart: pull to the left"), TEXT(""), "CartPull", 0.01, 0, 0.5, 2);
		Line(P, TEXT("Shopping cart: how loud it squeaks"), TEXT(""), "CartSqueak", 0.1, 0, 2, 1);

		// ---- Gnorman
		P.Switch(TEXT("Gnorman is found, until the game closes"), NAME_None, [G] { const AFinds* F = G(); return F && F->HasGnorman(); }, [G](bool b) { if (AFinds* F = G()) F->SetGnorman(b); });
		P.Action(TEXT("Gnorman: fish for a boss now"), [G] { if (AFinds* F = G()) F->FishNow(); }, [G] { const AFinds* F = G(); return F ? F->GnormanText() : FString(); });
		Line(P, TEXT("Gnorman: how close a boss has to walk past"), TEXT("m"), "GnormanReach", 2, 5, 80, 0);
		Line(P, TEXT("Gnorman: health it costs the boss"), TEXT("share"), "GnormanHealthShare", 0.05, 0, 0.9, 2);
	}, Shown);
}
