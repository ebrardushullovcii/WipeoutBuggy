// The cruise ship leans, its rail bounces you back, its net throws you back, and in wave 19 an ice cube slides over the deck. The numbers come from art/map-ship.
// The ship itself never moves. Only gravity leans, and the picture with it.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "CarModels.h"
#include "FxField.h"
#include "MapTrick.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "ShipAnimals.h"
#include "ShipRest.h"
#include "TowerSquares.h"
#include "TunePanel.h"

namespace ShipTrick
{
	const TCHAR* Ship = TEXT("Ship");
	const FMapValue Lean(Ship, TEXT("Lean")), Every(Ship, TEXT("Every")), Over(Ship, TEXT("LeanOver")), Stay(Ship, TEXT("LeanStay")), Picture(Ship, TEXT("Picture")), CarShare(Ship, TEXT("CarShare")), CarSlides(Ship, TEXT("CarSlides")),
		CrowdPace(Ship, TEXT("CrowdPace")), Drift(Ship, TEXT("Drift")), Stunned(Ship, TEXT("Stunned")), Loose(Ship, TEXT("Loose")), Things(Ship, TEXT("Things")), Bounce(Ship, TEXT("RailBounce")), NetThrow(Ship, TEXT("NetThrow")), SeaThrow(Ship, TEXT("SeaThrow")),
		CubeSize(Ship, TEXT("CubeSize")), CubeLean(Ship, TEXT("CubeLean")), CubeBumps(Ship, TEXT("CubeBumps")), CubeHurts(Ship, TEXT("CubeHurts"));
	const FLinearColor Ice(.62f, .9f, 1.f), Stripe(.1f, .62f, .7f), White(.92f, .95f, .95f), Red(.9f, .2f, .16f);
	const FLinearColor Paints[] = { Stripe, Red, FLinearColor(.95f, .75f, .15f), White };
	constexpr int32 MostThings = 240;

	/**
	 * What cars touch on the ice cube's own model, in metres from its foot: two worn sides, a melted groove right through it, and the shoulders beside that.
	 * A few boxes, because nobody can tell them from the ice. The middle, the size, and how far it tips up along X. From art/map-ship/pieces/ice-cube.
	 */
	struct FIcePart { FVector At, Size; double Tip; };
	constexpr double GrooveFloor = 6.55, GrooveHalf = 3.5, RampFoot = 19.65;
	TArray<FIcePart> IceParts()
	{
		TArray<FIcePart> Out;
		// Extend the four sloping faces through the deck so the groove has no hollow
		// underneath and a car cannot get under a ramp from the side.
		constexpr double Thick = 7.2;
		// A plank whose upper side runs from one point to another, seen from the side.
		const auto Plank = [&](double X0, double Z0, double X1, double Z1, double Wide)
		{
			const double Tip = FMath::Atan2(Z1 - Z0, X1 - X0), Long = FVector2D(X1 - X0, Z1 - Z0).Size();
			Out.Add({ FVector((X0 + X1) * .5 + FMath::Sin(Tip) * Thick * .5, 0., (Z0 + Z1) * .5 - FMath::Cos(Tip) * Thick * .5), FVector(Long, Wide, Thick), FMath::RadiansToDegrees(Tip) });
		};
		Plank(-RampFoot, 0., -5.6, GrooveFloor, 11.4); Plank(5.6, GrooveFloor, RampFoot, 0., 11.4);
		Plank(-5.6, GrooveFloor, 0., 7.05, 7.4); Plank(0., 7.05, 5.6, GrooveFloor, 7.4);
		for (const double Side : { -1., 1. })
		{
			Out.Add({ FVector(0., Side * (6. + GrooveHalf) * .5, 6.), FVector(12., 6. - GrooveHalf, 12.), 0. });
		}
		return Out;
	}

	/** Half the ship's width at X, in metres. The same line as half_width() in art/map-ship/source/design.py. */
	double HalfWidth(double X)
	{
		const double Bow = FMath::Clamp((X - 150.) / 162., 0., 1.), Stern = FMath::Clamp((-262. - X) / 44., 0., 1.);
		return 150. * FMath::Sqrt(1. - FMath::Pow(Bow, 2.6)) * FMath::Sqrt(1. - FMath::Pow(Stern, 3.));
	}
}

class FShipTrick : public FShipAnimals
{
public:
	/** To one side at once, 1 for port and -1 for starboard. */
	void LeanTo(int32 Side) { Low = Side; Cycle = 0.f; }
	/** Degrees right now. Above zero port is the low side, which is -Y in the game. */
	float Angle = 0.f;

	/** For the test at the end of this file. */
	bool HasCube() const { return bCube && Landing <= 0.f; }
	bool IsFalling() const { return bCube && Landing > 0.f && !bWet; }
	FVector CubeFoot() const { return OnGround(CubeAt); }
	FVector2f CubeSpeed() const { return CubeVel; }
	int32 CubeHits() const { return Bumps; }

	virtual bool CanPutBack(const FVector& At, float Radius) const override
	{
		// The deck stays level in world space. Keep the entire car inside the bounce rail, including at gaps.
		const double X = At.X * .01, Margin = (260. + Radius) * .01;
		if (FMath::Abs(At.Y) * .01 + Margin >= FMath::Min(ShipTrick::HalfWidth(X - Margin), ShipTrick::HalfWidth(X + Margin))) return false;
		// Along the ship the ice's two worn sides reach farther than the cube itself.
		const float IceReach = ShipTrick::CubeSize * 50.f + Radius, RampReach = ShipTrick::CubeSize * float(ShipTrick::RampFoot / .12) + Radius;
		return !bCube || FMath::Abs(At.X - CubeAt.X) > RampReach || FMath::Abs(At.Y - CubeAt.Y) > IceReach;
	}

	virtual void Begin() override
	{
		// More points towards bow and stern, where the outline turns.
		for (int32 i = 0; i <= 900; ++i)
		{
			const double X = 3. - 309. * FMath::Cos(PI * i / 900.);
			Edge.Add(FVector2D(X, ShipTrick::HalfWidth(X)));
		}
		for (const FMapZone* Z : FMapTables::Zones(FName(ShipTrick::Ship), "RailGap")) Gaps.Add(FVector(Z->At.X / 100., Z->At.Y / 100., Z->Width / 200.));
		Cube = Wall(EToyShape::Cube, FVector(1200));
		for (UStaticMeshComponent*& R : Ramps) R = Wall(EToyShape::Cube, FVector(1200, 1300, 60));
		Parts = ShipTrick::IceParts();
		for (const ShipTrick::FIcePart& P : Parts) IceWalls.Add(Wall(EToyShape::Cube, P.Size * 100.));
	}

	virtual void NewRound() override
	{
		Angle = 0.f; Cycle = 0.f; Low = 1; NetPause = RailPause = 0.f;
		bCube = bWet = false; Closer = Landing = CubeRest = 0.f; Bumps = 0;
		CubeAt = CubeVel = Pull = FVector2f::ZeroVector;
		Bits.Reset();
		NewCompany();
		NewAnimals();
	}

	virtual void Step(float Dt) override
	{
		using namespace ShipTrick;
		Cycle += Dt;
		const float To = FMath::Max(Over.Get(), .5f), Rests = Stay, Long = 2.f * To + Rests;
		if (Cycle >= FMath::Max(IsEventOn() ? Long : Every.Get(), Long)) { Cycle = 0.f; Low = -Low; }
		float K = Cycle < To ? Cycle / To : Cycle < To + Rests ? 1.f : FMath::Max(1.f - (Cycle - To - Rests) / To, 0.f);
		K = K * K * (3.f - 2.f * K);
		// The ice cube turns the ship round in the middle of a lean. That takes a moment, or the whole picture would jump.
		const float Most = IsEventOn() ? CubeLean.Get() : Lean.Get();
		Angle = FMath::FInterpConstantTo(Angle, Most * K * Low, Dt, FMath::Max(8.f, 2.f * FMath::Abs(Most) / To));
		Pull = FVector2f(0.f, -981.f * FMath::Sin(FMath::DegreesToRadians(Angle)));
		if (Home->Clock.Stage == EMapEvent::Soon) Closer = FMath::Min(Closer + Dt / 60.f, 1.f);
		MoveThings(Dt);
		MoveCar(Dt);
		StepCompany(Dt, Angle, bCube && Landing <= 0.f && FMath::Abs(CubeVel.Y) > 120.f ? FMath::Sign(CubeVel.Y) : 0.f);
		StepAnimals(Dt, Angle, Pull);
	}

	// ---- everybody else

	virtual float Pace(const FSurfer& S) override
	{
		if (S.Info->bFlies) return 1.f;
		return 1.f - ShipTrick::CrowdPace / 100.f * FMath::Clamp(Angle / 6.f, -1.f, 1.f) * FMath::Sin(FMath::DegreesToRadians(S.Yaw));
	}

	virtual void Moved(FSurfer& S, float Dt) override
	{
		if (ThrowBack(S) || FMath::Abs(Angle) < .3f || !IsLight(S)) return;
		const bool bDown = S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::GetUp, bStops = Now() < S.StopUntil;
		const float Side = -Angle / 6.f * Dt * 100.f;
		if (bDown || bStops)
		{
			// Whoever can't stand slides. Somebody on the road has to walk back to it afterwards.
			if (S.Mood == ESurferMood::Walk) Crowd().WalkOn(S);
			Shove(S, FVector2f(0.f, Side * ShipTrick::Stunned));
		}
		else if (S.Mood == ESurferMood::Walk) S.Off += Side * ShipTrick::Drift * Round().Map().Roads[S.Road].Side[FMath::Clamp(FMath::RoundToInt(S.Along), 0, Round().Map().Roads[S.Road].Side.Num() - 1)].Y;
		else if (S.Mood == ESurferMood::Roam || S.Mood == ESurferMood::Chase) Shove(S, FVector2f(0.f, Side * ShipTrick::Drift));
	}

	virtual FVector2f Slide(const FVector2f& At, float Dt) override { return FVector2f(0.f, FMath::Abs(Angle) < .3f ? 0.f : -Angle / 6.f * ShipTrick::Loose * 100.f * Dt); }
	virtual float Roll(const FVector& Look) override { return Angle * (float)Look.GetSafeNormal2D().X * ShipTrick::Picture / 100.f; }

	// ---- the ice cube

	virtual void EventBegins() override
	{
		const FMapZone* Z = FMapTables::Zone(FName(ShipTrick::Ship), "IceCube");
		if (!Z) return;
		Trough = *Z;
		bCube = true; bWet = false; Bumps = 0; CubeAt = Z->At; CubeVel = FVector2f::ZeroVector; CubeRest = 0.f; Landing = Falls = FMath::Max(FallTime.Get(), .5f);
		// Away from it first, so it starts to slide at once.
		LeanTo(Z->At.Y > Z->To.Y ? 1 : -1);
		Round().Noise2D("IceAge");
	}

	virtual void EventStep(float Dt) override
	{
		using namespace ShipTrick;
		if (!bCube) return;
		// Keep the same height when F1 changes the duration in midair.
		if (Landing > 0.f)
		{
			const float Duration = FMath::Max(FallTime.Get(), .5f);
			if (Duration != Falls) { Landing *= Duration / Falls; Falls = Duration; }
		}
		const float Was = Landing;
		Landing = FMath::Max(Landing - Dt, 0.f);
		const float Half = CubeSize * 50.f;
		if (Landing > 0.f) return;
		if (Was > 0.f)
		{
			Round().Noise("IceBurst", OnGround(CubeAt)); Round().Fx()->Splash(OnGround(CubeAt), 2.f, EFxLook::Ice);
			if (ABuggyPawn* C = Buggy()) C->Shake(.5f);
			// Draw lifts anyone underneath before enabling the walls. A falling
			// cube catching a moving car is not a ram, even with one bump in F1.
			return;
		}
		SlideOn(CubeAt, CubeVel, Pull, .14f, .02f, Dt);
		// It never leaves its part of the bow, whatever pushes it. So it never gets to the tank.
		const FVector2f Along = Trough.Way(), Beside(-Along.Y, Along.X), From = CubeAt - Trough.At;
		const float A = FMath::Clamp(From | Along, 0.f, Trough.Length()), B = FMath::Clamp(From | Beside, -2000.f, 2000.f);
		if (A != (From | Along)) CubeVel -= Along * (CubeVel | Along) * 1.3f;
		if (B != (From | Beside)) CubeVel -= Beside * (CubeVel | Beside) * 1.3f;
		CubeAt = Trough.At + Along * A + Beside * B;

		CubeRest -= Dt;
		if (ABuggyPawn* C = Buggy(); C && CubeRest <= 0.f)
		{
			const FVector P = C->GetActorLocation(), V = C->GetState().Velocity;
			const FVector2f To = CubeAt - FVector2f(P.X, P.Y), Fast(V.X, V.Y);
			const float Gap = FMath::Max(FMath::Abs(To.X), FMath::Abs(To.Y)) - Half;
			// Whoever drives up a worn side and through the groove rides on it and doesn't ram it.
			const bool bRides = IsReal() && FMath::Abs(To.Y) < Half * .95f && P.Z > High(CubeAt) + Half * .4f;
			if (Gap < 330.f && !bRides && P.Z < High(CubeAt) + Half * 1.5f && ((Fast - CubeVel) | To.GetSafeNormal()) > 500.f)
			{
				CubeRest = 1.f; ++Bumps;
				CubeVel += To.GetSafeNormal() * Fast.Size() * .55f;
				Round().Noise("IceBurst", OnGround(CubeAt, Half));
				Round().Fx()->Burst(OnGround(CubeAt - To.GetSafeNormal() * Half, 200.f), 26, 1.3f, Ice, White, .3f);
				C->Shake(.5f);
				if (Bumps >= CubeBumps) { Break(true); Home->Clock.StopNow(); return; }
			}
		}
		if (CubeVel.Size() > 200.f) for (FSurfer* S : Crowd().Gather(CubeAt, Half * 1.45f))
		{
			if (!IsLight(*S) || Now() < S->RammedUntil) continue;
			S->RammedUntil = Now() + 1.;
			const FVector2f Out = (CubeVel.GetSafeNormal() + (S->Flat() - CubeAt).GetSafeNormal() * .6f).GetSafeNormal() * (CubeVel.Size() * 1.2f + 300.f);
			Crowd().KnockDown(*S, FVector(Out.X, Out.Y, 750.f));
			Crowd().Hurt(*S, S->MaxHealth * CubeHurts / 100.f, { INDEX_NONE, "Ice Cube" });
		}
	}

	virtual void EventEnds() override
	{
		// Starting over from F1 cancels this drop without a burst or a melted pool.
		if (Home->Clock.IsAsked()) bCube = false;
		else if (bCube) Break(false);
	}
	virtual void NewWave(int32 Wave) override { if (Wave > 1) FlipCounter(); }
	virtual void EventPast() override { bWet = true; }

	// ---- what a save keeps: the lean, and the cube wherever it is, also in the middle of its fall
	virtual void EventResumes() override { if (const FMapZone* Z = FMapTables::Zone(FName(ShipTrick::Ship), "IceCube")) Trough = *Z; }
	virtual void Keep(FMapKeep& K) override
	{
		KeepCompany(K);
		KeepAnimals(K);
		K(TEXT("railPause"), RailPause); K(TEXT("netPause"), NetPause);
		// Redrawing can start fresh. Rerolling the deck would advance the map's dice.
		K.List(TEXT("deck"), Bits, [](FMapKeep& One, FThing& T)
		{
			if (One.Reads()) T = { FVector2f::ZeroVector, FVector2f::ZeroVector, ShipTrick::Stripe, 0.f, false };
			int32 Paint = 0;
			for (int32 i = 1; i < 4; ++i) if (T.Tint == ShipTrick::Paints[i]) Paint = i;
			One(TEXT("paint"), Paint, 0, 3);
			if (One.Reads()) T.Tint = ShipTrick::Paints[Paint];
			One(TEXT("at"), T.At); One(TEXT("vel"), T.Vel);
			One(TEXT("turn"), T.Turn, -1e9f, 1e9f); One(TEXT("ball"), T.bBall);
		}, ShipTrick::MostThings);
		K(TEXT("cycle"), Cycle, 0.f, 3600.f); K(TEXT("low"), Low, -1, 1); K(TEXT("angle"), Angle, -45.f, 45.f); K(TEXT("closer"), Closer, 0.f, 1.f);
		K(TEXT("cube"), bCube); K(TEXT("wet"), bWet); K(TEXT("bumps"), Bumps, 0, 1000);
		K(TEXT("cubeAt"), CubeAt); K(TEXT("cubeVel"), CubeVel); K(TEXT("cubeRest"), CubeRest, -1e6f, 10.f);
		K(TEXT("landing"), Landing, 0.f, 600.f); K(TEXT("falls"), Falls, .5f, 600.f);
	}
	virtual void Restored() override
	{
		if (Low >= 0) Low = 1;
		// A cube is only there while its event runs. What it left is the wet deck.
		if (!IsEventOn()) bCube = false;
		Landing = FMath::Min(Landing, Falls);
		if (CubeVel.Size() > 6000.f) CubeVel = CubeVel.GetSafeNormal() * 6000.f;
	}

	virtual void Draw() override
	{
		using namespace ShipTrick;
		// They are drawn where they were until you could see that they moved, see ShipRest.h.
		static const FName BallPiece("Loose_Ball"), Aqua("Lounger_Aqua"), Coral("Lounger_Coral");
		const bool bBallModel = Shows(BallPiece), bAqua = Shows(Aqua), bCoral = Shows(Coral);
		FShipRest Resting(Home->GetWorld());
		for (const FThing& T : Bits) Resting.Look(T.Drawn, T.At, T.Turn, T.bBall);
		Resting.Done();
		for (FThing& T : Bits)
		{
			if (Resting.Follows(T.bBall)) T.Drawn = { T.At, T.Turn, float(High(T.At)), true };
			const FShipRest::FShown& D = T.Drawn;
			if (T.bBall && bBallModel) { Art().Put(BallPiece, FTransform(FRotator(D.Turn, 0, D.Turn * .6f), FVector(D.At.X, D.At.Y, D.High + 60.f)), NAME_None, 0.f, &T.Memo); continue; }
			if (T.bBall) { Put(EToyShape::Sphere, FVector(D.At.X, D.At.Y, D.High + 60.f), FVector(120), T.Tint, FQuat(FRotator(D.Turn, 0, D.Turn * .6f))); continue; }
			const FQuat Q(FRotator(0, D.Turn, 0));
			const bool bWhite = T.Tint == Stripe || T.Tint == White;
			if (bWhite ? bAqua : bCoral) { Art().Put(bWhite ? Aqua : Coral, FTransform(Q, FVector(D.At.X, D.At.Y, D.High)), NAME_None, 0.f, &T.Memo); continue; }
			const FVector P(D.At.X, D.At.Y, D.High + 40.f);
			Put(EToyShape::Cube, P, FVector(190, 70, 12), T.Tint, Q);
			Put(EToyShape::Cube, P + Q.RotateVector(FVector(-105, 0, 32)), FVector(80, 70, 10), T.Tint, Q * FQuat(FRotator(-50, 0, 0)));
			for (const float X : { -80.f, 80.f }) Put(EToyShape::Cube, P + Q.RotateVector(FVector(X, 0, -22)), FVector(8, 60, 36), White, Q);
		}
		const float Size = CubeSize * 100.f;
		DrawCompany();
		DrawAnimals();
		const AMapTricks* H = Home;
		if (H->Clock.Stage == EMapEvent::Soon && !bCube) if (const FMapZone* Z = FMapTables::Zone(FName(Ship), "IceCube"))
		{
			// White on the horizon ahead of the bow, a little closer every second.
			const float S = FMath::Lerp(4000.f, 9000.f, Closer);
			const FVector Far(FMath::Lerp(160000.f, 70000.f, Closer), Z->At.Y * 2.f, S * .2f);
			const FQuat Tilted(FRotator(8, 30, 5));
			if (IsReal())
			{
				const FVector Base = Far - Tilted.GetUpVector() * S * .5;
				PutIce(FTransform(Tilted, Base, FVector(S / 1200.)), 0);
				DrawCubeCompany(Base, S, false, Tilted);
			}
			else Put(EToyShape::Cube, Far, FVector(S), Ice, Tilted, .1f);
		}
		if (bWet) if (const FMapZone* Z = FMapTables::Zone(FName(Ship), "Pool"))
		{
			const FVector2f M = (Z->At + Z->To) * .5f;
			if (Shows("Pool_Melt")) Art().Put("Pool_Melt", FTransform(FRotator(0, 0, Angle * .5f), OnGround(M, 70.f), FVector(Z->Length() * .8f / 4800.f, Z->Width * .8f / 2400.f, 1.)));
			else Put(EToyShape::Cylinder, OnGround(M, 70.f), FVector(Z->Length() * .8f, Z->Width * .8f, 8), Stripe, FQuat(FRotator(0, 0, Angle * .5f)), .1f);
		}
		// The preview and melted pool draw independently of the nine collision pieces.
		if (!bCube)
		{
			if (bHadCube)
			{
				for (UStaticMeshComponent* Part : IceWalls) Place(Part, FTransform::Identity, false);
				for (UStaticMeshComponent* Part : Ramps) Place(Part, FTransform::Identity, false);
				Place(Cube, FTransform::Identity, false);
				bHadCube = false;
			}
			return;
		}
		bHadCube = true;
		const bool bReal = IsReal(), bThere = bCube && Landing <= 0.f && !bReal;
		const FVector Foot = OnGround(CubeAt, Drop());
		if (bCube && Landing <= 0.f) AboveIce(Foot, Size, bReal);
		if (bCube && bReal) PutIce(FTransform(FQuat::Identity, Foot, FVector(Size / 1200.)), Bumps);
		if (bCube && bReal) DrawCubeCompany(Foot, Size, Landing <= 0.f);
		if (bCube && Landing > 0.f)
		{
			// The ramps reach far beyond the red circle. Mark their full footprint too.
			const float Diameter = Size * (1.54f + .12f * FMath::Sin(float(Now()) * 9.f));
			Put(EToyShape::Cylinder, OnGround(CubeAt, 12.f), FVector(Diameter, Diameter, 14.f), Red, FQuat::Identity, .6f);
			const double Reach = Size * (bReal ? RampFoot / 12. : .5 + .55 / FMath::Tan(FMath::DegreesToRadians(25.)));
			Put(EToyShape::Cube, OnGround(CubeAt, 6.f), FVector(2. * Reach, bReal ? Size * .95f : Size, 8.f), Red, FQuat::Identity, .25f);
		}
		for (int32 i = 0; i < IceWalls.Num(); ++i)
		{
			Place(IceWalls[i], FTransform(FRotator(Parts[i].Tip, 0, 0), Foot + Parts[i].At * (Size / 12.)), bCube && Landing <= 0.f && bReal);
			if (bCube && bReal && Landing <= 0.f && IceWalls[i]) IceWalls[i]->SetWorldScale3D(Parts[i].Size * (Size / 1200.));
		}
		const FVector Mid = OnGround(CubeAt, Size * .5f + Drop());
		Place(Cube, FTransform(Mid), bThere);
		if (bThere && Cube) Cube->SetWorldScale3D(FVector(Size / 100.f));
		if (bCube && !bReal)
		{
			Put(EToyShape::Cube, Mid, FVector(Size), Ice, FQuat::Identity, .12f);
			Put(EToyShape::Cube, Mid, FVector(260, 180, 180), FLinearColor(.95f, .72f, .1f), FQuat::Identity, .6f);
			for (int32 i = 0; i < Bumps; ++i) Put(EToyShape::Cube, Mid + FVector(0, 0, Size * (.5f - .18f * i)), FVector(Size * 1.01f, Size * 1.01f, 14), White, FQuat(FRotator(9 * i - 18, 0, 12 - 7 * i)));
		}
		if (bReal)
		{
			for (UStaticMeshComponent* Part : Ramps) Place(Part, FTransform::Identity, false);
			return;
		}
		// Two sides are worn down, so a car can drive up. Fore and aft, because it slides from side to side.
		for (int32 i = 0; i < 2; ++i)
		{
			const float Side = i ? -1.f : 1.f, Steep = 25.f, Long = Size * .55f / FMath::Sin(FMath::DegreesToRadians(Steep));
			const FQuat Q(FRotator(-Steep * Side, 0, 0));
			const FVector At = OnGround(CubeAt, Size * .27f) + FVector(Side * (Size * .5f + Long * .5f * FMath::Cos(FMath::DegreesToRadians(Steep)) - 40.f), 0, Drop());
			Place(Ramps[i], FTransform(Q, At), bThere);
			if (bThere && Ramps[i]) Ramps[i]->SetWorldScale3D(FVector(Long, Size, 60.f) / 100.f);
			if (bCube && !bReal) Put(EToyShape::Cube, At, FVector(Long, Size, 60.f), Ice, Q, .1f);
		}
	}

private:
	struct FThing { FVector2f At, Vel; FLinearColor Tint; float Turn; bool bBall; FShipRest::FShown Drawn; FPropMemo Memo; };

	// Landing, changing models in F1 or a fast sideways slide can put a wall around
	// the car between physics steps. Lift a buried car clear, keeping its velocity.
	void AboveIce(const FVector& Foot, double Size, bool bReal) const
	{
		ABuggyPawn* C = Buggy();
		if (!C || !C->IsFree()) return;
		const FVector Local = (C->GetActorLocation() - Foot) * (12. / Size); // metres on the 12 m model
		const double X = FMath::Abs(Local.X), Y = FMath::Abs(Local.Y);
		if (Y >= 6. || X >= (bReal ? ShipTrick::RampFoot : 21.) || Local.Z >= 12. || Local.Z < -1.) return;
		double Top = 12.;
		if (bReal)
		{
			if (X > 6. && Y >= 5.7) return;
			if (X > 6. || Y < ShipTrick::GrooveHalf)
				Top = X <= 5.6 ? 7.05 - .5 * X / 5.6 : ShipTrick::GrooveFloor * (ShipTrick::RampFoot - X) / (ShipTrick::RampFoot - 5.6);
		}
		else if (X > 6.)
		{
			// The plain ramps are 60 cm thick, with their inner end 40 cm
			// inside the cube. Project their upper face onto this car's X.
			const double Tip = FMath::DegreesToRadians(25.);
			const double FromInner = (X - 6.) * Size / 12. + 40.;
			if (FromInner > Size * .55 / FMath::Tan(Tip) + 30. * FMath::Sin(Tip)) return;
			Top = (.545 * Size - FromInner * FMath::Tan(Tip) + 30. / FMath::Cos(Tip)) * 12. / Size;
		}
		if (Local.Z >= Top) return;
		// A sideways car can straddle a shoulder of the groove.
		const double Radius = C->Model().Box.Size() * C->GetSize() * 12. / Size;
		if (X < 6. + Radius && (!bReal || Y + Radius > ShipTrick::GrooveHalf)) Top = 12.;
		C->Shift(FVector(0., 0., (Top - Local.Z) * Size / 12. + C->Model().HullHeight * C->GetSize() + 50.));
	}

	/** It comes down slowly, hanging on its umbrella, so everybody on deck has time to see it. */
	double Drop() const { const double L = Landing / FMath::Max(Falls, .5f); return L * (.4 + .6 * L) * 14000.; }
	/** The ice cube's own model is there. Then it has a groove to drive through, and other walls. */
	bool IsReal() const { return Shows("Ice_Cube_0") && Shows("Ice_Inside"); }
	/** The cube, with one more crack for every bump, and what is frozen inside. */
	void PutIce(const FTransform& At, int32 Hits)
	{
		static const FName Cracked[] = { "Ice_Cube_0", "Ice_Cube_1", "Ice_Cube_2", "Ice_Cube_3", "Ice_Cube_4" };
		const FName Now = Cracked[FMath::Clamp(FMath::CeilToInt(Hits * 5.f / FMath::Max(ShipTrick::CubeBumps.Get(), 1.f)), 0, 4)];
		Art().Put("Ice_Inside", At, NAME_None, 0.f, &InsideMemo);
		Art().Put(Shows(Now) ? Now : Cracked[0], At, NAME_None, 0.f, &CubeMemo);
	}

	/** Loungers and beach balls. They come and go with their line in the F1 menu. */
	void MoveThings(float Dt)
	{
		using namespace ShipTrick;
		const int32 Want = FMath::Clamp(FMath::RoundToInt(Things.Get()), 0, MostThings);
		if (Bits.Num() > Want) Bits.SetNum(Want);
		for (int32 Try = 0; Bits.Num() < Want && Try < 60; ++Try)
		{
			const FVector2f P(Dice.FRandRange(-24000.f, 27000.f), Dice.FRandRange(-13000.f, 13000.f));
			if (!IsFree(P, 2500.f)) continue;
			// Leave room for the whole ring and a lounger. Loose things may still slide across later.
			if (Round().Map().Sites.ContainsByPredicate([&P](const FTowerSite& S)
			{
				return TowerSquares::Of(S) != TowerSquares::None && FVector2f::DistSquared(P, FVector2f(S.Where.X, S.Where.Y)) < FMath::Square(740.f);
			})) continue;
			const bool bBall = Bits.Num() % 3 == 2;
			Bits.Add({ P, FVector2f::ZeroVector, Paints[Dice.RandRange(0, 3)], float(Dice.FRandRange(0.f, 360.f)), bBall });
		}
		const ABuggyPawn* C = Buggy();
		const FVector P = C ? C->GetActorLocation() : FVector(0, 0, 1e6), V = C ? C->GetState().Velocity : FVector::ZeroVector;
		for (FThing& T : Bits)
		{
			SlideOn(T.At, T.Vel, Pull, T.bBall ? .015f : .05f, T.bBall ? .5f : .15f, Dt);
			if (T.bBall) T.Turn += T.Vel.Y * Dt * .9f;
			if (FVector2f::DistSquared(T.At, FVector2f(P.X, P.Y)) > FMath::Square(260.f) || V.SizeSquared2D() < 250000. || FMath::Abs(P.Z - High(T.At)) > 260.) continue;
			T.Vel = FVector2f(V.X, V.Y) * (T.bBall ? 1.5f : 1.1f) + FVector2f(-V.Y, V.X) * Dice.FRandRange(-.3f, .3f);
			if (!T.bBall) T.Turn += 70.f;
		}
	}

	/** Metres past the edge of the deck, below zero on board, and the way out. */
	double Past(const FVector2D& P, FVector2D& Out) const
	{
		double Best = 1e12;
		FVector2D Near = P;
		for (const FVector2D& E : Edge)
		{
			const FVector2D Q(E.X, P.Y < 0. ? -E.Y : E.Y);
			if (const double D = FVector2D::DistSquared(P, Q); D < Best) { Best = D; Near = Q; }
		}
		const bool bOn = P.X > -306. && P.X < 312. && FMath::Abs(P.Y) < ShipTrick::HalfWidth(P.X);
		Out = (bOn ? Near - P : P - Near).GetSafeNormal();
		return bOn ? -FMath::Sqrt(Best) : FMath::Sqrt(Best);
	}
	bool IsGap(const FVector2D& At) const { return Gaps.ContainsByPredicate([&](const FVector& G) { return FVector2D::DistSquared(At, FVector2D(G.X, G.Y)) < G.Z * G.Z; }); }

	/** Whoever falls into the sea, mostly geese beside a gangway, flies back on deck. Otherwise they'd run on along the sea floor, under the ship. */
	bool ThrowBack(FSurfer& S)
	{
		if (S.Pos.Z > -50.f || !ShipTrick::SeaThrow.On() || S.Info->bBoss || S.bOurs || S.bUnder || S.Mood == ESurferMood::Held) return false;
		const FWalkGrid& Grid = Crowd().Grid;
		const FVector2f From = S.Flat(), In = (Round().Map().Tank - From).GetSafeNormal() * 100.f;
		int32 Far = 1;
		while (Far < 150 && !(Grid.CanWalk(From + In * Far) && Grid.CanWalk(From + In * (Far + 4)))) ++Far;
		if (Far == 150) return false;
		// 3 m higher than where they land, a few steps behind the edge.
		const FVector2f To = From + In * (Far + 4);
		const float G = 1500.f * SurferGravity, Rise = FMath::Sqrt(2.f * G * FMath::Max(High(To) + 300.f, 300.f)), T = Rise / G + FMath::Sqrt(2.f * 300.f / G);
		S.Pos.Z = 0.;
		Round().Fx()->Splash(S.Pos, .8f);
		Crowd().KnockDown(S, FVector((To.X - From.X) / T, (To.Y - From.Y) / T, Rise));
		return true;
	}

	void MoveCar(float Dt)
	{
		using namespace ShipTrick;
		ABuggyPawn* C = Buggy();
		if (!C) { Car = FMapForces(); return; }
		// A normal jump feels all of it. On the long way through the air from the launcher it fades, or nobody would land where the cork aims.
		const float Fades = FMath::Clamp(3.f - C->GetState().AirTime, 0.f, 1.f);
		Car.Pull = FVector(0, Pull.Y * CarShare / 100.f * Fades, 0);
		// On the ground its tires hold against that, so the deck also takes it along a little. Otherwise nobody would notice the lean while driving.
		Car.Carry = FVector(0, -Angle / 6.f * CarSlides * 100.f, 0);

		NetPause -= Dt; RailPause -= Dt;
		if (!C->IsFree()) return;
		const FVector At = C->GetActorLocation() / 100., Vel = C->GetState().Velocity / 100.;
		FVector2D Out;
		const double Far = Past(FVector2D(At.X, At.Y), Out), Toward = Vel.X * Out.X + Vel.Y * Out.Y;
		// The rail: 1.1 m high and 2.6 m inside the edge. Whoever is about to touch it from the deck bounces off. Jumping over it works, and so does a gap.
		const double Nose = Far + 2. + Toward * .05; // where the front of the car is in three frames
		if (Bounce > 0.f && RailPause <= 0.f && Toward > 2. && Far < -2.2 && Nose > -2.6 && At.Z < 15. && !IsGap(FVector2D(At.X, At.Y) - Out * Far))
		{
			RailPause = .25f;
			const FVector2D New = FVector2D(Vel.X, Vel.Y) - Out * (Toward * (1. + Bounce / 100.));
			C->LaunchFrom(FVector(New.X, New.Y, FMath::Max(Vel.Z, 1.5)) * 100., C->GetActorLocation());
			Round().Noise("Ram", C->GetActorLocation());
			return;
		}
		// The net: whoever drives out into it with some speed flies back onto the deck. Slowly it's a road round the ship.
		if (NetThrow <= 0.f || NetPause > 0.f || Far < 3. || Far > 22. || At.Z > 16. || Toward < 6.) return;
		NetPause = 2.f;
		const double G = C->Tuning().Gravity, Up = 9., T = FMath::Sqrt(2. * Up / G) + FMath::Sqrt(2. * (Up - 4.) / G); // 9 m up, and the deck is about 4 m above the net
		C->LaunchFrom(FVector(-Out.X * NetThrow / T, -Out.Y * NetThrow / T, FMath::Sqrt(2. * G * Up)) * 100., C->GetActorLocation());
	}

	void Break(bool bByCar)
	{
		bCube = false; bWet = true;
		Round().Noise("IceBurst", OnGround(CubeAt), 1.4f, .7f);
		Round().Fx()->Burst(OnGround(CubeAt, 300.f), 90, 2.4f, ShipTrick::Ice, ShipTrick::White, .3f);
		if (bByCar && CanEarn() && (FTankHats::bAlways || !Home->EventByHand())) FTankHats::Add("IceCubes"); // one called from F1 wins no hat
		// Only whoever cracks it gets what's inside.
		if (bByCar && Home->Plan) Chests(CubeAt, Home->Plan->Chests, 1100.f);
	}

	float Cycle = 0.f, NetPause = 0.f, RailPause = 0.f, CubeRest = 0.f, Landing = 0.f, Falls = 1.f, Closer = 0.f;
	int32 Low = 1, Bumps = 0;
	bool bCube = false, bWet = false, bHadCube = false;
	FVector2f Pull = FVector2f::ZeroVector, CubeAt = FVector2f::ZeroVector, CubeVel = FVector2f::ZeroVector;
	FMapZone Trough;
	TArray<FThing> Bits;
	TArray<FVector2D> Edge;
	TArray<FVector> Gaps;
	UStaticMeshComponent* Cube = nullptr;
	UStaticMeshComponent* Ramps[2] = {};
	TArray<ShipTrick::FIcePart> Parts;
	TArray<UStaticMeshComponent*> IceWalls;
	FPropMemo CubeMemo, InsideMemo;
};

static FMapTrickMaker ShipMaker(TEXT("Ship"), [] { return TUniquePtr<FMapTrick>(new FShipTrick); });

static FTunePageMaker ShipPage(TEXT("Ship"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Shown = [Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? FString::Printf(TEXT("%+.1f deg"), static_cast<const FShipTrick*>(T)->Angle) : FString(TEXT("-")); };
	AMapTricks::EventLines(P, Panel, TEXT("Ship"));
	P.Action(TEXT("Lean to port now"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.LeanTo(1); }), Shown);
	P.Action(TEXT("Lean to starboard now"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.LeanTo(-1); }), Shown);
	FMapTables::Lines(P, "Ship", { TEXT("Lean"), TEXT("Every"), TEXT("LeanOver"), TEXT("LeanStay"), TEXT("Picture"), TEXT("CarShare"), TEXT("CarSlides"), TEXT("CrowdPace"), TEXT("Drift"), TEXT("Stunned"), TEXT("Loose"), TEXT("Things"),
		TEXT("RailBounce"), TEXT("NetThrow"), TEXT("SeaThrow"), TEXT("CubeSize"), TEXT("CubeLean"), TEXT("CubeBumps"), TEXT("CubeHurts"), TEXT("CubeFall"), TEXT("Umbrella"), TEXT("Sweepers"), TEXT("Quartet"), TEXT("Queue"), TEXT("Speaker"), TEXT("Penguins"), TEXT("Pelicans"), TEXT("Dolphins"), TEXT("AnimalsShy") });
	P.Action(TEXT("Startle the penguins and pelicans"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.Startle(); }));
	P.Action(TEXT("Dolphins jump now"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.JumpNow(); }));
	P.Action(TEXT("The loudspeaker's next line"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.SpeakNow(); }));
	P.Action(TEXT("The horn, and sorry for the captain"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.SaySorry(); }));
	P.Action(TEXT("Count the days again: from 0 to 0"), AMapTricks::Do<FShipTrick>(Me, [](FShipTrick& T) { T.FlipCounter(); }));
	AMapTricks::WaveLines(P, TEXT("Ship"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Ship")); });

/** -MenuTest=icecube, started on the ship. */
void AMenuTest::FillIceCube()
{
	const auto Trick = [this] { return static_cast<FShipTrick*>(FMapTrick::Get()); };
	/** The camera, in metres from the cube's foot. */
	const auto Look = [this, Trick](const FVector& From, const FVector& To) { const FVector At = Trick()->CubeFoot(); Player->Watch = FTransform((To - From).Rotation(), At + From * 100.); };
	FTankHats::bAlways = true;
	Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); Round->StartWave(); Round->SkipQueue(); }, nullptr, false },
		{ TEXT("deck"), 12.f, [this] { Round->Crowd()->Clear(); Player->Watch = FTransform(FRotator(-24, 0, 0), FVector(-2600, 0, 2600)); }, [this] { return AMapTricks::Get(GetWorld()) != nullptr; } },
		// Park under the falling cube. The first frame with walls must bring the car above the ice.
		{ TEXT("landing"), 9.f, [this]
		{
			if (const FMapZone* Z = FMapTables::Zone(FName(ShipTrick::Ship), "IceCube"))
				Round->Car()->PlaceAt(FVector(Z->At.X, Z->At.Y, Round->Crowd()->GroundHere(Z->At) + 90.f), FVector(1, 0, 0));
			AMapTricks::Get(GetWorld())->StartEvent();
		}, [this, Trick] { return Trick()->HasCube() && Round->Car()->GetActorLocation().Z > Trick()->CubeFoot().Z + 650.; }, false, true },
		{ TEXT("event"), 4.75f, nullptr, [Trick] { return Trick()->HasCube(); }, false } };
	Stops.Add({ TEXT("window"), .5f, [Look] { Look(FVector(14, -26, 10), FVector(0, 0, 4.6)); }, nullptr });
	Stops.Add({ TEXT("ramp"), .5f, [Look] { Look(FVector(-36, 9, 11), FVector(0, 0, 4)); }, nullptr });

	// Over it. It only stands still for a moment at either end of its way, so the car waits for that.
	struct FTry { float High = 0.f, Far = -1e6f; int32 Hits = 0; bool bGoes = false; };
	const TSharedRef<FTry> Try = MakeShared<FTry>();
	Stops.Add({ TEXT("over"), 60.f, [this, Trick, Try]
	{
		Player->Watch.Reset(); *Try = FTry(); Try->Hits = Trick()->CubeHits();
		Always = [this, Trick, Try]
		{
			ABuggyPawn* C = Round->Car();
			if (!Trick()->HasCube()) return;
			const FVector Foot = Trick()->CubeFoot();
			if (!Try->bGoes)
			{
				if (FMath::Abs(Trick()->CubeSpeed().Y) > 60.f) return;
				Try->bGoes = true; C->PlaceAt(Foot + FVector(-3600, 0, 90), FVector(1, 0, 0), 24.f);
			}
			const FVector P = C->GetActorLocation() - Foot;
			Try->High = FMath::Max(Try->High, float(P.Z) / 100.f); Try->Far = FMath::Max(Try->Far, float(P.X) / 100.f);
			C->bAutoDrive = true; C->AutoInput = FBuggyInput(); C->AutoInput.Throttle = 1.f; C->AutoInput.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(C->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(-P.Y, 900.))) / 20.f, -1., 1.);
		};
	}, [Trick, Try]
	{
		const bool bOver = Try->Far > 12.f && Try->High > 6.5f && Trick()->CubeHits() == Try->Hits;
		if (Try->Far > 12.f) UE_LOG(LogTemp, Display, TEXT("MENU: over the ice cube: %.1f m high, %.1f m past its middle, %d bumps on the way"), Try->High, Try->Far, Trick()->CubeHits() - Try->Hits);
		return bOver;
	}, true, true });

	// Against a window until it breaks, with a picture of every crack.
	for (int32 i = 1; i <= 5; ++i) Stops.Add({ FString::Printf(TEXT("bump_%d"), i), 12.f, [this, Trick]
	{
		const float Side = Trick()->CubeFoot().Y > 0. ? -1.f : 1.f;
		Round->Car()->PlaceAt(Trick()->CubeFoot() + FVector(0, Side * 2600.f, 90), FVector(0, -Side, 0), 26.f);
		Always = [this, Trick, Side]
		{
			ABuggyPawn* C = Round->Car(); C->bAutoDrive = true; C->AutoInput = FBuggyInput(); C->AutoInput.Throttle = 1.f;
			const FVector To = Trick()->CubeFoot() - C->GetActorLocation(); C->AutoInput.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(C->GetActorRotation().Yaw, To.Rotation().Yaw) / 25., -1., 1.);
		};
	}, [Trick, i] { return Trick()->CubeHits() >= i; }, true, true });
	Stops.Add({ TEXT("broken"), 1.5f, [this] { Always = nullptr; }, [Trick] { return !Trick()->HasCube() && FTankHats::Owns("CocktailGlass"); } });
	// The closed pool afterwards.
	Stops.Add({ TEXT("pool"), 2.f, [this] { if (const FMapZone* Z = FMapTables::Zone(FName(ShipTrick::Ship), "Pool")) { const FVector2f M = (Z->At + Z->To) * .5f; const FVector At(M.X, M.Y, Round->Crowd()->GroundHere(M)), From = At + FVector(0, -4200, 2600); Player->Watch = FTransform((At - From).Rotation(), From); } }, nullptr });
}

/** -MenuTest=shipcompany, started on the ship. Everything has a camera of its own, so the pictures show each joke up close. */
void AMenuTest::FillShipCompany()
{
	const auto Trick = [this] { return static_cast<FShipTrick*>(FMapTrick::Get()); };
	const auto Look = [this](const FVector& At, const FVector& From) { Player->Watch = FTransform((-From).Rotation(), At + From * 100.); };
	const auto Park = [this](const FVector& At) { Round->Car()->PlaceAt(At, FVector(1, 0, 0)); };
	FTankHats::bAlways = true;
	Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); Round->StartWave(); Round->SkipQueue(); }, nullptr, false },
		// The game fetches a map's models over many pictures. Goes on as soon as all are here.
		{ TEXT("loaded"), 90.f, [this] { Round->Crowd()->Clear(); }, [Trick] { return Trick() && Trick()->IsLoaded(); }, false, true },
		{ TEXT("band"), 4.f, [this, Trick, Look, Park] { Round->Crowd()->Clear(); Park(Trick()->BandAt() + FVector(0, 6000, 300)); Look(Trick()->BandAt() + FVector(0, 0, 150), FVector(3, 12, 5)); }, [this] { return AMapTricks::Get(GetWorld()) != nullptr; } } };
	const TSharedRef<FVector> Was = MakeShared<FVector>();
	Stops.Add({ TEXT("band_pushed"), 3.f, [Trick, Park, Was] { *Was = Trick()->BandAt(); Park(*Was + FVector(300, 0, 60)); }, [this, Trick, Was]
	{
		const double Moved = FVector::Dist2D(*Was, Trick()->BandAt()), Gap = FVector::Dist2D(Round->Car()->GetActorLocation(), Trick()->BandAt());
		UE_LOG(LogTemp, Display, TEXT("MENU: the band drifted %.1f m and is %.1f m from the car"), Moved / 100., Gap / 100.);
		return Moved > 300. && Gap > 700.;
	} });
	Stops.Add({ TEXT("queue"), 3.f, [Trick, Look, Park] { const FVector Q = Trick()->QueueAt(); Park(Q + FVector(3000, 0, 200)); Look(Q + FVector(0, 0, 150), FVector(13, 9, 5)); }, [Trick] { return Trick()->GuestsShown() == 8; } });
	Stops.Add({ TEXT("queue_minds"), 1.5f, [Trick, Park] { Park(Trick()->QueueAt() + FVector(100, 0, 150)); }, [Trick] { return Trick()->GuestsShown() == 8 && Trick()->SteppedAside(); }, true, true });
	Stops.Add({ TEXT("penguins"), 2.f, [Trick, Look, Park] { const FVector At = Trick()->PenguinAt(); Park(At + FVector(6000, 0, 300)); Look(At + FVector(0, 0, 120), FVector(5, 9, 4)); }, [Trick] { return !Trick()->PenguinAt().IsZero(); } });
	Stops.Add({ TEXT("penguins_slide"), 1.2f, [Trick, Park] { Park(Trick()->PenguinAt() + FVector(300, 0, 150)); }, [Trick] { UE_LOG(LogTemp, Display, TEXT("MENU: %d penguins slide"), Trick()->Sliding()); return Trick()->Sliding() > 0; } });
	Stops.Add({ TEXT("penguins_hat"), .5f, [] { FTankHats::Add("PenguinsSlid", 30); }, [] { return FTankHats::Owns("SleepyPenguin"); } });
	// Counting them isn't enough: one has to be drawn where it says it is.
	const auto IsDrawn = [this](const FVector& At)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(AMapTricks::Get(GetWorld()));
		for (const UInstancedStaticMeshComponent* C : All)
		{
			if (!C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("Pelican") || !C->IsVisible()) continue;
			FTransform T;
			for (int32 i = 0; i < C->GetInstanceCount(); ++i) if (C->GetInstanceTransform(i, T, true) && T.GetScale3D().X > .5 && FVector::Dist(T.GetLocation(), At) < 300.) return true;
		}
		return false;
	};
	// They also fly a round by themselves now and then. One that was up already would land before the next stop counts them.
	Stops.Add({ TEXT("pelican"), 2.f, [Trick, Look, Park] { Trick()->SettlePelicans(); const FVector At = Trick()->PelicanAt(0); Park(At + FVector(4000, 0, 300)); Look(At + FVector(0, 0, 230), FVector(8, 12, 5)); }, [Trick, IsDrawn]
	{
		bool bFree = true;
		for (int32 i = 0; i < 5; ++i) if (!Trick()->IsPelicanFree(i)) { UE_LOG(LogTemp, Display, TEXT("MENU: pelican %d stands where nobody can"), i + 1); bFree = false; }
		return bFree && !Trick()->Flying() && IsDrawn(Trick()->PelicanAt(0));
	} });
	// From the road beside it, as high as the driver's camera, and it turns with the bird.
	Stops.Add({ TEXT("pelicans_fly"), 3.f, [this, Trick]
	{
		const FVector From = Trick()->PelicanAt(0) + FVector(1500, 1800, 600);
		Trick()->Startle();
		Always = [this, Trick, From] { Player->Watch = FTransform((Trick()->PelicanAt(0) + FVector(0, 0, 200) - From).Rotation(), From); };
	}, [Trick, IsDrawn] { UE_LOG(LogTemp, Display, TEXT("MENU: %d pelicans fly"), Trick()->Flying()); return Trick()->Flying() == 5 && IsDrawn(Trick()->PelicanAt(0)); } });
	Stops.Add({ TEXT("dolphins"), 1.9f, [this, Trick, Look, Park] { Always = nullptr; Trick()->JumpNow(); const FVector At = Trick()->DolphinAt(); const FVector2f Deck(At.X, FMath::Sign(At.Y) * 13500.f); Park(FVector(Deck.X, Deck.Y, Round->Crowd()->GroundHere(Deck) + 200.)); Player->Watch = FTransform((At - FVector(Deck.X, Deck.Y, 3000.)).Rotation(), FVector(Deck.X, Deck.Y, 3000.)); }, [Trick] { return Trick()->Jumping() == 3; } });
	Stops.Add({ TEXT("captain"), 3.f, [this, Look, Park]
	{
		ACrowd* Crowd = Round->Crowd(); const FRoad& Way = Round->Map().Roads[0]; const float Along = Way.Length() * .5f;
		Crowd->Clear(); Crowd->Spawn("KiteCaptain", 0, Along, 0.f, 1.f, 0.f);
		const FVector2f P = Way.At(Along), D = Way.Forward(Along); const FVector At(P.X, P.Y, Crowd->GroundHere(P) + 900.);
		Look(At, FVector(D.X * 22, D.Y * 22, 4)); Park(At + FVector(D.X, D.Y, 0) * 5000.);
	}, [this]
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(Round->Crowd());
		for (const UInstancedStaticMeshComponent* C : All)
		{
			FTransform At;
			if (!C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("Captain0Ship"))) continue;
			for (int32 i = 0; i < C->GetInstanceCount(); ++i) if (C->GetInstanceTransform(i, At, true) && At.GetLocation().Z > -50000.) return true;
		}
		return false;
	} });
	Stops.Add({ TEXT("sorry"), 1.f, [this] { for (FSurfer& S : Round->Crowd()->Surfers) if (S.Info->bBoss) Round->Crowd()->Hurt(S, S.MaxHealth * 100.f, { INDEX_NONE, "Ice Cube" }); }, [Trick] { return Trick()->Sorries == 1 && FTankHats::Owns("Cloche"); } });
	Stops.Add({ TEXT("speaker"), .5f, [Trick] { Trick()->SpeakNow(); }, [this] { return Round->News.TrickText.Contains(TEXT("FILM")); } });
	Stops.Add({ TEXT("counter"), .6f, [Trick, Look] { const FVector2f At = ToGame(-163.f, 22.f); Look(FVector(At.X, At.Y, 5400.), FVector(42, 6, -6)); Trick()->FlipCounter(); }, nullptr });
	Stops.Add({ TEXT("umbrella"), 2.5f, [this, Trick, Look] { AMapTricks::Get(GetWorld())->StartEvent(); if (const FMapZone* Z = FMapTables::Zone(FName(ShipTrick::Ship), "IceCube")) Look(FVector(Z->At.X, Z->At.Y, 6000.), FVector(-110, 40, 10)); }, [Trick] { return Trick()->IsFalling(); } });
	Stops.Add({ TEXT("restart_fall"), 1.f, [this] { AMapTricks::Get(GetWorld())->StartEvent(); }, [Trick] { return Trick()->IsFalling() && !Trick()->CubeHits(); }, false });
	Stops.Add({ TEXT("sweepers"), 9.f, [] {}, [Trick] { return Trick()->HasCube(); } });
	// From the stern, as high as the driver's camera.
	Stops.Add({ TEXT("from_the_stern"), 1.f, [this] { const FVector2f At = ToGame(-232.f, -10.f); Player->Watch = FTransform(FRotator(2, 0, 0), FVector(At.X, At.Y, Round->Crowd()->GroundHere(At) + 700.)); }, nullptr });
}
