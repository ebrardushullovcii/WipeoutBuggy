// The storm tide on the coast: the moon who judges the surfing, waves with surfers on them, his popcorn, and Barry the barometer. The guide is docs/water-shows.md.
#include "StormTide.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/ExponentialHeightFog.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "MapForces.h"
#include "MapKeep.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "TankHats.h"
#include "TunePanel.h"
#include "ViewCull.h"
#include "WaterClock.h"

namespace StormFacts
{
	// ---- from art/map-coast/pieces/storm-tide/storm-tide.json, in metres and in Blender's axes
	static const FVector2D MoonNear(379., 577.), MoonLooks(20., 200.);
	static constexpr double FarAway = 1500., FarBelow = 114.;
	static const FVector2D BarryAt(41.5, 82.);
	static constexpr float BarryTurn = -22.f;
	/** His bucket, where the popcorn starts: so far from the middle of him, to the side and up, at the size he usually has. */
	static const FVector Bucket(281., 587., 77.);

	// ---- seconds
	static constexpr float SlideFrom = 1.f, SlideTo = 12.f, LeaveFrom = 3.f, LeaveTo = 13.f, LaughAt = 1.5f;
	/** The surfers are let go at picture 9 of the breaking wave, and it's gone after 40. */
	static constexpr float LetGoAt = 8.f / 30.f, BreakLasts = 40.f / 30.f;
	static constexpr float PopLies = 25.f, SolidWithin = 6000.f;
	/** From the middle of a wave to the ends of what the wheels feel. */
	static constexpr float SolidLong = 1075.f, SolidWide = 1800.f;
	/** The slaps that make the popcorn jump, in the clip Cheese_Laugh. */
	static constexpr float Slaps[3] = { 15.f / 30.f, 28.f / 30.f, 41.f / 30.f };

	static const FName Seat[16] = { "seat_01", "seat_02", "seat_03", "seat_04", "seat_05", "seat_06", "seat_07", "seat_08", "seat_09", "seat_10", "seat_11", "seat_12", "seat_13", "seat_14", "seat_15", "seat_16" };
	static const FName Cards[8] = { "Score3", "Score4", "Score5", "Score6", "Score7", "Score8", "Score9", "Score10" };
	static const FName Corn[3] = { "GiantPopcorn1", "GiantPopcorn2", "GiantPopcorn3" };
	static const FName SkyNames[3] = { "Horizon", "Middle", "Top" };
	static const FLinearColor Night(.03f, .06f, .20f), NightHaze(.10f, .17f, .36f);
}

using namespace StormFacts;

void AStormTide::Prepare()
{
	for (const FDataRow& R : FGameData::Get().Table("storm_lanes").Rows)
	{
		FLane& L = Lanes.AddDefaulted_GetRef();
		L.Road = R.Int("Road") - 1;
		const FVector A = Spot(R.Num("StartX"), R.Num("StartY"), 0.), B = Spot(R.Num("ShoreX"), R.Num("ShoreY"), 0.);
		L.Start = FVector2f(A.X, A.Y);
		L.Way = FVector2f(B.X - A.X, B.Y - A.Y);
		L.Long = L.Way.Size();
		L.Way = L.Way.GetSafeNormal();
		L.Yaw = FMath::RadiansToDegrees(FMath::Atan2(L.Way.Y, L.Way.X));
	}
	BarrySpot = Spot(BarryAt.X, BarryAt.Y, 0.);
	BarrySpot.Z = Crowd().GroundHere(FVector2f(BarrySpot.X, BarrySpot.Y));
	// Four of the map's clouds hang right in front of him while he sits here.
	for (UStaticMeshComponent* C : MapPieces([](const FString& N) { return N == TEXT("Cumulus_004") || N == TEXT("Cumulus_005") || N == TEXT("Cumulus_006") || N == TEXT("Cumulus_007"); })) Clouds.Add(C);
	if (TActorIterator<AExponentialHeightFog> It(GetWorld()); It) { Haze = *It; HazeWas = Haze->GetComponent()->FogInscatteringLuminance; }
	for (int32 i = 0; i < 4; ++i) Solid(TEXT("/Game/Art/Props/Show_Col_StormWave.Show_Col_StormWave"));
}

void AStormTide::NewRound()
{
	for (UStaticMeshComponent* C : Solids) Place(C, FTransform::Identity, false);
	if (bCarries && Car) Car->SetPlace(FMapForces());
	bCarries = false;
	Live.Reset(); Pops.Reset(); Waiting.Reset();
	WaveDice.Initialize(int32(uint32(Round->Seed()) * 29u + 13u));
	CheckAt = 0.; NextLane = WaitsFor = 0; Since = Waited = 0.f;
	Swept = PreviewSwept = 0; Card = -1; ToThrow = Thrown = 0;
	Close = CloseFrom = 0.f;
	Play("Cheese_Peek");
	Stage = 0; PopAt = -1.f;
}

int32 AStormTide::PointsFor(int32 SweptCount) { return FMath::Clamp(3 + FMath::FloorToInt32(SweptCount / FMath::Max(Wish.ForPoint, 1.f)), 3, 10); }

void AStormTide::Turned(bool bNowUp)
{
	CloseFrom = Close;
	if (!Wish.bOn) return;
	if (bNowUp)
	{
		Swept = PreviewSwept = Came = Rode = 0; Card = -1; Since = 1000.f; Waited = 0.f;
		Play("Cheese_Come");
		Sound("tide_ooh");
		return;
	}
	DropEverybody();
	Card = Points();
	UE_LOG(LogTemp, Display, TEXT("Storm tide: %d surfers came on %d waves, %d were swept off, %d points"), Rode, Came, Swept, Card);
	if (Swept > PreviewSwept) FTankHats::Cheese = FMath::Max(FTankHats::Cheese, PointsFor(Swept - PreviewSwept));
	Play("Cheese_Score");
	Sound(FName(*FString::Printf(TEXT("tide_score#%d"), Card - 2)));
	Round->News.Trick = Now;
	Round->News.TrickText = FString::Printf(TEXT("The Big Cheese gives you %d points"), Card);
	Round->News.TrickWorth = !Wish.bWaves || !Wish.bSweep ? FString() : Swept == 1 ? FString(TEXT("You swept 1 surfer off a wave")) : FString::Printf(TEXT("You swept %d surfers off their waves"), Swept);
}

void AStormTide::Show(float Dt)
{
	if (!Wish.bOn)
	{
		if (Live.Num() || Waiting.Num()) DropEverybody();
		Pops.Reset();
		Sky(0.f);
		return;
	}
	Moon(Dt);
	Barry(Dt);
	Waves(Dt);
	Popcorn(Dt);
}

// ---------------------------------------------------------------- the moon

FVector AStormTide::MoonAt() const
{
	const FVector2D Out = (MoonNear - MoonLooks).GetSafeNormal();
	const double Way = FMath::Lerp(FarAway, (double)Wish.Near, (double)Close);
	const FVector2D P = MoonLooks + Out * Way;
	return Spot(P.X, P.Y, 0.) + FVector(0, 0, WaterZ() - FarBelow * 100. * (1. - Close) * Wish.Size / 7.);
}

void AStormTide::Moon(float Dt)
{
	Close = bUp ? FMath::Lerp(CloseFrom, 1.f, Smooth((T - SlideFrom) / (SlideTo - SlideFrom))) : FMath::Lerp(CloseFrom, 0.f, Smooth((T - LeaveFrom) / (LeaveTo - LeaveFrom)));
	MoonTime += Dt;
	OohRest = FMath::Max(OohRest - Dt, 0.f);
	const bool bDone = MoonTime >= Art.Seconds("BigCheese", MoonClip);
	if (bUp)
	{
		if (MoonClip == "Cheese_Peek") Play("Cheese_Watch"); // a round that was loaded in the middle of it
		else if (bDone && MoonClip != "Cheese_Watch") Play("Cheese_Watch");
		if (Round->GetPhase() == ERoundPhase::Fighting && T >= Water->GetRise()->Ready && (MunchIn -= Dt) <= 0.f) { MunchIn = 10.f; if (MoonClip == "Cheese_Watch") Sound("tide_munch"); }
	}
	else
	{
		if (bDone && MoonClip == "Cheese_Score") { Play("Cheese_Laugh"); Sound("tide_laughs"); ToThrow = Wish.bPopcorn ? FMath::RoundToInt32(Card * Wish.PerPoint) : 0; Thrown = 0; }
		else if (MoonClip == "Cheese_Laugh")
		{
			// A third of the popcorn jumps with each slap.
			for (int32 i = Thrown; i < 3 && MoonTime >= Slaps[i]; ++i) { Throw(ToThrow / 3 + (i < ToThrow % 3)); Thrown = i + 1; }
			if (bDone) Play("Cheese_Wait");
		}
		else if (bDone && MoonClip != "Cheese_Peek" && MoonClip != "Cheese_Wait") Play(Card < 0 ? FName("Cheese_Peek") : FName("Cheese_Wait"));
	}
	const FVector Where = MoonAt();
	const FVector2D To = FVector2D(Spot(MoonLooks.X, MoonLooks.Y, 0.) - Where);
	const FTransform There(FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))), Where, FVector(Wish.Size));
	Art.Put("BigCheese", There, MoonClip, MoonTime, &MoonMemo);
	// His card shows a figure on the clips that have it. The card itself comes up in the middle of the first one, and the figure with it.
	const FName Figure = Cards[FMath::Clamp(Card, 3, 10) - 3];
	if (Card >= 0 && Art.Has(Figure, MoonClip)) Art.Put(Figure, There, MoonClip, MoonTime, &CardMemo);
	Sky(Close * Wish.Dark);
	const bool bAway = Close > .02f;
	if (bAway != bCloudsAway)
	{
		bCloudsAway = bAway;
		for (const TWeakObjectPtr<UStaticMeshComponent>& C : Clouds) if (C.IsValid()) C->SetVisibility(!bAway);
	}
}

/** The sky and the haze turn dark blue. The light on the island stays. */
void AStormTide::Sky(float Share)
{
	if (FMath::Abs(Share - SkyShown) < (Share <= 0.f || Share >= Wish.Dark ? 1e-4f : .004f)) return;
	if (!SkyLook)
	{
		const TArray<UStaticMeshComponent*> Domes = MapPieces([](const FString& N) { return N == TEXT("SM_SkySphere"); });
		UStaticMeshComponent* C = Domes.IsEmpty() ? nullptr : Domes[0];
		SkyLook = C ? Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) : nullptr;
		if (C && !SkyLook) SkyLook = C->CreateDynamicMaterialInstance(0, C->GetMaterial(0));
		if (SkyLook) for (int32 i = 0; i < 3; ++i) SkyLook->GetVectorParameterValue(FMaterialParameterInfo(SkyNames[i]), SkyWas[i]);
	}
	SkyShown = Share;
	if (SkyLook) for (int32 i = 0; i < 3; ++i) SkyLook->SetVectorParameterValue(SkyNames[i], FMath::Lerp(SkyWas[i], i ? Night : NightHaze, Share));
	if (Haze) Haze->GetComponent()->SetFogInscatteringColor(FMath::Lerp(HazeWas, NightHaze, Share));
}

// ---------------------------------------------------------------- Barry, the barometer in front of the garage

void AStormTide::Barry(float Dt)
{
	const float Step = 30.f / 30.f; // a second for each of his steps
	const FVector& Where = BarrySpot;
	if (!bUp && Card >= 0 && Passes(LeaveTo)) { PopAt = 0.f; SoundAt("barry_deflates", Where); }
	if (PopAt >= 0.f && (PopAt += Dt) > Art.Seconds("Barry", "Barry_Pop")) { PopAt = -1.f; Stage = 0; BarryTime = 0.f; }
	const int32 Left = WavesToGo();
	// SUNNY, BREEZY, UH-OH and BATH TIME: seven, four and one wave before it comes.
	int32 Want = Wish.Stage > 0 ? Wish.Stage - 1 : bUp || Left <= 1 ? 3 : Left <= 4 ? 2 : Left <= 7 ? 1 : 0;
	// He keeps his air until the sea is down again.
	if (Wish.Stage == 0 && !bUp && Card >= 0 && T < LeaveTo) Want = 3;
	BarryTime += Dt;
	if (PopAt < 0.f && Want != Stage && (Want < Stage || Stage == 0 || BarryTime >= Step))
	{
		if (Want > Stage) { ++Stage; SoundAt(FName(*FString::Printf(TEXT("barry_puffs#%d"), Stage)), Where); }
		else Stage = Want;
		BarryTime = Want < Stage ? Step : 0.f;
	}
	const FTransform There(FRotator(0, -BarryTurn, 0).Quaternion(), Where);
	if (PopAt >= 0.f) Art.Put("Barry", There, "Barry_Pop", PopAt);
	else if (Stage == 0) Art.Put("Barry", There, "Barry_Idle", BarryTime);
	else if (Stage == 3 && BarryTime >= Step) Art.Put("Barry", There, "Barry_Hold", BarryTime - Step);
	else Art.Put("Barry", There, "Barry_Puff", (Stage - 1) * Step + FMath::Min(BarryTime, Step));
}

// ---------------------------------------------------------------- the waves

FTransform AStormTide::At(const FWave& W) const
{
	const FLane& L = Lanes[W.Lane];
	const FVector2f P = L.Start + L.Way * W.Gone;
	// It swells up out of the sea, so nobody sees it appear.
	const float Up = Smooth(W.Age / .9f);
	return FTransform(FPropArt::Facing(L.Yaw), FVector(P.X, P.Y, WaterZ() - 500. * (1.f - Up)));
}

void AStormTide::Free(int32 Id)
{
	FSurfer* S = Crowd().Find(Id);
	if (!S) return;
	S->bUnder = false;
	S->FlatUntil = 0;
	if (S->bDead || S->Mood != ESurferMood::Held) return;
	S->StopRest = Now;
	Crowd().LetGo(*S, FVector::ZeroVector, ESurferClip::Run);
}

void AStormTide::DropEverybody()
{
	for (const int32 Id : Waiting) Free(Id);
	Waiting.Reset();
	for (FWave& W : Live) if (!W.bLetGo) LetGo(W);
	Live.Reset();
	for (UStaticMeshComponent* C : Solids) Place(C, FTransform::Identity, false);
	if (bCarries && Car) Car->SetPlace(FMapForces());
	bCarries = false;
}

/** Whoever comes ashore on the road of the next wave gets a place on it, until it's full. All the others walk ashore as in any other wave. */
void AStormTide::Collect(float Dt)
{
	if (!Lanes.IsValidIndex(NextLane)) return;
	Since += Dt; Waited += Dt;
	const int32 Room = FMath::Clamp(FMath::RoundToInt32(Wish.Riders), 1, Seats);
	const int32 Road = Lanes[NextLane].Road;
	if (Dt > 0.f && Waiting.Num() < Room && Now >= CheckAt)
	{
		CheckAt = Now + .1;
		static const FName Plain("Surfer"), Noodles("SurferNoodles"), Kitchen("SurferKitchen"), Leader("SurferLeader");
		TArray<FSurfer>& All = Crowd().Surfers;
		// The newest are at the end.
		for (int32 i = All.Num() - 1; i >= 0 && Waiting.Num() < Room; --i)
		{
			FSurfer& S = All[i];
			// Whoever rides after the car stays on its heels.
			if (S.bDead || S.Road != Road || S.Along > 10.f || S.bUnder || S.bOurs || S.Mood != ESurferMood::Walk) continue;
			const FName Kind = S.Info->Name;
			if (S.Info->bBoss || S.Info->bFlies || S.Info->bHuntsCar || S.Lure || (Kind != Plain && Kind != Noodles && Kind != Kitchen && Kind != Leader)) continue;
			if (!Crowd().Hold(S, 1.f, ESurferClip::Ride, true)) continue;
			Waiting.Add(S.Id);
		}
	}
	// Until it comes nobody sees, finds or hurts them.
	Waiting.RemoveAll([this](int32 Id)
	{
		FSurfer* S = Crowd().Find(Id);
		if (!S || S->bDead || S->Mood != ESurferMood::Held) { if (S) { S->bUnder = false; S->FlatUntil = 0; } return true; }
		S->bUnder = true;
		S->HoldUntil = Now + .5; S->FlatUntil = Now + .5;
		return false;
	});
	if (Since < Wish.Every || Live.Num() >= FMath::RoundToInt32(Wish.Most)) return;
	if (Waiting.Num() >= Room || (Waiting.Num() && Waited >= Wish.Every)) Launch(NextLane);
	else if (Waiting.Num() || Waited < .7f) return;
	// Nobody comes on this road right now, so the next one gets its turn.
	Waited = 0.f;
	NextLane = (NextLane + 1) % Lanes.Num();
}

void AStormTide::Launch(int32 Lane)
{
	FWave& W = Live.AddDefaulted_GetRef();
	W.Lane = Lane; W.bPreview = Water->IsTestRise();
	for (int32 i = 0; i < Solids.Num(); ++i) if (!Live.ContainsByPredicate([i](const FWave& X) { return X.Solid == i; })) { W.Solid = i; break; }
	// The first ones get the high places in front.
	for (int32 i = 0; i < Waiting.Num() && i < Seats; ++i)
	{
		W.Who[i] = Waiting[i];
		if (FSurfer* S = Crowd().Find(Waiting[i])) { S->bUnder = false; S->FlatUntil = 0; }
	}
	++Came; Rode += Waiting.Num();
	Waiting.Reset();
	Since = Waited = 0.f;
}

void AStormTide::Waves(float Dt)
{
	const bool bFights = Round->GetPhase() == ERoundPhase::Fighting && bUp && Lanes.Num();
	if (Wish.bWaves && bFights && T >= Water->GetRise()->Ready - 1.5f) Collect(Dt);
	else if (Waiting.Num()) { for (const int32 Id : Waiting) Free(Id); Waiting.Reset(); }

	const FVector C = Car->GetActorLocation();
	FVector Carry = FVector::ZeroVector;
	float Loud = 0.f;
	for (int32 i = Live.Num() - 1; i >= 0; --i)
	{
		FWave& W = Live[i];
		const FLane& L = Lanes[W.Lane];
		W.Age += Dt;
		if (W.Broke < 0.f)
		{
			W.Gone += Wish.Speed * 100.f * Dt;
			if (W.Gone >= L.Long) { W.Gone = L.Long; W.Broke = 0.f; SoundAt("tide_wave_breaks", At(W).GetLocation()); }
		}
		else W.Broke += Dt;
		const FTransform There = At(W);
		if (W.Broke >= LetGoAt && !W.bLetGo) LetGo(W);
		if (W.Broke >= BreakLasts) { Live.RemoveAt(i); continue; }
		const FVector Off = C - There.GetLocation();
		const double Ahead = Off.X * L.Way.X + Off.Y * L.Way.Y, Side = FMath::Abs(Off.Y * L.Way.X - Off.X * L.Way.Y);
		// Whoever runs along with it is picked up instead.
		if (Ahead > SolidLong + 150.) W.bThrough = (Car->GetState().Velocity | FVector(L.Way.X, L.Way.Y, 0.)) < 400.;
		else if (Ahead < -SolidLong - 150. || Side > SolidWide + 200.) W.bThrough = false;
		if (!W.bLetGo) { Ride(W); if (Dt > 0.f && Wish.bSweep) Sweep(W, There); }

		// The wheels only feel it while the car is close.
		const bool bNear = FVector::Dist2D(There.GetLocation(), C) < SolidWithin;
		if (Solids.IsValidIndex(W.Solid)) Place(Solids[W.Solid], There, bNear && !W.bLetGo && !W.bThrough);
		if (Wish.bShowSolid && Solids.IsValidIndex(W.Solid)) Solids[W.Solid]->SetVisibility(true);
		if (Wish.bRide && bNear && !W.bThrough && W.Broke < 0.f)
		{
			// Its front is along the art's own Y. The solid is 36 m wide and 21.5 m long.
			const FVector In = There.InverseTransformPosition(C);
			if (FMath::Abs(In.X) < 1750. && FMath::Abs(In.Y) < 1150. && In.Z > 40. && In.Z < 700. && Car->GetState().GroundedWheels > 0) Carry = FVector(L.Way.X, L.Way.Y, 0.f) * Wish.Speed * 100.f;
		}
		Loud = FMath::Max(Loud, Loudness(There.GetLocation(), 130.f) * (W.Broke < 0.f ? 1.f : 0.f));
		Art.Put("StormWave", There, W.Broke < 0.f ? FName("Wave_Run") : FName("Wave_Break"), W.Broke < 0.f ? W.Age : W.Broke, &W.Memo);
	}
	for (int32 i = 0; i < Solids.Num(); ++i)
	{
		if (Live.ContainsByPredicate([i](const FWave& W) { return W.Solid == i; })) continue;
		Place(Solids[i], FTransform::Identity, false);
		if (Solids[i]->IsVisible()) Solids[i]->SetVisibility(false);
	}
	if (Loud > 0.f) Hum("tide_wave_loop", Loud);
	if (!Carry.IsZero() || bCarries)
	{
		FMapForces F; F.Carry = Carry;
		bCarries = !Carry.IsZero();
		Car->SetPlace(F);
		if (bCarries) Car->AddBoost(Dt * .35f);
	}
}

void AStormTide::Ride(FWave& W)
{
	const FTransform There = At(W);
	const FName Clip = W.Broke < 0.f ? FName("Wave_Run") : FName("Wave_Break");
	const float Time = W.Broke < 0.f ? W.Age : W.Broke, Yaw = Lanes[W.Lane].Yaw;
	for (int32 i = 0; i < Seats; ++i)
	{
		if (!W.Who[i]) continue;
		FSurfer* S = Crowd().Find(W.Who[i]);
		if (!S || S->bDead || S->Mood != ESurferMood::Held) { W.Who[i] = 0; continue; } // a tower got him, or somebody else has him now
		S->Pos = There.TransformPosition(Art.Spot("StormWave", Seat[i], Clip, Time).GetLocation());
		S->Yaw = Yaw;
		S->HoldUntil = Now + .5;
	}
}

/** They fly off the crest onto the grass, and can hardly stand. */
void AStormTide::LetGo(FWave& W)
{
	W.bLetGo = true;
	const FLane& L = Lanes[W.Lane];
	for (int32& Id : W.Who)
	{
		FSurfer* S = Id ? Crowd().Find(Id) : nullptr;
		Id = 0;
		if (!S || S->bDead || S->Mood != ESurferMood::Held) continue;
		S->StopRest = Now;
		const float Side = WaveDice.FRandRange(-160.f, 160.f), Fast = WaveDice.FRandRange(480.f, 860.f);
		S->SpinSpeed = WaveDice.FRandRange(-240.f, 240.f);
		Crowd().LetGo(*S, FVector(L.Way.X * Fast - L.Way.Y * Side, L.Way.Y * Fast + L.Way.X * Side, WaveDice.FRandRange(260.f, 420.f)), ESurferClip::Slide);
		Crowd().MakeDizzy(*S, 3.f, 0.f);
		S->WetUntil = FMath::Max(S->WetUntil, Now + 7.);
		// From here they walk to the tank by themselves. Their road begins somewhere under water.
		S->bFree = true; S->LeaveAt = 0.f; S->Gate = INDEX_NONE;
	}
	Crowd().MarkRoadDirty();
	const FVector Foot = At(W).GetLocation() + FVector(L.Way.X, L.Way.Y, 0.f) * 500.;
	if (AFxField* Fx = Round->Fx()) for (int32 i = -2; i <= 2; ++i) { const FVector P = Foot + FVector(-L.Way.Y, L.Way.X, 0.f) * (i * 700.); Fx->Splash(FVector(P.X, P.Y, WaterZ()), 1.6f); Fx->Foam(FVector(P.X, P.Y, WaterZ() + 60.), 1.4f); }
}

/** Whoever stands on a wave has no hands free. A touch at some speed and he's out, whatever his health. */
void AStormTide::Sweep(FWave& W, const FTransform& There)
{
	const FBuggyState& B = Car->GetState();
	if (B.Velocity.Size2D() < Wish.SweepFrom * 100.f || Round->IsOver()) return;
	const FVector C = Car->GetActorLocation();
	if (FVector::DistSquared2D(C, There.GetLocation()) > FMath::Square(3200.)) return;
	const FTransform Inv(FRotator(0, Car->GetActorRotation().Yaw, 0), C);
	const FVector2f Box = Car->Model().Box * Car->GetSize();
	for (int32 i = 0; i < Seats; ++i)
	{
		FSurfer* S = W.Who[i] ? Crowd().Find(W.Who[i]) : nullptr;
		if (!S || S->bDead) continue;
		const FVector L = Inv.InverseTransformPosition(S->Pos);
		if (FMath::Abs(L.X) > Box.X + 60.f || FMath::Abs(L.Y) > Box.Y + 60.f || L.Z < -230. || L.Z > (W.bThrough ? 800. : 260.)) continue;
		W.Who[i] = 0;
		++Swept;
		if (W.bPreview) ++PreviewSwept;
		S->StopRest = Now;
		S->Vel = FVector(B.Velocity.X, B.Velocity.Y, 0) * .8;
		const FVector Where = S->Pos;
		Crowd().Hurt(*S, S->MaxHealth * 50.f, FDamageFrom{ INDEX_NONE, "Ram" });
		SoundAt("tide_sweep", Where);
		if (AFxField* Fx = Round->Fx()) Fx->Foam(Where + FVector(0, 0, 80), .9f);
		if (OohRest <= 0.f && Swept % 5 == 0 && MoonClip == "Cheese_Watch") { OohRest = 6.f; Play("Cheese_Ooh"); }
	}
}

// ---------------------------------------------------------------- his popcorn

void AStormTide::Throw(int32 Count)
{
	const FVector Middle = MoonAt(), Home = Spot(MoonNear.X, MoonNear.Y, 0.);
	const FVector From = Middle + (Spot(Bucket.X, Bucket.Y, Bucket.Z) - Home) * (Wish.Size / 7.f);
	const FVector C = Car->GetActorLocation();
	for (int32 i = 0; i < Count; ++i)
	{
		FPop P;
		P.From = From;
		P.To = C;
		// All around the car, where it can get to. After a few tries it lands anywhere.
		for (int32 Try = 0; Try < 16; ++Try)
		{
			const float A = WaveDice.FRand() * 2.f * PI, R = WaveDice.FRandRange(1200.f, 5500.f);
			const FVector2f To(C.X + FMath::Cos(A) * R, C.Y + FMath::Sin(A) * R);
			P.To = FVector(To.X, To.Y, 0);
			if (Crowd().Grid.CanWalk(To)) break;
		}
		// Save the bed, not the height of a swimmer when the popcorn was thrown.
		const FVector2f XY(P.To.X, P.To.Y);
		P.Ground = Round->Arms()->Floor(XY, Crowd().Grid.HeightAt(XY), true);
		P.To.Z = FMath::Max(WaterZ(), P.Ground);
		P.Fly = WaveDice.FRandRange(2.2f, 4.4f);
		P.Turn = WaveDice.FRandRange(-1.f, 1.f);
		P.Which = WaveDice.RandRange(0, 2);
		Pops.Add(P);
	}
}

void AStormTide::Popcorn(float Dt)
{
	const FVector C = Car->GetActorLocation();
	const float Reach = 260.f + 100.f * Round->CarStats().PickupRadius;
	const double Sea = WaterZ();
	for (int32 i = Pops.Num() - 1; i >= 0; --i)
	{
		FPop& P = Pops[i];
		P.Age += Dt;
		FVector Where = P.To;
		FRotator Turn(P.Turn * 40.f, P.Turn * 180.f, 0.f);
		float Size = 1.f;
		if (P.Age < P.Fly)
		{
			const float A = P.Age / P.Fly;
			Where = FMath::Lerp(P.From, P.To, (double)A) + FVector(0, 0, 9000. * A * (1.f - A));
			Turn += FRotator(P.Age * 220.f * P.Turn, P.Age * 160.f, 0.f);
		}
		else
		{
			const bool bWet = Sea > P.Ground + 20.;
			if (!P.bLanded)
			{
				P.bLanded = true;
				SoundAt("popcorn_lands", P.To, 1.f, bWet ? .8f : 1.f);
				if (AFxField* Fx = Round->Fx()) { if (bWet) Fx->Splash(P.To, 1.f); else Fx->Puff(P.To + FVector(0, 0, 40), 160.f, FLinearColor(1.f, .93f, .7f)); }
			}
			const float Lies = P.Age - P.Fly;
			P.To.Z = FMath::Max(Sea, P.Ground);
			// Half of it lies in the water while it floats.
			Where = P.To + FVector(0, 0, bWet ? 15. * FMath::Sin(P.Age * 2.f) : 70.);
			if (Lies < .4f) Where.Z += 120. * FMath::Sin(Lies / .4f * PI);
			Size = FMath::Clamp((PopLies - Lies) / .6f, 0.f, 1.f);
			if (Lies > PopLies) { Pops.RemoveAt(i); continue; }
			if (Dt > 0.f && !Round->IsOver() && FVector::Dist2D(Where, C) < Reach && FMath::Abs(Where.Z - C.Z) < 900.)
			{
				Round->TakeStars(Wish.Worth, 1);
				Sound("XpPickup");
				if (AFxField* Fx = Round->Fx()) Fx->Burst(Where, 10, .9f, FLinearColor(1.f, .93f, .7f), FLinearColor(1.f, .75f, .2f), .4f);
				Pops.RemoveAt(i);
				continue;
			}
		}
		Art.Put(Corn[P.Which], FTransform(Turn, Where, FVector(FMath::Max(Size, .01f))), NAME_None, 0.f, &P.Memo);
	}
}

// ---------------------------------------------------------------- the saved round

void AStormTide::KeepRiders(FMapKeep& K)
{
	if (!Round || !Water || Lanes.IsEmpty()) return;
	// The next tide continues the previous lane and random sequence, even after a long dry gap.
	int32 Seed = WaveDice.GetCurrentSeed();
	if (!K.Reads() && !Water->IsUp() && Live.IsEmpty() && Waiting.IsEmpty() && !NextLane
		&& Seed == int32(uint32(Round->Seed()) * 29u + 13u)) return;
	K(TEXT("dice"), Seed, MIN_int32, MAX_int32);
	if (K.Reads()) WaveDice.Initialize(Seed);
	K(TEXT("lane"), NextLane, 0, Lanes.Num() - 1);
	K(TEXT("since"), Since, 0.f); K(TEXT("waited"), Waited, 0.f);
	K(TEXT("checkAt"), CheckAt); K(TEXT("came"), Came, 0); K(TEXT("rode"), Rode, 0);
	K.Who(TEXT("waiting"), Waiting, Seats);
	K.List(TEXT("live"), Live, [this](FMapKeep& One, FWave& W)
	{
		One(TEXT("lane"), W.Lane, 0, Lanes.Num() - 1);
		One(TEXT("solid"), W.Solid, INDEX_NONE, Solids.Num() - 1);
		One(TEXT("gone"), W.Gone, 0.f, 1e6f); One(TEXT("broke"), W.Broke, -1.f, 60.f); One(TEXT("age"), W.Age, 0.f);
		One(TEXT("letGo"), W.bLetGo); One(TEXT("preview"), W.bPreview); One(TEXT("through"), W.bThrough);
		for (int32 i = 0; i < Seats; ++i)
		{
			One.Who(*FString::Printf(TEXT("seat%d"), i), W.Who[i]);
			if (One.Reads() && W.Who[i] < 0) W.Who[i] = 0;
		}
	}, 16);
	if (!K.Reads()) return;
	auto Hold = [this](int32 Id, bool bWaiting)
	{
		FSurfer* S = Crowd().Find(Id);
		if (!S || S->Info->bBoss || S->Info->bFlies || S->bOurs || S->bInBreaker || S->Mood == ESurferMood::Held) return false;
		S->Mood = ESurferMood::Held;
		S->HoldClip = ESurferClip::Ride;
		S->HoldUntil = Crowd().Clock() + .5;
		S->bUnder = bWaiting;
		return true;
	};
	Waiting.RemoveAll([&Hold](int32 Id) { return !Hold(Id, true); });
	for (FWave& W : Live)
		for (int32& Id : W.Who) if (Id && (W.bLetGo || !Hold(Id, false))) Id = 0;
}

void AStormTide::Keep(FJsonObject& Into) const
{
	// The popcorn that nobody has yet: in the air, on the ground, or still in his bucket.
	int32 Owed = Pops.Num();
	if (!bUp && MoonClip == "Cheese_Score" && Wish.bPopcorn) Owed += FMath::RoundToInt32(Card * Wish.PerPoint);
	if (!bUp && MoonClip == "Cheese_Laugh") for (int32 i = Thrown; i < 3; ++i) Owed += ToThrow / 3 + (i < ToThrow % 3);
	if (Owed > 0) Into.SetNumberField(TEXT("popDue"), Owed);
	if (Swept) Into.SetNumberField(TEXT("swept"), Swept);
	if (PreviewSwept) Into.SetNumberField(TEXT("hatSwept"), Swept - PreviewSwept);
	if (Card >= 0) Into.SetNumberField(TEXT("card"), Card);
}

void AStormTide::Return(const FJsonObject& O)
{
	double V = 0.;
	if (O.TryGetNumberField(TEXT("swept"), V) && FMath::IsFinite(V)) Swept = FMath::RoundToInt32(FMath::Clamp(V, 0., 1e6));
	if (O.TryGetNumberField(TEXT("hatSwept"), V) && FMath::IsFinite(V)) PreviewSwept = Swept - FMath::RoundToInt32(FMath::Clamp(V, 0., double(Swept)));
	if (O.TryGetNumberField(TEXT("card"), V) && FMath::IsFinite(V)) Card = V < 3. ? -1 : FMath::RoundToInt32(FMath::Min(V, 10.));
	if (Card >= 0) Play("Cheese_Wait");
	// He laughs once more, and it all flies again.
	if (Card >= 0 && O.TryGetNumberField(TEXT("popDue"), V) && FMath::IsFinite(V) && V >= 1.) { Play("Cheese_Laugh"); Thrown = 0; ToThrow = FMath::RoundToInt32(FMath::Min(V, 100.)); }
	Close = CloseFrom = Water->IsUp() ? 1.f : 0.f;
}

// ---------------------------------------------------------------- the F1 menu

void AStormTide::TryWave()
{
	if (!Lanes.Num() || !Water || !Round) return;
	// The lane that begins closest to the car, so there's something to see.
	const FVector C = Car->GetActorLocation();
	int32 Best = 0;
	for (int32 i = 1; i < Lanes.Num(); ++i) if (FVector2f::DistSquared(Lanes[i].Start + Lanes[i].Way * Lanes[i].Long, FVector2f(C.X, C.Y)) < FVector2f::DistSquared(Lanes[Best].Start + Lanes[Best].Way * Lanes[Best].Long, FVector2f(C.X, C.Y))) Best = i;
	TArray<int32> Had = MoveTemp(Waiting);
	// Sixteen new surfers for it.
	const int32 Room = FMath::Clamp(FMath::RoundToInt32(Wish.Riders), 1, Seats);
	for (int32 i = 0; i < Room; ++i)
	{
		FSurfer& S = Crowd().Spawn("Surfer", Lanes[Best].Road, 2.f, FMath::FRandRange(-400.f, 400.f), 1.f, 1.f);
		if (Crowd().Hold(S, 1.f, ESurferClip::Ride, true)) Waiting.Add(S.Id);
	}
	Launch(Best);
	Live.Last().bPreview = true;
	Waiting = MoveTemp(Had);
}

void AStormTide::TryClip()
{
	static const FName Clips[7] = { "Cheese_Peek", "Cheese_Come", "Cheese_Watch", "Cheese_Ooh", "Cheese_Score", "Cheese_Laugh", "Cheese_Wait" };
	int32 i = 0;
	while (i < 7 && Clips[i] != MoonClip) ++i;
	if (Card < 0) Card = 7;
	Play(Clips[(i + 1) % 7]);
}

void AStormTide::TryScore(int32 Points) { Card = FMath::Clamp(Points, 3, 10); Play(bUp ? "Cheese_Score" : "Cheese_Wait"); }

FString AStormTide::Told() const
{
	if (!bHasArt) return TEXT("Stays away, its models are missing");
	if (!Water || !Round) return TEXT("-");
	if (bUp) return FString::Printf(TEXT("%d waves in the water, %d swept, %d points"), Live.Num(), Swept, Points());
	if (Card >= 0) return FString::Printf(TEXT("His card says %d"), Card);
	const int32 Left = WavesToGo();
	return Left > 100 ? FString(TEXT("Doesn't come in this round")) : FString::Printf(TEXT("Comes in %d waves"), Left);
}

static FTunePageMaker StormPage(TEXT("Storm tide show"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	P.Group = ETuneGroup::Maps;
	UTunePanel* Me = &Panel;
	using W = FStormWishes;
	W& Mine = AStormTide::Wish;
	const auto Do = [Me](TFunction<void(AStormTide&)> What) { return [Me, What] { if (AStormTide* S = AStormTide::Here(Me->World())) What(*S); }; };
	const auto Flag = [&P, &Mine](const TCHAR* Name, FName Key, bool W::* Which) { P.Switch(Name, Key, [&Mine, Which] { return Mine.*Which; }, [&Mine, Which](bool b) { Mine.*Which = b; }).Starts(FStormWishes().*Which).EveryCar(); };
	const auto Num = [&P, &Mine](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, float W::* Which)
	{
		P.Number(Name, Unit, Key, Step, Least, Most, Digits, [&Mine, Which] { return (double)(Mine.*Which); }, [&Mine, Which](double V) { Mine.*Which = V; }).Starts(FStormWishes().*Which).EveryCar();
	};
	P.Action(TEXT("Right now"), [] {}, [Me] { const AStormTide* S = AStormTide::Here(Me->World()); return S ? S->Told() : FString(TEXT("-")); });
	P.Action(TEXT("Storm tide now"), [Me] { if (AMovingWater* M = AMovingWater::Get(Me->World())) M->Try(true); });
	P.Action(TEXT("It's over: score and popcorn now"), [Me] { if (AMovingWater* M = AMovingWater::Get(Me->World())) M->Try(false); });
	P.Action(TEXT("Send one wave with 16 surfers"), Do([](AStormTide& S) { S.TryWave(); }));
	Flag(TEXT("The show: the moon, the waves and Barry"), "StormShow", &W::bOn);
	// ---- what changes how the wave is played
	Flag(TEXT("Surfers come in on waves"), "StormWaves", &W::bWaves);
	Flag(TEXT("The car sweeps them off the waves"), "StormSweep", &W::bSweep);
	Flag(TEXT("Waves carry the car and fill its boost"), "StormRide", &W::bRide);
	Flag(TEXT("Popcorn is XP"), "StormPopcorn", &W::bPopcorn);
	Num(TEXT("A new wave every"), TEXT("s"), "StormEvery", .5, 1, 20, 1, &W::Every);
	Num(TEXT("Surfers on a wave"), TEXT(""), "StormRiders", 1, 1, 16, 0, &W::Riders);
	Num(TEXT("Waves in the water at once"), TEXT(""), "StormMost", 1, 1, 4, 0, &W::Most);
	Num(TEXT("Speed of the waves"), TEXT("m/s"), "StormSpeed", 1, 4, 30, 0, &W::Speed);
	Num(TEXT("The car sweeps them off from"), TEXT("m/s"), "StormSweepFrom", 1, 0, 30, 0, &W::SweepFrom);
	Num(TEXT("Swept surfers for one more point"), TEXT(""), "StormForPoint", 1, 1, 30, 0, &W::ForPoint);
	Num(TEXT("Pieces of popcorn for each point"), TEXT(""), "StormPerPoint", 1, 0, 10, 0, &W::PerPoint);
	Num(TEXT("A piece of popcorn is worth"), TEXT("XP"), "StormWorth", 1, 0, 50, 0, &W::Worth);
	// ---- what it looks like
	Num(TEXT("How close the moon comes"), TEXT("m"), "StormNear", 20, 300, 1500, 0, &W::Near);
	Num(TEXT("Size of the moon"), TEXT("x"), "StormSize", .5, 1, 15, 1, &W::Size);
	Num(TEXT("How dark the sky gets"), TEXT(""), "StormDark", .05, 0, 1, 2, &W::Dark);
	P.Action(TEXT("Next move of the moon"), Do([](AStormTide& S) { S.TryClip(); }));
	static double Shown = 7;
	P.Number(TEXT("Points on his card"), TEXT(""), NAME_None, 1, 3, 10, 0, [] { return Shown; }, [Me](double V) { Shown = V; if (AStormTide* S = AStormTide::Here(Me->World())) S->TryScore(FMath::RoundToInt32(V)); });
	P.Number(TEXT("Barry's stage, 0 is what the round says"), TEXT(""), NAME_None, 1, 0, 4, 0, [&Mine] { return (double)Mine.Stage; }, [&Mine](double V) { Mine.Stage = FMath::RoundToInt32(V); }).Starts(0);
	P.Switch(TEXT("Show what the wheels feel"), NAME_None, [&Mine] { return Mine.bShowSolid; }, [&Mine](bool b) { Mine.bShowSolid = b; }).Starts(0);
}, [](UWorld* World) { return AStormTide::Here(World) != nullptr; });
