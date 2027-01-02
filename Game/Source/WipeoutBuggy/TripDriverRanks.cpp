// What a driver gets for driving a lot: a special that does more from step 5, and a second one to take instead from step 7.
#include "TripLadders.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "RoadTrip.h"

namespace
{
	const FLinearColor Sea(.22f, .72f, 1.f), Fire(1.f, .42f, .05f), Ice(.75f, .95f, 1.f), Pink(1.f, .45f, .75f), Gold(1.f, .82f, .15f), Violet(.62f, .35f, 1.f), Mud(.45f, .9f, .35f), Steel(.75f, .78f, .82f);

	/** The second special while it runs. */
	FName Runs;
	float Left = 0.f, Every = 0.f, Turned = 0.f;
	int32 Used = 0, TripSpecialBeatCount = 0, Steps = 0;
	FVector2f Spot = FVector2f::ZeroVector;
	FRandomStream Coin;

	FVector Ground(const ARoadTrip& Trip, const FVector2f& P, float Up = 30.f) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); }
	FVector2f Turn(const FVector2f& W, float A) { return FVector2f(W.X * FMath::Cos(A) - W.Y * FMath::Sin(A), W.X * FMath::Sin(A) + W.Y * FMath::Cos(A)); }
	void Later(float Wait, float Metres, float Flat, float Share, const FLinearColor& Color, FName Sound = "TripLater")
	{
		FTripPush::FLater L; L.Of = "Special"; L.Wait = Wait; L.Metres = Metres; L.Flat = Flat; L.Share = Share; L.Color = Color; L.bFollow = true; L.Sound = Sound;
		TheTripPush().Laters.Add(L);
	}
	int32 Bang(ARoadTrip& Trip, const FVector& At, float Metres, float Flat, float Share, const FLinearColor& Color, float Throw = 850.f)
	{
		return Trip.Upgrades().Stunts.Bang(Trip, Trip.Upgrades(), At, Metres, TripLadders::Power(Flat), TripLadders::Power(Share), "Special", Color, Throw);
	}
}

FString TripDriverRanks::SecondTitle(FName Driver) { const FTripStep* S = TripLadders::Find(Driver, 7); return S ? S->Title : FString(); }
bool TripDriverRanks::HasSecond(FName Driver) { return TripLadders::Rank(Driver) >= 7 && TripLadders::Picked(TEXT("Special"), Driver) > 0; }
int32 TripDriverRanks::Seconds() { return Used; }
void TripDriverRanks::Leave() { Runs = FName(); Left = Every = Turned = 0.f; Used = TripSpecialBeatCount = Steps = 0; Spot = FVector2f::ZeroVector; }

void TripDriverRanks::Start(ARoadTrip& Trip, int32 Rank)
{
	Leave();
	Steps = Rank; Used = 0; Coin.Initialize(Trip.Seed() * 17 + 5);
	FTripSpecial& Special = Trip.Upgrades().Special;
	if (const FTripStep* S = HasSecond(Special.Who) ? TripLadders::Find(Special.Who, 7) : nullptr) { Special.Title = S->Title; Special.What = S->Words;
		// The garage says that it's one to choose. On the road it is the one.
		int32 Colon; if (Special.What.StartsWith(TEXT("A second special to choose: ")) && Special.What.FindChar(TEXT(':'), Colon)) { Special.What = Special.What.Mid(Colon + 2); Special.What = Special.What.Left(1).ToUpper() + Special.What.Mid(1); } }
}

void TripDriverRanks::Better(ARoadTrip& Trip, FTripSpecial& Special)
{
	if (TripLadders::Rank(Special.Who) < 5) return;
	const FName Who = Special.Who;
	ABuggyPawn& Car = *Trip.Car();
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y), Way = FVector2f(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y).GetSafeNormal();
	if (Who == "NanaNitro" || Who == "Pinchy") { Special.Left += 3.f; Special.Lasts += 3.f; }
	else if (Who == "BigTuna") Later(1.2f, 20.f, 110.f, .6f, Sea);
	else if (Who == "DJCoconut") Later(FMath::Max(Special.Lasts, 1.f), 26.f, 90.f, .6f, Pink, "SpeakerLoud");
	else if (Who == "CaptainCrumbs") Trip.HealCar(Trip.CarMax() * .15f);
	else if (Who == "ProfessorPuddle") Later(FMath::Max(Special.Lasts, 1.f), 32.f, 70.f, .5f, Mud);
	else if (Who == "TinaTorque") { Trip.HealCar(Trip.CarMax() * .15f); Car.AddBoost(1.f); }
	else if (Who == "LuckyLou") Trip.Upgrades().Money.Burst(Trip, Ground(Trip, C + Way * 1400.f), 12, 6.f);
	else if (Who == "SirFloats") Later(FMath::Max(Special.Lasts, 1.f), 19.f, 120.f, .7f, Sea, "BubblePop");
	else if (Who == "Kevin") Special.Charge = .3f;
	else if (Who == "Brrnard") Later(FMath::Max(Special.Lasts - .1f, 1.f), 30.f, 70.f, .5f, Ice, "frost_break");
	else if (Who == "ScaredyCrow") { Car.AddBoost(1.f); Trip.HealCar(Trip.CarMax() * .08f); }
	else if (Who == "BellaForte")
	{
		Trip.Upgrades().Stunts.Lane(Trip, Trip.Upgrades(), C, Way * -1.f, 4500.f, 900.f, TripLadders::Power(200.f), TripLadders::Power(.9f), "Special", 1200.f);
		for (int32 i = 1; i <= 5; ++i) Trip.Fx()->Ring(Ground(Trip, C - Way * (800.f * i)), 500.f + 70.f * i, Pink, .2f + .07f * i);
	}
	else if (Who == "CaptainJetlag")
		for (int32 i = 0; i < 8; ++i)
		{
			FTripPush::FLater L; L.Of = "Special"; L.Wait = 1.6f + .22f * i; L.At = C + Turn(Way, UE_PI * .25f * i) * 1900.f; L.Metres = 8.f; L.Flat = 110.f; L.Share = .6f; L.Color = Fire; L.bFalls = true; L.Look = EFxLook::Heat; L.Sound = "TripSuitcase";
			TheTripPush().Laters.Add(L);
		}
	else if (Who == "AuntieGravity") Later(Special.Lasts + 1.3f, 26.f, 90.f, .55f, Violet);
}

bool TripDriverRanks::Second(ARoadTrip& Trip, FTripSpecial& Special)
{
	if (!HasSecond(Special.Who)) return false;
	const FTripStep* S = TripLadders::Find(Special.Who, 7);
	if (!S) return false;
	ABuggyPawn& Car = *Trip.Car();
	ACrowd& Crowd = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	FTripPush& Push = TheTripPush();
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y), Way = FVector2f(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y).GetSafeNormal();
	const double Now = Crowd.Clock();
	Runs = Special.Who; Left = S->Value; Every = 0.f; TripSpecialBeatCount = 0; Turned = 0.f; Spot = C; ++Used;
	Special.Left = Special.Lasts = Left;
	TripLadders::Tell(Trip, S->Title + TEXT("!")); Trip.Noise2D("TripSecond"); Car.Shake(.25f);
	const auto Roll = [&](const FVector2f& To, float Pace, float Seconds, float Wide, float Flat, float Share, const FLinearColor& Color) -> FTripPush::FRoll&
	{
		FTripPush::FRoll R; R.Of = "Special"; R.At = C + To * 300.f; R.Way = To; R.Pace = Pace; R.Left = Seconds; R.Wide = Wide; R.Flat = Flat; R.Share = Share; R.Color = Color; R.Throw = 1100.f;
		return Push.Rolls.Add_GetRef(R);
	};

	if (Runs == "NanaNitro") { Car.AddBoost(1.f); Fx.Ring(At, 3000.f, Fire, .6f); } // everybody gets dragged along and then thrown ahead
	else if (Runs == "BigTuna") { for (const float A : { -.55f, 0.f, .55f }) Roll(Turn(Way, A), 2600.f, 2.3f, 900.f, 130.f, .9f, Sea).bWave = true; Trip.Noise("PersonalWaveBig", At, 1.3f); }
	else if (Runs == "CaptainCrumbs") // every star on the ground goes off
	{
		TArray<FVector2f> Spots;
		for (const FXpDrop& D : Trip.Stars())
		{
			const FVector2f P(D.At.X, D.At.Y);
			if (D.Fly >= 0.f || FVector2f::Distance(P, C) > 6000.f || Spots.ContainsByPredicate([&](const FVector2f& X) { return FVector2f::DistSquared(X, P) < FMath::Square(450.f); })) continue;
			Spots.Add(P); if (Spots.Num() >= 24) break;
		}
		while (Spots.Num() < 6) Spots.Add(C + Turn(Way, Spots.Num() * UE_PI / 3.f) * 1300.f);
		Spots.Sort([&C](const FVector2f& A, const FVector2f& B) { return FVector2f::DistSquared(A, C) < FVector2f::DistSquared(B, C); });
		for (int32 i = 0; i < Spots.Num(); ++i) { FTripPush::FLater L; L.Of = "Special"; L.Wait = .15f + .07f * i; L.At = Spots[i]; L.Metres = 8.f; L.Flat = 80.f; L.Share = .65f; L.Color = Gold; L.Sound = i % 3 ? FName() : FName("TripFireworks"); Push.Laters.Add(L); }
	}
	else if (Runs == "Pinchy") // it costs, and it's worth it
	{
		Trip.HurtCar(FMath::Min(Trip.CarMax() * .12f, Trip.CarHealth() * .5f), TEXT("All in"));
		Bang(Trip, At, 42.f, 150.f, .95f, Gold, 1200.f); Fx.Burst(At + FVector(0, 0, 150), 30, 1.8f, Gold, Fire, 2.f); Trip.Noise("TripAllIn", At);
	}
	else if (Runs == "ProfessorPuddle")
	{
		FTripPush::FWhirl W; W.Of = "Special"; W.At = C + Way * 2600.f; W.Left = 3.2f; W.Wide = 3400.f; W.Pull = 1700.f; W.Metres = 14.f; W.Flat = 180.f; W.Share = 1.1f; W.Color = Sea;
		Push.Whirls.Add(W); Trip.Noise("GurgleFlush", Ground(Trip, W.At), 1.3f);
	}
	else if (Runs == "LuckyLou")
	{
		if (Coin.FRand() < .6f) { Trip.Upgrades().Money.Burst(Trip, Ground(Trip, C + Way * 1400.f), 45, 11.f); TripLadders::Tell(Trip, TEXT("Heads!   /   It's raining money")); Fx.Confetti(At + FVector(0, 0, 180), 60); }
		else { Trip.Enemies().SendElite(Trip); Bang(Trip, At, 20.f, 120.f, .7f, Gold); TripLadders::Tell(Trip, TEXT("Tails!   /   Somebody big comes to collect")); }
	}
	else if (Runs == "SirFloats") // they bow, and the car gets its tea
	{
		int32 Many = 0;
		for (FSurfer* X : Crowd.Gather(C, 3200.f)) if (!X->bDead && !X->Info->bBoss) { X->StopUntil = FMath::Max(X->StopUntil, Now + Left); X->StopClip = ESurferClip::Cheer; ++Many; }
		Trip.HealCar(Trip.CarMax() * FMath::Min(.10f + .006f * Many, .35f)); Fx.Ring(At, 3200.f, Gold, .8f); Fx.Confetti(At + FVector(0, 0, 160), 30);
	}
	else if (Runs == "Brrnard") { FTripPush::FRoll& R = Roll(Way, 2100.f, 4.f, 450.f, 160.f, 1.1f, Ice); R.Grow = 190.f; R.bSnow = true; Trip.Noise("frost_sneeze", At, 1.2f, .7f); }
	else if (Runs == "ScaredyCrow") { Spot = C - Way * 700.f; Fx.Splash(Ground(Trip, Spot), 1.5f, EFxLook::Snow); }
	else if (Runs == "CaptainJetlag") Fx.Ring(At, 6000.f, Violet, .9f);
	else if (Runs == "TinaTorque" || Runs == "BellaForte") Fx.Ring(At, 900.f, Runs == "TinaTorque" ? Steel : Pink, .5f);
	return true;
}

void TripDriverRanks::Step(ARoadTrip& Trip, FTripPush& Push, const FTripMoves& Did, FRandomStream& Dice, float Dt)
{
	if (Left <= 0.f) return;
	Left -= Dt; Every -= Dt;
	ACrowd& Crowd = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const bool bNow = Every <= 0.f, bLast = Left <= 0.f;
	if (Runs == "NanaNitro")
	{
		FTripPush::Pull(Trip, Did.C - Did.Way * 450.f, 3000.f, 3400.f, Dt);
		Fx.Disc(Ground(Trip, Did.C, 16.f), 3000.f, Fire, .08f);
		if (bLast) { Trip.Upgrades().Stunts.Lane(Trip, Trip.Upgrades(), Did.C - Did.Way * 1500.f, Did.Way, 3600.f, 1300.f, TripLadders::Power(200.f), TripLadders::Power(1.1f), "Special", 1500.f); Trip.Noise("TripBurnout", Did.At); Fx.Ring(Did.At, 1600.f, Fire, .5f); }
	}
	else if (Runs == "DJCoconut" && bNow) { Every = .85f; ++TripSpecialBeatCount; Bang(Trip, Did.At, 8.f + 4.f * TripSpecialBeatCount, 50.f, .3f, TripSpecialBeatCount % 2 ? Pink : Gold, 500.f); Trip.Noise("SpeakerLoud", Did.At, 1.f, 1.15f - .05f * TripSpecialBeatCount); }
	else if (Runs == "TinaTorque") // four wrenches go round the car
	{
		Turned += 5.5f * Dt;
		for (int32 i = 0; i < 4; ++i)
		{
			const FVector2f P = Did.C + Turn(FVector2f(1.f, 0.f), Turned + i * UE_PI * .5f) * 950.f;
			Fx.Star(Ground(Trip, P, 110.f), FMath::RadiansToDegrees(Turned) * 3.f, 1.2f, true); Fx.Disc(Ground(Trip, P, 18.f), 240.f, Steel, .3f);
		}
		if (bNow) { Every = .28f; for (FSurfer* S : Crowd.Gather(Did.C, 1250.f)) if (!S->bDead) { const FVector2f Out = (S->Flat() - Did.C).GetSafeNormal() * 750.f; Trip.Upgrades().Stunts.Hit(Trip, Trip.Upgrades(), *S, TripLadders::Power(22.f), TripLadders::Power(.2f), "Special", FVector(Out.X, Out.Y, 500.)); } }
	}
	else if (Runs == "Kevin" && bNow) { Every = .45f; Trip.Arms()->FireNow(); Fx.Burst(Did.At + FVector(0, 0, 160), 6, 1.f, Gold, Pink, 1.5f); }
	else if (Runs == "ScaredyCrow") // everybody has to look at the thing by the road
	{
		FTripPush::Pull(Trip, Spot, 3800.f, 1500.f, Dt);
		const FVector P = Ground(Trip, Spot, 0.f);
		Fx.Snowman(P, float(Crowd.Clock()) * 60.f, 1.6f); Fx.Disc(P + FVector(0, 0, 18), 3800.f, Violet, .07f);
		if (bLast) { Bang(Trip, P, 15.f, 170.f, 1.f, Violet, 1200.f); Fx.Splash(P, 2.2f, EFxLook::Snow); Trip.Noise("GlareHorn", P, 1.f, 1.2f); }
	}
	else if (Runs == "BellaForte" && Did.Rams && bNow) { Every = .2f; Bang(Trip, Did.At, 8.f, 55.f, .5f, Pink, 800.f); Trip.Noise("PianoHighNote", Did.At, .7f, 1.f + .1f * (TripSpecialBeatCount++ % 6)); }
	else if (Runs == "CaptainJetlag" && bNow) { Every = .4f; for (FSurfer* S : Crowd.Gather(Did.C, 7000.f)) if (!S->bDead) Crowd.Chill(*S, S->Info->bBoss ? .45f : .8f, 1.f); }
	else if (Runs == "AuntieGravity" && bNow) // stars fall on the biggest ones
	{
		Every = .25f; FSurfer* Most = nullptr;
		for (FSurfer* S : Crowd.Gather(Did.C, 4200.f)) if (!S->bDead && (!Most || S->Health > Most->Health) && !Push.Laters.ContainsByPredicate([S](const FTripPush::FLater& L) { return FVector2f::DistSquared(L.At, S->Flat()) < FMath::Square(350.f); })) Most = S;
		FTripPush::FLater L; L.Of = "Special"; L.Wait = .45f; L.At = Most ? Most->Flat() + FVector2f(Most->Vel.X, Most->Vel.Y) * .45f : Did.C + Turn(Did.Way, Dice.FRand() * 6.28f) * 1500.f;
		L.Metres = 7.f; L.Flat = 130.f; L.Share = .8f; L.Color = Violet; L.bFalls = true; L.Look = EFxLook::Heat; L.Sound = "TripStarFalls"; Push.Laters.Add(L);
	}
	if (bLast) Runs = FName();
}
