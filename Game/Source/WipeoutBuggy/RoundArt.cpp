#include "RoundArt.h"
#include "PhoneQuickStart.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Containers/Ticker.h"
#include "CrowdClothes.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FirstLook.h"
#include "MapActors.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "PropArt.h"
#include "RaceGameMode.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "ShaderPrep.h"
#include "SignKit.h"
#include "SolidPaint.h"
#include "SpeedSwitches.h"
#include "TowerActor.h"
#include "TowerFade.h"
#include "UObject/SoftObjectPath.h"

namespace
{
	using FHandle = TSharedPtr<FStreamableHandle>;
	/** What this round holds, and what the one before it held until this one is complete. */
	TArray<FHandle> Mine, Last;
	/** The surfers of this map. They stay until the next map has its own, which are mostly the same. */
	FHandle Crowd;
	/** Per-map resident crowds kept warm across maps on phone (LRU-capped to MaxResidentMaps) until iOS asks to free memory. */
	struct FResidentCrowd
	{
		FHandle Handle;
		double LastUsed = 0.0;
	};
	TMap<FName, FResidentCrowd> ResidentCrowds;
	FName ActiveCrowdMap = NAME_None;
	/** Previous round's shared asset handles kept warm across one switch on phone until iOS asks to free memory. */
	TArray<FHandle> Sticky;
	/** Last fully-loaded round signature so same-map restarts with identical car & towers skip redundant re-asking. */
	TWeakObjectPtr<UWorld> FastWorld;
	FName FastMap = NAME_None, FastCar = NAME_None;
	TArray<FName> FastKinds;
	bool bQuickReleaserBound = false;

	void EnsureQuickReleaser()
	{
		if (bQuickReleaserBound) return;
		bQuickReleaserBound = true;
		FPhoneQuickStart::RegisterMemoryReleaser([]
		{
			for (auto It = ResidentCrowds.CreateIterator(); It; ++It)
			{
				if (It.Key() != ActiveCrowdMap) It.RemoveCurrent();
			}
			Sticky.Reset();
			Last.Reset();
			FastWorld.Reset();
		});
	}

	/** Sounds that are here or coming, those still to ask for, and the exact list for this map. */
	TArray<FHandle> Heard;
	TArray<FSoftObjectPath> Unasked, HeardOf;
	/** Pools that still have to be made. */
	struct FPoolLeft { FPropArt* Art; FName Piece; };
	TArray<FPoolLeft> Pools;
	TWeakObjectPtr<ARoundGame> For;
	/** The level that this round is on. Another one means that the pictures of the old screens can go. */
	TWeakObjectPtr<UWorld> RoundWorld; // not "In": Visual Studio stops when a name out here hides an engine function's own
	FTSTicker::FDelegateHandle Ticking;
	double Began = 0.0;
	/** So many of Mine have told FShaderPrep what they brought. */
	int32 Told = 0;
	/**
	 * What is listed and not asked for yet, the more urgent list first. Unreal can't take back a file that it has been asked for,
	 * and a level that opens has to finish all of them before it starts. A race that opened a second after the coast finished
	 * 2,494 files of the round it was leaving. So only AtOnce files are on their way at a time, and a round that ends leaves the rest unasked.
	 * The switch LoadFewAtOnce sets AtOnce to no limit, which is how it was.
	 */
	TArray<FSoftObjectPath> Sooner, Later;
	constexpr int32 Few = 64, InOneGo = 16;
	int32 AtOnce = Few;
	/** The switch LoadBeforeStart: 0 waits for everything before the round's first picture, 1 lets the pictures of the screens come later, 2 lets all of it come later, as it was. */
	int32 WaitHow = 0;
	/** Whether the merged towers have been asked for. Without endless mode there are none, and they are heavy. */
	bool bMerges = false;
	/** In a normal round one pair can merge at most, so only that one is asked for, as soon as both are finished. */
	bool bOneMerge = false;
	/** What Ahead has asked for already. */
	TSet<FString> ToldAhead;
	double NextSharp = 0.0;
	double NextMergeLook = 0.0;
	/** The same for the big cards at the end of a round. */
	bool bCards = false;

	struct FList
	{
		TArray<FSoftObjectPath> Paths;
		TSet<FString> Had;
		void Add(const FString& Path)
		{
			bool bKnown = false;
			Had.Add(Path, &bKnown);
			if (!bKnown && !Path.IsEmpty() && FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Path))) Paths.Emplace(Path);
		}
		/** "Art/Items", "Goat". */
		void Add(const FString& Folder, const FString& Name) { Add(FString::Printf(TEXT("/Game/%s/%s.%s"), *Folder, *Name, *Name)); }
	};

	FHandle RequestCrowdAsync(FName Map)
	{
		const double Now = FPlatformTime::Seconds();
		if (FResidentCrowd* Existing = ResidentCrowds.Find(Map); Existing && Existing->Handle.IsValid())
		{
			Existing->LastUsed = Now;
			return Existing->Handle;
		}
		FList List;
		const TArray<FString>& Names = RoundPreload::NamesIn(TEXT("Crowd"));
		const TSet<FString> Known(Names);
		for (const FString& Name : Names)
		{
			// Models end with how far away they are for, _0 to _3. The pictures come with them.
			if (Name.Len() < 3 || Name.StartsWith(TEXT("T_")) || Name.StartsWith(TEXT("M_")) || Name.StartsWith(TEXT("MI_")) || Name[Name.Len() - 2] != '_' || !FChar::IsDigit(Name[Name.Len() - 1])) continue;
			const FString Level = Name.Right(2), Who = Name.LeftChop(2);
			// Who wears the coast's clothes doesn't need the map's own, and the other way round.
			if (FCrowdClothes::IsLeftOut(Who) || FCrowdClothes::For(Who) != Who) continue;
			if (!FRoundArt::IsNeverHere(Who, Map, [&](const FString& N) { return Known.Contains(N + Level) && !FCrowdClothes::IsLeftOut(N); })) List.Add(TEXT("Art/Crowd"), Name);
		}
		if (List.Paths.IsEmpty()) return nullptr;
		const FHandle H = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(List.Paths), FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority);
		if (H && FPhoneQuickStart::KeepMemory())
		{
			EnsureQuickReleaser();
			ResidentCrowds.Add(Map, { H, Now });
			const int32 Cap = FMath::Max(FPhoneQuickStart::MaxResidentMaps, 1);
			while (ResidentCrowds.Num() > Cap)
			{
				FName Victim = NAME_None;
				double Oldest = TNumericLimits<double>::Max();
				for (const TPair<FName, FResidentCrowd>& Pair : ResidentCrowds)
				{
					if (Pair.Key == Map || Pair.Key == ActiveCrowdMap) continue;
					if (Pair.Value.LastUsed < Oldest) { Oldest = Pair.Value.LastUsed; Victim = Pair.Key; }
				}
				if (Victim.IsNone()) break;
				ResidentCrowds.Remove(Victim);
			}
		}
		return H;
	}

	void Ask(FList& List, TAsyncLoadPriority Priority)
	{
		if (List.Paths.IsEmpty()) return;
		FRoundArt::LastCount += List.Paths.Num();
		// What is needed within seconds goes at once. The long lists wait their turn in Feed.
		if (Priority >= FStreamableManager::AsyncLoadHighPriority) { if (const FHandle H = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(List.Paths), FStreamableDelegate(), Priority)) Mine.Add(H); }
		else (Priority > FStreamableManager::DefaultAsyncLoadPriority ? Sooner : Later).Append(List.Paths);
		List.Paths.Reset();
	}

	/** How many files of these are still on their way. */
	int32 Flying(const TArray<FHandle>& List)
	{
		int32 N = 0;
		for (const FHandle& H : List) if (!H->HasLoadCompleted()) { int32 Here = 0, All = 0; H->GetLoadedCount(Here, All); N += All - Here; }
		return N;
	}

	/** Asks for the next of the long lists, as far as there is room. */
	void Feed()
	{
		if (Sooner.IsEmpty() && Later.IsEmpty()) return;
		int32 Now = Flying(Mine);
		while (Now < AtOnce && (Sooner.Num() || Later.Num()))
		{
			TArray<FSoftObjectPath>& From = Sooner.Num() ? Sooner : Later;
			const int32 N = FMath::Min(InOneGo, From.Num());
			const TAsyncLoadPriority Priority = FStreamableManager::DefaultAsyncLoadPriority + (&From == &Sooner ? 1 : 0);
			const FHandle H = UAssetManager::GetStreamableManager().RequestAsyncLoad(TArray<FSoftObjectPath>(From.GetData(), N), FStreamableDelegate(), Priority);
			From.RemoveAt(0, N, EAllowShrinking::No);
			// Those that were in memory already count for nothing, so a round that starts again on its level asks for its whole list in one picture.
			if (H) { Mine.Add(H); if (!H->HasLoadCompleted()) { int32 Here = 0, All = 0; H->GetLoadedCount(Here, All); Now += All - Here; } }
		}
	}

	/** What has arrived since the last time can show up from now on, so its shaders are wanted. */
	void WantShaders()
	{
		TArray<UObject*> Loaded, Some;
		for (; Told < Mine.Num() && Mine[Told]->HasLoadCompleted(); ++Told) { Some.Reset(); Mine[Told]->GetLoadedAssets(Some); Loaded.Append(Some); }
		if (Loaded.Num()) FShaderPrep::Want(Loaded);
	}

	bool AreHere()
	{
		if (!Sooner.IsEmpty() || !Later.IsEmpty()) return false;
		// WantShaders has already confirmed every handle before Told, including on previous frames.
		for (int32 i = Told; i < Mine.Num(); ++i) if (!Mine[i]->HasLoadCompleted()) return false;
		return true;
	}

	void ForgetSounds() { Heard.Reset(); Unasked.Reset(); HeardOf.Reset(); }

	void AskSounds(double Until)
	{
		if (Unasked.IsEmpty()) return;
		int32 At = 0, Now = Flying(Heard);
		while (At < Unasked.Num() && Now < AtOnce && FPlatformTime::Seconds() < Until)
		{
			const int32 N = FMath::Min(8, Unasked.Num() - At);
			if (const FHandle H = UAssetManager::GetStreamableManager().RequestAsyncLoad(TArray<FSoftObjectPath>(Unasked.GetData() + At, N))) { Heard.Add(H); if (!H->HasLoadCompleted()) Now += N; }
			At += N;
		}
		Unasked.RemoveAt(0, At);
	}

	/**
	 * Waits for the round's things and sounds while the level is still opening. A file's last step runs on the game's own thread,
	 * so files that arrive while somebody already drives make long pictures.
	 */
	void WaitForAll()
	{
		const double From = FPlatformTime::Seconds();
		const TGuardValue<int32> NoLimit(AtOnce, MAX_int32);
		TArray<FSoftObjectPath> Screens;
		if (WaitHow == 1) Screens = MoveTemp(Later);
		AskSounds(MAX_dbl);
		Feed();
		const int32 Files = Flying(Mine) + Flying(Heard);
		// By place in the list, because a file that arrives can ask for more.
		for (TArray<FHandle>* List : { &Mine, &Heard }) for (int32 i = 0; i < List->Num(); ++i) if (const FHandle H = (*List)[i]; !H->HasLoadCompleted()) H->WaitUntilComplete();
		if (WaitHow == 1) Later.Insert(MoveTemp(Screens), 0);
		WantShaders();
		if (Files) UE_LOG(LogTemp, Display, TEXT("Round art: waited %.0f ms for %d files before the round"), (FPlatformTime::Seconds() - From) * 1000.0, Files);
	}

	/** The cards that turn over at the end of a round. */
	bool IsCard(const FString& Name) { return Name.StartsWith(TEXT("card-")); }

	/** Pictures of the menus, of other maps and of endless mode. A round doesn't show them, and together they are most of the memory of all screens. If somebody opens the menu, they come then. */
	bool IsNotForRounds(const FString& Name, const FString& Map)
	{
		for (const TCHAR* Start : { TEXT("title"), TEXT("logo"), TEXT("photo-"), TEXT("side-"), TEXT("drive-"), TEXT("controls-"), TEXT("race-"), TEXT("map-"), TEXT("overview"), TEXT("gamepad") }) if (Name.StartsWith(Start)) return true;
		if (Name.StartsWith(TEXT("minimap-")) && Name != TEXT("minimap-base")) return !Name.StartsWith(TEXT("minimap-") + Map.ToLower());
		return Name == TEXT("garage") || Name.EndsWith(TEXT("-full")) || IsCard(Name);
	}

	void AskScreens(TFunctionRef<bool(const FString&)> Which)
	{
		FList List;
		for (const FString& Name : RoundPreload::NamesIn(TEXT("Screens"))) if (Which(Name)) List.Add(TEXT("Art/Screens"), Name);
		Ask(List, FStreamableManager::DefaultAsyncLoadPriority);
	}

	void AskMerges(const ARoundGame& Round)
	{
		bMerges = true;
		if (Round.IsEndless()) AskScreens([](const FString& Name) { return Name.EndsWith(TEXT("-full")); });
		FList List;
		const TArray<FName>& Kinds = Round.TowerKinds();
		TArray<FName> Merged;
		for (int32 a = 0; a < Kinds.Num(); ++a) for (int32 b = a; b < Kinds.Num(); ++b)
			if (const TOptional<FMergeInfo> M = MergedTowers::Of(Kinds[a], Kinds[b]); M && M->bReady) Merged.AddUnique(M->Name);
		if (Merged.IsEmpty()) return;
		TArray<FString> Parts;
		FMergedArt::ArtOf(Merged, Parts);
		for (const FString& P : Parts) List.Add(P);
		List.Add(TEXT("Art/Towers/Bases"), TEXT("TowerBase_") + Round.MapName().ToString() + TEXT("Wide"));
		Ask(List, FStreamableManager::DefaultAsyncLoadPriority);
	}

	void AskOneMerge(const ARoundGame& Round)
	{
		const double Now = FPlatformTime::Seconds();
		if (Now < NextMergeLook) return;
		NextMergeLook = Now + 0.5;
		ATowerActor* Other = nullptr;
		FMergeInfo Becomes;
		const TObjectPtr<ATowerActor>* One = Round.AllTowers().FindByPredicate([&](const ATowerActor* T) { return T && MergedTowers::Offered(Round, *T, Other, Becomes); });
		if (!One) return;
		bOneMerge = true;
		TArray<FString> Parts;
		FMergedArt::ArtOf({ Becomes.Name }, Parts);
		FList List;
		for (const FString& P : Parts) List.Add(P);
		List.Add(TEXT("Art/Towers/Bases"), TEXT("TowerBase_") + Round.MapName().ToString() + TEXT("Wide"));
		Ask(List, FStreamableManager::DefaultAsyncLoadPriority);
	}

	/** Two towers can become one right now: that one's pictures come at full size, and stay that long. Their models are here already or on their way. */
	void SharpenMerges(const ARoundGame& Round)
	{
		const double Now = FPlatformTime::Seconds();
		if (!FFirstLook::bMerged || Now < NextSharp) return;
		NextSharp = Now + 1.0;
		TArray<FName> Names;
		for (const ATowerActor* T : Round.AllTowers())
		{
			ATowerActor* Other = nullptr;
			FMergeInfo Becomes;
			if (T && MergedTowers::Offered(Round, *T, Other, Becomes)) Names.AddUnique(Becomes.Name);
		}
		for (const FName Name : Names)
		{
			TArray<FString> Parts;
			FMergedArt::ArtOf({ Name }, Parts);
			for (const FString& P : Parts) if (const UStaticMesh* Model = Cast<UStaticMesh>(FSoftObjectPath(P).ResolveObject())) FFirstLook::Wear(*Model, 20.f);
		}
	}

	bool Tick(float)
	{
		if (!For.IsValid())
		{
			// The level is gone, and its pools with it. What it held stays until the next round has its own. A race lets go of all of it.
			Pools.Reset(); Sooner.Reset(); Later.Reset();
			const UWorld* World = GWorld;
			if ((Mine.Num() || Last.Num() || Sticky.Num() || ResidentCrowds.Num() || Crowd.IsValid() || Heard.Num()) && World && World->IsGameWorld() && World->HasBegunPlay() && World->GetAuthGameMode<ARaceGameMode>()) { Mine.Reset(); Told = 0; Last.Reset(); Sticky.Reset(); Crowd.Reset(); ResidentCrowds.Reset(); ActiveCrowdMap = NAME_None; FastWorld.Reset(); ForgetSounds(); Sign::LetGo(); }
			return true;
		}
		AskSounds(FPlatformTime::Seconds() + FRoundArt::PoolMs / 1000.0);
		Feed();
		if (!bMerges && (For->IsEndless() || FMerged::bAnyRound)) AskMerges(*For);
		else if (!bMerges && !bOneMerge && MergedTowers::IsLucky(*For)) AskOneMerge(*For);
		if (!For->bStage) SharpenMerges(*For);
		if (!bCards && For->IsOver())
		{
			bCards = true;
			// Only the Dam creates SFinaleScreen. The regular results use menu photos.
			if (For->MapName() == "Dam") AskScreens(&IsCard);
		}
		WantShaders();
		if (!AreHere()) return true;
		if (Last.Num())
		{
			if (FPhoneQuickStart::KeepMemory()) { EnsureQuickReleaser(); Sticky = MoveTemp(Last); Last.Reset(); }
			else Last.Reset();
		}
		// While the loading screen is up nobody sees a long picture, and the pools ask for their shaders.
		const double Until = FPlatformTime::Seconds() + (FShaderPrep::Waits() ? 0.02 : FRoundArt::PoolMs / 1000.0);
		while (Pools.Num() && FPlatformTime::Seconds() < Until)
		{
			const FPoolLeft P = Pools.Pop(EAllowShrinking::No);
			if (FPropArt::IsLive(P.Art)) P.Art->Prewarm(P.Piece);
		}
		if (Pools.IsEmpty() && Began > 0.0)
		{
			FRoundArt::LastSeconds = float(FPlatformTime::Seconds() - Began); Began = 0.0;
			UE_LOG(LogTemp, Display, TEXT("Round art: %d things for this round are here after %.1f s"), FRoundArt::LastCount, FRoundArt::LastSeconds);
		}
		return true;
	}

	/** The pieces of one set of props that this round can show. */
	void AddPieces(const ARoundGame& Round, FPropArt& Art, FList& List)
	{
		Art.Each([&](FName Piece, const FString& Mesh)
		{
			if (!FRoundArt::Comes(Round, Art, Piece)) return;
			List.Add(Mesh);
			Pools.Add({ &Art, Piece });
		});
	}

	/** Pictures of the towers nobody picked: there are 14 or more of each. */
	bool IsOtherTowersPicture(const FString& Name, const TArray<FName>& Kinds)
	{
		static const TPair<FName, const TCHAR*> Pictures[] = { { "WaterCannon", TEXT("cannon-") }, { "WaterCannon", TEXT("3d-cannon-") }, { "Freezer", TEXT("freezer-") }, { "GiantFan", TEXT("gusto-") }, { "LightningTower", TEXT("livewire-") }, { "Decoy", TEXT("decoy-") },
			{ "RampTower", TEXT("ramp-") }, { "Whirlpool", TEXT("whirlpool-") }, { "Lighthouse", TEXT("lighthouse-") }, { "LifeguardPost", TEXT("lifeguard-") }, { "MaxVolume", TEXT("max-") }, { "UrchinNursery", TEXT("ouch-") }, { "HermitCrab", TEXT("sublet-") },
			{ "ShirtCannon", TEXT("topps-") }, { "Signpost", TEXT("norbert-") }, { "Bank", TEXT("clamantha-") } };
		// The menu shows every tower at its first level.
		if (Name.EndsWith(TEXT("-0"))) return false;
		for (const auto& P : Pictures) if (Name.StartsWith(P.Value)) return !Kinds.Contains(P.Key);
		return false;
	}
}

bool FRoundArt::IsForOtherMap(const FString& Name, FName Map)
{
	if (Name.EndsWith(TEXT("Desert"))) return Map != "Redwater";
	if (Name.EndsWith(TEXT("Dam"))) return Map != "Dam";
	return false;
}

bool FRoundArt::IsNeverHere(const FString& Name, FName Map, TFunctionRef<bool(const FString&)> Has)
{
	if (IsForOtherMap(Name, Map)) return true;
	const TCHAR* Here = Map == "Redwater" ? TEXT("Desert") : Map == "Dam" ? TEXT("Dam") : nullptr;
	return Here && !Name.EndsWith(Here) && (Has(Name + Here) || Has(Name + TEXT("_") + Here));
}

bool FRoundArt::IsForOtherCar(const FString& Name, FName Car)
{
	for (const TCHAR* Family : { TEXT("Ghost_"), TEXT("Board_"), TEXT("Wake_") })
	{
		if (!Name.StartsWith(Family)) continue;
		const FString Rest = Name.Mid(FCString::Strlen(Family));
		const FString Me = Car == "MonsterTruck" && Name.StartsWith(TEXT("Ghost_")) ? FString(TEXT("Monster")) : Car.ToString();
		if (Rest.StartsWith(Me) || Rest.StartsWith(TEXT("Buggy"))) return false; // some cars borrow the buggy's
		if (Rest.StartsWith(TEXT("Monster"))) return true;
		for (const FName Other : FCarModel::Ready()) if (Rest.StartsWith(Other.ToString())) return true;
	}
	return false;
}

bool FRoundArt::Comes(const ARoundGame& Round, const FPropArt& Art, FName Piece)
{
	const FString Name = Piece.ToString();
	// Nobody shoots on tower defense's islands.
	if (Round.bStage && Round.Arms() && &Round.Arms()->Art() == &Art) return false;
	// The surfers and the weapons read the same list, and each of them needs only its own part of it.
	if (Art.Has("Shark") && Art.Has("Melon"))
	{
		bool bSurfers = false;
		for (const TCHAR* Theirs : { TEXT("Melon"), TEXT("Castle"), TEXT("SneakBoard"), TEXT("Tent"), TEXT("TireLoose"), TEXT("BalloonPop"), TEXT("Nightcap"), TEXT("Zzz") }) bSurfers |= Name.StartsWith(Theirs);
		if (bSurfers == (Round.Arms() && &Round.Arms()->Art() == &Art)) return false;
	}
	return !IsNeverHere(Name, Round.MapName(), [&Art](const FString& N) { return Art.Has(FName(*N)); }) && !IsForOtherCar(Name, Round.Car() ? Round.Car()->Model().Name : FName("Buggy"));
}

bool FRoundArt::Brings(const UWorld* World)
{
	if (RoundPreload::How != RoundPreload::EHow::Round || !World) return false;
	return bool(TActorIterator<ARoundGame>(World));
}

void FRoundArt::Join(FPropArt& Art, const UWorld* World)
{
	// Before Start there is nothing to do: it goes through everyone who is there by then.
	if (!For.IsValid() || For->GetWorld() != World) return;
	FList List;
	AddPieces(*For, Art, List);
	Ask(List, FStreamableManager::DefaultAsyncLoadPriority + 1);
	if (IsOpening(World)) WaitForAll();
}

bool FRoundArt::IsOpening(const UWorld* World)
{
	return RoundPreload::How == RoundPreload::EHow::Round && WaitHow < 2 && World && World->GetTimeSeconds() <= 0.0;
}

bool FRoundArt::Soon(FPropArt& Art, FName Piece, const FString& Mesh, const UWorld* World)
{
	if (RoundPreload::How != RoundPreload::EHow::Round || !For.IsValid() || For->GetWorld() != World) return false;
	FList List;
	List.Add(Mesh);
	if (List.Paths.IsEmpty()) return false;
	Ask(List, FStreamableManager::AsyncLoadHighPriority);
	Pools.Add({ &Art, Piece });
	return true;
}

int32 FRoundArt::PoolsLeft() { return For.IsValid() && AreHere() ? Pools.Num() : 0; }

int32 FRoundArt::Left()
{
	int32 N = Pools.Num() + Unasked.Num() + Sooner.Num() + Later.Num();
	for (const TArray<FHandle>* List : { &Mine, &Heard }) for (const FHandle& H : *List) { int32 Here = 0, All = 0; H->GetLoadedCount(Here, All); N += All - Here; }
	return N;
}

void FRoundArt::Sounds(TArray<FSoftObjectPath>&& Files, int32 First)
{
	// Two maps can have exactly ten layers each and no music in common.
	if (HeardOf == Files) return;
	ForgetSounds();
	HeardOf = Files;
	Unasked = MoveTemp(Files);
	if (First <= 0) return;
	if (const FHandle H = UAssetManager::GetStreamableManager().RequestAsyncLoad(TArray<FSoftObjectPath>(Unasked.GetData(), First), FStreamableDelegate(), FStreamableManager::AsyncLoadHighPriority)) Heard.Add(H);
	Unasked.RemoveAt(0, First);
}

void FRoundArt::PrewarmCrowd(FName Map)
{
	if (RoundPreload::How != RoundPreload::EHow::Round || Map.IsNone()) return;
	if (const FHandle H = RequestCrowdAsync(Map); H && !FPhoneQuickStart::KeepMemory()) Crowd = H;
}

void FRoundArt::FetchCrowd(FName Map)
{
	if (RoundPreload::How != RoundPreload::EHow::Round) return;
	ActiveCrowdMap = Map;
	const FHandle H = RequestCrowdAsync(Map);
	if (H)
	{
		if (!H->HasLoadCompleted()) H->WaitUntilComplete();
		Crowd = H;
		// Crowd has a separate handle, so WantShaders never sees these meshes through Mine.
		if (FShaderPrep::bOn && (FShaderPrep::bCrowd || FPhoneQuickStart::FastShaders()))
		{
			TArray<UObject*> Loaded;
			H->GetLoadedAssets(Loaded);
			FShaderPrep::Want(Loaded);
		}
	}
}

void FRoundArt::Stage(ARoundGame& Round, const TArray<FString>& Things)
{
	if (RoundPreload::How != RoundPreload::EHow::Round) return;
	if (!Ticking.IsValid()) Ticking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	Last.Append(MoveTemp(Mine)); Mine.Reset(); Told = 0; Pools.Reset(); Sooner.Reset(); Later.Reset();
	// It says by itself which towers can merge, and its screens bring their own pictures.
	bMerges = bCards = true; ToldAhead.Reset();
	For = &Round; Began = FPlatformTime::Seconds(); LastCount = 0;
	if (RoundWorld.Get() != Round.GetWorld()) { Sign::LetGo(); RoundWorld = Round.GetWorld(); }
	FMergedArt::ReadModels();
	FList List;
	for (const FString& T : Things) List.Add(T);
	for (const FString& Paint : FTowerFade::Paints()) List.Add(Paint + TEXT(".") + FPackageName::GetShortName(Paint));
	for (const TCHAR* M : { TEXT("MI_GhostYes"), TEXT("MI_GhostNo"), TEXT("PM_Wood"), TEXT("M_Puff"), TEXT("M_Atlas"), TEXT("M_Haze"), TEXT("M_Mist"), TEXT("M_Disc"), TEXT("M_Drop") }) List.Add(TEXT("Art/Materials"), M);
	for (const FString& Name : RoundPreload::NamesIn(TEXT("Effects"))) List.Add(TEXT("Art/Effects"), Name);
	Ask(List, FStreamableManager::DefaultAsyncLoadPriority + 1);
	PrewarmCrowd("Coast"); // the clothes they wear on every island
}

void FRoundArt::Ahead(const ARoundGame& Round, const TArray<FString>& Things)
{
	if (RoundPreload::How != RoundPreload::EHow::Round || For.Get() != &Round) return;
	FList List;
	for (const FString& T : Things) { bool bKnown = false; ToldAhead.Add(T, &bKnown); if (!bKnown) List.Add(T); }
	Ask(List, FStreamableManager::DefaultAsyncLoadPriority + 1);
}

void FRoundArt::Merging(const ARoundGame& Round, FName Merged)
{
	if ((bMerges && !Round.bStage) || For.Get() != &Round) return;
	TArray<FString> Parts;
	FMergedArt::ArtOf({ Merged }, Parts);
	FList List;
	for (const FString& P : Parts) List.Add(P);
	List.Add(TEXT("Art/Towers/Bases"), TEXT("TowerBase_") + Round.MapName().ToString() + TEXT("Wide"));
	const int32 Before = Mine.Num();
	Ask(List, FStreamableManager::AsyncLoadHighPriority);
	if (Mine.Num() > Before) Mine.Last()->WaitUntilComplete();
}

void FRoundArt::Start(ARoundGame& Round)
{
	if (RoundPreload::How != RoundPreload::EHow::Round) { Mine.Reset(); Told = 0; Last.Reset(); Crowd.Reset(); Pools.Reset(); Sooner.Reset(); Later.Reset(); ForgetSounds(); FastWorld.Reset(); return; }
	if (!Ticking.IsValid()) Ticking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	const bool bDeferBlocking = FPhoneQuickStart::DeferTitle() && Round.Mood >= 2;
	const FName CarNow = Round.Car() ? Round.Car()->Model().Name : FName("Buggy");
	if (FPhoneQuickStart::KeepMemory() && !bDeferBlocking
		&& FastWorld.Get() == Round.GetWorld() && FastMap == Round.MapName() && FastCar == CarNow && FastKinds == Round.TowerKinds()
		&& Mine.Num() > 0 && AreHere() && Pools.IsEmpty())
	{
		bMerges = bOneMerge = bCards = false; NextMergeLook = 0.0;
		For = &Round; Began = 0.0;
		return;
	}
	// Again on the same level: keep what is here until the new list is complete, because most of it is the same.
	Last.Append(MoveTemp(Mine)); Mine.Reset(); Told = 0; Pools.Reset(); Sooner.Reset(); Later.Reset();
	bMerges = bOneMerge = bCards = false; NextMergeLook = 0.0;
	For = &Round; Began = FPlatformTime::Seconds(); LastCount = 0;
	if (RoundWorld.Get() != Round.GetWorld()) { Sign::LetGo(); RoundWorld = Round.GetWorld(); } // those that this round shows too are still held by the last one's list
	const FString Map = Round.MapName().ToString();

	// Reading all the clip tracks on the first merge offer can stall the fight.
	// Do that during loading for rounds that allow a merge, but leave the actual
	// meshes to AskOneMerge so we still load only the pair the player builds.
	if (!bDeferBlocking && WaitHow < 2 && (FMerged::bAnyRound || MergedTowers::IsLucky(Round))) FMergedArt::ReadModels();

	// First what can be on the screen within seconds: a tower to place, and what it stands on.
	FList List;
	for (const FString& Paint : FTowerFade::Paints()) List.Add(Paint + TEXT(".") + FPackageName::GetShortName(Paint));
	for (const TCHAR* M : { TEXT("MI_GhostYes"), TEXT("MI_GhostNo"), TEXT("PM_Wood"), TEXT("M_Puff"), TEXT("M_Atlas"), TEXT("MI_Marine_enamel"), TEXT("M_Haze"), TEXT("M_Disc") }) List.Add(TEXT("Art/Materials"), M);
	// Command-line switches are applied after the first round begins. Warm their optional
	// paints with the round so the first distant surfer or shot doesn't wait for disk.
	FString On, Compare;
	FParse::Value(FCommandLine::Get(), TEXT("SpeedOn="), On);
	FParse::Value(FCommandLine::Get(), TEXT("SpeedCompare="), Compare);
	const auto Wants = [&](const TCHAR* Key) { return On.Contains(Key) || Compare.Contains(Key); };
	if (FSolidPaint::bCrowd || Wants(TEXT("SolidCrowd"))) List.Add(TEXT("Art/Materials"), TEXT("M_CrowdFar"));
	if (FSolidPaint::bWeapons || Wants(TEXT("SolidWeapons")))
	{
		List.Add(TEXT("Art/Materials/Solid"), TEXT("M_Prop_Solid"));
		List.Add(TEXT("Art/Materials/Solid"), TEXT("M_PropWater_Solid"));
	}
	if (FSolidPaint::bPuffs || Wants(TEXT("SolidPuffs"))) List.Add(TEXT("Art/Materials/Solid"), TEXT("M_Puff_Solid"));
	for (const TCHAR* Shape : { TEXT("Cube"), TEXT("Sphere"), TEXT("Cylinder"), TEXT("Plane"), TEXT("Cone") }) List.Add(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Shape, Shape));
	List.Add(TEXT("Art/Towers/Bases"), TEXT("TowerBase_") + Map);
	TArray<FString> Parts;
	for (const FName K : Round.TowerKinds()) ATowerActor::ArtOf(K, Parts);
	for (const FString& P : Parts) List.Add(P);
	Ask(List, FStreamableManager::AsyncLoadHighPriority);

	// Then what the car, the surfers and the chests bring.
	const TArray<FPropArt*> Live = FPropArt::LiveIn(Round.GetWorld());
	// What stands around on the map from the first picture on. It's quicker to wait for all of them together now than for one after the other then.
	for (FPropArt* Art : Live)
		Art->Each([&](FName Piece, const FString& Mesh)
		{
			const FString Name = Piece.ToString();
			for (const TCHAR* Start : { TEXT("Find_"), TEXT("Gull"), TEXT("Nest"), TEXT("LunchHorn"), TEXT("Springboard") }) if (Name.StartsWith(Start) && Comes(Round, *Art, Piece)) { List.Add(Mesh); break; }
		});
	if (List.Paths.Num()) { Ask(List, FStreamableManager::AsyncLoadHighPriority); if (!bDeferBlocking && Mine.Num()) Mine.Last()->WaitUntilComplete(); }
	for (FPropArt* Art : Live) AddPieces(Round, *Art, List);
	for (const TCHAR* Folder : { TEXT("Items"), TEXT("Tricks"), TEXT("Effects"), TEXT("Finds") }) for (const FString& Name : RoundPreload::NamesIn(Folder)) List.Add(FString(TEXT("Art/")) + Folder, Name);
	Ask(List, FStreamableManager::DefaultAsyncLoadPriority + 1);

	// Last the pictures of the screens.
	AskScreens([&](const FString& Name) { return !IsNotForRounds(Name, Map) && !IsOtherTowersPicture(Name, Round.TowerKinds()); });
	if (!bDeferBlocking && WaitHow < 2)
	{
		WaitForAll();
		FastWorld = Round.GetWorld();
		FastMap = Round.MapName();
		FastCar = CarNow;
		FastKinds = Round.TowerKinds();
	}
	else
	{
		FastWorld.Reset();
	}
}

namespace
{
	void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "LoadFewAtOnce";
		Sw.Category = TEXT("Optimizations");
		Sw.Title = TEXT("OPT: A round asks for its long loading lists 64 files at a time");
		Sw.Choices = { { TEXT("64 at a time"), 0.f }, { TEXT("All at once"), 1.f } };
		Sw.bOptimization = true;
		Sw.Apply = [](float Val) { AtOnce = Val > 0.5f ? MAX_int32 : Few; };

		FSpeedSwitch& First = FSpeedSwitches::All().AddDefaulted_GetRef();
		First.Key = "LoadBeforeStart";
		First.Category = TEXT("Optimizations");
		First.Title = TEXT("OPT: A round's things and sounds are here before its first picture (from the next map on)");
		First.Choices = { { TEXT("All of them"), 0.f }, { TEXT("While you already drive"), 2.f }, { TEXT("All but the screens' pictures"), 1.f } };
		First.bOptimization = true;
		First.Apply = [](float Val) { WaitHow = FMath::RoundToInt(Val); };
		// The command line's switches are applied once a level has begun to play, and by then this round has loaded. So the first level reads this one here.
		int32 Asked = 0;
		if (FString Off; FParse::Value(FCommandLine::Get(), TEXT("SpeedOff="), Off))
		{
			TArray<FString> Keys;
			Off.ParseIntoArray(Keys, TEXT("+"));
			for (const FString& Key : Keys) if (Key.Equals(TEXT("LoadBeforeStart"), ESearchCase::IgnoreCase) || Key.Equals(TEXT("all"), ESearchCase::IgnoreCase)) Asked = 2;
		}
		if (FParse::Value(FCommandLine::Get(), TEXT("LoadFirst="), Asked) || Asked) WaitHow = Asked;
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find it.
	FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}
