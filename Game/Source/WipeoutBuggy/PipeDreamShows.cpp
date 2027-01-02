#include "PipeDreamShows.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceSound.h"
#include "RaceFeel.h"
#include "RaceTrack.h"

namespace PipeDreamFacts
{
	// ---- from bathtub.json, sneaking-forest.json and toll-booth.json in art/race-canyon/pieces. Metres and degrees in Blender's axes, and stations along the road
	static constexpr double TubX = 988.08, TubY = -371.309, TubZ = 40.2;
	static constexpr float TubYaw = 60.f, LipStation = 1745.06f, TubLaunch = 5.f;
	static const FVector HangSpot(98873.9, 38496.8, 4340.), SplashSpot(98873.9, 38496.8, 2238.);

	static constexpr float ForestStation = 1578.f;
	struct FFir { const ANSICHAR* Piece; float Size, Late; double X, Y; float Yaw, Speed; double ToX, ToY; float Run; };
	static const FFir Firs[5] = {
		{ "SneakyFir_Flowers", 0.97f, 0.00f, 825.56, -407.48, -113.4f, 2.47f, 788.01, -401.25, 10.39f },
		{ "SneakyFir_Stripes", 1.05f, 0.12f, 835.97, -409.70, -105.6f, 2.68f, 801.87, -405.92, 11.25f },
		{ "SneakyFir_Flowers", 0.85f, 0.22f, 846.54, -408.53, -98.1f, 2.17f, 820.80, -410.84, 9.11f },
		{ "SneakyFir_Stripes", 0.94f, 0.10f, 857.27, -408.11, -90.3f, 2.40f, 856.70, -411.73, 10.07f },
		{ "SneakyFir_Kid", 0.60f, 0.55f, 865.03, -403.92, -84.3f, 1.53f, 870.43, -408.50, 6.43f } };
	/** Nobody tiptoes longer than this, for the case that the car they wait for never comes. */
	static constexpr float LongestSneak = 9.f;

	static constexpr float PaperStation = 1831.f, PaperHigh = 4.2f, CarNose = 2.2f;
	static constexpr double PaperX = 1047.856, PaperY = -438.601, PaperZ = 32.268, BoothX = 1043.203, BoothY = -454.118, BoothZ = 33.213;
	static constexpr float TollYaw = 253.31f, PaperRoll = 5.37f;

	/** All of these were measured on the track as it was built. Where it got longer, they stand beside the same spot of the road. */
	static FVector ToGame(double X, double Y, double Z) { return FRaceFeel::Place(FVector(X * 100., -Y * 100., Z * 100.)); }
	static FVector2D ToGame(double X, double Y) { return FVector2D(ToGame(X, Y, 0.)); }
	/** Blender turns the other way round. The art's front is -Y there and +Y here, so nothing else is needed. */
	static FQuat Turned(float Yaw) { return FQuat(FVector::UpVector, FMath::DegreesToRadians(-Yaw)); }
	static FVector2D FrontOf(float Yaw) { const double A = FMath::DegreesToRadians(Yaw); return FVector2D(FMath::Sin(A), FMath::Cos(A)); }
	static float YawOf(const FVector2D& Way) { return float(FMath::RadiansToDegrees(FMath::Atan2(Way.X, Way.Y))); }
	static float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}
using namespace PipeDreamFacts;

void UPipeDreamStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<ARaceTrack> It(&World); It; ++It) if (It->TrackName == "PipeDream") { World.SpawnActor<APipeDreamShows>(); return; }
}

APipeDreamShows::APipeDreamShows()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics; // after the cars have moved
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
	Booth = CreateDefaultSubobject<UBoxComponent>("Booth");
	Booth->SetupAttachment(RootComponent);
	Booth->SetMobility(EComponentMobility::Movable);
	Booth->SetCollisionProfileName("BlockAll");
	Booth->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Booth->SetGenerateOverlapEvents(false);
	Booth->SetCanEverAffectNavigation(false);
}

APipeDreamShows* APipeDreamShows::Get(const UWorld* World)
{
	if (World) if (TActorIterator<APipeDreamShows> It(World); It) return *It;
	return nullptr;
}

float APipeDreamShows::Num(FName Name)
{
	const float* Mine = Changed.Find(Name);
	return Mine ? *Mine : FRaceData::Get().Rule(Name);
}

void APipeDreamShows::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	if (FMath::IsNearlyEqual(FRaceData::Get().Rule(Name), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

void APipeDreamShows::BeginPlay()
{
	Super::BeginPlay();
	for (TActorIterator<ARaceTrack> It(GetWorld()); It; ++It) Track = *It;
	Art.Setup(this, TEXT("finale.json"));
	bTub = Art.Has("PipeTub") && Art.Has("PipeTub_Kip");
	bFirs = Art.Has("SneakyFir_Flowers") && Art.Has("SneakyFir_Stripes") && Art.Has("SneakyFir_Kid");
	bToll = Art.Has("TollBooth") && Art.Has("TollPaper");
	// The level is still loading, so now is the time for the models as well.
	if (bTub) for (const FName N : { FName("PipeTub"), FName("PipeTub_Kip") }) Art.Need(N);
	if (bFirs) for (const FFir& F : Firs) Art.Need(F.Piece);
	if (bToll) for (const FName N : { FName("TollBooth"), FName("TollPaper") }) Art.Need(N);
	PrepareCrossing();
	for (TActorIterator<AActor> It(GetWorld()); It; ++It) if (It->ActorHasTag("RockStop")) Rocks.Add(*It);
	// In the booth's own space, from its README: from -3.65, -3.92 to 4.35, 2.61, and 8 m high.
	Booth->SetBoxExtent(FVector(400., 326.5, 400.));
	Booth->SetWorldLocationAndRotation(ToGame(BoothX, BoothY, BoothZ) + Turned(TollYaw).RotateVector(FVector(35., 65.5, 400.)), Turned(TollYaw));
	Reset();
}

void APipeDreamShows::Reset()
{
	CrossAt = TubAt = SneakAt = FreezeAt = PanicAt = WokeAt = TornAt = Never;
	bPlayerTore = false;
	ToPaperWas.Reset();
	for (FVector& F : Feet) F = FVector(1e9);
}

void APipeDreamShows::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_APipeDreamShows_Tick);
	Super::Tick(Dt);
	if (!Race) if (const ARaceGameMode* M = GetWorld()->GetAuthGameMode<ARaceGameMode>()) Race = M->GetDirector();
	if (!Race || !Track) return;
	Was = Clock;
	Clock = Race->GetClock();
	const float Step = FMath::Min(Dt, 0.05f);
	LoopWas = Loop;
	Loop += Step;
	// A new race, or one that starts somewhere else: the clock jumps.
	const int32 RunNow = Race->GetRuns();
	if ((RunWas >= 0 && RunNow != RunWas) || FMath::Abs(Clock - Was - Step) > 0.5f) { Was = Clock; Reset(); }
	RunWas = RunNow;
	Watch();
	WatchPaper();
	Art.Begin();
	if (bTub && bTubOn) ShowTub();
	if (bFirs && bFirsOn) ShowFirs();
	if (bToll && bTollOn) ShowToll();
	Art.End();
	if (bCrossing)
	{
		Crossing.Begin();
		if (bCrossingOn) ShowCrossing();
		Crossing.End();
	}
	const bool bSolid = bToll && bTollOn && bBoothSolid;
	if (bSolid != (Booth->GetCollisionEnabled() != ECollisionEnabled::NoCollision)) Booth->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

// The two high pipes stop on either side of the second breakaway span.
// Measure from the fixed bridge station, never from the piece that drops.
void APipeDreamShows::PrepareCrossing()
{
	if (!Track || Track->BuiltLength <= 0.f || !Track->Bridges.IsValidIndex(1)) return;
	FVector Along;
	const FVector Centre = Track->At(Track->Bridges[1], 0.f, -1, &Along) + FVector(0., 0., 1470.);
	const FVector Across = (FVector::UpVector ^ Along).GetSafeNormal();
	JetMouth = Centre - Across * 3070.;
	JetEnd = Centre + Across * 2940.;
	Crossing.Setup(this, TEXT("props.json"), true);
	Crossing.SetShadows(false);
	for (FName Piece : { FName("Water_Jet"), FName("Jet_Splash"), FName("PoolCaptain"), FName("PoolDuckling") })
	{
		if (!Crossing.HasModel(Piece)) return;
		Crossing.Need(Piece);
	}
	bCrossing = true;
}

void APipeDreamShows::ShowCrossing()
{
	if (Race->GetPhase() != ERacePhase::Race) return;
	if (CrossAt == Never)
	{
		const FRacer* Driver = Race->GetPlayer();
		if (!Driver) return;
		const float To = Track->Bridges[1] - Driver->Spot.S;
		if (To < 0.f || To > FMath::Clamp(float(Driver->Vel.Size2D()) * .068f, 135.f, 170.f)) return;
		CrossNow();
	}
	const float T = Clock - CrossAt;
	// A 60 m flight in 2.45 s, falling at 9.81 m/s². The last duck misses the
	// others by a beat. The back of the stream follows it into the far pipe.
	constexpr float Flight = 2.45f, Stop = 3.85f;
	if (T < 0.f || T > Stop + Flight + .3f) return;
	const FVector Span = JetEnd - JetMouth;
	const auto At = [&](float U)
	{
		return JetMouth + Span * U + FVector(0., 0., 490.5 * Flight * Flight * U * (1.f - U));
	};
	const auto Aim = [](const FVector& D) { return FRotationMatrix::MakeFromYZ(D, FVector::UpVector).ToQuat(); };
	const float Front = T / Flight, Back = (T - Stop) / Flight;
	for (int32 i = 0; i < 8; ++i)
	{
		const float A = FMath::Max(Back, i / 8.f), B = FMath::Min(Front, (i + 1) / 8.f);
		if (B - A < .003f) continue;
		const FVector Start = At(A), D = At(B) - Start;
		Crossing.Put("Water_Jet", FTransform(Aim(D), Start, FVector(5., D.Size() / 1000., 5.)), "Jet_Run", T + .03f * i, &Stream[i]);
	}
	if (T >= Flight)
	{
		const float Size = 4.f * PipeDreamFacts::Smooth((T - Flight) / .12f) * PipeDreamFacts::Smooth((Stop + Flight + .3f - T) / .3f);
		if (Size > .01f) Crossing.Put("Jet_Splash", FTransform(Aim(-Span), JetEnd, FVector(Size)), "Splash_Loop", T, &Spray);
	}
	constexpr float Starts[] = { .55f, 1.14f, 1.67f, 2.20f, 3.3f };
	for (int32 i = 0; i < 5; ++i)
	{
		const float U = (T - Starts[i]) / Flight;
		if (U <= 0.f || U >= 1.f) continue;
		const float Up = PipeDreamFacts::Smooth(FMath::Min(U, 1.f - U) * 11.f);
		const FVector Tangent = Span + FVector(0., 0., 490.5 * Flight * Flight * (1.f - 2.f * U));
		const FTransform Pose(Aim(Tangent), At(U) + FVector(0., 0., 60. * Up), FVector(Up * (i == 0 ? 1.55 : 1.05)));
		if (i == 0) Crossing.Put("PoolCaptain", Pose, "Captain_Salute", FMath::Max(0.f, U * Flight - .75f), &Ducks[i]);
		else Crossing.Put("PoolDuckling", Pose, "Duckling_Idle", T + i * .2f, &Ducks[i]);
	}
}

bool APipeDreamShows::Counts(const FRacer& X) const { return X.Down <= 0.f && X.Fall <= 0.f && (!bWaitForPlayer || X.bPlayer || !Race->GetPlayer()); }

void APipeDreamShows::Watch()
{
	if (Race->GetPhase() == ERacePhase::Count) return;
	const float Lip = FRaceFeel::Station(LipStation), Forest = FRaceFeel::Station(ForestStation), Sheet = FRaceFeel::Station(PaperStation);
	const float Sneak = Num("FirsSneakMetres"), Freeze = Num("FirsFreezeMetres"), Panic = Num("FirsPanicMetres");
	for (const FRacer& X : Race->GetRacers())
	{
		if (!Counts(X)) continue;
		const float Speed = float(X.Vel.Size()) * 0.01f, S = X.Spot.S;
		const bool bRoad = X.Spot.Cut < 0;

		// The bathtub. The shortcut through the pipe ends just before the jump, so whoever is in there counts too, along their own way.
		if (TubAt <= Never)
		{
			float ToLip = Lip - S;
			if (!bRoad)
			{
				const FRaceCut& C = Track->Cuts[X.Spot.Cut];
				ToLip = C.End > Lip - 250.f && C.End < Lip ? C.Length - X.Spot.CutS + Lip - C.End : -1.f;
			}
			if (ToLip > 0.f && ToLip <= FMath::Clamp(Speed * Num("TubSeconds"), Num("TubMetresLeast"), Num("TubMetresMost"))) TubAt = Clock;
		}

		if (!bRoad) continue;
		// The firs. Only the road leads past them.
		const float ToForest = Forest - S;
		if (ToForest > -40.f)
		{
			if (SneakAt <= Never && ToForest <= Sneak) SneakAt = Clock;
			if (FreezeAt <= Never && ToForest <= Freeze) FreezeAt = Clock;
			if (PanicAt <= Never && ToForest <= Panic) PanicAt = Clock;
		}

		// The guard. Behind his paper nobody wakes him any more.
		const float ToPaper = Sheet - S - CarNose;
		if (ToPaper > -20.f && WokeAt <= Never && ToPaper <= Speed * Num("TollWakeSeconds")) WokeAt = Clock;
	}
}

bool APipeDreamShows::PaperInSight(const FRacer& Me, float Ahead) const
{
	if (Ahead > Num("TollUnseenMetres")) return false;
	if (Ahead < 60.f) return true;
	// Hills and rocks hide it, and one end of it showing is enough to see it.
	const FVector Eye = Me.Car->CameraPlace().GetLocation(), Middle = ToGame(PaperX, PaperY, PaperZ), Across = Turned(TollYaw).GetAxisX();
	FCollisionQueryParams Q;
	Q.AddIgnoredActor(this);
	for (const double Side : { 0., -1200., 1200. })
	{
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByObjectType(Hit, Eye, Middle + Across * Side + FVector(0, 0, 350), FCollisionObjectQueryParams(ECC_WorldStatic), Q)) return true;
	}
	return false;
}

void APipeDreamShows::WatchPaper()
{
	const TArray<FRacer>& All = Race->GetRacers();
	const float Sheet = FRaceFeel::Station(PaperStation);
	const FRacer* Me = Race->GetPlayer();
	const bool bFirstLook = ToPaperWas.Num() != All.Num();
	if (bFirstLook) ToPaperWas.Init(-1.f, All.Num());
	bool bClear = true;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRacer& X = All[i];
		// In a shortcut or on the way back from a fall, nobody touches it.
		const bool bThere = X.Spot.Cut < 0 && X.Fall <= 0.f;
		const float To = bThere ? Sheet - X.Spot.S - CarNose : -1.f, From = ToPaperWas[i];
		ToPaperWas[i] = To;
		if (bThere && To < 25.f && To > -15.f) bClear = false;
		// Through it, and not put down behind it. A car that lies on its side and slides tears it too.
		if (bFirstLook || !bThere || From <= 0.f || To > 0.f || From - To > 15.f) continue;
		const bool bUnder = X.Spot.Above < PaperHigh;
		if (X.bPlayer) bPlayerTore = true; // over it or through it: from now on it stays as it is
		if (bUnder && TornAt <= Never) TornAt = Clock;
	}
	// A rival tore it before the player got there. The guard has put up another one by then, but never while the player looks or a car is close.
	if (!bWaitForPlayer || !Me || bPlayerTore || TornAt <= Never || Clock - TornAt < 3.f || !bClear) return;
	const float Ahead = Sheet - Me->Spot.S - CarNose;
	if (Ahead > 0.f && !PaperInSight(*Me, Ahead)) TornAt = Never;
}

void APipeDreamShows::Say(const ANSICHAR* Sound, const FVector& At, float Volume, float Pitch) const
{
	if (URaceSound* S = Race->GetSound()) S->Say(Sound, &At, Volume * Loud, Pitch);
}

// ---------------------------------------------------------------- the bathtub

void APipeDreamShows::ShowTub()
{
	if (TubAt <= Never) return; // the bulge in the pipe is there from the start of the clip
	const float T = Clock - TubAt;
	const FTransform At(Turned(TubYaw), ToGame(TubX, TubY, TubZ), FVector(TubSize));
	const bool bFloats = T >= TubLaunch;
	const FName Clip = bFloats ? "Tub_Float" : "Tub_Launch";
	const float Time = bFloats ? T - TubLaunch : T;
	// Kip is a piece of his own with the same clips. His seat is already in them.
	Art.Put("PipeTub", At, Clip, Time, &TubMemo);
	Art.Put("PipeTub_Kip", At, Clip, Time, &RiderMemo);

	const FVector Mouth = At.GetLocation(), Hang = FRaceFeel::Place(HangSpot), Pool = FRaceFeel::Place(SplashSpot);
	if (Passes(TubAt, 0.f)) Say("drain_open", Mouth);
	if (Passes(TubAt, 0.5f)) Say("whirlpool_geyser", Mouth);
	if (Passes(TubAt, 1.33f)) Say("castle_flag", Hang);
	if (Passes(TubAt, 2.07f)) Say("walkabout_gulp", Hang);
	if (Passes(TubAt, 2.47f)) Say("surfer_voice_wipeout", Hang);
	if (Passes(TubAt, 3.03f)) { Say("cannon_splash", Pool); Say("whirlpool_geyser", Pool, 0.8f, 0.8f); }
	if (Passes(TubAt, 5.f)) Say("surfer_voice_cheer", Pool);
}

// ---------------------------------------------------------------- the sneaking forest

float APipeDreamShows::Ground(const FVector2D& At) const
{
	// The road beside them says where to look.
	const double Road = Track->At(FRaceFeel::Station(ForestStation)).Z;
	FCollisionQueryParams Q;
	Q.AddIgnoredActor(this);
	for (const TWeakObjectPtr<AActor>& R : Rocks) if (R.IsValid()) Q.AddIgnoredActor(R.Get());
	FHitResult Hit;
	const FVector Top(At.X, At.Y, Road + 2500.), Bottom(At.X, At.Y, Road - 3000.);
	return float(GetWorld()->LineTraceSingleByObjectType(Hit, Top, Bottom, FCollisionObjectQueryParams(ECC_WorldStatic), Q) ? Hit.ImpactPoint.Z : Road);
}

void APipeDreamShows::FirsNow()
{
	// As if a car came at a normal speed.
	SneakAt = Clock;
	FreezeAt = Clock + 3.f;
	PanicAt = Clock + 4.5f;
}

void APipeDreamShows::ShowFirs()
{
	FVector First = FVector::ZeroVector;
	for (int32 i = 0; i < FMath::Clamp(FirCount, 0, 5); ++i)
	{
		const FFir& F = Firs[i];
		const FVector2D From = ToGame(F.X, F.Y), Goal = ToGame(F.ToX, F.ToY);
		FName Clip = "Fir_Peek";
		float Time = Loop + i * 0.7f, Yaw = F.Yaw;
		FVector2D At = From;
		if (SneakAt > Never)
		{
			// Everybody notices a little later than the one in front, and gets scared at different moments too.
			const float T = Clock - SneakAt;
			const float Stops = FreezeAt > Never ? FMath::Min(FreezeAt - SneakAt + F.Late, LongestSneak) : LongestSneak;
			const float Flees = PanicAt > Never ? FMath::Max(PanicAt - SneakAt + F.Late * 0.5f, Stops) : 1e9f;
			const FVector2D Stopped = From + FrontOf(F.Yaw) * (F.Speed * 100. * FMath::Clamp(T, 0.f, Stops));
			const FVector2D Way = Goal - Stopped;
			const float Runs = float(Way.Size()) / (F.Run * 100.f), Away = YawOf(Way);
			At = Stopped;
			if (T < Stops) { Clip = "Fir_Sneak"; Time = T + i * 0.23f; }
			else if (T < FMath::Min(Flees, Stops + 1.f)) { Clip = "Fir_Freeze"; Time = T - Stops; }
			else if (T < Flees) { Clip = "Fir_Frozen"; Time = T - Stops - 1.f; }
			else
			{
				const float P = T - Flees, R = P - 0.5f;
				if (R < 0.f) { Clip = "Fir_Panic"; Time = P; Yaw = F.Yaw + FMath::FindDeltaAngleDegrees(F.Yaw, Away) * Smooth((P * 30.f - 3.f) / 9.f); }
				else if (R < Runs) { Clip = "Fir_Run"; Time = R; Yaw = Away; At = Stopped + Way * (R / Runs); }
				else { Clip = R < Runs + 1.f ? "Fir_Plant" : "Fir_Peek"; Time = R < Runs + 1.f ? R - Runs : R - Runs - 1.f; Yaw = Away; At = Goal; }
			}
			const FVector Here(Feet[i].X, Feet[i].Y, Feet[i].Z + 300.);
			if (Passes(SneakAt, Stops)) Say("rubber_boing", Here, 0.6f, 1.2f + i * 0.08f);
			if (Passes(SneakAt, Flees)) Say("small_voice_hurt", Here, 1.f, i == 4 ? 1.25f : 0.8f + i * 0.06f);
			if (Passes(SneakAt, Flees + 0.5f + Runs)) Say("palm_leave", Here, 0.8f, 0.9f + i * 0.05f);
		}
		if (FVector2D(Feet[i].X, Feet[i].Y) != At) Feet[i] = FVector(At.X, At.Y, Ground(At));
		if (i == 0) First = Feet[i];
		Art.Put(F.Piece, FTransform(Turned(Yaw), Feet[i], FVector(F.Size * FirSize)), Clip, Time, &FirMemos[i]);
	}
	// Two steps in every round of the clip. Only the one in front can be heard.
	if (SneakAt <= Never || First.IsZero()) return;
	const float T = Clock - SneakAt, Stops = FreezeAt > Never ? FMath::Min(FreezeAt - SneakAt, LongestSneak) : LongestSneak;
	if (T < Stops && FMath::FloorToInt(T * 1.5f) != FMath::FloorToInt((Was - SneakAt) * 1.5f)) Say("tiny_step", First, 1.f, 0.7f);
}

// ---------------------------------------------------------------- the toll booth

void APipeDreamShows::ShowToll()
{
	const FVector Guard = ToGame(BoothX, BoothY, BoothZ), Paper = ToGame(PaperX, PaperY, PaperZ);
	const float Woke = WokeAt > Never ? Clock - WokeAt : -1.f;
	const bool bAwake = Woke >= 0.f && Woke < Art.Seconds("TollBooth", "Toll_Wake");
	Art.Put("TollBooth", FTransform(Turned(TollYaw), Guard), bAwake ? "Toll_Wake" : "Toll_Sleep", bAwake ? Woke : Loop, &BoothMemo);

	const float Torn = TornAt > Never ? Clock - TornAt : -1.f, Bursts = Art.Seconds("TollPaper", "Toll_Paper_Burst");
	// The road leans a little there. This turn goes the other way in Blender's file, and that axis keeps its direction here.
	const FTransform At(Turned(TollYaw) * FQuat(FVector::RightVector, FMath::DegreesToRadians(-PaperRoll)), Paper);
	Art.Put("TollPaper", At, Torn < 0.f ? "Toll_Paper" : Torn < Bursts ? "Toll_Paper_Burst" : "Toll_Paper_Torn", Torn < 0.f ? Loop : Torn < Bursts ? Torn : Torn - Bursts, &PaperMemo);

	const FVector Head = Guard + FVector(0, 0, 450);
	if (!bAwake && FMath::FloorToInt(Loop / 6.f) != FMath::FloorToInt(LoopWas / 6.f)) Say("guard_snore", Head, 0.7f);
	if (Passes(WokeAt, 0.f)) Say("bubble_pop", Head);
	if (Passes(WokeAt, 0.53f)) Say("boots_step", Head);
	if (Passes(WokeAt, 0.97f)) Say("lifeguard_whistle", Head);
	if (Passes(TornAt, 0.f)) Say("kraken_paper", Paper);
}
