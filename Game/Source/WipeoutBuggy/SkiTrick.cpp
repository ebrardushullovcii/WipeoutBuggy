// The ski valley: a long jump onto a loaded slope starts an avalanche, everybody sleds downhill, the rink is slippery, and in wave 10 the snowman loses his head. The chairlifts run all the time.
// The numbers and places come from art/map-ski.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FlyAways.h"
#include "FxField.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace SkiTrick
{
	const TCHAR* Ski = TEXT("Ski");
	static const FName FrontA("Avalanche_Front_A"), FrontB("Avalanche_Front_B"), Hops("Avalanche_Lump"), Debris("Avalanche_Catch");
	static const FName CrackPiece("Slope_Crack"), Pennant("Slope_Pennant"), GroovePiece("Head_Groove");
	const FMapValue Sled(Ski, TEXT("SledSpeed")), SledSlopes(Ski, TEXT("SledOnSlopes")), AirTime(Ski, TEXT("AirTime")), Wide(Ski, TEXT("SnowWidth")), Hurts(Ski, TEXT("SnowHurts")), Buried(Ski, TEXT("BuriedSeconds")),
		Refill(Ski, TEXT("RefillWaves")), SnowSpeed(Ski, TEXT("SnowSpeed")), Surf(Ski, TEXT("SurfTheSnow")), Slippery(Ski, TEXT("RinkSlippery")),
		HeadSize(Ski, TEXT("HeadSize")), HeadSpeed(Ski, TEXT("HeadSpeed")), HeadHolds(Ski, TEXT("HeadHolds")), HeadLaps(Ski, TEXT("HeadLaps")), HeadRams(Ski, TEXT("HeadRams")), HeadHurts(Ski, TEXT("HeadHurts")),
		LiftSpeed(Ski, TEXT("LiftSpeed"));
	const FLinearColor Snow(.93f, .97f, 1.f), Shade(.55f, .75f, .95f), Crack(.12f, .45f, .9f), Flag(.95f, .25f, .1f), Carrot(1.f, .45f, .05f), Coal(.05f, .05f, .06f);
	/** Where the snow is loaded, as a share of the way from the crack to the foot. */
	constexpr float Loaded = .68f;
	/** The head's size when it falls off, in metres. */
	constexpr float Small = 12.f;
	/** How far apart the chairs of a lift hang, in metres. */
	constexpr float ChairGap = 15.f;
}

class FSkiTrick : public FMapTrick
{
public:
	void StartNearest()
	{
		const ABuggyPawn* C = Buggy();
		FSlope* Best = nullptr;
		float Near = 1e9f;
		if (C) for (FSlope& S : Slopes) if (const float D = FVector2f::Distance((S.At + S.To) * .5f, FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y)); D < Near) { Near = D; Best = &S; }
		if (Best) Start(*Best);
	}
	void StartAll() { for (FSlope& S : Slopes) Start(S); }
	void StandAll() { LooseThings.Reset(); }
	FString LooseText() const { return FString::Printf(TEXT("%d of %d lie around"), LooseThings.Away(), LooseThings.Num()); }
	void RefillAll() { for (FSlope& S : Slopes) S.ReadyIn = 0; }
	FString Text() const
	{
		int32 N = 0;
		for (const FSlope& S : Slopes) N += IsReady(S);
		return FString::Printf(TEXT("%d of %d slopes are full"), N, Slopes.Num());
	}

	virtual void Begin() override
	{
		for (const FMapZone* Z : FMapTables::Zones(FName(SkiTrick::Ski), "Slope"))
		{
			FSlope& S = Slopes.AddDefaulted_GetRef();
			S.At = Z->At; S.To = Z->To; S.Half = Z->Width * .5f;
		}
		FindChairs();
		FindHead();
		LooseThings.Begin(Home->GetWorld(), { { TEXT("Avalanche_fence") }, { TEXT("Slope_flag"), true }, { TEXT("Piste_disc"), true }, { TEXT("Sign_") }, { TEXT("Metre_board") }, { TEXT("Hockey_goal") },
			{ TEXT("Skis_in_the_snow") }, { TEXT("Sledge") }, { TEXT("Snowballs") }, { TEXT("Surfer_in_the_snow") } });
	}

	virtual void NewRound() override
	{
		for (FSlope& S : Slopes) { S.ReadyIn = 0; S.Front = -1.f; S.Hit.Reset(); }
		Under.Reset(); Ride = FVector2f::ZeroVector; bHead = false; Stuck.Reset(); Groove.Reset(); Trail.Reset(); UnderBoss.Reset(); BossWas.Reset(); LooseThings.Reset();
	}
	virtual void NewWave(int32 Wave) override { WaveNow = Wave; }

	virtual void Step(float Dt) override
	{
		using namespace SkiTrick;
		if (LiftSpeed > 0.f) MoveChairs(LiftSpeed / ChairGap * Dt);
		ABuggyPawn* C = Buggy();
		LooseThings.Step(Dt, C, [this, C](const FVector& At, const FVector& Fast, const FString& Mesh)
		{
			const bool bSnow = Mesh.StartsWith(TEXT("Snowballs")) || Mesh.StartsWith(TEXT("Surfer")) || Mesh.StartsWith(TEXT("Skis"));
			const float Hard = FMath::Clamp(float(Fast.Size2D()) / 2500.f, .3f, 1.f);
			Round().Noise(bSnow ? "SnowballHit" : "Ram", At, .5f * Hard, bSnow ? 1.1f : 1.5f);
			Round().Fx()->Burst(At, 12, .8f * Hard, Snow, bSnow ? Shade : FLinearColor(.45f, .25f, .12f), .1f);
			C->Shake(.12f * Hard);
		});
		// A landing says how long the jump was.
		if (C && !C->OnLanded.IsBoundToObject(Home)) C->OnLanded.AddWeakLambda(Home, [this](const FBuggyLanding& L, float) { Landed(L.AirTime); });
		const FVector2f P = C ? FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y) : FVector2f(1e9f, 1e9f);
		FVector2f Want = FVector2f::ZeroVector;
		for (FSlope& S : Slopes) if (S.Front >= 0.f) Slip(S, Dt, P, Want);
		Ride += (Want - Ride) * FMath::Min(Dt * 4.f, 1.f);
		if (Want.IsZero() && Ride.Size() < 5.f) Ride = FVector2f::ZeroVector;
		Car.Carry = FVector(Ride.X, Ride.Y, 0);

		Car.Grip = 1.f;
		if (const FMapZone* Z = FMapTables::Zone(FName(Ski), "Ice"))
		{
			const FVector2f Along = Z->Way(), D = P - Z->At;
			if (const float U = D | Along; U > 0.f && U < Z->Length() && FMath::Abs(D | FVector2f(-Along.Y, Along.X)) < Z->Width * .5f) Car.Grip = FMath::Clamp(1.f - Slippery / 100.f, .05f, 1.f);
		}
		for (auto It = Under.CreateIterator(); It; ++It) if (Now() > It->Value) It.RemoveCurrent();
	}

	// ---- the crowd

	virtual float Pace(const FSurfer& S) override
	{
		using namespace SkiTrick;
		if (S.Info->bBoss || S.Info->bFlies || S.Info->bHuntsCar || Sled <= 4.f) return 1.f;
		if (SledSlopes.On() && !Slopes.ContainsByPredicate([&](const FSlope& Is) { return IsOn(Is, S.Flat(), 1.f); })) return 1.f;
		// Only where it goes down. Uphill they have to walk.
		const float Yaw = FMath::DegreesToRadians(S.Yaw), Down = -(Slope(S.Flat()) | FVector2f(FMath::Cos(Yaw), FMath::Sin(Yaw)));
		return FMath::Lerp(1.f, Sled / 4.f, FMath::Clamp((Down - .02f) / .06f, 0.f, 1.f));
	}

	virtual float Lift(const FSurfer& S, double Clock) override
	{
		if (Under.IsEmpty()) return 0.f;
		const double* Until = Under.Find(S.Id);
		// Only the legs and the board stick out, and at the end they dig themselves out.
		return Until ? -105.f * FMath::Clamp(float(*Until - Clock) * 1.5f, 0.f, 1.f) : 0.f;
	}

	virtual void Moved(FSurfer& S, float Dt) override
	{
		if (Stuck.IsEmpty() || S.Mood != ESurferMood::Held) return;
		// Round and round with the head.
		if (const FVector* On = Stuck.Find(S.Id)) { S.Pos = HeadMiddle() + Turned.RotateVector(*On) * (Size * 50.f + 20.f) - FVector(0, 0, 80); S.Yaw += 60.f * Dt; }
	}

	// ---- the snowman's head

	virtual void EventBegins() override
	{
		const FMapZone* Man = FMapTables::Zone(FName(SkiTrick::Ski), "SnowHead");
		const FMapZone* Ring = FMapTables::Zone(FName(SkiTrick::Ski), "SnowRing");
		if (!Man || !Ring) return;
		Head = Man->At; Middle = Ring->At; Radius = Ring->Width;
		HeadVel = (Middle - Head).GetSafeNormal() * (SkiTrick::HeadSpeed * 100.f);
		Size = SkiTrick::Small; Fall = 34.f; Turned = FQuat::Identity; Gone = 0.f; Rams = Most = 0; Loose = RamRest = 0.f;
		bHead = true; Groove.Reset(); Trail.Reset(); Stuck.Reset();
		Round().Noise2D("LullabyBroken");
	}

	virtual void EventStep(float Dt) override
	{
		using namespace SkiTrick;
		if (!bHead) return;
		Fall = FMath::Max(Fall - Dt * 26.f, 0.f);
		RamRest -= Dt; Loose -= Dt;
		const FVector2f Was = Head, From = Head - Middle;
		const float Far = From.Size(), Speed = HeadSpeed * 100.f;
		const FVector2f Out = From / FMath::Max(Far, 1.f), Round2(-Out.Y, Out.X);
		// Along its ring, and back onto it from wherever it is. After a shove it goes where you sent it for a while.
		const FVector2f Want = (Round2 * FMath::Clamp(1.4f - FMath::Abs(Far - Radius) / 5000.f, 0.f, 1.f) + Out * FMath::Clamp((Radius - Far) / 2500.f, -1.f, 1.f)).GetSafeNormal() * Speed;
		HeadVel += (Want - HeadVel) * FMath::Min(Dt * (Loose > 0.f ? .08f : 1.1f), 1.f);
		// Never up the hill to the tank.
		const FVector2f FromTank = Head - Round().Map().Tank;
		if (const float D = FromTank.Size(); D < 6500.f && (HeadVel | FromTank) < 0.f) HeadVel += FromTank / FMath::Max(D, 1.f) * 1600.f * Dt * (1.f + (6500.f - D) / 800.f);
		Head += HeadVel * Dt;
		Head.X = FMath::Clamp(Head.X, -31000.f, 31000.f); Head.Y = FMath::Clamp(Head.Y, -27000.f, 27000.f);
		const FVector2f Moved2 = Head - Was;
		if (Far < Radius * 1.25f) Gone += FMath::Abs(FMath::Atan2(From.X * (Head - Middle).Y - From.Y * (Head - Middle).X, From | (Head - Middle))) / (2.f * PI);
		Size = FMath::Lerp(Small, FMath::Max(HeadSize.Get(), Small), FMath::Clamp(Gone / FMath::Max(HeadLaps.Get(), .1f), 0.f, 1.f));
		const float R = Size * 50.f;
		if (!Moved2.IsNearlyZero()) Turned = FQuat(FVector(-Moved2.Y, Moved2.X, 0).GetSafeNormal(), Moved2.Size() / R) * Turned;
		Turned.Normalize();
		if (Groove.IsEmpty() || FVector2f::Distance(Groove.Last(), Head) > 700.f)
		{
			if (Groove.Num() >= 320) { Groove.RemoveAt(0); Trail.RemoveAt(0); }
			Groove.Add(Head);
			FTransform Track = Lies(Head, FMath::RadiansToDegrees(FMath::Atan2(HeadVel.Y, HeadVel.X)), 4.f);
			Track.SetScale3D(FVector(1, Size / Small * .9f, 1));
			Trail.Add(Track);
		}
		if (Fall > 0.f) return;

		for (FSurfer* S : Crowd().Gather(Head, R * .8f + 120.f))
		{
			if (!IsLight(*S)) continue;
			if (Stuck.Num() < HeadHolds && Crowd().Hold(*S, 300.f, ESurferClip::Cheer, true))
			{
				// On the side that touches the ground right now, a little to the left or right.
				const FVector Dir = Turned.UnrotateVector(FVector(HeadVel.X, HeadVel.Y, 0).GetSafeNormal() * .8 + FVector(Dice.FRandRange(-.7f, .7f), Dice.FRandRange(-.7f, .7f), -.4)).GetSafeNormal();
				Stuck.Add(S->Id, Dir);
				Most = FMath::Max(Most, Stuck.Num());
				Round().Noise("SnowballHit", S->Pos, .6f);
			}
			else if (S->Mood != ESurferMood::Held) Crowd().KnockDown(*S, FVector(HeadVel.X * .9f, HeadVel.Y * .9f, 700.));
		}

		if (ABuggyPawn* C = Buggy(); C && RamRest <= 0.f)
		{
			const FVector P = C->GetActorLocation(), V = C->GetState().Velocity;
			const FVector2f To = Head - FVector2f(P.X, P.Y), Fast(V.X, V.Y);
			if (To.Size() < R + 330.f && P.Z < High(Head) + R * 2.f && ((Fast - HeadVel) | To.GetSafeNormal()) > 500.f)
			{
				RamRest = .8f; Loose = 5.f; ++Rams;
				HeadVel = HeadVel * .45f + To.GetSafeNormal() * Fast.Size() * .8f;
				C->Shake(.5f);
				Round().Noise("SnowballHit", P, 1.3f, .7f);
				Round().Fx()->Burst(HeadMiddle() - FVector(To.X, To.Y, 0).GetSafeNormal() * R, 34, 1.4f, Snow, Shade, .1f);
			}
		}
		if (Gone >= HeadLaps || Rams >= HeadRams) { Burst(); Home->Clock.StopNow(); }
	}

	virtual void EventEnds() override { if (bHead) Burst(); }

	virtual void Lines(TArray<FMapLine>& Out) override
	{
		// The slopes that are ready to slide.
		for (const FSlope& S : Slopes)
		{
			if (!IsReady(S)) continue;
			FMapLine& L = Out.AddDefaulted_GetRef();
			L.Color = SkiTrick::Snow; L.Width = 7.f; L.Points = { S.At, FMath::Lerp(S.At, S.To, SkiTrick::Loaded) };
		}
		if (bHead) { FMapLine& L = Out.AddDefaulted_GetRef(); L.Color = SkiTrick::Carrot; L.Width = 10.f; L.Points = { Head - HeadVel * .5f, Head + HeadVel * .5f }; }
	}

	/** The shark rider swims under snow here. */
	virtual bool Instead(FName Piece, const FTransform& At, FName Clip, float Time, int32 Id) override
	{
		static const TMap<FName, FName> Snowy = { { "SharkFin", "Snow_Fin" }, { "SandBulge", "Snow_Bulge" }, { "SandWake", "Snow_Wake" } };
		const FName* Mine = Snowy.Find(Piece);
		if (!Mine || !Shows(*Mine) || UnderBoss.Num() >= 12) return false;
		UnderBoss.Add({ *Mine, At, Clip, Time, Id });
		return true;
	}

	virtual void Draw() override
	{
		using namespace SkiTrick;
		const float T = (float)Now();
		for (const FUnderBoss& U : UnderBoss) Art().Put(U.Piece, U.At, U.Clip, U.Time, &BossWas.FindOrAdd({ U.Id, U.Piece }));
		UnderBoss.Reset();
		// Keep the whole warning and wall visible while a partial import is still missing pieces.
		const bool bModels = Shows(FrontA) && Shows(FrontB) && Shows(Hops) && Shows(Debris) && Shows(CrackPiece) && Shows(Pennant);
		if (bModels) DrawModels(T);
		else for (const FSlope& S : Slopes)
		{
			const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
			const float Half = S.Half * Wide / 100.f, Yaw = FMath::RadiansToDegrees(FMath::Atan2(Downhill.Y, Downhill.X));
			if (IsReady(S))
			{
				// The blue crack at the top, with little flags.
				for (float V = -Half; V <= Half; V += 380.f) Put(EToyShape::Cube, OnGround(S.At + Side * V + Downhill * 60.f * FMath::Sin(V * .01f), 6.f), FVector(70, 420, 14), Crack, FQuat(FRotator(0, Yaw + 14.f * FMath::Sin(V * .017f), 0)), .3f);
				for (const float V : { -1.f, -.33f, .33f, 1.f })
				{
					Put(EToyShape::Cylinder, OnGround(S.At + Side * V * Half, 150.f), FVector(12, 12, 300), Coal);
					Put(EToyShape::Cone, OnGround(S.At + Side * V * Half, 260.f), FVector(70, 14, 110), Flag, FQuat(FRotator(90.f, Yaw + 20.f * FMath::Sin(T * 3.f + V), 0)), .3f);
				}
			}
			if (S.Front < 0.f) continue;
			// Three rows of tumbling snow, the first one the highest. It gets lower on the last metres.
			const float Long = FVector2f::Distance(S.At, S.To), Low = FMath::Clamp((Long - S.Front) / 1200.f, .15f, 1.f) * FMath::Clamp(S.Front / 800.f, .2f, 1.f);
			const int32 N = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 380.f), 3, 60);
			for (int32 Row = 0; Row < 3; ++Row) for (int32 i = 0; i < N; ++i)
			{
				const float V = FMath::Lerp(-Half, Half, (i + .5f) / N), Wild = FMath::Sin(T * 7.f + i * 2.3f + Row * 1.7f), U = S.Front - Row * 420.f + Wild * 70.f - FMath::Abs(V) * .12f;
				if (U < 0.f) continue;
				const float Big = (560.f - Row * 120.f + Wild * 80.f) * Low;
				Put(EToyShape::Sphere, OnGround(S.At + Downhill * U + Side * V, Big * .25f), FVector(Big * 1.1f, Big * 1.2f, Big), Row == 1 ? Shade : Snow, FQuat(FRotator(T * -300.f + i * 40.f, Yaw, 0)));
			}
		}
		if (Shows(GroovePiece)) for (const FTransform& G : Trail) Art().Put(GroovePiece, G);
		else for (const FVector2f& G : Groove) Put(EToyShape::Cylinder, OnGround(G, 3.f), FVector(820, 820, 6), Shade);

		const FMapZone* Man = FMapTables::Zone(FName(Ski), "SnowHead");
		const bool bSoon = Home->Clock.Stage == EMapEvent::Soon && !bHead;
		const float Big = (bHead ? Size : Small) * 100.f;
		Place(Ball, FTransform(Turned, HeadMiddle()), bHead && Fall <= 0.f);
		if (Ball && bHead) Ball->SetWorldScale3D(FVector(Big / 100.f));
		if (bHead && !Ball) Ball = Wall(EToyShape::Sphere, FVector(Big));
		if (IsValid(OwnHead)) { DrawOwnHead(bSoon, T); return; }
		if (!bHead && !(bSoon && Man)) return;
		// Crooked already, one wave before.
		const FQuat Q = bHead ? Turned : FQuat(FRotator(0, 90, 9.f + 6.f * FMath::Sin(T * 1.7f)));
		const FVector M = bHead ? HeadMiddle() : OnGround(Man->At, 4000.f);
		Put(EToyShape::Sphere, M, FVector(Big), Snow);
		const auto Bit = [&](EToyShape Shape, const FVector& Where, const FVector& Long, const FLinearColor& Color, const FRotator& Turn = FRotator::ZeroRotator) { Put(Shape, M + Q.RotateVector(Where * Big), Long * Big, Color, Q * FQuat(Turn)); };
		Bit(EToyShape::Cone, FVector(.62, 0, 0), FVector(.13, .13, .36), Carrot, FRotator(-90, 0, 0));
		for (const float Y : { -.17f, .17f }) Bit(EToyShape::Sphere, FVector(.42, Y, .2), FVector(.11), Coal);
		for (int32 i = -2; i <= 2; ++i) Bit(EToyShape::Sphere, FVector(.42 - .015 * i * i, i * .09, -.2 + .02 * i * i), FVector(.06), Coal);
	}

private:
	struct FSlope
	{
		FVector2f At = FVector2f::ZeroVector, To = FVector2f::ZeroVector;
		float Half = 0.f;
		/** The first wave in which it's full again. */
		int32 ReadyIn = 0;
		/** How far down the snow is, in cm, or below zero while it lies still. Whoever it has reached. */
		float Front = -1.f;
		TSet<int32> Hit;
		/** Where its crack and its pennants stand, worked out once for each width. */
		TArray<FTransform> Cracks, Pennants;
		float MarkedFor = -1.f;
		/** Where the pieces of its snow were in the last picture. */
		FPropMemo FrontWas[30], LumpWas[44];
	};

	/** Flat on the snow, looking along Yaw. */
	FTransform Lies(const FVector2f& At, float Yaw, float Up) const
	{
		const FVector2f S = Slope(At);
		return FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector(-S.X, -S.Y, 1.).GetSafeNormal()) * FQuat(FRotator(0, Yaw, 0)), OnGround(At, Up));
	}

	/** The same as the plain shapes in Draw(), with the models of art/map-ski/events. Downhill is their +X. */
	void DrawModels(float T)
	{
		using namespace SkiTrick;
		const ABuggyPawn* C = Buggy();
		const FVector2f CarAt = C ? FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y) : FVector2f(1e9f, 1e9f);
		for (FSlope& S : Slopes)
		{
			const bool bFull = IsReady(S);
			if (!bFull && S.Front < 0.f) continue;
			const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
			const float Half = S.Half * Wide / 100.f, Yaw = FMath::RadiansToDegrees(FMath::Atan2(Downhill.Y, Downhill.X));
			if (bFull)
			{
				if (S.MarkedFor != Half)
				{
					S.MarkedFor = Half; S.Cracks.Reset(); S.Pennants.Reset();
					for (float V = -Half + 190.f; V < Half; V += 380.f) S.Cracks.Add(Lies(S.At + Side * V, Yaw, 4.f));
					for (const float V : { -1.f, -.33f, .33f, 1.f }) S.Pennants.Add(FTransform(FRotator(0, Yaw, 0), OnGround(S.At + Side * V * Half)));
				}
				for (const FTransform& Is : S.Cracks) Art().Put(CrackPiece, Is);
				// They tremble while somebody is near enough to see it, and stand still for everybody else.
				const bool bNear = FVector2f::DistSquared(CarAt, S.At) < FMath::Square(9000.f);
				for (int32 i = 0; i < S.Pennants.Num(); ++i)
				{
					FTransform Is = S.Pennants[i];
					if (bNear) Is.SetRotation(FQuat(FRotator(2.f * FMath::Sin(T * 23.f + i), Yaw + 9.f * FMath::Sin(T * 3.f + i * 1.9f), 2.f * FMath::Sin(T * 19.f + i * 2.f))));
					Art().Put(Pennant, Is);
				}
			}
			if (S.Front < 0.f) continue;
			const float Long = FVector2f::Distance(S.At, S.To), Low = FMath::Clamp((Long - S.Front) / 1200.f, .15f, 1.f) * FMath::Clamp(S.Front / 800.f, .2f, 1.f);
			// The wall: pieces side by side, each one heaving in its own time.
			const int32 N = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 780.f), 3, 30);
			for (int32 i = 0; i < N; ++i)
			{
				const float V = FMath::Lerp(-Half, Half, (i + .5f) / N), Wild = FMath::Sin(T * 6.f + i * 2.3f), U = S.Front - 100.f + Wild * 45.f - FMath::Abs(V) * .12f;
				if (U < 0.f) continue;
				const FVector2f At = S.At + Downhill * U + Side * V;
				// It ducks under a car that surfs on it, or nobody would see the car.
				const float Room = FMath::Clamp((FVector2f::Distance(CarAt, At - Downhill * 250.f) - 650.f) / 500.f, .3f, 1.f);
				FTransform Is = Lies(At, Yaw, -10.f);
				Is.SetRotation(Is.GetRotation() * FQuat(FRotator(4.f * FMath::Sin(T * 5.f + i * 1.7f), 0, 0)));
				Is.SetScale3D(FVector(FMath::Max(Low, .45f), FMath::Max(Half * 2.f / N / 780.f, .8f), Low * Room * (1.f + .08f * Wild)));
				Art().Put(i & 1 ? FrontB : FrontA, Is, NAME_None, 0.f, &S.FrontWas[i]);
			}
			// Lumps that hop along in front of it, and every sixth with something it took along.
			const int32 Lumps = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 420.f), 4, 44);
			for (int32 i = 0; i < Lumps; ++i)
			{
				const float Luck = FMath::Frac(i * .618f), V = FMath::Lerp(-Half, Half, (i + .5f) / Lumps), Hop = FMath::Abs(FMath::Sin(T * (3.2f + Luck) + i * 2.1f)), U = S.Front + 260.f + 420.f * Luck - FMath::Abs(V) * .12f;
				if (U > Long + 200.f) continue;
				const bool bCatch = i % 6 == 2;
				const float Big = (bCatch ? 1.25f : .55f + .8f * Luck) * Low;
				Art().Put(bCatch ? Debris : Hops, FTransform(FQuat(FRotator(0, Yaw, 0)) * FQuat(FRotator(-FMath::Fmod(T * (260.f + 90.f * Luck) + i * 40.f, 360.f), 0, 0)) * FQuat(FRotator(0, i * 71.f, 0)),
					OnGround(S.At + Downhill * U + Side * V, 75.f * Big + 260.f * Hop * Low), FVector(Big)), NAME_None, 0.f, &S.LumpWas[i]);
			}
		}
	}

	/** The level's own snowman has a head with a face, one piece whose middle is its origin. The plain valley's stands on the ground and stays where it is. */
	void FindHead()
	{
		for (TActorIterator<AArtInstances> It(Home->GetWorld()); It && !OwnHead; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* M : All)
			{
				const UStaticMesh* Is = M->GetStaticMesh();
				if (!Is || Is->GetName() != TEXT("Snowman_head_float") || M->GetInstanceCount() != 1 || Is->GetBounds().Origin.Size() > 300.) continue;
				OwnHead = M;
				M->GetInstanceTransform(0, HeadRest, true);
				M->SetMobility(EComponentMobility::Movable);
				break;
			}
		}
	}

	/** The same head sits on his shoulders, wobbles, rolls through the valley, and is gone after that. */
	void DrawOwnHead(bool bSoon, float T)
	{
		FTransform Is = HeadRest;
		if (bHead) Is = FTransform(Turned * HeadRest.GetRotation(), HeadMiddle(), FVector(Size / SkiTrick::Small));
		else if (bSoon) Is.SetRotation(HeadRest.GetRotation() * FQuat(FRotator(4.f * FMath::Sin(T * 2.3f), 0, 9.f + 6.f * FMath::Sin(T * 1.7f))));
		else if (Home->Clock.bHappened) Is.SetScale3D(FVector(.001));
		if (Is.Equals(HeadIs, 1e-4)) return;
		HeadIs = Is;
		static TArray<FTransform> One;
		One.SetNum(1); One[0] = Is;
		OwnHead->BatchUpdateInstancesTransforms(0, One, true, FInstancePool::bRebuild, true);
	}

	/** The chairs hang in two rows on each lift and face the way they go. Down one row and back up the other makes a ring, and every chair goes on to where the next one hung. */
	void FindChairs()
	{
		for (TActorIterator<AArtInstances> It(Home->GetWorld()); It && !Chairs; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* M : All) if (M->GetStaticMesh() && M->GetStaticMesh()->GetName() == TEXT("Chair_float")) { Chairs = M; break; }
		}
		if (!Chairs) return;
		TArray<TArray<int32>> Rows;
		ChairSpots.SetNum(Chairs->GetInstanceCount());
		for (int32 i = 0; i < ChairSpots.Num(); ++i)
		{
			Chairs->GetInstanceTransform(i, ChairSpots[i], true);
			TArray<int32>* Row = Rows.FindByPredicate([&](const TArray<int32>& R) { return (ChairSpots[R[0]].GetRotation().GetForwardVector() | ChairSpots[i].GetRotation().GetForwardVector()) > .99; });
			(Row ? *Row : Rows.AddDefaulted_GetRef()).Add(i);
		}
		NextChair.Init(INDEX_NONE, ChairSpots.Num());
		for (TArray<int32>& R : Rows)
		{
			const FVector Ahead = ChairSpots[R[0]].GetRotation().GetForwardVector();
			R.Sort([&](int32 A, int32 B) { return (ChairSpots[A].GetLocation() | Ahead) < (ChairSpots[B].GetLocation() | Ahead); });
			for (int32 i = 1; i < R.Num(); ++i) NextChair[R[i - 1]] = R[i];
		}
		for (const TArray<int32>& R : Rows)
		{
			// On to the row that comes back. Without one they start again at the front.
			const FVector Ahead = ChairSpots[R[0]].GetRotation().GetForwardVector();
			const TArray<int32>* Back = Rows.FindByPredicate([&](const TArray<int32>& B) { return (ChairSpots[B[0]].GetRotation().GetForwardVector() | Ahead) < -.99; });
			NextChair[R.Last()] = Back ? (*Back)[0] : R[0];
		}
		Chairs->SetMobility(EComponentMobility::Movable);
		// Shadows of moving things cost the most on the graphics card, and nobody misses these.
		Chairs->SetCastShadow(false);
	}

	/** By this share of the way to the next chair. */
	void MoveChairs(float By)
	{
		if (!IsValid(Chairs)) return;
		ChairShare += By;
		// Whoever has arrived counts as the next chair from here on, so nothing jumps.
		for (; ChairShare >= 1.f; ChairShare -= 1.f) for (int32& At : ChairAt()) At = NextChair[At];
		TArray<FTransform> Hang;
		Hang.Reserve(ChairSpots.Num());
		for (const int32 At : ChairAt())
		{
			const FTransform &A = ChairSpots[At], &B = ChairSpots[NextChair[At]];
			// Always turns the same way round at the ends.
			const float Yaw = FRotator::ClampAxis(B.Rotator().Yaw - A.Rotator().Yaw + 1.) - 1.;
			Hang.Emplace(FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw * ChairShare)) * A.GetRotation(), FMath::Lerp(A.GetLocation(), B.GetLocation(), ChairShare), A.GetScale3D());
		}
		Chairs->BatchUpdateInstancesTransforms(0, Hang, true, FInstancePool::bRebuild, true);
	}

	/** Which chair's place each one left last. */
	TArray<int32>& ChairAt()
	{
		if (ChairNow.IsEmpty()) for (int32 i = 0; i < ChairSpots.Num(); ++i) ChairNow.Add(i);
		return ChairNow;
	}

	bool IsReady(const FSlope& S) const { return S.Front < 0.f && WaveNow >= S.ReadyIn; }
	/** Somewhere on this slope, up to this share of the way down. */
	bool IsOn(const FSlope& S, const FVector2f& P, float Share) const
	{
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), D = P - S.At;
		const float U = D | Downhill;
		return U > -200.f && U < FVector2f::Distance(S.At, S.To) * Share && FMath::Abs(D | FVector2f(-Downhill.Y, Downhill.X)) < S.Half;
	}

	void Landed(float Air)
	{
		const ABuggyPawn* C = Buggy();
		if (!C || Round().IsOver() || Air < SkiTrick::AirTime) return;
		for (FSlope& S : Slopes) if (IsReady(S) && IsOn(S, FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y), SkiTrick::Loaded)) Start(S);
	}

	void Start(FSlope& S)
	{
		if (S.Front >= 0.f) return;
		S.Front = 0.f; S.Hit.Reset();
		S.ReadyIn = WaveNow + FMath::RoundToInt(SkiTrick::Refill.Get());
		Round().Noise("BigBang", OnGround(S.At), 1.2f, .55f);
		if (ABuggyPawn* C = Buggy()) C->Shake(.45f);
	}

	/** One step of an avalanche. It rolls from the crack to the foot, where the fence stands. */
	void Slip(FSlope& S, float Dt, const FVector2f& CarAt, FVector2f& Takes)
	{
		using namespace SkiTrick;
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
		const float Long = FVector2f::Distance(S.At, S.To), Half = S.Half * Wide / 100.f, Was = S.Front;
		S.Front += SnowSpeed * 100.f * Dt;
		const float To = FMath::Min(S.Front, Long);
		// Everybody between where it was and where it is now.
		for (FSurfer* X : Crowd().Gather(S.At + Downhill * (Was + To) * .5f, FMath::Sqrt(FMath::Square(Half) + FMath::Square((To - Was) * .5f + 500.f))))
		{
			const FVector2f D = X->Flat() - S.At;
			const float U = D | Downhill;
			if (U < Was - 500.f || U > To + 100.f || FMath::Abs(D | Side) > Half || S.Hit.Contains(X->Id)) continue;
			S.Hit.Add(X->Id);
			if (X->Info->bBoss) { Crowd().Push(*X, 3.f, FVector2f::ZeroVector, INDEX_NONE, true); continue; }
			if (Crowd().InAir(*X) || X->Mood == ESurferMood::Held) continue;
			Crowd().Hurt(*X, X->MaxHealth * Hurts / 100.f, { INDEX_NONE, "Avalanche" });
			if (X->bDead) continue;
			Crowd().Stop(*X, Buried, false, INDEX_NONE, true);
			X->StopClip = ESurferClip::Idle;
			Under.Add(X->Id, Now() + Buried);
		}
		// You can surf on it: it takes the car along.
		const FVector2f D = CarAt - S.At;
		if (const float U = D | Downhill; Surf.On() && U > S.Front - 1500.f && U < S.Front + 400.f && U < Long && FMath::Abs(D | Side) < Half) Takes = Downhill * (SnowSpeed * 80.f);
		if (FMath::FRand() < Dt * 30.f) Round().Fx()->Puff(OnGround(S.At + Downhill * To + Side * Dice.FRandRange(-Half, Half), 300.f), 420.f, Snow, 1.1f, .5f, .05f, FVector(Downhill.X, Downhill.Y, .5) * 700.);
		if (S.Front < Long) return;
		S.Front = -1.f; S.Hit.Reset();
		for (int32 i = 0; i < 12; ++i) Round().Fx()->Puff(OnGround(S.To + Side * FMath::Lerp(-Half, Half, i / 11.f), 200.f), 520.f, Snow, 1.6f, .6f, .05f, FVector(Downhill.X, Downhill.Y, .8) * 350.);
	}

	FVector HeadMiddle() const { return OnGround(Head, Size * 50.f + Fall * 100.f); }

	void Burst()
	{
		using namespace SkiTrick;
		bHead = false;
		const FVector M = HeadMiddle();
		Round().Noise("BigBang", M, 1.5f, .8f);
		Round().Fx()->Burst(M, 120, 3.f, Snow, Shade, .1f);
		for (FSurfer& S : Crowd().Surfers)
		{
			const FVector* On = Stuck.Find(S.Id);
			if (!On || S.bDead || S.Mood != ESurferMood::Held) continue;
			FVector Out = Turned.RotateVector(*On) * 1300.;
			Out.Z = 900. + FMath::Abs(Out.Z) * .4;
			S.Pos.Z = FMath::Max(S.Pos.Z, (double)High(S.Flat()) + 100.);
			Crowd().LetGo(S, Out);
			Crowd().Hurt(S, S.MaxHealth * HeadHurts / 100.f, { INDEX_NONE, "Snowman" });
		}
		Stuck.Reset();
		const int32 Won = Home->Plan ? FMath::Min(Most / 15, Home->Plan->Chests) : 0;
		if (Won > 0) Chests(Head, Won, 1400.f);
	}

	TArray<FSlope> Slopes;
	/** Who is buried until when, and who sticks where to the head. */
	TMap<int32, double> Under;
	TMap<int32, FVector> Stuck;
	/** What the shark rider shows of herself and the snow, until the next picture. */
	struct FUnderBoss { FName Piece; FTransform At; FName Clip; float Time; int32 Id; };
	TArray<FUnderBoss> UnderBoss;
	TMap<TPair<int32, FName>, FPropMemo> BossWas;
	TArray<FVector2f> Groove;
	/** The same places, as they lie on the snow. */
	TArray<FTransform> Trail;
	int32 WaveNow = 1, Rams = 0, Most = 0;
	FVector2f Ride = FVector2f::ZeroVector, Head = FVector2f::ZeroVector, HeadVel = FVector2f::ZeroVector, Middle = FVector2f::ZeroVector;
	FQuat Turned = FQuat::Identity;
	float Radius = 13600.f, Size = SkiTrick::Small, Fall = 0.f, Gone = 0.f, Loose = 0.f, RamRest = 0.f;
	bool bHead = false;
	UStaticMeshComponent* Ball = nullptr;

	/** The snowman's own head, part of the level, and where it sits. */
	UInstancedStaticMeshComponent* OwnHead = nullptr;
	FTransform HeadRest, HeadIs;

	/** Fences, flags and signs that fly away when the car hits them. */
	FFlyAways LooseThings;

	/** The lifts' chairs, part of the level. Where each one hangs in it, which place comes after that, and how far they are on the way there. */
	UInstancedStaticMeshComponent* Chairs = nullptr;
	TArray<FTransform> ChairSpots;
	TArray<int32> NextChair, ChairNow;
	float ChairShare = 0.f;
};

static FMapTrickMaker SkiMaker(TEXT("Ski"), [] { return TUniquePtr<FMapTrick>(new FSkiTrick); });

static FTunePageMaker SkiPage(TEXT("Ski"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Ski"));
	P.Action(TEXT("Start the nearest avalanche"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StartNearest(); }));
	P.Action(TEXT("Start all six avalanches"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StartAll(); }));
	P.Action(TEXT("Fill all slopes with snow now"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.RefillAll(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->Text() : FString(TEXT("-")); });
	FMapTables::Lines(P, "Ski", { TEXT("SnowWidth"), TEXT("SnowHurts"), TEXT("BuriedSeconds"), TEXT("RefillWaves"), TEXT("AirTime"), TEXT("SnowSpeed"), TEXT("SurfTheSnow"), TEXT("SledSpeed"), TEXT("SledOnSlopes"), TEXT("RinkSlippery"),
		TEXT("HeadSize"), TEXT("HeadSpeed"), TEXT("HeadHolds"), TEXT("HeadLaps"), TEXT("HeadRams"), TEXT("HeadHurts"), TEXT("LiftSpeed") });
	FFlyAways::Lines(P);
	P.Action(TEXT("Stand them all up again"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StandAll(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->LooseText() : FString(TEXT("-")); });
	AMapTricks::WaveLines(P, TEXT("Ski"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Ski")); });
