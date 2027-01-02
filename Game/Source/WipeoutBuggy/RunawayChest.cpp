#include "RunawayChest.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "LootField.h"
#include "MapActors.h"
#include "Misc/App.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TowerActor.h"

namespace RunawayFacts
{
	/** Like the normal chest. */
	static constexpr float ChestSize = 1.7f;
	static constexpr float Fps = 30.f;
	/** The clips' own frames, from art/finds/runaway-chest/README.md. */
	static constexpr float TurnFrom = 8.f, TurnTo = 13.f, NoticeEnds = 20.f, SkidFrom = 7.f, SkidTo = 13.f, SkidEnds = 25.f, TripEnds = 49.f, DigEnds = 103.f;
	/** One foot comes down every so many frames, and at this speed the feet grip the ground. */
	static constexpr float StepEvery = 8.f, StrideSpeed = 1230.f;
	/** How far it looks ahead when it picks a way, and in which steps. */
	static constexpr float LookAhead = 1800.f, LookStep = 150.f;
	/** Sharper turns than this, in degrees, are a skid. */
	static constexpr float SkidsFrom = 45.f;
	static const FLinearColor Light(0.45f, 0.13f, 1.f), Dust(0.86f, 0.72f, 0.5f), Gold(1.f, 0.7f, 0.12f);

	struct FShow { FName Clip; const TCHAR* Text; float Frames; bool bLoop; FName Extra; };
	static const TArray<FShow>& Shows()
	{
		static const TArray<FShow> List = { { "Chest_Sit", TEXT("Sits, like a normal chest"), 61.f, true, NAME_None }, { "Chest_Notice", TEXT("Notices you"), NoticeEnds, false, NAME_None }, { "Chest_Run", TEXT("Runs"), 17.f, true, NAME_None },
			{ "Chest_Skid", TEXT("Sharp turn"), SkidEnds, false, NAME_None }, { "Chest_Trip", TEXT("Trips"), TripEnds, false, "Spill" }, { "Chest_Spilled", TEXT("Lies there"), 73.f, true, "Spill" }, { "Chest_Dig", TEXT("Digs itself in"), DigEnds, false, "Sand" } };
		return List;
	}
	/** Frame 1 is the first. */
	static float FrameAt(float Seconds) { return Seconds * Fps + 1.f; }
	static float Smooth(float V) { V = FMath::Clamp(V, 0.f, 1.f); return V * V * (3.f - 2.f * V); }
	static FVector2f Way(float Degrees) { const float A = FMath::DegreesToRadians(Degrees); return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
	static float DegreesOf(const FVector2f& V) { return FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X)); }
	static float Num(const TCHAR* Name) { return ASurprises::Num(Name); }
	/** Turned this way and leaning with the ground. Measured a little wider than for small things, because what falls out reaches 8 m. */
	static FQuat OnGround(const ARoundGame& Game, const FVector& At, float Yaw)
	{
		const AArsenal& Arms = *Game.Arms();
		constexpr float D = 250.f;
		const FVector2f P(At.X, At.Y);
		const float X = Arms.Floor(P + FVector2f(D, 0), At.Z) - Arms.Floor(P - FVector2f(D, 0), At.Z), Y = Arms.Floor(P + FVector2f(0, D), At.Z) - Arms.Floor(P - FVector2f(0, D), At.Z);
		// Beside a wall the difference is huge. Then it lies flat instead of standing up.
		const FVector Up = FMath::Abs(X) > 500.f || FMath::Abs(Y) > 500.f ? FVector::UpVector : FVector(-X, -Y, 2.f * D).GetSafeNormal();
		return FQuat::FindBetweenNormals(FVector::UpVector, Up) * FPropArt::Facing(Yaw);
	}

	/** Two digits are plenty, and what was read is written back exactly the same. */
	static void Put(FJsonObject& O, const TCHAR* Field, double V) { O.SetNumberField(Field, FMath::RoundToDouble(V * 100.0) / 100.0); }
	static double Read(const FJsonObject& O, const TCHAR* Field, double Least, double Most)
	{
		double V = 0.0;
		return O.TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : FMath::Clamp(0.0, Least, Most);
	}
}
using namespace RunawayFacts;

void FRunawayChest::ReadBounds(const ARoundGame& Game)
{
	bHasBounds = false;
	if (const UWorld* W = Game.GetWorld())
		if (TActorIterator<ADriveMap> It(W); It) { PlayMin = It->PlayMin; PlayMax = It->PlayMax; bHasBounds = true; }
}

void FRunawayChest::Reset(ARoundGame& Game, FRandomStream& Luck)
{
	const bool bHadArt = bArt;
	*this = FRunawayChest();
	bArt = bHadArt;
	ReadBounds(Game);
	Dice.Initialize(Luck.RandRange(1, 1000000));
	Later = Dice.RandRange(0, FMath::Max(FMath::RoundToInt(Num(TEXT("RunawayWaves"))) - 1, 0));
	Skip = Dice.RandRange(0, 1);
	Drawn = FApp::GetCurrentTime();
}

// ---------------------------------------------------------------- when and where

bool FRunawayChest::FitsWave(const ARoundGame& Game) const
{
	return Game.GetPhase() == ERoundPhase::Fighting && Game.Wave() >= FMath::RoundToInt(Num(TEXT("RunawayFirstWave"))) + Later && ASurprises::IsQuietWave(Game);
}

bool FRunawayChest::FitsPlace(ARoundGame& Game, const FVector& At) const
{
	// It needs room to run, so not on a roof, an island or right beside the tank.
	const FVector2f P(At.X, At.Y);
	if (FVector2f::Distance(P, Game.Map().Tank) < (Num(TEXT("RunawayTankMetres")) + 10.f) * 100.f) return false;
	float Z = At.Z;
	if (!CanStand(Game, P, Z, 200.f)) return false;
	int32 Open = 0;
	for (int32 i = 0; i < 8; ++i)
	{
		float H = Z, R = LookStep;
		while (R <= LookAhead && CanStand(Game, P + Way(i * 45.f) * R, H, 130.f)) R += LookStep;
		Open += R > LookAhead * 0.6f;
	}
	return Open >= 3;
}

void FRunawayChest::Mark(const FVector& At, bool bForced)
{
	Pos = At; bExtra = bForced;
	Set(EState::Sits);
}

void FRunawayChest::Watch(ARoundGame& Game, TArray<FChest>& Boxes)
{
	if (!bOn) { if (State == EState::Sits) Set(EState::Away); return; }
	if (!bArt) return;
	// The wave's own chests that started falling in this very step. Those of bosses, of the F1 menu and golden ones stay what they are.
	const double Clock = Game.Crowd()->Clock();
	if (State == EState::Away && !bUsed && FitsWave(Game))
		for (const FChest& B : Boxes)
		{
			if (B.Born < Clock || !B.bJump || B.bGold || !FitsPlace(Game, B.At)) continue;
			if (Skip > 0) { --Skip; continue; }
			Mark(B.At, false);
			break;
		}
	if (State != EState::Sits) return;

	const int32 Mine = Boxes.IndexOfByPredicate([this](const FChest& B) { return !B.bLeaving && FVector::Dist2D(B.At, Pos) < 10.; });
	if (Mine == INDEX_NONE)
	{
		// It hopped off before anybody came close. Another one gets its chance in the next wave.
		if (!bExtra) Later = FMath::Max(Later, Game.Wave() + 1 - FMath::RoundToInt(Num(TEXT("RunawayFirstWave"))));
		Set(EState::Away);
		return;
	}
	const FChest& Box = Boxes[Mine];
	const ABuggyPawn* Car = Game.Car();
	if (!Car || !Box.bLanded) return;
	const FVector To = Box.At - Car->GetActorLocation();
	if (FMath::Abs(To.Z) > 1500.) return; // on a bridge above it, or below
	// A fast car gets a longer warning, or it would be there before the chest is on its feet.
	const float Coming = FMath::Max(float(Car->GetState().Velocity | To.GetSafeNormal2D()), 0.f);
	const float Sees = FMath::Clamp(500.f + Coming * Num(TEXT("RunawayLeadSeconds")), Num(TEXT("RunawayNoticeMetres")) * 100.f, 7000.f);
	if (To.Size2D() > Sees) return;
	const FVector At = Box.At;
	const float Facing = Box.Yaw;
	Boxes.RemoveAt(Mine);
	Wake(Game, At, Facing);
}

// ---------------------------------------------------------------- running away

bool FRunawayChest::CanStand(ARoundGame& Game, const FVector2f& At, float& Z, float Step) const
{
	// Keep 5 m inside the car's playable bounds (same margin as Wildlife, and wider than DigIn's 2.6 m star ring).
	if (bHasBounds && (At.X < PlayMin.X + 500.f || At.Y < PlayMin.Y + 500.f || At.X > PlayMax.X - 500.f || At.Y > PlayMax.Y - 500.f)) return false;
	const FWalkGrid& Grid = Game.Crowd()->Grid;
	float H;
	if (Grid.IsLoaded())
	{
		if (!Grid.CanWalk(At)) return false;
		H = Grid.HeightAt(At);
	}
	else H = Game.Arms()->Floor(At, Z);
	if (FMath::Abs(H - Z) > Step) return false;
	Z = H;
	return true;
}

float FRunawayChest::FreeWay(ARoundGame& Game, const FVector2f& Dir) const
{
	const FVector2f P(Pos.X, Pos.Y);
	const float Keep = Num(TEXT("RunawayTankMetres")) * 100.f;
	const FVector2f& Tank = Game.Map().Tank;
	float Z = Pos.Z, TankWas = FVector2f::Distance(P, Tank);
	if (float Near = Pos.Z; !CanStand(Game, P + Dir * 60.f, Near, 220.f)) return 0.f; // right in front of its feet
	for (float R = LookStep; R <= LookAhead; R += LookStep)
	{
		const FVector2f Q = P + Dir * R;
		if (!CanStand(Game, Q, Z, R == LookStep ? 220.f : 130.f)) return R - LookStep;
		// Away from the tank is always fine, also from too close.
		const float ToTank = FVector2f::Distance(Q, Tank);
		if (ToTank < Keep && ToTank < TankWas) return R - LookStep;
		TankWas = ToTank;
		for (const ATowerActor* T : Game.AllTowers())
			if (T) if (const FVector H = T->GetActorLocation(); FVector2f::DistSquared(Q, FVector2f(H.X, H.Y)) < FMath::Square(550.f)) return R - LookStep;
	}
	return LookAhead;
}

void FRunawayChest::Think(ARoundGame& Game)
{
	const ABuggyPawn* Car = Game.Car();
	const FVector2f P(Pos.X, Pos.Y), Now = Way(Yaw);
	FVector2f Away = Now, From = P, Coming = FVector2f::ZeroVector;
	if (Car)
	{
		const FVector At = Car->GetActorLocation(), Fast = Car->GetState().Velocity;
		From = FVector2f(At.X, At.Y); Coming = FVector2f(Fast.X, Fast.Y);
		if (const FVector2f D = P - From - Coming * 0.35f; D.SizeSquared() > 100.f) Away = D.GetSafeNormal();
	}
	const float Run = Num(TEXT("RunawaySpeed")) * 100.f;
	float Best = -1e9f;
	for (int32 i = 0; i < 24; ++i)
	{
		const FVector2f D = Way(i * 15.f);
		const float Free = FreeWay(Game, D) / LookAhead;
		// A car is faster but turns worse. So it guesses where the car is in a moment and stays clear of that: far away it runs, and close by it jumps to the side.
		float Gap = 1400.f;
		if (Car) for (const float T : { 0.3f, 0.6f, 0.9f }) Gap = FMath::Min(Gap, FVector2f::Distance(P + D * (Run * T), From + Coming * T));
		// Room first, then the gap, then away from the car, and rather straight on than back and forth.
		const float Score = FMath::Min(Free, 0.7f) * 2.4f + Free * 0.3f + Gap / 1400.f * 3.f + (D | Away) * 0.5f + (D | Now) * 0.25f;
		if (Score > Best) { Best = Score; WantYaw = i * 15.f; }
	}
}

void FRunawayChest::Move(ARoundGame& Game, float Dt)
{
	const float Full = Num(TEXT("RunawaySpeed")) * 100.f;
	ThinkIn -= Dt; SkidRest -= Dt;
	if (ThinkIn <= 0.f)
	{
		// It gets tired, and looks around less and less often. So whoever stays on it gets it in the end.
		const float Tired = 1.f - FMath::Clamp(Left / FMath::Max(Num(TEXT("RunawaySeconds")), 0.1f), 0.f, 1.f);
		ThinkIn = Num(TEXT("RunawayThinkSeconds")) + Num(TEXT("RunawayTiredSeconds")) * Tired;
		Think(Game);
	}

	float Heading = Yaw;
	if (State == EState::Skids)
	{
		// Heels first: it slides on the old way, turns while it is nearly standing, and is off again.
		const float F = FrameAt(Age);
		Yaw = FromYaw + FMath::FindDeltaAngleDegrees(FromYaw, ToYaw) * Smooth((F - SkidFrom) / (SkidTo - SkidFrom));
		Heading = F < (SkidFrom + SkidTo) * 0.5f ? FromYaw : ToYaw;
		Speed = Full * (F < SkidTo ? FMath::Lerp(1.f, 0.25f, Smooth(F / SkidTo)) : FMath::Lerp(0.25f, 1.f, Smooth((F - SkidTo) / (SkidEnds - SkidTo))));
		if (F >= SkidEnds) { Set(EState::Runs); SkidRest = 0.7f; Steps = 0.f; }
	}
	else
	{
		const float Turn = FMath::FindDeltaAngleDegrees(Yaw, WantYaw), Most = Num(TEXT("RunawayTurn")) * Dt;
		if (FMath::Abs(Turn) > SkidsFrom && SkidRest <= 0.f && Speed > Full * 0.6f)
		{
			FromYaw = Yaw; ToYaw = WantYaw;
			Set(EState::Skids);
			Game.Noise("RunawaySkid", Pos);
			Game.Fx()->Puff(Pos + FVector(0, 0, 30), 90.f, Dust, 0.5f);
		}
		else Yaw = FRotator::NormalizeAxis(Yaw + FMath::Clamp(Turn, -Most, Most));
		Heading = Yaw;
		Speed = FMath::FInterpConstantTo(Speed, Full, Dt, Full * 4.f);
	}

	const FVector2f P(Pos.X, Pos.Y), Next = P + Way(Heading) * (Speed * Dt);
	float Z = Pos.Z;
	if (CanStand(Game, Next, Z, 220.f)) { Pos.X = Next.X; Pos.Y = Next.Y; Stuck = 0.f; }
	else
	{
		// Something is in the way: look again at once. If that doesn't help, it goes to the next free place, whatever that looks like.
		ThinkIn = 0.f; Stuck += Dt;
		if (Stuck > 0.35f && Game.Crowd()->Grid.IsLoaded())
			if (const FVector2f Out = Game.Crowd()->Grid.Escape(-1, P) - P; Out.SizeSquared() > 1.f)
			{
				const FVector2f Go = Out.GetSafeNormal() * FMath::Min(Speed * Dt, Out.Size());
				Pos.X += Go.X; Pos.Y += Go.Y;
				WantYaw = DegreesOf(Go);
			}
	}
	const double Ground = FMath::Max((double)Game.Crowd()->Ground(FVector2f(Pos.X, Pos.Y), Pos.Z), ADriveMap::WaterAt(Game.GetWorld()));
	if (FMath::Abs(Ground - Pos.Z) < 600.) Pos.Z = FMath::FInterpTo(Pos.Z, Ground, Dt, 16.f);

	// Bare feet, one slap for every step.
	if (State == EState::Runs)
	{
		const int32 Was = FMath::FloorToInt(Steps * Fps / StepEvery);
		Steps += Dt * Speed / StrideSpeed;
		if (FMath::FloorToInt(Steps * Fps / StepEvery) != Was)
		{
			Game.Noise("RunawayStep", Pos);
			Game.Fx()->Puff(Pos + FVector(0, 0, 15), 45.f, Dust, 0.35f, 0.5f);
		}
	}
}

bool FRunawayChest::Touches(const ARoundGame& Game) const
{
	// The same reach as for every chest.
	const ABuggyPawn* Car = Game.Car();
	if (!Car || Game.IsOver() || Game.Loot()->IsPicking()) return false; // one chest at a time
	const FVector To = Car->GetActorLocation() - Pos;
	return To.Size2D() < 500. + 60. * (Car->GetSize() - 1.f) && FMath::Abs(To.Z) < 420.;
}

// ---------------------------------------------------------------- its life, step by step

void FRunawayChest::Wake(ARoundGame& Game, const FVector& At, float Facing)
{
	Pos = At; Yaw = FromYaw = Facing; Speed = 0.f; Steps = 0.f;
	ThinkIn = SkidRest = Stuck = 0.f;
	Left = Num(TEXT("RunawaySeconds"));
	if (!bExtra) bUsed = true;
	Think(Game);
	ToYaw = WantYaw;
	Set(EState::Notices);
	Game.Noise("RunawayNotice", Pos);
}

void FRunawayChest::Advance(ARoundGame& Game, float Dt)
{
	if (State == EState::Lies)
	{
		if (Game.IsOver()) { Owed = 0; Set(EState::Away); return; }
		// Without its line in ALootField::Close, or after loading, the next pick opens here.
		if (Game.Loot()->IsPicking()) return;
		if (Owed > 0) OpenNext(Game);
		else { Age += Dt; if (Age > TripEnds / Fps) Vanish(Game); }
		return;
	}
	Age += Dt;
	switch (State)
	{
	case EState::Notices:
		Yaw = FromYaw + FMath::FindDeltaAngleDegrees(FromYaw, ToYaw) * Smooth((FrameAt(Age) - TurnFrom) / (TurnTo - TurnFrom));
		if (FrameAt(Age) >= NoticeEnds) { Speed = Num(TEXT("RunawaySpeed")) * 60.f; Yaw = ToYaw; Set(EState::Runs); }
		if (Touches(Game)) Catch(Game);
		break;
	case EState::Runs:
	case EState::Skids:
		Left -= Dt;
		Move(Game, Dt);
		if (Touches(Game)) Catch(Game);
		else if (Left <= 0.f || Game.IsOver()) DigIn(Game, !Game.IsOver());
		break;
	case EState::Digs: if (FrameAt(Age) >= DigEnds) Set(EState::Away); break;
	default: break;
	}
}

void FRunawayChest::Catch(ARoundGame& Game)
{
	Lean = OnGround(Game, Pos, Yaw);
	Owed = FMath::Max(FMath::RoundToInt(Num(TEXT("RunawayPicks"))), 1);
	Set(EState::Lies);
	++Game.Loot()->Opened;
	Game.Noise2D("RunawayTrip"); // in 2D, because the world stands still from here on
	OpenNext(Game);
}

void FRunawayChest::OpenNext(ARoundGame& Game)
{
	if (Game.IsOver()) { Owed = 0; return; }
	// When nothing is left to improve, a chest repairs the car and there is nothing to pick. Then the next one follows at once.
	while (Owed > 0 && !Game.Loot()->IsPicking()) { --Owed; Game.Loot()->Open(false); }
}

bool FRunawayChest::IsFirstPick() const { return Owed >= FMath::RoundToInt(Num(TEXT("RunawayPicks"))) - 1; }
void FRunawayChest::PickDone(ARoundGame& Game) { if (State == EState::Lies) OpenNext(Game); }

void FRunawayChest::Vanish(ARoundGame& Game)
{
	Game.Fx()->Confetti(Pos + FVector(0, 0, 80), 50);
	Game.Fx()->Foam(Pos + FVector(0, 0, 40), 1.f);
	Game.Noise("RunawayGone", Pos);
	Set(EState::Away);
}

void FRunawayChest::DigIn(ARoundGame& Game, bool bPays)
{
	Lean = OnGround(Game, Pos, Yaw);
	Set(EState::Digs);
	Game.Noise("RunawayDig", Pos);
	if (!bPays) return;
	++Game.Loot()->Missed;
	const float Worth = Num(TEXT("RunawayXp"));
	constexpr int32 Bits = 6;
	for (int32 i = 0; i < Bits && Worth > 0.f; ++i)
	{
		const FVector2f P = FVector2f(Pos.X, Pos.Y) + Way(i * 360.f / Bits) * 260.f;
		Game.DropXp(FVector(P.X, P.Y, Game.Crowd()->Ground(P, Pos.Z)), Worth / Bits);
	}
}

// ---------------------------------------------------------------- what you see

void FRunawayChest::Draw(ARoundGame& Game, FPropArt& Art)
{
	const double Real = FApp::GetCurrentTime();
	const float RealDt = FMath::Clamp(float(Real - Drawn), 0.f, 0.05f);
	Drawn = Real;
	bArt = Art.Has("RunawayChest");
	if (!bArt || State == EState::Away) return;
	// Loaded while it still sits there, so nothing is missing when it jumps up.
	if (State == EState::Sits) { if (Age == 0.f) { Age = 1.f; for (const FName N : { FName("RunawayChest"), FName("Spill"), FName("Sand") }) if (Art.Has(N)) Art.Need(N); } return; }

	const auto Show = [&](FName Piece, FName Clip, float Time, const FQuat& Turn, FPropMemo& Memo, float Flash = 0.f)
	{
		if (Art.Has(Piece)) Art.Put(Piece, FTransform(Turn, Pos, FVector(ChestSize)), Clip, Time, &Memo, 1.f, Flash);
	};
	const FQuat Upright = FPropArt::Facing(Yaw);
	switch (State)
	{
	case EState::Notices:
		Show("RunawayChest", "Chest_Notice", Age, Upright, BodyMemo);
		// The column of light goes out. Until now it looked like every other chest.
		if (const float On = 1.f - Age / 0.35f; On > 0.f) Game.Fx()->Beam(Pos + FVector(0, 0, 160), Pos + FVector(0, 0, 160.f + 3800.f * On * On), 60.f * On, Light, 2.f);
		break;
	case EState::Runs:
		// It blinks like every chest that is about to leave.
		Show("RunawayChest", "Chest_Run", Steps, Upright, BodyMemo, Left < 4.f && FMath::Frac(Left * 4.f) > 0.5f ? 0.35f : 0.f);
		break;
	case EState::Skids: Show("RunawayChest", "Chest_Skid", Age, Upright, BodyMemo); break;
	case EState::Lies:
	{
		Age += RealDt;
		const bool bFalls = FrameAt(Age) < TripEnds;
		const FName Clip = bFalls ? FName("Chest_Trip") : FName("Chest_Spilled");
		const float Time = bFalls ? Age : Age - (TripEnds - 1.f) / Fps;
		Show("RunawayChest", Clip, Time, Lean, BodyMemo);
		Show("Spill", Clip, Time, Lean, SpillMemo);
		break;
	}
	case EState::Digs:
		Show("RunawayChest", "Chest_Dig", Age, Lean, BodyMemo);
		Show("Sand", "Chest_Dig", Age, Lean, SandMemo);
		break;
	case EState::Shows:
	{
		const FShow& S = Shows()[FMath::Clamp(Shown, 0, Shows().Num() - 1)];
		// Those that play once wait a second and start again.
		const float Long = S.Frames / Fps, Time = S.bLoop ? Age : FMath::Min(FMath::Fmod(Age, Long + 1.f), Long);
		Show("RunawayChest", S.Clip, Time, Lean, BodyMemo);
		if (!S.Extra.IsNone()) Show(S.Extra, S.Clip, Time, Lean, S.Extra == "Spill" ? SpillMemo : SandMemo);
		break;
	}
	default: break;
	}
}

// ---------------------------------------------------------------- the saved round

void FRunawayChest::Save(FJsonObject& Into) const
{
	Into.SetBoolField(TEXT("used"), bUsed);
	Into.SetNumberField(TEXT("later"), Later); Into.SetNumberField(TEXT("skip"), Skip);
	Into.SetNumberField(TEXT("chestDice"), Dice.GetCurrentSeed());
	const TCHAR* Word = State == EState::Sits ? TEXT("sits") : IsRunning() ? TEXT("runs") : State == EState::Lies ? TEXT("lies") : TEXT("away");
	Into.SetStringField(TEXT("state"), Word);
	if (State != EState::Sits && State != EState::Lies && !IsRunning()) return; // what digs itself in is as good as gone, and its XP lies there already
	Into.SetBoolField(TEXT("extra"), bExtra);
	Put(Into, TEXT("x"), Pos.X); Put(Into, TEXT("y"), Pos.Y); Put(Into, TEXT("z"), Pos.Z);
	if (State == EState::Sits) return; // the rest is in the list of the round's chests
	Put(Into, TEXT("yaw"), State == EState::Notices ? ToYaw : Yaw); Put(Into, TEXT("left"), Left);
	Into.SetNumberField(TEXT("owed"), Owed);
	// Older games still see "runs" and the heading to run in. A new one can resume even halfway through a turn.
	Into.SetNumberField(TEXT("chestAge"), Age);
	if (!IsRunning()) return;
	Into.SetBoolField(TEXT("notices"), State == EState::Notices);
	Into.SetBoolField(TEXT("skids"), State == EState::Skids);
	Into.SetNumberField(TEXT("heading"), Yaw); Into.SetNumberField(TEXT("wants"), WantYaw);
	Into.SetNumberField(TEXT("turnFrom"), FromYaw); Into.SetNumberField(TEXT("turnTo"), ToYaw);
	Into.SetNumberField(TEXT("speed"), Speed); Into.SetNumberField(TEXT("steps"), Steps);
	Into.SetNumberField(TEXT("thinkIn"), ThinkIn); Into.SetNumberField(TEXT("skidRest"), SkidRest);
	Into.SetNumberField(TEXT("stuck"), Stuck);
}

void FRunawayChest::Load(ARoundGame& Game, const FJsonObject& O)
{
	if (!bHasBounds) ReadBounds(Game);
	constexpr double Far = 1000000.0;
	O.TryGetBoolField(TEXT("used"), bUsed);
	Later = FMath::RoundToInt32(Read(O, TEXT("later"), 0., 1000.)); Skip = FMath::RoundToInt32(Read(O, TEXT("skip"), 0., 10.));
	if (double V = 0.0; O.TryGetNumberField(TEXT("chestDice"), V) && FMath::IsFinite(V))
		Dice.Initialize((int32)FMath::RoundToInt64(FMath::Clamp(V, double(MIN_int32), double(MAX_int32))));
	FString Word;
	O.TryGetStringField(TEXT("state"), Word);
	if (Word != TEXT("sits") && Word != TEXT("runs") && Word != TEXT("lies")) return;
	O.TryGetBoolField(TEXT("extra"), bExtra);
	Pos = FVector(Read(O, TEXT("x"), -Far, Far), Read(O, TEXT("y"), -Far, Far), Read(O, TEXT("z"), -Far, Far));
	if (Word == TEXT("sits")) { Set(EState::Sits); return; }
	Yaw = WantYaw = float(Read(O, TEXT("yaw"), -360., 360.));
	Left = float(Read(O, TEXT("left"), 0., 1000.));
	Owed = FMath::RoundToInt32(Read(O, TEXT("owed"), 0., 10.));
	if (Word == TEXT("runs"))
	{
		Speed = Num(TEXT("RunawaySpeed")) * 100.f;
		Set(EState::Runs);
		if (!O.HasField(TEXT("chestAge"))) return;
		bool bNotices = false, bSkids = false;
		O.TryGetBoolField(TEXT("notices"), bNotices); O.TryGetBoolField(TEXT("skids"), bSkids);
		State = bNotices ? EState::Notices : bSkids ? EState::Skids : EState::Runs;
		Age = Read(O, TEXT("chestAge"), 0., 1000.);
		Yaw = Read(O, TEXT("heading"), -720., 720.); WantYaw = Read(O, TEXT("wants"), -720., 720.);
		FromYaw = Read(O, TEXT("turnFrom"), -720., 720.); ToYaw = Read(O, TEXT("turnTo"), -720., 720.);
		Speed = Read(O, TEXT("speed"), 0., 10000.); Steps = Read(O, TEXT("steps"), 0., 10000.);
		ThinkIn = Read(O, TEXT("thinkIn"), -1., 60.); SkidRest = Read(O, TEXT("skidRest"), -1000., 10.);
		Stuck = Read(O, TEXT("stuck"), 0., 1000.);
		return;
	}
	// The cards that were up come back with the round itself.
	Lean = OnGround(Game, Pos, Yaw);
	Set(EState::Lies);
	Age = O.HasField(TEXT("chestAge")) ? float(Read(O, TEXT("chestAge"), 0., 1000.)) : TripEnds / Fps + 0.1f;
}

// ---------------------------------------------------------------- for the F1 menu

FVector FRunawayChest::Ahead(const ARoundGame& Game, float Metres) const
{
	const ABuggyPawn* Car = Game.Car();
	const FVector At = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * Metres * 100.;
	return FVector(At.X, At.Y, Game.Arms()->Floor(FVector2f(At.X, At.Y), At.Z));
}

void FRunawayChest::PutAhead(ARoundGame& Game)
{
	if (!Game.Car() || Game.IsOver() || State == EState::Lies) return;
	const FVector At = Ahead(Game, 30.f);
	Game.Loot()->Drop(At, false);
	// It can land beside that, where a car gets to easily.
	if (Game.Loot()->Chests().Num()) Mark(Game.Loot()->Chests().Last().At, true);
}

void FRunawayChest::WakeNow(ARoundGame& Game)
{
	if (!Game.Car() || Game.IsOver() || State == EState::Lies || IsRunning()) return;
	bExtra = true;
	const FVector At = Ahead(Game, 14.f);
	Wake(Game, At, float((Game.Car()->GetActorLocation() - At).Rotation().Yaw));
}

void FRunawayChest::CatchNow(ARoundGame& Game)
{
	if (!Game.Car() || Game.IsOver() || State == EState::Lies || Game.Loot()->IsPicking()) return;
	if (!IsRunning()) { WakeNow(Game); Yaw = ToYaw; }
	Catch(Game);
}

void FRunawayChest::DigNow(ARoundGame& Game)
{
	if (!Game.Car() || Game.IsOver() || State == EState::Lies || State == EState::Digs) return;
	if (!IsRunning()) { WakeNow(Game); Yaw = ToYaw; }
	DigIn(Game, true);
}

void FRunawayChest::TakeAway(ARoundGame& Game) { if (State != EState::Lies || !Game.Loot()->IsPicking()) Set(EState::Away); }

void FRunawayChest::ShowClip(ARoundGame& Game, int32 Which)
{
	if (!Game.Car() || (State == EState::Lies && Game.Loot()->IsPicking())) return;
	Shown = Which;
	Pos = Ahead(Game, 16.f);
	Yaw = float((Game.Car()->GetActorLocation() - Pos).Rotation().Yaw) + 60.f; // from the side, where the legs show
	Lean = OnGround(Game, Pos, Yaw);
	Set(EState::Shows);
}

TArray<FString> FRunawayChest::ClipNames()
{
	TArray<FString> Out;
	for (const FShow& S : Shows()) Out.Add(S.Text);
	return Out;
}

FString FRunawayChest::Told(const ARoundGame& Game) const
{
	if (!bArt) return TEXT("its model isn't imported yet");
	switch (State)
	{
	case EState::Sits: return TEXT("one sits there, waiting for you");
	case EState::Notices: case EState::Runs: case EState::Skids: return FString::Printf(TEXT("runs, %d s left"), FMath::CeilToInt(Left));
	case EState::Lies: return TEXT("caught");
	case EState::Digs: return TEXT("digs itself in");
	case EState::Shows: return TEXT("shows a clip");
	default: return bUsed ? FString(TEXT("already seen this round")) : FString::Printf(TEXT("from wave %d on"), FMath::RoundToInt(Num(TEXT("RunawayFirstWave"))) + Later);
	}
}
