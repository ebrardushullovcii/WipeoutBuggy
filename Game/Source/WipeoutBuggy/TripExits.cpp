#include "TripExits.h"
#include "BuggyPawn.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "EndlessLand.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripSecrets.h"
#include "TripTables.h"

namespace
{
	/** How many metres around a gate nothing else stands. */
	constexpr float Room = 21.f;
	/** Half the height of the sign, in cm. */
	constexpr float SignHigh = 350.f;

	UStaticMeshComponent* Solidless(ARoadTrip& Trip, UStaticMesh* Shape)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Trip);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Shape);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->RegisterComponent();
		return C;
	}

	UTextRenderComponent* Letters(ARoadTrip& Trip, float Size, const FColor& Color)
	{
		UTextRenderComponent* C = NewObject<UTextRenderComponent>(&Trip);
		C->SetMobility(EComponentMobility::Movable);
		C->SetHorizontalAlignment(EHTA_Center);
		C->SetVerticalAlignment(EVRTA_TextCenter);
		C->SetWorldSize(Size);
		C->SetTextRenderColor(Color);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->RegisterComponent();
		return C;
	}
}

void FTripExits::Open(ARoadTrip& Trip, int32 LandLeft, int32 LandRight, const FString& TextLeft, const FString& TextRight)
{
	Close();
	if (!Trip.Land || !Trip.Ground) return;
	const TArray<FLandZone>& Lands = Trip.Land->AllZones();
	if (!Lands.IsValidIndex(LandLeft) || !Lands.IsValidIndex(LandRight)) return;
	Gates[0].Land = LandLeft; Gates[0].Text = TextLeft; Gates[1].Land = LandRight; Gates[1].Text = TextRight;
	UStaticMesh* Box = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	for (int32 Side = 0; Side < 2; ++Side)
	{
		FGate& G = Gates[Side];
		const FLandZone& Z = Lands[G.Land];
		TripTables::Read(TEXT("trip_exits.csv"), [&](const FDataRow& R)
		{
			if (R.Name("Land") != Z.Name) return;
			FPart P;
			P.Mesh = R.Text("Part"); P.At = FVector(R.Num("X"), R.Num("Y"), R.Num("Z")) * 100.; P.Yaw = R.Num("Yaw"); P.Scale = R.Num("Scale");
			if (P.Mesh == TEXT("Opening")) G.Half = float(P.At.Y);
			else if (P.Mesh == TEXT("Board")) G.Board = P.At;
			else if (UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Art/") + P.Mesh + TEXT(".") + FPaths::GetCleanFilename(P.Mesh))))
			{
				G.Parts.Add(P);
				G.Meshes.Add(Solidless(Trip, Shape));
			}
			else UE_LOG(LogTemp, Warning, TEXT("An exit has no model %s"), *P.Mesh);
		});
		G.Sign = Solidless(Trip, Box);
		if (Paint)
		{
			UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Paint, G.Sign);
			M->SetVectorParameterValue("Color", FLinearColor(.012f, .03f, .06f));
			G.Sign->SetMaterial(0, M);
		}
		UTextRenderComponent* Name = Letters(Trip, 400.f, FColor(255, 250, 235));
		// Long names get smaller letters, so that they stay on the sign.
		const FString Title = Z.DisplayName.ToUpper();
		Name->SetWorldSize(FMath::Min(400.f, float(G.Board.Y) * 2.f / FMath::Max(Title.Len(), 1) * 1.45f));
		Name->SetText(FText::FromString(Title));
		G.Texts.Add(Name);
		if (!G.Text.IsEmpty())
		{
			UTextRenderComponent* Line = Letters(Trip, FMath::Min(230.f, float(G.Board.Y) * 2.f / G.Text.Len() * 1.6f), ColorOf(Side).ToFColor(true));
			Line->SetText(FText::FromString(G.Text));
			G.Texts.Add(Line);
		}
		for (UCapsuleComponent*& C : G.Posts)
		{
			C = NewObject<UCapsuleComponent>(&Trip);
			C->SetMobility(EComponentMobility::Movable);
			C->SetCollisionProfileName(TEXT("BlockAll"));
			C->SetCollisionObjectType(ECC_WorldStatic);
			C->SetGenerateOverlapEvents(false);
			C->SetCapsuleSize(130.f, 1100.f);
			C->RegisterComponent();
		}
	}
	bOpen = true;
	Place(Trip);
	Trip.Noise2D("TripExits");
}

void FTripExits::Place(ARoadTrip& Trip)
{
	const FVector Car = Trip.Car()->GetActorLocation();
	const FVector2f Ahead = (Trip.Ahead(10.f) - Trip.Ahead(0.f)).GetSafeNormal();
	TArray<TPair<FIntPoint, FLandThing>> Sights;
	Trip.Ground->AllSights(Sights);
	for (int32 i = 0; i < 9; ++i)
	{
		constexpr double Wide = FLandScenery::GiantStep * 100.;
		FLandThing Giant;
		if (!Trip.Ground->Scenery().Giant({ FMath::FloorToInt32(Car.X / Wide) + i % 3 - 1, FMath::FloorToInt32(Car.Y / Wide) + i / 3 - 1 }, Giant)) continue;
		// As if four sights stood around it.
		for (int32 k = 0; k < 4; ++k) { FLandThing T = Giant; T.At += FVector(FMath::Cos(k * UE_PI / 2.), FMath::Sin(k * UE_PI / 2.), 0.) * 5000.; Sights.Emplace(FIntPoint(0, 0), T); }
	}
	// The gates and the way to them clear the ground. What belongs to this land's secret has to stay.
	TArray<FVector2D> Secret;
	if (const FTripSecretSpot Spot = TripSecrets::Current(); Spot.bActive && !Spot.bSolved) for (const FVector& P : Spot.Points) Secret.Add(FVector2D(P));
	const auto Spoils = [&Secret](const FVector2D& P, double Near) { return Secret.ContainsByPredicate([&](const FVector2D& Q) { return FVector2D::Distance(P, Q) < Near; }); };
	// The best of some places around the way ahead: level, dry, and away from the big sights.
	FVector2f Best[2], Nose = Ahead;
	float Lowest = MAX_flt;
	for (int32 i = 0; i < 27; ++i)
	{
		const float Turn = ((i % 9 + 1) / 2) * (i % 2 ? 11.f : -11.f), Far = (FTripJourney::Ahead + (i / 9) * 14.f) * 100.f;
		const FVector2f Way = Ahead.GetRotated(Turn), Side(-Way.Y, Way.X);
		FVector2f At[2];
		float Bad = FMath::Abs(Turn) * .5f + (i / 9) * 3.f;
		for (int32 s = 0; s < 2; ++s)
		{
			At[s] = FVector2f(float(Car.X), float(Car.Y)) + Way * Far + Side * (FTripJourney::Aside * (s ? 100.f : -100.f));
			float Low = MAX_flt, High = -MAX_flt;
			for (int32 k = 0; k < 9; ++k)
			{
				const FVector2D P = FVector2D(At[s]) + (k ? FVector2D(FMath::Cos(k * UE_PI / 4.), FMath::Sin(k * UE_PI / 4.)) * 1300. : FVector2D::ZeroVector);
				const FLandMix Mix = Trip.Land->MixAt(P);
				const float Z = Trip.Land->Height(P);
				Low = FMath::Min(Low, Z); High = FMath::Max(High, Z);
				if (Trip.Land->WaterAt(P, Mix, Z) > Z) Bad += 6.f;
			}
			Bad += (High - Low) * .06f;
			for (const auto& S : Sights) if (const double D = FVector2D::Distance(FVector2D(S.Value.At), FVector2D(At[s])); D < 5500.) Bad += float(5500. - D) * .02f;
			for (int32 k = 0; k <= 4; ++k) if (Spoils(FVector2D(At[s]) - FVector2D(Way) * (k * 1800.), 4200.)) Bad += 60.f;
		}
		if (Bad < Lowest) { Lowest = Bad; Best[0] = At[0]; Best[1] = At[1]; Nose = Way; }
	}
	TArray<FVector> Rooms;
	for (int32 s = 0; s < 2; ++s)
	{
		FGate& G = Gates[s];
		// Both look at the car a little.
		const FVector2f To = Best[s] - FVector2f(float(Car.X), float(Car.Y));
		G.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
		const FVector2f Across = FVector2f(-To.Y, To.X).GetSafeNormal() * G.Half;
		// Its feet stand in the ground on the lower side, too.
		G.At = FVector(Best[s].X, Best[s].Y, FMath::Min3(Trip.FloorAt(Best[s]), Trip.FloorAt(Best[s] + Across) + 60.f, Trip.FloorAt(Best[s] - Across) + 60.f));
		G.Was = -1.;
		Rooms.Add(FVector(Best[s].X, Best[s].Y, Room * 100.));
		// And nothing hides them from where the car comes.
		const FVector2f In = To.GetSafeNormal();
		for (int32 i = 1; i <= 4; ++i) if (const FVector2D P(Best[s] - In * (i * 1800.f)); !Spoils(P, 3600.)) Rooms.Add(FVector(Best[s].X - In.X * i * 1800.f, Best[s].Y - In.Y * i * 1800.f, 1500.));
		for (int32 i = 0; i < 2; ++i)
		{
			const FVector2f P = Best[s] + Across * (i ? 1.1f : -1.1f);
			G.Posts[i]->SetWorldLocation(FVector(P.X, P.Y, G.At.Z + 800.));
			G.Posts[i]->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		}
		Stand(G, 0.f);
	}
	Trip.Ground->MakeRoom(Rooms);
	Age = Behind = 0.f;
}

void FTripExits::Stand(FGate& G, float Up)
{
	// They come up out of the ground.
	const FTransform Foot(FRotator(0., G.Yaw, 0.), G.At - FVector(0., 0., 2900. * (1.f - Up)));
	for (int32 i = 0; i < G.Meshes.Num(); ++i)
		G.Meshes[i]->SetWorldTransform(FTransform(FRotator(0., G.Parts[i].Yaw, 0.), G.Parts[i].At, FVector(G.Parts[i].Scale)) * Foot);
	const bool bTwo = G.Texts.Num() > 1;
	const float High = bTwo ? SignHigh : SignHigh * .75f;
	G.Sign->SetWorldTransform(FTransform(FRotator::ZeroRotator, FVector(G.Board.X, 0., G.Board.Z), FVector(.4, G.Board.Y * .02, High * .02)) * Foot);
	// Letters look along their own +X, and the car comes from behind the gate's.
	for (int32 i = 0; i < G.Texts.Num(); ++i)
		G.Texts[i]->SetWorldTransform(FTransform(FRotator(0., 180., 0.), FVector(G.Board.X - 30., 0., G.Board.Z + (bTwo ? i ? -195. : 110. : 0.)), FVector::OneVector) * Foot);
}

void FTripExits::Step(ARoadTrip& Trip, float Dt)
{
	if (!bOpen) return;
	const bool bRises = Age < 1.2f;
	Age += Dt;
	const FVector Car = Trip.Car()->GetActorLocation();
	const FVector Nose = Trip.Car()->GetActorForwardVector();
	bool bNear = false, bAhead = false;
	for (int32 s = 0; s < 2; ++s)
	{
		FGate& G = Gates[s];
		const float T = FMath::Clamp(Age / 1.1f - s * .1f, 0.f, 1.f);
		if (bRises) Stand(G, 1.f - FMath::Square(1.f - T));
		const FVector Way = FRotator(0., G.Yaw, 0.).Vector(), Side(-Way.Y, Way.X, 0.), To = Car - G.At;
		const double Along = To | Way, Across = To | Side;
		// From either side: whoever comes back from behind means it, too. A jump counts, a car that was put there doesn't.
		if (Chosen < 0 && Age > .2f && G.Was != -1. && (Along > 0.) != (G.Was > 0.) && FMath::Abs(Along - G.Was) < 1500. && FMath::Abs(Across) < G.Half)
		{
			Chosen = s;
			Trip.Noise2D("TripExitTaken");
			for (int32 i = 0; i < 3; ++i) Trip.Fx()->Ring(G.At + FVector(0., 0., 150. + 300. * i), G.Half * (1.f + .3f * i), ColorOf(s), .7f + .15f * i);
		}
		G.Was = Along;
		bNear |= To.SizeSquared2D() < FMath::Square(21000.);
		bAhead |= (G.At - Car).GetSafeNormal2D().Dot(Nose.GetSafeNormal2D()) > .1;
		const float Pulse = .8f + .2f * FMath::Sin(Age * 3.f + s * 2.f);
		for (int32 i = -1; i <= 1; i += 2)
		{
			const FVector P = G.At + Side * (i * (G.Half + 190.));
			Trip.Fx()->LightBeam(P - FVector(0., 0., 300.), P + FVector(0., 0., 7000.), 260.f, ColorOf(s), 1.5f * Pulse, .4f);
		}
		// A carpet of light leads in.
		for (int32 i = 0; i < 5; ++i)
		{
			const float Run = FMath::Frac(Age * .5f + i * .2f);
			const FVector P = G.At - Way * (3600. * (1.f - Run));
			Trip.Fx()->Disc(FVector(P.X, P.Y, Trip.FloorAt(FVector2f(float(P.X), float(P.Y))) + 6.), 260.f + 240.f * Run, ColorOf(s), .25f + .45f * Run);
		}
	}
	// Left behind or far away: they stand ahead again.
	Behind = bNear && bAhead ? 0.f : Behind + Dt;
	if (Chosen < 0 && Behind > (bNear ? 9.f : 2.f)) Place(Trip);
}

void FTripExits::Close()
{
	for (FGate& G : Gates)
	{
		for (UStaticMeshComponent* C : G.Meshes) if (IsValid(C)) C->DestroyComponent();
		for (UTextRenderComponent* C : G.Texts) if (IsValid(C)) C->DestroyComponent();
		if (IsValid(G.Sign)) G.Sign->DestroyComponent();
		for (UCapsuleComponent* C : G.Posts) if (IsValid(C)) C->DestroyComponent();
		G = FGate();
	}
	bOpen = false;
	Chosen = -1;
}
