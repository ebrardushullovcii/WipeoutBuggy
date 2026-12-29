// The tow truck's bonus for towers: it hooks one up and takes it to another place.
#include "TowTower.h"

#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "Endless.h"
#include "Engine/World.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "NewCars.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "Trucks.h"
#include "TowerSquares.h"

namespace TowTower
{
	/** What hangs on the hook. There is only one truck in a round. */
	struct FHanging
	{
		TWeakObjectPtr<ATowerActor> Load, Picture;
		/** Where it goes as soon as the truck has left that place: one of the map's, or any other. */
		int32 Goal = INDEX_NONE;
		FBuildSpot Place;
		bool HasGoal() const { return Goal != INDEX_NONE || Place.bOk; }
		void DropGoal() { Goal = INDEX_NONE; Place = FBuildSpot(); }
	};
	static FHanging& Memory() { static FHanging Is; return Is; }

	constexpr float Slow = 700.f;
	/** The truck has to be this far from the middle before a tower comes down there. */
	constexpr float Clear = 950.f;

	static bool Drives(const ARoundGame& Round) { return FTow::bOn && !Round.IsOver() && Round.Car() && Round.Car()->Model().Name == FTrucks::Tow; }
	static float Reach() { return FNewCars::Num(FTrucks::Tow, "TowerBonusRadius") * 100.f; }
	static float Away(const ARoundGame& Round, const FVector& At) { return float(FVector::Dist2D(Round.Car()->GetActorLocation(), At)); }
	static bool IsSlow(const ARoundGame& Round) { return Round.Car()->GetState().Velocity.Size() < Slow; }

	/** A spin on the spot is best next to a tower with a crowd around it, so the trick goes first there. */
	static bool HasCrowd(const ARoundGame& Round)
	{
		TArray<FSurfer*> Them;
		const FVector At = Round.Car()->GetActorLocation();
		Round.Crowd()->Gather(FVector2f(float(At.X), float(At.Y)), 1400.f, Them);
		return Them.Num() >= FTow::Crowd;
	}

	static ATowerActor* Close(const ARoundGame& Round)
	{
		ATowerActor* Best = nullptr;
		float Least = Reach();
		for (ATowerActor* T : Round.AllTowers()) if (T && T->Site) if (const float Far = Away(Round, T->GetActorLocation()); Far < Least) { Least = Far; Best = T; }
		return Best;
	}

	static bool Stands(const ARoundGame& Round, const ATowerActor& T, int32 Site)
	{
		const FTowerSite& S = Round.Map().Sites[Site];
		if (T.Site == &S) return true;
		return !S.bAdded && !Round.TowerAt(Site) && !Round.IsCrowded(Site, T.Info->Name, &T) && TowerFit::Fits(Round, S, T.Info->Name) && ADamFinale::IsDry(Round, Site);
	}

	/** Under the truck, wherever a tower may stand. */
	static FBuildSpot Here(const ARoundGame& Round, const ATowerActor& T)
	{
		if (!FBuildRules::bAnywhere || !FBuildRules::Knows(Round)) { FBuildSpot No; No.Why = TEXT("No free square"); return No; }
		const FVector At = Round.Car()->GetActorLocation();
		return FBuildRules::Check(Round, FVector2f(At.X, At.Y), T.Info->Name, &T);
	}

	static void DropPicture()
	{
		FHanging& M = Memory();
		if (ATowerActor* P = M.Picture.Get()) P->Destroy();
		M.Picture = nullptr;
	}

	/** The same see-through helper the build view uses, only solid, small, and tied to the hook, so it swings with it. */
	static void MakePicture(ARoundGame& Round, const ATowerActor& T)
	{
		DropPicture();
		ABuggyPawn* Car = Round.Car();
		ATowerActor* P = Round.GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), FTransform(T.GetActorLocation()));
		if (!P) return;
		P->Build(&Round, T.Info->Name, T.Site, INDEX_NONE);
		P->HideBase(true);
		const FIntPoint Look = AEndless::LookOf(&Round, T);
		P->ShowTiers(Look.X, Look.Y);
		float Top = 0.f;
		TInlineComponentArray<UStaticMeshComponent*> All(P);
		for (const UStaticMeshComponent* C : All) if (C->IsVisible() && C->GetStaticMesh()) Top = FMath::Max(Top, float(C->Bounds.Origin.Z + C->Bounds.BoxExtent.Z - P->GetActorLocation().Z));
		const float Size = FTow::Tall * 100.f / FMath::Max(Top, 300.f);
		USceneComponent* Hook = FTruckMoves::Get().HookPart.Get();
		P->AttachToComponent(Hook ? Hook : Car->GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
		USceneComponent* Root = P->GetRootComponent();
		Root->SetRelativeLocation(Hook ? FVector(0, 0, -62.f - FTow::Tall * 50.f) : FVector(-420, 0, 60));
		Root->SetRelativeRotation(FRotator(0, 180, 0));
		Root->SetRelativeScale3D(FVector(Size));
		Memory().Picture = P;
	}

	/** It stops being a load and stands somewhere again, as a new tower with everything the old one had. */
	static bool Land(ARoundGame& Round, int32 Site)
	{
		FHanging& M = Memory();
		ATowerActor* T = M.Load.Get();
		DropPicture();
		M = FHanging();
		if (!T) return false;
		T->bTowed = false;
		AEndless* Mover = AEndless::Of(&Round);
		return Mover && Mover->Place(*T, Site);
	}
}

ATowerActor* FTow::Load() { return TowTower::Memory().Load.Get(); }
ATowerActor* FTow::Picture() { return TowTower::Memory().Picture.Get(); }

bool FTow::CanHook(const ARoundGame& Round, const ATowerActor& T, FString* Why)
{
	const auto No = [Why](const TCHAR* Text) { if (Why) *Why = Text; return false; };
	if (MergedTowers::IsMerged(T) || MergedTowers::Whole(Round, T)) return No(TEXT("Merged towers are too heavy"));
	if (T.IsBroken()) return No(TEXT("Fix it first"));
	if (T.bTowed || !T.Site || !AEndless::Of(&Round)) return No(TEXT("Not now"));
	return true;
}

bool FTow::Hook(ARoundGame& Round, ATowerActor& T)
{
	using namespace TowTower;
	if (!Round.Car() || Load() || !CanHook(Round, T)) return false;
	// A new one takes over at once. That ends whatever the old one had going on: whom it held, what flew around, its lights and its songs.
	const int32 Index = T.Index, Site = int32(T.Site - Round.Map().Sites.GetData());
	if (!AEndless::Of(&Round)->Place(T, Site, true)) return false;
	ATowerActor* Mine = Round.Tower(Index);
	if (!Mine) return false;
	MakePicture(Round, *Mine);
	Mine->Tow();
	Memory().Load = Mine;
	Round.LinkTowers();
	Round.Crowd()->MarkTowersDirty();
	Round.Noise("TowChain", Round.Car()->GetActorLocation());
	Round.Noise("TowerPark", Round.Car()->GetActorLocation());
	return true;
}

bool FTow::SetDown(ARoundGame& Round, int32 Site)
{
	const ATowerActor* T = Load();
	return T && Round.Map().Sites.IsValidIndex(Site) && TowTower::Stands(Round, *T, Site) && TowTower::Land(Round, Site);
}

void FTow::PutBack(ARoundGame& Round)
{
	if (const ATowerActor* T = Load()) TowTower::Land(Round, int32(T->Site - Round.Map().Sites.GetData()));
	else Forget();
}

void FTow::Forget() { TowTower::DropPicture(); TowTower::Memory() = TowTower::FHanging(); }

int32 FTow::Square(const ARoundGame& Round, float& AwayCm)
{
	const ATowerActor* T = Load();
	int32 Best = INDEX_NONE;
	AwayCm = 1e9f;
	const bool bAny = FBuildRules::bAnywhere && FBuildRules::Knows(Round);
	// Quiet ground is like any other place, so only its own and the special squares pull it.
	if (T) for (int32 i = 0; i < Round.Map().Sites.Num(); ++i) if (const float Far = TowTower::Away(Round, Round.Map().Sites[i].Where); Far < AwayCm && (!bAny || T->Site == &Round.Map().Sites[i] || !TowerSquares::IsQuiet(Round.Map().Sites[i])) && TowTower::Stands(Round, *T, i)) { AwayCm = Far; Best = i; }
	return Best;
}

bool FTow::Press(ARoundGame& Round)
{
	using namespace TowTower;
	FHanging& M = Memory();
	if (!Drives(Round) || Round.Trick.IsOn()) return false;
	const auto No = [&Round] { ++Round.Trick.Refused; Round.Noise2D("Denied"); return true; };
	if (Load())
	{
		if (M.HasGoal()) { M.DropGoal(); return true; }
		float Far; const int32 Site = Square(Round, Far);
		if (Site != INDEX_NONE && Far <= Reach() * 1.6f) { M.Goal = Site; return true; }
		M.Place = Here(Round, *Load());
		return M.Place.bOk ? true : No();
	}
	if (!IsSlow(Round)) return false;
	ATowerActor* T = Close(Round);
	if (!T || !CanHook(Round, *T) || HasCrowd(Round)) return false;
	return Hook(Round, *T) ? true : No();
}

void FTow::Advance(ARoundGame& Round)
{
	using namespace TowTower;
	FHanging& M = Memory();
	// Sold, moved or replaced in the meantime. Then nothing hangs there any more.
	if (!Load()) { if (M.Picture.IsValid() || M.HasGoal()) Forget(); return; }
	if (!Drives(Round)) { PutBack(Round); return; }
	if (M.Place.bOk)
	{
		const float Off = Away(Round, M.Place.Where);
		if (Off > Reach() * 3.f) { M.DropGoal(); return; }
		if (Off <= Clear) return;
		// Somebody may have built there in the meantime.
		const FBuildSpot Now = FBuildRules::Check(Round, FVector2f(M.Place.Where.X, M.Place.Where.Y), Load()->Info->Name, Load());
		M.DropGoal();
		if (!Now.bOk) return;
		if (const int32 To = Now.Square != INDEX_NONE ? Now.Square : Round.FreePlace(Now); To != INDEX_NONE) Land(Round, To);
		return;
	}
	if (M.Goal == INDEX_NONE) return;
	if (!Round.Map().Sites.IsValidIndex(M.Goal) || !Stands(Round, *Load(), M.Goal)) { M.Goal = INDEX_NONE; return; }
	const float Far = Away(Round, Round.Map().Sites[M.Goal].Where);
	if (Far > Reach() * 3.f) M.Goal = INDEX_NONE; // drove away with it after all
	else if (Far > Clear) Land(Round, M.Goal);
}

void FTow::Draw(ARoundGame& Round)
{
	const ATowerActor* T = Load();
	if (!T || !bLights || !Round.Fx()) return;
	if (const FBuildSpot& Spot = TowTower::Memory().Place; Spot.bOk)
	{
		const FLinearColor Color(1.f, .62f, .08f);
		Round.Fx()->Disc(Spot.Where, 520.f, Color, .5f);
		Round.Fx()->LightBeam(Spot.Where, Spot.Where + FVector(0, 0, 2600), 110.f, Color, .5f, .3f);
	}
	const bool bAny = FBuildRules::bAnywhere && FBuildRules::Knows(Round);
	for (int32 i = 0; i < Round.Map().Sites.Num(); ++i)
	{
		if ((bAny && T->Site != &Round.Map().Sites[i] && TowerSquares::IsQuiet(Round.Map().Sites[i])) || !TowTower::Stands(Round, *T, i)) continue;
		const bool bHome = T->Site == &Round.Map().Sites[i], bGoal = TowTower::Memory().Goal == i;
		const FLinearColor Color = bGoal ? FLinearColor(1.f, .62f, .08f) : bHome ? FLinearColor(.95f, .9f, .75f) : FLinearColor(.05f, .75f, .68f);
		const FVector At = Round.Map().Sites[i].Where;
		Round.Fx()->Disc(At, 520.f, Color, bGoal ? .5f : .3f);
		Round.Fx()->LightBeam(At, At + FVector(0, 0, 2600), 110.f, Color, .5f, bHome ? .12f : .3f);
	}
}

FString FTow::Sign(const ARoundGame& Round, bool& bReady)
{
	using namespace TowTower;
	bReady = true;
	if (!Drives(Round) || Round.Trick.IsOn()) return FString();
	if (const ATowerActor* T = Load())
	{
		if (Memory().HasGoal()) return TEXT("Drive on, it lands here");
		float Far; const int32 Site = Square(Round, Far);
		if (Site != INDEX_NONE && Far <= Reach() * 1.6f) return T->Site == &Round.Map().Sites[Site] ? TEXT("Put the tower back") : TowerSquares::Of(Round.Map().Sites[Site]) != TowerSquares::None ? TEXT("Set it on the special square") : TEXT("Set the tower down");
		const FBuildSpot Spot = Here(Round, *T);
		bReady = Spot.bOk;
		return Spot.bOk ? FString(TEXT("Set the tower down")) : Spot.Why;
	}
	const ATowerActor* Near = IsSlow(Round) ? Close(Round) : nullptr;
	return Near && CanHook(Round, *Near) && !HasCrowd(Round) ? FString(TEXT("Hook up the tower")) : FString();
}
