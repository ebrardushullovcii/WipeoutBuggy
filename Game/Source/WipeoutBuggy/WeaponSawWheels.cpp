#include "FxField.h"
#include "WeaponCarPart.h"

/**
 * Saw wheels. Four dizzy saw fish sit in the hubs and cut whoever stands beside the car.
 * The tip of each saw is exactly where the damage ends, so what you see is what gets cut.
 */
class FSawAct : public FCarPartAct
{
	FPropMemo Fish[4], Saws[4];
	/** How fast they spin, and where they are in their turn. */
	float Speed = 0, Turn = 0, Still = 0;
	double Started = -100;

public:
	virtual TArray<FName> Pieces() const override { return { "SawFish_Fish", "SawFish_Saw", "HalfBoards" }; }
	virtual void Clear() override { Speed = Turn = Still = 0.f; }

	virtual bool Fire(const FShot& W) override
	{
		const FVector P = CarAt();
		TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		List.RemoveAll([&](const FSurfer* S) { return FMath::Abs(S->Pos.Z - P.Z) > 350.f; }); // the car jumps over them, or they walk below the bridge
		if (List.IsEmpty()) return Always();
		// Copies, because a hit can end the round.
		const FVector Go = Ahead(), Side(-Go.Y, Go.X, 0);
		Say("saw_hit", List[0]->Pos);
		int32 Boards = 0;
		for (FSurfer* S : List)
		{
			const FVector At = S->Pos;
			const FVector Out = Side * (((At - P) | Side) < 0. ? -1. : 1.);
			FBlow Blow; Blow.End = ESurferClip::Swatted;
			Blow.Kick = Out * Dice().FRandRange(500.f, 850.f) + Go * Dice().FRandRange(100.f, 350.f) + Skyward(Dice().FRandRange(500.f, 850.f));
			Strike(*S, W.Damage, W, Blow);
			// A surfboard is two surfboards now.
			if (!S->bDead || ++Boards > 4) continue;
			Show("HalfBoards", "Half_Fly", FTransform(FPropArt::Facing(YawAlong(Out) + Dice().FRandRange(-40.f, 40.f)), At + Skyward(60)), 0.8f, 0.25f);
			Fx().Burst(At + Skyward(90), 4, 0.6f, Sun, Froth, 0.6f);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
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
		if (!PartShown()) return;
		const FCarModel& C = Car()->Model();
		// Where the hubs are, from the middle of the car to the side. The art's README has the tested places.
		static const TMap<FName, FVector2f> Hubs = { { "Buggy", FVector2f(119.f, 122.5f) }, { "Motorcycle", FVector2f(33.5f, 42.f) }, { "MonsterTruck", FVector2f(174.f, 174.f) } };
		const FVector2f* Known = Hubs.Find(C.Name);
		const float Size = (C.bBike ? 0.7f : 1.f) * PartPop() * FMath::Lerp(0.8f, 1.f, FMath::Min(Arms->LookOf(Weapon), 1.f));
		const float Tip = Shot().Reach / FMath::Max(Car()->GetSize(), 0.1f); // a giant car is only drawn bigger
		const FTransform Body = BodyNow();
		float Up[4]; WheelsUp(Up);

		FName Clip = "Saw_Rest"; float Time = Clock();
		const float Awake = float(Now() - Started), Whole = FMath::Max(ClipSeconds("SawFish_Fish", "Saw_Spin"), 0.1f);
		if (Still < 1.f || Speed > 0.15f) { Clip = "Saw_Spin"; Time = FMath::Fmod(Turn, Whole); }
		if (Still < 1.f && Awake < ClipSeconds("SawFish_Fish", "Saw_Start")) { Clip = "Saw_Start"; Time = Awake; }

		for (int32 i = 0; i < 4; ++i)
		{
			const bool bRight = i % 2 == 1;
			const float Hub = Known ? (i < 2 ? Known->X : Known->Y) : FMath::Abs(C.Wheels[i].Y) + 22.f;
			FVector At = WheelAt(C, i, Up[i]);
			At.X = bRight ? -Hub : Hub;
			// It steers and bounces with its wheel, but it has a spin of its own.
			const FQuat Way = FQuat(FRotator(0, (i < 2 ? Car()->GetState().SteerAngle : 0.f) + (bRight ? 180.f : 0.f), 0));
			const FTransform There = FTransform(Way, At, FVector(Size)) * Body;
			Put("SawFish_Fish", There, Clip, Time + (Clip == "Saw_Rest" ? 0.6f * i : 0.f), &Fish[i]);
			// Only the saw grows. It starts 77 cm from the hub and is a metre long.
			const float Long = FMath::Max((Tip - Hub) / Size - 77.f, 20.f) / 100.f;
			Put("SawFish_Saw", FTransform(FQuat::Identity, FVector(77.f * (1.f - Long), 0, 0), FVector(Long, 1, 1)) * There, Clip, Time + (Clip == "Saw_Rest" ? 0.6f * i : 0.f), &Saws[i]);
		}
	}
};

static TWeaponAct<FSawAct> SawWheels(TEXT("SawWheels"), TEXT("Saw blades"));
