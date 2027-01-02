#include "RoadTrip.h"
#include "SoundBoard.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "MapTables.h"
#include "TripGround.h"
#include "ModeMusic.h"
#include "TripDrive.h"
#include "TripSettings.h"

void ARoadTrip::Visit(int32 Zone)
{
	if (!Land || !Ground || !Land->AllZones().IsValidIndex(Zone)) return;
	// Every move is new land, also the second time in the same kind, and the same trip always finds the same.
	Land = MakeShared<FEndlessLand>(RoundSeed * 31 + ++Moves, Land->AllZones(), Zone);
	Ground->Change(Land);
	Weapons->ForgetFloors();
	Surfers->ForgetGround();
	Dress();
	Exits.Close();
	Shows.NewLand();
	const FTransform To = Land->Start();
	Buggy->PlaceAt(To.GetLocation(), To.GetRotation().GetForwardVector());
	// Patches have the same numbers in every land.
	DoneStops.Reset();
	StopPatch = FIntPoint(MAX_int32, MAX_int32);
	StopHeld = 0.f;
}

FString ARoadTrip::StopLabel(int32 Zone) const
{
	if (Zone == ZoneIndex) return TEXT("Here");
	return SeenZones & (1 << Zone) ? TEXT("Visited") : TEXT("New");
}

void ARoadTrip::Blast(float Metres, float Damage)
{
	const FVector P = Buggy->GetActorLocation();
	const float Radius = Metres * 100.f;
	for (FSurfer* S : Surfers->Gather(FVector2f(P.X, P.Y), Radius))
		Surfers->Hurt(*S, Damage, { INDEX_NONE, "Ram" });
	Effects->Ring(P, Radius, FLinearColor(.22f, .86f, 1.f), .4f);
}

void ARoadTrip::Landed(const FBuggyLanding& Touch, float Earned)
{
	if (IsOver() || !Ground || !Weapons) return;
	CarLanded(Touch, Earned);
	Meta.Landed(*this, Touch);
	if (!Touch.bClean) { Chain = 0; ChainLeft = 0.f; return; }
	if (Touch.AirTime < .33f) return;
	const int32 Flips = FMath::FloorToInt(FMath::Abs(Touch.Flips) + .3f);
	// Late in a trip a level costs thousands, so a landing is worth a small share of it: one in 1,250 for each point.
	const int32 Points = (1 + Chain + Flips * 4) * (Touch.BigAir() ? 2 : 1);
	const int32 Bonus = FMath::RoundToInt(TripSettings::Tricks * Points * FMath::Max(1.f, Need() * .0008f));
	if (Bonus > 0)
	{
		TakeStars(Bonus, 0);
		// Every little hop has its sound. Only the ones worth telling about say so.
		if (Points > 1) Say(FString::Printf(TEXT("Clean landing   /   +%d XP"), Bonus));
		if (Sounds) Sounds->Play("TripLandClean", nullptr, 1.f, 1.f + .05f * FMath::Min(Chain + Flips, 6));
	}
	Chain = 0; ChainLeft = 0.f;
	if (Flips) Weapons->FireNow();
	if (TripSettings::bPowers && Land->AllZones()[ZoneIndex].Name == "Ski")
	{
		Blast(18.f, 50.f + 30.f * Flips);
		Effects->Splash(Buggy->GetActorLocation(), 1.4f, EFxLook::Snow);
	}
	// In the park every clean landing sets off a ring of fireworks.
	if (TripSettings::bPowers && Land->AllZones()[ZoneIndex].Name == "Park")
	{
		Blast(13.f, 45.f + 30.f * Flips);
		const FLinearColor Sparks[] = { FLinearColor(1.f, .28f, .5f), FLinearColor(1.f, .72f, .2f), FLinearColor(.25f, .8f, 1.f), FLinearColor(.55f, 1.f, .45f), FLinearColor(.75f, .45f, 1.f) };
		const FVector P = Buggy->GetActorLocation();
		for (int32 i = 0; i < 5; ++i)
		{
			const float A = i * UE_TWO_PI / 5.f + News.RoundSeconds;
			Effects->Burst(P + FVector(FMath::Cos(A) * 800., FMath::Sin(A) * 800., 520.), 26, 2.f, Sparks[i], Sparks[(i + 2) % 5], 1.6f, 420.f);
		}
		Noise("LootDrop", P);
	}
}

namespace
{
	// The lands drive like today's maps, so these are the maps' own numbers from F1.
	const FMapValue MoonAir(TEXT("Moon"), TEXT("AirGravity")), MoonGround(TEXT("Moon"), TEXT("GroundGravity")), MoonFlip(TEXT("Moon"), TEXT("FlipAfter"));
	const FMapValue Lean(TEXT("Ship"), TEXT("Lean")), LeanEvery(TEXT("Ship"), TEXT("Every")), LeanOver(TEXT("Ship"), TEXT("LeanOver")), LeanStay(TEXT("Ship"), TEXT("LeanStay")),
		LeanPulls(TEXT("Ship"), TEXT("CarShare")), LeanSlides(TEXT("Ship"), TEXT("CarSlides"));

	/** How far the deck leans, in degrees: slowly over, a while there, slowly back, and the next time to the other side. */
	float DeckLean(float Seconds)
	{
		const float To = FMath::Max(LeanOver.Get(), .5f), Stay = LeanStay, Every = FMath::Max(LeanEvery.Get(), 2.f * To + Stay);
		const int32 Turn = FMath::FloorToInt32(Seconds / Every);
		const float T = Seconds - Turn * Every;
		const float K = T < To ? T / To : T < To + Stay ? 1.f : FMath::Max(1.f - (T - To - Stay) / To, 0.f);
		return Lean * K * K * (3.f - 2.f * K) * (Turn % 2 ? -1.f : 1.f);
	}
}

void ARoadTrip::ChangeLand(float Dt)
{
	const FVector At = Buggy->GetActorLocation();
	const FVector2D XY(At);
	const FLandMix Mix = Land->MixAt(XY);
	const FLandZone& Zone = Land->AllZones()[Mix.Main];
	const FBuggyState& State = Buggy->GetState();
	if (ZoneIndex != Mix.Main) { Say(Zone.DisplayName); if (News.RoundSeconds > 3.f) Noise2D("TripNewLand"); }
	SongHere = ZoneIndex == Mix.Main ? SongHere + Dt : 0.f;
	ZoneIndex = Mix.Main;
	if (SongVisits.IsEmpty()) { SongVisits.Init(0, Land->AllZones().Num()); SongVisits[SongZone = ZoneIndex] = 1; }
	else if (!BossId && (SongTime += Dt) > 72.f * FModeMusic::TripRounds && SongZone == ZoneIndex) { SongTime = 0.f; ++SongVisits[SongZone]; } // the same song for a quarter of an hour is no fun
	else if (SongZone != ZoneIndex && SongHere > 4.f && !BossId) { SongTime = 0.f; ++SongVisits[SongZone = ZoneIndex]; } // never in the middle of a boss's song
	const int32 Stamp = 1 << ZoneIndex;
	if (!(SeenZones & Stamp))
	{
		SeenZones |= Stamp;
		if (News.RoundSeconds > 1.f) { TakeStars(4, 0); Buggy->AddBoost(.4f); }
	}
	// A hint to the left and right lets the player aim at different zones before the border.
	if ((NextForecast -= Dt) <= 0.f)
	{
		NextForecast = .5f;
		bBorder = Land->ZoneAt(FVector2D(Ahead(130.f, 0.f))).Name != Zone.Name;
		const auto& Left = Land->ZoneAt(FVector2D(Ahead(260.f, -200.f)));
		const auto& Right = Land->ZoneAt(FVector2D(Ahead(260.f, 200.f)));
		Forecast = Left.Name == Right.Name ? TEXT("Ahead   ") + Left.DisplayName :
			TEXT("<  ") + Left.DisplayName + TEXT("     /     ") + Right.DisplayName + TEXT("  >");
	}
	FMapForces Forces;
	float Through = 1.f, Tilt = 0.f;
	const float Pool = Land->PoolShare(XY, Mix, Land->Height(XY));
	if (TripSettings::bPowers)
	{
		for (int32 i = 0; i < Mix.Num; ++i)
		{
			const FLandZone& Z = Land->AllZones()[Mix.Zone[i]];
			Forces.Grip += Mix.Share[i] * (FMath::Lerp(Z.Grip, Z.PoolGrip, Pool) - 1.f);
			if (Z.Name == "Moon")
			{
				Forces.AirGravity += Mix.Share[i] * (MoonAir - 1.f);
				Forces.GroundGravity += Mix.Share[i] * (MoonGround - 1.f);
				if (Mix.Zone[i] == Mix.Main) Forces.FlipMinAir = MoonFlip;
			}
			else Forces.AirGravity += Mix.Share[i] * (Z.AirGravity - 1.f);
			if (Z.Name == "Ship") Tilt = Mix.Share[i] * DeckLean(News.RoundSeconds);
		}
		const FVector2f Belt = Land->Belt(XY, Mix) * TripSettings::Belts * 100.f;
		// In the air the deck's lean pulls, but not all through a long flight. On the ground the car slides down a little.
		Forces.Pull.Y = -981.f * FMath::Sin(FMath::DegreesToRadians(Tilt)) * LeanPulls / 100.f * FMath::Clamp(3.f - State.AirTime, 0.f, 1.f);
		Forces.Carry = FVector(Belt.X, Belt.Y - Tilt / 6.f * LeanSlides * 100.f, 0.);
		TripDrive::Add(*Land, XY, Mix, Pool, *Buggy, Dt, Forces);
		// A runway is for taking off.
		if (State.GroundedWheels) Buggy->AddBoost(Dt * .3f * Land->Runway(XY, Mix));
		if (Zone.Pattern == ELandPattern::Fields && State.GroundedWheels && Land->InField(XY)) Through = .86f;
		TraitTime -= Dt;
		if (Zone.Name == "Coast" && State.bBoosting && !bWasBoosting && TraitTime <= 0.f)
		{
			Blast(6.f, 14.f); TraitTime = 1.f;
		}
		else if (Zone.Name == "Redwater" && State.bDrifting && TraitTime <= 0.f)
		{
			Blast(9.f, 18.f); TraitTime = .65f;
		}
		else if (Zone.Name == "Dam" && State.bBoosting && !bWasBoosting && TraitTime <= 0.f)
		{
			// Boost throws up a wall of water. The car stays on the ground, like in the rounds.
			Blast(7.f, 16.f); TraitTime = 1.f;
			Effects->Splash(Buggy->GetActorLocation(), 1.2f);
		}
		else if (Zone.Name == "Corn" && State.Velocity.Size2D() > 600. && TraitTime <= 0.f)
		{
			const FVector2f Back = Ahead(-5.f);
			for (FSurfer* S : Surfers->Gather(Back, 740.f))
			{
				S->Burn = FMath::Max(S->Burn, 15.f);
				S->BurnUntil = FMath::Max(S->BurnUntil, Surfers->Clock() + 2.);
			}
			Effects->Splash(FVector(Back.X, Back.Y, FloorAt(Back)), .48f, EFxLook::Heat);
			TraitTime = .25f;
		}
		// In the city every car you kick out of the way sets off all your weapons.
		else if (Zone.Name == "City" && Toys.Kicked && TraitTime <= 0.f)
		{
			Weapons->FireNow(); TraitTime = .2f;
		}
		// Yawning is catching. In bed everybody around the car stops for a moment now and then.
		else if (Zone.Name == "Nap" && TripSettings::Yawn > 0.f && TraitTime <= 0.f)
		{
			const FVector2f Here = Ahead(0.f);
			int32 Tired = 0;
			for (FSurfer* S : Surfers->Gather(Here, 1900.f)) if (!S->bDead && !S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Surfers->Clock() + 1.7); S->StopClip = ESurferClip::Idle; ++Tired; }
			TraitTime = Tired ? TripSettings::Yawn : 1.f;
			if (Tired) Effects->Ring(FVector(Here.X, Here.Y, FloorAt(Here) + 50.f), 1900.f, FLinearColor(.75f, .68f, 1.f), .7f);
		}
	}
	Toys.Kicked = 0;
	bWasBoosting = State.bBoosting;
	Buggy->SetPlace(Forces);
	Buggy->SetThrough(Through);
	if (const int32 Trees = Ground->TakeKnocked()) Buggy->AddBoost(Trees * TripSettings::Knock);
	Weapons->BallCap = TripSettings::Ball * .5f;
	Weapons->PlainStorms = TripSettings::Storms;
	StopStep(Dt);
}
