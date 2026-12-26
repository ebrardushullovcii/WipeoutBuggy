// Fetch, the tow truck, and Sundae Driver, the ice cream truck: shape, feel, music and queue. All places are from the READMEs in art/tow-truck and art/ice-cream-truck.
#include "Trucks.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "RoundGame.h"
#include "WeaponAct.h"

const FName FTrucks::Tow("TowTruck"), FTrucks::IceCream("IceCreamTruck");

namespace Trucks
{
	/** Where one end of the truck hangs, on +X in the art's own axes in metres. Ends on the axle are measured from its middle. */
	struct FEnd { float Track, Along, Radius; FVector SpringTop, SpringLow, LinkTop, LinkLow; };

	static void Hang(FCarModel& C, const FEnd (&Ends)[2])
	{
		static const TCHAR* Names[4][4] = { { TEXT("Spring_FL"), TEXT("ShockTop_FL"), TEXT("ShockRod_FL"), TEXT("Link_FL") }, { TEXT("Spring_FR"), TEXT("ShockTop_FR"), TEXT("ShockRod_FR"), TEXT("Link_FR") },
			{ TEXT("Spring_RL"), TEXT("ShockTop_RL"), TEXT("ShockRod_RL"), TEXT("Link_RL") }, { TEXT("Spring_RR"), TEXT("ShockTop_RR"), TEXT("ShockRod_RR"), TEXT("Link_RR") } };
		for (int32 A = 0; A < 2; ++A)
		{
			const FEnd& E = Ends[A];
			const FVector Axle(0, E.Along, E.Radius);
			C.Parts.Add({ A ? TEXT("Axle_R") : TEXT("Axle_F"), ECarPart::Axle, Axle, FVector::ZeroVector, A });
			for (int32 S = 0; S < 2; ++S)
			{
				const int32 i = A * 2 + S;
				C.Wheels[i] = FVector(-E.Along * 100., (S ? 1. : -1.) * E.Track * 100., E.Radius * 100.); C.Radius[i] = E.Radius * 100.f;
				const FVector Side(S ? 1 : -1, 1, 1); // L is at -X in the art
				const TCHAR* const* N = Names[i];
				C.Parts.Add({ N[0], ECarPart::Stretch, E.SpringTop * Side, (Axle + E.SpringLow) * Side, A });
				C.Parts.Add({ N[1], ECarPart::Aim, E.SpringTop * Side, (Axle + E.SpringLow) * Side, A });
				C.Parts.Add({ N[2], ECarPart::AimLow, E.SpringTop * Side, (Axle + E.SpringLow) * Side, A });
				C.Parts.Add({ N[3], ECarPart::Stretch, E.LinkTop * Side, (Axle + E.LinkLow) * Side, A });
			}
		}
		// The rear brakes don't steer, so they are one mesh with the axle.
		C.CaliperMesh[2] = C.CaliperMesh[3] = nullptr;
	}

	/** The music, and where it plays right now. */
	struct FMemory { int32 Music = 0; TWeakObjectPtr<ACrowd> In; FVector At = FVector::ZeroVector; float NextRattle = 0.f, Louder = 0.f; int32 Coming = 0; };
	static FMemory& Memory() { static FMemory Is; return Is; }

	/**
	 * The chain that grows: whoever comes close to somebody on the harpoon chain grabs hold and comes along, until it's full. They hang on each other's feet, in the order they came.
	 * The dogs themselves are in AArsenal. This borrows a weapon's helpers, but it never fires.
	 */
	class FLeash : public FWeaponAct
	{
	public:
		FLeash() { Weapon = "HarpoonChain"; }
		virtual bool Fire(const FShot& W) override { return false; }
		virtual void Clear() override { Row.Reset(); Dogs.Reset(); Tied.Reset(); }
		int32 Num() const { return Row.Num() + Dogs.Num(); }
		int32 InParcels() const { return Tied.Num(); }

		/** Everybody lets go right now, unhurt. */
		void Drop()
		{
			const TArray<FHand> All = MoveTemp(Row);
			Clear();
			for (const FHand& H : All) if (FSurfer* S = Who(H.Id); S && S->Mood == ESurferMood::Held) Release(*S, FVector::ZeroVector);
		}

		void Pull(float Dt, int32 Most, float Grab, float Longer)
		{
			// ---- who hangs on the dogs. They are on the chain too, and this only counts them
			TArray<int32> Now, Parcel;
			// At its last level the dog ties them into a parcel instead. That isn't a place on the chain, but there's always somebody who holds on to it.
			const bool bWraps = IsEvolved();
			if (Level() > 0) for (const FSurfer& S : Crowd().Surfers)
				if (!S.bDead && S.Mood == ESurferMood::Held && !Row.ContainsByPredicate([&S](const FHand& H) { return H.Id == S.Id; }))
				{
					if (S.HoldClip == ESurferClip::Dragged) Now.Add(S.Id);
					else if (bWraps && S.HoldClip == ESurferClip::Wrapped) Parcel.Add(S.Id);
				}
			// Whoever is tied into a parcel comes along behind the truck as well, so the number at the back counts them once, too. They just don't take a place on the chain.
			for (int32 Id : Now) if (!Dogs.Contains(Id) && !Tied.Contains(Id)) ++FTruckMoves::Get().Towed;
			for (int32 Id : Parcel) if (!Tied.Contains(Id) && !Dogs.Contains(Id)) ++FTruckMoves::Get().Towed;
			Dogs = MoveTemp(Now);
			Tied = Parcel;

			const bool bMoving = Car()->GetState().Velocity.Size2D() > 500.;
			if (bMoving && (Num() || Parcel.Num())) FTruckMoves::Get().bRattle = true;

			// ---- somebody else comes too close
			if (bMoving && Num() + Parcel.Num() && Num() < Most && Grab > 0.f)
			{
				const FShot W = Shot();
				TArray<int32> Holds = Dogs;
				for (const FHand& H : Row) Holds.Add(H.Id);
				Holds.Append(Parcel);
				for (int32 Id : Holds)
				{
					const FSurfer* Tail = Who(Id);
					if (!Tail) continue;
					const FVector At = Tail->Pos;
					for (FSurfer* S : Near(At, Grab * 100.f, W))
					{
						if (Num() >= Most) break;
						const float Long = W.L->StopSeconds * Longer;
						if (Holds.Contains(S->Id) || Crowd().InAir(*S) || !Catch(*S, Long + .1f, ESurferClip::Dragged)) continue;
						Row.Add({ S->Id, Row.Num() ? Row.Last().Id : Id, Long });
						++FTruckMoves::Get().Towed;
					}
				}
			}

			// ---- along behind whoever is ahead. The first of them hangs on somebody the dogs have, and on the truck itself once that one is gone
			const FVector Hook = FTruckMoves::Get().bHook ? FTruckMoves::Get().Hook : CarAt() - Ahead() * 330.;
			TArray<int32> Off;
			for (FHand& H : Row)
			{
				H.Left -= Dt;
				FSurfer* S = Who(H.Id);
				if (!S || S->Mood != ESurferMood::Held || H.Left <= 0.f) { Off.Add(H.Id); continue; }
				const FSurfer* Lead = Who(H.Behind);
				const bool bLead = Lead && Lead->Mood == ESurferMood::Held;
				const FVector To = S->Pos - (bLead ? Lead->Pos : Hook);
				const double Far = To.Size2D(), Room = bLead ? 125. : 420.;
				if (Far > Room) { S->Pos.X -= To.X * (1. - Room / Far); S->Pos.Y -= To.Y * (1. - Room / Far); }
				S->Pos.Z = Floor(S->Flat(), S->Pos.Z);
				S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
			}
			// Like with the dogs, the hit comes when they let go. It can end the round, so nothing of the list is touched after it.
			Row.RemoveAll([&Off](const FHand& H) { return Off.Contains(H.Id); });
			for (int32 Id : Off)
			{
				FSurfer* S = Who(Id);
				if (!S || S->bDead || !Car()) continue;
				const FShot W = Shot();
				FBlow Blow; Blow.Kick = Car()->GetState().Velocity * .6 + FVector(Dice().FRandRange(-250.f, 250.f), Dice().FRandRange(-250.f, 250.f), 800.);
				Release(*S, Blow.Kick * .6);
				Wound(*S, W.Damage, W, Blow);
			}
		}

	private:
		struct FHand { int32 Id = 0, Behind = 0; float Left = 0.f; };
		TArray<FHand> Row;
		TArray<int32> Dogs, Tied;
	};
	static FLeash& Leash() { static FLeash Is; return Is; }
}

float FTrucks::DragTime(const ARoundGame& Round)
{
	const ABuggyPawn* Car = Round.Car();
	if (!Car || Car->Model().Name != Tow) return 1.f;
	const float Time = Round.CarStats().Stats.FindRef("DragTime");
	return Time > 0.f ? Time * ChainTime : 1.f;
}

FCarModel MakeTowTruck()
{
	FCarModel C;
	C.Name = FTrucks::Tow;
	C.Folder = TEXT("/Game/Art/Cars/TowTruck/");
	C.HullHeight = 98.f; C.Mass = 1650.f; C.CentreOfMass = -36.f;
	C.Hull = FVector(240, 98, 30); C.Inertia = FVector(1.4f, 1.15f, 1.1f);
	C.Roof = FVector(10, 0, 78); C.RoofSize = FVector2f(62, 92);
	Trucks::Hang(C, { { 1.10f, -1.56f, .62f, FVector(.53, -1.44, 1.30), FVector(.51, .12, .02), FVector(.34, -.66, .66), FVector(.46, .08, -.12) },
		{ 1.14f, 1.56f, .70f, FVector(.53, 1.44, 1.32), FVector(.51, -.12, .02), FVector(.34, .66, .66), FVector(.46, -.08, -.12) } });
	C.Parts.Add({ TEXT("Shaft_F"), ECarPart::Stretch, FVector(0, -.58, .70), FVector(0, -1.20, .63), 0 });
	C.Parts.Add({ TEXT("Shaft_R"), ECarPart::Stretch, FVector(0, .58, .70), FVector(0, 1.20, .71), 1 });
	C.Seat = FVector(10, 0, 32);
	C.Exhaust = FVector(-272, 116, -23); C.bOnePipe = true;
	C.FlameSize = 1.4f; C.DustSize = 1.5f; C.EnginePitch = 0.72f;
	C.Box = FVector2f(290, 163); C.WaveSize = 1.45f;
	C.PartsAt = FVector(1.1, 1.2, 1.2);
	C.Feel = [](UBuggyTuning& T)
	{
		// An old dog: heavy, in no hurry, and it swings its behind through every bend.
		T.SteerAngleSlow = 34.f; T.SteerAngleFast = FMath::Min(T.SteerAngleFast, 15.f);
		T.SteerResponse *= 0.65f; T.TurnIn *= 0.72f; T.GripStiffness *= 0.8f;
		T.LeanAmount *= 1.35f; T.AntiRoll *= 0.8f; T.TravelUp = 0.20f; T.TravelDown = 0.25f; T.SpringHz = 1.45f;
		T.DriftAngle *= 0.95f; T.DriftSwitchSeconds *= 1.2f; T.DriftSnap *= 0.8f;
		T.FlipRate *= 0.8f; T.FlipBuild *= 0.7f; T.AirLean *= 0.8f; T.RightingRate *= 0.85f; T.RollGuard *= 1.15f; T.HillHelp = FMath::Max(T.HillHelp, 0.8f);
		T.CamDistance *= 1.2f; T.CamHeight *= 1.18f; T.CamTurn *= 0.88f; T.CamShake *= 1.3f;
	};
	return C;
}

FCarModel MakeIceCreamTruck()
{
	FCarModel C;
	C.Name = FTrucks::IceCream;
	C.Folder = TEXT("/Game/Art/Cars/IceCreamTruck/");
	C.HullHeight = 91.f; C.Mass = 1450.f; C.CentreOfMass = -34.f;
	C.Hull = FVector(230, 96, 29); C.Inertia = FVector(1.45f, 1.2f, 1.15f);
	C.Roof = FVector(-45, 0, 76); C.RoofSize = FVector2f(62, 90);
	Trucks::Hang(C, { { 1.08f, -1.55f, .50f, FVector(.50, -1.55, 1.19), FVector(.50, 0, .07), FVector(.34, -.78, .56), FVector(.44, .06, -.05) },
		{ 1.17f, 1.50f, .66f, FVector(.62, 1.50, 1.36), FVector(.62, 0, .08), FVector(.36, .72, .56), FVector(.50, -.09, -.08) } });
	C.Parts.Add({ TEXT("Shaft_R"), ECarPart::Stretch, FVector(0, .74, .60), FVector(0, 1.20, .68), 1 });
	C.Seat = FVector(-42, 0, 22);
	C.Exhaust = FVector(-280, 102, -27);
	C.FlameSize = 1.2f; C.DustSize = 1.3f; C.EnginePitch = 0.85f;
	C.Box = FVector2f(284, 178); C.WaveSize = 1.3f;
	C.PartsAt = FVector(1.1, 1.15, 1.1);
	C.Feel = [](UBuggyTuning& T)
	{
		// Small wheels in front and doughnuts behind: it wobbles into a corner and then slides on as if somebody had spilled the stock.
		T.SteerAngleSlow = 36.f; T.SteerResponse *= 0.8f; T.TurnIn *= 0.9f;
		T.LeanAmount *= 1.5f; T.AntiRoll *= 0.75f; T.TravelUp = 0.20f; T.TravelDown = 0.25f; T.SpringHz = 1.4f;
		T.DriftAngle *= 1.12f; T.DriftSwitchSeconds *= 1.05f; T.DriftSnap *= 0.9f;
		T.FlipRate *= 0.85f; T.FlipBuild *= 0.8f; T.RollGuard *= 1.1f; T.HillHelp = FMath::Max(T.HillHelp, 0.75f);
		T.CamDistance *= 1.18f; T.CamHeight *= 1.14f; T.CamTurn *= 0.92f;
	};
	return C;
}

// ---------------------------------------------------------------- the round

void FTrucks::Reset()
{
	Trucks::FMemory& M = Trucks::Memory();
	if (ACrowd* C = M.In.Get(); C && M.Music) C->StopAttracting(M.Music);
	M = Trucks::FMemory();
	Trucks::Leash().Clear();
	FTruckMoves::Get() = FTruckMoves();
}

void FTrucks::Advance(ARoundGame& Round, ABuggyPawn& Car, float Dt)
{
	Trucks::FMemory& M = Trucks::Memory();
	FTruckMoves& Looks = FTruckMoves::Get();
	ACrowd* C = Round.Crowd();
	const FName Name = Car.Model().Name;
	Looks.Scoop += Dt;
	M.NextRattle -= Dt; M.Louder -= Dt;
	if (Looks.bRattle && Name == Tow && M.NextRattle <= 0.f) { Round.Noise("TowChain", Car.GetActorLocation()); M.NextRattle = .7f; }
	Looks.bRattle = false;

	// ---- the chain. A hammer throw takes everybody it can get, so it starts with a free chain
	Trucks::FLeash& Leash = Trucks::Leash();
	Leash.Arms = Round.Arms();
	if (Leash.Arms)
	{
		const TMap<FName, float>& Mine = Round.CarStats().Stats;
		if (Name == Tow && Looks.Hammer < 0.f) Leash.Pull(Dt, FMath::RoundToInt(Mine.FindRef("DragMost") * ChainMost), Mine.FindRef("DragGrab") * ChainGrab, DragTime(Round));
		else if (Leash.Num()) Leash.Drop();
	}

	// ---- the music. Whoever walks to the tank hears it, comes along for a bit, and then has had enough of it for a while
	const TMap<FName, float>& Stats = Round.CarStats().Stats;
	const float Reach = Name == IceCream ? Stats.FindRef("LureRadius") * MusicReach : 0.f, Stay = Stats.FindRef("LureSeconds") * MusicStay;
	if (C != M.In.Get()) { M.Music = 0; M.In = C; }
	if (Reach <= 0.f || Stay <= 0.f)
	{
		if (M.Music) C->StopAttracting(M.Music);
		M.Music = 0;
		return;
	}
	// The queue starts behind the truck, where the sign is.
	M.At = Car.GetActorLocation() - Car.GetActorForwardVector() * (Car.Model().Box.X + 60.f) * Car.GetSize();
	FAttraction* Now = M.Music ? C->Attraction(M.Music) : nullptr;
	if (!Now)
	{
		FAttraction A;
		A.Kind = "IceCream";
		A.Falls = [&Round](FSurfer& S) { if (S.Id % 3 == 0) Round.Detail("surfer_voice_icecream", S.Pos, 5.f, true); };
		A.Where = [] { return Trucks::Memory().At; };
		A.Ring = 1.f; A.Holds = 60; A.Rest = Round.Rule("LureRestSeconds");
		A.bGroundOnly = true;
		A.Clip = ESurferClip::Cheer;
		A.Arrives = [](FSurfer&) { ++FTruckMoves::Get().Served; };
		M.Music = C->Attract(MoveTemp(A));
		Now = C->Attraction(M.Music);
	}
	if (Now)
	{
		Now->Reach = Reach; Now->Stay = Stay; Now->Walk = Stay;
		// The way there counts, too: whoever walks for four of six seconds stands there for two. And nobody runs after a truck that's long gone.
		const FVector2f Here(M.At.X, M.At.Y);
		for (FSurfer& S : C->Surfers)
			if (S.Lure == M.Music && !S.bDead)
			{
				if (!S.bLureThere) S.LureStay = FMath::Max(float(S.LureUntil - C->Clock()), .1f);
				if (FVector2f::DistSquared(S.Flat(), Here) > FMath::Square(Reach * 160.f)) S.LureUntil = 0.;
			}
		if (Now->Coming + Now->There > M.Coming) M.Louder = 3.f;
		M.Coming = Now->Coming + Now->There;
	}
	// Four decibels more for a moment when somebody new comes.
	if (Round.Arms() && MusicLoud > 0.f) Round.Arms()->Loops.FindOrAdd("ice_cream_truck_jingle_loop") = MusicLoud * (M.Louder > 0.f ? 1.f : .63f);
}

float FTrucks::Queued(const ARoundGame& Round, const FSurfer& S, const FDamageFrom& From)
{
	const Trucks::FMemory& M = Trucks::Memory();
	if (!M.Music || S.Lure != M.Music || !S.bLureThere || From.IsCar() || !From.Item.IsNone() || !Round.Car() || Round.Car()->Model().Name != IceCream) return 1.f;
	return 1.f + FNewCars::Num(IceCream, "TowerBonusValue");
}

FString FTrucks::SayChain(ARoundGame* Round)
{
	if (!Round || !Round->Car() || Round->Car()->Model().Name != Tow || !Round->Crowd()) return TEXT("only with the tow truck");
	const TMap<FName, float>& Mine = Round->CarStats().Stats;
	const int32 Tied = Trucks::Leash().InParcels();
	return FString::Printf(TEXT("%d of %d%s, and whoever comes within %.1f m"), Trucks::Leash().Num(), FMath::RoundToInt(Mine.FindRef("DragMost") * ChainMost), Tied ? *FString::Printf(TEXT(", %d in parcels"), Tied) : TEXT(""), Mine.FindRef("DragGrab") * ChainGrab);
}

FString FTrucks::Say(ARoundGame* Round)
{
	if (!Round || !Round->Car() || Round->Car()->Model().Name != IceCream || !Round->Crowd()) return TEXT("only with the ice cream truck");
	const FAttraction* A = Round->Crowd()->Attraction(Trucks::Memory().Music);
	return A ? FString::Printf(TEXT("%d in the queue, %d on their way, reaches %.0f m"), A->There, A->Coming, A->Reach) : FString(TEXT("the music plays as soon as the round runs"));
}
