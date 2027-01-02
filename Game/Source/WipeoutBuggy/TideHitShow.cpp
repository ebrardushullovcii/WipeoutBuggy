// How it feels to be hit, in tower defense: every kind of tower makes surfers flinch in its own way and sends the beaten ones off in its own way, and bosses stagger. Nothing here changes who gets hit or how hard.
#include "TideCrew.h"
#include "Crowd.h"
#include "FxField.h"
#include "FxStrips.h"
#include "RoundGame.h"
#include "StripFx.h"

namespace TideHitLocal
{
	struct FFeel
	{
		/** What they do when it hits them and for how long, how they go when it beats them, and how far and high that sends them compared to the usual. */
		ESurferClip Flinch; float Seconds; ESurferClip End; float Far, High;
		/** What bursts where they stood. */
		const TCHAR *Strip, *Paint; float Size;
	};
	/** In the order of Tide::Kind, then the heroes, then the merged towers with the very moves they have in a round. */
	constexpr int32 MergedFrom = Tide::Kinds + 1;
	const FFeel Feels[MergedFrom + Tide::Merges] = {
		{ ESurferClip::Swatted, .35f, ESurferClip::Swatted, 1.7f, 1.f, TEXT("Water_Splash"), nullptr, 1.1f },      // washed away
		{ ESurferClip::SlushStuck, .4f, ESurferClip::Dropped, .6f, .7f, TEXT("Slush_Splat"), TEXT("Ice"), 1.1f },  // in pieces of ice
		{ ESurferClip::Spun, .5f, ESurferClip::Spun, .9f, 2.f, TEXT("Smoke_Puff"), nullptr, .8f },                 // up and away
		{ ESurferClip::Charged, .45f, ESurferClip::Charged, .5f, 1.1f, TEXT("Shock_Ball"), nullptr, .9f },         // hair on end
		{ ESurferClip::Blasted, .4f, ESurferClip::Blasted, 1.3f, 1.6f, TEXT("Boom"), nullptr, .5f },
		{ ESurferClip::Spun, .4f, ESurferClip::Dunked, .15f, .5f, TEXT("Water_Splash"), nullptr, 1.6f },           // down the plughole
		{ ESurferClip::Bonk, .35f, ESurferClip::Swatted, 1.9f, 1.2f, TEXT("Foam_Pop"), nullptr, 1.1f },            // bowled over
		{ ESurferClip::Dazzled, .5f, ESurferClip::HotFeet, 1.1f, 1.f, TEXT("Flame"), nullptr, .9f },
		{ ESurferClip::Bonk, .35f, ESurferClip::Dropped, 1.4f, 1.2f, TEXT("Water_Splash"), nullptr, 1.1f },
		{ ESurferClip::Loud, .5f, ESurferClip::Boing, .9f, 1.8f, TEXT("Shock_Ring"), nullptr, .25f },              // bounced out by the bass
		{ ESurferClip::Hop, .5f, ESurferClip::Hop, .8f, 1.6f, TEXT("Spark_Burst"), TEXT("Red"), 1.1f },            // ouch
		{ ESurferClip::Swatted, .4f, ESurferClip::Thrown, 1.5f, 1.3f, TEXT("Spark_Burst"), TEXT("Red"), 1.3f },
		{ ESurferClip::Bonk, .4f, ESurferClip::Swatted, 1.6f, 1.1f, TEXT("Spark_Burst"), TEXT("Gold"), 1.2f },
		{ ESurferClip::WhichWay, .5f, ESurferClip::Swatted, 2.2f, 1.1f, TEXT("Smoke_Puff"), nullptr, .9f },        // hit by a bus
		{ ESurferClip::Robbed, .5f, ESurferClip::Robbed, .8f, 1.f, TEXT("Spark_Burst"), TEXT("Gold"), 1.4f },
		{ ESurferClip::Bonk, .35f, ESurferClip::Swatted, 1.5f, 1.3f, TEXT("Spark_Burst"), TEXT("Gold"), 1.2f },
		{ ESurferClip::SlushStuck, 1.5f, ESurferClip::Dropped, .5f, .7f, TEXT("Slush_Splat"), nullptr, 1.2f },
		{ ESurferClip::Scrubbed, 1.f, ESurferClip::Spun, 1.6f, 1.2f, TEXT("Foam_Pop"), nullptr, 1.4f },
		{ ESurferClip::Charged, .8f, ESurferClip::Charged, .6f, 1.3f, TEXT("Shock_Ball"), nullptr, 1.1f },
		{ ESurferClip::Dunked, 1.4f, ESurferClip::Dunked, .3f, .8f, TEXT("Water_Splash"), nullptr, 1.7f },
		{ ESurferClip::Shaken, 1.6f, ESurferClip::Spun, 1.f, 1.6f, TEXT("Slush_Splat"), TEXT("Snow"), 1.3f },
		{ ESurferClip::Hugged, 1.2f, ESurferClip::IcePop, .4f, .7f, TEXT("Slush_Splat"), TEXT("Ice"), 1.2f },
		{ ESurferClip::LickStuck, 2.2f, ESurferClip::LickFree, .7f, .8f, TEXT("Slush_Splat"), TEXT("Snow"), 1.f },
		{ ESurferClip::Charged, 1.f, ESurferClip::Charged, .7f, 1.5f, TEXT("Shock_Ball"), nullptr, 1.2f },
		{ ESurferClip::Copycat, .9f, ESurferClip::Swatted, 2.2f, 1.3f, TEXT("Foam_Pop"), nullptr, 1.3f },
		{ ESurferClip::LightWalk, .9f, ESurferClip::LightZap, .2f, .9f, TEXT("Shock_Ball"), nullptr, 1.3f },
		{ ESurferClip::FlumeRide, 1.f, ESurferClip::FlumeOut, 1.8f, 2.f, TEXT("Water_Splash"), nullptr, 1.7f },
		{ ESurferClip::Guilty, 1.5f, ESurferClip::Robbed, .7f, .9f, TEXT("Spark_Burst"), TEXT("Gold"), 1.4f },
		{ ESurferClip::Drift, 2.f, ESurferClip::DriftDown, .3f, .7f, TEXT("Water_Splash"), nullptr, 1.5f },
		{ ESurferClip::WhichWay, 1.1f, ESurferClip::Bonk, 1.5f, 1.2f, TEXT("Foam_Pop"), nullptr, 1.2f } };
}

/** Somebody has just been hit there, by this kind of tower. */
void ATideCrew::Feel(const Tide::Effect& E)
{
	// Two towers that melt together report the same as the big trick of a merged one, only longer.
	const bool bMerged = E.What == Tide::Cue::Merge && E.Total < .6f;
	if (E.Type < 0 || E.Type > (bMerged ? Tide::Merges - 1 : Tide::Kinds) || (!bMerged && E.What != Tide::Cue::Shot && E.What != Tide::Cue::Blast)) return;
	const int32 Kind = bMerged ? TideHitLocal::MergedFrom + E.Type : E.Type;
	const TideHitLocal::FFeel& F = TideHitLocal::Feels[Kind];
	// Whoever it has just beaten is gone from the match already, so this looks at who is in the picture.
	const float Reach = (E.What != Tide::Cue::Shot ? FMath::Max(E.Size, 30.f) : 20.f) * Unit;
	const FVector From = At(E.From), To = At(E.To);
	for (TPair<unsigned, FRiderShown>& Pair : Riders)
	{
		FRiderShown& R = Pair.Value;
		const FSurfer* S = SurferOf(R);
		if (!S || FMath::Abs(S->Pos.X - To.X) > Reach || FMath::Abs(S->Pos.Y - To.Y) > Reach) continue;
		R.By = Kind; R.ByAt = Clock;
		if (!bFlinch || S->Info->bBoss) continue;
		if (R.Push.SizeSquared() < 900.) R.Push = (S->Pos - From).GetSafeNormal2D() * (110. * Share());
		if (R.FlinchRest > 0.f && !bMerged) continue;
		R.Flinch = F.Seconds; R.FlinchRest = F.Seconds + .9f + .1f * (Pair.Key % 5); // or whoever stands in a jet of water never walks again
	}
}

/** What somebody does who was hit a moment ago. False when they walk on as usual. Lost is how much of their health has just gone, 0 to 1. */
bool ATideCrew::Flinches(const Tide::Unit& U, FRiderShown& R, FSurfer& S, float Dt)
{
	ACrowd& Crowd = *Round->Surfers;
	R.Flinch = FMath::Max(R.Flinch - Dt, 0.f); R.FlinchRest = FMath::Max(R.FlinchRest - Dt, 0.f);
	R.Push *= FMath::Exp(-7.f * Dt);
	S.Pos += R.Push;
	if (U.Hot > 0.f) S.HotUntil = Crowd.Now + .3;
	if (!U.Boss())
	{
		if (R.Flinch <= 0.f || U.Aloft()) return false;
		const ESurferClip Clip = TideHitLocal::Feels[FMath::Clamp(R.By, 0, TideHitLocal::MergedFrom + Tide::Merges - 1)].Flinch;
		if (!Crowd.Has(S, Clip) && !Crowd.Has(S, ESurferClip::Hit)) return false;
		Crowd.Play(S, Clip, 1.25f);
		return true;
	}
	// A boss takes a lot before it shows, and then it shows a lot.
	const float Lost = FMath::Max(R.Was - U.Health, 0.f) / FMath::Max(U.Max, 1.f);
	if (R.Was > 0.f) R.Taken += Lost;
	// Half of it gone: it stops, roars, and steams from then on. See DrawStates.
	if (const bool bHalf = U.Health < U.Max * .5f; bHalf != R.bFurious)
	{
		R.bFurious = bHalf;
		if (bHalf && R.Was > 0.f && bFlinch)
		{
			const FLinearColor Angry(1.f, .12f, .02f);
			AFxStrips::Play(this, FStrip("Shock_Ring", S.Pos + FVector(0, 0, 40.f), 1.3f).Tinted(Angry));
			AFxStrips::Play(this, FStrip("Shock_Ring", S.Pos + FVector(0, 0, 40.f), .8f).Tinted(Angry).Later(.15f));
			AFxStrips::Play(this, FStrip("Spark_Burst", S.Pos + FVector(0, 0, Crest(S, true) * .9f), 4.5f).Tinted(Angry));
			Round->Effects->Ring(S.Pos + FVector(0, 0, 30.f), 2200.f, Angry, .6f);
			R.Stagger = 1.f; R.StaggerRest = 4.f; R.Taken = 0.f;
			Rumble = FMath::Max(Rumble, .6f);
		}
	}
	if (bBossActs && U.Stage > R.Act && R.Act >= 0 && U.Under <= 0.f) ShowAct(U, S, U.Stage);
	R.Act = U.Stage;
	R.Was = U.Health;
	R.Taken *= FMath::Exp(-.9f * Dt);
	R.StaggerRest = FMath::Max(R.StaggerRest - Dt, 0.f); R.Stagger = FMath::Max(R.Stagger - Dt * 1.5f, 0.f);
	if (bFlinch && R.Taken > .035f && R.StaggerRest <= 0.f && !U.Plan && U.Under <= 0.f && !U.bHooked && Dt > 0.f)
	{
		R.Stagger = 1.f; R.StaggerRest = 4.f; R.Taken = 0.f;
		const FVector Chest = S.Pos + FVector(0, 0, Crest(S, true) * .7f);
		AFxStrips::Play(this, FStrip("Spark_Burst", Chest, 2.8f, "Gold"));
		AFxStrips::Play(this, FStrip("Foam_Pop", S.Pos, 1.8f));
		FTidePlay Star; Star.Piece = "Slap_Star"; Star.Clip = "Slap_Hit"; Star.Tall = 900.f; Star.From = Star.To = Chest + FVector(-300., 0., 100.); Star.Flight = 0.f; Star.Stay = .5f; Star.Yaw = 180.f;
		Plays.Add(MoveTemp(Star));
		Rumble = FMath::Max(Rumble, .4f);
	}
	if (R.Stagger <= 0.f) return false;
	// Shaken from side to side, leaning back.
	const float Rocks = R.Stagger * FMath::Sin(R.Stagger * 26.f);
	S.Pos += FRotator(0, S.Yaw + 90.f, 0).Vector() * (Rocks * 90.f);
	S.Tilt = Rocks * 9.f;
	if (!R.Move.IsNone()) return true; // it's in one of its own movements, see BossMove
	if (const ESurferClip Clip = Crowd.Has(S, ESurferClip::Hit) ? ESurferClip::Hit : ESurferClip::Dazed; Crowd.Has(S, Clip)) { Crowd.Play(S, Clip, 1.2f); return true; }
	return false;
}

/** Beaten: how they go depends on what got them. Dir is away from it. */
void ATideCrew::Flavour(FSurfer& S, const FRiderShown& R, const FVector2f& Dir, const FRandomStream& Luck)
{
	if (WipeStyle <= 0.f || S.Info->bBoss || R.By < 0 || Clock - R.ByAt > 1.2) return;
	const TideHitLocal::FFeel& F = TideHitLocal::Feels[FMath::Clamp(R.By, 0, TideHitLocal::MergedFrom + Tide::Merges - 1)];
	const float Far = FMath::Lerp(1.f, F.Far, WipeStyle), High = FMath::Lerp(1.f, F.High, WipeStyle);
	S.Kick = FVector(Dir.X * Luck.FRandRange(700.f, 1400.f) * Far + Luck.FRandRange(-250.f, 250.f), Dir.Y * Luck.FRandRange(700.f, 1400.f) * Far + Luck.FRandRange(-250.f, 250.f), Luck.FRandRange(850.f, 1250.f) * High);
	S.EndClip = F.End;
	if (GFrameCounter != Flavoured) { Flavoured = GFrameCounter; Flavours = 0; }
	if (!bPopsShow || ++Flavours > (Hush > .5f ? 1 : 5)) return; // a whole crowd at once needs no more
	FStrip Burst(F.Strip, S.Pos + FVector(0, 0, FCString::Strcmp(F.Strip, TEXT("Spark_Burst")) == 0 || FCString::Strcmp(F.Strip, TEXT("Shock_Ball")) == 0 ? 220.f : 20.f), F.Size, F.Paint ? FName(F.Paint) : FName(NAME_None));
	AFxStrips::Play(this, Burst.Lasting(.5f));
	if (R.By == Tide::Ice)
	{
		FTidePlay P; P.Piece = "IceBlock"; P.Clip = "Ice_Burst"; P.Tall = 430.f; P.From = P.To = S.Pos; P.Flight = 0.f; P.Stay = .65f; P.Yaw = S.Yaw;
		Plays.Add(MoveTemp(P));
	}
}
