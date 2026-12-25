// Gnorman the garden gnome does nothing at all, until a boss walks past. The times of his one big moment are in art/finds/README.md, and every pause is part of the joke.
#include "Finds.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowTower.h"

namespace
{
	const FName Gnorman("Gnorman"), Piece("Find_Gnorman"), Moment("TooSmall");
	constexpr float LooksFrom = 1.25f, LooksTo = 1.8f, Throws = 2.4f, Caught = 3.2f, Pull = 3.9f, Hangs = 4.25f, Hush = 5.6f, LetGo = 10.42f, Lands = 11.15f, Over = 12.f, Whole = 12.4f;
	/** Until the art is there: 13 m ahead of him and 22.7 m up, like the bone Catch. */
	const FVector CatchSpot(0, 1300, 2270);
	/** The van hangs by its rear bumper, this far from its middle. Everyone else hangs by the feet. */
	constexpr float VanHalf = 640.f;
	bool IsVan(const FSurfer& S) { return S.Info->Name == "SurfVan"; }
}

FTransform AFinds::GnormanPlace(const ATowerActor& T) const
{
	// Tower models look along their own +Y.
	float Yaw = T.GetActorRotation().Yaw + 90.f;
	if (Fisher.Get() == &T) Yaw = FisherFrom + FMath::FindDeltaAngleDegrees(FisherFrom, FisherYaw) * FMath::SmoothStep(LooksFrom, LooksTo, Since(FishingSince));
	return FTransform(FPropArt::Facing(Yaw), T.GetActorLocation());
}

FSurfer* AFinds::Hooked()
{
	return Round->Crowd()->Find(HookedId);
}

void AFinds::StartFishing(ATowerActor& T, FSurfer& Boss)
{
	const FVector To = Boss.Pos - T.GetActorLocation();
	FisherFrom = T.GetActorRotation().Yaw + 90.f;
	FisherYaw = float(To.Rotation().Yaw);
	Fisher = &T; FishingSince = Now(); HookedId = Boss.Id;
	bFished = true; bLetGo = bSplashed = false;
	Sound("GnormanTooSmall", T.GetActorLocation() + FVector(0, 0, 100));
}

void AFinds::FishNow()
{
	if (Fisher.IsValid()) return;
	ATowerActor* Best = nullptr;
	const FVector C = Round->Car() ? Round->Car()->GetActorLocation() : FVector::ZeroVector;
	for (ATowerActor* T : Round->AllTowers())
		if (T && T->Info && T->Info->Name == Gnorman && !T->IsKnockedOut() && (!Best || FVector::DistSquared(T->GetActorLocation(), C) < FVector::DistSquared(Best->GetActorLocation(), C))) Best = T;
	if (!Best) Best = Round->FreeTower(Gnorman, 0, 0);
	if (!Best) return;
	// Somebody has to walk past.
	if (!Round->Crowd()->Boss()) Round->DropSurfers(1, "SurferKing");
	FSurfer* Boss = nullptr;
	// The first one in the crowd, like before. The list of bosses isn't kept in that order.
	for (const int32 Idx : Round->Crowd()->BossIndices())
		if (Round->Crowd()->Surfers.IsValidIndex(Idx) && !Round->Crowd()->Surfers[Idx].bDead && (!Boss || &Round->Crowd()->Surfers[Idx] < Boss)) Boss = &Round->Crowd()->Surfers[Idx];
	if (Boss) StartFishing(*Best, *Boss);
}

void AFinds::MoveGnorman(float Dt)
{
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->Info || T->Info->Name != Gnorman) continue;
		// He is one metre tall. Nobody should bump into the body of a fifteen metre tower.
		if (T->GetActorEnableCollision()) T->SetActorEnableCollision(false);
		if (bFished || Fisher.IsValid() || T->IsKnockedOut() || !Round->Crowd()->Boss()) continue; // without a boss nobody has to look through the whole crowd
		FSurfer* Boss = nullptr;
		const float Reach = Num("GnormanReach") * 100.f;
		for (const int32 Idx : Round->Crowd()->BossIndices())
		{
			if (!Round->Crowd()->Surfers.IsValidIndex(Idx)) continue;
			FSurfer& S = Round->Crowd()->Surfers[Idx];
			if (!S.bDead && !S.bUnder && S.Boss.Act != EBossAct::Arrive && FVector::Dist2D(S.Pos, T->GetActorLocation()) < Reach && (!Boss || &S < Boss)) Boss = &S; // the first one in the crowd, like before
		}
		if (Boss) StartFishing(*T, *Boss);
	}

	ATowerActor* T = Fisher.Get();
	const float Time = Since(FishingSince);
	bHush = T && Time > Hush && Time < Over;
	if (!T)
	{
		// Sold with a boss on the hook: that one stands up again.
		if (FSurfer* Boss = HookedId ? Hooked() : nullptr) Boss->Tilt = 0.f;
		HookedId = 0;
		return;
	}
	if (Time > Whole) { Fisher = nullptr; return; }
	FSurfer* Boss = Hooked();
	if (!Boss || Time > Over) return; // somebody else beat the boss on the hook, and he measures nothing with the same care
	if (Time < Caught) { BossFrom = Boss->Pos; return; }

	// From here on the boss does nothing by himself.
	const double T0 = Now();
	Boss->StaggerUntil = T0 + 0.1;
	Boss->Vel = FVector::ZeroVector;
	Boss->bSwinging = false;
	Boss->bUnder = false;
	if (Boss->Boss.Act == EBossAct::Dive || Boss->Boss.Act == EBossAct::Under || Boss->Boss.Act == EBossAct::Pop) Boss->Boss.Act = EBossAct::None;
	if (Time < Pull) { BossFrom = Boss->Pos; return; }

	FPropArt& Art = Round->Arms()->Art();
	const FTransform Me = GnormanPlace(*T);
	const auto Hook = [&](float At) { return (Art.Has(Piece) ? Art.Spot(Piece, "Catch", Moment, At) : FTransform(CatchSpot)) * Me; };
	const float Upside = IsVan(*Boss) ? 90.f : 180.f;
	const FVector Hang = IsVan(*Boss) ? FVector(0, 0, -VanHalf) : FVector::ZeroVector;
	const FRoad& Road = Round->Map().Roads[Boss->Road];
	const FVector2f Shore = Road.At(0.f, Boss->Off);
	const FVector Sea(Shore.X, Shore.Y, Round->Arms()->Floor(Shore, Road.StartZ * 100.f + 500.f));
	if (Time < LetGo)
	{
		const float A = FMath::SmoothStep(Pull, Hangs, Time);
		Boss->Tilt = Upside * A;
		Boss->Pos = FMath::Lerp(BossFrom, Hook(Time).GetLocation() + Hang, A);
		return;
	}
	if (Time < Lands)
	{
		// Off he goes, in a high arc back to where he came from.
		const float A = (Time - LetGo) / (Lands - LetGo);
		if (!bLetGo) { bLetGo = true; BossFrom = Boss->Pos; }
		Boss->Pos = FMath::Lerp(BossFrom, Sea, A) + FVector(0, 0, 4500.f * FMath::Sin(A * PI));
		Boss->Tilt = Upside + 720.f * A;
		return;
	}
	if (!bSplashed)
	{
		bSplashed = true;
		Round->Fx()->Splash(Sea, 6.f);
		Round->Fx()->Foam(Sea, 4.f);
		// Out of the sea he comes again: the whole way once more, soaking wet and with a third less health.
		const float Lost = Boss->Health * FMath::Clamp(Num("GnormanHealthShare"), 0.f, 0.95f);
		Boss->Health -= Lost;
		Round->News.DoneBy.FindOrAdd(Gnorman) += Lost;
		Boss->Along = 0.f; Boss->Pos = Boss->Was = Sea; Boss->Tilt = 0.f;
		Round->Crowd()->MarkRoadDirty();
		Boss->Tower = INDEX_NONE; Boss->AngryUntil = 0;
		Boss->Mood = ESurferMood::Walk; Boss->MoodTime = 0.f;
		Boss->Boss.Act = EBossAct::None; Boss->Boss.Time = 0.f;
		Boss->WetUntil = T0 + Num("GnormanWetSeconds");
		// Under water until the bobber is back in the bucket.
		Boss->FlatUntil = FishingSince + Over;
		Shout(TEXT("Too small"), TEXT("Gnorman threw a boss back into the sea"));
	}
	Boss->Pos = Sea;
}

bool AFinds::HasGnorman() const { return Owned(Round, "Tower", Gnorman); }

void AFinds::SetGnorman(bool bFound)
{
	if (bFound) { Hidden.Remove(Gnorman); Session.Add(Gnorman); } else { Session.Remove(Gnorman); Hidden.Add(Gnorman); }
}

FString AFinds::GnormanText() const { return Fisher.IsValid() ? TEXT("fishing") : bFished ? TEXT("threw one back this round") : HasGnorman() ? TEXT("found") : TEXT("still hiding"); }

void AFinds::DrawGnorman(FPropArt& Art)
{
	const float T = float(Now());
	const auto Standing = [&](const FTransform& At, int32 Memo)
	{
		Put(Art, Piece, At, "Idle", T, Memo, true);
		// Until the model is there: a small red hat of light.
		if (!Art.Has(Piece)) Round->Fx()->Beam(At.GetLocation() + FVector(0, 0, 10), At.GetLocation() + FVector(0, 0, 100), 45.f, FLinearColor(1.f, 0.16f, 0.1f), 1.5f);
	};
	// Hiding in a garden. He stays for the moment you find him.
	if (Spots.IsValidIndex(GnormanSpot) && (!HasGnorman() || Since(GnormanFoundAt) < 1.5f)) Standing(FTransform(FPropArt::Facing(Spots[GnormanSpot].Yaw), Spots[GnormanSpot].At), 10);

	// The tower has no meshes of its own, so this also shows where he would go while you build.
	const auto DrawTower = [&](ATowerActor* Tower)
	{
		if (!Tower || !Tower->Info || Tower->Info->Name != Gnorman || Tower->IsHidden()) return;
		const FTransform At = GnormanPlace(*Tower);
		if (Fisher.Get() != Tower) { Standing(At, Tower->Index == INDEX_NONE ? 11 : 100 + Tower->Index); return; }
		const float Time = Since(FishingSince);
		if (Time < Whole) Put(Art, Piece, At, Moment, Time, 100 + Tower->Index, false, 600.f); else Standing(At, 100 + Tower->Index);
		// The clip's line ends 16 m ahead. This one goes to the boss, wherever he is.
		const FSurfer* Boss = Hooked();
		if (!Boss || Time < Throws || Time > LetGo) return;
		const FTransform Rod = (Art.Has(Piece) ? Art.Spot(Piece, "Line", Moment, Time) : FTransform(FVector(0, 1300, 2500))) * At;
		const FVector End = Boss->Pos + (Time < Pull ? FVector(0, 0, IsVan(*Boss) ? 120 : 500) : IsVan(*Boss) ? FVector(0, 0, VanHalf) : FVector::ZeroVector);
		const float Out = FMath::Clamp((Time - Throws) / (Caught - Throws), 0.f, 1.f);
		Round->Fx()->Beam(Rod.GetLocation(), FMath::Lerp(Rod.GetLocation(), End, Out), 5.f, FLinearColor(0.9f, 0.95f, 1.f), 0.3f);
	};
	if (Round->IsBuilding())
	{
		for (TActorIterator<ATowerActor> It(GetWorld()); It; ++It) DrawTower(*It);
	}
	else
	{
		for (ATowerActor* Tower : Round->AllTowers()) DrawTower(Tower);
		// On the Tow Truck's hook hangs a picture of him, and that one isn't among the round's towers. Without this he was gone for the whole ride.
		DrawTower(FTow::Picture());
	}
}
