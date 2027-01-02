// What level 6 and 12 look like on a driver's car, and what a boss looks like each time another quarter of its health is gone.
#include "TideCrew.h"
#include "FxField.h"
#include "FxStrips.h"
#include "RoundGame.h"
#include "TideMarks.h"

namespace TideRankLocal
{
	const FVector Up(0, 0, 1);
	const FLinearColor Gold(1.f, .72f, .12f), Angry(1.f, .1f, .015f);
}

void ATideCrew::DrawRank(const Tide::Structure& S, FTowerShown& Shown, float Dt)
{
	using namespace TideRankLocal;
	const AActor* Ride = Shown.Car.Get();
	if (!Ride || Ride->IsHidden()) return;
	const float Size = CarSize * FMath::Lerp(1.f, .73f, Down), Now = float(Clock);
	const FLinearColor Own = HeroColorOf(S.Star);
	const FVector Here = Ride->GetActorLocation(), Beneath(Here.X, Here.Y, Shown.Ground);
	if (Shown.Level >= 0 && S.Level > Shown.Level)
	{
		// The sixth and the twelfth are parties, the others a flash.
		const bool bBig = S.Level == 6 || S.Level == Tide::TopLevel;
		const FLinearColor C = S.Level == Tide::TopLevel ? Gold : Own;
		Shown.Pop = 1.f;
		AFxStrips::Play(this, FStrip("Shock_Ring", Beneath + Up * 40., bBig ? 1.1f : .6f).Tinted(C));
		if (bBig)
		{
			Round->Effects->Confetti(Here + Up * 700., 50);
			Beacons.Add({ Beneath, 0.f, 1.6f, 700.f, C });
			Rumble = FMath::Max(Rumble, .3f);
		}
	}
	Shown.Level = S.Level;
	Shown.Pop = FMath::Max(Shown.Pop - Dt * 1.6f, 0.f);
	if (!bRanks || S.Level < 6) return;
	Marks.Rank(Beneath, S.Level, Own, Now, Size, FMath::Sin(Shown.Pop * PI));
	if (S.Level < Tide::TopLevel || Down > .5f) return;
	// The best there is: a crown, and gold dust behind.
	Marks.Crown(Here + Up * ((S.Talent[0] >= 0 ? 190. : 120.) * Size + 30. * FMath::Sin(Now * 2.2f)), 70.f * Size, Now * 50.f, .85f, Own);
	if (FMath::Abs(S.Pace) > 30.f && FMath::FloorToInt(Now * 9.f) != FMath::FloorToInt((Now - Dt) * 9.f))
		AFxStrips::Play(this, FStrip("Twinkle", Here - Ride->GetActorForwardVector() * (160. * Size) + Up * FMath::FRandRange(40., 260.), 2.4f).Tinted(Gold));
}

/** A quarter gone: it bursts loose, and pieces fly. Half of it gone is when it gets furious, see Flinches, and with the last quarter it burns, see DrawStates. */
void ATideCrew::ShowAct(const Tide::Unit& U, const FSurfer& S, int32 Act)
{
	using namespace TideRankLocal;
	const float High = Crest(S, true);
	const FLinearColor C = U.Titan ? Gold : Act >= 3 ? Angry : FLinearColor(1.f, .5f, .08f);
	const FVector Chest = S.Pos + Up * (High * .55f);
	AFxStrips::Play(this, FStrip("Boom", Chest, 1.1f + .25f * Act));
	AFxStrips::Play(this, FStrip("Shock_Ring", S.Pos + Up * 40., 1.f + .25f * Act).Tinted(C));
	Round->Effects->Ring(S.Pos + Up * 40., 1400.f + 400.f * Act, C, .6f);
	Round->Effects->Burst(Chest, 14 + 8 * Act, 1500.f, C, FLinearColor(1.f, .9f, .6f), .6f);
	// Its helpers come from behind it, so the way they come is where the dust is.
	for (int32 i = 0; i < 6 + 2 * Act; ++i)
	{
		const float A = i * 2.4f;
		AFxStrips::Play(this, FStrip("Smoke_Puff", S.Pos + FVector(FMath::Cos(A), FMath::Sin(A), .15) * (High * .5f), 1.6f, "DarkSmoke").Moving(FVector(FMath::Cos(A), FMath::Sin(A), .3) * 500.).Later(.02f * i));
	}
	Rumble = FMath::Max(Rumble, .3f + .12f * Act);
}
