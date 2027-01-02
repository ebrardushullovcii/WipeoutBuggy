// Water that rises and falls during a round. The guide is docs/moving-water.md.
#include "MovingWater.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "OnePaint.h"
#include "PhoneCpu.h"
#include "PhoneRealCpu.h"
#include "PhonePace.h"
#include "ViewCull.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Birds.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameData.h"
#include "InstancePool.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Misc/FileHelper.h"
#include "RaceTrack.h"
#include "RoundGame.h"
#include "Sea.h"
#include "Serialization/Csv/CsvParser.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace
{
	/** A place is dry when it lies this far above the water, in cm. */
	constexpr float Spare = 30.f;
	/** How far down the hole goes, in metres: below the floor of the Plughole, which hides the bottom. */
	constexpr float HoleDeep = 14.f;
	constexpr float Nowhere = -1e9f;

	struct FFloatKind { FName Map; FString Mesh; float Draft = 0.f, Bob = 0.f; };
	struct FWaterPlan { TArray<FWaterRise> Rises; TArray<FFloatKind> Floats; };

	/** Calls Do for every line of a table. Do gets a function that reads a cell by the name of its column. */
	void Read(const TCHAR* Name, TFunctionRef<void(TFunctionRef<FString(const TCHAR*)>)> Do)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / Name + TEXT(".csv")))) { UE_LOG(LogTemp, Error, TEXT("Water: %s.csv is missing"), Name); return; }
		const FCsvParser Csv(MoveTemp(Text));
		const FCsvParser::FRows& Rows = Csv.GetRows();
		for (int32 i = 1; i < Rows.Num(); ++i)
		{
			if (Rows[i].Num() < 2) continue;
			Do([&](const TCHAR* Column)
			{
				const int32 C = Rows[0].IndexOfByPredicate([Column](const TCHAR* Head) { return FCString::Stricmp(Head, Column) == 0; });
				return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]).TrimStartAndEnd() : FString();
			});
		}
	}

	FWaterPlan& Plan()
	{
		static FWaterPlan P;
		static bool bRead = false;
		if (bRead) return P;
		bRead = true;
		const auto Num = [](const FString& S) { return FCString::Atof(*S); };
		Read(TEXT("map_events"), [&](TFunctionRef<FString(const TCHAR*)> C)
		{
			// Whatever else happens on a map is in the same table. AMapTricks reads that.
			if (const FString Kind = C(TEXT("Kind")); !Kind.IsEmpty() && Kind != TEXT("Water")) return;
			FWaterRise& R = P.Rises.AddDefaulted_GetRef();
			R.Name = FName(*C(TEXT("Name"))); R.Map = FName(*C(TEXT("Map"))); R.Wave = FCString::Atoi(*C(TEXT("Wave")));
			R.High = Num(C(TEXT("WaterM"))); R.Low = Num(C(TEXT("LowM")));
			R.RiseStart = Num(C(TEXT("RiseStart"))); R.RiseSeconds = Num(C(TEXT("RiseSeconds"))); R.Ready = Num(C(TEXT("Ready")));
			R.FallStart = Num(C(TEXT("FallStart"))); R.FallSeconds = Num(C(TEXT("FallSeconds"))); R.EndlessEvery = FCString::Atoi(*C(TEXT("EndlessEvery")));
			R.RiseSound = FName(*C(TEXT("RiseSound"))); R.RiseSoundAt = Num(C(TEXT("RiseSoundAt")));
			R.FallSound = FName(*C(TEXT("FallSound"))); R.FallSoundAt = Num(C(TEXT("FallSoundAt")));
		});
		Read(TEXT("floating_things"), [&](TFunctionRef<FString(const TCHAR*)> C)
		{
			FFloatKind& F = P.Floats.AddDefaulted_GetRef();
			F.Map = FName(*C(TEXT("Map"))); F.Mesh = C(TEXT("Mesh")); F.Draft = Num(C(TEXT("DraftM"))); F.Bob = Num(C(TEXT("BobCm")));
		});
		return P;
	}

	UMaterialInstanceDynamic* Surface(const UWorld* World)
	{
		const ASea* Sea = ASea::Get(World);
		return Sea && Sea->Sheet ? Cast<UMaterialInstanceDynamic>(Sea->Sheet->GetMaterial(0)) : nullptr;
	}
}

FWaterRise* AMovingWater::RiseOf(FName Name) { return Plan().Rises.FindByPredicate([Name](const FWaterRise& R) { return R.Map == Name; }); }
bool AMovingWater::Floats(const FString& Mesh) { return Plan().Floats.ContainsByPredicate([&Mesh](const FFloatKind& F) { return Mesh.StartsWith(F.Mesh); }); }

// ---------------------------------------------------------------- the start of a level

void UWaterStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	const ADriveMap* Map = nullptr;
	if (TActorIterator<ADriveMap> It(&World); It) { Map = *It; }
	if (!Map) return;
	World.SpawnActor<AMovingWater>();
	const FWaterRise* Rise = AMovingWater::RiseOf(ADriveMap::NameOf(&World));
	if (!Rise || ASea::Get(&World)) return;
	// A race level doesn't say which map it is, so it counts as the coast. Whether it has a sea is "sea" in Game/Tools/races/<Name>.json, and then the import has put it there.
	if (TActorIterator<ARaceTrack> Race(&World); Race) return;
	// The desert has no sea of its own. It gets one that waits below the river bed, and it feels for the ground when it begins to play, right after this.
	UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Water/Sea.Sea")).TryLoad());
	if (!Mesh) UE_LOG(LogTemp, Warning, TEXT("Water: /Game/Art/Water/Sea is missing, so nobody will see the flood"));
	const FTransform At(FVector(0, 0, Rise->Low * 100.f));
	ASea* Sea = World.SpawnActorDeferred<ASea>(ASea::StaticClass(), At);
	if (!Sea) return;
	if (Mesh) Sea->Sheet->SetStaticMesh(Mesh);
	Sea->bFlood = true;
	const FVector More(9000, 9000, 0);
	Sea->AreaMin = Map->PlayMin - More;
	Sea->AreaMax = Map->PlayMax + More;
	UGameplayStatics::FinishSpawningActor(Sea, At);
}

AMovingWater::AMovingWater()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true; // for the hole. The water itself waits for the round's clock
	PrimaryActorTick.TickGroup = TG_PostPhysics; // before the sea, which moves after the camera
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

namespace MovingWaterLookup
{
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<AMovingWater> CachedActor;
	static bool bHasCached = false;
}

AMovingWater* AMovingWater::Get(const UWorld* World)
{
	if (!World) return nullptr;
	if (FViewCull::bWorldFast && MovingWaterLookup::bHasCached && MovingWaterLookup::CachedWorld.Get() == World)
	{
		return MovingWaterLookup::CachedActor.Get();
	}
	AMovingWater* Found = nullptr;
	if (TActorIterator<AMovingWater> It(World); It) Found = *It;
	MovingWaterLookup::CachedWorld = World;
	MovingWaterLookup::CachedActor = Found;
	MovingWaterLookup::bHasCached = true;
	return Found;
}

void AMovingWater::BeginPlay()
{
	Super::BeginPlay();
	MovingWaterLookup::CachedWorld = GetWorld();
	MovingWaterLookup::CachedActor = this;
	MovingWaterLookup::bHasCached = true;
	DryZ = SwimZ = GooseZ = Nowhere;
	if (TActorIterator<ADriveMap> It(GetWorld()); It) { Map = *It; }
	Sea = ASea::Get(GetWorld());
	Look = Cast<UMaterialParameterCollection>(FSoftObjectPath(TEXT("/Game/Art/Materials/MPC_Water.MPC_Water")).TryLoad());
	if (!Map) return;
	Usual = Map->WaterLevel;
	Resets = Map->Recovery;
	Rise = RiseOf(ADriveMap::NameOf(GetWorld()));
	if (!Rise) return;
	Water.Rest(Rise->Low);
	FindFloaters();
}

void AMovingWater::EndPlay(const EEndPlayReason::Type Reason)
{
	DryZ = SwimZ = GooseZ = Nowhere;
	if (MovingWaterLookup::CachedActor.Get() == this) { MovingWaterLookup::CachedActor.Reset(); MovingWaterLookup::bHasCached = false; }
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------- every frame

int32 AMovingWater::NextWave() const { return Round->GetPhase() == ERoundPhase::Ready ? Round->Wave() + 1 : Round->Wave(); }

/** Whether the water should be up, by the wave that is on or comes next. */
void AMovingWater::Decide()
{
	const double Now = Round->Crowd()->Clock();
	if (Serial != Round->Serial)
	{
		Serial = Round->Serial; SeenWave = -1;
		bTestRise = bHand = bWants = false;
		Water.Rest(Rise->Low);
	}
	// After the last wave or a lost round it stays as it is. There is nobody left to wait for it.
	if (Round->IsOver()) return;
	const int32 N = NextWave();
	const bool bWant = Wish.bOn && Rise->IsUp(N, Round->WaveCount(), Round->IsEndless());
	// Whoever tried it from the F1 menu keeps it until the next wave.
	if (N == SeenWave && bWant == bWants) return;
	SeenWave = N; bWants = bWant;
	if (bWant == Water.bUp) return;
	if (bWant) bTestRise = false;
	Water.Turn(bWant, Now);
	// The gulls see it coming.
	if (bWant) for (TActorIterator<ABirds> It(GetWorld()); It; ++It) It->Scare(FVector::ZeroVector, 1e7f);
}

/** Whoever starts the wave early gets it, but nobody comes ashore while the water still climbs. */
void AMovingWater::HoldSurfers()
{
	if (!Water.bUp || Water.Seconds >= Rise->Ready || Round->GetPhase() != ERoundPhase::Fighting) return;
	const double Until = Round->Crowd()->Clock() + (Rise->Ready - Water.Seconds) / FMath::Max(Wish.Speed, .05f);
	for (FSurfer& S : Round->Crowd()->Surfers)
	{
		if (S.bDead || S.Along >= 14.f) continue;
		S.StopUntil = FMath::Max(S.StopUntil, Until);
		S.StopClip = ESurferClip::Idle;
	}
}

void AMovingWater::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AMovingWater_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Water);
	Super::Tick(Dt);
	if (FSpeedLab::bNoWater || !Map) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (!Round) if (TActorIterator<ARoundGame> It(GetWorld()); It) { Round = *It; AddTickPrerequisiteActor(Round); }

	if (Rise)
	{
		const bool bRound = Round && Round->Crowd();
		if (bRound) Decide();
		if (bHand)
		{
			if (!GetWorld()->IsPaused()) Water.Level = FMath::FInterpConstantTo(Water.Level, Hand, Dt, 3.f);
		}
		else if (bRound)
		{
			Water.Move(*Rise, Round->Crowd()->Clock(), Wish.Speed);
			const FName Sound = Water.bUp ? Rise->RiseSound : Rise->FallSound;
			if (!Sound.IsNone() && Water.Passes(Water.bUp ? Rise->RiseSoundAt : Rise->FallSoundAt)) Round->Noise2D(Sound);
			HoldSurfers();
		}
		// At its lowest it is the map's own water again. In the desert that means none.
		const bool bLow = !Water.bUp && Water.Level <= Rise->Low + .005f;
		const float Z = bLow ? Usual : Water.Level * 100.f;
		Map->WaterLevel = Z;
		if (Sea) Sea->SetLevel(Z);
		MoveFloaters();
	}
	Publish();

	if (bTryHole) if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
		Hole(GetWorld(), Cam->GetCameraLocation() + Cam->GetCameraRotation().Vector().GetSafeNormal2D() * 5000.f);
	// Nobody asked for the hole any more.
	if (bHole && GFrameCounter > HoleSeen + 2)
	{
		bHole = false;
		if (UMaterialInstanceDynamic* M = Surface(GetWorld())) M->SetVectorParameterValue("Hole", FLinearColor(0, 0, 0, 0));
	}
}

/** Tells everybody else what the water means for them. */
void AMovingWater::Publish()
{
	const float Z = Map->WaterLevel;
	const bool bHigh = Rise && (Water.bUp || Water.Level > Rise->Low + .005f);
	// On its way up, a place that will drown is no safe place any more.
	const float Goal = bHigh && !bHand && Water.bUp ? FMath::Max(Z, Rise->High * 100.f) : bHigh && bHand ? FMath::Max(Z, Hand * 100.f) : Z;
	DryZ = bHigh ? Goal + Spare : Z - 10.f;
	SwimZ = bHigh ? Z - Wish.Wade * 100.f : Nowhere;
	GooseZ = bHigh ? Z - 35.f : Nowhere;

	if (Rise && (bHigh != bWasHigh || FMath::Abs(Goal - DryFor) >= 25.f))
	{
		bWasHigh = bHigh;
		DryFor = Goal;
		Map->Recovery = bHigh ? Resets.FilterByPredicate([Least = DryZ](const FTransform& T) { return T.GetLocation().Z >= Least; }) : Resets;
		if (Map->Recovery.IsEmpty()) Map->Recovery = Resets;
	}
	if (Look && Z != SeenLevel) { SeenLevel = Z; UKismetMaterialLibrary::SetScalarParameterValue(this, Look, "SeaLevel", Z); }
}

void AMovingWater::ApplyRestored(ARoundGame& InRound)
{
	Round = &InRound;
	Serial = InRound.Serial;
	SeenWave = NextWave();
	bTestRise = bHand = false;
	bWants = Rise && Wish.bOn && Rise->IsUp(SeenWave, InRound.WaveCount(), InRound.IsEndless());
	if (Rise && Map)
	{
		const bool bLow = !Water.bUp && Water.Level <= Rise->Low + .005f;
		const float Z = bLow ? Usual : Water.Level * 100.f;
		Map->WaterLevel = Z;
		if (Sea) Sea->SetLevel(Z);
		MoveFloaters();
		Publish();
	}
}

void AMovingWater::Hole(const UWorld* World, const FVector& At, float Metres)
{
	AMovingWater* Me = Get(World);
	UMaterialInstanceDynamic* M = Surface(World);
	if (!Me || !M) return;
	Me->bHole = true;
	Me->HoleSeen = GFrameCounter;
	M->SetVectorParameterValue("Hole", FLinearColor(At.X * .01f, At.Y * .01f, Metres > 0.f ? Metres : Wish.HoleSize, HoleDeep));
}

// ---------------------------------------------------------------- ships, boats and buckets

void AMovingWater::FindFloaters()
{
	const FName Name = ADriveMap::NameOf(GetWorld());
	int32 Pieces = 0;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UStaticMeshComponent*> All(*It);
		for (UStaticMeshComponent* C : All)
		{
			if (!C->GetStaticMesh()) continue;
			const FString Mesh = C->GetStaticMesh()->GetName();
			const FFloatKind* Kind = Plan().Floats.FindByPredicate([&](const FFloatKind& F) { return F.Map == Name && Mesh.StartsWith(F.Mesh); });
			if (!Kind) continue;
			// Moving floaters must not stay in an HISM (moving instances would rebuild the HISM cluster tree).
			if (UHierarchicalInstancedStaticMeshComponent* Hism = Cast<UHierarchicalInstancedStaticMeshComponent>(C))
			{
				if (AActor* OwnerActor = Hism->GetOwner(); OwnerActor && Hism->GetStaticMesh())
				{
					UInstancedStaticMeshComponent* Plain = NewObject<UInstancedStaticMeshComponent>(OwnerActor, UInstancedStaticMeshComponent::StaticClass(), MakeUniqueObjectName(OwnerActor, UInstancedStaticMeshComponent::StaticClass(), Hism->GetStaticMesh()->GetFName()));
					Plain->ShadowCacheInvalidationBehavior = Hism->ShadowCacheInvalidationBehavior;
					Plain->SetWorldPositionOffsetDisableDistance(Hism->WorldPositionOffsetDisableDistance);
					const bool bMoveNow = FPhoneRealCpu::ChaosFloaters() && Hism->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
					Plain->SetMobility(bMoveNow ? EComponentMobility::Movable : static_cast<EComponentMobility::Type>(Hism->Mobility));
					Plain->SetStaticMesh(Hism->GetStaticMesh());
					for (int32 m = 0; m < Hism->OverrideMaterials.Num(); ++m) if (Hism->OverrideMaterials[m]) Plain->SetMaterial(m, Hism->OverrideMaterials[m]);
					Plain->BodyInstance.CopyBodyInstancePropertiesFrom(&Hism->BodyInstance);
					Plain->SetCollisionObjectType(Hism->GetCollisionObjectType());
					for (int32 ch = 0; ch < 8; ++ch) Plain->SetCollisionResponseToChannel(ECollisionChannel(ch), Hism->GetCollisionResponseToChannel(ECollisionChannel(ch)));
					Plain->SetCollisionEnabled(Hism->GetCollisionEnabled());
					if (Hism->GetCollisionEnabled() == ECollisionEnabled::NoCollision) Plain->bDisableCollision = true;
					Plain->SetCanEverAffectNavigation(false);
					Plain->SetGenerateOverlapEvents(false);
					Plain->SetCastShadow(Hism->CastShadow);
					Plain->bReceivesDecals = Hism->bReceivesDecals;
					Plain->bAffectDynamicIndirectLighting = Hism->bAffectDynamicIndirectLighting;
					Plain->bAffectDistanceFieldLighting = Hism->bAffectDistanceFieldLighting;
					Plain->SetCullDistances(Hism->InstanceStartCullDistance, Hism->InstanceEndCullDistance);
					Plain->SetVisibleFlag(Hism->GetVisibleFlag());
					Plain->ComponentTags = Hism->ComponentTags;
					if (USceneComponent* ParentComp = Hism->GetAttachParent()) Plain->SetupAttachment(ParentComp);
					Plain->SetRelativeTransform(Hism->GetRelativeTransform());
					TArray<FTransform> Copies;
					Copies.SetNum(Hism->GetInstanceCount());
					for (int32 i = 0; i < Copies.Num(); ++i) Hism->GetInstanceTransform(i, Copies[i], false);
					if (AArtInstances* Art = Cast<AArtInstances>(OwnerActor)) Art->Swapped(Hism, Plain);
					FOnePaint::Swapped(Hism, Plain);
					Hism->DestroyComponent();
					OwnerActor->AddInstanceComponent(Plain);
					Plain->AddInstances(Copies, false, false);
					Plain->RegisterComponent();
					C = Plain;
				}
			}
			C->SetGenerateOverlapEvents(false);
			C->SetCanEverAffectNavigation(false);
			if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C); Many && Many->GetCollisionEnabled() == ECollisionEnabled::NoCollision)
				Many->bDisableCollision = true;
			if ((!FPhoneCpu::Physics() || (FPhoneRealCpu::ChaosFloaters() && C->GetCollisionEnabled() != ECollisionEnabled::NoCollision)) && C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
			FFloater F;
			F.Mesh = C; F.Draft = Kind->Draft * 100.f; F.Bob = Kind->Bob;
			F.SavedCol = C->GetCollisionEnabled();
			F.MinZ = BIG_NUMBER;
			if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C)) for (int32 i = 0; i < Many->GetInstanceCount(); ++i) { FTransform T; Many->GetInstanceTransform(i, T, true); F.MinZ = FMath::Min(F.MinZ, float(T.GetLocation().Z)); F.Rest.Add(T); }
			else { const FTransform T = C->GetComponentTransform(); F.MinZ = float(T.GetLocation().Z); F.Rest.Add(T); }
			Pieces += F.Rest.Num();
			Floaters.Add(MoveTemp(F));
		}
	}
	UE_LOG(LogTemp, Display, TEXT("Water: %d things float here, with %d different meshes"), Pieces, Floaters.Num());
}

void AMovingWater::MoveFloaters()
{
	const float Z = Map->WaterLevel, Time = GetWorld()->GetTimeSeconds();
	const bool bHigh = Wish.bFloat && (Water.bUp || Water.Level > Rise->Low + .005f);
	if (GetWorld()->IsPaused()) return;
	const bool bPhone = FPhoneCpu::Physics();
	const FViewCull* View = bPhone ? &FViewCull::Current(GetWorld()) : nullptr;
	const APawn* Car = bPhone ? UGameplayStatics::GetPlayerPawn(GetWorld(), 0) : nullptr;
	const FVector CarAt = Car ? Car->GetActorLocation() : FVector::ZeroVector;
	for (int32 Fi = 0; Fi < Floaters.Num(); ++Fi)
	{
		FFloater& F = Floaters[Fi];
		UStaticMeshComponent* C = F.Mesh.Get();
		// Back where they came from, once, and then they cost nothing.
		if (!C || (!bHigh && !F.bMoved)) continue;
		if (bPhone)
		{
			if (bHigh && Z <= F.MinZ + F.Draft && !F.bMoved) continue;
			if (!bHigh)
			{
				if (F.bPhoneColOff)
				{
					if (FPhoneRealCpu::ChaosFloaters() && C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
					F.bPhoneColOff = false;
					C->SetCollisionEnabled(F.SavedCol);
				}
			}
			else
			{
				const FBoxSphereBounds& B = C->Bounds;
				bool bNearCar = false;
				if (Car)
				{
					if (FPhoneRealCpu::ChaosFloaters() && F.Rest.Num() > 1)
					{
						// ISM floaters span the whole coastline, so Bounds.SphereRadius covers the entire map.
						// Check per-instance distance instead so distant boats/buckets actually stay collision-free.
						const double NearSq = FMath::Square(F.bPhoneColOff ? 2400.0 : 3000.0);
						for (const FTransform& RestTf : F.Rest)
						{
							if (FVector::DistSquared(CarAt, RestTf.GetLocation()) < NearSq) { bNearCar = true; break; }
						}
					}
					else
					{
						const double Pad = FPhoneRealCpu::ChaosFloaters() ? (F.bPhoneColOff ? 2200.0 : 2800.0) : (F.bPhoneColOff ? 3500.0 : 4200.0);
						bNearCar = FVector::DistSquared(CarAt, B.Origin) < FMath::Square(B.SphereRadius + Pad);
					}
				}
				if (!bNearCar && F.SavedCol != ECollisionEnabled::NoCollision && !F.bPhoneColOff)
				{
					// Leave Static Bucket 0 before toggling collision so Chaos never rebuilds the static AABB tree.
					if (FPhoneRealCpu::ChaosFloaters() && C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
					F.bPhoneColOff = true;
					C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				}
				else if (bNearCar && F.bPhoneColOff)
				{
					if (FPhoneRealCpu::ChaosFloaters() && C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
					F.bPhoneColOff = false;
					C->SetCollisionEnabled(F.SavedCol);
				}
				// Pause bobbing for off-screen floaters away from the car, and step visible ones at 20 Hz.
				if (F.bPhoneColOff && F.bMoved)
				{
					if (View && View->bValid && !View->InFrustum(B.Origin, float(B.SphereRadius + 200.0))) continue;
					if (((GFrameCounter + uint64(Fi)) % 3) != 0) continue;
				}
			}
		}
		else if (F.bPhoneColOff)
		{
			F.bPhoneColOff = false;
			C->SetCollisionEnabled(F.SavedCol);
		}
		if (C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
		F.bMoved = bHigh;
		FloaterScratch = F.Rest;
		TArray<FTransform>& Now = FloaterScratch;
		if (bHigh) for (int32 i = 0; i < Now.Num(); ++i)
		{
			FVector At = Now[i].GetLocation();
			const float Up = FMath::Max(Z - (At.Z + F.Draft), 0.f);
			// The deeper the water below them, the more they rock.
			const float Rock = FMath::Clamp(Up / 60.f, 0.f, 1.f), Turn = Time * 1.1f + At.X * .0013f + At.Y * .0021f;
			At.Z += Up + Rock * F.Bob * FMath::Sin(Turn);
			Now[i].SetLocation(At);
			Now[i].SetRotation(FRotator(Rock * 1.6f * FMath::Sin(Turn * .83f), 0, Rock * 2.2f * FMath::Cos(Turn * .71f)).Quaternion() * Now[i].GetRotation());
		}
		if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C)) Many->BatchUpdateInstancesTransforms(0, Now, true, FInstancePool::bRebuild, !bPhone || !F.bPhoneColOff);
		else C->SetWorldTransform(Now[0], false, nullptr, (!bPhone || !F.bPhoneColOff) ? ETeleportType::TeleportPhysics : ETeleportType::None);
	}
}

// ---------------------------------------------------------------- the F1 menu

void AMovingWater::Try(bool bNowUp)
{
	if (!Rise || !Round || !Round->Crowd()) return;
	bHand = false;
	if (bNowUp) bTestRise = true;
	Water.Turn(bNowUp, Round->Crowd()->Clock());
}

void AMovingWater::LetGo()
{
	if (!bHand) return;
	bHand = false;
	if (Round && Round->Crowd()) Water.Turn(bWants, Round->Crowd()->Clock());
}

FString AMovingWater::Where() const
{
	if (!Map) return TEXT("-");
	if (!Rise) return Map->WaterLevel <= -5000.f ? FString(TEXT("Dry")) : FString::Printf(TEXT("%.1f m"), Map->WaterLevel * .01f);
	const TCHAR* Does = bHand ? TEXT("by hand") : Water.IsMoving(*Rise) ? Water.bUp ? TEXT("rises") : TEXT("falls") : Water.bUp ? TEXT("high") : TEXT("as usual");
	return Map->WaterLevel <= -5000.f ? FString::Printf(TEXT("Dry, %s"), Does) : FString::Printf(TEXT("%.1f m, %s"), Map->WaterLevel * .01f, Does);
}

static FTunePageMaker Page(TEXT("Moving water"), 37, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Here = [Me] { return AMovingWater::Get(Me->World()); };
	const auto Do = [Me, Here](TFunction<void(AMovingWater&)> What) { return [Me, Here, What] { AMovingWater* W = Here(); if (W && W->HasRise()) What(*W); else Me->Say(TEXT("The dam has its own page: Dam finale")); }; };
	P.Action(TEXT("Right now"), [] {}, [Here] { const AMovingWater* W = Here(); return W ? W->Where() : FString(TEXT("-")); });
	P.Action(TEXT("Storm tide or flood now"), Do([](AMovingWater& W) { W.Try(true); }));
	P.Action(TEXT("Let it fall now"), Do([](AMovingWater& W) { W.Try(false); }));
	// These two start fresh every time, or a game could open under water.
	P.Number(TEXT("Height of the water by hand"), TEXT("m"), NAME_None, .25, -7, 8, 2, [Here] { const AMovingWater* W = Here(); return W ? (double)W->Wanted() : 0.; }, [Here](double V) { if (AMovingWater* W = Here()) if (W->HasRise()) W->SetHand(V); }).Live();
	P.Action(TEXT("Let the round decide again"), Do([](AMovingWater& W) { W.LetGo(); }), [Here] { const AMovingWater* W = Here(); return FString(W && W->IsByHand() ? TEXT("It stays where you put it") : TEXT("The round decides")); });
	// ---- how it was made
	P.Switch(TEXT("The water rises in its wave"), "WaterRises", [] { return AMovingWater::Wish.bOn; }, [](bool b) { AMovingWater::Wish.bOn = b; }).Starts(1).EveryCar();
	for (const TPair<const TCHAR*, FName>& M : { TPair<const TCHAR*, FName>(TEXT("Storm tide on the coast"), FName("Coast")), TPair<const TCHAR*, FName>(TEXT("Flood in Redwater"), FName("Redwater")) })
		if (const FWaterRise* R = AMovingWater::RiseOf(M.Value))
			P.Number(M.Key, TEXT("m"), FName(*(TEXT("WaterHigh") + M.Value.ToString())), .1, 0, 8, 1, [R] { return (double)R->High; }, [Map = M.Value](double V) { if (FWaterRise* To = AMovingWater::RiseOf(Map)) To->High = V; }).Starts(R->High).EveryCar();
	P.Number(TEXT("How fast it rises and falls"), TEXT("x"), "WaterSpeed", .1, .2, 5, 1, [] { return AMovingWater::Wish.Speed; }, [](double V) { AMovingWater::Wish.Speed = V; }).Starts(1).EveryCar();
	P.Number(TEXT("Surfers swim from this depth on"), TEXT("m"), "WaterWade", .1, 0, 3, 1, [] { return AMovingWater::Wish.Wade; }, [](double V) { AMovingWater::Wish.Wade = V; }).Starts(.9).EveryCar();
	P.Number(TEXT("Soft foam at the edge of Redwater's flood"), TEXT("x"), "FloodFoam", .1, 0, 3, 1, [] { return ASea::Softness; }, [Me](double V) { ASea::Softness = V; if (ASea* Sea = ASea::Get(Me->World())) Sea->Refresh(); }).Starts(1).EveryCar();
	P.Switch(TEXT("Ships, boats and buckets float"), "WaterFloats", [] { return AMovingWater::Wish.bFloat; }, [](bool b) { AMovingWater::Wish.bFloat = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("A hole in the water ahead of you"), NAME_None, [Here] { const AMovingWater* W = Here(); return W && W->bTryHole; }, [Here](bool b) { if (AMovingWater* W = Here()) W->bTryHole = b; });
	P.Number(TEXT("Size of that hole and the Plughole's"), TEXT("m"), "WaterHole", 1, 5, 60, 0, [] { return AMovingWater::Wish.HoleSize; }, [](double V) { AMovingWater::Wish.HoleSize = V; }).Starts(21).EveryCar();
}, [](UWorld* W) { return AMovingWater::Get(W) != nullptr; });
