// Norbert, the narwhal with the signs. Whoever reads one takes a detour past your other towers. Later a bus comes too. Follows docs/new-towers.md.
#include "NorbertAct.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

class FNorbertAct;

namespace
{
	const FLinearColor Green(0.f, 0.17f, 0.075f), White(0.92f, 0.9f, 0.84f), Concrete(0.36f, 0.35f, 0.33f), Yellow(1.f, 0.62f, 0.02f);

	/** Three texts, so a rain of signs doesn't look like a copy. Their arrows point along +X, not to the front like everything else. */
	const FName Signs[] = { "Sign_Ground", "Sign_Ground_2", "Sign_Ground_3" };
	/** Seconds into Point: his fin has the big arrow, and it is where it should be. The move adds the wobble. */
	constexpr float Grabs = 0.24f, Points = 0.45f;
	/** Seconds into Hail: the bus leaves, and the big red button is down. Seconds into the two ways to be knocked out: his sign pops up. */
	constexpr float Leaves = 0.55f, SignPops = 1.2f;
	/** One turn of a wheel in cm, and the seconds that takes in the clip. */
	constexpr float WheelTurn = 480.f, WheelTakes = 0.5f;
	/** On top of the bus station everything of him is higher. */
	constexpr float Station = 460.f;
	const FName Lifted[] = { "NB_Bucket", "S1_Machine", "S2_Post", "S2_Rack" };
	/** The four wrong clocks: which way their faces look, and degrees a second of the long hand. One runs backwards. */
	const FVector Faces[] = { FVector(0, 1, 0), FVector(1, 0, 0), FVector(0, -1, 0), FVector(-1, 0, 0) };
	constexpr float Hands[] = { 24.f, -70.f, 130.f, 9.f };
	const TCHAR* const MoveNames[] = { TEXT("Point"), TEXT("Explain"), TEXT("Hail"), TEXT("KnockedOut"), TEXT("Revive") };
	/** What each of them sounds like. */
	const FName MoveSounds[] = { "NorbertArrow", "NorbertVoice", "NorbertBus", "NorbertOut", "NorbertBack" };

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
	constexpr float BusSpeed = 2600.f, BusHalf = 490.f, BusStops = 0.8f;
	constexpr int32 KnotCrowd = 6, BusCrowd = 2, RushCrowd = 8;

	/** People who read the same sign. */
	struct FGroup { FName Sign; FVector At = FVector::ZeroVector; FVector2f Dir = FVector2f(1, 0); float Length = 0.f, Pace = 400.f; double Starts = 0, Laps = 0, Walks = 0, Ends = 0; };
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
		Girth = 460.f;
		Loop("Idle");
		for (const FName L : Lifted) if (const int32 I = Piece(L); I != INDEX_NONE) T.SetPieceBase(I, T.Pieces[I].Pivot + FVector(0, 0, B >= 6 ? Station : 0.f)); // also while the game is paused
		Bump(!T.IsKnockedOut());
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		// With a merry-go-round, a shelter or a motorway on him he can't fall over, so he nods off standing up.
		const bool bFalls = Falls();
		if (bOut) Play(bFalls ? "KnockedOut" : "KnockedOut_Big");
		else { StopMove("KnockedOut"); StopMove("KnockedOut_Big"); Play(bFalls ? "Revive" : "Revive_Big", 1.f, 0.f); }
		Bump(!bOut);
		R.Noise(!bOut ? "NorbertBack" : bFalls ? "NorbertOut" : "NorbertNods", T.GetActorLocation());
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
		if (Wants("Move")) Try();
		if (Wants("Look") && R.Car()) { const FVector F = R.Car()->GetActorForwardVector(); Hint(FVector2f(float(F.X), float(F.Y)).GetSafeNormal()); NextPoint = 0; }
		for (int32 i = Groups.Num() - 1; i >= 0; --i) if (Now() > Groups[i]->Ends) Groups.RemoveAt(i);

		// ---- this way, please
		if (Now() >= NextPoint) NextPoint = Now() + (Point() ? Wait(T.Stat("PointEvery")) : 0.5f);

		// ---- old signs fall off
		FVector To = FVector::ZeroVector;
		const bool bSignNow = Wants("Sign");
		if ((bSignNow || T.Cooldown <= 0.f) && Cluster(Here(), Reach(), Cm("SplashRadius"), 6, To))
		{
			Rest();
			FThrown P;
			P.Piece = Signs[T.Dice.RandHelper(3)]; P.From = Spot("NB_Big") + FVector(0, 0, 250); P.To = To;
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
		const bool bNow = Wants("Moment"), bBig = Wants("BigBus"), bBusNow = Wants("Bus") || bBig;
		if (T.Stat("KnotEvery") > 0.f && C->Alive() > (bNow ? 0 : KnotCrowd) && (bNow || Due("knot", T.Stat("KnotEvery")))) Knot();

		// ---- the number 9
		const float Usual = T.Stat("BusEvery");
		if ((bBusNow || Usual > 0.f) && C->Alive() > (bBusNow ? 0 : BusCrowd) && (bBusNow || Now() >= NextBus))
		{
			NextBus = Now() + 0.5;
			if (Cluster(Here(), Reach(), 500.f, 8, To)) { NextBus = Now() + Wait(FMath::Max(Usual, 1.f)); SendBus(To, bBig); }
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
			if (G->Ends > Now()) Art.Put(G->Sign, FTransform(FRotator(0, YawOf(G->Dir), 0), G->At, FVector(Pop)));
			// It floats ahead of them and sways, a hand's height above everybody.
			if (Now() > G->Walks) Art.Put("Guide_Umbrella", FTransform(FRotator(8.f * FMath::Sin(Sec * 2.1f), Sec * 25.f, 8.f * FMath::Sin(Sec * 1.7f)), G->At + Dir * double(FMath::Min(G->Pace * float(Now() - G->Walks) + 250.f, G->Length)) + FVector(0, 0, 340 + 25 * FMath::Sin(Sec * 3.f))));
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
			Art.Put(Its.bBig ? "Bus_Double" : "Bus", Stand(FVector(At.X, At.Y, Its.Z), YawOf(Its.Dir)), "Drive", Its.Done / WheelTurn * WheelTakes, &Its.Memo);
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
		const bool bOut = T.IsKnockedOut();
		if (B >= 6) for (const FName L : Lifted) if (const int32 I = Piece(L); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, Station));
		// The big arrow says WATER TANK and never points there. He flicks it with his fin, and the wobble is part of the move. While he is knocked out it belongs to the move alone.
		if (FNorbert::bWithCar && R.Car() && !bOut) { const FVector F = R.Car()->GetActorForwardVector(); Yaw = FlickFrom = Aim = float(YawOf(FVector2f(float(F.X), float(F.Y))) - T.GetActorRotation().Yaw); }
		const float Flick = Playing("Point");
		if (Flick < 0.f || Flick >= Points) Yaw = Aim; else if (Flick > Grabs) Yaw = FlickFrom + FMath::FindDeltaAngleDegrees(FlickFrom, Aim) * FMath::SmoothStep(Grabs, Points, Flick);
		Ours = FMath::FInterpConstantTo(Ours, bOut ? 0.f : 1.f, Dt, 1.5f);
		Turn("NB_Big", FQuat(FVector::UpVector, FMath::DegreesToRadians(FMath::UnwindDegrees(Yaw) * Ours)));

		// ---- what always moves. It stands still while he is knocked out
		if (!bOut) Spun = FMath::Fmod(Spun + Dt * FNorbert::Turning / 100.f, 3600.f);
		Turn("S3_Ring", FQuat(FVector::UpVector, FMath::DegreesToRadians(Spun * 14.f)));
		Turn("S3_Carousel", FQuat(FVector::UpVector, FMath::DegreesToRadians(-Spun * 26.f)));
		// The rack of postcards gets a quarter turn now and then.
		Turn("S2_Cards", FQuat(FVector::UpVector, HALF_PI * (FMath::FloorToFloat(Spun / 5.f) + FMath::SmoothStep(4.2f, 5.f, FMath::Fmod(Spun, 5.f)))));
		static const FName Long[] = { "R6_Minute_1", "R6_Minute_2", "R6_Minute_3", "R6_Minute_4" }, Short[] = { "R6_Hour_1", "R6_Hour_2", "R6_Hour_3", "R6_Hour_4" };
		for (int32 i = 0; i < 4; ++i)
		{
			Turn(Long[i], FQuat(Faces[i], FMath::DegreesToRadians(Spun * Hands[i])));
			Turn(Short[i], FQuat(Faces[i], FMath::DegreesToRadians(Spun * Hands[i] / 12.f)));
		}

		// ---- the big red button goes in while he sends a bus
		const float Sends = Playing("Hail"), In = Sends < Leaves ? 0.f : FMath::Clamp(1.f - FMath::Abs(Sends - Leaves - 0.15f) / 0.15f, 0.f, 1.f);
		if (const int32 I = Piece("R4_Button"); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(-0.157, -0.983, -0.098) * 30. * In);

		Show("NB_Mouth_Talk", Sends >= 0.f || Playing("Explain") >= 0.f);
		Show("NB_KO_Sign", Playing("KnockedOut") > SignPops || Playing("KnockedOut_Big") > SignPops || Playing("Revive") >= 0.f || Playing("Revive_Big") >= 0.f);
		if (!C->Special.Sleeps(T)) return;
		// Asleep his lids are as they are when he is knocked out, and the nightcap goes where his cap is.
		Show("R3_Cap", false);
		if (const FTowerMove* Shut = AllMoves() ? AllMoves()->Find("KnockedOut_Big") : nullptr)
			for (const FName Lid : { FName("NB_Lid_L"), FName("NB_Lid_R") })
				if (const int32 I = Piece(Lid); I != INDEX_NONE) if (const FMoveTrack* K = Shut->Parts.Find(Lid)) K->Into(Pose[I], 1e6f, 1.f);
	}

private:
	/** Only with little on him. */
	bool Falls() const { return A <= 2 && B <= 2; }

	/** What the car bumps into. Nothing while he lies on his back. */
	void Bump(bool bOn)
	{
		const bool bStands = bOn || !Falls(), bUp = B >= 6;
		T.SetBlock(T.Pieces.IsEmpty() ? 400.f : 0.f);
		T.SetSolid("Norbert_Col_Bucket", bStands && !bUp); T.SetSolid("Norbert_Col_Body", bStands && !bUp);
		T.SetSolid("Norbert_Col_Bucket_Up", bUp); T.SetSolid("Norbert_Col_Body_Up", bUp); T.SetSolid("Norbert_Col_Station", bUp);
		T.SetSolid("Norbert_Col_Machine", A >= 1 && A <= 5 && !bUp); T.SetSolid("Norbert_Col_Telescope", A >= 2 && A <= 5 && !bUp);
		T.SetSolid("Norbert_Col_Rack", A >= 2 && A <= 5 && B <= 2); T.SetSolid("Norbert_Col_Rack_Low", A == 2 && B >= 3 && B <= 5);
		T.SetSolid("Norbert_Col_Stop", B == 4 || B == 5);
		for (const FName Pillar : { FName("Norbert_Col_Pillar1"), FName("Norbert_Col_Pillar2"), FName("Norbert_Col_Pillar3"), FName("Norbert_Col_Pillar4") }) T.SetSolid(Pillar, A >= 6);
	}

	/** The F1 menu plays one of his moves. */
	void Try()
	{
		const int32 I = FMath::Clamp(FNorbert::Move, 0, (int32)UE_ARRAY_COUNT(MoveNames) - 1);
		StopMove("KnockedOut"); StopMove("KnockedOut_Big");
		FString Name = MoveNames[I];
		if (I >= 3 && !Falls()) Name += TEXT("_Big");
		Play(FName(*Name), 1.f, I == 4 ? 0.f : 0.12f);
		R.Noise(I == 3 && !Falls() ? FName("NorbertNods") : MoveSounds[I], T.GetActorLocation());
	}

	static float DistTank(const ARoundGame& Round, const FVector2f& At) { return FVector2f::Distance(At, Round.Map().Tank); }

	bool Follows(const FSurfer& S) const
	{
		return OnFoot(S) && !S.Info->bBoss && !S.Info->bHuntsCar && !S.Info->bFlies && (Light(S) || T.Stat("PointBig") > 0.f) && !S.Lure && S.BackLeft <= 0.f && ACrowd::IsWalking(S) && DistTank(R, S.Flat()) > NoTalk;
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
		Play("Point");
		FlickFrom = Yaw;
		Aim = FMath::UnwindDegrees(YawOf(D) - T.GetActorRotation().Yaw); // it lies along +X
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
		if (Trips.Times.Num() > 512) for (auto It = Trips.Times.CreateIterator(); It; ++It) if (!C->Find(It.Key(), true)) It.RemoveCurrent();
		if (Read.Num() > 512) for (auto It = Read.CreateIterator(); It; ++It) if (!C->Find(*It, true)) It.RemoveCurrent();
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
		G->Sign = Signs[T.Dice.RandHelper(3)];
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
		Who.RemoveAll([this](const FSurfer* S) { return !OnFoot(*S) || S->Info->bBoss || S->Info->bFlies || S->Info->bHuntsCar || S->Lure || !ACrowd::IsWalking(*S) || TripsOf(R).On.Contains(S->Id); });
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

	void SendBus(const FVector& To, bool bBig)
	{
		const FVector2f At(To.X, To.Y);
		FVector2f D = (At - Here()).GetSafeNormal();
		if (D.IsNearlyZero()) D = FVector2f(1, 0);
		float Later = Leaves;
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
		Drive(Here() + D * 500.f, float(T.GetActorLocation().Z), D, FMath::Max(Cm("BusLength", 40.f), FVector2f::Distance(At, Here()) + 1000.f), Hits("BusDamage", 520.f), FMath::Max(Later - FVector2f::Distance(At, Here()) / BusSpeed, 0.1f), bBig);
		PointAt(D); Play("Hail");
		R.Noise("NorbertBus", T.GetActorLocation(), 1.2f);
	}

	void Drive(const FVector2f& From, float FromZ, const FVector2f& D, float Length, float Damage, float Later, bool bBig = false)
	{
		FBus Its;
		Its.From = From; Its.Dir = D; Its.Length = Length; Its.Damage = Damage; Its.Wait = Later;
		Its.Wide = Cm("BusWidth", 5.f) * 0.5f; Its.bBig = bBig || T.Stat("BusBig") > 0.f; Its.Z = C->Ground(From, FromZ + 300.f);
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

	double NextPoint = 0, NextBus = 0, HintUntil = 0;
	FVector2f HintDir = FVector2f(1, 0);
	/** Of the big arrow, from the tower's +X: where it is, where it was before the flick, where it should be, and how much of that counts. */
	float Yaw = 0.f, FlickFrom = 0.f, Aim = 0.f, Ours = 1.f;
	/** Seconds that everything on him has been turning. */
	float Spun = 0.f;
	int32 Stop = 0;
	TSet<int32> Read;
	TArray<TSharedPtr<FGroup>> Groups;
	TArray<FBus> Buses;
};

bool FNorbert::HasActive(const ARoundGame& Round)
{
	return Known.Serial == Round.Serial && Known.Of.Get() == &Round && Known.On.Num() > 0;
}

bool FNorbert::Leads(ARoundGame& Round, FSurfer& S, float Dt, float Pace, const FVector2f& Away, FVector2f& V)
{
	FTrips& All = TripsOf(Round);
	if (All.On.Num() == 0) return false;
	FTrip* P = All.On.Find(S.Id);
	if (!P) return false;
	// Something else has them for the moment. The detour waits, but not forever.
	if (S.Lure || S.BackLeft > 0.f || !ACrowd::IsWalking(S)) return false;
	if (P->By->Lead(S, *P, Dt, Pace, Away, V)) return true;
	All.On.Remove(S.Id);
	return false;
}

TArray<FString> FNorbert::Moves() { return { TEXT("Point"), TEXT("Explain"), TEXT("Hail a bus"), TEXT("Knocked out"), TEXT("Back up") }; }

TSharedPtr<FTowerAct> MakeNorbert(ATowerActor& Tower) { return MakeShared<FNorbertAct>(Tower); }
