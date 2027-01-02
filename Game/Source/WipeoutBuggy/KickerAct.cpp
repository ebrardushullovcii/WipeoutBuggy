// Kicker, the ramp tower. Her kid shoots, she kicks, and you fly off her ramp. Follows RampTower in sim/more-towers.mjs.
#include "KickerAct.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Flame(1.f, 0.13f, 0.005f), Sun(1.f, 0.42f, 0.03f), Shell(0.33f, 0.16f, 0.06f), Milk(0.96f, 0.93f, 0.85f);
	const FName Digits[] = { "KK_Card_00", "KK_Card_01", "KK_Card_02", "KK_Card_03", "KK_Card_04", "KK_Card_05", "KK_Card_06", "KK_Card_07", "KK_Card_08", "KK_Card_09", "KK_Card_10" };
	const FName Buggies[] = { "S5_Buggy_L", "S5_Buggy_R", "S5_Buggy_Tail" };
	/** Her ramp in cm: half its length and half the width between the sneakers. */
	constexpr float Half = 700.f, Deck = 350.f;
}

class FKickerAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void Begin() override
	{
		Girth = 830.f; // nobody stands in her ramp
		// The small posts of linked squares would stand in the way of the ramp.
		for (TActorIterator<AActor> It(R.GetWorld()); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* M : All)
			{
				const FString Name = M->GetStaticMesh() ? M->GetStaticMesh()->GetName() : FString();
				if (!Name.Contains(TEXT("Link_bollard")) && !Name.Contains(TEXT("Link_lamp"))) continue;
				for (int32 i = 0; i < M->GetInstanceCount(); ++i)
				{
					FTransform At;
					if (!M->GetInstanceTransform(i, At, true) || At.GetScale3D().IsNearlyZero(0.01) || FVector::Dist2D(At.GetLocation(), T.GetActorLocation()) > 950.) continue;
					Posts.Add({ M, i, At });
					M->UpdateInstanceTransform(i, FTransform(At.GetRotation(), At.GetLocation() - FVector(0, 0, 400), FVector(0.001)), true, true, true);
				}
			}
		}
		if (Posts.Num() && IsValid(C)) C->MarkWorldStaticDirty();
	}

	virtual void End() override
	{
		const bool bHadPosts = Posts.Num() > 0;
		for (const FPost& P : Posts) if (UInstancedStaticMeshComponent* M = P.Mesh.Get()) M->UpdateInstanceTransform(P.Index, P.Was, true, true, true);
		Posts.Reset();
		if (bHadPosts && IsValid(C)) C->MarkWorldStaticDirty();
	}

	virtual void TiersChanged() override
	{
		Loop("idle");
		T.SetSolid("KK_Col_Ramp", A < 1); T.SetSolid("S1_Col_Ramp", A >= 1);
		for (const TCHAR* N : { TEXT("KK_Col_Guide_L"), TEXT("KK_Col_Guide_R"), TEXT("KK_Col_Leg_R"), TEXT("KK_Col_Body"), TEXT("KK_Col_Tail") }) T.SetSolid(N, true);
		T.SetSolid("KK_Col_Leg_L", B < 3);
		bOpen = false;
	}

	virtual void KnockedOut(bool bOut) override
	{
		if (bOut) { StopMove("shoot"); StopMove("kick"); StopMove("one_two"); }
		Play("knocked_out", bOut ? 1.f : -1.4f);
		if (bOut) R.Noise2D("KickerOut");
		bFlying = false; Guide = 0.f;
	}

	// ---------------------------------------------------------------- the ramp

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const FBuggyState& S = Car.GetState();
		const FVector At = T.GetActorQuat().UnrotateVector(Car.GetActorLocation() - T.GetActorLocation()), V = T.GetActorQuat().UnrotateVector(S.Velocity);
		const float Speed = V.Size2D();
		Guide = 0.f;
		const ATowerActor* MergedWhole = MergedTowers::Whole(R, T);
		const float RampScale = MergedWhole && MergedWhole->Character() ? static_cast<const FMergedAct*>(MergedWhole->Character())->Merge.Ramp : 1.f;
		// Coming at the ramp roughly right: the car is led to the middle. Steering hard still wins.
		const float Far = T.Stat("RampReach", 20.f) * 100.f + 600.f * RampScale;
		const float Way = At.Y > 0.f ? -1.f : 1.f, In = V.Y * Way, Left = FMath::Abs(At.Y);
		if (S.GroundedWheels > 1 && Left > 150.f && Left < Far && In > 500.f && FMath::Abs(V.X) < In * 0.6f)
		{
			const float Hits = At.X + V.X / In * FMath::Max(Left - Half * RampScale, 0.f); // where it would cross the front of the ramp
			if (FMath::Abs(Hits) < 480.f * RampScale)
			{
				if (T.Every("coach", 8.f)) R.Noise("KickerCoach", T.GetActorLocation() + FVector(0, 0, 900));
				// Aim at a point behind the ramp's front, so the car also straightens out.
				const float Want = FMath::RadiansToDegrees(FMath::Atan2(Way * FMath::Max(Left - 100.f, 500.f), -At.X)), Is = FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X));
				const float Off = FMath::FindDeltaAngleDegrees(Is, Want);
				const float Fade = FMath::Clamp((Far - Left) / 900.f, 0.f, 1.f);
				Guide = FMath::Clamp(Off * 3.2f, -48.f, 48.f) * Fade * FKicker::Aim / 100.f;
			}
		}

		const bool bOver = FMath::Abs(At.X) < (Deck + 220.f) * RampScale && Left < (Half + 60.f) * RampScale;
		// Nothing but this jump gets a car up to her belly, and nobody should bump their head there. On a bigger merged ramp KK_Col_Body stays off.
		const bool bUnder = RampScale > 1.f || bOver || (bFlying && FMath::Abs(At.X) < 700. * RampScale && Left < 900.f * RampScale);
		if (bUnder != bOpen) { bOpen = bUnder; T.SetSolid("KK_Col_Body", !bOpen); }
		// The camera follows between her legs instead of through her.
		const FVector Eye = T.GetActorQuat().UnrotateVector(Car.CameraSpot() - T.GetActorLocation());
		if (FMath::Abs(Eye.X) < 520. * RampScale && FMath::Abs(Eye.Y) < 1500. * RampScale) Car.KeepCameraBelow(T.GetActorLocation().Z + 600.f * RampScale + FMath::Max(FMath::Abs(float(Eye.Y)) - 420.f * RampScale, 0.f) * 1.1f);
		if (S.GroundedWheels > 0)
		{
			OnRamp = bOver && At.Z > 95.f ? 0.25f : FMath::Max(OnRamp - Dt, 0.f);
			if (bFlying && (Aloft += Dt) > 0.4f) bFlying = false; // landed without anyone telling
			return;
		}
		Aloft = 0.f;
		if (OnRamp > 0.f && !bFlying && Speed > 600.f && S.Velocity.Z > 60.f) TakeOff(Car);
		OnRamp = 0.f;
		if (bFlying) Fly(Dt, Car);
	}

	/** Perfect Ten throws so high that a bit less gravity keeps the car below her chin. */
	virtual float CarGravity() const override
	{
		if (!bFlying) return 1.f;
		return (A >= 6 ? 0.78f : 1.f) * 100.f / FMath::Max(FKicker::Hang, 25.f);
	}

	virtual FString CarLanded(const FBuggyLanding& L, int32 Flips) override
	{
		if (!bFlying) return FString();
		bFlying = false;
		if (L.AirTime < 0.7f) return FString();
		const double Now = C->Clock();
		FlipsNow = L.bClean ? Flips : 0;
		if (!L.bClean)
		{
			FKicker::Score = 0;
			Play("cover_eyes"); R.Noise("KickerOuch", T.GetActorLocation(), 1.3f);
			return FString();
		}
		const int32 Score = FMath::Clamp(FMath::RoundToInt(2.5f + FMath::Min(L.AirTime, 3.2f) + Flips * 2.3f), 1, 10);
		FKicker::Score = Card = Score;
		Play("score");
		FKicker::Flips = Flips;
		if (Score >= 10) R.Noise2D("KickerTen"); else if (Flips) R.Noise2D("KickerScore");
		if (Score >= 10) R.Fx()->Confetti(T.GetActorLocation() + FVector(0, 0, 1700), 70);
		if (Flips && T.Stat("TrickFireRate") > 0.f) { Hot = FMath::Min(T.Stat("TrickMost", 4.f), (float)Flips) * T.Stat("TrickFireRate"); HotUntil = Now + T.Stat("TrickSeconds", 8.f); T.Cooldown = FMath::Min(T.Cooldown, 0.15f); }
		if (const float Damage = T.Stat("LandDamage"); Damage > 0.f && bRewarded) FireLanding(Damage);
		if (const ATowerActor* Whole = MergedTowers::Whole(R, T); Whole && Whole->Info->Name == "GoodCoachBadCoach") return FString(); // there they hold up a score together
		return FString::Printf(TEXT(". Kicker: %d of 10%s"), Score, Now < HotUntil && Flips ? TEXT(", her kid shoots faster") : TEXT(""));
	}

	// ---------------------------------------------------------------- fighting

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		const double Now = C->Clock();
		MoveNuts(Dt); MoveBowls(Dt); MoveStunts(Dt);
		if (Now < HotUntil)
		{
			// Hot from your flips: the slingshot smokes and sparkles.
			T.Cooldown -= Dt * T.Rate * Hot;
			if (FMath::FRand() < Dt * (10.f + 22.f * Hot)) R.Fx()->Puff(Spot("KK_Kid_Head") + FMath::VRand() * 110., FMath::FRandRange(18.f, 40.f), FMath::FRand() < 0.5f ? Flame : Sun, 0.7f, 1.f, 1.3f, FVector(0, 0, 260));
		}
		if (const FSurfer* S = T.First(InRange)) { AimAt = S->Pos; bAim = true; } else bAim = false;

		// The kid's slingshot
		if (T.Cooldown <= 0.f && InRange.Num())
		{
			if (const FSurfer* S = T.First(InRange))
			{
				T.Cooldown = T.Stat("Interval", 1.3f);
				ShotAt = S->Id; ShotTo = S->Pos;
				R.Noise("KickerNut", T.GetActorLocation() + FVector(0, 0, 1000), 1.f, B >= 2 ? 0.8f : 1.f);
				Play("shoot", FMath::Max(1.f, (1.f + (Now < HotUntil ? Hot : 0.f)) * T.Rate / T.Cooldown));
			}
		}
		if (Playing("kick") >= 0.f || Playing("one_two") >= 0.f) return;
		TArray<FSurfer*> Ground = InRange.FilterByPredicate([](const FSurfer* S) { return !S->bDead && !S->Info->bFlies; });
		if (T.Stat("GoldenEvery") > 0.f && Ground.Num() > 3 && T.Every("golden", T.Stat("GoldenEvery") / T.Rate))
		{
			if (const FSurfer* S = T.Strongest(Ground)) { Kicks[0] = { S->Id, true }; Kicks[1] = {}; Play("kick", 0.62f); R.Noise("KickerGold", T.GetActorLocation()); }
			return;
		}
		Ground.RemoveAll([](const FSurfer* S) { return S->Info->bBoss; });
		if (T.Stat("KickEvery") > 0.f && Ground.Num() && T.Every("kick", T.Stat("KickEvery") / T.Rate))
		{
			const FSurfer* One = T.First(Ground);
			Kicks[0] = { One ? One->Id : INDEX_NONE, false }; Kicks[1] = {};
			if (T.Stat("KickCount", 1.f) > 1.5f)
			{
				const FSurfer* Two = T.Strongest(Ground);
				Kicks[1] = { Two ? Two->Id : INDEX_NONE, false };
				Play("one_two"); R.Noise("KickerOneTwo", T.GetActorLocation());
			}
			else { Play("kick"); R.Noise("KickerKick", T.GetActorLocation()); }
		}
	}

	virtual void OnEvent(FName Move, FName Event) override
	{
		if (T.IsKnockedOut()) return;
		if (Event == "fire") Fire();
		else if (Event == "hit" || Event == "hit_left") Kick(0);
		else if (Event == "hit_right") Kick(1);
	}

protected:
	virtual void Shape(float Dt) override
	{
		const double Now = C->Clock();
		const ABuggyPawn* Car = R.Car();
		const bool bOut = T.IsKnockedOut();
		// She follows the car when it's close, otherwise whoever comes down the road.
		const bool bCar = Car && FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) < 9000.;
		const FVector See = bCar ? Car->GetActorLocation() : bAim ? AimAt : T.GetActorTransform().TransformPosition(FVector(0, 3000, 300));
		float Yaw, Pitch;
		Look("KK_Head", See, Yaw, Pitch);
		HeadYaw = FMath::FInterpTo(HeadYaw, bOut ? 0.f : FMath::Clamp(FMath::Abs(Yaw) > 130.f ? 0.f : Yaw, -40.f, 40.f), Dt, 5.f);
		if (Playing("cover_eyes") < 0.f) Turn("KK_Head", Gaze(HeadYaw, 0.f));
		const float Side = FMath::Clamp(Yaw - HeadYaw, -28.f, 28.f);
		for (const TCHAR* E : { TEXT("KK_Eye_L"), TEXT("KK_Eye_R") }) Turn(E, Gaze(bOut ? 0.f : Side, FMath::Clamp(Pitch, -28.f, 20.f)));
		EarYaw = FMath::FInterpTo(EarYaw, bOut ? 0.f : FMath::Clamp(Yaw * 0.5f, -50.f, 50.f), Dt, 7.f);
		static const FVector EarL = FVector(0.6223, -0.0657, 0.78).GetSafeNormal(), EarR = FVector(-0.6223, -0.0657, 0.78).GetSafeNormal();
		Turn("KK_Ear_L", FQuat(EarL, FMath::DegreesToRadians(EarYaw))); Turn("KK_Ear_R", FQuat(EarR, FMath::DegreesToRadians(EarYaw)));
		if (bAim && !bOut)
		{
			const float Most = B >= 2 ? 10.f : 35.f;
			Look("KK_Kid", AimAt, Yaw, Pitch);
			KidYaw = FMath::FInterpTo(KidYaw, FMath::Clamp(Yaw, -Most, Most), Dt, 8.f);
		}
		Turn("KK_Kid", Gaze(KidYaw, 0.f));

		// The card for the jury, only while she holds it up
		if (const float At = Playing("score"); At >= 0.22f && At < 2.1f) { Show("KK_Card", true); Show(Digits[FMath::Clamp(Card, 0, 10)], true); }
		if (Playing("shoot") >= 0.1f && Playing("shoot") < 0.62f) { Show("KK_Coconut", false); Show("K2_Coconut", false); }
		// Arrows on springs wobble after a jump, flames are never still.
		Bounce = FMath::Max(Bounce - Dt * 1.4f, 0.f);
		for (const TCHAR* N : { TEXT("S1_Arrow_1"), TEXT("S1_Arrow_2"), TEXT("S1_Arrow_3"), TEXT("S1_Arrow_4") }) if (const int32 I = Piece(N); I != INDEX_NONE) Pose[I].SetScale3D(FVector(1, 1, 1.f + 0.3f * Bounce * FMath::Sin(Bounce * 26.f)));
		for (const TCHAR* N : { TEXT("S3_FX_Flames"), TEXT("S6_FX_Flames"), TEXT("K6_FX_Flame") }) if (const int32 I = Piece(N); I != INDEX_NONE) Pose[I].SetScale3D(FVector(1.f + 0.015f * FMath::Sin(Now * 17.0), 1.f, 1.f + 0.03f * FMath::Sin(Now * 23.0)));
		if (const int32 I = Piece("S6_Ten"); I != INDEX_NONE) Pose[I].SetRotation(FQuat(FVector::UpVector, FMath::Sin(Now * 1.3) * 0.35));
		if (Stunts.Num()) for (const FName N : Buggies) Show(N, false);

		Stretch(0, B >= 6 ? FName("K6_Boot") : FName("K3_Shoe_L"), "K3_Spring_L", "K3_Thigh_L", FMath::Max(Playing("kick"), Playing("one_two")), 0.34f);
		Stretch(1, "K4_Shoe_R", "K4_Spring_R", "K4_Thigh_R", Playing("one_two"), 0.6f);
	}

private:
	struct FPost { TWeakObjectPtr<UInstancedStaticMeshComponent> Mesh; int32 Index; FTransform Was; };
	struct FNut { UStaticMeshComponent* Mesh; FVector From, To; float Time, Flight; int32 Id; bool bOn; };
	struct FBowl { int32 Road; float From, Length, Off, Width, Damage, Time, Flight, At; bool bGold; TSet<int32> Done; };
	struct FStunt { UStaticMeshComponent* Mesh; FVector From, To; float Time, Flight; int32 Flips; };
	struct FKick { int32 Id = INDEX_NONE; bool bGold = false; FVector To = FVector::ZeroVector; };

	FSurfer* Find(int32 Id) const { return C->Find(Id); }

	// ---- the jump

	void TakeOff(ABuggyPawn& Car)
	{
		bFlying = true; ++FKicker::Jumps; AirClock = 0.f; NextGawk = 0.f; bRewarded = T.Every("ramp", T.Stat("RampEvery", 6.f));
		const FVector V = Car.GetState().Velocity;
		// The springs of a car get squeezed on the way up and throw it anywhere between a hop and a moon shot, different for every car.
		// So the take-off is set to what the numbers promise: RampAir seconds at full speed, which is about 16 m/s up here because climbing costs some, and shorter when slower.
		const float Pace = FMath::Clamp(V.Size2D() / 1600.f, 0.6f, 1.f), Gravity = 981.f * CarGravity() * Car.MapGravity() * FKicker::Hang / 100.f, Seconds = T.Stat("RampAir", 1.7f) * Pace;
		const float Up = (Gravity * Seconds * 0.5f - 150.f / Seconds) * FKicker::Throw / 100.f; // the crest is about 1.5 m above where it lands
		Car.Hop(Up - V.Z);
		if (A >= 1) Bounce = 1.f;
		R.Noise("KickerLaunch", Car.GetActorLocation(), 1.f, A >= 1 ? 0.92f : 1.f);
		Car.Shake(0.25f);
		if (A >= 3)
		{
			R.Fx()->Burst(Car.GetActorLocation(), 34, 1.2f, Flame, Sun, 1.1f, 300.f);
			R.Noise("KickerHoop", Car.GetActorLocation());
		}
		if (A >= 4) R.Noise("KickerOoh", Car.GetActorLocation(), 1.3f);
		// Kites that hang in the way come down.
		C->Near(FVector2f(Car.GetActorLocation().X, Car.GetActorLocation().Y), 700.f, [&](FSurfer& S) { if (S.Info->bFlies) C->Ground(S, 4.f); });
		if (bRewarded) SendStunts(Car);
	}

	void Fly(float Dt, ABuggyPawn& Car)
	{
		AirClock += Dt;
		const FVector At = Car.GetActorLocation();
		if (A >= 3)
		{
			TrailDebt += Dt * 190.f;
			for (; TrailDebt >= 1.f; TrailDebt -= 1.f) 
			{
				// Spread over the way since the last frame, so a fast car leaves no gaps.
				const float Back = FMath::FRand();
				R.Fx()->Puff(At - Car.GetState().Velocity * Dt * Back + FMath::VRand() * 62. - FVector(0, 0, 30), FMath::FRandRange(14.f, 46.f), FMath::FRand() < 0.35f ? Sun : Flame, FMath::FRandRange(0.18f, 0.5f), 1.f, 1.2f, FVector(0, 0, 190));
			}
		}
		if (const float Far = T.Stat("GawkRadius") * 100.f; Far > 0.f && AirClock >= NextGawk)
		{
			// Everyone below stops and stares, facing the car.
			NextGawk = AirClock + 0.25f;
			const double Now = C->Clock();
			for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Far))
			{
				if (!C->CanStop(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held) continue;
				C->Stop(*S, T.Stat("GawkSeconds"), false, T.Index);
				S->StopClip = ESurferClip::Cheer;
				S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(At.Y - S->Pos.Y, At.X - S->Pos.X));
			}
		}
	}

	float Times() const { return 1.f + FlipsNow * T.Stat("TenPerFlip"); }

	void Blast(const FVector& At, float Radius, float Damage)
	{
		for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Radius))
		{
			if (C->InAir(*S)) continue;
			const FVector2f Out = (S->Flat() - FVector2f(At.X, At.Y)).GetSafeNormal();
			S->Kick = FVector(Out.X * 620.f, Out.Y * 620.f, 760.f);
			if (const float Burn = T.Stat("LandBurnShare"); Burn > 0.f) Ignite(*S, Damage * Burn, 3.f);
			C->Hurt(*S, Damage, Me());
			if (!S->bDead) { S->Kick = FVector::ZeroVector; if (Light(*S)) C->KnockDown(*S, FVector(Out.X * 420.f, Out.Y * 420.f, 520.f)); }
		}
		const float Big = Radius / 900.f;
		R.Fx()->Ring(At, Radius, Flame, 0.5f); R.Fx()->Ring(At, Radius * 0.7f, Sun, 0.35f);
		R.Fx()->Burst(At, FMath::RoundToInt(46 * Big), 1.35f * Big, Flame, Sun, 1.1f);
	}

	void FireLanding(float Damage)
	{
		const FVector At = R.Car()->GetActorLocation() - FVector(0, 0, 60);
		Blast(At, T.Stat("LandRadius", 9.f) * 100.f * (1.f + 0.12f * FlipsNow * (T.Stat("TenPerFlip") > 0.f)), Damage * Times());
		R.Car()->Shake(0.8f);
		R.Noise("KickerLand", At, FMath::Pow(10.f, (T.Stat("TenPerFlip") > 0.f ? FMath::Min(FlipsNow, 5) : 0) / 20.f));
	}

	/** Three buggies jump with you and come down on other crowds. */
	void SendStunts(ABuggyPawn& Car)
	{
		const int32 N = FMath::RoundToInt(T.Stat("StuntCars"));
		TArray<FVector> Taken;
		for (int32 i = 0; i < N && i < 3; ++i)
		{
			FVector To;
			if (!Cluster(FVector2f(Car.GetActorLocation().X, Car.GetActorLocation().Y), 7000.f, T.Stat("LandRadius", 9.f) * 100.f, 8, To, Taken)) break;
			Taken.Add(To);
			UStaticMeshComponent*& M = StuntMesh[i];
			if (!M) M = Copy(Buggies[i]);
			if (!i) R.Noise("KickerTeam", Car.GetActorLocation());
			if (M) M->SetVisibility(true);
			// One on each side and one ahead, so none of them starts in front of the camera.
			const FVector Beside = i < 2 ? Car.GetActorRightVector() * (i ? 520. : -520.) + Car.GetActorForwardVector() * 250. : Car.GetActorForwardVector() * 1100.;
			Stunts.Add({ M, Car.GetActorLocation() + FVector(Beside.X, Beside.Y, 60), To, 0.f, 1.7f + 0.3f * i, 1 + i % 2 });
		}
	}

	void MoveStunts(float Dt)
	{
		for (FStunt& S : Stunts)
		{
			S.Time += Dt;
			const float Q = FMath::Min(S.Time / S.Flight, 1.f);
			const FVector D = S.To - S.From;
			const FVector At = FMath::Lerp(S.From, S.To, Q) + FVector(0, 0, FMath::Sin(Q * PI) * FMath::Clamp(D.Size2D() * 0.35, 700., 1700.));
			// The model faces +Y.
			if (S.Mesh) S.Mesh->SetWorldTransform(FTransform(FQuat(FVector::UpVector, FMath::Atan2(D.Y, D.X) - HALF_PI) * FQuat(FVector::ForwardVector, FMath::Lerp(0.5f, -0.5f, Q) - Q * S.Flips * 2.f * PI), At, FVector(1.15f * FMath::Clamp(S.Time * 5.f, 0.2f, 1.f))));
			if (FMath::FRand() < Dt * 40.f) R.Fx()->Puff(At, 40.f, Flame, 0.45f, 1.f, 1.1f);
			if (Q < 1.f) continue;
			if (S.Mesh) S.Mesh->SetVisibility(false);
			Blast(S.To, T.Stat("LandRadius", 9.f) * 100.f, T.Stat("LandDamage") * Times() * 0.7f);
			R.Noise("KickerLand", S.To);
		}
		Stunts.RemoveAll([](const FStunt& S) { return S.Time >= S.Flight; });
	}

	// ---- coconuts

	void Fire()
	{
		if (const FSurfer* S = Find(ShotAt)) ShotTo = S->Pos;
		const FName Part = B >= 2 ? "K2_Coconut" : "KK_Coconut";
		FNut* N = Nuts.FindByPredicate([](const FNut& X) { return !X.bOn; });
		if (!N) { N = &Nuts.AddDefaulted_GetRef(); N->Mesh = Copy(Part); }
		// A coconut without its model still flies and hits. It used to be dropped, and with it all of the tower's damage wherever the art isn't loaded.
		if (const int32 PieceIdx = Piece(Part); N->Mesh && PieceIdx != INDEX_NONE && T.Pieces[PieceIdx].Mesh) N->Mesh->SetStaticMesh(T.Pieces[PieceIdx].Mesh.Get());
		N->From = Spot(Part); N->To = ShotTo; N->Time = 0.f; N->Id = ShotAt; N->bOn = true;
		N->Flight = FMath::Clamp(FVector::Dist(T.GetActorLocation() + FVector(0, 0, 900.f), N->To) / 5200.f, 0.18f, 0.8f);
		if (N->Mesh) N->Mesh->SetVisibility(true);
	}

	void MoveNuts(float Dt)
	{
		for (int32 i = 0; i < Nuts.Num(); ++i)
		{
			FNut& N = Nuts[i];
			if (!N.bOn) continue;
			N.Time += Dt;
			if (const FSurfer* S = Find(N.Id)) N.To = S->Pos + FVector(0, 0, 60);
			const float Q = FMath::Min(N.Time / N.Flight, 1.f);
			if (N.Mesh) N.Mesh->SetWorldLocationAndRotation(FMath::Lerp(N.From, N.To, Q) + FVector(0, 0, FMath::Sin(Q * PI) * 170.f), FQuat(FVector(0.8, 0.6, 0), N.Time * 17.f));
			if (Q < 1.f) continue;
			N.bOn = false; if (N.Mesh) N.Mesh->SetVisibility(false);
			const FVector At = N.To;
			for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), T.Stat("SplashRadius", 3.5f) * 100.f)) C->Hurt(*S, T.Stat("Damage"), Me());
			R.Fx()->Burst(At, B >= 2 ? 18 : 11, B >= 2 ? 0.8f : 0.55f, Shell, Milk, 0.2f);
			R.Noise("KickerNutLand", At, 0.8f);
		}
	}

	// ---- kicks

	void Kick(int32 Foot)
	{
		FKick& K = Kicks[Foot];
		FSurfer* S = Find(K.Id);
		if (!S)
		{
			// Beaten while she took aim: take the next one.
			TArray<FSurfer*> Near = C->Gather(FVector2f(T.GetActorLocation().X, T.GetActorLocation().Y), T.Range());
			Near.RemoveAll([&](const FSurfer* X) { return X->Info->bFlies || (X->Info->bBoss && !K.bGold); });
			S = K.bGold ? T.Strongest(Near) : T.First(Near);
		}
		if (!S) return;
		K.To = S->Pos + FVector(0, 0, 90);
		const float Heavy = Light(*S) ? 1.f : 1.f + T.Stat("KickHeavy");
		const float Damage = (K.bGold ? T.Stat("GoldenDamage") : T.Stat("KickDamage")) * Heavy;
		const float Length = K.bGold ? 999.f : T.Stat("KickLength", 28.f), Back = C->IsOffRoad(*S) ? FMath::Min(Length, 60.f) : FMath::Min3(Length, 60.f, S->Along);
		FBowl W{ S->Road, S->Along, FMath::Min(Length, S->Along), S->Off, (K.bGold ? T.Stat("GoldenWidth") : T.Stat("KickWidth")) * 100.f, Damage, 0.f, 0.f, S->Along, K.bGold };
		W.Flight = FMath::Max(W.Length / (K.bGold ? 62.f : 38.f), 0.15f);
		W.Done.Add(S->Id);
		// Through the air, and down again exactly that far back on the road.
		const FVector2f To = C->BackFrom(*S, Back);
		const float Air = FMath::Clamp(0.6f + Back * 0.012f, 0.65f, 1.35f);
		const FVector Throw((To.X - S->Pos.X) / Air, (To.Y - S->Pos.Y) / Air, 0.5f * 1500.f * Air);
		S->Kick = Throw;
		const FVector Hit = S->Pos;
		const bool bRolls = !C->IsOffRoad(*S); // surfers only bowl over others along a road
		C->Hurt(*S, Damage, Me());
		if (!S->bDead)
		{
			S->Kick = FVector::ZeroVector;
			if (!S->Info->bBoss && (Light(*S) || T.Stat("KickHeavy") > 0.f)) { C->SetBack(*S, Back); C->KnockDown(*S, Throw); S->HeldBy = T.Index; S->HeldUntil = C->Clock() + 3.0; }
		}
		if (bRolls) Bowls.Add(MoveTemp(W));
		R.Fx()->Ring(Hit, K.bGold ? 900.f : 420.f, K.bGold ? Sun : Milk, 0.35f);
		R.Fx()->Burst(Hit + FVector(0, 0, 60), K.bGold ? 60 : 16, K.bGold ? 1.6f : 0.8f, K.bGold ? Sun : Milk, K.bGold ? Flame : Sun, K.bGold ? 1.3f : 0.4f);
		if (K.bGold && R.Car()) R.Car()->Shake(FMath::Clamp(1.f - FVector::Dist(R.Car()->GetActorLocation(), Hit) / 6000.f, 0.f, 0.6f));
	}

	void MoveBowls(float Dt)
	{
		for (FBowl& W : Bowls)
		{
			W.Time += Dt;
			const float Was = W.At;
			W.At = W.From - W.Length * FMath::Min(W.Time / W.Flight, 1.f);
			const FRoad& Road = R.Map().Roads[W.Road];
			C->OnRoad(W.Road, W.At, Was + 1.f, [&](FSurfer& S)
			{
				if (S.Info->bFlies || FMath::Abs(S.Off - W.Off) > W.Width * 0.5f + 60.f || W.Done.Contains(S.Id) || FVector2f::Distance(S.Flat(), Road.At(S.Along)) > 900.f) return;
				W.Done.Add(S.Id);
				const FVector2f F = -Road.Forward(S.Along), Side = FVector2f(-F.Y, F.X) * (S.Off >= W.Off ? 1.f : -1.f) * (FVector2f::DotProduct(FVector2f(-F.Y, F.X), Road.At(S.Along, 100.f) - Road.At(S.Along)) > 0.f ? 1.f : -1.f);
				const FVector Fall(F.X * 380.f + Side.X * 340.f, F.Y * 380.f + Side.Y * 340.f, 470.f);
				S.Kick = Fall * 1.4;
				C->Stop(S, 0.6f, false, T.Index);
				C->Hurt(S, W.Damage, Me());
				if (!S.bDead) { S.Kick = FVector::ZeroVector; if (Light(S)) C->KnockDown(S, Fall); }
			});
			const FVector2f P = Road.At(FMath::Max(W.At, 0.f), W.Off);
			const FVector At(P.X, P.Y, C->RoadGround(W.Road, FMath::Max(W.At, 0.f), W.Off) + 110.f);
			for (int32 k = 0; k < (W.bGold ? 4 : 1); ++k) R.Fx()->Puff(At + FMath::VRand() * (W.bGold ? 130. : 50.), W.bGold ? 95.f : 48.f, W.bGold ? Sun : Milk, 0.5f, W.bGold ? 1.f : 0.7f, W.bGold ? 1.3f : 0.2f, FVector(0, 0, 120));
		}
		Bowls.RemoveAll([](const FBowl& W) { return W.Time >= W.Flight; });
	}

	/** The spring shoots the shoe all the way to whoever gets kicked, if she can see them. Time is into the move, Hit when the shoe arrives. */
	void Stretch(int32 Foot, FName Shoe, FName Spring, FName Thigh, float Time, float Hit)
	{
		const int32 I = Piece(Shoe), S = Piece(Spring), L = Piece(Thigh);
		if (Time < 0.f || I == INDEX_NONE || !Shown[I] || S == INDEX_NONE || L == INDEX_NONE) return;
		if (const FSurfer* X = Find(Kicks[Foot].Id); X && Time < Hit) Kicks[Foot].To = X->Pos + FVector(0, 0, 90);
		if (Kicks[Foot].To.IsZero() || Kicks[Foot].Id == INDEX_NONE) return;
		const float Out = FMath::Clamp((Time - Hit + 0.11f) / 0.11f, 0.f, 1.f), Home = FMath::Clamp((Time - Hit - 0.07f) / 0.26f, 0.f, 1.f);
		const float Q = Out * Out * (1.f - FMath::SmoothStep(0.f, 1.f, Home)) * FKicker::Reach / 100.f;
		if (Q <= 0.f) return;
		const FVector To = T.GetActorTransform().InverseTransformPosition(Kicks[Foot].To);
		if (To.Y < 0.25 * FMath::Abs(To.X)) return; // not through her own legs
		const FVector Mine = Pose[L].InverseTransformPosition(To);
		const FVector At = FMath::Lerp(Pose[I].GetTranslation(), Mine, Q), From = Pose[S].GetTranslation(), D = At - From;
		const float Usual = FMath::Max((float)(T.Pieces[I].Pivot - T.Pieces[S].Pivot).Size(), 1.f);
		Pose[I].SetTranslation(At);
		Pose[S].SetRotation(FQuat::FindBetweenVectors(FVector::UpVector, D));
		Pose[S].SetScale3D(FVector(1, 1, D.Size() / Usual));
	}

	TArray<FPost> Posts;
	TArray<FNut> Nuts;
	TArray<FBowl> Bowls;
	TArray<FStunt> Stunts;
	UStaticMeshComponent* StuntMesh[3] = {};
	FKick Kicks[2];
	FVector AimAt = FVector::ZeroVector, ShotTo = FVector::ZeroVector;
	int32 ShotAt = INDEX_NONE, Card = 6, FlipsNow = 0;
	double HotUntil = 0;
	float Hot = 0.f, OnRamp = 0.f, Aloft = 0.f, AirClock = 0.f, NextGawk = 0.f, TrailDebt = 0.f, Bounce = 0.f;
	float HeadYaw = 0.f, EarYaw = 0.f, KidYaw = 0.f;
	bool bFlying = false, bRewarded = false, bAim = false, bOpen = false;
};

TSharedPtr<FTowerAct> MakeKicker(ATowerActor& Tower) { return MakeShared<FKickerAct>(Tower); }
