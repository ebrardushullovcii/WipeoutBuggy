// What each weapon does. FireX starts something, MoveX carries it on every frame, DrawWeapons shows it all.
#include "Arsenal.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "Trucks.h"
#include "WeaponClear.h"
#include "WeaponStage.h"
#include "WeaponTrick.h"

namespace
{
	const FLinearColor Sun(1.f, 0.72f, 0.1f), Fiery(1.f, 0.36f, 0.04f), Cocoa(0.24f, 0.1f, 0.03f), Coconut(0.95f, 0.92f, 0.82f), Duckling(1.f, 0.62f, 0.02f), Soap(0.75f, 0.92f, 1.f), Pinky(0.95f, 0.45f, 0.62f), Sea(0.16f, 0.56f, 0.95f), Froth(0.93f, 0.99f, 1.f), Dirt(0.42f, 0.2f, 0.08f);
	FVector Skyward(float Z) { return FVector(0, 0, Z); }
	float YawAlong(const FVector& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	FVector Toward(float Yaw) { return FRotator(0, Yaw, 0).Vector(); }
	float Eased(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

bool AArsenal::Fire(FName N, const FShot& W)
{
	if (FWeaponAct* Mine = Act(N)) return W.bEvolved ? Mine->FireEvolved(W) : Mine->Fire(W);
	if (FLateAct* X = Late(N))
	{
		const bool bShot = X->FireEvolved(FTricks::Stronger(W));
		if (!X->KeepsWeapon()) return bShot;
	}
	if (N == "PersonalWave") return FireRing(W);
	if (N == "SharkPack") return FireSharks(W);
	if (N == "BeachBall") return FireBalls(W, false);
	if (N == "CoconutMortar") return FireCoconuts(W);
	if (N == "RubberDuckArmy") return FireDucks(W);
	if (N == "BoomerangSurfboard") return FireBoards(W);
	if (N == "TornadoDrift") return FireStorms(W);
	if (N == "BubbleBlower") return FireBubbles(W);
	if (N == "FireTrail") return true; // laid while driving, see MoveFire
	if (N == "Tsunami") return FireTide(W);
	if (N == "Pinball") return FireBalls(W, true);
	if (N == "LoudSpeakers") return FireBeat(W);
	if (N == "DiscoBall") return FireParty(W);
	if (N == "HarpoonChain") return FireDogs(W);
	if (N == "GiantOctopus") return FireArms(W);
	if (N == "InflatableFlamingo") return false; // he never stops, see MoveBirds
	return false;
}

// ---------------------------------------------------------------- personal wave

bool AArsenal::FireRing(const FShot& W)
{
	const FVector C = CarAt();
	if (!bAlways && !AnyNear(CarFlat(), W.Reach + 150.f, W)) return false;
	FRipple R;
	R.W = W; R.At = C; R.Vel = Round->Car()->GetState().Velocity; R.Yaw = Round->Car()->GetActorRotation().Yaw;
	R.Arc = FMath::Min(W.L->Arc * (1.f + 0.2f * Load.Power.ExtraCount), 360.f);
	R.bSeen = Seen("PersonalWave") < 6;
	Ripples.Add(MoveTemp(R));
	Say(W.L->Level >= 3 ? "PersonalWaveBig" : "PersonalWave", C);
	return true;
}

void AArsenal::MoveRipples(float Dt)
{
	const double T = Now();
	for (FRipple& R : Ripples)
	{
		// The wave keeps the car's own speed, so it always runs ahead of you.
		R.At += FVector(R.Vel.X, R.Vel.Y, 0) * Dt * 0.85f;
		const float Before = R.Front;
		R.Front += 2400.f * Dt;
		// A small wave reaches further to the sides than it looks, so foam runs along the whole front.
		if (R.bSeen && R.W.Look < 0.95f && FMath::FRand() < Dt * 60.f)
		{
			const FVector P = R.At + Toward(R.Yaw + FMath::FRandRange(-0.5f, 0.5f) * FMath::Min(R.Arc, 180.f)) * R.Front;
			Round->Fx()->Puff(FVector(P.X, P.Y, Floor(FVector2f(P.X, P.Y), R.At.Z) + 25.f), 34.f, FLinearColor(0.93f, 0.99f, 1.f), 0.35f, 0.7f);
		}
		if (R.bSeen && Before < R.W.Reach && R.Front >= R.W.Reach) StripFx::WaveBreaks(this, R.At, R.Yaw, R.Arc, R.W.Reach, [this, Z = R.At.Z](const FVector2f& P) { return Floor(P, Z); });
		const FVector2f C(R.At.X, R.At.Y), F(FMath::Cos(FMath::DegreesToRadians(R.Yaw)), FMath::Sin(FMath::DegreesToRadians(R.Yaw)));
		for (FSurfer* S : Near(C, FMath::Min(R.Front, R.W.Reach), R.W))
		{
			if (R.Done.Contains(S->Id) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held) continue;
			const FVector2f U = (S->Flat() - C).GetSafeNormal();
			const float Angle = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(FVector2f::DotProduct(U, F), -1.f, 1.f)));
			// Past half a circle the rest of the arc is the second wave behind the car.
			const bool bFront = Angle < FMath::Min(R.Arc, 180.f) * 0.5f, bBack = R.Arc > 180.f && 180.f - Angle < (R.Arc - 180.f) * 0.5f;
			if (!bFront && !bBack && R.Arc < 360.f) continue;
			R.Done.Add(S->Id);
			S->WetUntil = T + 1.0;
			S->Vel = FVector(U.X * 700.f + R.Vel.X * 0.5f, U.Y * 700.f + R.Vel.Y * 0.5f, 0);
			Wound(*S, R.W.Damage, R.W);
			if (S->bDead) continue;
			// The first ones hop on and ride the crest. The rest get washed back.
			const float Push = R.W.L->Push;
			const FVector2f Carry = U * (420.f + Push * 90.f) + FVector2f(R.Vel.X, R.Vel.Y) * 0.55f;
			if (R.Riders < 6 && S->Info->PushTaken >= 0.8f) { ++R.Riders; Crowd->StartRide(*S, Carry, 0.42f + Push * 0.06f); }
			else Crowd->Push(*S, Push, U);
		}
	}
	Ripples.RemoveAll([](const FRipple& R) { return R.Front > R.W.Reach + 500.f; });
}

// ---------------------------------------------------------------- shark pack

bool AArsenal::FireSharks(const FShot& W)
{
	TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
	{
		// Like real ones: whoever strays from the group. Rather somebody ahead than somebody you have already passed.
		const FVector Ahead = Round->Car()->GetActorForwardVector();
		FSurfer* S = Choose(List, 18, [&](const FSurfer& O) { return 4.f * float((O.Pos - CarAt()).GetSafeNormal2D() | Ahead) - float(Around(O.Flat(), 450.f)); });
		if (bTastes && List.Num() > W.Count) List.RemoveSingleSwap(S);
		if (S->bDead) continue;
		if (!Sharks.IsValidIndex(i)) { for (FSurfer* O : Near(S->Flat(), W.Radius, W)) Strike(*O, W.Damage, W); continue; }
		const int32 Id = S->Id;
		if (!Sharks[i].bBit) BiteNow(Sharks[i]);
		if (Round->IsOver() || !Sharks.IsValidIndex(i)) return true;
		S = Who(Id);
		if (!S || S->bDead) continue;
		FShark& K = Sharks[i];
		K.W = W; K.T = 0.f; K.bBit = false; K.Target = S->Id; K.From = K.At; K.Aim = S->Pos;
	}
	return true;
}

void AArsenal::BiteNow(FShark& K)
{
	K.bBit = true;
	if (const FSurfer* S = Who(K.Target)) K.Aim = S->Pos;
	const FVector2f A(K.Aim.X, K.Aim.Y);
	const FVector Dir = Toward(K.Yaw);
	for (FSurfer* S : Near(A, FMath::Max(K.W.Radius, 60.f), K.W))
	{
		FBlow B; B.Kick = Dir * Dice.FRandRange(200.f, 420.f) + Skyward(Dice.FRandRange(820.f, 1080.f)); B.End = Dice.FRand() < 0.5f ? ESurferClip::Dragged : ESurferClip::Num;
		Strike(*S, K.W.Damage, K.W, B);
	}
	Round->Fx()->Splash(K.Aim + Skyward(30), 0.55f * K.Size);
	if (K.W.Look < 0.95f && FCalmView::bOn && FCalmView::bGrows && FCalmView::Marks.Now() > 0.f) Round->Fx()->Ring(K.Aim, FMath::Max(K.W.Radius, 60.f), Froth, 0.22f); // a small one bites further than it looks
	Say("SharkBite", K.Aim, 1.f, K.Size > 1.5f ? 0.7f : 1.f);
}

void AArsenal::MoveSharks(float Dt)
{
	const int32 Level = Load.WeaponLevel("SharkPack");
	if (!Level || Late("SharkPack")) { Sharks.Reset(); return; } // once evolved, they rehearse in their pool
	const FShot W = MakeShot("SharkPack");
	const int32 Want = FMath::Min(W.Count, 18);
	const FVector C = CarAt();
	while (Sharks.Num() > Want) Sharks.Pop();
	while (Sharks.Num() < Want) { FShark K; K.At = C; K.W = W; Sharks.Add(K); }
	SharkTurn += Dt * 1.1f;
	const FVector Going = Round->Car()->GetState().Velocity;
	const float Speed = Going.Size2D();
	constexpr float Pace = 1.55f;
	for (int32 i = 0; i < Sharks.Num(); ++i)
	{
		FShark& K = Sharks[i];
		K.Size = (Level >= 5 && i == 0 ? 1.8f : 1.15f) * W.Look;
		const FVector Was = K.At;
		if (K.T >= 0.f)
		{
			// Rushes in, leaps, and the jaws close on the surfer.
			K.T += Dt;
			if (const FSurfer* S = Who(K.Target); S && !K.bBit) K.Aim = S->Pos;
			const FVector Dir = (K.Aim - K.From).GetSafeNormal2D();
			const FVector Spot = K.Aim - Dir * 190.f * K.Size;
			const float A = FMath::Min(K.T / 0.28f, 1.f);
			K.At = FMath::Lerp(K.From, Spot, A * A * (2.f - A));
			if (!Dir.IsNearlyZero()) K.Yaw = YawAlong(Dir);
			K.Deep = FMath::FInterpTo(K.Deep, 0.f, Dt, 16.f);
			if (!K.bBit && K.T * Pace >= 0.6f) BiteNow(K);
			if (K.T * Pace >= 1.15f) K.T = -1.f;
		}
		else
		{
			// An escort left and right of the car, with nothing but the fins above the ground. The first ones swim where the driver sees them.
			const float A = FMath::DegreesToRadians(Round->Car()->GetActorRotation().Yaw + (i % 2 ? 1.f : -1.f) * (36.f + 27.f * (i / 2 % 5)) + 13.f * FMath::Sin(SharkTurn * 1.9f + i * 1.3f)), R = 440.f + 90.f * (i / 2 % 3) + Speed * 0.05f;
			FVector To = C + Going * 0.18f + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R;
			if (FCalmView::bOn)
			{
				// Beside the car instead of in front of it, so the road stays free. The driver still sees the first ones left and right.
				const float Beside = FMath::DegreesToRadians(Round->Car()->GetActorRotation().Yaw + (i % 2 ? 1.f : -1.f) * (76.f + 16.f * (i / 2 % 5)) + 6.f * FMath::Sin(SharkTurn * 1.9f + i * 1.3f));
				To = C + Going * 0.24f + FVector(FMath::Cos(Beside), FMath::Sin(Beside), 0) * (470.f + 90.f * (i / 2 % 3));
			}
			K.At += (To - K.At) * (1.f - FMath::Exp(-(4.f + Speed * 0.004f) * Dt));
			const FVector Way2 = K.At - Was;
			if (Way2.Size2D() > 1.f) K.Yaw += FMath::FindDeltaAngleDegrees(K.Yaw, YawAlong(Way2)) * FMath::Min(Dt * 9.f, 1.f);
			K.Deep = FMath::FInterpTo(K.Deep, 1.f, Dt, 5.f);
		}
		K.At.Z = Floor(FVector2f(K.At.X, K.At.Y), C.Z);
		if (K.Deep > 0.5f && Speed > 300.f && FMath::FRand() < Dt * 7.f) Round->Fx()->Puff(K.At + Skyward(15), 22.f, Froth, 0.35f, 1.f, 0.2f, Skyward(120));
	}
}

// ---------------------------------------------------------------- beach ball and pinball

bool AArsenal::FireBalls(const FShot& W, bool bSuper)
{
	const FNearList List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const FName Mine = W.Name();
	const FVector From = bSuper ? PartPoint(Mine, "Ball_Spawn", FVector(0, 80, 60)) : PartPoint(Mine, NAME_None, FVector(0, 0, 70));
	const int32 Most = bSuper ? 8 : 12;
	int32 Out = Seen(Mine);
	for (int32 i = 0; i < W.Count; ++i)
	{
		// Right into the thickest group. The others may land somewhere else.
		const FSurfer* S = Choose(List, i ? 5 : 14, [this](const FSurfer& O) { return float(Around(O.Flat(), 350.f)); });
		FBall B;
		B.W = W; B.bSuper = bSuper; B.bBonk = bSuper && i % 5 >= 3; B.Target = S->Id; B.From = B.At = From; B.To = S->Pos;
		B.Radius = FMath::Min(FMath::Max(W.Radius, 40.f) * (bSuper ? 1.f : BallSize()), BallMost() * 100.f);
		B.Flight = FMath::Clamp(float(FVector::Dist2D(From, S->Pos)) / 3200.f, 0.26f, 0.8f);
		B.Arch = 160.f + FVector::Dist2D(From, S->Pos) * 0.22f;
		B.T = bSuper ? -0.13f * (i % 5) / B.Flight : -0.1f * i / B.Flight;
		B.Spin = Dice.FRand() * 360.f;
		B.bSeen = Out++ < Most;
		Balls.Add(MoveTemp(B));
	}
	Say(bSuper ? "PinballFire" : "BallThrow", From);
	return true;
}

void AArsenal::MoveBalls(float Dt)
{
	AFxField* Fx = Round->Fx();
	for (int32 b = 0; b < Balls.Num(); ++b)
	{
		FBall& B = Balls[b];
		B.Spin += Dt * (B.bBonk ? 900.f : 320.f);
		if (B.Out >= 0.f)
		{
			// Out of bounces: the valve pops open and it whizzes off.
			B.Out += Dt;
			B.Zip = (B.Zip + FMath::VRand() * 9000.f * Dt).GetClampedToSize(900., 1700.);
			B.At += B.Zip * Dt;
			if (B.bSeen && FMath::FRand() < Dt * 45.f) Fx->Puff(B.At, 26.f, FLinearColor::White, 0.35f);
			continue;
		}
		B.T += Dt / B.Flight;
		if (B.T < 0.f) { B.At = B.From; continue; }
		if (const FSurfer* S = Who(B.Target)) B.To = S->Pos;
		const FVector To = B.To + Skyward(B.Radius * 0.9f * B.W.Look);
		const float A = FMath::Min(B.T, 1.f);
		B.At = FMath::Lerp(B.From, To, A) + Skyward(B.Arch * 4.f * A * (1.f - A));
		if (B.T < 1.f) continue;

		// Bounce: everyone under it gets it, and it grows.
		const FVector2f P(B.To.X, B.To.Y);
		const FShot W = B.W;
		const float Damage = W.Damage * (1.f + W.L->Grow * B.Hits);
		const FVector Dir = (To - B.From).GetSafeNormal2D();
		const float Radius = B.Radius; const bool bSuper = B.bSuper, bSeenBall = B.bSeen;
		int32 Hit = 0;
		for (FSurfer* S : Near(P, Radius, W))
		{
			FBlow Blow; Blow.bAlone = true;
			Blow.Kick = Dir * Dice.FRandRange(250.f, 600.f) + FVector(S->Flat().X - P.X, S->Flat().Y - P.Y, 0) * 2.5f + Skyward(Dice.FRandRange(520.f, 900.f));
			if (bSuper) Blow.End = ESurferClip::Stuffed;
			Strike(*S, Damage, W, Blow);
			++Hit;
		}
		if (b >= Balls.Num()) return; // the round ended with this hit
		if (!bSuper) BallHits += Hit;
		if (bSeenBall)
		{
			Fx->Burst(B.To, bSuper ? 7 : 4, 0.5f + Radius / 500.f, bSuper ? Sun : FLinearColor(0.95f, 0.2f, 0.12f), FLinearColor::White, bSuper ? 1.6f : 0.4f);
			if (bSuper) Fx->Ring(B.To, Radius * 1.3f, Sun, 0.22f);
			else if (W.Look < 0.9f) Fx->Ring(B.To, Radius, FLinearColor(0.95f, 0.2f, 0.12f), 0.2f); // it hits further than it looks
			Say(!bSuper ? "BallBounce" : B.bBonk ? "PinballBonk" : "PinballBounce", B.To, 1.f, bSuper ? 1.f : FMath::Max(FMath::Pow(0.95f, B.Hits), 0.6f));
			if (bSuper && Hit) Say("PinballBumper", B.To);
			if (Radius > 250.f) Shake(B.To, 0.14f);
		}
		++B.Hits;
		B.Radius = FMath::Min(B.Radius * (1.f + W.L->Grow * 0.5f), Round->Rule("BallMostRadius") * 100.f * FMath::Min((1.f + Load.Power.Area) * (bSuper ? 1.f : BallSize()), BallMost() / FMath::Max(Round->Rule("BallMostRadius"), 0.1f)));
		// On to the next thick group, but not the one it just flattened.
		FSurfer* Next = B.Hits < W.Bounces ? Choose(Near(P, 1200.f, W), 10, [&](const FSurfer& O) { return float(Around(O.Flat(), Radius + 100.f)) - (FVector2f::Distance(O.Flat(), P) < Radius ? 100.f : 0.f); }) : nullptr;
		B.From = B.To + Skyward(B.Radius * 0.9f);
		if (!Next) { B.Out = 0.f; B.Zip = Skyward(1000.f) + FMath::VRand() * 700.f; continue; }
		const float Late = FMath::Max((B.T - 1.f) * B.Flight, 0.f);
		B.Target = Next->Id; B.To = Next->Pos;
		const float Far = FVector::Dist2D(B.From, B.To);
		B.Flight = FMath::Clamp(Far / 2600.f, 0.24f, 0.46f); B.Arch = 170.f + Far * 0.18f + B.Radius * 0.6f;
		B.T = FMath::Min(Late / B.Flight, 0.99f);
	}
	Balls.RemoveAll([](const FBall& B) { return B.Out > 0.55f; });
}

// ---------------------------------------------------------------- coconut mortar, and the meteors that come down with a landing

bool AArsenal::FireCoconuts(const FShot& W)
{
	const FNearList List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	int32 Out = Seen("CoconutMortar");
	const FVector From = PartPlace("CoconutMortar").TransformPosition(FVector(0, 0, 100));
	for (int32 i = 0; i < W.Count; ++i)
	{
		const FSurfer* S = Choose(List, i ? 4 : 10, [this, Blast = W.Radius](const FSurfer& O) { return float(Around(O.Flat(), Blast)); });
		if (!S) break;
		FBomb B;
		B.W = W; B.Damage = W.Damage; B.Target = S->Id; B.From = B.At = From;
		B.Flight = FMath::Clamp(1.f + float(FVector::Dist2D(From, S->Pos)) / 9000.f, 1.f, 1.9f);
		B.To = Lead(*S, B.Flight); B.T = -0.09f * i;
		B.Arch = 900.f + FVector::Dist2D(From, S->Pos) * 0.22f;
		B.bSeen = Out++ < 8;
		Bombs.Add(MoveTemp(B));
	}
	Say("MortarFire", From);
	Round->Fx()->Burst(From, 5, 0.4f, FLinearColor(0.9f, 0.85f, 0.75f), FLinearColor(0.6f, 0.55f, 0.5f), 0.1f, 100.f);
	return true;
}

void AArsenal::MoveBombs(float Dt)
{
	AFxField* Fx = Round->Fx();
	for (int32 b = 0; b < Bombs.Num(); ++b)
	{
		FBomb& B = Bombs[b];
		const float Was = B.T;
		B.T += Dt / B.Flight;
		if (B.T < 0.f) continue;
		// It corrects its aim until shortly before it lands.
		if (const FSurfer* S = Who(B.Target); S && B.T < 0.7f) { const FVector To = Lead(*S, (1.f - B.T) * B.Flight); B.To = Was < 0.f ? To : FMath::VInterpTo(B.To, To, Dt, 6.f); }
		B.To.Z = Floor(FVector2f(B.To.X, B.To.Y), B.To.Z);
		const float A = FMath::Min(B.T, 1.f);
		B.At = FMath::Lerp(B.From, B.To, A) + Skyward(B.Arch * 4.f * A * (1.f - A));
		if (B.bSeen && FMath::FRand() < Dt * (B.bMeteor ? 90.f : 26.f)) Fx->Puff(B.At, B.bMeteor ? 60.f : 24.f, B.bMeteor ? Fiery : FLinearColor(0.9f, 0.88f, 0.85f), 0.45f, B.bMeteor ? 1.f : 0.5f, B.bMeteor ? 3.f : 0.1f);
		if (B.T < 1.f) continue;
		const FBomb Now2 = B;
		const FWeaponShow::FScope Mine2(Now2.W.Name(), ShowOf(Now2.W.Name()));
		Bombs.RemoveAt(b--);
		const FVector2f P(Now2.To.X, Now2.To.Y);
		for (FSurfer* S : Near(P, Now2.W.Radius, Now2.W))
		{
			const FVector Dir = (S->Pos - Now2.To).GetSafeNormal2D();
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Dir * Dice.FRandRange(450.f, 900.f) + Skyward(Dice.FRandRange(700.f, 1150.f));
			Strike(*S, Now2.Damage, Now2.W, Blow);
		}
		if (Now2.bSeen)
		{
			const float Big = Now2.W.Radius / 450.f;
			Fx->Burst(Now2.To, 18, 1.1f * Big, Now2.bMeteor ? Fiery : Cocoa, Now2.bMeteor ? Sun : Coconut, Now2.bMeteor ? 2.5f : 0.25f);
			Fx->Burst(Now2.To, 8, 0.8f * Big, Fiery, Sun, 3.f, 200.f);
			Fx->Ring(Now2.To, Now2.W.Radius, Now2.bMeteor ? Fiery : Sun, 0.35f);
			if (Now2.bMeteor) Show("Footprint", "Footprint_Stomp", FTransform(OnSlope(Now2.To, Dice.FRand() * 360.f), Now2.To + Skyward(6), FVector(Now2.W.Radius / 600.f * 0.7f)), 3.f, 0.8f);
			else if (FWeaponShow::Extras()) for (int32 k = 0; k < 2; ++k)
			{
				Show("Coconut_Halves", NAME_None, FTransform(FQuat(FMath::VRand(), FMath::FRand() * PI), Now2.To + Skyward(60), FVector(1.4f)), 1.3f, 0.3f);
				if (Decor.Num()) { FDecor& D = Decor.Last(); D.Vel = FMath::VRand().GetSafeNormal2D() * 380. + Skyward(700); D.Turn = FRotator(FMath::FRandRange(200.f, 600.f), FMath::FRandRange(200.f, 600.f), 0); }
			}
		}
		Say(Now2.bMeteor ? "MeteorLand" : "MortarLand", Now2.To, Now2.bMeteor ? 0.7f : 1.f);
		Shake(Now2.To, Now2.bMeteor ? 0.4f : 0.25f);
		if (FLateAct* X = Now2.bMeteor ? nullptr : Late("CoconutMortar")) X->LandedAt(Now2.To, Now2.W);
	}
}

void AArsenal::CarLanded(float AirTime)
{
	Landed = Now();
	if (!Round->IsOver()) for (const FCarried& X : TArray<FCarried>(Load.Weapons)) if (FWeaponAct* Mine = Act(X.Name)) { const FWeaponShow::FScope Scope(X.Name, ShowOf(X.Name)); Mine->Landed(AirTime); }
	FGun* G = Guns.Find("MeteorLanding");
	if (!G || Round->IsOver() || AirTime < 0.25f) return;
	const FShot W = MakeShot("MeteorLanding");
	const FWeaponShow::FScope Mine2("MeteorLanding", ShowOf("MeteorLanding"));
	const FVector C = CarAt();
	const FVector At(C.X, C.Y, Floor(CarFlat(), C.Z));
	if (C.Z - At.Z > 400.) return; // on a roof or a bridge: nobody down there feels it
	const float High = AirTime / 1.1f;
	G->Fired = Landed;
	const FNearList Under = Near(CarFlat(), W.Radius, W);
	if (Under.Num()) ++Shots.FindOrAdd("MeteorLanding"); // a landing far from everybody says nothing about the weapon
	for (FSurfer* S : Under)
	{
		const FVector Dir = (S->Pos - At).GetSafeNormal2D();
		FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Dir * Dice.FRandRange(600.f, 1100.f) + Skyward(FMath::Min(700.f + 350.f * High, 1600.f));
		Strike(*S, W.Damage * High, W, Blow);
	}
	if (AirTime < 0.45f) return;
	const float Show2 = FMath::Clamp(0.6f + High * 0.4f, 0.6f, 1.6f), Yaw = Round->Car()->GetActorRotation().Yaw;
	// A belly flop's crater lies in the same spot.
	if (!Round->Trick.FlopLandsNow()) Show("Footprint", "Footprint_Stomp", FTransform(OnSlope(At, Yaw), At + Skyward(6), FVector(W.Radius / 600.f)), 4.f, 1.f);
	Round->Fx()->Burst(At, 26, Show2, Dirt, Fiery, 0.6f);
	Round->Fx()->Ring(At, W.Radius, Fiery, 0.4f);
	Say("MeteorLand", At, FMath::Clamp(0.7f + 0.3f * High, 0.7f, 1.4f));
	if (Dice.FRand() < 0.34f) After(0.25f, [this] { Say("MeteorRex", CarAt()); });
	Shake(At, 0.4f + 0.3f * High);
	if (FLateAct* X = Late("MeteorLanding")) X->LandedAt(At, W);
	for (int32 i = 1; i < W.Count; ++i)
	{
		const FSurfer* S = Thickest(CarFlat(), 2500.f, W.Radius, W, 4);
		if (!S) break;
		FBomb B;
		B.W = W; B.Damage = W.Damage * High; B.bMeteor = true; B.Target = S->Id; B.Flight = 0.5f; B.T = -0.16f * i; B.Arch = 0.f; B.To = S->Pos;
		B.From = B.At = S->Pos + FVector(Dice.FRandRange(-1400.f, 1400.f), Dice.FRandRange(-1400.f, 1400.f), 3600.f);
		B.bSeen = Seen("MeteorLanding") < 6;
		if (i == 1) Say("MeteorFall", S->Pos);
		Bombs.Add(MoveTemp(B));
	}
}

// ---------------------------------------------------------------- rubber duck army

bool AArsenal::FireDucks(const FShot& W)
{
	const FNearList List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const double T = Now();
	for (int32 i = 0; i < W.Count; ++i)
	{
		// Of three surfers it takes the one furthest ahead, so most of the show is in front of the driver.
		FSurfer* S = nullptr;
		float Best = -1e9f;
		for (int32 k = 0; k < 3; ++k) { FSurfer* O = List[Dice.RandRange(0, List.Num() - 1)]; const float D = (O->Pos - CarAt()) | Round->Car()->GetActorForwardVector(); if (D > Best) { Best = D; S = O; } }
		if (Ducks.IsValidIndex(i) && (Ducks[i].Mood == 1 || Ducks[i].Mood == 2))
		{
			FDuck& D = Ducks[i];
			D.Mood = 3; D.T = -0.07f * i; D.Target = S->Id; D.W = W; D.From = D.At;
			D.Ready = T + 0.7 + 0.13 * i; // the next one drops out of the machine a little later
		}
		else if (!S->bDead) for (FSurfer* O : Near(S->Flat(), W.Radius, W)) Strike(*O, W.Damage, W);
	}
	Say("DuckOut", CarAt());
	return true;
}

void AArsenal::DuckBoom(FDuck& D)
{
	const FVector At = D.At;
	const FShot W = D.W;
	const float Size = D.Size;
	D.Mood = 0;
	for (FSurfer* S : Near(FVector2f(At.X, At.Y), W.Radius, W))
	{
		FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice.FRandRange(500.f, 800.f) + Skyward(Dice.FRandRange(650.f, 1000.f));
		Strike(*S, W.Damage, W, Blow);
	}
	Round->Fx()->Burst(At, 13, FMath::Min(0.9f * Size, 1.7f), Duckling, Fiery, 1.1f);
	Round->Fx()->Ring(At, W.Radius, Duckling, 0.28f);
	Say("DuckBoom", At, 1.f, Size > 1.6f ? 0.65f : 1.f);
	Shake(At, Size > 1.6f ? 0.3f : 0.12f);
	if (FLateAct* X = Late("RubberDuckArmy")) X->LandedAt(At, W);
}

void AArsenal::MoveDucks(float Dt)
{
	const int32 Level = Load.WeaponLevel("RubberDuckArmy");
	if (!Level) { Ducks.Reset(); return; }
	const FShot W = MakeShot("RubberDuckArmy");
	const int32 Want = FMath::Min(W.Count, 11);
	const double T = Now();
	while (Ducks.Num() > Want) Ducks.Pop();
	while (Ducks.Num() < Want) { FDuck D; D.Ready = T + 0.3 + 0.13 * Ducks.Num(); Ducks.Add(D); }
	const FVector C = CarAt();
	bool bMarch = false;
	const FVector Ahead = Round->Car()->GetActorForwardVector().GetSafeNormal2D(), Side(-Ahead.Y, Ahead.X, 0);
	const float Car = Round->Car()->GetSize();
	for (int32 i = 0; i < Ducks.Num(); ++i)
	{
		FDuck& D = Ducks[i];
		const bool bGiant = Level >= 5 && i == Want - 1;
		D.Size = (bGiant ? 2.3f : 1.35f) * W.Look;
		// Two columns beside the car, where the driver can see them march. The giant leads the way on the left.
		const int32 Line = i / 2;
		FVector Row = C + (bGiant ? Ahead * 330.f * Car - Side * 430.f * Car : Ahead * (90.f - 165.f * Line) * Car + Side * (i % 2 ? -1.f : 1.f) * (270.f + 25.f * (Line % 2)) * Car);
		Row.Z = Floor(FVector2f(Row.X, Row.Y), C.Z);
		// Or a merry-go-round in the air above the car, where they hide nothing. They march on as if there was ground.
		const bool bAbove = FCalmView::bOn && !Late("RubberDuckArmy");
		const float Turn = FMath::Fmod(ArtClock * 80.f + 360.f * i / Want, 360.f);
		if (bAbove) Row = C + Toward(Turn) * ((190.f + 12.f * Want) * Car) + Skyward(490.f * Car + 12.f * FMath::Sin(ArtClock * 3.f + i));

		const FVector Was = D.At;
		if (D.Mood == 0) { if (T >= D.Ready) { D.Mood = 1; D.T = 0.f; D.From = PartPlace("RubberDuckArmy").TransformPosition(FVector(0, -40, 25)); D.At = D.From; } else continue; }
		if (D.Mood == 1)
		{
			// Hops out of the gumball machine and lands in the row.
			D.T += Dt / 0.42f;
			D.At = FMath::Lerp(D.From, Row, FMath::Min(D.T, 1.f)) + Skyward(260.f * 4.f * D.T * (1.f - FMath::Min(D.T, 1.f)));
			if (D.T >= 1.f) D.Mood = 2;
		}
		else if (D.Mood == 2) { D.At = FMath::Lerp(D.At, Row, 1.f - FMath::Exp(-22.f * Dt)); bMarch = true; }
		else
		{
			// Charge!
			D.T += Dt;
			const FSurfer* S = Who(D.Target);
			if (!S) { S = Any(Near(FVector2f(D.At.X, D.At.Y), 900.f, D.W)); if (S) D.Target = S->Id; }
			const FVector To = S ? S->Pos : D.At + Toward(D.Yaw) * 300.f;
			if (D.T > 0.f) D.At += (To - D.At).GetSafeNormal2D() * FMath::Min(2700.f * Dt, float(FVector::Dist2D(To, D.At)));
			else D.At = FMath::Lerp(D.At, Row, 1.f - FMath::Exp(-22.f * Dt));
			const float Ground = Floor(FVector2f(D.At.X, D.At.Y), To.Z);
			const bool bThere = FVector::Dist2D(To, D.At) < 90.f || D.T > 1.1f;
			if (!bAbove || bThere || D.At.Z < Ground) D.At.Z = Ground;
			else if (D.T > 0.f) D.At.Z = FMath::Lerp(double(Ground), D.At.Z, double(FMath::Exp(-9.f * Dt))); // from up there he dives
			bMarch = true;
			if (bThere) { DuckBoom(D); if (!Ducks.IsValidIndex(i)) return; continue; }
		}
		const FVector Step = D.At - Was;
		if (bAbove && D.Mood < 3) D.Yaw = Turn + 90.f;
		else if (Step.Size2D() > 1.5f) D.Yaw += FMath::FindDeltaAngleDegrees(D.Yaw, YawAlong(Step)) * FMath::Min(Dt * 14.f, 1.f);
	}
	if (bMarch) Hum("duck_march_loop", C);
}

// ---------------------------------------------------------------- boomerang surfboard

bool AArsenal::FireBoards(const FShot& W)
{
	const FNearList List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const FVector From = PartPlace("BoomerangSurfboard").TransformPosition(FVector(0, 0, 90));
	int32 Out = Seen("BoomerangSurfboard");
	TArray<FVector> Used;
	for (int32 i = 0; i < W.Count; ++i)
	{
		// Each board takes its own direction if it can.
		FVector Dir = FVector::ZeroVector; float Best = -2.f;
		for (int32 k = 0; k < (bTastes ? 14 : 5); ++k)
		{
			const FVector D = (List[Dice.RandRange(0, List.Num() - 1)]->Pos - From).GetSafeNormal2D();
			float Gap = 1.f; for (const FVector& U : Used) Gap = FMath::Min(Gap, 1.f - float(D | U));
			float Score = Gap;
			if (bTastes)
			{
				// The line with the most surfers on it.
				int32 Line = 0;
				for (const FSurfer* O : List) { const FVector To = O->Pos - From; Line += FMath::Abs(To.X * D.Y - To.Y * D.X) < W.Radius + 60.f && To.X * D.X + To.Y * D.Y > 0.; }
				Score = Line * (Gap < 0.12f ? 0.25f : 1.f);
			}
			if (Score > Best) { Best = Score; Dir = D; }
			if (Used.IsEmpty() && !bTastes) break;
		}
		Used.Add(Dir);
		FBoard B;
		B.W = W; B.From = B.At = From; B.Dir = Dir; B.Out = FMath::Clamp(W.Reach / 3300.f, 0.55f, 1.2f); B.Bend = Dice.FRand() < 0.5f ? 0.2f : -0.2f; B.T = -0.08f * i;
		B.Far = From + Dir * W.Reach;
		B.bSeen = Out++ < 12;
		Boards.Add(MoveTemp(B));
	}
	Say("BoardThrow", From);
	return true;
}

void AArsenal::MoveBoards(float Dt)
{
	const FVector Home = PartPlace("BoomerangSurfboard").TransformPosition(FVector(0, 0, 90));
	int32 Loud = 0;
	for (int32 b = 0; b < Boards.Num(); ++b)
	{
		FBoard& B = Boards[b];
		B.T += Dt;
		if (B.T < 0.f) { B.At = B.From = Home; B.Far = Home + B.Dir * B.W.Reach; continue; }
		const FVector Side(-B.Dir.Y, B.Dir.X, 0);
		const bool bBack = B.T > B.Out;
		const float A = bBack ? FMath::Min((B.T - B.Out) / B.Out, 1.f) : B.T / B.Out;
		// Out fast, hangs for a moment, and comes home to wherever the car is now.
		FVector P = bBack ? FMath::Lerp(B.Far, Home, A * A) : FMath::Lerp(B.From, B.Far, FMath::Sin(A * PI * 0.5f));
		P += Side * (FMath::Sin(A * PI) * B.Bend * B.W.Reach * (bBack ? -1.f : 1.f));
		const float Low = Floor(FVector2f(P.X, P.Y), P.Z) + 115.f, Near2 = bBack ? A : 1.f - A;
		P.Z = FMath::Max(FMath::Lerp(Low, float(Home.Z), FMath::Square(Near2)), Low);
		const FVector2f Prev(float(B.At.X), float(B.At.Y)), Now2(float(P.X), float(P.Y));
		const FVector Go = (P - B.At).GetSafeNormal2D();
		B.At = P;
		if (Loud++ < 3) Hum("boomerang_loop", P);
		const FShot W = B.W;
		const float HitR = W.Radius + 50.f;
		const FVector2f Seg = Now2 - Prev;
		const float LenSq = Seg.SizeSquared() < FMath::Square(1500.f) ? Seg.SizeSquared() : 0.f; // further than 15 m in one step is a jump with a rescued car, not a flight
		const FNearList Hit = LenSq > 1.f ? Near((Prev + Now2) * 0.5f, 0.5f * FMath::Sqrt(LenSq) + HitR, W) : Near(Now2, HitR, W);
		for (FSurfer* S : Hit)
		{
			if (B.Done[bBack].Contains(S->Id) || S->Pos.Z > P.Z + 250.f) continue;
			if (LenSq > 1.f)
			{
				const float U = FMath::Clamp(FVector2f::DotProduct(S->Flat() - Prev, Seg) / LenSq, 0.f, 1.f);
				if (FVector2f::DistSquared(S->Flat(), Prev + Seg * U) > HitR * HitR) continue;
			}
			B.Done[bBack].Add(S->Id);
			FBlow Blow; Blow.bAlone = bBack; Blow.End = ESurferClip::Spun;
			Blow.Kick = Go * Dice.FRandRange(500.f, 800.f) + Side * Dice.FRandRange(-350.f, 350.f) + Skyward(Dice.FRandRange(550.f, 850.f));
			Strike(*S, W.Damage, W, Blow);
			if (!Boards.IsValidIndex(b)) return;
		}
		if (bBack && A >= 1.f)
		{
			Boards.RemoveAt(b--);
			if (FGun* G = Guns.Find("BoomerangSurfboard")) if (Now() - G->Fired > 0.5) G->Fired = Now() - 0.2; // the glove closes around it
			Say("BoardCatch", Home);
		}
	}
}

// ---------------------------------------------------------------- tornado drift

bool AArsenal::FireStorms(const FShot& W)
{
	const FVector C = CarAt();
	const double T = Now();
	int32 Out = Seen("TornadoDrift");
	for (int32 i = 0; i < W.Count; ++i)
	{
		FStorm S;
		S.W = W; S.Born = T; S.Until = T + W.Seconds; S.Next = T + FirstPortion(i, W.Count, 0.5f);
		const float A = i * 2.4f;
		const FVector Back = -Round->Car()->GetActorForwardVector().GetSafeNormal2D() * 450.f;
		S.At = CarFlat() + FVector2f(Back.X, Back.Y) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (i ? 500.f : 0.f);
		S.bSeen = Out++ < 6;
		Storms.Add(MoveTemp(S));
	}
	Say("TornadoStart", C);
	// The ring says how far it hits, so a small one starts with a small ring, right where it is.
	if (W.Look < 0.95f && Storms.Num()) { const FVector2f P = Storms.Last().At; Round->Fx()->Ring(FVector(P.X, P.Y, Floor(P, C.Z)), W.Radius, Pinky, 0.4f); }
	else Round->Fx()->Ring(C, 700.f, Pinky, 0.4f);
	Shake(C, 0.25f);
	return true;
}

void AArsenal::MoveStorms(float Dt)
{
	static const FName Seats[3] = { "catch_1", "catch_2", "catch_3" };
	const double T = Now();
	if (Load.WeaponLevel("TornadoDrift"))
	{
		if (DriftTime > 0.1f || Storms.Num()) Hum("washer_loop", CarAt());
		// While the spin cycle builds up, a pink whirl grows around the wheels.
		const FGun* G = Guns.Find("TornadoDrift");
		if (DriftTime > 0.35f && G && T > G->Next - 0.4)
		{
			const float Full = FMath::Min(DriftTime / 2.f, 1.f), A = ArtClock * 14.f;
			for (int32 i = 0; i < 2; ++i) if (FMath::FRand() < Dt * 60.f * Full) Round->Fx()->Puff(CarAt() + FVector(FMath::Cos(A + i * PI), FMath::Sin(A + i * PI), 0) * (170.f + 120.f * Full) + Skyward(-50.f + 160.f * FMath::FRand() * Full), 24.f + 26.f * Full, Pinky, 0.4f, 0.8f, 0.2f, FVector(-FMath::Sin(A + i * PI), FMath::Cos(A + i * PI), 0) * 500.f);
		}
	}
	for (int32 k = 0; k < Storms.Num(); ++k)
	{
		FStorm& S = Storms[k];
		const bool bOver = T >= S.Until;
		if (bOver)
		{
			if (!S.bSaidBye)
			{
				S.bSaidBye = true;
				Say("TornadoEnd", FVector(S.At.X, S.At.Y, CarAt().Z));
				for (int32& Id : S.Caught) { if (FSurfer* V = Who(Id)) Crowd->LetGo(*V, Dice.VRand().GetSafeNormal2D() * 700. + Skyward(600)); Id = 0; }
			}
			continue;
		}
		// Hunts the closest crowd.
		const FSurfer* To = nullptr; float Best = FMath::Square(3000.f);
		Crowd->Near(S.At, 3000.f, [&](FSurfer& V) { const float D = FVector2f::DistSquared(V.Flat(), S.At); if (D > FMath::Square(180.f) && D < Best && V.Mood != ESurferMood::Held) { Best = D; To = &V; } });
		if (To) S.At += (To->Flat() - S.At).GetSafeNormal() * 600.f * Dt;
		S.Spin += Dt;
		const FVector At(S.At.X, S.At.Y, Floor(S.At, CarAt().Z));
		Hum("tornado_loop", At);
		const float Scale = S.W.Radius / 300.f * S.W.Look;
		if (S.bSeen && FMath::FRand() < Dt * 24.f) { const float A = FMath::FRand() * 2.f * PI; Round->Fx()->Puff(At + FVector(FMath::Cos(A), FMath::Sin(A), 0) * S.W.Radius * 0.7f + Skyward(25), 45.f, FLinearColor(0.8f, 0.62f, 0.5f), 0.5f, 0.5f, 0.05f, FVector(-FMath::Sin(A), FMath::Cos(A), 0.4f) * 600.f); }
		// Up to three ride in it, right where the model has room for them.
		for (int32 c = 0; c < 3; ++c)
		{
			FSurfer* V = Who(S.Caught[c]);
			if (!V || V->Mood != ESurferMood::Held)
			{
				S.Caught[c] = 0;
				if (Dice.FRand() > Dt * 6.f) continue;
				V = Any(Near(S.At, S.W.Radius, S.W));
				if (!V || !Crowd->Hold(*V, float(S.Until - T), ESurferClip::Spun)) continue;
				S.Caught[c] = V->Id;
			}
			FVector Seat = Props.Spot("Tornado", Seats[c], "Tornado_Loop", float(T - S.Born)).GetLocation();
			if (Seat.IsNearlyZero()) { const float A = S.Spin * 6.f + c * 2.1f; Seat = FVector(FMath::Cos(A) * 160.f, FMath::Sin(A) * 160.f, 250.f + 120.f * c); }
			V->Pos = At + FPropArt::Facing(YawAlong(CarAt() - At)).RotateVector(Seat * Scale) - Skyward(85);
			V->Yaw += Dt * 540.f;
		}
		if (T < S.Next) continue;
		S.Next = T + 0.5;
		const FShot W = S.W;
		const FVector2f Mid = S.At;
		for (FSurfer* V : Near(Mid, W.Radius, W))
		{
			const FVector2f D = (V->Flat() - Mid).GetSafeNormal();
			FBlow Blow; Blow.End = ESurferClip::Spun; Blow.Kick = FVector(-D.Y * 750.f + D.X * 350.f, D.X * 750.f + D.Y * 350.f, Dice.FRandRange(800.f, 1200.f));
			Strike(*V, W.Damage * 0.5f, W, Blow);
			if (!V->bDead && V->Mood != ESurferMood::Held && V->Info->PushTaken >= 0.8f && Dice.FRand() < 0.5f) Crowd->KnockDown(*V, FVector(-D.Y * 520.f, D.X * 520.f, 620.f));
		}
		if (!Storms.IsValidIndex(k)) return;
	}
	Storms.RemoveAll([T](const FStorm& S) { return T >= S.Until + 1.6; });
}

// ---------------------------------------------------------------- bubble blower

bool AArsenal::FireBubbles(const FShot& W)
{
	TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const FVector Bell = PartPlace("BubbleBlower").TransformPosition(FVector(0, 0, 130));
	int32 Out = Bubbles.Num();
	for (int32 i = 0; i < W.Count && List.Num(); ++i)
	{
		// Whoever has got closest to the tank. Off they float.
		FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), Round->Map().Tank); });
		if (List.Num() > W.Count) List.RemoveSingleSwap(S);
		if (S->bDead) continue;
		if (Out++ >= 20) { Strike(*S, W.Damage, W); continue; }
		FBubble B;
		B.W = W; B.Target = S->Id; B.From = B.At = Bell; B.T = -0.35f - 0.09f * i; B.Yaw = Dice.FRand() * 360.f;
		Bubbles.Add(MoveTemp(B));
	}
	Say("BubbleBlow", Bell);
	return true;
}

void AArsenal::MoveBubbles(float Dt)
{
	const FVector Bell = PartPlace("BubbleBlower").TransformPosition(FVector(0, 0, 130));
	for (int32 b = 0; b < Bubbles.Num(); ++b)
	{
		FBubble& B = Bubbles[b];
		B.T += Dt;
		FSurfer* S = Who(B.Target);
		if (B.Mood == 0)
		{
			if (B.T < 0.f) { B.At = B.From = Bell; continue; }
			// Wobbles over to its surfer and swallows them.
			const float A = Eased(B.T / 0.5f);
			const FVector To = S ? S->Pos : B.At;
			B.At = FMath::Lerp(B.From, To, A) + Skyward(220.f * FMath::Sin(A * PI)) + FVector(FMath::Sin(B.T * 17.f), FMath::Cos(B.T * 13.f), 0) * 22.f;
			if (B.T < 0.5f) continue;
			if (!S) { B.Mood = 2; B.T = 0.f; continue; }
			B.bHeld = Crowd->Hold(*S, FMath::Max(B.W.L->StopSeconds, 0.5f) + 0.1f, ESurferClip::Bubble);
			B.Mood = B.bHeld ? 1 : 2; B.T = 0.f; B.From = B.At = S->Pos;
			if (!B.bHeld) { const FShot W = B.W; Say("BubblePop", B.At); Strike(*S, W.Damage, W); if (!Bubbles.IsValidIndex(b)) return; }
		}
		else if (B.Mood == 1)
		{
			// Up they go, upside down as always.
			const float Long = FMath::Max(B.W.L->StopSeconds, 0.5f);
			const float A = FMath::Min(B.T / Long, 1.f);
			B.At = B.From + Skyward(80.f + 330.f * Eased(A)) + FVector(FMath::Sin(B.T * 2.3f + B.Yaw), FMath::Cos(B.T * 1.9f + B.Yaw), 0) * 60.f * A;
			if (S) { S->Pos = B.At + Skyward(130.f - 85.f); S->Yaw += Dt * 40.f; }
			if (B.T < Long && S) continue;
			B.Mood = 2; B.T = 0.f;
			Say("BubblePop", B.At);
			Round->Fx()->Burst(B.At + Skyward(130), 9, 0.8f, Soap, Froth, 0.6f, 350.f);
			if (!S) continue;
			const FShot W = B.W;
			FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = FVector(Dice.FRandRange(-90.f, 90.f), Dice.FRandRange(-90.f, 90.f), 60.f);
			Crowd->LetGo(*S, Blow.Kick);
			Wound(*S, W.Damage, W, Blow);
			if (!Bubbles.IsValidIndex(b)) return;
		}
	}
	Bubbles.RemoveAll([](const FBubble& B) { return B.Mood == 2 && B.T > 0.75f; });
}

// ---------------------------------------------------------------- fire trail

float AArsenal::TrailShows(const FFire& F, double T)
{
	// Whatever would be see-through is drawn smaller instead (FClearFight). A tile that shrinks leaves a gap at both ends, so it does that only when it burns out.
	return FMath::Clamp(float(F.Until - T) * 2.f + 1.f, 0.f, 1.f);
}

void AArsenal::TrailTiles(TFunctionRef<void(const FVector& At, float Length)> Each) const
{
	const FWeaponShow::FScope Mine2("FireTrail", ShowOf("FireTrail"));
	for (const FFire& F : Fires)
	{
		float Left = TrailShows(F, Now()); FTransform At(F.At);
		if (Left < 1.f && FClearFight::Shrinks()) FClearFight::Shrink(Left, At);
		Each(F.At, F.Length * 106.f * float(At.GetScale3D().Y));
	}
}

void AArsenal::CloseCorner(FFire& F, float Yaw) const
{
	// In a turn two tiles would leave a wedge open on the outside. The new one reaches back over it.
	if (!bFireGoesOn) return;
	const float Bend = FMath::Min(FMath::Abs(FMath::FindDeltaAngleDegrees(LastFireYaw, Yaw)), 60.f), More = FMath::Min(2.3f * F.Radius * FMath::Tan(FMath::DegreesToRadians(Bend * 0.5f)), 250.f);
	F.Length += More / 100.f; F.At -= Toward(Yaw) * (More * 0.5f);
}

void AArsenal::LayFire(const FVector& To, int32 N)
{
	const double T = Now();
	const float Gone = FVector::Dist2D(To, LastFire);
	const FShot W = MakeShot("FireTrail");
	const FVector Dir = (To - LastFire).GetSafeNormal2D();
	for (int32 i = 0; i < N; ++i)
	{
		FFire F;
		F.At = FMath::Lerp(LastFire, To, (i + 0.5f) / N);
		F.At.Z = Floor(FVector2f(F.At.X, F.At.Y), F.At.Z);
		F.Turn = OnSlope(F.At, YawAlong(Dir));
		F.Born = T; F.Until = T + W.Seconds; F.Next = T + 0.1 + 0.05 * (Fires.Num() % 5); F.Radius = W.Radius; F.Length = Gone / N / 100.f; F.W = W; F.bBlue = W.L->Level >= 4; F.Seed = Dice.RandRange(0, 1000);
		bFireBackwards = !bFireBackwards; F.bBackwards = bFireBackwards; if (i == 0) CloseCorner(F, YawAlong(Dir));
		if (FLateAct* X = Late("FireTrail")) X->LandedAt(F.At, W);
		Fires.Add(MoveTemp(F));
	}
	LastFire = To; LastFireYaw = YawAlong(Dir); bFireGoesOn = true;
}

void AArsenal::PutTrail(const FFire& F, float Fade)
{
	// Every second tile lies the other way round, a centimeter higher. So the same colors meet, and nothing flickers where they overlap.
	const FQuat Turn = F.bBackwards ? F.Turn * FQuat(FVector::UpVector, PI) : F.Turn;
	const FTransform At(Turn, F.At + Skyward(F.bBackwards ? 6.f : 5.f), FVector(F.Radius / 200.f, F.Length / 2.f * 1.06f, 1.f));
	// It lies flat on the ground and hides nobody. What stands close to the car is drawn smaller, and for the trail that meant gaps right behind the wheels.
	TFunction<float(FName, const FBox&, const FTransform&, float)> Veil;
	Swap(Veil, Props.Veil);
	Props.Put(F.bBlue ? FName("Trail_Blue") : FName("Trail_Orange"), At, NAME_None, 0.f, nullptr, Fade);
	Swap(Veil, Props.Veil);
}

void AArsenal::MoveFire(float Dt)
{
	const double T = Now();
	const FBuggyState& State = Round->Car()->GetState();
	const FVector C = CarAt();
	Blaze = FMath::FInterpTo(Blaze, Load.WeaponLevel("FireTrail") && State.bBoosting && !Round->IsOver() ? 1.f : 0.f, Dt, 9.f);
	if (Load.WeaponLevel("FireTrail") && State.bBoosting && !Round->IsOver())
	{
		// The line follows the rear wheels, so one tile ends where the next begins, also in a turn and behind a long or a giant car.
		const ABuggyPawn* Mine = Round->Car();
		const FVector2f Tail = CarFlat() - FVector2f(FVector2D(Mine->GetActorForwardVector().GetSafeNormal2D())) * ((120.f - float(Mine->Model().Wheels[2].X)) * Mine->GetSize());
		const FVector At(Tail.X, Tail.Y, Floor(Tail, C.Z));
		// Short taps one after the other are one line too.
		if (!bBoostWas && !(bFireGoesOn && FVector::Dist2D(At, LastFire) < 150.)) { bFireGoesOn = false; LastFire = At; }
		if (!bBoostWas) { if (FGun* G = Guns.Find("FireTrail")) G->Fired = T; Say("FireStart", C); }
		const float Gone = FVector::Dist2D(At, LastFire);
		// A jump leaves a gap. A hop over a crest, however fast, stays so low that the ground under it burns.
		const float High = float(C.Z - At.Z) - Mine->Model().HullHeight;
		const bool bFlies = State.GroundedWheels == 0 && State.AirTime > 0.25f && High > 150.f;
		if (Gone > 1200.f || bFlies) { LastFire = At; bFireGoesOn = false; }
		else if (Gone >= 300.f)
		{
			LayFire(At, FMath::Clamp(FMath::RoundToInt(Gone / 300.f), 1, 4));
		}
		// Up to the wheels it burns already, so no gap runs behind the car. This piece is only drawn.
		FireHead.Length = 0.f;
		if (const float Rest = FVector::Dist2D(At, LastFire); !bFlies && Rest > 20.f && Rest < 1200.f)
		{
			const FShot W = MakeShot("FireTrail");
			const FVector Dir = (At - LastFire).GetSafeNormal2D();
			FireTip = At;
			FireHead.At = (LastFire + At) * 0.5; FireHead.At.Z = Floor(FVector2f(FireHead.At.X, FireHead.At.Y), FireHead.At.Z);
			FireHead.Turn = OnSlope(FireHead.At, YawAlong(Dir)); FireHead.Radius = W.Radius; FireHead.Length = Rest / 100.f; FireHead.bBlue = W.L->Level >= 4;
			FireHead.bBackwards = !bFireBackwards;
			CloseCorner(FireHead, YawAlong(Dir));
		}
	}
	else
	{
		// The last piece stays too, or a short boost would leave nothing.
		if (FireHead.Length > 0.6f && Load.WeaponLevel("FireTrail") && !Round->IsOver()) LayFire(FireTip, 1);
		FireHead.Length = 0.f;
	}
	float Close = 1e9f; FVector Loudest = C;
	const float FireBase = FMath::Max(FGameData::Get().Weapon("FireTrail", 1).Interval, 0.1f);
	const float FireRate = FMath::Max(RateOf("FireTrail"), 0.1f);
	for (int32 k = 0; k < Fires.Num(); ++k)
	{
		FFire& F = Fires[k];
		if (const float D = FVector::DistSquared(F.At, C); D < Close) { Close = D; Loudest = F.At; }
		if (T < F.Next || T >= F.Until) continue;
		const float Step = FMath::Max(0.5f * (F.W.L->Interval / FireBase) / FireRate, 0.08f);
		F.Next = T + FMath::Min(0.25f, Step * 0.5f);
		const FShot W = F.W; const FVector At = F.At;
		for (FSurfer* S : Near(FVector2f(At.X, At.Y), F.Radius, W))
		{
			if (S->Mood == ESurferMood::Held || S->Pos.Z > At.Z + 160.f) continue;
			S->HotUntil = T + 0.7;
			double& Rest = BurnRest.FindOrAdd(S->Id);
			if (T < Rest) continue; // tiles overlap, but nobody burns twice
			Rest = T + Step;
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = FVector(Dice.FRandRange(-350.f, 350.f), Dice.FRandRange(-350.f, 350.f), Dice.FRandRange(900.f, 1300.f));
			Strike(*S, W.Damage * 0.5f, W, Blow);
			if (!Fires.IsValidIndex(k)) return;
		}
	}
	if (Fires.Num())
	{
		Hum("fire_loop", Loudest);
		if (BurnRest.Num() > 500) for (auto It = BurnRest.CreateIterator(); It; ++It) if (T >= It.Value()) It.RemoveCurrent();
	}
	else if (BurnRest.Num() > 200) BurnRest.Reset();
	Fires.RemoveAll([T](const FFire& F) { return T >= F.Until + 0.5; });
}

// ---------------------------------------------------------------- tsunami

bool AArsenal::FireTide(const FShot& W)
{
	if (!bAlways && !AnyNear(CarFlat(), W.Reach, W)) return false;
	FTide R;
	R.W = W; R.At = CarAt(); R.Vel = Round->Car()->GetState().Velocity * 0.7f; R.T = -0.2f;
	R.bSeen = Seen("Tsunami") < 3;
	Tides.Add(MoveTemp(R));
	Say("TsunamiWave", CarAt());
	if (Dice.FRand() < 0.2f) After(0.6f, [this] { Say("TsunamiCheer", CarAt()); });
	return true;
}

void AArsenal::MoveTides(float Dt)
{
	static const FName Spots[4] = { "RideSpot_1", "RideSpot_2", "RideSpot_3", "RideSpot_4" };
	const double T = Now();
	for (int32 k = 0; k < Tides.Num(); ++k)
	{
		FTide& R = Tides[k];
		R.T += Dt;
		R.At += FVector(R.Vel.X, R.Vel.Y, 0) * Dt; R.Vel *= FMath::Exp(-0.5f * Dt);
		if (R.T < 0.f) { R.At = CarAt(); continue; }
		R.Front = FMath::Lerp(300.f, R.W.Reach, FMath::Min(R.T / 2.f, 1.f));
		const FVector2f C(R.At.X, R.At.Y);
		const bool bEnd = R.T >= 2.f;
		const FShot W = R.W;
		for (FSurfer* S : Near(C, R.Front + 60.f, W))
		{
			if (R.Done.Contains(S->Id)) continue;
			R.Done.Add(S->Id);
			S->WetUntil = T + 2.0;
			// Some hop on and ride along. Those already riding take the hit instead of switching waves.
			if (!S->bSurfsToCar && R.bSeen && R.Riders.Num() < 14 && Dice.FRand() < 0.6f && Crowd->Hold(*S, 2.f - R.T + 0.2f, ESurferClip::StadiumWave, true)) { R.Riders.Add(S->Id); if (R.Riders.Num() == 1) Say("TsunamiRide", S->Pos); continue; }
			const FVector Dir = (S->Pos - R.At).GetSafeNormal2D();
			FBlow Blow; Blow.Kick = Dir * Dice.FRandRange(900.f, 1500.f) + Skyward(Dice.FRandRange(600.f, 1100.f));
			Strike(*S, W.Damage, W, Blow);
			if (!Tides.IsValidIndex(k)) return;
		}
		const float Size = R.Front / 3000.f;
		FVector RiderSpots[4];
		if (!R.Riders.IsEmpty())
		{
			for (int32 SpotIdx = 0; SpotIdx < 4; ++SpotIdx)
			{
				const FVector Loc = Props.Spot("FloWave", Spots[SpotIdx]).GetLocation();
				RiderSpots[SpotIdx] = Loc.IsNearlyZero() ? FVector(200.f * SpotIdx - 300.f, 0, 420.f) : Loc;
			}
		}
		for (int32 i = 0; i < R.Riders.Num(); ++i)
		{
			FSurfer* S = Who(R.Riders[i]);
			if (!S || S->Mood != ESurferMood::Held) continue;
			const float A = ((i * 7) % 10) * 36.f;
			const FVector2f P = C + FVector2f(FMath::Cos(FMath::DegreesToRadians(A)), FMath::Sin(FMath::DegreesToRadians(A))) * R.Front;
			const FTransform Flo(FPropArt::Facing(A + 180.f), FVector(P.X, P.Y, Floor(P, R.At.Z)), FVector(Size));
			S->Pos = Flo.TransformPosition(RiderSpots[i % 4]);
			S->Yaw = A + 180.f;
			if (!bEnd) continue;
			FBlow Blow; Blow.Kick = Toward(A) * Dice.FRandRange(700.f, 1100.f) + Skyward(Dice.FRandRange(700.f, 1000.f));
			Crowd->LetGo(*S, Blow.Kick);
			Strike(*S, W.Damage, W, Blow);
			if (!Tides.IsValidIndex(k)) return;
		}
		if (R.bSeen && FMath::FRand() < Dt * 40.f) { const float A = FMath::FRand() * 2.f * PI; const FVector2f P = C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R.Front; Round->Fx()->Splash(FVector(P.X, P.Y, Floor(P, R.At.Z) + 100.f * Size), 0.8f); }
	}
	Tides.RemoveAll([](const FTide& R) { return R.T >= 2.4f; });
}

// ---------------------------------------------------------------- loud speakers

bool AArsenal::FireBeat(const FShot& W)
{
	if (!bAlways && !AnyNear(CarFlat(), W.Reach, W)) return false;
	FBeat B;
	B.W = W; B.At = CarAt(); B.bSeen = Seen("LoudSpeakers") < 3;
	Beats.Add(MoveTemp(B));
	Say("SpeakerBeat", CarAt());
	Shake(CarAt(), W.L->Level >= 5 ? 0.3f : 0.16f);
	return true;
}

void AArsenal::MoveBeats(float Dt)
{
	for (int32 k = 0; k < Beats.Num(); ++k)
	{
		FBeat& B = Beats[k];
		B.T += Dt;
		B.At = CarAt(); // the ring sits under the car
		const FShot W = B.W;
		for (FSurfer* S : Near(CarFlat(), W.Reach * FMath::Min(B.T / 0.42f, 1.f), W))
		{
			if (B.Done.Contains(S->Id)) continue;
			B.Done.Add(S->Id);
			FBlow Blow; Blow.Kick = (S->Pos - B.At).GetSafeNormal2D() * 1000. + Skyward(560);
			Touch(*S, W, (S->Flat() - CarFlat()).GetSafeNormal());
			// Hands over the ears until it's over
			if (Now() < S->StopUntil && S->StopClip == ESurferClip::Hit) S->StopClip = ESurferClip::Loud;
			if (Dice.FRand() < 0.12f) Say("SpeakerLoud", S->Pos);
			Wound(*S, W.Damage, W, Blow);
			if (!Beats.IsValidIndex(k)) return;
		}
	}
	Beats.RemoveAll([](const FBeat& B) { return B.T > 0.8f; });
}

// ---------------------------------------------------------------- disco ball

bool AArsenal::FireParty(const FShot& W)
{
	if (Party.bOn) { for (FSurfer* S : Near(CarFlat(), W.Reach, W)) Strike(*S, W.Damage, W); return true; } // the hit counts, but there is only one armadillo
	if (!AnyNear(CarFlat(), W.Reach * 0.8f, W)) return false;
	Party = FParty();
	Party.bOn = true; Party.W = W; Party.Dance = W.L->StopSeconds; Party.At = CarAt();
	Say("DiscoStart", CarAt());
	return true;
}

void AArsenal::MoveParty(float Dt)
{
	if (!Party.bOn) return;
	const float Tuck = Props.Seconds("Podium", "Dillo_Tuck"), Rise = Props.Seconds("DiscoBall", "Disco_Rise"), Fall = Props.Seconds("DiscoBall", "Disco_Fall");
	const float Was = Party.T, Begins = Tuck + Rise, Ends = Begins + Party.Dance;
	Party.T += Dt;
	const FVector C = CarAt();
	Party.At = FVector(C.X, C.Y, Floor(CarFlat(), C.Z));
	const FShot W = Party.W;
	if (Was < Begins && Party.T >= Begins)
	{
		// Everybody dance!
		static const ESurferClip Moves[3] = { ESurferClip::DancePoint, ESurferClip::DanceSwim, ESurferClip::DanceTwist };
		for (FSurfer* S : Near(CarFlat(), W.Reach, W))
		{
			Party.Guests.Add(S->Id);
			Crowd->Stop(*S, Party.Dance, false);
			if (Now() < S->StopUntil) { S->StopClip = Moves[S->Id % 3]; S->Yaw = YawAlong(C - S->Pos); }
			if (Dice.FRand() < 0.16f) Say("DiscoVoice", S->Pos);
		}
	}
	if (Party.T >= Begins && Party.T < Ends)
	{
		Hum("disco_loop", C);
		// The hit of the table, shared out over four beats of the dance
		const int32 Beat = FMath::FloorToInt((Party.T - Begins) / Party.Dance * 4.f) + 1;
		if (Beat > Party.Beats && Beat <= 4)
		{
			Party.Beats = Beat;
			const TArray<int32> Guests = Party.Guests.Array();
			for (const int32 Id : Guests) if (FSurfer* S = Who(Id))
			{
				FBlow Blow; Blow.Kick = Skyward(900) + Dice.VRand().GetSafeNormal2D() * 400.; Blow.bAlone = Beat > 1;
				Wound(*S, W.Damage * 0.25f, W, Blow);
			}
			if (!Party.bOn) return;
		}
	}
	if (Was < Ends && Party.T >= Ends) Say("DiscoEnd", C);
	if (Party.T >= Ends + Fall) Party = FParty();
}

// ---------------------------------------------------------------- harpoon chain

bool AArsenal::FireDogs(const FShot& W)
{
	TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const FVector From = PartPoint("HarpoonChain", "Kennel_DogSpot", FVector(0, 60, 45));
	int32 Out = Seen("HarpoonChain");
	for (int32 i = 0; i < W.Count && List.Num(); ++i)
	{
		// Kite surfers and tower breakers first, then whoever is furthest away.
		FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return (O.Info->bFlies || O.Info->Name == "TowerBreaker" ? 1e6f : 0.f) + FVector2f::Distance(O.Flat(), CarFlat()); });
		if (List.Num() > W.Count) List.RemoveSingleSwap(S);
		FDog D;
		D.W = W; D.Target = S->Id; D.From = D.At = From; D.T = -0.13f - 0.08f * i; D.Yaw = YawAlong(S->Pos - From); D.bSeen = Out++ < 8;
		Dogs.Add(MoveTemp(D));
	}
	Say("HarpoonFire", From);
	return true;
}

void AArsenal::MoveDogs(float Dt)
{
	const FVector Home = PartPoint("HarpoonChain", "Kennel_DogSpot", FVector(0, 60, 45));
	for (int32 k = 0; k < Dogs.Num(); ++k)
	{
		FDog& D = Dogs[k];
		D.T += Dt;
		FSurfer* S = Who(D.Target);
		if (D.Mood == 0)
		{
			// The dachshund flies, nose first.
			if (D.T < 0.f) { D.At = D.From = Home; if (S) D.Yaw = YawAlong(S->Pos - Home); continue; }
			const FVector To = (S ? S->Pos : D.At) + Skyward(70);
			const float A = FMath::Min(D.T / 0.26f, 1.f);
			const FVector Nose = Toward(D.Yaw) * 190.f;
			D.At = FMath::Lerp(D.From, To - Nose, A);
			if (S) D.Yaw = YawAlong(S->Pos - D.From);
			if (A < 1.f) continue;
			D.T = 0.f;
			if (!S) { D.Mood = 2; D.From = D.At; continue; }
			Say("HarpoonBite", S->Pos);
			const FShot W = D.W; const int32 Id = S->Id; const FVector At = S->Pos;
			D.bHeld = D.bSeen && Crowd->Hold(*S, W.L->StopSeconds * FTrucks::DragTime(*Round) + 0.1f, ESurferClip::Dragged);
			D.Mood = D.bHeld ? 1 : 2; D.Rope = FMath::Max(FVector::Dist2D(At, Home), 350.); D.From = D.At;
			const bool bHooked = D.bHeld;
			for (FSurfer* O : Near(FVector2f(At.X, At.Y), FMath::Max(W.Radius, 40.f), W))
			{
				if (O->Id == Id && bHooked) continue; // their hit comes when he lets go
				FBlow Blow; Blow.Kick = Toward(YawAlong(O->Pos - Home)) * 500. + Skyward(700);
				Strike(*O, W.Damage, W, Blow);
			}
			if (!Dogs.IsValidIndex(k)) return;
		}
		else if (D.Mood == 1)
		{
			if (!S || S->Mood != ESurferMood::Held) { D.Mood = 2; D.T = 0.f; D.From = D.At; continue; }
			// Reeled in a little and dragged behind the car, seat of the shorts first.
			D.Rope = FMath::Max(D.Rope - 900.f * Dt, 420.f + 130.f * (k % 4));
			FVector To = S->Pos - Home; To.Z = 0;
			const float Far = To.Size();
			if (Far > D.Rope) S->Pos = Home + To * (D.Rope / Far);
			S->Pos.Z = Floor(S->Flat(), Home.Z);
			S->Yaw = YawAlong(S->Pos - Home);
			D.Yaw = S->Yaw;
			D.At = S->Pos + Skyward(55) - Toward(D.Yaw) * 190.f;
			Hum("harpoon_drag_loop", S->Pos);
			if (FMath::FRand() < Dt * 22.f) Round->Fx()->Puff(S->Pos + Skyward(10), 34.f, FLinearColor(0.8f, 0.6f, 0.4f), 0.5f, 0.5f);
			if (D.T < D.W.L->StopSeconds * FTrucks::DragTime(*Round)) continue;
			const FShot W = D.W;
			FBlow Blow; Blow.Kick = Round->Car()->GetState().Velocity * 0.6 + Skyward(850) + Dice.VRand().GetSafeNormal2D() * 300.;
			D.Mood = 2; D.T = 0.f; D.From = D.At;
			Crowd->LetGo(*S, Blow.Kick * 0.6);
			Wound(*S, W.Damage, W, Blow);
			if (!Dogs.IsValidIndex(k)) return;
		}
		else
		{
			// Whistled home
			const float A = FMath::Min(D.T / 0.24f, 1.f);
			D.At = FMath::Lerp(D.From, Home, A * A);
			if (A >= 1.f) { D.Mood = 3; Say("HarpoonHome", Home); }
		}
	}
	Dogs.RemoveAll([](const FDog& D) { return D.Mood == 3; });
}

// ---------------------------------------------------------------- giant octopus

bool AArsenal::FireArms(const FShot& W)
{
	TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
	if (List.IsEmpty()) return false;
	const FVector2f C = CarFlat();
	const FVector ArmOrigin = PartPoint("GiantOctopus", "Arm_Spot", FVector(0, -8, 25));
	for (int32 i = 0; i < W.Count; ++i)
	{
		// Whoever gets too close.
		FSurfer* S = Choose(List, 400, [&C](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), C); });
		if (bTastes && List.Num() > W.Count) List.RemoveSingleSwap(S);
		if (!Arms.IsValidIndex(i)) { if (!S->bDead) for (FSurfer* O : Near(S->Flat(), W.Radius, W)) Strike(*O, W.Damage, W); continue; }
		const int32 PickId = S->Id;
		const FVector PickPos = S->Pos;
		if (!Arms[i].bHit)
		{
			SwatNow(Arms[i], ArmOrigin);
			if (!Arms.IsValidIndex(i)) return true;
		}
		const FSurfer* StillThere = Who(PickId);
		Arms[i].W = W; Arms[i].Target = PickId; Arms[i].Aim = StillThere ? StillThere->Pos : PickPos; Arms[i].T = -0.06f * i; Arms[i].bHit = false;
	}
	if (Dice.FRand() < 0.1f) Say("OctopusBored", CarAt());
	return true;
}

void AArsenal::SwatNow(FArm& SlapArm, const FVector& ArmOrigin)
{
	SlapArm.bHit = true;
	if (const FSurfer* HitTarget = Who(SlapArm.Target)) SlapArm.Aim = HitTarget->Pos;
	const FShot ArmShot = SlapArm.W;
	const FVector ArmAt = SlapArm.Aim;
	if (!ArmShot.Info) return;
	for (FSurfer* HitSurfer : Near(FVector2f(ArmAt.X, ArmAt.Y), ArmShot.Radius, ArmShot))
	{
		FBlow ArmBlow;
		if (FVector::Dist2D(HitSurfer->Pos, ArmAt) < ArmShot.Radius * 0.75f) ArmBlow.bFlat = true;
		else { ArmBlow.End = ESurferClip::Swatted; ArmBlow.Kick = (HitSurfer->Pos - ArmOrigin).GetSafeNormal2D() * 700. + Skyward(600); }
		Strike(*HitSurfer, ArmShot.Damage, ArmShot, ArmBlow);
	}
	if (Arms.IsEmpty()) return;
	Round->Fx()->Burst(ArmAt, 6, 0.8f, Dirt, FLinearColor(0.9f, 0.8f, 0.6f), 0.1f);
	Round->Fx()->Ring(ArmAt, ArmShot.Radius, FLinearColor(1.f, 0.9f, 0.7f), 0.22f);
	Shake(ArmAt, 0.16f);
}

void AArsenal::MoveArms(float Dt)
{
	if (!Load.WeaponLevel("GiantOctopus") || Late("GiantOctopus")) { Arms.Reset(); return; } // once evolved, he juggles
	const FShot Mine = MakeShot("GiantOctopus");
	Arms.SetNum(FMath::Min(Mine.Count, 8));
	const FVector From = PartPoint("GiantOctopus", "Arm_Spot", FVector(0, -8, 25));
	const float Car = Round->Car()->GetActorRotation().Yaw;
	constexpr float Pace = 1.25f;
	if (const double T = Now(); T >= ArmsLook || ArmsLook > T + 1.)
	{
		ArmsLook = T + 0.2;
		bArmsRest = FClearFight::Rests() && Near(CarFlat(), Mine.Reach + 400.f, Mine).IsEmpty();
	}
	for (int32 k = 0; k < Arms.Num(); ++k)
	{
		FArm& A = Arms[k];
		if (A.bHit && A.T > 1.2f / Pace) A.T = -1.f;
		const bool bSwat = !A.bHit || A.T >= 0.f;
		if (bSwat)
		{
			const float Was = A.T;
			A.T += Dt;
			if (const FSurfer* S = Who(A.Target); S && !A.bHit) A.Aim = S->Pos;
			const float Far = FVector::Dist2D(A.Aim, From);
			const float Want = FMath::Clamp(Far / 900.f, 0.45f, 2.f);
			A.Yaw += FMath::FindDeltaAngleDegrees(A.Yaw, YawAlong(A.Aim - From)) * FMath::Min(Dt * 16.f, 1.f);
			A.Size = FMath::FInterpTo(A.Size, Want, Dt, 14.f);
			// The swatter lands 2.4 m lower than the shoulder at size 1. Tip the arm so that it meets the ground there.
			// A long arm is no thicker than one of ArmFat, so it drops less by itself and has to tip a little further.
			A.Tip = FMath::RadiansToDegrees((240.f * FMath::Min(A.Size, ArmFat) - float(From.Z - A.Aim.Z)) / FMath::Max(900.f * A.Size, 1.f));
			constexpr float HitAt = 0.5f / Pace;
			if (Was < HitAt - 0.25f && A.T >= HitAt - 0.25f) Say("OctopusSwat", A.Aim);
			if (A.bHit || A.T < HitAt) continue;
			SwatNow(A, From);
			if (!Arms.IsValidIndex(k)) return;
		}
		else
		{
			// Waiting for the next fly
			// They wait left, right and behind, never in front of the road.
			const float Aside = FCalmView::bOn ? (k % 2 ? 1.f : -1.f) * (90.f + 25.f * (k / 2 % 4)) : (k + 0.5f) * 360.f / Arms.Num();
			const float Rest = Car + Aside + 14.f * FMath::Sin(ArtClock * 1.3f + k * 2.f);
			A.Yaw += FMath::FindDeltaAngleDegrees(A.Yaw, Rest) * FMath::Min(Dt * 5.f, 1.f);
			// They only come up when there is somebody to swat.
			A.Size = FMath::FInterpTo(A.Size, bArmsRest ? 0.24f : 0.42f, Dt, 6.f);
			A.Tip = FMath::FInterpTo(A.Tip, bArmsRest ? -8.f : 34.f, Dt, 6.f);
		}
	}
}

// ---------------------------------------------------------------- inflatable flamingo

void AArsenal::MoveBirds(float Dt)
{
	if (!Load.WeaponLevel("InflatableFlamingo") || Late("InflatableFlamingo")) { Birds.Reset(); return; } // once evolved, he sits on the car and eats
	const FShot W = MakeShot("InflatableFlamingo");
	const double T = Now();
	const FVector C = CarAt();
	const int32 Want = FMath::Clamp(W.Count, 1, 6);
	while (Birds.Num() > Want) Birds.Pop();
	while (Birds.Num() < Want) Birds.AddDefaulted();
	// Once around in a bit over two seconds at base rate; FasterFiring speeds up the orbit and hit cadence without changing base speed across levels.
	const float Pace = FMath::Clamp(160.f * FMath::Max(RateOf("InflatableFlamingo"), 0.1f), 60.f, 600.f);
	const double RestFor = FMath::Clamp(192.0 / Pace, 0.12, 1.8);
	BirdTurn = FMath::Fmod(BirdTurn + Pace * Dt, 360.f);
	const float Wide = 175.f * (1.f + Load.Power.Area);
	for (int32 i = 0; i < Birds.Num(); ++i)
	{
		FBird& B = Birds[i];
		B.Out = FMath::FInterpTo(B.Out, 1.f, Dt, 3.f);
		B.Hop = FMath::Max(B.Hop - Dt * 3.f, 0.f);
		const float A = BirdTurn + 360.f * i / Birds.Num();
		const FVector2f P = CarFlat() + FVector2f(FMath::Cos(FMath::DegreesToRadians(A)), FMath::Sin(FMath::DegreesToRadians(A))) * (W.Reach * B.Out);
		const float Ground = Floor(P, C.Z);
		// He skims the ground, and comes along when the car takes off.
		const float Low = FMath::Max(Ground, Airborne() ? float(C.Z) - 120.f : Ground) + 90.f * B.Hop;
		// In front of the car he flies so high that the road stays free below him.
		const float Before = float(Toward(A) | Round->Car()->GetActorForwardVector().GetSafeNormal2D());
		const float High = Low + (FCalmView::bOn ? 540.f * Eased((Before - 0.05f) / 0.5f) : 0.f);
		const bool bHad = !B.bNew;
		const FVector2f Prev(float(B.At.X), float(B.At.Y));
		B.At = FVector(P.X, P.Y, B.bNew ? High : FMath::FInterpTo(float(B.At.Z), High, Dt, 14.f));
		B.bNew = false;
		B.Yaw = A + 90.f;
		const FVector Go = Toward(B.Yaw);
		const FVector2f Seg = P - Prev;
		const float LenSq = bHad && Seg.SizeSquared() < FMath::Square(1500.f) ? Seg.SizeSquared() : 0.f; // further than 15 m in one step is a jump with a rescued car, not a flight
		const FNearList Hit = LenSq > 1.f ? Near((Prev + P) * 0.5f, 0.5f * FMath::Sqrt(LenSq) + Wide, W) : Near(P, Wide, W);
		for (FSurfer* S : Hit)
		{
			if (S->bDead || FMath::Abs(S->Pos.Z - Low) > 420.) continue; // up there he still reaches them
			if (LenSq > 1.f)
			{
				const float U = FMath::Clamp(FVector2f::DotProduct(S->Flat() - Prev, Seg) / LenSq, 0.f, 1.f);
				if (FVector2f::DistSquared(S->Flat(), Prev + Seg * U) > Wide * Wide) continue;
			}
			double& Rest = B.Rest.FindOrAdd(S->Id);
			if (T < Rest) continue;
			Rest = T + RestFor; // once on every way around
			const int32 Peck = ++Shots.FindOrAdd("InflatableFlamingo");
			B.Hop = 1.f;
			FBlow Blow; Blow.End = ESurferClip::Swatted;
			Blow.Kick = Go * Dice.FRandRange(700.f, 1000.f) + Toward(A) * 250.f + Skyward(Dice.FRandRange(480.f, 760.f));
			Strike(*S, W.Damage, W, Blow);
			const bool bPump = Peck % 6 == 0;
			if (!Round->Detail(bPump ? "flamingo_pump" : "flamingo_peck", B.At, bPump ? 3.f : .35f))
				Say("BallBounce", B.At, 1.f, 1.35f);
			if (!Birds.IsValidIndex(i)) return;
		}
		if (B.Rest.Num() > 200) for (auto It = B.Rest.CreateIterator(); It; ++It) if (It.Value() <= T) It.RemoveCurrent();
	}
	if (FGun* G = Guns.Find("InflatableFlamingo")) G->Fired = T;
}

// ---------------------------------------------------------------- showing it all

void AArsenal::DrawWeapons()
{
	AFxField* Fx = Round->Fx();
	const double T = Now();
	const float Blink = ArtClock;
	for (const TPair<FName, TSharedPtr<FWeaponAct>>& X : Acts) { const FWeaponShow::FScope Mine2(X.Key, ShowOf(X.Key)); X.Value->Draw(); }
	// Whose things come next, until the function ends.
	const FWeaponShow::FScope All(NAME_None, 1.f);
	const auto Whose = [this](FName Weapon) { FWeaponShow::Of = Weapon; FWeaponShow::Share = ShowOf(Weapon); };
	const bool bGrows = FCalmView::bOn && FCalmView::bGrows;
	const FViewCull* OffView = (FPhoneUnseen::OffscreenSkip() && !Props.Recording) ? &FViewCull::Current(GetWorld()) : nullptr;
	if (OffView && !OffView->bValid) OffView = nullptr;

	if (!bDrawFast || !Ripples.IsEmpty()) Whose("PersonalWave");
	for (const FRipple& R : Ripples)
	{
		if (!R.bSeen) continue;
		const float Reach = R.W.Reach, A = R.Front / Reach;
		// Low enough to look over: the crowd behind it is what the player wants to see.
		const float Size = FMath::Clamp(R.Front / 700.f, 0.3f, 1.5f) * ARoundGame::WaveSizeShown * Round->Car()->Model().WaveSize * R.W.Look, Rise = FMath::Clamp(FMath::Min(A * 5.f, (1.f + 500.f / Reach - A) * 2.6f), 0.f, 1.f);
		const auto Put = [&](float Yaw, float Part = 1.f)
		{
			FVector P = R.At + Toward(Yaw) * (R.Front - 200.f * Size * Part);
			if (OffView && !OffView->InViewOrShadow(P, 650.f * Size * Part, 320.f * Size * Part)) return;
			P.Z = Floor(FVector2f(P.X, P.Y), R.At.Z);
			if (Props.Recording) Props.Recording->Add("PersonalWave", "GhostWave", NAME_None, FTransform(FRotator(0, Yaw, 0), P, FVector(Size * Part)), Rise, 1.f);
			Fx->Wave({ P, Yaw, Size * Part, FCalmView::bOn ? Rise * 0.6f : Rise });
		};
		Put(R.Yaw);
		// A small wave is narrower than what it hits, so a lower one runs along on either side.
		if (bGrows && R.Arc <= 180.f) for (const float Side : { -0.36f, 0.36f }) Put(R.Yaw + Side * R.Arc, 0.75f);
		if (R.Arc > 180.f) Put(R.Yaw + 180.f);
		if (R.Arc >= 359.f) { Put(R.Yaw + 90.f); Put(R.Yaw - 90.f); }
	}
	if (!bDrawFast || !Sharks.IsEmpty()) Whose("SharkPack");
	for (int32 i = 0; i < Sharks.Num(); ++i)
	{
		FShark& K = Sharks[i];
		if (OffView && !OffView->InViewOrShadow(K.At, 320.f * K.Size, 260.f * K.Size)) continue;
		const bool bBite = K.T >= 0.f;
		const FVector At = K.At - Skyward(62.f * K.Size * K.Deep);
		Props.Put("Shark", FTransform(FPropArt::Facing(K.Yaw), At, FVector(K.Size)), bBite ? FName("Shark_Bite") : FName("Shark_Swim"), bBite ? K.T * 1.55f : Blink * 1.4f + i * 0.37f, &K.Memo);
		const FVector2f SharkFlat((float)K.At.X, (float)K.At.Y);
		if (FVector2f::DistSquared(SharkFlat, K.SlopeAt) > 625.f)
		{
			K.SlopeAt = SharkFlat;
			K.SlopeTilt = SlopeQuat(K.At);
		}
		Props.Put("Shark_Ripple", FTransform(K.SlopeTilt * FPropArt::Facing(K.Yaw), K.At + Skyward(3), FVector(K.Size * (1.f - 0.45f * K.Deep), K.Size * (1.f - 0.35f * K.Deep), K.Size * (1.f - 0.5f * K.Deep))), NAME_None, 0.f, &K.Water);
	}
	const FVector CarPos = CarAt();
	for (FBall& B : Balls)
	{
		if (!B.bSeen || B.T < 0.f) continue;
		Whose(B.W.Name());
		const float Gone = B.Out >= 0.f ? FMath::Clamp(1.f - B.Out / 0.5f, 0.f, 1.f) : 1.f;
		// Squashed on the ground, stretched in flight
		const float Touch2 = B.Out >= 0.f ? 0.f : FMath::Clamp(1.f - FMath::Min(B.T, 1.f - FMath::Min(B.T, 1.f)) * 7.f, 0.f, 1.f), Sq = B.Hits || B.T > 0.5f ? 0.26f * Touch2 : 0.f;
		const float Yaw = YawAlong(CarPos - B.At);
		if (!B.bSuper) { const float S = B.Radius * 2.f / 100.f * Gone * B.W.Look; Props.Put("BeachBall", FTransform(FPropArt::Facing(Yaw) * FQuat(FVector::RightVector, FMath::DegreesToRadians(30.f * FMath::Sin(B.Spin * 0.03f))), B.At, FVector(S * (1.f + Sq * 0.6f), S * (1.f + Sq * 0.6f), S * (1.f - Sq))), NAME_None, 0.f, &B.Memo); }
		else if (!B.bBonk) Props.Put("Boing", FTransform(FPropArt::Facing(Yaw), B.At, FVector(B.Radius / 200.f * Gone * B.W.Look)), B.Hits % 4 == 3 ? FName("Boing_Flip") : FName("Boing_Bounce"), B.T * Props.Seconds("Boing", "Boing_Bounce"), &B.Memo);
		else Props.Put("Bonk", FTransform(FPropArt::Facing(Yaw + B.Spin * 0.4f), B.At, FVector(B.Radius / 225.f * Gone * B.W.Look)), "Bonk_Bounce", B.T * Props.Seconds("Bonk", "Bonk_Bounce"), &B.Memo);
	}
	for (FBomb& B : Bombs)
	{
		if (!B.bSeen || B.T < 0.f) continue;
		Whose(B.W.Name());
		if (B.bMeteor)
		{
			const FVector D = (B.To - B.From).GetSafeNormal();
			Props.Put("Meteor", FTransform(FRotationMatrix::MakeFromYZ(D, FVector::UpVector).ToQuat(), B.At, FVector(1.5f * B.W.Look)), "Meteor_Fly", Blink, &B.Memo);
			FWeaponStage::Tail(*Round->Fx(), B.At, D, 1200.f * B.W.Look, 190.f * B.W.Look, Fiery, Sun);
			continue;
		}
		Props.Put("Coconut_Bomb", FTransform(FQuat(FRotator(B.T * 520.f, YawAlong(B.To - B.From) + 90.f, B.T * 200.f)), B.At, FVector(2.3f * B.W.Look)), NAME_None, 0.f, &B.Memo);
		if (OffView && !OffView->InFrustum(B.To, B.W.Radius + 120.f)) continue;
		// The target closes in while it falls.
		const float S = B.W.Radius / 124.f * (1.25f - 0.4f * B.T) * (1.f + 0.04f * FMath::Sin(Blink * 22.f));
		const FVector2f BombFlat((float)B.To.X, (float)B.To.Y);
		if (FVector2f::DistSquared(BombFlat, B.SlopeAt) > 100.f)
		{
			B.SlopeAt = BombFlat;
			B.SlopeTilt = SlopeQuat(B.To);
		}
		Props.Put("Coconut_Target", FTransform(B.SlopeTilt * FPropArt::Facing(Blink * 70.f), B.To + Skyward(12), FVector(S, S, 1.6f)), NAME_None, 0.f, nullptr, FMath::Min(B.T * 5.f, 1.f) * FMath::Min(FWeaponShow::Part(0.6f), 1.f));
	}
	if (!bDrawFast || !Ducks.IsEmpty()) Whose("RubberDuckArmy");
	for (int32 i = 0; i < Ducks.Num(); ++i)
	{
		FDuck& D = Ducks[i];
		if (D.Mood == 0) continue;
		// While they only wait they are smaller. The one that attacks is what you're meant to see.
		const float Waits = bGrows ? D.Mood == 3 ? FMath::Lerp(0.7f, 1.f, FMath::Clamp(D.T * 6.f, 0.f, 1.f)) : 0.7f : 1.f;
		Props.Put("Duck", FTransform(FPropArt::Facing(D.Yaw), D.At, FVector(D.Size * Waits * (D.Mood == 1 ? 0.4f + 0.6f * FMath::Min(D.T, 1.f) : 1.f))), "Duck_March", Blink * (D.Mood == 3 ? 3.f : 1.9f) + i * 0.21f, &D.Memo, 1.f, D.Mood == 3 && FMath::Frac(Blink * 7.f) > 0.5f ? 0.5f : 0.f);
	}
	if (!bDrawFast || !Boards.IsEmpty()) Whose("BoomerangSurfboard");
	for (FBoard& B : Boards) if (B.bSeen && B.T >= 0.f)
	{
		Props.Put("Boomerang", FTransform(FQuat(FRotator(0, 0, 12.f)), B.At, FVector(B.W.Radius / 105.f * B.W.Look)), "Boomerang_Spin", B.T * 1.5f, &B.Memo);
		if (B.W.Look < 0.95f) MarkReach(FVector2f(B.At.X, B.At.Y), B.At.Z, B.W.Radius + 50.f, Froth);
	}
	if (!bDrawFast || !Storms.IsEmpty()) Whose("TornadoDrift");
	for (FStorm& S : Storms)
	{
		if (!S.bSeen) continue;
		if (OffView && !OffView->InViewOrShadow(FVector(S.At.X, S.At.Y, CarPos.Z), FMath::Max(S.W.Radius * 1.4f, 600.f), 1100.f)) continue;
		const float Age = float(T - S.Born), Bye = float(T - S.Until), In = Props.Seconds("Tornado", "Tornado_Appear");
		const FVector At(S.At.X, S.At.Y, Floor(S.At, CarAt().Z));
		const FTransform W(FPropArt::Facing(YawAlong(CarAt() - At)), At, FVector(S.W.Radius / 300.f * S.W.Look));
		if (S.W.Look < 0.95f && Bye <= 0.f) MarkReach(S.At, At.Z, S.W.Radius, Pinky);
		if (!Props.Has("Tornado")) { FWeaponStage::Funnel(*Fx, At, S.W.Radius, 800.f, S.Spin * 7.f); continue; }
		if (Bye > 0.f) Props.Put("Tornado", W, "Tornado_Vanish", Bye, &S.Memo, FMath::Clamp((1.6f - Bye) * 4.f, 0.f, 1.f));
		else if (Age * 1.6f < In) Props.Put("Tornado", W, "Tornado_Appear", Age * 1.6f, &S.Memo);
		else Props.Put("Tornado", W, "Tornado_Loop", Age, &S.Memo);
	}
	if (!bDrawFast || !Bubbles.IsEmpty()) Whose("BubbleBlower");
	for (FBubble& B : Bubbles)
	{
		if (B.Mood == 0 && B.T < 0.f) continue;
		if (OffView && !OffView->InViewOrShadow(B.At, 320.f * B.W.Look, 450.f)) continue;
		const float Grow = B.Mood == 0 ? 0.35f + 0.65f * Eased(B.T / 0.45f) : 1.f;
		Props.Put("Bubble", FTransform(FPropArt::Facing(B.Yaw), B.At, FVector(1.05f * Grow * B.W.Look)), B.Mood == 2 ? FName("Bubble_Pop") : FName("Bubble_Float"), B.Mood == 2 ? B.T * 1.4f : Blink + B.Yaw, &B.Memo);
		// Somebody floats in this one.
		if (B.Mood == 1) FWeaponStage::Ray(*Round->Fx(), FVector(B.At.X, B.At.Y, Floor(FVector2f(B.At.X, B.At.Y), B.At.Z)), B.At, 170.f, B.Yaw > 0.f ? Pinky : Froth, 0.4f);
	}
	if (!bDrawFast || Blaze > 0.05f || !Fires.IsEmpty())
	{
		Whose("FireTrail");
		// While boosting, the rear wheels burn. The trail itself lies behind the camera, so this is what the driver sees of it.
		if (Blaze > 0.05f)
		{
			// Right behind each rear wheel you see: one for the motorcycle, and farther out for a giant car.
			const ABuggyPawn* Mine = Round->Car();
			const FVector Behind = -Mine->GetActorForwardVector();
			const float Size = Mine->GetSize(), Look = LookOf("FireTrail");
			const FName Flame = Load.WeaponLevel("FireTrail") >= 4 ? FName("Flame_Blue") : FName("Flame_Orange");
			for (int32 i = 0; i < 4; ++i)
			{
				if (Mine->Model().bBike && i % 2) continue;
				const FVector P = Mine->WheelFoot(2 + i % 2) + Behind * ((i < 2 ? 25. : 115.) * Size);
				Props.Put(Flame, FTransform(FPropArt::Facing(float(Mine->GetActorRotation().Yaw) + 180.f), P, FVector((i < 2 ? 0.8f : 0.6f) * Size, (i < 2 ? 0.8f : 0.6f) * Size, (i < 2 ? 1.f : 0.7f) * Size * Blaze) * Look), "Flame_Dance", Blink * 1.6f + i * 0.37f);
			}
		}
		if (FireHead.Length > 0.f) PutTrail(FireHead, 1.f);
		// Burning ground: the closest tiles count, far ones are left out first.
		if (!Fires.IsEmpty())
		{
			constexpr int32 Most = 110;
			TArray<TPair<float, int32>, TInlineAllocator<128>> Order;
			const FVector C = CarPos;
			for (int32 i = 0; i < Fires.Num(); ++i)
			{
				if (OffView && !OffView->InFrustum(Fires[i].At, Fires[i].Radius + 250.f)) continue;
				Order.Add({ (float)FVector::DistSquared(Fires[i].At, C), i });
			}
			if (Order.Num() > Most) Order.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
			for (int32 n = 0; n < FMath::Min(Order.Num(), Most); ++n)
			{
				const FFire& F = Fires[Order[n].Value];
				const float Age = float(T - F.Born), Bye = float(T - F.Until), Fade = TrailShows(F, T);
				const FName Flame = F.bBlue ? FName("Flame_Blue") : FName("Flame_Orange");
				PutTrail(F, Fade);
				// At first a flame here and there, later a whole burning road.
				if (F.Seed % 2 || (bGrows && F.W.L->Level < 3 && !F.W.bEvolved && F.Seed % 4)) continue;
				const float Off = ((F.Seed % 100) / 50.f - 1.f) * F.Radius * 0.6f;
				const FVector P = F.At + F.Turn.GetAxisX() * Off;
				const float Size = (0.85f + (F.Seed % 7) * 0.09f) * FMath::Sqrt(F.Radius / 200.f) * F.W.Look;
				const FTransform At(FPropArt::Facing(YawAlong(C - P)), P, FVector(Size));
				if (Bye > 0.f) Props.Put(Flame, At, "Flame_Out", Bye);
				else if (Age < 0.4f) Props.Put(Flame, At, "Flame_Ignite", Age);
				else Props.Put(Flame, At, "Flame_Dance", Age + F.Seed);
			}
		}
	}
	Whose(NAME_None);
	for (FFlat& F : Pancakes)
	{
		const FTransform At(FPropArt::Facing(F.Yaw), F.At + Skyward(3));
		const float Peel = Props.Seconds("Squashed", "Squashed_Peel");
		if (F.bGone && F.T > F.Life) Props.Put("Squashed", FTransform(At.GetRotation(), F.At + Skyward((F.T - F.Life) * 500.f)), "Squashed_Flutter", F.T, &F.Memo, FMath::Clamp((F.Life + 0.5f - F.T) * 4.f, 0.f, 1.f));
		else if (F.T < 0.45f || F.bGone) Props.Put("Squashed", At, "Squashed_Splat", F.T * 1.5f, &F.Memo);
		else Props.Put("Squashed", At, "Squashed_Peel", (F.T - 0.45f) / FMath::Max(F.Life - 0.45f, 0.1f) * Peel, &F.Memo);
	}
	if (!bDrawFast || !Tides.IsEmpty()) Whose("Tsunami");
	for (FTide& R : Tides)
	{
		if (!R.bSeen || R.T < 0.f) continue;
		if (OffView && !OffView->InViewOrShadow(R.At, R.Front + 900.f, 700.f)) continue;
		const float Size = R.Front / 3000.f, Sink = FMath::Clamp((R.T - 2.f) / 0.4f, 0.f, 1.f);
		static FVector2f RingDir[20];
		static bool bRingInit = false;
		if (!bRingInit)
		{
			bRingInit = true;
			for (int32 k = 0; k < 20; ++k) { const float Rad = FMath::DegreesToRadians(k * 18.f); RingDir[k] = FVector2f(FMath::Cos(Rad), FMath::Sin(Rad)); }
		}
		const FVector2f Center2D(R.At.X, R.At.Y);
		const auto GroundDir = [&](const FVector2f& Dir) { const FVector2f P = Center2D + Dir * R.Front; return FVector(P.X, P.Y, Floor(P, R.At.Z)); };
		if (OffView)
		{
			const float SegRad = FMath::Max(R.Front * 0.36f, 450.f) + 350.f * Size;
			const float SegH = 600.f * Size;
			for (int32 i = 0; i < 10; ++i)
			{
				const FVector2f Mid2D = Center2D + RingDir[i * 2] * R.Front;
				if (!OffView->InViewOrShadow(FVector(Mid2D.X, Mid2D.Y, R.At.Z), SegRad, SegH)) continue;
				const float A = i * 36.f;
				const FVector P = GroundDir(RingDir[i * 2]);
				const FVector L = GroundDir(RingDir[((i + 9) % 10) * 2 + 1]);
				const FVector N = GroundDir(RingDir[i * 2 + 1]);
				const FQuat Lean(FVector(RingDir[i * 2].X, RingDir[i * 2].Y, 0.f), -FMath::Atan2(float(N.Z - L.Z), float(FVector::Dist2D(N, L))));
				Props.Put("FloWave", FTransform(Lean * FPropArt::Facing(A + 180.f), P - Skyward(500.f * Size * Sink), FVector(Size, Size * FMath::Max(R.W.Look, 0.6f), Size * R.W.Look)), "Flo_StadiumWave", R.T + i * 0.08f, &R.Memo[i]);
			}
			continue;
		}
		FVector Edges[10];
		for (int32 i = 0; i < 10; ++i) Edges[i] = GroundDir(RingDir[i * 2 + 1]); // shared boundaries at 18, 54, ..., 342 deg
		for (int32 i = 0; i < 10; ++i)
		{
			// Ten whales, a tenth of the ring each. On a hill every one leans so that its ends meet its neighbours.
			const float A = i * 36.f;
			const FVector P = GroundDir(RingDir[i * 2]), L = Edges[(i + 9) % 10], N = Edges[i];
			const FQuat Lean(FVector(RingDir[i * 2].X, RingDir[i * 2].Y, 0.f), -FMath::Atan2(float(N.Z - L.Z), float(FVector::Dist2D(N, L))));
			Props.Put("FloWave", FTransform(Lean * FPropArt::Facing(A + 180.f), P - Skyward(500.f * Size * Sink), FVector(Size, Size * FMath::Max(R.W.Look, 0.6f), Size * R.W.Look)), "Flo_StadiumWave", R.T + i * 0.08f, &R.Memo[i]);
		}
	}
	if (!bDrawFast || !Beats.IsEmpty()) Whose("LoudSpeakers");
	// As wide as the beat goes. At first it's a low, faint ring on the ground.
	for (FBeat& B : Beats) if (B.bSeen) Props.Put("BeatRing", FTransform(FQuat::Identity, FVector(B.At.X, B.At.Y, Floor(CarFlat(), B.At.Z) + 8.f), FVector(1.f, 1.f, FMath::Min(FWeaponShow::Part(0.2f), 1.f)) * (B.W.Reach / 800.f)), "BeatRing_Pulse", B.T * 1.25f, &B.Memo, FMath::Min(FWeaponShow::Part(0.35f), 1.f));
	if (!bDrawFast || Party.bOn) Whose("DiscoBall");
	if (Party.bOn)
	{
		const float Tuck = Props.Seconds("Podium", "Dillo_Tuck"), Rise = Props.Seconds("DiscoBall", "Disco_Rise"), Begins = Tuck + Rise, Ends = Begins + Party.Dance;
		const float Lit = Party.W.Reach / 1000.f;
		FTransform At(FQuat::Identity, Party.At, FVector(Lit)), Lamps = At;
		const bool bApart = Props.Has("Disco_Lights"); // since the lights are a piece of their own
		if (FCalmView::bOn && bApart)
		{
			// The armadillo stays small and above the driver's eyes. Only his lights are as wide as the party.
			const float Size = FMath::Min(bGrows ? 0.2f + 0.48f * Party.W.Look : 0.36f + 0.32f * Party.W.Look, Lit), Above = 640.f * Round->Car()->GetSize() - 350.f * Size;
			At = FTransform(FQuat::Identity, Party.At + Skyward(Above), FVector(Size));
			Lamps.SetScale3D(FVector(Lit, Lit, (Above + 520.f * Size) / 520.f));
		}
		if (Party.T > Tuck)
		{
			const FName Clip = Party.T < Begins ? "Disco_Rise" : Party.T < Ends ? "Disco_Party" : "Disco_Fall";
			const float Time = Party.T < Begins ? Party.T - Tuck : Party.T < Ends ? (Party.T - Begins) * 1.33f : Party.T - Ends;
			Props.Put("DiscoBall", At, Clip, Time, &Party.Memo);
			if (bApart) Props.Put("Disco_Lights", Lamps, Clip, Time, nullptr, 0.65f * FMath::Min(FWeaponShow::Part(0.15f), 1.f));
		}
		if (Party.T >= Begins && Party.T < Ends)
		{
			// Small coloured spots of light circling on the ground, so the road stays clearly visible.
			static const FLinearColor SpotColors[4] = { FLinearColor(1.f, 0.12f, 0.55f), FLinearColor(0.1f, 0.82f, 1.f), FLinearColor(1.f, 0.82f, 0.12f), FLinearColor(0.35f, 1.f, 0.25f) };
			const float Spin = (Party.T - Begins) * 1.15f, SpotR = FMath::Clamp(Party.W.Reach * 0.085f, 95.f, 145.f);
			const float FadeIn = FMath::Clamp((Party.T - Begins) * 4.f, 0.f, 1.f) * FMath::Clamp((Ends - Party.T) * 4.f, 0.f, 1.f);
			const int32 Spots = bGrows ? FMath::Clamp(1 + Party.W.L->Level, 2, 6) : 6;
			for (int32 k = 0; k < Spots; ++k)
			{
				const float Ang = Spin * (k % 2 ? 1.f : -0.8f) + k * UE_TWO_PI / Spots;
				const float Out = Party.W.Reach * (k % 2 ? 0.72f : 0.44f);
				const FVector2f Flat(Party.At.X + FMath::Cos(Ang) * Out, Party.At.Y + FMath::Sin(Ang) * Out);
				Fx->Disc(FVector(Flat.X, Flat.Y, Floor(Flat, Party.At.Z)), SpotR, SpotColors[(k + Party.Beats) % 4], 0.36f * FadeIn);
			}
		}
	}
	if (!bDrawFast || !Dogs.IsEmpty()) Whose("HarpoonChain");
	const FVector Kennel = Dogs.Num() ? PartPoint("HarpoonChain", "Kennel_DogSpot", FVector(0, 60, 45)) : FVector::ZeroVector;
	for (FDog& D : Dogs)
	{
		if (!D.bSeen || (D.Mood == 0 && D.T < 0.f)) continue;
		const FVector Way2 = D.At - Kennel;
		const float Long = Way2.Size();
		if (OffView && !OffView->InViewOrShadow(Kennel + Way2 * 0.5, Long * 0.5f + 260.f, 260.f)) continue;
		Props.Put("HarpoonDog", FTransform(FPropArt::Facing(D.Yaw), D.At, FVector(D.W.Look)), D.Mood == 1 ? D.T < 0.35f ? FName("Dog_Bite") : FName("Dog_Hold") : FName("Dog_Fly"), D.Mood == 1 && D.T >= 0.35f ? D.T : D.T * 1.2f, &D.Memo);
		// One piece of chain per metre, stretched a little to fit
		const int32 N = FMath::Clamp(FMath::RoundToInt(Long / 100.f), 1, 34);
		const FQuat Turn = FRotationMatrix::MakeFromYZ(Way2.GetSafeNormal(), FVector::UpVector).ToQuat();
		for (int32 i = 0; i < N; ++i) Props.Put("Chain_Meter", FTransform(Turn, Kennel + Way2 * (float(i + 1) / N), FVector(D.W.Look, Long / N / 100.f, D.W.Look)));
	}
	if (!bDrawFast || !Birds.IsEmpty())
	{
		Whose("InflatableFlamingo");
		const float RopeThick = 0.3f * FMath::Min(FWeaponShow::Part(0.5f), 1.f);
		for (FBird& B : Birds)
		{
			const float Size = 2.6f * LookOf("InflatableFlamingo") * (1.f + 0.5f * Load.Power.Area) * (0.3f + 0.7f * B.Out);
			const FVector Roof = CarAt() + Skyward(120.f * Round->Car()->GetSize()), Rope = B.At + Skyward(75.f * Size) - Roof;
			const float Long = Rope.Size();
			if (OffView && !OffView->InViewOrShadow(Roof + Rope * 0.5, Long * 0.5f + 260.f * Size, 260.f * Size)) continue;
			// He leans outwards, like anybody on a rope.
			const FQuat Lean(Toward(B.Yaw), FMath::DegreesToRadians(-14.f - 10.f * B.Hop));
			// He hits people on the ground even while he flies above them.
			MarkReach(FVector2f(B.At.X, B.At.Y), CarAt().Z + 200.f, 175.f * (1.f + Load.Power.Area), Pinky);
			Props.Put("Flamingo", FTransform(Lean * FPropArt::Facing(B.Yaw), B.At, FVector(Size)), "Flamingo_Idle", Blink * 1.6f + B.Yaw * 0.001f, &B.Memo);
			const int32 N = FMath::Clamp(FMath::RoundToInt(Long / 100.f), 1, 30);
			const FQuat Turn = FRotationMatrix::MakeFromYZ(Rope.GetSafeNormal(), FVector::UpVector).ToQuat();
			for (int32 i = 0; i < N; ++i) Props.Put("Chain_Meter", FTransform(Turn, Roof + Rope * (float(i + 1) / N), FVector(RopeThick, Long / N / 100.f, RopeThick)));
		}
	}
	if (!bDrawFast || !Arms.IsEmpty())
	{
		Whose("GiantOctopus");
		// As long as the way to whoever it hits. Only how thick it is grows with the level, and with its length up to 9 m: at 18 m and twice as thick it lay across the picture like a pink road.
		const float Slim = !FCalmView::bOn ? 1.f : bGrows ? FMath::Clamp(LookOf("GiantOctopus") * 0.75f + 0.25f, 0.3f, 1.2f) : 0.65f;
		const FVector Shoulder = Arms.Num() ? PartPoint("GiantOctopus", "Arm_Spot", FVector(0, -8, 25)) : FVector::ZeroVector;
		for (int32 i = 0; i < Arms.Num(); ++i)
		{
			FArm& A = Arms[i];
			const bool bSwat = A.T >= 0.f;
			const FQuat Turn = FQuat(FRotator(A.Tip, A.Yaw, 0)) * FPropArt::Facing(0.f);
			const float Fat = FMath::Min(A.Size, ArmFat) * Slim;
			Props.Put("OctoArm", FTransform(Turn, Shoulder, FVector(Fat, A.Size, Fat)), bSwat ? FName("Arm_Swat") : FName("Arm_Hover"), bSwat ? A.T * 1.25f : Blink + i * 0.6f, &A.Memo);
		}
	}
	for (FDecor& D : Decor) { Whose(D.Of); Props.Put(D.Piece, D.At, D.Clip, D.T * D.Rate, &D.Memo, FMath::Clamp((D.Life - D.T) / FMath::Max(D.Fade, 0.01f), 0.f, 1.f)); }
}
