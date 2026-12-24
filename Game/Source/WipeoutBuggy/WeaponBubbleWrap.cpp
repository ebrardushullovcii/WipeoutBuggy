#include "FxField.h"
#include "RoundGame.h"
#include "WeaponCarPart.h"

/**
 * Bubble Wrap, the mini evolution of the bubble blower. The biggest bubble of them all goes around the car. Fragile. Driver inside.
 * Whoever wants to hit the car bounces off it, and every time a few of its little bubbles pop. In the end the whole thing bursts, and everybody close by floats off in a bubble of their own.
 * The tuba goes on blowing its small bubbles as before, in ArsenalWeapons.cpp.
 */
class FBubbleWrapAct : public FCarPartAct
{
	enum class EWrap : uint8 { Gone, Grows, Holds, Bursts };
	/** Somebody flat against the skin, and then on his bottom. */
	struct FBump { FShot W; int32 Id = 0; FVector Out, From; float T = 0; };
	struct FFloat { FShot W; int32 Id = 0; FVector From, At; float T = 0, Yaw = 0; FPropMemo Memo; };
	TArray<FBump> Bumps;
	TArray<FFloat> Floats;
	EWrap Do = EWrap::Gone;
	/** Seconds in the current step, and since the last dent. */
	float T = 0, Dent = 100;
	int32 Hits = 0;
	FName Side = "Wrap_Hit_Front";
	bool bBang = false;
	FPropMemo Film, Little[3], Print, Drops;

	/** The bubble around the buggy, in cm: half its width and half its length. */
	static constexpr float HalfWide = 260.f, HalfLong = 330.f;
	/** From the art, at 24 a second: the skin throws him back from frame 8 on, and he ends up 2.45 m further out. The burst goes off on frame 5. */
	static constexpr float Throws = 7 / 24.f, Lies = 17 / 24.f, BangAt = 4 / 24.f, Back = 245.f;
	static constexpr int32 MostFloats = 12, MostBumps = 8;
	static constexpr ESurferClip Flat = WeaponClips::FlatOnWrap<ESurferClip>();
	static inline const FLinearColor Soap = FLinearColor(0.75f, 0.92f, 1.f);

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber Toughness = FTrickNumber(TEXT("Toughness"), 9.f); // so many bounce off, then it bursts
	static inline FTrickNumber Again = FTrickNumber(TEXT("Again"), 8.f); // s until the next one grows
	static inline FTrickNumber BurstReach = FTrickNumber(TEXT("BurstReach"), 9.f); // m
	static inline FTrickNumber BurstDamage = FTrickNumber(TEXT("BurstDamage"), 1.f); // when they come down again, as a share of Damage
	static inline FTrickNumber BounceDamage = FTrickNumber(TEXT("BounceDamage"), 0.3f); // and whoever bounces off
	static inline FTrickNumber FloatSeconds = FTrickNumber(TEXT("FloatSeconds"), 3.f);
	static inline FTrickNumber RamSpeed = FTrickNumber(TEXT("RamSpeed"), 9.f); // m/s. A faster car still rams whoever is in front of it, or the bubble would be gone after the first crowd
	static inline FTrickNumber Clearness = FTrickNumber(TEXT("Clearness"), 0.f); // 0: as painted, 1: the skin can't be seen
	/** From the F1 menu. */
	static inline bool bBurstNow = false, bGrowNow = false;

	virtual TArray<FName> Pieces() const override { return { "Wrap_Film", "Wrap_Bumps_1", "Wrap_Bumps_2", "Wrap_Bumps_3", "Wrap_Print", "Wrap_Burst", "Bubble" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Bumps.Reset(); Floats.Reset(); Do = EWrap::Gone; T = 0.f; Hits = 0; bBurstNow = bGrowNow = false; }
	/** The bubble comes and goes by itself. */
	virtual bool Fire(const FShot&) override { return false; }

	virtual void Move(float Dt) override
	{
		if (WatchPart()) T = 1000.f; // the first one comes at once
		T += Dt; Dent += Dt;
		MoveBumps(Dt);
		MoveFloats(Dt);
		if (!IsOn() || !Car())
		{
			if (Do != EWrap::Gone) { Do = EWrap::Gone; Say("bubble_pop", CarAt()); }
			bBurstNow = bGrowNow = false;
			return;
		}
		switch (Do)
		{
		case EWrap::Gone:
			if (T >= Tuned(Again) || bGrowNow) { Begin(EWrap::Grows); Hits = 0; Say("wrap_grows", CarAt()); }
			break;
		case EWrap::Grows:
			if (T >= ClipSeconds("Wrap_Film", "Wrap_Grow")) Begin(EWrap::Holds);
			break;
		case EWrap::Holds:
			Repel();
			if (Do == EWrap::Holds && (bBurstNow || Hits >= FMath::Max(FMath::RoundToInt(Tuned(Toughness)), 1))) { Begin(EWrap::Bursts); bBang = false; Say("wrap_bursts", CarAt()); }
			break;
		case EWrap::Bursts:
			if (T >= ClipSeconds("Wrap_Burst", "Wrap_Burst")) { Begin(EWrap::Gone); break; }
			if (!bBang && T >= BangAt) { bBang = true; Bang(); }
			break;
		}
		bBurstNow = bGrowNow = false;
	}

	virtual void Draw() override
	{
		for (FFloat& F : Floats)
		{
			const float Grow = 0.35f + 0.65f * Eased(F.T / 0.3f);
			Put("Bubble", FTransform(FPropArt::Facing(F.Yaw), F.At, FVector(1.05f * Grow * F.W.Look)), "Bubble_Float", Clock() + F.Yaw, &F.Memo);
		}
		if (Do == EWrap::Gone || !Car()) return;
		const FTransform At = FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Fit())) * BodyNow();
		FName Clip = "Wrap_Float"; float Time = Clock();
		if (Do == EWrap::Grows) { Clip = "Wrap_Grow"; Time = T; }
		else if (Do == EWrap::Bursts) { Clip = "Wrap_Burst"; Time = T; }
		else if (Dent < ClipSeconds("Wrap_Film", Side)) { Clip = Side; Time = Dent; }
		const float Seen = 1.f - FMath::Clamp(Tuned(Clearness), 0.f, 1.f);
		if (Seen > 0.02f) Put("Wrap_Film", At, Clip, Time, &Film, Seen);
		// The little bubbles show how much it can still take: a third of them goes after every third of the hits.
		static const FName Groups[3] = { "Wrap_Bumps_1", "Wrap_Bumps_2", "Wrap_Bumps_3" };
		const int32 Popped = Do == EWrap::Bursts ? 2 : FMath::Clamp(FMath::FloorToInt(3.f * Hits / FMath::Max(Tuned(Toughness), 1.f)), 0, 2);
		for (int32 i = Popped; i < 3; ++i) Put(Groups[i], At, Clip, Time, &Little[i]);
		Put("Wrap_Print", At, Clip, Time, &Print);
		if (Do == EWrap::Bursts) Put("Wrap_Burst", At, Clip, Time, &Drops);
	}

private:
	void Begin(EWrap Next) { Do = Next; T = 0.f; }
	/** The bubble was made for the buggy. The bigger ones would stick out of it. The numbers are from its README. */
	float Fit() const
	{
		static const TMap<FName, float> Sizes = { { "Motorcycle", 0.8f }, { "MonsterTruck", 1.25f }, { "TowTruck", 1.45f }, { "IceCreamTruck", 1.3f }, { "BumperCar", .95f }, { "SwanBoat", 1.1f }, { "Dragster", 1.2f }, { "StretchLimo", 1.3f },
			{ "SnowCat", 1.15f }, { "PopcornHarvester", 1.25f }, { "RunawayPiano", .95f }, { "LostLuggage", 1.05f }, { "FlyingSaucer", 1.05f } };
		const float* Found = Sizes.Find(Car()->Model().Name);
		return (Found ? *Found : 1.f) * FMath::Max(Car()->GetSize(), 1.f);
	}
	/** How far a point is outside the skin, in cm. Less than 0 is inside. Out: the way there, flat, from the car. */
	float Outside(const FVector& P, FVector& Out) const
	{
		const FVector D = (P - CarAt()) * FVector(1, 1, 0), Nose = Ahead();
		const float Far = float(D.Size());
		Out = Far > 1.f ? D / Far : Nose;
		const double Along2 = Out | Nose, Across = Out.X * Nose.Y - Out.Y * Nose.X;
		// Where the ellipse is on that side.
		return Far - Fit() / float(FMath::Sqrt(FMath::Square(Along2 / HalfLong) + FMath::Square(Across / HalfWide)));
	}

	/** Everybody who comes close enough to hit the car hits the bubble instead. */
	void Repel()
	{
		if (Airborne()) return;
		const FShot W = FTricks::Stronger(Shot());
		const FVector Speed = Car()->GetState().Velocity;
		const bool bFast = Speed.Size2D() > Tuned(RamSpeed) * 100.f;
		for (FSurfer* S : Near(CarAt(), HalfLong * Fit() + 250.f, W))
		{
			if (S->bDead || TooHeavy(*S) || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || Crowd().Clock() < S->FlatUntil || Crowd().InAir(*S)) continue;
			FVector Out;
			const float Gap = Outside(S->Pos, Out);
			if (Gap > 80.f && !(S->bSwinging && S->bSwingAtCar)) continue;
			if (bFast && (Out | Speed.GetSafeNormal2D()) > 0.3) continue;
			++Hits;
			if (Dent > 0.2f)
			{
				const double Front = Out | Ahead(), Right = Out | FVector(-Ahead().Y, Ahead().X, 0);
				Side = FMath::Abs(Front) > FMath::Abs(Right) ? (Front > 0. ? FName("Wrap_Hit_Front") : FName("Wrap_Hit_Back")) : Right > 0. ? FName("Wrap_Hit_Right") : FName("Wrap_Hit_Left");
				Dent = 0.f;
			}
			Say("wrap_hit", S->Pos);
			const FVector Skin = S->Pos + Out * (20.f - Gap);
			Fx().Burst(Skin + Skyward(120), 3, 0.5f, Soap, Froth, 0.5f, 300.f);
			if (Bumps.Num() < MostBumps && Grab(*S, ClipLong(), Flat != ESurferClip::Num && S->Kind == 0 ? Flat : ESurferClip::Swatted))
			{
				FBump B;
				B.W = W; B.Id = S->Id; B.Out = Out; B.From = Skin;
				S->Pos = Skin; S->Yaw = YawAlong(-Out);
				Bumps.Add(MoveTemp(B));
			}
			else Crowd().KnockDown(*S, Out * 700. + Skyward(420)); // he has just been held by something, so he only falls over
			if (Hits >= FMath::RoundToInt(Tuned(Toughness))) return;
		}
	}
	/** The flight, and then he sits there dizzy. */
	static constexpr float ClipLong() { return 36 / 24.f + 0.4f; }

	void MoveBumps(float Dt)
	{
		for (int32 k = 0; k < Bumps.Num(); ++k)
		{
			FBump& B = Bumps[k];
			B.T += Dt;
			FSurfer* S = Who(B.Id);
			if (!S || S->Mood != ESurferMood::Held) { Bumps.RemoveAt(k--); continue; }
			const bool bClip = S->HoldClip == Flat;
			// As long as he sticks to the skin, he goes where the car goes.
			if (B.T < Throws && Car()) B.From += Car()->GetState().Velocity * FVector(1, 1, 0) * Dt;
			// The clip moves him by itself. Without it he has to be moved.
			const float U = Eased((B.T - Throws) / (Lies - Throws));
			FVector P = B.From + B.Out * (bClip ? 0.f : Back * U);
			P.Z = Floor(FVector2f(P.X, P.Y), B.From.Z) + (bClip ? 0.f : 90.f * 4.f * U * (1.f - U));
			S->Pos = P; S->Yaw = YawAlong(-B.Out); S->Vel = FVector::ZeroVector;
			if (B.T < ClipLong() - 0.05f) continue;
			const FShot W = B.W;
			S->Pos = B.From + B.Out * Back; S->Pos.Z = Floor(S->Flat(), B.From.Z);
			Bumps.RemoveAt(k--);
			Release(*S, FVector::ZeroVector);
			Wound(*S, W.Damage * Tuned(BounceDamage), W);
		}
	}

	/** BANG. Everybody close by gets a bubble. */
	void Bang()
	{
		const FShot W = FTricks::Stronger(Shot());
		const FVector Here = CarAt();
		const float Far = Tuned(BurstReach) * 100.f * Fit();
		Fx().Ring(Here, Far, Soap, 0.4f);
		Fx().Foam(Here + Skyward(120), 1.6f);
		Shake(Here, 0.5f);
		for (FSurfer* S : Near(Here, Far, W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held) continue;
			if (Floats.Num() < MostFloats && Grab(*S, Tuned(FloatSeconds) + 0.3f, ESurferClip::Bubble))
			{
				FFloat F;
				F.W = W; F.Id = S->Id; F.From = F.At = S->Pos; F.Yaw = Dice().FRandRange(0.f, 360.f);
				Floats.Add(MoveTemp(F));
				continue;
			}
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - Here).GetSafeNormal2D() * 600. + Skyward(500);
			Strike(*S, W.Damage * Tuned(BurstDamage), W, Blow);
		}
	}

	/** Up they go and away from the car, upside down as always. */
	void MoveFloats(float Dt)
	{
		for (int32 k = 0; k < Floats.Num(); ++k)
		{
			FFloat& F = Floats[k];
			F.T += Dt;
			const float Lasts = FMath::Clamp(Tuned(FloatSeconds), 0.5f, LongestHold - 0.3f), A = Eased(F.T / Lasts);
			F.At = F.From + Skyward(80.f + 380.f * A) + FVector(FMath::Sin(F.T * 2.3f + F.Yaw), FMath::Cos(F.T * 1.9f + F.Yaw), 0) * (60.f * A);
			FSurfer* S = Who(F.Id);
			if (S && S->Mood != ESurferMood::Held) S = nullptr;
			if (S) { S->Pos = F.At + Skyward(130.f - 85.f); S->Yaw += 40.f * Dt; S->Vel = FVector::ZeroVector; }
			if (S && F.T < Lasts) continue;
			const FShot W = F.W; const FVector P = F.At;
			Show("Bubble", "Bubble_Pop", FTransform(FPropArt::Facing(F.Yaw), P, FVector(1.05f * W.Look)), 0.55f, 0.1f, 1.4f);
			Floats.RemoveAt(k--);
			Say("bubble_pop", P);
			Fx().Burst(P + Skyward(130), 6, 0.8f, Soap, Froth, 0.6f, 350.f);
			if (!S) continue;
			FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = FVector(Dice().FRandRange(-90.f, 90.f), Dice().FRandRange(-90.f, 90.f), 60.f);
			Release(*S, Blow.Kick);
			Wound(*S, W.Damage * Tuned(BurstDamage), W, Blow);
		}
	}
};

static TWeaponAct<TLateAct<FBubbleWrapAct>> BubbleWrap(TEXT("BubbleBlower+"), TEXT("Bubbles"));

static FTunePageMaker BubbleWrapLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: how many it stops"), TEXT(""), TEXT("BubbleBlower"), FBubbleWrapAct::Toughness, 1, 1, 60, 0);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: time until the next one"), TEXT("s"), TEXT("BubbleBlower"), FBubbleWrapAct::Again, 1, 0, 40, 0);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: reach of the burst"), TEXT("m"), TEXT("BubbleBlower"), FBubbleWrapAct::BurstReach, 1, 3, 30, 0);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: how long they float"), TEXT("s"), TEXT("BubbleBlower"), FBubbleWrapAct::FloatSeconds, 0.5, 0.5, 5.5, 1);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: damage of the burst"), TEXT("of a small bubble"), TEXT("BubbleBlower"), FBubbleWrapAct::BurstDamage, 0.1, 0, 5, 1);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: damage when they bounce off"), TEXT("of a small bubble"), TEXT("BubbleBlower"), FBubbleWrapAct::BounceDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: from this speed on, the car still rams"), TEXT("m/s"), TEXT("BubbleBlower"), FBubbleWrapAct::RamSpeed, 1, 0, 40, 0);
	FTricks::Line(P, TEXT("Bubbles, Bubble Wrap: how clear the skin is"), TEXT("0 to 1"), TEXT("BubbleBlower"), FBubbleWrapAct::Clearness, 0.1, 0, 1, 1);
	P.Action(TEXT("Bubbles, Bubble Wrap: a new one now"), [] { FBubbleWrapAct::bGrowNow = true; });
	P.Action(TEXT("Bubbles, Bubble Wrap: burst now"), [] { FBubbleWrapAct::bBurstNow = true; });
}, FTricks::Shown);
