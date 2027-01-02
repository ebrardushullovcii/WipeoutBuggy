// The lake that falls, the wave that grows, and the king's last wave. The endings are in FinaleEnd.cpp.
#include "DamFinale.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "FrameCost.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FinaleScreen.h"
#include "FxField.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Sea.h"
#include "SoundBoard.h"
#include "TankActor.h"
#include "TunePanel.h"
#include "ViewCull.h"
#include "WaterSkin.h"
#include "Widgets/SWeakWidget.h"

namespace
{
	const FName KingName("SurferKing");
	const TCHAR* FarWaves[5] = { TEXT("far_wave_1_loop"), TEXT("far_wave_2_loop"), TEXT("far_wave_3_loop"), TEXT("far_wave_4_loop"), TEXT("far_wave_5_loop") };
	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	constexpr float Empty = -50.f;
}

void UFinaleStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	bool bMap = false;
	if (TActorIterator<ADriveMap> It(&World); It) { bMap = true; }
	if (!bMap) return;
	World.SpawnActor<AWaterSkin>();
	if (ADriveMap::NameOf(&World) != "Dam") return;
	// The sea feels for its floor when it begins to play, and that comes after this.
	if (ASea* Sea = ASea::Get(&World)) Sea->Deepest = 3000.f;
	World.SpawnActor<ADamFinale>();
}

ADamFinale::ADamFinale()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
	Wave = CreateDefaultSubobject<UStaticMeshComponent>("Wave");
	Wave->SetupAttachment(RootComponent);
	Wave->SetMobility(EComponentMobility::Movable);
	Wave->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Wave->SetGenerateOverlapEvents(false);
	Wave->SetCanEverAffectNavigation(false);
	Wave->SetCastShadow(false);
	Seat = CreateDefaultSubobject<USceneComponent>("Seat");
	Seat->SetupAttachment(RootComponent);
	Seat->SetMobility(EComponentMobility::Movable);
}

namespace DamFinaleLookup
{
	static TWeakObjectPtr<const UWorld> CachedWorld;
	static TWeakObjectPtr<ADamFinale> CachedActor;
	static bool bHasCached = false;
}

ADamFinale* ADamFinale::Get(const UWorld* World)
{
	if (!World) return nullptr;
	if (FViewCull::bWorldFast && DamFinaleLookup::bHasCached && DamFinaleLookup::CachedWorld.Get() == World)
	{
		return DamFinaleLookup::CachedActor.Get();
	}
	ADamFinale* Found = nullptr;
	if (TActorIterator<ADamFinale> It(World); It) Found = *It;
	DamFinaleLookup::CachedWorld = World;
	DamFinaleLookup::CachedActor = Found;
	DamFinaleLookup::bHasCached = true;
	return Found;
}

void ADamFinale::BeginPlay()
{
	Super::BeginPlay();
	DamFinaleLookup::CachedWorld = GetWorld();
	DamFinaleLookup::CachedActor = this;
	DamFinaleLookup::bHasCached = true;
	FFinalePlan::Get().Load();
	if (TActorIterator<ADriveMap> It(GetWorld()); It) { Map = *It; }
	Sea = ASea::Get(GetWorld());
	Skin = AWaterSkin::Get(GetWorld());
	if (Map) { Dry = Map->Recovery; FullDepth = Map->MaxWaterDepth; Lake = Map->WaterLevel * .01f; }
	// Without a round nobody moves the lake, and the places on its floor are under water from the start.
	if (Map) KeepDry(Lake);
	Art.Setup(this, TEXT("finale.json"));
	MakeWave();
	FindDuck();
}

void ADamFinale::EndPlay(const EEndPlayReason::Type Reason)
{
	Speed(1.f);
	ForgetShot();
	if (UGameViewportClient* V = GetWorld() ? GetWorld()->GetGameViewport() : nullptr) if (Holder) V->RemoveViewportWidgetContent(Holder.ToSharedRef());
	Holder.Reset(); Screen.Reset();
	FloodZ = -1e9;
	USoundBoard::Hush = 1.f; USoundBoard::bBossEarly = USoundBoard::bOwnEnd = false; USoundBoard::Extra.Reset();
	bKingShown = false;
	if (DamFinaleLookup::CachedActor.Get() == this) { DamFinaleLookup::CachedActor.Reset(); DamFinaleLookup::bHasCached = false; }
	Super::EndPlay(Reason);
}

ARoundController* ADamFinale::Player() const { return Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); }
SMenuScreens* ADamFinale::Menu() const { const ARoundController* PC = Player(); return PC ? PC->Menu() : nullptr; }

bool ADamFinale::FindAll()
{
	ARoundController* PC = Player();
	if (!PC || !Map || !PC->GetRound() || !PC->GetRound()->Crowd()) return false;
	if (!Round) { Round = PC->GetRound(); AddTickPrerequisiteActor(Round); }
	if (!Car) { Car = Cast<ABuggyPawn>(PC->GetPawn()); if (Car) AddTickPrerequisiteActor(Car); }
	if (!Screen && FSlateApplication::IsInitialized()) if (UGameViewportClient* V = GetWorld()->GetGameViewport())
	{
		SAssignNew(Screen, SFinaleScreen, this);
		SAssignNew(Holder, SWeakWidget).PossiblyNullContent(Screen);
		V->AddViewportWidgetContent(Holder.ToSharedRef(), 10);
	}
	return Car != nullptr;
}

FTransform ADamFinale::Place(float X, float Y, float Z, float Yaw, float Scale) { return FTransform(FRotator(0, -Yaw, 0).Quaternion(), Spot(X, Y, Z), FVector(Scale)); }
void ADamFinale::Noise(const TCHAR* Sound, float Volume) { Round->Noise2D(FName(Sound), Volume); }
void ADamFinale::Hum(FName Loop, float Volume) { USoundBoard::Extra.Add(Loop, FMath::Clamp(Volume, 0.f, 1.f)); }

void ADamFinale::Speed(float Share)
{
	const bool bWant = Share < 1.f;
	if (bWant == bSlow) return;
	bSlow = bWant;
	// Not what it is right now: aiming may have slowed it down for a moment, and settings may have changed during slow-mo.
	const float Base = FGameSettings::Live.Speed * UTunePanel::TimeScale;
	if (bSlow) UsualSpeed = Base;
	UGameplayStatics::SetGlobalTimeDilation(this, bSlow ? Base * Share : Base);
}

// ---------------------------------------------------------------- which wave it is

int32 ADamFinale::NextWave() const { return Round->GetPhase() == ERoundPhase::Ready ? Round->Wave() + 1 : Round->Wave(); }

/** The lists for tests are shorter. There the lake falls at the same share of the round. */
int32 ADamFinale::WaveOfFifteen(int32 N) const { return 1 + FMath::RoundToInt((N - 1) * 14.f / FMath::Max(Round->WaveCount() - 1, 1)); }

int32 ADamFinale::StageOf(int32 N) const
{
	const TArray<FFinaleStage>& S = FFinalePlan::Get().Stages;
	const int32 Of = WaveOfFifteen(N);
	int32 At = 0;
	for (int32 i = 1; i < S.Num(); ++i) if (Of >= S[i].Wave) At = i;
	return FMath::Min(At, S.Num() - 2); // the last gulp comes in the middle of the last wave, see Lakes()
}

bool ADamFinale::IsLast(int32 N) const
{
	if (Round->IsEndless() || N != Round->WaveCount() || !Round->AllWaves().IsValidIndex(N - 1)) return false;
	return Round->AllWaves()[N - 1].Groups.ContainsByPredicate([](const FWaveGroup& G) { return G.Enemy == KingName; });
}

bool ADamFinale::IsDry(const ARoundGame& R, int32 Site)
{
	const ADamFinale* Me = Get(R.GetWorld());
	if (!Me || !Me->Round || !Wish.bOn || !R.Map().Sites.IsValidIndex(Site)) return true;
	return R.IsEndless() || Me->WaveOfFifteen(Me->NextWave()) >= FFinalePlan::Get().OpensAt(R.Map().Sites[Site].Id);
}

int32 ADamFinale::GridWave(const ARoundGame& R)
{
	const ADamFinale* Me = Get(R.GetWorld());
	const TArray<FFinaleStage>& Stages = FFinalePlan::Get().Stages;
	if (!Me || !Me->Round || Stages.IsEmpty()) return R.Wave();
	if (!Wish.bOn) return Stages[0].Wave;
	if (Wish.Stage > 0) return Stages[FMath::Min(Wish.Stage - 1, Stages.Num() - 1)].Wave;
	if (R.IsEndless() || R.GetPhase() == ERoundPhase::Won || Me->Lake < 0.f) return Stages.Last().Wave;
	return Stages[Me->StageOf(Me->NextWave())].Wave;
}

// ---------------------------------------------------------------- every frame

void ADamFinale::NewRound()
{
	Serial = Round->Serial;
	FFinalePlan::Get().Load();
	if (Now != EFinaleAct::None || bLoneCard) Finish(false);
	SeenCleared = Round->News.WaveCleared; ClearedWave = SeenWave = -1;
	Clock = Was = -1.f; Ahead = LostFor = DeepFor = 0.f;
	bKingCame = bKingShown = bOver = false; KingShare = 1.f; FloodT = -1.f; FloodsDone = 0; BossesDone.Reset();
	BurstT = WhirlT = -1.f;
	HushNow = 1.f; USoundBoard::bBossEarly = USoundBoard::bOwnEnd = false;
}

void ADamFinale::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ADamFinale_Tick);
	const FFrameCost::FScope Cost(FFrameCost::MapExtras);
	Super::Tick(Dt);
	if (!FindAll()) return;
	if (Serial != Round->Serial) NewRound();
	if (Round->IsEndless()) bKingShown = false;
	const FFinalePlan& Plan = FFinalePlan::Get();
	if (!Plan.IsReady()) return;
	if (bShotDone) ForgetShot();
	// Leaving to Title, Garage, or Results pauses the world: finish cleanly before the pause hold can trap Round->bQuiet.
	if ((Now != EFinaleAct::None || bLoneCard) && Menu() && Menu()->IsOpen() && Menu()->Current() != EMenu::Pause) Finish(false);
	if (bHolds)
	{
		const ARoundController* PC = Player();
		const FGameSettings& Set = FGameSettings::Get();
		bool bOn = false;
		for (const FKey& K : { Set.KeyOf(EAct::Accept, false), Set.KeyOf(EAct::Accept, true), Set.KeyOf(EAct::Back, true), EKeys::Enter, EKeys::SpaceBar, EKeys::Escape, EKeys::LeftMouseButton, EKeys::Gamepad_Special_Right })
			bOn |= K.IsValid() && PC->WasInputKeyJustPressed(K);
		if (bOn && !PC->WindowAway()) LetGo();
		return; // the press that goes on must not skip as well
	}
	// The normal pause menu no longer opens once the fight is over. Hold both the
	// real-time clock and the input here while a report or another window is in front.
	if (Now != EFinaleAct::None && (GetWorld()->IsPaused() || Player()->WindowAway() || (Menu() && Menu()->Current() == EMenu::Pause))) return;
	if (FPhoneSleep::IsWorldCovered(GetWorld()) && Now == EFinaleAct::None && !bLoneCard && BurstT < 0.f && WhirlT < 0.f) return;
	if (FPhonePace::SkipBetweenWorld() && Now == EFinaleAct::None && !bLoneCard) return;
	const float RawStep = FPhonePace::IsPacing() ? FPhonePace::StepDt() : Dt;
	const float Step = GetWorld()->IsPaused() ? 0.f : FMath::Min(RawStep, 0.05f), Real = FMath::Min(FApp::GetDeltaTime(), .1);
	if (!Wish.bOn && Now != EFinaleAct::None) Finish(false);

	Art.Begin();
	FloodZ = -1e9;
	for (TPair<FName, float>& L : USoundBoard::Extra) L.Value = 0.f;
	RealT += Real;
	if (Now == EFinaleAct::Win) Win(Step);
	else if (Now == EFinaleAct::Lose) Lose(Step);
	else
	{
		if (bLoneCard) { EndT += Real; Keys(Real); }
		Lakes(Step);
	}
	if (BurstT >= 0.f) { BurstT += Step; DamBreaks(BurstT); if (BurstT > 14.f) BurstT = -1.f; }
	if (WhirlT >= 0.f) { WhirlT += Step; Plughole(WhirlT, 8.f); if (WhirlT > 22.f) WhirlT = -1.f; }
	Art.End();

	SetLake(Lake);
	const bool bEnd = Now != EFinaleAct::None;
	if (Skin) Skin->Flood(FloodT >= 0.f && !bEnd);
	// Nobody is brought back to the road for sitting under the lake while it is only to look at.
	DeepFor = bEnd || FloodT >= 0.f ? 1.5f : FMath::Max(DeepFor - Step, 0.f);
	Map->MaxWaterDepth = DeepFor > 0.f ? 1e6f : FullDepth;
	USoundBoard::Hush = FMath::FInterpConstantTo(USoundBoard::Hush, HushNow, Real, 2.f);
}

// ---------------------------------------------------------------- the lake

void ADamFinale::FindDuck()
{
	for (TActorIterator<AActor> It(GetWorld()); It && !Duck; ++It)
		for (UActorComponent* C : It->GetComponents())
		{
			UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C);
			if (!M || !M->GetStaticMesh()) continue;
			const FString Name = M->GetStaticMesh()->GetName();
			if (!Name.Contains(TEXT("Gauge")) || !Name.Contains(TEXT("Duck"))) continue;
			Duck = M;
			if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(M)) { FTransform T; if (Many->GetInstanceTransform(0, T, true)) { DuckOf = 0; DuckAt = T.GetLocation(); } else Duck = nullptr; }
			else { M->SetMobility(EComponentMobility::Movable); DuckAt = M->GetComponentLocation(); }
			break;
		}
}

void ADamFinale::SetLake(float Metres)
{
	const float Z = Metres * 100.f;
	Map->WaterLevel = Z;
	if (Sea) Sea->SetLevel(Z);
	if (Duck)
	{
		// The marker lies on the lake's floor, three metres up. There the duck sits down in the end.
		const float Least = (3.f + FFinalePlan::Get().Rule("GaugeLeast")) * 100.f;
		const FVector To(DuckAt.X, DuckAt.Y, FMath::Min((double)FMath::Max(Z, Least), DuckAt.Z));
		if (DuckOf == INDEX_NONE) Duck->SetWorldLocation(To);
		else if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(Duck)) { FTransform T; if (Many->GetInstanceTransform(DuckOf, T, true) && !T.GetLocation().Equals(To, .5)) { T.SetLocation(To); Many->UpdateInstanceTransform(DuckOf, T, true, true); } }
	}
	KeepDry(Metres);
}

/** The car is only put back on places that are out of the water now. */
void ADamFinale::KeepDry(float Metres)
{
	if (FMath::Abs(Metres - DryFor) < .25f) return;
	DryFor = Metres;
	const float Least = (Metres + FFinalePlan::Get().Rule("SafeAbove")) * 100.f;
	Map->Recovery = Dry.FilterByPredicate([Least](const FTransform& T) { return T.GetLocation().Z >= Least; });
	if (Map->Recovery.IsEmpty()) Map->Recovery = Dry;
}

void ADamFinale::Lakes(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const TArray<FFinaleStage>& Stages = Plan.Stages;
	const int32 N = NextWave(), At = StageOf(N), Before = StageOf(FMath::Max(N - 1, 1)), End = Stages.Num() - 1;
	const float FootY = Plan.Rule("WaveFootY");
	const bool bLast = IsLast(N), bTankLost = Round->GetPhase() == ERoundPhase::Lost && !Round->LostByCar();
	HushNow = 1.f; USoundBoard::bBossEarly = false;
	Lake = Stages[At].Water; WaveH = Stages[At].WaveHeight;

	if (!Wish.bOn) { Lake = Stages[0].Water; WaveH = Stages[0].WaveHeight; ShowWave(FootY, WaveH, 0.f, 0.f, 0.f); return; }
	// He may have been the very last one. Then the round knows before we do.
	if (Round->GetPhase() == ERoundPhase::Won && bLast && bKingCame && !bOver && Wish.bLongEnd && Menu()) { Begin(EFinaleAct::Win); return; }
	if (Round->IsEndless() || Round->GetPhase() == ERoundPhase::Won)
	{
		// He sits in what is left of it, only to look at, and waves at everybody who drives past.
		Lake = Empty; WaveH = 0.f;
		ShowWave(FootY, 0.f, 0.f, 0.f, 0.f);
		const FVector P = Plan.King.Line(100.f), G = Spot(P.X, P.Y, P.Z);
		const FVector2D To = FVector2D(Car->GetActorLocation() - G);
		if (Round->IsEndless()) Art.Put("King3", FTransform(FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))), G), "Puddle_Wave", GetWorld()->GetTimeSeconds());
		if (Round->IsEndless()) Hum("king_puddle_loop", 1.f - To.Size() / 4000.f);
		return;
	}

	// ---- the king takes a gulp after some of the waves
	if (Round->News.WaveCleared != SeenCleared) { SeenCleared = Round->News.WaveCleared; ClearedWave = Round->Wave(); Clock = Was = -1.f; }
	const float Whole = Plan.Rule("FallSeconds"), T = Round->Crowd()->Clock() - SeenCleared;
	if (ClearedWave == N - 1 && Before != At && T >= 0.f && T < Whole + 3.f)
	{
		SetClock(T);
		const FRoadMap& Roads = Round->Map();
		const int32 Road = Stages[At].Road - 1;
		if (Passes(0.f))
		{
			Noise(TEXT("dam_horn"));
			const FVector C = Car->GetActorLocation();
			if (Sea) for (int32 i = 0; i < 14; ++i) Sea->Disturb(FVector(C.X + FMath::FRandRange(-2600.f, 2600.f), C.Y + FMath::FRandRange(-2600.f, 2600.f), Lake * 100.f), FVector(1600, 0, 0), 120.f, 1.2f);
		}
		if (Passes(Plan.Rule("FallSip"))) Noise(TEXT("king_sip"));
		const float From = Plan.Rule("FallStart");
		if (Passes(From)) Noise(TEXT("lake_falls"));
		const float K = Smooth((T - From) / FMath::Max(Whole - From, .1f));
		Lake = FMath::Lerp(Stages[Before].Water, Stages[At].Water, K);
		WaveH = FMath::Lerp(Stages[Before].WaveHeight, Stages[At].WaveHeight, K);
		if (Passes(Whole))
		{
			Round->Noise2D("RoadOpen");
			Noise(*FString::Printf(TEXT("king_burp#%d"), At));
			for (const FTowerSite& S : Roads.Sites) if (Plan.OpensAt(S.Id) == Stages[At].Wave) { Round->Fx()->Ring(S.Where + FVector(0, 0, 40), 700.f, FLinearColor(1.f, .72f, .1f), 2.5f); Round->Fx()->Confetti(S.Where + FVector(0, 0, 300), 24); }
			if (Roads.Roads.IsValidIndex(Road)) { const FVector2f R = Roads.Roads[Road].At(6.f); Round->Fx()->Confetti(FVector(R.X, R.Y, Round->Crowd()->Ground(R, Stages[At].Water * 100.f + 1500.f) + 500.f), 70); }
		}
		// Whoever starts the next wave early gets it, but nobody comes down a road that is still under water.
		if (T < Whole && Round->GetPhase() == ERoundPhase::Fighting)
			for (FSurfer& S : Round->Crowd()->Surfers) if (S.Road == Road && S.Along < 14.f && !S.bDead) S.StopUntil = FMath::Max(S.StopUntil, SeenCleared + Whole);
	}

	// ---- the last wave
	float Shake = 0.f, Lean = 0.f, Green = 0.f;
	if (bLast && Round->GetPhase() == ERoundPhase::Ready)
	{
		// A tiny figure on the crest, waving.
		Art.Put("King0", FTransform(FPropArt::Facing(90.f), Spot(24.f, FootY + WaveH * 1.2f, FMath::Max(Lake, 0.f) - 1.f + WaveH * 1.06f)), "Cheer", GetWorld()->GetTimeSeconds());
	}
	else if (bLast)
	{
		const float W = Round->News.WaveSeconds + Ahead, Leap = Plan.Rule("KingLeaps"), K = (W - Leap) / FMath::Max(Plan.Rule("LakeGone"), .1f);
		if (K > 0.f)
		{
			Lake = K < 1.f ? FMath::Lerp(Stages[End - 1].Water, -10.f, Smooth(K)) : Stages[End].Water;
			WaveH = FMath::Lerp(Stages[End - 1].WaveHeight, Stages[End].WaveHeight, Smooth(K));
		}
		LastWave(Dt);
		if (Now != EFinaleAct::None) return; // it ended just now
		if (KingShare < Plan.Rule("WaveWeak")) { Shake = Plan.Rule("WaveShake"); Green = .45f; }
		if (KingShare < Plan.Rule("WaveLeans")) Lean = Plan.Rule("WaveLean");
	}
	if (Round->GetPhase() == ERoundPhase::Lost && USoundBoard::bOwnEnd) { USoundBoard::bOwnEnd = false; Round->Noise2D("Lose"); }
	if (bTankLost && !bLast)
	{
		// He got a gulp for nothing. Far away somebody is very happy about it.
		if (LostFor <= 0.f) Noise(TEXT("far_cheer"));
		LostFor += Dt;
		WaveH = FMath::Lerp(WaveH, Stages[FMath::Min(At + 1, End)].WaveHeight, Smooth(LostFor / 3.f));
	}
	if (Wish.Stage > 0) { const FFinaleStage& S = Stages[FMath::Min(Wish.Stage - 1, End)]; Lake = S.Water; WaveH = S.WaveHeight; }
	WaveH *= Wish.WaveSize;
	int32 Loudest = 0;
	for (int32 i = 1; i <= End; ++i) if (WaveH > (Stages[i - 1].WaveHeight + Stages[i].WaveHeight) * .5f) Loudest = i;
	Hum(FarWaves[FMath::Min(Loudest, 4)], Round->IsBuilding() ? .4f : 1.f);
	Leans = FMath::FInterpTo(Leans, Lean, Dt, .8f);
	ShowWave(FootY, WaveH, Leans, Shake, Green);
}

// ---------------------------------------------------------------- the last wave

FSurfer* ADamFinale::KingOf() const
{
	return Round->Crowd()->Surfers.FindByPredicate([](const FSurfer& S) { return S.Info->Name == KingName && !S.bDead; });
}

void ADamFinale::SplashHigh(const FVector& At, float Metres)
{
	const float P = Metres / 8.f;
	Round->Fx()->Splash(At, FMath::Min(P * 2.f, 5.f));
	Round->Fx()->Foam(At, P);
	if (Sea) Sea->Splash(At, FVector::ZeroVector, FMath::Min(P, 2.6f), 160);
}

void ADamFinale::LastWave(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const ERoundPhase Phase = Round->GetPhase();
	const float W = Round->News.WaveSeconds + Ahead, Leap = Plan.Rule("KingLeaps");
	if (Phase == ERoundPhase::Lost)
	{
		if (!Round->LostByCar() && !bOver)
		{
			if (Wish.bLongEnd && Menu()) Begin(EFinaleAct::Lose);
			else { USoundBoard::bOwnEnd = false; bOver = true; }
		}
		return;
	}
	if (SeenWave != Round->Wave())
	{
		SeenWave = Round->Wave();
		Clock = Was = -1.f;
		bKingCame = bKingShown = false; KingShare = 1.f; FloodT = -1.f; FloodsDone = 0; BossesDone.Reset(); NextCrumble = NextGroan = 0.f;
		if (const UProfile* Me = UProfile::Get(this)) { bWonBefore = Me->HasWon("Dam"); BankBefore = Me->Points(); }
		else { bWonBefore = false; BankBefore = 0; }
	}
	SetClock(W);
	USoundBoard::bOwnEnd = Wish.bLongEnd && Menu();
	HushNow = W < Leap ? 0.f : 1.f;
	USoundBoard::bBossEarly = W >= Leap && !bKingCame;

	if (const FSurfer* King = KingOf())
	{
		bKingCame = true;
		KingShare = King->Health / FMath::Max(King->MaxHealth, 1.f);
		KingAt = King->Pos; KingYaw = King->Yaw;
	}
	else
	{
		if (!bKingCame)
			if (const FSurfer* DeadKing = Round->Crowd()->Surfers.FindByPredicate([](const FSurfer& S) { return S.Info->Name == KingName; }))
			{
				bKingCame = true;
				KingAt = DeadKing->Pos; KingYaw = DeadKing->Yaw;
			}
		if (bKingCame)
		{
			KingShare = 0.f;
			if (Wish.bLongEnd && Menu()) Begin(EFinaleAct::Win);
			else { USoundBoard::bOwnEnd = false; bOver = true; WinRound(false); }
			return;
		}
		DrawKing(W);
	}

	if (bKingCame && KingShare < Plan.Rule("WaveWeak") && W > NextCrumble)
	{
		NextCrumble = W + FMath::FRandRange(6.f, 10.f);
		Noise(TEXT("far_wave_crumbles"));
		const float X = FMath::FRandRange(-140.f, 140.f);
		for (int32 i = 0; i < 5; ++i) Round->Fx()->Foam(Spot(X + i * 6.f, Plan.Rule("WaveFootY") + WaveH * .9f, WaveH * FMath::FRandRange(.75f, 1.f)), 6.f);
	}
	if (bKingCame && KingShare < Plan.Rule("WaveLeans") && W > NextGroan) { NextGroan = W + FMath::FRandRange(7.f, 11.f); Noise(TEXT("far_wave_leans")); }
	Floods(Dt);
	OldBosses(W);
}

/** Down his own wave, into the last pool, and out of it again. As soon as he is on his road, the crowd draws him like any other boss. */
void ADamFinale::DrawKing(float W)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const float Dive = Plan.Rule("KingDive"), Circles = Plan.Rule("KingCircles"), Leap = Plan.Rule("KingLeaps"), Surge = Plan.Rule("KingSurges");
	const FVector Pool = Plan.King.Line(100.f);
	const auto Toward = [](const FVector& From, const FVector& To) { const FVector D = To - From; return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); };
	if (Passes(0.f)) Noise(TEXT("king_rides_down"));
	if (Passes(Dive)) SplashHigh(Spot(Pool.X, Pool.Y, Pool.Z), 20.f);
	if (Passes(Circles)) Noise(TEXT("king_entrance"));
	if (Passes(Leap)) SplashHigh(Spot(Pool.X, Pool.Y, Pool.Z), 16.f);

	const FRoad& Road = Round->Map().Roads.Last();
	const FVector2f S = Road.At(0.f);
	const FVector Start(S.X, S.Y, Round->Crowd()->Ground(S, 2500.f)), Middle = Spot(Pool.X, Pool.Y, Pool.Z);
	KingAt = Middle; KingYaw = Toward(Middle, Start);
	if (W < Dive)
	{
		const FVector P = Plan.King.Curve(W), Q = Plan.King.Curve(W + .15f);
		KingAt = Spot(P.X, P.Y, P.Z);
		const FVector Way = Spot(Q.X, Q.Y, Q.Z) - KingAt;
		// He leans down the slope like his wave does.
		const FQuat Turn = FQuat(FRotator(Way.IsNearlyZero() ? 0. : Way.Rotation().Pitch, Way.Rotation().Yaw, 0)) * FPropArt::Facing(0.f);
		Art.Put("King0", FTransform(Turn, KingAt), "Ride", W);
	}
	else if (W >= Circles && W < Surge) Art.Put("King0", FTransform(FPropArt::Facing(KingYaw), Middle), "Entrance", W - Circles);
	else if (W >= Surge)
	{
		const float Far = (W - Surge) * Plan.Rule("KingSurgeSpeed") * 100.f, All = FVector::Dist2D(Middle, Start);
		KingAt = FMath::Lerp(Middle, Start, FMath::Clamp(Far / FMath::Max(All, 1.f), 0.f, 1.f));
		const FVector2f Here(KingAt.X, KingAt.Y);
		KingAt.Z = Round->Crowd()->Ground(Here, 2500.f);
		bKingShown = true;
		if (Far >= All) { const FVector2f F = Road.Forward(0.f); KingYaw = FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)); }
		Art.Put("King0", FTransform(FPropArt::Facing(KingYaw), KingAt), "Ride", W);
		Hum("king_ride_loop", .8f);
	}
}

bool ADamFinale::KingComes(FVector& Out) const
{
	if (!Round || Now != EFinaleAct::None || bKingCame || !Wish.bOn || Round->GetPhase() != ERoundPhase::Fighting || !IsLast(Round->Wave())) return false;
	Out = KingAt + FVector(0, 0, 1100);
	return true;
}

void ADamFinale::Floods(float Dt)
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const float Rise = Plan.Rule("FloodRises"), Stay = Plan.Rule("FloodStays"), Fall = Plan.Rule("FloodFalls");
	if (FloodT < 0.f)
	{
		const bool bDue = bKingCame && FloodsDone < 2 && KingShare < Plan.Rule(FloodsDone ? "FloodAtSecond" : "FloodAtFirst");
		if (!bDue) return;
		++FloodsDone;
		// Without cars that surf it would only throw everybody back to the road.
		if (!Wish.bFloods || AWaterSkin::Mode == 0) return;
		FloodT = 0.f;
		Noise(TEXT("lake_flood_in"));
	}
	const float Out = Rise + Stay, Old = FloodT;
	FloodT += Dt;
	if (Old < Out && FloodT >= Out) Noise(TEXT("lake_flood_out"));
	if (FloodT > Out + Fall) { FloodT = -1.f; return; }
	const float High = Plan.Rule("FloodHeight"), Low = 2.f;
	Lake = FloodT < Out ? FMath::Lerp(Low, High, Smooth(FloodT / FMath::Max(Rise, .1f))) : FMath::Lerp(High, Low, Smooth((FloodT - Out) / FMath::Max(Fall, .1f)));
	FloodZ = Lake * 100.;
	const float Foot = Plan.Rule("WaveFootY") - FloodT * Plan.Rule("FloodRowSpeed");
	if (Foot > -40.f) ShowFoam(Foot, 32.f * Plan.Rule("FloodRowSize"), FloodT, false, true);
}

void ADamFinale::OldBosses(float W)
{
	if (!Wish.bOldBosses || !bKingCame) return;
	const TArray<FFinaleBack>& All = FFinalePlan::Get().Bosses;
	for (int32 i = 0; i < All.Num(); ++i) if (W >= All[i].Second && !BossesDone.Contains(i)) { BossesDone.Add(i); TryBoss(i); }
}

float ADamFinale::White() const
{
	const FFinalePlan& Plan = FFinalePlan::Get();
	const auto Between = [this](float From, float Full, float Until, float Gone) { return FMath::Min(Smooth((EndT - From) / (Full - From)), Smooth((Gone - EndT) / (Gone - Until))); };
	if (Now == EFinaleAct::Win) { const float From = Plan.Rule("CurtainFrom"), Clear = Plan.Rule("ClearAt"); return Between(From, From + .4f, Clear - .2f, Clear + .4f); }
	if (Now == EFinaleAct::Lose) { const float From = Plan.Rule("LoseCurtain"), Dam = Plan.Rule("LoseDam"); return Between(From + .6f, From + 1.3f, Dam, Dam + .5f); }
	return 0.f;
}

// ---------------------------------------------------------------- for the F1 menu

void ADamFinale::TryBoss(int32 Which)
{
	const TArray<FFinaleBack>& All = FFinalePlan::Get().Bosses;
	if (!Round || Round->IsOver() || !All.IsValidIndex(Which)) return;
	const FFinaleBack& B = All[Which];
	const FWaveInfo* W = Round->WaveInfo();
	const FDifficultyInfo& D = Round->DifficultyInfo();
	FSurfer& S = Round->Crowd()->Spawn(B.Enemy, B.Road - 1, 2.f, 0.f, (W ? W->HealthMultiplier : 1.f) * D.BossHealth, (W ? W->DamageMultiplier : 1.f) * D.EnemyDamage);
	S.Health = S.MaxHealth * B.Share; // so they look as worn as they are
	Round->Noise("Arrive", S.Pos);
}

void ADamFinale::TryFall(int32 Stage)
{
	if (!Round || !Round->Crowd()) return;
	for (int32 N = 2; N <= Round->WaveCount(); ++N) if (StageOf(N) == Stage)
	{
		if (Round->IsEndless()) Round->Restart();
		Round->SkipTo(N);
		if (Serial != Round->Serial) NewRound();
		SeenCleared = Round->News.WaveCleared = Round->Crowd()->Clock(); ClearedWave = N - 1; Clock = Was = -1.f;
		return;
	}
}

void ADamFinale::TryLastWave()
{
	if (!Round) return;
	if (Round->IsEndless()) Round->Restart();
	Round->SkipTo(Round->WaveCount());
	if (Serial != Round->Serial) NewRound();
	Round->StartWave();
	SeenWave = -1; Ahead = 0.f; bOver = false;
}

void ADamFinale::TryKing(float HealthShare)
{
	if (!Round) return;
	FSurfer* King = Round->IsOver() || Round->IsEndless() ? nullptr : KingOf();
	if (!King)
	{
		TryLastWave();
		Round->SkipQueue();
		Ahead = 16.f; // his entrance is over
		const FWaveInfo* W = Round->WaveInfo();
		King = &Round->Crowd()->Spawn(KingName, Round->Map().Roads.Num() - 1, 30.f, 0.f, (W ? W->HealthMultiplier : 1.f) * Round->DifficultyInfo().BossHealth, (W ? W->DamageMultiplier : 1.f) * Round->DifficultyInfo().EnemyDamage);
	}
	King->Health = FMath::Max(King->MaxHealth * HealthShare, 1.f);
	KingAt = King->Pos; KingYaw = King->Yaw;
}

void ADamFinale::TryFlood()
{
	if (!Round || Now != EFinaleAct::None) return;
	if (!KingOf()) TryKing(1.f);
	FloodT = 0.f;
	Noise(TEXT("lake_flood_in"));
}

void ADamFinale::TryBurst() { if (Now == EFinaleAct::None) BurstT = 0.f; }
void ADamFinale::TryPlughole() { if (Now == EFinaleAct::None) WhirlT = 0.f; }

FString ADamFinale::Where() const
{
	if (!Round) return TEXT("-");
	if (Now != EFinaleAct::None) return FString::Printf(TEXT("%s, second %.1f"), Now == EFinaleAct::Win ? TEXT("You win") : TEXT("He wins"), EndT);
	if (FloodT >= 0.f) return TEXT("The lake is back");
	return FString::Printf(TEXT("Lake %s, wave %.0f m"), Lake < -9.f ? TEXT("empty") : *FString::Printf(TEXT("%.1f m"), Lake), WaveH);
}
