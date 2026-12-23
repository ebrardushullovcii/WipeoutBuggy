#include "Surprises.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "LootField.h"
#include "RoundGame.h"

ASurprises::ASurprises() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }

ASurprises* ASurprises::Of(const ARoundGame* Game)
{
	if (Game) for (TActorIterator<ASurprises> It(Game->GetWorld()); It; ++It) if (It->Round.Get() == Game) return *It;
	return nullptr;
}

float ASurprises::Num(FName Name)
{
	if (const float* Mine = Changed.Find(Name)) return *Mine;
	const FDataRow* R = FGameData::Get().Table("surprises").Find(Name);
	return R ? R->Num("Value") : 0.f;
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
	Dice.Initialize(Round->Seed() * 19 + 7);
	Chest.Reset(*Round, Dice);
	Hats.Reset();
}

void ASurprises::Advance(float Dt)
{
	NewRound();
	Chest.Advance(*Round, Dt);
	Hats.Advance(*Round);
}

void ASurprises::Draw(FPropArt& Art)
{
	NewRound();
	Chest.Draw(*Round, Art);
	Hats.Draw(*Round, Art);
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
	const ASurprises* S = FRunawayChest::bArrow ? Of(Game) : nullptr;
	if (!S || !S->Chest.IsRunning()) return false;
	At = S->Chest.Where();
	return true;
}

TSharedRef<FJsonObject> ASurprises::Picture(const ARoundGame& Game)
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	if (ASurprises* S = Of(&Game)) { S->NewRound(); S->Chest.Save(*O); S->Hats.Save(*O); }
	return O;
}

void ASurprises::Load(const ARoundGame& Game, const TSharedPtr<FJsonObject>& From)
{
	ASurprises* S = Of(&Game);
	if (!S) return;
	S->NewRound();
	// A round from an older version knows nothing of all this, and starts fresh.
	if (From) { S->Chest.Load(*S->Round, *From); S->Hats.Load(*From); }
}
