#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "TripGround.h"
#include "TripSettings.h"

void ARoadTrip::Visit(int32 Zone)
{
	if (!Land || !Land->AllZones().IsValidIndex(Zone)) return;
	// Search on the actual route. Returning to this place later finds the very same ground.
	const FVector2D Here(Buggy->GetActorLocation());
	const double Step = FEndlessLand::ZoneSize * 50.;
	for (int32 R = 1; R <= 32; ++R)
	{
		for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
		{
			if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R) continue;
			const FVector2D P = Here + FVector2D(X * Step, Y * Step);
			const FLandMix Mix = Land->MixAt(P);
			if (Mix.Main != Zone || Mix.Num != 1) continue;
			FVector Where(P.X, P.Y, Land->Height(P) + 145.f);
			Ground->PrepareLanding(Where);
			Buggy->PlaceAt(Where, FVector::ForwardVector);
			return;
		}
	}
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
	const int32 Bonus = FMath::RoundToInt(TripSettings::Tricks * (1 + Chain + Flips * 4) * (Touch.BigAir() ? 2 : 1));
	if (Bonus > 0)
	{
		TakeStars(Bonus, 0);
		Say(FString::Printf(TEXT("Clean landing   /   +%d XP"), Bonus));
	}
	Chain = 0; ChainLeft = 0.f;
	if (Flips) Weapons->FireNow();
	if (TripSettings::bPowers && Land->AllZones()[ZoneIndex].Name == "Ski")
	{
		Blast(18.f, 50.f + 30.f * Flips);
		Effects->Splash(Buggy->GetActorLocation(), 1.4f, EFxLook::Snow);
	}
}

void ARoadTrip::ChangeLand(float Dt)
{
	const FVector At = Buggy->GetActorLocation();
	const FVector2D XY(At);
	const FLandMix Mix = Land->MixAt(XY);
	const FLandZone& Zone = Land->AllZones()[Mix.Main];
	const FBuggyState& State = Buggy->GetState();
	if (ZoneIndex != Mix.Main) Say(Zone.DisplayName);
	ZoneIndex = Mix.Main;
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
		const auto& Left = Land->ZoneAt(FVector2D(Ahead(260.f, -200.f)));
		const auto& Right = Land->ZoneAt(FVector2D(Ahead(260.f, 200.f)));
		Forecast = Left.Name == Right.Name ? TEXT("Ahead   ") + Left.DisplayName :
			TEXT("<  ") + Left.DisplayName + TEXT("     /     ") + Right.DisplayName + TEXT("  >");
	}
	FMapForces Forces;
	float Through = 1.f;
	const float Pool = Land->PoolShare(XY, Mix, Land->Height(XY));
	if (TripSettings::bPowers)
	{
		for (int32 i = 0; i < Mix.Num; ++i)
		{
			const FLandZone& Z = Land->AllZones()[Mix.Zone[i]];
			Forces.Grip += Mix.Share[i] * (FMath::Lerp(Z.Grip, Z.PoolGrip, Pool) - 1.f);
			Forces.AirGravity += Mix.Share[i] * (Z.AirGravity - 1.f);
			if (Z.Name == "Ship") Forces.Pull.Y += Mix.Share[i] * 260.f * FMath::Sin(News.RoundSeconds * .85f);
		}
		const FVector2f Belt = Land->Belt(XY, Mix) * TripSettings::Belts * 100.f;
		Forces.Carry = FVector(Belt.X, Belt.Y, 0.);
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
	}
	bWasBoosting = State.bBoosting;
	Buggy->SetPlace(Forces);
	Buggy->SetThrough(Through);
	if (const int32 Trees = Ground->TakeKnocked()) Buggy->AddBoost(Trees * TripSettings::Knock);
	StopStep(Dt);
}
