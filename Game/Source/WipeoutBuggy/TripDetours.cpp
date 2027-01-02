// Detours: after winning a route on Hard, climb ten cumulative rules for one-time gas money and stars on the route card.
// The ten steps live in data/trip_detours.csv. Each step adds one rule that changes how you drive on top of the earlier ones:
//   NoWrench           sights never repair the car (checked by TripStops.cpp)
//   NoRolls            no card can be rolled again or thrown out
//   LevelThief         a chest thief who gets away steals a weapon level (or half your XP at level 1)
//   NoExits            the road home is closed: no exits open after bosses (checked by TripRoute.cpp)
//   ExtraElites 45     an extra elite joins the road every so many seconds
//   KeepRolling 28     slower than this km/h for three seconds hurts the car
//   BossPairs          every boss brings a second one along
//   WatchPaint .012    ramming surfers without boost costs this share of car health
//   RoadBlocks 35      extra crossing walls, rings and stampedes block the road
//   ElitesOnly 22      nonstop elites join the road and tough spawns gain elite twists
#include "TripDetours.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripRoute.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	TArray<TripDetours::FStep> StepRows;

	TArray<TripDetours::FStatMod> ParseStats(const FString& Text)
	{
		TArray<TripDetours::FStatMod> Out;
		TArray<FString> Parts;
		Text.ParseIntoArray(Parts, TEXT("|"));
		for (const FString& Part : Parts)
		{
			TArray<FString> Words;
			Part.TrimStartAndEnd().ParseIntoArray(Words, TEXT(" "));
			if (Words.Num() < 2 || Words[0] == TEXT("None")) continue;
			Out.Add({ FName(*Words[0]), FCString::Atof(*Words[1]) });
		}
		return Out;
	}

	void ParseRule(const FString& Text, FName& RuleOut, float& ArgOut)
	{
		RuleOut = NAME_None; ArgOut = 0.f;
		TArray<FString> Words;
		Text.TrimStartAndEnd().ParseIntoArray(Words, TEXT(" "));
		if (Words.IsEmpty() || Words[0] == TEXT("None")) return;
		RuleOut = FName(*Words[0]);
		if (Words.Num() > 1) ArgOut = FCString::Atof(*Words[1]);
	}

	FName BestKey(FName Route) { return FName(*(TEXT("Detour.Best.") + Route.ToString())); }
	FName PickKey(FName Route) { return FName(*(TEXT("Detour.Pick.") + Route.ToString())); }
	FName PaidKey(FName Route, int32 Step) { return FName(*FString::Printf(TEXT("Detour.Paid.%s.%d"), *Route.ToString(), Step)); }

	bool FeatureOpen(FName Name) { return FTripBook::Get().IsOpen("Feature", Name); }

	int32 TopRouteCount()
	{
		int32 Count = 0;
		for (const FTripRoute& R : TripRoutes::All()) Count += TripDetours::Best(R.Name) >= TripDetours::MostSteps;
		return Count;
	}
}

const TArray<TripDetours::FStep>& TripDetours::All()
{
	if (StepRows.Num()) return StepRows;
	TripTables::Read(TEXT("trip_detours.csv"), [](const FDataRow& R)
	{
		FStep S;
		S.Step = R.Int("Step");
		S.Name = R.Name("Name");
		S.Title = R.Text("DisplayName");
		S.Pay = R.Int("Pay");
		S.Stats = ParseStats(R.Text("Stats"));
		ParseRule(R.Text("Rule"), S.Rule, S.Arg);
		S.Icon = R.Text("Icon");
		S.What = R.Text("What");
		if (S.Step >= 1 && S.Step <= MostSteps) StepRows.Add(MoveTemp(S));
	});
	StepRows.Sort([](const FStep& A, const FStep& B) { return A.Step < B.Step; });
	return StepRows;
}

const TripDetours::FStep* TripDetours::Find(int32 Step)
{
	if (Step < 1) return nullptr;
	return All().FindByPredicate([Step](const FStep& S) { return S.Step == Step; });
}

void TripDetours::Reload() { StepRows.Reset(); }

bool TripDetours::IsOpen(FName Route)
{
	if (Route.IsNone()) return false;
	return !TripSettings::bChallenges || FTripBook::Get().Finished(Route, "Hard");
}

int32 TripDetours::Best(FName Route)
{
	return Route.IsNone() ? 0 : FMath::Clamp(FMath::RoundToInt(FTripBook::Get().Note(BestKey(Route))), 0, MostSteps);
}

int32 TripDetours::MaxOpen(FName Route)
{
	if (!IsOpen(Route)) return 0;
	if (!TripSettings::bChallenges) return MostSteps;
	return FMath::Min(Best(Route) + 1, MostSteps);
}

int32 TripDetours::Picked(FName Route)
{
	if (Forced != INDEX_NONE) return FMath::Clamp(Forced, 0, MostSteps);
	const int32 Top = MaxOpen(Route);
	if (Top <= 0) return 0;
	return FMath::Clamp(FMath::RoundToInt(FTripBook::Get().Note(PickKey(Route))), 0, Top);
}

bool TripDetours::Pick(FName Route, int32 Step)
{
	const int32 Top = MaxOpen(Route);
	if (Top <= 0) return false;
	const int32 Clamped = FMath::Clamp(Step, 0, Top);
	FTripBook& Book = FTripBook::Get();
	Book.SetNote(PickKey(Route), float(Clamped));
	// A detour builds on Hard (or Wipeout): don't leave Easy or Medium picked when turning one on.
	if (Clamped > 0 && Book.Hardness() != "Hard" && Book.Hardness() != "Wipeout") Book.Pick("Level", "Hard");
	return true;
}

bool TripDetours::StepPick(ARoadTrip& Trip, FName Route, int32 Delta)
{
	const int32 Top = MaxOpen(Route);
	if (Top <= 0) { Trip.Noise2D("Denied"); return false; }
	const int32 NowStep = Picked(Route);
	const int32 Span = Top + 1;
	const int32 NextStep = (NowStep + Delta + Span) % Span;
	Pick(Route, NextStep);
	Trip.Noise2D("Trick");
	return true;
}

bool TripDetours::IsPaid(FName Route, int32 Step)
{
	return Step >= 1 && FTripBook::Get().Note(PaidKey(Route, Step)) > 0.f;
}

// ---------------------------------------------------------------- runtime extra

struct FTripDetours : FTripExtra
{
	virtual FName Name() const override { return "Detours"; }

	int32 StepNow = 0;
	FName RouteNow;
	bool bAwarded = false;
	float SlowFor = 0.f, Hurt = 0.f, NextHurt = 0.f;
	float NextElite = 0.f, NextBlock = 0.f, NextVip = 0.f, ShoutLeft = 0.f;
	int32 RammedWas = 0, ThiefWas = 0, PairFor = 0, BlockKind = 0, Stolen = 0;
	FString Shout;

	bool HasRule(FName RuleName, float* ArgOut = nullptr) const
	{
		if (StepNow <= 0) return false;
		for (const TripDetours::FStep& S : TripDetours::All())
		{
			if (S.Step > StepNow) break;
			if (S.Rule == RuleName) { if (ArgOut) *ArgOut = S.Arg; return true; }
		}
		return false;
	}

	void ResetRun()
	{
		*this = FTripDetours();
	}

	void ApplyLive(ARoadTrip& Trip, int32 NewStep)
	{
		StepNow = FMath::Clamp(NewStep, 0, TripDetours::MostSteps);
		RouteNow = Trip.Journey.Route.Name;
		SlowFor = Hurt = NextHurt = ShoutLeft = 0.f;
		NextElite = NextBlock = NextVip = 0.f;
		RammedWas = Trip.News.Rammed;
		ThiefWas = Trip.HuntId;
		PairFor = 0;
		if (HasRule("NoRolls")) Trip.Meta.Rolls = Trip.Meta.Throws = 0;
		if (HasRule("NoExits")) Trip.Journey.Close(Trip);
		Trip.Meta.Refresh(Trip);
	}

	void StealLevel(ARoadTrip& Trip)
	{
		FLoadout& Load = Trip.Weapons->Load;
		int32 BestIdx = INDEX_NONE, BestLv = 1;
		for (int32 i = 0; i < Load.Weapons.Num(); ++i)
		{
			const FCarried& C = Load.Weapons[i];
			if (!C.bEvolved && C.Level > BestLv) { BestLv = C.Level; BestIdx = i; }
		}
		++Stolen;
		if (BestIdx != INDEX_NONE)
		{
			const FName Gun = Load.Weapons[BestIdx].Name;
			Load.Weapons[BestIdx].Level = FMath::Max(1, BestLv - 1);
			Trip.Weapons->Refresh();
			Trip.Say(FString::Printf(TEXT("Chest thief escaped!   /   Stole a level from %s"), *TripCards::Title(Load, Gun)), true);
		}
		else
		{
			Trip.Xp = FMath::FloorToInt(Trip.Xp * .5f);
			Trip.Say(TEXT("Chest thief escaped!   /   Ran off with half your XP"), true);
		}
		Trip.Noise2D("Denied");
		Shout = TEXT("Level stolen!");
		ShoutLeft = 2.5f;
	}

	static int32 LiveEliteCount(const ARoadTrip& Trip)
	{
		int32 Count = 0;
		for (const FSurfer& S : Trip.Crowd()->Surfers)
			if (!S.bDead && !S.Info->bBoss && Trip.Foes.TwistOf(S.Id) != ETripTwist::None) ++Count;
		return Count;
	}

	void PromoteCrowd(ARoadTrip& Trip)
	{
		int32 Live = LiveEliteCount(Trip);
		if (Live >= 6) return;
		for (FSurfer& S : Trip.Crowd()->Surfers)
		{
			if (Live >= 6) break;
			if (S.bDead || S.Info->bBoss || S.Id == Trip.HuntId || S.MaxHealth <= 40.f) continue;
			if (Trip.Foes.TwistOf(S.Id) != ETripTwist::None) continue;
			const int32 Heat = int32(Trip.Heat());
			const ETripTwist Twist = ETripTwist(Trip.Dice.RandRange(1, Heat < 2 ? 3 : int32(ETripTwist::Num) - 1));
			FTripMind& Mind = Trip.Foes.Minds.FindOrAdd(S.Id);
			Mind.Twist = Twist;
			Mind.Next = 2.5f;
			S.Size *= Twist == ETripTwist::Giant ? 1.55f : 1.3f;
			Trip.Effects->Ring(S.Pos, 300.f * S.Size, FTripFoes::TwistColor(Twist), .5f);
			++Live;
		}
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		ResetRun();
		// A dare runs with its own car, route and rules, never a detour.
		if (!FTripBook::Get().Loan.Dare.IsNone()) return;
		RouteNow = Trip.Journey.Route.Name;
		int32 Wanted = (Trip.Journey.Level.Name == "Hard" || Trip.Journey.Level.Name == "Wipeout" || TripDetours::Forced != INDEX_NONE) ? TripDetours::Picked(RouteNow) : 0;
		int32 CmdStep = INDEX_NONE;
		if (FParse::Value(FCommandLine::Get(), TEXT("TripDetour="), CmdStep)) Wanted = FMath::Clamp(CmdStep, 0, TripDetours::MostSteps);
		StepNow = FMath::Clamp(Wanted, 0, TripDetours::MostSteps);
		RammedWas = Trip.News.Rammed;
		if (StepNow <= 0) return;
		if (HasRule("NoRolls")) Trip.Meta.Rolls = Trip.Meta.Throws = 0;
		if (HasRule("NoExits")) Trip.Journey.Close(Trip);
		if (FeatureOpen("BackRoad")) Trip.Xp += Trip.Need();
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		// Permanent challenge features (checked safely even when StepNow == 0).
		if (FeatureOpen("RoadsideWrench")) Put("BossHeal", .1f);
		if (FeatureOpen("DetourGuide"))
		{
			const int32 Tops = TopRouteCount();
			if (Tops > 0) Put("Damage", .02f * float(Tops));
		}
		if (FeatureOpen("LongHaul") && (Trip.Journey.Level.Name == "Hard" || Trip.Journey.Level.Name == "Wipeout")) Put("Money", .15f);
		if (StepNow <= 0) return;
		if (FeatureOpen("TollPass")) Put("Money", .25f);
		for (const TripDetours::FStep& S : TripDetours::All())
		{
			if (S.Step > StepNow) break;
			for (const TripDetours::FStatMod& M : S.Stats) Put(M.Stat, M.Value);
		}
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (StepNow <= 0 || Trip.IsOver()) return;
		const float Time = Trip.News.RoundSeconds;
		const FBuggyState& Car = Trip.Buggy->GetState();
		const float Kmh = float(Car.Velocity.Size2D()) * .036f;

		if (ShoutLeft > 0.f) { if ((ShoutLeft -= Dt) <= 0.f) Shout.Reset(); }
		else Shout.Reset();

		// Step 2: keep rolls and throws locked even after boss drops or souvenirs.
		if (HasRule("NoRolls")) { Trip.Meta.Rolls = 0; Trip.Meta.Throws = 0; }

		// Step 3: track chest thief escape -> steal a weapon level!
		if (HasRule("LevelThief"))
		{
			if (ThiefWas)
			{
				const FSurfer* Found = Trip.Crowd()->Find(ThiefWas);
				if (!Found)
				{
					if (Trip.RushLeft > 0.f) Trip.Meta.Count("DetourThieves", 1.f);
					ThiefWas = 0;
				}
				else if (Trip.HuntId == 0 && Trip.RushLeft <= 0.f)
				{
					StealLevel(Trip);
					ThiefWas = 0;
				}
			}
			else if (Trip.HuntId && Trip.Crowd()->Find(Trip.HuntId))
			{
				ThiefWas = Trip.HuntId;
			}
		}

		// Step 4: keep exits closed.
		if (HasRule("NoExits") && Trip.Journey.IsOpen()) Trip.Journey.Close(Trip);

		// Step 5: extra elites on a cadence.
		if (float Every = 0.f; HasRule("ExtraElites", &Every) && Every > 1.f && !Trip.Journey.IsBetween() && Trip.Moment.HoldLeft <= 0.f)
		{
			if (NextElite <= 0.f) NextElite = Time + Every * .6f;
			if (Time >= NextElite)
			{
				NextElite = Time + Every;
				const int32 Cap = HasRule("ElitesOnly") ? 8 : 4;
				if (TripSettings::bElites && LiveEliteCount(Trip) < Cap) Trip.Foes.SendElite(Trip);
			}
		}

		// Step 6: keep rolling above speed floor.
		if (float MinKmh = 0.f; HasRule("KeepRolling", &MinKmh) && MinKmh > 0.f)
		{
			const bool bSafe = Time < 6.f || Kmh >= MinKmh || Trip.Moment.HoldLeft > 0.f || Trip.Journey.IsBetween();
			SlowFor = bSafe ? 0.f : SlowFor + Dt;
			if (SlowFor > .8f && ShoutLeft <= 0.f) Shout = TEXT("Keep rolling!");
			if (SlowFor > 3.f) Hurt += .05f * Dt;
		}

		// Step 7: bosses come in pairs (respects TripDares Pairs so we don't spawn a third).
		if (HasRule("BossPairs"))
		{
			if (Trip.BossId && PairFor != Trip.BossId)
			{
				PairFor = Trip.BossId;
				if (Trip.Foes.BossesAlive() < 2)
				{
					Trip.Foes.SendBoss(Trip, 70.f);
					Trip.Say(TEXT("Double trouble!   /   Two bosses on the road"), true);
				}
			}
		}

		// Step 8: unboosted ramming scrapes the paint.
		if (float Scrape = 0.f; HasRule("WatchPaint", &Scrape) && Scrape > 0.f)
		{
			if (Trip.News.Rammed > RammedWas && !Car.bBoosting && Time > 1.f)
			{
				Hurt += Scrape * float(FMath::Min(Trip.News.Rammed - RammedWas, 6));
				if (ShoutLeft <= 0.f) { Shout = TEXT("Watch the paint!"); ShoutLeft = .9f; }
			}
		}
		RammedWas = Trip.News.Rammed;

		// Step 9: extra roadblocks and crossing formations between bosses.
		if (float Every = 0.f; HasRule("RoadBlocks", &Every) && Every > 1.f && !Trip.BossId && Trip.Moment.HoldLeft <= 0.f && !Trip.Journey.IsBetween())
		{
			if (NextBlock <= 0.f) NextBlock = Time + Every * .7f;
			if (Time >= NextBlock)
			{
				NextBlock = Time + Every;
				const int32 Pick = BlockKind++ % 3;
				if (Pick == 0) Trip.CrossKind(1);
				else if (Pick == 1) Trip.Foes.Event(Trip, "Ring");
				else Trip.Foes.Event(Trip, "Stampede");
			}
		}

		// Step 10: VIP lane — nonstop elites and twisted escorts.
		if (float Every = 0.f; HasRule("ElitesOnly", &Every) && Every > 1.f && !Trip.Journey.IsBetween() && Trip.Moment.HoldLeft <= 0.f)
		{
			if (NextVip <= 0.f) NextVip = Time + 12.f;
			if (Time >= NextVip)
			{
				NextVip = Time + Every;
				if (TripSettings::bElites && LiveEliteCount(Trip) < 8) Trip.Foes.SendElite(Trip);
				PromoteCrowd(Trip);
			}
		}

		if (Hurt > 0.f && Time >= NextHurt)
		{
			NextHurt = Time + .5f;
			Trip.HurtCar(Hurt * Trip.MaxHealth, TEXT("Detour"), nullptr);
			Hurt = 0.f;
		}
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		if (StepNow <= 0) return;
		if (HasRule("NoRolls")) Trip.Meta.Rolls = Trip.Meta.Throws = 0;
		if (HasRule("BossPairs")) Trip.Meta.Count("DetourPairs", 1.f);
	}

	virtual void End(ARoadTrip& Trip) override
	{
		if (StepNow <= 0 || !Trip.bWonTrip || bAwarded) return;
		if (!FTripBook::Get().Loan.Dare.IsNone()) return;
		bAwarded = true;
		FTripBook& Book = FTripBook::Get();
		const FName Route = RouteNow.IsNone() ? Trip.Journey.Route.Name : RouteNow;
		const int32 OldBest = TripDetours::Best(Route);
		const bool bFirstClear = !TripDetours::IsPaid(Route, StepNow);

		if (bFirstClear)
		{
			Book.SetNote(PaidKey(Route, StepNow), 1.f);
			if (const TripDetours::FStep* Info = TripDetours::Find(StepNow); Info && Info->Pay > 0)
			{
				Trip.Meta.Count("Money", float(Info->Pay));
			}
			Trip.Meta.Count("Detours", 1.f);
		}
		if (StepNow > OldBest) Book.SetNote(BestKey(Route), float(StepNow));
		if (OldBest == 0) Trip.Meta.Count("DetourRoutes", 1.f);
		if (StepNow >= TripDetours::MostSteps && OldBest < TripDetours::MostSteps) Trip.Meta.Count("DetourTops", 1.f);
		Trip.Meta.Best("DetourStep", float(StepNow));
	}

	virtual void Leave() override { ResetRun(); }

	virtual void Keep(FJsonObject& Out) const override
	{
		if (StepNow <= 0) return;
		Out.SetNumberField(TEXT("detourStep"), StepNow);
		Out.SetStringField(TEXT("detourRoute"), RouteNow.ToString());
		Out.SetBoolField(TEXT("detourAwarded"), bAwarded);
		Out.SetNumberField(TEXT("detourSlow"), SlowFor);
		Out.SetNumberField(TEXT("detourElite"), NextElite);
		Out.SetNumberField(TEXT("detourBlock"), NextBlock);
		Out.SetNumberField(TEXT("detourVip"), NextVip);
		Out.SetNumberField(TEXT("detourPair"), PairFor);
		Out.SetNumberField(TEXT("detourBlockKind"), BlockKind);
		Out.SetNumberField(TEXT("detourStolen"), Stolen);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		ResetRun();
		double V = 0.;
		if (!From.TryGetNumberField(TEXT("detourStep"), V) || int32(V) <= 0) return;
		StepNow = FMath::Clamp(int32(V), 1, TripDetours::MostSteps);
		FString R; if (From.TryGetStringField(TEXT("detourRoute"), R) && !R.IsEmpty()) RouteNow = FName(*R); else RouteNow = Trip.Journey.Route.Name;
		From.TryGetBoolField(TEXT("detourAwarded"), bAwarded);
		const auto Num = [&From](const TCHAR* Field) { double N = 0.; return From.TryGetNumberField(Field, N) ? float(N) : 0.f; };
		SlowFor = Num(TEXT("detourSlow"));
		NextElite = Num(TEXT("detourElite"));
		NextBlock = Num(TEXT("detourBlock"));
		NextVip = Num(TEXT("detourVip"));
		PairFor = int32(Num(TEXT("detourPair")));
		BlockKind = int32(Num(TEXT("detourBlockKind")));
		Stolen = int32(Num(TEXT("detourStolen")));
		RammedWas = Trip.News.Rammed;
		ThiefWas = Trip.HuntId;
		if (HasRule("NoRolls")) Trip.Meta.Rolls = Trip.Meta.Throws = 0;
		if (HasRule("NoExits")) Trip.Journey.Close(Trip);
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (StepNow <= 0) return;
		if (!Shout.IsEmpty())
		{
			const float Pulse = 1.f + (FGameSettings::Live.bCalm ? 0.f : .06f * FMath::Sin(Trip.News.RoundSeconds * 14.f));
			P.Text(Shout, { W * .5f, H * .18f }, EFont::Sign, 56.f * Pulse, Orange, EAlign::Center, 6);
		}
		const TripDetours::FStep* Info = TripDetours::Find(StepNow);
		const FVector2f Box(280.f, 64.f), At(W - Box.X - 24.f, 24.f);
		P.Plate(EPlate::Navy, At, Box);
		P.Star(At + FVector2f(32.f, 32.f), 16.f, Orange);
		const FString Head = FString::Printf(TEXT("DETOUR %d"), StepNow);
		P.Text(Head, At + FVector2f(58.f, 8.f), EFont::Sign, 24.f, Mustard);
		if (Info) P.Text(Info->Title, At + FVector2f(58.f, 35.f), EFont::Bold, Fit(Info->Title, EFont::Bold, 20.f, Box.X - 72.f), Cream);
	}
};

namespace { FTripDetours& OnlyDetours() { static FTripDetours One; return One; } }
FTripExtra& TheTripDetours() { return OnlyDetours(); }

int32 TripDetours::Active() { return OnlyDetours().StepNow; }
bool TripDetours::NoWrench() { return OnlyDetours().HasRule("NoWrench"); }
bool TripDetours::NoExits() { return OnlyDetours().HasRule("NoExits"); }
int32 TripDetours::StolenLevels() { return OnlyDetours().Stolen; }

// ---------------------------------------------------------------- route page visuals

void TripDetours::PaintBadge(const Sign::FPainter& P, FName Route, FVector2f At, FVector2f Size)
{
	using namespace TripSigns;
	const int32 Cleared = Best(Route), NowPick = Picked(Route);
	if (Cleared <= 0 && NowPick <= 0) return;
	const FVector2f PillAt(At.X + 18.f, At.Y + Size.Y - 96.f), PillSize(98.f, 34.f);
	P.Fill(PillAt, PillSize, NowPick > 0 ? Teal : Hex(0x111E2B, .9f), 8);
	P.Star(PillAt + FVector2f(18.f, 17.f), 11.f, NowPick > 0 ? Mustard : Orange);
	const FString Tag = NowPick > 0 ? FString::Printf(TEXT("D%d"), NowPick) : FString::Printf(TEXT("%d/10"), Cleared);
	P.Text(Tag, PillAt + FVector2f(34.f, 4.f), EFont::Black, 21.f, Cream);
}

void TripDetours::PaintCard(const Sign::FPainter& P, Sign::FSpots& Spots, ARoadTrip& Trip, FName Route, FVector2f At, float Wide)
{
	using namespace TripSigns;
	if (!IsOpen(Route))
	{
		P.Fill(At + FVector2f(0.f, 68.f), { Wide, 42.f }, Hex(0x172838, .14f), 10);
		P.Text(TEXT("Win this route on Hard for Detours"), At + FVector2f(Wide * .5f, 77.f), EFont::Bold, Fit(TEXT("Win this route on Hard for Detours"), EFont::Bold, 21.f, Wide - 20.f), Navy, EAlign::Center);
		return;
	}
	const int32 Cleared = Best(Route), Top = MaxOpen(Route), NowPick = Picked(Route);
	const FVector2f Box(Wide, 114.f);
	P.Plate(NowPick > 0 ? EPlate::Teal : EPlate::Navy, At, Box);

	ARoadTrip* T = &Trip;
	const FVector2f Btn(36.f, 32.f);
	const FVector2f LeftAt = At + FVector2f(10.f, 8.f), RightAt = At + FVector2f(Wide - 46.f, 8.f);
	P.Fill(LeftAt, Btn, Hex(0x0E1B28, .75f), 8);
	P.Text(TEXT("<"), LeftAt + FVector2f(18.f, 1.f), EFont::Sign, 24.f, Mustard, EAlign::Center);
	Spots.Add({ "DetourPrev", LeftAt, Btn, [T, Route] { StepPick(*T, Route, -1); }, true });

	P.Fill(RightAt, Btn, Hex(0x0E1B28, .75f), 8);
	P.Text(TEXT(">"), RightAt + FVector2f(18.f, 1.f), EFont::Sign, 24.f, Mustard, EAlign::Center);
	Spots.Add({ "DetourNext", RightAt, Btn, [T, Route] { StepPick(*T, Route, 1); }, true });

	const FStep* Info = Find(NowPick);
	const FString Head = Info
		? FString::Printf(TEXT("Detour %d: %s"), NowPick, *Info->Title)
		: (Cleared > 0 ? FString::Printf(TEXT("Detours: Off (%d of 10 won)"), Cleared) : FString(TEXT("Detours: Off")));
	P.Text(Head, At + FVector2f(Wide * .5f, 10.f), EFont::Sign, Fit(Head, EFont::Sign, 23.f, Wide - 104.f), Mustard, EAlign::Center);

	// Ten stars along the middle: bright for cleared, ringed for picked, dim for locked.
	const float Span = FMath::Min(Wide - 36.f, 360.f), StartX = At.X + (Wide - Span) * .5f + Span / 20.f, StepX = Span / 10.f, StarY = At.Y + 55.f;
	for (int32 i = 1; i <= MostSteps; ++i)
	{
		const FVector2f Mid(StartX + (i - 1) * StepX, StarY);
		if (i == NowPick) P.Circle(Mid, 12.f, Hex(0x0E1B28, .85f), 2.5f, Mustard);
		const FLinearColor Shade = i <= Cleared ? Mustard : i <= Top ? Foam : Hex(0x3A4A5A, .55f);
		P.Star(Mid, i == NowPick ? 9.5f : 8.f, Shade);
	}

	const FString Line = Info
		? Info->What + (IsPaid(Route, NowPick) ? TEXT(" (Paid)") : FString::Printf(TEXT(" (+%d gas once)"), Info->Pay))
		: FString(P.bPad ? TEXT("Press X to pick a detour") : TEXT("Press F or click > to pick a detour"));
	P.Text(Line, At + FVector2f(Wide * .5f, 78.f), EFont::Bold, Fit(Line, EFont::Bold, 19.f, Wide - 24.f), Cream, EAlign::Center);
}

// ---------------------------------------------------------------- F1 test menu

namespace
{
	FTunePageMaker DetoursPage(TEXT("Road Trip detours"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Maps;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Number(TEXT("Force detour step (-1 uses garage)"), TEXT(""), "TripDetour", 1, -1, TripDetours::MostSteps, 0,
			[] { return double(TripDetours::Forced); }, [](double V) { TripDetours::Forced = int32(V); }).Starts(-1).EveryCar();
		P.Number(TEXT("Detour step on this running trip"), TEXT(""), NAME_None, 1, 0, TripDetours::MostSteps, 0,
			[] { return double(OnlyDetours().StepNow); },
			[Me](double V) { if (ARoadTrip* R = ARoadTrip::In(Me->World())) OnlyDetours().ApplyLive(*R, int32(V)); }).When(OnTrip);
		P.Action(TEXT("Mark current route won on Hard (opens detours)"), [Me]
		{
			FTripBook& Book = FTripBook::Get();
			const FName Route = Book.Route();
			const FName HardKey(*FString::Printf(TEXT("Route@%s@Hard"), *Route.ToString()));
			if (ARoadTrip* R = ARoadTrip::In(Me->World()))
			{
				R->Meta.Count(HardKey, 1.f);
				Book.Finish(R->Meta.Counts(), R->Setup.Car, R->DriverName(), R->bWonTrip);
			}
			else
			{
				TMap<FName, float> Did;
				Did.Add(HardKey, 1.f);
				Book.Finish(Did, Book.Car(), Book.Driver(), true);
			}
		}, [] { const FName R = FTripBook::Get().Route(); return FString::Printf(TEXT("%s: %s"), *R.ToString(), TripDetours::IsOpen(R) ? TEXT("Open") : TEXT("Locked")); });
		P.Action(TEXT("Steal a weapon level now (Step 3 test)"), [Me]
		{
			if (ARoadTrip* R = ARoadTrip::In(Me->World())) OnlyDetours().StealLevel(*R);
		}, [] { return FString::Printf(TEXT("Stolen %d"), OnlyDetours().Stolen); }).When(OnTrip);
		P.Action(TEXT("Send a detour elite now (Step 5 test)"), [Me]
		{
			if (ARoadTrip* R = ARoadTrip::In(Me->World())) R->Enemies().SendElite(*R);
		}).When(OnTrip);
		P.Action(TEXT("Reset detour progress on current route"), []
		{
			FTripBook& Book = FTripBook::Get();
			const FName Route = Book.Route();
			Book.SetNote(BestKey(Route), 0.f);
			Book.SetNote(PickKey(Route), 0.f);
			for (int32 i = 1; i <= TripDetours::MostSteps; ++i) Book.SetNote(PaidKey(Route, i), 0.f);
		}, [] { const FName R = FTripBook::Get().Route(); return FString::Printf(TEXT("Best %d / 10"), TripDetours::Best(R)); });
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
