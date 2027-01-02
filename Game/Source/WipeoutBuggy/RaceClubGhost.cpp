#include "RaceClubGhost.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Misc/CommandLine.h"
#include "RaceClub.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "SafeFile.h"

ARaceClubGhost::ARaceClubGhost()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ARaceClubGhost::Begin(ARaceDirector* Of)
{
	if (!Of || FRaceClub::Now.For != ERaceFor::Trial) return;
	ARaceClubGhost* G = Of->GetWorld()->SpawnActor<ARaceClubGhost>();
	G->Race = Of;
	G->Art.Setup(G);
}

ARaceClubGhost* ARaceClubGhost::Get(const UWorld* World)
{
	if (World) if (TActorIterator<ARaceClubGhost> It(World); It) return *It;
	return nullptr;
}

// ---------------------------------------------------------------- the file

namespace
{
	FString NameOf(const ARaceDirector& Race) { return TEXT("ghost-") + FRaceFeel::RecordNow(Race.GetTrack()->TrackName).ToString(); }
	/** Four letters for a number from 0 to 65535. Half the size of plain numbers, and it stays text like every other file here. */
	void Put(FString& To, int32 V) { V = FMath::Clamp(V, 0, 65535); for (int32 i = 12; i >= 0; i -= 4) To.AppendChar(TEXT("0123456789abcdef")[(V >> i) & 15]); }
	int32 Take(const FString& From, int32& At)
	{
		int32 V = 0;
		for (int32 i = 0; i < 4; ++i) { const TCHAR C = From[At++]; V = V * 16 + (C >= TEXT('a') && C <= TEXT('f') ? C - TEXT('a') + 10 : C >= TEXT('0') && C <= TEXT('9') ? C - TEXT('0') : 0); }
		return V;
	}
	constexpr float Step = 8.f; // cm. Enough for a course of 5 km, and nobody sees 8 cm under a bedsheet
	constexpr int32 Half = 32768, Letters = 28;
}

FString ARaceClubGhost::Pack(const TArray<FMoment>& From)
{
	FString Out;
	Out.Reserve(From.Num() * Letters);
	for (const FMoment& M : From)
	{
		for (const double V : { M.At.X, M.At.Y, M.At.Z }) Put(Out, Half + FMath::RoundToInt(float(V / Step)));
		for (const double V : { M.Turn.Pitch, M.Turn.Yaw, M.Turn.Roll }) Put(Out, Half + FMath::RoundToInt(float(FRotator::NormalizeAxis(V) * 180.)));
		Put(Out, FMath::RoundToInt(M.S * 10.f));
	}
	return Out;
}

bool ARaceClubGhost::Unpack(const FString& Text, TArray<FMoment>& Into)
{
	Into.Reset();
	if (Text.IsEmpty() || Text.Len() % Letters || Text.Len() > Letters * 10000) return false;
	for (int32 At = 0; At < Text.Len(); )
	{
		FMoment& M = Into.AddDefaulted_GetRef();
		const auto Place = [&] { return double((Take(Text, At) - Half) * Step); };
		const auto Angle = [&] { return double(Take(Text, At) - Half) / 180.; };
		M.At.X = Place(); M.At.Y = Place(); M.At.Z = Place();
		M.Turn.Pitch = Angle(); M.Turn.Yaw = Angle(); M.Turn.Roll = Angle();
		M.S = Take(Text, At) * .1f;
	}
	return true;
}

void ARaceClubGhost::Load()
{
	Old.Reset(); OldCar = NAME_None;
	FSafeFile File(NameOf(*Race), FSafeFile::IsTest());
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> O = File.Load(Found);
	FString Way, Car;
	if (O->TryGetStringField(TEXT("way"), Way) && O->TryGetStringField(TEXT("car"), Car) && Unpack(Way, Old)) OldCar = *Car; else Old.Reset();
	const FCarModel& C = FCarModel::Of(OldCar);
	const FName Own(*(TEXT("Ghost_") + OldCar.ToString()));
	Sheet = C.bBike ? FName("Ghost_Motorcycle") : OldCar == "MonsterTruck" ? FName("Ghost_Monster") : Art.Has(Own) ? Own : FName("Ghost_Buggy");
	if (HasGhost()) Art.Need(Sheet);
}

void ARaceClubGhost::Keep()
{
	const FRacer* Me = Race->GetPlayer();
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("version"), 1);
	O->SetStringField(TEXT("car"), Me->Car->Model().Name.ToString());
	O->SetNumberField(TEXT("seconds"), Me->Time);
	O->SetStringField(TEXT("way"), Pack(Mine));
	FSafeFile File(NameOf(*Race), FSafeFile::IsTest());
	if (!File.Save(O)) UE_LOG(LogTemp, Warning, TEXT("Race club: the ghost could not be saved"));
}

// ---------------------------------------------------------------- the race

void ARaceClubGhost::Tick(float Dt)
{
	Super::Tick(Dt);
	const FRacer* Me = Race ? Race->GetPlayer() : nullptr;
	if (!Me || !Me->Car || !Race->GetTrack()) return;
	Clock += Dt;
	if (Run != Race->GetRuns())
	{
		// The ghost from before the last finish has done its work. From now on it's the one that was just kept.
		if (bKept || Run < 0) Load();
		Run = Race->GetRuns(); Mine.Reset(); bKept = false;
	}
	const float T = Race->GetClock();
	if (Race->GetPhase() == ERacePhase::Race && !Me->bFinished)
		while (Mine.Num() * Every <= T && Mine.Num() < 10000) Mine.Add({ Me->Car->GetBody()->GetComponentLocation(), Me->Car->GetBody()->GetComponentRotation(), Me->Spot.S });
	else if (Race->GetPhase() == ERacePhase::Done && !bKept && Me->bFinished && Race->IsNewBest() && (!Race->IsTest() || FString(FCommandLine::Get()).Contains(TEXT("-ProfileDir=")))) // a robot's drive only ever lands in a folder a test has named
	{
		bKept = true;
		Mine.Add({ Me->Car->GetBody()->GetComponentLocation(), Me->Car->GetBody()->GetComponentRotation(), Me->Spot.S });
		Keep();
	}
	Draw(Dt);
}

bool ARaceClubGhost::Lead(float& Seconds) const
{
	const FRacer* Me = Race ? Race->GetPlayer() : nullptr;
	if (!Me || !HasGhost() || Race->GetPhase() != ERacePhase::Race) return false;
	// When the ghost was where the player is now.
	int32 Lo = 0, Hi = Old.Num() - 1;
	while (Lo < Hi) { const int32 Mid = (Lo + Hi) / 2; if (Old[Mid].S < Me->Spot.S) Lo = Mid + 1; else Hi = Mid; }
	const float Before = Lo > 0 ? Old[Lo - 1].S : 0.f, Part = Old[Lo].S > Before ? FMath::Clamp((Me->Spot.S - Before) / (Old[Lo].S - Before), 0.f, 1.f) : 1.f;
	Seconds = (Lo > 0 ? (Lo - 1 + Part) * Every : 0.f) - Race->GetClock();
	return true;
}

void ARaceClubGhost::Draw(float Dt)
{
	Art.Begin();
	const float T = FMath::Max(Race->GetClock(), 0.f) / Every;
	const int32 i = FMath::FloorToInt(T);
	if (FRaceClub::bGhost && HasGhost() && Old.IsValidIndex(i + 1))
	{
		const FMoment& A = Old[i], &B = Old[i + 1];
		const float U = T - i;
		// Two places far apart are a car that was put back on the road, so it jumps there too.
		const bool bJump = FVector::Dist(A.At, B.At) > 1200.;
		const FQuat Turn = bJump ? A.Turn.Quaternion() : FQuat::Slerp(A.Turn.Quaternion(), B.Turn.Quaternion(), U);
		FVector At = bJump ? A.At : FMath::Lerp(A.At, B.At, double(U));
		At -= Turn.GetUpVector() * FCarModel::Of(OldCar).HullHeight;
		// It thins out right at the player's car, where it would only be in the way.
		const FRacer* Me = Race->GetPlayer();
		const float Far = float(FVector::Dist(At, Me->Car->GetActorLocation())), Fade = FMath::GetMappedRangeValueClamped(FVector2f(150.f, 700.f), FVector2f(.15f, .8f), Far);
		const float Loop = FMath::Max(Art.Seconds(Sheet, "Ghost_Drift"), .1f);
		Art.Put(Sheet, FTransform(Turn * FPropArt::Facing(0.f), At), "Ghost_Drift", FMath::Fmod(Clock, Loop), &Memo, Fade);
	}
	Art.End();
}
