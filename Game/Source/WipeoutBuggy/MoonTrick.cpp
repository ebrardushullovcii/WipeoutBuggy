// The moon: 0.4 of gravity in the air, coming back in on the other side of the edge, and the lever that goes to WHY in wave 9. The numbers come from art/map-moon.
// On the ground nothing changes, so the car drives there like everywhere else.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "RoundGame.h"
#include "TankHats.h"
#include "TunePanel.h"

namespace MoonTrick
{
	const TCHAR* Moon = TEXT("Moon");
	const FMapValue Air(Moon, TEXT("AirGravity")), Land(Moon, TEXT("GroundGravity")), Surfers(Moon, TEXT("SurferGravity")), Flip(Moon, TEXT("FlipAfter")), Camera(Moon, TEXT("CameraBack")), Hop(Moon, TEXT("HopHeight")),
		EdgeWay(Moon, TEXT("EdgeOver")), EdgeIn(Moon, TEXT("EdgeIn")), EdgeUp(Moon, TEXT("EdgeUp")), CarFloats(Moon, TEXT("FloatHeight")), Lowest(Moon, TEXT("FloatLow")), Highest(Moon, TEXT("FloatHigh")), FallHurts(Moon, TEXT("FallHurts")), AtBoss(Moon, TEXT("WhyAtBoss"));
	const FLinearColor Cheese(.95f, .78f, .25f), Light(.7f, .9f, 1.f), Red(.9f, .1f, .08f);
	float Ease(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }

	// ---- animals that are only there to look at. Art: art/map-moon/animals
	static bool bCow = true, bMice = true;
	/** Seconds from one jump of the cow to the next, and metres from the car at which a mouse gets a fright. */
	static float CowEvery = 75.f, MouseShy = 20.f;
	/** Pieces of popcorn in the air and on the ground around the car. */
	static bool bCorn = true;
	static int32 CornMany = 18;
	constexpr int32 CornMost = 60;
	constexpr float CornFrom = 5500.f, CornFall = 750.f, CornHop = 1.3f, CornRests = 4.f, CornAway = 13000.f;
	/** The lever's second dial, on the back of its post, and how far behind the first one it is in cm. */
	static bool bBack = true;
	constexpr float BackWay = 930.f;
	constexpr float CowSeconds = 15.f, CowWay = 40000.f, CowHigh = 9500.f, CowSize = 1.6f, SeeMice = 17000.f;
}

class FMoonTrick : public FMapTrick
{
public:
	void Burp()
	{
		ABuggyPawn* C = Buggy();
		if (!C) return;
		// Right onto the hole, so it flies the way it always does.
		if (TActorIterator<AGeyser> It(Home->GetWorld()); It)
		{
			C->PlaceAt(It->GetActorLocation(), It->Launch, 0.f);
			TestHole = It->GetActorLocation();
			bTestFlight = true;
		}
	}

	virtual void NewRound() override
	{
		if (GroupId) Crowd().StopAttracting(GroupId);
		CowAt = Now() + 25.; CowTurn = CornTurn = 0; CowMemo = FPropMemo();
		Mice.Reset(); Corn.Reset(); bMiceFound = bTestFlight = bEarnFloaters = false;
		Floating.Reset(); Falling.Reset(); GroupId = 0; BossId = INDEX_NONE; BossPart = 0; Far = 0.f; EdgeRest = 0.f;
	}

	virtual void Step(float Dt) override
	{
		using namespace MoonTrick;
		SurferGravity = Surfers;
		Car.AirGravity = Air; Car.GroundGravity = Land; Car.FlipMinAir = Flip;
		ABuggyPawn* C = Buggy();
		const FVector P = C ? C->GetActorLocation() : FVector::ZeroVector;
		Car.bFloat = IsEventOn() && C && C->IsFree();
		if (Car.bFloat) Car.FloatZ = High(FVector2f(P.X, P.Y)) + CarFloats * 100.f;
		// On a long flight the camera slowly goes back, so the place where you come down is in the picture.
		Far = FMath::FInterpTo(Far, C && C->GetState().AirTime > 1.f ? Camera * Ease((C->GetState().AirTime - 1.f) / 2.f) : 0.f, Dt, 1.8f);
		if (C) Edge(*C, P, Dt);
		PullLever(Dt);
		WatchBoss();
		for (auto It = Falling.CreateIterator(); It; ++It) if (Now() > It->Value) It.RemoveCurrent();
	}

	virtual float Back() const override { return Far; }

	// ---- the crowd

	virtual float Lift(const FSurfer& S, double Clock) override
	{
		if (S.Info->bBoss || S.Info->bFlies || S.bDead || !Crowd().IsWalking(S) || Clock < S.StopUntil) return 0.f;
		// They hop instead of walking, everybody at another moment. They are just as fast.
		const float T = FMath::Frac(float(Clock / 1.5 + S.Id * .377));
		return MoonTrick::Hop * 400.f * T * (1.f - T);
	}

	virtual void Moved(FSurfer& S, float Dt) override
	{
		using namespace MoonTrick;
		if (IsEventOn())
		{
			if (S.Info->bBoss || S.Info->bFlies || S.bOurs) return;
			const double Until = Home->Plan->Seconds - EventSeconds();
			if (!Floating.Contains(S.Id))
			{
				if (Until < 1.5 || S.Mood == ESurferMood::Held || !Crowd().Hold(S, (float)Until + 1.f, Crowd().Has(S, ESurferClip::Drift) ? ESurferClip::Drift : ESurferClip::Bubble, true)) return;
				Floating.Add(S.Id, FVector(S.Pos.X, S.Pos.Y, Now()));
			}
			const FVector* From = Floating.Find(S.Id);
			// Somebody else has them now, like a bubble or a dog.
			if (!From || S.Mood != ESurferMood::Held) return;
			const float T = float(Now() - From->Z), Look = FMath::Frac(S.Id * .618f), Up = FMath::Lerp(Lowest.Get(), Highest.Get(), Look) * 100.f;
			const FVector2f At(From->X + 120.f * FMath::Sin(T * .5f + Look * 9.f), From->Y + 120.f * FMath::Cos(T * .43f + Look * 7.f));
			S.Pos = OnGround(Crowd().Grid.CanWalk(At) ? At : S.Flat(), Up * Ease(T / 3.f) + 40.f * FMath::Sin(T * 1.3f + Look * 20.f) * Ease(T / 3.f));
			S.Yaw += (Look - .5f) * 50.f * Dt;
			return;
		}
		// The fall hurts once they're down.
		if (Falling.IsEmpty() || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || !Falling.Remove(S.Id)) return;
		// A share of a normal surfer's health in this wave, so the strong ones hardly mind.
		const float Wave = S.MaxHealth / FMath::Max(S.Info->Health, .01f);
		Crowd().Hurt(S, FGameData::Get().Enemy("Surfer").Health * Wave * FallHurts / 100.f, { INDEX_NONE, "Gravity" });
	}

	// ---- WHY

	virtual void EventSoon() override
	{
		// They stand around the lever and wonder what it does.
		if (GroupId) return;
		const FMapZone* Z = FMapTables::Zone(FName(MoonTrick::Moon), "Lever");
		if (!Z) return;
		FAttraction A;
		A.Kind = "Lever"; A.At = OnGround(Z->At); A.Reach = 45.f; A.Ring = 5.f; A.Holds = 14; A.Stay = 7.f; A.Rest = 40.f;
		GroupId = Crowd().Attract(MoveTemp(A));
	}

	virtual void EventBegins() override
	{
		// The game also starts WHY during the boss fight, inside Step after the menu request was sampled.
		bEarnFloaters = !Home->EventByHand();
		if (GroupId) Crowd().StopAttracting(GroupId);
		GroupId = 0;
		Floating.Reset(); Falling.Reset();
		Round().Noise2D("GurgleBurp");
		if (ABuggyPawn* C = Buggy()) { C->Shake(.4f); if (C->GetState().GroundedWheels > 0) C->Hop(420.f); }
		// Whatever was stuck in the craters comes loose.
		int32 Left = Home->Plan->Chests;
		for (const FMapZone* Z : FMapTables::Zones(FName(MoonTrick::Moon), "LooseChest")) if (Left-- > 0) Chests(Z->At, 1, 0.f);
	}

	virtual void EventEnds() override
	{
		for (FSurfer& S : Crowd().Surfers)
		{
			if (S.bDead || S.Mood != ESurferMood::Held || !Floating.Contains(S.Id)) continue;
			Crowd().LetGo(S, FVector(0, 0, -50));
			Falling.Add(S.Id, Now() + 8.);
		}
		Floating.Reset();
		Round().Noise2D("WhaleFall");
	}

	// ---- what a save keeps: who floats and who still falls, and how far the boss's fight has come
	virtual void Keep(FMapKeep& K) override
	{
		// Since when somebody floats and until when a fall still hurts are times on the round's clock, which starts somewhere else after loading.
		const double Clock = Now();
		TMap<int32, FVector> Up;
		TMap<int32, double> Down;
		for (const TPair<int32, FVector>& F : Floating) Up.Add(F.Key, FVector(F.Value.X, F.Value.Y, F.Value.Z - Clock));
		for (const TPair<int32, double>& F : Falling) Down.Add(F.Key, F.Value - Clock);
		K.Who(TEXT("floating"), Up); K.Who(TEXT("falling"), Down);
		if (K.Reads() && K.Has(TEXT("floating"))) { Floating.Reset(); for (const TPair<int32, FVector>& F : Up) Floating.Add(F.Key, FVector(F.Value.X, F.Value.Y, Clock + FMath::Clamp(F.Value.Z, -3600., 0.))); }
		if (K.Reads() && K.Has(TEXT("falling"))) { Falling.Reset(); for (const TPair<int32, double>& F : Down) Falling.Add(F.Key, Clock + FMath::Clamp(F.Value, 0., 8.)); }
		K(TEXT("earnFloaters"), bEarnFloaters);
		K(TEXT("testFlight"), bTestFlight); K(TEXT("testHole"), TestHole);
		K(TEXT("lever"), ArmAngle, -90.f, 90.f);
		double CowIn = CowAt - Clock;
		K(TEXT("cowIn"), CowIn); K(TEXT("cowTurn"), CowTurn, 0, 100000000);
		if (K.Reads()) CowAt = Clock + CowIn;
		K(TEXT("cornTurn"), CornTurn, 0, 100000000);
		K.List(TEXT("corn"), Corn, [Clock](FMapKeep& One, FCorn& Piece)
		{
			double Age = Clock - Piece.Since;
			One(TEXT("at"), Piece.At); One(TEXT("age"), Age); One(TEXT("spin"), Piece.Spin); One(TEXT("size"), Piece.Size, .1f, 5.f);
			if (One.Reads()) Piece.Since = Clock - Age;
		}, 1000);
		K.List(TEXT("mice"), Mice, [Clock](FMapKeep& One, FMouse& Mouse)
		{
			double Age = Clock - Mouse.Since;
			FVector At = Mouse.At.GetLocation();
			FQuat Rotation = Mouse.At.GetRotation();
			One(TEXT("at"), At); One(TEXT("turn"), Rotation); One(TEXT("age"), Age);
			One(TEXT("gone"), Mouse.bGone); One(TEXT("back"), Mouse.bBack);
			if (One.Reads()) { Mouse.Since = Clock - Age; Mouse.At = FTransform(Rotation, At); }
		}, 256);
		if (K.Reads()) bMiceFound = !Mice.IsEmpty();
		// Without these the boss's fight would start WHY once more for a third of his health that is long gone.
		K.Who(TEXT("boss"), BossId); K(TEXT("bossPart"), BossPart, 0, 2);
		K(TEXT("edgeRest"), EdgeRest, -1e6f, 10.f); K(TEXT("cameraBack"), Far, 0.f, 200.f);
	}
	virtual void Restored() override
	{
		// Nobody is held when a moment is loaded, so whoever floated is taken up again, from where they were.
		const double Until = IsEventOn() && Home->Plan ? Home->Plan->Seconds - EventSeconds() : 0.;
		for (auto It = Floating.CreateIterator(); It; ++It)
		{
			FSurfer* S = Until > 0. ? Crowd().Find(It->Key) : nullptr;
			if (!S || S->Info->bBoss || S->Info->bFlies || S->bOurs || S->Mood == ESurferMood::Held
				|| !Crowd().Hold(*S, (float)Until + 1.f, Crowd().Has(*S, ESurferClip::Drift) ? ESurferClip::Drift : ESurferClip::Bubble, true)) It.RemoveCurrent();
		}
	}

	/** F1: the next jump of the cow is now. */
	void CowNow() { CowAt = Now(); CowTurn = 0; }

	virtual void Draw() override
	{
		using namespace MoonTrick;
		if (bCow) DrawCow();
		if (bMice) DrawMice();
		if (bCorn) DrawCorn();
		const FMapZone* Z = FMapTables::Zone(FName(Moon), "Lever");
		if (!Z) return;
		// LOW, HIGH and WHY. The lamp of the setting it's on is lit, on the rim of the dial.
		const EMapEvent Stage = Home->Clock.Stage;
		const int32 Is = Stage == EMapEvent::Now ? 2 : Stage == EMapEvent::Soon ? 1 : 0;
		const bool bDial = IsValid(Arm) && Arm->GetInstanceCount() == 1;
		// The three lamps with their faces are one model, in the space of the lever's arm. The one that counts gets its lit twin over it.
		static const FName LampsLit[] = { "Lever_lit_low", "Lever_lit_high", "Lever_lit_why" };
		if (bDial && Shows("Lever_lamps") && Shows(LampsLit[0]) && Shows(LampsLit[1]) && Shows(LampsLit[2]))
		{
			const float Blinks = Is == 0 ? 0.f : .15f + .15f * FMath::Sin((float)Now() * (Is == 2 ? 14.f : 7.f));
			Art().Put("Lever_lamps", ArmRest);
			Art().Put(LampsLit[Is], ArmRest, NAME_None, 0.f, nullptr, 1.f, Blinks);
			if (!bBack || !Shows("Lever_back_dial") || !Shows("Lever_back_arm")) return;
			// The same once more on the back of the post, so it can be read from behind too.
			const FVector Hub = ArmRest.GetLocation(), Post(Z->At.X, Z->At.Y, Hub.Z);
			const FTransform Rear(FQuat(FVector::UpVector, PI) * ArmRest.GetRotation(), Hub + (Post - Hub).GetSafeNormal2D() * BackWay, ArmRest.GetScale3D());
			Art().Put("Lever_back_dial", Rear);
			Art().Put("Lever_back_arm", FTransform(FQuat(FVector::YAxisVector, FMath::DegreesToRadians(ArmShown))) * Rear);
			Art().Put("Lever_lamps", Rear);
			Art().Put(LampsLit[Is], Rear, NAME_None, 0.f, nullptr, 1.f, Blinks);
			return;
		}
		for (int32 i = 0; i < 3; ++i)
		{
			const FVector At = bDial ? ArmRest.GetLocation() + ArmRest.GetRotation().RotateVector(FQuat(FVector::YAxisVector, FMath::DegreesToRadians(Settings[i])).RotateVector(FVector(0, 0, 1130))) : OnGround(Z->At, 3900.f + i * 420.f);
			Put(EToyShape::Sphere, At, FVector(bDial ? 130 : 330), i == 2 ? Red : i ? Cheese : Light, FQuat::Identity, i == Is ? 3.f + FMath::Sin((float)Now() * 7.f) : 0.f);
		}
	}

	virtual void Lines(TArray<FMapLine>& Out) override
	{
		const FMapZone* Z = FMapTables::Zone(FName(MoonTrick::Moon), "Edge");
		if (!Z) return;
		FMapLine& L = Out.AddDefaulted_GetRef();
		L.Color = MoonTrick::Light; L.Width = 2.f;
		const FVector2f Mid = (Z->At + Z->To) * .5f, Half = (Z->To - Z->At).GetAbs() * .5f;
		for (int32 i = 0; i <= 40; ++i) L.Points.Add(Mid + FVector2f(Half.X * FMath::Cos(i * PI / 20.f), Half.Y * FMath::Sin(i * PI / 20.f)));
	}

private:
	/** The edge is an oval. Whoever drives over it comes back in on the other side, just as fast and just as high, or is thrown back. */
	void Edge(ABuggyPawn& C, const FVector& P, float Dt)
	{
		using namespace MoonTrick;
		EdgeRest -= Dt;
		const FMapZone* Z = FMapTables::Zone(FName(Moon), "Edge");
		if (bTestFlight && C.GetState().GroundedWheels > 0 && FVector::DistSquared2D(P, TestHole) > FMath::Square(1000.)) bTestFlight = false;
		if (!Z || EdgeRest > 0.f || !C.IsFree()) return;
		const FVector2f Mid = (Z->At + Z->To) * .5f, Half = (Z->To - Z->At).GetAbs() * .5f, D = FVector2f(P.X, P.Y) - Mid;
		const float Over = FMath::Sqrt(FMath::Square(D.X / Half.X) + FMath::Square(D.Y / Half.Y));
		const FVector V = C.GetState().Velocity;
		const FVector2f Out = FVector2f(D.X * Half.Y / Half.X, D.Y * Half.X / Half.Y).GetSafeNormal(), Fast(V.X, V.Y); // divided by the square of Half, it would be so short that GetSafeNormal gives zero
		if (Over < 1.f || (Fast | Out) <= 0.f) return;
		EdgeRest = .4f;
#if defined(WB_MAP_TRICKS)
		if (EdgeWay.On())
		{
			const FVector2f Rim = D / Over, To = Mid - Rim * (1.f - 600.f / FMath::Max(Rim.Size(), 1.f));
			const float Above = FMath::Max((float)P.Z - High(Mid + Rim), 80.f);
			Round().Fx()->Foam(P, 1.f);
			C.Shift(FVector(To.X, To.Y, High(To) + Above) - P);
			Round().Fx()->Foam(FVector(To.X, To.Y, High(To) + Above), 1.f);
			Round().Noise2D("BoardAway");
			if (!bTestFlight && CanEarn()) FTankHats::Add("RoundTheMoon");
			return;
		}
#endif
		const FVector2f Along = (Fast - Out * (Fast | Out)) * .6f - Out * (EdgeIn * 100.f);
		C.Toss(FVector(Along.X, Along.Y, EdgeUp * 100.f));
		C.Shake(.4f);
		Round().Fx()->Foam(P, 1.5f);
		Round().Noise("CastleBoing", P);
	}

	bool CanEarn() const
	{
		return !Round().bQuiet && !Round().IsOver() && (FTankHats::bAlways || (Round().HasSetup() && Buggy() && !Buggy()->bAutoDrive));
	}

	/** Count actual defeats before the pose changes. A surfer who went home or stopped floating earns nothing. */
	virtual void Beaten(const FSurfer& S) override
	{
		if (!CanEarn() || Round().GetPhase() != ERoundPhase::Fighting) return;
		if (S.Info->Name == "SurferKing") FTankHats::Best("Boss", 1);
		if (bEarnFloaters && IsEventOn() && S.Mood == ESurferMood::Held && Floating.Remove(S.Id)) FTankHats::Add("Floaters");
	}

	/** The cow jumps over the moon, from one side to the other, each time from somewhere else. */
	void DrawCow()
	{
		using namespace MoonTrick;
		const double T = Now() - CowAt;
		if (T < 0.) return;
		const float Share = float(T) / CowSeconds;
		if (Share >= 1.f) { CowAt += FMath::Max(CowEvery, CowSeconds + 1.f); ++CowTurn; return; }
		if (!Shows("MoonCow")) return;
		// Another way each time: a fixed turn, so nothing of the round's luck is used up for a cow.
		const float Yaw = FRotator::NormalizeAxis(CowTurn * 137.5f + 20.f), Along = (Share - .5f) * 2.f;
		const FVector Ahead = FRotator(0.f, Yaw, 0.f).Vector(), Side = FRotator(0.f, Yaw + 90.f, 0.f).Vector();
		// She passes beside the tank, not over it. On both sides she comes up from below the edge.
		const FVector At = Ahead * (Along * CowWay) + Side * 9000.f + FVector(0, 0, CowHigh - 14000.f * Along * Along);
		Art().Put("MoonCow", FTransform(FQuat(Side, FMath::DegreesToRadians(28.f * Along)) * FPropArt::Facing(Yaw), At, FVector(CowSize)), "Run", float(T), &CowMemo);
	}

	/** Mice look out of holes. When the car comes too near they are gone, and after a while the eyes come back first. */
	void DrawMice()
	{
		using namespace MoonTrick;
		const ABuggyPawn* C = Buggy();
		static const FName Mouse("MoonMouse"), Duck("Duck"), Peek("Peek"), Nibble("Nibble");
		if (!C || !Shows(Mouse)) return;
		if (!bMiceFound)
		{
			bMiceFound = true;
			for (const FMapZone* Z : FMapTables::Zones(FName(Moon), "MouseHole"))
			{
				FMouse& M = Mice.AddDefaulted_GetRef();
				const FVector2f Tilt = Slope(Z->At);
				M.At = FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector(-Tilt.X, -Tilt.Y, 1.).GetSafeNormal()) * FPropArt::Facing(Mice.Num() * 100.f), OnGround(Z->At));
				M.Since = Now() - Mice.Num() * .9;
			}
		}
		const double Clock = Now();
		const FVector P = C->GetActorLocation();
		for (FMouse& M : Mice)
		{
			const double Far2 = FVector::DistSquared2D(P, M.At.GetLocation());
			if (Far2 > FMath::Square((double)SeeMice)) continue;
			const float T = float(Clock - M.Since), Fright = MouseShy * 100.f;
			if (!M.bGone && Far2 < FMath::Square(Fright)) { M.bGone = true; M.bBack = false; M.Since = Clock; }
			else if (M.bGone && T > 3.f && Far2 > FMath::Square(Fright * 1.3f)) { M.bGone = false; M.bBack = true; M.Since = Clock; }
			else if (M.bBack && T >= 1.5f) { M.bBack = false; M.Since = Clock; }
			Art().Put(Mouse, M.At, M.bGone ? Duck : M.bBack ? Peek : Nibble, FMath::Max(float(Clock - M.Since), 0.f), &M.Memo);
		}
	}

	/** Popcorn from the corn field's silo keeps raining down around the car. It falls as slowly as everything here, hops once, lies there and is gone. */
	void DrawCorn()
	{
		using namespace MoonTrick;
		const ABuggyPawn* C = Buggy();
		static const FName Popcorn("Moon_popcorn");
		if (!C || !Shows(Popcorn)) return;
		const FVector P = C->GetActorLocation();
		const double Clock = Now();
		const float Down = CornFrom / CornFall, Lives = Down + CornHop + CornRests;
		while (Corn.Num() > CornMany) Corn.Pop();
		while (Corn.Num() < CornMany)
		{
			const double Since = Clock - Lives * Corn.Num() / CornMany;
			DropCorn(Corn.AddDefaulted_GetRef(), P, Since);
		}
		for (FCorn& K : Corn)
		{
			float T = float(Clock - K.Since);
			if (T >= Lives || FVector::DistSquared2D(P, K.At) > FMath::Square((double)CornAway * 1.5)) { DropCorn(K, P, Clock); T = 0.f; }
			const float Hops = FMath::Clamp((T - Down) / CornHop, 0.f, 1.f);
			const float Up = T < Down ? CornFrom - CornFall * T : 500.f * Hops * (1.f - Hops);
			// It turns until it lies still, and shrinks away in the last half second.
			const float Turn = FMath::Min(T, Down + CornHop) * K.Spin, Size = K.Size * FMath::Clamp((Lives - T) * 2.f, 0.f, 1.f);
			if (Size > .01f) Art().Put(Popcorn, FTransform(FRotator(Turn, K.Spin * 7.f, Turn * .6f), K.At + FVector(0, 0, Up + 45.f * K.Size), FVector(Size)));
		}
	}

	/** In the last wave the lever goes to WHY twice more, when the boss is down to two thirds and to one third. */
	void WatchBoss()
	{
		const FSurfer* B = Crowd().Boss();
		if (!MoonTrick::AtBoss.On() || !B || Round().GetPhase() != ERoundPhase::Fighting || Round().Wave() != Round().WaveCount()) return;
		if (B->Id != BossId) { BossId = B->Id; BossPart = 0; }
		const int32 Part = B->Health < B->MaxHealth * .33f ? 2 : B->Health < B->MaxHealth * .66f ? 1 : 0;
		if (Part <= BossPart || IsEventOn()) return;
		BossPart = Part;
		Home->StartEvent();
	}

	/** The lever's arm is a piece of the map that points straight up. It swings to the setting that counts, and trembles while they fiddle with it. */
	void PullLever(float Dt)
	{
		if (!bLooked)
		{
			bLooked = true;
			for (TActorIterator<AArtInstances> It(Home->GetWorld()); It && !Arm; ++It)
			{
				TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
				for (UInstancedStaticMeshComponent* M : All) if (M->GetStaticMesh() && M->GetStaticMesh()->GetName() == TEXT("Lever_arm") && M->GetInstanceTransform(0, ArmRest, true)) { Arm = M; break; }
			}
			if (Arm) { Arm->SetMobility(EComponentMobility::Movable); Arm->SetCastShadow(false); }  // shadows of moving things cost the most
		}
		if (!IsValid(Arm) || Arm->GetInstanceCount() != 1) return;
		const EMapEvent Stage = Home->Clock.Stage;
		const float Shaky = Stage == EMapEvent::Soon ? 3.f * FMath::Sin((float)Now() * 11.f) : 0.f;
		ArmAngle = FMath::FInterpTo(ArmAngle, Settings[Stage == EMapEvent::Now ? 2 : Stage == EMapEvent::Soon ? 1 : 0], Dt, Stage == EMapEvent::Now ? 9.f : 2.5f);
		if (FMath::Abs(ArmAngle + Shaky - ArmShown) < .05f) return;
		ArmShown = ArmAngle + Shaky;
		FTransform T = ArmRest;
		T.SetRotation(ArmRest.GetRotation() * FQuat(FVector::YAxisVector, FMath::DegreesToRadians(ArmShown)));
		static TArray<FTransform> One;
		One.SetNum(1); One[0] = T;
		Arm->BatchUpdateInstancesTransforms(0, One, true, FInstancePool::bRebuild);
	}

	/** Degrees away from straight up for LOW, HIGH and WHY, as they're painted on the dial in art/map-moon/look/pieces.py. */
	static constexpr float Settings[3] = { -71.f, -10.f, 61.f };
	TObjectPtr<UInstancedStaticMeshComponent> Arm = nullptr;
	FTransform ArmRest;
	float ArmAngle = Settings[0], ArmShown = 0.f;
	bool bLooked = false;
	/** Who floats, with the place and the moment where it began. Who falls, and until when that counts. */
	TMap<int32, FVector> Floating;
	TMap<int32, double> Falling;
	struct FMouse
	{
		FTransform At;
		FPropMemo Memo;
		double Since = 0.;
		/** Down in the hole. Or on the way back up. */
		bool bGone = false, bBack = false;
	};
	TArray<FMouse> Mice;
	bool bMiceFound = false, bTestFlight = false, bEarnFloaters = false;
	FVector TestHole = FVector::ZeroVector;
	struct FCorn
	{
		/** Where it comes down. */
		FVector At = FVector::ZeroVector;
		double Since = 0.;
		float Spin = 0.f, Size = 1.f;
	};
	TArray<FCorn> Corn;
	int32 CornTurn = 0;
	/** Another place around the car for this piece. A fixed row of places, so nothing of the round's luck is used up. */
	void DropCorn(FCorn& K, const FVector& P, double Since)
	{
		const float Look = FMath::Frac(++CornTurn * .618034f), Turned = CornTurn * 2.39996f;
		const FVector2f To = FVector2f(P.X, P.Y) + FVector2f(FMath::Cos(Turned), FMath::Sin(Turned)) * MoonTrick::CornAway * FMath::Sqrt(.02f + .98f * FMath::Frac(CornTurn * .754878f));
		K.At = OnGround(To); K.Since = Since; K.Spin = 60.f + 120.f * Look; K.Size = .8f + .7f * Look;
	}
	FPropMemo CowMemo;
	double CowAt = 0.;
	int32 CowTurn = 0;
	float Far = 0.f, EdgeRest = 0.f;
	int32 GroupId = 0, BossId = INDEX_NONE, BossPart = 0;
};

static FMapTrickMaker MoonMaker(TEXT("Moon"), [] { return TUniquePtr<FMapTrick>(new FMoonTrick); });

static FTunePageMaker MoonPage(TEXT("Moon"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Moon"));
	P.Action(TEXT("Fire the burp hole"), AMapTricks::Do<FMoonTrick>(Me, [](FMoonTrick& T) { T.Burp(); }));
	P.Switch(TEXT("The lever has a second dial on its back"), "MoonLeverBack", [] { return MoonTrick::bBack; }, [](bool b) { MoonTrick::bBack = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("A cow jumps over the moon"), "MoonCow", [] { return MoonTrick::bCow; }, [](bool b) { MoonTrick::bCow = b; }).Starts(1).EveryCar();
	P.Number(TEXT("Seconds between two of her jumps"), TEXT(" s"), "MoonCowEvery", 5, 20, 300, 0, [] { return (double)MoonTrick::CowEvery; }, [](double V) { MoonTrick::CowEvery = V; }).Starts(75).EveryCar();
	P.Action(TEXT("Send the cow over now"), AMapTricks::Do<FMoonTrick>(Me, [](FMoonTrick& T) { T.CowNow(); }));
	P.Switch(TEXT("Mice look out of their holes"), "MoonMice", [] { return MoonTrick::bMice; }, [](bool b) { MoonTrick::bMice = b; }).Starts(1).EveryCar();
	P.Number(TEXT("How near the car may come to a mouse"), TEXT(" m"), "MoonMouseShy", 2, 0, 60, 0, [] { return (double)MoonTrick::MouseShy; }, [](double V) { MoonTrick::MouseShy = V; }).Starts(20).EveryCar();
	P.Switch(TEXT("Popcorn rains down"), "MoonCorn", [] { return MoonTrick::bCorn; }, [](bool b) { MoonTrick::bCorn = b; }).Starts(1).EveryCar();
	P.Number(TEXT("Pieces of popcorn around the car"), TEXT(""), "MoonCornMany", 2, 2, MoonTrick::CornMost, 0, [] { return (double)MoonTrick::CornMany; }, [](double V) { MoonTrick::CornMany = FMath::Clamp(FMath::RoundToInt32(V), 0, MoonTrick::CornMost); }).Starts(18).EveryCar();
	FMapTables::Lines(P, "Moon", { TEXT("AirGravity"), TEXT("GroundGravity"), TEXT("FlipAfter"), TEXT("CameraBack"), TEXT("SurferGravity"), TEXT("HopHeight"), TEXT("EdgeOver"), TEXT("EdgeIn"), TEXT("EdgeUp"),
		TEXT("FloatHeight"), TEXT("FloatLow"), TEXT("FloatHigh"), TEXT("FallHurts"), TEXT("WhyAtBoss") });
	AMapTricks::WaveLines(P, TEXT("Moon"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Moon")); });
