// -MenuTest=tideweek: the page with the events, a giant from his first step to a burst ring and a drink, and a time trial with its clock. With a mouse and real clicks.
// -TideWeeks=3 looks at another week, -TideTier=2 begins with that tier.
#include "MenuTest.h"
#include "RoundController.h"
#include "TideBoard.h"
#include "TideWorld.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void AMenuTest::FillTideWeek()
{
	const auto Board = [this]() -> FTideBoard* { return Menu->Current() == EMenu::Defense ? Menu->Defense.Get() : nullptr; };
	const auto Tap = [this](FName Id)
	{
		return TFunction<void()>([this, Id]
		{
			const FVector2f At = Menu->Spots.MiddleOf(Id);
			Then([this, At] { Menu->MouseMoved(At * Player->ViewScale() * Menu->Fit); });
			Press(EKeys::LeftMouseButton);
		});
	};
	const auto Giant = [Board]() -> Tide::Unit* { if (auto* D = Board()) for (Tide::Unit& U : D->Game.Pack) if (U.Titan && U.Health > 0) return &U; return nullptr; };
	// A crew beside the road, so that there is something to see.
	const auto Crew = [Board](int Most, int Coins)
	{
		return TFunction<void()>([Board, Most, Coins]
		{
			FTideBoard* D = Board();
			if (!D || D->bSetup) return;
			Tide::Match& G = D->Game;
			G.Coins = 100000;
			int N = G.Built();
			for (int J = 0; J < 4000 && N < Most; ++J)
			{
				const Tide::Point P{ 130.f + float(J * 397 % 1220), 190.f + float(J * 211 % 720) };
				if (G.From(P) > 112 || G.Ground(P) != Tide::Site::Clear) continue;
				bool bRoom = true;
				for (const auto& T : G.Towers) bRoom &= Tide::Distance(T.Pos, P) > 118;
				if (!bRoom) continue;
				for (int K = 0; K < Tide::Kinds; ++K)
					if (const int I = G.Build((N * 4 + K) % Tide::Kinds, P); I >= 0) { (N % 2 ? G.Towers[I].B : G.Towers[I].A) = 3 + N % 2; ++N; break; }
			}
			G.Coins = Coins; G.Effects.clear();
			for (int& One : G.Three) One = -1;
			D->Met = ~0u; D->Card = -1; D->Selected = D->Tool = -1;
		});
	};
	int32 Weeks = 0, Tier = 1;
	FParse::Value(FCommandLine::Get(), TEXT("TideWeeks="), Weeks);
	FParse::Value(FCommandLine::Get(), TEXT("TideTier="), Tier);
	FTideBoard::WeeksOn = Weeks; FTideBoard::TierFrom = Tier;
	const auto In = [Board](Tide::Show What) { return TFunction<bool()>([Board, What] { return Board() && !Board()->bSetup && Board()->Game.Fair.What == What; }); };
	Stops = {
		{ TEXT("islands"), 3.f, [Board] { FTideBoard::bAll = true; if (auto* D = Board()) { D->Records[FTideBoard::Regular].Reset(); D->Records[FTideBoard::Trials].Reset(); } }, [Board] { return Board() && Board()->bSetup; } },
		{ TEXT("events"), 2.f, Tap("Today"), [Board] { return Board() && Board()->View == FTideBoard::EView::Today; } },
		{ TEXT("boss_card"), 2.f, Tap("EventBoss"), [Board] { return Board() && Board()->EventCard == 1; } },
		{ TEXT("trial_card"), 2.f, Tap("EventTrial"), [Board] { return Board() && Board()->EventCard == 2; } },
		{ TEXT("boss_again"), .6f, Tap("EventBoss"), [Board] { return Board() && Board()->EventCard == 1; }, false },
		{ TEXT("giant"), 3.f, Tap("StartBoss"), In(Tide::Show::Giant) },
		{ TEXT("crew"), 1.5f, [this, Board, Team = Crew(7, 900)] { Team(); if (auto* D = Board()) { D->Game.Wave = D->Game.Fair.Tier() * Tide::GiantEvery - 1; } }, In(Tide::Show::Giant) },
		{ TEXT("sends"), 1.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Running; } },
		{ TEXT("comes"), 30.f, [Board, Giant] { if (auto* D = Board()) for (int I = 0; I < 2400 && !(Giant() && Giant()->Ashore); ++I) D->Game.Advance(.05); }, [Board, Giant] { return Giant() && Board()->Entering > 0 && Board()->Entering < 2.8f; }, true, true },
		{ TEXT("on"), .5f, [Board] { if (auto* D = Board()) for (int I = 0; I < 220; ++I) D->Game.Advance(.05); }, [Giant] { return Giant() != nullptr; }, false },
		{ TEXT("bar"), 120.f, [] {}, [Board, Giant] { return Giant() && Board()->Entering <= 0; }, true, true },
		{ TEXT("ring"), 60.f, [Giant] { if (auto* U = Giant()) U->Health = FMath::Min(U->Health, U->Max * (1 - .25f * float(U->Stage + 1)) - 1); }, [Board, Giant] { return Giant() && Giant()->Stage > 0; }, true, true },
		{ TEXT("drinks"), 60.f, [Board, Giant] { if (auto* U = Giant()) { U->Plan = 0; U->Under = 0; U->Along = Board()->Game.Roads[U->Way].Length + 1; } }, [Board] { return Board() && Board()->Game.Fair.Laps > 0; }, true, true },
		{ TEXT("drunk"), .6f, [] {}, [Giant] { return Giant() != nullptr; } },
		{ TEXT("beaten"), 60.f, [Giant] { if (auto* U = Giant()) U->Health = 0; }, [Board, Tier] { return Board() && Board()->Game.Fair.Beaten == Tier; }, true, true },
		{ TEXT("lost"), 2.f, [Board] { if (auto* D = Board()) { D->Game.Fair.Left = .35f; D->Game.Life = 0; } }, [Board] { return Board() && Board()->Game.State == Tide::Phase::Lost && Board()->RecordOf(FTideBoard::Regular, FTideBoard::ThisWeek()) != nullptr; } },
		{ TEXT("lost_page"), 300.f, [] {}, [this, Board] { return Board() && Board()->Ended > 1.5f && Menu->Spots.MiddleOf("Islands").X > 0; }, true, true },
		{ TEXT("again_events"), 4.f, Tap("Islands"), [Board] { return Board() && Board()->bSetup && Board()->View == FTideBoard::EView::Today; } },
		{ TEXT("to_trial"), .6f, Tap("EventTrial"), [Board] { return Board() && Board()->EventCard == 2; }, false },
		{ TEXT("trial"), 3.f, Tap("StartTrial"), In(Tide::Show::Trial) },
		{ TEXT("trial_crew"), 1.f, Crew(5, 400), In(Tide::Show::Trial) },
		{ TEXT("clock"), 60.f, [this] { Press(EKeys::SpaceBar); }, [Board] { return Board() && Board()->Game.Fair.Clock > 0; }, true, true },
		{ TEXT("hurry"), 60.f, [Board] { if (auto* D = Board()) for (int I = 0; I < 2000 && !D->Game.CanHurry() && D->Game.State == Tide::Phase::Running; ++I) D->Game.Advance(.05); }, [Board] { return Board() && (Board()->Game.CanHurry() || Board()->Game.State == Tide::Phase::Ready); }, true, true },
		{ TEXT("next"), 60.f, Tap("Send"), [Board] { return Board() && Board()->Game.Wave == 2; }, true, true },
		{ TEXT("won"), 2.f, [Board] { if (auto* D = Board()) { D->Game.Fair.Clock = Tide::MedalTime(D->Game.Fair, Tide::Medal::Silver) - 7.4f; D->Game.Wave = D->Game.Last(); D->Game.State = Tide::Phase::Won; D->Save(); } }, [Board] { return Board() && Board()->RecordOf(FTideBoard::Trials, FTideBoard::ThisTrial()) != nullptr; } },
		{ TEXT("won_page"), 300.f, [] {}, [this, Board] { return Board() && Board()->Ended > 1.5f && Menu->Spots.MiddleOf("Islands").X > 0; }, true, true },
		{ TEXT("end_events"), 3.f, Tap("Islands"), [Board] { return Board() && Board()->bSetup; } }
	};
	// -TideTrial: straight to the time trial, without the giant.
	if (FParse::Param(FCommandLine::Get(), TEXT("TideTrial")))
	{
		const int32 From = Stops.IndexOfByPredicate([](const FStop& S) { return S.Name == TEXT("boss_again"); }), To = Stops.IndexOfByPredicate([](const FStop& S) { return S.Name == TEXT("to_trial"); });
		if (From >= 0 && To > From) Stops.RemoveAt(From, To - From);
	}
	if (Weeks || Tier > 1) for (FStop& S : Stops) if (S.Name == TEXT("lost")) S.Check = [Board] { return Board() && Board()->Game.State == Tide::Phase::Lost; };
}
