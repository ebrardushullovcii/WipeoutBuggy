#if WITH_EDITOR
#include "CoreMinimal.h"
#include "Engine/Texture.h"
#include "Engine/TextureDefines.h"
#include "Interfaces/ITargetPlatform.h"
#include "Interfaces/ITargetPlatformManagerModule.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectHash.h"
#include <initializer_list>

/**
 * Sets phone ASTC block sizes and cook-time texture size caps in memory during iOS cooks only,
 * without modifying any shared asset files (Windows cooks stay completely untouched).
 *
 * ASTC rules (UE 5.9 PixelFormat.h has 4x4, 6x6, 8x8, 10x10, 12x12; normal maps are hardcoded to 6x6 in TextureFormatASTC.cpp):
 * - 4x4 (TCQ_Highest): signs with readable text and player car paint only.
 * - 8x8 (TCQ_Medium): sky, far backdrop textures, and linear masks / ORM / roughness / metallic textures.
 * - 6x6 (TCQ_High): ordinary color textures, UI screens, and shared noise/car rest textures.
 *
 * Size caps (MaxTextureSize applies even to TMGS_NoMipmaps textures like UI strips, where MaxLODSize is ignored):
 * - none: everything of the title page. Full-screen pictures are halved only while 1000 or more remain.
 * - 1024: large/atlas/hero textures (cars, crowd atlases, tower atlases, maps, signs, full-screen UI photos/sides/minimaps).
 * - 512: small props, weapons, effects, race props, small UI cards/icons, sky/far textures, and linear masks/ORM.
 */
namespace PhoneTextures
{
	// Independent kill switches for Pass 3+ texture caps.
	constexpr bool bCapCarNormals = true;
	constexpr bool bCapDrivers512 = true;
	constexpr bool bCapSmallCrowd512 = true;
	constexpr bool bKeepArsenal2048 = true; // Keep /Game/Art/Parts/weapons/Arsenal_Paint at 2048 @ 6x6 (fallback: false -> 1024 @ 4x4)

	static int32 Touched = 0, Count4x4 = 0, Count6x6 = 0, Count8x8 = 0, CountCapped = 0;

	static bool HasAny(const FString& Haystack, std::initializer_list<const TCHAR*> Needles)
	{
		for (const TCHAR* N : Needles) if (Haystack.Contains(N, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool StartsWithAny(const FString& Haystack, std::initializer_list<const TCHAR*> Prefixes)
	{
		for (const TCHAR* P : Prefixes) if (Haystack.StartsWith(P, ESearchCase::IgnoreCase)) return true;
		return false;
	}

	static bool IsDataTexture(const UTexture* Tex, const FString& Name)
	{
		switch (Tex->CompressionSettings.GetValue())
		{
		case TC_HDR:
		case TC_HDR_F32:
		case TC_VectorDisplacementmap:
		case TC_HalfFloat:
		case TC_SingleFloat:
		case TC_DistanceFieldFont:
		case TC_Displacementmap:
			return true;
		default:
			break;
		}
		if (Tex->MipGenSettings == TMGS_NoMipmaps && Tex->Filter == TF_Nearest && !Tex->SRGB) return true;
		if (HasAny(Name, { TEXT("_bones"), TEXT("bones_"), TEXT("_vat"), TEXT("vat_") })) return true;
		return false;
	}

	static bool IsPlayerCar(const FString& Pkg)
	{
		return StartsWithAny(Pkg, {
			TEXT("/Game/Art/Car/"),
			TEXT("/Game/Art/Cars/"),
			TEXT("/Game/Art/One/car/"),
			TEXT("/Game/Art/Parts/car/"),
			TEXT("/Game/Art/Parts/cars/")
		});
	}

	static bool IsArsenalPaint(const FString& Pkg)
	{
		return Pkg.Equals(TEXT("/Game/Art/Parts/weapons/Arsenal_Paint"), ESearchCase::IgnoreCase);
	}

	static bool IsSignWithText(const FString& Pkg, const FString& Name)
	{
		if (Pkg.StartsWith(TEXT("/Game/Art/Screens/"), ESearchCase::IgnoreCase)) return false;
		if (!bKeepArsenal2048 && IsArsenalPaint(Pkg)) return true; // fallback: 1024 @ 4x4 if 2048 @ 6x6 is switched off
		return HasAny(Name, {
			TEXT("Sign"), TEXT("Board"), TEXT("Score"), TEXT("Forecast"), TEXT("Queue"),
			TEXT("Banner"), TEXT("Poster"), TEXT("Label"), TEXT("Notice"), TEXT("Menu"), TEXT("Text")
		});
	}

	static bool IsSkyOrFar(const FString& Pkg, const FString& Name)
	{
		return HasAny(Name, { TEXT("Sky"), TEXT("Cloud"), TEXT("Far_"), TEXT("_Far"), TEXT("Horizon"), TEXT("Backdrop"), TEXT("Distant"), TEXT("Earth") })
			|| Pkg.Contains(TEXT("/Sky/"), ESearchCase::IgnoreCase);
	}

	static bool IsMaskOrLinear(const UTexture* Tex, const FString& Name)
	{
		if (Tex->CompressionSettings == TC_Normalmap) return false;
		if (Tex->CompressionSettings == TC_Masks || Tex->CompressionSettings == TC_Grayscale || Tex->CompressionSettings == TC_Alpha) return true;
		if (!Tex->SRGB && !Name.Equals(TEXT("T_Noise"), ESearchCase::IgnoreCase)) return true;
		return HasAny(Name, { TEXT("_ORM"), TEXT("_Mask"), TEXT("Mask_"), TEXT("_Rough"), TEXT("_Metal"), TEXT("_Alpha"), TEXT("_Opacity"), TEXT("T_rest") });
	}

	static bool IsBigScreen(const FString& Name)
	{
		return StartsWithAny(Name, { TEXT("title-"), TEXT("photo-"), TEXT("side-"), TEXT("minimap-"), TEXT("map-"), TEXT("race-") });
	}

	static bool IsBigCrowdAtlas(const FString& Name)
	{
		return HasAny(Name, {
			TEXT("King"), TEXT("Van"), TEXT("Giant"), TEXT("Captain"), TEXT("Shark"),
			TEXT("Leader"), TEXT("Boss"), TEXT("Shirts"), TEXT("Suit"), TEXT("faces")
		});
	}

	static int32 WantedMaxSize(const UTexture* Tex, const FString& Pkg, const FString& Name, bool bCar, bool bSign, bool bSkyFar, bool bMask)
	{
		if (Name.Equals(TEXT("T_Noise"), ESearchCase::IgnoreCase)) return 0;

		if (Pkg.StartsWith(TEXT("/Game/Art/Screens/"), ESearchCase::IgnoreCase))
		{
			// The title is the first thing anybody sees: the photo ("title"), its car and the sheets with several pictures each stay as they are.
			if (Name.StartsWith(TEXT("title"), ESearchCase::IgnoreCase)) return 0;
			// Multi-frame UI strips (NoMipmaps) stay at 1024 so individual cells don't shrink too small.
			if (Tex->MipGenSettings == TMGS_NoMipmaps) return 1024;
			return IsBigScreen(Name) ? 1024 : 512;
		}

		if (Pkg.StartsWith(TEXT("/Game/Art/Effects/"), ESearchCase::IgnoreCase))
		{
			// Flipbook effect sheets (Flame, Boom, Foam_Front, Smoke_Puff) stay 1024 so individual cells stay crisp up close.
			return 1024;
		}

		if (bSign) return 1024;
		// Player car color stays 1024 @ 4x4; car linear masks/ORM/roughness and normal maps cap at 512.
		if (bCar) return (bMask || (bCapCarNormals && Tex->CompressionSettings == TC_Normalmap)) ? 512 : 1024;
		if (bSkyFar || bMask || Tex->CompressionSettings == TC_Normalmap) return 512;

		if (bCapDrivers512 && StartsWithAny(Pkg, {
			TEXT("/Game/Art/Drivers/"),
			TEXT("/Game/Art/Driver/"),
			TEXT("/Game/Art/Rider/"),
			TEXT("/Game/Art/Race/Riders/")
		}))
		{
			return 512;
		}

		if (bCapSmallCrowd512 && Pkg.StartsWith(TEXT("/Game/Art/Crowd/"), ESearchCase::IgnoreCase) && !IsBigCrowdAtlas(Name))
		{
			return 512;
		}

		if (bKeepArsenal2048 && IsArsenalPaint(Pkg)) return 2048; // shared close-up weapons atlas (BeachBall face, "CHUM CHUM", "QUACK SNACKS", "05", gauges)
		if (Name.Equals(TEXT("wheel_of_misfortune_color"), ESearchCase::IgnoreCase)) return 1024; // 4096 hero wheel atlas with 12 close-up icons & text
		if (StartsWithAny(Pkg, {
			TEXT("/Game/Art/Props/"),
			TEXT("/Game/Art/Items/"),
			TEXT("/Game/Art/Pieces/"),
			TEXT("/Game/Art/Plants/"),
			TEXT("/Game/Art/Water/"),
			TEXT("/Game/Art/Parts/weapons/"),
			TEXT("/Game/Art/Parts/race_"),
			TEXT("/Game/Art/Race/Items/"),
			TEXT("/Game/Art/Race/Seagull/")
		}))
		{
			return 512;
		}

		// Large atlases (Crowd bosses/sheets, Parts/round, Parts/merged, Maps, Map, Race/Tracks) cap at 1024.
		return 1024;
	}

	static void Tune(UTexture* Tex, const FString& Pkg)
	{
		const FString Name = Tex->GetName();
		if (IsDataTexture(Tex, Name)) return;

		const bool bCar = IsPlayerCar(Pkg);
		const bool bSign = IsSignWithText(Pkg, Name);
		const bool bSkyFar = Tex->LODGroup == TEXTUREGROUP_Skybox || IsSkyOrFar(Pkg, Name);
		const bool bMask = IsMaskOrLinear(Tex, Name);
		const bool bNormal = Tex->CompressionSettings == TC_Normalmap;

		bool bChanged = false;

		if (!bNormal)
		{
			const bool bEffects = Pkg.StartsWith(TEXT("/Game/Art/Effects/"), ESearchCase::IgnoreCase);
			ETextureCompressionQuality WantedQ = TCQ_High; // 6x6 default for colors & UI screens
			if (bSign || bEffects || (bCar && !bMask))
			{
				WantedQ = TCQ_Highest; // 4x4 for signs with text, Art/Effects shape sheets, and player's car paint
			}
			else if (bSkyFar || (bMask && !bCar))
			{
				WantedQ = TCQ_Medium; // 8x8 for sky, far things and masks/ORM (car T_rest stays 6x6)
			}

			if (Tex->CompressionQuality != WantedQ)
			{
				Tex->CompressionQuality = WantedQ;
				bChanged = true;
			}
			if (WantedQ == TCQ_Highest) ++Count4x4;
			else if (WantedQ == TCQ_Medium) ++Count8x8;
			else ++Count6x6;
		}

		int32 Cap = WantedMaxSize(Tex, Pkg, Name, bCar, bSign, bSkyFar, bMask);
		// TEXTUREGROUP_World is clamped to 1024 in [IOS DeviceProfile]; move 2048 hero atlases to TEXTUREGROUP_Project01 (MaxLODSize=2048).
		if (Cap > 1024 && Tex->LODGroup != TEXTUREGROUP_Project01 && !Pkg.StartsWith(TEXT("/Game/Art/Screens/"), ESearchCase::IgnoreCase))
		{
			Tex->LODGroup = TEXTUREGROUP_Project01;
			bChanged = true;
		}
		// Unreal only halves. A page of 1600 with a limit of 1024 would end at 800, so it may stay one step bigger rather than get blurry.
		if (Cap > 0 && Pkg.StartsWith(TEXT("/Game/Art/Screens/"), ESearchCase::IgnoreCase))
		{
			int32 Side = int32(FMath::Max(Tex->Source.GetSizeX(), Tex->Source.GetSizeY()));
			// Whatever fills the screen or most of it (photos, the cards after a round, the logo) keeps at least 1000 of the phone's 2868 points.
			const int32 Least = Side >= 1400 ? 1000 : Cap * 9 / 10;
			while (Side > Cap && Side / 2 >= Least) Side /= 2;
			Cap = FMath::Max(Cap, Side);
		}
		if (Cap > 0 && (Tex->MaxTextureSize == 0 || Tex->MaxTextureSize > Cap))
		{
			Tex->MaxTextureSize = Cap;
			bChanged = true;
			++CountCapped;
		}

		if (bChanged)
		{
			Tex->ClearAllCachedCookedPlatformData();
			++Touched;
			if (Touched == 1 || Touched % 250 == 0)
			{
				UE_LOG(LogTemp, Display, TEXT("PhoneTextures: %d adjusted (4x4=%d, 6x6=%d, 8x8=%d, capped=%d)"), Touched, Count4x4, Count6x6, Count8x8, CountCapped);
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
		UE_LOG(LogTemp, Display, TEXT("PhoneTextures: on"));
		FCoreUObjectDelegates::OnEndLoadPackage.AddLambda([](const FEndLoadPackageContext& Loaded)
		{
			for (UPackage* Package : Loaded.LoadedPackages)
			{
				if (!Package || !Package->GetName().StartsWith(TEXT("/Game/"))) continue;
				const FString Pkg = Package->GetName();
				ForEachObjectWithPackage(Package, [&Pkg](UObject* O)
				{
					if (UTexture* Tex = Cast<UTexture>(O)) Tune(Tex, Pkg);
					return true;
				}, false);
			}
		});
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
#endif
