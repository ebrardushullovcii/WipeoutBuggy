#include "WeaponKraken.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"

/**
 * Kraken: giant octopus and harpoon chain. "Walk the dog" is a yo-yo trick, so giant arms play yo-yo with giant dachshunds.
 * An arm comes out of the ground, the dog lands in the crowd, gallops on with up to three surfers on his back, and is reeled in again.
 */
class FKrakenAct : public FMergeAct
{
	/** One arm. T is its own clock: it waits below 0, and Kraken_WalkTheDog begins at 0. To is where the dog lands. */
	struct FYoyo { FShot W; FVector To = FVector::ZeroVector; float Yaw = 0, T = 0; int32 Target = 0, Riders[3] = {}; bool bSeen = true, bHit = false, bOff = false; FPropMemo Memo; };
	TArray<FYoyo> Yoyos;
	FPropMemo Doormen[2];
	int32 Told = 0;
	float Standing = 0;

	static constexpr int32 MostSeen = 10;
	// Frames of the clip, in seconds: the dog hits on 15, gallops until 36, and everything is gone on 60.
	static constexpr float Hits = 14.f / 30.f, Gallops = 35.f / 30.f, Gone = 2.f, Between = 0.07f;
	// The model is made for a hit of 4 m, 10 m in front of the arm.
	static constexpr float MadeFor = 400.f, Throw = 1000.f;

public:
	virtual TArray<FName> Pieces() const override { return { "KrakenArm", "Warning_Ring" }; }
	virtual FPartClips Part() const override { return { TEXT("KrakenKennel_Read"), TEXT("KrakenKennel_Throw"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Yoyos.Reset(); FBouncer::Shut = INDEX_NONE; Told = 0; Standing = 0; }

	virtual bool Fire(const FShot& W) override
	{
		int32 Out = 0;
		for (const FYoyo& Y : Yoyos) Out += Y.bSeen;
		TArray<FVector> Taken;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// A different crowd for every dog, as long as there is one.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 8 : 14, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const FVector& P : Taken) if (FVector::Dist2D(P, O.Pos) < W.Radius * 1.5f) Heads *= 0.15f;
				return Heads;
			});
			if (!S) break;
			FYoyo Y;
			Y.W = W; Y.Target = S->Id; Y.T = -Between * i;
			Y.To = Lead(*S, Hits - Y.T);
			Y.Yaw = Side(Y.To, W);
			Y.bSeen = Out++ < MostSeen;
			Taken.Add(Y.To);
			Yoyos.Add(MoveTemp(Y));
		}
		if (Taken.IsEmpty()) return false;
		Say("kraken_dog", Taken[0]);
		if (Dice().FRand() < 0.06f) Say("kraken_paper", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Yoyos.Num(); ++k)
		{
			FYoyo& Y = Yoyos[k];
			const float Was = Y.T;
			Y.T += Dt;
			// The arm follows its target while it is still under the ground. After that it only turns with them.
			if (const FSurfer* S = Who(Y.Target); S && !Y.bHit)
			{
				const FVector Want = Lead(*S, Hits - Y.T);
				if (Y.T < 0.f) Y.To = Want; else Y.To = FMath::VInterpTo(Y.To, Want, Dt, 6.f);
			}
			if (Was < 0.f && Y.T >= 0.f && Y.bSeen) Fx().Splash(Pool(Y), 1.2f);
			if (Y.bSeen && Y.bHit && !Y.bOff) Carry(Y, Dt);
			if (!Y.bHit && Y.T >= Hits)
			{
				Y.bHit = true;
				Land(k);
				if (!Yoyos.IsValidIndex(k)) return; // a hit can end the round and clear the list
			}
			else if (Y.bHit && !Y.bOff && Y.T >= Gallops)
			{
				Y.bOff = true;
				ThrowOff(k);
				if (!Yoyos.IsValidIndex(k)) return;
			}
		}
		Yoyos.RemoveAll([](const FYoyo& Y) { return Y.T >= Gone; });
		Guard(Dt);
	}

	virtual void Draw() override
	{
		for (FYoyo& Y : Yoyos)
		{
			if (Y.T < 0.f || !Y.bSeen) continue;
			// The ring shows the area that counts, because a young Kraken is much smaller than that.
			if (!Y.bHit) Put("Warning_Ring", FTransform(OnSlope(Y.To, 0.f), Y.To + Skyward(20), FVector(Y.W.Radius / 800.f)), NAME_None, 0.f, nullptr, FMath::Clamp(Y.T * 8.f, 0.f, 1.f));
			// Beside the road it doesn't have to fade, however long it is.
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, FWeaponStage::Aside(Car(), Crowd(), (Pool(Y) + Y.To) * 0.5, Throw * Size(Y) * 0.55f));
			Put("KrakenArm", Place(Y), "Kraken_WalkTheDog", Y.T, &Y.Memo);
		}
		DrawGuard();
	}

private:
	static float Size(const FYoyo& Y) { return Y.W.Radius / MadeFor * Y.W.Look; }
	FVector Pool(const FYoyo& Y) const { const FVector P = Y.To - Toward(Y.Yaw) * Throw * Size(Y); return OnFloor(FVector2f(P.X, P.Y), Y.To.Z); }
	FTransform Place(const FYoyo& Y) const
	{
		// Up or down a slope the whole arm tips, so that the dog still lands on the ground.
		const FVector P = Pool(Y), D = Y.To - P;
		const float Tip = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(float(D.Z), float(D.Size2D()))), -25.f, 25.f);
		return FTransform(FQuat(FRotator(Tip, Y.Yaw, 0)) * FPropArt::Facing(0.f), P, FVector(Size(Y)));
	}

	/** The dog runs across the view, never towards it, and the pool has to be on the same level as the crowd. */
	float Side(const FVector& To, const FShot& W) const
	{
		const float View = YawAlong(To - CarAt()), Way = Throw * W.Radius / MadeFor * W.Look, First = Dice().FRand() < 0.5f ? 1.f : -1.f;
		float Best = View + 90.f * First, Least = MAX_flt;
		for (const float Off : { 90.f * First, -90.f * First, 50.f * First, -50.f * First, 0.f })
		{
			const FVector P = To - Toward(View + Off) * Way;
			const float Step = FMath::Abs(Floor(FVector2f(P.X, P.Y), To.Z) - float(To.Z));
			if (Step < 150.f) return View + Off;
			if (Step < Least) { Least = Step; Best = View + Off; }
		}
		return Best;
	}

	void Land(int32 k)
	{
		// Copies, because a hit can end the round and clear the list.
		const FShot W = Yoyos[k].W;
		const FVector To = Yoyos[k].To;
		const FVector Way = Toward(Yoyos[k].Yaw);
		const bool bSeen = Yoyos[k].bSeen;
		if (bSeen)
		{
			Fx().Burst(To + Skyward(40), 8, 0.9f, Dirt, FLinearColor(0.9f, 0.8f, 0.6f), 0.1f);
			Shake(To, 0.22f);
		}
		Fx().Ring(To, W.Radius, Froth, 0.3f);
		int32 Riders = 0;
		for (FSurfer* S : Near(To, W.Radius, W))
		{
			// Three get a ride. They are hit when the dog throws them off.
			if (bSeen && Riders < 3 && Catch(*S, Gallops - Hits + 0.2f, ESurferClip::StadiumWave)) { Yoyos[k].Riders[Riders++] = S->Id; continue; }
			FBlow Blow; Blow.End = ESurferClip::Swatted;
			Blow.Kick = (S->Pos - To).GetSafeNormal2D() * 500. + Way * 350. + Skyward(Dice().FRandRange(650.f, 1000.f));
			Strike(*S, W.Damage, W, Blow);
			if (!Yoyos.IsValidIndex(k)) return;
		}
	}

	void Carry(const FYoyo& Y, float Dt) const
	{
		static const FName Seats[3] = { "seat_1", "seat_2", "seat_3" };
		const FTransform At = Place(Y);
		for (int32 i = 0; i < 3; ++i)
		{
			FSurfer* S = Y.Riders[i] ? Who(Y.Riders[i]) : nullptr;
			if (!S || S->Mood != ESurferMood::Held) continue;
			const FVector Seat = Spot("KrakenArm", Seats[i], "Kraken_WalkTheDog", FMath::Min(Y.T, Gallops)).GetLocation();
			S->Pos = Seat.IsNearlyZero() ? Y.To + Toward(Y.Yaw) * (900.f * (Y.T - Hits)) + Skyward(150) : At.TransformPosition(Seat);
			S->Yaw = Y.Yaw;
		}
		if (FMath::FRand() < Dt * 24.f) { const FVector P = Y.To + Toward(Y.Yaw) * (900.f * (Y.T - Hits)); Fx().Puff(OnFloor(FVector2f(P.X, P.Y), Y.To.Z) + Skyward(20), 50.f, Dirt, 0.5f, 0.5f); }
	}

	void ThrowOff(int32 k)
	{
		const FShot W = Yoyos[k].W;
		const FVector Way = Toward(Yoyos[k].Yaw);
		const int32 Riders[3] = { Yoyos[k].Riders[0], Yoyos[k].Riders[1], Yoyos[k].Riders[2] };
		for (const int32 Id : Riders)
		{
			FSurfer* S = Id ? Who(Id) : nullptr;
			if (!S || S->Mood != ESurferMood::Held) continue;
			FBlow Blow; Blow.End = ESurferClip::Dropped;
			Blow.Kick = Way * Dice().FRandRange(700.f, 1100.f) + Skyward(Dice().FRandRange(700.f, 1000.f));
			Release(*S, Blow.Kick);
			Strike(*S, W.Damage, W, Blow);
			if (!Yoyos.IsValidIndex(k)) return;
		}
	}

	// ---- the round effect: the Bouncer. FBouncer::Pick closes the place, here are only the two arms that stand there.

	bool Guarding() const { return EffectOn() && FBouncer::Shut != INDEX_NONE && FBouncer::Serial == Round().Serial && FBouncer::Wave == Round().Wave() && Round().GetPhase() == ERoundPhase::Fighting && Round().Map().Roads.IsValidIndex(FBouncer::Shut); }
	/** Left and right of where the surfers would come ashore, looking out to sea. */
	FTransform Door(int32 i) const
	{
		const FRoad& R = Round().Map().Roads[FBouncer::Shut];
		const FVector2f In = R.Forward(DoorAt), P = R.At(DoorAt, i ? DoorHalf : -DoorHalf);
		return FTransform(FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(-In.Y, -In.X))), OnFloor(P, R.StartZ * 100.f));
	}
	void Guard(float Dt)
	{
		const bool bOn = Guarding();
		Standing = FMath::FInterpConstantTo(Standing, bOn ? 1.f : 0.f, Dt, 2.f);
		if (!bOn || Told == FBouncer::Wave) return;
		Told = FBouncer::Wave;
		Say("bouncer_closes", (Door(0).GetLocation() + Door(1).GetLocation()) * 0.5);
	}
	void DrawGuard()
	{
		if (Standing <= 0.f || !Round().Map().Roads.IsValidIndex(FBouncer::Shut)) return;
		for (int32 i = 0; i < 2; ++i)
		{
			// There is no clip for standing yet. Around frame 44 the arm is upright and rocks the rolled-up dog, so it goes to and fro there.
			FTransform At = Door(i);
			At.SetScale3D(FVector(DoorSize));
			At.AddToTranslation(-Skyward(1400.f * DoorSize * (1.f - Eased(Standing))));
			Put("KrakenArm", At, "Kraken_WalkTheDog", (43.f + 2.f * FMath::Sin(Clock() * 2.2f + 1.7f * i)) / 30.f, &Doormen[i]);
		}
	}
	/** Metres along the road from the ship, half the way between the two arms in cm, and how big they are. */
	static constexpr float DoorAt = 7.f, DoorHalf = 650.f, DoorSize = 1.1f;
};

static TWeaponAct<FKrakenAct> Kraken(TEXT("Kraken"), TEXT("Arms"));
static FMergeEffect Bouncer(TEXT("Kraken"), TEXT("one landing place is closed, from the next wave on"));

float FBouncer::Late() { return FMergeNumbers::Get("Kraken", "LateSeconds"); }

bool FBouncer::Pick(const ARoundGame& Round, int32 PlacesOpen, int32& Closed, int32& Instead, bool bRecord)
{
	if (bRecord) Shut = INDEX_NONE;
	const TArray<FRoad>& Roads = Round.Map().Roads;
	const int32 Open = FMath::Min(PlacesOpen, Roads.Num());
	if (Open < 2 || !Round.Arms() || !Round.Arms()->Load.WeaponLevel("Kraken") || !FMergeNumbers::On("Kraken")) return false;

	// How well is each side defended? One for every working tower near its way in, and one for each of its upgrades.
	const float Cover = FMergeNumbers::Get("Kraken", "CoverMetres") * 100.f;
	TArray<int32> Strength; Strength.SetNumZeroed(Open);
	for (const TObjectPtr<ATowerActor>& T : Round.AllTowers())
	{
		if (!T || T->IsKnockedOut()) continue;
		const FVector2f P(T->GetActorLocation().X, T->GetActorLocation().Y);
		for (int32 i = 0; i < Open; ++i) if (FVector2f::Distance(Roads[i].At(Roads[i].Closest(P)), P) <= Cover) Strength[i] += 1 + T->Tier[0] + T->Tier[1];
	}
	Closed = Instead = 0;
	for (int32 i = 1; i < Open; ++i)
	{
		if (Strength[i] < Strength[Closed]) Closed = i;
		if (Strength[i] > Strength[Instead]) Instead = i;
	}
	if (Closed == Instead) Instead = (Closed + 1) % Open; // all the same, so simply the next one
	if (bRecord) { Shut = Closed; Wave = Round.Wave(); Serial = Round.Serial; }
	return true;
}
