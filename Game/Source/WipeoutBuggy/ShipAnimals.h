#pragma once

#include "FxField.h"
#include "ShipCompany.h"
#include "TankHats.h"

/**
 * The cruise ship's animals, only to look at: penguins who booked the other pole, pelicans who help themselves at the buffet, and dolphins dressed for dinner.
 * Penguins slide on their bellies when the deck leans or the car comes. Nobody here stops a car or a shot. Their places are in data/map_zones.csv, the models in art/map-ship/animals.
 */
class FShipAnimals : public FShipCompany
{
public:
	/** By hand: all penguins slide and all pelicans fly up. */
	void Startle() { bStartle = true; }
	int32 Sliding() const { int32 N = 0; for (const FPenguin& P : Penguins) N += P.Mood == EMood::Slides; return N; }
	/** For a test that counts them: everybody sits, and nobody takes off alone for a minute. */
	void SettlePelicans() { for (FPelican& P : Pelicans) { P.Air = -1.f; P.Rest = 60.f; } }
	int32 Flying() const { int32 N = 0; for (const FPelican& P : Pelicans) N += P.Air >= 0.f; return N; }
	FVector PenguinAt() const { return Penguins.Num() ? OnGround(Penguins[0].At) : FVector::ZeroVector; }

	/** The next three dolphins jump at once. */
	void JumpNow() { DolphinClock = (FMath::FloorToInt(DolphinClock / LeapEvery) + 1) * LeapEvery; }
	/** Where pelican i really is right now, on its place or in the air. */
	FVector PelicanAt(int32 i) const { return !Pelicans.IsValidIndex(i) ? FVector::ZeroVector : Pelicans[i].Air < 0.f ? OnGround(Pelicans[i].At) : Flight(Pelicans[i], Pelicans[i].Air); }
	bool IsPelicanFree(int32 i) const { return Pelicans.IsValidIndex(i) && IsFree(Pelicans[i].At, 0.f); }
	/** All of the ship's company and animals are loaded. The game fetches them over many pictures. */
	bool IsLoaded() const { for (const FName N : { FName("Penguin"), FName("Pelican"), FName("Dolphin"), FName("Quartet"), FName("Buffet") }) if (!Shows(N)) return false; return true; }
	FVector DolphinAt() const { return Swims(1, .5f); }
	int32 Jumping() const { int32 N = 0; for (int32 i = 0; i < Dolphins; ++i) N += Leap(i, DolphinClock) >= 0.f; return N; }

	/** Only a real defeat of the kite captain wins the silver dome. He comes halfway through a round, so it is counted at once and kept with a saved round. */
	virtual void Beaten(const FSurfer& S) override { if (CanEarn() && S.Info->Name == "KiteCaptain") FTankHats::Add("ShipCaptain"); }

protected:
	/** Test drives and robots win no hats. */
	bool CanEarn() const { return !Round().bQuiet && !Round().IsOver() && (FTankHats::bAlways || (Round().HasSetup() && Buggy() && !Buggy()->bAutoDrive)); }

	inline static const FMapValue PenguinCount{ TEXT("Ship"), TEXT("Penguins") }, PelicanCount{ TEXT("Ship"), TEXT("Pelicans") }, ShowDolphins{ TEXT("Ship"), TEXT("Dolphins") }, AnimalsShy{ TEXT("Ship"), TEXT("AnimalsShy") };
	static int32 HowMany(const FMapValue& N, int32 Most) { return FMath::Clamp(FMath::RoundToInt(N.Get()), 0, Most); }

	void KeepAnimals(FMapKeep& K)
	{
		K(TEXT("dolphinClock"), DolphinClock, 0.f); K(TEXT("startle"), bStartle);
		K(TEXT("wantPenguins"), WantPenguins, 0, 24); K(TEXT("wantPelicans"), WantPelicans, 0, 5);
		K.List(TEXT("penguins"), Penguins, [](FMapKeep& One, FPenguin& P)
		{
			if (One.Reads()) P.Home = P.At = P.To = FVector2f::ZeroVector;
			int32 Mood = int32(P.Mood);
			One(TEXT("mood"), Mood, 0, int32(EMood::Rises));
			if (One.Reads()) P.Mood = EMood(Mood);
			One(TEXT("home"), P.Home); One(TEXT("reach"), P.Reach, 0.f, 1e5f);
			One(TEXT("at"), P.At); One(TEXT("to"), P.To); One(TEXT("vel"), P.Vel);
			One(TEXT("yaw"), P.Yaw); One(TEXT("clock"), P.Clock, 0.f); One(TEXT("left"), P.Left);
		}, 24);
		K.List(TEXT("pelicans"), Pelicans, [](FMapKeep& One, FPelican& P)
		{
			if (One.Reads()) P.At = FVector2f::ZeroVector;
			One(TEXT("at"), P.At); One(TEXT("yaw"), P.Yaw); One(TEXT("clock"), P.Clock, 0.f);
			One(TEXT("rest"), P.Rest); One(TEXT("air"), P.Air, -1.f, 1.f);
			One(TEXT("turn"), P.Turn, -1.f, 1.f); One(TEXT("way"), P.Way);
		}, 5);
	}

	void NewAnimals()
	{
		Penguins.Reset(); Pelicans.Reset(); bStartle = false; DolphinClock = 0.f;
		WantPenguins = HowMany(PenguinCount, 24); WantPelicans = HowMany(PelicanCount, 5);
		for (FPropMemo& M : DolphinMemo) M = FPropMemo();
		const TArray<const FMapZone*> Groups = FMapTables::Zones("Ship", "Penguins"), Perches = FMapTables::Zones("Ship", "Pelican");
		const int32 Birds = Groups.Num() ? WantPenguins : 0;
		for (int32 i = 0; i < Birds; ++i)
		{
			FPenguin& P = Penguins.AddDefaulted_GetRef();
			const FMapZone& Z = *Groups[i % Groups.Num()];
			P.Home = Z.At; P.Reach = Z.Width * .5f; P.At = P.To = Around(P); P.Yaw = Dice.FRandRange(-180.f, 180.f); P.Clock = Dice.FRandRange(0.f, 6.f); P.Left = Dice.FRandRange(1.f, 7.f);
		}
		for (int32 i = 0; i < FMath::Min(Perches.Num(), WantPelicans); ++i)
		{
			FPelican& P = Pelicans.AddDefaulted_GetRef();
			P.At = Perches[i]->At; P.Yaw = Dice.FRandRange(-180.f, 180.f); P.Clock = Dice.FRandRange(0.f, 7.f); P.Rest = Dice.FRandRange(20.f, 60.f);
		}
	}

	void StepAnimals(float Dt, float Angle, const FVector2f& Pull)
	{
		if (Dt <= 0.f) return;
		// The numbers can change in F1 at any time.
		if (WantPenguins != HowMany(PenguinCount, 24) || WantPelicans != HowMany(PelicanCount, 5)) NewAnimals();
		const ABuggyPawn* C = Buggy();
		const FVector Car_ = C ? C->GetActorLocation() : FVector(1e7);
		const FVector2f CarAt(Car_.X, Car_.Y);
		const float Shy = AnimalsShy.Get() * 100.f;
		const bool bAll = bStartle;
		bStartle = false;
		for (FPenguin& P : Penguins)
		{
			P.Clock += Dt; P.Left -= Dt;
			const FVector2f Away = P.At - CarAt;
			const bool bNear = bAll || Away.SizeSquared() < Shy * Shy;
			switch (P.Mood)
			{
			case EMood::Stands:
			case EMood::Walks:
				if (bNear || FMath::Abs(Angle) > 3.5f)
				{
					P.Mood = EMood::Slides; P.Clock = 0.f; P.Left = Dice.FRandRange(2.5f, 4.f);
					P.Vel = bNear ? Away.GetSafeNormal() * Dice.FRandRange(1000.f, 1500.f) : FVector2f(Dice.FRandRange(-60.f, 60.f), -FMath::Sign(Angle) * 150.f);
					// The sleepy penguin among the tank's hats is won by whoever makes many of them slide.
					if (bNear && !bAll && CanEarn()) FTankHats::Add("PenguinsSlid");
					break;
				}
				if (P.Mood == EMood::Walks)
				{
					const FVector2f Way = P.To - P.At;
					const float Far = Way.Size();
					if (Far < 20.f || P.Left < 0.f) { P.Mood = EMood::Stands; P.Left = Dice.FRandRange(3.f, 9.f); break; }
					TurnTo(P.Yaw, Way, 240.f * Dt);
					const FVector2f New = P.At + Way / Far * FMath::Min(110.f * Dt, Far);
					if (IsFree(New, 0.f)) P.At = New; else P.Left = -1.f;
				}
				else if (P.Left < 0.f) { P.Mood = EMood::Walks; P.To = Around(P); P.Left = 60.f; }
				break;
			case EMood::Slides:
				SlideOn(P.At, P.Vel, Pull * 2.2f, .035f, .22f, Dt);
				TurnTo(P.Yaw, P.Vel, 500.f * Dt);
				if (bNear && P.Clock > .8f && Away.SizeSquared() < FMath::Square(600.f)) { P.Vel = Away.GetSafeNormal() * 1300.f; P.Clock = .4f; P.Left = 3.f; }
				if (P.Left < 0.f && FMath::Abs(Angle) < 2.f) { P.Vel *= FMath::Exp(-2.5f * Dt); if (P.Vel.Size() < 120.f) { P.Mood = EMood::Rises; P.Clock = 0.f; } }
				break;
			case EMood::Rises:
				if (P.Clock > .6f) { P.Mood = EMood::Walks; P.To = Around(P); P.Left = 60.f; }
				break;
			}
		}
		for (FPelican& P : Pelicans)
		{
			P.Clock += Dt;
			if (P.Air >= 0.f)
			{
				P.Air += Dt / FlightSeconds;
				if (P.Air >= 1.f) { P.Air = -1.f; P.Rest = Dice.FRandRange(25.f, 70.f); P.Yaw = P.Way - 90.f * P.Turn; }
				continue;
			}
			const FVector2f Away = P.At - CarAt;
			if (bAll || Away.SizeSquared() < Shy * Shy * 1.7f || (P.Rest -= Dt) < 0.f)
			{
				// A round trip, out over the sea first and back to the same place.
				P.Air = 0.f; P.Turn = Dice.FRand() < .5f ? 1.f : -1.f;
				P.Way = FMath::RadiansToDegrees(FMath::Atan2(P.At.Y, P.At.X * .3f));
				if (Away.SizeSquared() < 5000.f * 5000.f) Round().Noise("GooseFlaps", OnGround(P.At, 200.f), .4f, .8f);
			}
		}
		DolphinClock += Dt;
		if (!ShowDolphins.On() || !Shows("Dolphin")) return;
		for (int32 i = 0; i < Dolphins; ++i)
		{
			const float Was = Leap(i, DolphinClock - Dt), Is = Leap(i, DolphinClock);
			if ((Was < 0.f) == (Is < 0.f)) continue;
			const FVector At = Swims(i, Is < 0.f ? 1.f : 0.f);
			if (FVector::DistSquared2D(At, Car_) < FMath::Square(22000.)) Round().Fx()->Splash(FVector(At.X, At.Y, 10.), 2.2f, EFxLook::Water, FVector::ZeroVector, 0.f);
		}
	}

	void DrawAnimals()
	{
		static const FName Penguin("Penguin"), Pelican("Pelican"), Dolphin("Dolphin");
		if (Shows(Penguin)) for (FPenguin& P : Penguins)
		{
			if (!Near(P.At, 20000.f)) continue;
			const float T = P.Clock;
			const FName Clip = P.Mood == EMood::Stands ? "Penguin_Idle" : P.Mood == EMood::Walks ? "Penguin_Walk" : P.Mood == EMood::Rises ? "Penguin_Rise" : T < .4f ? "Penguin_Flop" : "Penguin_Slide";
			Art().Put(Penguin, FTransform(FPropArt::Facing(P.Yaw), OnGround(P.At), FVector(1.45)), Clip, T, &P.Memo);
		}
		if (Shows(Pelican)) for (FPelican& P : Pelicans)
		{
			if (!Near(P.At, 24000.f)) continue;
			if (P.Air < 0.f) { Art().Put(Pelican, FTransform(FPropArt::Facing(P.Yaw), OnGround(P.At), FVector(PelicanSize)), "Pelican_Idle", P.Clock, &P.Memo); continue; }
			const FVector Now_ = Flight(P, P.Air), Soon = Flight(P, FMath::Min(P.Air + .01f, 1.f)), Way = P.Air < .985f ? Soon - Now_ : Now_ - Flight(P, P.Air - .01f);
			const FRotator R = Way.Rotation();
			const bool bBeats = P.Air < .35f || P.Air > .9f;
			Art().Put(Pelican, FTransform(FRotator(FMath::Clamp(R.Pitch, -30., 30.), R.Yaw, 18.f * P.Turn).Quaternion() * FPropArt::Facing(0.f), Now_, FVector(PelicanSize)), bBeats ? "Pelican_Fly" : "Pelican_Glide", P.Clock, &P.Memo);
		}
		if (ShowDolphins.On() && Shows(Dolphin)) for (int32 i = 0; i < Dolphins; ++i)
		{
			const float K = Leap(i, DolphinClock);
			if (K < 0.f) continue;
			const FVector At = Swims(i, K);
			if (!Near(FVector2f(At.X, At.Y), 32000.f)) continue;
			const FRotator R = (Swims(i, K + .01f) - At).Rotation();
			Art().Put(Dolphin, FTransform(R.Quaternion() * FPropArt::Facing(0.f), At, FVector(2.8)), "Dolphin_Leap", DolphinClock + i * .3f, &DolphinMemo[i]);
		}
	}

private:
	enum class EMood : uint8 { Stands, Walks, Slides, Rises };
	struct FPenguin { FVector2f Home, At, To, Vel = FVector2f::ZeroVector; float Reach = 0.f, Yaw = 0.f, Clock = 0.f, Left = 0.f; EMood Mood = EMood::Stands; FPropMemo Memo; };
	/** Air: 0 to 1 on a round trip, below 0 on its place. Way: where it flies first. */
	struct FPelican { FVector2f At; float Yaw = 0.f, Clock = 0.f, Rest = 0.f, Air = -1.f, Turn = 1.f, Way = 0.f; FPropMemo Memo; };
	/** Big enough to be seen from the car on the road beside them. */
	static constexpr float PelicanSize = 2.2f;
	static constexpr float FlightSeconds = 16.f, LeapSeconds = 3.4f, LeapEvery = 12.f;
	static constexpr int32 Dolphins = 6;

	static void TurnTo(float& Yaw, const FVector2f& Way, float Most) { if (Way.SizeSquared() > 1.f) Yaw = FMath::FixedTurn(Yaw, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)), Most); }

	FVector2f Around(const FPenguin& P)
	{
		for (int32 i = 0; i < 6; ++i)
		{
			const float A = Dice.FRandRange(0.f, 2.f * PI), R = P.Reach * FMath::Sqrt(Dice.FRand());
			const FVector2f At = P.Home + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
			if (IsFree(At, 0.f)) return At;
		}
		return P.Home;
	}

	/** A circle that begins and ends on its place. */
	FVector Flight(const FPelican& P, float K) const
	{
		const double W = FMath::DegreesToRadians(P.Way), A = K * 2. * PI * P.Turn;
		const FVector2D Out(FMath::Cos(W), FMath::Sin(W));
		const FVector2D Off = Out * 3800. - Out.GetRotated(FMath::RadiansToDegrees(A)) * 3800.;
		const double Up = FMath::SmoothStep(0., .3, (double)K) * FMath::SmoothStep(0., .3, 1. - K);
		return FVector(P.At.X + Off.X, P.At.Y + Off.Y, High(P.At) + 1300. * Up);
	}

	/** How far dolphin i is on its leap, or below 0 while it's under water. Three on each side, one shortly after the other. */
	static float Leap(int32 i, float T)
	{
		const float In = FMath::Fmod(T + LeapEvery * 2.f - (i % 3) * .55f - (i / 3) * 5.f, LeapEvery);
		return In < LeapSeconds ? In / LeapSeconds : -1.f;
	}
	FVector Swims(int32 i, float K) const
	{
		// Somewhere else along the ship every time, always towards the bow, and high enough to look over the rail.
		const int32 Turn = FMath::FloorToInt((DolphinClock + LeapEvery * 2.f - (i / 3) * 5.f) / LeapEvery);
		const float X = FMath::Fmod(Turn * 137.f + (i / 3) * 90.f, 340.f) - 190.f - (i % 3) * 7.f;
		const FVector2f At = ToGame(X + 52.f * K, (i / 3 ? -1.f : 1.f) * (206.f + (i % 3) * 7.f));
		return FVector(At.X, At.Y, 2600. * 4. * K * (1. - K) - 150.);
	}

	TArray<FPenguin> Penguins;
	TArray<FPelican> Pelicans;
	FPropMemo DolphinMemo[Dolphins];
	float DolphinClock = 0.f;
	int32 WantPenguins = 0, WantPelicans = 0;
	bool bStartle = false;
};
