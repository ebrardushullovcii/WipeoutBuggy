// What souvenirs do that is more than a number in data/trip_cards.csv.
// First half: 20 souvenirs that create visible moments on the road, stack sensibly,
// belong to the sets in data/trip_sets.csv, survive TripSave, and have F1 controls.
#include "TripCurios.h"
#include "TripExtras.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripGround.h"
#include "TripLadders.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TunePanel.h"

const TArray<FName>& TripCurios::Names()
{
	static const TArray<FName> All = {
		"PicnicBox", "DashCam", "BowlingBall", "LostSock", "BeachUmbrella",
		"RubberChicken", "ThermosFlask", "Kazoo", "BeachTowel", "SpareBattery",
		"PlasticFlamingo", "DiscoKeychain", "RustyAnchor", "CampfireMarshmallow", "SqueakyHorn",
		"PaperAirplane", "CrystalBall", "Pinata", "MagnetBell", "NitroSticker"
	};
	return All;
}

namespace
{
	const FLinearColor CurioSea(.22f, .72f, 1.f), CurioFire(1.f, .42f, .05f), CurioGold(1.f, .82f, .15f),
		CurioPink(1.f, .45f, .75f), CurioGreen(.35f, 1.f, .55f), CurioViolet(.68f, .38f, 1.f),
		CurioIce(.75f, .95f, 1.f), CurioRed(1.f, .24f, .18f), CurioTeal(.22f, .85f, .76f), CurioDark(.16f, .18f, .22f);

	FVector CurioGround(const ARoadTrip& Trip, const FVector2f& P, float Up = 30.f)
	{
		return FVector(P.X, P.Y, Trip.FloorAt(P) + Up);
	}

	FVector2f CurioLeft(const FVector2f& W) { return FVector2f(-W.Y, W.X); }

	/** Diminishing returns for stacked copies: 1 -> 1.0, 2 -> 1.5, 3 -> 1.9, etc. */
	float StackScale(int32 N, float Extra = .5f, float Cap = 3.f)
	{
		return N <= 0 ? 0.f : FMath::Min(1.f + Extra * float(N - 1), Cap);
	}

	int32 CurioBang(ARoadTrip& Trip, const FVector& At, float Metres, float Flat, float Share, const FLinearColor& Color, float Throw, FName Of)
	{
		const float P = TripCurios::Power;
		if (P <= 0.f) return 0;
		return Trip.Upgrades().Stunts.Bang(Trip, Trip.Upgrades(), At, Metres, Flat * P, Share * P, Of, Color, Throw);
	}

	void CurioHit(ARoadTrip& Trip, FSurfer& S, float Flat, float Share, const FVector& Kick, FName Of)
	{
		const float P = TripCurios::Power;
		if (P <= 0.f) return;
		Trip.Upgrades().Stunts.Hit(Trip, Trip.Upgrades(), S, Flat * P, Share * P, Of, Kick);
	}

}

struct FTripCurios : FTripExtra
{
	static bool NearAnySight(const ARoadTrip& Trip, const FVector& At)
	{
		if (Trip.StopHeld > 0.f || (!Trip.StopName.IsEmpty() && Trip.StopMetres < 42.f)) return true;
		if (!Trip.Ground) return false;
		FIntPoint Patch;
		FLandThing Thing;
		if (!Trip.Ground->NearestSight(At, Patch, Thing)) return false;
		const auto& Models = Trip.Ground->Scenery().Models();
		if (!Models.IsValidIndex(Thing.Model)) return false;
		const float Yard = Trip.Ground->Scenery().YardOf(Models[Thing.Model]);
		return FVector::Dist2D(Thing.At, At) <= Yard + 2400.f;
	}

	virtual FName Name() const override { return "Curios"; }

	FTripMoves Did;
	FTripPush Push;
	FRandomStream Dice;

	// ---- motion and cadence state
	float SpeedWas = 0.f, BoostTime = 0.f, StillSec = 0.f, FastHeld = 0.f;
	float PicnicTick = 0.f, SockTick = 0.f, AirTick = 0.f, TurboTick = 0.f;
	float DashCd = 0.f, BallCd = 0.f, ChickenCd = 0.f, BatteryCd = 0.f, HornCd = 0.f, BellCd = 0.f;
	float KazooCd = 0.f, MarshCd = 0.f, PinataCd = 0.f, PicnicPassCd = 0.f;
	bool bBoostWas = false, bFirstMotion = true;

	// ---- lasting state (persisted in TripSave)
	int32 ShaveCarry = 0, StarCarry = 0, KillCarry = 0, PinataCarry = 0, RamBurst = 0;
	float RamBurstAge = 0.f, TurboLeft = 0.f, OmenCd = 14.f, OmenLeft = 0.f;
	FVector2f OmenAt = FVector2f::ZeroVector;
	bool bHasOmen = false, bTurboWas = false;

	// ---- short HUD callout
	FString CallText;
	FLinearColor CallColor = CurioGold;
	float CallLeft = 0.f;

	// ---- recently tripped surfer ids for LostSock
	TMap<int32, float> Slipped;

	void ClearState()
	{
		Did.Reset();
		Push.Reset();
		SpeedWas = BoostTime = StillSec = FastHeld = 0.f;
		PicnicTick = SockTick = AirTick = TurboTick = 0.f;
		DashCd = BallCd = ChickenCd = BatteryCd = HornCd = BellCd = 0.f;
		KazooCd = MarshCd = PinataCd = PicnicPassCd = 0.f;
		bBoostWas = false;
		bFirstMotion = true;
		ShaveCarry = StarCarry = KillCarry = PinataCarry = RamBurst = 0;
		RamBurstAge = TurboLeft = OmenLeft = 0.f;
		OmenCd = 14.f;
		OmenAt = FVector2f::ZeroVector;
		bHasOmen = bTurboWas = false;
		CallText.Reset();
		CallColor = CurioGold;
		CallLeft = 0.f;
		Slipped.Reset();
		TripCurios::Went.Reset();
	}

	void Note(FName Which, const FString& Line, const FLinearColor& Color)
	{
		++TripCurios::Went.FindOrAdd(Which);
		// The first times say what it was. After that you know it, and the screen stays quiet. The crystal ball asks for something, so it always speaks.
		if (!Line.IsEmpty() && (TripCurios::Went.FindRef(Which) <= 3 || Which == "CrystalBall"))
		{
			CallText = Line;
			CallColor = Color;
			CallLeft = 2.6f;
		}
	}

	void BurstPinata(ARoadTrip& Trip, int32 Count, const FVector& At, const FVector2f& Way)
	{
		const int32 Drops = FMath::Min(5 + Count, 9);
		const float EachXp = FMath::Clamp(Trip.Need() * (.012f + .004f * FMath::Min(Count - 1, 3)), 2.f, 16.f);
		for (int32 i = 0; i < Drops; ++i)
		{
			const float Ang = i * UE_TWO_PI / float(Drops) + Dice.FRand() * .25f;
			const float Dist = 380.f + 520.f * Dice.FRand();
			const FVector2f Spot = FVector2f(At.X, At.Y) + Way * 450.f + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Dist;
			Trip.DropXp(CurioGround(Trip, Spot, 55.f), EachXp);
		}
		CurioBang(Trip, At, 8.5f + 1.5f * StackScale(Count), 28.f * StackScale(Count), .32f * StackScale(Count), CurioPink, 820.f, "Pinata");
		Trip.HealCar(Trip.CarMax() * FMath::Min(.03f * StackScale(Count, .4f, 2.f), .06f) * TripCurios::Power);
		Trip.Fx()->Confetti(At + FVector(0., 0., 180.), 36);
		Trip.Fx()->Burst(At + FVector(0., 0., 120.), 14, 1.1f, CurioGold, CurioPink, .6f);
		Trip.Noise("PinballBumper", At, .9f);
		Note("Pinata", TEXT("Paper donkey burst!"), CurioPink);
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		ClearState();
		Dice.Initialize(Trip.Seed() * 97 + 19);
	}

	virtual void Leave() override
	{
		ClearState();
	}

	virtual void BossDown(ARoadTrip& Trip, FName) override
	{
		if (const int32 N = Trip.Meta.Souvenir("Pinata"); N > 0 && Trip.Car() && Trip.Fx())
		{
			const FVector At = Trip.Car()->GetActorLocation();
			const FVector Fwd = Trip.Car()->GetActorForwardVector();
			BurstPinata(Trip, N, At, FVector2f(Fwd.X, Fwd.Y).GetSafeNormal());
		}
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		if (TurboLeft > 0.f)
		{
			const int32 N = Trip.Meta.Souvenir("NitroSticker");
			if (N > 0) Put("FireRate", FMath::Min(.35f + .15f * float(N - 1), .65f) * TripCurios::Power);
		}
	}

	void StepFirstFive(ARoadTrip& Trip, const FTripMoves& Moves, float Dt, const FVector2f& Way, bool bHardBrake)
	{
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		const FTripMeta& Meta = Trip.Upgrades();
		const FVector& At = Moves.At;
		const FVector2f& C = Moves.C;

		// 1. PicnicBox: stand still beside a sight to heal steadily (and grab a quick snack burst when passing one).
		if (const int32 N = Meta.Souvenir("PicnicBox"); N > 0)
		{
			const bool bNear = !Moves.bAir && NearAnySight(Trip, At);
			if (bNear && Moves.Speed < 3.5f)
			{
				const float Rate = .05f * StackScale(N, .5f, 2.5f) * TripCurios::Power;
				Trip.HealCar(Trip.CarMax() * Rate * Dt);
				if ((PicnicTick -= Dt) <= 0.f)
				{
					PicnicTick = .9f;
					Fx.Ring(At + FVector(0., 0., 30.), 420.f, CurioGreen, .45f);
					Fx.Puff(At + FVector(0., 0., 90.), 140.f, CurioGreen, .4f, .5f);
					Trip.Noise("RepairDone", At, .65f, 1.1f);
					Note("PicnicBox", TEXT("Picnic break! Repairing"), CurioGreen);
				}
			}
			else if (bNear && PicnicPassCd <= 0.f)
			{
				PicnicPassCd = 14.f;
				Trip.HealCar(Trip.CarMax() * FMath::Min(.04f * StackScale(N, .4f, 2.f), .08f) * TripCurios::Power);
				Fx.Puff(At + FVector(0., 0., 90.), 160.f, CurioGreen, .4f, .5f);
				Trip.Noise("RepairDone", At, .65f, 1.15f);
				Note("PicnicBox", TEXT("Picnic snack! Quick repair"), CurioGreen);
			}
			else PicnicTick = FMath::Min(PicnicTick, .1f);
		}

		// 2. DashCam: close shave streak triggers a slow second + flash burst.
		if (const int32 N = Meta.Souvenir("DashCam"); N > 0)
		{
			ShaveCarry += Moves.Shaves;
			const int32 Need = FMath::Max(5 - (N - 1), 2);
			if (ShaveCarry >= Need && DashCd <= 0.f)
			{
				ShaveCarry = 0;
				DashCd = FMath::Max(5.5f / StackScale(N, .25f, 2.5f), 2.5f);
				const float SlowSec = FMath::Min(.65f + .18f * float(N - 1), 1.2f) * ARoadTrip::SlowPace;
				Trip.Moment.SlowLeft = FMath::Max(Trip.Moment.SlowLeft, SlowSec);
				CurioBang(Trip, At, 9.5f + StackScale(N), 28.f * StackScale(N), .30f * StackScale(N), CurioGold, 780.f, "DashCam");
				Fx.Burst(At + FVector(0., 0., 130.), 14, 1.f, FLinearColor::White, CurioGold, .9f);
				Trip.Noise("DecoyFlash", At, .85f);
				Note("DashCam", TEXT("Dashboard camera! Slow second"), CurioGold);
			}
		}

		// 3. BowlingBall: braking hard sends heavy bowling balls rolling off the hood.
		if (const int32 N = Meta.Souvenir("BowlingBall"); N > 0 && bHardBrake && BallCd <= 0.f)
		{
			BallCd = FMath::Max(4.0f / StackScale(N, .25f, 2.5f), 1.6f);
			const int32 Balls = FMath::Min(N, 3);
			const FVector2f Side = CurioLeft(Way);
			for (int32 i = 0; i < Balls; ++i)
			{
				const float Shift = (float(i) - .5f * float(Balls - 1)) * 260.f;
				FTripPush::FRoll R;
				R.Of = "BowlingBall";
				R.At = C + Way * 260.f + Side * Shift;
				R.Way = Way;
				R.Pace = 2900.f;
				R.Left = 1.25f + .15f * float(FMath::Min(N - 1, 3));
				R.Wide = 260.f + 40.f * StackScale(N);
				R.Flat = 36.f * StackScale(N) * TripCurios::Power;
				R.Share = .40f * StackScale(N) * TripCurios::Power;
				R.Throw = 960.f;
				R.Color = CurioDark;
				Push.Rolls.Add(R);
			}
			Fx.Burst(At + FVector(Way.X * 220.f, Way.Y * 220.f, 70.f), 8, .9f, CurioDark, FLinearColor::White, .4f);
			Trip.Noise("StrikePin", At, .9f);
			Note("BowlingBall", TEXT("Bowling ball! Strike"), CurioGold);
		}

		// 4. LostSock: one in fifty nearby surfers slips and slides away.
		if (const int32 N = Meta.Souvenir("LostSock"); N > 0 && (SockTick -= Dt) <= 0.f)
		{
			SockTick = .45f;
			const float Chance = FMath::Min(float(N) / (50.f + 15.f * float(N - 1)), .14f);
			int32 Fell = 0;
			for (FSurfer* S : Crowd.Gather(C, 2000.f))
			{
				if (S->bDead || S->Info->bBoss || Slipped.Contains(S->Id)) continue;
				if (Dice.FRand() >= Chance) continue;
				Slipped.Add(S->Id, 3.5f);
				const FVector2f Away = (S->Flat() - C).GetSafeNormal();
				const FVector Kick(Away.X * 720.f, Away.Y * 720.f, 380.f);
				Crowd.KnockDown(*S, Kick);
				CurioHit(Trip, *S, 18.f * StackScale(N), .26f * StackScale(N), Kick, "LostSock");
				Fx.Puff(S->Pos + FVector(0., 0., 60.), 140.f, CurioPink, .35f, .5f);
				if (++Fell >= 6) break;
			}
			if (Fell > 0)
			{
				Trip.Noise("Slide", At, .7f, 1.15f);
				Note("LostSock", TEXT("Lost sock! Someone slipped"), CurioPink);
			}
		}

		// 5. BeachUmbrella: landing after air pops a gust ring that knocks back and chills.
		if (const int32 N = Meta.Souvenir("BeachUmbrella"); N > 0 && Moves.bLanded && Moves.Air >= .45f)
		{
			const float RadiusM = 8.5f + 2.f * StackScale(N) + 1.5f * FMath::Min(Moves.Air, 2.f);
			CurioBang(Trip, At, RadiusM, 28.f * StackScale(N), .32f * StackScale(N), CurioTeal, 900.f, "BeachUmbrella");
			for (FSurfer* S : Crowd.Gather(C, RadiusM * 100.f))
			{
				if (!S->bDead) Crowd.Chill(*S, S->Info->bBoss ? .22f : .50f, 3.2f);
			}
			Trip.HealCar(Trip.CarMax() * FMath::Min(.015f * StackScale(N, .4f, 2.f), .035f) * TripCurios::Power);
			Fx.Splash(At, 1.3f, EFxLook::Water);
			Trip.Noise("ParasolOpens", At, .9f);
			Note("BeachUmbrella", TEXT("Beach umbrella! Landing gust"), CurioTeal);
		}
	}

	void StepSecondFive(ARoadTrip& Trip, const FTripMoves& Moves, const FVector2f& Way, double Now, bool bBoostEnded)
	{
		ABuggyPawn& Car = *Trip.Car();
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		const FTripMeta& Meta = Trip.Upgrades();
		const FVector& At = Moves.At;
		const FVector2f& C = Moves.C;

		// 6. RubberChicken: taking a hit honks loudly and makes nearby surfers stop and laugh.
		if (const int32 N = Meta.Souvenir("RubberChicken"); N > 0 && Moves.Hurt > .01f && ChickenCd <= 0.f)
		{
			ChickenCd = FMath::Max(3.0f / StackScale(N, .2f, 2.f), 1.4f);
			const float Radius = 1250.f + 200.f * StackScale(N);
			const double Until = Now + FMath::Min(2.4 + .5 * double(N - 1), 3.6);
			for (FSurfer* S : Crowd.Gather(C, Radius))
			{
				if (S->bDead || S->Info->bBoss) continue;
				const FVector2f PushOut = (S->Flat() - C).GetSafeNormal() * 780.f;
				CurioHit(Trip, *S, 18.f * StackScale(N), .24f * StackScale(N), FVector(PushOut.X, PushOut.Y, 360.f), "RubberChicken");
				if (!S->bDead) { S->StopUntil = FMath::Max(S->StopUntil, Until); S->StopClip = ESurferClip::Cheer; } // the push has a picture of its own
			}
			Trip.HealCar(Trip.CarMax() * FMath::Min(.025f * StackScale(N, .4f, 2.f), .05f) * TripCurios::Power);
			Fx.Ring(At + FVector(0., 0., 40.), Radius, CurioGold, .45f);
			Fx.Burst(At + FVector(0., 0., 140.), 10, .9f, CurioGold, CurioRed, .5f);
			Trip.Noise("GooseHonk", At, 1.f, 1.25f);
			Note("RubberChicken", TEXT("Rubber chicken! Everybody laughs"), CurioGold);
		}

		// 7. ThermosFlask: ending a drift spills a hot coffee puddle behind the car.
		if (const int32 N = Meta.Souvenir("ThermosFlask"); N > 0 && Moves.Drift >= .55f)
		{
			FTripPush::FPool P;
			P.At = C - Way * 260.f;
			P.Left = FMath::Min(5.5f + 1.2f * float(N - 1), 9.5f);
			P.Wide = 720.f + 150.f * StackScale(N);
			P.Flat = 18.f * StackScale(N) * TripCurios::Power;
			P.Share = .17f * StackScale(N) * TripCurios::Power;
			P.Chill = 0.f;
			P.Burn = 14.f * StackScale(N) * TripCurios::Power;
			P.Color = CurioFire;
			Push.Pools.Add(P);
			for (FSurfer* S : Crowd.Gather(P.At, P.Wide))
			{
				if (S->bDead) continue;
				S->Burn = FMath::Max(S->Burn, 14.f * StackScale(N) * TripCurios::Power);
				S->BurnUntil = FMath::Max(S->BurnUntil, Now + 3.5);
				S->BurnBy = INDEX_NONE;
			}
			Fx.Splash(CurioGround(Trip, P.At, 20.f), 1.1f, EFxLook::Heat);
			Trip.Noise("SaucerSpill", At, .85f);
			Note("ThermosFlask", TEXT("Hot thermos spilled!"), CurioFire);
		}

		// 8. Kazoo: every 25 stars blasts a festive confetti toot ahead.
		if (const int32 N = Meta.Souvenir("Kazoo"); N > 0)
		{
			StarCarry += Moves.Stars;
			const int32 Need = FMath::Max(25 - 3 * (N - 1), 14);
			if (StarCarry >= Need && KazooCd <= 0.f)
			{
				StarCarry = 0;
				KazooCd = 3.5f;
				const FVector AheadAt = CurioGround(Trip, C + Way * 520.f, 60.f);
				CurioBang(Trip, AheadAt, 8.5f + StackScale(N), 22.f * StackScale(N), .24f * StackScale(N), CurioPink, 680.f, "Kazoo");
				for (FSurfer* S : Crowd.Gather(C + Way * 520.f, (8.5f + StackScale(N)) * 100.f))
				{
					if (!S->bDead && !S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Now + 2.4); S->StopClip = ESurferClip::Cheer; }
				}
				Trip.HealCar(Trip.CarMax() * FMath::Min(.02f * StackScale(N, .4f, 2.f), .04f) * TripCurios::Power);
				Fx.Confetti(AheadAt + FVector(0., 0., 120.), 24);
				Trip.Noise("PianoHighNote", At, .8f);
				Note("Kazoo", TEXT("Party kazoo! Confetti blast"), CurioPink);
			}
		}

		// 9. BeachTowel: ending a boost snaps wet towel whips to both sides.
		if (const int32 N = Meta.Souvenir("BeachTowel"); N > 0 && bBoostEnded)
		{
			const FVector2f Side = CurioLeft(Way);
			const float Long = 1150.f + 200.f * StackScale(N);
			for (const float SignDir : { -1.f, 1.f })
			{
				const FVector2f Dir = Side * SignDir;
				Trip.Upgrades().Stunts.Lane(Trip, Trip.Upgrades(), C, Dir, Long, 380.f, 28.f * StackScale(N) * TripCurios::Power, .34f * StackScale(N) * TripCurios::Power, "BeachTowel", 780.f);
				for (FSurfer* S : Crowd.Gather(C + Dir * (Long * .5f), Long * .55f))
				{
					if (!S->bDead) { S->WetUntil = FMath::Max(S->WetUntil, Now + 4.5); Crowd.Chill(*S, S->Info->bBoss ? .2f : .4f, 3.f); }
				}
				Fx.Band(CurioGround(Trip, C + Dir * 140.f, 45.f), CurioGround(Trip, C + Dir * Long, 45.f), FVector(Way.X * 260.f, Way.Y * 260.f, 0.), 260.f, CurioSea, .65f);
			}
			Fx.Splash(At, 1.2f, EFxLook::Water);
			Trip.Noise("PersonalWave", At, .85f, 1.2f);
			Note("BeachTowel", TEXT("Wet towel snap!"), CurioSea);
		}

		// 10. SpareBattery: sustained top speed zaps nearest surfers with lightning and refills boost.
		if (const int32 N = Meta.Souvenir("SpareBattery"); N > 0 && FastHeld >= 1.2f && BatteryCd <= 0.f)
		{
			TArray<FSurfer*> Near = Crowd.Gather(C, 1650.f);
			Near.RemoveAll([](const FSurfer* S) { return !S || S->bDead; });
			if (Near.Num() > 0)
			{
				BatteryCd = FMath::Max(2.6f / StackScale(N, .25f, 2.2f), 1.2f);
				const int32 Bolts = FMath::Min(3 + N, 6);
				for (int32 i = 0; i < FMath::Min(Bolts, Near.Num()); ++i)
				{
					FSurfer& S = *Near[i];
					Fx.Bolt(At + FVector(0., 0., 95.), S.Pos + FVector(0., 0., 110.), 15.f, FLinearColor(.55f, .88f, 1.f), S.Id + i);
					const FVector2f Away = (S.Flat() - C).GetSafeNormal() * 540.f;
					CurioHit(Trip, S, 30.f * StackScale(N), .36f * StackScale(N), FVector(Away.X, Away.Y, 440.f), "SpareBattery");
				}
				Car.AddBoost(.14f * StackScale(N, .3f, 2.f));
				Trip.Noise("Lightning", At, .75f);
				Note("SpareBattery", TEXT("Car battery! Static zap"), CurioIce);
			}
		}
	}

	void StepThirdFive(ARoadTrip& Trip, const FTripMoves& Moves, float Dt, const FVector2f& Way, double Now)
	{
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		const FTripMeta& Meta = Trip.Upgrades();
		const FVector& At = Moves.At;
		const FVector2f& C = Moves.C;

		// 11. PlasticFlamingo: every doughnut drops a pink pulling whirl in the middle.
		if (const int32 N = Meta.Souvenir("PlasticFlamingo"); N > 0 && Moves.Circles > 0)
		{
			FTripPush::FWhirl W;
			W.Of = "PlasticFlamingo";
			W.At = C;
			W.Left = 1.6f;
			W.Wide = 1350.f + 180.f * StackScale(N);
			W.Pull = 1450.f;
			W.Metres = 9.5f + 1.5f * StackScale(N);
			W.Flat = 40.f * StackScale(N) * TripCurios::Power;
			W.Share = .44f * StackScale(N) * TripCurios::Power;
			W.Color = CurioPink;
			Push.Whirls.Add(W);
			Fx.Ring(At + FVector(0., 0., 40.), W.Wide * .7f, CurioPink, .5f);
			Trip.Noise("BalloonPop", At, .9f);
			Note("PlasticFlamingo", TEXT("Lawn flamingo whirl!"), CurioPink);
		}

		// 12. DiscoKeychain: every level up flashes a disco beam, makes crowd dance, and fires all weapons.
		if (const int32 N = Meta.Souvenir("DiscoKeychain"); N > 0 && Moves.Levels > 0)
		{
			const float Radius = 1450.f + 220.f * StackScale(N);
			for (FSurfer* S : Crowd.Gather(C, Radius))
			{
				if (!S->bDead && !S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Now + 3.4); S->StopClip = ESurferClip::Cheer; }
			}
			CurioBang(Trip, At, Radius * .01f, 34.f * StackScale(N), .36f * StackScale(N), CurioPink, 760.f, "DiscoKeychain");
			Trip.HealCar(Trip.CarMax() * FMath::Min(.04f * StackScale(N, .4f, 2.f), .08f) * TripCurios::Power);
			Trip.Arms()->FireNow();
			Fx.LightBeam(At, At + FVector(0., 0., 1600.), 180.f, CurioPink, 1.f);
			Fx.Confetti(At + FVector(0., 0., 220.), 32);
			Trip.Noise("DiscoStart", At, .85f);
			Note("DiscoKeychain", TEXT("Disco keychain! Encore"), CurioPink);
		}

		// 13. RustyAnchor: landing a flip drops a heavy anchor from above.
		if (const int32 N = Meta.Souvenir("RustyAnchor"); N > 0 && Moves.bLanded && Moves.Flips >= 1)
		{
			const int32 Drops = FMath::Min(N, 3);
			for (int32 i = 0; i < Drops; ++i)
			{
				FTripPush::FLater L;
				L.Of = "RustyAnchor";
				L.Wait = .45f + .18f * float(i);
				L.At = C + Way * (350.f + 350.f * float(i));
				L.Metres = 9.5f + 1.5f * StackScale(N);
				L.Flat = 46.f * StackScale(N) * TripCurios::Power;
				L.Share = .45f * StackScale(N) * TripCurios::Power;
				L.Color = CurioSea;
				L.bFalls = true;
				L.Look = EFxLook::Water;
				L.Sound = "TripSplash";
				Push.Laters.Add(L);
			}
			Note("RustyAnchor", TEXT("Rusty anchor away!"), CurioSea);
		}

		// 14. CampfireMarshmallow: every 40 knockouts lobs a blazing fireball ahead.
		if (const int32 N = Meta.Souvenir("CampfireMarshmallow"); N > 0)
		{
			KillCarry += Moves.Kills;
			const int32 Need = FMath::Max(40 - 5 * (N - 1), 20);
			if (KillCarry >= Need && MarshCd <= 0.f)
			{
				KillCarry = 0;
				MarshCd = FMath::Max(3.0f - .3f * float(N - 1), 1.8f);
				const FVector2f Target2D = C + Way * 1350.f;
				const FVector LandAt = CurioGround(Trip, Target2D, 35.f);
				FFxShot Shot;
				Shot.From = At + FVector(0., 0., 130.);
				Shot.To = LandAt;
				Shot.Flight = .42f;
				Shot.Arch = 420.f;
				Shot.Size = 85.f;
				Shot.Look = EFxLook::Heat;
				Fx.Throw(Shot);
				FTripPush::FLater L;
				L.Of = "CampfireMarshmallow";
				L.Wait = .42f;
				L.At = Target2D;
				L.Metres = 7.5f + StackScale(N);
				L.Flat = 26.f * StackScale(N) * TripCurios::Power;
				L.Share = .28f * StackScale(N) * TripCurios::Power;
				L.Color = CurioFire;
				L.bFalls = false;
				L.Look = EFxLook::Heat;
				L.Sound = "FireStart";
				Push.Laters.Add(L);
				Note("CampfireMarshmallow", TEXT("Toasted marshmallow lobbed!"), CurioFire);
			}
		}

		// 15. SqueakyHorn: ramming 8 surfers quickly triggers a shockwave and small repair.
		if (const int32 N = Meta.Souvenir("SqueakyHorn"); N > 0)
		{
			if (Moves.Rams > 0) { RamBurst += Moves.Rams; RamBurstAge = 0.f; }
			else if (RamBurst > 0 && (RamBurstAge += Dt) > 4.f) { RamBurst = 0; RamBurstAge = 0.f; }
			const int32 Need = FMath::Max(8 - (N - 1), 4);
			if (RamBurst >= Need && HornCd <= 0.f)
			{
				RamBurst = 0;
				RamBurstAge = 0.f;
				HornCd = 2.5f;
				CurioBang(Trip, At, 9.5f + StackScale(N), 28.f * StackScale(N), .30f * StackScale(N), CurioRed, 960.f, "SqueakyHorn");
				Trip.HealCar(Trip.CarMax() * FMath::Min(.03f * StackScale(N, .4f, 2.5f), .06f) * TripCurios::Power);
				Trip.Noise("VanHorn", At, .9f, 1.35f);
				Note("SqueakyHorn", TEXT("Clown horn! Honk wave"), CurioRed);
			}
		}
	}

	void StepLastFive(ARoadTrip& Trip, const FTripMoves& Moves, float Dt, const FVector2f& Way, double Now)
	{
		ABuggyPawn& Car = *Trip.Car();
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		const FTripMeta& Meta = Trip.Upgrades();
		const FVector& At = Moves.At;
		const FVector2f& C = Moves.C;

		// 16. PaperAirplane: flying launches swooping paper darts at surfers below.
		if (const int32 N = Meta.Souvenir("PaperAirplane"); N > 0)
		{
			if (Moves.bAir && (AirTick -= Dt) <= 0.f)
			{
				AirTick = .80f;
				TArray<FSurfer*> Below = Crowd.Gather(C, 2000.f);
				Below.RemoveAll([](const FSurfer* S) { return !S || S->bDead; });
				if (Below.Num() > 0)
				{
					Below.Sort([](const FSurfer& A, const FSurfer& B) { return A.Health > B.Health; });
					const int32 Darts = FMath::Min(N, 3);
					for (int32 i = 0; i < Darts; ++i)
					{
						FSurfer& Target = *Below[i % Below.Num()];
						FFxShot Shot;
						Shot.From = At;
						Shot.To = Target.Pos + FVector(0., 0., 80.);
						Shot.Flight = .32f;
						Shot.Arch = 160.f;
						Shot.Size = 60.f;
						Shot.Look = EFxLook::Snow;
						Fx.Throw(Shot);
						const float Share = Target.Info->bBoss ? .08f : .14f * StackScale(N);
						CurioHit(Trip, Target, 16.f * StackScale(N), Share, FVector(0., 0., 420.), "PaperAirplane");
					}
					Trip.Noise("BoardThrow", At, .75f, 1.25f);
					Note("PaperAirplane", TEXT("Paper airplane dive!"), CurioIce);
				}
			}
			else if (!Moves.bAir) AirTick = 0.f;
		}

		// 17. CrystalBall: marks a glowing omen spot ahead; drive through it for a big burst + boost + XP.
		if (const int32 N = Meta.Souvenir("CrystalBall"); N > 0)
		{
			if (bHasOmen)
			{
				const FVector OmenPos = CurioGround(Trip, OmenAt, 25.f);
				Fx.Disc(OmenPos, 560.f, CurioViolet, .45f);
				Fx.LightBeam(OmenPos, OmenPos + FVector(0., 0., 1200.), 140.f, CurioViolet, .9f);
				if (FVector2f::Distance(C, OmenAt) <= 680.f)
				{
					bHasOmen = false;
					OmenLeft = 0.f;
					CurioBang(Trip, OmenPos, 11.f + 1.5f * StackScale(N), 36.f * StackScale(N), .34f * StackScale(N), CurioViolet, 1000.f, "CrystalBall");
					Car.AddBoost(.30f);
					for (int32 i = 0; i < 6; ++i)
					{
						const float A = i * UE_TWO_PI / 6.f;
						Trip.DropXp(CurioGround(Trip, OmenAt + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 320.f, 55.f), FMath::Clamp(Trip.Need() * .018f, 2.f, 18.f));
					}
					Fx.Burst(OmenPos + FVector(0., 0., 120.), 20, 1.3f, CurioViolet, CurioGold, .9f);
					Trip.Noise2D("LootRare");
					Note("CrystalBall", TEXT("Crystal ball! Vision came true"), CurioViolet);
				}
				else if ((OmenLeft -= Dt) <= 0.f)
				{
					bHasOmen = false;
					OmenLeft = 0.f;
				}
			}
			else if ((OmenCd -= Dt) <= 0.f)
			{
				OmenCd = FMath::Max(18.f - 3.f * float(N - 1), 9.f);
				const FVector2f Side = CurioLeft(Way);
				OmenAt = C + Way * 2400.f + Side * ((Dice.FRand() - .5f) * 900.f);
				OmenLeft = 5.5f;
				bHasOmen = true;
				Fx.Ring(CurioGround(Trip, OmenAt, 40.f), 620.f, CurioViolet, .6f);
				Note("CrystalBall", TEXT("Crystal ball! Drive into the beam"), CurioViolet);
			}
		}
		else if (bHasOmen)
		{
			bHasOmen = false;
			OmenLeft = 0.f;
		}

		// 18. Pinata: every 150 knockouts (and every boss) bursts a shower of stars and confetti.
		if (const int32 N = Meta.Souvenir("Pinata"); N > 0)
		{
			PinataCarry += Moves.Kills;
			const int32 Need = FMath::Max(150 - 20 * (N - 1), 80);
			if (PinataCarry >= Need && PinataCd <= 0.f)
			{
				PinataCarry = 0;
				PinataCd = 14.f;
				BurstPinata(Trip, N, At, Way);
			}
		}

		// 19. MagnetBell: stopping briefly rings a cowbell that yanks nearby stars and clears your bumper.
		if (const int32 N = Meta.Souvenir("MagnetBell"); N > 0 && StillSec >= FMath::Max(1.4f - .2f * float(N - 1), .7f) && BellCd <= 0.f)
		{
			BellCd = 5.f;
			const float Radius = 2400.f + 500.f * StackScale(N);
			for (FXpDrop& D : Trip.Drops)
			{
				if (D.Fly < 0.f && FVector::Dist2D(D.At, At) <= Radius) { D.Fly = 0.f; D.FlyFrom = D.At; D.Pace = 2.6f; }
			}
			CurioBang(Trip, At, 8.f + StackScale(N), 22.f * StackScale(N), .26f * StackScale(N), CurioGold, 950.f, "MagnetBell");
			Trip.Noise("OuchBell", At, .9f);
			Note("MagnetBell", TEXT("Cowbell! Stars coming in"), CurioGold);
		}

		// 20. NitroSticker: holding top speed for 4s lights an afterburner trail and boosts fire rate.
		if (const int32 N = Meta.Souvenir("NitroSticker"); N > 0)
		{
			if (FastHeld >= 4.f && TurboLeft <= 0.f)
			{
				FastHeld = 0.f;
				TurboLeft = FMath::Min(3.f + .8f * float(N - 1), 6.f);
				Trip.Noise("ParasolBlast", At, .85f);
				Note("NitroSticker", TEXT("Flame decal! Afterburner lit"), CurioFire);
			}
			if (TurboLeft > 0.f)
			{
				TurboLeft = FMath::Max(TurboLeft - Dt, 0.f);
				if ((TurboTick -= Dt) <= 0.f)
				{
					TurboTick = .22f;
					const FVector2f Tail = C - Way * 320.f;
					Fx.Puff(CurioGround(Trip, Tail, 55.f), 220.f, CurioFire, .35f, .65f);
					for (FSurfer* S : Crowd.Gather(Tail, 520.f))
					{
						if (S->bDead) continue;
						S->Burn = FMath::Max(S->Burn, 14.f * StackScale(N) * TripCurios::Power);
						S->BurnUntil = FMath::Max(S->BurnUntil, Now + 2.5);
						S->BurnBy = INDEX_NONE;
					}
				}
			}
		}
		else if (TurboLeft > 0.f)
		{
			TurboLeft = 0.f;
		}
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (Dt <= 0.f || !Trip.Car() || !Trip.Crowd() || !Trip.Fx()) return;
		Did.Read(Trip, Dt);
		const FTripMoves& Moves = PretendTripMoves ? *PretendTripMoves : Did;
		ABuggyPawn& Car = *Trip.Car();
		const FTripMeta& Meta = Trip.Upgrades();
		const FVector2f Way = Moves.Way.IsNearlyZero() ? FVector2f(1.f, 0.f) : Moves.Way;
		const double Now = Trip.Crowd()->Clock();

		Push.Step(Trip, Dt);

		for (auto It = Slipped.CreateIterator(); It; ++It)
		{
			if ((It.Value() -= Dt) <= 0.f) It.RemoveCurrent();
		}
		DashCd = FMath::Max(DashCd - Dt, 0.f);
		BallCd = FMath::Max(BallCd - Dt, 0.f);
		ChickenCd = FMath::Max(ChickenCd - Dt, 0.f);
		BatteryCd = FMath::Max(BatteryCd - Dt, 0.f);
		HornCd = FMath::Max(HornCd - Dt, 0.f);
		BellCd = FMath::Max(BellCd - Dt, 0.f);
		KazooCd = FMath::Max(KazooCd - Dt, 0.f);
		MarshCd = FMath::Max(MarshCd - Dt, 0.f);
		PinataCd = FMath::Max(PinataCd - Dt, 0.f);
		PicnicPassCd = FMath::Max(PicnicPassCd - Dt, 0.f);
		CallLeft = FMath::Max(CallLeft - Dt, 0.f);

		const float SpeedDrop = bFirstMotion ? 0.f : (SpeedWas - Moves.Speed);
		const bool bHardBrake = TripCurios::bPretendBrake || (!bFirstMotion && !Moves.bAir && SpeedWas >= 10.f && (SpeedDrop >= 2.0f || (Car.GetInput().Throttle < -.4f && Moves.Speed >= 8.f)));
		const bool bBoostEnded = bBoostWas && !Moves.bBoost && BoostTime >= .35f;
		if (Moves.bBoost) BoostTime += Dt;
		else BoostTime = 0.f;
		bBoostWas = Moves.bBoost;
		SpeedWas = Moves.Speed;
		bFirstMotion = false;

		if ((Meta.Souvenir("PicnicBox") > 0 || Meta.Souvenir("MagnetBell") > 0) && !Moves.bAir && Moves.Speed < 3.5f) StillSec += Dt;
		else StillSec = 0.f;

		if ((Meta.Souvenir("SpareBattery") > 0 || Meta.Souvenir("NitroSticker") > 0) && !Moves.bAir && Moves.Pace >= .85f) FastHeld += Dt;
		else FastHeld = FMath::Max(FastHeld - Dt * 2.f, 0.f);

		StepFirstFive(Trip, Moves, Dt, Way, bHardBrake);
		StepSecondFive(Trip, Moves, Way, Now, bBoostEnded);
		StepThirdFive(Trip, Moves, Dt, Way, Now);
		StepLastFive(Trip, Moves, Dt, Way, Now);

		const bool bTurboNow = TurboLeft > 0.f;
		if (bTurboNow != bTurboWas)
		{
			bTurboWas = bTurboNow;
			Trip.Meta.Refresh(Trip);
		}
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		if (ShaveCarry > 0) Out.SetNumberField(TEXT("curioShaves"), ShaveCarry);
		if (StarCarry > 0) Out.SetNumberField(TEXT("curioStars"), StarCarry);
		if (KillCarry > 0) Out.SetNumberField(TEXT("curioKills"), KillCarry);
		if (PinataCarry > 0) Out.SetNumberField(TEXT("curioPinata"), PinataCarry);
		if (RamBurst > 0) Out.SetNumberField(TEXT("curioRam"), RamBurst);
		if (RamBurstAge > 0.f) Out.SetNumberField(TEXT("curioRamAge"), RamBurstAge);
		if (TurboLeft > 0.f) Out.SetNumberField(TEXT("curioTurbo"), TurboLeft);
		if (FastHeld > 0.f) Out.SetNumberField(TEXT("curioFast"), FastHeld);
		if (StillSec > 0.f) Out.SetNumberField(TEXT("curioStill"), StillSec);
		if (bHasOmen && OmenLeft > 0.f)
		{
			Out.SetNumberField(TEXT("curioOmenX"), OmenAt.X);
			Out.SetNumberField(TEXT("curioOmenY"), OmenAt.Y);
			Out.SetNumberField(TEXT("curioOmenLeft"), OmenLeft);
		}
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		ClearState();
		Dice.Initialize(Trip.Seed() * 97 + 19);
		const auto Num = [&From](const TCHAR* Key, float Default = 0.f)
		{
			double V = Default;
			return From.TryGetNumberField(Key, V) ? float(V) : Default;
		};
		ShaveCarry = FMath::RoundToInt(Num(TEXT("curioShaves")));
		StarCarry = FMath::RoundToInt(Num(TEXT("curioStars")));
		KillCarry = FMath::RoundToInt(Num(TEXT("curioKills")));
		PinataCarry = FMath::RoundToInt(Num(TEXT("curioPinata")));
		RamBurst = FMath::RoundToInt(Num(TEXT("curioRam")));
		RamBurstAge = Num(TEXT("curioRamAge"));
		TurboLeft = Num(TEXT("curioTurbo"));
		FastHeld = Num(TEXT("curioFast"));
		StillSec = Num(TEXT("curioStill"));
		OmenLeft = Num(TEXT("curioOmenLeft"));
		if (OmenLeft > 0.f)
		{
			OmenAt = FVector2f(Num(TEXT("curioOmenX")), Num(TEXT("curioOmenY")));
			bHasOmen = true;
		}
		bTurboWas = TurboLeft > 0.f;
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (!TripCurios::bShow) return;
		float Y = H - 376.f;
		const auto Pill = [&](const FString& Text, const FLinearColor& Accent)
		{
			const float TextW = FMath::Min(float(Measure(Text, Font(EFont::ExtraBold, 23.f)).X), 360.f);
			const float Long = TextW + 34.f;
			const FVector2f At(W - 28.f - Long, Y);
			P.Fill(At, { Long, 40.f }, Ink.CopyWithNewOpacity(.78f), 11.f);
			P.Text(Text, At + FVector2f(17.f, 8.f), EFont::ExtraBold, Fit(Text, EFont::ExtraBold, 23, 360.f), Accent);
			Y -= 46.f;
		};
		if (CallLeft > 0.f && !CallText.IsEmpty()) Pill(CallText, CallColor);
		if (bHasOmen && OmenLeft > 0.f && Trip.Car())
		{
			const FVector CarPos = Trip.Car()->GetActorLocation();
			const int32 Metres = FMath::Max(1, FMath::RoundToInt(FVector2f::Distance(FVector2f(CarPos.X, CarPos.Y), OmenAt) * .01f));
			Pill(FString::Printf(TEXT("Crystal ball: %d m"), Metres), CurioViolet);
		}
		if (TurboLeft > 0.f)
		{
			Pill(FString::Printf(TEXT("Flame decal: %.1fs"), TurboLeft), CurioFire);
		}
	}
};

FTripExtra& TheTripCurios() { static FTripCurios Only; return Only; }

// ---------------------------------------------------------------- F1

namespace
{
	FTunePageMaker CuriosPage(TEXT("Survival curios"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Number(TEXT("How strong the 20 new souvenirs are"), TEXT("%"), "TripCurioPower", 10, 0, 300, 0,
			[] { return TripCurios::Power * 100.f; }, [](double V) { TripCurios::Power = float(V) * .01f; }).Starts(100).EveryCar();
		P.Switch(TEXT("Show souvenir moments on the screen"), "TripCurioSign",
			[] { return TripCurios::bShow; }, [](bool b) { TripCurios::bShow = b; }).Starts(1).EveryCar();
		P.Choice(TEXT("Give one of the 20 souvenirs (Enter)"), NAME_None, [Me]
		{
			TArray<FString> Out;
			const ARoadTrip* T = ARoadTrip::In(Me->World());
			for (const FName N : TripCurios::Names())
			{
				const FTripPart* Part = TripCards::Find(N);
				const int32 Has = T ? const_cast<ARoadTrip*>(T)->Upgrades().Souvenir(N) : 0;
				Out.Add((Part ? Part->Title : N.ToString()) + (Has ? FString::Printf(TEXT(" (has %d)"), Has) : FString()));
			}
			return Out;
		}, [] { return TripCurios::PickIndex; }, [](int32 I) { TripCurios::PickIndex = I; })
			.OnEnter([Me]
			{
				const TArray<FName>& All = TripCurios::Names();
				if (ARoadTrip* T = ARoadTrip::In(Me->World()); T && All.IsValidIndex(TripCurios::PickIndex))
					T->Upgrades().Give(*T, All[TripCurios::PickIndex], 1);
			}).When(OnTrip);
		P.Action(TEXT("Give all 20 souvenirs right now"), [Me]
		{
			if (ARoadTrip* T = ARoadTrip::In(Me->World()))
			{
				for (const FName N : TripCurios::Names()) T->Upgrades().Give(*T, N, 1);
			}
		}, [Me]
		{
			const ARoadTrip* T = ARoadTrip::In(Me->World());
			if (!T) return FString();
			int32 Have = 0;
			for (const FName N : TripCurios::Names()) Have += const_cast<ARoadTrip*>(T)->Upgrades().Souvenir(N) > 0;
			return FString::Printf(TEXT("%d / %d"), Have, TripCurios::Names().Num());
		}).When(OnTrip);
		P.Action(TEXT("Moments triggered in this trip"), [] {}, []
		{
			int32 Total = 0;
			for (const TPair<FName, int32>& Pair : TripCurios::Went) Total += Pair.Value;
			return FString::Printf(TEXT("%d across %d souvenirs"), Total, TripCurios::Went.Num());
		}).OnlyShown().When(OnTrip);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
