// The moving parts of the five newest cars, and plain shapes for whoever has no model yet.
// Everything here is in the space of the car's body, in cm: X is the driver's left, Y is ahead, Z is up. The art has the same axes with -Y ahead, in metres.
#include "NewCarLooks.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "HomeCars.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ShoreKit.h"
#include "Trucks.h"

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

	/** A turn from a .blend, where it is w, x, y, z. The body's axes are the art's with ahead and behind changed over. */
	static FQuat ToBody(const TArray<TSharedPtr<FJsonValue>>& Q) { return FQuat(-Q[1]->AsNumber(), Q[2]->AsNumber(), -Q[3]->AsNumber(), Q[0]->AsNumber()); }

	// The same eight mouths and engine pivot even in a build without the imported dragster.
	static TArray<FToyBit> PlainEngine()
	{
		TArray<FToyBit> Bits = { { Cube, Steel, FVector(0, 0, 79), FVector(78, 90, 56) } };
		for (int32 i = 0; i < 4; ++i) for (int32 Side : { -1, 1 })
		{
			const FVector End(64 * Side, 35.5 - 27 * i, 140 + 12 * i);
			const FVector Start(36 * Side, End.Y + 12, 55);
			Bits.Add({ Tube, Gold, (Start + End) * .5, FVector(12, 12, (End - Start).Size()), FQuat::FindBetweenVectors(FVector::UpVector, End - Start).Rotator() });
		}
		return Bits;
	}

	// ---- all places are those of the finished models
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
					{ Ball, White, FVector(0, 0, 84), FVector(200, 470, 92) }, { Tube, White, FVector(0, 172, 134), FVector(44, 44, 74) }, { Cube, Wood, FVector(0, -20, 96), FVector(120, 50, 10) }, { Cube, Wood, FVector(0, -46, 124), FVector(120, 8, 50) }, { Tube, Orange, FVector(0, -238, 92), FVector(60, 60, 14), Along } },
				{ { "Neck_1", NAME_None, FVector(0, -1.727, 1.671), { { Tube, White, FVector(0, 0, 16), FVector(38, 38, 40) } } },
					{ "Neck_2", "Neck_1", FVector(0, -1.663, 1.958), { { Tube, White, FVector(0, 0, 14), FVector(33, 33, 36) } } },
					{ "Neck_3", "Neck_2", FVector(0, -1.550, 2.224), { { Ball, White, FVector(0, 12, 40), FVector(46, 57, 47) } } },
					{ "Lid_L", "Neck_3", FVector(-.148, -1.812, 2.672), { { Ball, Black, FVector(0, 4, 0), FVector(12, 12, 12) } } },
					{ "Lid_R", "Neck_3", FVector(.148, -1.812, 2.672), { { Ball, Black, FVector(0, 4, 0), FVector(12, 12, 12) } } },
					{ "Beak", "Neck_3", FVector(0, -1.87, 2.535), { { Cone, Orange, FVector(0, 26, -2), FVector(22, 14, 50), FRotator(0, 0, 90) } } },
					{ "Crown", "Neck_3", FVector(0, -1.625, 2.815), { { Cone, Gold, FVector(0, 0, 10), FVector(26, 26, 24) } } },
					{ "Wing_L", NAME_None, FVector(-1.142, -.4, 1.0), { { Cube, White, FVector(-3, -60, 14), FVector(8, 150, 54) }, { Cube, White, FVector(-4, -120, 30), FVector(7, 80, 40) } } },
					{ "Wing_R", NAME_None, FVector(1.142, -.4, 1.0), { { Cube, White, FVector(3, -60, 14), FVector(8, 150, 54) }, { Cube, White, FVector(4, -120, 30), FVector(7, 80, 40) } } },
					{ "Pedals", NAME_None, FVector(0, -.68, 1.235), { { Cube, Orange, FVector(16, 14, 0), FVector(18, 10, 4) }, { Cube, Orange, FVector(-16, -14, 0), FVector(18, 10, 4) }, { Tube, Steel, FVector::ZeroVector, FVector(5, 5, 50), Across } } },
					{ "Tail", NAME_None, FVector(0, 1.62, 1.25), { { Cone, White, FVector(0, -14, 20), FVector(60, 30, 60), FRotator(0, 0, -35) } } } }, Orange } },
			{ "Dragster", { {
					{ Cube, Black, FVector(0, -40, 70), FVector(84, 300, 34) }, { Cube, Pink, FVector(0, -30, 90), FVector(70, 120, 24) }, { Cube, Steel, FVector(0, -238, 126), FVector(170, 30, 6) } },
				{ { "Nose", NAME_None, FVector(0, 1.55, .85), { { Cube, Pink, FVector(0, 300, -22), FVector(46, 230, 24) }, { Cone, Pink, FVector(0, 440, -24), FVector(44, 24, 70), FRotator(0, 0, 90) }, { Cube, Black, FVector(0, 300, -8), FVector(12, 230, 6) } } },
					{ "Engine", NAME_None, FVector(0, .74, .40), PlainEngine() },
					{ "Blower", "Engine", FVector(0, 1.0, 1.50), { { Cube, Red, FVector(0, 0, 8), FVector(44, 44, 16) } } },
					{ "SunHat", "Engine", FVector(0, 1.05, 1.72), { { Tube, Straw, FVector::ZeroVector, FVector(84, 84, 4) }, { Ball, Straw, FVector(0, 0, 4), FVector(46, 46, 34) } } },
					{ "Umbrella", NAME_None, FVector(0, 2.55, 1.0), { { Tube, Steel, FVector(0, -70, 0), FVector(5, 5, 140), Along }, { Cone, Pink, FVector(0, -122, 0), FVector(230, 230, 46), FRotator(0, 0, -90) }, { Cone, White, FVector(0, -126, 0), FVector(120, 120, 42), FRotator(0, 0, -90) } } } }, Pink } },
			{ "StretchLimo", { {
					{ Cube, White, FVector(0, 0, 74), FVector(184, 640, 52) }, { Cube, Black, FVector(0, 60, 116), FVector(156, 300, 40) }, { Cube, White, FVector(0, 60, 138), FVector(160, 304, 8) }, { Cube, Gold, FVector(0, 0, 60), FVector(190, 644, 6) }, { Tube, White, FVector(0, -204, 118), FVector(140, 140, 30) } },
				{ { "TubWater", NAME_None, FVector(0, 2.04, 1.355), { { Tube, Water, FVector::ZeroVector, FVector(114, 114, 6), FRotator::ZeroRotator, .3f } } },
					{ "Famous", "TubWater", FVector(0, 2.04, 1.355), { { Ball, Cream, FVector(0, 0, 14), FVector(28, 28, 30) }, { Cube, Black, FVector(0, 14, 18), FVector(26, 5, 7) } } },
					{ "CarpetRoll", NAME_None, FVector(0, -3.125, .45), { { Tube, Red, FVector::ZeroVector, FVector(30, 30, 168), Across }, { Tube, Gold, FVector::ZeroVector, FVector(6, 6, 180), Across } } },
					{ "Flag_L", NAME_None, FVector(1.0, -2.62, 1.19), { { Tube, Gold, FVector(0, 0, 20), FVector(3, 3, 40) }, { Cube, Violet, FVector(0, -15, 32), FVector(2, 30, 18) } } },
					{ "Flag_R", NAME_None, FVector(-1.0, -2.62, 1.19), { { Tube, Gold, FVector(0, 0, 20), FVector(3, 3, 40) }, { Cube, Violet, FVector(0, -15, 32), FVector(2, 30, 18) } } },
					{ "Plant", NAME_None, FVector(.50, 2.80, 1.29), { { Tube, Orange, FVector(0, 0, 14), FVector(30, 30, 28) }, { Ball, Green, FVector(0, 0, 56), FVector(56, 56, 66) } } } }, Gold } } };
		static const FPlain None{};
		// The five that are at home somewhere, the two trucks and the shopping cart came with their models, so one plain box is enough for whoever has no art at all.
		static const FPlain Box{ { { Cube, Yellow, FVector(0, 0, 80), FVector(170, 320, 60) } }, {}, Steel };
		const FPlain* P = All.Find(Car);
		return P ? *P : FHomeCars::Is(Car) || FTrucks::Is(Car) || Car == "ShoppingCart" ? Box : None;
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
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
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

void FNewCarLooks::Wear(TSharedPtr<FNewCarLooks>& Mine, ABuggyPawn& Car, bool bPortrait)
{
	Mine.Reset();
	if (!bPortrait) { FNewCarMoves::Forget(); FNewCarMoves::Get().Bag = 0.f; FHomeMoves::Get() = FHomeMoves(); FTruckMoves::Get() = FTruckMoves(); }
	const FCarModel& Model = Car.Model();
	const NewCarLooks::FPlain& Plain = NewCarLooks::Plain(Model.Name);
	if (Plain.Body.IsEmpty()) return;
	Mine = MakeShared<FNewCarLooks>();
	FNewCarLooks& L = *Mine;
	L.Car = Model.Name;
	USceneComponent* Body = Car.GetBody();

	// ---- where the parts of the real model stand, and which ones there are
	L.bPlain = !NewCarLooks::Load(Model.Folder, TEXT("Body"));
	for (const NewCarLooks::FStand& S : Plain.Parts) { FPart& P = L.Parts.AddDefaulted_GetRef(); P.Name = S.Name; P.Parent = S.Parent; P.At = S.At; }
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Rests = nullptr;
	if (!L.bPlain && FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/cars/%s.json"), *Model.Name.ToString()))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root && Root->TryGetObjectField(TEXT("parts"), Rests))
		for (const auto& R : (*Rests)->Values)
		{
			const FString Name(*R.Key);
			bool bHolder = false;
			for (const TCHAR* X : Model.CaliperMesh) bHolder |= X && Name == X;
			// The pawn moves the wheels itself, what holds them, and the axles, springs and links in the car's own list.
			if (Name.StartsWith(TEXT("Wheel_")) || Name.StartsWith(TEXT("Caliper_")) || bHolder || Model.Parts.ContainsByPredicate([&Name](const FCarPart& X) { return Name == X.Mesh; })) continue;
			const TSharedPtr<FJsonObject>& J = R.Value->AsObject();
			const TArray<TSharedPtr<FJsonValue>>& At = J->GetArrayField(TEXT("at"));
			FPart* P = L.Find(FName(*Name));
			if (!P) { P = &L.Parts.AddDefaulted_GetRef(); P->Name = FName(*Name); }
			P->At = FVector(At[0]->AsNumber(), At[1]->AsNumber(), At[2]->AsNumber());
			const TArray<TSharedPtr<FJsonValue>>* Turned = nullptr;
			if (J->TryGetArrayField(TEXT("turn"), Turned) && Turned->Num() == 4) P->Rest = NewCarLooks::ToBody(*Turned);
			const FString Parent = J->GetStringField(TEXT("parent"));
			P->Parent = (*Rests)->HasField(Parent) ? FName(*Parent) : NAME_None; // the others hang on the empty that holds the whole car
		}

	// ---- the car itself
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
			L.Set(P.Name, FQuat::Identity);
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

FTransform FNewCarLooks::OnPart(FName Name, const FTransform& Body) const
{
	const FPart* P = Parts.FindByPredicate([Name](const FPart& X) { return X.Name == Name; });
	if (!P || !P->Is.IsValid()) return Body;
	return FTransform(P->Rest, NewCarLooks::ToBody(P->At)).Inverse() * P->Is->GetComponentTransform();
}

FVector FNewCarLooks::Hangs(const FPart& P)
{
	const FPart* On = P.Parent.IsNone() ? nullptr : Find(P.Parent);
	return On ? On->Rest.UnrotateVector(NewCarLooks::ToBody(P.At - On->At)) : NewCarLooks::ToBody(P.At);
}

void FNewCarLooks::Set(FName Name, const FQuat& Turn, const FVector& Off, const FVector& Scale)
{
	const FPart* P = Find(Name);
	if (!P || !P->Is.IsValid()) return;
	// Some parts are turned at rest, and so is what hangs on them. The turn from here comes on top, in the axes of the car.
	const FPart* On = P->Parent.IsNone() ? nullptr : Find(P->Parent);
	const FQuat Back = On ? On->Rest.Inverse() : FQuat::Identity;
	P->Is->SetRelativeTransform(FTransform(Back * Turn * P->Rest, Hangs(*P) + Back.RotateVector(Off), Scale));
}

void FNewCarLooks::SetWhole(FName Name, const FQuat& Turn, const FVector& Off)
{
	const FPart* P = Find(Name);
	if (P && P->Is.IsValid()) P->Is->SetRelativeTransform(FTransform(Turn, Hangs(*P) + Off));
}

void FNewCarLooks::Move(ABuggyPawn& Pawn, float Dt, const float (&Up)[4], const float (&Turned)[4])
{
	const FBuggyState& B = Pawn.GetState();
	const FCarModel& Model = Pawn.Model();
	Clock = FMath::Fmod(Clock + Dt, 3600.f);
	Spun = FMath::Fmod(Spun + Dt * (4.f + 9.f * FMath::Abs(Pawn.AppliedInput().Throttle) + (B.bBoosting ? 8.f : 0.f)), 2.f * PI);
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
	else if (FHomeCars::Is(Car)) MoveHome(Pawn, Dt);
	else if (Car == FTrucks::Tow) MoveTowTruck(Pawn, Dt);
	else if (Car == FTrucks::IceCream) MoveIceCream(Pawn, Dt);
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
	// All limits and the order of the wings are from pose() in art/swan-boat/source/place.py. Inside them nothing touches.
	const FNewCarMoves& M = FNewCarMoves::Get();
	const FBuggyState& B = Pawn.GetState();
	const float Wild = FNewCarTry::Wild, Speed = FMath::Min(FMath::Abs(B.ForwardSpeed) / 1500.f, 1.f), Want = FMath::Max(M.Wings, FNewCarTry::Wings);
	const auto Within = [](float A, float Most) { return FMath::Clamp(A, -Most, Most); };

	// ---- the wings swing out like doors, lie down, and only then they flap. Back the other way around
	Beat = FMath::FInterpConstantTo(Beat, Want > .95f && Wings > .95f ? 1.f : 0.f, Dt, 4.f);
	Wings = FMath::FInterpConstantTo(Wings, Beat > .05f ? 1.f : Want, Dt, 1.85f);
	Beats = FMath::Fmod(Beats + Dt * 2.f * PI / .6f, 4.f * PI);
	const float Out = Soft(Wings / .72f), Lies = Soft((Wings - .39f) / .61f), Wobble = Beat * FMath::Sin(Beats * .5f) * Wild;
	for (const float S : { -1.f, 1.f }) // L is at -X in the art, which is the driver's right
	{
		const bool bLeft = S < 0.f;
		const float Phase = Beats + (bLeft ? 0.f : .35f); // never quite together
		const float Flaps = FMath::Clamp(Beat * (6.f + 27.f * FNewCarTry::Flap * FMath::Sin(Phase)), -22.f, 34.f), Bend = Within(Beat * 18.f * FNewCarTry::Flap * FMath::Sin(Phase - 1.1f), 24.f);
		if (bPlain) { Set(bLeft ? "Wing_L" : "Wing_R", Turn(Ahead, S * (78.f * Out + Flaps)) * Turn(Upward, S * 14.f * Out)); continue; }
		SetWhole(bLeft ? "Wing_L" : "Wing_R", Turn(Upward, -S * (90.f - FMath::Max(90.f * Out, 3.5f))) * Turn(Ahead, -S * (Flaps + 3.f * (1.f - Out))) * Turn(Aside, 90.f * Lies - 90.f));
		SetWhole(bLeft ? "WingTip_L" : "WingTip_R", Turn(Upward, -S * 24.f * (1.f - Out)) * Turn(Ahead, -S * Bend));
	}

	// ---- the neck looks into a curve a moment too late, and each piece goes farther than the one below it
	Look = FMath::FInterpTo(Look, FMath::Clamp(B.SteerAngle / 20.f, -1.f, 1.f), Dt, 2.6f);
	const auto Neck = [](float Right, float Lift) { return Turn(Upward, Right) * Turn(Aside, Lift); };
	const float Idle = 2.f * FMath::Sin(Clock * 2.3f) * Wild, Loose = -5.f * Sway.X * Wild;
	Set("Neck_1", Neck(Within(12.f * Look - 7.f * Wobble, 16.f), Within(Idle + Loose + Beat * (4.f * FMath::Sin(Beats) - 7.f), 9.f)));
	Set("Neck_2", Neck(Within(12.f * Look + 5.f * Wobble, 16.f), FMath::Clamp(Idle + Loose + 13.f * Beat, -8.f, 13.f)));
	Set("Neck_3", Neck(Within(22.f * Look + 8.f * Wobble + 5.f * FMath::Sin(Clock * .7f) * Wild, 28.f), Within(Loose + 6.f * Beat, 14.f)) * Turn(Ahead, Within(9.f * Wobble - 8.f * Sway.Y * Wild, 16.f)));

	// ---- the face: insulted most of the time, with a slow blink, and shocked in the air
	const int32 Face = FNewCarTry::Face;
	if ((Blink -= Dt) < -.5f) Blink = FMath::FRandRange(2.f, 6.f);
	const bool bAir = B.GroundedWheels == 0 && B.AirTime > .25f;
	const float Shut = Face == 1 ? 0.f : Face == 2 ? 55.f : Face == 3 ? -25.f : Face == 4 ? -22.f : bAir || Wings > .3f ? -22.f : Blink < 0.f ? 55.f * FMath::Sin(-Blink * 2.f * PI) : 0.f;
	// Each lid turns about the slanted line between the corners of its eye.
	static const FVector Slant(.6551, -.6737, .3420);
	Set("Lid_R", FQuat(Slant, FMath::DegreesToRadians(-Shut)));
	Set("Lid_L", FQuat(FVector(Slant.X, -Slant.Y, -Slant.Z), FMath::DegreesToRadians(-Shut)));
	Set("Beak", Turn(Aside, -(Face == 4 ? 24.f : Face ? 0.f : FMath::Max(24.f * Out, 20.f * FMath::Max(0.f, FMath::Sin(Clock * 1.1f) - .8f)))));
	Set("Crown", Turn(Ahead, Within(16.f * Wobble - 12.f * Sway.Y * Wild, 16.f)) * Turn(Aside, Within(8.f * Beat * FMath::Abs(FMath::Sin(Beats)) - 9.f * Sway.X * Wild, 16.f)));

	// ---- and what drags behind. The pedals turn all the time and far too fast, though nobody touches them
	Pedal = FMath::Fmod(Pedal + Dt * 2.f * PI * (2.f + 3.f * Speed) * FNewCarTry::Pedals, 2.f * PI);
	Set("Pedals", FQuat(Aside, -Pedal));
	Set("Tail", Turn(Upward, Within(9.f * FMath::Sin(Clock * 7.f) * Wild + 9.f * Wobble, 18.f)) * Turn(Aside, -16.f * Beat));
	Set("Sign", Turn(Ahead, Within(13.f * Sway.Y * Wild + 6.f * Wobble, 13.f)) * Turn(Aside, -FMath::Clamp((10.f * Speed - 12.f * Sway.X) * Wild, 0.f, 30.f)));
	Set("Rope", Turn(Upward, Within((-16.f * Sway.Y + 4.f * Speed * FMath::Sin(Clock * 5.f)) * Wild + 10.f * Wobble, 22.f)));
}

void FNewCarLooks::MoveDragster(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	// All limits are from pose() in art/dragster/source/place.py. Inside them nothing touches.
	const FNewCarMoves& M = FNewCarMoves::Get();
	const FBuggyState& B = Pawn.GetState();
	const float Wild = FNewCarTry::Wild, Gas = FMath::Abs(Pawn.AppliedInput().Throttle), Speed = FMath::Min(FMath::Abs(B.ForwardSpeed) / 2000.f, 1.f);
	const bool bRoars = B.bBoosting || M.bInsideOut;

	// ---- the umbrella pops open in a tenth of a second, and only an open one turns inside out. Closing takes longer, the other way around
	const float WantBlown = FMath::Max(M.bInsideOut ? 1.f : 0.f, FNewCarTry::Blown), WantOpen = Blown > 0.f ? 1.f : FMath::Max3(M.Umbrella, FNewCarTry::Umbrella, WantBlown);
	Umbrella = FMath::FInterpConstantTo(Umbrella, WantOpen, Dt, Umbrella < WantOpen ? 10.f : 3.75f);
	Blown = FMath::FInterpConstantTo(Blown, Umbrella > .99f ? WantBlown : 0.f, Dt, 7.5f);
	if (bPlain) { const float Wide = FMath::Lerp(.14f, 1.f, Soft(Umbrella)); Set("Umbrella", FQuat::Identity, FVector::ZeroVector, FVector(Wide, Blown > .5f ? -1.f : 1.f, Wide)); }
	else
	{
		// Its shape keys come as meshes of their own, and one of them shows. At this speed nobody sees the steps.
		static const FName Shapes[7] = { "Umbrella", "Umbrella_1", "Umbrella_2", "Umbrella_3", "Umbrella_Open", "Umbrella_Blown", "Umbrella_InsideOut" };
		int32 Shows = Blown > .75f ? 6 : Blown > .25f ? 5 : FMath::RoundToInt(Umbrella * 4.f);
		const auto Real = [this](int32 i) { const FPart* P = Find(Shapes[i]); return P && P->bReal && P->Is.IsValid() ? P->Is.Get() : nullptr; };
		if (!Real(Shows)) Shows = 0;
		for (int32 i = 0; i < 7; ++i) if (USceneComponent* Is = Real(i)) Is->SetVisibility(i == Shows);
	}

	// ---- the engine never stands still. Both numbers in front of Beats are whole after 200 PI, so nothing jumps there
	Beats = FMath::Fmod(Beats + Dt * (34.f + 30.f * FMath::Max(Gas, Speed) + (bRoars ? 12.f : 0.f)), 200.f * PI);
	const float Shake = FMath::Min((.3f + .4f * Gas + .3f * Speed + (bRoars ? .8f : 0.f)) * Wild, 1.5f);
	Set("Engine", Turn(Aside, .7f * Shake * FMath::Sin(Beats)) * Turn(Ahead, Shake * FMath::Sin(Beats * 1.31f)) * Turn(Upward, .5f * Shake * FMath::Sin(Beats * .83f)));
	// Its mouth chatters, and on boost it laughs.
	Mouth = FMath::FInterpConstantTo(Mouth, bRoars ? 1.f : FNewCarTry::Mouth, Dt, 9.f);
	const float Chatters = 6.f + 5.f * Gas + 5.f * FMath::Sin(Beats * .57f) * FMath::Min(Wild, 1.f), Laughs = 28.f - 5.f * FMath::Abs(FMath::Sin(Beats * .5f)) * FMath::Min(Wild, 1.f);
	SetWhole("Blower", Turn(Aside, FMath::Clamp(FMath::Lerp(Chatters, FNewCarTry::Mouth > 0.f && !bRoars ? 28.f : Laughs, Mouth), 0.f, 28.f)));

	// ---- the hat hops when the car is pushed up, and falls back on. The higher it is, the farther it may tip without cutting into the engine
	const float Rising = float(B.Velocity.Z), Push = Rising - WasRising;
	WasRising = Rising;
	if (Push > 60.f) HatSpeed = FMath::Max(HatSpeed, FMath::Min(Push * .3f, 150.f) * Wild);
	HatSpeed -= 981.f * Dt;
	Hat = FMath::Clamp(Hat + HatSpeed * Dt, 0.f, 12.f);
	if (Hat <= 0.f || Hat >= 12.f) HatSpeed = 0.f;
	const float Hop = FMath::Max3(Hat, FNewCarTry::Hat * 12.f, bRoars ? 2.f * FMath::Abs(FMath::Sin(Beats * .5f)) * FMath::Min(Wild, 1.f) : 0.f);
	SetWhole("SunHat", Turn(Aside, FMath::Clamp(-9.f * Sway.X * Wild, -.6f * Hop, .6f * Hop)), FVector(0, 0, Hop));

	// ---- the nose comes up on boost, and all of the car with it, besides the back wheels. On its board both ends stay down
	Nose = FMath::FInterpTo(Nose, FMath::Max(B.bBoosting && B.GroundedWheels > 0 && B.Ground != EBuggyGround::Water ? 1.f : 0.f, FNewCarTry::Nose), Dt, 6.f);
#if WB_NEW_CARS > 2
	Pawn.LiftNose(FMath::Min(Nose * FNewCarTry::NoseUp, 8.f));
#endif
}

void FNewCarLooks::MoveLimo(ABuggyPawn& Pawn, float Dt)
{
	using namespace NewCarLooks;
	const FNewCarMoves& M = FNewCarMoves::Get();
	const float Want = FMath::Min(M.Roll, 1.f - FNewCarTry::Unrolled), Wild = FNewCarTry::Wild, Speed = FMath::Min(FMath::Abs(Pawn.GetState().ForwardSpeed) / 1500.f, 1.f);
	const auto Within = [](float A, float Most) { return FMath::Clamp(A, -Most, Most); };
	Roll = FMath::FInterpConstantTo(Roll, Want, Dt, 1.8f);
	const float Thin = FMath::Sqrt(.048f + .952f * FMath::Clamp(Roll, 0.f, 1.f)); // as much carpet as is left, around its gold rod
	Set("CarpetRoll", FQuat(Aside, (Roll - 1.f) * 22.f), FVector::ZeroVector, FVector(1.f, Thin, Thin));
	// The water stays level a moment longer than the tub does, and the star goes along.
	Set("TubWater", Turn(Ahead, Within(8.f * Sway.Y * Wild + .8f * FMath::Sin(Clock * 5.f), 8.f)) * Turn(Aside, Within(7.f * Sway.X * Wild + .8f * FMath::Sin(Clock * 4.3f), 8.f)));
	if (const FPart* Star = Find("Famous"); Star && Star->Is.IsValid()) Star->Is->SetVisibility(FNewCarTry::bFamous, true);
	const auto Flag = [&](float Later) { return Turn(Upward, Within((6.f + 14.f * Speed) * FMath::Sin(Clock * (6.f + 14.f * Speed) + Later) * Wild - 20.f * Sway.Y, 60.f)); };
	Set("Flag_L", Flag(0.f));
	Set("Flag_R", Flag(1.f));
	Set("Plant", Turn(Ahead, Within(-12.f * Sway.Y * Wild, 14.f)) * Turn(Aside, Within(-12.f * Sway.X * Wild, 14.f)));
}
#endif
