// The animals of a map. What they do and why is in docs/animals.md, the models and their moves are in art/wildlife.
#include "Wildlife.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "Sea.h"
#include "TankHats.h"
#include "ViewCull.h"

namespace
{
	constexpr float Fps = 30.f;
	constexpr float LiftFrame = 8.f;    // of TakeOff: the feet leave the ground
	constexpr float TouchFrame = 17.f;  // of Land: the feet are back
	constexpr float SplashFrame = 27.f; // of Dive
	constexpr float DiveLength = 320.f; // cm from the first step of the dive to the splash
	constexpr float LandFrom = 260.f;   // cm from its place at which a bird puts its feet down
	constexpr float Ball = 95.f;        // cm from the middle of a tumbleweed to the ground
	constexpr float Deep = 45.f;        // cm of water a beaver wants to dive into
	constexpr float Dry = 5.f;
	constexpr int32 TriesPerFrame = 5;
	constexpr int32 TracesPerFrame = 20; // no new try after that many
	constexpr int32 Hopeless = 100;     // tries. After that there's probably no good place around here, so it goes on slowly
	constexpr int32 ShoreWays = 10;     // directions in which a beaver looks for the lake
	constexpr float LookEvery = 0.045f; // seconds. In between a tumbleweed rolls along the line between the two places it has looked at
}

AWildlife::EKind AWildlife::KindOf(FName Name) { return Name == "Vulture" ? EKind::Vulture : Name == "Heron" ? EKind::Heron : Name == "Beaver" ? EKind::Beaver : Name == "Tumbleweed" ? EKind::Tumbleweed : EKind::None; }

void UWildlifeStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	World.SpawnActor<AWildlife>();
}

AWildlife::AWildlife()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

AWildlife* AWildlife::Get(const UWorld* World)
{
	if (!World) return nullptr;
	static TWeakObjectPtr<AWildlife> Cached;
	if (AWildlife* W = Cached.Get(); W && W->GetWorld() == World) return W;
	if (TActorIterator<AWildlife> It(World); It) { Cached = *It; return *It; }
	return nullptr;
}

// ---------------------------------------------------------------- numbers and places

void AWildlife::ReadNumbers()
{
	Infos.Reset();
	TArray<FString> Lines;
	const FString File = FGameData::Folder() / TEXT("wildlife.csv");
	if (!FFileHelper::LoadFileToStringArray(Lines, *File) || Lines.Num() < 2) { UE_LOG(LogTemp, Warning, TEXT("Wildlife: could not read %s, so there are no animals"), *File); return; }
	TMap<FName, int32> Columns;
	TArray<FString> Head;
	Lines[0].ParseIntoArray(Head, TEXT(","), false);
	for (int32 i = 0; i < Head.Num(); ++i) Columns.Add(FName(*Head[i].TrimStartAndEnd()), i);
	for (int32 i = 1; i < Lines.Num(); ++i)
	{
		if (Lines[i].TrimStartAndEnd().IsEmpty()) continue;
		FDataRow R;
		R.Columns = &Columns;
		Lines[i].ParseIntoArray(R.Cells, TEXT(","), false);
		FWildInfo I;
		I.Name = R.Name("Name"); I.DisplayName = R.Text("DisplayName"); I.Map = R.Name("Map"); I.Count = R.Int("Count");
		I.Notice = R.Num("NoticeMetres") * 100.f; I.NoticeSeconds = R.Num("NoticeSeconds"); I.Flee = R.Num("FleeMetres") * 100.f; I.FleeSeconds = R.Num("FleeSeconds");
		I.CalmSeconds = R.Num("CalmSeconds"); I.Clear = R.Num("ClearMetres") * 100.f;
		I.Speed = R.Num("Speed") * 100.f; I.FastSpeed = R.Num("FastSpeed") * 100.f; I.Loop = FMath::Max(R.Num("LoopMetres") * 100.f, 10.f);
		I.HighLeast = R.Num("HeightLeast") * 100.f; I.HighMost = R.Num("HeightMost") * 100.f;
		I.AwayLeast = R.Num("AwaySecondsLeast"); I.AwayMost = R.Num("AwaySecondsMost"); I.RestLeast = R.Num("RestSecondsLeast"); I.RestMost = R.Num("RestSecondsMost");
		I.SizeLeast = R.Num("SizeLeast"); I.SizeMost = R.Num("SizeMost"); I.GopherShare = R.Num("GopherShare");
		I.LookAt = ToGame(R.Num("LookX"), R.Num("LookY"));
		I.Detail[0] = R.Num("DetailMetres1") * 100.f; I.Detail[1] = R.Num("DetailMetres2") * 100.f; I.Detail[2] = R.Num("DetailMetres3") * 100.f; I.Seen = R.Num("SeenMetres") * 100.f;
		Infos.Add(MoveTemp(I));
	}
}

void AWildlife::BeginPlay()
{
	Super::BeginPlay();
	Dice.Initialize(FMath::Rand());
	WindYaw = Dice.FRandRange(0.f, 360.f);
	Sea = ASea::Get(GetWorld());
	const ADriveMap* Here = nullptr;
	for (TActorIterator<ADriveMap> It(GetWorld()); It && !Here; ++It) Here = *It;
	// Races also have a drive map, but no defense roads or wildlife table.
	if (!Here || !FGameData::Get().Table("maps").Find(Here->MapName)) return;
	Map = Here->MapName;
	PlayMin = Here->PlayMin; PlayMax = Here->PlayMax;
	bArt = Art.Setup(this);
	if (!bArt) { UE_LOG(LogTemp, Warning, TEXT("Wildlife: no wildlife.json, so there are no animals. Tools/Import-Wildlife.ps1 makes it")); return; }
	Roads.Load(Map);
	for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
		for (const UInstancedStaticMeshComponent* C : All)
		{
			if (!C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("Reed"))) continue;
			for (int32 i = 0; i < C->GetInstanceCount(); ++i) { FTransform T; C->GetInstanceTransform(i, T, true); Reeds.Add(T.GetLocation()); }
		}
	}
	StartOver();
	TArray<FName> Names;
	for (const FWildInfo& I : Infos) if (I.Map == Map) { Names.Add(I.Name); if (I.GopherShare > 0.f) Names.Add("Gopher"); }
	Art.Need(Names);
	UE_LOG(LogTemp, Display, TEXT("Wildlife: %d models for %s, and %d reeds to hide in"), Names.Num(), *Map.ToString(), Reeds.Num());
}

void AWildlife::StartOver()
{
	Animals.Reset();
	ReadNumbers();
	Time = 0.f; // for a moment they may appear in plain sight again
	if (!Infos.IsValidIndex(ShowKind)) ShowKind = INDEX_NONE;
}

void AWildlife::KeepCount()
{
	for (int32 k = 0; k < Infos.Num(); ++k)
	{
		const FWildInfo& I = Infos[k];
		if (I.Map != Map || !Art.Has(I.Name)) continue;
		const int32 Want = FMath::Clamp(FMath::RoundToInt(I.Count * Many), 0, 200);
		int32 Have = 0;
		for (int32 i = Animals.Num() - 1; i >= 0; --i) if (Animals[i].Info == k && !Animals[i].bGuest && ++Have > Want) Animals.RemoveAtSwap(i);
		for (; Have < Want; ++Have)
		{
			FAnimal& A = Animals.AddDefaulted_GetRef();
			A.Info = k;
			A.Kind = KindOf(I.Name);
			A.Luck = Dice.FRand();
			A.Size = Dice.FRandRange(I.SizeLeast, I.SizeMost);
			A.NextFeel = Dice.FRand() * 0.35f;
		}
	}
}

bool AWildlife::Ground(double X, double Y, double FromZ, FHitResult& Hit) const
{
	++Traces;
	const FCollisionQueryParams Q(SCENE_QUERY_STAT(WildlifeGround), true);
	return GetWorld()->LineTraceSingleByObjectType(Hit, FVector(X, Y, FromZ), FVector(X, Y, FMath::Min(PlayMin.Z, FromZ) - 1000.), FCollisionObjectQueryParams(ECC_WorldStatic), Q);
}

double AWildlife::Floor(const FVector& At, double Else) const
{
	FHitResult Hit;
	return Ground(At.X, At.Y, At.Z + 250., Hit) ? Hit.ImpactPoint.Z : Else;
}

bool AWildlife::Wall(const FVector& From, const FVector& To, double* Away) const
{
	FHitResult Hit;
	++Traces;
	// The simple shapes, the same that stop the car. For ground and buildings those are the real ones, only plants are simpler.
	const FCollisionQueryParams Q(SCENE_QUERY_STAT(WildlifeWall), false);
	// A slope that something can still walk up isn't a wall.
	if (!GetWorld()->LineTraceSingleByObjectType(Hit, From, To, FCollisionObjectQueryParams(ECC_WorldStatic), Q) || Hit.ImpactNormal.Z >= 0.6) return false;
	if (Away) *Away = Hit.Distance;
	return true;
}

bool AWildlife::Seen(const FVector& At) const
{
	const FVector To = At - Eye;
	const double Far = To.Size();
	return Far < 11000. && (Far < 1500. || (To | Look) > Far * 0.25);
}

bool AWildlife::Free(const FVector& At) const
{
	if (At.X < PlayMin.X + 500. || At.Y < PlayMin.Y + 500. || At.X > PlayMax.X - 500. || At.Y > PlayMax.Y - 500.) return false;
	const FVector2f P((float)At.X, (float)At.Y);
	if (FVector2f::DistSquared(P, Roads.Tank) < FMath::Square(2400.f)) return false;
	for (const FTowerSite& S : Roads.Sites) if (FVector::DistSquared2D(S.Where, At) < FMath::Square(900.)) return false;
	for (const FRoad& R : Roads.Roads) for (int32 i = 0; i < R.Points.Num(); i += 4) if (FVector2f::DistSquared(R.Points[i], P) < FMath::Square(800.f)) return false;
	return true;
}

bool AWildlife::WaterThatWay(const FVector& At, int32 Way, FVector& Water) const
{
	FHitResult Hit;
	const double A = (Way + 0.5) * UE_DOUBLE_TWO_PI / ShoreWays;
	const FVector Along(FMath::Cos(A), FMath::Sin(A), 0.), Out = At + Along * 1100.;
	if (!Ground(Out.X, Out.Y, At.Z + 250., Hit) || Hit.ImpactPoint.Z > Level - Deep) return false;
	// It's down there. Now for the first spot that is deep enough, and a way that a beaver can run.
	double Z = At.Z;
	for (double D = 100.; D <= 1100.; D += 100.)
	{
		const FVector P = At + Along * D;
		if (!Ground(P.X, P.Y, Z + 250., Hit) || Hit.ImpactPoint.Z > Z + 80. || Hit.ImpactPoint.Z < Z - 160.) return false;
		Z = Hit.ImpactPoint.Z;
		if (Z > Level - Deep) continue;
		if (D < DiveLength) return false; // no room for a run-up
		Water = FVector(P.X, P.Y, Level);
		return !Wall(At + FVector(0, 0, 60), Water + FVector(0, 0, 60));
	}
	return false;
}

bool AWildlife::FindWater(const FVector& At, FVector& Water) const
{
	for (int32 k = 0; k < ShoreWays; ++k) if (WaterThatWay(At, k, Water)) return true;
	return false;
}

bool AWildlife::SearchShore(FAnimal& A, FVector& At, FVector& Water, bool& bWater)
{
	const int32 Way = A.ShoreWay;
	A.ShoreWay = Way + 1 < ShoreWays ? Way + 1 : INDEX_NONE;
	if (!WaterThatWay(A.Shore, Way, Water)) return false;
	A.ShoreWay = INDEX_NONE;
	// Since the first direction the car may have come closer, or the water.
	if (Way > 0 && !Suits(A, A.Shore)) return false;
	At = A.Shore;
	bWater = true;
	return true;
}

bool AWildlife::Suits(const FAnimal& A, const FVector& P) const
{
	const FWildInfo& I = Info(A);
	if (P.Z < Level + Dry || (A.Mood == EMood::Lost && Time >= 2.5f && Seen(P)) || Danger(P, I.Notice * 1.6f, I.NoticeSeconds)) return false;
	for (const FAnimal& O : Animals)
		if (&O != &A && O.Mood != EMood::Lost && (FVector::DistSquared(O.Mood == EMood::Rest || !O.bSpot ? O.Pos : O.Spot, P) < FMath::Square(500.))) return false;
	return true;
}

bool AWildlife::FindPlace(FAnimal& A, FVector& At, FVector& Water, bool& bWater)
{
	bWater = false;
	if (A.ShoreWay != INDEX_NONE) return SearchShore(A, At, Water, bWater);
	const FWildInfo& I = Info(A);
	const bool bFlying = A.Mood != EMood::Lost, bStart = Time < 2.5f;
	++A.Tries;
	const FVector Around = bFlying ? A.Middle : Eye;
	const double Least = bFlying ? 1500. : bStart ? 1800. : 3500., Most = bFlying ? 7000. : I.Seen * 0.8;
	const auto Fits = [&](const FVector& P) { const double D = FVector::DistSquared2D(P, Around); return D > FMath::Square(Least) && D < FMath::Square(Most); };
	FVector P;
	bool bFound = false;
	if (A.Kind == EKind::Heron && Reeds.Num() && A.Tries < 200)
	{
		// Right beside some reeds, or nobody would believe him.
		for (int32 k = 0; k < 24 && !bFound; ++k)
		{
			const FVector& R = Reeds[Dice.RandHelper(Reeds.Num())];
			if (!Fits(R)) continue;
			P = R + Dice.GetUnitVector().GetSafeNormal2D() * Dice.FRandRange(110.f, 190.f);
			bFound = true;
		}
		if (!bFound) return false;
	}
	else
	{
		// Spread evenly over the ring, not crowded in its middle.
		const double Turn = Dice.FRandRange(0.f, 2.f * PI), D = FMath::Sqrt(FMath::Lerp(FMath::Square(Least), FMath::Square(Most), (double)Dice.FRand()));
		P = Around + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.) * D;
	}
	if (!Free(P)) return false;
	FHitResult Hit;
	if (!Ground(P.X, P.Y, PlayMax.Z, Hit) || Hit.ImpactNormal.Z < 0.85) return false;
	P = Hit.ImpactPoint;
	if (!Suits(A, P)) return false;
	if (A.Kind == EKind::Vulture && A.Tries < 120)
	{
		// He wants to see the sea coming, so he sits on something high.
		int32 Lower = 0;
		for (int32 k = 0; k < 5; ++k)
		{
			FHitResult Side;
			const double Turn = k * UE_DOUBLE_TWO_PI / 5.;
			Lower += Ground(P.X + FMath::Cos(Turn) * 600., P.Y + FMath::Sin(Turn) * 600., PlayMax.Z, Side) && Side.ImpactPoint.Z < P.Z - 100.;
		}
		if (Lower < 3) return false;
	}
	if (A.Kind == EKind::Beaver && A.Tries < 400)
	{
		if (P.Z > Level + 400.) return false;
		// All around at once would be up to 130 traces, so the other directions have their turn in the next frames.
		A.Shore = P; A.ShoreWay = 0;
		return SearchShore(A, At, Water, bWater);
	}
	At = P;
	return true;
}

void AWildlife::Place(FAnimal& A, const FVector& At, bool bWater, const FVector& Water)
{
	const FWildInfo& I = Info(A);
	A.Pos = At;
	if (A.Kind == EKind::Tumbleweed) A.Pos.Z += Ball * A.Size;
	A.Vel = FVector::ZeroVector;
	A.Pitch = A.Bank = 0.f;
	A.Yaw = Dice.FRandRange(0.f, 360.f);
	// He looks over at the dam now and then, and in the clip that's about 40 degrees to his left.
	if (A.Kind == EKind::Beaver && !I.LookAt.IsZero()) A.Yaw = FMath::RadiansToDegrees(FMath::Atan2(I.LookAt.Y - (float)At.Y, I.LookAt.X - (float)At.X)) + 40.f;
	A.Spot = Water; A.bSpot = bWater;
	A.Level = Level;
	A.Tries = 0;
	A.ShoreWay = INDEX_NONE;
	A.NextLook = 0.f;
	A.Fade = 0.f;
	A.bScared = false;
	A.Pose = FWildPose();
	SetMood(A, EMood::Rest);
	A.Pose.Time = Dice.FRand() * 5.f; // not all in step
}

// ---------------------------------------------------------------- what they notice

bool AWildlife::Danger(const FVector& At, float Reach, float Seconds, FDanger* Out) const
{
	bool bAny = false;
	for (const FCar& C : Cars)
	{
		const FVector To = At - C.At;
		const double Far = FMath::Max(To.Size(), 1.), Nearing = FMath::Max((C.Vel | To) / Far, 0.);
		if (Far > (Reach + Nearing * Seconds) * Shy) continue;
		bAny = true;
		if (!Out) return true;
		const float Soon = (float)(FMath::Max(Far - 300., 0.) / FMath::Max(Nearing, 200.));
		if (Soon < Out->Soon) *Out = { C.At, C.Vel, Soon };
	}
	return bAny;
}

void AWildlife::Scare(const FVector& From, float Reach)
{
	for (FAnimal& A : Animals)
		if ((A.Mood == EMood::Rest || A.Mood == EMood::Hide) && FVector::DistSquared(A.Pos, From) < FMath::Square(Reach * Shy)) { A.bScared = true; A.Fright = From; }
}

int32 AWildlife::CountAll(int32 Kind) const { int32 N = 0; for (const FAnimal& A : Animals) N += A.Info == Kind && A.Mood != EMood::Lost; return N; }
int32 AWildlife::CountResting() const { int32 N = 0; for (const FAnimal& A : Animals) N += A.Mood == EMood::Rest; return N; }

// ---------------------------------------------------------------- what they do

void AWildlife::SetMood(FAnimal& A, EMood Mood)
{
	const FWildInfo& I = Info(A);
	A.Mood = Mood;
	A.Clock = 0.f;
	A.Rate = 1.f;
	switch (Mood)
	{
	case EMood::Rest:
		A.Wait = Dice.FRandRange(I.RestLeast, I.RestMost);
		A.Vel = FVector::ZeroVector;
		A.bDash = false;
		A.Pose.Play(A.Kind == EKind::Vulture ? "SitIdle" : A.Kind == EKind::Heron ? "StandIdle" : A.Kind == EKind::Beaver ? "GnawIdle" : "Rest", 0.35f);
		break;
	case EMood::Notice: A.Calm = 0.f; A.Pose.Play(A.Kind == EKind::Vulture ? "MaskOn" : A.Kind == EKind::Heron ? "Startle" : A.Kind == EKind::Beaver ? "Slap" : "Peek"); break;
	case EMood::Hide: A.Calm = 0.f; A.Pose.Play("ReedIdle"); break;
	case EMood::TakeOff:
		A.bSpot = false; A.Tries = 0;
		A.Pose.Play("TakeOff");
		break;
	case EMood::Fly:
		A.Wait = Dice.FRandRange(I.AwayLeast, I.AwayMost);
		A.Pose.Play("Fly", 0.2f);
		break;
	case EMood::Approach: break;
	case EMood::Land: A.From = A.Pos; A.Pose.Play("Land", 0.15f); break;
	case EMood::Run: A.Pose.Play("RunLoop", 5.f / Fps); break;
	case EMood::Dive: A.From = A.Pos; A.bSplashed = false; A.Pose.Play("Dive"); break;
	case EMood::Swim: A.Wait = Dice.FRandRange(I.AwayLeast, I.AwayMost); A.Pose.Play("Swim"); break;
	case EMood::Roll:
		A.Wait = Dice.FRandRange(I.AwayLeast, I.AwayMost);
		A.Pose.Play(A.bDash ? "DashLoop" : "RollLoop", 0.15f);
		break;
	case EMood::Bump: A.Pose.Play("Bump", 0.05f); break;
	default: break;
	}
}

void AWildlife::StepAside(FAnimal& A, float Dt)
{
	const float Clear = Info(A).Clear;
	for (const FCar& C : Cars)
	{
		const FVector D = A.Pos - C.At;
		if (D.SizeSquared2D() > FMath::Square(Clear) || FMath::Abs(D.Z) > 300.) continue;
		// To the side of a moving car, straight away from a standing one.
		const FVector Along = C.Vel.GetSafeNormal2D();
		FVector Way = D.GetSafeNormal2D();
		if (C.Vel.Size2D() > 200.) { const FVector Side(-Along.Y, Along.X, 0.); Way = (D | Side) < 0. ? -Side : Side; }
		if (Way.IsNearlyZero()) Way = FVector::ForwardVector;
		A.Pos += Way * FMath::Min(Clear - D.Size2D() + 10., FMath::Max(1500., C.Vel.Size2D() * 0.8) * Dt);
		if (A.Mood != EMood::Swim && A.Mood != EMood::Dive && A.Mood != EMood::TakeOff) A.Pos.Z = Floor(A.Pos, A.Pos.Z);
	}
}

void AWildlife::Rest(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	const bool bBall = A.Kind == EKind::Tumbleweed, bAlive = !bBall || HasGopher(A);
	const bool bBird = A.Kind == EKind::Vulture || A.Kind == EKind::Heron;
	FDanger D;
	const bool bCar = bAlive && Danger(A.Pos, I.Notice, I.NoticeSeconds, &D);
	const bool bClose = bAlive && Danger(A.Pos, I.Flee, I.FleeSeconds);

	if (A.Mood == EMood::Rest)
	{
		// The lake can come back while they stand in it.
		if (A.Pos.Z < Level - 40. && !bBall)
		{
			A.Fright = A.Pos + FMath::VRand() * 100.;
			if (bBird) SetMood(A, EMood::TakeOff);
			else { A.Pos.Z = Level; A.Vel = FRotator(0, A.Yaw, 0).Vector() * 120.; SetMood(A, EMood::Swim); }
			return;
		}
		// And when it leaves, the beavers move down after it.
		if (A.Kind == EKind::Beaver && FMath::Abs(Level - A.Level) > 100. && !Seen(A.Pos)) { SetMood(A, EMood::Lost); return; }
		if (bAlive && (bCar || A.bScared))
		{
			if (bCar) A.Fright = D.At;
			A.bScared = false;
			SetMood(A, EMood::Notice);
		}
		else if (A.Clock > A.Wait && A.Kind != EKind::Beaver)
		{
			// Time for a change of scene, without any car.
			A.Fright = A.Pos - FRotator(0, A.Yaw, 0).Vector() * 300.;
			SetMood(A, bBall ? EMood::Roll : EMood::Notice);
			if (bBird) A.Calm = -1.f;
		}
		return;
	}

	// ---- Noticed something, or pretends to be a reed
	if (bCar) A.Fright = D.At;
	if (A.Mood == EMood::Notice)
	{
		const FName Clip = A.Pose.Clip;
		const float Left = Art.Seconds(I.Name, Clip) - A.Pose.Time;
		// Quicker when the car is quicker, so the whole joke fits in before it arrives.
		A.Rate = bCar ? FMath::Clamp((Left + 0.6f) / FMath::Max(D.Soon, 0.1f), 1.f, 2.5f) : FMath::FInterpTo(A.Rate, 1.f, Dt, 3.f);
		const bool bWander = A.Calm < 0.f;
		if (Left > 0.f && !(bClose && A.Kind != EKind::Heron)) return;
		if (A.Kind == EKind::Vulture) SetMood(A, EMood::TakeOff);
		else if (A.Kind == EKind::Heron) { SetMood(A, EMood::Hide); if (bWander) A.Calm = -1.f; }
		else if (A.Kind == EKind::Beaver) SetMood(A, EMood::Run);
		else { A.bDash = true; A.Vel = FVector::ZeroVector; SetMood(A, EMood::Roll); }
		return;
	}
	// Only the heron hides. He holds out until the car is really close, and forgets about it when it stays away.
	if (bClose || (A.Calm < 0.f && A.Clock > 1.5f)) { A.Calm = 0.f; SetMood(A, EMood::TakeOff); return; }
	if (A.Calm < 0.f) return;
	A.Calm = bCar || A.bScared ? 0.f : A.Calm + Dt;
	A.bScared = false;
	if (A.Calm > I.CalmSeconds) SetMood(A, EMood::Rest);
}

void AWildlife::Steer(FAnimal& A, const FVector& Want, float Speed, float Agile, float Dt)
{
	// The way the seagulls fly
	A.Vel += ((Want - A.Pos).GetSafeNormal() * Speed - A.Vel) * (1.f - FMath::Exp(-Agile * Dt));
	A.Pos += A.Vel * Dt;
	const FRotator Way = A.Vel.Rotation();
	const float Turn = FMath::FindDeltaAngleDegrees(A.Yaw, (float)Way.Yaw) / FMath::Max(Dt, 0.001f);
	A.Yaw = (float)Way.Yaw;
	A.Bank = FMath::FInterpTo(A.Bank, FMath::Clamp(Turn * 0.7f, -38.f, 38.f), Dt, 3.f);
	A.Pitch = FMath::FInterpTo(A.Pitch, FMath::Clamp((float)Way.Pitch, -20.f, 25.f), Dt, 4.f);
}

void AWildlife::Soar(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	// What is below, a little ahead. A few times a second is plenty.
	A.NextFeel -= Dt;
	if (A.NextFeel <= 0.f && A.Mood != EMood::Land)
	{
		A.NextFeel = 0.15f;
		FHitResult Hit;
		const FVector Ahead = A.Pos + A.Vel * 0.5;
		if (Ground(Ahead.X, Ahead.Y, A.Pos.Z + 1200., Hit)) A.Floor = (float)FMath::Max(Hit.ImpactPoint.Z, Level);
	}

	switch (A.Mood)
	{
	case EMood::TakeOff:
	{
		FDanger D;
		A.Rate = Danger(A.Pos, I.Notice, I.NoticeSeconds, &D) ? FMath::Clamp(1.4f / FMath::Max(D.Soon, 0.1f), 1.f, 1.8f) : 1.f;
		const float All = Art.Seconds(I.Name, "TakeOff");
		const float Up = FMath::Clamp((A.Pose.Time * Fps - LiftFrame) / FMath::Max(All * Fps - LiftFrame, 1.f), 0.f, 1.f);
		const FVector Away = (A.Pos - A.Fright).GetSafeNormal2D();
		const FVector Way = Away.IsNearlyZero() ? FRotator(0, A.Yaw, 0).Vector() : Away;
		A.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(A.Yaw, (float)Way.Rotation().Yaw), -420.f * Dt, 420.f * Dt);
		A.Vel = (FRotator(0, A.Yaw, 0).Vector() * 480.f * Up + FVector(0, 0, 400.f * Up)) * A.Rate;
		A.Pos += A.Vel * Dt;
		StepAside(A, Dt);
		if (A.Pose.Time < All) break;
		A.Ring = Dice.FRandRange(1300.f, 2400.f);
		A.High = Dice.FRandRange(I.HighLeast, I.HighMost);
		A.Turn = Dice.FRand() < 0.5f ? -1.f : 1.f;
		A.Middle = A.Pos + Way * A.Ring;
		A.Angle = FMath::Atan2((float)-Way.Y, (float)-Way.X);
		SetMood(A, EMood::Fly);
		break;
	}
	case EMood::Fly:
	{
		A.Angle += A.Turn * I.Speed / A.Ring * Dt;
		const float Lead = A.Angle + A.Turn * 0.35f;
		const FVector Want(A.Middle.X + FMath::Cos(Lead) * A.Ring, A.Middle.Y + FMath::Sin(Lead) * A.Ring, A.Floor + A.High + 150.f * FMath::Sin(float(FMath::Fmod(Time * 0.4, UE_DOUBLE_TWO_PI)) + A.Luck * 20.f));
		Steer(A, Want, I.Speed, 1.2f, Dt);
		// Over a cliff that comes too soon for a gentle climb
		A.Pos.Z += FMath::Clamp((A.Floor + 250. - A.Pos.Z) * 4., 0., 1500.) * Dt;
		// Big slow beats on the way up, and then mostly the wind does the work.
		const bool bBeats = Want.Z - A.Pos.Z > 250. || FMath::Sin(float(FMath::Fmod(Time * 0.5, UE_DOUBLE_TWO_PI)) + A.Luck * 40.f) > 0.8f;
		if (A.Pose.Time > 0.9f) A.Pose.Play(bBeats ? "Fly" : "FlyGlide", 0.3f);
		if (A.Clock < A.Wait || !A.bSpot) break;
		if (Danger(A.Spot, I.Notice * 1.6f, I.NoticeSeconds)) { A.bSpot = false; A.Wait = A.Clock + 3.f; break; }
		SetMood(A, EMood::Approach);
		break;
	}
	case EMood::Approach:
	{
		const FVector To = A.Spot - A.Pos;
		const double Far = To.Size();
		Steer(A, A.Spot + FVector(0, 0, FMath::Clamp(To.Size2D() * 0.3 - 40., 0., 1200.)), FMath::Clamp((float)Far * 0.9f, 440.f, I.Speed), Far < 1200. ? 3.5f : 1.5f, Dt);
		A.Pos.Z += FMath::Clamp(((Far > 1000. ? A.Floor + 150. : FMath::Min(A.Floor + 90., A.Spot.Z + 400.)) - A.Pos.Z) * 4., 0., 1500.) * Dt;
		if (A.Pose.Time > 0.9f) A.Pose.Play(Far < 900. ? "Fly" : "FlyGlide", 0.3f);
		if (Danger(A.Spot, I.Notice, I.NoticeSeconds) || A.Clock > 25.f || A.Spot.Z < Level) { A.bSpot = false; A.Tries = 0; SetMood(A, EMood::Fly); A.Wait = 5.f; }
		else if (Far < LandFrom) SetMood(A, EMood::Land);
		break;
	}
	default: // Land
	{
		const double T = FMath::Clamp(A.Pose.Time * Fps / TouchFrame, 0.f, 1.f);
		A.Pos = FMath::Lerp(A.From, A.Spot, T * (1.3 - 0.3 * T));
		A.Bank = FMath::FInterpTo(A.Bank, 0.f, Dt, 8.f);
		A.Pitch = FMath::FInterpTo(A.Pitch, 0.f, Dt, 8.f);
		if (T < 1.) break;
		if (Danger(A.Pos, I.Flee, I.FleeSeconds, nullptr)) { A.Fright = A.Pos - FRotator(0, A.Yaw, 0).Vector() * 200.; SetMood(A, EMood::TakeOff); break; }
		if (A.Pose.Time >= Art.Seconds(I.Name, "Land")) { A.Level = Level; A.bSpot = false; SetMood(A, EMood::Rest); }
		break;
	}
	}
}

void AWildlife::RunOff(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	const bool bCar = Danger(A.Pos, I.Notice, I.NoticeSeconds);
	const bool bLake = A.bSpot && FMath::Abs(A.Level - Level) < 50.;
	const FVector Goal = bLake ? A.Spot - A.Pos : A.Pos - A.Fright;
	FVector Way = Goal.GetSafeNormal2D();
	if (Way.IsNearlyZero()) Way = FRotator(0, A.Yaw, 0).Vector();
	// No lake left: away from the car. Without a wall or a cliff in the way.
	if (!bLake) Way = Way.RotateAngleAxis(A.Turn, FVector::UpVector);
	const FVector Ahead = A.Pos + Way * 160.;
	if (!bLake && (FMath::Abs(Floor(Ahead, A.Pos.Z - 1000.) - A.Pos.Z) > 140. || !Free(Ahead) || Wall(A.Pos + FVector(0, 0, 60), Ahead + FVector(0, 0, 60)))) A.Turn += (A.Luck < 0.5f ? -300.f : 300.f) * Dt;
	else A.Pos += Way * I.Speed * Dt;
	A.Pos.Z = FMath::FInterpTo(A.Pos.Z, Floor(A.Pos, A.Pos.Z), Dt, 18.f);
	A.Vel = Way * I.Speed;
	A.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(A.Yaw, (float)Way.Rotation().Yaw), -600.f * Dt, 600.f * Dt);
	// One round of the clip is 1.1 m, so his feet keep up however fast he is.
	A.Rate = I.Speed / (I.Loop * A.Size) * Art.Seconds(I.Name, "RunLoop");
	StepAside(A, Dt);
	if (bLake) { if (Goal.Size2D() < DiveLength || A.Clock > 8.f) SetMood(A, EMood::Dive); }
	else if (A.Clock > 4.f && !bCar) { A.bSpot = false; A.Turn = 1.f; A.Level = Level; SetMood(A, EMood::Rest); }
}

void AWildlife::Bathe(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	if (A.Mood == EMood::Dive)
	{
		const float At = A.Pose.Time * Fps;
		const FVector Way = (A.Spot - A.From).GetSafeNormal2D();
		A.Vel = Way * (At < SplashFrame ? FVector::Dist2D(A.Spot, A.From) / (SplashFrame / Fps) : 200.);
		A.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(A.Yaw, (float)Way.Rotation().Yaw), -600.f * Dt, 600.f * Dt);
		A.Pos += A.Vel * Dt;
		// On the ground for two steps, then down to the water. The leap itself is in the clip.
		A.Pos.Z = At < 12.f ? FMath::Max(Floor(A.Pos, A.From.Z), Level) : FMath::Lerp(A.Pos.Z, Level, FMath::SmoothStep(12., (double)SplashFrame, (double)At));
		if (At >= SplashFrame && !A.bSplashed)
		{
			A.bSplashed = true;
			A.Pos.Z = Level;
			if (Sea) Sea->Splash(A.Pos, A.Vel * 0.4, 0.9f, 18);
		}
		if (A.Pose.Time >= Art.Seconds(I.Name, "Dive")) SetMood(A, EMood::Swim);
		return;
	}
	// ---- Off with the log as a kickboard, away from the shore
	A.NextFeel -= Dt;
	if (A.NextFeel <= 0.f)
	{
		A.NextFeel = 0.3f;
		const FVector Way = FRotator(0, A.Yaw, 0).Vector();
		FHitResult Hit;
		const bool bShallow = Ground(A.Pos.X + Way.X * 250., A.Pos.Y + Way.Y * 250., Level + 400., Hit) && Hit.ImpactPoint.Z > Level - Deep;
		A.Turn = bShallow ? (A.Luck < 0.5f ? -70.f : 70.f) : 8.f * FMath::Sin(float(FMath::Fmod(Time * 0.3, UE_DOUBLE_TWO_PI)) + A.Luck * 9.f);
		// The lake has gone from under him.
		if (Ground(A.Pos.X, A.Pos.Y, Level + 400., Hit) && Hit.ImpactPoint.Z > Level - 15.) { A.Pos.Z = Hit.ImpactPoint.Z; A.bSpot = false; A.Level = Level; A.Turn = 1.f; SetMood(A, EMood::Rest); return; }
	}
	A.Yaw += A.Turn * Dt;
	A.Vel = FRotator(0, A.Yaw, 0).Vector() * I.FastSpeed;
	A.Pos += A.Vel * Dt;
	A.Pos.Z = FMath::FInterpTo(A.Pos.Z, Level + 4. * FMath::Sin(float(FMath::Fmod(Time * 1.6, UE_DOUBLE_TWO_PI)) + A.Luck * 9.f), Dt, 6.f);
	StepAside(A, Dt);
	if (Sea) Sea->Disturb(A.Pos, A.Vel, 60.f, 0.6f, Dt * 60.f);
	if (A.Clock > A.Wait && (!Seen(A.Pos) || A.Clock > A.Wait + 60.f)) SetMood(A, EMood::Lost);
}

void AWildlife::Tumble(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	const float Radius = Ball * A.Size;
	A.NextBump -= Dt;

	// ---- The car hit it. That's fun for everybody: it flies off with whoever is inside.
	for (const FCar& C : Cars)
	{
		const FVector D = A.Pos - C.At;
		if (A.NextBump > 0.f || D.SizeSquared() > FMath::Square(I.Clear)) continue;
		FVector Way = D.GetSafeNormal2D() + C.Vel.GetSafeNormal2D();
		Way = Way.IsNearlyZero() ? FRotator(0, A.Yaw, 0).Vector() : Way.GetSafeNormal2D();
		A.Vel = Way * FMath::Max(C.Vel.Size2D() * 1.25, 500.) + FVector(0, 0, FMath::Clamp(C.Vel.Size2D() * 0.25, 150., 600.));
		A.Yaw = (float)Way.Rotation().Yaw;
		A.NextBump = 0.6f;
		A.bDash = false;
		SetMood(A, EMood::Bump);
		++FTankHats::Bumped; // for the cowboy hat
		break;
	}
	if (A.Mood == EMood::Rest || A.Mood == EMood::Notice) return;

	FDanger D;
	const bool bCar = HasGopher(A) && Danger(A.Pos, I.Notice, I.NoticeSeconds, &D);
	const double Now = A.Vel.Size2D();
	if (A.Mood == EMood::Roll)
	{
		if (bCar) { A.Fright = D.At; A.Calm = 0.f; if (!A.bDash) { A.bDash = true; A.Pose.Play("DashLoop", 0.1f); } }
		else if (A.bDash && (A.Calm += Dt) > I.CalmSeconds) { A.bDash = false; A.Pose.Play("RollLoop", 0.2f); }
		// The wind does the steering, or the gopher.
		const FVector Breeze = FRotator(0, WindYaw + 50.f * FMath::Sin(float(FMath::Fmod(Time * 0.13, UE_DOUBLE_TWO_PI)) + A.Luck * 30.f), 0).Vector();
		FVector Way = A.bDash ? (A.Pos - A.Fright).GetSafeNormal2D() : Breeze;
		if (A.bDash && bCar && D.Vel.Size2D() > 300.)
		{
			// Never straight ahead of the car, where it would catch up.
			const FVector Along = D.Vel.GetSafeNormal2D(), Side(-Along.Y, Along.X, 0.);
			Way = (Way + Side * ((A.Pos - D.At | Side) < 0. ? -1.5 : 1.5)).GetSafeNormal2D();
		}
		const bool bSlows = !A.bDash && A.Clock > A.Wait;
		const FVector Want = Way * (A.bDash ? I.FastSpeed : bSlows ? 0.f : I.Speed * Wind);
		const float Z = (float)A.Vel.Z;
		A.Vel = FMath::VInterpTo(FVector(A.Vel.X, A.Vel.Y, 0.), Want, Dt, A.bDash ? 3.f : 0.9f);
		A.Vel.Z = Z;
		if (bSlows && Now < 40.) { A.Vel = FVector::ZeroVector; SetMood(A, EMood::Rest); return; }
	}
	else // Bump
	{
		const float Slower = FMath::Exp(-0.5f * Dt);
		A.Vel.X *= Slower; A.Vel.Y *= Slower;
		if (A.Pose.Time >= Art.Seconds(I.Name, "Bump")) SetMood(A, EMood::Roll);
	}

	// ---- Along the ground, over bumps, and never through a wall
	const FVector Way = A.Vel.GetSafeNormal2D();
	// Looks as far ahead as it gets until the next look, and again right away when it turns or gets faster.
	A.NextLook -= Dt;
	if (A.NextLook <= 0.f || A.Gone > A.Reach || (Way | A.LookWay) < 0.98 || Now > A.LookSpeed * 1.2f + 50.f)
	{
		A.NextLook = LookEvery; A.LookWay = Way; A.LookSpeed = (float)Now; A.Gone = 0.;
		A.Reach = Radius + Now * (Dt + LookEvery);
		const FVector Far = A.Pos + Way * A.Reach;
		A.Under = Floor(A.Pos, A.Pos.Z - Radius);
		A.InFront = Floor(Far, A.Under);
		if (Now <= 1. || !Wall(A.Pos, Far, &A.WallAt)) A.WallAt = UE_BIG_NUMBER;
	}
	const double Step = Radius + Now * Dt;
	const FVector Ahead = A.Pos + Way * Step;
	const auto Height = [&A](double Along) { return FMath::Lerp(A.Under, A.InFront, FMath::Clamp(Along / A.Reach, 0., 1.)); };
	const double Below = Height(A.Gone) + Radius, Front = Height(A.Gone + Step) + Radius;
	const bool bWall = Front > A.Pos.Z + 110. || A.Gone + Step >= A.WallAt;
	const bool bEdge = Ahead.X < PlayMin.X + 300. || Ahead.Y < PlayMin.Y + 300. || Ahead.X > PlayMax.X - 300. || Ahead.Y > PlayMax.Y - 300. || Front - Radius < Level;
	if (bWall || bEdge)
	{
		// Bounces off, and the wind turns with it, so it doesn't come straight back.
		const float Turn = A.Luck < 0.5f ? 130.f : -130.f;
		A.Vel = FVector(-A.Vel.X, -A.Vel.Y, 0.).RotateAngleAxis(A.Luck * 60.f - 30.f, FVector::UpVector) * 0.6 + FVector(0, 0, 120.);
		A.Fright = Ahead;
		if (bEdge && !A.bDash) WindYaw += Turn * Dt * 4.f;
	}
	else { A.Pos += FVector(A.Vel.X, A.Vel.Y, 0.) * Dt; A.Gone += Now * Dt; }
	A.Vel.Z -= 980. * Dt;
	A.Pos.Z += A.Vel.Z * Dt;
	if (A.Pos.Z <= Below) { A.Pos.Z = FMath::FInterpTo(A.Pos.Z, Below, Dt, 25.f); A.Vel.Z = A.Vel.Z < -250. ? A.Vel.Z * -0.45 : FMath::Max(A.Vel.Z, 0.); }
	if (Now > 60.) A.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(A.Yaw, (float)A.Vel.Rotation().Yaw), -400.f * Dt, 400.f * Dt);
	// One turn of the ball is one round of the clip, so it never slides.
	if (A.Mood == EMood::Roll) A.Rate = (float)Now / (I.Loop * A.Size) * Art.Seconds(I.Name, A.Pose.Clip);
}

void AWildlife::Think(FAnimal& A, float Dt)
{
	const FWildInfo& I = Info(A);
	A.Clock += Dt;
	A.Fade = FMath::Min(A.Fade + Dt * 3.f, 1.f);
	// Far behind the car: gone, and soon somewhere closer.
	if (FVector::DistSquared(A.Pos, Eye) > FMath::Square(I.Seen * 1.1)) { SetMood(A, EMood::Lost); return; }

	// Surfers who come close count too. A few looks a second are enough, and not everybody in the same frame.
	if (bFearSurfers && (A.Mood == EMood::Rest || A.Mood == EMood::Hide) && Round.IsValid() && Round->Crowd() && (A.Kind != EKind::Tumbleweed || HasGopher(A)))
	{
		A.NextFeel -= Dt;
		if (A.NextFeel <= 0.f)
		{
			A.NextFeel = 0.35f;
			Round->Crowd()->Near(FVector2f((float)A.Pos.X, (float)A.Pos.Y), I.Flee * Shy, [&A](FSurfer& S) { A.bScared = true; A.Fright = S.Pos; });
		}
	}

	switch (A.Mood)
	{
	case EMood::Rest: case EMood::Notice: case EMood::Hide:
		Rest(A, Dt);
		if (A.Kind == EKind::Tumbleweed) Tumble(A, Dt);
		else if (A.Mood == EMood::Rest || A.Mood == EMood::Notice || A.Mood == EMood::Hide) StepAside(A, Dt);
		break;
	case EMood::TakeOff: case EMood::Fly: case EMood::Approach: case EMood::Land: Soar(A, Dt); break;
	case EMood::Run: RunOff(A, Dt); break;
	case EMood::Dive: case EMood::Swim: Bathe(A, Dt); break;
	case EMood::Roll: case EMood::Bump: Tumble(A, Dt); break;
	default: break;
	}
	A.Pose.Advance(Dt, A.Rate);
}

void AWildlife::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AWildlife_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Nature);
	Super::Tick(Dt);
	if (FSpeedLab::bNoAnimals || !bArt || ARoundGame::bFreezeVisuals || FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(this, 0); PlayerPawn && TickPrereqPawn.Get() != PlayerPawn)
	{
		AddTickPrerequisiteActor(PlayerPawn);
		TickPrereqPawn = PlayerPawn;
	}
	Dt = FMath::Min(Dt, 0.05f);
	Time += double(Dt);
	WindYaw = FMath::Fmod(WindYaw + 1.5f * Dt, 360.f);
	Level = ADriveMap::WaterAt(GetWorld());
	if (FViewCull::bCutSafe)
	{
		const FViewCull& LiveView = FViewCull::Current(GetWorld());
		if (LiveView.bHasCamera) { Eye = LiveView.Eye; Look = LiveView.Forward; }
	}
	else if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0)) { Eye = Cam->GetCameraLocation(); Look = Cam->GetCameraRotation().Vector(); }
	Cars.Reset();
	if (FViewCull::bWorldFast)
	{
		if (Time >= PawnRefreshAt)
		{
			PawnRefreshAt = Time + 0.5f;
			CachedPawns.Reset();
			for (TActorIterator<APawn> It(GetWorld()); It; ++It) CachedPawns.Add(*It);
		}
		for (const TWeakObjectPtr<APawn>& PawnPtr : CachedPawns)
			if (const APawn* PawnRef = PawnPtr.Get()) Cars.Add({ PawnRef->GetActorLocation(), PawnRef->GetVelocity() });
	}
	else
	{
		for (TActorIterator<APawn> It(GetWorld()); It; ++It) Cars.Add({ It->GetActorLocation(), It->GetVelocity() });
	}
	if (!Round.IsValid() && Time > NextRound)
	{
		NextRound = Time + 1.f;
		for (TActorIterator<ARoundGame> It(GetWorld()); It; ++It) Round = *It;
	}

	if (bOn)
	{
		KeepCount();
		// ---- New places, a few tries a frame, so a level never stops for them
		Traces = 0;
		int32 k = 0;
		bool bSlow = false;
		for (int32 Tries = 0; k < Animals.Num() && Tries < TriesPerFrame && Traces < TracesPerFrame; ++k)
		{
			FAnimal& A = Animals[++Next % Animals.Num()];
			const bool bFlying = A.Mood == EMood::Fly && !A.bSpot;
			if (A.Mood != EMood::Lost && !bFlying) continue;
			if (A.bGuest && !bFlying) continue;
			// Only one a frame of those that hardly find anything.
			if (A.Tries > Hopeless && A.ShoreWay == INDEX_NONE) { if (bSlow) continue; bSlow = true; }
			++Tries;
			FVector At, Water = FVector::ZeroVector;
			bool bWater = false;
			if (!FindPlace(A, At, Water, bWater)) continue;
			if (bFlying) { A.Spot = At; A.bSpot = true; A.Tries = 0; }
			else Place(A, At, bWater, Water);
		}
		if (k == Animals.Num()) ++Next; // or the same one would always be first
		const bool bPhoneOff = FPhoneUnseen::OffscreenSkip() && FViewCull::bNatureCull;
		const FViewCull* OffView = bPhoneOff ? &FViewCull::Current(GetWorld()) : nullptr;
		if (OffView && !OffView->bValid) OffView = nullptr;
		for (FAnimal& A : Animals)
		{
			if (A.Mood == EMood::Lost) continue;
			if (OffView && (A.Mood == EMood::Rest || A.Mood == EMood::Hide) && !OffView->InViewOrShadow(A.Pos, 280.f * A.Size, 280.f * A.Size))
			{
				bool bCarClose = false;
				for (const FCar& CarRef : Cars) if (FVector::DistSquared2D(A.Pos, CarRef.At) < FMath::Square(3500.0)) { bCarClose = true; break; }
				if (!bCarClose) continue;
			}
			Think(A, Dt);
		}
		Animals.RemoveAllSwap([](const FAnimal& A) { return A.bGuest && A.Mood == EMood::Lost; });
	}
	Draw(Dt);
}

// ---------------------------------------------------------------- showing them

void AWildlife::DrawOne(const FWildInfo& I, bool bGopher, const FTransform& At, FWildPose& Pose, float Fade)
{
	const double Far = FVector::Dist(Eye, At.GetLocation()) / FMath::Max(Sharp, 0.05f);
	const int32 L = Far < I.Detail[0] ? 0 : Far < I.Detail[1] ? 1 : Far < I.Detail[2] ? 2 : 3;
	Art.Put(I.Name, At, L, Pose, Fade);
	if (bGopher) Art.Put("Gopher", At, L, Pose, Fade);
	Art.Remember(I.Name, At, Pose);
}

void AWildlife::Draw(float Dt)
{
	Art.Begin();
	const FViewCull& View = FViewCull::Current(GetWorld());
	if (bOn)
		for (FAnimal& A : Animals)
		{
			if (A.Mood == EMood::Lost) continue;
			if (FViewCull::bNatureCull && !View.InViewOrShadow(A.Pos, 220.f * A.Size, 220.f * A.Size)) continue;
			const FTransform At(FQuat(FRotator(A.Pitch, A.Yaw, A.Bank)) * FPropArt::Facing(0.f), A.Pos, FVector(A.Size));
			// Comes and goes at the edge of what can be seen
			const float Edge = (float)FMath::Clamp((Info(A).Seen * 1.1 - FVector::Dist(Eye, A.Pos)) / 1500., 0., 1.);
			DrawOne(Info(A), HasGopher(A), At, A.Pose, FMath::Min(A.Fade, Edge));
		}
	if (Infos.IsValidIndex(ShowKind))
	{
		const FWildInfo& I = Infos[ShowKind];
		const TArray<FName> Moves = Art.Clips(I.Name);
		const APawn* Car = UGameplayStatics::GetPlayerPawn(this, 0);
		if (Moves.Num() && Car)
		{
			// Stands still until the car has left it behind.
			if (ShowAt.IsZero() || FVector::DistSquared2D(ShowAt, Car->GetActorLocation()) > FMath::Square(2500.))
			{
				ShowAt = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * 900.;
				ShowAt.Z = Floor(ShowAt, ShowAt.Z);
				ShowPose = FWildPose();
			}
			const FName Move = Moves[ShowMove % Moves.Num()];
			ShowPose.Play(Move, 0.f);
			ShowPose.Advance(Dt, 1.f);
			// Those that end hold still for a moment, so the last pose can be seen.
			if (!Art.Loops(I.Name, Move) && ShowPose.Time > Art.Seconds(I.Name, Move) + 0.8f) ShowPose.Time = 0.f;
			const bool bBall = I.GopherShare > 0.f;
			const FVector Up(0, 0, bBall ? Ball : Move == "Fly" || Move == "FlyGlide" ? 130.f : 0.f);
			DrawOne(I, bBall, FTransform(FPropArt::Facing((float)(Eye - ShowAt).Rotation().Yaw), ShowAt + Up), ShowPose, 1.f);
		}
	}
	Art.End();
}

// ---------------------------------------------------------------- for the F1 menu

bool AWildlife::Bring(int32 Kind)
{
	const APawn* Car = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!bArt || !bOn || !Car || !Infos.IsValidIndex(Kind) || !Art.Has(Infos[Kind].Name)) return false;
	const FWildInfo& I = Infos[Kind];
	const FVector Ahead = Car->GetActorForwardVector().GetSafeNormal2D();
	FVector At = Car->GetActorLocation() + Ahead * 1500.;
	At.Z = Floor(At, At.Z);
	FAnimal& A = Animals.AddDefaulted_GetRef();
	A.Info = Kind;
	A.Kind = KindOf(I.Name);
	A.Luck = 0.f; // always with a gopher
	A.Size = Dice.FRandRange(I.SizeLeast, I.SizeMost);
	A.bGuest = true;
	FVector Water = FVector::ZeroVector;
	const bool bWater = A.Kind == EKind::Beaver && FindWater(At, Water);
	Place(A, At, bWater, Water);
	A.Yaw = (float)(-Ahead).Rotation().Yaw;
	return true;
}

void AWildlife::Show(int32 Kind, int32 Move)
{
	if (Kind != ShowKind) ShowAt = FVector::ZeroVector;
	ShowKind = Infos.IsValidIndex(Kind) && Art.Has(Infos[Kind].Name) ? Kind : INDEX_NONE;
	ShowMove = FMath::Max(Move, 0);
	ShowPose = FWildPose();
}

FString AWildlife::Showing() const
{
	if (!Infos.IsValidIndex(ShowKind)) return TEXT("nobody");
	const TArray<FName> Moves = Art.Clips(Infos[ShowKind].Name);
	return Moves.Num() ? Moves[ShowMove % Moves.Num()].ToString() : FString(TEXT("nothing"));
}
