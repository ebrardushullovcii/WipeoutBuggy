// Big Phony, the decoy. Surfers leave the road for him, and he falls over on them. Follows Decoy in sim/more-towers.mjs.
#include "PhonyAct.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Pink(1.f, 0.12f, 0.42f), Gold(1.f, 0.72f, 0.12f), Tomato(0.85f, 0.05f, 0.02f), Dust(0.75f, 0.62f, 0.45f), White(1.f, 0.98f, 0.92f), Flame(1.f, 0.34f, 0.03f);
	/** Where he comes down when he falls over, in cm from his middle. */
	constexpr float FallsAt = 900.f;
	/** The trip of the rocket, in seconds: off the pad, over the crowd, on the ground, up again, back home. */
	constexpr float Leaves = 1.35f, Over = 2.5f, Lands = 3.4f, Rises = Lands + 2.6f, Home = Rises + 3.6f;
}

class FPhonyAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void Begin() override { Open(); }
	virtual void End() override { if (C) C->StopAttracting(Lure); Lure = 0; }

	virtual void TiersChanged() override
	{
		Loop("Idle");
		T.SetBlock(340.f);
		Tune();
	}

	virtual void KnockedOut(bool bOut) override
	{
		if (bOut) { C->StopAttracting(Lure); Lure = 0; Trip = -1.f; StopMove("Topple"); Play("KnockedOut"); R.Noise2D("PhonyOut"); }
		else { StopMove("KnockedOut"); Play("Revive", 1.f, 0.f); Open(); }
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		T.Health = FMath::Min(T.Health + T.Stat("SelfRepair") * Dt, T.MaxHealth);
		Tune();
		FAttraction* Pull = C->Attraction(Lure);
		const int32 Fans = Pull ? Pull->There : 0;
		Poked = FMath::Max(Poked - Dt, 0.f);
		const bool bHome = Trip < 0.f;
		if (!bHome) Travel(Dt);
		MoveTomatoes(Dt);
		if (Topple >= 0.f) Fall(Dt);
		const bool bBusy = !bHome || Topple >= 0.f;
		Loop(!bHome && Trip > Rises ? FName("BlastHome") : !bHome && Trip > Leaves && Trip < Lands ? FName("BlastFall") : Poked > 0.f ? FName("Sweat") : A >= 6 ? FName("Trophy") : Pull && Pull->Coming > 0 ? FName("Wave") : FName("Idle"));

		// He throws their tomatoes back.
		if (!bBusy && T.Cooldown <= 0.f && InRange.Num())
			if (const FSurfer* S = T.First(InRange)) { T.Cooldown = T.Stat("Interval", 1.4f); ShotAt = S->Id; ShotTo = S->Pos; ThrowIn = 0.62f / Hurry(); Play("Throw", Hurry()); R.Noise("PhonyThrow", T.GetActorLocation()); }
		if (Pull && Pull->Coming > 0) R.Noise("PhonyWave", T.GetActorLocation() + FVector(0, 0, 900));
		if (ThrowIn > 0.f && (ThrowIn -= Dt) <= 0.f && !bBusy) Throw();

		if (const float Every = T.Stat("PremiereEvery"); Every > 0.f && InRange.Num() > 5 && T.Every("premiere", Every / T.Rate)) Premiere();
		if (const float Every = T.Stat("FlashEvery"); Every > 0.f && Fans && T.Every("flash", Every / T.Rate)) Flash();
		if (!bBusy && T.Stat("SwingEvery") > 0.f)
		{
			FVector There; const int32 N = Bunch(There);
			if ((N > 3 && T.Every("swing", T.Stat("SwingEvery") / T.Rate)) || FPhony::bTopple) { FPhony::bTopple = false; Start(There, 1.f); }
			else if (const float Rocket = T.Stat("RocketEvery"); Rocket > 0.f && (FPhony::bLaunch || (C->Alive() > 8 && Clock() >= NextRocket))) { FPhony::bLaunch = false; NextRocket = Clock() + Rocket / T.Rate; TakeOff(); }
		}
	}

	/** Ram him and he goes over, away from you. */
	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		if (Topple >= 0.f || Trip >= 0.f || T.Stat("SwingEvery") <= 0.f) return;
		const FVector To = T.GetActorLocation() - Car.GetActorLocation();
		const FVector V = Car.GetState().Velocity;
		if (To.Size2D() > 340. + Car.Model().Box.X + 90. || (V | To.GetSafeNormal2D()) < 550. || FMath::Abs(To.Z) > 500. || !T.Every("ram", T.Stat("RamEvery", 4.f))) return;
		FVector There;
		if (Bunch(There) < 2) There = T.GetActorLocation() + V.GetSafeNormal2D() * FallsAt;
		Start(There, T.Stat("RamSwing", 1.5f));
		NextRocket -= T.Stat("RocketRamSkip");
		T.SetBlock(0.f); // so the car drives on instead of stopping dead
		Car.Shake(0.5f);
		R.Noise("PhonyRam", T.GetActorLocation(), 1.2f);
	}

protected:
	virtual void Shape(float Dt) override
	{
		const double Now = Clock();
		// The eyes always check whether you're watching.
		if (const ABuggyPawn* Car = R.Car(); Car && Playing("KnockedOut") < 0.f)
		{
			float Yaw, Pitch;
			Look("BP_Eye_L", Car->GetActorLocation(), Yaw, Pitch);
			EyeYaw = FMath::FInterpTo(EyeYaw, FMath::Abs(Yaw) > 110.f ? 0.f : FMath::Clamp(Yaw, -24.f, 24.f), Dt, 8.f); EyePitch = FMath::FInterpTo(EyePitch, FMath::Clamp(Pitch, -24.f, 20.f), Dt, 8.f);
			for (const TCHAR* E : { TEXT("BP_Eye_L"), TEXT("BP_Eye_R") }) Turn(E, Gaze(EyeYaw, EyePitch));
		}
		// Cameras flash one after the other, bulbs run round the marquee, spotlights search the sky.
		static const FName Flashes[] = { "A3_FX_Flash_1", "A3_FX_Flash_2", "A3_FX_Flash_3", "A3_FX_Flash_4" };
		for (int32 i = 0; i < 4; ++i) if (A >= 3) Show(Flashes[i], Now - FlashAt > i * 0.07 && Now - FlashAt < i * 0.07 + 0.12);
		if (A >= 6) { const bool bOdd = FMath::Fmod(Now, 0.3) < 0.15; Show("A6_Bulbs_A", bOdd); Show("A6_Bulbs_B", !bOdd); }
		Turn("A1_Lamp_L", FQuat(FVector::UpVector, 0.35 * FMath::Sin(Now * 0.9)) * FQuat(FVector::ForwardVector, 0.18 * FMath::Sin(Now * 0.7)));
		Turn("A1_Lamp_R", FQuat(FVector::UpVector, -0.35 * FMath::Sin(Now * 0.8 + 1.0)) * FQuat(FVector::ForwardVector, 0.18 * FMath::Sin(Now * 0.6 + 2.0)));
		Turn("A4_Balloon", FQuat(FVector::ForwardVector, 0.07 * FMath::Sin(Now * 1.1)) * FQuat(FVector::RightVector, 0.07 * FMath::Sin(Now * 0.8)));
		Turn("S6_Cape", FQuat(FVector::ForwardVector, 0.06 * FMath::Sin(Now * 3.1)));

		const int32 Body = Piece("BP_Body");
		if (Body == INDEX_NONE) return;
		if (Topple >= 0.f) Tip(Pose[Body], *AllMoves()->Find("Topple"), Topple);
		if (Trip >= Lands && Trip < Rises) Tip(Pose[Body], *AllMoves()->Find("BlastLand"), Trip - Lands);
		// The rocket is used up on the way home. It is back once it is recharged, so everybody sees when he's ready again.
		if (B >= 6 && (Trip < 0.f || Trip > Rises - 0.6f) && NextRocket - Now > 1.0) { Show("S6_Rocket", false); Show("S6_FX_Fuse", false); }
		if (Trip >= 0.f)
		{
			Pose[Body].AddToTranslation(T.GetActorQuat().UnrotateVector(Away));
		}
	}

private:
	struct FTomato { UStaticMeshComponent* Mesh; UStaticMeshComponent* Splat; FVector From, To; float Time, Flight; int32 Id; bool bOn; float Lies; };

	double Clock() const { return C->Clock(); }
	float Hurry() const { return FMath::Max(1.f, 1.35f * T.Rate / FMath::Max(T.Stat("Interval", 1.4f), 0.2f)); }
	FSurfer* Find(int32 Id) const { return C->Surfers.FindByPredicate([Id](const FSurfer& S) { return S.Id == Id && !S.bDead; }); }

	// ---- the crowd around him

	void Open()
	{
		if (Lure || T.Index == INDEX_NONE) return;
		FAttraction P;
		P.Kind = "Decoy"; P.At = T.GetActorLocation(); P.Ring = 4.2f; P.Tower = T.Index; P.Clip = ESurferClip::Cheer;
		P.Falls = [this](FSurfer& S)
		{
			if (T.Stat("LureXp") > 0.f && T.Dice.FRand() < T.Stat("LureXpChance"))
			{
				const FVector2f D = FVector2f(1.f, 0.f).GetRotated(T.Dice.FRand() * 360.f) * T.Dice.FRandRange(550.f, 1000.f), At(T.GetActorLocation().X + D.X, T.GetActorLocation().Y + D.Y);
				R.DropXp(FVector(At.X, At.Y, C->Ground(At, T.GetActorLocation().Z + 200.f)), T.Stat("LureXp"));
			}
		};
		P.Poke = [this](FSurfer& S)
		{
			Poked = 1.6f;
			R.Noise("PhonySweat", T.GetActorLocation());
			R.HurtTower(T.Index, FMath::Max(1.f, S.Info->TowerDamage) * S.Hits);
			const float Back = T.Stat("HitBack");
			if (Back <= 0.f || T.IsKnockedOut()) return;
			if (B >= 1 && Playing("Punch") < 0.f && Topple < 0.f && Trip < 0.f) { Play("Punch"); R.Noise("PhonyPunch", S.Pos); }
			for (FSurfer* K : C->Gather(S.Flat(), 250.f)) C->Hurt(*K, Back, Me());
		};
		Lure = C->Attract(MoveTemp(P));
		Tune();
	}

	/** Upgrades and the F1 menu count right away. */
	void Tune()
	{
		FAttraction* P = C ? C->Attraction(Lure) : nullptr;
		if (!P) return;
		P->Reach = T.Stat("LureRange", 50.f) * T.Reach * FPhony::Reach / 100.f; P->Holds = FMath::RoundToInt(T.Stat("LureHolds", 7.f) * FPhony::Holds / 100.f);
		P->Speed = T.Stat("LureSpeed", 2.5f); P->Stay = T.Stat("LureSeconds", 4.f) * FPhony::Stay / 100.f; P->Rest = R.Rule("DecoyRestSeconds"); P->bHunters = T.Stat("LuresAll") > 0.f;
	}

	void Premiere()
	{
		// A whole road walks off to see the show.
		const int32 Road = T.BusiestRoad(60.f);
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (S.bDead || S.Road != Road) continue;
			C->Lure(S, Lure, T.Stat("PremiereSeconds"));
			C->Hurt(S, T.Stat("PremiereDamage"), Me());
		}
		const FVector At = T.GetActorLocation();
		R.Fx()->Confetti(At + FVector(0, 0, 2300), 90);
		for (int32 i = 1; i <= 3; ++i) R.Fx()->Ring(At, 2200.f * i, i % 2 ? Gold : Pink, 0.5f + 0.25f * i);
		const FRoad& Path = R.Map().Roads[Road];
		for (float M = 8.f; M < Path.Length(); M += 14.f) { const FVector2f P = Path.At(M); R.Fx()->Ring(FVector(P.X, P.Y, C->Ground(P, 1500.f) + 40.f), 520.f, Gold, 0.8f); }
		FlashAt = Clock();
		R.Noise2D("PhonyPremiere");
	}

	void Flash()
	{
		FlashAt = Clock();
		const FVector At = T.GetActorLocation();
		for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), T.Stat("FlashRadius") * 100.f)) { C->Stop(*S, T.Stat("FlashSeconds"), false, T.Index); C->Hurt(*S, T.Stat("FlashDamage"), Me()); }
		R.Fx()->Ring(At, T.Stat("FlashRadius") * 100.f, White, 0.22f);
		for (int32 i = 0; i < 4; ++i) R.Fx()->Puff(At + FRotator(0, i * 90.f + 45.f, 0).Vector() * 780. + FVector(0, 0, 1050), 130.f, White, 0.14f, 1.f, 8.f);
		R.Noise("PhonyFlash", At);
	}

	// ---- tomatoes

	void Throw()
	{
		if (const FSurfer* S = Find(ShotAt)) ShotTo = S->Pos;
		FTomato* X = Tomatoes.FindByPredicate([](const FTomato& Y) { return !Y.bOn && Y.Lies <= 0.f; });
		if (!X) { X = &Tomatoes.AddDefaulted_GetRef(); X->Mesh = Copy("X_Tomato"); X->Splat = Copy("X_Splat"); }
		if (!X->Mesh || !X->Splat) { Tomatoes.Pop(); return; }
		X->Splat->SetVisibility(false);
		X->From = Spot(A >= 6 ? "A6_Hand_R" : B >= 1 ? "S1_Glove_R" : "BP_Hand_R"); X->To = ShotTo; X->Time = X->Lies = 0.f; X->Id = ShotAt; X->bOn = true;
		X->Flight = FMath::Clamp(FVector::Dist(X->From, X->To) / 3600.f, 0.2f, 0.9f);
		X->Mesh->SetVisibility(true);
	}

	void MoveTomatoes(float Dt)
	{
		for (FTomato& X : Tomatoes)
		{
			if (X.Lies > 0.f && (X.Lies -= Dt) <= 0.f) X.Splat->SetVisibility(false);
			if (!X.bOn) continue;
			X.Time += Dt;
			if (const FSurfer* S = Find(X.Id)) X.To = S->Pos + FVector(0, 0, 40);
			const float Q = FMath::Min(X.Time / X.Flight, 1.f);
			X.Mesh->SetWorldLocationAndRotation(FMath::Lerp(X.From, X.To, Q) + FVector(0, 0, FMath::Sin(Q * PI) * 260.f), FQuat(FVector(0.6, 0.8, 0), X.Time * 13.f));
			if (Q < 1.f) continue;
			X.bOn = false; X.Mesh->SetVisibility(false);
			const FVector2f At(X.To.X, X.To.Y);
			for (FSurfer* S : C->Gather(At, T.Stat("SplashRadius", 3.5f) * 100.f)) C->Hurt(*S, T.Stat("Damage"), Me());
			X.Splat->SetWorldLocationAndRotation(FVector(At.X, At.Y, C->Ground(At, X.To.Z + 100.f) + 6.f), FRotator(0, FMath::FRand() * 360.f, 0)); X.Splat->SetVisibility(true); X.Lies = 3.5f;
			R.Fx()->Burst(X.To, 12, 0.55f, Tomato, Tomato, 0.1f);
			R.Noise("PhonySplat", X.To, 0.8f);
		}
	}

	// ---- falling over

	/** The side with the most surfers, and how many he would land on. */
	int32 Bunch(FVector& There) const
	{
		const FVector Mid = T.GetActorLocation();
		const FVector2f Here(Mid.X, Mid.Y);
		const float Wide = T.Stat("SwingRadius", 9.f) * 100.f;
		TArray<FSurfer*> All = C->Gather(Here, FallsAt + Wide);
		All.RemoveAll([this](const FSurfer* S) { return C->InAir(*S); });
		int32 Most = 0;
		for (int32 i = 0; i < 5 && All.Num(); ++i)
		{
			const FVector2f D = (All[T.Dice.RandHelper(All.Num())]->Flat() - Here).GetSafeNormal(), P = Here + D * FallsAt;
			int32 N = 0; for (const FSurfer* S : All) N += FVector2f::Distance(S->Flat(), P) < Wide;
			if (N > Most) { Most = N; There = FVector(P.X, P.Y, Mid.Z); }
		}
		return Most;
	}

	void Start(const FVector& There, float Power)
	{
		const FVector D = T.GetActorQuat().UnrotateVector(There - T.GetActorLocation()).GetSafeNormal2D();
		Way = D.IsNearlyZero() ? FVector2f(0, 1) : FVector2f(D.X, D.Y);
		Topple = 0.f; Strength = Power; bHit = false;
		Swings = FMath::Max(FMath::RoundToInt(T.Stat("Swings", 1.f)), 1);
		StopMove("Throw"); ThrowIn = 0.f;
		Play("Topple"); R.Noise("PhonyTopple", T.GetActorLocation());
	}

	void Fall(float Dt)
	{
		Topple += Dt;
		if (!bHit && Topple >= 0.72f)
		{
			bHit = true;
			const FVector D = T.GetActorQuat().RotateVector(FVector(Way.X, Way.Y, 0)), At = T.GetActorLocation() + D * FallsAt;
			Crush(At, T.Stat("SwingRadius", 9.f) * 100.f, T.Stat("SwingDamage") * Strength, T.Stat("SwingBurnShare"));
			T.SetBlock(0.f);
		}
		if (Topple >= 2.2f && Swings > 1)
		{
			// And once more, to wherever they stand now. Usually that's the other side.
			--Swings;
			FVector There;
			if (!Bunch(There)) There = T.GetActorLocation() - T.GetActorQuat().RotateVector(FVector(Way.X, Way.Y, 0)) * FallsAt;
			const int32 Left = Swings; Start(There, Strength); Swings = Left;
			return;
		}
		if (Topple >= 3.4f) { Topple = -1.f; T.SetBlock(340.f); }
	}

	void Crush(const FVector& At, float Radius, float Damage, float Burn)
	{
		for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Radius))
		{
			if (C->InAir(*S)) continue;
			C->Stop(*S, T.Stat("SwingSeconds", 0.8f), false, T.Index);
			if (Burn > 0.f) Ignite(*S, Damage * Burn, 3.f);
			const FVector2f Out = (S->Flat() - FVector2f(At.X, At.Y)).GetSafeNormal();
			S->Kick = FVector(Out.X * 520.f, Out.Y * 520.f, 820.f);
			C->Hurt(*S, Damage, Me());
			if (!S->bDead) S->Kick = FVector::ZeroVector;
		}
		const float Big = Radius / 900.f;
		R.Fx()->Ring(At, Radius, Dust, 0.45f);
		R.Fx()->Burst(At, FMath::RoundToInt(34 * Big), 1.2f * Big, Dust, White, 0.1f);
		if (Burn > 0.f) { R.Fx()->Confetti(At + FVector(0, 0, 300), 40); R.Fx()->Burst(At, 40, 1.6f, Pink, Gold, 4.f, 500.f); R.Noise("PhonyFireworks", At); }
		if (R.Car()) R.Car()->Shake(FMath::Clamp(1.f - FVector::Dist(R.Car()->GetActorLocation(), At) / 5000.f, 0.f, 0.8f));
	}

	/** Leans the body over by the move's own curve, about the edge of his feet, or rolling on his ball. */
	void Tip(FTransform& Body, const FTowerMove& M, float Time) const
	{
		if (M.Tilt.IsEmpty()) return;
		const float F = FMath::Clamp(Time * AllMoves()->Fps, 0.f, M.Tilt.Num() - 1.f);
		const int32 I = FMath::FloorToInt(F);
		float Tilt = FMath::Lerp(M.Tilt[I], M.Tilt[FMath::Min(I + 1, M.Tilt.Num() - 1)], F - I);
		FVector2f D = Way;
		if (Tilt < 0.f) { Tilt = -Tilt; D = -D; }
		FVector Pivot(0, 0, AllMoves()->Ball), Roll = FVector::ZeroVector;
		const float Rad = FMath::DegreesToRadians(Tilt);
		if (B < 3)
		{
			float Edge = 0.f;
			for (const FVector2f& P : AllMoves()->Support) Edge = FMath::Max(Edge, FVector2f::DotProduct(P, D));
			Pivot = FVector(D.X * Edge, D.Y * Edge, 0);
		}
		else Roll = FVector(D.X, D.Y, 0) * (AllMoves()->Ball * Rad);
		const FQuat Q(FVector(-D.Y, D.X, 0), Rad); // from up towards D
		Body = FTransform(Q * T.Pieces[Piece("BP_Body")].Rest, Q.RotateVector(T.Pieces[Piece("BP_Body")].Pivot - Pivot) + Pivot + Roll, Body.GetScale3D());
	}

	// ---- the rocket

	void TakeOff()
	{
		Trip = 0.f; Away = FVector::ZeroVector; bHit = false; Prey = INDEX_NONE;
		StopMove("Throw"); ThrowIn = 0.f;
		Play("BlastLaunch");
		Target = T.GetActorLocation();
		Aim();
		R.Noise("PhonyRocket", T.GetActorLocation(), 1.4f);
	}

	/** The biggest crowd anywhere. He follows somebody in the middle of it, because they keep walking. */
	void Aim()
	{
		FVector At;
		if (!Cluster(FVector2f(T.GetActorLocation().X, T.GetActorLocation().Y), 60000.f, T.Stat("RocketRadius", 14.f) * 100.f, 14, At)) return;
		float Near = 1e12f;
		for (const FSurfer& S : C->Surfers) if (!S.bDead) if (const float D = FVector::DistSquared2D(S.Pos, At); D < Near) { Near = D; Prey = S.Id; }
		Target = At;
	}

	void Travel(float Dt)
	{
		const float Was = Trip;
		Trip += Dt;
		const FVector Pad = T.GetActorLocation();
		if (Trip < Lands - 0.35f) { if (const FSurfer* S = Find(Prey)) Target = S->Pos; else if (Trip > Leaves) Aim(); }
		if (Trip > 0.5f && Trip < Lands + 0.4f)
		{
			if (!Mark) Mark = Copy("X_Mark");
			if (!Shade) Shade = Copy("X_Shadow");
			const FVector2f P(Target.X, Target.Y);
			const float Z = C->Ground(P, Target.Z + 150.f) + 12.f;
			if (Mark) { Mark->SetVisibility(true); Mark->SetWorldLocation(FVector(P.X, P.Y, Z)); }
			if (Shade) { const float Q = FMath::Clamp((Trip - Over) / (Lands - Over), 0.f, 1.f); Shade->SetVisibility(Q > 0.f); Shade->SetWorldTransform(FTransform(FQuat::Identity, FVector(P.X, P.Y, Z + 4.f), FVector(FMath::Max(Q, 0.05f), FMath::Max(Q, 0.05f), 1.f))); }
		}
		const FVector Sky(0, 0, 9000);
		if (Trip < Leaves) Away = FVector::ZeroVector;
		else if (Trip < Over) { const float Q = (Trip - Leaves) / (Over - Leaves); Away = Sky * (Q * Q); if (FMath::FRand() < Dt * 60.f) R.Fx()->Puff(Pad + Away, 120.f, FMath::FRand() < 0.5f ? Flame : White, 0.8f, 0.7f, 1.5f); }
		else if (Trip < Lands) { const float Q = (Trip - Over) / (Lands - Over); Away = Target - Pad + Sky * (1.f - Q * Q); }
		else if (Trip < Rises) Away = Target - Pad;
		else if (Trip < Home)
		{
			// Home under the parachute, waving.
			const float Q = FMath::SmoothStep(0.f, 1.f, (Trip - Rises) / (Home - Rises));
			Away = (Target - Pad) * (1.f - Q) + FVector(0, 0, FMath::Sin(Q * PI) * 2600.f);
		}
		if (Was < Over && Trip >= Over) R.Noise("PhonyFalling", Target);
		if (Was < Lands && Trip >= Lands)
		{
			Play("BlastLand", 1.f, 0.f);
			Crush(Target, T.Stat("RocketRadius", 14.f) * 100.f, T.Stat("RocketDamage"), 0.f);
			R.Fx()->Burst(Target, 80, 2.2f, Flame, Gold, 3.f); R.Fx()->Ring(Target, T.Stat("RocketRadius", 14.f) * 100.f, Flame, 0.6f);
			R.Noise("PhonyBlast", Target, 1.5f);
			if (R.Car()) R.Car()->Shake(0.7f);
		}
		if (Trip >= Lands + 0.4f) { if (Mark) Mark->SetVisibility(false); if (Shade) Shade->SetVisibility(false); }
		T.SetBlock(0.f);
		if (Trip >= Home) { Trip = -1.f; Away = FVector::ZeroVector; T.SetBlock(340.f); Play("BlastArrive", 1.f, 0.f); }
	}

	int32 Lure = 0, ShotAt = INDEX_NONE, Prey = INDEX_NONE, Swings = 1;
	FVector ShotTo = FVector::ZeroVector, Away = FVector::ZeroVector, Target = FVector::ZeroVector;
	FVector2f Way = FVector2f(0, 1);
	float Poked = 0.f, ThrowIn = 0.f, Topple = -1.f, Trip = -1.f, Strength = 1.f, EyeYaw = 0.f, EyePitch = 0.f;
	double FlashAt = -10, NextRocket = 0;
	bool bHit = false;
	TArray<FTomato> Tomatoes;
	UStaticMeshComponent* Mark = nullptr;
	UStaticMeshComponent* Shade = nullptr;
};

TSharedPtr<FTowerAct> MakePhony(ATowerActor& Tower) { return MakeShared<FPhonyAct>(Tower); }
