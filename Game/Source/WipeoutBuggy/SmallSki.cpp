#include "SmallProgress.h"
// The ski valley's small surprises. Soup to Go so far, Loose Change follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "FxField.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

using namespace SmallTools;

namespace SkiFacts
{
	static const FLinearColor Coat(0.55f, 0.32f, 0.14f), White(0.95f, 0.93f, 0.9f), Ear(0.3f, 0.17f, 0.08f), Nose(0.05f, 0.04f, 0.04f), Red(0.9f, 0.1f, 0.08f), Wood(0.6f, 0.4f, 0.2f), Soup(1.f, 0.45f, 0.1f), Steam(1.f, 1.f, 1.f);
}

// ---------------------------------------------------------------- Soup to Go

/** The valley's rescue dog skis past with a mug of soup that was meant for you, and he's already at it. Pull alongside before the mug is empty, and what is left is yours. */
class FSoupToGo : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Ski"; }
	virtual const TCHAR* Title() const override { return TEXT("Soup to Go"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("SoupSkier", "Soup_Idle") && Art.Has("SoupSkier", "Soup_Serve"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("SoupSkier"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car) return false;
		// He skis down the road that is closest to the car, the way the car is looking, so he comes by in front of it.
		const TArray<FRoad>& Roads = Game.Map().Roads;
		const FVector2f From = Flat(Car->GetActorLocation());
		float Best = 1e12f, Here = 0.f;
		Road = INDEX_NONE;
		for (int32 r = 0; r < FMath::Min(Game.RoadsOpen(), Roads.Num()); ++r)
		{
			if (Roads[r].Length() < 80.f) continue;
			const float Mine = Roads[r].Closest(From), Gap = FVector2f::DistSquared(Roads[r].At(Mine), From);
			if (Gap < Best) { Best = Gap; Road = r; Here = Mine; }
		}
		// From farther away nobody would get to him in time.
		if (Road == INDEX_NONE || (!bForced && Best > FMath::Square(6000.f))) return false;
		const FRoad& R = Roads[Road];
		const FVector Drive = Car->GetState().Velocity;
		const FVector2f Looks = Flat(Drive.SizeSquared2D() > FMath::Square(300.) ? Drive : Car->GetActorForwardVector()).GetSafeNormal();
		Heading = (Looks | R.Forward(Here)) >= 0.f ? 1.f : -1.f;
		const float Lead = FMath::Max(Num(TEXT("SoupLeadMetres")), 8.f);
		// Where the road ends in that direction, he comes from the other side.
		if (Here + Heading * Lead < Near || Here + Heading * Lead > R.Length() - Far) Heading = -Heading;
		Along = FMath::Clamp(Here + Heading * Lead, Near, R.Length() - Far);
		Side = Luck(Game).FRand() < 0.5f ? -260.f : 260.f;
		Age = Since = Puffed = Slurped = 0.f; State = EState::Skis;
		At = Put(Game, R.At(Along, Side), (float)Car->GetActorLocation().Z + 800.f);
		Yaw = SmallNew::YawOf(R.Forward(Along) * Heading);
		Runs(Game, At);
		Game.Noise("SoupBark", At);
		Shout(Game, TEXT("SOUP TO GO!"), TEXT("Catch the dog before he finishes it"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		if (Game.Map().Roads.IsEmpty()) return false;
		int32 Phase = int32(State);
		K(TEXT("phase"), Phase, 0, int32(EState::Empty)); K(TEXT("road"), Road, 0, Game.Map().Roads.Num() - 1);
		K(TEXT("along"), Along, 0.f, Game.Map().Roads[Road].Length());
		K(TEXT("heading"), Heading, -1.f, 1.f); K(TEXT("side"), Side, -5000.f, 5000.f);
		K(TEXT("age"), Age); K(TEXT("since"), Since); K(TEXT("left"), Left, 0.f, 1.f);
		K(TEXT("at"), At); K(TEXT("yaw"), Yaw); K(TEXT("puffed"), Puffed); K(TEXT("slurped"), Slurped);
		if (K.Reads()) { State = EState(Phase); Runs(Game, At); }
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		const TArray<FRoad>& Roads = Game.Map().Roads;
		if (!Roads.IsValidIndex(Road)) return false;
		const FRoad& R = Roads[Road];
		Age += Dt; Since += Dt;
		// With the soup gone he has no reason to dawdle. With the mug gone he has no reason to hurry.
		const float Pace = Num(TEXT("SoupDogSpeed")) * (State == EState::Skis ? 1.f : State == EState::Empty ? 1.5f : 0.5f);
		Along += Heading * Pace * Dt;
		// At the end of the road he turns round and comes back, right into your arms.
		if (Along < Near) { Along = Near; Heading = 1.f; }
		if (Along > R.Length() - Far) { Along = R.Length() - Far; Heading = -1.f; }
		const FVector Was = At;
		At = Put(Game, R.At(Along, Side + 110.f * FMath::Sin(Age * 1.4f)), (float)At.Z + 300.f);
		Place = At;
		if (const FVector Moved = At - Was; Moved.SizeSquared2D() > 1.) Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, (float)Moved.Rotation().Yaw), -360.f * Dt, 360.f * Dt);
		if (State != EState::Skis) return Since < Leaves;

		const float Long = FMath::Max(Num(TEXT("SoupSeconds")), 2.f);
		Left = FMath::Clamp(1.f - Age / Long, 0.f, 1.f);
		if ((Slurped -= Dt) <= 0.f) { Slurped = 2.4f; Game.Noise("SoupSlurp", At, 0.8f); }
		if ((Puffed -= Dt) <= 0.f) { Puffed = 0.3f; Game.Fx()->Puff(Mug() + FVector(0, 0, 60), 45.f, SkiFacts::Steam, 0.7f, 0.35f, 0.1f, FVector(0, 0, 160)); }
		if (SmallNew::CarWithin(Game, At, Num(TEXT("SoupReachMetres")) * 100.f))
		{
			const float Share = FMath::Clamp(Num(TEXT("SoupHeal")), 0.f, 1.f);
			Game.HealCar(Share * Game.CarMax());
			Go(EState::Hands);
			Game.Noise("SoupGot", At);
			Game.Fx()->Burst(Mug(), 14, 0.8f, SkiFacts::Soup, SkiFacts::White, 0.6f);
			Shout(Game, TEXT("STILL WARM!"), FString::Printf(TEXT("+%d%% health"), FMath::RoundToInt(Share * 100.f)));
		}
		else if (Age >= Long) { Go(EState::Empty); Game.Noise("SoupGone", At); }
		return true;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		// He comes out of the snow at the start, and is gone in a cloud of it at the end.
		const float Grown = Smooth(Age / 0.4f) * (State == EState::Skis ? 1.f : Smooth(1.f - (Since - (Leaves - 0.5f)) / 0.5f));
		if (Grown <= 0.01f) return;
		// He leans into his turns a little.
		const double Lean = 0.07 * FMath::Sin(Age * 1.4f);
		if (!bPlain)
		{
			// The model, as art/small-surprises/new-maps/soup-to-go says: he stands between his skis at snow height. Its last clip is the last slurp, with or without you.
			Art.Put("SoupSkier", FTransform(FPropArt::Facing(Yaw) * FQuat(FVector::RightVector, Lean), At, FVector(Grown)), State == EState::Skis ? "Soup_Idle" : "Soup_Serve", State == EState::Skis ? Age : Since, &Memo);
			return;
		}
		if (!Toys) return;
		const float Size = 1.7f * Grown;
		const FSmallFigure Dog(*Toys, At, SmallNew::Facing(Yaw) * FQuat(FVector::ForwardVector, Lean), Size);
		for (const float Y : { -24.f, 24.f }) Dog.Part(ESmallShape::Cube, FVector(15, Y, 4), FVector(190, 16, 6), SkiFacts::Red);
		Dog.Part(ESmallShape::Ball, FVector(0, 0, 58), FVector(125, 72, 78), SkiFacts::Coat);
		Dog.Part(ESmallShape::Ball, FVector(34, 0, 52), FVector(56, 58, 62), SkiFacts::White);
		Dog.Part(ESmallShape::Ball, FVector(56, 0, 108), FVector(62, 60, 60), SkiFacts::Coat);
		Dog.Part(ESmallShape::Ball, FVector(86, 0, 99), FVector(40, 34, 30), SkiFacts::White);
		Dog.Part(ESmallShape::Ball, FVector(105, 0, 103), FVector(13.), SkiFacts::Nose);
		// The ears fly behind him.
		for (const float Y : { -1.f, 1.f }) Dog.Part(ESmallShape::Cube, FVector(40, 32 * Y, 104), FVector(12, 10, 42), SkiFacts::Ear, FQuat(FVector::RightVector, -0.7 - 0.25 * FMath::Sin(Age * 11.f + Y)));
		Dog.Part(ESmallShape::Cylinder, FVector(52, 0, 142), FVector(46, 46, 18), SkiFacts::Red);
		Dog.Part(ESmallShape::Cylinder, FVector(60, 0, 68), FVector(24, 24, 32), SkiFacts::Wood, FQuat(FVector::ForwardVector, HALF_PI));
		Dog.Part(ESmallShape::Cone, FVector(-68, 0, 78), FVector(16, 16, 46), SkiFacts::Coat, FQuat(FVector::RightVector, -0.9) * FQuat(FVector::ForwardVector, 0.5 * FMath::Sin(Age * 14.f)));
		if (State == EState::Hands) return; // the mug is yours now
		// The mug, and in it what is left of the soup. Empty, he holds it upside down to make sure.
		const FQuat Tip = State == EState::Empty ? FQuat(FVector::RightVector, PI * Smooth(Since / 0.4f)) : FQuat::Identity;
		Dog.Part(ESmallShape::Cylinder, MugAt, FVector(42, 42, 46), SkiFacts::White, Tip);
		Dog.Part(ESmallShape::Cube, MugAt + FVector(0, 26, 0), FVector(8, 16, 26), SkiFacts::White, Tip);
		if (Left > 0.f) Dog.Part(ESmallShape::Cylinder, MugAt + FVector(0, 0, -23 + 48 * Left), FVector(36, 36, 4), SkiFacts::Soup, FQuat::Identity, 1.2f);
	}

	virtual void Stop(ARoundGame&) override { Over(); }

	virtual bool Points(FVector& Where) const override { Where = At + FVector(0, 0, 330); return State == EState::Skis; }
	virtual const TCHAR* PointsText() const override { return TEXT("Your soup"); }

private:
	enum class EState : uint8 { Skis, Hands, Empty };
	void Go(EState Next) { State = Next; Since = 0.f; }
	/** Where the mug is in the world, for the steam. */
	FVector Mug() const { return At + SmallNew::Facing(Yaw).RotateVector(bPlain ? MugAt * 1.7f : FVector(177., 0., 103.)); }

	/** In the dog's own space, in cm. */
	static inline const FVector MugAt = FVector(118, 0, 82);
	/** He keeps this many metres away from both ends of the road: the landing place, and the tank with everybody around it. */
	static constexpr float Near = 15.f, Far = 35.f;
	/** Seconds he's still there after the mug is empty or yours. */
	static constexpr float Leaves = 1.6f;
	EState State = EState::Skis;
	FVector At = FVector::ZeroVector;
	int32 Road = INDEX_NONE;
	/** Metres along the road, 1 or -1 for the way he goes on it, and cm to its side. */
	float Along = 0.f, Heading = 1.f, Side = 0.f;
	float Yaw = 0.f, Age = 0.f, Since = 0.f, Left = 1.f, Puffed = 0.f, Slurped = 0.f;
	FPropMemo Memo;
};

TUniquePtr<FSmallSurprise> MakeSoupToGo() { return MakeUnique<FSoupToGo>(); }

// ---------------------------------------------------------------- Loose Change

namespace SkiFacts
{
	static const FLinearColor Coin(1.f, 0.82f, 0.2f), Clasp(0.95f, 0.8f, 0.1f), Bench(0.3f, 0.35f, 0.45f);
}

/**
 * A chair of the lift hooks a few surfers off the piste by their bindings, and they hang from its footrest upside down.
 * Drive beneath one of them, and what falls out of his pockets is yours. In the end the chair flicks them back to where it took them.
 */
class FLooseChange : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Ski"; }
	virtual const TCHAR* Title() const override { return TEXT("Loose Change"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("LiftSnag", "Snag_Idle") && Art.Has("LiftSnag", "Snag_Shake"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("LiftSnag"); }
	virtual bool NeedsShapes() const override { return true; }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car || !Game.Crowd()) return false;
		ACrowd& Crowd = *Game.Crowd();
		const float Long = Num(TEXT("LooseSeconds"));
		bOwn = false; Age = 0.f; Leaves = Empty = -1.f; Left = 0;
		if (!FindChair(Game, bForced))
		{
			// No lift here, as on every other map: then it is a bench of plain shapes that hangs in the air, for the F1 menu.
			FVector Under;
			if (Chairs.IsValid() || !Toys || !SmallNew::OpenGround(Game, 2200.f, 3500.f, 400.f, Under)) return false;
			bOwn = true;
			Own = FTransform(SmallNew::Facing(SmallNew::YawOf(Flat(Under) - Flat(Car->GetActorLocation())) + 90.f), Under + FVector(0, 0, 420. + 72.));
		}
		FTransform T;
		if (!Seat(T)) return false;
		// The lift is a good way off the piste, so the chair reaches far for them: whoever is closest. From the menu it reaches three times as far.
		const FVector Below = SmallNew::OnGround(Game, Flat(T.GetLocation()), Car->GetActorLocation().Z);
		Crowd.Gather(Flat(Below), FMath::Max(Num(TEXT("LooseCallMetres")), 5.f) * (bForced ? 300.f : 100.f), Found);
		Found.Sort([Below](const FSurfer& One, const FSurfer& Two) { return FVector::DistSquared2D(One.Pos, Below) < FVector::DistSquared2D(Two.Pos, Below); });
		const int32 Seats = FMath::Clamp(FMath::RoundToInt(Num(TEXT("LooseCount"))), 1, 3);
		Riders.Reset();
		for (FSurfer* S : Found)
		{
			if (Riders.Num() >= Seats) break;
			if (!IsNormal(*S) || !IsFree(*S) || Crowd.InAir(*S) || !Crowd.CanFool(*S) || !Crowd.Hold(*S, Long + 3.f, ESurferClip::Idle, true)) continue;
			Crowd.Fool(*S, Long + 3.f);
			FRider& R = Riders.AddDefaulted_GetRef();
			R.Id = S->Id;
			R.From = S->Pos;
			// The middle of the footrest first, then one to each side.
			R.Slot = Riders.Num() == 1 ? 0.f : Riders.Num() == 2 ? -1.f : 1.f;
		}
		Found.Reset();
		if (Riders.IsEmpty()) return false;
		Left = Riders.Num();
		Runs(Game, Below);
		Game.Noise("LooseHooks", Riders[0].From);
		Shout(Game, TEXT("LOOSE CHANGE!"), TEXT("Drive beneath the chair's catch"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("age"), Age); K(TEXT("place"), Place); K(TEXT("leaves"), Leaves); K(TEXT("empty"), Empty);
		K(TEXT("left"), Left, 0, 3); K(TEXT("own"), bOwn);
		if (bOwn)
		{
			FVector At = Own.GetLocation(); FQuat Turn = Own.GetRotation();
			K(TEXT("at"), At); K(TEXT("turn"), Turn);
			if (K.Reads()) Own = FTransform(Turn, At);
		}
		else
		{
			if (K.Reads() && (!Game.Car() || !FindChair(Game, true))) return false;
			K(TEXT("chair"), Index, 0, 100000);
			if (!Chairs.IsValid() || Index >= Chairs->GetInstanceCount()) return false;
		}
		K.List(TEXT("riders"), Riders, [&Game](FMapKeep& One, FRider& R)
		{
			One.Who(TEXT("who"), R.Id); One(TEXT("from"), R.From); One(TEXT("slot"), R.Slot, -1.f, 1.f);
			One(TEXT("shaken"), R.Shaken); One(TEXT("paid"), R.bPaid); One(TEXT("gone"), R.bGone);
			if (!R.bGone) SmallProgress::Rider(*Game.Crowd(), R.Id, One);
		}, 3);
		if (K.Reads()) Runs(Game, Place);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		FTransform T;
		if (!Seat(T)) return false;
		const float Long = Num(TEXT("LooseSeconds")), Reach = FMath::Max(Num(TEXT("LooseReachMetres")), 0.5f) * 100.f;
		// The last moment is the way back. It comes sooner when every pocket is empty.
		if (Leaves < 0.f && (Age >= Long - Drops || (Empty >= 0.f && (Empty += Dt) >= 0.8f))) { Leaves = 0.f; Game.Noise("LooseHooks", T.GetLocation()); }
		if (Leaves >= 0.f) Leaves += Dt;
		const float Up = Leaves >= 0.f ? Smooth(1.f - Leaves / Drops) : Smooth(Age / Hooks), Yaw = (float)T.GetRotation().Rotator().Yaw;
		Place = SmallNew::OnGround(Game, Flat(T.GetLocation()), Place.Z);
		bool bBusy = false;
		for (int32 i = 0; i < Riders.Num(); ++i)
		{
			FRider& R = Riders[i];
			FSurfer* S = R.bGone ? nullptr : Find(Game, R.Id);
			// Beaten up there, or somebody else's now.
			if (!S || S->bDead || S->Mood != ESurferMood::Held) { if (S) S->Tilt = 0.f; if (!R.bGone && !R.bPaid) --Left; R.bGone = true; continue; }
			const FVector Hangs = ClaspAt(T, R) - FVector(0, 0, 20);
			// He swings a little with the chair, and a lot when he is shaken.
			if (R.Shaken >= 0.f) R.Shaken += Dt;
			const bool bShakes = R.Shaken >= 0.f && R.Shaken < Shakes;
			const float Shake = bShakes ? 0.33f * FMath::Sin(PI * R.Shaken / Shakes) * FMath::Sin(4.f * PI * R.Shaken / Shakes) : 0.f;
			bBusy |= bShakes;
			// Up and back in a bow, head over heels.
			S->Pos = FMath::Lerp(R.From, Hangs, (double)Up) + FVector(0, 0, FMath::Sin(PI * Up) * FMath::Min(FVector::Dist2D(R.From, Hangs) * 0.12, 900.));
			S->Yaw = Yaw;
			S->Tilt = (Leaves >= 0.f ? 360.f - 180.f * Up : 180.f * Up) + FMath::RadiansToDegrees(0.137f * FMath::Sin(2.f * PI * (Age + i * 0.11f) / 1.2f) + Shake) * Up;
			if (R.bPaid || Age < Hooks || Leaves >= 0.f) continue;
			// Beneath him, however high he hangs.
			if (!SmallNew::CarWithin(Game, SmallNew::OnGround(Game, Flat(Hangs), Place.Z), Reach, 5000.f)) continue;
			R.bPaid = true; R.Shaken = 0.f;
			--Left;
			const float Xp = Num(TEXT("LooseXp"));
			SmallNew::Pay(Game, Xp);
			Game.Noise("LoosePays", S->Pos);
			Game.Fx()->Burst(Hangs - FVector(0, 0, 160), 12, 0.8f, SkiFacts::Coin, SkiFacts::White, 1.2f);
			Shout(Game, Left > 0 ? TEXT("KA-CHING!") : TEXT("EMPTY POCKETS!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Xp)));
			bBusy = true;
		}
		if (Left <= 0 && !bBusy && Empty < 0.f) Empty = 0.f;
		return Leaves < Drops;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		FTransform T;
		if (!Seat(T)) return;
		if (bOwn && Toys)
		{
			const FSmallFigure Chair(*Toys, T.GetLocation(), T.GetRotation(), Smooth(Age / 0.3f) * (Leaves >= 0.f ? Smooth((Drops - Leaves) / 0.3f) : 1.f));
			Chair.Part(ESmallShape::Cube, FVector(0, 0, 0), FVector(60, 260, 10), SkiFacts::Bench);
			Chair.Part(ESmallShape::Cube, FVector(-30, 0, 45), FVector(8, 260, 80), SkiFacts::Bench);
			Chair.Part(ESmallShape::Cylinder, FVector(95, 0, -72), FVector(8, 8, 260), SkiFacts::Clasp, FQuat(FVector::ForwardVector, HALF_PI));
			Chair.Part(ESmallShape::Cylinder, FVector(-30, 0, 240), FVector(10, 10, 320), SkiFacts::Bench);
		}
		// The clasps hold on while somebody hangs there.
		if (Age < Hooks || Leaves >= 0.f) return;
		for (int32 i = 0; i < Riders.Num(); ++i)
		{
			FRider& R = Riders[i];
			if (R.bGone) continue;
			const FVector At = ClaspAt(T, R);
			const bool bShakes = R.Shaken >= 0.f && R.Shaken < Shakes;
			// The models, as art/small-surprises/new-maps/loose-change says: on the footrest, a metre apart, the skis pointing the way the chair goes.
			if (!bPlain) Art.Put("LiftSnag", FTransform(T.GetRotation() * FPropArt::Facing(0.f), At, T.GetScale3D()), bShakes ? "Snag_Shake" : "Snag_Idle", bShakes ? R.Shaken : Age + i * 0.11f, &R.Memo);
			else
			{
				const FSmallFigure Snag(*Toys, At, T.GetRotation());
				Snag.Part(ESmallShape::Cube, FVector(0, 0, -6), FVector(30, 34, 12), SkiFacts::Clasp);
				for (const float Side : { -1.f, 1.f }) Snag.Part(ESmallShape::Cube, FVector(20, 12 * Side, -16), FVector(170, 10, 4), SkiFacts::Red);
			}
		}
	}

	virtual void Stop(ARoundGame& Game) override
	{
		// Back where the chair took them, which is ground they can walk on, also when it ends before its time.
		if (ACrowd* Crowd = Game.Crowd())
			for (FRider& R : Riders)
			{
				FSurfer* S = R.bGone ? nullptr : Find(Game, R.Id);
				if (!S) continue;
				S->Tilt = 0.f;
				if (S->bDead || S->Mood != ESurferMood::Held) continue;
				S->Pos = R.From;
				Crowd->LetGo(*S, FVector::ZeroVector);
				Crowd->Fool(*S, 0.f);
			}
		Riders.Reset();
		Over();
	}

	virtual bool Points(FVector& Where) const override
	{
		FTransform T;
		if (Leaves >= 0.f || !Seat(T)) return false;
		for (const FRider& R : Riders) if (!R.bGone && !R.bPaid) { const FVector At = ClaspAt(T, R); Where = FVector(At.X, At.Y, Place.Z + 300.); return true; }
		return false;
	}
	virtual const TCHAR* PointsText() const override { return TEXT("Beneath him"); }

private:
	struct FRider
	{
		int32 Id = 0;
		/** Where he stood, and where on the footrest he hangs: -1, 0 or 1 metres from its middle. */
		FVector From = FVector::ZeroVector;
		float Slot = 0.f, Shaken = -1.f;
		bool bPaid = false, bGone = false;
		FPropMemo Memo;
	};

	/** Where the chair is right now. The lift moves its chairs itself, so this asks in every step. */
	bool Seat(FTransform& T) const
	{
		if (bOwn) { T = Own; return true; }
		return Chairs.IsValid() && Index < Chairs->GetInstanceCount() && Chairs->GetInstanceTransform(Index, T, true);
	}
	/** The footrest is 0.95 m in front of the seat and 0.72 m below it, in the chair's own space. */
	static FVector ClaspAt(const FTransform& T, const FRider& R) { return T.TransformPosition(FVector(95., R.Slot * 100., -72.)); }

	/** The chair of the map's lift that is close to the car and hangs low enough to be seen from it. The lift is looked for once on a map. */
	bool FindChair(const ARoundGame& Game, bool bForced)
	{
		if (!Chairs.IsValid())
			for (TActorIterator<AArtInstances> It(Game.GetWorld()); It && !Chairs.IsValid(); ++It)
			{
				TInlineComponentArray<UInstancedStaticMeshComponent*> Pieces(*It);
				for (UInstancedStaticMeshComponent* M : Pieces) if (M->GetStaticMesh() && M->GetStaticMesh()->GetName() == TEXT("Chair_float")) { Chairs = M; break; }
			}
		if (!Chairs.IsValid()) return false;
		const FVector C = Game.Car()->GetActorLocation();
		double Best = 1e18;
		Index = INDEX_NONE;
		for (int32 i = 0; i < Chairs->GetInstanceCount(); ++i)
		{
			FTransform T;
			if (!Chairs->GetInstanceTransform(i, T, true)) continue;
			const FVector At = T.GetLocation();
			// About four metres above the snow is best: at the masts a chair is eight metres up, and out of the picture.
			const double Clear = At.Z - 72. - SmallNew::OnGround(Game, Flat(At), At.Z - 72. - 420.).Z;
			const double Cost = FVector::Dist2D(At, C) + FMath::Abs(Clear - 420.) * 8.;
			if (Cost < Best) { Best = Cost; Index = i; }
		}
		// From farther away nobody would get there in time.
		return Index != INDEX_NONE && (bForced || Best < FMath::Max(Num(TEXT("LooseAwayMetres")), 10.f) * 100.);
	}

	/** Seconds: up to the chair, one shake, and the way back. */
	static constexpr float Hooks = 1.f, Shakes = 0.6f, Drops = 0.9f;
	TWeakObjectPtr<UInstancedStaticMeshComponent> Chairs;
	int32 Index = INDEX_NONE, Left = 0;
	/** The bench that stands in where there is no lift. */
	FTransform Own;
	bool bOwn = false;
	/** Seconds since they left the chair, and since the last pocket was emptied, both below zero until then. */
	float Age = 0.f, Leaves = -1.f, Empty = -1.f;
	TArray<FRider> Riders;
	TArray<FSurfer*> Found;
};

TUniquePtr<FSmallSurprise> MakeLooseChange() { return MakeUnique<FLooseChange>(); }
