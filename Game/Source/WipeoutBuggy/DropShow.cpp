// The Drop on Redwater: the drop that falls, the regatta of the skeletons, and the tap that slurps it all up again. The guide is docs/water-shows.md.
#include "DropShow.h"
#include "MapKeep.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "GameData.h"
#include "LootField.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"
#include "WaterClock.h"

namespace DropFacts
{
	// ---- from art/map-redwater/pieces/the-drop/the-drop.json, in metres and in Blender's axes
	static constexpr double First[8] = { 480., 630.7, 781.5, 932.2, 1082.9, 27.8, 178.5, 329.3 };
	static const FVector SlurpAt(72., -83., 0.);
	/** The mouth of the tap over the map's floor, and how high the column is as it was made. */
	static constexpr float Mouth = 21.f, Column = 10.f;
	static const FVector2D SpringAt[8] = { { 66., -96. }, { 60., -93. }, { 76., -100. }, { 52., -104. }, { 70., -112. }, { -107.6, -166.1 }, { 28.2, -186.7 }, { -108.9, 135.5 } };
	/** The seat, a chest and the crest of the wave on a boat, in cm and in the game's axes. */
	static const FVector Seat(85., 0., 122.5), ChestAt(-115., 0., 122.5);
	static constexpr double Crest = -210.;
	static constexpr float NoseDown = 5.f;

	// ---- seconds
	static constexpr float Lands = 1.7f, SpringFrom = 3.f, SpringTo = 17.f, Wakes = 15.f, Starts = 18.f;
	/** After its wave: the boats stop, their crews lie down, and the map has its own dry boats back. */
	static constexpr float StopIn = 2.5f, LieFrom = 3.f, LieTo = 6.f, DryAt = 6.6f, SlurpTo = 11.f, Hiccup = 11.5f;
	/** From Rower_Toss: the chest leaves his hands at picture 20, and is in the car half a second later. */
	static constexpr float Tossed = 19.f / 30.f, CatchAt = 1.13f;
	static constexpr float BoatLong = 270.f, BoatWide = 135.f;
	/** The highest boat with its crew. */
	static constexpr float BoatTall = 430.f;
	/** A hop begins so many seconds before they would touch. And cm/s² on the way down, cm/s on the way up after a dive, and the fastest a boat ever gets out of the way. */
	static constexpr float HopLead = .45f, HopFall = 2200.f, DiveUp = 700.f, HopMost = 4500.f;

	static const FName Boat[8] = { "Boat1", "Boat2", "Boat3", "Boat4", "Boat5", "Boat6", "Boat7", "Boat8" };
	static const FName Hat[8] = { "Hat1", "Hat2", "Hat3", "Hat4", "Hat5", "Hat6", "Hat7", "Hat8" };
}

using namespace DropFacts;

// ---------------------------------------------------------------- the map

void ADropShow::ReadRiver()
{
	for (const FDataRow& R : FGameData::Get().Table("regatta_river").Rows) { const FVector P = Spot(R.Num("X"), R.Num("Y"), 0.); Points.Add(FVector2f(P.X, P.Y)); }
	double Sum = 0., Area = 0.;
	for (int32 i = 0; i < Points.Num(); ++i)
	{
		const FVector2f A = Points[i], B = Points[(i + 1) % Points.Num()];
		Ways.Add(Sum);
		Sum += FVector2f::Distance(A, B) / 100.;
		Area += double(A.X) * B.Y - double(B.X) * A.Y;
	}
	Whole = FMath::Max(Sum, 1.);
	Outside = Area > 0. ? -1.f : 1.f;
	for (int32 m = 0; m < FMath::CeilToInt32(Whole); ++m)
	{
		const FVector2f P = River(m);
		Beds.Add(Crowd().Grid.HeightAt(P));
		const int32 Far = FMath::CeilToInt32(Wide / Square);
		for (int32 x = -Far; x <= Far; ++x) for (int32 y = -Far; y <= Far; ++y)
		{
			const FIntPoint C(FMath::FloorToInt32(P.X / Square) + x, FMath::FloorToInt32(P.Y / Square) + y);
			if (FVector2f::DistSquared(P, FVector2f((C.X + .5f) * Square, (C.Y + .5f) * Square)) < FMath::Square(Wide)) Squares.Add(C);
		}
	}
}

FVector2f ADropShow::River(double Way, float* Yaw) const
{
	Way = FMath::Fmod(Way, Whole);
	if (Way < 0.) Way += Whole;
	// The points are all about as far apart, so it's one of those around the guess.
	int32 i = FMath::Clamp(FMath::FloorToInt32(Way / Whole * Points.Num()), 0, Points.Num() - 1);
	while (i > 0 && Ways[i] > Way) --i;
	while (i + 1 < Points.Num() && Ways[i + 1] <= Way) ++i;
	const int32 k = (i + 1) % Points.Num();
	const FVector2f A = Points[i], B = Points[k];
	const float Long = FVector2f::Distance(A, B) / 100.f, Share = Long > 0.f ? float(Way - Ways[i]) / Long : 0.f;
	if (Yaw)
	{
		// From the middle of one piece to the middle of the next, so a boat turns smoothly.
		const auto Turn = [this](int32 n) { const FVector2f D = Points[(n + 1) % Points.Num()] - Points[n % Points.Num()]; return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); };
		const float Here = Turn(i), There = Share < .5f ? Turn(i + Points.Num() - 1) : Turn(k);
		*Yaw = Here + FMath::FindDeltaAngleDegrees(Here, There) * FMath::Abs(Share - .5f);
	}
	return FMath::Lerp(A, B, Share);
}

float ADropShow::Bed(double Way) const
{
	if (Beds.IsEmpty()) return -1e6f;
	const double W = FMath::Fmod(FMath::Fmod(Way, Whole) + Whole, Whole);
	const int32 i = FMath::Min(FMath::FloorToInt32(W), Beds.Num() - 1);
	return FMath::Lerp(Beds[i], Beds[(i + 1) % Beds.Num()], float(W - i));
}

void ADropShow::Prepare()
{
	ReadRiver();
	// The springs stay put. Measure the bed, independent of the water level on Continue.
	for (int32 i = 0; i < UE_ARRAY_COUNT(SpringAt); ++i)
	{
		const FVector P = Spot(SpringAt[i].X, SpringAt[i].Y, 0.);
		const FVector2f XY(P.X, P.Y);
		SpringBed[i] = Round->Arms()->Floor(XY, Crowd().Grid.HeightAt(XY), true);
	}
	const auto Where = [](const UStaticMeshComponent* C)
	{
		FTransform Is = C->GetComponentTransform();
		if (const UInstancedStaticMeshComponent* All = Cast<UInstancedStaticMeshComponent>(C)) All->GetInstanceTransform(0, Is, true);
		return Is;
	};
	for (UStaticMeshComponent* C : MapPieces([](const FString& N) { return N == TEXT("The_Drip_drop") || N == TEXT("Sign_next_drop") || N == TEXT("Regatta_start") || N == TEXT("Regatta_stand") || N.StartsWith(TEXT("Regatta_boat_")) || N.StartsWith(TEXT("Marigold_")); }))
	{
		const FString N = C->GetStaticMesh()->GetName();
		if (N == TEXT("The_Drip_drop"))
		{
			C->SetVisibility(false);
			if (Drip) continue;
			// It moves, so a copy hangs there instead.
			DripAt = Where(C);
			Drip = NewObject<UStaticMeshComponent>(this);
			Drip->SetMobility(EComponentMobility::Movable);
			Drip->SetStaticMesh(C->GetStaticMesh());
			for (int32 i = 0; i < C->GetNumMaterials(); ++i) Drip->SetMaterial(i, C->GetMaterial(i));
			Drip->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Drip->SetGenerateOverlapEvents(false);
			Drip->SetCanEverAffectNavigation(false);
			Drip->SetUsingAbsoluteLocation(true); Drip->SetUsingAbsoluteRotation(true); Drip->SetUsingAbsoluteScale(true);
			Drip->SetupAttachment(GetRootComponent());
			Drip->RegisterComponent();
			Drip->SetWorldTransform(DripAt);
		}
		else if (N == TEXT("Sign_next_drop")) { SignAt = Where(C); bSign = true; OldSign.Add(C); }
		else if (N == TEXT("Regatta_start")) { StartAt = Where(C); bStart = true; }
		else if (N == TEXT("Regatta_stand")) { StandAt = Where(C); bStand = true; }
		else if (N.StartsWith(TEXT("Regatta_boat_"))) Dry.Add(C);
		else if (UInstancedStaticMeshComponent* All = Cast<UInstancedStaticMeshComponent>(C))
		{
			FFlowers& F = Flowers.AddDefaulted_GetRef();
			F.Mesh = C;
			for (int32 i = 0; i < All->GetInstanceCount(); ++i) { FTransform Is; All->GetInstanceTransform(i, Is, true); F.Was.Add(Is); }
		}
	}
	if (!Drip || !bSign || !bStart || !bStand || Dry.Num() < Many) UE_LOG(LogTemp, Warning, TEXT("The Drop: some pieces of the map are missing: drop %d, sign %d, start %d, stand %d, %d of %d boats"), Drip != nullptr, bSign, bStart, bStand, Dry.Num(), Many);
	for (int32 i = 0; i < 2; ++i) Solid(TEXT("/Game/Art/Props/Show_Col_BoatRamp.Show_Col_BoatRamp"));
}

void ADropShow::NewRound()
{
	RiverDice.Initialize(int32(uint32(Round->Seed()) * 37u + 11u));
	for (int32 i = 0; i < Many; ++i) { Fleet[i] = FBoat(); Fleet[i].Way = First[i]; }
	for (UStaticMeshComponent* C : Solids) Place(C, FTransform::Identity, false);
	Bumped.Reset(); Wet.Reset();
	RowTime = 0.; Pace = 0.f; LookAt = 0;
	bGave = bWasOnRamp = false;
	JumpRest = SplashRest = KnockRest = WobbleRest = 0.;
	Wobble = -1.f; SeenHit = Round->News.TankHit;
	bBlooms = false;
}

void ADropShow::Turned(bool bNowUp)
{
	if (!Wish.bOn) return;
	if (bNowUp)
	{
		ChestsAshore(true);
		for (int32 i = 0; i < Many; ++i) { Fleet[i] = FBoat(); Fleet[i].Way = First[i]; }
		Bumped.Reset(); Wet.Reset();
		RowTime = 0.; Pace = 0.f; bGave = false; bBlooms = false;
		Knocked = Caught = 0;
		Sound("flood_plip");
		return;
	}
	UE_LOG(LogTemp, Display, TEXT("The Drop: %d surfers splashed, boats knocked over %d, %d chests caught"), Wet.Num(), Knocked, Caught);
	ChestsAshore(false);
	bGave = false; bBlooms = true;
	for (FBoat& B : Fleet) if (B.Thrown < 0.f && (!B.bAshore || B.Move.IsNone())) { B.Move = "Rower_Cheer"; B.MoveTime = 0.f; }
}

/** The eight boats of the show are there instead of the map's own. */
bool ADropShow::Afloat() const { return bUp ? T >= Wakes - .6f : T < DryAt; }

/** They come up out of the water and go down with it again, so nobody sees the others leave. */
float ADropShow::BoatSize() const { return bUp ? Smooth((T - Wakes + .6f) / .5f) : 1.f - Smooth((T - DryAt + .5f) / .5f); }

void ADropShow::Show(float Dt)
{
	const bool bBoats = Wish.bOn && Afloat() && Points.Num() > 2;
	if (bShadows != Wish.bShadows) { bShadows = Wish.bShadows; Art.SetShadows(bShadows); }
	// Whatever is still on board when the boats are gone. Also after a round that was kept in the middle of it.
	if (!Wish.bOn || (!bUp && !bBoats)) ChestsAshore(true);
	Hide(bBoats);
	Bloom(Wish.bOn && Wish.bBloom && bBlooms && (bUp || T > Hiccup));
	Drop(Dt);
	Signs();
	if (!Wish.bOn)
	{
		for (UStaticMeshComponent* C : Solids) Place(C, FTransform::Identity, false);
		return;
	}
	Springs();
	Slurp();
	// As soon as the wave begins: the first one would fall long before the boats are up.
	if (bUp && Round->GetPhase() == ERoundPhase::Fighting && !bGave) GiveChests();
	if (bBoats) Boats(Dt);
	else for (UStaticMeshComponent* C : Solids) Place(C, FTransform::Identity, false);
	if (Dt > 0.f && bUp && T >= Starts && Round->GetPhase() == ERoundPhase::Fighting && Wish.bSplash) Splashing();
}

void ADropShow::Hide(bool bBoats)
{
	if (bBoats == bDryHidden) return;
	bDryHidden = bBoats;
	for (const TWeakObjectPtr<UStaticMeshComponent>& C : Dry) if (C.IsValid()) C->SetVisibility(!bBoats);
}

// ---------------------------------------------------------------- the tap

void ADropShow::Drop(float Dt)
{
	if (!Drip) return;
	const FVector Tip = DripAt.GetLocation();
	const float Usual = DripAt.GetScale3D().X;
	const int32 Left = WavesToGo();
	const bool bFell = Wish.bOn && (bUp || T < Hiccup);
	// A little fatter after every wave, over the last seven of them.
	const float Want = !Wish.bOn ? 1.f : FMath::Lerp(.7f, 1.3f, FMath::Clamp(1.f - (Left - 1) / 7.f, 0.f, 1.f));
	if (bUp && Wish.bOn && T < Lands + .1f)
	{
		// It lets go and falls. The ground is some 15 metres down, and the splash comes exactly at 1.7 s, like the sound.
		const double Ground = FMath::Max((double)Crowd().GroundHere(FVector2f(Tip.X, Tip.Y)), WaterZ());
		const float Hangs = .45f, A = FMath::Clamp((T - Hangs) / (Lands - Hangs), 0.f, 1.f);
		const float Long = 1.f + .25f * Smooth(T / Hangs) * (1.f - A) + .1f * A;
		Drip->SetWorldTransform(FTransform(DripAt.GetRotation(), FVector(Tip.X, Tip.Y, FMath::Lerp(Tip.Z, Ground - 100., (double)A * A)), FVector(Usual * DripSize, Usual * DripSize, Usual * DripSize * Long)));
		Drip->SetVisibility(T < Lands);
		return;
	}
	if (bFell) { if (Drip->IsVisible()) Drip->SetVisibility(false); DripSize = .15f; return; }
	if (!Drip->IsVisible()) Drip->SetVisibility(true);
	if (!bUp && Wish.bOn && Passes(Hiccup)) { DripSize = .15f; Sound("flood_hiccup"); }
	DripSize = FMath::FInterpTo(DripSize, Want * Wish.DropSize, Dt, 1.2f);
	// Each hit on the tank in the wave before makes it wobble. Not yet.
	if (Round->News.TankHit != SeenHit)
	{
		SeenHit = Round->News.TankHit;
		if (Wish.bOn && Left == 1 && Round->GetPhase() == ERoundPhase::Fighting && Now >= WobbleRest) { WobbleRest = Now + 3.; Wobble = 0.f; SoundAt("flood_wobbles", Tip); }
	}
	float W = 0.f;
	if (Wobble >= 0.f) { Wobble += Dt; W = .16f * FMath::Exp(-Wobble * 2.6f) * FMath::Sin(Wobble * 15.f); if (Wobble > 1.6f) Wobble = -1.f; }
	const FTransform To(DripAt.GetRotation(), Tip, FVector(Usual * DripSize * (1.f - W * .5f), Usual * DripSize * (1.f - W * .5f), Usual * DripSize * (1.f + W)));
	// It hangs from its top, so it grows downwards.
	const double High = Drip->GetStaticMesh()->GetBoundingBox().Max.Z;
	const FTransform Hung(To.GetRotation(), Tip + FVector(0, 0, High * (Usual - To.GetScale3D().Z)), To.GetScale3D());
	if (!Drip->GetComponentTransform().Equals(Hung, 1e-3)) Drip->SetWorldTransform(Hung);
}

void ADropShow::Springs()
{
	// ---- the crown where the drop lands
	if (bUp && T >= Lands && T < Lands + Art.Seconds("Crown", "Drop_Crown"))
	{
		const FVector Tip = DripAt.GetLocation();
		if (Passes(Lands)) if (AFxField* Fx = Round->Fx()) Fx->Splash(FVector(Tip.X, Tip.Y, Floor(Tip)), 3.f);
		Art.Put("Crown", FTransform(FVector(Tip.X, Tip.Y, Floor(Tip))), "Drop_Crown", T - Lands, &CrownMemo);
	}
	if (!bUp || T < SpringFrom || T > SpringTo) return;
	// ---- water squirts out of the sand, until there is water everywhere
	const double Sea = WaterZ();
	for (int32 i = 0; i < 8; ++i)
	{
		const FVector P = Spot(SpringAt[i].X, SpringAt[i].Y, 0.);
		const double Ground = SpringBed[i];
		const float Late = .25f * i, Size = Smooth((T - SpringFrom - Late) / .5f) * (1.f - Smooth((T - SpringTo + 1.f) / 1.f)) * (1.f - Smooth(float(Sea - Ground) / 150.f));
		if (Size <= .02f) continue;
		const FTransform There(FQuat::Identity, FVector(P.X, P.Y, FMath::Max(Ground, Sea)), FVector(Size));
		Art.Put("SpringWater", There, "Sand_Spring", T + i * .37f);
		Art.Put("SpringSand", There, "Sand_Spring", T + i * .37f);
	}
}

void ADropShow::Slurp()
{
	if (bUp || T > SlurpTo + .3f) return;
	const FVector P = Spot(SlurpAt.X, SlurpAt.Y, 0.);
	const double Foot = Floor(P);
	const float Size = Smooth(T / .8f) * (1.f - Smooth((T - SlurpTo + .4f) / .5f));
	if (Size <= .02f) return;
	const FTransform There(FQuat::Identity, FVector(P.X, P.Y, Foot - 20.), FVector(FMath::Max(Size, .05f), FMath::Max(Size, .05f), FMath::Max((Mouth * 100. - Foot) / (Column * 100.), .1)));
	Art.Put("SlurpWater", There, "Slurp_Loop", T, &SlurpMemo[0]);
	Art.Put("SlurpFoam", There, "Slurp_Loop", T, &SlurpMemo[1]);
}

void ADropShow::Signs()
{
	const int32 Left = WavesToGo();
	const bool bAsUsual = !Wish.bOn || Wish.Signs == 1, bAll = Wish.Signs == 2 && Wish.bOn;
	// "TODAY!" is painted over it from the end of the wave before the last one on, and until the tap has slurped it all up.
	const bool bToday = bAll || (!bAsUsual && (bUp || T < SlurpTo || (Left == 1 || Left == 0)));
	const bool bNow = bAll || (!bAsUsual && (bUp ? T >= Starts : T < SlurpTo));
	if (bToday != bSignHidden) { bSignHidden = bToday; for (const TWeakObjectPtr<UStaticMeshComponent>& C : OldSign) if (C.IsValid()) C->SetVisibility(!bToday); }
	if (bToday && bSign) Art.Put("SignToday", SignAt);
	if (!bNow) return;
	if (bStart) Art.Put("StartNow", StartAt);
	if (bStand) { Art.Put("StandToday", StandAt); Art.Put("FlagNow", StandAt); }
}

/** The desert after the rain: all the marigolds stand bigger until the round ends. */
void ADropShow::Bloom(bool bOn)
{
	if (bOn == bBloomNow) return;
	bBloomNow = bOn;
	for (FFlowers& F : Flowers)
	{
		UInstancedStaticMeshComponent* C = Cast<UInstancedStaticMeshComponent>(F.Mesh.Get());
		if (!C || C->GetInstanceCount() != F.Was.Num()) continue;
		if (C->Mobility != EComponentMobility::Movable) C->SetMobility(EComponentMobility::Movable);
		TArray<FTransform> To = F.Was;
		if (bOn) for (FTransform& Is : To) Is.SetScale3D(Is.GetScale3D() * 1.6);
		C->BatchUpdateInstancesTransforms(0, To, true, true, true);
	}
}

// ---------------------------------------------------------------- the regatta

void ADropShow::Boats(float Dt)
{
	if (bUp && Passes(Wakes)) Sound("regatta_wakes");
	if (bUp && Passes(Starts)) Sound("regatta_starts");
	const float Want = bUp ? (T >= Starts ? 1.f : 0.f) : 1.f - Smooth(T / StopIn);
	Pace = bUp ? FMath::FInterpConstantTo(Pace, Want, Dt, .7f) : FMath::Min(Pace, Want);
	RowTime += Dt;
	float Loud = 0.f;
	for (int32 i = 0; i < Many; ++i)
	{
		FBoat& B = Fleet[i];
		B.Way = FMath::Fmod(B.Way + Wish.Speed * Pace * Dt, Whole);
		B.MoveTime += Dt;
		B.Rest = FMath::Max(B.Rest - Dt, 0.f);
		Steer(B, Dt);
		HopCar(B, Dt);
		if (Dt > 0.f)
		{
			if (Wish.bKnock && Pace > .3f && !Round->IsOver()) Knock(i);
			MeetCar(i, Dt);
		}

		// ---- what the crew does
		FName Clip = "Rower_Row";
		float Time = float(RowTime);
		if (bUp && T < Starts) { Clip = "Rower_Sit_Up"; Time = FMath::Max(T - Wakes, 0.f); }
		else if (!bUp && T >= LieFrom) { Clip = "Rower_Sit_Up"; Time = FMath::Max(LieTo - T, 0.f); } // backwards he lies down again
		else if (!B.Move.IsNone())
		{
			const float Long = Art.Seconds("Rower", B.Move) * (B.Move == "Rower_Cheer" ? 2.f : 1.f);
			if (B.MoveTime < Long || (!bUp && B.Move == "Rower_Cheer")) { Clip = B.Move; Time = B.MoveTime; }
			else B.Move = NAME_None;
		}
		const float Size = BoatSize();
		if (Size <= .02f) continue;
		FTransform At = B.At;
		At.SetScale3D(FVector(Size));
		const FTransform On = FTransform(FRotator(0, 90, 0).Quaternion(), Seat) * At;
		Art.Put(Boat[i], At, NAME_None, 0.f, &B.Memo[0]);
		Art.Put("Rower", On, Clip, Time, &B.Memo[1]);
		Art.Put("Oars", On, Clip, Time, &B.Memo[2]);
		Art.Put(Hat[i], On, Clip, Time, &B.Memo[3]);
		if (B.Wave * Pace > .03f)
		{
			const FVector Back = B.Rides.TransformPositionNoScale(FVector(Crest, 0, 0));
			const FTransform W(FRotator(0, B.Rides.Rotator().Yaw, 0).Quaternion(), FVector(Back.X, Back.Y, WaterZ()), FVector(1., 1., B.Wave * Pace * Wish.WaveHigh));
			Art.Put("BoatRamp", W, NAME_None, 0.f, &B.Memo[4]);
			Art.Put("BoatFoam", W, "Boat_Wave", float(RowTime), &B.Memo[5]);
		}
		if (Pace > .5f) Loud = FMath::Max(Loud, Loudness(B.At.GetLocation(), 90.f));
	}
	if (Loud > 0.f) Hum("regatta_loop", Loud);
	Ramps();
}

void ADropShow::Steer(FBoat& B, float Dt)
{
	float Yaw = 0.f;
	const FVector2f P = River(B.Way, &Yaw);
	const double Sea = WaterZ();
	// They have wheels: where the ground is higher they roll over it, level and without a wave.
	const float Front = Bed(B.Way + 2.), Rear = Bed(B.Way - 2.), Here = FMath::Max3(Bed(B.Way), (Front + Rear) * .5f, -1e5f);
	const double Floats = Sea + Wish.Lift * 100.;
	B.bAshore = Here > Sea - 20.;
	// The wave is gone a second before it would run up a sandbar, and comes back behind it.
	float Room = 11.f;
	for (int32 m = 0; m <= 11; ++m) if (Bed(B.Way + m) > Sea - 20.) { Room = m; break; }
	for (int32 m = 0; m <= 14 && Room > 0.f; m += 2) if (Bed(B.Way - 2. - m) > Sea - 20.) { Room = FMath::Min(Room, FMath::Max(m - 3.f, 0.f)); break; }
	B.Wave = FMath::Clamp(Room / 11.f, 0.f, 1.f);
	const double Z = FMath::Max(Floats, (double)Here);
	const FVector At(P.X, P.Y, Z);
	const float Climb = B.bAshore ? FMath::RadiansToDegrees(FMath::Atan2(FMath::Max(Front, (float)Sea) - FMath::Max(Rear, (float)Sea), 400.f)) : -NoseDown * Pace * B.Wave;
	const float Rock = B.bAshore ? 0.f : 1.5f * FMath::Sin(float(RowTime) * 1.7f + float(B.Way) * .05f);
	const FQuat Turn = FRotator(Climb, Yaw, Rock).Quaternion();
	const bool bNew = B.Rides.GetLocation().IsZero() || Dt <= 0.f;
	B.Rides = FTransform(bNew ? Turn : FQuat::Slerp(B.Rides.GetRotation(), Turn, FMath::Min(Dt * 6.f, 1.f)), bNew ? At : FVector(At.X, At.Y, FMath::FInterpTo(B.Rides.GetLocation().Z, At.Z, Dt, 9.f)));
}

/** They aren't solid, so a boat gets out of the car's way itself: over its roof, or under water when the car comes down on it from above. */
void ADropShow::HopCar(FBoat& B, float Dt)
{
	if (Dt > 0.f)
	{
		const float Was = B.Hop;
		// ---- when the two would touch, seen from the boat: 0 while they are at the same place
		float Soon = 1e6f;
		const FVector At = B.Rides.GetLocation(), C = Car->GetActorLocation(), V = Car->GetState().Velocity;
		const float Big = Car->GetSize();
		if (Wish.bHop)
		{
			const FQuat Flat = FRotator(0, B.Rides.Rotator().Yaw, 0).Quaternion();
			const FVector L = Flat.UnrotateVector(C - At), Move = Flat.UnrotateVector(V) - FVector(Wish.Speed * Pace * 100., 0, 0);
			const FVector Nose = Flat.UnrotateVector(Car->GetActorForwardVector()).GetSafeNormal2D();
			const FVector2f Box = Car->Model().Box * Big;
			const double Spare = B.Passes ? 70. : 30.; // so it doesn't hop up and down beside a car that keeps close
			const double Reach[2] = { BoatLong + Spare + FMath::Abs(Nose.X) * Box.X + FMath::Abs(Nose.Y) * Box.Y, BoatWide + Spare + FMath::Abs(Nose.Y) * Box.X + FMath::Abs(Nose.X) * Box.Y };
			double In = 0., Out = 1e6;
			for (int32 k = 0; k < 2; ++k)
			{
				const double P = L[k], S = Move[k];
				if (FMath::Abs(S) < 1.) { if (FMath::Abs(P) > Reach[k]) Out = -1.; continue; }
				const double A = (-Reach[k] - P) / S, Z = (Reach[k] - P) / S;
				In = FMath::Max(In, FMath::Min(A, Z)); Out = FMath::Min(Out, FMath::Max(A, Z));
			}
			if (In <= Out) Soon = float(In);
		}
		if (Soon >= HopLead)
		{
			B.Passes = 0;
			// Back to the water: it falls, or bobs up.
			if (B.Hop < 0.f) { B.Hop = FMath::Min(B.Hop + DiveUp * Dt, 0.f); B.HopSpeed = 0.f; }
			else if (B.Hop > 0.f || B.HopSpeed > 0.f)
			{
				B.HopSpeed = FMath::Min(B.HopSpeed, 1100.f) - HopFall * Dt;
				B.Hop = FMath::Max(B.Hop + B.HopSpeed * Dt, 0.f);
				if (B.Hop == 0.f) B.HopSpeed = 0.f;
			}
		}
		else
		{
			// ---- over it or under it, by how high the car's wheels are when they meet
			const bool bFlies = Car->GetState().GroundedWheels == 0;
			const double Under = C.Z - Car->Model().HullHeight * Big + (bFlies ? V.Z * Soon - 490. * Soon * Soon : 0.) - At.Z;
			if (!B.Passes) B.Passes = B.Hop <= 0.f && Under > 150. ? -1 : 1;
			const double Roof = FMath::Max(C.Z, C.Z + (bFlies ? V.Z * Soon : 0.)) + (Car->Model().Roof.Z + Car->Model().RoofSize.X) * Big - At.Z;
			const float Want = B.Passes > 0 ? float(FMath::Max(Roof + Wish.HopOver * 100., 0.)) : float(FMath::Min(Under - BoatTall - 40., 0.));
			// Fast at first and slower and slower, like every jump, and there in the moment they meet.
			const float Left = Want - B.Hop;
			B.Hop += FMath::Clamp(Left * FMath::Min(2.f * Dt / FMath::Max(Soon, Dt), 1.f), -HopMost * Dt, HopMost * Dt);
			B.HopSpeed = (B.Hop - Was) / Dt;
		}
		// ---- the water splashes, and whoever comes down again has lost his head
		const bool bWasOut = FMath::Abs(Was) > 60.f, bOut = FMath::Abs(B.Hop) > 60.f;
		if (bWasOut != bOut)
		{
			if (AFxField* Fx = Round->Fx()) Fx->Splash(FVector(At.X, At.Y, FMath::Max(At.Z, (double)WaterZ())), 1.4f);
			if (bOut) SoundAt("regatta_jump", At);
			else if (B.Move.IsNone() && B.Thrown < 0.f && B.Rest <= 0.f) { B.Rest = 5.f; B.Move = "Rower_Bonk"; B.MoveTime = 0.f; SoundAt("regatta_head", At); }
		}
		B.HopTilt = FMath::FInterpTo(B.HopTilt, B.Hop > 0.f ? FMath::Clamp(B.HopSpeed * .008f, -8.f, 8.f) : 0.f, Dt, 10.f);
	}
	B.At = FTransform(B.Rides.GetRotation() * FRotator(B.HopTilt, 0, 0).Quaternion(), B.Rides.GetLocation() + FVector(0, 0, B.Hop));
}

/** "Sorry! We have waited 115 years!" Surfers fly to the outer bank. The big ones and those after the car only get wet. */
void ADropShow::Knock(int32 Which)
{
	FBoat& B = Fleet[Which];
	const FVector At = B.At.GetLocation(), Way = B.At.GetRotation().GetForwardVector().GetSafeNormal2D();
	const FVector Out(-Way.Y * Outside, Way.X * Outside, 0.);
	const FVector2f Middle(At.X, At.Y);
	int32 Hit = 0;
	for (FSurfer* S : Crowd().Gather(Middle, 330.f))
	{
		if (Crowd().InAir(*S) || S->Mood == ESurferMood::Held || FMath::Abs(S->Pos.Z - At.Z) > 260.) continue;
		const FVector L = B.At.InverseTransformPositionNoScale(S->Pos);
		if (FMath::Abs(L.X) > BoatLong + 40.f || FMath::Abs(L.Y) > BoatWide + 40.f) continue;
		double& Until = Bumped.FindOrAdd(S->Id);
		if (Now < Until) continue;
		Until = Now + 2.5;
		S->WetUntil = FMath::Max(S->WetUntil, Now + 6.);
		if (S->Info->bBoss || S->Info->bHuntsCar || S->Info->PushTaken < .2f) continue;
		++Hit; ++Knocked;
		// In the air for .8 s, and then they slide until the ground has stopped them. Together that's as far as it says.
		const float Fast = 1500.f * (FMath::Sqrt(.64f + FMath::Max(Wish.Throws, 0.f) * 100.f / 750.f) - .8f);
		FDamageFrom By{ INDEX_NONE, "Regatta" };
		By.bEnvironment = true;
		S->Kick = FVector(Out.X * Fast + Way.X * 200., Out.Y * Fast + Way.Y * 200., 600.); // for whoever this beats
		Crowd().Hurt(*S, S->MaxHealth * Wish.Hurts, By);
		S->Kick = FVector::ZeroVector;
		if (!S->bDead)
		{
			Crowd().KnockDown(*S, FVector(Out.X * Fast + Way.X * 200., Out.Y * Fast + Way.Y * 200., 600.));
			Crowd().MakeDizzy(*S, 2.8f, 0.f);
		}
		if (Hit <= 3) if (AFxField* Fx = Round->Fx()) Fx->Splash(S->Pos, .9f);
	}
	if (!Hit) return;
	if (Now >= KnockRest) { KnockRest = Now + .5; SoundAt("regatta_knocks", At); }
	if (B.Move.IsNone()) { B.Move = "Rower_Cheer"; B.MoveTime = 0.f; }
}

/** They have come to a desert for water, and here it is. Everybody who reaches the river stops and splashes for a while, once. */
void ADropShow::Splashing()
{
	TArray<FSurfer>& All = Crowd().Surfers;
	const float Sea = WaterZ();
	// An eighth of them in each picture.
	for (int32 i = LookAt; i < All.Num(); i += 8)
	{
		FSurfer& S = All[i];
		if (S.bDead || S.bOurs || S.bUnder || !ACrowd::IsWalking(S) || !S.Info || S.Info->bBoss || S.Info->bFlies || S.Info->bHuntsCar || S.Lure) continue;
		if (S.Pos.Z > Sea + 20. || !IsRiver(S.Flat()) || Crowd().Grid.HeightAt(S.Flat()) > Sea - 25.f || Wet.Contains(S.Id)) continue;
		Wet.Add(S.Id);
		const float Long = Wish.SplashFor * RiverDice.FRandRange(.85f, 1.15f);
		S.StopUntil = FMath::Max(S.StopUntil, Now + Long);
		S.StopClip = ESurferClip::Cheer;
		S.WetUntil = FMath::Max(S.WetUntil, Now + Long + 6.);
		if (Now < SplashRest) continue;
		SplashRest = Now + .35;
		SoundAt("river_splash", S.Pos);
		if (AFxField* Fx = Round->Fx()) Fx->Splash(FVector(S.Pos.X, S.Pos.Y, Sea), .7f);
	}
	LookAt = (LookAt + 1) % 8;
	if (Bumped.Num() > 600) for (auto It = Bumped.CreateIterator(); It; ++It) if (Now > It->Value) It.RemoveCurrent();
}

void ADropShow::ThrowChest(FBoat& B)
{
	B.Thrown = 0.f; B.From = B.At.TransformPositionNoScale(ChestAt);
	B.Move = "Rower_Toss"; B.MoveTime = 0.f;
	SoundAt("regatta_chest", B.At.GetLocation());
}

void ADropShow::MeetCar(int32 Which, float Dt)
{
	FBoat& B = Fleet[Which];
	const FVector C = Car->GetActorLocation();
	// ---- the chest on its way into the car
	if (B.Thrown >= 0.f)
	{
		B.Thrown += Dt;
		if (B.Thrown < Tossed) B.From = B.At.TransformPositionNoScale(ChestAt);
		if (B.Thrown >= CatchAt && !Round->IsOver() && Round->Loot() && !Round->Loot()->IsPicking())
		{
			B.Thrown = -1.f; B.bChest = false;
			++Round->Loot()->Opened; ++Caught;
			if (AFxField* Fx = Round->Fx()) Fx->Confetti(C + FVector(0, 0, 120), 40);
			Round->Loot()->Open(false);
			return;
		}
	}
	const FVector L = B.At.InverseTransformPositionNoScale(C);
	const float Side = FMath::Max(float(FMath::Abs(L.Y)) - BoatWide, 0.f), Ahead = FMath::Max(float(FMath::Abs(L.X)) - BoatLong, 0.f);
	const float Reach = Car->Model().Box.X * Car->GetSize() * .7f;
	if (bUp && T >= Starts && B.bChest && B.Thrown < 0.f && !Round->IsOver() && FMath::Sqrt(Side * Side + Ahead * Ahead) < Wish.CatchFrom * 100.f + Reach && FMath::Abs(L.Z) < 900.)
	{
		ThrowChest(B);
		return;
	}
	// ---- a bump, and he loses his head. It's not solid, and nobody gets hurt.
	if (B.Rest > 0.f || B.Thrown >= 0.f || Side > 90.f || Ahead > 60.f || FMath::Abs(L.Z) > 230.) return;
	const FVector Rows = B.At.GetRotation().GetForwardVector() * (Wish.Speed * Pace * 100.f);
	if ((Car->GetState().Velocity - Rows).Size2D() < 300.) return;
	B.Rest = 5.f;
	B.Move = "Rower_Bonk"; B.MoveTime = 0.f;
	SoundAt("regatta_head", B.At.GetLocation());
}

/** The two closest waves are something to drive up on. */
void ADropShow::Ramps()
{
	const FVector C = Car->GetActorLocation();
	int32 Close[2] = { INDEX_NONE, INDEX_NONE };
	double Far[2] = { FMath::Square(6000.), FMath::Square(6000.) };
	if (Wish.bRamps)
		for (int32 i = 0; i < Many; ++i)
		{
			if (Fleet[i].Wave * Pace < .15f) continue;
			const double D = FVector::DistSquared2D(Fleet[i].At.GetLocation(), C);
			if (D < Far[0]) { Far[1] = Far[0]; Close[1] = Close[0]; Far[0] = D; Close[0] = i; }
			else if (D < Far[1]) { Far[1] = D; Close[1] = i; }
		}
	bool bOn = false;
	for (int32 k = 0; k < Solids.Num() && k < 2; ++k)
	{
		// Each boat keeps its piece for as long as it is one of the two, so no piece jumps from one to the other under the wheels.
		const int32 i = Close[0] != INDEX_NONE && Close[0] % 2 == k ? Close[0] : Close[1] != INDEX_NONE && Close[1] % 2 == k ? Close[1] : INDEX_NONE;
		if (Wish.bShowSolid != Solids[k]->IsVisible()) Solids[k]->SetVisibility(Wish.bShowSolid);
		if (i == INDEX_NONE) { Place(Solids[k], FTransform::Identity, false); continue; }
		const FBoat& B = Fleet[i];
		const FVector Back = B.Rides.TransformPositionNoScale(FVector(Crest, 0, 0));
		const FTransform There(FRotator(0, B.Rides.Rotator().Yaw, 0).Quaternion(), FVector(Back.X, Back.Y, WaterZ()), FVector(1., 1., B.Wave * Pace * Wish.WaveHigh));
		Place(Solids[k], There, true);
		const FVector L = There.InverseTransformPositionNoScale(C);
		bOn |= L.X > -900. && L.X < 150. && FMath::Abs(L.Y) < 330. && Car->GetState().GroundedWheels > 0 && L.Z > 60.;
	}
	// Eight skulls look up.
	if (bWasOnRamp && !bOn && Car->GetState().GroundedWheels == 0 && Car->GetState().Velocity.Z > 150. && Now >= JumpRest) { JumpRest = Now + 1.5; SoundAt("regatta_jump", C); }
	if (bOn || Car->GetState().GroundedWheels > 0) bWasOnRamp = bOn;
}

// ---------------------------------------------------------------- the chests

/** The chests of this wave don't lie around, they go round with the regatta. */
void ADropShow::GiveChests()
{
	bGave = true;
	ALootField* Loot = Round->Loot();
	if (!Loot || !Wish.bChests) return;
	const int32 Extra = FMath::Clamp(FMath::RoundToInt32(Wish.MoreChests), 0, Many);
	const int32 N = Extra + Loot->GiveAway(Many - Extra);
	// Spread over the lap, and not always the same boats.
	const int32 From = RiverDice.RandRange(0, Many - 1);
	for (int32 i = 0; i < N; ++i) Fleet[(From + i * Many / FMath::Max(N, 1)) % Many].bChest = true;
	Loot->Seen += N;
}

/** What the player didn't catch waits at the start arch. One that is already flying still arrives, unless it's all of them. */
void ADropShow::ChestsAshore(bool bAll)
{
	ALootField* Loot = Round ? Round->Loot() : nullptr;
	for (FBoat& B : Fleet)
	{
		if (!B.bChest || (!bAll && B.Thrown >= 0.f)) continue;
		const FVector2f At = River(First[0]);
		if (Loot) { Loot->Drop(FVector(At.X, At.Y, Round->Arms()->Floor(At, Crowd().Grid.HeightAt(At), true)), false); --Loot->Seen; }
		B.bChest = false; B.Thrown = -1.f;
	}
}

/** They look like every other chest, because they are drawn with the round's own props. */
void ADropShow::DrawBorrowed(FPropArt& Props)
{
	const float Size = BoatSize();
	if (!Wish.bOn || !Car || !Afloat() || Size <= .02f) return;
	for (FBoat& B : Fleet)
	{
		if (!B.bChest) continue;
		FTransform At(FRotator(0, B.At.Rotator().Yaw + 90., 0).Quaternion(), B.At.TransformPositionNoScale(ChestAt * Size), FVector(1.15 * Size));
		if (B.Thrown >= Tossed)
		{
			const float A = FMath::Clamp((B.Thrown - Tossed) / (CatchAt - Tossed), 0.f, 1.f);
			At.SetLocation(FMath::Lerp(B.From, Car->GetActorLocation() + FVector(0, 0, 90), (double)A) + FVector(0, 0, 420. * A * (1.f - A)));
			At.SetRotation(FRotator(A * 360.f, B.At.Rotator().Yaw, 0).Quaternion());
		}
		Props.Put("LootBox", At, "Loot_Idle", float(RowTime));
		// The same column of light that every chest has, so you find it from the other end of the map.
		if (AFxField* Fx = B.Thrown < 0.f ? Round->Fx() : nullptr)
		{
			const float Broad = FMath::Clamp(float(FVector::Dist2D(At.GetLocation(), Car->GetActorLocation())) / 90.f, 34.f, 230.f);
			const FVector Low = At.GetLocation() + FVector(0, 0, 160);
			Fx->Beam(Low, Low + FVector(0, 0, 4200), Broad, FLinearColor(.45f, .13f, 1.f), 2.f);
		}
	}
}

// ---------------------------------------------------------------- the saved round

void ADropShow::KeepRace(FMapKeep& K)
{
	if (!Round || !Water || Points.Num() < 3) return;
	int32 Seed = RiverDice.GetCurrentSeed();
	if (!K.Reads() && !Water->IsUp() && !Afloat() && !bGave && Seed == int32(uint32(Round->Seed()) * 37u + 11u)) return;
	K(TEXT("dice"), Seed, MIN_int32, MAX_int32);
	if (K.Reads()) RiverDice.Initialize(Seed);
	K(TEXT("rowTime"), RowTime, 0.); K(TEXT("pace"), Pace, 0.f, 1.f);
	K(TEXT("at"), LookAt, 0, 7); K(TEXT("onRamp"), bWasOnRamp);
	K(TEXT("jumpRest"), JumpRest); K(TEXT("splashRest"), SplashRest); K(TEXT("knockRest"), KnockRest);
	K(TEXT("knocked"), Knocked, 0); K(TEXT("caught"), Caught, 0);
	K.Who(TEXT("wet"), Wet); K.Who(TEXT("bumped"), Bumped);
	for (int32 i = 0; i < Many; ++i)
	{
		FBoat& B = Fleet[i];
		const auto Key = [i](const TCHAR* Field) { return FString::Printf(TEXT("%s%d"), Field, i); };
		K(*Key(TEXT("way")), B.Way, 0., Whole);
		K(*Key(TEXT("hop")), B.Hop); K(*Key(TEXT("speed")), B.HopSpeed); K(*Key(TEXT("tilt")), B.HopTilt);
		K(*Key(TEXT("passes")), B.Passes, -1, 1); K(*Key(TEXT("wave")), B.Wave);
		K(*Key(TEXT("ashore")), B.bAshore);
		// A thrown chest is already in the legacy incoming count. Never put it aboard again.
		bool bAboard = B.bChest && B.Thrown < 0.f;
		K(*Key(TEXT("chest")), bAboard);
		K(*Key(TEXT("move")), B.Move); K(*Key(TEXT("moveTime")), B.MoveTime); K(*Key(TEXT("rest")), B.Rest);
		FVector At = B.Rides.GetLocation();
		FQuat Turn = B.Rides.GetRotation();
		K(*Key(TEXT("pos")), At); K(*Key(TEXT("turn")), Turn);
		if (K.Reads())
		{
			B.Rides = FTransform(Turn, At);
			B.bChest = bAboard;
		}
	}
}

void ADropShow::Keep(FJsonObject& Into) const
{
	// Once a rower starts a throw, that chest goes straight to the car even after Continue.
	int32 N = 0, Incoming = 0;
	for (const FBoat& B : Fleet) if (B.bChest)
	{
		if (B.Thrown >= 0.f) ++Incoming;
		else ++N;
	}
	if (Incoming) Into.SetNumberField(TEXT("incoming"), Incoming);
	if (bGave) Into.SetBoolField(TEXT("gave"), true);
	if (N) Into.SetNumberField(TEXT("chests"), N);
	if (bBlooms) Into.SetBoolField(TEXT("blooms"), true);
}

void ADropShow::Return(const FJsonObject& O)
{
	double V = 0.;
	O.TryGetBoolField(TEXT("gave"), bGave);
	O.TryGetBoolField(TEXT("blooms"), bBlooms);
	if (O.TryGetNumberField(TEXT("chests"), V) && FMath::IsFinite(V))
	{
		const int32 N = FMath::RoundToInt32(FMath::Clamp(V, 0., double(Many)));
		for (int32 i = 0; i < N; ++i) Fleet[(i * 3) % Many].bChest = true;
		if (ALootField* Loot = Round->Loot()) Loot->Seen += N;
	}
}

// ---------------------------------------------------------------- the F1 menu

void ADropShow::TryMove()
{
	static const FName Moves[3] = { "Rower_Bonk", "Rower_Toss", "Rower_Cheer" };
	static int32 Next = 0;
	const FVector C = Car ? Car->GetActorLocation() : FVector::ZeroVector;
	FBoat* Best = &Fleet[0];
	for (FBoat& B : Fleet) if (FVector::DistSquared(B.At.GetLocation(), C) < FVector::DistSquared(Best->At.GetLocation(), C)) Best = &B;
	Best->Move = Moves[Next++ % 3];
	Best->MoveTime = 0.f;
}

void ADropShow::TryChest()
{
	for (FBoat& B : Fleet) if (!B.bChest) { B.bChest = true; if (Round && Round->Loot()) ++Round->Loot()->Seen; return; }
}

void ADropShow::TryHop()
{
	if (!Car) return;
	FBoat* Best = nullptr;
	for (FBoat& B : Fleet) if (!Best || FVector::DistSquared(B.At.GetLocation(), Car->GetActorLocation()) < FVector::DistSquared(Best->At.GetLocation(), Car->GetActorLocation())) Best = &B;
	if (Best && Best->Hop == 0.f) Best->HopSpeed = 1100.f;
}

bool ADropShow::TryCatch()
{
	if (!Wish.bOn || !bUp || T < Starts || !Car || !Round || Round->IsOver()) return false;
	const FVector C = Car->GetActorLocation();
	FBoat* Best = nullptr;
	for (FBoat& B : Fleet)
		if (B.bChest && B.Thrown < 0.f && (!Best || FVector::DistSquared(B.At.GetLocation(), C) < FVector::DistSquared(Best->At.GetLocation(), C))) Best = &B;
	if (!Best) return false;
	ThrowChest(*Best);
	return true;
}

FString ADropShow::Told() const
{
	if (!bHasArt) return TEXT("Stays away, its models are missing");
	if (!Water || !Round) return TEXT("-");
	int32 N = 0;
	for (const FBoat& B : Fleet) N += B.bChest;
	if (bUp) return FString::Printf(TEXT("%.0f s, %d chests on boats, %d have splashed"), FMath::Min(T, 999.f), N, Wet.Num());
	const int32 Left = WavesToGo();
	return Left > 100 ? FString(TEXT("Doesn't fall in this round")) : FString::Printf(TEXT("Falls in %d waves"), Left);
}

static FTunePageMaker DropPage(TEXT("The Drop show"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	P.Group = ETuneGroup::Maps;
	UTunePanel* Me = &Panel;
	using W = FDropWishes;
	W& Mine = ADropShow::Wish;
	const auto Do = [Me](TFunction<void(ADropShow&)> What) { return [Me, What] { if (ADropShow* S = ADropShow::Here(Me->World())) What(*S); }; };
	const auto Flag = [&P, &Mine](const TCHAR* Name, FName Key, bool W::* Which) { P.Switch(Name, Key, [&Mine, Which] { return Mine.*Which; }, [&Mine, Which](bool b) { Mine.*Which = b; }).Starts(FDropWishes().*Which).EveryCar(); };
	const auto Num = [&P, &Mine](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, float W::* Which)
	{
		P.Number(Name, Unit, Key, Step, Least, Most, Digits, [&Mine, Which] { return (double)(Mine.*Which); }, [&Mine, Which](double V) { Mine.*Which = V; }).Starts(FDropWishes().*Which).EveryCar();
	};
	P.Action(TEXT("Right now"), [] {}, [Me] { const ADropShow* S = ADropShow::Here(Me->World()); return S ? S->Told() : FString(TEXT("-")); });
	P.Action(TEXT("Drop now"), [Me] { if (AMovingWater* M = AMovingWater::Get(Me->World())) M->Try(true); });
	P.Action(TEXT("Slurp now"), [Me] { if (AMovingWater* M = AMovingWater::Get(Me->World())) M->Try(false); });
	Flag(TEXT("The show: the drop, the regatta and the signs"), "DropShow", &W::bOn);
	// ---- what changes how the wave is played
	Flag(TEXT("Boats knock over surfers in the river"), "DropKnock", &W::bKnock);
	Flag(TEXT("Surfers stop at the river and splash"), "DropSplash", &W::bSplash);
	Flag(TEXT("The wave's chests ride on boats"), "DropChests", &W::bChests);
	Flag(TEXT("Waves behind the boats are ramps"), "DropRamps", &W::bRamps);
	Flag(TEXT("Boats hop over the car, or dive under it"), "DropHop", &W::bHop);
	Num(TEXT("Chests on top of the wave's own"), TEXT(""), "DropMoreChests", 1, 0, 6, 0, &W::MoreChests);
	Num(TEXT("Speed of the boats"), TEXT("m/s"), "DropSpeed", 1, 0, 30, 0, &W::Speed);
	Num(TEXT("A boat takes this share of a surfer's health"), TEXT(""), "DropHurts", .05, 0, 1, 2, &W::Hurts);
	Num(TEXT("How far a boat throws them"), TEXT("m"), "DropThrows", 1, 0, 30, 0, &W::Throws);
	Num(TEXT("How long surfers splash"), TEXT("s"), "DropSplashFor", .5, 0, 15, 1, &W::SplashFor);
	Num(TEXT("You catch a chest from"), TEXT("m"), "DropCatchFrom", 1, 1, 20, 0, &W::CatchFrom);
	// ---- what it looks like
	Num(TEXT("Height of the boats over the water"), TEXT("m"), "DropLift", .05, -1, 2, 2, &W::Lift);
	Num(TEXT("How far over the car's roof they hop"), TEXT("m"), "DropHopOver", .1, 0, 5, 1, &W::HopOver);
	Num(TEXT("Height of the wave behind a boat"), TEXT("x"), "DropWaveHigh", .1, 0, 3, 1, &W::WaveHigh);
	Num(TEXT("Size of the drop on the tap"), TEXT("x"), "DropSize", .1, .3, 3, 1, &W::DropSize);
	Flag(TEXT("The marigolds bloom afterwards"), "DropBloom", &W::bBloom);
	Flag(TEXT("The boats cast shadows"), "DropShadows", &W::bShadows);
	P.Action(TEXT("Next move of the closest rower"), Do([](ADropShow& S) { S.TryMove(); }));
	P.Action(TEXT("The closest boat hops"), Do([](ADropShow& S) { S.TryHop(); }));
	P.Action(TEXT("One more chest on a boat"), Do([](ADropShow& S) { S.TryChest(); }));
	P.Action(TEXT("Throw the nearest boat chest to the car"), Do([Me](ADropShow& S) { if (!S.TryCatch()) Me->Say(TEXT("Wait for the race to start and put a chest on a boat")); }));
	P.Choice(TEXT("The signs"), NAME_None, [] { return TArray<FString>{ TEXT("As the round says"), TEXT("Tomorrow"), TEXT("Today and now") }; }, [&Mine] { return Mine.Signs; }, [&Mine](int32 i) { Mine.Signs = i; }).Starts(0);
	P.Switch(TEXT("Show what the wheels feel"), NAME_None, [&Mine] { return Mine.bShowSolid; }, [&Mine](bool b) { Mine.bShowSolid = b; }).Starts(0);
}, [](UWorld* World) { return ADropShow::Here(World) != nullptr; });

static void AddDropShadowSwitch()
{
	FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
	Sw.Key = "DropShadows"; Sw.Category = TEXT("MapSpeed"); Sw.Title = TEXT("The Drop show: the boats cast shadows");
	Sw.bPrice = true; // only to compare, never saved. For good it's a line on The Drop show
	Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
	Sw.Apply = [](float Val) { ADropShow::Wish.bShadows = Val > 0.5f; };
}
static FDelayedAutoRegisterHelper RegisterDropShadows(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddDropShadowSwitch); });
