#pragma once

#include "Crowd.h"
#include "FxField.h"
#include "TunePanel.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"

class UWorld;

/**
 * The weapons and merges only Road Trip has. They are written like every other weapon (see WeaponAct.h), one file each, and their rows are in data/trip_arms.csv and its sisters
 * instead of the usual tables, so that rounds and races never meet them. FGameData::bTripArms puts both together while a trip is on.
 *
 * What they show comes from models the game has had before, so their parts have no places of their own on the cars. They borrow one from a weapon that isn't on the car right now.
 */
struct FTripArms
{
	/** Their pages of the F1 menu only show in a trip: this one has their numbers, "Road Trip weapons" gives them. */
	static bool Shown(UWorld* World);
	static inline const TCHAR* const Page = TEXT("Survival weapon numbers");
	static TArray<const TCHAR*>& Names() { static TArray<const TCHAR*> List; return List; }
	static bool Is(FName Weapon);
};

/** A maker for lines on that page. */
struct FTripArmLines : FTunePageMaker { FTripArmLines(TFunction<void(FTunePage&, UTunePanel&)> InFill) : FTunePageMaker(FTripArms::Page, 47, MoveTemp(InFill), FTripArms::Shown) {} };

class FTripArmAct : public FMergeAct
{
public:
	virtual void Clear() override { FMergeAct::Clear(); ++Life; Rested.Reset(); Forget(); }

protected:
	/** A new trip: drop everything that flies, rolls or waits. */
	virtual void Forget() = 0;
	/** Goes up with every Clear(). A hit can end the round, so compare it after hitting somebody. */
	int32 Life = 0;
	/** How much an effect shows at this level, already in most helpers. */
	static float Share() { return FMath::Min(FWeaponShow::Share, 1.f); }

	// ---- hitting
	/** A boss is so wide that it's enough to touch the side of him. Everybody else counts from the middle. */
	static constexpr float BossBody = 320.f;
	static float BodyOf(const FSurfer& S) { return S.Info->bBoss ? FMath::Min(130.f * S.Size, BossBody) : 0.f; }
	/** Where somebody will be, also when they are after the car. */
	FVector Meet(const FSurfer& S, float Seconds) const
	{
		if (S.Mood != ESurferMood::Chase || Now() < S.StopUntil) return Lead(S, Seconds);
		const FVector To = (CarAt() - S.Pos).GetSafeNormal2D();
		const double Far = FMath::Min(S.Info->Speed * (1.f - S.Slowed(Now())) * 100. * Seconds, FMath::Max(FVector::Dist2D(CarAt(), S.Pos) - 250., 0.));
		return Grounded(S.Pos + To * Far);
	}
	/** Everybody around a place, each with a blow of their own. False if that ended the round. */
	bool Smack(const FVector& At, float Wide, float Damage, const FShot& W, TFunctionRef<FBlow(const FSurfer&)> How, int32 Not = 0, int32* Hits = nullptr)
	{
		TArray<int32, TInlineAllocator<64>> Ids;
		for (const FSurfer* S : Near(At, Wide + BossBody, W)) if (!S->bDead && S->Id != Not && FVector::Dist2D(S->Pos, At) <= Wide + BodyOf(*S)) Ids.Add(S->Id);
		return SmackThese(Ids, Damage, W, How, Hits);
	}
	bool SmackThese(TConstArrayView<int32> Ids, float Damage, const FShot& W, TFunctionRef<FBlow(const FSurfer&)> How, int32* Hits = nullptr)
	{
		const int32 Was = Life;
		for (const int32 Id : Ids)
		{
			FSurfer* S = Who(Id);
			if (!S || S->bDead) continue;
			if (Hits) ++*Hits;
			Strike(*S, Damage, W, How(*S));
			if (Life != Was) return false;
		}
		return true;
	}
	/** Away from a place and up. */
	FBlow Away(const FSurfer& S, const FVector& From, float Out, float Up, ESurferClip End = ESurferClip::Blasted) const
	{
		FBlow Blow; Blow.End = End; Blow.Kick = (S.Pos - From).GetSafeNormal2D() * Out + Skyward(Up * Dice().FRandRange(0.85f, 1.2f));
		return Blow;
	}
	/** For what touches people all the time: true if this one is due again, and then the rest starts. */
	bool Due(int32 Id, float Seconds)
	{
		double& Until = Rested.FindOrAdd(Id);
		if (Now() < Until && Until - Now() < 60.) return false;
		Until = Now() + Seconds;
		if (Rested.Num() > 900) for (auto It = Rested.CreateIterator(); It; ++It) if (It.Value() < Now()) It.RemoveCurrent();
		return true;
	}
	/** Everybody along a line on the ground. */
	TArray<int32, TInlineAllocator<64>> Along2D(const FVector& From, const FVector& To, float Wide, const FShot& W) const
	{
		TArray<int32, TInlineAllocator<64>> Out;
		const FVector Mid = (From + To) * 0.5;
		const float Half = float(FVector::Dist2D(From, To)) * 0.5f + Wide + BossBody;
		for (const FSurfer* S : Near(FVector2f(Mid.X, Mid.Y), Half, W))
		{
			if (S->bDead) continue;
			const FVector P = FMath::ClosestPointOnSegment(FVector(S->Pos.X, S->Pos.Y, 0), FVector(From.X, From.Y, 0), FVector(To.X, To.Y, 0));
			const double U = FMath::Clamp(FVector::Dist2D(From, P) / FMath::Max(FVector::Dist2D(From, To), 1.), 0., 1.);
			if (FVector::Dist2D(P, FVector(S->Pos.X, S->Pos.Y, 0)) <= Wide + BodyOf(*S) && FMath::Abs(FMath::Lerp(From.Z, To.Z, U) - S->Pos.Z) < (Crowd().InAir(*S) ? 900. : 450.)) Out.Add(S->Id);
		}
		return Out;
	}
	/** Whether the camera looks there. What happens behind it is half as much fun, so these weapons rather pick somebody you see. */
	bool InView(const FVector& At) const
	{
		const FTransform Cam = Car()->CameraPlace();
		const FVector To = At - Cam.GetLocation();
		const double Ahead2 = To | Cam.GetRotation().GetForwardVector();
		return Ahead2 > 1100. && FMath::Abs(To | Cam.GetRotation().GetRightVector()) < Ahead2 * 0.5 && Ahead2 < 5500.;
	}
	/** Those in view, if there are a few. Otherwise everybody, so nobody is safe behind the car. NearBy leaves out what's right at the lens. */
	TArray<FSurfer*> Seen(const TArray<FSurfer*>& All, float NearBy = 1100.f) const
	{
		const FVector Lens = Car()->CameraPlace().GetLocation();
		TArray<FSurfer*> Out;
		for (FSurfer* S : All) if (!S->bDead && InView(S->Pos) && FVector::DistSquared2D(S->Pos, Lens) > FMath::Square(double(NearBy))) Out.Add(S);
		return Out.Num() >= 4 ? Out : All;
	}
	/** The toughest in reach, a boss first. Taken says who doesn't count. */
	FSurfer* Toughest(const FVector2f& At, float Range, const FShot& W, TFunctionRef<bool(const FSurfer&)> Taken) const
	{
		FSurfer* Best = nullptr; float Most = -1.f;
		for (FSurfer* S : Near(At, Range, W))
		{
			if (S->bDead || Taken(*S)) continue;
			const float Worth = S->Health * (S->Info->bBoss ? 100.f : 1.f) * (InView(S->Pos) ? 12.f : 1.f) * (1.f + 0.2f * Dice().FRand());
			if (Worth > Most) { Most = Worth; Best = S; }
		}
		return Best;
	}
	/** Out of a few tries the place with the most people around it. */
	FVector Thickest(float Range, float Wide, const FShot& W, int32 Tries = 10, float Soon = 0.f) const
	{
		FSurfer* S = Choose(Seen(Near(CarFlat(), Range, W), 1000.f + Wide), Tries, [this, Wide](const FSurfer& O) { return float(Around(O.Flat(), Wide)) + (O.Info->bBoss ? 12.f : 0.f); });
		return S ? Meet(*S, Soon) : FVector::ZeroVector;
	}

	/** Something big comes down or goes off. False if that ended the round. */
	bool Blast(const FVector& At, float Wide, float Damage, const FShot& W, const FLinearColor& Color, float Out = 720.f, float Up = 680.f)
	{
		Fx().Ring(At, Wide, Color, 0.4f); Fx().Burst(At + Skyward(70), 10, 1.f, Color, Froth, 0.3f); Fx().Foam(At, FMath::Clamp(Wide / 500.f, 0.5f, 1.4f));
		return Smack(At, Wide, Damage, W, [&](const FSurfer& S) { return Away(S, At, Out, Up); });
	}
	/** Everybody around slides a bit closer. For things that suck, every few tenths of a second. */
	void Tug(const FVector& At, float Wide, float Metres, const FShot& W)
	{
		for (FSurfer* S : Near(At, Wide, W))
		{
			const FVector D = At - S->Pos;
			if (S->bDead || TooHeavy(*S) || Crowd().InAir(*S) || S->Mood == ESurferMood::Held || D.SizeSquared2D() < FMath::Square(160.)) continue;
			Crowd().Push(*S, FMath::Min(Metres, float(D.Size2D()) / 100.f - 1.f), FVector2f(float(D.GetSafeNormal2D().X), float(D.GetSafeNormal2D().Y)));
		}
	}
	/** True every so many seconds. */
	static bool Every(float& Left, float Dt, float Seconds) { if ((Left -= Dt) > 0.f) return false; Left += FMath::Max(Seconds, 0.02f); return true; }

	// ---- showing
	FVector Grounded(const FVector& At, float Up = 0.f) const { return FVector(At.X, At.Y, Floor(FVector2f(At.X, At.Y), At.Z) + Up); }
	static FVector Arc(const FVector& From, const FVector& To, float U, float High) { return FMath::Lerp(From, To, double(U)) + Skyward(High * 4.f * U * (1.f - U)); }
	/** Small at level 1 and never too small to see. */
	static float Grown(const FShot& W, float Small = 0.7f) { return FMath::Lerp(Small, 1.f, FMath::Clamp(W.Look, 0.f, 1.f)) * FMath::Max(W.Look, 1.f); }
	/** A rope or a cord that sags between two points and lies on the ground where it touches it. */
	void Rope(const FVector& From, const FVector& To, float Sag, float Width, const FLinearColor& Color, int32 Parts, float Curl = 0.f, float Glow = 0.1f) const
	{
		const FVector Side = FVector::CrossProduct((To - From).GetSafeNormal(), FVector::UpVector);
		FVector Was = From;
		for (int32 i = 1; i <= Parts; ++i)
		{
			const float U = float(i) / Parts;
			FVector P = FMath::Lerp(From, To, double(U)) - Skyward(Sag * 4.f * U * (1.f - U));
			if (Curl > 0.f && i < Parts) P += (i % 2 ? Side : -Side) * Curl + Skyward(i % 4 < 2 ? Curl : -Curl);
			P.Z = FMath::Max(P.Z, double(Floor(FVector2f(P.X, P.Y), P.Z)) + 12.);
			Fx().Beam(Was, P, Width, Color, Glow);
			Was = P;
		}
	}

	// ---- the part on the car
	/** A place on the car nobody else has right now, looking ahead. */
	FTransform Seat() const;
	/** The model itself, small, on that place. Size is for level 5. */
	void OnCar(FName Piece, float Size, float Up, FPropMemo& Memo, FName Clip = NAME_None, float Time = 0.f, float Turn = 0.f) const
	{
		if (!PartShown()) return;
		Put(Piece, FTransform(FRotator(0, Turn, 0), Skyward(Up) * Size, FVector(Size * PartScale())) * Seat(), Clip, Time, &Memo);
	}

private:
	TMap<int32, double> Rested;
};

/** Registers one, like TWeaponAct. */
template <class T> class TTripArm : public TWeaponAct<T>
{
public:
	TTripArm(const TCHAR* InWeapon, const TCHAR* InMany) : TWeaponAct<T>(InWeapon, InMany) { FTripArms::Names().Add(InWeapon); }
};
