// A page of the F1 menu for what you see on the moon: every group of things on and off, to look at it without them and to measure what they cost.
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TunePanel.h"

namespace MoonLook
{
	/** The map's pieces whose names start with one of these. The names come from art/map-moon/look/pieces.py. */
	static void Each(const UWorld* W, const TArray<const TCHAR*>& Starts, TFunctionRef<void(UStaticMeshComponent&)> Do)
	{
		if (!W) return;
		for (TActorIterator<AArtInstances> It(W); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> All(*It);
			for (UStaticMeshComponent* C : All)
			{
				const FString Name = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
				if (Starts.ContainsByPredicate([&Name](const TCHAR* S) { return Name.StartsWith(S); })) Do(*C);
			}
		}
	}

	struct FGroup { const TCHAR* Name; FName Key; TArray<const TCHAR*> Starts; bool bShown = true; };
	static TArray<FGroup>& Groups()
	{
		static TArray<FGroup> List = {
			{ TEXT("Earth: show"), "MoonEarth", { TEXT("Earth") } },
			{ TEXT("Stars and the milk carton: show"), "MoonStars", { TEXT("Stars"), TEXT("Milk_carton") } },
			{ TEXT("Dust cloud at the edge: show"), "MoonDust", { TEXT("Dust_puff") } },
			{ TEXT("Huge things behind the edge: show"), "MoonHuge", { TEXT("Cheese_grater"), TEXT("Cheese_knife"), TEXT("Cheese_peak"), TEXT("Goldfish_throne"), TEXT("Moon_car"), TEXT("Popcorn_bucket") } },
			{ TEXT("Swan rockets, lever and ski jumper: show"), "MoonLandmarks", { TEXT("Swan_rocket"), TEXT("Lever"), TEXT("Ski_jumper"), TEXT("Black_Run") } },
			{ TEXT("Small things on the ground: show"), "MoonSmall", { TEXT("Beach_towel"), TEXT("Cheese_crumbs"), TEXT("Deck_chair"), TEXT("Mouse_with"), TEXT("Parking_meter"), TEXT("Popcorn_1"), TEXT("Popcorn_2"), TEXT("Sign_stake"), TEXT("Stiff_flag") } } };
		return List;
	}
	static void Apply(const UWorld* W, const FGroup& G) { Each(W, G.Starts, [&G](UStaticMeshComponent& C) { C.SetVisibility(G.bShown); }); }

	/** The edges the ground's material draws on top of its paint, Tools/shaders/moon_ground.hlsl. */
	static bool bSharp = true;
	static void Sharpen(UWorld* W)
	{
		if (!W) return;
		// The ground is an actor of its own, not one of the instances above.
		for (TActorIterator<AActor> It(W); It; ++It)
			It->ForEachComponent<UStaticMeshComponent>(false, [](UStaticMeshComponent* C)
			{
				if (!C->GetStaticMesh() || C->GetStaticMesh()->GetName() != TEXT("Moon_ground")) return;
				for (int32 i = 0; i < C->GetNumMaterials(); ++i)
				{
					UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(C->GetMaterial(i));
					if (!M && bSharp) continue;  // that's what the import set
					if (!M) M = C->CreateAndSetMaterialInstanceDynamic(i);
					if (M) M->SetScalarParameterValue("Sharp", bSharp ? 1.f : 0.f);
				}
			});
	}

	/**
	 * The sky up here is black, so it hardly lights what the sun doesn't reach, and surfers and towers in shade were black shapes. This is the same light from the sky, only stronger, and
	 * less violet than the sky itself, so colours can be told apart. The sun, the shadows' edges and the sky you see stay as they were. In percent of what the import set.
	 */
	static float Shade = 650.f, Violet = 30.f;
	static TWeakObjectPtr<USkyLightComponent> Lamp;
	static float LampWas = 0.f;
	static FLinearColor TintWas;
	static void Lighten(const UWorld* W)
	{
		if (!W || !AMapTricks::IsOn(W, TEXT("Moon"))) return;
		if (!Lamp.IsValid() || Lamp->GetWorld() != W)
		{
			Lamp.Reset();
			for (TActorIterator<ASkyLight> It(W); It; ++It) { Lamp = It->GetLightComponent(); break; }
			if (!Lamp.IsValid()) return;
			LampWas = Lamp->Intensity; TintWas = Lamp->GetLightColor();
		}
		const FLinearColor Plain(1.f, .96f, .42f); // what takes the violet out of this sky
		const float Keep = FMath::Clamp(Violet / 100.f, 0.f, 1.f);
		Lamp->SetIntensity(LampWas * Shade / 100.f);
		Lamp->SetLightColor(TintWas * FMath::Lerp(Plain, FLinearColor::White, Keep));
	}

	static FTunePageMaker Page(TEXT("Moon: what you see"), 7, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		for (int32 i = 0; i < Groups().Num(); ++i)
			P.Switch(Groups()[i].Name, Groups()[i].Key, [i] { return Groups()[i].bShown; }, [Me, i](bool b) { Groups()[i].bShown = b; Apply(Me->World(), Groups()[i]); }).Starts(1).EveryCar();
		P.Switch(TEXT("Sharp edges in the painted ground"), "MoonSharp", [] { return bSharp; }, [Me](bool b) { bSharp = b; Sharpen(Me->World()); }).Starts(1).EveryCar();
		P.Number(TEXT("Light in the shade, 100 is as it was before"), TEXT("%"), "MoonShade", 25, 0, 1000, 0, [] { return double(Shade); }, [Me](double V) { Shade = float(V); Lighten(Me->World()); }).Starts(650).EveryCar();
		P.Number(TEXT("How violet that light is, 100 is as it was before"), TEXT("%"), "MoonShadeViolet", 10, 0, 100, 0, [] { return double(Violet); }, [Me](double V) { Violet = float(V); Lighten(Me->World()); }).Starts(30).EveryCar();
		// What was switched off last time stays off when the map opens again.
		Panel.EveryFrame([Me](float)
		{
			static TWeakObjectPtr<UWorld> Last;
			UWorld* W = Me->World();
			if (Last == W || !AMapTricks::IsOn(W, TEXT("Moon"))) return;
			Last = W;
			Lighten(W);
			for (const FGroup& G : Groups()) if (!G.bShown) Apply(W, G);
			if (!bSharp) Sharpen(W);
		});
	}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Moon")); });
}
