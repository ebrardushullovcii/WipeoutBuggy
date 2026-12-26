#include "FxField.h"
#include "TunePanel.h"
#include "WeaponCarPart.h"

/**
 * Saw wheels. Four dizzy saw fish sit in the hubs and cut whoever stands beside the car.
 * The tip of each saw is exactly where the damage ends, so what you see is what gets cut.
 *
 * Mini evolution, Loose Screws: each fish has bent his saw into a full circle. Two at a time let go, roll away from their wheels through the crowd,
 * lean into a turn and clip back on, while a sign at the hub says BACK SOON. Then the other two go. So four directions, and always two on the car.
 */
class FSawAct : public FCarPartAct
{
	FPropMemo Fish[4], Saws[4];
	/** How fast they spin, and where they are in their turn. */
	float Speed = 0, Turn = 0, Still = 0;
	double Started = -100;

	enum class EDo : uint8 { Fixed, Leaves, Rolls, Turns, Returns, Lands };
	/** One round blade. Since is when it began what it does. On its own it has a place in the world, and lands in the space of the car. */
	struct FBlade
	{
		EDo Do = EDo::Fixed;
		double Since = 0;
		FShot W;
		FVector At = FVector::ZeroVector, Way = FVector::ForwardVector;
		FTransform From;
		float Pace = 0, Size = 1, Gone = 0, Rolled = 0;
		TArray<int32> Cut;
		FPropMemo Memo, Hub;
	};
	FBlade Blades[4];
	double NextGo = 0;
	int32 Pair = 0;
	/** The art, in cm: how far the blade sits from the hub, how big it is, and how far it rolls in one clip. */
	static constexpr float Arm = 132.f, Half = 104.f, Lap = 650.f;

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber RollMetres = FTrickNumber(TEXT("RollMetres"), 17.f);
	static inline FTrickNumber RollSpeed = FTrickNumber(TEXT("RollSpeed"), 15.f); // m/s, on top of the car's own when they roll ahead of it
	static inline FTrickNumber RollSize = FTrickNumber(TEXT("RollSize"), 1.3f); // next to the blade on the wheel, at the Reach of level 5. Bigger area comes on top
	static inline FTrickNumber RollReach = FTrickNumber(TEXT("RollReach"), 5.2f); // m, that Reach
	static inline FTrickNumber RollRest = FTrickNumber(TEXT("RollRest"), 0.6f); // s, between one pair coming home and the next one leaving
	static inline FTrickNumber Directions = FTrickNumber(TEXT("Directions"), 4.f); // with fewer than 4 only the first pair rolls
	static inline FTrickNumber RollDamage = FTrickNumber(TEXT("RollDamage"), 1.5f); // a rolling blade cuts everybody once out and once back, for this share of Damage
	/** From the F1 menu. */
	static inline bool bAllNow = false, bBiggerRoll = true;

	virtual TArray<FName> Pieces() const override { return { "SawFish_Fish", "SawFish_Saw", "HalfBoards", "RoundSaw", "SawHub" }; }
	virtual void Clear() override { Speed = Turn = Still = 0.f; NextGo = 0; for (FBlade& B : Blades) B = FBlade(); }

	/** The blades on the car reach less far than the straight saws, so whoever stands farther away is safe until one rolls by. A corner without a blade doesn't cut. */
	virtual bool FireEvolved(const FShot& W) override
	{
		if (!Car()) return false;
		const FVector P = CarAt();
		const FTransform Body = BodyNow();
		const float Tip = (HubSide(0) + (Arm + Half) * HubSize()) * Car()->GetSize();
		TArray<FSurfer*> List = Near(CarFlat(), Tip, W);
		List.RemoveAll([&](const FSurfer* S)
		{
			const FVector L = Body.InverseTransformPosition(S->Pos);
			return FMath::Abs(S->Pos.Z - P.Z) > 350.f || Blades[(L.Y > 0. ? 0 : 2) + (L.X < 0. ? 1 : 0)].Do != EDo::Fixed;
		});
		if (List.IsEmpty()) return Always();
		CutAll(List, W, W.Damage);
		return true;
	}

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		const FVector P = CarAt();
		TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		List.RemoveAll([&](const FSurfer* S) { return FMath::Abs(S->Pos.Z - P.Z) > 350.f; }); // the car jumps over them, or they walk below the bridge
		if (List.IsEmpty()) return Always();
		CutAll(List, W, W.Damage);
		return true;
	}

private:
	/** Everybody flies off to their side of the car. */
	void CutAll(const TArray<FSurfer*>& List, const FShot& W, float Damage) const
	{
		// Copies, because a hit can end the round.
		const FVector P = CarAt(), Go = Ahead(), Side(-Go.Y, Go.X, 0);
		Say("saw_hit", List[0]->Pos);
		int32 Boards = 0;
		for (FSurfer* S : List)
		{
			const FVector At = S->Pos;
			const FVector Out = Side * (((At - P) | Side) < 0. ? -1. : 1.);
			FBlow Blow; Blow.End = ESurferClip::Swatted;
			Blow.Kick = Out * Dice().FRandRange(500.f, 850.f) + Go * Dice().FRandRange(100.f, 350.f) + Skyward(Dice().FRandRange(500.f, 850.f));
			Strike(*S, Damage, W, Blow);
			// A surfboard is two surfboards now.
			if (!S->bDead || ++Boards > 4) continue;
			Show("HalfBoards", "Half_Fly", FTransform(FPropArt::Facing(YawAlong(Out) + Dice().FRandRange(-40.f, 40.f)), At + Skyward(60)), 0.8f, 0.25f);
			Fx().Burst(At + Skyward(90), 4, 0.6f, Sun, Froth, 0.6f);
		}
	}

public:
	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Car()) MoveBlades(Dt);
		if (!Car() || Level() == 0) { Speed = 0.f; return; }
		const float Going = Car()->GetState().Velocity.Size2D() / 100.f;
		const bool bWas = Still < 1.f;
		Still = Going > 1.f || Now() - Arms->FiredAt(Weapon) < 0.6 ? 0.f : Still + Dt;
		if (!bWas && Still < 1.f) Started = Now(); // they wake up with a jerk
		// One turn per clip. From level 4 on they are faster, and they always get faster with the car.
		const float Pace = (Level() >= 4 ? 1.5f : 1.f) * FMath::Lerp(0.6f, 1.2f, FMath::Clamp(Going / 22.5f, 0.f, 1.f));
		Speed = FMath::FInterpTo(Speed, Still < 1.f ? Pace : 0.f, Dt, 4.f);
		Turn += Dt * Speed;
		if (Still < 1.f) Hum("saw_loop", CarAt(), FMath::Lerp(0.35f, 1.f, FMath::Clamp(Going / 15.f, 0.f, 1.f)));
	}

	virtual void Draw() override
	{
		if (Car() && IsOn()) { DrawBlades(); return; }
		if (!PartShown()) return;
		const float Size = HubSize();
		const float Tip = Shot().Reach / FMath::Max(Car()->GetSize(), 0.1f); // a giant car is only drawn bigger
		FName Clip = "Saw_Rest"; float Time = Clock();
		const float Awake = float(Now() - Started), Whole = FMath::Max(ClipSeconds("SawFish_Fish", "Saw_Spin"), 0.1f);
		if (Still < 1.f || Speed > 0.15f) { Clip = "Saw_Spin"; Time = FMath::Fmod(Turn, Whole); }
		if (Still < 1.f && Awake < ClipSeconds("SawFish_Fish", "Saw_Start")) { Clip = "Saw_Start"; Time = Awake; }

		for (int32 i = 0; i < 4; ++i)
		{
			const FTransform There = HubNow(i, 0.f);
			Put("SawFish_Fish", There, Clip, Time + (Clip == "Saw_Rest" ? 0.6f * i : 0.f), &Fish[i]);
			// Only the saw grows. It starts 77 cm from the hub and is a metre long.
			const float Long = FMath::Max((Tip - HubSide(i)) / Size - 77.f, 20.f) / 100.f;
			Put("SawFish_Saw", FTransform(FQuat::Identity, FVector(77.f * (1.f - Long), 0, 0), FVector(Long, 1, 1)) * There, Clip, Time + (Clip == "Saw_Rest" ? 0.6f * i : 0.f), &Saws[i]);
		}
	}

private:
	// ---------------------------------------------------------------- where the hubs are
	/** From the middle of the car to the side. The art's README has the tested places. */
	float HubSide(int32 i) const
	{
		static const TMap<FName, FVector2f> Hubs = { { "Buggy", FVector2f(119.f, 122.5f) }, { "Motorcycle", FVector2f(33.5f, 42.f) }, { "MonsterTruck", FVector2f(174.f, 174.f) }, { "BumperCar", FVector2f(122.f, 122.f) }, { "ShoppingCart", FVector2f(111.f, 111.f) } };
		const FCarModel& C = Car()->Model();
		if (const FVector2f* Known = Hubs.Find(C.Name)) return i < 2 ? Known->X : Known->Y;
		return FMath::Abs(C.Wheels[i].Y) + 22.f;
	}
	float HubSize() const { return (Car()->Model().bBike ? 0.7f : 1.f) * PartPop() * FMath::Lerp(0.8f, 1.f, FMath::Min(Arms->LookOf(Weapon), 1.f)); }
	/** It steers and bounces with its wheel, but it has a spin of its own. Spread turns the front ones ahead and the rear ones back. */
	FTransform HubNow(int32 i, float Spread) const
	{
		float Up[4]; WheelsUp(Up);
		const bool bRight = i % 2 == 1, bFront = i < 2;
		FVector At = WheelAt(Car()->Model(), i, Up[i]);
		At.X = bRight ? -HubSide(i) : HubSide(i);
		const float Yaw = (bFront ? Car()->GetState().SteerAngle : 0.f) + (bRight ? 180.f : 0.f) + (bFront == bRight ? -Spread : Spread);
		return FTransform(FQuat(FRotator(0, Yaw, 0)), At, FVector(HubSize())) * BodyNow();
	}

	// ---------------------------------------------------------------- the round blades
	/** The art's own angles, so that the front and the rear blade don't touch when the wheels steer fully. */
	FTransform RoundHub(int32 i) const { return HubNow(i, Car()->Model().bBike ? 0.f : 16.f); }
	FTransform Seat(int32 i) const { return FTransform(FVector(Arm, 0, 0)) * RoundHub(i); }
	static float Lasted(const FBlade& B, double T) { return float(T - B.Since); }
	static void Begin(FBlade& B, EDo Do, double T) { B.Do = Do; B.Since = T; }
	FTransform Upright(const FBlade& B) const { return FTransform(FPropArt::Facing(YawAlong(B.Way)), B.At, FVector(B.Size)); }

	void MoveBlades(float Dt)
	{
		const double T = Now();
		if (!IsOn())
		{
			// Merged away in the middle of a round trip.
			for (FBlade& B : Blades) if (B.Do != EDo::Fixed) { Fx().Puff(B.At, 60.f, Froth, 0.4f, 0.6f, 0.5f, Skyward(120)); B = FBlade(); }
			bAllNow = false;
			return;
		}
		bool bHome = true;
		for (const FBlade& B : Blades) bHome &= B.Do == EDo::Fixed;
		if (!bHome) NextGo = T + Tuned(RollRest);
		else if (bAllNow || (T >= NextGo && SinceEvolved() > 2.f && !Airborne())) LetGo(bAllNow);
		bAllNow = false;

		const FVector2f Nose(CarAt().X, CarAt().Y);
		FVector Closest = FVector::ZeroVector; float Best = MAX_flt;
		for (int32 i = 0; i < 4; ++i)
		{
			FBlade& B = Blades[i];
			if (B.Do == EDo::Fixed) continue;
			Step(i, Dt);
			if (const float D = FVector2f::Distance(FVector2f(B.At.X, B.At.Y), Nose); D < Best && B.Do != EDo::Fixed) { Best = D; Closest = B.At; }
		}
		if (Best < MAX_flt) Hum("loose_roll_loop", Closest);
		// The hits last, because one can end the round and put all blades back.
		for (int32 i = 0; i < 4; ++i) if (Blades[i].Do >= EDo::Rolls && Blades[i].Do <= EDo::Returns) Sweep(i);
	}

	/** One at the front and the one across from it at the back, or all four. */
	void LetGo(bool bAll)
	{
		const FShot W = FTricks::Stronger(Shot());
		const float Far = Tuned(RollMetres) * 100.f;
		if (!bAll && !Always() && Near(CarFlat(), Far + 400.f, W).IsEmpty()) return;
		const bool bFour = Tuned(Directions) >= 4.f;
		const FTransform Body = BodyNow();
		const FVector Going = Car()->GetState().Velocity;
		for (int32 i = 0; i < 4; ++i)
		{
			if (!bAll && (i == 0 || i == 3) != (Pair == 0)) continue;
			FBlade& B = Blades[i];
			B = FBlade();
			B.W = W; B.From = Seat(i); B.At = B.From.GetLocation(); B.Size = B.From.GetScale3D().X;
			// Away from his own wheel. He looks a little to both sides for the thickest crowd.
			const FVector Out = Body.TransformVectorNoScale(FVector(i % 2 ? -1 : 1, i < 2 ? 1 : -1, 0)).GetSafeNormal2D();
			float Top = -1.f;
			for (const float Aside : { 0.f, -28.f, 28.f, -14.f, 14.f })
			{
				const FVector Try = Out.RotateAngleAxis(Aside, FVector::UpVector), Middle = B.At + Try * Far * 0.6f;
				if (const float Heads = Around(FVector2f(Middle.X, Middle.Y), Far * 0.35f); Heads > Top) { Top = Heads; B.Way = Try; }
			}
			// In front of a fast car he has to be faster still.
			B.Pace = Tuned(RollSpeed) * 100.f + FMath::Max(float(Going | B.Way), 0.f);
			Begin(B, EDo::Leaves, Now());
			Say("loose_let_go", B.At);
		}
		if (bFour) Pair = 1 - Pair;
	}

	/** How big he is out there. Bigger area makes him bigger, and then he really cuts that much. */
	float Grown(const FShot& W) const
	{
		if (!bBiggerRoll) return FMath::Clamp(Tuned(RollSize) * W.Reach / (Tuned(RollReach) * 100.f), 0.5f, 2.4f);
		const float BaseReach = W.L && W.L->Reach > 0.f ? W.L->Reach * 100.f : Tuned(RollReach) * 100.f;
		return FMath::Clamp(Tuned(RollSize) * W.Reach / FMath::Max(BaseReach, 1.f), 0.5f, 4.5f);
	}

	void Step(int32 i, float Dt)
	{
		FBlade& B = Blades[i];
		const double T = Now();
		const float U = Lasted(B, T) / FMath::Max(ClipSeconds("RoundSaw", ClipOf(B.Do)), 0.1f);
		if (B.Do == EDo::Lands)
		{
			if (U >= 1.f) Begin(B, EDo::Fixed, T);
			else B.At = Landing(i, U).GetLocation();
			return;
		}
		float Pace = B.Pace;
		if (B.Do == EDo::Leaves)
		{
			Pace *= FMath::Max(U, 0.15f);
			B.Size = FMath::Lerp((float)B.From.GetScale3D().X, Grown(B.W), Eased(U));
			if (U >= 1.f) { Begin(B, EDo::Rolls, T); B.Size = Grown(B.W); }
		}
		else if (B.Do == EDo::Turns)
		{
			Pace *= FMath::Max(1.f - 2.5f * U, 0.f);
			if (U >= 1.f) { B.Way *= -1.; B.Cut.Reset(); Begin(B, EDo::Returns, T); }
		}
		else if (B.Do == EDo::Returns)
		{
			// Back to where his wheel is by now, even if that is somewhere else entirely.
			const FVector To = (Seat(i).GetLocation() - B.At) * FVector(1, 1, 0);
			const FVector Want = To.GetSafeNormal();
			const float Off = FMath::FindDeltaAngleDegrees(YawAlong(B.Way), YawAlong(Want));
			B.Way = B.Way.RotateAngleAxis(FMath::Clamp(Off, -360.f * Dt, 360.f * Dt), FVector::UpVector);
			Pace = FMath::Max(Tuned(RollSpeed) * 100.f, float(Car()->GetState().Velocity.Size2D()) * 1.3f + 400.f);
			if (To.Size() < 350. || Lasted(B, T) > 3.5f)
			{
				B.From = Upright(B).GetRelativeTransform(BodyNow());
				Begin(B, EDo::Lands, T);
				Say("loose_clip_on", B.At);
				return;
			}
		}
		const FVector Next = B.At + B.Way * Pace * Dt;
		const float Ground = Floor(FVector2f(Next.X, Next.Y), B.At.Z), Height = Ground + Half * B.Size;
		if (B.Do == EDo::Leaves) B.At = FVector(Next.X, Next.Y, FMath::Lerp(B.From.GetLocation().Z, (double)Height, (double)Eased(U)));
		else
		{
			// He doesn't jump off a bridge, and he doesn't roll up a wall. On the way back he has no choice.
			const bool bEdge = FMath::Abs(Height - B.At.Z) > FMath::Max(1.5f * Pace * Dt, 60.f);
			if (B.Do == EDo::Rolls && (bEdge || B.Gone > Tuned(RollMetres) * 100.f)) { Begin(B, EDo::Turns, T); Say("loose_turn", B.At); return; }
			if (!bEdge || B.Do == EDo::Returns) B.At = FVector(Next.X, Next.Y, FMath::FInterpTo((float)B.At.Z, Height, Dt, 14.f));
		}
		if (B.Do == EDo::Rolls) B.Gone += Pace * Dt;
		B.Rolled += Pace * Dt / (Lap * B.Size);
	}

	/** Everybody he touches, once on the way out and once on the way back. */
	void Sweep(int32 i)
	{
		const FBlade& B = Blades[i];
		const float Foot = B.At.Z - Half * B.Size;
		TArray<FSurfer*> List = Near(FVector2f(B.At.X, B.At.Y), Half * B.Size + 30.f, B.W);
		List.RemoveAll([&](const FSurfer* S) { return FMath::Abs(S->Pos.Z - Foot) > 250.f || B.Cut.Contains(S->Id); });
		if (List.IsEmpty()) return;
		for (const FSurfer* S : List) Blades[i].Cut.Add(S->Id);
		const FShot W = B.W;
		CutAll(List, W, W.Damage * Tuned(RollDamage));
	}

	static FName ClipOf(EDo Do)
	{
		switch (Do)
		{
		case EDo::Leaves: return "Round_LetGo";
		case EDo::Turns: return "Round_Turn";
		case EDo::Lands: return "Round_ClipOn";
		case EDo::Fixed: return "Round_Cut";
		default: return "Round_Roll";
		}
	}

	/** From where he jumped to his place at the hub. In the space of the car, because the car doesn't wait. */
	FTransform Landing(int32 i, float U) const
	{
		const FTransform Body = BodyNow();
		FTransform Out;
		Out.Blend(Blades[i].From, Seat(i).GetRelativeTransform(Body), Eased(U));
		return Out * Body;
	}

	void DrawBlades()
	{
		const double T = Now();
		const float Cutting = FMath::Max(ClipSeconds("RoundSaw", "Round_Cut"), 0.1f), Rolling = FMath::Max(ClipSeconds("RoundSaw", "Round_Roll"), 0.1f);
		for (int32 i = 0; i < 4; ++i)
		{
			FBlade& B = Blades[i];
			const float Ago = Lasted(B, T), U = Ago / FMath::Max(ClipSeconds("RoundSaw", ClipOf(B.Do)), 0.1f);
			// BACK SOON, as long as he is away.
			FName Clip = "Hub_Wait"; float Time = Clock() + 0.3f * i;
			if (B.Do == EDo::Fixed) Clip = "Hub_Hold";
			else if (B.Do == EDo::Leaves) { Clip = "Hub_Open"; Time = Ago; }
			else if (B.Do == EDo::Lands) { Clip = "Hub_Shut"; Time = Ago; }
			if (PartShown()) Put("SawHub", RoundHub(i), Clip, Time, &B.Hub);

			Clip = ClipOf(B.Do); Time = Ago;
			FTransform At = Upright(B);
			switch (B.Do)
			{
			case EDo::Fixed:
				if (!PartShown()) continue;
				At = Seat(i);
				if (SinceEvolved() < ClipSeconds("RoundSaw", "Round_Bend")) { Clip = "Round_Bend"; Time = SinceEvolved(); }
				else if (Still >= 1.f && Speed < 0.15f) { Clip = "Round_Rest"; Time = Clock() + 0.6f * i; }
				else Time = FMath::Fmod(Turn + 0.07f * i, Cutting);
				break;
			case EDo::Leaves: At.SetRotation(FQuat::Slerp(B.From.GetRotation(), At.GetRotation(), Eased(U))); break; // the clip itself gets him upright
			case EDo::Lands: At = Landing(i, U); break;
			case EDo::Turns: break;
			default: Time = FMath::Fmod(B.Rolled, 1.f) * Rolling; break;
			}
			Put("RoundSaw", At, Clip, Time, &B.Memo);
		}
	}
};

static TWeaponAct<FSawAct> SawWheels(TEXT("SawWheels"), TEXT("Saw blades"));

static FTunePageMaker SawWheelsLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Saws, Loose Screws: how far they roll"), TEXT("m"), TEXT("SawWheels"), FSawAct::RollMetres, 1, 5, 40, 0);
	FTricks::Line(P, TEXT("Saws, Loose Screws: how fast"), TEXT("m/s"), TEXT("SawWheels"), FSawAct::RollSpeed, 1, 5, 35, 0);
	FTricks::Line(P, TEXT("Saws, Loose Screws: size while rolling"), TEXT(""), TEXT("SawWheels"), FSawAct::RollSize, 0.1, 0.5, 2.5, 1);
	FTricks::Line(P, TEXT("Saws, Loose Screws: rest between two rounds"), TEXT("s"), TEXT("SawWheels"), FSawAct::RollRest, 0.2, 0, 6, 1);
	FTricks::Line(P, TEXT("Saws, Loose Screws: damage of a rolling blade"), TEXT("of a normal cut"), TEXT("SawWheels"), FSawAct::RollDamage, 0.1, 0, 5, 1);
	P.Switch(TEXT("Saws, Loose Screws: rolling blades grow with Bigger area"), "LooseScrewsArea", [] { return FSawAct::bBiggerRoll; }, [](bool b) { FSawAct::bBiggerRoll = b; }).Starts(1);
	P.Action(TEXT("Saws, Loose Screws: all four let go"), [] { FSawAct::bAllNow = true; });
}, FTricks::Shown);
