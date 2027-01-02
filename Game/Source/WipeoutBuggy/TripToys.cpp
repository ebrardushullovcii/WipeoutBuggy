#include "TripToys.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	using EDo = FTripToy::EDo;
	/** Whoever is farther than this doesn't see them move. Sights and giants always do. */
	constexpr float SeenFrom = 12000.f;
	FVector2f Flat(const FVector& P) { return FVector2f(float(P.X), float(P.Y)); }
	/** How long it takes until everything is as before, apart from what waits for its next turn. */
	float Lasts(const FTripToy& T)
	{
		switch (T.Do)
		{
		case EDo::Pop: case EDo::Jump: case EDo::Tip: case EDo::Fly: return T.Again;
		case EDo::Spout: return T.Power;
		case EDo::Spin: return 2.4f;
		case EDo::Shoot: return 1.9f;
		default: return 1.6f;
		}
	}
	/** From 0 to 1 with a hop too far at the end. */
	float Spring(float T) { return T <= 0.f ? 0.f : 1.f - FMath::Exp(-5.f * T) * FMath::Cos(15.f * T); }
}

void FTripToys::Start(ARoadTrip& Trip)
{
	Dice.Initialize(Trip.Seed() * 29 + 11);
	Lines.Reset(); Told.Reset(); Used = Flew = Kicked = 0; Last = NAME_None; Land = nullptr;
	TripTables::Read(TEXT("trip_toys.csv"), [&](const FDataRow& R)
	{
		static const FName Does[] = { "Turn", "Sway", "Bob", "Drop", "Bounce", "Spin", "Pop", "Shoot", "Jump", "Spout", "Wobble", "Tip", "Fly" };
		const FName Do = R.Name("Do");
		int32 Which = INDEX_NONE;
		for (int32 i = 0; i < UE_ARRAY_COUNT(Does); ++i) if (Do == Does[i]) Which = i;
		if (Which == INDEX_NONE) return;
		FTripToy& T = Lines.AddDefaulted_GetRef();
		T.Do = EDo(Which); T.Name = R.Name("Name"); T.Part = R.Int("Part"); T.Power = R.Num("Power"); T.Near = R.Num("Near"); T.Again = FMath::Max(R.Num("Again"), .5f);
		const FString& Axis = R.Text("Axis");
		T.Axis = Axis == TEXT("X") ? FVector::ForwardVector : Axis == TEXT("Y") ? FVector::RightVector : FVector::UpVector;
		T.Crowd = R.Num("Crowd"); T.Hurts = R.Num("Hurts"); T.Throw = R.Num("Throw"); T.Up = R.Num("Up"); T.Stars = R.Num("Stars"); T.Boost = R.Num("Boost") * .01f; T.bPeople = R.Flag("People");
		T.Color = FLinearColor(FColor::FromHex(R.Text("Color")));
		T.Sound = R.Name("Sound"); T.Line = R.Text("Line");
		if (T.Line == TEXT("None")) T.Line.Reset();
	});
	NewLand(Trip);
}

void FTripToys::NewLand(ARoadTrip& Trip)
{
	Live.Reset(); Look = 0.f;
	if (!Trip.Ground) return;
	const TArray<FLandModel>& Models = Trip.Ground->Scenery().Models();
	Of.Reset(); Of.SetNum(Models.Num());
	TArray<uint8> Is;
	Is.SetNumZeroed(Models.Num());
	for (int32 i = 0; i < Models.Num(); ++i) for (int32 k = 0; k < Lines.Num(); ++k) if (Lines[k].Name == Models[i].Name)
	{
		Of[i].Add(k);
		// What only turns or sways still falls over.
		Is[i] = FMath::Max<uint8>(Is[i], Lines[k].IsIdle() ? 1 : 2);
	}
	Trip.Ground->SetToys(Is);
	Land = Trip.Land.Get();
}

void FTripToys::Blast(ARoadTrip& Trip, const FTripToy& T, const FVector& At, const FVector2f& Away)
{
	ACrowd& C = *Trip.Crowd();
	Trip.Fx()->Ring(At + FVector(0., 0., 30.), T.Crowd * 100.f, T.Color, .4f);
	for (FSurfer* X : C.Gather(Flat(At), T.Crowd * 100.f))
	{
		if (X->bOurs || X->bDead) continue;
		const FVector2f To = X->Flat() - Flat(At), Out = To.IsNearlyZero() ? Away : To.GetSafeNormal();
		FDamageFrom From;
		From.Weapon = T.Name; From.bEnvironment = true;
		const bool bBoss = X->Info->bBoss;
		C.Hurt(*X, X->MaxHealth * (bBoss ? .004f : T.Hurts * .01f) * TripSettings::ToyCrowd, From);
		if (bBoss) continue;
		C.KnockDown(*X, FVector(Out.X * T.Throw * 100.f, Out.Y * T.Throw * 100.f, T.Up * 100.f * Dice.FRandRange(.8f, 1.2f)));
		++Flew;
	}
}

void FTripToys::SetOff(ARoadTrip& Trip, FLive& L)
{
	ABuggyPawn& Car = *Trip.Car();
	AFxField& Fx = *Trip.Fx();
	const FVector V = Car.GetState().Velocity;
	L.Hit = Clock;
	L.Away = V.SizeSquared2D() > 10000. ? Flat(V).GetSafeNormal() : (Flat(L.Toy.At) - Flat(Car.GetActorLocation())).GetSafeNormal();
	++Used;
	float Boost = 0.f, Stars = 0.f;
	for (const int32 k : Of[L.Toy.Model])
	{
		const FTripToy& T = Lines[k];
		if (T.IsIdle()) continue;
		Last = T.Name;
		Boost += T.Boost; Stars += T.Stars;
		if (T.Do == EDo::Bounce)
		{
			// Always up, and a little faster along, so that nobody is stopped by one.
			Car.Toss(FVector(V.X * 1.05, V.Y * 1.05, FMath::Max(T.Power * 100.f * TripSettings::ToyPower, float(V.Z))));
			Fx.Ring(L.Toy.At + FVector(0., 0., 40.), T.Near * 130.f, T.Color, .35f);
		}
		else if (T.Do != EDo::Spout) Fx.Burst(L.Toy.At + FVector(0., 0., 160.), T.Do == EDo::Pop ? 22 : 10, T.Do == EDo::Pop ? 1.1f : .7f, T.Color, FLinearColor(1.f, .95f, .8f), .5f);
		if (T.Crowd > 0.f) Blast(Trip, T, L.Toy.At, L.Away);
		if (T.Do == EDo::Fly)
		{
			L.bLanded = false;
			++Kicked;
		}
		if (!T.Sound.IsNone() && T.Sound != "None") Trip.Noise(T.Sound, L.Toy.At, .8f, Dice.FRandRange(.92f, 1.1f));
		if (!T.Line.IsEmpty() && !Told.Contains(T.Name)) { Told.Add(T.Name); Trip.Say(T.Line); }
	}
	if (Boost > 0.f) Car.AddBoost(Boost);
	if (Stars > 0.f) Trip.TakeStars(Stars, 0);
	Trip.Meta.Count("Toys", 1.f);
}

void FTripToys::Pose(ARoadTrip& Trip, FLive& L, bool bFar)
{
	const TArray<int32>& Mine = Of[L.Toy.Model];
	const float T = float(Clock - L.Hit), Phase = float(FMath::Fmod(FMath::Abs(L.Toy.At.X) * .013 + FMath::Abs(L.Toy.At.Y) * .017, 6.28));
	bool bMoves = false;
	TMap<int32, FTransform> Parts;
	for (const int32 k : Mine)
	{
		const FTripToy& Y = Lines[k];
		FVector Scale(1.), Shift(0.);
		FQuat Turn = FQuat::Identity;
		const bool bOn = T < Lasts(Y) + .1f;
		if (Y.IsIdle() ? bFar : !bOn && !L.bFresh && !L.bMoved) continue;
		bMoves |= Y.IsIdle() || bOn;
		switch (Y.Do)
		{
		case EDo::Turn: Turn = FQuat(Y.Axis, FMath::DegreesToRadians(FMath::Fmod(Clock * Y.Power + Phase * 57.3, 360.))); break;
		case EDo::Sway: Turn = FQuat(Y.Axis, FMath::DegreesToRadians(Y.Power * FMath::Sin(Clock * 1.7 + Phase))); break;
		case EDo::Bob: Shift.Z = Y.Power * .5 * (1. + FMath::Sin(Clock * 2.1 + Phase)); break;
		case EDo::Drop:
		{
			// Up it goes, slowly. At the top everybody has time to think about it.
			const float K = float(FMath::Fmod(Clock + Phase * 2., 12.)), Fall = K - 8.5f;
			Shift.Z = Y.Power * (K < 7.f ? K / 7.f * K / 7.f * (3.f - 2.f * K / 7.f) : Fall < 0.f ? 1.f : Fall < .9f ? 1.f - FMath::Square(Fall / .9f) : .07f * FMath::Exp(-2.5f * (Fall - .9f)) * FMath::Abs(FMath::Sin(6.f * (Fall - .9f))));
			break;
		}
		case EDo::Bounce: if (bOn) { Scale.Z = 1.f - .55f * FMath::Exp(-4.f * T) * FMath::Cos(17.f * T); Scale.X = Scale.Y = 1. + .3 * (1. - Scale.Z); } break;
		case EDo::Spin: { const float Left = FMath::Max(1.f - T / 2.4f, 0.f); Turn = FQuat(Y.Axis, UE_TWO_PI * FMath::RoundToFloat(Y.Power) * (1.f - Left * Left * Left)); break; }
		case EDo::Pop:
			if (bOn) Scale = FVector(T < .07f ? 1.f + T * 4.f : T < Y.Again - .7f ? .001f : FMath::Max(Spring(T - Y.Again + .7f), .001f));
			break;
		case EDo::Shoot:
			if (bOn) { const float Up = FMath::Min(T / .4f, 1.f), Down = FMath::Max(T - .75f, 0.f); Shift.Z = Y.Power * FMath::Max(Up * (2.f - Up) - Down * Down * .9f, 0.f); }
			break;
		case EDo::Jump:
		{
			const float Out = bOn ? FMath::Min(Spring(T * 1.3f), FMath::Clamp((Y.Again - T) * 3.f, 0.f, 1.4f)) : 0.f;
			Scale.Z = FMath::Max(Out, .02f);
			Turn = FQuat(Y.Axis, .35f * Out * FMath::Exp(-1.2f * T) * FMath::Sin(11.f * T));
			break;
		}
		case EDo::Fly:
			if (bOn)
			{
				const float K = FMath::Min(T / Flight, 1.f), Roll = FMath::Max(T - Flight, 0.f), Gone = Y.Power * (K + .22f * (1.f - FMath::Exp(-3.f * Roll))), Back = T - Y.Again + .7f;
				const FVector Own = FRotator(0., -L.Toy.Yaw, 0.).RotateVector(FVector(L.Away.X, L.Away.Y, 0.)) / FMath::Max(L.Toy.Scale, .01f);
				if (Back > 0.f) { Scale = FVector(FMath::Max(Spring(Back), .001f)); break; }
				// One and a half turns: it comes down on its roof, and rocks there until nobody looks.
				Shift = Own * Gone + FVector(0., 0., (1.4 * Y.Power * K * (1.f - K) + 2.1 * K) / FMath::Max(L.Toy.Scale, .01f));
				Turn = FQuat(FVector(-Own.Y, Own.X, 0.).GetSafeNormal(), UE_PI * 3.f * K + .25f * FMath::Exp(-2.f * Roll) * FMath::Sin(9.f * Roll));
				Scale = FVector(FMath::Clamp((Y.Again - 1.1f - T) * 2.5f, .001f, 1.f));
			}
			break;
		case EDo::Spout: if (bOn) { Scale.Z = 1.f + .05f * FMath::Sin(T * 40.f); } break;
		case EDo::Wobble: if (bOn) Turn = FQuat(Y.Axis, .3f * FMath::Exp(-3.f * T) * FMath::Sin(22.f * T)); break;
		case EDo::Tip:
			if (bOn)
			{
				// Away from the car, which comes in its own axes here.
				const FVector Own = FRotator(0., -L.Toy.Yaw, 0.).RotateVector(FVector(L.Away.X, L.Away.Y, 0.));
				const float Down = FMath::Min(T * 3.5f, 1.f), Back = Spring(T - Y.Again + 1.2f);
				Turn = FQuat(FVector(-Own.Y, Own.X, 0.), FMath::DegreesToRadians(Y.Power) * Down * Down * (1.f - Back));
			}
			break;
		}
		const FTransform Now(Turn, Shift, Scale);
		if (FTransform* Known = Parts.Find(Y.Part)) *Known = Now * *Known; else Parts.Add(Y.Part, Now);
	}
	// All of it first, and its own pieces on top of that.
	if (const FTransform* Whole = Parts.Find(-1)) Trip.Ground->Pose(L.Toy, -1, *Whole);
	for (const auto& Pair : Parts) if (Pair.Key >= 0) { const FTransform* Whole = Parts.Find(-1); Trip.Ground->Pose(L.Toy, Pair.Key, Whole ? Pair.Value * *Whole : Pair.Value); }
	L.bFresh = false;
	L.bMoved = bMoves;
}

void FTripToys::Step(ARoadTrip& Trip, float Dt)
{
	if (!Trip.Ground || Lines.IsEmpty()) return;
	if (Land != Trip.Land.Get()) NewLand(Trip);
	Clock += Dt;
	const ABuggyPawn& Car = *Trip.Car();
	const FVector At = Car.GetActorLocation();
	if ((Look -= Dt) <= 0.f)
	{
		Look = .3f;
		TArray<FLandToy> Here;
		if (TripSettings::bToys) Trip.Ground->ToysNear(At, SeenFrom, Here);
		for (int32 i = Live.Num() - 1; i >= 0; --i)
		{
			const int32 Same = Here.Find(Live[i].Toy);
			if (Same == INDEX_NONE)
			{
				if (Live[i].bMoved) Trip.Ground->Pose(Live[i].Toy, -1, FTransform::Identity);
				Live.RemoveAtSwap(i, EAllowShrinking::No);
			}
			else Here.RemoveAtSwap(Same, EAllowShrinking::No);
		}
		for (const FLandToy& T : Here) { FLive& L = Live.AddDefaulted_GetRef(); L.Toy = T; }
	}
	const bool bPuff = (Puffs -= Dt) <= 0.f;
	if (bPuff) Puffs = .06f;
	for (FLive& L : Live)
	{
		const FVector To = At - L.Toy.At;
		const float Away = float(To.Size2D()), Size = L.Toy.Of ? 1.f : FMath::Max(L.Toy.Scale / FMath::Max(Trip.Ground->Scenery().Models()[L.Toy.Model].Scale, .01f), .01f);
		const FTripToy* First = nullptr;
		for (const int32 k : Of[L.Toy.Model]) if (!Lines[k].IsIdle()) { First = &Lines[k]; break; }
		if (First)
		{
			const float Reach = First->Near * 100.f * Size;
			const bool bIn = Away < Reach && To.Z < (First->Do == EDo::Bounce ? 230. : 420.) && To.Z > -300.;
			if (bIn && !L.bIn && Clock - L.Hit > First->Again && Car.GetState().Velocity.SizeSquared() > 150. * 150.) SetOff(Trip, L);
			L.bIn = bIn;
			if (First->bPeople && Away < 7000.f && (L.PeopleIn -= Dt) <= 0.f)
			{
				// Somebody of the crowd on a trampoline flies just as well.
				L.PeopleIn = .35f;
				for (FSurfer* X : Trip.Crowd()->Gather(Flat(L.Toy.At), Reach * .8f))
				{
					if (X->bOurs || X->bDead || X->Info->bBoss || Trip.Crowd()->InAir(*X)) continue;
					FDamageFrom From;
					From.Weapon = First->Name; From.bEnvironment = true;
					Trip.Crowd()->Hurt(*X, X->MaxHealth * .12f * TripSettings::ToyCrowd, From);
					Trip.Crowd()->KnockDown(*X, FVector(Dice.FRandRange(-250.f, 250.f), Dice.FRandRange(-250.f, 250.f), First->Power * 75.f));
					++Flew;
					if (Clock - L.Hit > .8) L.Hit = FMath::Max(L.Hit, Clock - First->Again - .01);
				}
			}
			for (const int32 k : Of[L.Toy.Model]) if (const FTripToy& T = Lines[k]; T.Do == EDo::Spout && bPuff && Clock - L.Hit < T.Power)
			{
				const FVector Top = L.Toy.At + FVector(0., 0., 170. * L.Toy.Scale);
				for (int32 i = 0; i < 3; ++i)
				{
					const float A = Dice.FRand() * UE_TWO_PI, Out = Dice.FRandRange(60.f, 260.f);
					Trip.Fx()->Puff(Top, Dice.FRandRange(45.f, 95.f), i ? T.Color : FLinearColor(1.f, 1.f, .95f), .9f, .75f, .15f, FVector(FMath::Cos(A) * Out, FMath::Sin(A) * Out, Dice.FRandRange(700.f, 1250.f)));
				}
			}
		}
		if (!L.bLanded && Clock - L.Hit >= Flight)
		{
			L.bLanded = true;
			for (const int32 k : Of[L.Toy.Model]) if (const FTripToy& T = Lines[k]; T.Do == EDo::Fly)
			{
				const FVector2f There = Flat(L.Toy.At) + L.Away * T.Power * 100.f;
				const FVector Down(There.X, There.Y, Trip.FloorAt(There));
				Blast(Trip, T, Down, L.Away);
				Trip.Fx()->Burst(Down + FVector(0., 0., 120.), 16, .9f, T.Color, FLinearColor(1.f, .9f, .6f), .6f);
				Trip.Noise("KickerNut", Down, .7f, .8f);
			}
		}
		const bool bFar = !L.Toy.Of && Away > SeenFrom * .8f;
		Pose(Trip, L, bFar);
	}
}

bool FTripToys::Visit(ARoadTrip& Trip)
{
	if (!Trip.Ground || Trip.Ground->Scenery().Models().IsEmpty() || Of.IsEmpty()) return false;
	const TArray<FLandModel>& Models = Trip.Ground->Scenery().Models();
	const int32 Main = Trip.Land->MainLand();
	TArray<int32> Kinds;
	for (int32 i = 0; i < Models.Num(); ++i) if (Models[i].Zone == Main && Models[i].Kind != FLandModel::EKind::Giant && Models[i].Kind != FLandModel::EKind::Sight && Of[i].ContainsByPredicate([&](int32 k) { return !Lines[k].IsIdle(); })) Kinds.Add(i);
	const FVector Here = Trip.Car()->GetActorLocation();
	const FIntPoint Home(FMath::FloorToInt32(Here.X / FLandScenery::Tile), FMath::FloorToInt32(Here.Y / FLandScenery::Tile));
	for (int32 Try = 0; Try < Kinds.Num(); ++Try)
	{
		Seen = (Seen + 1) % Kinds.Num();
		for (int32 R = 0; R <= 8; ++R) for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
		{
			if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R) continue;
			TArray<FLandThing> Things;
			Trip.Ground->Scenery().OnTile(Home + FIntPoint(X, Y), TripSettings::Scenery, Things);
			for (const FLandThing& T : Things) if (T.Model == Kinds[Seen])
			{
				const FVector Front = FRotator(0., T.Yaw + 90., 0.).Vector(), P = T.At + Front * 2400.;
				const FVector Where(P.X, P.Y, Trip.Land->Height(FVector2D(P)) + 145.f);
				Trip.Ground->PrepareLanding(Where);
				Trip.Car()->PlaceAt(Where, -Front);
				Last = Models[T.Model].Name;
				return true;
			}
		}
	}
	return false;
}

namespace
{
	FTunePageMaker ToyPage(TEXT("Road Trip toys"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Things along the road react to the car"), "TripToys", [] { return TripSettings::bToys; }, [](bool b) { TripSettings::bToys = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Trampolines throw the car"), TEXT("x"), "TripToyPower", .1, 0, 3, 1,
			[] { return TripSettings::ToyPower; }, [](double V) { TripSettings::ToyPower = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("They hit the crowd"), TEXT("x"), "TripToyCrowd", .1, 0, 5, 1,
			[] { return TripSettings::ToyCrowd; }, [](double V) { TripSettings::ToyCrowd = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Go to the next kind in this land"), [Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) if (!R->Toys.Visit(*R)) Me->Say(TEXT("This land has none")); }, [Me]
		{
			const ARoadTrip* R = ARoadTrip::In(Me->World());
			return R && !R->Toys.Last.IsNone() ? FString::Printf(TEXT("%s, %d used, %d people flew"), *R->Toys.Last.ToString(), R->Toys.Used, R->Toys.Flew) : FString(TEXT("None yet"));
		}).Live();
	}, [](UWorld* World) { return ARoadTrip::In(World) != nullptr; });
}
