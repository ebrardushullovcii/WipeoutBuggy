#include "SmallSurprises.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Dom/JsonObject.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MapKeep.h"
#include "RoundGame.h"
#include "SmallShapes.h"
#include "Surprises.h"
#include "TowerActor.h"

// ---------------------------------------------------------------- tools

namespace SmallTools
{
	float Num(const TCHAR* Name) { return ASurprises::Num(Name); }
	float Smooth(float V) { V = FMath::Clamp(V, 0.f, 1.f); return V * V * (3.f - 2.f * V); }
	FVector2f Way(float Degrees) { const float A = FMath::DegreesToRadians(Degrees); return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
	FVector2f Flat(const FVector& At) { return FVector2f((float)At.X, (float)At.Y); }
	FVector Raise(const FVector2f& At, double Z) { return FVector(At.X, At.Y, Z); }
	bool IsNormal(const FSurfer& S) { return !S.bDead && !S.bOurs && !S.Info->bBoss && !S.Info->bFlies && !S.Info->bHuntsCar; }
	bool IsFree(const FSurfer& S) { return ACrowd::IsWalking(S) || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower || S.Mood == ESurferMood::Chase; }
	FSurfer* Find(const ARoundGame& Game, int32 Id) { return Game.Crowd()->Find(Id, true); }

	FVector Put(const ARoundGame& Game, const FVector2f& At, float FromZ)
	{
		return FVector(At.X, At.Y, FMath::Max((double)Game.Arms()->Floor(At, FromZ), ADriveMap::WaterAt(Game.GetWorld())));
	}

	FQuat Leaning(const ARoundGame& Game, const FVector& At, float Wide)
	{
		const AArsenal& Arms = *Game.Arms();
		const FVector2f P = Flat(At);
		const float Z = (float)At.Z, X = Arms.Floor(P + FVector2f(Wide, 0), Z) - Arms.Floor(P - FVector2f(Wide, 0), Z), Y = Arms.Floor(P + FVector2f(0, Wide), Z) - Arms.Floor(P - FVector2f(0, Wide), Z);
		// Beside a wall the difference is huge. Then it lies flat instead of standing up.
		const FVector Up = FMath::Abs(X) > 2.f * Wide || FMath::Abs(Y) > 2.f * Wide ? FVector::UpVector : FVector(-X, -Y, 2.f * Wide).GetSafeNormal();
		return FQuat::FindBetweenNormals(FVector::UpVector, Up);
	}

	bool BesideRoad(const ARoundGame& Game, float Side, FVector& At, float& Yaw)
	{
		const TArray<FRoad>& Roads = Game.Map().Roads;
		const ABuggyPawn* Car = Game.Car();
		const FVector2f From = Car ? Flat(Car->GetActorLocation() + Car->GetActorForwardVector() * 1500.) : Game.Map().Tank;
		const float FromZ = Car ? (float)Car->GetActorLocation().Z + 200.f : 1500.f;
		float Best = 1e12f;
		for (int32 r = 0; r < FMath::Min(Game.RoadsOpen(), Roads.Num()); ++r)
		{
			const FRoad& R = Roads[r];
			const float Here = R.Closest(From);
			for (float Along = Here - 40.f; Along <= Here + 40.f; Along += 5.f)
			{
				if (Along < 10.f || Along > R.Length() - 30.f) continue;
				for (const float Way : { -1.f, 1.f })
				{
					const FVector2f P = R.At(Along, Side * Way), Middle = R.At(Along);
					const float Far = FVector2f::DistSquared(P, From);
					if (Far >= Best || Far < FMath::Square(700.f) || !Game.Crowd()->Grid.CanWalk(P)) continue;
					const FVector Ground = Put(Game, P, FromZ), Road = Put(Game, Middle, FromZ);
					if (FMath::Abs(Ground.Z - Road.Z) > 160.) continue;
					bool bFree = true;
					for (const ATowerActor* T : Game.AllTowers()) bFree &= !T || FVector::Dist2D(T->GetActorLocation(), Ground) > 700.;
					if (!bFree) continue;
					Best = Far; At = Ground;
					Yaw = FMath::RadiansToDegrees(FMath::Atan2(Middle.Y - P.Y, Middle.X - P.X));
				}
			}
		}
		return Best < 1e12f;
	}

	void Shout(ARoundGame& Game, const TCHAR* Text, const FString& Worth)
	{
		Game.News.Trick = Game.Crowd()->Clock();
		Game.News.TrickText = Text;
		Game.News.TrickWorth = Worth;
	}

	const FRandomStream& Luck(const ARoundGame& Game)
	{
		if (ASurprises* S = ASurprises::Of(&Game)) return S->Luck();
		return Game.Luck();
	}
}

// ---------------------------------------------------------------- the animals' parts

void FWildParts::Set(std::initializer_list<FName> Needed, FName Clip)
{
	Parts.Reset();
	for (const FName N : Needed)
	{
		FPart& P = Parts.AddDefaulted_GetRef();
		P.Name = N;
		P.Pose.Play(Clip, 0.f);
	}
}

void FWildParts::Play(FName Clip, float BlendSeconds) { for (FPart& P : Parts) P.Pose.Play(Clip, BlendSeconds); }

void FWildParts::Draw(const ARoundGame& Game, FWildArt& Wild, const FTransform& At, float Fade)
{
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(&Game, 0);
	const double Far = Cam ? FVector::Dist(Cam->GetCameraLocation(), At.GetLocation()) : 0.;
	const int32 Level = Far < 1500. ? 0 : Far < 4000. ? 1 : Far < 9000. ? 2 : 3;
	for (FPart& P : Parts)
	{
		Wild.Put(P.Name, At, Level, P.Pose, Fade);
		Wild.Remember(P.Name, At, P.Pose);
	}
}

// ---------------------------------------------------------------- the clock

FSmallSurprises::FSmallSurprises()
{
	All[(int32)ESmall::Lunch] = MakeLunchBreak();
	All[(int32)ESmall::Gulls] = MakeGullHeist();
	All[(int32)ESmall::Mirage] = MakeMirage();
	All[(int32)ESmall::Derby] = MakeTumbleweedDerby();
	All[(int32)ESmall::Inspection] = MakeSafetyInspection();
	All[(int32)ESmall::Burps] = MakePlugholeBurps();
	All[(int32)ESmall::Mice] = MakeCraterMice();
	All[(int32)ESmall::Cow] = MakeReturnToSender();
	All[(int32)ESmall::Soup] = MakeSoupToGo();
	All[(int32)ESmall::Goose] = MakeGooseControl();
	All[(int32)ESmall::Towels] = MakeReserved();
	All[(int32)ESmall::Ducks] = MakeAbandonPool();
	All[(int32)ESmall::Butter] = MakeHotButtered();
	All[(int32)ESmall::Boards] = MakeBoardingDenied();
	All[(int32)ESmall::Floss] = MakeMintCondition();
	All[(int32)ESmall::Lift] = MakeLooseChange();
}

FSmallSurprises::~FSmallSurprises() = default;

const TCHAR* FSmallSurprises::Title(ESmall Which) const { return All[(int32)Which]->Title(); }

void FSmallSurprises::Reset(ARoundGame& Game, FRandomStream& Luck)
{
	// The new round has begun already, so it doesn't look over. Whatever the one that was running still owed stays with the old round.
	{ const TGuardValue<bool> Gone(FSmallSurprise::bRoundGone, true); End(Game); }
	Done = LastWave = RunningWave = 0; RunningWaveStarted = -1000.0; AskIn = 0.f;
	bSwapped = Luck.FRand() < 0.5f;
	Host = ASurprises::Of(&Game);
	bPrepared = false;
}

void FSmallSurprises::End(ARoundGame& Game)
{
	FSmallSurprise* It = Now();
	Running = ESmall::Num; // first, because stopping one may ask who is running
	RunningWave = 0; RunningWaveStarted = -1000.0;
	if (It) It->Stop(Game);
}

ESmall FSmallSurprises::Turn(const ARoundGame& Game, int32 Time) const
{
	// This map's two, in the order of the list. A map that has only one so far gets it the first time.
	ESmall Mine[2] = { ESmall::Num, ESmall::Num };
	int32 Count = 0;
	for (int32 i = 0; i < (int32)ESmall::Num && Count < 2; ++i) if (All[i]->Map() == Game.MapName()) Mine[Count++] = ESmall(i);
	if (Count < 2) return Time == 0 ? Mine[0] : ESmall::Num;
	return Mine[(Time == 1) != bSwapped ? 1 : 0];
}

bool FSmallSurprises::Fits(const ARoundGame& Game) const
{
	if (Game.GetPhase() != ERoundPhase::Fighting) return false;
	const int32 Wave = Game.Wave();
	return Wave != LastWave && Wave >= FMath::RoundToInt(SmallTools::Num(Done ? TEXT("SmallSecondWave") : TEXT("SmallFirstWave"))) && ASurprises::IsQuietWave(Game)
		&& Game.Crowd()->Clock() >= Game.News.WaveStarted + SmallTools::Num(TEXT("SmallStartSeconds"));
}

void FSmallSurprises::Advance(ARoundGame& Game, float Dt)
{
	HatShare = 1.f - FMath::Clamp(SmallTools::Num(TEXT("InspectionHelps")), 0.f, 1.f);
	if (FSmallSurprise* It = Now())
	{
		if (Game.GetPhase() != ERoundPhase::Fighting || Game.Wave() != RunningWave || Game.News.WaveStarted != RunningWaveStarted || !It->Step(Game, Dt)) End(Game);
		return;
	}
	if (!bOn || Done > 1 || !Fits(Game)) return;
	const ESmall Next = Turn(Game, Done);
	if (Next == ESmall::Num) return;
	if (!On[(int32)Next]) { ++Done; return; }
	if (!bPrepared) return;
	// One that has no models yet is skipped, and the other one still gets its wave.
	if (!bArt[(int32)Next]) { ++Done; return; }
	AskIn -= Dt;
	if (AskIn > 0.f) return;
	AskIn = 0.5f;
	if (!All[(int32)Next]->Start(Game, false)) return;
	Running = Next;
	LastWave = RunningWave = Game.Wave();
	RunningWaveStarted = Game.News.WaveStarted;
	++Done;
}

void FSmallSurprises::Prepare(ARoundGame& Game, FPropArt& Art)
{
	// The lists of models don't change during a round, and asking all of them in every picture adds up.
	if (bPrepared) return;
	bPrepared = true;
	if (!bWildAsked && Host.IsValid()) { bWildAsked = true; bWild = Wild.Setup(Host.Get()); }
	for (int32 i = 0; i < (int32)ESmall::Num; ++i)
	{
		FSmallSurprise& It = *All[i];
		const bool bHere = It.Map() == Game.MapName();
		const bool bHas = (bWild || !It.UsesWild()) && It.HasArt(Art, Wild);
		// Loaded early in the round, so nothing is missing when it starts.
		if (bHas && !bArt[i] && bHere) It.Need(Art, Wild);
		// One whose models aren't imported yet is made of plain shapes, if it knows how. Their meshes are made now and not when it starts.
		bStandIn[i] = It.CanStandIn() && (!bHas || FSmallShapes::bAlways);
		if ((bStandIn[i] || It.NeedsShapes()) && bHere) MakeShapes();
		bArt[i] = bHas || bStandIn[i];
	}
	for (int32 i = 0; i < (int32)ESmall::Num; ++i) { All[i]->Toys = Shapes.Get(); All[i]->bPlain = bStandIn[i]; }
}

void FSmallSurprises::MakeShapes()
{
	if (Shapes || !Host.IsValid()) return;
	Shapes = MakeUnique<FSmallShapes>();
	Shapes->Setup(Host.Get());
}

void FSmallSurprises::Draw(ARoundGame& Game, FPropArt& Art)
{
	Prepare(Game, Art);
	FSmallSurprise* It = Now();
	// The shapes sleep until one runs, and again once the last of them is put away.
	const bool bShapes = Shapes && (It || Shapes->IsAwake());
	if (bWild) Wild.Begin();
	if (bShapes) Shapes->Begin();
	if (It && (bWild || !It->UsesWild())) It->Draw(Game, Art, Wild);
	if (bShapes) Shapes->End();
	if (bWild) Wild.End();
}

bool FSmallSurprises::Points(FVector& At) const
{
	const FSmallSurprise* It = Now();
	return It && (It->CanStandIn() ? bArrowNew : bArrow) && It->Points(At);
}

const TCHAR* FSmallSurprises::PointsText() const { const FSmallSurprise* It = Now(); return It ? It->PointsText() : TEXT(""); }

// ---------------------------------------------------------------- the saved round

bool FSmallSurprises::KeepActive(ARoundGame& Game, FMapKeep& K)
{
	if (Game.GetPhase() != ERoundPhase::Fighting) return false;
	int32 Which = int32(Running);
	K(TEXT("which"), Which, 0, int32(ESmall::Num));
	if (Which >= int32(ESmall::Num) || !All[Which] || All[Which]->Map() != Game.MapName()) return false;
	if (K.Reads())
	{
		Prepare(Game, Game.Arms()->Art());
		if (!bArt[Which]) return false;
	}
	if (!All[Which]->KeepActive(Game, K)) return false;
	if (K.Reads())
	{
		Running = ESmall(Which);
		RunningWave = Game.Wave();
		RunningWaveStarted = Game.News.WaveStarted;
	}
	return true;
}

void FSmallSurprises::Save(FJsonObject& Into) const
{
	Into.SetNumberField(TEXT("smallAskIn"), AskIn);
	Into.SetNumberField(TEXT("smallDone"), Done);
	Into.SetNumberField(TEXT("smallWave"), LastWave);
	Into.SetBoolField(TEXT("smallSwapped"), bSwapped);
}

void FSmallSurprises::Load(const FJsonObject& From)
{
	double V = 0.0;
	if (From.TryGetNumberField(TEXT("smallAskIn"), V) && FMath::IsFinite(V)) AskIn = float(FMath::Clamp(V, -1., .5));
	if (From.TryGetNumberField(TEXT("smallDone"), V) && FMath::IsFinite(V)) Done = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 2.0));
	if (From.TryGetNumberField(TEXT("smallWave"), V) && FMath::IsFinite(V)) LastWave = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 1e6));
	From.TryGetBoolField(TEXT("smallSwapped"), bSwapped);
}

// ---------------------------------------------------------------- for the F1 menu

FString FSmallSurprises::StartNow(ARoundGame& Game, ESmall Which)
{
	const int32 i = (int32)Which;
	if (!bArt[i]) return TEXT("Its models aren't imported yet");
	if (Game.IsOver()) return TEXT("The round is over");
	if (Game.GetPhase() != ERoundPhase::Fighting) return TEXT("Start a wave first");
	End(Game);
	// The switch for plain shapes on the F1 menu counts from the next start on.
	if (All[i]->CanStandIn()) bStandIn[i] = FSmallShapes::bAlways || !All[i]->HasArt(Game.Arms()->Art(), Wild);
	All[i]->bPlain = bStandIn[i];
	// From the menu it also runs on a map that isn't its own, where nobody made its shapes ahead.
	if (bStandIn[i] || All[i]->NeedsShapes()) { MakeShapes(); All[i]->Toys = Shapes.Get(); }
	if (!bStandIn[i]) All[i]->Need(Game.Arms()->Art(), Wild);
	if (!All[i]->Start(Game, true)) return All[i]->Map() == Game.MapName() ? FString(TEXT("Not possible right now")) : FString::Printf(TEXT("Only on this map: %s"), *All[i]->Map().ToString());
	Running = Which;
	RunningWave = Game.Wave();
	RunningWaveStarted = Game.News.WaveStarted;
	return FString(All[i]->Title()) + TEXT(": here it comes");
}

bool FSmallSurprises::GoTo(ARoundGame& Game, ESmall Which) const
{
	const FSmallSurprise& It = *All[(int32)Which];
	FVector2f At = FVector2f::ZeroVector, Look = FVector2f::ZeroVector;
	if (!Game.Car() || Game.IsOver() || It.Map() != Game.MapName() || !It.Lookout(At, Look)) return false;
	Game.Car()->PlaceAt(FVector(At.X, At.Y, Game.Arms()->Floor(At, 5000.f) + 20.f), FVector(Look.X, Look.Y, 0.));
	return true;
}

bool FSmallSurprises::GoToRunning(ARoundGame& Game) const
{
	const FSmallSurprise* It = Now();
	FVector2f At = FVector2f::ZeroVector, Look = FVector2f::ZeroVector;
	if (!It || !Game.Car() || Game.IsOver() || !It->Lookout(At, Look)) return false;
	Game.Car()->PlaceAt(FVector(At.X, At.Y, Game.Arms()->Floor(At, 5000.f) + 20.f), FVector(Look.X, Look.Y, 0.));
	return true;
}

FString FSmallSurprises::Told(const ARoundGame& Game) const
{
	if (const FSmallSurprise* It = Now()) return FString(It->Title()) + TEXT(" runs");
	const ESmall Next = Turn(Game, Done);
	if (Next == ESmall::Num) return Done > 0 ? TEXT("this map's have had their turn") : TEXT("none on this map");
	if (Done > 1) return TEXT("both had their turn");
	const FString Name = All[(int32)Next]->Title();
	if (!bArt[(int32)Next]) return Name + TEXT(": its models aren't imported yet");
	return FString::Printf(TEXT("next: %s, from wave %d on"), *Name, FMath::Max(FMath::RoundToInt(SmallTools::Num(Done ? TEXT("SmallSecondWave") : TEXT("SmallFirstWave"))), LastWave + 1));
}
