#pragma once

#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GuestQueue.h"
#include "MapTables.h"
#include "MapTrick.h"
#include "PropArt.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "ViewCull.h"

/**
 * Who else is on board the cruise ship, only to look at: a string quartet on its lifeboat in the pool, the queue for the buffet, two who sweep the deck in front of the ice cube,
 * the ice cube's cocktail umbrella, the counter on the funnel, and the loudspeaker. Nobody here attacks, blocks the way or counts for anything.
 * The models are in art/map-ship/pieces/company. Without them there's nobody, because plain shapes wouldn't tell the joke.
 */
class FShipCompany : public FMapTrick
{
public:
	/** The counter on the funnel turns over, from 0 to 0. */
	void FlipCounter() { Flap = 0.f; }
	/** The loudspeaker's next line. */
	void SpeakNow()
	{
		static const TCHAR* const Lines[][2] = {
			{ TEXT("TONIGHT'S FILM IS ABOUT A SHIP"), TEXT("We can't say how it ends") },
			{ TEXT("THE POOL IS CLOSED"), TEXT("It is too wet") },
			{ TEXT("THIS IS NOT A LEAN"), TEXT("The sea is crooked") },
			{ TEXT("LIFEBOAT DRILL AT NOON"), TEXT("Bring your own lifeboat") },
			{ TEXT("THE BUFFET IS OPEN"), TEXT("The queue began in 1987") } };
		const int32 i = Said++ % UE_ARRAY_COUNT(Lines);
		Speak(Lines[i][0], Lines[i][1]);
	}
	/** How often the ship has said sorry. */
	int32 Sorries = 0;
	/** The horn, and the ship says sorry for its captain. */
	void SaySorry() { ++Sorries; Round().Noise2D("LunchHorn"); Speak(TEXT("WE APOLOGISE FOR THE CAPTAIN"), TEXT("He was not our captain")); }
	int32 GuestsShown() const { return Shown; }
	bool SteppedAside() const { return Aside.ContainsByPredicate([](const FGuest& G) { return G.Off.SizeSquared() > 100. * 100.; }); }
	FVector BandAt() const { return FVector(Band.X, Band.Y, BandHigh); }
	FVector QueueAt() const { return OnGround(Slot(3.f)); }

protected:
	// Cache each table row, keeping F1 edits live without searching it every frame.
	inline static const FMapValue FallTime{ TEXT("Ship"), TEXT("CubeFall") }, ShowBand{ TEXT("Ship"), TEXT("Quartet") },
		ShowUmbrella{ TEXT("Ship"), TEXT("Umbrella") }, ShowSweepers{ TEXT("Ship"), TEXT("Sweepers") },
		QueueSize{ TEXT("Ship"), TEXT("Queue") }, SpeakerDelay{ TEXT("Ship"), TEXT("Speaker") };

	void KeepCompany(FMapKeep& K)
	{
		K(TEXT("band"), Band); K(TEXT("bandVel"), BandVel); K(TEXT("bandYaw"), BandYaw); K(TEXT("turns"), Turns);
		K(TEXT("flap"), Flap); K(TEXT("cubeSide"), CubeSide); K(TEXT("cubeFront"), CubeFront); K(TEXT("leans"), Leans);
		K(TEXT("captain"), bCaptain); K(TEXT("quiet"), Quiet); K(TEXT("said"), Said, 0);
	}

	void NewCompany()
	{
		Band = Pool(); BandVel = FVector2f::ZeroVector; BandYaw = 20.f; Turns = 1.5f;
		// The pool is .8 m deep in the middle, and the boat lies half a metre deep.
		BandHigh = High(Pool()) + 80. - 55.;
		Flap = -1.f; CubeSide = Leans = 0.f; CubeFront = 1.f;
		bCaptain = false; Quiet = QueueAt_ = 0.f; Said = Shown = 0; Aside.Reset();
		BandMemo = FPropMemo(); UmbrellaMemo = FPropMemo();
		for (FPropMemo& M : SweeperMemo) M = FPropMemo();
		for (FPropMemo& M : FlapMemo) M = FPropMemo();
	}

	/** Angle: how far the deck leans. Slides: which way along Y the cube slides, 0 while it rests or isn't there. */
	void StepCompany(float Dt, float Angle, float Slides)
	{
		if (Dt <= 0.f) return;
		if (ShowBand.On() && Shows("Quartet")) StepBand(Dt, Angle);
		if (Flap >= 0.f && (Flap += Dt) > 2.4f) Flap = -1.f;
		// They change to its other side when it turns round.
		if (Slides != 0.f) CubeFront = Slides;
		CubeSide = FMath::FInterpConstantTo(CubeSide, CubeFront, Dt, 3.5f);
		Leans = Angle;

		// Whoever was the last boss on deck is gone: if that was the captain, the ship says sorry.
		const FSurfer* Boss = Crowd().Boss();
		static const FName Captain("KiteCaptain");
		const bool bNow = Boss && Boss->Info->Name == Captain;
		const float Every = SpeakerDelay.Get();
		if (bCaptain && !bNow && Every > 0.f) { SaySorry(); Quiet = 0.f; }
		bCaptain = bNow;
		if (Every > 0.f && !Boss && (Quiet += Dt) > Every) { Quiet = 0.f; SpeakNow(); }
	}

	void DrawCompany()
	{
		Shown = 0;
		const float T = float(FMath::Fmod(Now(), 3600.));
		if (ShowBand.On() && Shows("Quartet") &&
			(!FViewCull::bPropCull || FViewCull::Current(Home->GetWorld()).InViewOrShadow(BandAt(), 1000.f, 2000.f)))
		{
			// They never stop. When the ship leans or the car comes, they only play faster.
			const bool bWild = FMath::Abs(Leans) > 2.5f || Near(Band, 1800.f);
			const float Rocks = FMath::Sin(T * 1.7f) * 1.6f;
			Art().Put("Quartet", FTransform(FRotator(Rocks, 0, -Leans * .8f + Rocks * .7f).Quaternion() * FPropArt::Facing(BandYaw), BandAt() + FVector(0, 0, 5.f * FMath::Sin(T * 1.3f)), FVector(1.25)), bWild ? "Presto" : "Waltz", T, &BandMemo);
		}
		DrawQueue(float(Now()));
		if (Flap >= 0.f && Shows("Counter_Flap"))
		{
			constexpr float Out = 13.95f;
			for (int32 i = 0; i < 2; ++i)
			{
				// One towards the deck, one for whoever comes from the race. The same numbers as in art/map-ship/source/dress_ship.py.
				const double A = FMath::DegreesToRadians(i ? 172. : -8.);
				const FVector2f At = ToGame(-176. + Out * FMath::Cos(A), 24. + Out * FMath::Sin(A)), Middle = ToGame(-176., 24.);
				const FVector2f Way = At - Middle;
				Art().Put("Counter_Flap", FTransform(FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))), FVector(At.X, At.Y, (41.2 + 12.6) * 100.)), "Fall", FMath::Min(Flap, 1.2f), &FlapMemo[i]);
			}
		}
	}

	/** The two in front of the ice cube, and its umbrella. Foot: where the cube stands, or how high it still is. */
	void DrawCubeCompany(const FVector& Foot, float Size, bool bLanded, const FQuat& Tilt = FQuat::Identity)
	{
		if (ShowUmbrella.On() && Shows("Ice_Umbrella"))
		{
			const float Swings = bLanded ? 0.f : 5.f * FMath::Sin(float(Now()) * 1.4f);
			Art().Put("Ice_Umbrella", FTransform(Tilt * FQuat(FRotator(Swings, 0, Swings * .6f)), Foot, FVector(Size / 1200.f)), NAME_None, 0.f, &UmbrellaMemo);
		}
		if (!bLanded || !ShowSweepers.On() || !Shows("Sweeper")) return;
		const float Big = FMath::Abs(CubeSide);
		if (Big < .05f) return;
		for (int32 i = 0; i < 2; ++i)
		{
			const float X = i ? 1.f : -1.f, To = FMath::Sign(CubeSide);
			const FVector2f At(Foot.X + X * Size * .17f, Foot.Y + To * (Size * .5f + 230.f));
			// They walk backwards in front of it and look at the deck, half towards each other.
			Art().Put("Sweeper", FTransform(FPropArt::Facing(-90.f * To + X * To * 35.f), OnGround(At), FVector(1.35f * Big)), "Sweep", float(Now()) + i * .27f, &SweeperMemo[i]);
		}
	}

	bool Near(const FVector2f& At, float Reach) const { const ABuggyPawn* C = Buggy(); return C && FVector2f::DistSquared(FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y), At) < Reach * Reach; }

private:
	static FVector2f Pool() { return ToGame(-92., 58.); }

	void Speak(const TCHAR* Text, const TCHAR* More)
	{
		FRoundNews& News = Round().News;
		News.Trick = Now(); News.TrickText = Text; News.TrickWorth = More;
	}

	/** The boat drifts in the pool. A car pushes it away and never gets stuck on it, because it has no walls. */
	void StepBand(float Dt, float Angle)
	{
		BandVel.Y -= Angle * 6.f * Dt;
		if (const ABuggyPawn* C = Buggy())
		{
			const FVector At = C->GetActorLocation();
			const FVector2f Away = Band - FVector2f(At.X, At.Y);
			const float Gap = Away.Size();
			if (Gap < 950.f && FMath::Abs(At.Z - BandHigh) < 700.)
			{
				const FVector2f Dir = Gap > 1.f ? Away / Gap : FVector2f(1.f, 0.f);
				Band += Dir * FMath::Min(950.f - Gap, 2600.f * Dt);
				BandVel = Dir * FMath::Max(BandVel | Dir, 260.f);
				Turns = Turns > 0.f ? 22.f : -22.f;
			}
		}
		BandVel *= FMath::Exp(-.55f * Dt);
		Band += BandVel * Dt;
		// Inside the pool: an oval, half the size of the pool less half the boat.
		const FVector2f In = Band - Pool(), Share(In.X / 2600.f, In.Y / 1000.f);
		if (const float Far = Share.Size(); Far > 1.f) { Band = Pool() + In / Far; const FVector2f Out = FVector2f(Share.X / 2600.f, Share.Y / 1000.f).GetSafeNormal(); if ((BandVel | Out) > 0.f) BandVel -= Out * (BandVel | Out) * 1.5f; Turns = -Turns; }
		Turns = FMath::FInterpTo(Turns, FMath::Sign(Turns) * 1.5f, Dt, .5f);
		BandYaw += Turns * Dt;
	}

	/** A place in the queue: 0 is at the buffet, on the sun deck behind the port gangway. */
	FVector2f Slot(float i) const { return ToGame(-246. + .5 * FMath::Sin(i * 1.9f), 119.5 - 2.1 * i); }

	void DrawQueue(float T)
	{
		const int32 Guests = FMath::Clamp(FMath::RoundToInt(QueueSize.Get()), 0, 12);
		if (!Guests || !Near(Slot(3.f), 26000.f) || !Shows("Buffet")) return;
		// The full 12-place line, the return path, 4.2 m of sidestepping, the buffet
		// and the sign fit in this sphere. Keep their shadows and camera-cut bypass.
		if (FViewCull::bPropCull && !FViewCull::Current(Home->GetWorld()).InViewOrShadow(OnGround(Slot(5.5f)), 2600.f, 1400.f)) return;
		static const FName Names[] = { "Guest_Robe", "Guest_Ring", "Guest_Hat", "Guest_Camera" };
		FName Looks[4] = {}, First = NAME_None;
		for (int32 i = 0; i < 4; ++i) if (Shows(Names[i]))
		{
			Looks[i] = Names[i];
			if (First.IsNone()) First = Names[i];
		}
		if (First.IsNone()) return;
		const ABuggyPawn* C = Buggy();
		const FVector CarAt = C ? C->GetActorLocation() : FVector::ZeroVector;
		constexpr float Big = 1.3f;
		const float North = FMath::RadiansToDegrees(FMath::Atan2((ToGame(0., 1.) - ToGame(0., 0.)).Y, 0.f));
		Art().Put("Buffet", FTransform(FPropArt::Facing(-North), OnGround(ToGame(-246., 122.4)), FVector(Big)), NAME_None, 0.f, &TableMemo);
		if (Shows("Queue_Sign")) Art().Put("Queue_Sign", FTransform(FPropArt::Facing(-North), OnGround(Slot(Guests + .4f)), FVector(Big)), NAME_None, 0.f, &SignMemo);
		if (Aside.Num() != Guests || T - QueueAt_ > .5f) { Aside.Reset(); Aside.SetNum(Guests); }
		// Every 14 seconds the first one hears that the queue starts somewhere else, and walks to its end. All others move up.
		constexpr float Turn = 14.f, Up = 1.4f, Back = 9.f;
		const int32 Round_ = FMath::FloorToInt(T / Turn);
		const float In = T - Round_ * Turn, Dt = FMath::Clamp(T - QueueAt_, 0.f, .1f);
		QueueAt_ = T;
		// First where everybody belongs, then who has to make room, and only then the picture.
		const FVector2f CarFlat(CarAt.X, CarAt.Y);
		TArray<FVector2f> Places, Wants;
		bool bCarNear = false;
		for (int32 i = 0; i < Guests; ++i)
		{
			FGuest& G = Aside[i];
			const int32 Place = ((i - Round_) % Guests + Guests) % Guests;
			const bool bSent = Place == Guests - 1 && Guests > 1 && In < Back, bMoves = Place < Guests - 1 && In < Up;
			FVector2f At = Slot(Place);
			float Yaw = North;
			if (bSent)
			{
				const float K = In / Back, Out = FMath::Clamp(FMath::Min(K, 1.f - K) * 6.f, 0.f, 1.f);
				At = Slot(K * (Guests - 1)) + (ToGame(1., 0.) - ToGame(0., 0.)) * 2.6f * Out;
				Yaw = -North;
			}
			else if (bMoves) At = Slot(Place + 1.f - FMath::SmoothStep(0.f, 1.f, In / Up));
			const bool bMinds = C && FVector2f::Distance(At, CarFlat) < 1100.f && FMath::Abs(CarAt.Z - High(At)) < 700.;
			bCarNear |= bMinds;
			G.Yaw = Yaw;
			G.Clip = bMinds ? "Mind" : bSent || bMoves ? "Step" : "Wait";
			Places.Add(At);
		}
		// Nobody gets run over in a queue. They step aside, push the ones behind them along, and come back.
		Wants = Places;
		FGuestQueue::MakeRoom(Wants, bCarNear ? &CarFlat : nullptr, 12);
		for (int32 i = 0; i < Guests; ++i)
		{
			FGuest& G = Aside[i];
			const FVector2f Want = Wants[i] - Places[i];
			G.Off = FMath::Vector2DInterpTo(G.Off, FVector2D(Want), Dt, Want.IsNearlyZero() ? 2.5f : 14.f);
			Places[i] += FVector2f(G.Off);
		}
		// On the way there two of them could still meet.
		FGuestQueue::MakeRoom(Places, nullptr, 6);
		for (int32 i = 0; i < Guests; ++i)
		{
			FGuest& G = Aside[i];
			Art().Put(Looks[i % 4].IsNone() ? First : Looks[i % 4], FTransform(FPropArt::Facing(G.Yaw), OnGround(Places[i]), FVector(Big)), G.Clip, T + i * 1.37f, &G.Memo);
			++Shown;
		}
	}

	struct FGuest { FVector2D Off = FVector2D::ZeroVector; float Yaw = 0.f; FName Clip; FPropMemo Memo; };
	TArray<FGuest> Aside;
	FVector2f Band = FVector2f::ZeroVector, BandVel = FVector2f::ZeroVector;
	double BandHigh = 0.;
	float BandYaw = 0.f, Turns = 1.5f, Flap = -1.f, CubeSide = 0.f, CubeFront = 1.f, Leans = 0.f, Quiet = 0.f, QueueAt_ = 0.f;
	int32 Said = 0, Shown = 0;
	bool bCaptain = false;
	FPropMemo BandMemo, TableMemo, SignMemo, UmbrellaMemo, SweeperMemo[2], FlapMemo[2];
};
