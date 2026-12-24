// Race speed: what the things in a race cost, and cheaper ways to show some of them.
// Everything is in this one file. It adds its switches to FSpeedSwitches by itself once the engine is up,
// so they are on the F1 page "What costs speed" as well, where their values are saved.
//
//   -SpeedTest=race_saltrush -SpeedCompare=RacePrices     what each thing in a race costs: it is hidden, and the test says what that saves
//   -SpeedTest=race_saltrush -SpeedCompare=RaceSpeed      the cheaper ways, each against the race as it is
//   -SpeedTest=race_saltrush -SpeedCompare=RaceWheelShadows+RaceBoxShadows   only these
//
// docs/race-speed.md has the counts behind them and what is measured so far.
#include "CoreMinimal.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "LongPictures.h"
#include "MapActors.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Paths.h"
#include "RaceArt.h"
#include "RaceDirector.h"
#include "RaceMemory.h"
#include "RaceGameMode.h"
#include "RaceRival.h"
#include "SpeedSwitches.h"
#include "StaticMeshResources.h"
#include "TunePanel.h"

namespace Census { FString Write(UWorld* World); }

namespace RaceSpeed
{
	enum EThing { People, Loose, Wheels, Riders, Bodies, Boxes, Plants, Copies, ThingCount };

	/** Hidden to find out what they cost. Never saved. */
	static bool bGone[ThingCount];
	/** The cheaper ways. All of them off is the race as it was. */
	static bool bNoWheelShadows = false, bNoBoxShadows = false, bLightPeople = false, bTwinWheels = false;
	static bool bChanged = true;

	using FParts = TArray<UPrimitiveComponent*>;
	using FKept = TSet<TWeakObjectPtr<UPrimitiveComponent>>;

	struct FRaceParts { FParts Of[ThingCount]; };

	/** What this file changed, so that it puts back exactly that. */
	static FKept Hidden, Shadowless;
	/** Wheels that wear their twin's model, and the one they came with. */
	static TMap<TWeakObjectPtr<UStaticMeshComponent>, TWeakObjectPtr<UStaticMesh>> Twinned;

	static bool IsRace(const UWorld* World) { return World && World->GetAuthGameMode<ARaceGameMode>(); }

	/** The spectators and the boards they hold, as build_race.py names them. */
	static bool IsPerson(const UStaticMeshComponent& Part)
	{
		const UStaticMesh* Mesh = Part.GetStaticMesh();
		return Mesh && (Mesh->GetName().StartsWith(TEXT("Kip")) || Mesh->GetName().StartsWith(TEXT("Riptide")));
	}

	static void Gather(UWorld* World, FRaceParts& Out)
	{
		for (TActorIterator<ARaceRival> It(World); It; ++It)
		{
			TInlineComponentArray<UPrimitiveComponent*> Parts(*It);
			for (UPrimitiveComponent* Part : Parts)
			{
				const FString Name = Part->GetName();
				if (Name.StartsWith(TEXT("Wheel")) || Name == TEXT("Prop")) Out.Of[Wheels].Add(Part);
				else if (Name == TEXT("Rider")) Out.Of[Riders].Add(Part);
				else if (Name == TEXT("Body")) Out.Of[Bodies].Add(Part);
			}
		}
		for (TActorIterator<AArtInstances> It(World); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> Groups(*It);
			// Plants are the ones with lighter versions for the distance. FPlantDraw has moved them to the plain kind of component, so the kind no longer tells.
			for (UInstancedStaticMeshComponent* Group : Groups)
				Out.Of[IsPerson(*Group) ? People : Group->IsA<UHierarchicalInstancedStaticMeshComponent>() || (Group->GetStaticMesh() && Group->GetStaticMesh()->GetNumLODs() > 1) ? Plants : Copies].Add(Group);
		}
		// The cones and tires that can be knocked over. The race director finds them by the same tag.
		for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
			if (It->ActorHasTag("Drum") && It->GetStaticMeshComponent()) Out.Of[Loose].Add(It->GetStaticMeshComponent());
		const ARaceGameMode* Mode = World->GetAuthGameMode<ARaceGameMode>();
		if (ARaceDirector* Director = Mode ? Mode->GetDirector() : nullptr)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> Groups(Director);
			for (UInstancedStaticMeshComponent* Group : Groups)
				if (Group->GetStaticMesh() && Group->GetStaticMesh()->GetName().StartsWith(TEXT("ItemBox"))) Out.Of[Boxes].Add(Group);
		}
	}

	/**
	 * The same model under another name: Ria_Wheel0 and Ria_Wheel2. A rival's two left wheels are one shape with one paint, and so are its two right ones,
	 * but each is a model of its own, so the graphics card gets an order for each. Wearing the same model, two of them go out as one order.
	 */
	static bool AreTwins(const UStaticMesh* A, const UStaticMesh* B)
	{
		if (!A || !B || A == B || !A->GetRenderData() || !B->GetRenderData()) return false;
		// Only the number at the end may differ.
		const FString NameA = A->GetName(), NameB = B->GetName();
		if (NameA.Len() != NameB.Len() || NameA.LeftChop(1) != NameB.LeftChop(1)) return false;
		if (A->GetNumTriangles(0) != B->GetNumTriangles(0) || A->GetNumVertices(0) != B->GetNumVertices(0) || A->GetNumSections(0) != B->GetNumSections(0)) return false;
		if (!A->GetBounds().Origin.Equals(B->GetBounds().Origin, 0.01) || !A->GetBounds().BoxExtent.Equals(B->GetBounds().BoxExtent, 0.01)) return false;
		for (int32 Slot = 0; Slot < A->GetStaticMaterials().Num(); ++Slot) if (A->GetMaterial(Slot) != B->GetMaterial(Slot)) return false;
		// Where the points can be read, every one has to match.
		const FPositionVertexBuffer& PointsA = A->GetRenderData()->LODResources[0].VertexBuffers.PositionVertexBuffer;
		const FPositionVertexBuffer& PointsB = B->GetRenderData()->LODResources[0].VertexBuffers.PositionVertexBuffer;
		if (PointsA.GetAllowCPUAccess() && PointsB.GetAllowCPUAccess() && PointsA.GetVertexData() && PointsB.GetVertexData())
			for (uint32 Point = 0; Point < PointsA.GetNumVertices(); ++Point) if (!PointsA.VertexPosition(Point).Equals(PointsB.VertexPosition(Point), 0.001f)) return false;
		return true;
	}

	static void SyncTwins(const FParts& Wheels)
	{
		for (auto It = Twinned.CreateIterator(); It; ++It)
		{
			UStaticMeshComponent* Wheel = It->Key.Get();
			if (Wheel && bTwinWheels) continue;
			if (Wheel && It->Value.IsValid()) Wheel->SetStaticMesh(It->Value.Get());
			It.RemoveCurrent();
		}
		if (!bTwinWheels) return;
		// The wheels of one rival follow each other in the list.
		for (int32 First = 0; First < Wheels.Num(); ++First)
		{
			UStaticMeshComponent* Lead = Cast<UStaticMeshComponent>(Wheels[First]);
			if (!Lead || Twinned.Contains(Lead)) continue;
			for (int32 Next = First + 1; Next < Wheels.Num(); ++Next)
			{
				UStaticMeshComponent* Wheel = Cast<UStaticMeshComponent>(Wheels[Next]);
				if (!Wheel || Wheel->GetOwner() != Lead->GetOwner() || Twinned.Contains(Wheel) || !AreTwins(Lead->GetStaticMesh(), Wheel->GetStaticMesh())) continue;
				Twinned.Add(Wheel, Wheel->GetStaticMesh());
				Wheel->SetStaticMesh(Lead->GetStaticMesh());
			}
		}
	}

	/** Changes the wanted parts that still need it, and puts back the ones that are no longer wanted. */
	static void Match(FKept& Kept, const TSet<UPrimitiveComponent*>& Wanted, TFunctionRef<bool(const UPrimitiveComponent&)> Needs, TFunctionRef<void(UPrimitiveComponent&, bool)> Change)
	{
		for (FKept::TIterator It = Kept.CreateIterator(); It; ++It)
		{
			UPrimitiveComponent* Part = It->Get();
			if (Part && Wanted.Contains(Part)) continue;
			if (Part) Change(*Part, false);
			It.RemoveCurrent();
		}
		for (UPrimitiveComponent* Part : Wanted)
		{
			if (Kept.Contains(Part) || !Needs(*Part)) continue;
			Change(*Part, true);
			Kept.Add(Part);
		}
	}

	static void Sync(UWorld* World)
	{
		FRaceParts Parts;
		Gather(World, Parts);

		TSet<UPrimitiveComponent*> Hide, NoShadow;
		for (int32 Thing = 0; Thing < ThingCount; ++Thing) if (bGone[Thing]) Hide.Append(Parts.Of[Thing]);
		if (bNoWheelShadows) NoShadow.Append(Parts.Of[Wheels]);
		if (bNoBoxShadows) NoShadow.Append(Parts.Of[Boxes]);

		// The race hides its own things with SetVisibility, so this doesn't get in its way.
		Match(Hidden, Hide, [](const UPrimitiveComponent& Part) { return !Part.bHiddenInGame; }, [](UPrimitiveComponent& Part, bool bOn) { Part.SetHiddenInGame(bOn); });
		Match(Shadowless, NoShadow, [](const UPrimitiveComponent& Part) { return Part.CastShadow != 0; }, [](UPrimitiveComponent& Part, bool bOn) { Part.SetCastShadow(!bOn); });

		SyncTwins(Parts.Of[Wheels]);

		// Spectators with lighter versions (Tools/lighten_people.py) only use them when asked. Otherwise they stay at full detail, as before.
		for (UPrimitiveComponent* Part : Parts.Of[People])
		{
			UStaticMeshComponent* Group = CastChecked<UStaticMeshComponent>(Part);
			const int32 Forced = Group->GetStaticMesh()->GetNumLODs() > 1 && !bLightPeople ? 1 : 0;
			if (Group->ForcedLodModel != Forced) Group->SetForcedLodModel(Forced);
		}
	}

	static void Tick(UWorld* World, ELevelTick, float Dt)
	{
		static TWeakObjectPtr<UWorld> Last;
		static bool bRace = false;
		static float Wait = 0.f;
		if (!World || !World->IsGameWorld()) return;
		if (Last != World)
		{
			Last = World;
			bRace = IsRace(World);
			bChanged = true;
		}
		if (!bRace) return;
		// Once a second is enough to catch rivals and things that came later.
		Wait -= Dt;
		if (!bChanged && Wait > 0.f) return;
		bChanged = false;
		Wait = 1.f;
		Sync(World);
	}

	static void Add(const TCHAR* Category, FName Key, const TCHAR* Title, const TCHAR* Off, const TCHAR* On, bool* Flag)
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = Key; Sw.Category = Category; Sw.Title = Title;
		Sw.bPrice = Flag >= bGone && Flag < bGone + ThingCount;
		Sw.Choices = { { Off, 0.f }, { On, 1.f } };
		Sw.Apply = [Flag](float Val) { *Flag = Val > 0.5f; bChanged = true; };
	}

	static void AddSwitches()
	{
		const TCHAR* Prices = TEXT("RacePrices");
		const TCHAR* There = TEXT("There");
		const TCHAR* Gone = TEXT("Hidden");
		Add(Prices, "RaceNoPeople", TEXT("Race price: spectators and their boards"), There, Gone, &bGone[People]);
		Add(Prices, "RaceNoLoose", TEXT("Race price: cones and tires"), There, Gone, &bGone[Loose]);
		Add(Prices, "RaceNoWheels", TEXT("Race price: rivals' wheels and propellers"), There, Gone, &bGone[Wheels]);
		Add(Prices, "RaceNoRiders", TEXT("Race price: rivals' riders"), There, Gone, &bGone[Riders]);
		Add(Prices, "RaceNoBodies", TEXT("Race price: rivals' bodies"), There, Gone, &bGone[Bodies]);
		Add(Prices, "RaceNoBoxes", TEXT("Race price: item boxes"), There, Gone, &bGone[Boxes]);
		Add(Prices, "RaceNoPlants", TEXT("Race price: plants"), There, Gone, &bGone[Plants]);
		Add(Prices, "RaceNoCopies", TEXT("Race price: everything else that stands there as copies"), There, Gone, &bGone[Copies]);

		const TCHAR* Ways = TEXT("RaceSpeed");
		const TCHAR* Before = TEXT("As before");
		Add(Ways, "RaceWheelShadows", TEXT("Race: rivals' wheels and propellers cast no shadow"), Before, TEXT("On"), &bNoWheelShadows);
		Add(Ways, "RaceBoxShadows", TEXT("Race: item boxes cast no shadow"), Before, TEXT("On"), &bNoBoxShadows);
		Add(Ways, "RaceTwinWheels", TEXT("Race: a rival's two left wheels share one model, and its two right ones"), Before, TEXT("On"), &bTwinWheels);
		Add(Ways, "RaceLightPeople", TEXT("Race: far spectators in their lighter versions"), Before, TEXT("On"), &bLightPeople);

		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	}

	// After the engine is up and before the first map starts, so that -SpeedOff= and -SpeedCompare= find them.
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&AddSwitches); });

	static FSpeedSwitch* Find(FName Key)
	{
		return FSpeedSwitches::All().FindByPredicate([Key](const FSpeedSwitch& Sw) { return Sw.Key == Key; });
	}

	/** The same switch as on "What costs speed", which saves it. This line only shows it where a race is. */
	static void Line(FTunePage& P, const TCHAR* Title, FName Key)
	{
		P.Choice(Title, FName(),
			[Key]
			{
				TArray<FString> Out;
				if (const FSpeedSwitch* Sw = Find(Key)) for (const FSpeedSwitch::FChoice& Ch : Sw->Choices) Out.Add(Ch.Text);
				return Out;
			},
			[Key] { const FSpeedSwitch* Sw = Find(Key); return Sw ? Sw->Now : 0; },
			[Key](int32 Choice) { if (FSpeedSwitch* Sw = Find(Key)) FSpeedSwitches::Set(*Sw, Choice); }).Starts(0).EveryCar();
	}

	// wb.RaceSpeed RaceWheelShadows 1 sets a switch from the console or from -ExecCmds=, for tests without the F1 menu.
	static FAutoConsoleCommand Command(TEXT("wb.RaceSpeed"), TEXT("wb.RaceSpeed <switch> <choice>: sets one of the race's speed switches, for example RaceWheelShadows 1"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Words)
		{
			FSpeedSwitch* Sw = Words.Num() == 2 ? Find(FName(*Words[0])) : nullptr;
			if (Sw && Sw->Choices.IsValidIndex(FCString::Atoi(*Words[1]))) FSpeedSwitches::Set(*Sw, FCString::Atoi(*Words[1]));
			else UE_LOG(LogTemp, Warning, TEXT("wb.RaceSpeed needs a switch and a choice, for example: wb.RaceSpeed RaceWheelShadows 1"));
		}));

	static FString Counted;

	static FTunePageMaker Page(TEXT("Race speed"), 40, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Action(TEXT("Count what this race holds"), [Me] { Counted = FPaths::GetCleanFilename(Census::Write(Me->World())); },
			[] { return Counted.IsEmpty() ? FString(TEXT("Enter, then see Saved/Census")) : Counted; });
		Line(P, TEXT("Rivals' wheels and propellers cast no shadow"), "RaceWheelShadows");
		Line(P, TEXT("Item boxes cast no shadow"), "RaceBoxShadows");
		Line(P, TEXT("A rival's wheels share their models"), "RaceTwinWheels");
		Line(P, TEXT("Far spectators in their lighter versions"), "RaceLightPeople");
		Line(P, TEXT("Load the seagull and the items before the start"), "RaceLoadFirst");
		P.Action(TEXT("Files this race stopped and waited for (Enter writes their names to the log)"), [Me] { RaceArt::TellWaited(Me->World()); }, [Me] { return RaceArt::Waited(Me->World()); });
		P.Action(TEXT("The start signal waited for what was still arriving"), [] {}, [Me] { return RaceArt::WaitedAtStart(Me->World()); });
		Line(P, TEXT("Leave out the tower finale's models and pictures (from the next race)"), "RaceOwnArt");
		Line(P, TEXT("Clear memory at the start and after the finish, not while driving"), "RaceClearMemory");
		P.Action(TEXT("Memory was last cleared"), [] {}, [Me] { return RaceMemory::Told(Me->World()); });
		P.Action(TEXT("Long pictures on this level, each in the log with its reason (Enter turns the watch on or off)"), [] { LongPictures::Turn(); }, [] { return LongPictures::Told(); });
		Line(P, TEXT("Price: hide spectators"), "RaceNoPeople");
		Line(P, TEXT("Price: hide cones and tires"), "RaceNoLoose");
		Line(P, TEXT("Price: hide rivals' wheels and propellers"), "RaceNoWheels");
		Line(P, TEXT("Price: hide rivals' riders"), "RaceNoRiders");
		Line(P, TEXT("Price: hide rivals' bodies"), "RaceNoBodies");
		Line(P, TEXT("Price: hide item boxes"), "RaceNoBoxes");
		Line(P, TEXT("Price: hide plants"), "RaceNoPlants");
		Line(P, TEXT("Price: hide everything else that stands there as copies"), "RaceNoCopies");
	}, [](UWorld* World) { return IsRace(World); });
}
