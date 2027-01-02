#include "Crowd.h"
#include "HeightOccluder.h"
#include "PhoneCpu.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhonePoseCache.h"
#include "PhoneQuickStart.h"
#include "PhoneUnseen.h"
#include "Misc/ConfigCacheIni.h"
#include "GameSettings.h"
#include "BreakingWaves.h"
#include "TowerSquares.h"
#include "Arsenal.h"
#include "CrowdClothes.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BossMoves.h"
#include "Endless.h"
#include "FastMode.h"
#include "MaxAct.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "DamFinale.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "StaticMeshResources.h"
#include "Engine/World.h"
#include "Finds.h"
#include "FxField.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "MapTrick.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "MovingWater.h"
#include "Nonstop.h"
#include "NorbertAct.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "SeeCar.h"
#include "SoftSpots.h"
#include "SpeedSwitches.h"
#include "SmallSurprises.h"
#include "SpeedSwitches.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TowerActor.h"
#include "Trucks.h"
#include "ViewCull.h"
#include "Misc/ScopeExit.h"
#include "WeaponAlienAbduction.h"
#include "WeaponMapShow.h"
#include "WeaponClear.h"
#include "WeaponShow.h"
#include "WeaponStormGrid.h"

namespace
{
	/** What every move is called in the art, best match first. Not every enemy has every move. */
	const TCHAR* ClipNames[] = { TEXT("Run|Fly|Shuffle|Walk|Drive"), TEXT("Idle"), TEXT("Attack|Smash|Ram"), TEXT("Hit"), TEXT("Slide|Tumble|Fall|Hit"), TEXT("GetUp"), TEXT("Ride|Tumble|Fall|Hit"),
		TEXT("Wipeout_A|Wipeout|Crash|Burst|Breakdown"), TEXT("Wipeout_B|Wipeout_A|Wipeout|Crash|Burst|Breakdown"), TEXT("Wipeout_C|Wipeout_A|Wipeout|Crash|Burst|Breakdown"), TEXT("Cheer"),
		TEXT("Entrance"), TEXT("Doors_Open|Block"), TEXT("Doors_Drop_Loop|Block_Loop"), TEXT("Doors_Close"), TEXT("Stunned"),
		TEXT("Surfer_Spun|Breaker_Spun|Tumble|Fall|Hit"), TEXT("Surfer_Bubble|Breaker_Bubble|Tumble|Fall|Hit"), TEXT("Surfer_Dropped|Breaker_Spun|Tumble|Fall|Hit"), TEXT("Surfer_Blasted|Breaker_Blasted|Tumble|Fall|Hit"), TEXT("Surfer_HotFeet|Breaker_HotFeet"), TEXT("Surfer_Loud|Breaker_Headbang|Hit"), TEXT("Surfer_Dance_Point|Breaker_Ballet|Cheer|Idle"), TEXT("Surfer_Dance_Swim|Breaker_Ballet|Cheer|Idle"), TEXT("Surfer_Dance_Twist|Breaker_Ballet|Cheer|Idle"), TEXT("Surfer_Dragged|Breaker_Dragged|Slide|Tumble|Fall|Hit"), TEXT("Surfer_Swatted|Breaker_Swatted|Hit"), TEXT("Surfer_Stuffed"), TEXT("Surfer_StadiumWave|Ride|Tumble|Fall|Hit"),
		TEXT("Surfer_Cling_Toe|Breaker_Cling|Tumble|Fall|Hit"), TEXT("Surfer_Cling_Shorts|Breaker_Cling|Tumble|Fall|Hit"), TEXT("Surfer_Plop|Tumble|Fall|Hit"), TEXT("Spare_Catch|Hit"), TEXT("Spare_Run|Run"), TEXT("Spare_Boo|Hit"),
		TEXT("Surfer_Gulped|Tumble|Fall|Hit"), TEXT("Surfer_Burped|Tumble|Fall|Hit"), TEXT("Surfer_Boing|Tumble|Fall|Hit"), TEXT("Surfer_Boing_Wrap|Tumble|Fall|Hit"),
		TEXT("Surfer_Conga|Breaker_Conga|Cheer|Idle"), TEXT("Surfer_Conga_First|Breaker_Conga|Cheer|Idle"),
		TEXT("Surfer_Juggled|Tumble|Fall|Hit"), TEXT("Surfer_Thrown|Tumble|Fall|Hit"), TEXT("Surfer_Huddled|Idle"), TEXT("Surfer_Wrapped|Tumble|Fall|Hit"),
		TEXT("Surfer_Achoo|Hit"), TEXT("Surfer_Admire|Hit"), TEXT("Surfer_Dazzled|Hit"), TEXT("Surfer_Robbed|Hit"), TEXT("Surfer_ChaseBoard|Run"), TEXT("Surfer_ChaseFist|Run"),
		TEXT("Surfer_BobRide|Ride|Tumble|Fall|Hit"), TEXT("Surfer_CamelSpin|Surfer_Spun|Breaker_Spun|Tumble|Fall|Hit"), TEXT("Surfer_Pirouette|Breaker_Ballet|Tumble|Fall|Hit"), TEXT("Surfer_Kart|Kart|Tumble|Fall|Hit"), TEXT("Surfer_PitStop|KartPitStop|Breaker_HotFeet|Hit"),
		TEXT("Surfer_Hop|Surfer_HotFeet|Breaker_HotFeet"),
		TEXT("Surfer_Drift|Surfer_BobRide|Tumble|Fall|Hit"), TEXT("Surfer_DriftDown|Surfer_Dropped|Breaker_Spun|Tumble|Fall|Hit"), TEXT("Surfer_WhichWay|Stunned|Hit"), TEXT("Surfer_Bonk|Surfer_Swatted|Breaker_Swatted|Hit"),
		TEXT("Caught"), TEXT("Guilty"), TEXT("Shaken"), TEXT("Trapped"), TEXT("Scrubbed"), TEXT("Lick"), TEXT("LickStuck"), TEXT("LickFree"), TEXT("Souvenir"), TEXT("Wash"), TEXT("Refuse"),
		TEXT("Surfer_Baled"),
		TEXT("ShirtOn|Fall|Tumble|Cheer|Hit"), TEXT("ShirtProud|Crash|Cheer|Idle"),
		TEXT("Grabbed"), TEXT("Carried"), TEXT("Tossed"), TEXT("Flying"), TEXT("Wrestled"),
		TEXT("Lunch_Sit"), TEXT("Lunch_Chew"), TEXT("Lunch_ChewFast"), TEXT("Lunch_GetUp"), TEXT("Mirage_Dive"), TEXT("Mirage_Stuck"), TEXT("Mirage_Out"),
		TEXT("Dash"), TEXT("Crash"), TEXT("Take_Off"), TEXT("Dive"), TEXT("Pop"), TEXT("Big_Wave"), TEXT("Drop"), TEXT("Tantrum"),
		TEXT("Surfer_Tug|Attack|Idle"),
		TEXT("Surfer_SlushCaught"), TEXT("Surfer_SlushStuck"), TEXT("Surfer_Hugged"), TEXT("Surfer_Charged"), TEXT("Surfer_Cling"), TEXT("Surfer_LightWalk"), TEXT("Surfer_LightFly"), TEXT("Surfer_LightZap"),
		TEXT("Surfer_BallThrow"), TEXT("Surfer_Dunked"), TEXT("Surfer_FlumeRide"), TEXT("Surfer_FlumeOut"), TEXT("Surfer_Look"), TEXT("Surfer_Copycat"), TEXT("Surfer_Jackpot"),
		TEXT("Surfer_IcePop_Freeze"), TEXT("Surfer_IcePop"), TEXT("Surfer_IcePop_Bump") };
	static_assert(UE_ARRAY_COUNT(ClipNames) == (int32)ESurferClip::Num, "Every ESurferClip needs its names in the art here, in the same order.");
	struct FWays { const TCHAR* Kind; float Lands, Wide, Kick, Lasts, Stride = 0.f, Breaks = 0.f, Stand = 0.f; };
	const FWays Ways[] = { { TEXT("SmallSurfer"), 0.4f, 0.75f, 1.f, 1.5f }, { TEXT("TowerBreaker"), 0.8f, 1.6f, 0.6f, 1.25f }, { TEXT("CarHunter"), 0.4f, 2.4f, 0.45f, 2.2f }, { TEXT("KiteSurfer"), 0.533f, 2.8f, 0.4f, 2.1f }, { TEXT("CrowdCarrier"), 0.667f, 2.6f, 0.f, 2.1f },
		{ TEXT("RubberSurfer"), 0.667f, 1.25f, 0.f, 2.4f }, { TEXT("SurferLeader"), 0.667f, 1.25f, 0.f, 2.1f },
		{ TEXT("WorriedMum"), 0.6f, 1.5f, 0.f, 2.8f }, { TEXT("MelonDad"), 0.667f, 1.6f, 0.f, 3.3f }, { TEXT("Lullaby"), 0.667f, 1.5f, 0.f, 3.3f, 2.9f }, { TEXT("Builder"), 0.6f, 1.25f, 0.f, 2.8f, 4.f }, { TEXT("Twins"), 0.667f, 1.25f, 0.f, 3.2f, 4.f }, { TEXT("BalloonSeller"), 0.533f, 1.6f, 0.f, 3.4f }, { TEXT("TireRoller"), 0.133f, 1.8f, 0.f, 3.9f, 6.46f }, { TEXT("Beachcomber"), 0.533f, 1.6f, 0.f, 3.6f, 3.f }, { TEXT("Sneak"), 0.567f, 1.4f, 0.f, 3.f, 3.f }, { TEXT("Hitchhiker"), 0.4f, 1.4f, 0.f, 3.4f, 4.f },
		{ TEXT("SurfVan"), 1.233f, 8.f, 0.f, 5.2f, 11.f, 1.f }, { TEXT("BoardGiant"), 1.533f, 8.f, 0.f, 6.f },
		{ TEXT("KiteCaptain"), 1.433f, 8.f, 0.f, 8.5f, 0.f, 1.933f }, { TEXT("SharkRider"), 1.033f, 8.f, 0.f, 7.6f, 0.f, 1.333f, 160.f }, { TEXT("SurferKing"), 0.867f, 8.f, 0.f, 9.f, 0.f, 3.067f, 420.f } };
	constexpr float KiteHeight = 330.f;    // cm between the ground and a flyer's board
	constexpr float CaptainHeight = 430.f; // the same for the kite captain, whose manta hangs lower than a board
	float FlyHeight(const FSurfer& S) { return S.Info->bBoss ? CaptainHeight : KiteHeight; }
	constexpr float LaneHalf = 460.f;      // cm either side of the road's middle
	constexpr float Personal = 95.f;       // cm surfers like to keep between them
	constexpr float TankRing = 1460.f;     // where they stand to hit the tank
	constexpr float SlotWidth = 118.f;
}

int32 ACrowd::MostAtOnce()
{
	if (MostHere > 0) return MostHere;
	const FGameData& D = FGameData::Get();
	// Only a phone has this line, in IOSGame.ini. Without it nothing changes.
	static const int32 Phone = [] { int32 N = 0; if (GConfig) GConfig->GetInt(TEXT("WipeoutBuggy.Picture"), TEXT("MostSurfers"), N, GGameIni); return N > 0 ? N : MAX_int32; }();
	return FMath::Min3(Phone, FPhoneHeat::Surfers(), FMath::RoundToInt(FFastMode::IsEnabled() ? FMath::Min(D.Rule("MostEnemiesAlive"), D.Rule("MostEnemiesFast")) : D.Rule("MostEnemiesAlive")));
}

ACrowd::ACrowd()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ACrowd::EndPlay(const EEndPlayReason::Type Reason)
{
	Newer.Detach();
	Special.Detach();
	Fresh.Detach();
	ActivePools.Reset();
	bPoolsBound = false;
	Super::EndPlay(Reason);
}

void ACrowd::ForEachCrowdPool(TFunctionRef<void(FInstancePool&)> Fn)
{
	for (FKind& KindItem : Kinds) for (FLook& LookItem : KindItem.Looks) for (FInstancePool& PoolItem : LookItem.Pools) Fn(PoolItem);
	for (FKind& KindItem : Kinds) for (FInstancePool& KitPool : KindItem.Kit) Fn(KitPool);
	for (FKind& KindItem : Kinds) Fn(KindItem.Shade);
	Fn(Suit);
	for (auto& Flavor : PopSuits) for (FInstancePool& P : Flavor) Fn(P);
	for (FInstancePool& WornPool : WornBits) Fn(WornPool);
	for (auto& Three : PropBits) for (FInstancePool& PropPool : Three) Fn(PropPool);
	Newer.Dress.ForEachPool(Fn);
	Special.ForEachPool(Fn);
	Fn(StandInBlobs);
	Fn(StandInCards);
}

void ACrowd::BindAllCrowdPools()
{
	ActivePools.Reset();
	bLastHideEmpty = FViewCull::bHideEmptyPools;
	bLastUnregEmpty = FInstancePool::bUnregEmpty;
	ForEachCrowdPool([this](FInstancePool& PoolItem)
	{
		PoolItem.BindActiveList(&ActivePools);
		if (!PoolItem.Mesh) return;
		if (!PoolItem.HasShownInstances() && PoolItem.Num() == 0 && !PoolItem.IsDormant())
		{
			PoolItem.End();
		}
		if (!PoolItem.IsDormant())
		{
			PoolItem.MarkActive();
		}
	});
	bPoolsBound = true;
}

void ACrowd::SyncActivePools()
{
	if (!bActivePools)
	{
		ActivePools.Reset();
		ForEachCrowdPool([](FInstancePool& PoolItem) { PoolItem.MarkInactive(); });
		return;
	}
	ActivePools.Reset();
	bLastHideEmpty = FViewCull::bHideEmptyPools;
	bLastUnregEmpty = FInstancePool::bUnregEmpty;
	ForEachCrowdPool([this](FInstancePool& PoolItem)
	{
		PoolItem.BindActiveList(&ActivePools);
		if (PoolItem.Mesh && !PoolItem.IsDormant())
		{
			PoolItem.MarkActive();
		}
	});
	bPoolsBound = true;
}

void ACrowd::BeginCrowdDrawPools(bool bHoldFar)
{
	EnsureStandInPools();
	if (!bActivePools)
	{
		ForEachCrowdPool([bHoldFar](FInstancePool& PoolItem) { if (!PoolItem.IsFarHeld(bHoldFar)) PoolItem.Begin(); });
		return;
	}
	if (!bPoolsBound) BindAllCrowdPools();
	const bool bHideNow = FViewCull::bHideEmptyPools;
	const bool bUnregNow = FInstancePool::bUnregEmpty;
	if (bHideNow != bLastHideEmpty || bUnregNow != bLastUnregEmpty)
	{
		bLastHideEmpty = bHideNow;
		bLastUnregEmpty = bUnregNow;
		ForEachCrowdPool([](FInstancePool& PoolItem)
		{
			if (!PoolItem.IsInActiveList() && PoolItem.Mesh)
			{
				PoolItem.End();
				if (!PoolItem.IsDormant()) PoolItem.MarkActive();
			}
		});
	}
	for (FInstancePool* PoolPtr : ActivePools) if (!PoolPtr->IsFarHeld(bHoldFar)) PoolPtr->Begin();
}

void ACrowd::EndCrowdDrawPools(bool bHoldFar)
{
	if (!bActivePools)
	{
		ForEachCrowdPool([bHoldFar](FInstancePool& PoolItem) { if (!PoolItem.IsFarHeld(bHoldFar)) PoolItem.End(); });
		Special.EndDrawPropsOnly();
		return;
	}
	for (int32 PoolIdx = ActivePools.Num() - 1; PoolIdx >= 0; --PoolIdx)
	{
		FInstancePool* PoolPtr = ActivePools[PoolIdx];
		if (PoolPtr->IsFarHeld(bHoldFar)) continue;
		PoolPtr->End();
		if (PoolPtr->IsDormant())
		{
			PoolPtr->MarkInactive();
			ActivePools.RemoveAtSwap(PoolIdx, EAllowShrinking::No);
		}
	}
	Special.EndDrawPropsOnly();
}

void ACrowd::GlideBetween(float Share)
{
	if (!bActivePools)
	{
		ForEachCrowdPool([Share](FInstancePool& PoolItem) { PoolItem.GlideBetween(Share); });
		return;
	}
	for (FInstancePool* PoolPtr : ActivePools) PoolPtr->GlideBetween(Share);
}

int32 ACrowd::KindOf(FName Enemy) const
{
	const int32 K = Kinds.IndexOfByPredicate([&](const FKind& X) { return X.Name == Enemy; });
	return FMath::Max(K, 0); // no model yet: a normal surfer stands in
}

void ACrowd::LoadClips()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* All = nullptr;
	Kinds.Reset();
	Kinds.AddDefaulted_GetRef().Name = "Surfer"; // always the first
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/crowd.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("kinds"), All)) return;
	for (const auto& Pair : (*All)->Values)
	{
		const FString Called(Pair.Key);
		const TSharedPtr<FJsonObject> From = Pair.Value->AsObject(), Moves = From->GetObjectField(TEXT("clips"));
		FKind& K = Called == TEXT("Surfer") ? Kinds[0] : Kinds.AddDefaulted_GetRef();
		K.Name = FName(*Called);
		for (const FWays& W : Ways) if (Called == W.Kind) { K.Lands = W.Lands; K.Wide = W.Wide; K.Kick = W.Kick; K.Lasts = W.Lasts; K.Stride = W.Stride; K.Breaks = W.Breaks; K.Stand = W.Stand; }
		for (const TSharedPtr<FJsonValue>& V : From->GetArrayField(TEXT("looks"))) K.LookNames.Add(V->AsObject()->GetStringField(TEXT("name")));
		for (int32 i = 0; i < (int32)ESurferClip::Num; ++i)
		{
			TArray<FString> Names;
			FString(ClipNames[i]).ParseIntoArray(Names, TEXT("|"));
			const TSharedPtr<FJsonObject>* C = nullptr;
			for (const FString& N : Names) if (Moves->TryGetObjectField(N, C)) break;
			if (!C) { K.Clips[i] = i ? K.Clips[0] : FClip(); K.Clips[i].bReal = false; continue; }
			K.Clips[i] = { (float)(*C)->GetNumberField(TEXT("start")), (float)(*C)->GetNumberField(TEXT("count")), (float)(*C)->GetNumberField(TEXT("fps")), (*C)->GetBoolField(TEXT("loop")), true };
		}
		const TArray<TSharedPtr<FJsonValue>>* Hats = nullptr;
		if (From->TryGetArrayField(TEXT("hat"), Hats)) for (int32 i = 0; i + 7 < Hats->Num(); i += 8)
		{
			const auto N = [&](int32 k) { return (*Hats)[i + k]->AsNumber(); };
			K.Hats.Add(FTransform(FQuat(N(3), N(4), N(5), N(6)), FVector(N(0), N(1), N(2)), FVector(N(7))));
		}
		const TSharedPtr<FJsonObject>* Own = nullptr;
		if (From->TryGetObjectField(TEXT("towers"), Own))
		{
			K.Towers = { (float)(*Own)->GetNumberField(TEXT("globe")), (float)(*Own)->GetNumberField(TEXT("cone")), (float)(*Own)->GetNumberField(TEXT("phony")) };
			(*Own)->TryGetNumberField(TEXT("wrestle"), K.Towers.Wrestle);
		}
		if (From->TryGetObjectField(TEXT("wears"), Own)) for (const auto& Thing : (*Own)->Values)
		{
			const TSharedPtr<FJsonObject> T = Thing.Value->AsObject();
			const FString During = T->GetStringField(TEXT("clip"));
			FKind::FWorn& W = K.Worn.Add(FName(*Thing.Key));
			for (int32 i = 0; i < (int32)ESurferClip::Num; ++i) if (During == ClipNames[i]) W.Clip = (ESurferClip)i;
			const TArray<TSharedPtr<FJsonValue>>& At = T->GetArrayField(TEXT("at"));
			for (int32 i = 0; i + 7 < At.Num(); i += 8)
			{
				const auto N = [&](int32 k) { return At[i + k]->AsNumber(); };
				W.At.Add(FTransform(FQuat(N(3), N(4), N(5), N(6)), FVector(N(0), N(1), N(2)), FVector(N(7))));
			}
		}
	}
}

bool ACrowd::Hat(const FSurfer& S, FTransform& Out) const
{
	if (Fresh.Hat(S, Out)) return true;
	const FKind& K = Kind(S);
	if (K.Hats.IsEmpty()) return false;
	// The same moment of both clips as in Draw.
	const auto At = [&K](ESurferClip Clip, float Time)
	{
		const FClip& C = K.Clips[(int32)Clip];
		const float Last = FMath::Max(C.Count - 1.f, 0.f), T = C.Start + (C.bLoop ? FMath::Fmod(Time * C.Fps, FMath::Max(Last, 1.f)) : FMath::Min(Time * C.Fps, Last));
		const int32 F = FMath::Clamp(FMath::FloorToInt(T), 0, K.Hats.Num() - 1);
		FTransform X;
		X.Blend(K.Hats[F], K.Hats[FMath::Min(F + 1, K.Hats.Num() - 1)], T - F);
		return X;
	};
	Out.Blend(At(S.LastClip, S.LastClipTime), At(S.Clip, S.ClipTime), S.ClipBlend);
	return true;
}

bool ACrowd::Wears(const FSurfer& S, FName Thing, FTransform& Out) const
{
	if (Fresh.IsInside(S)) return Fresh.Wears(S, Thing, Out);
	const FKind& K = Kind(S);
	const FKind::FWorn* W = K.Worn.Find(Thing);
	if (!W || W->At.IsEmpty() || S.Clip != W->Clip) return false;
	const FClip& C = K.Clips[(int32)S.Clip];
	const float Last = FMath::Max(C.Count - 1.f, 0.f), T = C.bLoop ? FMath::Fmod(S.ClipTime * C.Fps, FMath::Max(Last, 1.f)) : FMath::Min(S.ClipTime * C.Fps, Last);
	const int32 F = FMath::Clamp(FMath::FloorToInt(T), 0, W->At.Num() - 1);
	Out.Blend(W->At[F], W->At[FMath::Min(F + 1, W->At.Num() - 1)], T - F);
	Out.SetScale3D(Out.GetScale3D() * FMath::Max(S.ClipBlend, 0.05f)); // it grows while they slide into the move
	Out = Out * FTransform(FQuat(FRotator(0, S.Yaw - 90.f, 0)), S.Pos, FVector(S.Size));
	return true;
}

void ACrowd::Pose(FSurfer& S, ESurferClip Clip, float Time, bool bCut)
{
	(S.Mood == ESurferMood::Held ? S.HoldClip : S.StopClip) = Clip;
	Play(S, Clip, 0.f);
	S.ClipTime = Time;
	if (bCut) { S.ClipBlend = 1.f; S.Was = S.Pos; S.WasYaw = S.Yaw; }
}

void ACrowd::SyncExtraShadows()
{
	for (UInstancedStaticMeshComponent* C : ExtraShadowPools)
		if (C) C->SetCastShadow(!bTrimExtraShadows);
}

void ACrowd::SyncShadowStandIns()
{
	for (FKind& K : Kinds)
	{
		if (!K.Shade.Mesh) continue;
		K.Shade.Mesh->SetCastShadow(bShadowStandIns);
		for (FLook& O : K.Looks) for (int32 L = 0; L < 3; ++L) if (O.Pools[L].Mesh) O.Pools[L].Mesh->SetCastShadow(!bShadowStandIns);
	}
}

void ACrowd::Setup(ARoundGame* InRound, const FRoadMap* InMap)
{
	ActivePools.Reset();
	bPoolsBound = false;
	bArtReady = false;
	Round = InRound;
	Map = InMap;
	ExtraShadowPools.Reset();
	Dice.Initialize(Round->Seed());
	LoadClips();
	Grid.Load(Map->Name, Map->Tank);
	MeasureRoads();
	TArray<FString> AllLooks, BossLooks;
	for (const FKind& K : Kinds) { AllLooks.Append(K.LookNames); if (FGameData::Get().Enemy(K.Name).bBoss) BossLooks.Append(K.LookNames); }
	FCrowdClothes::Begin(Map->Name, AllLooks, BossLooks);
	// On phone quick-start, opening onto the Title screen defers blocking crowd loads & ISM pool creation until a round starts,
	// while kicking off a non-blocking background prewarm so the Title screen appears right away.
	if (FPhoneQuickStart::DeferTitle() && Round && Round->Mood >= 2)
	{
		FRoundArt::PrewarmCrowd(Map->Name);
		return;
	}
	EnsureArtReady();
}

void ACrowd::EnsureArtReady()
{
	if (bArtReady || !Round || !Map) return;
	bArtReady = true;
	const auto LoadCrowdMesh = [](const FString& AssetName) -> UStaticMesh*
	{
		const FString Pkg = TEXT("/Game/Art/Crowd/") + AssetName;
		if (!FPackageName::DoesPackageExist(Pkg)) return nullptr;
		return Cast<UStaticMesh>(FSoftObjectPath(Pkg + TEXT(".") + AssetName).TryLoad());
	};
	FRoundArt::FetchCrowd(Map->Name);
	const bool bOnlyHere = RoundPreload::How == RoundPreload::EHow::Round;
	for (FKind& K : Kinds) for (const FString& Name : K.LookNames)
	{
		// Some have a look for each kind of map. Those for the others keep their place in the list, but nobody loads them.
		if (bOnlyHere && FRoundArt::IsNeverHere(Name, Map->Name, [&K](const FString& N) { return K.LookNames.Contains(N); })) { K.Looks.AddDefaulted(); continue; }
		bool bAnyLook = false;
		const FString Dressed = FCrowdClothes::For(Name);
		for (int32 L = 0; L < 4; ++L)
		{
			UStaticMesh* M = LoadCrowdMesh(FString::Printf(TEXT("%s_%d"), *Dressed, L));
			if (L == 0 && !M) break;
			if (L == 0) { K.Looks.AddDefaulted(); bAnyLook = true; }
			if (L == 0 && M && K.Looks.Num() == 1 && FGameData::Get().Enemy(K.Name).bBoss) if (const FStaticMeshRenderData* Data = M->GetRenderData()) FSeeCar::Learn(K.Name, Data->Bounds.GetBox().TransformBy(FTransform(FRotator(0, -90, 0)))); // as he stands, without the room his moves need. The model faces +Y
			if (!M) continue;
			const int32 SeedCap = K.Name == "Surfer" ? (L == 0 ? 16 : L == 1 ? 24 : 48) : (L < 2 ? 4 : 8);
			UInstancedStaticMeshComponent* C = FInstancePool::Make(this, M, 9, L < 3, L < 2, SeedCap);
			C->SetWorldPositionOffsetDisableDistance(0);
			C->BoundsScale = 2.5f;
			Meshes.Add(C);
			FCrowdClothes::Keep(C, Name, L);
			K.Looks.Last().Pools[L].Mesh = C;
		}
		if (bAnyLook && !FGameData::Get().Enemy(K.Name).bBoss && !K.Looks.Last().Pools[3].Mesh)
		{
			UStaticMesh* FarMesh = nullptr;
			for (int32 Prev = 2; Prev >= 0 && !FarMesh; --Prev)
				if (K.Looks.Last().Pools[Prev].Mesh) FarMesh = K.Looks.Last().Pools[Prev].Mesh->GetStaticMesh();
			if (FarMesh)
			{
				UInstancedStaticMeshComponent* C = FInstancePool::Make(this, FarMesh, 9, !bTrimExtraShadows, false, 8);
				C->SetWorldPositionOffsetDisableDistance(0);
				C->BoundsScale = 2.5f;
				Meshes.Add(C);
				ExtraShadowPools.Add(C);
				FCrowdClothes::Keep(C, Name, 3);
				K.Looks.Last().Pools[3].Mesh = C;
			}
		}
	}
	if (UStaticMesh* M = LoadCrowdMesh(TEXT("Suit_0")))
	{
		Suit.Mesh = FInstancePool::Make(this, M, 9, true);
		Suit.Mesh->SetWorldPositionOffsetDisableDistance(0);
		Suit.Mesh->BoundsScale = 2.5f;
		Meshes.Add(Suit.Mesh);
	}
	// The giant ice pop. Without its files Popsicle shows the bar of ice from before.
	const TCHAR* PopNames[] = { TEXT("Tropical"), TEXT("Melon"), TEXT("Lagoon") };
	for (int32 i = 0; i < 3; ++i) for (int32 Far = 0; Far < 2; ++Far)
		if (UStaticMesh* M = LoadCrowdMesh(FString::Printf(TEXT("Pop_%s%s"), PopNames[i], Far ? TEXT("_Far") : TEXT(""))))
		{
			PopSuits[i][Far].Mesh = FInstancePool::Make(this, M, 9, !Far && !bTrimExtraShadows, !Far);
			if (!Far) TrackExtraShadow(PopSuits[i][Far].Mesh);
			PopSuits[i][Far].Mesh->SetWorldPositionOffsetDisableDistance(0);
			PopSuits[i][Far].Mesh->BoundsScale = 2.5f;
			Meshes.Add(PopSuits[i][Far].Mesh);
		}
	const TCHAR* WornNames[] = { TEXT("Socks"), TEXT("Note1"), TEXT("Note2"), TEXT("Note3"), TEXT("Spines") };
	for (int32 i = 0; i < UE_ARRAY_COUNT(WornNames); ++i)
		if (UStaticMesh* M = LoadCrowdMesh(FString::Printf(TEXT("Worn_%s"), WornNames[i])))
		{
			WornBits[i].Mesh = FInstancePool::Make(this, M, 9, false);
			WornBits[i].Mesh->SetWorldPositionOffsetDisableDistance(0);
			WornBits[i].Mesh->BoundsScale = 2.5f;
			Meshes.Add(WornBits[i].Mesh);
		}
	// Sandwiches and hard hats, made on the surfer's own bones
	const TCHAR* PropNames[] = { TEXT("Sandwich"), TEXT("SandwichBite"), TEXT("HardHat") };
	for (int32 i = 0; i < UE_ARRAY_COUNT(PropNames); ++i) for (int32 L = 0; L < 3; ++L)
		if (UStaticMesh* M = LoadCrowdMesh(FString::Printf(TEXT("%s_%d"), PropNames[i], L)))
		{
			const bool bHadShadow = L < 2;
			UInstancedStaticMeshComponent* C = FInstancePool::Make(this, M, 9, bHadShadow && !bTrimExtraShadows, L < 2);
			C->SetWorldPositionOffsetDisableDistance(0);
			C->BoundsScale = 2.5f;
			Meshes.Add(C);
			if (bHadShadow) ExtraShadowPools.Add(C);
			PropBits[i][L].Mesh = C;
		}
	// Someone without a mesh would be invisible, so their kind doesn't count until its art is in.
	for (int32 i = Kinds.Num() - 1; i > 0; --i) if (Kinds[i].Looks.IsEmpty()) Kinds.RemoveAt(i);
	for (FKind& K : Kinds)
	{
		if (K.Looks.IsEmpty() || FGameData::Get().Enemy(K.Name).bBoss) continue;
		const FInstancePool* Pools = K.Looks[0].Pools;
		const int32 L = Pools[2].Mesh ? 2 : Pools[1].Mesh ? 1 : 0;
		if (!Pools[L].Mesh) continue;
		UInstancedStaticMeshComponent* C = FInstancePool::Make(this, Pools[L].Mesh->GetStaticMesh(), 9, bShadowStandIns, false, K.Name == "Surfer" ? 64 : 8);
		C->SetWorldPositionOffsetDisableDistance(0);
		C->BoundsScale = 2.5f;
		C->SetHiddenInGame(true);
		C->SetCastHiddenShadow(true);
		Meshes.Add(C);
		if (!K.LookNames.IsEmpty()) FCrowdClothes::Keep(C, K.LookNames[0], L);
		K.Shade.Mesh = C;
	}
	if (bShadowStandIns) SyncShadowStandIns();
	// Tank Topps's shirts. Six of them have their own. Everybody else on foot has a surfer's bones, so a surfer's shirt follows them too.
	for (FKind& K : Kinds)
	{
		if (K.Looks.IsEmpty() || FGameData::Get().Enemy(K.Name).bBoss) continue;
		static const TSet<FName> Own = { "Surfer", "SmallSurfer", "TowerBreaker", "CarHunter", "KiteSurfer", "CrowdCarrier" };
		const FString Whose = Own.Contains(K.Name) ? K.Name.ToString() : FString(TEXT("Surfer"));
		const FString Things[] = { TEXT("Team_Shirt_") + Whose + TEXT("_0"), TEXT("Team_Shirt_") + Whose + TEXT("_1"), TEXT("Team_Shirt_") + Whose + TEXT("_2"), TEXT("Captain_Set_") + Whose + TEXT("_0"), TEXT("Shirt_Shrunk_") + Whose + TEXT("_0") };
		const FLook* Seen = K.Looks.FindByPredicate([](const FLook& O) { return O.Pools[0].Mesh != nullptr; });
		if (!Seen) continue;
		UMaterialInterface* Skin = Seen->Pools[0].Mesh->GetMaterial(0);
		for (int32 i = 0; i < UE_ARRAY_COUNT(Things); ++i)
		{
			if (K.Name == "KiteSurfer" && i == 3) continue; // no captain can see nothing
			UStaticMesh* M = LoadCrowdMesh(Things[i]);
			if (!M) { if (i == 0) break; continue; } // not imported yet
			const bool bHadShadow = i < 2;
			UInstancedStaticMeshComponent* C = FInstancePool::Make(this, M, 9, bHadShadow && !bTrimExtraShadows, i < 2);
			C->SetWorldPositionOffsetDisableDistance(0);
			C->BoundsScale = 2.5f;
			// The wearer's own material knows the picture of his movements. Only the paint is the shirt's.
			UTexture* Paint = nullptr;
			if (Skin && M->GetMaterial(0) && M->GetMaterial(0)->GetTextureParameterValue(FMaterialParameterInfo("Base"), Paint) && Paint)
			{
				UMaterialInstanceDynamic* Cloth = UMaterialInstanceDynamic::Create(Skin, C);
				Cloth->SetTextureParameterValue("Base", Paint);
				C->SetMaterial(0, Cloth);
			}
			Meshes.Add(C);
			if (bHadShadow) ExtraShadowPools.Add(C);
			K.Kit[i].Mesh = C;
		}
	}
	Newer.Setup(*this, *Round, Meshes);
	Special.Setup(*this, *Round, Newer.Dress, Meshes);
	Fresh.Setup(*this, *Round);
	// Tag far crowd LOD pools (LOD2/3) with their kind phase so phones update far crowds at 20 Hz staggered across kinds.
	for (int32 KindIdx = 0; KindIdx < Kinds.Num(); ++KindIdx)
	{
		FKind& K = Kinds[KindIdx];
		if (FGameData::Get().Enemy(K.Name).bBoss) continue;
		const uint8 Phase = uint8((KindIdx % 250) + 1);
		for (FLook& O : K.Looks)
		{
			O.Pools[2].FarGroup = Phase;
			O.Pools[3].FarGroup = Phase;
		}
		K.Kit[2].FarGroup = Phase;
	}
	for (auto& Three : PropBits) Three[2].FarGroup = 1; // Kind 0 surfers only
	BindAllCrowdPools();
}

void ACrowd::MeasureRoads()
{
	Rooms.Reset(); Levels.Reset();
	for (const FRoad& R : Map->Roads)
	{
		TArray<float>& Wide = Rooms.AddDefaulted_GetRef();
		TArray<float>& High = Levels.AddDefaulted_GetRef();
		const int32 N = R.Points.Num();
		float Z = R.StartZ * 100.f;
		int32 Tight = 0, WorstAt = 0;
		float Worst = 0.f;
		for (int32 i = 0; i < N; ++i)
		{
			// Following the road from the ship keeps this on top of bridges, and remembers their height before anyone walks below them.
			const float Before = Z;
			Z = Ground(R.At(i), Z);
			if (i && FMath::Abs(Z - Before) > Worst) { Worst = FMath::Abs(Z - Before); WorstAt = i; }
			float Most = LaneHalf;
			for (const float Way : { -1.f, 1.f })
			{
				for (float Off = 50.f; Off <= LaneHalf + 50.f; Off += 50.f)
				{
					const float H = Ground(R.At(i, Off * Way), Z);
					// Only a real drop counts. A post or a barrel beside the road is no edge.
					if (H < Z - 80.f - Off * 0.7f) { Most = FMath::Min(Most, FMath::Max(Off - 130.f, 80.f)); break; }
				}
			}
			Tight += Most < LaneHalf;
			Wide.Add(Most);
			High.Add(Z);
		}
		// They close up a few metres before a narrow stretch instead of jumping aside.
		for (int32 i = 1; i < N; ++i) Wide[i] = FMath::Min(Wide[i], Wide[i - 1] + 45.f);
		for (int32 i = N - 2; i >= 0; --i) Wide[i] = FMath::Min(Wide[i], Wide[i + 1] + 45.f);
		UE_LOG(LogTemp, Display, TEXT("Crowd: road %d is %d m long, %d m of it are narrow, the tightest spot leaves %.1f m to each side, at %d m. Largest step up or down in 1 m: %.1f m, at %d m"), R.Id, N, Tight, FMath::Min(Wide) / 100.f, Wide.Find(FMath::Min(Wide)), Worst / 100.f, WorstAt);
	}
}

void ACrowd::MeasureAgain()
{
	// Not before Setup, which measures them itself.
	if (!Map || Rooms.IsEmpty()) return;
	Heights.Reset();
	MeasureRoads();
}

void ACrowd::Clear()
{
	ForgetStep();
	Surfers.Reset(); Bosses.Reset(); bHasDyingBoss = false; IdIndex.Reset(); Cells.Reset(); WideCells.Reset(); RoadSurfers.Reset(); bRoadDirty = true; TowerSnaps.Reset(); TowerCells.Reset(); RoadTowers.Reset(); BuiltForTowers = -1; bTowersDirty = true; AirClear.Reset(); TakenSlots.Reset(); Births.Reset(); Plans.Reset();
	LiveFlyers = 0;
	Attractions.Reset(); NextAttraction = 1;
	Guesses.Reset(); GuessedFor = 0;
	Widest = 1.f;
	Workers = {};
	Now = 0.0; NextId = 1; AliveCount = 0; Swinging = 0; RiderWait = 0.0; BringBackWait = 0.5;
	// Rewinding the clock would make even an expired group from the last round joinable.
	RideGoal = FVector2f::ZeroVector; RideGoalUntil = -1.; RideGoalLeft = 0;
	NextCrestSound = NextSmallCrest = NextCrestImpact = 0.;
	if (Round) Dice.Initialize(Round->Seed());
	Waves.Reset(); Pieces.Reset();
	for (TPair<FName, float>& H : Hums) H.Value = 0.f;
	Newer.Clear();
	Special.Clear();
	Fresh.Clear();
}

void ACrowd::RestoreSurfers(TArray<FSurfer>&& Kept)
{
	ForgetStep();
	Surfers = MoveTemp(Kept);
	AliveCount = 0;
	IdIndex.Reset();
	Bosses.Reset();
	bHasDyingBoss = false;
	for (int32 i = 0; i < Surfers.Num(); ++i)
	{
		const FSurfer& S = Surfers[i];
		IdIndex.Add(S.Id, i);
		if (!S.bDead) ++AliveCount;
		if (S.Info && S.Info->bBoss) { Bosses.Add(i); if (S.bDead) bHasDyingBoss = true; }
		if (S.Id >= NextId) NextId = S.Id + 1;
	}
	FillCells();
}

int32 ACrowd::PickLook(const FSurfer& Me)
{
	// Leave out what the four closest ones wear, then take the rarest look that is left. That way twins never stand together.
	const int32 N = Kind(Me).Looks.Num();
	if (N < 2) return 0;
	TArray<int32> Count; Count.Init(0, N);
	float Near[4] = { 1e12f, 1e12f, 1e12f, 1e12f }; int32 Who[4] = { -1, -1, -1, -1 };
	for (const FSurfer& S : Surfers)
	{
		if (S.bDead || S.Kind != Me.Kind || &S == &Me) continue;
		++Count[FMath::Min(S.Model, N - 1)];
		float D = FVector::DistSquared2D(S.Pos, Me.Pos); int32 M = S.Model;
		for (int32 i = 0; i < 4; ++i) if (D < Near[i]) { Swap(D, Near[i]); Swap(M, Who[i]); }
	}
	int32 Best = 0; float Least = 1e9f;
	for (int32 k = 0; k < N; ++k)
	{
		const bool bTaken = k == Who[0] || k == Who[1] || k == Who[2] || k == Who[3];
		const float V = Count[k] + Dice.FRand() * 0.9f + (bTaken ? 1e6f : 0.f);
		if (V < Least) { Least = V; Best = k; }
	}
	return Best;
}

FSurfer& ACrowd::Spawn(FName Enemy, int32 Road, float Along, float Off, float HealthScale, float HitScale)
{
	if (!bArtReady) EnsureArtReady();
	const int32 Slot = Surfers.Num();
	FSurfer& S = Surfers.AddDefaulted_GetRef();
	S.Id = NextId++;
	IdIndex.Add(S.Id, Slot);
	bRoadDirty = true;
	S.Info = &FGameData::Get().Enemy(Enemy);
	S.Kind = KindOf(Enemy);
	S.Road = FMath::Clamp(Road, 0, Map->Roads.Num() - 1);
	S.Along = Along;
	S.Off = Off;
	if (S.Info->bBoss) { S.Off = 0.f; Bosses.Add(Slot); } // they need the whole road
	if (S.Info->bFlies) ++LiveFlyers;
	S.WantOff = FMath::Clamp(S.Off, -LaneHalf, LaneHalf);
	if (!S.Info->bFlies) S.Off = FMath::Clamp(S.Off, -Room(S.Road, Along), Room(S.Road, Along));
	S.Health = S.MaxHealth = S.Info->Health * HealthScale;
	S.Hits = HitScale;
	S.Look = Dice.FRand();
	S.Size = Dice.FRandRange(0.94f, 1.08f) * (S.Kind == 0 && S.Info->bBoss ? 3.2f : 1.f); // a boss without a model yet is at least a giant
	S.ClipTime = Dice.FRand() * 2.f;
	S.NextAttack = Now + Dice.FRand() * S.Info->AttackSeconds;
	const FRoad& R = Map->Roads[S.Road];
	const FVector2f P = R.At(Along, S.Off), F = R.Forward(Along);
	S.Yaw = S.WasYaw = FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X));
	S.Pos = FVector(P.X, P.Y, RoadGround(S.Road, Along, S.Off));
	{
		// Where the first new one of a wave really starts on each road, beside the height the road was measured at there. One line per road and wave:
		// on a mountain, a height asked from 15 m can come out far below the road.
		static TWeakObjectPtr<const ARoundGame> SaidIn;
		static TArray<int32> SaidInWave;
		if (SaidIn.Get() != Round || SaidInWave.Num() != Map->Roads.Num()) { SaidIn = Round; SaidInWave.Init(-1, Map->Roads.Num()); }
		const int32 InWave = Round ? Round->Wave() : 0;
		if (SaidInWave[S.Road] != InWave && Levels.IsValidIndex(S.Road) && Levels[S.Road].Num())
		{
			SaidInWave[S.Road] = InWave;
			const TArray<float>& RoadHigh = Levels[S.Road];
			const float RoadZ = RoadHigh[FMath::Clamp(FMath::RoundToInt(Along), 0, RoadHigh.Num() - 1)];
			UE_LOG(LogTemp, Display, TEXT("Crowd: wave %d, road %d: the first new one (%s) starts %.0f m along at %.1f m high, the road was measured at %.1f m there, %.1f m apart. StartZ %.0f m"),
				InWave, S.Road + 1, *Enemy.ToString(), Along, S.Pos.Z / 100.0, RoadZ / 100.f, (S.Pos.Z - RoadZ) / 100.0, R.StartZ);
		}
	}
	if (S.Info->bFlies) { S.Lift = FlyHeight(S); S.Pos.Z += S.Lift; }
	S.Was = S.Pos;
	S.Model = S.Info->bBoss && S.Kind ? 0 : PickLook(S);
	PlanWalk(S);
	MeasureLeft(S);
	Newer.Spawned(S);
	Special.Spawned(S);
	++AliveCount;
	return S;
}

float ACrowd::Nearest(const FSurfer& S, float Window) const
{
	const FRoad& R = Map->Roads[S.Road];
	const TArray<float>& High = Levels[S.Road];
	const int32 Last = R.Points.Num() - 1, From = FMath::Clamp(FMath::FloorToInt(S.Along - Window), 0, Last), Until = FMath::Clamp(FMath::CeilToInt(S.Along + Window), From, Last);
	const float Z = S.Pos.Z - S.Lift;
	float Best = TNumericLimits<float>::Max();
	int32 At = From;
	for (int32 i = From; i <= Until; ++i)
	{
		// Steps up to a metre and a half are just rough ground.
		const float D = FVector2f::DistSquared(R.Points[i], S.Flat()) + FMath::Square(FMath::Max(FMath::Abs(FMath::Max(High[i], AMovingWater::SwimZ) - Z) - 150.f, 0.f) * 4.f);
		if (D < Best) { Best = D; At = i; }
	}
	return (float)At;
}

float ACrowd::Ground(const FVector2f& At, float FromZ)
{
	// Heights are traced once per metre and remembered. The first surfer over a spot pays, the rest are free.
	const auto Middle = [](const float (&F)[3]) { return FMath::Max(FMath::Min(F[0], F[1]), FMath::Min(FMath::Max(F[0], F[1]), F[2])); };
	const auto Cell = [&](int32 X, int32 Y)
	{
		if (const float* H = Heights.Find(X, Y)) return *H;
		// Over a gap, looking again from the same height or lower finds the same things, as long as those are still below.
		const FIntPoint Here(X, Y);
		const FGroundHeights::FHoles* Old = Heights.Holes.Find(Here);
		if (Old && FromZ <= Old->From)
		{
			float Seen[3];
			bool bSame = true;
			for (int32 i = 0; i < 3; ++i) { Seen[i] = Old->bHit[i] ? Old->Found[i] : FromZ; bSame &= !Old->bHit[i] || Old->Found[i] < FromZ + 300.f; }
			if (bSame) return Middle(Seen);
		}
		const bool bWasHole = Old != nullptr && FromZ > Old->From;
		// The middle of three points off the grid. The gaps between a bridge's planks can lie exactly on whole metres, and a post can stand there.
		static const FVector2f Points[3] = { { 11.f, 7.f }, { 31.f, 23.f }, { -17.f, 37.f } };
		float Found[3];
		FGroundHeights::FHoles Holes;
		Holes.From = FromZ;
		bool bAll = true;
		bool bAnyHit = false;
		for (int32 i = 0; i < 3; ++i)
		{
			FHitResult Hit;
			FCollisionQueryParams Q(SCENE_QUERY_STAT(CrowdGround), true);
			const float PX = X * 100.f + Points[i].X, PY = Y * 100.f + Points[i].Y;
			const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(PX, PY, FromZ + 300.f), FVector(PX, PY, -1200.f), FCollisionObjectQueryParams(ECC_WorldStatic), Q);
			Found[i] = bHit ? (float)Hit.ImpactPoint.Z : FromZ;
			Holes.Found[i] = Found[i]; Holes.bHit[i] = bHit;
			bAll &= bHit;
			bAnyHit |= bHit;
		}
		const float Mid = Middle(Found);
		// On a repeat open-sky miss (ocean/void with rising FromZ), prove the entire sky up to 100 m completely empty
		// before raising Holes.From (a downward ray that hits a high bridge could miss a lower overhang, so only accept 0 hits).
		if (bWasHole && !bAnyHit && FromZ < 9700.f)
		{
			bool bSkyClear = true;
			for (int32 i = 0; i < 3 && bSkyClear; ++i)
			{
				FHitResult UpHit;
				FCollisionQueryParams Q(SCENE_QUERY_STAT(CrowdGround), true);
				const float PX = X * 100.f + Points[i].X, PY = Y * 100.f + Points[i].Y;
				if (GetWorld()->LineTraceSingleByObjectType(UpHit, FVector(PX, PY, 10000.f), FVector(PX, PY, FromZ + 300.f), FCollisionObjectQueryParams(ECC_WorldStatic), Q))
					bSkyClear = false;
			}
			if (bSkyClear) Holes.From = 9700.f;
		}
		// A miss can also mean that somebody looked from too low, so it only counts for others who are no higher.
		if (bAll) { Heights.Add(X, Y, Mid); Heights.Holes.Remove(Here); } else Heights.Holes.Add(Here, Holes);
		return Mid;
	};
	const float X = At.X / 100.f, Y = At.Y / 100.f;
	const int32 i = FMath::FloorToInt(X), j = FMath::FloorToInt(Y);
	float H00, H10, H01, H11;
	if (Heights.FindQuad(i, j, H00, H10, H01, H11))
		return FMath::Max(FMath::BiLerp(H00, H10, H01, H11, X - i, Y - j), AMovingWater::SwimZ);
	// Where the water is too deep to wade, they swim.
	return FMath::Max(FMath::BiLerp(Cell(i, j), Cell(i + 1, j), Cell(i, j + 1), Cell(i + 1, j + 1), X - i, Y - j), AMovingWater::SwimZ);
}

float ACrowd::VisualGround(const FVector2f& At, float FromZ)
{
	const float X = At.X / 100.f, Y = At.Y / 100.f;
	const int32 i = FMath::FloorToInt(X), j = FMath::FloorToInt(Y);
	float H00, H10, H01, H11;
	if (Heights.FindQuad(i, j, H00, H10, H01, H11))
		return FMath::Max(FMath::BiLerp(H00, H10, H01, H11, X - i, Y - j), AMovingWater::SwimZ);
	if (Grid.IsLoaded() && Grid.IsInside(At))
	{
		const float GridZ = Grid.HeightAt(At);
		if (FMath::Abs(GridZ - FromZ) <= 250.f)
			return FMath::Max(GridZ, AMovingWater::SwimZ);
	}
	return Ground(At, FromZ);
}

float ACrowd::RoadGround(int32 Road, float Along, float SideCm)
{
	const TArray<float>& High = Levels[Road];
	// A little higher than the middle of the road, because the ground can rise towards its sides.
	return Ground(Map->Roads[Road].At(Along, SideCm), High[FMath::Clamp(FMath::RoundToInt(Along), 0, High.Num() - 1)] + 100.f);
}

float ACrowd::GroundHere(const FVector2f& At)
{
	int32 Road = INDEX_NONE;
	float Along = 0.f, Best = FMath::Square(LaneHalf + 100.f);
	for (int32 i = 0; i < Map->Roads.Num(); ++i)
	{
		const float A = Map->Roads[i].Closest(At);
		if (const float D = FVector2f::DistSquared(Map->Roads[i].At(A), At); D < Best) { Best = D; Road = i; Along = A; }
	}
	if (Road != INDEX_NONE) return Ground(At, Levels[Road][FMath::Clamp(FMath::RoundToInt(Along), 0, Levels[Road].Num() - 1)] + 100.f);
	return Ground(At, FMath::Max(1500.f, Grid.HeightAt(At) + 100.f));
}

void ACrowd::FillCells()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_FillCells);
	int32 Flyers = 0;
	const auto Take = [this, &Flyers](int32 i, FVector2f& At)
	{
		const FSurfer& S = Surfers[i];
		if (S.bDead) return false;
		At = S.Flat();
		if (S.Info && S.Info->bFlies) ++Flyers;
		return true;
	};
	Cells.Fill(Surfers.Num(), Take);
	LiveFlyers = Flyers;
	WideCells.Fill(Surfers.Num(), [this](int32 i, FVector2f& At) { At = Surfers[i].Flat(); return !Surfers[i].bDead; });
	bRoadDirty = true;
}

void ACrowd::RebuildRoadSurfers() const
{
	bRoadDirty = false;
	if (!Map || Map->Roads.IsEmpty() || Surfers.IsEmpty()) { RoadSurfers.Reset(); return; }
	RoadSurfers.Fill(Map->Roads.Num(), [this](int32 r) { return FMath::FloorToInt(Map->Roads[r].Length() / FRoadBuckets::Step) + 1; }, Surfers.Num(), [this](int32 i, int32& OutRoad, float& OutAlong)
	{
		const FSurfer& S = Surfers[i];
		if (!IsFoe(S)) return false;
		OutRoad = S.Road; OutAlong = S.Along;
		return true;
	});
}

void ACrowd::Gather(const FVector2f& At, float Radius, TArray<FSurfer*>& Out)
{
	Out.Reset();
	Near(At, Radius, [&](FSurfer& S) { Out.Add(&S); });
}

TArray<FSurfer*> ACrowd::Gather(const FVector2f& At, float Radius)
{
	TArray<FSurfer*> Out;
	Gather(At, Radius, Out);
	return Out;
}

void ACrowd::Along(const FVector2f& From, const FVector2f& Dir, float Length, float HalfWidth, TArray<FSurfer*>& Out)
{
	Out.Reset();
	if (Length <= 0.f || HalfWidth <= 0.f || Dir.IsNearlyZero()) return;
	const auto Check = [&](int32 i)
	{
		if (!Surfers.IsValidIndex(i)) return;
		FSurfer& S = Surfers[i];
		if (!IsFoe(S)) return;
		const FVector2f V = S.Flat() - From;
		const float A = FVector2f::DotProduct(V, Dir);
		if (A > 0.f && A < Length && FMath::Abs(V.X * Dir.Y - V.Y * Dir.X) < HalfWidth) Out.Add(&S);
	};
	const FVector2f Perp(-Dir.Y * HalfWidth, Dir.X * HalfWidth);
	const FVector2f End = From + Dir * Length;
	const FVector2f C0 = From - Perp, C1 = From + Perp, C2 = End - Perp, C3 = End + Perp;
	const float MinX = FMath::Min(FMath::Min(C0.X, C1.X), FMath::Min(C2.X, C3.X)) - 1.f;
	const float MaxX = FMath::Max(FMath::Max(C0.X, C1.X), FMath::Max(C2.X, C3.X)) + 1.f;
	const float MinY = FMath::Min(FMath::Min(C0.Y, C1.Y), FMath::Min(C2.Y, C3.Y)) - 1.f;
	const float MaxY = FMath::Max(FMath::Max(C0.Y, C1.Y), FMath::Max(C2.Y, C3.Y)) + 1.f;
	const float Step = Cells.Step;
	const int64 ApproxCells = (int64)FMath::CeilToInt((Length + Step) / Step) * (int64)FMath::CeilToInt((2.f * HalfWidth * 1.42f + 2.f * Step) / Step);
	if (ApproxCells > Surfers.Num())
	{
		for (int32 i = 0; i < Surfers.Num(); ++i) Check(i);
		return;
	}
	if (FMath::Abs(Dir.X) >= FMath::Abs(Dir.Y))
	{
		const float Slope = Dir.Y / Dir.X;
		const float Margin = HalfWidth / FMath::Abs(Dir.X) + 1.f;
		const int32 X0 = Cells.Of(MinX), X1 = Cells.Of(MaxX);
		for (int32 x = X0; x <= X1; ++x)
		{
			const float Y0 = From.Y + (x * Step - From.X) * Slope;
			const float Y1 = From.Y + ((x + 1) * Step - From.X) * Slope;
			const int32 Cy0 = Cells.Of(FMath::Max(FMath::Min(Y0, Y1) - Margin, MinY));
			const int32 Cy1 = Cells.Of(FMath::Min(FMath::Max(Y0, Y1) + Margin, MaxY));
			for (int32 y = Cy0; y <= Cy1; ++y) Cells.In(x, y, Check);
		}
	}
	else
	{
		const float Slope = Dir.X / Dir.Y;
		const float Margin = HalfWidth / FMath::Abs(Dir.Y) + 1.f;
		const int32 Y0 = Cells.Of(MinY), Y1 = Cells.Of(MaxY);
		for (int32 y = Y0; y <= Y1; ++y)
		{
			const float X0 = From.X + (y * Step - From.Y) * Slope;
			const float X1 = From.X + ((y + 1) * Step - From.Y) * Slope;
			const int32 Cx0 = Cells.Of(FMath::Max(FMath::Min(X0, X1) - Margin, MinX));
			const int32 Cx1 = Cells.Of(FMath::Min(FMath::Max(X0, X1) + Margin, MaxX));
			for (int32 x = Cx0; x <= Cx1; ++x) Cells.In(x, y, Check);
		}
	}
}

// ---------------------------------------------------------------- moving

void ACrowd::PrepareStep()
{
	if (!SpacingWork.IsValid() && Surfers.Num() >= 200)
		FCrowdFast::PrepareSpacing(*this, Personal);
}

void ACrowd::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ACrowd_Advance);
	if (FSpeedLab::bNoSurferWalk) return;
	const double Began = FPlatformTime::Seconds();
	ON_SCOPE_EXIT { MoveMs += (FPlatformTime::Seconds() - Began) * 1000.0; };
	for (TPair<FName, float>& H : Hums) H.Value = 0.f; // silent instead of gone, or nobody would tell the hum to stop
	for (int32 i = Births.Num() - 1; i >= 0; --i)
	{
		if (Now < Births[i].When) continue;
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Births);
		const FBirth B = Births[i];
		Births.RemoveAtSwap(i, EAllowShrinking::No);
		FSurfer& S = Spawn(B.Enemy, B.Road, B.Along, Dice.FRandRange(-300.f, 300.f), Newer.Health(B.Enemy, B.Health), B.Hits);
		const float A = Dice.FRand() * 2.f * PI, V = Dice.FRandRange(260.f, 620.f);
		S.Lift = 0.f;
		S.Pos = S.Was = B.At + FVector(FMath::Cos(A) * 60.f, FMath::Sin(A) * 60.f, Dice.FRandRange(120.f, 260.f));
		S.Yaw = S.WasYaw = FMath::RadiansToDegrees(A);
		const bool bJumps = !B.Speed.IsZero(); // off the van's ramp, instead of out of a coat
		if (bJumps) { S.Pos = S.Was = B.At; S.Yaw = S.WasYaw = B.Speed.Rotation().Yaw; }
		KnockDown(S, bJumps ? B.Speed : FVector(FMath::Cos(A) * V, FMath::Sin(A) * V, Dice.FRandRange(450.f, 800.f)));
	}
	const bool bThink = !FSpeedLab::bNoSurferThink;
	if (bThink)
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Grid);
		Grid.UseWave(ADamFinale::GridWave(*Round));
		Grid.Update();
	}
	// Take at most one job. If it missed this step, the worker can finish on its own copy.
	auto Work = MoveTemp(SpacingWork);
	FCrowdFast::FSpacing* Prepared = FCrowdFast::bPrepareSpacing && FCrowdFast::bEnabled && bThink
		&& Work.IsValid() && Work.IsCompleted() ? &Work.GetResult() : nullptr;
	if (Prepared && Prepared->TakeGrids(*this)) bRoadDirty = true;
	else FillCells();
	if (bThink)
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Special_Kinds);
		Allure();
		Newer.Advance(Dt);
		Special.Advance(Dt);
		Fresh.Advance(Dt);
	}
	Swinging = 0; Widest = 1.f; Bosses.Reset(); bHasDyingBoss = false;
	CarDrawCm = Round->Rule("CarDrawMeters") * 100.f; CarDrawSeconds = Round->Rule("CarDrawSeconds"); CarDrawRest = Round->Rule("CarDrawRestSeconds"); CarDrawPace = FMath::Max(Round->Rule("CarDrawPace"), 0.5f);
	SurfSpeed = FNonstop::Num("SurfSpeed") * 100.f;
	if (const ABuggyPawn* Driver = Round->Car()) SurfSpeed = FMath::Min(SurfSpeed, Driver->CouldDrive() * FNonstop::Num("SurfPace"));
	SurfLead = FNonstop::Num("SurfLead"); SurfBrake = FMath::Max(1.f, FNonstop::Num("SurfBrake") * 100.f);
	SurfLand = FNonstop::Num("SurfLand") * 100.f; SurfSeconds = FNonstop::Num("SurfSeconds");
	const bool bRides = FNonstop::Num("SurfOn") > 0.f;
	if (bThink)
	{
		if (bRides && Round && Round->GetPhase() == ERoundPhase::Fighting)
		{
			RiderWait = FMath::Min(RiderWait + double(Dt), 2.0);
			if (RiderWait >= 1.0 - 1e-6)
			{
				RiderWait = FMath::Max(RiderWait - 1.0, 0.0);
				TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_SendRiders);
				SendRiders();
				BringBackWait = RiderWait + 0.5 - double(Dt); // half a second apart, so both never fall into the same picture, whatever put one of the clocks back
			}
		}
		else RiderWait = 0.0;

		BringBackWait = FMath::Min(BringBackWait + double(Dt), 2.0);
		if (BringBackWait >= 1.0 - 1e-6) { BringBackWait = FMath::Max(BringBackWait - 1.0, 0.0); TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_BringBack); BringBack(); }
	}
	for (int32 i = 0; i < Surfers.Num(); ++i)
	{
		FSurfer& S = Surfers[i];
		if (!bRides && S.bRodeToCar && !S.bDead)
		{
			// Switching off in F1 sends riders on from here. Leave anyone knocked into the air to land first.
			S.bRodeToCar = false;
			if (S.bSurfsToCar) S.Vel = FVector::ZeroVector;
			S.AngryUntil = 0.0;
			LeaveCar(S);
			if (S.bSurfsToCar || S.Mood == ESurferMood::Chase) SetMood(S, OnTheWay(S));
		}
		if (S.bSwinging && S.bSwingAtCar) ++Swinging;
		if (S.bDead) { if (S.Info->bBoss) bHasDyingBoss = true; continue; }
		if (S.Info->bBoss) Bosses.Add(i); else Widest = FMath::Max(Widest, Kind(S).Wide);
	}
	const int32 Count = Surfers.Num();
	if (FCrowdFast::bEnabled && bThink)
	{
		if (bTowersDirty || BuiltForTowers != Round->AllTowers().Num()) { TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_RebuildTowers); RebuildTowers(); }
		const ABuggyPawn* CarNow = Round->Car();
		const FVector CarLoc = CarNow ? CarNow->GetActorLocation() : FVector::ZeroVector;
		{ TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Step_Parallel); FCrowdFast::StepCrowd(*this, Dt, Personal, TankRing, CarNow != nullptr, CarLoc, Newer.Chains.HasActive(), FNorbert::HasActive(*Round), SepScratch, AwayScratch, SerialScratch, Prepared); }
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Step_Serial); // everybody the helpers leave to this thread
		for (int32 i = 0; i < Count; ++i)
		{
			if (!SerialScratch[i]) continue;
			FSurfer& S = Surfers[i];
			S.Was = S.Pos; S.WasYaw = S.Yaw;
			Round->Beat.Moves(S, Dt);
			S.MoodTime += Dt;
			S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
			if (!S.bDead && S.Burn > 0.f && Now - Dt < S.BurnUntil)
			{
				const float BurnDt = FMath::Clamp(float(S.BurnUntil - (Now - Dt)), 0.f, Dt);
				if (BurnDt > 0.f) Hurt(S, S.Burn * BurnDt, { S.BurnBy, S.BurnBy == INDEX_NONE ? FName() : FNewerEnemies::Burning() });
			}
			Move(S, Dt, &AwayScratch[i]);
			if (!S.bDead) { FMapTrick::AfterMove(S, Dt); MeasureLeft(S); }
		}
	}
	else
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_Step_Serial);
		for (int32 i = 0; i < Count; ++i)
		{
			FSurfer& S = Surfers[i];
			S.Was = S.Pos; S.WasYaw = S.Yaw;
			Round->Beat.Moves(S, Dt);
			S.MoodTime += Dt;
			S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
			if (!S.bDead && S.Burn > 0.f && Now - Dt < S.BurnUntil)
			{
				const float BurnDt = FMath::Clamp(float(S.BurnUntil - (Now - Dt)), 0.f, Dt);
				if (BurnDt > 0.f) Hurt(S, S.Burn * BurnDt, { S.BurnBy, S.BurnBy == INDEX_NONE ? FName() : FNewerEnemies::Burning() });
			}
			Move(S, Dt);
			if (!S.bDead) { FMapTrick::AfterMove(S, Dt); MeasureLeft(S); }
		}
	}
	if (bThink)
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Crowd_After);
		MoveWaves(Dt);
		Special.After(Dt);
		Fresh.After(Dt);
	}
	for (int32 i = Surfers.Num() - 1; i >= 0; --i)
	{
		FSurfer& S = Surfers[i];
		if (!S.bDead || Now < S.GoneAt) continue;
		{ const FWeaponShow::FScope Fall(NAME_None, FWeaponShow::Falls); Round->FoamPuff(S.Pos, 1.f); }
		const int32 LastIdx = Surfers.Num() - 1;
		IdIndex.Remove(S.Id);
		if (S.Info->bBoss) Bosses.RemoveSwap(i, EAllowShrinking::No);
		Surfers.RemoveAtSwap(i, EAllowShrinking::No);
		if (i < Surfers.Num())
		{
			IdIndex.Add(Surfers[i].Id, i);
			if (Surfers[i].Info->bBoss)
			{
				for (int32& BIdx : Bosses) if (BIdx == LastIdx) { BIdx = i; break; }
			}
		}
	}
	FillCells();
}

void ACrowd::MoveFlying(FSurfer& S, float Dt)
{
	S.Vel.Z -= 1500.f * FMapTrick::Falls() * Dt; // a bit heavier than real life, so nobody hangs in the way
	S.Pos += S.Vel * Dt;
	S.Spin += S.SpinSpeed * Dt;
	const float Floor = Ground(S.Flat(), S.Pos.Z);
	if (S.Pos.Z > Floor || S.Vel.Z > 0) return;
	S.Pos.Z = Floor;
	const FWeaponShow::FScope Fall(NAME_None, FWeaponShow::Falls);
	if (S.bDead)
	{
		// Bounce once or twice, then skid.
		// A beaten boss falls apart on the spot.
		if (S.Info->bBoss && S.Kind) { S.Vel = FVector::ZeroVector; if (S.MoodTime > Kind(S).Breaks) S.Model = 3; }
		else if (S.Info->bFlies)
		{
			// The kite folds up on the way down. The crash starts when they touch the ground.
			S.Vel = FVector::ZeroVector; S.SpinSpeed = 0;
			if (S.Clip != ESurferClip::WipeoutA) { Play(S, ESurferClip::WipeoutA, 1.f, true); S.GoneAt = Now + Kind(S).Lasts; Round->Noise("KiteCrash", S.Pos); Round->FoamPuff(S.Pos, 0.7f); }
		}
		else if (S.Vel.Z < -320.f && Kind(S).Kick > 0.5f) { S.Vel.Z *= -0.38f; S.Vel.X *= 0.7f; S.Vel.Y *= 0.7f; Round->FoamPuff(S.Pos, 0.5f); }
		else { S.Vel.Z = 0; S.Vel *= FMath::Exp(-3.f * Dt); S.SpinSpeed *= FMath::Exp(-6.f * Dt); }
		return;
	}
	Round->FoamPuff(S.Pos, 0.5f);
	S.Vel.Z = 0;
	S.Spin = S.SpinSpeed = 0;
	SetMood(S, ESurferMood::Slide);
}

void ACrowd::BringBack()
{
	// Once a second. A place counts as out of reach when the walking grid knows no way from it to the tank: the water behind a landing, the far side of a fence, beyond the edge of the map.
	// Neither the car nor a tower gets there, so whoever is thrown or pushed there could hold a wave open for as long as they like.
	const float After = FNonstop::Num("OutOfReachSeconds");
	if (After <= 0.f || !Grid.IsLoaded()) return;
	const float Climbs = FNonstop::Num("OutOfReachClimbs") * 100.f;
	const ABuggyPawn* Buggy = Round->Car();
	const FVector CarAt = Buggy ? Buggy->GetActorLocation() : FVector(1e9f);
	for (int32 i = 0; i < Surfers.Num(); ++i)
	{
		FSurfer& S = Surfers[i];
		const bool bBusy = S.bDead || S.bOurs || S.bUnder || InAir(S) || Now < S.HoldUntil || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Cheer;
		// Whoever hits the tank or a tower stands where the car and the towers get at them, whatever the grid says about that spot. The same goes for everybody within 25 m of the car.
		// Otherwise a car parked off the grid would make its hunters disappear, one by one and for their XP.
		if (bBusy || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower || FVector::DistSquared2D(S.Pos, CarAt) < FMath::Square(2500.f) || Grid.Left(S.Flat()) >= 0.f)
		{
			S.OutOfReach = 0.f;
			continue;
		}
		S.OutOfReach += 1.f;
		if (S.OutOfReach < After) continue;
		S.OutOfReach = 0.f;
		// Bosses always come back, from however far. The others climb out when land is close, and are gone when it isn't. The player gets what they are worth.
		if (FVector2f To; Grid.Nearest(S.Flat(), S.Info->bBoss ? 1e7f : Climbs, To))
		{
			if (S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
			S.Pos = FVector(To.X, To.Y, GroundHere(To) + S.Lift); S.Was = S.Pos; S.Vel = FVector::ZeroVector;
			S.Tower = INDEX_NONE; S.bSwinging = false; bRoadDirty = true;
			SetMood(S, ESurferMood::GetUp);
			Play(S, ESurferClip::GetUp, 1.6f, true);
			Round->Noise("Slide", S.Pos);
		}
		else if (!S.Info->bBoss) { Round->Noise("Slide", S.Pos); S.bWhole = true; Beat(S, FDamageFrom()); } // in one piece: nobody jumps out of a carrier that is gone
	}
}

void ACrowd::SendRiders()
{
	// Only take people who actually landed. Closed roads, the Bouncer, the cap and the wave's rewards all still apply.
	const ABuggyPawn* Buggy = Round->Car();
	if (!Buggy || Round->GetPhase() != ERoundPhase::Fighting || Round->Wave() < FNonstop::Num("SurfFromWave") || !Grid.IsLoaded()) return;
	const FVector CarAt = Buggy->GetActorLocation();
	if (!Round->Nonstop.CanSendRiders(Now)) return;
	const int32 Limit = FMath::RoundToInt(FNonstop::Num("SurfLimit"));
	const float Share = FMath::Clamp((Round->Wave() - FNonstop::Num("SurfFromWave") + 1.f) / FMath::Max(1.f, FNonstop::Num("SurfRamp")), 0.f, 1.f);
	const int32 Group = FMath::Min(Limit, FMath::RoundToInt(FNonstop::Num("SurfPerSecond") * Share));
	if (Group <= 0) return;

	// Wait for room for a whole group, including the chase after landing. Never drip-feed replacements.
	int32 Active = 0;
	for (const FSurfer& S : Surfers)
	{
		if (S.bDead || !S.bRodeToCar) continue;
		if (S.bSurfsToCar || S.Mood == ESurferMood::Chase || Now < S.AngryUntil) ++Active;
		if (Active + Group > Limit) return;
	}

	// Test one shared meeting time for the whole group. Never call out a pack behind a faster car.
	// The driver can change course after the warning. The riders commit to the announced crossing.
	const FVector Drive = Buggy->GetState().Velocity;
	const FVector2f Origin(CarAt.X, CarAt.Y), Velocity(Drive.X, Drive.Y);
	const bool bMoving = Velocity.SizeSquared() >= FMath::Square(100.f);
	// During a hard turn the current velocity points along a road the car is already leaving.
	if (bMoving && (Buggy->GetState().bDrifting || FMath::Abs(Buggy->GetState().SteerAngle) > FNonstop::Num("SurfSteer"))) return;
	const FVector2f Forward = bMoving ? Velocity.GetSafeNormal() : FVector2f(Buggy->GetActorForwardVector().X, Buggy->GetActorForwardVector().Y).GetSafeNormal();
	const FVector2f Side(-Forward.Y, Forward.X);
	const float Speed = SurfSpeed * FMath::Clamp(SpeedScale, 0.f, 1.f);
	const float First = FMath::Max(.25f, FNonstop::Num("SurfEarliest")), Last = FMath::Min(SurfSeconds, FNonstop::Num("SurfLatest"));
	const float MaxRangeSq = FMath::Square((Velocity.Size() + Speed) * Last);
	const float Spacing = FNonstop::Num("SurfSpacing") * 100.f;
	const float Slowest = Speed * FNonstop::Num("SurfSlowest");
	const float CosAngle = FMath::Cos(FMath::DegreesToRadians(FNonstop::Num("SurfAngle")));
	if (Speed <= 0.f || Last < First) return;

	static const FName Plain("Surfer"), Noodles("SurferNoodles");
	TArray<int32> Eligible;
	for (int32 i = 0; i < Surfers.Num(); ++i)
	{
		const FSurfer& S = Surfers[i];
		if (!IsFoe(S) || S.bChestCarrier || S.CarAgain > 0 || S.Lure || S.bSwinging || !IsWalking(S) || Now < S.StopUntil || Now < S.GroggyUntil || Now < S.PushRest || S.IsSlowed(Now)) continue;
		if ((S.Info->Name != Plain && S.Info->Name != Noodles) || S.Left < CarDrawCm / 100.f) continue;
		const FVector2f Offset = S.Flat() - Origin;
		if (Offset.SizeSquared() > MaxRangeSq) continue;
		Eligible.Add(i);
	}
	if (Eligible.Num() < Group) return;
	TArray<TPair<float, int32>> Ready;
	for (float Time = First; Time <= Last; Time += .25f)
	{
		const FVector2f Meet = bMoving ? Origin + Velocity * Time : Origin;
		if (bMoving && !Grid.CanWalk(Meet)) continue;
		Ready.Reset();
		for (int32 i : Eligible)
		{
			const FVector2f From = Surfers[i].Flat() - Meet;
			const float Range = From.Size(), Along = FVector2f::DotProduct(From, Forward);
			if (Range < Slowest * Time || Range > Speed * Time || (bMoving && Along < CosAngle * Range)) continue;
			Ready.Emplace(Along / Range, i);
		}
		if (Ready.Num() < Group) continue;
		Ready.Sort([](const auto& A, const auto& B) { return A.Key == B.Key ? A.Value < B.Value : A.Key > B.Key; });
		// Keep their order across the road so the boards form a line instead of stacking at one point.
		Ready.SetNum(Group);
		Ready.Sort([&](const auto& A, const auto& B)
		{
			const float X = FVector2f::DotProduct(Surfers[A.Value].Flat(), Side);
			const float Y = FVector2f::DotProduct(Surfers[B.Value].Flat(), Side);
			return X == Y ? A.Value < B.Value : X < Y;
		});
		Round->Nonstop.Announce(Now, Group);
		for (int32 i = 0; i < Group; ++i)
		{
			FSurfer& S = Surfers[Ready[i].Value];
			const FVector2f Aim = Meet + Side * ((i - (Group - 1) * .5f) * Spacing);
			const FVector2f Glide = ((Aim - S.Flat()) / Time).GetClampedToMaxSize(Speed);
			S.Vel = FVector(Glide.X, Glide.Y, 0.);
			S.RideCrossing = Time;
			SetMood(S, ESurferMood::Ride);
			S.bRodeToCar = S.bSurfsToCar = true;
			S.CarAgain = Now + SurfSeconds;
			// A rider is one of eight and not of a flood: worth a hit, and as tough as a surfer was before there were so many.
			const float Whole = 1.f / FMath::Max(S.Part, .01f);
			const float Sturdy = S.Info->bCrowd ? Whole / ARoundGame::FloodTough(Round->Wave()) : Whole;
			S.Health *= Sturdy; S.MaxHealth *= Sturdy; S.Hits *= Whole; S.Part = 1.f;
			S.bFree = true; S.LeaveAt = 0.f; S.Gate = INDEX_NONE;
			Play(S, ESurferClip::Ride);
		}
		return;
	}
}

void ACrowd::FullestAtLandings(TArray<int32>& Out) const
{
	// Squares of 10 metres, by where they really stand: whoever left the road or was thrown beside it takes room there too.
	constexpr float Close = 7500.f; // from the landing, where the towers hold them up
	const int32 N = Map->Roads.Num();
	// The Boat House and Sunken Town overlap on the dam. Each landing needs its own count for a shared square.
	TArray<TMap<FIntPoint, int32>, TInlineAllocator<4>> Squares;
	Squares.SetNum(N);
	TArray<int32> Beach;
	Out.Init(0, N); Beach.Init(0, N);
	for (const FSurfer& S : Surfers)
	{
		if (S.bDead || S.bOurs || S.Info->bFlies || S.Mood == ESurferMood::Ride) continue;
		const FVector2f P = S.Flat();
		for (int32 r = 0; r < N; ++r)
		{
			const float Far = FVector2f::DistSquared(P, Map->Roads[r].At(0.f));
			if (Far > FMath::Square(Close)) continue;
			if (Far < FMath::Square(2500.f)) ++Beach[r];
			int32& There = Squares[r].FindOrAdd(FIntPoint(FMath::FloorToInt(P.X / 1000.f), FMath::FloorToInt(P.Y / 1000.f)));
			Out[r] = FMath::Max(Out[r], ++There);
		}
	}
	// Several half full squares slide together into one as soon as something holds them up. So everybody within 25 metres of the landing counts too, with room for two full squares.
	for (int32 r = 0; r < N; ++r) Out[r] = FMath::Max(Out[r], Beach[r] / 2);
}

int32 ACrowd::ExtraRiders(int32 Road, FName Name, int32 Count) const
{
	const int32 Wave = Round->Wave();
	const int32 Places = BreakingWaves::Places(Name, Wave, Count, Round->DifficultyName());
	if (!bBreakingWaves || !Places || !BreakingWaves::InBurst(Wave, Now, NextSmallCrest)
		|| !Round->Car() || Round->Nonstop.IsQuiet(Now)
		|| !Grid.IsLoaded() || !Map->Roads.IsValidIndex(Road) || Grid.Left(Map->Roads[Road].At(0.f)) < 0.f) return 0;
	// Leave room for the next regular groups. No backlogged extras on a full island.
	const int32 Space = FMath::Max(0, MostAtOnce() - Alive() - Count - 60);
	return FMath::Min(Space, Places);
}

void ACrowd::RideIn(int32 Road, int32 Count, int32 Extra)
{
	const ABuggyPawn* Buggy = Round->Car();
	if (!Buggy || !Grid.IsLoaded() || !Map->Roads.IsValidIndex(Road) || Round->Nonstop.IsQuiet(Now)) return;
	const FVector2f From = Map->Roads[Road].At(0.f), Car(Buggy->GetActorLocation().X, Buggy->GetActorLocation().Y);
	const float Far = Grid.Left(From), Off = ARoundGame::Try(ARoundGame::RideOffTry, "RideInMetres") * 100.f;
	if (Far < 0.f) return;
	const int32 Wave = Round->Wave();
	// A single middle-wave group can be just twelve riders. Let consecutive
	// landings ride together, then leave a gap for ordinary tank pressure.
	if (bBreakingWaves && BreakingWaves::InBurst(Wave, Now, NextSmallCrest))
	{
		// Extra riders arrive last. For every pair, one of the original
		// riders can keep the ordinary route towards the tank.
		const int32 Riders = BreakingWaves::Riders(Wave, Count) - Extra / 2;
		if (BreakingWave(Road, Riders))
		{
			if (Wave < 19 && Now >= NextSmallCrest) NextSmallCrest = Now + BreakingWaves::Gap(Wave);
			if (Riders == Count) return;
		}
	}
	// A place on some road or beside it, well on the way to the tank, where not many are yet. Of a few tries the one that lies best in the part of the island where the player has been
	// for the last half minute, but never right at the car. The way there never changes afterwards, whatever the car does.
	const FVector2f Lately = Round->CarHaunt();
	FVector2f Goal = FVector2f::ZeroVector;
	float Best = -MAX_flt;
	// A few groups that land one after the other go to the same part of the island, so it's a crowd that comes and not one here and one there.
	const bool bTogether = Now < RideGoalUntil && RideGoalLeft >= Count && FVector2f::Distance(RideGoal, Car) >= 2800.f && FVector2f::Distance(RideGoal, From) < 22000.f && Grid.Left(RideGoal) < Far - 50.f;
	if (bTogether) { Goal = RideGoal; Best = 0.f; }
	for (int32 Try = 0; Try < 60 && !bTogether; ++Try)
	{
		const FRoad& R = Map->Roads[Dice.RandRange(0, FMath::Max(FMath::Min(Round->RoadsOpen(), Map->Roads.Num()) - 1, 0))];
		const FVector2f P = R.At(R.Length() * Dice.FRandRange(.25f, .7f), Dice.FRandRange(-2500.f, 2500.f));
		const float Left = Grid.CanWalk(P) ? Grid.Left(P) : -1.f, ToCar = FVector2f::Distance(P, Car);
		if (Left < 45.f || Left > Far - 50.f || ToCar < 2800.f || FVector2f::Distance(P, From) > 22000.f) continue;
		int32 There = 0;
		for (const FSurfer& S : Surfers) There += !S.bDead && FVector2f::DistSquared(S.bRidesIn ? S.RideTo : S.Flat(), P) < FMath::Square(1200.f);
		// Best if their own way on to the tank leads past where the player has been.
		const FVector2f On = (Map->Tank - P).GetClampedToMaxSize(8000.f);
		const FVector2f Pass = P + On * FMath::Clamp(FVector2f::DotProduct(Lately - P, On) / FMath::Max(On.SizeSquared(), 1.f), 0.f, 1.f);
		const float Score = -FMath::Max(FVector2f::Distance(P, Lately) - Off, 0.f) / 100.f - .5f * FVector2f::Distance(Pass, Lately) / 100.f - .5f * There;
		if (Score > Best) { Best = Score; Goal = P; }
	}
	if (Best == -MAX_flt) return;
	if (!bTogether) { RideGoal = Goal; RideGoalUntil = Now + 10.; RideGoalLeft = FMath::RoundToInt(Round->Rule("RideInTogether")); }
	RideGoalLeft -= Count;
	for (int32 i = Surfers.Num() - 1, n = 0; i >= 0 && n < Count; --i, ++n)
	{
		FSurfer& S = Surfers[i];
		if (S.bDead || !S.Info->bCrowd || S.bChestCarrier || S.bInBreaker) continue;
		const float A = Dice.FRand() * 2.f * PI, Wide = 1100.f * FMath::Sqrt(Dice.FRand());
		S.RideTo = Goal + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Wide;
		if (!Grid.CanWalk(S.RideTo) || Grid.Left(S.RideTo) < 0.f) S.RideTo = Goal; // never on a roof or behind a fence with no way on
		SetMood(S, ESurferMood::Ride);
		S.bSurfsToCar = S.bRidesIn = true; // towers and weapons treat the board like any other
		S.bFree = true; S.LeaveAt = 0.f; S.Gate = INDEX_NONE;
		Play(S, ESurferClip::Ride);
	}
}

// Only use surfers from the current landing, after its road has been chosen.
bool ACrowd::BreakingWave(int32 Road, int32 Count)
{
	if (Round->Wave() < BreakingWaves::FirstWave || Count < 1 || Count > Surfers.Num()) return false;
	const int32 First = Surfers.Num() - Count;
	const FName Name = Surfers[First].Info->Name;
	if (!BreakingWaves::CanRide(Name, Round->Wave())) return false;
	const FVector2f Origin = Map->Roads[Road].At(7.f);
	const int32 Across = FMath::Min(Count, 13);
	for (int32 i = 0; i < Count; ++i)
	{
		FSurfer& S = Surfers[First + i];
		if (S.bDead || S.bChestCarrier || S.Info->Name != Name) continue;
		SetMood(S, ESurferMood::Ride);
		S.bInBreaker = S.bSurfsToCar = true;
		S.CrestLane = S.Id % 5;
		S.CrestStart = S.Flat();
		S.bFree = false;
		S.LeaveAt = 0.f;
		S.Gate = INDEX_NONE;
		S.CrestCentre = Origin;
		const int32 Row = i / Across, Columns = FMath::Min(Across, Count - Row * Across);
		S.CrestSlot = FVector2f(-Row * 295.f + S.Look * 115.f, (i % Across - .5f * (Columns - 1) + (Row % 2) * .4f) * 170.f);
		Play(S, ESurferClip::Ride);
	}
	return true;
}

void ACrowd::RideBreaker(FSurfer& S, float Dt)
{
	const ABuggyPawn* Car = Round->Car();
	const FRoad& Road = Map->Roads[S.Road];
	const FVector At = Car ? Car->GetActorLocation() : S.Pos;
	const FVector2f Here(At.X, At.Y), Start = S.Flat();
	// Small solid props and overhangs can be absent from the walking grid.
	// Stop on the near side. Even the last step of a turn must clear the deck.
	// Prove open 2 m cells empty once with a box overlap; any occupied or out-of-band cell runs the exact trace.
	const auto Blocked = [&](const FVector2f& To, float Height)
	{
		const FVector A = S.Pos + FVector(0, 0, 65);
		const FVector B(To.X, To.Y, Height + 65.f);
		const float MinZ = float(FMath::Min(A.Z, B.Z));
		const float MaxZ = float(FMath::Max(A.Z, B.Z));
		const int32 CX0 = FMath::FloorToInt(float(FMath::Min(A.X, B.X)) / 200.f);
		const int32 CX1 = FMath::FloorToInt(float(FMath::Max(A.X, B.X)) / 200.f);
		const int32 CY0 = FMath::FloorToInt(float(FMath::Min(A.Y, B.Y)) / 200.f);
		const int32 CY1 = FMath::FloorToInt(float(FMath::Max(A.Y, B.Y)) / 200.f);
		if ((CX1 - CX0) <= 1 && (CY1 - CY0) <= 1)
		{
			bool bAllClear = true;
			for (int32 cx = CX0; cx <= CX1 && bAllClear; ++cx)
			{
				for (int32 cy = CY0; cy <= CY1 && bAllClear; ++cy)
				{
					const FIntPoint Key(cx, cy);
					FAirBand* Band = AirClear.Find(Key);
					const auto TestBand = [&](float TestLo, float TestHi) -> bool
					{
						const float MidZ = 0.5f * (TestLo + TestHi);
						const float HalfZ = 0.5f * (TestHi - TestLo);
						const FVector Center((cx + 0.5) * 200.0, (cy + 0.5) * 200.0, double(MidZ));
						const FVector Half(102.0, 102.0, double(HalfZ + 2.f));
						return !GetWorld()->OverlapAnyTestByObjectType(Center, FQuat::Identity,
							FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionShape::MakeBox(Half),
							FCollisionQueryParams(SCENE_QUERY_STAT(CrestRoute), true));
					};
					if (!Band)
					{
						// Open air rises above the rider while ground lies 65-125 cm below: prove a wide asymmetric sky band first,
						// falling back once to a tight band under low overhangs/branches.
						const float WideLo = MinZ - 25.f, WideHi = MaxZ + 150.f;
						if (TestBand(WideLo, WideHi))
						{
							Band = &AirClear.Add(Key, FAirBand{ WideLo, WideHi, 0 });
						}
						else
						{
							const float TightLo = MinZ - 6.f, TightHi = MaxZ + 6.f;
							Band = &AirClear.Add(Key, TestBand(TightLo, TightHi) ? FAirBand{ TightLo, TightHi, 1 } : FAirBand{ -1e30f, -1e30f, 2 });
						}
					}
					else if ((Band->ZLo > MinZ || Band->ZHi < MaxZ) && Band->ZLo > -1e29f && Band->Retries < 2)
					{
						// Expand a proven-clear cell on sloped terrain up to twice so uphill/downhill riders share it.
						++Band->Retries;
						const float ExpLo = FMath::Min(Band->ZLo, MinZ - 10.f);
						const float ExpHi = FMath::Max(Band->ZHi, MaxZ + 60.f);
						if (TestBand(ExpLo, ExpHi)) { Band->ZLo = ExpLo; Band->ZHi = ExpHi; }
					}
					if (Band->ZLo > MinZ || Band->ZHi < MaxZ) bAllClear = false;
				}
			}
			if (bAllClear) return false;
		}
		FHitResult Hit;
		return GetWorld()->LineTraceSingleByObjectType(Hit, A, B,
			FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(CrestRoute), true));
	};
	const float Pace = FMath::Clamp(SpeedScale, 0.f, 1.f);
	const float Step = 3000.f * Pace * Dt * (1.f - S.Slowed(Now));
	const auto AtCar = [&]()
	{
		return Car && FVector2f::DistSquared(Here, S.Flat()) < FMath::Square(520.f) && FMath::Abs(S.Pos.Z - At.Z) < 230.;
	};
	const bool bClose = AtCar();
	const auto Land = [&](bool bSplash)
	{
		S.Vel = FVector::ZeroVector;
		S.StuckAt = S.Flat();
		S.StuckTime = 0.f;
		if (bBreakingWaves)
		{
			S.SoftUntil = Now + BreakingWaves::ExposedSeconds;
			S.NextAttack = FMath::Max(S.NextAttack, S.SoftUntil);
			// A miss must not give a group a free sprint past the outer towers.
			// Use direct displacement so time spent circling props earns no extra stun.
			if (!bSplash)
			{
				const float Normal = FMath::Max(1.f, FNonstop::Num("SurfSpeed") * 100.f);
				const float Saved = FVector2f::Distance(S.CrestStart, S.Flat()) / Normal - S.MoodTime;
				if (Saved > 0.f)
				{
					// A walker normally settles on the ground on its first step.
					// These riders may spend several seconds recovering before it.
					const float Z = S.bFree ? Grid.HeightAt(Start) : RoadGround(S.Road, S.Along, S.Off);
					if (FMath::Abs(Z - S.Pos.Z) <= 98. && !Blocked(Start, Z)) S.Pos.Z = Z;
					S.StopUntil = Now + FMath::Min(Saved, BreakingWaves::ExposedSeconds);
					S.StopClip = ESurferClip::WhichWay;
					// Each second at half pace returns half a second. Measure from
					// where this board started, including the depth of the landing.
					S.GroggyUntil = S.StopUntil + 2. * (Saved - (S.StopUntil - Now));
				}
			}
		}
		SetMood(S, S.bFree ? ESurferMood::Roam : ESurferMood::Walk);
		Play(S, ESurferClip::Run);
	};
	if (!bBreakingWaves || !Car || bClose || S.MoodTime >= 18.f)
	{
		Land(bBreakingWaves && bClose);
		return;
	}

	// The road's measured height follows a bridge or deck, even over a second road.
	// Only leave it where the walking surface matches. Test each rider's own lane,
	// including the landing spot, so a row can narrow at the edge of a wall.
	const AFinds* Finds = AFinds::Of(Round);
	const auto ClearLane = [&](const FVector2f& From, const FVector2f& To)
	{
		const FVector2f D = To - From;
		const float Len2 = D.SizeSquared();
		float Prev = 0.f, EndZ = 0.f;
		if (!Grid.SampleWalk(From, Prev) || !Grid.SampleWalk(To, EndZ) || Grid.Left(To) < 0.f) return false;
		const int32 Steps = BreakingWaves::LaneSamples(D.Size(), Grid.CellSize());
		const float InvSteps = 1.f / float(Steps);
		for (int32 i = 1; i <= Steps; ++i)
		{
			const FVector2f P = From + D * (float(i) * InvSteps);
			float Z = 0.f;
			if (!Grid.SampleWalk(P, Z) || FMath::Abs(Z - Prev) > 55.f) return false;
			if (Finds && (i == Steps || i % 5 == 0) && Finds->IsTaken(P, 30.f)) return false;
			Prev = Z;
		}
		if (bTowersDirty || BuiltForTowers != Round->AllTowers().Num()) RebuildTowers();
		for (const FTowerSnap& T : TowerSnaps)
		{
			if (!T.bBlocks) continue;
			const FVector2f Centre = T.Middle - From;
			const FVector2f Near = D * FMath::Clamp((D | Centre) / FMath::Max(1.f, Len2), 0.f, 1.f);
			const FVector2f Gap = Near - Centre;
			const FVector2f Side = Gap - T.Axis * (T.bLong ? FMath::Clamp(Gap | T.Axis, -900.f, 900.f) : 0.f);
			if (Side.SizeSquared() < FMath::Square(T.BaseRoom)) return false;
		}
		return true;
	};
	const FVector Nose = Car->GetActorForwardVector();
	const FVector2f Forward = FVector2f(Nose.X, Nose.Y).GetSafeNormal(), Right(-Forward.Y, Forward.X);
	const FVector V = Car->GetState().Velocity;
	const FVector2f Drive(V.X, V.Y);
	const FVector2f Slot = -Forward * S.CrestSlot.X - Right * S.CrestSlot.Y;
	const float Ahead = FMath::Clamp(Drive.Size() * 2.7f, 3000.f, 4300.f);
	const FVector2f Delta = Start - Here - Slot;
	const float Long = Delta | Forward, Across = Delta | Right;
	const float Pass = Long < 750.f ? (Across < 0.f ? -1400.f : 1400.f) : 0.f;
	const FVector2f Gate = Here + Forward * Ahead + Slot + Right * Pass;
	const FVector2f Finish = Here + Drive.GetClampedToMaxSize(950.f) * .85f - Right * S.CrestSlot.Y;
	if (!S.bFree)
	{
		// Fan out over the road. Each rider already has an independent roll
		// from the landing. Use it to spread misses over the middle of the road.
		const float EndAt = Road.Length() * (.42f + .22f * S.Look);
		if (S.Along >= EndAt)
		{
			// Leave space for a tumble, including beside another pack. Keep
			// riding to the next gap, but never get a free ride to the tank.
			const bool bRoom = !AnyNear(Start, 240.f, [&](const FSurfer& Other)
			{
				return Other.StopUntil > Now && FMath::Abs(Other.Pos.Z - S.Pos.Z) < 200.;
			});
			if (bRoom || S.Along >= Road.Length() * .66f) { Land(false); return; }
		}
		if (S.MoodTime >= S.RideSide)
		{
			S.RideSide = S.MoodTime + .25f;
			if (FVector2f::DistSquared(Start, Gate) < FMath::Square(16000.f)
				&& FMath::Abs(S.Pos.Z - Grid.HeightAt(Start)) <= 105.
				&& ClearLane(Start, Start + (Gate - Start).GetClampedToMaxSize(900.f)))
			{
				S.bFree = true;
				S.CrestCentre = Gate;
				S.RideSide = 0.f;
			}
		}
		if (!S.bFree)
		{
			const float Along = S.Along + Step * .01f;
			const float Wide = Room(S.Road, Along);
			const float Lane = Wide * (S.CrestLane * .5f - 1.f);
			const float Off = FMath::Clamp(S.Off + FMath::Clamp(Lane - S.Off, -Step * .35f, Step * .35f), -Wide, Wide);
			const FVector2f P = Road.At(Along, Off), Dir = Road.Forward(Along);
			const float Z = RoadGround(S.Road, Along, Off) + 60.f;
			if (FMath::Abs(Z - S.Pos.Z) > 98. || Blocked(P, Z)) { Land(false); return; }
			S.Along = Along;
			S.Off = S.WantOff = Off;
			S.Pos = FVector(P.X, P.Y, Z);
			S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
			return;
		}
	}
	if (!S.bCommitted)
	{
		// Approach over walkable ground. Re-plan only a short leg at a time.
		// Keep each wing on its own side of an obstacle until the straight way is open.
		if (Long > 1300.f && Long < Ahead + 550.f && FMath::Abs(Across) < 850.f)
		{
			const FVector2f Line = Finish - Start;
			// The car can be parked behind a tower. Break in the clear space in front.
			for (float Reach : { Line.Size(), 2200.f, 1200.f })
			{
				const FVector2f End = Start + Line.GetClampedToMaxSize(Reach);
				if (!ClearLane(Start, End)) continue;
				S.bCommitted = true;
				S.CrestCentre = End;
				if (Now >= NextCrestSound)
				{
					NextCrestSound = Now + 1.2;
					Round->Noise("TsunamiWave", (S.Pos + At) * .5, .75f);
				}
				break;
			}
		}
		if (!S.bCommitted && S.MoodTime >= S.RideSide)
		{
			S.RideSide = S.MoodTime + .16f;
			const FVector2f Want = (Gate - Start).GetClampedToMaxSize(720.f);
			bool bWay = false;
			const float Side = S.RideTo.Y == 0.f ? (S.CrestSlot.Y < 0.f ? -1.f : 1.f) : S.RideTo.Y;
			for (float Angle : { 0.f, 36.f, 72.f, 105.f, -36.f, -72.f, -105.f })
			{
				const FVector2f To = Start + Want.GetRotated(Angle * Side);
				if (!ClearLane(Start, To)) continue;
				S.CrestCentre = To;
				S.RideTo.Y = Angle == 0.f ? 0.f : Angle > 0.f ? Side : -Side;
				bWay = true;
				break;
			}
			if (!bWay) { Land(false); return; }
		}
	}
	// The destination is fixed after the turn. Recheck actual steps too:
	// a falling water level, a new tower or a dodge must not strand a rider.
	const FVector2f Left = S.CrestCentre - Start;
	const FVector2f Move = Left.GetClampedToMaxSize(S.bCommitted ? Step * .35f : Step);
	const FVector2f P = Start + Move;
	const float Z = Grid.HeightAt(P) + 60.f;
	if (FMath::Abs(Z - S.Pos.Z) > 98. || !ClearLane(Start, P) || Blocked(P, Z)) { Land(false); return; }
	S.Pos = FVector(P.X, P.Y, Z);
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Left.Y, Left.X));
	if (Left.SizeSquared() <= Move.SizeSquared() + 1.f)
	{
		// A long frame can finish a short approach leg before the next
		// steering check. Only the final crossing ends the ride.
		if (S.bCommitted) Land(AtCar());
		else S.RideSide = 0.f;
	}
}


void ACrowd::RidingIn(FSurfer& S, float Dt)
{
	const ABuggyPawn* Buggy = Round->Car();
	const FVector2f To = S.RideTo - S.Flat();
	const float Speed = FNonstop::Num("SurfSpeed") * 100.f * FMath::Clamp(SpeedScale, 0.f, 1.f), Go = Speed * Dt * (1.f - S.Slowed(Now));
	const bool bAtCar = Buggy && FVector2f::DistSquared(S.Flat(), FVector2f(Buggy->GetActorLocation().X, Buggy->GetActorLocation().Y)) < FMath::Square(2500.f);
	// Nobody gets off right in front of the car. Then the board runs on along the way to the tank for a bit.
	if (To.Size() < 150.f || FVector2f::DotProduct(To, FVector2f(S.Vel.X, S.Vel.Y)) < 0.f || S.MoodTime > SurfSeconds)
	{
		if (Grid.CanWalk(S.Flat()) && Grid.Left(S.Flat()) >= 0.f && (!bAtCar || S.MoodTime > SurfSeconds || Grid.Left(S.Flat()) < 45.f))
		{
			S.StuckAt = S.Flat(); S.StuckTime = 0.f; S.Vel = FVector::ZeroVector;
			SetMood(S, ESurferMood::Roam);
			return;
		}
		FVector2f Way = Grid.Way(INDEX_NONE, S.Flat());
		if (Way.IsNearlyZero()) Way = (Map->Tank - S.Flat()).GetSafeNormal();
		S.RideTo = S.Flat() + Way * 600.f;
		S.Vel = FVector(Way.X, Way.Y, 0.) * Speed;
	}
	else
	{
		const FVector2f Way = To.GetSafeNormal();
		S.Vel = FVector(Way.X, Way.Y, 0.) * Speed;
	}
	const FVector2f Way = FVector2f(S.Vel.X, S.Vel.Y).GetSafeNormal();
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	S.Pos.X += Way.X * Go; S.Pos.Y += Way.Y * Go;
	S.Pos.Z = FMath::Max(Grid.HeightAt(S.Flat()), Grid.Water()) + 60.f;
	Play(S, ESurferClip::Ride);
}

void ACrowd::SurfToCar(FSurfer& S, float Dt)
{
	const ABuggyPawn* Buggy = Round->Car();
	const FVector At = Buggy ? Buggy->GetActorLocation() : S.Pos;
	const FVector2f To = FVector2f(At.X, At.Y) - S.Flat();
	const float Far = To.Size();
	const float Left = S.RideCrossing - S.MoodTime;
	if (!Buggy || S.MoodTime >= SurfSeconds || Left <= 0.f || (Far <= SurfLand && Grid.CanWalk(S.Flat())))
	{
		S.StuckAt = S.Flat();
		S.Vel = FVector::ZeroVector;
		if (!Buggy || Far > SurfBrake || !Grid.CanWalk(S.Flat()))
		{
			// A missed pass ends here. No U-turn to chase a driver who dodged it.
			S.AngryUntil = 0.;
			LeaveCar(S);
			WalkOn(S);
			return;
		}
		S.CarLeash = SurfBrake / 100.f;
		S.AngryUntil = Now + CarDrawSeconds;
		S.NextAttack = Now;
		S.CarAgain = S.AngryUntil + CarDrawRest;
		SetMood(S, ESurferMood::Chase);
		return;
	}
	// Allow a small correction at the end, never copy the car's speed or reverse the board.
	FVector2f Glide(S.Vel.X, S.Vel.Y);
	if (Left < SurfLead && Far < SurfBrake && FVector2f::DotProduct(Glide, To) > 0.f)
		Glide = To.GetSafeNormal() * Glide.Size();
	Glide = Glide.GetClampedToMaxSize(SurfSpeed * FMath::Clamp(SpeedScale, 0.f, 1.f));
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Glide.Y, Glide.X));
	const float Step = Dt * (1.f - S.Slowed(Now));
	S.Pos.X += Glide.X * Step; S.Pos.Y += Glide.Y * Step;
	// The same height field as the walkers, including the falling water on the dam. No traces at surfing speed.
	S.Pos.Z = FMath::Max(Grid.HeightAt(S.Flat()), Grid.Water()) + 60.f;
}

void ACrowd::Move(FSurfer& S, float Dt, const FVector2f* PrecomputedAway)
{
	const FRoad& R = Map->Roads[S.Road];
	ABuggyPawn* Car = Round->Car();

	if (S.Mood == ESurferMood::Fly || S.bDead) { MoveFlying(S, Dt); return; }
	if (S.Mood == ESurferMood::Cheer)
	{
		// Whoever was in the air comes down first. Kites may hang around and cheer up there.
		const float Floor = InAir(S) ? S.Pos.Z : Ground(S.Flat(), S.Pos.Z);
		S.Vel.Z = S.Pos.Z > Floor + 1.f ? S.Vel.Z - 1500.f * FMapTrick::Falls() * Dt : 0.f;
		S.Pos.Z = FMath::Max(S.Pos.Z + S.Vel.Z * Dt, Floor);
		S.Spin *= FMath::Exp(-9.f * Dt);
		Play(S, ESurferClip::Cheer);
		return;
	}
	if (S.Mood == ESurferMood::Held)
	{
		Play(S, S.HoldClip);
		if (Now >= S.HoldUntil) LetGo(S, S.Vel);
		return;
	}
	if (S.Mood == ESurferMood::Ride)
	{
		if (S.bInBreaker) { RideBreaker(S, Dt); return; }
		if (S.bRidesIn) { RidingIn(S, Dt); return; }
		if (S.bSurfsToCar) { SurfToCar(S, Dt); return; }
		// Carried along on the crest, then dropped off the back.
		S.Pos += S.Vel * Dt;
		const float Floor = Ground(S.Flat(), S.Pos.Z);
		const float Up = 165.f * FMath::Sin(FMath::Clamp(S.MoodTime / FMath::Max(S.RideSide, 0.1f), 0.f, 1.f) * PI * 0.62f + 0.3f);
		S.Pos.Z = Floor + S.Lift + FMath::Max(Up, 0.f);
		Play(S, ESurferClip::Ride);
		if (S.MoodTime >= S.RideSide)
		{
			S.Vel = FVector(S.Vel.X * 0.55f, S.Vel.Y * 0.55f, 260.f);
			S.SpinSpeed = Dice.FRandRange(-300.f, 300.f);
			SetMood(S, ESurferMood::Fly);
			Play(S, ESurferClip::Slide, 1.f, true);
			Round->Noise("Slide", S.Pos);
		}
		return;
	}
	if (S.Mood == ESurferMood::Slide)
	{
		const FVector2f V(S.Vel.X, S.Vel.Y);
		const float Speed = V.Size();
		float Left = FMath::Max(Speed - 1500.f * Dt, 0.f);
		S.Vel = Speed > 1.f ? S.Vel * (Left / Speed) : FVector::ZeroVector;
		const FVector2f From = S.Flat(), Next(S.Pos.X + S.Vel.X * Dt, S.Pos.Y + S.Vel.Y * Dt);
		// Stop ground slides at walls and deep water so pushes cannot shove surfers off landing beaches or out of reach.
		const bool bWall = !S.Info->bFlies && Grid.IsLoaded() && Grid.CanWalk(From) && (!Grid.CanWalk(Next) || (FVector2f::DistSquared(From, Next) > 10000.f && !Grid.CanWalk((From + Next) * 0.5f)));
		if (bWall) { S.Vel = FVector::ZeroVector; Left = 0.f; }
		else { S.Pos.X = Next.X; S.Pos.Y = Next.Y; }
		S.Pos.Z = Ground(S.Flat(), S.Pos.Z) + S.Lift;
		Play(S, ESurferClip::Slide);
		// Whoever is stuck in slush, in a globe or in front of a camera gets up again, and is still stuck. The others lie there until it's over.
		const bool bStuck = (S.StopClip == ESurferClip::SlushCaught || S.StopClip == ESurferClip::SlushStuck || S.StopClip == ESurferClip::Trapped || S.StopClip == ESurferClip::Caught || S.StopClip == ESurferClip::Guilty) && Has(S, S.StopClip);
		if (Left <= 0.f && (Now >= S.StopUntil || bStuck)) SetMood(S, ESurferMood::GetUp);
		return;
	}
	if (S.Mood == ESurferMood::GetUp)
	{
		Play(S, ESurferClip::GetUp, 1.6f);
		if (S.MoodTime > 0.42f)
		{
			if (OnTheWay(S) == ESurferMood::GoHome) S.Along = Nearest(S, 45.f);
			// A push doesn't make anyone forget their tower, as long as it still stands and isn't far.
			const ATowerActor* T = S.Tower != INDEX_NONE && Now >= S.AngryUntil ? Round->Tower(S.Tower) : nullptr;
			if (T && (T->IsKnockedOut() || FVector::DistSquared2D(T->GetActorLocation(), S.Pos) > FMath::Square(3500.f))) T = nullptr;
			if (!T) S.Tower = INDEX_NONE;
			SetMood(S, S.Lure ? ESurferMood::Gather : T ? ESurferMood::HitTower : Now < S.AngryUntil ? ESurferMood::Chase : OnTheWay(S));
		}
		return;
	}
	if (S.Info->bBoss && Now < S.StaggerUntil) { S.ClipRate = 0.f; return; }
	if (Fresh.Knows(S)) { if (Fresh.Move(S, Dt)) return; }
	else if (S.Info->bBoss && S.Kind && MoveBoss(S, Dt)) return;
	if (Now < S.StopUntil)
	{
		if (Stiff(S) && !PopPose(S.StopClip)) S.ClipRate = 0.f;
		else if (S.StopClip == ESurferClip::WhichWay && S.StopUntil <= S.SoftUntil)
		{
			// Flail on the way down, kick on the ground, then get up just
			// before running. Slide ends in the starting pose of GetUp.
			if (S.StopUntil - Now < .65) Play(S, ESurferClip::GetUp, 1.2f);
			else if (S.MoodTime < .65f + .35f * S.Look) Play(S, ESurferClip::Spun, 1.25f + .35f * S.Look);
			else Play(S, ESurferClip::Slide, 1.f + .4f * S.Look);
		}
		else Play(S, S.StopClip);
		return;
	}

	const bool bLow = S.Info->bFlies && !InAir(S);
	if (S.Info->bFlies) S.Lift = FMath::FInterpTo(S.Lift, bLow ? 0.f : Special.FliesAt(S, FlyHeight(S)) + 35.f * FMath::Sin(Now * 1.3 + S.Look * 20.f), Dt, bLow ? 7.f : 1.8f);
	const float Usual = S.Info->Speed * 100.f * SpeedScale * S.WalkShare(Now) * (bLow ? 0.6f : 1.f) * (S.Info->bBoss ? S.Boss.Haste : Special.Pace(S)) * FMapTrick::PaceFor(S);
	const float Pace = S.Info->bHuntsCar && Car ? FMath::Min(Usual, FMath::Max(Car->CouldDrive() * GoosePace, 300.f)) : Usual;
	const auto Face = [&](const FVector2f& D, float Rate)
	{
		if (D.IsNearlyZero()) return;
		const float Want = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X));
		S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, Want) * FMath::Min(Rate * Dt, 1.f);
	};
	// Room between surfers. Everyone gives way a little, so a crowd flows instead of stacking.
	FVector2f Away = FVector2f::ZeroVector;
	if (PrecomputedAway)
	{
		Away = *PrecomputedAway;
	}
	else if (!FSpeedLab::bNoSurferThink)
	{
		const float MyRoom = Personal * 0.5f * Kind(S).Wide;
		const auto GiveWay = [&](const FSurfer& O)
		{
			if (O.Id == S.Id || O.Info->bFlies != S.Info->bFlies) return;
			const float Room = MyRoom + Personal * 0.5f * Kind(O).Wide;
			FVector2f D = S.Flat() - O.Flat();
			const float L = D.Size();
			if (L >= Room) return;
			if (L < 1.f) D = FVector2f((S.Id * 7919) % 13 - 6.f, (S.Id * 104729) % 13 - 6.f);
			Away += D.GetSafeNormal() * (1.f - L / Room);
		};
		Near(S.Flat(), MyRoom + Personal * 0.5f * Widest, [&](FSurfer& O) { if (!O.Info->bBoss) GiveWay(O); });
		for (const int32 i : Bosses) if (!Surfers[i].bDead && !Surfers[i].bUnder) GiveWay(Surfers[i]);
		Away = Away.GetClampedToMaxSize(1.6f) * 210.f;
	}
	const auto Step = [&](const FVector2f& V)
	{
		S.Pos.X += V.X * Dt; S.Pos.Y += V.Y * Dt;
		const float Floor = Ground(S.Flat(), S.Pos.Z);
		// Over an edge while running after the car: they fall instead of gliding down the wall.
		if (!S.Info->bFlies && !S.Info->bBoss && S.Pos.Z - Floor > 130.f && (S.Mood == ESurferMood::Chase || S.Mood == ESurferMood::GoHome || S.Mood == ESurferMood::Roam)) { KnockDown(S, FVector(V.X, V.Y, 60.f)); return; }
		S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Floor + S.Lift, Dt, S.Info->bFlies ? 5.f : 16.f);
	};
	// A move plays at normal speed when they go as fast as the numbers say, so feet keep hold of the ground.
	const float Stride = Kind(S).Stride > 0.f ? Kind(S).Stride * 100.f : S.Kind ? S.Info->Speed * 100.f : 400.f;
	const auto WalkRate = [&](float V) { return FMath::Clamp(V / Stride, 0.25f, 1.6f); };

	if (FSpeedLab::bNoSurferThink)
	{
		// Walking only (no AI decisions, separation, special brains, or lures): march straight down the road.
		S.Along = FMath::Min(S.Along + Pace * 0.01f * Dt, R.Length());
		const FVector2f GoalPt = R.At(S.Along, S.Off);
		const FVector2f Dir2 = (GoalPt - S.Flat()).GetSafeNormal();
		Face(Dir2, 9.f);
		Play(S, ESurferClip::Run, WalkRate(Pace));
		Step(Dir2 * Pace);
		return;
	}

	// ---- around the car, hand in hand
	if (Newer.Move(S, Dt, Pace, Away)) return;

	// ---- busy with a job of their own
	if (Special.Move(S, Dt, Pace, Away)) return;

	// ---- whatever the towers talked them into
	if (MoveTricked(S, Dt, Pace, Away)) return;

	// ---- to something better than a water tank
	if (S.Lure)
	{
		FAttraction* A = Attraction(S.Lure);
		if (!A || Now >= S.LureUntil || (A->bGroundOnly && InAir(S)))
		{
			if (A && Now >= S.LureUntil && S.bLureThere && A->Leaves)
			{
				const TFunction<void(FSurfer&)> LeaveFn = A->Leaves;
				LeaveFn(S);
				if (S.bDead || !S.Lure) return;
			}
			Unlure(S);
		}
		else
		{
			if (S.Mood != ESurferMood::Gather) SetMood(S, ESurferMood::Gather);
			if (A->Tower != INDEX_NONE) { S.HeldBy = A->Tower; S.HeldUntil = Now + 3.0; }
			const FVector2f To = FVector2f(A->At.X, A->At.Y) - S.Flat();
			// Everyone has a favourite distance, so they stand in loose rings. Whoever has arrived doesn't mind being shoved about a bit.
			const float Own = A->Own ? A->Own(S) : -1.f;
			const float Close = Own >= 0.f ? Own : (A->Ring + 0.4f + S.Look * 1.8f) * 100.f + (Kind(S).Wide - 1.f) * 60.f;
			if (!S.bSwinging && To.Size() > Close + (S.bLureThere ? 220.f : 0.f))
			{
				const float Run = Pace * A->Speed;
				Face(To, 9.f);
				if (A->GoClip != ESurferClip::Run && Has(S, A->GoClip)) Play(S, A->GoClip, FMath::Clamp(Run / A->GoStride, 0.5f, 2.5f)); else Play(S, ESurferClip::Run, WalkRate(Run));
				Step(To.GetSafeNormal() * Run + Away);
				return;
			}
			if (!S.bLureThere)
			{
				// The time starts now. The way there doesn't count.
				S.bLureThere = true;
				S.LureUntil = Now + S.LureStay;
				RestOf(S, A->Kind) = S.LureUntil + A->Rest;
				S.NextAttack = Now + Dice.FRand() * S.Info->AttackSeconds;
				if (A->Arrives) { const TFunction<void(FSurfer&)> Tell = A->Arrives; Tell(S); if (S.bDead) return; A = Attraction(S.Lure); if (!A) return; }
			}
			Face(To, 9.f);
			if (A->bKeepClip && Has(S, A->Clip))
			{
				Play(S, A->Clip); Step(Away);
				if (A->Poke && Now >= S.NextAttack)
				{
					S.NextAttack = Now + S.Info->AttackSeconds;
					const TFunction<void(FSurfer&)> HitFn = A->Poke;
					HitFn(S);
					if (S.bDead) return;
				}
			}
			else if (S.bSwinging || (A->Poke && Now >= S.NextAttack)) Swing(S, Dt, false);
			else if (Own >= 0.f)
			{
				// They keep their distance, so they only make room to the left and right.
				const FVector2f Ahead = To.GetSafeNormal(), Aside(-Ahead.Y, Ahead.X);
				const float Pull = FMath::Min(6.f, 1.f / FMath::Max(Dt, 1e-4f));
				Play(S, A->OwnClip); Step(Ahead * (To.Size() - Own) * Pull + Aside * FVector2f::DotProduct(Away, Aside));
			}
			else { Play(S, Has(S, A->Clip) ? A->Clip : ESurferClip::Cheer); Step(Away); }
			return;
		}
	}

	// After the last swing, let a parked car breathe. The ordinary point-blank rule below
	// must not keep these same riders at its bumper once their chase is over.
	const bool bSpent = S.bRodeToCar && !S.bSwinging && S.RiderSwings >= FNonstop::Num("SurfSwings");
	if (bSpent) S.AngryUntil = 0.;

	// ---- after the car
	if (Car && !S.Info->bBoss && S.Info->CarDamage > 0.f && (S.Mood == ESurferMood::Chase || Now < S.AngryUntil || S.Info->bHuntsCar))
	{
		const FVector2f C(Car->GetActorLocation().X, Car->GetActorLocation().Y);
		const FVector2f To = C - S.Flat();
		const float Far = To.Size();
		// Whoever turned to the car by themselves doesn't walk into a wall for it.
		const bool bWall = S.CarLeash > 0.f && Grid.IsLoaded() && !Grid.CanWalk(S.Flat() + To.GetSafeNormal() * 90.f);
		if (S.Info->bHuntsCar || (Now < S.AngryUntil && !bWall && Far < FMath::Max3(S.CarLeash, Round->Rule("AggroLeash"), AFinds::CallRadius) * 100.f))
		{
			if (S.Mood != ESurferMood::Chase) { SetMood(S, ESurferMood::Chase); S.Tower = INDEX_NONE; }
			// From the edge of the car, so a truck or a giant buggy is as easy to reach as a small one.
			const float Gap = Round->GapToCar(S.Pos), Reach = S.Info->AttackRange * 100.f - 20.f;
			if (S.Info->bHuntsCar)
			{
				// Geese run in wide curves and keep running while they bite, so a sharp turn shakes them off.
				const float Want = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
				S.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(S.Yaw, Want), -110.f * Dt, 110.f * Dt);
				const FVector2f Nose(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw)));
				const float Ahead = FVector2f::DotProduct(Nose, To.GetSafeNormal());
				if (S.bSwinging || (Gap < Reach && Ahead > 0.6f && Now >= S.NextAttack)) Swing(S, Dt, true);
				else Play(S, ESurferClip::Run, WalkRate(Pace));
				// Stops with the beak at the bumper instead of inside the car, but keeps up with a car that drives away.
				const FVector& Drive = Car->GetState().Velocity;
				const float Flees = FMath::Max(FVector2f::DotProduct(FVector2f(Drive.X, Drive.Y), To.GetSafeNormal()), 0.f);
				Step(Nose * FMath::Min(Flees + Pace * FMath::Clamp((Gap - 150.f) / 260.f, Ahead > 0.3f ? 0.f : 0.5f, 1.f), Pace) + Away);
				return;
			}
			Face(To, 9.f);
			if (S.bSwinging || (Gap < Reach && Now >= S.NextAttack)) { Swing(S, Dt, true); Step(Away); return; }
			if (Gap < Reach - 45.f) { Play(S, ESurferClip::Idle); Step(Away); }
			else
			{
				// Whoever turned to the car by themselves is in a hurry to get there.
				const float Run = S.CarLeash > 0.f ? Pace * CarDrawPace : Pace;
				Play(S, ESurferClip::Run, WalkRate(Run) * 1.1f); Step(To.GetSafeNormal() * Run + Away);
			}
			return;
		}
		if (S.CarLeash > 0.f) LeaveCar(S);
		if (OnTheWay(S) == ESurferMood::GoHome) S.Along = Nearest(S, 60.f);
		SetMood(S, OnTheWay(S));
	}
	// A kite drops straight down onto the marked patch. It can't steer after the warning.
	if (InAir(S) && S.Info->Name == "KiteSurfer" && S.Info->CarDamage > 0.f)
	{
		if (S.bSwinging && S.bSwingAtCar && (!bAllHitCar || !bKiteDives || !Car))
		{
			S.bSwinging = false;
			S.NextAttack = Now + S.Info->AttackSeconds;
		}
		if (Car && bAllHitCar && bKiteDives)
		{
			if (S.bSwinging && S.bSwingAtCar) { Swing(S, Dt, true); return; }
			if (!S.bSwinging && Now >= S.NextAttack && (S.Mood == ESurferMood::Walk || S.Mood == ESurferMood::HitTank)
				&& FVector::DistSquared2D(Car->GetActorLocation(), S.Pos) < 1500. * 1500.
				&& (Car->GetState().GroundedWheels || Car->GetState().AirTime < 0.15f)
				&& Round->GapToCar(S.Pos) < S.Info->AttackRange * 100.f - 20.f
				&& FMath::Abs(Car->GetActorLocation().Z - Ground(S.Flat(), S.Pos.Z)) < 260.f
				&& Swinging < FMath::RoundToInt(Round->Rule("CarHitLimit")))
			{
				Swing(S, Dt, true);
				return;
			}
		}
	}
	// ---- the car right beside them: everybody hits it with their own attack, and walks on once it's gone
	if (!bSpent && Car && bAllHitCar && !S.Info->bBoss && S.Info->CarDamage > 0.f && !InAir(S) && (S.Mood == ESurferMood::Walk || S.Mood == ESurferMood::GoHome || S.Mood == ESurferMood::Roam || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower) && (!S.bSwinging || S.bSwingAtCar))
	{
		const FVector At = Car->GetActorLocation();
		const FVector2f To = FVector2f(At.X, At.Y) - S.Flat();
		const FBuggyState& Its = Car->GetState();
		const bool bNear = FMath::Abs(To.X) < 1500.f && FMath::Abs(To.Y) < 1500.f && FMath::Abs(At.Z - S.Pos.Z) < 260.f && (Its.GroundedWheels > 0 || Its.AirTime < 0.15f) && Round->GapToCar(S.Pos) < S.Info->AttackRange * 100.f - 20.f;
		if (S.bSwinging || (bNear && Now >= S.NextAttack && Swinging < FMath::RoundToInt(Round->Rule("CarHitLimit")))) { Face(To, 9.f); Swing(S, Dt, true); Step(Away * 0.4f); return; }
		// Between two hits they wait for a car that is stuck, but not for one that drives by.
		if (bNear && Now < S.NextAttack && Its.Velocity.Size2D() < 300.f) { Face(To, 9.f); Play(S, ESurferClip::Idle); Step(Away * 0.4f); return; }
	}
	if (S.Info->bFlies && S.Mood != ESurferMood::HitTank)
	{
		// Straight to the tank, over everything.
		const FVector2f To = Map->Tank - S.Flat();
		S.Along = FMath::Max(R.Length() - To.Size() / 100.f, 0.f);
		if (To.Size() < TankRing + 260.f) { PickTankSlot(S); SetMood(S, ESurferMood::HitTank); return; }
		if (S.Mood != ESurferMood::Walk) SetMood(S, ESurferMood::Walk);
		const FVector2f U = To.GetSafeNormal();
		const float Sway = FMath::Sin(Now * 0.7 + S.Look * 30.f) * 0.35f;
		Face(U + FVector2f(-U.Y, U.X) * Sway, 3.f);
		Play(S, ESurferClip::Run, 1.f);
		Step(U * Pace + FVector2f(-U.Y, U.X) * Sway * Pace + Away);
		return;
	}

	// ---- at the tank
	if (S.Mood == ESurferMood::HitTank)
	{
		const float A = S.TankSlot % 1000 * (SlotWidth / TankRing), Ring = TankRing + S.TankSlot / 1000 * 125.f + (S.Info->bBoss ? 480.f : 0.f);
		const FVector2f Spot = Map->Tank + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring;
		const FVector2f To = Spot - S.Flat();
		if (To.Size() > 60.f && !S.bSwinging) { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * FMath::Min(Pace, To.Size() * 6.f) + Away * 0.5f); return; }
		Face(Map->Tank - S.Flat(), 8.f);
		if (Now < S.GroggyUntil)
		{
			// Already at the tank. Standing still pays off the remaining time
			// twice as fast as walking at half speed.
			S.StopUntil = Now + .5 * (S.GroggyUntil - Now);
			S.StopClip = ESurferClip::WhichWay;
			S.GroggyUntil = S.StopUntil;
			return;
		}
		if (S.bSwinging || Now >= S.NextAttack) Swing(S, Dt, false); else Play(S, ESurferClip::Idle);
		return;
	}

	// ---- at a tower
	if (S.Mood == ESurferMood::HitTower)
	{
		ATowerActor* T = Round->Tower(S.Tower);
		if (!T || T->IsKnockedOut()) { S.Tower = INDEX_NONE; if (OnTheWay(S) == ESurferMood::GoHome) S.Along = Nearest(S, 40.f); SetMood(S, OnTheWay(S)); return; }
		const FVector2f To = FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat();
		if (To.Size() > T->Girth() + (Kind(S).Wide - 1.f) * 60.f + Kind(S).Stand && !S.bSwinging) { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * Pace + Away); return; }
		Face(To, 8.f);
		if (S.bSwinging || Now >= S.NextAttack) Swing(S, Dt, false); else { Play(S, ESurferClip::Idle); Step(Away); }
		return;
	}

	// ---- free, over the open ground
	if (S.Mood == ESurferMood::Roam)
	{
		if (S.Info->TowerAggro > 0.f)
			if (const int32 T = TowerNear(S); T != INDEX_NONE) { S.Tower = T; SetMood(S, ESurferMood::HitTower); return; }
		if (FVector2f::Distance(S.Flat(), Map->Tank) < TankRing + 260.f) { PickTankSlot(S); SetMood(S, ESurferMood::HitTank); return; }
		const FVector2f D = Heading(S, Dt);
		FVector2f V = D * Pace + Away;
		// Nobody gets pushed into a wall or off a cliff by the crowd.
		if (!Grid.CanWalk(S.Flat() + V.GetSafeNormal() * 70.f)) V = D * Pace;
		Face(D, 6.f);
		Play(S, ESurferClip::Run, WalkRate(Pace));
		Step(V);
		return;
	}

	// ---- back to the road
	if (S.Mood == ESurferMood::GoHome)
	{
		const FVector2f Spot = R.At(S.Along + 1.5f, FMath::Clamp(S.WantOff, -FMath::Min(300.f, Room(S.Road, S.Along + 1.5f)), FMath::Min(300.f, Room(S.Road, S.Along + 1.5f))));
		const FVector2f To = Spot - S.Flat();
		if (To.Size() < 260.f)
		{
			S.Off = FVector2f::DotProduct(S.Flat() - R.At(S.Along), R.Side[FMath::Clamp(FMath::RoundToInt(S.Along), 0, R.Side.Num() - 1)]);
			SetMood(S, ESurferMood::Walk);
		}
		else { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * Pace + Away); return; }
	}

	// ---- along the road
	if (S.Info->TowerAttackChance > 0.f)
	{
		const int32 T = Round->TowerBeside(S.Road, S.Along);
		if (T != INDEX_NONE && T != S.CheckedTower)
		{
			S.CheckedTower = T;
			if (Dice.FRand() < S.Info->TowerAttackChance) { S.Tower = T; SetMood(S, ESurferMood::HitTower); return; }
		}
	}
	if (S.bFree && S.Along >= S.LeaveAt) { S.StuckAt = S.Flat(); S.StuckTime = 0.f; SetMood(S, ESurferMood::Roam); return; }
	const FVector2f F = R.Forward(S.Along), Side(-F.Y, F.X);
	S.Along += (Pace + FVector2f::DotProduct(Away, F) * 0.6f) * Dt / 100.f;
	S.Off = FMath::Clamp(S.Off + (FVector2f::DotProduct(Away, Side) + (S.WantOff - S.Off) * 0.25f) * Dt, -Room(S.Road, S.Along), Room(S.Road, S.Along));
	if (S.Along >= R.Length() - 3.f || FVector2f::Distance(S.Flat(), Map->Tank) < TankRing + 260.f) { PickTankSlot(S); SetMood(S, ESurferMood::HitTank); return; }
	const FVector2f Spot = R.At(S.Along, S.Off);
	const FVector2f D = Spot - S.Flat();
	Step(D / FMath::Max(Dt, 0.001f) * FMath::Min(12.f * Dt, 1.f));
	Face(F + D * 0.002f, 7.f);
	Play(S, ESurferClip::Run, WalkRate(Pace));
}

void ACrowd::PickTankSlot(FSurfer& S)
{
	if (S.TankSlot != INDEX_NONE) return;
	const FVector2f D = S.Flat() - Map->Tank;
	const int32 PerRing = FMath::FloorToInt(2.f * PI * TankRing / SlotWidth);
	const int32 Home = FMath::RoundToInt(FMath::Fmod(FMath::Atan2(D.Y, D.X) + 2.f * PI, 2.f * PI) * TankRing / SlotWidth);
	// Four rows were plenty for 450 surfers. With more, the next rows keep them from standing inside each other.
	constexpr int32 Rows = 8;
	for (int32 Ring = 0; Ring < Rows; ++Ring) for (int32 k = 0; k < 28; ++k)
	{
		const int32 Slot = ((Home + (k % 2 ? 1 : -1) * ((k + 1) / 2)) % PerRing + PerRing) % PerRing;
		// Leave the garage doors free, front and back.
		const float A = Slot * SlotWidth / TankRing;
		if (FMath::Abs(FMath::Cos(A)) < 0.36f) continue;
		const int32 Id = Ring * 1000 + Slot;
		if (TakenSlots.Contains(Id)) continue;
		TakenSlots.Add(Id);
		S.TankSlot = Id;
		return;
	}
	S.TankSlot = Rows * 1000 + Home % PerRing;
}

void ACrowd::Swing(FSurfer& S, float Dt, bool bAtCar)
{
	if (!S.bSwinging)
	{
		if (bAtCar && Swinging >= FMath::RoundToInt(Round->Rule("CarHitLimit"))) { Play(S, ESurferClip::Idle); return; }
		S.bSwinging = true; S.bSwingAtCar = bAtCar; S.SwingTime = 0.f;
		if (bAtCar) { ++Swinging; if (S.bRodeToCar) ++S.RiderSwings; }
		static const TMap<FName, FName> Shouts = { { "SmallSurfer", "SmallAttack" }, { "TowerBreaker", "BreakerAttack" }, { "CarHunter", "GooseAttack" }, { "KiteSurfer", "KiteAttack" }, { "CrowdCarrier", "CarrierAttack" }, { "WorriedMum", "MumAttack" }, { "TireRoller", "TireTank" }, { "SurfVan", "VanRam" }, { "BoardGiant", "TinySmash" }, { "KiteCaptain", "CaptainSwoop" }, { "SharkRider", "SharkRiderBite" }, { "SurferKing", "KingAttack" } };
		if (const FName* Shout = Shouts.Find(S.Info->Name)) Round->Noise(*Shout, S.Pos);
		else if (S.Info->Name == "Lullaby") Round->Detail("lullaby_bonk", S.Pos, 1.f);
		else if (S.Info->Name == "Twins") Round->Detail("twins_attack", S.Pos, 2.f, true);
		else if (S.Info->Name == "Builder") Round->Detail("builder_swats", S.Pos, 1.f);
		S.KiteLands = bAtCar && S.Info->Name == "KiteSurfer" && InAir(S) ? KiteWarning : 0.f;
		if (S.KiteLands > 0.f)
		{
			const FVector Mark(S.Pos.X, S.Pos.Y, Ground(S.Flat(), S.Pos.Z) + 18.f);
			Round->Fx()->Ring(Mark, S.Info->AttackRange * 100.f, FLinearColor(1.f, .24f, .035f), S.KiteLands);
		}
		Play(S, ESurferClip::Attack, S.KiteLands > 0.f ? Kind(S).Lands / S.KiteLands : 1.f, true);
	}
	const float Was = S.SwingTime;
	S.SwingTime += Dt;
	const FKind& K = Kind(S);
	const FClip& C = K.Clips[(int32)ESurferClip::Attack];
	const float Lands = S.KiteLands > 0.f ? S.KiteLands : FMath::Min(K.Lands, S.Info->AttackSeconds * 0.6f);
	const bool bImpact = Was < Lands && S.SwingTime >= Lands;
	if (S.KiteLands > 0.f)
	{
		// Tug up on the lines, drop the board, then climb back out. Sample the bottom even on a long frame.
		const float U = bImpact ? 1.f : S.SwingTime / Lands;
		const float Dive = U < 1.f ? FMath::SmoothStep(.35f, 1.f, U) : 1.f - FMath::SmoothStep(0.f, .3f, S.SwingTime - Lands);
		const float Lift = S.Lift + 100.f * FMath::Sin(PI * FMath::Min(U * 1.6f, 1.f));
		S.Pos.Z = Ground(S.Flat(), S.Pos.Z) + FMath::Lerp(Lift, 95.f, Dive);
		if (bImpact) Round->FoamPuff(S.Pos, 0.8f);
	}
	if (bImpact)
	{
		if (S.bSwingAtCar) Round->SwingAtCar(S);
		else if (S.Mood == ESurferMood::HitTank) Round->HurtTank(S.Info->TankDamage * Force(S) / (S.Part < 1.f ? ARoundGame::FloodTough(Round->Wave()) : 1.f), // sturdier only so that they are around the car for longer
			 S.Pos, S.Info->Name.ToString(), !S.Info->bBoss);
		else if (S.Mood == ESurferMood::HitTower) Round->SwingAtTower(S.Tower, S.Info->TowerDamage * Force(S));
		else if (S.Mood == ESurferMood::Gather) if (const FAttraction* A = Attraction(S.Lure); A && A->Poke) { const TFunction<void(FSurfer&)> Hit = A->Poke; Hit(S); if (S.bDead) return; }
	}
	const float Length = S.KiteLands > 0.f ? Lands + .3f : C.bReal ? FMath::Clamp((C.Count - 1) / C.Fps, 0.5f, S.Info->AttackSeconds) : 0.7f;
	if (S.SwingTime >= Length) { S.bSwinging = false; S.NextAttack = Now + FMath::Max(S.Info->AttackSeconds - Length, 0.05f); }
}

// ---------------------------------------------------------------- what happens to them

void ACrowd::SetMood(FSurfer& S, ESurferMood Mood)
{
	if (Mood != ESurferMood::HitTank && S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	S.bSurfsToCar = S.bRidesIn = S.bInBreaker = false;
	S.Mood = Mood;
	S.MoodTime = 0.f;
	S.bSwinging = false;
}

void ACrowd::Play(FSurfer& S, ESurferClip Clip, float Rate, bool bRestart)
{
	if (Clip == ESurferClip::Run && Now < S.GroggyUntil && Has(S, ESurferClip::WhichWay))
	{
		Clip = ESurferClip::WhichWay;
		Rate = 1.f;
	}
	if (Clip == ESurferClip::Run && Now < S.HotUntil && Kind(S).Clips[(int32)ESurferClip::HotFeet].bReal) { Clip = ESurferClip::HotFeet; Rate = 1.f; }
	S.ClipRate = Rate;
	if (S.Clip == Clip && !bRestart) return;
	S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f;
	S.Clip = Clip;
	S.ClipTime = Kind(S).Clips[(int32)Clip].bLoop ? S.Look * 1.7f : 0.f;
}

float ACrowd::Hurt(FSurfer& S, float Damage, const FDamageFrom& From)
{
	if (!IsFoe(S) || Damage <= 0.f) return 0.f;
	Damage *= FMax::Boost(*Round, From, &S) * TowerSquares::Hits(*Round, S, From) * Taken(S);
	if (S.Props & SmallCrowd::HardHat) Damage *= FSmallSurprises::HatShare;
	if (S.Info->bFlies && Now < S.DownUntil) Damage *= S.DownTaken;
	if (S.Info->bBoss && S.Kind) Damage = BossTakes(S, Damage, From);
	if (!From.bEnvironment && !From.IsCar() && From.Item.IsNone()) Damage *= ARoundGame::TowerPower;
	Damage *= FStripped::Times(S.Id, Now) * (From.IsCar() ? 1.f : FPluggedIn::ShareOf(From.Tower)); // Alien abduction and Storm grid
	Damage = Special.Takes(S, From.bEnvironment ? Damage : Newer.Takes(S, Damage, From), From);
	Damage = Fresh.Takes(S, Damage, From) * (From.bEnvironment ? 1.f : FTrucks::Queued(*Round, S, From));
	const float Real = (From.bPlughole && !S.Info->bBoss) || (Now < S.SoftUntil && Damage > 0.f) ? S.Health : FMath::Min(S.Health, Damage);
	S.Health -= Real;
	if (Real > S.MaxHealth * 0.02f) FClearFight::Hit(S.Flash, Now, S.FlashRest);
	if (!From.bEnvironment) Round->SurferHurt(S, Real, From);
	AEndless::Touched(Round, S, From);
	TowerSquares::Touched(*this, *Round, S, From);
	if (From.IsCar() && Dice.FRand() < S.Info->TurnsOnCarChance) Anger(S);
	if (S.Health <= 0.001f && !Special.Saves(S)) Beat(S, From);
	return Real;
}

float ACrowd::PlaceAtSea(FSurfer& S, int32 Together)
{
	const float Most = ARoundGame::Try(ARoundGame::LandingTry, "LandingRoom");
	const FRoad& R = Map->Roads[S.Road];
	if (Most <= 0.f) return Dice.FRand() * 14.f;
	const float Was = FVector2f::Distance(S.Flat(), R.At(0.f)) / 100.f, Longest = FMath::Max(R.Length() * .5f, 14.f);
	float Deep = FMath::Clamp(Together * 15.f / Most, 14.f, Longest), Along = 0.f;
	for (int32 Try = 0; Try < 12; ++Try, Deep = FMath::Min(Deep * 1.15f, Longest))
	{
		Along = Dice.FRand() * FMath::Min(Deep, FMath::Max(Was, 14.f));
		const float Wide = Room(S.Road, Along);
		S.Off = S.WantOff = Dice.FRandRange(-Wide, Wide);
		if (TakeRoom(S, R.At(Along, S.Off))) break;
	}
	return Along;
}

void ACrowd::BlowToSea(FSurfer& S, float Along)
{
	if (!IsFoe(S) || InAir(S) || S.Info->bBoss || S.Mood == ESurferMood::Held) return;
	if (S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	const FRoad& R = Map->Roads[S.Road];
	S.Along = Along; bRoadDirty = true; S.Tower = INDEX_NONE; S.Lure = 0; S.bLureThere = false; S.AngryUntil = 0; S.bSwinging = false;
	const FVector2f P = R.At(Along, S.Off);
	S.Pos = FVector(P.X, P.Y, RoadGround(S.Road, Along, S.Off) + 700.f);
	S.Was = S.Pos; S.Vel = FVector(0, 0, -200.f);
	SetMood(S, ESurferMood::Fly);
	Play(S, ESurferClip::WipeoutA, 1.f, true);
}

void ACrowd::Anger(FSurfer& S)
{
	if (S.Info->CarDamage > 0.f && (S.Info->TurnsOnCarChance > 0.f || S.Info->bHuntsCar)) S.AngryUntil = Now + Round->Rule("AggroSeconds");
}

void ACrowd::Beat(FSurfer& S, const FDamageFrom& From)
{
	if (S.Mood == ESurferMood::Held || S.Info->bBoss)
		if (FMapTrick* Trick = FMapTrick::Get()) Trick->Beaten(S);
	S.bDead = true;
	--AliveCount;
	const bool bFrozen = Now < S.FrozenUntil;
	if (S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	// Off they go, away from whatever got them.
	FVector2f Dir = S.Flat() - Round->SourceOf(From);
	Dir = Dir.IsNearlyZero() ? FVector2f(1, 0) : Dir.GetSafeNormal();
	const FKind& K = Kind(S);
	const float Kick = FMath::Max(FVector2f(S.Vel.X, S.Vel.Y).Size() * 0.8f, Dice.FRandRange(320.f, 620.f));
	// Crowd carriers are too heavy to fly, unless somebody really throws them.
	const bool bThrown = S.EndClip == ESurferClip::Flying && Has(S, ESurferClip::Flying);
	S.Vel = !S.Kick.IsZero() ? S.Kick * (bThrown ? 1.f : FMath::Max(K.Kick, 0.25f)) : FVector(Dir.X * Kick + Dice.FRandRange(-120.f, 120.f), Dir.Y * Kick + Dice.FRandRange(-120.f, 120.f), Dice.FRandRange(420.f, 720.f)) * K.Kick;
	if (S.Info->bBoss) S.Vel = FVector::ZeroVector;
	S.GoneAt = Now + K.Lasts;
	S.Pos.Z += 10.f;
	S.SpinSpeed = K.Kick > 0.5f ? Dice.FRandRange(260.f, 620.f) * (Dice.FRand() < 0.5f ? -1.f : 1.f) : 0.f;
	S.Mood = ESurferMood::Fly; S.MoodTime = 0.f; S.bSwinging = false;
	const bool bOwnEnd = S.EndClip != ESurferClip::Num && (K.Kick > 0.5f || bThrown) && !S.Info->bFlies && K.Clips[(int32)S.EndClip].bReal;
	if (bOwnEnd) S.SpinSpeed *= 0.4f;
	if (S.Info->bFlies && S.Info->bBoss && S.Kind)
	{
		// The kite captain's end starts up there but stands on the ground, so he changes over at once, without a blend.
		S.Lift = 0.f; S.Pos.Z = Ground(S.Flat(), S.Pos.Z);
		Play(S, ESurferClip::WipeoutA, 1.f, true); S.ClipBlend = 1.f;
		if (S.Info->Name != "KiteCaptain") Round->Noise("KiteCrash", S.Pos); // his own sound has it all
	}
	else if (S.Info->bFlies) { S.Vel.Z = 0.f; S.GoneAt = Now + 8.0; Play(S, ESurferClip::Slide, 1.f, true); }
	else Play(S, bOwnEnd ? S.EndClip : (ESurferClip)((int32)ESurferClip::WipeoutA + Dice.RandRange(0, 2)), 1.f, true);
	if (Now < S.FlatUntil && !S.Info->bBoss) S.GoneAt = Now; // a pancake doesn't fly, whoever pressed it shows the rest
	if (S.Info->BurstCount > 0 && !S.bWhole) Burst(S);
	Round->SurferBeaten(S, From);
	if (bFrozen && S.ShatterShare > 0.f)
	{
		const FDamageFrom Ice{ S.FrozenBy, NAME_None };
		const float Blast = S.MaxHealth * S.ShatterShare;
		const FVector At = S.Pos;
		Round->IceBurst(At, S.ShatterRadius);
		S.ShatterShare = 0.f;
		for (FSurfer* O : Gather(FVector2f(At.X, At.Y), S.ShatterRadius * 100.f)) Hurt(*O, Blast, Ice);
	}
}

void ACrowd::Leave(FSurfer& S, float Seconds)
{
	if (S.bDead) return;
	SetMood(S, ESurferMood::Fly); // gives back the place at the tank
	S.bDead = true;
	--AliveCount;
	S.Vel = FVector::ZeroVector; S.SpinSpeed = 0.f;
	S.GoneAt = Now + Seconds;
}

void ACrowd::BackToRoad(FSurfer& S)
{
	S.Tower = INDEX_NONE; S.AngryUntil = 0;
	WalkOn(S, 45.f);
}

void ACrowd::Burst(const FSurfer& S)
{
	// The coat swells first. They jump out on the pop.
	for (int32 i = 0; i < S.Info->BurstCount; ++i)
		Births.Add({ S.Info->BurstInto, S.Road, (float)FMath::Max(S.Along + Dice.FRandRange(-4.f, 4.f), 0.f), (float)(S.MaxHealth / FMath::Max(S.Info->Health, 0.01f)), S.Hits, S.Pos, Now + 0.47 });
}

void ACrowd::Ground(FSurfer& S, float Seconds, float Taken)
{
	if (!IsFoe(S) || !S.Info->bFlies) return;
	if (S.bSwinging && S.KiteLands > 0.f)
	{
		S.bSwinging = false;
		S.NextAttack = Now + S.Info->AttackSeconds;
	}
	if (S.Info->Name == "KiteCaptain" && S.Kind)
	{
		// He falls, gets up and takes off again as one long move, always just as long. Then he has learned something for a while.
		FBossState& B = S.Boss;
		const bool bDown = B.bFalls || FBossMoves::IsDown(B.Act);
		if (S.bDead || B.Act == EBossAct::Arrive || (!bDown && Now < B.Rest)) return;
		if (!bDown) { B.bFalls = true; S.Vel.Z = 0.f; S.DownTaken = 1.f; }
		Seconds = 5.f;
	}
	if (Now >= S.DownUntil) S.DownTaken = 1.f;
	S.DownUntil = FMath::Max(S.DownUntil, Now + Seconds);
	S.DownTaken = FMath::Max(S.DownTaken, Taken);
}

bool ACrowd::TakeRoom(const FSurfer& S, const FVector2f& To)
{
	const int32 Most = FMath::RoundToInt(ARoundGame::Try(ARoundGame::LandingTry, "LandingRoom"));
	if (Most <= 0 || S.Info->bFlies || S.Info->bBoss) return true;
	const auto Square = [](const FVector2f& P) { return FIntPoint(FMath::FloorToInt(P.X / 1000.f), FMath::FloorToInt(P.Y / 1000.f)); };
	if (Now < StandingAt || Now > StandingAt + .25)
	{
		StandingAt = Now;
		Standing.Reset();
		for (const FSurfer& O : Surfers)
		{
			if (O.bDead || O.bOurs || O.Info->bFlies || O.Mood == ESurferMood::Ride) continue;
			// Whoever slides or flies counts where they come down.
			const FVector2f V(O.Vel.X, O.Vel.Y);
			const float Goes = O.Mood == ESurferMood::Slide ? V.Size() / 3000.f : O.Mood == ESurferMood::Fly ? FMath::Max(float(O.Vel.Z), 0.f) / 750.f : 0.f;
			++Standing.FindOrAdd(Square(O.Flat() + V * Goes));
		}
	}
	const FIntPoint Here = Square(S.Flat()), There = Square(To);
	if (There == Here) return true;
	int32& Has = Standing.FindOrAdd(There);
	if (Has >= Most) return false;
	++Has;
	if (int32* Left = Standing.Find(Here)) *Left = FMath::Max(*Left - 1, 0);
	return true;
}

float ACrowd::RoomToSlide(const FSurfer& S, FVector2f& Way, float Metres)
{
	const FVector2f From = S.Flat(), Straight = Way;
	// As far as it goes, else a bit to the side, else less far. So a wave down the whole road leaves them all along it and not in one heap at the sea.
	for (const float Share : { 1.f, .75f, .5f, .25f })
		for (const float Turn : { 0.f, 35.f, -35.f })
		{
			const FVector2f D = Straight.GetRotated(S.Look < .5f ? Turn : -Turn), To = From + D * (Metres * Share * 100.f);
			if (Grid.IsLoaded() && (!Grid.CanWalk(To) || (Turn != 0.f && Grid.Left(To) < 0.f))) continue; // the sea and walls would stop them all on the same line
			if (!TakeRoom(S, To)) continue;
			Way = D;
			return Metres * Share;
		}
	return 0.f;
}

float ACrowd::RoomBack(const FSurfer& S, float Metres)
{
	for (const float Share : { 1.f, .85f, .7f, .55f, .4f, .25f, .1f }) if (TakeRoom(S, BackFrom(S, Metres * Share))) return Metres * Share;
	return 0.f;
}

void ACrowd::Push(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower, bool bForce)
{
	if (InAir(S)) { const ATowerActor* T = Round->Tower(ByTower); if (!T || !T->Info || T->Info->Name != "GiantFan") return; }
	if (!IsFoe(S) || (Now < S.PushRest && !bForce) || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held) return;
	const float P = Metres * S.Info->PushTaken * TowerSquares::Grip(*Round, S, ByTower);
	if (P <= 0.05f) return;
	if (Fresh.Pushed(S, P, Direction, ByTower, bForce)) { bRoadDirty = true; return; }
	if (S.Info->bBoss) { S.PushRest = Now + Round->Rule("PushRestSeconds"); if (S.Mood == ESurferMood::Walk) { S.Along = FMath::Max(S.Along - P, 0.f); bRoadDirty = true; } return; } // a boss only loses a little ground
	S.PushRest = Now + Round->Rule("PushRestSeconds");
	FVector2f D = Direction.IsNearlyZero() ? Uphill(S) : Direction.GetSafeNormal();
	float Slides = P;
	if (S.Part < 1.f && ByTower != INDEX_NONE && Direction.IsNearlyZero())
	{
		// One of a flood slides a bit his own way. Otherwise a wave down the road leaves hundreds on the same few metres of beach.
		D = D.GetRotated((S.Look - .5f) * 50.f);
		Slides *= .65f + .35f * FMath::Frac(S.Look * 7.f);
	}
	if (!bForce) Slides = RoomToSlide(S, D, Slides);
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
	if (Slides <= 0.05f) return;
	const float V = FMath::Sqrt(2.f * 1500.f * Slides * 100.f); // stops exactly that many metres away
	S.Vel = FVector(D.X * V, D.Y * V, 0);
	SetMood(S, ESurferMood::Slide);
	Play(S, ESurferClip::Slide, 1.f, true);
	Round->Noise("Slide", S.Pos);
}

void ACrowd::Stop(FSurfer& S, float Seconds, bool bFrozen, int32 ByTower, bool bForce)
{
	if (!IsFoe(S) || (!bForce && !CanStop(S))) return;
	Seconds *= TowerSquares::Grip(*Round, S, ByTower);
	if (S.Info->bBoss && !bForce)
	{
		S.StaggerUntil = FMath::Max(S.StaggerUntil, Now + Seconds * 0.1);
		S.StaggerRest = FMath::Max(S.StaggerRest, S.StaggerUntil + Round->Rule("StunRestSeconds"));
		if (bFrozen)
		{
			if (Now >= S.FrozenUntil) S.Smash = 0.f; // a brief stagger after thawing never re-arms Absolute Zero
			if (S.StaggerUntil > S.FrozenUntil) { S.FrozenUntil = S.StaggerUntil; S.FrozenBy = ByTower; }
		}
		if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
		return;
	}
	S.StopUntil = FMath::Max(S.StopUntil, Now + Seconds);
	S.StopClip = ESurferClip::Hit;
	S.StopRest = FMath::Max(S.StopRest, S.StopUntil + Round->Rule("StunRestSeconds"));
	if (S.Info->bBoss) S.StaggerRest = FMath::Max(S.StaggerRest, S.StopUntil + Round->Rule("StunRestSeconds"));
	S.bSwinging = false;
	if (bFrozen && S.StopUntil > S.FrozenUntil) { S.FrozenUntil = S.StopUntil; S.FrozenBy = ByTower; }
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
}

void ACrowd::Iced(FSurfer& S, float Seconds, int32 ByTower) const
{
	const float Rest = Round->IceHoldRest();
	if (Rest <= 0.f) { S.IcedBy = INDEX_NONE; return; }
	S.IcedBy = ByTower; S.IceRest = Now + Seconds + Rest;
}

void ACrowd::Chill(FSurfer& S, float Share, float Seconds, int32 ByTower)
{
	if (!IsFoe(S)) return;
	Share = FMath::Min(Round->Rule("MostSlow"), Share * S.Info->SlowTaken * TowerSquares::Grip(*Round, S, ByTower));
	if (Now >= S.SlowUntil || Share >= S.Slow) { S.Slow = Share; S.SlowUntil = Now + Seconds; }
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
}

void ACrowd::KnockDown(FSurfer& S, const FVector& Speed)
{
	if (!IsFoe(S) || S.Info->bBoss || S.Mood == ESurferMood::Held) return;
	if (S.Info->bFlies) { Ground(S, 4.f); S.Lift = 0.f; }
	S.Vel = Speed;
	S.SpinSpeed = Dice.FRandRange(-240.f, 240.f);
	SetMood(S, ESurferMood::Fly);
	Play(S, ESurferClip::Slide, 1.f, true);
	Round->Noise("Slide", S.Pos);
}

bool ACrowd::Hold(FSurfer& S, float Seconds, ESurferClip Clip, bool bForce)
{
	if (!IsFoe(S) || S.Mood == ESurferMood::Held || S.Info->bBoss || S.Info->PushTaken < 0.2f || (!bForce && Now < S.StopRest)) return false;
	if (S.Info->bFlies) { Ground(S, Seconds + 3.f); S.Lift = 0.f; }
	S.HoldUntil = Now + Seconds;
	S.StopRest = S.HoldUntil + Round->Rule("StunRestSeconds");
	S.HoldClip = Clip;
	S.Tower = INDEX_NONE; // wherever they end up, they forgot about it
	S.Vel = FVector::ZeroVector;
	S.Spin = S.SpinSpeed = 0.f;
	SetMood(S, ESurferMood::Held);
	Play(S, Clip, 1.f, true);
	return true;
}

void ACrowd::LetGo(FSurfer& S, const FVector& Speed, ESurferClip Clip)
{
	if (S.bDead || S.Mood != ESurferMood::Held) return;
	S.Vel = Speed;
	SetMood(S, ESurferMood::Fly);
	Play(S, Clip, 1.f, true);
}

void ACrowd::StartRide(FSurfer& S, const FVector2f& Direction, float Seconds)
{
	if (!IsFoe(S) || S.Info->bBoss || InAir(S) || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held || Now < S.PushRest) return;
	S.PushRest = Now + Round->Rule("PushRestSeconds");
	S.Vel = FVector(Direction.X, Direction.Y, 0);
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Direction.Y, Direction.X));
	SetMood(S, ESurferMood::Ride);
	S.RideSide = Seconds;
	Play(S, ESurferClip::Ride, 1.f, true);
}

// ---------------------------------------------------------------- gathering around something

void ACrowd::Fool(FSurfer& S, float Seconds, float Rest) { S.FooledRest = Now + FMath::Max(Seconds, 0.f) + (Rest < 0.f ? Round->Rule("DecoyRestSeconds") : Rest); }

double& ACrowd::RestOf(FSurfer& S, FName Kind) const
{
	if (Kind == "Fooled") return S.FooledRest;
	if (TPair<FName, double>* T = S.Tired.FindByPredicate([Kind](const TPair<FName, double>& X) { return X.Key == Kind; })) return T->Value;
	return S.Tired.Add_GetRef({ Kind, 0.0 }).Value;
}

int32 ACrowd::Attract(FAttraction A)
{
	A.Id = NextAttraction++;
	A.Began = A.Next = Now;
	if (A.Where) A.At = A.Where();
	Attractions.Add(MoveTemp(A));
	return Attractions.Last().Id;
}

TArray<FSurfer*> ACrowd::Fans(int32 Id)
{
	TArray<FSurfer*> Out;
	if (Id) for (FSurfer& S : Surfers) if (!S.bDead && S.Lure == Id && S.bLureThere) Out.Add(&S);
	return Out;
}

void ACrowd::StopAttracting(int32 Id)
{
	const int32 I = Attractions.IndexOfByPredicate([Id](const FAttraction& A) { return A.Id == Id; });
	if (I == INDEX_NONE) return;
	const FAttraction A = MoveTemp(Attractions[I]);
	Attractions.RemoveAt(I);
	if (A.Ends) A.Ends(Fans(Id));
	// Their rest starts now. Whoever is flying or lying down notices as soon as they are up again.
	for (FSurfer& S : Surfers)
	{
		if (S.bDead || S.Lure != Id) continue;
		RestOf(S, A.Kind) = Now + A.Rest;
		if (S.Mood == ESurferMood::Gather) Unlure(S);
	}
}

void ACrowd::Unlure(FSurfer& S)
{
	S.Lure = 0; S.bLureThere = false;
	WalkOn(S, 90.f);
}

bool ACrowd::DirectWalk(const FVector2f& From, const FVector2f& To) const
{
	if (!Grid.IsLoaded()) return true;
	const float Dist = FVector2f::Distance(From, To);
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Dist / 250.f), 1, 16);
	for (int32 StepIdx = 1; StepIdx < Steps; ++StepIdx)
		if (!Grid.CanWalk(FMath::Lerp(From, To, float(StepIdx) / Steps))) return false;
	return true;
}

bool ACrowd::Lure(FSurfer& S, int32 Id, float Stay)
{
	FAttraction* A = Attraction(Id);
	if (!A || !IsFoe(S) || S.Info->bBoss || S.Lure || S.Mood == ESurferMood::Cheer || (S.Info->bHuntsCar && !A->bHunters)) return false;
	if (A->bGroundOnly && InAir(S)) return false;
	if (A->bNoChains && (S.Info->Name == "ChainSurfer" || Newer.InRing(S))) return false;
	if (A->bDirectWay && !DirectWalk(S.Flat(), FVector2f(A->At.X, A->At.Y))) return false;
	double& Rest = RestOf(S, A->Kind);
	if (Now < Rest || S.Mood == ESurferMood::Held) return false;
	S.Lure = Id; S.bLureThere = false; S.Tower = INDEX_NONE;
	if (A->Kind == "Fooled") S.AngryUntil = 0;
	S.LureStay = Stay < 0.f ? A->Stay : Stay;
	S.LureUntil = Now + A->Walk;
	Rest = S.LureUntil + A->Rest;
	if (A->Tower != INDEX_NONE) { S.HeldBy = A->Tower; S.HeldUntil = Now + 3.0; }
	++A->Coming;
	if (A->Falls) { const TFunction<void(FSurfer&)> Tell = A->Falls; Tell(S); }
	return true;
}

void ACrowd::Allure()
{
	if (Attractions.IsEmpty()) return;
	AllureOverScratch.Reset();
	for (FAttraction& A : Attractions) { A.Coming = A.There = 0; if (A.Where) A.At = A.Where(); if (A.Seconds > 0.f && Now > A.Began + A.Seconds) AllureOverScratch.Add(A.Id); }
	for (const int32 Id : AllureOverScratch) StopAttracting(Id);
	for (const FSurfer& S : Surfers) if (S.Lure && !S.bDead) if (FAttraction* A = Attraction(S.Lure)) ++(S.bLureThere ? A->There : A->Coming);
	for (int32 i = 0; i < Attractions.Num(); ++i)
	{
		FAttraction& A = Attractions[i];
		if (!A.bPulls || Now < A.Next || A.Coming + A.There >= A.Holds) continue;
		A.Next = Now + 0.2;
		const int32 Id = A.Id, Free = A.Holds - A.Coming - A.There;
		const FName MyKind = A.Kind;
		const FVector2f MyAt(A.At.X, A.At.Y);
		Gather(MyAt, A.Reach * 100.f, AllureNearbyScratch);
		int32 Sent = 0;
		for (FSurfer* S : AllureNearbyScratch)
		{
			if (Sent >= Free) break;
			// When both Big Phony and a bag (or two Big Phonies) are in reach, a surfer takes the nearer one.
			if (MyKind == "Fooled")
			{
				const float MyD2 = FVector2f::DistSquared(S->Flat(), MyAt);
				bool bCloser = false;
				for (const FAttraction& Other : Attractions)
				{
					if (Other.Id == Id || !Other.bPulls || Other.Kind != MyKind || Other.Coming + Other.There >= Other.Holds) continue;
					if ((S->Info->bHuntsCar && !Other.bHunters) || (Other.bGroundOnly && InAir(*S))) continue;
					const float Od2 = FVector2f::DistSquared(S->Flat(), FVector2f(Other.At.X, Other.At.Y));
					if (Od2 < MyD2 && Od2 <= FMath::Square(Other.Reach * 100.f) && (!Other.bDirectWay || DirectWalk(S->Flat(), FVector2f(Other.At.X, Other.At.Y)))) { bCloser = true; break; }
				}
				if (bCloser) continue;
			}
			if (Lure(*S, Id)) ++Sent;
		}
	}
}

void ACrowd::Celebrate()
{
	Fresh.Celebrate();
	for (FSurfer& S : Surfers)
	{
		if (S.bDead) continue;
		// Whatever move a boss was in is over. Otherwise it stays as it is for as long as he cheers, and the shark rider's fin swims on beside him.
		if (S.Info->bBoss && S.Kind && S.Boss.Act != EBossAct::None) EndAct(S);
		S.bUnder = false;
		if (S.Mood != ESurferMood::Fly) S.Vel = FVector::ZeroVector;
		SetMood(S, ESurferMood::Cheer);
	}
}

// ---------------------------------------------------------------- drawing

float ACrowd::FaceOf(const FSurfer& S) const
{
	if (!bFaces || S.Kind != 0) return 0.f;
	if (FaceAll > 0) return float(FaceAll - 1);
	if (Now < S.FrozenUntil || InIcePop(S)) return 1.f;
	switch (S.Clip)
	{
	case ESurferClip::Ride: case ESurferClip::Spun: case ESurferClip::Bubble: case ESurferClip::Dropped: case ESurferClip::Blasted: case ESurferClip::HotFeet:
	case ESurferClip::Dragged: case ESurferClip::Swatted: case ESurferClip::Stuffed: case ESurferClip::WipeoutA: case ESurferClip::WipeoutB: case ESurferClip::WipeoutC: return 2.f;
	case ESurferClip::Dazed: case ESurferClip::Hit: case ESurferClip::Slide: case ESurferClip::GetUp: case ESurferClip::Loud: return 3.f;
	default: return 0.f;
	}
}

float ACrowd::Icy(const FSurfer& S) const { return Stiff(S) ? FrozenLook : Now < S.FrozenUntil || S.IsSlowed(Now) ? ColdLook : 0.f; }

void ACrowd::EnsureStandInPools()
{
	if (FSpeedLab::bStandInCrowdBlobs && !StandInBlobs.Mesh)
	{
		if (UStaticMesh* BlobMesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Props/Burp_Shadow.Burp_Shadow")).TryLoad()))
		{
			UInstancedStaticMeshComponent* C = FInstancePool::Make(this, BlobMesh, 4, false, false, 64);
			C->SetEvaluateWorldPositionOffset(false); // its paint bends with the weapons' bones, and frame 0 there folds the disc up to nothing
			C->bReceivesDecals = false;
			Meshes.Add(C);
			StandInBlobs.Mesh = C;
			if (bPoolsBound) StandInBlobs.BindActiveList(&ActivePools);
		}
	}
	if (FSpeedLab::bStandInCrowdCards && !StandInCards.Mesh)
	{
		if (UStaticMesh* CardMesh = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Plane.Plane")).TryLoad()))
		{
			UMaterialInterface* DropMat = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Drop.M_Drop")).TryLoad());
			UInstancedStaticMeshComponent* C = FInstancePool::Make(this, CardMesh, 3, false, false, 64, DropMat);
			C->bReceivesDecals = false;
			Meshes.Add(C);
			StandInCards.Mesh = C;
			if (bPoolsBound) StandInCards.BindActiveList(&ActivePools);
		}
	}
}

void ACrowd::RestWipeout(const FSurfer& S, FTransform& BodyPose, FTransform& Was) const
{
	if (!S.Kind || S.Clip < ESurferClip::WipeoutA || S.Clip > ESurferClip::WipeoutC || !Round->Arms()) return;
	if (!S.Info->bBoss && !Special.HasJob(S.Id)) return;
	// Both halves of the Twins share a shirt. A separate ground normal per twin tears it in two.
	// Their common pivot is half a shirt away from the leading twin, so its floor can be higher or lower.
	const FVector Pivot = Special.SeenAt(S);
	const bool bPair = S.Info->Name == "Twins";
	if ((!bPair && S.Vel.Z != 0.) || FMath::Abs(BodyPose.GetLocation().Z - S.Pos.Z) > 1.) return;
	const FVector Before = BodyPose.GetLocation();
	if (!Round->Arms()->RestOnSlope(BodyPose, Pivot, bPair ? 50.f * S.Size : 5.f)) return;
	Was.AddToTranslation(BodyPose.GetLocation() - Before);
	Was.SetRotation(BodyPose.GetRotation());
}

void ACrowd::Draw(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ACrowd_Draw);
	if (FSpeedLab::bNoSurferDraw) return;
	if (FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (!bArtReady) EnsureArtReady();
	const double Began = FPlatformTime::Seconds();
	ON_SCOPE_EXIT { DrawMs += (FPlatformTime::Seconds() - Began) * 1000.0; };
	if (FCrowdFast::bEnabled)
	{
		FCrowdFast::DrawCrowd(*this, Dt, DrawScratch);
		return;
	}
	const FViewCull& CamCull = FViewCull::Current(GetWorld());
	FVector Eye = FVector::ZeroVector;
	FVector EyeFwd = FVector::ForwardVector;
	bool bHaveCam = false;
	if (FViewCull::bCutSafe && CamCull.bHasCamera)
	{
		Eye = CamCull.Eye;
		EyeFwd = CamCull.Forward;
		bHaveCam = true;
	}
	else if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0))
	{
		Eye = Cam->GetCameraLocation();
		EyeFwd = Cam->GetCameraRotation().Vector();
		bHaveCam = true;
	}
	const bool bDoCrowdCull = FViewCull::bCrowdCull && CamCull.bValid;
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip();
	const bool bPhoneOcc = bHaveCam && FPhoneUnseen::HeightOcclude() && CamCull.bValid && !CamCull.bCameraCut;
	if (bPhoneOcc) FHeightOccluder::BeginCrowdFrame(GetWorld(), *this, Eye, EyeFwd, CamCull.bCameraCut);
	const bool bStill = GetWorld()->IsPaused() || FSpeedLab::bNoSurferAnim;
	const bool bPhoneRate = bHaveCam && FPhoneUnseen::DistantRate() && CamCull.bValid && !CamCull.bCameraCut && !bStill && !FSpeedLab::bNoSurferAnim;
	const uint32 PoseWorldHash = FPhonePoseCache::HashWorld(GetWorld());
	const uint64 PoseFrameNow = FPhonePace::IsPacing() ? FPhonePace::FullFrameCount() : GFrameCounter;
	const double PoseTanV = CamCull.TanV;
	const bool bHasMapTrickSerial = FMapTrick::Get() != nullptr;
	int32 RateReusedCount = 0;
	const float NearScale = FMath::Max(FSpeedSwitches::CrowdNear, 0.1f);
	const auto Frame = [](const FClip& C, float Time)
	{
		const float Last = FMath::Max(C.Count - 1.f, 0.f);
		const float T = Time * C.Fps;
		return C.Start + (C.bLoop ? FMath::Fmod(T, FMath::Max(Last, 1.f)) : FMath::Min(T, Last));
	};
	if (Kinds.IsEmpty() || Kinds[0].Looks.IsEmpty()) return;
	const bool bPhoneInst = FPhoneCpu::Instances();
	const bool bHoldFar = bPhoneInst && !CamCull.bCameraCut && !bStill && !bHasMapTrickSerial && !FSpeedLab::bStandInCrowdCards;
	BeginCrowdDrawPools(bHoldFar);
	const bool bNoBoss = FSpeedLab::bNoBosses;
	const bool bNoGear = FSpeedLab::bNoCrowdGear;
	const bool bBlobShadows = FSpeedLab::bStandInCrowdBlobs && StandInBlobs.Mesh != nullptr;
	const bool bFarCards = FSpeedLab::bStandInCrowdCards && StandInCards.Mesh != nullptr;
	static const FQuat Art(FRotator(0, -90, 0)); // the model faces +Y once it is in Unreal
	FrozenLook = FClearFight::Frozen(); ColdLook = FClearFight::Chilled();
	const FSeeCar::FView CarView = FSeeCar::Look(GetWorld());
	int32 InTheWay = 0;
	for (FSurfer& S : Surfers)
	{
		if (Now < S.FlatUntil || (S.bUnder && S.Boss.Act == EBossAct::Under) || (bNoBoss && S.Info->bBoss))
		{
			const bool bFarHeld = bHoldFar && !S.Info->bBoss && ((GFrameCounter + uint64((S.Kind % 250) + 1)) % 3 != 0);
			if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
			continue;
		}
		if (!bStill)
		{
			S.ClipTime += Dt * (Stiff(S) && !InIcePop(S) ? 0.f : S.ClipRate);
		}
		const bool bHasSpecialJob = Special.HasJobs() && Special.HasJob(S.Id);
		const bool bFarHeld = bHoldFar && !S.Info->bBoss && ((GFrameCounter + uint64((S.Kind % 250) + 1)) % 3 != 0);
		const bool bCanHold = bFarHeld && !bHasSpecialJob && !bHasMapTrickSerial && !bFarCards
			&& !InIcePop(S) && !S.Wears && !(S.Kit & 2) && Now >= S.ShrunkUntil && S.Clip != ESurferClip::Stuffed;
		if (bCanHold && S.DrawLod >= 2)
		{
			if (!S.bDead) ++FSpeedLab::CurSurfersSeen;
			if (bBlobShadows && S.HeldBlobAlpha > 0.f && S.DrawLod >= USoftSpots::CrowdFrom)
			{
				const FKind& HeldK = Kinds[S.Kind];
				const float BlobScale = HeldK.Wide * S.Size * 0.36f;
				const FTransform BlobTf(FQuat::Identity, FVector(S.HeldBlobPos.X, S.HeldBlobPos.Y, S.HeldBlobPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
				StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, S.HeldBlobAlpha, 0.f });
			}
			continue;
		}
		FKind& K = Kinds[S.Kind];
		const FClip& C = K.Clips[(int32)S.Clip];
		FVector At = S.Pos;
		if (!S.Info->bBoss) At.Z = FMath::Max(At.Z, ADamFinale::FloodZ); // on their boards while the lake is back
		if (!S.Info->bBoss) At.Z = FMath::Max(At.Z, (double)(S.Info->bHuntsCar ? AMovingWater::GooseZ : AMovingWater::SwimZ)); // geese swim on top
		At.Z += FCrowdHop::Lift(S, Now) + FMapTrick::LiftFor(S, Now); // on the moon, and when the bass drops
		if (bDoCrowdCull && !S.Info->bBoss)
		{
			const FVector SurferSeenPos = S.Kind ? Special.SeenAt(S) : At;
			const FVector VisCenter(SurferSeenPos.X, SurferSeenPos.Y, FMath::Max(SurferSeenPos.Z, At.Z) + 90.f * S.Size);
			const float SurferCullRad = FMath::Max(180.f, K.Wide * 150.f) * S.Size;
			const FInstancePool* SurferPools = K.Looks[FMath::Min(S.Model, K.Looks.Num() - 1)].Pools;
			const double ShadowLim = 6000.0 * double(FMath::Clamp(K.Wide, 0.7f, 1.8f)) * double(NearScale);
			const bool bSurferShadow = !SurferPools[3].Mesh || FVector::DistSquared(Eye, VisCenter) < ShadowLim * ShadowLim;
			const float SurferCullH = bSurferShadow ? FMath::Max(240.f, K.Wide * 190.f) * S.Size : 0.f;
			if (!CamCull.InViewOrShadow(VisCenter, SurferCullRad, SurferCullH))
			{
				if (bPhoneOff)
				{
					S.ClipBlend = 1.f;
					S.WasFrame = -1.f;
				}
				else
				{
					if (!bStill)
					{
						S.LastClipTime += Dt;
						S.ClipBlend = FMath::Min(S.ClipBlend + Dt * 7.f, 1.f);
					}
					if (!bPhoneInst) S.WasFrame = Frame(C, S.ClipTime);
				}
				if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
				continue;
			}
		}
		if (bPhoneOcc && !S.bDead && !S.Info->bBoss && !S.Info->bFlies && !bHasSpecialJob && !bHasMapTrickSerial
			&& FHeightOccluder::IsSurferHidden(GetWorld(), S.Id, Now))
		{
			S.ClipBlend = 1.f;
			S.WasFrame = -1.f;
			if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; }
			continue;
		}
		if (!bStill)
		{
			S.LastClipTime += Dt;
			S.ClipBlend = FMath::Min(S.ClipBlend + Dt * 7.f, 1.f);
		}
		const double RawDistSq = FVector::DistSquared(Eye, S.Pos);
		const int32 RateStride = (bPhoneRate && !S.bDead && !S.Info->bBoss && !bHasSpecialJob && !bHasMapTrickSerial)
			? FPhonePoseCache::SurferStride(RawDistSq, S.Size, PoseTanV) : 1;
		const FPhonePoseCache::FEntry* CachedPose = FPhonePoseCache::TryReuse(S.Id, PoseWorldHash, PoseFrameNow, RateStride);
		FTransform Tf, Was;
		int32 L = 0;
		float A = 0.f, B = 0.f, Blend = 1.f, FaceVal = 0.f, Keep = 1.f;
		float RawDist = 0.f;
		FInstancePool* Pools = K.Looks[FMath::Min(S.Model, K.Looks.Num() - 1)].Pools;
		if (CachedPose)
		{
			++RateReusedCount;
			const FVector Drawn(S.Size * FPhoneLook::Surfers);
			Tf = FTransform(CachedPose->FinalRot, At, Drawn);
			Was = FTransform(CachedPose->FinalRot, bStill ? At : At - (S.Pos - S.Was), Drawn);
			const bool bFront = !bHaveCam || FSpeedLab::IsInFrontOfCamera(Eye, EyeFwd, S.Pos, 350.f, 0.22f);
			if (!S.bDead && bFront) ++FSpeedLab::CurSurfersSeen;
			if (FSpeedLab::bCullBehindCam && !bFront) { if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; } continue; }
			RawDist = float(FMath::Sqrt(RawDistSq));
			if (FSpeedLab::bCullFarAway && RawDist > FSpeedLab::FarCutoffCm) { if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; } continue; }
			L = CachedPose->Lod;
			while (L > 0 && !Pools[L].Mesh) --L;
			if (bFarHeld && L >= 2)
			{
				// Never promote unseen or already-held far surfers to shadow-casting LOD 1; wait 1-2 frames for the refresh.
				if (S.DrawLod < 0 || S.DrawLod >= 2)
				{
					if (bBlobShadows && S.DrawLod >= 2 && S.DrawLod >= USoftSpots::CrowdFrom && S.HeldBlobAlpha > 0.f)
					{
						const float BlobScale = K.Wide * S.Size * 0.36f;
						const FTransform BlobTf(FQuat::Identity, FVector(S.HeldBlobPos.X, S.HeldBlobPos.Y, S.HeldBlobPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
						StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, S.HeldBlobAlpha, 0.f });
					}
					continue;
				}
				L = Pools[1].Mesh ? 1 : 0;
			}
			A = CachedPose->FrameA;
			B = CachedPose->FrameB;
			Blend = CachedPose->BlendVal;
			FaceVal = L < (bPhoneInst ? 1 : 2) ? CachedPose->Face : 0.f;
			Keep = CachedPose->Keep;
		}
		else
		{
			FQuat Turn(FRotator(0, S.Yaw, 0));
			if (S.Tilt != 0.f) Turn = Turn * FQuat(S.Clip == ESurferClip::Baled ? FVector::ForwardVector : FVector::RightVector, FMath::DegreesToRadians(S.Tilt));
			// These clips turn around the middle of the body, the others stand on the ground.
			if (((S.Clip >= ESurferClip::Spun && S.Clip <= ESurferClip::Blasted) || S.Clip == ESurferClip::Shaken || S.Clip == ESurferClip::Flying) && C.bReal) At.Z += 85.f * S.Size;
			// Until a real clip exists for falling, tumble and lie down with the whole body.
			if (!C.bReal && S.Clip != ESurferClip::Run && S.Clip != ESurferClip::Idle && S.Clip != ESurferClip::Attack && S.Clip != ESurferClip::Cheer)
			{
				if (S.Mood == ESurferMood::Fly) { Turn = Turn * FQuat(FVector::RightVector, FMath::DegreesToRadians(S.Spin)); At.Z += 40.f; }
				else if (S.Mood == ESurferMood::Slide) { Turn = Turn * FQuat(FVector::RightVector, -1.35f); At.Z += 25.f; }
				else if (S.Mood == ESurferMood::GetUp && !K.Clips[(int32)ESurferClip::Slide].bReal) Turn = Turn * FQuat(FVector::RightVector, -1.35f * FMath::Clamp(1.f - S.MoodTime / 0.4f, 0.f, 1.f));
			}
			else if (S.Mood == ESurferMood::Fly) Turn = Turn * FQuat(FVector::UpVector, FMath::DegreesToRadians(S.Spin * 0.35f));
			Special.Stand(S, Turn, At);
			const FVector Drawn(S.Size * (S.Info->bBoss ? FPhoneLook::Bosses : FPhoneLook::Surfers));
			Tf = FTransform(Turn * Art, At, Drawn);
			Was = FTransform(Turn * Art, bStill ? At : At - (S.Pos - S.Was), Drawn);

			const FVector SeenPos = Special.SeenAt(S);
			const bool bFront = !bHaveCam || FSpeedLab::IsInFrontOfCamera(Eye, EyeFwd, SeenPos, 350.f, 0.22f);
			if (!S.bDead && bFront) ++FSpeedLab::CurSurfersSeen;
			if (FSpeedLab::bCullBehindCam && !bFront) { if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; } continue; }
			RawDist = FVector::Dist(Eye, SeenPos);
			if (FSpeedLab::bCullFarAway && RawDist > FSpeedLab::FarCutoffCm) { if (!bFarHeld || S.DrawLod < 2) { S.DrawLod = -1; S.HeldBlobAlpha = 0.f; } continue; }
			const float Far = RawDist / (FMath::Clamp(K.Wide, 0.7f, 1.8f) * NearScale);
			L = Far < 1200.f ? 0 : Far < 3000.f ? 1 : Far < 6000.f ? 2 : 3;
			while (L > 0 && !Pools[L].Mesh) --L;
			if (bFarHeld && L >= 2)
			{
				// Never promote unseen or already-held far surfers to shadow-casting LOD 1; wait 1-2 frames for the refresh.
				if (S.DrawLod < 0 || S.DrawLod >= 2)
				{
					if (bBlobShadows && S.DrawLod >= 2 && S.DrawLod >= USoftSpots::CrowdFrom && S.HeldBlobAlpha > 0.f)
					{
						const float BlobScale = K.Wide * S.Size * 0.36f;
						const FTransform BlobTf(FQuat::Identity, FVector(S.HeldBlobPos.X, S.HeldBlobPos.Y, S.HeldBlobPos.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
						StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, S.HeldBlobAlpha, 0.f });
					}
					continue;
				}
				L = Pools[1].Mesh ? 1 : 0;
			}
			if (!FSpeedLab::bNoSurferAnim)
			{
				A = Frame(K.Clips[(int32)S.LastClip], S.LastClipTime);
				B = Frame(C, S.ClipTime);
				Blend = S.ClipBlend;
				Newer.Dress.Jiggle(S, Now, B);
				Newer.Chains.Pose(S, A, B, Blend);
				Special.Pose(S, A, B, Blend);
				Fresh.Pose(S, A, B, Blend);
			}
			FaceVal = L < (bPhoneInst ? 1 : 2) ? FaceOf(S) : 0.f;
			Keep = FSeeCar::Keep(CarView, S, At, K.Wide, bStill ? 0.f : Dt);
			if (RateStride > 1)
			{
				FPhonePoseCache::Store(S.Id, PoseWorldHash, PoseFrameNow, Tf.GetRotation(), A, B, Blend, FaceVal, Keep, L);
			}
		}
		if (S.bDead) RestWipeout(S, Tf, Was);
		const float Left = S.bDead ? FMath::Clamp((float)(S.GoneAt - Now) * 5.f, 0.f, 1.f) : 1.f;
		float Fade = Left;
		if (Fade < 1.f && FClearFight::Shrinks()) FClearFight::Shrink(Fade, Tf, &Was);
		if (const float Fits = FSeeCar::Fit(CarView, S, Tf.GetLocation()); Fits < 1.f) { Tf.SetScale3D(Tf.GetScale3D() * Fits); Was.SetScale3D(Was.GetScale3D() * Fits); }
		if (Keep < 1.f || S.ViewHold > 0.f) { FSeeCar::Apply(S, Keep, Tf, Was, Fade); InTheWay += S.ViewHold > 0.f && !S.bDead && !S.Info->bBoss; }
		const float Ice = Icy(S);
		if (bBlobShadows && L >= USoftSpots::CrowdFrom && S.Mood != ESurferMood::Fly && !S.Info->bBoss && RawDist < 9000.f)
		{
			const float BlobScale = K.Wide * S.Size * 0.36f;
			const float BlobAlpha = Left * USoftSpots::CrowdDark;
			const FTransform BlobTf(FQuat::Identity, FVector(At.X, At.Y, At.Z + 12.f), FVector(BlobScale, BlobScale, 1.f));
			StandInBlobs.Add(BlobTf, BlobTf, { 0.f, 0.f, BlobAlpha, 0.f });
			S.HeldBlobPos = FVector3f(At);
			S.HeldBlobAlpha = BlobAlpha;
		}
		else
		{
			S.HeldBlobAlpha = 0.f;
		}
		if (bFarCards && !S.Info->bBoss && RawDist > 2800.f)
		{
			const FVector ToEye = (Eye - At).GetSafeNormal2D();
			const float YawToEye = FMath::RadiansToDegrees(FMath::Atan2(ToEye.Y, ToEye.X));
			const FQuat CardRot = FQuat(FRotator(0.f, YawToEye, 0.f)) * FQuat(FRotator(90.f, 0.f, 0.f));
			const float W = K.Wide * S.Size * 1.05f, H = S.Size * 1.75f;
			const FTransform CardTf(CardRot, FVector(At.X, At.Y, At.Z + 90.f * S.Size), FVector(H, W, 1.f));
			const float Cr = 0.25f + 0.65f * FMath::Frac(S.Look * 3.17f);
			const float Cg = 0.30f + 0.55f * FMath::Frac(S.Look * 7.31f);
			const float Cb = 0.35f + 0.55f * FMath::Frac(S.Look * 11.73f);
			StandInCards.Add(CardTf, CardTf, { Cr, Cg, Cb });
			S.WasFrame = B;
			continue;
		}
		const float HitFlash = FGameSettings::Live.bCalm ? 0.f : S.Flash;
		const float PrevFrame = CachedPose ? B : ((bPhoneOff && S.WasFrame < 0.f) ? B : S.WasFrame);
		if (!bNoGear)
		{
			Newer.Dress.Add(S, L, Tf, Was, { A, B, Blend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, 0.f, Fade });
			Special.Carry(S, L, Tf, Was, { A, B, Blend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, 0.f, Fade });
		}
		// Only the nearby body gets a face in number 8. A team shirt borrows the skin material but uses different UVs.
		Pools[L].Add(Tf, Was, { A, B, Blend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, FaceVal, Fade });
		S.DrawLod = int8(L);
		if (bShadowStandIns && L < 3) K.Shade.Add(Tf, { A, B, Blend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, 0.f, Fade });
		if (!bNoGear && S.Clip == ESurferClip::Stuffed && S.Kind == 0) Suit.Add(Tf, Was, { A, B, S.ClipBlend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, 0.f, Fade });
		if (!bNoGear && InIcePop(S)) { FInstancePool& Pop = PopSuits[FlavorOf(S.Pop)][L > 0 && PopSuits[FlavorOf(S.Pop)][1].Mesh ? 1 : 0]; if (Pop.Mesh) Pop.Add(Tf, Was, { A, B, S.ClipBlend, PrevFrame, HitFlash, 0.f, 0.f, 0.f, Fade }); }
		if (!bNoGear && S.Wears && S.Kind == 0) for (int32 i = 0; i < UE_ARRAY_COUNT(WornBits); ++i) if (S.Wears & 1 << i) WornBits[i].Add(Tf, Was, { A, B, S.ClipBlend, PrevFrame, 0.f, 0.f, 0.f, 0.f, Fade });
		if (!bNoGear && S.Props && S.Kind == 0) for (int32 i = 0; i < 3; ++i) if (S.Props & SmallCrowd::Sandwich << i)
		{
			int32 V = FMath::Min(L, 2);
			while (V > 0 && !PropBits[i][V].Mesh) --V;
			PropBits[i][V].Add(Tf, Was, { A, B, Blend, PrevFrame, HitFlash, Ice, 0.f, 0.f, Fade });
		}
		if (!bNoGear && (S.Kit || Now < S.ShrunkUntil))
		{
			const float Same[] = { A, B, Blend, PrevFrame, HitFlash, Ice, Now < S.WetUntil ? 1.f : 0.f, 0.f, Fade };
			int32 V = FMath::Min(L, 2);
			while (V > 0 && !K.Kit[V].Mesh) --V;
			if (S.Kit & 1) K.Kit[V].Add(Tf, Was, Same);
			if (S.Kit & 2) K.Kit[3].Add(Tf, Was, Same);
			if (Now < S.ShrunkUntil) K.Kit[4].Add(Tf, Was, Same);
		}
		S.WasFrame = B;
	}
	if (bPhoneRate) FPhoneUnseen::StatRateReused = RateReusedCount;
	FSeeCar::Now = InTheWay;
	if (!bNoBoss) Fresh.Draw();
	EndCrowdDrawPools(bHoldFar);
}
