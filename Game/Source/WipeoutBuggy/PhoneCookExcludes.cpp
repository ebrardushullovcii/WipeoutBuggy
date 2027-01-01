#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "GameDelegates.h"
#include "Interfaces/ITargetPlatform.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

/**
 * Excludes iPhone-only unused/duplicate packages from cooking via FGameDelegates::GetModifyCookDelegate(),
 * without touching any shared asset files (Windows cooks stay completely untouched):
 * - 76 replaced legacy music assets (15 old 5-layer battle pieces + music_title) that only F1 could switch back to on PC.
 * - 66 old multi-material merged tower meshes in /Game/Art/Merged/ that have one-paint replacements in /Game/Art/Merged/One/
 *   (keeps *_Solid collision meshes, merged_bones, and any model without a merged_one.json entry).
 */
namespace PhoneCookExcludes
{
	// Independent kill switches for bisecting/reverting each exclusion cleanly.
	constexpr bool bOmitOldMusic = true;
	constexpr bool bOmitOldMerged = true;

	static bool IsPhoneOnlyCook(TConstArrayView<const ITargetPlatform*> TargetPlatforms)
	{
		if (TargetPlatforms.IsEmpty()) return false;
		for (const ITargetPlatform* P : TargetPlatforms)
		{
			if (!P || P->IniPlatformName() != TEXT("IOS")) return false;
		}
		return true;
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

	static void OnModifyCook(TConstArrayView<const ITargetPlatform*> TargetPlatforms, TArray<FName>& /*InOutPackagesToCook*/, TArray<FName>& InOutPackagesToNeverCook)
	{
		if (!IsPhoneOnlyCook(TargetPlatforms)) return;
		const int32 MusicCount = bOmitOldMusic ? AddOldMusicExcludes(InOutPackagesToNeverCook) : 0;
		const int32 MergedCount = bOmitOldMerged ? AddOldMergedExcludes(InOutPackagesToNeverCook) : 0;
		UE_LOG(LogTemp, Display, TEXT("PhoneCookExcludes: never-cook on iOS: old_music=%d old_merged=%d"), MusicCount, MergedCount);
	}

	static void Start()
	{
		if (!IsRunningCookCommandlet()) return;
		FGameDelegates::Get().GetModifyCookDelegate().AddStatic(&OnModifyCook);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
