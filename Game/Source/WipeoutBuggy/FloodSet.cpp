#include "FloodSet.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "RoundGame.h"

float FFloodSet::Boards() { return FGameData::bOldNumbers ? 0.f : ARoundGame::Try(BoardsTry, "FloodBoards"); }

bool FFloodSet::IsIn(const ARoundGame& Round, double Now)
{
	if (Boards() <= 0.f || Round.Wave() < Round.Rule("FloodFromWave") || Round.GetPhase() != ERoundPhase::Fighting) return false;
	const float Every = ARoundGame::Try(EveryTry, "FloodSetEvery"), Lasts = ARoundGame::Try(LastsTry, "FloodSetSeconds");
	return Every <= 0.f || FMath::Fmod(Now, double(Every)) < Lasts;
}

float FFloodSet::Reach(const ARoundGame& Round, double Now) { return IsIn(Round, Now) ? ARoundGame::Try(ReachTry, "FloodSetReach") : 0.f; }

bool FFloodSet::IsShielded(const ARoundGame& Round, const FSurfer& S, double Now, bool bTower)
{
	const ABuggyPawn* Car = Round.Car();
	if (Now >= S.BoardUntil || S.bDead || !Car) return false;
	const FVector At = Car->GetActorLocation();
	const float Far = FVector2f::DistSquared(FVector2f(At.X, At.Y), S.Flat());
	return Far >= FMath::Square(ARoundGame::Try(NearTry, "FloodBoardNear") * 100.f) && (!bTower || Far <= FMath::Square(ARoundGame::Try(TowersTry, "FloodBoardTowers") * 100.f));
}

void FFloodSet::Aim(const ARoundGame& Round, TArray<FSurfer*>& List, bool bTower)
{
	if (List.Num() < 2 || Boards() <= 0.f || ARoundGame::Try(AimTry, "FloodBoardAim") <= 0.f || !Round.Crowd()) return;
	const double Now = Round.Crowd()->Clock();
	const auto Safe = [&](const FSurfer* S) { return IsShielded(Round, *S, Now, bTower); };
	if (List.ContainsByPredicate([&](const FSurfer* S) { return !Safe(S); })) List.RemoveAll(Safe);
}

bool FFloodSet::Saves(ACrowd& Crowd, ARoundGame& Round, FSurfer& S, float Damage, const FDamageFrom& From, double Now)
{
	static const FName Ram("Ram");
	const ABuggyPawn* Car = Round.Car();
	if (!S.Info->bCrowd || !From.Item.IsNone() || From.bEnvironment || From.bPlughole || (From.IsCar() && From.Weapon == Ram) || !Car || S.bChestCarrier || S.bRodeToCar) return false; // riders have rules of their own
	const bool bSafe = Now < S.BoardUntil;
	if (!bSafe && (S.BoardUntil > 0. || Damage < S.Health)) return false;
	const FVector At = Car->GetActorLocation();
	const FVector2f To(At.X - S.Pos.X, At.Y - S.Pos.Y);
	if (To.SizeSquared() < FMath::Square(ARoundGame::Try(NearTry, "FloodBoardNear") * 100.f)) return false;
	if (!From.IsCar() && To.SizeSquared() > FMath::Square(ARoundGame::Try(TowersTry, "FloodBoardTowers") * 100.f)) return false;
	if (bSafe)
	{
		// He can't fall yet, but nobody should shoot at him for nothing: every hit makes him hop. Not wet, because that is more than a look: lightning hurts whoever is.
		if (bShown && Now >= S.BoardHop)
		{
			S.BoardHop = Now + .5;
			S.HotUntil = FMath::Max(S.HotUntil, Now + .7);
			Round.Detail("tough_hit", S.Pos, .28f);
			if (AFxField* Fx = Round.Fx()) Fx->Burst(S.Pos + FVector(0, 0, 110), 3, .6f, FLinearColor(1.f, .75f, .2f), FLinearColor(1.f, .97f, .85f), .6f);
		}
		return true;
	}
	// Always the same ones, so a share of them means the same surfers for every weapon.
	if (!IsIn(Round, Now) || (uint32(S.Id) * 2246822519u >> 16) % 1000 >= uint32(Boards() * 1000.f)) return false;
	S.BoardUntil = Now + ARoundGame::Try(SecondsTry, "FloodBoardSeconds");
	S.AngryUntil = FMath::Max(S.AngryUntil, S.BoardUntil + 4.);
	S.CarLeash = FMath::Max(S.CarLeash, 90.f);
	S.Hits *= ARoundGame::Try(HitsTry, "FloodBoardHits");
	Round.FoamPuff(S.Pos, 1.f);
	if (bShown)
	{
		// His surfboard is two surfboards now. Not for everybody when lightning finds thirty at once, the foam does for the others.
		if (Now >= Crowd.NextHalves)
		{
			Crowd.NextHalves = Now + .05;
			if (AArsenal* Arms = Round.Arms()) Arms->Show("HalfBoards", "Half_Fly", FTransform(FRotator(0., S.Look * 360., 0.), S.Pos + FVector(0, 0, 60)), .8f, .25f);
		}
		Round.Noise("saw_hit", S.Pos);
	}
	const FVector2f Off = To.GetSafeNormal() * -260.f;
	Crowd.KnockDown(S, FVector(Off.X, Off.Y, 420.f));
	return true;
}
