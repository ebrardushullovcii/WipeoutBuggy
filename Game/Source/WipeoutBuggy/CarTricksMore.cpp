// Three more tricks for the car's button: the motorcycle's wheelie, the tow truck's hammer throw and the ice cream truck's dropped scoop.
// Times, reach and damage come from data/car_extras.csv. How it all looks can be changed on the page "More tricks" of the F1 menu.
//
// NOT COMPILED YET. Until docs/car-tricks/hooks.patch is in, this file is empty for the compiler, so it can't break a build.
//
// New in CarTrick.h (the patch adds them):
//	#define WB_MORE_TRICKS 1
//	public:
//		float FireRate() const;                          how much faster the weapons fire right now, 0.5 is 50%
//		void Draw(ARoundGame& Round, FPropArt& Art);     every frame, also while paused
//		void HurryUp();                                  for the F1 menu: on to the next part of the trick
//		static inline float WheelieFrom = 6.f;           m/s a wheelie needs to start
//	private:
//		void StartWheelie(ARoundGame& Round);            AdvanceWheelie(Round, Dt), StopWheelie(Round)
//		void StartHammerThrow(ARoundGame& Round);        AdvanceHammerThrow(Round, Dt), StopHammerThrow(Round)
//		void StartDroppedScoop(ARoundGame& Round);       AdvanceDroppedScoop(Round, Dt), StopDroppedScoop(Round)
//		void AdvanceLeftovers(ARoundGame& Round, float Dt);   what stays for a moment after a trick is over
//		void ForgetMore();                               a new round or another car
//		float Value = 0.f;                               TrickValue of the table
//		TSharedPtr<struct FTrickMore> More;              everything below that only these three need
//
// New in BuggyPawn.h: SetStunt(float NoseUp, float Turn), in degrees. Only looks. The driving never hears of it.
#include "CarTrick.h"
#include "FlopCrater.h"
#include "PhonePace.h"

#if defined(WB_MORE_TRICKS)
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "Misc/PackageName.h"
#include "GameData.h"
#include "PropArt.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Trucks.h"
#include "TunePanel.h"

namespace MoreTricks
{
	const FName Wheelie("Wheelie"), Hammer("HammerThrow"), Scoop("DroppedScoop");
	const FDamageFrom ByTrick{ INDEX_NONE, "Trick" };

	// ---- from the F1 menu
	static float FireShare = 1.f, NoseUp = 40.f, Wobble = 1.f, FallRest = 1.5f;
	static int32 ChainMost = 16;
	static float ChainLift = 1.5f, ThrowPower = 1.f;
	static int32 PullMost = 14, BlobCount = 12;
	static float SplatSeconds = 4.f;
	/** How far beside the car the scoop lands, in metres from its side. Right behind it, it stood between the camera and the car and hid it. 0 is right behind. */
	static float ScoopAside = 2.4f;

	// ---- the wheelie
	constexpr float FallSeconds = 1.3f;   // he sits on the road, and the motorcycle sits on him
	constexpr float OnBack = 100.f;       // degrees
	constexpr float Slowest = 300.f;      // cm/s, below that the front wheel comes down by itself

	// ---- the hammer throw, as in art/tow-truck: winds up, two and a half turns, lets go, catches itself. All as shares of the whole trick
	constexpr float WindUp = .15f, HangsAt = .3f, LetGoAt = .75f;
	/** Places on the chain: to the side and behind the truck, in metres. The same as Trail_01 to Trail_16 in the art. */
	const FVector2f Trail[] = { { -1.f, 5.4f }, { 1.f, 5.4f }, { -2.1f, 7.f }, { 0.f, 7.f }, { 2.1f, 7.f }, { -3.f, 8.7f }, { -1.f, 8.7f }, { 1.f, 8.7f }, { 3.f, 8.7f },
		{ -2.1f, 10.5f }, { 0.f, 10.5f }, { 2.1f, 10.5f }, { -3.f, 12.2f }, { -1.f, 12.2f }, { 1.f, 12.2f }, { 3.f, 12.2f } };

	// ---- the scoop, as in art/car-tricks/giant-scoop
	constexpr float DropHeight = 600.f, FallsFor = 1.1f, SinksFor = .8f;
	constexpr float Half = .66f, Nearly = .33f; // what is left when it shrinks
	const float Side[3] = { 195.f, 175.f, 120.f }; // cm from the middle to whoever pulls, for the three stages
	/** What they do while they pull. Surfer_Tug from art/road-items is made for this: once ESurferClip has it, put it here. */
	constexpr ESurferClip Pull = ESurferClip::Attack;
	const TCHAR* ArtNames[] = { TEXT("Scoop_1"), TEXT("Scoop_2"), TEXT("Scoop_3"), TEXT("Scoop_Splat"), TEXT("Scoop_Blob") };
	const FLinearColor Pink(1.f, .16f, .3f), Cream(1.f, .87f, .62f);

	static float Soft(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	static float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	static FVector2f Toward(float Yaw) { const float A = FMath::DegreesToRadians(Yaw); return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
	static FVector2f FlatOf(const FVector& V) { return FVector2f(V.X, V.Y); }
	/** How far the truck has turned, in degrees. It ends on three whole turns, so nobody sees it jump back. */
	static float Turned(float A)
	{
		if (A < WindUp) return -35.f * Soft(A / WindUp);
		if (A < LetGoAt) return FMath::Lerp(-35.f, 900.f, FMath::Pow((A - WindUp) / (LetGoAt - WindUp), 1.3f));
		const float Rest = 1.f - FMath::Clamp((A - LetGoAt) / (1.f - LetGoAt), 0.f, 1.f);
		return 1080.f - 180.f * Rest * Rest * Rest;
	}
	/** Around the scoop: the first ring pulls, the ones behind it wait and cheer. Seats count from the inside out. Returns the first seat of the same ring. */
	static int32 SeatAt(int32 Seat, int32& Ring, float& Yaw)
	{
		int32 First = 0, N = FMath::Max(PullMost, 1);
		for (Ring = 0; Seat >= First + N; ++Ring) { First += N; N += 6; }
		Yaw = 360.f * (Seat - First + (Ring % 2) * .5f) / N;
		return First;
	}
	/** The free seat closest to where they come from, in the innermost ring that has one. Only seats below Better count. */
	static int32 FindSeat(const TMap<int32, int32>& Fans, float From, int32 Better)
	{
		TSet<int32> Taken;
		for (const TPair<int32, int32>& F : Fans) Taken.Add(F.Value);
		for (int32 First = 0, N = FMath::Max(PullMost, 1); First < Better; First += N, N += 6)
		{
			int32 Best = INDEX_NONE; float Least = 1000.f;
			for (int32 i = First; i < FMath::Min(First + N, Better); ++i)
			{
				if (Taken.Contains(i)) continue;
				int32 Ring; float Yaw;
				SeatAt(i, Ring, Yaw);
				const float Off = FMath::Abs(FMath::FindDeltaAngleDegrees(From, Yaw));
				if (Off < Least) { Least = Off; Best = i; }
			}
			if (Best != INDEX_NONE) return Best;
		}
		return INDEX_NONE;
	}
}

/** What only these three tricks have to remember. Surfers by their number, because the list they are in moves. */
struct FTrickMore
{
	// ---- wheelie: seconds left on his back
	float Down = 0.f;

	// ---- hammer throw
	struct FCaught { int32 Id = 0; FVector From = FVector::ZeroVector; };
	TArray<FCaught> Chain; // in the order of Trail
	float Spin = 0.f;
	bool bThrown = false;

	// ---- dropped scoop. Stage 0 is none, and T counts from the drop, then again from the landing
	int32 Stage = 0;
	bool bLies = false;
	FVector At = FVector::ZeroVector;
	float Yaw = 0.f, T = 0.f, Hop = 1.f;
	TMap<int32, int32> Fans; // who, and in which seat
	struct FSplat { FVector At = FVector::ZeroVector; float Yaw = 0.f, T = -1.f; } Splat;
	struct FBlob { FVector At, Vel; float Life = 1.6f, Floor = 0.f, Size = 1.f; };
	TArray<FBlob> Blobs;

	// ---- the scoop's models. They stay for as long as the round's level does, and only what moves on them is forgotten
	FInstancePool Pools[5];
	FTransform Was;
	uint64 Seen = 0;
	bool bAsked = false;

	void Forget() { Down = Spin = 0.f; bThrown = bLies = false; Stage = 0; Chain.Reset(); Fans.Reset(); Splat.T = -1.f; Blobs.Reset(); }
	void Fling(const FVector& From, int32 Count, float Power)
	{
		for (int32 i = 0; i < Count && Blobs.Num() < 80; ++i)
		{
			const FVector2f Out = MoreTricks::Toward(360.f * (i + FMath::FRand() * .7f) / Count);
			const float V = FMath::FRandRange(260.f, 620.f) * Power;
			FBlob B;
			B.At = From + FVector(Out.X * 120.f, Out.Y * 120.f, FMath::FRandRange(80.f, 240.f));
			B.Vel = FVector(Out.X * V, Out.Y * V, FMath::FRandRange(380.f, 820.f) * Power);
			B.Floor = From.Z; B.Size = FMath::FRandRange(.8f, 1.5f);
			Blobs.Add(B);
		}
	}
};

// ---------------------------------------------------------------- shared

float FCarTrick::FireRate() const { return bOn && Kind == MoreTricks::Wheelie ? Value * MoreTricks::FireShare : 0.f; }
void FCarTrick::ForgetMore() { if (More) More->Forget(); }

void FCarTrick::HurryUp()
{
	if (!bOn) return;
	const float Full = Seconds * LengthScale;
	if (Kind == MoreTricks::Wheelie || New) Left = 0.f;
	else if (Kind == MoreTricks::Hammer) Left = FMath::Min(Left, Full * (1.f - MoreTricks::LetGoAt));
	else if (Kind == MoreTricks::Scoop) Left = Left > Full * MoreTricks::Half ? Full * MoreTricks::Half : Left > Full * MoreTricks::Nearly ? Full * MoreTricks::Nearly : 0.f;
}

void FCarTrick::AdvanceLeftovers(ARoundGame& Round, float Dt)
{
	if (!More) return;
	FTrickMore& M = *More;
	ABuggyPawn* Buggy = Round.Car();
	if (M.Down > 0.f && Buggy)
	{
		M.Down -= Dt;
		if (Buggy->GetState().GroundedWheels > 0 && FMath::FRand() < Dt * 25.f) Round.Fx()->Puff(Buggy->GetActorLocation() - Buggy->GetActorForwardVector() * 90. - FVector(0, 0, 45), 45.f, FLinearColor(.8f, .68f, .5f), .6f, .5f);
		if (M.Down <= 0.f) Buggy->SetStunt(0.f, 0.f); // up again, and nobody saw anything
	}
	if (M.Splat.T >= 0.f && (M.Splat.T += Dt) > MoreTricks::SplatSeconds + MoreTricks::SinksFor) M.Splat.T = -1.f;
	for (FTrickMore::FBlob& B : M.Blobs)
	{
		B.Life -= Dt;
		if (B.At.Z <= B.Floor && B.Vel.Z <= 0.) { B.At.Z = B.Floor; continue; }
		B.Vel.Z -= 980. * Dt;
		B.At += B.Vel * Dt;
	}
	M.Blobs.RemoveAll([](const FTrickMore::FBlob& B) { return B.Life <= 0.f; });
}

// ---------------------------------------------------------------- the motorcycle: a wheelie. Everything fires faster, until he comes down or falls over

void FCarTrick::StartWheelie(ARoundGame& Round)
{
	if (!More) More = MakeShared<FTrickMore>();
	More->Down = 0.f;
	const ABuggyPawn* Buggy = Round.Car();
	const FVector At = Buggy->GetActorLocation();
	Round.Noise("WheelieUp", At);
	for (int32 i = 0; i < 6; ++i) Round.Fx()->Puff(At - Buggy->GetActorForwardVector() * 110. - FVector(0, 0, 45), FMath::FRandRange(35.f, 70.f), FLinearColor(.8f, .68f, .5f), .6f, .5f, .1f, FMath::VRand() * 160. + FVector(0, 0, 90));
}

void FCarTrick::AdvanceWheelie(ARoundGame& Round, float Dt)
{
	ABuggyPawn* Buggy = Round.Car();
	const FBuggyState& B = Buggy->GetState();
	if (B.GroundedWheels > 0 && B.ForwardSpeed < MoreTricks::Slowest) { Stop(Round); return; }
	// The longer he holds it, the higher the nose and the wilder the wobble. That's how you see that it's time to come down.
	const float Late = 1.f - Charge(), T = float(Round.Crowd()->Clock());
	const float Sway = (1.5f + 5.f * Late * Late) * MoreTricks::Wobble * (.6f * FMath::Sin(T * 5.1f) + .4f * FMath::Sin(T * 8.7f));
	Buggy->SetStunt(MoreTricks::NoseUp + 16.f * Late * Late + Sway, 0.f);
	if (Round.Arms()) Round.Arms()->Loops.FindOrAdd("wheelie_loop") = .9f;
	Beat += Dt * B.Velocity.Size2D() / 100.f;
	if (Beat < 4.f) return;
	Beat = 0.f;
	if (B.GroundedWheels > 0) Round.Fx()->Puff(Buggy->GetActorLocation() - Buggy->GetActorForwardVector() * 110. - FVector(0, 0, 50), 40.f, FLinearColor(.8f, .68f, .5f), .5f, .5f);
}

void FCarTrick::StopWheelie(ARoundGame& Round)
{
	ABuggyPawn* Buggy = Round.Car();
	if (!Buggy) return;
	const FVector At = Buggy->GetActorLocation();
	if (Left > 0.f || !More) { Buggy->SetStunt(0.f, 0.f); Round.Noise("WheelieDown", At); return; }
	// Too long. The motorcycle keeps rolling, he just isn't on top of it for a moment.
	More->Down = MoreTricks::FallSeconds;
	Rest *= MoreTricks::FallRest;
	Buggy->SetStunt(MoreTricks::OnBack, 0.f);
	Buggy->Shake(.6f);
	Round.Noise("WheelieFalls", At);
}

// ---------------------------------------------------------------- the tow truck: a hammer throw. Everybody close by onto the chain, round and round, and off they go

void FCarTrick::StartHammerThrow(ARoundGame& Round)
{
	if (!More) More = MakeShared<FTrickMore>();
	FTrickMore& M = *More;
	M.Chain.Reset(); M.Spin = 0.f; M.bThrown = false;
	const FVector At = Round.Car()->GetActorLocation();
	ACrowd* C = Round.Crowd();
	TArray<FSurfer*> List = C->Gather(FVector2f(At.X, At.Y), Radius * 100.f);
	List.Sort([&At](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared(A.Pos, At) < FVector::DistSquared(B.Pos, At); });
	const float Long = Seconds * LengthScale;
	const int32 Most = FMath::Min(MoreTricks::ChainMost, (int32)UE_ARRAY_COUNT(MoreTricks::Trail));
	for (FSurfer* S : List)
	{
		if (M.Chain.Num() >= Most) break;
		if (C->InAir(*S) || S->Mood == ESurferMood::Fly || C->Clock() < S->FlatUntil || FMath::Abs(S->Pos.Z - At.Z) > 500. || !C->Hold(*S, Long + .3f, ESurferClip::Dragged, true)) continue;
		FTrickMore::FCaught& N = M.Chain.AddDefaulted_GetRef();
		N.Id = S->Id; N.From = S->Pos;
	}
	if (Round.Car()->Model().Name == FTrucks::Tow) FTruckMoves::Get().Towed += M.Chain.Num();
	// The sound is two seconds of spinning, and it has to end when he lets go.
	Round.Noise("HammerSpins", At, 1.f, FMath::Clamp(2.f / FMath::Max(Long * MoreTricks::LetGoAt, .1f), .5f, 2.f));
}

void FCarTrick::AdvanceHammerThrow(ARoundGame& Round, float Dt)
{
	if (!More) return;
	FTrickMore& M = *More;
	ABuggyPawn* Buggy = Round.Car();
	ACrowd* C = Round.Crowd();
	const FVector At = Buggy->GetActorLocation();
	const FVector2f Mid(At.X, At.Y);
	const float A = 1.f - Charge(), Foot = float(At.Z) - Buggy->Model().HullHeight;
	M.Spin = MoreTricks::Turned(A);
	Buggy->SetStunt(0.f, M.Spin);
	FTruckMoves::Get().Hammer = A;
	if (M.Chain.Num() && Round.Arms()) Round.Arms()->Loops.FindOrAdd("tow_truck_winch_loop") = .9f;
	const float Back = Buggy->GetActorRotation().Yaw + M.Spin + 180.f;
	const FVector2f Behind = MoreTricks::Toward(Back), Aside(-Behind.Y, Behind.X);

	Beat += Dt;
	if (Beat > .05f)
	{
		Beat = 0.f;
		const FVector2f Out = MoreTricks::Toward(FMath::FRand() * 360.f);
		Round.Fx()->Puff(FVector(At.X + Out.X * 210., At.Y + Out.Y * 210., Foot + 15.), 60.f, FLinearColor(.8f, .68f, .5f), .6f, .5f, .1f, FVector(Out.X * 300., Out.Y * 300., 60.));
	}
	if (M.bThrown) return;

	const float In = MoreTricks::Soft(A / MoreTricks::HangsAt), Up = MoreTricks::Soft((A - MoreTricks::HangsAt) / .2f);
	for (FSurfer& S : C->Surfers)
	{
		const int32 i = S.bDead || S.Mood != ESurferMood::Held ? INDEX_NONE : M.Chain.IndexOfByPredicate([&S](const FTrickMore::FCaught& X) { return X.Id == S.Id; });
		if (i == INDEX_NONE) continue;
		const FVector2f Hang = Mid + (Behind * MoreTricks::Trail[i].Y + Aside * MoreTricks::Trail[i].X) * 100.f;
		const FVector2f P = FMath::Lerp(MoreTricks::FlatOf(M.Chain[i].From), Hang, In);
		const float Floor = C->Ground(P, S.Pos.Z);
		S.Pos = FVector(P.X, P.Y, FMath::Lerp(Floor, FMath::Max(Floor, Foot), Up) + (MoreTricks::ChainLift * 100.f + 12.f * FMath::Sin(A * 40.f + i)) * Up);
		S.Yaw = MoreTricks::YawOf(P - Mid);
	}
	if (A < MoreTricks::LetGoAt) return;

	// And off they go. Whoever stood close by without a place on the chain gets knocked over by the ones who had one.
	M.bThrown = true;
	const TArray<FTrickMore::FCaught> Thrown = MoveTemp(M.Chain);
	M.Chain.Reset();
	const float Reach = Radius * 100.f;
	TArray<FSurfer*> List = C->Gather(Mid, Reach + 250.f);
	for (FSurfer& S : C->Surfers) if (!S.bDead && Thrown.ContainsByPredicate([&S](const FTrickMore::FCaught& X) { return X.Id == S.Id; })) List.AddUnique(&S);
	for (FSurfer* S : List)
	{
		const bool bMine = S->Mood == ESurferMood::Held && Thrown.ContainsByPredicate([S](const FTrickMore::FCaught& X) { return X.Id == S->Id; });
		if (!bMine && (C->InAir(*S) || FMath::Abs(S->Pos.Z - At.Z) > 500. || FVector2f::Distance(S->Flat(), Mid) > Reach + (S->Info->bBoss ? 250.f : 0.f))) continue;
		const FVector2f Out = (S->Flat() - Mid).GetSafeNormal(), Along(-Out.Y, Out.X);
		const FVector Speed = (bMine ? FVector(Out.X * 750. + Along.X * 1100., Out.Y * 750. + Along.Y * 1100., 780.) : FVector(Out.X * 480., Out.Y * 480., 560.)) * MoreTricks::ThrowPower;
		S->Kick = Speed; if (bMine) S->EndClip = ESurferClip::Blasted;
		C->Hurt(*S, Share(*S), MoreTricks::ByTrick);
		S->Kick = FVector::ZeroVector; S->EndClip = ESurferClip::Num;
		if (S->bDead || S->Info->bBoss) continue;
		if (bMine) C->LetGo(*S, Speed); else C->KnockDown(*S, Speed);
	}
	Round.Fx()->Ring(FVector(At.X, At.Y, Foot + 10.), Reach, FLinearColor(1.f, .72f, .35f), .45f);
	Buggy->Shake(.7f);
	Round.Noise("HammerThrow", At);
}

void FCarTrick::StopHammerThrow(ARoundGame& Round)
{
	FTruckMoves::Get().Hammer = -1.f;
	if (Round.Car()) Round.Car()->SetStunt(0.f, 0.f);
	if (!More) return;
	// Cut short: they slip off the chain.
	const TArray<FTrickMore::FCaught> Still = MoveTemp(More->Chain);
	More->Chain.Reset(); More->Spin = 0.f;
	for (FSurfer& S : Round.Crowd()->Surfers) if (Still.ContainsByPredicate([&S](const FTrickMore::FCaught& X) { return X.Id == S.Id; })) Round.Crowd()->LetGo(S, FVector::ZeroVector);
}

// ---------------------------------------------------------------- the ice cream truck: a giant scoop. The flag says SERVES 1, and that's the whole problem

void FCarTrick::StartDroppedScoop(ARoundGame& Round)
{
	if (!More) More = MakeShared<FTrickMore>();
	FTrickMore& M = *More;
	const ABuggyPawn* Buggy = Round.Car();
	const FVector From = Buggy->GetActorLocation();
	const FVector2f Ahead = MoreTricks::FlatOf(Buggy->GetActorForwardVector()).GetSafeNormal(), Right(-Ahead.Y, Ahead.X), Box = Buggy->Model().Box * Buggy->GetSize();
	const float Aside = MoreTricks::ScoopAside * 100.f;
	FVector2f P = MoreTricks::FlatOf(From) - Ahead * (Box.X + (Aside > 0.f ? 60.f : 300.f));
	if (Aside > 0.f)
	{
		// On the side where the ground is closer to the car's own height, so it doesn't land on a roof or down a cliff. On even ground it changes sides.
		const auto Off = [&](float To) { const FVector2f At = P + Right * (To * (Box.Y + Aside)); return FMath::Abs(Round.Crowd()->Ground(At, From.Z) - From.Z); };
		const float OffRight = Off(1.f), OffLeft = Off(-1.f);
		const bool bRight = FMath::Abs(OffRight - OffLeft) > 60.f ? OffRight < OffLeft : FMath::RandBool();
		P += Right * ((bRight ? 1.f : -1.f) * (Box.Y + Aside));
	}
	M.At = FVector(P.X, P.Y, Round.Crowd()->Ground(P, From.Z));
	M.Yaw = MoreTricks::YawOf(-Ahead) + FMath::FRandRange(-25.f, 25.f); // the flag towards the camera
	M.Stage = 1; M.bLies = false; M.T = 0.f; M.Hop = 1.f;
	M.Fans.Reset();
	Round.Noise("ScoopFalls", M.At);
	FTruckMoves::Get().Scoop = 0.f;
}

void FCarTrick::AdvanceDroppedScoop(ARoundGame& Round, float Dt)
{
	if (!More) return;
	FTrickMore& M = *More;
	ACrowd* C = Round.Crowd();
	M.T += Dt; M.Hop += Dt;
	const FVector2f Mid(M.At.X, M.At.Y);
	if (!M.bLies)
	{
		Left += Dt; // its time starts when it lies there
		if (M.T < MoreTricks::FallsFor) return;
		M.bLies = true; M.T = 0.f; Beat = 1.f;
		Round.Fx()->Burst(M.At, 18, 1.2f, MoreTricks::Pink, MoreTricks::Cream);
		Round.Fx()->Ring(M.At, Radius * 100.f, MoreTricks::Pink, .5f); // everybody in there wants it
		if (Round.Car()) Round.Car()->Shake(.35f * FMath::Clamp(1.4f - float(FVector::Dist(Round.Car()->GetActorLocation(), M.At)) / 2500.f, 0.f, 1.f));
		Round.Noise("ScoopLands", M.At);
	}
	const float Rests = Charge();
	const int32 Stage = Rests > MoreTricks::Half ? 1 : Rests > MoreTricks::Nearly ? 2 : 3;
	if (Stage > M.Stage) { M.Hop = 0.f; M.Fling(M.At, 3, .7f); Round.Noise("ScoopShrinks", M.At); }
	M.Stage = Stage;

	// Five times a second somebody new smells it, and whoever waits moves up into a free place.
	Beat += Dt;
	const bool bLook = Beat > .2f;
	if (bLook)
	{
		Beat = 0.f;
		const double Now = C->Clock();
		for (FSurfer* S : C->Gather(Mid, Radius * 100.f))
		{
			if (M.Fans.Contains(S->Id) || C->InAir(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || S->Mood == ESurferMood::Slide || Now < S->FrozenUntil || Now < S->FlatUntil || FMath::Abs(S->Pos.Z - M.At.Z) > 400.) continue;
			if (!C->Hold(*S, Left + .3f, ESurferClip::Run, true)) continue;
			M.Fans.Add(S->Id, MoreTricks::FindSeat(M.Fans, MoreTricks::YawOf(S->Flat() - Mid), MAX_int32));
		}
	}
	int32 Pulling = 0;
	for (FSurfer& S : C->Surfers)
	{
		int32* Seat = M.Fans.Find(S.Id);
		if (!Seat) continue;
		if (S.bDead || S.Mood != ESurferMood::Held) { M.Fans.Remove(S.Id); continue; }
		const FVector2f Is = S.Flat();
		int32 Ring; float Yaw;
		const int32 First = MoreTricks::SeatAt(*Seat, Ring, Yaw);
		if (bLook && Ring > 0)
			if (const int32 Closer = MoreTricks::FindSeat(M.Fans, MoreTricks::YawOf(Is - Mid), First); Closer != INDEX_NONE) { *Seat = Closer; MoreTricks::SeatAt(Closer, Ring, Yaw); }
		const float Away = MoreTricks::Side[M.Stage - 1] + Ring * 135.f;
		const FVector2f To = Mid + MoreTricks::Toward(Yaw) * Away, Way = To - Is;
		const float Far = Way.Size(), Step = FMath::Max(S.Info->Speed * 100.f * ACrowd::SpeedScale * 1.3f, 480.f) * Dt;
		FVector2f Next = Far <= Step ? To : Is + Way * (Step / Far);
		// Around it, not through it.
		const FVector2f Out = Next - Mid;
		const float R = Out.Size();
		if (R < Away - 1.f) Next += (R > 1.f ? Out / R : MoreTricks::Toward(Yaw)) * FMath::Min(Away - R, Step * 2.f);
		S.Pos = FVector(Next.X, Next.Y, C->Ground(Next, S.Pos.Z));
		const bool bThere = Far < 15.f;
		S.Yaw = MoreTricks::YawOf(bThere ? Mid - Next : Way);
		S.HoldClip = !bThere ? ESurferClip::Run : Ring > 0 ? ESurferClip::Cheer : MoreTricks::Pull;
		if (!bThere || Ring > 0) continue;
		++Pulling;
		if (MoreTricks::Pull == ESurferClip::Attack && S.Clip == ESurferClip::Attack && S.ClipTime > .9f) S.ClipTime = 0.f; // that one plays once, and nobody gives up after one go
	}
	if (Pulling && Round.Arms() && Round.Car()) Round.Arms()->Loops.FindOrAdd("scoop_fight_loop") = FMath::Clamp(1.3f - float(FVector::Dist(M.At, Round.Car()->GetActorLocation())) / 7000.f, 0.f, 1.f);
}

void FCarTrick::StopDroppedScoop(ARoundGame& Round)
{
	if (!More) return;
	FTrickMore& M = *More;
	ACrowd* C = Round.Crowd();
	const TMap<int32, int32> Fans = MoveTemp(M.Fans);
	M.Fans.Reset(); M.Stage = 0;
	if (Left > 0.f)
	{
		// Cut short, so it's simply gone.
		for (FSurfer& S : C->Surfers) if (Fans.Contains(S.Id)) C->LetGo(S, FVector::ZeroVector);
		return;
	}
	// Serves 0.
	const FVector At = M.At;
	const FVector2f Mid(At.X, At.Y);
	const float Reach = Radius * 100.f;
	M.Splat.At = At; M.Splat.Yaw = M.Yaw; M.Splat.T = 0.f;
	M.Fling(At, MoreTricks::BlobCount, 1.f);
	for (FSurfer* S : C->Gather(Mid, Reach + 250.f))
	{
		const bool bMine = S->Mood == ESurferMood::Held && Fans.Contains(S->Id);
		if (!bMine && (C->InAir(*S) || FMath::Abs(S->Pos.Z - At.Z) > 500. || FVector2f::Distance(S->Flat(), Mid) > Reach + (S->Info->bBoss ? 250.f : 0.f))) continue;
		const FVector2f Out = (S->Flat() - Mid).GetSafeNormal();
		const FVector Speed(Out.X * 500., Out.Y * 500., 600.);
		S->Kick = Speed;
		C->Hurt(*S, Share(*S), MoreTricks::ByTrick);
		S->Kick = FVector::ZeroVector;
		if (S->bDead || S->Info->bBoss) continue;
		if (bMine) C->LetGo(*S, Speed); else C->KnockDown(*S, Speed);
	}
	Round.Fx()->Burst(At + FVector(0, 0, 80), 40, 1.7f, MoreTricks::Pink, MoreTricks::Cream);
	Round.Fx()->Ring(At, Reach, MoreTricks::Pink, .45f);
	if (Round.Car()) Round.Car()->Shake(.6f * FMath::Clamp(1.4f - float(FVector::Dist(Round.Car()->GetActorLocation(), At)) / 3000.f, 0.f, 1.f));
	Round.Noise("ScoopBursts", At);
}

// ---------------------------------------------------------------- showing it

void FCarTrick::Draw(ARoundGame& Round, FPropArt& Art)
{
	if (!Crater) Crater = MakeShared<FFlopCrater>(); // any car can get one from the F1 menu
	if (Crater) Crater->Draw(Round);
	if (!More && Kind == MoreTricks::Scoop) More = MakeShared<FTrickMore>();
	if (!More || !Round.Fx()) return;
	FTrickMore& M = *More;
	AFxField* Fx = Round.Fx();
	if (Kind == MoreTricks::Scoop && !M.bAsked)
	{
		// With the car, not with the first drop, so that one doesn't stutter.
		M.bAsked = true;
		for (int32 i = 0; i < 5; ++i)
		{
			const FString Pkg = FString::Printf(TEXT("/Game/Art/Tricks/%s"), MoreTricks::ArtNames[i]);
			if (!FPackageName::DoesPackageExist(Pkg)) continue;
			if (UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *(Pkg + TEXT(".") + MoreTricks::ArtNames[i]), nullptr, LOAD_NoWarn | LOAD_Quiet)) M.Pools[i].Mesh = FInstancePool::Make(Fx, Mesh, 0, true, i < 3, i == 4 ? 16 : 1);
		}
	}
	for (FInstancePool& P : M.Pools) P.Begin();

	// The chain: one from the back of the truck to everybody on it, a piece for every metre like the harpoon's.
	if (M.Chain.Num() && Round.Car())
	{
		const ABuggyPawn* Buggy = Round.Car();
		const FVector2f Behind = MoreTricks::Toward(Buggy->GetActorRotation().Yaw + M.Spin + 180.f) * Buggy->Model().Box.X * Buggy->GetSize();
		// The tow truck has a real hook for it.
		const FTruckMoves& Crane = FTruckMoves::Get();
		const FVector Hook = Crane.bHook && Buggy->Model().Name == FTrucks::Tow ? Crane.Hook : Buggy->GetActorLocation() + FVector(Behind.X, Behind.Y, 40.);
		for (const FSurfer& S : Round.Crowd()->Surfers)
		{
			if (S.bDead || !M.Chain.ContainsByPredicate([&S](const FTrickMore::FCaught& X) { return X.Id == S.Id; })) continue;
			const FVector Way = S.Pos + FVector(0, 0, 70) - Hook;
			const float Long = Way.Size();
			if (Long < 1.f) continue;
			if (!Art.Has("Chain_Meter")) { Fx->Beam(Hook, Hook + Way, 7.f, FLinearColor(.35f, .37f, .4f), .05f); continue; }
			const int32 N = FMath::Clamp(FMath::RoundToInt(Long / 100.f), 1, 20);
			const FQuat Turn = FRotationMatrix::MakeFromYZ(Way.GetSafeNormal(), FVector::UpVector).ToQuat();
			for (int32 i = 0; i < N; ++i) Art.Put("Chain_Meter", FTransform(Turn, Hook + Way * (float(i + 1) / N), FVector(1.f, Long / N / 100.f, 1.f)));
		}
	}

	if (M.Stage > 0)
	{
		FVector At = M.At, Size = FVector::OneVector;
		float Tilt = 0.f;
		if (!M.bLies)
		{
			const float A = FMath::Clamp(M.T / MoreTricks::FallsFor, 0.f, 1.f);
			At.Z += MoreTricks::DropHeight * (1.f - A * A);
			Fx->Disc(M.At, 240.f * (.4f + .6f * A), FLinearColor(.02f, .02f, .03f), .15f + .3f * A);
		}
		else
		{
			if (M.T < .1f) Size = FVector(1.12f, 1.12f, .75f);
			if (M.Hop < .2f) Size *= 1.1f - .1f * M.Hop / .2f;
			if (M.Fans.Num()) Tilt = (M.Stage == 3 ? 9.f : 4.f) * FMath::Sin(M.T * 2.f * PI);
		}
		FInstancePool& P = M.Pools[M.Stage - 1];
		const FTransform Is(FPropArt::Facing(M.Yaw) * FQuat(FRotator(0, 0, Tilt)), At, Size);
		if (P.Mesh) P.Add(Is, M.Seen + FPhonePace::FrameGap() >= GFrameCounter ? M.Was : Is);
		else
		{
			// Until the art is in: three fat slices of strawberry.
			const float Wide = MoreTricks::Side[M.Stage - 1] * 2.f;
			for (int32 i = 0; i < 3; ++i) Fx->Beam(At + FVector(0, 0, i * 130.) * Size.Z, At + FVector(0, 0, (i + 1) * 130.) * Size.Z, Wide * (i == 1 ? 1.f : .75f), i == 1 ? MoreTricks::Cream : MoreTricks::Pink, .1f);
		}
		M.Was = Is; M.Seen = GFrameCounter;
	}
	if (M.Splat.T >= 0.f)
	{
		const float Grow = FMath::Lerp(.2f, 1.f, FMath::Clamp(M.Splat.T / .12f, 0.f, 1.f)), Sunk = FMath::Clamp((M.Splat.T - MoreTricks::SplatSeconds) / MoreTricks::SinksFor, 0.f, 1.f);
		if (M.Pools[3].Mesh) M.Pools[3].Add(FTransform(FPropArt::Facing(M.Splat.Yaw), M.Splat.At - FVector(0, 0, 60.f * Sunk), FVector(Grow)));
		else Fx->Disc(M.Splat.At, 390.f * Grow, MoreTricks::Pink, 1.f - Sunk);
	}
	for (const FTrickMore::FBlob& B : M.Blobs)
	{
		const float Size = B.Size * FMath::Min(B.Life / .4f, 1.f);
		if (M.Pools[4].Mesh) M.Pools[4].Add(FTransform(FRotator(B.At.Z * .8f, B.Size * 900.f, 0), B.At, FVector(Size)));
		else Fx->Beam(B.At, B.At + FVector(0, 0, 40.f * Size), 45.f * Size, MoreTricks::Pink, .1f);
	}
	for (FInstancePool& P : M.Pools) P.End();
}

// ---------------------------------------------------------------- the F1 menu

namespace MoreTricks
{
	static ARoundGame* RoundOf(const UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C ? C->GetRound() : nullptr; }
	/** What the garage says about it. */
	static FString What(FName Trick)
	{
		for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows) if (R.Name("Trick") == Trick) return R.Text("TrickWhat");
		return FString();
	}
	/** On whatever car this is, right now. "Trick on the button" on the page before shows it, and brings the car's own back. */
	static void Do(ARoundGame* G, FName Trick)
	{
		if (!G || !G->Car()) return;
		if (FCarTrick::Forced != Trick) { G->Trick.Drop(*G); FCarTrick::Forced = Trick; G->ResetTrick(); }
		if (G->Trick.IsOn()) return;
		G->Trick.MakeReady();
		G->Trick.Press(*G);
	}

	static FTunePageMaker Page(TEXT("More tricks"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return RoundOf(Me->World()); };
		const auto Percent = [&P](const TCHAR* Name, FName Key, float& V, double Usual, double Most) { float* At = &V; P.Number(Name, TEXT("%"), Key, 10, 0, Most, 0, [At] { return *At * 100.0; }, [At](double To) { *At = To / 100.0; }).Starts(Usual); };

		P.Action(TEXT("A crowd ahead"), [G] { if (ARoundGame* R = G()) R->DropSurfers(60); });
		P.Action(TEXT("On to the next part: fall over, let go, smaller scoop, burst"), [G] { if (ARoundGame* R = G()) R->Trick.HurryUp(); }, [G] { const ARoundGame* R = G(); return !R || !R->Trick.IsOn() ? FString(TEXT("nothing is on")) : FString::Printf(TEXT("%s, %d%% left"), R->Trick.Title(), FMath::RoundToInt(R->Trick.Charge() * 100.f)); });

		P.Action(TEXT("Wheelie: now, on any car. Needs some speed"), [G] { Do(G(), Wheelie); }, [] { return What(Wheelie); });
		Percent(TEXT("Wheelie: faster fire, compared with the table"), "WheelieFire", FireShare, 100, 400);
		P.Number(TEXT("Wheelie: speed it needs"), TEXT("m/s"), "WheelieFrom", 1, 0, 20, 0, [] { return double(FCarTrick::WheelieFrom); }, [](double V) { FCarTrick::WheelieFrom = V; }).Starts(6);
		P.Number(TEXT("Wheelie: how high the nose goes"), TEXT("°"), "WheelieNose", 2, 10, 60, 0, [] { return double(NoseUp); }, [](double V) { NoseUp = V; }).Starts(40);
		Percent(TEXT("Wheelie: wobble"), "WheelieWobble", Wobble, 100, 300);
		Percent(TEXT("Wheelie: rest after falling over"), "WheelieFallRest", FallRest, 150, 400);

		P.Action(TEXT("Hammer throw: now, on any car"), [G] { Do(G(), Hammer); }, [] { return What(Hammer); });
		P.Number(TEXT("Hammer throw: most surfers on the chain"), TEXT(""), "HammerMost", 1, 0, UE_ARRAY_COUNT(Trail), 0, [] { return double(ChainMost); }, [](double V) { ChainMost = FMath::RoundToInt(V); }).Starts(16);
		P.Number(TEXT("Hammer throw: how high they hang"), TEXT("m"), "HammerLift", 0.1, 0, 5, 1, [] { return double(ChainLift); }, [](double V) { ChainLift = V; }).Starts(1.5);
		Percent(TEXT("Hammer throw: how far they fly"), "HammerThrowPower", ThrowPower, 100, 300);

		P.Action(TEXT("Dropped scoop: drop one here, from any car"), [G] { Do(G(), Scoop); }, [] { return What(Scoop); });
		P.Number(TEXT("Dropped scoop: how far beside the car it lands (0: right behind it, where it hides the car)"), TEXT("m"), "ScoopAside", 0.2, 0, 8, 1, [] { return double(ScoopAside); }, [](double V) { ScoopAside = float(V); }).Starts(2.4);
		P.Number(TEXT("Dropped scoop: how many pull at once"), TEXT(""), "ScoopPull", 1, 1, 24, 0, [] { return double(PullMost); }, [](double V) { PullMost = FMath::RoundToInt(V); }).Starts(14);
		P.Number(TEXT("Dropped scoop: blobs when it bursts"), TEXT(""), "ScoopBlobs", 1, 0, 60, 0, [] { return double(BlobCount); }, [](double V) { BlobCount = FMath::RoundToInt(V); }).Starts(12);
		P.Number(TEXT("Dropped scoop: how long the splat stays"), TEXT("s"), "ScoopSplat", 0.5, 0, 20, 1, [] { return double(SplatSeconds); }, [](double V) { SplatSeconds = V; }).Starts(4);
	}, [](UWorld* W) { return RoundOf(W) != nullptr; });
}
#endif
