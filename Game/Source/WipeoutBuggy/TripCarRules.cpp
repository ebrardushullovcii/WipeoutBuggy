// What a car can do that no other one can, from step 5 and from step 10 of its ladder. Everything here hits the crowd and never changes how the car drives.
#include "TripLadders.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "RoadTrip.h"

namespace
{
	const FLinearColor Sea(.22f, .72f, 1.f), Fire(1.f, .42f, .05f), Dust(1.f, .82f, .45f), Ice(.75f, .95f, 1.f), Pink(1.f, .45f, .75f), Gold(1.f, .82f, .15f), Grass(.4f, .85f, .2f), Violet(.62f, .35f, 1.f), Green(.35f, 1.f, .55f);
	const FName Mine("Ranks");
	/** How strong the rule is that's doing something right now: its Value in data/trip_ranks.csv. */
	float Strong = 1.f;
	struct FStrong { FStrong(const FTripStep* S) { Strong = S && S->Value > 0.f ? S->Value : 1.f; } ~FStrong() { Strong = 1.f; } };

	FVector Ground(const ARoadTrip& Trip, const FVector2f& P, float Up = 30.f) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); }
	FVector2f Left(const FVector2f& W) { return FVector2f(-W.Y, W.X); }
	int32 Bang(ARoadTrip& Trip, const FVector& At, float Metres, float Flat, float Share, const FLinearColor& Color, float Throw = 800.f, FName Of = Mine)
	{
		return Trip.Upgrades().Stunts.Bang(Trip, Trip.Upgrades(), At, Metres, TripLadders::Power(Flat * Strong), TripLadders::Power(Share * Strong), Of, Color, Throw);
	}
	void Hit(ARoadTrip& Trip, FSurfer& S, float Flat, float Share, const FVector& Kick, FName Of = Mine) { Trip.Upgrades().Stunts.Hit(Trip, Trip.Upgrades(), S, TripLadders::Power(Flat * Strong), TripLadders::Power(Share * Strong), Of, Kick); }

	/** Do two pieces of road cross each other? */
	bool Cross(const FVector2f& A, const FVector2f& B, const FVector2f& C, const FVector2f& D)
	{
		const auto Side = [](const FVector2f& P, const FVector2f& Q, const FVector2f& R) { return (Q.X - P.X) * (R.Y - P.Y) - (Q.Y - P.Y) * (R.X - P.X); };
		return Side(A, B, C) * Side(A, B, D) < 0.f && Side(C, D, A) * Side(C, D, B) < 0.f;
	}
	const TCHAR* Flavors[] = { TEXT("Strawberry"), TEXT("Mint"), TEXT("Vanilla") };
	const FLinearColor FlavorColors[] = { Pink, FLinearColor(.45f, 1.f, .75f), FLinearColor(1.f, .93f, .65f) };
	FString Title(FName Car, bool bBig) { const FTripStep* S = TripLadders::Find(Car, bBig ? 10 : 5); return S ? S->Title : FString(); }
}

// ---------------------------------------------------------------- things that go on by themselves

void FTripPush::Pull(ARoadTrip& Trip, const FVector2f& To, float Wide, float Pace, float Dt)
{
	ACrowd& Crowd = *Trip.Crowd();
	for (FSurfer* S : Crowd.Gather(To, Wide))
	{
		if (S->bDead || S->Info->bBoss || S->Mood == ESurferMood::Held) continue;
		const FVector2f D = To - S->Flat();
		const float Far = D.Size();
		if (Far < 160.f) continue;
		const FVector2f Go = (D / Far + Left(D / Far) * .3f) * FMath::Min(Far, Pace * Dt);
		S->Pos.X += Go.X; S->Pos.Y += Go.Y; S->Pos.Z = FMath::Max(S->Pos.Z, double(Trip.FloorAt(S->Flat())));
		S->StopUntil = FMath::Max(S->StopUntil, Crowd.Clock() + .15);
	}
}

void FTripPush::Step(ARoadTrip& Trip, float Dt)
{
	ACrowd& Crowd = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const FVector Me = Trip.Car()->GetActorLocation();
	for (int32 i = Rolls.Num() - 1; i >= 0; --i)
	{
		FRoll& R = Rolls[i];
		R.At += R.Way * R.Pace * Dt; R.Wide += R.Grow * Dt;
		for (FSurfer* S : Crowd.Gather(R.At, R.Wide))
		{
			if (S->bDead || FMath::Abs(FVector2f::DotProduct(S->Flat() - R.At, R.Way)) > FMath::Max(R.Pace * .07f, 200.f) || R.Had.Contains(S->Id)) continue;
			R.Had.Add(S->Id);
			Hit(Trip, *S, R.Flat, R.Share, FVector(R.Way.X * R.Throw, R.Way.Y * R.Throw, R.Throw * .6f), R.Of);
		}
		const FVector P = Ground(Trip, R.At, 0.f);
		if (R.bWave) { FFxWave W; W.At = P; W.Yaw = FMath::RadiansToDegrees(FMath::Atan2(R.Way.Y, R.Way.X)); W.Size = R.Wide / 420.f; W.Rise = FMath::Clamp(R.Left * 3.f, .2f, 1.f); Fx.Wave(W); }
		else
		{
			const FVector2f Side = Left(R.Way) * R.Wide;
			Fx.Band(Ground(Trip, R.At - R.Way * 170.f), Ground(Trip, R.At + R.Way * 30.f), FVector(Side.X, Side.Y, 0.), R.Wide * 2.f, R.Color, .6f);
			if (R.bSnow) Fx.Puff(P + FVector(0, 0, R.Wide * .5f), R.Wide * 1.1f, FLinearColor::White, .25f, .8f);
		}
		if ((R.Left -= Dt) <= 0.f) { Fx.Splash(P, FMath::Min(R.Wide / 320.f, 2.f), R.bSnow ? EFxLook::Snow : EFxLook::Water); Rolls.RemoveAt(i); }
	}
	for (int32 i = Whirls.Num() - 1; i >= 0; --i)
	{
		FWhirl& W = Whirls[i];
		if (W.bFollow) W.At = FVector2f(Me.X, Me.Y);
		Pull(Trip, W.At, W.Wide, W.Pull, Dt);
		for (int32 k = 0; k < 3; ++k) Fx.Disc(Ground(Trip, W.At), FMath::Lerp(W.Wide, 200.f, FMath::Frac(1.f - W.Left * .8f + k / 3.f + 8.f)), W.Color, .15f);
		if ((W.Left -= Dt) > 0.f) continue;
		const FWhirl Gone = W;
		Whirls.RemoveAt(i);
		Bang(Trip, Ground(Trip, Gone.At, 50.f), Gone.Metres, Gone.Flat, Gone.Share, Gone.Color, 950.f, Gone.Of);
		Fx.Burst(Ground(Trip, Gone.At, 90.f), 14, 1.3f, Gone.Color, FLinearColor::White, 1.f);
		Trip.Noise("TripWhirlEnds", Ground(Trip, Gone.At), 1.2f);
	}
	for (int32 i = Laters.Num() - 1; i >= 0; --i)
	{
		FLater& L = Laters[i];
		const bool bHigh = L.Wait > .4f;
		if (L.bFollow) L.At = FVector2f(Me.X, Me.Y);
		if ((L.Wait -= Dt) <= .4f && bHigh && L.bFalls)
		{
			FFxShot Shot; Shot.To = Ground(Trip, L.At, 0.f); Shot.From = Shot.To + FVector(-400., 300., 2400.); Shot.Flight = .4f; Shot.Arch = 0.f; Shot.Size = 80.f + 5.f * L.Metres; Shot.Look = L.Look;
			Fx.Throw(Shot);
		}
		if (L.Wait > 0.f) continue;
		const FLater Now = L;
		Laters.RemoveAt(i);
		const FVector P = Ground(Trip, Now.At, 40.f);
		Bang(Trip, P, Now.Metres, Now.Flat, Now.Share, Now.Color, 800.f, Now.Of);
		if (Now.bFalls) Fx.Splash(P, FMath::Min(Now.Metres / 7.f, 1.6f), Now.Look);
		if (!Now.Sound.IsNone()) Trip.Noise(Now.Sound, P, .9f);
	}
	for (int32 i = Pools.Num() - 1; i >= 0; --i)
	{
		FPool& P = Pools[i];
		const float Out = FMath::Min(P.Left, 1.f);
		Fx.Disc(Ground(Trip, P.At, 18.f), P.Wide, P.Color, .42f * Out); Fx.Disc(Ground(Trip, P.At, 22.f), P.Wide * (.55f + .3f * FMath::Frac(P.Left * .5f)), FLinearColor::White, .10f * Out);
		if ((P.Next -= Dt) <= 0.f)
		{
			P.Next = .5f;
			for (FSurfer* S : Crowd.Gather(P.At, P.Wide)) if (!S->bDead)
			{
				Hit(Trip, *S, P.Flat, P.Share, FVector::ZeroVector);
				if (!S->bDead && P.Burn > 0.f) { S->Burn = FMath::Max(S->Burn, P.Burn); S->BurnUntil = FMath::Max(S->BurnUntil, Crowd.Clock() + 2.5); S->BurnBy = INDEX_NONE; }
				if (!S->bDead && P.Chill > 0.f) { Crowd.Chill(*S, S->Info->bBoss ? P.Chill * .4f : P.Chill, 1.f); S->WetUntil = FMath::Max(S->WetUntil, Crowd.Clock() + 2.); }
			}
			if (P.Burn <= 0.f && FVector2f::Distance(P.At, FVector2f(Me.X, Me.Y)) < P.Wide) Trip.Car()->AddBoost(.06f);
		}
		if ((P.Left -= Dt) <= 0.f) Pools.RemoveAt(i);
	}
}

// ---------------------------------------------------------------- what the car did

void FTripMoves::Read(ARoadTrip& Trip, float Dt)
{
	const ABuggyPawn& Car = *Trip.Car();
	const FBuggyState& B = Car.GetState();
	const TMap<FName, float>& N = Trip.Upgrades().Counts();
	const auto New = [this](int32& Was, int32 Now) { const int32 D = bFirst ? 0 : FMath::Max(Now - Was, 0); Was = Now; return D; };
	At = Car.GetActorLocation(); C = FVector2f(At.X, At.Y);
	const FVector V = B.Velocity.SizeSquared2D() > 400. * 400. ? B.Velocity : Car.GetActorForwardVector();
	Way = FVector2f(V.X, V.Y).GetSafeNormal();
	Speed = float(B.Velocity.Size2D()) * .01f; Pace = Speed / FMath::Max(Car.Tuning().TopSpeed, 1.f); bBoost = B.bBoosting;
	Rams = New(RamsWas, Trip.News.Rammed); Kills = New(KillsWas, Trip.News.Kills); Stars = New(StarsWas, Trip.News.DropsTaken); Levels = New(LevelWas, FMath::RoundToInt(N.FindRef("Level")));
	Shaves = New(ShavesWas, FMath::RoundToInt(N.FindRef("Shaves"))); Circles = New(CirclesWas, FMath::RoundToInt(N.FindRef("Doughnuts")));
	const bool bWas = bAir;
	bAir = B.GroundedWheels == 0 && B.AirTime > .12f;
	if (bAir) { AirNow = B.AirTime; FlipNow = FMath::Max(FlipNow, FMath::Abs(B.AirFlips)); }
	bLanded = bWas && !bAir; Air = bLanded ? AirNow : 0.f; Flips = bLanded ? FMath::FloorToInt(FlipNow + .3f) : 0; bClean = bLanded && Car.GetActorUpVector().Z > .6;
	if (bLanded) AirNow = FlipNow = 0.f;
	Drift = 0.f;
	if (B.bDrifting) { DriftNow += Dt; DriftGap = 0.f; }
	else if (DriftNow > 0.f && (DriftGap += Dt) > .12f) { Drift = DriftNow; DriftNow = 0.f; }
	const float Health = Trip.CarHealth();
	Hurt = bFirst ? 0.f : FMath::Max(HealthWas - Health, 0.f) / FMath::Max(Trip.CarMax(), 1.f);
	HealthWas = Health;
	bFirst = false;
}

// ---------------------------------------------------------------- the rules

void FTripCarRules::Set(const TArray<FRule>& Wanted)
{
	const auto Same = [](const FRule& A, const FRule& B) { return A.Car == B.Car && A.bBig == B.bBig; };
	const int32 Was = On.Num();
	On.RemoveAll([&](const FRule& R) { return !Wanted.ContainsByPredicate([&](const FRule& W) { return Same(R, W); }); });
	bNews |= Was != On.Num();
	for (const FRule& W : Wanted) if (!On.ContainsByPredicate([&](const FRule& R) { return Same(R, W); })) { On.Add(W); bNews = true; }
}

void FTripCarRules::Step(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt)
{
	for (int32 i = 0; i < On.Num(); ++i) One(Trip, Push, Did, Dice, Dt, On[i]);
}

namespace
{
	bool OneEarlyCars(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt, FTripCarRules::FRule& R, TMap<FName, int32>& Went, bool& bNews)
	{
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		ABuggyPawn& Car = *Trip.Car();
		const double Now = Crowd.Clock();
		const FVector& At = Did.At;
		const FVector2f& C = Did.C;
		const auto Done = [&] { ++Went.FindOrAdd(FName(*(R.Car.ToString() + (R.bBig ? TEXT("10") : TEXT("5"))))); };
		const auto Roll = [&](const FVector2f& From, const FVector2f& Way, float Pace, float Seconds, float Wide, float Flat, float Share, const FLinearColor& Color) -> FTripPush::FRoll&
		{
			FTripPush::FRoll X; X.At = From; X.Way = Way; X.Pace = Pace; X.Left = Seconds; X.Wide = Wide; X.Flat = Flat * Strong; X.Share = Share * Strong; X.Color = Color;
			return Push.Rolls.Add_GetRef(X);
		};

		if (R.Car == "Buggy" && !R.bBig) // a wave rolls on ahead after a drift
		{
			if (Did.Drift < .35f || R.Hold > 0.f) return true;
			R.Hold = 1.f; Done();
			Roll(C + Did.Way * 400.f, Did.Way, 2600.f, FMath::Min(.9f + .3f * Did.Drift, 1.6f), 420.f, 30.f, .4f, Sea).bWave = true;
			Trip.Noise("PersonalWaveBig", At, .8f);
			return true;
		}
		if (R.Car == "Buggy") // a drift, a jump, a boost and five rams close together
		{
			for (float& S : R.Since) S += Dt;
			R.A = FMath::Max(R.A - Dt, 0.f);
			if (R.A <= 0.f && R.N) { R.N = 0; bNews = true; }
			if (Did.Drift > .35f) R.Since[0] = 0.f;
			if (Did.Air > .3f) R.Since[1] = 0.f;
			if (Did.bBoost) R.Since[2] = 0.f;
			R.M += Did.Rams; if (!Did.Rams && (R.B += Dt) > 3.f) R.M = 0; else if (Did.Rams) R.B = 0.f;
			if (R.M >= 5) { R.Since[3] = 0.f; R.M = 0; }
			for (const float S : R.Since) if (S > 12.f) return true;
			for (float& S : R.Since) S = 99.f;
			R.A = 7.f; R.N = 1; bNews = true; Done();
			Bang(Trip, At, 20.f, 90.f, .7f, Gold, 1100.f);
			Trip.Arms()->FireNow(); Fx.Confetti(At + FVector(0, 0, 180), 50); Trip.Noise2D("LootRare");
			TripLadders::Tell(Trip, Title(R.Car, true) + TEXT("!   /   All weapons go wild"));
			return true;
		}
		if (R.Car == "Motorcycle" && !R.bBig) // near misses repair
		{
			R.A = FMath::Min(R.A + Dt * 3.f, 4.f);
			for (int32 i = 0; i < Did.Shaves && R.A >= 1.f; ++i) { R.A -= 1.f; Trip.HealCar(Trip.CarMax() * .006f * TripLadders::RulePower); Done(); }
			return true;
		}
		if (R.Car == "Motorcycle") // sparks at top speed
		{
			R.A = Did.Pace > .88f ? FMath::Min(R.A + Dt, 2.f) : FMath::Max(R.A - Dt * 2.f, 0.f);
			const int32 Live = R.A >= (R.N ? .5f : 1.5f);
			if (Live != R.N) { R.N = Live; bNews = true; if (Live) Trip.Noise("bolt_stun", At, .7f); }
			if (!Live || (R.B -= Dt) > 0.f) return true;
			R.B = .2f; int32 Many = 0;
			for (FSurfer* S : Crowd.Gather(C, 1200.f))
			{
				if (S->bDead || R.Had.Contains(S->Id)) continue;
				R.Had.Add(S->Id, 1.2f);
				Fx.Bolt(At + FVector(0, 0, 90), S->Pos + FVector(0, 0, 110), 14.f, FLinearColor(.6f, .85f, 1.f), S->Id);
				const FVector2f Out = (S->Flat() - C).GetSafeNormal() * 500.f;
				Hit(Trip, *S, 22.f, .32f, FVector(Out.X, Out.Y, 450.)); Done();
				if (++Many >= 5) break;
			}
			if (Many) Trip.Noise("link_zap", At, .6f);
			return true;
		}
		if (R.Car == "MonsterTruck" && !R.bBig) // heavy landings
		{
			if (Did.Air < .3f) return true;
			Done(); Bang(Trip, At, 8.f + 4.f * FMath::Min(Did.Air, 2.f), 45.f, .45f, Dust, 750.f);
			Fx.Splash(At, 1.2f, EFxLook::Snow); Trip.Noise("monster_truck_land", At); Car.Shake(.25f);
			return true;
		}
		if (R.Car == "MonsterTruck") // grows with what it runs over
		{
			R.M += Did.Rams;
			if (Did.Rams) R.A = 0.f; else if ((R.A += Dt) > 14.f && R.N > 0) { R.A = 6.f; --R.N; bNews = true; }
			if (R.M < 25) return true;
			R.M = 0;
			if (R.N >= 5) return true;
			++R.N; bNews = true; Done();
			Fx.Ring(At, 800.f + 150.f * R.N, Gold, .5f); Trip.Noise("monster_truck_weight", At, 1.f, 1.2f - .08f * R.N);
			if (R.N == 5) TripLadders::Tell(Trip, TEXT("That's as big as trucks get"));
			return true;
		}
		if (R.Car == "TowTruck" && !R.bBig) // circles repair
		{
			if (!Did.Circles) return true;
			Done(); Trip.HealCar(Trip.CarMax() * .07f * TripLadders::RulePower);
			Fx.Ring(At, 700.f, Green, .5f); Trip.Noise2D("RepairDone");
			return true;
		}
		if (R.Car == "TowTruck") // somebody big on the hook, as a wrecking ball
		{
			FSurfer* S = R.N ? Crowd.Find(R.N) : nullptr;
			if (R.N && (!S || S->Mood != ESurferMood::Held || (R.A -= Dt) <= 0.f))
			{
				if (S && S->Mood == ESurferMood::Held)
				{
					Crowd.LetGo(*S, FVector(Did.Way.X * 1100., Did.Way.Y * 1100., 700.));
					Hit(Trip, *S, 120.f, .8f, FVector(Did.Way.X * 1100., Did.Way.Y * 1100., 700.));
				}
				R.N = 0; R.Hold = 7.f; return true;
			}
			if (!S)
			{
				if (R.Hold > 0.f) return true;
				for (FSurfer* X : Crowd.Gather(C, 2400.f)) if (!X->bDead && !X->Info->bBoss && X->Mood != ESurferMood::Held && (!S || X->MaxHealth > S->MaxHealth)) S = X;
				if (!S || !Crowd.Hold(*S, 9.f, ESurferClip::Juggled, true)) { R.Hold = 1.f; return true; }
				R.N = S->Id; R.A = 8.f; Done();
				Trip.Noise("HarpoonFire", At); return true;
			}
			const FVector Rear = At - FVector(Car.GetActorForwardVector()) * 260.;
			FVector2f D = S->Flat() - FVector2f(Rear.X, Rear.Y);
			const float Far = D.Size(), Rope = FMath::Max(700.f, Far - 4200.f * Dt);
			const FVector2f Was = S->Flat();
			if (Far > Rope) D *= Rope / Far;
			const FVector2f P = FVector2f(Rear.X, Rear.Y) + D;
			S->Pos = Ground(Trip, P, 60.f); S->HoldUntil = FMath::Max(S->HoldUntil, Now + .5); S->Yaw += 420.f * Dt;
			Fx.Beam(Rear + FVector(0, 0, 110), S->Pos + FVector(0, 0, 80), 9.f, FLinearColor(.25f, .25f, .28f), 0.f);
			const float Fast = FVector2f::Distance(P, Was) / FMath::Max(Dt, .001f);
			if (Fast < 500.f) return true;
			const FVector2f Way = (P - Was).GetSafeNormal();
			for (FSurfer* X : Crowd.Gather(P, 430.f))
			{
				if (X->bDead || X->Id == R.N || R.Had.Contains(X->Id)) continue;
				R.Had.Add(X->Id, .8f);
				Hit(Trip, *X, 45.f, .55f, FVector(Way.X * 900., Way.Y * 900., 650.));
			}
			return true;
		}
		if (R.Car == "IceCreamTruck" && !R.bBig) // free samples
		{
			if (R.Hold > 0.f || Crowd.Gather(C, 2000.f).Num() < 8) return true;
			R.Hold = 13.f; Done();
			FTripPush::FWhirl W; W.At = C - Did.Way * 900.f; W.Left = 1.7f; W.Wide = 2600.f; W.Pull = 1700.f; W.Metres = 12.f; W.Flat = 40.f * Strong; W.Share = .5f * Strong; W.Color = Pink;
			Push.Whirls.Add(W); Trip.Noise("surfer_voice_icecream", At);
			return true;
		}
		if (R.Car == "IceCreamTruck") // three flavors, one after the other
		{
			if ((R.A -= Dt) <= 0.f) { R.A = 7.f; R.N = (R.N + 1) % 3; bNews = true; Done(); Fx.Ring(At, 900.f, FlavorColors[R.N], .5f); }
			if (R.N == 1 && (R.B -= Dt) <= 0.f) { R.B = .4f; for (FSurfer* S : Crowd.Gather(C, 1700.f)) if (!S->bDead) Crowd.Chill(*S, S->Info->bBoss ? .25f : .6f, 1.f); }
			if (R.N == 2) Trip.HealCar(Trip.CarMax() * .008f * TripLadders::RulePower * Dt);
			Fx.Disc(Ground(Trip, C, 16.f), 420.f, FlavorColors[R.N], .22f);
			return true;
		}
		if (R.Car == "Lawnmower" && !R.bBig) // clippings to both sides
		{
			R.M += Did.Rams;
			if (R.M < 4) return true;
			R.M = 0; Done();
			for (const float Side : { -1.f, 1.f }) Roll(C + Left(Did.Way) * Side * 150.f, Left(Did.Way) * Side, 2400.f, .55f, 230.f, 22.f, .35f, Grass);
			Fx.Burst(At + FVector(0, 0, 60), 10, 1.1f, Grass, FLinearColor(.2f, .5f, .1f)); Trip.Noise("MowerBowl", At, .6f, 1.3f);
			return true;
		}
		if (R.Car == "Lawnmower") // whoever it drives around gets mown
		{
			for (FTripCarRules::FRule::FSpot& S : R.Spots) S.Age += Dt;
			while (R.Spots.Num() && R.Spots[0].Age > 13.f) R.Spots.RemoveAt(0);
			if (!Did.bAir && (!R.Spots.Num() || FVector2f::DistSquared(R.Spots.Last().At, C) > FMath::Square(300.f))) R.Spots.Add({ C, 0.f });
			const int32 Last = R.Spots.Num() - 1;
			for (int32 i = 1; i <= Last; ++i)
			{
				const FVector2f A = R.Spots[i - 1].At, B = R.Spots[i].At, Side = Left((B - A).GetSafeNormal());
				if (FVector2f::DistSquared(A, B) < 1500.f * 1500.f) Fx.Band(Ground(Trip, A, 8.f), Ground(Trip, B, 8.f), FVector(Side.X, Side.Y, 0.) * 100., 210.f, Grass, .30f * FMath::Min((13.f - R.Spots[i].Age) * .4f, 1.f));
			}
			if (Last < 8 || R.Hold > 0.f) return true;
			int32 From = INDEX_NONE;
			for (int32 i = 0; i < Last - 6 && From == INDEX_NONE; ++i) if (Cross(R.Spots[i].At, R.Spots[i + 1].At, R.Spots[Last - 1].At, R.Spots[Last].At)) From = i + 1;
			if (From == INDEX_NONE) return true;
			FVector2f Mid = FVector2f::ZeroVector; float Wide = 0.f;
			for (int32 i = From; i <= Last; ++i) Mid += R.Spots[i].At / float(Last - From + 1);
			for (int32 i = From; i <= Last; ++i) Wide = FMath::Max(Wide, FVector2f::Distance(R.Spots[i].At, Mid));
			int32 Many = 0;
			for (FSurfer* S : Crowd.Gather(Mid, Wide))
			{
				if (S->bDead) continue;
				bool bIn = false; const FVector2f P = S->Flat();
				for (int32 i = From, j = Last; i <= Last; j = i++)
				{
					const FVector2f A = R.Spots[i].At, B = R.Spots[j].At;
					if ((A.Y > P.Y) != (B.Y > P.Y) && P.X < (B.X - A.X) * (P.Y - A.Y) / (B.Y - A.Y) + A.X) bIn = !bIn;
				}
				if (!bIn) continue;
				Hit(Trip, *S, 110.f, .85f, FVector(0., 0., 800.)); ++Many;
			}
			for (int32 i = From; i <= Last; i += 2) Fx.Burst(Ground(Trip, FMath::Lerp(R.Spots[i].At, Mid, .3f), 50.f), 4, 1.1f, Grass, FLinearColor(.2f, .5f, .1f));
			R.Spots.Reset(); R.Hold = 1.f; Done();
			Trip.Noise("MowerBowl", At, 1.2f, .8f);
			if (Many >= 15) TripLadders::Tell(Trip, FString::Printf(TEXT("Mown!   /   %d at once"), Many));
			return true;
		}
		if (R.Car == "BumperCar" && !R.bBig) // they fly on like billiard balls
		{
			R.M += Did.Rams;
			if (R.M < 3) return true;
			R.M = 0; Done();
			const float A = Dice.FRandRange(-.35f, .35f);
			const FVector2f W(Did.Way.X * FMath::Cos(A) - Did.Way.Y * FMath::Sin(A), Did.Way.X * FMath::Sin(A) + Did.Way.Y * FMath::Cos(A));
			Roll(C + Did.Way * 250.f, W, 3200.f, .7f, 210.f, 26.f, .4f, Gold); Trip.Noise("PinballBonk", At, .8f);
			return true;
		}
		if (R.Car == "BumperCar") // the jackpot
		{
			R.M += Did.Rams;
			if (Did.Rams) R.A = 0.f; else if ((R.A += Dt) > 5.f) R.M = 0;
			if (R.M < 40) return true;
			R.M = 0; Done();
			for (int32 i = 0; i < 10; ++i) { const float A = 2.f * UE_PI * i / 10.f; Roll(C, FVector2f(FMath::Cos(A), FMath::Sin(A)), 2600.f, 1.1f, 260.f, 50.f, .6f, i % 2 ? Gold : Pink); }
			Trip.Upgrades().Money.Burst(Trip, At + FVector(Did.Way.X, Did.Way.Y, 0.) * 1200., 8, 6.f); Trip.HealCar(Trip.CarMax() * .04f);
			Fx.Confetti(At + FVector(0, 0, 180), 60); Trip.Noise("PinballBumper", At, 1.2f);
			TripLadders::Tell(Trip, TEXT("Jackpot!   /   40 bumps in a row"));
			return true;
		}
		return false;
	}

	void OneLateCars(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt, FTripCarRules::FRule& R, TMap<FName, int32>& Went, bool& bNews)
	{
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		ABuggyPawn& Car = *Trip.Car();
		const double Now = Crowd.Clock();
		const FVector& At = Did.At;
		const FVector2f& C = Did.C;
		const auto Done = [&] { ++Went.FindOrAdd(FName(*(R.Car.ToString() + (R.bBig ? TEXT("10") : TEXT("5"))))); };

		if (R.Car == "SwanBoat" && !R.bBig) // it honks for stars
		{
			R.M += Did.Stars;
			if (R.M < 20 || R.Hold > 0.f) return;
			R.M = 0; R.Hold = 1.f; Done();
			Trip.Upgrades().Stunts.Lane(Trip, Trip.Upgrades(), C, Did.Way, 2400.f, 700.f, TripLadders::Power(35.f * Strong), TripLadders::Power(.45f * Strong), Mine, 1100.f);
			for (int32 i = 1; i <= 3; ++i) { const FVector2f P = C + Did.Way * (700.f * i); Fx.Ring(Ground(Trip, P), 350.f + 120.f * i, FLinearColor::White, .2f + .08f * i); }
			Trip.Noise("GooseHonk", At, 1.2f, .8f);
		}
		else if (R.Car == "SwanBoat") // every clean landing leaves a lake
		{
			if (!Did.bClean || Did.Air < .4f) return;
			Done(); FTripPush::FPool P; P.At = C; P.Left = 8.f; P.Wide = 900.f + 250.f * FMath::Min(Did.Air, 2.f); P.Flat = 8.f * Strong; P.Share = .09f * Strong; P.Color = Sea;
			if (Push.Pools.Num() >= 4) Push.Pools.RemoveAt(0);
			Push.Pools.Add(P); Fx.Splash(At, 2.f); Trip.Noise("SwanLands", At);
		}
		else if (R.Car == "Dragster" && !R.bBig) // a start from standing
		{
			if (Did.Speed < 3.f) { R.A += Dt; if (R.A > .3f) R.B = 5.f; } else R.A = 0.f;
			if (R.C > 0.f && (R.C -= Dt) <= 0.f) bNews = true;
			if (R.B <= 0.f || (R.B -= Dt) <= 0.f || Did.Pace < .7f) return;
			R.B = 0.f; R.C = 6.f; bNews = true; Done();
			Car.AddBoost(1.f); const FVector2f P = C - Did.Way * 600.f;
			Bang(Trip, Ground(Trip, P), 13.f, 70.f, .7f, Fire, 1000.f); Fx.Splash(Ground(Trip, P), 1.8f, EFxLook::Heat); Trip.Noise("TripBurnout", At);
			TripLadders::Tell(Trip, TEXT("What a start!"));
		}
		else if (R.Car == "Dragster") // one gear up every quarter mile
		{
			if (Did.Pace < .55f) { if ((R.B += Dt) > 1.2f && (R.N || R.A > 0.f)) { bNews |= R.N > 0; R.N = 0; R.A = 0.f; } }
			else { R.B = 0.f; R.A += Did.Speed * Dt; }
			if (R.A < 300.f) return;
			R.A = 0.f; Done(); if (R.N < 6) { ++R.N; bNews = true; }
			Trip.Upgrades().Stunts.Lane(Trip, Trip.Upgrades(), C, Did.Way, 4000.f, 420.f, TripLadders::Power(40.f * Strong), TripLadders::Power((.25f + .06f * R.N) * Strong), Mine, 900.f);
			for (int32 i = 1; i <= 4; ++i) Fx.Ring(Ground(Trip, C + Did.Way * (900.f * i)), 220.f + 60.f * i, Fire, .18f + .06f * i);
			Trip.Noise("TripGear", At, 1.f, .85f + .07f * R.N);
		}
		else if (R.Car == "StretchLimo" && !R.bBig) // the red carpet
		{
			if (!Did.Levels) return;
			Done(); Bang(Trip, At, 19.f, 60.f, .7f, FLinearColor(1.f, .1f, .12f), 1000.f); Fx.Confetti(At + FVector(0, 0, 180), 40); Trip.Noise("TripCheer", At, .8f);
		}
		else if (R.Car == "StretchLimo") // guests get in while nothing shakes
		{
			R.A += Dt;
			if (Did.Hurt > .035f && R.Hold <= 0.f && R.N) { R.N = FMath::Max(R.N - 2, 0); R.A = 0.f; R.Hold = 1.5f; bNews = true; Trip.Noise2D("TrickNo"); return; }
			if (R.A < 14.f) return;
			R.A = 0.f; if (R.N >= 10) return;
			++R.N; bNews = true; Done(); Fx.Star(At + FVector(0, 0, 260), 0.f, 1.f, true); Trip.Noise2D("XpLarge");
			if (R.N == 10) TripLadders::Tell(Trip, TEXT("Full limo!   /   Drive like there's champagne on board"));
		}
		else if (R.Car == "SnowCat" && !R.bBig) // drifts freeze
		{
			if (Did.Drift < .35f) return;
			Done(); const float Wide = 1100.f + 350.f * FMath::Min(Did.Drift, 2.f);
			for (FSurfer* S : Crowd.Gather(C, Wide)) if (!S->bDead)
			{
				if (S->Info->bBoss) { Crowd.Chill(*S, .35f, 2.f); continue; }
				S->StopUntil = FMath::Max(S->StopUntil, Now + 2.4); S->FrozenUntil = FMath::Max(S->FrozenUntil, Now + 2.4); S->StopClip = ESurferClip::Hit;
			}
			Fx.Ring(At, Wide, Ice, .5f); Fx.Splash(At, 1.6f, EFxLook::Snow); Trip.Noise("frost_sneeze", At, .8f);
		}
		else if (R.Car == "SnowCat") // whoever is cold breaks when it hits them
		{
			if (!Did.Rams || R.Hold > 0.f) return;
			bool bCold = false; const FVector2f P = C + Did.Way * 250.f;
			// The one it hit is on his way through the air or down already, so somebody cold close by will do too.
			Crowd.Near(P, 480.f, [&](const FSurfer& S) { bCold |= S.IsSlowed(Now) || Now < S.FrozenUntil; });
			if (!bCold) return;
			R.Hold = .22f; Done(); Bang(Trip, Ground(Trip, P, 60.f), 6.5f, 30.f, .42f, Ice, 700.f);
			Fx.Burst(Ground(Trip, P, 90.f), 7, 1.f, Ice, FLinearColor::White, .6f); Trip.Noise("frost_break", At, .7f);
		}
		else if (R.Car == "PopcornHarvester" && !R.bBig) // corn on the road behind a boost
		{
			if (!Did.bBoost) { R.A = 0.f; return; }
			if ((R.A += Did.Speed * Dt) < 8.f || Push.Laters.Num() > 30) return;
			R.A = 0.f; Done(); FTripPush::FLater L; L.Wait = 1.1f; L.At = C - Did.Way * 400.f + Left(Did.Way) * (R.N++ % 2 ? 220.f : -220.f); L.Metres = 6.f; L.Flat = 28.f * Strong; L.Share = .42f * Strong; L.Color = Dust; L.Sound = "PopcornPops";
			Push.Laters.Add(L); Fx.Burst(Ground(Trip, L.At), 2, .5f, Gold, Dust);
		}
		else if (R.Car == "PopcornHarvester") // the pot is full
		{
			R.M += Did.Kills;
			if (R.A > 0.f)
			{
				R.A -= Dt;
				if ((R.B -= Dt) > 0.f) return;
				R.B = .16f; R.M = 0;
				const TArray<FSurfer*> Round = Crowd.Gather(C, 2800.f);
				FTripPush::FLater L; L.Wait = .45f; L.bFalls = true; L.Look = EFxLook::Snow; L.Metres = 5.5f; L.Flat = 30.f * Strong; L.Share = .45f * Strong; L.Color = Dust;
				const float A = Dice.FRand() * 2.f * UE_PI;
				L.At = Round.Num() ? Round[Dice.RandHelper(Round.Num())]->Flat() : C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 1200.f;
				Push.Laters.Add(L); return;
			}
			if (R.M < 90) return;
			R.M = 0; R.A = 5.f; Done(); Trip.Noise("PopcornStart", At, 1.2f);
			TripLadders::Tell(Trip, TEXT("The pot is full!   /   Popcorn for everybody"));
		}
		else if (R.Car == "RunawayPiano" && !R.bBig) // a scale, and then the chord
		{
			R.M += Did.Rams;
			if (R.N >= R.M || R.Hold > 0.f) return;
			R.Hold = .11f; static const float Notes[] = { 1.f, 1.122f, 1.26f, 1.335f, 1.498f, 1.682f, 1.888f, 2.f };
			Trip.Noise("PianoHighNote", At, .45f, .6f * Notes[R.N % 8]);
			if (++R.N < 8) return;
			R.M = FMath::Min(R.M - 8, 8); R.N = 0; Done(); Bang(Trip, At, 13.f, 45.f, .5f, Violet, 900.f); Fx.Ring(At, 900.f, Pink, .3f); Trip.Noise("PianoEncore", At, .8f);
		}
		else if (R.Car == "RunawayPiano") // louder and louder while the rams go on
		{
			if (Did.Rams) { R.A = 0.f; R.M += Did.Rams; } else if ((R.A += Dt) > 5.f && R.N) { R.A = 4.f; --R.N; bNews = true; }
			if (R.M < 10) return;
			R.M = 0; if (R.N < 8) { ++R.N; bNews = true; Done(); Fx.Ring(At, 500.f + 100.f * R.N, Violet, .35f); }
		}
		else if (R.Car == "LostLuggage" && !R.bBig) // a suitcase to pick up
		{
			if (R.N == 0)
			{
				if ((R.A += Dt) < 22.f) return;
				R.A = 0.f; R.N = 1; R.B = 14.f; R.Spots.Reset(); R.Spots.Add({ C + Did.Way * 4500.f + Left(Did.Way) * Dice.FRandRange(-900.f, 900.f), 0.f });
				Trip.Noise2D("BuildOpen"); return;
			}
			const FVector2f P = R.Spots.Num() ? R.Spots[0].At : C;
			const FVector G = Ground(Trip, P, 0.f);
			Fx.LightBeam(G, G + FVector(0, 0, 2600), 130.f, Violet, 1.5f); Fx.Star(G + FVector(0, 0, 190), float(Now) * 120.f, 1.3f, true); Fx.Disc(G + FVector(0, 0, 15), 380.f, Violet, .3f);
			if ((R.B -= Dt) <= 0.f) { R.N = 0; return; }
			if (FVector2f::Distance(P, C) > 480.f) return;
			R.N = 0; Done(); Trip.Noise2D("LootOpen"); Fx.Confetti(G + FVector(0, 0, 150), 30);
			const int32 Inside = Dice.RandHelper(4); int32 Many = 0;
			if (Inside == 0) { Trip.Upgrades().Money.Burst(Trip, G, 14, 7.f); TripLadders::Tell(Trip, TEXT("Somebody's holiday money")); }
			else if (Inside == 1) { Trip.HealCar(Trip.CarMax() * .15f); TripLadders::Tell(Trip, TEXT("A first aid kit, and it's for cars")); }
			else if (Inside == 2) { Trip.PullStars(At, 9000.f, Many); Car.AddBoost(1.f); TripLadders::Tell(Trip, TEXT("A magnet and a can of fuel. Airport security was asleep")); }
			else { Bang(Trip, G, 24.f, 120.f, .9f, Violet, 1200.f); Trip.Noise("TripFireworks", G, 1.3f); TripLadders::Tell(Trip, TEXT("Fireworks! Who packs fireworks?")); }
		}
		else if (R.Car == "LostLuggage") // somebody else's label, FTripLadders puts that rule on
		{
			if ((R.A -= Dt) > 0.f) return;
			R.A = 30.f; Done(); const TArray<FName>& All = TripLadders::Cars();
			for (int32 i = 0; i < 20; ++i) { const FName To = All[Dice.RandHelper(All.Num())]; if (To != R.Car && To != R.Label) { R.Label = To; break; } }
			bNews = true; Fx.Ring(At, 800.f, Violet, .5f); Trip.Noise2D("LootChoose");
		}
		else if (R.Car == "FlyingSaucer" && !R.bBig) // it pulls from the air
		{
			if (Did.bLanded && R.A > .2f) { Done(); Bang(Trip, At, 10.f, 30.f, .35f, Green, 700.f); }
			if (!Did.bAir) { R.A = 0.f; return; }
			R.A += Dt; FTripPush::Pull(Trip, C + Did.Way * 300.f, 2000.f, 2600.f, Dt);
			Fx.LightBeam(At, Ground(Trip, C), 520.f, Green, 1.2f, .3f);
		}
		else if (R.Car == "FlyingSaucer") // flips take the biggest ones along
		{
			if (!Did.Flips) return;
			TArray<FSurfer*> Round = Crowd.Gather(C, 3200.f);
			Round.Sort([](const FSurfer& A, const FSurfer& B) { return A.MaxHealth != B.MaxHealth ? A.MaxHealth > B.MaxHealth : A.Id < B.Id; });
			int32 Many = 0;
			for (FSurfer* S : Round)
			{
				if (S->bDead) continue;
				Fx.LightBeam(S->Pos, S->Pos + FVector(0, 0, 3000), 160.f, Green, 3.f);
				Fx.Puff(S->Pos + FVector(0, 0, 200), 200.f, Green, .6f, .5f, 2.f, FVector(0, 0, 900));
				Hit(Trip, *S, 200.f, 1.3f, FVector(0., 0., 1700.)); ++Many;
				if (Many >= 4 * Did.Flips) break;
			}
			if (!Many) return;
			Done(); Trip.Noise("ufo_grab", At, 1.2f); R.M += Many;
			if (const int32 To = FMath::Min(R.M / 8, 12); To != R.N) { R.N = To; bNews = true; }
		}
	}
}

void FTripCarRules::One(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt, FRule& R)
{
	const FStrong Mark(TripLadders::Find(R.Car, R.bBig ? 10 : 5));
	for (auto It = R.Had.CreateIterator(); It; ++It) if ((It.Value() -= Dt) <= 0.f) It.RemoveCurrent();
	R.Hold = FMath::Max(R.Hold - Dt, 0.f);
	if (!OneEarlyCars(Trip, Push, Did, Dice, Dt, R, Went, bNews)) OneLateCars(Trip, Push, Did, Dice, Dt, R, Went, bNews);
}

void FTripCarRules::Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const
{
	const float P = TripLadders::RulePower;
	for (const FRule& R : On)
	{
		if (!R.bBig) { if (R.Car == "Dragster" && R.C > 0.f) Put("Damage", .35f * P); continue; }
		if (R.Car == "Buggy" && R.N) Put("FireRate", .8f * P);
		else if (R.Car == "Motorcycle" && R.N) Put("DamageTaken", -.3f * FMath::Min(P, 2.f));
		else if (R.Car == "MonsterTruck" && R.N) { Put("CarSize", const_cast<ARoadTrip&>(Trip).Upgrades().Rule("WideLoad") ? .06f * R.N : .09f * R.N); Put("Ram", .16f * R.N * P); Put("DamageTaken", -.025f * R.N); }
		else if (R.Car == "IceCreamTruck" && R.N == 0) Put("Area", .35f * P);
		else if (R.Car == "Dragster" && R.N) Put("FireRate", .05f * R.N * P);
		else if (R.Car == "StretchLimo" && R.N) { Put("Damage", .035f * R.N * P); Put("XpGain", .015f * R.N * P); }
		else if (R.Car == "RunawayPiano" && R.N) Put("FireRate", .06f * R.N * P);
		else if (R.Car == "FlyingSaucer" && R.N) Put("Damage", .03f * R.N * P);
	}
}

TArray<FTripCarRules::FSay> FTripCarRules::Say() const
{
	TArray<FSay> Out;
	for (const FRule& R : On)
	{
		const auto Put = [&](const FString& Words, int32 Level, int32 Most, const FLinearColor& Color) { Out.Add({ Words, Level, Most, Color }); };
		if (!R.bBig)
		{
			if (R.Car == "RunawayPiano") Put(Title(R.Car, false), R.N, 8, Violet);
			else if (R.Car == "LostLuggage" && R.N) Put(TEXT("Lost suitcase ahead"), 0, 0, Violet);
			continue;
		}
		if (R.Car == "Buggy") { int32 N = 0; for (const float S : R.Since) N += S <= 12.f; Put(Title(R.Car, true), R.N ? 4 : N, 4, Gold); }
		else if (R.Car == "MonsterTruck") Put(TEXT("Size"), R.N, 5, Gold);
		else if (R.Car == "IceCreamTruck") Put(Flavors[R.N % 3], 0, 0, FlavorColors[R.N % 3]);
		else if (R.Car == "BumperCar") Put(TEXT("Jackpot"), R.M / 5, 8, Gold);
		else if (R.Car == "Dragster") Put(TEXT("Gear"), R.N, 6, Fire);
		else if (R.Car == "StretchLimo") Put(TEXT("Guests"), R.N, 10, Pink);
		else if (R.Car == "PopcornHarvester") Put(TEXT("Pot"), R.A > 0.f ? 9 : R.M / 10, 9, Gold);
		else if (R.Car == "RunawayPiano") Put(TEXT("Loud"), R.N, 8, Pink);
		else if (R.Car == "LostLuggage") Put(TEXT("Today it's: ") + Title(R.Label, false), 0, 0, Violet);
	}
	return Out;
}

void FTripCarRules::Keep(FJsonObject& Out) const
{
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FRule& R : On)
	{
		const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("car"), R.Car.ToString()); O->SetBoolField(TEXT("big"), R.bBig); O->SetStringField(TEXT("label"), R.Label.ToString());
		// Whoever is on the hook or waits on the road doesn't come along.
		const bool bGone = R.Car == "TowTruck" || (R.Car == "LostLuggage" && !R.bBig);
		O->SetNumberField(TEXT("n"), bGone ? 0 : R.N); O->SetNumberField(TEXT("m"), R.M); O->SetNumberField(TEXT("a"), R.A);
		List.Add(MakeShared<FJsonValueObject>(O));
	}
	Out.SetArrayField(TEXT("carRules"), List);
}

void FTripCarRules::Resume(const FJsonObject& From)
{
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (!From.TryGetArrayField(TEXT("carRules"), List)) return;
	for (const TSharedPtr<FJsonValue>& V : *List)
	{
		const TSharedPtr<FJsonObject>* O = nullptr;
		if (!V->TryGetObject(O)) continue;
		const FName Car(*(*O)->GetStringField(TEXT("car"))); const bool bBig = (*O)->GetBoolField(TEXT("big"));
		FRule* R = On.FindByPredicate([&](const FRule& X) { return X.Car == Car && X.bBig == bBig; });
		if (!R) { FRule New; New.Car = Car; New.bBig = bBig; R = &On.Add_GetRef(New); }
		R->N = int32((*O)->GetNumberField(TEXT("n"))); R->M = int32((*O)->GetNumberField(TEXT("m"))); R->A = float((*O)->GetNumberField(TEXT("a")));
		const FString Label = (*O)->GetStringField(TEXT("label")); R->Label = Label == TEXT("None") ? FName() : FName(*Label);
	}
}
