// The airport: six belts that carry everybody along, red buttons that turn them around, and in wave 11 Flight 9 lands. The numbers and places come from art/map-airport.
#include "AirportAnimals.h"
#include "AirportBoard.h"
#include "AirportKing.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "TankHats.h"
#include "TowerBase.h"
#include "TunePanel.h"
#include "WalkGrid.h"

namespace AirportTrick
{
	const TCHAR* Airport = TEXT("Airport");
	const FMapValue Rejoin(Airport, TEXT("BeltRejoin"));
	const FMapValue Speed(Airport, TEXT("BeltSpeed")), Back(Airport, TEXT("BackSeconds")), Rest(Airport, TEXT("RestSeconds")), Sits(Airport, TEXT("Sit")), CarRides(Airport, TEXT("CarRides")), CarShare(Airport, TEXT("CarShare")),
		Queue(Airport, TEXT("QueueSeconds")), QueueFrom(Airport, TEXT("QueueFrom")), Suitcases(Airport, TEXT("Suitcases")), PlaneHurts(Airport, TEXT("PlaneHurts")), PlaneHurtsCar(Airport, TEXT("PlaneHurtsCar")), Mood(Airport, TEXT("Mood"));
	const FLinearColor Rubber(.07f, .08f, .09f), Arrow(.95f, .75f, .1f), Backward(.95f, .2f, .12f), Red(.9f, .06f, .05f), Grey(.4f, .4f, .42f), White(.93f, .95f, .97f), Blue(.1f, .35f, .75f);
	/** The way down, rolling along the runway, and how high the back of the plane is once it stands. */
	constexpr float Approach = 5.f, Rolls = 9.f, Tall = 700.f;
	constexpr int32 Bounces = 7;
	/** The belts lie in a grid of squares of 2 m around the middle of the map. */
	constexpr int32 Across = 360, Down = 310;
}

class FAirportTrick : public FMapTrick
{
public:
	/** A button by hand: all of them, whether they rest or not. */
	void TurnAll() { for (FBelt& B : Belts) Press(B, true); }
	/** By hand: the pigeons fly up and the moles duck. */
	void Startle() { Animals.Startle(); }
	/** By hand: every row of the departure board flips once. */
	void FlipBoard() { Board.Flip(); }
	/** By hand: King Kelvin goes over. */
	void KnockKing() { King.Knock(); }
	/** F1, the airport's page. */
	static inline bool bRealSeats = true, bKeepRunway = true, bPrepareFlight = false;

	/** Keep the other layout beside the live one. Each has its own walking routes and gate worker. */
	void PrepareFlight()
	{
		if (!bPrepareFlight) { OtherLayout.Reset(); return; }
		if (OtherLayout) return;
		OtherLayout = MakeUnique<FWalkGrid>();
		const FRoadMap& M = Round().Map();
		OtherLayout->Load(bOtherGrid ? M.Name : FName("Airport-Flight9"), M.Tank);
	}

	void TakeAway() { bStands = false; Showing = 0.f; Bags.Reset(); StopQueue(); UseGrid(false); }

	virtual bool CanPutBack(const FVector& At, float Radius) const override
	{
		const FVector2f P(At.X, At.Y);
		const int32 i = SquareOf(P);
		if (Squares.IsValidIndex(i) && Squares[i]) return false;
		if (Showing <= 0.f) return true;
		// A parked plane can now cover a safe spot from before its arrival.
		if (bStands) return FVector2f::DistSquared(P, Stop) > FMath::Square(3600.f + Radius);
		// Flight 9 hits the car before it has collision. Leave its landing and rollout clear.
		const FVector2f D = P - Start;
		return FMath::Abs(D | FVector2f(-Heading.Y, Heading.X)) > 700.f + Radius ||
			(D | Heading) < -32000.f - 2600.f - Radius || (D | Heading) > FVector2f::Distance(Start, Stop) + 3400.f + Radius;
	}

	virtual void Begin() override
	{
		using namespace AirportTrick;
		Squares.Init(0, Across * Down);
		const FRoadMap& M = Round().Map();
		for (const FMapZone* Z : FMapTables::Zones(FName(Airport), "Belt"))
		{
			if (!M.Roads.IsValidIndex(Z->Road - 1) || Belts.Num() >= 250) continue;
			FBelt& B = Belts.AddDefaulted_GetRef();
			B.Name = Z->Name; B.Road = Z->Road - 1; B.From = Z->From; B.Until = FMath::Min(Z->Until, M.Roads[B.Road].Length() - 3.f); B.Half = Z->Width * .5f;
			for (const FMapZone* K : FMapTables::Zones(FName(Airport), "BeltButton")) if (K->Name == Z->Name) { B.Button = K->At; B.Reach = K->Width * .5f; }
			for (float A = B.From; A <= B.Until; A += 1.f) for (float O = -B.Half; O <= B.Half; O += 100.f)
				if (const int32 i = SquareOf(M.Roads[B.Road].At(A, O)); i != INDEX_NONE && !Squares[i]) Squares[i] = (uint8)Belts.Num();
		}
		FindPlane();
		if (Art().HasModel("Pigeon") || (Art().HasModel("Mole") && Art().HasModel("Mole_Hill"))) Animals.Begin(FName(Airport));
		if (const FMapZone* Z = FMapTables::Zone(FName(Airport), "Board")) Board.Begin(Home, OnGround(Z->At));
		if (const FMapZone* Z = FMapTables::Zone(FName(Airport), "SecurityLine")) King.Begin(OnGround(Z->At), FMath::RadiansToDegrees(FMath::Atan2(-Z->Way().X, Z->Way().Y)));
		// One sign a few metres before a belt reaches the runway, from both sides.
		if (const FMapZone* Z = FMapTables::Zone(FName(Airport), "Runway")) for (const FBelt& B : Belts)
		{
			const FRoad& R = M.Roads[B.Road];
			const auto IsOn = [Z, &R](float A) { const FVector2f D = R.At(A) - Z->At, Along = Z->Way(); return FMath::Abs(D.X * Along.Y - D.Y * Along.X) < Z->Width * .5f + 300.f && (D | Along) > 0.f && (D | Along) < Z->Length(); };
			for (float A = B.From; A < B.Until; A += 1.f)
			{
				if (!IsOn(A) && IsOn(A + 1.f)) Signs.Add(OnGround(R.At(A)), R.Forward(A));
				if (IsOn(A) && !IsOn(A + 1.f)) Signs.Add(OnGround(R.At(A + 1.f)), -R.Forward(A + 1.f));
			}
		}
	}

	virtual void NewRound() override
	{
		for (FBelt& B : Belts) { B.Flow = 1.f; B.BackUntil = B.RestUntil = 0.; B.bByHand = B.bPressed = false; }
		StopQueue();
		Grumpy.Reset(); SentBack.Reset(); Ride = FVector2f::ZeroVector;
		QueueAge = QueueCheck = 0.; bQueueOpen = true; QueueGuests.Reset(); QueueWalking.Reset();
		Animals.Reset();
		King.Reset(); Board.Reset();
		TakeAway();
		PrepareFlight();
	}

	virtual void Step(float Dt) override
	{
		using namespace AirportTrick;
		const double T = Now();
		for (auto It = Grumpy.CreateIterator(); It; ++It) if (T > It->Value) It.RemoveCurrent();
		ABuggyPawn* C = Buggy();
		const FVector P = C ? C->GetActorLocation() : FVector(0, 0, 1e6);
		for (FBelt& B : Belts)
		{
			// Turning round takes it a moment.
			B.Flow = FMath::FInterpConstantTo(B.Flow, T < B.BackUntil ? -1.f : 1.f, Dt, 4.f);
			B.Phase = FMath::Fmod(B.Phase + B.Flow * Speed * Dt + 8.f, 8.f);
			// Cars often fly over it, so a little above it counts too.
			// Even with zero rest in F1, a parked car may press only once until it drives off.
			const bool bOnButton = C && (B.bPressed || T >= B.RestUntil) && B.Reach > 0.f && FVector2f::DistSquared(FVector2f(P.X, P.Y), B.Button) < FMath::Square(B.Reach + 150.f) && P.Z - High(B.Button) < 370.f;
			if (!bOnButton) B.bPressed = false;
			else if (!B.bPressed && T >= B.RestUntil) { B.bPressed = Rest < .5f; Press(B); }
		}
		// The car takes on the belt's speed in about a third of a second. In the air it simply keeps what it has.
		FVector2f Want = FVector2f::ZeroVector;
		if (C && CarRides.On() && P.Z - High(FVector2f(P.X, P.Y)) < 260.f) Want = Push(FVector2f(P.X, P.Y)) * (CarShare / 100.f);
		Ride += (Want - Ride) * FMath::Min(Dt * 9.f, 1.f);
		if (Want.IsZero() && Ride.Size() < 5.f) Ride = FVector2f::ZeroVector;
		Car.Carry = FVector(Ride.X, Ride.Y, 0);
		MoveBags(Dt);
		static const FName Bird("Pigeon"), Mole("Mole"), Hill("Mole_Hill");
		const bool bBirds = Shows(Bird), bMoles = Shows(Mole) && Shows(Hill);
		if (FAirportAnimals::bOn && (bBirds || bMoles))
		{
			const APlayerCameraManager* Eyes = UGameplayStatics::GetPlayerCameraManager(&Round(), 0);
			const auto HighAt = [this](const FVector2f& At) { return High(At); };
			const auto FreeAt = [this](const FVector2f& At) { return IsFree(At, 0.f); };
			const FAirportAnimals::FGround Ground{ HighAt, FreeAt };
			FVector Up = FVector::ZeroVector;
			if (Animals.Step(Dt, Eyes ? Eyes->GetCameraLocation() : P, P, Ground, Up, bBirds, bMoles)) Round().Noise("GooseFlaps", Up, .5f, 1.4f);
		}
		if (KingReady())
		{
			const APlayerCameraManager* Eyes = UGameplayStatics::GetPlayerCameraManager(&Round(), 0);
			const FVector There = King.Where();
			switch (King.Step(Dt, Eyes ? Eyes->GetCameraLocation() : P, P, [&] { return IsFree(FVector2f(There.X, There.Y), 0.f); }))
			{
			// Not the pinball's bell: that one climbs a note with every ring until the Pinball fires again.
			case FAirportKing::ESound::Beep: Round().Noise("NorbertBell", There, .45f, 1.7f); break;
			case FAirportKing::ESound::Bonk: Round().Noise("MiceBonk", There); break;
			default: break;
			}
		}
	}

	// ---- everybody who stands on a belt

	virtual void Moved(FSurfer& S, float Dt) override
	{
		using namespace AirportTrick;
		if (Crowd().InAir(S) || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride) return;
		const int32 i = SquareOf(S.Flat());
		if (i == INDEX_NONE || !Squares[i]) return;
		const FBelt& B = Belts[Squares[i] - 1];
		const FRoad& R = Round().Map().Roads[B.Road];
		const float Here = S.Mood == ESurferMood::Walk && S.Road == B.Road ? S.Along : R.Closest(S.Flat(), (B.From + B.Until) * .5f, (B.Until - B.From) * .5f + 2.f);
		// Whoever arrives at the back end stays there until it turns again. Spread out, or they'd all sit in one line.
		const bool bEnd = B.Flow < 0.f && Here < B.From + 1.f + (S.Id * 37 % 100) * .1f;
		const float Far = bEnd ? 0.f : B.Flow * Speed * Dt; // metres
		// Against the belt they'd walk on the spot. So they sit down on it, like baggage. The strong ones don't.
		const bool bRiding = Sits.On() && Speed > 0.f && B.Flow < 0.f && Crowd().IsWalking(S) && !S.Info->bBoss && S.Info->PushTaken > .5f && Now() >= S.StopUntil - .1;
		if (bRiding)
		{
			S.StopUntil = Now() + .12; S.StopClip = SeatFor(S, B);
		}
		bool bMoved = false;
		if (S.Mood == ESurferMood::Walk && S.Road == B.Road)
		{
			S.Along = FMath::Clamp(S.Along + Far, 0.f, R.Length()); Crowd().MarkRoadDirty();
			if (Now() < S.StopUntil) bMoved = Shove(S, R.At(S.Along, S.Off) - S.Flat());
		}
		else if (!bEnd)
		{
			bMoved = Shove(S, Push(S.Flat()) * Dt);
			// A stunned walker can travel many metres before taking another step.
			// Rejoin this road alongside the belt instead of running against it
			// to get back to the old spot. Here is measured on the belt's road.
			if (bMoved && S.Mood == ESurferMood::GoHome && S.Road == B.Road && Rejoin.On())
			{
				S.Along = Here;
				Crowd().MarkRoadDirty();
			}
		}
		// One credit per surfer who actually moved back, even if the player turns the seat animation off.
		if (bRiding && bMoved && Far < 0.f && !B.bByHand && !S.bOurs && !Round().bQuiet && !Round().IsOver() &&
			(FTankHats::bAlways || (Round().HasSetup() && Buggy() && !Buggy()->bAutoDrive)))
		{
			bool bBefore = false;
			SentBack.Add(S.Id, &bBefore);
			if (!bBefore) FTankHats::Add("SentBack");
		}
	}

	virtual FVector2f Slide(const FVector2f& At, float Dt) override { return Push(At) * Dt; }

	/** Somebody off the roads whose gate lies against the belt would walk on it forever, because it's faster than they are. They forget the gate and go straight to the tank. */
	virtual FVector2f Way(FSurfer& S, const FVector2f& Wants) override
	{
		if (S.Gate < 0) return Wants;
		const int32 i = SquareOf(S.Flat());
		if (i == INDEX_NONE || !Squares[i] || Belts[Squares[i] - 1].Flow <= 0.f) return Wants;
		if ((Wants.GetSafeNormal() | Push(S.Flat()).GetSafeNormal()) > -.5f) return Wants;
		S.Gate = INDEX_NONE;
		const FVector2f Straight = Crowd().Grid.Way(INDEX_NONE, S.Flat());
		return Straight.IsNearlyZero() ? Wants : Straight;
	}

	virtual float Pace(const FSurfer& S) override
	{
		if (Grumpy.IsEmpty()) return 1.f;
		const double* Until = Grumpy.Find(S.Id);
		return Until && Now() < *Until ? 1.f + AirportTrick::Mood / 100.f : 1.f;
	}

	/** On the plane instead of in it. */
	virtual float Lift(const FSurfer& S, double Clock) override { return !bOtherGrid || FVector2f::DistSquared(S.Flat(), Stop) > FMath::Square(4000.f) || S.Mood == ESurferMood::Fly ? 0.f : FMath::Clamp(High(S.Flat()) - (float)S.Pos.Z, 0.f, AirportTrick::Tall); }

	// ---- flight 9

	virtual void EventBegins() override
	{
		TakeAway();
		const FMapZone* Z = FMapTables::Zone(FName(AirportTrick::Airport), "Runway");
		if (!Z || !FindStop()) return;
		Start = Z->At; Heading = Z->Way(); Showing = .001f; Dropped = 0; HitRest = 0.f;
		Round().Noise2D("Slide");
	}

	virtual void EventStep(float Dt) override
	{
		using namespace AirportTrick;
		if (Showing <= 0.f || bStands) return;
		const float Was = Showing;
		Showing += Dt; HitRest -= Dt;
		const FVector P = PlaneAt(Showing), V = (P - PlaneAt(Was)) / FMath::Max(Dt, .001f);
		const float T = Showing - Approach;
		if (T <= 0.f) return;
		// At every bounce some suitcases fall out.
		const int32 Hops = FMath::Min(FMath::FloorToInt(T / Rolls * Bounces), Bounces), Want = FMath::RoundToInt(Suitcases.Get()) * Hops / Bounces;
		if (Dropped < Want)
		{
			Round().Noise("BigBang", P, .7f, 1.2f);
			for (const float Side : { -1.f, 1.f }) Round().Fx()->Foam(P + FVector(0, Side * 600.f, 40), 1.4f);
			if (ABuggyPawn* C = Buggy()) C->Shake(FMath::Clamp(1.f - float(FVector::Dist(C->GetActorLocation(), P)) / 12000.f, 0.f, .5f));
		}
		while (Dropped < Want)
		{
			const int32 Every = FMath::Max(FMath::RoundToInt(Suitcases.Get()) / FMath::Max(Home->Plan ? Home->Plan->Chests : 3, 1), 1);
			FBag B;
			B.bTest = Home->EventByHand(); // a suitcase can be collected long after the flight
			B.At = P - FVector(Heading.X, Heading.Y, 0) * 1500. + FVector(0, 0, 500);
			B.Vel = V * .45 + FVector(Dice.FRandRange(-600.f, 600.f), Dice.FRandRange(-1500.f, 1500.f), Dice.FRandRange(300.f, 900.f));
			B.bChest = Home->Plan && Dropped % Every == Every - 1 && Dropped / Every < Home->Plan->Chests;
			B.Tint = Dice.RandRange(0, 4); B.Turn = Dice.FRandRange(0.f, 360.f);
			Bags.Add(B); ++Dropped;
		}
		// Whoever is on the runway.
		if (P.Z - High(FVector2f(P.X, P.Y)) < 500.)
		{
			const FVector2f Flat(P.X, P.Y), Beside(-Heading.Y, Heading.X);
			for (FSurfer* S : Crowd().Gather(Flat, 3200.f))
			{
				const FVector2f D = S->Flat() - Flat;
				if (!IsLight(*S) || FMath::Abs(D | Beside) > 650.f || Now() < S->RammedUntil) continue;
				S->RammedUntil = Now() + 2.;
				const float Side = (D | Beside) < 0.f ? -1.f : 1.f;
				Crowd().KnockDown(*S, V * .5 + FVector(Beside.X, Beside.Y, 0) * Side * 700.f + FVector(0, 0, 700));
				Crowd().Hurt(*S, S->MaxHealth * PlaneHurts / 100.f, { INDEX_NONE, "Flight 9" });
			}
			if (ABuggyPawn* C = Buggy(); C && C->IsFree() && HitRest <= 0.f)
			{
				const FVector Q = C->GetActorLocation();
				const FVector2f D = FVector2f(Q.X, Q.Y) - Flat;
				if (FMath::Abs(D | Beside) < 700.f && (D | Heading) > -2600.f && (D | Heading) < 3400.f && Q.Z < P.Z + 700.)
				{
					// It slides along in front of it, with a little less paint.
					HitRest = 1.5f;
					C->Toss(FVector(V.X, V.Y, 0) * 1.12 + FVector(0, 0, 350));
					Round().HurtCar(PlaneHurtsCar, TEXT("Flight 9"));
					Round().Noise("CarHit", Q);
				}
			}
		}
		if (T >= Rolls) Arrived(true);
	}

	// Test the turned footprint against both sides and both ends of the strip, including a camper van's overhang.
	virtual const TCHAR* NoBuild(const FVector2f& At, FName Type, float Yaw, bool bMerged) const override
	{
		if (!bKeepRunway) return nullptr;
		static const FMapZone* Z = FMapTables::Zone(FName(AirportTrick::Airport), "Runway");
		if (!Z || Z->Width <= 0.f || Z->Length() <= 0.f) return nullptr;
		const FVector2f X = FVector2f(1, 0).GetRotated(Yaw), Y(-X.Y, X.X);
		const bool bVan = Type == "HermitCrab";
		const FVector2f Half = bMerged ? FTowerBase::MergedHalf(Type) : bVan ? FVector2f(520, 660) : FVector2f(415, 415);
		const FVector2f D = At - Y * (bVan ? 140.f : 0.f) - (Z->At + Z->To) * .5f;
		const FVector2f Along = Z->Way(), Across(-Along.Y, Along.X);
		const auto Apart = [&](const FVector2f& Axis)
		{
			const float Tower = FMath::Abs(X | Axis) * Half.X + FMath::Abs(Y | Axis) * Half.Y;
			const float Strip = (FMath::Abs(Along | Axis) * Z->Length() + FMath::Abs(Across | Axis) * Z->Width) * .5f;
			return FMath::Abs(D | Axis) >= Tower + Strip;
		};
		return Apart(Across) || Apart(Along) || Apart(X) || Apart(Y) ? nullptr : TEXT("Keep the runway free, a plane is late");
	}

	virtual void EventEnds() override { if (Showing > 0.f && !bStands) Arrived(false); StopQueue(); }
	virtual void EventPast() override { if (FindStop()) Arrived(false); }

	// ---- what a save keeps: the belts that run backwards, Flight 9 wherever it is, and every suitcase, also the ones that lie there long after
	virtual void EventResumes() override
	{
		if (const FMapZone* Z = FMapTables::Zone(FName(AirportTrick::Airport), "Runway")) { Start = Z->At; Heading = Z->Way(); }
		FindStop();
	}
	virtual void Keep(FMapKeep& K) override
	{
		// Times on the round's clock, which starts somewhere else after loading.
		const double Clock = Now();
		TArray<FVector> Run;
		for (const FBelt& B : Belts) Run.Add(FVector(B.Flow < 0.f ? -1. : 1., FMath::Max(B.BackUntil - Clock, 0.), FMath::Max(B.RestUntil - Clock, 0.)));
		K(TEXT("belts"), Run, 64);
		if (K.Reads()) for (int32 i = 0; i < FMath::Min(Run.Num(), Belts.Num()); ++i)
		{
			Belts[i].Flow = Run[i].X < 0. ? -1.f : 1.f;
			Belts[i].BackUntil = Run[i].Y > 0. ? Clock + FMath::Min(Run[i].Y, 3600.) : 0.;
			Belts[i].RestUntil = Run[i].Z > 0. ? Clock + FMath::Min(Run[i].Z, 3600.) : 0.;
		}
		// The old belt list stores direction only. During a reversal the speed passes through zero.
		for (int32 i = 0; i < Belts.Num(); ++i)
		{
			FBelt& B = Belts[i];
			K(*FString::Printf(TEXT("beltFlow%d"), i), B.Flow, -1.f, 1.f);
			K(*FString::Printf(TEXT("beltPhase%d"), i), B.Phase, 0.f, 8.f);
			K(*FString::Printf(TEXT("beltPressed%d"), i), B.bPressed);
			K(*FString::Printf(TEXT("beltManual%d"), i), B.bByHand);
		}
		Animals.Keep(K);
		K(TEXT("beltRide"), Ride);
		K.Who(TEXT("sentBack"), SentBack);
		TMap<int32, double> Times;
		if (!K.Reads()) for (const auto& G : Grumpy) Times.Add(G.Key, G.Value - Clock);
		K.Who(TEXT("grumpy"), Times);
		if (K.Reads()) for (const auto& G : Times) Grumpy.Add(G.Key, Clock + FMath::Clamp(G.Value, 0., 12.));
		if (!K.Reads())
		{
			const FAttraction* A = Crowd().Attraction(QueueId);
			bQueueOpen = A != nullptr;
			QueueAge = A ? Clock - A->Began : 0.;
			QueueCheck = A ? A->Next - Clock : 0.;
			QueueGuests.Reset(); QueueWalking.Reset();
			if (A) for (const FSurfer& S : Crowd().Surfers) if (!S.bDead && S.Lure == QueueId)
			{
				QueueGuests.Add(S.Id, FVector(S.LureUntil - Clock, S.LureStay, S.bLureThere ? 1. : 0.));
				if (S.Mood != ESurferMood::Gather) QueueWalking.Add(S.Id);
			}
		}
		K(TEXT("queueOpen"), bQueueOpen); K(TEXT("queueAge"), QueueAge, 0., 3600.);
		K(TEXT("queueCheck"), QueueCheck); K.Who(TEXT("queueGuests"), QueueGuests);
		K.Who(TEXT("queueWalking"), QueueWalking);
		K(TEXT("planeShows"), Showing, 0.f, 3600.f); K(TEXT("planeStands"), bStands); K(TEXT("planeHitRest"), HitRest, -1e6f, 10.f);
		K(TEXT("bagsDropped"), Dropped, 0, 1000);
		K.List(TEXT("bags"), Bags, [](FMapKeep& One, FBag& B)
		{
			One(TEXT("at"), B.At); One(TEXT("vel"), B.Vel); One(TEXT("turn"), B.Turn, -1e5f, 1e5f); One(TEXT("tint"), B.Tint, 0, 4);
			One(TEXT("chest"), B.bChest); One(TEXT("down"), B.bDown); One(TEXT("test"), B.bTest);
		}, 400);
	}
	virtual void Restored() override
	{
		for (FBag& B : Bags) if (B.Vel.Size() > 20000.) B.Vel = B.Vel.GetSafeNormal() * 20000.;
		// A plane that isn't rolling stands at its gate, and one that rolls needs its event.
		if (Showing > 0.f && (bStands || !IsEventOn()) && FindStop()) Arrived(bStands && IsEventOn() && bQueueOpen, false);
		else if (Showing <= 0.f || !IsEventOn()) { Showing = 0.f; bStands = false; UseGrid(false); }
		Car.Carry = FVector(Ride.X, Ride.Y, 0.);
		if (FAttraction* A = Crowd().Attraction(QueueId))
		{
			A->Began = Now() - QueueAge; A->Next = Now() + QueueCheck;
			for (const auto& Guest : QueueGuests)
			{
				FSurfer* S = Crowd().Find(Guest.Key);
				if (!S || S->bDead || S->bOurs || S->Info->bBoss || S->Lure) continue;
				// Lure checks whether they can join a new queue. These guests already
				// joined and their saved rest protects them from a second invitation.
				S->Lure = QueueId;
				S->LureStay = float(FMath::Clamp(Guest.Value.Y, 0., 600.));
				S->LureUntil = Now() + FMath::Clamp(Guest.Value.X, 0., 600.);
				S->bLureThere = Guest.Value.Z > .5;
				if (S->bLureThere) ++A->There; else ++A->Coming;
				if (!QueueWalking.Contains(S->Id)) S->Mood = ESurferMood::Gather;
				if (!S->Tired.ContainsByPredicate([A](const auto& Rest) { return Rest.Key == A->Kind; }))
					S->Tired.Add({ A->Kind, S->LureUntil + A->Rest });
			}
		}
	}

	virtual void Lines(TArray<FMapLine>& Out) override
	{
		using namespace AirportTrick;
		for (const FBelt& B : Belts)
		{
			FMapLine& L = Out.AddDefaulted_GetRef();
			L.Color = B.Flow < 0.f ? Backward : Arrow; L.Width = 2.5f;
			for (float A = B.From; A < B.Until; A += 8.f) L.Points.Add(Round().Map().Roads[B.Road].At(A));
			L.Points.Add(Round().Map().Roads[B.Road].At(B.Until));
		}
	}

	virtual void Draw() override
	{
		using namespace AirportTrick;
		static const FName Ahead("Belt_Arrow"), Backwards("Belt_Arrow_Back"), Base("Button_Base"), Ready("Button_Ready"), Resting("Button_Rest");
		const bool bButtons = Shows(Base) && Shows(Ready) && Shows(Resting);
		// The models face +Y.
		const FQuat Sideways(FRotator(0, -90.f, 0));
		for (const FBelt& B : Belts)
		{
			// Arrows that run along with it.
			const FRoad& R = Round().Map().Roads[B.Road];
			const FName Marker = B.Flow < 0.f ? Backwards : Ahead;
			const bool bArrows = Shows(Marker);
			for (float A = B.From + B.Phase; A < B.Until; A += 8.f)
			{
				const FVector2f F = R.Forward(A) * (B.Flow < 0.f ? -1.f : 1.f), Side(-F.Y, F.X), Up = Slope(R.At(A));
				const FQuat Lies = FRotationMatrix::MakeFromZX(FVector(-Up.X, -Up.Y, 1.f), FVector(F.X, F.Y, 0)).ToQuat();
				if (bArrows) { Art().Put(Marker, FTransform(Lies * Sideways, OnGround(R.At(A), 5.f)), NAME_None, 0.f, nullptr, 1.f, .12f); continue; }
				for (const float K : { -1.f, 1.f }) Put(EToyShape::Cube, OnGround(R.At(A) + Side * K * 170.f, 9.f), FVector(60, 430, 8), B.Flow < 0.f ? Backward : Arrow, Lies * FQuat(FRotator(0, K * 35.f, 0)), .25f);
			}
			if (B.Reach <= 0.f) continue;
			const bool bReady = Now() >= B.RestUntil;
			if (bButtons)
			{
				const FVector Wide(B.Reach / 340.f, B.Reach / 340.f, 1.f);
				Art().Put(Base, FTransform(FQuat::Identity, OnGround(B.Button, 4.f), Wide));
				// Pressed down it is grey until the belt is ready again. Ready, it breathes with light.
				if (bReady) Art().Put(Ready, FTransform(FQuat::Identity, OnGround(B.Button, 24.f), Wide), NAME_None, 0.f, nullptr, 1.f, .12f + .1f * FMath::Sin((float)Now() * 4.f));
				else Art().Put(Resting, FTransform(FQuat::Identity, OnGround(B.Button, -8.f), Wide));
				continue;
			}
			Put(EToyShape::Cylinder, OnGround(B.Button, 10.f), FVector(B.Reach * 2.f, B.Reach * 2.f, 24), Rubber);
			Put(EToyShape::Cylinder, OnGround(B.Button, bReady ? 32.f : 18.f), FVector(B.Reach * 1.6f, B.Reach * 1.6f, 36), bReady ? Red : Grey, FQuat::Identity, bReady ? .5f + .3f * FMath::Sin((float)Now() * 4.f) : 0.f);
		}
		static const FLinearColor Leather[5] = { FLinearColor(.75f, .2f, .15f), Blue, FLinearColor(.2f, .6f, .35f), Arrow, FLinearColor(.45f, .25f, .5f) };
		static const FName Cases[5] = { "Suitcase_1", "Suitcase_2", "Suitcase_3", "Suitcase_4", "Suitcase_5" };
		for (FBag& B : Bags)
		{
			if (Shows(Cases[B.Tint])) Art().Put(Cases[B.Tint], FTransform(FQuat(FRotator(B.bDown ? 0.f : B.Turn, B.Turn, 0)), B.At + FVector(0, 0, 78)), NAME_None, 0.f, &B.Memo);
			else Put(EToyShape::Cube, B.At + FVector(0, 0, 60), FVector(210, 80, 140), Leather[B.Tint], FQuat(FRotator(B.bDown ? 0.f : B.Turn, B.Turn, 0)));
		}

		if (Home->bModels) Animals.Draw(Art());
		if (KingReady()) King.Draw(Art());

		if (const APlayerCameraManager* Eyes = UGameplayStatics::GetPlayerCameraManager(&Round(), 0))
		{
			const FAirportBoard::EFlight Flight = bStands ? FAirportBoard::EFlight::Landed : Showing > 0.f || Home->Clock.Stage == EMapEvent::Soon ? FAirportBoard::EFlight::Landing : FAirportBoard::EFlight::Delayed;
			// A plate that flips gets lower and a little lighter for a moment.
			Board.Draw(Round(), Eyes->GetCameraLocation(), Flight, [this](const FVector& At, const FVector& Size, float Flips) { Put(EToyShape::Cube, At, FVector(Size.X, Size.Y, Size.Z * (1.f - .35f * Flips)), FMath::Lerp(FLinearColor(.024f, .029f, .047f), FLinearColor(.09f, .10f, .14f), Flips), FQuat::Identity, 0.f, false); });
			Signs.Draw(Home, Now(), Eyes->GetCameraLocation(), Flight, Showing > 0.f && !bStands, [this](int32 Shape, const FVector& At, const FVector& Size, const FLinearColor& Color, const FQuat& Turn, float Glow) { Put(Shape == 1 ? EToyShape::Sphere : Shape == 2 ? EToyShape::Cylinder : EToyShape::Cube, At, Size, Color, Turn, Glow, false); });
		}

		if (Home->Clock.Stage == EMapEvent::Soon && !bStands) if (const FMapZone* Z = FMapTables::Zone(FName(Airport), "Runway"))
		{
			// A small dot with a light, on its way since nine years.
			const FVector2f Far = Z->At - Z->Way() * 90000.f;
			Put(EToyShape::Sphere, FVector(Far.X, Far.Y, 26000 + 1500 * FMath::Sin((float)Now() * .3f)), FVector(900), White, FQuat::Identity, 2.f + FMath::Sin((float)Now() * 6.f));
		}
		const bool bFlies = Showing > 0.f && !bStands;
		PlaceWalls(bStands);
		if (Model) Model->SetVisibility(bFlies || bStands);
		if (Waiting.IsValid()) Waiting->SetVisibility(!bFlies && !bStands);
		if (!bFlies && !bStands) return;
		const FVector P = bStands ? OnMap(Stop) : PlaneAt(Showing);
		const float Nose = bFlies ? (Showing < Approach ? 6.f : 4.f * FMath::Sin((Showing - Approach) * 5.f)) : 0.f, Yaw = FMath::RadiansToDegrees(FMath::Atan2(Heading.Y, Heading.X));
		const FQuat Q(FRotator(Nose, Yaw, 0));
		if (Model) { Model->SetWorldLocationAndRotation(P, Q); return; }
		const auto Bit = [&](EToyShape Shape, const FVector& At, const FVector& Size, const FLinearColor& Color, const FRotator& Turned = FRotator::ZeroRotator, float Glow = 0.f) { Put(Shape, P + Q.RotateVector(At), Size, Color, Q * FQuat(Turned), Glow); };
		const float Up = bStands ? 0.f : 330.f;
		Bit(EToyShape::Cylinder, FVector(0, 0, 190 + Up), FVector(960, 960, 4600), White, FRotator(90, 0, 0));
		Bit(EToyShape::Sphere, FVector(2300, 0, 190 + Up), FVector(1500, 960, 960), White);
		Bit(EToyShape::Cone, FVector(-2750, 0, 190 + Up), FVector(900, 900, 1300), White, FRotator(90, 0, 0));
		Bit(EToyShape::Cube, FVector(-2600, 0, 900 + Up), FVector(700, 50, 1300), Blue, FRotator(18, 0, 0));
		Bit(EToyShape::Cube, FVector(2450, 0, 380 + Up), FVector(420, 700, 160), Rubber);
		if (bStands) { for (const FSlab& S : Slabs()) Bit(EToyShape::Cube, S.At, S.Size, White, S.Turned); return; }
		for (const float K : { -1.f, 1.f })
		{
			Bit(EToyShape::Cube, FVector(-250, K * 1700, 120 + Up), FVector(900, 2800, 60), White, FRotator(0, K * -16.f, 0));
			Bit(EToyShape::Cylinder, FVector(150, K * 1300, -80 + Up), FVector(300, 300, 520), Blue, FRotator(90, 0, 0));
			Bit(EToyShape::Sphere, FVector(100, K * 3050, 150 + Up), FVector(90), K < 0.f ? Red : FLinearColor(.1f, .9f, .2f), FRotator::ZeroRotator, 3.f);
		}
	}

private:
	bool KingReady() const
	{
		return Shows("King") && Shows("Security_Gate") && Shows("Security_Table") && Art().Has("King", "King_Line") && Art().Has("King", "King_Bonk");
	}

	struct FBelt
	{
		FName Name;
		int32 Road = 0;
		float From = 0.f, Until = 0.f, Half = 700.f, Reach = 0.f;
		FVector2f Button = FVector2f::ZeroVector;
		/** 1 runs to the tank, -1 back. Phase only moves the arrows, in metres. */
		float Flow = 1.f, Phase = 0.f;
		double BackUntil = 0., RestUntil = 0.;
		bool bByHand = false, bPressed = false;
	};
	struct FBag { FVector At = FVector::ZeroVector, Vel = FVector::ZeroVector; float Turn = 0.f; int32 Tint = 0; bool bChest = false, bDown = false, bTest = false; FPropMemo Memo; };
	struct FSlab { FVector At, Size; FRotator Turned; };

	static int32 SquareOf(const FVector2f& P)
	{
		const int32 X = FMath::FloorToInt(P.X / 200.f) + AirportTrick::Across / 2, Y = FMath::FloorToInt(P.Y / 200.f) + AirportTrick::Down / 2;
		return X < 0 || Y < 0 || X >= AirportTrick::Across || Y >= AirportTrick::Down ? INDEX_NONE : Y * AirportTrick::Across + X;
	}

	/** How fast the ground moves here, in cm/s. */
	FVector2f Push(const FVector2f& At) const
	{
		const int32 i = SquareOf(At);
		if (i == INDEX_NONE || !Squares[i]) return FVector2f::ZeroVector;
		const FBelt& B = Belts[Squares[i] - 1];
		const FRoad& R = Round().Map().Roads[B.Road];
		return R.Forward(R.Closest(At, (B.From + B.Until) * .5f, (B.Until - B.From) * .5f + 2.f)) * (B.Flow * AirportTrick::Speed * 100.f);
	}

	void Press(FBelt& B, bool bByHand = false)
	{
		B.bByHand = bByHand;
		B.BackUntil = Now() + AirportTrick::Back;
		B.RestUntil = B.BackUntil + AirportTrick::Rest;
		Round().Noise("BumperDing", OnGround(B.Button));
		Round().Fx()->Ring(OnGround(B.Button, 40.f), 900.f, AirportTrick::Red, .5f);
	}

	/** They sit down like somebody who has waited for nine years: every third one has brought something to eat. They're up again just when the belt turns, so sitting costs nobody a step. */
	ESurferClip SeatFor(const FSurfer& S, const FBelt& B) const
	{
		if (!bRealSeats || !SmallCrowd::bHooked || !Crowd().Has(S, SmallCrowd::Sit) || !Crowd().Has(S, SmallCrowd::GetUp)) return ESurferClip::Idle;
		constexpr float SitSeconds = 36.f / 30.f, UpSeconds = 34.f / 30.f;
		// It takes the belt a quarter of a second to come to a halt, once its time is up.
		const float Left = float(B.BackUntil - Now()) + .25f;
		if (S.Clip == SmallCrowd::GetUp) return SmallCrowd::GetUp;
		const bool bSits = S.Clip == SmallCrowd::Sit || S.Clip == SmallCrowd::Chew;
		if (Left < UpSeconds) return bSits ? SmallCrowd::GetUp : ESurferClip::Idle;
		if (S.Clip == SmallCrowd::Chew || (S.Clip == SmallCrowd::Sit && S.ClipTime >= SitSeconds && S.Id % 3 == 0 && Crowd().Has(S, SmallCrowd::Chew))) return SmallCrowd::Chew;
		return bSits || Left > SitSeconds + UpSeconds ? SmallCrowd::Sit : ESurferClip::Idle;
	}

	// ---- the plane

	bool FindStop()
	{
		const FMapZone* Z = FMapTables::Zone(FName(AirportTrick::Airport), "PlaneStop");
		if (!Z) return false;
		Stop = Z->At;
		if (const FMapZone* R = FMapTables::Zone(FName(AirportTrick::Airport), "Runway")) Heading = R->Way();
		return true;
	}
	/** The runway without the plane on it, also after the ways around it are in. */
	FVector OnMap(const FVector2f& At) const { return FVector(At.X, At.Y, bOtherGrid ? StopZ : High(At)); }

	FVector PlaneAt(float T) const
	{
		using namespace AirportTrick;
		if (T < Approach)
		{
			const float K = 1.f - T / Approach;
			const FVector2f At = Start - Heading * K * 32000.f;
			return FVector(At.X, At.Y, High(Start) + K * K * 6000.f + K * 2500.f);
		}
		const float U = FMath::Clamp((T - Approach) / Rolls, 0.f, 1.f), Far = FVector2f::Distance(Start, Stop);
		// Fast at first, and at the end it just about stands still.
		const FVector2f At = Start + Heading * Far * (1.f - FMath::Square(1.f - U));
		return OnGround(At, FMath::Abs(FMath::Sin(U * Bounces * PI)) * 900.f * (1.f - U));
	}

	void Arrived(bool bQueue, bool bSound = true)
	{
		using namespace AirportTrick;
		StopZ = High(Stop);
		bStands = true; Showing = Approach + Rolls;
		// Nobody stays underneath. The car gets out on top.
#if defined(WB_MAP_TRICKS)
		if (ABuggyPawn* C = Buggy()) if (const FVector P = C->GetActorLocation(); FVector2f::Distance(FVector2f(P.X, P.Y), Stop) < 3600.f && P.Z < StopZ + Tall) C->Shift(FVector(0, 0, StopZ + Tall + 300. - P.Z));
#endif
		UseGrid(true);
		if (!bQueue || Queue <= 0.f) return;
		StopQueue(); // never two queues at one door
		if (bSound) Round().Noise2D("Arrive");
		FAttraction A;
		A.Kind = "Flight9";
		const FVector2f Door = Stop + FVector2f(-Heading.Y, Heading.X) * ((Round().Map().Tank - Stop).Dot(FVector2f(-Heading.Y, Heading.X)) < 0.f ? -3600.f : 3600.f);
		A.At = OnGround(Door);
		A.Reach = QueueFrom; A.Ring = 9.f; A.Holds = 600; A.Speed = 1.2f; A.Stay = Queue; A.Rest = 90.f; A.Walk = Queue; A.Seconds = Queue;
		A.Clip = ESurferClip::Idle;
		// The flight is full. They go back to work, and they aren't happy.
		A.Ends = [this](const TArray<FSurfer*>& All) { for (const FSurfer* S : All) Grumpy.Add(S->Id, Now() + 12.); };
		QueueId = Crowd().Attract(MoveTemp(A));
	}

	void StopQueue()
	{
		if (QueueId) Crowd().StopAttracting(QueueId);
		QueueId = 0;
	}

	/** With the plane on the runway, people walk differently. The second grid comes with the map. */
	void UseGrid(bool bPlane)
	{
		if (bPlane == bOtherGrid) return;
		if (bPrepareFlight && OtherLayout)
		{
			// A missing or corrupt alternate file must leave the current grid intact.
			if (!OtherLayout->IsLoaded()) return;
			Crowd().Grid.SwapWith(*OtherLayout);
			bOtherGrid = bPlane;
			Crowd().Grid.UseWave(Round().Wave());
			Crowd().Grid.Update();
			return;
		}
		const FRoadMap& M = Round().Map();
		const FName Other("Airport-Flight9");
		if (bPlane && !FPaths::FileExists(FGameData::Folder() / TEXT("ground-airport-flight9.bin.gz"))) { UE_LOG(LogTemp, Warning, TEXT("Airport: ground-airport-flight9.bin.gz is missing, so everybody walks through the plane")); return; }
		// The round's height map stays as it is. The plane only stops the car: no ray that looks for the ground finds it, and Lift() puts people on it.
		// Its grid holds the plane's surface, so filling the map from that would put some of them 4 m up and leave the ones beside them on the runway.
		if (Crowd().Grid.Load(bPlane ? Other : M.Name, M.Tank)) { bOtherGrid = bPlane; Crowd().Grid.UseWave(Round().Wave()); }
	}

	/** Only until the map's own shape is imported: four slopes, so it's nearly a ramp from every side. Around the plane's middle, with the nose along X. */
	static TArray<FSlab> Slabs()
	{
		using namespace AirportTrick;
		TArray<FSlab> Out;
		constexpr float Side = 2500.f, End = 1900.f;
		const float A = FMath::RadiansToDegrees(FMath::Atan2(Tall, Side)), B = FMath::RadiansToDegrees(FMath::Atan2(Tall, End));
		for (const float K : { -1.f, 1.f })
		{
			// FRotator's roll lowers the side of +Y when it's positive.
			Out.Add({ FVector(0, K * (300.f + Side * .5f), Tall * .5f - 40.f), FVector(2600, FMath::Sqrt(Side * Side + Tall * Tall), 80), FRotator(0, 0, K * A) });
			Out.Add({ FVector(K * (1300.f + End * .5f), 0, Tall * .5f - 40.f), FVector(FMath::Sqrt(End * End + Tall * Tall), 1400, 80), FRotator(-K * B, 0, 0) });
		}
		Out.Add({ FVector(0, 0, Tall - 40.f), FVector(2700, 760, 80), FRotator::ZeroRotator });
		return Out;
	}

	/** The map's own plane, once it's imported: what you see, and the same shape as something solid. It's a skin over the ground, so nobody gets under it. */
	void FindPlane()
	{
		if (bLooked) return;
		bLooked = true;
		UStaticMesh* Look = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Airport/Meshes/Flight_9_float.Flight_9_float")).TryLoad());
		if (UStaticMesh* Shape = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Maps/Airport/Meshes/Flight_9_Solid.Flight_9_Solid")).TryLoad())) Skin = Wall(Shape);
		if (!Look) return;
		// It never stops anybody itself. The one that waits outside the map goes away as long as this one is there.
		Model = Wall(Look);
		for (TActorIterator<AArtInstances> It(Home->GetWorld()); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* C : All) if (C->GetStaticMesh() == Look) Waiting = C;
		}
	}

	void PlaceWalls(bool bThere)
	{
		if (bThere || Showing > 0.f) FindPlane();
		if (Skin) { Place(Skin, FTransform(FQuat(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Heading.Y, Heading.X)), 0)), OnMap(Stop)), bThere); return; }
		if (!bThere && Solid.IsEmpty()) return;
		const TArray<FSlab> All = Slabs();
		if (Solid.IsEmpty()) for (const FSlab& S : All) Solid.Add(Wall(EToyShape::Cube, S.Size));
		const FQuat Q(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Heading.Y, Heading.X)), 0));
		const FVector P = OnMap(Stop);
		for (int32 i = 0; i < All.Num(); ++i) Place(Solid[i], FTransform(Q * FQuat(All[i].Turned), P + Q.RotateVector(All[i].At)), bThere);
	}

	void MoveBags(float Dt)
	{
		const ABuggyPawn* C = Buggy();
		const FVector P = C ? C->GetActorLocation() : FVector(0, 0, 1e6);
		for (int32 i = Bags.Num() - 1; i >= 0; --i)
		{
			FBag& B = Bags[i];
			if (!B.bDown)
			{
				B.Vel.Z -= 981. * Dt; B.At += B.Vel * Dt; B.Turn += 300.f * Dt;
				const float Floor = High(FVector2f(B.At.X, B.At.Y));
				if (B.At.Z > Floor || B.Vel.Z > 0.) continue;
				B.At.Z = Floor; B.bDown = true;
				if (B.bChest) { Chests(FVector2f(B.At.X, B.At.Y), 1, 0.f); Bags.RemoveAtSwap(i); }
				continue;
			}
			if (FVector::DistSquared(P, B.At) > FMath::Square(420.)) continue;
			// Socks.
			if (!B.bTest) FTankHats::Add("Suitcases");
			Round().Fx()->Confetti(B.At + FVector(0, 0, 80), 24);
			Round().DropXp(B.At, 4.f);
			Round().Noise("LootDrop", B.At);
			Bags.RemoveAtSwap(i);
		}
	}

	TArray<FBelt> Belts;
	/** For every square the number of its belt, from 1 on. */
	TArray<uint8> Squares;
	TArray<FBag> Bags;
	FAirportAnimals Animals;
	FAirportBoard Board;
	FRunwaySigns Signs;
	FAirportKing King;
	TArray<UStaticMeshComponent*> Solid;
	UStaticMeshComponent* Skin = nullptr;
	UStaticMeshComponent* Model = nullptr;
	TWeakObjectPtr<UInstancedStaticMeshComponent> Waiting;
	TMap<int32, double> Grumpy;
	TMap<int32, FVector> QueueGuests;
	TArray<int32> QueueWalking;
	double QueueAge = 0., QueueCheck = 0.;
	bool bQueueOpen = true;
	/** Whoever has ridden backward on a belt in this round. */
	TSet<int32> SentBack;
	FVector2f Ride = FVector2f::ZeroVector, Start = FVector2f::ZeroVector, Stop = FVector2f::ZeroVector, Heading = FVector2f(-1.f, 0.f);
	float Showing = 0.f, HitRest = 0.f, StopZ = 0.f;
	int32 Dropped = 0, QueueId = 0;
	TUniquePtr<FWalkGrid> OtherLayout;
	bool bStands = false, bOtherGrid = false, bLooked = false;
};

static FMapTrickMaker AirportMaker(TEXT("Airport"), [] { return TUniquePtr<FMapTrick>(new FAirportTrick); });

static FTunePageMaker AirportPage(TEXT("Airport"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Airport"));
	P.Action(TEXT("Take Flight 9 away again"), AMapTricks::Do<FAirportTrick>(Me, [](FAirportTrick& T) { T.TakeAway(); }));
	P.Action(TEXT("Turn all belts around now"), AMapTricks::Do<FAirportTrick>(Me, [](FAirportTrick& T) { T.TurnAll(); }));
	P.Switch(TEXT("Pigeons and moles"), "AirportAnimals", [] { return FAirportAnimals::bOn; }, [](bool b) { FAirportAnimals::bOn = b; }).Starts(1);
	P.Number(TEXT("How near they let the car come"), TEXT("m"), "AirportAnimalsShy", 1, 5, 60, 0, [] { return FAirportAnimals::Shy; }, [](double V) { FAirportAnimals::Shy = float(V); }).Starts(20);
	P.Action(TEXT("Startle all pigeons and moles now"), AMapTricks::Do<FAirportTrick>(Me, [](FAirportTrick& T) { T.Startle(); }));
	P.Switch(TEXT("King Kelvin in the security line"), "AirportKing", [] { return FAirportKing::bOn; }, [](bool b) { FAirportKing::bOn = b; }).Starts(1);
	P.Number(TEXT("How near the car has to be to hear his gate beep"), TEXT("m"), "AirportKingHear", 5, 0, 170, 0, [] { return FAirportKing::Hear; }, [](double V) { FAirportKing::Hear = V; }).Starts(30);
	P.Action(TEXT("Knock King Kelvin over now"), AMapTricks::Do<FAirportTrick>(Me, [](FAirportTrick& T) { T.KnockKing(); }));
	P.Switch(TEXT("They really sit down on a belt that runs backward"), "AirportSeats", [] { return FAirportTrick::bRealSeats; }, [](bool b) { FAirportTrick::bRealSeats = b; }).Starts(1);
	P.Switch(TEXT("Prepare Flight 9's walking routes early (uses about 6 MB more)"), "AirportPrepareFlight", [] { return FAirportTrick::bPrepareFlight; }, [Me](bool b)
	{
		FAirportTrick::bPrepareFlight = b;
		if (AMapTricks::IsOn(Me->World(), TEXT("Airport")))
			if (FMapTrick* T = AMapTricks::On(Me)) static_cast<FAirportTrick*>(T)->PrepareFlight();
	}).Starts(0).EveryCar();
	P.Switch(TEXT("Nobody builds on the runway"), "AirportKeepRunway", [] { return FAirportTrick::bKeepRunway; }, [](bool b) { FAirportTrick::bKeepRunway = b; }).Starts(1);
	P.Switch(TEXT("Departure board shows the next wave"), "AirportBoard", [] { return FAirportBoard::bOn; }, [](bool b) { FAirportBoard::bOn = b; }).Starts(1);
	P.Number(TEXT("How far away its rows still change"), TEXT("m"), "AirportBoardSeen", 10, 50, 600, 0, [] { return FAirportBoard::Seen; }, [](double V) { FAirportBoard::Seen = float(V); }).Starts(220);
	P.Switch(TEXT("Signs over the belts that warn of the runway"), "AirportRunwaySigns", [] { return FRunwaySigns::bOn; }, [](bool b) { FRunwaySigns::bOn = b; }).Starts(1);
	P.Number(TEXT("How far away you see those signs"), TEXT("m"), "AirportRunwaySignsSeen", 10, 50, 500, 0, [] { return FRunwaySigns::Seen; }, [](double V) { FRunwaySigns::Seen = float(V); }).Starts(170);
	P.Action(TEXT("Flip all rows of the board now"), AMapTricks::Do<FAirportTrick>(Me, [](FAirportTrick& T) { T.FlipBoard(); }));
	FMapTables::Lines(P, "Airport", { TEXT("BeltSpeed"), TEXT("BeltRejoin"), TEXT("BackSeconds"), TEXT("RestSeconds"), TEXT("Sit"), TEXT("CarRides"), TEXT("CarShare"), TEXT("QueueSeconds"), TEXT("QueueFrom"), TEXT("Mood"), TEXT("Suitcases"), TEXT("PlaneHurts"), TEXT("PlaneHurtsCar") });
	AMapTricks::WaveLines(P, TEXT("Airport"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Airport")); });
