// The first trip's tips: their words, and which of them is on the screen when. See TripTips.h.
#include "TripTips.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "LootField.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "TripCards.h"
#include "TripSettings.h"

namespace
{
	/** Long enough to read twice. */
	constexpr float Longest = 9.f, Enough = 5.f;

	/** The most urgent one first. Behind these come the stunts, one for each. */
	const TArray<FName>& Basics() { static const TArray<FName> All = { "Fix", "Chest", "Drive", "Star", "Trick", "Special", "Boss" }; return All; }

	TArray<FName> All()
	{
		TArray<FName> Out = Basics();
		for (const FTripPart& P : TripCards::All()) if (P.Kind == ETripCard::Stunt) Out.Add(P.Name);
		return Out;
	}

	EAct KeyOf(FName Stunt)
	{
		if (Stunt == "SidewaysSplash" || Stunt == "Doughnut") return EAct::Drift;
		if (Stunt == "BatteringRam" || Stunt == "Backfire" || Stunt == "Slipstream") return EAct::Boost;
		return Stunt == "FlipBombs" ? EAct::Go : EAct::Count;
	}
}

FTripTips::FLine FTripTips::Make(const ARoadTrip& Trip, FName Tip) const
{
	if (Tip == "Drive") return { TEXT("Drive at the surfers"), TEXT("Your car rams them and shoots by itself."), FString() };
	if (Tip == "Star") return { TEXT("The star is your level"), TEXT("Pick up the stars surfers drop. When the bar is full, you choose a card."), TEXT("xp-star") };
	if (Tip == "Fix") return { TEXT("Fix your car"), TEXT("Follow the wrench to a sight and stay there for a few seconds."), TEXT("repair") };
	if (Tip == "Chest") return { TEXT("A chest!"), TEXT("Drive over it. Whatever is inside is yours."), TEXT("chest") };
	if (Tip == "Boss") return { TEXT("The clock"), FString::Printf(TEXT("Beside it is the time until the next boss. Hold out for %d minutes and beat %d of them to win."), FMath::RoundToInt(TripSettings::GoalSeconds / 60.f), TripSettings::BossGoal), TEXT("enemy-boss") };
	if (Tip == "Trick")
	{
		FString What;
		for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows) if (R.Name("Car") == Trip.Trick.CarName()) What = R.Text("TrickWhat");
		return { FString(TEXT("Your car's trick: ")) + Trip.Trick.Title(), What.IsEmpty() ? What : What + TEXT("."), FString(), EAct::Trick };
	}
	if (Tip == "Special") return { FString(TEXT("Your special: ")) + Trip.Meta.Special.Title, Trip.Meta.Special.What + TEXT("."), FString(), EAct::Item1 };
	return { FString(TEXT("Your stunt: ")) + TripCards::Title(Trip.Arms()->Load, Tip), TripCards::What(Trip.Arms()->Load, Tip) + TEXT("."), FLootScreen::Icon(Tip), KeyOf(Tip) };
}

bool FTripTips::Helps(const ARoadTrip& Trip, FName Tip)
{
	const float Time = Trip.News.RoundSeconds;
	if (Tip == "Drive") return Time > .5f;
	if (Tip == "Fix") return Trip.bNeedsFix && !Trip.StopName.IsEmpty();
	if (Tip == "Star") return Trip.News.Kills > 0;
	if (Tip == "Trick") return Time > 30.f && Trip.Trick.Exists() && Trip.Trick.Charge() >= 1.f;
	if (Tip == "Special") return TripSettings::bSpecials && Trip.Meta.Special.IsReady();
	if (Tip == "Boss") return Time > 70.f && !Trip.bWonTrip;
	if (Tip == "Chest") return Trip.Loot()->Chests().ContainsByPredicate([&](const FChest& C) { return C.bLanded && !C.bLeaving && FVector::Dist2D(C.At, Trip.Car()->GetActorLocation()) < 9000.; });
	return Trip.Meta.Stunt(Tip) > 0;
}

bool FTripTips::HoldsJobs(const ARoadTrip& Trip) { return bOn && Trip.News.RoundSeconds < 150.f && Trip.Trick.Exists() && !WasTold("Trick"); }

bool FTripTips::IsDone(const ARoadTrip& Trip, FName Tip)
{
	if (Tip == "Drive") return Trip.News.Kills >= 10;
	if (Tip == "Star") return Trip.Rank > 2;
	if (Tip == "Trick") return Trip.Trick.Used > 0;
	if (Tip == "Special") return Trip.Meta.Special.Used > 0;
	if (Tip == "Chest") return Trip.Loot()->Opened > 0;
	if (Tip == "Boss") return false;
	if (Tip == "Fix") return Trip.bNeedsFix && Trip.StopHeld > 1.f;
	const FTripStunts& Did = Trip.Meta.Stunts;
	return Tip == "Snowball" ? Did.Snow > .3f : Tip == "BunnyHop" ? Did.Hops > 0 : Trip.Arms()->Dealt.Contains(Tip);
}

void FTripTips::Step(const ARoadTrip& Trip, float Dt, bool bRoom)
{
	const TArray<FName> Tips = All();
	if (bShowNext)
	{
		bShowNext = false; Example = 8.f; Up = NAME_None;
		Line = Make(Trip, Tips[Next++ % Tips.Num()]);
	}
	if (Example > 0.f) { if ((Example -= Dt) <= 0.f) Line = FLine(); return; }
	if (!Up.IsNone())
	{
		Seen += Dt;
		float& Long = Told.FindOrAdd(Up); Long += Dt;
		const bool bDone = IsDone(Trip, Up);
		// Somebody who had no time to read it gets it again, unless it's clear that they know.
		// Events cut in all the time, so the short looks add up.
		if (bDone || Seen >= Enough || Long >= Longest) Tell(Up);
		if (bOn && bRoom && !(bDone && Seen >= 1.5f) && Seen < Longest) return;
		Up = NAME_None; Line = FLine(); Pause = 2.f;
		return;
	}
	if (!bOn || !bRoom || (Pause -= Dt) > 0.f) return;
	for (const FName Tip : Tips)
	{
		if (WasTold(Tip)) continue;
		if (IsDone(Trip, Tip)) { Tell(Tip); continue; }
		if (!Helps(Trip, Tip)) continue;
		Line = Make(Trip, Tip);
		if (Line.IsEmpty()) { Tell(Tip); continue; }
		Up = Tip; Seen = 0.f;
		return;
	}
}

bool FTripTips::WasTold(FName Tip) { return FGameSettings::Get().WasTold(*(TEXT("Trip") + Tip.ToString())); }
void FTripTips::Tell(FName Tip, bool bWas) { FGameSettings::Get().Tell(*(TEXT("Trip") + Tip.ToString()), bWas); }
void FTripTips::ForgetAll() { for (const FName Tip : All()) Tell(Tip, false); }
TArray<FName> FTripTips::Names() { return All(); }
int32 FTripTips::Count() { return All().Num(); }
int32 FTripTips::Known() { int32 N = 0; for (const FName Tip : All()) N += WasTold(Tip); return N; }
