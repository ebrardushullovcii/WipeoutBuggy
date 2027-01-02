// -MenuTest=tidepace in /Game/Maps/Tide: what the fullest late fight of tower defense costs the processor, see PaceTest.h.
// Five merged pairs, two legends, a driver and finished towers all over the island, in wave 42 with its bosses. Start it with -benchmark -UseFixedTimeStep -FPS=100, so every computer plays the same fight.
// -PaceIsland=0, -PaceWave=42, -PaceTowers=18, -PaceHealth=12, -PaceFrom=14 (seconds into the wave), -PacePictures=300, -PaceSpeed=1, -PaceName=tide, and -PaceShots takes a picture before and after.
#include "MenuTest.h"
#include "MenuScreens.h"
#include "PaceTest.h"
#include "RoundPreload.h"
#include "TideBoard.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "StaticMeshCompiler.h"
#include "TextureCompiler.h"
#endif

namespace
{
	template<typename T> T PaceWord(const TCHAR* Word, T Usual) { FParse::Value(FCommandLine::Get(), Word, Usual); return Usual; }

	void PaceTeam(FTideBoard& D, int32 Wave, int32 Most, float Health)
	{
		Tide::Match& G = D.Game;
		static const int Pairs[] = { 0, 4, 6, 10, 12 };
		static const int Kinds[] = { Tide::Cannon, Tide::Zap, Tide::Ice, Tide::Light, Tide::Fan, Tide::Guard, Tide::Ramp, Tide::Shirt, Tide::Signpost, Tide::Decoy, Tide::Urchin, Tide::Crab, Tide::Whirlpool, Tide::Volume, Tide::Bank };
		G.Coins = 1000000;
		int N = 0;
		for (int J = 0; J < 8000 && N < Most; ++J)
		{
			const Tide::Point P{ 130.f + float(J * 397 % 1220), 190.f + float(J * 211 % 720) };
			if (G.From(P) > 125 || G.Ground(P) != Tide::Site::Clear) continue;
			bool bRoom = true;
			for (const auto& T : G.Towers) bRoom &= Tide::Distance(T.Pos, P) > (Most > 20 ? 96 : 118);
			if (!bRoom) continue;
			const int I = N == 7 ? G.Hire(1, P) : G.Build(N < 5 ? Tide::Recipes[Pairs[N]].A : Kinds[(N * 4 + 1) % UE_ARRAY_COUNT(Kinds)], P);
			if (I < 0) continue;
			Tide::Structure& T = G.Towers[I];
			if (T.Star >= 0) T.Level = 9;
			else if (N % 2) { T.A = 2; T.B = 6; }
			else { T.A = 6; T.B = 2; }
			if (N < 5) { T.Merge = Pairs[N]; T.Mate.Type = Tide::Recipes[Pairs[N]].B; T.Mate.A = 6; T.Mate.B = 2; T.Special = 2; }
			else if (N < 7) { T.bLegend = true; G.Legends |= 1u << T.Type; }
			++N;
		}
		for (int& One : G.Three) One = -1;
		G.Support();
		FTideBoard::Settings.Health = Health; FTideBoard::Settings.Invincible = true;
		G.Skip(Wave); G.Effects.clear();
		D.Selected = -1; D.Page = 0; D.Met = ~0u; D.Card = -1; D.Greeted = ~0u; D.Newcomer = ~0u; D.Entering = 0;
		UE_LOG(LogTemp, Display, TEXT("PACE: %d towers"), int(G.Towers.size()));
	}
}

void AMenuTest::FillTidePace()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Yes = [Board] { return Board() != nullptr; };
	const int32 Island = PaceWord(TEXT("PaceIsland="), 0), Wave = PaceWord(TEXT("PaceWave="), 42), Towers = PaceWord(TEXT("PaceTowers="), 18), Pictures = PaceWord(TEXT("PacePictures="), 300), Speed = PaceWord(TEXT("PaceSpeed="), 1);
	const float Health = PaceWord(TEXT("PaceHealth="), 12.f), From = PaceWord(TEXT("PaceFrom="), 14.f);
	FString Called = TEXT("tide");
	FParse::Value(FCommandLine::Get(), TEXT("PaceName="), Called);
	const bool bShots = FParse::Param(FCommandLine::Get(), TEXT("PaceShots"));
	const TSharedRef<int32> Calm = MakeShared<int32>(0);
	const auto Ready = [Calm]
	{
#if WITH_EDITOR
		const bool bBusy = GShaderCompilingManager->IsCompiling() || FTextureCompilingManager::Get().GetNumRemainingTextures() || FStaticMeshCompilingManager::Get().GetNumRemainingMeshes();
		*Calm = bBusy ? 0 : *Calm + 1;
#else
		++*Calm;
#endif
		return *Calm > 12;
	};
	FTideBoard::bAll = true;
	Stops = {
		{ TEXT("pick"), 1200.f, [this, Board, Island] { FPaceTest::bBlind = true; FPaceTest::Hide(GetWorld(), true); /* everything comes from the disk now, and nobody looks */ if (auto* D = Board()) { D->bSetup = true; D->Island = Island; } }, [Yes] { return Yes() && RoundPreload::Left() == 0; }, false, true },
		{ TEXT("start"), 1.f, [this] { FPaceTest::bBlind = false; FPaceTest::Hide(GetWorld(), false); Point("StartTide"); Press(EKeys::Enter); }, [Board] { return Board() && !Board()->bSetup; }, false },
		{ TEXT("team"), 1.f, [Board, Wave, Towers, Health] { if (auto* D = Board()) PaceTeam(*D, Wave, Towers, Health); }, Yes, false },
		{ TEXT("on"), .5f, [Board, From] { if (auto* D = Board()) { D->Game.Send(); D->bPaused = false; for (float S = 0; S < From; S += .05f) D->Game.Advance(.05); } }, [Board] { return Board() && !Board()->Game.Pack.empty(); }, false },
		// Everything loads while the fight stands still, so the count always begins at the same moment of it.
		{ TEXT("ready"), 1200.f, [Board, Calm] { *Calm = 0; if (auto* D = Board()) D->bPaused = true; }, Ready, false, true },
		{ TEXT("before"), .2f, [] {}, Yes, bShots },
		{ TEXT("go"), .3f, [this, Board, Speed]
		{
			if (auto* D = Board()) { D->Speed = Speed; D->bPaused = false; }
			// From here on a picture is as long as -FPS says, however long it took.
			Sign::FilmTime = FSlateApplication::Get().GetCurrentTime();
			Always = [] { Sign::FilmTime += FApp::GetDeltaTime(); };
		}, Yes, false },
		{ TEXT("count"), 1200.f, [this, Called, Pictures, Board]
		{
			if (auto* D = Board()) UE_LOG(LogTemp, Display, TEXT("PACE: wave %d, %.1f s, %d people, %d towers"), D->Game.Wave, D->Game.WaveAge, int(D->Game.Pack.size()), int(D->Game.Towers.size()));
			FPaceTest::Start(GetWorld(), Called, Pictures);
		}, [] { return !FPaceTest::IsRunning(); }, false, true },
		{ TEXT("after"), .2f, [Board]
		{
			if (auto* D = Board()) { UE_LOG(LogTemp, Display, TEXT("PACE: wave %d, %.1f s, %d people, %d towers"), D->Game.Wave, D->Game.WaveAge, int(D->Game.Pack.size()), int(D->Game.Towers.size())); D->bPaused = true; }
		}, Yes, bShots }
	};
	// The first pictures of a match, counted from pressing "Defend the tank".
	if (FParse::Param(FCommandLine::Get(), TEXT("PaceStart")))
	{
		Stops.SetNum(1);
		Stops.Append({
			{ TEXT("looked around"), 1200.f, [this, Calm] { *Calm = 0; FPaceTest::bBlind = false; FPaceTest::Hide(GetWorld(), false); Menu->Spots.Focus("StartTide"); }, Ready, false, true },
			{ TEXT("rest"), 4.f, [] {}, Yes, false },
			{ TEXT("start"), 1200.f, [this, Called, Pictures]
			{
				FPaceTest::Start(GetWorld(), Called, Pictures);
				Point("StartTide"); Press(EKeys::Enter);
			}, [] { return !FPaceTest::IsRunning(); }, false, true },
			{ TEXT("started"), .2f, [] {}, [Board] { return Board() && !Board()->bSetup; }, bShots }
		});
	}
	// Every island on its own, without a fight.
	if (FParse::Param(FCommandLine::Get(), TEXT("PaceIslands")))
	{
		Stops.SetNum(1);
		for (int32 i = 0; i < Tide::Maps; ++i)
		{
			Stops.Add({ TEXT("island"), .3f, [this, Board, i] { Menu->Spots.Focus("StartTide"); if (auto* D = Board()) D->Island = i; }, Yes, false });
			Stops.Add({ TEXT("look"), .02f, [this, i] { FPaceTest::Look(GetWorld(), FString::Printf(TEXT("island %d"), i)); }, Yes, false });
		}
	}
}
