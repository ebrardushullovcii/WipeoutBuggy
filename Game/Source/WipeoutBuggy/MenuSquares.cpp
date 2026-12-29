// -MenuTest=squares on each defence map. -MenuTest=squarefilm takes a shorter route through the same controls.
#include "MenuTest.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TowerActor.h"
#include "TowerSquares.h"

void AMenuTest::FillSquares()
{
	const bool FilmOnly = Name == TEXT("squarefilm");
	const bool DriveOnly = FParse::Param(FCommandLine::Get(), TEXT("SquareDrive"));
	const bool CardsOnly = FParse::Param(FCommandLine::Get(), TEXT("SquareCards"));
	const auto UI = [this] { return Player->Screens(); };
	const auto Pad = [](int32 I) { return FName(*FString::Printf(TEXT("Pad%d"), I)); };
	const auto Tower = [](int32 I) { return FName(*FString::Printf(TEXT("Tower%d"), I)); };
	const auto Aim = [this, UI](FName Id) { UI()->MouseMoved(UI()->TestSpot(Id) * Player->ViewScale()); };
	const auto Click = [Aim, UI](FName Id) { Aim(Id); UI()->Click(); };
	FRoadMap Map;
	Map.Load(Round->MapName());
	TArray<int32> Sites;
	int32 First = INDEX_NONE, Second = INDEX_NONE;
	for (int32 I = 0; I < Map.OwnSites; ++I) if (TowerSquares::Of(Map.Sites[I]) != TowerSquares::None)
	{
		for (int32 J : Sites) if (Map.Sites[I].Group && Map.Sites[I].Group == Map.Sites[J].Group) { First = J; Second = I; }
		Sites.Add(I);
	}
	Stops.Add({ TEXT("start"), 2.f, [this, CardsOnly]
	{
		Me().UnlockEverything(); Menu->Pick.Map = Round->MapName(); Menu->Pick.Difficulty = "Medium";
		Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		if (CardsOnly) Menu->Pick.Towers = { "WaterCannon", "LifeguardPost", "Whirlpool", "MaxVolume" };
		Menu->StartRound();
	}, [this, Sites, First, Second] { return !Menu->IsOpen() && Sites.Num() >= 6 && First >= 0 && Second >= 0; }, false });
	if (First == INDEX_NONE || Second == INDEX_NONE) return;
	const auto StonesMatch = [this](bool Expected)
	{
		int32 Count = 0;
		for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (const UInstancedStaticMeshComponent* C : All)
			{
				if (!C->GetStaticMesh() || !TowerSquares::IsStone(C->GetStaticMesh()->GetName())) continue;
				if (C->IsVisible() != Expected) return false;
				++Count;
			}
		}
		UE_LOG(LogTemp, Display, TEXT("PLOT old markers: %d meshes, visible %d"), Count, int32(Expected));
		return Count > 0;
	};
	// Use the normal chase camera on an open road while the player can actually drive.
	if (!CardsOnly) Stops.Add({ TEXT("moving"), 2.4f, [this]
	{
		Round->SkipTo(3); Round->StartWave();
	}, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false });
	for (int32 I : Sites)
	{
		if (CardsOnly || (FilmOnly && I != First)) continue;
		Stops.Add({ FString::Printf(TEXT("drive%02d"), Map.Sites[I].Id), FilmOnly ? 3.6f : 1.25f, [this, I, FilmOnly]
		{
			const FTowerSite& S = Round->Map().Sites[I];
			int32 Near = 0;
			for (int32 J = 1; J < S.Near.Num(); ++J) if (S.Near[J].X < S.Near[Near].X) Near = J;
			const FRoad& Road = Round->Map().Roads[Near];
			const float Back = FilmOnly ? 46.f : 15.f;
			const float Along = FMath::Clamp(S.Near[Near].Y - Back, 0.f, Road.Length());
			FVector2f From = Road.At(Along);
			const FVector2f To(S.Where.X, S.Where.Y);
			if (FVector2f::Distance(From, To) < 2000.f) From = Road.At(FMath::Min(S.Near[Near].Y + Back, Road.Length()));
			const FVector Stand(From.X, From.Y, Round->Crowd()->GroundHere(From) + 90.f);
			Round->Car()->PlaceAt(Stand, S.Where - Stand, FilmOnly ? 11.f : 0.f);
			const float Floor = Round->Crowd()->Ground(To, float(S.Where.Z) + 300.f);
			int32 Blocked = 0;
			float Low = MAX_flt, High = -MAX_flt;
			for (int32 X = -3; X <= 3; X += 3) for (int32 Y = -3; Y <= 3; Y += 3)
			{
				const FVector2f Here = To + FVector2f(X, Y).GetRotated(S.Yaw) * 100.f;
				Blocked += !Round->Crowd()->Grid.CanWalk(Here);
				const float Z = Round->Crowd()->Ground(Here, float(S.Where.Z) + 300.f);
				Low = FMath::Min(Low, Z); High = FMath::Max(High, Z);
			}
			UE_LOG(LogTemp, Display, TEXT("PLOT: %d %s road %.1f m centre gap %.1f cm footprint %.1f..%.1f cm blocked %d base %.1f cm"),
				S.Id, TowerSquares::Name(S.Kind), S.Near[Near].X, S.Where.Z - Floor, S.Where.Z - High, S.Where.Z - Low, Blocked, S.Base);
		}, [this, I]
		{
			const auto& S = Round->Map().Sites[I];
			FVector2D At = FVector2D::ZeroVector;
			const bool Seen = Player->ProjectWorldLocationToScreen(S.Where, At);
			UE_LOG(LogTemp, Display, TEXT("PLOT camera: %d projected %d at %.0f %.0f"), S.Id, int32(Seen), At.X, At.Y);
			return Seen && At.X > 0 && At.Y > 0;
		} });
	}
	if (DriveOnly) return;
	Stops.Add({ TEXT("map"), FilmOnly ? 2.4f : 2.f, [this, UI, FilmOnly]
	{
		if (!FilmOnly) Round->Car()->BackToStart();
		Round->SkipTo(12); Round->Xp = 6000; Round->SetBuilding(true);
		UI()->MouseMoved({ 1, 1 });
	}, [this, UI, Sites, Pad, StonesMatch]
	{
		for (int32 I : Sites)
		{
			const auto& S = Round->Map().Sites[I];
			const FBuildSpot Spot = FBuildRules::Check(*Round, FVector2f(S.Where.X, S.Where.Y), "WaterCannon");
			UE_LOG(LogTemp, Display, TEXT("PLOT check: %d ok %d selected %d %s"), S.Id, int32(Spot.bOk), Spot.Square, *Spot.Why);
			if (UI()->TestSpot(Pad(I)).X < 0 || !Spot.bOk || Spot.Square != I) return false;
		}
		return UI()->IsMapOpen() && StonesMatch(false);
	} });
	if (!FilmOnly && !CardsOnly)
	{
		Stops.Add({ TEXT("stones"), .45f, [this] { TowerSquares::bOldStones = true; TowerSquares::ShowStones(GetWorld()); }, [StonesMatch] { return StonesMatch(true); } });
		Stops.Add({ TEXT("clean"), .45f, [this] { TowerSquares::bOldStones = false; TowerSquares::ShowStones(GetWorld()); }, [StonesMatch] { return StonesMatch(false); } });
	}
	const auto Hover = [this, UI, Pad, Aim](int32 I, float Seconds, FString Label)
	{
		Stops.Add({ Label, Seconds, [Aim, Pad, I] { Aim(Pad(I)); }, [this, I, UI]
		{
			const int32 Kind = Round->Map().Sites[I].Kind;
			return UI()->TestSquareText().Contains(TowerSquares::Says(Kind, UI()->InHand())) && !Round->TowerAt(I);
		} });
	};
	if (CardsOnly)
	{
		TSet<int32> Tried;
		for (int32 I : Sites)
		{
			const int32 Kind = Map.Sites[I].Kind;
			if (Tried.Contains(Kind)) continue;
			Tried.Add(Kind);
			const FString Word(TowerSquares::Name(Kind));
			if (Kind == TowerSigns::Flyers || Kind == TowerSigns::Slow)
			{
				const auto Try = [this, I, Click, UI, Hover, Word](FName Card, const TCHAR* Prefix)
				{
					Stops.Add({ FString(Prefix) + TEXT("pick"), .25f, [Click, Card] { Click(Card); }, nullptr, false });
					Hover(I, .65f, FString(Prefix) + Word);
					Stops.Add({ FString(Prefix) + TEXT("drop"), .25f, [UI] { UI()->Press(EKeys::Escape); }, nullptr, false });
				};
				if (Kind == TowerSigns::Flyers) { Try("CardLifeguardPost", TEXT("never")); Try("CardWhirlpool", TEXT("later")); }
				else Try("CardMaxVolume", TEXT("helper"));
			}
			Stops.Add({ TEXT("pick") + Word, .25f, [Click] { Click("CardWaterCannon"); }, nullptr, false });
			Hover(I, .65f, TEXT("before") + Word);
			Stops.Add({ TEXT("place") + Word, .45f, [Click, Pad, I] { Click(Pad(I)); },
				[this, I, Kind] { return Round->TowerAt(I) && TowerSquares::Has(*Round->TowerAt(I), Kind); }, false });
			Stops.Add({ TEXT("after") + Word, .65f, [Click, Tower, I] { Click(Tower(I)); }, [UI] { return UI()->IsBoardOpen(); } });
			Stops.Add({ TEXT("clear") + Word, .35f, [this] { Press(EKeys::Z); }, [this, I] { return !Round->TowerAt(I) && Round->Xp == 6000; }, false });
		}
		return;
	}
	Hover(First, FilmOnly ? 1.7f : .45f, TEXT("plain"));
	Stops.Add({ TEXT("hand"), FilmOnly ? 1.4f : .55f, [Click] { Click("CardWaterCannon"); }, [UI] { return UI()->InHand() == "WaterCannon"; } });
	for (int32 I : Sites) if (!FilmOnly && I != First && I != Second) Hover(I, .4f, FString::Printf(TEXT("hover%02d"), Map.Sites[I].Id));
	Hover(Second, FilmOnly ? 1.7f : .55f, TEXT("second"));
	Hover(First, FilmOnly ? 1.7f : .55f, TEXT("first"));
	const auto Has = [this](int32 Site)
	{
		const ATowerActor* T = Round->TowerAt(Site);
		return T && TowerSquares::Has(*T, Round->Map().Sites[Site].Kind);
	};
	Stops.Add({ TEXT("built"), FilmOnly ? 1.4f : .6f, [Click, Pad, First] { Click(Pad(First)); }, [Has, First] { return Has(First); } });
	Stops.Add({ TEXT("panel"), FilmOnly ? 2.1f : .75f, [Click, Tower, First] { Click(Tower(First)); }, [UI] { return UI()->IsBoardOpen(); } });
	Stops.Add({ TEXT("upgrade"), FilmOnly ? 1.4f : .6f, [this] { Press(EKeys::Q); }, [this, First, Has] { return Has(First) && Round->TowerAt(First)->Tier[0] == 1; } });
	if (!FilmOnly)
	{
		Stops.Add({ TEXT("sale"), .5f, [this] { Press(EKeys::Delete); Press(EKeys::Delete); },
			[this, First, UI, Pad] { return !Round->TowerAt(First) && UI()->TestSpot(Pad(First)).X >= 0; } });
		Stops.Add({ TEXT("undo"), .5f, [this] { Press(EKeys::Z); }, [this, First, Has] { return Has(First) && Round->TowerAt(First)->Tier[0] == 1 && Round->Xp == 5920; } });
	}
	Stops.Add({ TEXT("neighbour"), FilmOnly ? 1.8f : .7f, [this, UI, Click, Pad, Second]
	{
		if (UI()->IsBoardOpen()) UI()->Press(EKeys::Escape);
		Then([Click] { Click("CardFreezer"); });
		Then([Click, Pad, Second] { Click(Pad(Second)); });
	}, [Second, Has] { return Has(Second); } });
	Stops.Add({ TEXT("pair"), FilmOnly ? 2.f : .8f, [this, First, Second, UI]
	{
		FMerged::bAnyRound = true;
		for (int32 I : { First, Second }) if (ATowerActor* T = Round->TowerAt(I))
			while (T->Tier[0] < 6 && Round->PayUpgrade(*T, 0)) {}
		UI()->MouseMoved({ 1, 1 });
	}, [UI] { return UI()->TestSpot("MergeNow").X >= 0; } });
	const auto Joined = [this, First, Second, Has]
	{
		const auto* Whole = Has(First) ? MergedTowers::Whole(*Round, *Round->TowerAt(First)) : nullptr;
		return Whole && Has(Second) && TowerSquares::Has(*Whole, Round->Map().Sites[First].Kind) && TowerSquares::Has(*Whole, Round->Map().Sites[Second].Kind);
	};
	Stops.Add({ TEXT("merge"), 1.f, [this] { Press(EKeys::M); }, Joined });
	Stops.Add({ TEXT("result"), 3.1f, [] {}, [UI, Joined] { return UI()->IsMapOpen() && Joined(); }, true, true });
	Stops.Add({ TEXT("both"), FilmOnly ? 2.f : .65f, [this, UI, First, Second, Click, Tower]
	{
		Click(UI()->TestSpot(Tower(First)).X >= 0 ? Tower(First) : Tower(Second));
	}, [UI, Joined] { return UI()->IsBoardOpen() && Joined(); } });
	if (FilmOnly) return;
	Stops.Add({ TEXT("continued"), 2.f, [this, UI]
	{
		FMerged::bAnyRound = false; Round->SetBuilding(false);
		FRoundSave& Save = FRoundSave::Get();
		Save.Keep(*Round, Me()); Save.Finish(); Save.Leave();
		if (Save.Load(*Round, Me())) { Round->SetBuilding(true); UI()->Opened(); }
	}, [UI, Joined] { return UI()->IsMapOpen() && Joined(); } });
	if (Round->MapName() != "Coast") return;
	FString File;
	if (!FParse::Value(FCommandLine::Get(), TEXT("OldSquares="), File)) return;
	Stops.Add({ TEXT("old"), 2.f, [this, UI, File]
	{
		FString Source;
		TSharedPtr<FJsonObject> Root;
		const TSharedPtr<FJsonObject>* Body = nullptr;
		if (!FFileHelper::LoadFileToString(Source, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Source), Root) || !Root || !Root->TryGetObjectField(TEXT("round"), Body)) return;
		Round->SetBuilding(false);
		if (FRoundSave::Get().LoadOther(*Round, Me(), Body->ToSharedRef())) { Round->SetBuilding(true); UI()->Opened(); }
	}, [this, UI]
	{
		if (!UI()->IsMapOpen() || !FRoundSave::Get().HasGuest()) return false;
		for (int32 I = 0; I < Round->Map().OwnSites; ++I)
		{
			const auto* T = Round->TowerAt(I);
			if (!T || (Round->Map().Sites[I].Kind != INDEX_NONE && !TowerSquares::Has(*T, Round->Map().Sites[I].Kind))) return false;
		}
		return Round->AllTowers().Num() == Round->Map().OwnSites + 1;
	} });
}
