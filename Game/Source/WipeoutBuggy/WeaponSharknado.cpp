#include "WeaponStorm.h"
#include "PhoneRealCpu.h"
#include "RoundGame.h"

/**
 * Sharknado: shark pack and tornado drift. The tornado is a swing ride, the sharks are having the best day of their lives, and there are three empty seats for surfers.
 * Round effect, the shark moat: wherever it goes, sharks stay behind. They swim around the water tank with only their fins showing, and bite whoever comes close.
 */
class FSharknadoAct : public FStormAct
{
	/** One shark of the moat. T is below 0 while it swims, and runs while it jumps. */
	struct FFin { FVector At = FVector::ZeroVector, From = FVector::ZeroVector, Aim = FVector::ZeroVector; float Yaw = 0, T = -1, Deep = 1, Turn = 0, Lane = 0; int32 Target = 0; double Next = 0; bool bBit = true; FPropMemo Memo, Water; };
	TArray<FFin> Moat;
	double NextStay = 0;

	static constexpr float FinSize = 1.35f, Swims = 700.f, Hurries = 1800.f, Leap = 0.39f, Lands = 0.74f;
	/** Its lanes around the tank, in cm. Surfers who hit the tank stand at about 15 m. */
	static constexpr float FirstLane = 1900.f, LaneApart = 500.f;

	virtual const FLook& Style() const override
	{
		static const FLook L = { "Sharknado", "Sharknado_Appear", "Sharknado_Loop", "Sharknado_Vanish", "sharknado_start", "sharknado_loop", "sharknado_end", 500.f, FLinearColor(0.75f, 0.92f, 1.f), 6, FLinearColor(0.06f, 0.5f, 0.95f) };
		return L;
	}

	virtual void Whirl(FStorm& S, float Dt) override
	{
		static const FName Seats[3] = { "catch_1", "catch_2", "catch_3" };
		const double T = Now();
		for (int32 c = 0; c < 3 && S.bSeen; ++c)
		{
			FSurfer* V = S.Caught[c] ? Who(S.Caught[c]) : nullptr;
			if (!V || V->Mood != ESurferMood::Held)
			{
				S.Caught[c] = 0;
				if (Dice().FRand() > Dt * 6.f) continue;
				V = Any(Near(S.At, S.W.Radius, S.W));
				if (!V || !Catch(*V, float(S.Until - T), ESurferClip::Spun)) continue;
				S.Caught[c] = V->Id;
			}
			FVector Seat = Spot("Sharknado", Seats[c], "Sharknado_Loop", float(T - S.Born)).GetLocation();
			if (Seat.IsNearlyZero()) { const float A = Clock() * 6.f + c * 2.1f; Seat = FVector(FMath::Cos(A) * 500.f, FMath::Sin(A) * 500.f, 700.f); }
			const FVector Was = V->Pos;
			V->Pos = Place(S).TransformPosition(Seat) - Skyward(45); // the seat holds their hips
			V->Yaw = YawAlong(V->Pos - Was); // they look where the ride goes
		}
	}

public:
	virtual TArray<FName> Pieces() const override { return { "Sharknado", "Shark", "Shark_Ripple" }; }
	virtual FPartClips Part() const override { return { Out() ? TEXT("SharkWasher_Spin") : TEXT("SharkWasher_Idle"), TEXT(""), 1.f }; }
	virtual void Clear() override { FStormAct::Clear(); Moat.Reset(); NextStay = 0; }

	virtual void Move(float Dt) override
	{
		FStormAct::Move(Dt);
		MoveMoat(Dt);
	}

	virtual void Draw() override
	{
		FStormAct::Draw();
		for (int32 i = 0; i < Moat.Num(); ++i)
		{
			FFin& F = Moat[i];
			const bool bBite = F.T >= 0.f;
			const FVector At = F.At - Skyward(62.f * FinSize * F.Deep);
			Put(WB_HOT_NAME("Shark"), FTransform(FPropArt::Facing(F.Yaw), At, FVector(FinSize)), bBite ? WB_HOT_NAME("Shark_Bite") : WB_HOT_NAME("Shark_Swim"), bBite ? F.T * 1.55f : Clock() * 1.4f + i * 0.37f, &F.Memo);
			Put(WB_HOT_NAME("Shark_Ripple"), FTransform(OnSlope(F.At, F.Yaw), F.At + Skyward(3), FVector(FinSize * (1.f - 0.4f * F.Deep))), NAME_None, 0.f, &F.Water);
		}
	}

private:
	void MoveMoat(float Dt)
	{
		if (!EffectOn()) { Moat.Reset(); NextStay = 0; return; }
		const double T = Now();
		const int32 Most = FMath::RoundToInt(Effect(WB_HOT_NAME("Most")));
		int32 New = 0;
		if (AskedFor()) New = Most;
		else if (Out() && T >= NextStay) { if (NextStay > 0.0) New = FMath::RoundToInt(Effect(WB_HOT_NAME("StayCount"))); NextStay = T + FMath::Max(Effect(WB_HOT_NAME("StayEvery")), 0.2f); }
		for (int32 i = 0; i < New && Moat.Num() < Most; ++i)
		{
			FFin F;
			F.At = Storms.Num() ? Storms[Dice().RandRange(0, Storms.Num() - 1)].At : CarAt();
			F.At = OnFloor(FVector2f(F.At.X, F.At.Y), F.At.Z);
			F.Lane = FirstLane + LaneApart * (Moat.Num() % 3);
			F.Turn = Moat.Num() * 137.5f; // the golden angle, so they never bunch up
			F.Next = T + 1.0 + 0.13 * (Moat.Num() % 15);
			Fx().Splash(F.At, 0.8f);
			Moat.Add(MoveTemp(F));
		}
		if (Moat.Num() > Most) Moat.SetNum(Most);
		if (Moat.IsEmpty()) return;

		const FVector Tank = TankAt();
		Hum(WB_HOT_NAME("moat_loop"), Tank, FMath::Lerp(0.5f, 1.f, FMath::Clamp((Moat.Num() - 3) / 21.f, 0.f, 1.f)));
		for (int32 k = 0; k < Moat.Num(); ++k)
		{
			FFin& F = Moat[k];
			if (F.T >= 0.f)
			{
				// Rushes in, jumps out of the lawn, and the jaws close.
				F.T += Dt;
				if (const FSurfer* S = Who(F.Target); S && !F.bBit) F.Aim = S->Pos;
				const FVector Dir = (F.Aim - F.From).GetSafeNormal2D();
				const float A = FMath::Min(F.T / Leap, 1.f), Down = FMath::Clamp((F.T - Leap) / (Lands - Leap), 0.f, 1.f);
				const FVector Up = F.Aim - Dir * 190.f * FinSize;
				F.At = FMath::Lerp(F.From, Up, double(A * A * (2.f - A)));
				F.At.Z -= (F.At.Z - Floor(FVector2f(F.At.X, F.At.Y), Tank.Z)) * Eased(Down);
				if (!Dir.IsNearlyZero()) F.Yaw = YawAlong(Dir);
				F.Deep = FMath::FInterpTo(F.Deep, 0.f, Dt, 16.f);
				if (!F.bBit && F.T >= Leap) { F.bBit = true; Bite(F.Target); if (!Moat.IsValidIndex(k)) return; }
				if (F.T >= Lands) F.T = -1.f;
				continue;
			}
			F.Turn += FMath::RadiansToDegrees(Swims / F.Lane) * Dt;
			const FVector Was = F.At, To = Tank + Toward(F.Turn) * F.Lane;
			const FVector Way = (To - F.At) * FVector(1, 1, 0);
			const FVector P = F.At + Way.GetSafeNormal() * FMath::Min(Hurries * Dt, float(Way.Size()));
			// Under a tower or a wall it dives on instead of climbing over it.
			const float Ground = Floor(FVector2f(P.X, P.Y), F.At.Z);
			F.At = FVector(P.X, P.Y, Ground > F.At.Z + 100.f ? F.At.Z : Ground);
			if (FVector::Dist2D(F.At, Was) > 1.) F.Yaw += FMath::FindDeltaAngleDegrees(F.Yaw, YawAlong(F.At - Was)) * FMath::Min(Dt * 9.f, 1.f);
			F.Deep = FMath::FInterpTo(F.Deep, 1.f, Dt, 5.f);
			if (T < F.Next || Way.Size() > 600.) continue;
			F.Next = T + FMath::Max(Effect(WB_HOT_NAME("BiteEvery")), 0.8f);
			if (const FSurfer* S = Prey(Tank)) { F.Target = S->Id; F.Aim = S->Pos; F.From = F.At; F.T = 0.f; F.bBit = false; }
		}
	}

	/** The healthiest one near the tank that no other shark is after. */
	const FSurfer* Prey(const FVector& Tank)
	{
		const FSurfer* Best = nullptr;
		for (const FSurfer* S : Near(FVector2f(Tank.X, Tank.Y), Far(TEXT("MoatMetres")), Shot()))
			if ((!Best || S->Health > Best->Health) && !Moat.ContainsByPredicate([S](const FFin& F) { return F.T >= 0.f && F.Target == S->Id; })) Best = S;
		return Best;
	}

	void Bite(int32 Id)
	{
		FSurfer* S = Who(Id);
		if (!S) return;
		const FVector At = S->Pos;
		if (S->Info->bFlies) Crowd().Ground(*S, Effect(TEXT("FlyerSeconds"))); // snatched out of the air
		if (!S->Info->bBoss) Daze(*S, Effect(TEXT("StopSeconds")));
		Fx().Splash(At + Skyward(30), 0.7f);
		Say("moat_bite", At);
		FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::Dragged; Blow.Kick = Skyward(Dice().FRandRange(820.f, 1080.f));
		Wound(*S, Effect(TEXT("BiteDamage")), Shot(), Blow);
	}
};

static TWeaponAct<FSharknadoAct> Sharknado(TEXT("Sharknado"), TEXT("Sharknadoes"));
static FMergeEffect SharkMoat(TEXT("Sharknado"), TEXT("sharks swim around the tank"));
