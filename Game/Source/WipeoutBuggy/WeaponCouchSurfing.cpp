#include "TripArms.h"

/**
 * Couch surfing. A sofa with an octopus on it hangs behind the car on a rope, and nobody steers it: it swings out in every bend and mows down whoever stands there.
 * The faster it goes, the harder it hits. So this is the one weapon you aim with the steering wheel. Each one more hangs behind the one before.
 *
 * Its last trick, Full House: whoever it knocks over hops on. Every guest makes the couch heavier, and a hard swing throws all of them out into the crowd.
 */
class FCouchAct : public FTripArmAct
{
	struct FCouch { FVector At = FVector::ZeroVector, Was = FVector::ZeroVector, Way = FVector::ZeroVector; float Yaw = 0, Lean = 0; bool bOut = false; FPropMemo Memo; };
	struct FGuest { int32 Id = 0, Couch = 0, Seat = 0; double Since = 0; };
	/** Somebody the couch threw off. */
	struct FFlung { FShot W; int32 Id = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0; };
	TArray<FCouch> Couches;
	TArray<FGuest> Guests;
	TArray<FFlung> Flung;
	FVector2f Hitch = FVector2f::ZeroVector;
	FShot Last;
	static constexpr int32 Most = 4, Seats = 3;

public:
	static inline FTrickNumber FullSpeed = FTrickNumber(TEXT("FullSpeed"), 24.f); // m/s, here a swing hits for all it's worth
	static inline FTrickNumber SlowHit = FTrickNumber(TEXT("SlowHit"), 0.45f); // the share of that when it hardly moves
	static inline FTrickNumber Loose = FTrickNumber(TEXT("Loose"), 0.35f); // how little the sand holds it back. 0 is none at all
	static inline FTrickNumber GuestHit = FTrickNumber(TEXT("GuestHit"), 0.2f);
	static inline FTrickNumber FlungHit = FTrickNumber(TEXT("FlungHit"), 2.2f);
	static inline FTrickNumber FlungReach = FTrickNumber(TEXT("FlungReach"), 4.f);
	static inline FTrickNumber SwingAt = FTrickNumber(TEXT("SwingAt"), 13.f); // m/s to the side

	virtual TArray<FName> Pieces() const override { return { "Sofa" }; }
	virtual void Forget() override { Couches.Reset(); Guests.Reset(); Flung.Reset(); Last = FShot(); }

	virtual bool Fire(const FShot& W) override { return !Couches.IsEmpty() && Around(CarFlat(), W.Reach * 2.f) > 0; }

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (!MoveFlung(Dt)) return;
		if (Level() == 0 || !Car() || Dt <= 0.f) { LetAllGo(FVector::ZeroVector); Couches.Reset(); return; }
		FShot W = Shot();
		if (IsOn() && !W.bEvolved) W = FTricks::Stronger(W);
		Last = W;
		Couches.SetNum(FMath::Clamp(W.Count, 1, Most));
		for (int32 k = Guests.Num() - 1; k >= 0; --k) if (!Couches.IsValidIndex(Guests[k].Couch)) { if (FSurfer* S = Who(Guests[k].Id); S && !S->bDead && S->Mood == ESurferMood::Held) Release(*S, FVector::ZeroVector); Guests.RemoveAtSwap(k); } // theirs is gone
		// More than can hang there make those that do heavier.
		const float Heavy = 1.f + 0.3f * FMath::Max(W.Count - Most, 0);
		const float Rope = W.Reach, Wide = W.Radius;
		FVector Pull = Grounded(CarAt() - Ahead() * 210.);
		for (int32 i = 0; i < Couches.Num(); ++i)
		{
			FCouch& C = Couches[i];
			if (!C.bOut || FVector::DistSquared2D(C.At, Pull) > FMath::Square(Rope * 3.f + 2500.f))
			{
				C.bOut = true; C.At = C.Was = Grounded(Pull - Ahead() * Rope); C.Way = FVector::ZeroVector; C.Yaw = YawAlong(Ahead());
			}
			C.Was = C.At;
			C.Way *= FMath::Exp(-Dt * FMath::Max(1.1f - Tuned(Loose) * 2.f, 0.f));
			FVector P = C.At + C.Way * Dt;
			FVector Line(P.X - Pull.X, P.Y - Pull.Y, 0);
			const double Long = Line.Size();
			if (Long > Rope)
			{
				// The rope is tight: only what goes around the car is left of its speed, and the car pulls it along.
				P.X = Pull.X + Line.X / Long * Rope; P.Y = Pull.Y + Line.Y / Long * Rope;
			}
			P = Grounded(FVector(P.X, P.Y, C.At.Z));
			C.Way = FVector(P.X - C.Was.X, P.Y - C.Was.Y, 0) / Dt;
			if (C.Way.SizeSquared() > FMath::Square(6500.)) C.Way = C.Way.GetSafeNormal() * 6500.;
			C.At = P;
			const float Side = float(FVector::CrossProduct(Line.GetSafeNormal(), C.Way).Z);
			C.Yaw += FMath::FindDeltaAngleDegrees(C.Yaw, YawAlong(Pull - P)) * FMath::Min(Dt * 9.f, 1.f);
			C.Lean = FMath::Lerp(C.Lean, FMath::Clamp(Side / 90.f, -24.f, 24.f), FMath::Min(Dt * 8.f, 1.f));
			Pull = C.At;

			const float Speed = float(C.Way.Size()) / 100.f, Share2 = FMath::Lerp(Tuned(SlowHit), 1.f, FMath::Clamp(Speed / FMath::Max(Tuned(FullSpeed), 1.f), 0.f, 1.5f));
			const int32 On = GuestsOn(i);
			if (Speed > 2.f)
			{
				const int32 Was = Life;
				TArray<int32, TInlineAllocator<64>> Ids = Along2D(C.Was, C.At, Wide, W);
				Ids.RemoveAll([this](int32 Id) { const FSurfer* S = Who(Id); return !S || IsGuest(Id) || S->Mood == ESurferMood::Held || !Due(Id, 0.45f); });
				const FVector Dir = C.Way.GetSafeNormal2D(), At = C.At;
				const float Hurts = W.Damage * Share2 * Heavy * (1.f + Tuned(GuestHit) * On);
				if (Ids.Num()) { Say("trip_couch_hit", At, FMath::Min(0.5f + Speed / 40.f, 1.f), Dice().FRandRange(0.9f, 1.1f)); Fx().Burst(At + Skyward(70), 5, 0.6f, Pinky, Froth, 0.2f); if (Speed > 22.f) Shake(At, 0.12f); }
				for (const int32 Id : Ids)
				{
					FSurfer* S = Who(Id);
					if (!S) continue;
					if (IsOn() && GuestsOn(i) < Seats && !S->bDead && Grab(*S, 5.5f, WeaponClips::BobRide<ESurferClip>())) { Guests.Add({ Id, i, FreeSeat(i), Now() }); continue; }
					FBlow Blow; Blow.End = ESurferClip::Swatted;
					Blow.Kick = Dir * FMath::Min(Speed * 38.f, 1300.f) + (S->Pos - At).GetSafeNormal2D() * 260. + Skyward(Dice().FRandRange(380.f, 620.f));
					Strike(*S, Hurts, W, Blow);
					if (Life != Was) return;
				}
			}
			if (Speed > 9.f) Fx().Puff(C.At + Skyward(25) + Toward(Dice().FRandRange(0.f, 360.f)) * 90., 60.f, FLinearColor(0.86f, 0.74f, 0.55f), 0.45f, 0.35f);
			if (On && FMath::Abs(Side) > Tuned(SwingAt) * 100.f) Throw(i, C.Way.GetSafeNormal2D());
		}
		// The guests sit in a row, and get off by themselves if nothing happens.
		for (int32 k = Guests.Num() - 1; k >= 0; --k)
		{
			FSurfer* S = Who(Guests[k].Id);
			if (!S || S->bDead || S->Mood != ESurferMood::Held || !Couches.IsValidIndex(Guests[k].Couch)) { Guests.RemoveAtSwap(k); continue; }
			const FCouch& C = Couches[Guests[k].Couch];
			if (Now() - Guests[k].Since > 4.6) { Throw(Guests[k].Couch, C.Way.GetSafeNormal2D()); break; }
			S->Pos = C.At + Toward(C.Yaw + 90.f) * ((Guests[k].Seat - 1) * 85.) * Size(W) + Skyward(70.f * Size(W));
			S->Yaw = C.Yaw;
		}
	}

	virtual void Draw() override
	{
		if (Level() == 0 || !Car()) return;
		FVector From = CarAt() - Ahead() * 190. + Skyward(-10);
		const float Big = Size(Last);
		for (FCouch& C : Couches)
		{
			if (!C.bOut) continue;
			const FVector Mid = C.At + Skyward(72.f * Big);
			const float Hop = FMath::Abs(FMath::Sin(Clock() * 13.f)) * FMath::Min(float(C.Way.Size()) / 260.f, 14.f);
			Rope(From, Mid + Toward(C.Yaw) * 70. * Big, 35.f, 17.f, FLinearColor(1.f, 0.72f, 0.16f), 5, 0.f, 0.25f);
			Put("Sofa", FTransform(FPropArt::Facing(C.Yaw) * FQuat(FVector::RightVector, FMath::DegreesToRadians(C.Lean)), Mid + Skyward(Hop), FVector(Big)), NAME_None, 0.f, &C.Memo);
			// What a fast one leaves in the sand shows how wide it hits.
			if (const float Speed = float(C.Way.Size()); Speed > 500.f)
			{
				const FVector Way = C.Way.GetSafeNormal2D(), Side(-Way.Y, Way.X, 0);
				Fx().Band(Grounded(C.At - Way * FMath::Clamp(Speed * 0.3f, 320.f, 900.f), 9.f), Grounded(C.At, 9.f), Side, Last.Radius * 2.f, IsOn() ? Sun : Pinky, FMath::Clamp(Speed / 5000.f, 0.22f, 0.5f));
			}
			From = Mid;
		}
		for (const FFlung& F : Flung) FWeaponStage::Tail(Fx(), Arc(F.From, F.To, FMath::Min(F.T / 0.6f, 1.f), 320.f) + Skyward(70), (F.To - F.From).GetSafeNormal(), 300.f, 40.f, Pinky, Froth);
	}

private:
	static float Size(const FShot& W) { return 1.05f * Grown(W, 0.75f); }
	bool IsGuest(int32 Id) const { for (const FGuest& G : Guests) if (G.Id == Id) return true; return false; }
	int32 GuestsOn(int32 Couch) const { int32 N = 0; for (const FGuest& G : Guests) N += G.Couch == Couch; return N; }
	int32 FreeSeat(int32 Couch) const
	{
		for (int32 Seat2 = 0; Seat2 < Seats; ++Seat2) if (!Guests.ContainsByPredicate([&](const FGuest& G) { return G.Couch == Couch && G.Seat == Seat2; })) return Seat2;
		return 0;
	}
	void LetAllGo(const FVector& Speed) { for (const FGuest& G : Guests) if (FSurfer* S = Who(G.Id); S && !S->bDead && S->Mood == ESurferMood::Held) Release(*S, Speed); Guests.Reset(); }

	void Throw(int32 Couch, const FVector& Way)
	{
		Say("trip_couch_whee", Couches[Couch].At);
		for (int32 k = Guests.Num() - 1; k >= 0; --k)
		{
			if (Guests[k].Couch != Couch) continue;
			FFlung F; F.W = Last; F.Id = Guests[k].Id;
			F.From = Couches[Couch].At;
			F.To = Grounded(F.From + Way.RotateAngleAxis((Guests[k].Seat - 1) * 22.f, FVector::UpVector) * Dice().FRandRange(1100.f, 1700.f));
			Flung.Add(F);
			Guests.RemoveAtSwap(k);
		}
	}

	bool MoveFlung(float Dt)
	{
		for (int32 i = Flung.Num() - 1; i >= 0; --i)
		{
			FFlung& F = Flung[i];
			F.T += Dt;
			FSurfer* S = Who(F.Id);
			if (S && !S->bDead && S->Mood == ESurferMood::Held) S->Pos = Arc(F.From, F.To, FMath::Min(F.T / 0.6f, 1.f), 320.f);
			if (F.T < 0.6f) continue;
			const FFlung Down = F;
			Flung.RemoveAtSwap(i);
			FShot W = Down.W; W.Radius = Tuned(FlungReach) * 100.f; W.Damage *= Tuned(FlungHit);
			const int32 Was = Life;
			Crash(Down.To, W, S ? Down.Id : 0, Pinky);
			if (Life != Was) return false;
		}
		return true;
	}
};

static TTripArm<FCouchAct> CouchSurfing(TEXT("CouchSurfing"), TEXT("Couches"));

static FTripArmLines CouchLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Couch surfing: it hits the hardest from this speed on"), TEXT("m/s"), TEXT("CouchSurfing"), FCouchAct::FullSpeed, 1, 4, 60, 0);
	FTricks::Line(P, TEXT("Couch surfing: damage of a slow one"), TEXT(""), TEXT("CouchSurfing"), FCouchAct::SlowHit, 0.05, 0, 1, 2);
	FTricks::Line(P, TEXT("Couch surfing: how freely it slides"), TEXT(""), TEXT("CouchSurfing"), FCouchAct::Loose, 0.05, 0, 0.55, 2);
	FTricks::Line(P, TEXT("Couch surfing, Full House: harder with every guest"), TEXT(""), TEXT("CouchSurfing"), FCouchAct::GuestHit, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Couch surfing, Full House: damage of a guest who flies off, in hits"), TEXT(""), TEXT("CouchSurfing"), FCouchAct::FlungHit, 0.2, 0, 20, 1);
	FTricks::Line(P, TEXT("Couch surfing, Full House: how far around him"), TEXT("m"), TEXT("CouchSurfing"), FCouchAct::FlungReach, 0.5, 1, 12, 1);
	FTricks::Line(P, TEXT("Couch surfing, Full House: they fly off at this swing"), TEXT("m/s"), TEXT("CouchSurfing"), FCouchAct::SwingAt, 1, 2, 40, 0);
});
