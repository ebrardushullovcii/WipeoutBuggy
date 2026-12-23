// Auntie Ouch, the sea urchin who runs a kindergarten. Her children lie down for a nap where surfers walk, best of all before anybody is there. Follows docs/new-towers.md.
#include "OuchAct.h"
#include "BuggyPawn.h"
#include "Components/TextRenderComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Ink(0.02f, 0.02f, 0.035f), White(0.92f, 0.9f, 0.84f), Navy(0.02f, 0.06f, 0.16f), Yellow(0.95f, 0.62f, 0.05f), Orange(0.9f, 0.3f, 0.04f), Teal(0.03f, 0.42f, 0.42f), Rose(0.85f, 0.35f, 0.4f), Wood(0.2f, 0.09f, 0.035f), Steel(0.35f, 0.38f, 0.42f);

	// ---- without the models: a black ball with white tips, and a cap that says whose it is
	TArray<FToyBit> Urchin(float Size, const FLinearColor& Cap)
	{
		TArray<FToyBit> Bits = { { TEXT("Sphere"), Ink, FVector(0, 0, 45) * Size, FVector(66, 66, 62) * Size }, { TEXT("Cone"), Cap, FVector(0, 0, 92) * Size, FVector(44, 44, 40) * Size } };
		for (int32 i = 0; i < 8; ++i)
		{
			const FRotator Out(i % 2 ? 8.f : 42.f, i * 45.f, 0);
			Bits.Add({ TEXT("Cone"), White, FVector(0, 0, 45) * Size + Out.Vector() * 42. * Size, FVector(15, 15, 30) * Size, FRotator(Out.Pitch - 90.f, Out.Yaw, 0) });
		}
		for (const float X : { -13.f, 13.f }) Bits.Add({ TEXT("Sphere"), White, FVector(X, 29, 54) * Size, FVector(15, 11, 17) * Size });
		return Bits;
	}
	const FToy Small("Urchin_Small", Urchin(1.f, Navy)), Yellows("Urchin_Yellow", Urchin(1.f, Yellow)), Sister("Urchin_Sister", Urchin(4.f, Rose));
	const FToy Beanbag("Urchin_Beanbag", { { TEXT("Sphere"), Rose, FVector(0, 0, 130), FVector(860, 860, 330) }, { TEXT("Sphere"), White, FVector(170, 120, 260), FVector(130, 130, 60) }, { TEXT("Sphere"), White, FVector(-190, -60, 265), FVector(130, 130, 60) }, { TEXT("Sphere"), Yellow, FVector(-30, 210, 235), FVector(130, 130, 60) } });

	/** Metres per second when one rolls to a surfer, and when school is out. How close a foot has to come, in cm. */
	constexpr float RollSpeed = 6.f, SchoolSpeed = 17.f, Foot = 160.f;
	/** Seconds until the car may give them a lift again, between two that drop off while it drifts, and between two steps on Big Sister. */
	constexpr float LiftEvery = 12.f, DropEvery = 0.25f, SisterRest = 0.5f;
	/** School's Out and the beanbag wait for somebody worth it. */
	constexpr int32 SchoolCrowd = 8;
	constexpr float SitHealth = 100.f, SitFalls = 0.45f, SitStays = 2.2f;

	enum class ENap : uint8 { Out, Asleep, Awake };
	struct FChild
	{
		FVector From = FVector::ZeroVector, At = FVector::ZeroVector, Bed = FVector::ZeroVector;
		float Yaw = 0.f, Time = 0.f, Way = 1.f, Slept = 0.f, Look = 0.f;
		ENap Is = ENap::Out;
		/** Over a house in one big hop, dropped by the car, and rolling to somebody right now. */
		bool bHops = false, bYellow = false, bRolls = false;
		FPropMemo Memo;
	};
	struct FSister { bool bThere = false; FVector At = FVector::ZeroVector; int32 Left = 0; float Damage = 0.f, Slept = 0.f, Time = 0.f, Yaw = 0.f; double Next = 0; FPropMemo Memo; };
	struct FSit { FVector At = FVector::ZeroVector; int32 Who = INDEX_NONE; float Time = -1.f; FPropMemo Memo; };
	struct FRoller { FVector At = FVector::ZeroVector, Way = FVector::ZeroVector; int32 To = INDEX_NONE; float Damage = 0.f, Wait = 0.f, Left = 2.4f, Look = 0.f; FPropMemo Memo; };
}

class FOuchAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void Begin() override { FShoreAct::Begin(); bStands = true; }

	virtual void TiersChanged() override
	{
		if (IsPlain()) Dress();
		T.SetBlock(400.f);
		Loop("Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		Play(bOut ? "KnockedOut" : "Revive");
		R.Noise(bOut ? "OuchOut" : "OuchVoice", T.GetActorLocation());
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		const bool bFight = R.GetPhase() == ERoundPhase::Fighting;
		const int32 Most = FMath::RoundToInt(T.Stat("NapMost") * FOuch::Many / 100.f);
		if (Wants("Clear")) { Children.Reset(); Big = FSister(); }
		if (Wants("Fill")) { for (int32 i = Count(); i < Most; ++i) Send(true); }

		// ---- to bed
		// Before a wave they take their time and leave room for more. When it starts, half of them already lie there.
		if (bFight && !bFought) for (int32 i = Count(); i < Most / 2; ++i) Send(true);
		bFought = bFight;
		if (Due("nap", T.Stat("NapEvery") * (bFight ? 1.f : 2.f)))
			for (int32 i = 0; i < FMath::Max(FMath::RoundToInt(T.Stat("NapCount")), 1) && Count() < (bFight ? Most : Most / 2); ++i) Send(false);

		// ---- Big Sister
		if (T.Stat("SisterEvery") > 0.f && !Big.bThere && Due("sister", T.Stat("SisterEvery")))
		{
			FVector At;
			if (Cluster(Here(), Reach(), 800.f, 14, At) || FindBed(false, At))
			{
				Big = FSister();
				Big.bThere = true; Big.At = At; Big.Left = FMath::RoundToInt(T.Stat("SisterHits")); Big.Damage = T.Stat("SisterDamage"); Big.Yaw = T.Dice.FRandRange(0.f, 360.f);
				R.Noise("OuchSister", At);
			}
		}

		// ---- the whole school
		const bool bNow = Wants("Moment");
		if (T.Stat("SchoolEvery") > 0.f && C->Alive() > (bNow ? 0 : SchoolCrowd) && (bNow || Due("school", T.Stat("SchoolEvery")))) SchoolsOut();

		// ---- please sit down
		if (T.Stat("SitEvery") > 0.f && Sit.Time < 0.f && (bNow || Due("look", 1.f)) && (bNow || Now() >= SitRest))
		{
			FSurfer* Best = nullptr;
			C->Near(Here(), Reach() + 1000.f, [&](FSurfer& S) { if (OnFoot(S) && (S.MaxHealth > SitHealth || S.Info->bBoss) && (!Best || S.Health > Best->Health)) Best = &S; });
			if (Best)
			{
				SitRest = Now() + Wait(T.Stat("SitEvery"));
				Sit.Who = Best->Id; Sit.At = Best->Pos; Sit.Time = 0.f;
				R.Noise("OuchSitDown", Sit.At);
			}
		}
		if (InRange.Num() && T.Every("talk", 14.f)) R.Noise("OuchVoice", T.GetActorLocation() + FVector(0, 0, 900));
	}

	/** Children who already lie somewhere work on while she is out. */
	virtual void Always(float Dt) override
	{
		const bool bFight = R.GetPhase() == ERoundPhase::Fighting;
		FOuch::Lying = 0;
		// Steps can beat people, which throws nobody out of the list, so going through it once is safe.
		for (int32 i = Children.Num() - 1; i >= 0; --i)
		{
			FChild& K = Children[i];
			K.Time += Dt;
			if (K.Is == ENap::Out)
			{
				const float Q = FMath::Min(K.Time / K.Way, 1.f);
				K.At = FMath::Lerp(K.From, K.Bed, double(Q));
				if (K.bHops) K.At.Z += 4.f * Q * (1.f - Q) * FMath::Clamp(FVector::Dist2D(K.From, K.Bed) * 0.35, 200., 1600.);
				else K.At.Z = C->Ground(FVector2f(K.At.X, K.At.Y), K.At.Z);
				if (Q >= 1.f) { K.Is = ENap::Asleep; K.Time = 0.f; K.At = K.Bed; }
				continue;
			}
			if (K.Is == ENap::Awake) { if (K.Time > 0.9f) Children.RemoveAtSwap(i); continue; }
			if (bFight) K.Slept += Dt;
			if (K.Slept > T.Stat("NapSeconds") * FOuch::Sleep / 100.f) { R.Fx()->Foam(K.At + FVector(0, 0, 40), 0.3f); Children.RemoveAtSwap(i); continue; }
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
			OnCar = FMath::Max(FMath::RoundToInt(T.Stat("LiftCount", 8.f)), 1);
			++FOuch::Lifts;
			R.Noise("OuchLift", Car.GetActorLocation());
			Play("Send"); Nudge();
		}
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
			const FName Toy = K.bYellow ? "Urchin_Yellow" : "Urchin_Small";
			// Awake, it looks cross and shrinks away while it rolls off.
			const float Size = K.Is == ENap::Awake ? 1.f - FMath::Square(K.Time / 0.9f) * 0.95f : 1.f;
			const bool bWalks = K.Is == ENap::Out || K.bRolls, bLiesDown = !bWalks && K.Is == ENap::Asleep && K.Time < 0.6f;
			FToy::Put(Art, Toy, Stand(K.At, K.Yaw + (K.Is == ENap::Awake ? K.Time * 700.f : 0.f), Size), K.Is == ENap::Awake ? "Stepped" : bWalks ? "Waddle" : bLiesDown ? "LieDown" : "Sleep", bLiesDown || K.Is == ENap::Awake ? K.Time : Sec + K.Look, &K.Memo, bWalks ? 16.f * FMath::Sin((Sec + K.Look) * 13.f) : 0.f);
			if (FOuch::bShow && K.Is == ENap::Asleep) R.Fx()->Disc(K.At, Cm("NapRadius"), White, 0.16f);
		}
		for (FRoller& K : Rollers) if (K.Wait <= 0.f) FToy::Put(Art, "Urchin_Small", Stand(K.At, YawOf(FVector2f(float(K.Way.X), float(K.Way.Y)))), "Waddle", Sec + K.Look, &K.Memo, 28.f * FMath::Sin((Sec + K.Look) * 20.f));
		if (Big.bThere)
		{
			const float Grown = 1.f + 0.43f * FMath::Clamp(Big.Damage / FMath::Max(T.Stat("SisterDamage"), 1.f) - 1.f, 0.f, 1.f);
			FToy::Put(Art, "Urchin_Sister", Stand(Big.At, Big.Yaw, FMath::Min(Big.Time / 0.4f, 1.f) * Grown), Now() < Big.Next ? "Stepped" : "Sleep", Sec, &Big.Memo);
		}
		if (Sit.Time >= 0.f) FToy::Put(Art, "Urchin_Beanbag", Stand(Sit.At, 90.f, Sit.Time < SitFalls ? 0.3f + 0.7f * Sit.Time / SitFalls : FMath::Clamp((SitStays - Sit.Time) * 4.f, 0.05f, 1.f)), Sit.Time < SitFalls ? "Idle" : "Pop", FMath::Max(Sit.Time - (Sit.Time < SitFalls ? 0.f : SitFalls), 0.f), &Sit.Memo);
		if (OnCar > 0 && R.Car())
		{
			// Three on the bumper, whoever else is along sits somewhere inside.
			const ABuggyPawn& Car = *R.Car();
			const FTransform At = Car.GetBody()->GetComponentTransform();
			const double Front = Car.Model().Box.X - 5.;
			for (int32 i = 0; i < FMath::Min(OnCar, 3); ++i)
				FToy::Put(Art, "Urchin_Small", FTransform(FPropArt::Facing(0.f), FVector(Front, (i - 1) * 62., 6.), FVector(0.62)) * FTransform(At.GetRotation(), At.GetLocation(), FVector(Car.GetSize())), "Sleep", Sec + i * 0.7f, &OnBumper[i]);
		}
		if (FOuch::bShow && !T.IsKnockedOut())
		{
			TArray<FVector> All;
			FShore::Ways(R, T.GetActorLocation(), Reach(), All);
			for (int32 i = 0; i < All.Num(); i += 2) R.Fx()->Disc(All[i], 130.f, Yellow, 0.2f);
		}
	}

protected:
	virtual void Shape(float Dt) override
	{
		Beat(Dt);
		if (!Chair) return;
		// Rocks and counts. Knocked out, the chair tips back and only the slippers stick up.
		const float Rocks = (1.f - Sunk) * 5.f * FMath::Sin(Clock * 1.7f);
		Chair->SetRelativeTransform(FTransform(Gaze(0.f, Rocks + Sunk * 72.f), FVector(0, -Sunk * 120.f, 120.f + Sunk * 40.f), FVector(1.f + 0.045f * FMath::Max(A, B))));
		Head->SetRelativeTransform(FTransform(Gaze(12.f * FMath::Sin(Clock * 0.6f), -6.f - Sunk * 10.f), FVector(0, 0, 420.f)));
		const float Oops = FMath::Sin(Bump * PI);
		ArmL->SetRelativeRotation(Gaze(0.f, 55.f + Oops * 80.f).Rotator());
		ArmR->SetRelativeRotation(Gaze(0.f, 60.f + 14.f * FMath::Sin(Clock * 4.f) * (1.f - Sunk) + Oops * 80.f).Rotator());
	}

private:
	int32 Count() const { int32 N = 0; for (const FChild& K : Children) N += !K.bYellow && K.Is != ENap::Awake; return N; }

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

	/** One more goes to bed. */
	void Send(bool bThere)
	{
		FVector Bed;
		if (!FindBed(T.Stat("TankRing") > 0.f && ++Sent % 3 == 0, Bed)) return;
		FChild& K = Children.AddDefaulted_GetRef();
		K.Bed = Bed; K.From = T.GetActorLocation() + T.GetActorRightVector() * 380.;
		K.Look = T.Dice.FRandRange(0.f, 5.f);
		K.Yaw = YawOf(FVector2f(float(Bed.X - K.From.X), float(Bed.Y - K.From.Y)));
		// They are in a hurry, or nobody would be asleep in time. Over a house or a river they hop.
		K.Way = FMath::Clamp(float(FVector::Dist2D(Bed, K.From)) / 1700.f, 1.f, 2.5f);
		K.bHops = !FShore::Straight(R, K.From, Bed);
		K.At = K.From;
		if (bThere) { K.At = Bed; K.Is = ENap::Asleep; }
		else if (T.Every("send", 1.2f)) { Play("Send"); Nudge(); R.Noise("OuchSend", T.GetActorLocation()); }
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
		if (Hops > 0.f && !S.Info->bBoss && !C->InAir(S) && (Light(S) || T.Stat("HopsBig") > 0.f) && C->CanStop(S)) { C->Stop(S, Hops, false, T.Index); S.StopClip = ESurferClip::HotFeet; }
		if (T.Stat("LimpSlow") > 0.f) C->Chill(S, T.Stat("LimpSlow"), T.Stat("LimpSeconds"), T.Index);
	}

	/** Has somebody come close to this one? */
	void Listen(FChild& K, float Dt)
	{
		const FVector2f At(K.At.X, K.At.Y);
		const float Rolls = Cm("RollReach") * FShore::Far / 100.f;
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
		const float Wide = Cm("NapRadius"), Damage = T.Stat("Damage");
		const FChild* Next = nullptr;
		if (T.Stat("HopNext") > 0.f)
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
		if (T.Every("oops", 3.f)) { Play("Oops"); Nudge(1.f); }
	}

	void SisterWakes(float Dt, bool bFight)
	{
		Big.Time += Dt;
		if (bFight) Big.Slept += Dt;
		if (Big.Slept > T.Stat("NapSeconds") * FOuch::Sleep / 100.f || Big.Left <= 0) { R.Fx()->Foam(Big.At + FVector(0, 0, 150), 0.9f); Big = FSister(); return; }
		if (Big.Time < 0.5f || Now() < Big.Next) return;
		bool bOuch = false;
		for (FSurfer* S : C->Gather(FVector2f(Big.At.X, Big.At.Y), Cm("SisterRadius")))
		{
			if (Big.Left <= 0) break;
			if (!OnFoot(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held || FMath::Abs(S->Pos.Z - Big.At.Z) > 300.) continue;
			--Big.Left; bOuch = true;
			Step(*S, Big.Damage);
			// She takes it personally.
			Big.Damage *= 1.f + T.Stat("SisterGrow");
		}
		if (!bOuch) return;
		Big.Next = Now() + SisterRest;
		R.Fx()->Burst(Big.At + FVector(0, 0, 150), 7, 0.8f, Ink, White);
		R.Noise("OuchStep", Big.At, 1.2f, 0.7f);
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
		Play("Bell"); Nudge(1.5f);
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
			const float Wide = Cm("SitRadius");
			for (FSurfer* S : C->Gather(FVector2f(Sit.At.X, Sit.At.Y), Wide))
			{
				if (!OnFoot(*S)) continue;
				if (C->CanStop(*S))
				{
					// Bosses shrug off a normal stop. Not this one, but then they get their rest like everybody.
					C->Stop(*S, T.Stat("SitSeconds"), false, T.Index, S->Info->bBoss);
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

	/** Until her model is there: a black ball with white-tipped spines in a rocking chair, with glasses and an apron. */
	void Dress()
	{
		if (!Chair)
		{
			USceneComponent* Root = T.GetRootComponent();
			for (const float X : { -390.f, 390.f }) Put(Root, TEXT("Cube"), White, FVector(X, 0, 45), FVector(16, 780, 70));
			Put(Root, TEXT("Cube"), White, FVector(0, -390, 45), FVector(780, 16, 70));
			Put(Root, TEXT("Cube"), Wood, FVector(300, 330, 130), FVector(20, 20, 260));
			Put(Root, TEXT("Cube"), Navy, FVector(300, 340, 290), FVector(270, 16, 150));
			Write(Root, TEXT("DAYS WITHOUT\nAN OUCH: 0"), FVector(300, 352, 290), 32.f, FColor(245, 235, 215));
			Chair = Joint(Root, FVector(0, 0, 120));
			for (const float X : { -190.f, 190.f }) { Put(Chair, TEXT("Cube"), Wood, FVector(X, 0, -70), FVector(30, 560, 30)); Put(Chair, TEXT("Cube"), Wood, FVector(X * 1.25f, 60, 170), FVector(40, 380, 30)); Put(Chair, TEXT("Sphere"), Teal, FVector(X * 0.6f, 330, 0), FVector(120, 190, 90)); }
			Put(Chair, TEXT("Cube"), Wood, FVector(0, -230, 330), FVector(460, 34, 660), FRotator(0, 0, 8));
			Put(Chair, TEXT("Sphere"), Ink, FVector(0, 0, 330), FVector(620, 600, 600));
			Put(Chair, TEXT("Sphere"), Teal, FVector(0, 120, 220), FVector(430, 420, 380)); // the apron
			for (int32 i = 0; i < 26; ++i)
			{
				// Spines all around, except where her face is.
				const FRotator Out(-20.f + 100.f * FMath::Frac(i * 0.618f), i * 137.5f, 0);
				if (FMath::Abs(FMath::FindDeltaAngleDegrees(Out.Yaw, 90.)) < 55. && Out.Pitch < 60.) continue;
				Spines.Add(Put(Chair, TEXT("Cone"), Ink, FVector(0, 0, 340) + Out.Vector() * 420., FVector(70, 70, 420), FRotator(Out.Pitch - 90.f, Out.Yaw, 0)));
				Put(Chair, TEXT("Cone"), White, FVector(0, 0, 340) + Out.Vector() * 575., FVector(26, 26, 140), FRotator(Out.Pitch - 90.f, Out.Yaw, 0));
			}
			Head = Joint(Chair, FVector(0, 0, 420));
			Eyes(Head, FVector(0, 285, 20), 75.f, 105.f);
			for (const float X : { -75.f, 75.f }) Put(Head, TEXT("Cylinder"), Yellow, FVector(X, 330, -35), FVector(120, 120, 8), FRotator(0, 0, 90));
			Put(Head, TEXT("Sphere"), Steel, FVector(0, -20, 300), FVector(230, 230, 200)); // the bun
			for (const float X : { -1.f, 1.f }) Put(Head, TEXT("Cylinder"), Orange, FVector(X * 60.f, -20, 340), FVector(18, 18, 330), FRotator(X * 40.f, 0, 0));
			ArmL = Joint(Chair, FVector(-290, 90, 330)); ArmR = Joint(Chair, FVector(290, 90, 330));
			for (USceneComponent* Arm : { ArmL, ArmR }) { Put(Arm, TEXT("Cylinder"), Ink, FVector(0, 0, -130), FVector(60, 60, 260)); Put(Arm, TEXT("Sphere"), White, FVector(0, 0, -275), FVector(95, 95, 95)); }
			Bag = Put(Root, TEXT("Sphere"), Rose, FVector(0, 480, 70), FVector(330, 260, 170));
		}
		// Freshly sharpened wood from Extra pointy on, iron from Steel toecaps on.
		for (UStaticMeshComponent* S : Spines) Tint(S, B >= 5 ? Steel : B >= 1 ? Wood : Ink);
		Bag->SetVisibility(B >= 6);
	}

	bool bStands = false, bFought = false;
	TArray<FChild> Children;
	TArray<FRoller> Rollers;
	FSister Big;
	FSit Sit;
	double SitRest = 0;
	int32 OnCar = 0, Sent = 0;
	FPropMemo OnBumper[3];
	// Kept alive by the tower.
	USceneComponent* Chair = nullptr, *Head = nullptr, *ArmL = nullptr, *ArmR = nullptr;
	TArray<UStaticMeshComponent*> Spines;
	UStaticMeshComponent* Bag = nullptr;
};

TSharedPtr<FTowerAct> MakeOuch(ATowerActor& Tower) { return MakeShared<FOuchAct>(Tower); }
