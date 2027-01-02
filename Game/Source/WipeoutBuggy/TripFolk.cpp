// The sandcastle builder, the balloon seller, the lullaby singer and the get-along twins on a trip. On the maps they are trouble for towers. Here each of them asks the driver for something.
#include "TripFolk.h"
#include "TripBook.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripFoes.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TunePanel.h"

namespace
{
	const FLinearColor Sand(.85f, .63f, .35f), Dream(.55f, .45f, 1.f), Cherry(1.f, .25f, .45f), Lemon(1.f, .82f, .15f), Mint(.35f, 1.f, .6f);
	constexpr float Digs = 2.4f, FliesFor = 2.3f, Shelter = 1250.f, CastleWide = 330.f;
	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	bool IsDown(const ABuggyPawn& Car) { return Car.GetState().GroundedWheels > 0 || Car.GetState().AirTime < .15f; }
	bool Has(const TCHAR* Feature) { return TripSettings::bChallenges && FTripBook::Get().IsOpen("Feature", Feature); }
	void Face(FSurfer& S, const FVector2f& To) { if (!To.IsNearlyZero()) S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)); }
}

bool FTripFolk::Move(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	switch (M.Job)
	{
	case ETripJob::Build: Build(Trip, Foes, S, M, Dt); return true;
	case ETripJob::Float: Float(Trip, Foes, S, M, Dt); return true;
	case ETripJob::Fly: return Fly(Trip, Foes, S, M, Dt);
	case ETripJob::Sing: Sing(Trip, Foes, S, M, Dt); return true;
	case ETripJob::Pair: Pair(Trip, Foes, S, M, Dt); return true;
	default: return false;
	}
}

void FTripFolk::Step(ARoadTrip& Trip, FTripFoes& Foes, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const double Clock = C.Clock();
	ABuggyPawn& Car = *Trip.Car();
	const FVector2f Here = Flat(Car.GetActorLocation());
	// One song or three, the car only gets so tired.
	Lull = FMath::FInterpConstantTo(Lull, bSung ? 1.f : 0.f, Dt, bSung ? .8f : 1.6f);
	bSung = false;
	if (Lull > .05f && Song > 0.f) Car.Bump(FMath::Pow(1.f - FMath::Min(Song * Lull * (Has(TEXT("EarPlugs")) ? .5f : 1.f), .9f), Dt), 10.f);

	C.Special.TripCastles.Reset();
	for (int32 i = Castles.Num() - 1; i >= 0; --i)
	{
		FCastle& K = Castles[i];
		const FSurfer* Who = C.Find(K.Builder);
		const FVector G(K.At.X, K.At.Y, Trip.FloorAt(K.At));
		// Nobody finishes the heap of somebody who is gone, and one that the car has left far behind is washed away.
		if ((K.Built < 1.f && !Who) || FVector2f::Distance(K.At, Here) > 9000.f) { Castles.RemoveAt(i); continue; }
		if (K.Built >= 1.f)
		{
			if ((K.Left -= Dt) <= 0.f) { C.Special.BreakCastle(G, K.Yaw, K.Yaw, false); Castles.RemoveAt(i); continue; }
			const float High = Car.GetActorLocation().Z - G.Z;
			if (Trip.GapToCar(G) < CastleWide * .8f && High < 480.f) { Break(Trip, Foes, i, Car.GetState().bBoosting); continue; }
			// Weapons hardly reach whoever stands around it.
			for (FSurfer* O : C.Gather(K.At, Shelter)) if (!O->Info->bBoss) C.Wear(*O, .35f, .3f);
			Fx.Disc(G + FVector(0, 0, 12), Shelter, Sand, .16f);
			if (K.Guests > 0 && (K.Next -= Dt) <= 0.f && C.Alive() < TripSettings::Limit)
			{
				K.Next = .9f; --K.Guests;
				const FVector2f Door = K.At + FVector2f(FMath::Cos(K.Guests * UE_PI * .5f), FMath::Sin(K.Guests * UE_PI * .5f)) * 260.f;
				ARoadTrip* T = &Trip;
				const FName Guest = Trip.Heat() > 7.f && K.Guests % 2 ? "SurferNoodles" : "Surfer";
				Foes.Later.Add([T, Door, Guest] { T->Send(Guest, Door); });
				Trip.Noise("BuilderGuest", G);
			}
		}
		else if (K.Built > 0.f && Trip.GapToCar(G) < CastleWide * .7f) { C.Special.BreakCastle(G, K.Yaw, K.Yaw, true); Castles.RemoveAt(i); ++Did.FindOrAdd("HeapRun"); continue; }
		C.Special.TripCastles.Add({ G, K.Yaw, K.Built, K.Opened });
	}
	C.Special.TwinsOnTrip();
	// The second twin comes out of nowhere, so nobody has told him what to do.
	if (Foes.Working.FindRef("Twins")) for (const FSurfer& S : C.Surfers) if (!S.bDead && S.Info->Name == "Twins" && !Foes.Minds.Contains(S.Id)) Foes.Give(S, ETripJob::Pair).Next = 2.f;
}

// ---------------------------------------------------------------- a castle in the way

void FTripFolk::Build(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	const FVector2f Here = Foes.Soon(Trip, 0.f), To = Here - S.Flat(), Motion = Flat(Trip.Car()->GetState().Velocity);
	const float Far = To.Size() * .01f, Slow = S.WalkShare(C.Clock()) * TripSettings::Speed;
	if (M.State == 0)
	{
		// He wants to be on the car's way, well ahead of it.
		const FVector2f Ahead = Motion.SizeSquared() > 300.f * 300.f ? Motion.GetSafeNormal() : -To.GetSafeNormal();
		const FVector2f Goal = Here + Ahead * 5200.f + FVector2f(-Ahead.Y, Ahead.X) * ((S.Look - .5f) * 900.f), Go = Goal - S.Flat();
		const bool bThere = Go.Size() < 700.f || (M.Time > 5.f && Far > 24.f && FVector2f::DotProduct(-To, Ahead) > 0.f);
		FVector Spot(S.Pos.X, S.Pos.Y, S.Pos.Z);
		if (bThere && M.Time > M.Next && Castles.Num() < 4 && !Trip.Ground->PushOut(Spot, 420.f))
		{
			M.State = 1; M.Time = 0.f;
			FCastle& K = Castles.AddDefaulted_GetRef();
			K.Builder = S.Id; K.At = S.Flat() + Ahead * 330.f; K.Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Ahead.Y, -Ahead.X));
			C.Special.Act(S, "Build_Dig");
			return;
		}
		Foes.Walk(Trip, S, Go.GetSafeNormal(), FMath::Min(Go.Size() * 1.5f, FMath::Max(1500.f, float(Motion.Size()) * 1.05f) * Slow), Dt);
		return;
	}
	FCastle* K = Castles.FindByPredicate([&S](const FCastle& X) { return X.Builder == S.Id; });
	if (!K) { if (M.State != 3) { M.State = 3; M.Time = 0.f; C.Special.Act(S, "Build_Cry"); S.StopUntil = C.Clock() + 1.4; } else { M.State = 0; M.Time = 0.f; M.Next = 7.f; C.Special.Act(S, NAME_None); } return; }
	Foes.Walk(Trip, S, FVector2f::ZeroVector, 0.f, Dt);
	Face(S, K->At - S.Flat());
	if (M.State == 1)
	{
		K->Built = FMath::Clamp(M.Time / (Digs * TripSettings::Warning), .02f, 1.f);
		C.Play(S, ESurferClip::Attack);
		if (FMath::Frac(M.Time * 4.f) < Dt * 4.f) Trip.Fx()->Puff(FVector(K->At.X, K->At.Y, Trip.FloorAt(K->At) + 80.f), 130.f, Sand, .5f);
		if (K->Built < 1.f) return;
		K->Left = CastleStands; K->Guests = FMath::Min(6 + int32(Trip.Heat()), 16); K->Opened = C.Clock(); K->Next = 1.2f;
		M.State = 2; C.Special.Act(S, "Build_Proud"); ++Did.FindOrAdd("Castle");
		Trip.Noise("BuilderOpens", S.Pos);
		return;
	}
	C.Play(S, ESurferClip::Cheer);
}

void FTripFolk::Break(ARoadTrip& Trip, FTripFoes& Foes, int32 Index, bool bBoost)
{
	ACrowd& C = *Trip.Crowd();
	ABuggyPawn& Car = *Trip.Car();
	const FCastle K = Castles[Index];
	Castles.RemoveAt(Index);
	const FVector V = Car.GetState().Velocity;
	const FVector2f Way = Flat(V).GetSafeNormal();
	C.Special.BreakCastle(FVector(K.At.X, K.At.Y, Trip.FloorAt(K.At)), K.Yaw, float(V.Rotation().Yaw), true);
	Car.Shake(.5f);
	if (!bBoost)
	{
		++Did.FindOrAdd("CastleHit");
		if (IsDown(Car)) { Car.Bump(.35f, 3.f); Foes.Hit(Trip, 7.f, "Builder", K.At); }
		return;
	}
	// The whole hotel goes flying, with everybody who hid behind it.
	++Did.FindOrAdd("CastleBoost"); Trip.Meta.Count("CastlesKnocked", 1.f);
	if (Has(TEXT("RoomService"))) Trip.HealCar(Trip.CarMax() * .1f);
	for (FSurfer* O : C.Gather(K.At, Shelter)) if (!O->Info->bBoss)
	{
		const FVector2f Out = (O->Flat() - K.At).GetSafeNormal() * 500.f + Way * 900.f;
		O->Worn = 1.f; O->WornUntil = 0.;
		O->Kick = FVector(Out.X, Out.Y, 750.);
		C.Hurt(*O, 70.f * Trip.ToughNow() + O->MaxHealth * .5f, { INDEX_NONE, "Ram" });
		O->Kick = FVector::ZeroVector;
	}
	Trip.TakeStars(8, 0);
	Trip.Say(TEXT("Checked out!   /   +8 XP"));
}

// ---------------------------------------------------------------- balloons

void FTripFolk::Float(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	const FVector2f Here = Foes.Soon(Trip, 0.f), To = Here - S.Flat(), Motion = Flat(Trip.Car()->GetState().Velocity);
	const FVector2f Ahead = Motion.SizeSquared() > 300.f * 300.f ? Motion.GetSafeNormal() : -To.GetSafeNormal(), Goal = Here + Motion * .5f + Ahead * 1900.f + FVector2f(-Ahead.Y, Ahead.X) * ((S.Look - .5f) * 2200.f), Go = Goal - S.Flat();
	S.Lift = FMath::FInterpTo(S.Lift, C.Special.FliesAt(S, 400.f), Dt, 2.f);
	Foes.Walk(Trip, S, Go.GetSafeNormal(), FMath::Min(Go.Size() * 1.2f, FMath::Max(900.f, float(Motion.Size()) * 1.02f) * S.WalkShare(C.Clock()) * TripSettings::Speed), Dt, true);
	Face(S, To);
	if (To.Size() > 4500.f || (M.Next -= Dt) > 0.f) return;
	M.Next = 3.6f;
	const int32 Most = FMath::RoundToInt(FMath::Min(3.f + Trip.Heat() / 3.f, 7.f) * Lifts);
	TArray<int32> Who;
	for (const FSurfer* O : C.Gather(S.Flat(), 2000.f))
	{
		if (Who.Num() >= Most) break;
		if (O->Id != S.Id && !O->bDead && !O->Info->bBoss && !O->Info->bFlies && !O->bChestCarrier && !O->bSwinging && O->Mood == ESurferMood::Chase && !Foes.Minds.Contains(O->Id)) Who.Add(O->Id);
	}
	if (Who.IsEmpty()) { M.Next = .5f; return; }
	++Did.FindOrAdd("Lifted");
	Trip.Noise("BalloonFalls", S.Pos, .6f);
	// Everybody gets a place of his own around where the car will be. One of them hits it if it drives straight on.
	TArray<FVector2f> Aims;
	const float Turn = Trip.Dice.FRand() * UE_TWO_PI;
	for (int32 i = 0; i < Who.Num(); ++i)
	{
		const float A = Turn + i * UE_TWO_PI / FMath::Max(Who.Num() - 1, 1);
		Aims.Add(Foes.Soon(Trip, FliesFor * TripSettings::Warning * .95f) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (i ? 800.f : 0.f));
	}
	FTripFoes* F = &Foes; ARoadTrip* T = &Trip;
	Foes.Later.Add([F, T, Who, Aims, Seller = S.Id]
	{
		for (int32 i = 0; i < Who.Num(); ++i) if (FSurfer* O = T->Crowd()->Find(Who[i]); O && !O->bDead)
		{
			FTripMind& N = F->Give(*O, ETripJob::Fly);
			N.State = 1; N.Group = Seller; N.Aim = Aims[i]; N.Last = O->Pos;
			F->Mark(*T, FTripDanger::EKind::Circle, Aims[i], 230.f, FliesFor, 4.f, "BalloonSeller", O->Id);
		}
	});
}

bool FTripFolk::Fly(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const FSurfer* Seller = C.Find(M.Group);
	const float Part = FMath::Clamp(M.Time / (FliesFor * TripSettings::Warning), 0.f, 1.f);
	if (!Seller || Seller->bDead)
	{
		// No seller, no balloons. It's a long way down.
		const int32 Id = S.Id;
		Foes.Dangers.RemoveAll([Id](const FTripDanger& D) { return D.Owner == Id; });
		Fx.Burst(S.Pos + FVector(0, 0, 330), 8, .7f, Cherry, Lemon, .3f);
		Trip.Noise("BalloonPop", S.Pos);
		M.Job = ETripJob::None; M.State = 0; S.Lift = 0.f; ++Did.FindOrAdd("Dropped");
		C.Hurt(S, S.MaxHealth * .6f, { INDEX_NONE, "Ram" });
		if (!S.bDead) C.KnockDown(S, FVector(0., 0., 120.));
		return true;
	}
	const FVector2f P = FMath::Lerp(Flat(M.Last), M.Aim, FMath::SmoothStep(0.f, 1.f, Part));
	S.Lift = 620.f * FMath::Min(Part * 3.5f, 1.f) * FMath::Min((1.f - Part) * 5.f, 1.f);
	S.Pos = FVector(P.X, P.Y, Trip.FloorAt(P) + S.Lift);
	S.Vel = FVector::ZeroVector;
	Face(S, M.Aim - Flat(M.Last));
	C.Play(S, ESurferClip::Cheer);
	const FVector Hand = S.Pos + FVector(0, 0, 190. * S.Size), Top = Hand + FVector(0, 0, 170);
	const FLinearColor& Color = S.Id % 3 == 0 ? Cherry : S.Id % 3 == 1 ? Lemon : Mint;
	Fx.Beam(Hand, Top, 5.f, FLinearColor::White, .3f);
	Fx.Beam(Top, Top + FVector(0, 0, 95), 105.f, Color, .25f);
	if (Part < 1.f) return true;
	S.Lift = 0.f; M.Job = ETripJob::None; M.State = 0;
	S.StopUntil = C.Clock() + .7; S.StopClip = ESurferClip::GetUp;
	return true;
}

// ---------------------------------------------------------------- a song

void FTripFolk::Sing(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	ABuggyPawn& Car = *Trip.Car();
	const FVector2f Here = Foes.Soon(Trip, 0.f), To = Here - S.Flat(), Motion = Flat(Car.GetState().Velocity);
	const float Far = To.Size() * .01f;
	if (Foes.Touches(Trip, S, .7f) && Motion.Size() > 350.f)
	{
		// Nothing wakes a car like a bump.
		++Did.FindOrAdd("SingerRammed");
		if (M.State == 1) { Trip.Meta.Count("SongsStopped", 1.f); Trip.Say(TEXT("Wide awake!   /   +6 XP and some boost")); Trip.TakeStars(6, 0); Car.AddBoost(.4f); Lull = 0.f; Trip.Noise("LullabyBroken", S.Pos); }
		S.Worn = 1.f; S.WornUntil = 0.;
		S.Kick = FVector(Motion.X * .8, Motion.Y * .8, 750.);
		C.Hurt(S, S.MaxHealth * 4.f, { INDEX_NONE, "Ram" });
		return;
	}
	if (M.State == 0)
	{
		const FVector2f Ahead = Motion.SizeSquared() > 300.f * 300.f ? Motion.GetSafeNormal() : -To.GetSafeNormal(), Go = Here + Ahead * 2600.f + FVector2f(-Ahead.Y, Ahead.X) * (S.Look > .5f ? 700.f : -700.f) - S.Flat();
		if (M.Time > M.Next && Far < 29.f && Far > 9.f) { M.State = 1; M.Time = 0.f; M.Carried = 0.f; C.Special.Act(S, "Sing_Song"); Trip.Noise("LullabySong", S.Pos); ++Did.FindOrAdd("Song"); return; }
		Foes.Walk(Trip, S, Go.GetSafeNormal(), FMath::Min(Go.Size() * 1.3f, FMath::Max(1100.f, float(Motion.Size()) * 1.1f) * S.WalkShare(C.Clock()) * TripSettings::Speed), Dt);
		return;
	}
	Foes.Walk(Trip, S, FVector2f::ZeroVector, 0.f, Dt);
	Face(S, To);
	C.Play(S, ESurferClip::Cheer);
	// Shots fall asleep on the way to him, so it takes the car.
	C.Wear(S, .25f, .3f);
	M.Carried = Far > 34.f ? M.Carried + Dt : 0.f;
	if (M.Carried > .8f || M.Time > 14.f) { M.State = 0; M.Time = 0.f; M.Next = 4.f; C.Special.Act(S, NAME_None); return; }
	if (Far > 34.f) return;
	bSung = true;
	// Notes on their way to the car, and a light over him so he can be found.
	AFxField& Fx = *Trip.Fx();
	const FVector Mouth = S.Pos + FVector(0, 0, 170. * S.Size), Ear = Car.GetActorLocation() + FVector(0, 0, 120);
	for (int32 i = 0; i < 5; ++i)
	{
		const float T = FMath::Frac(M.Time * .45f + i * .2f);
		const FVector P = FMath::Lerp(Mouth, Ear, T) + FVector(0, 0, 110. * FMath::Sin(T * 9.f + i));
		Fx.Beam(P - FVector(0, 0, 16), P + FVector(0, 0, 16), 34.f, Dream, .9f); Fx.Beam(P + FVector(0, 0, 10), P + FVector(0, 0, 85), 7.f, Dream, .9f);
	}
	Fx.LightBeam(Mouth + FVector(0, 0, 120), Mouth + FVector(0, 0, 1100), 60.f, Dream, .9f, .4f);
	Fx.Disc(FVector(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()) + 10.f), 240.f + 60.f * FMath::Sin(M.Time * 6.f), Dream, .5f);
	if (FMath::Frac(M.Time / 3.2f) < Dt / 3.2f && M.Time > 1.f) Trip.Noise("LullabySong", S.Pos);
}

// ---------------------------------------------------------------- the twins

void FTripFolk::Pair(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripMind& M, float Dt)
{
	ACrowd& C = *Trip.Crowd();
	const FSpecialEnemies& Special = C.Special;
	const double Clock = C.Clock();
	const FVector2f Here = Foes.Soon(Trip, 0.f), To = Here - S.Flat();
	const float Far = To.Size() * .01f, Slow = S.WalkShare(Clock) * TripSettings::Speed;
	if (!Special.Leads(S)) { S.Lift = 0.f; M.State = 0; return; } // the other one takes him along
	if (const float Wakes = Special.TwinWakes(S); Wakes >= 0.f)
	{
		// One is out. The other one drags him off and shakes him awake. The ring around them is the time that's left.
		if (M.State) { const int32 Id = S.Id; Foes.Dangers.RemoveAll([Id](const FTripDanger& D) { return D.Owner == Id; }); }
		M.State = 0; M.Time = 0.f; M.Next = 1.5f; S.Lift = 0.f;
		Foes.Walk(Trip, S, -To.GetSafeNormal(), 320.f * Slow, Dt);
		Trip.Fx()->Disc(FVector(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()) + 10.f), 520.f, Cherry, .2f);
		Trip.Fx()->Disc(FVector(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()) + 14.f), 520.f * FMath::Clamp(Wakes, 0.f, 1.f), Lemon, .6f);
		if (!Foes.Told.Contains("TwinDown")) Foes.Tell(Trip, "TwinDown", TEXT("One twin is down!   /   Get the other before he wakes up"));
		return;
	}
	if (M.State == 0)
	{
		if (Far < 20.f && Far > 4.f && M.Time > M.Next)
		{
			// A hug for the car, and it isn't a gentle one.
			M.State = 1; M.Time = 0.f; M.Last = S.Pos; M.Aim = Foes.Soon(Trip, 1.15f * TripSettings::Warning);
			Foes.Mark(Trip, FTripDanger::EKind::Circle, M.Aim, 330.f, 1.15f, 8.f, "Twins", S.Id).Kick = 300.f;
			++Did.FindOrAdd("Hug");
			return;
		}
		Foes.Walk(Trip, S, (Foes.Soon(Trip, FMath::Min(Far / 16.f, 1.5f)) - S.Flat()).GetSafeNormal(), S.Info->Speed * 210.f * Slow, Dt);
		return;
	}
	if (M.State == 1)
	{
		const float Part = FMath::Clamp(M.Time / (1.15f * TripSettings::Warning), 0.f, 1.f);
		const FVector2f P = FMath::Lerp(Flat(M.Last), M.Aim, FMath::Square(Part));
		S.Lift = 260.f * FMath::Sin(Part * UE_PI);
		S.Pos = FVector(P.X, P.Y, Trip.FloorAt(P) + S.Lift);
		Face(S, M.Aim - Flat(M.Last));
		C.Play(S, ESurferClip::Attack);
		if (Part < 1.f) return;
		S.Lift = 0.f; M.State = 2; M.Time = 0.f; C.Wear(S, 1.7f, 1.6f);
		return;
	}
	Foes.Walk(Trip, S, FVector2f::ZeroVector, 0.f, Dt);
	C.Play(S, ESurferClip::Dazed);
	if (M.Time > 1.6f) { M.State = 0; M.Time = 0.f; M.Next = 2.2f; }
}

void FTripFolk::Gone(ARoadTrip& Trip, FTripFoes& Foes, const FTripMind& M, const FSurfer& S)
{
	const double Clock = Trip.Crowd()->Clock();
	if (M.Job == ETripJob::Pair && Clock > TwinsPaid + .6)
	{
		TwinsPaid = Clock; ++Did.FindOrAdd("TwinsDown");
		const int32 Pays = Has(TEXT("FamilyDiscount")) ? 20 : 6;
		Trip.Meta.Count("TwinPairs", 1.f); Trip.TakeStars(Pays, 0);
		if (!Foes.Told.Contains("TwinsPaid")) Foes.Tell(Trip, "TwinsPaid", *FString::Printf(TEXT("Both twins down   /   +%d XP"), Pays));
	}
	else if (M.Job == ETripJob::Build) ++Did.FindOrAdd("BuilderDown");
	else if (M.Job == ETripJob::Float) { ++Did.FindOrAdd("SellerDown"); Trip.Meta.Count("SellersDown", 1.f); Trip.TakeStars(4, 0); if (Has(TEXT("HotAir"))) Trip.Car()->AddBoost(.35f); }
}

namespace
{
	FTunePageMaker FolkPage(TEXT("Road Trip castles, balloons and songs"), 49, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Rounds;
		P.Number(TEXT("How long a sandcastle stands in the way"), TEXT("s"), "TripCastle", 1, 2, 90, 0, [] { return FTripFolk::CastleStands; }, [](double V) { FTripFolk::CastleStands = float(V); }).Starts(22).EveryCar();
		P.Number(TEXT("How many people a balloon seller lifts at once"), TEXT("x"), "TripLifts", .1, 0, 4, 1, [] { return FTripFolk::Lifts; }, [](double V) { FTripFolk::Lifts = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How much of its speed a lullaby takes from the car every second"), TEXT("%"), "TripSong", 5, 0, 90, 0, [] { return FTripFolk::Song * 100.f; }, [](double V) { FTripFolk::Song = float(V) * .01f; }).Starts(40).EveryCar();
	}, [](UWorld* World) { return ARoadTrip::In(World) != nullptr; });
}
