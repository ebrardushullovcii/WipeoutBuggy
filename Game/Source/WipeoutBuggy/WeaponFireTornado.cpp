#include "WeaponStorm.h"
#include "Components/PrimitiveComponent.h"
#include "LootField.h"
#include "RoundGame.h"

/**
 * Fire tornado: tornado drift and fire trail. The tornado is a flamenco dancer with a skirt of flames, and whoever comes close has to dance along on hot feet.
 * Round effect, Olé!: drive into her, and she spins the car round and throws it over the houses into the thickest crowd.
 */
class FFireTornadoAct : public FStormAct
{
	/** The car in her arms and in the air. T is below 0 while there is no throw. */
	struct FThrow { float T = -1, Long = 0, Off = 0, High = 0, Turn = 0; int32 Target = 0; FVector Mid = FVector::ZeroVector, To = FVector::ZeroVector; };
	FThrow Ole;
	double NextOle = 0;

	/** She lets go at 0.72 s, like in the sound. */
	static constexpr float Holds = 0.72f, ShortestFlight = 1.6f, SpinsRound = 900.f;
	/** New ones start next to the car. So the car has to get away from her once before she catches it, or nobody could ever drive in peace. */
	static constexpr float MustLeave = 400.f;
	static constexpr float DanceReach = 1.5f;

	virtual const FLook& Style() const override
	{
		static const FLook L = { "FireTornado", "FireTornado_Appear", "FireTornado_Loop", "FireTornado_Vanish", "fire_tornado_start", "fire_tornado_loop", "fire_tornado_end", 600.f, FLinearColor(1.f, 0.42f, 0.08f), 4, FLinearColor(1.f, 0.12f, 0.02f) };
		return L;
	}
	virtual void Singe(FSurfer& S) override { S.HotUntil = FMath::Max(S.HotUntil, Now() + 1.2); }

	virtual void Whirl(FStorm& S, float Dt) override
	{
		const double T = Now();
		// The audience around her can't help it.
		if (T >= S.Next) for (FSurfer* V : Near(S.At, S.W.Radius * DanceReach, S.W)) V->HotUntil = FMath::Max(V->HotUntil, T + Portion + 0.2);
		if (S.bSeen && FMath::FRand() < Dt * 18.f)
		{
			const float A = FMath::FRand() * 2.f * PI;
			Fx().Puff(S.At + FVector(FMath::Cos(A), FMath::Sin(A), 0) * S.W.Radius * 0.8f + Skyward(20), 38.f, FMath::RandBool() ? Fiery : Sun, 0.45f, 0.9f, 2.5f, FVector(-FMath::Sin(A), FMath::Cos(A), 0.8f) * 420.f);
		}
		if (!EffectOn() || !Car()) return;
		const float Away = FVector::Dist2D(S.At, CarAt()), Catches = Far(TEXT("CatchMetres"));
		if (Away > Catches + MustLeave) S.bLeft = true;
		if (S.bLeft && Away <= Catches && T >= NextOle && FMath::Abs(S.At.Z - CarAt().Z) < 800.) Grab(S.At);
	}

public:
	virtual TArray<FName> Pieces() const override { return { "FireTornado" }; }
	virtual FPartClips Part() const override { return { Out() ? TEXT("SauceDancer_Dance") : TEXT("SauceDancer_Idle"), TEXT(""), 1.f }; }
	virtual void Clear() override { FStormAct::Clear(); Ole = FThrow(); NextOle = 0; FCarSafe::Until = -1.0; }

	virtual void Move(float Dt) override
	{
		FStormAct::Move(Dt);
		if (AskedFor() && Car()) Grab(Out() ? Storms[0].At : CarAt() + Car()->GetActorRightVector() * 450.);
		if (Ole.T >= 0.f) Fly(Dt);
	}

private:
	/** Catches the car, if there is a crowd to throw it at. */
	void Grab(const FVector& Mid)
	{
		if (Ole.T >= 0.f || !Car()->IsFree() || !Fighting()) return;
		const FVector C = CarAt();
		const FVector2f Me = CarFlat();
		const float Closest = Far(TEXT("NearMetres")), Radius = Far(TEXT("LandRadius"));
		const FSurfer* S = Choose(Near(Me, Far(TEXT("FarMetres")), Shot()), 30, [&](const FSurfer& O)
		{
			if (O.Info->bFlies || FVector2f::Distance(O.Flat(), Me) < Closest) return -1.f;
			return float(Around(O.Flat(), Radius));
		});
		if (!S || S->Info->bFlies || FVector2f::Distance(S->Flat(), Me) < Closest) return;
		Ole = FThrow();
		Ole.T = 0.f; Ole.Target = S->Id; Ole.Mid = Mid;
		Ole.Long = FMath::Max(FVector2f::Distance(S->Flat(), Me) / FMath::Max(Far(TEXT("Speed")), 100.f), ShortestFlight);
		Ole.To = Landing(*S, Holds + Ole.Long);
		Ole.Turn = YawAlong(C - Mid);
		Ole.Off = FMath::Clamp(float(FVector::Dist2D(C, Mid)), 350.f, 1200.f);
		Ole.High = C.Z;
		NextOle = Now() + FMath::Max(Effect(TEXT("Every")), 3.f);
		FCarSafe::Until = Now() + Holds + Ole.Long + Effect(TEXT("SafeSeconds"));
		Say("ole_throw", C);
		Shake(C, 0.5f);
	}

	/** A free spot of the chests in the middle of the crowd. If there is none, where a surfer walks there is no house and no water either. */
	FVector Landing(const FSurfer& S, float Seconds) const
	{
		const FVector Mid = Lead(S, Seconds);
		FVector Best = Mid;
		float Least = Far(TEXT("LandRadius")) * 0.6f;
		if (const ALootField* L = Round().Loot())
			for (const FTransform& P : L->AllPlaces())
				if (const float D = FVector::Dist(P.GetLocation(), Mid); D < Least) { Least = D; Best = P.GetLocation(); }
		return Best;
	}

	void Fly(float Dt)
	{
		ABuggyPawn* C = Car();
		UPrimitiveComponent* Hull = C ? Cast<UPrimitiveComponent>(C->GetRootComponent()) : nullptr;
		if (!Hull || Round().IsOver() || !C->IsFree()) { Ole.T = -1.f; return; }
		const float Step = FMath::Clamp(Dt, 0.002f, 0.05f);
		Ole.T += Dt;
		const FVector At = CarAt();
		if (Ole.T < Holds)
		{
			// Round and round in her arms, faster and higher, and out towards the crowd.
			const float U = Ole.T / Holds;
			Ole.Turn += SpinsRound * (0.4f + 1.2f * U) * Dt;
			Ole.Off = FMath::FInterpTo(Ole.Off, 480.f, Dt, 5.f);
			const FVector Want = FVector(Ole.Mid.X, Ole.Mid.Y, Ole.High + 60.f + 320.f * Eased(U)) + Toward(Ole.Turn) * Ole.Off;
			Hull->SetPhysicsLinearVelocity(((Want - At) / Step).GetClampedToMaxSize(6500.));
			Hull->SetPhysicsAngularVelocityInDegrees(FVector(0, 0, SpinsRound));
			if (FMath::FRand() < Dt * 40.f) Fx().Puff(At, 60.f, Fiery, 0.5f, 0.9f, 2.5f);
			return;
		}
		const float Left = Holds + Ole.Long - Ole.T;
		// Follows the crowd for the first half of the flight.
		if (const FSurfer* S = Who(Ole.Target); S && Left > Ole.Long * 0.5f) Ole.To = FMath::VInterpTo(Ole.To, Landing(*S, Left), Dt, 4.f);
		const FVector To = Ole.To + Skyward(110);
		const bool bDown = Ole.T > Holds + 0.6f && (C->GetState().GroundedWheels > 0 || At.Z < Floor(CarFlat(), At.Z) + 130.f) && Left < Ole.Long * 0.5f;
		if (Left <= 0.04f || bDown) { Land(); return; }
		// Straight there on a high arc, however the air pulls at the car.
		const float G = C->Tuning().Gravity * 100.f;
		const FVector Way = (To - At) / Left;
		Hull->SetPhysicsLinearVelocity(FVector(Way.X, Way.Y, Way.Z + 0.5f * G * Left));
		// Comes down on its wheels, looking the way it flies.
		const FRotator Now2 = C->GetActorRotation();
		const float Turns = Left > 0.7f ? 420.f * FMath::Min(Left - 0.7f, 1.f) : FMath::Clamp(FMath::FindDeltaAngleDegrees(float(Now2.Yaw), YawAlong(Way)) * 6.f, -500.f, 500.f);
		const FVector Upright = FVector::CrossProduct(C->GetActorUpVector(), FVector::UpVector) * 420.;
		Hull->SetPhysicsAngularVelocityInDegrees(FVector(Upright.X, Upright.Y, Turns));
		if (FMath::FRand() < Dt * 50.f) Fx().Puff(At - Way.GetSafeNormal() * 200., 70.f, FMath::RandBool() ? Fiery : Sun, 0.7f, 0.9f, 2.f);
	}

	void Land()
	{
		Ole.T = -1.f;
		const FVector At = OnFloor(CarFlat(), CarAt().Z);
		const float Radius = Far(TEXT("LandRadius"));
		const FShot W = Shot();
		if (UPrimitiveComponent* Hull = Cast<UPrimitiveComponent>(Car()->GetRootComponent()))
			Hull->SetPhysicsLinearVelocity(Hull->GetPhysicsLinearVelocity() * FVector(0.45, 0.45, 0.2)); // so it stays in the crowd
		FCarSafe::Until = Now() + Effect(TEXT("SafeSeconds"));
		Say("ole_lands", At);
		Fx().Burst(At + Skyward(50), 26, 1.6f, Fiery, Sun, 2.5f);
		Fx().Ring(At, Radius, Fiery, 0.4f);
		Fx().Confetti(At + Skyward(150), 24);
		Shake(At, 0.8f);
		for (FSurfer* S : Near(At, Far(TEXT("DizzyRadius")), W)) if (!S->Info->bBoss) Daze(*S, Effect(TEXT("DizzySeconds")));
		const float Damage = Effect(TEXT("LandDamage"));
		for (FSurfer* S : Near(At, Radius, W))
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(700.f, 1200.f) + Skyward(Dice().FRandRange(800.f, 1300.f));
			Wound(*S, Damage, W, Blow);
		}
	}
};

static TWeaponAct<FFireTornadoAct> FireTornado(TEXT("FireTornado"), TEXT("Dancers"));
static FMergeEffect OleThrow(TEXT("FireTornado"), TEXT("she throws your car into the crowd"));
