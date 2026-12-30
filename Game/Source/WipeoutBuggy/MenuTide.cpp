#include "MenuTest.h"
#include "GameModes.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/AudioComponent.h"
#include "UObject/StrongObjectPtr.h"

void FTideBoard::Play(SMenuScreens& M, const TCHAR* Name, int32 Versions, float Volume)
{
	// Twenty towers would drown everything, so each sound has to wait a moment before it comes again.
	static TMap<FString, double> Last;
	double& Then = Last.FindOrAdd(Name, -1.);
	if (M.Now - Then < .09 && M.Now >= Then) return;
	Then = M.Now;
	const FString File = Versions > 1 ? FString::Printf(TEXT("%s_%02d"), Name, FMath::RandRange(1, Versions)) : FString(Name);
	if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *File, *File), nullptr, LOAD_NoWarn | LOAD_Quiet))
		if (M.Owner.IsValid()) UGameplayStatics::PlaySound2D(M.Owner.Get(), S, FGameSettings::Live.Effects * Volume);
}

namespace
{
	/** Held here and not on the board, so that the browser version needs none of it. */
	TStrongObjectPtr<UAudioComponent> Band_[FTideBoard::Parts];
	void Silence() { for (auto& C : Band_) if (C) { C->Stop(); C.Reset(); } }
}

FTideBoard::~FTideBoard()
{
	if (Live == this) Live = nullptr;
	Silence();
}

void FTideBoard::Band()
{
	static const TCHAR* Names[Parts] = { TEXT("music_build"), TEXT("music_battle_1_groove"), TEXT("music_battle_2_drive"), TEXT("music_battle_3_tune"), TEXT("music_battle_4_wild"), TEXT("music_battle_5_boss") };
	if (bSetup) { float Most = 0; for (float V : Mixed) Most = FMath::Max(Most,V); if (Most <= 0) { Silence(); return; } }
	UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
	if (!World || !GEngine->UseSound()) return;
	for (int I = 0; I < Parts; ++I)
	{
		// All start in the same moment and stay in step. One that isn't wanted is only too quiet to hear.
		if (!Band_[I])
			if (USoundWave* S = LoadObject<USoundWave>(nullptr, *FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), Names[I], Names[I]), nullptr, LOAD_NoWarn | LOAD_Quiet))
				if (UAudioComponent* C = UGameplayStatics::SpawnSound2D(World, S, .0001f, 1.f, 0.f, nullptr, true, false)) { C->bIsUISound = true; Band_[I].Reset(C); }
		if (Band_[I]) Band_[I]->SetVolumeMultiplier(FMath::Max(Mixed[I] * Tunes * FGameSettings::Live.Music, .0001f));
	}
}

void SMenuScreens::MouseUp()
{
	bDragging = false;
	if (Page == EMenu::Defense && Defense && !bAsking) Defense->LetGo(*this);
}

void AMenuTest::FillTide()
{
	if (Name == TEXT("tidewin") || Name == TEXT("tidelose")) { FillTideGame(Name == TEXT("tidewin")); return; }
	const auto Open = [this] { return Menu->Current() == EMenu::Defense && Menu->Defense.IsValid(); };
	const auto Go = [this](FName Id) { return TFunction<void()>([this,Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		return TFunction<void()>([this,X,Y]
		{
			Then([this,X,Y] { Menu->MouseMoved(FVector2f(X+(Menu->W-1920)*.5f,Y)*Player->ViewScale()*Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Count = [this,Open](int N) { return TFunction<bool()>([this,Open,N] { return Open() && int(Menu->Defense->Game.Towers.size()) == N; }); };
	const bool FilmRun = Name == TEXT("tidefilm");
	Stops = {
		{ TEXT("title"), 1.8f, [] { FGameModes::bShowUnfinished = true; }, [this] { return Menu->Current() == EMenu::Title && Menu->Spots.MiddleOf("Modes").X>0; } },
		{ TEXT("modes"), 1.3f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; } },
		{ TEXT("island"), 1.8f, Go("TowerDefense"), Open },
		{ TEXT("board"), 1.1f, Go("StartTide"), Count(0) },
		{ TEXT("wallet"), .1f, [this] { Menu->Defense->Game.Coins += 1500; }, Count(0), false },
		{ TEXT("pick"), .7f, Click(1592,189), Open },
		{ TEXT("cannon"), 1.3f, Click(385,365), Count(1) },
		{ TEXT("wave"), 2.3f, Click(1260,62), [this,Open] { return Open() && Menu->Defense->Game.State == Tide::Phase::Running; } },
		{ TEXT("panel"), .8f, Click(385,365), [this,Open] { return Open() && Menu->Defense->Selected == 0; } },
		{ TEXT("shoot"), 2.3f, [this] { for (int I = 0; I < 3; ++I) Press(EKeys::One); }, [this,Open] { return Open() && Menu->Defense->Game.Towers.size() && Menu->Defense->Game.Towers[0].A == 3; } },
		{ TEXT("tray"), .7f, Click(1653,59), Count(1) },
		{ TEXT("zap"), .7f, Click(1773,373), Count(1) },
		{ TEXT("lightning"), 2.5f, Click(591,350), Count(2) },
		{ TEXT("second"), .7f, Click(591,350), [this,Open] { return Open() && Menu->Defense->Selected == 1; } },
		{ TEXT("power"), 5.8f, [this] { for (int I = 0; I < 3; ++I) Press(EKeys::Two); Press(EKeys::Tab); }, [this,Open] { return Open() && Menu->Defense->Game.Towers.size() == 2 && Menu->Defense->Game.Towers[1].B == 3; } },
		{ TEXT("merge"), 1.f, [this] { Press(EKeys::M); }, Count(2) },
		{ TEXT("eel"), 3.f, Click(385,365), [this,Open] { return Open() && Menu->Defense->Game.Towers.size()==1 && Menu->Defense->Game.Towers[0].Merge==2; } },
		{ TEXT("speed"), 3.f, [this] { Press(EKeys::Tab); }, Count(1) },
		{ TEXT("shore"), 4.f, Click(1630,58), Count(1) }
	};
	if (!FilmRun) Stops.Append({
		{ TEXT("pause"), .6f, [this] { Press(EKeys::SpaceBar); }, Open },
		{ TEXT("back"), .5f, [this] { Press(EKeys::Escape); }, [this] { return Menu->bAsking; } },
		{ TEXT("leave"), .6f, [this] { if (Menu->bAsking) Menu->Answer(true); }, [this,Open] { return Open() && Menu->Defense->bSetup; } },
		{ TEXT("home"), .7f, [this] { Press(EKeys::Escape); Press(EKeys::Escape); }, [this] { return Menu->Current()==EMenu::Title && !Menu->Defense; } }
	});
}

/** Plays the way somebody with a mouse does: every purchase is a click on the tray and one on the ground, every upgrade a click on a tower and a key. */
void AMenuTest::FillTideGame(bool bWin)
{
	struct FPlan { int Kind; float X, Y; };
	static const FPlan Plan[] = { { Tide::Cannon, 590, 670 }, { Tide::Zap, 670, 350 }, { Tide::Ice, 760, 370 }, { Tide::Zap, 460, 380 }, { Tide::Light, 680, 650 },
		{ Tide::Crab, 500, 650 }, { Tide::Whirlpool, 990, 640 }, { Tide::Zap, 520, 740 }, { Tide::Crab, 560, 370 }, { Tide::Light, 650, 740 } };
	int32 Difficulty = 0;
	FParse::Value(FCommandLine::Get(), TEXT("TideLevel="), Difficulty);
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Click = [this](float X, float Y)
	{
		Then([this, X, Y] { Menu->MouseMoved(FVector2f(X + (Menu->W - 1920) * .5f, Y) * Player->ViewScale() * Menu->Fit); });
		Press(EKeys::LeftMouseButton);
	};
	const TSharedRef<int32> Bought = MakeShared<int32>(0);
	const auto Play = [this, Board, Click, Bought, bWin]
	{
		FTideBoard* D = Board();
		if (!D || D->bSetup || D->Game.Finished() || Typing.Num()) return;
		const Tide::Match& G = D->Game;
		if (D->Speed < 3) { Press(EKeys::Tab); return; }
		const int Now = int(G.Towers.size()), Want = !bWin ? 1 : G.Wave < 3 ? 3 : G.Wave < 6 ? 5 : G.Wave < 10 ? 7 : 10;
		if (Now < Want)
		{
			const FPlan& Next = Plan[Now];
			if (G.Coins >= Tide::Kits[Next.Kind].Cost)
			{
				if (D->Selected >= 0) { Press(EKeys::Escape); return; }
				if (D->Page != Next.Kind / 8) { Click(1693, 978); return; }
				const int Place = Next.Kind % 8;
				if (D->Tool != Next.Kind) Click(1595 + Place % 2 * 195, 200 + Place / 2 * 196);
				else Click(Next.X, Next.Y);
				return;
			}
		}
		else if (bWin)
		{
			// Every tower has a side that goes all the way. The other gets its two when that is done.
			const int Which = *Bought % Now, Main = Plan[Which].Kind == Tide::Ice || Plan[Which].Kind == Tide::Light ? 1 : 0;
			const int Path = G.Towers[Which].Price(Main) ? Main : 1 - Main, Price = G.Towers[Which].Price(Path);
			if (!Price) { ++*Bought; return; }
			if (G.Coins >= Price)
			{
				if (D->Selected != Which) { Click(G.Towers[Which].Pos.X, G.Towers[Which].Pos.Y); return; }
				Press(Path ? EKeys::Two : EKeys::One); ++*Bought;
				return;
			}
		}
		if (G.State == Tide::Phase::Ready) Press(EKeys::SpaceBar);
		else if (G.Charge >= 30 && G.Pack.size() > 6) Press(EKeys::F);
	};
	const auto During = [Board](int Wave, float Seconds) { return TFunction<bool()>([Board, Wave, Seconds]
	{
		const FTideBoard* D = Board();
		return D && D->Game.State == Tide::Phase::Running && D->Game.Wave == Wave && D->Game.WaveAge > Seconds;
	}); };
	const auto Fresh = [Board] { const FTideBoard* D = Board(); return D && !D->bSetup && D->Game.State == Tide::Phase::Ready && D->Game.Wave == 0 && D->Game.Towers.empty() && D->Game.Life == D->Game.Full; };
	Stops = {
		{ TEXT("title"), 1.8f, [] { FGameModes::bShowUnfinished = true; }, [this] { return Menu->Current() == EMenu::Title; }, false },
		{ TEXT("modes"), 1.f, Go("Modes"), [this] { return Menu->Current() == EMenu::Modes; }, false },
		{ TEXT("islands"), 1.f, Go("TowerDefense"), [Board] { return Board() && Board()->bSetup && !Board()->Unlocked(1); } },
		{ TEXT("level"), .5f, Go(FName(*FString::Printf(TEXT("Level%d"), Difficulty))), [Board, Difficulty] { return Board() && Board()->Level == Difficulty; }, false },
		{ TEXT("start"), .6f, Go("StartTide"), Fresh }
	};
	if (bWin)
	{
		for (const int Wave : { 3, 5, 10, 11, 15, 20 }) Stops.Add({ FString::Printf(TEXT("wave_%d"), Wave), 900.f, [this, Play] { Always = Play; }, During(Wave, 9.f), true, true });
		Stops.Add({ TEXT("won"), 900.f, [] {}, [Board] { return Board() && Board()->Game.State == Tide::Phase::Won; }, false, true });
		Stops.Add({ TEXT("stars"), 1.f, [this] { Always = nullptr; }, [Board, Difficulty] { const FTideBoard* D = Board(); return D && D->bSaved && D->Best[0][Difficulty] > 0 && D->Unlocked(1); } });
	}
	else
	{
		Stops.Add({ TEXT("lost"), 900.f, [this, Play] { Always = Play; }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Lost; }, false, true });
		Stops.Add({ TEXT("result"), 1.f, [this] { Always = nullptr; }, [Board] { const FTideBoard* D = Board(); return D && D->Game.Life == 0 && !D->Unlocked(1); } });
	}
	Stops.Append({
		{ TEXT("again"), .8f, [this] { Press(EKeys::Enter); }, Fresh },
		{ TEXT("islands_after"), .8f, [this] { Press(EKeys::Escape); }, [Board, bWin] { return Board() && Board()->bSetup && Board()->Unlocked(1) == bWin; } },
		{ TEXT("home"), .7f, [this] { Press(EKeys::Escape); Press(EKeys::Escape); }, [this] { return Menu->Current() == EMenu::Title && !Menu->Defense; }, false }
	});
}
