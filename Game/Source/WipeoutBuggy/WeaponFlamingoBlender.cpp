#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponWear.h"

/**
 * Flamingo blender: inflatable flamingo and saw wheels. Eleven flamingos in tutus made of saw fish dance Swan Lake in two rings around the car.
 * Round effect, Smoothie: whoever they beat ends up in the blender. Close to a boss, the whole jug goes over him.
 */
class FFlamingoBlenderAct : public FWearAct
{
	enum class EDance : uint8 { Appear, Turn, Curtsy, Leap, Vanish, Off };
	struct FDancer { EDance Step = EDance::Off; float T = 0, Yaw = 0, Wait = 0; FVector At = FVector::ZeroVector; FPropMemo Memo; };
	static constexpr int32 Inner = 4, Outer = 7, All = Inner + Outer;
	FDancer Dancers[All];
	/** How far both rings have turned. They turn in opposite directions. */
	float TurnIn = 0, TurnOut = 0;
	double Audience = -100;

	/** The jug: how many are in it, and how many of its glasses have rung already. */
	int32 Blended = 0, Rung = 0;
	/** What flies towards a boss right now. T is below 0 while nothing does. */
	struct FPour { float T = -1; int32 Boss = 0, Glasses = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; } Pour;
	struct FPuddle { FVector At = FVector::ZeroVector; float T = 0, Wide = 0; };
	TArray<FPuddle> Puddles;

	/** Where the rings are, as a share of the reach: 5.9 and 11.1 m of 14. A tutu reaches 2.9 m to each side, so together they cover all of it. */
	static constexpr float InnerAt = 5.9f / 14.f, OuterAt = 11.1f / 14.f, InnerTurns = 55.f, OuterTurns = -38.f;
	/** The dancers come while somebody is this close, as a share of the reach, and stay a little longer. */
	static constexpr float Notices = 1.7f, StaysFor = 2.5f;
	/** Nobody dances in front of the camera: closer than the first they are gone, up to the second they come back. */
	static constexpr float HideNear = 500.f, HideUntil = 750.f;
	/** The sound of the pour hits after 0.45 s. */
	static constexpr float Hits = 0.45f, DriesIn = 5.f, Arch = 420.f;
	static constexpr int32 MostTutus = 8;
	static inline const FLinearColor Smoothie = FLinearColor(1.f, 0.24f, 0.5f), Cream = FLinearColor(1.f, 0.72f, 0.82f);

public:
	virtual TArray<FName> Pieces() const override { return { "SawBallerina", "Tutu" }; }
	/** The blender runs as long as they dance. */
	virtual FPartClips Part() const override { return { IsDancing() ? TEXT("MusicBlender_Blend") : TEXT("MusicBlender_Idle"), TEXT(""), 1.f }; }
	virtual void Clear() override
	{
		FMergeAct::Clear();
		for (FDancer& D : Dancers) D = FDancer();
		TurnIn = TurnOut = 0; Audience = -100; Blended = Rung = 0; Pour = FPour(); Puddles.Reset();
	}

	virtual bool Fire(const FShot& W) override
	{
		const FVector C = CarAt();
		TArray<int32> Caught;
		for (const FSurfer* S : Near(C, W.Reach, W)) Caught.Add(S->Id);
		if (Caught.IsEmpty()) return false;
		const int32 Serial = Round().Serial;
		int32 Heard = 0;
		for (const int32 Id : Caught)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			const FVector Off = (S->Pos - C).GetSafeNormal2D();
			// They leave twirling, along with the ring that got them.
			const float Way = Off.Size2D() > 0. && FVector::Dist2D(S->Pos, C) < W.Reach * 0.62f ? 1.f : -1.f;
			FBlow Blow; Blow.End = Twirling(); Blow.Kick = Off * 380. + FVector(-Off.Y, Off.X, 0) * (Way * 420.f) + Skyward(Dice().FRandRange(380.f, 650.f));
			const FVector At = S->Pos;
			Strike(*S, W.Damage, W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return true;
			if (Heard++ < 2) Say("ballet_hit", At);
			if (Heard <= 6) Fx().Burst(At + Skyward(110), 3, 0.5f, Pinky, Froth, 0.4f);
		}
		return true;
	}

	/** Somebody the ring has beaten: one more for the jug. */
	virtual void Beaten(const FSurfer& S, bool bMine) override
	{
		if (!bMine || !EffectOn() || S.Info->bBoss) return;
		Blended = FMath::Min(Blended + 1, PerGlass() * FMath::RoundToInt(Effect(TEXT("Glasses"))));
	}

	virtual void Move(float Dt) override
	{
		Dance(Dt);
		if (Level() == 0) { Blended = Rung = 0; }
		if (AskedFor()) Blended = PerGlass() * FMath::RoundToInt(Effect(TEXT("Glasses")));
		Ring();
		for (FPuddle& P : Puddles) P.T += Dt;
		Puddles.RemoveAll([](const FPuddle& P) { return P.T >= DriesIn; });
		if (Pour.T < 0.f) LookForBoss(); else PourOn(Dt);
	}

	virtual void Draw() override
	{
		DrawDancers();
		DrawJug();
		for (const FPuddle& P : Puddles) Fx().Disc(P.At + Skyward(8), P.Wide * Eased(P.T * 4.f), Smoothie, 0.75f * FMath::Clamp((DriesIn - P.T) * 0.7f, 0.f, 1.f));
		Wear("Tutu", WeaponClips::Pirouette<ESurferClip>(), "Surfer_Pirouette", MostTutus);
	}

private:
	static ESurferClip Twirling() { constexpr ESurferClip C = WeaponClips::Pirouette<ESurferClip>(); return C == ESurferClip::Num ? ESurferClip::Spun : C; }

	// ---- the ballet

	bool IsDancing() const { return Now() - Audience < StaysFor; }

	/** They only come for an audience. Otherwise they'd stand in the view all the time. */
	void Dance(float Dt)
	{
		const double T = Now();
		const FShot W = Shot();
		const bool bCar = Level() > 0 && Car() && !AArsenal::bHideParts && !Round().IsOver();
		if (bCar && (Always() || Around(CarFlat(), W.Reach * Notices) > 0)) Audience = T;
		const bool bShow = bCar && IsDancing();
		TurnIn = FMath::Fmod(TurnIn + InnerTurns * Dt, 360.f); TurnOut = FMath::Fmod(TurnOut + OuterTurns * Dt, 360.f);
		const FVector C = CarAt(), Eye = Car() ? Car()->CameraPlace().GetLocation() : C;
		const FVector ToEye = (Eye - C).GetSafeNormal2D();
		bool bAny = false;
		for (int32 i = 0; i < All; ++i)
		{
			FDancer& D = Dancers[i];
			const bool bIn = i < Inner;
			const float A = bIn ? TurnIn + i * 360.f / Inner : TurnOut + (i - Inner) * 360.f / Outer;
			const FVector Dir = Toward(A);
			const FVector To = C + Dir * (W.Reach * (bIn ? InnerAt : OuterAt));
			const float Ground = Floor(FVector2f(To.X, To.Y), C.Z);
			const bool bNew = D.Step == EDance::Off;
			// On a slope they glide up and down instead of hopping from one stone to the next.
			D.At = FVector(To.X, To.Y, bNew ? Ground : FMath::FInterpTo(float(D.At.Z), Ground, Dt, 9.f));
			D.Yaw = YawAlong(Eye - D.At);
			D.T += Dt; D.Wait -= Dt;
			const auto Go = [&D](EDance Step) { D.Step = Step; D.T = 0.f; };
			// Whoever is between the camera and the car bows, so that you see where you drive.
			const bool bInView = FVector::DotProduct(Dir, ToEye) > 0.72;
			switch (D.Step)
			{
			case EDance::Off:
				if (!bShow) break;
				if (D.Wait > 0.f) break;
				Go(EDance::Appear);
				if (i % 4 == 0) Say("ballet_appear", D.At);
				break;
			case EDance::Appear:
				if (D.T >= ClipSeconds("SawBallerina", "Ballerina_Appear")) { Go(EDance::Turn); D.Wait = Dice().FRandRange(1.f, 9.f); }
				break;
			case EDance::Turn:
				if (bInView) Go(EDance::Curtsy);
				else if (D.Wait <= 0.f) { Go(EDance::Leap); D.Wait = Dice().FRandRange(5.f, 12.f); if (Dice().FRand() < 0.5f) Say("ballet_leap", D.At); }
				break;
			case EDance::Curtsy: if (!bInView && D.T > 0.5f) Go(EDance::Turn); break;
			case EDance::Leap: if (D.T >= ClipSeconds("SawBallerina", "Ballerina_Leap")) Go(EDance::Turn); break;
			case EDance::Vanish: if (D.T >= ClipSeconds("SawBallerina", "Ballerina_Vanish")) { Go(EDance::Off); D.Wait = 0.06f * i; } break;
			default: break;
			}
			if (!bShow && D.Step != EDance::Off && D.Step != EDance::Vanish) { Go(EDance::Vanish); if (i % 4 == 0) Say("ballet_vanish", D.At); }
			bAny |= D.Step != EDance::Off;
		}
		if (bAny) { Hum("ballet_loop", C); Hum("ballet_saws_loop", C); }
	}

	void DrawDancers()
	{
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		const FShot W = Shot();
		const float Size = FMath::Max(W.Look, 0.3f);
		for (int32 i = 0; i < All; ++i)
		{
			FDancer& D = Dancers[i];
			if (D.Step == EDance::Off) continue;
			const float Fade = FMath::Clamp((float(FVector::Dist2D(D.At, Eye)) - HideNear) / (HideUntil - HideNear), 0.f, 1.f);
			if (Fade <= 0.f) continue;
			const FName Clip = D.Step == EDance::Appear ? "Ballerina_Appear" : D.Step == EDance::Curtsy ? "Ballerina_Curtsy" : D.Step == EDance::Leap ? "Ballerina_Leap" : D.Step == EDance::Vanish ? "Ballerina_Vanish" : "Ballerina_Pirouette";
			// Everybody is at another point of the turn.
			Put("SawBallerina", FTransform(FPropArt::Facing(D.Yaw), D.At, FVector(Size)), Clip, D.Step == EDance::Turn ? Clock() + 0.11f * i : D.T, &D.Memo, Fade);
		}
	}

	// ---- the round effect: Smoothie

	int32 PerGlass() const { return FMath::Max(FMath::RoundToInt(Effect(TEXT("PerGlass"))), 1); }
	int32 Full() const { return Blended / PerGlass(); }

	/** Every full glass rings a little higher than the one before. */
	void Ring()
	{
		const int32 N = Full();
		if (N <= Rung) { Rung = N; return; }
		Rung = N;
		FSoundStep::Now.Add("smoothie_glass", N);
		const FVector At = Lid();
		Say("smoothie_glass", At);
		Fx().Burst(At, 8, 0.6f, Smoothie, Cream, 0.8f, 500.f);
	}

	/** The glass on the blender, from 30 to 67 cm above its foot in the art. */
	FTransform Glass() const { return FTransform(FQuat::Identity, FVector::ZeroVector, FVector(PartScale())) * PartPlace(); }
	FVector Lid() const { return Car() && Level() > 0 ? Glass().TransformPosition(FVector(0, 0, 70)) : CarAt() + Skyward(200); }

	/** The jug for the car isn't made yet. So the blender's own glass fills up, and once it's full, it foams over. */
	void DrawJug()
	{
		if (!PartShown() || !EffectOn() || Blended == 0) return;
		const float Fills = float(Blended) / FMath::Max(PerGlass() * Effect(TEXT("Glasses")), 1.f);
		const FTransform At = Glass();
		const float Size = float(At.GetScale3D().Z);
		Fx().Beam(At.TransformPosition(FVector(0, 0, 31)), At.TransformPosition(FVector(0, 0, 31 + 35.f * FMath::Clamp(Fills, 0.05f, 1.f))), 41.f * Size, Smoothie, 0.7f);
		if (Fills >= 1.f && FMath::FRand() < 0.15f) Fx().Puff(Lid(), FMath::FRandRange(12.f, 24.f) * Size, Cream, 0.7f, 0.9f, 0.5f, Skyward(90));
	}

	void LookForBoss()
	{
		if (Full() < 1 || !EffectOn() || !Car() || Round().IsOver()) return;
		const float Reach = Far(TEXT("PourMetres"));
		const FSurfer* Boss = nullptr;
		for (const FSurfer& S : Crowd().Surfers)
			if (!S.bDead && S.Info->bBoss && S.Boss.Act != EBossAct::Arrive && FVector::Dist2D(S.Pos, CarAt()) <= Reach && FMath::Abs(S.Pos.Z - CarAt().Z) < 900.)
				if (!Boss || S.MaxHealth > Boss->MaxHealth) Boss = &S;
		if (!Boss) return;
		Pour = FPour();
		Pour.T = 0.f; Pour.Boss = Boss->Id; Pour.Glasses = Full(); Pour.From = Lid(); Pour.To = Face(*Boss);
		Say("smoothie_pour", CarAt());
		// The whole ballet jumps for it.
		for (FDancer& D : Dancers) if (D.Step == EDance::Turn) { D.Step = EDance::Leap; D.T = 0.f; }
	}

	static FVector Face(const FSurfer& S) { return S.Pos + Skyward(260.f * FMath::Max(S.Size, 1.f)); }

	void PourOn(float Dt)
	{
		const float Was = Pour.T;
		Pour.T += Dt;
		const FSurfer* Boss = Who(Pour.Boss);
		if (!Boss || Boss->bDead) { Pour.T = -1.f; return; } // the jug stays full
		Pour.To = Face(*Boss); Pour.From = Lid();
		const float Power = FMath::Lerp(0.6f, 1.6f, FMath::Min(Pour.Glasses / 12.f, 1.f));
		if (Pour.T < Hits)
		{
			// One thick arc from the jug to his face. It gets longer and fatter with every frame.
			for (int32 i = 0; i < 14; ++i)
			{
				const float U = Pour.T / Hits * (i + FMath::FRand()) / 14.f;
				const FVector P = FMath::Lerp(Pour.From, Pour.To, double(U)) + Skyward(Arch * 4.f * U * (1.f - U)) + FMath::VRand() * (30. * Power);
				Fx().Puff(P, FMath::FRandRange(45.f, 85.f) * Power * (0.5f + U), i % 4 ? Smoothie : Cream, 0.3f, 1.f, 0.5f);
			}
			return;
		}
		if (Was >= Hits) { Pour.T = -1.f; return; }
		const int32 Glasses = Pour.Glasses, Id = Pour.Boss;
		const FVector At = Pour.To, Feet = OnFloor(FVector2f(At.X, At.Y), At.Z);
		Pour.T = -1.f;
		Blended = FMath::Max(Blended - Glasses * PerGlass(), 0); Rung = Full();
		Fx().Burst(At, 30, 2.2f * Power, Smoothie, Cream, 0.6f);
		Fx().Burst(At + Skyward(120), 16, 1.4f * Power, Sun, Sea, 0.8f); // fruit and flip-flops
		Fx().Foam(Feet + Skyward(40), 1.6f * Power);
		Fx().Ring(Feet, 900.f * Power, Smoothie, 0.5f);
		for (int32 i = 0; i < 5; ++i)
		{
			FPuddle P;
			const FVector Q = i ? Feet + Toward(i * 90.f + 30.f) * (330. * Power) : Feet;
			P.At = OnFloor(FVector2f(Q.X, Q.Y), Feet.Z); P.Wide = (i ? 190.f : 420.f) * Power;
			Puddles.Add(P);
		}
		Shake(Feet, 0.35f * Power);
		if (FSurfer* S = Who(Id)) Crowd().Hurt(*S, S->MaxHealth * Effect(TEXT("BossShare")) * Glasses, { INDEX_NONE, Weapon });
	}
};

static TWeaponAct<FFlamingoBlenderAct> FlamingoBlender(TEXT("FlamingoBlender"), TEXT("Flamingos"));
static FMergeEffect Smoothies(TEXT("FlamingoBlender"), TEXT("whoever they beat fills a jug, and the boss gets all of it"));
