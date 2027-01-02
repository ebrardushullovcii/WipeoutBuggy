// Sightline fade for trees, big plants and flags via MPC_TreeFade. See TreeFade.h.
#include "TreeFade.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "RoundGame.h"
#include "UObject/SoftObjectPath.h"
#include "UObject/UObjectGlobals.h"

namespace TreeFadeLocal
{
	static const TCHAR* MpcPath = TEXT("/Game/Art/Materials/MPC_TreeFade.MPC_TreeFade");
	static const FName ParamEye(TEXT("Eye"));
	static const FName ParamCar(TEXT("Car"));
	static const FName ParamFade(TEXT("Fade"));

	static TWeakObjectPtr<UMaterialParameterCollection> Mpc;
	static bool bTriedLoad = false;
	static bool bParsedCmd = false;
	static int32 CmdOn = -1; // -1 = follow F1, 0 = force off, 1 = force on

	static TWeakObjectPtr<UWorld> CachedWorld;
	static TWeakObjectPtr<ARoundGame> CachedRound;
	static float CurStrength = 0.f;
	static FLinearColor LastEye(0.f, 0.f, 0.f, -1.f);
	static FLinearColor LastCar(0.f, 0.f, 0.f, -1.f);
	static FLinearColor LastFade(-1.f, -1.f, -1.f, -1.f);

	static void ParseCommandLine()
	{
		if (bParsedCmd) return;
		bParsedCmd = true;
		const TCHAR* Cmd = FCommandLine::Get();
		if (FParse::Param(Cmd, TEXT("NoTreeFade"))) CmdOn = 0;
		int32 OnVal = -1;
		if (FParse::Value(Cmd, TEXT("TreeFade="), OnVal)) CmdOn = OnVal > 0 ? 1 : 0;
		float Val = 0.f;
		if (FParse::Value(Cmd, TEXT("TreeFadeStrength="), Val))
			FTreeFade::Strength = FMath::Clamp(Val > 1.f ? Val * 0.01f : Val, 0.f, 1.f);
		if (FParse::Value(Cmd, TEXT("TreeFadeReach="), Val))
			FTreeFade::Reach = FMath::Clamp(Val, 0.5f, 6.f);
	}

	static UMaterialParameterCollectionInstance* GetMpc(UWorld* World)
	{
		if (!World) return nullptr;
		if (!Mpc.IsValid() && !bTriedLoad)
		{
			bTriedLoad = true;
			FString Pkg;
			if (FString(MpcPath).Split(TEXT("."), &Pkg, nullptr) && FPackageName::DoesPackageExist(Pkg))
				Mpc = Cast<UMaterialParameterCollection>(FSoftObjectPath(MpcPath).TryLoad());
		}
		return Mpc.IsValid() ? World->GetParameterCollectionInstance(Mpc.Get()) : nullptr;
	}

	static bool IsBuilding(UWorld* World)
	{
		if (!World) return false;
		if (CachedWorld.Get() != World)
		{
			CachedWorld = World;
			CachedRound.Reset();
			if (const TActorIterator<ARoundGame> It(World); It) CachedRound = *It;
		}
		return CachedRound.IsValid() && CachedRound->IsBuilding();
	}

	static void Push(UMaterialParameterCollectionInstance* Inst, const FLinearColor& EyeVal, const FLinearColor& CarVal, const FLinearColor& FadeVal)
	{
		if (!Inst) return;
		if (!EyeVal.Equals(LastEye, 1e-3f)) { Inst->SetVectorParameterValue(ParamEye, EyeVal); LastEye = EyeVal; }
		if (!CarVal.Equals(LastCar, 1e-3f)) { Inst->SetVectorParameterValue(ParamCar, CarVal); LastCar = CarVal; }
		if (!FadeVal.Equals(LastFade, 1e-4f)) { Inst->SetVectorParameterValue(ParamFade, FadeVal); LastFade = FadeVal; }
	}

	// In the finished game Unreal's own list may not exist yet while the program starts.
	static FDelayedAutoRegisterHelper Hooks(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FTreeFade::Reset(); }); });
}

void FTreeFade::Update(UWorld* World, const FVector& Eye, const FVector& Car, float Dt, bool bRoundMode, bool bCut)
{
	using namespace TreeFadeLocal;
	ParseCommandLine();
	UMaterialParameterCollectionInstance* Inst = GetMpc(World);
	if (!Inst) return;

	const bool bEnabled = CmdOn >= 0 ? (CmdOn > 0) : bOn;
	const bool bBuild = IsBuilding(World);

	float TargetStrength = 0.f;
	float RadiusCm = LastFade.G > 0.f ? LastFade.G : 0.f;
	float NearStartCm = LastFade.B > 0.f ? LastFade.B : 0.f;
	float NearOverCm = LastFade.A > 0.f ? LastFade.A : 0.f;

	if (bBuild)
	{
		// Keep the whole map solid while building towers; hold last radius while Strength ramps smoothly to 0.
		TargetStrength = 0.f;
	}
	else if (!bRoundMode)
	{
		// Races use FLensClear (1.7 m) plus the original near-lens dissolve; no sightline corridor.
		TargetStrength = 1.f;
		RadiusCm = 0.f;
		NearStartCm = 220.f;
		NearOverCm = 330.f;
	}
	else if (bEnabled && Strength > 0.001f)
	{
		TargetStrength = FMath::Clamp(Strength, 0.f, 1.f);
		RadiusCm = FMath::Clamp(Reach * 100.f, 50.f, 800.f);
		// Short near-lens taper (80 cm, 1/3 of the original 240 cm) so trunks/leaves near the lens are either solid or gone.
		NearStartCm = 220.f;
		NearOverCm = 80.f;
	}

	const float SafeDt = FMath::Clamp(Dt, 0.f, 0.1f);
	CurStrength = (bCut || SafeDt <= 0.f) ? TargetStrength : FMath::FInterpTo(CurStrength, TargetStrength, SafeDt, 12.f);
	if (FMath::Abs(CurStrength - TargetStrength) < 0.002f) CurStrength = TargetStrength;
	if (CurStrength <= 0.f) { RadiusCm = NearStartCm = NearOverCm = 0.f; }

	const FLinearColor EyeVal(float(Eye.X), float(Eye.Y), float(Eye.Z), 0.f);
	const FLinearColor CarVal(float(Car.X), float(Car.Y), float(Car.Z), 90.f);
	const FLinearColor FadeVal(CurStrength, RadiusCm, NearStartCm, NearOverCm);
	Push(Inst, EyeVal, CarVal, FadeVal);
}

void FTreeFade::HoldSolid(UWorld* World, float Dt)
{
	using namespace TreeFadeLocal;
	UMaterialParameterCollectionInstance* Inst = GetMpc(World);
	if (!Inst) return;
	const float SafeDt = FMath::Clamp(Dt, 0.f, 0.1f);
	CurStrength = SafeDt > 0.f ? FMath::FInterpTo(CurStrength, 0.f, SafeDt, 12.f) : 0.f;
	if (CurStrength < 0.002f) CurStrength = 0.f;
	const FLinearColor FadeVal(CurStrength, LastFade.G > 0.f ? LastFade.G : 0.f, LastFade.B > 0.f ? LastFade.B : 0.f, LastFade.A > 0.f ? LastFade.A : 0.f);
	if (!FadeVal.Equals(LastFade, 1e-4f)) { Inst->SetVectorParameterValue(ParamFade, FadeVal); LastFade = FadeVal; }
}

bool FTreeFade::IsThere()
{
	FString Pkg;
	return FString(TreeFadeLocal::MpcPath).Split(TEXT("."), &Pkg, nullptr) && FPackageName::DoesPackageExist(Pkg);
}

void FTreeFade::Reset()
{
	using namespace TreeFadeLocal;
	CachedWorld.Reset();
	CachedRound.Reset();
	CurStrength = 0.f;
	LastEye = FLinearColor(0.f, 0.f, 0.f, -1.f);
	LastCar = FLinearColor(0.f, 0.f, 0.f, -1.f);
	LastFade = FLinearColor(-1.f, -1.f, -1.f, -1.f);
}
