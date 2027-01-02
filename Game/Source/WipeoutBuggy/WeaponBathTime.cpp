#include "TripArms.h"

/**
 * Bathtub express. An old bathtub rides in front of the car and picks up everybody it meets. Once it's full, or after a while, it goes off on its own:
 * straight ahead through the crowd, and at the end it tips over with everything that's in it. The more people sit in it, the harder it lands.
 *
 * Its last trick, Bubble Bath: it leaves a trail of foam, and nobody stays on their feet on that.
 */
class FBathTimeAct : public FTripArmAct
{
	struct FTub
	{
		FShot W;
		FVector At = FVector::ZeroVector, Way = FVector::ForwardVector;
		float Yaw = 0, Speed = 0, Gone = 0, T = 0, Foam = 0, Tip = -1.f;
		bool bLoose = false;
		int32 Hits = 0;
		TArray<int32, TInlineAllocator<8>> Inside;
		FPropMemo Memo;
	};
	struct FSuds { FShot W; FVector At = FVector::ZeroVector; float T = 0; };
	/** The first one rides in front of the car. */
	TArray<FTub> Tubs;
	TArray<FSuds> Suds;
	bool bReady = false;
	float Ready = 1.f;
	static constexpr int32 SudsMost = 46;

public:
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), 6.f);
	static inline FTrickNumber ScoopHit = FTrickNumber(TEXT("ScoopHit"), 0.45f); // for those who don't fit in any more
	static inline FTrickNumber Faster = FTrickNumber(TEXT("Faster"), 24.f); // m/s more than the car
	static inline FTrickNumber EndHit = FTrickNumber(TEXT("EndHit"), 1.5f);
	static inline FTrickNumber EndEach = FTrickNumber(TEXT("EndEach"), 0.25f);
	static inline FTrickNumber EndWide = FTrickNumber(TEXT("EndWide"), 2.4f); // in widths of the tub
	static inline FTrickNumber FoamFor = FTrickNumber(TEXT("FoamFor"), 3.5f);
	static inline FTrickNumber FoamHit = FTrickNumber(TEXT("FoamHit"), 0.35f);
	static inline FTrickNumber FoamWide = FTrickNumber(TEXT("FoamWide"), 2.8f);

	virtual TArray<FName> Pieces() const override { return { "OldBathtub", "Splash" }; }
	virtual void Forget() override { Tubs.Reset(); Suds.Reset(); bReady = false; Ready = 1.f; }

	/** Time to let it go. */
	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || !bReady || Ready < 1.f) return false;
		const bool bAny = Around(CarFlat() + FVector2f(Ahead().X, Ahead().Y) * W.Reach * 0.4f, W.Reach * 0.6f) > 0;
		if (!bAny && Tubs[0].Inside.IsEmpty() && !Always()) return false;
		Launch(W);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		FShot W = Shot();
		if (IsOn() && !W.bEvolved) W = FTricks::Stronger(W);
		if (Level() == 0 || !Car()) { if (bReady) { Empty(Tubs[0], FVector::ZeroVector); Tubs.RemoveAt(0); bReady = false; } }
		else
		{
			if (!bReady) { FTub T; T.W = W; Tubs.Insert(T, 0); bReady = true; Ready = 0.f; }
			Ready = FMath::Min(Ready + Dt * 2.2f, 1.f);
			if (!Scoop(W, Dt)) return;
		}
		for (int32 i = Tubs.Num() - 1; i >= (bReady ? 1 : 0); --i) if (!Slide(i, Dt)) return;
		for (int32 i = Suds.Num() - 1; i >= 0; --i)
		{
			FSuds& S = Suds[i];
			S.T += Dt;
			if (S.T > Tuned(FoamFor)) { Suds.RemoveAtSwap(i); continue; }
			if ((GFrameCounter + i) % 4) continue; // one in four pictures is plenty for something that lies there for seconds
			TArray<int32, TInlineAllocator<64>> Ids;
			for (const FSurfer* O : Near(S.At, Tuned(FoamWide) * 100.f, S.W)) if (!O->bDead && !Crowd().InAir(*O) && Due(-O->Id, 1.1f)) Ids.Add(O->Id);
			const FShot Mine = S.W; const float Hurts = Mine.Damage * Tuned(FoamHit);
			for (const int32 Id : Ids) if (FSurfer* O = Who(Id)) { Crowd().Slip(*O, 1.1f); }
			if (!SmackThese(Ids, Hurts, Mine, [](const FSurfer&) { FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::WipeoutB; return Blow; })) return;
		}
	}

	virtual void Draw() override
	{
		for (int32 i = 0; i < Tubs.Num(); ++i)
		{
			FTub& T = Tubs[i];
			const bool bHere = bReady && i == 0;
			const float Size = SizeOf(T.W) * (bHere ? FMath::Max(Eased(Ready), 0.05f) : 1.f), Speed = bHere ? float(Car() ? Car()->GetState().Velocity.Size2D() : 0.) : T.Speed;
			const float Rock = 0.05f * FMath::Sin(Clock() * 11.f) * FMath::Min(Speed / 1500.f, 1.f);
			FQuat Turn = FPropArt::Facing(T.Yaw + 90.f) * FQuat(FVector::ForwardVector, Rock);
			float Up = 75.f * Size;
			if (T.Tip >= 0.f) { const float U = FMath::Min(T.Tip / 0.45f, 1.f); Turn = FPropArt::Facing(T.Yaw + 90.f) * FQuat(FVector::RightVector, U * 2.6f); Up += 190.f * FMath::Sin(U * PI); }
			Put("OldBathtub", FTransform(Turn, T.At + Skyward(Up), FVector(Size * (T.Tip > 0.45f ? FMath::Max(1.f - (T.Tip - 0.45f) / 0.25f, 0.05f) : 1.f))), NAME_None, 0.f, &T.Memo);
			if (bHere || T.Tip >= 0.f) continue;
			const FVector Side(-T.Way.Y, T.Way.X, 0);
			Fx().Band(Grounded(T.At - T.Way * 900., 9.f), Grounded(T.At, 9.f), Side, T.W.Radius * 2.f, Sea, 0.3f);
			FWeaponStage::Tail(Fx(), T.At + Skyward(70), T.Way, 620.f, 120.f * Size, Sea, Froth);
		}
		for (const FSuds& S : Suds)
		{
			const float In = FMath::Min(S.T / 0.2f, 1.f), Out = FMath::Clamp((Tuned(FoamFor) - S.T) / 0.5f, 0.f, 1.f);
			Fx().Disc(Grounded(S.At, 11.f), Tuned(FoamWide) * 100.f * In, Froth, 0.5f * Out, OnSlope(S.At, 0.f));
		}
	}

private:
	static float SizeOf(const FShot& W) { return 0.72f * Grown(W, 0.8f) * FMath::Clamp(W.Radius / 180.f, 0.9f, 1.4f); }

	void Launch(const FShot& W0)
	{
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		// More of them go off side by side. Only the first has anybody in it.
		const int32 Count = FMath::Clamp(W.Count, 1, 7);
		const float Speed = float(Car()->GetState().Velocity.Size2D()) + Tuned(Faster) * 100.f;
		const FTub First = Tubs[0];
		for (int32 i = 0; i < Count; ++i)
		{
			FTub T = First;
			if (i) T.Inside.Reset();
			T.W = W; T.bLoose = true; T.Speed = Speed; T.T = 0.f;
			T.Way = Ahead().RotateAngleAxis((i % 2 ? 1.f : -1.f) * 17.f * ((i + 1) / 2), FVector::UpVector);
			T.Yaw = YawAlong(T.Way);
			Tubs.Add(T);
		}
		Tubs.RemoveAt(0); bReady = false;
		Say("fan_jump", First.At, 1.f, 0.8f); Fx().Splash(First.At, 0.7f);
	}

	/** In front of the car. */
	bool Scoop(const FShot& W, float Dt)
	{
		FTub& T = Tubs[0];
		T.W = W; T.T += Dt;
		const float Front = 330.f + 60.f * SizeOf(W);
		const FVector At = CarAt() + Ahead() * Front;
		T.At = FVector(At.X, At.Y, FMath::Max(double(Floor(FVector2f(At.X, At.Y), At.Z)), CarAt().Z - 160.)); T.Yaw = YawAlong(Ahead()); T.Way = Ahead();
		Carry(T);
		if (Ready < 1.f || Car()->GetState().Velocity.Size2D() < 250.) return true;
		TArray<int32, TInlineAllocator<64>> Ids;
		for (const FSurfer* S : Near(T.At, W.Radius, W)) if (!S->bDead && S->Mood != ESurferMood::Held && Due(S->Id, 0.5f)) Ids.Add(S->Id);
		if (Ids.IsEmpty()) return true;
		const int32 Fits = FMath::RoundToInt(Tuned(Room)), Was = Life;
		const FVector Here = T.At;
		for (const int32 Id : Ids)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			if (Tubs[0].Inside.Num() < Fits && Grab(*S, 5.f, WeaponClips::BobRide<ESurferClip>())) { Tubs[0].Inside.Add(Id); Say("joyride_scoop", Here, 0.5f, Dice().FRandRange(0.95f, 1.2f)); Fx().Splash(Here + Skyward(80), 0.35f); continue; }
			Strike(*S, W.Damage * Tuned(ScoopHit), W, Away(*S, CarAt(), 650.f, 480.f, ESurferClip::Swatted));
			if (Life != Was) return false;
		}
		if (Tubs[0].Inside.Num() >= Fits) { Launch(W); CountShot(); }
		return true;
	}

	/** Everybody in the tub goes where it goes. */
	void Carry(FTub& T)
	{
		const float Size = SizeOf(T.W);
		for (int32 k = T.Inside.Num() - 1; k >= 0; --k)
		{
			FSurfer* S = Who(T.Inside[k]);
			if (!S || S->bDead || S->Mood != ESurferMood::Held) { T.Inside.RemoveAtSwap(k); continue; }
			const float A = T.Yaw + 360.f * k / FMath::Max(T.Inside.Num(), 1);
			S->Pos = T.At + Toward(A) * 62. * Size + Skyward(58.f * Size + 8.f * FMath::Sin(Clock() * 9.f + k * 2.f));
			S->Yaw = T.Yaw;
		}
	}

	void Empty(FTub& T, const FVector& Speed)
	{
		for (const int32 Id : T.Inside) if (FSurfer* S = Who(Id); S && !S->bDead && S->Mood == ESurferMood::Held) Release(*S, Speed + Toward(Dice().FRandRange(0.f, 360.f)) * 250. + Skyward(520));
		T.Inside.Reset();
	}

	bool Slide(int32 i, float Dt)
	{
		FTub& T = Tubs[i];
		T.T += Dt;
		if (T.Tip >= 0.f) { T.Tip += Dt; if (T.Tip > 0.7f) Tubs.RemoveAt(i); return true; }
		const FVector Was3 = T.At;
		const float Go = T.Speed * Dt;
		T.Gone += Go;
		T.At = Grounded(T.At + T.Way * Go);
		Carry(T);
		const FShot W = T.W; const FVector Way = T.Way, Now3 = T.At;
		if (IsOn() && (T.Foam -= Go) <= 0.f) { T.Foam = Tuned(FoamWide) * 130.f; if (Suds.Num() >= SudsMost) Suds.RemoveAt(0); FSuds S; S.W = W; S.At = Now3; Suds.Add(S); }
		if (Level() && FMath::Fmod(T.T, 0.08f) < Dt) Fx().Splash(Now3 - Way * 120., 0.3f);
		const bool bEnd = T.Gone >= W.Reach;
		const int32 Was = Life, With = T.Inside.Num();
		TArray<int32, TInlineAllocator<64>> Ids = Along2D(Was3, Now3, W.Radius, W);
		Ids.RemoveAll([&](int32 Id) { return T.Inside.Contains(Id) || !Due(Id, 0.35f); });
		if (Ids.Num()) Say("surfer_bonk", Now3, 0.8f, 1.2f);
		if (bEnd) { T.Tip = 0.f; Empty(T, Way * 500.); }
		if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow = Away(S, Was3, 420.f, 540.f, ESurferClip::WipeoutA); Blow.Kick += Way * 620.; return Blow; })) return false;
		if (!bEnd) return true;
		const float Wide = W.Radius * Tuned(EndWide);
		Say("whale_flop", Now3, 0.7f, 1.25f); Shake(Now3, 0.3f); Fx().Splash(Now3, 1.6f); Fx().Foam(Now3, 1.f); Fx().Ring(Now3, Wide, Sea, 0.4f);
		Show("Splash", "Splash_Burst", FTransform(FQuat::Identity, Now3, FVector(FMath::Clamp(Wide / 450.f, 0.6f, 2.f))), ClipSeconds("Splash", "Splash_Burst"), 0.2f);
		Smack(Now3, Wide, W.Damage * Tuned(EndHit) * (1.f + Tuned(EndEach) * With), W, [&](const FSurfer& S) { return Away(S, Now3, 700.f, 720.f, ESurferClip::WipeoutA); });
		return Life == Was;
	}
};

static TTripArm<FBathTimeAct> BathTime(TEXT("BathTime"), TEXT("Bathtubs"));

static FTripArmLines BathTimeLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Bathtub express: how many fit in"), TEXT(""), TEXT("BathTime"), FBathTimeAct::Room, 1, 0, 16, 0);
	FTricks::Line(P, TEXT("Bathtub express: damage to those who don't"), TEXT(""), TEXT("BathTime"), FBathTimeAct::ScoopHit, 0.05, 0, 3, 2);
	FTricks::Line(P, TEXT("Bathtub express: how much faster than the car it goes off"), TEXT("m/s"), TEXT("BathTime"), FBathTimeAct::Faster, 1, 5, 70, 0);
	FTricks::Line(P, TEXT("Bathtub express: damage when it tips over, in hits"), TEXT(""), TEXT("BathTime"), FBathTimeAct::EndHit, 0.1, 0, 15, 1);
	FTricks::Line(P, TEXT("Bathtub express: more with everybody in it"), TEXT(""), TEXT("BathTime"), FBathTimeAct::EndEach, 0.05, 0, 3, 2);
	FTricks::Line(P, TEXT("Bathtub express: how far it splashes, in widths"), TEXT(""), TEXT("BathTime"), FBathTimeAct::EndWide, 0.1, 0.5, 8, 1);
	FTricks::Line(P, TEXT("Bathtub express, Bubble Bath: the foam stays"), TEXT("s"), TEXT("BathTime"), FBathTimeAct::FoamFor, 0.5, 0.5, 15, 1);
	FTricks::Line(P, TEXT("Bathtub express, Bubble Bath: damage of a slip, in hits"), TEXT(""), TEXT("BathTime"), FBathTimeAct::FoamHit, 0.05, 0, 3, 2);
	FTricks::Line(P, TEXT("Bathtub express, Bubble Bath: how wide the trail is, to each side"), TEXT("m"), TEXT("BathTime"), FBathTimeAct::FoamWide, 0.2, 0.6, 8, 1);
});
