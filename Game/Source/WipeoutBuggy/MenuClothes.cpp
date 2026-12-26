// -MenuTest=clothes: the basic enemies of a map from close by, in the map's own clothes and, with the F1 switch off, in the coast's. It counts what each of the two draws, in the same moment.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "CrowdClothes.h"
#include "Engine/StaticMesh.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "MapTables.h"

void AMenuTest::FillClothes()
{
	/** Everybody the crowd draws right now: how many groups, people and triangles, and whether each wears what the switch says. */
	const auto Count = [this](const TCHAR* When)
	{
		int32 Groups = 0, People = 0, Wrong = 0, Dressed = 0; int64 Triangles = 0;
		TInlineComponentArray<UInstancedStaticMeshComponent*> All(Round->Crowd());
		for (const UInstancedStaticMeshComponent* C : All)
		{
			const UStaticMesh* Mesh = C->GetStaticMesh();
			if (!Mesh || !Mesh->GetPathName().StartsWith(TEXT("/Game/Art/Crowd/"))) continue;
			const FString Who = Mesh->GetName().LeftChop(2);
			const bool bClothes = FCrowdClothes::IsClothes(Who);
			// The map may dress only some looks, and the boss has a separate switch.
			Wrong += bClothes ? FCrowdClothes::IsLeftOut(Who) : FCrowdClothes::For(Who) != Who;
			// Hidden ones wait far below the map.
			int32 Here = 0;
			FTransform At;
			for (int32 i = 0; i < C->GetInstanceCount(); ++i) Here += C->GetInstanceTransform(i, At, true) && At.GetLocation().Z > -50000.;
			if (!Here || !C->IsVisible() || C->bHiddenInGame) continue;
			++Groups; People += Here; Triangles += int64(Here) * Mesh->GetNumTriangles(0);
			if (bClothes) Dressed += Here;
		}
		UE_LOG(LogTemp, Display, TEXT("MENU: %s: %d groups, %d models, %lld triangles, %d in the map's own clothes, %d groups in the wrong ones"), When, Groups, People, Triangles, Dressed, Wrong);
		return !Wrong && People > 0;
	};
	struct FWho { FName Enemy; int32 Model; };
	/** Side by side on the road, standing still, with the camera in front of them. */
	const auto Row = [this](TArray<FWho> Who, float Wide, float Back, float Height)
	{
		return TFunction<void()>([this, Who, Wide, Back, Height]
		{
			ACrowd* Crowd = Round->Crowd(); const FRoad& Way = Round->Map().Roads[0]; const float Along = Way.Length() * .5f;
			Crowd->Clear();
			for (int32 i = 0; i < Who.Num(); ++i) Crowd->Spawn(Who[i].Enemy, 0, Along, (i - (Who.Num() - 1) * .5f) * Wide, 1.f, 0.f);
			for (int32 i = 0; i < Crowd->Surfers.Num() && i < Who.Num(); ++i) { Crowd->Surfers[i].Model = Who[i].Model; Crowd->Surfers[i].StopUntil = Crowd->Clock() + 1000.; }
			const FVector2f P = Way.At(Along), D = Way.Forward(Along);
			const FVector Mid(P.X, P.Y, Crowd->GroundHere(P) + Height), From = Mid + FVector(D.X, D.Y, 0) * Back + FVector(0, 0, Height * .5f);
			Player->Watch = FTransform((Mid - From).Rotation(), From);
			Round->Car()->PlaceAt(From - FVector(D.X, D.Y, 0) * -1500., FVector(D.X, D.Y, 0));
		});
	};
	const auto Both = [this, Count](const FString& N, TFunction<void()> Do)
	{
		Stops.Add({ N, 3.f, [Do] { FCrowdClothes::Set(true); Do(); }, [this, N, Count]
		{
			// Twice in the same moment, so the two numbers belong to the same crowd.
			const bool bMine = Count(*(N + TEXT(", dressed for the map")));
			FCrowdClothes::Set(false);
			const bool bCoast = Count(*(N + TEXT(", the coast's clothes")));
			FCrowdClothes::Set(true);
			return bMine && bCoast;
		} });
		Stops.Add({ N + TEXT("_coast"), 2.f, [] { FCrowdClothes::Set(false); }, nullptr });
	};
	// A leaning deck would slide whoever stands still out of the picture, so the cruise ship stays level here.
	Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { if (FMapNumber* Lean = FMapTables::Number("Ship", "Lean")) Lean->Value = 0.; Round->bEndlessHealth = true; Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
	// The first picture has to wait until the engine has made its materials.
	Stops.Add({ TEXT("warm_up"), 12.f, Row({ { "Surfer", 0 } }, 150.f, 800.f, 110.f), nullptr, false });
	Both(TEXT("surfers"), Row({ { "Surfer", 0 }, { "Surfer", 1 }, { "Surfer", 2 }, { "Surfer", 3 }, { "Surfer", 4 }, { "Surfer", 5 } }, 150.f, 800.f, 110.f));
	Both(TEXT("noodles"), Row({ { "SurferNoodles", 0 }, { "SurferNoodles", 1 }, { "SurferNoodles", 2 }, { "SurferNoodles", 3 }, { "SurferNoodles", 4 }, { "SurferNoodles", 5 } }, 150.f, 800.f, 110.f));
	Both(TEXT("kitchen"), Row({ { "SurferKitchen", 0 }, { "SurferKitchen", 1 }, { "SurferKitchen", 2 }, { "SurferKitchen", 3 }, { "SurferKitchen", 4 }, { "SurferKitchen", 5 } }, 150.f, 800.f, 110.f));
	Both(TEXT("small"), Row({ { "SmallSurfer", 0 }, { "SmallSurfer", 1 }, { "SmallSurfer", 2 }, { "RubberSurfer", 0 }, { "SurferLeader", 0 } }, 170.f, 750.f, 100.f));
	Both(TEXT("big"), Row({ { "TowerBreaker", 0 }, { "CarHunter", 0 }, { "KiteSurfer", 0 }, { "CrowdCarrier", 0 } }, 330.f, 1300.f, 170.f));
	// A full wave, seen by the driver.
	Both(TEXT("full_wave"), [this]
	{
		Player->Watch.Reset(); Round->Crowd()->Clear();
		const FRoad& Way = Round->Map().Roads[0]; const float From = Way.Length() * .6f; const FVector2f P = Way.At(From), D = -Way.Forward(From);
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(D.X, D.Y, 0));
		static const FName Mix[] = { "Surfer", "Surfer", "SurferNoodles", "Surfer", "SmallSurfer", "Surfer", "SurferKitchen", "RubberSurfer", "Surfer", "SmallSurfer", "TowerBreaker", "Surfer", "CarHunter", "Surfer", "KiteSurfer", "Surfer", "SurferLeader", "Surfer", "CrowdCarrier", "Surfer" };
		for (int32 i = 0; i < 300; ++i) Round->Crowd()->Spawn(Mix[(i * 7) % UE_ARRAY_COUNT(Mix)], 0, From - 10.f - i / 6 * 1.4f, (i % 6 - 2.5f) * 130.f, 1.f, 0.f);
	});
	Stops.Add({ TEXT("back_on"), .5f, [] { FCrowdClothes::Set(true); }, [Count] { return Count(TEXT("switched on again")); }, false });
}
