// The Endless page of the F1 menu: start it, set off every reaction, and change its numbers. Numbers come from data/endless.csv.
#include "BuggyPawn.h"
#include "Endless.h"
#include "EndlessScreen.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace EndlessPage
{
	static ARoundController* Player(const UWorld* W) { return W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; }
	static AEndless* Get(const UWorld* W) { const ARoundController* C = Player(W); return C ? AEndless::Of(C->GetRound()) : nullptr; }

	static int32 Pick = 0;
	static TArray<FString> Names()
	{
		TArray<FString> Out;
		for (const FReactionInfo& I : AEndless::Reactions()) Out.Add(FString::Printf(TEXT("%s (%s + %s)"), *I.DisplayName, SEndlessScreen::StateName(I.First), SEndlessScreen::StateName(I.Second)));
		return Out;
	}

	/** A number from data/endless.csv. It counts right away. */
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits, double Usual)
	{
		const FDataRow* R = FGameData::Get().Table("endless").Find(Name);
		P.Number(Text, Unit, FName(*(TEXT("Endless_") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(AEndless::Num(Name)); }, [Name](double V) { AEndless::SetNum(Name, float(V)); }).Starts(R ? double(R->Num("Value")) : Usual);
	}

	static FTunePageMaker Page(TEXT("Endless"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Get(Me->World()); };

		P.Action(TEXT("Start endless right now"), [Me, G]
		{
			const ARoundController* C = Player(Me->World());
			const AEndless* E = G();
			if (!C || !E) return;
			if (E->Game()->IsEndless()) { Me->Say(TEXT("You're already in endless")); return; }
			if (C->Menu()) C->Menu()->SkipToEndless(); else Me->Say(TEXT("Only in a round that was started from the menu"));
		}, [G] { const AEndless* E = G(); return E && E->Game()->IsEndless() ? FString::Printf(TEXT("on, %d extra waves done"), E->Game()->ExtraCleared()) : FString(TEXT("off")); });
		P.Action(TEXT("Open the swap screen"), [Me, G]
		{
			const AEndless* E = G();
			if (E && E->CanSwap() && E->Screen()) E->Screen()->Open(true); else Me->Say(TEXT("It opens in endless. Without nonstop waves only between two of them"));
		});

		// ---- reactions
		P.Choice(TEXT("Set off a reaction near the car (Enter)"), NAME_None, [] { return Names(); }, [] { return Pick; }, [](int32 i) { Pick = i; })
			.OnEnter([G] { if (AEndless* E = G()) E->Try((EReaction)FMath::Clamp(Pick, 0, (int32)EReaction::Num - 1)); });
		P.Switch(TEXT("Gold crown: the real one"), "EndlessRealCrown", [] { return AEndless::bRealCrown; }, [](bool b) { AEndless::bRealCrown = b; }).Starts(1);
		P.Switch(TEXT("Gold crown: on every tower"), "EndlessCrownAll", [] { return AEndless::bCrownAll; }, [](bool b) { AEndless::bCrownAll = b; }).Starts(0);
		P.Number(TEXT("Gold crown: size"), TEXT("%"), "EndlessCrownSize", 5, 25, 300, 0, [] { return AEndless::CrownSize * 100.0; }, [](double V) { AEndless::CrownSize = float(V / 100.0); }).Starts(100);
		P.Switch(TEXT("Gold crown: kicking legs"), "EndlessCrownKicks", [] { return AEndless::bCrownKicks; }, [](bool b) { AEndless::bCrownKicks = b; }).Starts(1);
		P.Action(TEXT("Gold crown: play the landing now"), [] { AEndless::bCrownLandNow = true; });
		P.Switch(TEXT("Popsicle: the real ice pop"), "EndlessIcePop", [] { return ACrowd::bIcePop; }, [](bool b) { ACrowd::bIcePop = b; }).Starts(1);
		P.Choice(TEXT("Popsicle: flavour"), "EndlessPopFlavor", [] { return TArray<FString>{ TEXT("Each surfer's own"), TEXT("Tropical"), TEXT("Melon"), TEXT("Lagoon") }; }, [] { return ACrowd::PopFlavor; }, [](int32 i) { ACrowd::PopFlavor = FMath::Clamp(i, 0, 3); }).Starts(0);
		P.Number(TEXT("Popsicle: how long the pop stands"), TEXT("s"), "EndlessPopStands", 0.1, 0.5, 6, 1, [] { return double(AEndless::PopStands); }, [](double V) { AEndless::PopStands = float(V); }).Starts(1);
		P.Switch(TEXT("Reactions"), "EndlessReact", [] { return AEndless::bReact; }, [](bool b) { AEndless::bReact = b; }).Starts(1);
		P.Switch(TEXT("Reactions in normal waves too"), "EndlessReactAlways", [] { return AEndless::bInNormalWaves; }, [](bool b) { AEndless::bInNormalWaves = b; }).Starts(0);
		P.Number(TEXT("Strength of reactions from the car"), TEXT("%"), "EndlessCarPower", 10, 0, 1000, 0, [] { return AEndless::CarPower * 100.0; }, [](double V) { AEndless::CarPower = float(V / 100.0); }).Starts(100);
		P.Number(TEXT("Strength of reactions from towers"), TEXT("%"), "EndlessTowerPower", 10, 0, 1000, 0, [] { return AEndless::TowerPower * 100.0; }, [](double V) { AEndless::TowerPower = float(V / 100.0); }).Starts(100);
		Line(P, TEXT("How long a state lasts"), TEXT("s"), "StateSeconds", 0.5, 0.5, 20, 1, 4);
		Line(P, TEXT("Rest between two reactions of one surfer"), TEXT("s"), "ReactionRestSeconds", 0.25, 0, 10, 2, 0.75);
		Line(P, TEXT("Most reactions at once"), TEXT(""), "MostReactions", 2, 0, 100, 0, 24);
		P.Number(TEXT("Size of the reaction's name"), TEXT("%"), "EndlessNameSize", 10, 0, 200, 0, [] { return AEndless::NameSize * 100.0; }, [](double V) { AEndless::NameSize = float(V / 100.0); }).Starts(100);
		Line(P, TEXT("How long the name stays"), TEXT("s"), "NameSeconds", 0.2, 0.4, 5, 1, 1.6);
		Line(P, TEXT("Names of reactions this close"), TEXT("m"), "NameWithin", 5, 5, 300, 0, 60);
		Line(P, TEXT("Reactions in a row: time between them"), TEXT("s"), "ChainSeconds", 0.5, 0, 10, 1, 2);
		P.Action(TEXT("Forget which reactions were seen"), [G] { if (AEndless* E = G()) E->Seen = 0; }, [G]
		{
			const AEndless* E = G();
			int32 Count = 0;
			for (int32 i = 0; E && i < (int32)EReaction::Num; ++i) Count += (E->Seen >> i) & 1;
			return FString::Printf(TEXT("%d of %d"), Count, (int32)EReaction::Num);
		});

		// ---- swapping
		Line(P, TEXT("Level of something new after a swap"), TEXT(""), "ReplacedLevel", 1, 1, 5, 0, 1);
		Line(P, TEXT("XP back when you sell a tower, as a share"), TEXT(""), "EndlessRefundShare", 0.1, 0, 2, 1, 1);
		Line(P, TEXT("XP from a chest when everything is full"), TEXT("XP"), "EndlessFullChestXp", 10, 0, 1000, 0, 40);
		Line(P, TEXT("Health from a chest when everything is full"), TEXT(""), "EndlessFullChestHealth", 5, 0, 200, 0, 25);
		P.Switch(TEXT("Undo gives a merged weapon back at the size it had grown to"), "EndlessUndoSize", [] { return AEndless::bUndoKeepsSize; }, [](bool b) { AEndless::bUndoKeepsSize = b; }).Starts(1);
		P.Switch(TEXT("Both paths of a tower to tier 6"), "EndlessBothPaths", [] { return AEndless::bBothPaths; }, [](bool b) { AEndless::bBothPaths = b; }).Starts(1);
		P.Action(TEXT("Finish both paths of the closest tower"), [Me, G]
		{
			const AEndless* E = G();
			if (!E || !E->Game()->Car()) return;
			ATowerActor* Best = nullptr;
			const FVector At = E->Game()->Car()->GetActorLocation();
			for (ATowerActor* T : E->Game()->AllTowers()) if (!Best || FVector::DistSquared2D(T->GetActorLocation(), At) < FVector::DistSquared2D(Best->GetActorLocation(), At)) Best = T;
			if (!Best) { Me->Say(TEXT("No tower yet. The Round page builds one")); return; }
			for (int32 p = 0; p < 2; ++p) while (Best->Tier[p] < 6 && Best->CanUpgrade(p)) Best->Upgrade(p);
			E->Game()->LinkTowers();
			Me->Say(Best->Tier[0] + Best->Tier[1] >= 12 ? TEXT("Both paths are finished. There's its crown") : TEXT("Only one path. The second needs endless"));
		});
	}, [](UWorld* W) { return Get(W) != nullptr; });
}
