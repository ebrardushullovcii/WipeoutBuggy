// The castles, the balloons, the song and the twins on a trip: each does what it should, and each has an answer.   play tripmore <repo> folk
#include "TripMore.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripBot.h"
#include "TripFoes.h"

namespace
{
	struct FFolkRun
	{
		ARoadTrip* T = nullptr; UWorld* World = nullptr; FTripBot Bot;
		TMap<FName, int32>& Did() { return T->Enemies().Folk.Did; }
		void Step(bool bBot, const FBuggyInput& In = FBuggyInput())
		{
			if (bBot || T->IsPicking()) Bot.Drive(*T, 1.f / 60.f); else { T->Car()->bAutoDrive = true; T->Car()->AutoInput = In; }
			T->HealCar(T->CarMax()); World->Step(1.f / 60.f);
		}
		/** So the weapons leave somebody for the test. */
		void Keep(FName Who) { for (FSurfer& S : T->Crowd()->Surfers) if (!S.bDead && S.Info->Name == Who) S.Health = 1e8f; }
		const FSurfer* One(FName Who) { for (const FSurfer& S : T->Crowd()->Surfers) if (!S.bDead && S.Info->Name == Who) return &S; return nullptr; }
		/** Puts the car so many metres from there, looking at it. */
		void Aim(const FVector2f& At, float Metres, float Speed)
		{
			const FVector L = T->Car()->GetActorLocation(); FVector2f Way = (At - FVector2f(L.X, L.Y)).GetSafeNormal(); if (Way.IsNearlyZero()) Way = FVector2f(1.f, 0.f);
			const FVector2f P = At - Way * Metres * 100.f; T->Car()->PlaceAt(FVector(P.X, P.Y, T->FloorAt(P) + 60.f), FVector(Way.X, Way.Y, 0.)); T->Car()->Bump(1.f, 0.f);
			T->Car()->Toss(FVector(Way.X * Speed * 100., Way.Y * Speed * 100., 0.));
		}
	};
	FFolkRun Start(FTripCheck& Say, int Seed)
	{
		FFolkRun R; R.T = Say.Open(Seed); R.World = Say.World; R.Bot.Who = "good"; R.Bot.Dice.Initialize(Seed); TripSettings::BossPeriod = 1e9f;
		for (int i = 0; i < 20 * 60; ++i) R.Step(true);
		return R;
	}
	std::string Counts(FFolkRun& R) { std::string S; for (const auto& P : R.Did()) S += " " + ToUtf8(*P.Key.ToString()) + " " + std::to_string(P.Value); return S; }
}

static FTripMore Folk("folk", [](FTripCheck& Say)
{
	const float Period = TripSettings::BossPeriod;
	// Everybody once, with a good driver at the wheel.
	for (const auto& [What, Does, Answer] : { std::tuple{ "Castles", "Castle", "CastleBoost" }, { "Balloons", "Lifted", "SellerDown" }, { "Lullaby", "Song", "SingerRammed" }, { "Twins", "Hug", "TwinsDown" } })
	for (int Try = 0; Try < 12; ++Try) // a good driver may also run them over before they begin
	{
		FFolkRun R = Start(Say, 11 + Try); R.Did().Reset();
		const bool bKnown = R.T->Enemies().Event(*R.T, What); int Answered = 0, Did = 0;
		for (int i = 0; i < 45 * 60; ++i) { R.Step(true); if (!Did && R.Did().FindRef(Does)) Did = i; if (!Answered && R.Did().FindRef(Answer)) Answered = i; }
		if (Try < 11 && !(bKnown && Did)) continue;
		Say(bKnown && Did, std::string(What) + " does its thing after " + std::to_string(Did / 60) + " s, answered after " + std::to_string(Answered / 60) + " s:" + Counts(R)); break;
	}
	// A castle stops a car that just drives into it, and goes flying with a boost.
	for (const bool bBoost : { false, true }) for (int Try = 0; Try < 6; ++Try)
	{
		// The ground or a fence can get between the two, so each gets a few goes.
		FFolkRun R = Start(Say, 12 + Try); R.T->Enemies().Event(*R.T, "Castles"); FTripFolk& F = R.T->Enemies().Folk;
		const auto Ready = [&] { return F.Castles.FindByPredicate([](const FTripFolk::FCastle& K) { return K.Built >= 1.f; }); };
		R.Bot.Who = "straight"; for (int i = 0; i < 60 * 60 && !Ready(); ++i) { FBuggyInput In; In.Throttle = .6f; R.Step(false, In); }
		const FTripFolk::FCastle* K = Ready(); if (!K) { if (Try == 5) Say(false, "a castle gets built"); continue; }
		const FVector2f At = K->At; const int32 Was = R.T->News.Kills; R.Did().Reset();
		for (int i = 0; i < 4; ++i) R.T->Send("Surfer", At + FVector2f(300.f * i - 450.f, 500.f));
		R.Aim(At, 14.f, 14.f); R.T->Car()->AddBoost(1.f); float Cost = 0.f;
		for (int i = 0; i < 150 && !R.Did().Contains("CastleHit") && !R.Did().Contains("CastleBoost"); ++i) { FBuggyInput In; In.Throttle = 1.f; In.bBoost = bBoost; const float Old = R.T->News.CarBy.FindRef(TEXT("Trip Builder")); R.Step(false, In); Cost += R.T->News.CarBy.FindRef(TEXT("Trip Builder")) - Old; }
		if (Try < 5 && (bBoost ? R.Did().FindRef("CastleBoost") != 1 || R.T->News.Kills <= Was : R.Did().FindRef("CastleHit") != 1 || Cost <= 0.f)) continue;
		if (bBoost) Say(R.Did().FindRef("CastleBoost") == 1 && R.T->News.Kills > Was, "a boost sends the castle flying, and " + std::to_string(R.T->News.Kills - Was) + " people with it");
		else Say(R.Did().FindRef("CastleHit") == 1 && Cost > 0.f, "without a boost it costs the car " + std::to_string(Cost) + ":" + Counts(R));
		break;
	}
	// No seller, no balloons.
	for (int Try = 0; Try < 5; ++Try)
	{
		FFolkRun R = Start(Say, 13 + Try); R.T->Enemies().Event(*R.T, "Balloons"); R.Did().Reset();
		for (int i = 0; i < 40 * 60 && !R.Did().Contains("Lifted"); ++i) { R.Keep("BalloonSeller"); R.Step(true); }
		for (int i = 0; i < 30; ++i) { R.Keep("BalloonSeller"); R.Step(true); }
		// He has a balloon for every time he would fall.
		for (int i = 0; i < 9 && R.One("BalloonSeller"); ++i) { FSurfer* X = R.T->Crowd()->Find(R.One("BalloonSeller")->Id); R.T->Crowd()->Beat(*X, { INDEX_NONE, "Ram" }); R.Step(true); }
		for (int i = 0; i < 20; ++i) R.Step(true);
		if (Try < 4 && !R.Did().FindRef("Dropped")) continue;
		Say(R.Did().FindRef("Dropped") > 0, "who loses the seller falls down:" + Counts(R)); break;
	}
	// A song makes the car slower, and a bump wakes it.
	for (int Try = 0; Try < 6; ++Try)
	{
		FFolkRun R = Start(Say, 14 + Try); float Calm = 0.f, Sung = 1e9f; R.Bot.Who = "straight";
		FBuggyInput In; In.Throttle = 1.f;
		for (int i = 0; i < 6 * 60; ++i) { R.Step(false, In); Calm = FMath::Max(Calm, float(R.T->Car()->GetState().Velocity.Size2D())); }
		R.T->Enemies().Event(*R.T, "Lullaby"); R.Did().Reset();
		for (int i = 0; i < 40 * 60 && R.T->Enemies().Folk.Sleepy() < .95f; ++i) R.Step(false, In);
		for (int i = 0; i < 90 && R.T->Enemies().Folk.Sleepy() > .9f; ++i) { R.Step(false, In); Sung = FMath::Min(Sung, float(R.T->Car()->GetState().Velocity.Size2D())); }
		const bool bSlow = Sung < Calm * .85f; const std::string Slow = Counts(R);
		if (const FSurfer* S = R.One("Lullaby")) { R.Aim(S->Flat(), 9.f, 13.f); for (int i = 0; i < 120 && !R.Did().Contains("SingerRammed"); ++i) R.Step(false, In); }
		if (Try < 5 && !(bSlow && R.Did().FindRef("SingerRammed") > 0 && R.T->Enemies().Folk.Sleepy() < .5f)) continue;
		Say(bSlow, "the song slows the car from " + std::to_string(int(Calm / 100)) + " to " + std::to_string(int(Sung / 100)) + " m/s:" + Slow);
		Say(R.Did().FindRef("SingerRammed") > 0 && R.T->Enemies().Folk.Sleepy() < .5f, "ramming the singer wakes the car:" + Counts(R)); break;
	}
	// One twin alone gets up again. Both in a few seconds stay down.
	{
		FFolkRun R = Start(Say, 15); R.T->Enemies().Event(*R.T, "Twins");
		for (int i = 0; i < 10 * 60 && !R.One("Twins"); ++i) R.Step(true);
		for (int i = 0; i < 60; ++i) { R.Keep("Twins"); R.Step(true); }
		const auto Count = [&] { int32 N = 0; for (const FSurfer& S : R.T->Crowd()->Surfers) N += !S.bDead && S.Info->Name == "Twins"; return N; };
		const auto Beat = [&](int32 Most) { TArray<int32> Ids; for (const FSurfer& S : R.T->Crowd()->Surfers) if (!S.bDead && S.Info->Name == "Twins") Ids.Add(S.Id); for (const int32 Id : Ids) if (Most-- > 0) if (FSurfer* X = R.T->Crowd()->Find(Id)) R.T->Crowd()->Hurt(*X, 1e9f, { INDEX_NONE, "Ram" }); };
		R.Did().Reset(); const int32 Before = Count(); Beat(1); for (int i = 0; i < 30; ++i) { R.Keep("Twins"); R.Step(true); }
		const int32 Less = Count(), Paid = R.Did().FindRef("TwinsDown"); for (int i = 0; i < 9 * 60; ++i) { R.Keep("Twins"); R.Step(true); }
		const int32 Back = Count(); Beat(99); for (int i = 0; i < 5; ++i) R.Step(true); Beat(99); for (int i = 0; i < 60; ++i) R.Step(true);
		Say(Before > 1 && !Paid && R.Did().FindRef("TwinsDown") > 0, "twins: " + std::to_string(Before) + ", one falls: " + std::to_string(Less) + ", a while later: " + std::to_string(Back) + ", both fall: " + std::to_string(Count()) + Counts(R));
	}
	// A trip goes on after a break in the middle of it all, and the other way round nothing stays behind in the next trip.
	{
		FFolkRun R = Start(Say, 16); for (const char* What : { "Castles", "Lullaby", "Twins", "Balloons" }) R.T->Enemies().Event(*R.T, What);
		for (int i = 0; i < 12 * 60; ++i) R.Step(true);
		R = Start(Say, 17); Say(R.T->Enemies().Folk.Castles.IsEmpty() && R.T->Enemies().Folk.Sleepy() <= 0.f, "a new trip starts without castles and wide awake");
	}
	TripSettings::BossPeriod = Period;
});

// The kite captain's wind pushes, and steering against it helps. His hook pulls the car in and lifts it, and a boost tears it off.
static FTripMore Captain("captain", [](FTripCheck& Say)
{
	const float Period = TripSettings::BossPeriod;
	const auto Meet = [&](FFolkRun& R, FName Act) -> FTripBoss*
	{
		R.T->CallBoss("KiteCaptain"); for (int i = 0; i < 90; ++i) R.Step(true);
		for (FTripBoss& B : R.T->Enemies().Alive) if (FSurfer* S = R.T->Crowd()->Find(B.Id)) { B.Open = 0.f; S->StopUntil = 0.; B.Act = NAME_None; if (R.T->Enemies().StartMove(*R.T, *S, B, Act)) return &B; }
		return nullptr;
	};
	float Off[2] = { 0.f, 0.f };
	// What lies in the way differs from place to place, so it counts over three.
	for (const int Place : { 21, 22, 23 }) for (const bool bAgainst : { false, true })
	{
		FFolkRun R = Start(Say, std::getenv("SEED") ? std::atoi(std::getenv("SEED")) : Place); const FTripBoss* B = Meet(R, "Gust"); if (!B) { Say(false, "the captain starts his fan"); return; }
		const int32 Id = B->Id; FVector2f Wind(0.f, 0.f), From(0.f, 0.f), Went(0.f, 0.f);
		for (int i = 0; i < 260; ++i)
		{
			const FTripBoss* Now = R.T->Enemies().Alive.FindByPredicate([Id](const FTripBoss& X) { return X.Id == Id; }); if (!Now || Now->Act != "Gust") break;
			const FVector L = R.T->Car()->GetActorLocation(), F = R.T->Car()->GetActorForwardVector(); Went = FVector2f(L.X, L.Y);
			if (Now->State && Wind.IsNearlyZero()) { Wind = Now->Way; From = Went; }
			FBuggyInput In; In.Throttle = .7f; if (bAgainst && i > 60) In.Steer = FMath::Clamp(-(F.X * Wind.Y - F.Y * Wind.X) * 3.f, -1.f, 1.f);
			R.Step(false, In);
		}
		Off[bAgainst] += FVector2f::DotProduct(Went - From, Wind) * .01f / 3.f;
	}
	Say(Off[0] > 6.f && Off[1] < Off[0] - 4.f, "the wind carries the car " + std::to_string(Off[0]) + " m, and " + std::to_string(Off[1]) + " m when it steers against it");
	for (const bool bBoost : { false, true })
	{
		FFolkRun R = Start(Say, 22); const FTripBoss* B = Meet(R, "Hook"); if (!B) { Say(false, "the captain throws his hook"); return; }
		const int32 Id = B->Id; float Cost = 0.f; bool bHad = false, bLost = false; const float Old = R.T->News.CarBy.FindRef(TEXT("Trip KiteCaptain"));
		for (int i = 0; i < 260; ++i)
		{
			FTripBoss* Now = R.T->Enemies().Alive.FindByPredicate([Id](const FTripBoss& X) { return X.Id == Id; }); if (!Now) break;
			const bool bHas = Now->Act == "Hook" && Now->Roped > 0.; bLost |= bHad && !bHas; bHad |= bHas;
			// Stands on the line on purpose.
			if (Now->State == 1 && !bHad && !Now->Way.IsNearlyZero() && i < 60) { const FVector2f P = Now->Aim + Now->Way * 1800.f; R.T->Car()->PlaceAt(FVector(P.X, P.Y, R.T->FloorAt(P) + 60.f), FVector(Now->Way.X, Now->Way.Y, 0.)); }
			FBuggyInput In; In.Throttle = bHas && bBoost ? 1.f : 0.f; In.bBoost = bHas && bBoost; if (bBoost) R.T->Car()->AddBoost(1.f); R.Step(false, In);
			if (bLost) break;
		}
		Cost = R.T->News.CarBy.FindRef(TEXT("Trip KiteCaptain")) - Old;
		const bool bTorn = R.T->Meta.Counts().FindRef("HooksTorn") > 0.f;
		Say(bHad && bLost && bTorn == bBoost && (Cost > 0.f) == !bBoost, std::string("the hook ") + (bBoost ? "comes off with a boost" : "lifts the car if nobody does anything") + ", cost " + std::to_string(Cost));
	}
	TripSettings::BossPeriod = Period;
});
