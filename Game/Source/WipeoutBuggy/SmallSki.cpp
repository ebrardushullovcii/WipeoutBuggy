// The ski valley's small surprises. Soup to Go so far, Loose Change follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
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
		Side = FMath::FRand() < 0.5f ? -260.f : 260.f;
		Age = Since = Puffed = Slurped = 0.f; State = EState::Skis;
		At = Put(Game, R.At(Along, Side), (float)Car->GetActorLocation().Z + 800.f);
		Yaw = SmallNew::YawOf(R.Forward(Along) * Heading);
		Runs(Game, At);
		Game.Noise("SoupBark", At);
		Shout(Game, TEXT("SOUP TO GO!"), TEXT("Catch the dog before he finishes it"));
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
