#include "FlatPaint.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "SpeedSwitches.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"

namespace FlatPaintLocal
{
	static bool bOn = false;
	/** What each see-through paint wears instead. Nothing for a paint without a twin, so it's only looked for once. */
	static TMap<TWeakObjectPtr<UMaterialInterface>, TWeakObjectPtr<UMaterialInterface>> Twins;
	struct FWorn
	{
		TWeakObjectPtr<UMeshComponent> Piece;
		int32 Slot = 0;
		TWeakObjectPtr<UMaterialInterface> Was;
	};
	static TArray<FWorn> Worn;
	static FTSTicker::FDelegateHandle Looking;

	static UMaterialInterface* TwinOf(UMaterialInterface* Paint)
	{
		if (!Paint || Paint->GetBlendMode() != BLEND_Translucent || Paint->GetPackage() == GetTransientPackage()) return nullptr;
		if (const TWeakObjectPtr<UMaterialInterface>* Known = Twins.Find(Paint)) return Known->Get();
		const FString Path = Paint->GetPackage()->GetName();
		UMaterialInterface* Twin = Path.EndsWith(TEXT("_Flat")) ? nullptr : LoadObject<UMaterialInterface>(nullptr, *(Path + TEXT("_Flat")), nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (Twin) Twin->AddToRoot(); // one or two small paints, and they come and go with the shots
		Twins.Add(Paint, Twin);
		return Twin;
	}

	/** The pieces are made when their weapon first fires, so this looks again every second while it's on. */
	static bool Look(float)
	{
		const int32 Before = Worn.Num();
		for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
		{
			UInstancedStaticMeshComponent* Piece = *It;
			if (!Piece->IsRegistered() || !Piece->GetWorld() || !Piece->GetWorld()->IsGameWorld()) continue;
			for (int32 i = 0; i < Piece->GetNumMaterials(); ++i)
			{
				UMaterialInterface* Paint = Piece->GetMaterial(i);
				UMaterialInterface* Twin = TwinOf(Paint);
				if (!Twin) continue;
				Worn.Add({ Piece, i, Paint });
				Piece->SetMaterial(i, Twin);
			}
		}
		if (Worn.Num() != Before) UE_LOG(LogTemp, Display, TEXT("FlatPaint: %d groups of dark see-through pieces are drawn without light"), Worn.Num());
		return true;
	}

	static void PutBack()
	{
		int32 Back = 0;
		for (const FWorn& One : Worn)
		{
			UMeshComponent* Piece = One.Piece.Get();
			UMaterialInterface* Was = One.Was.Get();
			// Only if it still wears the twin. Something else may have dressed it since.
			if (Piece && Was && TwinOf(Was) == Piece->GetMaterial(One.Slot)) { Piece->SetMaterial(One.Slot, Was); ++Back; }
		}
		if (Worn.Num() > 0) UE_LOG(LogTemp, Display, TEXT("FlatPaint: off, %d of %d groups wear their lit paint again"), Back, Worn.Num());
		Worn.Reset();
	}

	static void AddSwitch()
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "FlatShadowPictures"; Sw.Category = TEXT("Picture"); Sw.Title = TEXT("Weapons' soft shadows are drawn without light");
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float Val) { FFlatPaint::Set(Val > 0.5f); };
		Sw.bOptimization = false; Sw.bPrice = false; Sw.bInCostMap = false;
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitch); });
}

bool FFlatPaint::IsOn() { return FlatPaintLocal::bOn; }

void FFlatPaint::Set(bool bNow)
{
	using namespace FlatPaintLocal;
	if (bOn == bNow) return;
	bOn = bNow;
	if (!bOn)
	{
		FTSTicker::GetCoreTicker().RemoveTicker(Looking);
		Looking.Reset();
		PutBack();
		return;
	}
	// The twin comes from the weapons' build. Content from before has none, and then this changes nothing.
	if (!LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Props/MI_W_M_BurpShadow_Picture_Flat"), nullptr, LOAD_NoWarn | LOAD_Quiet))
		UE_LOG(LogTemp, Warning, TEXT("FlatPaint: on, but the soft shadow's twin isn't in this content yet. Build the weapons again (build_round.py), it comes with them"));
	Look(0.f);
	Looking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Look), 1.f);
}
