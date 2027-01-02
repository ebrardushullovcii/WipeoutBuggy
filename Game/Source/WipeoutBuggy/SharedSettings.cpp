#include "SharedSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace SharedSettingsLocal
{
	using EOwner = FSharedSettings::EOwner;
	constexpr int32 Owners = int32(EOwner::Count);
	static const TCHAR* const OwnerNames[Owners] = { TEXT("the phone's heat"), TEXT("Fast mode"), TEXT("sun shadows"), TEXT("soft spots"), TEXT("speed switches"), TEXT("low quality"), TEXT("look 1"), TEXT("TSR pair"), TEXT("race feel"), TEXT("phone cores"), TEXT("low card memory") };
	static const FName Tag(TEXT("WipeoutShared"));

	/** Which of two values costs less. */
	enum class EPrice : uint8
	{
		/** No value is the cheaper one: the first owner wins. */
		None,
		Lower,
		Higher,
		/** Lower is cheaper, but below zero means "as many as the engine likes", which is the most. */
		LowerAndBelowZeroIsMost,
	};

	/**
	 * Only the settings that two owners can want differently need a line here.
	 * Left out on purpose, because they pick a way of doing things and not a price: r.AntiAliasingMethod, r.Shadow.Virtual.Enable,
	 * r.Shadow.CSMCaching, r.Shadow.CSMShadowDepthReuse and its SeparateDynamic, DynamicInterval and DynamicCascadeMask, r.AllowOcclusionQueries,
	 * r.HZBOcclusion, r.InstanceCulling.OcclusionCull, r.GTSyncType and r.Water.SingleLayer.Reflection. Each of those belongs to a set that only
	 * works together, so the whole set comes from the first owner.
	 */
	static EPrice PriceOf(const FString& Setting)
	{
		static const TMap<FString, EPrice> Prices =
		{
			{ TEXT("r.ShadowQuality"), EPrice::Lower },
			{ TEXT("r.ContactShadows"), EPrice::Lower },
			{ TEXT("r.Shadow.DistanceScale"), EPrice::Lower },
			{ TEXT("r.Shadow.CSM.MaxCascades"), EPrice::Lower },
			{ TEXT("r.Shadow.MaxCSMResolution"), EPrice::Lower },
			{ TEXT("r.Shadow.RadiusThreshold"), EPrice::Higher },
			{ TEXT("r.Shadow.CSMShadowDepthReuse.Interval"), EPrice::Higher },
			{ TEXT("r.Shadow.Virtual.Cache.FramesStaticThreshold"), EPrice::Higher },
			{ TEXT("r.AmbientOcclusionLevels"), EPrice::LowerAndBelowZeroIsMost },
			{ TEXT("r.AmbientOcclusionMipLevelFactor"), EPrice::Higher },
			{ TEXT("r.AnisotropicMaterials"), EPrice::Lower },
			{ TEXT("r.BloomQuality"), EPrice::Lower },
			{ TEXT("r.SSR.Quality"), EPrice::Lower },
			{ TEXT("r.SSR.HalfResSceneColor"), EPrice::Higher },
			{ TEXT("r.SceneColorFormat"), EPrice::Lower },
			{ TEXT("r.ScreenPercentage"), EPrice::Lower },
			{ TEXT("r.SeparateTranslucencyScreenPercentage"), EPrice::Lower },
			{ TEXT("r.TSR.History.ScreenPercentage"), EPrice::Lower },
			{ TEXT("r.TSR.History.UpdateQuality"), EPrice::Lower },
			{ TEXT("r.TSR.RejectionAntiAliasingQuality"), EPrice::Lower },
			{ TEXT("r.TSR.ShadingRejection.Flickering"), EPrice::Lower },
			{ TEXT("r.TSR.ReprojectionField"), EPrice::Lower },
			{ TEXT("r.TSR.Resurrection"), EPrice::Lower },
			{ TEXT("r.TSR.LensDistortion"), EPrice::Lower },
			{ TEXT("r.Tonemapper.Quality"), EPrice::Lower },
			{ TEXT("r.Tonemapper.GrainQuantization"), EPrice::Lower },
			{ TEXT("r.LUT.Size"), EPrice::Lower },
			{ TEXT("r.TranslucencyLightingVolume"), EPrice::Lower },
			{ TEXT("r.TranslucencyLightingVolume.Blur"), EPrice::Lower },
			{ TEXT("r.TranslucencyLightingVolume.Dim"), EPrice::Lower },
			{ TEXT("r.PostProcessing.QuarterResolutionDownsample"), EPrice::Higher },
			{ TEXT("r.Downsample.Quality"), EPrice::Lower },
			{ TEXT("r.FastBlurThreshold"), EPrice::Lower },
			{ TEXT("r.Water.SingleLayer.SSRTAA"), EPrice::Lower },
			{ TEXT("r.LightFunctionAtlas"), EPrice::Lower },
			{ TEXT("r.LightFunctionQuality"), EPrice::Lower },
			{ TEXT("r.GPUParticle.Simulate"), EPrice::Lower },
			{ TEXT("fx.NiagaraComponentsEnabled"), EPrice::Lower },
			{ TEXT("r.SkyAtmosphere.EditorNotifications"), EPrice::Lower },
			{ TEXT("r.VolumetricFog"), EPrice::Lower },
			{ TEXT("r.VolumetricCloud"), EPrice::Lower },
			{ TEXT("r.VRS.EnableSoftware"), EPrice::Higher },
			{ TEXT("r.VRS.ContrastAdaptiveShading"), EPrice::Higher },
			{ TEXT("r.Nanite.SoftwareVRS"), EPrice::Higher },
			{ TEXT("r.Nanite.MaxPixelsPerEdge"), EPrice::Higher },
			{ TEXT("r.StaticMeshLODDistanceScale"), EPrice::Higher },
			{ TEXT("r.ViewDistanceScale"), EPrice::Lower },
			{ TEXT("r.NumBufferedOcclusionQueries"), EPrice::Higher },
			{ TEXT("r.Water.SingleLayer.Reflection.DownsampleFactor"), EPrice::Higher },
			{ TEXT("r.Water.SingleLayer.RefractionDownsampleFactor"), EPrice::Higher },
			{ TEXT("wb.CrowdLodScale"), EPrice::Lower },
			{ TEXT("wb.MergedLodScale"), EPrice::Lower },
			{ TEXT("wb.CrowdShadowLod"), EPrice::Lower },
			{ TEXT("r.Streaming.PoolSize"), EPrice::Lower },
			{ TEXT("r.Streaming.MipBias"), EPrice::Higher },
			{ TEXT("r.Streaming.LimitPoolSizeToVRAM"), EPrice::Higher },
			{ TEXT("r.Streaming.AmortizeCPUToGPUCopy"), EPrice::Higher },
			{ TEXT("r.Tonemapper.Sharpen"), EPrice::Lower },
		};
		const EPrice* Found = Prices.Find(Setting);
		return Found ? *Found : EPrice::None;
	}

	struct FSetting
	{
		/** The player's own value, from before the first wish, and who had set it. */
		FString OwnValue;
		EConsoleVariableFlags OwnSetBy = ECVF_SetByConstructor;
		/** The highest rank a wish was written with. */
		EConsoleVariableFlags WrittenAs = ECVF_SetByCode;
		bool bWritten = false;
		bool bWants[Owners] = {};
		FString Wish[Owners];

		bool AnyWish() const { for (const bool bOne : bWants) if (bOne) return true; return false; }
	};

	static TMap<FString, FSetting> Settings;
	static TSet<FString> Waiting;
	/** What a setting was before the player first set it in F1. */
	static TMap<FString, FString> Untouched;
	static int32 Holds = 0;

	static bool AsNumber(const FString& Text, double& Out)
	{
		if (Text.Equals(TEXT("true"), ESearchCase::IgnoreCase)) { Out = 1.0; return true; }
		if (Text.Equals(TEXT("false"), ESearchCase::IgnoreCase)) { Out = 0.0; return true; }
		if (!FCString::IsNumeric(*Text)) return false;
		Out = FCString::Atod(*Text);
		return true;
	}

	/** "0.03" and "0.030000" are the same value. */
	static bool Same(const FString& A, const FString& B)
	{
		double NumA = 0.0, NumB = 0.0;
		if (AsNumber(A, NumA) && AsNumber(B, NumB)) return FMath::IsNearlyEqual(NumA, NumB, 1.e-6);
		return A.Equals(B, ESearchCase::IgnoreCase);
	}

	/** The wish that wins: the cheapest, or the first owner's where none is cheaper. INDEX_NONE without a wish. */
	static int32 Winner(const FString& Name, const FSetting& S)
	{
		int32 Best = INDEX_NONE;
		double BestCost = 0.0;
		EPrice Price = PriceOf(Name);
		for (int32 i = 0; i < Owners && Price != EPrice::None; ++i)
		{
			double Unused = 0.0;
			if (S.bWants[i] && !AsNumber(S.Wish[i], Unused)) Price = EPrice::None;
		}
		for (int32 i = 0; i < Owners; ++i)
		{
			if (!S.bWants[i]) continue;
			if (Price == EPrice::None) return i;
			double Cost = 0.0;
			AsNumber(S.Wish[i], Cost);
			if (Price == EPrice::Higher) Cost = -Cost;
			else if (Price == EPrice::LowerAndBelowZeroIsMost && Cost < 0.0) Cost = TNumericLimits<double>::Max();
			if (Best == INDEX_NONE || Cost < BestCost) { Best = i; BestCost = Cost; }
		}
		return Best;
	}

	/**
	 * Unreal writes the quality levels into the player's settings file when the game ends, as they are at that moment. A level that is only held for a
	 * wish, like F1's "Overall quality preset", would be the player's own level at the next start. So the player's own go into the file again afterwards.
	 */
	static void KeepOwnQualityInFile()
	{
		if (!GConfig) return;
		FString Kept;
		for (const TPair<FString, FSetting>& Pair : Settings)
		{
			// Only what Unreal wrote there, and wrote differently. Nothing is added to a file that never held a quality.
			FString Saved;
			if (!Pair.Key.StartsWith(TEXT("sg.")) || !GConfig->GetString(TEXT("ScalabilityGroups"), *Pair.Key, Saved, GGameUserSettingsIni)) continue;
			if (Same(Saved, Pair.Value.OwnValue)) continue;
			GConfig->SetString(TEXT("ScalabilityGroups"), *Pair.Key, *Pair.Value.OwnValue, GGameUserSettingsIni);
			Kept += FString::Printf(TEXT("%s%s %s and not %s"), Kept.IsEmpty() ? TEXT("") : TEXT(", "), *Pair.Key, *Pair.Value.OwnValue, *Saved);
		}
		if (Kept.IsEmpty()) return;
		GConfig->Flush(false, GGameUserSettingsIni);
		UE_LOG(LogTemp, Display, TEXT("SharedSettings: the game ended with quality levels held for a wish, so the player's own went back into the settings file: %s"), *Kept);
	}

	static void WorkOut(const FString& Name)
	{
		FSetting* S = Settings.Find(Name);
		if (!S) return;
		IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(*Name);
		if (!Var) { Settings.Remove(Name); return; }
		const int32 Won = Winner(Name, *S);
		if (Won != INDEX_NONE)
		{
			const EConsoleVariableFlags Now = EConsoleVariableFlags(Var->GetFlags() & ECVF_SetByMask);
			const EConsoleVariableFlags As = Now > ECVF_SetByCode ? Now : ECVF_SetByCode;
			if (!S->bWritten || !Same(Var->GetString(), S->Wish[Won]))
			{
				Var->Set(*S->Wish[Won], As, Tag);
				S->bWritten = true;
				if (As > S->WrittenAs) S->WrittenAs = As;
			}
			return;
		}
		// Nobody wants anything any more: the player's own value comes back.
		if (S->bWritten)
		{
			// Unreal remembers who set what, so taking our value away brings back what lies under it, with its rank.
			Var->Unset(ECVF_SetByConsole, Tag);
			Var->Unset(ECVF_SetByCode, Tag);
			// But it keeps only one value for everything set from code. If something else had set this from code before the first wish, ours went into
			// its place and nothing was taken away just now: then the value is still held at our rank, and it's put back by hand.
			const EConsoleVariableFlags Now = EConsoleVariableFlags(Var->GetFlags() & ECVF_SetByMask);
			if (Now >= S->WrittenAs && !Same(Var->GetString(), S->OwnValue)) Var->Set(*S->OwnValue, Now);
			// A quality group (sg.) comes back without a word to the settings that hang on it, and they'd stay where the wish had put them.
			// Setting it to the value it now has tells them.
			else if (Var->TestFlags(ECVF_ScalabilityGroup)) Var->Set(*Var->GetString(), Now);
		}
		Settings.Remove(Name);
	}

	static void Changed(const FString& Name)
	{
		if (Holds > 0) Waiting.Add(Name);
		else WorkOut(Name);
	}
}

void FSharedSettings::Want(EOwner Owner, const TCHAR* Setting, const FString& Value)
{
	using namespace SharedSettingsLocal;
	const FString Name(Setting);
	FSetting* S = Settings.Find(Name);
	if (!S)
	{
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Setting);
		if (!Var)
		{
			UE_LOG(LogTemp, Warning, TEXT("SharedSettings: %s wants %s, which doesn't exist"), OwnerNames[int32(Owner)], Setting);
			return;
		}
		static const FDelegateHandle AtTheEnd = FCoreDelegates::OnPreExit.AddStatic(&KeepOwnQualityInFile);
		S = &Settings.Add(Name);
		S->OwnValue = Var->GetString();
		S->OwnSetBy = EConsoleVariableFlags(Var->GetFlags() & ECVF_SetByMask);
	}
	const int32 i = int32(Owner);
	if (S->bWants[i] && S->Wish[i] == Value) return;
	S->bWants[i] = true;
	S->Wish[i] = Value;
	Changed(Name);
}

void FSharedSettings::Drop(EOwner Owner, const TCHAR* Setting)
{
	using namespace SharedSettingsLocal;
	const FString Name(Setting);
	FSetting* S = Settings.Find(Name);
	const int32 i = int32(Owner);
	if (!S || !S->bWants[i]) return;
	S->bWants[i] = false;
	S->Wish[i].Reset();
	Changed(Name);
}

void FSharedSettings::DropAll(EOwner Owner)
{
	using namespace SharedSettingsLocal;
	const int32 i = int32(Owner);
	TArray<FString> Mine;
	for (TPair<FString, FSetting>& Pair : Settings)
	{
		if (!Pair.Value.bWants[i]) continue;
		Pair.Value.bWants[i] = false;
		Pair.Value.Wish[i].Reset();
		Mine.Add(Pair.Key);
	}
	for (const FString& Name : Mine) Changed(Name);
}

FString FSharedSettings::Own(const TCHAR* Setting, const TCHAR* Fallback)
{
	if (const SharedSettingsLocal::FSetting* S = SharedSettingsLocal::Settings.Find(Setting)) return S->OwnValue;
	const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Setting);
	return Var ? Var->GetString() : FString(Fallback);
}

void FSharedSettings::SetOwn(const TCHAR* Setting, const FString& Value)
{
	using namespace SharedSettingsLocal;
	const FString Name(Setting);
	IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Setting);
	if (!Var) return;
	if (!Untouched.Contains(Name)) Untouched.Add(Name, Own(Setting, TEXT("")));
	// Everybody lets go for a moment, so that the new value becomes the one that comes back when they're done.
	FSetting Before;
	if (FSetting* S = Settings.Find(Name))
	{
		Before = *S;
		for (bool& bOne : S->bWants) bOne = false;
		WorkOut(Name);
	}
	if (Same(Value, Untouched.FindRef(Name)))
	{
		// Back to what it was. Then nothing of the player's stays on it, so that it follows the picture quality again.
		Untouched.Remove(Name);
		Var->Unset(ECVF_SetByCode, NAME_None);
		if (!Same(Var->GetString(), Value)) Var->Set(*Value, ECVF_SetByCode);
	}
	else Var->Set(*Value, ECVF_SetByCode);
	for (int32 i = 0; i < Owners; ++i) if (Before.bWants[i]) Want(EOwner(i), Setting, Before.Wish[i]);
}

bool FSharedSettings::IsByHand(const TCHAR* Setting)
{
	const FString* Was = SharedSettingsLocal::Untouched.Find(Setting);
	return Was && !SharedSettingsLocal::Same(*Was, Own(Setting, TEXT("")));
}

FSharedSettings::FHold::FHold()
{
	++SharedSettingsLocal::Holds;
}

FSharedSettings::FHold::~FHold()
{
	using namespace SharedSettingsLocal;
	if (--Holds > 0) return;
	// Working one out can't add to the list: nothing in here asks for a wish.
	const TArray<FString> Names = Waiting.Array();
	Waiting.Reset();
	for (const FString& Name : Names) WorkOut(Name);
}

int32 FSharedSettings::Held()
{
	return SharedSettingsLocal::Settings.Num();
}

FString FSharedSettings::Summary()
{
	using namespace SharedSettingsLocal;
	if (Settings.IsEmpty()) return TEXT("None, all are the player's own");
	int32 Count[Owners] = {};
	for (const TPair<FString, FSetting>& Pair : Settings) for (int32 i = 0; i < Owners; ++i) Count[i] += Pair.Value.bWants[i];
	FString Out = FString::Printf(TEXT("%d held"), Settings.Num());
	for (int32 i = 0; i < Owners; ++i) if (Count[i]) Out += FString::Printf(TEXT(", %s %d"), OwnerNames[i], Count[i]);
	return Out;
}

void FSharedSettings::Picture(TMap<FString, FString>& Live, TMap<FString, FString>& Wanted)
{
	using namespace SharedSettingsLocal;
	const auto Read = [&Live](const FString& Name)
	{
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(*Name);
		Live.Add(Name, Var ? Var->GetString() : FString(TEXT("missing")));
	};
	for (const TCHAR* Name : {
		TEXT("sg.ResolutionQuality"), TEXT("sg.ViewDistanceQuality"), TEXT("sg.AntiAliasingQuality"), TEXT("sg.ShadowQuality"),
		TEXT("sg.GlobalIlluminationQuality"), TEXT("sg.ReflectionQuality"), TEXT("sg.PostProcessQuality"), TEXT("sg.TextureQuality"),
		TEXT("sg.EffectsQuality"), TEXT("sg.FoliageQuality"), TEXT("sg.ShadingQuality"), TEXT("r.ScreenPercentage"),
		TEXT("t.MaxFPS"), TEXT("r.VSync"), TEXT("r.FullScreenMode"), TEXT("r.AntiAliasingMethod"), TEXT("r.TSR.History.ScreenPercentage"),
		TEXT("r.TSR.History.UpdateQuality"), TEXT("r.TSR.ShadingRejection.Flickering"), TEXT("r.TSR.Resurrection"),
		TEXT("r.TSR.ReprojectionField"), TEXT("r.TSR.RejectionAntiAliasingQuality"), TEXT("r.TSR.AsyncCompute"),
		TEXT("r.VRS.NaniteEmitGBuffer"), TEXT("r.Nanite.Streaming.GPURequestsBufferMinSize"), TEXT("r.AmbientOcclusionLevels"),
		TEXT("r.HZBOcclusion"), TEXT("r.AllowOcclusionQueries"), TEXT("r.InstanceCulling.OcclusionCull"), TEXT("r.GTSyncType"),
		TEXT("r.Shadow.Virtual.Enable"), TEXT("r.Shadow.CSMShadowDepthReuse"), TEXT("r.Shadow.CSMShadowDepthReuse.SeparateDynamic")
	}) Read(Name);
	for (const TPair<FString, FSetting>& Pair : Settings)
	{
		const int32 Best = Winner(Pair.Key, Pair.Value);
		if (Best == INDEX_NONE) continue;
		Read(Pair.Key);
		Wanted.Add(Pair.Key, Pair.Value.Wish[Best]);
	}
}

void FSharedSettings::Tell()
{
	using namespace SharedSettingsLocal;
	TArray<FString> Lines;
	Lines.Add(Summary());
	TArray<FString> Names;
	Settings.GetKeys(Names);
	Names.Sort();
	for (const FString& Name : Names)
	{
		const FSetting& S = Settings[Name];
		FString Wishes;
		for (int32 i = 0; i < Owners; ++i) if (S.bWants[i]) Wishes += FString::Printf(TEXT("%s%s wants %s"), Wishes.IsEmpty() ? TEXT("") : TEXT(", "), OwnerNames[i], *S.Wish[i]);
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(*Name);
		Lines.Add(FString::Printf(TEXT("%s is %s | the player's own %s | %s"), *Name, Var ? *Var->GetString() : TEXT("?"), *S.OwnValue, *Wishes));
	}
	for (const FString& Line : Lines) UE_LOG(LogTemp, Display, TEXT("SharedSettings: %s"), *Line);
	FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("Logs/SharedSettings.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
