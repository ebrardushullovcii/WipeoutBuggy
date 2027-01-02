// The page of the F1 menu for the merged towers.
#include "BuggyPawn.h"
#include "DamFinale.h"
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
			if (!ADamFinale::IsDry(*R, i) || !ADamFinale::IsDry(*R, k)) continue;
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

	static int32 Which = 0, Move = 0, Big = 0;

	/** Big enemies and bosses, as far as the data knows them. */
	static TArray<FName> BigOnes()
	{
		TArray<FName> Out;
		for (const FName N : { FName("TowerBreaker"), FName("CrowdCarrier"), FName("CarHunter"), FName("KiteSurfer"), FName("SmallSurfer"), FName("SurfVan"), FName("BoardGiant"), FName("KiteCaptain"), FName("SharkRider"), FName("SurferKing") })
			if (FGameData::Get().Enemies.Contains(N)) Out.Add(N);
		return Out;
	}

	/** One of them on the road in front of the closest merged tower, which attacks at once. */
	static FString SendBig(ARoundGame* R)
	{
		const TArray<FName> All = BigOnes();
		ATowerActor* T = nullptr;
		FMergedAct* Act = Closest(R, &T);
		if (!Act || !T->Site || !All.IsValidIndex(Big)) return TEXT("Put one somewhere first");
		if (R->IsOver() || T->IsKnockedOut()) return TEXT("Not now");
		int32 Road = INDEX_NONE;
		for (int32 r = 0; r < T->Site->Near.Num(); ++r) if (Road == INDEX_NONE || T->Site->Near[r].X < T->Site->Near[Road].X) Road = r;
		if (Road == INDEX_NONE) return TEXT("No road close enough");
		FSurfer& S = R->Crowd()->Spawn(All[Big], Road, FMath::Clamp(T->Site->Near[Road].Y, 1.f, R->Map().Roads[Road].Length() - 18.f), 0.f, R->DifficultyInfo().EnemyHealth, R->DifficultyInfo().EnemyDamage);
		// No big entrance, or the attack would be over before the boss is.
		if (S.Info->bBoss) { S.Boss.Act = EBossAct::None; S.Boss.Time = 0.f; }
		Act->Attack();
		return FString();
	}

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
		P.Choice(TEXT("One of its movements"), NAME_None, [G]
		{
			TArray<FString> Out;
			if (const FMergedAct* Act = Closest(G())) for (const FName N : FMergedArt::Clips(Act->Merge.Name)) Out.Add(N.ToString().Replace(TEXT("_"), TEXT(" ")));
			if (Out.IsEmpty()) Out.Add(TEXT("None"));
			return Out;
		}, [] { return Move; }, [](int32 I) { Move = I; });
		P.Action(TEXT("Play that movement"), [G, Me]
		{
			FMergedAct* Act = Closest(G());
			const TArray<FName> All = Act ? FMergedArt::Clips(Act->Merge.Name) : TArray<FName>();
			if (All.Num()) Act->TryClip(All[FMath::Clamp(Move, 0, All.Num() - 1)]); else Me->Say(TEXT("Put one with a model somewhere first"));
		});
		P.Action(TEXT("Send 40 surfers to try it on"), [G] { if (ARoundGame* R = G()) R->DropSurfers(40); });
		P.Choice(TEXT("Send a big enemy or boss and attack (Enter)"), NAME_None, [] { TArray<FString> Out; for (const FName N : BigOnes()) Out.Add(FGameData::Get().Enemy(N).DisplayName); if (Out.IsEmpty()) Out.Add(TEXT("None")); return Out; },
			[] { return Big; }, [](int32 I) { Big = I; }).OnEnter([G, Me] { if (const FString Why = SendBig(G()); !Why.IsEmpty()) Me->Say(Why); });
		P.Switch(TEXT("Everybody has moves of their own"), "MergedOwnMoves", [] { return FMerged::bOwnMoves; }, [](bool b) { FMerged::bOwnMoves = b; });
		P.Choice(TEXT("Bosses stop for their joke"), "MergedBosses", [] { return TArray<FString>{ TEXT("Never"), TEXT("Once per tower"), TEXT("Every time") }; }, [] { return FMerged::Bosses; }, [](int32 I) { FMerged::Bosses = I; });
		P.Number(TEXT("Snow globes of the big ones"), TEXT("%"), "MergedGlobe", 5, 50, 200, 0, [] { return FMerged::Globe; }, [](double V) { FMerged::Globe = V; }).Starts(100);
		P.Number(TEXT("Foam hats"), TEXT("%"), "MergedFoam", 5, 0, 200, 0, [] { return FMerged::Foam; }, [](double V) { FMerged::Foam = V; }).Starts(100);
		P.Action(TEXT("Make everybody wet"), [G] { if (ARoundGame* R = G()) for (FSurfer& S : R->Crowd()->Surfers) S.WetUntil = R->Crowd()->Clock() + 20.; });
		P.Action(TEXT("Drive me through it"), [G, Me]
		{
			ARoundGame* R = G();
			FVector Start, Heading;
			const FMergedAct* Act = Closest(R);
			if (!Act || !Act->Way(Start, Heading)) { Me->Say(Act ? TEXT("This one has no way through") : TEXT("Put one somewhere first")); return; }
			R->Car()->PlaceAt(Start, Heading, Act->Merge.Ramp > 1.f ? 21.f : 12.f); // over the big ramp it takes more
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
		P.Number(TEXT("Normal rounds in which one pair can merge"), TEXT("%"), "MergedChance", 5, 0, 100, 0, [] { return MergedTowers::Chance(); }, [](double V) { FMerged::RoundChance = V; }).Starts(FGameData::Get().Rule("MergeChance"));
		P.Number(TEXT("Price of a merge in a normal round"), TEXT("XP"), "MergedRoundXp", 100, 0, 10000, 0, [] { return MergedTowers::RoundPrice(); }, [](double V) { FMerged::RoundXp = V; }).Starts(FGameData::Get().Rule("MergeRoundXp"));
		P.Action(TEXT("Can a pair merge in this round?"), [G, Me]
		{
			const ARoundGame* R = G();
			Me->Say(R->IsEndless() || FMerged::bAnyRound ? TEXT("Yes, every pair") : MergedTowers::IsLucky(*R) ? TEXT("Yes, one pair") : TEXT("No, not in this round"));
		}, [G] { const ARoundGame* R = G(); return !R ? FString() : R->IsEndless() || FMerged::bAnyRound ? FString(TEXT("every pair")) : MergedTowers::IsLucky(*R) ? FString(TEXT("one pair")) : FString(TEXT("no")); });
		P.Switch(TEXT("Merge in every normal round, as often as you like"), "MergedAnyRound", [] { return FMerged::bAnyRound; }, [](bool b) { FMerged::bAnyRound = b; });
		P.Switch(TEXT("Merging costs nothing"), "MergedFree", [] { return FMerged::bFree; }, [](bool b) { FMerged::bFree = b; });
		// ---- Go With the Flow and Good Coach, Bad Coach
		P.Action(TEXT("Whirlpool or arrows, 25 m in front of me"), [G, Me]
		{
			ARoundGame* R = G();
			FMergedAct* Act = Closest(R);
			if (!Act || (Act->Merge.Name != "GoWithTheFlow" && Act->Merge.Name != "GoodCoachBadCoach")) { Me->Say(TEXT("Only with Max Volume in it: Go With the Flow or Good Coach, Bad Coach")); return; }
			Act->TryHere(R->Car()->GetActorLocation() + R->Car()->GetActorForwardVector().GetSafeNormal2D() * 2500.);
		});
		P.Number(TEXT("Go With the Flow: size of the whirlpool"), TEXT("%"), "MergedPool", 10, 40, 250, 0, [] { return FMerged::Pool; }, [](double V) { FMerged::Pool = V; }).Starts(100);
		P.Number(TEXT("Go With the Flow: how fast they drift to the middle"), TEXT("%"), "MergedInwards", 10, 20, 400, 0, [] { return FMerged::Inwards; }, [](double V) { FMerged::Inwards = V; }).Starts(100);
		P.Switch(TEXT("Go With the Flow: rubber rings and cucumber"), "MergedRings", [] { return FMerged::bRings; }, [](bool b) { FMerged::bRings = b; });
		P.Choice(TEXT("Good Coach, Bad Coach: her score"), "MergedScore", [] { return TArray<FString>{ TEXT("As good as the jump"), TEXT("6, and he says 10"), TEXT("7, and he says 9"), TEXT("8, and he says 8"), TEXT("9, and he says 7"), TEXT("10, and he says 6") }; },
			[] { return FMath::Max(FMerged::Score - 5, 0); }, [](int32 V) { FMerged::Score = V ? V + 5 : 0; });
		P.Number(TEXT("Good Coach, Bad Coach: how long the crowd hesitates"), TEXT("s"), "MergedHesitate", 0.1, 0, 1, 1, [] { return FMerged::Hesitate; }, [](double V) { FMerged::Hesitate = V; }).Starts(0.5);
		P.Number(TEXT("Bad Hair Day: static arcs from each hairball zap"), TEXT(""), "MergedHairArcs", 1, 0, 12, 0, [] { return FMerged::HairArcs; }, [](double V) { FMerged::HairArcs = FMath::RoundToInt(V); }).Starts(5);
		P.Number(TEXT("Bad Hair Day: static arc reach"), TEXT("m"), "MergedHairArcReach", 1, 4, 35, 0, [] { return FMerged::HairArcReach; }, [](double V) { FMerged::HairArcReach = V; }).Starts(16);
		P.Number(TEXT("Snow Globe: shatter burst damage"), TEXT("%"), "MergedGlobeShatter", 5, 0, 150, 0, [] { return FMerged::GlobeShatter; }, [](double V) { FMerged::GlobeShatter = V; }).Starts(45);
		P.Number(TEXT("Snow Globe: shatter burst radius"), TEXT("m"), "MergedGlobeShatterRadius", 1, 2, 15, 0, [] { return FMerged::GlobeShatterRadius; }, [](double V) { FMerged::GlobeShatterRadius = V; }).Starts(6);
		P.Number(TEXT("Slushie Machine: brain-freeze extra damage"), TEXT("%"), "MergedSlushWear", 5, 0, 100, 0, [] { return FMerged::SlushWear; }, [](double V) { FMerged::SlushWear = V; }).Starts(40);
		P.Number(TEXT("Slushie Machine: slush road damage per second"), TEXT("%"), "MergedSlushDps", 5, 0, 100, 0, [] { return FMerged::SlushDps; }, [](double V) { FMerged::SlushDps = V; }).Starts(30);
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
