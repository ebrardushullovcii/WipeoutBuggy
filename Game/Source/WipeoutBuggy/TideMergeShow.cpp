// What the big trick of each merged tower looks like in Tower Defense, right when the match does it. The tower's own act from today's rounds plays too, but it winds up for
// seconds, and here whoever it hits is stuck at once.
#include "TideCrew.h"
#include "FxField.h"
#include "FxStrips.h"
#include "RoundGame.h"
#include "StripFx.h"
#include "TideMarks.h"
#include "TowerActor.h"

namespace TideMergeLocal
{
	const FVector Up(0, 0, 1);
	constexpr float South = 180.f; // where the camera is
	FVector Around(float Degrees) { const float A = FMath::DegreesToRadians(Degrees); return FVector(FMath::Cos(A), FMath::Sin(A), 0); }
}

void ATideCrew::MergeTrick(const Tide::Effect& E)
{
	using namespace TideMergeLocal;
	if (E.Type < 0 || E.Type >= Tide::Merges) return;
	const FTowerShown* Shown = nullptr;
	for (const Tide::Structure& S : Match->Towers) if (S.Merge == E.Type && Tide::Distance(S.Pos, E.From) < 1.f) Shown = Towers.Find(S.Id);
	const ATowerActor* T = Shown ? Shown->Actor.Get() : nullptr;
	const FVector Foot = At(E.From), Middle = At(E.To);
	const FVector Head(Foot.X, Foot.Y, T ? FMath::Clamp(T->VisibleTopZ(), Foot.Z + 900., Foot.Z + 3200.) : Foot.Z + 2000.);
	float Wide = FMath::Min(E.Size, 260.f) * Unit;
	const float Holds = FMath::Clamp(Tide::Recipes[E.Type].Hold, .9f, 2.6f);
	const FLinearColor C = FTideMarks::Glow(FTideMarks::Merged[E.Type]);
	// Whoever it gets, the closest first, and not more than one can take in.
	TArray<FVector> Them;
	const float Reach = E.Size + Tide::Recipes[E.Type].Push * 1.2f; // some have been knocked back by now
	for (const Tide::Unit& U : Match->Pack) if (!U.Away() && Tide::Distance(U.Pos, E.To) <= Reach) Them.Add(At(U.Pos));
	Them.Sort([&Middle](const FVector& A, const FVector& B) { return FVector::DistSquared2D(A, Middle) < FVector::DistSquared2D(B, Middle); });
	// Most of them reach all around the tower. What comes down in one piece then lands where the crowd is thickest, on the road and not on the tower itself.
	FVector Where = Middle;
	if (FVector::Dist2D(Foot, Middle) < 600. && Them.Num())
	{
		int32 Most = 0;
		for (const FVector& A : Them) if (FVector::Dist2D(A, Foot) > 1300.)
		{
			int32 Near = 0; FVector Sum(0);
			for (const FVector& B : Them) if (FVector::DistSquared2D(A, B) < FMath::Square(1000.) && FVector::Dist2D(B, Foot) > 1300.) { ++Near; Sum += B; }
			if (Near > Most) { Most = Near; Where = Sum / Near; }
		}
		Wide = FMath::Min(Wide, 1300.f);
	}
	if (Them.Num() > 14) Them.SetNum(14);

	const auto Drop = [&](const TCHAR* Piece, const TCHAR* Clip, const FVector& On, float Tall, float Stay, float Wait = 0.f) { FTidePlay P; P.Piece = Piece; if (Clip) P.Clip = Clip; P.Tall = Tall; P.From = On + FVector(300., 0., 3400.); P.To = On; P.Flight = .3f; P.Stay = Stay; P.Wait = Wait; P.Yaw = South; return P; };
	const auto Lies = [&](const TCHAR* Piece, const TCHAR* Clip, const FVector& On, float Across, float Stay, float Wait = 0.f) { FTidePlay P; P.Piece = Piece; if (Clip) P.Clip = Clip; P.Wide = Across; P.From = P.To = On + Up * 25.; P.Flight = 0.f; P.Stay = Stay; P.Wait = Wait; P.Yaw = South; return P; };
	const auto Throw = [&](const TCHAR* Piece, const TCHAR* Clip, const FVector& On, float Tall, float High, float Wait) { FTidePlay P; P.Piece = Piece; if (Clip) P.Clip = Clip; P.Tall = Tall; P.From = Head; P.To = On; P.Flight = .36f; P.High = High; P.Wait = Wait; return P; };
	const auto Lands = [this](const TCHAR* Strip, float Size, const TCHAR* Paint = nullptr, float Shakes = 0.f) { return [this, Strip, Size, Paint, Shakes](const FVector& V) { AFxStrips::Play(this, Paint ? FStrip(Strip, V, Size, Paint) : FStrip(Strip, V, Size)); if (Shakes > 0.f) Rumble = FMath::Max(Rumble, Shakes); }; };
	int32 i = 0;
	switch (E.Type)
	{
	case 0: // Slushie Machine: a spoonful for everyone, and a puddle that keeps them
		for (const FVector& V : Them)
		{
			const float Wait = .025f * i++;
			FTidePlay P = Throw(TEXT("Shot_BrainFreeze"), TEXT("Shot_Fly"), V, 480.f, 900.f, Wait); P.Lands = Lands(TEXT("Slush_Splat"), 1.5f, TEXT("Ice"), .15f); Plays.Add(MoveTemp(P));
			Plays.Add(Lies(TEXT("SlushPuddle"), TEXT("Idle"), V, 720.f, Holds, Wait + .34f));
		}
		break;
	case 1: // Car Wash: three brushes roll over them, and foam stays behind
		for (int32 k = -1; k <= 1; ++k) // out of the hall to both sides and to the front
		{
			const FVector Out = Around(South + k * 78.f);
			FTidePlay P; P.Piece = "Sweeper"; P.Clip = "Roll"; P.Tall = 720.f; P.From = Foot + Out * 500.; P.To = Foot + Out * 2300.; P.Flight = .8f; P.Trail = "Foam_Pop"; P.TrailSize = .8f; Plays.Add(MoveTemp(P));
		}
		for (const FVector& V : Them) { Plays.Add(Lies(TEXT("SurferFoam"), TEXT("Idle"), V, 460.f, 1.2f, .35f + .02f * i)); AFxStrips::Play(this, FStrip("Bubble", V + Up * 300., 2.2f).Later(.4f + .03f * i++)); }
		break;
	case 2: // Eel of Fortune: lightning for everyone who is wet
		for (const FVector& V : Them) { const float Wait = .04f * i++; Plays.Add(FTideRay{ Head, V + Up * 200., FLinearColor(.06f, .85f, .14f), Wait, .35f, 34.f, true }); AFxStrips::Play(this, FStrip("Shock_Ball", V + Up * 180., 1.2f).Later(Wait)); }
		break;
	case 3: // Dunk Tank: a bucket as big as a house tips over, and they stand in it
	{
		FTidePlay P = Drop(TEXT("Brigade_Bucket"), TEXT("Bucket_Fly"), Where + Up * 250., 1500.f, .7f); P.Tumble = 400.f; P.Lands = Lands(TEXT("Water_Splash"), 4.5f, nullptr, .6f); Plays.Add(MoveTemp(P));
		Plays.Add(Lies(TEXT("DunkPuddle"), TEXT("Idle"), Where, Wide * 1.6f, Holds, .3f));
		for (const FVector& V : Them) AFxStrips::Play(this, FStrip("Water_Splash", V, 1.6f).Later(.32f + .02f * i++));
		break;
	}
	case 4: // Snow Globe: everyone gets a globe of their own, and it snows inside
		for (const FVector& V : Them)
		{
			const float Wait = .03f * i++;
			FTidePlay P = Throw(TEXT("SurferGlobe"), TEXT("Idle"), V, 620.f, 1100.f, Wait); P.Stay = Holds; P.Yaw = South; P.Lands = Lands(TEXT("Slush_Bits"), 1.6f, TEXT("Snow"), .2f); Plays.Add(MoveTemp(P));
			AFxStrips::Play(this, FStrip("Slush_Bits", V + Up * 500., 1.5f, "Snow").Later(Wait + .36f + Holds));
		}
		Plays.Add(Lies(TEXT("FrostCloud"), TEXT("Frost_Blast"), Where, Wide * 1.4f, .8f, .3f));
		break;
	case 5: // Frankenfridge: his snowmen wake up with a shock and jump down to the road
		for (const TCHAR* Man : { TEXT("Snowman_1"), TEXT("Snowman_2"), TEXT("Snowman_3") })
		{
			const FVector On = Where + Around(i * 120.f) * 420.;
			FTidePlay P = Throw(Man, TEXT("Jump"), On, 820.f, 1300.f, .08f * i); P.Flight = .5f; P.Then = "Hug"; P.Stay = 1.4f; P.Yaw = South; P.Lands = Lands(TEXT("Slush_Splat"), 1.6f, TEXT("Snow"), .25f); Plays.Add(MoveTemp(P));
			Plays.Add(FTideRay{ Head + Up * 900., Head - Up * 300., FLinearColor(.5f, .3f, 1.f), .06f * i++, .3f, 80.f, true });
		}
		break;
	case 6: // Free Samples: a huge cone for the crowd, and a small one for everybody else
	{
		for (const FVector& V : Them) if (FVector::Dist2D(V, Where) > 800. && i < 9) { FTidePlay S = Throw(TEXT("SampleCone"), TEXT("Idle"), V + FVector(-180., 0., 0.), 620.f, 1000.f, .05f * i++); S.Stay = Holds; S.Yaw = South; S.Lands = Lands(TEXT("Slush_Splat"), 1.1f, TEXT("Ice")); Plays.Add(MoveTemp(S)); }
		FTidePlay P = Drop(TEXT("SampleCone"), TEXT("Idle"), Where, 1500.f, Holds); P.Lands = Lands(TEXT("Slush_Splat"), 2.6f, TEXT("Ice"), .5f); Plays.Add(MoveTemp(P));
		break;
	}
	case 7: // Bad Hair Day: it jumps from hairdo to hairdo and pulls them together
		for (const FVector& V : Them)
		{
			const float Wait = .05f * i;
			Plays.Add(FTideRay{ i ? Them[i - 1] + Up * 420. : Head, V + Up * 420., FLinearColor(1.f, .3f, .9f), Wait, .6f, 48.f, true });
			AFxStrips::Play(this, FStrip("Spark_Burst", V + Up * 420., 1.3f).Tinted(C).Later(Wait)); ++i;
		}
		break;
	case 8: // Wacky Walter: a slap for each of them
		for (const FVector& V : Them)
		{
			const float Wait = .05f * i++;
			FTidePlay P = Lies(TEXT("Slap_Star"), TEXT("Slap_Hit"), V + FVector(-150., 0., 250.), 0.f, .45f, Wait); P.Tall = 760.f; Plays.Add(MoveTemp(P));
			AFxStrips::Play(this, FStrip("Spark_Burst", V + Up * 250., 1.2f, "Gold").Later(Wait));
		}
		Rumble = FMath::Max(Rumble, .5f);
		break;
	case 9: // Bug Zapper: bzzt, and a coin for each
		for (const FVector& V : Them)
		{
			const float Wait = .05f * i++;
			Plays.Add(FTideRay{ Head, V + Up * 220., FLinearColor(.45f, .35f, 1.f), Wait, .3f, 55.f, true });
			AFxStrips::Play(this, FStrip("Shock_Ball", V + Up * 200., 1.f).Later(Wait)); AFxStrips::Play(this, FStrip("Twinkle", V + Up * 600., 2.6f).Later(Wait + .25f));
		}
		break;
	case 10: // Flume of Doom: a wave down the slide, and a drain that swallows them
	{
		FTidePlay P; P.Piece = "KingsWave"; P.Clip = "Roll"; P.Then = "Break"; P.Tall = 950.f; P.From = Foot; P.To = Where; P.Flight = .45f; P.Stay = .45f; P.Lands = Lands(TEXT("Water_Splash"), 3.6f, nullptr, .5f); Plays.Add(MoveTemp(P));
		FTidePlay D = Lies(TEXT("Drain"), TEXT("Drain_Swirl"), Where, FMath::Min(Wide * 1.7f, 2600.f), Holds + .4f, .3f); Plays.Add(MoveTemp(D));
		break;
	}
	case 11: // Speed Trap: the camera flashes, and everyone gets a ticket
		Round->Effects->Disc(Where + Up * 60., Wide, FLinearColor::White, .9f);
		for (const FVector& V : Them) { FTidePlay P = Throw(TEXT("SurferTicket"), TEXT("Idle"), V + Up * 330., 380.f, 1100.f, .04f * i++); P.Tumble = 720.f; P.Flight = .5f; P.Stay = Holds; P.Yaw = South; P.Lands = Lands(TEXT("Twinkle"), 2.2f); Plays.Add(MoveTemp(P)); }
		break;
	case 12: // Go With the Flow: a pool opens in the road, and they drift in it
	{
		const float Across = FMath::Min(Wide * 2.f, 3000.f);
		FTidePlay P = Lies(TEXT("FlowPool"), TEXT("PoolDrift"), Where, Across, Holds + .8f); Plays.Add(MoveTemp(P));
		for (; i < 8; ++i) AFxStrips::Play(this, FStrip("Water_Splash", Where + Around(i * 45.f) * Across * .42, 1.3f).Later(.03f * i));
		break;
	}
	case 13: // Good Coach, Bad Coach: arrows on the road, and a whistle for the whole street
	{
		Plays.Add(Lies(TEXT("CoachArrows"), TEXT("RoadOrders"), Where, 2500.f, 1.9f));
		for (int32 k = 0; k < 3; ++k) Laters.Add({ k * .16f, [this, Head, C] { Round->Effects->Ring(Head - Up * 500., 1900.f, C, .55f); } });
		for (const FVector& V : Them) AFxStrips::Play(this, FStrip("Shock_Ring", V + Up * 30., .3f).Tinted(i % 2 ? FLinearColor(1.f, .2f, .1f) : FLinearColor(.2f, 1.f, .3f)).Later(.04f * i++));
		break;
	}
	default: break;
	}
}
