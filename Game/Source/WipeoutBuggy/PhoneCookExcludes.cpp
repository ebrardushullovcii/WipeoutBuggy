#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "GameDelegates.h"
#include "HAL/FileManager.h"
#include "Interfaces/ITargetPlatform.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

/**
 * Excludes iPhone-only unused/duplicate packages from cooking via FGameDelegates::GetModifyCookDelegate(),
 * without touching any shared asset files (Windows cooks stay completely untouched):
 * - 76 replaced legacy music assets (15 old 5-layer battle pieces + music_title) that only F1 could switch back to on PC.
 * - 66 old multi-material merged tower meshes in /Game/Art/Merged/ that have one-paint replacements in /Game/Art/Merged/One/
 *   (keeps *_Solid collision meshes, merged_bones, and any model without a merged_one.json entry).
 * - ~1,902 orphaned import-time LOD source meshes under /Game/Art/Towers/ * /Far/ (already baked into parent tower LODs).
 * - 9 replaced multi-material Buggy meshes in /Game/Art/Car/ (replaced by /Game/Art/One/car/, keeping Surfboard).
 * - 71 replaced multi-material Tank meshes in /Game/Art/Tank/ (replaced by /Game/Art/One/Tank/, keeping the 2 glass meshes).
 * - 6 switched-off Art/One/* experimental folders (People, Plants, Rivals, Maps, Race, Paint; keeps One/car and One/Tank).
 */
namespace PhoneCookExcludes
{
	// Independent kill switches for bisecting/reverting each exclusion cleanly.
	constexpr bool bOmitOldMusic = true;
	constexpr bool bOmitOldMerged = true;
	constexpr bool bOmitTowerFar = true;
	constexpr bool bOmitOldCar = true;
	constexpr bool bOmitOldTank = true;
	constexpr bool bOmitUnusedOnePaint = true;

	static bool IsPhoneOnlyCook(TConstArrayView<const ITargetPlatform*> TargetPlatforms)
	{
		if (TargetPlatforms.IsEmpty()) return false;
		for (const ITargetPlatform* P : TargetPlatforms)
		{
			if (!P || P->IniPlatformName() != TEXT("IOS")) return false;
		}
		return true;
	}

	static int32 AddFolderPackages(const FString& AbsDir, TArray<FName>& OutNeverCook)
	{
		if (!FPaths::DirectoryExists(AbsDir)) return 0;
		TArray<FString> Files;
		IFileManager::Get().FindFilesRecursive(Files, *AbsDir, TEXT("*.uasset"), true, false, false);
		int32 Added = 0;
		for (const FString& File : Files)
		{
			FString Pkg;
			if (FPackageName::TryConvertFilenameToLongPackageName(File, Pkg))
			{
				OutNeverCook.AddUnique(FName(*Pkg));
				++Added;
			}
		}
		return Added;
	}

	static int32 AddOldMusicExcludes(TArray<FName>& OutNeverCook)
	{
		// The 15 replaced battle pieces (Moon's first piece music_moon_1..5 won its blind test and stays).
		static const TCHAR* const OldPieces[] = {
			TEXT("music_battle"),     TEXT("music_battle_b"),
			TEXT("music_redwater"),   TEXT("music_redwater_b"),
			TEXT("music_dam"),        TEXT("music_dam_b"),
			TEXT("music_ship"),       TEXT("music_ship_b"),
			TEXT("music_corn"),       TEXT("music_corn_b"),
			TEXT("music_airport"),    TEXT("music_airport_b"),
			TEXT("music_ski"),        TEXT("music_ski_b"),
			TEXT("music_moon_b")
		};
		static const TCHAR* const Layers[] = {
			TEXT("1_groove"), TEXT("2_drive"), TEXT("3_tune"), TEXT("4_wild"), TEXT("5_boss")
		};

		int32 Added = 0;
		for (const TCHAR* Piece : OldPieces)
		{
			for (const TCHAR* Layer : Layers)
			{
				OutNeverCook.AddUnique(FName(*FString::Printf(TEXT("/Game/Art/Sound/%s_%s"), Piece, Layer)));
				++Added;
			}
		}
		// Replaced title song (music_title_new stays).
		OutNeverCook.AddUnique(FName(TEXT("/Game/Art/Sound/music_title")));
		++Added;
		return Added;
	}

	static int32 AddOldMergedExcludes(TArray<FName>& OutNeverCook)
	{
		const FString DataDir = FPaths::ProjectContentDir() / TEXT("Data");
		FString MergedText, OneText;
		if (!FFileHelper::LoadFileToString(MergedText, *(DataDir / TEXT("merged.json")))
			|| !FFileHelper::LoadFileToString(OneText, *(DataDir / TEXT("merged_one.json"))))
		{
			return 0;
		}

		TSharedPtr<FJsonObject> MergedRoot, OneRoot;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(MergedText), MergedRoot) || !MergedRoot
			|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(OneText), OneRoot) || !OneRoot)
		{
			return 0;
		}

		const TSharedPtr<FJsonObject>* Models = nullptr;
		if (!MergedRoot->TryGetObjectField(TEXT("models"), Models) || !Models) return 0;

		int32 Added = 0;
		for (const auto& Entry : (*Models)->Values)
		{
			// Only omit old multi-material meshes when a one-paint replacement exists in merged_one.json.
			if (!OneRoot->HasField(Entry.Key)) continue;
			const TSharedPtr<FJsonObject> ModelObj = Entry.Value->AsObject();
			const TArray<TSharedPtr<FJsonValue>>* Pieces = nullptr;
			if (!ModelObj || !ModelObj->TryGetArrayField(TEXT("pieces"), Pieces) || !Pieces) continue;

			for (const TSharedPtr<FJsonValue>& PieceVal : *Pieces)
			{
				const TSharedPtr<FJsonObject> PieceObj = PieceVal->AsObject();
				FString MeshPath;
				if (!PieceObj || !PieceObj->TryGetStringField(TEXT("mesh"), MeshPath) || MeshPath.IsEmpty()) continue;

				FString Pkg = MeshPath;
				int32 DotIdx = INDEX_NONE;
				if (Pkg.FindChar(TEXT('.'), DotIdx)) Pkg.LeftInline(DotIdx);

				// Never exclude collision solids, merged_bones, or anything already under /One/.
				if (!Pkg.StartsWith(TEXT("/Game/Art/Merged/"), ESearchCase::IgnoreCase)) continue;
				if (Pkg.StartsWith(TEXT("/Game/Art/Merged/One/"), ESearchCase::IgnoreCase)) continue;
				if (Pkg.Contains(TEXT("_Solid"), ESearchCase::IgnoreCase) || Pkg.Contains(TEXT("bones"), ESearchCase::IgnoreCase)) continue;

				OutNeverCook.AddUnique(FName(*Pkg));
				++Added;
			}
		}
		return Added;
	}

	static int32 AddTowerFarExcludes(TArray<FName>& OutNeverCook)
	{
		// build_round.py imports tower _LOD1/_LOD2 meshes into Art/Towers/<Tower>/Far/ to feed set_lod_from_static_mesh()
		// and never deletes them; nothing at runtime references /Far/.
		const FString TowersDir = FPaths::ProjectContentDir() / TEXT("Art/Towers");
		if (!FPaths::DirectoryExists(TowersDir)) return 0;
		TArray<FString> Files;
		IFileManager::Get().FindFilesRecursive(Files, *TowersDir, TEXT("*.uasset"), true, false, false);
		int32 Added = 0;
		for (const FString& File : Files)
		{
			FString Pkg;
			if (FPackageName::TryConvertFilenameToLongPackageName(File, Pkg)
				&& Pkg.Contains(TEXT("/Far/"), ESearchCase::IgnoreCase))
			{
				OutNeverCook.AddUnique(FName(*Pkg));
				++Added;
			}
		}
		return Added;
	}

	static int32 AddOldCarExcludes(TArray<FName>& OutNeverCook)
	{
		// Replaced by /Game/Art/One/car/ (OneCar is on by default and loaded directly on PLATFORM_IOS).
		// Keeps /Game/Art/Car/Surfboard (which only exists here and is still used by the Buggy).
		static const TCHAR* const Replaced[] = {
			TEXT("Body"),
			TEXT("Wheel_FL"), TEXT("Wheel_FR"), TEXT("Wheel_RL"), TEXT("Wheel_RR"),
			TEXT("Caliper_FL"), TEXT("Caliper_FR"), TEXT("Caliper_RL"), TEXT("Caliper_RR")
		};
		int32 Added = 0;
		for (const TCHAR* Name : Replaced)
		{
			OutNeverCook.AddUnique(FName(*FString::Printf(TEXT("/Game/Art/Car/%s"), Name)));
			++Added;
		}
		return Added;
	}

	static int32 AddOldTankExcludes(TArray<FName>& OutNeverCook)
	{
		// Only exclude /Game/Art/Tank/<Name> when a one-paint twin exists in /Game/Art/One/Tank/
		// (automatically keeps HT_S012_Glass and HT_S3_Glass_Shards, which have no One/Tank twin).
		const FString OneTankDir = FPaths::ProjectContentDir() / TEXT("Art/One/Tank");
		if (!FPaths::DirectoryExists(OneTankDir)) return 0;
		TArray<FString> Files;
		IFileManager::Get().FindFiles(Files, *(OneTankDir / TEXT("HT_*.uasset")), true, false);
		int32 Added = 0;
		for (const FString& File : Files)
		{
			const FString Stem = FPaths::GetBaseFilename(File);
			OutNeverCook.AddUnique(FName(*FString::Printf(TEXT("/Game/Art/Tank/%s"), *Stem)));
			++Added;
		}
		return Added;
	}

	static int32 AddUnusedOnePaintExcludes(TArray<FName>& OutNeverCook)
	{
		// Switched-off experimental Art/One subfolders (keeps Art/One/car and Art/One/Tank).
		static const TCHAR* const UnusedDirs[] = {
			TEXT("Art/One/People"),
			TEXT("Art/One/Plants"),
			TEXT("Art/One/Rivals"),
			TEXT("Art/One/Maps"),
			TEXT("Art/One/Race"),
			TEXT("Art/One/Paint")
		};
		int32 Added = 0;
		for (const TCHAR* RelDir : UnusedDirs)
		{
			Added += AddFolderPackages(FPaths::ProjectContentDir() / RelDir, OutNeverCook);
		}
		return Added;
	}

	static void OnModifyCook(TConstArrayView<const ITargetPlatform*> TargetPlatforms, TArray<FName>& /*InOutPackagesToCook*/, TArray<FName>& InOutPackagesToNeverCook)
	{
		if (!IsPhoneOnlyCook(TargetPlatforms)) return;
		const int32 MusicCount = bOmitOldMusic ? AddOldMusicExcludes(InOutPackagesToNeverCook) : 0;
		const int32 MergedCount = bOmitOldMerged ? AddOldMergedExcludes(InOutPackagesToNeverCook) : 0;
		const int32 TowerFarCount = bOmitTowerFar ? AddTowerFarExcludes(InOutPackagesToNeverCook) : 0;
		const int32 OldCarCount = bOmitOldCar ? AddOldCarExcludes(InOutPackagesToNeverCook) : 0;
		const int32 OldTankCount = bOmitOldTank ? AddOldTankExcludes(InOutPackagesToNeverCook) : 0;
		const int32 UnusedOneCount = bOmitUnusedOnePaint ? AddUnusedOnePaintExcludes(InOutPackagesToNeverCook) : 0;
		UE_LOG(LogTemp, Display, TEXT("PhoneCookExcludes: never-cook on iOS: old_music=%d old_merged=%d tower_far=%d old_car=%d old_tank=%d unused_one=%d"),
			MusicCount, MergedCount, TowerFarCount, OldCarCount, OldTankCount, UnusedOneCount);
	}

	static void Start()
	{
		if (!IsRunningCookCommandlet()) return;
		FGameDelegates::Get().GetModifyCookDelegate().AddStatic(&OnModifyCook);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
