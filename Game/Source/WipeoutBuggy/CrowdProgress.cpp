#include "ChainRings.h"
#include "SpecialEnemies.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "MapKeep.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	// Iterate in crowd order. The generated value is already in each system's table
	// after Spawn. Never let a file invent a special job for another kind of surfer.
	struct FWorker { int32 Id = INDEX_NONE; };
}

void FSpecialEnemies::SaveProgress(FMapKeep& K)
{
	if (!Crowd || !Round) return;
	K(TEXT("sweep"), NextSweep); K(TEXT("inAir"), CarInAir); K(TEXT("drifts"), CarDrifts);
	K.Who(TEXT("alone"), Alone, 1600);
	TArray<FWorker> All;
	if (!K.Reads()) for (const FSurfer& S : Crowd->Surfers) if (!S.bDead && Jobs.Contains(S.Id)) All.Add({ S.Id });
	K.List(TEXT("special"), All, [this](FMapKeep& One, FWorker& Worker)
	{
		One.Who(TEXT("id"), Worker.Id);
		FJob* Work = Jobs.Find(Worker.Id);
		if (!Work) return;
		FJob& J = *Work;
		One(TEXT("phase"), J.Phase, 0, 10); One(TEXT("since"), J.Since); One(TEXT("next"), J.Next);
		One(TEXT("robbed"), J.RobbedUntil); One(TEXT("loose"), J.bLoose); One(TEXT("stopped"), J.bStopped);
		One(TEXT("done"), J.bDone); One(TEXT("timer"), J.Timer); One(TEXT("size"), J.Size, .01f, 20.f);
		One(TEXT("shown"), J.Shown); One(TEXT("shownAt"), J.ShownAt);
		One(TEXT("lands"), J.bLandsOn); One(TEXT("byTower"), J.ByTower, INDEX_NONE, Round->AllTowers().Num() - 1);
		One(TEXT("byWeapon"), J.ByWeapon);
		switch (J.Is)
		{
		case ESpecialJob::Thief:
			One(TEXT("sack"), J.Sack, 0.f); One(TEXT("ran"), J.Ran); One(TEXT("seen"), J.SackSeen, 0.f);
			break;
		case ESpecialJob::Thrower:
			One(TEXT("atCar"), J.bAtCar);
			break;
		case ESpecialJob::Helper:
			One(TEXT("holds"), J.Holds, 0, 1000); One(TEXT("behind"), J.Behind);
			break;
		case ESpecialJob::Sneak:
			One(TEXT("found"), J.bFound); One(TEXT("carrying"), J.bHolds);
			break;
		case ESpecialJob::Builder:
			One(TEXT("built"), J.bBuilt);
			break;
		case ESpecialJob::Balloon:
			One(TEXT("lastPop"), J.LastPop); One(TEXT("popsOne"), J.bPopsOne); One(TEXT("popsAll"), J.bPopsAll);
			for (int32 i = 0; i < 3; ++i)
			{
				double By = J.Hits[i].Who;
				One(*FString::Printf(TEXT("source%d"), i), By, 0., 4294967295.);
				if (One.Reads()) J.Hits[i].Who = uint32(By);
				One(*FString::Printf(TEXT("hit%d"), i), J.Hits[i].At);
			}
			break;
		case ESpecialJob::Singer:
		{
			int32 Target = J.Tower.IsValid() ? J.Tower->Index : INDEX_NONE;
			One(TEXT("singTo"), Target, INDEX_NONE, Round->AllTowers().Num() - 1);
			if (One.Reads()) J.Tower = Round->Tower(Target);
			break;
		}
		case ESpecialJob::Hitcher:
			One(TEXT("seat"), J.Seat, 0, 64); One(TEXT("walks"), J.Walks, .01f, 20.f);
			One(TEXT("tent"), J.bTent); One(TEXT("from"), J.From);
			if (One.Reads() && J.Phase) if (FSurfer* S = Crowd->Find(Worker.Id))
			{
				S->Mood = ESurferMood::Held; S->HoldUntil = Crowd->Clock() + 1e6; S->HoldClip = ESurferClip::Ride;
			}
			break;
		case ESpecialJob::Twin:
			One.Who(TEXT("partner"), J.Partner); One(TEXT("right"), J.bRight);
			One(TEXT("leads"), J.bLeads); One(TEXT("hangs"), J.bHangs); One(TEXT("crowds"), J.bCrowds);
			One(TEXT("middle"), J.Middle); One(TEXT("force"), J.Force, 0.f);
			break;
		case ESpecialJob::Roller:
			One(TEXT("noTire"), J.bNoTire); One(TEXT("way"), J.Way); One(TEXT("left"), J.Left);
			One(TEXT("slope"), J.Slope); One(TEXT("turned"), J.Turned); One(TEXT("rolled"), J.Rolled);
			One.Who(TEXT("bowled"), J.Bowled);
			break;
		default: break;
		}
	}, 1600);
	K.List(TEXT("naps"), Naps, [this](FMapKeep& One, FNap& Nap)
	{
		int32 Index = Nap.Who.IsValid() ? Nap.Who->Index : INDEX_NONE;
		One(TEXT("tower"), Index, INDEX_NONE, Round->AllTowers().Num() - 1);
		One(TEXT("since"), Nap.Since); One(TEXT("until"), Nap.Until); One(TEXT("awakeUntil"), Nap.AwakeUntil);
		One(TEXT("awake"), Nap.bAwake);
		if (One.Reads()) if (ATowerActor* T = Round->Tower(Index)) { Nap.Who = T; PlaceCap(Nap, *T); }
	}, 200);
	if (K.Reads()) Naps.RemoveAll([](const FNap& N) { return !N.Who.IsValid(); });
	K.List(TEXT("melons"), Melons, [](FMapKeep& One, FMelon& X)
	{
		if (One.Reads()) X = { FVector::ZeroVector, FVector::ZeroVector, 0.f, 1.f, 0.f, false, NAME_None };
		One(TEXT("from"), X.From); One(TEXT("to"), X.To); One(TEXT("time"), X.Time, 0.f, 60.f);
		One(TEXT("flight"), X.Flight, .01f, 60.f); One(TEXT("damage"), X.Damage, 0.f, 1e6f);
		One(TEXT("car"), X.bAtCar); One(TEXT("who"), X.Who);
	}, 256);
	if (Round->Map().Roads.Num()) K.List(TEXT("castles"), Castles, [this](FMapKeep& One, FCastle& X)
	{
		if (One.Reads()) X.At = FVector::ZeroVector;
		One(TEXT("at"), X.At); One(TEXT("yaw"), X.Yaw); One.Who(TEXT("builder"), X.Builder);
		One(TEXT("road"), X.Road, 0, Round->Map().Roads.Num() - 1); One(TEXT("left"), X.Left, 0, 100);
		One(TEXT("offRoad"), X.bOffRoad); One(TEXT("gate"), X.Gate, INDEX_NONE, FWalkGrid::Gates - 1);
		One(TEXT("along"), X.Along, 0.f, Round->Map().Roads[X.Road].Length());
		One(TEXT("health"), X.Health, .01f, 1e9f); One(TEXT("hits"), X.Hits, 0.f);
		One(TEXT("built"), X.Built, 0.f, 1.f); One(TEXT("next"), X.Next); One(TEXT("opened"), X.Opened);
		One(TEXT("guest"), X.Guest); One(TEXT("door"), X.Door, 0, 3);
	}, 128);
}

void FChainRings::SaveProgress(FMapKeep& K)
{
	if (!Crowd || !Round || Round->Map().Roads.IsEmpty()) return;
	K(TEXT("nextChain"), NextChain, 1, 100000000);
	K(TEXT("active"), Active, 0, 100000000); K(TEXT("since"), Since);
	K(TEXT("nextLook"), NextLook); K(TEXT("nextPrune"), NextPrune);
	K(TEXT("middle"), Middle); K(TEXT("facing"), Facing); K(TEXT("step"), Step, 0.f, 7.f); K(TEXT("half"), Half, 0.f, 1e4f);
	K(TEXT("slots"), Slots, 0, 10); K.Who(TEXT("weak"), Weak); K(TEXT("hit"), bHit); K(TEXT("holds"), bHolds);
	int32 State = int32(Phase);
	K(TEXT("phase"), State, 0, int32(EPhase::Gaze));
	K.List(TEXT("chains"), Chains, [this](FMapKeep& One, FChain& Group)
	{
		One(TEXT("id"), Group.Id, 1, 100000000); One(TEXT("road"), Group.Road, 0, Round->Map().Roads.Num() - 1);
		One(TEXT("count"), Group.Count, 0, 10); One(TEXT("born"), Group.Born); One(TEXT("rest"), Group.RestUntil);
	}, 1600);
	TArray<FWorker> All;
	if (!K.Reads()) for (const FSurfer& S : Crowd->Surfers) if (!S.bDead && Members.Contains(S.Id)) All.Add({ S.Id });
	K.List(TEXT("members"), All, [this](FMapKeep& One, FWorker& Worker)
	{
		One.Who(TEXT("id"), Worker.Id);
		FMember* M = Members.Find(Worker.Id);
		if (!M) return;
		One(TEXT("chain"), M->Chain, 0, 100000000); One(TEXT("slot"), M->Slot, INDEX_NONE, 9);
		One(TEXT("linked"), M->bLinked); One(TEXT("goal"), M->Goal);
	}, 1600);
	if (!K.Reads()) return;
	Phase = EPhase(State);
	if (!Slots || Step <= 0.f || !Chains.ContainsByPredicate([this](const FChain& C) { return C.Id == Active; }))
	{
		Active = 0; Phase = EPhase::Walk; bHolds = false;
	}
	if (bHolds && Phase == EPhase::Hold && Round->Car() && Round->Car()->IsFree()) Round->Car()->HoldAt(Round->Car()->GetActorLocation());
	else bHolds = false;
}
