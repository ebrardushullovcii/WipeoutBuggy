// More souvenirs and rules that do something you can see. Ten of the souvenirs are strong and have a price, ten are only good, and eight rules come from bosses.
// A new one needs a function in FTripCurios2, a line in its table, a row in data/trip_cards.csv, a challenge in data/trip_goals.csv and a picture.
#include "TripCurios2.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "FxField.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripSigns.h"
#include "TunePanel.h"

namespace
{
	const FLinearColor Honey(1.f, .72f, .08f), Royal(1.f, .82f, .15f), Blaze(1.f, .42f, .05f), Cherry(1.f, .3f, .4f), Deep(.16f, .36f, .62f), Glassy(.7f, .95f, 1.f), Fuel(.75f, .35f, 1.f), Loud(1.f, .55f, .2f), Night(.1f, .06f, .2f),
		Tin(.72f, .78f, .84f), Clown(1.f, .3f, .65f), Wet(.25f, .72f, 1.f), Cone(1.f, .45f, .1f), Brass(1.f, .76f, .28f), Cookie(.95f, .75f, .42f), Mint(.35f, 1.f, .6f), Bone(.95f, .93f, .86f), CurioStopRed(1.f, .12f, .1f), Go(.2f, 1.f, .35f), Asphalt(.05f, .05f, .07f), Wind(.85f, .95f, 1.f);

	FVector Floor(const ARoadTrip& Trip, const FVector2f& P, float Up = 30.f) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); }
	FVector2f Beside(const FVector2f& W) { return FVector2f(-W.Y, W.X); }
	FVector2f Toward(float Radians) { return FVector2f(FMath::Cos(Radians), FMath::Sin(Radians)); }
	/** Too heavy to fall over or into something. */
	bool Big(const FSurfer& S) { return S.Info->bBoss || S.Info->PushTaken < .4f; }
}

struct FTripCurios2 : FTripExtra
{
	struct FSpot { FVector2f At = FVector2f::ZeroVector; float Age = 0.f; int32 Uses = 0; };
	/** What one of them remembers. All of it is saved with the trip, so a new one needs nothing for that. What the numbers are is up to each. */
	struct FHas
	{
		float T = 0.f, A = 0.f, B = 0.f;
		int32 N = 0;
		FVector2f At = FVector2f::ZeroVector, Way = FVector2f::ZeroVector;
		TArray<FSpot> Spots;
		/** Not saved. */
		TSet<int32> Had;
		float Look = 0.f;
	};
	/** Everything one of them may need in a step. */
	struct FNow
	{
		ARoadTrip& Trip; const FTripMoves& M; float Dt;
		ABuggyPawn& Car; ACrowd& Crowd; AFxField& Fx; FTripMeta& Meta;
		FVector At; FVector2f C, Way; double Clock;
		FName Who; int32 Many; FHas& X;
	};
	using FDo = void (FTripCurios2::*)(FNow&);
	struct FLine { FName Name; FDo Do; bool bRule; };
	static const TArray<FLine>& Table();

	TMap<FName, FHas> Has;
	FTripMoves Did;
	FTripPush Push;
	FRandomStream Dice;
	FName CallOf;
	FString Call;
	FLinearColor CallColor = Royal;
	float CallLeft = 0.f, Sign = 0.f;
	/** The stats as they were added up last. */
	TMap<FName, float> Puts;

	virtual FName Name() const override { return "Curios2"; }

	// ---------------------------------------------------------------- what they share

	/** More copies help, but less and less: 1, 1.5, 2, and never more than 3. */
	static float Strong(const FNow& N) { return FMath::Min(1.f + .5f * (N.Many - 1), 3.f); }
	/** True once every so many seconds. */
	static bool Every(FNow& N, float& T, float Seconds) { if ((T += N.Dt * TripCurios2::Pace) < Seconds) return false; T = 0.f; return true; }
	void Hit(FNow& N, FSurfer& S, float Flat, float Share, const FVector& Kick = FVector::ZeroVector)
	{
		const float P = Strong(N) * TripCurios2::Power;
		if (P > 0.f) N.Meta.Stunts.Hit(N.Trip, N.Meta, S, Flat * P, Share * P, N.Who, Kick);
	}
	int32 Bang(FNow& N, const FVector2f& At, float Metres, float Flat, float Share, const FLinearColor& Color, float Throw = 800.f)
	{
		const float P = Strong(N) * TripCurios2::Power;
		return P > 0.f ? N.Meta.Stunts.Bang(N.Trip, N.Meta, Floor(N.Trip, At, 40.f), Metres, Flat * P, Share * P, N.Who, Color, Throw) : 0;
	}
	FTripPush::FRoll& Roll(FNow& N, const FVector2f& From, const FVector2f& Way, float Pace, float Seconds, float Wide, float Flat, float Share, const FLinearColor& Color)
	{
		const float P = Strong(N) * TripCurios2::Power;
		FTripPush::FRoll R;
		R.Of = N.Who; R.At = From; R.Way = Way; R.Pace = Pace; R.Left = Seconds; R.Wide = Wide; R.Flat = Flat * P; R.Share = Share * P; R.Color = Color;
		return Push.Rolls.Add_GetRef(R);
	}
	FTripPush::FLater& Later(FNow& N, const FVector2f& At, float Wait, float Metres, float Flat, float Share, const FLinearColor& Color)
	{
		const float P = Strong(N) * TripCurios2::Power;
		FTripPush::FLater L;
		L.Of = N.Who; L.At = At; L.Wait = Wait; L.Metres = Metres; L.Flat = Flat * P; L.Share = Share * P; L.Color = Color;
		return Push.Laters.Add_GetRef(L);
	}
	void Done(FNow& N, const TCHAR* Line = nullptr, const FLinearColor& Color = Royal)
	{
		++TripCurios2::Went.FindOrAdd(N.Who);
		if (!Line || (CallLeft > 1.2f && CallOf != N.Who)) return;
		Call = Line; CallOf = N.Who; CallColor = Color; CallLeft = 2.4f;
	}
	/** The bad side. It hurts, but it never ends a trip. */
	void Costs(FNow& N, float Share, const TCHAR* Line = nullptr)
	{
		++TripCurios2::Bad.FindOrAdd(N.Who);
		const float Most = N.Trip.CarHealth() - N.Trip.CarMax() * .05f, Want = Share * TripCurios2::Price * N.Trip.CarMax() / FMath::Max(N.Trip.Journey.Level.Hits, .1f);
		if (Most > 0.f && Want > 0.f) N.Trip.HurtCar(FMath::Min(Want, Most * .5f / FMath::Max(N.Trip.Journey.Level.Hits, .1f)), N.Who.ToString());
		if (Line) { Call = Line; CallOf = N.Who; CallColor = CurioStopRed; CallLeft = 2.4f; }
	}
	static void Stun(FNow& N, FSurfer& S, float Seconds, ESurferClip Clip)
	{
		if (S.bDead || S.Info->bBoss) return;
		S.StopUntil = FMath::Max(S.StopUntil, N.Clock + Seconds); S.StopClip = Clip;
	}
	static bool Met(const FNow& N, const FVector2f& P, float Radius) { return !N.M.bAir && FVector2f::DistSquared(P, N.C) < Radius * Radius; }

	// ---------------------------------------------------------------- strong, with a price

	void WaspNest(FNow& N)
	{
		FHas& X = N.X;
		X.A = FMath::Max(X.A - N.Dt, 0.f); X.B = FMath::Max(X.B - N.Dt, 0.f); X.Look += N.Dt;
		for (int32 i = 0; i < 2; ++i)
		{
			const float Turn = X.Look * (5.f + i * 1.7f) + i * 2.6f;
			const FVector2f P = N.C + Toward(Turn) * (420.f + 260.f * FMath::Sin(X.Look * 3.1f + i * 2.f));
			N.Fx.Puff(Floor(N.Trip, P, 130.f + 60.f * FMath::Sin(X.Look * 7.f + i)), 42.f, i ? Honey : Asphalt, .22f, .95f);
		}
		if (N.M.Hurt > .01f && X.B <= 0.f) { X.B = 3.f; X.A = 5.f; N.Trip.Noise("MiceAll", N.At, .8f, 1.5f); Costs(N, .015f, TEXT("The wasps are angry!")); }
		if (!Every(N, X.T, X.A > 0.f ? .4f : .8f)) return;
		int32 Left = 5 + N.Many;
		for (FSurfer* S : N.Crowd.Gather(N.C, 1300.f))
		{
			if (S->bDead) continue;
			Hit(N, *S, 12.f, .13f);
			N.Fx.Puff(S->Pos + FVector(0, 0, 120), 60.f, Honey, .25f, .9f);
			if (--Left <= 0) break;
		}
		if (Left < 5 + N.Many) Done(N);
	}

	void PaperCrown(FNow& N)
	{
		if (!Every(N, N.X.T, 12.f)) return;
		const float Wide = 1500.f + 200.f * N.Many;
		int32 Bows = 0;
		for (FSurfer* S : N.Crowd.Gather(N.C, Wide)) if (!S->bDead && !S->Info->bBoss) { Stun(N, *S, 3.f, ESurferClip::Cheer); ++Bows; }
		N.Fx.Ring(N.At, Wide, Royal, .7f);
		N.Fx.Confetti(N.At + FVector(0, 0, 220), 26);
		N.Trip.Noise("TripCheer", N.At, .8f);
		if (Bows >= 8) N.Meta.Money.Burst(N.Trip, N.At, FMath::Min(1 + Bows / 20, 4), 6.f);
		Done(N, TEXT("All hail the driver!"), Royal);
	}

	void GooseInTheBack(FNow& N)
	{
		if (!Every(N, N.X.T, 8.f)) return;
		const float P = Strong(N) * TripCurios2::Power;
		N.Meta.Stunts.Lane(N.Trip, N.Meta, N.C, N.Way, 2300.f, 620.f, 34.f * P, .34f * P, N.Who, 950.f);
		for (int32 i = 1; i <= 4; ++i) N.Fx.Ring(Floor(N.Trip, N.C + N.Way * (520.f * i), 90.f), 200.f + 110.f * i, i % 2 ? Bone : Loud, .25f + .07f * i);
		N.Trip.Noise("GooseHonk", N.At, 1.f);
		if (++N.X.N % 3 == 0) { N.Trip.Noise("ClamBite", N.At, .9f); Costs(N, .03f, TEXT("The goose bites you!")); }
		Done(N, TEXT("Honk!"), Bone);
	}

	void FireworkCrate(FNow& N)
	{
		FHas& X = N.X;
		X.N = FMath::Min(X.N + N.M.Kills, 400); X.T = FMath::Max(X.T - N.Dt * TripCurios2::Pace, 0.f);
		if (X.A > 0.f)
		{
			N.Fx.WarningDisc(Floor(N.Trip, X.At, 20.f), 560.f, CurioStopRed, .8f);
			if ((X.A -= N.Dt) <= 0.f)
			{
				const bool bHome = FVector2f::Distance(X.At, N.C) < 560.f;
				Bang(N, X.At, 6.f, 40.f, .4f, CurioStopRed);
				N.Fx.Burst(Floor(N.Trip, X.At, 100.f), 20, 1.3f, CurioStopRed, Royal, 1.f);
				N.Trip.Noise("DecoyRocketLand", Floor(N.Trip, X.At), 1.f);
				if (bHome) Costs(N, .07f, TEXT("That one was yours!"));
			}
		}
		if (X.N < 200 || X.T > 0.f) return;
		X.N = 0; X.T = 6.f;
		const TArray<FSurfer*> Near = N.Crowd.Gather(N.C + N.Way * 900.f, 2600.f);
		const FLinearColor Colors[] = { Cherry, Royal, Mint, Wet, Fuel };
		for (int32 i = 0; i < 5 + 2 * FMath::Min(N.Many - 1, 3); ++i)
		{
			const FVector2f To = Near.Num() ? Near[Dice.RandRange(0, Near.Num() - 1)]->Flat() : N.C + Toward(Dice.FRand() * UE_TWO_PI) * 1400.f;
			FTripPush::FLater& L = Later(N, To, .6f + .17f * i, 6.5f, 38.f, .4f, Colors[i % 5]);
			L.bFalls = true; L.Look = EFxLook::Heat; L.Sound = "DecoyFireworks";
			N.Fx.LightBeam(N.At + FVector(0, 0, 120), N.At + FVector(Dice.FRandRange(-400.f, 400.f), Dice.FRandRange(-400.f, 400.f), 1500.f), 22.f, Colors[i % 5], 2.f);
		}
		X.At = N.C + N.Way * FMath::Min(N.M.Speed * 130.f, 5200.f); X.A = 1.5f; // where the car will be if nobody steers
		N.Trip.Noise("DecoyRocket", N.At, 1.f);
		Done(N, TEXT("Fireworks! Watch the red spot"), Blaze);
	}

	void SundaeDash(FNow& N)
	{
		FHas& X = N.X;
		const int32 Chests = FMath::RoundToInt(N.Meta.Counts().FindRef("Chests"));
		if (!X.N || Chests + 1 > X.N)
		{
			if (X.N || X.A <= 0.f) { N.Fx.Burst(N.At + FVector(0, 0, 160), 16, 1.f, Cherry, Bone, .6f); N.Trip.Noise("ScoopLands", N.At, .9f); Done(N, TEXT("A fresh sundae!"), Cherry); }
			X.N = Chests + 1; X.A = 1.f; X.B = 0.f;
		}
		X.A = FMath::Max(X.A - N.Dt / 60.f, 0.f);
		if (X.A <= 0.f && X.B == 0.f) { X.B = 1.f; ++TripCurios2::Bad.FindOrAdd(N.Who); N.Fx.Splash(N.At, .8f, EFxLook::Snow); Call = TEXT("The sundae has melted"); CallOf = N.Who; CallColor = CurioStopRed; CallLeft = 2.4f; }
		if (Every(N, X.T, .25f)) N.Fx.Puff(N.At + FVector(0, 0, 150), 40.f + 70.f * X.A, X.A > .3f ? Cherry : Bone, .4f, .7f);
	}

	void PawnShark(FNow& N)
	{
		FHas& X = N.X;
		X.Look += N.Dt;
		const float Turn = X.Look * 1.9f;
		const FVector2f Fin = N.C + Toward(Turn) * 900.f;
		N.Fx.Band(Floor(N.Trip, Fin - Beside(Toward(Turn)) * 220.f, 26.f), Floor(N.Trip, Fin, 26.f), FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.), 120.f, Wet, .5f);
		N.Fx.LightBeam(Floor(N.Trip, Fin, 0.f), Floor(N.Trip, Fin, 190.f), 62.f, Deep, .2f, .9f);
		if (Every(N, X.T, 2.2f) && N.Crowd.Gather(Fin, 480.f).Num())
		{
			Bang(N, Fin, 4.6f, 46.f, .46f, Deep, 700.f);
			N.Fx.Splash(Floor(N.Trip, Fin), 1.1f);
			N.Trip.Noise("ClamSnap", Floor(N.Trip, Fin), .8f);
			Done(N);
		}
		if ((X.A += N.Dt) < 60.f) return;
		X.A = 0.f;
		float& Purse = N.Meta.Counted.FindOrAdd("Money");
		const float Due = FMath::RoundToFloat(5.f * TripCurios2::Price);
		if (Purse >= Due) { Purse -= Due; N.Trip.Noise("ClamPay", N.At, .8f); N.Fx.Burst(N.At + FVector(0, 0, 140), 8, .9f, Royal, Royal, .6f); Done(N, TEXT("The shark takes his rate"), Wet); ++TripCurios2::Bad.FindOrAdd(N.Who); }
		else { N.Trip.Noise("ClamBite", N.At, 1.f); Costs(N, .1f, TEXT("No money? The shark bites!")); }
	}

	void GlassDuck(FNow& N)
	{
		FHas& X = N.X;
		if (X.A > 0.f)
		{
			if ((X.A -= N.Dt) <= 0.f) { X.A = 0.f; N.Trip.Noise("RepairDone", N.At, .8f, 1.3f); N.Fx.Ring(N.At, 500.f, Glassy, .5f); Done(N, TEXT("The duck is whole again"), Glassy); }
			return;
		}
		if (Every(N, X.T, .5f)) N.Fx.Puff(N.At + FVector(0, 0, 190), 70.f, Glassy, .5f, .5f, .8f);
		if (N.M.Hurt < .015f) return;
		X.A = 18.f;
		++TripCurios2::Bad.FindOrAdd(N.Who);
		Bang(N, N.C, 12.f, 55.f, .55f, Glassy, 900.f);
		for (int32 i = 0; i < 12; ++i) { const FVector2f D = Toward(i * UE_TWO_PI / 12.f); N.Fx.LightBeam(N.At + FVector(0, 0, 90), N.At + FVector(D.X * 1100.f, D.Y * 1100.f, 60.f), 14.f, Glassy, 1.5f); }
		N.Fx.Burst(N.At + FVector(0, 0, 130), 26, 1.5f, Glassy, FLinearColor::White, 1.f);
		N.Trip.Noise("IceBurst", N.At, 1.f);
		Done(N, TEXT("The glass duck breaks!"), Glassy);
	}

	void DiscountGas(FNow& N)
	{
		if (!N.M.bBoost || !Every(N, N.X.T, .35f)) { if (!N.M.bBoost) N.X.T = .3f; return; }
		FTripPush::FLater& L = Later(N, N.C - N.Way * 260.f, .45f, 5.6f, 28.f, .28f, Fuel);
		if (++N.X.N % 2) L.Sound = "ChainBoom";
		N.Fx.Puff(Floor(N.Trip, L.At, 60.f), 190.f, Fuel, .45f, .8f);
		Costs(N, .003f);
		Done(N, TEXT("It runs on something"), Fuel);
	}

	void Megaphone(FNow& N)
	{
		if (!Every(N, N.X.T, 10.f)) return;
		const float P = Strong(N) * TripCurios2::Power, Long = 2600.f + 250.f * N.Many;
		const FVector2f Mid = N.C + N.Way * (Long * .5f);
		N.Meta.Stunts.Lane(N.Trip, N.Meta, N.C, N.Way, Long, 800.f, 18.f * P, .18f * P, N.Who, 260.f);
		for (FSurfer* S : N.Crowd.Gather(Mid, Long * .6f)) if (FVector2f::DotProduct(S->Flat() - N.C, N.Way) > 0.f) Stun(N, *S, 2.8f, ESurferClip::Loud);
		for (int32 i = 1; i <= 5; ++i) N.Fx.Ring(Floor(N.Trip, N.C + N.Way * (Long * .18f * i), 60.f), 180.f * i, Loud, .2f + .08f * i);
		N.Trip.Noise("SpeakerLoud", N.At, 1.f);
		Done(N, TEXT("MOVE!"), Loud);
	}

	void BlackCat(FNow& N)
	{
		FHas& X = N.X;
		if (X.A <= 0.f)
		{
			if (N.M.bAir || N.M.Speed < 6.f || !Every(N, X.T, 22.f)) return;
			X.At = N.C + N.Way * 4200.f; X.Way = N.Way; X.A = 7.f; X.N = Dice.FRand() < .5f ? -1 : 1;
			N.Trip.Noise("CatCough", N.At, .9f, 1.2f);
			Call = TEXT("A black cat! Drive around its path"); CallOf = N.Who; CallColor = Fuel; CallLeft = 3.f;
			return;
		}
		constexpr float Half = 1300.f;
		const FVector2f Side = Beside(X.Way) * float(X.N);
		const float Walked = FMath::Clamp((7.f - X.A) / 1.6f, 0.f, 1.f);
		const FVector2f From = X.At - Side * Half, Cat = From + Side * (2.f * Half * Walked);
		N.Fx.Band(Floor(N.Trip, From, 24.f), Floor(N.Trip, Cat, 24.f), FVector(X.Way.X, X.Way.Y, 0.), 130.f, Night, .85f);
		N.Fx.Puff(Floor(N.Trip, Cat, 45.f), 95.f, Night, .12f, 1.f);
		const FVector2f Rel = N.C - X.At;
		const float Past = FVector2f::DotProduct(Rel, X.Way), Off = FMath::Abs(FVector2f::DotProduct(Rel, Side));
		if (Past < 0.f && (X.A -= N.Dt) > 0.f) return;
		const bool bCrossed = Past >= 0.f && Off < Half && !N.M.bAir;
		X.A = 0.f; X.T = 0.f;
		if (bCrossed) { N.Trip.Noise("CatHairball", N.At, 1.f); N.Fx.Burst(N.At + FVector(0, 0, 100), 14, 1.f, Night, Fuel, .5f); Costs(N, .06f, TEXT("Bad luck!")); return; }
		for (FSurfer* S : N.Crowd.Gather(N.C, 1900.f)) if (!S->bDead && !Big(*S)) { const FVector2f D = (S->Flat() - N.C).GetSafeNormal(); N.Crowd.KnockDown(*S, FVector(D.X * 500.f, D.Y * 500.f, 380.f)); }
		Bang(N, N.C, 19.f, 48.f, .5f, Fuel, 500.f);
		N.Trip.Noise("PianoHighNote", N.At, .9f);
		Done(N, TEXT("Lucky! Everybody else trips"), Fuel);
	}

	// ---------------------------------------------------------------- only good

	void TinCans(FNow& N)
	{
		FHas& X = N.X;
		const float Bend = X.Way.IsNearlyZero() ? 0.f : FMath::Abs(X.Way.X * N.Way.Y - X.Way.Y * N.Way.X) / N.Dt;
		X.Way = N.Way; X.A = FMath::Lerp(X.A, Bend, FMath::Min(N.Dt * 8.f, 1.f)); X.T = FMath::Max(X.T - N.Dt * TripCurios2::Pace, 0.f); X.Look += N.Dt;
		const FVector2f Tail = N.C - N.Way * 330.f + Beside(N.Way) * (110.f * FMath::Sin(X.Look * 9.f));
		N.Fx.Puff(Floor(N.Trip, Tail, 35.f), 48.f, Tin, .1f, 1.f);
		if (X.T > 0.f || N.M.bAir || N.M.Speed < 8.f || X.A < 1.1f) return;
		X.T = 1.3f;
		Bang(N, N.C - N.Way * 420.f, 6.f, 26.f, .26f, Tin, 900.f);
		N.Fx.Burst(Floor(N.Trip, Tail, 60.f), 9, 1.f, Tin, Cherry, .3f);
		N.Trip.Noise("StrikePin", N.At, .7f, 1.3f);
		Done(N);
	}

	void JackInTheBox(FNow& N)
	{
		if (!Every(N, N.X.T, 12.f)) return;
		const FVector2f P = N.C + N.Way * 750.f;
		for (FSurfer* S : N.Crowd.Gather(P, 720.f)) if (!S->bDead && !Big(*S)) N.Crowd.KnockDown(*S, FVector(N.Way.X * 300.f, N.Way.Y * 300.f, 1700.f));
		Bang(N, P, 7.2f, 38.f, .38f, Clown, 500.f);
		N.Fx.LightBeam(Floor(N.Trip, P, 0.f), Floor(N.Trip, P, 620.f), 90.f, Clown, .8f);
		N.Fx.Confetti(Floor(N.Trip, P, 520.f), 22);
		N.Trip.Noise("CastleBoing", N.At, 1.f);
		Done(N, TEXT("Boing!"), Clown);
	}

	void LawnSprinkler(FNow& N)
	{
		FHas& X = N.X;
		X.A = FMath::Fmod(X.A + N.Dt * 2.6f, UE_TWO_PI);
		const FVector2f D = Toward(X.A);
		N.Fx.Beam(N.At + FVector(0, 0, 110), N.At + FVector(D.X * 1150.f, D.Y * 1150.f, 20.f), 34.f, Wet, .3f);
		if (!Every(N, X.T, .2f)) return;
		const float P = Strong(N) * TripCurios2::Power;
		const int32 Soaked = N.Meta.Stunts.Lane(N.Trip, N.Meta, N.C, D, 1150.f, 260.f, 10.f * P, .09f * P, N.Who, 220.f);
		for (FSurfer* S : N.Crowd.Gather(N.C + D * 800.f, 420.f)) S->WetUntil = FMath::Max(S->WetUntil, N.Clock + 3.);
		if (Soaked) { N.Fx.Splash(Floor(N.Trip, N.C + D * 1050.f), .5f); Done(N); }
	}

	void TrafficCone(FNow& N)
	{
		FHas& X = N.X;
		if (!N.M.bAir && N.M.Speed > 4.f && Every(N, X.T, 5.f))
		{
			if (X.Spots.Num() >= 6 + 2 * N.Many) X.Spots.RemoveAt(0);
			X.Spots.Add({ N.C - N.Way * 380.f });
			N.Trip.Noise("LootDrop", N.At, .5f, 1.4f);
		}
		for (int32 i = X.Spots.Num() - 1; i >= 0; --i)
		{
			FSpot& S = X.Spots[i];
			S.Age += N.Dt;
			const FVector P = Floor(N.Trip, S.At, 0.f);
			N.Fx.LightBeam(P, P + FVector(0, 0, 110), 46.f, Cone, .5f, .95f); N.Fx.Disc(P + FVector(0, 0, 16), 90.f, Cone, .8f);
			if (S.Age > 1.2f && Met(N, S.At, 300.f))
			{
				Roll(N, S.At, N.Way, 4200.f, .9f, 260.f, 42.f, .42f, Cone);
				N.Trip.Noise("BallThrow", P, 1.f); Done(N, TEXT("Cone away!"), Cone);
				X.Spots.RemoveAt(i); continue;
			}
			int32 Fell = 0;
			for (FSurfer* V : N.Crowd.Gather(S.At, 150.f))
			{
				if (V->bDead || Big(*V) || V->Mood == ESurferMood::Fly) continue;
				N.Crowd.KnockDown(*V, FVector(V->Vel.X, V->Vel.Y, 300.f)); Hit(N, *V, 20.f, .22f);
				if (++Fell >= 2) break;
			}
			if (Fell) { S.Uses += Fell; Done(N); }
			if (S.Uses >= 8 || S.Age > 60.f || FVector2f::Distance(S.At, N.C) > 12000.f) X.Spots.RemoveAt(i);
		}
	}

	void HulaHoop(FNow& N)
	{
		FHas& X = N.X;
		if (N.M.bClean && N.M.Air > .45f) { X.A = FMath::Min(X.A + 4.f + 2.f * FMath::Min(N.M.Air, 3.f), 12.f); N.Trip.Noise("BumperBoing", N.At, .9f); Done(N, TEXT("Hula hoop!"), Mint); }
		if (X.A <= 0.f) return;
		X.A -= N.Dt; X.Look += N.Dt;
		const float Wide = 620.f + 130.f * FMath::Sin(X.Look * 6.f) + 60.f * N.Many;
		if (Every(N, X.T, .22f))
		{
			N.Fx.Ring(N.At + FVector(0, 0, 50), Wide, int32(X.Look * 4.f) % 2 ? Mint : Clown, .3f);
			for (FSurfer* S : N.Crowd.Gather(N.C, Wide + 120.f)) { const FVector2f D = S->Flat() - N.C; if (D.Size() > Wide - 330.f) { const FVector2f Out = D.GetSafeNormal() * 500.f; Hit(N, *S, 13.f, .13f, FVector(Out.X, Out.Y, 260.f)); } }
		}
	}

	void Tuba(FNow& N)
	{
		FHas& X = N.X;
		X.A = N.M.Hurt > .01f ? 0.f : FMath::Min(X.A + N.Dt, 30.f);
		if (!Every(N, X.T, 9.f)) return;
		const float Lungs = X.A / 30.f;
		const FVector2f P = N.C + N.Way * 300.f;
		Bang(N, P, 6.f + 10.f * Lungs, 22.f + 40.f * Lungs, .2f + .35f * Lungs, Brass, 600.f + 500.f * Lungs);
		for (int32 i = 1; i <= 3; ++i) N.Fx.Ring(Floor(N.Trip, P, 40.f + 40.f * i), (200.f + 330.f * Lungs) * i, Brass, .2f + .1f * i);
		N.Trip.Noise("LunchHorn", N.At, .6f + .4f * Lungs, 1.1f - .5f * Lungs);
		Done(N, Lungs > .9f ? TEXT("TOOOOT!") : nullptr, Brass);
	}

	void FortuneCookie(FNow& N)
	{
		FHas& X = N.X;
		X.N += N.M.Levels; X.T = FMath::Max(X.T - N.Dt, 0.f);
		if (X.N <= 0 || X.T > 0.f) return;
		X.N = 0; X.T = 4.f;
		const float P = Strong(N);
		const int32 Says = Dice.RandRange(0, 5);
		N.Fx.Burst(N.At + FVector(0, 0, 150), 10, .9f, Cookie, Bone, .3f);
		N.Trip.Noise("LunchPaper", N.At, .8f);
		if (Says == 0) { for (int32 i = 0; i < 8; ++i) N.Trip.DropXp(Floor(N.Trip, N.C + Toward(i * UE_TWO_PI / 8.f) * 700.f, 55.f), FMath::Max(N.Trip.Need() * .015f * P, 2.f)); Done(N, TEXT("\"You will meet a star\""), Cookie); }
		else if (Says == 1) { for (FSurfer* S : N.Crowd.Gather(N.C, 1500.f)) if (!S->bDead && !Big(*S)) N.Crowd.KnockDown(*S, FVector(0, 0, 420)); Bang(N, N.C, 15.f, 30.f, .32f, Cookie, 300.f); Done(N, TEXT("\"Somebody will fall for you\""), Cookie); }
		else if (Says == 2) { N.Trip.HealCar(N.Trip.CarMax() * .1f * P); N.Fx.Ring(N.At, 520.f, Mint, .6f); Done(N, TEXT("\"Good health is near\""), Mint); }
		else if (Says == 3) { N.Meta.Money.Burst(N.Trip, N.At, FMath::RoundToInt(4.f * P), 7.f); Done(N, TEXT("\"Small change is coming\""), Royal); }
		else if (Says == 4)
		{
			for (int32 i = 0; i < 5; ++i) { FTripPush::FLater& L = Later(N, N.C + N.Way * 900.f + Toward(Dice.FRand() * UE_TWO_PI) * Dice.FRandRange(200.f, 1500.f), .6f + .2f * i, 6.f, 34.f, .36f, Cookie); L.bFalls = true; L.Sound = "MelonLands"; }
			Done(N, TEXT("\"Look up\""), Cookie);
		}
		else { N.Car.AddBoost(1.f); N.Trip.Arms()->FireNow(); Done(N, TEXT("\"You are in a hurry\""), Blaze); }
	}

	void YoYo(FNow& N)
	{
		FHas& X = N.X;
		constexpr float Out = .5f, Pace = 3200.f;
		if (X.A > 0.f && (X.A -= N.Dt) <= 0.f)
		{
			// Back to where the car is by then.
			const FVector2f Home = N.C + N.Way * (N.M.Speed * 100.f * Out) - X.At;
			Roll(N, X.At, Home.GetSafeNormal(), Home.Size() / Out, Out, 270.f, 26.f, .26f, Clown);
			X.B = Out;
		}
		if (X.A > 0.f || X.B > 0.f)
		{
			X.B = FMath::Max(X.B - N.Dt, 0.f);
			const FTripPush::FRoll* R = Push.Rolls.FindByPredicate([&](const FTripPush::FRoll& Q) { return Q.Of == N.Who; });
			if (R) { N.Fx.LightBeam(N.At + FVector(0, 0, 60), Floor(N.Trip, R->At, 60.f), 7.f, Bone, .6f); N.Fx.Disc(Floor(N.Trip, R->At, 40.f), 200.f, Clown, .8f); }
		}
		if (!Every(N, X.T, 5.f)) return;
		const FVector2f From = N.C + N.Way * 250.f;
		const float Fast = Pace + N.M.Speed * 100.f;
		Roll(N, From, N.Way, Fast, Out, 270.f, 26.f, .26f, Clown);
		X.At = From + N.Way * (Fast * Out); X.A = Out;
		N.Trip.Noise("BoardThrow", N.At, .8f);
		Done(N);
	}

	void WateringCan(FNow& N)
	{
		FHas& X = N.X;
		X.N = FMath::Min(X.N + N.M.Kills, 300); X.T = FMath::Max(X.T - N.Dt * TripCurios2::Pace, 0.f); X.Look += N.Dt;
		if (X.N >= 150 && X.T <= 0.f && X.Spots.Num() < 5)
		{
			X.N = 0; X.T = 8.f;
			X.Spots.Add({ N.C + N.Way * 1800.f + Beside(N.Way) * Dice.FRandRange(-900.f, 900.f) });
			N.Fx.Splash(Floor(N.Trip, X.Spots.Last().At), .8f);
			N.Trip.Noise("BubbleBlow", N.At, .7f);
			Done(N);
		}
		for (int32 i = X.Spots.Num() - 1; i >= 0; --i)
		{
			FSpot& S = X.Spots[i];
			S.Age += N.Dt;
			const float Tall = FMath::Min(S.Age / .8f, 1.f);
			const FVector P = Floor(N.Trip, S.At, 0.f), Top = P + FVector(0, 0, 210.f * Tall);
			N.Fx.LightBeam(P, Top, 16.f, Go, .3f, .9f);
			for (int32 k = 0; k < 5; ++k) { const FVector2f D = Toward(k * UE_TWO_PI / 5.f + X.Look) * (70.f * Tall); N.Fx.Disc(Top + FVector(D.X, D.Y, 0), 48.f * Tall, Clown, .95f); }
			N.Fx.Disc(Top + FVector(0, 0, 6), 36.f * Tall, Royal, 1.f);
			if (S.Age > .5f && Met(N, S.At, 380.f))
			{
				N.Trip.HealCar(N.Trip.CarMax() * .045f * Strong(N) * TripCurios2::Power);
				N.Fx.Burst(Top, 14, 1.f, Clown, Go, .5f); N.Fx.Ring(N.At, 480.f, Mint, .5f); N.Trip.Noise("RepairDone", N.At, .7f, 1.2f);
				Done(N, TEXT("Flower power! Repaired"), Mint);
				X.Spots.RemoveAt(i);
			}
			else if (S.Age > 45.f || FVector2f::Distance(S.At, N.C) > 12000.f) X.Spots.RemoveAt(i);
		}
	}

	void Dominoes(FNow& N)
	{
		FHas& X = N.X;
		X.B = FMath::Max(X.B - N.Dt * TripCurios2::Pace, 0.f);
		if (N.M.Rams > 0 && X.N <= 0 && X.B <= 0.f) { X.N = 12 + 4 * N.Many; X.At = N.C + N.Way * 250.f; X.T = 0.f; X.B = 1.5f; X.Had.Reset(); Done(N); }
		if (X.N <= 0 || (X.T += N.Dt) < .05f) return;
		X.T = 0.f;
		FSurfer* Next = nullptr;
		float Best = 560.f * 560.f;
		for (FSurfer* S : N.Crowd.Gather(X.At, 560.f))
			if (const float D = FVector2f::DistSquared(S->Flat(), X.At); !S->bDead && !S->Info->bBoss && !X.Had.Contains(S->Id) && D < Best) { Best = D; Next = S; }
		if (!Next) { X.N = 0; return; }
		const FVector2f D = (Next->Flat() - X.At).GetSafeNormal();
		N.Fx.Band(Floor(N.Trip, X.At, 40.f), Floor(N.Trip, Next->Flat(), 40.f), FVector(-D.Y, D.X, 0.), 60.f, Bone, .9f);
		X.At = Next->Flat(); X.Had.Add(Next->Id); --X.N;
		N.Trip.Noise("TinyBlock", Next->Pos, .6f, 1.f + .03f * X.Had.Num());
		if (!Big(*Next)) N.Crowd.KnockDown(*Next, FVector(D.X * 420.f, D.Y * 420.f, 300.f));
		Hit(N, *Next, 30.f, .32f);
	}

	// ---------------------------------------------------------------- rules

	void OneWayStreet(FNow& N)
	{
		if (!Every(N, N.X.T, 1.2f)) return;
		for (int32 i = 1; i <= 3; ++i)
		{
			const FVector2f P = N.C + N.Way * (500.f * i);
			for (const float S : { -1.f, 1.f }) { const FVector2f B = P - N.Way * 130.f + Beside(N.Way) * (150.f * S); N.Fx.LightBeam(Floor(N.Trip, B, 25.f), Floor(N.Trip, P, 25.f), 16.f, FLinearColor::White, .5f, .5f); }
		}
		Done(N);
	}

	void HolidayTraffic(FNow& N)
	{
		FHas& X = N.X;
		if (X.A > 0.f) { X.A = FMath::Max(X.A - N.Dt, 0.f); return; }
		if (!Every(N, X.T, 35.f)) return;
		X.A = 10.f;
		N.Trip.Noise("VanHorn", N.At, 1.f);
		Done(N, TEXT("Everybody is on the road!"), Loud);
	}

	void NoParking(FNow& N)
	{
		FHas& X = N.X;
		X.A = N.M.Speed < 4.f && !N.M.bAir ? X.A + N.Dt : 0.f;
		if (X.A > 2.f) N.Fx.WarningDisc(Floor(N.Trip, N.C, 20.f), 420.f, CurioStopRed, FMath::Min((X.A - 2.f) * .5f, .9f));
		if (X.A > 3.f) { X.B += N.Dt; if (X.B >= 1.f) { X.B = 0.f; N.Trip.Noise("InspectionWhistle", N.At, .9f); Costs(N, .03f, TEXT("No parking here!")); } return; }
		if (N.M.Pace < .8f) return;
		N.Trip.HealCar(N.Trip.CarMax() * .007f * N.Dt * TripCurios2::Power);
		if (Every(N, X.T, 1.5f)) { N.Fx.Puff(N.At + FVector(0, 0, 90), 110.f, Mint, .4f, .5f); Done(N); }
	}

	void TrafficCircle(FNow& N)
	{
		FHas& X = N.X;
		X.A += N.Dt * TripCurios2::Pace; X.Look += N.Dt;
		if (X.A < 5.f) return;
		constexpr float Wide = 1450.f;
		for (FSurfer* S : N.Crowd.Gather(N.C, Wide))
		{
			if (S->bDead || S->Info->bBoss || S->Mood == ESurferMood::Held) continue;
			const FVector2f D = S->Flat() - N.C;
			const float Far = FMath::Max(D.Size(), 1.f);
			// Round the car, and out to the lane where they do no harm.
			const FVector2f Moved = Beside(D / Far) * (1500.f * N.Dt) + D / Far * FMath::Clamp(950.f - Far, -900.f * N.Dt, 900.f * N.Dt);
			S->Pos.X += Moved.X; S->Pos.Y += Moved.Y; S->Pos.Z = FMath::Max(S->Pos.Z, double(N.Trip.FloorAt(S->Flat())));
			Stun(N, *S, .15f, ESurferClip::Spun);
		}
		for (int32 i = 0; i < 4; ++i)
		{
			const float T = X.Look * 1.6f + i * UE_TWO_PI / 4.f;
			N.Fx.Band(Floor(N.Trip, N.C + Toward(T) * 950.f, 24.f), Floor(N.Trip, N.C + Toward(T + .5f) * 950.f, 24.f), FVector(FMath::Cos(T + .25f), FMath::Sin(T + .25f), 0.), 90.f, FLinearColor::White, .6f);
		}
		if (X.A < 8.f) return;
		X.A = 0.f;
		Bang(N, N.C, 14.5f, 42.f, .42f, Wet, 1300.f);
		N.Trip.Noise("DeniedFling", N.At, .9f);
		Done(N, TEXT("Next exit!"), Wet);
	}

	void Pothole(FNow& N)
	{
		FHas& X = N.X;
		if (Every(N, X.T, 4.f))
		{
			const TArray<FSurfer*> Near = N.Crowd.Gather(N.C, 3000.f);
			FVector2f Best = N.C - N.Way * 900.f;
			int32 Most = 0;
			for (int32 i = 0; i < 8 && Near.Num(); ++i)
			{
				const FVector2f P = Near[Dice.RandRange(0, Near.Num() - 1)]->Flat();
				if (const int32 K = N.Crowd.Gather(P, 420.f).Num(); K > Most) { Most = K; Best = P; }
			}
			X.Spots.Add({ Best });
			if (X.Spots.Num() > 8) X.Spots.RemoveAt(0);
			N.Trip.Noise("Squash", Floor(N.Trip, Best), .8f, .7f);
		}
		for (int32 i = X.Spots.Num() - 1; i >= 0; --i)
		{
			FSpot& S = X.Spots[i];
			S.Age += N.Dt;
			const float Wide = 330.f * FMath::Min(S.Age / .5f, 1.f) * FMath::Min((9.f - S.Age) / .5f, 1.f);
			N.Fx.Disc(Floor(N.Trip, S.At, 15.f), Wide * 1.15f, Tin, .5f); N.Fx.Disc(Floor(N.Trip, S.At, 18.f), Wide, Asphalt, 1.f);
			if (S.Age > 1.2f && Met(N, S.At, 300.f)) { N.Trip.Noise("TireRammed", N.At, .8f); Costs(N, .035f, TEXT("Mind the hole!")); X.Spots.RemoveAt(i); continue; }
			if (S.Age > .4f) for (FSurfer* V : N.Crowd.Gather(S.At, Wide))
			{
				if (S.Uses >= 12) break;
				if (V->bDead || Big(*V) || N.Crowd.InAir(*V) || V->Mood == ESurferMood::Fly) continue;
				N.Fx.Puff(V->Pos + FVector(0, 0, 40), 110.f, Tin, .3f, .7f);
				Hit(N, *V, 120.f, 1.2f); ++S.Uses; Done(N);
			}
			if (S.Age >= 9.f || S.Uses >= 12) X.Spots.RemoveAt(i);
		}
	}

	void TrafficLight(FNow& N)
	{
		FHas& X = N.X;
		X.A += N.Dt;
		const bool bRed = X.A > 14.f;
		if (bRed && !X.N) { X.N = 1; N.Trip.Noise("BumperBell", N.At, .9f, .8f); N.Fx.Ring(N.At, 2600.f, CurioStopRed, .6f); Done(N); }
		if (X.A > 18.f) { X.A = 0.f; X.N = 0; X.B = 0.f; N.Trip.Noise("BumperBell", N.At, .9f, 1.3f); N.Fx.Ring(N.At, 2600.f, Go, .5f); return; }
		if (!bRed) return;
		X.B = N.M.Speed < 6.f ? 1.f : 0.f;
		if (Every(N, X.T, .2f)) for (FSurfer* S : N.Crowd.Gather(N.C, 5500.f)) Stun(N, *S, .35f, ESurferClip::Idle);
	}

	void EmergencyLane(FNow& N)
	{
		FHas& X = N.X;
		X.T = FMath::Max(X.T - N.Dt, 0.f);
		if (X.T > 0.f || N.Trip.CarHealth() >= N.Trip.CarMax() * .3f || N.Trip.CarHealth() <= 0.f) return;
		X.T = 60.f;
		N.Trip.HealCar(N.Trip.CarMax() * .25f);
		Bang(N, N.C, 19.f, 70.f, .7f, Wet, 1300.f);
		for (const float S : { -1.f, 1.f }) { const FVector2f B = Beside(N.Way) * (900.f * S); N.Fx.Band(Floor(N.Trip, N.C + B - N.Way * 1500.f, 25.f), Floor(N.Trip, N.C + B + N.Way * 2500.f, 25.f), FVector(N.Way.Y, -N.Way.X, 0.), 90.f, S > 0.f ? Wet : CurioStopRed, .9f); }
		N.Trip.Noise("WhistlerRepair", N.At, 1.f);
		Done(N, TEXT("Make way! Repaired"), Wet);
	}

	void Crosswind(FNow& N)
	{
		FHas& X = N.X;
		if (X.Way.IsNearlyZero() || Every(N, X.T, 18.f)) { X.Way = Toward(Dice.FRand() * UE_TWO_PI); N.Trip.Noise("FanGust", N.At, .9f); Done(N, TEXT("The wind turns"), Wind); }
		X.N = !N.M.bAir && N.M.Speed > 6.f && FVector2f::DotProduct(N.Way, X.Way) > .6f;
		for (FSurfer* S : N.Crowd.Gather(N.C, 3600.f))
		{
			if (S->bDead || S->Info->bBoss || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Ride) continue;
			S->Pos.X += X.Way.X * 190.f * N.Dt; S->Pos.Y += X.Way.Y * 190.f * N.Dt; S->Pos.Z = FMath::Max(S->Pos.Z, double(N.Trip.FloorAt(S->Flat())));
		}
		if (!((X.Look += N.Dt) >= .12f)) return;
		X.Look = 0.f;
		const FVector2f P = N.C + Toward(Dice.FRand() * UE_TWO_PI) * Dice.FRandRange(300.f, 2400.f);
		N.Fx.Puff(Floor(N.Trip, P, 90.f), 55.f, Wind, .5f, .55f, .2f, FVector(X.Way.X * 2600.f, X.Way.Y * 2600.f, 0.));
	}

	// ---------------------------------------------------------------- numbers

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		const float Good = TripCurios2::Power, Dear = TripCurios2::Price;
		for (const TPair<FName, FHas>& H : Has)
		{
			const FHas& X = H.Value;
			const float Many = FMath::Min(1.f + .5f * (FMath::Max(Trip.Meta.Souvenir(H.Key), 1) - 1), 3.f);
			if (H.Key == "PaperCrown") Put("DamageTaken", .25f * Dear);
			else if (H.Key == "Megaphone") Put("Crowd", .2f * Dear);
			// In steps of a tenth, so that the car isn't added up again all the time.
			else if (H.Key == "SundaeDash") { const float Fresh = FMath::CeilToFloat(X.A * 10.f) * .1f; Put("Damage", Fresh > 0.f ? .5f * Fresh * Many * Good : -.2f * Dear); }
			else if (H.Key == "GlassDuck") Put("Damage", X.A > 0.f ? -.25f * Dear : .45f * Many * Good);
			else if (H.Key == "HolidayTraffic" && X.A > 0.f) { Put("Crowd", 1.f); Put("XpGain", 1.f * Good); }
			else if (H.Key == "TrafficLight" && X.B > 0.f) Put("FireRate", 1.5f * Good);
			else if (H.Key == "Crosswind" && X.N) Put("Damage", .4f * Good);
		}
	}

	// ---------------------------------------------------------------- the trip

	void Clear(ARoadTrip* Trip)
	{
		Has.Reset(); Did.Reset(); Push.Reset(); Puts.Reset(); Call.Reset(); CallOf = NAME_None; CallLeft = Sign = 0.f;
		TripCurios2::Went.Reset(); TripCurios2::Bad.Reset();
		if (Trip) Dice.Initialize(Trip->Seed() * 53 + 11);
	}
	virtual void Start(ARoadTrip& Trip) override { Clear(&Trip); }
	virtual void Leave() override { Clear(nullptr); }

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (Dt <= 0.f || !Trip.Car() || !Trip.Crowd() || !Trip.Fx()) return;
		Did.Read(Trip, Dt);
		const FTripMoves& M = PretendTripMoves ? *PretendTripMoves : Did;
		const FVector2f Way = M.Way.IsNearlyZero() ? FVector2f(1.f, 0.f) : M.Way;
		CallLeft = FMath::Max(CallLeft - Dt, 0.f);
		Push.Step(Trip, Dt);
		for (const FLine& L : Table())
		{
			const int32 Many = L.bRule ? int32(Trip.Meta.Rule(L.Name)) : Trip.Meta.Souvenir(L.Name);
			if (!Many) { if (Has.Num()) Has.Remove(L.Name); continue; }
			FNow N{ Trip, M, Dt, *Trip.Car(), *Trip.Crowd(), *Trip.Fx(), Trip.Meta, M.At, M.C, Way, Trip.Crowd()->Clock(), L.Name, Many, Has.FindOrAdd(L.Name) };
			(this->*L.Do)(N);
		}
		TMap<FName, float> Now;
		if (Has.Num()) Stats(Trip, [&Now](FName S, float V) { Now.FindOrAdd(S) += V; });
		bool bSame = Now.Num() == Puts.Num();
		for (const TPair<FName, float>& P : Now) bSame = bSame && Puts.Contains(P.Key) && FMath::IsNearlyEqual(Puts[P.Key], P.Value, .001f);
		if (!bSame) { Puts = Now; Trip.Meta.Refresh(Trip); }
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		for (const TPair<FName, FHas>& H : Has)
		{
			const FHas& X = H.Value;
			TArray<TSharedPtr<FJsonValue>> L;
			const auto Add = [&L](double V) { L.Add(MakeShared<FJsonValueNumber>(V)); };
			for (const double V : { double(X.T), double(X.A), double(X.B), double(X.N), double(X.At.X), double(X.At.Y), double(X.Way.X), double(X.Way.Y) }) Add(V);
			for (const FSpot& S : X.Spots) for (const double V : { double(S.At.X), double(S.At.Y), double(S.Age), double(S.Uses) }) Add(V);
			Out.SetArrayField(H.Key.ToString(), L);
		}
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		Clear(&Trip);
		for (const FLine& Line : Table())
		{
			const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
			if (!From.TryGetArrayField(Line.Name.ToString(), L) || L->Num() < 8) continue;
			const auto V = [L](int32 i) { return float((*L)[i]->AsNumber()); };
			FHas& X = Has.Add(Line.Name);
			X.T = V(0); X.A = V(1); X.B = V(2); X.N = FMath::RoundToInt(V(3)); X.At = { V(4), V(5) }; X.Way = { V(6), V(7) };
			for (int32 i = 8; i + 3 < L->Num(); i += 4) X.Spots.Add({ { V(i), V(i + 1) }, V(i + 2), FMath::RoundToInt(V(i + 3)) });
		}
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (!TripCurios2::bShow) return;
		float Y = H - 514.f; // above the signs of the other souvenirs
		const auto Pill = [&](const FString& Text, const FLinearColor& Color)
		{
			const float Long = FMath::Min(float(Measure(Text, Font(EFont::ExtraBold, 23.f)).X), 400.f) + 34.f;
			const FVector2f At(W - 118.f - Long, Y); // the arrows to exits and thieves run along the edge
			P.Fill(At, { Long, 40.f }, Ink.CopyWithNewOpacity(.78f), 11.f);
			P.Text(Text, At + FVector2f(17.f, 8.f), EFont::ExtraBold, Fit(Text, EFont::ExtraBold, 23, 400.f), Color);
			Y -= 46.f;
		};
		if (CallLeft > 0.f && Call.Len()) Pill(Call, CallColor);
		if (const FHas* X = Has.Find("GlassDuck"); X && X->A > 0.f) Pill(FString::Printf(TEXT("Glass duck: %d s"), FMath::CeilToInt(X->A)), Glassy);
		if (const FHas* X = Has.Find("SundaeDash")) Pill(X->A > 0.f ? FString::Printf(TEXT("Sundae: %d%%"), FMath::CeilToInt(X->A * 100.f)) : FString(TEXT("Sundae: melted")), X->A > .3f ? Cherry : CurioStopRed);
		if (const FHas* X = Has.Find("TrafficLight"); X && X->A > 14.f) Pill(FString::Printf(TEXT("Red: %d s"), FMath::CeilToInt(18.f - X->A)), CurioStopRed);
		if (const FHas* X = Has.Find("HolidayTraffic"); X && X->A > 0.f) Pill(FString::Printf(TEXT("Double XP: %d s"), FMath::CeilToInt(X->A)), Loud);
		if (const FHas* X = Has.Find("Crosswind"); X && X->N) Pill(TEXT("Wind from behind"), Wind);
	}
};

const TArray<FTripCurios2::FLine>& FTripCurios2::Table()
{
#define CURIO(Name) { #Name, &FTripCurios2::Name, false }
#define RULE(Name) { #Name, &FTripCurios2::Name, true }
	static const TArray<FLine> All = {
		CURIO(WaspNest), CURIO(PaperCrown), CURIO(GooseInTheBack), CURIO(FireworkCrate), CURIO(SundaeDash), CURIO(PawnShark), CURIO(GlassDuck), CURIO(DiscountGas), CURIO(Megaphone), CURIO(BlackCat),
		CURIO(TinCans), CURIO(JackInTheBox), CURIO(LawnSprinkler), CURIO(TrafficCone), CURIO(HulaHoop), CURIO(Tuba), CURIO(FortuneCookie), CURIO(YoYo), CURIO(WateringCan), CURIO(Dominoes),
		RULE(OneWayStreet), RULE(HolidayTraffic), RULE(NoParking), RULE(TrafficCircle), RULE(Pothole), RULE(TrafficLight), RULE(EmergencyLane), RULE(Crosswind) };
#undef CURIO
#undef RULE
	return All;
}

FTripExtra& TheTripCurios2() { static FTripCurios2 Only; return Only; }

const TArray<FName>& TripCurios2::Names()
{
	static const TArray<FName> All = [] { TArray<FName> Out; for (const FTripCurios2::FLine& L : FTripCurios2::Table()) Out.Add(L.Name); return Out; }();
	return All;
}

bool TripCurios2::IsRule(FName Name) { const auto* L = FTripCurios2::Table().FindByPredicate([Name](const FTripCurios2::FLine& X) { return X.Name == Name; }); return L && L->bRule; }

float TripCurios2::WeaponMore(const ARoadTrip& Trip, const FSurfer& S)
{
	const ABuggyPawn* Car = Trip.Car();
	if (!Car) return 1.f;
	const FVector Ahead = Car->GetActorForwardVector();
	return FVector::DotProduct(S.Pos - Car->GetActorLocation(), FVector(Ahead.X, Ahead.Y, 0.)) > 0. ? 1.f + .6f * Power : 1.f - FMath::Min(.3f * Price, .9f);
}

// ---------------------------------------------------------------- F1

namespace
{
	FTunePageMaker Souvenirs2(TEXT("Survival souvenirs 2"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		const auto Percent = [&P](const TCHAR* Line, FName Key, float& Value, float Least, float Most)
		{
			float* V = &Value;
			P.Number(Line, TEXT("%"), Key, 10, Least, Most, 0, [V] { return *V * 100.f; }, [V](double N) { *V = float(N) * .01f; }).Starts(100).EveryCar();
		};
		Percent(TEXT("How strong these souvenirs and rules are"), "TripCurios2Power", TripCurios2::Power, 0, 300);
		Percent(TEXT("How much their bad side costs"), "TripCurios2Price", TripCurios2::Price, 0, 300);
		Percent(TEXT("How often they do something"), "TripCurios2Pace", TripCurios2::Pace, 20, 500);
		P.Switch(TEXT("Say what they do at the right edge"), "TripCurios2Show", [] { return TripCurios2::bShow; }, [](bool b) { TripCurios2::bShow = b; }).Starts(1).EveryCar();
		P.Choice(TEXT("Give the car this one (Enter)"), NAME_None, [Me]
		{
			TArray<FString> Out;
			ARoadTrip* T = ARoadTrip::In(Me->World());
			for (const FName N : TripCurios2::Names())
			{
				const FTripPart* Part = TripCards::Find(N);
				const int32 Many = !T ? 0 : TripCurios2::IsRule(N) ? int32(T->Upgrades().Rule(N)) : T->Upgrades().Souvenir(N);
				Out.Add((TripCurios2::IsRule(N) ? TEXT("Rule: ") : TEXT("")) + (Part ? Part->Title : N.ToString()) + (Many ? FString::Printf(TEXT(" (has %d)"), Many) : FString()));
			}
			return Out;
		}, [] { return TripCurios2::Picked; }, [](int32 I) { TripCurios2::Picked = I; }).OnEnter([Me]
		{
			if (ARoadTrip* T = ARoadTrip::In(Me->World()); T && TripCurios2::Names().IsValidIndex(TripCurios2::Picked)) T->Upgrades().Give(*T, TripCurios2::Names()[TripCurios2::Picked], 1);
		}).When(OnTrip);
		P.Action(TEXT("Give the car all of them"), [Me] { if (ARoadTrip* T = ARoadTrip::In(Me->World())) for (const FName N : TripCurios2::Names()) T->Upgrades().Give(*T, N, 1); }, [Me]
		{
			ARoadTrip* T = ARoadTrip::In(Me->World());
			int32 Many = 0;
			if (T) for (const FName N : TripCurios2::Names()) Many += TripCurios2::IsRule(N) ? T->Upgrades().Rule(N) : T->Upgrades().Souvenir(N) > 0;
			return FString::Printf(TEXT("%d of %d"), Many, TripCurios2::Names().Num());
		}).When(OnTrip);
		P.Action(TEXT("What they have done in this trip"), [] {}, []
		{
			int32 Good = 0, Bad = 0;
			for (const TPair<FName, int32>& N : TripCurios2::Went) Good += N.Value;
			for (const TPair<FName, int32>& N : TripCurios2::Bad) Bad += N.Value;
			return FString::Printf(TEXT("%d good, %d bad"), Good, Bad);
		}).OnlyShown().When(OnTrip);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
