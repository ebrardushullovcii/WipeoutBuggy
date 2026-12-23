// The page of the F1 menu for the merged towers.
#include "BuggyPawn.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace MergedPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* Player = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return Player ? Player->GetRound() : nullptr;
	}
	static double Away(const ARoundGame& R, const FVector& To) { return FVector::Dist2D(To, R.Car()->GetActorLocation()); }

	/** The merged tower closest to the car. */
	static FMergedAct* Closest(const ARoundGame* R, ATowerActor** Which = nullptr)
	{
		ATowerActor* Best = nullptr;
		if (R && R->Car()) for (ATowerActor* T : R->AllTowers()) if (MergedTowers::IsMerged(*T) && (!Best || Away(*R, T->GetActorLocation()) < Away(*R, Best->GetActorLocation()))) Best = T;
		if (Which) *Which = Best;
		return Best ? static_cast<FMergedAct*>(Best->Character()) : nullptr;
	}

	/** One more tower on this square, finished and for free, whatever stood there before. */
	static ATowerActor* Put(ARoundGame& R, int32 Site, FName Type)
	{
		const FTowerInfo* Info = FGameData::Get().Tower(Type);
		if (!Info || !R.Fits(Site, Type)) return nullptr;
		if (ATowerActor* Old = R.TowerAt(Site)) MergedTowers::Split(R, *Old); // takes any tower away
		R.Xp += Info->BuildXp;
		ATowerActor* T = R.Build(Site, Type);
		if (!T) { R.Xp -= Info->BuildXp; return nullptr; }
		while (T->Tier[0] < 6 && T->CanUpgrade(0)) T->Upgrade(0);
		return T;
	}

	/** Both towers on the closest pair of linked squares, and the merge on top. */
	static FString Try(ARoundGame* R, FName Name)
	{
		const TOptional<FMergeInfo> Info = MergedTowers::Info(Name);
		if (!R || !R->Car() || !Info) return TEXT("Not now");
		if (R->IsOver()) return TEXT("The round is over");
		const TArray<FTowerSite>& Sites = R->Map().Sites;
		int32 One = INDEX_NONE, Two = INDEX_NONE; bool bTurned = false;
		double Least = TNumericLimits<double>::Max();
		for (int32 i = 0; i < Sites.Num(); ++i) for (int32 k = i + 1; k < Sites.Num(); ++k)
		{
			if (!Sites[i].Group || Sites[i].Group != Sites[k].Group || FVector::Dist2D(Sites[i].Where, Sites[k].Where) > 2236.) continue;
			const double Far = Away(*R, (Sites[i].Where + Sites[k].Where) * 0.5);
			if (Far >= Least) continue;
			const bool bThis = R->Fits(i, Info->From[0]) && R->Fits(k, Info->From[1]), bOther = R->Fits(k, Info->From[0]) && R->Fits(i, Info->From[1]);
			if (bThis || bOther) { Least = Far; One = i; Two = k; bTurned = !bThis; }
		}
		if (One == INDEX_NONE) return TEXT("No two linked squares on this map fit");
		// An old merge on one of the two squares goes first.
		for (int32 i = R->AllTowers().Num() - 1; i >= 0; --i)
		{
			ATowerActor* T = R->AllTowers()[i];
			if (!MergedTowers::IsMerged(*T)) continue;
			const FMergedAct* Act = static_cast<const FMergedAct*>(T->Character());
			for (const int32 Site : { One, Two }) if (const ATowerActor* There = R->TowerAt(Site); There && Act->HasPart(*There)) { MergedTowers::Split(*R, *T); break; }
		}
		ATowerActor* First = Put(*R, bTurned ? Two : One, Info->From[0]);
		ATowerActor* Second = First ? Put(*R, bTurned ? One : Two, Info->From[1]) : nullptr;
		if (!First || !Second) return TEXT("Couldn't build the two towers");
		return MergedTowers::Merge(*R, *First, *Second) ? Info->DisplayName + (FMergedArt::Has(Name) ? TEXT("") : TEXT(", but its model isn't imported")) : FString(TEXT("Couldn't merge them, see the log"));
	}

	static int32 Which = 0;

	static FTunePageMaker Merged(TEXT("Merged towers"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		const auto Names = [] { return MergedTowers::Names(); };
		P.Choice(TEXT("Merge"), NAME_None, [Names]
		{
			TArray<FString> Out;
			for (const FName N : Names()) if (const TOptional<FMergeInfo> M = MergedTowers::Info(N)) Out.Add(M->DisplayName);
			if (Out.IsEmpty()) Out.Add(TEXT("None"));
			return Out;
		}, [] { return Which; }, [](int32 I) { Which = I; });
		P.Action(TEXT("Put it on the closest pair of squares, for free"), [G, Me, Names] { const TArray<FName> All = Names(); if (All.IsValidIndex(Which)) Me->Say(Try(G(), All[Which]), 2.5f); });
		P.Action(TEXT("Start its attack"), [G, Me] { if (FMergedAct* Act = Closest(G())) Act->Attack(); else Me->Say(TEXT("Put one somewhere first")); },
			[G] { const FMergedAct* Act = Closest(G()); return !Act ? FString(TEXT("None yet")) : Act->IsAttacking() ? Act->Merge.DisplayName + TEXT(" attacks") : Act->Merge.DisplayName; });
		P.Action(TEXT("Send 40 surfers to try it on"), [G] { if (ARoundGame* R = G()) R->DropSurfers(40); });
		P.Action(TEXT("Make everybody wet"), [G] { if (ARoundGame* R = G()) for (FSurfer& S : R->Crowd()->Surfers) S.WetUntil = R->Crowd()->Clock() + 20.; });
		P.Action(TEXT("Drive me through it"), [G, Me]
		{
			ARoundGame* R = G();
			FVector Start, Heading;
			const FMergedAct* Act = Closest(R);
			if (!Act || !Act->Way(Start, Heading)) { Me->Say(Act ? TEXT("This one has no way through") : TEXT("Put one somewhere first")); return; }
			R->Car()->PlaceAt(Start, Heading, 12.f);
		});
		P.Action(TEXT("Knock it out, or repair it"), [G, Me]
		{
			ATowerActor* T = nullptr;
			ARoundGame* R = G();
			if (!Closest(R, &T)) { Me->Say(TEXT("Put one somewhere first")); return; }
			if (T->IsKnockedOut()) { T->Repair(); R->LinkTowers(); } else { T->Health = 0.f; T->HurtTower(1.f); }
		});
		P.Action(TEXT("Split it into two towers again"), [G, Me] { ATowerActor* T = nullptr; ARoundGame* R = G(); if (Closest(R, &T)) MergedTowers::Split(*R, *T); else Me->Say(TEXT("Put one somewhere first")); });
		P.Number(TEXT("Damage"), TEXT("%"), "MergedDamage", 10, 0, 500, 0, [] { return FMerged::Damage; }, [](double V) { FMerged::Damage = V; }).Starts(100);
		P.Number(TEXT("Time between attacks"), TEXT("%"), "MergedPause", 10, 20, 300, 0, [] { return FMerged::Pause; }, [](double V) { FMerged::Pause = V; }).Starts(100);
		P.Number(TEXT("How long they are stuck"), TEXT("%"), "MergedHold", 10, 0, 300, 0, [] { return FMerged::Hold; }, [](double V) { FMerged::Hold = V; }).Starts(100);
		P.Number(TEXT("How fast waves, slush and brushes run"), TEXT("%"), "MergedSpeed", 10, 20, 300, 0, [] { return FMerged::Speed; }, [](double V) { FMerged::Speed = V; }).Starts(100);
		P.Number(TEXT("How many get the full show"), TEXT(""), "MergedShow", 1, 0, 30, 0, [] { return FMerged::Show; }, [](double V) { FMerged::Show = FMath::RoundToInt(V); }).Starts(10);
		P.Number(TEXT("Surfers it waits for"), TEXT(""), "MergedLeast", 1, 1, 30, 0, [] { return FMerged::Least; }, [](double V) { FMerged::Least = FMath::RoundToInt(V); }).Starts(5);
		P.Switch(TEXT("Calm: no fast flashing"), "MergedCalm", [] { return FMerged::bCalm; }, [](bool b) { FMerged::bCalm = b; });
		P.Switch(TEXT("Merge in normal rounds too"), "MergedAnyRound", [] { return FMerged::bAnyRound; }, [](bool b) { FMerged::bAnyRound = b; });
		P.Switch(TEXT("Merging costs nothing"), "MergedFree", [] { return FMerged::bFree; }, [](bool b) { FMerged::bFree = b; });
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
