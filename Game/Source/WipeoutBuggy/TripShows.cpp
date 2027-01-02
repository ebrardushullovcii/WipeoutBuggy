#include "TripShows.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "GameFramework/PlayerController.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	FVector2f Flat(const FVector& P) { return FVector2f(float(P.X), float(P.Y)); }
	float YawOf(const FVector2f& Way) { return FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); }
	float Ease(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	const FLinearColor Steam(.92f, .97f, 1.f), SnowWhite(.93f, .96f, 1.f), Foam(.85f, .96f, 1.f), Mud(.78f, .42f, .22f), Straw(.95f, .76f, .3f), Dust(.8f, .78f, .74f);
}

void FTripShows::Start(ARoadTrip& Trip)
{
	Dice.Initialize(Trip.Seed() * 13 + 5);
	Lines.Reset();
	TripTables::Read(TEXT("trip_shows.csv"), [&](const FDataRow& R)
	{
		FTripShow& S = Lines.AddDefaulted_GetRef();
		S.Name = R.Name("Name"); S.Land = R.Name("Land"); S.Sound = R.Name("Sound"); S.Title = R.Text("Title"); S.Line = R.Text("Line");
		static const FName Kinds[] = { "Roll", "Solid", "Fall", "Burst" };
		for (int32 i = 0; i < 4; ++i) if (R.Name("Kind") == Kinds[i]) S.Kind = FTripShow::EKind(i);
		S.Half = R.Num("Half"); S.Long = R.Num("Long"); S.Speed = R.Num("Speed"); S.Warning = R.Num("Warning"); S.Count = R.Int("Count"); S.Tall = R.Num("Tall");
		S.Hurts = R.Num("Hurts"); S.HurtsCar = R.Num("HurtsCar"); S.Throw = R.Num("Throw"); S.Up = R.Num("Up");
	});
	Sea.Setup(&Trip, TEXT("props.json"), true);
	Next = TripSettings::ShowEvery * .6f;
}

void FTripShows::NewLand()
{
	for (FLive& L : Live) Remove(L);
	Live.Reset(); Bits.Reset();
	for (FDrop& D : Drops) for (UStaticMeshComponent* C : { D.Open, D.Shut }) if (IsValid(C)) C->DestroyComponent();
	Drops.Reset();
	Next = FMath::Min(TripSettings::ShowEvery * .4f, 30.f);
	Turn = 0;
}

void FTripShows::Remove(FLive& L)
{
	for (UStaticMeshComponent* C : L.Models) if (IsValid(C)) C->DestroyComponent();
	L.Models.Reset();
}

UStaticMeshComponent* FTripShows::Model(ARoadTrip& Trip, const TCHAR* Path)
{
	const FString Whole = FString(FCString::Strncmp(Path, TEXT("Trip/"), 5) ? TEXT("/Game/Art/Maps/") : TEXT("/Game/Art/")) + Path;
	UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, *(Whole + TEXT(".") + FPaths::GetCleanFilename(Whole)));
	if (!Shape) return nullptr;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Trip);
	C->SetMobility(EComponentMobility::Movable);
	C->SetStaticMesh(Shape);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetGenerateOverlapEvents(false);
	C->SetVisibility(false);
	C->RegisterComponent();
	return C;
}

void FTripShows::Ready(ARoadTrip& Trip, FName Land)
{
	if (Pieces.Contains(Land)) return;
	TUniquePtr<FPropArt>& Art = Pieces.Add(Land, MakeUnique<FPropArt>());
	if (const FString File = FString::Printf(TEXT("pieces-%s.json"), *Land.ToString()); FPropArt::Exists(File)) Art->Setup(&Trip, *File, true);
	// Loaded in the background while the land is still quiet.
	static const FName Wave[] = { "BigWave", "BigWaveEnd_L", "BigWaveEnd_R", "Kernel", "Pop_Burst" }, Own[] = { "Moon_popcorn", "Ice_Inside", "Ice_Cube_1", "Combine", "Combine_Wheel", "Hay_Bale", "Avalanche_Front_A", "Avalanche_Front_B", "Avalanche_Lump", "Avalanche_Catch" };
	for (const FName Name : Wave) Sea.Need(Name);
	for (const FName Name : Own) Art->Need(Name);
}

bool FTripShows::Begin(ARoadTrip& Trip, FName Which)
{
	const int32 Index = Lines.IndexOfByPredicate([Which](const FTripShow& S) { return S.Name == Which; });
	if (Index == INDEX_NONE || Trip.IsOver() || !Trip.Land) return false;
	const FTripShow& S = Lines[Index];
	Ready(Trip, S.Land);
	FLive& L = Live.AddDefaulted_GetRef();
	L.Line = Index;
	const double Clock = Trip.Crowd()->Clock();
	const float Warn = S.Warning * TripSettings::Warning;
	L.Lands = Clock + Warn;
	const FVector CarAt = Trip.Car()->GetActorLocation(), Speed = Trip.Car()->GetState().Velocity;
	const FVector2f Here = Flat(CarAt), Soon = Here + Flat(Speed) * (Warn + 1.5f) * .7f;
	TArray<FTripDanger>& Dangers = Trip.Enemies().Dangers;
	if (S.Kind == FTripShow::EKind::Roll || S.Kind == FTripShow::EKind::Solid)
	{
		// From ahead and a little from the side: everybody sees it coming, and there is always a way around it.
		const FVector2f Ahead = (Trip.Ahead(10.f) - Trip.Ahead(0.f)).GetSafeNormal();
		const float Turned = (Dice.FRand() < .5f ? -1.f : 1.f) * Dice.FRandRange(125.f, 160.f);
		L.Way = Ahead.GetRotated(Turned);
		FVector2f Through = Soon;
		if (S.Name == "Flight9")
		{
			// A plane lands on a runway if there is one.
			constexpr double Strip = FEndlessLand::RunwayStrip * 100.;
			const double Lane = (FMath::FloorToDouble(Through.X / Strip) + .5) * Strip;
			if (FMath::Abs(Lane - Through.X) < 11000. && Trip.Land->AllZones()[Trip.ZoneIndex].Name == "Airport") { Through.X = float(Lane); L.Way = FVector2f(0.f, L.Way.Y < 0.f ? -1.f : 1.f); }
		}
		else if (Trip.Land->IsCity())
		{
			// Everything that drives keeps to the street.
			FVector2D To(Through);
			float Yaw = 0.f;
			if (Trip.Land->ToRoad(To, 0., Yaw))
			{
				const FVector2f Way(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw)));
				Through = FVector2f(To);
				L.Way = FVector2f::DotProduct(Way, L.Way) < 0.f ? -Way : Way;
			}
		}
		const float Far = S.Long * 100.f;
		L.At = Through - L.Way * (Far * (S.Name == "Flight9" ? .62f : .42f));
		FTripDanger& D = Dangers.AddDefaulted_GetRef();
		D.Kind = FTripDanger::EKind::Lane; D.At = L.At; D.Way = L.Way; D.Length = Far; D.Radius = S.Half * 100.f; D.By = S.Name;
		D.Born = Clock; D.Lands = L.Lands; D.Ends = L.Lands + .8;
		if (S.Name == "DuckFlood") for (int32 i = 0; i < 3; ++i) L.Models.Add(Model(Trip, TEXT("Redwater/Meshes/Rubber_duck")));
		else if (S.Name == "Flight9") L.Models.Add(Model(Trip, TEXT("Airport/Meshes/Whole_plane_1_float")));
		else if (S.Name == "SnowHead") L.Models.Add(Model(Trip, TEXT("Ski/Meshes/Snowman_head_float")));
	}
	else for (int32 i = 0; i < S.Count; ++i)
	{
		// Around the place where the car will be, one after another. The first few are close enough to matter.
		const float A = i * 2.4f + Dice.FRand(), R = S.Count == 1 ? 0.f : S.Long * 100.f * FMath::Sqrt((i + .6f) / S.Count);
		FSpot P;
		P.At = (S.Count == 1 ? Here : Soon) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
		P.Lands = L.Lands + (S.Count == 1 ? 0. : .16 * ((i * 7) % S.Count));
		P.Size = Dice.FRandRange(.85f, 1.2f);
		L.Spots.Add(P);
		FTripDanger& D = Dangers.AddDefaulted_GetRef();
		// What only throws the car up is a toy and no danger, so test drivers needn't run from it. Its ground lights up all the same.
		D.Kind = FTripDanger::EKind::Circle; D.At = P.At; D.Radius = S.Half * 100.f * (S.Count == 1 ? .25f : 1.f); D.By = S.Name; D.bToy = S.HurtsCar <= 0.f;
		D.Born = P.Lands - Warn; D.Lands = P.Lands; D.Ends = P.Lands + .1;
	}
	NewBegin(Trip, S, L);
	Last = S.Name;
	Trip.Say(S.Title + TEXT("   /   ") + S.Line, true);
	if (!S.Sound.IsNone() && S.Sound != "None") Trip.Noise2D(S.Sound);
	return true;
}

void FTripShows::Strike(ARoadTrip& Trip, FSurfer& Who, const FTripShow& S, const FVector2f& Out)
{
	ACrowd& C = *Trip.Crowd();
	FDamageFrom From;
	From.Weapon = S.Name;
	From.bEnvironment = true;
	++Hits;
	const bool bBoss = Who.Info->bBoss;
	// A boss only feels it.
	C.Hurt(Who, Who.MaxHealth * (bBoss ? .03f : S.Hurts * .01f) * TripSettings::ShowCrowd, From);
	if (bBoss) return;
	C.KnockDown(Who, FVector(Out.X * S.Throw * 100.f, Out.Y * S.Throw * 100.f, S.Up * 100.f * Dice.FRandRange(.8f, 1.2f)));
}

void FTripShows::Roll(ARoadTrip& Trip, FLive& L, const FTripShow& S, float Dt)
{
	const float Was = L.Gone;
	L.Gone += S.Speed * 100.f * Dt;
	const FVector2f Side(-L.Way.Y, L.Way.X), Front = L.At + L.Way * L.Gone;
	const float Half = S.Half * 100.f * (S.Name == "SnowHead" ? FMath::Lerp(.5f, 1.25f, L.Gone / (S.Long * 100.f)) : 1.f), Deep = S.Kind == FTripShow::EKind::Solid ? FMath::Min(Half, 900.f) : 450.f;
	// The plane only touches the ground after the first third.
	const bool bFlies = S.Name == "Flight9" && L.Gone < S.Long * 30.f;
	if (bFlies) return;
	ACrowd& C = *Trip.Crowd();
	TArray<FSurfer*> Hit;
	// In pieces, so that only people near the wall are looked at.
	const int32 Parts = FMath::Max(1, FMath::CeilToInt(Half / FMath::Max(Deep, 1.f)));
	for (int32 i = 0; i < Parts; ++i)
	{
		const FVector2f P = Front + Side * (((i + .5f) / Parts * 2.f - 1.f) * Half);
		C.Near(P, Deep * 1.45f, [&](const FSurfer& X)
		{
			const FVector2f To = X.Flat() - Front;
			const float Along = FVector2f::DotProduct(To, L.Way), Across = FVector2f::DotProduct(To, Side);
			if (X.bDead || X.bOurs || Along > Deep || Along < -Deep - (L.Gone - Was) || FMath::Abs(Across) > Half || L.Who.Contains(X.Id)) return;
			if (FSurfer* Him = C.Find(X.Id)) { L.Who.Add(X.Id); Hit.Add(Him); }
		});
	}
	for (FSurfer* X : Hit)
	{
		const float Across = FVector2f::DotProduct(X->Flat() - Front, Side) / FMath::Max(Half, 1.f);
		const FVector2f Out = S.Kind == FTripShow::EKind::Solid ? (L.Way * .55f + Side * (Across < 0.f ? -1.f : 1.f)).GetSafeNormal() : L.Way;
		const FVector2f At = X->Flat();
		Strike(Trip, *X, S, Out);
		if (S.Name == "Combine" && Bits.Num() < 60) Bits.Add({ "Hay_Bale", At - L.Way * 250.f, Dice.FRand() * 360.f, 1.5f, 14.f });
	}
	// The car: once, and not when it flies over.
	ABuggyPawn& Car = *Trip.Car();
	const FVector P = Car.GetActorLocation();
	const FVector2f To = Flat(P) - Front;
	const float Along = FVector2f::DotProduct(To, L.Way), Across = FVector2f::DotProduct(To, Side), Up = float(P.Z) - Trip.FloorAt(Flat(P));
	// The ice cube carries a ramp in front. Whoever meets it in the middle and head on goes up it and through the groove on top.
	if (const FVector V = Car.GetState().Velocity; S.Name == "IceCube" && !L.bCar && Along > Deep && Along < 2050.f && FMath::Abs(Across) < 430.f && FVector2f::DotProduct(Flat(V), L.Way) < -500.f)
	{
		L.bCar = true;
		Car.Toss(FVector(V.X, V.Y, 2050.f));
		Car.AddBoost(.5f);
		Trip.TakeStars(10, 0);
		Trip.Say(TEXT("Up the ice ramp!"), true); Trip.Noise2D("TripIceRamp");
		return;
	}
	if (L.bCar || FMath::Abs(Along) > Deep + 150.f || FMath::Abs(Across) > Half + 100.f) return;
	const bool bOver = S.Kind == FTripShow::EKind::Solid ? Up > S.Tall * 100.f : Car.GetState().GroundedWheels == 0 && Up > 170.f;
	L.bCar = true;
	if (bOver) { Trip.Say(TEXT("Right over it!"), true); Trip.Noise2D("TripOver"); Trip.TakeStars(5, 0); Car.AddBoost(.3f); return; }
	Trip.Enemies().Hit(Trip, S.HurtsCar * TripSettings::ShowCar, S.Name, Flat(P) - L.Way * 300.f, 0.f);
	// Pushed along, and a little up. That's a way to travel, too.
	const FVector2f Push = S.Kind == FTripShow::EKind::Solid ? (L.Way * .7f + Side * (Across < 0.f ? -.8f : .8f)) : L.Way;
	Car.Toss(FVector(Push.X * S.Throw * 90.f, Push.Y * S.Throw * 90.f, 420.f));
}

void FTripShows::Spots(ARoadTrip& Trip, FLive& L, const FTripShow& S)
{
	const double Clock = Trip.Crowd()->Clock();
	for (FSpot& P : L.Spots)
	{
		if (P.bDone || Clock < P.Lands) continue;
		P.bDone = true;
		const float Wide = S.Half * 100.f;
		const FVector Ground(P.At.X, P.At.Y, Trip.FloorAt(P.At));
		for (FSurfer* X : Trip.Crowd()->Gather(P.At, Wide))
		{
			if (X->bOurs) continue;
			const FVector2f Out = X->Flat() - P.At;
			Strike(Trip, *X, S, Out.IsNearlyZero() ? FVector2f(1.f, 0.f) : Out.GetSafeNormal());
		}
		ABuggyPawn& Car = *Trip.Car();
		const FVector At = Car.GetActorLocation();
		const bool bOn = Car.GetState().GroundedWheels > 0 && FVector2f::Distance(Flat(At), P.At) < Wide + 60.f;
		if (bOn && S.HurtsCar > 0.f) Trip.Enemies().Hit(Trip, S.HurtsCar * TripSettings::ShowCar, S.Name, P.At, S.Throw * 60.f);
		else if (bOn)
		{
			const FVector V = Car.GetState().Velocity;
			Car.Toss(FVector(V.X, V.Y, S.Up * 75.f));
			Car.AddBoost(.15f);
		}
		if (S.Name == "WhyLever") { Trip.Fx()->Ring(Ground + FVector(0., 0., 80.), Wide, FLinearColor(1.f, .85f, .25f), 1.1f); continue; }
		NewBurst(Trip, S, Ground, int32(&P - L.Spots.GetData()));
		Trip.Fx()->Splash(Ground, S.Kind == FTripShow::EKind::Burst ? 1.7f : 1.2f, S.Kind == FTripShow::EKind::Burst ? EFxLook::Water : EFxLook::Heat);
		if (S.Kind == FTripShow::EKind::Fall && FVector2f::Distance(Flat(At), P.At) < 4500.f) Trip.Noise(S.Name == "CatPaw" ? "trip_cat_paw" : "TripPopcornLands", Ground);
	}
}

void FTripShows::Step(ARoadTrip& Trip, float Dt)
{
	Ready(Trip, Trip.Land->AllZones()[Trip.Land->MainLand()].Name);
	if ((Next -= Dt) <= 0.f)
	{
		Next = FMath::Max(TripSettings::ShowEvery, 8.f) * Dice.FRandRange(.85f, 1.15f);
		const FName Here = Trip.Land->AllZones()[Trip.ZoneIndex].Name;
		TArray<FName> Own;
		for (const FTripShow& S : Lines) if (S.Land == Here) Own.Add(S.Name);
		// In turn, so that a land with two shows both of them.
		if (TripSettings::ShowEvery > 0.f && Own.Num() && Live.IsEmpty() && Trip.Moment.HoldLeft <= 0.f && !Trip.BossId && !Trip.Enemies().HasShow()) Begin(Trip, Own[Turn++ % Own.Num()]);
	}
	const double Clock = Trip.Crowd()->Clock();
	for (int32 i = Live.Num() - 1; i >= 0; --i)
	{
		FLive& L = Live[i];
		const FTripShow& S = Lines[L.Line];
		bool bPast = false;
		if (L.Spots.Num()) { Spots(Trip, L, S); bPast = Clock > L.Lands + .16 * S.Count + 2.2; }
		else if (Clock >= L.Lands) { Roll(Trip, L, S, Dt); bPast = L.Gone > S.Long * 100.f; }
		if (bPast) { Remove(L); Live.RemoveAt(i); }
	}
	for (int32 i = Bits.Num() - 1; i >= 0; --i) if ((Bits[i].Left -= Dt) <= 0.f) Bits.RemoveAtSwap(i);
}

void FTripShows::Put(FName Piece, const FTransform& At, FName Clip, float Time, FPropMemo* Memo, float Flash)
{
	if (Sea.Has(Piece)) { Sea.Put(Piece, At, Clip, Time, Memo, 1.f, Flash); return; }
	for (auto& Pair : Pieces) if (Pair.Value->Has(Piece)) { Pair.Value->Put(Piece, At, Clip, Time, Memo, 1.f, Flash); return; }
}

void FTripShows::Draw(ARoadTrip& Trip, float Dt)
{
	Sea.Begin();
	for (auto& Pair : Pieces) Pair.Value->Begin();
	const double Clock = Trip.Crowd()->Clock();
	const float T = float(FMath::Fmod(Clock, 400.));
	const bool bPuff = Clock >= Puffs || Clock < Puffs - 1.;
	if (bPuff) Puffs = Clock + .09;
	DrawDrops(Trip);
	AFxField& Fx = *Trip.Fx();
	const auto OnGround = [&](const FVector2f& P, float Up = 0.f) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); };
	FVector Look = Trip.Car()->GetActorLocation();
	const FVector2f Mine = Flat(Look);
	FRotator Aim;
	if (const APlayerController* PC = Trip.GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(Look, Aim);
	const FVector2f Eye = Flat(Look);
	for (FLive& L : Live)
	{
		const FTripShow& S = Lines[L.Line];
		const FVector2f Side(-L.Way.Y, L.Way.X), Front = L.At + L.Way * L.Gone;
		const float Half = S.Half * 100.f, Far = S.Long * 100.f, Yaw = YawOf(L.Way);
		// It grows out of the ground where it starts, and goes back into it at the end.
		if (S.Kind == FTripShow::EKind::Solid)
		{
			const FVector2f To = Mine - Eye, Him = Front - Eye;
			const float Share = FVector2f::DotProduct(Him, To) / FMath::Max(To.SizeSquared(), 1.f);
			const bool bHides = TripSettings::bClearView && L.Gone > 0.f && Clock > L.Lands + 1.5 && FMath::Abs((Him - To * FMath::Clamp(Share, 0.f, .9f)).Size()) < FMath::Min(Half, 900.f) + 300.f && Share < .9f;
			L.Room = FMath::Clamp(L.Room + (bHides ? -2.5f : 1.5f) * Dt, 0.f, 1.f);
		}
		const float Up = Ease(L.Room) * Ease(float(Clock - L.Lands + .9) / 1.1f) * Ease((Far - L.Gone) / (S.Speed * 90.f + 1.f));
		if (S.Name == "TidalWave" || S.Name == "FlashFlood" || S.Name == "DuckFlood")
		{
			if (Up <= 0.f) continue;
			constexpr float Each = 2000.f;
			const int32 Many = FMath::Max(1, FMath::RoundToInt(Half * 2.f / Each));
			const float Wide = Half * 2.f / Many, Size = S.Name == "TidalWave" ? 1.25f : 1.05f;
			const FQuat Face = FPropArt::Facing(Yaw + 180.f);
			for (int32 i = 0; i < Many; ++i)
			{
				const FVector2f Mid = Front + Side * ((i + .5f) * Wide - Half), A = Mid - Side * (Wide * .5f), B = Mid + Side * (Wide * .5f);
				const float Low = Trip.FloorAt(A), High = Trip.FloorAt(B);
				const FQuat Lean(FVector(L.Way.X, L.Way.Y, 0.), FMath::Atan2(High - Low, Wide));
				const float Fat = Size * (i % 2 ? .93f : 1.f);
				Put("BigWave", FTransform(Lean * Face, FVector(Mid.X, Mid.Y, (Low + High) * .5f - 520.f * (1.f - Up)), FVector(Wide * 1.06f / Each, Fat, Fat)), NAME_None, 0.f, i < 24 ? &L.Memo[i] : nullptr);
			}
			const FVector2f Left = Front - Side * Half, Right = Front + Side * Half;
			Put("BigWaveEnd_R", FTransform(Face, OnGround(Right, -520.f * (1.f - Up)), FVector(Size)));
			Put("BigWaveEnd_L", FTransform(Face, OnGround(Left, -520.f * (1.f - Up)), FVector(Size)));
			if (bPuff) for (int32 i = 0; i < 9; ++i)
			{
				const FVector2f P = Front + L.Way * 300.f + Side * (Dice.FRandRange(-1.f, 1.f) * Half);
				Fx.Puff(OnGround(P, 90.f), 320.f, S.Name == "FlashFlood" ? FMath::Lerp(Foam, Mud, .35f) : Foam, .6f, .55f, .1f, FVector(L.Way.X, L.Way.Y, .5f) * 700.);
			}
			for (int32 i = 0; i < L.Models.Num(); ++i) if (UStaticMeshComponent* C = L.Models[i])
			{
				const FVector2f P = Front - L.Way * 150.f + Side * ((i - 1) * Half * .58f);
				C->SetWorldTransform(FTransform(FRotator(9.f * FMath::Sin(T * 2.3f + i), Yaw + 12.f * FMath::Sin(T * 1.1f + i * 2.f), 8.f * FMath::Sin(T * 1.9f + i * 1.3f)), OnGround(P, 420.f * Up - 700.f * (1.f - Up)), FVector(.62f)));
				C->SetVisibility(true);
			}
		}
		else if (S.Name == "Avalanche")
		{
			if (Up <= 0.f) continue;
			const int32 N = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 780.f), 3, 14);
			for (int32 i = 0; i < N; ++i)
			{
				const float V = FMath::Lerp(-Half, Half, (i + .5f) / N), Wild = FMath::Sin(T * 6.f + i * 2.3f);
				const FVector2f P = Front + L.Way * (Wild * 45.f - 100.f - FMath::Abs(V) * .12f) + Side * V;
				Put(i & 1 ? "Avalanche_Front_B" : "Avalanche_Front_A", FTransform(FRotator(4.f * FMath::Sin(T * 5.f + i * 1.7f), Yaw, 0.f), OnGround(P, -30.f), FVector(FMath::Max(Up, .45f), FMath::Max(Half * 2.f / N / 780.f, .8f), Up * (1.15f + .08f * Wild))), NAME_None, 0.f, &L.Memo[i]);
			}
			for (int32 i = 0; i < 10; ++i)
			{
				const float Luck = FMath::Frac(i * .618f), V = FMath::Lerp(-Half, Half, (i + .5f) / 10.f), Hop = FMath::Abs(FMath::Sin(T * (3.2f + Luck) + i * 2.1f)), Big = (i % 5 == 2 ? 1.25f : .55f + .8f * Luck) * Up;
				Put(i % 5 == 2 ? "Avalanche_Catch" : "Avalanche_Lump", FTransform(FQuat(FRotator(0, Yaw, 0)) * FQuat(FRotator(-FMath::Fmod(T * (260.f + 90.f * Luck) + i * 40.f, 360.f), 0, 0)) * FQuat(FRotator(0, i * 71.f, 0)),
					OnGround(Front + L.Way * (260.f + 420.f * Luck) + Side * V, 75.f * Big + 260.f * Hop * Up), FVector(FMath::Max(Big, .01f))), NAME_None, 0.f, &L.Memo[14 + i]);
			}
			if (bPuff) for (int32 i = 0; i < 10; ++i)
				Fx.Puff(OnGround(Front + L.Way * 200.f + Side * (Dice.FRandRange(-1.f, 1.f) * Half), 150.f), 480.f, SnowWhite, .9f, .6f, .1f, FVector(L.Way.X * 500., L.Way.Y * 500., 320.));
		}
		else if (S.Name == "IceCube")
		{
			// It slides, hits the deck's joints and turns a little.
			if (Up <= 0.f) continue;
			const FTransform At(FRotator(2.f * FMath::Sin(T * 7.f), Yaw + 20.f * FMath::Sin(L.Gone * .0006f), 2.f * FMath::Sin(T * 5.f)), OnGround(Front, 20.f - 1300.f * (1.f - Up)), FVector(1.05f));
			Put("Ice_Inside", At, NAME_None, 0.f, &L.Memo[0]);
			Put("Ice_Cube_1", At, NAME_None, 0.f, &L.Memo[1]);
			if (bPuff) for (int32 i = 0; i < 5; ++i) Fx.Puff(OnGround(Front + L.Way * 500.f + Side * Dice.FRandRange(-600.f, 600.f), 60.f), 240.f, Foam, .5f, .5f, .1f, FVector(L.Way.X, L.Way.Y, .6f) * 600.);
		}
		else if (S.Name == "Combine")
		{
			if (Up <= 0.f) continue;
			const FQuat Face = FPropArt::Facing(Yaw);
			const FVector Base = OnGround(Front, -900.f * (1.f - Up));
			Put("Combine", FTransform(Face, Base), "Combine_Drive", T, &L.Memo[0]);
			static const FVector2f Wheels[] = { { 190.f, -725.f }, { 190.f, 725.f }, { -470.f, -725.f }, { -470.f, 725.f } };
			for (int32 i = 0; i < 4; ++i)
			{
				const float R = i < 2 ? 230.f : 175.f;
				const FVector2f P = Front + L.Way * Wheels[i].X + Side * Wheels[i].Y;
				Put("Combine_Wheel", FTransform(Face * FQuat(FVector::ForwardVector, -FMath::Fmod(L.Gone / R, UE_TWO_PI)), FVector(P.X, P.Y, Base.Z + R), FVector(1.6f, R / 100.f, R / 100.f)), NAME_None, 0.f, &L.Memo[1 + i]);
			}
			if (bPuff) for (int32 i = 0; i < 4; ++i) Fx.Puff(OnGround(Front + L.Way * 700.f + Side * Dice.FRandRange(-1100.f, 1100.f), 120.f), 260.f, Straw, .6f, .6f, .1f, FVector(0, 0, 350));
		}
		else if (S.Name == "Flight9")
		{
			UStaticMeshComponent* C = L.Models.Num() ? L.Models[0] : nullptr;
			if (!C) continue;
			// Down in the first third, then it rolls out. While the ground warns it is already in the air behind the runway.
			const float Early = FMath::Min(float(Clock - L.Lands), 0.f) * S.Speed * 100.f, Gone = L.Gone + Early, High = FMath::Max(0.f, 1.f - Gone / (Far * .3f));
			const FVector2f P = L.At + L.Way * Gone;
			const float Out = Ease((Far - L.Gone) / 2500.f);
			C->SetWorldTransform(FTransform(FRotator(7.f * FMath::Min(High, 1.f), Yaw, 2.f * FMath::Sin(T * 1.7f) * FMath::Min(High, 1.f)), OnGround(P, 3600.f * High * High), FVector(1.25f * FMath::Max(Out * Ease(L.Room), .02f))));
			C->SetVisibility(true);
			if (bPuff && High <= .05f) for (int32 i = 0; i < 6; ++i) Fx.Puff(OnGround(P - L.Way * 700.f + Side * Dice.FRandRange(-500.f, 500.f), 60.f), 360.f, Dust, .7f, .5f, 0.f, FVector(0, 0, 260));
		}
		else if (S.Name == "SnowHead")
		{
			UStaticMeshComponent* C = L.Models.Num() ? L.Models[0] : nullptr;
			if (!C) continue;
			// A hat makes it wider than the ball it is, about 12 m. It rolls about its own middle.
			const float R = Half * FMath::Lerp(.5f, 1.25f, L.Gone / Far), Drop = Clock < L.Lands ? FMath::Square(float(L.Lands - Clock)) * 900.f : 0.f;
			C->SetWorldTransform(FTransform(FQuat(FRotator(0., Yaw, 0.)) * FQuat(FVector::RightVector, L.Gone / R), OnGround(Front, R * .92f + Drop), FVector(R / 600.f * FMath::Max(Ease((Far - L.Gone) / 1200.f) * Ease(L.Room), .02f))));
			C->SetVisibility(Drop < 9000.f);
			if (bPuff && Drop <= 0.f) for (int32 i = 0; i < 5; ++i) Fx.Puff(OnGround(Front + Side * Dice.FRandRange(-R, R), 80.f), 300.f, SnowWhite, .6f, .6f, .1f, FVector(0, 0, 300));
		}
		NewDraw(Trip, S, L, Up, bPuff);
		for (int32 i = 0; i < L.Spots.Num(); ++i)
		{
			const FSpot& P = L.Spots[i];
			const float Left = float(P.Lands - Clock);
			if (S.Name == "CheeseRain")
			{
				if (Left > 1.6f || Left < -.9f) continue;
				// Down it comes, hops once and shrinks away.
				const float Hop = FMath::Clamp(-Left / .85f, 0.f, 1.f), High = Left > 0.f ? 5200.f * Left : 700.f * Hop * (1.f - Hop), Big = 7.5f * P.Size * (1.f - Hop * Hop);
				if (Big > .05f)
				{
					const FTransform At(FRotator(Left * 260.f, i * 71.f, Left * 190.f), OnGround(P.At, High + 55.f * Big), FVector(Big));
					Put("Moon_popcorn", At, NAME_None, 0.f, i < 24 ? &L.Memo[i] : nullptr, .4f); // lit up, because you mostly see its dark side
					// Yellow kernels that stick out all around, so from far away it doesn't look like a rock.
					static const FVector Out[] = { { 1., .2, .3 }, { -.6, .8, .2 }, { -.4, -.9, .3 }, { .2, .1, -1. }, { -.1, .2, 1. } };
					for (const FVector& To : Out)
					{
						const FVector Dir = At.TransformVectorNoScale(To.GetSafeNormal());
						Put("Kernel", FTransform(FQuat::FindBetweenNormals(FVector::YAxisVector, Dir), At.GetLocation() + Dir * 42.f * Big, FVector(Big * 1.3f)), "Kernel_Fly", 0.f, nullptr);
					}
				}
				if (Left <= 0.f && Left > -.6f) Put("Pop_Burst", FTransform(FRotator(0.f, i * 71.f, 0.f), OnGround(P.At, 30.f), FVector(11.f * P.Size)), "Pop_Burst", -Left, nullptr);
			}
			else if (S.Name == "Geysers" && Left < .5f && Left > -1.7f)
			{
				const float Tall = Left > 0.f ? 120.f : 1500.f * P.Size * Ease((1.7f + Left) / .9f);
				// A soft column, drops that shoot up inside it and fall apart at the top.
				if (Left <= 0.f) for (int32 k = 0; k < 2; ++k) Fx.LightBeam(OnGround(P.At, -60.f), OnGround(P.At, Tall * (1.f - .3f * k)), 230.f + 210.f * k, FLinearColor(.45f, .82f, 1.f), .5f, .5f - .2f * k);
				if (bPuff)
				{
					for (int32 k = 0; k < (Left > 0.f ? 1 : 4); ++k)
					{
						const float Share = Left > 0.f ? 0.f : Dice.FRand();
						Fx.Puff(OnGround(P.At + FVector2f(Dice.FRandRange(-70.f, 70.f), Dice.FRandRange(-70.f, 70.f)), 40.f + Tall * Share), 70.f + 90.f * Share, k % 2 ? FLinearColor(.55f, .86f, 1.f) : Steam, .45f, .5f, .1f, FVector(0, 0, 900));
					}
					if (Left <= 0.f) for (int32 k = 0; k < 3; ++k)
					{
						const float A = Dice.FRand() * UE_TWO_PI;
						Fx.Puff(OnGround(P.At, Tall * .96f), 110.f, Steam, .7f, .45f, .1f, FVector(FMath::Cos(A) * 520., FMath::Sin(A) * 520., -250.));
					}
				}
			}
			else if (S.Name == "WhyLever" && Left > 0.f && bPuff) for (int32 k = 0; k < 8; ++k)
			{
				// Dust rises all around before it happens.
				const float A = Dice.FRand() * UE_TWO_PI, R = 6000.f * FMath::Sqrt(Dice.FRand());
				Fx.Puff(OnGround(P.At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R, 40.f), 170.f, FLinearColor(1.f, .86f, .45f), 1.2f, .6f, .3f, FVector(0, 0, 420));
			}
		}
	}
	for (const FBit& B : Bits) Put(B.Piece, FTransform(FRotator(0., B.Yaw, 0.), OnGround(B.At, 45.f * B.Size), FVector(B.Size * FMath::Min(B.Left * 2.f, 1.f))));
	Sea.End();
	for (auto& Pair : Pieces) Pair.Value->End();
}
