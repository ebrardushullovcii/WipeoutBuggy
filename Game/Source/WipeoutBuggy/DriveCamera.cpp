#include "DriveCamera.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "Engine/GameInstance.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RaceController.h"
#include "RoadTrip.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SeeCar.h"
#include "TunePanel.h"

namespace
{
	/** Moves a number to where it should be without ever starting or stopping suddenly, and never faster than Most a second. */
	void Glide(float& Is, float& Rate, float To, float Seconds, float Most, float Dt)
	{
		if (Dt <= 0.f) return;
		const float Time = FMath::Max(Seconds, 0.02f), W = 2.f / Time, X = W * Dt, Left = 1.f / (1.f + X + 0.48f * X * X + 0.235f * X * X * X);
		const float Gap = FMath::Clamp(Is - To, -Most * Time, Most * Time), Aim = Is - Gap, Step = (Rate + W * Gap) * Dt;
		Rate = (Rate - W * Step) * Left;
		const float New = Aim + (Gap + Step) * Left;
		// Past the goal: that's close enough.
		if ((To - Is > 0.f) == (New > To)) { Is = To; Rate = 0.f; } else Is = New;
	}

	float YawOf(const FVector2f& Way) { return FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); }
	FVector2f WayOf(float Degrees) { float S, C; FMath::SinCos(&S, &C, FMath::DegreesToRadians(Degrees)); return FVector2f(C, S); }
	/** How much of the extra distance, height and width a turned view gets. A small turn needs none. */
	float ShareFor(float Turn) { return FMath::SmoothStep(15.f, 90.f, FMath::Abs(Turn)); }

	/** Everybody within this distance in cm belongs to a group. */
	constexpr float GroupSize = 1300.f;
	constexpr float LookEvery = 0.2f;
}

const TCHAR* FDriveCamera::NameOf(EDriveCamera Which)
{
	return Which == EDriveCamera::Look ? TEXT("Free look") : Which == EDriveCamera::Crowd ? TEXT("Watch the surfers") : TEXT("Behind the car");
}

bool FDriveCamera::Forced(EDriveCamera& Which, float& Held)
{
	static const struct FAsked
	{
		bool bAny = false;
		EDriveCamera Which = EDriveCamera::Behind;
		float Held = 0.f;
		FAsked()
		{
			FString Name;
			bAny = FParse::Value(FCommandLine::Get(), TEXT("DriveCamera="), Name);
			Which = Name == TEXT("look") ? EDriveCamera::Look : Name == TEXT("crowd") ? EDriveCamera::Crowd : EDriveCamera::Behind;
			FParse::Value(FCommandLine::Get(), TEXT("DriveCameraStick="), Held);
		}
	} Asked;
	Which = Asked.Which; Held = Asked.Held;
	return Asked.bAny;
}

EDriveCamera FDriveCamera::Now() const
{
	EDriveCamera Which; float Held;
	if (Forced(Which, Held)) return Which;
	return bCrowdKey ? EDriveCamera::Crowd : (EDriveCamera)FMath::Clamp(FGameSettings::Live.Camera, 0, (int32)EDriveCamera::Count - 1);
}

void FDriveCamera::Next(const ABuggyPawn& Car)
{
	FGameSettings& S = FGameSettings::Get();
	// A race has no crowd to watch, so there it goes between the other two.
	const bool bRace = Cast<ARaceController>(Car.GetController()) != nullptr;
	const int32 To = bRace ? int32(S.Num("cam") == (int32)EDriveCamera::Look ? EDriveCamera::Behind : EDriveCamera::Look) : (S.Num("cam") + 1) % (int32)EDriveCamera::Count;
	S.Set("cam", To, Car.GetWorld());
	if (const UGameInstance* G = Car.GetGameInstance()) if (UTunePanel* Panel = G->GetSubsystem<UTunePanel>()) Panel->Say(FString::Printf(TEXT("Camera: %s"), *FString(NameOf((EDriveCamera)To)).ToLower()));
}

// ---------------------------------------------------------------- which group

FDriveCamera::FFound FDriveCamera::Around(ACrowd& Crowd, const FVector2f& At, const FVector2f& CarAt) const
{
	FFound F;
	FVector2f Sum = FVector2f::ZeroVector;
	Crowd.Near(At, GroupSize, [&](const FSurfer& S)
	{
		// A boss is worth watching without anybody around it.
		const float Counts = S.Info->bBoss ? FMath::Max(10.f, Fewest) : 1.f;
		Sum += (S.Flat() - At) * Counts; F.Heads += Counts; ++F.Count;
	});
	F.At = F.Heads > 0.f ? At + Sum / F.Heads : At;
	const FVector2f To = F.At - CarAt;
	const float Far = To.Size() / 100.f;
	// Closer ones count more, and those ahead of the car a little more than those behind it.
	F.Worth = F.Heads * FMath::Lerp(1.f, 0.4f, FMath::Clamp(Far / FMath::Max(Range, 1.f), 0.f, 1.f)) * (Far > 1.f ? 0.875f + 0.125f * (To.GetSafeNormal() | WayOf(WasHeading)) : 1.f);
	return F;
}

FDriveCamera::FFound FDriveCamera::Best(ACrowd& Crowd, const FVector2f& CarAt) const
{
	// Squares of 9 m, each together with its eight neighbours. That is one look at everybody, however many there are.
	constexpr float Square = 900.f;
	struct FSquare { FVector2f Sum = FVector2f::ZeroVector; float Heads = 0.f; };
	TMap<FIntPoint, FSquare> Squares;
	Crowd.Near(CarAt, Range * 100.f, [&](const FSurfer& S)
	{
		const FVector2f P = S.Flat();
		FSquare& Q = Squares.FindOrAdd(FIntPoint(FMath::FloorToInt32(P.X / Square), FMath::FloorToInt32(P.Y / Square)));
		const float Counts = S.Info->bBoss ? FMath::Max(10.f, Fewest) : 1.f;
		Q.Sum += (P - CarAt) * Counts; Q.Heads += Counts;
	});
	FVector2f Where = CarAt; float Most = 0.f;
	for (const TPair<FIntPoint, FSquare>& One : Squares)
	{
		FVector2f Sum = FVector2f::ZeroVector; float Heads = 0.f;
		for (int32 x = -1; x <= 1; ++x) for (int32 y = -1; y <= 1; ++y) if (const FSquare* Q = Squares.Find(One.Key + FIntPoint(x, y))) { Sum += Q->Sum; Heads += Q->Heads; }
		const float Worth = Heads * FMath::Lerp(1.f, 0.4f, FMath::Clamp((Sum / Heads).Size() / FMath::Max(Range * 100.f, 1.f), 0.f, 1.f));
		if (Worth > Most) { Most = Worth; Where = CarAt + Sum / Heads; }
	}
	return Most > 0.f ? Around(Crowd, Where, CarAt) : FFound();
}

void FDriveCamera::Choose(ACrowd* Crowd, const FVector2f& CarAt, float Dt)
{
	With += Dt; LookAgain -= Dt;
	if (LookAgain > 0.f) return;
	LookAgain = LookEvery;
	if (!Crowd) { bHasGroup = false; return; }
	if (bHasGroup)
	{
		// It follows the ones it is watching. A few get beaten all the time, so half a group is still one.
		const FFound Same = Around(*Crowd, Group, CarAt);
		if (Same.Heads >= FMath::Max(Fewest * 0.5f, 1.f) && FVector2f::Distance(Same.At, CarAt) < Range * 115.f)
		{
			Group = Same.At; Many = Same.Count; Alone = 0.f;
			if (With < Stays) { Rival = 0.f; return; }
			const FFound Other = Best(*Crowd, CarAt);
			const bool bBetter = Other.Heads >= Fewest && Other.Worth > Same.Worth * (1.f + Bigger) && FVector2f::Distance(Other.At, Group) > GroupSize * 1.4f;
			Rival = bBetter ? Rival + LookEvery : 0.f;
			if (Rival > 0.75f) { Group = Other.At; Many = Other.Count; With = Rival = 0.f; ++Changes; }
			return;
		}
		// Gone. A short wait, so the view doesn't start for home and turn round again.
		Many = Same.Count;
		if ((Alone += LookEvery) < 0.6f) return;
		bHasGroup = false;
	}
	const FFound New = Best(*Crowd, CarAt);
	if (New.Heads < Fewest) return;
	if (Alone > 0.f) ++Changes;
	bHasGroup = true; Group = New.At; Many = New.Count; With = Alone = Rival = 0.f;
}

// ---------------------------------------------------------------- how far to turn

float FDriveCamera::TurnFor(const FVector2f& CarAt, float Heading, const FUsual& Usual) const
{
	const FVector2f To = Group - CarAt;
	if (To.Size() < 300.f) return 0.f; // all around the car
	const float Beside = FMath::FindDeltaAngleDegrees(Heading, YawOf(To));
	// Right behind the car both ways round are as good, so it stays on the side where it is.
	const bool bBack = FMath::Abs(Beside) > 135.f;
	const float Side = bBack && FMath::Abs(Yaw) > 15.f ? FMath::Sign(Yaw) : Beside < 0.f ? -1.f : 1.f;
	float Turn = 0.f;
	for (int32 i = 0; i < 10; ++i)
	{
		const float S = ShareFor(Turn), Half = FMath::DegreesToRadians(FMath::Clamp(Usual.Fov + Wider * S, 40.f, 150.f) * 0.5f);
		const float May = FMath::RadiansToDegrees(FMath::Atan(FMath::Clamp(Edge, 0.f, 0.95f) * FMath::Tan(Half)));
		const FVector2f Eye = CarAt + FVector2f(Lead.X, Lead.Y) - WayOf(Heading + Side * Turn) * (Usual.Distance * (1.f + Farther * S));
		float Off = FMath::FindDeltaAngleDegrees(Heading + Side * Turn, YawOf(Group - Eye)) * Side;
		if (bBack && Off < -90.f) Off += 360.f;
		const float Was = Turn;
		Turn = FMath::Clamp(Turn + (Off - May) * 0.7f, 0.f, FMath::Clamp(MostTurn, 0.f, 180.f));
		if (FMath::Abs(Turn - Was) < 0.2f) break;
	}
	return Side * Turn;
}

void FDriveCamera::LookAround(float Real, float CarTurned, float MinUp, float MaxUp)
{
	FVector2f Hold = Stick;
	{ EDriveCamera Which; float Held; if (Forced(Which, Held) && Held != 0.f) Hold.X = Held; }
	const float Push = Hold.Size();
	const FVector2f Pad = Push > 0.2f ? Hold / Push * FMath::Square(FMath::Min((Push - 0.2f) / 0.8f, 1.f)) : FVector2f::ZeroVector;
	FVector2f By = Mouse * MouseTurns * FGameSettings::Live.LookSpeed;
	// Straight ahead, a mouse has to mean it. What it moved until then isn't lost.
	if (WantYaw == 0.f && WantUp == 0.f && FMath::Abs(Yaw) < 1.f && FMath::Abs(Up) < 1.f)
	{
		Bumped = Bumped * FMath::Exp(-4.f * Real) + By;
		By = Bumped.Size() >= Bump ? Bumped : FVector2f::ZeroVector;
	}
	if (!By.IsZero()) Bumped = FVector2f::ZeroVector;
	By += Pad * StickTurns * FGameSettings::Live.StickSpeed * Real;
	if (FGameSettings::Live.bLookFlipped) By.Y = -By.Y;
	const bool bTouched = !By.IsNearlyZero(0.001f);
	const float Back = FGameSettings::Live.LookBack;
	// Touched on its way home: it goes on from where it is, and not from behind the car.
	if (bTouched && Back > 0.f && Idle > Back) { WantYaw = Yaw; WantUp = Up; }
	if (bTouched) Idle = 0.f; else if (!bAiming) Idle += Real;
	const bool bHome = Back > 0.f && Idle > Back;
	// Holding still means turning against the car. Without that, the view turns along with it.
	if (bHoldStill && !bHome && Idle < (Back > 0.f ? Back : 1.f))
	{
		const float Still = CarTurned * (StillFrom > 0.f && !(bAiming && Idle <= 0.f) ? FMath::SmoothStep(StillFrom * 0.25f, StillFrom, FMath::Abs(WantYaw)) : 1.f);
		WantYaw -= Still; Yaw -= Still;
	}
	if (bHome) WantYaw = WantUp = 0.f;
	WantYaw += By.X; WantUp = FMath::Clamp(WantUp - By.Y, MinUp, MaxUp);
	// Once around the car is the same as not at all.
	const float Round = 360.f * FMath::RoundToFloat(WantYaw / 360.f);
	WantYaw -= Round; Yaw -= Round;
	Glide(Yaw, YawRate, WantYaw, bHome ? BackSoft : 0.06f, bHome ? 220.f : 2000.f, Real);
	Glide(Up, UpRate, WantUp, bHome ? BackSoft : 0.06f, bHome ? 220.f : 2000.f, Real);
}

void FDriveCamera::Move(const ABuggyPawn& Car, const FUsual& Usual, bool bCut, float Dt, TFunctionRef<float(float)> Room)
{
	const float Real = FMath::Min(float(FApp::GetDeltaTime()), 0.05f);
	const float Heading = float(Usual.Way.Rotation().Yaw), CarTurned = bCut ? 0.f : FMath::FindDeltaAngleDegrees(WasHeading, Heading);
	WasHeading = Heading;
	if (bCut)
	{
		Yaw = YawRate = Up = UpRate = Share = ShareRate = WantYaw = WantUp = 0.f; Idle = 100.f; Blocked = 180.f;
		Lead = FVector::ZeroVector; bHasGroup = false; LookAgain = Alone = 0.f; Over = OverRate = WantOver = 0.f;
	}

	// Only while driving in a round or a race. The garage, menus and the endings have their own ways.
	const ARoundController* Player = Cast<ARoundController>(Car.GetController());
	const ARoundGame* Game = Player ? Player->GetRound() : ARoadTrip::In(Car.GetWorld());
	const ADamFinale* Finale = Game ? ADamFinale::Get(Car.GetWorld()) : nullptr;
	const bool bMay = Game && !Game->IsOver() && Car.IsFree() && !(Player && Player->Menu() && Player->Menu()->IsOpen()) && !(Finale && Finale->Act() != EFinaleAct::None);
	const ARaceController* Racer = Cast<ARaceController>(Car.GetController());
	const bool bRace = Racer && Racer->MayLook() && Car.IsFree();
	EDriveCamera Which = bMay || bRace ? Now() : EDriveCamera::Behind;
	if (bRace && Which == EDriveCamera::Crowd) Which = EDriveCamera::Behind; // nobody to watch there
	const bool bWasBehind = bBehind;
	bBehind = (bMay || bRace) && (bBehindKey || bHoldBehind);
	bFlipped = bBehind != bWasBehind;
	if (bBehind && Which == EDriveCamera::Look)
	{
		// Afterwards the road ahead is what everybody wants to see, and not where free look was before.
		Which = EDriveCamera::Behind;
		Yaw = YawRate = Up = UpRate = Over = OverRate = WantOver = 0.f;
	}
	const FVector Spot = Car.GetActorLocation();
	const FVector2f CarAt(Spot.X, Spot.Y);

	if (Which == EDriveCamera::Look)
	{
		bHasGroup = false;
		// Not below the ground, and not straight from above.
		const float Usually = FMath::RadiansToDegrees(FMath::Atan2(Usual.Height - 70.f, FMath::Max(Usual.Distance, 1.f)));
		LookAround(Real, CarTurned, FMath::Min(4.f - Usually, 0.f), FMath::Max(70.f - Usually, 0.f));
		// Beside a wall there's little room for the camera, and higher up often more. Where it's the same everywhere, like in a tunnel, it stays down.
		if ((OverAgain -= Real) <= 0.f)
		{
			OverAgain = 0.15f; WantOver = 0.f;
			if (bOverWalls && FMath::Abs(Yaw) > 20.f)
			{
				const float Is = Over;
				Over = 0.f;
				float Most = Room(Yaw);
				for (const float Try : { 15.f, 30.f })
				{
					if (Most > 0.75f) break;
					Over = Try;
					if (const float There = Room(Yaw); There > Most + 0.1f) { Most = There; WantOver = Try; }
				}
				Over = Is;
			}
		}
	}
	else
	{
		WantYaw = WantUp = WantOver = 0.f; Idle = 100.f; Bumped = FVector2f::ZeroVector;
		if (Which == EDriveCamera::Crowd)
		{
			const bool bAsk = LookAgain - Dt <= 0.f;
			Choose(Game->Crowd(), CarAt, Dt);
			if (bHasGroup) WantYaw = TurnFor(CarAt, Heading, Usual);
			// Where a hill or a rock would push the camera into the car, it turns less.
			if (bAsk && FMath::Abs(WantYaw) > 1.f)
			{
				const float Full = FMath::Abs(WantYaw);
				float Good = Full;
				for (const float Part : { 1.f, 0.75f, 0.5f, 0.25f, 0.f }) { Good = Full * Part; if (Part == 0.f || Room(WantYaw * Part) > 0.6f) break; }
				Blocked = Good >= Full ? FMath::Min(Blocked + 12.f, 180.f) : Good;
			}
			const float Free = FMath::Clamp(WantYaw, -Blocked, Blocked);
			// While the group moves the view, the car turning below it shouldn't. On the way to the group that only counts where it helps.
			const float Left = FMath::FindDeltaAngleDegrees(Yaw, Free);
			if (FMath::Abs(Free) > 1.f && Free == WantYaw) Yaw -= CarTurned * (Left * CarTurned > 0.f ? 1.f - FMath::Clamp((FMath::Abs(Left) - 10.f) / 30.f, 0.f, 1.f) : 1.f);
			WantYaw = Free;
		}
		else { bHasGroup = false; LookAgain = 0.f; Blocked = 180.f; }
		if (Yaw > 180.f) Yaw -= 360.f; else if (Yaw < -180.f) Yaw += 360.f;
		// With the key held it's a quick look over there, and as quick a look back.
		Quick = bCrowdKey ? 1.f : Quick - Real;
		const float Faster = Quick > 0.f ? FMath::Max(Glance, 0.2f) : 1.f;
		// The shorter way round, so somebody passing behind the car doesn't send the view all the way past the front.
		const float To = MostTurn > 175.f ? Yaw + FMath::FindDeltaAngleDegrees(Yaw, WantYaw) : WantYaw;
		Glide(Yaw, YawRate, To, Soft / Faster, TurnSpeed * Faster, Real);
		Glide(Up, UpRate, 0.f, Soft / Faster, TurnSpeed * Faster, Real);
	}
	Glide(Over, OverRate, WantOver, 0.35f, 90.f, Real);
	// In the middle of a thick crowd: up and back, whichever camera it is.
	CountAgain -= Real;
	if (!bMay) Close = 0;
	else if (CountAgain <= 0.f)
	{
		CountAgain = 0.25f; Close = 0;
		Game->Crowd()->Near(CarAt, ThickWithin * 100.f, [this](const FSurfer& S) { if (!S.bDead && !S.bUnder) ++Close; });
	}
	InTheWay = bMay && FSeeCar::bOn ? FMath::Max(InTheWay * FMath::Exp(-0.35f * Real), float(FSeeCar::Now)) : 0.f;
	if (bCut) Thick = ThickRate = InTheWay = 0.f;
	const float Around = ThickFull > ThickFrom ? FMath::Clamp((Close - ThickFrom) / (ThickFull - ThickFrom), 0.f, 1.f) : 0.f;
	// A few are no reason to move the camera: they get small. It starts with the third.
	Glide(Thick, ThickRate, FMath::Max(Around, FMath::Clamp((InTheWay - 2.f) / FMath::Max(FSeeCar::RiseAt - 2.f, 1.f), 0.f, 1.f) * FSeeCar::Rise), ThickSoft, 2.f, Real);

	const float WantShare = Which == EDriveCamera::Crowd ? ShareFor(WantYaw) : 0.f;
	Glide(Share, ShareRate, WantShare, FMath::Max(Soft, 0.3f), 1.5f, Real);
	const FVector Going = Car.GetState().Velocity * FVector(1, 1, 0);
	Lead = FMath::VInterpTo(Lead, (Going * RoadSeconds).GetClampedToMaxSize(1500.) * Share, Dt, 5.f);
	// Exactly the usual camera again, not just nearly.
	if (Which != EDriveCamera::Crowd && WantYaw == 0.f && WantUp == 0.f && WantOver == 0.f && FMath::Abs(Yaw) < 0.02f && FMath::Abs(Up) < 0.02f && FMath::Abs(Over) < 0.02f && Share < 0.001f) { Yaw = YawRate = Up = UpRate = Over = OverRate = Share = ShareRate = 0.f; Lead = FVector::ZeroVector; }
	Mouse = FVector2f::ZeroVector;
}

void FDriveCamera::MakeWay(const ABuggyPawn& Car, const FVector& Aim, bool bCut, TFunctionRef<FVector()> Eye)
{
	const float Real = FMath::Min(float(FApp::GetDeltaTime()), 0.05f);
	const ARoundController* Player = Cast<ARoundController>(Car.GetController());
	ARoundGame* Game = Player ? Player->GetRound() : ARoadTrip::In(Car.GetWorld());
	ACrowd* Crowd = Game && FSeeCar::bOn && !Game->IsOver() && Car.IsFree() && !bBehind ? Game->Crowd() : nullptr;
	if (!Crowd || Crowd->BossIndices().IsEmpty()) { WantBossUp = WantBossSide = 0.f; BossPull = 1.f; BossAgain = BossCalm = 0.f; }
	else if (bCut || (BossAgain -= Real) <= 0.f)
	{
		BossAgain = 0.1f;
		const auto Free = [&]
		{
			float Most = 1.f;
			for (const int32 i : Crowd->BossIndices())
			{
				if (!Crowd->Surfers.IsValidIndex(i)) continue;
				const FSurfer& S = Crowd->Surfers[i];
				if (S.bDead || S.bUnder || !S.Info->bBoss) continue;
				Most = FMath::Min(Most, FSeeCar::FreeOf(FSeeCar::BodyOf(S), Aim, Eye(), 25.f));
			}
			return Most;
		};
		const float IsUp = BossUp, IsAside = BossSide;
		const auto FreeAt = [&](float Rise, float Aside) { BossUp = Rise; BossSide = Aside; return Free(); };
		// The smallest move that shows the car again: a little up, a little aside, or both. Going round him the other way costs extra, so it doesn't change its mind.
		const float Usual = FreeAt(0.f, 0.f);
		float Least = 1e9f, BestUp = 0.f, BestSide = 0.f;
		if (Usual < 1.f) for (int32 u = 0; u <= 4; ++u) for (int32 a = -2; a <= 2; ++a)
		{
			const float Rise = FSeeCar::BossRise * u / 4.f, Aside = FSeeCar::BossSide * a / 2.f;
			const float Price = Rise + .8f * FMath::Abs(Aside) + (Aside * WantBossSide < 0.f ? 12.f : 0.f);
			if (Price < Least && FreeAt(Rise, Aside) >= 1.f) { Least = Price; BestUp = Rise; BestSide = Aside; }
		}
		const bool bFound = Usual >= 1.f || Least < 1e8f, bNowFree = BossPull >= 1.f && FreeAt(WantBossUp, WantBossSide) >= 1.f;
		BossUp = IsUp; BossSide = IsAside;
		// What it does now stays as long as it works, and for a moment longer: a boss who walks or a car that turns must not make the picture swing.
		const bool bBetter = bFound && (BossPull < 1.f || BestUp + FMath::Abs(BestSide) < WantBossUp + FMath::Abs(WantBossSide) - .1f);
		BossCalm = bBetter ? BossCalm + .1f : 0.f;
		if (bCut || (!bNowFree && BossPull >= 1.f) || BossCalm >= .8f)
		{
			WantBossUp = bFound ? BestUp : 0.f; WantBossSide = bFound ? BestSide : 0.f;
			// Neither over nor past him: down again and in front of him.
			BossPull = bFound ? 1.f : FMath::Max(Usual, .3f);
			BossCalm = 0.f;
		}
		else if (BossPull < 1.f) BossPull = FMath::Max(Usual, .3f);
	}
	if (bCut) { BossUp = WantBossUp; BossSide = WantBossSide; BossUpRate = BossSideRate = 0.f; }
	else
	{
		// Quickly out of the way, slowly back.
		Glide(BossUp, BossUpRate, WantBossUp, WantBossUp > BossUp ? .35f : .9f, 60.f, Real);
		Glide(BossSide, BossSideRate, WantBossSide, FMath::Abs(WantBossSide) > FMath::Abs(BossSide) ? .4f : .9f, 50.f, Real);
	}
}
