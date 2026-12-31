#include "Arsenal.h"
#include "FxField.h"
#include "DrivingEffects.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TuneMenu.h"
#include "TunePanel.h"
#include "WeaponCalm.h"
#include "WeaponClear.h"
#include "WeaponStage.h"
#include "WeaponTrick.h"

namespace
{
	/** A share from data/rules.csv, in percent. */
	void Share(FTunePage& P, const TCHAR* Text, FName Key, FCalmNumber& N, double Step, double Most)
	{
		P.Number(Text, TEXT("%"), Key, Step, 0, Most, 0, [&N] { return N.Now() * 100.0; }, [&N](double V) { N.Mine = FMath::IsNearlyEqual(float(V / 100.0), N.Usual(), 0.001f) ? -1.f : float(V / 100.0); }).Starts(N.Usual() * 100.0);
	}

	/** Any other number from there. */
	void Number(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Key, FCalmNumber& N, double Step, double Most, int32 Digits)
	{
		P.Number(Text, Unit, Key, Step, 0, Most, Digits, [&N] { return N.Now(); }, [&N](double V) { N.Mine = FMath::IsNearlyEqual(float(V), N.Usual(), 0.001f) ? -1.f : float(V); }).Starts(N.Usual());
	}

	AArsenal* Arms(const UTunePanel* Me)
	{
		const UWorld* W = Me ? Me->World() : nullptr;
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		ARoundGame* R = C ? C->GetRound() : nullptr;
		return R ? R->Arms() : nullptr;
	}

	/** Where in the line "All weapons on the car" the car is right now. The last entry is a mix. */
	int32 AllAt(const UTunePanel* Me)
	{
		const AArsenal* A = Arms(Me);
		int32 Same = 0;
		if (A) for (const FCarried& C : A->Load.Weapons)
		{
			const int32 N = A->Load.IsEvolved(C.Name) ? 6 : C.Level;
			if (Same && N != Same) return 6;
			Same = N;
		}
		return Same ? Same - 1 : 6;
	}
	void SetAll(const UTunePanel* Me, int32 Which)
	{
		AArsenal* A = Arms(Me);
		if (!A || Which > 5) return;
		TArray<FName> Names;
		for (const FCarried& C : A->Load.Weapons) Names.Add(C.Name);
		for (const FName N : Names) A->Load.Give(N, Which + 1);
		A->Refresh();
	}
}

/** F1: what weapons do so that the start of a round is calm, the end is wild, and the driver still sees the road. */
static FTunePageMaker DriversViewLines(TEXT("Driver's view"), 45, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	// The first two keep their places, because the menu saves the number.
	P.Choice(TEXT("Weapons while driving"), "ViewCalm", [] { return TArray<FString>{ TEXT("Small at first, huge at the end"), TEXT("As they were on 23 December"), TEXT("The first calm version: only smaller") }; },
		[] { return !FCalmView::bOn ? 1 : FCalmView::bGrows ? 0 : 2; }, [](int32 I) { FCalmView::bOn = I != 1; FCalmView::bGrows = I != 2; }).Starts(0);
	P.Switch(TEXT("Keep the driving line clear"), "ViewDrivingLine", [] { return FDrivingEffects::bOn; }, [](bool b) { FDrivingEffects::bOn = b; }).Starts(1);
	P.Switch(TEXT("Thin tower beams and bolts across the driving line"), "ViewTowerBeams", [] { return FDrivingEffects::bTowerBeams; }, [](bool b) { FDrivingEffects::bTowerBeams = b; }).Starts(1);
	P.Switch(TEXT("Thin mirror beams and washing lines over the car"), "ViewWeaponBeams", [] { return FDrivingEffects::bWeaponBeams; }, [](bool b) { FDrivingEffects::bWeaponBeams = b; }).Starts(1);
	P.Switch(TEXT("Fade tornado spray close to the camera"), "ViewNearJets", [] { return FDrivingEffects::bNearJets; }, [](bool b) { FDrivingEffects::bNearJets = b; }).Starts(1);
	P.Switch(TEXT("Show boss warnings over weapon rings"), "ViewBossMarks", [] { return FDrivingEffects::bWarnings; }, [](bool b) { FDrivingEffects::bWarnings = b; }).Starts(1);
	P.Switch(TEXT("Show who hit you on the life ring"), "ViewHitSource", [] { return FDrivingEffects::bHitSource; }, [](bool b) { FDrivingEffects::bHitSource = b; }).Starts(1);
	P.Choice(TEXT("All weapons on the car"), NAME_None, [] { return TArray<FString>{ TEXT("level 1"), TEXT("level 2"), TEXT("level 3"), TEXT("level 4"), TEXT("level 5"), TEXT("mini evolutions"), TEXT("mixed") }; }, [Me] { return AllAt(Me); }, [Me](int32 I) { SetAll(Me, I); }).Rules().Live();
	P.Choice(TEXT("The limits below, as if the round were"), "ViewPretend", [] { return TArray<FString>{ TEXT("as far as it is"), TEXT("at the start"), TEXT("in the middle"), TEXT("at the end") }; },
		[] { return FCalmView::Pretend < 0.f ? 0 : 1 + FMath::RoundToInt(FCalmView::Pretend * 2.f); }, [](int32 I) { FCalmView::Pretend = I < 1 ? -1.f : (I - 1) * 0.5f; }).Starts(0);
	P.Number(TEXT("Weapons take so much of the picture right now"), TEXT("%"), NAME_None, 1, 0, 100, 0, [] { return FCalmView::Takes * 100.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("Without fading it would be"), TEXT("%"), NAME_None, 1, 0, 1000, 0, [] { return FCalmView::Wants * 100.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("They cover so much of the road ahead right now"), TEXT("%"), NAME_None, 1, 0, 100, 0, [] { return FCalmView::Does * 100.0; }, [](double) {}).OnlyShown();
	P.Number(TEXT("Without fading it would be"), TEXT("%"), NAME_None, 1, 0, 100, 0, [] { return FCalmView::Would * 100.0; }, [](double) {}).OnlyShown();
	Share(P, TEXT("Show around shots and hits: level 1"), "ViewShow1", FCalmView::Shows[0], 5, 300);
	Share(P, TEXT("Show at level 2"), "ViewShow2", FCalmView::Shows[1], 5, 300);
	Share(P, TEXT("Show at level 3"), "ViewShow3", FCalmView::Shows[2], 5, 300);
	Share(P, TEXT("Show at level 4"), "ViewShow4", FCalmView::Shows[3], 5, 300);
	Share(P, TEXT("Show at level 5"), "ViewShow5", FCalmView::Shows[4], 5, 300);
	Share(P, TEXT("Show of mini evolutions and merges"), "ViewShow6", FCalmView::Shows[5], 5, 300);
	Share(P, TEXT("Size of big weapons: level 1"), "ViewSize1", FCalmView::Sizes[0], 5, 200);
	Share(P, TEXT("Size at level 2"), "ViewSize2", FCalmView::Sizes[1], 5, 200);
	Share(P, TEXT("Size at level 3"), "ViewSize3", FCalmView::Sizes[2], 5, 200);
	Share(P, TEXT("Size at level 4"), "ViewSize4", FCalmView::Sizes[3], 5, 200);
	Share(P, TEXT("Size at level 5"), "ViewSize5", FCalmView::Sizes[4], 5, 200);
	Share(P, TEXT("Small ones like crabs, bubbles and coconuts are at level 1 at least so big"), "ViewSmallest", FWeaponStage::Smallest, 5, 150);
	Share(P, TEXT("Lights around the mini evolutions"), "ViewTrickLights", FWeaponStage::Lights, 10, 300);
	Share(P, TEXT("Ghost cars, meteors and the roof tower's shots grow so much more until level 5"), "ViewBigEnd", FWeaponStage::Ends, 10, 200);
	Share(P, TEXT("Beams and tails that show whom small and far things hit"), "ViewHitBeams", FWeaponStage::Beams, 10, 300);
	Share(P, TEXT("Merged tornadoes without a model: thin jets, 0 is the big cloud from before"), "ViewTwisters", FWeaponStage::Twisters, 10, 300);
	Share(P, TEXT("Tornadoes from towers as clear jets, 0 is the single spinning piece"), "ViewTowerTwisters", FWeaponStage::Funnels, 10, 300);
	Share(P, TEXT("Weapons in the way get smaller and stay solid, and rings fade without dots. 0 is the dots from before"), "ViewSolid", FClearFight::Solid, 100, 100);
	Share(P, TEXT("Beaten surfers, animals and the finale shrink away, 0 turns them into dots as before"), "ViewShrinkAway", FClearFight::Leaving, 100, 100);
	Share(P, TEXT("Line on the ground where something small hits further than it looks"), "ViewMark", FCalmView::Marks, 5, 100);
	P.Switch(TEXT("Wide rings of towers and bosses are only a line"), "ViewThinRings", [] { return AFxField::bThinRings; }, [](bool b) { AFxField::bThinRings = b; }).Starts(1);
	P.Switch(TEXT("What goes beyond a limit fades"), "ViewFade", [] { return FDriversView::bFade; }, [](bool b) { FDriversView::bFade = b; }).Starts(1);
	Share(P, TEXT("All weapons may take so much of the picture: at the start"), "ViewPicture0", FCalmView::Picture[0], 1, 100);
	Share(P, TEXT("Of the picture in the middle of the round"), "ViewPicture1", FCalmView::Picture[1], 1, 100);
	Share(P, TEXT("Of the picture at the end"), "ViewPicture2", FCalmView::Picture[2], 5, 100);
	Share(P, TEXT("All weapons may cover so much of the road ahead: at the start"), "ViewMost0", FCalmView::Most[0], 5, 100);
	Share(P, TEXT("Of the road in the middle of the round"), "ViewMost1", FCalmView::Most[1], 5, 100);
	Share(P, TEXT("Of the road at the end"), "ViewMost2", FCalmView::Most[2], 5, 100);
	Share(P, TEXT("At least so much is left of whatever fades"), "ViewLeast", FCalmView::Least, 5, 100);
	P.Switch(TEXT("Surfers keep their own colors in a fight"), "ViewClear", [] { return FClearFight::bOn; }, [](bool b) { FClearFight::bOn = b; }).Starts(1);
	Share(P, TEXT("Hit again right after a hit, they turn so white"), "ViewFlash", FClearFight::Again, 10, 100);
	Number(P, TEXT("In between they keep their own colors for"), TEXT("s"), "ViewFlashRest", FClearFight::Rest, 0.1, 3, 1);
	Number(P, TEXT("So many may flash at once before everybody flashes less"), TEXT(""), "ViewFlashes", FClearFight::Flashes, 2, 100, 0);
	Share(P, TEXT("Ice blue on somebody frozen"), "ViewIce", FClearFight::Ice, 5, 100);
	Share(P, TEXT("Ice blue on somebody slow from the cold"), "ViewCold", FClearFight::Cold, 5, 100);
	Number(P, TEXT("Splashes in a second that stay as big as they are"), TEXT(""), "ViewSplashes", FClearFight::Splashes, 2, 200, 0);
	P.Switch(TEXT("Faded weapons right in front of the camera disappear instead of leaving dots"), "ViewNoDots", [] { return FClearFight::bNoDots; }, [](bool b) { FClearFight::bNoDots = b; }).Starts(1);
	P.Switch(TEXT("Octopus arms and water hands stay low until there's somebody to grab"), "ViewRests", [] { return FClearFight::bRests; }, [](bool b) { FClearFight::bRests = b; }).Starts(1);
	P.Number(TEXT("Octopus arms get thicker with their length only up to, 18 is as before"), TEXT(" m"), "ViewArmFat", 1, 4, 18, 0, [] { return AArsenal::ArmFat * 9.0; }, [](double V) { AArsenal::ArmFat = float(V / 9.0); }).Starts(9);
	P.Switch(TEXT("Weapons leave the picture when the round is over"), "ViewEnds", [] { return FCalmView::bEnds; }, [](bool b) { FCalmView::bEnds = b; }).Starts(1);
	P.Number(TEXT("Whale: how much is left of her when she hides the road"), TEXT("%"), "ViewLeft", 5, 0, 100, 0, [] { return FDriversView::Left * 100.0; }, [](double V) { FDriversView::Left = float(V / 100.0); }).Starts(22);
	P.Number(TEXT("Whale: she keeps out of the car's way for the next"), TEXT("s"), "ViewAhead", 0.2, 0, 6, 1, [] { return FDriversView::Ahead; }, [](double V) { FDriversView::Ahead = float(V); }).Starts(3.2);
}, FTricks::Shown);
