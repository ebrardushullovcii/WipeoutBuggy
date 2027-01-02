// Two games play one island of Tower Defense together by themselves, over the real network. Start one with each, both in the level /Game/Maps/Tide:
//   -TideFriend=host                      opens the island, builds, and sends the waves
//   -TideFriend=join                      comes in from the list of islands at home, builds, and drives during the waves
//   -TideWaves=3                          ends after that many. -TideIsland=2 -TideLevel=1 is where
//   -TideLeaves=2                         the host goes home after that wave, and the other one plays one more alone
//   -TogetherOut=folder -TogetherPace=folder -TogetherFilm=from,long,from,long    as in TogetherTest.h. The film counts from the moment both are in, and may have several parts
#include "TogetherTest.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "MenuScreens.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "RaceLink.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TideFriends.h"
#include "UnrealClient.h"
#if !defined(WB_HARNESS)
#include "Misc/DelayedAutoRegister.h"

struct FFriendTest
{
	FTogetherTest T;
	int32 Waves = 3, Leaves = 0, Island = 0, Level = 1, Built = 0, Seen = 0;
	float Met = -1.f, Next = 0.f, Calm = 0.f, Stuck = 0.f, Back = 0.f, Worst = 0.f, End = -1.f;
	bool bAlone = false;
	Tide::Point Goal; bool bGoes = false;
	TArray<Tide::Point> Places;
	TArray<FVector2f> Parts; // of the film: from, and how long
	double CarOff = 0.; int32 CarSeen = 0;
	Tide::Point LastTheirs; bool bHadTheirs = false; float Jump = 0.f;

	/** Open ground that sees much of the road. */
	void Look(const Tide::Match& G)
	{
		Places.Reset();
		struct FSpot { Tide::Point At; int32 Sees; };
		TArray<FSpot> All;
		for (float X = 90; X < 1420; X += 22) for (float Y = 150; Y < 950; Y += 22)
		{
			const Tide::Point P{ X, Y };
			if (G.Ground(P) != Tide::Site::Clear || Tide::Distance(G.Snap(P),P) > .01f) continue;
			int32 Sees = 0;
			for (const Tide::Trail& R : G.Roads) for (float S = 0; S < R.Length; S += 20) Sees += Tide::Distance(R.At(S),P) < 150;
			All.Add({ P, Sees });
		}
		All.StableSort([](const FSpot& A, const FSpot& B) { return A.Sees > B.Sees; });
		for (const FSpot& S : All)
		{
			bool bFar = true;
			for (const Tide::Point& P : Places) bFar &= Tide::Distance(P,S.At) > 105;
			if (bFar) Places.Add(S.At);
			if (Places.Num() >= 24) break;
		}
	}

	void Drive(FTideBoard& B, SMenuScreens& M, float Dt)
	{
		const int H = B.Own();
		if (H < 0) return;
		const Tide::Structure& Car = B.Game.Towers[H];
		const Tide::Unit* Who = nullptr;
		for (const Tide::Unit& U : B.Game.Pack) if (U.Health > 0 && U.Under <= 0 && (!Who || Tide::Distance(U.Pos,Car.Pos) < Tide::Distance(Who->Pos,Car.Pos))) Who = &U;
		B.Pressed.Reset();
		if (!Who) return;
		Stuck = FMath::Abs(Car.Pace) < 25.f ? Stuck + Dt : 0.f;
		if (Stuck > .8f) { Stuck = 0.f; Back = .9f; }
		const float Off = FMath::FindDeltaAngleRadians(Car.Heading,FMath::Atan2(Who->Pos.Y-Car.Pos.Y,Who->Pos.X-Car.Pos.X));
		if ((Back -= Dt) > 0.f) { B.Pressed.Add(EKeys::S); B.Pressed.Add(Off > 0 ? EKeys::A : EKeys::D); return; }
		B.Pressed.Add(EKeys::W);
		if (FMath::Abs(Off) > .12f) B.Pressed.Add(Off > 0 ? EKeys::D : EKeys::A);
		if (FMath::Abs(Off) < .3f && Tide::Distance(Who->Pos,Car.Pos) > 160) B.Pressed.Add(EKeys::LeftShift);
	}

	void Play(FTideBoard& B, SMenuScreens& M, float Dt)
	{
		const bool bHost = T.Role == TEXT("host");
		Tide::Match& G = B.Game;
		if (G.Finished()) return;
		if (B.Asks() != FTideBoard::EAsk::Nothing) { if (B.Dealt > 1.2f) B.TakePrize(M,bHost ? 0 : 1); return; }
		const bool bFights = G.State == Tide::Phase::Running;
		Calm = bFights ? 0.f : Calm + Dt;
		if (!bHost)
		{
			const bool bWants = bFights && G.WaveAge > 2.f;
			if (bWants != B.bWheel && (bWants || Calm > 1.f)) { B.AtWheel(M,bWants); Next = T.Time + 1.f; }
			if (B.bWheel) { Drive(B,M,Dt); return; }
		}
		if (bGoes)
		{
			// The hand takes its time, so that the other one sees where it goes.
			B.bStick = true;
			const float Far = Tide::Distance(B.Cursor,Goal), Can = 620.f*Dt;
			if (Far > Can) { B.Cursor = B.Cursor + (Goal-B.Cursor)*(Can/Far); return; }
			B.Cursor = Goal; bGoes = false; Next = T.Time + 1.1f;
			if (B.Tool >= 0) { B.Place(M); if (B.Tool < 0) ++Built; else B.Tool = -1; }
			return;
		}
		if (T.Time < Next) return;
		Next = T.Time + .6f;
		static const int Kinds[] = { 0, 1, 0, 3, 0, 2 };
		const int Kind = Kinds[(Built*2+(bHost ? 0 : 1)) % UE_ARRAY_COUNT(Kinds)];
		const int32 Most = 2 + G.Wave;
		if (Built < Most && G.Afford(G.Cost(Kind)) && !G.Crowded())
		{
			for (const Tide::Point& P : Places)
			{
				if (G.Ground(P) != Tide::Site::Clear || (B.Friends && B.Friends->TheirTool >= 0 && Tide::Distance(B.Friends->Theirs,P) < 200)) continue;
				B.Pick(Kind); Goal = P; bGoes = B.Tool >= 0;
				return;
			}
		}
		else if (Built >= Most)
		{
			// The weakest one of them gets the next step.
			int Low = -1;
			for (int I = 0; I < int(G.Towers.size()); ++I) if (const auto& X = G.Towers[I]; X.Star < 0 && X.Merge < 0 && X.A < 4 && (Low < 0 || X.A < G.Towers[Low].A)) Low = I;
			if (Low >= 0 && G.Towers[Low].Next(0).Price && G.Afford(G.Towers[Low].Next(0).Price)) { B.Selected = Low; B.Cursor = G.Towers[Low].Pos; B.Buy(M,0); return; }
		}
		if ((bHost || bAlone) && !bFights && Calm > (G.Wave ? 6.f : 9.f) && G.Built() > 1) { B.Selected = -1; B.Launch(M); }
	}

	void Close(bool bGood, const FString& Why)
	{
		T.Say((bGood ? TEXT("GOOD: ") : TEXT("FAILED: ")) + Why);
		if (!T.Out.IsEmpty()) FFileHelper::SaveStringToFile(FString::Join(T.Lines,TEXT("\n")) + TEXT("\n"),*(T.Out / TEXT("together.txt")));
		if (FTideBoard::Live) FTideBoard::Live->LeaveFriend();
		if (!T.PaceMine.IsEmpty()) FFileHelper::SaveStringToFile(TEXT("999999999"),*T.PaceMine);
		FPlatformMisc::RequestExitWithStatus(false,bGood ? 0 : 1);
		T.Races = -1;
	}

	void Step(float Dt)
	{
		if (T.Races < 0) return;
		if (!T.PaceIn.IsEmpty()) T.Pace();
		T.Time += Dt; T.Waited += Dt;
		UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
		if (!World || T.Time < 3.f) return;
		if (T.Waited > 90.f) { Close(false,TEXT("nothing happened for a long time, last: ") + T.Last); return; }
		ARoundController* C = Cast<ARoundController>(World->GetFirstPlayerController());
		SMenuScreens* M = C ? C->Menu() : nullptr;
		if (!M || !M->Defense) return;
		FTideBoard& B = *M->Defense;
		const bool bHost = T.Role == TEXT("host"), bSees = FApp::CanEverRender();
		// Without pictures no page is ever painted, and the board's clock goes with the page.
		if (!bSees) { M->Now += Dt; M->Dt = Dt; B.Update(*M,Dt); }
		if (B.bSetup && !B.Friends)
		{
			if (bHost && End > 0.f) { if (T.Time > End) Close(true,TEXT("went home")); return; }
			if (B.FriendWrong.Len()) { Close(false,B.FriendWrong); return; }
			B.Island = Island; B.Level = Level; FTideBoard::bAll = true;
			if (B.View != FTideBoard::EView::Friend) { if (T.Waited > 2.f) { if (!bSees || !T.Pressed(*M,"Friend")) B.View = FTideBoard::EView::Friend; T.Say(TEXT("opening the page")); } return; }
			if (!bSees) { if (!B.FriendLine) B.FriendLine = IRaceLink::Make(); B.FriendLine->Look(true); B.FriendLine->Tick(); }
			if (bHost) { if (T.Waited < 2.f) return; FMath::RandInit(7); if (bSees) T.Pressed(*M,"OpenTide"); else B.OpenForFriend(*M,Island); T.Say(TEXT("opened the island")); return; }
			if (bSees) { T.Shot(TEXT("1-page")); if (T.Waited > 1.f && T.Pressed(*M,"Near0")) T.Say(TEXT("joining the one at home")); }
			else if (B.FriendLine) for (const IRaceLink::FOpenRace& R : B.FriendLine->Nearby()) if (R.About.StartsWith(FTideFriends::Mark)) { B.JoinFriend(*M,R.Code); T.Say(TEXT("joining the one at home")); break; }
			return;
		}
		if (!B.Friends || B.bSetup) return;
		FTideFriends& F = *B.Friends;
		if (Met < 0.f)
		{
			if (bHost) T.Shot(TEXT("1-waits"));
			if (F.State() != FTideFriends::EState::Together) return;
			Met = T.Time; Next = T.Time + 1.5f; Look(B.Game);
			T.Say(FString::Printf(TEXT("together in %s, seat %d"),*F.GetCode(),F.Seat));
		}
		const float Age = T.Time - Met;
		T.Waited = 0.f;
		Worst = FMath::Max(Worst,Dt);
		if (Parts.Num())
		{
			bool bShows = false, bSoon = false;
			for (const FVector2f& P : Parts) { bShows |= Age >= P.X && Age < P.X + P.Y; bSoon |= Age >= P.X - .5f && Age < P.X + P.Y; }
			SMenuScreens::bBlind = !bSoon; // the menu decides in every picture whether the world is drawn
			if (bShows) FScreenshotRequest::RequestScreenshot(T.Out / FString::Printf(TEXT("film/%05d.png"),T.Filmed++),true,false);
			else if (Age > Parts.Last().X + Parts.Last().Y + 1.f) { Close(true,TEXT("filmed")); return; }
		}
		else if (Age > 6.f) T.Shot(TEXT("2-built"));
		if (!Parts.Num() && B.Game.State == Tide::Phase::Running && B.Game.WaveAge > 9.f) T.Shot(*FString::Printf(TEXT("3-wave%d"),B.Game.Wave));
		// How smoothly the other one's car moves.
		for (const Tide::Structure& S : B.Game.Towers) if (B.IsTheirs(S)) { if (bHadTheirs) Jump = FMath::Max(Jump,Tide::Distance(S.Pos,LastTheirs)); LastTheirs = S.Pos; bHadTheirs = true; }
		if (B.Game.Wave != Seen) { Seen = B.Game.Wave; T.Say(FString::Printf(TEXT("wave %d"),Seen)); }
		if (!bAlone && !bHost && F.Seat == 0) { bAlone = true; End = -1.f; Waves = Leaves + 1; T.Say(FString::Printf(TEXT("the host is gone: %d towers, %d XP, %d lives are still here"),B.Game.Built(),B.Game.Coins,B.Game.Life)); }
		const int32 Till = bHost && Leaves ? Leaves : Waves;
		if (B.Game.Finished() || (B.Game.Wave >= Till && B.Game.State == Tide::Phase::Ready))
		{
			// Both hands off, and then look whether it is the same game.
			if (B.bWheel) B.AtWheel(*M,false);
			if (!bHost && !bAlone && Leaves) return;
			if (End < 0.f) { End = T.Time + (bHost && !Leaves ? 5.f : 3.f); return; }
			if (T.Time < End) return;
			T.Say(FString::Printf(TEXT("END wave %d, %d lives, %d XP, %d towers, %d wipeouts, sum %u"),B.Game.Wave,B.Game.Life,B.Game.Coins,B.Game.Built(),B.Game.Popped,Tide::Snapshot::Sum(F.Real(B.Game))));
			T.Say(FString::Printf(TEXT("%.1f kbit/s out, %lld whole games, %lld times apart, %lld late, trip %.0f ms, their car at most %.0f units in one picture"),F.Counts.BytesOut*.008/FMath::Max(Age,1.f),F.Counts.Whole,F.Counts.Apart,F.Counts.Late,F.Trip()*1000.,Jump));
			if (bHost && Leaves) { B.LeaveFriend(); B.bSetup = true; End = T.Time + 4.f; return; }
			Close(true,TEXT("everything worked"));
			return;
		}
		Play(B,*M,Dt);
	}
};

struct FFriendTestStart
{
	static void Begin()
	{
		static FFriendTest Test;
		const TCHAR* Line = FCommandLine::Get();
		if (!FParse::Value(Line,TEXT("TideFriend="),Test.T.Role)) return;
		FParse::Value(Line,TEXT("TogetherOut="),Test.T.Out); FParse::Value(Line,TEXT("TideWaves="),Test.Waves); FParse::Value(Line,TEXT("TideLeaves="),Test.Leaves);
		FParse::Value(Line,TEXT("TideIsland="),Test.Island); FParse::Value(Line,TEXT("TideLevel="),Test.Level);
		if (FString Film; FParse::Value(Line,TEXT("TogetherFilm="),Film,false)) { TArray<FString> N; Film.ParseIntoArray(N,TEXT(",")); for (int32 i = 0; i + 1 < N.Num(); i += 2) Test.Parts.Add({ FCString::Atof(*N[i]), FCString::Atof(*N[i + 1]) }); }
		if (FParse::Value(Line,TEXT("TogetherPace="),Test.T.PaceIn))
		{
			Test.T.PaceMine = Test.T.PaceIn / FString::Printf(TEXT("%u.step"),FPlatformProcess::GetCurrentProcessId());
			FApp::SetUseFixedTimeStep(true);
			FApp::SetFixedDeltaTime(1. / 30.);
			IRaceLink::Clock = [] { return 1000. + Test.T.Steps / 30.; };
		}
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float Dt) { Test.Step(Dt); return true; }));
	}
};
static FDelayedAutoRegisterHelper StartFriend(EDelayedRegisterRunPhase::EndOfEngineInit,[] { FFriendTestStart::Begin(); });
#endif
