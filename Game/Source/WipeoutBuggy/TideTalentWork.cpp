// What a driver's talent does, the moment it does it. Whatever stands for the talent leaves the car for that: it is thrown at whoever it hits, slams down where the car has rammed
// somebody, or grows huge above the car with one of the two tricks. A talent that helps the towers around a parked car puts a small one of it above each tower it helps.
// Only for show: it watches the numbers of the match and changes none.
#include "TideCrew.h"
#include "FxField.h"
#include "FxStrips.h"
#include "RoundGame.h"
#include "TideSound.h"
#include "TideTalents.h"
#include "TowerActor.h"

namespace TideTalentWorkLocal
{
	const FVector Up(0, 0, 1);
	constexpr float South = 180.f; // where the camera is
	/** When a talent works. Shot is every so many shots, Clock its own clock being wound up, and First and Second the two tricks. */
	enum class EWhen : uint8 { Shot, Ram, Clock, Crate, First, Second, Either, Role, Parked };
	enum class EHow : uint8 { Throw, Slam, Huge, Help };
	struct FWork { EWhen When; EHow How; int32 Every = 1; /** For things that stretch far beyond their own box. */ float Size = 1.f; };
	constexpr FWork Trick1{ EWhen::First, EHow::Huge }, Trick2{ EWhen::Second, EHow::Huge }, Rams{ EWhen::Ram, EHow::Slam }, Helps{ EWhen::Parked, EHow::Help }, Crates{ EWhen::Crate, EHow::Slam };
	constexpr FWork Shots(int32 Every = 1) { return { EWhen::Shot, EHow::Throw, Every }; }
	/** In the order of Tide::Talents. */
	const FWork Works[Tide::Heroes][Tide::TalentTiers][Tide::TalentChoices] = {
		{ { { EWhen::Clock, EHow::Slam }, Helps }, { Shots(4), Shots() }, { Trick1, Trick2 } },
		{ { Crates, Helps }, { Shots(), Rams }, { Trick1, Trick2 } },
		{ { { EWhen::Crate, EHow::Throw }, Rams }, { Shots(), Shots() }, { Trick1, Trick2 } },
		{ { { EWhen::Clock, EHow::Slam }, Helps }, { Shots(2), Shots() }, { Trick1, Trick2 } },
		{ { Rams, { EWhen::Shot, EHow::Throw, 4, .5f } }, { Shots(6), Shots() }, { Trick1, Trick2 } },
		{ { Rams, Helps }, { Shots(3), Shots() }, { Trick1, Trick2 } },
		{ { Rams, Helps }, { Shots(3), Shots() }, { Trick1, Trick2 } },
		{ { { EWhen::Clock, EHow::Slam }, Helps }, { Shots(), Shots() }, { Trick1, Trick2 } },
		{ { Crates, Helps }, { Shots(5), Rams }, { { EWhen::Either, EHow::Huge }, { EWhen::Role, EHow::Huge } } } };
	/** In seconds: the way there, how long it stays, and how soon the same one comes again. */
	constexpr float Flies = .34f, Stays = .75f, Grows = .3f, Hangs = .75f, Rests = 1.3f;
}

void ATideCrew::WorkTalents(const Tide::Structure& S, FTowerShown& Shown, float Dt)
{
	using namespace TideTalentWorkLocal;
	const AActor* Ride = Shown.Car.Get();
	FTalentsSeen Seen{ S.Shots, S.Role, Match->Book.Crates, S.TalentClock, S.Ready, S.Again };
	const FTalentsSeen Was = Shown.Talents;
	Shown.Talents = Seen;
	if (!bTalentWork || !Ride || Ride->IsHidden() || S.Star < 0 || S.Star >= Tide::Heroes || TalentSize <= 0.f || Was.Role == -2)
	{
		for (FTalentWork& W : Shown.Work) W = FTalentWork();
		return;
	}
	const float Big = TalentSize * CarSize / 3.f * FMath::Lerp(1.f, .42f, Down);
	const FVector Here = Ride->GetActorLocation(), Road(Here.X, Here.Y, Shown.Ground);
	const FLinearColor Own = HeroColorOf(S.Star);
	const bool bParked = FMath::Abs(S.Pace) < 60.f && !S.bPacked;
	bool bRammed = false;
	FVector Fetched = Road;
	for (const Tide::Effect& E : Match->Effects)
	{
		if (Tide::Distance(E.From, S.Pos) > 60.f) continue;
		bRammed |= E.What == Tide::Cue::Ram;
		if (E.What == Tide::Cue::Shot && Seen.Crates > Was.Crates) Fetched = At(E.To);
	}
	for (int32 Tier = 0; Tier < Tide::TalentTiers; ++Tier)
	{
		FTalentWork& W = Shown.Work[Tier];
		const int32 Took = S.Talent[Tier];
		if (Took < 0 || Took >= Tide::TalentChoices) { W = FTalentWork(); continue; }
		const FWork& Does = Works[S.Star][Tier][Took];
		const FTalentThing Thing = TalentThing(S.Star, Tier, Took);
		if (Does.How == EHow::Help)
		{
			// One above every tower it helps, for as long as the car stands there.
			W.Share = FMath::Clamp(W.Share + (bParked ? Dt * 4.f : Dt * -6.f), 0.f, 1.f);
			if (W.Share <= 0.f) continue;
			bool bNew = W.Share <= Dt * 4.f && bParked; // heard once, with the first tower
			const float Pop = FMath::InterpEaseOut(0.f, 1.f, W.Share, 2.f);
			for (const Tide::Structure& F : Match->Towers)
			{
				if (F.Star >= 0 || F.bPacked || !Helped(S, F)) continue;
				const FTowerShown* Tower = Towers.Find(F.Id);
				const ATowerActor* T = Tower ? Tower->Actor.Get() : nullptr;
				if (!T) continue;
				const FVector Foot = At(F.Pos) + Tower->Aside;
				const double Top = FMath::Clamp(T->VisibleTopZ(), Foot.Z + 800., Foot.Z + 3600.);
				Round->Effects->Disc(FVector(Foot.X, Foot.Y, Foot.Z + 30.), 640.f * TowerSize * Pop, Own, .5f);
				const float Beat = float(Clock) * 2.4f + float(F.Id);
				if (bNew) { bNew = false; FTideSound::Works(FTideSound::EWork::Help); }
				Plays.PutIn(Thing.Piece, FVector(Foot.X, Foot.Y, Top + (330. + 50. * FMath::Sin(Beat)) * Big), South + 14.f * FMath::Sin(Beat * .5f), Thing.Tall * 1.3f * Big * Pop, Thing.Idle, float(Clock));
			}
			continue;
		}
		W.Wait -= Dt;
		bool bNow = false;
		switch (Does.When)
		{
		case EWhen::Shot: bNow = Seen.Shots > Was.Shots && Seen.Shots / Does.Every > Was.Shots / Does.Every; break;
		case EWhen::Ram: bNow = bRammed; break;
		case EWhen::Clock: bNow = Seen.Clock > Was.Clock + .1f; break;
		case EWhen::Crate: bNow = Seen.Crates > Was.Crates; break;
		case EWhen::First: bNow = Seen.Ready > Was.Ready + 1.f; break;
		case EWhen::Second: bNow = Seen.Again > Was.Again + 1.f; break;
		case EWhen::Either: bNow = Seen.Ready > Was.Ready + 1.f || Seen.Again > Was.Again + 1.f; break;
		case EWhen::Role: bNow = Seen.Role != Was.Role; break;
		default: break;
		}
		const bool bHuge = Does.How == EHow::Huge, bThrown = Does.How == EHow::Throw;
		// Somebody who fires like mad doesn't throw it with every shot, or it would never be on the car.
		if (bNow && W.Age < 0.f && (W.Wait <= 0.f || bHuge))
		{
			W = FTalentWork();
			W.Age = 0.f; W.Wait = Rests; W.Spot = S.Pos;
			W.From = Here + Up * (420. * Big);
			W.To = bThrown && Does.When == EWhen::Crate ? Fetched : Road + Ride->GetActorForwardVector().GetSafeNormal2D() * (bHuge ? 0. : FMath::Lerp(420., 1700., double(Down)) * Big);
			if (bThrown && Does.When == EWhen::Shot)
			{
				// At whoever a driver has hit last.
				double Last = -1.e9;
				for (TPair<unsigned, FRiderShown>& Pair : Riders)
					if (Pair.Value.By == Tide::Kinds && Pair.Value.ByAt > Last) if (const FSurfer* Hit = SurferOf(Pair.Value)) { Last = Pair.Value.ByAt; W.Whom = Pair.Key; W.To = Hit->Pos; }
				if (Clock - Last > .6) W.Age = -1.f; // nobody there any more
			}
		}
		if (W.Age < 0.f) continue;
		// Something that slams down is heard when it lands.
		if (W.Age == 0.f && (bHuge || bThrown || Does.When == EWhen::Crate)) FTideSound::Works(bHuge ? FTideSound::EWork::Grow : Does.When != EWhen::Crate ? FTideSound::EWork::Throw : S.Star == 8 ? FTideSound::EWork::Pays : FTideSound::EWork::Crate);
		// The driver's own color, like the ring under the car: a ray from the car when it leaves, and a disc where it lands.
		if (W.Age == 0.f && !bHuge) { FTideRay Ray; Ray.From = Here + Up * (200. * Big); Ray.To = W.To + Up * 150.; Ray.Color = Own; Ray.Lasts = Flies; Ray.Width = 130.f * Big; Plays.Add(Ray); }
		W.Age += Dt;
		W.Glow = FMath::Max(W.Glow - Dt / Stays, 0.f);
		TalentsLanded += W.Glow > .6f;
		if (!W.bLanded && W.Whom) for (const Tide::Unit& U : Match->Pack) if (U.Id == W.Whom) W.Spot = U.Pos;
		// Nobody has to ask who did that. At the wheel it's clear anyway.
		if (Down < .5f && Hush < .5f) TalentFaces.Add({ W.Spot, S.Star, FMath::Min(W.Age / ((bHuge ? Grows + Hangs : Flies) + Stays), 1.f), Own });
		if (W.Glow > 0.f) Round->Effects->Disc(W.To + Up * 24., (bHuge ? 900.f : 520.f) * Big, Own, .75f * FMath::Sqrt(W.Glow) * (1.f - .6f * Hush));
		const float There = bHuge ? Grows + Hangs : Flies, Over = There + Stays;
		if (W.Age >= Over) { W.Age = -1.f; continue; }
		if (W.Age < There) if (FRiderShown* R = W.Whom ? Riders.Find(W.Whom) : nullptr) if (const FSurfer* Whom = SurferOf(*R)) W.To = Whom->Pos;
		if (bHuge) { W.From = Here + Up * (900. * Big); W.To = Road; }
		const float Full = Thing.Tall * Does.Size * Big * (bHuge ? FMath::Lerp(2.6f, 1.4f, Down) : FMath::Lerp(2.1f, 3.2f, Down)); // whoever drives still has to see the road
		if (!W.bLanded && W.Age >= There)
		{
			W.bLanded = true;
			if (!bHuge && !bThrown && Does.When != EWhen::Crate) FTideSound::Works(FTideSound::EWork::Slam);
			W.Glow = 1.f;
			AFxStrips::Play(this, FStrip("Shock_Ring", W.To + Up * 40., (bHuge ? 1.5f : .7f) * Big).Tinted(Own));
			Round->Effects->Ring(W.To + Up * 40., (bHuge ? 2200.f : 800.f) * Big, Own, .45f);
			Round->Effects->Burst(W.To + Up * 120., bHuge ? 22 : 8, (bHuge ? 1700.f : 900.f) * Big, Own, FLinearColor(1.f, .9f, .6f), .5f);
			if (bHuge) Rumble = FMath::Max(Rumble, .3f);
		}
		FVector Where; FVector Stretch = FVector::OneVector; float Tall = Full, Spin = 0.f;
		if (W.bLanded)
		{
			// It squashes where it lands, and is gone again.
			const float A = W.Age - There, Squash = FMath::Exp(-A * 9.f) * FMath::Cos(A * 24.f);
			Stretch = FVector(1.f + .35f * Squash, 1.f + .35f * Squash, 1.f - .4f * Squash);
			Tall *= 1.f - FMath::Square(FMath::Clamp((A - Stays * .6f) / (Stays * .4f), 0.f, 1.f));
			Where = W.To;
		}
		else if (bHuge)
		{
			const float A = FMath::Clamp(W.Age / Grows, 0.f, 1.f), Falls = FMath::Square(FMath::Clamp((W.Age - There + .16f) / .16f, 0.f, 1.f));
			Tall *= FMath::Lerp(.35f, 1.f, FMath::InterpEaseOut(0.f, 1.f, A, 3.f));
			Where = FMath::Lerp(W.From, W.To, Falls);
			Spin = 360.f * (1.f - FMath::Square(1.f - A));
		}
		else
		{
			const float A = W.Age / Flies;
			Tall *= FMath::Lerp(.6f, 1.f, A);
			Where = FMath::Lerp(W.From, W.To, A) + Up * (4. * A * (1. - A) * (bThrown ? 750. : 900.) * Big);
			Spin = 360.f * A;
		}
		if (Tall < 1.f) continue;
		const bool bBusy = !Thing.Busy.IsNone() && (bHuge || W.bLanded);
		Plays.Put(Thing.Piece, Where, South + Spin, Tall, bBusy ? Thing.Busy : Thing.Idle, bBusy ? FMath::Fmod(W.Age, .9f) : float(Clock), nullptr, Stretch);
	}
}

/** The same towers Match::TalentSupport and Match::TalentHurt help while the car is parked. */
bool ATideCrew::Helped(const Tide::Structure& Driver, const Tide::Structure& Tower) const
{
	const float Far = Tide::Distance(Driver.Pos, Tower.Pos);
	switch (Driver.Star)
	{
	case 0: return Far <= FMath::Max(Driver.Reach(), Tide::PitReach);
	case 1: return Far <= Driver.Reach();
	case 8:
		// Kevin only helps the closest one.
		if (Far > Tide::PitReach) return false;
		for (const Tide::Structure& F : Match->Towers) if (F.Star < 0 && F.Id != Tower.Id && Tide::Distance(Driver.Pos, F.Pos) < Far) return false;
		return true;
	default: return Far <= Tide::PitReach;
	}
}
