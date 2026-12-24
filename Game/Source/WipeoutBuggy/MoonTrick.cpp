// The moon: 0.4 of gravity in the air, coming back in on the other side of the edge, and the lever that goes to WHY in wave 9. The numbers come from art/map-moon.
// On the ground nothing changes, so the car drives there like everywhere else.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace MoonTrick
{
	const TCHAR* Moon = TEXT("Moon");
	const FMapValue Air(Moon, TEXT("AirGravity")), Land(Moon, TEXT("GroundGravity")), Surfers(Moon, TEXT("SurferGravity")), Flip(Moon, TEXT("FlipAfter")), Camera(Moon, TEXT("CameraBack")), Hop(Moon, TEXT("HopHeight")),
		EdgeWay(Moon, TEXT("EdgeOver")), EdgeIn(Moon, TEXT("EdgeIn")), EdgeUp(Moon, TEXT("EdgeUp")), CarFloats(Moon, TEXT("FloatHeight")), Lowest(Moon, TEXT("FloatLow")), Highest(Moon, TEXT("FloatHigh")), FallHurts(Moon, TEXT("FallHurts")), AtBoss(Moon, TEXT("WhyAtBoss"));
	const FLinearColor Cheese(.95f, .78f, .25f), Light(.7f, .9f, 1.f), Red(.9f, .1f, .08f);
	float Ease(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

class FMoonTrick : public FMapTrick
{
public:
	void Burp()
	{
		ABuggyPawn* C = Buggy();
		if (!C) return;
		// Right onto the hole, so it flies the way it always does.
		if (TActorIterator<AGeyser> It(Home->GetWorld()); It) C->PlaceAt(It->GetActorLocation(), It->Launch, 0.f);
	}

	virtual void NewRound() override
	{
		if (GroupId) Crowd().StopAttracting(GroupId);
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

	virtual void Draw() override
	{
		using namespace MoonTrick;
		const FMapZone* Z = FMapTables::Zone(FName(Moon), "Lever");
		if (!Z) return;
		// LOW, HIGH and WHY. The map has the lever's foot, this is the light that shows where it stands.
		const EMapEvent Stage = Home->Clock.Stage;
		const int32 Is = Stage == EMapEvent::Now ? 2 : Stage == EMapEvent::Soon ? 1 : 0;
		for (int32 i = 0; i < 3; ++i) Put(EToyShape::Sphere, OnGround(Z->At, 3900.f + i * 420.f), FVector(330), i == 2 ? Red : i ? Cheese : Light, FQuat::Identity, i == Is ? 3.f + FMath::Sin((float)Now() * 7.f) : 0.f);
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
			return;
		}
#endif
		const FVector2f Along = (Fast - Out * (Fast | Out)) * .6f - Out * (EdgeIn * 100.f);
		C.Toss(FVector(Along.X, Along.Y, EdgeUp * 100.f));
		C.Shake(.4f);
		Round().Fx()->Foam(P, 1.5f);
		Round().Noise("CastleBoing", P);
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

	/** Who floats, with the place and the moment where it began. Who falls, and until when that counts. */
	TMap<int32, FVector> Floating;
	TMap<int32, double> Falling;
	float Far = 0.f, EdgeRest = 0.f;
	int32 GroupId = 0, BossId = INDEX_NONE, BossPart = 0;
};

static FMapTrickMaker MoonMaker(TEXT("Moon"), [] { return TUniquePtr<FMapTrick>(new FMoonTrick); });

static FTunePageMaker MoonPage(TEXT("Moon"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Moon"));
	P.Action(TEXT("Fire the burp hole"), AMapTricks::Do<FMoonTrick>(Me, [](FMoonTrick& T) { T.Burp(); }));
	FMapTables::Lines(P, "Moon", { TEXT("AirGravity"), TEXT("GroundGravity"), TEXT("FlipAfter"), TEXT("CameraBack"), TEXT("SurferGravity"), TEXT("HopHeight"), TEXT("EdgeOver"), TEXT("EdgeIn"), TEXT("EdgeUp"),
		TEXT("FloatHeight"), TEXT("FloatLow"), TEXT("FloatHigh"), TEXT("FallHurts"), TEXT("WhyAtBoss") });
	AMapTricks::WaveLines(P, TEXT("Moon"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Moon")); });
