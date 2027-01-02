#include "FxField.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "WeaponTwinPart.h"

/**
 * Seagull swarm. Gulls only want your fries, so the car throws fries at surfers. The greedy ones circle over the car, and each fry sends one of them down.
 * They love flyers. And when a gull beats somebody who carried XP, it brings the star home in its beak.
 *
 * Mini evolution, Finders Keepers: the gulls turn burglar and steal the surfboards. The owner forgets everything and runs after his board, with steam coming out of his ears.
 * Several thieves fly one behind the other, so there's a trail of furious surfers. In the end the gull gets bored, and he gets his board back. On his head.
 */
class FGullAct : public FCarPartAct
{
	enum class EStep : uint8 { Circle, Dive, Gulp, Haul, Drop, Home, Leave, Gone };
	/** One gull. T counts the seconds of its current step. */
	struct FGull
	{
		FShot W;
		EStep Step = EStep::Home;
		int32 Target = 0, Seat = 0;
		float T = 0, Yaw = 0, Star = 0;
		/** Mark is the head it dives at, and where its fry comes down. Side is where it swings out to on the way. */
		FVector From = FVector::ZeroVector, At = FVector::ZeroVector, Mark = FVector::ZeroVector, Side = FVector::ZeroVector, Spoon = FVector::ZeroVector;
		/** Members of the flock stay with the car. The others come for one fry. */
		bool bFlock = true, bSeen = true, bSaid = false;
		FPropMemo Memo, StarMemo, FryMemo;
		/** The surfer whose board it has, and since when. Course is about where it flies with it. */
		int32 Owner = 0;
		double Robbed = 0;
		float Course = 0;
		FName Board;
		FPropMemo BoardMemo, FuryMemo;
	};
	TArray<FGull> Gulls;
	/** Whoever a gull is biting right now, and which gull. */
	int32 Bitten = 0, Biter = INDEX_NONE;
	FPropMemo Goods, Mask;

	/** More than these still bite, but unseen. The flock itself is never bigger than this. */
	static constexpr int32 MostSeen = 14, MostFlock = 8;
	/** From the art, at 24 a second: the fry leaves the spoon on frame 5, and the beak snaps shut on frame 7. */
	static constexpr float Rate = 1.5f, Tossed = 4 / 24.f / Rate, Snaps = 6 / 24.f;
	/** Seconds from the spoon to the surfer. */
	static constexpr float Flight = 0.5f, Bites = Tossed + Flight;
	/** The art is a real gull's size. A bit more can be seen from behind the car. */
	static constexpr float Big = 1.4f;
	/** Their circle over the car, in cm. A bit ahead of it, so nobody flies through the camera. */
	static constexpr float RingAhead = 350.f, RingWide = 400.f, RingHigh = 480.f;
	/** If its surfer is gone when it gets there, it takes the next one this close. */
	static constexpr float SecondChance = 700.f;
	/** The owner looks at his empty hands this long, and then runs this far behind the gull. The next thief flies this far behind the one before. Seconds and cm. */
	static constexpr float Stunned = 1.f, RunsBehind = 200.f, Line = 380.f;
	/** A falling board meets a head about this high. */
	static constexpr float HeadHigh = 165.f;
	/** Nobody sees the steam from farther away than this. */
	static constexpr float SteamSeen = 6000.f;
	static constexpr ESurferClip RobbedClip = WeaponClips::Robbed<ESurferClip>(), ArmsClip = WeaponClips::ChaseBoard<ESurferClip>(), FistClip = WeaponClips::ChaseFist<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber ChaseSeconds = FTrickNumber(TEXT("ChaseSeconds"), 5.f);
	static inline FTrickNumber BoardsAtOnce = FTrickNumber(TEXT("BoardsAtOnce"), 6.f); // so many gulls have a board at the same time. The others only bite
	static inline FTrickNumber ThiefSpeed = FTrickNumber(TEXT("ThiefSpeed"), 6.5f); // m/s
	static inline FTrickNumber ThiefHeight = FTrickNumber(TEXT("ThiefHeight"), 4.f); // m over the ground
	static inline FTrickNumber BoardDamage = FTrickNumber(TEXT("BoardDamage"), 1.2f); // of the falling board, as a share of a bite
	static inline FTrickNumber BoardRadius = FTrickNumber(TEXT("BoardRadius"), 2.f); // m around it
	static inline FTrickNumber Steam = FTrickNumber(TEXT("ThiefSteam"), 1.f); // how big the steam out of their ears is

	virtual TArray<FName> Pieces() const override
	{
		return { "Gull", "Gull_XP", "Fry", "Thief", "Thief_XP", "Fury", "FryBox_Loot", "FryBox_Mask", "Loot_Kip", "Loot_Coco", "Loot_Finn", "Loot_Luna", "Loot_Bo", "Loot_June" };
	}
	virtual FPartClips Part() const override { return { TEXT("FryBox_Guard"), TEXT("FryBox_Toss"), Rate }; }
	virtual void Clear() override { Gulls.Reset(); Bitten = 0; Biter = INDEX_NONE; }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		const FVector Origin = CarAt();
		TArray<FSurfer*> All = Near(FVector(Origin.X, Origin.Y, Floor(FVector2f(Origin.X, Origin.Y), Origin.Z)), W.Reach, W);
		// Whoever is running after his board has enough to do.
		if (W.bEvolved) All.RemoveAll([this](const FSurfer* S) { return Gulls.ContainsByPredicate([S](const FGull& G) { return G.Owner == S->Id; }); });
		if (All.IsEmpty()) return false;
		const FVector Spoon = SpoonAt();
		TArray<FSurfer*> List;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// Everybody gets one before anybody gets two.
			if (List.IsEmpty()) List = All;
			FSurfer* S = Choose(List, 400, [&](const FSurfer& O) { return Taste(O, W); });
			if (!S) break;
			List.RemoveSingleSwap(S);
			FGull& G = Next();
			G.W = W; G.Target = S->Id; G.Step = EStep::Dive; G.T = 0.f; G.bSaid = false;
			G.From = G.At; G.Spoon = Spoon; G.Mark = HeadOf(*S);
			const FVector Way = (G.Mark - G.From).GetSafeNormal2D();
			G.Side = FVector(-Way.Y, Way.X, 0) * Dice().FRandRange(-350.f, 350.f) + Skyward(Dice().FRandRange(50.f, 200.f));
		}
		Say("gull_toss", Spoon);
		if (Dice().FRand() < 0.12f) Say("gull_squabble", CarAt() + Skyward(RingHigh));
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Burst(PartPlace().GetLocation() + Skyward(80), 8, 0.6f, Sun, Froth, 0.5f); Say("thief_grab", PartPlace().GetLocation()); }
		KeepFlock();
		for (int32 k = 0; k < Gulls.Num(); ++k)
		{
			FGull& G = Gulls[k];
			G.T += Dt;
			const FVector Was = G.At;
			switch (G.Step)
			{
			case EStep::Circle:
				G.At = FMath::VInterpTo(G.At, SeatOf(G), Dt, 9.f);
				break;
			case EStep::Dive:
			{
				// The fry shows where somebody will get it.
				if (const FSurfer* S = Who(G.Target)) G.Mark = HeadOf(*S);
				if (G.T < Tossed) { G.At = G.From = FMath::VInterpTo(G.At, SeatOf(G), Dt, 9.f); G.Spoon = SpoonAt(); break; }
				const float U = FMath::Min((G.T - Tossed) / Flight, 1.f);
				G.At = FMath::Lerp(G.From, G.Mark, U * U) + G.Side * FMath::Sin(U * PI);
				if (!G.bSaid && G.T >= Bites - Snaps) { G.bSaid = true; if (G.bSeen) Say(G.W.bEvolved ? "thief_grab" : "gull_dive", G.Mark); }
				if (U < 1.f) break;
				G.Step = EStep::Gulp; G.T = Snaps; // the bite is in the middle of that clip
				Bite(k);
				if (!Gulls.IsValidIndex(k)) return;
				break;
			}
			case EStep::Gulp:
				G.At += (Toward(G.Yaw) * 350. + Skyward(300)) * Dt;
				if (G.Owner && G.T >= ClipSeconds("Thief", "Thief_Grab")) { G.Step = EStep::Haul; G.T = 0.f; }
				else if (!G.Owner && G.T >= ClipSeconds("Gull", "Gull_Snatch")) { G.Step = G.bFlock || G.Star > 0.f ? EStep::Home : EStep::Leave; G.T = 0.f; }
				break;
			case EStep::Haul:
				FlyAway(k, Dt);
				break;
			case EStep::Drop:
				if (!LetFall(k, Dt)) return;
				break;
			case EStep::Home:
			{
				const FVector Seat = SeatOf(G);
				G.At = FMath::VInterpTo(G.At, Seat, Dt, 2.f + 4.f * FMath::Min(G.T, 1.f));
				if (FVector::Dist(G.At, Seat) > 250. && G.T < 2.f) break;
				if (G.Star > 0.f) Deliver(G);
				G.Step = G.bFlock ? EStep::Circle : EStep::Leave; G.T = 0.f;
				break;
			}
			case EStep::Leave:
				G.At += (Toward(G.Yaw) * 900. + Skyward(700)) * Dt;
				if (G.T >= 1.f) G.Step = EStep::Gone;
				break;
			default: break;
			}
			const FVector Going = Gulls[k].At - Was;
			if (Going.SizeSquared2D() > 1.) G.Yaw += FMath::FindDeltaAngleDegrees(G.Yaw, YawAlong(Going)) * FMath::Min(Dt * 12.f, 1.f);
		}
		Gulls.RemoveAll([](const FGull& G) { return G.Step == EStep::Gone; });
		for (int32 k = 0; k < Gulls.Num(); ++k) if (Gulls[k].Owner) Chase(Gulls[k], Dt);
	}

	virtual void Draw() override
	{
		for (int32 i = 0; i < Gulls.Num(); ++i)
		{
			FGull& G = Gulls[i];
			if (!G.bSeen) continue;
			const float Size = Big * G.W.Look;
			if (G.Step == EStep::Dive && G.T >= Tossed)
			{
				const float U = (G.T - Tossed) / Flight;
				const FVector P = FMath::Lerp(G.Spoon, G.Mark, U) + Skyward(260.f * FMath::Sin(U * PI));
				Put("Fry", FTransform(FPropArt::Facing(G.Seat * 77.f), P, FVector(FMath::Max(Size, 0.8f))), "Fry_Spin", G.T, &G.FryMemo);
			}
			const bool bThief = G.W.bEvolved;
			const FName Bird = bThief ? "Thief" : "Gull", Snatch = bThief ? "Thief_Grab" : "Gull_Snatch", Dive = bThief ? "Thief_Dive" : "Gull_Dive", Haul = "Thief_Haul";
			FName Clip = bThief ? "Thief_Fly" : "Gull_Fly"; float Time = Clock() + 0.13f * G.Seat, Grow = 1.f;
			if (G.Step == EStep::Dive && G.T >= Bites - Snaps) { Clip = Snatch; Time = G.T - (Bites - Snaps); }
			else if (G.Step == EStep::Dive && G.T >= Tossed) { Clip = Dive; Time = FMath::Fmod(G.T, FMath::Max(ClipSeconds(Bird, Dive), 0.05f)); }
			else if (G.Step == EStep::Gulp) { Clip = Snatch; Time = G.T; }
			else if (G.Step == EStep::Haul) { Clip = Haul; Time = FMath::Fmod(G.T, FMath::Max(ClipSeconds(Bird, Haul), 0.05f)); }
			else if (G.Step == EStep::Drop) { Clip = "Thief_Drop"; Time = G.T; }
			else if (G.Step == EStep::Leave) Grow = FMath::Clamp((1.f - G.T) * 3.f, 0.05f, 1.f);
			const FTransform At(FPropArt::Facing(G.Yaw), G.At, FVector(Size * Grow));
			Put(Bird, At, Clip, Time, &G.Memo);
			if (G.Star > 0.f) Put(bThief ? "Thief_XP" : "Gull_XP", At, Clip, Time, &G.StarMemo);
			if (!G.Board.IsNone()) Put(G.Board, At, Clip, Time, &G.BoardMemo);
			DrawFury(G);
		}
		if (!IsOn() || !PartShown()) return;
		// The boss in the fry box wears a mask now, and sells the loot.
		const float Shot1 = float(Now() - Arms->FiredAt(Weapon)) * Rate;
		const bool bToss = Shot1 >= 0.f && Shot1 < ClipSeconds("FryBox", "FryBox_Toss");
		Put("FryBox_Loot", PartNow(), bToss ? "FryBox_Toss" : "FryBox_Guard", bToss ? Shot1 : Clock(), &Goods);
		Put("FryBox_Mask", PartNow(), bToss ? "FryBox_Toss" : "FryBox_Guard", bToss ? Shot1 : Clock(), &Mask);
	}

	/** Somebody lost a star, and a gull did it. It doesn't stay on the road: the gull carries it to the car. */
	virtual void Beaten(const FSurfer& S, bool bMine) override
	{
		if (!bMine) return;
		// The round only lets others look at the stars. Nobody is going through the list right now, the last one was just added.
		TArray<FXpDrop>& Stars = const_cast<TArray<FXpDrop>&>(Round().Stars());
		if (Stars.IsEmpty() || Stars.Last().Fly >= 0.f || Stars.Last().Age > 0.f || FVector::DistSquared(Stars.Last().At, S.Pos) > 1.) return;
		if (S.Id == Bitten && Gulls.IsValidIndex(Biter) && Gulls[Biter].bSeen)
		{
			Gulls[Biter].Star += Stars.Last().Xp;
			Stars.RemoveAt(Stars.Num() - 1);
			return;
		}
		// Beaten by a hit that jumped on, or by a gull nobody sees: it comes by itself.
		Stars.Last().Fly = 0.f; Stars.Last().FlyFrom = Stars.Last().At;
	}

private:
	/** The end of the spoon, when it is up. */
	FVector SpoonAt() const { return PartPlace().TransformPosition(FVector(-24, -10, 75)); }
	static FVector HeadOf(const FSurfer& S) { return S.Pos + Skyward(175.f * S.Size); }

	/** Flyers first. Then whoever it can finish with one bite, because that brings a star. Among those, the one with the most health. */
	float Taste(const FSurfer& O, const FShot& W) const
	{
		if (Crowd().InAir(O)) return 1e6f - O.Health;
		// A thief looks for a board first, and there are plenty. So it takes any of them.
		if (W.bEvolved && Hauling() < FMath::RoundToInt(Tuned(BoardsAtOnce)) && HasBoard(O)) return 1e5f - float(FVector::Dist2D(O.Pos, CarAt()));
		return O.Health <= W.Damage ? 1e4f + O.Health : -O.Health;
	}

	/** Its place in the circle over the car. */
	FVector SeatOf(const FGull& G) const
	{
		const float A = Clock() * 1.1f + G.Seat * 2.f * PI / FMath::Max(Gulls.Num(), 1);
		// Higher and around the car itself, so they aren't between the camera and the road.
		if (FCalmView::bOn) return CarAt() + FVector(FMath::Cos(A) * RingWide, FMath::Sin(A) * RingWide, RingHigh + 160.f + 40.f * FMath::Sin(Clock() * 1.7f + G.Seat * 1.9f));
		return CarAt() + Ahead() * RingAhead + FVector(FMath::Cos(A) * RingWide, FMath::Sin(A) * RingWide, RingHigh + 60.f * FMath::Sin(Clock() * 1.7f + G.Seat * 1.9f));
	}

	/** As many gulls over the car as it throws fries. New ones come out of nowhere, like gulls do when they see fries. */
	void KeepFlock()
	{
		const int32 L = Level(), Want = L > 0 && !AArsenal::bHideParts ? FMath::Min(Shot().Count, MostFlock) : 0;
		int32 Have = 0;
		for (FGull& G : Gulls)
		{
			if (!G.bFlock || (++Have <= Want)) continue;
			G.bFlock = false; --Have;
			if (G.Step == EStep::Circle) { G.Step = EStep::Leave; G.T = 0.f; }
		}
		for (; Have < Want; ++Have) Add(true);
		if (L > 0 && Want) for (FGull& G : Gulls) if (G.Step == EStep::Circle) { G.W.Look = Arms->LookOf(Weapon); G.W.bEvolved = IsOn(); }
	}

	FGull& Add(bool bFlock)
	{
		FGull G;
		G.W = Shot(); G.bFlock = bFlock;
		for (G.Seat = 0; Gulls.ContainsByPredicate([&G](const FGull& O) { return O.Seat == G.Seat; }); ) ++G.Seat;
		int32 Seen = 0;
		for (const FGull& O : Gulls) Seen += O.bSeen;
		G.bSeen = bFlock || Seen < MostSeen;
		G.At = SeatOf(G) + Toward(Dice().FRandRange(0.f, 360.f)) * 500. + Skyward(500);
		G.Yaw = YawAlong(Ahead());
		return Gulls.Add_GetRef(MoveTemp(G));
	}

	/** The gull for the next fry: one from the circle, then one on its way home, and else one more. A star comes home first. */
	FGull& Next()
	{
		FGull* Free = Gulls.FindByPredicate([](const FGull& G) { return G.bFlock && G.Step == EStep::Circle; });
		if (!Free) Free = Gulls.FindByPredicate([](const FGull& G) { return G.bFlock && G.Star <= 0.f && G.Step == EStep::Home; });
		return Free ? *Free : Add(false);
	}

	void Bite(int32 k)
	{
		const FShot W = Gulls[k].W; const FVector Mark = Gulls[k].Mark, Way = Toward(Gulls[k].Yaw);
		FSurfer* S = Who(Gulls[k].Target);
		if (!S)
		{
			// Somebody else was quicker. At least there is a fry, and maybe a neighbor.
			S = Choose(Near(Mark, SecondChance, W), 400, [&Mark](const FSurfer& O) { return -(float)FVector::DistSquared(O.Pos, Mark); });
			if (!S) return;
		}
		Fx().Burst(HeadOf(*S), 3, 0.5f, Sun, Froth, 0.4f);
		if (W.bEvolved && Gulls[k].bSeen && Hauling() < FMath::RoundToInt(Tuned(BoardsAtOnce)) && HasBoard(*S) && Rob(Gulls[k], *S)) return;
		FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = Way * 320. + Skyward(Dice().FRandRange(550.f, 850.f));
		Bitten = S->Id; Biter = k;
		Strike(*S, W.Damage, W, Blow);
		Bitten = 0; Biter = INDEX_NONE;
	}

	/** Over the car it lets go of the star, and the round counts it like any other. */
	void Deliver(FGull& G)
	{
		if (G.Star <= 0.f) return;
		FXpDrop D;
		D.At = D.FlyFrom = G.At; D.Xp = G.Star; D.Fly = 0.f;
		const_cast<TArray<FXpDrop>&>(Round().Stars()).Add(D);
		G.Star = 0.f;
	}

	// ---- the mini evolution
	int32 Hauling() const { int32 N = 0; for (const FGull& G : Gulls) N += G.Owner != 0; return N; }
	/** The normal surfers have a board to steal. Bosses and heavy ones keep theirs, and only get bitten. */
	bool HasBoard(const FSurfer& S) const { return S.Kind == 0 && CanGrab(S) && S.Mood != ESurferMood::Fly; }

	/** Got it. The bite does nothing else: what it would have done comes with the board, when it falls. */
	bool Rob(FGull& G, FSurfer& S)
	{
		static const FName Boards[] = { "Loot_Kip", "Loot_Coco", "Loot_Finn", "Loot_Luna", "Loot_Bo", "Loot_June" };
		const float Back = S.Yaw + 180.f; // away from where he wanted to go
		if (!Grab(S, FMath::Min(Tuned(ChaseSeconds), LongestHold - 1.f) + 1.f, RobbedClip == ESurferClip::Num ? ESurferClip::Loud : RobbedClip)) return false;
		G.Owner = S.Id; G.Robbed = Now(); G.Course = Back; G.Board = Boards[S.Model % 6];
		Say("thief_victim", HeadOf(S));
		return true;
	}

	/** Off with the board. The first one winds along, and all others follow the one before. */
	void FlyAway(int32 k, float Dt)
	{
		FGull& G = Gulls[k];
		const FSurfer* S = Who(G.Owner);
		if (!S || S->bDead || S->Mood != ESurferMood::Held || Now() - G.Robbed > Tuned(ChaseSeconds))
		{
			Say("thief_drop", G.At);
			G.Step = EStep::Drop; G.T = 0.f;
			return;
		}
		float Want = G.Course + 60.f * FMath::Sin(G.T * 0.9f + G.Seat), Fast = Tuned(ThiefSpeed) * 100.f * Eased((G.T + 0.3f) / 1.3f);
		for (int32 i = k - 1; i >= 0; --i)
		{
			const FGull& O = Gulls[i];
			if (O.Step != EStep::Haul || FVector::Dist2D(O.At, G.At) > 4000.) continue;
			const FVector To = O.At - Toward(O.Yaw) * Line - G.At;
			Want = YawAlong(To);
			Fast *= FMath::Clamp(float(To.Size2D()) / Line, 0.7f, 1.4f);
			break;
		}
		G.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(G.Yaw, Want), -100.f * Dt, 100.f * Dt);
		G.At += Toward(G.Yaw) * Fast * Dt;
		const float Ground = Floor(FVector2f(G.At.X, G.At.Y), S->Pos.Z);
		G.At.Z = FMath::Lerp(G.At.Z, double(Ground + Tuned(ThiefHeight) * 100.f), (double)FMath::Min(Dt * 3.f, 1.f));
	}

	/** Its owner looks at his hands, and then runs after it. While it lets go, he ends up right below. */
	void Chase(FGull& G, float Dt)
	{
		FSurfer* S = Who(G.Owner);
		if (!S || S->bDead || S->Mood != ESurferMood::Held || Now() - G.Robbed < Stunned) return;
		const ESurferClip Runs = S->Id % 3 ? ArmsClip : FistClip;
		S->HoldClip = Runs == ESurferClip::Num ? ESurferClip::Run : Runs;
		const FVector Goal = G.At - Toward(G.Yaw) * (G.Step == EStep::Drop ? 0.f : RunsBehind);
		const FVector Way(Goal.X - S->Pos.X, Goal.Y - S->Pos.Y, 0);
		const double Far = Way.Size2D(), Pace = Tuned(ThiefSpeed) * 100. + FMath::Min(Far, 400.);
		if (Far > 5.)
		{
			S->Pos += Way / Far * FMath::Min(Pace * Dt, Far);
			S->Yaw += FMath::FindDeltaAngleDegrees(S->Yaw, YawAlong(Far > 60. ? Way : Toward(G.Yaw))) * FMath::Min(Dt * 10.f, 1.f);
		}
		S->Pos.Z = Floor(S->Flat(), S->Pos.Z);
	}

	/** It got bored. The board turns over in the air and lands on its owner. False if that ended the round. */
	bool LetFall(int32 k, float Dt)
	{
		FGull& G = Gulls[k];
		G.At += Toward(G.Yaw) * 150. * Dt;
		if (!G.Board.IsNone())
		{
			const FVector Now3 = FTransform(FPropArt::Facing(G.Yaw), G.At, FVector(Big * G.W.Look)).TransformPosition(Spot("Thief", "cargo", "Thief_Drop", G.T).GetLocation());
			const FSurfer* S = Who(G.Owner);
			const bool bHis = S && !S->bDead && S->Mood == ESurferMood::Held;
			const float Ground = Floor(FVector2f(Now3.X, Now3.Y), bHis ? S->Pos.Z : G.At.Z);
			if (Now3.Z <= Ground + (bHis ? HeadHigh : 15.f) || G.T >= ClipSeconds("Thief", "Thief_Drop"))
			{
				const FVector Where(Now3.X, Now3.Y, Ground);
				const int32 Id = bHis ? G.Owner : 0;
				FShot W = G.W;
				W.Damage *= Tuned(BoardDamage); W.Radius = Tuned(BoardRadius) * 100.f;
				G.Board = NAME_None; G.Owner = 0;
				Say("thief_board", Where);
				Bitten = Id; Biter = k;
				Crash(Where, W, Id, Sun);
				Bitten = 0; Biter = INDEX_NONE;
				if (!Gulls.IsValidIndex(k)) return false;
			}
		}
		if (Gulls[k].T >= ClipSeconds("Thief", "Thief_Drop")) { Gulls[k].Step = Gulls[k].bFlock || Gulls[k].Star > 0.f ? EStep::Home : EStep::Leave; Gulls[k].T = 0.f; }
		return true;
	}

	/** Steam comes out of his ears while he runs. */
	void DrawFury(FGull& G)
	{
		const FSurfer* S = Who(G.Owner);
		const float Size = Tuned(Steam);
		if (!S || S->bDead || S->Mood != ESurferMood::Held || Now() - G.Robbed < Stunned || Size <= 0.f || FVector::Dist2D(S->Pos, CarAt()) > SteamSeen) return;
		// Where the head is in both clips, and how far it leans back to look up.
		const FTransform Head(Along(FVector(0, FMath::Cos(0.47f), FMath::Sin(0.47f))), FVector(0, 22, 137), FVector(Size));
		Put("Fury", Head * FTransform(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size)), "Fury_Steam", FMath::Fmod(Clock() + 0.21f * G.Seat, FMath::Max(ClipSeconds("Fury", "Fury_Steam"), 0.1f)), &G.FuryMemo);
	}
};

static TWeaponAct<FGullAct> SeagullSwarm(TEXT("SeagullSwarm"), TEXT("Seagulls"));

static FTunePageMaker FindersKeepersLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: they chase their board for"), TEXT("s"), TEXT("SeagullSwarm"), FGullAct::ChaseSeconds, 0.5, 1, 5, 1);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: boards stolen at once"), TEXT(""), TEXT("SeagullSwarm"), FGullAct::BoardsAtOnce, 1, 0, 12, 0);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: how fast they fly off"), TEXT("m/s"), TEXT("SeagullSwarm"), FGullAct::ThiefSpeed, 0.5, 2, 15, 1);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: how high"), TEXT("m"), TEXT("SeagullSwarm"), FGullAct::ThiefHeight, 0.5, 3, 8, 1);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: damage of the falling board, share of a bite"), TEXT(""), TEXT("SeagullSwarm"), FGullAct::BoardDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: width that gets hit"), TEXT("m"), TEXT("SeagullSwarm"), FGullAct::BoardRadius, 0.5, 0.5, 6, 1);
	FTricks::Line(P, TEXT("Seagulls, Finders Keepers: steam out of their ears"), TEXT(""), TEXT("SeagullSwarm"), FGullAct::Steam, 0.1, 0, 3, 1);
}, FTricks::Shown);
