#include "Arsenal.h"
#include "LensRoom.h"
#include "FrameBlackBox.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "GlareAct.h"
#include "WhistlerAct.h"
#include "ShoreKit.h"
#include "Handbag.h"
#include "BuggyPawn.h"
#include "CarEffects.h"
#include "WeaponAlienAbduction.h"
#include "WeaponKraken.h"
#include "WeaponClear.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"
#include "WeaponStormGrid.h"
#include "WeaponTells.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "FirstLook.h"
#include "FxField.h"
#include "LootScreen.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SignKit.h"
#include "ViewCull.h"
#include "WeaponTrick.h"

namespace
{
	/** How a weapon's part on the car moves: what it does all the time, and what it does with every shot. */
	struct FPartMotion { FName Idle; FName Fire; float Rate = 1.f; };
	const TMap<FName, FPartMotion>& PartMotions()
	{
		static const TMap<FName, FPartMotion> Map = {
			{ "BeachBall", { NAME_None, "Pump", 1.4f } }, { "BoomerangSurfboard", { NAME_None, "Catcher_Throw", 1.3f } },
			{ "TornadoDrift", { "Washer_Idle", "Washer_Spin", 1.f } }, { "BubbleBlower", { "Tuba_Idle", "Tuba_Blow", 1.7f } },
			{ "MeteorLanding", { "Rex_Wave", "Rex_Brace", 1.f } }, { "FireTrail", { "Sauce_Idle", "Sauce_Slap", 1.f } },
			{ "LoudSpeakers", { "Speakers_Rest", "Speakers_Beat", 1.f } },
			{ "DiscoBall", { "Dillo_Groove", "Dillo_Tuck", 1.f } }, { "HarpoonChain", { "Kennel_Wait", "Kennel_Fire", 1.6f } },
			{ "GiantOctopus", { "Octopus_Read", "Octopus_Swat", 1.25f } }, { "Pinball", { NAME_None, "Machine_Fire", 1.1f } }, { "Tsunami", { NAME_None, "Flippers_Wave", 1.f } },
		};
		return Map;
	}
	/** At most this many of each on screen, from data/README.md. */
	const TMap<FName, int32>& MostSeen()
	{
		static const TMap<FName, int32> Map = { { "PersonalWave", 6 }, { "BeachBall", 12 }, { "CoconutMortar", 8 }, { "RubberDuckArmy", 11 }, { "BoomerangSurfboard", 12 }, { "WhaleDrop", 3 }, { "TornadoDrift", 6 },
			{ "BubbleBlower", 20 }, { "MeteorLanding", 6 }, { "LoudSpeakers", 3 }, { "HarpoonChain", 8 }, { "Pinball", 8 }, { "Tsunami", 3 } };
		return Map;
	}
}

AArsenal::AArsenal() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }

void AArsenal::EndPlay(const EEndPlayReason::Type Reason)
{
	FWeaponTells::Clear();
	Super::EndPlay(Reason);
}

void AArsenal::Setup(ARoundGame* InRound)
{
	Round = InRound;
	Crowd = Round->Crowd();
	Dice.Initialize(int32(uint32(Round->Seed()) * 31u + 7u));
	Props.Setup(this);
	Props.SetShadows(WeaponShadowMode == 0);
	if (WeaponShadowMode == 1 && Props.Has("Burp_Shadow")) Props.Need("Burp_Shadow");
	LoadPlaces();
	// Tests compare the weapons' new habits with the old ones.
	if (FParse::Param(FCommandLine::Get(), TEXT("OldHabits"))) { bTastes = bBowling = bDucksHitBack = false; BallGrowth = 0.f; }
	if (Round->Car()) Round->Car()->OnCarChanged.AddWeakLambda(this, [this] { LoadPlaces(); PlaceParts(); });
	// The pictures on the loot signs, so the first chest opens without a hitch.
	for (const FName Table : { FName("weapons"), FName("effects"), FName("super_weapons") }) for (const FDataRow& R : FGameData::Get().Table(Table).Rows) if (Table == FName("effects") || R.Flag("Ready")) Sign::Picture(FLootScreen::Icon(FName(*R.Cells[0])));
}

void AArsenal::Start(FName Starting)
{
	if (Round) Dice.Initialize(int32(uint32(Round->Seed()) * 31u + 7u));
	Ripples.Reset(); Sharks.Reset(); Balls.Reset(); Bombs.Reset(); Ducks.Reset(); Boards.Reset(); Storms.Reset(); Bubbles.Reset(); Fires.Reset(); Pancakes.Reset(); Tides.Reset(); Beats.Reset(); Dogs.Reset(); Arms.Reset();
	for (TPair<FName, float>& L : Loops) L.Value = 0.f; // silent instead of gone, or nobody would tell the hum to stop
	Decor.Reset(); Waiting.Reset(); Way.Reset(); BurnRest.Reset(); Chain.Reset(); Bowls.Reset(); Birds.Reset(); BallHits = 0; DucksRest = 0; Dealt.Reset(); Shots.Reset(); Hits.Reset(); Guns.Reset(); NextElsewhere.Reset();
	Replay.Clear();
	Party = FParty();
	DriftTime = 0; Landed = -100; BraceAt = -100; bBoostWas = bBraced = false; FirstLookIn = 2;
	// Releasing boost lays the unfinished strip. A retry must never finish the previous ride.
	FireHead.Length = Blaze = LastFireYaw = 0.f;
	LastFire = FireTip = FVector::ZeroVector;
	bFireGoesOn = bFireBackwards = false;
	for (const TPair<FName, TSharedPtr<FWeaponAct>>& X : Acts) X.Value->Clear();
	// What the merges tell the rest of the game outlives a change of map, and the clock starts at 0 again there. A weapon that isn't made yet can't take it back.
	FWeaponTells::Clear(); FTricks::Read();
	Extras();
	Load.Clock = Now();
	Load.Reset(Starting);
	Refresh();
}

void AArsenal::ForgetTower(int32 Index)
{
	for (const auto& Pair : Acts) Pair.Value->ForgetTower(Index);
}

void AArsenal::Refresh()
{
	// Picking up the trail with boost held starts at the wheels, even if another weapon was just swapped out.
	if (!Load.WeaponLevel("FireTrail")) { bBoostWas = bFireGoesOn = false; FireHead.Length = 0.f; }
	Replay.bEquipped = Load.WeaponLevel("GhostCars") > 0 && Load.Weapons.Num() > 1;
	if (!Replay.bEquipped) Replay.Clear();
	for (auto It = Guns.CreateIterator(); It; ++It) if (!Load.WeaponLevel(It.Key())) It.RemoveCurrent();
	for (const FCarried& C : Load.Weapons) if (!Guns.Contains(C.Name)) { FGun& G = Guns.Add(C.Name); G.Next = Now() + 0.6; G.BornWave = Round->Wave(); Preload(C.Name); }
	PlaceParts();
	FirstLookIn = 2;
	if (ABuggyPawn* Car = Round->Car()) { Car->SetSize(Load.Power.CarSize); RefreshBoost(); }
}

void AArsenal::RefreshBoost()
{
	// The meter stores fractions of a full tank. Keep driver and loot bonuses proportional.
	ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	const float More = 1.f + Load.Power.BoostRefill, Seconds = RoundDriveRefill();
	Car->SetBoostTank(Load.Power.BoostSeconds, RoundBoostGain() * More - 1.f);
	Car->SetEasyBoost(Seconds > 0.f ? More / Seconds : 0.f, RoundJumpRefill() * More);
}

void AArsenal::Welcome(FName Weapon)
{
	Refresh();
	if (FGun* G = Guns.Find(Weapon)) { G->Born = Now(); G->Next = Now() + 0.7; }
	if (Round->Car()) Round->Fx()->Confetti(PartPlace(Weapon).GetLocation(), 16);
}

/** A weapon has just learned its trick. The game goes on: a jingle, a purple ring around the car, and its name beside the slots. */
void AArsenal::ShowTricks()
{
	if (Load.News.IsEmpty()) return;
	const TArray<FName> Mine = MoveTemp(Load.News);
	Load.News.Reset();
	const FLinearColor Violet(0.4f, 0.11f, 0.89f);
	for (const FName N : Mine)
	{
		Preload(N);
		if (FWeaponAct* X = Act(N)) X->Evolve(); else if (FLateAct* L = Late(N)) L->Evolve();
		Round->Fx()->Confetti(PartPlace(N).GetLocation(), 30);
		Round->News.Evolved = Now(); Round->News.EvolvedWhat = N;
		FFrameBlackBox::NoteEvent(EBlackBoxEvent::Evolution);
	}
	Round->Fx()->Ring(CarAt(), 800.f, Violet, 0.7f);
	Round->Fx()->Burst(CarAt() + FVector(0, 0, 120), 18, 1.f, Violet, FLinearColor(1.f, 0.72f, 0.1f), 1.5f);
	Round->Noise2D("evolve");
}

FCarEffects& AArsenal::Extras()
{
	if (!Extra)
	{
		// It moves, draws and is cleared together with the weapons in their own files.
		Extra = MakeShared<FCarEffects>();
		Extra->Arms = this; Extra->Weapon = "CarEffects";
		Acts.Add(Extra->Weapon, Extra);
		for (const FName N : Extra->Pieces()) Props.Need(N);
	}
	return *Extra;
}

FWeaponAct* AArsenal::Act(FName Weapon)
{
	if (const TSharedPtr<FWeaponAct>* Has = Acts.Find(Weapon)) return Has->Get();
	const FWeaponActMaker* M = FWeaponActMaker::Find(Weapon);
	if (!M) return nullptr;
	TSharedPtr<FWeaponAct> New = MakeShareable(M->Make());
	New->Arms = this; New->Weapon = Weapon;
	return Acts.Add(Weapon, New).Get();
}

FLateAct* AArsenal::Late(FName Weapon)
{
	return FTricks::bTry || Load.IsEvolved(Weapon) ? static_cast<FLateAct*>(Act(FTricks::Late(Weapon))) : nullptr;
}

void AArsenal::Preload(FName Weapon)
{
	static const TMap<FName, TArray<FName>> Models = {
		{ "PersonalWave", { "WaveTap_L", "WaveTap_R" } }, { "SharkPack", { "Shark", "Shark_Ripple" } }, { "BeachBall", { "BeachBall" } }, { "CoconutMortar", { "MortarTop", "Coconut_Bomb", "Coconut_Target", "Coconut_Halves" } }, { "RubberDuckArmy", { "Duck" } },
		{ "BoomerangSurfboard", { "Boomerang" } }, { "TornadoDrift", { "Tornado" } }, { "BubbleBlower", { "Bubble" } }, { "MeteorLanding", { "Meteor", "Footprint" } }, { "FireTrail", { "Trail_Orange", "Trail_Blue", "Flame_Orange", "Flame_Blue" } },
		{ "LoudSpeakers", { "BeatRing" } }, { "DiscoBall", { "DiscoBall", "Disco_Lights" } }, { "HarpoonChain", { "HarpoonDog", "Chain_Meter" } }, { "GiantOctopus", { "OctoArm", "Squashed" } }, { "InflatableFlamingo", { "Flamingo", "Chain_Meter" } },
		{ "GiantMode", { "Squashed" } }, { "Pinball", { "Boing", "Bonk" } }, { "Tsunami", { "FloWave" } } };
	if (const TArray<FName>* List = Models.Find(Weapon)) for (const FName N : *List) Props.Need(N);
	for (const FName Name : { Weapon, FTricks::Late(Weapon) }) if (FWeaponAct* X = Act(Name)) { X->Prewarm(); for (const FName N : X->Pieces()) Props.Need(N); }
	if (const FPartLook* L = FindLook(Weapon)) Props.Need(L->Part);
}

// ---------------------------------------------------------------- the parts on the car

void AArsenal::LoadPlaces()
{
	Looks.Reset();
	LookIndex.Reset();
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/weapon_places.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return;
	// The list names weapons the way people read them, so match on that.
	TMap<FString, FName> Names;
	for (const FDataRow& R : FGameData::Get().Table("weapons").Rows) Names.Add(R.Text("DisplayName"), FName(*R.Cells[0]));
	const auto Read = [](const FJsonObject& From, FPartLook& Look)
	{
		Look.Places.Reset();
		for (const TSharedPtr<FJsonValue>& V : From.GetArrayField(TEXT("places")))
		{
			const TSharedPtr<FJsonObject>& S = V->AsObject();
			const TArray<TSharedPtr<FJsonValue>>& At = S->GetArrayField(TEXT("at"));
			FPlace& Place = Look.Places.AddDefaulted_GetRef();
			// Blender's axes: Y is mirrored, metres become centimetres.
			Place.At = FVector(At[0]->AsNumber(), -At[1]->AsNumber(), At[2]->AsNumber()) * 100.;
			Place.Turn = -S->GetNumberField(TEXT("turn_z"));
			Place.Where = S->GetStringField(TEXT("name"));
			const TCHAR* BracketSuffix = Place.Where.Contains(TEXT("edge of the roof")) ? TEXT("_RoofArms") : Place.Where.Contains(TEXT("Front bumper")) ? TEXT("_BumperArms") : Place.Where.Contains(TEXT("Rear bumper")) || Place.Where.Contains(TEXT("running board")) ? TEXT("_HitchArms") : nullptr;
			Place.Bracket = BracketSuffix ? FName(*(Look.Part.ToString() + BracketSuffix)) : NAME_None;
			for (const TSharedPtr<FJsonValue>& B : S->GetArrayField(TEXT("blocked_by"))) Place.Blocked.Add(B->AsString());
			// Racks of the lawnmower and the bumper car that it stands on.
			const TArray<TSharedPtr<FJsonValue>>* Needs = nullptr;
			if (S->TryGetArrayField(TEXT("needs"), Needs)) for (const TSharedPtr<FJsonValue>& N : *Needs) Place.Needs.Add(N->AsString());
		}
	};
	for (const auto& P : Root->GetObjectField(TEXT("parts"))->Values)
	{
		const TSharedPtr<FJsonObject>& J = P.Value->AsObject();
		const FName* Weapon = Names.Find(J->GetStringField(TEXT("weapon")));
		if (!Weapon) continue;
		FPartLook& Look = Looks.AddDefaulted_GetRef();
		LookIndex.Add(*Weapon, Looks.Num() - 1);
		Look.Weapon = *Weapon; Look.Part = FName(*P.Key);
		Read(*J, Look);
	}
	// That list is for the buggy. A finished car brings a list of its own, just like it.
	const FCarModel* Car = Round->Car() ? &Round->Car()->Model() : nullptr;
	if (!Car || Car->Name == "Buggy") return;
	Root.Reset(); Text.Reset();
	const TSharedPtr<FJsonObject>* Parts = nullptr;
	if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/cars/%s_places.json"), *Car->Name.ToString()))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root && Root->TryGetObjectField(TEXT("parts"), Parts))
	{
		for (FPartLook& Look : Looks)
		{
			const TSharedPtr<FJsonObject>* Mine = nullptr;
			if ((*Parts)->TryGetObjectField(Look.Part.ToString(), Mine)) Read(**Mine, Look);
			else UE_LOG(LogTemp, Warning, TEXT("Weapons: no place for %s on %s"), *Look.Part.ToString(), *Car->Name.ToString());
			// The motorcycle's racks aren't in the game, and without them everything on them hung in the air. So it stands on the bike itself: on the tail, on the two fat pipes, at the frame.
			if (!Car->bBike || FPackageName::DoesPackageExist(FString(Car->Folder) + TEXT("Rack_Tail"))) continue;
			static const TMap<FString, FVector> OnBike = { { TEXT("Rack_Tail"), FVector(0, 1.20, 1.27) }, { TEXT("Rack_Low"), FVector(0, 1.45, 0.98) }, { TEXT("Rack_Shelf"), FVector(0, 1.20, 1.80) }, { TEXT("Rack_Side_L"), FVector(.50, .50, .90) }, { TEXT("Rack_Side_R"), FVector(-.50, .50, .90) },
				{ TEXT("Rack_Rear_L"), FVector(.50, .86, 1.0) }, { TEXT("Rack_Rear_R"), FVector(-.50, .86, 1.0) }, { TEXT("Rack_Front_L"), FVector(.42, -.45, .55) }, { TEXT("Rack_Front_R"), FVector(-.42, -.45, .55) } };
			for (FPlace& P : Look.Places)
			{
				const FVector* On = P.Needs.Num() ? OnBike.Find(P.Needs.Last()) : nullptr;
				if (On) P.At = FVector(On->X, -On->Y, On->Z) * 100.;
				// The list has the ants 18 cm in front of the lamps, in the air. They stand on the two hoods: art/motorcycle/source/panels.py has those 16.1 cm from the middle.
				if (Look.Part == "Ant_L") P.At = FVector(16., 100., 122.);
				P.Needs.Reset();
			}
		}
		return;
	}
	// The others have one place for every part, named Spot_ in their model.
	const TSharedPtr<FJsonObject>* Spots = nullptr;
	Root.Reset(); Text.Reset();
	if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / FString::Printf(TEXT("Data/cars/%s.json"), *Car->Name.ToString()))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root) Root->TryGetObjectField(TEXT("spots"), Spots);
	for (FPartLook& Look : Looks)
	{
		const TSharedPtr<FJsonObject>* Spot = nullptr;
		const FString Name = TEXT("Spot_") + (Look.Part == "WaveTaps" ? FString(TEXT("WaveTap_L")) : Look.Part.ToString());
		if (!Spots || !(*Spots)->TryGetObjectField(Name, Spot))
		{
			// No place yet: where it would be on the buggy, moved along with the seat.
			for (FPlace& P : Look.Places) P.At = P.At * Car->PartsAt + FVector(0, Car->Seat.X, Car->Seat.Z);
			continue;
		}
		const TArray<TSharedPtr<FJsonValue>>& At = (*Spot)->GetArrayField(TEXT("at"));
		FPlace Only;
		Only.At = FVector(At[0]->AsNumber(), -At[1]->AsNumber(), At[2]->AsNumber()) * 100.;
		Only.Turn = -FMath::RadiansToDegrees((*Spot)->GetNumberField(TEXT("turn")));
		Look.Places = { Only };
	}
}

void AArsenal::PlaceParts()
{
	// Each part takes its first free place. If one finds none, the others move: try all combinations, earliest places first.
	TArray<const FPartLook*> List;
	for (const FCarried& C : Load.Weapons) if (const FPartLook* L = Looks.FindByPredicate([&](const FPartLook& X) { return X.Weapon == C.Name; })) List.Add(L);
	TArray<int32> Got;
	const auto Label = [&](int32 i) { return FString::Printf(TEXT("%s %d"), *List[i]->Part.ToString(), Got[i] + 1); };
	const TFunction<bool()> Solve = [&]() -> bool
	{
		const int32 k = Got.Num();
		if (k == List.Num()) return true;
		const int32 First = TryTaps > 0 && List[k]->Part == "WaveTaps" && List[k]->Places.IsValidIndex(TryTaps - 1) ? TryTaps - 1 : 0;
		for (int32 j = 0; j < List[k]->Places.Num(); ++j)
		{
			// Try the requested pair first, then all others as usual. A blocked place still loses.
			const int32 p = j == 0 ? First : j <= First ? j - 1 : j;
			bool bFree = true;
			for (int32 i = 0; i < k && bFree; ++i) bFree = !List[k]->Places[p].Blocked.Contains(Label(i));
			if (!bFree) continue;
			Got.Add(p);
			if (Solve()) return true;
			Got.SetNum(k);
		}
		return false;
	};
	if (!Solve()) { Got.Reset(); Got.Init(0, List.Num()); }
	for (int32 i = 0; i < List.Num(); ++i) if (FGun* G = Guns.Find(List[i]->Weapon)) G->Place = Got[i];
	TArray<FString> Racks;
	for (int32 i = 0; i < List.Num(); ++i) if (List[i]->Places.IsValidIndex(Got[i])) for (const FString& N : List[i]->Places[Got[i]].Needs) Racks.AddUnique(N);
	if (Round->Car()) Round->Car()->ShowRacks(Racks);
}

TArray<FString> AArsenal::PartLabels() const
{
	TArray<FString> Out;
	for (const FCarried& C : Load.Weapons)
	{
		const FPartLook* L = FindLook(C.Name);
		if (const FGun* G = L ? Guns.Find(C.Name) : nullptr) Out.Add(FString::Printf(TEXT("%s %d"), *L->Part.ToString(), G->Place + 1));
	}
	return Out;
}

FTransform AArsenal::PartPlace(FName Weapon, bool bRight) const
{
	if (Elsewhere) return FTransform(FPropArt::Facing(Elsewhere->Rotator().Yaw), Elsewhere->GetLocation());
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return FTransform::Identity;
	const FTransform Body = Car->GetBody()->GetComponentTransform();
	const FPartLook* L = FindLook(Weapon);
	const FGun* G = Guns.Find(Weapon);
	if (!L || L->Places.IsEmpty()) return FTransform(FVector(0, 0, 150)) * Body;
	const FPlace& P = L->Places[FMath::Clamp(G ? G->Place : 0, 0, L->Places.Num() - 1)];
	return P.On(Car->Model().bBike && Weapon == "LaserHeadlights" ? Car->HeadlightBody() : Body, bRight);
}

FVector AArsenal::PartPoint(FName Weapon, FName Spot, const FVector& Or) const
{
	const FPartLook* L = FindLook(Weapon);
	const FVector In = L && !Spot.IsNone() ? Props.Spot(L->Part, Spot).GetLocation() : FVector::ZeroVector;
	return PartPlace(Weapon).TransformPosition(In.IsNearlyZero() ? Or : In);
}

void AArsenal::DrawParts(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AArsenal_DrawParts);
	if (bHideParts || !Round->Car()) return;
	const double T = Now();
	const ABuggyPawn* Car = Round->Car();
	const FTransform CarBody = Car->GetBody()->GetComponentTransform();
	const float BasePartSize = Car->Model().PartSize;
	const TMap<FName, FPartMotion>& MotionMap = PartMotions();
	for (const FCarried& C : Load.Weapons)
	{
		FGun* G = Guns.Find(C.Name);
		const FPartLook* L = FindLook(C.Name);
		if (!G || !L || L->Places.IsEmpty()) continue;
		if (const FLateAct* X = Late(C.Name); X && X->OwnPart()) continue; // the evolution draws it
		const FPartMotion* M = MotionMap.Find(C.Name);
		FPartMotion Own;
		if (const FWeaponAct* X = Act(C.Name))
		{
			const FWeaponAct::FPartClips Clips = X->Part();
			Own = { Clips.Idle && *Clips.Idle ? FName(Clips.Idle) : NAME_None, Clips.Fire && *Clips.Fire ? FName(Clips.Fire) : NAME_None, Clips.Rate };
			M = &Own;
		}
		// Pops up out of nothing when it is new, and jumps a little with every shot.
		const float Age = float(T - G->Born), Shot = float(T - G->Fired);
		float Grow = 1.f;
		if (Age >= 0.f && Age < 0.45f) { const float U = Age / 0.45f - 1.f; Grow = FMath::Max(1.f + 2.9f * U * U * U + 1.9f * U * U, 0.02f); }
		const FName Fire = M ? M->Fire : NAME_None, Idle = M ? M->Idle : NAME_None;
		if (Fire.IsNone() && Shot >= 0.f) Grow *= 1.f + 0.16f * FMath::Exp(-Shot * 9.f) * FMath::Cos(Shot * 30.f);
		Grow *= BasePartSize * FMath::Lerp(0.7f, 1.f, FMath::Min(LookOf(C.Name), 1.f)); // the part on the car grows along
		if (L->Part == "WaveTaps")
		{
			for (int32 Side = 0; Side < 2; ++Side)
			{
				FTransform Tap = PartPlace(C.Name, Side != 0);
				Tap.SetScale3D(Tap.GetScale3D() * Grow);
				Props.Put(Side ? FName("WaveTap_R") : FName("WaveTap_L"), Tap, NAME_None, 0.f, &G->Memo[Side]);
			}
			continue;
		}
		const FPlace& Place = L->Places[FMath::Clamp(G->Place, 0, L->Places.Num() - 1)];
		FTransform At = Elsewhere ? FTransform(FPropArt::Facing(Elsewhere->Rotator().Yaw), Elsewhere->GetLocation()) : Place.On(CarBody, false);
		At.SetScale3D(At.GetScale3D() * Grow);

		float Rate = M ? M->Rate : 1.f;
		const float Long = Fire.IsNone() ? 1.f : Props.Seconds(L->Part, Fire);
		bool bFire = !Fire.IsNone() && Shot * Rate < Long;
		float Time = Shot * Rate;
		if (C.Name == "LoudSpeakers") { Rate = Long / FMath::Max(G->Every, 0.2f); Time = Shot * Rate; bFire = Shot < G->Every * 1.1f; }
		else if (C.Name == "TornadoDrift") { bFire = DriftTime > 0.3f || Storms.Num() > 0; Time = ArtClock; }
		else if (C.Name == "FireTrail") { bFire = Car->GetState().bBoosting; Time = FMath::Fmod((float)(T - G->Fired), Long); }
		else if (C.Name == "MeteorLanding") { Time = float(T - BraceAt); bFire = Time < Long; }
		else if (C.Name == "DiscoBall" && Party.bOn) { bFire = true; Time = Party.T; }
		const FName Clip = bFire ? Fire : Idle;
		if (!bFire) Time = ArtClock;

		if (C.Name == "CoconutMortar")
		{
			// The barrel turns towards the last coconut.
			Props.Put("Mortar", At, NAME_None, 0.f, &G->Memo[0]);
			float Yaw = 0.f;
			if (Bombs.Num()) { const FVector D = At.InverseTransformPosition(Bombs.Last().To); Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - 90.f; }
			const FTransform Top = FTransform(FRotator(0, Yaw, 0), FVector(0, 0, 10)) * At;
			if (FLateAct* X = Late(C.Name)) X->DrawOn(Top, Shot);
			Props.Put("MortarTop", Top, "Mortar_Fire", Shot * 1.2f, &G->Memo[1]);
			continue;
		}
		Props.Put(L->Part, At, Clip, Time, &G->Memo[0]);
		// Some places need their own bracket.
		if (!Place.Bracket.IsNone()) Props.Put(Place.Bracket, At, NAME_None, 0.f, &G->Memo[1]);
	}
}

// ---------------------------------------------------------------- shared by all weapons

double AArsenal::Now() const { return Crowd ? Crowd->Clock() : 0.0; }
FVector AArsenal::CarAt() const { return Elsewhere ? Elsewhere->GetLocation() : Round->Car() ? Round->Car()->GetActorLocation() : FVector::ZeroVector; }
FVector2f AArsenal::CarFlat() const { const FVector C = CarAt(); return FVector2f(C.X, C.Y); }
void AArsenal::SampleLevelQuad(const FVector2f& At, float FromZ, float& OutH00, float& OutH10, float& OutH01, float& OutH11, float& OutFx, float& OutFy) const
{
	// Traced once per metre and per floor of about a house's height, then remembered in 64x64 m blocks.
	const int32 Level = FMath::FloorToInt(FromZ / 400.f);
	const float GridX = At.X / 100.f, GridY = At.Y / 100.f;
	const int32 CellI = FMath::FloorToInt(GridX), CellJ = FMath::FloorToInt(GridY);
	OutFx = GridX - CellI;
	OutFy = GridY - CellJ;
	FGroundHeights* LevelHeightsPtr = Level == LastFloorLevel ? LastFloorPtr : nullptr;
	if (!LevelHeightsPtr)
	{
		LevelHeightsPtr = &Floors.FindOrAdd(Level);
		LastFloorLevel = Level;
		LastFloorPtr = LevelHeightsPtr;
	}
	FGroundHeights& LevelHeights = *LevelHeightsPtr;
	if (LevelHeights.FindQuad(CellI, CellJ, OutH00, OutH10, OutH01, OutH11))
	{
		return;
	}
	const float Top = (Level + 1) * 400.f + 120.f;
	struct FFillCell { int32 CX, CY, MinL; float Mid; };
	FFillCell Fill[4];
	int32 NumFill = 0;
	const auto Cell = [&](int32 CX, int32 CY) -> float
	{
		if (const float* FoundH = LevelHeights.Find(CX, CY)) return *FoundH;
		// Top depends only on Level (never on FromZ), so partial/all-miss cells are exact for any FromZ in this level.
		const FIntPoint Key(CX, CY);
		if (const FGroundHeights::FHoles* Old = LevelHeights.Holes.Find(Key))
		{
			float Seen[3];
			for (int32 r = 0; r < 3; ++r) Seen[r] = Old->bHit[r] ? Old->Found[r] : FromZ;
			return FMath::Max(FMath::Min(Seen[0], Seen[1]), FMath::Min(FMath::Max(Seen[0], Seen[1]), Seen[2]));
		}
		// The middle of three points off the grid, like for the surfers. The gaps between a bridge's planks can lie exactly on whole metres, and then the ground would be the river below.
		static const FVector2f Points[3] = { { 11.f, 7.f }, { 31.f, 23.f }, { -17.f, 37.f } };
		float Found[3];
		FGroundHeights::FHoles Holes;
		bool bAllHit = true;
		bool bAnyHit = false;
		float MaxHit = -1e30f;
		for (int32 RayIdx = 0; RayIdx < 3; ++RayIdx)
		{
			// Two equal heights settle the median. We still need the third hit
			// when it could change which lower levels get warmed below.
			if (RayIdx == 2 && bAllHit && Found[0] != 0.f && Found[0] == Found[1] &&
				(!bFloorCache || FMath::CeilToInt((MaxHit + 5.f - 120.f) / 400.f) - 1 >= Level))
			{
				Found[2] = Found[0];
				Holes.Found[2] = Found[0];
				Holes.bHit[2] = true;
				break;
			}
			FHitResult Hit;
			const FVector SamplePt(CX * 100. + Points[RayIdx].X, CY * 100. + Points[RayIdx].Y, 0.);
			const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(SamplePt.X, SamplePt.Y, Top), FVector(SamplePt.X, SamplePt.Y, -1200.), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(WeaponFloor), true));
			if (bHit)
			{
				const float HitZ = (float)Hit.ImpactPoint.Z;
				Found[RayIdx] = HitZ;
				Holes.Found[RayIdx] = HitZ;
				Holes.bHit[RayIdx] = true;
				bAnyHit = true;
				if (HitZ > MaxHit) MaxHit = HitZ;
			}
			else
			{
				Found[RayIdx] = FromZ;
				Holes.Found[RayIdx] = 0.f;
				Holes.bHit[RayIdx] = false;
				bAllHit = false;
			}
		}
		const float Mid = FMath::Max(FMath::Min(Found[0], Found[1]), FMath::Min(FMath::Max(Found[0], Found[1]), Found[2]));
		if (bAllHit)
		{
			LevelHeights.Add(CX, CY, Mid);
		}
		else
		{
			LevelHeights.Holes.Add(Key, Holes);
			// All 3 rays missed from Top to -1200: every lower level's segment is a subset and also misses all 3 rays.
			if (!bAnyHit && bFloorCache)
			{
				for (int32 LowerL = FMath::Max(Level - 6, -4); LowerL < Level; ++LowerL)
				{
					if (FGroundHeights* LowerPtr = Floors.Find(LowerL))
						if (!LowerPtr->Find(CX, CY) && !LowerPtr->Holes.Contains(Key)) LowerPtr->Holes.Add(Key, Holes);
				}
			}
		}
		// Every lower level whose Top lies strictly above MaxHit (by >=5 cm) traversed proven empty air on all 3 rays and must yield the exact same Mid.
		if (bFloorCache && bAllHit && MaxHit <= Top)
		{
			const int32 MinL = FMath::Max(FMath::CeilToInt((MaxHit + 5.f - 120.f) / 400.f) - 1, -4);
			if (MinL < Level && NumFill < 4) Fill[NumFill++] = { CX, CY, MinL, Mid };
		}
		return Mid;
	};
	OutH00 = Cell(CellI, CellJ);
	OutH10 = Cell(CellI + 1, CellJ);
	OutH01 = Cell(CellI, CellJ + 1);
	OutH11 = Cell(CellI + 1, CellJ + 1);
	if (NumFill > 0)
	{
		const int32 PrevBuckets = Floors.Num();
		for (int32 FillIdx = 0; FillIdx < NumFill; ++FillIdx)
		{
			const FFillCell& Entry = Fill[FillIdx];
			const int32 DenseMax = FMath::Min(Level - 1, Entry.MinL + 6);
			for (int32 LowerL = Entry.MinL; LowerL <= DenseMax; ++LowerL)
			{
				FGroundHeights& LowerHeights = Floors.FindOrAdd(LowerL);
				if (!LowerHeights.Find(Entry.CX, Entry.CY)) LowerHeights.Add(Entry.CX, Entry.CY, Entry.Mid);
			}
			for (int32 LowerL = DenseMax + 1; LowerL < Level; ++LowerL)
			{
				if (FGroundHeights* LowerPtr = Floors.Find(LowerL))
				{
					if (!LowerPtr->Find(Entry.CX, Entry.CY)) LowerPtr->Add(Entry.CX, Entry.CY, Entry.Mid);
				}
			}
		}
		if (Floors.Num() != PrevBuckets)
		{
			LastFloorPtr = nullptr;
			LastFloorLevel = MIN_int32;
		}
	}
}

float AArsenal::Floor(const FVector2f& At, float FromZ, bool bBed) const
{
	float H00, H10, H01, H11, FracX, FracY;
	SampleFloorQuad(At, FromZ, H00, H10, H01, H11, FracX, FracY);
	const float Bed = FMath::BiLerp(H00, H10, H01, H11, FracX, FracY);
	return bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
}

float AArsenal::FloorAndSlope(const FVector2f& At, float FromZ, FQuat& OutSlope, bool bBed) const
{
	float H00, H10, H01, H11, FracX, FracY;
	SampleFloorQuad(At, FromZ, H00, H10, H01, H11, FracX, FracY);
	const float Bed = FMath::BiLerp(H00, H10, H01, H11, FracX, FracY);
	const float Ground = bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
	if (!bBed)
	{
		H00 = FMath::Max(H00, AMovingWater::SwimZ);
		H10 = FMath::Max(H10, AMovingWater::SwimZ);
		H01 = FMath::Max(H01, AMovingWater::SwimZ);
		H11 = FMath::Max(H11, AMovingWater::SwimZ);
	}
	const float SlopeX = FMath::Lerp(H10 - H00, H11 - H01, FracY);
	const float SlopeY = FMath::Lerp(H01 - H00, H11 - H10, FracX);
	// Same cliff guard ratio as SlopeQuat (300 / 240 = 1.25 -> 125 cm per 100 cm cell).
	if (FMath::Abs(SlopeX) > 125.f || FMath::Abs(SlopeY) > 125.f)
	{
		OutSlope = FQuat::Identity;
	}
	else
	{
		const FVector Up = FVector(-SlopeX, -SlopeY, 100.f).GetSafeNormal();
		OutSlope = FQuat(-Up.Y, Up.X, 0.0, 1.0 + Up.Z).GetNormalized();
	}
	return Ground;
}

float AArsenal::VisualFloor(const FVector2f& At, float FromZ, bool bBed) const
{
	if (Crowd && Crowd->Grid.IsLoaded() && Crowd->Grid.IsInside(At))
	{
		const float GridZ = Crowd->Grid.HeightAt(At);
		if (GridZ >= FromZ - 300.f && GridZ <= FromZ + 1200.f)
			return bBed ? GridZ : FMath::Max(GridZ, AMovingWater::SwimZ);
	}
	// Check already-cached gameplay Floors without firing rays.
	const int32 Level = FMath::FloorToInt(FromZ / 400.f);
	const float GridX = At.X / 100.f, GridY = At.Y / 100.f;
	const int32 CellI = FMath::FloorToInt(GridX), CellJ = FMath::FloorToInt(GridY);
	const FGroundHeights* LevelHeightsPtr = Level == LastFloorLevel ? LastFloorPtr : Floors.Find(Level);
	float H00, H10, H01, H11;
	if (LevelHeightsPtr && LevelHeightsPtr->FindQuad(CellI, CellJ, H00, H10, H01, H11))
	{
		const float Above = FromZ + 150.f;
		if (H00 <= Above && H10 <= Above && H01 <= Above && H11 <= Above)
		{
			const float Bed = FMath::BiLerp(H00, H10, H01, H11, GridX - CellI, GridY - CellJ);
			return bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
		}
	}
	// Off-grid visual fallback (e.g. Tsunami rings over ocean/cliffs): 4 m single-ray cache, zero gameplay coupling.
	const FIntVector Key(FMath::FloorToInt(At.X / 400.f), FMath::FloorToInt(At.Y / 400.f), Level);
	const float* Cached = VisualOffGrid.Find(Key);
	float Bed;
	if (Cached)
	{
		Bed = *Cached < -1e19f ? FromZ : *Cached;
	}
	else
	{
		const float Top = (Level + 1) * 400.f + 120.f;
		const FVector Pt((Key.X + 0.5) * 400.0, (Key.Y + 0.5) * 400.0, 0.0);
		FHitResult Hit;
		const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(Pt.X, Pt.Y, Top), FVector(Pt.X, Pt.Y, -1200.),
			FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(WeaponFloor), true));
		const float Stored = bHit ? float(Hit.ImpactPoint.Z) : -1e20f;
		VisualOffGrid.Add(Key, Stored);
		Bed = bHit ? Stored : FromZ;
	}
	return bBed ? Bed : FMath::Max(Bed, AMovingWater::SwimZ);
}

float AArsenal::VisualFloorAndSlope(const FVector2f& At, float FromZ, FQuat& OutSlope, bool bBed) const
{
	if (Crowd && Crowd->Grid.IsLoaded() && Crowd->Grid.IsInside(At))
	{
		const FWalkGrid& G = Crowd->Grid;
		const float CenterZ = G.HeightAt(At);
		if (FMath::Abs(CenterZ - FromZ) <= 250.f)
		{
			const FVector2f PX0(At.X - 50.f, At.Y), PX1(At.X + 50.f, At.Y), PY0(At.X, At.Y - 50.f), PY1(At.X, At.Y + 50.f);
			if (G.IsInside(PX0) && G.IsInside(PX1) && G.IsInside(PY0) && G.IsInside(PY1))
			{
				const float Water = AMovingWater::SwimZ;
				const float Ground = bBed ? CenterZ : FMath::Max(CenterZ, Water);
				const float HX0 = bBed ? G.HeightAt(PX0) : FMath::Max(G.HeightAt(PX0), Water);
				const float HX1 = bBed ? G.HeightAt(PX1) : FMath::Max(G.HeightAt(PX1), Water);
				const float HY0 = bBed ? G.HeightAt(PY0) : FMath::Max(G.HeightAt(PY0), Water);
				const float HY1 = bBed ? G.HeightAt(PY1) : FMath::Max(G.HeightAt(PY1), Water);
				const float SlopeX = HX1 - HX0;
				const float SlopeY = HY1 - HY0;
				if (FMath::Abs(SlopeX) > 125.f || FMath::Abs(SlopeY) > 125.f)
				{
					OutSlope = FQuat::Identity;
				}
				else
				{
					const FVector Up = FVector(-SlopeX, -SlopeY, 100.f).GetSafeNormal();
					OutSlope = FQuat(-Up.Y, Up.X, 0.0, 1.0 + Up.Z).GetNormalized();
				}
				return Ground;
			}
		}
	}
	return FloorAndSlope(At, FromZ, OutSlope, bBed);
}

bool AArsenal::RestOnSlope(FTransform& Pose, const FVector& Foot, float MaxGap) const
{
	if (!bRestOnSlopes) return false;
	FQuat Tilt;
	const float FloorZ = VisualFloorAndSlope(FVector2f(Foot.X, Foot.Y), Foot.Z, Tilt);
	// Keep airborne and deliberately raised props where they are. Don't lean into walls.
	if (FMath::Abs(FloorZ - Foot.Z) > MaxGap || Tilt.GetUpVector().Z < .8) return false;
	Pose.SetLocation(FVector(Foot.X, Foot.Y, FloorZ) + Tilt.RotateVector(Pose.GetLocation() - Foot));
	Pose.SetRotation(Tilt * Pose.GetRotation());
	return true;
}

FQuat AArsenal::SlopeQuat(const FVector& At) const
{
	const FVector2f P(At.X, At.Y);
	constexpr float D = 120.f;
	const float X = VisualFloor(P + FVector2f(D, 0), At.Z) - VisualFloor(P - FVector2f(D, 0), At.Z);
	const float Y = VisualFloor(P + FVector2f(0, D), At.Z) - VisualFloor(P - FVector2f(0, D), At.Z);
	// Beside a wall the difference is huge. Things then lie flat instead of standing up.
	if (FMath::Abs(X) > 300.f || FMath::Abs(Y) > 300.f) return FQuat::Identity;
	const FVector Up = FVector(-X, -Y, 2.f * D).GetSafeNormal();
	return FQuat(-Up.Y, Up.X, 0.0, 1.0 + Up.Z).GetNormalized();
}

FQuat AArsenal::OnSlope(const FVector& At, float Yaw) const
{
	return SlopeQuat(At) * FPropArt::Facing(Yaw);
}

FSurfer* AArsenal::Who(int32 Id)
{
	return Crowd ? Crowd->Find(Id) : nullptr;
}

AArsenal::FNearList AArsenal::Near(const FVector2f& At, float Radius, const FShot& W)
{
	int32 Slot = INDEX_NONE;
	for (int32 i = 0; i < UE_ARRAY_COUNT(NearPool); ++i)
		if ((NearInUse & uint8(1u << i)) == 0) { Slot = i; break; }
	FNearList Guard = Slot != INDEX_NONE ? FNearList(&NearPool[Slot], &NearInUse, uint8(1u << Slot)) : FNearList();
	TArray<FSurfer*>& Out = Guard.Arr();
	Crowd->Gather(At, Radius, Out);
	if (W.Info && W.Info->FlyerDamage <= 0.f)
	{
		int32 Write = 0;
		for (FSurfer* S : Out) if (!Crowd->InAir(*S)) Out[Write++] = S;
		Out.SetNum(Write, EAllowShrinking::No);
	}
	return Guard;
}

bool AArsenal::AnyNear(const FVector2f& At, float Radius, const FShot& W) const
{
	const bool bSkipAir = W.Info && W.Info->FlyerDamage <= 0.f;
	return Crowd->AnyNear(At, Radius, [this, bSkipAir](const FSurfer& S) { return !bSkipAir || !Crowd->InAir(S); });
}

FSurfer* AArsenal::Choose(TConstArrayView<FSurfer*> List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score)
{
	if (!bTastes || List.Num() < 2) return Any(List);
	FSurfer* Best = nullptr; float Top = -MAX_flt;
	const bool bAll = Tries >= List.Num();
	for (int32 i = 0; i < FMath::Min(Tries, List.Num()); ++i)
	{
		FSurfer* S = List[bAll ? i : Dice.RandRange(0, List.Num() - 1)];
		if (const float V = Score(*S); V > Top) { Top = V; Best = S; }
	}
	return Best;
}

int32 AArsenal::Around(const FVector2f& At, float Radius) const
{
	int32 N = 0;
	Crowd->Near(At, Radius, [&N](FSurfer&) { ++N; });
	return N;
}

FSurfer* AArsenal::Thickest(const FVector2f& At, float Reach, float Blast, const FShot& W, int32 Tries)
{
	const FNearList List = Near(At, Reach, W);
	FSurfer* Best = nullptr; int32 Most = 0;
	for (int32 i = 0; i < Tries && List.Num(); ++i)
	{
		FSurfer* S = List[Dice.RandRange(0, List.Num() - 1)];
		int32 N = 0;
		Crowd->Near(S->Flat(), Blast, [&N](FSurfer&) { ++N; });
		if (N > Most) { Most = N; Best = S; }
	}
	return Best;
}

FVector AArsenal::Lead(const FSurfer& S, float Seconds) const
{
	if ((S.Mood != ESurferMood::Walk && S.Mood != ESurferMood::Roam) || Now() < S.StopUntil) return S.Pos;
	const float Pace = S.Info->Speed * (1.f - S.Slowed(Now())) * Crowd->SpeedScale; // m/s
	if (Crowd->InAir(S))
	{
		// Flyers don't follow the road, they go straight for the tank.
		const FVector2f To = Round->Map().Tank - S.Flat();
		const FVector2f P2 = S.Flat() + To.GetSafeNormal() * FMath::Min(Pace * Seconds * 100.f, To.Size());
		return FVector(P2.X, P2.Y, Floor(P2, S.Pos.Z));
	}
	const FVector2f P = S.Mood == ESurferMood::Roam ? Crowd->Farther(S, Pace * FMath::Clamp(Seconds, 0.f, 6.f) * 100.f) : Round->Map().Roads[S.Road].At(S.Along + Pace * Seconds, S.Off);
	return FVector(P.X, P.Y, Floor(P, S.Pos.Z));
}

float AArsenal::ShowOf(FName Weapon) const
{
	if (Weapon.IsNone() || !FCalmView::bOn || !FCalmView::bGrows) return 1.f;
	const FCarried* Found = nullptr;
	for (const FCarried& C : Load.Weapons) if (C.Name == Weapon) { Found = &C; break; }
	FName BaseName = Weapon;
	if (!Found)
	{
		// What a late evolution does counts for its weapon. It's registered under the same name with a plus.
		static TMap<FName, FName> Plain;
		FName* Has = Plain.Find(Weapon);
		if (!Has) { FString Text = Weapon.ToString(); Text.RemoveFromEnd(TEXT("+")); Has = &Plain.Add(Weapon, FName(*Text)); }
		BaseName = *Has;
		if (BaseName != Weapon)
		{
			for (const FCarried& C : Load.Weapons) if (C.Name == BaseName) { Found = &C; break; }
		}
	}
	if (!Found || Found->Level <= 0) return 1.f;
	const FWeaponInfo* Info = Load.Weapon(BaseName);
	if (!Info) return 1.f;
	const bool bLast = Info->bSuper || FTricks::bTry || (Found->bEvolved && Load.IsEvolved(BaseName));
	return FCalmView::Show(Found->Level, bLast);
}

float AArsenal::LookOf(FName Weapon) const
{
	float Look = FGameData::Get().Weapon(Weapon, FMath::Max(Load.WeaponLevel(Weapon), 1)).Size;
	const FWeaponInfo* Info = Load.Weapon(Weapon);
	if (Info && Info->bSuper) if (const FGun* G = Guns.Find(Weapon)) Look = FMath::Min(Look + 0.15f * FMath::Max(Round->Wave() - G->BornWave, 0), FMath::Max(Look, 1.f));
	const float* Own = SizeOf.Find(Weapon);
	Look *= FCalmView::Small(Weapon, Load.WeaponLevel(Weapon), Load.IsEvolved(Weapon));
	return FMath::Max(Look, FWeaponStage::Clear(Weapon, Load.WeaponLevel(Weapon))) * FWeaponStage::Big(Weapon, Load.WeaponLevel(Weapon)) * SizeAll * (Own ? *Own : 1.f);
}

FShot AArsenal::MakeShot(FName Weapon) const
{
	FShot W;
	W.Info = Load.Weapon(Weapon);
	W.L = &FGameData::Get().Weapon(Weapon, FMath::Max(Load.WeaponLevel(Weapon), 1));
	if (WaveBeat && Weapon == "PersonalWave")
	{
		// Damage, seconds and push per level. The other version from the film of the first minute.
		static const float Slow[5][3] = { { 24, 5.f, 2.f }, { 38, 4.8f, 2.5f }, { 43, 4.6f, 3.f }, { 46, 4.4f, 4.f }, { 49, 4.2f, 5.f } };
		static FWeaponLevelInfo Heavy[5];
		const int32 i = FMath::Clamp(W.L->Level, 1, 5) - 1;
		Heavy[i] = *W.L;
		Heavy[i].Damage = Slow[i][0]; Heavy[i].Interval = Slow[i][1]; Heavy[i].Push = Slow[i][2];
		W.L = &Heavy[i];
	}
	const FPower& P = Load.Power;
	const float Bigger = 1.f + P.Area + FGlare::CarArea(Now()), *OwnArea = AreaOf.Find(Weapon), *OwnDamage = DamageOf.Find(Weapon), Area = Bigger * (OwnArea ? *OwnArea : 1.f);
	const auto Longer = [&](const TCHAR* Stat) { return W.Info && W.Info->LongerStat == FName(Stat) ? 1.f + P.Duration * W.Info->LongerShare : 1.f; };
	W.Count = W.L->Count + P.ExtraCount;
	W.Reach = W.L->Reach * Area * Longer(TEXT("Reach")) * 100.f;
	W.Radius = W.L->Radius * Area * 100.f;
	W.Damage = W.L->Damage * Longer(TEXT("Damage")) * (1.f + (W.Info ? W.Info->MoreDamage : 0.f) * P.ExtraCount) * DamageScale * (OwnDamage ? *OwnDamage : 1.f);
	W.Seconds = W.L->Seconds * Longer(TEXT("Seconds"));
	W.Bounces = FMath::RoundToInt(W.L->Bounces * Longer(TEXT("Bounces")));
	W.Look = LookOf(Weapon);
	W.bEvolved = Load.IsEvolved(Weapon);
	// These are drawn as big as they hit. With Bigger area a whale or a tornado would fill the whole screen, so the picture grows less than the hit.
	static const TSet<FName> AsBigAsTheyHit = { "BeachBall", "BoomerangSurfboard", "BlackHoleDrain", "UFO", "Pinball", "FireTornado", "Sharknado", "MeteorShower", "Kraken", "AlienAbduction" };
	if (Weapon == "WhaleDrop" || Weapon == "TornadoDrift" || (!W.bEvolved && AsBigAsTheyHit.Contains(Weapon))) W.Look *= FMath::Pow(FMath::Max(Bigger, 0.1f), AreaLook - 1.f);
	if (W.bEvolved) W.Damage *= FLoadout::EvolvedDamage(Weapon);
	// The effect a weapon needs for its merge has to be worth something before the merge, too.
	if (W.Info && (W.Info->Pattern == "Ball" || W.Info->Pattern == "Chain")) W.Bounces += P.ExtraHits; // balls and flip-flops don't pass hits on, they jump more often instead
	if (Weapon == "GiantOctopus" || Weapon == "HarpoonChain") { const float Big = FMath::Max(P.CarSize, 1.f); W.Radius *= Big; W.Reach *= Big; W.Look *= Big; } // a giant car has giant arms and a giant dog
	if (Weapon == "CoconutMortar" && P.AirDamage > 0.f && (Airborne() || Now() < Landed + 1.5)) W.Count += FMath::Max(FMath::RoundToInt(P.AirDamage), 1); // a jump shakes more coconuts loose
	return W;
}

float AArsenal::RateNow() const { return (1.f + Load.Power.FireRate + Round->CarCharge()) * RateScale; }
bool AArsenal::Airborne() const { const ABuggyPawn* C = Round->Car(); return C && C->GetState().GroundedWheels == 0 && C->GetState().AirTime > 0.12f; }

float AArsenal::Boosted() const
{
	const ABuggyPawn* C = Round->Car();
	if (!C) return 1.f;
	const FPower& P = Load.Power;
	const float Speed = C->GetState().Velocity.Size2D() / 100.f / FMath::Max(C->Tuning().TopSpeed, 1.f), Hp = Round->CarHealth() / FMath::Max(Round->CarMax(), 1.f);
	return 1.f + P.DamageAtTopSpeed * FMath::Min(Speed, 1.f) + (Airborne() || Now() < Landed + 1.5 || FMoonTime::On(Now()) ? P.AirDamage : 0.f) + P.LowHealthDamage * FMath::Clamp((0.6f - Hp) / 0.45f, 0.f, 1.f) + Round->FlyBonus();
}

void AArsenal::Touch(FSurfer& S, const FShot& W, const FVector2f& Dir)
{
	if (W.L->Push > 0.f) Crowd->Push(S, W.L->Push, Dir);
	if (W.L->StopSeconds > 0.f) Crowd->Stop(S, W.L->StopSeconds, false);
	if (W.L->Slow > 0.f) Crowd->Chill(S, W.L->Slow, 2.f);
}

void AArsenal::Strike(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow)
{
	Touch(S, W, (S.Flat() - CarFlat()).GetSafeNormal());
	Wound(S, Damage, W, Blow);
}

void AArsenal::Wound(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow)
{
	if (S.bDead) return;
	const FPower& P = Load.Power;
	float D = Damage * (Boosted() + Extras().Bonus(S));
	if (Crowd->InAir(S) && W.Info) D *= Airborne() ? FMath::Max(0.6f, W.Info->FlyerDamage) : W.Info->FlyerDamage;
	if (D <= 0.f) return;
	Extras().HitByCar(S);
	const bool bCrit = Dice.FRand() < P.CritChance;
	if (bCrit) D *= P.CritDamage;
	if (Blow.Most > 0.f) D = FMath::Min(D, Blow.Most);
	const FVector At = S.Pos;
	const int32 Id = S.Id;
	if (bCrit) { Round->Fx()->Burst(At + FVector(0, 0, 130), 5, 0.7f, FLinearColor(1.f, 0.75f, 0.08f), FLinearColor(1.f, 0.95f, 0.6f), 3.f, 300.f); }
	S.Kick = Blow.Kick; S.EndClip = Blow.End;
	if (Blow.bFlat && D >= S.Health) Flatten(S, 1.f, true);
	if (Replay.On() && !Blow.bAlone && Guns.Contains(W.Name())) Replay.Hit(Now(), W.Name(), At, W.Radius, Damage);
	FWeaponShow::Hit(W.Name(), At);
	Crowd->Hurt(S, D, { INDEX_NONE, W.Name() });
	S.Kick = FVector::ZeroVector; S.EndClip = ESurferClip::Num;
	if (bBowling && S.bDead && Blow.Kick.Size2D() > 350. && Bowls.Num() < 40) Bowls.Add({ At, Blow.Kick.GetSafeNormal2D(), D * 0.35f, Now() + 0.2 });
	if (Blow.bFlat && !S.bDead) Flatten(S, FMath::Max(W.L->StopSeconds, 0.8f), false);
	if (P.ExtraHits > 0 && !Blow.bAlone)
	{
		// The hit hops on to whoever stands close.
		int32 Left = P.ExtraHits;
		FBlow Hop; Hop.bAlone = true;
		TArray<FSurfer*, TInlineAllocator<8>> Close;
		if (bQuickHops) Crowd->GatherFirst(FVector2f(At.X, At.Y), 700.f, Left, Id, Close); else Close.Append(Crowd->Gather(FVector2f(At.X, At.Y), 700.f));
		for (FSurfer* O : Close)
		{
			if (Left <= 0) break;
			if (O->Id == Id || O->bDead) continue;
			--Left;
			if (Dice.FRand() < 0.5f && Round->Fx()->ActiveShots() < MostHopBalls) { FFxShot F; F.From = At + FVector(0, 0, 110); F.To = O->Pos + FVector(0, 0, 90); F.Flight = 0.16f; F.Arch = 170.f; F.Size = 26.f; F.Look = EFxLook::Heat; F.Trail = 3; Round->Fx()->Throw(F); }
			Wound(*O, Damage * P.ExtraHitShare, W, Hop);
		}
	}
}

void AArsenal::Flatten(FSurfer& S, float Seconds, bool bGone)
{
	if (S.Info->bBoss || Now() < S.FlatUntil || !Props.Has("Squashed")) return;
	S.FlatUntil = Now() + Seconds;
	S.StopUntil = FMath::Max(S.StopUntil, S.FlatUntil);
	FFlat F;
	F.At = FVector(S.Pos.X, S.Pos.Y, Floor(S.Flat(), S.Pos.Z));
	F.Yaw = S.Yaw; F.Life = Seconds;
	F.bGone = bGone;
	if (Pancakes.Num() < 60) Pancakes.Add(F);
}

bool AArsenal::Crush(FSurfer& S)
{
	if (Load.Power.CrushDamage <= 0.f || !S.Info->bCrushed || S.Info->bBoss) return false;
	FShot W; static const FWeaponLevelInfo None; W.L = &None;
	static const FWeaponInfo Giant = [] { FWeaponInfo I; I.Name = "GiantMode"; return I; }();
	W.Info = &Giant;
	FBlow Flat; Flat.bFlat = true;
	Wound(S, Load.Power.CrushDamage * (1.f + Load.Power.Area) * DamageScale, W, Flat);
	Round->Fx()->Foam(S.Pos + FVector(0, 0, 30), 0.6f);
	Say("Squash", S.Pos, 0.8f, Dice.FRandRange(0.9f, 1.2f));
	return true;
}

void AArsenal::MoveBowls()
{
	const double T = Now();
	for (int32 i = Bowls.Num() - 1; i >= 0; --i)
	{
		if (T < Bowls[i].When) continue;
		const FBowl B = Bowls[i];
		Bowls.RemoveAtSwap(i);
		int32 Hit = 0;
		for (FSurfer* S : Crowd->Gather(FVector2f(B.At.X + B.Dir.X * 260., B.At.Y + B.Dir.Y * 260.), 300.f))
		{
			if (S->bDead || S->Info->bBoss || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held || Crowd->InAir(*S) || ++Hit > 3) continue;
			Crowd->Hurt(*S, B.Damage, { INDEX_NONE, "Bowling" });
			if (!S->bDead && S->Info->PushTaken >= 0.8f) Crowd->KnockDown(*S, B.Dir * Dice.FRandRange(420.f, 640.f) + FVector(0, 0, Dice.FRandRange(360.f, 520.f)));
		}
	}
}

void AArsenal::CarHurt()
{
	for (const FCarried& X : Load.Weapons) if (FWeaponAct* Mine = Act(X.Name)) Mine->CarHit();
	const double T = Now();
	if (!bDucksHitBack || Ducks.IsEmpty() || T < DucksRest) return;
	const FShot W = MakeShot("RubberDuckArmy");
	const FVector2f C = CarFlat();
	const FSurfer* S = nullptr; float Best = MAX_flt;
	for (const FSurfer* O : Near(C, 900.f, W)) if (const float D = FVector2f::DistSquared(O->Flat(), C); !O->bDead && D < Best) { Best = D; S = O; }
	if (!S) return;
	// Two of them, right away, at whoever stands closest.
	int32 Sent = 0;
	for (int32 i = 0; i < Ducks.Num() && Sent < 2; ++i)
		if (FDuck& D = Ducks[i]; D.Mood == 2) { D.Mood = 3; D.T = -0.06f * Sent; D.Target = S->Id; D.W = W; D.From = D.At; D.Ready = T + 0.7 + 0.13 * i; ++Sent; }
	if (!Sent) return;
	DucksRest = T + 0.8;
	Say("DuckOut", CarAt(), 1.f, 1.25f);
}

void AArsenal::SurferBeaten(const FSurfer& S, const FDamageFrom& From)
{
	Extras().SurferDown(S, From);
	for (const FCarried& X : Load.Weapons) if (FWeaponAct* Mine = Act(X.Name)) Mine->Beaten(S, From.IsCar() && From.Weapon == X.Name);
	const FPower& P = Load.Power;
	if (!From.IsCar() || P.ExplodeChance <= 0.f || Dice.FRand() >= P.ExplodeChance) return;
	// A moment later, so a chain reaction runs through the crowd instead of happening all at once.
	Chain.Add({ S.Pos, 400.f * (1.f + P.Area), S.MaxHealth * P.ExplodeHealthShare, Now() + 0.12 });
}

void AArsenal::Show(FName Piece, FName Clip, const FTransform& At, float Life, float Fade, float Rate)
{
	// Words, scraps and little ghosts come with level 3. Before that there's only the shot and where it hit.
	static const TSet<FName> Scraps = { "Boo_Word", "Ghost_Puff", "HalfBoards", "Coconut_Halves" };
	if (!FWeaponShow::Extras() && Scraps.Contains(Piece)) return;
	FDecor D;
	D.Piece = Piece; D.Of = FWeaponShow::Of; D.Clip = Clip; D.At = At; D.Life = Life; D.Fade = Fade; D.Rate = Rate;
	if (Decor.Num() < 120) Decor.Add(MoveTemp(D));
}

void AArsenal::MarkReach(const FVector2f& At, float FromZ, float Radius, const FLinearColor& Color)
{
	if (!FCalmView::bOn || !FCalmView::bGrows || Round->IsOver()) return;
	const float MarkAlpha = FCalmView::Marks.Now();
	if (MarkAlpha <= 0.f) return;
	Round->Fx()->Disc(FVector(At.X, At.Y, Floor(At, FromZ)), Radius, Color, MarkAlpha);
}

void AArsenal::Shake(const FVector& From, float Power)
{
	if (ABuggyPawn* C = Round->Car()) C->Shake(Power * ShakeScale * FWeaponShow::Part(0.1f) * FMath::Clamp(1.f - float(FVector::Dist(From, C->GetActorLocation()) - 600.) / 3500.f, 0.f, 1.f));
}

void AArsenal::Say(FName Sound, const FVector& At, float Volume, float Pitch) { Round->Noise(Sound, At, Volume, Pitch); }

void AArsenal::Hum(FName Loop, const FVector& At, float Volume)
{
	float& V = Loops.FindOrAdd(Loop);
	V = FMath::Max(V, Volume * FMath::Clamp(1.3f - float(FVector::Dist(At, CarAt())) / 7000.f, 0.f, 1.f));
}

int32 AArsenal::Seen(FName Weapon) const
{
	int32 N = 0;
	const auto Count = [&](const auto& List) { for (const auto& X : List) N += X.bSeen && X.W.Name() == Weapon; };
	Count(Ripples); Count(Balls); Count(Bombs); Count(Boards); Count(Storms); Count(Tides); Count(Beats); Count(Dogs);
	return N;
}

// ---------------------------------------------------------------- every frame

void AArsenal::RememberWay()
{
	const ABuggyPawn* Car = Round->Car();
	const FVector2f C = CarFlat();
	const FVector P(C.X, C.Y, Floor(C, Car->GetActorLocation().Z));
	if (Way.IsEmpty() || FVector::DistSquared2D(Way.Last(), P) > FMath::Square(40.)) Way.Add(P);
	if (Way.Num() > 1 && FVector::DistSquared2D(Way.Last(), Way.Last(1)) > FMath::Square(1500.)) { Way.Reset(); Way.Add(P); } // put somewhere else
	if (Way.Num() > 220) Way.RemoveAt(0, 40);
}

/** While the Ghost army's grown-up stands somewhere, the car's weapons fire from there as well. They reload separately, so the car keeps firing too. */
void AArsenal::FireElsewhere()
{
	if (!FSecondPlace::Now || Round->IsOver()) return;
	// These have only one of something, or it sits on the car. A second one would take it away from there.
	static const TSet<FName> Stay = { "GhostArmy", "RubberDuckArmy", "FireTrail", "InflatableFlamingo", "DiscoBall", "GhostCars", "SawWheels", "DanceFloor", "Tsunami", "PersonalWave",
		"SharkPack", "GiantOctopus", "LaserHeadlights", "FrostExhaust", "LightningLink", "StormGrid", "SlipAndSlide", "FlamingoBlender", "SquirtGun", "FireBrigade" };
	// And these since their mini evolution: Fluffy is on a lead, and the parcel hangs on the car's chain.
	static const TSet<FName> StayLate = { "TornadoDrift", "HarpoonChain" };
	const double T = Now();
	const TArray<FCarried> Mine = Load.Weapons;
	for (const FCarried& C : Mine)
	{
		const FWeaponInfo* Info = Load.Weapon(C.Name);
		if (!Info || Info->Trigger == "Landing" || Stay.Contains(C.Name) || (StayLate.Contains(C.Name) && Late(C.Name))) continue;
		double& Next = NextElsewhere.FindOrAdd(C.Name);
		if (T < Next) continue;
		FShot W = MakeShot(C.Name);
		W.Damage *= FSecondPlace::DamageShare;
		Elsewhere = FSecondPlace::Now;
		const FWeaponShow::FScope Mine2(C.Name, ShowOf(C.Name));
		const bool bFired = Fire(C.Name, W);
		Elsewhere.Reset();
		if (Round->IsOver()) return;
		const double Every = FMath::Max(W.L->Interval / FMath::Max(RateNow(), 0.1f), 0.08f);
		double& Slot = NextElsewhere.FindOrAdd(C.Name);
		const double Late = T - Slot;
		Slot = (bFired && Slot > 0.0 && Late >= 0.0 && Late < FMath::Min(Every * 0.5, 0.1)) ? Slot + Every : T + (bFired ? Every : 0.25);
	}
}

void AArsenal::Advance(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AArsenal_Advance);
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	for (TPair<FName, float>& L : Loops) L.Value = 0.f;
	RememberWay();

	const double T = Now();
	Load.Clock = T;
	ShowTricks();
	const FBuggyState& State = Car->GetState();
	// A drift counts as one as long as it only pauses for a moment, like over a bump or while swinging to the other side.
	DriftTime = State.bDrifting ? DriftTime + Dt : FMath::Max(DriftTime - Dt * 6.f, 0.f);

	// The little T-rex on the wing sees the landing coming.
	if (State.GroundedWheels) bBraced = false;
	else if (!bBraced && State.AirTime > 0.4f && State.Velocity.Z < -100.f && (CarAt().Z - Floor(CarFlat(), CarAt().Z) - 80.f) / -State.Velocity.Z < 0.36f) { bBraced = true; BraceAt = T; }

	if (!Round->IsOver())
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_Fire);
		// A copy in a reused buffer, because a hit can end the round and clear everything.
		ScratchMine.Reset();
		ScratchMine.Append(Load.Weapons);
		for (int32 m = 0; m < ScratchMine.Num(); ++m)
		{
			const FCarried C = ScratchMine[m];
			FGun* G = Guns.Find(C.Name);
			const FWeaponInfo* Info = Load.Weapon(C.Name);
			if (!G || !Info || T < G->Next) continue;
			if (Info->Trigger == "Landing") continue; // see CarLanded
			if (Info->Trigger == "Boost" && !State.bBoosting && !bDrop) continue;
			if (Info->Trigger == "Drift" && DriftTime < 2.f && !bDrop) continue;
			const FShot W = MakeShot(C.Name);
			G->Every = FMath::Max(W.L->Interval / FMath::Max(RateNow(), 0.1f), 0.08f);
			const FWeaponShow::FScope Mine2(C.Name, ShowOf(C.Name));
			const bool bFired = Fire(C.Name, W);
			G = Guns.Find(C.Name);
			if (!G) break;
			const bool bChain = bFired && G->Fired > 0.0 && T - G->Fired <= G->Every + Dt * 1.5 && T - G->Next < Dt;
			G->Next = bChain ? FMath::Max(G->Next + G->Every, T) : T + (bFired ? G->Every : 0.25f);
			if (bFired) { G->Fired = T; Round->News.WeaponFired = T; ++Shots.FindOrAdd(C.Name); }
		}
		bDrop = false;
		FireElsewhere();
	}
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_Move); // and the chains, up to the end
	MoveBowls();
	const auto Moves = [this, Dt](FName Weapon, void (AArsenal::*Go)(float)) { const FWeaponShow::FScope Mine2(Weapon, ShowOf(Weapon)); (this->*Go)(Dt); };
	if (!Ripples.IsEmpty()) Moves("PersonalWave", &AArsenal::MoveRipples);
	if (!Sharks.IsEmpty() || Load.WeaponLevel("SharkPack") > 0) Moves("SharkPack", &AArsenal::MoveSharks);
	if (!Balls.IsEmpty()) Moves("BeachBall", &AArsenal::MoveBalls);
	if (!Bombs.IsEmpty()) Moves("CoconutMortar", &AArsenal::MoveBombs);
	if (!Ducks.IsEmpty() || Load.WeaponLevel("RubberDuckArmy") > 0) Moves("RubberDuckArmy", &AArsenal::MoveDucks);
	if (!Boards.IsEmpty()) Moves("BoomerangSurfboard", &AArsenal::MoveBoards);
	if (!Storms.IsEmpty() || Load.WeaponLevel("TornadoDrift") > 0) Moves("TornadoDrift", &AArsenal::MoveStorms); // the washer hums and the pink whirl grows before there is a storm
	if (!Bubbles.IsEmpty()) Moves("BubbleBlower", &AArsenal::MoveBubbles);
	if (!Fires.IsEmpty() || Blaze > 0.f || Load.WeaponLevel("FireTrail") > 0) Moves("FireTrail", &AArsenal::MoveFire);
	if (!Tides.IsEmpty()) Moves("Tsunami", &AArsenal::MoveTides);
	if (!Beats.IsEmpty()) Moves("LoudSpeakers", &AArsenal::MoveBeats);
	if (Party.bOn) Moves("DiscoBall", &AArsenal::MoveParty);
	if (!Dogs.IsEmpty()) Moves("HarpoonChain", &AArsenal::MoveDogs);
	if (!Arms.IsEmpty() || Load.WeaponLevel("GiantOctopus") > 0) Moves("GiantOctopus", &AArsenal::MoveArms);
	if (!Birds.IsEmpty() || Load.WeaponLevel("InflatableFlamingo") > 0) Moves("InflatableFlamingo", &AArsenal::MoveBirds);
	// A copy in a reused buffer, because a hit can end the round.
	ScratchActs.Reset();
	for (const TPair<FName, TSharedPtr<FWeaponAct>>& Pair : Acts) ScratchActs.Add(Pair.Value);
	for (int32 a = 0; a < ScratchActs.Num(); ++a) { const FWeaponShow::FScope Mine2(ScratchActs[a]->Weapon, ShowOf(ScratchActs[a]->Weapon)); ScratchActs[a]->Move(Dt); }
	ScratchActs.Reset();

	for (int32 i = Chain.Num() - 1; i >= 0; --i)
	{
		if (T < Chain[i].When) continue;
		const FBlast B = Chain[i];
		Chain.RemoveAt(i);
		FShot W; static const FWeaponLevelInfo None; W.L = &None;
		static const FWeaponInfo Info = [] { FWeaponInfo I; I.Name = "ChainReaction"; return I; }();
		W.Info = &Info;
		Round->Fx()->Burst(B.At, 12, 1.f, FLinearColor(1.f, 0.42f, 0.05f), FLinearColor(1.f, 0.85f, 0.25f), 2.2f);
		Round->Fx()->Ring(B.At, B.Radius, FLinearColor(1.f, 0.6f, 0.15f), 0.3f);
		Say("ChainBoom", B.At, 0.7f, 1.3f);
		for (FSurfer* S : Crowd->Gather(FVector2f(B.At.X, B.At.Y), B.Radius))
		{
			FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::Blasted;
			Blow.Kick = (S->Pos - B.At).GetSafeNormal2D() * 650. + FVector(0, 0, 720);
			S->Kick = Blow.Kick; S->EndClip = Blow.End;
			Crowd->Hurt(*S, B.Damage, { INDEX_NONE, "ChainReaction" });
			S->Kick = FVector::ZeroVector; S->EndClip = ESurferClip::Num;
		}
	}
	for (int32 i = Waiting.Num() - 1; i >= 0; --i) if (T >= Waiting[i].At) { const FWeaponShow::FScope Mine2(Waiting[i].Of, Waiting[i].Show); const TFunction<void()> Do = MoveTemp(Waiting[i].Do); Waiting.RemoveAt(i); Do(); }
	for (FDecor& D : Decor)
	{
		D.T += Dt;
		if (D.Vel.IsZero()) continue;
		D.Vel.Z -= 980.f * Dt;
		D.At.AddToTranslation(D.Vel * Dt);
		D.At.SetRotation(FQuat(D.Turn * Dt) * D.At.GetRotation());
	}
	Decor.RemoveAll([](const FDecor& D) { return D.T >= D.Life; });
	for (FFlat& F : Pancakes) F.T += Dt;
	Pancakes.RemoveAll([](const FFlat& F) { return F.T >= F.Life + (F.bGone ? 0.5f : 0.f); });
	bBoostWas = State.bBoosting && Load.WeaponLevel("FireTrail") > 0;
}

float GMaxWeaponAboveCm = 0.f;

void AArsenal::Draw(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AArsenal_Draw);
	if (!Round || !Round->Car()) return;
	if (!GetWorld()->IsPaused()) ArtClock += Dt;
	Props.Begin();
	DrawParts(Dt);
	const float Late2 = FCalmView::Pretend >= 0.f ? FCalmView::Pretend : float(FMath::Max(Round->Wave() - 1, 0)) / FMath::Max(Round->WaveCount() - 1, 1);
	BossScratch.Reset();
	for (const int32 BossIdx : Crowd->BossIndices())
	{
		if (!Crowd->Surfers.IsValidIndex(BossIdx)) continue;
		const FSurfer& S = Crowd->Surfers[BossIdx];
		if (!S.bDead) BossScratch.Add({ S.Pos, 330. * FMath::Max(S.Size, 1.f) });
	}
	Calm.MeterDt = Dt;
	FWeaponShow::Falls = FCalmView::bOn && FCalmView::bGrows ? FMath::Clamp(0.2f + Late2 * 1.6f, 0.2f, 1.f) : 1.f;
	{ TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_CalmBegin); Calm.Begin(*Round->Car(), Late2, Round->IsOver(), BossScratch, Dt, [this](const FVector& P) { return Floor(FVector2f(P.X, P.Y), P.Z); }); }
	FLensRoom::Car = CarAt();
	struct FWeaponShadow { FVector Mid, Half; float Yaw, Fade; };
	TArray<FWeaponShadow, TInlineAllocator<64>> Shadows;
	const bool bSoftShadows = WeaponShadowMode == 1 && Props.Has("Burp_Shadow");
	const FVector CarPos = CarAt();
	const bool bFast = bDrawFast;
	Props.Veil = [this, bSoftShadows, bFast, CarPos, &Shadows](FName Piece, const FBox& Box, const FTransform& At, float Fade)
	{
		const float Out = FWeaponShow::bSolid ? Fade * Calm.Stays() : FClearFight::Close(Box, At, Calm.Let(Piece, Box, At, Fade));
		if (FCalmView::SkipBelow > 0.f && Out <= FCalmView::SkipBelow) return 0.f;
		if (bSoftShadows && Out > 0.05f && Shadows.Num() < 64 && Props.CastsShadow(Piece))
		{
			const FVector Half = Box.GetExtent() * At.GetScale3D().GetAbs();
			const bool bFlat = Half.Z < 0.15 * FMath::Min(Half.X, Half.Y);
			if (!bFlat && FMath::Max(Half.X, Half.Y) >= 90. && Half.Z >= 55.)
			{
				const FVector Mid = At.TransformPosition(Box.GetCenter());
				if (FVector::DistSquared2D(Mid, CarPos) <= FMath::Square(8500.))
					Shadows.Add({ Mid, Half, bFast ? 0.f : float(At.Rotator().Yaw), Out });
			}
		}
		return Out;
	};
	if (Replay.On())
	{
		Props.Recording = Replay.Frames.Sample(Now());
		if (Props.Recording) Props.Recording->Count = 0;
	}
	{ TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_DrawWeapons); DrawWeapons(); }
	Props.Recording = nullptr;
	Props.Veil = nullptr;
	// What the car carries gets its pictures at full size right away, at the start and after every chest. One picture later, because by then its pieces have their places.
	if (FirstLookIn > 0 && --FirstLookIn == 0) { TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_FirstLook); FFirstLook::Wear(*this); }
	{ TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_CalmEnd); Calm.End(); }
	GMaxWeaponAboveCm = 0.f;
	const FTransform CamTf = Round->Car()->CameraPlace();
	const FVector CamPos = CamTf.GetLocation();
	const FVector CamFwd = CamTf.GetRotation().GetForwardVector();
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_SoftShadows);
		const FViewCull& ShadowView = FViewCull::Current(GetWorld());
		for (const FWeaponShadow& S : Shadows)
		{
			if (bFast && !ShadowView.InFrustum(S.Mid, FMath::Max(float(S.Half.X + S.Half.Y), 700.f))) continue;
			FQuat ShadowSlope = FQuat::Identity;
			const FVector2f MidFlat(float(S.Mid.X), float(S.Mid.Y));
			const float GroundZ = bFloorCache
				? FloorAndSlope(MidFlat, float(S.Mid.Z) + 200.f, ShadowSlope)
				: Floor(MidFlat, float(S.Mid.Z) + 200.f);
			if (S.Mid.Z + S.Half.Z < GroundZ - 20.) continue;
			const float Above = FMath::Max(float(S.Mid.Z - S.Half.Z) - GroundZ, 0.f);
			if (Above >= 200.f && Above <= 1600.f)
			{
				const FVector ToW = S.Mid - CamPos;
				const double Dist = ToW.Size();
				if (Dist >= 500.0 && Dist <= 4200.0 && FVector::DotProduct(ToW, CamFwd) >= 0.72 * Dist)
				{
					const FVector ToG = FVector(S.Mid.X, S.Mid.Y, GroundZ) - CamPos;
					const double DistG = ToG.Size();
					if (DistG > 100.0 && FVector::DotProduct(ToG, CamFwd) >= 0.65 * DistG)
						GMaxWeaponAboveCm = FMath::Max(GMaxWeaponAboveCm, Above);
				}
			}
			if (Above > 2800.f) continue;
			const float Air = FMath::Clamp(1.f - Above / 2400.f, 0.25f, 1.f);
			const float Shade = FMath::Clamp(S.Fade * 0.65f * Air, 0.f, 0.85f);
			if (Shade <= 0.02f) continue;
			const float Radius = FMath::Clamp(FMath::Sqrt(float(S.Half.X * S.Half.Y)) * 0.9f, 85.f, 650.f) * Air;
			const FQuat Tilt = bFloorCache
				? (bFast ? ShadowSlope : (ShadowSlope * FPropArt::Facing(S.Yaw)))
				: OnSlope(FVector(S.Mid.X, S.Mid.Y, GroundZ), S.Yaw);
			Props.Put("Burp_Shadow", FTransform(Tilt, FVector(S.Mid.X, S.Mid.Y, GroundZ + 14.f), FVector(Radius / 400.f, Radius / 400.f, 1.f)), NAME_None, 0.f, nullptr, Shade);
		}
	}
	{ TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_DrawLoot); Round->DrawLoot(Props, Dt); }
	FWhistler::Draw(*Round, Props);
	FShore::Draw(*Round, Props);
	FHandbags::Draw(*Round, Props, Dt);
	Round->Crowd()->DrawMoves(Props);
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Arsenal_PropsEnd);
	Props.End();
}
