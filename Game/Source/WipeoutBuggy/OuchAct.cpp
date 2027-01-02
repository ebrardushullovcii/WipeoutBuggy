// Auntie Ouch, the sea urchin who runs a kindergarten. Her children lie down for a nap where surfers walk, best of all before anybody is there. Follows docs/new-towers.md. Her model is in art/urchin-tower.
#include "OuchAct.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Ink(0.02f, 0.02f, 0.035f), White(0.92f, 0.9f, 0.84f), Yellow(0.95f, 0.62f, 0.05f), Rose(0.85f, 0.35f, 0.4f);

	/** Seconds of her moves and of her children's: when the child leaves in "send", down the slide, lying down, stepped on, gone, and Big Sister's step and way out. */
	constexpr float Leaves = 0.9f, SlideSeconds = 1.4f, LiesDown = 0.8f, Stepped = 1.f, Pops = 0.4f, SisterStepped = 1.f, SisterLeaves = 1.5f;
	/** The places on the buggy's bumper, in metres in the art's axes, and how far each one is turned. These are Seat_1 to Seat_3 in urchins.blend. More don't fit without hiding the car's face. */
	struct FSeat { FVector At; float Turn; };
	const FSeat Seats[] = { { FVector(-0.5, -1.9, 0.6), 12.f }, { FVector(0, -1.97, 0.6), 0.f }, { FVector(0.5, -1.9, 0.6), -12.f } };
	constexpr int32 SeatCount = UE_ARRAY_COUNT(Seats);
	constexpr float SeatSize = 0.52f;
	/** What the F1 menu can play. */
	const FName MenuMoves[] = { "send", "oops", "bell", "wave", "asleep", "knocked_out", "revive" };
	/** What each of them sounds like. The bell rings by itself. */
	const FName MoveSounds[] = { "OuchSend", "OuchOops", NAME_None, "OuchVoice", NAME_None, "OuchOut", "OuchBack" };

	/** Metres per second when one rolls to a surfer, and when school is out. How close a foot has to come, in cm. */
	constexpr float RollSpeed = 6.f, SchoolSpeed = 17.f, Foot = 160.f;
	/** Seconds until the car may give them a lift again, between two that drop off while it drifts, and between two steps on Big Sister. */
	constexpr float LiftEvery = 12.f, DropEvery = 0.25f, SisterRest = 0.5f;
	/** School's Out and the beanbag wait for somebody worth it. */
	constexpr int32 SchoolCrowd = 8;
	constexpr float SitHealth = 100.f, SitFalls = 0.45f, SitStays = 2.2f;

	enum class ENap : uint8 { Out, Asleep, Awake, Pops };
	struct FChild
	{
		FVector From = FVector::ZeroVector, At = FVector::ZeroVector, Bed = FVector::ZeroVector;
		float Yaw = 0.f, Time = 0.f, Way = 1.f, Slept = 0.f, Look = 0.f, Wait = 0.f;
		ENap Is = ENap::Out;
		/** Over a house in one big hop, dropped by the car, rolling to somebody right now, and down the slide first. */
		bool bHops = false, bYellow = false, bRolls = false, bSlides = false;
		FPropMemo Memo;
	};
	struct FSister { bool bThere = false; FVector At = FVector::ZeroVector; int32 Left = 0; float Damage = 0.f, Slept = 0.f, Time = 0.f, Yaw = 0.f, Gone = -1.f; double Next = 0, Hit = -10; FPropMemo Memo; };
	struct FSit { FVector At = FVector::ZeroVector; int32 Who = INDEX_NONE; float Time = -1.f; FPropMemo Memo; };
	struct FRoller { FVector At = FVector::ZeroVector, Way = FVector::ZeroVector; int32 To = INDEX_NONE; float Damage = 0.f, Wait = 0.f, Left = 2.4f, Look = 0.f; FPropMemo Memo; };
}

class FOuchAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void TiersChanged() override
	{
		// The climbing frame, the school or the desks carry her, her chair and everything around it.
		Up = A >= 6 ? 1100.f : A >= 3 ? 720.f : B >= 6 ? 670.f : 0.f;
		if (const int32 I = Piece("AO_Lift"); I != INDEX_NONE) T.SetPieceBase(I, T.Pieces[I].Pivot + FVector(0, 0, Up)); // also while the game is paused
		T.SetBlock(T.Pieces.IsEmpty() ? 400.f : 0.f);
		T.SetSolid("AO_Col_Lawn", true);
		T.SetSolid("AO_Col_Chair", true, Up); T.SetSolid("AO_Col_Body", true, Up);
		T.SetSolid("P1_Col_Bunk", A >= 1, Up); T.SetSolid("P3_Col_Frame", A >= 3 && A <= 5);
		T.SetSolid("P6_Col_School", A >= 6); T.SetSolid("P6_Col_Tower", A >= 6);
		T.SetSolid("S4_Col_Chart", B >= 4, Up); T.SetSolid("S5_Col_Shoes", B == 5, Up); T.SetSolid("S6_Col_Desks", B >= 6);
		Loop(Own(A >= 6 ? "wave" : "idle"));
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		for (const FName M : MenuMoves) Halt(M);
		// She gets up from where she lies, so nothing fades in.
		if (bOut) Play(Own("knocked_out")); else Play(Own("revive"), 1.f, 0.f);
		R.Noise(bOut ? "OuchOut" : "OuchBack", T.GetActorLocation());
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		static const FName N_NapMost("NapMost"), N_Clear("Clear"), N_Fill("Fill"), N_Move("Move"), N_KnockedOut("knocked_out");
		static const FName N_Bell("bell"), N_Nap("nap"), N_NapEvery("NapEvery"), N_NapCount("NapCount"), N_SisterEvery("SisterEvery"), N_Sister("sister");
		static const FName N_Moment("Moment"), N_SchoolEvery("SchoolEvery"), N_School("school"), N_SitEvery("SitEvery"), N_Look("look"), N_SitDown("OuchSitDown");
		static const FName N_Talk("talk"), N_Voice("OuchVoice");
		const bool bFight = R.GetPhase() == ERoundPhase::Fighting;
		const int32 Most = FMath::RoundToInt(T.Stat(N_NapMost) * FOuch::Many / 100.f);
		if (Wants(N_Clear)) { Children.Reset(); Big = FSister(); }
		if (Wants(N_Fill)) { for (int32 i = Count(); i < Most; ++i) Send(true); }
		if (Wants(N_Move))
		{
			const int32 I = FMath::Clamp(FOuch::Move, 0, int32(UE_ARRAY_COUNT(MenuMoves)) - 1);
			Halt(N_KnockedOut); Play(Own(MenuMoves[I]));
			if (!MoveSounds[I].IsNone()) R.Noise(MoveSounds[I], T.GetActorLocation());
		}

		// ---- to bed
		// Before a wave they take their time and leave room for more. When it starts, half of them already lie there.
		if (bFight && !bFought) for (int32 i = Count(); i < Most / 2; ++i) Send(true);
		if (bFight && !bFought && A >= 4) Play(N_Bell); // recess
		bFought = bFight;
		if (Due(N_Nap, T.Stat(N_NapEvery) * (bFight ? 1.f : 2.f)))
			for (int32 i = 0; i < FMath::Max(FMath::RoundToInt(T.Stat(N_NapCount)), 1) && Count() < (bFight ? Most : Most / 2); ++i) Send(false, i * 0.3f);

		// ---- Big Sister
		const float SisterEveryVal = T.Stat(N_SisterEvery);
		if (SisterEveryVal > 0.f && !Big.bThere && Due(N_Sister, SisterEveryVal))
		{
			FVector At;
			if (Cluster(Here(), Reach(), 800.f, 14, At) || FindBed(false, At)) WakeSister(At);
		}

		// ---- the whole school
		const bool bNow = Wants(N_Moment);
		const float SchoolEveryVal = T.Stat(N_SchoolEvery);
		if (SchoolEveryVal > 0.f && C->Alive() > (bNow ? 0 : SchoolCrowd) && (bNow || Due(N_School, SchoolEveryVal))) SchoolsOut();

		// ---- please sit down
		const float SitEveryVal = T.Stat(N_SitEvery);
		if (SitEveryVal > 0.f && Sit.Time < 0.f && (bNow || Due(N_Look, 1.f)) && (bNow || Now() >= SitRest))
		{
			FSurfer* Best = nullptr;
			C->Near(Here(), Reach() + 1000.f, [&](FSurfer& S) { if (OnFoot(S) && (S.MaxHealth > SitHealth || S.Info->bBoss) && (!Best || S.Health > Best->Health)) Best = &S; });
			if (Best)
			{
				SitRest = Now() + Wait(SitEveryVal);
				Sit.Who = Best->Id; Sit.At = Best->Pos; Sit.Time = 0.f;
				R.Noise(N_SitDown, Sit.At);
			}
		}
		if (InRange.Num() && T.Every(N_Talk, 14.f)) R.Noise(N_Voice, T.GetActorLocation() + FVector(0, 0, 900));
	}

	/** Children who already lie somewhere work on while she is out. */
	virtual void Always(float Dt) override
	{
		static const FName N_NapSeconds("NapSeconds");
		const bool bFight = R.GetPhase() == ERoundPhase::Fighting;
		const float MaxNap = T.Stat(N_NapSeconds) * FOuch::Sleep / 100.f;
		FOuch::Lying = 0;
		// Steps can beat people, which throws nobody out of the list, so going through it once is safe.
		for (int32 i = Children.Num() - 1; i >= 0; --i)
		{
			FChild& K = Children[i];
			if (K.Wait > 0.f) { K.Wait -= Dt; continue; } // still gets a kiss
			K.Time += Dt;
			if (K.Is == ENap::Out)
			{
				const float Down = K.bSlides ? SlideSeconds : 0.f;
				if (K.Time < Down) { K.At = OnSlide(K.Time / Down, &K.Yaw); continue; }
				if (K.bSlides) { K.bSlides = false; K.Time -= Down; K.Yaw = YawOf(FVector2f(float(K.Bed.X - K.From.X), float(K.Bed.Y - K.From.Y))); }
				const float Q = FMath::Min(K.Time / K.Way, 1.f);
				K.At = FMath::Lerp(K.From, K.Bed, double(Q));
				if (K.bHops) K.At.Z += 4.f * Q * (1.f - Q) * FMath::Clamp(FVector::Dist2D(K.From, K.Bed) * 0.35, 200., 1600.);
				else K.At.Z = FMath::Max(double(C->Ground(FVector2f(K.At.X, K.At.Y), K.At.Z)), K.From.Z - 750. * K.Time * K.Time); // jumps off her lap
				if (Q >= 1.f) { K.Is = ENap::Asleep; K.Time = 0.f; K.At = K.Bed; }
				continue;
			}
			if (K.Is == ENap::Awake) { if (K.Time > Stepped) Children.RemoveAtSwap(i); continue; }
			if (K.Is == ENap::Pops) { if (K.Time > Pops) { R.Fx()->Foam(K.At + FVector(0, 0, 40), 0.3f); Children.RemoveAtSwap(i); } continue; }
			if (bFight) K.Slept += Dt;
			if (K.Slept > MaxNap) { K.Is = ENap::Pops; K.Time = 0.f; K.bRolls = false; continue; }
			if (bFight || C->Alive()) Listen(K, Dt);
		}
		if (Big.bThere) SisterWakes(Dt, bFight);
		if (Sit.Time >= 0.f) SitDown(Dt);
		for (int32 i = Rollers.Num() - 1; i >= 0; --i) if (Roll(Rollers[i], Dt)) Rollers.RemoveAtSwap(i);
		FOuch::Lying = Count();
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const bool bAsked = Wants("Lift");
		if (OnCar <= 0 && (bAsked || (FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) < Cm("LiftReach") && T.Every("lift", LiftEvery))))
		{
			OnCar = FMath::Clamp(FMath::RoundToInt(T.Stat("LiftCount", float(SeatCount))), 1, SeatCount);
			++FOuch::Lifts;
			R.Noise("OuchLift", Car.GetActorLocation());
			Play("send");
		}
		if (const bool bNap = Wants("NapHere"), bSister = Wants("SisterHere"), bSit = Wants("SitHere"); bNap || bSister || bSit)
		{
			const FVector At = Car.GetActorLocation() + Car.GetActorForwardVector().GetSafeNormal2D() * (bNap ? 900. : 1500.);
			const FVector On(At.X, At.Y, C->Ground(FVector2f(At.X, At.Y), At.Z + 200.));
			if (bNap) Drop(On, Car.GetActorLocation());
			if (bSister) WakeSister(On, 9.f);
			if (bSit) { Sit = FSit(); Sit.At = On; Sit.Time = 0.f; }
		}
		if (Wants("Hop")) for (FSurfer* S : C->Gather(FVector2f(Car.GetActorLocation().X, Car.GetActorLocation().Y), 3000.f)) if (OnFoot(*S) && !S->Info->bBoss) { C->Stop(*S, 3.f, false, T.Index, true); S->StopClip = ESurferClip::Hop; }
		// They fall off when it gets wild.
		const FBuggyState& Its = Car.GetState();
		if (OnCar > 0 && Its.bDrifting && Its.GroundedWheels > 0 && T.Every("drop", DropEvery))
		{
			--OnCar;
			Drop(Car.GetActorLocation() + FVector(T.Dice.FRandRange(-200.f, 200.f), T.Dice.FRandRange(-200.f, 200.f), 0), Car.GetActorLocation());
		}
	}

	virtual FString CarLanded(const FBuggyLanding& L, int32 Flips) override
	{
		if (OnCar <= 0 || !R.Car() || (Flips == 0 && L.AirTime < 0.7f)) return FString();
		const int32 N = OnCar;
		OnCar = 0;
		const FVector At = R.Car()->GetActorLocation();
		for (int32 i = 0; i < N; ++i) { const float Round = 2.f * PI * i / N; Drop(At + FVector(FMath::Cos(Round), FMath::Sin(Round), 0) * 480., At); }
		return FString::Printf(TEXT(", %d naps"), N);
	}

	virtual void Draw(FPropArt& Art) override
	{
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		for (FChild& K : Children)
		{
			if (K.Wait > 0.f) continue;
			// Asleep, unless something else is going on.
			const bool bLies = K.Is == ENap::Asleep && K.Time < LiesDown;
			FName Clip = bLies ? "Urchin_LieDown" : "Urchin_Sleep";
			float Time = bLies ? K.Time : K.Time - LiesDown;
			if (K.Is == ENap::Awake) { Clip = "Urchin_Stepped"; Time = K.Time; } // looks cross and rolls away
			else if (K.Is == ENap::Pops) { Clip = "Urchin_Pop"; Time = K.Time; }
			else if (K.Is == ENap::Out || K.bRolls) { Clip = K.bSlides ? "Urchin_Ride" : "Urchin_Waddle"; Time = Sec + K.Look; }
			Art.Put(K.bYellow ? "Urchin_Yellow" : "Urchin_Small", Stand(K.At, K.Yaw), Clip, Time, &K.Memo);
			if (FOuch::bShow && K.Is == ENap::Asleep) R.Fx()->Disc(K.At, Cm("NapRadius"), White, 0.16f);
		}
		for (FRoller& K : Rollers) if (K.Wait <= 0.f) Art.Put("Urchin_Small", Stand(K.At, YawOf(FVector2f(float(K.Way.X), float(K.Way.Y)))), "Urchin_Waddle", (Sec + K.Look) * 2.f, &K.Memo);
		if (Big.bThere)
		{
			const float Since = float(Now() - Big.Hit), Grown = 1.f + 0.45f * FMath::Clamp(Big.Damage / FMath::Max(T.Stat("SisterDamage"), 1.f) - 1.f, 0.f, 1.f);
			const bool bHit = Since < SisterStepped, bGoes = Big.Gone >= 0.f;
			Art.Put("Urchin_Sister", Stand(Big.At, Big.Yaw, FMath::Min(Big.Time / 0.4f, 1.f) * Grown), bGoes ? "Sister_Leave" : bHit ? "Sister_Stepped" : "Sister_Idle", bGoes ? Big.Gone : bHit ? Since : Sec, &Big.Memo);
		}
		// It isn't a beanbag.
		if (Sit.Time >= 0.f) Art.Put(Sit.Time < SitFalls ? "Urchin_Beanbag" : "Urchin_Beanbag_Popped", Stand(Sit.At, 90.f, Sit.Time < SitFalls ? 0.3f + 0.7f * Sit.Time / SitFalls : FMath::Clamp((SitStays - Sit.Time) * 4.f, 0.05f, 1.f)), NAME_None, 0.f, &Sit.Memo);
		if (OnCar > 0 && R.Car())
		{
			// Only the buggy has measured places. On other cars they go by how long, how high and how narrow the car is.
			const FCarModel& M = R.Car()->Model();
			const FTransform Body = R.Car()->GetBody()->GetComponentTransform();
			const FVector Fit(100. * M.PartSize, -M.Box.X / 1.9, (M.HullHeight - 22.) / 0.6);
			for (int32 i = 0; i < OnCar; ++i)
			{
				const FTransform At = FTransform(FRotator(0, -Seats[i].Turn, 0), Seats[i].At * Fit, FVector(SeatSize * M.PartSize)) * Body;
				Art.Put("Urchin_Yellow", At, "Urchin_Ride", Sec + i * 0.55f, &OnBumper[i]);
				Art.Put("Urchin_SeatBelt", At, NAME_None, 0.f, &Belts[i]);
			}
		}
		if (FOuch::bShow && !T.IsKnockedOut())
		{
			TArray<FVector> All;
			FShore::Ways(R, T.GetActorLocation(), Reach(), All);
			for (int32 i = 0; i < All.Num(); i += 2) R.Fx()->Disc(All[i], 130.f, Yellow, 0.2f);
		}
	}

protected:
	virtual void Shape(float Dt) override { if (const int32 I = Piece("AO_Lift"); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, Up)); }
	virtual void OnEvent(FName Move, FName Event) override { if (Move == "bell") R.Noise("OuchBell", Spot(A >= 6 ? "P6_Bell" : "P4_Bell")); }

private:
	int32 Count() const { int32 N = 0; for (const FChild& K : Children) N += !K.bYellow && K.Is != ENap::Awake && K.Is != ENap::Pops; return N; }

	/** On her throne she can't rock as far, so some moves have a second version. */
	static FName Throne(FName Move) { return FName(*(Move.ToString() + TEXT("_throne"))); }
	FName Own(FName Move) const { return B >= 6 && AllMoves() && AllMoves()->Find(Throne(Move)) ? Throne(Move) : Move; }
	void Halt(FName Move) { StopMove(Move); StopMove(Throne(Move)); }

	/** From the top of the spiral slide to the end, from 0 to 1. The same curve as slide_path in the art's parts.json. */
	FVector OnSlide(float Q, float* Yaw = nullptr) const
	{
		const float Round = 420.f * Q, Wide = 504.f - 162.f * FMath::Clamp((Q * 56.f - 18.f) / 31.f, 0.f, 1.f);
		if (Yaw) *Yaw = T.GetActorRotation().Yaw + Round + 90.f;
		return T.GetActorTransform().TransformPositionNoScale(FVector(FMath::Cos(FMath::DegreesToRadians(Round)) * Wide, FMath::Sin(FMath::DegreesToRadians(Round)) * Wide, 690.f - 710.f * Q + 72.f * Q * Q));
	}

	/** A place on somebody's way, as far from the others as possible. */
	bool FindBed(bool bTank, FVector& Out)
	{
		TArray<FVector> All;
		if (bTank) FShore::Ways(R, FVector(R.Map().Tank.X, R.Map().Tank.Y, 0), Cm("TankRing"), All);
		if (All.IsEmpty()) FShore::Ways(R, T.GetActorLocation(), Reach(), All);
		double Far = -1.;
		for (int32 k = 0; k < 5 && All.Num(); ++k)
		{
			const FVector P = All[T.Dice.RandHelper(All.Num())];
			const FVector2f Q(float(P.X) + T.Dice.FRandRange(-400.f, 400.f), float(P.Y) + T.Dice.FRandRange(-400.f, 400.f));
			float Z;
			if (!FShore::CanStand(R, Q, P.Z + 100.f, Z)) continue;
			const FVector At(Q.X, Q.Y, Z);
			double Closest = 1e12;
			for (const FChild& K : Children) Closest = FMath::Min(Closest, FVector::DistSquared2D(K.Bed, At));
			if (Closest > Far) { Far = Closest; Out = At; }
		}
		return Far >= 0.;
	}

	/** One more goes to bed. Late: seconds behind the first one of this group. */
	void Send(bool bThere, float Late = 0.f)
	{
		FVector Bed;
		if (!FindBed(T.Stat("TankRing") > 0.f && ++Sent % 3 == 0, Bed)) return;
		FChild& K = Children.AddDefaulted_GetRef();
		// Out of her arms, or down the slide as long as there is one.
		K.bSlides = !bThere && A >= 3 && A <= 5;
		K.Bed = Bed; K.From = K.bSlides ? OnSlide(1.f) : T.GetActorTransform().TransformPositionNoScale(FVector(0, 500, 305 + Up));
		K.Wait = bThere ? 0.f : Leaves + Late;
		K.Look = T.Dice.FRandRange(0.f, 5.f);
		K.Yaw = YawOf(FVector2f(float(Bed.X - K.From.X), float(Bed.Y - K.From.Y)));
		// They are in a hurry, or nobody would be asleep in time. Over a house or a river they hop.
		K.Way = FMath::Clamp(float(FVector::Dist2D(Bed, K.From)) / 1700.f, 1.f, 2.5f);
		K.bHops = !FShore::Straight(R, FVector(K.From.X, K.From.Y, T.GetActorLocation().Z), Bed);
		K.At = K.From;
		if (bThere) { K.At = Bed; K.Is = ENap::Asleep; K.Time = LiesDown + K.Look; }
		else if (T.Every("send", 1.2f)) { Play("send"); R.Noise("OuchSend", T.GetActorLocation()); }
	}

	void Drop(const FVector& Bed, const FVector& From)
	{
		float Z;
		if (!FShore::CanStand(R, FVector2f(Bed.X, Bed.Y), From.Z + 60.f, Z)) return;
		FChild& K = Children.AddDefaulted_GetRef();
		K.bYellow = K.bHops = true;
		K.From = K.At = From; K.Bed = FVector(Bed.X, Bed.Y, Z); K.Way = 0.45f;
		K.Look = T.Dice.FRandRange(0.f, 5.f); K.Yaw = T.Dice.FRandRange(0.f, 360.f);
	}

	/** Somebody stepped on an urchin. Bosses feel it, but don't hop. */
	void Step(FSurfer& S, float Damage)
	{
		++FOuch::Steps;
		C->Hurt(S, Damage * FShore::Hits / 100.f, Me());
		if (S.bDead) return;
		const float Hops = T.Stat("HopSeconds") * FOuch::Hop / 100.f;
		if (Hops > 0.f && !S.Info->bBoss && !C->InAir(S) && (Light(S) || T.Stat("HopsBig") > 0.f) && C->CanStop(S)) { C->Stop(S, Hops, false, T.Index); S.StopClip = ESurferClip::Hop; }
		if (T.Stat("LimpSlow") > 0.f) C->Chill(S, T.Stat("LimpSlow"), T.Stat("LimpSeconds"), T.Index);
	}

	/** Has somebody come close to this one? */
	void Listen(FChild& K, float Dt)
	{
		static const FName N_RollReach("RollReach"), N_NapRadius("NapRadius"), N_Damage("Damage"), N_HopNext("HopNext");
		const FVector2f At(K.At.X, K.At.Y);
		const float Rolls = Cm(N_RollReach) * FShore::Far / 100.f;
		const FSurfer* Close = nullptr;
		float Best = 1e9f;
		C->Near(At, FMath::Max(Rolls, Foot), [&](FSurfer& S)
		{
			// Whoever flies past hasn't stepped on anything yet.
			if (!OnFoot(S) || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || FMath::Abs(S.Pos.Z - K.At.Z) > 250.) return;
			if (const float D = FVector2f::Distance(S.Flat(), At); D < Best) { Best = D; Close = &S; }
		});
		K.bRolls = Close && Best > Foot;
		if (!Close) return;
		if (K.bRolls)
		{
			const FVector2f D = (Close->Flat() - At).GetSafeNormal() * RollSpeed * 100.f * Dt;
			K.At.X += D.X; K.At.Y += D.Y; K.At.Z = C->Ground(FVector2f(K.At.X, K.At.Y), K.At.Z);
			K.Bed = K.At; K.Yaw = YawOf(D);
			return;
		}
		// Ouch. Everybody around it gets some of the spines.
		K.Is = ENap::Awake; K.Time = 0.f; K.bRolls = false;
		const float Wide = Cm(N_NapRadius), Damage = T.Stat(N_Damage);
		const FChild* Next = nullptr;
		if (T.Stat(N_HopNext) > 0.f)
		{
			double Least = FMath::Square(700.);
			for (const FChild& O : Children) if (O.Is == ENap::Asleep) if (const double D = FVector::DistSquared2D(O.At, K.At); D < Least) { Least = D; Next = &O; }
		}
		const FVector Bed = Next ? Next->At : FVector::ZeroVector;
		for (FSurfer* S : C->Gather(At, Wide))
		{
			if (!OnFoot(*S)) continue;
			Step(*S, Damage);
			if (S->bDead || !Next || !Light(*S) || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly) continue;
			// In the air for 0.7 seconds, and then a bit of sliding: fast enough to end up on the next one.
			const FVector2f To = FVector2f(Bed.X, Bed.Y) - S->Flat();
			const float V = 1500.f * (FMath::Sqrt(0.49f + 4.f * To.Size() / 3000.f) - 0.7f);
			const FVector2f D = To.GetSafeNormal() * V;
			C->KnockDown(*S, FVector(D.X, D.Y, 525.f));
		}
		R.Fx()->Burst(K.At + FVector(0, 0, 50), 5, 0.5f, Ink, White);
		if (T.Every("ouch", 0.12f)) R.Noise("OuchStep", K.At);
		if (!T.IsKnockedOut() && T.Every("oops", 3.f)) { Play(Own("oops")); R.Noise("OuchOops", T.GetActorLocation() + FVector(0, 0, 900)); }
	}

	/** For the F1 menu so many steps are enough. */
	void WakeSister(const FVector& At, float Steps = 0.f)
	{
		Big = FSister();
		Big.bThere = true; Big.At = At; Big.Left = FMath::RoundToInt(T.Stat("SisterHits", Steps)); Big.Damage = T.Stat("SisterDamage"); Big.Yaw = T.Dice.FRandRange(0.f, 360.f);
		R.Noise("OuchSister", At);
	}

	void SisterWakes(float Dt, bool bFight)
	{
		Big.Time += Dt;
		if (Big.Gone >= 0.f)
		{
			Big.Gone += Dt;
			if (Big.Gone > SisterLeaves) { R.Fx()->Foam(Big.At + FVector(0, 0, 60), 0.9f); Big = FSister(); }
			return;
		}
		if (bFight) Big.Slept += Dt;
		if (Big.Slept > T.Stat("NapSeconds") * FOuch::Sleep / 100.f || Big.Left <= 0) { if (Now() > Big.Hit + SisterStepped) Big.Gone = 0.f; return; }
		if (Big.Time < 0.5f || Now() < Big.Next) return;
		bool bOuch = false;
		for (FSurfer* S : C->Gather(FVector2f(Big.At.X, Big.At.Y), Cm("SisterRadius", 4.5f)))
		{
			if (Big.Left <= 0) break;
			if (!OnFoot(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held || FMath::Abs(S->Pos.Z - Big.At.Z) > 300.) continue;
			--Big.Left; bOuch = true;
			Step(*S, Big.Damage);
			// She takes it personally.
			Big.Damage *= 1.f + T.Stat("SisterGrow");
		}
		if (!bOuch) return;
		Big.Hit = Now(); Big.Next = Big.Hit + SisterRest;
		R.Fx()->Burst(Big.At + FVector(0, 0, 150), 7, 0.8f, Ink, White);
		R.Noise("OuchSisterStep", Big.At);
	}

	/** Forty of them, right through the middle of the thickest crowd. Nobody is asked twice as long as there are others. */
	void SchoolsOut()
	{
		FVector Mid;
		const float Wide = Cm("SchoolRadius", 22.f);
		if (!Cluster(FVector2f(R.Map().Tank.X, R.Map().Tank.Y), 60000.f, Wide, 14, Mid)) return;
		TArray<FSurfer*> Crowd = C->Gather(FVector2f(Mid.X, Mid.Y), Wide);
		Crowd.RemoveAll([this](const FSurfer* S) { return !OnFoot(*S); });
		if (Crowd.IsEmpty()) return;
		const float Way = T.Dice.FRandRange(0.f, 2.f * PI);
		const FVector Dir(FMath::Cos(Way), FMath::Sin(Way), 0), Beside(-Dir.Y, Dir.X, 0);
		const int32 N = FMath::RoundToInt(T.Stat("SchoolCount", 40.f));
		for (int32 i = 0; i < N; ++i)
		{
			FRoller& K = Rollers.AddDefaulted_GetRef();
			K.To = Crowd[i % Crowd.Num()]->Id;
			K.Damage = T.Stat("SchoolDamage") * (i < Crowd.Num() ? 1.f : 0.5f);
			K.Wait = 0.03f * (i % 10); K.Look = T.Dice.FRandRange(0.f, 5.f);
			K.Way = Dir;
			K.At = Mid - Dir * double(Wide * 0.7f) + Beside * double(T.Dice.FRandRange(-Wide, Wide) * 0.8f);
			K.At.Z = C->Ground(FVector2f(K.At.X, K.At.Y), Mid.Z + 200.f);
		}
		Play("bell");
		R.Noise("OuchSchool", Mid, 1.3f);
	}

	/** True when it is done. */
	bool Roll(FRoller& K, float Dt)
	{
		if (K.Wait > 0.f) { K.Wait -= Dt; return false; }
		K.Left -= Dt;
		FSurfer* S = K.To == INDEX_NONE ? nullptr : Find(K.To);
		if (S)
		{
			const FVector To = S->Pos - K.At;
			K.Way = To.GetSafeNormal2D();
			if (To.Size2D() < Foot) { K.To = INDEX_NONE; K.Left = FMath::Min(K.Left, 0.5f); if (OnFoot(*S)) Step(*S, K.Damage); if (T.Every("ouch", 0.12f)) R.Noise("OuchStep", K.At); }
		}
		else K.To = INDEX_NONE;
		K.At += K.Way * double(SchoolSpeed * 100.f * Dt);
		K.At.Z = C->Ground(FVector2f(K.At.X, K.At.Y), K.At.Z);
		return K.Left <= 0.f;
	}

	void SitDown(float Dt)
	{
		const float Was = Sit.Time;
		Sit.Time += Dt;
		if (Sit.Time < SitFalls) { if (const FSurfer* S = Find(Sit.Who)) Sit.At = S->Pos; } // it comes up right under him
		if (Was < SitFalls && Sit.Time >= SitFalls)
		{
			const float Wide = Cm("SitRadius", 9.f);
			for (FSurfer* S : C->Gather(FVector2f(Sit.At.X, Sit.At.Y), Wide))
			{
				if (!OnFoot(*S)) continue;
				if (C->CanStop(*S))
				{
					// Bosses shrug off a normal stop. Not this one, but then they get their rest like everybody.
					C->Stop(*S, T.Stat("SitSeconds", 3.f), false, T.Index, S->Info->bBoss);
					S->StopClip = ESurferClip::Dazed;
					if (S->Info->bBoss) S->StaggerRest = S->StopUntil + R.Rule("StunRestSeconds");
				}
				C->Hurt(*S, Hits("SitDamage") * (S->Id == Sit.Who ? 1.f : 0.4f), Me());
			}
			R.Fx()->Burst(Sit.At + FVector(0, 0, 150), 26, 1.6f, Rose, Ink);
			R.Fx()->Ring(Sit.At, Wide, Rose, 0.45f);
			R.Noise("OuchSitPop", Sit.At, 1.3f);
		}
		if (Sit.Time > SitStays) Sit.Time = -1.f;
	}

	bool bFought = false;
	/** How high the lift is, in cm. */
	float Up = 0.f;
	TArray<FChild> Children;
	TArray<FRoller> Rollers;
	FSister Big;
	FSit Sit;
	double SitRest = 0;
	int32 OnCar = 0, Sent = 0;
	FPropMemo OnBumper[SeatCount], Belts[SeatCount];
};

TSharedPtr<FTowerAct> MakeOuch(ATowerActor& Tower) { return MakeShared<FOuchAct>(Tower); }
