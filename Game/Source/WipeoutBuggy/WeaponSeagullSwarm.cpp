#include "FxField.h"
#include "RoundGame.h"
#include "WeaponAct.h"

/**
 * Seagull swarm. Gulls only want your fries, so the car throws fries at surfers. The greedy ones circle over the car, and each fry sends one of them down.
 * They love flyers. And when a gull beats somebody who carried XP, it brings the star home in its beak.
 */
class FGullAct : public FWeaponAct
{
	enum class EStep : uint8 { Circle, Dive, Gulp, Home, Leave, Gone };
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
	};
	TArray<FGull> Gulls;
	/** Whoever a gull is biting right now, and which gull. */
	int32 Bitten = 0, Biter = INDEX_NONE;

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

public:
	virtual TArray<FName> Pieces() const override { return { "Gull", "Gull_XP", "Fry" }; }
	virtual FPartClips Part() const override { return { TEXT("FryBox_Guard"), TEXT("FryBox_Toss"), Rate }; }
	virtual void Clear() override { Gulls.Reset(); Bitten = 0; Biter = INDEX_NONE; }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> All = Near(CarAt(), W.Reach, W);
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
				if (!G.bSaid && G.T >= Bites - Snaps) { G.bSaid = true; if (G.bSeen) Say("gull_dive", G.Mark); }
				if (U < 1.f) break;
				G.Step = EStep::Gulp; G.T = Snaps; // the bite is in the middle of that clip
				Bite(k);
				if (!Gulls.IsValidIndex(k)) return;
				break;
			}
			case EStep::Gulp:
				G.At += (Toward(G.Yaw) * 350. + Skyward(300)) * Dt;
				if (G.T >= ClipSeconds("Gull", "Gull_Snatch")) { G.Step = G.bFlock || G.Star > 0.f ? EStep::Home : EStep::Leave; G.T = 0.f; }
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
			FName Clip = "Gull_Fly"; float Time = Clock() + 0.13f * G.Seat, Grow = 1.f;
			if (G.Step == EStep::Dive && G.T >= Bites - Snaps) { Clip = "Gull_Snatch"; Time = G.T - (Bites - Snaps); }
			else if (G.Step == EStep::Dive && G.T >= Tossed) { Clip = "Gull_Dive"; Time = FMath::Fmod(G.T, FMath::Max(ClipSeconds("Gull", "Gull_Dive"), 0.05f)); }
			else if (G.Step == EStep::Gulp) { Clip = "Gull_Snatch"; Time = G.T; }
			else if (G.Step == EStep::Leave) Grow = FMath::Clamp((1.f - G.T) * 3.f, 0.05f, 1.f);
			const FTransform At(FPropArt::Facing(G.Yaw), G.At, FVector(Size * Grow));
			Put("Gull", At, Clip, Time, &G.Memo);
			if (G.Star > 0.f) Put("Gull_XP", At, Clip, Time, &G.StarMemo);
		}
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
		return O.Health <= W.Damage ? 1e4f + O.Health : -O.Health;
	}

	/** Its place in the circle over the car. */
	FVector SeatOf(const FGull& G) const
	{
		const float A = Clock() * 1.1f + G.Seat * 2.f * PI / FMath::Max(Gulls.Num(), 1);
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
		if (L > 0 && Want) for (FGull& G : Gulls) if (G.Step == EStep::Circle) G.W.Look = Arms->LookOf(Weapon);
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
};

static TWeaponAct<FGullAct> SeagullSwarm(TEXT("SeagullSwarm"), TEXT("Seagulls"));
