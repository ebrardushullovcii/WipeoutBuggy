#include "Surprises.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "LootField.h"
#include "MapTables.h"
#include "MapTrick.h"
#include "MovingWater.h"
#include "RoundGame.h"
#include "ViewCull.h"
#include "WaterShow.h"

namespace SurprisesLookup
{
	static TWeakObjectPtr<ASurprises> LastActor;
	static TWeakObjectPtr<const ARoundGame> MissGame;
	static uint64 MissFrame = 0;
}

ASurprises::ASurprises()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	SurprisesLookup::MissGame.Reset();
}

ASurprises* ASurprises::Of(const ARoundGame* Game)
{
	if (!Game) return nullptr;
	if (FViewCull::bWorldFast)
	{
		if (ASurprises* Cached = SurprisesLookup::LastActor.Get(); Cached && Cached->Round.Get() == Game) return Cached;
		if (SurprisesLookup::MissFrame == GFrameCounter && SurprisesLookup::MissGame.Get() == Game) return nullptr;
	}
	for (TActorIterator<ASurprises> It(Game->GetWorld()); It; ++It)
	{
		if (It->Round.Get() == Game)
		{
			SurprisesLookup::LastActor = *It;
			return *It;
		}
	}
	SurprisesLookup::MissGame = Game;
	SurprisesLookup::MissFrame = GFrameCounter;
	return nullptr;
}

float ASurprises::Num(FName Name)
{
	if (const float* Mine = Changed.Find(Name)) return *Mine;
	static const FName K_Surprises("surprises"), K_Value("Value");
	const FDataRow* R = FGameData::Get().Table(K_Surprises).Find(Name);
	return R ? R->Num(K_Value) : 0.f;
}

void ASurprises::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	const FDataRow* R = FGameData::Get().Table("surprises").Find(Name);
	if (R && FMath::IsNearlyEqual(R->Num("Value"), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

void ASurprises::NewRound()
{
	if (Serial == Round->Serial) return;
	Serial = Round->Serial;
	Dice.Initialize(int32(uint32(Round->Seed()) * 19u + 7u));
	Chest.Reset(*Round, Dice);
	Small.Reset(*Round, Dice);
	Dustin.Reset(Dice);
	Hats.Reset();
	Little.Reset(Dice); // last, so the others keep their luck
}

void ASurprises::LaunchedCar()
{
	if (Round->MapName() != "Dam" || Round->IsOver() || Round->IsPaused() || Round->FromMoment()) return;
	NewRound();
	Hats.SpatOut();
}

void ASurprises::BossBeaten(FName Enemy)
{
	if (Round->FromMoment() || Round->bQuiet || (!Round->HasSetup() && !FTankHats::bAlways)) return;
	NewRound();
	// A boss can fall between two pictures or while a different one has the health bar.
	// The moon already counts its own mid-round defeat in MoonTrick.
	for (const FHatInfo& H : FTankHats::All())
		if (H.Map == Round->MapName() && H.Foe == Enemy && H.Name != "FishBowl") FTankHats::Best(H.Goal, 1);
}

void ASurprises::Advance(float Dt)
{
	NewRound();
	Chest.Advance(*Round, Dt);
	Small.Advance(*Round, Dt);
	Dustin.Advance(*Round, Dt);
	Little.Advance(*Round, Dt);
	Hats.Advance(*Round);
}

void ASurprises::Prepare(FPropArt& Art)
{
	NewRound();
	Small.Prepare(*Round, Art);
}

void ASurprises::Draw(FPropArt& Art)
{
	NewRound();
	Chest.Draw(*Round, Art);
	Small.Draw(*Round, Art);
	Dustin.Draw(*Round, Art);
	Little.Draw(*Round, Art);
	Hats.Draw(*Round, Art);
	AWaterShow::DrawWith(Round, Art);
}

// ---------------------------------------------------------------- what the rest of the game asks

void ASurprises::Watch(const ARoundGame* Game, TArray<FChest>& Boxes)
{
	if (ASurprises* S = Of(Game)) { S->NewRound(); S->Chest.Watch(*S->Round, Boxes); }
}

void ASurprises::PickDone(const ARoundGame* Game) { if (ASurprises* S = Of(Game)) S->Chest.PickDone(*S->Round); }

const TCHAR* ASurprises::Header(const ARoundGame& Game)
{
	const ASurprises* S = Of(&Game);
	if (!S || !S->Chest.IsSpilled()) return nullptr;
	return S->Chest.IsFirstPick() ? TEXT("GOT IT! PICK ONE!") : TEXT("AND ONE MORE!");
}

bool ASurprises::Arrow(const ARoundGame* Game, FVector& At)
{
	const ASurprises* S = Of(Game);
	if (!S) return false;
	if (S->Small.Points(At)) return true;
	if (!FRunawayChest::bArrow || !S->Chest.IsRunning()) return false;
	At = S->Chest.Where();
	return true;
}

const TCHAR* ASurprises::ArrowText(const ARoundGame* Game)
{
	FVector At;
	const ASurprises* S = Of(Game);
	return S && S->Small.Points(At) ? S->Small.PointsText() : TEXT("Runs away");
}

void ASurprises::StarFaded(const ARoundGame* Game, const FVector& At, float Xp) { if (ASurprises* S = Of(Game)) { S->NewRound(); S->Dustin.Faded(At, Xp); } }

bool ASurprises::IsQuietWave(const ARoundGame& Game)
{
	const FWaveInfo* Info = Game.WaveInfo();
	if (!Info) return false;
	for (const FWaveGroup& G : Info->Groups) if (FGameData::Get().Enemy(G.Enemy).bBoss) return false;
	// A new map's big event: the wave it comes in, and one that somebody started by hand.
	if (const FMapEventPlan* Event = FMapTables::Event(Game.MapName()); Event && Event->IsIn(Game.Wave(), Game.WaveCount(), Game.IsEndless())) return false;
	if (const AMapTricks* Tricks = AMapTricks::Get(Game.GetWorld()); Tricks && Tricks->Clock.Stage == EMapEvent::Now) return false;
	const FWaterRise* Rise = AMovingWater::RiseOf(Game.MapName());
	return !Rise || !Rise->IsUp(Game.Wave(), Game.WaveCount(), Game.IsEndless());
}

TSharedRef<FJsonObject> ASurprises::Picture(const ARoundGame& Game)
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	if (ASurprises* S = Of(&Game)) { S->NewRound(); O->SetNumberField(TEXT("dice"), S->Dice.GetCurrentSeed()); S->Chest.Save(*O); S->Small.Save(*O); S->Dustin.Save(*O); S->Little.Save(*O); S->Hats.Save(*O); }
	return O;
}

void ASurprises::Load(const ARoundGame& Game, const TSharedPtr<FJsonObject>& From)
{
	ASurprises* S = Of(&Game);
	if (!S) return;
	S->NewRound();
	// A round from an older version knows nothing of all this, and starts fresh.
	if (From)
	{
		if (double V = 0.0; From->TryGetNumberField(TEXT("dice"), V) && FMath::IsFinite(V))
			S->Dice.Initialize((int32)FMath::RoundToInt64(FMath::Clamp(V, double(MIN_int32), double(MAX_int32))));
		S->Chest.Load(*S->Round, *From); S->Small.Load(*From); S->Dustin.Load(*S->Round, *From); S->Little.Load(*From); S->Hats.Load(*From);
	}
}
