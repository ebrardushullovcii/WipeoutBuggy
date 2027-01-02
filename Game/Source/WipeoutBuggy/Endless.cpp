// The rules of endless mode: replacing weapons, selling and moving towers, both paths to tier 6. The reactions are in EndlessReactions.cpp.
#include "Endless.h"
#include "MapKeep.h"
#include "TowerSale.h"
#include "PlayLog.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "EndlessScreen.h"
#include "Engine/GameViewportClient.h"
#include "Finds.h"
#include "FxField.h"
#include "DamFinale.h"
#include "GameData.h"
#include "LootField.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "Widgets/SWeakWidget.h"

namespace
{
	TArray<TWeakObjectPtr<AEndless>> Everyone;
	/** What counts when data/endless.csv isn't there. The numbers of docs/endless.md. */
	const TMap<FName, float>& Usual()
	{
		static const TMap<FName, float> Map = { { "StateSeconds", 4.f }, { "ReactionRestSeconds", 0.75f }, { "EndlessOffPathTiers", 6.f }, { "EndlessRefundShare", 1.f },
			{ "ReplacedLevel", 1.f }, { "ChainSeconds", 2.f }, { "NameSeconds", 1.6f }, { "NameWithin", 60.f }, { "MostReactions", 24.f } };
		return Map;
	}
	float FromTable(FName Name)
	{
		const FDataRow* R = FGameData::Get().Table("endless").Find(Name);
		if (R) return R->Num("Value");
		const float* V = Usual().Find(Name);
		return V ? *V : 0.f;
	}
}

AEndless::AEndless() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }

void AEndless::Setup(ARoundGame* InRound)
{
	Round = InRound;
	Everyone.RemoveAll([](const TWeakObjectPtr<AEndless>& E) { return !E.IsValid(); });
	Everyone.Add(this);
	Dice.Initialize(int32(uint32(InRound->Seed()) + 977u));
}

void AEndless::EndPlay(const EEndPlayReason::Type Reason)
{
	Everyone.Remove(this);
	CloseScreen();
	Super::EndPlay(Reason);
}

AEndless* AEndless::Of(const ARoundGame* Game)
{
	if (Game) for (const TWeakObjectPtr<AEndless>& E : Everyone) if (AEndless* Me = E.Get(); Me && Me->Round.Get() == Game) return Me;
	return nullptr;
}

double AEndless::Now() const { return Round->Crowd()->Clock(); }

// ---------------------------------------------------------------- numbers

float AEndless::Num(FName Name)
{
	const float* Mine = Changed.Find(Name);
	return Mine ? *Mine : FromTable(Name);
}

void AEndless::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	if (FMath::IsNearlyEqual(FromTable(Name), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

// ---------------------------------------------------------------- the round

void AEndless::NewRound()
{
	Serial = Round->Serial;
	Dice.Initialize(int32(uint32(Round->Seed()) + 977u));
	SwapWave = INDEX_NONE;
	Marks.Reset(); Sparks.Reset(); Shows.Reset(); Swaps.Reset(); Crowns.Reset();
	// A saved round brings its towers, their worth and their looks before this. Only those of the last round go.
	for (auto It = Worth.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent();
	for (auto It = Looks.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent();
	Shout = FReactionShout(); Seen = 0; LastReaction = -100; Tidied = 0; Trying = EReaction::Num;
	ReadTables();
	if (Panel) Panel->Open(false);
}

void AEndless::Advance(float Dt)
{
	if (!Round) return;
	if (Serial != Round->Serial) NewRound();
	if (!Panel) MakeScreen();
	StateFor = Num("StateSeconds"); RestFor = Num("ReactionRestSeconds");
	if (Round->IsEndless())
	{
		// Whatever went into a super weapon may be picked and found again.
		if (FLoadout& Load = Round->Arms()->Load; Load.Merged.Num()) Load.Merged.Reset();
		// Taking one back works until the next wave starts.
		if (SwapWave != Round->Wave()) { SwapWave = Round->Wave(); Swaps.Reset(); }
	}
	Play(Dt);
}

void AEndless::MakeScreen()
{
	ARoundController* C = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
	UGameViewportClient* V = GetWorld()->GetGameViewport();
	if (!C || C->GetRound() != Round.Get() || !V) return;
	SAssignNew(Panel, SEndlessScreen, C);
	SAssignNew(Holder, SWeakWidget).PossiblyNullContent(Panel);
	V->AddViewportWidgetContent(Holder.ToSharedRef(), 10); // over the round's own screens, which came first, and under the menus with 11
	Panel->Listen(true);
}

void AEndless::CloseScreen()
{
	if (Panel) { Panel->Open(false); Panel->Listen(false); }
	if (Holder && GetWorld()) if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset(); Panel.Reset();
}

bool AEndless::WantsMouse(const ARoundGame* Game)
{
	const AEndless* E = Of(Game);
	return E && E->Panel && E->Panel->IsOpen();
}

// ---------------------------------------------------------------- towers

void AEndless::AddKinds(const ARoundGame* Game, TArray<FName>& Kinds)
{
	const FGameData& D = FGameData::Get();
	const UProfile* Me = Game->HasSetup() ? UProfile::Get(Game) : nullptr;
	for (const FName K : D.TowerOrder)
		if (const FTowerInfo* I = D.Tower(K); I && I->bReady && (!Me || Me->CanUse("Tower", K))) Kinds.AddUnique(K);
}

int32 AEndless::SideTiers(const ARoundGame* Game, int32 Usually)
{
	return Game && Game->IsEndless() && bBothPaths ? FMath::RoundToInt(Num("EndlessOffPathTiers")) : Usually;
}

FIntPoint AEndless::LookOf(const ARoundGame* Game, const ATowerActor& T)
{
	const FIntPoint Real(T.Tier[0], T.Tier[1]);
	AEndless* E = Of(Game);
	if (!E) return Real;
	// The first path to go past tier 2 leads, until one of them is finished. That one stays.
	FPathLook& L = E->Looks.FindOrAdd(&T);
	for (int32 p = 0; p < 2 && !L.bFinished; ++p)
	{
		if (T.Tier[p] >= 6) { L.Main = p; L.bFinished = true; }
		else if (L.Main == INDEX_NONE && T.Tier[p] > 2) L.Main = p;
	}
	if (T.Tier[0] <= 2 || T.Tier[1] <= 2) return Real;
	// The car drives through the fan's wind tunnel, so once it's there it has to be seen.
	const int32 Main = T.Info->Name == "GiantFan" && T.Tier[1] >= 4 ? 1 : FMath::Max(L.Main, 0);
	return Main == 0 ? FIntPoint(Real.X, 2) : FIntPoint(2, Real.Y);
}

int32 AEndless::LeadOf(const ARoundGame* Game, const ATowerActor& T)
{
	const AEndless* E = Of(Game);
	const FPathLook* L = E ? E->Looks.Find(&T) : nullptr;
	return L ? L->Main : INDEX_NONE;
}

void AEndless::SetLead(const ARoundGame* Game, ATowerActor& T, int32 Path)
{
	AEndless* E = Of(Game);
	if (!E || Path < 0 || Path > 1) return;
	if (E->Serial != Game->Serial) E->NewRound(); // or its next step would forget this again
	E->Looks.Add(&T, { Path, T.Tier[Path] >= 6 });
	if (T.Tier[0] > 2 && T.Tier[1] > 2) E->Crowns.FindOrAdd(&T).T = FCrown::Landing;
	const FIntPoint Look = LookOf(Game, T);
	T.ShowTiers(Look.X, Look.Y);
}

void AEndless::AddWorth(const ATowerActor& T, int32 Xp) { Worth.FindOrAdd(&T) += Xp; }
int32 AEndless::AddedWorth(const ATowerActor& T) const { return Worth.FindRef(&T); }

int32 AEndless::PaidFor(const ATowerActor& T) const
{
	int32 Paid = T.Info->BuildXp + Worth.FindRef(&T);
	for (int32 p = 0; p < 2; ++p) for (int32 i = 0; i < FMath::Min(T.Tier[p], 6); ++i) Paid += T.Info->Upgrades[p][i].XpCost;
	return FMath::Max(0, Paid);
}

int32 AEndless::Refund(const ATowerActor& T) const
{
	return FMath::RoundToInt(PaidFor(T) * Num("EndlessRefundShare"));
}

bool AEndless::Sell(ATowerActor& T)
{
	// A merged tower is its two halves. Selling one of them brings the other one back.
	if (!CanSwap() || !Round->Towers.Contains(&T) || T.bTowed || MergedTowers::IsMerged(T)) return false;
	if (ATowerActor* Whole = MergedTowers::Whole(*Round, T)) MergedTowers::Split(*Round, *Whole);
	const FVector At = T.GetActorLocation();
	Round->Xp += Refund(T);
	Round->News.XpGained = Now();
	RemoveSold(T);
	Round->LinkTowers();
	Round->Fx()->Confetti(At + FVector(0, 0, 500.f), 30);
	Round->Noise2D("XpLarge");
	return true;
}

void AEndless::RemoveSold(ATowerActor& T)
{
	if (AFinds* Finds = AFinds::Of(Round)) Finds->GiftSold(T);
	Worth.Remove(&T); Looks.Remove(&T); Crowns.Remove(&T);
	T.DropGoal();
	Round->RemoveTower(T);
}

FTowerSale FTowerSale::Quote(ARoundGame& Game, ATowerActor& Tower)
{
	const AEndless* Ledger = AEndless::Of(&Game);
	if (!Ledger || Game.IsEndless() || !Game.IsBuilding() || Game.IsPaused() || Game.IsPicking() || Game.IsOver() ||
		!Game.AllTowers().Contains(&Tower) || !Tower.Info || Tower.bTowed || MergedTowers::IsMerged(Tower)) return {};
	FTowerSale Out;
	Out.First = &Tower;
	Out.Whole = MergedTowers::Whole(Game, Tower);
	if (Out.Whole)
	{
		const FMergedAct* Pair = static_cast<const FMergedAct*>(Out.Whole->Character());
		Out.Second = Pair->Part(Pair->Part(0) == &Tower ? 1 : 0);
		if (!Out.Second || Out.Second->bTowed || !Game.AllTowers().Contains(Out.Second)) return {};
	}
	const AFinds* Finds = AFinds::Of(&Game);
	for (const ATowerActor* Part : { Out.First, Out.Second }) if (Part)
	{
		Out.Paid += Ledger->PaidFor(*Part);
		Out.bGoal |= Part->HasGoal();
		Out.bFree |= Part->bFree && !(Finds && Finds->IsGift(*Part));
		// A bank returns its deposits on destruction. This is separate from tower upgrade savings.
		if (Part->Info->Name == "Bank" && Part->Character()) Out.Vault += FMath::RoundToInt(Part->Character()->Savings());
	}
	Out.Refund = FMath::RoundToInt(Out.Paid * FMath::Clamp(AEndless::SalePercent, 0.f, 100.f) / 100.f);
	return Out;
}

bool AEndless::SellInBuild(ATowerActor& T, int32 Quoted)
{
	if (!Round) return false;
	const FTowerSale Sale = FTowerSale::Quote(*Round, T);
	if (!Sale.First || Sale.Refund != Quoted) return false;
	const ATowerActor& Show = Sale.Whole ? *Sale.Whole : T;
	const FVector At = Show.GetActorLocation();
	if (UPlayLog* Log = UPlayLog::Get(Round))
		Log->TowerSold(Show, Sale.Paid, Sale.Refund, Sale.Vault, Round->Xp + Sale.Refund + Sale.Vault);
	if (Sale.Whole) MergedTowers::Split(*Round, *Sale.Whole);
	if (Sale.Second) RemoveSold(*Sale.Second);
	RemoveSold(T);
	// Credit is already a negative wallet. A refund reduces that debt before it can be spent.
	Round->Xp += Sale.Refund;
	Round->News.XpGained = Now();
	Round->LinkTowers();
	Round->Fx()->Confetti(At + FVector(0, 0, 500.f), 24);
	Round->Noise2D("XpLarge");
	return true;
}

bool AEndless::Move(ATowerActor& T, int32 Site)
{
	if (!CanSwap() || !Round->Towers.Contains(&T) || T.bTowed || !Round->Map().Sites.IsValidIndex(Site) || Round->TowerAt(Site) || MergedTowers::IsMerged(T)) return false;
	const FTowerSite& S = Round->Map().Sites[Site];
	const FName Kind = T.Info->Name;
	if (Round->IsCrowded(Site, Kind, &T) || !TowerFit::Fits(*Round, S, Kind) || !ADamFinale::IsDry(*Round, Site)) return false;
	if (ATowerActor* Whole = MergedTowers::Whole(*Round, T)) MergedTowers::Split(*Round, *Whole);
	Round->Fx()->Clear(); Round->Tornadoes.Reset(); Round->Waters.Reset();
	return Place(T, Site);
}

bool AEndless::Place(ATowerActor& T, int32 Site, bool bQuiet)
{
	const FTowerSite& S = Round->Map().Sites[Site];
	const FName Kind = T.Info->Name;
	// A new one takes its place in the list. Ramps, blocks on slopes and people of their own don't come along when a tower is only pushed somewhere else.
	ATowerActor* New = Round->GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), Round->Stand(Site, Kind));
	if (!New) return false;
	const int32 At = T.Index, Out = Round->News.KnockedOut, Want[2] = { T.Tier[0], T.Tier[1] };
	Round->Towers[At] = New;
	New->Build(Round, Kind, &S, At);
	// The shorter path first, or the longer one would close it. Going past tier 2 first makes a path the main one, so its look comes along afterwards.
	const int32 First = Want[0] <= Want[1] ? 0 : 1;
	for (const int32 Path : { First, 1 - First }) while (New->Tier[Path] < Want[Path] && New->CanUpgrade(Path)) New->Upgrade(Path);
	if (const FPathLook* L = Looks.Find(&T)) { const FPathLook Same = *L; Looks.Add(New, Same); const FIntPoint Look = LookOf(Round, *New); New->ShowTiers(Look.X, Look.Y); }
	if (const int32* Paid = Worth.Find(&T)) { const int32 Same = *Paid; Worth.Add(New, Same); }
	Worth.Remove(&T); Looks.Remove(&T);
	if (const FCrown* Old = Crowns.Find(&T))
	{
		const float Time = Old->T;
		const bool bHit = Old->bHit;
		Crowns.Remove(&T);
		FCrown& Moved = Crowns.FindOrAdd(New);
		Moved.T = Time;
		Moved.bHit = bHit;
	}
	New->Bar = T.Bar; New->bFree = T.bFree; for (int32 P : { 0, 1 }) if (T.Goals[P]) New->SetGoal(P, T.Goals[P]); New->bToldReady = T.bToldReady;
	New->KeepClocks(T);
	New->Earned = T.Earned; New->EarnedAtWaveStart = T.EarnedAtWaveStart; New->EarnedLastWave = T.EarnedLastWave;
	if (T.IsBroken()) { New->Health = 0.f; New->HurtTower(1.f); Round->News.KnockedOut = Out; } // it already counted
	else New->Health = FMath::Min(T.Health, New->MaxHealth);
	// When he can rescue again. Clamantha's vault is another matter, it's paid out when she goes.
	if (Kind == "LifeguardPost" && T.Character() && New->Character()) New->Character()->PutBack(T.Character()->Savings());
	if (AFinds* Finds = AFinds::Of(Round)) Finds->GiftMoved(T, *New); // the sandcastle crown's free upgrade is still one for all of them
	if (AFxField* Fx = Round->Fx()) Fx->ForgetTower(T);
	T.Destroy();
	Round->LinkTowers();
	Round->Crowd()->MarkTowersDirty();
	if (bQuiet) return true;
	Round->Fx()->Confetti(S.Where + FVector(0, 0, 500.f), 30);
	Round->Noise2D("Build");
	return true;
}

// ---------------------------------------------------------------- replacing

/** Between two waves. When they come by themselves there is hardly a break, so it works at any time: the world stands still for it anyway. */
bool AEndless::CanSwap() const { return Round && Round->IsEndless() && !Round->IsOver() && (Round->GetPhase() == ERoundPhase::Ready || FNonstop::Runs(*Round)) && !Round->IsPicking() && Round->Car(); }

TArray<FName> AEndless::Choices(bool bEffect) const
{
	TArray<FName> Out;
	if (!Round) return Out;
	const FLoadout& Load = Round->Arms()->Load;
	if (bEffect)
	{
		// Effects have no Ready column today. When they get one, it counts.
		const FDataTableFile& T = FGameData::Get().Table("effects");
		const bool bAsk = T.Columns.Contains("Ready");
		for (const FName N : Load.EffectNames()) if (!Load.EffectLevel(N) && !Load.ThrownOut.Contains(N) && (!bAsk || T.Get(N).Flag("Ready"))) Out.Add(N);
	}
	else for (const FName N : Load.WeaponNames()) if (const FWeaponInfo* I = Load.Weapon(N); I && I->bReady && !I->bSuper && !Load.WeaponLevel(N) && !Load.ThrownOut.Contains(N)) Out.Add(N);
	return Out;
}

void AEndless::Keep(FMapKeep& K, int32 Wave)
{
	if (Serial != Round->Serial) NewRound();
	int32 Seed = Dice.GetCurrentSeed();
	K(TEXT("dice"), Seed, MIN_int32, MAX_int32);
	K(TEXT("seen"), Seen, 0, (1 << int32(EReaction::Num)) - 1);
	double Ago = Now() - LastReaction;
	K(TEXT("reactionAgo"), Ago, 0.);
	K(TEXT("chain"), Shout.Chain, 1);
	if (K.Reads())
	{
		Dice.Initialize(Seed);
		LastReaction = Now() - Ago;
		SwapWave = Wave;
		Swaps.Reset();
	}
	// The round may have started a new wave before Advance has cleared the previous list.
	if (!K.Reads() && (SwapWave != Wave || Swaps.IsEmpty())) return;
	K.List(TEXT("swaps"), Swaps, [Wave](FMapKeep& One, FSwap& S)
	{
		One(TEXT("old"), S.Old); One(TEXT("new"), S.New);
		One(TEXT("effect"), S.bEffect); One(TEXT("level"), S.Level, 1, 100);
		One(TEXT("born"), S.Born, -1, Wave);
	}, 4096);
	if (!K.Reads()) return;
	const FLoadout& Load = Round->Arms()->Load;
	for (int32 i = Swaps.Num() - 1; i >= 0; --i)
	{
		FSwap& S = Swaps[i];
		const bool bKnown = S.bEffect ? Load.Effect(S.Old) && Load.Effect(S.New) : Load.Weapon(S.Old) && Load.Weapon(S.New);
		if (!bKnown || S.Old == S.New)
		{
			// If a weapon went away, leave only the newer operations that can still be undone.
			Swaps.RemoveAt(0, i + 1);
			break;
		}
		S.Level = FMath::Min(S.Level, S.bEffect ? FMath::RoundToInt(FGameData::Get().Rule("EffectMaxLevel")) : FLoadout::MostWeaponLevel(S.Old));
	}
}

bool AEndless::Replace(FName Old, FName New)
{
	if (!CanSwap() || Old == New) return false;
	FLoadout& Load = Round->Arms()->Load;
	const bool bEffect = Load.Effect(Old) != nullptr;
	if (!Choices(bEffect).Contains(New)) return false;
	TArray<FCarried>& In = bEffect ? Load.Effects : Load.Weapons;
	FCarried* Slot = In.FindByPredicate([Old](const FCarried& C) { return C.Name == Old; });
	if (!Slot) return false;
	if (Serial != Round->Serial) NewRound();
	if (SwapWave != Round->Wave()) { SwapWave = Round->Wave(); Swaps.Reset(); }
	Swaps.Add({ Old, New, Slot->Level, bEffect, bEffect ? -1 : Round->Arms()->BornIn(Old) });
	const int32 Level = FMath::Clamp(FMath::RoundToInt(Num("ReplacedLevel")), 1, bEffect ? 3 : FLoadout::MostWeaponLevel(New));
	// In the same place, so nothing else moves on the car. Giving it what it already has adds everything up again.
	*Slot = { New, Level };
	Load.Give(New, Level);
	if (bEffect) Round->Arms()->Refresh(); else Round->Arms()->Welcome(New);
	Round->Noise2D("LootChoose");
	return true;
}

bool AEndless::CanUndo() const
{
	if (!CanSwap() || Serial != Round->Serial || SwapWave != Round->Wave() || Swaps.IsEmpty()) return false;
	// A chest since then can have merged it, or brought the old one back.
	const FSwap& S = Swaps.Last();
	const FLoadout& Load = Round->Arms()->Load;
	return S.bEffect ? Load.EffectLevel(S.New) > 0 && !Load.EffectLevel(S.Old) : Load.WeaponLevel(S.New) > 0 && !Load.WeaponLevel(S.Old);
}

bool AEndless::Undo()
{
	if (!CanUndo()) return false;
	const FSwap S = Swaps.Pop();
	FLoadout& Load = Round->Arms()->Load;
	TArray<FCarried>& In = S.bEffect ? Load.Effects : Load.Weapons;
	FCarried* Slot = In.FindByPredicate([&S](const FCarried& C) { return C.Name == S.New; });
	if (!Slot) return false;
	*Slot = { S.Old, S.Level };
	Load.Give(S.Old, S.Level);
	if (S.bEffect) Round->Arms()->Refresh(); else Round->Arms()->Welcome(S.Old);
	// A merged weapon grows with every wave on the car. Taking a swap back doesn't make it small again.
	if (bUndoKeepsSize && S.Born >= 0) Round->Arms()->SetBornIn(S.Old, S.Born);
	Round->Noise2D("Click");
	return true;
}
