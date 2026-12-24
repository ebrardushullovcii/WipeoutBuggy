#pragma once

#include "FxField.h"
#include "WeaponDriversView.h"
#include "WeaponStage.h"
#include "WeaponTrick.h"

/** One number from data/rules.csv. The F1 menu wins over it, and the whale as she was on 23 December wins over both. */
struct FWhaleNumber
{
	FWhaleNumber(const TCHAR* InRule, float InBefore) : Rule(InRule), Before(InBefore) {}
	const TCHAR* Rule;
	const float Before;
	/** From the F1 menu. Below 0 is what the table says. */
	float Mine = -1.f;
	float Usual() const { return FGameData::Get().Rule(Rule); }
	float Now() const { return AArsenal::WhaleVersion == 2 ? Before : Mine >= 0.f ? Mine : Usual(); }
};

/**
 * What the whale drop and its mini evolution share: how big a whale is, where she aims, her ring and shadow, and the belly flop.
 *
 * She jumps out of one whirlpool, flies over the crowd and dives into another. Where she lands, she does her damage and pushes everybody around away. Nothing stays on the ground.
 * She waits until there is a place beside the car's way, see FDriversView, and fades when she'd still hide the road. The two older ways, where she falls and stays for a bow, are in F1.
 *
 * Two circles count. Whoever is under her belly gets all the damage and goes flat. Around it, out to the ring, the splash only throws people and does a small part of the damage.
 * One shot has one big whale. Every other one, from level 5 or More at once, is a calf: smaller and lighter, so more whales never cover the whole road.
 */
class FBellyFlopAct : public FTrickAct
{
public:
	static inline FWhaleNumber Belly = FWhaleNumber(TEXT("WhaleBelly"), 0.72f), Edge = FWhaleNumber(TEXT("WhaleEdgeDamage"), 1.f), CalfSize = FWhaleNumber(TEXT("WhaleCalfSize"), 1.f), CalfDamage = FWhaleNumber(TEXT("WhaleCalfDamage"), 1.f), PushMetres = FWhaleNumber(TEXT("WhalePushMetres"), 0.f);
	/** From the F1 menu: one jumps beside the car right now. */
	static inline bool bJumpNow = false;

	static bool Jumps() { return AArsenal::WhaleVersion == 0; }

protected:
	/** One jump. T is her own clock: the whirlpools open at 0, she comes out at ComesOut, lands at Lands, and everything is gone at GoneAt. */
	struct FLeap
	{
		FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0;
		float T = 0, Seen = 1;
		bool bCalf = false, bSeen = true, bStays = false, bOut = false, bLanded = false;
		FPropMemo Memo, Hole[2];
	};
	TArray<FLeap> Leaps;
	static constexpr float ComesOut = 0.75f, FlyTime = 1.25f, Lands = ComesOut + FlyTime, DiveTime = 0.4f, GoneAt = Lands + 0.95f;
	static constexpr int32 MostLeaps = 3;
	/** The middle of her body at size 1, and a ball around it, in cm. */
	static constexpr float BodyMiddle = 350.f, BodyGirth = 560.f;

	/** For the mini evolution: she lands on her belly instead of diving, and this is called right after. */
	virtual void Stays(const FLeap& L) {}

	static float Hole(const FShot& W) { return 860.f * BodySize(W); }
	static float High(const FShot& W) { return 450.f + 650.f * BodySize(W); }

	/** Finds the group that can take the most, among those where she'd be out of the driver's way. False: nobody there right now, so she waits. */
	bool Jump(const FShot& W, bool bCalf, float Wait, int32 Tries, bool bStays = false)
	{
		if (!Car()) return false;
		const FDriversView View(*Car());
		const float Size = BodySize(W);
		FLeap Best; float Top = 0.f;
		const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), Tries, [&](const FSurfer& O)
		{
			const FVector To = Lead(O, Lands + Wait);
			// Lying down she needs more room than diving in.
			if (View.Room(To, bStays ? 900. * Size : Hole(W)) < 150.) return -1.f;
			float Sum = 0.f;
			for (const FSurfer* V : Near(O.Pos, W.Radius, W)) Sum += V->Health;
			// To the side is best. Behind the car nobody sees her.
			const double Back = View.Behind(To);
			Sum *= Back > 0.7 ? 0.35f : Back < 0.03 ? 0.7f : 1.f;
			if (Sum <= Top) return -1.f;
			FVector From = FVector::ZeroVector;
			if (!ComesFrom(View, To, Size, Hole(W), From)) return -1.f;
			Top = Sum;
			Best.From = From; Best.To = To; Best.Target = O.Id;
			return Sum;
		});
		if (!S || Top <= 0.f) return false;
		int32 Many = 0;
		for (const FLeap& L : Leaps) Many += L.bSeen && !(L.bStays && L.bLanded);
		Best.W = W; Best.T = -Wait; Best.bCalf = bCalf; Best.bStays = bStays;
		Best.bSeen = bStays || Many < MostLeaps; // more than three still do their damage, but nobody could make them out
		Leaps.Add(MoveTemp(Best));
		return true;
	}

	/** Where she comes up: a jump away from there, seen from the side if possible, and never over the car's way. */
	bool ComesFrom(const FDriversView& View, const FVector& To, float Size, float Big, FVector& From) const
	{
		const double Far = 1000. + 900. * Size;
		const FVector Look = (To - View.Eye).GetSafeNormal2D();
		double Top = -1.;
		for (int32 k = 0; k < 12; ++k)
		{
			const FVector Way = Toward(k * 30.f);
			FVector P = To - Way * Far;
			P.Z = Floor(FVector2f(P.X, P.Y), To.Z);
			if (FMath::Abs(P.Z - To.Z) > 400.) continue;
			if (View.Room(P, Big) < 100. || View.Room((P + To) * 0.5, BodyGirth * Size) < 100.) continue;
			const double Score = 1. - FMath::Abs(Way | Look) - 0.6 * View.Behind(P);
			if (Score + 1. > Top) { Top = Score + 1.; From = P; }
		}
		return Top >= 0.;
	}

	/** The middle of her body. U is 0 when she comes out and 1 when she lands. Before and after that she is under water. */
	static FVector Arc(const FLeap& L, float U, FVector* Speed = nullptr)
	{
		const double H = 4. * High(L.W);
		if (Speed) *Speed = (L.To - L.From) + Skyward(float(H * (1. - 2. * U)));
		return FMath::Lerp(L.From, L.To, double(U)) + Skyward(float(H * U * (1. - U)));
	}

	/** bTry: this one listens to the F1 menu. The weapon and its evolution both have whales. */
	void MoveLeaps(float Dt, bool bTry)
	{
		if (bJumpNow && bTry && Car())
		{
			bJumpNow = false;
			FLeap L; L.W = Shot();
			const FVector Side(-Ahead().Y, Ahead().X, 0);
			L.To = CarAt() + Ahead() * 3000. + Side * 1500.; L.From = L.To + Ahead() * (1000. + 900. * BodySize(L.W));
			for (FVector* P : { &L.From, &L.To }) P->Z = Floor(FVector2f(P->X, P->Y), CarAt().Z);
			Leaps.Add(MoveTemp(L));
		}
		if (Leaps.IsEmpty() || !Car()) return;
		const FDriversView View(*Car());
		for (int32 k = 0; k < Leaps.Num(); ++k)
		{
			FLeap& L = Leaps[k];
			L.T += Dt;
			// The driver may still turn her way. Until she comes out both whirlpools slide aside, after that only the one she lands in.
			if (L.T < ComesOut) Dodge(View, L.From, Hole(L.W), 1500.f * Dt);
			if (L.T < Lands - 0.3f) Dodge(View, L.To, Hole(L.W), (L.T < ComesOut ? 1500.f : 700.f) * Dt);
			const float U = (L.T - ComesOut) / FlyTime;
			View.Soften(L.Seen, Arc(L, FMath::Clamp(U, 0.f, 1.f)), BodyGirth * BodySize(L.W), Dt);
			if (L.T >= ComesOut && !L.bOut)
			{
				L.bOut = true;
				if (L.bSeen) { Say("WhaleFall", L.From, L.bCalf ? 0.5f : 0.8f, L.bCalf ? 1.35f : 1.1f); Fx().Splash(L.From, 1.6f * FMath::Clamp(BodySize(L.W), 0.3f, 1.f)); }
			}
			if (L.T < Lands || L.bLanded) continue;
			L.bLanded = true;
			const FLeap Now2 = L; // a hit can end the round and clear the list
			Dive(Now2);
			if (Now2.bStays) Stays(Now2);
			if (!Leaps.IsValidIndex(k)) return;
		}
		Leaps.RemoveAll([](const FLeap& L) { return L.T > (L.bStays ? Lands + 0.55f : GoneAt); });
	}

	void DrawLeaps()
	{
		for (FLeap& L : Leaps)
		{
			if (!L.bSeen || L.T < 0.f) continue;
			// Where she'll land opens first, and wider than where she comes from.
			const float Shut = 1.f - Eased((L.T - Lands - (L.bStays ? 0.f : 0.35f)) / 0.5f);
			Pool(L.To, Hole(L.W) * Eased(L.T / 0.35f) * Shut, &L.Hole[0]);
			Pool(L.From, Hole(L.W) * 0.85f * Eased((L.T - 0.2f) / 0.35f) * (1.f - Eased((L.T - ComesOut - 0.5f) / 0.5f)), &L.Hole[1]);
			// Light over the place where she comes down, because she jumps beside the road, where nobody looks.
			if (!L.bLanded) FWeaponStage::Ray(Fx(), L.To, L.To + Skyward(1.6f * High(L.W)), Hole(L.W) * 1.2f * Eased(L.T / 0.5f), Sea, 0.16f * L.Seen);
			const float U = (L.T - ComesOut) / FlyTime;
			if (U < -DiveTime / FlyTime || U > 1.f + DiveTime / FlyTime || (L.bStays && L.bLanded)) continue;
			FVector Speed = FVector::ZeroVector;
			const FVector Mid = Arc(L, U, &Speed);
			// Nose first all the way. Only for a nap she lies flat in time.
			const float Tip = float(FMath::RadiansToDegrees(FMath::Atan2(Speed.Z, Speed.Size2D()))) * (L.bStays ? 1.f - Eased((U - 0.55f) / 0.4f) : 1.f);
			const FQuat Turn = FQuat(FRotator(Tip, YawAlong(L.To - L.From), 0)) * FPropArt::Facing(0.f);
			const float Size = BodySize(L.W);
			// At the end her belly is on the ground, not her middle.
			const float Lift = L.bStays ? BodyMiddle * Size * Eased((U - 0.55f) / 0.4f) : 0.f;
			Put("Whale", FTransform(Turn, Mid + Skyward(Lift) - Turn.RotateVector(Skyward(BodyMiddle * Size)), FVector(Size)), "Whale_Fall_Loop", Clock(), &L.Memo, L.Seen);
		}
	}

	/** A whirlpool of this radius. Until its model is imported, the round drain stands in. */
	void Pool(const FVector& At, float Radius, FPropMemo* Memo, float Fade = 1.f) const
	{
		if (Radius < 20.f) return;
		const FTransform Place(OnSlope(At, 0.f), At + Skyward(12), FVector(Radius / 100.f));
		if (Arms->Art().Has("Whale_Pool")) Put("Whale_Pool", Place, "Pool_Spin_Loop", Clock(), Memo, Fade);
		else Fx().Disc(At + Skyward(14), Radius, Sea, 0.7f);
	}

	/** Away from the car's way, as far as it can get in this time. */
	void Dodge(const FDriversView& View, FVector& P, float Big, float Step) const
	{
		FVector Closest = P;
		const double Room = View.Room(P, Big, &Closest);
		if (Room >= 100.) return;
		FVector Off = (P - Closest).GetSafeNormal2D();
		if (Off.IsNearlyZero()) Off = FVector(-View.Way.Y, View.Way.X, 0);
		const FVector To = P + Off * FMath::Min(double(Step), 100. - Room);
		const float Z = Floor(FVector2f(To.X, To.Y), P.Z);
		if (FMath::Abs(Z - P.Z) < 250.f) P = FVector(To.X, To.Y, Z);
	}

	/** She's back in the water. Under her they take it all, around her they mostly get pushed. */
	void Dive(const FLeap& L)
	{
		const float Metres = FMath::Max(PushMetres.Now(), 0.f), Wide = L.W.Radius * 1.5f;
		for (FSurfer* S : Near(L.To, Wide, L.W))
		{
			const FVector Off = (S->Pos - L.To).GetSafeNormal2D();
			const double D = FVector::Dist2D(S->Pos, L.To);
			if (D < L.W.Radius)
			{
				FBlow Blow; Blow.End = ESurferClip::Blasted;
				Blow.Kick = Off * 1300. + Skyward(Dice().FRandRange(900.f, 1500.f));
				Strike(*S, L.W.Damage * (D < L.W.Radius * Belly.Now() ? 1.f : Edge.Now()), L.W, Blow);
			}
			// Whoever still stands slides away, the ones farther out less.
			if (!S->bDead) Crowd().Push(*S, Metres * float(1. - 0.6 * D / Wide), FVector2f(float(Off.X), float(Off.Y)), INDEX_NONE, true);
		}
		if (L.bSeen)
		{
			const float Size = BodySize(L.W), Wet = FMath::Clamp(Size, 0.3f, 1.f);
			Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(YawAlong(L.To - L.From)), L.To, FVector(Size * 0.8f)), 1.f, 0.2f);
			Fx().Splash(L.To, 2.2f * Wet);
			Fx().Ring(L.To, Wide, Froth, 0.45f);
		}
		Say("WhaleFlop", L.To, L.bCalf ? 0.6f : 0.9f, L.bCalf ? 1.35f : 1.05f);
		Shake(L.To, L.bCalf ? 0.25f : 0.6f);
	}

	/** The shot of one whale out of several. The first is the big one. */
	static FShot OneOf(const FShot& W, int32 i)
	{
		FShot One = W;
		if (i > 0) { One.Radius *= CalfSize.Now(); One.Damage *= CalfDamage.Now(); }
		return One;
	}

	/** 1 is the whale from the pictures, 16.1 m from flipper to flipper. */
	static float BodySize(const FShot& W) { return W.Radius / 800.f * W.Look; }

	/** Her taste: the group that can take the most, so the big ones first. The mortar counts heads. */
	const FSurfer* Heaviest(const FShot& W, int32 Tries) const
	{
		return Choose(Near(CarFlat(), W.Reach, W), Tries, [&](const FSurfer& O)
		{
			float Sum = 0.f;
			for (const FSurfer* V : Near(O.Pos, W.Radius, W)) Sum += V->Health;
			return Sum;
		});
	}

	/** Before she lands: the ring is as big as the splash, the shadow as big as she is. T is her own clock, and she lands at 1. */
	void Marks(const FShot& W, const FVector& To, float Yaw, float T) const
	{
		if (T >= 1.f || T <= -0.3f) return;
		const float Area = W.Radius / 800.f;
		Put("Warning_Ring", FTransform(OnSlope(To, 0.f) * FQuat(FVector::UpVector, Clock() * 0.6f), To + Skyward(22), FVector(Area)), NAME_None, 0.f, nullptr, FMath::Clamp((T + 0.3f) * 6.f, 0.f, 1.f));
		Put("Whale_Shadow", FTransform(OnSlope(To, Yaw), To + Skyward(18), FVector((AArsenal::WhaleVersion == 2 ? Area : BodySize(W)) * FMath::Lerp(0.2f, 1.f, FMath::Clamp(T, 0.f, 1.f)))));
	}

	/** She lands. W, To and Yaw have to be copies, because a hit can end the round and clear the list they came from. */
	void Flop(const FShot W, const FVector To, float Yaw, bool bSeen, bool bCalf)
	{
		for (FSurfer* S : Near(To, W.Radius, W))
		{
			const bool bUnder = FVector::Dist2D(S->Pos, To) < W.Radius * Belly.Now();
			FBlow Blow;
			if (bUnder) Blow.bFlat = true;
			else { Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - To).GetSafeNormal2D() * 900. + Skyward(Dice().FRandRange(900.f, 1400.f)); }
			Strike(*S, W.Damage * (bUnder ? 1.f : Edge.Now()), W, Blow);
		}
		const float Area = W.Radius / 800.f;
		if (bSeen)
		{
			// A small whale makes a small splash.
			Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(Yaw), To, FVector(Area * FMath::Lerp(0.35f, 1.f, FMath::Min(W.Look, 1.f)))), 1.2f, 0.2f);
			Show("Whale_Puddle", NAME_None, FTransform(OnSlope(To, Yaw), To + Skyward(14), FVector(AArsenal::WhaleVersion == 2 ? Area : BodySize(W))), 7.f, 1.5f);
			const float Wet = AArsenal::WhaleVersion == 2 ? 1.f : FMath::Clamp(Area, 0.4f, 1.f);
			Fx().Splash(To, 2.6f * Wet); Fx().Splash(To, 2.2f * Wet);
			Fx().Ring(To, W.Radius * 1.25f, Froth, 0.5f);
		}
		const bool bLight = bCalf && AArsenal::WhaleVersion != 2;
		Say("WhaleFlop", To, bLight ? 0.7f : 1.f, bLight ? 1.3f : 1.f);
		Shake(To, bLight ? 0.4f : 0.95f);
	}
};
