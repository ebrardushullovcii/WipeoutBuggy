// The chain of surfers: running up, joining hands, closing the ring, and what happens then. Rules follow data/README.md.
#include "ChainRings.h"
#include "AttackMarks.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EnemyDress.h"
#include "FxField.h"
#include "RoundGame.h"

namespace
{
	const FName ChainName("ChainSurfer"), CrowdKind("Surfer");
	constexpr float Wide = 80.f, Tight = 62.f;          // cm from the middle of a surfer to the hand, in the wide and in the tight clips
	constexpr float TankRoom = 1800.f;                  // cm around the tank where there is no room for a ring
	constexpr int32 Largest = 10;                       // surfers in one chain, like in waves.csv
	constexpr float RunShare = 0.55f, LinkShare = 0.15f; // of the time to close. The rest is the closing itself
	constexpr float BlendRate = 7.f;                    // like the crowd's
	FVector2f Way(float A) { return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	bool Airborne(const ABuggyPawn& Car) { return Car.GetState().GroundedWheels == 0 && Car.GetState().AirTime > 0.15f; }
}

void FChainRings::Clear()
{
	if (bHolds && Round && Round->Car()) Round->Car()->LetGo();
	Members.Reset(); Chains.Reset();
	Active = 0; Phase = EPhase::Walk; Weak = INDEX_NONE; NextLook = 0; NextPrune = 0; bHolds = bHit = false;
}

void FChainRings::Join(FSurfer& S)
{
	const double Now = Crowd->Clock();
	FChain* C = Chains.FindByPredicate([&](const FChain& X) { return X.Born == Now && X.Road == S.Road && X.Count < Largest; });
	if (!C)
	{
		C = &Chains.AddDefaulted_GetRef();
		C->Id = NextChain++; C->Road = S.Road; C->Born = Now;
	}
	++C->Count;
	Members.FindOrAdd(S.Id).Chain = C->Id;
	S.Size = 1.f; // hands only meet when they are all the same size
}

bool FChainRings::Ready(const FSurfer& S) const
{
	return !S.bDead && ACrowd::IsWalking(S) && Crowd->Clock() >= S.StopUntil && Crowd->Clock() >= S.AngryUntil && !Crowd->IsTricked(S);
}

TArray<FSurfer*> FChainRings::Of(int32 Chain) const
{
	TArray<FSurfer*> Out;
	for (FSurfer& S : Crowd->Surfers)
		if (!S.bDead && S.Info->Name == ChainName) if (const FMember* M = Members.Find(S.Id); M && M->Chain == Chain) Out.Add(&S);
	return Out;
}

float FChainRings::Gait() const { return FMath::Max(Round->Rule("ChainCloseSeconds") * CloseTime, 0.4f); }

bool FChainRings::Begin(FChain& C, const TArray<FSurfer*>& All, bool bAnyway)
{
	const ABuggyPawn* Car = Round->Car();
	const FVector At = Car->GetActorLocation();
	const float Range = Round->Rule("ChainRange") * 100.f * (bAnyway ? 3.f : 1.f);
	TArray<FSurfer*> Come;
	int32 Close = 0;
	for (FSurfer* S : All)
	{
		const float D = FVector2f::Distance(S->Flat(), Flat(At));
		if (!Ready(*S) || D > Range * 1.5f || FMath::Abs(S->Pos.Z - At.Z) > 300.f) continue;
		Come.Add(S);
		Close += D <= Range;
	}
	if (Close < FMath::RoundToInt(Round->Rule("ChainLeast"))) return false;

	const FVector Drive = Car->GetState().Velocity;
	const FVector2f Nose = Drive.Size2D() > 200.0 ? Flat(Drive) : Flat(Car->GetActorForwardVector());
	Active = C.Id;
	Slots = Come.Num();
	Facing = FMath::Atan2(Nose.Y, Nose.X);
	// A whole ring if there are enough to go around the car. If not, they stand in front of it.
	const float Body = Car->Model().Box.Size() * Car->GetSize() + 30.f;
	Step = FMath::Min(2.f * PI / Slots, 2.f * FMath::Atan2(Tight, Body));
	const FVector2f Ahead = Way(Facing);
	const auto Turn = [&](const FSurfer& S) { const FVector2f D = S.Flat() - Flat(At); return FMath::Atan2(Ahead.X * D.Y - Ahead.Y * D.X, FVector2f::DotProduct(Ahead, D)); };
	// Everybody takes the place on their own side, so nobody runs through the others.
	Come.Sort([&](const FSurfer& A, const FSurfer& B) { return Turn(A) < Turn(B); });
	// The weak one is ahead, a bit to the side: you see him, and you have to steer.
	FRandomStream& RingDice = Round->Crowd()->Luck();
	const float Aside = FMath::DegreesToRadians(RingDice.FRandRange(35.f, 75.f)) * (RingDice.FRand() < 0.5f ? -1.f : 1.f);
	const int32 WeakSlot = FMath::Clamp(FMath::RoundToInt(Aside / Step + (Slots - 1) * 0.5f), 0, Slots - 1);
	for (int32 i = 0; i < Slots; ++i)
	{
		FMember& M = Members.FindOrAdd(Come[i]->Id);
		M.Slot = i; M.bLinked = false;
		if (i == WeakSlot) Weak = Come[i]->Id;
	}
	bHit = false;
	Middle = Flat(At);
	Enter(EPhase::Run);
	for (FSurfer* S : Come) Show(*S, "Chain_Run", Since - S->Look, 1.5f);
	Round->Noise("KickerOoh", At);
	return true;
}

void FChainRings::Enter(EPhase Next)
{
	Phase = Next;
	Since = Crowd->Clock();
}

void FChainRings::Place(const TArray<FSurfer*>& All)
{
	const float Far = Half / FMath::Tan(Step * 0.5f);
	for (const FSurfer* S : All)
		if (FMember* M = Members.Find(S->Id); M && M->Slot != INDEX_NONE)
		{
			M->Goal = Middle + Way(Facing + (M->Slot - (Slots - 1) * 0.5f) * Step) * Far;
			M->bLinked = Phase != EPhase::Run && Ready(*S) && FVector2f::Distance(S->Flat(), M->Goal) < 130.f;
		}
}

void FChainRings::Advance(float Dt)
{
	if (Chains.IsEmpty() && Members.IsEmpty()) return;
	const double Now = Crowd->Clock();
	if (!Active && !Members.IsEmpty() && Now >= NextPrune)
	{
		NextPrune = Now + 0.25;
		for (auto It = Members.CreateIterator(); It; ++It)
			if (!Crowd->Find(It->Key, true)) It.RemoveCurrent();
	}
	if (Chains.IsEmpty()) return;
	ABuggyPawn* Car = Round->Car();
	const int32 Least = FMath::RoundToInt(Round->Rule("ChainLeast"));

	if (!Active)
	{
		if (Now < NextLook) return;
		NextLook = Now + 0.2;
		for (int32 i = Chains.Num() - 1; i >= 0; --i)
		{
			const TArray<FSurfer*> All = Of(Chains[i].Id);
			if (All.Num() < Least)
			{
				// Too few. From now on they are surfers like all the others.
				for (const FSurfer* S : All) if (FMember* M = Members.Find(S->Id)) M->Chain = 0;
				Chains.RemoveAt(i);
				continue;
			}
			if (!bOn || Now < Chains[i].RestUntil || !Car || Round->IsOver() || !Car->IsFree() || Airborne(*Car) || FVector2f::Distance(Flat(Car->GetActorLocation()), Round->Map().Tank) < TankRoom) continue;
			if (Begin(Chains[i], All, false)) break;
		}
		if (!Active) return;
	}

	if (!Car || Round->IsOver()) { End(); return; }
	TArray<FSurfer*> All = Of(Active);
	int32 Able = 0;
	// A tower can take out the weak link while the others still have
	// enough hands to catch the car. Keep the opening next to that gap.
	const FMember* Old = Members.Find(Weak);
	const int32 Gap = Old ? Old->Slot : Slots / 2;
	int32 Best = Slots + 1;
	FSurfer* Weakest = nullptr;
	for (FSurfer* S : All)
	{
		const FMember* M = Members.Find(S->Id);
		if (!M || M->Slot == INDEX_NONE || !Ready(*S)) continue;
		++Able;
		const int32 D = FMath::Abs(M->Slot - Gap);
		if (D < Best) { Best = D; Weakest = S; }
	}
	if (Able < Least || !Weakest) { End(); return; }

	const FVector At = Car->GetActorLocation(), Drive = Car->GetState().Velocity;
	const float Time = (float)(Now - Since), Whole = Gait(), CloseSeconds = Whole * (1.f - RunShare - LinkShare);
	if (Weakest->Id != Weak && Phase != EPhase::Hold && Phase != EPhase::Gaze)
	{
		Weak = Weakest->Id;
		if (Phase == EPhase::Close) Show(*Weakest, "Chain_Weak", Since, 1.6f / CloseSeconds);
	}
	const FVector2f Speed = Flat(Drive);
	Half = Phase == EPhase::Run || Phase == EPhase::Link ? Wide : Tight;
	switch (Phase)
	{
	case EPhase::Run:
		// They run to where the car is going to be, as far as they can guess.
		Middle = Flat(At) + (Speed * (Whole - Time)).GetClampedToMaxSize(1000.f);
		if (Time >= Whole * RunShare)
		{
			// From here on the ring stays where it is.
			Enter(EPhase::Link);
			Round->Detail("chain_link", At, .6f);
			Middle = Flat(At) + (Speed * (Whole * (1.f - RunShare))).GetClampedToMaxSize(700.f);
			for (FSurfer* S : All) if (Ready(*S)) Show(*S, "Chain_Link", Since, 0.6f / FMath::Max(Whole * LinkShare, 0.1f));
		}
		break;
	case EPhase::Link:
		if (Time >= Whole * LinkShare)
		{
			Enter(EPhase::Close);
			Round->Detail("chain_close", At, 1.f);
			Round->Detail("chain_weak", Weakest->Pos, 3.f);
			for (FSurfer* S : All) if (Ready(*S)) Show(*S, S->Id == Weak ? FName("Chain_Weak") : FName("Chain_Close"), Since, 1.6f / CloseSeconds);
		}
		break;
	case EPhase::Close:
	{
		const float T = FMath::Clamp(Time / CloseSeconds, 0.f, 1.f);
		Half = FMath::Lerp(Wide, Tight, T * T * (3.f - 2.f * T));
		break;
	}
	case EPhase::Hold:
		if (!bHit && Time >= Round->Rule("ChainHoldSeconds") * 0.4f)
		{
			bHit = true;
			float Sum = 0.f;
			for (const FSurfer* S : All) if (InRing(*S)) Sum += S->Info->CarDamage * Crowd->Force(*S) * Round->Rule("ChainHoldHits");
			Round->HurtCar(Sum, ChainName.ToString());
			Car->Shake(0.5f);
			if (Round->IsOver()) { End(); return; }
		}
		// Somebody else may have freed the car, such as a new wave.
		if (Time >= Round->Rule("ChainHoldSeconds") || Car->IsFree()) { End(); return; }
		break;
	case EPhase::Gaze:
		if (Time >= 1.2f) { End(); return; }
		break;
	default: break;
	}
	Place(All);
	if (Phase != EPhase::Link && Phase != EPhase::Close) return;

	const float Fast = Speed.Size();
	if (!Airborne(*Car))
	{
		const FMember* W = Members.Find(Weak);
		// The car is wider than one surfer. Whoever aims at the weak one gets through, even if the bumper touches the next one first.
		const bool bAims = W && W->bLinked && Fast > 300.f && FVector2f::DotProduct(Speed.GetSafeNormal(), (Weakest->Flat() - Flat(At)).GetSafeNormal()) > 0.8f;
		bool bThrough = false, bCaught = false;
		for (const FSurfer* S : All)
		{
			const FMember* M = Members.Find(S->Id);
			if (!M || !M->bLinked || FMath::Abs(S->Pos.Z - At.Z) > 230.f || Round->GapToCar(S->Pos) > 45.f) continue;
			if (S->Id == Weak || (bAims && FMath::Abs(M->Slot - W->Slot) <= 2)) bThrough |= Fast > 300.f; else bCaught = true;
		}
		if (bThrough) { Break(All); return; }
		int32 Linked = 0;
		for (const FSurfer* S : All) if (const FMember* M = Members.Find(S->Id)) Linked += M->bLinked;
		if (bCaught && Linked >= Least) { Catch(); return; }
	}
	if (Phase == EPhase::Close && Time >= CloseSeconds)
	{
		// The ring is closed. Is the car in it?
		int32 Linked = 0;
		for (const FSurfer* S : All) if (const FMember* M = Members.Find(S->Id)) Linked += M->bLinked;
		const bool bInside = FVector2f::Distance(Flat(At), Middle) < Half / FMath::Tan(Step * 0.5f);
		if (Linked >= Least && bInside && !Airborne(*Car)) { Catch(); return; }
		Enter(EPhase::Gaze);
		for (FSurfer* S : All) if (Ready(*S)) Show(*S, "Chain_LookUp", Since, 1.5f);
		if (bInside && Airborne(*Car))
		{
			Round->News.Trick = Now; Round->News.TrickText = TEXT("Over the chain"); Round->News.TrickWorth = TEXT("Nobody let go. Nobody caught you either");
			if (!Round->Detail("chain_look_up", At, 1.5f)) Round->Noise("Trick", At);
		}
	}
}

void FChainRings::Catch()
{
	ABuggyPawn* Car = Round->Car();
	// The garage or somebody else has it already. Holding it too would let it go in the middle of the repair.
	if (!Car->IsFree()) { End(); return; }
	const FVector At = Car->GetActorLocation();
	Enter(EPhase::Hold);
	Half = Tight;
	Middle = Flat(At);
	Car->HoldAt(At);
	bHolds = true;
	for (FSurfer* S : Of(Active)) if (Ready(*S)) Show(*S, S->Id == Weak ? FName("Chain_Weak_Tight") : FName("Chain_Sway_Tight"), Since);
	Round->Fx()->Ring(At, 420.f, FLinearColor(1.f, 0.4f, 0.4f), 0.5f);
	Round->Noise("Ram", At, 1.f);
}

void FChainRings::Break(const TArray<FSurfer*>& All)
{
	ABuggyPawn* Car = Round->Car();
	const FVector Drive = Car->GetState().Velocity;
	const float Speed = Drive.Size2D() / 100.f;
	const FCarInfo& Stats = Round->CarStats();
	const FMember* Hole = Members.Find(Weak);
	const int32 Gap = Hole ? Hole->Slot : 0;
	Car->Bump(0.6f, 4.f);
	if (!Round->Detail("chain_torn", Car->GetActorLocation(), .5f)) Round->Noise("Trick", Car->GetActorLocation());
	for (FSurfer* S : All)
	{
		FMember* M = Members.Find(S->Id);
		if (!M || !M->bLinked || S->bDead) continue;
		if (S->Id == Weak)
		{
			S->RammedUntil = Crowd->Clock() + 0.8;
			S->Vel = Drive * 0.8;
			Crowd->Hurt(*S, Stats.RamDamage * Speed / FMath::Max(Car->Tuning().TopSpeed, 1.f), { INDEX_NONE, "Ram" });
			if (!S->bDead) Crowd->KnockDown(*S, FVector(Drive.X * 0.75, Drive.Y * 0.75, 380.0));
			Round->FoamPuff(S->Pos + FVector(0, 0, 80), 1.f);
			continue;
		}
		Crowd->Stop(*S, 1.f, false, INDEX_NONE, true);
		// The ones beside the hole spin and look for the hand they were holding. Everybody else just stumbles.
		if (FMath::Abs(M->Slot - Gap) == 1) Show(*S, M->Slot < Gap ? FName("Chain_Torn_L") : FName("Chain_Torn_R"), Crowd->Clock(), 2.f, 1.f);
	}
	Round->News.Trick = Crowd->Clock(); Round->News.TrickText = TEXT("Weakest link"); Round->News.TrickWorth = TEXT("Straight through the chain");
	End();
}

void FChainRings::End()
{
	const double Now = Crowd->Clock();
	if (bHolds && Round->Car()) Round->Car()->LetGo();
	bHolds = false;
	for (FSurfer* S : Of(Active))
	{
		FMember* M = Members.Find(S->Id);
		if (!M) continue;
		if (M->Slot != INDEX_NONE && ACrowd::IsWalking(*S)) Crowd->WalkOn(*S); // they may be far off their road by now
		M->Slot = INDEX_NONE; M->bLinked = false;
		if (M->Until <= 0.f) Hide(*M);
	}
	if (FChain* C = Chains.FindByPredicate([this](const FChain& X) { return X.Id == Active; })) C->RestUntil = Now + Round->Rule("ChainRestSeconds");
	Active = 0; Phase = EPhase::Walk; Weak = INDEX_NONE;
}

bool FChainRings::Move(FSurfer& S, float Dt, float Pace, const FVector2f& Away)
{
	if (!Active || S.Info->Name != ChainName) return false;
	FMember* M = Members.Find(S.Id);
	if (!M || M->Slot == INDEX_NONE || M->Chain != Active || !Ready(S)) return false;
	const FVector2f To = M->Goal - S.Flat();
	const float Far = To.Size(), Left = FMath::Max(Gait() * RunShare - (float)(Crowd->Clock() - Since), 0.15f);
	// Just fast enough to be there in time, if their legs allow it.
	const float Most = Pace * Sprint;
	const float Run = FMath::Min(Phase == EPhase::Run ? FMath::Max(Far / Left, Pace) : Far * 12.f, Most);
	const FVector2f V = To.GetSafeNormal() * FMath::Min(Run, Far / FMath::Max(Dt, 0.001f)) + (Phase == EPhase::Run ? Away * 0.5f : FVector2f::ZeroVector);
	S.Pos.X += V.X * Dt; S.Pos.Y += V.Y * Dt;
	const float Floor = Crowd->Ground(S.Flat(), S.Pos.Z);
	if (S.Pos.Z - Floor > 130.f) { Crowd->KnockDown(S, FVector(V.X, V.Y, 60.f)); return true; }
	S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Floor, Dt, 16.f);
	// While they run they look where they go. After that everybody faces the middle.
	const FVector2f Eyes = Phase == EPhase::Run && Far > 150.f ? To : Middle - S.Flat();
	if (!Eyes.IsNearlyZero()) S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, FMath::RadiansToDegrees(FMath::Atan2(Eyes.Y, Eyes.X))) * FMath::Min(14.f * Dt, 1.f);
	// Under their own movements they keep running, for when the art isn't in the game.
	if (S.Clip != ESurferClip::Run) { S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f; S.Clip = ESurferClip::Run; S.ClipTime = 0.f; }
	S.ClipRate = Phase == EPhase::Run ? 1.6f : 0.4f;
	return true;
}

bool FChainRings::InRing(const FSurfer& S) const
{
	if (!Active || Phase == EPhase::Run || S.Info->Name != ChainName) return false;
	const FMember* M = Members.Find(S.Id);
	return M && M->bLinked && M->Chain == Active;
}

void FChainRings::Show(FSurfer& S, FName Clip, double From, float Rate, float Seconds)
{
	FMember* M = Members.Find(S.Id);
	if (!M || S.Kind) return;
	if (const FOwnMove* Next = Dress->Move(CrowdKind, Clip)) { M->Shows = Next; M->Since = From; M->Rate = Rate; M->From = S.WasFrame; M->Changed = Crowd->Clock(); M->Until = Seconds; }
}

void FChainRings::Hide(FMember& M)
{
	if (!M.Shows) return;
	M.From = M.Shows->Frame((Crowd->Clock() - M.Since) * M.Rate);
	M.Shows = nullptr; M.Until = 0.f;
	M.Changed = Crowd->Clock();
}

void FChainRings::Pose(const FSurfer& S, float& A, float& B, float& Blend)
{
	if (S.Info->Name != ChainName) return;
	FMember* M = Members.Find(S.Id);
	if (!M) return;
	const double Now = Crowd->Clock();
	// Whatever knocked them over or took them along has movements of its own.
	const bool bBusy = S.bDead || !ACrowd::IsWalking(S);
	if (M->Shows && (bBusy || (M->Until > 0.f && Now > M->Changed + M->Until))) Hide(*M);
	const float T = FMath::Min((float)(Now - M->Changed) * BlendRate, 1.f);
	if (M->Shows) { A = M->From; B = M->Shows->Frame((Now - M->Since) * M->Rate); Blend = T; }
	else if (T < 1.f && !bBusy) { A = M->From; Blend = T; }
}

void FChainRings::DrawWeakLink() const
{
	// A burst left at the joining spot points at empty ground as the ring closes.
	if (!bMarkWeak || (Phase != EPhase::Link && Phase != EPhase::Close)) return;
	const FSurfer* S = Crowd->Find(Weak);
	if (!S || !Ready(*S)) return;
	Round->Fx()->Disc(FVector(S->Pos.X, S->Pos.Y, AttackMarks::Surface(S->Pos.Z) + 20.), 160.f, FLinearColor(1.f, .85f, .2f), .8f);
}

bool FChainRings::Hurry()
{
	const ABuggyPawn* Car = Round ? Round->Car() : nullptr;
	if (Active || !Car || Round->IsOver() || !Car->IsFree()) return false;
	for (FChain& C : Chains) if (Begin(C, Of(C.Id), true)) return true;
	return false;
}

FString FChainRings::Say() const
{
	static const TCHAR* Names[] = { TEXT("walking"), TEXT("running up"), TEXT("joining hands"), TEXT("closing"), TEXT("holding you"), TEXT("looking up") };
	return Chains.IsEmpty() ? FString(TEXT("No chain on the island")) : FString::Printf(TEXT("%d, %s"), Chains.Num(), Names[(int32)Phase]);
}
