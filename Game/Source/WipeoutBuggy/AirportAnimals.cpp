// The airport's pigeons and moles, see AirportAnimals.h. The models are in art/map-airport/airport-pieces.
#include "AirportAnimals.h"
#include "MapTables.h"
#include "MapKeep.h"
#include "TankHats.h"

namespace AirportAnimals
{
	constexpr int32 InFlock = 5;
	/** cm/s, and how much bigger than life everybody is, so that they can be seen from a car. */
	constexpr float Stroll = 95.f, PigeonSize = 1.35f, MoleSize = 1.3f;
	constexpr float Up = 1500.f, FlightSeconds = 6.5f, RiseSeconds = .5f, DuckSeconds = .3f;
	/** How often they look whether somebody built on their place. */
	constexpr double LookSeconds = 1.5;
}

void FAirportAnimals::Begin(FName Map)
{
	using namespace AirportAnimals;
	Flocks.Reset(); Moles.Reset();
	for (const FMapZone* Z : FMapTables::Zones(Map, "Pigeons"))
	{
		FFlock& F = Flocks.AddDefaulted_GetRef();
		F.At = Z->At; F.Reach = Z->Width * .5f;
		F.Birds.SetNum(InFlock);
	}
	for (const FMapZone* Z : FMapTables::Zones(Map, "MoleHill"))
	{
		FMole& M = Moles.AddDefaulted_GetRef();
		M.At = FVector(Z->At.X, Z->At.Y, 0);
	}
}

void FAirportAnimals::Reset()
{
	Clock = 0.; bStartle = false;
	Dice.Initialize(9);
	for (FFlock& F : Flocks) { F.bThere = false; F.Look = Dice.FRand() * AirportAnimals::LookSeconds; }
	for (FMole& M : Moles)
	{
		const FVector At = M.At;
		M = FMole(); M.At = At;
		M.Yaw = Dice.FRandRange(-180.f, 180.f); M.Clip = Dice.FRandRange(0.f, 6.f); M.Look = Dice.FRand() * AirportAnimals::LookSeconds;
	}
}

void FAirportAnimals::Keep(FMapKeep& K)
{
	int32 Seed = Dice.GetCurrentSeed();
	K(TEXT("animalDice"), Seed, MIN_int32, MAX_int32);
	if (K.Reads()) Dice.Initialize(Seed);
	K(TEXT("animalClock"), Clock, 0.); K(TEXT("startle"), bStartle);
	// Keep the current map's flock sites. Only the birds themselves move.
	for (int32 i = 0; i < Flocks.Num(); ++i)
	{
		FFlock& Group = Flocks[i];
		K(*FString::Printf(TEXT("flockThere%d"), i), Group.bThere);
		K(*FString::Printf(TEXT("flockLook%d"), i), Group.Look);
		K.List(*FString::Printf(TEXT("flock%d"), i), Group.Birds, [](FMapKeep& One, FPigeon& Bird)
		{
			int32 Mood = int32(Bird.Mood);
			One(TEXT("mood"), Mood, 0, int32(FPigeon::EMood::Flies));
			if (One.Reads()) Bird.Mood = FPigeon::EMood(Mood);
			One(TEXT("at"), Bird.At); One(TEXT("from"), Bird.From); One(TEXT("to"), Bird.To);
			One(TEXT("yaw"), Bird.Yaw); One(TEXT("left"), Bird.Left); One(TEXT("whole"), Bird.Whole, 0.f, 60.f);
			One(TEXT("clip"), Bird.Clip); One(TEXT("size"), Bird.Size, .1f, 5.f);
			if (One.Reads() && Bird.Whole <= 0.f && Bird.Mood == FPigeon::EMood::Flies) Bird.Mood = FPigeon::EMood::Dozes;
		}, AirportAnimals::InFlock);
		if (K.Reads()) Group.Birds.SetNum(AirportAnimals::InFlock);
	}
	K.List(TEXT("moles"), Moles, [](FMapKeep& One, FMole& Mole)
	{
		int32 Mood = int32(Mole.Mood);
		One(TEXT("mood"), Mood, 0, int32(FMole::EMood::Rises));
		if (One.Reads()) Mole.Mood = FMole::EMood(Mood);
		One(TEXT("at"), Mole.At); One(TEXT("yaw"), Mole.Yaw); One(TEXT("clip"), Mole.Clip);
		One(TEXT("waits"), Mole.Waits); One(TEXT("there"), Mole.bThere); One(TEXT("look"), Mole.Look);
	}, 256);
}

FVector FAirportAnimals::Spot(const FFlock& F, const FGround& Ground)
{
	const float A = Dice.FRandRange(0.f, 2.f * PI), R = F.Reach * FMath::Sqrt(Dice.FRand());
	const FVector2f P = F.At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
	return FVector(P.X, P.Y, Ground.High(P));
}

bool FAirportAnimals::Step(float Dt, const FVector& Eye, const FVector& Car, const FGround& Ground, FVector& UpAt, bool bBirds, bool bMoles)
{
	using namespace AirportAnimals;
	Clock += Dt;
	const bool bAll = bStartle;
	bStartle = false;
	if (!bOn) return false;
	const double Far = FMath::Square(Seen * 100.);
	bool bUp = false;
	const auto Minds = [&](const FVector& At, float Metres) { return bAll || FVector::DistSquared(At, Car) < FMath::Square(Metres * 100.); };
	const auto TurnTo = [Dt](float& Yaw, const FVector& Way, float Speed)
	{
		if (!Way.IsNearlyZero(1.)) Yaw = FMath::FixedTurn(Yaw, float(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))), Speed * Dt);
	};
	for (FFlock& F : Flocks)
	{
		if (!bBirds || FVector::DistSquared2D(Eye, FVector(F.At.X, F.At.Y, 0)) > Far) { F.bThere = false; F.Look = 0.; continue; }
		if (Clock >= F.Look)
		{
			const bool bWas = F.bThere;
			F.bThere = Ground.IsFree(F.At); F.Look = Clock + LookSeconds;
			if (F.bThere && !bWas) for (FPigeon& B : F.Birds)
			{
				B = FPigeon();
				B.At = Spot(F, Ground); B.Yaw = Dice.FRandRange(-180.f, 180.f); B.Clip = Dice.FRandRange(0.f, 5.f); B.Left = Dice.FRandRange(1.f, 7.f); B.Size = PigeonSize * Dice.FRandRange(.88f, 1.12f);
			}
		}
		if (!F.bThere) continue;
		for (FPigeon& B : F.Birds)
		{
			B.Clip += Dt; B.Left -= Dt;
			if (B.Mood != FPigeon::EMood::Flies && Minds(B.At, Shy))
			{
				B.Mood = FPigeon::EMood::Flies; B.From = B.At; B.To = Spot(F, Ground); B.Clip = Dice.FRand(); B.Whole = B.Left = FlightSeconds * Dice.FRandRange(.8f, 1.25f);
				bUp = true; UpAt = B.At;
				if (!bAll) FTankHats::Add("Pigeons"); // by hand in the F1 menu doesn't count
			}
			if (B.Mood == FPigeon::EMood::Flies)
			{
				// Away from the car in a wide round, and down again somewhere in their corner.
				const float T = 1.f - FMath::Max(B.Left, 0.f) / B.Whole, High = FMath::Max(0.f, FMath::Sin(T * PI));
				const FVector Was = B.At, Side = FVector(B.From.X - Car.X, B.From.Y - Car.Y, 0).GetSafeNormal();
				const float Round = (T * 2.f + B.Size) * PI;
				B.At = FMath::Lerp(B.From, B.To, FMath::SmoothStep(0.f, 1.f, T)) + (Side * 700. + FVector(FMath::Cos(Round), FMath::Sin(Round), 0) * 800.) * High + FVector(0, 0, Up * FMath::Pow(High, .7f) * B.Size / PigeonSize);
				TurnTo(B.Yaw, FVector(B.At.X - Was.X, B.At.Y - Was.Y, 0), 360.f);
				if (B.Left <= 0.f) { B.At = B.To; B.Mood = FPigeon::EMood::Dozes; B.Clip = Dice.FRandRange(0.f, 2.f); B.Left = Dice.FRandRange(3.f, 8.f); }
				continue;
			}
			if (B.Mood == FPigeon::EMood::Walks)
			{
				const FVector Way(B.To.X - B.At.X, B.To.Y - B.At.Y, 0);
				const double Long = Way.Size();
				TurnTo(B.Yaw, Way, 200.f);
				if (Long < 15. || B.Left <= 0.f) { B.Mood = FPigeon::EMood::Dozes; B.Left = Dice.FRandRange(4.f, 11.f); B.Clip = 0.f; continue; }
				const float Yaw = FMath::DegreesToRadians(B.Yaw);
				B.At += FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0) * FMath::Min(double(Stroll * Dt), Long);
				B.At.Z = Ground.High(FVector2f(float(B.At.X), float(B.At.Y)));
			}
			else if (B.Left <= 0.f) { B.Mood = FPigeon::EMood::Walks; B.To = Spot(F, Ground); B.Left = 12.f; }
		}
	}
	for (FMole& M : Moles)
	{
		if (!bMoles || FVector::DistSquared2D(Eye, M.At) > Far) { M.bThere = false; M.Look = 0.; continue; }
		if (Clock >= M.Look)
		{
			const FVector2f P(float(M.At.X), float(M.At.Y));
			M.bThere = Ground.IsFree(P); M.Look = Clock + LookSeconds; M.At.Z = Ground.High(P);
		}
		if (!M.bThere) continue;
		M.Clip += Dt;
		const bool bNear = Minds(M.At, M.Mood == FMole::EMood::Hides ? Shy + 5.f : Shy);
		switch (M.Mood)
		{
		case FMole::EMood::Sips:
			// Curious: they turn to whoever drives around out there.
			if (FVector::DistSquared(M.At, Car) < FMath::Square(7000.)) TurnTo(M.Yaw, FVector(Car.X - M.At.X, Car.Y - M.At.Y, 0), 60.f);
			if (bNear) { M.Mood = FMole::EMood::Ducks; M.Clip = 0.f; }
			break;
		case FMole::EMood::Ducks: if (M.Clip >= DuckSeconds) { M.Mood = FMole::EMood::Hides; M.Waits = Dice.FRandRange(1.2f, 3.5f); } break;
		case FMole::EMood::Hides:
			if (bNear) M.Waits = FMath::Max(M.Waits, 1.f);
			else if ((M.Waits -= Dt) <= 0.f) { M.Mood = FMole::EMood::Rises; M.Clip = 0.f; }
			break;
		case FMole::EMood::Rises: if (M.Clip >= RiseSeconds) { M.Mood = FMole::EMood::Sips; M.Clip = 0.f; } break;
		}
	}
	return bUp;
}

void FAirportAnimals::Draw(FPropArt& Art)
{
	using namespace AirportAnimals;
	if (!bOn) return;
	static const FName Pigeon("Pigeon"), Mole("Mole"), Hill("Mole_Hill"), Walk("Pigeon_Walk"), Doze("Pigeon_Idle"), Fly("Pigeon_Fly"), Sip("Mole_Idle"), Duck("Mole_Down"), Rise("Mole_Up");
	// A missing model cannot earn a startle or leave a floating mole above a missing hill.
	for (FFlock& F : Flocks) if (F.bThere) for (FPigeon& B : F.Birds)
		Art.Put(Pigeon, FTransform(FPropArt::Facing(B.Yaw), B.At, FVector(B.Size)), B.Mood == FPigeon::EMood::Flies ? Fly : B.Mood == FPigeon::EMood::Walks ? Walk : Doze, B.Clip, &B.Memo);
	for (FMole& M : Moles)
	{
		if (!M.bThere) continue;
		Art.Put(Hill, FTransform(FQuat::Identity, M.At, FVector(MoleSize)));
		if (M.Mood != FMole::EMood::Hides) Art.Put(Mole, FTransform(FPropArt::Facing(M.Yaw), M.At, FVector(MoleSize)), M.Mood == FMole::EMood::Ducks ? Duck : M.Mood == FMole::EMood::Rises ? Rise : Sip, M.Clip, &M.Memo);
	}
}
