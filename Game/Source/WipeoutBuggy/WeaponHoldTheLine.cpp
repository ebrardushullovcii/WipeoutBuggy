#include "TripArms.h"

/**
 * Hold the line. A telephone box drops off the car, and its cord stays in the car's hand. Whoever is between the two gets mowed down by the cord, so drive around a crowd and it's tied up.
 * When the cord is at its end, or the call has taken long enough, it snaps: the box rings so loudly that everybody around it falls over.
 *
 * Its last trick, Collect Call: the cord doesn't snap. It pulls the whole box back to the car, straight through everybody.
 */
class FHoldTheLineAct : public FTripArmAct
{
	enum class EStep : uint8 { Falls, Holds, Back, Gone };
	struct FBox
	{
		FShot W;
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector;
		EStep Step = EStep::Falls;
		float T = 0, Yaw = 0, Ring = 0;
		FVector WasCar = FVector::ZeroVector;
		FPropMemo Memo;
	};
	TArray<FBox> Boxes;
	FPropMemo Carried;
	static constexpr int32 Most = 5;
	static constexpr float FallFor = 0.35f, GoneFor = 0.35f;

public:
	static inline FTrickNumber CordWide = FTrickNumber(TEXT("CordWide"), 1.9f); // m to each side
	static inline FTrickNumber CordEvery = FTrickNumber(TEXT("CordEvery"), 0.4f); // s until it hurts the same one again
	static inline FTrickNumber RingHit = FTrickNumber(TEXT("RingHit"), 2.2f); // damage of the ringing, in hits of the cord
	static inline FTrickNumber BackSpeed = FTrickNumber(TEXT("BackSpeed"), 52.f); // m/s
	static inline FTrickNumber BackHit = FTrickNumber(TEXT("BackHit"), 3.f);
	static inline FTrickNumber BackWide = FTrickNumber(TEXT("BackWide"), 2.8f);

	virtual TArray<FName> Pieces() const override { return { "TelephoneBox" }; }
	virtual void Forget() override { Boxes.Reset(); }

	virtual bool Fire(const FShot& W0) override
	{
		if (!Car()) return false;
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const int32 May = FMath::Clamp(W.Count, 1, Most);
		int32 Out = 0;
		for (const FBox& B : Boxes) Out += B.Step == EStep::Falls || B.Step == EStep::Holds;
		if (Out >= May || (!Around(CarFlat(), W.Reach) && !Always())) return false;
		FBox B; B.W = W;
		// Each one more than can stand there makes the cords hurt more.
		B.W.Damage *= 1.f + 0.3f * FMath::Max(W.Count - Most, 0);
		const FVector Right(-Ahead().Y, Ahead().X, 0);
		B.From = CarAt() + Skyward(160);
		B.At = Grounded(CarAt() - Ahead() * 330. + Right * (Out % 2 ? 1. : -1.) * (Out ? 420. : 180.));
		B.Yaw = YawAlong(Ahead()); B.WasCar = Hand();
		Boxes.Add(B);
		Say("trip_phone_cord", B.From, 0.8f, 0.8f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (!Car()) return;
		for (int32 i = Boxes.Num() - 1; i >= 0; --i)
		{
			Boxes[i].T += Dt;
			if (!Step(i, Dt)) return;
			if (Boxes[i].Step == EStep::Gone && Boxes[i].T > GoneFor) Boxes.RemoveAtSwap(i);
		}
	}

	virtual void Draw() override
	{
		OnCar("TelephoneBox", 0.28f, 175.f, Carried);
		for (FBox& B : Boxes)
		{
			const float Big = 0.72f * Grown(B.W, 0.8f);
			float Size = Big, Shiver = 0.f;
			FVector At = B.At;
			if (B.Step == EStep::Falls) { const float U = FMath::Min(B.T / FallFor, 1.f); At = Arc(B.From, B.At, U, 180.f); Size *= FMath::Lerp(0.4f, 1.f, U); }
			if (B.Step == EStep::Gone) Size *= FMath::Max(1.f - B.T / GoneFor, 0.05f);
			if (B.Step == EStep::Holds && B.Ring > 0.f) Shiver = FMath::Sin(Clock() * 70.f) * 7.f * B.Ring;
			FQuat Turn = FPropArt::Facing(B.Yaw) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Shiver));
			if (B.Step == EStep::Back) Turn = FPropArt::Facing(YawAlong(Hand() - B.At)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-62.f)) * FQuat(FVector::UpVector, B.T * 9.f);
			const FVector Mid = At + Skyward(B.Step == EStep::Back ? 95.f * Big : 175.f * Size);
			Put("TelephoneBox", FTransform(Turn, Mid, FVector(Size)), NAME_None, 0.f, &B.Memo);
			if (B.Step != EStep::Holds && B.Step != EStep::Back) continue;
			const float Tight = FMath::Clamp(float(FVector::Dist2D(B.At, Hand())) / FMath::Max(B.W.Reach, 1.f), 0.f, 1.f);
			const int32 Parts = FMath::Clamp(FMath::RoundToInt(float(FVector::Dist2D(B.At, Hand())) / 130.f), 6, 26);
			// Curly as long as it's loose, and redder the closer it gets to its end.
			const FLinearColor Color = FMath::Lerp(FLinearColor(0.05f, 0.06f, 0.11f), FLinearColor(1.f, 0.16f, 0.05f), Tight * Tight * Tight);
			Rope(Mid - Skyward(30.f * Big), Hand(), FMath::Lerp(95.f, 15.f, Tight), 15.f, Color, Parts, FMath::Lerp(26.f, 8.f, Tight), 0.15f + Tight);
			const FVector Way = (Hand() - B.At).GetSafeNormal2D();
			Fx().Band(Grounded(B.At, 10.f), Grounded(Hand(), 10.f), FVector(-Way.Y, Way.X, 0), Tuned(CordWide) * 200.f, FMath::Lerp(Sun, Fiery, Tight), 0.14f + 0.16f * Tight);
		}
	}

private:
	FVector Hand() const { return CarAt() - Ahead() * 120. + Skyward(40); }

	/** False if a hit ended the round. */
	bool Step(int32 i, float Dt)
	{
		FBox& B = Boxes[i];
		const int32 Was = Life;
		const FShot W = B.W;
		if (B.Step == EStep::Falls)
		{
			if (B.T < FallFor) return true;
			B.Step = EStep::Holds; B.T = 0.f; B.WasCar = Hand();
			Say("trip_phone_lands", B.At); Fx().Foam(B.At, 0.5f);
			const FVector At = B.At;
			return Smack(At, 260.f, W.Damage, W, [this, At](const FSurfer& S) { return Away(S, At, 500.f, 500.f); });
		}
		if (B.Step == EStep::Holds)
		{
			const FVector End = Hand();
			const float Long = float(FVector::Dist2D(End, B.At));
			const float Left = FMath::Min(W.Seconds - B.T, 1.2f);
			B.Ring = FMath::Max(FMath::Clamp(1.f - Left / 1.2f, 0.f, 1.f), FMath::Clamp((Long / W.Reach - 0.75f) * 4.f, 0.f, 1.f));
			if (B.Ring > 0.f) Hum("trip_phone_ring_loop", B.At, B.Ring);
			if (B.T >= W.Seconds || Long >= W.Reach || Level() == 0) return End2(i);
			TArray<int32, TInlineAllocator<64>> Ids = Along2D(B.At, End, Tuned(CordWide) * 100.f, W);
			const FVector Swept = (End - B.WasCar).GetSafeNormal2D();
			B.WasCar = End;
			// The same one only now and then, whichever cord it is.
			const float Rest = Tuned(CordEvery);
			Ids.RemoveAll([this, Rest](int32 Id) { return !Due(Id, Rest); });
			if (Ids.Num()) Say("trip_phone_cord", CarAt(), 0.9f, Dice().FRandRange(0.9f, 1.3f));
			return SmackThese(Ids, W.Damage, W, [&](const FSurfer&) { FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Swept * 420. + Skyward(Dice().FRandRange(240.f, 420.f)); return Blow; });
		}
		if (B.Step == EStep::Back)
		{
			const FVector From = B.At, To = Hand();
			const float Far = float(FVector::Dist2D(From, To)), Go = Tuned(BackSpeed) * 100.f * Dt + float(Car()->GetState().Velocity.Size2D()) * Dt;
			B.At = Grounded(From + (To - From).GetSafeNormal2D() * FMath::Min(Go, Far));
			const FVector Way = (To - From).GetSafeNormal2D();
			if (Far < 420.f || B.T > 4.f) { B.Step = EStep::Gone; B.T = 0.f; Say("trip_phone_lands", B.At, 0.8f, 1.2f); return true; }
			Fx().Puff(B.At + Skyward(30), 90.f, FLinearColor(0.86f, 0.74f, 0.55f), 0.5f, 0.4f);
			TArray<int32, TInlineAllocator<64>> Ids = Along2D(From, B.At, Tuned(BackWide) * 100.f, W);
			Ids.RemoveAll([this](int32 Id) { return !Due(Id, 0.5f); });
			if (Ids.Num()) Say("surfer_bonk", From, 0.8f, 0.8f);
			SmackThese(Ids, W.Damage * Tuned(BackHit), W, [&](const FSurfer& S) { FBlow Blow = Away(S, From, 380.f, 620.f); Blow.Kick += Way * 750.; return Blow; });
			return Life == Was;
		}
		return true;
	}

	/** The end of the call. */
	bool End2(int32 i)
	{
		const FBox B = Boxes[i];
		Say("trip_phone_hangs_up", B.At); Shake(B.At, 0.25f);
		Fx().Ring(B.At, B.W.Radius, Fiery, 0.4f); Fx().Ring(B.At, B.W.Radius * 0.6f, Sun, 0.3f);
		Boxes[i].Step = IsOn() && Level() > 0 ? EStep::Back : EStep::Gone; Boxes[i].T = 0.f;
		return Smack(B.At, B.W.Radius, B.W.Damage * Tuned(RingHit), B.W, [&](const FSurfer& S) { return Away(S, B.At, 620.f, 640.f, ESurferClip::Loud); });
	}
};

static TTripArm<FHoldTheLineAct> HoldTheLine(TEXT("HoldTheLine"), TEXT("Phone boxes"));

static FTripArmLines HoldTheLineLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Hold the line: how wide the cord hits, to each side"), TEXT("m"), TEXT("HoldTheLine"), FHoldTheLineAct::CordWide, 0.1, 0.3, 5, 1);
	FTricks::Line(P, TEXT("Hold the line: the cord hits the same one again after"), TEXT("s"), TEXT("HoldTheLine"), FHoldTheLineAct::CordEvery, 0.05, 0.1, 3, 2);
	FTricks::Line(P, TEXT("Hold the line: damage of the ringing, in hits of the cord"), TEXT(""), TEXT("HoldTheLine"), FHoldTheLineAct::RingHit, 0.2, 0, 20, 1);
	FTricks::Line(P, TEXT("Hold the line, Collect Call: how fast the box comes back"), TEXT("m/s"), TEXT("HoldTheLine"), FHoldTheLineAct::BackSpeed, 2, 10, 120, 0);
	FTricks::Line(P, TEXT("Hold the line, Collect Call: damage, in hits of the cord"), TEXT(""), TEXT("HoldTheLine"), FHoldTheLineAct::BackHit, 0.2, 0, 20, 1);
	FTricks::Line(P, TEXT("Hold the line, Collect Call: how wide it hits, to each side"), TEXT("m"), TEXT("HoldTheLine"), FHoldTheLineAct::BackWide, 0.2, 0.5, 8, 1);
});
