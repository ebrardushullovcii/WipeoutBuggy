// What the small surprises of the five new maps share. docs/small-surprises-new-maps.md is the guide.
#include "SmallNewMaps.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "GameData.h"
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

	bool RoadAhead(const ARoundGame& Game, float Lead, float Room, bool bForced, int32& Road, float& Along)
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car) return false;
		// The ends of a road: 15 m at the landing place, 35 m at the tank.
		const float Low = 15.f + Room, High = 35.f + Room;
		const TArray<FRoad>& Roads = Game.Map().Roads;
		const FVector2f From = Flat(Car->GetActorLocation());
		float Best = 1e12f, Here = 0.f;
		Road = INDEX_NONE;
		for (int32 r = 0; r < FMath::Min(Game.RoadsOpen(), Roads.Num()); ++r)
		{
			if (Roads[r].Length() < Low + High + 10.f) continue;
			const float Mine = Roads[r].Closest(From), Gap = FVector2f::DistSquared(Roads[r].At(Mine), From);
			if (Gap < Best) { Best = Gap; Road = r; Here = Mine; }
		}
		// From farther away nobody would get there in time.
		if (Road == INDEX_NONE || (!bForced && Best > FMath::Square(6000.f))) return false;
		const FRoad& R = Roads[Road];
		const FVector Drive = Car->GetState().Velocity;
		const FVector2f Looks = Flat(Drive.SizeSquared2D() > FMath::Square(300.) ? Drive : Car->GetActorForwardVector()).GetSafeNormal();
		float Heading = (Looks | R.Forward(Here)) >= 0.f ? 1.f : -1.f;
		// Where the road ends in that direction, it is the other side.
		if (Here + Heading * Lead < Low || Here + Heading * Lead > R.Length() - High) Heading = -Heading;
		Along = FMath::Clamp(Here + Heading * Lead, Low, R.Length() - High);
		return true;
	}

	FVector OnGround(const ARoundGame& Game, const FVector2f& At, double Z)
	{
		const FWalkGrid& Grid = Game.Crowd()->Grid;
		return FVector(At.X, At.Y, Grid.IsLoaded() ? (double)Grid.HeightAt(At) : Z);
	}

	float HitWorth(const ARoundGame& Game, float Share)
	{
		const FWaveInfo* W = Game.WaveInfo();
		return FMath::Max(Share, 0.f) * FGameData::Get().Enemy("Surfer").Health * (W ? W->HealthMultiplier : 1.f) * Game.DifficultyInfo().EnemyHealth;
	}

	bool Bump(ARoundGame& Game, FSurfer& S, float Damage, FName What, const FVector& Speed)
	{
		ACrowd& Crowd = *Game.Crowd();
		if (S.bDead || Crowd.InAir(S)) return false;
		if (Damage > 0.f) Crowd.Hurt(S, Damage, FDamageFrom{ INDEX_NONE, NAME_None, What });
		if (!S.bDead) Crowd.KnockDown(S, Speed);
		return true;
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
