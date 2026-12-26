// The bosses. They live in the crowd like everyone else, so towers and weapons need nothing special for them, but they have moves of their own.
// The surf van and the board giant are here. The moves of the kite captain, the shark rider and the surfer king are in BossMoves.cpp.
#include "BossMoves.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "RoundGame.h"

namespace
{
	constexpr float RamStrikes = 37.f / 30.f; // the warning in the van's Ram move, before it shoots forward
}

float ACrowd::ClipSeconds(const FSurfer& S, ESurferClip Clip) const
{
	const FClip& C = Kind(S).Clips[(int32)Clip];
	return C.bReal ? FMath::Max(C.Count - 1.f, 0.f) / C.Fps : 0.f;
}

void ACrowd::Act(FSurfer& S, EBossAct Next)
{
	S.Boss.Act = Next;
	S.Boss.Time = 0.f;
	S.Boss.Count = 0;
	S.bSwinging = false;
}

namespace
{
	constexpr float VanUnload = 1.6f; // seconds for everyone to jump out
	constexpr float ShieldEvery = 12.f;
}

void ACrowd::EndAct(FSurfer& S)
{
	const EBossAct Was = S.Boss.Act;
	float* Wait = S.Boss.Wait;
	Act(S, EBossAct::None);
	switch (Was)
	{
	case EBossAct::DoorsOpen: case EBossAct::Unload: case EBossAct::DoorsClose:
		Wait[0] = 2.f * FBossMoves::Of(S, TEXT("DropEvery"), 4.f) - ClipSeconds(S, ESurferClip::SpecialIn) - ClipSeconds(S, ESurferClip::SpecialOut) - VanUnload;
		break;
	case EBossAct::Warn: case EBossAct::Charge:
		Wait[2] = FBossMoves::Of(S, TEXT("ChargeEvery"), 11.f);
		Wait[0] = FMath::Max(Wait[0], 1.5f);
		if (Was == EBossAct::Warn) break;
		S.Along = Nearest(S, 70.f);
		if (S.Mood == ESurferMood::Walk) SetMood(S, ESurferMood::GoHome); // it drives back instead of jumping there
		break;
	case EBossAct::Shield: Wait[0] = ShieldEvery - ClipSeconds(S, ESurferClip::SpecialIn) - ClipSeconds(S, ESurferClip::SpecialLoop); break;
	case EBossAct::Smash: Wait[2] = FBossMoves::Of(S, TEXT("StrikeEvery"), 5.f); S.NextAttack = Now + 0.5; break;
	case EBossAct::Switch:
		// Over the last half of the way he already belongs to the road he was flying to.
		if (FVector2f::Distance(S.Flat(), S.Boss.To) < S.Boss.Long * 0.5f && Map->Roads.IsValidIndex(S.Boss.Road)) S.Road = S.Boss.Road;
		S.Along = Map->Roads[S.Road].Closest(S.Flat());
		Wait[0] = FBossMoves::Of(S, TEXT("SwitchEvery"), 14.f);
		break;
	case EBossAct::Fall: case EBossAct::Crash: case EBossAct::Down: case EBossAct::TakeOff:
		S.DownUntil = Now;
		S.Boss.Rest = Now + FBossMoves::Of(S, TEXT("DownRest"), 8.f);
		Wait[0] = FMath::Max(Wait[0], 3.f); Wait[2] = FMath::Max(Wait[2], 2.f);
		break;
	case EBossAct::Dive: case EBossAct::Under: case EBossAct::Pop:
		// She swims back to her road from wherever she came up.
		S.bUnder = false;
		Wait[0] = FMath::Max(Wait[0], 4.f); Wait[2] = FMath::Max(Wait[2], 1.5f);
		if (Was == EBossAct::Under) S.Along = Nearest(S, 60.f);
		if (S.Mood == ESurferMood::Walk) SetMood(S, ESurferMood::GoHome);
		break;
	case EBossAct::BigWave: case EBossAct::Drop: Wait[2] = FMath::Max(Wait[2], 0.8f); break;
	default: break;
	}
}

bool ACrowd::MoveBoss(FSurfer& S, float Dt)
{
	const bool bVan = S.Info->Name == "SurfVan", bTiny = S.Info->Name == "BoardGiant", bCaptain = S.Info->Name == "KiteCaptain", bShark = S.Info->Name == "SharkRider", bKing = S.Info->Name == "SurferKing";
	FBossState& B = S.Boss;
	const float Was = B.Time;
	B.Time += Dt;
	B.Haste = 1.f;

	if (B.Act != EBossAct::Dive && B.Act != EBossAct::Under && B.Act != EBossAct::Pop) S.bUnder = false; // whoever cut a dive short, nobody stays down there

	// Worn down in steps, like the tank. The king throws a tantrum for it instead.
	const float Share = S.Health / FMath::Max(S.MaxHealth, 1.f);
	const int32 Look = Share > 0.66f ? 0 : Share > 0.33f ? 1 : 2;
	if (S.Kind && S.Model != Look && !bKing) { if (Look > S.Model) { Round->FoamPuff(S.Pos + FVector(0, 0, 400), 2.5f); S.Flash = 1.f; } S.Model = Look; }

	const auto TurnTo = [&](const FVector2f& D, float DegreesPerSecond) { TurnBoss(S, D, DegreesPerSecond, Dt); };
	const auto Forward = [&] { return FVector2f(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw))); };
	const auto Settle = [&] { S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z), Dt, 9.f); };
	const FCarSeen Seen = SeeCar(S);
	const FVector2f ToCar = Seen.To;
	const float Far = Seen.Far;
	const bool bCarDown = Seen.bDown;

	if (B.Act == EBossAct::Arrive)
	{
		if (Was <= 0.f)
		{
			B.Wait[0] = bVan ? 5.f : 7.f; B.Wait[1] = 6.f; B.Wait[2] = 7.f;
			// On the giant dam he has just shown off in his pool, for everybody to see. He comes riding up the road.
			if (bKing && ADamFinale::bKingShown) { Act(S, EBossAct::None); return true; }
			Round->Noise2D(bVan ? "VanArrives" : bTiny ? "TinyArrives" : bCaptain ? "CaptainArrives" : bShark ? "SharkArrives" : bKing ? "KingArrives" : "Arrive");
		}
		Play(S, ESurferClip::Arrive);
		if (!S.Info->bFlies) Settle();
		if (B.Time >= ClipSeconds(S, ESurferClip::Arrive)) Act(S, EBossAct::None);
		return true;
	}
	if (B.bFalls || FBossMoves::IsDown(B.Act)) S.DownUntil = Now + 5.0; // the move itself says when it is over
	if (Now < S.StopUntil)
	{
		// Whatever really stops a flyer, a freezer above all, lets it drop. Not while it is held back at the start of its road.
		if (bCaptain && InAir(S) && S.Along >= 14.f) Ground(S, 1.f);
		if (bCaptain && (B.bFalls || FBossMoves::IsDown(B.Act))) { B.Time = Was; if (B.Act != EBossAct::TakeOff) Sink(S, Dt); }
		else if (B.Act != EBossAct::None) { EndAct(S); B.Wait[1] = FMath::Max(B.Wait[1], 4.f); }
		if (Now < S.FrozenUntil) S.ClipRate = 0.f;
		else if (S.StopClip == ESurferClip::Wrestled && Has(S, ESurferClip::Wrestled)) Play(S, ESurferClip::Wrestled);
		else if (Kind(S).Clips[(int32)ESurferClip::Dazed].bReal) Play(S, ESurferClip::Dazed);
		else S.ClipRate = 0.f;
		return true;
	}
	if (B.Act == EBossAct::Show)
	{
		Play(S, B.Shows);
		if (!S.Info->bFlies) Settle();
		if (B.Time < ClipSeconds(S, B.Shows)) return true;
		EndAct(S);
	}
	for (float& W : B.Wait) W -= Dt;

	if (bCaptain) return MoveCaptain(S, Dt, Was, Seen);
	if (bShark) return MoveShark(S, Dt, Was, Seen);
	if (bKing) return MoveKing(S, Dt, Was, Seen);
	if (bVan)
	{
		const float Out = ClipSeconds(S, ESurferClip::SpecialIn), In = ClipSeconds(S, ESurferClip::SpecialOut), Every = FBossMoves::Of(S, TEXT("DropEvery"), 4.f);
		const int32 Many = FMath::RoundToInt(FBossMoves::Of(S, TEXT("DropCount"), 3.f) * 2.f);
		constexpr float Unload = VanUnload;
		// One long stop every other time: as many surfers per minute as the numbers ask for, with time to see the doors open.
		B.Haste = 2.f * Every / FMath::Max(2.f * Every - Out - In - Unload, 1.f);
		switch (B.Act)
		{
		case EBossAct::DoorsOpen:
			if (Was <= 0.f) Round->Noise("VanDoorsOpen", S.Pos);
			Play(S, ESurferClip::SpecialIn); Settle();
			if (B.Time >= Out) Act(S, EBossAct::Unload);
			return true;
		case EBossAct::Unload:
			Play(S, ESurferClip::SpecialLoop);
			while (B.Count < Many && B.Time >= Unload * B.Count / Many)
			{
				const FVector2f F = Forward(), Side = FVector2f(-F.Y, F.X) * (B.Count % 2 ? 1.f : -1.f);
				const FVector2f At = S.Flat() + Side * 430.f + F * Dice.FRandRange(-120.f, 120.f);
				const float Health = S.MaxHealth / FMath::Max(S.Info->Health, 0.01f) * Round->DifficultyInfo().EnemyHealth / FMath::Max(Round->DifficultyInfo().BossHealth, 0.01f);
				Births.Add({ "Surfer", S.Road, S.Along, Health, S.Hits, FVector(At.X, At.Y, S.Pos.Z + 60.f), Now, FVector(Side.X * 520.f, Side.Y * 520.f, 330.f) });
				Round->Noise("VanDrop", S.Pos);
				++B.Count;
			}
			if (B.Time >= Unload) Act(S, EBossAct::DoorsClose);
			return true;
		case EBossAct::DoorsClose:
			if (Was <= 0.f) Round->Noise("VanDoorsClose", S.Pos);
			Play(S, ESurferClip::SpecialOut);
			if (B.Time >= In) EndAct(S);
			return true;
		case EBossAct::Warn:
			// It looks at you, revs and pulls back the ram. The last moment before it goes, it stops turning: then you can dodge.
			if (Was <= 0.f) Round->Noise("VanRam", S.Pos);
			Play(S, ESurferClip::Attack); Settle();
			if (B.Time < RamStrikes - 0.3f) TurnTo(ToCar, 140.f);
			if (B.Time >= RamStrikes) { B.Aim = Forward(); Act(S, EBossAct::Charge); }
			return true;
		case EBossAct::Charge:
		{
			const float Speed = FBossMoves::Of(S, TEXT("ChargeSpeed"), 17.f) * 100.f;
			S.ClipRate = B.Time < 0.1f ? 1.f : 0.f; // hold the ram out
			S.Pos.X += B.Aim.X * Speed * Dt; S.Pos.Y += B.Aim.Y * Speed * Dt; Settle();
			if (FMath::FRand() < Dt * 14.f) Round->FoamPuff(S.Pos - FVector(B.Aim.X, B.Aim.Y, 0) * 500.f, 1.2f);
			const bool bAtTank = FVector2f::Distance(S.Flat() + B.Aim * 650.f, Map->Tank) < 1150.f;
			if (B.Time > FBossMoves::Of(S, TEXT("ChargeRange"), 40.f) * 115.f / Speed || bAtTank || B.Count) EndAct(S);
			return true;
		}
		default: break;
		}
		const bool bOnRoad = S.Mood == ESurferMood::Walk;
		// The open doors are wider than any bridge, so there it waits until it is across.
		if (B.Wait[0] <= 0.f && ((bOnRoad && Room(S.Road, S.Along) >= LaneRoom) || S.Mood == ESurferMood::HitTank) && S.Along > 18.f) { Act(S, EBossAct::DoorsOpen); return true; }
		if (B.Wait[2] <= 0.f && bOnRoad && bCarDown && Far < FBossMoves::Of(S, TEXT("ChargeRange"), 40.f) * 100.f && Far > 900.f && FVector2f::Distance(S.Flat(), Map->Tank) > 3800.f) { Act(S, EBossAct::Warn); return true; }
		if (B.Wait[1] <= 0.f) { B.Wait[1] = 8.f; Round->Noise("VanHorn", S.Pos); }
		return false;
	}
	if (bTiny)
	{
		const float Down = ClipSeconds(S, ESurferClip::SpecialIn), Hold = ClipSeconds(S, ESurferClip::SpecialLoop);
		constexpr float Every = ShieldEvery;
		B.Haste = Every / FMath::Max(Every - Down - Hold, 1.f);
		switch (B.Act)
		{
		case EBossAct::Shield:
			Play(S, B.Time < Down ? ESurferClip::SpecialIn : ESurferClip::SpecialLoop); Settle();
			TurnTo(ToCar, 25.f);
			if (B.Time >= Down + Hold) EndAct(S);
			return true;
		case EBossAct::Smash: MoveSmash(S, Dt, Was, Seen); return true; // the board covers a long strip in front of him
		default: break;
		}
		if (WantsSmash(S, Seen)) { Act(S, EBossAct::Smash); return true; }
		if (B.Wait[0] <= 0.f && S.Mood == ESurferMood::Walk && S.Along > 18.f) { Act(S, EBossAct::Shield); return true; }
		if (S.Clip == ESurferClip::Run && S.ClipRate > 0.f && B.Wait[1] <= 0.f) { B.Wait[1] = 0.8f / FMath::Max(S.ClipRate, 0.3f); Round->Noise("TinyStep", S.Pos); }
	}
	return false;
}

bool ACrowd::Show(FSurfer& S, ESurferClip Clip, int32 ByTower)
{
	if (S.bDead || !S.Info->bBoss || !Has(S, Clip) || S.Boss.Act != EBossAct::None || S.bSwinging || S.Mood == ESurferMood::Cheer) return false;
	if (Now < S.StopUntil || Now < S.StaggerUntil || Now < S.FrozenUntil) return false;
	Act(S, EBossAct::Show);
	S.Boss.Shows = Clip;
	Play(S, Clip, 1.f, true);
	S.ClipTime = 0.f; // loops usually start anywhere
	// It stops for this instead of the usual blink, so the rest starts after it.
	S.StaggerRest = Now + ClipSeconds(S, Clip) + Round->Rule("StunRestSeconds");
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
	return true;
}

float ACrowd::BossTakes(FSurfer& S, float Damage, const FDamageFrom& From)
{
	const FVector2f To = (Round->SourceOf(From) - S.Flat()).GetSafeNormal();
	const FVector2f F(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw)));
	const float Angle = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector2f::DotProduct(To, F), -1.f, 1.f)));
	const bool bLoud = Damage > S.MaxHealth * 0.0005f;
	if (S.Info->Name == "BoardGiant")
	{
		const bool bOpen = Now < S.StopUntil || S.Boss.Act == EBossAct::Smash || S.bSwinging;
		if (!bOpen && Angle < FBossMoves::Of(S, TEXT("ShieldArc"), 140.f) * 0.5f)
		{
			if (bLoud) Round->Noise("TinyBlock", S.Pos);
			return Damage * FBossMoves::Of(S, TEXT("Shield"), 0.45f);
		}
		if (bLoud) Round->Noise(Dice.FRand() < 0.2f ? "TinyHurt" : "TinyHit", S.Pos);
	}
	else if (S.Info->Name == "KiteCaptain")
	{
		const bool bUp = InAir(S);
		if (bLoud) Round->Noise(bUp ? "CaptainBlock" : Dice.FRand() < 0.17f ? "CaptainHurt" : "CaptainHit", S.Pos);
		if (bUp) return Damage * FBossMoves::Of(S, TEXT("AirArmor"), 0.5f);
	}
	else if (S.Info->Name == "SharkRider") { if (bLoud) Round->Noise(Dice.FRand() < 0.17f ? "SharkHurt" : "SharkHit", S.Pos); }
	else if (S.Info->Name == "SurferKing")
	{
		// The pink plug at the back of his ring.
		const bool bPlug = From.IsCar() && Angle > 120.f;
		if (bLoud) { Round->Noise(bPlug ? "KingPlug" : "KingHit", S.Pos); if (bPlug || Dice.FRand() < 0.17f) Round->Noise("KingHurt", S.Pos); }
		if (bPlug) return Damage * FBossMoves::Of(S, TEXT("Plug"), 2.f);
	}
	else if (S.Info->Name == "SurfVan" && bLoud) Round->Noise(Angle > 120.f || S.Boss.Act == EBossAct::Unload ? "VanWeak" : "VanHit", S.Pos);
	return Damage;
}

void ACrowd::BossMeetsCar(FSurfer& S)
{
	if (Fresh.Knows(S)) { Fresh.MeetsCar(S); return; }
	ABuggyPawn* Car = Round->Car();
	if (!Car || S.bDead || S.bUnder || !S.Info->bBoss || Now < S.RammedUntil) return;
	const FVector D = Car->GetActorLocation() - S.Pos;
	const FVector2f F(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw)));
	const float X = D.X * F.X + D.Y * F.Y, Y = D.Y * F.X - D.X * F.Y;
	const bool bVan = S.Info->Name == "SurfVan";
	const float Long = bVan ? 640.f : 260.f, Wide = bVan ? 330.f : 260.f;
	if (FMath::Abs(X) > Long + 150.f || FMath::Abs(Y) > Wide + 110.f || D.Z < -300.f || D.Z > 760.f) return;
	S.RammedUntil = Now + 1.2;
	const FVector V = Car->GetState().Velocity;
	if (Car->GetState().GroundedWheels == 0 && Car->GetState().AirTime > .4f && V.Z < 0.) Round->News.bOnBoss = true; // landed on it
	const float Speed = V.Size2D() / 100.f;
	FVector2f Out = FMath::Abs(X) / Long > FMath::Abs(Y) / Wide ? F * FMath::Sign(X) : FVector2f(-F.Y, F.X) * FMath::Sign(Y);
	if (S.Smash > 0.f && Now < S.FrozenUntil && Speed > Round->CarStats().RamMinSpeed * 0.8f)
	{
		// Frozen solid by Absolute Zero: the car goes through the ice without a scratch, and the boss feels it.
		const float Damage = S.Smash;
		S.Smash = 0.f;
		Hurt(S, Damage, { S.FrozenBy, NAME_None });
		S.FrozenUntil = S.StopUntil = Now;
		Round->BossSmashed(S.Pos);
		if (!S.bDead) Car->Toss(FVector(Out.X * 700.f, Out.Y * 700.f, 520.f));
		return;
	}
	if (S.Boss.Act == EBossAct::Charge)
	{
		// Caught by the ram: up and to the side.
		S.Boss.Count = 1;
		Round->HurtCar(FBossMoves::Of(S, TEXT("ChargeDamage"), 16.f) * S.Hits, S.Info->Name.ToString(), &S);
		Round->Noise("VanRamHit", S.Pos);
		Out = (F * 1.f + FVector2f(-F.Y, F.X) * (Y >= 0.f ? 0.55f : -0.55f)).GetSafeNormal();
		Car->Toss(FVector(Out.X * 1500.f, Out.Y * 1500.f, 760.f));
		Round->Splash(Car->GetActorLocation(), 1.4f);
		return;
	}
	const FCarInfo& Info = Round->CarStats();
	if (Speed > Info.RamMinSpeed * 0.8f)
	{
		Hurt(S, Info.RamDamage * Speed / FMath::Max(Car->Tuning().TopSpeed, 1.f), { INDEX_NONE, "Ram" });
		Round->HurtCar(S.Info->RamHurtsCar * Info.RamDamageTaken, S.Info->Name.ToString() + TEXT(" rammed"));
		Round->Noise("Ram", Car->GetActorLocation());
		// Jump into the captain, or catch him while he swoops, and he comes down.
		if (!S.bDead && S.Info->Name == "KiteCaptain" && InAir(S)) Ground(S, 1.f);
		// A good kick where the note on his back asks for it.
		if (!S.bDead && S.Info->Name == "BoardGiant" && X < 0.f && Now >= S.StopRest) 
		{
			// Never shorter than what already holds him. And once that is over, he is dazed by this, not wrestled again by somebody who left long ago.
			if (Now >= S.StopUntil) S.StopClip = ESurferClip::Hit;
			S.StopUntil = FMath::Max(S.StopUntil, Now + 2.0); S.StopRest = Now + 9.0; Round->Noise("TinyHurt", S.Pos);
		}
	}
	Car->Toss(FVector(Out.X * 850.f, Out.Y * 850.f, 300.f));
	Round->FoamPuff(Car->GetActorLocation(), 1.f);
}
