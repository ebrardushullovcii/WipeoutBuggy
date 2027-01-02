#include "TripArms.h"

/**
 * Lost property. Nobody has ever come to fetch any of it, so it goes overboard. What comes next is pure luck, and everything does something else:
 * the boot kicks a row of people far away, the tire rolls on through the crowd, the melon bursts, the fridge chills, the bathtub splashes everybody aside, the fishing rod pulls them together,
 * and the old chest is the jackpot. Lucky makes the good ones come more often.
 *
 * Its last trick, Everything Must Go: from time to time the whole office empties itself at once.
 */
class FLostPropertyAct : public FTripArmAct
{
	enum class EThing : uint8 { Pot, Melon, Boot, Tire, Rod, Fridge, Tub, Chest, Num };
	struct FThing { const TCHAR* Piece; float Size, Half, Hit, Wide, Chance; int32 From; bool bGood; };
	static const FThing& Of(EThing T)
	{
		//                                      model          size  half   hit  wide chance level good
		static const FThing All[] = {
			{ TEXT("Flowerpot"),   1.5f,  40.f, 1.5f, 0.75f, 1.f,   1, false },
			{ TEXT("Melon"),       1.3f,  45.f, 1.0f, 1.25f, 1.f,   1, false },
			{ TEXT("LeftBoot"),    0.55f, 85.f, 1.2f, 1.f,   1.f,   1, false },
			{ TEXT("TireLoose"),   1.1f,  50.f, 0.7f, 0.8f,  0.9f,  2, false },
			{ TEXT("FishingRod"),  0.8f,  60.f, 1.0f, 1.6f,  0.7f,  3, true },
			{ TEXT("Fridge"),      0.7f,  85.f, 1.3f, 1.3f,  0.7f,  3, true },
			{ TEXT("OldBathtub"),  0.7f,  60.f, 1.1f, 1.7f,  0.6f,  4, true },
			{ TEXT("WeedyChest"),  0.9f,  70.f, 4.5f, 1.7f,  0.12f, 1, true } };
		return All[int32(T)];
	}
	struct FItem
	{
		FShot W;
		EThing What = EThing::Pot;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector, Way = FVector::ZeroVector;
		float T = 0, Flight = 0.7f, Spin = 0, Rolls = 0;
		bool bOut = false, bLast = false;
		FPropMemo Memo;
	};
	TArray<FItem> Items;
	FPropMemo Carried;
	EThing Shown = EThing::Pot;
	double NextSale = 0;
	static constexpr int32 Most = 26, Seen = 14;

public:
	static inline FTrickNumber LuckHelps = FTrickNumber(TEXT("LuckHelps"), 1.5f);
	static inline FTrickNumber RollFor = FTrickNumber(TEXT("RollFor"), 1.1f);
	static inline FTrickNumber RollSpeed = FTrickNumber(TEXT("RollSpeed"), 26.f);
	static inline FTrickNumber ChillFor = FTrickNumber(TEXT("ChillFor"), 2.5f);
	static inline FTrickNumber SaleEvery = FTrickNumber(TEXT("SaleEvery"), 7.f);
	static inline FTrickNumber SaleItems = FTrickNumber(TEXT("SaleItems"), 9.f);
	static inline FTrickNumber SaleHit = FTrickNumber(TEXT("SaleHit"), 1.2f);

	virtual TArray<FName> Pieces() const override { TArray<FName> All; for (int32 i = 0; i < int32(EThing::Num); ++i) All.Add(Of(EThing(i)).Piece); All.Append({ "Flowerpot_Broken", "Splash" }); return All; }
	virtual void Forget() override { Items.Reset(); NextSale = 0; }

	virtual bool Fire(const FShot& W0) override
	{
		if (!Car()) return false;
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i) Throw(W, List, Shown, -0.11f * i, false), Shown = Draws();
		Say("trip_lost_rummage", Seat().GetLocation(), 1.f, Dice().FRandRange(0.8f, 1.1f));
		if (IsOn() && Now() >= NextSale)
		{
			if (NextSale > 0.0)
			{
				FShot Big = W; Big.Damage *= Tuned(SaleHit);
				for (int32 i = 0; i < FMath::RoundToInt(Tuned(SaleItems)); ++i) Throw(Big, List, EThing(i % int32(EThing::Num)), -0.07f * i, true);
				Say("trip_lost_sale", CarAt()); Fx().Confetti(CarAt() + Skyward(220), 16);
			}
			NextSale = Now() + Tuned(SaleEvery);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Items.Num() - 1; i >= 0; --i)
		{
			FItem& I = Items[i];
			I.T += Dt;
			if (I.T < 0.f) continue;
			if (!I.bOut) { I.bOut = true; I.From = Seat().GetLocation() + Skyward(90); }
			I.Spin += Dt * 9.f;
			if (I.Rolls > 0.f) { if (!Roll(i, Dt)) return; continue; }
			if (I.T < I.Flight) continue;
			const FItem Down = I;
			if (Down.What == EThing::Tire) { I.Rolls = Tuned(RollFor); I.Way = (I.To - I.From).GetSafeNormal2D(); if (I.Way.IsNearlyZero()) I.Way = Ahead(); }
			else Items.RemoveAtSwap(i);
			if (!Land(Down)) return;
		}
	}

	virtual void Draw() override
	{
		const FThing& Next = Of(Shown);
		OnCar(Next.Piece, Next.Size * 0.5f, Next.Half * 1.2f, Carried, NAME_None, 0.f, Clock() * 50.f);
		int32 Drawn = 0;
		for (FItem& I : Items)
		{
			if (!I.bOut || ++Drawn > Seen) continue;
			const FThing& T = Of(I.What);
			const float Size = T.Size * Grown(I.W, 0.75f);
			if (I.Rolls > 0.f)
			{
				Put(T.Piece, FTransform(FPropArt::Facing(YawAlong(I.Way)) * FQuat(FVector::ForwardVector, -I.Spin * 1.6f), I.To + Skyward(T.Half * Size), FVector(Size)), NAME_None, 0.f, &I.Memo);
				FWeaponStage::Tail(Fx(), I.To + Skyward(T.Half * Size), I.Way, 320.f, 45.f, Dirt, Froth);
				continue;
			}
			const float U = FMath::Clamp(I.T / I.Flight, 0.f, 1.f);
			const FVector At = Arc(I.From, I.To, U, 420.f), Was = Arc(I.From, I.To, FMath::Max(U - 0.06f, 0.f), 420.f);
			Put(T.Piece, FTransform(FPropArt::Facing(YawAlong(I.To - I.From)) * FQuat(FVector::ForwardVector, -I.Spin), At + Skyward(T.Half * Size), FVector(Size * FMath::Lerp(0.5f, 1.f, FMath::Min(U * 3.f, 1.f)))), NAME_None, 0.f, &I.Memo);
			FWeaponStage::Tail(Fx(), At + Skyward(T.Half * Size), (At - Was).GetSafeNormal(), 300.f, 38.f, T.bGood ? Sun : Pinky, Froth);
			Fx().Disc(Grounded(I.To, 12.f), I.W.Radius * T.Wide, T.bGood ? Sun : Pinky, 0.12f + 0.22f * U);
		}
	}

private:
	/** What comes next. */
	EThing Draws() const
	{
		float Sum = 0.f, Worth[int32(EThing::Num)];
		const float Luck = 1.f + Arms->Load.Power.Luck * Tuned(LuckHelps);
		for (int32 i = 0; i < int32(EThing::Num); ++i) { const FThing& T = Of(EThing(i)); Worth[i] = Level() >= T.From ? T.Chance * (T.bGood ? Luck : 1.f) : 0.f; Sum += Worth[i]; }
		float R = Dice().FRand() * Sum;
		for (int32 i = 0; i < int32(EThing::Num); ++i) if ((R -= Worth[i]) <= 0.f) return EThing(i);
		return EThing::Pot;
	}

	void Throw(const FShot& W, const TArray<FSurfer*>& List, EThing What, float Delay, bool bWide)
	{
		if (Items.Num() >= Most) return;
		FItem I; I.W = W; I.What = What; I.T = Delay; I.Spin = Dice().FRandRange(0.f, 6.f);
		const FSurfer* S = Choose(List, bWide ? 2 : 8, [this, &W](const FSurfer& O) { return float(Around(O.Flat(), W.Radius)) + (O.Info->bBoss ? 8.f : 0.f); });
		I.From = Seat().GetLocation() + Skyward(90);
		const double Far = S ? FVector::Dist2D(S->Pos, I.From) : 0.;
		I.Flight = FMath::Clamp(float(Far) / 2600.f, 0.45f, 1.1f);
		I.To = S ? Meet(*S, I.Flight) : Grounded(CarAt() + Ahead().RotateAngleAxis(Dice().FRandRange(-60.f, 60.f), FVector::UpVector) * Dice().FRandRange(900.f, 2000.f));
		Items.Add(I);
	}

	bool Roll(int32 i, float Dt)
	{
		FItem& I = Items[i];
		I.Rolls -= Dt;
		const FVector Was = I.To, Way = I.Way;
		I.To = Grounded(I.To + Way * Tuned(RollSpeed) * 100. * Dt);
		const FShot W = I.W; const float Hurts = W.Damage * Of(EThing::Tire).Hit, Wide = W.Radius * Of(EThing::Tire).Wide;
		TArray<int32, TInlineAllocator<64>> Ids = Along2D(Was, I.To, FMath::Max(Wide * 0.6f, 120.f), W);
		if (I.Rolls <= 0.f) Items.RemoveAtSwap(i);
		Ids.RemoveAll([this](int32 Id) { return !Due(Id, 0.35f); });
		return SmackThese(Ids, Hurts, W, [&](const FSurfer& S) { FBlow Blow = Away(S, Was, 260.f, 420.f, ESurferClip::Swatted); Blow.Kick += Way * 420.; return Blow; });
	}

	bool Land(const FItem& I)
	{
		const FThing& T = Of(I.What);
		const FVector At = Grounded(I.To), Way = (I.To - I.From).GetSafeNormal2D();
		const float Wide = I.W.Radius * T.Wide, Hurts = I.W.Damage * T.Hit;
		const int32 Was = Life;
		switch (I.What)
		{
		case EThing::Pot:
			Say("builder_breaks", At, 0.8f); Show("Flowerpot_Broken", NAME_None, FTransform(FPropArt::Facing(Dice().FRandRange(0.f, 360.f)), At, FVector(1.4f)), 0.8f);
			Fx().Burst(At + Skyward(30), 8, 0.7f, FLinearColor(0.75f, 0.3f, 0.12f), FLinearColor(0.2f, 0.6f, 0.15f), 0.1f);
			break;
		case EThing::Melon:
			Say("melon_lands", At, 0.9f); Fx().Burst(At + Skyward(40), 16, 1.f, FLinearColor(0.95f, 0.08f, 0.1f), FLinearColor(0.15f, 0.6f, 0.15f), 0.3f); Fx().Ring(At, Wide, FLinearColor(0.95f, 0.1f, 0.12f), 0.3f);
			break;
		case EThing::Boot:
			// A kick in the way it flew, and everybody in the row feels it.
			Say("surfer_bonk", At, 1.f, 0.7f); Fx().Burst(At + Skyward(50), 8, 0.9f, FLinearColor(0.05f, 0.6f, 0.65f), Sun, 0.2f);
			{
				const TArray<int32, TInlineAllocator<64>> Ids = Along2D(At - Way * 100., At + Way * (Wide * 2.6f), Wide * 0.7f, I.W);
				Fx().Band(At + Skyward(8), Grounded(At + Way * (Wide * 2.6f), 8.f), FVector(-Way.Y, Way.X, 0), Wide * 1.4f, Sun, 0.35f);
				return SmackThese(Ids, Hurts, I.W, [&](const FSurfer&) { FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Way * 1500. + Skyward(Dice().FRandRange(500.f, 800.f)); return Blow; });
			}
		case EThing::Tire: Say("rubber_boing", At, 1.f, 0.7f); break;
		case EThing::Rod:
			// Everybody flies to where the hook is.
			Say("max_tape_throw", At, 1.f, 1.2f); Fx().Ring(At, Wide, Sea, 0.35f);
			for (const FSurfer* S : Near(At, Wide, I.W)) { if (!S->bDead) Rope(At + Skyward(160), S->Pos + Skyward(80), 0.f, 4.f, Froth, 1); }
			return Smack(At, Wide, Hurts, I.W, [&](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Dragged; const FVector In = At - S.Pos; Blow.Kick = In.GetSafeNormal2D() * FMath::Min(In.Size2D() * 1.5, 1100.) + Skyward(430); return Blow; });
		case EThing::Fridge:
			Say("lost_luggage_land", At, 1.f, 0.7f); Fx().Splash(At, 0.9f, EFxLook::Snow); Fx().Ring(At, Wide, FLinearColor(0.5f, 0.85f, 1.f), 0.4f); Shake(At, 0.15f);
			for (FSurfer* S : Near(At, Wide, I.W)) if (!S->bDead) Crowd().Chill(*S, 0.5f, Tuned(ChillFor));
			break;
		case EThing::Tub:
			Say("cannon_splash", At, 1.f, 0.8f); Fx().Splash(At, 1.3f); Fx().Ring(At, Wide, Sea, 0.4f);
			return Smack(At, Wide, Hurts, I.W, [&](const FSurfer& S) { return Away(S, At, 1150.f, 480.f, ESurferClip::WipeoutA); });
		case EThing::Chest:
			Say("trip_lost_jackpot", At); Fx().Confetti(At + Skyward(90), 26); Fx().Burst(At + Skyward(70), 18, 1.3f, Sun, FLinearColor(1.f, 0.95f, 0.6f), 2.2f); Fx().Ring(At, Wide, Sun, 0.5f); Shake(At, 0.35f);
			break;
		default: break;
		}
		Smack(At, Wide, Hurts, I.W, [&](const FSurfer& S) { return Away(S, At, 430.f, 560.f); });
		return Life == Was;
	}
};

static TTripArm<FLostPropertyAct> LostProperty(TEXT("LostProperty"), TEXT("Lost things"));

static FTripArmLines LostPropertyLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Lost property: how much Lucky helps the good things"), TEXT(""), TEXT("LostProperty"), FLostPropertyAct::LuckHelps, 0.1, 0, 10, 1);
	FTricks::Line(P, TEXT("Lost property: the tire rolls for"), TEXT("s"), TEXT("LostProperty"), FLostPropertyAct::RollFor, 0.1, 0.1, 5, 1);
	FTricks::Line(P, TEXT("Lost property: how fast it rolls"), TEXT("m/s"), TEXT("LostProperty"), FLostPropertyAct::RollSpeed, 1, 4, 60, 0);
	FTricks::Line(P, TEXT("Lost property: the fridge chills for"), TEXT("s"), TEXT("LostProperty"), FLostPropertyAct::ChillFor, 0.5, 0, 10, 1);
	FTricks::Line(P, TEXT("Lost property, Everything Must Go: every"), TEXT("s"), TEXT("LostProperty"), FLostPropertyAct::SaleEvery, 0.5, 1, 40, 1);
	FTricks::Line(P, TEXT("Lost property, Everything Must Go: how many things"), TEXT(""), TEXT("LostProperty"), FLostPropertyAct::SaleItems, 1, 0, 24, 0);
	FTricks::Line(P, TEXT("Lost property, Everything Must Go: damage"), TEXT(""), TEXT("LostProperty"), FLostPropertyAct::SaleHit, 0.1, 0, 10, 1);
});
