// Redwater's two small surprises: the Mirage and the Tumbleweed Derby. The art, its clips and the frames named here are in art/small-surprises/README.md.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "MapActors.h"
#include "PhoneHeat.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "SmallProgress.h"
#include "Surprises.h"
#include "TankHats.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "UObject/SoftObjectPath.h"

using namespace SmallTools;

namespace RedwaterFacts
{
	/** Frame 1 is the first. */
	static constexpr float At(float Frame) { return (Frame - 1.f) / 30.f; }
	static const FLinearColor Sand(0.8f, 0.36f, 0.18f), Gold(1.f, 0.7f, 0.12f);
}

// ---------------------------------------------------------------- the Mirage

/** A lake with palm trees and a bar, right on road 1. It isn't there. Surfers dive in anyway and stick in the sand, and the car drives right through. */
class FMirage : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Redwater"; }
	virtual const TCHAR* Title() const override { return TEXT("Mirage"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return SmallCrowd::bHooked && Art.Has("Mirage") && Art.Has("DiveHeap"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("Mirage"); Art.Need("DiveHeap"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (Game.MapName() != Map()) return false;
		ACrowd& Crowd = *Game.Crowd();
		// The lake is made for exactly this ground.
		Lake = FVector(-18600., 10400., 474.);
		const float Reach = Num(TEXT("MirageMetres"));
		int32 Thirsty = 0;
		Crowd.Near(Flat(Lake), Reach * 100.f, [&](FSurfer& S) { Thirsty += IsNormal(S) && Crowd.Has(S, SmallCrowd::Dive); });
		if (Thirsty < 3 && !bForced) return false;
		Age = 0.f; Gone = -1.f;
		Arrived.Reset(); Divers.Reset();
		CallToLake(Game, Reach);
		RaiseHaze(Game);
		Game.Noise("MirageAppears", Lake);
		return true;
	}

	void CallToLake(ARoundGame& Game, float Reach)
	{
		FAttraction A;
		A.Kind = "Fooled";
		A.At = Lake;
		A.Reach = Reach;
		A.Holds = FMath::RoundToInt(Num(TEXT("MirageCount")));
		A.Speed = 1.5f; A.Stay = 3.f; A.Walk = 9.f;
		// Everybody has a favourite spot in the water.
		A.Own = [](const FSurfer& S) { return 350.f + FMath::Frac(S.Look * 7.3f) * 1150.f; };
		A.Falls = [this, &Game](FSurfer& S) { if (!Game.Crowd()->Has(S, SmallCrowd::Dive)) Refused.Add(S.Id); else if (FMath::FRand() < 0.25f) Game.Noise("MirageCheer", S.Pos); };
		A.Arrives = [this](FSurfer& S) { Arrived.Add(S.Id); };
		Id = Game.Crowd()->Attract(MoveTemp(A));
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("lake"), Lake); K(TEXT("age"), Age); K(TEXT("gone"), Gone); K(TEXT("long"), Long);
		K.Who(TEXT("arrived"), Arrived); K.Who(TEXT("refused"), Refused);
		struct FDive { int32 Who = INDEX_NONE; };
		TArray<FDive> Active;
		if (K.Reads())
		{
			Divers.Reset(); Id = 0;
			if (Gone < 0.f) CallToLake(Game, Num(TEXT("MirageMetres")));
			RaiseHaze(Game);
		}
		else for (const FSurfer& S : Game.Crowd()->Surfers) if (!S.bDead && Divers.Contains(S.Id)) Active.Add({ S.Id });
		SmallProgress::Guests(*Game.Crowd(), Id, K);
		K.List(TEXT("divers"), Active, [this, &Game](FMapKeep& One, FDive& Dive)
		{
			One.Who(TEXT("id"), Dive.Who);
			if (Dive.Who == INDEX_NONE) return;
			FDiver& D = Divers.FindOrAdd(Dive.Who);
			One(TEXT("time"), D.T); One(TEXT("at"), D.At);
			SmallProgress::Rider(*Game.Crowd(), Dive.Who, One);
		}, 1600);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		constexpr float DiveSeconds = 32.f / 30.f, OutSeconds = 54.f / 30.f;
		ACrowd& Crowd = *Game.Crowd();
		Age += Dt;
		const float Sticks = FMath::Max(Num(TEXT("MirageStuckSeconds")), 0.5f);
		Long = DiveSeconds + Sticks + OutSeconds;
		// Somebody with a body of a different kind can't dive, so they find out on the way that there is no lake.
		// Somebody on the way already walks on from there, or would stand at the lake for good. And nobody who never fell for it needs a rest from it.
		for (const int32 Who : Refused)
		{
			FSurfer* S = Find(Game, Who);
			if (!S || S->bDead || S->Lure != Id) continue;
			S->Lure = 0; S->bLureThere = false; S->LureUntil = 0; S->FooledRest = 0;
			if (S->Mood == ESurferMood::Gather) Crowd.WalkOn(*S, 90.f);
		}
		Refused.Reset();
		for (const int32 Who : Arrived)
		{
			FSurfer* S = Find(Game, Who);
			if (!S || S->bDead || S->Lure != Id) continue;
			S->Lure = 0; S->bLureThere = false;
			if (!Crowd.Hold(*S, 0.5f, SmallCrowd::Dive, true)) { Crowd.BackToRoad(*S); continue; }
			Crowd.Fool(*S, Long);
			Divers.Add(Who);
		}
		Arrived.Reset();
		for (auto It = Divers.CreateIterator(); It; ++It)
		{
			FSurfer* S = Find(Game, It.Key());
			if (!S || S->bDead || S->Mood != ESurferMood::Held) { It.RemoveCurrent(); continue; }
			FDiver& D = It.Value();
			const float Was = D.T;
			D.T += Dt; D.At = S->Pos;
			S->HoldUntil = Crowd.Clock() + 0.5;
			S->HoldClip = D.T < DiveSeconds ? SmallCrowd::Dive : D.T < DiveSeconds + Sticks ? SmallCrowd::Stuck : SmallCrowd::Out;
			if (const float Hits = RedwaterFacts::At(23); D.T >= Hits && Was < Hits)
			{
				Game.Noise("MirageDive", D.At);
				Game.Fx()->Puff(D.At + FVector(0, 0, 40), 140.f, RedwaterFacts::Sand, 0.6f);
			}
			if (D.T >= Long) { Crowd.BackToRoad(*S); It.RemoveCurrent(); }
		}
		if (Gone < 0.f && Age >= Num(TEXT("MirageSeconds")))
		{
			Gone = Age;
			Crowd.StopAttracting(Id);
			Id = 0;
			Game.Noise("MirageGone", Lake);
		}
		return Gone < 0.f || Divers.Num() > 0 || Age < Gone + RedwaterFacts::At(31);
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (HazeLook.IsValid()) HazeLook->SetScalarParameterValue("Strength", Num(TEXT("MirageHaze")) * Smooth(Age / 1.5f) * (Gone < 0.f ? 1.f : Smooth(1.f - (Age - Gone))));
		const FTransform At(FPropArt::Facing(0.f), Lake);
		if (Gone < 0.f) { const float Grown = RedwaterFacts::At(45); Art.Put("Mirage", At, Age < Grown ? "Mirage_Appear" : "Mirage_Idle", Age < Grown ? Age : Age - Grown, &Memo); }
		else if (Age < Gone + RedwaterFacts::At(31)) Art.Put("Mirage", At, "Mirage_Vanish", Age - Gone, &Memo);
		// The sand around their necks, for as long as the head is in it.
		for (TPair<int32, FDiver>& P : Divers)
			if (P.Value.T >= RedwaterFacts::At(23) && P.Value.T < Long - 54.f / 30.f + RedwaterFacts::At(13))
				Art.Put("DiveHeap", FTransform(FQuat(FVector::UpVector, P.Key * 1.7), P.Value.At), NAME_None, 0.f, &P.Value.Memo);
	}

	virtual void Stop(ARoundGame& Game) override
	{
		if (Haze.IsValid()) Haze->DestroyComponent();
		Haze = nullptr; HazeLook = nullptr;
		ACrowd& Crowd = *Game.Crowd();
		if (Id) Crowd.StopAttracting(Id);
		Id = 0;
		for (const TPair<int32, FDiver>& P : Divers) if (FSurfer* S = Find(Game, P.Key); S && !S->bDead && S->Mood == ESurferMood::Held) Crowd.BackToRoad(*S);
		Divers.Reset(); Arrived.Reset(); Refused.Reset();
	}

	virtual bool Lookout(FVector2f& At, FVector2f& Look) const override { At = ToGame(-140.f, -104.f); Look = FVector2f(-1.f, 0.f); return true; }

private:
	/** The hot air around the lake. The model only wobbles, so the shimmer is a shell around it that bends what's behind it. Tools/build_haze.py makes it, and without it nothing is missing but that. */
	void RaiseHaze(ARoundGame& Game)
	{
		// Refraction is disabled on iOS (r.DisableDistortion=1), so skip the 0-opacity cylinder on phones.
		if (FPhoneHeat::On()) return;
		constexpr float Wide = 3900.f, High = 950.f;
		ASurprises* Host = ASurprises::Of(&Game);
		if (!Host || Haze.IsValid() || !FPackageName::DoesPackageExist(TEXT("/Game/Art/Materials/M_Haze"))) return;
		UStaticMesh* Shell = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cylinder.Cylinder")).TryLoad());
		UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Haze.M_Haze")).TryLoad());
		if (!Shell || !Paint) return;
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(Host);
		C->SetStaticMesh(Shell);
		C->SetupAttachment(Host->GetRootComponent());
		// The engine's cylinder is a metre wide and high, with its middle in the middle.
		C->SetWorldLocationAndRotation(Lake + FVector(0, 0, High / 2.f), FQuat::Identity);
		C->SetWorldScale3D(FVector(Wide / 100., Wide / 100., High / 100.));
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		C->SetCastShadow(false);
		UMaterialInstanceDynamic* Mat = UMaterialInstanceDynamic::Create(Paint, C);
		Mat->SetScalarParameterValue("Floor", (float)Lake.Z);
		Mat->SetScalarParameterValue("High", High);
		C->SetMaterial(0, Mat);
		C->RegisterComponent();
		Haze = C; HazeLook = Mat;
	}

	struct FDiver { float T = 0.f; FVector At = FVector::ZeroVector; FPropMemo Memo; };
	TMap<int32, FDiver> Divers;
	TArray<int32> Arrived, Refused;
	FVector Lake = FVector::ZeroVector;
	int32 Id = 0;
	float Age = 0.f, Gone = -1.f, Long = 10.f;
	FPropMemo Memo;
	TWeakObjectPtr<UStaticMeshComponent> Haze;
	TWeakObjectPtr<UMaterialInstanceDynamic> HazeLook;
};

// ---------------------------------------------------------------- the Tumbleweed Derby

/** Forty tumbleweeds race across the map, each with a number and with a gopher who takes it personally. The golden one has a chest inside. */
class FTumbleweedDerby : public FSmallSurprise
{
public:
	virtual FName Map() const override { return "Redwater"; }
	virtual const TCHAR* Title() const override { return TEXT("Tumbleweed Derby"); }
	virtual bool HasArt(const FPropArt&, const FWildArt& Wild) const override { return Wild.Has("Tumbleweed") && Wild.Has("Gopher") && Wild.Has("GoldenTumbleweed") && Wild.Has("ChestInside") && Wild.Has(Number(0)); }
	virtual void Need(FPropArt&, FWildArt& Wild) const override
	{
		TArray<FName> Needed = { "Tumbleweed", "Gopher", "GoldenTumbleweed", "ChestInside" };
		for (int32 i = 0; i < Numbers; ++i) if (Wild.Has(Number(i))) Needed.Add(Number(i));
		Wild.Need(Needed);
	}

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car) return false;
		// The wind comes from somewhere with room, and they come past the car. Whoever is far away would miss it.
		const FVector C = Car->GetActorLocation();
		const FVector2f Middle = Flat(C);
		const float Base = Luck(Game).FRandRange(0.f, 360.f);
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Num(TEXT("DerbyCount"))), 1, 120);
		Age = 0.f; Bumped = 0; bPreview = bForced;
		Rested.Reset(); Balls.Reset();
		int32 Best = -1;
		for (int32 Try = 0; Try < 8; ++Try)
		{
			const FVector2f D = Way(Base + Try * 45.f), Side(-D.Y, D.X);
			int32 Free = 0;
			for (int32 k = 0; k < 24; ++k) Free += CanRoll(Game, Middle - D * float(9000 - (k / 6) * 3000) + Side * float((k % 6) * 2400 - 6000));
			if (Free > Best) { Best = Free; Wind = D; }
		}
		const FVector2f Side(-Wind.Y, Wind.X);
		for (int32 i = 0; i < Count; ++i)
		{
			FBall B;
			B.bGold = i == 0;
			bool bFound = false;
			for (int32 Try = 0; Try < 30 && !bFound; ++Try)
			{
				// The golden one starts near the middle, so it can be seen in the crowd and reached.
				const FVector2f P = Middle - Wind * Luck(Game).FRandRange(6500.f, 11000.f) + Side * (B.bGold ? Luck(Game).FRandRange(-2000.f, 2000.f) : Luck(Game).FRandRange(-7500.f, 7500.f));
				if (!CanRoll(Game, P)) continue;
				const float R = Radius(B);
				const FVector Ground = Put(Game, P, 6000.f);
				B.Pos = Ground + FVector(0, 0, R);
				B.Floor = (float)Ground.Z;
				bFound = true;
			}
			if (!bFound) continue;
			B.Speed = Num(TEXT("DerbySpeed")) * 100.f * (B.bGold ? 1.08f : Luck(Game).FRandRange(0.8f, 1.2f));
			B.Sway = Luck(Game).FRandRange(0.f, 100.f);
			B.Vel = Raise(Wind * B.Speed, 0.);
			B.Yaw = (float)B.Vel.Rotation().Yaw;
			B.NumberShown = i % Numbers;
			if (B.bGold) B.Body.Set({ "GoldenTumbleweed", "ChestInside" }, "DashLoop"); else B.Body.Set({ "Tumbleweed", "Gopher", Number(B.NumberShown) }, "DashLoop");
			B.Body.Advance(FMath::FRand() * 2.f);
			Balls.Add(MoveTemp(B));
		}
		if (Balls.IsEmpty()) return false;
		Game.Noise2D("DerbyStart");
		Shout(Game, TEXT("TUMBLEWEED DERBY!"), TEXT("The golden one has a chest inside"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("age"), Age); K(TEXT("wind"), Wind); K(TEXT("bumped"), Bumped); K(TEXT("preview"), bPreview);
		K.Who(TEXT("rested"), Rested);
		K.List(TEXT("balls"), Balls, [](FMapKeep& One, FBall& B)
		{
			One(TEXT("pos"), B.Pos); One(TEXT("vel"), B.Vel); One(TEXT("yaw"), B.Yaw);
			One(TEXT("speed"), B.Speed); One(TEXT("sway"), B.Sway); One(TEXT("fade"), B.Fade);
			One(TEXT("rest"), B.BumpRest); One(TEXT("over"), B.Over); One(TEXT("look"), B.Look); One(TEXT("floor"), B.Floor, -1e9f);
			One(TEXT("gold"), B.bGold); One(TEXT("paid"), B.bPaid); One(TEXT("burst"), B.bBurst); One(TEXT("bumps"), B.bBumps);
			One(TEXT("number"), B.NumberShown, 0, Numbers - 1);
			float Time = B.Body.Time();
			One(TEXT("time"), Time, 0.f, 1e4f);
			if (One.Reads())
			{
				const FName Clip = B.bBurst ? "Golden_Burst" : B.bBumps ? "Bump" : "DashLoop";
				if (B.bGold) B.Body.Set({ "GoldenTumbleweed", "ChestInside" }, Clip);
				else B.Body.Set({ "Tumbleweed", "Gopher", Number(B.NumberShown) }, Clip);
				B.Body.Advance(Time);
			}
		}, 120);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const bool bLate = Age > Num(TEXT("DerbySeconds"));
		for (int32 i = Balls.Num() - 1; i >= 0; --i)
		{
			FBall& B = Balls[i];
			// At the end the wind lets go of them, one after the other.
			B.Fade = FMath::Clamp(B.Fade + (bLate && !B.bBurst ? -Dt * 0.8f : Dt * 3.f), 0.f, 1.f);
			if (B.bBurst) BurstOpen(Game, B, Dt); else Roll(Game, B, Dt);
			if ((bLate && B.Fade <= 0.f) || (B.bBurst && B.Over > RedwaterFacts::At(49))) Balls.RemoveAt(i);
		}
		return Balls.Num() > 0;
	}

	virtual void Draw(ARoundGame& Game, FPropArt&, FWildArt& Wild) override
	{
		for (FBall& B : Balls) B.Body.Draw(Game, Wild, FTransform(FPropArt::Facing(B.Yaw), B.Pos, FVector(Size(B))), B.Fade);
	}

	virtual void Stop(ARoundGame& Game) override
	{
		// A golden one that has burst already still owes its chest.
		for (FBall& B : Balls) if (B.bBurst && !B.bPaid && !Game.IsOver() && !bRoundGone) Game.Loot()->Drop(B.Pos - FVector(0, 0, Radius(B)), false);
		Balls.Reset(); Rested.Reset();
	}

private:
	static constexpr int32 Numbers = 12;
	struct FBall
	{
		FVector Pos = FVector::ZeroVector, Vel = FVector::ZeroVector;
		float Yaw = 0.f, Speed = 1000.f, Sway = 0.f, Fade = 0.f, BumpRest = 0.f, Over = 0.f, Look = 0.f, Floor = -1e9f;
		bool bGold = false, bPaid = false, bBurst = false, bBumps = false;
		int32 NumberShown = 0;
		FWildParts Body;
	};

	static FName Number(int32 i) { return FName(*FString::Printf(TEXT("StartNumber_%02d"), i + 1)); }
	static float Size(const FBall& B) { return Num(TEXT("DerbySize")) * (B.bGold ? 1.25f : 1.f); }
	/** From the middle of the ball to the ground. */
	static float Radius(const FBall& B) { return 95.f * Size(B); }
	static bool CanRoll(const ARoundGame& Game, const FVector2f& P)
	{
		const FWalkGrid& Grid = Game.Crowd()->Grid;
		return (!Grid.IsLoaded() || Grid.CanWalk(P)) && FVector2f::Distance(P, Game.Map().Tank) > 2400.f;
	}

	void Roll(ARoundGame& Game, FBall& B, float Dt)
	{
		B.BumpRest -= Dt; B.Look -= Dt;
		const float High = Radius(B);
		// With the wind, in lazy curves. After a bump it's off on its own for a moment, and then the race goes on.
		const FVector2f Want = Way(FMath::RadiansToDegrees(FMath::Atan2(Wind.Y, Wind.X)) + 22.f * FMath::Sin(Age * 0.7f + B.Sway)) * B.Speed;
		const float Pull = 1.f - FMath::Exp(-(B.bBumps ? 0.6f : 1.6f) * Dt);
		B.Vel.X += (Want.X - B.Vel.X) * Pull; B.Vel.Y += (Want.Y - B.Vel.Y) * Pull;

		// The ground a little ahead. A few looks a second are enough, and it rolls towards that height.
		if (B.Look <= 0.f)
		{
			B.Look = 0.06f;
			const FVector2f Ahead = Flat(B.Pos + B.Vel * 0.1);
			const float Next = Game.Crowd()->Ground(Ahead, (float)B.Pos.Z + 150.f);
			// A wall: back and to the side. A cliff is fine, they love that.
			if (Next > B.Pos.Z - High + 170.f) { const FVector2f Off = Way(FMath::RadiansToDegrees(FMath::Atan2(B.Vel.Y, B.Vel.X)) + (B.Sway < 50.f ? 110.f : -110.f)) * float(B.Vel.Size2D() * 0.8); B.Vel = Raise(Off, 250.); }
			else B.Floor = FMath::Max(Next, (float)ADriveMap::WaterAt(Game.GetWorld()));
		}
		B.Vel.Z -= 980. * Dt;
		B.Pos += B.Vel * Dt;
		if (B.Pos.Z < B.Floor + High)
		{
			B.Pos.Z = FMath::FInterpTo(B.Pos.Z, (double)(B.Floor + High), Dt, 25.f);
			// Little hops, because a ball of twigs never rolls flat.
			B.Vel.Z = B.Vel.Z < -250. ? B.Vel.Z * -0.45 : Luck(Game).FRand() < Dt * 1.5f ? 260. : FMath::Max(B.Vel.Z, 0.);
		}
		const float Now = (float)B.Vel.Size2D();
		if (Now > 60.f) B.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(B.Yaw, (float)B.Vel.Rotation().Yaw), -400.f * Dt, 400.f * Dt);
		// One turn of the ball is one round of the clip, so it never slides. The bump plays at its own pace.
		if (B.bBumps && B.Body.Time() > 1.3f) { B.bBumps = false; B.Body.Play("DashLoop", 0.15f); }
		B.Body.Advance(Dt, B.bBumps ? 1.f : Now / (597.f * Size(B)) * RollSeconds);

		KnockOver(Game, B);
		MeetCar(Game, B);
	}

	void KnockOver(ARoundGame& Game, const FBall& B)
	{
		const double Clock = Game.Crowd()->Clock();
		TArray<FSurfer*> Hit;
		Game.Crowd()->Near(Flat(B.Pos), Radius(B) + 40.f, [&](FSurfer& S) { if (IsNormal(S) && IsFree(S) && FMath::Abs(S.Pos.Z - B.Pos.Z) < 260. && Rested.FindRef(S.Id) < Clock) Hit.Add(&S); });
		for (FSurfer* S : Hit)
		{
			Rested.Add(S->Id, Clock + 5.);
			Game.Crowd()->KnockDown(*S, B.Vel * 0.55 + FVector(0, 0, 260));
		}
	}

	void MeetCar(ARoundGame& Game, FBall& B)
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car || B.BumpRest > 0.f) return;
		const FVector D = B.Pos - Car->GetActorLocation();
		if (D.SizeSquared() > FMath::Square(240. + Radius(B) - 95. + 60. * (Car->GetSize() - 1.f))) return;
		const FVector Drive = Car->GetState().Velocity;
		FVector Off = D.GetSafeNormal2D() + Drive.GetSafeNormal2D();
		Off = Off.IsNearlyZero() ? Raise(Wind, 0.) : Off.GetSafeNormal2D();
		B.BumpRest = 0.6f;
		if (!bPreview) ++FTankHats::Bumped; // for the cowboy hat
		Game.Noise("DerbyBump", B.Pos);
		if (B.bGold)
		{
			B.bBurst = true; B.Over = 0.f;
			B.Vel = FVector::ZeroVector;
			B.Pos = Put(Game, Flat(B.Pos), (float)B.Pos.Z + 100.f) + FVector(0, 0, Radius(B));
			B.Body.Play("Golden_Burst", 0.05f);
			Game.Noise("DerbyGold", B.Pos);
			Game.Fx()->Burst(B.Pos, 30, 1.2f, RedwaterFacts::Gold, RedwaterFacts::Sand, 0.8f);
			Shout(Game, TEXT("THE GOLDEN ONE!"), TEXT("A chest"));
			return;
		}
		B.Vel = Off * FMath::Max(Drive.Size2D() * 1.25, 500.) + FVector(0, 0, FMath::Clamp(Drive.Size2D() * 0.25, 150., 600.));
		B.Yaw = (float)Off.Rotation().Yaw;
		B.bBumps = true;
		B.Body.Play("Bump", 0.05f);
		// Each one pays once.
		if (B.bPaid) return;
		B.bPaid = true;
		++Bumped;
		Game.DropXp(B.Pos - FVector(0, 0, Radius(B)), Num(TEXT("DerbyXp")));
	}

	void BurstOpen(ARoundGame& Game, FBall& B, float Dt)
	{
		B.Over += Dt;
		B.Body.Advance(Dt);
		if (B.bPaid || B.Over < RedwaterFacts::At(33)) return;
		B.bPaid = true;
		Game.Loot()->Drop(B.Pos - FVector(0, 0, Radius(B)), false);
	}

	/** One round of the dash in seconds, from the wildlife's file. */
	static constexpr float RollSeconds = 0.6f;
	TArray<FBall> Balls;
	TMap<int32, double> Rested;
	FVector2f Wind = FVector2f(1.f, 0.f);
	float Age = 0.f;
	int32 Bumped = 0;
	bool bPreview = false;
};

TUniquePtr<FSmallSurprise> MakeMirage() { return MakeUnique<FMirage>(); }
TUniquePtr<FSmallSurprise> MakeTumbleweedDerby() { return MakeUnique<FTumbleweedDerby>(); }
