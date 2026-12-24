#include "RoundPreload.h"
#include "TowerSkin.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "CarModels.h"
#include "Dom/JsonObject.h"
#include "FxStrips.h"
#include "HAL/FileManager.h"
#include "MergedArt.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "PropArt.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SignKit.h"
#include "UObject/SoftObjectPath.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UObjectGlobals.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif

namespace
{
	TArray<TStrongObjectPtr<UObject>>& PinnedObjects()
	{
		static TArray<TStrongObjectPtr<UObject>> Keep;
		return Keep;
	}

	TSet<FString>& SeenPaths()
	{
		static TSet<FString> Seen;
		return Seen;
	}

	void PinObject(const FString& ObjectPath, bool bCheckPackage)
	{
		if (ObjectPath.IsEmpty() || SeenPaths().Contains(ObjectPath)) return;
		SeenPaths().Add(ObjectPath);
		if (bCheckPackage)
		{
			FString PackageName;
			if (!ObjectPath.Split(TEXT("."), &PackageName, nullptr)) PackageName = ObjectPath;
			if (!FPackageName::DoesPackageExist(PackageName)) return;
		}
		if (UObject* Obj = FSoftObjectPath(ObjectPath).TryLoad())
		{
			PinnedObjects().Emplace(Obj);
		}
	}

	void PinPropJson(const TCHAR* RelativeFile)
	{
		FString JsonText;
		TSharedPtr<FJsonObject> Root;
		const TSharedPtr<FJsonObject>* PiecesObj = nullptr;
		if (FFileHelper::LoadFileToString(JsonText, *(FPaths::ProjectContentDir() / TEXT("Data") / RelativeFile))
			&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(JsonText), Root)
			&& Root && Root->TryGetObjectField(TEXT("pieces"), PiecesObj) && PiecesObj)
		{
			for (const auto& Entry : (*PiecesObj)->Values)
			{
				const TSharedPtr<FJsonObject> Obj = Entry.Value ? Entry.Value->AsObject() : nullptr;
				FString MeshPath;
				if (Obj && Obj->TryGetStringField(TEXT("mesh"), MeshPath)) PinObject(MeshPath, true);
			}
		}
	}

	void WarmStaticAssets()
	{
		static bool bStaticDone = false;
		if (bStaticDone) return;
		bStaticDone = true;

		// Shared engine shapes, materials, physics materials and lazy weapon/trick/map assets.
		static const TCHAR* Shared[] = {
			TEXT("/Engine/BasicShapes/Cube.Cube"),
			TEXT("/Engine/BasicShapes/Sphere.Sphere"),
			TEXT("/Engine/BasicShapes/Cylinder.Cylinder"),
			TEXT("/Engine/BasicShapes/Plane.Plane"),
			TEXT("/Engine/BasicShapes/Cone.Cone"),
			TEXT("/Game/Art/Materials/PM_Wood.PM_Wood"),
			TEXT("/Game/Art/Materials/MI_GhostYes.MI_GhostYes"),
			TEXT("/Game/Art/Materials/MI_GhostNo.MI_GhostNo"),
			TEXT("/Game/Art/Materials/MI_Marine_enamel.MI_Marine_enamel"),
			TEXT("/Game/Art/Materials/M_Puff.M_Puff"),
			TEXT("/Game/Art/Materials/M_Atlas.M_Atlas"),
			TEXT("/Game/Art/Materials/M_Haze.M_Haze"),
			TEXT("/Game/Art/Materials/M_Mist.M_Mist"),
			TEXT("/Game/Art/Materials/M_Disc.M_Disc"),
			TEXT("/Game/Art/Materials/M_Drop.M_Drop"),
			TEXT("/Game/Art/Materials/MPC_Water.MPC_Water"),
			TEXT("/Game/Art/Props/MPC_Holes.MPC_Holes"),
			TEXT("/Game/Art/Props/Fin_GreatWave.Fin_GreatWave"),
			TEXT("/Game/Art/Water/Sea.Sea"),
			TEXT("/Game/Art/Finds/Nest_Col.Nest_Col"),
			TEXT("/Game/Art/Maps/Airport/Meshes/Flight_9_float.Flight_9_float"),
			TEXT("/Game/Art/Maps/Airport/Meshes/Flight_9_Solid.Flight_9_Solid"),
			TEXT("/Game/Art/Maps/Corn/Plants/Corn_LOD0.Corn_LOD0"),
		};
		for (const TCHAR* Path : Shared) PinObject(Path, true);

		IAssetRegistry* AssetReg = (FModuleManager::Get().IsModuleLoaded(TEXT("AssetRegistry")) || FModuleManager::Get().LoadModule(TEXT("AssetRegistry")) != nullptr)
			? &FModuleManager::GetModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get()
			: nullptr;
		if (AssetReg && AssetReg->IsLoadingAssets())
		{
			AssetReg->ScanPathsSynchronous({
				TEXT("/Game/Art/Towers/Bases"),
				TEXT("/Game/Art/Tricks"),
				TEXT("/Game/Art/Items"),
				TEXT("/Game/Art/Finds"),
				TEXT("/Game/Art/Effects"),
			}, false);
		}

		// Tower bases for every map (normal and wide merged).
		{
			TArray<FAssetData> BaseAssets;
			if (AssetReg) AssetReg->GetAssetsByPath(FName(TEXT("/Game/Art/Towers/Bases")), BaseAssets, false);
			if (BaseAssets.Num() > 0)
			{
				for (const FAssetData& Asset : BaseAssets) PinObject(Asset.GetObjectPathString(), false);
			}
			else
			{
				static const TCHAR* BaseMaps[] = { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Airport"), TEXT("Corn"), TEXT("Moon"), TEXT("Ship"), TEXT("Ski") };
				for (const TCHAR* MapStr : BaseMaps)
				{
					const FString Plain = FString::Printf(TEXT("TowerBase_%s"), MapStr);
					const FString Wide = FString::Printf(TEXT("TowerBase_%sWide"), MapStr);
					PinObject(FString::Printf(TEXT("/Game/Art/Towers/Bases/%s.%s"), *Plain, *Plain), true);
					PinObject(FString::Printf(TEXT("/Game/Art/Towers/Bases/%s.%s"), *Wide, *Wide), true);
				}
			}
		}

		// The joined tower meshes.
		for (const FString& Path : FTowerSkin::MeshesOf()) PinObject(Path, true);

		// All tower part meshes from tower_parts.json so building/upgrading never stalls on disk.
		{
			FString JsonText;
			TSharedPtr<FJsonObject> Root;
			if (FFileHelper::LoadFileToString(JsonText, *(FPaths::ProjectContentDir() / TEXT("Data/tower_parts.json")))
				&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(JsonText), Root) && Root)
			{
				for (const auto& Entry : Root->Values)
				{
					const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
					if (!Entry.Value || !Entry.Value->TryGetArray(List) || !List) continue;
					for (const TSharedPtr<FJsonValue>& Item : *List)
					{
						const TSharedPtr<FJsonObject> Obj = Item ? Item->AsObject() : nullptr;
						FString PartName;
						if (!Obj || !Obj->TryGetStringField(TEXT("name"), PartName) || PartName.IsEmpty()) continue;
						PinObject(FString::Printf(TEXT("/Game/Art/Towers/%s/%s.%s"), *Entry.Key, *PartName, *PartName), true);
					}
				}
			}
		}

		// All merged tower models and solid collision shapes from merged.json.
		{
			FMergedArt::Has(NAME_None); // primes merged.json parse cache
			FString JsonText;
			TSharedPtr<FJsonObject> Root;
			const TSharedPtr<FJsonObject>* Models = nullptr;
			if (FFileHelper::LoadFileToString(JsonText, *(FPaths::ProjectContentDir() / TEXT("Data/merged.json")))
				&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(JsonText), Root)
				&& Root && Root->TryGetObjectField(TEXT("models"), Models) && Models)
			{
				for (const auto& Entry : (*Models)->Values)
				{
					const TSharedPtr<FJsonObject> Obj = Entry.Value ? Entry.Value->AsObject() : nullptr;
					if (!Obj) continue;
					const TArray<TSharedPtr<FJsonValue>>* Pieces = nullptr;
					if (Obj->TryGetArrayField(TEXT("pieces"), Pieces) && Pieces)
					{
						for (const TSharedPtr<FJsonValue>& PieceVal : *Pieces)
						{
							const TSharedPtr<FJsonObject> PieceObj = PieceVal ? PieceVal->AsObject() : nullptr;
							FString MeshPath;
							if (PieceObj && PieceObj->TryGetStringField(TEXT("mesh"), MeshPath)) PinObject(MeshPath, true);
						}
					}
					const TArray<TSharedPtr<FJsonValue>>* SolidArr = nullptr;
					if (Obj->TryGetArrayField(TEXT("solid"), SolidArr) && SolidArr && SolidArr->Num() > 0)
					{
						PinObject(FString::Printf(TEXT("/Game/Art/Merged/%s_Solid.%s_Solid"), *Entry.Key, *Entry.Key), true);
					}
				}
			}
		}

		// Car wheel meshes used by GhostCars and other weapons.
		for (const FName CarName : FCarModel::Ready())
		{
			const FCarModel& Model = FCarModel::Of(CarName);
			for (const TCHAR* Wheel : Model.WheelMesh)
			{
				if (Wheel && *Wheel)
				{
					PinObject(FString::Printf(TEXT("%s%s.%s"), Model.Folder, Wheel, Wheel), true);
				}
			}
		}

		// Preload trick, item, find and effect assets via AssetRegistry so packaged builds never stall mid-round.
		static const TCHAR* ArtFolders[] = { TEXT("Tricks"), TEXT("Items"), TEXT("Finds"), TEXT("Effects") };
		for (const TCHAR* Folder : ArtFolders)
		{
			TArray<FAssetData> FolderAssets;
			if (AssetReg) AssetReg->GetAssetsByPath(FName(*FString::Printf(TEXT("/Game/Art/%s"), Folder)), FolderAssets, false);
			if (FolderAssets.Num() > 0)
			{
				for (const FAssetData& Asset : FolderAssets) PinObject(Asset.GetObjectPathString(), false);
			}
			else
			{
				const FString Dir = FPaths::ProjectContentDir() / TEXT("Art") / Folder;
				TArray<FString> FoundFiles;
				IFileManager::Get().FindFiles(FoundFiles, *(Dir / TEXT("*.uasset")), true, false);
				for (const FString& File : FoundFiles)
				{
					const FString Base = FPaths::GetBaseFilename(File);
					PinObject(FString::Printf(TEXT("/Game/Art/%s/%s.%s"), Folder, *Base, *Base), false);
				}
			}
		}

		// Preload all prop/item/boss/finale and wildlife meshes so even lazily opened prop pools hit resident memory.
		PinPropJson(TEXT("props.json"));
		PinPropJson(TEXT("items.json"));
		PinPropJson(TEXT("boss_props.json"));
		PinPropJson(TEXT("finale.json"));
		{
			FString JsonText;
			TSharedPtr<FJsonObject> Root;
			const TSharedPtr<FJsonObject>* PiecesObj = nullptr;
			if (FFileHelper::LoadFileToString(JsonText, *(FPaths::ProjectContentDir() / TEXT("Data/wildlife.json")))
				&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(JsonText), Root)
				&& Root && Root->TryGetObjectField(TEXT("pieces"), PiecesObj) && PiecesObj)
			{
				for (const auto& Entry : (*PiecesObj)->Values)
				{
					const TSharedPtr<FJsonObject> Obj = Entry.Value ? Entry.Value->AsObject() : nullptr;
					const int32 Levels = Obj ? FMath::Clamp((int32)Obj->GetNumberField(TEXT("levels")), 1, 4) : 0;
					for (int32 L = 0; L < Levels; ++L)
					{
						const FString MeshName = FString::Printf(TEXT("Wild_%s_%d"), *Entry.Key, L);
						PinObject(FString::Printf(TEXT("/Game/Art/Props/%s.%s"), *MeshName, *MeshName), true);
					}
				}
			}
		}

		// All HUD screen textures and fonts.
		Sign::PreloadAll();
	}
}

namespace RoundPreload
{
	int32 Left() { return FRoundArt::Left(); }

	const TArray<FString>& NamesIn(const TCHAR* Folder)
	{
		static TMap<FString, TArray<FString>> Known;
		if (const TArray<FString>* Had = Known.Find(Folder)) return *Had;
		TArray<FString>& Names = Known.Add(Folder);
		const FString Path = FString(TEXT("/Game/Art/")) + Folder;
		if (IAssetRegistry* Registry = IAssetRegistry::Get())
		{
			if (Registry->IsLoadingAssets()) Registry->ScanPathsSynchronous({ Path }, false);
			TArray<FAssetData> Found;
			Registry->GetAssetsByPath(FName(*Path), Found, false);
			if (Found.IsEmpty()) { Registry->ScanPathsSynchronous({ Path }, false); Registry->GetAssetsByPath(FName(*Path), Found, false); } // a game that isn't packaged hasn't looked yet
			for (const FAssetData& A : Found) Names.Add(A.AssetName.ToString());
		}
		return Names;
	}

	void Warmup(ARoundGame& Round)
	{
		if (How != EHow::Everything || FParse::Param(FCommandLine::Get(), TEXT("NoPreload"))) return;
		const double StartSec = FPlatformTime::Seconds();
		WarmStaticAssets();
		FPropArt::PrewarmAllRegistered();
		AFxStrips::Get(&Round);
		FlushAsyncLoading();
#if WITH_EDITOR
		FAssetCompilingManager::Get().FinishAllCompilation();
#endif
		UE_LOG(LogTemp, Display, TEXT("RoundPreload: pinned %d assets in %.0f ms"), PinnedObjects().Num(), (FPlatformTime::Seconds() - StartSec) * 1000.0);
	}
}
