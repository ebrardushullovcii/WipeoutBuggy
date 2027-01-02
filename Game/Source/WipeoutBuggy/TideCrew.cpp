#include "TideCrew.h"
#include "Components/BoxComponent.h"
#include "Components/MeshComponent.h"
#include "CarModels.h"
#include "Crowd.h"
#include "CrowdClothes.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Components/StaticMeshComponent.h"
#include "FrameCost.h"
#include "FxField.h"
#include "FxStrips.h"
#include "PuffField.h"
#include "StripFx.h"
#include "GlareAct.h"
#include "Materials/MaterialInterface.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "ShownCar.h"
#include "SoundBoard.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "TideSound.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TowerSkin.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace
{
	const TCHAR* const TideTowerNames[Tide::Kinds] = { TEXT("WaterCannon"), TEXT("Freezer"), TEXT("GiantFan"), TEXT("LightningTower"), TEXT("Decoy"), TEXT("Whirlpool"), TEXT("RampTower"), TEXT("Lighthouse"),
		TEXT("LifeguardPost"), TEXT("MaxVolume"), TEXT("UrchinNursery"), TEXT("HermitCrab"), TEXT("ShirtCannon"), TEXT("Signpost"), TEXT("Bank") };
	/** Castles and eggs aren't people. They come another way. */
	const TCHAR* const TideRiderNames[Tide::Riders] = { TEXT("Surfer"), TEXT("SmallSurfer"), TEXT("TowerBreaker"), TEXT("KiteSurfer"), TEXT("RubberSurfer"), TEXT("SurferLeader"), TEXT("WorriedMum"), TEXT("CrowdCarrier"),
		TEXT("SurferNoodles"), TEXT("SurferKitchen"), TEXT("Sneak"), TEXT("Twins"), TEXT("BalloonSeller"), TEXT("TireRoller"), TEXT("Lullaby"), TEXT("Builder"), TEXT("MelonDad"), TEXT("Beachcomber"), TEXT("ChainSurfer"), TEXT("CarHunter"), TEXT("Hitchhiker"),
		TEXT(""), TEXT(""), TEXT("SurfVan"), TEXT("KiteCaptain"), TEXT("SharkRider"), TEXT("BoardGiant"), TEXT("LordThermidor"), TEXT("BigBrenda"), TEXT("ExcessBaggage"), TEXT("CuckooKlaus"), TEXT("PlanetGouda"), TEXT("SurferKing") };
	/** Nobody falls from a tower's own hits. That's for the match to say. */
	constexpr float TideUnbeaten = 1.e6f;
	/** The models look along +Y, and the camera stands in the south. */
	constexpr float TideFacing = 90.f;
	constexpr float TideKite = 620.f, TideCastleSize = 1.3f;
	/** In the order of Tide::Cast. */
	const TCHAR* const TideHeroNames[Tide::Heroes] = { TEXT("NanaNitro"), TEXT("DJCoconut"), TEXT("CaptainCrumbs"), TEXT("ProfessorPuddle"), TEXT("Pinchy"), TEXT("Brrnard"), TEXT("ScaredyCrow"), TEXT("AuntieGravity"), TEXT("Kevin") };
	/** What each of them drives here, in the same order. From above nobody sees who's at the wheel, but everybody can tell a swan from a snow cat. */
	const TCHAR* const TideHeroCars[Tide::Heroes] = { TEXT("Buggy"), TEXT("StretchLimo"), TEXT("IceCreamTruck"), TEXT("SwanBoat"), TEXT("BumperCar"), TEXT("SnowCat"), TEXT("PopcornHarvester"), TEXT("FlyingSaucer"), TEXT("Lawnmower") };
	/** Long cars a bit smaller and tiny ones a bit bigger, so that everybody needs about the same room. */
	const FVector TideUp(0, 0, 1);
	const FLinearColor TideHeroColors[Tide::Heroes] = { { 1.f, .12f, .1f }, { 1.f, .2f, .75f }, { 1.f, .8f, .25f }, { .2f, .75f, 1.f }, { 1.f, .3f, .08f }, { .6f, .9f, 1.f }, { .5f, .2f, .9f }, { .45f, 1.f, .4f }, { 1.f, .65f, .1f } };
	float TideCarFit(int32 Hero) { return FMath::Clamp(190.f / FMath::Max(FCarModel::Of(TideHeroCars[Hero]).Box.X, 1.f), .5f, 1.5f); }
}

ATideCrew::ATideCrew()
{
	Floor = CreateDefaultSubobject<UBoxComponent>("Floor");
	RootComponent = Floor;
	Floor->SetMobility(EComponentMobility::Movable);
	Floor->SetBoxExtent(FVector(40000.f, 40000.f, 100.f));
	Floor->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Floor->SetCollisionObjectType(ECC_WorldStatic);
	Floor->SetCollisionResponseToAllChannels(ECR_Ignore);
	Floor->SetGenerateOverlapEvents(false);
	Floor->SetCanEverAffectNavigation(false);
	Floor->SetHiddenInGame(true);
}

void ATideCrew::ArtOf(TArray<FString>& Things)
{
	// First what the page shows and plays the moment a match begins. A single small file that comes then waits for everything else on its way.
	for (const FString& Name : RoundPreload::NamesIn(TEXT("Screens"))) if (Name.EndsWith(TEXT("-0")) || Name.StartsWith(TEXT("tank-face-")) || Name.StartsWith(TEXT("enemy-")) || Name.StartsWith(TEXT("driver-"))) Things.Add(FString::Printf(TEXT("/Game/Art/Screens/%s.%s"), *Name, *Name));
	for (const FString& Name : RoundPreload::NamesIn(TEXT("Sound"))) if (Name.StartsWith(TEXT("ui_"))) Things.Add(FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *Name, *Name));
	for (const TCHAR* Kind : TideTowerNames) ATowerActor::ArtOf(Kind, Things);
	// Joined towers come step by step, see AskNext.
	Things.RemoveAll([](const FString& T) { return T.Contains(TEXT("/TowerSkins/")); });
	const auto Folder = [&Things](const FString& Where) { for (const FString& Name : RoundPreload::NamesIn(*Where)) Things.Add(FString::Printf(TEXT("/Game/Art/%s/%s.%s"), *Where, *Name, *Name)); };
	for (const TCHAR* Car : TideHeroCars) { FString Where(FCarModel::Of(Car).Folder); Where.RemoveFromStart(TEXT("/Game/Art/")); Where.RemoveFromEnd(TEXT("/")); Folder(Where); }
	Folder(TEXT("Driver"));
	Folder(TEXT("Tank"));
	for (const FString& Name : RoundPreload::NamesIn(TEXT("Crowd"))) if (Name.StartsWith(TEXT("Pop_")) || Name.StartsWith(TEXT("Worn_"))) Things.Add(FString::Printf(TEXT("/Game/Art/Crowd/%s.%s"), *Name, *Name));
	for (const TCHAR* Prop : { TEXT("Slap_Star"), TEXT("IceBlock") }) Things.Add(FString::Printf(TEXT("/Game/Art/Props/%s.%s"), Prop, Prop));
	for (const TCHAR* Item : { TEXT("XP_Small"), TEXT("XP_Large"), TEXT("Wave_L"), TEXT("Wave_R"), TEXT("Snowman") }) Things.Add(FString::Printf(TEXT("/Game/Art/Items/%s.%s"), Item, Item));
	for (const TCHAR* Who : TideHeroNames) for (const TCHAR* Part : { TEXT("Driver"), TEXT("Drive") }) Things.Add(FString::Printf(TEXT("/Game/Art/Drivers/%s/%s.%s"), Who, Part, Part));
	for (const TCHAR* Paint : { TEXT("M_TideMarks"), TEXT("M_TowerSkin") }) Things.Add(FString::Printf(TEXT("/Game/Art/Materials/%s.%s"), Paint, Paint));
	for (const TCHAR* Paint : { TEXT("M_TideMerged"), TEXT("M_TideMergedGlass"), TEXT("M_TideMergedOne"), TEXT("M_TideMergedOneFar") }) Things.Add(FString::Printf(TEXT("/Game/Art/Materials/%s.%s"), Paint, Paint));
}

TArray<ATankActor*, TInlineAllocator<2>> ATideCrew::Tanks() const
{
	TArray<ATankActor*, TInlineAllocator<2>> All;
	if (Round && Round->WaterTank) All.Add(Round->WaterTank);
	if (Other) All.Add(Other);
	return All;
}

void ATideCrew::Mind(int32 Tank) const
{
	Round->TankHealth = Round->TankMax * FMath::Clamp(Match->Filled(Tank), 0.f, 1.f);
	Round->News.TankHit = TankHits[Tank];
}

void ATideCrew::Setup(const Tide::Match* InMatch, float InUnit, FPlace InPlace)
{
	Clear();
	Match = InMatch; Unit = InUnit; Place = MoveTemp(InPlace);
	if (!Match || !Place || Match->Roads.empty()) return;
	const FVector Tank = At(Match->Roads[0].At(Match->Roads[0].Length));
	// As high as the road, so whatever lands there lies on it.
	SetActorLocation(FVector(Tank.X, Tank.Y, Tank.Z - 100.f));
	if (!bTook) { bTook = true; WasNear = FSpeedSwitches::CrowdNear; WasMerged = FSpeedSwitches::MergedNear; WasFar = FViewCull::FxMaxDistM; bWasThrottled = FTowerArt::bThrottleFar; bWasCulled = FTowerArt::bCullSmall; bWasSkins = FTowerSkin::bEnabled; WasReach = AFxStrips::Reach; WasPuffs = FViewCull::MaxGlobalPuffs; }
	FCrowdClothes::bOnBoard = true;
	// The camera is as far away as a driver never is. Everything still moves, down to the smallest piece.
	FViewCull::FxMaxDistM = 1500.f;
	AFxStrips::Reach = 150000.f;
	FViewCull::MaxGlobalPuffs = FMath::Max(WasPuffs, 900);
	FTowerArt::bThrottleFar = FTowerArt::bCullSmall = false;
	// Joined towers share one paint, so they stay joined only if that paint can take each kind's own color.
	FTowerSkin::bEnabled = bWasSkins && FTideMarks::DyesSkins();
	Marks.Setup(this);

	FGameData::Reload();
	// Every level has a round, for the menus. In this one it never begins (bStage), and here it gets its crowd and its towers.
	const ARoundController* Player = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
	Round = Player ? Player->GetRound() : nullptr;
	if (!Round || !Round->bStage) { Round = nullptr; UE_LOG(LogTemp, Error, TEXT("Tide: there's no stage for the towers")); return; }
	Round->RoundSeed = 1 + Match->Map;
	Round->Dice.Initialize(Round->RoundSeed);
	Round->Phase = ERoundPhase::Fighting;
	Round->WaveNow = 1;
	Round->Waves = FGameData::Get().Waves("Normal", "Coast");
	Round->UsualWaves = Round->Waves.Num();
	Round->TankMax = Round->TankHealth = 1000.f;
	MakeRoads();
	Round->Surfers = GetWorld()->SpawnActor<ACrowd>();
	Round->Effects = GetWorld()->SpawnActor<AFxField>();
	Round->WaterTank = GetWorld()->SpawnActor<ATankActor>(Tank, FRotator(0, TideFacing, 0));
	if (Match->Tanks() > 1) Other = GetWorld()->SpawnActor<ATankActor>(At(Match->Roads[1].At(Match->Roads[1].Length)), FRotator(0, TideFacing, 0));
	for (int32 I = 0; I < 2; ++I) { TankWas[I] = Match->Filled(I); TankHits[I] = -100; }
	Round->Surfers->Setup(Round, &Round->Roads);
	// There's no walking grid for these islands, and nobody needs one: the match knows the way.
	FWalkGrid None;
	Round->Surfers->Grid.SwapWith(None);
	// Nobody shoots with it. Some of the crowd and the merged towers ask it for models and for the ground.
	Round->Weapons = GetWorld()->SpawnActor<AArsenal>();
	Round->Weapons->Setup(Round);
	Life = Match->Life;
	// It looks at the player instead of the sea.
	Round->News.TankHitFrom = Tank - FVector(10000, 0, 0);
	Round->News.TankHit = 1.e9;
}

void ATideCrew::MakeRoads()
{
	FRoadMap& Map = Round->Roads;
	Map.Name = "Coast"; // the clothes they wear
	Map.Roads.Reset(); Map.Sites.Reset(); Map.OwnSites = 0;
	Map.Sites.Reserve(256); // towers point into it
	for (const Tide::Trail& T : Match->Roads)
	{
		FRoad& R = Map.Roads.AddDefaulted_GetRef();
		R.Id = Map.Roads.Num();
		const FVector Start = At(T.At(0));
		R.StartZ = float(Start.Z) / 100.f + 1.f;
		const int32 N = FMath::Max(FMath::RoundToInt(T.Length * Unit / 100.f), 2);
		for (int32 i = 0; i <= N; ++i) { const FVector P = At(T.At(T.Length * i / N)); R.Points.Add(FVector2f(float(P.X), float(P.Y))); }
		R.ForwardDir.SetNumUninitialized(N + 1);
		for (int32 i = 0; i <= N; ++i)
		{
			const FVector2f F = (R.Points[FMath::Min(i + 2, N)] - R.Points[FMath::Max(i - 2, 0)]).GetSafeNormal();
			R.Side.Add(FVector2f(-F.Y, F.X));
			R.ForwardDir[i] = F;
		}
	}
	const FRoad& First = Map.Roads[0];
	Map.Tank = First.Points.Last();
}

void ATideCrew::Clear()
{
	if (Ghostly) Ghostly->Destroy();
	Ghostly = nullptr; GhostTool = -1;
	Marks.Clear();
	if (Round)
	{
		for (TPair<unsigned, FTowerShown>& T : Towers) if (T.Value.Car.IsValid()) T.Value.Car->Destroy();
		// The merged ones come last in the list and go first, because they hold on to two others.
		while (!Round->Towers.IsEmpty()) if (ATowerActor* T = Round->Towers.Pop()) T->Destroy();
		if (Round->Surfers) { Round->Surfers->Clear(); Round->Surfers->Destroy(); }
		if (Round->Effects) Round->Effects->Destroy();
		for (ATankActor* T : Tanks()) T->Destroy();
		Other = nullptr;
		if (Round->Weapons) Round->Weapons->Destroy();
		Round->Weapons = nullptr; Round->Surfers = nullptr; Round->Effects = nullptr; Round->WaterTank = nullptr;
		// Nothing of this island may roll on into the next one, which can have fewer roads.
		Round->Waters.Reset(); Round->Tornadoes.Reset(); Round->Jets.Reset(); Round->Snow.Reset(); Round->Drops.Reset();
		Round = nullptr;
	}
	Towers.Reset(); FreeSites.Reset(); Riders.Reset(); PackNear.Reset(); Eggs.Reset(); Castles.Reset(); Tosses.Reset(); Beacons.Reset(); Laters.Reset(); Tracers.Reset(); Plays.Clear(); Memos.Reset(); States.Reset(); Rumble = 0.f; Down = 0.f; Flood = -1.f; bEnded = false;
	Match = nullptr; Clock = 0; Heard = -1; Turn = 0;
	if (bTook) { bTook = false; FCrowdClothes::bOnBoard = false; FSpeedSwitches::CrowdNear = WasNear; FSpeedSwitches::MergedNear = WasMerged; FViewCull::FxMaxDistM = WasFar; FTowerArt::bThrottleFar = bWasThrottled; FTowerArt::bCullSmall = bWasCulled; FTowerSkin::bEnabled = bWasSkins; AFxStrips::Reach = WasReach; AFxStrips::Bigger = UPuffField::Bigger = 1.f; FViewCull::MaxGlobalPuffs = WasPuffs; FGlare::StageSpot = 1.f; }
}

void ATideCrew::EndPlay(const EEndPlayReason::Type Reason)
{
	Clear();
	Super::EndPlay(Reason);
}

ATowerActor* ATideCrew::TowerOf(unsigned Id) const { const FTowerShown* T = Towers.Find(Id); return T ? T->Actor.Get() : nullptr; }

FLinearColor ATideCrew::HeroColorOf(int32 Who) { return TideHeroColors[FMath::Clamp(Who, 0, Tide::Heroes - 1)]; }

FSurfer* ATideCrew::SurferOf(FRiderShown& R) const { return Round->Surfers->Find(R.Id); }

// ---------------------------------------------------------------- towers

ATowerActor* ATideCrew::Raise(FName Name, const FVector& Where, int32 A, int32 B)
{
	const FTowerInfo* Info = FGameData::Get().Tower(Name);
	if (!Info) return nullptr;
	int32 Site = INDEX_NONE;
	if (!FreeSites.IsEmpty()) { Site = FreeSites.Pop(); Round->Roads.ReuseSite(Site, Where, TideFacing, 0.f); }
	else Site = Round->Roads.AddSite(Where, TideFacing, 0.f);
	if (Site == INDEX_NONE) return nullptr;
	ATowerActor* T = GetWorld()->SpawnActor<ATowerActor>(Where, FRotator(0, TideFacing, 0));
	if (!T) { FreeSites.Add(Site); return nullptr; }
	T->Build(Round, Name, &Round->Roads.Sites[Site], Round->Towers.Num());
	Round->Towers.Add(T);
	T->Squash = 0.f;
	if (A || B) Grow(*T, Name, A, B);
	return T;
}

void ATideCrew::Grow(ATowerActor& T, FName Name, int32 A, int32 B)
{
	T.Tier[0] = A; T.Tier[1] = B;
	T.Stats = FGameData::Get().TowerStats(Name, A, B);
	T.CacheStats();
	T.ShowTiers(A, B);
	T.Squash = 0.f;
}

void ATideCrew::Enlarge(ATowerActor& T, float Recoil, float Big)
{
	static const FName Merged("TideMerged");
	static const FName Packed("TidePacked");
	// Every step makes it bigger, so an old hand towers over a beginner.
	const FVector Size = FVector(1.f - .05f * Recoil, 1.f - .05f * Recoil, 1.f + .11f * Recoil) * Big * (TowerSize * FTideMarks::Room() * (T.ActorHasTag(Merged) ? MergedSize : (.85f + .05f * FMath::Min(FMath::Max(T.Tier[0], T.Tier[1]), 6))) * (T.ActorHasTag(Packed) ? .45f : 1.f));
	if (T.Foot.GetScale3D().Equals(Size)) return;
	T.SetActorScale3D(Size);
	T.Foot.SetScale3D(Size);
	T.Squash = FMath::Max(T.Squash, .02f); // everything finds its place again
}

void ATideCrew::Fell(ATowerActor* T)
{
	if (!T) return;
	const int32 Index = Round->Towers.Find(T);
	Round->Effects->ForgetTower(*T);
	if (Index != INDEX_NONE)
	{
		Round->Towers.RemoveAt(Index);
		for (int32 i = Index; i < Round->Towers.Num(); ++i) Round->Towers[i]->Index = i;
		Round->Tornadoes.RemoveAll([Index](const FTornado& V) { return V.Tower == Index; });
		Round->Waters.RemoveAll([Index](const FRollingWave& V) { return V.Tower == Index; });
		for (auto& V : Round->Tornadoes) if (V.Tower > Index) --V.Tower;
		for (auto& V : Round->Waters) if (V.Tower > Index) --V.Tower;
		if (Round->LaunchedBy == Index) Round->LaunchedBy = INDEX_NONE;
		else if (Round->LaunchedBy > Index) --Round->LaunchedBy;
		Round->Surfers->ForgetTower(Index);
		if (Round->Weapons) Round->Weapons->ForgetTower(Index);
	}
	if (const FTowerSite* Site = T->Site; Site && Round->Roads.Sites.Num())
	{
		const ptrdiff_t Offset = Site - Round->Roads.Sites.GetData();
		if (Offset >= 0 && Offset < Round->Roads.Sites.Num()
			&& !Round->Towers.ContainsByPredicate([Site](const ATowerActor* O) { return O && O->Site == Site; }))
			FreeSites.AddUnique(int32(Offset));
	}
	T->Destroy();
}

/** What this tower can become next: a step higher on either side, or merged with another one once both lack at most one step for it. All of that for every tower would take a gigabyte. */
void ATideCrew::AskNext(const Tide::Structure& S)
{
	TArray<FString> Next;
	for (const FString& Skin : FTowerSkin::MeshesOf(TideTowerNames[S.Type])) // they end with their two steps, and there are only a few
		if (const int32 L = Skin.Len(); L > 2 && FMath::Abs(Skin[L - 2] - '0' - S.A) + FMath::Abs(Skin[L - 1] - '0' - S.B) <= 2) Next.Add(Skin);
	const auto Close = [](const Tide::Structure& T) { return T.Star < 0 && T.Merge < 0 && FMath::Max(T.A, T.B) >= Tide::MergeNeeds - 1; };
	TArray<FName> Merged;
	if (Close(S)) for (const Tide::Recipe& R : Tide::Recipes)
	{
		if (R.A != S.Type && R.B != S.Type) continue;
		const int32 Mate = R.A == S.Type ? R.B : R.A;
		for (const Tide::Structure& O : Match->Towers)
			if (O.Id != S.Id && O.Type == Mate && Close(O)) { if (const TOptional<FMergeInfo> M = MergedTowers::Of(TideTowerNames[R.A], TideTowerNames[R.B])) Merged.AddUnique(M->Name); break; }
	}
	if (Merged.Num()) FMergedArt::ArtOf(Merged, Next);
	FRoundArt::Ahead(*Round, Next);
}

void ATideCrew::SetTowers()
{
	const FFrameCost::FScope Cost(FFrameCost::Towers);
	TSet<unsigned> Here;
	// Whoever was merged and no longer is has been undone: that one starts afresh as well.
	for (const Tide::Structure& S : Match->Towers) if (const FTowerShown* Was = Towers.Find(S.Id); !Was || Was->Merge < 0 || S.Merge >= 0) Here.Add(S.Id);
	for (auto It = Towers.CreateIterator(); It; ++It)
	{
		if (Here.Contains(It.Key())) continue;
		FTowerShown& Gone = It.Value();
		if (const AActor* Any = Gone.Car.IsValid() ? Gone.Car.Get() : Gone.Actor.Get()) Round->Effects->Foam(Any->GetActorLocation() + FVector(0, 0, 300), 1.6f);
		Fell(Gone.Actor.Get()); // a merged one before the two inside it
		for (TWeakObjectPtr<ATowerActor>& Half : Gone.Halves) Fell(Half.Get());
		if (Gone.Car.IsValid()) Gone.Car->Destroy();
		It.RemoveCurrent();
	}
	for (const Tide::Structure& S : Match->Towers)
	{
		if (S.Star >= 0 || S.Type < 0 || S.Type >= Tide::Kinds) continue;
		FTowerShown& Shown = Towers.FindOrAdd(S.Id);
		ATowerActor* T = Shown.Actor.Get();
		const FName Name(TideTowerNames[S.Type]);
		const FVector Where = At(S.Pos) + TideUp * FTideMarks::Height();
		if (S.Merge >= 0)
		{
			if (Shown.Merge != S.Merge)
			{
				Fell(T);
				const FVector Beside(0, 900, 0);
				ATowerActor* One = Raise(Name, Where - Beside, S.A, S.B);
				ATowerActor* Two = One ? Raise(FName(TideTowerNames[S.Mate.Type]), Where + Beside, S.Mate.A, S.Mate.B) : nullptr;
				T = One && Two ? MergedTowers::Merge(*Round, *One, *Two, true) : nullptr;
				if (!T) { Fell(One); Fell(Two); Shown.Actor.Reset(); Shown.Halves[0].Reset(); Shown.Halves[1].Reset(); Shown.Merge = -1; continue; }
				Shown.Merge = S.Merge; Shown.Halves[0] = One; Shown.Halves[1] = Two; Shown.Special = S.Special;
				Shown.Actor = T;
				Shown.Stand = Where;
				T->Cooldown = 1.e6f; T->Tags.AddUnique("TideMerged");
			}
		}
		else if (!T)
		{
			T = Raise(Name, Where, S.A, S.B);
			if (!T) continue;
			Round->Effects->Foam(Where + FVector(0, 0, 60), 1.4f);
			Shown.Pop = .6f;
			Shown.Actor = T; Shown.Name = Name; Shown.A = S.A; Shown.B = S.B;
			AskNext(S);
		}
		else if (S.A != Shown.A || S.B != Shown.B)
		{
			Shown.A = S.A; Shown.B = S.B; Shown.Pop = 1.f;
			Grow(*T, Name, S.A, S.B);
			AskNext(S);
			// The higher the step, the bigger the party.
			const int32 Step = FMath::Max(S.A, S.B);
			const FLinearColor Own = FTideMarks::Glow(FTideMarks::Of(S));
			T->Squash = .35f + .05f * Step;
			Round->Effects->Confetti(T->GetActorLocation() + FVector(0, 0, 1500), 10 + Step * 4);
			Round->Effects->Ring(Where + TideUp * 30., 900.f + 200.f * Step, Own, .45f);
			AFxStrips::Play(this, FStrip("Shock_Ring", Where + TideUp * 30., .5f + .1f * Step).Tinted(Own));
			for (int32 i = 0; i < 3 + Step; ++i) AFxStrips::Play(this, FStrip("Twinkle", Where + FVector(FMath::Cos(i * 2.4f) * 420., FMath::Sin(i * 2.4f) * 420., 500. + i * 170.), 2.6f).Later(i * .05f));
			if (Step >= 5) { Beacons.Add({ Where, 0.f, .9f, 500.f, Step >= 6 ? FLinearColor(1.f, .75f, .2f) : Own }); Rumble = FMath::Max(Rumble, .15f * (Step - 3)); }
		}
		if (!T) continue;
		if (S.bLegend != Shown.bLegend)
		{
			Shown.bLegend = S.bLegend; Shown.Pop = 1.f;
			if (S.bLegend) { Round->Effects->Confetti(T->GetActorLocation() + FVector(0, 0, 1800), 60); Beacons.Add({ Where, 0.f, 2.2f, 1100.f, FLinearColor(1.f, .75f, .2f) }); Rumble = FMath::Max(Rumble, .6f); }
		}
		// Its own numbers say what a shot looks like. How far and how often it shoots comes from the match.
		if (S.Merge < 0) T->Reach = T->CachedRangeBase > 0.f ? S.Reach() * Unit / T->CachedRangeBase : 1.f;
		T->Rate = S.Fast * (S.Hurry > 0 ? 2.f : 1.f);
		if (T->ActorHasTag("TidePacked") != S.bPacked) { if (S.bPacked) T->Tags.Add("TidePacked"); else T->Tags.Remove("TidePacked"); Shown.Pop = 1.f; }
		const bool bAsleep = S.Asleep > 0;
		if (bAsleep != Shown.bAsleep)
		{
			Shown.bAsleep = T->bOut = bAsleep;
			T->OutTime = 0.f;
			if (T->Act) T->Act->KnockedOut(bAsleep);
			if (!bAsleep) T->Squash = .3f;
		}
	}
}

/** A driver of the game in their buggy. It turns to whoever they hit and jumps when they do. */
AFxField* ATideCrew::Glitter() const { return Round ? Round->Effects.Get() : nullptr; }
FName ATideCrew::CarOf(int32 Star) { return TideHeroCars[FMath::Clamp(Star, 0, Tide::Heroes - 1)]; }
FName ATideCrew::DriverOf(int32 Star) { return TideHeroNames[FMath::Clamp(Star, 0, Tide::Heroes - 1)]; }

void ATideCrew::SetHero(const Tide::Structure& S, FTowerShown& Shown, float Dt)
{
	FVector Where = At(S.Pos);
	const int32 Who = FMath::Clamp(S.Star, 0, Tide::Heroes - 1);
	const float Big = CarSize * FMath::Lerp(1.f, .73f, Down) * TideCarFit(Who); // smaller for whoever sits in it, as the surfers are
	if (!Shown.Car.IsValid())
	{
		Shown.Car = FShownCar::Make(GetWorld(), TideHeroCars[Who], TideHeroNames[Who], FTransform(FRotator(0, Shown.Yaw, 0), Where, FVector(Big)));
		Round->Effects->Foam(Where + FVector(0, 0, 60), 1.2f);
	}
	AActor* Car = Shown.Car.Get();
	if (!Car) return;
	if (Car->IsHidden() != bHeroAway) Car->SetActorHiddenInGame(bHeroAway);
	if (bHeroAway) { if (ABuggyPawn* Still = static_cast<ABuggyPawn*>(Car)) FShownCar::Roll(*Still, 0.f, 0.f, 0.f, 0.f, 0.f, Dt); Shown.Name = NAME_None; Shown.Pace = 0.f; return; }
	if (S.Kick > Shown.Kick + .001f) Shown.Jump = 1.f;
	Shown.Kick = S.Kick;
	Shown.Jump = FMath::Max(Shown.Jump - Dt * 3.2f, 0.f);
	// Their big moves are a leap with a whole turn.
	Shown.Leap = FMath::Max(Shown.Leap - Dt * 1.1f, 0.f);
	const float Leap = FMath::Sin(Shown.Leap * PI), Spin = 360.f * FMath::SmoothStep(0.f, 1.f, 1.f - Shown.Leap);
	const float Up = (S.Pace < 60.f ? .5f : 0.f) * FMath::Sin(Shown.Jump * PI) + 3.2f * Leap, Asleep = S.Asleep > 0 ? 1.f : 0.f;

	// It lies on the ground as the ground is: uphill the nose is up.
	const Tide::Point Ahead{ std::cos(S.Heading) * 14.f, std::sin(S.Heading) * 14.f }, Right{ -Ahead.Y, Ahead.X };
	const FVector Nose = At(S.Pos + Ahead) - At(S.Pos + Ahead * -1.f), Side = At(S.Pos + Right * .7f) - At(S.Pos + Right * -.7f);
	const FQuat Slope = FRotationMatrix::MakeFromXY(Nose, Side).ToQuat();
	const bool bFirst = Shown.Name.IsNone();
	// Over the edge of a terrace it goes on as it went, and gravity does the rest.
	if (bFirst || Dt <= 0.f) { if (bFirst) { Shown.High = Shown.Ground = Where.Z; } }
	else
	{
		const double Climbs = FMath::Clamp((Where.Z - Shown.Ground) / Dt, -4000., 1900.);
		Shown.Rise -= 3400. * Dt;
		Shown.High += Shown.Rise * Dt;
		if (Shown.High <= Where.Z)
		{
			if (Shown.Aloft > .3f)
			{
				// Down it comes.
				Shown.Dip = 7.f; Rumble = FMath::Max(Rumble, .35f);
				for (int32 i = 0; i < 12; ++i) Round->Effects->Puff(Where + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 30.f), FMath::FRandRange(120.f, 220.f), FLinearColor(.86f, .7f, .47f), .6f, .5f, .05f, FVector(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-500.f, 500.f), 220.f));
			}
			Shown.High = Where.Z; Shown.Rise = Climbs; Shown.Aloft = 0.f;
		}
		else Shown.Aloft = Shown.High > Where.Z + 40. ? Shown.Aloft + Dt : Shown.Aloft;
		Shown.Ground = Where.Z;
	}
	Where.Z = Shown.High;
	Shown.Slope = bFirst ? Slope : FQuat::Slerp(Shown.Slope, Slope, 1.f - FMath::Exp((Shown.Aloft > 0.f ? -2.5f : -11.f) * Dt));
	Shown.Name = "Drives";
	const float Yaw = float(Slope.Rotator().Yaw), Speed = FMath::Abs(S.Pace) * Unit; // cm/s
	const float Slides = FMath::FindDeltaAngleDegrees(FMath::RadiansToDegrees(S.Course), FMath::RadiansToDegrees(S.Heading)) * (S.bWheel ? 1.f : 0.f);
	if (Dt > 0.f)
	{
		const float Turning = FMath::FindDeltaAngleDegrees(Shown.Yaw, Yaw) / Dt, Push = (Speed - Shown.Pace) / Dt;
		Shown.Steer = FMath::FInterpTo(Shown.Steer, FMath::Clamp(Turning * .16f, -32.f, 32.f), Dt, 12.f);
		Shown.Lean = FMath::FInterpTo(Shown.Lean, FMath::Clamp(Turning * Speed * 1.4e-5f, -9.f, 9.f), Dt, 7.f);
		Shown.Dip = FMath::FInterpTo(Shown.Dip, FMath::Clamp(-Push * 5.e-4f, -5.f, 9.f), Dt, 8.f);
		Shown.Pace = Speed; Shown.Yaw = Yaw;
	}
	const FVector Forward = Shown.Slope.GetForwardVector();
	const FQuat Tilt(FRotator(-Shown.Dip * .8f + 10.f * FMath::Min(Up, 1.f), Shown.Leap > 0.f ? Spin : 0.f, Shown.Lean * .6f + Asleep * 6.f));
	Car->SetActorScale3D(FVector(Big));
	Car->SetActorLocationAndRotation(Where + Shown.Slope.GetUpVector() * ((FCarModel::Of(TideHeroCars[Who]).HullHeight + 60.f * Up) * Big + 1.5f * FMath::Sin(float(Clock) * 31.f) * (1.f - Asleep)), Shown.Slope * Tilt);
	if (ABuggyPawn* Rolling = static_cast<ABuggyPawn*>(Car)) FShownCar::Roll(*Rolling, Speed / 100.f / Big, Shown.Steer, Shown.Lean, Shown.Dip * .6f, Asleep > 0.f || Match->Finished() ? 0.f : EngineLoud, Dt);

	// Sand flies up behind it, more in a slide. And a ring shows where it is going.
	AFxField& Fx = *Round->Effects;
	if (Speed > 900.f && Dt > 0.f)
	{
		Shown.Dust += Shown.Aloft > 0.f ? 0.f : Dt * (16.f + FMath::Abs(Shown.Steer) * 1.2f + FMath::Abs(Slides) * 2.f);
		for (; Shown.Dust > 0.f; Shown.Dust -= 1.f)
		{
			const float Left = FMath::FRand() < .5f ? -1.f : 1.f;
			Fx.Puff(Where - Forward * 150.f * Big + Shown.Slope.GetRightVector() * (Left * 85.f * Big) + TideUp * 30., FMath::FRandRange(40.f, 75.f) * Big * FMath::Lerp(1.f, .5f, Down), FMath::Lerp(FLinearColor(.86f, .7f, .47f), FLinearColor(.55f, .34f, .17f), Down), FMath::FRandRange(.45f, .8f), .5f, .05f * (1.f - Down), -Forward * 260.f + TideUp * FMath::FRandRange(140., 330.));
		}
	}
	// The boost burns out of its own pipes, like in a round.
	if (S.bWheel && S.bBoost && S.Fuel > 0.f && Dt > 0.f)
	{
		const FCarModel& Model = FCarModel::Of(TideHeroCars[Who]);
		const FTransform Hull = Car->GetActorTransform();
		for (int32 i = 0; i < Model.JetCount(); ++i)
			ABuggyPawn::Jet(this, Hull.TransformPosition(Model.PipeAt(i)), Hull.GetRotation().RotateVector(Model.FlameWay * Model.PipeSide(i)).GetSafeNormal(), float(Clock) + i * .13f, .25f, Big * Model.FlameSize * 1.6f, 1.5f);
	}
	// Their own colour on the ground under them, so that nobody has to look for a small car among big towers.
	if (HeroGround > 0.f && Down < .5f) Fx.Disc(FVector(Where.X, Where.Y, Shown.Ground) + TideUp * 60., 270.f * Big, TideHeroColors[Who], HeroGround);
	if (S.bDrives) Fx.Disc(At(S.Goto) + TideUp * 25., 210.f + 40.f * FMath::Sin(float(Clock) * 9.f), TideHeroColors[Who], .55f);
}

void ATideCrew::Veil(const FVector* From, float Dt, double Slim)
{
	FVector To = FVector::ZeroVector; float Yaw = 0, Speed = 0;
	const bool bLooks = From && Car(To, Yaw, Speed);
	for (auto& Pair : Towers) for (ATowerActor* T : { Pair.Value.Actor.Get(), Pair.Value.Halves[0].Get(), Pair.Value.Halves[1].Get() })
	{
		if (!T) continue;
		float Want = 1.f;
		if (bLooks)
		{
			// The big ones are as wide as the road and more. Whoever the camera goes right through is gone for that moment.
			const Tide::Structure* Who = Match ? Match->Towers.data() : nullptr;
			const Tide::Structure* const Last = Who ? Who + Match->Towers.size() : nullptr;
			while (Who != Last && Who->Id != Pair.Key) ++Who;
			const bool bBig = Who != Last && (Who->Merge >= 0 || Who->bLegend || FMath::Max(Who->A, Who->B) > 4);
			const double Wide = (bBig ? 1000. : 700.) * Slim;
			const FVector Foot(FVector2D(T->GetActorLocation()), 0), A(FVector2D(*From), 0), B(FVector2D(To), 0);
			if (FVector::Dist(Foot, A) < Wide * 1.35) Want = .03f;
			else if (FMath::PointDistToSegment(Foot, A, FMath::Lerp(B, A, .12)) < Wide) Want = .25f;
		}
		if (FMath::IsNearlyEqual(T->ViewSeen, Want, .004f)) continue;
		T->ShowSeen(FMath::FInterpConstantTo(T->ViewSeen, Want, Dt, Want < .1f ? 9.f : 3.5f));
	}
}

bool ATideCrew::Car(FVector& Out, float& Yaw, float& Speed) const
{
	if (!Match) return false;
	const int H = Match->Hired();
	const FTowerShown* Shown = H < 0 ? nullptr : Towers.Find(Match->Towers[H].Id);
	if (!Shown || !Shown->Car.IsValid()) return false;
	Out = Shown->Car->GetActorLocation(); Yaw = Shown->Yaw; Speed = Shown->Pace;
	return true;
}

void ATideCrew::Fight(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::Weapons);
	ACrowd& Crowd = *Round->Surfers;
	for (const Tide::Structure& S : Match->Towers)
	{
		FTowerShown* Shown = Towers.Find(S.Id);
		ATowerActor* T = Shown ? Shown->Actor.Get() : nullptr;
		if (!T) continue;
		if (S.Merge >= 0)
		{
			// The big trick of a merged tower, whenever the match does it.
			if (S.Special > Shown->Special + 1.f) { Shown->Recoil = 1.f; Shown->Pop = 1.f; }
			if (S.Special > Shown->Special + 1.f && bTowerShots && T->Act) static_cast<FMergedAct*>(T->Act.Get())->Attack();
			Shown->Special = S.Special;
			T->Cooldown = 1.e6f;
			T->Think(Dt);
			continue;
		}
		if (S.bLegend)
		{
			if (S.Special > Shown->Special + 1.f) { Shown->Recoil = Shown->Pop = 1.f; LegendTrick(S, *Shown); }
			Shown->Special = S.Special;
		}
		const bool bFired = S.Kick > Shown->Kick + .001f;
		if (bFired && Shown->Recoil < .4f) Shown->Recoil = 1.f;
		Shown->Kick = S.Kick;
		if (!bTowerShots) continue;
		// Whoever the match has just hit is the one it aims at: closer to the tank and stronger than anybody else for a moment.
		FSurfer* Target = nullptr;
		if (bFired)
		{
			const Tide::Effect* Shot = nullptr;
			for (const Tide::Effect& E : Match->Effects)
				if (E.What == Tide::Cue::Shot && E.Type == S.Type && Tide::Distance(E.From, S.Pos) < 1.f && (!Shot || E.Total - E.Life < Shot->Total - Shot->Life)) Shot = &E;
			if (Shot)
			{
				const FVector To = At(Shot->To);
				float Best = FMath::Square(Unit * 60.f);
				Crowd.Near(FVector2f(float(To.X), float(To.Y)), Unit * 60.f, [&](FSurfer& K) { const float D = float(FVector::DistSquared2D(K.Pos, To)); if (D < Best) { Best = D; Target = &K; } });
			}
		}
		const float Left = Target ? Target->Left : 0.f;
		if (Target) { Target->Left = -1.f; Target->Health = TideUnbeaten * 2.f; }
		const int32 TargetId = Target ? Target->Id : 0;
		T->Cooldown = bFired ? 0.f : 1.e3f;
		T->Think(Dt);
		if (FSurfer* K = TargetId ? Crowd.Find(TargetId) : nullptr) { K->Left = Left; K->Health = TideUnbeaten; }
	}
	Round->MoveWaters(Dt);
	Round->MoveTornadoes(Dt);
	for (ARoundGame::FJet& J : Round->Jets) J.Time += Dt;
	Round->Jets.RemoveAll([](const ARoundGame::FJet& J) { return J.Time > .3f; });
	for (ARoundGame::FSnowRow& S : Round->Snow) S.Time += Dt;
	Round->Snow.RemoveAll([](const ARoundGame::FSnowRow& S) { return S.Time > S.Seconds; });
	Round->Effects->Advance(Dt);
}

// ---------------------------------------------------------------- surfers

void ATideCrew::SetRiders(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::Walk);
	ACrowd& Crowd = *Round->Surfers;
	++Turn;
	const double Now = Crowd.Now;
	for (int32 PackIdx = 0; PackIdx < int32(Match->Pack.size()); ++PackIdx)
	{
		const Tide::Unit& U = Match->Pack[PackIdx];
		const FName Name(TideRiderNames[U.Type]);
		if (Name.IsNone()) continue;
		FRiderShown& R = Riders.FindOrAdd(U.Id);
		R.Seen = Turn;
		const Tide::Trail& Road = Match->Roads[U.Way];
		const float Metres = U.Along * Unit / 100.f;
		if (!R.Id)
		{
			FSurfer& New = Crowd.Spawn(Name, U.Way, Metres, 0.f, 1.f, 1.f);
			R.Size = New.Size;
			New.bWhole = true; // the match sends whoever jumps out of a coat
			R.Id = New.Id; R.Along = U.Along;
		}
		FSurfer* Its = SurferOf(R);
		if (!Its) continue;
		FSurfer& S = *Its;
		// Those who are big already grow less, and so does everybody in a crowd. Otherwise a thick wave is one heap.
		const int32 NearCount = PackIdx < PackNear.Num() ? PackNear[PackIdx] : 1;
		const float Fit = U.Boss() ? 1.f : (U.Is(Tide::Flies) ? KiteSize : U.Is(Tide::Large) ? .62f : 1.f) * FMath::Lerp(1.f, CrowdSize, FMath::Clamp((NearCount - 1) / 5.f, 0.f, 1.f));
		R.Fit = R.bNew ? Fit : FMath::FInterpTo(R.Fit, Fit, Dt, 2.5f);
		// The match took some of his health: he flashes and jumps a little, a lot if it was a lot.
		R.Rested = FMath::Max(R.Rested - Dt, 0.f);
		if (bHitsShow && !R.bNew && U.Health < R.Health - U.Max * .004f && R.Rested <= 0.f)
		{
			// Somebody is always hitting a boss, and white all over they have no face.
			const float Much = FMath::Clamp((R.Health - U.Health) / FMath::Max(U.Max, 1.f) * 3.f, .35f, 1.f);
			S.Flash = FMath::Max(S.Flash, Much * (U.Boss() ? .35f : .6f)); R.Hit = FMath::Max(R.Hit, U.Boss() ? Much * .3f : Much);
			R.Rested = U.Boss() ? .3f : .16f; // or whoever stands in a jet of water is white all the time
			if (Much > .6f && !U.Boss()) AFxStrips::Play(this, FStrip("Spark_Burst", S.Pos + FVector(0, 0, 90.f * S.Size), 1.1f, "Gold"));
			R.Health = U.Health;
		}
		else if (R.bNew || U.Health > R.Health) R.Health = U.Health;
		R.Hit = FMath::Max(R.Hit - Dt * 6.f, 0.f);
		S.Size = R.Size * (U.Boss() ? BossSize * (U.Titan ? 1.3f + .12f * U.Titan : 1.f) * FMath::Lerp(1.f, .8f, Down) : SurferSize * Share()) * R.Fit * (1.f + .22f * R.Hit);

		// A tower may just have thrown him up. He comes down again wherever the match has him by then.
		if (S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held)
		{
			if (R.Hop <= 0.f && S.Mood == ESurferMood::Fly) R.HopSpeed = float(FMath::Max(S.Vel.Z, 300.0)) * 1.4f;
			R.Hop = FMath::Max(R.Hop, 1.f);
		}
		S.Mood = ESurferMood::Walk;
		S.Vel = FVector::ZeroVector;
		// The hero's car has just hit him: up he goes, head over heels.
		if (U.Hit > R.Rammed + .1f && !U.Boss()) { R.Hop = FMath::Max(R.Hop, 1.f); R.HopSpeed = U.Is(Tide::Large) ? 650.f : 1050.f; }
		R.Rammed = U.Hit;
		if (R.Hop > 0.f)
		{
			R.HopSpeed -= 2100.f * Dt;
			R.Hop += R.HopSpeed * Dt;
			if (R.Hop <= 0.f) { R.Hop = 0.f; R.Lying = FMath::Max(R.Lying, .35f); Round->FoamPuff(S.Pos, .5f); }
		}

		const float Moved = U.Along - R.Along;
		if (Dt > 0.f)
		{
			R.Pace = FMath::Lerp(R.Pace, FMath::Max(Moved, 0.f) * Unit / Dt, 1.f - FMath::Exp(-10.f * Dt));
			if (Moved < -90.f * Dt && !U.Boss()) R.Lying = .3f; // pushed back, on the seat of his pants
			else R.Lying = FMath::Max(R.Lying - Dt, 0.f);
		}
		R.Along = U.Along;

		const Tide::Point Ahead = Road.At(FMath::Min(U.Along + 14.f, Road.Length)), Behind = Road.At(FMath::Max(U.Along - 14.f, 0.f));
		const FVector Way = At(Ahead) - At(Behind);
		const float Want = float(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)));
		R.Yaw = R.bNew ? Want : R.Yaw + FMath::FindDeltaAngleDegrees(R.Yaw, Want) * FMath::Min(8.f * Dt, 1.f);
		S.WasYaw = S.Yaw; S.Yaw = R.Yaw;
		const float High = U.Aloft() ? TideKite : 0.f;
		S.Lift = R.bNew ? High : FMath::FInterpTo(S.Lift, High + (High > 0.f ? 50.f * FMath::Sin(float(Now) * 1.3f + S.Look * 20.f) : 0.f), Dt, High > 0.f ? 1.8f : 7.f);
		S.Was = S.Pos;
		// The road is wider than the match uses. Only the picture spreads them out, always the same way for the same surfer.
		const FVector Aside = FVector(-Way.Y, Way.X, 0).GetSafeNormal2D() * (U.Boss() ? 0.f : (float(U.Id * 7 % 11) / 5.f - 1.f) * Spread * Unit * FMath::Clamp((Road.Length - U.Along) / 90.f, 0.f, 1.f));
		S.Pos = At(U.Pos) + Aside + FVector(0, 0, S.Lift + R.Hop);
		S.Tilt = 0.f;
		if (U.bHooked) Hang(U, S);
		if (U.Rides > 0.f)
		{
			// On the roof, one behind the other.
			FVector Roof; float RoofYaw = 0.f, RoofPace = 0.f;
			if (Car(Roof, RoofYaw, RoofPace)) { S.Pos = Roof + TideUp * 250. * CarSize * FMath::Lerp(1.f, .73f, Down) / 2.2 + FRotator(0, RoofYaw, 0).Vector() * (60. * (U.Id % 3) - 60.); S.Yaw = RoofYaw; }
		}
		if (R.bNew) S.Was = S.Pos;
		S.Road = U.Way; S.Along = Metres; S.Left = (Road.Length - U.Along) * Unit / 100.f;
		S.Health = TideUnbeaten;
		S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
		S.MoodTime += Dt;
		S.StopUntil = S.StaggerUntil = S.HoldUntil = S.FlatUntil = 0;
		S.StopRest = S.PushRest = S.StaggerRest = 0; // every hit may show
		S.Burn = 0.f;

		// What the match knows about him.
		S.bUnder = U.Under > 0;
		S.bOurs = false;
		S.WetUntil = U.Wet > 0 ? Now + 1. : 0.;
		S.Slow = U.SlowBy; S.SlowUntil = U.Slow > 0 ? Now + 1. : 0.;
		if (!U.Aloft() && U.Is(Tide::Flies)) S.DownUntil = Now + 1.;
		const bool bIce = U.Held > 0 && Now < S.FrozenUntil;
		if (U.Held <= 0) S.FrozenUntil = 0;
		else if (bIce) S.FrozenUntil = Now + U.Held;

		Aftermath(R, S, Dt);
		const bool bMoves = U.Boss() && BossMove(U, R, S, Dt), bFlinches = Flinches(U, R, S, Dt);
		if (bMoves) {}
		else if (R.Hop > 0.f) Crowd.Play(S, ESurferClip::Spun);
		else if (bIce) { Crowd.Play(S, ESurferClip::Run); S.ClipRate = 0.f; }
		else if (R.Lying > .15f) Crowd.Play(S, ESurferClip::Slide);
		else if (R.Lying > 0.f) Crowd.Play(S, ESurferClip::GetUp, 2.2f);
		else if (bFlinches) {}
		else if (U.Held > 0 && !U.Boss()) Crowd.Play(S, ESurferClip::Dazed);
		else if (!U.Boss() || S.Clip != ESurferClip::Attack)
		{
			// Feet keep hold of the ground at the speed the move is made for, times how big he is.
			const ACrowd::FKind& K = Crowd.Kind(S);
			const float Stride = (K.Stride > 0.f ? K.Stride * 100.f : S.Kind ? S.Info->Speed * 100.f : 400.f) * S.Size;
			Crowd.Play(S, ESurferClip::Run, FMath::Clamp(R.Pace / Stride, .45f, 1.6f));
		}
		R.bNew = false;
	}
	for (auto It = Riders.CreateIterator(); It; ++It)
		if (It.Value().Seen != Turn) { Wipe(It.Value(), It.Key()); It.RemoveCurrent(); }
	Crowd.FillCells();
}

void ATideCrew::Pose(float Share, float Clothes)
{
	if (Round && Round->Surfers) for (FSurfer& S : Round->Surfers->Surfers)
	{
		const ACrowd::FClip& C = Round->Surfers->Kind(S).Clips[int32(S.Clip)];
		S.ClipTime = Share * FMath::Max(C.Count - 1.f, 1.f) / FMath::Max(C.Fps, 1.f);
		S.ClipBlend = 1.f;
		S.Look = Clothes;
		// The nth of the clothes there are here.
		const auto& Looks = Round->Surfers->Kind(S).Looks;
		TArray<int32> Has; for (int32 I = 0; I < Looks.Num(); ++I) if (Looks[I].Pools[0].Mesh) Has.Add(I);
		if (Has.Num()) S.Model = Has[FMath::Min(int32(Clothes * Has.Num()), Has.Num() - 1)];
	}
}

void ATideCrew::Wipe(FRiderShown& R, unsigned Id)
{
	ACrowd& Crowd = *Round->Surfers;
	FSurfer* S = SurferOf(R);
	if (!S) return;
	const Tide::Trail& Road = Match->Roads[FMath::Clamp(S->Road, 0, int32(Match->Roads.size()) - 1)];
	S->bUnder = false;
	if (R.Along >= Road.Length - 12.f)
	{
		// He made it. In he goes.
		Round->News.TankHitFrom = S->Pos;
		Round->Effects->Splash(S->Pos + FVector(0, 0, 200), S->Info->bBoss ? 2.6f : 1.4f);
		Crowd.Leave(*S, .05f);
		return;
	}
	if (!bWipeouts) { Crowd.Leave(*S, .05f); return; }
	// Away from the closest tower that works.
	FDamageFrom From;
	float Best = MAX_flt;
	for (int32 i = 0; i < Round->Towers.Num(); ++i)
		if (const float D = float(FVector::DistSquared2D(Round->Towers[i]->GetActorLocation(), S->Pos)); D < Best) { Best = D; From.Tower = i; }
	const FVector2f Dir = (S->Flat() - Round->SourceOf(From)).GetSafeNormal();
	const FRandomStream Luck(int32(Id) * 7919);
	if (!S->Info->bBoss) S->Kick = FVector(Dir.X * Luck.FRandRange(500.f, 1100.f) + Luck.FRandRange(-250.f, 250.f), Dir.Y * Luck.FRandRange(500.f, 1100.f) + Luck.FRandRange(-250.f, 250.f), Luck.FRandRange(800.f, 1250.f));
	Flavour(*S, R, Dir, Luck);
	// Run over: he flies ahead of the car, and far.
	for (const Tide::Structure& T : Match->Towers)
		if (T.Star >= 0 && FMath::Abs(T.Pace) > 120.f && !S->Info->bBoss)
			if (const FVector Car = At(T.Pos); FVector::DistSquared2D(Car, S->Pos) < FMath::Square(Unit * 85.f))
			{
				const FVector Way = (At(T.Pos + Tide::Point{ std::cos(T.Heading), std::sin(T.Heading) } * 20.f) - Car).GetSafeNormal2D(), Out = (S->Pos - Car).GetSafeNormal2D();
				S->Kick = (Way * 1500.f + Out * 700.f) * (T.Pace / Tide::DriveFast) + FVector(0, 0, Luck.FRandRange(1000.f, 1700.f));
			}
	S->Mood = ESurferMood::Walk;
	S->FrozenUntil = 0;
	Crowd.Beat(*S, From);
}

void ATideCrew::Fall(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::Walk);
	ACrowd& Crowd = *Round->Surfers;
	for (FSurfer& S : Crowd.Surfers) if (S.bDead) { S.Was = S.Pos; S.WasYaw = S.Yaw; S.MoodTime += Dt; S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f); Crowd.MoveFlying(S, Dt); }
	for (int32 i = Crowd.Surfers.Num() - 1; i >= 0; --i)
	{
		if (!Crowd.Surfers[i].bDead || Crowd.Now < Crowd.Surfers[i].GoneAt) continue;
		Round->FoamPuff(Crowd.Surfers[i].Pos, 1.6f);
		Crowd.IdIndex.Remove(Crowd.Surfers[i].Id);
		Crowd.Surfers.RemoveAtSwap(i, EAllowShrinking::No);
		if (i < Crowd.Surfers.Num()) Crowd.IdIndex.Add(Crowd.Surfers[i].Id, i);
	}
	Crowd.Bosses.Reset();
	for (int32 i = 0; i < Crowd.Surfers.Num(); ++i) if (Crowd.Surfers[i].Info->bBoss && !Crowd.Surfers[i].bDead) Crowd.Bosses.Add(i);
	Crowd.Births.Reset();
}

// ---------------------------------------------------------------- what the match reports

namespace
{
	/** The colour of each kind of tower's tricks, and the heroes' after them. */
	const FLinearColor TideTrickColors[Tide::Kinds] = { { .05f, .45f, 1.f }, { .45f, .85f, 1.f }, { .75f, 1.f, .95f }, { .55f, .25f, 1.f }, { 1.f, .2f, .12f }, { .03f, .7f, .75f }, { 1.f, .5f, .06f }, { 1.f, .85f, .3f },
		{ 1.f, .12f, .06f }, { 1.f, .15f, .6f }, { .35f, .08f, .55f }, { 1.f, .35f, .1f }, { .2f, .9f, .35f }, { 1.f, .75f, .1f }, { 1.f, .7f, .1f } };
}

void ATideCrew::End(bool bWon)
{
	const FVector Tank = Round->WaterTank->GetActorLocation();
	if (!bWon) for (const ATankActor* Its : Tanks())
	{
		// The glass goes first, then everything that was in there, and the sea takes it.
		const FVector Tank_ = Its->GetActorLocation();
		Rumble = 1.f;
		Flood = 0.f;
		AFxStrips::Play(this, FStrip("Foam_Pop", Tank_ + TideUp * 700., 6.f));
		Round->Effects->Burst(Tank_ + TideUp * 900., 60, 6.f, FLinearColor(.55f, .85f, 1.f), FLinearColor::White, .3f, 1500.f);
		for (int32 i = 0; i < 16; ++i) Laters.Add({ .1f + i * .11f, [this, Tank_, i]
		{
			const float A = i * 2.4f, Far = 300.f + i * 130.f;
			const FVector Where = Tank_ + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Far;
			Round->Effects->Splash(Where + TideUp * 90., 2.6f, EFxLook::Water, FVector(FMath::Cos(A), FMath::Sin(A), 0) * 900.);
			AFxStrips::Play(this, FStrip("Foam_Pop", Where, 2.4f));
			if (i % 4 == 0) Rumble = FMath::Max(Rumble, .6f);
		} });
	}
	if (!bWon) return;
	for (const ATankActor* Its : Tanks()) Beacons.Add({ Its->GetActorLocation(), 0.f, 3.4f, 1100.f, FLinearColor(1.f, .78f, .25f) });
	static const FLinearColor Colors[] = { { 1.f, .25f, .12f }, { .1f, .8f, .9f }, { 1.f, .75f, .15f }, { 1.f, .35f, .65f }, { .45f, 1.f, .35f } };
	for (int32 i = 0; i < 20; ++i) Laters.Add({ .5f + i * .2f, [this, Tank, i]
	{
		const FLinearColor C = Colors[i % 5];
		const FVector Where = Tank + FVector(FMath::FRandRange(-1500.f, 1500.f), FMath::FRandRange(-4200.f, 3400.f), FMath::FRandRange(1500.f, 3600.f));
		// A rocket goes up, bursts in its colour, and the sparks fall slowly.
		const FVector Foot = Tank + (Where - Tank) * FVector(.35, .35, 0) + TideUp * 300.;
		const FVector Up = (Where - Foot) / .55;
		AFxStrips::Play(this, FStrip("Spark_Spray", Foot, 1.3f, "Gold").Moving(Up).Toward(-Up).Lasting(.55f).AnySize());
		Laters.Add({ .55f, [this, Where, C, i]
		{
			FStrip Big = FStrip("Spark_Burst", Where, 7.5f).Tinted(C).AnySize(); Big.Speed = .65f;
			AFxStrips::Play(this, Big);
			AFxStrips::Play(this, FStrip("Spark_Burst", Where, 4.2f).Tinted(Colors[(i + 2) % 5]).Later(.16f).AnySize());
			for (int32 K = 0; K < 22; ++K)
			{
				// Evenly over a ball
				const float Z = 1.f - (K + .5f) / 11.f, A = K * 2.39996f, R = FMath::Sqrt(FMath::Max(1.f - Z * Z, 0.f));
				FStrip Spark = FStrip("Twinkle", Where, 1.7f).Tinted(K % 3 ? C : Colors[(i + 2) % 5]).Moving(FVector(R * FMath::Cos(A), R * FMath::Sin(A), Z) * 1150., 520.f, 1.1f).AnySize();
				Spark.Speed = .22f + .08f * (K % 4) / 3.f;
				AFxStrips::Play(this, Spark);
			}
			if (i % 4 == 0) Round->Effects->Confetti(Where, 16);
		} });
	} });
	// Whoever drives and every tower jumps for joy.
	for (const Tide::Structure& S : Match->Towers) for (int32 i = 0; i < 6; ++i) Laters.Add({ .5f + i * .55f + float(S.Id % 5) * .08f, [this, Id = S.Id, i, bHero = S.Star >= 0]
	{
		FTowerShown* Shown = Towers.Find(Id);
		if (!Shown) return;
		if (bHero) { Shown->Jump = 1.f; if (i % 3 == 0) Shown->Leap = 1.f; }
		if (ATowerActor* T = Shown->Actor.Get()) T->Squash = FMath::Max(T->Squash, .4f);
	} });
}

void ATideCrew::ShowCues(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::Effects);
	if (Dt <= 0.f) return;
	for (int32 i = Laters.Num() - 1; i >= 0; --i) if ((Laters[i].Wait -= Dt) <= 0.f) { const TFunction<void()> Do = MoveTemp(Laters[i].Do); Laters.RemoveAt(i); Do(); }
	Rumble = FMath::Max(Rumble - Dt * 1.6f, 0.f);
	AFxField& Fx = *Round->Effects;
	if (Match->Time == Heard) return; // the game is over, and only the picture goes on
	Heard = Match->Time;
	const auto WhoseAt = [this](const Tide::Point& P) -> const Tide::Structure* { for (const Tide::Structure& S : Match->Towers) if (Tide::Distance(S.Pos, P) < (S.Star >= 0 ? 45.f : 1.f)) return &S; return nullptr; };
	// The legend that does its big trick in this very picture, if that is what this comes from.
	const auto LegendBehind = [this](const Tide::Effect& E) -> const Tide::Structure*
	{
		if (E.Type < 0 || E.Type >= Tide::Kinds || !(Match->Legends >> E.Type & 1)) return nullptr;
		for (const Tide::Structure& S : Match->Towers) if (S.bLegend && S.Type == E.Type) { const FTowerShown* Shown = Towers.Find(S.Id); return Shown && Shown->TrickFrame == GFrameCounter ? &S : nullptr; }
		return nullptr;
	};
	for (const Tide::Effect& E : Match->Effects)
	{
		// Whatever began in this very picture still has nearly all of its life.
		if (E.Total - E.Life >= Dt - .001f) continue;
		if (const Tide::Structure* By = E.What == Tide::Cue::Shot || E.What == Tide::Cue::Blast || E.What == Tide::Cue::Horn ? LegendBehind(E) : nullptr; By && LegendCue(E, *By, Towers[By->Id])) continue;
		switch (E.What)
		{
		case Tide::Cue::Pop:
		{
			if (!bPopsShow || E.Type < 0 || E.Type >= Tide::Riders) break;
			const Tide::Visitor& V = Tide::Visitors[E.Type];
			const bool bBoss = V.Is(Tide::Chief), bLarge = V.Is(Tide::Large), bFlew = V.Is(Tide::Flies) && !bBoss;
			const FVector Where = At(E.To) + TideUp * (bFlew ? TideKite : 260.);
			AFxStrips::Play(this, FStrip("Foam_Pop", Where - TideUp * 200., bLarge ? 1.5f : 1.f));
			AFxStrips::Play(this, FStrip("Spark_Burst", Where, bLarge ? 1.7f : 1.2f, "Gold"));
			// At the wheel they would fly right into the picture.
			const int32 Stars = bBoss ? 12 : Down > .5f ? 0 : bLarge ? 3 : 1;
			for (int32 i = 0; i < Stars; ++i)
			{
				FToss T;
				T.From = Where;
				T.To = Where + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), bFlew ? -200.f : 100.f) * (bBoss ? 5.f : 1.f);
				T.Flight = FMath::FRandRange(.5f, .7f) * (bBoss ? 1.7f : 1.f); T.High = bBoss ? 1500.f : 620.f; T.Size = bBoss ? 5.f : bLarge ? 4.f : 3.2f; T.Star = bBoss || bLarge ? 2 : 1; T.Lands = "Twinkle"; T.Landing = 2.f;
				Tosses.Add(T);
			}
			if (!bBoss) break;
			Rumble = 1.f;
			Beacons.Add({ Where, 0.f, 1.4f, 900.f, FLinearColor(1.f, .75f, .2f) });
			for (int32 i = 0; i < 6; ++i) Laters.Add({ i * .16f, [this, Where, i]
			{
				const float A = i * 2.4f;
				StripFx::Explode(this, Where + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (i ? 520. : 0.), i ? 1.1f : 2.f);
				Round->Effects->Confetti(Where + TideUp * 500., 26);
			} });
			break;
		}
		case Tide::Cue::Shot:
			if (E.Type >= 0 && E.Type < Tide::Kinds) Trace(E);
			if (const Tide::Structure* By = bTowerShots && E.Type == Tide::Kinds ? WhoseAt(E.From) : nullptr; By && By->Star >= 0) ShowHeroShot(E, *By);
			// Lightning from the sky, out of nobody's coil.
			else if (bTricksShow && E.Type == Tide::Zap && !WhoseAt(E.From) && FMath::Abs(E.From.X - E.To.X) < 1.f) StripFx::Strike(this, At(E.To), .75f);
			break;
		case Tide::Cue::Blast: case Tide::Cue::Horn: if (bTricksShow) ShowTrick(E, WhoseAt(E.From)); break;
		case Tide::Cue::Merge:
			if (!bTricksShow) break;
			if (E.Total < .6f)
			{
				// The big trick of a merged tower: its color lights up the sky and runs out over the road as far as it works.
				const FLinearColor C = FTideMarks::Merged[FMath::Clamp(E.Type, 0, Tide::Merges - 1)];
				Beacons.Add({ At(E.From), 0.f, 1.1f, 700.f, C });
				MergeTrick(E);
				AFxStrips::Play(this, FStrip("Shock_Ring", At(E.To) + TideUp * 30., 1.5f).Tinted(C));
				for (int32 i = 0; i < 3; ++i) Laters.Add({ i * .13f, [this, C, Where = At(E.To), Far = FMath::Min(E.Size, 240.f) * Unit, i] { Round->Effects->Ring(Where + TideUp * 40., Far * (1.f - i * .2f), C, .6f); } });
				Rumble = FMath::Max(Rumble, .45f);
				break;
			}
			Beacons.Add({ At(E.To), 0.f, 1.2f, 700.f, FLinearColor(1.f, .8f, .3f) });
			Fx.Confetti(At(E.To) + TideUp * 1500., 40);
			AFxStrips::Play(this, FStrip("Shock_Ring", At(E.To) + TideUp * 30., 1.1f, "Gold"));
			break;
		case Tide::Cue::Build:
			AFxStrips::Play(this, FStrip("Twinkle", At(E.To) + TideUp * 1500., 3.f));
			if (E.Total > .5f) Beacons.Add({ At(E.To), 0.f, .7f, 300.f, FLinearColor(1.f, .85f, .35f) }); // a hero learned something
			break;
		case Tide::Cue::Warn:
			if (!bBossMoves) for (TPair<unsigned, FRiderShown>& R : Riders) if (FSurfer* S = SurferOf(R.Value); S && S->Info->bBoss && FVector::Dist2D(S->Pos, At(E.From)) < 500.f) Round->Surfers->Play(*S, ESurferClip::Attack, .7f, true);
			break;
		case Tide::Cue::Land:
			if (E.Size <= 0.f) break;
			Rumble = FMath::Max(Rumble, .8f);
			StripFx::Explode(this, At(E.To) + TideUp * 60., 1.2f);
			Fx.Ring(At(E.To) + TideUp * 40., E.Size * Unit, FLinearColor(1.f, .15f, .03f), .6f);
			Fx.Foam(At(E.To) + TideUp * 80., 2.f);
			break;
		case Tide::Cue::Broke:
			Rumble = FMath::Max(Rumble, .6f);
			AFxStrips::Play(this, FStrip("Shock_Ring", At(E.To) + TideUp * 300., 1.8f, "Gold"));
			AFxStrips::Play(this, FStrip("Spark_Burst", At(E.To) + TideUp * 900., 3.2f, "Gold"));
			Fx.Confetti(At(E.To) + TideUp * 900., 40);
			break;
		case Tide::Cue::Freed:
			Fx.Burst(At(E.To) + TideUp * 400., 34, 2.6f, FLinearColor(.34f, .11f, .035f), FLinearColor(.9f, .5f, .08f));
			Fx.Confetti(At(E.To) + TideUp * 900., 26);
			break;
		case Tide::Cue::Hook: if (FTideSound::Ears) FTideSound::Ears->Play("GnormanTooSmall"); break;
		case Tide::Cue::Splash:
			Fx.Splash(At(E.To) + TideUp * 60., 6.f); Fx.Foam(At(E.To) + TideUp * 60., 4.f);
			Rumble = FMath::Max(Rumble, .6f);
			break;
		case Tide::Cue::Board:
			AFxStrips::Play(this, FStrip("Spark_Burst", At(E.To) + TideUp * 300., 1.6f, "Red"));
			if (E.Type == Tide::Hunter) Rumble = FMath::Max(Rumble, .5f);
			break;
		case Tide::Cue::Cheered:
			Beacons.Add({ At(E.To), 0.f, 1.f, 500.f, FLinearColor(.05f, .8f, .8f) });
			Fx.Confetti(At(E.To) + TideUp * 500., 20 + 10 * E.Type);
			break;
		case Tide::Cue::Leak:
			Rumble = FMath::Max(Rumble, .35f);
			// The more lives it takes, the more water leaves the tank.
			if (bDanger)
			{
				const float Much = FMath::Clamp(E.Size / 10.f, .1f, 1.f);
				FVector Closest = At(E.To); double Far = 1.e30;
				for (const ATankActor* Its : Tanks()) if (const double D = FVector::DistSquared2D(Its->GetActorLocation(), At(E.To)); D < Far) { Far = D; Closest = Its->GetActorLocation(); }
				Round->Effects->Splash(Closest + TideUp * (2200. * TankSize), 1.3f + 2.4f * Much);
				Round->Effects->Ring(Closest + TideUp * 50., 1500.f + 1800.f * Much, FLinearColor(1.f, .08f, .03f), .5f);
			}
			break;
		case Tide::Cue::Parcel: Laters.Add({ .95f, [this, Where = At(E.To)] { Round->Effects->Burst(Where + TideUp * 60., 26, 1.4f, FLinearColor(.95f, .8f, .5f), FLinearColor::White); Rumble = FMath::Max(Rumble, .3f); } }); break;
		case Tide::Cue::Opened:
			if (E.Type < 0 && Match->Race.bTowed) break; // a race gate bursts by itself, and a pillar of light would hide the real car behind it
			Beacons.Add({ At(E.To), 0.f, 1.f, 500.f, FLinearColor(1.f, .8f, .3f) });
			Fx.Confetti(At(E.To) + TideUp * 500., 34);
			AFxStrips::Play(this, FStrip("Spark_Burst", At(E.To) + TideUp * 300., 1.8f, "Gold"));
			for (int32 i = 0; i < 7; ++i)
			{
				FToss T;
				T.From = At(E.To) + TideUp * 250.; T.To = T.From + FVector(FMath::FRandRange(-900.f, 900.f), FMath::FRandRange(-900.f, 900.f), 0.);
				T.Flight = FMath::FRandRange(.5f, .8f); T.High = 1100.f; T.Size = 3.4f; T.Star = 2; T.Lands = "Twinkle"; T.Landing = 2.f;
				Tosses.Add(T);
			}
			break;
		case Tide::Cue::Ram:
		{
			if (E.Type < 0) { Rumble = FMath::Max(Rumble, .45f * E.Size); Fx.Burst(At(E.To) + TideUp * 120., 8, 1.f, FLinearColor(.95f, .8f, .5f), FLinearColor::White); break; }
			const FVector Hit = At(E.To) + TideUp * 140.;
			AFxStrips::Play(this, FStrip("Spark_Burst", Hit, .9f + .8f * E.Size, "Gold"));
			if (E.Size > .5f) AFxStrips::Play(this, FStrip("Foam_Pop", At(E.To), .9f));
			Fx.Burst(Hit, 5, .8f, FLinearColor(.95f, .8f, .5f), FLinearColor::White);
			Rumble = FMath::Max(Rumble, Tide::Visitors[FMath::Clamp(E.Type, 0, Tide::Riders - 1)].Is(Tide::Chief) ? .7f : .16f + .14f * E.Size);
			break;
		}
		default: break;
		}
	}
}

/** What a driver throws. The match only says where it lands. */
void ATideCrew::ShowHeroShot(const Tide::Effect& E, const Tide::Structure& Hero)
{
	const FVector From = At(E.From) + TideUp * 420., To = At(E.To) + TideUp * 200.;
	FToss T;
	T.From = From; T.To = To; T.Flight = .24f; T.High = 350.f;
	switch (Hero.Role)
	{
	case 0: T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.9f, .05f, .06f); T.Size = .55f; T.Lands = "Boom"; T.Landing = .55f; break;
	case 1: T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.22f, .09f, .03f); T.Size = .4f; T.High = 700.f; T.Lands = "Spark_Burst"; T.Landing = 1.f; break;
	case 2: T.Strip = "Foam_Pop"; T.Size = .3f; T.High = 520.f; T.Lands = "Foam_Pop"; T.Landing = .6f; break;
	case 3: T.Strip = "Bubble"; T.Size = 2.2f; T.High = 260.f; T.Lands = "Water_Splash"; T.Landing = 1.1f; break;
	case 4: T.Strip = "Spark_Burst"; T.Paint = "Red"; T.Size = .8f; T.High = 80.f; T.Flight = .14f; T.Lands = "Spark_Burst"; T.Landing = Hero.Shots % 6 == 0 ? 2.4f : 1.1f; break;
	case 5: T.Strip = "Slush_Bits"; T.Paint = "Snow"; T.Size = 2.5f; T.High = 60.f; T.Lands = "Slush_Splat"; T.Landing = 1.2f; break;
	case 6: T.Strip = "Smoke_Puff"; T.Paint = "DarkSmoke"; T.Size = .6f; T.High = 120.f; T.Lands = "Shock_Ring"; T.Landing = .35f; break;
	default: T.Strip = "Shock_Ball"; T.Size = .7f; T.High = 500.f; T.Lands = "Shock_Ring"; T.Landing = .4f; break;
	}
	// What a hero has learned makes the throw bigger, and it lands harder.
	int32 Learned = 0;
	for (const int One : Hero.Talent) Learned += One >= 0;
	const float More = 1.f + .22f * Learned;
	T.Size *= More; T.Landing *= More;
	// Those who throw something that exists throw that very thing.
	struct FThrown { const TCHAR *Piece, *Clip, *Then; float Tall, High, Tumble, Stay; };
	static const FThrown Thrown[] = {
		{ TEXT("Shot_BigPhony"), TEXT("Shot_Fly"), nullptr, 420.f, 600.f, 540.f, 0.f },
		{ TEXT("Coconut_Bomb"), TEXT("Still"), nullptr, 380.f, 900.f, 620.f, 0.f },
		{ TEXT("Gull"), TEXT("Gull_Dive"), TEXT("Gull_Snatch"), 420.f, 500.f, 0.f, .5f },
		{ TEXT("Bubble"), TEXT("Bubble_Float"), TEXT("Bubble_Pop"), 560.f, 450.f, 0.f, .45f },
		{ nullptr, nullptr, nullptr, 0.f, 0.f, 0.f, 0.f },
		{ TEXT("Shot_BrainFreeze"), TEXT("Shot_Fly"), nullptr, 420.f, 150.f, 0.f, 0.f },
	};
	if (const FThrown* Its = Hero.Role >= 0 && Hero.Role < int32(UE_ARRAY_COUNT(Thrown)) && Thrown[Hero.Role].Piece ? &Thrown[Hero.Role] : nullptr)
	{
		FTidePlay P;
		P.Piece = Its->Piece; P.Clip = Its->Clip; if (Its->Then) P.Then = Its->Then;
		P.From = From; P.To = To; P.Tall = Its->Tall * More; P.Flight = T.Flight * 1.25f; P.High = Its->High; P.Stay = Its->Stay; P.Tumble = Its->Tumble;
		P.Lands = [this, Strip = T.Lands, Size = T.Landing](const FVector& V) { AFxStrips::Play(this, FStrip(Strip, V, Size)); };
		Plays.Add(MoveTemp(P));
		return;
	}
	Tosses.Add(T);
}

/** An ability, or a boss who does what they're known for. */
void ATideCrew::ShowTrick(const Tide::Effect& E, const Tide::Structure* By)
{
	AFxField& Fx = *Round->Effects;
	const FVector Where = At(E.To), From = At(E.From);
	const bool bHero = E.Type == Tide::Kinds && By && By->Star >= 0;
	if (E.What == Tide::Cue::Horn)
	{
		if (E.Size <= 0.f || !By)
		{
			// A boss.
			if (E.Type < Tide::Van || E.Type >= Tide::Riders) return;
			Rumble = FMath::Max(Rumble, .5f);
			AFxStrips::Play(this, FStrip("Shock_Ring", Where + TideUp * 30., 1.1f, "Red"));
			Fx.Foam(Where + TideUp * 100., 1.6f);
			if (!bBossMoves) for (TPair<unsigned, FRiderShown>& R : Riders) if (FSurfer* S = SurferOf(R.Value); S && S->Info->bBoss && FVector::Dist2D(S->Pos, Where) < 400.f) Round->Surfers->Play(*S, ESurferClip::Attack, 1.f, true);
			return;
		}
		// Somebody uses an ability: light from above, and a ring that runs out as far as it works.
		const FLinearColor C = bHero ? TideHeroColors[By->Star] : TideTrickColors[FMath::Clamp(E.Type, 0, Tide::Kinds - 1)];
		Beacons.Add({ Where, 0.f, bHero ? 1.5f : 1.f, bHero ? 800.f : 550.f, C });
		Fx.Ring(Where + TideUp * 40., FMath::Min(E.Size, 620.f) * Unit, C, .7f);
		AFxStrips::Play(this, FStrip("Shock_Ring", Where + TideUp * 30., bHero ? 1.2f : .9f).Tinted(C));
		Rumble = FMath::Max(Rumble, bHero ? .5f : .3f);
		if (bHero) Fx.Confetti(Where + TideUp * 700., 30);
		if (FTowerShown* Shown = Towers.Find(By->Id)) { Shown->Jump = 1.f; Shown->Leap = 1.f; if (ATowerActor* T = Shown->Actor.Get()) T->Squash = FMath::Max(T->Squash, .35f); }
		return;
	}
	const float Wide = E.Size * Unit;
	switch (E.Type)
	{
	case Tide::Ice:
		AFxStrips::Play(this, FStrip("Slush_Splat", Where, 1.8f, "Ice"));
		Fx.Splash(Where + TideUp * 80., 2.2f, EFxLook::Ice); Fx.Ring(Where + TideUp * 40., Wide, FLinearColor(.6f, .92f, 1.f), .4f);
		break;
	case Tide::Zap: StripFx::Strike(this, Where, 1.2f); Rumble = FMath::Max(Rumble, .5f); break;
	case Tide::Decoy: case Tide::Ramp:
	{
		// It's thrown from the tower and goes off where it lands.
		const float Later = E.Type == Tide::Ramp ? FMath::FRandRange(0.f, .7f) : 0.f;
		Laters.Add({ Later, [this, From, Where, bBig = E.Type == Tide::Decoy]
		{
			FToss T; T.From = From + TideUp * 900.; T.To = Where + TideUp * 100.; T.Flight = .45f; T.High = 1600.f; T.Strip = "Smoke_Puff"; T.Color = FLinearColor(.22f, .09f, .03f); T.Size = bBig ? .8f : .5f; T.Lands = "Boom"; T.Landing = bBig ? 1.6f : .95f;
			Tosses.Add(T);
		} });
		break;
	}
	case Tide::Whirlpool:
		for (int32 i = 0; i < 9; ++i) { const float A = i * .7f; AFxStrips::Play(this, FStrip("Water_Splash", Where + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Wide * .6, 1.4f).Later(i * .07f)); }
		break;
	// What only legends throw there.
	case Tide::Guard:
		for (int32 i = 0; i < 7; ++i) { const float A = i * .9f; AFxStrips::Play(this, FStrip("Water_Splash", Where + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Wide * (i ? .45 : 0.), i ? 1.3f : 2.6f).Later(i * .05f)); }
		Fx.Ring(Where + TideUp * 40., Wide, FLinearColor(1.f, .3f, .05f), .5f); Rumble = FMath::Max(Rumble, .4f);
		break;
	case Tide::Volume:
		for (int32 i = 0; i < 4; ++i) Laters.Add({ i * .12f, [this, Where, Wide, i] { Round->Effects->Ring(Where + TideUp * 60., Wide * (1.f - i * .15f), i % 2 ? FLinearColor(.1f, .7f, 1.f) : FLinearColor(1.f, .05f, .8f), .55f); } });
		Rumble = FMath::Max(Rumble, .5f);
		break;
	case Tide::Urchin: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 2.4f, "Red")); Fx.Burst(Where + TideUp * 150., 12, 1.2f, FLinearColor(.12f, .02f, .2f), FLinearColor(.5f, .1f, .7f)); break;
	case Tide::Bank: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 2.6f, "Gold")); StripFx::Burn(this, Where, 1.4f, 1.2f); break;
	case Tide::Crab: AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 1.8f, "Red")); break;
	case Tide::Kinds:
		if (!bHero) // the numbers a hero's trick picks out
		{
			const Tide::Structure* Hero = nullptr;
			for (const Tide::Structure& S : Match->Towers) if (S.Star >= 0) Hero = &S;
			if (Hero && Hero->Role == 3) AFxStrips::Play(this, FStrip("Bubble", Where + TideUp * 260., 3.f).Lasting(1.6f).AnySize());
			else { AFxStrips::Play(this, FStrip("Spark_Burst", Where + TideUp * 200., 3.f, "Red")); Rumble = FMath::Max(Rumble, .4f); }
		}
		break;
	default: break;
	}
}

void ATideCrew::DrawCues(float Dt)
{
	AFxField& Fx = *Round->Effects;
	constexpr float Drains = 3.8f;
	if (Flood >= 0.f && (Flood += Dt) < Drains)
	{
		// Everything that was in the tank runs down the island.
		const FVector Tank = Round->WaterTank->GetActorLocation();
		const float Fades = FMath::Clamp((Drains - Flood) * 1.2f, 0.f, 1.f);
		// First a closed ring of waves around it
		const float Far = 450.f + 1500.f * (1.f - FMath::Exp(-1.6f * Flood)), Big = 1.3f + .4f * Flood;
		const float Rise = FMath::Clamp(FMath::Min(Flood * 5.f, (1.9f - Flood) * 1.6f), 0.f, 1.f);
		const auto Ground = [&](const FVector& Where)
		{
			const Tide::Point End = Match->Road.Nodes.back(), P{ End.X + float(Where.Y - Tank.Y) / Unit, End.Y - float(Where.X - Tank.X) / Unit };
			return Tide::Inland(Match->Map, P) > 0 ? At(P).Z : 0.;
		};
		if (const int32 Many = FMath::Clamp(FMath::CeilToInt(UE_TWO_PI * Far / (430.f * Big)), 6, 24); Rise > 0.f)
			for (const ATankActor* Its : Tanks()) for (int32 i = 0; i < Many; ++i)
			{
				FFxWave W;
				W.Yaw = i * 360.f / Many; W.At = Its->GetActorLocation() + FRotator(0, W.Yaw, 0).Vector() * Far; W.At.Z = Ground(W.At);
				W.Size = Big; W.Rise = Rise;
				Fx.Wave(W);
			}
		// Then the road is a river: wave behind wave down to the beach, and the water behind them covers the ground.
		for (const Tide::Trail& Road : Match->Roads)
		{
			const float Front = 460.f * Flood;
			for (float Back = FMath::CeilToFloat((Front - 460.f * Dt) / 26.f) * 26.f; Back < Front && Back < Road.Length; Back += 26.f)
			{
				const Tide::Point P = Road.At(Road.Length - Back);
				AFxStrips::Play(this, FStrip("Puddle", At(P) + TideUp * 14., 4.2f).Tinted(FLinearColor(.06f, .4f, .8f)).Faster(.3f).AnySize());
				if (int32(Back / 26.f) % 4 == 0) AFxStrips::Play(this, FStrip("Foam_Pop", At(P) + TideUp * 40., 1.8f));
			}
			for (int32 Row = 0; Row < 16; ++Row)
			{
				const float Back = Front - Row * 62.f;
				if (Back < 30.f || Back > Road.Length - 12.f) continue;
				const Tide::Point P = Road.At(Road.Length - Back), Q = Road.At(Road.Length - Back - 10.f);
				const FVector A = At(P), B = At(Q);
				FFxWave W;
				W.At = A; W.Yaw = float((B - A).Rotation().Yaw); W.Size = Row ? 1.15f : 1.7f; W.Rise = Fades * (Row ? .75f : 1.f);
				Fx.Wave(W);
				if (!Row && FMath::FRand() < Dt * 14.f) Fx.Splash(A + TideUp * 120., 1.8f, EFxLook::Water, (B - A).GetSafeNormal() * 700.);
			}
		}
	}
	else if (Flood >= Drains) Flood = -1.f;
	for (int32 i = Tosses.Num() - 1; i >= 0; --i)
	{
		FToss& T = Tosses[i];
		T.Time += Dt;
		if (T.Time >= T.Flight)
		{
			if (!T.Lands.IsNone()) AFxStrips::Play(this, FStrip(T.Lands, T.To, T.Landing));
			Tosses.RemoveAtSwap(i, EAllowShrinking::No);
			continue;
		}
		const float A = T.Time / T.Flight;
		const FVector Where = FMath::Lerp(T.From, T.To, double(A)) + TideUp * (T.High * 4.f * A * (1.f - A));
		if (T.Star) { Fx.Star(Where, float(Clock) * 400.f + i * 40.f, T.Size * FMath::Min(A * 5.f, 1.f), T.Star > 1); continue; }
		FStrip S(T.Strip, Where, T.Size, T.Paint);
		S.Look = 0; S.bAnySize = true; S.Way = T.To - T.From;
		if (T.Color.IsSet()) S.Tinted(*T.Color);
		AFxStrips::Hold(this, S, FMath::Min(T.Time, .12f));
	}
	for (int32 i = Beacons.Num() - 1; i >= 0; --i)
	{
		FBeacon& B = Beacons[i];
		B.Time += Dt;
		if (B.Time >= B.Lasts) { Beacons.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const float A = B.Time / B.Lasts, On = FMath::Min(A * 8.f, 1.f) * (1.f - A);
		// Out of a tower's head, never through the tower: in the light nobody can tell which one it is.
		FVector Foot = B.At;
		for (const TPair<unsigned, FTowerShown>& T : Towers) if (const ATowerActor* Its = T.Value.Actor.Get(); Its && FVector::DistSquared2D(T.Value.Merge >= 0 ? T.Value.Stand : Its->GetActorLocation(), B.At) < 200. * 200.) Foot.Z = FMath::Clamp(Its->VisibleTopZ(), B.At.Z + 800., B.At.Z + 3600.) + (T.Value.bLegend ? 1300. : 250.);
		Fx.LightBeam(Foot, B.At + TideUp * 6500., B.Wide * (.5f + .5f * On) / FMath::Max(ShowSize, .1f), B.Color, 2.5f * On, .55f * On);
	}
	// Towers in a hurry, and the boss, so that nobody loses sight of them.
	for (const Tide::Structure& S : Match->Towers) if (bTricksShow && S.Hurry > 0) Fx.Disc(At(S.Pos) + TideUp * 25., 480.f + 60.f * FMath::Sin(float(Clock) * 12.f), FLinearColor(1.f, .65f, .08f), .55f * FMath::Min(S.Hurry, 1.f));
	for (const Tide::Unit& U : Match->Pack) if (bTricksShow && U.Boss() && U.Under <= 0) Fx.Disc(At(U.Pos) + TideUp * 20., 620.f + 50.f * FMath::Sin(float(Clock) * 5.f), FLinearColor(1.f, .1f, .04f), .4f);
}

// ---------------------------------------------------------------- every picture

void ATideCrew::Show(float Dt)
{
	if (!Match || !Round) return;
	AFxStrips::Bigger = UPuffField::Bigger = ShowSize * Share();
	SetTowers();
	if (Match->Life != Life)
	{
		Life = Match->Life; // the board plays the sound
	}
	FGlare::StageSpot = FMath::Lerp(1.f, .5f, Down);
	float Winds = 0.f;
	if (bHush && !bEnded) for (const Tide::Unit& U : Match->Pack) if (U.Plan && U.Boss() && U.Health > 0) Winds = 1.f;
	Hush = FMath::FInterpTo(Hush, Winds, Dt, Winds > Hush ? 8.f : 2.5f);
	for (int32 I = 0; I < Tanks().Num(); ++I)
	{
		const float Now = Match->Filled(I);
		if (Now < TankWas[I] - .001f) TankHits[I] = TankHits[I] < 0 ? 1. : TankHits[I] + 1.;
		TankWas[I] = Now;
		Mind(I); Tanks()[I]->SetLook(Round->TankLook());
	}
	// How many walk close to each of them, on foot and in the air apart. The pack does not change across substeps.
	const int32 PackCount = int32(Match->Pack.size());
	PackNear.Reset();
	PackNear.SetNumUninitialized(PackCount);
	for (int32 i = 0; i < PackCount; ++i)
	{
		const Tide::Unit& U = Match->Pack[i];
		int32 N = 0;
		for (int32 j = 0; j < PackCount; ++j)
		{
			const Tide::Unit& O = Match->Pack[j];
			N += O.Way == U.Way && O.Aloft() == U.Aloft() && FMath::Abs(O.Along - U.Along) < 36.f;
		}
		PackNear[i] = N;
	}
	if (Dt > 0.f && Match->Time != Heard) for (const Tide::Effect& E : Match->Effects) if (E.Total - E.Life < Dt - .001f) Feel(E);
	// At three times the speed one picture is a long time for something that flies.
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dt * 60.f - .01f), 1, 12);
	for (int32 i = 0; i < Steps; ++i)
	{
		const float Part = Dt / Steps;
		Round->Surfers->PassTime(Part);
		SetRiders(Part);
		if (Part > 0.f) { Fight(Part); Fall(Part); }
	}
	// The towers have pushed them around in the meantime. Only the match may do that.
	SetRiders(0.f);
	Clock += Dt;
	if (Match->Finished() != bEnded) { bEnded = !bEnded; if (bEnded && Dt > 0.f) End(Match->State == Tide::Phase::Won); }
	ShowCues(Dt);
	for (const Tide::Structure& S : Match->Towers) if (S.Star >= 0) SetHero(S, Towers.FindOrAdd(S.Id), Dt);
	Draw(Dt);
}

void ATideCrew::Ghost(int32 Tool, Tide::Point Where, bool bGood)
{
	if (!Round || !Match) return;
	if (Tool != GhostTool)
	{
		GhostTool = Tool;
		if (Ghostly) Ghostly->Destroy();
		Ghostly = nullptr;
		if (Tool < 0 || Tool >= Tide::Kinds + Tide::Heroes) return;
		const FVector Here = At(Where);
		if (Tool < Tide::Kinds)
		{
			GhostSite = FTowerSite(); GhostSite.Where = Here; GhostSite.Yaw = TideFacing; GhostSite.bAdded = true;
			ATowerActor* T = GetWorld()->SpawnActor<ATowerActor>(Here, FRotator(0, TideFacing, 0));
			if (T) { T->Build(Round, FName(TideTowerNames[Tool]), &GhostSite, INDEX_NONE); Ghostly = T; }
		}
		else Ghostly = FShownCar::Make(GetWorld(), TideHeroCars[Tool - Tide::Kinds], TideHeroNames[Tool - Tide::Kinds], FTransform(FRotator(0, 180, 0), Here, FVector(CarSize * TideCarFit(Tool - Tide::Kinds))));
		bGhostGood = !bGood;
	}
	if (!Ghostly) return;
	const FVector Here = At(Where);
	ATowerActor* T = Cast<ATowerActor>(Ghostly);
	if (T) T->MoveTo(FTransform(FRotator(0, TideFacing, 0), Here));
	else Ghostly->SetActorLocation(Here + FVector(0, 0, FCarModel::Of(TideHeroCars[Tool - Tide::Kinds]).HullHeight * CarSize * TideCarFit(Tool - Tide::Kinds)));
	if (bGood == bGhostGood) return;
	bGhostGood = bGood;
	if (T) { T->SetGhost(true, bGood); return; }
	UMaterialInterface* Tint = LoadObject<UMaterialInterface>(nullptr, bGood ? TEXT("/Game/Art/Materials/MI_GhostYes.MI_GhostYes") : TEXT("/Game/Art/Materials/MI_GhostNo.MI_GhostNo"));
	TInlineComponentArray<UMeshComponent*> Parts(Ghostly);
	for (UMeshComponent* Part : Parts) { Part->SetOverlayMaterial(Tint); Part->SetCastShadow(false); }
}

/** The stage under every tower, with what its upgrades have earned it. */
void ATideCrew::DrawStages(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::TowerParts);
	Marks.bFromTheCar = Down > .5f;
	Marks.bLegendHeads = bLegendShow;
	TalentsLanded = 0;
	TalentFaces.Reset();
	Marks.Begin();
	{
		int32 Many = 0;
		for (const Tide::Structure& S : Match->Towers) Many += S.Star < 0;
		Marks.Count(Many, Dt);
	}
	for (const Tide::Structure& S : Match->Towers)
	{
		FTowerShown* Shown = S.Star < 0 ? Towers.Find(S.Id) : nullptr;
		ATowerActor* T = Shown ? Shown->Actor.Get() : nullptr;
		if (S.Star >= 0) if (FTowerShown* Hero = Towers.Find(S.Id)) { WorkTalents(S, *Hero, Dt); DrawTalents(S, *Hero); DrawRank(S, *Hero, Dt); }
		if (!T) continue;
		Shown->Pop = FMath::Max(Shown->Pop - Dt * 1.8f, 0.f);
		Shown->Recoil = FMath::Max(Shown->Recoil - Dt * 5.f, 0.f);
		Shown->Traced -= Dt;
		Shown->Place = At(S.Pos) + TideUp * FTideMarks::Height();
		StepAside(S, *Shown, *T, Dt);
		const FVector Foot = At(S.Pos) + Shown->Aside;
		if (S.bPacked) { Marks.Suitcase(Foot + TideUp * FTideMarks::Height(), float(Clock)); }
		Marks.Stage(S, Foot, FMath::Clamp(T->VisibleTopZ(), Foot.Z + 800., Foot.Z + 3600.), TowerSize, float(Clock), FMath::Sin(Shown->Pop * PI));
		DrawKeepsakes(S, Foot, FMath::Sin(Shown->Pop * PI));
		if (S.bLegend) { Shown->Stand = FVector(Foot.X, Foot.Y, FMath::Clamp(T->VisibleTopZ(), Foot.Z + 800., Foot.Z + 3600.) + 500.); DrawLegend(S, *Shown, Foot, Shown->Stand.Z - 500.); }
		if (S.Merge >= 0) Marks.Dye(*T, S.Merge);
	}
}

void ATideCrew::Trace(const Tide::Effect& E)
{
	if (!bTracers) return;
	for (const Tide::Structure& S : Match->Towers)
	{
		if (S.Star >= 0 || Tide::Distance(S.Pos, E.From) > 1.f) continue;
		FTowerShown* Shown = Towers.Find(S.Id);
		if (!Shown || Shown->Traced > 0.f) return; // whoever fires like mad shows some of it
		Shown->Traced = .07f;
		FTracer T;
		T.Type = E.Type; T.Step = FMath::Max(S.A, S.B);
		T.From = At(E.From) + TideUp * (1350. * TowerSize * Marks.Room()); T.To = At(E.To) + TideUp * 200.;
		T.Flight = E.Type == Tide::Zap || E.Type == Tide::Light ? .16f : .24f;
		Tracers.Add(T);
		// A flash where it leaves the tower, so the eye finds whose shot it was.
		if (Shown->Recoil > .7f) AFxStrips::Play(this, FStrip("Spark_Burst", T.From, (.9f + .15f * T.Step) * TracerSize).Tinted(FTideMarks::Glow(FTideMarks::Towers[T.Type])).Lasting(.2f));
		return;
	}
}

void ATideCrew::DrawTracers(float Dt)
{
	AFxField& Fx = *Round->Effects;
	const float Big = TracerSize * Share() * (1.f - .4f * Hush), Marked = 1.f - .5f * Hush;
	for (int32 i = Tracers.Num() - 1; i >= 0; --i)
	{
		FTracer& T = Tracers[i];
		const FLinearColor C = FTideMarks::Glow(FTideMarks::Towers[T.Type]);
		const float More = .85f + .11f * T.Step; // every step makes its shots bigger
		T.Time += Dt;
		if (T.Time >= T.Flight)
		{
			AFxStrips::Play(this, FStrip("Spark_Burst", T.To, .75f * More * TracerSize * Marked).Tinted(C));
			Fx.Ring(T.To - TideUp * 150., 260.f * More * Big, C, .25f);
			if (T.Step >= 4 && Hush < .5f) AFxStrips::Play(this, FStrip("Shock_Ring", T.To - TideUp * 140., .22f * More * TracerSize).Tinted(C));
			Tracers.RemoveAtSwap(i, EAllowShrinking::No);
			continue;
		}
		const float A = T.Time / T.Flight;
		const FVector Way = (T.To - T.From).GetSafeNormal();
		switch (T.Type)
		{
		case Tide::Zap: Fx.Bolt(T.From, T.To, 70.f * More * Big, C, int32(T.From.X) + int32(Clock * 30.)); break;
		case Tide::Light: Fx.Beam(T.From, T.To, 75.f * More * Big * (1.f - .6f * A), C, 2.f); break;
		case Tide::Fan: case Tide::Ice: case Tide::Volume: case Tide::Guard:
			// Air, cold and noise spread out on their way.
			for (int32 k = 0; k < 3; ++k) if (const float B = A * 1.3f - k * .15f; B > 0.f && B < 1.f)
				Fx.Disc(FMath::Lerp(T.From * FVector(1, 1, 0) + T.To * FVector(0, 0, 1), T.To, double(B)) + TideUp * (k * 6.), (140.f + 300.f * B) * More * Big, C, .5f * (1.f - B * .5f));
			break;
		default:
		{
			const double High = 500. * 4. * A * (1. - A);
			Marks.Ball(FMath::Lerp(T.From, T.To, double(A)) + TideUp * High, (-Way - TideUp * (1. - 2. * A) * .5).GetSafeNormal(), 1.15f * More * Big, C);
		}
		}
	}
}

float ATideCrew::Crest(const FSurfer& S, bool bBoss) const
{
	FTransform Hat;
	return S.Size * (bBoss && Round->Surfers->Hat(S, Hat) ? FMath::Clamp(float(Hat.GetLocation().Z), 560.f, 1500.f) : 185.f);
}

void ATideCrew::DrawStates(float Dt)
{
	AFxField& Fx = *Round->Effects;
	States.SetNum(int32(Match->Pack.size()) * 2);
	if (!bSigns) { bSigns = true; Signs.Setup(this, TEXT("props.json"), true); Signs.Need("IceBlock"); Signs.Need("DizzyRing"); Signs.Need("Fury"); Signs.Need("Find_Gnorman"); }
	Signs.Begin();
	DrawGnome();
	int32 Nth = 0;
	const float Now = float(Clock);
	for (const Tide::Unit& U : Match->Pack)
	{
		FRiderShown* R = Riders.Find(U.Id);
		const FSurfer* S = R ? SurferOf(*R) : nullptr;
		if (!S) continue;
		const float Tall = Crest(*S, U.Boss()), Big = Tall / 185.f; // everybody but the bosses is modelled 1.8 m tall
		if (U.Plan)
		{
			const float Left = FMath::Clamp(U.Wind / FMath::Max(U.WindFull, .1f), 0.f, 1.f), Wide = U.MarkWide * Unit;
			const FVector Mark = At(U.Mark) + TideUp * 24.;
			const FLinearColor WarnRed(1.f, .05f, .01f);
			if (Wide > 0.f)
			{
				Fx.WarningDisc(Mark, Wide, WarnRed, .28f + .3f * (1.f - Left));
				Fx.WarningDisc(Mark + TideUp * 6., Wide * (1.f - Left), WarnRed, .5f);
				if (Tide::Distance(U.Mark, U.Pos) > 40.f) Marks.Bang(Mark + TideUp * 500., 1.1f, Left, Now);
			}
			else Fx.WarningDisc(At(U.Pos) + TideUp * 30., 500.f + 900.f * Left, FLinearColor(1.f, .6f, .02f), .5f);
			if (U.Under <= 0.f && bHush) Fx.Disc(S->Pos + TideUp * 26., (700.f + 120.f * FMath::Sin(Now * 14.f)) * FMath::Min(Big / 8.f, 1.3f), FLinearColor(1.f, .75f, .05f), .75f);
			if (U.Under <= 0.f) Marks.Bang(S->Pos + TideUp * (Tall + 260.), 1.2f, Left, Now);
		}
		if (!bStatesShow || U.Under > 0.f) continue;
		const FVector Head = S->Pos + TideUp * (Tall * .98), Middle = S->Pos + TideUp * (Tall * .42);
		if (R->bFurious && U.Boss())
		{
			// Angry for the rest of the way: a red glow that beats under it, steam over its head, and smoke and sparks out of both sides.
			const FLinearColor Angry(1.f, .1f, .015f);
			const float Beat = FMath::Square(FMath::Abs(FMath::Sin(Now * 4.f)));
			Signs.Put("Fury", FTransform(FPropArt::Facing(S->Yaw), Head + FVector(-120., 0., 60.), FVector(FMath::Min(Big, 9.f))), "Fury_Steam", FMath::Fmod(Now, 1.03f), nullptr);
			Fx.Disc(S->Pos + TideUp * 22., FMath::Clamp(125.f * Big, 700.f, 1300.f) * (1.f + .12f * Beat), Angry, .35f + .35f * Beat);
			if (FMath::FloorToInt(Now * 4.f) != FMath::FloorToInt((Now - Dt) * 4.f))
			{
				const float Side = FMath::FloorToInt(Now * 4.f) % 2 ? 1.f : -1.f;
				const FVector Ear = Head + FRotator(0, S->Yaw + 90.f * Side, 0).Vector() * (35.f * Big) - TideUp * (25. * Big);
				AFxStrips::Play(this, FStrip("Smoke_Puff", Ear, 1.7f, "DarkSmoke").Moving(FVector(0., Side * 120., 420.)));
				AFxStrips::Play(this, FStrip("Embers", Ear, 2.8f).Tinted(Angry));
				// The last quarter: it burns.
				if (U.Stage >= 3) AFxStrips::Play(this, FStrip("Flame", Head + FRotator(0, S->Yaw + 90.f * Side, 0).Vector() * (22.f * Big) - TideUp * (70. * Big), 3.f).Moving(TideUp * 200.));
			}
		}
		if (U.Floats) Marks.Ring(Middle, 46.f * Big, S->Yaw);
		if (U.Armour > 0.f && !U.Boss()) Marks.Plate(S->Pos + TideUp * (Tall * .5), S->Yaw, Big * .8f);
		if (U.Held > 0.f && U.Iced > 0) Signs.Put("IceBlock", FTransform(FPropArt::Facing(S->Yaw), S->Pos, FVector(Big * (U.Boss() ? .8f : 1.f))), "Ice_Grow", .4f, &States[Nth++]);
		else if ((U.Held > 0.f && U.Down <= 0.f) || (U.Boss() && U.Soft > 0.f && !U.Plan)) Signs.Put("DizzyRing", FTransform(FQuat::Identity, Head + TideUp * 12. * FMath::Min(Big, 8.f), FVector(FMath::Min(Big, 8.f))), "Dizzy_Loop", Now + U.Id * .37f, &States[Nth++]);
		if (U.Hot > 0.f)
		{
			if (int32(Turn + U.Id) % 3 == 0) Fx.Puff(Middle + FVector(FMath::FRandRange(-30.f, 30.f), FMath::FRandRange(-30.f, 30.f), 20.f) * Big, FMath::FRandRange(22.f, 34.f) * Big / ShowSize, FMath::RandBool() ? FLinearColor(1.f, .3f, .02f) : FLinearColor(1.f, .7f, .08f), .38f, .85f, 2.2f, TideUp * 420.);
		}
	}
	Signs.End();
	for (const Tide::Structure& S : Match->Towers) if (S.Star >= 0 && S.Asleep > 0.f)
		for (int32 i = 0; i < 5; ++i) { const float A = Now * 4.f + i * 1.2566f; Fx.Star(At(S.Pos) + FVector(FMath::Cos(A) * 300.f, FMath::Sin(A) * 300.f, 620.f), Now * 300.f, 2.6f, false); }
}

FTransform ATideCrew::GnomePlace() const
{
	const Tide::Angler& G = Match->Gnome;
	float Yaw = 90.f;
	if (G.Time >= 0.f) for (const Tide::Unit& U : Match->Pack) if (U.Id == G.Fish)
	{
		const FVector To = At(U.Pos) - At(G.Pos);
		const float Want = float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
		Yaw += FMath::FindDeltaAngleDegrees(Yaw, Want) * FMath::SmoothStep(1.25f, 1.8f, G.Time) * (1.f - FMath::SmoothStep(Tide::Angler::Lands, Tide::Angler::Over, G.Time));
	}
	return FTransform(FPropArt::Facing(Yaw), At(G.Pos), FVector(G.Is == Tide::Angler::Hiding ? GnomeHides : GnomeSize));
}

float ATideCrew::GnomeMove(float Time)
{
	using A = Tide::Angler;
	constexpr float Out = 2.37f, Up = 11.47f;
	if (Time < Out) return Time;
	if (Time < A::Pulls) return Out;
	// While they hang there he looks at them, and the rod sways a little.
	if (Time < A::LetsGo) return Up + .03f * FMath::Sin(Time * 3.f);
	return FMath::GetMappedRangeValueClamped(FVector2f(A::LetsGo, A::Over), FVector2f(Up, A::Over), Time);
}

void ATideCrew::Hang(const Tide::Unit& U, FSurfer& S) const
{
	const float Time = Match->Gnome.Time;
	const bool bVan = U.Type == Tide::Van;
	const FTransform Me = GnomePlace();
	const auto Hook = [&](float T) { return (Signs.Spot("Find_Gnorman", "Line", "TooSmall", GnomeMove(T)) * Me).GetLocation() - FVector(0, 0, bVan ? 640.f * BossSize + 200.f : 200.f); };
	const float Upside = bVan ? 90.f : 180.f;
	if (Time < Tide::Angler::LetsGo)
	{
		const float A = FMath::SmoothStep(Tide::Angler::Pulls, Tide::Angler::Hangs, Time);
		S.Pos = FMath::Lerp(S.Pos, Hook(FMath::Max(Time, Tide::Angler::Hangs)), A); S.Tilt = Upside * A;
		return;
	}
	const float A = FMath::Clamp((Time - Tide::Angler::LetsGo) / (Tide::Angler::Lands - Tide::Angler::LetsGo), 0.f, 1.f);
	S.Pos = FMath::Lerp(Hook(Tide::Angler::LetsGo), At(Match->Roads[size_t(U.Way)].At(1.f)), A) + FVector(0, 0, 4500.f * FMath::Sin(A * PI));
	S.Tilt = Upside + 720.f * A;
}

void ATideCrew::DrawGnome()
{
	using A = Tide::Angler;
	const A& G = Match->Gnome;
	if (G.Is == A::Nowhere || (G.Is == A::InHand && (G.Pos.X < 64.f || G.Pos.X >= 1430.f || G.Pos.Y <= 116.f || G.Pos.Y >= 969.f))) return;
	const FTransform Me = GnomePlace();
	if (G.Time < 0.f) { Signs.Put("Find_Gnorman", Me, "Idle", float(Clock)); return; }
	Signs.Put("Find_Gnorman", Me, "TooSmall", GnomeMove(G.Time));
	constexpr float Throws = 2.4f;
	if (G.Time < Throws || G.Time > A::LetsGo) return;
	FRiderShown* R = Riders.Find(G.Fish);
	const FSurfer* S = R ? SurferOf(*R) : nullptr;
	if (!S) return;
	// The line of the move ends somewhere ahead. This one goes to the boss, wherever they are.
	const FVector Rod = (Signs.Spot("Find_Gnorman", "Line", "TooSmall", GnomeMove(G.Time)) * Me).GetLocation();
	const FVector End = S->Pos + (G.Time < A::Pulls ? TideUp * (90. * S->Size) : FVector::ZeroVector);
	Round->Effects->Beam(Rod, FMath::Lerp(Rod, End, FMath::Clamp((G.Time - Throws) / (A::Hooks - Throws), 0.f, 1.f)), 16.f, FLinearColor(.9f, .95f, 1.f), .5f);
}

/** Sandcastles full of nippers, and the eggs Brenda leaves behind. For the match they're surfers who never move. */
void ATideCrew::DrawNests()
{
	constexpr float Mine = 1.e5f; // how long it stays, and how to tell it from the crowd's own things
	const double Now = Round->Surfers->Now;
	TArray<FSpecialEnemies::FShow>& Shows = Round->Surfers->Special.Shows;
	Shows.RemoveAll([Now](const FSpecialEnemies::FShow& X) { return X.Seconds == Mine || Now > X.Since + X.Seconds; });
	TSet<unsigned> Here;
	TArray<FTransform> Laid;
	for (const Tide::Unit& U : Match->Pack)
	{
		if (U.Type != Tide::Castle && U.Type != Tide::Egg) continue;
		Here.Add(U.Id);
		const FVector Where = At(U.Pos);
		if (U.Type == Tide::Castle)
		{
			FSpecialEnemies::FShow X;
			X.Since = Castles.FindOrAdd(U.Id, Now);
			X.Piece = "CastleOpen"; X.Seconds = Mine;
			X.Clip = Now - X.Since < 1. ? "Hotel_Rise" : "Hotel_Open";
			X.At = FTransform(FRotator(0, TideFacing, 0), Where, FVector(TideCastleSize));
			Shows.Add(X);
			continue;
		}
		const float Big = SurferSize * 1.1f;
		Eggs.Add(U.Id, Where + FVector(0, 0, 90.f * Big));
		Laid.Add(FTransform(FRotator(0, 0, 9.f * FMath::Sin(float(Now) * 11.f + U.Id)), Where + FVector(0, 0, 90.f * Big), FVector(Big)));
	}
	Round->Surfers->Fresh.Staged.Reset();
	if (Laid.Num()) Round->Surfers->Fresh.Staged.Add("Brenda_Egg", MoveTemp(Laid));
	for (auto It = Castles.CreateIterator(); It; ++It) if (!Here.Contains(It.Key())) It.RemoveCurrent();
	for (auto It = Eggs.CreateIterator(); It; ++It)
	{
		if (Here.Contains(It.Key())) continue;
		Round->Effects->Burst(It.Value(), 14, 1.5f, FLinearColor(.95f, .88f, .75f), FLinearColor(1.f, .55f, .08f));
		It.RemoveCurrent();
	}
}

/** What lies and runs on the road, apart from what the towers put there themselves. */
void ATideCrew::DrawThings()
{
	AFxField& Fx = *Round->Effects;
	const auto OwnerOf = [this](const Tide::Thing& X) -> const Tide::Structure* { for (const Tide::Structure& S : Match->Towers) if (S.Id == X.Owner) return &S; return nullptr; };
	for (const Tide::Thing& X : Match->Things)
	{
		const Tide::Trail& Road = Match->Roads[X.Way];
		const FVector Where = At(X.Pos), Way = At(Road.At(FMath::Min(X.Along + 10.f, Road.Length))) - At(Road.At(FMath::Max(X.Along - 10.f, 0.f)));
		const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(-Way.Y, -Way.X))); // towards whoever comes
		const float Wide = X.Size * Unit;
		switch (X.What)
		{
		case Tide::Item::Snowman: Fx.Snowman(Where, Yaw, SurferSize); break;
		case Tide::Item::Fridge: Plays.Put("Fridge", Where + TideUp * (90. * FMath::Abs(FMath::Sin(Clock * 9. + X.Id))), Yaw + 12.f * FMath::Sin(float(Clock) * 9.f + X.Id), 900.f * Share(), NAME_None, 0.f); break; // it hops towards them
		case Tide::Item::Bus: Plays.Put(X.Rank >= 5 ? "Bus_Double" : "Bus", Where, Yaw, (X.Rank >= 5 ? 900.f : 620.f) * Share(), "Drive", float(Clock)); break;
		case Tide::Item::Sister: if (const Tide::Structure* Her = OwnerOf(X); Her && Her->bLegend) Plays.Put("Urchin_Sister", Where, Yaw, 760.f * Share(), "Sister_Idle", float(Clock) + X.Id); break; // the others are their tower's own
		case Tide::Item::Tornado:
			if (const Tide::Structure* Its = OwnerOf(X); bLegendShow && Its && Its->bLegend) { Plays.Put("Sharknado", Where, Yaw, Wide * 2.4f * Share(), "Sharknado_Loop", float(Clock) + X.Id); break; }
			// slim, because from above a wide one hides who's in it
			Fx.Tornado(Where, Wide * .36f, Wide * 2.2f, float(Clock));
			break;
		case Tide::Item::Cloud: if (Turn % 6 == 0) Fx.Cloud(Where + FVector(0, 0, 1300), .45f); break; // each puff stays for a second
		case Tide::Item::Wave:
		{
			if (const Tide::Structure* Its = OwnerOf(X); bLegendShow && Its && Its->bLegend) { Plays.Put("KingsWave", Where, Yaw, 1150.f * Share(), "Roll", float(Clock) + X.Id); break; }
			FFxWave W; W.At = Where; W.Yaw = Yaw; W.Size = Wide / 420.f; W.Rise = FMath::Min(1.f, 3.f * X.Life / FMath::Max(X.Total, .1f)); Fx.Wave(W); break; }
		case Tide::Item::Swell: // rolls the other way, and higher
		{
			if (bBossMoves)
			{
				// The one he rides in a round: it rises behind him, rolls down the road and breaks at the end.
				const float Gone = X.Total - X.Life;
				Plays.Put("KingsWave", Where, Yaw + 180.f, 1500.f * Share(), X.Life < .5f ? FName("Break") : Gone < .5f ? FName("Rise") : FName("Roll"), X.Life < .5f ? .5f - X.Life : Gone < .5f ? Gone : Gone - .5f);
				Fx.WarningDisc(Where + TideUp * 22., Wide, FLinearColor(1.f, .12f, .03f), .3f);
				if (Turn % 3 == 0) Fx.Foam(Where + TideUp * 100., 1.6f);
				break;
			}
			FFxWave W; W.At = Where; W.Yaw = Yaw + 180.f; W.Size = Wide / 300.f; W.Rise = FMath::Min(1.f, 3.f * X.Life / FMath::Max(X.Total, .1f)); Fx.Wave(W);
			Fx.WarningDisc(Where + TideUp * 22., Wide, FLinearColor(1.f, .12f, .03f), .3f);
			break;
		}
		case Tide::Item::Butter:
		{
			const float On = FMath::Clamp(FMath::Min((X.Total - X.Life) * 3.f, X.Life), 0.f, 1.f);
			Fx.Disc(Where + TideUp * 18., Wide * On, FLinearColor(1.f, .62f, .05f), .8f);
			Fx.Disc(Where + TideUp * 22. + Way.GetSafeNormal() * Wide * .2, Wide * .6f * On, FLinearColor(1.f, .85f, .3f), .8f);
			break;
		}
		default: break;
		}
	}
}

void ATideCrew::DrawCrates()
{
	AFxField& Fx = *Round->Effects;
	Memos.SetNum(int32(Match->Parcels.size()));
	int32 Nth = 0;
	for (const Tide::Parcel& X : Match->Parcels)
	{
		constexpr float Falls = .95f;
		const FVector Low = At(X.Pos);
		const float Big = 4.6f * Share(), Left = X.Left;
		float Z = 0.f, Wide = 1.f, High = 1.f, Time = X.Age;
		if (!X.Landed()) { const float A = X.Age / Falls; Z = 7800.f * (1.f - A * A); High = 1.25f; Wide = .9f; }
		else
		{
			const float S = X.Age - Falls, Wobble = FMath::Exp(-S * 6.f) * FMath::Cos(S * 24.f);
			High = 1.f - .4f * Wobble; Wide = 1.f + .3f * Wobble;
			if (Left < 10.f)
			{
				// About to leave: it hops on the spot, faster and faster.
				const float H = FMath::Abs(FMath::Sin(X.Age * (Left < 4.f ? 11.f : 7.f)));
				Z = 45.f * H * Big; High *= .9f + .18f * H; Time *= 2.5f;
			}
		}
		Plays.Props.Put("LootBox", FTransform(FPropArt::Facing(-90.f + 20.f * FMath::Sin(X.Pos.X)), Low + TideUp * Z, FVector(Wide, Wide, High) * Big), "Loot_Idle", Time, &Memos[Nth++], 1.f, Left < 4.f && FMath::Frac(X.Age * 4.f) > .5f ? .35f : 0.f);
		const float Pulse = 1.f + .18f * FMath::Sin(X.Age * 3.f), Fade = FMath::Clamp(FMath::Min(X.Age * 2.f, Left), 0.f, 1.f);
		const FLinearColor Light(1.f, .58f, .06f);
		Fx.LightBeam(Low + TideUp * 620. * Share(), Low + TideUp * (1500. + 60. * Left), FMath::Lerp(260.f, 130.f, Down) * Pulse * Fade, Light, 2.2f * Fade, .45f * Fade);
		for (int32 k = 0; k < 2; ++k)
		{
			const float H = FMath::Frac(X.Age * .35f + k / 2.f);
			Fx.Disc(Low + TideUp * (30. + H * 500.), (560.f - 300.f * H) * Fade * Share(), Light, .32f * (1.f - H));
		}
	}
}

void ATideCrew::Draw(float Dt)
{
	const FFrameCost::FScope Cost(FFrameCost::DrawWeapons);
	FTowerView View;
	View.Frame = GFrameCounter;
	const FViewCull& Live = FViewCull::Current(GetWorld());
	if (Live.bHasCamera)
	{
		View.CamLoc = Live.Eye; View.CamForward = Live.Forward; View.CamRight = Live.Right; View.CamUp = Live.Up; View.bCameraCut = Live.bCameraCut;
		const double Tan = FMath::Max(FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(Live.CamFov, 5., 140.) * .5)), .04);
		double Aspect = 16. / 9.;
		if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
			if (const FIntPoint Size = GEngine->GameViewport->Viewport->GetSizeXY(); Size.X > 0 && Size.Y > 0) Aspect = FMath::Max(double(Size.X) / Size.Y, 1.);
		View.TanHalfH = Tan * 1.5 * FMath::Max(Aspect / (16. / 9.), 1.); View.TanHalfV = Tan * 1.2;
		const double Finer = FMath::Max(Fine, 10.f) / 100.;
		// A lens this long makes everything look closer than it is, so the finer models have to last farther.
		View.LodDistScale = Aspect / Tan / 2.19 * Finer;
		View.bHasCam = true;
		FSpeedSwitches::CrowdNear = float(1.2 / Tan * Finer * SurferSize);
		FSpeedSwitches::MergedNear = float(View.LodDistScale); // without it they were boxes with a few corners
	}
	Plays.Setup(this);
	Plays.Props.Need("LootBox");
	NeedKeepsakes();
	Plays.Begin();
	DrawStages(Dt);
	DrawDanger(Dt);
	TMap<const ATowerActor*, const FTowerShown*> Known;
	for (const TPair<unsigned, FTowerShown>& Shown : Towers) Known.Add(Shown.Value.Actor.Get(), &Shown.Value);
	for (ATowerActor* T : Round->Towers)
	{
		const FTowerShown* Shown = Known.FindRef(T);
		const FTideMarks::FBig* Big = Shown && Shown->Merge >= 0 ? &FTideMarks::BigOf(Shown->Merge) : nullptr;
		Enlarge(*T, Shown ? Shown->Recoil : 0.f, Big ? Big->Size : Shown && Shown->bLegend ? LegendSize : 1.f);
		if (Big)
		{
			// The big thing may stand beside the middle of its model.
			const FVector Stand = Shown->Stand + Shown->Aside - T->GetActorRotation().RotateVector(FVector(Big->Middle(), 0, Big->Down) * T->Foot.GetScale3D().X);
			if (!T->GetActorLocation().Equals(Stand, 1.)) { T->SetActorLocation(Stand); T->Squash = FMath::Max(T->Squash, .02f); }
		}
		else if (Shown)
		{
			const FVector Stand = Shown->Place + Shown->Aside;
			if (!T->GetActorLocation().Equals(Stand, 1.)) { const FVector Size = T->Foot.GetScale3D(); T->MoveTo(FTransform(T->GetActorRotation(), Stand)); T->Foot.SetScale3D(Size); T->SetActorScale3D(Size); T->Squash = FMath::Max(T->Squash, .02f); }
		}
		T->Animate(Dt, Dt <= 0.f, &View);
		if (Big) T->SetActorScale3D(T->Foot.GetScale3D()); // models in one piece forget it while they grow
	}
	if (ATowerActor* T = Cast<ATowerActor>(Ghostly)) { Enlarge(*T); T->Animate(Dt, true); }
	FGlare::FlushSharedShorts(*Round);
	if (Round->TowerArt) { Round->TowerArt->EndFrame(); Marks.Dye(*Round->TowerArt); }
	for (int32 I = 0; I < Tanks().Num(); ++I) { Mind(I); Tanks()[I]->SetActorScale3D(FVector(TankSize)); Tanks()[I]->Animate(Dt, *Round, &View); }
	DrawNests();
	Round->Surfers->Draw(Dt);
	Round->Tornadoes.Reset(); // the match has its own, and DrawThings draws those
	Round->DrawWater();
	DrawThings();
	DrawCrates();
	DrawStates(Dt);
	DrawAftermath(Dt);
	DrawTracers(Dt);
	DrawParade();
	Plays.Draw(*Round->Effects, Dt, Share(), float(Clock));
	Plays.End();
	Marks.End();
	DrawCues(Dt);
	Round->Effects->Draw();
}

void ATideCrew::Tuning(FTunePage& P)
{
	P.Number(TEXT("Surfers, times their real size"), TEXT("x"), "TideSurferSize", .1, 1, 8, 1, [] { return double(SurferSize); }, [](double V) { SurferSize = float(V); }).Starts(4.4);
	P.Number(TEXT("Surfers in a crowd, compared to one alone"), TEXT("%"), "TideCrowdSize", 5, 20, 100, 0, [] { return double(CrowdSize) * 100.; }, [](double V) { CrowdSize = float(V / 100.); }).Starts(60);
	P.Number(TEXT("Kite flyers, compared to the others"), TEXT("%"), "TideKiteSize", 5, 10, 100, 0, [] { return double(KiteSize) * 100.; }, [](double V) { KiteSize = float(V / 100.); }).Starts(45);
	P.Number(TEXT("Surfers spread to each side of the road"), TEXT("m"), "TideSpread", .1, 0, 4, 1, [] { return double(Spread) * .12; }, [](double V) { Spread = float(V / .12); }).Starts(1.2);
	P.Number(TEXT("Gnorman, times his real size"), TEXT("x"), "TideGnomeSize", .1, .5, 15, 1, [] { return double(GnomeSize); }, [](double V) { GnomeSize = float(V); }).Starts(8);
	P.Number(TEXT("Bosses, times their real size"), TEXT("x"), "TideBossSize", .1, .5, 5, 1, [] { return double(BossSize); }, [](double V) { BossSize = float(V); }).Starts(1.5);
	P.Number(TEXT("Merged towers, times the size of the others"), TEXT("x"), "TideMergedSize", .05, .5, 2.5, 2, [] { return double(MergedSize); }, [](double V) { MergedSize = float(V); }).Starts(.95);
	P.Number(TEXT("Legendary towers, times the size of the others"), TEXT("x"), "TideLegendSize", .05, .5, 2.5, 2, [] { return double(LegendSize); }, [](double V) { LegendSize = float(V); }).Starts(1.28);
	P.Switch(TEXT("Legendary towers: somebody on top, and their own big tricks"), "TideLegendShow", [] { return bLegendShow; }, [](bool b) { bLegendShow = b; }).Starts(1);
	P.Number(TEXT("Whoever stands on a legendary tower"), TEXT("x"), "TideLegendMascot", .05, .3, 2, 2, [] { return double(LegendMascot); }, [](double V) { LegendMascot = float(V); }).Starts(1);
	P.Switch(TEXT("Wide towers stand a little back from the road"), "TideStepAside", [] { return bStepAside; }, [](bool b) { bStepAside = b; }).Starts(1);
	P.Number(TEXT("Towers in front of a tank in danger: how solid they stay"), TEXT("%"), "TideTankView", 5, 5, 100, 0, [] { return double(TankView) * 100.; }, [](double V) { TankView = float(V / 100.); }).Starts(35);
	P.Switch(TEXT("A small thing for each path on the towers' stages"), "TideKeepsakes", [] { return bKeepsakes; }, [](bool b) { bKeepsakes = b; }).Starts(1);
	P.Number(TEXT("How blue slowed surfers turn"), TEXT("x"), "TideColdLook", .1, 0, 1, 1, [] { return double(FCrowdClothes::ColdOnBoard); }, [](double V) { FCrowdClothes::ColdOnBoard = float(V); }).Starts(.2);
	P.Switch(TEXT("A driver's talent shows when it works"), "TideTalentWork", [] { return bTalentWork; }, [](bool b) { bTalentWork = b; }).Starts(1);
	P.Switch(TEXT("Road and tank warn when a crowd gets close"), "TideDanger", [] { return bDanger; }, [](bool b) { bDanger = b; }).Starts(1);
	P.Switch(TEXT("Lamps and a crown for drivers of level 6 and 12"), "TideRanks", [] { return bRanks; }, [](bool b) { bRanks = b; }).Starts(1);
	P.Number(TEXT("With many towers: how much smaller they and their flags get"), TEXT("%"), "TideRoom", 10, 0, 200, 0, [] { return double(FTideMarks::Thins * 100.f); }, [](double V) { FTideMarks::Thins = float(V) / 100.f; }).Starts(100);
	P.Number(TEXT("Towers, times their real size"), TEXT("x"), "TideTowerSize", .05, .5, 2.5, 2, [] { return double(TowerSize); }, [](double V) { TowerSize = float(V); }).Starts(1.38);
	FTideMarks::Tuning(P);
	P.Number(TEXT("Water tank, times its real size"), TEXT("x"), "TideTankSize", .05, .2, 1.5, 2, [] { return double(TankSize); }, [](double V) { TankSize = float(V); }).Starts(.55);
	P.Number(TEXT("At the wheel: surfers and effects, compared to from above"), TEXT("%"), "TideWheelSize", 5, 20, 150, 0, [] { return double(WheelSize) * 100.; }, [](double V) { WheelSize = float(V * .01); }).Starts(42);
	P.Number(TEXT("Loudness of the driver's engine"), TEXT("%"), "TideEngine", 10, 0, 300, 0, [] { return double(EngineLoud * 100.f); }, [](double V) { EngineLoud = float(V * .01); }).Starts(100);
	P.Number(TEXT("Heroes' cars, times their real size"), TEXT("x"), "TideCarSize", .1, 1, 4, 1, [] { return double(CarSize); }, [](double V) { CarSize = float(V); }).Starts(3);
	P.Number(TEXT("What a driver has learned, on and around the car"), TEXT("x"), "TideTalentSize", .1, 0, 2, 1, [] { return double(TalentSize); }, [](double V) { TalentSize = float(V); }).Starts(1);
	P.Number(TEXT("A hero's own colour on the ground"), TEXT("%"), "TideHeroGround", 10, 0, 100, 0, [] { return double(HeroGround) * 100.; }, [](double V) { HeroGround = float(V * .01); }).Starts(50);
	P.Number(TEXT("Fine models from afar"), TEXT("%"), "TideFine", 10, 50, 400, 0, [] { return double(Fine); }, [](double V) { Fine = float(V); }).Starts(150);
	P.Number(TEXT("Splashes, sparks and shots, compared to a round"), TEXT("x"), "TideShowSize", .1, .5, 6, 1, [] { return double(ShowSize); }, [](double V) { ShowSize = float(V); }).Starts(2.6);
	P.Switch(TEXT("Shots in the colour of their tower"), "TideTracers", [] { return bTracers; }, [](bool b) { bTracers = b; }).Starts(1);
	P.Number(TEXT("Size of those shots"), TEXT("x"), "TideTracerSize", .1, .2, 3, 1, [] { return double(TracerSize); }, [](double V) { TracerSize = float(V); }).Starts(1);
	P.Switch(TEXT("Ice, flames, stars, swim rings and armour on surfers"), "TideStatesShow", [] { return bStatesShow; }, [](bool b) { bStatesShow = b; }).Starts(1);
	P.Switch(TEXT("Surfers flash when they're hit"), "TideHitsShow", [] { return bHitsShow; }, [](bool b) { bHitsShow = b; }).Starts(1);
	P.Switch(TEXT("Stars and a pop for everybody beaten"), "TidePopsShow", [] { return bPopsShow; }, [](bool b) { bPopsShow = b; }).Starts(1);
	P.Switch(TEXT("Light and rings for abilities, heroes and bosses"), "TideTricksShow", [] { return bTricksShow; }, [](bool b) { bTricksShow = b; }).Starts(1);
	P.Switch(TEXT("Surfers flinch in the way of the tower that hits them, and bosses stagger"), "TideFlinch", [] { return bFlinch; }, [](bool b) { bFlinch = b; }).Starts(1);
	P.Switch(TEXT("A hit leaves something on surfers, so you see which tower it was"), "TideAftermath", [] { return bAftermath; }, [](bool b) { bAftermath = b; }).Starts(1);
	P.Number(TEXT("For how long"), TEXT("s"), "TideAftermathSeconds", .1, .2, 5, 1, [] { return double(AftermathSeconds); }, [](double V) { AftermathSeconds = float(V); }).Starts(1.3);
	P.Number(TEXT("How big that is"), TEXT("x"), "TideAftermathSize", .1, .2, 3, 1, [] { return double(AftermathSize); }, [](double V) { AftermathSize = float(V); }).Starts(1);
	P.Switch(TEXT("Bosses use their own moves, and their looks wear down"), "TideBossMoves", [] { return bBossMoves; }, [](bool b) { bBossMoves = b; }).Starts(1);
	P.Switch(TEXT("Everything else gets quieter while a boss winds up"), "TideHush", [] { return bHush; }, [](bool b) { bHush = b; }).Starts(1);
	P.Switch(TEXT("Bosses burst at every quarter of their health"), "TideBossActs", [] { return bBossActs; }, [](bool b) { bBossActs = b; }).Starts(1);
	P.Number(TEXT("Beaten surfers go the way their tower sends them"), TEXT("%"), "TideWipeStyle", 10, 0, 200, 0, [] { return double(WipeStyle) * 100.; }, [](double V) { WipeStyle = float(V * .01); }).Starts(100);
	P.Switch(TEXT("Beaten surfers fly off"), "TideWipeouts", [] { return bWipeouts; }, [](bool b) { bWipeouts = b; }).Starts(1);
	P.Switch(TEXT("Towers shoot in 3D"), "TideShots", [] { return bTowerShots; }, [](bool b) { bTowerShots = b; }).Starts(1);
}
