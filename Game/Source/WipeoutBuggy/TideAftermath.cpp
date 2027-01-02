// What a hit leaves on a surfer for a moment, so one look at them tells which tower it was: coconut shells on the head, a crab on the nose, red-hot ears. Only for show, the match knows nothing about it.
#include "TideCrew.h"
#include "Crowd.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TideMarks.h"

namespace TideAftermathLocal
{
	struct FLeft
	{
		/** A piece of props.json. */
		const TCHAR *Piece, *Clip;
		/** How long its longest side is, as a share of how tall they are, and where its middle is: 0 is the ground and 1 the middle of the head. */
		float Long, At;
		/** Blue with cold, or smoking. */
		bool bCold = false, bSmokes = false;
	};
	/** In the order of Tide::Kind, then the drivers. */
	const FLeft Left[Tide::Kinds + 1] = {
		{ TEXT("Drops"), TEXT("Still"), 1.1f, .6f },
		{ TEXT("IceBlock"), TEXT("Ice_Grow"), 1.f, .3f, true },     // ice up to the knees
		{ TEXT("DizzyWind"), TEXT("Wind_Blow"), 1.35f, .5f },               // a wind of their own
		{ TEXT("Bolt_1"), TEXT("Bolt_Crackle"), .38f, .5f },
		{ TEXT("Movie_Tub"), TEXT("Tub_Wait"), .7f, 1.15f },                // a tub of popcorn on the head
		{ TEXT("Bubble"), TEXT("Bubble_Float"), .95f, .9f },          // the head in a bubble
		{ TEXT("Coconut_Halves"), TEXT("Still"), .9f, 1.1f },               // that was a coconut
		{ TEXT("Flame_Orange"), TEXT("Flame_Dance"), .75f, 1.25f, false, true }, // hair on fire
		{ nullptr, nullptr, .36f, .95f },                                    // a lifebuoy around the neck, which FTideMarks draws
		{ TEXT("HotEar"), TEXT("HotEar_Idle"), .8f, .95f },                 // red-hot ears, one on each side
		{ TEXT("Urchin_Small"), TEXT("Urchin_Sleep"), .7f, 1.25f },         // one came along
		{ TEXT("Crab"), TEXT("Crab_Pinch"), .8f, 1.2f },                    // one that won't let go
		{ TEXT("Shirt_Shrunk"), TEXT("Still"), .8f, .6f },
		{ TEXT("Find_Sign"), TEXT("Point"), 1.1f, 1.3f },                     // took the sign along
		{ TEXT("Teeth"), TEXT("Teeth_Chatter"), .85f, 1.15f },
		{ TEXT("Slap_Star"), TEXT("Slap_Hit"), .7f, .95f } };
	/** Once a surfer shows one of them it stays at least this long, or whoever three towers hit at once would flicker. */
	constexpr float AtLeast = .8f;
}

void ATideCrew::NeedAftermath()
{
	for (const auto& L : TideAftermathLocal::Left) if (L.Piece) Plays.Props.Need(L.Piece);
}

void ATideCrew::Aftermath(FRiderShown& R, FSurfer& S, float Dt)
{
	using namespace TideAftermathLocal;
	const bool bHit = bAftermath && R.By >= 0 && Clock - R.ByAt < AftermathSeconds;
	// A merged tower leaves what the first of its two would have left.
	const int32 Of = R.By > Tide::Kinds ? int32(Tide::Recipes[FMath::Min(R.By - Tide::Kinds - 1, Tide::Merges - 1)].A) : R.By;
	R.LeftFor += Dt;
	if (bHit && Of != R.Left && (R.LeftShare <= 0.f || R.LeftFor > AtLeast)) { R.Left = Of; R.LeftFor = 0.f; R.LeftShare = FMath::Min(R.LeftShare, .3f); }
	R.LeftShare = FMath::Clamp(R.LeftShare + (bHit || R.LeftFor < AtLeast ? Dt * 9.f : Dt * -5.f), 0.f, 1.f);
	if (!bAftermath) R.LeftShare = 0.f;
	if (R.LeftShare <= 0.f || R.Left < 0) return;
	const double Now = Round->Surfers->Now;
	if (Left[R.Left].bCold && Now >= S.SlowUntil) { S.SlowUntil = Now + .2; S.Slow = 0.f; }
}

void ATideCrew::DrawAftermath(float Dt)
{
	using namespace TideAftermathLocal;
	if (!bAftermath) return;
	AFxField& Fx = *Round->Effects;
	const float Now = float(Clock);
	int32 Smokes = 0, Many = 0;
	for (const TPair<unsigned, FRiderShown>& Pair : Riders) Many += Pair.Value.LeftShare > 0.f;
	const float Crowded = FMath::GetMappedRangeValueClamped(FVector2f(20.f, 80.f), FVector2f(1.f, .72f), float(Many)); // a packed road stays readable
	for (const Tide::Unit& U : Match->Pack)
	{
		FRiderShown* R = Riders.Find(U.Id);
		if (!R || R->LeftShare <= 0.f || R->Left < 0 || U.Under > 0.f || U.Boss()) continue;
		const FSurfer* S = SurferOf(*R);
		if (!S) continue;
		const FLeft& L = Left[R->Left];
		const bool bIce = R->Left == Tide::Ice;
		if (bIce && U.Held > 0.f && U.Iced > 0) continue; // all of them is in ice already
		// It pops out a little too big and settles.
		const float In = R->LeftShare, Big = (In + .35f * FMath::Sin(In * PI)) * AftermathSize * Crowded, Tall = Crest(*S, false);
		const FVector Up(0, 0, 1), Side = FRotator(0, S->Yaw + 90.f, 0).Vector();
		const FLinearColor Color = FTideMarks::Glow(R->Left < Tide::Kinds ? FTideMarks::Towers[R->Left] : FLinearColor(1.f, .75f, .1f));
		if (!U.Aloft()) Fx.Disc(S->Pos + Up * 16., Tall * .55f * In * Crowded, Color, .5f * Crowded);
		const float Time = Now + (U.Id % 13) * .21f, Faces = R->Left == Tide::Fan || R->Left == Tide::Cannon ? Now * 260.f : R->Left == Tide::Zap || R->Left == Tide::Kinds ? 180.f : S->Yaw;
		// Where the head is right now, even if they're lying on their back.
		FTransform Hat;
		const FVector Head = Round->Surfers->Hat(*S, Hat) ? S->Pos + FRotator(0, S->Yaw - 90.f, 0).RotateVector(Hat.GetLocation() * S->Size) : S->Pos + Up * (Tall * .8f);
		const FVector Where = L.At > 1.f ? Head + Up * (Tall * .8f * (L.At - 1.f)) : FMath::Lerp(S->Pos, Head, double(L.At));
		if (!L.Piece) Marks.Buoy(Where - Up * (Tall * L.Long * Big), Tall * L.Long * Big / 230.f, S->Yaw + Now * 120.f, -78.f);
		else if (R->Left == Tide::Volume) for (const float Way : { -1.f, 1.f }) Plays.PutIn(L.Piece, Where + Side * (Way * Tall * .3f), S->Yaw + 90.f * Way, Tall * L.Long * Big, L.Clip, Time);
		else Plays.PutIn(L.Piece, Where, Faces, Tall * L.Long * Big, L.Clip, R->Left == Tide::Kinds ? .14f : bIce ? .4f : Time);
		if (L.bSmokes && Smokes < 12 && FMath::FloorToInt(Time * 5.f) != FMath::FloorToInt((Time - Dt) * 5.f))
		{
			++Smokes;
			Fx.Puff(Where + Up * (Tall * .5f), Tall * .16f, FLinearColor(.05f, .045f, .05f), .6f, .7f, 0.f, Up * 400.);
		}
	}
}
