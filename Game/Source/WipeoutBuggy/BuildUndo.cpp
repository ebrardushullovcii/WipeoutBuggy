// Only the affected tower (or the parts of a pair) is restored. The game is paused throughout the visit.
#include "BuildUndo.h"
#include "Endless.h"
#include "Finds.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	struct FPartBefore
	{
		FTowerSite Square;
		int32 Site = INDEX_NONE, PaidAdjustment = 0, Lead = INDEX_NONE, PlacedIn = 0, Lock = INDEX_NONE;
		int32 Tier[2] = {}, Goal[2] = {};
		FName Type;
		FTransform Stand;
		FRandomStream Dice;
		TMap<FName, double> Timers;
		float Charge = 0, OutTime = 0, CrownAt = -1.f;
		bool bReleased = false, bHadCrown = false, bCrownHit = false;
		bool bFree = false, bOut = false, bSaves = true, bTold = false;
		float Bar = 0, Health = 0, Saved = 0, Park = 0, Cooldown = 0, Earned = 0, Start = 0, Last = 0, Damage = 0;
	};
}

struct FBuildUndo::FEntry
{
	EAction Action = EAction::Build;
	uint32 Visit = 0;
	int32 Xp = 0, Paid = 0, Free = 0, Out = 0, Serial = 0, NewSite = INDEX_NONE;
	double LastXp = -100.;
	TArray<FPartBefore> Parts;
	TArray<int32> Crown;
	int32 ReplacementAt = INDEX_NONE;
	bool bPair = false, bPairOut = false;
	float PairHealth = 0, PairDamage = 0;
};

FBuildUndo::FBefore FBuildUndo::Before(ARoundGame& R, EAction Action, ATowerActor& T, ATowerActor* Partner)
{
	if (!bEnabled || !R.IsBuilding()) { Clear(); return {}; }
	FBefore S = MakeShared<FEntry>();
	S->Action = Action;
	S->Visit = R.BuildVisit;
	S->Serial = R.Serial; S->Xp = R.Xp; S->Paid = R.News.Paid; S->Free = R.News.Free;
	S->Out = R.News.KnockedOut; S->LastXp = R.News.XpGained;
	if (Action == EAction::Build)
	{
		S->NewSite = int32(T.Site - R.Map().Sites.GetData());
		S->Xp += T.Info->BuildXp; // recorded after a successful placement
		return S;
	}
	if (AFinds* Finds = AFinds::Of(&R))
	{
		for (const auto& W : Finds->Gift) if (W.IsValid() && W->bFree)
			S->Crown.Add(int32(W->Site - R.Map().Sites.GetData()));
		// Selling the last recipient appends a replacement to the paused reward queue.
		if (Action == EAction::Sell && !S->Crown.IsEmpty()) S->ReplacementAt = Finds->Due.Num();
	}
	const AEndless* Ledger = AEndless::Of(&R);
	const ATowerActor* Whole = MergedTowers::Whole(R, T);
	const FMergedAct* Pair = Whole ? static_cast<const FMergedAct*>(Whole->Character()) : nullptr;
	ATowerActor* First = &T;
	if (Pair)
	{
		// A pair stands on the square of the half it was merged from, which can be either one. That half goes first, or the pair comes back on the other square.
		const int32 Lead = Pair->Part(1) && Pair->Part(1)->Site == Whole->Site ? 1 : 0;
		First = Pair->Part(Lead); Partner = Pair->Part(1 - Lead);
		S->bPair = true; S->PairHealth = Whole->Health; S->bPairOut = Whole->IsBroken();
		S->PairDamage = R.News.DamageByTowerIndex.FindRef(Whole->Index);
	}
	for (ATowerActor* Part : { First, Partner }) if (Part)
	{
		FPartBefore& B = S->Parts.AddDefaulted_GetRef();
		B.Site = int32(Part->Site - R.Map().Sites.GetData());
		B.Type = Part->Info->Name; B.Square = *Part->Site;
		B.Stand = Pair ? Pair->HomeOf(*Part) : Part->GetActorTransform();
		B.PaidAdjustment = Ledger ? Ledger->AddedWorth(*Part) : 0;
		B.Lead = AEndless::LeadOf(&R, *Part);
		for (int32 P : { 0, 1 }) { B.Tier[P] = Part->Tier[P]; B.Goal[P] = Part->Goals[P]; }
		B.Bar = Part->Bar; B.bFree = Part->bFree; B.bOut = Part->IsBroken(); B.bSaves = Part->bSaves;
		B.Health = Part->Health; B.Park = Part->ParkTime; B.bTold = Part->bToldReady;
		B.Saved = Part->Character() ? Part->Character()->Savings() : 0;
		B.Earned = Part->Earned; B.Start = Part->EarnedAtWaveStart; B.Last = Part->EarnedLastWave;
		B.PlacedIn = Part->PlacedIn; B.Cooldown = Part->Cooldown; B.Dice = Part->Dice; B.Lock = Part->LockId;
		B.Timers = Part->Timers; B.Charge = Part->Charge; B.bReleased = Part->bReleased; B.OutTime = Part->OutTime;
		if (Ledger) if (const auto* Crown = Ledger->Crowns.Find(Part))
		{
			B.bHadCrown = true; B.CrownAt = Crown->T; B.bCrownHit = Crown->bHit;
		}
		B.Damage = R.News.DamageByTowerIndex.FindRef(Part->Index);
	}
	return S;
}

void FBuildUndo::Done(FBefore Snapshot)
{
	if (Snapshot) History.Add(MoveTemp(Snapshot));
}

void FBuildUndo::Placed(ARoundGame& R, ATowerActor& T)
{
	Done(Before(R, EAction::Build, T));
}

bool FBuildUndo::Restore(ARoundGame& R, ATowerActor*& Select)
{
	Select = nullptr;
	if (!Available() || !R.IsBuilding() || R.IsPicking() || R.IsPaused() || R.IsOver()) return false;
	const FEntry& S = *History.Last();
	AEndless* Ledger = AEndless::Of(&R);
	// Reopening and pressing Z can both happen before the controller ticks and clears the panel.
	if (S.Serial != R.Serial || S.Visit != R.BuildVisit || !Ledger) { Clear(); return false; }
	if (S.Action == EAction::Build)
	{
		if (!R.Map().Sites.IsValidIndex(S.NewSite)) return false;
		ATowerActor* T = R.TowerAt(S.NewSite);
		if (!T || MergedTowers::Whole(R, *T)) return false;
		Ledger->RemoveSold(*T);
	}
	else
	{
		for (const auto& B : S.Parts)
		{
			if (!R.Map().Sites.IsValidIndex(B.Site)) return false;
			const ATowerActor* Existing = R.TowerAt(B.Site);
			if (S.Action == EAction::Sell ? Existing != nullptr : !Existing || Existing->Info->Name != B.Type) return false;
		}
		if (S.Action == EAction::Merge)
		{
			ATowerActor* Whole = MergedTowers::Whole(R, *R.TowerAt(S.Parts[0].Site));
			if (!Whole) return false;
			MergedTowers::Split(R, *Whole);
		}
		// Spawn both before changing the ledger, so a failed spawn leaves the sale intact.
		TArray<ATowerActor*> Spawned;
		if (S.Action == EAction::Sell)
		{
			for (const FPartBefore& B : S.Parts)
			{
				ATowerActor* New = R.GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), B.Stand);
				if (!New) { for (ATowerActor* Part : Spawned) Part->Destroy(); return false; }
				Spawned.Add(New);
			}
		}
		for (int32 I = 0; I < S.Parts.Num(); ++I)
		{
			const FPartBefore& B = S.Parts[I];
			ATowerActor* T = R.TowerAt(B.Site);
			if (S.Action == EAction::Sell)
			{
				T = Spawned[I];
				R.Roads.Sites[B.Site] = B.Square; // free squares may have been reused and moved
				T->Build(&R, B.Type, &R.Roads.Sites[B.Site], R.Towers.Num());
				R.Towers.Add(T);
			}
			if (I == 0) Select = T;
			for (int32 Path : { 0, 1 }) { T->Tier[Path] = B.Tier[Path]; T->Goals[Path] = B.Goal[Path]; }
			T->TakeNumbers();
			Ledger->Looks.Remove(T); Ledger->Crowns.Remove(T);
			if (B.Lead == INDEX_NONE) T->ShowTiers(B.Tier[0], B.Tier[1]);
			else AEndless::SetLead(&R, *T, B.Lead);
			if (B.bHadCrown)
			{
				auto& Crown = Ledger->Crowns.FindOrAdd(T);
				Crown.T = B.CrownAt; Crown.bHit = B.bCrownHit;
			}
			Ledger->AddWorth(*T, B.PaidAdjustment - Ledger->AddedWorth(*T));
			T->Bar = B.Bar; T->bFree = B.bFree; T->bSaves = B.bSaves; T->bToldReady = B.bTold;
			T->Health = B.Health; T->ParkTime = B.Park;
			if (T->bOut != B.bOut)
			{
				T->bOut = B.bOut;
				if (FTowerAct* Act = T->Character())
				{
					// The original knockout already spilled half the vault. Restore the pose with an empty bank.
					if (B.bOut && B.Type == "Bank") Act->PutBack(0.f);
					Act->KnockedOut(B.bOut);
				}
			}
			if (T->Character()) T->Character()->PutBack(B.Saved);
			T->Earned = B.Earned; T->EarnedAtWaveStart = B.Start; T->EarnedLastWave = B.Last;
			T->PlacedIn = B.PlacedIn; T->Dice = B.Dice; T->Cooldown = B.Cooldown; T->LockId = B.Lock;
			T->Timers = B.Timers; T->Charge = B.Charge; T->bReleased = B.bReleased; T->OutTime = B.OutTime;
			if (B.Damage) R.News.DamageByTowerIndex.Add(T->Index, B.Damage);
		}
		if (S.bPair)
		{
			ATowerActor* Whole = S.Action == EAction::Sell ? MergedTowers::Merge(R, *Select, *R.TowerAt(S.Parts[1].Site), true) : MergedTowers::Whole(R, *Select);
			if (!Whole)
			{
				// Recreating a merge can fail if its art or recipe has been removed. Keep the sale intact.
				const int32 Wallet = R.Xp;
				for (ATowerActor* Part : Spawned) Ledger->RemoveSold(*Part);
				R.Xp = Wallet; R.LinkTowers(); Select = nullptr;
				return false;
			}
			Whole->Health = S.PairHealth;
			if (Whole->bOut != S.bPairOut)
			{
				Whole->bOut = S.bPairOut;
				if (Whole->Character()) Whole->Character()->KnockedOut(S.bPairOut);
			}
			if (S.PairDamage) R.News.DamageByTowerIndex.Add(Whole->Index, S.PairDamage);
		}
		if (AFinds* Finds = AFinds::Of(&R); Finds && !S.Crown.IsEmpty())
		{
			if (Finds->Due.IsValidIndex(S.ReplacementAt) && Finds->Due[S.ReplacementAt] == AFinds::EPay::Tower)
				Finds->Due.RemoveAt(S.ReplacementAt);
			Finds->DropGift();
			for (int32 Site : S.Crown) if (ATowerActor* T = R.TowerAt(Site)) { T->bFree = true; Finds->Gift.Add(T); }
		}
	}
	R.Xp = S.Xp; R.News.Paid = S.Paid; R.News.Free = S.Free; R.News.KnockedOut = S.Out; R.News.XpGained = S.LastXp;
	History.Pop();
	R.LinkTowers();
	return true;
}
