#include "StripFx.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Engine/World.h"
#include "FxField.h"
#include "FxStrips.h"
#include "HeightCache.h"
#include "MapActors.h"
#include "Sea.h"
#if __has_include("SnowLook.h")
#include "SnowLook.h"
#endif

namespace
{
	FVector Up(float Z) { return FVector(0.0, 0.0, Z); }

	/** Drops that fly out in arcs. */
	void Drops(const UObject* Where, const FVector& At, int32 Count, float Power, FName Paint, const FVector& Drift)
	{
		for (int32 i = 0; i < Count; ++i)
		{
			const FVector Out = FMath::VRand().GetSafeNormal2D();
			const float Rise = FMath::FRandRange(320.f, 620.f) * Power;
			AFxStrips::Play(Where, FStrip("Water_Drops", At + Out * 60.f + Up(40.f), FMath::FRandRange(0.6f, 1.2f), Paint)
				.Moving(Out * FMath::FRandRange(150.f, 420.f) * Power + Up(Rise) + Drift * 0.5f, 1100.f).Growing(0.4f).Lasting(FMath::Clamp(Rise / 550.f, 0.4f, 1.1f)));
		}
	}

	/** What is under it: the ground, or the sea where that is higher. False when it is high up in the air. */
	bool Standing(const UObject* Where, const FVector& At, FVector& Foot, TOptional<float> KnownGroundZ = {})
	{
		const UWorld* W = Where->GetWorld();
		Foot = At;
		bool bFound = false;
		if (KnownGroundZ.IsSet())
		{
			const double KnownZ = double(*KnownGroundZ);
			if (KnownZ >= At.Z - 250.0 && KnownZ <= At.Z + 100.0)
			{
				Foot.Z = KnownZ;
				bFound = true;
			}
		}
		else if (FHeightCache::bEnabled)
		{
			if (const FHeightCache* Cache = FHeightCache::For(W))
			{
				float CachedZ = 0.f;
				bool bUneven = false;
				const bool bSurface = Cache->TrySurface(W, FVector2f(float(At.X), float(At.Y)), float(At.Z), CachedZ, &bUneven);
				const bool bInReach = double(CachedZ) >= At.Z - 250.0 && double(CachedZ) <= At.Z + 100.0;
				if (bSurface && !bUneven && bInReach)
				{
					Foot.Z = double(CachedZ);
					bFound = true;
				}
				else if (bSurface || At.Z - 250.0 < double(FHeightCache::DeepestCm))
				{
					// A step, a kerb or an edge: the map only has the average of the square metre, which can be half a metre off.
					// Or the map found something up to 3 m above, like a bridge's railing, where a splash only looks 1 m up.
					// Or the ground is deeper than the map looks, like the Moon's low plains. Here a ray is worth it.
					FHitResult Hit;
					bFound = W->LineTraceSingleByObjectType(Hit, At + Up(100.f), At - Up(250.f), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(StripFoot), false));
					if (bFound) Foot = Hit.ImpactPoint;
				}
			}
			else
			{
				FHitResult Hit;
				bFound = W->LineTraceSingleByObjectType(Hit, At + Up(100.f), At - Up(250.f), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(StripFoot), false));
				if (bFound) Foot = Hit.ImpactPoint;
			}
		}
		else
		{
			FHitResult Hit;
			bFound = W->LineTraceSingleByObjectType(Hit, At + Up(100.f), At - Up(250.f), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(StripFoot), false));
			if (bFound) Foot = Hit.ImpactPoint;
		}
		const ASea* Sea = ASea::Get(W);
		const double Level = Sea ? Sea->GetActorLocation().Z : 0.0;
		if (Sea && FMath::Abs(At.Z - Level) < 250.0 && (!bFound || Level > Foot.Z)) { Foot.Z = Level; bFound = true; }
		return bFound;
	}

	FName SandOf(const UObject* Where)
	{
		static const FName Beach("BeachSand"), Red("RedSand"), Snow("Snow"), Dirt("RoadDust"), Cheese("MoonCheese");
		const UWorld* W = Where->GetWorld();
#if __has_include("SnowLook.h")
		if (SnowLook::IsOn(W)) return Snow;
#endif
		const FName Map = ADriveMap::NameOf(W);
		return Map == "Moon" ? Cheese : Map == "Corn" || Map == "ShortCut" ? Dirt : ADriveMap::IsDesert(W) ? Red : Beach;
	}
}

bool StripFx::Splash(const UObject* Where, const FVector& At, float Power, EFxLook Look, const FVector& Drift, TOptional<float> KnownGroundZ)
{
	if (Look == EFxLook::Heat || !AFxStrips::On(Where)) return false;
	// Finding the ground takes a trace, so first whether anybody would see it. The foot is at most 2.5 m from At, and drops start a little beside it.
	if (!AFxStrips::Shows(Where, At, 350.f)) return AFxStrips::Instead(Where);
	// Callers aim at the middle of a surfer or higher. The picture stands on the ground.
	FVector Foot;
	const bool bStands = Standing(Where, At, Foot, KnownGroundZ);
	const float Size = FMath::Clamp(0.28f + 0.42f * Power, 0.3f, 1.7f);
	if (Look != EFxLook::Water)
	{
		static const FName Snow("Snow"), Ice("Ice");
		AFxStrips::Play(Where, FStrip("Slush_Splat", Foot, Size, Look == EFxLook::Ice ? Ice : Snow).Moving(Drift * 0.15f, 0.f, 3.f));
		return AFxStrips::Instead(Where);
	}
	AFxStrips::Play(Where, FStrip("Water_Splash", Foot, Size).Moving(Drift * 0.15f, 0.f, 3.f));
	if (Power >= 0.7f)
	{
		if (bStands) AFxStrips::Play(Where, FStrip("Water_Ring", Foot, Size * 1.2f));
		Drops(Where, Foot, FMath::Clamp(FMath::RoundToInt(3.f * Power), 2, 6), FMath::Min(0.7f + 0.3f * Power, 1.4f), NAME_None, Drift);
	}
	if (Power >= 1.5f && bStands) AFxStrips::Play(Where, FStrip("Foam_Patch", Foot, Size).Later(0.35f));
	return AFxStrips::Instead(Where);
}

bool StripFx::CarHitsWater(const ABuggyPawn* Car, const FVector& At, const FVector& Velocity, float Power)
{
	if (!AFxStrips::On(Car)) return false;
	const FVector Way = Velocity.GetSafeNormal2D(UE_SMALL_NUMBER, Car->GetActorForwardVector()), Side(-Way.Y, Way.X, 0.0);
	const float Size = 0.55f + 0.35f * Power;
	AFxStrips::Play(Car, FStrip("Water_Ring", At + Way * 80.f, Size * 1.6f));
	// One to each side of the nose, so the car and the road between them stay in sight.
	for (const float S : { -1.f, 1.f })
	{
		AFxStrips::Play(Car, FStrip("Water_Splash", At + Way * 110.f + Side * (S * 175.f), Size).Mirrored(S < 0.f).Moving(Velocity * 0.6f + Side * (S * 120.f), 0.f, 1.5f));
		AFxStrips::Play(Car, FStrip("Foam_Patch", At + Velocity * 0.15f + Side * (S * 150.f), Size * 1.1f).Later(0.3f));
	}
	Drops(Car, At + Way * 120.f, FMath::RoundToInt(4.f + 4.f * Power), 0.8f + 0.4f * Power, NAME_None, Velocity);
	return AFxStrips::Instead(Car);
}

bool StripFx::WaveBreaks(const UObject* Where, const FVector& Middle, float Yaw, float Arc, float Reach, TFunctionRef<float(const FVector2f&)> Floor)
{
	if (!AFxStrips::On(Where)) return false;
	const int32 N = FMath::Clamp(FMath::RoundToInt(FMath::DegreesToRadians(Arc) * Reach / 380.f), 3, 14);
	for (int32 i = 0; i < N; ++i)
	{
		const float Off = Arc * ((i + 0.5f) / N - 0.5f), A = FMath::DegreesToRadians(Yaw + Off);
		const FVector2f P(Middle.X + FMath::Cos(A) * Reach, Middle.Y + FMath::Sin(A) * Reach);
		const FVector At(P.X, P.Y, Floor(P));
		AFxStrips::Play(Where, FStrip("Foam_Patch", At, 0.9f).Later(FMath::FRand() * 0.08f));
		// Straight ahead only the flat foam, so you see where you drive.
		if (FMath::Abs(Off) > 14.f) AFxStrips::Play(Where, FStrip("Water_Splash", At, FMath::FRandRange(0.45f, 0.65f)).Moving(FVector(FMath::Cos(A), FMath::Sin(A), 0.0) * 260.0, 0.f, 3.f).Later(FMath::FRand() * 0.08f));
	}
	return AFxStrips::Instead(Where);
}

// ---------------------------------------------------------------- ready to use

void StripFx::Strike(const UObject* Where, const FVector& At, float Size, FName Paint)
{
	const int32 First = FMath::RandHelper(2);
	for (int32 i = 0; i < 2; ++i) AFxStrips::Play(Where, FStrip("Bolt_Strike", At, Size, Paint).Picture((First + i) % 2).Later(i * 0.15f));
	AFxStrips::Play(Where, FStrip("Shock_Ring", At, 0.6f * Size, Paint));
	AFxStrips::Play(Where, FStrip("Spark_Burst", At + Up(60.f), 1.1f * Size, Paint).Later(0.05f));
	AFxStrips::Play(Where, FStrip("Shock_Ball", At + Up(110.f), Size, Paint).Later(0.1f).Lasting(0.5f));
}

void StripFx::Explode(const UObject* Where, const FVector& At, float Size)
{
	const FVector Heart = At + Up(150.f * Size);
	AFxStrips::Play(Where, { "Boom", Heart, 0.85f * Size });
	AFxStrips::Play(Where, { "Spark_Burst", Heart, 1.6f * Size });
	AFxStrips::Play(Where, FStrip("Smoke_Puff", Heart + Up(110.f * Size), 1.2f * Size, "DarkSmoke").Moving(Up(120.f)).Later(0.4f));
}

void StripFx::Burn(const UObject* Where, const FVector& At, float Size, float Seconds, FName Paint)
{
	AFxStrips::Play(Where, FStrip("Fire_Glow", At, Size, Paint).Lasting(Seconds));
	for (int32 i = 0; i < 2; ++i) AFxStrips::Play(Where, FStrip("Flame", At + FMath::VRand().GetSafeNormal2D() * 40.f * Size - Up(5.f), Size * (1.f - 0.25f * i), Paint).Picture(i).Mirrored(i > 0).Lasting(Seconds));
	AFxStrips::Play(Where, FStrip("Embers", At + Up(40.f * Size), 0.9f * Size, Paint).Lasting(Seconds));
}

void StripFx::Bolt(const UObject* Where, const FVector& From, const FVector& To, float Clock, FName Paint, float Size) { AFxStrips::Line(Where, { "Bolt_Link", From, Size, Paint }, To, Clock); }

void StripFx::Boost(const UObject* Where, const FVector& Pipe, const FVector& Way, float Clock, float Blue, float Size, float Width)
{
	// The blue start is slimmer, so there is a gap between two pipes, and it melts into the orange one.
	const auto Burn = [&](FName Paint, float Solid, float Thin) { if (Solid > 0.02f) AFxStrips::Hold(Where, FStrip("Flame_Jet", Pipe, 0.45f * Size, Paint).Toward(Way).Faded(Solid).Slim(Thin * Width), Clock); };
	Burn("Fire", 1.f - Blue, 0.75f);
	Burn("BlueFire", Blue, 0.5f);
}

// ---------------------------------------------------------------- wheels

bool FWheelStrips::Covers(const UObject* Where, EBuggyGround Ground)
{
	return (Ground == EBuggyGround::Water || Ground == EBuggyGround::Sand || Ground == EBuggyGround::Mud) && AFxStrips::Instead(Where);
}

void FWheelStrips::Advance(const ABuggyPawn* Car, const ASea* Sea, float Dt)
{
	if (!AFxStrips::On(Car)) return;
	const FBuggyState& State = Car->GetState();
	const float Speed = State.Velocity.Size2D() * 0.01f, Wide = Car->Model().DustSize;
	const FVector Right = Car->GetActorRightVector().GetSafeNormal2D();
	Clock += Dt;
	for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		const bool bRear = i > 1;
		const FVector Out = i % 2 ? Right : -Right; // 0 and 2 are the left ones

		// Water: one spray for each wheel that stays with it and grows with the speed.
		const bool bWet = W.bGrounded && W.Ground == EBuggyGround::Water && !Car->IsWheelUp(i);
		if (bWet) { Spot[i] = Car->WheelGround(i); if (Sea) Spot[i].Z = FMath::Max<double>(Sea->GetActorLocation().Z, Spot[i].Z); }
		else Spot[i] += State.Velocity * Dt;
		const float Want = bWet ? FMath::Clamp((Speed - 2.f) / 14.f, 0.f, 1.f) * (State.bDrifting || State.bBoosting ? 1.25f : 1.f) : 0.f;
		Wet[i] = FMath::FInterpTo(Wet[i], Want, Dt, bWet ? 9.f : 7.f);
		if (Wet[i] > 0.04f)
			AFxStrips::Hold(Car, FStrip("Water_Spray", Spot[i] + Out * 15.f, (bRear ? 0.5f : 0.36f) * (0.4f + 0.6f * Wet[i]) * Wide).Picture(0).Toward(Out).Faded(FMath::Min(Wet[i] * 4.f, 1.f)), Clock + i * 0.17f);

		// Sand and mud: a new kick every few moments, only from the rear wheels, and it falls behind.
		Rest[i] -= Dt;
		if (!bRear || !W.bGrounded || Rest[i] > 0.f || Speed < 4.f || (W.Ground != EBuggyGround::Sand && W.Ground != EBuggyGround::Mud)) continue;
		const bool bMud = W.Ground == EBuggyGround::Mud;
		const float Full = FMath::Clamp((Speed - 4.f) / 14.f, 0.f, 1.f), More = State.bDrifting ? 1.3f : 1.f;
		Rest[i] = FMath::Lerp(0.26f, 0.15f, Full) / More * FMath::FRandRange(0.85f, 1.15f);
		static const FName MudPaint("Mud");
		AFxStrips::Play(Car, FStrip(bMud ? "Mud_Kick" : "Sand_Kick", Car->WheelGround(i) + Out * 15.f, (bMud ? 0.3f : 0.4f) * (0.6f + 0.4f * Full) * More * Wide, bMud ? MudPaint : SandOf(Car))
			.Picture(0).Toward(Out).Moving(State.Velocity * 0.8f, 0.f, 0.8f).Growing(1.25f).Faded(bMud ? 1.f : 0.8f));
	}
}
