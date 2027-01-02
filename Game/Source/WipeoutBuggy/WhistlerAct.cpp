// Whistler, the lifeguard post. A walrus with a whistle, and vain sea lions who stand in the way, carry surfers off, hitch rides and patch things up. Follows LifeguardPost in sim/more-towers.mjs.
#include "WhistlerAct.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Red(0.85f, 0.05f, 0.03f), Cream(1.f, 0.86f, 0.62f), Teal(0.05f, 0.6f, 0.58f), Rope(0.75f, 0.6f, 0.35f);
	/** Frames of the lifeguards' moves, 30 a second: the belly lands, he is up again, the surfer is off the ground and on the shoulder, the throw lets go. */
	constexpr float Fps = 30.f, Lands = 13.f / Fps, Up = 41.f / Fps, Off1 = 13.f / Fps, On1 = 23.f / Fps, GrabLong = 32.f / Fps, Lets = 24.f / Fps, Dusts = 57.f / Fps;
	/** The same for The Big Hunk with his arms full, and for his wrestling. */
	constexpr float On7 = 27.f / Fps, ScoopLong = 44.f / Fps, Lets7 = 26.f / Fps, Toss7 = 66.f / Fps, Grips = 18.f / Fps, Slips = 108.f / Fps, WrestleLong = 126.f / Fps;
	/** With a crowd carrier overhead, from art/big-enemy-moves/moves.json. He runs one whole round of CarryRun_Carrier, because only its end fits the throw. Bosses need until WrestledLong to find their feet again. */
	constexpr float GrabBig = 48.f / Fps, CarryBig = 72.f / Fps, DustsBig = 96.f / Fps, WrestledLong = 150.f / Fps;
	/** How far in front of him the crowd carrier stands before that, in cm. */
	constexpr float StandsBefore = 215.f;
	/** The Big Hunk starts this much further away from the two bosses who stand close to him, and is there by this second. */
	constexpr float SlidesIn = 200.f, SlidesFor = 12.f / Fps, Tight = 500.f;
	/** From the tower to 3 m above the road, and how long they run with a surfer. */
	constexpr float Leap = 0.6f, CarryLong = 0.9f;
	/** Whoever they hold is hurt this often. */
	constexpr float Beat = 0.25f;
	/** The helicopter sets the car down this long after it is wrecked, as the sound does, and lifts it so high in cm. */
	constexpr float Hoist = 3.6f, HoistHigh = 700.f;
	constexpr float HoistPull = 8.f * HoistHigh / (Hoist * Hoist);
	/** How heavy a boss is. Only The Big Hunk can hold that much. */
	constexpr float BossWeight = 12.f;
	/** Around the middle of the life ring, along the way it looks in the art, and its outer edge in cm. */
	const FVector RingAxis = FVector(0.45, 1., 0.15).GetSafeNormal();
	constexpr float RingWide = 118.f;

	FVector2f Flat(const FVector& P) { return FVector2f(P.X, P.Y); }
	float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	float YawTo(const FVector& From, const FVector& To) { return YawOf(Flat(To - From)); }
	FVector Way(float Yaw) { return FRotator(0, Yaw, 0).Vector(); }
	/** Metres in the art's own axes to cm in ours. */
	FVector Art3(double X, double Y, double Z) { return FVector(X, -Y, Z) * 100.; }
	/** Only weight matters, not health. A normal surfer weighs 1, tower breakers and crowd carriers 3. */
	float Weight(const FSurfer& S) { return S.Info->bBoss ? BossWeight : S.Info->PushTaken >= 0.8f ? 1.f : 3.f; }
	/** Where the seven surfers in The Big Hunk's arms are, from carry.json. */
	/** Where the middle of the crowd carrier is when he lets go. */
	const FVector Released = Art3(-0.1, -1.342, 2.839);
	const FVector Armful[] = { Art3(-1.203, -1.626, 3.161), Art3(-0.334, -1.871, 2.978), Art3(0.545, -1.841, 3.029), Art3(1.416, -1.576, 3.167), Art3(-0.817, -1.596, 4.143), Art3(0.125, -1.708, 4.316), Art3(1.063, -1.529, 4.124) };
}

class FWhistlerAct;
/** Every lifeguard post that stands. */
static TArray<FWhistlerAct*> Posts;
/** Whose lifeguards sit on the car. Only one tower at a time. */
static const FWhistlerAct* Taxi = nullptr;

class FWhistlerAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void Begin() override { Posts.AddUnique(this); HeliAt = Home(); }

	virtual void End() override
	{
		Posts.Remove(this);
		if (Taxi == this) Taxi = nullptr;
		if (IsValid(C)) for (FGuard& G : Crew) Free(G);
		Crew.Reset();
	}

	virtual void TiersChanged() override
	{
		// The way through stays open, everything beside it is solid.
		T.SetBlock(0.f);
		for (const TCHAR* N : { TEXT("LP_Col_Side_L"), TEXT("LP_Col_Side_R"), TEXT("LP_Col_Body") }) T.SetSolid(N, true);
		for (const TCHAR* N : { TEXT("P6_Col_Tail_L"), TEXT("P6_Col_Tail_R") }) T.SetSolid(N, A >= 6);
		Girth = 600.f;
		Loop(A >= 6 ? FName("flex") : A >= 3 ? FName("lift") : FName("idle"));
	}

	virtual void KnockedOut(bool bOut) override
	{
		if (!bOut) { Play("knocked_out", -1.f); return; }
		R.Noise2D("WhistlerOut");
		Play("knocked_out");
		// Nobody works without a whistle.
		for (FGuard& G : Crew) { Free(G); if (G.Duty != EDuty::Leave) Send(G, EDuty::Leave); }
		if (Taxi == this) Taxi = nullptr;
		HoistTime = -1.f;
	}

	// ---------------------------------------------------------------- the rest of the round

	const ARoundGame* Where() const { return &R; }
	bool Is(const ATowerActor& Tower) const { return &T == &Tower; }
	bool CanRescue() const { return !T.IsKnockedOut() && T.Stat("RescueWaves") > 0.f && R.Wave() >= NextRescue; }
	void Forget() { NextRescue = 0; }
	/** The wave from which he rescues again. */
	virtual float Savings() const override { return float(NextRescue); }
	virtual void PutBack(float Saved) override { NextRescue = FMath::RoundToInt(Saved); }

	/** Only what can't wait. The rest happens in the next step, because this can come from the middle of the crowd's loop. */
	void Fetch()
	{
		NextRescue = R.Wave() + FMath::RoundToInt(T.Stat("RescueWaves"));
		R.HealCar(R.CarMax());
		HoistTime = 0.f; bHoisted = false;
		++FWhistler::Rescues;
	}

	float Jacket(const ATowerActor& O) const
	{
		const float Share = T.Stat("AllyDamageTaken");
		return Share > 0.f && &O != &T && !T.IsKnockedOut() && FVector::Dist2D(O.GetActorLocation(), T.GetActorLocation()) <= T.Stat("AllyRadius") * 100.f ? Share : 1.f;
	}

	/** While the car hangs from the helicopter. */
	virtual float CarGravity() const override { return HoistTime > 0.f && bHoisted ? HoistPull / 981.f : 1.f; }

	/** Within 20 m: the robot arm patches the car up, and two lifeguards hop on. They jump off at the next crowd. */
	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		if (HoistTime >= 0.f) BringBack(Dt); // here and not in Think, because a rescue doesn't wait until he wakes up
		const FVector At = Car.GetActorLocation();
		const bool bOnGround = Car.GetState().GroundedWheels > 0;
		if (HoistTime < 0.f && FVector::Dist2D(At, T.GetActorLocation()) < 2000.)
		{
			if (const float Share = T.Stat("CarHealShare"); Share > 0.f && R.CarHealth() < R.CarMax() * 0.9f && T.Every("heal", T.Stat("CarHealEvery")))
			{
				R.HealCar(R.CarMax() * Share);
				Play("pit_stop"); R.Noise("WhistlerRepair", At);
				R.Fx()->Ring(At, 420.f, Teal, 0.5f); R.Fx()->Confetti(At + FVector(0, 0, 200), 10);
			}
			if (T.Stat("RideGuards") > 0.f && !Taxi && T.Every("ride", T.Stat("RideEvery"))) { Taxi = this; HopTime = 0.f; R.Noise("WhistlerTaxi", At); }
		}
		if (Taxi != this) return;
		HopTime += Dt;
		if (!bOnGround) return;
		TArray<FSurfer*> Close = C->Gather(Flat(At), 1200.f);
		Close.RemoveAll([this](const FSurfer* S) { return C->InAir(*S) || C->IsOffRoad(*S); }); // his lifeguards stand on roads
		if (Close.Num() <= 4) return;
		const FSurfer* Lead = Close[0];
		for (const FSurfer* S : Close) if (C->LeftToTank(*S) < C->LeftToTank(*Lead)) Lead = S;
		const int32 Road = Lead->Road, Count = FMath::RoundToInt(T.Stat("RideGuards"));
		const float From = Lead->Along; const double High = Lead->Pos.Z;
		for (int32 i = 0; i < Count; ++i)
		{
			FGuard& G = Post(Road, From + 3.f + i * 2.f, (i % 2 ? 1.f : -1.f) * 110.f, High, At + FVector(0, 0, 200), 0.f, false);
			G.bRider = true; G.LeaveAt = C->Clock() + 14.0;
		}
		Taxi = nullptr; ++FWhistler::Rides;
		R.Noise("WhistlerGuard", At);
		R.Fx()->Ring(At, 600.f, Red, 0.45f); R.FoamPuff(At, 1.4f);
		Blast(At, 6.f, T.Stat("RideDamage"), true);
	}

	// ---------------------------------------------------------------- the fight

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		static const FName N_ThrowRing("throw_ring"), N_Point("point"), N_Whistle("whistle"), N_Voice("WhistlerVoice"), N_Head("LP_Head");
		static const FName N_RingAnywhere("RingAnywhere"), N_RingDamage("RingDamage"), N_Ring("ring"), N_RingEvery("RingEvery"), N_RingRadius("RingRadius"), N_RingCount("RingCount");
		static const FName N_RepairRadius("RepairRadius"), N_Repair("repair"), N_RepairEvery("RepairEvery"), N_HealPerSecond("HealPerSecond");
		const double Now = C->Clock();
		const bool bNow = FWhistler::bNow && InRange.Num() > 0;
		if (bNow) FWhistler::bNow = false;
		const auto Due = [&](FName Key, float Seconds) { return T.Every(Key, Seconds) || bNow; };

		if (InRange.Num())
		{
			// NO RUNNING! But not in the middle of a throw.
			const bool bBusy = Playing(N_ThrowRing) >= 0.f || Playing(N_Point) >= 0.f || Playing(N_Whistle) >= 0.f;
			if (!bBusy && A < 3 && Now > SeenUntil) Play(N_Whistle);
			else if (!bBusy && T.Every(N_Point, 9.f)) { Play(N_Point); R.Noise(N_Voice, Spot(N_Head)); }
			if (A >= 3 && Now > SeenUntil) Whistle();
			SeenUntil = Now + 6.0;
		}

		SendGuards(InRange, bNow);
		for (int32 i = 0; i < Crew.Num(); ++i) Live(Crew[i], Dt);
		Crew.RemoveAll([](const FGuard& G) { return G.Duty == EDuty::Leave && G.T > 2.6f; });

		// ---- rings
		const bool bAnywhere = T.Stat(N_RingAnywhere) > 0.f;
		const bool bRemote = FWhistler::bRemoteRings && bAnywhere && C->Alive() > 0;
		if (T.Stat(N_RingDamage) > 0.f && (InRange.Num() || bRemote) && Due(N_Ring, T.Stat(N_RingEvery, 2.f) / T.Rate))
		{
			const float Wide = T.Stat(N_RingRadius, 3.5f) * 100.f;
			const float Speed = FMath::Clamp(T.Rate, 1.f, 2.f);
			TArray<FVector> Taken;
			for (int32 i = 0; i < FMath::RoundToInt(T.Stat(N_RingCount, 1.f)); ++i)
			{
				FVector To;
				// The next one looks for somebody else first.
				if (!Cluster(bAnywhere ? R.Map().Tank : Flat(T.GetActorLocation()), bAnywhere ? 1e6f : T.Range(), Wide, 6, To, Taken) && !Cluster(bAnywhere ? R.Map().Tank : Flat(T.GetActorLocation()), bAnywhere ? 1e6f : T.Range(), Wide, 6, To)) break;
				Taken.Add(To);
				FRing& G = Rings.AddDefaulted_GetRef();
				G.To = To; G.bHeli = bAnywhere && i == 0;
				// He lets go in the middle of his move. The barbell and the muscles don't stop for a ring.
				G.T = -i * 0.12f - (A < 3 ? 0.36f / Speed : 0.f);
				if (bAnywhere && i == 0) Send(To, 5.0);
				++FWhistler::Rings;
			}
			if (Taken.Num() && A < 3) Play(N_ThrowRing, Speed, 0.06f);
		}
		for (int32 i = 0; i < Rings.Num(); ++i) Fly(Rings[i], Dt);
		for (int32 i = Rings.Num() - 1; i >= 0; --i) if (Rings[i].T >= Rings[i].Long + 0.7f) { Store(Rings[i]); Rings.RemoveAt(i); }

		// ---- other towers
		const float RepairRadCm = T.Stat(N_RepairRadius) * 100.f;
		const float RepairRadSq = RepairRadCm * RepairRadCm;
		const float HealVal = T.Stat(N_HealPerSecond);
		const FVector MyLoc = T.GetActorLocation();
		for (ATowerActor* O : R.AllTowers())
		{
			if (O == &T || MergedTowers::Whole(R, *O) || (!bAnywhere && FVector::DistSquared2D(O->GetActorLocation(), MyLoc) > RepairRadSq)) continue;
			if (O->IsBroken()) { if (T.Every(N_Repair, T.Stat(N_RepairEvery, 18.f))) { PatchUp(*O); if (bAnywhere) Send(O->GetActorLocation(), 4.0); } }
			else if (HealVal > 0.f && O->Health < O->MaxHealth) O->Health = FMath::Min(O->Health + HealVal * Dt, O->MaxHealth);
		}
		for (FHelper& H : Helpers) H.T += Dt;
		Helpers.RemoveAll([](const FHelper& H) { return H.T > 3.f; });

		FlyHeli(Dt);
	}

	/** For the F1 menu, see FWhistler::Try. */
	FString Try(FName Enemy)
	{
		const bool bBoss = FGameData::Get().Enemy(Enemy).bBoss;
		if (T.IsKnockedOut()) return TEXT("He is knocked out");
		if (A < (bBoss ? 6 : 3)) return bBoss ? TEXT("Only with Beach patrol at tier 6") : TEXT("Only with Beach patrol from tier 3");
		int32 Road = INDEX_NONE;
		for (int32 i = 0; i < T.Site->Near.Num(); ++i) if (Road == INDEX_NONE || T.Site->Near[i].X < T.Site->Near[Road].X) Road = i;
		if (Road == INDEX_NONE) return TEXT("No road close enough");
		// Only one of him at a time.
		if (bBoss) for (FGuard& G : Crew) if (G.bHunk && G.Duty != EDuty::Leave) { Free(G); Send(G, EDuty::Leave); }
		const float Along = FMath::Clamp(T.Site->Near[Road].Y, 4.f, FMath::Max(R.Map().Roads[Road].Length() - 24.f, 4.f));
		FSurfer& S = C->Spawn(Enemy, Road, Along, 0.f, R.DifficultyInfo().EnemyHealth, R.DifficultyInfo().EnemyDamage);
		if (bBoss) { S.Boss.Act = EBossAct::None; S.Boss.Time = 0.f; } // no big entrance
		if (S.Info->bFlies) C->Ground(S, 10.f);
		FGuard& G = Post(Road, Along + (bBoss ? 14.f : 5.f), 0.f, S.Pos.Z, S.Pos, 0.f, bBoss);
		G.Pos = G.Spot; G.bLanded = true;
		Send(G, EDuty::Stand);
		if (bBoss) Grip(G, S); else PickUp(G, &S);
		return FString();
	}

	// ---------------------------------------------------------------- drawing

	void DrawCrew(FPropArt& Art)
	{
		static const FName N_GuardMuscle("GuardMuscle"), N_GuardCap("GuardCap"), N_Guard("Guard");
		static const FName N_GrabCarrier("Grab_Carrier"), N_CarryRunCarrier("CarryRun_Carrier"), N_TossCarrier("Toss_Carrier");
		static const FName N_Stand("Stand"), N_Arrive("Arrive"), N_Run("Run"), N_Block("Block"), N_Cheer("Cheer"), N_Flex("Flex");
		static const FName N_ScoopUp("ScoopUp"), N_Grab("Grab"), N_ArmfulRun("ArmfulRun"), N_CarryRun("CarryRun"), N_ArmfulToss("ArmfulToss"), N_Toss("Toss");
		const FName Usual = A >= 3 ? N_GuardMuscle : A >= 2 ? N_GuardCap : N_Guard;
		bLifts = Art.Has(Usual, N_GrabCarrier) && Art.Has(Usual, N_CarryRunCarrier) && Art.Has(Usual, N_TossCarrier);
		if (Crew.IsEmpty()) return;
		const auto Put = [&](FName Piece, const FTransform& At, FName Clip, float Time, bool bLoop, FPropMemo& Memo, float Fade = 1.f)
		{
			if (!Art.Has(Piece)) return;
			const float Long = Art.Seconds(Piece, Clip);
			Art.Put(Piece, At, Clip, bLoop && Long > 0.f ? FMath::Fmod(FMath::Max(Time, 0.f), Long) : FMath::Clamp(Time, 0.f, Long), &Memo, Fade);
		};
		for (FGuard& G : Crew)
		{
			if (G.Duty == EDuty::Leap && G.T < 0.f) continue;
			FName Clip = N_Stand; float Time = G.T * G.Speed; bool bLoop = true; float Fade = 1.f, Size = 1.f;
			switch (G.Duty)
			{
			case EDuty::Leap: Clip = N_Arrive; Time = 0.f; bLoop = false; break;
			case EDuty::Flop: Clip = N_Arrive; Time = G.T; bLoop = false; break;
			case EDuty::Stand:
				Clip = G.bRuns ? N_Run : G.Has.Num() || G.bWaits ? N_Block : R.GetPhase() == ERoundPhase::Won ? N_Cheer : FMath::Fmod(Clock + G.Look, 12.f) < 6.4f ? N_Flex : N_Stand;
				Time = G.bRuns ? G.Steps : Clock + G.Look;
				break;
			case EDuty::Fetch: Clip = N_Run; Time = G.Steps; break;
			case EDuty::Grab: Clip = G.bHunk ? N_ScoopUp : G.bBig ? N_GrabCarrier : N_Grab; bLoop = false; break;
			case EDuty::Carry: Clip = G.bHunk ? N_ArmfulRun : G.bBig ? N_CarryRunCarrier : N_CarryRun; break;
			case EDuty::Toss: Clip = G.bHunk ? N_ArmfulToss : G.bBig ? N_TossCarrier : N_Toss; bLoop = false; break;
			// Closes in, holds on as long as it takes, and pushes away.
			case EDuty::Wrestle:
				Size = G.Big;
				if (G.bCloses) { Clip = "Run"; Time = G.Steps; } else { Clip = "Wrestle"; bLoop = false; Time = WrestleTime(G); }
				break;
			case EDuty::Leave: Clip = "GoHome"; Time = G.T; Fade = FMath::Clamp((2.6f - G.T) / 0.6f, 0.f, 1.f); break;
			}
			Put(G.bHunk ? FName("GuardHunk") : Usual, FTransform(FPropArt::Facing(G.Yaw), G.Pos, FVector(Size)), Clip, Time, bLoop, G.Memo, Fade);
		}
		for (FHelper& H : Helpers) Put(Usual, FTransform(FPropArt::Facing(H.Yaw), H.At), "Repair", H.T, true, H.Memo, FMath::Clamp((3.f - H.T) / 0.4f, 0.f, 1.f));

		if (Taxi == this && R.Car())
		{
			// Flat on the roof, one on each side, so the road stays visible. Other cars have another roof.
			const FCarModel& M = R.Car()->Model();
			const float High = 210.f + (M.Roof.Z + M.RoofSize.X) - 110.f, In = FMath::Clamp(HopTime / 0.35f, 0.f, 1.f);
			const FTransform Body = R.Car()->GetBody()->GetComponentTransform();
			for (int32 i = 0; i < FMath::Min(FMath::RoundToInt(T.Stat("RideGuards")), 2); ++i)
			{
				const float Side = i ? -1.f : 1.f;
				Put(Usual, FTransform(FRotator(0, -9.f * Side, 0), FVector(64.f * Side, -40.f, High + 160.f * FMath::Sin(In * PI))) * Body, "Hold", HopTime + i * 0.4f, true, RoofMemo[i]);
			}
		}
	}

protected:
	virtual void OnEvent(FName Move, FName Event) override { if (Event == "whistle_starts") Whistle(); }
	virtual bool KeepShapeWhenOffscreen() const override { return bAway || (T.IsKnockedOut() && (Crew.Num() > 0 || Rings.Num() > 0)); }

	virtual void Shape(float Dt) override
	{
		Clock += Dt;
		const bool bOut = T.IsKnockedOut();
		const ABuggyPawn* Car = R.Car();

		// He doesn't think while he is knocked out, but his lifeguards still walk home and the helicopter comes back.
		if (bOut)
		{
			for (FGuard& G : Crew) Live(G, Dt);
			Crew.RemoveAll([](const FGuard& G) { return G.T > 2.6f; });
			for (FRing& G : Rings) Store(G);
			Rings.Reset(); Helpers.Reset();
			HeliUntil = 0; FlyHeli(Dt);
		}

		// ---- he watches your car, and everybody else out of the corner of his eye
		float Yaw = 0.f, Pitch = 0.f;
		const bool bLooks = !bOut && Car && FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) < 7000.;
		if (bLooks) Look("LP_Head", Car->GetActorLocation() + FVector(0, 0, 100), Yaw, Pitch);
		// Any further and the tusks touch his shoulders.
		const float Neck = FMath::Abs(Yaw) > 120.f ? 0.f : FMath::Clamp(Yaw, -25.f, 25.f);
		HeadYaw = FMath::FInterpTo(HeadYaw, bLooks ? Neck : bOut ? 0.f : 14.f * FMath::Sin(Clock * 0.45f), Dt, 4.f);
		EyeYaw = FMath::FInterpTo(EyeYaw, bLooks && Neck != 0.f ? FMath::Clamp(Yaw - HeadYaw, -26.f, 26.f) : 0.f, Dt, 12.f);
		EyePitch = FMath::FInterpTo(EyePitch, bLooks ? FMath::Clamp(Pitch, -20.f, 10.f) : 0.f, Dt, 12.f);
		Turn("LP_Head", Gaze(HeadYaw, 0.f));
		Turn("LP_Eye_L", Gaze(EyeYaw, EyePitch)); Turn("LP_Eye_R", Gaze(EyeYaw, EyePitch));

		// ---- small things in the wind
		for (int32 i = 1; i <= 4; ++i) Turn(*FString::Printf(TEXT("P5_Flag_%d"), i), FQuat(FVector::UpVector, FMath::DegreesToRadians(9.f * FMath::Sin(Clock * 2.3f + i * 1.7f))));
		Turn("P6_Cape", Gaze(0.f, 5.f + 5.f * FMath::Sin(Clock * 1.7f)));
		if (const int32 I = Piece("R6_Halo"); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, 14.f * FMath::Sin(Clock * 1.4f)));
		const float Flap = 12.f * FMath::Sin(Clock * 5.f);
		Turn("R6_Wing_L", FQuat(FVector::RightVector, FMath::DegreesToRadians(Flap))); Turn("R6_Wing_R", FQuat(FVector::RightVector, -FMath::DegreesToRadians(Flap)));

		// ---- his helicopter. The parked one hides while it flies as loose copies.
		const bool bBig = B >= 6;
		const FName Hull = bBig ? FName("R6_Heli") : FName("R5_Heli"), Top = bBig ? FName("R6_Rotor") : FName("R5_Rotor"), Tail = bBig ? FName("R6_TailRotor") : FName("R5_TailRotor");
		const float Spin = FMath::Fmod(Clock * (bAway ? 26.f : bOut ? 0.f : 5.f), 2.f * PI);
		const FQuat Round(FVector::UpVector, Spin), Side(FVector::ForwardVector, Spin * 0.9f);
		Turn(Top, Round); Turn(Tail, Side);
		if (B < 5) return;
		if (bAway) for (const FName N : { Hull, Top, Tail }) Show(N, false);
		const FName Which[] = { Hull, Top, Tail };
		const FVector Place[] = { FVector::ZeroVector, bBig ? Art3(0, 0.0725, 2.494) : Art3(0, 0.05, 1.72), bBig ? Art3(0.232, 4.8575, 1.5225) : Art3(0.16, 3.35, 1.05) };
		// Nose down when it hurries.
		const FQuat Facing = FPropArt::Facing(HeliYaw) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-FMath::Clamp(HeliSpeed / 200.f, 0.f, 16.f)));
		for (int32 i = 0; i < 3; ++i)
		{
			if (bAway && (!Loose[i] || LooseOf != Hull)) { if (Loose[i]) Loose[i]->SetVisibility(false); Loose[i] = Copy(Which[i]); }
			if (!Loose[i]) continue;
			Loose[i]->SetVisibility(bAway);
			if (bAway) Loose[i]->SetWorldTransform(FTransform(Facing * (i == 1 ? Round : i == 2 ? Side : FQuat::Identity), HeliAt + Facing.RotateVector(Place[i])));
		}
		if (bAway) LooseOf = Hull;
		if (AArsenal* Arms = R.Arms(); Arms && Car && bAway)
		{
			float& Hum = Arms->Loops.FindOrAdd("lifeguard_helicopter_loop");
			Hum = FMath::Max(Hum, 1.f - (float)FVector::Dist(Car->GetActorLocation(), HeliAt) / 7000.f);
		}
	}

private:
	/** On the way from the tower, belly on the road, in the way or walking there, running to a surfer, lifting, running with him, throwing, holding a boss, and off home. */
	enum class EDuty : uint8 { Leap, Flop, Stand, Fetch, Grab, Carry, Toss, Wrestle, Leave };

	struct FGuard
	{
		int32 Road = 0;
		FVector Pos = FVector::ZeroVector, Spot = FVector::ZeroVector, From = FVector::ZeroVector;
		/** World degrees: where he looks, where he looks at his spot, and where he throws. */
		float Yaw = 0.f, Watch = 0.f, Aim = 0.f;
		float Health = 1.f, Tick = 0.f, Look = 0.f, Speed = 1.f, Steps = 0.f, Reach = 0.2f, Big = 1.5f;
		EDuty Duty = EDuty::Leap;
		float T = 0.f;
		/** When he may carry again, and when riders have had enough. */
		double Next = 0, LeaveAt = 0;
		/** Ids of whoever he holds or carries. */
		TArray<int32> Has;
		bool bHunk = false, bRider = false, bLanded = false, bRuns = false, bWaits = false, bSlips = false, bTold = false;
		/** He has a crowd carrier who knows how to be carried. For bosses who know how to be wrestled: he runs up to him, holds him, and pushes him away at the end. */
		bool bBig = false, bOwn = false, bCloses = false, bPushes = false;
		FPropMemo Memo;
	};
	struct FRing { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0.f, Long = 0.7f; bool bOff = false, bHit = false, bHeli = false; UStaticMeshComponent* Mesh = nullptr; };
	struct FHelper { FVector At = FVector::ZeroVector; float Yaw = 0.f, T = 0.f; FPropMemo Memo; };

	void Send(FGuard& G, EDuty Duty) { G.Duty = Duty; G.T = 0.f; G.bTold = false; }
	void Send(const FVector& Where, double Seconds) { if (HoistTime >= 0.f) return; HeliGoal = Where + FVector(0, 0, 1500); HeliUntil = C->Clock() + Seconds; }
	void Whistle() { if (T.Every("whistled", 1.8f)) R.Noise("WhistlerWhistle", Spot("LP_Head")); }
	/** Somebody on the list, if he still lives. */
	FSurfer* Find(int32 Id) const { return C->Find(Id); }
	/** Counts as his work for a while. */
	void Mine(FSurfer& S) { S.HeldBy = T.Index; S.HeldUntil = C->Clock() + 3.0; }
	FVector World(const FVector& Local) const { return T.GetActorTransform().TransformPositionNoScale(Local); }
	FVector Home() const { return World(B >= 6 ? Art3(0, -0.15, 19.55) : Art3(-4.4, -1.2, 19.4)); }
	float Every2(const FGuard& G) const { return G.bHunk ? T.Stat("HunkCarryEvery", 3.f) : T.Stat("CarryEvery", 5.f) / T.Rate; }

	/** The moment of Wrestle, and of Wrestled for the boss. He holds on for as long as it takes. */
	static float WrestleTime(const FGuard& G) { return G.bSlips ? Slips + G.T : G.T < Grips ? G.T : Grips + FMath::Fmod(G.T - Grips, Slips - Grips); }

	void Blast(const FVector& At, float Metres, float Damage, bool bGround)
	{
		if (Damage <= 0.f) return;
		for (FSurfer* S : C->Gather(Flat(At), Metres * 100.f))
		{
			if (S->bDead || (bGround && C->InAir(*S))) continue;
			S->Kick = (S->Pos - At).GetSafeNormal2D() * 520. + FVector(0, 0, 620);
			C->Hurt(*S, Damage, Me());
			if (!S->bDead) S->Kick = FVector::ZeroVector;
		}
	}

	// ---------------------------------------------------------------- lifeguards

	/** One more of them, from the slide, the diving board or your roof to this spot of the road. Late is how much later he starts. */
	FGuard& Post(int32 Road, float Along, float Off, double High, const FVector& From, float Late, bool bHunk)
	{
		const FRoad& Way2 = R.Map().Roads[Road];
		Along = FMath::Clamp(Along, 2.f, Way2.Length() - 4.f);
		const FVector2f P = Way2.At(Along, Off);
		FGuard& G = Crew.AddDefaulted_GetRef();
		G.Road = Road; G.bHunk = bHunk;
		G.Spot = FVector(P.X, P.Y, C->Ground(P, High + 250.f));
		// 3 m of the way down are part of the move.
		G.From = G.Pos = From - FVector(0, 0, 300);
		G.Watch = G.Yaw = YawOf(-Way2.Forward(Along));
		G.Health = bHunk ? T.Stat("HunkHealth", 2600.f) * FWhistler::Hunk / 100.f : T.Stat("GuardHealth", 70.f);
		G.T = -Late; G.Look = T.Dice.FRand() * 12.f;
		return G;
	}

	void SendGuards(const TArray<FSurfer*>& InRange, bool bNow)
	{
		// The roads that somebody is on, close enough to send lifeguards there.
		TArray<int32> Open;
		for (const FSurfer* S : InRange) if (!S->bDead && !C->InAir(*S) && !C->IsOffRoad(*S) && T.Site->Near[S->Road].X * 100.f < T.Range()) Open.AddUnique(S->Road);
		if (Open.Num() > FMath::RoundToInt(T.Stat("GuardRoads", 1.f))) Open.SetNum(FMath::RoundToInt(T.Stat("GuardRoads", 1.f)));
		const auto Lead = [&](int32 Road, double& High)
		{
			float Far = 0.f; High = T.GetActorLocation().Z;
			for (const FSurfer* S : InRange) if (!S->bDead && !C->InAir(*S) && !C->IsOffRoad(*S) && S->Road == Road && S->Along > Far) { Far = S->Along; High = S->Pos.Z; }
			return Far;
		};
		const int32 Count = FMath::RoundToInt(T.Stat("GuardCount", 2.f));
		for (const int32 Road : Open)
		{
			int32 Here = 0;
			for (const FGuard& G : Crew) Here += G.Road == Road && !G.bRider && !G.bHunk && G.Duty != EDuty::Leave;
			if (Here >= Count || !(T.Every(FName(TEXT("guard"), Road + 1), T.Stat("GuardEvery", 9.f) / T.Rate) || bNow)) continue;
			double High; const float First = Lead(Road, High);
			for (int32 i = Here; i < Count; ++i)
			{
				const bool bBoard = A == 4 || A == 5;
				const FVector From = World(A >= 6 ? Art3(0, -3, 8) : bBoard ? Art3(8.5, 0.05, 5.07) : Art3(i % 2 && A >= 1 ? -4.9 : 4.9, -3.4, 2.2));
				Post(Road, FMath::Min(T.Site->Near[Road].Y + (i - Count * 0.5f) * 2.f, First + 4.f + i * 2.f), (i % 3 - 1) * 170.f, High, From, (i - Here) * 0.3f, false);
				if (bBoard) Play("board_bounce");
			}
			R.Noise("WhistlerGuard", T.GetActorLocation() + FVector(0, 0, 400));
		}
		if (T.Stat("HunkEvery") > 0.f && Open.Num() && !Crew.ContainsByPredicate([](const FGuard& G) { return G.bHunk && G.Duty != EDuty::Leave; }) && (T.Every("hunk", T.Stat("HunkEvery")) || bNow))
		{
			const int32 Road = T.BusiestRoad(T.Range() / 100.f);
			double High; const float First = Lead(Road, High);
			Post(Road, FMath::Max(4.f, FMath::Min(T.Site->Near[Road].Y, First) - 4.f), 0.f, High, World(Art3(0, -3, 8)), 0.f, true);
			R.Noise2D("WhistlerHunk");
		}
	}

	/** One step in the life of a lifeguard. */
	void Live(FGuard& G, float Dt)
	{
		const double Now = C->Clock();
		const float Fast = 260.f * (G.bHunk ? 2.2f : A >= 3 ? 1.24f : 1.f) * FWhistler::Pace / 100.f;
		const auto Face = [&](float Yaw, float Rate) { G.Yaw += FMath::FindDeltaAngleDegrees(G.Yaw, Yaw) * FMath::Min(Dt * Rate, 1.f); };
		const auto Land = [&](const FVector& P) { return FVector(P.X, P.Y, C->Ground(Flat(P), P.Z + 150.f)); };
		G.T += Dt;
		G.bRuns = false;

		if (G.Duty == EDuty::Leap)
		{
			const float Q = FMath::Clamp(G.T / Leap, 0.f, 1.f);
			G.Pos = FMath::Lerp(G.From, G.Spot, (double)Q) + FVector(0, 0, 420. * FMath::Sin(Q * PI));
			if (G.T >= Leap) Send(G, EDuty::Flop);
			if (!G.bHunk && T.Stat("FlopDamage") > 0.f && !G.bTold && G.T > Leap + Lands - 0.7f) { G.bTold = true; R.Noise("WhistlerFlop", G.Spot); }
			return;
		}
		if (G.Duty == EDuty::Flop)
		{
			G.Pos = G.Spot;
			if (!G.bLanded && G.T >= Lands)
			{
				G.bLanded = true;
				const float Wide = T.Stat("FlopRadius", 6.f), Hit = T.Stat("FlopDamage");
				R.FoamPuff(G.Pos, G.bHunk ? 2.6f : Hit > 0.f ? 1.6f : 0.7f);
				if (G.bHunk || Hit > 0.f)
				{
					R.Fx()->Ring(G.Pos + FVector(0, 0, 20), Hit > 0.f ? Wide * 100.f : 600.f, Red, 0.45f);
					if (const ABuggyPawn* Car = R.Car(); Car && G.bHunk) R.Car()->Shake(FMath::Clamp(1.f - FVector::Dist(Car->GetActorLocation(), G.Pos) / 5000.f, 0.f, 0.6f));
					Blast(G.Pos, Wide, Hit, true);
				}
			}
			if (G.T >= Up) Send(G, EDuty::Stand);
			return;
		}
		if (G.Duty == EDuty::Leave)
		{
			const FVector To = T.GetActorLocation() - G.Pos;
			Face(YawOf(Flat(To)), 5.f);
			G.Pos = Land(G.Pos + To.GetSafeNormal2D() * (Dt * (G.bHunk ? 160.f : 60.f)));
			return;
		}

		// ---- had enough
		if (G.Health <= 0.f || (G.bRider && Now >= G.LeaveAt))
		{
			// A boss gets a push first.
			if (G.Duty == EDuty::Wrestle && G.bOwn && !G.bCloses && !G.bSlips && G.T >= Grips) { G.bSlips = G.bPushes = true; G.T = 0.f; }
			if (!G.bPushes) { Free(G); Send(G, EDuty::Leave); return; }
		}

		// ---- a boss, for The Big Hunk
		if (G.bHunk && Now >= G.Next && G.Duty != EDuty::Wrestle && !G.Has.Num() && T.Stat("HunkHolds") >= BossWeight)
		{
			FSurfer* Best = nullptr;
			double BestD = 1e12;
			for (const int32 Idx : C->BossIndices())
			{
				if (!C->Surfers.IsValidIndex(Idx)) continue;
				FSurfer& Cand = C->Surfers[Idx];
				if (Cand.bDead || Cand.bOurs || !Cand.Info->bBoss || Cand.bUnder || C->InAir(Cand) || C->Fresh.IsDown(Cand)) continue;
				const double D = FVector::Dist2D(Cand.Pos, G.Pos);
				if (D < 800. + Cand.Info->AttackRange * 100.f && D < BestD) { BestD = D; Best = &Cand; }
			}
			if (Best) Grip(G, *Best);
		}
		if (G.Duty == EDuty::Wrestle) { Wrestle(G, Dt, Fast); return; }

		// ---- carrying somebody off
		const bool bCarries = G.bHunk || T.Stat("CarryEvery") > 0.f;
		if (G.Duty == EDuty::Stand && bCarries && !G.bRider && Now >= G.Next) PickUp(G);
		if (G.Duty != EDuty::Stand) { Haul(G, Dt, Fast); return; }

		// ---- back to his spot, and in the way
		const FVector To = G.Spot - G.Pos;
		if (To.Size2D() > 40. && !G.Has.Num())
		{
			if (!G.bTold) { G.bTold = true; if (T.Dice.FRand() < 0.33f) R.Noise("WhistlerSlowmo", G.Pos); }
			G.bRuns = true; G.Steps += Dt * 1.6f;
			Face(YawOf(Flat(To)), 8.f);
			G.Pos = Land(G.Pos + To.GetSafeNormal2D() * FMath::Min((double)Fast * Dt, To.Size2D()));
		}
		else { G.bTold = false; Face(G.Watch, 6.f); }
		G.bWaits = false;
		C->Near(Flat(G.Pos), 1500.f, [&G](FSurfer&) { G.bWaits = true; });
		if (!bCarries || G.bHunk) Block(G, Dt);
	}

	/** Surfers who run into him stay with him and hit him, until he has had enough. */
	void Block(FGuard& G, float Dt)
	{
		if (G.bHunk) return; // he only holds bosses
		const double Now = C->Clock();
		const float Holds = T.Stat("GuardHolds");
		float Load = 0.f;
		G.Tick += Dt;
		const bool bHits = G.Tick >= Beat;
		const float Damage = T.Stat("GuardDamage") * G.Tick;
		if (bHits) G.Tick = 0.f;
		for (int32 i = G.Has.Num() - 1; i >= 0; --i)
		{
			FSurfer* S = Find(G.Has[i]);
			if (!S || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || FVector::DistSquared2D(S->Pos, G.Pos) > FMath::Square(700.)) { if (S) C->Fool(*S, 0.f); G.Has.RemoveAt(i); continue; }
			Load += Weight(*S);
			Keep(*S, G.Pos);
			if (Now >= S->NextAttack) { S->NextAttack = Now + S->Info->AttackSeconds; G.Health -= FMath::Max(S->Info->TowerDamage, 1.f) * C->Force(*S); }
			if (bHits) C->Hurt(*S, Damage, Me());
		}
		if (Load >= Holds) return;
		C->Near(Flat(G.Pos), 500.f, [&](FSurfer& S)
		{
			if (Load + Weight(S) > Holds || C->InAir(S) || !C->CanFool(S) || (!ACrowd::IsWalking(S) && S.Mood != ESurferMood::Chase)) return; // whoever is after a tower keeps going
			Load += Weight(S);
			G.Has.Add(S.Id);
			C->Fool(S, 40.f);
			S.NextAttack = Now + S.Info->AttackSeconds * (0.4f + 0.6f * T.Dice.FRand());
			Keep(S, G.Pos);
		});
	}

	/** Stops somebody for a moment. Call it again before that is over. */
	void Keep(FSurfer& S, const FVector& Whom)
	{
		C->Stop(S, 0.3f, false, T.Index, true);
		if (S.Info->bBoss) return;
		S.Yaw = YawTo(S.Pos, Whom);
		S.StopClip = S.NextAttack - C->Clock() > S.Info->AttackSeconds - 0.9f ? ESurferClip::Attack : ESurferClip::Idle;
	}

	/** The toughest ones he is strong enough for, or only this one. */
	void PickUp(FGuard& G, FSurfer* Only = nullptr)
	{
		const float Most = G.bHunk ? 9.f : T.Stat("CarryWeight", 1.f);
		TArray<FSurfer*> All = C->Gather(Flat(G.Pos), G.bHunk ? 1400.f : T.Stat("CarryReach", 10.f) * 100.f);
		All.RemoveAll([&](const FSurfer* S) { return S->bDead || S->Info->bBoss || C->InAir(*S) || Weight(*S) > Most || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride; });
		if (Only) All = { Only };
		if (!All.Num()) return;
		All.Sort([](const FSurfer& X, const FSurfer& Y) { return X.Health > Y.Health; });
		G.bBig = !G.bHunk && bLifts && FWhistler::bOwnMoves && All[0]->Info->Name == "CrowdCarrier" && C->Has(*All[0], ESurferClip::Grabbed) && C->Has(*All[0], ESurferClip::Carried) && C->Has(*All[0], ESurferClip::Tossed);
		const float Every = Every2(G), Far = FVector::Dist2D(All[0]->Pos, G.Pos);
		G.Next = C->Clock() + Every;
		G.Reach = FMath::Clamp(Far / 900.f, 0.15f, G.bHunk ? 0.3f : 0.7f);
		// Everything has to fit between two of them, so with many upgrades it goes faster.
		G.Speed = FMath::Clamp((G.bHunk ? ScoopLong + CarryLong + Lets7 : G.bBig ? GrabBig + CarryBig + Lets : GrabLong + CarryLong + Lets) / FMath::Max(Every * 0.9f - G.Reach, 0.3f), 1.f, 3.f);
		const int32 Count = G.bHunk ? FMath::RoundToInt(T.Stat("HunkCarries", 12.f)) : 1;
		for (int32 i = 0; i < All.Num() && G.Has.Num() < Count; ++i)
		{
			if (!C->Hold(*All[i], 6.f, G.bBig ? ESurferClip::Idle : ESurferClip::Dazed, true)) continue;
			Mine(*All[i]);
			G.Has.Add(All[i]->Id);
		}
		if (!G.Has.Num()) return;
		// Off the road on his side of it, and a bit back towards the sea.
		const FRoad& Way2 = R.Map().Roads[G.Road];
		const FVector2f F = Way2.Forward(Way2.Closest(Flat(G.Pos))), Side(-F.Y, F.X);
		const FVector2f Middle = Way2.At(Way2.Closest(Flat(G.Pos)));
		G.Aim = YawOf(Side * (FVector2f::DotProduct(Flat(G.Pos) - Middle, Side) >= 0.f ? 1.f : -1.f) - F * 0.7f);
		G.From = G.Pos;
		Send(G, EDuty::Fetch);
	}

	/** From running there to the throw. */
	void Haul(FGuard& G, float Dt, float Fast)
	{
		const auto Face = [&](float Yaw, float Rate) { G.Yaw += FMath::FindDeltaAngleDegrees(G.Yaw, Yaw) * FMath::Min(Dt * Rate, 1.f); };
		G.Has.RemoveAll([this](int32 Id) { const FSurfer* S = Find(Id); return !S || S->Mood != ESurferMood::Held; });
		const float Clip = G.T * G.Speed, Size = A >= 3 && !G.bHunk ? 1.f : 0.f;
		const bool bLetGo = G.Duty == EDuty::Toss && Clip >= (G.bHunk ? Lets7 : Lets);
		if (!G.Has.Num() && G.Duty != EDuty::Toss) { Send(G, EDuty::Stand); return; }

		if (G.Duty == EDuty::Fetch)
		{
			// He stops an arm's length away from the first one. The Big Hunk just opens his arms.
			const FSurfer* S = Find(G.Has[0]);
			const FVector D = (G.From - S->Pos).GetSafeNormal2D();
			Face(YawTo(G.Pos, S->Pos), 14.f);
			if (G.bBig) Find(G.Has[0])->Size = FMath::Lerp(S->Size, 1.f, FMath::Min(Dt * 10.f, 1.f)); // the two only fit together at their real sizes
			if (!G.bHunk)
			{
				const FVector P = FMath::Lerp(G.From, S->Pos + (D.IsNearlyZero() ? Way(G.Watch + 180.f) : D) * (G.bBig ? StandsBefore : Size > 0.f ? 113. : 102.), (double)FMath::Clamp(G.T / G.Reach, 0.f, 1.f));
				G.Pos = FVector(P.X, P.Y, C->Ground(Flat(P), P.Z + 150.f));
				G.Steps += Dt * 2.4f;
			}
			if (G.T >= G.Reach) { if (G.bBig) G.Yaw = YawTo(G.Pos, S->Pos); Send(G, EDuty::Grab); }
		}
		else if (G.Duty == EDuty::Grab) { if (Clip >= (G.bHunk ? ScoopLong : G.bBig ? GrabBig : GrabLong)) Send(G, EDuty::Carry); }
		else if (G.Duty == EDuty::Carry)
		{
			Face(G.Aim, 9.f);
			const FVector P = G.Pos + Way(G.Yaw) * (Fast * G.Speed * Dt);
			const float Floor = C->Ground(Flat(P), P.Z + 150.f);
			if (FMath::Abs(Floor - G.Pos.Z) < 60.f) G.Pos = FVector(P.X, P.Y, Floor); // not over an edge
			if (Clip >= (G.bBig ? CarryBig : CarryLong)) Send(G, EDuty::Toss);
		}
		else if (Clip >= (G.bHunk ? Toss7 : G.bBig ? DustsBig : Dusts) || C->Clock() >= G.Next) { Send(G, EDuty::Stand); return; }

		// ---- where the surfers are meanwhile
		const float Lift = G.Duty == EDuty::Fetch ? 0.f : G.Duty != EDuty::Grab ? 1.f : FMath::SmoothStep(0.f, 1.f, (Clip - Off1) / ((G.bHunk ? On7 : On1) - Off1));
		const FQuat Turned = FPropArt::Facing(G.Yaw);
		for (int32 i = 0; i < G.Has.Num(); ++i)
		{
			FSurfer* S = Find(G.Has[i]);
			if (!S) continue;
			if (bLetGo) { Throw(G, *S, i); continue; }
			Mine(*S);
			S->Vel = FVector::ZeroVector;
			if (G.bBig && G.Duty != EDuty::Fetch)
			{
				// Both stand on the same spot and look the same way. The move does the rest.
				const bool bNew = S->HoldClip != (G.Duty == EDuty::Grab ? ESurferClip::Grabbed : G.Duty == EDuty::Carry ? ESurferClip::Carried : ESurferClip::Tossed);
				S->Size = 1.f; S->Pos = G.Pos; S->Yaw = G.Yaw;
				C->Pose(*S, G.Duty == EDuty::Grab ? ESurferClip::Grabbed : G.Duty == EDuty::Carry ? ESurferClip::Carried : ESurferClip::Tossed, G.T * G.Speed, bNew);
				continue;
			}
			if (Lift <= 0.f) { S->Yaw = YawTo(S->Pos, G.Pos); continue; }
			S->HoldClip = ESurferClip::Dragged;
			// The middle of the body hangs there, and the crowd counts from the feet of somebody lying down.
			const FVector Hang = G.bHunk ? Armful[i % 7] + FVector(0, 0, i / 7 * 90.f) : Size > 0.f ? Art3(0.44, -0.08, 2.05) : Art3(0.25, -0.07, 1.71);
			S->Pos = FMath::VInterpTo(S->Pos, G.Pos + Turned.RotateVector(Hang * Lift) - FVector(0, 0, 35. * Lift), Dt, Lift >= 1.f ? 40.f : 14.f);
			S->Yaw = G.Yaw + 90.f;
		}
		if (bLetGo) G.Has.Reset();
	}

	/** Off they fly. Carrying costs him twice what a hit would have. Crowd carriers don't open up on the way. */
	void Throw(FGuard& G, FSurfer& S, int32 Number)
	{
		const FVector To = Way(G.Aim + (G.bHunk ? (Number % 7 - 3) * 9.f : 0.f));
		G.Health -= FMath::Max(S.Info->TowerDamage, 1.f) * C->Force(S) * 2.f;
		const bool bFlying = G.bBig && C->Has(S, ESurferClip::Flying);
		// Out of his flippers, from the middle of the coat. The crowd counts 85 cm lower, and lifts whoever is beaten by 10.
		if (bFlying) S.Pos = G.Pos + FPropArt::Facing(G.Yaw).RotateVector(Released) - FVector(0, 0, 95);
		Beaten(S, (To * 900. + FVector(0, 0, 700)) * (FWhistler::Throw / 100.f), bFlying ? ESurferClip::Flying : ESurferClip::Dropped);
		if (bFlying && S.bDead) { S.ClipTime = 0.f; S.ClipBlend = 1.f; S.Was = S.Pos; }
	}

	void Beaten(FSurfer& S, const FVector& Kick, ESurferClip Ends = ESurferClip::Dropped)
	{
		Mine(S);
		S.bWhole = true; S.EndClip = Ends; S.Kick = Kick;
		C->Hurt(S, S.Health * 50.f + 1.f, Me());
		S.bWhole = false; S.Kick = FVector::ZeroVector; S.EndClip = ESurferClip::Num;
		if (S.bDead) ++FWhistler::Carried;
		else if (S.Mood == ESurferMood::Held) C->LetGo(S, Kick, Ends);
	}

	/** He wants this boss. */
	void Grip(FGuard& G, FSurfer& Boss)
	{
		Send(G, EDuty::Wrestle);
		G.Has = { Boss.Id }; G.bSlips = G.bPushes = false; G.Next = C->Clock() + 1.0;
		G.bOwn = G.bCloses = FWhistler::bOwnMoves && C->Has(Boss, ESurferClip::Wrestled) && C->AtTowers(Boss).Wrestle > 0.f;
		G.Big = G.bOwn ? Boss.Size : 1.5f;
	}

	/** Face to face at exactly the distance their moves were made for, and both on the same frame. False while he is still running up to him or already pushing him away. */
	bool Clinch(FGuard& G, FSurfer& S, float Dt, float Fast)
	{
		C->Stop(S, 0.3f, false, T.Index, true);
		if (S.Info->bFlies)
		{
			C->Ground(S, 2.f);
			S.Lift = FMath::FInterpTo(S.Lift, 0.f, Dt, 8.f);
			S.Pos.Z = C->Ground(Flat(S.Pos), S.Pos.Z) + S.Lift;
		}
		const float Away = C->AtTowers(S).Wrestle * 100.f * S.Size, Gap = Away < Tight ? SlidesIn * (G.bSlips ? 0.f : G.bCloses ? 1.f : 1.f - FMath::SmoothStep(0.f, SlidesFor, G.T)) : 0.f;
		FVector D = (G.Pos - S.Pos).GetSafeNormal2D();
		if (D.IsNearlyZero()) D = Way(S.Yaw);
		const FVector To = S.Pos + D * (Away + Gap);
		const FVector Goal(To.X, To.Y, C->Ground(Flat(To), To.Z + 150.f));
		const float Misses = FMath::FindDeltaAngleDegrees(S.Yaw, YawOf(Flat(D)));
		S.Yaw += Misses * FMath::Min(Dt * 6.f, 1.f);
		G.Yaw = YawOf(-Flat(D));
		if (G.bCloses)
		{
			const FVector Left = Goal - G.Pos;
			const FVector P = G.Pos + Left.GetSafeNormal2D() * FMath::Min((double)Fast * Dt, Left.Size2D());
			G.Pos = FVector(P.X, P.Y, C->Ground(Flat(P), P.Z + 150.f)); G.Steps += Dt * 1.6f;
			C->Pose(S, ESurferClip::Wrestled, 0.f);
			if ((Left.Size2D() > 25. || FMath::Abs(Misses) > 6.f) && G.T < 3.f) return false;
			G.bCloses = false; G.T = 0.f;
			return true;
		}
		G.Pos = FMath::VInterpTo(G.Pos, Goal, Dt, 14.f);
		if (!G.bPushes) { C->Pose(S, ESurferClip::Wrestled, WrestleTime(G)); return true; }
		const bool bDone = G.T >= WrestleLong - Slips;
		if (bDone) C->Stop(S, WrestledLong - WrestleLong, false, T.Index, true); // he finds his feet again
		C->Pose(S, ESurferClip::Wrestled, WrestleTime(G));
		if (bDone) { G.bPushes = false; G.Has.Reset(); Send(G, EDuty::Leave); }
		return false;
	}

	/** Around the waist, for as long as he can take it. Whoever comes too close meanwhile is thrown out. */
	void Wrestle(FGuard& G, float Dt, float Fast)
	{
		const double Now = C->Clock();
		FSurfer* S = (G.bSlips && !G.bPushes) || !G.Has.Num() ? nullptr : Find(G.Has[0]);
		if (!S)
		{
			G.bPushes = false;
			if (G.bCloses) { G.bCloses = false; G.Has.Reset(); Send(G, EDuty::Stand); return; } // somebody else was faster
			if (!G.bSlips) { G.bSlips = true; G.T = 0.f; G.Has.Reset(); }
			if (G.T >= WrestleLong - Slips) { Send(G, EDuty::Stand); G.Next = Now + 0.5; }
			return;
		}
		if (G.bOwn) { if (!Clinch(G, *S, Dt, Fast)) return; }
		else
		{
			Keep(*S, G.Pos);
			const FVector D = (G.Pos - S->Pos).GetSafeNormal2D();
			const FVector To = S->Pos + (D.IsNearlyZero() ? Way(S->Yaw) : D) * 360.; // 2.4 m, half as big again
			G.Pos = FMath::VInterpTo(G.Pos, FVector(To.X, To.Y, C->Ground(Flat(To), To.Z + 150.f)), Dt, 6.f);
			G.Yaw = YawTo(G.Pos, S->Pos);
		}
		if (G.T < Grips) return;
		if (Now >= S->NextAttack) { S->NextAttack = Now + S->Info->AttackSeconds; G.Health -= FMath::Max(S->Info->TowerDamage, 1.f) * C->Force(*S); }
		if ((G.Tick += Dt) >= Beat) { C->Hurt(*S, T.Stat("HunkDamage") * G.Tick, Me()); G.Tick = 0.f; }
		if (Now < G.Next) return;
		TArray<FSurfer*> All = C->Gather(Flat(G.Pos), 1400.f);
		All.RemoveAll([this](const FSurfer* X) { return X->bDead || X->Info->bBoss || C->InAir(*X); });
		if (!All.Num()) return;
		G.Next = Now + Every2(G);
		All.Sort([](const FSurfer& X, const FSurfer& Y) { return X.Health > Y.Health; });
		for (int32 i = 0; i < FMath::Min(All.Num(), FMath::RoundToInt(T.Stat("HunkCarries", 12.f))); ++i)
		{
			G.Health -= FMath::Max(All[i]->Info->TowerDamage, 1.f) * C->Force(*All[i]) * 2.f;
			Beaten(*All[i], ((All[i]->Pos - G.Pos).GetSafeNormal2D() * 900. + FVector(0, 0, 700)) * (FWhistler::Throw / 100.f));
		}
		R.Fx()->Ring(G.Pos + FVector(0, 0, 60), 900.f, Red, 0.4f);
	}

	/** Lets go of everybody. */
	void Free(FGuard& G)
	{
		for (const int32 Id : G.Has) if (FSurfer* S = Find(Id))
		{
			if (S->Mood == ESurferMood::Held)
			{
				if (G.bBig && (G.Duty == EDuty::Carry || G.Duty == EDuty::Toss)) S->Pos += Way(G.Yaw) * 20. + FVector(0, 0, 200); // from up there
				C->LetGo(*S, FVector(0, 0, 150));
			}
			else if (!S->Info->bBoss) C->Fool(*S, 0.f);
		}
		G.Has.Reset();
	}

	// ---------------------------------------------------------------- rings, repairs and the helicopter

	void Fly(FRing& G, float Dt)
	{
		G.T += Dt;
		if (G.T < 0.f) return;
		if (!G.bOff)
		{
			G.bOff = true;
			G.From = G.bHeli ? HeliAt - FVector(0, 0, 150) : Spot(A >= 6 ? FName("P6_Flipper_L") : A >= 3 ? FName("P3_Flipper_L") : FName("LP_Ring"));
			// Compute gameplay flight duration from a fixed tower origin (like Kicker/Topps/Cannon) so animation throttling never changes hit timing.
			const FVector FlightOrigin = G.bHeli ? HeliAt - FVector(0, 0, 150) : T.GetActorLocation() + FVector(0, 0, 1100.f);
			G.Long = FMath::Clamp(FVector::Dist(FlightOrigin, G.To) / 3600.f, 0.45f, 1.1f);
			G.Mesh = Spare.Num() ? Spare.Pop() : Copy("LP_Ring");
			R.Noise("WhistlerRing", G.From);
		}
		const float Wide = T.Stat("RingRadius", 3.5f) * 100.f, Q = FMath::Clamp(G.T / G.Long, 0.f, 1.f);
		if (G.T >= G.Long && !G.bHit)
		{
			G.bHit = true;
			R.Noise("WhistlerRingHit", G.To);
			R.Fx()->Ring(G.To + FVector(0, 0, 25), Wide, Red, 0.35f); R.FoamPuff(G.To, 0.6f);
			for (FSurfer* S : C->Gather(Flat(G.To), Wide))
			{
				if (S->bDead) continue;
				if (S->Info->bFlies) C->Ground(*S, 3.f);
				C->Stop(*S, T.Stat("RingSeconds", 0.8f), false, T.Index);
				C->Hurt(*S, T.Stat("RingDamage"), Me());
			}
		}
		if (!G.Mesh) return;
		// It turns flat in the air, opens up around them, and lies there until it is let out.
		const float Open = Wide / RingWide * 0.8f, Lies = FMath::Clamp((G.T - G.Long) / 0.12f, 0.f, 1.f), Ends = FMath::Clamp((G.Long + 0.7f - G.T) / 0.15f, 0.f, 1.f);
		const FQuat Level = FQuat::FindBetweenNormals(RingAxis, FVector::UpVector);
		const FQuat Spins = FQuat(FVector::UpVector, G.T * 9.f * (1.f - Lies)) * FQuat::Slerp(FQuat::Identity, Level, FMath::Min(Q * 1.6f, 1.f));
		const FVector P = FMath::Lerp(G.From, G.To + FVector(0, 0, 35), (double)Q) + FVector(0, 0, (G.bHeli ? 60. : 380.) * FMath::Sin(Q * PI));
		G.Mesh->SetVisibility(true);
		G.Mesh->SetWorldTransform(FTransform(Spins, P, FVector(FMath::Lerp(1.f, Open, FMath::Max(Lies, Q * 0.35f)) * FMath::Max(Ends, 0.02f))));
	}

	void Store(FRing& G) { if (G.Mesh) { G.Mesh->SetVisibility(false); Spare.Add(G.Mesh); G.Mesh = nullptr; } }

	void PatchUp(ATowerActor& O)
	{
		O.Repair(); R.LinkTowers();
		++FWhistler::Repairs;
		const FVector Out = O.GetActorRightVector().RotateAngleAxis(35.f, FVector::UpVector) * (O.Girth() + 60.);
		FHelper& H = Helpers.AddDefaulted_GetRef();
		H.At = O.GetActorLocation() + Out; H.At.Z = C->Ground(Flat(H.At), O.GetActorLocation().Z + 150.f);
		H.Yaw = YawOf(Flat(-Out));
		R.Noise("WhistlerRepair", O.GetActorLocation());
		R.Fx()->Confetti(O.GetActorLocation() + FVector(0, 0, 900), 24);
	}

	/** The car hangs from the helicopter, over the road next to him, and lands with a wave. */
	void BringBack(float Dt)
	{
		ABuggyPawn* Car = R.Car();
		if (!Car) { HoistTime = -1.f; return; }
		if (!bHoisted)
		{
			bHoisted = true;
			// The closest bit of road, facing the tank.
			int32 Road = 0;
			for (int32 i = 1; i < T.Site->Near.Num(); ++i) if (T.Site->Near[i].X < T.Site->Near[Road].X) Road = i;
			const FRoad& Way2 = R.Map().Roads[Road];
			const float Along = FMath::Clamp(T.Site->Near[Road].Y, 3.f, Way2.Length() - 12.f);
			const FVector2f P = Way2.At(Along), F = Way2.Forward(Along);
			R.FoamPuff(Car->GetActorLocation(), 2.f);
			R.Noise2D("WhistlerRescue");
			Car->PlaceAt(FVector(P.X, P.Y, C->Ground(P, T.GetActorLocation().Z + 400.f)), FVector(F.X, F.Y, 0));
			Car->Toss(FVector(0, 0, HoistPull * Hoist * 0.5f));
			HeliAt = Car->GetActorLocation() + FVector(0, 0, 900); HeliYaw = YawOf(F);
			for (ATowerActor* O : R.AllTowers()) if (O != &T && !MergedTowers::Whole(R, *O) && O->IsBroken()) PatchUp(*O);
			return;
		}
		HoistTime += Dt;
		const FVector At = Car->GetActorLocation();
		HeliGoal = At + FVector(0, 0, 700); HeliUntil = C->Clock() + 2.0; bAway = true;
		HeliAt = FMath::VInterpTo(HeliAt, HeliGoal, Dt, 9.f);
		R.Fx()->Beam(HeliAt - FVector(0, 0, 60), At + FVector(0, 0, 90), 9.f, Rope, 0.1f);
		if (HoistTime < Hoist + 0.6f && (HoistTime < 1.f || Car->GetState().GroundedWheels < 2)) return;
		HoistTime = -1.f;
		R.Fx()->Splash(At, 2.f); R.Fx()->Ring(At, 2000.f, Teal, 0.8f); R.Fx()->Confetti(At + FVector(0, 0, 300), 50);
		Car->Shake(0.6f);
		Blast(At, 20.f, T.Stat("RescueDamage"), false);
	}

	void FlyHeli(float Dt)
	{
		if (B < 5) { bAway = false; return; }
		if (HoistTime >= 0.f && bHoisted) return;
		const bool bBusy = C->Clock() < HeliUntil;
		const FVector Goal = bBusy ? HeliGoal : Home(), To = Goal - HeliAt;
		if (!bBusy && To.Size() < 60.) { bAway = false; HeliAt = Goal; HeliYaw = T.GetActorRotation().Yaw + 90.f; HeliSpeed = 0.f; return; }
		bAway = true;
		const float Most = FMath::Min(4200.f, (float)To.Size() * 1.8f + 120.f);
		HeliSpeed = FMath::FInterpTo(HeliSpeed, Most, Dt, 3.f);
		HeliAt += To.GetSafeNormal() * FMath::Min((double)HeliSpeed * Dt, To.Size());
		if (To.Size2D() > 200.) HeliYaw += FMath::FindDeltaAngleDegrees(HeliYaw, YawOf(Flat(To))) * FMath::Min(Dt * 4.f, 1.f);
	}

	TArray<FGuard> Crew;
	/** The lifeguards' model knows how to carry a crowd carrier. */
	bool bLifts = false;
	TArray<FRing> Rings;
	TArray<FHelper> Helpers;
	TArray<UStaticMeshComponent*> Spare;
	FPropMemo RoofMemo[2];
	double SeenUntil = -100, HeliUntil = -100;
	int32 NextRescue = 0;
	float Clock = 0.f, HeadYaw = 0.f, EyeYaw = 0.f, EyePitch = 0.f, HopTime = 0.f;
	/** Since the car was wrecked, below 0 when it isn't. */
	float HoistTime = -1.f;
	bool bHoisted = false, bAway = false;
	FVector HeliAt = FVector::ZeroVector, HeliGoal = FVector::ZeroVector;
	float HeliYaw = 0.f, HeliSpeed = 0.f;
	UStaticMeshComponent* Loose[3] = {};
	FName LooseOf;
};

TSharedPtr<FTowerAct> MakeWhistler(ATowerActor& Tower) { return MakeShared<FWhistlerAct>(Tower); }

bool FWhistler::Rescue(ARoundGame& Round)
{
	for (FWhistlerAct* W : Posts) if (W->Where() == &Round && W->CanRescue()) { W->Fetch(); return true; }
	return false;
}

void FWhistler::RescueAgain(ARoundGame& Round) { for (FWhistlerAct* W : Posts) if (W->Where() == &Round) W->Forget(); }

FString FWhistler::Try(ARoundGame& Round, const ATowerActor& Tower, FName Enemy)
{
	for (FWhistlerAct* W : Posts) if (W->Where() == &Round && W->Is(Tower)) return W->Try(Enemy);
	return TEXT("Put him somewhere first");
}

bool FWhistler::Room(const ARoundGame& Round, FName Type)
{
	if (Type != "LifeguardPost") return true;
	// Two roads that start at the same place are one way in.
	const TArray<FRoad>& Roads = Round.Map().Roads;
	int32 Ways = 0, Have = 0;
	for (int32 i = 0; i < Roads.Num(); ++i)
	{
		bool bNew = Roads[i].Points.Num() > 0;
		for (int32 k = 0; k < i && bNew; ++k) bNew = !Roads[k].Points.Num() || FVector2f::Distance(Roads[k].Points[0], Roads[i].Points[0]) > 1500.f;
		Ways += bNew;
	}
	for (const ATowerActor* T : Round.AllTowers()) Have += T->Info->Name == Type;
	const float Each = Round.Rule("LifeguardsPerEntrance");
	return Have < FMath::Max(1, FMath::RoundToInt(Ways * (Each > 0.f ? Each : 1.f)));
}

float FWhistler::Jackets(const ATowerActor& Tower)
{
	float Share = 1.f;
	for (const FWhistlerAct* W : Posts) if (W->Where() == Tower.Game()) Share = FMath::Min(Share, W->Jacket(Tower));
	return Share;
}

void FWhistler::Draw(ARoundGame& Round, FPropArt& Art) { for (FWhistlerAct* W : Posts) if (W->Where() == &Round) W->DrawCrew(Art); }
