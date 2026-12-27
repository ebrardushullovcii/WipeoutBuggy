#include "CrowdArrow.h"
#include "Crowd.h"
#include "RoundGame.h"

namespace CrowdArrowRules
{
	/** A crowd is whoever fits into this circle, in cm. The squares for finding it are half as wide. */
	constexpr float Reach = 4000.f, Square = 2500.f;
	/** Seconds between two looks, and how long the car has to be alone before the arrow comes. */
	constexpr float Pause = .2f, AloneFor = 1.f;
	/** This many near the car are always enough, however big the crowds are. */
	constexpr int32 Plenty = 8;
	/** Another crowd has to be this much bigger before the arrow turns to it. */
	constexpr float Bigger = 1.3f;
	/** Of crowds that are nearly as big, the closest one counts: this far away, in cm, one is worth a quarter less. */
	constexpr float Far = 40000.f;

	/** The boss has an arrow of its own, and whoever is on your team or under the sand can't be hit. */
	static bool Counts(const FSurfer& S) { return !S.bDead && !S.bOurs && !S.bUnder && !S.Info->bBoss; }
	static float Worth(int32 Heads, const FVector2f& At, const FVector2f& Car) { return Heads * FMath::Lerp(1.f, .75f, FMath::Min(FVector2f::Distance(At, Car) / Far, 1.f)); }
}

int32 FCrowdArrow::Around(const ACrowd& Crowd, FVector2f& Spot)
{
	FVector2f Sum = FVector2f::ZeroVector;
	int32 Many = 0;
	for (const FSurfer& S : Crowd.Surfers)
		if (const FVector2f D = S.Flat() - Spot; D.SizeSquared() < FMath::Square(CrowdArrowRules::Reach) && CrowdArrowRules::Counts(S)) { Sum += D; ++Many; }
	if (Many) Spot += Sum / float(Many);
	return Many;
}

void FCrowdArrow::Look(const ACrowd& Crowd, const FVector2f& Car)
{
	using namespace CrowdArrowRules;
	Squares.Reset();
	for (const FSurfer& S : Crowd.Surfers)
		if (Counts(S)) ++Squares.FindOrAdd(FIntPoint(FMath::FloorToInt32(S.Pos.X / Square), FMath::FloorToInt32(S.Pos.Y / Square)));
	// Each square together with its eight neighbours
	FVector2f Best = FVector2f::ZeroVector;
	float Most = 0.f;
	for (const TPair<FIntPoint, int32>& One : Squares)
	{
		int32 Many = 0;
		FVector2f Sum = FVector2f::ZeroVector;
		for (int32 X = -1; X <= 1; ++X)
			for (int32 Y = -1; Y <= 1; ++Y)
			{
				const FIntPoint Key = One.Key + FIntPoint(X, Y);
				if (const int32* Here = Squares.Find(Key)) { Many += *Here; Sum += FVector2f(Key.X + .5f, Key.Y + .5f) * float(*Here); }
			}
		const FVector2f Middle = Sum * (Square / float(Many));
		if (const float Value = Worth(Many, Middle, Car); Value > Most) { Most = Value; Best = Middle; }
	}
	const int32 Rival = Most > 0.f ? Around(Crowd, Best) : 0;
	// It walks with its crowd, and only turns to another one that is clearly bigger.
	const int32 Mine = Heads ? Around(Crowd, Where) : 0;
	Heads = Mine;
	if (Rival && (!Mine || Worth(Rival, Best, Car) > Worth(Mine, Where, Car) * Bigger)) { Where = Best; Heads = Rival; }
}

bool FCrowdArrow::HasCompany(const ACrowd& Crowd, const FVector2f& Car)
{
	using namespace CrowdArrowRules;
	int32 Close = 0;
	if (Crowd.AnyNear(Car, Near * 100.f, [&Close](const FSurfer& S) { return S.Info->bBoss || ++Close >= Plenty; })) return true;
	Look(Crowd, Car);
	// A straggler or two don't hide the way to eighty others.
	return Close >= FMath::Clamp(FMath::CeilToInt32(Heads * Share), 1, Plenty);
}

int32 FCrowdArrow::AtTank(const ACrowd& Crowd)
{
	int32 Attackers = 0;
	for (const FSurfer& S : Crowd.Surfers)
		if (CrowdArrowRules::Counts(S) && S.Mood == ESurferMood::HitTank) ++Attackers;
	return Attackers;
}

bool FCrowdArrow::CanSearch(const ARoundGame& Round)
{
	const ACrowd& Crowd = *Round.Crowd();
	if (!bOn || Round.GetPhase() != ERoundPhase::Fighting || Round.QueueLeft() || Crowd.Alive() > LastFew || !Crowd.Alive()) return false;
	// Never send the driver to find the same surfers already marked at a target.
	return !AtTank(Crowd) && !RecentHit(Crowd.Clock(), Round.News.TowerHit);
}

void FCrowdArrow::Step(const ARoundGame& Round, const FVector& Car, float Dt)
{
	using namespace CrowdArrowRules;
	if (!CanSearch(Round)) { if (Heads || Alone || !bCompany || Alpha) Reset(); return; }
	const ACrowd& Crowd = *Round.Crowd();
	Alone = bCompany ? 0.f : Alone + Dt;
	if ((Wait -= Dt) <= 0.f)
	{
		Wait = Pause;
		bCompany = HasCompany(Crowd, FVector2f(Car.X, Car.Y));
		if (bCompany) Alone = 0.f;
	}
	const bool bShow = !bCompany && Alone >= AloneFor && Heads > 0;
	Alpha = FMath::FInterpConstantTo(Alpha, bShow ? 1.f : 0.f, Dt, 5.f);
	// Once it's gone, the next one may point anywhere.
	if (bCompany && Alpha <= 0.f) Heads = 0;
}
