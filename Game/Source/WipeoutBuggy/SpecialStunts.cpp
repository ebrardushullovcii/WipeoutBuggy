// The enemies with a stunt: hitchhiker, tire roller, balloon seller and get-along twins.
#include "SpecialEnemies.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/SceneComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EnemyDress.h"
#include "FxField.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#ifdef WITH_SPECIAL_ENEMIES // from Crowd.h, once docs/newest-enemies/hooks.patch is in
namespace
{
	constexpr float Apart = 100.f;       // cm between the twins, their shirt is cut for that
	constexpr float TireReach = 150.f;   // cm from the middle of the tire to whoever it knocks over
	constexpr float TireTenth = 0.754f;  // m: a tenth of a turn
	constexpr double Shaken = 10. / 30.; // rammed, the first ten frames shake
	/** The middles of the balloons in the first frame of Float_Pop, in cm from his feet. The same on all three maps. */
	const FVector Middles[8] = { { -5.9, -30.5, 504.6 }, { -82.3, 75.2, 408.5 }, { 30.3, 51.9, 504.2 }, { 19., -75.2, 420.9 }, { 22.4, 105.7, 424.7 }, { -85.7, -36.5, 411.6 }, { 84.3, 12.1, 415.8 }, { -61.9, 39.5, 497.6 } };
	const FName RamName("Ram"), JumpSits("Hitch_Jump_A"), JumpHangs("Hitch_Jump_B"), Waves("Hitch_Wave"), GetsUp("GetUp"), RideSits("Hitch_Ride_A"), RideHangs("Hitch_Ride_B"), Thanks("Hitch_Thanks"), Thrown("Hitch_Off"), Wobble("Tire_Wobble"), Dizzy("Tire_Dizzy"), UpName("Tire_Up"), DragLeft("Twin_DragLeft"), DragRight("Twin_DragRight"), WakeLeft("Twin_WakeLeft"), WakeRight("Twin_WakeRight");
	constexpr double TakesOff = 7. / 30.; // after frame 8 of her jump she leaves the ground
	constexpr float OffLands = 21.f / 30.f, ThanksLands = 11.f / 30.f, TentOpens = 37.f / 30.f; // frames 22, 12 and 38
	constexpr double Slap = 37. / 30.;   // frame 38 of waking him up

	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	FVector RightOf(float Yaw) { return FRotator(0, Yaw, 0).RotateVector(FVector::RightVector); }
}

// ---------------------------------------------------------------- hitchhiker: you're going there anyway

int32 FSpecialEnemies::Riders() const
{
	int32 N = 0;
	for (const TPair<int32, FJob>& J : Jobs) N += J.Value.Is == ESpecialJob::Hitcher && J.Value.Phase > 0;
	return N;
}

void FSpecialEnemies::LoadSeats()
{
	const FName Now = Round->Car()->Model().Name;
	if (SeatsOf == Now) return;
	SeatsOf = Now;
	Seats.Reset();
	static const TMap<FName, const TCHAR*> InTheArt = { { "Buggy", TEXT("hero-buggy") }, { "MonsterTruck", TEXT("monster-truck") }, { "IceCreamTruck", TEXT("ice-cream-truck") }, { "TowTruck", TEXT("tow-truck") }, { "Motorcycle", TEXT("motorcycle") } };
	const TCHAR* const* Called = InTheArt.Find(Now);
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!Called || !FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/hitch_places.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	const TSharedPtr<FJsonObject> *Cars = nullptr, *Listed = nullptr;
	if (!Root->TryGetObjectField(TEXT("cars"), Cars) || !(*Cars)->TryGetObjectField(*Called, Listed)) return;
	const float Size = (float)(*Listed)->GetNumberField(TEXT("size"));
	for (const TSharedPtr<FJsonValue>& V : (*Listed)->GetArrayField(TEXT("places")))
	{
		const TSharedPtr<FJsonObject> P = V->AsObject();
		FSeat& Seat = Seats.AddDefaulted_GetRef();
		// Blender's axes: Y is mirrored, metres become centimetres.
		const TArray<TSharedPtr<FJsonValue>>& At = P->GetArrayField(TEXT("at"));
		Seat.At = FTransform(FRotator(0, -P->GetNumberField(TEXT("turn_z")), 0), FVector(At[0]->AsNumber(), -At[1]->AsNumber(), At[2]->AsNumber()) * 100., FVector(Size));
		Seat.bSits = P->GetStringField(TEXT("clip")) == RideSits.ToString();
		// Some would hide the road, and some need a luggage rack that the motorcycle in the game doesn't have yet.
		const TArray<TSharedPtr<FJsonValue>>* Needs = nullptr;
		Seat.bInTheWay = P->HasField(TEXT("optional")) || (P->TryGetArrayField(TEXT("needs"), Needs) && Needs->Num() > 0);
		for (const TSharedPtr<FJsonValue>& B : P->GetArrayField(TEXT("blocked_by"))) Seat.Blocked.Add(B->AsString());
		for (const TSharedPtr<FJsonValue>& N : P->GetArrayField(TEXT("not_with"))) Seat.NotWith.Add((int32)N->AsNumber() - 1);
	}
}

int32 FSpecialEnemies::FreeSeat(const FJob* Asks) const
{
	TArray<int32> Taken;
	for (const TPair<int32, FJob>& O : Jobs) if (&O.Value != Asks && O.Value.Is == ESpecialJob::Hitcher && O.Value.Phase) Taken.Add(O.Value.Seat);
	const int32 Most = FMath::Max(FMath::RoundToInt(Num("RidersMost")), 0);
	if (Taken.Num() >= Most) return INDEX_NONE;
	// Without the list there are four simple places.
	if (Seats.IsEmpty()) { for (int32 i = 0; i < 4; ++i) if (!Taken.Contains(i)) return i; return INDEX_NONE; }
	const TArray<FString> Parts = Round->Arms() ? Round->Arms()->PartLabels() : TArray<FString>();
	for (int32 i = 0; i < Seats.Num(); ++i)
	{
		const FSeat& It = Seats[i];
		if (Taken.Contains(i) || It.bInTheWay) continue;
		if (It.NotWith.ContainsByPredicate([&](int32 N) { return Taken.Contains(N); }) || Parts.ContainsByPredicate([&](const FString& P) { return It.Blocked.Contains(P); })) continue;
		return i;
	}
	return INDEX_NONE;
}

bool FSpecialEnemies::Sits(int32 Seat) const { return Seats.IsValidIndex(Seat) ? Seats[Seat].bSits : Seat >= 2; }

FTransform FSpecialEnemies::SeatOf(const FJob& J) const
{
	const ABuggyPawn* Car = Round->Car();
	if (Seats.IsValidIndex(J.Seat))
	{
		const FTransform Body = Car->GetBody()->GetComponentTransform(), T = Seats[J.Seat].At * Body;
		// The art looks along +Y, and the crowd turns it to +X itself.
		return FTransform(T.GetRotation() * FQuat(FRotator(0, 90, 0)), T.GetLocation(), T.GetScale3D() * Num("RiderSize"));
	}
	const FCarModel& M = Car->Model();
	const float Side = J.Seat % 2 ? 1.f : -1.f;
	// Two stand on the bumper and hold on, two sit on the body behind the driver. In cm from the middle of the car on the ground.
	const FVector At = J.Seat < 2 ? FVector(-M.Box.X * 0.98f, M.Box.Y * 0.42f * Side, M.HullHeight - M.Hull.Z) : FVector(-M.Hull.X * 0.62f, FMath::Min((float)M.Hull.Y, M.Box.Y) * 0.8f * Side, M.HullHeight + M.Hull.Z);
	const FTransform Seen = Car->Drawn();
	return FTransform(Seen.GetRotation(), Seen.TransformPosition(At - FVector(0, 0, M.HullHeight)), FVector(J.Walks * Num("RiderSize")));
}

bool FSpecialEnemies::GetOn(FSurfer& S, FJob& J)
{
	LoadSeats();
	const int32 Seat = FreeSeat();
	if (Seat == INDEX_NONE || !Crowd->Hold(S, 1e6f, ESurferClip::Ride, true)) return false;
	J.Seat = Seat; J.From = S.Pos; J.bTent = false;
	Enter(J, 1, Sits(Seat) ? JumpSits : JumpHangs);
	static const float Tones[4] = { 1.f, .94f, .88f, .82f };
	Round->Noise("HitchOn", S.Pos, 1.f, Tones[FMath::Clamp(Riders() - 1, 0, 3)]); // the car groans lower with every one of them
	return true;
}

bool FSpecialEnemies::MoveHitcher(FSurfer& S, FJob& J, float Dt)
{
	const double Now = Crowd->Clock();
	if (J.Phase) return true; // somewhere on the car, see RunRiders
	if (J.Shown == Thrown || J.Shown == Thanks || J.Shown == GetsUp)
	{
		// She finishes that first. The nap under the tent ends with getting up.
		if (Now < J.ShownAt + Seconds(S, J.Shown, 0.f)) return Wait(S, FVector2f::ZeroVector, FVector2f::ZeroVector, Dt);
		Show(J, J.Shown == Thrown && S.Kind ? GetsUp : FName());
	}
	const ABuggyPawn* Car = Round->Car();
	J.Timer = FMath::Max(J.Timer - Dt, 0.f);
	const bool bWaves = J.Shown == Waves && Now < J.ShownAt + Seconds(S, Waves, 0.f);
	if (!bWaves && !J.Shown.IsNone() && J.Shown != GetsUp) Show(J, NAME_None);
	if (!Car || !IsFree(S) || Now < J.Next || S.BackLeft > 0.f) return false;
	const FBuggyState& Its = Car->GetState();
	const float Gap = Round->GapToCar(S.Pos);
	const FVector2f At = Flat(Car->GetActorLocation());
	if (Gap > 2000.f || FMath::Abs(Car->GetActorLocation().Z - S.Pos.Z) > 350.) return false;
	if (J.Timer <= 0.f)
	{
		J.Timer = 6.f;
		Round->Noise("HitchHey", S.Pos);
		if (S.Kind && Dress->Move(S.Info->Name, Waves)) Show(J, Waves);
	}
	const bool bCan = Gap < Num("JumpReach") * 100.f && Its.GroundedWheels > 1 && Car->IsFree() && Its.Velocity.Size2D() < Num("JumpBelow") * 100.f && !Round->IsOver() && FVector2f::Distance(At, Round->Map().Tank) > Num("HopOffAt") * 100.f + 500.f;
	if (bCan && GetOn(S, J)) return true;
	return J.Shown == Waves && Wait(S, At - S.Flat(), FVector2f::ZeroVector, Dt);
}

void FSpecialEnemies::RunRiders(float Dt)
{
	ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	const FBuggyState& Its = Car->GetState();
	// The clocks only run while somebody rides. What the car did before she got on, a drift or a long jump, doesn't throw her off.
	if (!Riders()) { CarInAir = CarDrifts = 0.f; return; }
	bool bOff = false;
	if (Its.GroundedWheels == 0) { CarInAir += Dt; bOff = FMath::Abs(Its.AirFlips) >= 0.75f; }
	else { bOff = CarInAir > Num("ThrowAirSeconds"); CarInAir = 0.f; }
	CarDrifts = Its.bDrifting ? CarDrifts + Dt : 0.f;
	bOff |= CarDrifts > Num("ThrowDriftSeconds");

	const double Now = Crowd->Clock();
	const FVector2f At = Flat(Car->GetActorLocation()), ToTank = Round->Map().Tank - At;
	const TArray<FString> Parts = Round->Arms() ? Round->Arms()->PartLabels() : TArray<FString>();
	LoadSeats();
	int32 N = 0;
	for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = Find(S);
		if (!J || J->Is != ESpecialJob::Hitcher || !J->Phase) continue;
		if (S.bDead || S.Mood != ESurferMood::Held)
		{
			// Somebody else has them now, or the round is over and they cheer.
			Enter(*J, 0);
			S.Size = J->Walks;
			S.StopRest = FMath::Min(S.StopRest, Now);
			continue;
		}
		// A new weapon needs her place, or this is another car. She moves over, and gets off if there is no room.
		if (Seats.Num() && (!Seats.IsValidIndex(J->Seat) || Parts.ContainsByPredicate([&](const FString& P) { return Seats[J->Seat].Blocked.Contains(P); })))
		{
			const int32 Other = FreeSeat(J);
			if (Other == INDEX_NONE) { GetOff(S, *J, FVector(0, 0, 420), NAME_None); continue; }
			J->Seat = Other;
			if (J->Phase == 2) Show(*J, Sits(Other) ? RideSits : RideHangs);
		}
		const FTransform Seat = SeatOf(*J);
		if (J->Phase == 1)
		{
			// She crouches, flies and lands. The landing and what comes after it are on the car already.
			const FName Jump = Sits(J->Seat) ? JumpSits : JumpHangs;
			const bool bOwn = S.Kind && Dress->Move(S.Info->Name, Jump);
			const float Crouches = bOwn ? (float)TakesOff : 0.f, Flies = bOwn ? 0.4f : 0.5f, T = FMath::Clamp(((float)(Now - J->Since) - Crouches) / Flies, 0.f, 1.f);
			S.Pos = FMath::Lerp(J->From, Seat.GetLocation(), T) + FVector(0, 0, 130. * FMath::Sin(T * PI));
			S.Size = FMath::Lerp(J->Walks, (float)Seat.GetScale3D().X, T);
			J->bDone = T >= 1.f;
			if (T < 0.5f) Look(S, At - S.Flat(), Dt, 12.f); else Look(S, Flat(Seat.GetRotation().GetForwardVector()), Dt, 12.f);
			if (J->bDone && Now >= J->Since + Seconds(S, Jump, 0.f)) Enter(*J, 2, Sits(J->Seat) ? RideSits : RideHangs);
		}
		else { S.Pos = Seat.GetLocation(); S.Yaw = Seat.Rotator().Yaw; S.Size = (float)Seat.GetScale3D().X; }
		if (bOff) ThrowOff(S, *J);
		else if (Round->IsOver() || ToTank.Size() < Num("HopOffAt") * 100.f)
		{
			const FVector2f Way = ToTank.GetSafeNormal() * 350.f;
			Round->Noise("HitchThanks", S.Pos);
			GetOff(S, *J, FVector(Way.X, Way.Y, FallsIn(S, ThanksLands, 420.f)), Thanks);
		}
		else ++N;
	}
	if (!N || Its.GroundedWheels == 0) return;
	const float Cap = (Its.bBoosting ? Car->Tuning().BoostTopSpeed : Car->Tuning().TopSpeed) * FMath::Max(1.f - Num("RiderSlows") * N, 0.2f), V = Its.Velocity.Size2D() / 100.f;
	// Softly, so getting on doesn't feel like a wall.
	if (V > Cap) Car->Bump(FMath::Max(Cap / V, 1.f - Dt * 1.5f), Cap);
}

float FSpecialEnemies::FallsIn(const FSurfer& S, float Time, float Or) const
{
	if (!S.Kind) return Or;
	// Her movement has a frame on which she touches the ground, so she has to be there by then. Gravity is the crowd's.
	const float High = FMath::Max((float)S.Pos.Z - Crowd->Ground(S.Flat(), S.Pos.Z), 0.f);
	return 750.f * Time - High / Time;
}

void FSpecialEnemies::PutUpTent(const FSurfer& S, FJob& J)
{
	const double Now = Crowd->Clock();
	const bool bOpens = S.bDead ? S.Clip >= ESurferClip::WipeoutA && S.Clip <= ESurferClip::WipeoutC && S.ClipTime >= TentOpens : J.Shown == Thrown && Now >= J.ShownAt + TentOpens;
	if (!S.Kind || !bOpens) return;
	J.bTent = true;
	const FName Tent = Local(TEXT("Tent"));
	if (!Props.Has(Tent)) return;
	FShow X;
	X.Piece = Tent;
	X.RestHeight = 0.f;
	X.At = FTransform(FPropArt::Facing(S.Yaw), FVector(S.Pos.X, S.Pos.Y, Crowd->Ground(S.Flat(), S.Pos.Z)) + FRotator(0, S.Yaw, 0).Vector() * 67. * S.Size, FVector(S.Size));
	X.Since = Now;
	X.Seconds = S.bDead ? 4.f : 1.5f; // still there after she is gone, or until she gets up
	X.bGrows = true;
	Shows.Add(X);
}

void FSpecialEnemies::GetOff(FSurfer& S, FJob& J, const FVector& Speed, FName Clip)
{
	const double Now = Crowd->Clock();
	Enter(J, 0, Clip);
	S.Size = J.Walks;
	J.Next = Now + Num("RideRest");
	// From here she walks along whatever road is closest now.
	const TArray<FRoad>& Roads = Round->Map().Roads;
	double Least = 1e18;
	for (int32 i = 0; i < Roads.Num(); ++i)
	{
		const float Along = Roads[i].Closest(S.Flat());
		const double D = FVector2f::DistSquared(Roads[i].At(Along), S.Flat());
		if (D < Least) { Least = D; S.Road = i; S.Along = Along; }
	}
	if (S.bFree) { S.LeaveAt = 0.f; S.Gate = INDEX_NONE; } // or straight on from here, if she isn't one for roads
	S.CheckedTower = INDEX_NONE;
	S.StopRest = Now;
	Crowd->LetGo(S, Speed);
}

void FSpecialEnemies::ThrowOff(FSurfer& S, FJob& J)
{
	const ABuggyPawn* Car = Round->Car();
	const FVector Out = (S.Pos - Car->GetActorLocation()).GetSafeNormal2D();
	Round->Noise("HitchOff", S.Pos);
	GetOff(S, J, Car->GetState().Velocity * FVector(0.6, 0.6, 0) + Out * 420. + FVector(0, 0, FallsIn(S, OffLands, 620.f)), Thrown);
	J.bLandsOn = true; J.ByTower = INDEX_NONE; J.ByWeapon = RamName;
	Crowd->Hurt(S, S.MaxHealth * Num("ThrownHealth"), { INDEX_NONE, RamName });
}

// ---------------------------------------------------------------- tire roller: bowling

bool FSpecialEnemies::Rammed(FSurfer& S, const FVector2f& Speed)
{
	FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Roller || J->bNoTire) return false;
	if (J->Phase == 1) return true; // on his way already
	const FVector2f Out = Round->Car() ? (S.Flat() - Flat(Round->Car()->GetActorLocation())).GetSafeNormal() : FVector2f::ZeroVector;
	Crowd->BackToRoad(S);
	J->Way = (Speed.GetSafeNormal() * 1.5f + Out).GetSafeNormal();
	J->Left = Num("RollBack");
	// Whole turns, so the tire stands the way it has to when he falls over.
	if (S.Kind) J->Left = FMath::Max(FMath::RoundToFloat((J->Left / TireTenth - J->Turned) / 10.f) * 10.f + J->Turned, 0.f) * TireTenth;
	J->Bowled.Reset();
	Enter(*J, 1);
	Round->Noise("TireRammed", S.Pos);
	Round->FoamPuff(S.Pos + FVector(0, 0, 100), 1.f);
	Crowd->Hurt(S, S.MaxHealth * Num("RamHealth"), { INDEX_NONE, RamName });
	return true;
}

bool FSpecialEnemies::MoveRoller(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	if (J.bNoTire) return false;
	const double Now = Crowd->Clock();
	if (!J.Phase)
	{
		// How steep it is where he is going.
		if (Now >= J.Next)
		{
			J.Next = Now + 0.25;
			J.Slope = 0.f;
			if (ACrowd::IsWalking(S)) { const FVector2f F = -Crowd->Uphill(S); J.Slope = (Crowd->Ground(S.Flat() + F * 300.f, S.Pos.Z) - (float)S.Pos.Z) / 300.f; }
		}
		return false;
	}
	if (J.Phase == 1)
	{
		const float V = Num("RollSpeed") * 100.f * FMath::Clamp(J.Left / 6.f, 0.3f, 1.f);
		// He goes backwards, still looking at whoever did this.
		Look(S, S.Kind ? J.Way * -1.f : J.Way, Dt, 14.f);
		Play(S, ESurferClip::Run, 1.6f);
		const FVector2f Ahead = S.Flat() + J.Way * 130.f;
		// A wall or the tank ends it early.
		if (Crowd->Ground(Ahead, S.Pos.Z) > S.Pos.Z + 120. || FVector2f::Distance(Ahead, Round->Map().Tank) < 1300.f) J.Left = 0.f;
		else
		{
			if (!Step(S, J.Way * V, Dt)) return true;
			J.Left -= V * Dt / 100.f;
			Bowl(S, J);
		}
		if (J.Left > 0.f) return true;
		Crowd->Wear(S, Num("DizzyTaken"), Num("DizzySeconds") + Seconds(S, Wobble, 0.f));
		Enter(J, 2, Wobble);
		J.bDone = true; // still sliding a bit
		Round->Noise("TireFalls", S.Pos);
		return true;
	}
	const float Falls = Seconds(S, Wobble, 0.f);
	if (J.Phase == 2)
	{
		if (J.Shown == Wobble && Now > J.ShownAt + Falls) Show(J, Dizzy);
		Play(S, ESurferClip::Slide);
		const float Slides = J.bDone && S.Kind ? FMath::Max(1.f - (float)(Now - J.Since) * 2.f, 0.f) : 0.f;
		Step(S, J.Way * (Num("RollSpeed") * 30.f * Slides), Dt);
		if (Now >= J.Since + Falls + Num("DizzySeconds")) Enter(J, 3, UpName);
		return true;
	}
	if (Now < J.Since + Seconds(S, UpName, 0.6f)) { Play(S, ESurferClip::GetUp, 1.2f); Step(S, Away * 0.3f, Dt); return true; }
	Crowd->BackToRoad(S);
	Enter(J, 0);
	return false;
}

void FSpecialEnemies::TurnTire(const FSurfer& S, FJob& J) const
{
	const FVector2f Went = S.Flat() - J.Rolled;
	J.Rolled = S.Flat();
	// Lying down, and at the start of every hit, it is where the movements expect it.
	if (J.Phase > 1 || S.bSwinging) { J.Turned = 0.f; return; }
	if (Went.Size() > 300.f) return; // somebody put him there
	const FVector Ahead = FRotator(0, S.Yaw, 0).Vector();
	J.Turned = FMath::Fmod(J.Turned + (Went.X * (float)Ahead.X + Went.Y * (float)Ahead.Y) / (TireTenth * 100.f) + 10.f, 10.f);
}

FName FSpecialEnemies::RollerClip(const FSurfer& S, const FJob& J, double& Time) const
{
	if (S.bSwinging) { Time = S.SwingTime; return FName(J.bNoTire ? "Plain_Attack" : "Attack"); }
	const bool bHit = S.Clip == ESurferClip::Hit;
	if (J.bNoTire)
	{
		Time = S.ClipTime;
		return S.Clip == ESurferClip::Run ? FName("Plain_Run") : bHit ? FName("Plain_Hit") : FName();
	}
	if (S.Clip > ESurferClip::Ride && S.Clip != ESurferClip::Cheer) return FName();
	// It turns as far as he rolls, also backwards. The shaken turn has the tire in the same place on every frame.
	Time = J.Turned * 3.5 / 30.;
	if (S.Clip == ESurferClip::Cheer) { Time = Crowd->Clock() + S.Look; return "Hit"; } // spins for joy
	const bool bShaken = bHit || S.Clip == ESurferClip::Slide || S.Clip == ESurferClip::Ride || (J.Phase == 1 && Crowd->Clock() < J.Since + Shaken);
	return FName(bShaken ? "Hit" : "Run");
}

void FSpecialEnemies::LoseTire(const FSurfer& S, FJob& J)
{
	if (J.bNoTire) return;
	J.bNoTire = true;
	Enter(J, 0);
	const FName Tire = Local(TEXT("TireLoose"));
	if (!S.Kind || !Props.Has(Tire)) return;
	// It hops off without him and stays there for a while. Its origin is its middle.
	const FVector Ahead = FRotator(0, S.Yaw, 0).Vector();
	FShow X;
	X.Piece = Tire;
	X.RestHeight = 120.f * S.Size;
	X.Since = Crowd->Clock();
	X.Seconds = Num("BoardStays");
	X.At = FTransform(FPropArt::Facing(S.Yaw), S.Pos + FVector(0, 0, 120. * S.Size), FVector(S.Size));
	X.Speed = Ahead * 420. + FVector(0, 0, 520.);
	X.Lands = (520.f + FMath::Sqrt(520.f * 520.f + 3000.f * FMath::Max((float)S.Pos.Z - Crowd->Ground(S.Flat(), S.Pos.Z), 0.f))) / 1500.f;
	Shows.Add(X);
}

void FSpecialEnemies::Bowl(FSurfer& S, FJob& J)
{
	const int32 Most = FMath::RoundToInt(Num("BowlMost"));
	if (J.Bowled.Num() >= Most) return;
	for (FSurfer* O : Crowd->Gather(S.Flat(), TireReach))
	{
		if (J.Bowled.Num() >= Most) return;
		if (O->Id == S.Id || O->bDead || O->Info->bBoss || Crowd->InAir(*O) || O->Mood == ESurferMood::Held || J.Bowled.Contains(O->Id)) continue;
		J.Bowled.Add(O->Id);
		Round->Noise("StrikePin", O->Pos, 1.f, 0.9f + 0.05f * J.Bowled.Num());
		const FVector2f Out = (O->Flat() - S.Flat()).GetSafeNormal() * 260.f + J.Way * 650.f;
		O->Vel = FVector(Out.X, Out.Y, 0);
		Crowd->Hurt(*O, O->MaxHealth * Num("BowlHealth"), { INDEX_NONE, RamName });
		if (!O->bDead) Crowd->KnockDown(*O, FVector(Out.X, Out.Y, 430.f));
	}
}

// ---------------------------------------------------------------- balloon seller: one hit, one balloon

int32 FSpecialEnemies::Balloons(const FSurfer& S) const
{
	const float All = FMath::Max(FMath::RoundToFloat(Num("Balloons")), 1.f);
	return S.bDead ? 0 : FMath::Clamp(FMath::CeilToInt(S.Health / FMath::Max(S.MaxHealth, 0.01f) * All - 0.01f), 1, (int32)All);
}

float FSpecialEnemies::Pop(FSurfer& S, FJob& J, const FDamageFrom& From)
{
	const double Now = Crowd->Clock();
	if (J.bPopsAll) { J.bPopsAll = false; for (int32 i = 8 - FMath::Min(Balloons(S), 8); i < 8; ++i) ShowPop(S, i); Round->Noise("BalloonPop", S.Pos); return S.Health; }
	if (!J.bPopsOne)
	{
		// Beams and fire hit in every step. That is one hit every now and then, not sixty in a second.
		const uint32 Who = HashCombine(GetTypeHash(From.Tower), GetTypeHash(From.Weapon));
		FHitBy* By = nullptr;
		for (FHitBy& H : J.Hits) if (H.Who == Who && Now - H.At < 0.12) By = &H;
		const bool bSteady = By != nullptr;
		if (!By) { By = &J.Hits[0]; for (FHitBy& H : J.Hits) if (H.At < By->At) By = &H; }
		*By = { Who, Now };
		if (Now - J.LastPop < Num(bSteady ? FName("PopSteadyEvery") : FName("PopEvery"))) return 0.f;
	}
	J.bPopsOne = false;
	J.LastPop = Now;
	const float All = FMath::Max(FMath::RoundToFloat(Num("Balloons")), 1.f);
	const int32 Left = Balloons(S) - 1;
	const int32 Which = FMath::Clamp(7 - Left, 0, 7);
	const FVector At = S.Kind ? S.Pos + FPropArt::Facing(S.Yaw).RotateVector(Middles[Which] * S.Size) : S.Pos + FVector(0, 0, 350. * S.Size);
	Round->Fx()->Burst(At, 7, 0.6f, FLinearColor(.95f, .16f, .42f), FLinearColor(1.f, .78f, .08f), 0.3f, 500.f);
	ShowPop(S, Which);
	Round->Noise("BalloonPop", At, 1.f, 1.f + 0.05f * FMath::Clamp(All - Left, 0.f, 10.f));
	J.Was = NAME_None; // so the next one starts with a short blend, even if the last one isn't over
	Show(J, Left == 1 ? "Float_Last" : "Float_Pop");
	return Left > 0 ? S.Health - S.MaxHealth * Left / All : S.Health;
}

void FSpecialEnemies::ShowPop(const FSurfer& S, int32 Which)
{
	const FName Piece = Local(*FString::Printf(TEXT("BalloonPop%d"), Which + 1));
	if (!S.Kind || !Props.Has(Piece)) return;
	// Torn pieces where its middle was. They fall for eight frames.
	FShow X;
	X.Piece = Piece;
	X.Since = Crowd->Clock();
	X.Seconds = 8.f / 30.f;
	X.At = FTransform(FPropArt::Facing(S.Yaw), S.Pos + FPropArt::Facing(S.Yaw).RotateVector(Middles[Which] * S.Size), FVector(S.Size * 1.2f));
	X.Lands = 10.f;
	Shows.Add(X);
}

float FSpecialEnemies::FliesAt(const FSurfer& S, float Usual) const
{
	const FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Balloon) return Usual;
	return FMath::Max(Num("FloatHeight") - Num("SinkEach") * (FMath::RoundToFloat(Num("Balloons")) - Balloons(S)), 0.6f) * 100.f;
}

FName FSpecialEnemies::BalloonClip(const FSurfer& S, double& Time) const
{
	if (S.bSwinging || (S.Clip > ESurferClip::Ride && S.Clip != ESurferClip::Cheer)) return FName();
	const bool bOne = Balloons(S) == 1;
	Time = Crowd->Clock() + S.Look * 2.;
	if (Crowd->InAir(S)) return FName(bOne ? "Float_One" : "Run");
	// Pulled down he runs on tiptoe, and otherwise stands there, still holding on.
	if (S.Clip == ESurferClip::Run) Time = S.ClipTime; else Time = 0.;
	return FName("Float_Run");
}

// ---------------------------------------------------------------- get-along twins: both or none

void FSpecialEnemies::PairUp()
{
	if (Alone.IsEmpty()) return;
	const TArray<int32> All = MoveTemp(Alone);
	Alone.Reset();
	for (const int32 Id : All)
	{
		const FSurfer* S = ById(Id);
		if (!S || S->bDead) continue;
		const FName Enemy = S->Info->Name;
		bPairing = true;
		const int32 Other = Crowd->Spawn(Enemy, S->Road, S->Along, S->Off, S->MaxHealth / FMath::Max(S->Info->Health, 0.01f), S->Hits).Id;
		bPairing = false;
		// The list may have moved, so look both up again.
		FSurfer& A = *ById(Id);
		FSurfer& B = *ById(Other);
		FJob& JA = Jobs.FindChecked(Id);
		FJob& JB = Jobs.FindChecked(Other);
		JA.Partner = Other; JB.Partner = Id;
		JB.bRight = true; JB.bLeads = false;
		B.Size = A.Size;
		B.Yaw = B.WasYaw = A.Yaw;
		B.Pos = B.Was = A.Pos + RightOf(A.Yaw) * (Apart * A.Size);
		// Each has their own half of the shirt: left and right for the coast, then for the desert, then for the dam.
		if (A.Kind) { A.Model *= 2; B.Model = A.Model + 1; }
		JA.Middle = JB.Middle = A.Pos;
	}
}

bool FSpecialEnemies::Saves(FSurfer& S)
{
	FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Twin || J->bHangs) return false;
	FSurfer* O = ById(J->Partner);
	FJob* JO = O && !O->bDead ? Find(*O) : nullptr;
	if (!JO || JO->bHangs) return false;
	S.Health = FMath::Max(S.MaxHealth * 0.01f, 0.01f);
	S.BurnUntil = 0;
	J->bHangs = true;
	if (J->bLeads)
	{
		// The other one walks for both now.
		if (!IsLoose(S)) { Crowd->BackToRoad(S); S.Mood = ESurferMood::Walk; }
		if (!IsLoose(*O)) Crowd->BackToRoad(*O);
		J->bLeads = false; JO->bLeads = true;
	}
	// Both show the same movement, each their own half of it. It is named after the one who hangs there.
	const FName Drags = J->bRight ? DragRight : DragLeft;
	Enter(*J, 0, Drags); Enter(*JO, 0, Drags);
	Round->Noise("TwinDown", S.Pos);
	Round->Noise("TwinWaking", S.Pos);
	return true;
}

float FSpecialEnemies::TwinWakes(const FSurfer& S) const
{
	const FJob* J = Find(S);
	const FJob* O = J ? Jobs.Find(J->Partner) : nullptr;
	return O && O->bHangs ? FMath::Clamp(float(1. - (Crowd->Clock() - O->Since) / FMath::Max(Num("WakeSeconds"), .1f)), 0.f, 1.f) : -1.f;
}

void FSpecialEnemies::TwinsOnTrip()
{
	PairUp();
	RunTwins();
	if (Crowd->Clock() < NextSweep) return;
	NextSweep = Crowd->Clock() + .25;
	for (auto It = Jobs.CreateIterator(); It; ++It) if (!Crowd->Find(It->Key, true)) It.RemoveCurrent();
}

void FSpecialEnemies::RunTwins()
{
	for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = Find(S);
		// Somebody took the one who leads, without beating them. Then the other one goes on alone.
		if (J && J->Is == ESpecialJob::Twin && !J->bLeads && J->Partner != INDEX_NONE && !ById(J->Partner)) { J->bLeads = true; J->bHangs = false; J->Partner = INDEX_NONE; }
		if (!J || !J->bLeads || J->Partner == INDEX_NONE) continue;
		FSurfer* O = ById(J->Partner);
		FJob* JO = O ? Find(*O) : nullptr;
		if (JO) KeepTogether(S, *J, *O, *JO); else J->Partner = INDEX_NONE;
	}
}

void FSpecialEnemies::KeepTogether(FSurfer& Lead, FJob& JL, FSurfer& Other, FJob& JO)
{
	const double Now = Crowd->Clock();
	if (!Lead.bDead && !Other.bDead)
	{
		const FName Wakes = JO.bRight ? WakeRight : WakeLeft;
		const double WakesAt = JO.Since + Num("WakeSeconds");
		const bool bArt = Lead.Kind && Dress->Move(Lead.Info->Name, Wakes);
		// They stop for it, and the slap comes when the time is up.
		if (JO.bHangs && bArt && JO.Shown != Wakes && Now >= WakesAt - Slap) { Show(JO, Wakes); Show(JL, Wakes); }
		if (JO.bHangs && Now >= WakesAt)
		{
			JO.bHangs = false;
			Other.Health = Other.MaxHealth * Num("WakeHealth");
			if (JO.Shown != Wakes) { Enter(JO, 0); Enter(JL, 0); }
			Round->FoamPuff(Other.Pos + FVector(0, 0, 150), 0.8f);
		}
		if (!JO.bHangs && !JO.Shown.IsNone() && Now >= JO.ShownAt + Seconds(Other, JO.Shown, 0.f)) { Show(JO, NAME_None); Show(JL, NAME_None); }
		// One shirt: what stops, slows or tempts one of them does it to both.
		if (Other.Lure)
		{
			if (!Lead.Lure && !IsLoose(Lead)) { Lead.Lure = Other.Lure; Lead.LureUntil = Other.LureUntil; Lead.LureStay = Other.LureStay; Lead.bLureThere = false; Lead.Tower = INDEX_NONE; }
			Other.Lure = 0; Other.bLureThere = false;
		}
		Lead.BackLeft = FMath::Max(Lead.BackLeft, Other.BackLeft); Other.BackLeft = 0.f;
		Lead.WrongUntil = FMath::Max(Lead.WrongUntil, Other.WrongUntil); Other.WrongUntil = 0;
		Lead.AngryUntil = Other.AngryUntil = FMath::Max(Lead.AngryUntil, Other.AngryUntil);
		Lead.StopUntil = Other.StopUntil = FMath::Max(Lead.StopUntil, Other.StopUntil);
		Lead.StopRest = Other.StopRest = FMath::Max(Lead.StopRest, Other.StopRest);
		if (Lead.FrozenUntil != Other.FrozenUntil)
		{
			FSurfer& Cold = Lead.FrozenUntil > Other.FrozenUntil ? Lead : Other;
			FSurfer& Warm = &Cold == &Lead ? Other : Lead;
			Warm.FrozenUntil = Cold.FrozenUntil; Warm.FrozenBy = Cold.FrozenBy; Warm.Brittle = Cold.Brittle;
		}
		if (Other.SlowUntil > Now && (Now >= Lead.SlowUntil || Other.Slow > Lead.Slow)) { Lead.SlowUntil = Other.SlowUntil; Lead.Slow = Other.Slow; }
		if (Other.SquareSlowUntil > Now && (Now >= Lead.SquareSlowUntil || Other.SquareSlow > Lead.SquareSlow)) { Lead.SquareSlowUntil = Other.SquareSlowUntil; Lead.SquareSlow = Other.SquareSlow; }
		// Both hit at the same time, so one swing counts for two.
		Lead.Hits = JL.Force * (JO.bHangs ? 1.f : 2.f);

		// Somebody has the other one, or knocked them over: then the one who usually walks goes along.
		const bool bAlong = IsLoose(Other) && !IsLoose(Lead);
		if (bAlong != (JL.Phase == 1)) { Crowd->BackToRoad(Lead); JL.Phase = bAlong ? 1 : 0; }
	}
	const bool bAlong = !Lead.bDead && JL.Phase == 1;
	JL.bCrowds = JO.bCrowds = IsLoose(Lead) || IsLoose(Other) || Lead.bSwinging;
	const FSurfer& From = bAlong ? Other : Lead;
	FSurfer& To = bAlong ? Lead : Other;
	const bool bToRight = bAlong ? JL.bRight : JO.bRight;
	const FVector Side = RightOf(From.Yaw) * (Apart * From.Size * (bToRight ? 1.f : -1.f));
	To.Pos = From.Pos + Side;
	if (!From.bDead && !IsLoose(From)) To.Pos.Z = Crowd->Ground(To.Flat(), From.Pos.Z);
	To.Yaw = From.Yaw; To.Spin = From.Spin;
	JL.Middle = JO.Middle = From.Pos + Side * 0.5;
	if (!bAlong && !Lead.bDead)
	{
		Other.Road = Lead.Road; Other.Along = Lead.Along; Other.Off = Lead.Off; Other.WantOff = Lead.WantOff;
		Other.bFree = Lead.bFree; Other.LeaveAt = Lead.LeaveAt; Other.Gate = Lead.Gate;
		if (!IsLoose(Other) && Other.Mood != ESurferMood::Cheer) Other.Mood = ESurferMood::Walk;
	}
	if (JO.bHangs && !Lead.Kind && !Lead.bDead && !bAlong) { Play(Other, ESurferClip::Dragged); return; }
	// The same frame, always.
	To.Clip = From.Clip; To.LastClip = From.LastClip; To.ClipTime = From.ClipTime; To.LastClipTime = From.LastClipTime; To.ClipBlend = From.ClipBlend; To.ClipRate = From.ClipRate;
}

#endif
