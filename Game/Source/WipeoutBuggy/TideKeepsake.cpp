// The first two steps of a path change little about the big model of some towers, and from up there the two paths look the same. Those get one thing of the path's own on their stage: left for the first path, right for the second.
#include "TideCrew.h"
#include "TideMarks.h"

namespace TideKeepsakeLocal
{
	/** A piece of props.json, how high it is in cm, and how many of them stand there. */
	struct FKeepsake { const TCHAR *Piece = nullptr, *Clip = nullptr; float Tall = 450.f; int32 Many = 1; float Turn = 0.f; /* the moment of its clip it stays in, or -1 */ float Holds = -1.f; };
	struct FPair { int32 Type; FKeepsake Of[2]; };
	const FPair Pairs[] = {
		{ Tide::Crab, { { TEXT("Sublet_Sign"), TEXT("Still"), 820.f }, { TEXT("LeftBoot"), TEXT("Still"), 640.f, 1, 60.f } } }, // property, always moving
		{ Tide::Guard, { { TEXT("GuardMuscle"), TEXT("Flex"), 620.f }, {} } }, // muscle beach; the ring of the second path is drawn by FTideMarks
		{ Tide::Urchin, { { TEXT("Urchin_Yellow"), TEXT(""), 330.f, 3 }, { TEXT("Urchin_Sister"), TEXT("Sister_Idle"), 620.f } } }, // a bigger class, a big sister
		{ Tide::Shirt, { { TEXT("Shirt_Roll"), TEXT("Still"), 260.f, 3 }, { TEXT("GoldCrown"), TEXT("GC_Kick"), 340.f, 1, 0.f, 0.f } } }, // a bigger squad, a star signing
		{ Tide::Signpost, { { TEXT("Flamingo"), TEXT("Flamingo_Idle"), 560.f }, { TEXT("Bus"), TEXT("Drive"), 380.f, 1, 60.f } } }, // something to look at on the scenic route, the rush hour
		{ Tide::Whirlpool, { { TEXT("BathDuck"), TEXT(""), 420.f }, { TEXT("OldBathtub"), TEXT("Still"), 380.f, 1, 40.f } } },
		{ Tide::Ramp, { { TEXT("Score_7"), TEXT("Score_Pop"), 520.f, 1, 0.f, .6f }, { TEXT("Pin"), TEXT("Pin_Wobble"), 420.f, 3, 0.f, 0.f } } }, // judges for the stunts, pins for the bowling
		{ Tide::Volume, { { TEXT("SpeakerTower_A"), TEXT("Tower_A_Beat"), 620.f }, { TEXT("MusicBlender"), TEXT(""), 680.f } } } }; // louder, and a mixtape
}

/** They come from the disk ahead of time, so the first upgrade shows at once. */
void ATideCrew::NeedKeepsakes()
{
	if (bKeepsakesAsked) return;
	bKeepsakesAsked = true;
	NeedAftermath();
	for (const auto& Pair : TideKeepsakeLocal::Pairs) for (const auto& K : Pair.Of) if (K.Piece) Plays.Props.Need(K.Piece);
	// What only the big tricks, the merged towers and the heroes' throws show. Hardly anybody needs these in the first waves.
	static const TCHAR* const Tricks[] = { TEXT("Guard"), TEXT("GuardCap"), TEXT("GuardHunk"), TEXT("Octopus"), TEXT("Loan_Shark"), TEXT("Snowman_Host"), TEXT("StormCat"), TEXT("StrikeBall"),
		TEXT("CrabKing"), TEXT("BouncyWhale"), TEXT("BeachBall"), TEXT("BeatRing"), TEXT("MegaBass"), TEXT("DiscoBall"), TEXT("DiscoStar"), TEXT("SpeakerTower_B"), TEXT("Kart_TowerBreaker"),
		TEXT("Fridge"), TEXT("Bus_Double"), TEXT("Brigade_Bucket"), TEXT("Sweeper"), TEXT("KrakenArm"), TEXT("FrostCloud"), TEXT("Sharknado"), TEXT("Drain"), TEXT("KingsWave"),
		TEXT("Gull"), TEXT("Bubble"), TEXT("Coconut_Bomb"), TEXT("Shot_BigPhony"), TEXT("Shot_BrainFreeze") };
	Plays.Ahead(Tricks);
}

void ATideCrew::DrawKeepsakes(const Tide::Structure& S, const FVector& Foot, float Pop)
{
	using namespace TideKeepsakeLocal;
	if (!bKeepsakes || S.Merge >= 0 || S.bLegend || S.bPacked || Down > .5f) return; // from the third step on the tower itself shows it
	const FPair* Pair = Algo::FindBy(Pairs, S.Type, &FPair::Type);
	if (!Pair) return;
	for (int32 Side = 0; Side < 2; ++Side)
	{
		const int32 Step = Side ? S.B : S.A;
		if (Step < 1 || Step > 2) continue;
		const FKeepsake& K = Pair->Of[Side];
		// It hops up when it's new, and the second step makes it bigger.
		const float Out = Side ? 1.f : -1.f, Room = FTideMarks::Room(), Big = (Step > 1 ? 1.55f : 1.3f) * Room * (1.f + .35f * Pop);
		const FVector Here = Foot + FVector(-270.f * Room, Out * 530.f * Room, FTideMarks::Height() + 160.f * Pop);
		if (!K.Piece) { Marks.Buoy(Here, Big, Out * 14.f); continue; }
		const float Apart = K.Tall * .8f * Big;
		for (int32 i = 0; i < K.Many; ++i)
		{
			// Two in front and one behind, or just one.
			const FVector Beside = K.Many < 2 ? FVector::ZeroVector : i < 2 ? FVector(-Apart * .3f, (i - .5f) * Apart, 0) : FVector(Apart * .5f, 0, 0);
			Plays.Put(K.Piece, Here + Beside, 180.f - Out * K.Turn, K.Tall * Big, K.Clip, K.Holds >= 0.f ? K.Holds : float(Clock) + i * .4f);
		}
	}
}
