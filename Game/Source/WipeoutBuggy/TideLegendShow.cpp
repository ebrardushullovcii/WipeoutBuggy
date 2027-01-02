// What the fifteen legendary towers look like and what their big trick does, with the models and moves of the weapons in a round. Tide::Match decides who gets hit, this only shows it.
#include "TideCrew.h"
#include "FxField.h"
#include "FxStrips.h"
#include "RoundGame.h"
#include "StripFx.h"
#include "TowerActor.h"

namespace TideLegendLocal
{
	/** Who stands on top of it, what they do all day and what they do at the big trick. */
	struct FMascot { const TCHAR *Piece, *Idle, *Trick; float Tall, TrickSeconds; /* how far below the highest tip of the tower they stand, in cm */ float Lower = 60.f; };
	const FMascot Mascots[Tide::Kinds] = {
		{ TEXT("BouncyWhale"), TEXT("Bouncy_Nap_Loop"), TEXT("Bouncy_Boing"), 800.f, .8f }, { TEXT("Snowman_Host"), TEXT("Snowman_Sniffle"), TEXT("Snowman_Sneeze"), 1150.f, 1.2f },
		{ TEXT("Sharknado"), TEXT("Sharknado_Loop"), TEXT("Sharknado_Loop"), 1300.f, 1.f }, { TEXT("StormCat"), TEXT("Storm_Chase"), TEXT("Storm_Pounce"), 1300.f, 1.6f, 150.f },
		{ TEXT("Movie_Tub"), TEXT("Tub_Wait"), TEXT("Tub_Land"), 1000.f, .5f, 900.f }, { TEXT("Octopus"), TEXT("Octopus_Read"), TEXT("Octopus_Swat"), 1100.f, 1.2f, 600.f },
		{ TEXT("Kart_TowerBreaker"), TEXT("Kart"), TEXT("KartWheelie"), 800.f, .8f }, { TEXT("DiscoStar"), TEXT("Star_Party"), TEXT("Star_Party"), 1000.f, 1.f },
		{ TEXT("GuardHunk"), TEXT("Flex"), TEXT("Cheer"), 1200.f, 1.4f }, { TEXT("MegaBass"), TEXT("Bass_Worm"), TEXT("Bass_Drop"), 1000.f, 3.f },
		{ TEXT("Urchin_Sister"), TEXT("Sister_Idle"), TEXT("Sister_Stepped"), 950.f, 1.f }, { TEXT("CrabKing"), TEXT("King_Hold"), TEXT("King_Pinch"), 950.f, .5f },
		{ TEXT("StrikeBall"), TEXT("Ball_Roll"), TEXT("Ball_Dizzy"), 950.f, 1.f, 1100.f }, { TEXT("Bus_Double"), TEXT("Drive"), TEXT("Drive"), 750.f, 1.f },
		{ TEXT("Loan_Shark"), TEXT("Shark_Walk"), TEXT("Shark_Bite"), 1150.f, 1.4f } };
	const FVector Up(0, 0, 1);
	constexpr float South = 180.f;
	FVector Around(float Degrees) { const float A = FMath::DegreesToRadians(Degrees); return FVector(FMath::Cos(A), FMath::Sin(A), 0); }
}

/** The one on top of a legend, and whatever keeps going around it. */
void ATideCrew::DrawLegend(const Tide::Structure& S, FTowerShown& Shown, const FVector& Foot, double Top)
{
	using namespace TideLegendLocal;
	if (!bLegendShow || Down > .5f) return;
	const FMascot& M = Mascots[FMath::Clamp(S.Type, 0, Tide::Kinds - 1)];
	const float T = float(Clock), Since = float(Clock - Shown.Tricked), Pops = FMath::Sin(Shown.Pop * PI);
	const bool bTrick = Since < M.TrickSeconds;
	const float Tall = M.Tall * LegendMascot * (1.f + .35f * Pops), Asleep = S.Asleep > 0 ? 1.f : 0.f;
	const FVector Stands(Foot.X, Foot.Y, Top - M.Lower);
	const float Runs = Asleep > 0.f ? 0.f : T;
	const auto Ring = [&](FName Piece, FName Clip, int32 Many, float High, float Pace, float Far, bool bAlong)
	{
		for (int32 i = 0; i < Many; ++i)
		{
			const float A = Runs * Pace + i * 360.f / Many;
			Plays.Put(Piece, Foot + Around(A) * Far + Up * FTideMarks::Height(), bAlong ? A + (Pace > 0.f ? 90.f : -90.f) : A, High, Clip, Runs + i * .37f, nullptr);
		}
	};
	switch (S.Type)
	{
	case Tide::Cannon: Ring("KingsWave", "Roll", 3, 520.f, 40.f, 830.f, true); break;
	case Tide::Whirlpool: Ring("KrakenArm", "Kraken_WalkTheDog", 4, 900.f, 0.f, 800.f, false); break;
	case Tide::Volume:
		for (const float Side : { -1.f, 1.f }) Plays.Put(Side < 0.f ? "SpeakerTower_A" : "SpeakerTower_B", Foot + FVector(-250.f, Side * 820.f, FTideMarks::Height()), South, 1250.f, Side < 0.f ? "Tower_A_Beat" : "Tower_B_Beat", Runs);
		break;
	case Tide::Signpost: Ring("Bus_Double", "Drive", 3, 420.f, 55.f, 850.f, true); break; // a motorway around its own stage
	case Tide::Ramp: Ring("Kart_TowerBreaker", "Kart", 2, 380.f, 120.f, 830.f, true); break;
	case Tide::Urchin: Ring("Urchin_Small", "Urchin_Waddle", 7, 260.f, 22.f, 800.f, true); break;
	case Tide::Shirt: Ring("BeachBall", "Still", 5, 260.f, -60.f, 800.f, true); break;
	default: break;
	}
	const float Hop = bTrick ? 420.f * FMath::Sin(PI * FMath::Min(Since / .45f, 1.f)) : 0.f;
	const bool bFlies = S.Type == Tide::Zap || S.Type == Tide::Light;
	const float Sways = 12.f * FMath::Sin(T * 1.1f + S.Id);
	if (S.Type != Tide::Light) Plays.Put(M.Piece, Stands + Up * (Hop + (bFlies ? 160.f + 60.f * FMath::Sin(T * 1.9f) : 0.f)), South + Sways + (S.Type == Tide::Signpost || S.Type == Tide::Ramp ? -45.f : 0.f), Tall, bTrick ? M.Trick : M.Idle, bTrick ? Since : Runs, &Shown.Top);
	if (S.Type == Tide::Cannon) Plays.Put("GoldCrown", Stands + Up * (Hop + Tall * .92f), South, Tall * .5f, "GC_Kick", 0.f);
	if (S.Type == Tide::Light && (Asleep <= 0.f || bTrick)) Marks.Sun(Stands + Up * (520. + Hop), 620.f * LegendMascot * (1.f + .5f * Pops + (bTrick ? .35f : 0.f)), T);
	if (S.Type == Tide::Volume) Plays.Put("DiscoBall", Stands + Up * (Tall + 250.f), South, 620.f, "Disco_Party", Runs);
}

/** Once, when it does its big trick. What lands on whom comes one by one, see LegendCue. */
void ATideCrew::LegendTrick(const Tide::Structure& S, FTowerShown& Shown)
{
	using namespace TideLegendLocal;
	Shown.Tricked = Clock; Shown.TrickFrame = GFrameCounter; Shown.Hits = 0;
	if (!bLegendShow || !bTricksShow) return;
	AFxField& Fx = *Round->Effects;
	const FVector Foot = At(S.Pos);
	const FLinearColor C = FTideMarks::Glow(FTideMarks::Towers[S.Type]);
	Beacons.Add({ Foot, 0.f, 1.f, 620.f, C });
	AFxStrips::Play(this, FStrip("Shock_Ring", Foot + Up * 40., 1.1f).Tinted(C));
	Rumble = FMath::Max(Rumble, .4f);
	const auto Everybody = [this](int32 Most) { TArray<FVector> Out; for (const Tide::Unit& U : Match->Pack) if (!U.Away() && Out.Num() < Most) Out.Add(At(U.Pos)); return Out; };
	switch (S.Type)
	{
	case Tide::Cannon:
		// The king's own waves run out from it on all sides, and wherever somebody stands it steams.
		for (int32 i = 0; i < 10; ++i)
		{
			FTidePlay P; P.Piece = "KingsWave"; P.Clip = "Roll"; P.Then = "Break"; P.Tall = 780.f; P.From = Foot + Around(i * 36.f) * 500.f; P.To = Foot + Around(i * 36.f) * 2600.f; P.From.Z = P.To.Z = Foot.Z; P.Flight = .7f; P.Stay = .45f;
			Plays.Add(MoveTemp(P));
		}
		for (const FVector& V : Everybody(26)) AFxStrips::Play(this, FStrip("Water_Mist", V + Up * 60., 1.3f).Later(FMath::FRandRange(.1f, .5f)));
		break;
	case Tide::Light:
		// Every one of them gets a ray of their own.
		for (int32 i = 0; const FVector& V : Everybody(28))
		{
			const float Wait = .02f * i++;
			const FVector Sun(Foot.X, Foot.Y, Shown.Stand.Z > 0. ? Shown.Stand.Z : Foot.Z + 2700.);
			Plays.Add(FTideRay{ Sun, V + Up * 150., FLinearColor(1.f, .5f, .08f), Wait, .28f, 62.f });
			if (i % 2) AFxStrips::Play(this, FStrip("Flame", V, 1.6f).Lasting(.7f).Later(Wait));
		}
		for (int32 i = 0; i < 3; ++i) Laters.Add({ i * .1f, [this, Foot, i] { Round->Effects->Ring(Foot + TideLegendLocal::Up * 50., 7000.f - i * 1500.f, FLinearColor(1.f, .75f, .25f), .8f); } });
		break;
	case Tide::Volume:
		for (int32 i = 0; i < 4; ++i)
		{
			FTidePlay P; P.Piece = "BeatRing"; P.Clip = "BeatRing_Pulse"; P.Wide = 3800.f + i * 1100.f; P.From = P.To = Foot + Up * (60. + i * 30.); P.Flight = 0.f; P.Stay = .9f; P.Wait = i * .22f; P.Yaw = South;
			Plays.Add(MoveTemp(P));
		}
		break;
	case Tide::Fan: for (int32 i = 0; i < 12; ++i) Fx.Puff(Foot + Around(i * 30.f) * 700.f + Up * 200., 260.f, FLinearColor(.9f, 1.f, .97f), .7f, .5f, .1f, Around(i * 30.f + 60.f) * 2600.f); break;
	case Tide::Signpost: for (int32 i = 0; i < 2; ++i) AFxStrips::Play(this, FStrip("Smoke_Puff", Foot + Up * 200. + Around(i * 180.f) * 700., 1.8f)); break;
	default: break;
	}
}

/** Something a legend's big trick has just done to somebody. True when there is nothing else to show for it. */
bool ATideCrew::LegendCue(const Tide::Effect& E, const Tide::Structure& S, FTowerShown& Shown)
{
	using namespace TideLegendLocal;
	if (!bLegendShow || !bTricksShow) return false;
	AFxField& Fx = *Round->Effects;
	const FVector Where = At(E.To), Foot = At(E.From), Head = At(S.Pos) + Up * 2600.;
	const float Wide = E.Size * Unit, Wait = .045f * Shown.Hits++;
	const FLinearColor C = FTideMarks::Glow(FTideMarks::Towers[S.Type]);
	if (E.What == Tide::Cue::Horn) return true; // LegendTrick has shown that
	const auto Flies = [&](const TCHAR* Piece, const TCHAR* Clip, float Tall, float Flight, float High) { FTidePlay P; P.Piece = Piece; P.Clip = Clip; P.Tall = Tall; P.From = Head; P.To = Where; P.Flight = Flight; P.High = High; P.Wait = Wait; return P; };
	switch (S.Type)
	{
	case Tide::Ice:
		if (E.What == Tide::Cue::Shot) { AFxStrips::Play(this, FStrip("Slush_Splat", Where, 1.5f, "Ice").Later(Wait * .3f + .3f)); return true; }
		// Blocks of ice as big as a car fall out of a clear sky.
		for (int32 i = 0; i < 15; ++i)
		{
			const FVector To = Where + Around(i * 137.5f) * (Wide * .95f * FMath::Sqrt(i / 15.f));
			FTidePlay P; P.Piece = "IceBlock"; P.Clip = "Ice_Shake"; P.Then = "Ice_Burst"; P.Tall = i ? 560.f : 1100.f; P.From = To + FVector(900., 500., 5200.); P.To = To; P.Flight = .32f; P.Stay = .6f; P.Wait = i * .045f; P.Yaw = i * 77.f; P.Tumble = 300.f; P.Trail = "Slush_Bits"; P.TrailPaint = "Ice"; P.TrailSize = 3.f;
			P.Lands = [this, i](const FVector& V) { AFxStrips::Play(this, FStrip("Slush_Splat", V, i ? 1.4f : 2.6f, "Ice")); Rumble = FMath::Max(Rumble, i ? .25f : .6f); };
			Plays.Add(MoveTemp(P));
		}
		{ FTidePlay P; P.Piece = "FrostCloud"; P.Clip = "Frost_Blast"; P.Wide = Wide * 1.8f; P.From = P.To = Where; P.Flight = 0.f; P.Stay = .9f; P.Wait = .3f; P.Yaw = South; Plays.Add(MoveTemp(P)); }
		Fx.Ring(Where + Up * 40., Wide, FLinearColor(.5f, .9f, 1.f), .7f);
		return true;
	case Tide::Zap:
		if (E.What != Tide::Cue::Shot) return false;
		// The cat's lightning jumps from one to the next.
		Plays.Add(FTideRay{ Shown.Hits == 1 ? Head : At(E.From) + Up * 250., Where + Up * 250., FLinearColor(.5f, .25f, 1.f), Wait, .4f, 75.f, true });
		Laters.Add({ Wait, [this, Where] { StripFx::Strike(this, Where, .9f); AFxStrips::Play(this, FStrip("Shock_Ball", Where + TideLegendLocal::Up * 200., 1.5f).Lasting(.3f)); Rumble = FMath::Max(Rumble, .3f); } });
		return true;
	case Tide::Decoy:
	{
		// The biggest popcorn in the world, and fireworks around it.
		FTidePlay P = Flies(TEXT("Movie_Tub"), TEXT("Tub_Wait"), 1700.f, .5f, 1500.f); P.Then = "Tub_Burst"; P.Stay = .75f; P.Yaw = South;
		P.Lands = [this, Wide](const FVector& V)
		{
			Round->Effects->Confetti(V + TideLegendLocal::Up * 700., 50); StripFx::Explode(this, V + TideLegendLocal::Up * 100., 1.5f); Rumble = FMath::Max(Rumble, .6f);
			static const FLinearColor Colors[] = { { 1.f, .2f, .15f }, { 1.f, .75f, .15f }, { .2f, .8f, 1.f }, { 1.f, .3f, .8f } };
			for (int32 i = 0; i < 7; ++i) AFxStrips::Play(this, FStrip("Spark_Burst", V + TideLegendLocal::Around(i * 51.f) * Wide * .7 + TideLegendLocal::Up * (500. + 300. * (i % 3)), 3.f).Tinted(Colors[i % 4]).Later(.08f * i));
		};
		Plays.Add(MoveTemp(P));
		return true;
	}
	case Tide::Whirlpool:
		if (E.Size < 150.f) { AFxStrips::Play(this, FStrip("Water_Splash", Where, 2.6f).Later(.5f + Wait)); return true; }
		{
			FTidePlay P; P.Piece = "Drain"; P.Clip = "Drain_Gulp"; P.Wide = Wide * 1.7f; P.From = P.To = Where + Up * 50.; P.Flight = 0.f; P.Stay = 2.f; P.Yaw = South; Plays.Add(MoveTemp(P));
			for (int32 i = 0; i < 5; ++i)
			{
				FTidePlay A; A.Piece = "KrakenArm"; A.Clip = "Kraken_WalkTheDog"; A.Tall = 1500.f; A.To = Where + Around(i * 72.f) * Wide * .75; A.From = A.To - Up * 1400.; A.Flight = .3f; A.Stay = 1.4f; A.Wait = .1f * i; A.Yaw = i * 72.f + 180.f;
				A.Lands = [this](const FVector& V) { AFxStrips::Play(this, FStrip("Water_Splash", V, 2.f)); };
				Plays.Add(MoveTemp(A));
			}
		}
		for (int32 i = 0; i < 3; ++i) Laters.Add({ i * .3f, [this, Where, Wide] { Round->Effects->Ring(Where + TideLegendLocal::Up * 40., Wide, FLinearColor(.05f, .75f, .8f), .5f); } });
		Rumble = FMath::Max(Rumble, .6f);
		return true;
	case Tide::Ramp:
	{
		FTidePlay P = Flies(TEXT("Kart_TowerBreaker"), TEXT("KartWheelie"), 620.f, .5f, 1500.f); P.Wait = Wait * 2.5f; P.Tumble = Shown.Hits % 2 ? 720.f : 0.f; P.Trail = "Flame"; P.TrailSize = 2.4f; P.Then = "Kart"; P.Stay = .3f;
		P.Lands = [this](const FVector& V) { StripFx::Explode(this, V + TideLegendLocal::Up * 60., 1.25f); AFxStrips::Play(this, FStrip("Flame", V, 2.f).Lasting(.8f)); Rumble = FMath::Max(Rumble, .45f); };
		Plays.Add(MoveTemp(P));
		return true;
	}
	case Tide::Guard:
	{
		// The whole team jumps off the tower and lands between them: one in the middle and three around.
		static const TCHAR* const Team[] = { TEXT("GuardMuscle"), TEXT("GuardCap"), TEXT("Guard") };
		for (int32 i = 0; i < 3; ++i)
		{
			FTidePlay Q; Q.Piece = Team[i]; Q.Clip = "Arrive"; Q.Then = "Flex"; Q.Tall = 950.f; Q.From = Head; Q.To = Where + TideLegendLocal::Around(i * 120.f + 60.f) * Wide * .55; Q.Flight = .5f + .07f * i; Q.High = 900.f; Q.Stay = 1.1f; Q.Yaw = South;
			Q.Lands = [this](const FVector& V) { AFxStrips::Play(this, FStrip("Water_Splash", V, 1.8f)); AFxStrips::Play(this, FStrip("Shock_Ring", V + TideLegendLocal::Up * 30., .5f)); };
			Plays.Add(MoveTemp(Q));
		}
		FTidePlay P; P.Piece = "GuardHunk"; P.Clip = "Arrive"; P.Then = "Flex"; P.Tall = 1400.f; P.From = Head; P.To = Where; P.Flight = .42f; P.High = 1100.f; P.Stay = 1.2f; P.Yaw = South; P.Trail = "Water_Spray"; P.TrailSize = 1.4f;
		P.Lands = [this, Wide](const FVector& V)
		{
			for (int32 i = 0; i < 9; ++i) AFxStrips::Play(this, FStrip("Water_Splash", V + TideLegendLocal::Around(i * 45.f) * (i < 8 ? Wide * .5 : 0.), i < 8 ? 1.7f : 3.4f).Later(i * .02f));
			Round->Effects->Ring(V + TideLegendLocal::Up * 40., Wide, FLinearColor(1.f, .25f, .05f), .5f); Rumble = FMath::Max(Rumble, .65f);
		};
		Plays.Add(MoveTemp(P));
		return true;
	}
	case Tide::Volume: return false; // the coloured rings stay
	case Tide::Urchin:
		if (E.What != Tide::Cue::Shot) return false;
		{
			FTidePlay P = Flies(TEXT("Urchin_Small"), TEXT("Urchin_Ride"), 420.f, .3f, 500.f); P.Tumble = 900.f;
			P.Lands = [this, C](const FVector& V) { AFxStrips::Play(this, FStrip("Spark_Burst", V + TideLegendLocal::Up * 200., 1.9f).Tinted(FLinearColor(.8f, .2f, 1.f))); Round->Effects->Burst(V + TideLegendLocal::Up * 150., 8, 1.2f, C, FLinearColor(.5f, .1f, .7f)); };
			Plays.Add(MoveTemp(P));
		}
		return true;
	case Tide::Crab:
	{
		FTidePlay P = Flies(TEXT("CrabKing"), TEXT("King_Cheer"), 1250.f, .36f, 1700.f); P.Then = "King_Pinch"; P.Stay = .7f; P.Yaw = South;
		P.Lands = [this](const FVector& V)
		{
			Rumble = FMath::Max(Rumble, .6f); AFxStrips::Play(this, FStrip("Shock_Ring", V + TideLegendLocal::Up * 40., .7f).Tinted(FLinearColor(1.f, .3f, .08f))); AFxStrips::Play(this, FStrip("Foam_Pop", V, 2.f));
			FTidePlay Star; Star.Piece = "Slap_Star"; Star.Clip = "Slap_Hit"; Star.Tall = 1100.f; Star.From = Star.To = V + FVector(-300., 0., 700.); Star.Flight = 0.f; Star.Stay = .5f; Star.Yaw = TideLegendLocal::South; Plays.Add(MoveTemp(Star));
		};
		Plays.Add(MoveTemp(P));
		return true;
	}
	case Tide::Shirt:
	{
		// Everybody gets a ball in the face. A boss gets the big one.
		const bool bBoss = E.What == Tide::Cue::Blast;
		FTidePlay P = Flies(TEXT("BeachBall"), TEXT("Still"), bBoss ? 1300.f : 760.f, .34f, 700.f); P.Tumble = 900.f;
		P.Lands = [this, bBoss](const FVector& V) { AFxStrips::Play(this, FStrip("Spark_Burst", V + TideLegendLocal::Up * 250., bBoss ? 3.4f : 1.7f).Tinted(bBoss ? FLinearColor(1.f, .05f, .03f) : FLinearColor(.3f, 1.f, .4f))); AFxStrips::Play(this, FStrip("Foam_Pop", V, bBoss ? 2.f : 1.f)); if (bBoss) Rumble = FMath::Max(Rumble, .6f); };
		Plays.Add(MoveTemp(P));
		return true;
	}
	case Tide::Bank:
	{
		FTidePlay P = Flies(TEXT("Loan_Shark"), TEXT("Shark_Walk"), 1500.f, .4f, 1800.f); P.Then = "Shark_Bite"; P.Stay = 1.3f; P.Yaw = South;
		P.Lands = [this, Home = Head](const FVector& V)
		{
			Rumble = FMath::Max(Rumble, .6f); AFxStrips::Play(this, FStrip("Spark_Burst", V + TideLegendLocal::Up * 300., 3.f, "Gold")); AFxStrips::Play(this, FStrip("Foam_Pop", V, 2.f));
			// The tax flies home.
			for (int32 i = 0; i < 12; ++i) Laters.Add({ .35f + i * .05f, [this, V, Home, i]
			{
				FToss T; T.From = V + TideLegendLocal::Around(i * 77.f) * 250. + TideLegendLocal::Up * 350.; T.To = Home; T.Flight = .5f; T.High = 700.f; T.Size = 3.6f; T.Star = 2; T.Lands = "Twinkle"; T.Landing = 1.5f; Tosses.Add(T);
			} });
		};
		Plays.Add(MoveTemp(P));
		return true;
	}
	default: return false;
	}
}

/** For the picture test: pieces side by side, all as big as each other, and their real size in the log. */
void ATideCrew::DrawParade()
{
	for (int32 i = 0; i < Parade.Num(); ++i)
	{
		const FVector Where = At({ 190.f + i % 9 * 190.f, 300.f + i / 9 * 180.f });
		const float Zoom = Plays.Fit(Parade[i].Key, 1500.f), Wide = Plays.Fit(Parade[i].Key, 0.f, 1700.f);
		if (Paraded < Parade.Num()) { ++Paraded; UE_LOG(LogTemp, Display, TEXT("PARADE: %s %.0f cm high, %.0f cm wide"), *Parade[i].Key.ToString(), 1500.f / Zoom, 1700.f / Wide); }
		Plays.Put(Parade[i].Key, Where, TideLegendLocal::South + 25.f, 1500.f, Parade[i].Value, float(Clock), nullptr, FVector(FMath::Min(1.f, Wide / Zoom)));
	}
}
