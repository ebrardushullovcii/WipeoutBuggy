#include "TripArms.h"

/**
 * Angry goose. She directs the traffic around the car, and nobody does what she says. She pecks one after the other and never gives up, and every peck makes her angrier: faster, bigger and harder.
 * When she has had enough, she honks so loudly that everybody around her is blown away. Then she feels better, and it starts again.
 *
 * Her last trick, Traffic Control: after the honk she doesn't calm down at all. She charges right through the crowd, and whoever is in the way gets run over.
 */
class FAngryGooseAct : public FTripArmAct
{
	struct FGoose
	{
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector;
		float Yaw = 0, Anger = 0, Peck = 10.f, Wait = 0, Honk = 10.f, Rage = 0, Hop = 0;
		int32 Target = 0;
		bool bOut = false;
		FPropMemo Memo;
	};
	TArray<FGoose> Geese;
	static constexpr int32 Most = 5;

public:
	static inline FTrickNumber Calm = FTrickNumber(TEXT("Calm"), 15.f); // m/s, on top of what the car does
	static inline FTrickNumber Angry = FTrickNumber(TEXT("Angry"), 34.f);
	static inline FTrickNumber AngerPeck = FTrickNumber(TEXT("AngerPeck"), 0.07f); // how much every peck adds. At 1 she honks
	static inline FTrickNumber AngerHit = FTrickNumber(TEXT("AngerHit"), 1.2f); // so much harder at full anger
	static inline FTrickNumber HonkHit = FTrickNumber(TEXT("HonkHit"), 3.5f); // in pecks
	static inline FTrickNumber HonkWide = FTrickNumber(TEXT("HonkWide"), 7.5f); // m
	static inline FTrickNumber RageFor = FTrickNumber(TEXT("RageFor"), 3.5f);
	static inline FTrickNumber RageSpeed = FTrickNumber(TEXT("RageSpeed"), 46.f);
	static inline FTrickNumber RageHit = FTrickNumber(TEXT("RageHit"), 1.6f);

	virtual TArray<FName> Pieces() const override { return { "GooseMarshal" }; }
	virtual void Forget() override { Geese.Reset(); }
	// She never comes back to the car. Her rests are her own, so this only counts.
	virtual bool Fire(const FShot& W) override { return !Geese.IsEmpty() && Around(CarFlat(), W.Reach) > 0; }

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0 || !Car()) { Geese.Reset(); return; }
		FShot W = Shot();
		if (IsOn() && !W.bEvolved) W = FTricks::Stronger(W);
		Geese.SetNum(FMath::Clamp(W.Count, 1, Most));
		const float Heavy = 1.f + 0.3f * FMath::Max(W.Count - Most, 0);
		for (int32 i = 0; i < Geese.Num(); ++i) if (!Run(i, W, Heavy, Dt)) return;
	}

	virtual void Draw() override
	{
		if (Level() == 0) return;
		const float Big = 1.15f * Grown(Shot(), 0.75f), Idle = ClipSeconds("GooseMarshal", "Marshal_Idle"), Clears = ClipSeconds("GooseMarshal", "Marshal_Clear");
		for (FGoose& G : Geese)
		{
			if (!G.bOut) continue;
			const bool bRage = G.Rage > 0.f;
			const float A = bRage ? 1.f : G.Anger, Size = Big * (1.f + 0.45f * A) * (G.Honk < 0.4f ? 1.f + 0.35f * FMath::Sin(G.Honk / 0.4f * PI) : 1.f);
			const float Lunge = G.Peck < 0.22f ? FMath::Sin(G.Peck / 0.22f * PI) : 0.f;
			const FVector At = G.At + Skyward(FMath::Abs(FMath::Sin(G.Hop)) * 38.f) + Toward(G.Yaw) * 60. * Lunge;
			const bool bClear = bRage || G.Peck < Clears || G.Honk < Clears;
			Put("GooseMarshal", FTransform(FPropArt::Facing(G.Yaw) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-10.f * A - 38.f * Lunge)) * FQuat(FVector::RightVector, 0.13f * FMath::Sin(G.Hop)), At, FVector(Size)), bClear ? FName("Marshal_Clear") : FName("Marshal_Idle"), bClear ? FMath::Fmod(FMath::Min(G.Peck, G.Honk), FMath::Max(Clears, 0.1f)) : FMath::Fmod(Clock(), FMath::Max(Idle, 0.1f)), &G.Memo);
			// She is easy to find: the ring under her gets redder the angrier she is.
			Fx().Disc(Grounded(G.At, 12.f), 130.f * Size, FMath::Lerp(Sun, FLinearColor(1.f, 0.05f, 0.02f), A), 0.2f + 0.35f * A);
			if (bRage) FWeaponStage::Tail(Fx(), G.At + Skyward(110), Toward(G.Yaw), 620.f, 110.f, Fiery, Sun);
		}
	}

private:
	/** At level 5 they never calm down all the way, so the next honk is always close. */
	float Mood() const { return Level() >= 5 ? .5f : 0.f; }
	bool Run(int32 i, const FShot& W, float Heavy, float Dt)
	{
		FGoose& G = Geese[i];
		const FVector Home = Grounded(CarAt() + Toward(YawAlong(Ahead()) + 120.f + 120.f * i) * 520.);
		if (!G.bOut || FVector::DistSquared2D(G.At, CarAt()) > FMath::Square(W.Reach + 5000.f)) { G = FGoose(); G.bOut = true; G.At = Home; G.Yaw = YawAlong(Ahead()); }
		G.Peck += Dt; G.Wait -= Dt; G.Honk += Dt; G.Anger = FMath::Max(G.Anger, Mood());
		const float A = G.Rage > 0.f ? 1.f : G.Anger;
		const FVector Was = G.At;

		FSurfer* S = Who(G.Target);
		if (!S || S->bDead || FVector::DistSquared2D(S->Pos, CarAt()) > FMath::Square(W.Reach * 1.25f) || G.Peck < 0.05f)
		{
			// The closest to her, and rather one near the car: she guards it.
			S = Choose(Near(CarFlat(), W.Reach, W), 14, [&](const FSurfer& O) { return -float(FVector::Dist2D(O.Pos, G.At)) - 0.4f * float(FVector::Dist2D(O.Pos, CarAt())) - (Geese.ContainsByPredicate([&](const FGoose& X) { return &X != &G && X.Target == O.Id; }) ? 3000.f : 0.f); });
			G.Target = S ? S->Id : 0;
		}
		const FVector Goal = S ? S->Pos : Home;
		// As fast as she likes, but never left behind by the car.
		const float Pace = (G.Rage > 0.f ? Tuned(RageSpeed) : FMath::Lerp(Tuned(Calm), Tuned(Angry), A)) * 100.f + FMath::Min(float(Car()->GetState().Velocity.Size2D()), 3500.f) * (FVector::DistSquared2D(G.At, CarAt()) > FMath::Square(1200.) ? 0.9f : 0.45f);
		const FVector D(Goal.X - G.At.X, Goal.Y - G.At.Y, 0);
		const float Far = float(D.Size()), Stop = S ? 90.f : 30.f;
		if (Far > Stop)
		{
			G.At = Grounded(G.At + D / Far * FMath::Min(Pace * Dt, Far - Stop));
			G.Yaw += FMath::FindDeltaAngleDegrees(G.Yaw, YawAlong(D)) * FMath::Min(Dt * 14.f, 1.f);
			G.Hop += Dt * FMath::Lerp(13.f, 24.f, A);
		}
		else if (!S) G.Yaw += FMath::FindDeltaAngleDegrees(G.Yaw, YawAlong(Ahead())) * FMath::Min(Dt * 4.f, 1.f);

		if (G.Rage > 0.f)
		{
			G.Rage -= Dt;
			Hum("trip_goose_charge_loop", G.At, 1.f);
			if (G.Rage <= 0.f) { G.Anger = Mood(); G.Rage = 0.f; }
			TArray<int32, TInlineAllocator<64>> Ids = Along2D(Was, G.At, W.Radius * 1.5f, W);
			Ids.RemoveAll([this](int32 Id) { return !Due(Id, 0.4f); });
			const FVector From = G.At;
			return SmackThese(Ids, W.Damage * Tuned(RageHit) * (1.f + Tuned(AngerHit)) * Heavy, W, [&](const FSurfer& O) { return Away(O, From, 620.f, 560.f, ESurferClip::Swatted); });
		}
		if (!S || Far > W.Radius + 130.f || G.Wait > 0.f) { if (!S) G.Anger = FMath::Max(G.Anger - Dt * 0.25f, Mood()); return true; }
		G.Wait = W.L->Interval / FMath::Max(RateNow() * (1.f + A), 0.1f);
		G.Peck = 0.f;
		G.Anger = FMath::Min(G.Anger + Tuned(AngerPeck), 1.f);
		const float Hurts = W.Damage * (1.f + Tuned(AngerHit) * A) * Heavy;
		const FVector At = S->Pos, From = G.At;
		if (A < 0.5f) Say("trip_goose_peck", At, 1.f, 1.f + 0.5f * A); else Say("trip_goose_cross", At, 0.7f + 0.3f * A, 0.85f + 0.35f * A);
		if (G.Anger < 1.f) return Smack(At, W.Radius, Hurts, W, [&](const FSurfer& O) { return Away(O, From, 330.f + 350.f * A, 420.f, ESurferClip::Swatted); });
		// Enough.
		G.Anger = Mood(); G.Honk = 0.f; G.Wait = 0.8f;
		if (IsOn()) G.Rage = Tuned(RageFor);
		const float Wide = Tuned(HonkWide) * 100.f * W.Radius / FMath::Max(W.L->Radius * 100.f, 1.f);
		Say("trip_goose_honk", From, 1.f); Shake(From, 0.3f);
		Fx().Ring(From + Skyward(20), Wide, FLinearColor(1.f, 0.2f, 0.05f), 0.4f); Fx().Ring(From + Skyward(20), Wide * 0.65f, Sun, 0.3f);
		return Smack(From, Wide, Hurts * Tuned(HonkHit), W, [&](const FSurfer& O) { return Away(O, From, 1050.f, 700.f, ESurferClip::Loud); });
	}
};

static TTripArm<FAngryGooseAct> AngryGoose(TEXT("AngryGoose"), TEXT("Geese"));

static FTripArmLines AngryGooseLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Angry goose: how fast she runs at first"), TEXT("m/s"), TEXT("AngryGoose"), FAngryGooseAct::Calm, 1, 2, 60, 0);
	FTricks::Line(P, TEXT("Angry goose: how fast when she is furious"), TEXT("m/s"), TEXT("AngryGoose"), FAngryGooseAct::Angry, 1, 2, 90, 0);
	FTricks::Line(P, TEXT("Angry goose: how much angrier with every peck"), TEXT(""), TEXT("AngryGoose"), FAngryGooseAct::AngerPeck, 0.01, 0, 1, 2);
	FTricks::Line(P, TEXT("Angry goose: so much harder when she is furious"), TEXT(""), TEXT("AngryGoose"), FAngryGooseAct::AngerHit, 0.1, 0, 10, 1);
	FTricks::Line(P, TEXT("Angry goose: damage of the honk, in pecks"), TEXT(""), TEXT("AngryGoose"), FAngryGooseAct::HonkHit, 0.5, 0, 30, 1);
	FTricks::Line(P, TEXT("Angry goose: how far the honk goes"), TEXT("m"), TEXT("AngryGoose"), FAngryGooseAct::HonkWide, 0.5, 1, 25, 1);
	FTricks::Line(P, TEXT("Angry goose, Traffic Control: she charges for"), TEXT("s"), TEXT("AngryGoose"), FAngryGooseAct::RageFor, 0.5, 0, 15, 1);
	FTricks::Line(P, TEXT("Angry goose, Traffic Control: how fast"), TEXT("m/s"), TEXT("AngryGoose"), FAngryGooseAct::RageSpeed, 2, 5, 100, 0);
	FTricks::Line(P, TEXT("Angry goose, Traffic Control: damage, in angry pecks"), TEXT(""), TEXT("AngryGoose"), FAngryGooseAct::RageHit, 0.1, 0, 10, 1);
});
