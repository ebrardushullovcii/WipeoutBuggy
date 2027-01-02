// The enemies who stop for their job: beachcomber, melon dad, worried mum, cardboard sneak, sandcastle builder and lullaby singer.
#include "SpecialEnemies.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EnemyDress.h"
#include "FxField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

#ifdef WITH_SPECIAL_ENEMIES // from Crowd.h, once docs/newest-enemies/hooks.patch is in
namespace
{
	// Moments in the art's movements, in seconds
	constexpr double GearOn = 33. / 30.;     // frame 34 of Mum_Dress: she claps it on
	constexpr double DropsIn = 47. / 30.;     // frame 48 of Comb_Beep: into the sack
	constexpr double MelonLeaves = 27. / 30., SoundLeaves = 0.75;
	constexpr float TowerSleeps = 55.f / 30.f; // frame 56 of the high note
	constexpr float ThrowSeconds = 60.f / 30.f, DressSeconds = 44.f / 30.f, SpitSeconds = 54.f / 30.f;
	constexpr float TreeHits = 18.f / 30.f;    // just after frame 18, when his tree hits the tank
	constexpr float CastleHalf = 300.f;      // it is 6 by 6 m

	const FName BasicName("Surfer"), GuestName("SmallSurfer");
	const FName Beep("Comb_Beep"), Full("Comb_Full"), Flee("Comb_Flee"), Take("Dad_Take"), Aim("Dad_Aim"), ThrowName("Dad_Throw"), Cheer("Dad_Cheer"), DressName("Mum_Dress"), Spit("Mum_Spit"), Caught("Sneak_Caught"), Freezes("Sneak_Freeze"), Chops("Sneak_Attack"), Shame("Sneak_Shame"), Dig("Build_Dig"), Proud("Build_Proud"), Cry("Build_Cry"), Song("Sing_Song"), High("Sing_High"), Bow("Sing_Bow");

	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
}

// ---------------------------------------------------------------- beachcomber: XP goes into his sack, and home with him

bool FSpecialEnemies::MoveThief(FSurfer& S, FJob& J, float Dt, float Pace, const FVector2f& Away)
{
	const double Now = Crowd->Clock();
	const float Room = Num("SackXp");
	if (J.Shown != Beep || Now >= J.ShownAt + DropsIn) J.SackSeen = J.Sack;
	if (!J.Phase)
	{
		if (J.Shown == Beep)
		{
			// He stands still while he digs it out. Without his own movements he picks it up as he walks.
			const float Digs = Seconds(S, Beep, 0.f);
			if (Now > J.ShownAt + FMath::Max(Digs, 1.f)) Show(J, NAME_None);
			else if (Digs > 0.f && !S.Lure && ACrowd::IsWalking(S)) return Wait(S, Flat(FRotator(0, S.Yaw, 0).Vector()), Away, Dt);
		}
		if (IsRobbed(J) || Now < J.Next) return false;
		J.Next = Now + Num("CollectEvery");
		const float Got = Round->TakeXp(S.Pos, Num("CollectReach") * 100.f, Room - J.Sack);
		if (Got > 0.f)
		{
			J.Sack += Got;
			Round->Noise("ComberScoop", S.Pos);
			Round->Fx()->Burst(S.Pos + FVector(0, 0, 60), 4, 0.5f, FLinearColor(1.f, .8f, .15f), FLinearColor::White, 1.2f);
			if (J.Shown != Beep) Show(J, Beep);
		}
		if (J.Sack < Room) return false;
		// Enough for today. Whatever he was busy with doesn't matter any more.
		Crowd->BackToRoad(S);
		Enter(J, 1, Full);
		Round->Noise("ComberFull", S.Pos);
	}
	if (S.Lure) return false;
	if (J.Phase == 1)
	{
		if (Now < J.Since + Seconds(S, Full, 1.f)) return Wait(S, Crowd->BackFrom(S, 5.f) - S.Flat(), Away, Dt);
		Enter(J, 2, Flee);
		return true;
	}
	// He is going back already, so nobody has to talk him into it.
	S.BackLeft = 0.f; S.WrongUntil = 0; S.AngryUntil = 0;
	const FVector2f To = Crowd->BackFrom(S, 1.5f) - S.Flat();
	const bool bRoad = !Crowd->IsOffRoad(S);
	if (bRoad && To.Size() < 400.f) S.Along = FMath::Max(S.Along - Pace * Dt / 100.f, 0.f);
	Look(S, To, Dt, 8.f);
	Play(S, ESurferClip::Run, 1.4f);
	if (!Step(S, To.GetSafeNormal() * Pace + Away * 0.5f, Dt)) return true;
	J.Ran += Pace * Dt / 100.f;
	if (J.Ran < Num("FleeMeters") && (bRoad ? S.Along > 3.f : To.Size() > 60.f)) return true; // or until there is nowhere left to run
	Round->FoamPuff(S.Pos + FVector(0, 0, 80), 1.4f);
	Crowd->Leave(S, 0.f);
	return true;
}

// ---------------------------------------------------------------- melon dad: stays far away and never misses

bool FSpecialEnemies::MoveThrower(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	const double Now = Crowd->Clock();
	const FVector2f Tank = Round->Map().Tank, ToTank = Tank - S.Flat();
	if (!IsFree(S) || ToTank.Size() > Num("ThrowFrom") * (J.Phase ? 110.f : 100.f)) { if (J.Phase) Enter(J, 0); return false; }
	if (!J.Phase) { Enter(J, 1, Take); J.Next = FMath::Max(J.Next, Now + Seconds(S, Take, 0.f) + 1.); }
	const ABuggyPawn* Car = Round->Car();
	if (J.Phase == 1)
	{
		if (CarBeside(S)) return false;
		if (J.Shown == Take && Now >= J.ShownAt + Seconds(S, Take, 0.f))
		{
			Show(J, Aim);
			Round->Detail("melon_aims", S.Pos, 6.f, true);
		}
		if (Now < J.Next || IsRobbed(J)) return Wait(S, ToTank, Away, Dt);
		J.Next = Now + S.Info->AttackSeconds;
		J.bAtCar = Car && Round->GapToCar(S.Pos) < Num("MelonCarRange") * 100.f && Crowd->Luck().FRand() < Num("MelonCarChance");
		J.Timer = 0.f;
		Enter(J, 2, ThrowName);
	}
	// So that the "hup" and the melon leave together.
	if (J.Phase == 2 && J.Timer <= 0.f && Now >= J.Since + MelonLeaves - SoundLeaves) { J.Timer = 1.f; Round->Noise("MelonThrow", S.Pos); }
	Wait(S, J.Phase == 2 && J.bAtCar && Car ? Flat(Car->GetActorLocation()) - S.Flat() : ToTank, FVector2f::ZeroVector, Dt);
	if (J.Phase == 2 && !J.bDone && Now >= J.Since + MelonLeaves) { J.bDone = true; Throw(S, J); }
	if (J.Phase == 2 && Now >= J.Since + Seconds(S, ThrowName, ThrowSeconds))
	{
		// Now and then he dances instead of taking aim. Both take about as long.
		const float Dance = Seconds(S, Cheer, 0.f);
		if (!J.bAtCar && Dance > 0.f && Crowd->Luck().FRand() < 0.25f && Now + Dance < J.Next + 0.4) { Enter(J, 3, Cheer); Round->Noise("MelonCheer", S.Pos); } else Enter(J, 1, Aim);
	}
	else if (J.Phase == 3 && Now >= J.Since + Seconds(S, Cheer, 0.f)) Enter(J, 1, Aim);
	return true;
}

void FSpecialEnemies::Throw(FSurfer& S, const FJob& J)
{
	const ABuggyPawn* Car = Round->Car();
	const bool bAtCar = J.bAtCar && Car;
	const FVector2f Tank = Round->Map().Tank;
	FVector To;
	if (bAtCar) { const FVector C = Car->GetActorLocation(); To = FVector(C.X, C.Y, Crowd->Ground(Flat(C), C.Z)); }
	else { const FVector2f Side = Tank + (S.Flat() - Tank).GetSafeNormal() * 1000.f; To = FVector(Side.X, Side.Y, Crowd->Ground(Tank + (S.Flat() - Tank).GetSafeNormal() * 1600.f, S.Pos.Z) + 700.f); }
	Melons.Add({ S.Pos + (FRotator(0, S.Yaw, 0).Vector() * 74. + FVector(0, 0, 196)) * S.Size, To, 0.f, FMath::Max(Num("MelonFlight"), 0.2f), (bAtCar ? S.Info->CarDamage : S.Info->TankDamage) * Crowd->Force(S), bAtCar, S.Info->Name });
	Round->Noise("MelonFlies", S.Pos);
}

void FSpecialEnemies::FlyMelons(float Dt)
{
	for (int32 i = Melons.Num() - 1; i >= 0; --i)
	{
		if ((Melons[i].Time += Dt) < Melons[i].Flight) continue;
		const FMelon M = Melons[i];
		Melons.RemoveAtSwap(i);
		Round->Fx()->Burst(M.To + FVector(0, 0, 40), 18, 1.f, FLinearColor(.9f, .06f, .1f), FLinearColor(.05f, .4f, .06f), 0.2f);
		// On the tank it sticks to the wall for a moment, before anyone wonders why nothing falls down.
		const float Yaw = FMath::FRandRange(0.f, 360.f);
		if (M.bAtCar) ShowOnce(Local(TEXT("MelonSplat")), "Splat", M.To, Yaw, 6.f);
		else if (const FName Splat = Local(TEXT("MelonSplat")); Props.Has(Splat)) Shows.Add({ Splat, "Splat", FTransform(FQuat(FRotator(-90., (M.From - M.To).Rotation().Yaw, 0)), M.To), Crowd->Clock(), 1.6f });
		if (M.bAtCar)
		{
			Round->Noise("MelonLands", M.To);
			const ABuggyPawn* Car = Round->Car();
			if (Car && Round->GapToCar(M.To) <= Num("MelonRadius") * 100.f && FMath::Abs(Car->GetActorLocation().Z - M.To.Z) < 300.) Round->HurtCar(M.Damage, M.Who.ToString());
			continue;
		}
		Round->Noise("MelonTank", M.To);
		Round->HurtTank(M.Damage, M.To, M.Who.ToString());
		Round->News.TankHitFrom = M.From; // so the screen points at him and not at the tank
	}
}

// ---------------------------------------------------------------- worried mum: nobody surfs without armbands

TArray<FSurfer*> FSpecialEnemies::Needy(const FSurfer& S, int32 Count) const
{
	const int32 Most = FMath::RoundToInt(Num("GearMost"));
	TArray<FSurfer*> Out = Crowd->Gather(S.Flat(), Num("DressReach") * 100.f);
	Out.RemoveAll([&](const FSurfer* O) { return O->Info->Name != BasicName || O->Kind || O->bWashed || O->Mood == ESurferMood::Fly || Dress->Outfits.FindRef(O->Id) >= Most; });
	const FVector2f At = S.Flat();
	Out.Sort([At](const FSurfer& A, const FSurfer& B) { return FVector2f::DistSquared(A.Flat(), At) < FVector2f::DistSquared(B.Flat(), At); });
	if (Out.Num() > Count) Out.SetNum(FMath::Max(Count, 0));
	return Out;
}

void FSpecialEnemies::HandOut(FSurfer& S)
{
	for (FSurfer* O : Needy(S, FMath::RoundToInt(Num("DressCount"))))
	{
		int32& Step = Dress->Outfits.FindOrAdd(O->Id);
		++Step;
		O->Health += O->MaxHealth * Num("GearHealth");
		Round->Fx()->Burst(O->Pos + FVector(0, 0, 150), 6, 0.5f, Step > 1 ? FLinearColor(.6f, .62f, .66f) : FLinearColor(1.f, .35f, .05f), FLinearColor::White, 0.6f, 500.f);
	}
}

float FSpecialEnemies::Armour(const FSurfer& S) const { return Dress->Outfits.FindRef(S.Id) * Num("GearHealth"); }

void FSpecialEnemies::TakeOffWashed()
{
	if (Dress->Outfits.IsEmpty()) return;
	for (auto It = Dress->Outfits.CreateIterator(); It; ++It)
	{
		FSurfer* S = Crowd->Find(It->Key, true);
		if (!S) { It.RemoveCurrent(); continue; }
		if (!S->bWashed) continue;
		if (It->Value == 1) Round->Detail("tough_off_small", S->Pos, .5f);
		// It floats away, and what it was good for goes with it.
		S->Health = FMath::Min(S->Health, S->MaxHealth);
		Round->FoamPuff(S->Pos + FVector(0, 0, 120), 0.8f);
		It.RemoveCurrent();
	}
}

bool FSpecialEnemies::MoveHelper(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	const double Now = Crowd->Clock();
	const bool bAtTank = S.Mood == ESurferMood::HitTank && !S.bSwinging;
	if (!IsFree(S) && !bAtTank) { if (J.Phase) Enter(J, 0); return false; }
	if (!J.Phase)
	{
		if (CarBeside(S)) return false;
		if (Now >= J.Next && !IsRobbed(J))
		{
			const TArray<FSurfer*> Who = Needy(S, 1);
			if (Who.Num())
			{
				J.Next = Now + Num("DressEvery");
				J.Holds = Dress->Outfits.FindRef(Who[0]->Id) + 1;
				Enter(J, 1, DressName);
				Round->Noise("MumDress", S.Pos);
			}
			else J.Next = Now + 0.5;
		}
		// Everybody gets a clean face too, whether they want it or not.
		else if (bAtTank && S.Clip == ESurferClip::Idle && Dress->Move(S.Info->Name, Spit) && S.Kind && Crowd->Luck().FRand() < Dt * 0.15f) { Enter(J, 2, Spit); Round->Noise("MumSpit", S.Pos); }
		if (!J.Phase) return false;
	}
	if (J.Phase == 1)
	{
		// She turns to the closest one, because she claps it down right in front of her.
		const TArray<FSurfer*> Who = J.bDone ? TArray<FSurfer*>() : Needy(S, 1);
		Wait(S, Who.Num() ? Who[0]->Flat() - S.Flat() : FVector2f::ZeroVector, FVector2f::ZeroVector, Dt);
		if (!J.bDone && Now >= J.Since + GearOn) { J.bDone = true; HandOut(S); }
		const float Takes = Seconds(S, DressName, DressSeconds);
		if (Now >= J.Since + Takes) { J.Behind += Takes; Enter(J, 0); }
		return true;
	}
	if (Now >= J.Since + Seconds(S, Spit, SpitSeconds)) Enter(J, 0);
	return Wait(S, FVector2f::ZeroVector, Away, Dt);
}

// ---------------------------------------------------------------- cardboard sneak: he is a tree

void FSpecialEnemies::Uncover(FSurfer& S, FJob& J, bool bFlies)
{
	if (J.bFound) return;
	J.bFound = J.bHolds = true;
	Round->Noise("SneakCaught", S.Pos);
	// With a model it leaves his hands in the movement itself, and lies there at the end of it.
	const bool bShocked = !bFlies && S.Kind && Dress->Move(S.Info->Name, Caught);
	S.bSwinging = false;
	Enter(J, bFlies ? 2 : 1, bFlies ? FName() : Caught);
	if (!bShocked) DropBoard(S, J, true);
}

void FSpecialEnemies::DropBoard(const FSurfer& S, FJob& J, bool bFlies)
{
	J.bHolds = false;
	const FVector Ahead = FRotator(0, S.Yaw, 0).Vector();
	const FName Board = Local(TEXT("SneakBoard"));
	if (!Props.Has(Board)) { Round->Fx()->Burst(S.Pos + Ahead * 60. + FVector(0, 0, 120), 12, 0.8f, FLinearColor(.42f, .24f, .08f), FLinearColor(.05f, .36f, .06f), 0.1f); return; }
	FShow X;
	X.Piece = Board;
	X.RestHeight = 6.3f * S.Size;
	X.Since = Crowd->Clock();
	X.Seconds = Num("BoardStays");
	// Where the movement leaves it: on its face, 58 cm in front of him.
	const FQuat Upright = FPropArt::Facing(S.Yaw), Down = Upright * FQuat(FVector::XAxisVector, -HALF_PI);
	const float Floor = Crowd->Ground(FVector2f(S.Pos.X, S.Pos.Y), S.Pos.Z);
	X.At = FTransform(bFlies ? Upright : Down, S.Pos + (Ahead * 57.9 + FVector(0, 0, 6.3)) * S.Size, FVector(S.Size));
	if (bFlies)
	{
		X.Speed = FVector(S.Vel.X, S.Vel.Y, 0) * 0.3 + Ahead * 120. + FVector(0, 0, 620.);
		const float Above = FMath::Max((float)S.Pos.Z - Floor, 0.f);
		X.Lands = (620.f + FMath::Sqrt(620.f * 620.f + 3000.f * Above)) / 1500.f;
	}
	Shows.Add(X);
}

bool FSpecialEnemies::MoveSneak(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	const ABuggyPawn* Car = Round->Car();
	const double Now = Crowd->Clock();
	const bool bAtTank = S.Mood == ESurferMood::HitTank;
	if (!J.bFound)
	{
		const float Gap = Car && FMath::Abs(Car->GetActorLocation().Z - S.Pos.Z) < 400. ? Round->GapToCar(S.Pos) : 1e6f;
		if (Gap < Num("FoundWithin") * 100.f) { Uncover(S, J); return true; }
		if (bAtTank && S.bSwinging && S.SwingTime >= TreeHits)
		{
			// He has hit the tank with a tree. He still finishes that, but nobody believes him any more.
			Enter(J, 4, Chops);
			J.ShownAt = Now - S.SwingTime;
			S.bSwinging = false; S.NextAttack = Now + S.Info->AttackSeconds;
		}
		if (J.Phase == 4)
		{
			if (bAtTank && Now < J.ShownAt + Seconds(S, Chops, TreeHits + 0.1f)) return Wait(S, FVector2f::ZeroVector, Away, Dt);
			Uncover(S, J);
			return true;
		}
		if (J.Phase == 3)
		{
			// Standing still, a tree among trees. But he has to look whether you are gone.
			if (IsFree(S) && J.Shown == Freezes && Now < J.Since + Seconds(S, Freezes, 3.f)) return Wait(S, FVector2f::ZeroVector, FVector2f::ZeroVector, Dt);
			J.Next = Now + Num("FreezeEvery");
			Enter(J, 0);
		}
		else if (Gap < Num("FreezeWithin") * 100.f && Now >= J.Next && IsFree(S)) { Enter(J, 3, Freezes); return true; }
		if (!J.Shown.IsNone()) Show(J, NAME_None); // he can move again
		return false;
	}
	if (J.Phase == 1)
	{
		if ((IsFree(S) || bAtTank) && Now < J.Since + Seconds(S, Caught, 0.9f)) return Wait(S, Car ? Flat(Car->GetActorLocation()) - S.Flat() : FVector2f::ZeroVector, Away, Dt);
		if (J.bHolds) DropBoard(S, J, false);
		Enter(J, 2);
	}
	// Both hands are busy, but only while he runs.
	const FName Clip = S.Clip == ESurferClip::Run ? Shame : FName();
	if (J.Shown != Clip) Show(J, Clip);
	return false;
}

// ---------------------------------------------------------------- sandcastle builder: a hotel with one star

bool FSpecialEnemies::MayBuild(const FVector2f& At, float Z) const
{
	const FRoadMap& Map = Round->Map();
	if (FVector2f::Distance(At, Map.Tank) < 3000.f) return false;
	if (Crowd->Ground(At, Z) < ADriveMap::WaterAt(Crowd->GetWorld()) + 20.) return false;
	for (const FTowerSite& T : Map.Sites) if (FVector2f::Distance(Flat(T.Where), At) < 900.f) return false;
	for (const FCastle& C : Castles) if (FVector2f::Distance(Flat(C.At), At) < 900.f) return false;
	// Level all around. That also rules out ramps, and bridges, because the ground ends beside them.
	const float Mid = Crowd->Ground(At, Z);
	if (FMath::Abs(Mid - Z) > 120.f) return false;
	for (int32 i = 0; i < 16; ++i)
	{
		const float A = i * PI / 4.f, R = i < 8 ? CastleHalf : CastleHalf + 200.f;
		if (FMath::Abs(Crowd->Ground(At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R, Z) - Mid) > (i < 8 ? 60.f : 110.f)) return false;
	}
	return true;
}

bool FSpecialEnemies::IsCastle(const FVector2f& At, float Within) const { return Castles.ContainsByPredicate([&](const FCastle& C) { return FVector2f::Distance(Flat(C.At), At) < Within; }); }

FSpecialEnemies::FCastle* FSpecialEnemies::CastleOf(const FSurfer& S) { return Castles.FindByPredicate([&S](const FCastle& C) { return C.Builder == S.Id; }); }

bool FSpecialEnemies::MoveBuilder(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	const double Now = Crowd->Clock();
	if (!IsFree(S)) return false;
	if (!J.Phase)
	{
		if (J.bBuilt || Now < J.Next || IsRobbed(J) || Crowd->LeftToTank(S) > Num("BuildFrom")) return false;
		J.Next = Now + 0.5;
		// Beside the way if there is room, so the others can walk past.
		const FVector2f F = -Crowd->Uphill(S), Side(-F.Y, F.X);
		const float First = S.Id % 2 ? 1.f : -1.f;
		for (const FVector2f& Way : { Side * First * 700.f, Side * First * -700.f, F * 500.f })
		{
			const FVector2f At = S.Flat() + Way;
			if (!MayBuild(At, S.Pos.Z)) continue;
			FCastle& C = Castles.AddDefaulted_GetRef();
			C.At = FVector(At.X, At.Y, Crowd->Ground(At, S.Pos.Z));
			C.Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Way.Y, -Way.X)); // the sign looks at the road
			C.Builder = S.Id; C.Road = S.Road; C.Along = S.Along; C.bOffRoad = Crowd->IsOffRoad(S); C.Gate = S.Gate;
			C.Health = S.MaxHealth / FMath::Max(S.Info->Health, 0.01f); C.Hits = S.Hits;
			J.Timer = 0.f;
			Enter(J, 1);
			break;
		}
		if (!J.Phase) return false;
	}
	if (J.Phase == 1)
	{
		FCastle* C = CastleOf(S);
		if (!C) { Enter(J, 0); return false; }
		if (CarBeside(S)) return false;
		// He digs where he will plant his spade for the photo later: from there his hand reaches the little flag.
		const FVector Spot = C->At + FRotator(0, C->Yaw, 0).Vector() * 345. + FRotator(0, C->Yaw - 90.f, 0).Vector() * 113.;
		const FVector2f To = Flat(Spot) - S.Flat(), Hotel = FVector2f(FRotator(0, C->Yaw + 180.f, 0).Vector().X, FRotator(0, C->Yaw + 180.f, 0).Vector().Y);
		if (To.Size() > 35.f && C->Built <= 0.f)
		{
			Look(S, To, Dt); Play(S, ESurferClip::Run);
			Step(S, To.GetSafeNormal() * S.Info->Speed * 100.f + Away * 0.3f, Dt);
			return true;
		}
		Wait(S, Hotel, FVector2f::ZeroVector, Dt);
		if (IsRobbed(J)) { if (!J.Shown.IsNone()) Show(J, NAME_None); return true; } // no spade
		if (J.Shown != Dig) Show(J, Dig);
		if (!S.Kind) Play(S, ESurferClip::Attack); // looks like digging from far away
		J.Timer += Dt;
		C->Built = FMath::Clamp(J.Timer / FMath::Max(Num("BuildSeconds"), 0.1f), 0.01f, 1.f);
		if (FMath::FRand() < Dt * 3.f) Round->Fx()->Puff(C->At + FVector(FMath::FRandRange(-250.f, 250.f), FMath::FRandRange(-250.f, 250.f), 60.f), 70.f, FLinearColor(.8f, .6f, .35f), 0.5f);
		if (C->Built < 1.f) return true;
		C->Left = FMath::RoundToInt(Num("Guests"));
		C->Next = Now + 2.8;
		C->Opened = Now;
		J.bBuilt = true;
		Enter(J, 2, Proud);
		Round->Noise("BuilderOpens", C->At);
		return true;
	}
	if (Now < J.Since + Seconds(S, J.Phase == 2 ? Proud : Cry, 1.2f)) return Wait(S, FVector2f::ZeroVector, Away, Dt);
	Enter(J, 0);
	return false;
}

void FSpecialEnemies::BreakCastle(const FVector& At, float Yaw, float Way, bool bThrough)
{
	// The pieces fly the way the car was going. The hotel has a movement for each of its four sides, and the rubble grows out of the ground meanwhile.
	const int32 Side = FMath::RoundToInt(FMath::FindDeltaAngleDegrees(Yaw, Way) / 90.f) & 3;
	const FName Falls = Side == 0 ? "Hotel_Break_Front" : Side == 1 ? "Hotel_Break_Right" : Side == 2 ? "Hotel_Break_Back" : "Hotel_Break_Left";
	ShowOnce(Local(TEXT("CastleOpen")), Falls, At, Yaw, 2.f);
	ShowOnce(Local(TEXT("CastleRubble")), Falls, At, Yaw, 9.f);
	Round->Fx()->Burst(At + FVector(0, 0, 120), bThrough ? 34 : 14, bThrough ? 1.8f : 0.8f, FLinearColor(.8f, .58f, .3f), FLinearColor(.65f, .45f, .22f), 0.05f);
	Round->Noise("BuilderBreaks", At, bThrough ? 1.f : 0.5f);
}

void FSpecialEnemies::RunCastles()
{
	const double Now = Crowd->Clock();
	const ABuggyPawn* Car = Round->Car();
	for (int32 i = Castles.Num() - 1; i >= 0; --i)
	{
		const FCastle C = Castles[i];
		// Its builder left without being beaten: Planet Gouda breathed him in, for one. Nobody finishes that heap, so it goes like the heap of a beaten one.
		if (const FSurfer* Digs = C.Built < 1.f ? ById(C.Builder) : nullptr; C.Built < 1.f && (!Digs || Digs->bDead)) { Castles.RemoveAt(i); continue; }
		const bool bThrough = Car && C.Built > 0.1f && Car->GetState().Velocity.Size2D() >= Num("CastleBreaksAt") * 100.f && Round->GapToCar(C.At) < CastleHalf * 0.8f && FMath::Abs(Car->GetActorLocation().Z - C.At.Z) < 450.;
		const bool bOver = C.Built >= 1.f && C.Left <= 0;
		if (bThrough || bOver)
		{
			Castles.RemoveAt(i);
			const float Yaw = bThrough ? (float)Car->GetState().Velocity.Rotation().Yaw : C.Yaw;
			BreakCastle(C.At, C.Yaw, Yaw, bThrough);
			FSurfer* S = bThrough ? ById(C.Builder) : nullptr;
			if (FJob* J = S && !S->bDead ? Find(*S) : nullptr)
			{
				// One castle is all he had the permit for.
				J->bBuilt = true; J->Timer = 0.f;
				if (IsFree(*S) && FVector::Dist2D(S->Pos, C.At) < 3000.) { Enter(*J, 3, Cry); Round->Noise("BuilderCries", S->Pos); } else Enter(*J, 0);
			}
			continue;
		}
		if (C.Left <= 0 || Now < C.Next || Round->IsOver()) continue;
		if (Crowd->Alive() >= FMath::RoundToInt(Num("GuestsBelow"))) { Castles[i].Next = Now + 1.0; continue; }
		Castles[i].Next = Now + Num("GuestEvery");
		--Castles[i].Left;
		Castles[i].Guest = Now;
		Castles[i].Door = (C.Door + 1) % 4;
		FSurfer& G = Crowd->Spawn(GuestName, C.Road, C.Along, 0.f, C.Health, C.Hits);
		// One door after the other, from inside.
		const float Way = C.Yaw + 90.f * C.Door;
		const FVector Door = C.At + FRotator(0, Way, 0).Vector() * 140.;
		G.Pos = G.Was = FVector(Door.X, Door.Y, Crowd->Ground(Flat(Door), C.At.Z));
		G.Yaw = G.WasYaw = Way;
		if (C.bOffRoad) { G.bFree = true; G.LeaveAt = 0.f; G.Gate = C.Gate; }
		Crowd->WalkOn(G);
		Round->FoamPuff(G.Pos, 0.6f);
		Round->Noise("BuilderGuest", Door);
	}
}

// ---------------------------------------------------------------- lullaby singer: good night, tower

bool FSpecialEnemies::CanSleep(const ATowerActor& T) const
{
	if (T.IsKnockedOut() || Naps.ContainsByPredicate([&T](const FNap& N) { return N.Who.Get() == &T; })) return false;
	// A tower the car stands beside would wake in the same moment, so nobody sings for it.
	if (Round && Round->Car() && Round->GapToCar(T.GetActorLocation()) < Num("WakeWithin") * 100.f) return false;
	for (const TPair<int32, FJob>& J : Jobs) if (J.Value.Is == ESpecialJob::Singer && J.Value.Phase == 1 && J.Value.Tower.Get() == &T) return false;
	return true;
}

bool FSpecialEnemies::Sleeps(const ATowerActor& T) const
{
	if (Crowd && Crowd->Fresh.Quiets(T)) return true; // packed into a suitcase, or its ears still ring
	return Snores(T);
}

bool FSpecialEnemies::Snores(const ATowerActor& T) const
{
	const double Now = Crowd ? Crowd->Clock() : 0;
	const ATowerActor* Whole = Round ? MergedTowers::Whole(*Round, T) : nullptr;
	return Naps.ContainsByPredicate([&](const FNap& N) { return (N.Who.Get() == &T || (Whole && N.Who.Get() == Whole)) && Now < N.Until; });
}

bool FSpecialEnemies::MoveSinger(FSurfer& S, FJob& J, float Dt, const FVector2f& Away)
{
	const double Now = Crowd->Clock();
	if (!IsFree(S)) { if (J.Phase) { J.Timer = 0.f; Enter(J, 0); } return false; }
	if (!J.Phase)
	{
		if (IsRobbed(J) || Now < J.Next) return false;
		J.Next = Now + 0.25;
		double Least = FMath::Square((double)Num("SingWithin") * 100.);
		ATowerActor* Best = nullptr;
		for (ATowerActor* T : Round->AllTowers())
		{
			if (!T || MergedTowers::Whole(*Round, *T)) continue; // she sings to the whole tower
			const double D = FVector::DistSquared2D(T->GetActorLocation(), S.Pos);
			if (D < Least && CanSleep(*T)) { Least = D; Best = T; }
		}
		if (!Best) return false;
		J.Tower = Best; J.Timer = 0.f;
		Enter(J, 1, Song);
		Round->Noise("LullabySong", S.Pos);
	}
	const ATowerActor* T = J.Tower.Get();
	if (J.Phase == 1)
	{
		if (!T || T->IsKnockedOut()) { Enter(J, 0); return false; }
		if (CarBeside(S)) return false;
		Wait(S, Flat(T->GetActorLocation()) - S.Flat(), Away, Dt);
		J.Timer += Dt;
		const float Whole = Num("SingSeconds");
		// The long high note ends when the tower falls asleep.
		if (!J.bDone && J.Timer >= Whole - TowerSleeps) { J.bDone = true; if (S.Kind && Dress->Move(S.Info->Name, High)) Show(J, High); }
		if (J.Timer < Whole) return true;
		// The car came beside the tower during the song: it stays awake, and he walks on without a bow.
		if (Round->Car() && Round->GapToCar(T->GetActorLocation()) < Num("WakeWithin") * 100.f) { J.Timer = 0.f; Enter(J, 0); return false; }
		FNap& N = Naps.AddDefaulted_GetRef();
		N.Who = J.Tower;
		N.Since = Now;
		N.Until = Now + Num("SleepSeconds");
		N.AwakeUntil = N.Until + Num("AwakeSeconds");
		PlaceCap(N, *T);
		Round->Noise("LullabySleeps", N.Top);
		// He holds the note to its end, and only then he bows.
		J.Phase = 2; J.Since = Now;
		if (J.Shown != High) Show(J, Bow);
		return true;
	}
	if (J.Shown == High)
	{
		if (Now >= J.ShownAt + Seconds(S, High, 0.f)) { J.Since = Now; Show(J, Bow); }
		return Wait(S, T ? Flat(T->GetActorLocation()) - S.Flat() : FVector2f::ZeroVector, Away, Dt);
	}
	if (Now < J.Since + Seconds(S, Bow, 0.6f)) return Wait(S, T ? Flat(T->GetActorLocation()) - S.Flat() : FVector2f::ZeroVector, Away, Dt);
	Enter(J, 0);
	return false;
}

void FSpecialEnemies::PlaceCap(FNap& N, const ATowerActor& T)
{
	// From art/lullaby-singer/nightcap-places.json: x, y and z in the tower's art, in metres, how big and how far it leans forward. Path 0 is for the plain tower. An upgrade counts until the next one on its path.
	struct FCap { const TCHAR* Tower; int32 Path, Tier; float X, Y, Z, Size, Lean; };
	static const FCap Caps[] = {
		{ TEXT("WaterCannon"), 0, 0, 0, .9f, 13.55f, 1.75f, 0 }, { TEXT("WaterCannon"), 2, 5, 0, .5f, 17.3f, 1.75f, 0 }, { TEXT("WaterCannon"), 2, 6, 0, 0, 22.2f, 2.f, 0 },
		{ TEXT("Freezer"), 0, 0, 0, .15f, 13.f, 2.15f, 6 }, { TEXT("Freezer"), 1, 6, 0, -1.1f, 21.4f, 2.2f, 0 },
		{ TEXT("GiantFan"), 0, 0, 0, -.8f, 14.1f, 2.05f, 13 }, { TEXT("GiantFan"), 1, 6, 0, .3f, 18.9f, 2.4f, 0 }, { TEXT("GiantFan"), 2, 6, 0, -.2f, 19.7f, 2.2f, 0 },
		{ TEXT("LightningTower"), 0, 0, 0, -.05f, 12.2f, 2.6f, 13 }, { TEXT("LightningTower"), 1, 3, 0, 0, 15.1f, 2.6f, 0 }, { TEXT("LightningTower"), 1, 5, 0, 0, 17.4f, 2.4f, 0 }, { TEXT("LightningTower"), 1, 6, 0, 0, 21.9f, 1.9f, 0 },
		{ TEXT("Decoy"), 0, 0, 0, 0, 11.7f, 3.3f, 0 }, { TEXT("Decoy"), 1, 4, 0, -.95f, 23.9f, 3.f, 0 }, { TEXT("Decoy"), 1, 6, 0, -.4f, 23.f, 2.7f, 0 },
		{ TEXT("RampTower"), 0, 0, 0, .2f, 15.4f, 1.6f, 0 },
		{ TEXT("Lighthouse"), 0, 0, 0, .15f, 15.75f, 2.35f, 6 }, { TEXT("Lighthouse"), 1, 6, 0, 0, 18.7f, 2.2f, 0 }, { TEXT("Lighthouse"), 2, 3, 0, -.6f, 18.8f, 2.3f, 0 }, { TEXT("Lighthouse"), 2, 6, 0, .15f, 15.75f, 2.35f, 6 },
		{ TEXT("Whirlpool"), 0, 0, 0, -.1f, 11.75f, 1.95f, 17 }, { TEXT("Whirlpool"), 1, 3, 0, 2.95f, 16.2f, 2.4f, 0 }, { TEXT("Whirlpool"), 1, 6, 0, 1.6f, 17.4f, 2.4f, 0 }, { TEXT("Whirlpool"), 2, 6, -.1f, .4f, 14.6f, 2.1f, 17 },
		{ TEXT("LifeguardPost"), 0, 0, 0, 0, 14.95f, 1.6f, 0 }, { TEXT("LifeguardPost"), 2, 6, 0, -.1f, 21.6f, 1.7f, 0 },
		{ TEXT("ShirtCannon"), 0, 0, 0, -.54f, 14.89f, 1.6f, -19 }, // on his visor, from his model's guide
		{ TEXT("Signpost"), 0, 0, 0, -.05f, 8.55f, 1.1f, 4 }, { TEXT("Signpost"), 2, 6, 0, -.05f, 13.15f, 1.1f, 4 }, // the tusk goes through the cap
		{ TEXT("HermitCrab"), 0, 0, -2.06f, -2.84f, 7.69f, 1.2f, -6 }, { TEXT("HermitCrab"), 1, 6, -3.2f, -2.84f, 7.32f, 1.2f, -6 }, // on his right eye. He sits down to sleep
		{ TEXT("Bank"), 0, 0, -1.76f, -3.83f, 10.2f, 1.05f, 0 }, { TEXT("Bank"), 1, 3, -1.72f, -2.76f, 11.8f, 1.05f, 0 }, { TEXT("Bank"), 1, 6, -1.03f, -1.11f, 22.45f, .65f, 0 }, { TEXT("Bank"), 2, 3, -1.76f, -3.83f, 13.45f, 1.05f, 0 }, { TEXT("Bank"), 2, 6, -1.09f, -3.97f, 7.9f, .65f, 0 } }; // where her hat is while she sleeps
	const FCap* On[3] = {};
	for (const FCap& C : Caps) if (T.Info && T.Info->Name == C.Tower && (!C.Path || T.Tier[C.Path - 1] >= C.Tier)) On[C.Path] = &C; // they stand in the order of their tiers
	const FCap* Best = On[1] && On[2] ? (On[1]->Z > On[2]->Z ? On[1] : On[2]) : On[1] ? On[1] : On[2] ? On[2] : On[0];
	const FVector At = T.GetActorLocation();
	const FRotator Turn(0, T.GetActorRotation().Yaw, 0);
	if (Best) { N.Top = At + Turn.RotateVector(FVector(Best->X, -Best->Y, Best->Z) * 100.); N.Size = Best->Size; N.Turn = FQuat(FRotator(0, Turn.Yaw, Best->Lean)); return; }
	const double VisTop = T.VisibleTopZ(); // a tower that came later
	const double FallbackTop = VisTop > 0.0 ? VisTop : T.GetComponentsBoundingBox(true).Max.Z;
	N.Top = FVector(At.X, At.Y, FMath::Clamp(FallbackTop, At.Z + 400., At.Z + 2600.));
}

void FSpecialEnemies::RunNaps()
{
	const double Now = Crowd->Clock();
	for (FNap& N : Naps)
	{
		const ATowerActor* T = N.Who.Get();
		if (!T || N.bAwake) continue;
		const bool bCar = Round->Car() && Round->GapToCar(T->GetActorLocation()) < Num("WakeWithin") * 100.f;
		if (!bCar && Now < N.Until) continue;
		N.bAwake = true;
		N.Until = FMath::Min(N.Until, Now);
		N.AwakeUntil = Now + Num("AwakeSeconds");
		Round->Noise("LullabyWakes", N.Top);
	}
	Naps.RemoveAll([Now](const FNap& N) { return !N.Who.IsValid() || Now >= N.AwakeUntil; });
}

#endif
