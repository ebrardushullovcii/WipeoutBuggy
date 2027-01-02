#include "TripArms.h"
#include "ChosenFurniture.h"

/**
 * Moving house: couch surfing and moving day. The whole household hangs on ropes around the car and goes round like a swing ride at the fair. What stands in the way is swept away, and the faster the car, the wider it flies.
 *
 * Its effect, Everything Out: now and then all the pieces let go at once, and each comes down on somebody of its own. Then they are hauled back in.
 */
class FMovingHouseAct : public FTripArmAct
{
	struct FPiece { FVector At = FVector::ZeroVector, Was = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector; float Out = -1.f; FPropMemo Memo, Shade; };
	TArray<FPiece> Pieces2;
	float Turn = 0.f, Next = 0.f, Open = 0.f, Tune = 0.f;
	static constexpr float DropFor = 0.75f, BackFor = 0.55f;

public:
	virtual TArray<FName> Pieces() const override { TArray<FName> All; for (const FFurniture& F : FFurniture::All()) All.Add(F.Piece); All.Add("Burp_Shadow"); return All; }
	virtual void Forget() override { Pieces2.Reset(); Turn = Open = Tune = 0.f; Next = 4.f; }
	virtual bool Fire(const FShot& W) override { return Around(CarFlat(), W.Reach * 1.3f) > 0; }

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0 || !Car() || Dt <= 0.f) { Pieces2.Reset(); return; }
		const FShot W = Shot();
		const int32 Was = Life;
		Pieces2.SetNum(FMath::Clamp(W.Count, 3, 8));
		const float Speed = float(Car()->GetState().Velocity.Size2D());
		// The organ of the ride: once through its waltz, then it stays in the background.
		Tune += Dt;
		Hum("trip_house_loop", CarAt(), FMath::GetMappedRangeValueClamped(FVector2f(12.f, 18.f), FVector2f(1.f, 0.35f), Tune));
		Open = FMath::FInterpTo(Open, FMath::Clamp(0.72f + Speed / 7000.f, 0.72f, 1.1f), Dt, 2.f);
		Turn += Dt * 2.f * PI / FMath::Max(W.L ? W.L->Seconds : W.Seconds, 0.3f) * RateNow();
		if (AskedFor()) Next = 0.f;
		const bool bDrop = EffectOn() && (Next -= Dt) <= 0.f && Around(CarFlat(), 4000.f) > 0;
		if (bDrop) Next = Effect(TEXT("Every"));
		TArray<int32, TInlineAllocator<8>> Taken;
		for (int32 i = 0; i < Pieces2.Num(); ++i)
		{
			FPiece& P = Pieces2[i];
			const float A = Turn + 2.f * PI * i / Pieces2.Num();
			const FVector Home = Grounded(CarAt() + FVector(FMath::Cos(A), FMath::Sin(A), 0) * W.Reach * Open);
			if (bDrop && P.Out < 0.f)
			{
				const FSurfer* S = Toughest(CarFlat(), 4000.f, W, [&](const FSurfer& O) { return Taken.Contains(O.Id); });
				if (S) { Taken.Add(S->Id); P.Out = 0.f; P.From = P.At.IsZero() ? Home : P.At; P.To = Meet(*S, DropFor); }
			}
			P.Was = P.At.IsZero() ? Home : P.At;
			if (P.Out >= 0.f)
			{
				const float T0 = P.Out; P.Out += Dt;
				if (P.Out < DropFor) { P.At = Arc(P.From, P.To, P.Out / DropFor, 1500.f); continue; }
				P.At = P.Out < DropFor + BackFor ? FMath::Lerp(P.To, Home, double(Eased((P.Out - DropFor) / BackFor))) : Home;
				if (P.Out >= DropFor + BackFor) P.Out = -1.f;
				if (T0 >= DropFor) continue;
				const FVector Down = P.To;
				Say(FFurniture::All()[i % FFurniture::All().Num()].Lands, Down, 0.9f, 0.95f + 0.02f * i); Shake(Down, 0.35f);
				if (!Blast(Down, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, Sun)) return;
				continue;
			}
			P.At = Home;
			TArray<int32, TInlineAllocator<64>> Ids = Along2D(P.Was, P.At, W.Radius, W);
			Ids.RemoveAll([this](int32 Id) { return !Due(Id, 0.35f); });
			if (Ids.IsEmpty()) continue;
			Say("trip_couch_hit", Home, 1.f, 0.85f + 0.04f * i);
			const FVector Way = (P.At - P.Was).GetSafeNormal2D(), Mid = CarAt();
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow = Away(S, Mid, 520.f, 520.f, ESurferClip::Swatted); Blow.Kick += Way * 620.; return Blow; })) return;
			if (Life != Was) return;
		}
	}

	virtual void Draw() override
	{
		if (Level() == 0 || !Car()) return;
		const FShot W = Shot();
		const FVector Top = CarAt() + Skyward(330);
		for (int32 i = 0; i < Pieces2.Num(); ++i)
		{
			FPiece& P = Pieces2[i];
			const FFurniture& F = FFurniture::All()[i % FFurniture::All().Num()];
			const float Size = 0.95f * W.Look, Yaw = YawAlong(P.At - CarAt());
			const bool bFlies = P.Out >= 0.f && P.Out < DropFor;
			const FVector Mid = P.At + Skyward((F.Half + (bFlies ? 0.f : 45.f)) * Size);
			Put(F.Piece, FTransform(FPropArt::Facing(Yaw) * FQuat(FVector::ForwardVector, bFlies ? P.Out * 9.f : 0.32f), Mid, FVector(Size)), NAME_None, 0.f, &P.Memo);
			if (P.Out < 0.f)
			{
				Rope(Top, Mid, 30.f, 8.f, FLinearColor(0.93f, 0.8f, 0.5f), 4);
				const FVector Way = (P.At - P.Was).GetSafeNormal2D();
				Fx().Band(Grounded(P.At - Way * 420., 9.f), Grounded(P.At, 9.f), FVector(-Way.Y, Way.X, 0), W.Radius * 1.7f, Sun, 0.2f);
			}
			else if (bFlies) Put("Burp_Shadow", FTransform(OnSlope(P.To, 0.f), Grounded(P.To, 14.f), FVector(Far(TEXT("Metres")) / 400.f * (0.4f + 0.6f * P.Out / DropFor))), NAME_None, 0.f, &P.Shade, 0.8f);
		}
		Fx().Beam(CarAt() + Skyward(90), Top, 16.f, FLinearColor(0.85f, 0.2f, 0.16f), 0.1f);
	}
};

static TTripArm<FMovingHouseAct> MovingHouse(TEXT("MovingHouse"), TEXT("Pieces"));
static FMergeEffect MovingHouseEffect(TEXT("MovingHouse"), TEXT("Everything Out"));
