#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Audio.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Memory/SharedBuffer.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Sound/SoundGroups.h"
#include "Sound/SoundWave.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include "UObject/UnrealType.h"

/**
 * Configures audio for iOS cooks in memory without changing any shared asset files (Windows stays untouched):
 * - Forces Bink Audio (BINKA) for all sounds, music included (paired with IOSEngine.ini CompressionQualityModifier=0.60 -> Bink level 2 for music/engines/loops).
 * - Lowers short one-shot SFX CompressionQuality to 55 (55 * 0.60 = 33 -> Bink level 3) while keeping active music, engines and loops at Bink level 2.
 * - Resamples effects/voices/UI to 32 kHz (HighSampleRate), active music to 44.1 kHz (Max), and legacy/F1-fallback music to 24 kHz (Medium).
 * - Downmixes stereo effects (anything other than music and ambient surroundings loops) to mono in memory during iOS cook.
 */
namespace PhoneAudio
{
	// Kill switch: set false to keep short one-shot SFX at Bink L2 (same as music/engines).
	constexpr bool bLowerSfxQuality = true;

	static int32 Touched = 0, CountMono = 0, CountEffects = 0, CountMusic = 0, CountSfxL3 = 0;

	static bool IsMusic(const FString& Name)
	{
		return Name.StartsWith(TEXT("music_"), ESearchCase::IgnoreCase);
	}

	static bool IsActiveMusic(const FString& Name)
	{
		// Flow Music replacements (*_new_*, music_title_new), the game's own songs (*_own_*, music_title_own), Moon's first piece (music_moon_1..5), and the 5 non-battle tracks.
		if (Name.Contains(TEXT("_new"), ESearchCase::IgnoreCase) || Name.Contains(TEXT("_own"), ESearchCase::IgnoreCase)) return true;
		if (Name.StartsWith(TEXT("music_moon_"), ESearchCase::IgnoreCase) && !Name.StartsWith(TEXT("music_moon_b_"), ESearchCase::IgnoreCase)) return true;
		return Name.Equals(TEXT("music_build"), ESearchCase::IgnoreCase)
			|| Name.Equals(TEXT("music_lose"), ESearchCase::IgnoreCase)
			|| Name.Equals(TEXT("music_race"), ESearchCase::IgnoreCase)
			|| Name.Equals(TEXT("music_ride"), ESearchCase::IgnoreCase)
			|| Name.Equals(TEXT("music_win"), ESearchCase::IgnoreCase);
	}

	static bool IsEngineOrLoop(const FString& Name)
	{
		return Name.EndsWith(TEXT("_loop"), ESearchCase::IgnoreCase)
			|| Name.Contains(TEXT("engine"), ESearchCase::IgnoreCase)
			|| Name.Contains(TEXT("motor"), ESearchCase::IgnoreCase);
	}

	static bool SetWaveCompressionQuality(USoundWave* Wave, int32 WantedQuality)
	{
		static FIntProperty* QualityProp = FindFProperty<FIntProperty>(USoundWave::StaticClass(), TEXT("CompressionQuality"));
		if (!QualityProp) return false;
		const int32 Current = QualityProp->GetPropertyValue_InContainer(Wave);
		if (Current == WantedQuality) return false;
		QualityProp->SetPropertyValue_InContainer(Wave, WantedQuality);
		return true;
	}

	static bool IsAmbientStereo(const FString& Name)
	{
		return Name.EndsWith(TEXT("_loop"), ESearchCase::IgnoreCase)
			&& (Name.StartsWith(TEXT("beach_"), ESearchCase::IgnoreCase)
				|| Name.StartsWith(TEXT("redwater_"), ESearchCase::IgnoreCase)
				|| Name.StartsWith(TEXT("dam_"), ESearchCase::IgnoreCase)
				|| Name.StartsWith(TEXT("place_"), ESearchCase::IgnoreCase));
	}

	static bool DownmixStereoToMono(USoundWave* Wave)
	{
		if (Wave->NumChannels != 2) return false;

		FScopeLock Lock(&Wave->RawDataCriticalSection);
		if (!Wave->RawData.HasPayloadData()) return false;

		const FSharedBuffer Payload = Wave->RawData.GetPayload().Get();
		const uint8* RawBytes = static_cast<const uint8*>(Payload.GetData());
		const int64 RawSize = static_cast<int64>(Payload.GetSize());
		if (!RawBytes || RawSize < 44 || RawSize > MAX_int32) return false;

		FWaveModInfo Info;
		if (!Info.ReadWaveHeader(const_cast<uint8*>(RawBytes), static_cast<int32>(RawSize), 0)) return false;
		if (!Info.pChannels || !Info.pBitsPerSample || !Info.pSamplesPerSec || !Info.SampleDataStart) return false;
		if (*Info.pChannels != 2 || *Info.pBitsPerSample != 16 || Info.SampleDataSize < 4) return false;

		const uint32 SampleRate = *Info.pSamplesPerSec;
		const uint32 NumFrames = Info.SampleDataSize / 4; // 2 channels * 2 bytes per sample
		const uint32 MonoDataBytes = NumFrames * 2;
		const uint32 RiffSize = 36 + MonoDataBytes;

		TArray<uint8> MonoWav;
		MonoWav.SetNumUninitialized(44 + MonoDataBytes);
		uint8* Out = MonoWav.GetData();

		auto WriteU32 = [](uint8* Dst, uint32 V) { FMemory::Memcpy(Dst, &V, 4); };
		auto WriteU16 = [](uint8* Dst, uint16 V) { FMemory::Memcpy(Dst, &V, 2); };

		FMemory::Memcpy(Out + 0, "RIFF", 4);
		WriteU32(Out + 4, RiffSize);
		FMemory::Memcpy(Out + 8, "WAVE", 4);
		FMemory::Memcpy(Out + 12, "fmt ", 4);
		WriteU32(Out + 16, 16);             // PCM fmt chunk size
		WriteU16(Out + 20, 1);              // PCM format
		WriteU16(Out + 22, 1);              // 1 channel (mono)
		WriteU32(Out + 24, SampleRate);
		WriteU32(Out + 28, SampleRate * 2); // ByteRate = SampleRate * 1 * 16/8
		WriteU16(Out + 32, 2);              // BlockAlign = 1 * 16/8
		WriteU16(Out + 34, 16);             // BitsPerSample
		FMemory::Memcpy(Out + 36, "data", 4);
		WriteU32(Out + 40, MonoDataBytes);

		const int16* SrcSamples = reinterpret_cast<const int16*>(Info.SampleDataStart);
		int16* DstSamples = reinterpret_cast<int16*>(Out + 44);
		for (uint32 i = 0; i < NumFrames; ++i)
		{
			const int32 Sum = static_cast<int32>(SrcSamples[i * 2]) + static_cast<int32>(SrcSamples[i * 2 + 1]);
			DstSamples[i] = static_cast<int16>(Sum >> 1);
		}

		Wave->RawData.UpdatePayload(FSharedBuffer::Clone(MonoWav.GetData(), MonoWav.Num()), Wave);
		Wave->NumChannels = 1;
		return true;
	}

	static void Tune(USoundWave* Wave)
	{
		const FString Name = Wave->GetName();
		const bool bMusic = IsMusic(Name);
		bool bChanged = false;

		if (Wave->GetSoundAssetCompressionTypeEnum() != ESoundAssetCompressionType::BinkAudio)
		{
			Wave->SetSoundAssetCompressionType(ESoundAssetCompressionType::BinkAudio, true);
			bChanged = true;
		}

		if (bMusic)
		{
			const ESoundwaveSampleRateSettings WantedRate = IsActiveMusic(Name)
				? ESoundwaveSampleRateSettings::Max     // 44.1 kHz
				: ESoundwaveSampleRateSettings::Medium; // 24 kHz for replaced F1-fallback music
			if (Wave->SampleRateQuality != WantedRate)
			{
				Wave->SampleRateQuality = WantedRate;
				bChanged = true;
			}
			if (Wave->SoundGroup != SOUNDGROUP_Music)
			{
				Wave->SoundGroup = SOUNDGROUP_Music;
				bChanged = true;
			}
			++CountMusic;
		}
		else
		{
			if (Wave->SampleRateQuality != ESoundwaveSampleRateSettings::High)
			{
				Wave->SampleRateQuality = ESoundwaveSampleRateSettings::High; // 32 kHz
				bChanged = true;
			}
			// Keep engines and looping/ambient tails at Bink L2 (80 * 0.60 = 48); pack short one-shot SFX at Bink L3 (55 * 0.60 = 33).
			if (bLowerSfxQuality && !IsEngineOrLoop(Name) && SetWaveCompressionQuality(Wave, 55))
			{
				bChanged = true;
				++CountSfxL3;
			}
			if (!IsAmbientStereo(Name) && DownmixStereoToMono(Wave))
			{
				bChanged = true;
				++CountMono;
			}
			++CountEffects;
		}

		if (bChanged)
		{
			Wave->ClearAllCachedCookedPlatformData();
			++Touched;
			if (Touched == 1 || Touched % 500 == 0)
			{
				UE_LOG(LogTemp, Display, TEXT("PhoneAudio: %d adjusted (music=%d, effects=%d, sfx_l3=%d, stereo->mono=%d)"), Touched, CountMusic, CountEffects, CountSfxL3, CountMono);
			}
		}
	}

	static bool CooksForPhone()
	{
		if (!IsRunningCookCommandlet()) return false;
		ITargetPlatformManagerModule* Manager = GetTargetPlatformManager();
		if (!Manager) return false;
		const TArray<ITargetPlatform*>& All = Manager->GetActiveTargetPlatforms();
		// Never when Windows is cooked in the same run.
		return All.Num() > 0 && !All.ContainsByPredicate([](const ITargetPlatform* P) { return P->IniPlatformName() != TEXT("IOS"); });
	}

	static void Start()
	{
		if (!CooksForPhone()) return;
		UE_LOG(LogTemp, Display, TEXT("PhoneAudio: on"));
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([](const FEndLoadPackageContext& Loaded)
		{
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				ForEachObjectWithPackage(Package, [](UObject* O)
				{
					if (USoundWave* Wave = Cast<USoundWave>(O)) Tune(Wave);
					return true;
				}, false);
			}
		});
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
