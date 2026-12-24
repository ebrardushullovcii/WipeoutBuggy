#include "SpeedCount.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "Crowd.h"
#include "Engine/SkinnedAsset.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Loadout.h"
#include "Materials/MaterialInterface.h"
#include "MergedTowers.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "SpeedLate.h"
#include "SpeedSwitches.h"
#include "StaticMeshResources.h"
#include "TowerActor.h"
#include "UObject/UObjectIterator.h"
#include "ViewCull.h"

namespace SpeedCountLocal
{
	/** The scene that is being counted. */
	static FName Counting;
	static int32 Frames = 0;
	static TArray<FSpeedCount::FRow> Rows;
	static TMap<FName, FSpeedCount::FRow> Owners;
	static double Sent = 0.0, Rebuilt = 0.0;
	/** What the game stopped and waited for while the scene was counted, each name once. */
	static TArray<FString> Waits;
	static int32 WaitCount = 0;
	/** Unreal says so for every file that is loaded while the game waits. Background loads never come here. */
	static void OnWait(const FString& File)
	{
		++FSpeedCount::BlockingLoads;
		if (FSpeedCount::BlockingLoadNames.Num() < 512) FSpeedCount::BlockingLoadNames.Add(File);
		if (Counting.IsNone()) return;
		++WaitCount;
		if (Waits.Num() < 40) Waits.AddUnique(File);
		UE_LOG(LogTemp, Display, TEXT("SpeedCount: the game waited for %s in %s"), *File, *Counting.ToString());
	}
	static FDelayedAutoRegisterHelper WatchLoads(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::OnSyncLoadPackage.AddStatic(&OnWait); });
	/** The file so far, one finished scene per line, so a run that breaks off keeps what it has. */
	static FString FileTag;
	static TArray<FString> Lines;

	/** Under the map, where the pools park what nobody should see. */
	constexpr double Parked = -50000.0;

	/** The same rule as Unreal's: a model's size is its share of half the picture's height. Says which of its lighter versions is drawn. */
	static int32 Level(const UStaticMesh& Mesh, double Radius, double Far, const FViewCull& View)
	{
		const FStaticMeshRenderData* Data = Mesh.GetRenderData();
		const int32 Levels = FMath::Max(Mesh.GetNumLODs(), 1);
		const double Size = Radius * 2.0 / (Far * FMath::Max(View.TanH, 0.01));
		int32 Lod = 0;
		if (Data) while (Lod + 1 < Levels && Size < Data->ScreenSize[Lod + 1].GetValue()) ++Lod;
		return Lod;
	}

	static int32 Sections(const UStaticMesh& Mesh, uint32 Lods)
	{
		int32 Sum = 0;
		for (int32 Lod = 0; Lods; ++Lod, Lods >>= 1) if (Lods & 1) Sum += FMath::Max(Mesh.GetNumSections(Lod), 1);
		return Sum;
	}

	/** One byte per dot and a third more for the smaller copies. Pictures of light take eight bytes and have no copies, signs take four. */
	static double Megabytes(const UTexture2D& Picture)
	{
		const FIntPoint Size = Picture.GetImportedSize();
		const TextureCompressionSettings Kind = Picture.CompressionSettings;
		const bool bLight = Kind == TC_HDR || Kind == TC_HDR_F32 || Kind == TC_HDR_Compressed || Kind == TC_HalfFloat || Kind == TC_SingleFloat;
		const bool bSign = Kind == TC_EditorIcon || Picture.LODGroup == TEXTUREGROUP_UI;
		return double(Size.X) * Size.Y * (bLight ? 8.0 : bSign ? 4.0 : 4.0 / 3.0) / (1024.0 * 1024.0);
	}

	static bool Ours(const UObject& Thing) { return Thing.GetPathName().StartsWith(TEXT("/Game/")); }

	static double Megabytes(const TSet<const UTexture*>& Pictures)
	{
		double Sum = 0.0;
		for (const UTexture* Each : Pictures)
			if (const UTexture2D* Flat = Cast<UTexture2D>(Each)) if (Ours(*Flat)) Sum += Megabytes(*Flat);
		return Sum;
	}

	/** True if the part is in use. bInView says whether any of it is in the picture. */
	static bool CountMesh(const UStaticMeshComponent& Part, const FViewCull& View, FSpeedCount::FRow& Row, bool& bInView)
	{
		const UStaticMesh* M = Part.GetStaticMesh();
		if (!M) return false;
		const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(&Part);
		const bool bNanite = M->HasValidNaniteData(); // Unreal picks those triangles itself, and draws them without an order per part
		const FBoxSphereBounds Box = M->GetBounds();
		const bool bShadow = Part.CastShadow != 0;
		// A part can say which lighter version is drawn, or the first one that may be. Unreal obeys that before it looks at the distance.
		const int32 Levels = FMath::Max(M->GetNumLODs(), 1), Forced = FMath::Min(Part.ForcedLodModel, Levels);
		const int32 Least = FMath::Clamp(Part.bOverrideMinLOD ? Part.MinLOD : M->GetMinLODIdx(), 0, Levels - 1);
		const double EndCull = Many && Many->InstanceEndCullDistance > 0 ? double(Many->InstanceEndCullDistance) : Part.CachedMaxDrawDistance > 0.f ? double(Part.CachedMaxDrawDistance) : 0.0;
		uint32 Seen = 0, Shadows = 0;
		int32 Live = 0;
		double Triangles = 0.0;
		const auto One = [&](const FTransform& At)
		{
			const double Scale = At.GetScale3D().GetAbsMax();
			if (Scale < 0.001 || At.GetLocation().Z < Parked) return;
			++Live;
			const FVector Middle = At.TransformPosition(Box.Origin);
			const double Radius = Box.SphereRadius * Scale, Far = FMath::Max(FVector::Dist(Middle, View.Eye), 1.0);
			if (EndCull > 0.0 && Far > EndCull + Radius) return;
			const bool bSeen = View.InFrustum(Middle, float(Radius));
			bInView |= bSeen;
			if (bNanite) return;
			const int32 Lod = Forced > 0 ? Forced - 1 : FMath::Max(Level(*M, Radius, Far, View), Least);
			if (bSeen) { Seen |= 1u << Lod; Triangles += M->GetNumTriangles(Lod); }
			if (bShadow && View.InViewOrShadow(Middle, float(Radius), float(Radius * 2.0))) Shadows |= 1u << Lod;
		};
		if (Many)
		{
			FTransform At;
			for (int32 i = 0, End = Many->GetInstanceCount(); i < End; ++i) if (Many->GetInstanceTransform(i, At, true)) One(At);
			if (!Live) return false; // an empty group is hidden or costs next to nothing
			Row.N[FSpeedCount::Groups] += 1;
			Row.N[FSpeedCount::Instances] += Live;
		}
		else One(Part.GetComponentTransform());
		if (!Live) return false;
		Row.N[FSpeedCount::DrawnParts] += 1;
		// Every lighter version in use is a draw of its own, and so is every paint on it
		Row.N[FSpeedCount::DrawOrders] += Sections(*M, Seen);
		Row.N[FSpeedCount::ShadowOrders] += Sections(*M, Shadows);
		Row.N[FSpeedCount::Triangles] += Triangles;
		return true;
	}

	static void CountOther(const UPrimitiveComponent& Part, const FViewCull& View, FSpeedCount::FRow& Row, bool& bInView)
	{
		Row.N[FSpeedCount::DrawnParts] += 1;
		const FBoxSphereBounds& Box = Part.Bounds;
		const int32 Paints = FMath::Max(Part.GetNumMaterials(), 1);
		if (View.InFrustum(Box.Origin, float(Box.SphereRadius)))
		{
			bInView = true;
			Row.N[FSpeedCount::DrawOrders] += Paints;
			if (const USkinnedMeshComponent* Skin = Cast<USkinnedMeshComponent>(&Part))
				if (const USkinnedAsset* Asset = Skin->GetSkinnedAsset())
					if (const FSkeletalMeshRenderData* Data = Asset->GetResourceForRendering())
						if (Data->LODRenderData.Num()) Row.N[FSpeedCount::Triangles] += Data->LODRenderData[0].GetTotalFaces();
		}
		if (Part.CastShadow && View.InViewOrShadow(Box.Origin, float(Box.SphereRadius), float(Box.SphereRadius * 2.0))) Row.N[FSpeedCount::ShadowOrders] += Paints;
	}

	static double Median(TArray<double>& List)
	{
		if (List.IsEmpty()) return 0.0;
		List.Sort();
		return List[List.Num() / 2];
	}

	static FString Json(const FSpeedCount::FRow& Row)
	{
		FString Out;
		for (int32 i = 0; i < FSpeedCount::Num; ++i) Out += FString::Printf(TEXT("%s\"%s\":%.0f"), i ? TEXT(",") : TEXT(""), FSpeedCount::Name(i), Row.N[i]);
		return Out;
	}

	static void Write()
	{
		FString Out = FString::Printf(TEXT("{\n\"version\":1,\n\"platform\":\"%s\",\n\"pictures\":%s,\n\"fixed_step\":%s,\n\"scenes\":{\n"),
			ANSI_TO_TCHAR(FPlatformProperties::IniPlatformName()), FApp::CanEverRender() ? TEXT("true") : TEXT("false"), FApp::UseFixedTimeStep() ? TEXT("true") : TEXT("false"));
		Out += FString::Join(Lines, TEXT(",\n"));
		Out += TEXT("\n}\n}\n");
		FFileHelper::SaveStringToFile(Out, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / (FileTag + TEXT("-counts.json"))));
	}

	// ---- the scenes with one thing each

	/** The scenes that leave the thing out. */
	static const FName Nothing("Nothing");
	/** The scenes that aren't about one thing: the late rounds. Their numbers are the whole scene's. */
	static const FName Whole("Whole");
	/** Which tower or weapon a scene is about, by the scene's name. */
	static TMap<FName, FName> Things;

	/** Where they all play: beside the coast's first road, where the six merged weapons are tried too. */
	static FVector2f Spot(const ARoundGame& Round) { const FRoad& Road = Round.Map().Roads[0]; return Road.At(Road.Length() * 0.42f); }

	static void Finish(ATowerActor* T, int32 MainPath)
	{
		if (!T) return;
		const int32 OffPath = 1 - MainPath;
		while (T->Tier[OffPath] < 2 && T->CanUpgrade(OffPath)) T->Upgrade(OffPath);
		while (T->Tier[MainPath] < 6 && T->CanUpgrade(MainPath)) T->Upgrade(MainPath);
	}

	static ATowerActor* BuildNear(ARoundGame& Round, const FVector2f& Near, FName Type)
	{
		for (int32 Ring = 8; Ring <= 120; Ring += 3)
		{
			const int32 Steps = FMath::Max(Ring, 12);
			for (int32 i = 0; i < Steps; ++i)
			{
				const float Angle = 2.f * PI * i / Steps;
				const FBuildSpot Place = FBuildRules::Check(Round, Near + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Ring * 100.f, Type);
				if (!Place.bOk) continue;
				if (ATowerActor* T = Round.BuildAt(Place, Type)) return T;
			}
		}
		return nullptr;
	}

	/** Like the scene with all fourteen: two finished towers at the right distance, then the merge. */
	static ATowerActor* BuildMerged(ARoundGame& Round, const FVector2f& Near, FName Name)
	{
		const TOptional<FMergeInfo> Info = MergedTowers::Info(Name);
		if (!Info) return nullptr;
		const TGuardValue<bool> AnyRound(FMerged::bAnyRound, true);
		const double Least = FBuildRules::Between(Info->From[0], Info->From[1]) * 100.0 + 20.0;
		for (int32 Ring = 10; Ring <= 150; Ring += 5)
		{
			const int32 Steps = FMath::Max(Ring, 24);
			for (int32 i = 0; i < Steps; ++i)
			{
				const float Angle = 2.f * PI * i / Steps;
				const FBuildSpot A = FBuildRules::Check(Round, Near + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Ring * 100.f, Info->From[0]);
				if (!A.bOk) continue;
				FBuildSpot B;
				for (int32 Side = 0; Side < 8 && !B.bOk; ++Side)
				{
					const float Turn = Angle + HALF_PI + Side * (PI * 0.25f);
					const FBuildSpot Try = FBuildRules::Check(Round, FVector2f(A.Where.X, A.Where.Y) + FVector2f(FMath::Cos(Turn), FMath::Sin(Turn)) * 1800.f, Info->From[1]);
					const double Apart = FVector::Dist2D(A.Where, Try.Where);
					if (Try.bOk && Apart >= Least && Apart <= 2150.0) B = Try;
				}
				if (!B.bOk) continue;
				ATowerActor* One = Round.BuildAt(A, Info->From[0]);
				if (!One) continue;
				const FBuildSpot Again = FBuildRules::Check(Round, FVector2f(B.Where.X, B.Where.Y), Info->From[1]);
				ATowerActor* Two = Again.bOk ? Round.BuildAt(Again, Info->From[1]) : nullptr;
				if (!Two) return nullptr;
				Finish(One, 0);
				Finish(Two, 1);
				return MergedTowers::Merge(Round, *One, *Two);
			}
		}
		return nullptr;
	}
}

bool FSpeedCount::Wanted()
{
	static const bool bLine = FParse::Param(FCommandLine::Get(), TEXT("SpeedCount"));
	return bLine || bFromMenu;
}

FSpeedCount::FRow FSpeedCount::Now(UWorld* World, TMap<FName, FRow>* ByOwner)
{
	using namespace SpeedCountLocal;
	FRow All;
	if (!World) return All;
	const FViewCull& View = FViewCull::Current(World);
	// The pictures of what's in the picture, each one once, and once per kind of actor
	TSet<const UTexture*> Pictures;
	TMap<FName, TSet<const UTexture*>> OwnerPictures;
	TSet<const UMaterialInterface*> Paints;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		const AActor* Actor = *It;
		const FName Kind = Actor->GetClass()->GetFName();
		FRow Mine;
		Mine.N[Actors] = 1;
		if (Actor->PrimaryActorTick.IsTickFunctionRegistered() && Actor->IsActorTickEnabled()) Mine.N[TickingActors] = 1;
		Paints.Reset();
		for (const UActorComponent* Part : Actor->GetComponents())
		{
			if (!Part || !Part->IsRegistered() || Part->IsEditorOnly()) continue;
			Mine.N[PartsKept] += 1;
			if (Part->PrimaryComponentTick.IsTickFunctionRegistered() && Part->IsComponentTickEnabled()) Mine.N[TickingParts] += 1;
			if (const ULightComponent* Light = Cast<ULightComponent>(Part)) { Mine.N[Parts] += 1; if (Light->IsVisible() && Light->bAffectsWorld) Mine.N[Lights] += 1; continue; }
			const UPrimitiveComponent* Shown = Cast<UPrimitiveComponent>(Part);
			if (!Shown) { Mine.N[Parts] += 1; continue; }
			// What's hidden costs the drawing nothing. The pools keep such parts for later, and how many depends on what was played before.
			if (!Shown->ShouldRender()) continue;
			bool bInView = false;
			if (const UStaticMeshComponent* Solid = Cast<UStaticMeshComponent>(Shown)) { if (!CountMesh(*Solid, View, Mine, bInView)) continue; }
			else CountOther(*Shown, View, Mine, bInView);
			Mine.N[Parts] += 1;
			// What may move is sent to the graphics card by itself whenever it does, and its shadow can't be kept from the last picture
			if (Shown->Mobility == EComponentMobility::Movable) Mine.N[MovableParts] += 1;
			if (Shown->IsSimulatingPhysics()) Mine.N[Bodies] += 1;
			if (bInView) for (int32 i = 0, Count = Shown->GetNumMaterials(); i < Count; ++i) if (const UMaterialInterface* Paint = Shown->GetMaterial(i)) Paints.Add(Paint);
		}
		if (!Paints.IsEmpty())
		{
			TSet<const UTexture*>& Theirs = OwnerPictures.FindOrAdd(Kind);
#if WITH_EDITOR
			for (const UMaterialInterface* Paint : Paints) Paint->GetReferencedTexturesAndOverrides(Theirs);
#else
			for (const UMaterialInterface* Paint : Paints)
				for (const TObjectPtr<UObject>& RefObj : Paint->GetReferencedTextures())
					if (const UTexture* Tex = Cast<UTexture>(RefObj.Get())) Theirs.Add(Tex);
#endif
		}
		All.Add(Mine);
		if (ByOwner) ByOwner->FindOrAdd(Kind).Add(Mine);
	}
	for (const TPair<FName, TSet<const UTexture*>>& Owner : OwnerPictures)
	{
		Pictures.Append(Owner.Value);
		if (ByOwner) ByOwner->FindOrAdd(Owner.Key).N[PictureMb] += Megabytes(Owner.Value);
	}
	All.N[PictureMb] = Megabytes(Pictures);
	return All;
}

double FSpeedCount::LoadedMb()
{
	double Sum = 0.0;
	for (TObjectIterator<UTexture2D> It; It; ++It)
		if (!It->HasAnyFlags(RF_ClassDefaultObject) && SpeedCountLocal::Ours(**It)) Sum += SpeedCountLocal::Megabytes(**It);
	return Sum;
}

FString FSpeedCount::Text(const FRow& Row)
{
	return FString::Printf(TEXT("%.0f draw orders (%.0f for shadows), %.0f parts drawn of %.0f in use, %.0f of them may move and %.0f fall and roll, %.0f groups with %.0f instances, %.0f actors and %.0f parts tick, %.0fk triangles, %.0f lights, %.0f MB of pictures in view"),
		Row.N[DrawOrders], Row.N[ShadowOrders], Row.N[DrawnParts], Row.N[Parts], Row.N[MovableParts], Row.N[Bodies], Row.N[Groups], Row.N[Instances], Row.N[TickingActors], Row.N[TickingParts], Row.N[Triangles] / 1000.0, Row.N[Lights], Row.N[PictureMb]);
}

void FSpeedCount::Begin(const ASpeedTest::FSceneInfo& Scene)
{
	if (!Wanted()) return;
	// Loading takes a different number of pictures every time, and whatever rolls dice meanwhile would leave them somewhere else
	FMath::RandInit(Scene.Seed);
	FMath::SRandInit(Scene.Seed);
}

void FSpeedCount::Sample(UWorld* World, FName Scene)
{
	using namespace SpeedCountLocal;
	if (Scene != Counting)
	{
		Counting = Scene;
		Frames = 0; Sent = Rebuilt = 0.0;
		Waits.Reset(); WaitCount = 0;
		Rows.Reset(); Owners.Reset();
	}
	Sent += FSpeedLab::LastInstancesUploaded;
	Rebuilt += FSpeedLab::LastProxiesRebuilt;
	if (Frames++ % 12 || !World) return;
	Rows.Add(Now(World, &Owners));
}

void FSpeedCount::End(UWorld* World, const FString& Tag, const ASpeedTest::FSceneInfo& Scene)
{
	using namespace SpeedCountLocal;
	if (Scene.Name != Counting || Rows.IsEmpty()) return;
	if (Tag != FileTag) { FileTag = Tag; Lines.Reset(); }
	FRow Usual, Most, High;
	TArray<double> List;
	for (int32 i = 0; i < Num; ++i)
	{
		List.Reset();
		for (const FRow& Row : Rows) { List.Add(Row.N[i]); Most.N[i] = FMath::Max(Most.N[i], Row.N[i]); }
		Usual.N[i] = Median(List);
		High.N[i] = List[FMath::Min(List.Num() * 19 / 20, List.Num() - 1)]; // sorted by now: only one sample in twenty needs more
	}
	int32 Surfers = 0, Towers = 0;
	if (TActorIterator<ARoundGame> Round(World); Round)
	{
		Surfers = Round->Crowd() ? Round->Crowd()->Alive() : 0;
		Towers = Round->AllTowers().Num();
	}
	const double Each = 1.0 / Rows.Num();
	Owners.KeySort([](FName A, FName B) { return A.LexicalLess(B); });
	FString By;
	for (TPair<FName, FRow>& Owner : Owners)
	{
		for (double& Value : Owner.Value.N) Value *= Each;
		By += FString::Printf(TEXT("%s\"%s\":{%s}"), By.IsEmpty() ? TEXT("") : TEXT(","), *Owner.Key.ToString(), *Json(Owner.Value));
	}
	FString WaitList;
	for (const FString& File : Waits) WaitList += FString::Printf(TEXT("%s\"%s\""), WaitList.IsEmpty() ? TEXT("") : TEXT(","), *File.ReplaceCharWithEscapedChar());
	const bool bLate = Scene.Group == FSpeedLate::Group;
	const FString Line = FString::Printf(TEXT("\"%s\":{\"map\":\"%s\",\"item\":\"%s\",%s\"samples\":%d,\"surfers\":%d,\"towers\":%d,\"counts\":{%s,\"loaded_mb\":%.0f,\"instances_sent\":%.0f,\"groups_rebuilt\":%.1f,\"blocking_loads\":%d},\"waited_for\":[%s],\"most\":{%s},\"high\":{%s},\"by_owner\":{%s}}"),
		*Scene.Name.ToString(), *Scene.Map.ToString(), bLate ? TEXT("None") : *Thing(Scene.Name).ToString(), bLate ? *(FSpeedLate::Notes() + TEXT(",")) : TEXT(""), Rows.Num(), Surfers, Towers,
		*Json(Usual), LoadedMb(), Sent / FMath::Max(Frames, 1), Rebuilt / FMath::Max(Frames, 1), WaitCount, *WaitList, *Json(Most), *Json(High), *By);
	Lines.RemoveAll([&](const FString& Old) { return Old.StartsWith(FString::Printf(TEXT("\"%s\":"), *Scene.Name.ToString())); });
	Lines.Add(Line);
	Write();
	Last = FString::Printf(TEXT("%s: %s"), Scene.DisplayName, *Text(Usual));
	UE_LOG(LogTemp, Display, TEXT("SpeedCount %s"), *Last);
	Counting = NAME_None;
	Rows.Reset(); Owners.Reset();
}

const TArray<ASpeedTest::FSceneInfo>& FSpeedCount::Items()
{
	static TArray<ASpeedTest::FSceneInfo> List;
	static TArray<FString> Texts;
	if (!List.IsEmpty()) return List;
	const FGameData& Data = FGameData::Get();
	struct FWant { FString Name, Text; FName Like, Group, Item; int32 Surfers; FName Map = "Coast", Boss = NAME_None; int32 Seed = 900, Towers = -1; };
	TArray<FWant> Wants;
	// The same scene without the thing, so the tool can say what the thing itself adds.
	Wants.Add({ TEXT("tower_none"), TEXT("No tower (to compare the towers with)"), "towers_35", "towers", SpeedCountLocal::Nothing, 140 });
	Wants.Add({ TEXT("weapon_none"), TEXT("No weapon (to compare the weapons with)"), "merged_crowd", "weapons", SpeedCountLocal::Nothing, 200 });
	for (const FName Tower : Data.TowerOrder)
	{
		const FTowerInfo* Info = Data.Tower(Tower);
		if (!Info || !Info->bReady || MergedTowers::Info(Tower)) continue;
		for (int32 Path = 0; Path < 2; ++Path)
			Wants.Add({ FString::Printf(TEXT("tower_%s_%c"), *Tower.ToString(), TEXT("ab")[Path]), FString::Printf(TEXT("One %s, %s finished"), *Info->DisplayName, *Info->Paths[Path].ToString()), "towers_35", "towers", Tower, 140 });
	}
	for (const FName Merged : MergedTowers::Names())
	{
		const FTowerInfo* Info = Data.Tower(Merged);
		Wants.Add({ TEXT("merged_") + Merged.ToString(), FString::Printf(TEXT("One %s (merged tower)"), Info ? *Info->DisplayName : *Merged.ToString()), "towers_35", "merged_towers", Merged, 140 });
	}
	for (const FDataRow& Row : Data.Table("weapons").Rows)
	{
		if (!Row.Flag("Ready")) continue;
		const bool bSuper = Row.Name("Kind") == "Super";
		Wants.Add({ TEXT("weapon_") + Row.Text("Name"), FString::Printf(TEXT("Only %s%s"), *Row.Text("DisplayName"), bSuper ? TEXT(" (merged weapon)") : TEXT(", last level and evolved")), "merged_crowd", "weapons", Row.Name("Name"), 200 });
	}
	// The hard moment late in a round, once per map. They aren't about one thing, so they count whole, like the fixed scenes.
	int32 LateSeed = 951;
	for (const FSpeedLate::FScene& Late : FSpeedLate::Scenes())
		Wants.Add({ Late.Name, Late.Text, "late_round", FSpeedLate::Group, SpeedCountLocal::Whole, FSpeedLate::Surfers, Late.Map, Late.Boss, LateSeed++, FSpeedLate::Towers });
	Texts.Reserve(Wants.Num());
	List.Reserve(Wants.Num());
	for (int32 i = 0; i < Wants.Num(); ++i)
	{
		const FWant& W = Wants[i];
		Texts.Add(W.Text);
		ASpeedTest::FSceneInfo Scene;
		Scene.Name = FName(*W.Name);
		Scene.DisplayName = *Texts.Last();
		Scene.Map = W.Map;
		Scene.Seed = W.Seed; // one crowd for all the scenes with one thing each
		Scene.Like = W.Like;
		Scene.Surfers = W.Surfers;
		Scene.Group = W.Group;
		Scene.Towers = W.Towers >= 0 ? W.Towers : W.Group == "weapons" ? 0 : 1;
		Scene.Boss = W.Boss;
		SpeedCountLocal::Things.Add(Scene.Name, W.Item);
		List.Add(Scene);
	}
	return List;
}

FName FSpeedCount::Thing(FName Scene)
{
	Items();
	return SpeedCountLocal::Things.FindRef(Scene);
}

const ASpeedTest::FSceneInfo* FSpeedCount::Item(FName Scene)
{
	for (const ASpeedTest::FSceneInfo& Each : Items()) if (Each.Name == Scene) return &Each;
	return nullptr;
}

bool FSpeedCount::AddToPlan(const FString& Group, TArray<FName>& Plan)
{
	const int32 Before = Plan.Num();
	const bool bAll = Group.Equals(TEXT("each"), ESearchCase::IgnoreCase);
	if (Group.Equals(TEXT("merged_towers"), ESearchCase::IgnoreCase)) Plan.AddUnique("tower_none");
	for (const ASpeedTest::FSceneInfo& Each : Items())
		if (bAll || Each.Group.ToString().Equals(Group, ESearchCase::IgnoreCase)) Plan.AddUnique(Each.Name);
	return Plan.Num() > Before;
}

void FSpeedCount::Build(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round)
{
	using namespace SpeedCountLocal;
	if (Scene.Group == FSpeedLate::Group) { FSpeedLate::Build(Scene, Round); return; }
	const FName Which = Thing(Scene.Name);
	if (Which == Nothing) return;
	if (Scene.Group == "weapons")
	{
		// One more than the last level is the mini evolution. A merged weapon has only the one level.
		Round.Arms()->Load.Give(Which, 99);
		return;
	}
	Round.Xp = 50000000;
	const TGuardValue<int32> Most(FBuildRules::MostTowers, 160);
	const TGuardValue<bool> Anywhere(FBuildRules::bAnywhere, true);
	const TGuardValue<bool> NoSnap(FBuildRules::bSnap, false);
	ATowerActor* Tower = nullptr;
	if (Scene.Group == "merged_towers") Tower = BuildMerged(Round, Spot(Round), Which);
	else Finish(Tower = BuildNear(Round, Spot(Round), Which), Scene.Name.ToString().EndsWith(TEXT("_b")) ? 1 : 0);
	Round.LinkTowers();
	if (!Tower) UE_LOG(LogTemp, Warning, TEXT("SpeedCount: %s found no place for its tower"), *Scene.Name.ToString());
}

void FSpeedCount::Place(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, ABuggyPawn& Car, FVector& Eye, FVector& Focus)
{
	using namespace SpeedCountLocal;
	if (Scene.Group == FSpeedLate::Group) { FSpeedLate::Place(Scene, Round, Car, Eye, Focus); return; }
	const FRoad& Road = Round.Map().Roads[0];
	const float Along = Road.Length() * 0.42f;
	const FVector2f At = Road.At(Along), Ahead = Road.Forward(Along);
	const float Ground = Round.Arms()->Floor(At, 3000.f);
	Car.PlaceAt(FVector(At.X, At.Y, Ground + 60.f), FVector(Ahead.X, Ahead.Y, 0), Scene.Group == "weapons" ? 8.f : 0.f);
	// Always from the same place, so the map is the same in every one of them. Farther back for towers, which stand somewhere around the spot.
	Focus = FVector(At.X, At.Y, Ground + 250.f);
	Eye = Focus + FVector(-2200.f, -3200.f, 2150.f) * (Scene.Group == "weapons" ? 1.0 : 1.6);
}

void FSpeedCount::TopUp(const ASpeedTest::FSceneInfo& Scene, ARoundGame& Round, FRandomStream& Dice, int32& Spawned, float Clock)
{
	if (Scene.Group == FSpeedLate::Group) { FSpeedLate::TopUp(Scene, Round, Dice, Spawned, Clock); return; }
	const TArray<FRoad>& Roads = Round.Map().Roads;
	if (Roads.IsEmpty()) return;
	const bool bWeapon = Scene.Group == "weapons";
	const float Middle = Roads[0].Length() * 0.42f;
	for (int32 i = Round.Crowd()->Alive(); i < Scene.Surfers; ++i)
	{
		const int32 Slot = Spawned++ % 10;
		const FName Enemy = Slot < 6 ? FName("Surfer") : Slot < 8 ? FName("SmallSurfer") : Slot < 9 ? FName(bWeapon ? "CarHunter" : "KiteSurfer") : FName("CrowdCarrier");
		Round.Crowd()->Spawn(Enemy, 0, FMath::Clamp(Middle + Dice.FRandRange(-34.f, 34.f), 4.f, Roads[0].Length() - 16.f), Dice.FRandRange(-450.f, 450.f), 14.f, 1.f);
	}
	// Some weapons fire only every ten seconds. Two shots at fixed times put every one of them into the measured part.
	static FName Fired;
	static int32 Shots = 0;
	if (Fired != Scene.Name) { Fired = Scene.Name; Shots = 0; }
	if (bWeapon && Shots < 2 && Clock >= (Shots ? 3.1f : 1.2f)) { ++Shots; Round.Arms()->FireNow(); }
}
