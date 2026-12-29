#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "WeaponWear.h"

/**
 * Flamingo blender: inflatable flamingo and saw wheels. Eleven flamingos in tutus made of saw fish dance Swan Lake in two rings around the car.
 * Round effect, Smoothie: whoever they beat ends up in the jug around the blender. Close to a boss, all of it goes over him, and he is a milkshake for a while.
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
	/** When the ring last hit somebody, and when the jug last went over and how full it was. */
	double Struck = -100, PouredAt = -100;
	float PouredFrom = 0;
	/** What flies towards a boss right now. T is below 0 while nothing does. */
	struct FPour { float T = -1; int32 Boss = 0, Glasses = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; } Pour;
	struct FPuddle { FVector At = FVector::ZeroVector; float T = 0, Wide = 0; };
	TArray<FPuddle> Puddles;
	/** Whipped cream, a cherry and a straw on the boss's head. T is since it landed, Gone since it started to melt. */
	struct FHat { int32 Boss = 0; float T = 0, Left = 0, Gone = 0; FTransform At; FPropMemo Memo; };
	TArray<FHat> Hats;
	FPropMemo Jug, Blob;

	/** Where the rings are, as a share of the reach: 5.9 and 11.1 m of 14. A tutu reaches 2.9 m to each side, so together they cover all of it. */
	static constexpr float InnerAt = 5.9f / 14.f, OuterAt = 11.1f / 14.f, InnerTurns = 55.f, OuterTurns = -38.f;
	/** The dancers come while somebody is this close, as a share of the reach, and stay a little longer. */
	static constexpr float Notices = 1.7f, StaysFor = 2.5f;
	/** Nobody dances in front of the camera: closer than the first they are gone, up to the second they come back. */
	static constexpr float HideNear = 500.f, HideUntil = 750.f;
	/** The sound of the pour hits after 0.45 s. In the art the smoothie leaves the jug at frame 6, and a jug that isn't nearly full must not play the clip that starts brim-full. */
	static constexpr float Leaves = 5 / 30.f, Hits = 0.45f, NearlyFull = 0.85f, DriesIn = 5.f, Arch = 420.f;
	static constexpr int32 MostTutus = 8;
	static inline const FLinearColor Smoothie = FLinearColor(1.f, 0.24f, 0.5f), Cream = FLinearColor(1.f, 0.72f, 0.82f);

public:
	virtual TArray<FName> Pieces() const override { return { "SawBallerina", "Tutu", "SmoothieJug", "SmoothieBlob", "SmoothieSplash", "SmoothiePuddle", "SmoothieHat" }; }
	/** The blender runs as long as they dance. */
	virtual FPartClips Part() const override { return { IsDancing() ? TEXT("MusicBlender_Blend") : TEXT("MusicBlender_Idle"), TEXT(""), 1.f }; }
	virtual void Clear() override
	{
		FMergeAct::Clear();
		for (FDancer& D : Dancers) D = FDancer();
		TurnIn = TurnOut = 0; Audience = -100; Blended = Rung = 0; Pour = FPour(); Puddles.Reset(); Hats.Reset();
		Struck = PouredAt = -100; PouredFrom = 0;
	}

	virtual bool Fire(const FShot& W) override
	{
		const FVector C = CarAt();
		TArray<int32> Caught;
		for (const FSurfer* S : Near(C, W.Reach, W)) Caught.Add(S->Id);
		if (Caught.IsEmpty()) return false;
		Struck = Now();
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
		WatchPart(); // without it PartShown() is never true, and there is no jug
		Dance(Dt);
		if (Level() == 0) { Blended = Rung = 0; }
		if (AskedFor()) Blended = PerGlass() * FMath::RoundToInt(Effect(TEXT("Glasses")));
		Ring();
		for (FPuddle& P : Puddles) P.T += Dt;
		Puddles.RemoveAll([](const FPuddle& P) { return P.T >= DriesIn; });
		MoveHats(Dt);
		if (Pour.T < 0.f) LookForBoss(); else PourOn(Dt);
	}

	virtual void Draw() override
	{
		DrawDancers();
		DrawJug();
		DrawPour();
		DrawHats();
		// The art is 16 cm high at a radius of a metre. On the road it stays that flat.
		for (const FPuddle& P : Puddles) { const float R = FMath::Max(P.Wide * Eased(P.T * 4.f) / 100.f, 0.02f); Put("SmoothiePuddle", FTransform(OnSlope(P.At, P.Wide), P.At + Skyward(4), FVector(R, R, 0.8f)), NAME_None, 0.f, nullptr, FMath::Clamp((DriesIn - P.T) * 0.7f, 0.f, 1.f)); }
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
		const float Size = FMath::Max(W.Look, 0.3f) * (ACrowd::bSmallWeapons ? .48f : 1.f);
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

	/** The blender's own transform. The jug stands around its glass, so it has to jump along with every hit, as in AArsenal::DrawParts. */
	FTransform Blender() const
	{
		FTransform At = PartNow();
		const float Since = float(Now() - Struck);
		if (Since >= 0.f) At.SetScale3D(At.GetScale3D() * double(1.f + 0.16f * FMath::Exp(-Since * 9.f) * FMath::Cos(Since * 30.f)));
		return At;
	}
	FVector Lid() const { return Car() && Level() > 0 ? PartNow().TransformPosition(FVector(0, 0, 70)) : CarAt() + Skyward(200); }
	float Fills() const { return FMath::Clamp(float(Blended) / FMath::Max(PerGlass() * Effect(TEXT("Glasses")), 1.f), 0.f, 1.f); }

	void DrawJug()
	{
		if (!PartShown() || !EffectOn()) return;
		const float Since = float(Now() - PouredAt), Tips = ClipSeconds("SmoothieJug", "SmoothieJug_Pour");
		if (Since < Tips && PouredFrom >= NearlyFull) { Put("SmoothieJug", Blender(), "SmoothieJug_Pour", Since, &Jug); return; }
		// This clip isn't played: every moment of it is one level, from empty to brim-full.
		const float Shows = Since < Tips ? FMath::Lerp(PouredFrom, Fills(), FMath::Clamp((Since - Leaves) / (Tips - Leaves), 0.f, 1.f)) : Fills();
		Put("SmoothieJug", Blender(), "SmoothieJug_Fill", Shows * ClipSeconds("SmoothieJug", "SmoothieJug_Fill"), &Jug);
		if (Fills() >= 1.f && FMath::FRand() < 0.1f) Fx().Puff(Lid(), FMath::FRandRange(12.f, 24.f), Cream, 0.7f, 0.9f, 0.5f, Skyward(90));
	}

	void LookForBoss()
	{
		if (Full() < 1 || !EffectOn() || !Car() || Round().IsOver()) return;
		const float Reach = Far(TEXT("PourMetres"));
		const FSurfer* Boss = nullptr;
		for (const FSurfer& S : Crowd().Surfers)
			if (!S.bDead && !S.bUnder && S.Info->bBoss && S.Boss.Act != EBossAct::Arrive && FVector::Dist2D(S.Pos, CarAt()) <= Reach && FMath::Abs(S.Pos.Z - CarAt().Z) < 900.)
				if (!Boss || S.MaxHealth > Boss->MaxHealth) Boss = &S;
		if (!Boss) return;
		Pour = FPour();
		Pour.T = 0.f; Pour.Boss = Boss->Id; Pour.Glasses = Full(); Pour.From = Lid(); Pour.To = Mouth(*Boss);
		PouredAt = Now(); PouredFrom = Fills();
		Say("smoothie_pour", CarAt());
		// The whole ballet jumps for it.
		for (FDancer& D : Dancers) if (D.Step == EDance::Turn) { D.Step = EDance::Leap; D.T = 0.f; }
	}

	/** ACrowd::Hat() comes with the hook-up. Without it the bosses with a model get no hat. */
	template <class C> static bool HatOf(const C& In, const FSurfer& S, FTransform& Out)
	{
		if constexpr (requires { In.Hat(S, Out); }) return In.Hat(S, Out); else return false;
	}

	/** Where a hat sits on him right now. False if nobody knows. */
	bool HatPlace(const FSurfer& S, FTransform& Out) const
	{
		FTransform Sits(FQuat::Identity, FVector(0, 0, 172), FVector(0.25f)); // as long as a boss has no model, a big surfer stands in
		if (S.Kind && !HatOf(Crowd(), S, Sits)) return false;
		Out = Sits * FTransform(FPropArt::Facing(S.Yaw), S.Pos, FVector(S.Size));
		return true;
	}

	/** Below the hat, on the side of his head that the car sees. */
	FVector Mouth(const FSurfer& S) const
	{
		FTransform H;
		if (!HatPlace(S, H)) return S.Pos + Skyward(260.f * FMath::Max(S.Size, 1.f));
		const float R = float(H.GetScale3D().X) * 100.f;
		return H.GetLocation() + (CarAt() - H.GetLocation()).GetSafeNormal2D() * (R * 1.1f) - Skyward(R * 0.6f);
	}

	static float PowerOf(int32 Glasses) { return FMath::Lerp(0.6f, 1.6f, FMath::Min(Glasses / 12.f, 1.f)); }
	FVector OnArc(float U) const { return FMath::Lerp(Pour.From, Pour.To, double(U)) + Skyward(Arch * 4.f * U * (1.f - U)); }

	/** One huge gulp on its way to his face. */
	void DrawPour()
	{
		if (Pour.T < Leaves || Pour.T >= Hits) return;
		const float U = (Pour.T - Leaves) / (Hits - Leaves);
		Put("SmoothieBlob", FTransform(Along(OnArc(U + 0.03f) - OnArc(U)), OnArc(U), FVector(PowerOf(Pour.Glasses) * FMath::Min(0.3f + U * 2.f, 1.f))), "SmoothieBlob_Fly", Pour.T, &Blob);
	}

	void MoveHats(float Dt)
	{
		for (FHat& H : Hats)
		{
			H.T += Dt; H.Left -= Dt;
			if (!Who(H.Boss)) H.Left = FMath::Min(H.Left, 0.f); // it melts where he was
			if (H.Left <= 0.f) H.Gone += Dt;
		}
		Hats.RemoveAll([this](const FHat& H) { return H.Gone >= ClipSeconds("SmoothieHat", "SmoothieHat_Off"); });
	}

	void DrawHats()
	{
		const float Lands = ClipSeconds("SmoothieHat", "SmoothieHat_On");
		for (FHat& H : Hats)
		{
			if (const FSurfer* S = Who(H.Boss)) HatPlace(*S, H.At);
			const FName Clip = H.Gone > 0.f ? "SmoothieHat_Off" : H.T < Lands ? "SmoothieHat_On" : "SmoothieHat_Idle";
			Put("SmoothieHat", H.At, Clip, H.Gone > 0.f ? H.Gone : H.T < Lands ? H.T : H.T - Lands, &H.Memo);
		}
	}

	void PutOnHat(const FSurfer& S)
	{
		const float Lasts = Effect(TEXT("HatSeconds"));
		FTransform At;
		if (Lasts <= 0.f || !HatPlace(S, At)) return;
		const int32 Id = S.Id;
		if (FHat* Old = Hats.FindByPredicate([Id](const FHat& H) { return H.Boss == Id && H.Gone <= 0.f; })) { Old->Left = Lasts; return; }
		FHat H;
		H.Boss = Id; H.Left = Lasts; H.At = At;
		Hats.Add(MoveTemp(H));
	}

	void PourOn(float Dt)
	{
		const float Was = Pour.T;
		Pour.T += Dt;
		const FSurfer* Boss = Who(Pour.Boss);
		if (!Boss || Boss->bDead) { Pour.T = -1.f; return; } // the jug stays full
		Pour.To = Mouth(*Boss); Pour.From = Lid();
		const float Power = PowerOf(Pour.Glasses);
		if (Pour.T < Hits)
		{
			// What the gulp loses on the way
			if (Pour.T >= Leaves) for (int32 i = 0; i < 3; ++i) Fx().Puff(OnArc((Pour.T - Leaves) / (Hits - Leaves) * FMath::FRand()) + FMath::VRand() * (30. * Power), FMath::FRandRange(20.f, 45.f) * Power, i ? Smoothie : Cream, 0.3f, 1.f, 0.5f);
			return;
		}
		if (Was >= Hits) { Pour.T = -1.f; return; }
		const int32 Glasses = Pour.Glasses, Id = Pour.Boss;
		const FVector At = Pour.To, Feet = OnFloor(FVector2f(At.X, At.Y), At.Z);
		Pour.T = -1.f;
		Blended = FMath::Max(Blended - Glasses * PerGlass(), 0); Rung = Full();
		Show("SmoothieSplash", "SmoothieSplash_Burst", FTransform(FPropArt::Facing(YawAlong(CarAt() - At)), At, FVector(Power)), ClipSeconds("SmoothieSplash", "SmoothieSplash_Burst"), 0.1f);
		Fx().Burst(At, 12, 1.6f * Power, Smoothie, Cream, 0.6f);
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
		if (const FSurfer* S = Who(Id)) PutOnHat(*S);
		if (FSurfer* S = Who(Id)) Crowd().Hurt(*S, S->MaxHealth * Effect(TEXT("BossShare")) * Glasses, { INDEX_NONE, Weapon });
	}
};

static TWeaponAct<FFlamingoBlenderAct> FlamingoBlender(TEXT("FlamingoBlender"), TEXT("Flamingos"));
static FMergeEffect Smoothies(TEXT("FlamingoBlender"), TEXT("whoever they beat fills a jug, and the boss gets all of it"));
