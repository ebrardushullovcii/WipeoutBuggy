#include "LittleDustins.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "Dustin.h"
#include "FxField.h"
#include "LootField.h"
#include "MapActors.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "Surprises.h"

namespace
{
	const FLinearColor LittlePink(1.f, 0.07f, 0.32f);
	float Of(const TCHAR* Name) { return ASurprises::Num(Name); }
}

void FLittleDustins::Reset(FRandomStream& Luck)
{
	*this = FLittleDustins();
	Dice.Initialize(Luck.RandRange(1, 1000000));
	Credit = Dice.FRandRange(.2f, .9f);
}

// ---------------------------------------------------------------- when and where

void FLittleDustins::Plan(const ARoundGame& Game)
{
	Rolled = Game.Wave();
	Due.Reset();
	const int32 First = FMath::RoundToInt(Of(TEXT("LittleFirstWave")));
	if (!bOn || Rolled < First || Of(TEXT("LittlePerRound")) <= 0.f) return;
	// So many in a round, evenly, with some luck in when. Late in a round they save up and two come at once.
	Credit += Of(TEXT("LittlePerRound")) / FMath::Max(Game.WaveCount() - First, 1);
	const int32 Two = Rolled >= Of(TEXT("LittleTwoFromWave")) ? 2 : 1;
	if (Credit < Two * Dice.FRandRange(.8f, 1.2f)) return;
	Credit -= Two;
	for (int32 i = 0; i < Two; ++i) Due.Add(Dice.FRandRange(3.f, 18.f));
}

bool FLittleDustins::Come(ARoundGame& Game)
{
	FVector At;
	bool bFound = false;
	// Far from the others that wait, and not where the last ones were. If the map has no such place, a bit closer is fine too.
	for (const float K : { 1.f, .6f, .3f })
	{
		TArray<TPair<FVector2f, float>> Not;
		for (const FOne& O : All) Not.Add({ FVector2f(O.At.X, O.At.Y), 13000.f * K });
		for (const FVector2f& P : Lately) Not.Add({ P, 5000.f * K });
		if (const ASurprises* S = ASurprises::Of(&Game); S && S->Dustin.IsWaiting()) Not.Add({ FVector2f(S->Dustin.Where().X, S->Dustin.Where().Y), 9000.f * K });
		if ((bFound = FDustin::Place(Game, Dice, Not, At))) break;
	}
	if (!bFound) return false;
	FOne& O = All.AddDefaulted_GetRef();
	O.At = At; O.GroundZ = At.Z; O.Left = Of(TEXT("LittleStaySeconds")); O.Yaw = Dice.FRandRange(0.f, 360.f);
	Lately.Add(FVector2f(At.X, At.Y));
	if (Lately.Num() > 4) Lately.RemoveAt(0);
	++Came;
	return true;
}

int32 FLittleDustins::Around(const ARoundGame& Game, const FVector& At)
{
	const double Far = FMath::Square(Of(TEXT("LittleMetres")) * 100.);
	int32 N = 0;
	for (const FXpDrop& D : Game.Stars()) N += D.Fly < 0.f && FVector::DistSquared2D(D.At, At) < Far;
	return N;
}

// ---------------------------------------------------------------- step by step

void FLittleDustins::Suck(ARoundGame& Game, FOne& One)
{
	int32 Count = 0;
	const float Xp = Game.PullStars(One.At, Of(TEXT("LittleMetres")) * 100.f, Count);
	if (!Count) return; // nothing around: it stays until there is
	One.Gone = 0.f;
	++Taken; Stars += Count; Pulled += Xp;
	Game.Noise2D("DustinHop");
	Game.Fx()->Ring(One.At, 1400.f, LittlePink, .6f);
	Game.Fx()->Confetti(One.At + FVector(0, 0, 80), 24);
	SmallTools::Shout(Game, TEXT("Slurp!"), FString::Printf(TEXT("+%d XP from around here"), FMath::Max(FMath::RoundToInt(Xp), 1)));
}

void FLittleDustins::Advance(ARoundGame& Game, float Dt)
{
	const bool bFights = Game.GetPhase() == ERoundPhase::Fighting;
	if (Game.IsOver()) { All.Reset(); Due.Reset(); return; }
	if (bFights && Game.Wave() != Rolled) Plan(Game);
	for (int32 i = Due.Num() - 1; i >= 0; --i) if ((Due[i] -= Dt) < 0.f) { Due.RemoveAtSwap(i); if (bOn) Come(Game); }
	const ABuggyPawn* Car = Game.Car();
	const double Water = ADriveMap::WaterAt(Game.GetWorld());
	for (FOne& O : All)
	{
		const float Was = O.Age;
		O.Age += Dt;
		O.At.Z = FMath::Max(O.GroundZ, Water); // it floats, like the big one, and drops back down when the water recedes
		if (O.Gone >= 0.f) { O.Gone += Dt; continue; }
		if (Was < FallSeconds && O.Age >= FallSeconds) { Game.Noise("DustinLands", O.At); Game.Fx()->Ring(O.At, 420.f, LittlePink, .5f); }
		if (O.Age < FallSeconds) continue;
		if (bFights) O.Left -= Dt; // a break costs no time
		if (!Car || Game.Loot()->IsPicking()) continue;
		const FVector To = Car->GetActorLocation() - O.At;
		O.Yaw += FMath::FindDeltaAngleDegrees(O.Yaw, float(To.Rotation().Yaw)) * FMath::Min(Dt * 4.f, 1.f);
		// The same reach as for a chest.
		if (To.Size2D() < 500. + 60. * (Car->GetSize() - 1.f) && FMath::Abs(To.Z) < 420.) Suck(Game, O);
	}
	All.RemoveAll([](const FOne& O) { return O.Gone > SuckSeconds + LeaveSeconds || (O.Gone < 0.f && O.Left <= -LeaveSeconds); });
}

void FLittleDustins::Draw(ARoundGame& Game, FPropArt& Art)
{
	AFxField* Fx = Game.Fx();
	const float Clock = Game.Crowd()->Clock(), Big = 2.1f * FMath::Max(Of(TEXT("LittleSize")), .1f);
	const bool bArt = Art.Has("Dustin");
	for (FOne& O : All)
	{
		const float Leaves = O.Gone >= 0.f ? FMath::Clamp((O.Gone - SuckSeconds) / LeaveSeconds, 0.f, 1.f) : FMath::Clamp(-O.Left / LeaveSeconds, 0.f, 1.f);
		const float A = FMath::Min(O.Age / FallSeconds, 1.f), Size = Big * (1.f - Leaves) * (O.Gone >= 0.f ? 1.f + .12f * FMath::Sin(O.Gone * 30.f) : 1.f);
		if (Size <= .02f) continue;
		const FTransform At(FPropArt::Facing(O.Yaw), O.At + FVector(0, 0, 2000.f * (1.f - A * A)), FVector(Size));
		if (bArt) Art.Put("Dustin", At, O.Gone >= 0.f ? FName("Dustin_Suck_Loop") : FName("Dustin_Idle"), O.Age * (O.Left < 10.f ? 2.f : 1.f), &O.Memo, 1.f, 0.f);
		else Fx->Star(At.GetLocation() + FVector(0, 0, 90), Clock * 160.f, 2.f * Size, true);
		if (O.Gone >= 0.f || A < 1.f) continue;
		// A short pink light, much lower than the big one's, that burns down with its time.
		const double Eye = Game.Car() ? FVector::Dist2D(O.At, Game.Car()->GetActorLocation()) : 0.;
		const float Share = FMath::Clamp(O.Left / FMath::Max(Of(TEXT("LittleStaySeconds")), 1.f), 0.f, 1.f);
		Fx->Beam(O.At + FVector(0, 0, 130), O.At + FVector(0, 0, 130 + 1700.f * (.2f + .8f * Share)), FMath::Clamp(float(Eye) / 130.f, 20.f, 130.f), LittlePink, 1.6f);
	}
}

// ---------------------------------------------------------------- F1 and the saved round

void FLittleDustins::PutAhead(ARoundGame& Game)
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car) return;
	const FVector C = Car->GetActorLocation(), F = Car->GetActorForwardVector().GetSafeNormal2D();
	FOne& O = All.AddDefaulted_GetRef();
	O.At = SmallTools::Put(Game, FVector2f(C.X + F.X * 2500., C.Y + F.Y * 2500.), C.Z + 200.f);
	O.GroundZ = O.At.Z;
	O.Left = Of(TEXT("LittleStaySeconds"));
	++Came;
}

FString FLittleDustins::Told(const ARoundGame& Game) const
{
	int32 Waits = 0, Near = 0;
	Each([&](const FOne& O) { ++Waits; Near = FMath::Max(Near, Around(Game, O.At)); });
	return FString::Printf(TEXT("%d wait, up to %d stars around one. %d came, %d taken, %d XP"), Waits, Near, Came, Taken, FMath::RoundToInt(Pulled));
}

void FLittleDustins::Save(FJsonObject& Into) const
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("dice"), Dice.GetCurrentSeed()); O->SetNumberField(TEXT("rolled"), Rolled); O->SetNumberField(TEXT("credit"), Credit);
	TArray<TSharedPtr<FJsonValue>> List, Later;
	for (const FOne& One : All) if (One.Gone < 0.f && One.Left > 0.f)
	{
		const TSharedRef<FJsonObject> X = MakeShared<FJsonObject>();
		X->SetNumberField(TEXT("x"), FMath::RoundToInt(One.At.X)); X->SetNumberField(TEXT("y"), FMath::RoundToInt(One.At.Y)); X->SetNumberField(TEXT("z"), FMath::RoundToInt(One.GroundZ)); X->SetNumberField(TEXT("left"), One.Left);
		List.Add(MakeShared<FJsonValueObject>(X));
	}
	for (const float T : Due) Later.Add(MakeShared<FJsonValueNumber>(T));
	O->SetArrayField(TEXT("waiting"), List); O->SetArrayField(TEXT("due"), Later);
	Into.SetObjectField(TEXT("littleDustins"), O);
}

void FLittleDustins::Load(const FJsonObject& From)
{
	const TSharedPtr<FJsonObject>* Found = nullptr;
	if (!From.TryGetObjectField(TEXT("littleDustins"), Found) || !Found || !Found->IsValid()) return; // a round from before them
	const FJsonObject& O = **Found;
	const auto Read = [](const FJsonObject& X, const TCHAR* Field, double Least, double Most) { double V = 0.; return X.TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : Least; };
	Dice.Initialize((int32)FMath::RoundToInt64(Read(O, TEXT("dice"), double(MIN_int32), double(MAX_int32))));
	Rolled = FMath::RoundToInt32(Read(O, TEXT("rolled"), 0., 100000.)); Credit = float(Read(O, TEXT("credit"), 0., 10.));
	All.Reset(); Due.Reset();
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (O.TryGetArrayField(TEXT("waiting"), List)) for (const TSharedPtr<FJsonValue>& V : *List)
	{
		const TSharedPtr<FJsonObject>* X = nullptr;
		if (All.Num() >= 4 || !V || !V->TryGetObject(X) || !X || !X->IsValid()) continue;
		FOne& One = All.AddDefaulted_GetRef();
		One.At = FVector(Read(**X, TEXT("x"), -1000000., 1000000.), Read(**X, TEXT("y"), -1000000., 1000000.), Read(**X, TEXT("z"), -100000., 100000.));
		One.GroundZ = One.At.Z;
		One.Left = float(Read(**X, TEXT("left"), 1., 1000.)); One.Age = FallSeconds;
	}
	if (O.TryGetArrayField(TEXT("due"), List)) for (const TSharedPtr<FJsonValue>& V : *List) if (double T = 0.; Due.Num() < 4 && V && V->TryGetNumber(T) && FMath::IsFinite(T)) Due.Add(float(FMath::Clamp(T, 0., 60.)));
}
