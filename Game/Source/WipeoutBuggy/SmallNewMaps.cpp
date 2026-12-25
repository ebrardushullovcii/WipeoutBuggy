// What the small surprises of the five new maps share. docs/small-surprises-new-maps.md is the guide.
#include "SmallNewMaps.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "RoundGame.h"
#include "TowerActor.h"

using namespace SmallTools;

namespace SmallNew
{
	bool IsOpen(const ARoundGame& Game, const FVector2f& At, float Room)
	{
		if (FVector2f::Distance(At, Game.Map().Tank) < 2400.f + Room) return false;
		for (const ATowerActor* T : Game.AllTowers()) if (T && FVector::DistSquared2D(T->GetActorLocation(), FVector(At.X, At.Y, 0.)) < FMath::Square(700. + Room)) return false;
		const FWalkGrid& Grid = Game.Crowd()->Grid;
		// Without the map's grid nobody knows better, like the tumbleweeds.
		if (!Grid.IsLoaded()) return true;
		if (!Grid.CanWalk(At)) return false;
		const float Middle = Grid.HeightAt(At);
		for (int32 i = 0; i < 12; ++i)
		{
			// Eight on the rim and four halfway.
			const FVector2f P = At + Way(i * 45.f) * (i < 8 ? Room : Room * 0.5f);
			if (!Grid.CanWalk(P) || FMath::Abs(Grid.HeightAt(P) - Middle) > FMath::Max(Room * 0.3f, 120.f)) return false;
		}
		return true;
	}

	bool OpenGround(const ARoundGame& Game, float Least, float Most, float Room, FVector& At)
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car) return false;
		const FVector C = Car->GetActorLocation();
		const FVector Drive = Car->GetState().Velocity;
		const float Yaw = YawOf(Flat(Drive.SizeSquared2D() > FMath::Square(300.) ? Drive : Car->GetActorForwardVector()));
		const FWalkGrid& Grid = Game.Crowd()->Grid;
		// Straight ahead first, then wider to both sides, and behind the car last.
		static constexpr float Turns[] = { 0.f, 22.f, -22.f, 45.f, -45.f, 70.f, -70.f, 100.f, -100.f, 135.f, -135.f, 180.f };
		for (const float Turn : Turns)
		{
			for (const float Share : { 0.5f, 0.f, 1.f })
			{
				const FVector2f P = Flat(C) + Way(Yaw + Turn) * FMath::Lerp(Least, Most, Share);
				if (!IsOpen(Game, P, Room)) continue;
				// On the car's own level, not on a deck above it or down a cliff.
				const float Rough = Grid.IsLoaded() ? Grid.HeightAt(P) : (float)C.Z;
				if (FMath::Abs(Rough - C.Z) > 1500.) continue;
				At = Put(Game, P, Rough + 300.f);
				return true;
			}
		}
		return false;
	}

	bool CarWithin(const ARoundGame& Game, const FVector& At, float Reach, float High)
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car) return false;
		const FVector D = Car->GetActorLocation() - At;
		return FMath::Abs(D.Z) <= High && D.SizeSquared2D() <= FMath::Square(Reach + 60. * FMath::Max(Car->GetSize() - 1.f, 0.f));
	}

	void Pay(ARoundGame& Game, float Worth)
	{
		const ABuggyPawn* Car = Game.Car();
		int32 Rest = FMath::RoundToInt(Worth);
		if (!Car || Rest <= 0) return;
		// In stars of about five, like the gulls': they are counted in whole numbers when the car picks them up.
		const int32 Many = FMath::DivideAndRoundUp(Rest, 5);
		const FVector C = Car->GetActorLocation();
		for (int32 i = 0; i < Many; ++i)
		{
			const int32 One = FMath::Min(Rest, 5);
			Rest -= One;
			Game.DropXp(Put(Game, Flat(C) + Way(i * 360.f / Many + 20.f) * 160.f, (float)C.Z + 200.f), (float)One);
		}
	}

	void LookAt(const ARoundGame& Game, const FVector& Place, float From, FVector2f& At, FVector2f& Look)
	{
		const FVector2f Middle = Flat(Place);
		At = Middle + FVector2f(From, 0.f); Look = FVector2f(-1.f, 0.f);
		for (int32 i = 0; i < 8; ++i)
		{
			const FVector2f P = Middle + Way(i * 45.f) * From;
			if (!IsOpen(Game, P, 250.f)) continue;
			At = P; Look = (Middle - P).GetSafeNormal();
			return;
		}
	}
}
