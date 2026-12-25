// -SpeedSwap: what does one material cost? Draw it plain, hide it, or draw another one in its place, and measure the same scene again.
//
//   -SpeedSwap=M_Sea:plain                              everything painted with M_Sea, or with a material made from it, wears Unreal's plain grey
//   -SpeedSwap=MI_W_M_BurpShadow_Picture:hide           every piece that wears it isn't drawn at all
//   -SpeedSwap=M_PropGlass:/Game/Art/Materials/M_Disc   another material in its place, by its path
//   -SpeedSwap=M_Sea:plain+M_Painted:plain              several at once, divided by +
//
// A name is a material's own name or the name of the material it is made from, so "M_Painted" means all 18 paints of the Coast's ground and
// "MI_Ground_Sand" only the sand. It works in the finished game too, because the plain grey is always there, and next to every -SpeedTest.
//
// What it can't tell apart: "plain" also takes the material's movement, holes and see-through away, so a sea that is plain is also a sea
// without its own drawing pass, and a surfer that is plain stands still. "hide" takes the triangles away with the pixels. Pieces appear all
// the time, so it looks twice a second, and a new piece is drawn as it was for that long.
#include "CoreMinimal.h"
#include "Components/MeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "MaterialDomain.h"
#include "Materials/Material.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "UObject/UObjectIterator.h"

namespace SpeedSwapLocal
{
	struct FRule
	{
		FString Name, How;
		bool bHide = false;
		UMaterialInterface* To = nullptr;
		int32 Pieces = 0, Told = -1;
	};
	static TArray<FRule> Rules;

	static FRule* RuleFor(UMaterialInterface* Paint)
	{
		if (!Paint) return nullptr;
		const UMaterial* Parent = Paint->GetBaseMaterial();
		for (FRule& Rule : Rules)
			if (Paint != Rule.To && (Paint->GetName() == Rule.Name || (Parent && Parent->GetName() == Rule.Name))) return &Rule;
		return nullptr;
	}

	static bool Look(float)
	{
		for (TObjectIterator<UMeshComponent> It; It; ++It)
		{
			UMeshComponent* Piece = *It;
			if (!Piece->IsRegistered() || Piece->bHiddenInGame || !Piece->GetWorld() || !Piece->GetWorld()->IsGameWorld()) continue;
			for (int32 i = 0; i < Piece->GetNumMaterials(); ++i)
			{
				FRule* Rule = RuleFor(Piece->GetMaterial(i));
				if (!Rule) continue;
				++Rule->Pieces;
				// Not by its visibility: the game shows a group of pieces again whenever it uses it.
				if (Rule->bHide) { Piece->SetHiddenInGame(true); break; }
				Piece->SetMaterial(i, Rule->To);
			}
		}
		for (FRule& Rule : Rules)
		{
			if (Rule.Pieces == Rule.Told) continue;
			Rule.Told = Rule.Pieces;
			UE_LOG(LogTemp, Display, TEXT("SpeedSwap: %s is %s on %d pieces so far"), *Rule.Name, *Rule.How, Rule.Pieces);
		}
		return true;
	}

	static void Start()
	{
		FString All;
		if (!FParse::Value(FCommandLine::Get(), TEXT("SpeedSwap="), All)) return;
		TArray<FString> Each;
		All.ParseIntoArray(Each, TEXT("+"));
		for (const FString& One : Each)
		{
			FRule Rule;
			if (!One.Split(TEXT(":"), &Rule.Name, &Rule.How) || Rule.Name.IsEmpty())
			{
				UE_LOG(LogTemp, Error, TEXT("SpeedSwap: '%s' isn't <material>:<plain, hide or a path>"), *One);
				continue;
			}
			if (Rule.How.Equals(TEXT("hide"), ESearchCase::IgnoreCase)) Rule.bHide = true;
			else if (Rule.How.Equals(TEXT("plain"), ESearchCase::IgnoreCase)) Rule.To = UMaterial::GetDefaultMaterial(MD_Surface);
			else
			{
				Rule.To = LoadObject<UMaterialInterface>(nullptr, *Rule.How, nullptr, LOAD_NoWarn | LOAD_Quiet);
				if (!Rule.To) { UE_LOG(LogTemp, Error, TEXT("SpeedSwap: there is no material %s, so %s stays as it is"), *Rule.How, *Rule.Name); continue; }
				Rule.To->AddToRoot();
			}
			Rules.Add(Rule);
		}
		if (Rules.Num()) FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Look), 0.5f);
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });
}
