// What a driver has learned, for everybody to see: each of the 54 talents is a thing of its own on, behind or above the car, out of the weapons and hats of a round.
#include "TideCrew.h"
#include "GiftShow.h"
#include "PassportGifts.h"
#include "TideBoard.h"
#include "TideTalents.h"

namespace TideTalentLocal
{
	/** Busy is what it does for a moment whenever the driver hits somebody. */
	struct FThing { const TCHAR *Piece, *Idle, *Busy; float Tall; };
	const FThing Things[Tide::Heroes][Tide::TalentTiers][Tide::TalentChoices] = {
		{ { { TEXT("HandbagBig"), TEXT("HandbagBig_Idle"), TEXT("HandbagBig_Held"), 420 }, { TEXT("Flowerpot"), TEXT("Still"), nullptr, 420 } },
			{ { TEXT("Flatmate_Boot"), TEXT("Flatmate_Walk"), TEXT("Flatmate_Pinch"), 430 }, { TEXT("HandbagSmall"), TEXT("HandbagSmall_Idle"), TEXT("HandbagSmall_Fly"), 400 } },
			{ { TEXT("Flatmate_Teapot"), TEXT("Flatmate_Walk"), TEXT("Flatmate_Pinch"), 430 }, { TEXT("Purse"), TEXT("Purse_Idle"), TEXT("Purse_Tug"), 420 } } },
		{ { { TEXT("Speakers"), TEXT("Speakers_Rest"), TEXT("Speakers_Beat"), 420 }, { TEXT("LunchHorn"), TEXT("Horn_Idle"), TEXT("Horn_Blow"), 400 } },
			{ { TEXT("SpeakerTower_A"), TEXT("Tower_A_Beat"), nullptr, 620 }, { TEXT("CongaDrum"), TEXT("Still"), nullptr, 430 } },
			{ { TEXT("DJBooth"), TEXT("DJBooth_Groove"), nullptr, 420 }, { TEXT("DiscoBall"), TEXT("Disco_Party"), nullptr, 420 } } },
		{ { { TEXT("Gull"), TEXT("Gull_Fly"), TEXT("Gull_Snatch"), 300 }, { TEXT("Fry"), TEXT("Fry_Spin"), nullptr, 380 } },
			{ { TEXT("Duck"), TEXT("Duck_March"), nullptr, 430 }, { TEXT("GooseMarshal"), TEXT("Marshal_Idle"), TEXT("Marshal_Clear"), 480 } },
			{ { TEXT("FryBox"), TEXT("FryBox_Guard"), TEXT("FryBox_Toss"), 450 }, { TEXT("TsunamiFlippers"), TEXT("Flippers_Wave"), nullptr, 400 } } },
		{ { { TEXT("BathTub"), TEXT("BathTub_Idle"), TEXT("BathTub_Fire"), 360 }, { TEXT("SmoothieJug"), TEXT("SmoothieJug_Fill"), TEXT("SmoothieJug_Pour"), 450 } },
			{ { TEXT("FoamDuck"), TEXT("FoamDuck_Boom"), nullptr, 420 }, { TEXT("StormCat"), TEXT("Storm_Chase"), TEXT("Storm_Pounce"), 430 } },
			{ { TEXT("Squirt_Fish"), TEXT("Fish_Idle"), TEXT("Fish_Fire"), 420 }, { TEXT("BathDuck"), TEXT("Duck_Float"), nullptr, 420 } } },
		{ { { TEXT("Crab"), TEXT("Crab_Run"), TEXT("Crab_Pinch"), 360 }, { TEXT("GrabArm"), TEXT("Juggle_Ready_L"), TEXT("Arm_Grab"), 450 } },
			{ { TEXT("RoundSaw"), TEXT("Round_Rest"), TEXT("Round_Cut"), 420 }, { TEXT("CrabTower"), TEXT("Tower_Idle"), nullptr, 480 } },
			{ { TEXT("CrabKing"), TEXT("King_Run"), TEXT("King_Pinch"), 420 }, { TEXT("CrabBomber"), TEXT("Bomber_Fly"), TEXT("Bomber_Drop"), 380 } } },
		{ { { TEXT("IceBlock"), TEXT("Ice_Shake"), nullptr, 420 }, { TEXT("SmoothieHat"), TEXT("SmoothieHat_Idle"), nullptr, 400 } },
			{ { TEXT("Fridge"), TEXT("Still"), nullptr, 560 }, { TEXT("Snowman_Cold"), TEXT("Snowman_Sniffle"), TEXT("Snowman_Sneeze"), 500 } },
			{ { TEXT("MintBox"), nullptr, nullptr, 380 }, { TEXT("Snowman_Host"), TEXT("Snowman_Sniffle"), TEXT("Snowman_Sneeze"), 480 } } },
		{ { { TEXT("RexBoots"), TEXT("Still"), nullptr, 400 }, { TEXT("WhaleSignal"), nullptr, nullptr, 480 } },
			{ { TEXT("AngryPalm"), TEXT("Palm_Grumble"), TEXT("Palm_Throw_L"), 560 }, { TEXT("Gull_XP"), TEXT("Gull_Fly"), TEXT("Gull_Dive"), 320 } },
			{ { TEXT("NightShift"), TEXT("NightShift_Rock"), TEXT("NightShift_Panic"), 430 }, { TEXT("CoffinBob"), TEXT("Bob_Ride"), nullptr, 420 } } },
		{ { { TEXT("UFO"), TEXT("UFO_Hover"), TEXT("UFO_Grab"), 360 }, { TEXT("Toolbox"), TEXT("Toolbox_Peek"), TEXT("Toolbox_Out"), 380 } },
			{ { TEXT("Melon"), TEXT("Still"), nullptr, 420 }, { TEXT("Bolt_1"), TEXT("Bolt_Crackle"), nullptr, 420 } },
			{ { TEXT("LeftBoot"), TEXT("Still"), nullptr, 420 }, { TEXT("Piano"), TEXT("Still"), nullptr, 460 } } },
		{ { { TEXT("Brigade_Bucket"), TEXT("Bucket_Fly"), nullptr, 380 }, { TEXT("MirrorAnt_L"), TEXT("MirrorAnt_L_Preen"), TEXT("MirrorAnt_L_Flash"), 450 } },
			{ { TEXT("Note_KickMe"), TEXT("Still"), nullptr, 420 }, { TEXT("Contract"), TEXT("Still"), nullptr, 400 } },
			{ { TEXT("Guide_Umbrella"), TEXT("Still"), nullptr, 560 }, { TEXT("GoldCrown"), TEXT("GC_Kick"), nullptr, 360 } } } };
}

ATideCrew::FTalentThing ATideCrew::TalentThing(int32 Driver, int32 Tier, int32 Choice)
{
	const TideTalentLocal::FThing& T = TideTalentLocal::Things[Driver][Tier][Choice];
	return { FName(T.Piece), T.Idle ? FName(T.Idle) : NAME_None, T.Busy ? FName(T.Busy) : NAME_None, T.Tall };
}

/** The first talent rides on the roof, the second hops along behind like a trailer, and the third floats above. */
void ATideCrew::DrawTalents(const Tide::Structure& S, FTowerShown& Shown)
{
	using namespace TideTalentLocal;
	const AActor* Ride = Shown.Car.Get();
	if (const FPassportGift* G = PassportGifts::Worn(EGift::Roof); G && Ride && !Ride->IsHidden() && S.Star >= 0 && !(FTideBoard::Live && FTideBoard::Live->IsTheirs(S)))
	{
		// Who rides along in the other modes rides along here. What the driver has learned floats above it.
		const float Act = AGiftShow::Busy(), Tall = G->Tall * AGiftShow::RoofSize * 1.35f * CarSize * FMath::Lerp(1.f, .73f, Down) * (1.f + .15f * FMath::Abs(FMath::Sin(Act * PI * 2.f)));
		const bool bActs = Act > 0.f && !G->Busy.IsNone();
		Plays.Put(G->Piece, Ride->GetActorLocation() + FVector(0, 0, 285. * CarSize / 3.f * FMath::Lerp(1.f, .73f, Down) + AGiftShow::RoofUp * CarSize), Shown.Yaw, Tall, bActs ? G->Busy : G->Idle, bActs ? 1.f - Act : float(Clock), &Shown.Gift);
	}
	if (TalentSize <= 0.f || !Ride || Ride->IsHidden() || S.Star < 0 || S.Star >= Tide::Heroes) return;
	const float T = float(Clock), Yaw = Shown.Yaw, Hit = Shown.Jump, Big = TalentSize * CarSize / 3.f * FMath::Lerp(1.f, .42f, Down);
	const FVector Up(0, 0, 1), Here = Ride->GetActorLocation(), Ahead = Ride->GetActorForwardVector();
	const bool bMoves = FMath::Abs(S.Pace) > 40.f;
	for (int32 Tier = 0; Tier < Tide::TalentTiers; ++Tier)
	{
		const int Took = S.Talent[Tier];
		if (Took < 0 || Took >= Tide::TalentChoices) continue;
		if (Shown.Work[Tier].Age >= 0.f) continue; // it is busy somewhere else right now, see TideTalentWork.cpp
		const FThing& Thing = Things[S.Star][Tier][Took];
		const float Hop = FMath::Abs(FMath::Sin(T * (bMoves ? 9.f : 2.2f) + Tier * 1.3f));
		FVector Where = Here; float Looks = Yaw, Tall = Thing.Tall * Big * (1.f + .25f * FMath::Sin(Hit * PI));
		if (Tier == 0) Where += Up * ((PassportGifts::Worn(EGift::Roof) ? 620. : 420.) * CarSize / 3.f * FMath::Lerp(1.f, .73f, Down) + 15. * Hop);
		else if (Tier == 1)
		{
			// It follows where the car has been.
			if (Shown.Tail.IsZero() || FVector::DistSquared2D(Shown.Tail, Here) > FMath::Square(4000.)) Shown.Tail = Here - Ahead * 800.;
			const double Rope = 760. * FMath::Lerp(1.f, .6f, Down);
			if (const FVector Gap = Shown.Tail - Here; Gap.Size2D() > Rope) Shown.Tail = Here + Gap.GetSafeNormal2D() * Rope;
			Shown.Tail.Z = Shown.Ground;
			Where = Shown.Tail + Up * (70. * Hop * Big);
			Looks = float((Here - Shown.Tail).Rotation().Yaw);
		}
		else
		{
			const float A = FMath::DegreesToRadians(T * 55.f);
			Where += FVector(FMath::Cos(A), FMath::Sin(A), 0) * (430. * Big) + Up * ((760. + 60. * FMath::Sin(T * 2.3f)) * Big);
		}
		const bool bBusy = Hit > 0.f && Thing.Busy;
		Plays.Put(Thing.Piece, Where, Looks, Tall, bBusy ? FName(Thing.Busy) : Thing.Idle ? FName(Thing.Idle) : NAME_None, bBusy ? (1.f - Hit) * .5f : T, &Shown.Carried[Tier]);
	}
}
