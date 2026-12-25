// The moving parts of the two trucks: Fetch's crane, ears, tongue and counter, and Sundae Driver's organ, sign and banana. The same rules as in NewCarLooks.cpp:
// X is the driver's left, Y is ahead, Z is up, in cm. A turn about Aside lifts the front, about Ahead it tips to the left. All limits are from the READMEs of the trucks, inside them nothing touches.
#include "Trucks.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"
#include "NewCarLooks.h"

namespace TruckLooks
{
	const FVector Aside(1, 0, 0), Ahead(0, 1, 0), Upward(0, 0, 1);
	static FQuat Turn(const FVector& Axis, float Degrees) { return FQuat(Axis, FMath::DegreesToRadians(Degrees)); }
	static float Within(float A, float Most) { return FMath::Clamp(A, -Most, Most); }

	struct FKey { float T, Is; };
	/** Between the keys it starts and stops softly. */
	template <int32 N> static float At(const FKey (&Keys)[N], float T)
	{
		for (int32 i = 1; i < N; ++i)
			if (T <= Keys[i].T) { const float A = FMath::Clamp((T - Keys[i - 1].T) / (Keys[i].T - Keys[i - 1].T), 0.f, 1.f); return FMath::Lerp(Keys[i - 1].Is, Keys[i].Is, A * A * (3.f - 2.f * A)); }
		return Keys[N - 1].Is;
	}
	// ---- the hammer throw, as in hammer() in art/tow-truck/source/place.py
	const FKey Out[] = { { 0, 4 }, { .15f, 0 }, { .35f, 74 }, { .72f, 80 }, { .80f, 30 }, { .90f, 10 }, { 1, 4 } }, Curl[] = { { 0, 0 }, { .15f, 0 }, { .35f, 5 }, { .75f, 4 }, { .83f, -16 }, { .92f, 6 }, { 1, 0 } },
		Lift[] = { { 0, 0 }, { .15f, 3 }, { .35f, -4 }, { .74f, -4 }, { .82f, 6 }, { .91f, -2 }, { 1, 0 } }, Sag[] = { { 0, 1 }, { .15f, 1.2f }, { .35f, .5f }, { .74f, .5f }, { .82f, 1.5f }, { 1, 1 } },
		Reel[] = { { 0, 0 }, { .74f, 0 }, { 1, 720 } }, Ears[] = { { 0, 0 }, { .35f, 62 }, { .75f, 68 }, { 1, 0 } }, Flies[] = { { 0, 0 }, { .35f, 30 }, { .75f, 34 }, { 1, 0 } }, Shorts[] = { { 0, 0 }, { .35f, -20 }, { .75f, -20 }, { 1, 0 } };

	// ---- the organ's tune, from art/ice-cream-truck/tune.json: when in seconds, and which scoop. The jingle plays it at .889 of that speed, so the drum goes round every six seconds
	struct FNote { float When; int32 Scoop; };
	const FNote Tune[] = { { 0, 4 }, { .167f, 2 }, { .333f, 3 }, { .5f, 6 }, { .75f, 5 }, { .917f, 4 }, { 1.334f, 5 }, { 1.5f, 3 }, { 1.667f, 4 }, { 1.834f, 7 }, { 2.084f, 6 }, { 2.25f, 5 }, { 2.667f, 4 },
		{ 2.834f, 2 }, { 3.001f, 3 }, { 3.167f, 6 }, { 3.417f, 8 }, { 3.584f, 7 }, { 3.834f, 6 }, { 4.001f, 5 }, { 4.167f, 6 }, { 4.334f, 5 }, { 4.501f, 3 }, { 4.751f, 2 }, { 4.834f, 1 }, { 5.084f, 4 } };
	constexpr float TuneLong = 5.334f, TuneSpeed = .889f, HopLong = .42f, WobbleLong = .18f;
	const FName Scoops[] = { "Scoop_1", "Scoop_2", "Scoop_3", "Scoop_4", "Scoop_5", "Scoop_6", "Scoop_7", "Scoop_8" };
}

void FNewCarLooks::ShowDigit(FName Name, int32 Digit)
{
	FPart* P = Find(Name);
	UStaticMeshComponent* C = P ? Cast<UStaticMeshComponent>(P->Is.Get()) : nullptr;
	if (!C || !P->bReal) return;
	const FString Mesh = FString::Printf(TEXT("Digit_%d"), Digit);
	if (C->GetStaticMesh() && C->GetStaticMesh()->GetName() == Mesh) return;
	const FString Package = FString(FCarModel::Of(Car).Folder) + Mesh;
	if (FPackageName::DoesPackageExist(Package)) C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *(Package + TEXT(".") + Mesh)));
}

void FNewCarLooks::MoveTowTruck(ABuggyPawn& Pawn, float Dt)
{
	using namespace TruckLooks;
	FTruckMoves& M = FTruckMoves::Get();
	const FBuggyState& B = Pawn.GetState();
	const float Wild = FTruckMoves::Wild, Speed = FMath::Min(FMath::Abs(B.ForwardSpeed) / 1500.f, 1.f), Short = FMath::Clamp(Dt, .001f, .05f);
	const float T = FTruckMoves::Hold > 0.f ? FTruckMoves::Hold : M.Hammer;
	const bool bThrows = T >= 0.f;

	// A push from below: the boom nods, the ears flop.
	const float Rising = float(B.Velocity.Z), Push = Rising - WasRising;
	WasRising = Rising;
	if (Push > 60.f) HatSpeed = FMath::Min(HatSpeed + Push * .12f, 60.f);
	HatSpeed += (-Hat * 160.f - HatSpeed * 6.f) * Short;
	Hat = Within(Hat + HatSpeed * Short, 6.f);

	// ---- the hook is heavy, so it swings slower than everything else, and only this far while something may stand on the tail step
	HookSpeed += (FVector2f(-Sway.X, -Sway.Y) * FVector2f(190.f, 130.f) * Wild - Hook * 14.f - HookSpeed * 1.4f) * Short;
	Hook += HookSpeed * Short;
	const FVector2f Free(FMath::Clamp(Hook.X, -3.f, 28.f), Within(Hook.Y, 8.f));
	if (Free.X != Hook.X) HookSpeed.X *= -.3f;
	if (Free.Y != Hook.Y) HookSpeed.Y *= -.3f;
	if ((Hook - Free).Size() > .6f || Push > 260.f) M.bRattle = true;
	Hook = Free;

	const float Back = bThrows ? At(Out, T) : Hook.X, Left = bThrows ? 0.f : Hook.Y, More = bThrows ? At(Curl, T) : Within(HookSpeed.X * .05f, 4.f);
	const float Up = bThrows ? At(Lift, T) : FMath::Clamp(-Hat, -4.f, 6.f);
	const FQuat Boom = Turn(Aside, -Up);
	Set("Slew", FQuat::Identity);
	Set("Boom", Boom);
	// The chain hangs straight down, however the boom stands.
	Set("Hang_1", Boom.Inverse() * Turn(Ahead, -Left) * Turn(Aside, -Back));
	Set("Hang_2", Turn(Aside, -More));
	Set("Hook", Turn(Aside, -More));
	Set("Shorts", Turn(Aside, -(bThrows ? At(Shorts, T) : Within((4.f * FMath::Sin(Clock * 2.3f) + 10.f * Speed * FMath::Sin(Clock * 9.f)) * Wild, 16.f))) * Turn(Ahead, Within(3.f * FMath::Sin(Clock * 1.7f) * Wild, 6.f)));
	if (const FPart* P = Find("Slack"))
		Set("Slack", P->Rest * Turn(Ahead, Within(14.f * Sway.Y * Wild, 25.f)) * P->Rest.Inverse(), FVector::ZeroVector, FVector(1, 1, bThrows ? At(Sag, T) : 1.f + Within(Hat * .03f, .2f)));
	// The winch reels in what is left of the chain.
	Set("Winch", Turn(Aside, bThrows ? -At(Reel, T) : 0.f));
	Pedal = FMath::Fmod(Pedal + Dt * (bThrows ? 900.f : 240.f + (B.bBoosting ? 400.f : 0.f)), 360.f);
	Set("Beacon_L", Turn(Upward, Pedal));
	Set("Beacon_R", Turn(Upward, -Pedal));

	// ---- the dog's own parts. Ears fly in the wind and flop on bumps
	const float Flop = bThrows ? At(Ears, T) : FMath::Clamp((24.f * Speed * (1.f + .25f * FMath::Sin(Clock * 13.f)) + FMath::Abs(Hat) * 7.f) * Wild, 0.f, 70.f);
	const float Lean = bThrows ? 0.f : 14.f * Sway.Y * Wild;
	Set("Ear_R", Turn(Ahead, -FMath::Clamp(Flop - Lean, 0.f, 70.f)));
	Set("Ear_L", Turn(Ahead, FMath::Clamp(Flop + Lean, 0.f, 70.f)));
	const float Fly = bThrows ? At(Flies, T) : 0.f;
	Set("Tongue", Turn(Ahead, bThrows ? Fly * 1.2f : Within((16.f * Speed * FMath::Sin(Clock * 8.f) - 14.f * Sway.Y) * Wild, 38.f)) * Turn(Aside, bThrows ? Fly : FMath::Clamp((4.f + 14.f * Sway.X + 10.f * Speed * FMath::Abs(FMath::Sin(Clock * 6.f))) * Wild, 0.f, 34.f)));
	Set("Tag", Turn(Ahead, bThrows ? Fly : Within((10.f * Speed * FMath::Sin(Clock * 11.f) - 16.f * Sway.Y) * Wild, 34.f)));

	ShowDigit("Count_10", M.Towed / 10 % 10);
	ShowDigit("Count_1", M.Towed % 10);
	const FPart* End = Find("Hook");
	M.bHook = End && End->bReal && End->Is.IsValid();
	M.HookPart = M.bHook ? End->Is.Get() : nullptr;
	if (M.bHook) M.Hook = End->Is->GetComponentTransform().TransformPosition(FVector(0, 0, -62));
}

void FNewCarLooks::MoveIceCream(ABuggyPawn& Pawn, float Dt)
{
	using namespace TruckLooks;
	const FTruckMoves& M = FTruckMoves::Get();
	const FBuggyState& B = Pawn.GetState();
	const float Wild = FTruckMoves::Wild, Speed = FMath::Min(FMath::Abs(B.ForwardSpeed) / 1500.f, 1.f), Short = FMath::Clamp(Dt, .001f, .05f), High = FTruckMoves::ScoopHop * 100.f;

	// ---- the organ: every note throws its scoop out of the cone and catches it again. A giant scoop from the trick makes all of them jump
	if (FTruckMoves::bOrgan) Beats = FMath::Fmod(Beats + Dt * TuneSpeed, TuneLong);
	float Hop[8] = {};
	const auto Throw = [&Hop, High](int32 i, float Since)
	{
		if (Since < 0.f) return;
		if (const float U = Since / HopLong; U < 1.f) Hop[i] = FMath::Max(Hop[i], High * 4.f * U * (1.f - U));
		else if (const float W = (Since - HopLong) / WobbleLong; W < 1.f) Hop[i] = FMath::Max(Hop[i], High * .15f * 4.f * W * (1.f - W));
	};
	if (FTruckMoves::bOrgan) for (const FNote& N : Tune) Throw(N.Scoop - 1, FMath::Fmod(Beats - N.When + TuneLong, TuneLong));
	for (int32 i = 0; i < 8; ++i)
	{
		Throw(i, M.Scoop - i * .035f);
		const FPart* P = Find(Scoops[i]);
		// First out of the cone, the way the cone points, and then straight up.
		if (P) Set(Scoops[i], FQuat::Identity, P->Rest.RotateVector(Upward) * FMath::Min(Hop[i], 5.f) + Upward * FMath::Max(Hop[i] - 5.f, 0.f));
	}
	Set("Drum", Turn(Aside, 360.f * Beats / TuneLong));

	// ---- NOW SERVING: hundreds, tens and ones. The next wheel turns along with the last tenth of the one before it, like in every counter
	Shown = FMath::Abs(M.Served - Shown) > 30.f ? float(M.Served) : FMath::FInterpConstantTo(Shown, float(M.Served), Dt, 6.f);
	const float Tens = FMath::FloorToFloat(Shown / 10.f) + FMath::Max(FMath::Fmod(Shown, 10.f) - 9.f, 0.f), Hundreds = FMath::FloorToFloat(Tens / 10.f) + FMath::Max(FMath::Fmod(Tens, 10.f) - 9.f, 0.f);
	Set("Reel_1", Turn(Aside, -36.f * FMath::Fmod(Hundreds, 10.f)));
	Set("Reel_2", Turn(Aside, -36.f * FMath::Fmod(Tens, 10.f)));
	Set("Reel_3", Turn(Aside, -36.f * FMath::Fmod(Shown, 10.f)));

	// ---- the banana nods when it lands, and TOMORROW swings on its hooks
	const float Rising = float(B.Velocity.Z), Push = Rising - WasRising;
	WasRising = Rising;
	if (Push > 60.f) HatSpeed = FMath::Min(HatSpeed + Push * .35f, 190.f);
	HatSpeed += (-Hat * 220.f - HatSpeed * 7.f) * Short;
	Hat = FMath::Clamp(Hat + HatSpeed * Short, 0.f, 14.f);
	if (Hat <= 0.f) HatSpeed = FMath::Max(HatSpeed, 0.f);
	Set("Banana", Turn(Aside, -FMath::Min(Hat * Wild, 14.f)));
	Set("Tomorrow", Turn(Aside, Within((8.f * Speed * FMath::Sin(Clock * 7.f) + 16.f * Sway.X) * Wild, 26.f)));
}
#endif
