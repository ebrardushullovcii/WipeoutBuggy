// The moving parts of the five newest cars, and plain shapes for whoever has no model yet.
// Everything here is in the space of the car's body, in cm: X is the driver's left, Y is ahead, Z is up. The art has the same axes with -Y ahead, in metres.
#include "NewCarLooks.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ShoreKit.h"

namespace NewCarLooks
{
	const FVector Aside(1, 0, 0), Ahead(0, 1, 0), Upward(0, 0, 1);
	const TCHAR* Cube = TEXT("Cube"), * Tube = TEXT("Cylinder"), * Cone = TEXT("Cone"), * Ball = TEXT("Sphere");
	const FLinearColor Green(.07f, .33f, .05f), Yellow(1.f, .62f, .03f), Tire(.02f, .02f, .022f), Steel(.4f, .42f, .45f), Straw(.86f, .6f, .16f), Red(.62f, .02f, .02f), Cream(.9f, .82f, .62f), White(.9f, .9f, .86f),
		Orange(1.f, .3f, .02f), Pink(.95f, .06f, .3f), Black(.015f, .015f, .02f), Gold(.95f, .55f, .08f), Wood(.36f, .17f, .07f), Water(.12f, .55f, .68f), Violet(.24f, .08f, .5f);

	/** A part as it is while its model is missing. Bits stand around the part's own pivot. */
	struct FStand { FName Name, Parent; FVector At; TArray<FToyBit> Bits; };
	struct FPlain { TArray<FToyBit> Body; TArray<FStand> Parts; FLinearColor Hub; };

	/** Lying along the car, or across it. The engine's cylinder stands. */
	const FRotator Along(0, 0, 90), Across(90, 0, 0);

	static FQuat Turn(const FVector& Axis, float Degrees) { return FQuat(Axis, FMath::DegreesToRadians(Degrees)); }
	static float Soft(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	static FVector ToBody(const FVector& Art) { return FVector(Art.X * 100., -Art.Y * 100., Art.Z * 100.); }

	// ---- the places of the lawnmower and the bumper car are those of the finished models. The others are measured from the sizes in docs/new-cars.md
	static const FPlain& Plain(FName Car)
	{
		static const TMap<FName, FPlain> All = {
			{ "Lawnmower", { {
					{ Cube, Green, FVector(0, 10, 62), FVector(92, 190, 26) }, { Cube, Green, FVector(0, 98, 84), FVector(74, 96, 46) }, { Cube, Yellow, FVector(0, 148, 84), FVector(50, 6, 26) },
					{ Cube, Black, FVector(30, -22, 86), FVector(52, 50, 12) }, { Cube, Black, FVector(30, -46, 116), FVector(52, 12, 52) }, { Cube, Yellow, FVector(0, -84, 96), FVector(150, 62, 8) } },
				{ { "Blades", NAME_None, FVector(0, -.14, .135), { { Cube, Steel, FVector::ZeroVector, FVector(118, 12, 2) } } },
					{ "Deck", NAME_None, FVector(0, -.14, .30), { { Tube, Yellow, FVector(0, 0, -6), FVector(146, 118, 18) } } },
					{ "ChuteFlap", NAME_None, FVector(-.948, -.12, .305), { { Cube, Black, FVector(-14, 0, -6), FVector(30, 44, 3) } } },
					{ "GrassBag", NAME_None, FVector(0, 1.02, .74), { { Cube, White, FVector(0, -32, 34), FVector(104, 62, 96) }, { Cube, Green, FVector(0, -32, 34), FVector(106, 20, 98) } } },
					{ "Gnome", NAME_None, FVector(-.265, -.60, 1.085), { { Tube, FLinearColor(.06f, .16f, .6f), FVector(0, 0, 14), FVector(24, 24, 28) }, { Ball, Cream, FVector(0, 0, 34), FVector(20, 20, 20) }, { Cone, Red, FVector(0, 0, 54), FVector(24, 24, 32) } } } }, Yellow } },
			{ "BumperCar", { {
					{ Cube, Red, FVector(0, 0, 58), FVector(150, 210, 34) }, { Cube, Red, FVector(0, 66, 88), FVector(120, 74, 34) }, { Cube, Cream, FVector(0, -58, 98), FVector(140, 16, 52) }, { Ball, Yellow, FVector(0, 104, 92), FVector(26, 26, 26), FRotator::ZeroRotator, 1.f } },
				{ { "Ring", NAME_None, FVector(0, 0, .45), { { Cube, Tire, FVector(0, 136, 0), FVector(170, 26, 28) }, { Cube, Tire, FVector(0, -136, 0), FVector(170, 26, 28) }, { Cube, Tire, FVector(107, 0, 0), FVector(26, 230, 28) }, { Cube, Tire, FVector(-107, 0, 0), FVector(26, 230, 28) },
						{ Tube, Tire, FVector(92, 122, 0), FVector(54, 54, 28) }, { Tube, Tire, FVector(-92, 122, 0), FVector(54, 54, 28) }, { Tube, Tire, FVector(92, -122, 0), FVector(54, 54, 28) }, { Tube, Tire, FVector(-92, -122, 0), FVector(54, 54, 28) } } },
					{ "Pole", NAME_None, FVector(.60, .73, 1.10), { { Tube, Steel, FVector(0, 0, 70), FVector(6, 6, 140) } } },
					{ "PoleTop", "Pole", FVector(.60, .73, 2.50), { { Tube, Steel, FVector(0, 0, 18), FVector(4, 4, 36) }, { Ball, Yellow, FVector(0, 0, 42), FVector(14, 14, 14), FRotator::ZeroRotator, 1.f } } },
					{ "Canopy", "Pole", FVector(.49, .21, 2.24), { { Cube, Red, FVector::ZeroVector, FVector(120, 110, 6) }, { Cube, Cream, FVector(0, 0, 4), FVector(40, 112, 4) } } },
					{ "Bell", "Canopy", FVector(.49, .21, 2.115), { { Cone, Gold, FVector(0, 0, -10), FVector(22, 22, 20) } } } }, Cream } },
			{ "SwanBoat", { {
					{ Ball, White, FVector(0, 0, 66), FVector(200, 430, 100) }, { Cube, Wood, FVector(0, -20, 96), FVector(120, 50, 10) }, { Cube, Wood, FVector(0, -46, 124), FVector(120, 8, 50) }, { Tube, Orange, FVector(0, -172, 108), FVector(70, 70, 14), Along } },
				{ { "Neck_1", NAME_None, FVector(0, -1.75, 1.0), { { Tube, White, FVector(0, 0, 32), FVector(36, 36, 74) } } },
					{ "Neck_2", "Neck_1", FVector(0, -1.75, 1.65), { { Tube, White, FVector(0, 0, 30), FVector(30, 30, 68) } } },
					{ "Neck_3", "Neck_2", FVector(0, -1.75, 2.25), { { Tube, White, FVector(0, 0, 20), FVector(26, 26, 44) }, { Ball, White, FVector(0, 10, 50), FVector(48, 62, 46) }, { Ball, Black, FVector(20, 26, 58), FVector(9, 9, 9) }, { Ball, Black, FVector(-20, 26, 58), FVector(9, 9, 9) } } },
					{ "Beak", "Neck_3", FVector(0, -2.10, 2.70), { { Cone, Orange, FVector(0, 20, 0), FVector(22, 14, 46), FRotator(0, 0, 90) } } },
					{ "Wing_L", NAME_None, FVector(.92, .2, .95), { { Cube, White, FVector(3, -30, 0), FVector(8, 190, 70) }, { Cube, White, FVector(4, -95, 22), FVector(7, 90, 46) } } },
					{ "Wing_R", NAME_None, FVector(-.92, .2, .95), { { Cube, White, FVector(-3, -30, 0), FVector(8, 190, 70) }, { Cube, White, FVector(-4, -95, 22), FVector(7, 90, 46) } } },
					{ "Pedals", NAME_None, FVector(0, -.75, .8), { { Cube, Orange, FVector(16, 14, 0), FVector(18, 10, 4) }, { Cube, Orange, FVector(-16, -14, 0), FVector(18, 10, 4) }, { Tube, Steel, FVector::ZeroVector, FVector(5, 5, 50), Across } } },
					{ "Tail", NAME_None, FVector(0, 2.0, .95), { { Cone, White, FVector(0, -14, 20), FVector(60, 30, 60), FRotator(0, 0, -35) } } } }, Orange } },
			{ "Dragster", { {
					{ Cube, Black, FVector(0, -40, 70), FVector(84, 300, 34) }, { Cube, Pink, FVector(0, -30, 90), FVector(70, 120, 24) }, { Cube, Steel, FVector(0, -238, 126), FVector(170, 30, 6) } },
				{ { "Nose", NAME_None, FVector(0, 1.55, .85), { { Cube, Pink, FVector(0, 300, -22), FVector(46, 230, 24) }, { Cone, Pink, FVector(0, 440, -24), FVector(44, 24, 70), FRotator(0, 0, 90) }, { Cube, Black, FVector(0, 300, -8), FVector(12, 230, 6) } } },
					{ "Engine", NAME_None, FVector(0, 1.0, 1.05), { { Cube, Steel, FVector(0, 0, 14), FVector(78, 90, 56) }, { Tube, Gold, FVector(50, 26, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(50, 6, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(50, -14, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(50, -34, 48), FVector(11, 11, 74) },
						{ Tube, Gold, FVector(-50, 26, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(-50, 6, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(-50, -14, 48), FVector(11, 11, 74) }, { Tube, Gold, FVector(-50, -34, 48), FVector(11, 11, 74) } } },
					{ "Blower", "Engine", FVector(0, 1.0, 1.50), { { Cube, Red, FVector(0, 0, 8), FVector(44, 44, 16) } } },
					{ "SunHat", "Engine", FVector(0, 1.05, 1.72), { { Tube, Straw, FVector::ZeroVector, FVector(84, 84, 4) }, { Ball, Straw, FVector(0, 0, 4), FVector(46, 46, 34) } } },
					{ "Umbrella", NAME_None, FVector(0, 2.55, 1.0), { { Tube, Steel, FVector(0, -70, 0), FVector(5, 5, 140), Along }, { Cone, Pink, FVector(0, -122, 0), FVector(230, 230, 46), FRotator(0, 0, -90) }, { Cone, White, FVector(0, -126, 0), FVector(120, 120, 42), FRotator(0, 0, -90) } } } }, Pink } },
			{ "StretchLimo", { {
					{ Cube, White, FVector(0, 0, 74), FVector(184, 640, 52) }, { Cube, Black, FVector(0, 60, 116), FVector(156, 300, 40) }, { Cube, White, FVector(0, 60, 138), FVector(160, 304, 8) }, { Cube, Gold, FVector(0, 0, 60), FVector(190, 644, 6) }, { Tube, White, FVector(0, -190, 106), FVector(150, 150, 26) } },
				{ { "TubWater", NAME_None, FVector(0, 1.90, 1.16), { { Tube, Water, FVector::ZeroVector, FVector(132, 132, 6), FRotator::ZeroRotator, .3f } } },
					{ "CarpetRoll", NAME_None, FVector(0, -3.32, .72), { { Tube, Red, FVector::ZeroVector, FVector(44, 44, 170), Across }, { Tube, Gold, FVector::ZeroVector, FVector(12, 12, 184), Across } } },
					{ "Flag_L", NAME_None, FVector(.84, -2.75, 1.0), { { Tube, Gold, FVector(0, 0, 20), FVector(3, 3, 40) }, { Cube, Violet, FVector(0, -15, 32), FVector(2, 30, 18) } } },
					{ "Flag_R", NAME_None, FVector(-.84, -2.75, 1.0), { { Tube, Gold, FVector(0, 0, 20), FVector(3, 3, 40) }, { Cube, Violet, FVector(0, -15, 32), FVector(2, 30, 18) } } },
					{ "Plant", NAME_None, FVector(.72, 2.85, 1.0), { { Tube, Orange, FVector(0, 0, 14), FVector(30, 30, 28) }, { Ball, Green, FVector(0, 0, 56), FVector(56, 56, 66) } } } }, Gold } } };
		static const FPlain None{};
		const FPlain* P = All.Find(Car);
		return P ? *P : None;
	}

	static UStaticMesh* Load(const TCHAR* Folder, const FString& Name)
	{
		const FString Package = FString(Folder) + Name;
		return FPackageName::DoesPackageExist(Package) ? LoadObject<UStaticMesh>(nullptr, *(Package + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	}
	static UStaticMeshComponent* Hang(ABuggyPawn& Car, USceneComponent* On, UStaticMesh* Mesh)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Car);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetupAttachment(On);
		C->RegisterComponent();
		return C;
	}
	static USceneComponent* Joint(ABuggyPawn& Car, USceneComponent* On)
	{
		USceneComponent* C = NewObject<USceneComponent>(&Car);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(On);
		C->RegisterComponent();
		return C;
	}
	static void Shape(ABuggyPawn& Car, USceneComponent* On, const FToyBit& B)
	{
		UStaticMeshComponent* C = Hang(Car, On, Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), B.Shape, B.Shape)).TryLoad()));
		if (UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Atlas.M_Atlas")).TryLoad()))
		{
			UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Paint, C);
			M->SetVectorParameterValue("Tint", B.Color);
			M->SetScalarParameterValue("Rough", .55f);
			C->SetMaterial(0, M);
		}
		C->SetRelativeTransform(FTransform(B.Turned.Quaternion(), B.At, B.Size / 100.));
	}
	static void Remove(USceneComponent* C)
	{
		if (!C) return;
		for (USceneComponent* Child : TArray<USceneComponent*>(C->GetAttachChildren())) Remove(Child);
		C->DestroyComponent();
	}
}

FNewCarLooks::~FNewCarLooks()
{
	for (const FPart& P : Parts) if (P.Parent.IsNone()) NewCarLooks::Remove(P.Is.Get());
	for (const TWeakObjectPtr<USceneComponent>& W : Wheel) NewCarLooks::Remove(W.Get());
}

void FNewCarLooks::Wear(TSharedPtr<FNewCarLooks>& Mine, ABuggyPawn& Car)
{
	Mine.Reset();
	FNewCarMoves::Forget();
	FNewCarMoves::Get().Bag = 0.f;
	const FCarModel& Model = Car.Model();
	const NewCarLooks::FPlain& Plain = NewCarLooks::Plain(Model.Name);
	if (Plain.Parts.IsEmpty()) return;
	Mine = MakeShared<FNewCarLooks>();
	FNewCarLooks& L = *Mine;
	L.Car = Model.Name;
	USceneComponent* Body = Car.GetBody();

	// ---- where the parts of the real model stand, and which ones there are
	for (const NewCarLooks::FStand& S : Plain.Parts) { FPart& P = L.Parts.AddDefaulted_GetRef(); P.Name = S.Name; P.Parent = S.Parent; P.At = S.At; }
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Rests = nullptr;
	if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/cars/%s.json"), *Model.Name.ToString()))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root && Root->TryGetObjectField(TEXT("parts"), Rests))
		for (const auto& R : (*Rests)->Values)
		{
			const FString Name(*R.Key);
			if (Name.StartsWith(TEXT("Wheel_")) || Name.StartsWith(TEXT("Caliper_")) || Name.StartsWith(TEXT("Axle_"))) continue; // the pawn moves those itself
			const TSharedPtr<FJsonObject>& J = R.Value->AsObject();
			const TArray<TSharedPtr<FJsonValue>>& At = J->GetArrayField(TEXT("at"));
			FPart* P = L.Find(FName(*Name));
			if (!P) { P = &L.Parts.AddDefaulted_GetRef(); P->Name = FName(*Name); }
			P->At = FVector(At[0]->AsNumber(), At[1]->AsNumber(), At[2]->AsNumber());
			const FString Parent = J->GetStringField(TEXT("parent"));
			P->Parent = (*Rests)->HasField(Parent) ? FName(*Parent) : NAME_None; // the others hang on the empty that holds the whole car
		}

	// ---- the car itself
	L.bPlain = !NewCarLooks::Load(Model.Folder, TEXT("Body"));
	if (L.bPlain)
	{
		// The first part carries the plain body as well, so it goes away with it. It never moves, unlike the real parts.
		FPart& P = L.Parts.AddDefaulted_GetRef();
		P.Name = "PlainBody";
		P.Is = NewCarLooks::Joint(Car, Body);
		for (const FToyBit& B : Plain.Body) NewCarLooks::Shape(Car, P.Is.Get(), B);
		for (int32 i = 0; i < 4; ++i)
		{
			L.Wheel[i] = NewCarLooks::Joint(Car, Body);
			const float R = Model.Radius[i] * 2.f, Wide = FMath::Clamp(R * .42f, 16.f, 60.f);
			NewCarLooks::Shape(Car, L.Wheel[i].Get(), { NewCarLooks::Tube, NewCarLooks::Tire, FVector::ZeroVector, FVector(R, R, Wide), NewCarLooks::Across });
			NewCarLooks::Shape(Car, L.Wheel[i].Get(), { NewCarLooks::Tube, Plain.Hub, FVector::ZeroVector, FVector(R * .5f, R * .5f, Wide + 3.f), NewCarLooks::Across });
			NewCarLooks::Shape(Car, L.Wheel[i].Get(), { NewCarLooks::Cube, NewCarLooks::Steel, FVector::ZeroVector, FVector(Wide + 5.f, R * .42f, R * .1f) }); // so that you see it turn
		}
	}

	// ---- and what moves on it. A part hangs on its parent, so parents come first, however the list is sorted
	for (int32 Round = 0; Round < 5; ++Round)
		for (FPart& P : L.Parts)
		{
			if (P.Is.IsValid()) continue;
			const FPart* On = P.Parent.IsNone() ? nullptr : L.Find(P.Parent);
			if (On && !On->Is.IsValid()) continue;
			USceneComponent* To = On ? On->Is.Get() : Body;
			if (UStaticMesh* Mesh = L.bPlain ? nullptr : NewCarLooks::Load(Model.Folder, P.Name.ToString())) { P.Is = NewCarLooks::Hang(Car, To, Mesh); P.bReal = true; }
			else
			{
				P.Is = NewCarLooks::Joint(Car, To);
				if (const NewCarLooks::FStand* S = L.bPlain ? Plain.Parts.FindByPredicate([&P](const NewCarLooks::FStand& X) { return X.Name == P.Name; }) : nullptr) for (const FToyBit& B : S->Bits) NewCarLooks::Shape(Car, P.Is.Get(), B);
			}
			P.Is->SetRelativeLocation(NewCarLooks::ToBody(P.At - (On ? On->At : FVector::ZeroVector)));
		}

	// ---- two rows of light bulbs that blink in turns. Their glow is a number of the material
	TArray<USceneComponent*> Lit = { Body };
	for (const FPart& P : L.Parts) Lit.Add(P.Is.Get());
	for (USceneComponent* C : Lit)
		if (UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C))
			for (const FName Slot : M->GetMaterialSlotNames())
				for (int32 Row = 0; Row < 2; ++Row)
				{
					const FString Name = Slot.ToString().Replace(TEXT("_"), TEXT(" "));
					if (!Name.Contains(Row ? TEXT("Bulbs B") : TEXT("Bulbs A"))) continue;
					const int32 i = M->GetMaterialIndex(Slot);
					float Usual = 1.f;
					if (const UMaterialInterface* Is = M->GetMaterial(i)) Is->GetScalarParameterValue(FHashedMaterialParameterInfo(FName("Glow")), Usual);
					if (UMaterialInstanceDynamic* Own = M->CreateDynamicMaterialInstance(i)) L.Bulbs[Row].Add(TPair<TWeakObjectPtr<UMaterialInstanceDynamic>, float>(Own, Usual));
				}
}

void FNewCarLooks::Set(FName Name, const FQuat& Turn, const FVector& Off, const FVector& Scale)
{
	const FPart* P = Find(Name);
	if (!P || !P->Is.IsValid()) return;
	const FPart* On = P->Parent.IsNone() ? nullptr : Find(P->Parent);
	P->Is->SetRelativeTransform(FTransform(Turn, NewCarLooks::ToBody(P->At - (On ? On->At : FVector::ZeroVector)) + Off, Scale));
}

void FNewCarLooks::Move(ABuggyPawn& Pawn, float Dt, const float (&Up)[4], const float (&Turned)[4])
{
	const FBuggyState& B = Pawn.GetState();
	const FCarModel& Model = Pawn.Model();
	Clock = FMath::Fmod(Clock + Dt, 3600.f);
	Spun = FMath::Fmod(Spun + Dt * (4.f + 9.f * FMath::Abs(Pawn.GetInput().Throttle) + (B.bBoosting ? 8.f : 0.f)), 2.f * PI);
	for (int32 i = 0; i < 4; ++i)
		if (Wheel[i].IsValid())
		{
			const FVector At = Model.Wheels[i]; // from the middle of the car on the ground, X ahead and Y right
			const FQuat Steer = i < 2 ? NewCarLooks::Turn(NewCarLooks::Upward, B.SteerAngle) : FQuat::Identity;
			Wheel[i]->SetRelativeTransform(FTransform(Steer * FQuat(NewCarLooks::Aside, -Turned[i]), FVector(-At.Y, At.X, At.Z + Up[i])));
		}

	// Everything loose feels what the car does: braking throws it ahead, a turn throws it out. One spring for all of it.
	const FVector Flat = Pawn.GetActorRotation().UnrotateVector(B.Velocity);
	const FVector2f Fast(Flat.X / 100.f, Flat.Y / 100.f);
	const float Short = FMath::Clamp(Dt, .001f, .05f);
	const FVector2f Push = FVector2f(-(Fast.X - WasFast.X) / Short, -B.ForwardSpeed / 100.f * float(B.AngularVelocity.Z) - (Fast.Y - WasFast.Y) / Short * .3f);
	WasFast = Fast;
	const FVector2f Want(FMath::Clamp(Push.X / 25.f, -1.f, 1.f), FMath::Clamp(Push.Y / 25.f, -1.f, 1.f));
	SwaySpeed += ((Want - Sway) * 140.f - SwaySpeed * 7.f) * Short;
	Sway += SwaySpeed * Short;
	Sway.X = FMath::Clamp(Sway.X, -1.6f, 1.6f); Sway.Y = FMath::Clamp(Sway.Y, -1.6f, 1.6f);

	if (Car == "Lawnmower") MoveMower(Pawn, Dt);
	else if (Car == "BumperCar") MoveBumper(Pawn, Dt);
	else if (Car == "SwanBoat") MoveSwan(Pawn, Dt);
	else if (Car == "Dragster") MoveDragster(Pawn, Dt);
	else MoveLimo(Pawn, Dt);

	for (const FPart& P : Parts)
		if (P.bReal && P.Is.IsValid() && P.Name.ToString().StartsWith(TEXT("Rack_"))) P.Is->SetVisibility(FNewCarTry::bRacks || Racks.Contains(P.Name.ToString()));
}

// ---------------------------------------------------------------- one after the other. A turn about Aside lifts the front, about Ahead it tips it to the left. Sway is where loose things are thrown: ahead when it brakes, left when it turns right

void FNewCarLooks::MoveMower(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	FNewCarMoves& M = FNewCarMoves::Get();
	M.Burp = FMath::Max(M.Burp - Dt * 1.6f, 0.f);
	// On the surfboard the deck stays up, or it would cut into it.
	const bool bDry = Pawn.GetState().Ground != EBuggyGround::Water;
	Deck = FMath::FInterpTo(Deck, bDry ? FMath::Max(M.Deck, FNewCarTry::Deck) : 0.f, Dt, 12.f);
	Flap = FMath::FInterpTo(Flap, FMath::Max(M.Flap, FNewCarTry::Deck), Dt, 16.f);
	Bag = FMath::FInterpTo(Bag, FMath::Max(M.Bag, FNewCarTry::Bag), Dt, 6.f);
	const FVector Down(0, 0, -12.f * Deck);
	Set("Blades", FQuat(Upward, Spun * 3.f), Down);
	Set("Deck", FQuat::Identity, Down);
	Set("ChuteFlap", Turn(Ahead, 70.f * Flap + 4.f * Flap * FMath::Sin(Clock * 40.f)), Down);
	// The model's bag has a shape for being full. Growing the whole part comes close, and needs no skeleton. A burp squeezes it.
	const float Fat = Soft(Bag), Air = M.Burp > 0.f ? FMath::Sin(M.Burp * PI * 3.f) * M.Burp * .12f : 0.f, Breath = .012f * FMath::Sin(Clock * 9.f) * FNewCarTry::Wild;
	Set("GrassBag", Turn(Aside, 3.f * Sway.X), FVector::ZeroVector, FVector(1.f + .18f * Fat + Breath + Air, 1.f + .10f * Fat + Breath + Air, 1.f + .14f * Fat - Air));
	Set("Gnome", Turn(Aside, (3.f * FMath::Sin(Spun * 4.f) - 10.f * Sway.X) * FNewCarTry::Wild));
}

void FNewCarLooks::MoveBumper(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	FNewCarMoves& M = FNewCarMoves::Get();
	// ---- one hit takes 0.6 seconds: flat at once, back past its rest, and wobbling out. As bump(t) in art/bumper-car/source/place.py
	float Hit = 0.f;
	if (M.Bump >= 0.f)
	{
		M.Bump += Dt;
		const float T = M.Bump / .6f;
		if (T >= 1.f) M.Bump = -1.f; else Hit = FMath::Min(T / .06f, 1.f) * FMath::Exp(-4.5f * T) * FMath::Cos(T * 4.f * PI);
	}
	// ---- Ding Ding: rings twice, puffs up in 0.2 seconds, trembles, and lets its air out at the end
	float Puffed = 0.f, Ring = 0.f;
	if (M.Ding >= 0.f)
	{
		M.Ding += Dt;
		const float Left = M.DingLong - M.Ding;
		if (Left <= 0.f) M.Ding = -1.f;
		else
		{
			Puffed = Soft(M.Ding / .2f) * Soft(Left / .45f) * (1.f + .06f * FMath::Sin(M.Ding * 60.f));
			for (const float At : { 0.f, .35f }) if (M.Ding > At) Ring += 38.f * FMath::Exp(-2.2f * (M.Ding - At)) * FMath::Sin((M.Ding - At) * 24.f);
		}
	}
	Puffed = FMath::Max(Puffed, FNewCarTry::Ring[4]);
	// The model has shapes for these. Until somebody imports them, the ring gets shorter from the side that was hit, and wider beside it.
	const auto Pressed = [](float Live, float Held) { return FMath::Abs(Held) > FMath::Abs(Live) ? Held : Live; };
	const float Front = Pressed(Hit * FMath::Max(M.BumpFrom.X, 0.f), FNewCarTry::Ring[0]), Back = Pressed(Hit * FMath::Max(-M.BumpFrom.X, 0.f), FNewCarTry::Ring[1]),
		Left = Pressed(Hit * FMath::Max(-M.BumpFrom.Y, 0.f), FNewCarTry::Ring[2]), Right = Pressed(Hit * FMath::Max(M.BumpFrom.Y, 0.f), FNewCarTry::Ring[3]);
	constexpr float Deep = 19.f, Long = 300.f, Wide = 240.f;
	const FVector Size(1.f - (Left + Right) * Deep / Wide + (Front + Back) * .04f + Puffed * .07f, 1.f - (Front + Back) * Deep / Long + (Left + Right) * .04f + Puffed * .06f, 1.f + Puffed * .3f + FMath::Abs(Front + Back + Left + Right) * .06f);
	Set("Ring", FQuat::Identity, FVector((Right - Left) * Deep * .5f, (Back - Front) * Deep * .5f, 0), Size);

	// ---- the pole whips the way the car was going, 12 degrees at most, and the bell swings with it
	const FVector2f Whip = Sway * 7.f * FNewCarTry::Wild + M.BumpFrom * Hit * 12.f;
	const float Way = FMath::DegreesToRadians(FNewCarTry::PoleWay);
	FVector2f Lean = FNewCarTry::PoleLean > 0.f ? FVector2f(FMath::Cos(Way), FMath::Sin(Way)) * FNewCarTry::PoleLean : Whip;
	if (Lean.Size() > 12.f) Lean *= 12.f / Lean.Size();
	const auto Tip = [](const FVector2f& L) { return Turn(Aside, -L.X) * Turn(Ahead, -L.Y); }; // X ahead and Y right, in degrees
	Set("Pole", Tip(Lean));
	Set("PoleTop", Tip(Lean * 1.5f));
	const float Swings = FMath::Clamp(Ring + Hit * 30.f * M.BumpFrom.X + 14.f * Sway.X, -38.f, 38.f);
	Set("Bell", Turn(Aside, Swings) * Turn(Ahead, FMath::Clamp(14.f * Sway.Y + 20.f * Hit * M.BumpFrom.Y, -38.f, 38.f)));

	const bool bFast = M.Ding >= 0.f, bFirst = FMath::Frac(Clock * (bFast ? 4.f : .8f)) < .5f;
	for (int32 Row = 0; Row < 2; ++Row) for (const TPair<TWeakObjectPtr<UMaterialInstanceDynamic>, float>& Bulb : Bulbs[Row])
		if (Bulb.Key.IsValid()) Bulb.Key->SetScalarParameterValue("Glow", FNewCarTry::bBulbs && bFirst == (Row == 0) ? Bulb.Value * (bFast ? 1.6f : 1.f) : 0.f);
}

void FNewCarLooks::MoveSwan(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	const FNewCarMoves& M = FNewCarMoves::Get();
	Wings = FMath::FInterpTo(Wings, FMath::Max(M.Wings, FNewCarTry::Wings), Dt, 9.f);
	const float Open = Soft(Wings), Wild = FNewCarTry::Wild, Beat = FMath::Sin(Clock * 17.f) * 32.f * Open * FNewCarTry::Flap;
	// Folded they lie flat on its sides. They fold out first and flap then.
	Set("Wing_L", Turn(Ahead, 78.f * Open - Beat) * Turn(Upward, -14.f * Open));
	Set("Wing_R", Turn(Ahead, -78.f * Open + Beat) * Turn(Upward, 14.f * Open));
	// Each piece of the neck goes a bit farther than the one below it. In the air it stretches ahead.
	const float Nod = 2.f * FMath::Sin(Clock * 2.3f) * Wild, Ahead1 = -14.f * Open;
	for (const FName Piece : { FName("Neck_1"), FName("Neck_2"), FName("Neck_3") }) Set(Piece, Turn(Aside, 6.f * Sway.X * Wild * -1.f + Nod + Ahead1) * Turn(Ahead, -7.f * Sway.Y * Wild));
	Set("Beak", Turn(Aside, Open > .5f ? -12.f + 10.f * FMath::Sin(Clock * 14.f) : -4.f * FMath::Max(0.f, FMath::Sin(Clock * 1.1f) - .8f) * 5.f));
	Set("Pedals", FQuat(Aside, -Spun * 2.5f)); // far too fast
	Set("Tail", Turn(Upward, 9.f * FMath::Sin(Clock * 7.f) * Wild));
}

void FNewCarLooks::MoveDragster(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	const FNewCarMoves& M = FNewCarMoves::Get();
	const FBuggyState& B = Pawn.GetState();
	Umbrella = FMath::FInterpTo(Umbrella, FMath::Max(M.Umbrella, FNewCarTry::Umbrella), Dt, 22.f);
	Nose = FMath::FInterpTo(Nose, FMath::Max(B.bBoosting && B.GroundedWheels > 0 ? 1.f : 0.f, FNewCarTry::Nose), Dt, 6.f);
	const float Gas = FMath::Abs(Pawn.GetInput().Throttle), Shake = (.5f + Gas + (B.bBoosting ? 1.f : 0.f)) * FNewCarTry::Wild;
	Set("Engine", Turn(Ahead, .8f * Shake * FMath::Sin(Clock * 71.f)) * Turn(Aside, .6f * Shake * FMath::Sin(Clock * 53.f)), FVector(.5f * FMath::Sin(Clock * 67.f), 0, .7f * FMath::Sin(Clock * 83.f)) * Shake);
	Set("Blower", FQuat::Identity, FVector(0, 0, 2.f * Shake * FMath::Max(0.f, FMath::Sin(Clock * 31.f))));
	Set("SunHat", Turn(Aside, 4.f * Shake * FMath::Sin(Clock * 23.f) - 8.f * Sway.X), FVector(0, 0, 2.5f * Shake * FMath::Abs(FMath::Sin(Clock * 19.f))));
	// Closed it is thin and long. When the wind turns it inside out, it points the other way.
	const float Open = Soft(Umbrella), Wide = FMath::Lerp(.14f, 1.f, Open);
	Set("Umbrella", Turn(Aside, 3.f * FMath::Sin(Clock * 40.f) * Open), FVector::ZeroVector, FVector(Wide, M.bInsideOut ? -1.f : 1.f, Wide));
	// The nose turns about the back axle and takes the front wheels along.
	const float Lift = Nose * FNewCarTry::NoseUp;
	Set("Nose", Turn(Aside, Lift));
	const FVector Hub(0, Pawn.Model().Wheels[2].X, Pawn.Model().Wheels[2].Z);
	for (int32 i = 0; i < 2; ++i)
		if (Wheel[i].IsValid()) { const FVector At = Wheel[i]->GetRelativeLocation(); Wheel[i]->SetRelativeLocation(Hub + Turn(Aside, Lift).RotateVector(At - Hub)); }
}

void FNewCarLooks::MoveLimo(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	const FNewCarMoves& M = FNewCarMoves::Get();
	const float Want = FMath::Min(M.Roll, 1.f - FNewCarTry::Unrolled), Wild = FNewCarTry::Wild, Speed = FMath::Min(FMath::Abs(Pawn.GetState().ForwardSpeed) / 1500.f, 1.f);
	Roll = FMath::FInterpConstantTo(Roll, Want, Dt, 1.8f);
	const float Thin = FMath::Lerp(.3f, 1.f, Roll);
	Set("CarpetRoll", FQuat(Aside, (Roll - 1.f) * 22.f), FVector::ZeroVector, FVector(1.f, Thin, Thin));
	// The water stays level a moment longer than the tub does.
	Set("TubWater", Turn(Aside, 9.f * Sway.X * Wild) * Turn(Ahead, 11.f * Sway.Y * Wild), FVector(0, 0, .8f * FMath::Sin(Clock * 6.f) * Wild));
	Set("Flag_L", Turn(Aside, -8.f * Sway.X) * Turn(Upward, (6.f + 14.f * Speed) * FMath::Sin(Clock * (6.f + 14.f * Speed)) * Wild));
	Set("Flag_R", Turn(Aside, -8.f * Sway.X) * Turn(Upward, (6.f + 14.f * Speed) * FMath::Sin(Clock * (6.f + 14.f * Speed) + 1.f) * Wild));
	Set("Plant", Turn(Aside, -12.f * Sway.X * Wild) * Turn(Ahead, -12.f * Sway.Y * Wild));
}
#endif
