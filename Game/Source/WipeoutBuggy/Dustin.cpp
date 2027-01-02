#include "Dustin.h"
#include "MapKeep.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Finds.h"
#include "FxField.h"
#include "LootField.h"
#include "MapActors.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "Surprises.h"
#include "TowerActor.h"

namespace DustinFacts
{
	/** 1.2 m high in the art without his hose, so about as high as a buggy in the game. */
	static constexpr float OnGround = 2.1f, OnCarSize = 1.15f;
	static constexpr float FallSeconds = 0.8f, FallFrom = 3000.f, FlySeconds = 3.2f;
	/** The clips' lengths, from art/finds/dustin/README.md. */
	static constexpr float HopSeconds = 0.6f, BurpSeconds = 1.2f;
	/** The end of the hose while he sucks, ahead of and above his feet, in cm of the art. */
	static constexpr float HoseAhead = 56.f, HoseHigh = 205.f;
	/** The top of his belly in cm of the art, and how far ahead of the car the road stays in sight. */
	static constexpr float BellyHigh = 125.f, RoadAhead = 1200.f;
	/** Faded stars this close to each other count as one place, in cm. There are never more places than this. */
	static constexpr float Together = 600.f;
	static constexpr int32 MostPlaces = 150, MostFlow = 420;
	static const FLinearColor Pink(1.f, 0.07f, 0.32f), Gold(1.f, 0.62f, 0.08f), Air(0.75f, 0.95f, 1.f);

	struct FShow { FName Clip; const TCHAR* Text; float Seconds; bool bLoop; };
	static const TArray<FShow>& Shows()
	{
		static const TArray<FShow> List = { { "Dustin_Idle", TEXT("Sits there and sniffs"), 2.f, true }, { "Dustin_Hop", TEXT("Hops on the car"), HopSeconds, false }, { "Dustin_Suck_Loop", TEXT("Sucks"), 0.8f, true },
			{ "Dustin_Burp", TEXT("Burps"), BurpSeconds, false }, { "Dustin_Fly", TEXT("Flies off"), 0.5f, true } };
		return List;
	}
	static float Tuned(const TCHAR* Name) { return ASurprises::Num(Name); }
	static double Read(const FJsonObject& O, const TCHAR* Field, double Least, double Most)
	{
		double V = 0.0;
		return O.TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : FMath::Clamp(0.0, Least, Most);
	}
	static void Put(FJsonObject& O, const TCHAR* Field, double V) { O.SetNumberField(Field, FMath::RoundToDouble(V * 100.0) / 100.0); }
}
using namespace DustinFacts;

void FDustin::Reset(FRandomStream& Luck)
{
	*this = FDustin();
	Dice.Initialize(Luck.RandRange(1, 1000000));
}

// ---------------------------------------------------------------- when and where

void FDustin::Plan(const ARoundGame& Game)
{
	Rolled = Game.Wave();
	ComesIn = -1.f;
	if (!bOn || State != EState::Away || Rolled < FMath::RoundToInt(Tuned(TEXT("DustinFirstWave")))) return;
	if (LastWave > 0 && Rolled - LastWave <= FMath::RoundToInt(Tuned(TEXT("DustinRest")))) return;
	if (Dice.FRand() < Tuned(TEXT("DustinChance"))) ComesIn = Dice.FRandRange(5.f, 30.f);
}

bool FDustin::FindPlace(ARoundGame& Game, FVector& At) { return Place(Game, Dice, {}, At); }

bool FDustin::Place(ARoundGame& Game, FRandomStream& Dice, TConstArrayView<TPair<FVector2f, float>> Not, FVector& At)
{
	const TArray<FRoad>& Roads = Game.Map().Roads;
	const FWalkGrid& Grid = Game.Crowd()->Grid;
	const FVector2f Tank = Game.Map().Tank;
	const double Water = ADriveMap::WaterAt(Game.GetWorld());
	const int32 Open = FMath::Min(Game.RoadsOpen(), Roads.Num());
	if (Open < 1) return false;
	// What nobody should have to share: chests and the places they come down, and towers.
	TArray<TPair<FVector2f, float>> Taken;
	for (const TPair<FVector2f, float>& N : Not) Taken.Add(N);
	const auto Keep = [&Taken](const FVector& Of, float Metres) { Taken.Add({ FVector2f(Of.X, Of.Y), Metres * 100.f }); };
	for (const FTransform& T : Game.Loot()->AllPlaces()) Keep(T.GetLocation(), 25.f);
	for (const FChest& C : Game.Loot()->Chests()) Keep(C.At, 25.f);
	for (const ATowerActor* T : Game.AllTowers()) if (T) Keep(T->GetActorLocation(), 12.f);
	for (int32 i = 0; i < Game.Map().OwnSites; ++i) Keep(Game.Map().Sites[i].Where, 9.f);
	const AFinds* Finds = AFinds::Of(&Game);
	const FVector Car = Game.Car() ? Game.Car()->GetActorLocation() : FVector(Tank.X, Tank.Y, 0.);

	for (int32 Try = 0; Try < 160; ++Try)
	{
		const FRoad& R = Roads[Dice.RandRange(0, Open - 1)];
		if (R.Length() < 60.f) continue;
		// Off the road, so nobody gets him by accident. After many tries closer to it is fine too.
		const float Along = Dice.FRandRange(25.f, R.Length() - 20.f), Side = Dice.FRandRange(Try < 100 ? 900.f : 300.f, 2400.f) * (Dice.FRand() < 0.5f ? -1.f : 1.f);
		const FVector2f P = R.At(Along, Side);
		if (FVector2f::Distance(P, Tank) < 4000.f || FVector2f::Distance(P, FVector2f(Car.X, Car.Y)) < 5000.f) continue;
		if (Taken.ContainsByPredicate([&P](const TPair<FVector2f, float>& T) { return FVector2f::DistSquared(P, T.Key) < FMath::Square(T.Value); }) || (Finds && Finds->IsNear(P, 20.f))) continue;
		if (!Grid.IsLoaded()) { At = SmallTools::Put(Game, P, Car.Z + 500.f); return true; }
		// The car has to get there: free ground all the way from the road, never steeper than one in three.
		float Was = Grid.HeightAt(R.At(Along));
		bool bFree = Grid.CanWalk(R.At(Along));
		for (float S = 100.f; bFree && S <= FMath::Abs(Side); S += 100.f)
		{
			const FVector2f Q = R.At(Along, FMath::Sign(Side) * S);
			const float Z = Grid.HeightAt(Q);
			bFree = Grid.CanWalk(Q) && FMath::Abs(Z - Was) < 35.f;
			Was = Z;
		}
		// And it has to be flat, dry and roomy where he lands.
		for (int32 i = 0; bFree && i < 8; ++i) { const FVector2f Q = P + SmallTools::Way(i * 45.f) * 350.f; bFree = Grid.CanWalk(Q) && FMath::Abs(Grid.HeightAt(Q) - Was) < 90.f; }
		if (!bFree || Grid.Left(P) < 0.f || Was < Water + 30.) continue;
		At = FVector(P.X, P.Y, Game.Arms()->Floor(P, Was + 100.f));
		// The grid knows nothing of what hangs above it. Under a bridge he would land on top.
		if (FMath::Abs(At.Z - Was) > 120.) continue;
		return true;
	}
	return false;
}

void FDustin::Come(const ARoundGame& Game, const FVector& At)
{
	Pos = At;
	Left = Tuned(TEXT("DustinStaySeconds"));
	LastWave = FMath::Max(Game.Wave(), 1);
	ComesIn = -1.f;
	Set(EState::Falls);
}

void FDustin::Faded(const FVector& At, float Xp)
{
	FPlace* Best = nullptr; double Near = 1e18;
	for (FPlace& P : Gone) if (const double D = FVector::DistSquared(P.At, At); D < Near) { Near = D; Best = &P; }
	if (Best && (Near < FMath::Square(Together) || Gone.Num() >= MostPlaces)) { Best->Xp += Xp; ++Best->Count; }
	else Gone.Add({ At, Xp, 1 });
}

// ---------------------------------------------------------------- on the car

FTransform FDustin::OnCar(const ARoundGame& Game) const
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car) return FTransform(FPropArt::Facing(Yaw), Pos);
	const FCarModel& M = Car->Model();
	const FTransform T = Car->Drawn();
	return FTransform(T.GetRotation() * FPropArt::Facing(0.f), T.TransformPosition(M.Roof + FVector(0, 0, M.RoofSize.X - 6.f)));
}

float FDustin::Swollen() const { return 1.f + 0.55f * FMath::Clamp(Got / FMath::Max(Got + 60.f, 1.f), 0.f, 1.f) * FMath::Min(FlowAge, 1.f) + 0.08f * Bump; }

FVector FDustin::OnRoof(const ARoundGame& Game, float More) const
{
	const float Wanted = OnCarSize * FMath::Max(Tuned(TEXT("DustinSize")), 0.1f) * Swollen() * More;
	const ABuggyPawn* Car = Game.Car();
	if (!Car || !bLow) return FVector(Wanted);
	// From the camera to the road 12 m ahead of the car. His belly stays below that line. The hose is thin and may stick out.
	const FVector Foot = OnCar(Game).GetLocation(), Eye = Car->CameraSpot(), Ahead = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * RoadAhead;
	const FVector Line = Ahead - Eye;
	const double Far = Line.SizeSquared2D(), Along = (Foot.X - Eye.X) * Line.X + (Foot.Y - Eye.Y) * Line.Y;
	if (Far < 1. || Along <= 0. || Along >= Far) return FVector(Wanted); // he isn't in between, as when the driver looks back
	const float Fits = float(Eye.Z + Line.Z * Along / Far - Foot.Z) / BellyHigh;
	const float Tall = FMath::Min(Wanted, FMath::Max(Fits, OnCarSize * 0.4f)), Fat = FMath::Min(Wanted, Tall * 1.45f);
	return FVector(Fat, Fat, Tall);
}

FVector FDustin::Hose(const ARoundGame& Game) const
{
	const FTransform T = OnCar(Game);
	return T.GetLocation() + T.GetRotation().RotateVector(FVector(0, HoseAhead, HoseHigh) * OnRoof(Game));
}

bool FDustin::Touches(const ARoundGame& Game) const
{
	// The same reach as for a chest.
	const ABuggyPawn* Car = Game.Car();
	if (!Car || Game.IsOver() || Game.Loot()->IsPicking()) return false;
	const FVector To = Car->GetActorLocation() - Pos;
	return To.Size2D() < 500. + 60. * (Car->GetSize() - 1.f) && FMath::Abs(To.Z) < 420.;
}

void FDustin::AddFlow(const FVector& From, float Xp, float Arrives)
{
	FFlow F;
	F.From = F.At = From; F.Xp = Xp;
	F.Seconds = FMath::Min(Arrives, 1.7f); F.Wait = Arrives - F.Seconds;
	F.Turn = Dice.FRandRange(0.f, 2.f * PI);
	Flow.Add(F);
}

void FDustin::Fetch(ARoundGame& Game)
{
	Flow.Reset();
	FlowAge = Got = Bump = SoundRest = 0.f;
	++Visits;
	struct FFrom { FVector At; float Xp; double Far; };
	TArray<FFrom> All;
	const FVector C = Game.Car()->GetActorLocation();
	for (int32 i = Game.Drops.Num() - 1; i >= 0; --i)
	{
		const FXpDrop& D = Game.Drops[i];
		if (D.Fly >= 0.f) continue;
		All.Add({ D.At, D.Xp, FVector::DistSquared2D(D.At, C) });
		Game.Drops.RemoveAtSwap(i);
	}
	// What faded comes back out of the ground where it was, in a few stars per place.
	const float Share = FMath::Max(Tuned(TEXT("DustinFadedShare")), 0.f);
	const int32 Most = FMath::Max((MostFlow - All.Num()) / FMath::Max(Gone.Num(), 1), 1);
	if (Share > 0.f) for (const FPlace& P : Gone)
	{
		const int32 N = FMath::Clamp(P.Count, 1, FMath::Min(Most, 4));
		for (int32 k = 0; k < N; ++k)
		{
			const FVector2f Off = N > 1 ? SmallTools::Way(k * 360.f / N + (float)P.At.X) * 220.f : FVector2f::ZeroVector;
			const FVector At = P.At + FVector(Off.X, Off.Y, 0);
			All.Add({ At, P.Xp * Share / N, FVector::DistSquared2D(At, C) });
		}
	}
	Gone.Reset();
	// The closest come first, one after the other, so it is a river and not one big heap.
	All.Sort([](const FFrom& A, const FFrom& B) { return A.Far < B.Far; });
	const float First = HopSeconds + 0.35f, Long = FMath::Max(Tuned(TEXT("DustinSuckSeconds")), 0.5f);
	for (int32 i = 0; i < All.Num(); ++i) AddFlow(All[i].At, All[i].Xp, First + Long * (i + 0.5f) / All.Num());
	FlowStart = FMath::Max(Flow.Num(), 1);
	Turned = FPropArt::Facing(Yaw);
	Set(EState::Hops);
	Game.Noise2D("DustinHop");
	Game.Fx()->Confetti(Pos + FVector(0, 0, 80), 50);
	Game.Fx()->Ring(Pos, 900.f, Pink, 0.6f);
	SmallTools::Shout(Game, TEXT("Dustin time"), All.Num() ? TEXT("All XP comes to you") : TEXT("Nothing to clean up"));
}

void FDustin::MoveFlow(ARoundGame& Game, float Dt)
{
	const FVector To = Hose(Game);
	int32 Came = 0;
	float In = 0.f;
	for (int32 i = Flow.Num() - 1; i >= 0; --i)
	{
		FFlow& F = Flow[i];
		const float A = FMath::Clamp((FlowAge - F.Wait) / F.Seconds, 0.f, 1.f);
		if (A <= 0.f) continue;
		if (A >= 1.f)
		{
			In += F.Xp; ++Came;
			Flow.RemoveAtSwap(i);
			continue;
		}
		// Slow off the ground, in an arc, and around and around as it gets closer.
		const FVector Line = To - F.From;
		const double Far = Line.Size();
		const FVector Ahead = Far > 1. ? Line / Far : FVector::UpVector, Across = FVector::CrossProduct(FVector::UpVector, Ahead).GetSafeNormal(), Over = FVector::CrossProduct(Ahead, Across);
		const float Wide = float(FMath::Min(Far * 0.12, 420.)) * FMath::Sin(A * PI), Turn = F.Turn + A * A * 11.f;
		F.At = F.From + Line * (A * A) + FVector(0, 0, FMath::Min(Far * 0.16, 1300.) * FMath::Sin(A * PI)) + (Across * FMath::Cos(Turn) + Over * FMath::Sin(Turn)) * Wide;
	}
	if (!Came) return;
	Got += In;
	Game.TakeStars(In, Came);
	Bump = 1.f;
	if (SoundRest <= 0.f)
	{
		// Higher and higher, the fuller he gets.
		SoundRest = 0.07f;
		Game.Noise("DustinGulp", To, 1.f, 0.85f + 0.75f * (1.f - float(Flow.Num()) / FlowStart));
	}
}

void FDustin::FlyOff(ARoundGame& Game, bool bFull)
{
	if (const ABuggyPawn* Car = Game.Car(); Car && bFull)
	{
		const FTransform T = OnCar(Game);
		Pos = T.GetLocation(); Turned = T.GetRotation(); FlewAt = OnRoof(Game);
		Go = Car->GetState().Velocity * 0.6;
	}
	else { Turned = FPropArt::Facing(Yaw); Go = FVector::ZeroVector; }
	Set(EState::Flies);
	Game.Noise("DustinFlies", Pos);
}

// ---------------------------------------------------------------- his life, step by step

void FDustin::Advance(ARoundGame& Game, float Dt)
{
	Age += Dt;
	SoundRest -= Dt;
	Bump = FMath::Max(Bump - Dt * 6.f, 0.f);
	if (Game.GetPhase() == ERoundPhase::Fighting && Game.Wave() != Rolled) Plan(Game);
	if (ComesIn >= 0.f && State == EState::Away && !Game.IsOver() && (ComesIn -= Dt) < 0.f)
	{
		if (FVector At; bOn && FindPlace(Game, At)) Come(Game, At);
		else ComesIn = -1.f;
	}
	const ABuggyPawn* Car = Game.Car();
	switch (State)
	{
	case EState::Falls:
		if (Game.IsOver()) { Set(EState::Away); break; }
		if (Age < FallSeconds) break;
		Set(EState::Sits);
		Game.Noise("DustinLands", Pos);
		Game.Noise2D("DustinHere", 0.8f);
		Game.Fx()->Burst(Pos, 14, 0.9f, FLinearColor(0.7f, 0.5f, 0.3f), Pink, 0.4f);
		Game.Fx()->Ring(Pos, 600.f, Pink, 0.6f);
		SmallTools::Shout(Game, TEXT("Dustin is here"), TEXT("Fetch him, and he sucks in all XP"));
		break;
	case EState::Sits:
		// He floats when the water comes: that's what the swim ring is for.
		Pos.Z = FMath::Max(Pos.Z, ADriveMap::WaterAt(Game.GetWorld()));
		if (Car) Yaw += FMath::FindDeltaAngleDegrees(Yaw, float((Car->GetActorLocation() - Pos).Rotation().Yaw)) * FMath::Min(Dt * 4.f, 1.f);
		if (Touches(Game)) { Fetch(Game); break; }
		if (Game.GetPhase() == ERoundPhase::Fighting) Left -= Dt; // a break costs no time
		if (Left <= 0.f || Game.IsOver()) FlyOff(Game, false);
		break;
	case EState::Hops:
	case EState::Sucks:
		if (Game.IsOver()) { Game.Arms()->Loops.FindOrAdd("mother_vacuum_loop") = 0.f; Flow.Reset(); FlyOff(Game, false); break; }
		FlowAge += Dt;
		if (State == EState::Hops && Age >= HopSeconds) Set(EState::Sucks);
		// Whoever falls right now pays into the hose too.
		if (FlowAge < HopSeconds + Tuned(TEXT("DustinSuckSeconds")))
			for (int32 i = Game.Drops.Num() - 1; i >= 0; --i) if (Game.Drops[i].Fly < 0.f && Flow.Num() < MostFlow)
			{
				AddFlow(Game.Drops[i].At, Game.Drops[i].Xp, 1.f);
				Flow.Last().Wait = FlowAge;
				Game.Drops.RemoveAtSwap(i);
			}
		MoveFlow(Game, Dt);
		Game.Arms()->Loops.FindOrAdd("mother_vacuum_loop") = State == EState::Sucks ? 1.f : 0.f;
		if (State == EState::Sucks && Flow.IsEmpty())
		{
			LastGot = Got;
			Game.Arms()->Loops.FindOrAdd("mother_vacuum_loop") = 0.f;
			Set(EState::Burps);
			Game.Noise2D("DustinBurp");
			if (Got >= 1.f) SmallTools::Shout(Game, TEXT("Burp"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Got)));
		}
		break;
	case EState::Burps:
		if (Game.IsOver()) { FlyOff(Game, false); break; }
		if (Age - Dt < 0.45f && Age >= 0.45f) Game.Fx()->Puff(Hose(Game), 160.f, Gold, 0.7f, 0.5f, 0.3f, FVector(0, 0, 500));
		if (Age >= BurpSeconds) FlyOff(Game, true);
		break;
	case EState::Flies: if (Age >= FlySeconds) { Game.Fx()->Burst(Pos, 10, 0.6f, Pink, Gold, 0.4f); Set(EState::Away); } break;
	default: break;
	}
}

// ---------------------------------------------------------------- what you see

void FDustin::EachStar(TFunctionRef<void(const FVector&)> Do) const { if (IsSucking()) for (const FFlow& F : Flow) Do(F.At); }

void FDustin::Draw(ARoundGame& Game, FPropArt& Art)
{
	if (State == EState::Away) return;
	AFxField* Fx = Game.Fx();
	const double Clock = Game.Crowd()->Clock();
	const bool bArt = Art.Has("Dustin");
	const float Big = FMath::Max(Tuned(TEXT("DustinSize")), 0.1f);
	const auto Show = [&](FName Clip, float Time, const FTransform& At, float Flash = 0.f, float Fade = 1.f)
	{
		if (bArt) Art.Put("Dustin", At, Clip, Time, &Memo, Fade, Flash);
		else Fx->Star(At.GetLocation() + At.GetRotation().RotateVector(FVector(0, 0, 90)), float(FMath::Fmod(Clock * 160.0, 360.0)), 3.2f * float(At.GetScale3D().Z), true);
	};
	switch (State)
	{
	case EState::Falls:
	{
		const float A = FMath::Min(Age / FallSeconds, 1.f);
		Show("Dustin_Idle", Age, FTransform(FPropArt::Facing(Yaw + Age * 500.f), Pos + FVector(0, 0, FallFrom * (1.f - A * A)), FVector(0.9f, 0.9f, 1.25f) * (OnGround * Big)));
		break;
	}
	case EState::Sits:
	{
		const float Wobble = FMath::Exp(-Age * 6.f) * FMath::Cos(Age * 24.f), Hurry = Left < 10.f ? float(FMath::Abs(FMath::Sin(Clock * (Left < 4.f ? 11.0 : 7.0)))) : 0.f;
		Show("Dustin_Idle", Age * (Left < 10.f ? 2.f : 1.f), FTransform(FPropArt::Facing(Yaw), Pos + FVector(0, 0, 45.f * Hurry), FVector(1.f + 0.3f * Wobble, 1.f + 0.3f * Wobble, 1.f - 0.4f * Wobble) * (OnGround * Big)),
			Left < 4.f && FMath::Frac(Clock * 4.0) > 0.5 ? 0.35f : 0.f);
		// The same kind of light as over a chest, in pink. It burns down with his time.
		const double Eye = Game.Car() ? FVector::Dist2D(Pos, Game.Car()->GetActorLocation()) : 0.;
		const float Fade = FMath::Clamp(FMath::Min(Age * 2.f, Left), 0.f, 1.f), Wide = FMath::Clamp(float(Eye) / 90.f, 34.f, 230.f) * (1.f + 0.18f * float(FMath::Sin(Clock * 3.0))) * Fade;
		const FVector Low = Pos + FVector(0, 0, 200), Top = Low + FVector(0, 0, 5200.f * (0.12f + 0.88f * FMath::Clamp(Left / FMath::Max(Tuned(TEXT("DustinStaySeconds")), 1.f), 0.f, 1.f)));
		Fx->Beam(Low, Top, Wide, Pink, 2.4f);
		// Small stars run down the light and into his hose, so everybody sees what he does.
		const float StarSpin = float(FMath::Fmod(Clock * 200.0, 360.0));
		for (int32 k = 0; k < 5; ++k)
		{
			const float H = 1.f - float(FMath::Frac(Clock * 0.6 + k / 5.0)), Turn = float(FMath::Fmod(Clock * 5.0, 2.0 * PI)) + k * 2.4f;
			Fx->Star(Low + FVector(FMath::Cos(Turn) * 260.f * H, FMath::Sin(Turn) * 260.f * H, H * 900.f), StarSpin, 1.5f * Fade, false);
		}
		break;
	}
	case EState::Hops:
	case EState::Sucks:
	case EState::Burps:
	{
		FTransform T = OnCar(Game);
		FVector Scale = OnRoof(Game, State == EState::Burps ? FMath::Lerp(1.f, 1.1f, FMath::Clamp(Age / 0.4f, 0.f, 1.f)) : 1.f);
		if (State == EState::Hops)
		{
			const float A = FMath::Clamp(Age / HopSeconds, 0.f, 1.f);
			T.SetLocation(FMath::Lerp(Pos, T.GetLocation(), A) + FVector(0, 0, 420.f * FMath::Sin(A * PI)));
			T.SetRotation(FQuat::Slerp(Turned, T.GetRotation(), A));
			Scale = FMath::Lerp(FVector(OnGround * Big), OnRoof(Game), A);
		}
		T.SetScale3D(Scale);
		Show(State == EState::Hops ? FName("Dustin_Hop") : State == EState::Sucks ? FName("Dustin_Suck_Loop") : FName("Dustin_Burp"), Age, T);
		if (State != EState::Sucks) break;
		// The wind around his hose: three lines that wind down into it.
		const FVector End = Hose(Game);
		for (int32 k = 0; k < 3; ++k)
		{
			FVector Was = End;
			for (int32 s = 1; s <= 9; ++s)
			{
				const float H = s / 9.f, Turn = k * 2.1f + float(FMath::Fmod(Clock * 13.0, 2.0 * PI)) - H * 5.f, R = 40.f + 420.f * H * H;
				const FVector Next = End + FVector(FMath::Cos(Turn) * R, FMath::Sin(Turn) * R, 620.f * H);
				Fx->Beam(Was, Next, 9.f * (1.f - 0.7f * H), Air, 0.9f);
				Was = Next;
			}
		}
		break;
	}
	case EState::Flies:
	{
		// Like a balloon that somebody let go: up, around, and smaller and smaller.
		const float A = FMath::Clamp(Age / FlySeconds, 0.f, 1.f), Turn = Age * (5.f + 5.f * A) + Yaw, Loop = 620.f * FMath::Min(Age * 1.5f, 1.f) * (1.f - 0.4f * A);
		const FVector At = Pos + Go * Age + FVector(FMath::Cos(Turn) * Loop - FMath::Cos(Yaw) * Loop, FMath::Sin(Turn) * Loop - FMath::Sin(Yaw) * Loop, 700.f * Age + 700.f * Age * Age + 260.f * FMath::Sin(Age * 8.f) * FMath::Min(Age, 1.f));
		const FQuat Spin = FQuat(FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0), FMath::Sin(Age * 9.f) * 1.1f) * FQuat(FVector::UpVector, Turn) * Turned;
		// The car drives on below him, so the camera may come close. There he gets see-through.
		const float Off = Game.Car() ? float(FVector::Dist(Game.Car()->CameraSpot(), At)) : 1.e6f;
		Show("Dustin_Fly", Age, FTransform(Spin, At, FMath::Lerp(Got > 0.f ? FlewAt : FVector(OnGround * Big), FVector(0.45f * Big), A)), 0.f, bLow ? FMath::GetMappedRangeValueClamped(FVector2f(350.f, 1000.f), FVector2f(0.1f, 1.f), Off) : 1.f);
		if (!Game.GetWorld()->IsPaused() && (FlyPuffAt < 0.f || Age < FlyPuffAt || Age - FlyPuffAt >= 0.03f)) { FlyPuffAt = Age; Fx->Puff(At, 70.f * (1.f - A), Air, 0.45f, 0.5f); }
		break;
	}
	case EState::Shows:
	{
		const FShow& S = Shows()[FMath::Clamp(Shown, 0, Shows().Num() - 1)];
		// Those that play once wait a second and start again.
		Show(S.Clip, S.bLoop ? Age : FMath::Min(FMath::Fmod(Age, S.Seconds + 1.f), S.Seconds), FTransform(FPropArt::Facing(Yaw), Pos, FVector(OnGround * Big)));
		break;
	}
	default: break;
	}
	if (!IsSucking()) return;
	for (const FFlow& F : Flow)
	{
		// Those that are still waiting shake. What faded pops out of the ground first.
		const float A = (FlowAge - F.Wait) / F.Seconds, Pop = FMath::Clamp(FlowAge * 4.f, 0.f, 1.f);
		const FVector Shake = A > 0.f ? FVector::ZeroVector : FVector(0, 0, 70.f + 40.f * float(FMath::Abs(FMath::Sin(Clock * 9.0 + F.Turn))));
		Fx->Star(F.At + Shake, float(FMath::Fmod(Clock * (A > 0.f ? 500.0 : 150.0), 360.0)) + F.Turn * 57.f, (1.7f - 0.7f * FMath::Clamp(A, 0.f, 1.f)) * Pop, false);
	}
}

// ---------------------------------------------------------------- the saved round

void FDustin::KeepVisit(FMapKeep& K)
{
	int32 Phase = int32(State);
	K(TEXT("phase"), Phase, int32(EState::Falls), int32(EState::Flies));
	if (K.Reads()) State = EState(Phase);
	K(TEXT("age"), Age, 0.f); K(TEXT("left"), Left); K(TEXT("yaw"), Yaw);
	K(TEXT("pos"), Pos); K(TEXT("go"), Go); K(TEXT("turned"), Turned); K(TEXT("flewAt"), FlewAt);
	K(TEXT("flowAge"), FlowAge, 0.f); K(TEXT("got"), Got, 0.f); K(TEXT("start"), FlowStart, 1, 65536);
	K(TEXT("bump"), Bump, 0.f, 1.f); K(TEXT("soundRest"), SoundRest);
	K.List(TEXT("flow"), Flow, [](FMapKeep& One, FFlow& F)
	{
		if (One.Reads()) F.From = F.At = FVector::ZeroVector;
		One(TEXT("from"), F.From); One(TEXT("at"), F.At); One(TEXT("xp"), F.Xp, 0.f, 1e6f);
		One(TEXT("wait"), F.Wait); One(TEXT("seconds"), F.Seconds, .001f, 60.f); One(TEXT("turn"), F.Turn);
	}, 65536);
}

void FDustin::Save(FJsonObject& Into) const
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("lastWave"), LastWave); O->SetNumberField(TEXT("rolled"), Rolled);
	O->SetNumberField(TEXT("dice"), Dice.GetCurrentSeed());
	Put(*O, TEXT("comesIn"), ComesIn);
	if (State != EState::Away && State != EState::Shows)
	{
		const auto Visit = MakeShared<FJsonObject>();
		FMapKeep Write(Visit, false);
		FDustin Copy = *this;
		Copy.KeepVisit(Write);
		O->SetObjectField(TEXT("visit"), Visit);
	}
	// Earlier readers still pay the outstanding XP immediately.
	float Owed = 0.f;
	if (IsSucking()) for (const FFlow& F : Flow) Owed += F.Xp;
	if (Owed > 0.f) Put(*O, TEXT("owed"), Owed);
	if (IsWaiting()) { Put(*O, TEXT("x"), Pos.X); Put(*O, TEXT("y"), Pos.Y); Put(*O, TEXT("z"), Pos.Z); Put(*O, TEXT("left"), FMath::Max(Left, 1.f)); }
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FPlace& P : Gone)
	{
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		Put(*One, TEXT("x"), P.At.X); Put(*One, TEXT("y"), P.At.Y); Put(*One, TEXT("z"), P.At.Z); Put(*One, TEXT("xp"), P.Xp);
		One->SetNumberField(TEXT("n"), P.Count);
		List.Add(MakeShared<FJsonValueObject>(One));
	}
	O->SetArrayField(TEXT("faded"), List);
	Into.SetObjectField(TEXT("dustin"), O);
}

void FDustin::Load(ARoundGame& Game, const FJsonObject& From)
{
	const TSharedPtr<FJsonObject>* Found = nullptr;
	if (!From.TryGetObjectField(TEXT("dustin"), Found) || !Found || !Found->IsValid()) return; // a round from before he existed
	const FJsonObject& O = **Found;
	constexpr double Far = 1000000.0;
	LastWave = FMath::RoundToInt32(Read(O, TEXT("lastWave"), 0., 100000.)); Rolled = FMath::RoundToInt32(Read(O, TEXT("rolled"), 0., 100000.));
	ComesIn = O.HasField(TEXT("comesIn")) ? float(Read(O, TEXT("comesIn"), -1., 60.)) : -1.f;
	if (double V = 0.0; O.TryGetNumberField(TEXT("dice"), V) && FMath::IsFinite(V))
		Dice.Initialize((int32)FMath::RoundToInt64(FMath::Clamp(V, double(MIN_int32), double(MAX_int32))));
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (O.TryGetArrayField(TEXT("faded"), List)) for (const TSharedPtr<FJsonValue>& V : *List)
	{
		const TSharedPtr<FJsonObject>* One = nullptr;
		if (Gone.Num() >= MostPlaces || !V.IsValid() || !V->TryGetObject(One) || !One) continue;
		Gone.Add({ FVector(Read(**One, TEXT("x"), -Far, Far), Read(**One, TEXT("y"), -Far, Far), Read(**One, TEXT("z"), -Far, Far)), float(Read(**One, TEXT("xp"), 0., 100000.)), FMath::RoundToInt32(Read(**One, TEXT("n"), 1., 10000.)) });
	}
	const TSharedPtr<FJsonObject>* Visit = nullptr;
	if (O.TryGetObjectField(TEXT("visit"), Visit) && *Visit && (*Visit)->HasField(TEXT("phase")) && (*Visit)->HasField(TEXT("flow")))
	{
		FMapKeep LoadVisit(Visit->ToSharedRef(), true);
		KeepVisit(LoadVisit);
		return;
	}
	if (const float Owed = float(Read(O, TEXT("owed"), 0., 100000.)); Owed > 0.f) Game.TakeStars(Owed, 0);
	if (!O.HasField(TEXT("left"))) return;
	Pos = FVector(Read(O, TEXT("x"), -Far, Far), Read(O, TEXT("y"), -Far, Far), Read(O, TEXT("z"), -Far, Far));
	Left = float(Read(O, TEXT("left"), 1., 1000.));
	Set(EState::Sits);
	Age = 1.f;
}

// ---------------------------------------------------------------- for the F1 menu

void FDustin::PutAhead(ARoundGame& Game)
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car || Game.IsOver() || IsSucking()) return;
	const FVector At = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * 2500.;
	const int32 Was = LastWave;
	Come(Game, FVector(At.X, At.Y, Game.Arms()->Floor(FVector2f(At.X, At.Y), At.Z)));
	LastWave = Was; // trying him out doesn't cost the real one
}

void FDustin::PutSomewhere(ARoundGame& Game)
{
	const int32 Was = LastWave;
	if (FVector At; !Game.IsOver() && !IsSucking() && FindPlace(Game, At)) { Come(Game, At); LastWave = Was; }
}

void FDustin::FetchNow(ARoundGame& Game)
{
	if (!Game.Car() || Game.IsOver() || IsSucking()) return;
	if (!IsWaiting()) { const FVector At = Game.Car()->GetActorLocation() + Game.Car()->GetActorForwardVector().GetSafeNormal2D() * 700.; Pos = FVector(At.X, At.Y, Game.Arms()->Floor(FVector2f(At.X, At.Y), At.Z)); }
	Fetch(Game);
}

void FDustin::Scatter(ARoundGame& Game, int32 Count)
{
	const TArray<FRoad>& Roads = Game.Map().Roads;
	const int32 Open = FMath::Min(Game.RoadsOpen(), Roads.Num());
	// Called without a Dustin, so with the surprises' dice and not his own.
	const FRandomStream& Dice = SmallTools::Luck(Game);
	for (int32 i = 0; i < Count && Open > 0; ++i)
	{
		const FRoad& R = Roads[Dice.RandRange(0, Open - 1)];
		const FVector2f P = R.At(Dice.FRandRange(5.f, FMath::Max(R.Length() - 5.f, 6.f)), Dice.FRandRange(-600.f, 600.f));
		Game.DropXp(SmallTools::Put(Game, P, Game.Crowd()->Grid.IsLoaded() ? Game.Crowd()->Grid.HeightAt(P) + 100.f : 1500.f), 5.f);
	}
}

void FDustin::ShowClip(ARoundGame& Game, int32 Which)
{
	if (!Game.Car() || IsSucking()) return;
	Shown = Which;
	const FVector C = Game.Car()->GetActorLocation(), At = C + Game.Car()->GetActorForwardVector().GetSafeNormal2D() * 1100.;
	Pos = FVector(At.X, At.Y, Game.Arms()->Floor(FVector2f(At.X, At.Y), At.Z));
	Yaw = float((C - Pos).Rotation().Yaw) + 25.f;
	Set(EState::Shows);
}

TArray<FString> FDustin::ClipNames()
{
	TArray<FString> Out;
	for (const FShow& S : Shows()) Out.Add(S.Text);
	return Out;
}

FString FDustin::Told(const ARoundGame& Game) const
{
	switch (State)
	{
	case EState::Falls: case EState::Sits: return FString::Printf(TEXT("waits for you, %d s left"), FMath::CeilToInt(Left));
	case EState::Hops: case EState::Sucks: return FString::Printf(TEXT("sucks, %d stars to go"), Flow.Num());
	case EState::Burps: return TEXT("burps");
	case EState::Flies: return TEXT("flies off");
	case EState::Shows: return TEXT("shows a clip");
	default: break;
	}
	if (!bOn) return TEXT("switched off");
	if (ComesIn >= 0.f) return FString::Printf(TEXT("comes in %d s"), FMath::CeilToInt(ComesIn));
	const int32 Next = FMath::Max3(FMath::RoundToInt(Tuned(TEXT("DustinFirstWave"))), Game.Wave() + 1, LastWave > 0 ? LastWave + FMath::RoundToInt(Tuned(TEXT("DustinRest"))) + 1 : 0);
	return FString::Printf(TEXT("maybe in wave %d"), Next);
}

FString FDustin::ToldXp(const ARoundGame& Game) const
{
	float Lies = 0.f, Lost = 0.f;
	for (const FXpDrop& D : Game.Stars()) if (D.Fly < 0.f) Lies += D.Xp;
	for (const FPlace& P : Gone) Lost += P.Xp;
	const FString Now = FString::Printf(TEXT("%d XP: %d lie there, %d of %d faded"), FMath::RoundToInt(Lies + Lost * Tuned(TEXT("DustinFadedShare"))), FMath::RoundToInt(Lies), FMath::RoundToInt(Lost * Tuned(TEXT("DustinFadedShare"))), FMath::RoundToInt(Lost));
	return Visits ? Now + FString::Printf(TEXT(". Last time %d"), FMath::RoundToInt(LastGot)) : Now;
}
