// How Road Trip's boss fights go. play bosses <repo> [driver] [seeds] [Name=value ...]: a car as strong as usual at that minute meets every boss, each in the minute he can come first, and the king at the end.
// It says how long the fight took, how much of it the boss was in the picture, how often the car rammed him while he was open, and what it cost the car. The car is repaired, so every fight ends.
#include "Stage.h"
#include "BuggyPawn.h"
#include "BossMoves.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include <cstdio>
#include <cstdlib>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	void ApplyTripEnv(const std::string& Repo)
	{
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
		if (std::getenv("TRIP_SHOP")) FTripBook::Get().BuyAll();
		if (std::getenv("TRIP_ROUTE")) for (const TCHAR* L : { TEXT("Coast"), TEXT("Moon"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski") }) FTripBook::Get().Totals.FindOrAdd(FName(*(FString(TEXT("Land@")) + L))) += 1.f;
		if (std::getenv("TRIP_CAR")) TripSettings::bChallenges = false;
		for (const auto& [Kind, Env] : { std::pair{ "Level", "TRIP_LEVEL" }, { "Route", "TRIP_ROUTE" }, { "Car", "TRIP_CAR" } })
			if (const char* Is = std::getenv(Env)) FTripBook::Get().Pick(FName(Kind), FName(Is));
	}

	void One(const std::string& Repo, const std::string& Who, int32 Boss, int32 Seed)
	{
		FHarnessFiles::Saved = "/tmp/bosses/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		ApplyTripEnv(Repo);
		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return;
		FTripBot Bot; Bot.Who = FName(FString(Who.c_str())); Bot.Dice.Initialize(Seed);
		const FTripBossInfo Info = T->Enemies().Bosses[Boss]; const bool bKing = Info.Land == "Last";
		const int32 Turn = bKing ? 5 : FMath::Clamp((Boss + Seed) % 5, Info.From, 4); static const int32 Levels[] = { 13, 22, 28, 32, 36, 40 };
		const float Period = TripSettings::BossPeriod; TripSettings::BossPeriod = 1e9f;
		const auto Step = [&](float Dt) { Bot.Drive(*T, Dt); W->Step(Dt); T->HealCar(T->MaxHealth); };
		for (int32 i = 0; i < 120; ++i) Step(1.f / 60.f);
		for (int32 i = 0; i < 40 * 60 * 6 && T->Rank < Levels[Turn]; ++i) { if (!T->Loot()->IsPicking()) T->GiveLevel(); Step(1.f / 60.f); }
		TripSettings::BossPeriod = Period; const float Begin = T->BossTime(Turn); TripSettings::BossPeriod = 1e9f;
		T->News.RoundSeconds = float(T->News.ExactSeconds = Begin); T->BossCount = Turn; T->NextRow = T->NextPrize = Begin + 5.f;
		for (int32 i = 0; i < 20 * 60; ++i) Step(1.f / 60.f); // the crowd of that minute
		T->CallBoss(Info.Name); const int32 Id = T->BossId; const float From = T->News.RoundSeconds;
		double Seen = 0, Time = 0, Near = 0, Gone = 0, LongGone = 0; float Lost = 0.f, ByRam = 0.f, Full = 0.f, KneelSec = 0.f, CourtOut = 0.f; int32 Rams = 0, MaxPhase = 0; bool bKneels = false; TMap<FName, int32> Acts; TMap<FName, double> Out; FName Last; const TMap<FString, float> Old = T->News.CarBy;
		while (T->News.RoundSeconds - From < 240.f && !T->IsOver())
		{
			const FSurfer* S = T->Crowd()->Find(Id); if (!S) break;
			for (const FTripBoss& B : T->Enemies().BossesHere()) if (B.Id == Id)
			{
				Rams = B.Rams; ByRam = B.ByRam; bKneels |= B.bKneels; KneelSec = FMath::Max(KneelSec, B.Kneeling); MaxPhase = FMath::Max(MaxPhase, B.Phase);
				if (B.Court > 0.f) CourtOut = FMath::Max(CourtOut, (FVector2f::Distance(S->Flat(), B.Middle) - B.Court) * .01f);
				if (B.Act != Last) { Last = B.Act; if (!Last.IsNone()) ++Acts.FindOrAdd(Last); }
			}
			Full = S->MaxHealth; const float Before = T->News.RoundSeconds;
			const FVector To = S->Pos - T->Car()->GetActorLocation();
			Bot.Drive(*T, 1.f / 60.f); const float Had = T->Health; W->Step(1.f / 60.f); Lost += FMath::Max(Had - T->Health, 0.f); T->HealCar(T->MaxHealth);
			const float D = T->News.RoundSeconds - Before; Time += D; Near += D * To.Size2D() * .01; if (!S->bUnder && InPicture(*T, S->Pos)) { Seen += D; Gone = 0.; } else { Gone += D; LongGone = FMath::Max(LongGone, Gone); FName K = "between"; for (const FTripBoss& B : T->Enemies().BossesHere()) if (B.Id == Id) { if (B.Open > 0.f) K = "open"; else if (!B.Act.IsNone()) K = B.Act; } Out.FindOrAdd(K) += D; }
		}
		const bool bDown = !T->Crowd()->Find(Id); FString What; for (const auto& A : Acts) What += FString::Printf(TEXT(" %s %d"), *A.Key.ToString(), A.Value);
		What += TEXT(" | out of it:"); for (const auto& A : Out) if (A.Value > 1.) What += FString::Printf(TEXT(" %s %.0f s"), *A.Key.ToString(), A.Value);
		FString By; for (const auto& P : T->News.CarBy) { const float* O = Old.Find(P.Key); if (const float D = (P.Value - (O ? *O : 0.f)) / T->MaxHealth * 100.f; D > 15.f) By += FString::Printf(TEXT(" %s %.0f%%"), *P.Key, D); }
		FString Extra;
		if (bKing) Extra = FString::Printf(TEXT("act %d court+%.0fm %s"), MaxPhase, CourtOut, bKneels ? *FString::Printf(TEXT("knelt %.1fs "), KneelSec) : TEXT("NO-KNEEL "));
		else Extra = FString::Printf(TEXT("act %d "), MaxPhase);
		std::printf("%-14s boss %d  %s %3.0f s  in the picture %3.0f%%, never gone longer than %.1f s  %4.0f m away  rammed %d times for %2.0f%%  cost %3.0f%% of a car %s|%s  |%s\n", ToUtf8(*Info.Name.ToString()).c_str(), Turn + 1, bDown ? "down after" : "STILL HERE", T->News.RoundSeconds - From, 100. * Seen / FMath::Max(Time, .01), LongGone, Near / FMath::Max(Time, .01), Rams, 100.f * ByRam / FMath::Max(Full, 1.f), 100.f * Lost / T->MaxHealth, ToUtf8(*Extra).c_str(), ToUtf8(*What).c_str(), ToUtf8(*By).c_str());
		std::fflush(stdout);
	}

	/** Isolated move-by-move hit/dodge audit for every boss and move in data/trip_bosses.csv. */
	struct FMoveTrial { bool bStarted = false; int32 Dangers = 0, Waves = 0, Hits = 0; float DamagePct = 0.f, LingerMax = 0.f, CourtOut = 0.f; bool bAborted = false; };

	FMoveTrial RunMoveTrial(const std::string& Repo, FName BossName, FName MoveName, int32 Phase, const std::string& Mode)
	{
		FMoveTrial Out;
		FHarnessFiles::Saved = "/tmp/bosses_move/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		ApplyTripEnv(Repo);
		TripSettings::BossPeriod = 1e9f; TripSettings::MostNew = 0.f; TripSettings::ShowEvery = 0.f;
		TripSettings::RowTime = 1e9f; TripSettings::PrizeTime = 1e9f; TripSettings::BossLength = 0.f; TripSettings::BossLasts = 1e6f;
		TripSettings::bBossShow = false;
		UWorld* W = FStage::Open(TEXT("-TripSeed=7"), 7); ARoadTrip* T = ARoadTrip::In(W); if (!T) return Out;
		T->Crowd()->Clear();
		T->BossCount = 3; // mid-trip damage scaling (1.1x)
		T->News.RoundSeconds = float(T->News.ExactSeconds = 600.f);
		const FVector2f StartCar(12000.f, 12000.f);
		T->Car()->PlaceAt(FVector(StartCar.X, StartCar.Y, T->FloorAt(StartCar) + 145.), FVector(1., 0., 0.));
		for (int32 i = 0; i < 30; ++i) { T->Car()->AutoInput = FBuggyInput(); T->Car()->bAutoDrive = true; if (Mode != "still") T->Car()->AutoInput.Throttle = 1.f; W->Step(1.f / 60.f); T->HealCar(T->MaxHealth); }
		T->Crowd()->Clear();
		const FVector CarPos = T->Car()->GetActorLocation();
		const FVector CarFwd = T->Car()->GetActorForwardVector().GetSafeNormal2D();
		const float DistM = (Mode == "escort") ? 28.3f : (MoveName == "Slam" || MoveName == "Swing" || MoveName == "Clock" || MoveName == "Ripples" || MoveName == "Carousel") ? 18.f : 24.f;
		const FVector2f BossAt(float(CarPos.X + CarFwd.X * DistM * 100.), float(CarPos.Y + CarFwd.Y * DistM * 100.));
		T->CallBoss(BossName);
		FSurfer* S = T->Crowd()->Find(T->BossId); if (!S) return Out;
		S->Pos = S->Was = FVector(BossAt.X, BossAt.Y, T->FloorAt(BossAt));
		S->MaxHealth = 1e9f; S->Health = 1e9f;
		FTripFoes& Foes = T->Enemies();
		FTripBoss* B = Foes.Alive.FindByPredicate([S](const FTripBoss& X) { return X.Id == S->Id; }); if (!B) return Out;
		B->Phase = Phase; B->Health = S->Health; B->Rest = 0.f; B->Time = 0.f; B->Behind = 0.f;
		if (BossName == "SurferKing" && MoveName != "Arena") { B->Middle = FVector2f(float(CarPos.X), float(CarPos.Y)); B->Court = TripSettings::KingCourt * 100.f; }
		Foes.HitRest = 0.; Foes.Leeway = 1.f; Foes.Dangers.Reset(); T->Crowd()->Waves.Reset();

		Out.bStarted = Foes.StartMove(*T, *S, *B, MoveName);
		if (!Out.bStarted) return Out;
		const FVector2f ChargeDir = B->Way;
		const FVector2f ChargeOrigin = S->Flat();
		const FVector2f ChargeSide(-ChargeDir.Y, ChargeDir.X);
		int32 SeenDangers = Foes.Dangers.Num();
		int32 SeenWaves = T->Crowd()->Waves.Num();
		const double StartClock = T->Crowd()->Clock();
		double WaveLaneAt = -1.;
		bool bDonutPopped = false;
		FTripBot Good; Good.Who = "good"; Good.Dice.Initialize(7);

		for (int32 Step = 0; Step < 60 * 10; ++Step)
		{
			const double Clock = T->Crowd()->Clock();
			const float SimT = float(Clock - StartClock);
			ABuggyPawn& Car = *T->Car();
			Car.bAutoDrive = true;
			FBuggyInput& In = Car.AutoInput;
			In = FBuggyInput();
			const FVector P3 = Car.GetActorLocation();
			const FVector2f P(float(P3.X), float(P3.Y));
			const FVector F3 = Car.GetActorForwardVector().GetSafeNormal2D();
			const FVector2f F(float(F3.X), float(F3.Y));
			const auto SteerTo = [&](const FVector2f& Target, float Throttle = 1.f, bool bBoost = false)
			{
				const FVector2f Dir = (Target - P).GetSafeNormal();
				const float Cross = F.X * Dir.Y - F.Y * Dir.X;
				const float Dot = F.X * Dir.X + F.Y * Dir.Y;
				In.Throttle = Dot < -.3f ? -0.5f : Throttle;
				In.Steer = FMath::Clamp(Cross * 2.5f, -1.f, 1.f);
				if (Dot < 0.f && FMath::Abs(Cross) < .3f) In.Steer = 1.f;
				In.bBoost = bBoost;
			};

			if (Mode == "still") { /* parked */ }
			else if (Mode == "straight") { In.Throttle = 1.f; }
			else if (Mode == "charge_edge")
			{
				const FVector2f Edge = ChargeOrigin + ChargeDir * 1800.f + ChargeSide * 330.f;
				Car.PlaceAt(FVector(Edge.X, Edge.Y, T->FloorAt(Edge) + 145.), FVector(ChargeDir.X, ChargeDir.Y, 0.));
			}
			else if (Mode == "charge_far")
			{
				const FVector2f Far = ChargeOrigin + ChargeDir * 1800.f + ChargeSide * 600.f;
				Car.PlaceAt(FVector(Far.X, Far.Y, T->FloorAt(Far) + 145.), FVector(ChargeDir.X, ChargeDir.Y, 0.));
			}
			else if (Mode == "sign")
			{
				if (MoveName == "Donuts")
				{
					for (const FTripDanger& D : Foes.Dangers) if (D.Kind == FTripDanger::EKind::Donut && D.bDone) bDonutPopped = true;
					if (!bDonutPopped) SteerTo(B->Aim, FVector2f::Distance(P, B->Aim) > 350.f ? 1.f : 0.f);
					else SteerTo(B->Aim + (P - B->Aim).GetSafeNormal() * 1800.f, 1.f, true);
				}
				else if (MoveName == "Slam")
				{
					In.Throttle = 1.f;
					for (const FTripDanger& D : Foes.Dangers) if (D.Kind == FTripDanger::EKind::Front && D.Reaches(P, Clock, .45f, 220.f)) In.bBoost = true;
				}
				else if (MoveName == "Swing")
				{
					const FVector2f Back = S->Flat() - B->Way * 1400.f;
					SteerTo(Back, 1.f, true);
				}
				else if (MoveName == "Carousel")
				{
					float TurnDir = 1.f;
					for (const FTripDanger& D : Foes.Dangers) if (D.Turns != 0.f) TurnDir = FMath::Sign(D.Turns);
					const FVector2f OutV = (P - S->Flat()).GetSafeNormal();
					const FVector2f Tang(-OutV.Y * TurnDir, OutV.X * TurnDir);
					SteerTo(S->Flat() + OutV * 1800.f + Tang * 1200.f, 1.f, false);
				}
				else if (MoveName == "Clock")
				{
					const FVector2f OutV = (P - S->Flat()).GetSafeNormal();
					const FVector2f Tang(-OutV.Y * B->Spin, OutV.X * B->Spin);
					SteerTo(S->Flat() + OutV * 1800.f + Tang * 1400.f, 1.f, true);
				}
				else if (MoveName == "Ripples")
				{
					bool bRing0Done = false;
					for (const FTripDanger& D : Foes.Dangers) if (D.Kind == FTripDanger::EKind::Circle && D.bDone) bRing0Done = true;
					if (!bRing0Done) SteerTo(S->Flat() + (P - S->Flat()).GetSafeNormal() * 1050.f, FVector2f::Distance(P, S->Flat()) < 900.f ? 1.f : 0.f);
					else SteerTo(S->Flat() + (P - S->Flat()).GetSafeNormal() * 400.f, FVector2f::Distance(P, S->Flat()) > 500.f ? 1.f : 0.f, true);
				}
				else if (MoveName == "Wave")
				{
					if (WaveLaneAt < 0.)
						for (const FTripDanger& D : Foes.Dangers) if (D.Kind == FTripDanger::EKind::Lane) WaveLaneAt = Clock;
					if (WaveLaneAt >= 0.)
					{
						const FVector2f Side(-CarFwd.Y, CarFwd.X);
						SteerTo(P + Side * 2500.f, 1.f, true);
					}
					else In.Throttle = 1.f;
				}
				else Good.Drive(*T, 1.f / 60.f);
			}

			const float Had = T->Health;
			W->Step(1.f / 60.f);
			const float Dmg = FMath::Max(Had - T->Health, 0.f);
			if (Dmg > 0.f) { ++Out.Hits; Out.DamagePct += 100.f * Dmg / T->MaxHealth; }
			T->HealCar(T->MaxHealth);
			if (T->Loot()->IsPicking()) T->Choose(0);

			S = T->Crowd()->Find(T->BossId);
			B = S ? Foes.Alive.FindByPredicate([S](const FTripBoss& X) { return X.Id == S->Id; }) : nullptr;
			if (!S || !B) break;
			if (B->Court > 0.f) Out.CourtOut = FMath::Max(Out.CourtOut, (FVector2f::Distance(S->Flat(), B->Middle) - B->Court) * .01f);
			if (Foes.Dangers.Num() > SeenDangers) SeenDangers = Foes.Dangers.Num();
			if (T->Crowd()->Waves.Num() > SeenWaves) SeenWaves = T->Crowd()->Waves.Num();
			for (const FTripDanger& D : Foes.Dangers)
				if (D.bDone && D.Damage > 0.f && D.Kind == FTripDanger::EKind::Lane && D.Turns == 0.f)
					Out.LingerMax = FMath::Max(Out.LingerMax, float(D.Ends - D.Lands));
			if (B->Act.IsNone() && Foes.Dangers.IsEmpty() && T->Crowd()->Waves.IsEmpty() && SimT > 1.5f) break;
			if (B->Act != MoveName && B->Act == "Leap" && SimT < 3.5f) Out.bAborted = true;
		}
		Out.Dangers = SeenDangers;
		Out.Waves = SeenWaves;
		return Out;
	}

	int AuditMoves(const std::string& Repo)
	{
		FHarnessFiles::Saved = "/tmp/bosses_move/main/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		ApplyTripEnv(Repo);
		UWorld* W = FStage::Open(TEXT("-TripSeed=7"), 7); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
		TArray<TPair<FName, FName>> Pairs;
		for (const FTripBossInfo& Info : T->Enemies().Bosses)
			for (const TArray<FName>& Act : Info.Acts)
				for (const FName M : Act)
					Pairs.AddUnique({ Info.Name, M });

		std::printf("%-14s %-10s | %-18s | %-16s | %-16s | Notes\n", "Boss", "Move", "Still (hits/dmg%)", "Straight", "SignDodge");
		std::fflush(stdout);
		int32 Live = 0;
		for (const auto& P : Pairs)
		{
			if (Live >= 4) { wait(nullptr); --Live; }
			const pid_t Child = fork();
			if (!Child)
			{
				const FMoveTrial Still = RunMoveTrial(Repo, P.Key, P.Value, 0, "still");
				const FMoveTrial Str = RunMoveTrial(Repo, P.Key, P.Value, 0, "straight");
				const FMoveTrial Sign = RunMoveTrial(Repo, P.Key, P.Value, 0, "sign");
				const FMoveTrial Esc = RunMoveTrial(Repo, P.Key, P.Value, 0, "escort");
				std::string Notes;
				if (!Esc.bStarted) Notes += "REJECT@28.3m ";
				if (Still.LingerMax > 0.2f || Str.LingerMax > 0.2f) Notes += "LINGER_RED=" + std::to_string(int(FMath::Max(Still.LingerMax, Str.LingerMax) * 10) / 10.f).substr(0, 3) + "s ";
				if (Str.bAborted) Notes += "ABORTED_PAST ";
				if (P.Value == "Charge")
				{
					const FMoveTrial Edge = RunMoveTrial(Repo, P.Key, P.Value, 0, "charge_edge");
					const FMoveTrial Far = RunMoveTrial(Repo, P.Key, P.Value, 0, "charge_far");
					Notes += "edge3.3m=" + std::to_string(int(Edge.DamagePct)) + "% far6m=" + std::to_string(int(Far.DamagePct)) + "% ";
					if (P.Key == "SurferKing")
					{
						const FMoveTrial Ph2 = RunMoveTrial(Repo, P.Key, P.Value, 2, "straight");
						Notes += "kingOut=" + std::to_string(int(Ph2.CourtOut)) + "m ";
					}
				}
				std::printf("%-14s %-10s | %d h %4.0f%% (d=%d w=%d) | %d h %4.0f%%       | %d h %4.0f%%       | %s\n",
					ToUtf8(*P.Key.ToString()).c_str(), ToUtf8(*P.Value.ToString()).c_str(),
					Still.Hits, Still.DamagePct, Still.Dangers, Still.Waves,
					Str.Hits, Str.DamagePct,
					Sign.Hits, Sign.DamagePct,
					Notes.c_str());
				std::fflush(stdout);
				_exit(0);
			}
			++Live;
		}
		while (wait(nullptr) > 0) {}
		return 0;
	}
}

int TestBosses(const std::string& Repo, const std::vector<std::string>& More)
{
	std::string Who = "player"; int32 Seeds = 1, Plain = 0;
	for (const std::string& M : More) { const size_t E = M.find('='); if (E == std::string::npos) { if (Plain++) Seeds = std::atoi(M.c_str()); else Who = M; } else if (!SetTripLine(M.substr(0, E), float(std::atof(M.c_str() + E + 1)))) { std::printf("don't know %s\n", M.c_str()); return 1; } }
	if (Who == "moves") return AuditMoves(Repo);
	std::fflush(stdout); int32 Live = 0;
	for (int32 Boss = 0; Boss < 10; ++Boss) for (int32 S = 1; S <= Seeds; ++S) { if (Live >= 4) { wait(nullptr); --Live; } const pid_t P = fork(); if (!P) { One(Repo, Who, Boss, S); _exit(0); } ++Live; }
	while (wait(nullptr) > 0) {} return 0;
}
