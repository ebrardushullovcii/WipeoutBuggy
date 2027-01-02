#include "RaceHunt.h"
#include "RaceBrain.h"
#include "RaceData.h"
#include "RaceTrack.h"

namespace
{
	float Num(const TCHAR* Name) { return FRaceData::Get().Rule(Name); }
	/** Along the road, in m/s. */
	float Along(const FRacer& X) { return float(X.Vel | X.Spot.Dir) * 0.01f; }

	/** On its wheels, on the road, and nothing coming up that needs all of its attention. */
	bool IsFree(const FRacer& X, const ARaceTrack& Road, float ToJump)
	{
		return !X.bFinished && X.Down <= 0.f && X.Fall <= 0.f && X.Spot.Cut < 0 && Road.ToLip(X.Spot.S) > ToJump && Road.GapAt(X.Spot.S, 20.f) < 0 && X.Spot.S < Road.Length - 25.f;
	}
	/** To begin, everything has to be right. Once it's on, a bump that lifts a few wheels doesn't end it, only a jump that's really close. */
	bool CanAttack(const FRacer& X, const ARaceTrack& Road, bool bGoing = false)
	{
		return IsFree(X, Road, bGoing ? 22.f : 40.f) && (bGoing || X.State().GroundedWheels >= 3) && !X.State().bSpinning && FMath::Abs(X.Spot.U) < X.Spot.Half + 0.5f && X.Brain.BackTime <= 0.f && !(X.Brain.bTakeCut && X.Brain.CutAsked >= 0 && X.Spot.S > Road.Cuts[X.Brain.CutAsked].Start - 45.f);
	}
}

const TCHAR* FRaceHunt::NameOf(EHuntMove Move)
{
	static const TCHAR* Names[] = { TEXT("nothing"), TEXT("ram"), TEXT("ram from behind"), TEXT("squeeze"), TEXT("block"), TEXT("brake in front") };
	return Names[(int32)Move];
}

float FRaceHunt::Copied() const { return FMath::Clamp(CarPace, 0.3f, 2.f) * (1.f - FMath::Clamp(Num(TEXT("UpgradeEdge")) * Help, 0.f, 0.5f) * FMath::Clamp(Upgrades, 0.f, 1.f)); }

void FRaceHunt::Reset(float InCarTop, float InGarageTop, float InUpgrades)
{
	*this = FRaceHunt();
	CarTop = InCarTop;
	GarageTop = InGarageTop;
	Upgrades = InUpgrades;
	Normal = Pace = CarTop * 0.9f;
}

void FRaceHunt::Step(TArray<FRacer>& All, const ARaceTrack& Road, int32 PlayerId, float Clock, float Dt, float Fight, float Level)
{
	const FRacer* Me = All.IsValidIndex(PlayerId) ? &All[PlayerId] : nullptr;
	FollowPlayer(Me, Clock, Dt);
	// A brand new car takes longer and breaks sooner, so they go easier on it. The faster it gets, the rougher they get.
	// That's about what is built into it, so it goes by the garage's speed and not by what a faster race adds for everybody.
	const float Easy = FMath::Clamp(GarageTop / FMath::Max(Num(TEXT("HuntCarTop")), 1.f), 0.3f, 1.f);
	Fight *= FMath::Pow(Easy, 2.5f);
	// Such a car also corners worse, which theirs don't.
	Level *= FMath::Pow(Easy, 0.3f);
	float Middle = 0.f;
	if (Me) Middle = Me->Spot.S;
	else { for (const FRacer& X : All) Middle += X.Spot.S; Middle /= FMath::Max(All.Num(), 1); }

	// ---- A break after everything that hurt, so nobody gets kicked while lying on the ground
	Break -= Dt;
	Next -= Dt;
	bool bHurt = false, bHunted = false;
	for (const FRacer& X : All) bHunted |= X.Brain.Hunt.IsOn();
	// In an online race it may be somebody else from one moment to the next, and what happened to them before is no news.
	if (Me && Seen != PlayerId) { Seen = PlayerId; SeenHits = Me->HitsTaken; SeenFalls = Me->Falls; SeenWipeouts = Me->Wipeouts; }
	if (Me)
	{
		const bool bOut = Me->Falls > SeenFalls || Me->Wipeouts > SeenWipeouts;
		if (Me->HitsTaken > SeenHits && All.IsValidIndex(Me->HitBy) && All[Me->HitBy].Brain.Hunt.IsOn()) { ++Landed[(int32)All[Me->HitBy].Brain.Hunt.Move]; End(All[Me->HitBy], Fight); }
		if (bOut && (Me->HitAge < 3.f || bHunted)) ++TookOut;
		bHurt = bOut || (Me->HitsTaken > SeenHits && Me->Mercy > 0.f);
		SeenHits = Me->HitsTaken; SeenFalls = Me->Falls; SeenWipeouts = Me->Wipeouts;
		if (bHurt || Me->Down > 0.f || Me->Fall > 0.f) Break = FMath::Max(Break, Num(TEXT("HuntBreak")) / Easy / FMath::Max(Mood, 0.1f));
	}
	const bool bPrey = Me && Fight > 0.f && Break <= 0.f && Clock > Num(TEXT("HuntFrom")) && !Me->State().bSpinning && Along(*Me) > 5.f;
	// Nobody starts anything right before the finish, where there's no time left to make up for it.
	const bool bCanStart = bPrey && IsFree(*Me, Road, 28.f) && Me->Spot.S < Road.Length - PeaceMetres(), bCanGoOn = bPrey && IsFree(*Me, Road, 10.f);

	int32 Busy = 0;
	for (FRacer& X : All)
	{
		if (X.IsHuman()) continue;
		FRaceAttack& H = X.Brain.Hunt;
		H.Rest -= Dt; H.Grudge -= Dt;
		if (!H.IsOn()) continue;
		if (!bCanGoOn || !CanAttack(X, Road, true)) { End(X, Fight); continue; }
		Go(X, *Me, Dt);
		if (H.Age > H.Most) End(X, Fight); else ++Busy;
	}

	// ---- The next one. Never more than a few at once, and never two in the same moment.
	if (bCanStart && Next <= 0.f && Busy < FMath::RoundToInt(Num(TEXT("HuntAtOnce")) * FMath::Max(Mood, 1.f)))
	{
		FRacer* Best = nullptr; EHuntMove How = EHuntMove::None; float Most = 0.f;
		for (FRacer& X : All)
		{
			if (X.IsHuman() || X.Brain.Hunt.IsOn() || X.Brain.Hunt.Rest > 0.f || X.Ghost > 0.f || !CanAttack(X, Road)) continue;
			for (const EHuntMove Move : { EHuntMove::Ram, EHuntMove::Tail, EHuntMove::Squeeze, EHuntMove::Block, EHuntMove::Brake })
			{
				const float Chance = Fits(X, *Me, Move) * X.Row.Fight * Fight * (X.Brain.Hunt.Grudge > 0.f ? 2.f : 1.f) * 1.5f * Dt;
				// Whoever beats its dice by the most goes.
				if (const float Won = Chance > 0.f ? Chance / FMath::Max(X.Brain.Dice.FRand(), 1e-6f) : 0.f; Won > 1.f && Won > Most) { Most = Won; Best = &X; How = Move; }
			}
		}
		if (Best) { Begin(*Best, *Me, How); Next = Num(TEXT("HuntGap")) / FMath::Clamp(Fight, 0.2f, 3.f); }
	}

	// All seven at once would be a pack that nobody gets away from. The nearest ones chase, and the others only keep up.
	for (FRacer& X : All)
	{
		X.InLine = 0;
		X.Shaken -= Dt;
		if (!X.IsHuman()) for (const FRacer& O : All) X.InLine += !O.IsHuman() && O.Id != X.Id && !O.bFinished && O.Spot.S > X.Spot.S && O.Spot.S < Middle;
	}
	for (FRacer& X : All) if (!X.IsHuman()) SetSpeed(X, Me, Road, Middle, Level, Dt);
}

// ---------------------------------------------------------------- how fast they may go

void FRaceHunt::FollowPlayer(const FRacer* Me, float Clock, float Dt)
{
	if (!Me) { Normal = Pace = CarTop * 0.86f; return; }
	const float Speed = Along(*Me);
	// Everything clearly slower than usual is trouble and no new habit. So somebody who stands still doesn't hold up the race.
	const bool bTrouble = Me->Down > 0.f || Me->Fall > 0.f || Me->State().bSpinning || Speed < Normal * 0.55f;
	const auto Pay = [&]
	{
		const float More = Clock > 4.f ? FMath::Min(FMath::Max(Normal - FMath::Max(Speed, 0.f), 0.f) * Dt * Num(TEXT("MistakeBack")), Normal * Num(TEXT("MistakeMost")) - Forgiven) : 0.f;
		if (More > 0.f) { Owed += More; Forgiven += More; }
	};
	if (bTrouble)
	{
		// A part of the way a mistake costs comes back, and never more than a crash is worth. Whoever just stands there gets no more than that either.
		if (Clean > Num(TEXT("MistakeNew"))) Forgiven = 0.f;
		Clean = 0.f;
		Pay();
	}
	else
	{
		Clean += Dt;
		if (Clean < 4.f && Forgiven > 0.f) Pay(); // getting back up to speed costs way too
		Normal += (Speed - Normal) * (1.f - FMath::Exp(-Dt / FMath::Max(Num(TEXT("PaceSeconds")), 0.1f)));
	}
	Normal = FMath::Max(Normal, CarTop * Num(TEXT("PaceLeast")));
	// The rivals ahead take it a little easier until that is paid back.
	const float Slower = Owed > 0.f ? FMath::Clamp(1.f - Num(TEXT("MistakePace")), 0.f, 0.7f) : 0.f;
	Owed = Slower > 0.f ? FMath::Max(Owed - Normal * Slower * Dt, 0.f) : 0.f;
	Pace = Normal * (1.f - Slower);
}

float FRaceHunt::PeaceMetres() const { return Normal * Num(TEXT("LastPeace")); }

float FRaceHunt::SprintMetres() const
{
	return bWonCourse || Num(TEXT("SprintAlways")) > 0.f ? FMath::Max(Num(TEXT("SprintMetres")), 0.f) : 0.f;
}

float FRaceHunt::HelpLeft(const FRacer* Me, const ARaceTrack& Road) const
{
	if (!Me) return 0.f;
	// In seconds and not as a share of the way: a race twice as long would hand over twice the time there. On a very short course it's still only the last part.
	const float Metres = FMath::Clamp(Normal * Num(TEXT("LastSeconds")), 1.f, Road.Length * 0.4f);
	// Give the player the same time to make a pass before the leaders are free to sprint.
	const float Line = Road.Length - SprintMetres();
	return 1.f - FMath::SmoothStep(Line - Metres, Line, Me->Spot.S);
}

void FRaceHunt::SetSpeed(FRacer& X, const FRacer* Me, const ARaceTrack& Road, float Middle, float Level, float Dt) const
{
	const float Ahead = Num(TEXT("SpeedAhead")), Behind = FMath::Max(Num(TEXT("SpeedBehind")), Ahead);
	const float Gap = X.Spot.S - Middle;
	const float Sprint = SprintMetres();
	const bool bRunUp = X.Spot.Cut < 0 && (Road.ToLip(X.Spot.S) < 45.f || Road.GapAt(X.Spot.S, 1.f) >= 0);
	// A leader crossing the sprint line uses its own engine. The driver still steers, brakes
	// and spends the boost in its tank. Getting hit still costs time, and jumps need the usual run-up.
	if (Me && Gap > 0.f && Sprint > 0.f && X.Spot.S >= Road.Length - Sprint)
	{
		const float Kept = X.Shaken > 0.f ? FMath::Clamp(Num(TEXT("HitPace")), 0.3f, 1.f) : 1.f;
		X.Eager = 0.f;
		X.Want = X.Top = X.CarTop * Faster * (bRunUp ? FMath::Max(Kept, 0.95f) : Kept);
		X.BoostTop = bRunUp ? X.Top : X.CarBoost * Kept;
		return;
	}
	// Outside the sprint the leaders go by the player's pace. The farther behind, the more they hurry.
	// But whoever stands around for long doesn't get such a big lead back for nothing.
	// Where they start to take it easy stays the same in faster races, so the first one stays in sight.
	const float Ease = FMath::Max(Num(TEXT("EaseMetres")), 1.f), Lost = FMath::Max(Num(TEXT("LostMetres")) * Farther(), Ease + 1.f);
	// Each course says how much of that waiting it wants: where little goes wrong for the player, full waiting makes the race too easy.
	const float Far = FMath::Lerp(Ahead, FMath::Min(Num(TEXT("SpeedFarAhead")), Ahead), FRaceData::Get().WaitOf(Road.TrackName));
	// Who is behind comes back: the nearer the player is, the less it takes, but it starts right behind the bumper. Not on the last stretch, see below.
	const float Fade = 1.f - HelpLeft(Me, Road);
	// Whoever the player has just hit falls back for a while, so a ram is worth something and not just a noise.
	// The chase gets weaker over the second half of the race, so a lead that was earned there is worth something at the end.
	const float Late = Me ? FMath::Lerp(1.f, FMath::Clamp(Num(TEXT("ChaseLate")), 0.f, 1.f), FMath::GetMappedRangeValueClamped(FVector2f(0.4f, 0.8f), FVector2f(0.f, 1.f), Me->Spot.S / FMath::Max(Road.Length, 1.f))) : 1.f;
	const float Part = X.Shaken > 0.f ? 0.f : Late * (X.InLine < FMath::RoundToInt(Num(TEXT("ChaseAtOnce"))) ? 1.f : FMath::Clamp(Num(TEXT("ChaseRest")), 0.f, 1.f));
	const float Chase = Gap < 0.f ? Part * FMath::Pow(FMath::Min(-Gap / FMath::Max(Num(TEXT("CatchUpMetres")) * Farther(), 1.f), 1.f), FMath::Max(Num(TEXT("CatchUpCurve")), 0.1f)) : 0.f;
	X.Eager = Me ? Chase * (1.f - Fade) : 0.f;
	// A mistake of the player's slows down whoever is ahead, so it can be made up for. Whoever is behind doesn't wait for anybody and drives past.
	// A rival the player has just hit drives slower for a while, so a ram gains ground.
	const float Base = Faster * (Me && Gap < 0.f ? Normal : Pace) * (Me ? Copied() * (X.Shaken > 0.f ? FMath::Clamp(Num(TEXT("HitPace")), 0.3f, 1.f) : 1.f) : 1.f);
	float Share = Gap > 0.f ? FMath::Lerp(Ahead, Far, FMath::SmoothStep(0.f, Ease, Gap) - FMath::SmoothStep(FMath::Max(Lost * 0.5f, Ease), Lost, Gap))
		: FMath::Lerp(Ahead, Behind, Chase);
	Share *= X.Row.Pace;
	if (Gap > 0.f) Share = FMath::Min(Share, Ahead);
	float Want = Base * Share;
	// The course's usual finish pace. With a sprint the pack settles before the line,
	// using this course's existing easing for rivals far ahead. This also ends the chase.
	const float Own = X.CarTop * Level * Faster * X.Row.Pace * (Me ? Copied() * (X.Shaken > 0.f ? FMath::Clamp(Num(TEXT("HitPace")), 0.3f, 1.f) : 1.f) : 1.f);
	if (!Me) Want = Own * FMath::GetMappedRangeValueClamped(FVector2f(-80.f, 80.f), FVector2f(1.08f, 0.92f), Gap);
	else
	{
		const float Settle = Sprint > 0.f ? FMath::Min(Own, Base * Far * X.Row.Pace) : Own;
		Want = FMath::Lerp(Want, FMath::Min(Want, Settle), Fade);
	}
	// Slowly up and down, so nobody sees it happen
	X.Want = X.Want <= 0.f ? Want : FMath::FInterpConstantTo(X.Want, Want, Dt, Num(TEXT("SpeedChange")));

	// Nobody reaches the top speed on average: hills, bends and bumps cost some. This much is left, measured as they go.
	// It may go above 1 only where the flood of "Down the Drain" carries them. Without that they'd drive away from the player there.
	const FBuggyState& S = X.State();
	if (S.GroundedWheels >= 3 && !S.bSpinning && X.HitAge > 2.f && X.Fall <= 0.f && X.Down <= 0.f && X.MarkAge < 0.5f && FMath::Abs(X.Want - Want) < 1.f && X.Top > 1.f)
	{
		const bool bFlood = Road.TrackName == FName("DownTheDrain");
		X.Keeps = FMath::Clamp(X.Keeps + (Along(X) / X.Top - X.Keeps) * Dt / 6.f, 0.85f, bFlood ? FMath::Max(Num(TEXT("CarriedMost")), 1.f) : 1.f);
	}
	float Top = X.Want / X.Keeps;
	const float Most = Base * Behind / X.Keeps;
	const FRaceAttack& H = X.Brain.Hunt;
	// An attack needs that speed now and not on average, so it asks for a little more until it has it.
	if (H.IsOn()) Top = FMath::Clamp(H.Speed * 1.04f + FMath::Max(H.Speed - Along(X), 0.f), 6.f, Most);
	// A jump takes the same run-up for everyone, however easy the others take it.
	// And nobody hurries so much that it flies past the bend behind the jump.
	if (bRunUp) Top = FMath::Clamp(Top, X.CarTop * 0.95f, X.CarTop * 1.05f);
	X.Top = Top;
	// Boost is a short push. Behind the player it adds as much as the player's own, ahead of the player only a little.
	const float More = FMath::Max(X.CarBoost - X.CarTop, 0.f) * FMath::GetMappedRangeValueClamped(FVector2f(-25.f, 0.f), FVector2f(1.f, 0.15f), Me ? Gap : -25.f);
	X.BoostTop = bRunUp ? Top : FMath::Min(Top + (H.IsOn() ? 0.f : More), FMath::Max(Most, Top));
}

// ---------------------------------------------------------------- the hunt

float FRaceHunt::Fits(const FRacer& X, const FRacer& Me, EHuntMove Move) const
{
	const float Ds = X.Spot.S - Me.Spot.S, Du = X.Spot.U - Me.Spot.U, Beside = FMath::Abs(Du), Side = Du >= 0.f ? 1.f : -1.f;
	switch (Move)
	{
	case EHuntMove::Ram: return FMath::Abs(Ds) < 7.f && Beside > 2.f && Beside < 10.f ? X.Row.Ram : 0.f;
	case EHuntMove::Tail: return Ds < -5.f && Ds > -24.f && Beside < 8.f ? X.Row.Ram * 0.8f : 0.f;
	case EHuntMove::Squeeze:
	{
		// Only towards an edge that is close, from the side of the middle.
		const float Room = Me.Spot.Half + Side * Me.Spot.U;
		return FMath::Abs(Ds) < 6.f && Beside > 2.f && Beside < 8.f && Room < 9.f ? X.Row.Squeeze * (1.5f - Room / 9.f) : 0.f;
	}
	case EHuntMove::Block: return Ds > 6.f && Ds < 28.f && Beside < 9.f ? X.Row.Block : 0.f;
	case EHuntMove::Brake: return Ds > 6.f && Ds < 15.f && Beside < 2.f ? X.Row.Brake : 0.f;
	default: return 0.f;
	}
}

void FRaceHunt::Begin(FRacer& X, const FRacer& Me, EHuntMove Move)
{
	FRaceAttack& H = X.Brain.Hunt;
	const float Rest = H.Rest, Grudge = H.Grudge;
	H = FRaceAttack();
	H.Rest = Rest; H.Grudge = Grudge;
	H.Move = Move;
	H.Side = X.Spot.U >= Me.Spot.U ? 1.f : -1.f;
	H.Lane = X.Spot.U;
	H.Speed = Along(X);
	H.Warn = Num(TEXT("HuntWarn"));
	H.Most = H.Warn + (Move == EHuntMove::Ram ? 1.2f : Move == EHuntMove::Tail ? 2.6f : Move == EHuntMove::Squeeze ? 2.8f : Move == EHuntMove::Block ? 2.8f : 0.7f);
	X.Brain.Target = -1; X.Brain.Anger = 0.f; X.Brain.DriftSide = 0.f;
	++Begun[(int32)Move];
}

void FRaceHunt::End(FRacer& X, float Fight) const
{
	FRaceAttack& H = X.Brain.Hunt;
	H.Move = EHuntMove::None;
	H.bBoost = H.bBrake = false;
	H.Rest = X.Brain.Dice.FRandRange(0.6f, 1.4f) * Num(TEXT("HuntRest")) / FMath::Clamp(Fight, 0.3f, 3.f);
}

void FRaceHunt::Go(FRacer& X, const FRacer& Me, float Dt)
{
	FRaceAttack& H = X.Brain.Hunt;
	H.Age += Dt;
	const float Ds = X.Spot.S - Me.Spot.S, Du = X.Spot.U - Me.Spot.U, Prey = Along(Me);
	// The warning lasts until it is in place, but not forever.
	const bool bReady = H.Move == EHuntMove::Ram || H.Move == EHuntMove::Squeeze ? FMath::Abs(Ds) < 2.2f : H.Move == EHuntMove::Tail ? Ds > -11.f : true;
	if (!bReady && H.IsWarning() && H.Late < 1.2f) { H.Age -= Dt; H.Late += Dt; }
	const bool bWarn = H.IsWarning();
	const auto KeepAt = [&](float Metres) { return Prey + FMath::Clamp((Metres - Ds) * 1.4f, -5.f, 7.f); };
	switch (H.Move)
	{
	case EHuntMove::Ram:
		// Alongside: swing out so it can be seen, then lean in. From then on it doesn't follow a player who brakes.
		if (bWarn) { H.Lane = Me.Spot.U + H.Side * 4.4f; H.Speed = KeepAt(0.8f); }
		else H.Lane = Me.Spot.U - H.Side * 2.5f;
		if (FMath::Abs(Ds) > 11.f || Du * H.Side < -1.5f) H.Age = H.Most + 1.f;
		break;
	case EHuntMove::Tail:
		// From behind: sits there for a moment, then goes for the back corner.
		H.Lane = Me.Spot.U + H.Side * (bWarn ? 1.4f : 0.8f);
		H.Speed = bWarn ? KeepAt(-8.f) : Prey + 8.f;
		H.bBoost = !bWarn;
		if (Ds > 0.f || Ds < -34.f) H.Age = H.Most + 1.f;
		break;
	case EHuntMove::Squeeze:
		H.Lane = Me.Spot.U + H.Side * (bWarn ? 3.6f : -0.6f);
		H.Speed = KeepAt(0.6f);
		// Lets go once the player is over the edge
		if (FMath::Abs(Ds) > 9.f || Du * H.Side < -1.f || -H.Side * Me.Spot.U > Me.Spot.Half + 1.f) H.Age = H.Most + 1.f;
		break;
	case EHuntMove::Block:
		H.Lane = Me.Spot.U;
		H.Speed = Prey * (Ds > 14.f ? 0.82f : 0.93f);
		if (Ds < 1.f || Ds > 34.f) H.Age = H.Most + 1.f;
		// Close enough, right in the way: some of them can't resist.
		else if (!bWarn && Ds < 13.f && Ds > 5.f && FMath::Abs(Du) < 1.8f && X.Brain.Dice.FRand() < X.Row.Brake * 1.2f * Dt) Begin(X, Me, EHuntMove::Brake);
		break;
	case EHuntMove::Brake:
		if (bWarn) { H.Lane = Me.Spot.U; H.Speed = Prey; }
		else { H.bBrake = Along(X) > Prey * 0.45f; H.Speed = Prey * 0.45f; }
		if (Ds < 0.f || Ds > 24.f) H.Age = H.Most + 1.f;
		break;
	default: break;
	}
}

bool FRaceHunt::Send(TArray<FRacer>& All, const ARaceTrack& Road, int32 PlayerId, EHuntMove Move)
{
	if (!All.IsValidIndex(PlayerId)) return false;
	const FRacer& Me = All[PlayerId];
	FRacer* Best = nullptr; float Nearest = 45.f;
	for (FRacer& X : All)
	{
		if (X.IsHuman() || X.Brain.Hunt.IsOn() || !CanAttack(X, Road)) continue;
		const float Ds = X.Spot.S - Me.Spot.S;
		const float Far = FMath::Abs(Ds - (Move == EHuntMove::Tail ? -10.f : Move == EHuntMove::Block || Move == EHuntMove::Brake ? 11.f : 0.f));
		if ((Move == EHuntMove::Block || Move == EHuntMove::Brake) != (Ds > 3.f) && Far > 3.f) continue;
		if (Far < Nearest) { Nearest = Far; Best = &X; }
	}
	if (!Best) return false;
	Break = 0.f;
	Begin(*Best, Me, Move);
	return true;
}
