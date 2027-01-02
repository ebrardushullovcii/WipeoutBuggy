// What stands under towers on a slope. The models come from art/tower-bases, see docs/tower-bases.md.
#include "TowerBase.h"
#include "PhoneCpu.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "GameData.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "RoundGame.h"
#include "SubletAct.h"
#include "TowerActor.h"

namespace
{
	const TCHAR* const Maps[] = { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam") };

	/** None for the plain block, for a map without a base of its own, and as long as the models aren't imported. */
	UStaticMesh* Model(const UWorld* World, bool bMerged = false)
	{
		if (FTowerBase::Shown > (int32)UE_ARRAY_COUNT(Maps)) return nullptr;
		FString Map = FTowerBase::Shown > 0 ? FString(Maps[FTowerBase::Shown - 1]) : ADriveMap::NameOf(World).ToString();
		// The new maps have no base of their own yet, so they borrow the one that fits best.
		static const TMap<FString, FString> Borrowed = { { TEXT("Ship"), TEXT("Coast") }, { TEXT("Corn"), TEXT("Coast") }, { TEXT("Airport"), TEXT("Dam") }, { TEXT("Ski"), TEXT("Dam") }, { TEXT("Moon"), TEXT("Redwater") } };
		if (const FString* From = Borrowed.Find(Map)) Map = *From;
		const FString Name = TEXT("TowerBase_") + Map + (bMerged ? TEXT("Wide") : TEXT(""));
		const FString Pkg = FString::Printf(TEXT("/Game/Art/Towers/Bases/%s"), *Name);
		return FPackageName::DoesPackageExist(Pkg) ? LoadObject<UStaticMesh>(nullptr, *(Pkg + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	}

	/** What has to be on the base: how far its middle is from the tower's along the line of the two, and half its size, in cm. */
	struct FFootprint { FName Name; float Mid; FVector2f Half; };
	/** The model is 30 x 12 m. Some merged towers have a sign on one side or something else that sticks out. Measured on the models, up to 30 cm above the ground. */
	const FVector2f WideHalf(1500.f, 600.f);
	FFootprint FootprintOf(FName Merged)
	{
		static const FFootprint All[] = {
			{ "SlushieMachine", -270.f, FVector2f(1500.f, 600.f) }, { "FreeSamples", -345.f, FVector2f(1580.f, 600.f) }, { "BugZapper", -170.f, FVector2f(1580.f, 600.f) },
			{ "DunkTank", -90.f, FVector2f(1680.f, 640.f) }, { "BadHairDay", 0.f, FVector2f(1540.f, 600.f) }, { "SnowGlobe", 60.f, FVector2f(1570.f, 770.f) }, { "WackyWalter", 20.f, FVector2f(1960.f, 600.f) } };
		for (const FFootprint& F : All) if (F.Name == Merged) return F;
		return { Merged, 0.f, WideHalf };
	}

	/** So much uneven ground under a merged tower is fine without a base. Its own feet go 40 cm into the ground, and cars can still get through below it. */
	constexpr float Level = 60.f;

	/** The front is where the lifebuoy, the gauge and the pipe are. It looks downhill, because that's the side most of which is above the ground. */
	float Downhill(const ATowerActor& Tower, const FTransform& Foot, bool bMerged)
	{
		const float Yaw = Foot.Rotator().Yaw;
		const ACrowd* Crowd = Tower.Game() ? Tower.Game()->Crowd() : nullptr;
		if (!Crowd || !Crowd->Grid.IsLoaded()) return Yaw;
		float Best = Yaw, Low = MAX_flt;
		for (int32 i = 0; i < 4; i += bMerged ? 2 : 1) // a wide one only fits in two ways
		{
			const FVector P = Foot.GetLocation() + FRotator(0, Yaw + 90.f * i, 0).RotateVector(FVector(0, bMerged ? 800 : 600, 0)); // the front is +Y
			const FVector2f At(P.X, P.Y);
			if (!Crowd->Grid.IsInside(At)) continue;
			// A few centimetres don't matter. Then it looks the same way as the tower.
			if (const float Z = Crowd->Grid.HeightAt(At); Z < Low - 5.f) { Low = Z; Best = Yaw + 90.f * i; }
		}
		return Best;
	}
}

bool FTowerBase::IsHere(const UWorld* World)
{
	// The F1 menu asks all the time, and looking for something that isn't there takes a while.
	static TWeakObjectPtr<const UWorld> On;
	static bool bIs = false;
	if (On.Get() != World) { On = World; bIs = World && Model(World); }
	return bIs;
}

FVector2f FTowerBase::MergedHalf(FName Merged)
{
	const FFootprint Foot = FootprintOf(Merged);
	return FVector2f(Foot.Half.X + FMath::Abs(Foot.Mid), Foot.Half.Y);
}

bool FTowerBase::Needs(const ARoundGame& Round, FName Merged, const FVector2f& At, float Yaw, float& Top, float& Drop)
{
	if (!bWide || !Round.Crowd() || !Round.Crowd()->Grid.IsLoaded()) return false;
	const FWalkGrid& Grid = Round.Crowd()->Grid;
	const FFootprint Foot = FootprintOf(Merged);
	float Low = MAX_flt, High = -MAX_flt;
	for (float X = -Foot.Half.X; X <= Foot.Half.X; X += 100.f) for (float Y = -Foot.Half.Y; Y <= Foot.Half.Y; Y += 100.f)
	{
		const FVector2f P = At + FVector2f(Foot.Mid + X, Y).GetRotated(Yaw);
		if (!Grid.IsInside(P)) return false;
		const float Z = Grid.HeightAt(P);
		Low = FMath::Min(Low, Z); High = FMath::Max(High, Z);
	}
	Top = High + Lift; Drop = Top - Low;
	return High - Low > Level;
}

void FTowerBase::Settle(UStaticMeshComponent& Base, const ATowerActor& Tower, const FTransform& Place, float Drop, bool bMerged)
{
	const UStaticMesh* Mesh = Base.GetStaticMesh();
	if (!Mesh) return;
	// Sublet's camper van is wider than a square, and its wheels need something to stand on.
	const float Square = Tower.Info->Name == "HermitCrab" ? FSublet::Foot : 415.f;
	const FFootprint Print = bMerged ? FootprintOf(Tower.Info->Name) : FFootprint{ NAME_None, 0.f, FVector2f(Square, Square) };
	const FTransform Foot(Place.GetRotation(), Place.TransformPosition(FVector(Print.Mid, 0, 0)));
	const float Deep = FMath::Max(Drop, 0.f) + 40.f;
	const bool bWasStatic = Base.Mobility == EComponentMobility::Static;
	if (bWasStatic) Base.SetMobility(EComponentMobility::Movable);
	if (Mesh->GetName().StartsWith(TEXT("TowerBase_")))
	{
		// It goes 6.2 m down, and whatever isn't needed is in the ground. On the steepest slopes the F1 menu allows it gets longer, so it never floats.
		const float Has = -Mesh->GetBoundingBox().Min.Z;
		const FVector2f Size = bMerged ? Print.Half / WideHalf : Print.Half / 415.f;
		Base.SetWorldTransform(FTransform(FRotator(0, Downhill(Tower, Foot, bMerged), 0), Foot.GetLocation() + FVector(0, 0, 2.f), FVector(Size.X, Size.Y, Has > 0.f ? FMath::Max(1.f, Deep / Has) : 1.f)));
	}
	else Base.SetWorldTransform(FTransform(Foot.GetRotation(), Foot.GetLocation() - FVector(0, 0, Deep * 0.5f - 2.f), FVector(Print.Half.X / 50.f, Print.Half.Y / 50.f, Deep / 100.f)));
	if (bWasStatic) Base.SetMobility(EComponentMobility::Static);
}

UStaticMeshComponent* FTowerBase::Make(ATowerActor& Tower, const FTransform& Foot, float Drop, bool bMerged)
{
	UStaticMeshComponent* B = NewObject<UStaticMeshComponent>(&Tower);
	if (UStaticMesh* Mesh = Model(Tower.GetWorld(), bMerged)) B->SetStaticMesh(Mesh);
	else
	{
		B->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad()));
		if (UMaterialInterface* M = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Marine_enamel.MI_Marine_enamel")).TryLoad())) B->SetMaterial(0, M);
	}
	// Only the car bumps into it, and a preview stops nobody. On level ground cars slide round the tower itself, as they always did.
	B->SetCollisionEnabled(Tower.Index != INDEX_NONE && !(Tower.Site && Tower.Site->bLip) ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	B->SetCollisionObjectType(ECC_WorldDynamic);
	B->SetCollisionResponseToAllChannels(ECR_Ignore);
	B->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	B->SetGenerateOverlapEvents(false);
	B->SetCanEverAffectNavigation(false);
	const bool bStaticBase = FPhoneCpu::Physics() && Tower.Index != INDEX_NONE && Tower.Info && Tower.Info->Name != "HermitCrab";
	B->SetMobility(bStaticBase ? EComponentMobility::Static : EComponentMobility::Movable);
	if (Tower.Index != INDEX_NONE) B->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Static;
	// It doesn't squash and stretch with the tower.
	B->SetUsingAbsoluteLocation(true); B->SetUsingAbsoluteRotation(true); B->SetUsingAbsoluteScale(true);
	if (!bStaticBase) B->SetupAttachment(Tower.GetRootComponent());
	Settle(*B, Tower, Foot, Drop, bMerged);
	B->RegisterComponent();
	return B;
}

void FTowerBase::Renew(const ARoundGame& Round)
{
	for (ATowerActor* T : Round.AllTowers()) if (T) T->SetBase();
}
