// Norbert, the narwhal with the signs. Whoever reads one takes a detour past your other towers. Later a bus comes too. Follows docs/new-towers.md.
#include "NorbertAct.h"
#include "BuggyPawn.h"
#include "Components/TextRenderComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

class FNorbertAct;

namespace
{
	const FLinearColor Green(0.f, 0.17f, 0.075f), White(0.92f, 0.9f, 0.84f), Skin(0.24f, 0.34f, 0.42f), Spots(0.11f, 0.17f, 0.23f), Cream(0.85f, 0.74f, 0.52f), Navy(0.02f, 0.06f, 0.18f), Orange(1.f, 0.3f, 0.02f), Concrete(0.36f, 0.35f, 0.33f), Ivory(0.86f, 0.8f, 0.66f), Red(0.6f, 0.03f, 0.02f), Glass(0.35f, 0.6f, 0.65f), Dark(0.02f, 0.02f, 0.025f), Blue(0.02f, 0.16f, 0.6f), Yellow(1.f, 0.62f, 0.02f);

	const FToy Ground("Sign_Ground", { { TEXT("Cylinder"), White, FVector(0, 0, 90), FVector(14, 14, 180) }, { TEXT("Cube"), White, FVector(0, 0, 180), FVector(20, 160, 62) }, { TEXT("Cube"), Green, FVector(0, 0, 180), FVector(26, 146, 48) }, { TEXT("Cone"), Green, FVector(0, 108, 180), FVector(26, 90, 80), FRotator(0, 0, 90) } });
	const FToy Umbrella("Guide_Umbrella", { { TEXT("Cylinder"), Dark, FVector(0, 0, -50), FVector(7, 7, 130) }, { TEXT("Cone"), Orange, FVector(0, 0, 20), FVector(150, 150, 50) } });
	const FToy Bus("Bus", { { TEXT("Cube"), Red, FVector(0, 0, 230), FVector(300, 900, 320) }, { TEXT("Cube"), Glass, FVector(0, 0, 300), FVector(308, 820, 110), FRotator::ZeroRotator, 0.3f }, { TEXT("Cube"), Cream, FVector(0, 0, 395), FVector(290, 880, 20) }, { TEXT("Cube"), Yellow, FVector(0, 452, 380), FVector(180, 10, 50), FRotator::ZeroRotator, 1.f },
		{ TEXT("Cylinder"), Dark, FVector(-140, 290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(140, 290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(-140, -290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(140, -290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) } });
	const FToy Double("Bus_Double", { { TEXT("Cube"), Red, FVector(0, 0, 230), FVector(300, 900, 320) }, { TEXT("Cube"), Glass, FVector(0, 0, 290), FVector(308, 820, 110), FRotator::ZeroRotator, 0.3f }, { TEXT("Cube"), Red, FVector(0, 0, 480), FVector(300, 900, 180) }, { TEXT("Cube"), Glass, FVector(0, 0, 560), FVector(308, 820, 90), FRotator::ZeroRotator, 0.3f }, { TEXT("Cube"), Yellow, FVector(0, 452, 420), FVector(180, 10, 50), FRotator::ZeroRotator, 1.f },
		{ TEXT("Cylinder"), Dark, FVector(-140, 290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(140, 290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(-140, -290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Dark, FVector(140, -290, 55), FVector(110, 110, 60), FRotator(90, 0, 0) } });

	/** Nobody asks for directions this close to the tank, and this far around the middle of a crowd they read the same sign. In cm. */
	constexpr float NoTalk = 2800.f, Listens = 1200.f;
	/** A detour shorter than this isn't worth a sign, and a step higher than this ends it. */
	constexpr float Shortest = 800.f, Climbs = 140.f;
	/** So many ways he thinks about. */
	constexpr int32 Ways = 12;
	/** Behind each other in a guided tour. */
	constexpr float Apart = 150.f;
	/** The car has to be this fast for him to take it as a hint, and he listens once in so many seconds. */
	constexpr float HintSpeed = 500.f, HintEvery = 5.f;
	/** The bus in cm a second, half its length, and how long it stops somebody. */
	constexpr float BusSpeed = 2600.f, BusHalf = 450.f, BusStops = 0.8f;
	constexpr int32 KnotCrowd = 6, BusCrowd = 2, RushCrowd = 8;

	/** People who read the same sign. */
	struct FGroup { FVector At = FVector::ZeroVector; FVector2f Dir = FVector2f(1, 0); float Length = 0.f, Pace = 400.f; double Starts = 0, Laps = 0, Walks = 0, Ends = 0; };
	/** One of them. */
	struct FTrip { FNorbertAct* By = nullptr; TSharedPtr<FGroup> With; FVector2f Middle = FVector2f::ZeroVector; float Left = 0.f, Phase = 0.f; int32 Place = 0; double Until = 0; bool bSlipped = false; };

	/** Everybody on a detour in this round, and how often each one has believed a Norbert. */
	struct FTrips
	{
		TWeakObjectPtr<const ARoundGame> Of;
		int32 Serial = -1;
		TMap<int32, FTrip> On;
		TMap<int32, int32> Times;
	};
	FTrips Known;
	FTrips& TripsOf(const ARoundGame& R)
	{
		if (Known.Serial != R.Serial || Known.Of.Get() != &R) { Known = FTrips(); Known.Serial = R.Serial; Known.Of = &R; }
		return Known;
	}

	struct FBus { FVector2f From, Dir; float Length = 0.f, Done = 0.f, Wide = 250.f, Damage = 0.f, Z = 0.f, Wait = 0.f; bool bBig = false; TSet<int32> Hit; FPropMemo Memo; };
}

class FNorbertAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void End() override
	{
		Forget();
		if (Stop) C->StopAttracting(Stop);
		Stop = 0;
		FShoreAct::End();
	}

	virtual void TiersChanged() override
	{
		if (IsPlain()) Dress();
		Girth = 460.f;
		Loop("Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		Play(bOut ? "KnockedOut" : "Revive");
		R.Noise(bOut ? "NorbertOut" : "NorbertVoice", T.GetActorLocation());
		if (!bOut) return;
		Forget();
		if (Stop) C->StopAttracting(Stop);
		Stop = 0;
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const FVector& Speed = Car.GetState().Velocity;
		if (FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) > Cm("ArrowReach") || Speed.Size2D() < HintSpeed || !T.Every("hint", HintEvery)) return;
		Hint(FVector2f(float(Speed.X), float(Speed.Y)).GetSafeNormal());
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		if (Wants("Look") && R.Car()) { const FVector F = R.Car()->GetActorForwardVector(); Hint(FVector2f(float(F.X), float(F.Y)).GetSafeNormal()); NextPoint = 0; }
		for (int32 i = Groups.Num() - 1; i >= 0; --i) if (Now() > Groups[i]->Ends) Groups.RemoveAt(i);

		// ---- this way, please
		if (Now() >= NextPoint) NextPoint = Now() + (Point() ? Wait(T.Stat("PointEvery")) : 0.5f);

		// ---- old signs fall off
		FVector To;
		if (T.Cooldown <= 0.f && Cluster(Here(), Reach(), Cm("SplashRadius"), 6, To))
		{
			Rest();
			FThrown P;
			P.Piece = "Sign_Ground"; P.From = T.GetActorLocation() + FVector(0, 0, 1350); P.To = To;
			P.Flight = 0.8f; P.Arch = 450.f; P.Spin = 520.f;
			P.Land = [this](const FVector& Hit)
			{
				for (FSurfer* S : C->Gather(FVector2f(Hit.X, Hit.Y), Cm("SplashRadius"))) if (OnFoot(*S)) C->Hurt(*S, Hits("Damage"), Me());
				R.Fx()->Burst(Hit + FVector(0, 0, 30), 6, 0.8f, Green, White);
				if (T.Every("clang", 0.15f)) R.Noise("NorbertSign", Hit);
			};
			Throw(MoveTemp(P));
		}

		// ---- Spaghetti Junction
		const bool bNow = Wants("Moment"), bBusNow = Wants("Bus");
		if (T.Stat("KnotEvery") > 0.f && C->Alive() > (bNow ? 0 : KnotCrowd) && (bNow || Due("knot", T.Stat("KnotEvery")))) Knot();

		// ---- the number 9
		const float Usual = T.Stat("BusEvery");
		if ((bBusNow || Usual > 0.f) && C->Alive() > (bBusNow ? 0 : BusCrowd) && (bBusNow || Now() >= NextBus))
		{
			NextBus = Now() + 0.5;
			if (Cluster(Here(), Reach(), 500.f, 8, To)) { NextBus = Now() + Wait(FMath::Max(Usual, 1.f)); SendBus(To); }
		}

		// ---- Rush Hour
		if (T.Stat("RushEvery") > 0.f && C->Alive() > (bNow ? 0 : RushCrowd) && (bNow || Due("rush", T.Stat("RushEvery"))) && Cluster(R.Map().Tank, 60000.f, Cm("RushRadius"), 14, To))
		{
			const int32 N = FMath::Max(FMath::RoundToInt(T.Stat("RushBuses")), 1);
			const float Half = Cm("RushRadius");
			for (int32 i = 0; i < N; ++i)
			{
				// One line each through the middle, every other one the wrong way round, so they come from every side.
				const float Q = PI * i / N + (i % 2 ? PI : 0.f);
				const FVector2f D(FMath::Cos(Q), FMath::Sin(Q));
				Drive(FVector2f(To.X, To.Y) - D * Half, float(To.Z), D, Half * 2.f, Hits("RushDamage") * 0.5f, 0.18f * i); // in the test bench each bus hits with half of it
			}
			Play("Hail"); R.Noise("NorbertRush", To, 1.4f);
		}
	}

	virtual void Always(float Dt) override
	{
		// The bus doesn't care whether he is awake.
		for (int32 i = Buses.Num() - 1; i >= 0; --i)
		{
			FBus& Its = Buses[i];
			if (Its.Wait > 0.f) { Its.Wait -= Dt; continue; }
			Its.Done += BusSpeed * Dt;
			const FVector2f At = Its.From + Its.Dir * Its.Done, Across(-Its.Dir.Y, Its.Dir.X);
			Its.Z = FMath::FInterpTo(Its.Z, C->Ground(At, Its.Z), Dt, 12.f);
			for (FSurfer* S : C->Gather(At, BusHalf + Its.Wide))
			{
				const FVector2f D = S->Flat() - At;
				if (Its.Hit.Contains(S->Id) || !OnFoot(*S) || FMath::Abs(FVector2f::DotProduct(D, Its.Dir)) > BusHalf + 60.f || FMath::Abs(FVector2f::DotProduct(D, Across)) > Its.Wide) continue;
				Its.Hit.Add(S->Id);
				++FNorbert::Bumps;
				C->Stop(*S, BusStops, false, T.Index);
				const FVector2f Out = (Its.Dir + Across * (FVector2f::DotProduct(D, Across) < 0.f ? -0.6f : 0.6f)) * 900.f;
				S->Kick = FVector(Out.X, Out.Y, 520.f);
				C->Hurt(*S, Its.Damage * (Light(*S) || S->Info->bBoss ? 1.f : T.Stat("BusBig", 1.f)), Me());
				if (!S->bDead) S->Kick = FVector::ZeroVector;
				R.Fx()->Foam(S->Pos + FVector(0, 0, 90), 0.7f);
				if (T.Every("bump", 0.1f)) R.Noise("NorbertBump", S->Pos);
			}
			if (Its.Done >= Its.Length) { R.Fx()->Burst(FVector(At.X, At.Y, Its.Z + 150.f), 14, 1.4f, White, Concrete, 0.f); Buses.RemoveAt(i); }
		}
	}

	virtual void Draw(FPropArt& Art) override
	{
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		for (const TSharedPtr<FGroup>& G : Groups)
		{
			const FVector Dir(G->Dir.X, G->Dir.Y, 0);
			const float Pop = FMath::Clamp(float(G->Ends - Now()) * 3.f, 0.01f, 1.f);
			FToy::Put(Art, "Sign_Ground", Stand(G->At, YawOf(G->Dir), Pop));
			if (Now() > G->Walks) FToy::Put(Art, "Guide_Umbrella", Stand(G->At + Dir * double(FMath::Min(G->Pace * float(Now() - G->Walks) + 250.f, G->Length)) + FVector(0, 0, 330 + 25 * FMath::Sin(Sec * 3.f)), Sec * 60.f));
			// The white line is still wet.
			if (T.Stat("SlipSeconds") > 0.f) R.Fx()->Beam(G->At + FVector(0, 0, 12), G->At + Dir * double(G->Length) + FVector(0, 0, 12), 22.f, White, 0.4f);
			if (!FNorbert::bShow) continue;
			R.Fx()->Beam(G->At + FVector(0, 0, 150), G->At + Dir * double(G->Length) + FVector(0, 0, 150), 30.f, Yellow, 1.5f);
			R.Fx()->Disc(G->At, Listens, Green, 0.25f);
		}
		for (FBus& Its : Buses)
		{
			if (Its.Wait > 0.f) continue;
			const FVector2f At = Its.From + Its.Dir * Its.Done;
			FToy::Put(Art, Its.bBig ? "Bus_Double" : "Bus", Stand(FVector(At.X, At.Y, Its.Z + 12.f * FMath::Abs(FMath::Sin(Sec * 14.f))), YawOf(Its.Dir), Its.bBig ? 1.25f : 1.f), "Drive", Sec, &Its.Memo, 2.f * FMath::Sin(Sec * 11.f));
		}
	}

	/** One step on a detour. False when it is over. */
	bool Lead(FSurfer& S, FTrip& P, float Dt, float Pace, const FVector2f& Away, FVector2f& V)
	{
		FGroup& G = *P.With;
		if (Now() > P.Until) return false;
		Claim(S); // so he gets his 35 % of what the others do now
		const FVector2f At = S.Flat();
		float Z;
		if (Now() < G.Laps)
		{
			const float Wide = Cm("LapRadius", 5.f), Q = P.Phase + float(Now() - G.Starts) * G.Pace / Wide;
			V = (P.Middle + FVector2f(FMath::Cos(Q), FMath::Sin(Q)) * Wide - At) * 3.f;
			if (V.Size() > Pace * 1.2f) V = V.GetSafeNormal() * Pace * 1.2f;
			V += Away * 0.4f;
			// At a wall or in the water he just waits for the others to come round again.
			if (!FShore::CanStand(R, At + V.GetSafeNormal() * 120.f, S.Pos.Z, Z) || FMath::Abs(Z - S.Pos.Z) > Climbs) V = FVector2f::ZeroVector;
			return true;
		}
		if (P.Left <= 0.f) return false;
		if (!P.bSlipped && T.Stat("SlipSeconds") > 0.f)
		{
			P.bSlipped = true;
			if (C->Slip(S, T.Stat("SlipSeconds"), T.Index)) { V = FVector2f::ZeroVector; return true; }
		}
		V = G.Dir * Pace;
		if (T.Stat("FileSeconds") > 0.f && Now() < G.Walks + T.Stat("FileSeconds"))
		{
			// Into the line, and as far behind the one before as everybody else.
			const FVector2f D = At - FVector2f(G.At.X, G.At.Y), Across(-G.Dir.Y, G.Dir.X);
			const float Mine = FVector2f::DotProduct(D, G.Dir), Want = G.Pace * float(Now() - G.Walks) + 300.f - P.Place * Apart;
			V = G.Dir * Pace * FMath::Clamp(1.f + (Want - Mine) / 500.f, 0.35f, 1.25f) - Across * FMath::Clamp(FVector2f::DotProduct(D, Across) * 2.5f, -Pace, Pace) + Away * 0.15f;
		}
		else V += Away;
		if (!FShore::CanStand(R, At + G.Dir * 150.f, S.Pos.Z, Z) || FMath::Abs(Z - S.Pos.Z) > Climbs) return false;
		const float By = FMath::Max(FVector2f::DotProduct(V, G.Dir), 0.f) * Dt;
		P.Left -= By;
		FNorbert::Walked += By / 100.f;
		return true;
	}

protected:
	virtual void Shape(float Dt) override
	{
		Beat(Dt);
		// The big arrow turns to where it points and wobbles to a stop.
		Swing += (FMath::FindDeltaAngleDegrees(Yaw, Aim) * 60.f - Swing * 7.f) * Dt;
		Yaw += Swing * Dt;
		Turn("Arrow_Tank", FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw)));
		if (!Body) return;
		Body->SetRelativeRotation(Gaze(4.f * FMath::Sin(Clock * 0.8f), 2.f * FMath::Sin(Clock * 1.6f) - 74.f * Sunk).Rotator());
		Arrow->SetRelativeRotation(FRotator(0, Yaw, 0));
		if (Wheel) Wheel->SetRelativeRotation(FRotator(0, A >= 3 && !T.IsKnockedOut() ? Clock * 60.f : 0.f, 0));
	}

private:
	static float DistTank(const ARoundGame& Round, const FVector2f& At) { return FVector2f::Distance(At, Round.Map().Tank); }

	bool Follows(const FSurfer& S) const
	{
		return OnFoot(S) && !S.Info->bBoss && !S.Info->bHuntsCar && !S.Info->bFlies && (Light(S) || T.Stat("PointBig") > 0.f) && !S.Lure && S.BackLeft <= 0.f && (S.Mood == ESurferMood::Walk || S.Mood == ESurferMood::GoHome) && DistTank(R, S.Flat()) > NoTalk;
	}

	void Hint(const FVector2f& D)
	{
		if (D.IsNearlyZero()) return;
		HintDir = D; HintUntil = Now() + T.Stat("ArrowSeconds");
		PointAt(D);
		R.Noise("NorbertArrow", T.GetActorLocation() + FVector(0, 0, 900));
	}

	void PointAt(const FVector2f& D)
	{
		Play("Point"); Nudge();
		Aim = FMath::UnwindDegrees(YawOf(D) - 90.f - T.GetActorRotation().Yaw);
	}

	/** How far somebody can walk this way without a wall, water or a high step, in cm. */
	float Room(const FVector& From, const FVector2f& D, float Length) const
	{
		FVector To = From;
		return FShore::Straight(R, From, From + FVector(D.X, D.Y, 0) * double(Length), Climbs, &To) ? Length : FMath::Max(float(FVector::Dist2D(From, To)) - 100.f, 0.f);
	}

	/** Past as many other towers as possible, and never closer to the tank. */
	bool Choose(const FVector& From, float Length, FVector2f& Dir, float& Far) const
	{
		const FVector2f At(From.X, From.Y);
		const float Was = DistTank(R, At);
		if (Now() < HintUntil && DistTank(R, At + HintDir * 2000.f) > Was - 800.f)
		{
			Far = Room(From, HintDir, Length);
			if (Far >= Shortest) { Dir = HintDir; return true; }
		}
		float Most = 0.f;
		for (int32 i = 0; i < Ways; ++i)
		{
			const float Q = 2.f * PI * i / Ways;
			const FVector2f D(FMath::Cos(Q), FMath::Sin(Q));
			if (DistTank(R, At + D * Length * 0.5f) < Was * 0.95f) continue;
			const float Free = Room(From, D, Length);
			if (Free < Shortest || DistTank(R, At + D * Free) < Was * 0.95f) continue;
			float V = 0.01f;
			for (const float Share : { 0.3f, 0.6f, 1.f })
			{
				const FVector2f There = At + D * Free * Share;
				for (const TObjectPtr<ATowerActor>& O : R.AllTowers())
					if (O && O.Get() != &T && !O->IsKnockedOut() && O->Range() > 0.f && FVector2f::Distance(There, FVector2f(O->GetActorLocation().X, O->GetActorLocation().Y)) < O->Range()) V += 1.f + O->Tier[0] + O->Tier[1];
			}
			V *= 0.4f + 0.6f * Free / Length;
			if (V > Most) { Most = V; Dir = D; Far = Free; }
		}
		return Most > 0.f;
	}

	bool Point()
	{
		FVector At;
		if (!Cluster(Here(), Reach(), 900.f, 8, At) || DistTank(R, FVector2f(At.X, At.Y)) < NoTalk) return false;
		FTrips& Trips = TripsOf(R);
		const int32 Trust = FMath::RoundToInt(T.Stat("PointMost") * FNorbert::Trust / 100.f);
		TArray<FSurfer*> Who = C->Gather(FVector2f(At.X, At.Y), Listens);
		Who.RemoveAll([&](const FSurfer* S) { return !Follows(*S) || Trips.On.Contains(S->Id) || Trips.Times.FindRef(S->Id) >= Trust || (Read.Contains(S->Id) && FNorbert::Trust <= 100.f); });
		if (Who.IsEmpty()) return false;
		FVector2f Dir;
		float Far = 0.f;
		if (!Choose(At, Cm("PointLength") * FNorbert::Length / 100.f, Dir, Far)) return false;
		// The first in line are the ones who are already ahead.
		Who.Sort([&Dir](const FSurfer& X, const FSurfer& Y) { return FVector2f::DotProduct(X.Flat(), Dir) > FVector2f::DotProduct(Y.Flat(), Dir); });
		Who.SetNum(FMath::Min(Who.Num(), FMath::Max(FMath::RoundToInt(T.Stat("PointCount") * FNorbert::Count / 100.f), 1)));
		const TSharedPtr<FGroup> G = Gathered(At, Dir, Far, T.Stat("LapSeconds"), Who);
		for (int32 i = 0; i < Who.Num(); ++i)
		{
			++Trips.Times.FindOrAdd(Who[i]->Id);
			Read.Add(Who[i]->Id);
			Go(*Who[i], G, FVector2f(At.X, At.Y), i);
		}
		PointAt(Dir);
		R.Noise("NorbertPoint", At);
		if (T.Every("talk", 14.f)) { Play("Explain"); R.Noise("NorbertVoice", T.GetActorLocation() + FVector(0, 0, 700)); }
		return true;
	}

	TSharedPtr<FGroup> Gathered(const FVector& At, const FVector2f& Dir, float Length, float Laps, const TArray<FSurfer*>& Who)
	{
		TSharedPtr<FGroup> G = MakeShared<FGroup>();
		float Speed = 0.f;
		for (const FSurfer* S : Who) Speed += S->Info->Speed * 100.f;
		G->At = At; G->Dir = Dir; G->Length = Length; G->Pace = FMath::Max(Speed / FMath::Max(Who.Num(), 1), 100.f);
		G->Starts = Now(); G->Laps = Now() + Laps; G->Walks = G->Laps; G->Ends = G->Walks + Length / G->Pace;
		Groups.Add(G);
		return G;
	}

	void Go(FSurfer& S, const TSharedPtr<FGroup>& G, const FVector2f& Middle, int32 Place)
	{
		FTrip P;
		P.By = this; P.With = G; P.Middle = Middle; P.Place = Place; P.Left = G->Length;
		const FVector2f D = S.Flat() - Middle;
		// They keep their places on the circle.
		P.Phase = FMath::Atan2(D.Y, D.X);
		// Slow ones and whoever gets held up may take twice as long, but then it's over.
		P.Until = G->Laps + 3.0 + 2.0 * G->Length / FMath::Max(S.Info->Speed * 100.f, 50.f);
		TripsOf(R).On.Add(S.Id, P);
		Claim(S);
		++FNorbert::Trips;
	}

	void Knot()
	{
		const float Seconds = T.Stat("KnotSeconds"), Wide = Cm("LapRadius", 5.f);
		TArray<FSurfer*> Who = C->Gather(Here(), Cm("KnotRadius"));
		Who.RemoveAll([this](const FSurfer* S) { return !OnFoot(*S) || S->Info->bBoss || S->Info->bFlies || S->Info->bHuntsCar || S->Lure || (S->Mood != ESurferMood::Walk && S->Mood != ESurferMood::GoHome) || TripsOf(R).On.Contains(S->Id); });
		if (Who.IsEmpty()) return;
		const TSharedPtr<FGroup> G = Gathered(T.GetActorLocation(), FVector2f(1, 0), 0.f, Seconds, Who);
		G->Ends = Now(); // no sign for this one
		for (FSurfer* S : Who)
		{
			const float Q = T.Dice.FRandRange(0.f, 2.f * PI);
			Go(*S, G, S->Flat() - FVector2f(FMath::Cos(Q), FMath::Sin(Q)) * Wide, 0);
		}
		Play("Explain"); R.Noise("NorbertKnot", T.GetActorLocation(), 1.4f);
		R.Fx()->Ring(T.GetActorLocation(), Cm("KnotRadius"), Green, 0.8f);
	}

	void SendBus(const FVector& To)
	{
		const FVector2f At(To.X, To.Y);
		FVector2f D = (At - Here()).GetSafeNormal();
		if (D.IsNearlyZero()) D = FVector2f(1, 0);
		float Later = 0.4f;
		if (T.Stat("StopSeconds") > 0.f)
		{
			// They wait for it in one neat heap.
			if (Stop) C->StopAttracting(Stop);
			FAttraction Its;
			Its.Kind = "BusStop"; Its.At = To; Its.Reach = T.Stat("StopRadius"); Its.Ring = 0.3f; Its.Holds = 60; Its.Speed = 1.6f;
			Its.Stay = T.Stat("StopSeconds"); Its.Rest = 6.f; Its.Walk = 3.f; Its.Tower = T.Index; Its.Clip = ESurferClip::Idle; Its.Seconds = T.Stat("StopSeconds") + 1.2f;
			Stop = C->Attract(MoveTemp(Its));
			Later = T.Stat("StopSeconds");
			R.Noise("NorbertBell", To);
		}
		Drive(Here() + D * 500.f, float(T.GetActorLocation().Z), D, FMath::Max(Cm("BusLength", 40.f), FVector2f::Distance(At, Here()) + 1000.f), Hits("BusDamage", 520.f), FMath::Max(Later - FVector2f::Distance(At, Here()) / BusSpeed, 0.1f));
		PointAt(D); Play("Hail");
		R.Noise("NorbertBus", T.GetActorLocation(), 1.2f);
	}

	void Drive(const FVector2f& From, float FromZ, const FVector2f& D, float Length, float Damage, float Later)
	{
		FBus Its;
		Its.From = From; Its.Dir = D; Its.Length = Length; Its.Damage = Damage; Its.Wait = Later;
		Its.Wide = Cm("BusWidth", 5.f) * 0.5f; Its.bBig = T.Stat("BusBig") > 0.f; Its.Z = C->Ground(From, FromZ + 300.f);
		Buses.Add(MoveTemp(Its));
		++FNorbert::Buses;
	}

	/** Everybody he sent away walks on to the tank. */
	void Forget()
	{
		FTrips& Trips = TripsOf(R);
		for (auto It = Trips.On.CreateIterator(); It; ++It) if (It.Value().By == this) It.RemoveCurrent();
		Groups.Reset();
	}

	// ---------------------------------------------------------------- until his model is there

	UStaticMeshComponent* Plank(USceneComponent* On, const TCHAR* Text, float Z, float Turned, float Long, const FLinearColor& Color)
	{
		USceneComponent* J = Joint(On, FVector(0, 0, Z));
		J->SetRelativeRotation(FRotator(0, Turned, 0));
		Put(J, TEXT("Cone"), Color, FVector(0, Long * 0.5f + 45.f, 0), FVector(24, 130, 110), FRotator(0, 0, 90));
		// Both sides can be read.
		Write(J, Text, FVector(16, 0, 0), 46.f, FColor(245, 240, 225), 0.f); Write(J, Text, FVector(-16, 0, 0), 46.f, FColor(245, 240, 225), 180.f);
		return Put(J, TEXT("Cube"), Color, FVector::ZeroVector, FVector(24, Long, 76));
	}

	void Add(bool bRush, int32 From, UStaticMeshComponent* Part) { Extras.Add({ Part, From, bRush }); }

	void Dress()
	{
		if (!Body)
		{
			USceneComponent* Root = Joint(T.GetRootComponent(), FVector::ZeroVector);
			Put(Root, TEXT("Cylinder"), Concrete, FVector(0, 0, 90), FVector(480, 480, 180));
			Body = Joint(Root, FVector(0, 0, 170));
			Put(Body, TEXT("Sphere"), Skin, FVector(0, 0, 270), FVector(400, 380, 660)); Put(Body, TEXT("Sphere"), White, FVector(0, 60, 250), FVector(320, 300, 560));
			Put(Body, TEXT("Cube"), Orange, FVector(0, 150, 200), FVector(300, 110, 200)); // the guide's vest
			Write(Body, TEXT("ASK ME"), FVector(0, 210, 210), 60.f, FColor(250, 245, 230));
			for (const FVector& Place : { FVector(-140, -90, 420), FVector(150, -60, 330), FVector(60, -150, 480) }) Put(Body, TEXT("Sphere"), Spots, Place, FVector(110, 110, 110));
			Eyes(Body, FVector(0, 160, 430), 85.f, 90.f);
			for (const float X : { -225.f, 225.f }) Put(Body, TEXT("Sphere"), Skin, FVector(X, 40, 260), FVector(170, 60, 90), FRotator(X > 0 ? -30 : 30, 0, 0));
			Put(Body, TEXT("Cone"), Ivory, FVector(0, 40, 980), FVector(80, 80, 800));
			Arrow = Joint(Body, FVector(0, 40, 700));
			Put(Arrow, TEXT("Cube"), White, FVector::ZeroVector, FVector(34, 480, 130)); Put(Arrow, TEXT("Cube"), Green, FVector::ZeroVector, FVector(42, 460, 110)); Put(Arrow, TEXT("Cone"), Green, FVector(0, 330, 0), FVector(42, 210, 200), FRotator(0, 0, 90));
			Write(Arrow, TEXT("WATER TANK"), FVector(24, 0, 0), 74.f, FColor(250, 250, 245), 0.f); Write(Arrow, TEXT("WATER TANK"), FVector(-24, 0, 0), 74.f, FColor(250, 250, 245), 180.f);
			Wheel = Joint(Body, FVector(0, 40, 0));
			struct FPlank { const TCHAR* Text; float Turned, Long; const FLinearColor* Color; };
			const FPlank Planks[] = { { TEXT("FREE PARKING"), 70.f, 420.f, &Navy }, { TEXT("QUIET BEACH"), 200.f, 380.f, &Cream }, { TEXT("YOUR MUM"), -50.f, 330.f, &Orange }, { TEXT("LAST TOILET 400 KM"), 130.f, 460.f, &Navy }, { TEXT("SHORTCUT (LONG)"), -110.f, 380.f, &Orange }, { TEXT("STILL THERE?"), 20.f, 300.f, &Navy } };
			for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Planks); ++i) Plank(Wheel, Planks[i].Text, 830.f + i * 84.f, Planks[i].Turned, Planks[i].Long, *Planks[i].Color);
			Add(false, 1, Put(Root, TEXT("Cube"), Orange, FVector(-300, 120, 150), FVector(130, 130, 300)));
			Add(false, 2, Put(Root, TEXT("Cylinder"), Dark, FVector(330, 160, 300), FVector(110, 110, 520), FRotator(0, 0, 70)));
			for (int32 i = 0; i < 6; ++i) { const float Q = PI * i / 3.f; Add(false, 3, Put(Root, TEXT("Cube"), Blue, FVector(FMath::Cos(Q) * 470., FMath::Sin(Q) * 470., 150), FVector(40, 240, 130), FRotator(0, FMath::RadiansToDegrees(Q), 0))); }
			for (int32 i = 0; i < 4; ++i) Add(false, 4, Put(Body, TEXT("Cone"), i % 2 ? Orange : Blue, FVector(-250 + i * 22, 90, 420 + i * 30), FVector(60, 60, 220), FRotator(180, 0, 0)));
			Add(false, 5, Put(Body, TEXT("Cube"), Green, FVector(0, -230, 620), FVector(1000, 40, 220)));
			for (int32 i = 0; i < 5; ++i) Add(false, 6, Put(Root, TEXT("Cylinder"), Concrete, FVector(0, 0, 350 + i * 470), FVector(1250 - i * 130, 1250 - i * 130, 40), FRotator(i % 2 ? 12 : -12, 0, i % 2 ? 8 : -8)));
			Add(true, 1, Put(Body, TEXT("Cylinder"), Dark, FVector(-200, 40, 600), FVector(16, 16, 260)));
			Add(true, 2, Put(Root, TEXT("Cylinder"), White, FVector(-300, 200, 90), FVector(150, 150, 170)));
			Add(true, 3, Put(Body, TEXT("Cube"), Glass, FVector(0, -270, 330), FVector(560, 200, 420))); Add(true, 3, Put(Body, TEXT("Cylinder"), Navy, FVector(0, 60, 590), FVector(300, 300, 70)));
			Add(true, 4, Put(Root, TEXT("Cylinder"), Concrete, FVector(380, 220, 200), FVector(40, 40, 400))); Add(true, 4, Put(Root, TEXT("Sphere"), Red, FVector(380, 220, 430), FVector(190, 190, 190)));
			Add(true, 5, Put(Body, TEXT("Cube"), Glass, FVector(0, -270, 760), FVector(560, 200, 380)));
			Add(true, 6, Put(Root, TEXT("Cube"), Red, FVector(0, -480, 1250), FVector(330, 260, 2500))); Add(true, 6, Put(Root, TEXT("Cylinder"), White, FVector(0, -345, 2250), FVector(270, 270, 20), FRotator(0, 0, 90)));
		}
		for (const FExtra& E : Extras) E.Part->SetVisibility((E.bRush ? B : A) >= E.From);
	}

	struct FExtra { UStaticMeshComponent* Part; int32 From; bool bRush; };
	double NextPoint = 0, NextBus = 0, HintUntil = 0;
	FVector2f HintDir = FVector2f(1, 0);
	/** Of the big arrow, from the front of the tower: where it is, where it should be, and how fast it turns. */
	float Yaw = 0.f, Aim = 0.f, Swing = 0.f;
	int32 Stop = 0;
	TSet<int32> Read;
	TArray<TSharedPtr<FGroup>> Groups;
	TArray<FBus> Buses;
	// Kept alive by the tower.
	USceneComponent* Body = nullptr, *Arrow = nullptr, *Wheel = nullptr;
	TArray<FExtra> Extras;
};

bool FNorbert::Leads(ARoundGame& Round, FSurfer& S, float Dt, float Pace, const FVector2f& Away, FVector2f& V)
{
	FTrips& All = TripsOf(Round);
	if (All.On.Num() == 0) return false;
	FTrip* P = All.On.Find(S.Id);
	if (!P) return false;
	// Something else has them for the moment. The detour waits, but not forever.
	if (S.Lure || S.BackLeft > 0.f || (S.Mood != ESurferMood::Walk && S.Mood != ESurferMood::GoHome)) return false;
	if (P->By->Lead(S, *P, Dt, Pace, Away, V)) return true;
	All.On.Remove(S.Id);
	return false;
}

TSharedPtr<FTowerAct> MakeNorbert(ATowerActor& Tower) { return MakeShared<FNorbertAct>(Tower); }
