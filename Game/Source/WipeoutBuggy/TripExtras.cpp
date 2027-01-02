// The pieces of Road Trip that have a file of their own. See TripExtras.h.
#include "TripExtras.h"
#include "Dom/JsonObject.h"
#include "RoadTrip.h"
#include "SignKit.h"

const TArray<FTripExtra*>& TripExtras::All()
{
	static const TArray<FTripExtra*> Those = { &TheTripLadders(), &TheTripDares(), &TheTripDaily(), &TheTripDetours(), &TheTripVacation(), &TheTripLaps(), &TheTripSecrets(), &TheTripDeals(), &TheTripCurios(), &TheTripCurios2(), &TheTripScrapbook(), &TheTripRecipes(), &TheTripOwnRoute(), &TheTripFreight(), &TheTripHabits(), &TheTripTrims(), &TheTripBossPhotos(), &TheTripPacking(), &TheTripSquads() };
	return Those;
}

void TripExtras::Start(ARoadTrip& Trip) { for (FTripExtra* X : All()) X->Start(Trip); }
void TripExtras::Step(ARoadTrip& Trip, float Dt) { for (FTripExtra* X : All()) X->Step(Trip, Dt); }
void TripExtras::Draw(ARoadTrip& Trip, float Dt) { for (FTripExtra* X : All()) X->Draw(Trip, Dt); }
void TripExtras::BossDown(ARoadTrip& Trip, FName Who) { for (FTripExtra* X : All()) X->BossDown(Trip, Who); }
void TripExtras::End(ARoadTrip& Trip) { for (FTripExtra* X : All()) X->End(Trip); }
void TripExtras::Leave() { for (FTripExtra* X : All()) X->Leave(); }
void TripExtras::Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) { for (const FTripExtra* X : All()) X->Stats(Trip, Put); }
namespace
{
	float NextLeft = 82.f, NextRight = 28.f;
	TArray<FBox2f> Boxes;
	float Place(float& Next, float High) { const float At = Next; Next += High + 10.f; return At; }
}
void TripExtras::Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H, float Left, float Right)
{
	NextLeft = Left; NextRight = Right; Boxes.Reset();
	for (FTripExtra* X : All()) X->Paint(P, Trip, W, H);
}
float TripExtras::PlaceLeft(float High) { return Place(NextLeft, High); }
float TripExtras::PlaceRight(float High) { return Place(NextRight, High); }
void TripExtras::Cover(FVector2f At, FVector2f Size) { Boxes.Add(FBox2f(At, At + Size)); }
const TArray<FBox2f>& TripExtras::Covered() { return Boxes; }

bool TripExtras::Allows(FName Card)
{
	for (const FTripExtra* X : All()) if (!X->Allows(Card)) return false;
	return true;
}

void TripExtras::Keep(FJsonObject& Out)
{
	const TSharedRef<FJsonObject> Each = MakeShared<FJsonObject>();
	for (const FTripExtra* X : All())
	{
		const TSharedRef<FJsonObject> Own = MakeShared<FJsonObject>();
		X->Keep(*Own);
		if (Own->Values.Num()) Each->SetObjectField(X->Name().ToString(), Own);
	}
	Out.SetObjectField(TEXT("extras"), Each);
}

void TripExtras::Resume(ARoadTrip& Trip, const FJsonObject& From)
{
	static const FJsonObject Nothing;
	const TSharedPtr<FJsonObject>* Each = nullptr;
	const bool bAny = From.TryGetObjectField(TEXT("extras"), Each);
	for (FTripExtra* X : All())
	{
		const TSharedPtr<FJsonObject>* Own = nullptr;
		X->Resume(Trip, bAny && (*Each)->TryGetObjectField(X->Name().ToString(), Own) ? **Own : Nothing);
	}
}

FTripTilePage* TripExtras::Page(ETripShelf Shelf)
{
	for (FTripExtra* X : All()) if (FTripTilePage* Page = X->Page(Shelf)) return Page;
	return nullptr;
}
