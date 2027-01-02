// Glare, the lighthouse. One enormous eye that is also the lamp, and whoever she looks at catches fire. Follows Lighthouse in sim/more-towers.mjs.
#include "GlareAct.h"
#include "InstancePool.h"
#include "MovingWater.h"
#include "PhoneUnseen.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "ViewCull.h"

namespace
{
	const FLinearColor Lantern(1.f, 0.78f, 0.32f), Flame(1.f, 0.2f, 0.01f), Smoke(0.05f, 0.045f, 0.04f), Brass(1.f, 0.62f, 0.12f);
	/** Her neck and the middle of her eye in cm, how far in front of that the beams start, and how long they are made. */
	constexpr float Neck = 910.f, Eye = 510.f, Pupil = 220.f, Glass = 610.f, BeamLong = 3000.f, FocusLong = 2400.f, SpotWide = 220.f;
	/** The hot spot hurts this often. */
	constexpr float Beat = 0.1f;
	/** Into her honk when the horn sounds. */
	constexpr float Honks = 0.3f;

	/** A face. Angles in degrees: her lids, her brows (more is angrier), how far she nods and leans forward, and how far the shaft leans. Up in cm. */
	struct FMood { float Top, Bottom, Brow, BrowUp, Pupil, Nod, Lean, Up, EyeDown, EyeSide, Sway, Vane; };
	const FMood Rest{ 0, 0, 0, 0, 1, 4, 0, 0, 0, 0, 0, 0 }, Watching{ 7, 0, 6, 0, 0.9f, 9, 0, 0, 3, 0, 0, 0 }, Burning{ 14, -9, 14, -8, 0.5f, 12, 5, 20, 0, 0, 0, 0 }, SawThat{ -22, 5, -3, 32, 0.72f, 6, 3, 90, 0, 0, 0, 0 },
		Unimpressed{ 19, -4, 0, -5, 1, -5, 0, 0, 12, 20, 0, 0 }, Honking{ 24, -15, 10, 10, 0.6f, 2, -3, 10, 0, 0, 0, 0 }, Shut{ 40, -22, -12, 12, 1, 15, 6, 0, 0, 0, 2.5f, 75 };
	FMood Mix(const FMood& A, const FMood& B, float Q)
	{
		const auto L = [Q](float X, float Y) { return X + (Y - X) * Q; };
		return { L(A.Top, B.Top), L(A.Bottom, B.Bottom), L(A.Brow, B.Brow), L(A.BrowUp, B.BrowUp), L(A.Pupil, B.Pupil), L(A.Nod, B.Nod), L(A.Lean, B.Lean), L(A.Up, B.Up), L(A.EyeDown, B.EyeDown), L(A.EyeSide, B.EyeSide), L(A.Sway, B.Sway), L(A.Vane, B.Vane) };
	}
	struct FMoment { float At; const FMood* Mood; };
	/** Her moves: which face when. Everything about her is slow, except being knocked out. */
	const FMoment Idles[] = { { 0.f, &Rest }, { 2.5f, &Rest }, { 4.5f, &Unimpressed }, { 7.f, &Unimpressed }, { 9.f, &Rest } }, Spots[] = { { 0.f, &Rest }, { 0.25f, &SawThat }, { 1.1f, &SawThat }, { 1.9f, &Watching } },
		HonkKeys[] = { { 0.f, &Watching }, { 0.24f, &Unimpressed }, { 0.3f, &Honking }, { 0.7f, &Honking }, { 1.3f, &Watching } }, Outs[] = { { 0.f, &Watching }, { 0.2f, &SawThat }, { 0.9f, &Shut } };
	template <int32 N> FMood Face(const FMoment (&Keys)[N], float Time)
	{
		for (int32 i = 1; i < N; ++i) if (Time < Keys[i].At) return Mix(*Keys[i - 1].Mood, *Keys[i].Mood, FMath::SmoothStep(0.f, 1.f, (Time - Keys[i - 1].At) / (Keys[i].At - Keys[i - 1].At)));
		return *Keys[N - 1].Mood;
	}
	FVector2f Flat(const FVector& P) { return FVector2f(P.X, P.Y); }
	/** Art that runs along +Y, from here to there. */
	FTransform Along(const FVector& From, const FVector& To, const FVector& Size) { return FTransform(FRotationMatrix::MakeFromYZ(To - From, FVector::UpVector).ToQuat(), From, Size); }

	struct FGlareStage
	{
		TWeakObjectPtr<ARoundGame> Round;
		TWeakObjectPtr<UStaticMesh> BurnMesh;
		TWeakObjectPtr<UInstancedStaticMeshComponent> BurnMeshComp;
		FInstancePool BurnPool;
		TArray<int32> PerTowerCounts;
	};
	FGlareStage GlareStageNow;

	FGlareStage& GlareStageOf(ARoundGame& InRound)
	{
		if (GlareStageNow.Round.Get() != &InRound)
		{
			if (UInstancedStaticMeshComponent* Old = GlareStageNow.BurnMeshComp.Get()) Old->DestroyComponent();
			GlareStageNow = FGlareStage();
			GlareStageNow.Round = &InRound;
		}
		return GlareStageNow;
	}
}

class FGlareAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void Begin() override
	{
		Sweep = T.GetActorRotation().Yaw + 90.f;
		const int32 BurnIdx = Piece("GL_FX_Burn");
		if (UStaticMesh* BurnMeshPtr = BurnIdx != INDEX_NONE ? T.Pieces[BurnIdx].Mesh.Get() : nullptr)
		{
			GlareStageOf(R).BurnMesh = BurnMeshPtr;
		}
		if (!FTowerArt::bCleanTowerFx)
		{
			if (!Beam) { Beam = Copy("GL_FX_Beam"); if (Beam) Beam->SetVisibility(false); }
			for (int32 SpotIdx = 0; SpotIdx < 3; ++SpotIdx)
			{
				if (!Discs[SpotIdx]) { Discs[SpotIdx] = Copy("GL_FX_Spot"); if (Discs[SpotIdx]) Discs[SpotIdx]->SetVisibility(false); }
			}
			if (!Shorts.Mesh)
			{
				if (UStaticMesh* BurnMesh = BurnIdx != INDEX_NONE ? T.Pieces[BurnIdx].Mesh.Get() : nullptr)
				{
					Shorts.Mesh = FInstancePool::Make(&T, BurnMesh, 0, false, true, 16);
					T.Keep(Shorts.Mesh);
					Shorts.End();
				}
			}
		}
	}
	void ReleasePooledFx()
	{
		if (BeamHandle == FTowerArt::InvalidHandle
			&& DiscHandles[0] == FTowerArt::InvalidHandle
			&& DiscHandles[1] == FTowerArt::InvalidHandle
			&& DiscHandles[2] == FTowerArt::InvalidHandle) return;
		if (FTowerArt* Art = R.TowerVisualsOrNull())
		{
			if (BeamHandle != FTowerArt::InvalidHandle) Art->Remove(BeamHandle);
			for (int32 Idx = 0; Idx < 3; ++Idx) if (DiscHandles[Idx] != FTowerArt::InvalidHandle) Art->Remove(DiscHandles[Idx]);
		}
		else
		{
			BeamHandle = FTowerArt::InvalidHandle;
			for (int32 Idx = 0; Idx < 3; ++Idx) DiscHandles[Idx] = FTowerArt::InvalidHandle;
		}
	}
	virtual ~FGlareAct() override { ReleasePooledFx(); }
	virtual void End() override { ReleasePooledFx(); FGlare::AreaUntil = 0; } // the next round counts its seconds from the start again

	virtual void TiersChanged() override { T.SetBlock(400.f); }

	virtual void KnockedOut(bool bOut) override
	{
		if (!bOut) return; // she opens her eye again by herself, slowly
		R.Noise2D("GlareOut");
		HonkTime = SpotTime = -1.f; NoonTime = 9.f;
		bBeam = bSweeps = bFocus = bFocusTwo = false;
	}

	/** High beams: the car's weapons cover more ground near her. */
	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const float More = T.Stat("CarArea");
		if (More <= 0.f || FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) > T.Stat("AllyRadius") * 100.f) return;
		const double Now = C->Clock();
		FGlare::Area = FMath::Max(FGlare::CarArea(Now), More);
		FGlare::AreaUntil = Now + 1.0;
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		const double Now = C->Clock();
		const ABuggyPawn* Car = R.Car();
		const bool bNow = FGlare::bNow && InRange.Num();
		if (bNow) FGlare::bNow = false;
		Thought = Now;
		if (InRange.Num() && Now > SeenUntil && SpotTime < 0.f) { SpotTime = 0.f; if (T.Every("voice", 12.f)) R.Noise("GlareVoice", Lamp()); }
		if (InRange.Num()) SeenUntil = Now + 6.0;

		// ---- the beam that goes round, and the one that follows your car
		const float Turned = 360.f * Dt / FMath::Max(T.Stat("SweepSeconds", 6.f), 0.5f) * T.Rate;
		Sweep = FMath::Fmod(Sweep + Turned, 360.f);
		const bool bFight = InRange.Num() || R.GetPhase() == ERoundPhase::Fighting;
		const bool bFollows = bFight && Car && T.Stat("FollowRadius") > 0.f && FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) < T.Range();
		const bool bTwo = T.Stat("BeamCount", 1.f) > 1.5f;
		bSweeps = bFight && (!bFollows || bTwo);
		if (bFollows) for (FSurfer* S : C->Gather(Flat(Car->GetActorLocation()), T.Stat("FollowRadius") * 100.f)) Burn(*S);
		if (bSweeps)
		{
			const FVector2f Me2 = Flat(T.GetActorLocation());
			for (FSurfer* S : InRange)
			{
				if (S->bDead) continue;
				const FVector2f D = S->Flat() - Me2;
				const float Half = FMath::RadiansToDegrees(FMath::Atan2(T.Stat("BeamWidth", 5.f) * 50.f, FMath::Max(D.Size(), 1.f)));
				const float Off = FMath::FindDeltaAngleDegrees(Sweep, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)));
				if (Off < Half && Off > -Turned - Half) Burn(*S);
			}
		}

		// ---- the magnifying glass: one very hot spot, and a second one from the second eye
		const FSurfer* Closest = InRange.Num() ? T.First(InRange) : nullptr;
		const bool bGlass = T.Stat("FocusDps") > 0.f && InRange.Num();
		bFocus = bGlass && (bFollows || Closest); bFocusTwo = bGlass && bFollows && bTwo && Closest;
		if (bFocus) FocusAt = FMath::VInterpTo(FocusAt.IsZero() || !bWasFocus ? (bFollows ? Car->GetActorLocation() : Closest->Pos) : FocusAt, bFollows ? Car->GetActorLocation() : Closest->Pos, Dt, 14.f);
		if (bFocusTwo) FocusTwoAt = FMath::VInterpTo(bWasTwo ? FocusTwoAt : Closest->Pos, Closest->Pos, Dt, 14.f);
		bWasFocus = bFocus; bWasTwo = bFocusTwo;
		if ((Tick += Dt) >= Beat)
		{
			const float Damage = T.Stat("FocusDps") * T.Rate * Tick;
			Tick = 0.f;
			if (bFocus) Roast(FocusAt, Damage);
			if (bFocusTwo) Roast(FocusTwoAt, Damage);
		}
		// Where her big eye looks: at the hot spot, at your car, or round and round.
		bBeam = bFight;
		bAimed = bFocus || bFollows;
		if (bAimed) AimAt = bFocus ? FocusAt : Car->GetActorLocation();

		// ---- High Noon
		if (T.Stat("NoonEvery") > 0.f && C->Alive() > (bNow ? 0 : 8) && (T.Every("noon", T.Stat("NoonEvery") / T.Rate) || bNow))
		{
			const float Far = T.Stat("NoonRadius") * 100.f;
			NoonTime = 0.f; ++FGlare::Noons;
			for (FSurfer* S : C->Gather(Flat(T.GetActorLocation()), Far)) { Ignite(*S, T.Stat("NoonDps"), T.Stat("NoonSeconds")); Mine(*S); }
			R.Noise2D("GlareNoon");
			R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 60), Far, Lantern, 1.1f);
			R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 60), Far * 0.6f, Flame, 0.8f);
			R.Fx()->Burst(Lamp(), 90, 2.2f, Lantern, Flame, 2.f, 200.f);
			if (R.Car()) R.Car()->Shake(FMath::Clamp(1.f - FVector::Dist(R.Car()->GetActorLocation(), T.GetActorLocation()) / 9000.f, 0.f, 0.5f));
		}
		if (NoonTime < 1.6f)
		{
			// Rays all the way round, turning slowly.
			NoonTime += Dt;
			const float Q = FMath::Sin(FMath::Clamp(NoonTime / 1.6f, 0.f, 1.f) * PI);
			for (int32 i = 0; i < 10; ++i)
			{
				const float Way = i * PI / 5.f + NoonTime * 0.5f;
				R.Fx()->Beam(Lamp(), Lamp() + FVector(FMath::Cos(Way), FMath::Sin(Way), -0.12) * (4200. * Q), 90.f * Q, i % 2 ? Lantern : Flame, 2.5f * Q);
			}
		}

		// ---- the foghorn: every tower nearby shoots again at once
		if (T.Stat("HornEvery") > 0.f && InRange.Num() && HonkTime < 0.f && (T.Every("horn", T.Stat("HornEvery")) || bNow)) { HonkTime = 0.f; bHonked = false; R.Noise("GlareHorn", Lamp()); }
		if (HonkTime >= 0.f)
		{
			HonkTime += Dt;
			if (HonkTime >= Honks && !bHonked)
			{
				bHonked = true; ++FGlare::Honks;
				const float Far = T.Stat("AllyRadius") * 100.f;
				for (ATowerActor* O : R.AllTowers())
				{
					if (O == &T || O->IsKnockedOut() || FVector::Dist2D(O->GetActorLocation(), T.GetActorLocation()) > Far) continue;
					O->Hurry(T.Stat("HornSkip"));
					R.Fx()->Ring(O->GetActorLocation() + FVector(0, 0, 80), 620.f, Brass, 0.45f);
				}
				R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 80), FMath::Min(Far, 5000.f), Brass, 0.6f);
			}
			if (HonkTime > 1.3f) HonkTime = -1.f;
		}
	}

protected:
	virtual bool ThrottleKeepOffscreen() const override { return true; }
	virtual bool KeepShapeWhenOffscreen() const override
	{
		if (!bBeam && Shorts.Num() == 0) return false;
		if (FPhoneUnseen::OffscreenSkip())
		{
			const FViewCull& View = FViewCull::Current(R.GetWorld());
			if (View.bValid)
			{
				if (Shorts.Num() > 0) return true;
				if (bBeam && bAimed && View.InFrustum(AimAt, 1400.f)) return true;
				if (bBeam && bFocus && View.InFrustum(FocusAt, 1200.f)) return true;
				if (bBeam && bFocusTwo && View.InFrustum(FocusTwoAt, 1200.f)) return true;
				if (bBeam && bSweeps)
				{
					const float Far = T.Range() * 0.75f, Way = FMath::DegreesToRadians(Sweep);
					const FVector End = T.GetActorLocation() + FVector(FMath::Cos(Way) * Far, FMath::Sin(Way) * Far, 0.f);
					if (View.InFrustum(End, 1400.f)) return true;
				}
				return false;
			}
		}
		return true;
	}

	virtual void Shape(float Dt) override
	{
		const double Now = C->Clock();
		const bool bOut = T.IsKnockedOut(), bLive = !bOut && Now - Thought < 0.5;
		const ABuggyPawn* Car = R.Car();
		Clock += Dt;
		if (SpotTime >= 0.f && (SpotTime += Dt) > 1.9f) SpotTime = -1.f;
		// Down in a second, and up again at half the speed.
		OutTime = bOut ? FMath::Min(OutTime + Dt, 0.9f) : FMath::Max(OutTime - Dt * 0.5f, 0.f);

		// ---- her face
		static const FName N_LidTops[] = { "GL_LidTop", "S4_LidTop", "S6_LidTop" };
		static const FName N_LidBots[] = { "GL_LidBottom", "S4_LidBottom", "S6_LidBottom" };
		static const FName N_BrowL("GL_Brow_L"), N_BrowR("GL_Brow_R"), N_Pupil("GL_Pupil"), N_Crane("GL_Crane"), N_Sway("GL_Sway");
		static const FName N_Yaw("GL_Yaw"), N_Pitch("GL_Pitch"), N_Eye("GL_Eye"), N_S3Glass("S3_Glass"), N_BeamWidth("BeamWidth");
		static const FName N_FXBeam("GL_FX_Beam"), N_S3FXBeam("S3_FX_Beam"), N_S3FXFocus("S3_FX_Focus");
		static const FName N_SmallEyes[] = { "S5_Eye", "S6_SmallEye" };
		static const FName N_RingA("L6_Ring_A"), N_RingB("L6_Ring_B"), N_Moons("L6_Moons"), N_LampL("L4_Lamp_L"), N_LampR("L4_Lamp_R");
		static const FName N_Vane("GL_Vane"), N_S6Flames("S6_Flames"), N_L6Glow("L6_Glow");
		static const FName N_FlapT("S2_Flap_T"), N_FlapB("S2_Flap_B"), N_FlapL("S2_Flap_L"), N_FlapR("S2_Flap_R");
		static const FName N_L5Horn("L5_Horn"), N_L5FXHonk("L5_FX_Honk"), N_Counter("GL_Counter"), N_KOCounter("GL_KO_Counter");
		static const FName N_SweepLoop("lighthouse_sweep_loop"), N_SpotLoop("lighthouse_spot_loop");
		const bool bShines = bLive && bBeam && OutTime <= 0.f;
		const FMood Want = OutTime > 0.f ? Face(Outs, OutTime) : HonkTime >= 0.f ? Face(HonkKeys, HonkTime) : SpotTime >= 0.f ? Face(Spots, SpotTime) : bShines && Now < HotUntil ? Burning : bShines ? Watching : Face(Idles, FMath::Fmod(Clock, 9.f));
		Mood = Mix(Mood, Want, 1.f - FMath::Exp(-Dt * (OutTime > 0.f || HonkTime >= 0.f || SpotTime >= 0.f ? 24.f : 6.f)));
		const FQuat LidTopQ = Gaze(0.f, -Mood.Top), LidBotQ = Gaze(0.f, -FMath::Min(Mood.Bottom + 0.8f * FMath::Max(-EyePitch, 0.f), 20.f));
		for (const FName N : N_LidTops) Turn(N, LidTopQ);
		for (const FName N : N_LidBots) Turn(N, LidBotQ);
		Turn(N_BrowL, FQuat(FVector::RightVector, FMath::DegreesToRadians(Mood.Brow))); Turn(N_BrowR, FQuat(FVector::RightVector, -FMath::DegreesToRadians(Mood.Brow)));
		if (const int32 I = Piece(N_BrowL); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, Mood.BrowUp));
		if (const int32 I = Piece(N_BrowR); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, Mood.BrowUp));
		if (const int32 I = Piece(N_Pupil); I != INDEX_NONE) Pose[I].SetScale3D(FVector(Mood.Pupil, 1.f, Mood.Pupil));

		// ---- her neck. The steel frame of Lookout 3 doesn't bend.
		const float High = (A >= 6 ? 260.f : 0.f) + (B >= 6 ? 520.f : 0.f) + Mood.Up;
		const FQuat Lean = Gaze(0.f, -Mood.Lean);
		if (const int32 I = Piece(N_Crane); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, High));
		Turn(N_Crane, Lean);
		if (B < 3) Turn(N_Sway, Gaze(0.f, -Mood.Sway) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Mood.Sway)));

		// ---- where she looks
		const FVector Middle = FVector(0, 0, Neck + High) + Lean.RotateVector(FVector(0, 0, Eye));
		const FTransform& Me3 = T.GetActorTransform();
		const bool bGlass = A >= 3 && A < 6;
		const bool bLooks = bShines ? bAimed : !bOut && Car && FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) < 6000.;
		const float Around = FMath::FindDeltaAngleDegrees((float)T.GetActorRotation().Yaw + 90.f, Sweep);
		float Yaw = Around, Pitch = -FMath::RadiansToDegrees(FMath::Atan2((float)Middle.Z, T.Range() * 0.75f)), Long = T.Range() * 0.75f;
		if (bLooks)
		{
			const FVector To = bShines ? AimAt : Car->GetActorLocation() + FVector(0, 0, 60);
			const FVector D = Lean.UnrotateVector(Me3.InverseTransformPositionNoScale(To) - Middle);
			Yaw = FMath::RadiansToDegrees(FMath::Atan2(-D.X, D.Y)); Pitch = FMath::RadiansToDegrees(FMath::Atan2(D.Z, D.Size2D()));
			Long = D.Size();
		}
		else if (bShines) Long = FMath::Sqrt(FMath::Square(Long) + FMath::Square((float)Middle.Z));
		else { Yaw = HeadYaw; Pitch = 0.f; }
		// Going round, the head is the lamp. Otherwise it follows at its own pace, and the eye is quicker.
		const float Fast = (bGlass ? 130.f : 80.f) * FGlare::Turn / 100.f;
		if (bShines && !bAimed) HeadYaw = Yaw;
		else HeadYaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(HeadYaw, Yaw), -Fast * Dt, Fast * Dt);
		const float Nod = bShines || bLooks ? FMath::Clamp(Pitch, -15.f, 10.f) : -Mood.Nod;
		HeadPitch = FMath::FInterpTo(HeadPitch, Nod, Dt, 6.f);
		const float Side = bGlass ? 6.f : 28.f, WantSide = bShines || bLooks ? FMath::Clamp(FMath::FindDeltaAngleDegrees(HeadYaw, Yaw), -Side, Side) : Mood.EyeSide, WantUp = bShines || bLooks ? FMath::Clamp(Pitch - HeadPitch, bGlass ? -23.f : -28.f, bGlass ? 10.f : 28.f) : -Mood.EyeDown;
		EyeYaw = FMath::FInterpTo(EyeYaw, bOut ? 0.f : WantSide, Dt, 16.f); EyePitch = FMath::FInterpTo(EyePitch, bOut ? 0.f : WantUp, Dt, 16.f);
		Turn(N_Yaw, Gaze(HeadYaw, 0.f)); Turn(N_Pitch, Gaze(0.f, HeadPitch)); Turn(N_Eye, Gaze(EyeYaw, EyePitch)); Turn(N_S3Glass, Gaze(0.f, EyePitch));

		// ---- the light itself, as long as she looks where she wants to look
		const float Width = FMath::Sqrt(T.Stat(N_BeamWidth, 5.f) / 5.f);
		Show(N_FXBeam, bShines && !(bGlass && bFocus)); Stretch(N_FXBeam, Width, FMath::Max(Long - Pupil, 100.f) / BeamLong);
		Show(N_S3FXBeam, bShines && bGlass && bFocus); Show(N_S3FXFocus, bShines && bGlass && bFocus); Stretch(N_S3FXFocus, 1.f, FMath::Max(Long - Glass, 100.f) / FocusLong);
		DrawLoose(bShines, bLive);
		DrawShorts(bLive);

		// ---- the second eye looks where the big one doesn't
		const float There = bFocusTwo && bShines ? LocalYaw(FocusTwoAt) : bShines && bSweeps && bAimed ? Around : HeadYaw - 128.f;
		const FQuat SmallEyeQ = Gaze(There - HeadYaw, bShines && bSweeps ? -18.f : -4.f);
		for (const FName N : N_SmallEyes) Turn(N, SmallEyeQ);

		// ---- everything that turns, swings and flickers
		const auto Round = [this](float Speed) { return FMath::DegreesToRadians(FMath::Fmod(Clock * Speed, 360.f)); };
		if (!bOut)
		{
			Turn(N_RingA, FQuat(FVector::UpVector, Round(40.f))); Turn(N_RingB, FQuat(FVector::UpVector, -Round(31.f))); Turn(N_Moons, FQuat(FVector::UpVector, Round(13.f)));
			Turn(N_LampL, Gaze(0.f, 9.f * FMath::Sin(Clock * 1.9f))); Turn(N_LampR, Gaze(0.f, 9.f * FMath::Sin(Clock * 1.9f + 0.7f)));
		}
		Turn(N_Vane, FQuat(FVector::UpVector, -FMath::DegreesToRadians(Mood.Vane) + 0.5f * FMath::Sin(Clock * 0.37f) + 0.2f * FMath::Sin(Clock * 1.3f)));
		Turn(N_S6Flames, FQuat(FVector::RightVector, FMath::DegreesToRadians(6.f * FMath::Sin(Clock * 1.1f))));
		if (const int32 I = Piece(N_S6Flames); I != INDEX_NONE) Pose[I].SetScale3D(FVector(1.f + 0.05f * FMath::Sin(Clock * 19.f) * (NoonTime < 1.6f ? 4.f : 1.f)));
		if (const int32 I = Piece(N_L6Glow); I != INDEX_NONE) { const float G = 1.f + 0.1f * FMath::Sin(Clock * 2.1f); Pose[I].SetScale3D(FVector(G, G, 1.f)); }
		// The flaps of the theater lamp open wide to burn somebody.
		const float Shuts = bShines && Now < HotUntil ? 2.f : 13.f;
		Flaps = FMath::FInterpTo(Flaps, bOut ? 28.f : Shuts, Dt, 6.f);
		Turn(N_FlapT, Gaze(0.f, -Flaps)); Turn(N_FlapB, Gaze(0.f, Flaps)); Turn(N_FlapL, Gaze(-Flaps, 0.f)); Turn(N_FlapR, Gaze(Flaps, 0.f));

		// ---- the horn kicks back and swells
		const float Honk = HonkTime < 0.24f ? 0.f : FMath::Clamp((HonkTime - 0.24f) / 0.06f, 0.f, 1.f) * (1.f - FMath::Clamp((HonkTime - 0.7f) / 0.5f, 0.f, 1.f));
		if (const int32 I = Piece(N_L5Horn); I != INDEX_NONE) { Pose[I].AddToTranslation(FVector(0, -30.f * Honk, 0)); Pose[I].SetScale3D(FVector(1.f + 0.08f * Honk)); }
		const bool bRings = HonkTime >= Honks && HonkTime < 1.f && B == 5;
		Show(N_L5FXHonk, bRings);
		if (const int32 I = Piece(N_L5FXHonk); I != INDEX_NONE && bRings) Pose[I].SetScale3D(FVector(FMath::Lerp(0.6f, 3.f, (HonkTime - Honks) / 0.7f)));

		// The sign by her door counts the days since her last blink.
		if (const int32 I = Piece(N_Counter); I != INDEX_NONE && Shown[I] && OutTime >= 0.85f) { Show(N_Counter, false); Show(N_KOCounter, true); }

		if (AArsenal* Arms = R.Arms(); Arms && Car && bShines)
		{
			const float Close = 1.f - (float)FVector::Dist2D(Car->GetActorLocation(), T.GetActorLocation()) / 6500.f, Hot = bFocus ? 1.f - (float)FVector::Dist2D(Car->GetActorLocation(), FocusAt) / 5000.f : 0.f;
			float& Hum = Arms->Loops.FindOrAdd(N_SweepLoop); Hum = FMath::Max(Hum, Close);
			float& Hiss = Arms->Loops.FindOrAdd(N_SpotLoop); Hiss = FMath::Max(Hiss, Hot);
		}
	}

private:
	FVector Lamp() const { return T.GetActorTransform().TransformPositionNoScale(FVector(0, 0, Neck + Eye + (A >= 6 ? 260.f : 0.f) + (B >= 6 ? 520.f : 0.f))); }
	float LocalYaw(const FVector& At) const { const FVector D = T.GetActorTransform().InverseTransformPositionNoScale(At); return FMath::RadiansToDegrees(FMath::Atan2(-D.X, D.Y)); }
	/** Counts as her work for a while. */
	void Mine(FSurfer& S) { S.HeldBy = T.Index; S.HeldUntil = C->Clock() + 3.0; }
	void Stretch(FName Part, float Wide, float Long) { if (const int32 I = Piece(Part); I != INDEX_NONE) Pose[I].SetScale3D(FVector(Wide, Long, Wide)); }

	/** She looked at them. */
	void Burn(FSurfer& S)
	{
		if (S.bDead) return;
		static const FName N_BurnDps("BurnDps"), N_BurnSeconds("BurnSeconds"), N_LitDamageTaken("LitDamageTaken"), N_LitSeconds("LitSeconds");
		static const FName N_GlareLit("GlareLit"), N_GlareBurn("GlareBurn"), N_SpreadRadius("SpreadRadius"), N_SpreadShare("SpreadShare");
		const double Now = C->Clock();
		const float Hot = T.Stat(N_BurnDps) * T.Rate, Seconds = T.Stat(N_BurnSeconds, 3.f), Lit = T.Stat(N_LitDamageTaken);
		HotUntil = Now + 0.5;
		// Somebody who stays in the light doesn't have to be lit again in every frame.
		if (S.BurnBy == T.Index && S.BurnUntil > Now + Seconds - 0.2) return;
		const bool bNew = Now >= S.BurnUntil;
		Ignite(S, Hot, Seconds);
		Mine(S);
		if (Lit > 0.f)
		{
			if (Now >= S.LitUntil) R.Noise(N_GlareLit, S.Pos);
			if (Now >= S.LitUntil || Lit >= S.LitTaken) { S.LitTaken = Lit; S.LitUntil = Now + T.Stat(N_LitSeconds, 4.f); }
		}
		if (bNew)
		{
			++FGlare::Lit;
			R.Noise(N_GlareBurn, S.Pos);
			R.Fx()->Burst(S.Pos + FVector(0, 0, 90), 7, 0.5f, Flame, Lantern, 1.2f, 200.f);
		}
		if (const float Far = T.Stat(N_SpreadRadius) * 100.f; Far > 0.f)
		{
			int32 Friends = 6;
			const float Share = T.Stat(N_SpreadShare);
			for (FSurfer* O : C->Gather(S.Flat(), Far))
			{
				if (Friends-- <= 0) break;
				if (Now >= O->BurnUntil) { Ignite(*O, Hot * Share, Seconds); Mine(*O); }
			}
		}
	}

	void Roast(const FVector& At, float Damage)
	{
		HotUntil = C->Clock() + 0.5;
		for (FSurfer* S : C->Gather(Flat(At), T.Stat("FocusRadius", 6.f) * 100.f)) C->Hurt(*S, Damage, Me());
		R.Fx()->Puff(At + FMath::VRand() * 160. + FVector(0, 0, 30), FMath::FRandRange(26.f, 62.f), FMath::FRand() < 0.5f ? Flame : Smoke, 0.7f, 0.7f, 0.9f, FVector(0, 0, 330));
	}

	/** Loose light: the second beam, and the bright spots on the ground. */
	void DrawLoose(bool bShines, bool bLive)
	{
		// While the big eye is busy with something else, the second eye goes round. Without one, the light comes out of the back of her head.
		const bool bLoose = bShines && bSweeps && bAimed;
		const FVector From = A >= 6 ? Spot("S6_SmallEye") : A >= 5 ? Spot("S5_Eye") : Lamp();
		const float Far = T.Range() * 0.75f, Way = FMath::DegreesToRadians(Sweep);
		const FVector2f End = Flat(T.GetActorLocation()) + FVector2f(FMath::Cos(Way), FMath::Sin(Way)) * Far;
		// Visual beam/spot height: read the static WalkGrid without mutating ACrowd::Heights (so visual throttling never affects surfer ground heights).
		const auto VisualGround = [this](const FVector2f& Pt, float FromZ) -> float
		{
			if (C->Grid.IsLoaded()) return FMath::Max(C->Grid.HeightAt(Pt), AMovingWater::SwimZ);
			return C->Ground(Pt, FromZ);
		};
		const FVector Ground(End.X, End.Y, VisualGround(End, T.GetActorLocation().Z + 600.f));

		if (FTowerArt::bCleanTowerFx && T.IsInstanced())
		{
			if (Beam && Beam->GetVisibleFlag()) Beam->SetVisibility(false);
			for (int32 SpotIdx = 0; SpotIdx < 3; ++SpotIdx) if (Discs[SpotIdx] && Discs[SpotIdx]->GetVisibleFlag()) Discs[SpotIdx]->SetVisibility(false);

			FTowerArt& Art = R.TowerVisuals();
			const auto PutPooled = [&](int32& Handle, FName Part, bool bOn, const FTransform& WorldTf)
			{
				if (!bOn)
				{
					if (Handle != FTowerArt::InvalidHandle) Art.Remove(Handle);
					return;
				}
				if (Handle == FTowerArt::InvalidHandle)
				{
					const int32 PartIdx = Piece(Part);
					if (UStaticMesh* PartMesh = PartIdx != INDEX_NONE ? T.Pieces[PartIdx].Mesh.Get() : nullptr)
						Handle = Art.Add(PartMesh, 0, WorldTf, false);
				}
				else Art.Update(Handle, WorldTf, false);
			};

			if (bLoose)
			{
				const FVector To = bFocusTwo ? FocusTwoAt : Ground;
				const float Wide = FMath::Sqrt(T.Stat("BeamWidth", 5.f) / 5.f) * 0.8f;
				PutPooled(BeamHandle, "GL_FX_Beam", true, Along(From, To, FVector(Wide, FVector::Dist(From, To) / BeamLong, Wide)));
			}
			else PutPooled(BeamHandle, "GL_FX_Beam", false, FTransform::Identity);

			const auto SpotTf = [this, &VisualGround](const FVector& At, float Radius, float Speed) -> FTransform
			{
				return FTransform(FQuat(FVector::UpVector, FMath::Fmod(Clock * Speed, 2.f * PI)), FVector(At.X, At.Y, VisualGround(Flat(At), At.Z + 150.f) + 14.f), FVector(Radius / SpotWide, Radius / SpotWide, 1.f));
			};
			const bool bCar = bShines && bAimed && !bFocus;
			const bool bSpot0 = bShines && bSweeps && !bFocusTwo;
			const bool bSpot1 = bCar || (bShines && bFocus);
			const bool bSpot2 = bShines && bFocusTwo;
			PutPooled(DiscHandles[0], "GL_FX_Spot", bSpot0, bSpot0 ? SpotTf(Ground, T.Stat("BeamWidth", 5.f) * 62.f, 1.f) : FTransform::Identity);
			PutPooled(DiscHandles[1], "GL_FX_Spot", bSpot1, bSpot1 ? SpotTf(bFocus ? FocusAt : AimAt, bFocus ? T.Stat("FocusRadius", 6.f) * 100.f : T.Stat("FollowRadius", 8.f) * 100.f, bFocus ? 3.f : 0.8f) : FTransform::Identity);
			PutPooled(DiscHandles[2], "GL_FX_Spot", bSpot2, bSpot2 ? SpotTf(FocusTwoAt, T.Stat("FocusRadius", 6.f) * 100.f, -3.f) : FTransform::Identity);
			return;
		}

		ReleasePooledFx();
		if (UStaticMeshComponent* M = Loose(Beam, "GL_FX_Beam", bLoose))
		{
			if (!M->CastShadow) M->SetCastShadow(true);
			const FVector To = bFocusTwo ? FocusTwoAt : Ground;
			const float Wide = FMath::Sqrt(T.Stat("BeamWidth", 5.f) / 5.f) * 0.8f;
			M->SetWorldTransform(Along(From, To, FVector(Wide, FVector::Dist(From, To) / BeamLong, Wide)));
		}
		const auto Put = [this, &VisualGround](UStaticMeshComponent* M, const FVector& At, float Radius, float Speed)
		{
			if (M)
			{
				if (!M->CastShadow) M->SetCastShadow(true);
				M->SetWorldTransform(FTransform(FQuat(FVector::UpVector, FMath::Fmod(Clock * Speed, 2.f * PI)), FVector(At.X, At.Y, VisualGround(Flat(At), At.Z + 150.f) + 14.f), FVector(Radius / SpotWide, Radius / SpotWide, 1.f)));
			}
		};
		const bool bCar = bShines && bAimed && !bFocus;
		Put(Loose(Discs[0], "GL_FX_Spot", bShines && bSweeps && !bFocusTwo), Ground, T.Stat("BeamWidth", 5.f) * 62.f, 1.f);
		Put(Loose(Discs[1], "GL_FX_Spot", bCar || (bShines && bFocus)), bFocus ? FocusAt : AimAt, bFocus ? T.Stat("FocusRadius", 6.f) * 100.f : T.Stat("FollowRadius", 8.f) * 100.f, bFocus ? 3.f : 0.8f);
		Put(Loose(Discs[2], "GL_FX_Spot", bShines && bFocusTwo), FocusTwoAt, T.Stat("FocusRadius", 6.f) * 100.f, -3.f);
	}

	/** A loose copy, made the first time it is needed. None while it is hidden. */
	UStaticMeshComponent* Loose(UStaticMeshComponent*& M, FName Part, bool bOn)
	{
		if (!M && bOn) M = Copy(Part);
		if (M) M->SetVisibility(bOn);
		return bOn ? M : nullptr;
	}

	/** Flames on the seat of everybody's shorts, as many as the menu allows. */
	void DrawShorts(bool bLive)
	{
		if (FTowerArt::bCleanTowerFx)
		{
			if (Shorts.Mesh && Shorts.HasShownInstances()) { Shorts.Begin(); Shorts.End(); }
			return;
		}
		const double Now = C->Clock();
		const int32 Most = FMath::Clamp(FMath::RoundToInt(FGlare::Shorts), 0, 60);
		Shorts.Begin();
		if (bLive) for (const FSurfer& S : C->Surfers)
		{
			if (Shorts.Num() >= Most) break;
			if (S.bDead || S.BurnBy != T.Index || Now >= S.BurnUntil) continue;
			if (!Shorts.Mesh)
			{
				// All of them are one draw call, like the surfers.
				const int32 I = Piece("GL_FX_Burn");
				UStaticMesh* BurnMesh = I != INDEX_NONE ? T.Pieces[I].Mesh.Get() : nullptr;
				if (!BurnMesh) break;
				Shorts.Mesh = FInstancePool::Make(&T, BurnMesh, 0, false);
				T.Keep(Shorts.Mesh);
			}
			const float A1 = FMath::DegreesToRadians(S.Yaw), Flick = 1.f + 0.18f * FMath::Sin(Clock * 17.f + S.Look * 40.f);
			// At the back of them, at about the height of the shorts. The art faces +Y.
			const FTransform At(FQuat(FVector::UpVector, A1 - HALF_PI), S.Pos + FVector(-FMath::Cos(A1) * 26.f, -FMath::Sin(A1) * 26.f, 72.f) * S.Size, FVector(0.8f, 0.8f, 0.8f * Flick) * S.Size);
			FTransform Was = At;
			Was.AddToTranslation(S.Was - S.Pos);
			Shorts.Add(At, Was);
		}
		Shorts.End();
	}

	FMood Mood = Rest;
	FInstancePool Shorts;
	UStaticMeshComponent* Beam = nullptr, *Discs[3] = {};
	int32 BeamHandle = FTowerArt::InvalidHandle, DiscHandles[3] = { FTowerArt::InvalidHandle, FTowerArt::InvalidHandle, FTowerArt::InvalidHandle };
	FVector AimAt = FVector::ZeroVector, FocusAt = FVector::ZeroVector, FocusTwoAt = FVector::ZeroVector;
	/** World degrees of the beam that goes round. */
	float Sweep = 0.f, Tick = 0.f, Clock = 0.f, HeadYaw = 0.f, HeadPitch = 0.f, EyeYaw = 0.f, EyePitch = 0.f, Flaps = 10.f;
	float SpotTime = -1.f, HonkTime = -1.f, OutTime = 0.f, NoonTime = 9.f;
	double Thought = -100, SeenUntil = -100, HotUntil = -100;
	bool bBeam = false, bSweeps = false, bAimed = false, bFocus = false, bFocusTwo = false, bWasFocus = false, bWasTwo = false, bHonked = false;
};

TSharedPtr<FTowerAct> MakeGlare(ATowerActor& Tower) { return MakeShared<FGlareAct>(Tower); }

void FGlare::FlushSharedShorts(ARoundGame& Round)
{
	FGlareStage& Stage = GlareStageOf(Round);
	UInstancedStaticMeshComponent* BurnMeshComp = Stage.BurnMeshComp.Get();
	if (Stage.BurnPool.Mesh && (!BurnMeshComp || BurnMeshComp->GetOwner() != &Round))
	{
		Stage.BurnPool = FInstancePool();
		Stage.BurnMeshComp.Reset();
	}
	if (!FTowerArt::bCleanTowerFx)
	{
		if (Stage.BurnPool.Mesh && Stage.BurnPool.HasShownInstances()) { Stage.BurnPool.Begin(); Stage.BurnPool.End(); }
		return;
	}
	UStaticMesh* BurnMeshPtr = Stage.BurnMesh.Get();
	if (!BurnMeshPtr || !Round.Crowd())
	{
		if (Stage.BurnPool.Mesh && Stage.BurnPool.HasShownInstances()) { Stage.BurnPool.Begin(); Stage.BurnPool.End(); }
		return;
	}
	const TArray<TObjectPtr<ATowerActor>>& AllTowers = Round.AllTowers();
	const int32 NumTowers = AllTowers.Num();
	if (NumTowers <= 0)
	{
		if (Stage.BurnPool.Mesh && Stage.BurnPool.HasShownInstances()) { Stage.BurnPool.Begin(); Stage.BurnPool.End(); }
		return;
	}
	int32 LiveLighthouses = 0;
	Stage.PerTowerCounts.SetNumUninitialized(NumTowers, EAllowShrinking::No);
	for (int32 TowIdx = 0; TowIdx < NumTowers; ++TowIdx)
	{
		const ATowerActor* Tow = AllTowers[TowIdx];
		const bool bIsLiveGlare = Tow && Tow->Info && Tow->Info->Name == "Lighthouse" && !Tow->IsKnockedOut() && !Tow->IsHidden();
		Stage.PerTowerCounts[TowIdx] = bIsLiveGlare ? 0 : -1;
		if (bIsLiveGlare) ++LiveLighthouses;
	}
	if (LiveLighthouses == 0)
	{
		if (Stage.BurnPool.Mesh && Stage.BurnPool.HasShownInstances()) { Stage.BurnPool.Begin(); Stage.BurnPool.End(); }
		return;
	}
	const int32 MostPerTower = FMath::Clamp(FMath::RoundToInt(FGlare::Shorts), 0, 60);
	const ACrowd* CrowdPtr = Round.Crowd();
	const double Now = CrowdPtr->Clock();
	const float AnimClock = float(Now);
	const FViewCull& BurnView = FViewCull::Current(Round.GetWorld());

	if (Stage.BurnPool.Mesh) Stage.BurnPool.Begin();
	for (const FSurfer& S : CrowdPtr->Surfers)
	{
		if (S.bDead || Now >= S.BurnUntil || S.BurnBy < 0 || S.BurnBy >= NumTowers) continue;
		int32& CountRef = Stage.PerTowerCounts[S.BurnBy];
		if (CountRef < 0 || CountRef >= MostPerTower) continue;
		if (!BurnView.InFrustum(S.Pos, 150.f)) continue;
		if (!Stage.BurnPool.Mesh)
		{
			if (!Round.GetRootComponent()) break;
			Stage.BurnPool.Mesh = FInstancePool::Make(&Round, BurnMeshPtr, 0, false, false, 32);
			Stage.BurnMeshComp = Stage.BurnPool.Mesh;
			Stage.BurnPool.Begin();
		}
		++CountRef;
		const float YawRad = FMath::DegreesToRadians(S.Yaw);
		const float Flick = 1.f + 0.18f * FMath::Sin(AnimClock * 17.f + S.Look * 40.f);
		const FTransform At(FQuat(FVector::UpVector, YawRad - HALF_PI),
			S.Pos + FVector(-FMath::Cos(YawRad) * 26.f, -FMath::Sin(YawRad) * 26.f, 72.f) * S.Size,
			FVector(0.8f, 0.8f, 0.8f * Flick) * S.Size);
		Stage.BurnPool.Add(At);
	}
	if (Stage.BurnPool.Mesh) Stage.BurnPool.End();
}
