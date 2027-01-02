#include "TripStunts.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripSettings.h"
#include "TripSound.h"

namespace
{
	/** The number for this level, 1 to 3. */
	float By(int32 Level, float A, float B, float C) { return Level <= 1 ? A : Level == 2 ? B : C; }
	const FLinearColor Water(.22f, .72f, 1.f), Fire(1.f, .42f, .05f), Dust(1.f, .82f, .45f), Ice(.75f, .95f, 1.f), Pink(1.f, .45f, .75f);
	/** The game's own limit for a car that lies in the air, so a bump doesn't count. */
	bool Flying(const FBuggyState& B) { return B.GroundedWheels == 0 && B.AirTime > .12f; }

	void Age(TMap<int32, float>& Of, float Dt)
	{
		for (auto It = Of.CreateIterator(); It; ++It) if ((It.Value() -= Dt) <= 0.f) It.RemoveCurrent();
	}
}

void FTripStunts::Hit(ARoadTrip& Trip, const FTripMeta& Meta, FSurfer& S, float Flat, float Share, FName Of, const FVector& Kick) const
{
	if (S.bDead) return;
	// A share of their health keeps a stunt useful when the crowd gets tougher. Bosses and other big ones only feel a little of it.
	const float Big = S.Info->bBoss ? .05f : S.MaxHealth > 2000.f ? .5f : 1.f;
	const float More = (1.f + .5f * Meta.DamageNow()) * TripSettings::StuntPower * (1.f + Meta.Sum("Stunts"));
	// Damage cards make the flat part bigger on a boss, but never his share: his health already follows how strong the car is.
	const float D = S.Info->bBoss ? Flat * More + FMath::Min(Share * Big * FMath::Min(More, 1.5f), .025f) * S.MaxHealth : (Flat + Share * Big * S.MaxHealth) * More;
	S.Kick = Kick;
	Trip.Crowd()->Hurt(S, D, { INDEX_NONE, Of });
	S.Kick = FVector::ZeroVector;
	if (!S.bDead && !S.Info->bBoss && Kick.SizeSquared() > 1.)
	{
		S.StopUntil = FMath::Max(S.StopUntil, Trip.Crowd()->Clock() + .5);
		S.StopClip = ESurferClip::Hit;
	}
}

int32 FTripStunts::Bang(ARoadTrip& Trip, const FTripMeta& Meta, const FVector& At, float Metres, float Flat, float Share, FName Of, const FLinearColor& Color, float Throw) const
{
	const float Wide = 1.f + Trip.Arms()->Power().Area * .6f, Radius = Metres * 100.f * Wide;
	const FVector2f C(At.X, At.Y);
	int32 N = 0;
	for (FSurfer* S : Trip.Crowd()->Gather(C, Radius))
	{
		const FVector2f Out = (S->Flat() - C).GetSafeNormal() * Throw;
		Hit(Trip, Meta, *S, Flat, Share, Of, FVector(Out.X, Out.Y, Throw * .8f));
		++N;
	}
	Trip.Fx()->Ring(At, Radius, Color, .4f);
	return N;
}

int32 FTripStunts::Lane(ARoadTrip& Trip, const FTripMeta& Meta, const FVector2f& From, const FVector2f& Way, float Long, float Wide, float Flat, float Share, FName Of, float Throw) const
{
	int32 N = 0;
	for (FSurfer* S : Trip.Crowd()->Gather(From + Way * Long * .5f, Long * .5f + Wide))
	{
		const FVector2f To = S->Flat() - From;
		const float Ahead = FVector2f::DotProduct(To, Way), Side = To.X * -Way.Y + To.Y * Way.X;
		if (S->bDead || Ahead < -100.f || Ahead > Long + 100.f || FMath::Abs(Side) > Wide) continue;
		const FVector2f Out = Way * (Throw * .5f) + FVector2f(-Way.Y, Way.X) * (Side < 0.f ? -Throw : Throw);
		Hit(Trip, Meta, *S, Flat, Share, Of, FVector(Out.X, Out.Y, Throw * .7f));
		++N;
	}
	return N;
}

void FTripStunts::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	ABuggyPawn& Car = *Trip.Car();
	const FBuggyState& B = Car.GetState();
	const FVector At = Car.GetActorLocation();
	const float Speed = float(B.Velocity.Size2D()) * .01f, Top = FMath::Max(Car.Tuning().TopSpeed, 1.f);
	const FVector2f Front(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y);
	const bool bAir = Flying(B);
	Age(Passed, Dt); Age(Shoved, Dt);

	// ---- drifts
	if (B.bDrifting) { Drift += Dt; DriftGap = 0.f; Meta.Count("DriftSeconds", Dt); Meta.Best("BestDrift", Drift); }
	else if (Drift > 0.f && (DriftGap += Dt) > .12f)
	{
		if (const int32 L = Meta.Stunt("SidewaysSplash"); L && Drift >= .35f)
		{
			const float Long = FMath::Min(Drift, 2.5f);
			Bang(Trip, Meta, At, By(L, 5.5f, 7.f, 8.5f) + 2.6f * Long, By(L, 14.f, 26.f, 44.f) * (.6f + .5f * Long), By(L, .22f, .3f, .4f) * (.5f + .4f * Long), "SidewaysSplash", Water, 620.f + 160.f * Long);
			Trip.Fx()->Splash(At, 1.1f + .4f * Long);
			TripSound::PlayAt(Trip, "StuntSplash", At, 1.f, 1.1f - .08f * Long);
		}
		Drift = 0.f;
	}

	// ---- boosts
	const int32 Ram = Meta.Stunt("BatteringRam");
	bRamming = Ram > 0 && B.bBoosting;
	if (B.bBoosting)
	{
		Boosting += Dt;
		if (Ram && (NextRam -= Dt) <= 0.f)
		{
			NextRam = .08f;
			const float Long = By(Ram, 420.f, 520.f, 640.f), Wide = By(Ram, 230.f, 290.f, 360.f) * Car.GetSize();
			const FVector2f C(At.X, At.Y);
			for (FSurfer* S : Trip.Crowd()->Gather(C + Front * Long * .5f, Long * .5f + Wide))
			{
				const FVector2f To = S->Flat() - C;
				const float Ahead = FVector2f::DotProduct(To, Front), Side = To.X * -Front.Y + To.Y * Front.X;
				if (Ahead < -100.f || Ahead > Long + 100.f || FMath::Abs(Side) > Wide || Shoved.Contains(S->Id)) continue;
				Shoved.Add(S->Id, .7f);
				const FVector2f Way = Front * (Speed * 45.f) + FVector2f(-Front.Y, Front.X) * (Side < 0.f ? -650.f : 650.f);
				Hit(Trip, Meta, *S, By(Ram, 18.f, 34.f, 60.f), By(Ram, .3f, .42f, .55f), "BatteringRam", FVector(Way.X, Way.Y, 620.));
				Meta.Count("BoostRammed", 1.f);
			}
		}
		if (const int32 N = Meta.Souvenir("HotSauce"); N && (NextSauce -= Dt) <= 0.f)
		{
			NextSauce = .3f;
			for (FSurfer* S : Trip.Crowd()->Gather(FVector2f(At.X, At.Y), 500.f + 60.f * N))
			{
				S->Burn = FMath::Max(S->Burn, (6.f + (S->Info->bBoss ? 0.f : .07f) * S->MaxHealth) * N * (1.f + .5f * Meta.DamageNow()) + (S->Info->bBoss ? .003f * S->MaxHealth : 0.f));
				S->BurnUntil = FMath::Max(S->BurnUntil, Trip.Crowd()->Clock() + 2.5);
				S->BurnBy = INDEX_NONE;
			}
			Trip.Fx()->Splash(At, .5f, EFxLook::Heat);
		}
	}
	else
	{
		if (const int32 L = Meta.Stunt("Backfire"); L && Boosting >= .5f)
		{
			const float Long = FMath::Min(Boosting, 2.f);
			const FVector2f Back = FVector2f(At.X, At.Y) - Front * (By(L, 5.f, 6.f, 7.f) * 100.f);
			Bang(Trip, Meta, FVector(Back.X, Back.Y, At.Z), By(L, 6.f, 7.5f, 9.f) + Long, By(L, 22.f, 42.f, 75.f) * (.6f + .4f * Long), By(L, .3f, .42f, .55f) * (.6f + .3f * Long), "Backfire", Fire, 800.f);
			Trip.Fx()->Splash(FVector(Back.X, Back.Y, At.Z), 1.5f, EFxLook::Heat);
			TripSound::PlayAt(Trip, "StuntBackfire", At);
		}
		Boosting = 0.f; NextRam = 0.f;
	}

	// ---- top speed
	const bool bFast = Speed >= Top * .88f;
	if (bFast && !bAir) Meta.Count("TopSpeedSeconds", Dt);
	if (const int32 L = Meta.Stunt("Slipstream"); L && bFast && (NextWake -= Dt) <= 0.f)
	{
		NextWake = .3f;
		const FVector2f Back = FVector2f(At.X, At.Y) - Front * (By(L, 5.f, 6.f, 7.f) * 100.f);
		int32 HitCount = 0;
		for (FSurfer* S : Trip.Crowd()->Gather(Back, By(L, 480.f, 600.f, 720.f)))
		{
			const FVector2f Side = (S->Flat() - Back).GetSafeNormal() * 450.f;
			Hit(Trip, Meta, *S, By(L, 6.f, 11.f, 19.f), By(L, .1f, .15f, .21f), "Slipstream", FVector(Side.X, Side.Y, 380.));
			++HitCount;
		}
		Trip.Fx()->Puff(FVector(Back.X, Back.Y, At.Z), 260.f, FLinearColor::White, .45f, .3f);
		if (HitCount > 0) TripSound::PlayAt(Trip, "StuntSlipstream", At);
	}
	if (const int32 N = Meta.Souvenir("SpeedTicket"); N && bFast && (Ticket -= Dt) <= 0.f)
	{
		FSurfer* Most = nullptr;
		for (FSurfer* S : Trip.Crowd()->Gather(FVector2f(At.X, At.Y), 4500.f)) if (!S->bDead && (!Most || S->Health > Most->Health)) Most = S;
		if (Most)
		{
			Ticket = 3.f;
			Trip.Crowd()->Hurt(*Most, Most->MaxHealth * (Most->Info->bBoss ? .008f + .004f * N : .1f * N), { INDEX_NONE, "SpeedTicket" });
			Trip.Fx()->Burst(Most->Pos + FVector(0, 0, 220), 6, .8f, FLinearColor::White, Pink);
			TripSound::PlayAt(Trip, "StuntSpeedTicket", Most->Pos);
		}
	}

	// ---- ramming in a row
	SinceRam += Dt;
	const int32 Rammed = Trip.News.Rammed - RammedWas;
	RammedWas = Trip.News.Rammed;
	if (Rammed > 0) { SinceRam = 0.f; Meta.Count("Rammed", float(Rammed)); if (B.bBoosting) Meta.Count("BoostRammed", float(Rammed)); }
	if (const int32 L = Meta.Stunt("Snowball"))
	{
		if (Rammed > 0) Snow = FMath::Min(Snow + Rammed / By(L, 22.f, 17.f, 12.f), By(L, .6f, .8f, 1.f));
		else if (SinceRam > By(L, 2.5f, 3.2f, 4.f)) Snow = FMath::Max(0.f, Snow - Dt * .4f);
	}
	else Snow = 0.f;

	// ---- in the air
	if (bAir)
	{
		Meta.Count("AirSeconds", Dt);
		if (const int32 L = Meta.Stunt("FlipBombs"))
		{
			const float Half = FMath::FloorToFloat(FMath::Abs(B.AirFlips) * 2.f + .15f);
			for (; HalfFlips < Half; HalfFlips += 1.f)
			{
				const int32 Drops = 3 + L + Trip.Arms()->Power().ExtraCount;
				TArray<FSurfer*> Below = Trip.Crowd()->Gather(FVector2f(At.X, At.Y), By(L, 1500.f, 1800.f, 2200.f));
				TripSound::PlayAt(Trip, "StuntFlipThrow", At);
				for (int32 i = 0; i < Drops; ++i)
				{
					FBomb Bomb; Bomb.Level = L; Bomb.Left = .45f + .07f * i;
					const float A = Trip.Dice.FRand() * 2.f * UE_PI, R = 400.f + 700.f * Trip.Dice.FRand();
					Bomb.At = Below.Num() ? Below[Trip.Dice.RandHelper(Below.Num())]->Pos : FVector(At.X + R * FMath::Cos(A), At.Y + R * FMath::Sin(A), 0.);
					Bomb.At.Z = Trip.FloorAt(FVector2f(Bomb.At.X, Bomb.At.Y));
					FFxShot Shot; Shot.From = At; Shot.To = Bomb.At; Shot.Flight = Bomb.Left; Shot.Arch = 120.f; Shot.Size = 90.f;
					Trip.Fx()->Throw(Shot);
					Bombs.Add(Bomb);
				}
			}
		}
	}
	else HalfFlips = 0.f;
	for (int32 i = Bombs.Num() - 1; i >= 0; --i)
	{
		if ((Bombs[i].Left -= Dt) > 0.f) continue;
		const FBomb Bomb = Bombs[i];
		Bombs.RemoveAtSwap(i);
		Bang(Trip, Meta, Bomb.At, By(Bomb.Level, 4.2f, 5.f, 6.f), By(Bomb.Level, 26.f, 46.f, 80.f), By(Bomb.Level, .3f, .42f, .55f), "FlipBombs", Water, 520.f);
		TripSound::PlayAt(Trip, "StuntFlipBomb", Bomb.At);
	}
	SinceHop += Dt * (bAir ? 0.f : 1.f);
	if (SinceHop > 2.6f) { Hops = 0; HopDamage = FMath::Max(0.f, HopDamage - Dt * .5f); }

	WatchCircle(Trip, Meta, Dt);
	WatchShaves(Trip, Meta, Dt);

	// ---- souvenirs that work by themselves
	const float Lost = HealthWas - Trip.CarHealth();
	HealthWas = Trip.CarHealth();
	Cushion -= Dt;
	if (const int32 N = Meta.Souvenir("WhoopeeCushion"); N && Lost > .5f && Cushion <= 0.f)
	{
		Cushion = 2.5f;
		Bang(Trip, Meta, At, 7.f + N, 20.f * N, FMath::Min(.25f + .15f * N, .8f), "WhoopeeCushion", Pink, 950.f);
		TripSound::PlayAt(Trip, "StuntWhoopee", At);
	}
	if (const int32 N = Meta.Souvenir("SnowGlobe"); N && (Globe -= Dt) <= 0.f)
	{
		Globe = FMath::Max(20.f - 3.f * (N - 1), 8.f);
		const double Until = Trip.Crowd()->Clock() + 2.2 + .4 * N;
		for (FSurfer* S : Trip.Crowd()->Gather(FVector2f(At.X, At.Y), 1500.f + 150.f * N))
			if (!S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Until); S->StopClip = ESurferClip::Cheer; }
		Trip.Fx()->Ring(At, 1500.f + 150.f * N, Ice, .6f);
		Trip.Fx()->Splash(At, 1.6f, EFxLook::Snow);
		TripSound::PlayAt(Trip, "StuntSnowGlobe", At);
	}
	if (const int32 N = Meta.Souvenir("VacuumCleaner"); N && (Vacuum -= Dt) <= 0.f)
	{
		Vacuum = FMath::Max(25.f - 4.f * (N - 1), 8.f);
		for (FXpDrop& D : Trip.Drops) if (D.Fly < 0.f) { D.Fly = 0.f; D.FlyFrom = D.At; D.Pace = 2.f; }
		TripSound::Play2D(Trip, "StuntVacuum");
	}
	if (Meta.Rule("FreeParking") && Speed < 2.f && !bAir) Trip.HealCar(Trip.CarMax() * .09f * Dt);
	if (const float Regen = Meta.Sum("Regen"); Regen > 0.f) Trip.HealCar(Regen * Dt);
	if (Trip.CarHealth() < Trip.CarMax() * .22f && Meta.UseUp("SecondSpare"))
	{
		Trip.HealCar(Trip.CarMax() * .6f);
		Bang(Trip, Meta, At, 16.f, 60.f, .8f, "SecondSpare", Dust, 1100.f);
		Trip.Say(TEXT("Phew! That was your second spare tire"), true);
		TripSound::Play2D(Trip, "StuntSecondSpare");
	}
}

void FTripStunts::WatchCircle(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	ABuggyPawn& Car = *Trip.Car();
	const float Yaw = float(Car.GetActorRotation().Yaw), Turn = FMath::UnwindDegrees(Yaw - LastYaw);
	LastYaw = Yaw;
	const FBuggyState& B = Car.GetState();
	const float Sum = Round.Num() ? Round.Last().Turned : 0.f;
	Straight = FMath::Abs(Turn) < 35.f * Dt ? Straight + Dt : 0.f;
	if (B.GroundedWheels == 0 || Straight > .5f || Turn * Sum < -1.f || FMath::Abs(Turn) > 40.f) { Round.Reset(); Circle = 0.f; return; }
	const FVector P = Car.GetActorLocation();
	Round.Add({ FVector2f(P.X, P.Y), Sum + Turn });
	// Only the last full turn counts, so a long bend before the circle doesn't make it lopsided.
	int32 First = 0;
	while (First < Round.Num() - 1 && FMath::Abs(Round.Last().Turned - Round[First + 1].Turned) >= 345.f) ++First;
	if (First) Round.RemoveAt(0, First, EAllowShrinking::No);
	const float Done = FMath::Abs(Round.Last().Turned - Round[0].Turned);
	Circle = FMath::Min(Done / 345.f, 1.f);
	if (Done < 345.f) return;
	FVector2f Middle = FVector2f::ZeroVector;
	for (const FSpot& S : Round) Middle += S.At / float(Round.Num());
	float R = 0.f;
	for (const FSpot& S : Round) R += FVector2f::Distance(S.At, Middle) / float(Round.Num());
	Round.Reset(); Circle = 0.f;
	if (R > 3200.f) return;
	Meta.Count("Doughnuts", 1.f);
	if (const int32 L = Meta.Stunt("Doughnut"))
	{
		const FVector C(Middle.X, Middle.Y, Trip.FloorAt(Middle) + 40.f);
		Bang(Trip, Meta, C, R * .01f + By(L, 5.5f, 7.f, 9.f), By(L, 70.f, 130.f, 220.f), By(L, .45f, .6f, .8f), "Doughnut", Dust, 1000.f);
		Trip.Fx()->Burst(C, 14, 1.4f, Dust, Pink);
		TripSound::PlayAt(Trip, "StuntDoughnut", C);
	}
}

void FTripStunts::WatchShaves(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	ABuggyPawn& Car = *Trip.Car();
	const int32 L = Meta.Stunt("CloseShave");
	ShavesNeeded = L ? int32(By(L, 14.f, 11.f, 8.f)) : 0;
	const FBuggyState& B = Car.GetState();
	if (B.Velocity.SizeSquared2D() < 1000. * 1000. || B.GroundedWheels == 0) return;
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y), Way = FVector2f(B.Velocity.X, B.Velocity.Y).GetSafeNormal(), Box = Car.Model().Box * Car.GetSize();
	const double Now = Trip.Crowd()->Clock();
	int32 New = 0;
	Trip.Crowd()->Near(C, Box.Y + 420.f, [&](const FSurfer& S)
	{
		const FVector2f To = S.Flat() - C;
		const float Ahead = FVector2f::DotProduct(To, Way), Side = FMath::Abs(To.X * -Way.Y + To.Y * Way.X);
		// They count once they're beside the car or just behind it, so nobody counts who gets rammed a moment later.
		if (Ahead > 20.f || Ahead < -260.f || Side < Box.Y + 45.f || Side > Box.Y + 330.f || Now < S.RammedUntil || Passed.Contains(S.Id)) return;
		Passed.Add(S.Id, 4.f); ++New;
	});
	if (!New) return;
	Meta.Count("Shaves", float(New));
	if (!L) return;
	Shaves += New;
	Car.AddBoost(.006f * New * L);
	if (Shaves < ShavesNeeded) return;
	Shaves = 0;
	Bang(Trip, Meta, At, By(L, 9.f, 11.f, 13.f), By(L, 30.f, 55.f, 95.f), By(L, .35f, .48f, .62f), "CloseShave", FLinearColor(.95f, 1.f, .55f), 850.f);
	TripSound::PlayAt(Trip, "StuntCloseShave", At);
}

void FTripStunts::Landed(ARoadTrip& Trip, FTripMeta& Meta, const FBuggyLanding& Touch)
{
	Meta.Best("BestAir", Touch.AirTime);
	if (!Touch.bClean) { Hops = 0; HopDamage = 0.f; return; }
	const int32 Flips = FMath::FloorToInt(FMath::Abs(Touch.Flips) + .3f);
	if (Flips) { Meta.Count("Flips", float(Flips)); Meta.Best("BestFlips", float(Flips)); }
	if (Touch.AirTime < .3f) return;
	Hops = SinceHop <= 2.6f ? Hops + 1 : 1;
	SinceHop = 0.f;
	Meta.Best("BestHops", float(Hops));
	if (const int32 L = Meta.Stunt("BunnyHop"))
	{
		HopDamage = FMath::Min(HopDamage + By(L, .16f, .24f, .34f), By(L, .8f, 1.4f, 2.2f));
		// The hop itself also shakes whoever stands close.
		Bang(Trip, Meta, Trip.Car()->GetActorLocation(), By(L, 5.f, 6.f, 7.f), By(L, 12.f, 22.f, 38.f), By(L, .18f, .25f, .34f), "BunnyHop", Dust, 500.f);
		TripSound::PlayAt(Trip, "StuntBunnyHop", Trip.Car()->GetActorLocation(), 1.f, 1.f + .06f * FMath::Min(Hops, 6));
		Trip.Car()->AddBoost(.05f * L);
	}
}
