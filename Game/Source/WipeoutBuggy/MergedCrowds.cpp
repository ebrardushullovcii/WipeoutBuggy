// The other eight merged towers: Car Wash, Snow Globe, Dunk Tank, Wacky Walter, Flume of Doom, Speed Trap, Bug Zapper and Free Samples.
#include "BuggyPawn.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Foam(0.9f, 0.97f, 1.f), Violet(0.62f, 0.3f, 1.f), Paper(1.f, 0.97f, 0.85f), Snow(0.8f, 0.95f, 1.f), Sand(0.85f, 0.65f, 0.38f);

	/** The models face +Y. */
	FQuat Facing(float Yaw) { return FQuat(FRotator(0, Yaw - 90.f, 0)); }
	float YawOf(const FVector2f& Way) { return FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); }
	/** Second of a frame of a clip. Blender counts from 1. */
	constexpr float Frame(int32 Number) { return (Number - 1) / 30.f; }
	/** Comes in In seconds, stays, and goes again. */
	float Rise(float Age, float In, float Stay, float Out) { return FMath::SmoothStep(0.f, In, Age) * (1.f - FMath::SmoothStep(In + Stay, In + Stay + Out, Age)); }
}

// ---------------------------------------------------------------- Car Wash

/** The big brush leaves for the road and takes everybody back to the beach. Drive through for a shower and a full boost. */
class FCarWashAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		FMergedAct::MeetCar(Dt, Car);
		if (Merge.BoostFill <= 0.f || WashAt >= 0.) return;
		const FVector In = T.GetActorQuat().UnrotateVector(Car.GetActorLocation() - T.GetActorLocation());
		// Without the model there is no way through, so close by has to do.
		const bool bIn = bArt ? FMath::Abs(In.X) < Merge.Gate * 0.5 && FMath::Abs(In.Y) < 450. && FMath::Abs(In.Z) < 400. : In.Size2D() < 1500.;
		if (!bIn || Car.GetState().Velocity.Size2D() < 200. || !T.Every("wash", Merge.Every)) return;
		WashAt = C->Clock() + Frame(30);
		if (AttackAt < 0.f) PlayClip("Wash");
		Say(TEXT("Wash"), Car.GetActorLocation());
		R.Fx()->Foam(Car.GetActorLocation(), 0.9f);
	}

protected:
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::Scrubbed) ? ESurferClip::Scrubbed : FMergedAct::ClipFor(S); }
	/** Too heavy for the brush, so they have a wash where they stand. */
	virtual ESurferClip BossClip() const override { return ESurferClip::Wash; }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		// Whoever still rides on the last one is done, or they would stand there until the hold runs out.
		for (const FRider& Rider : Riders) if (FSurfer* S = Someone(Rider.Id); S && S->Mood == ESurferMood::Held) { Harm(*S); if (!S->bDead) C->LetGo(*S, S->Vel); }
		// It starts beyond the first of them, so nobody gets away dry.
		Brush = FBrush();
		Brush.Road = Road; Brush.At = RoadAt;
		for (const FSurfer* S : Them) if (C->IsOffRoad(*S)) HitLater(*S, Jump); else Brush.At = FMath::Max(Brush.At, S->Along + 5.f); // the brush only rolls along roads
		Brush.At = FMath::Min(Brush.At, R.Map().Roads[Road].Length());
		Brush.bOn = true;
		FoamUntil = C->Clock() + 20.0;
		Riders.Reset();
	}

	virtual void Always(float Dt) override
	{
		if (WashAt >= 0. && C->Clock() >= WashAt)
		{
			WashAt = -1.;
			if (R.Car()) { R.Car()->AddBoost(Merge.BoostFill); R.Fx()->Ring(R.Car()->GetActorLocation(), 460.f, Foam, 0.45f); }
		}
		if (!Brush.bOn) return;
		Brush.Time += Dt;
		if (Brush.Time < Jump) return;
		const FRoad& Way = R.Map().Roads[Brush.Road];
		const float Go = FMath::Max(Merge.Speed * FMerged::Speed / 10000.f, 1.f) * Dt, Before = Brush.At;
		Brush.At = FMath::Max(Brush.At - Go, 0.f);
		if (Brush.At <= 0.f) Brush.Gone += Dt;
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (S.bDead || S.bOurs || C->Special.Hides(S) || S.Road != Brush.Road || C->IsOffRoad(S) || S.Along > Before + 2.f || S.Along < Brush.At - Front || Brush.Done.Contains(S.Id)) continue;
			Brush.Done.Add(S.Id);
			// The big ones too, once they have a move for it. A kite has to hang over the road for that.
			const bool bOwn = Own(S, ESurferClip::Scrubbed), bCanRide = !S.Info->bFlies ? bOwn || Light(S) : bOwn && FVector2f::Distance(S.Flat(), Way.At(S.Along)) < 1200.f;
			if (S.Along > 6.f && bCanRide && Brush.At > 4.f && C->Hold(S, 12.f, ClipFor(S), true))
			{
				// Full program: he stays in front of the brush until he is far enough back.
				S.WetUntil = C->Clock() + 8.;
				const float Far = S.Info->bFlies ? FMath::Min(KiteRide, Merge.PushBack) : Merge.PushBack * S.Info->PushTaken;
				Riders.Add({ S.Id, FMath::Max(S.Along - C->RoomBack(S, Far), 0.f), FMath::Clamp(S.Off, -480.f, 480.f), float(bOwn ? T.Dice.FRandRange(5.f, 6.5f) : T.Dice.FRandRange(3.2f, Front)) });
				if (Near(S.Pos)) Say(TEXT("Caught"), S.Pos);
			}
			else Hit(S);
		}
		for (FRider& Rider : Riders)
		{
			FSurfer* S = Someone(Rider.Id);
			if (!S || S->Mood != ESurferMood::Held) { Rider.Id = INDEX_NONE; continue; }
			S->Along = FMath::Max(Brush.At - Rider.Ahead, 0.f);
			C->MarkRoadDirty();
			const FVector2f Spot2 = Way.At(S->Along, Rider.Side), Back = -Way.Forward(S->Along);
			const FVector To = OnGround(Spot2, S->Pos.Z + 100.f) + FVector(0, 0, S->HoldClip == ESurferClip::Scrubbed ? 0 : 25);
			S->Pos = FMath::VInterpTo(S->Pos, To, Dt, 14.f);
			S->Yaw = YawOf(-Back); // backwards, he still looks at the tank
			S->Vel = FVector(Back.X, Back.Y, 0) * 700. + FVector(0, 0, 380);
			if (S->Along > Rider.Until && Brush.At > 0.f) continue;
			Rider.Id = INDEX_NONE;
			S->Kick = S->Vel;
			if (S->Info->bFlies) S->DownUntil = C->Clock() + 4.; // being held kept it down for longer
			Harm(*S);
			if (!S->bDead) { S->Kick = FVector::ZeroVector; C->LetGo(*S, S->Vel); S->HeldBy = Either().Tower; S->HeldUntil = C->Clock() + 3.0; }
		}
		Riders.RemoveAll([](const FRider& Rider) { return Rider.Id == INDEX_NONE; });
		if (T.Every("suds", 0.09f)) R.Fx()->Foam(BrushPlace() + FMath::VRand() * 260., 0.55f);
		if (Brush.Gone > Leaves) Brush.bOn = false;
	}

	virtual bool HasActiveShow() const override { return Brush.bOn || C->Clock() < FoamUntil; }

	virtual void Show(float Dt) override
	{
		if (FMerged::Foam > 0.f && (Brush.bOn || C->Clock() < FoamUntil)) for (const FSurfer& S : C->Surfers)
		{
			FTransform Hat;
			if (S.bDead || !Near(S.Pos, 9000.f) || !C->Wears(S, "Foam", Hat)) continue;
			Hat.SetScale3D(Hat.GetScale3D() * (FMerged::Foam / 100.f));
			Art.Put("SurferFoam", Hat);
		}
		if (!Brush.bOn) return;
		const FRoad& Way = R.Map().Roads[Brush.Road];
		const FVector2f Back = -Way.Forward(Brush.At);
		Roll.Clip = "Roll"; Roll.Advance(Dt);
		const float In = FMath::SmoothStep(0.f, Jump, Brush.Time), Size = 1.f - FMath::SmoothStep(0.f, Leaves, Brush.Gone);
		const FVector Gate = T.GetActorLocation() + FVector(0, 0, 60);
		// One big hop from the gate to where it starts.
		const FVector Place = FMath::Lerp(Gate, BrushPlace(), In) + FVector(0, 0, FMath::Sin(In * PI) * FMath::Clamp(FVector::Dist2D(Gate, BrushPlace()) * 0.25, 300., 1800.));
		Art.Put("Sweeper", FTransform(Facing(YawOf(Back)), Place, FVector(FMath::Max(Size, 0.01f))), Roll, &Memo2);
		Hum("carwash_brush_loop", Place, Size);
	}

	virtual void Stopped() override
	{
		for (const FRider& Rider : Riders) if (FSurfer* S = Someone(Rider.Id)) C->LetGo(*S, S->Vel);
		Brush.bOn = false; Riders.Reset();
	}

private:
	FVector BrushPlace() const
	{
		const FVector2f P = R.Map().Roads[Brush.Road].At(Brush.At);
		return OnGround(P, Riders.Num() ? HighestRider() + 200.f : T.GetActorLocation().Z + 600.f);
	}
	float HighestRider() const
	{
		float Z = -1e9f;
		for (const FRider& Rider : Riders) if (const FSurfer* S = Someone(Rider.Id)) Z = FMath::Max(Z, (float)S->Pos.Z);
		return Z > -1e8f ? Z : T.GetActorLocation().Z + 400.f;
	}
	/** Seconds from the gate to the road, metres in front of the brush where they ride, and seconds until it is gone on the beach. */
	static constexpr float Jump = 0.55f, Front = 5.5f, Leaves = 0.6f;
	/** Kites were never pushed back by this tower, so they only go along for so many metres. */
	static constexpr float KiteRide = 30.f;
	struct FBrush { bool bOn = false; int32 Road = 0; float At = 0.f, Time = 0.f, Gone = 0.f; TSet<int32> Done; } Brush;
	struct FRider { int32 Id; float Until, Side, Ahead; };
	TArray<FRider> Riders;
	FMergedPlay Roll;
	FMergedMemo Memo2;
	double WashAt = -1., FoamUntil = -100.;
};

// ---------------------------------------------------------------- Snow Globe

/** Ten tourists go into the big globe and get shaken. Everybody else nearby gets one of his own. */
class FSnowGlobeAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::Trapped) ? ESurferClip::Trapped : FMergedAct::ClipFor(S); }
	/** No globe is big enough for them, but a small one gets stuck on them. */
	virtual ESurferClip BossClip() const override { return ESurferClip::Souvenir; }
	/** Of the big ones only those who fit in there with nine others: the tower breaker and the small surfer. */
	virtual bool CanRide(const FSurfer& S) const override { return Own(S, ESurferClip::Shaken) && !Usual(S) ? !S.Info->bFlies && C->AtTowers(S).Globe < 1.5f : FMergedAct::CanRide(S); }
	virtual ESurferClip RideClip(const FSurfer& S) const override { return Own(S, ESurferClip::Shaken) ? ESurferClip::Shaken : FMergedAct::RideClip(S); }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		static const int32 Leaves[] = { 151, 156, 145, 151, 154, 147, 146, 154, 150, 148 };
		ShatterHits.Reset();
		TArray<FSurfer*> Rest = Them;
		PickRiders(Rest, TEXT("rider_"), FMath::Min(FMerged::Show, 10), [this](int32 i, FRide& Ride) { Ride.From = Merge.HitSecond + i * 2.6f / 30.f; Ride.Until = Frame(Leaves[i]); });
		FMergedAct::Blow(Rest);
	}

	virtual void Strike(FSurfer& S) override
	{
		// The other half of the time: Hit() stops them and hurts them when the globe has been there for a while.
		const bool bOwn = Own(S, ESurferClip::Trapped);
		if (Pops.Num() < 60) Pops.Add({ S.Id, S.Pos, C->Clock() + HoldFor() });
		if (bArt && !S.Info->bBoss && Globes.Num() < 60) Globes.Add({ S.Id, S.Pos, C->Clock(), bOwn ? S.Size * C->AtTowers(S).Globe * FMerged::Globe / 100.f : S.Size, bOwn && !Usual(S) });
		FMergedAct::Strike(S);
		if (bOwn && S.Info->bFlies && S.StopClip == ESurferClip::Trapped) Place(S, S.Flat(), S.Yaw); // the globe stands on the ground
	}

	virtual void Always(float Dt) override
	{
		if (Pops.IsEmpty()) return;
		const double Now = C->Clock();
		for (int32 i = Pops.Num() - 1; i >= 0; --i)
		{
			FPop& P = Pops[i];
			const FSurfer* S = Someone(P.Id);
			if (S) P.At = S->Pos;
			if (S && Now < P.When) continue;
			const FVector At = P.At;
			Pops.RemoveAtSwap(i);
			ShatterAt(At);
		}
	}

	virtual void RideEnds(FSurfer& S, const FVector& Speed) override
	{
		ShatterAt(S.Pos);
		FMergedAct::RideEnds(S, Speed);
		if (!S.bDead && FMerged::GlobeShatter > 0.f) ThrowBack(S, 18.f);
	}

	virtual bool HasActiveShow() const override { return Globes.Num() > 0 || Souvenirs.Num() > 0; }

	virtual void Show(float Dt) override
	{
		const double Now = C->Clock();
		for (FGlobe& Ball : Globes)
		{
			const FSurfer* S = Someone(Ball.Id);
			const float Age = Now - Ball.Began;
			if (S) Ball.Where = S->Pos;
			if (!S || Age > HoldFor())
			{
				R.Fx()->Splash(Ball.Where + FVector(0, 0, 120), 0.6f, EFxLook::Snow);
				if (Near(Ball.Where)) Say(TEXT("Pops"), Ball.Where);
				Ball.Id = INDEX_NONE;
				continue;
			}
			// Big ones fill theirs, so it can hardly rock.
			const float Much = Ball.bTight ? 0.2f : 1.f;
			const FQuat Rocks = FQuat(FVector::ForwardVector, 0.09f * Much * FMath::Sin(Age * 9.f + Ball.Id)) * FQuat(FVector::RightVector, 0.07f * Much * FMath::Sin(Age * 7.3f + Ball.Id * 2.f));
			Art.Put("SurferGlobe", FTransform(Rocks, Ball.Where, FVector(FMath::Max(FMath::SmoothStep(0.f, 0.2f, Age), 0.05f) * Ball.Size)));
		}
		Globes.RemoveAll([](const FGlobe& Ball) { return Ball.Id == INDEX_NONE; });

		// The souvenirs of the bosses. They burst when the move is over.
		if (C->Boss() || Souvenirs.Num())
		{
			for (const int32 Id : FindBosses()) if (const FSurfer* S = Someone(Id))
			{
				FTransform At;
				if (!C->Wears(*S, "Globe", At)) continue;
				At.SetScale3D(At.GetScale3D() * (FMerged::Globe / 100.f));
				Souvenirs.Add(Id, At.GetLocation());
				Art.Put("SurferGlobe", At);
			}
			for (auto It = Souvenirs.CreateIterator(); It; ++It)
			{
				const FSurfer* S = Someone(It.Key());
				if (S && S->Clip == ESurferClip::Souvenir) continue;
				R.Fx()->Splash(It.Value(), 1.f, EFxLook::Snow);
				if (Near(It.Value())) Say(TEXT("Pops"), It.Value());
				It.RemoveCurrent();
			}
		}
	}

	virtual void Stopped() override
	{
		// Whoever is still in there shouldn't knock on glass that is gone.
		for (const FGlobe& Ball : Globes) if (FSurfer* S = Someone(Ball.Id)) if (S->StopClip == ESurferClip::Trapped) S->StopClip = ESurferClip::Hit;
		Globes.Reset(); Souvenirs.Reset(); Pops.Reset(); ShatterHits.Reset();
	}

private:
	void ShatterAt(const FVector& At)
	{
		if (FMerged::GlobeShatter <= 0.f || FMerged::GlobeShatterRadius <= 0.f) return;
		const float Rad = FMerged::GlobeShatterRadius * 100.f;
		const float Share = FMerged::GlobeShatter / 100.f;
		for (FSurfer* O : C->Gather(FVector2f(At.X, At.Y), Rad))
		{
			if (!ACrowd::IsFoe(*O)) continue;
			int32& Count = ShatterHits.FindOrAdd(O->Id);
			if (Count >= 3) continue;
			++Count;
			C->Chill(*O, 0.45f, 3.5f, Either().Tower);
			C->Wear(*O, 1.35f, 4.0f, false);
			Harm(*O, Share);
			if (!O->bDead && !O->Info->bBoss) ThrowBack(*O, 12.f);
		}
		if (Near(At, 9000.f)) R.Fx()->Ring(At + FVector(0, 0, 20), Rad, FLinearColor(0.75f, 0.93f, 1.f), 0.35f);
	}
	TArray<int32> FindBosses() const
	{
		TArray<int32> Out;
		for (const FSurfer& S : C->Surfers) if (S.Info->bBoss && !S.bDead) Out.Add(S.Id);
		return Out;
	}
	struct FPop { int32 Id; FVector At; double When; };
	struct FGlobe { int32 Id; FVector Where; double Began; float Size; bool bTight = false; };
	TArray<FPop> Pops;
	TMap<int32, int32> ShatterHits;
	TArray<FGlobe> Globes;
	TMap<int32, FVector> Souvenirs;
};

// ---------------------------------------------------------------- Dunk Tank

/** They line up to dunk him. He stays dry. They don't. */
class FDunkTankAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	FVector Tank() const { return T.GetActorLocation() + T.GetActorForwardVector() * Merge.Place[1]; }

	virtual void Started(const TArray<FSurfer*>& Them) override { Lure(Tank() + T.GetActorRightVector() * 300., Merge.HitSecond, 7.f, {}, ESurferClip::Cheer, ESurferClip::BallThrow); }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		const FVector2f From(Tank().X, Tank().Y);
		const float Fast = FMath::Max(Merge.Speed * FMerged::Speed / 100.f, 100.f);
		for (const FSurfer* S : Them) HitLater(*S, FVector2f::Distance(S->Flat(), From) / Fast);
		WaveBegan = C->Clock(); WaveFor = Merge.Radius * T.Reach / Fast;
		R.Fx()->Splash(Where("splash"), 3.f);
		WantAim = 0.f; // he fills the tank up again, and the clip needs him straight for that
	}

	virtual void Strike(FSurfer& S) override
	{
		if (!S.Info->bFlies && Puddles.Num() < 20 && Near(S.Pos)) Puddles.Add({ FTransform(FQuat(FVector::UpVector, S.Id * 1.7f), S.Pos, FVector(0.5f, 0.5f, 1.f)), C->Clock() });
		// Somebody who sits there already stays where he is.
		if (S.StopClip == ESurferClip::Dunked && C->Clock() < S.StopUntil)
		{
			FMergedAct::Strike(S);
			if (!S.bDead) S.StopClip = ESurferClip::Dunked;
			return;
		}
		const bool bOwn = Own(S, ESurferClip::Dunked) && Stands(S) && HoldFor() > Lands + Rises;
		FMergedAct::Strike(S);
		if (S.bDead || !Light(S)) return;
		// The wave lifts him and puts him down on his backside, a bit farther out.
		const FVector Out = (S.Pos - Tank()).GetSafeNormal2D();
		if (!bOwn || C->Stiff(S)) { C->KnockDown(S, Out * 230. + FVector(0, 0, 420)); return; }
		S.StopClip = ESurferClip::Dunked; S.Yaw = YawOf(FVector2f(-Out.X, -Out.Y));
		Dunked.Add({ S.Id, S.Flat(), FVector2f(Out.X, Out.Y) * Farther * S.Size, C->Clock() });
	}

	virtual void Always(float Dt) override
	{
		const double Now = C->Clock();
		for (FDunk& One : Dunked)
		{
			FSurfer* S = Someone(One.Id);
			if (!S || Now >= S->StopUntil || !Stands(*S) || S->StopClip != ESurferClip::Dunked) { One.Id = INDEX_NONE; continue; }
			const float Age = Now - One.Began;
			if (!One.bDown)
			{
				const FVector2f At = One.From + One.Way * FMath::SmoothStep(0.f, Lands, Age);
				const float Floor = C->Ground(At, S->Pos.Z);
				if (S->Pos.Z - Floor > 130.f) { One.Id = INDEX_NONE; C->KnockDown(*S, FVector(One.Way.X, One.Way.Y, 60.f)); continue; } // over an edge
				S->Pos = FVector(At.X, At.Y, Floor + S->Lift);
				if (Age >= Lands)
				{
					One.bDown = true;
					if (Near(S->Pos)) R.Noise("Slide", S->Pos);
					if (S->Mood == ESurferMood::Walk) C->WalkOn(*S, 40.f); // off its way now, so it walks back later instead of jumping there
				}
			}
			if (Now >= S->StopUntil - Rises) S->StopClip = ESurferClip::GetUp;
		}
		Dunked.RemoveAll([](const FDunk& One) { return One.Id == INDEX_NONE; });
	}

	virtual bool HasActiveShow() const override { return (C->Clock() - WaveBegan < WaveFor) || Puddles.Num() > 0; }

	virtual void Show(float Dt) override
	{
		const double Now = C->Clock();
		const float Age = Now - WaveBegan;
		if (Age >= 0.f && Age < WaveFor)
		{
			// The ring of the model is 10 m from the middle to the crest.
			const float Far = FMath::Clamp(Age / FMath::Max(WaveFor, 0.1f), 0.f, 1.f), Wide = FMath::Max(Far * WaveFor * Merge.Speed * FMerged::Speed / 100.f / 1000.f, 0.3f);
			Art.Put("DunkWave", FTransform(T.GetActorQuat(), Tank(), FVector(Wide, Wide, FMath::Lerp(1.25f, 0.35f, Far))), 1.f - FMath::SmoothStep(0.8f, 1.f, Far));
		}
		for (const FPuddle& Spill : Puddles) Art.Put("DunkPuddle", FTransform(Spill.Where.GetRotation(), Spill.Where.GetLocation() + FVector(0, 0, 4), Spill.Where.GetScale3D() * FMath::Max(Rise(Now - Spill.Began, 0.3f, 3.5f, 0.8f), 0.02f)));
		Puddles.RemoveAll([Now](const FPuddle& Spill) { return Now - Spill.Began > 4.6; });
	}

	virtual void Stopped() override { WaveFor = 0.f; Puddles.Reset(); }

private:
	/** In Dunked: seconds until he sits, and how far back that is in cm, the same as BACK in Tools/bake_reactions.py. Then how long he takes to get up. */
	static constexpr float Lands = 20.f / 30.f, Farther = 130.f, Rises = 0.55f;
	struct FDunk { int32 Id; FVector2f From, Way; double Began; bool bDown = false; };
	TArray<FDunk> Dunked;
	struct FPuddle { FTransform Where; double Began; };
	TArray<FPuddle> Puddles;
	double WaveBegan = -100;
	float WaveFor = 0.f;
};

// ---------------------------------------------------------------- Wacky Walter

/** Nobody can look away from the dancing tube man, until he slaps them into the sea. */
class FWalterAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual void Started(const TArray<FSurfer*>& Them) override
	{
		int32 N = 0;
		for (const FSurfer* S : Them) if (N < 3 && Near(S->Pos)) { ++N; Say(TEXT("Caught"), S->Pos); }
		// They stop, look up, and up, and then they dance like him, until his hand comes.
		Enchant(Them.FilterByPredicate([this](const FSurfer* S) { return Own(*S, ESurferClip::Copycat) && Stands(*S) && !S->Info->bFlies; }), T.GetActorLocation(), Merge.HitSecond + Wipe, ESurferClip::LookUp);
	}

	virtual void Step(float Was, float Is, float Dt) override { if (Passed(Looks, Was, Is)) LureDoes(ESurferClip::Copycat); }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		// His hand comes down in front of the tower and wipes from one side to the other.
		for (const FSurfer* S : Them)
		{
			const double X = T.GetActorQuat().UnrotateVector(S->Pos - T.GetActorLocation()).X;
			HitLater(*S, Wipe * FMath::Clamp(float(X) / FMath::Max(Merge.Radius, 1.f) * 0.5f + 0.5f, 0.f, 1.f));
		}
		const FVector Hand = OnGround(Flat() + FVector2f(T.GetActorRightVector().X, T.GetActorRightVector().Y) * 1500.f, T.GetActorLocation().Z + 300.f);
		R.Fx()->Ring(Hand, 1900.f, Sand, 0.5f); R.Fx()->Burst(Hand, 40, 1.4f, Sand, Foam, 0.1f);
		if (R.Car() && Near(Hand, 7000.f)) R.Car()->Shake(0.7f);
	}

	virtual void Strike(FSurfer& S) override { Hit(S); }

	virtual void Show(float Dt) override { if (AttackAt < 0.f && !T.IsKnockedOut()) Hum("walter_loop", T.GetActorLocation() + FVector(0, 0, 1500), 0.9f); }

private:
	/** Seconds from the first to the last one he hits. */
	static constexpr float Wipe = 0.2f;
	/** How long LookUp takes. */
	static constexpr float Looks = 20.f / 30.f;
};

// ---------------------------------------------------------------- Flume of Doom

/** She yanks the chain, he opens wide, and eight surfers go up his tongue, round the tower and out of her megaphone. */
class FFlumeAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	/** In front of his mouth, where the tongue ends. */
	FVector Tongue() const { return T.GetActorTransform().TransformPositionNoScale(FVector(Merge.Place[0], 900, 0)); }

	virtual ESurferClip RideClip(const FSurfer& S) const override { return Own(S, ESurferClip::FlumeRide) ? ESurferClip::FlumeRide : FMergedAct::RideClip(S); }
	virtual ESurferClip FlyClip(const FSurfer& S) const override { return Own(S, ESurferClip::FlumeOut) ? ESurferClip::FlumeOut : FMergedAct::FlyClip(S); }

	virtual void Started(const TArray<FSurfer*>& Them) override { Lure(Tongue(), Merge.HitSecond, 5.f); }

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (!Passed(Sucks, Was, Is)) return;
		TArray<FSurfer*> Them = Targets();
		PickRiders(Them, TEXT("FD_Ride_"), FMath::Min(FMerged::Show, 8), [this](int32 i, FRide& Ride) { Ride.From = Sucks + i * Apart; Ride.Until = Merge.HitSecond + i * Apart; });
	}

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		// The riders fly out one after the other. Everybody who had to wait gets the water.
		FMergedAct::Blow(Them.FilterByPredicate([this](const FSurfer* S) { return !Rides.ContainsByPredicate([S](const FRide& Ride) { return Ride.Id == S->Id; }); }));
		R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 40), Merge.Radius * T.Reach, Foam, 0.8f);
	}

	virtual void RideEnds(FSurfer& S, const FVector& Speed) override
	{
		R.Fx()->Splash(S.Pos + FVector(0, 0, 80), 1.1f);
		if (Own(S, ESurferClip::FlumeOut)) S.EndClip = ESurferClip::FlumeOut; // the same when this beats him
		FMergedAct::RideEnds(S, Speed);
		if (!S.bDead) S.EndClip = ESurferClip::Num;
	}

private:
	/** The second he starts to suck, and seconds between two riders. */
	static constexpr float Sucks = 0.55f, Apart = 0.16f;
};

// ---------------------------------------------------------------- Speed Trap

/** NO RUNNING! She takes the photo, he writes the ticket, and a whole road stops and looks guilty. */
class FSpeedTrapAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::Caught) ? ESurferClip::Caught : FMergedAct::ClipFor(S); }

	virtual void Always(float Dt) override
	{
		// First the fright, then the guilty look.
		for (const int32 Id : Guilty) if (FSurfer* S = Someone(Id)) if (S->StopClip == ESurferClip::Caught && S->Clip == ESurferClip::Caught && S->ClipTime >= Fright) S->StopClip = ESurferClip::Guilty;
	}

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		Guilty.Reset();
		for (const FSurfer* S : Them) HitLater(*S, T.Dice.FRand() * 5.f / 30.f);
	}

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Is < Merge.HitSecond || Is > Merge.HitSecond + 0.12f || FMerged::bCalm) return;
		const FVector Eye = Where("glare_eye");
		// Light you can see through. As a solid beam, the flash was a white plank in front of both of them.
		R.Fx()->LightBeam(Eye, OnGround(R.Map().Roads[Road].At(RoadAt), T.GetActorLocation().Z + 200.f), 700.f, Paper, 1.6f, 0.4f * (1.f - (Is - Merge.HitSecond) / 0.12f));
	}

	virtual void Strike(FSurfer& S) override
	{
		if (!FMerged::bCalm) S.Flash = 1.f;
		if (!S.Info->bBoss) Guilty.Add(S.Id);
		FMergedAct::Strike(S);
	}

	virtual bool HasActiveShow() const override { return Guilty.Num() > 0; }

	virtual void Show(float Dt) override
	{
		if (Guilty.IsEmpty()) return;
		bool bAny = false;
		for (const FSurfer& S : C->Surfers)
		{
			if (S.bDead || C->Clock() > S.StopUntil || !Guilty.Contains(S.Id)) continue;
			bAny = true;
			// On the forehead, a bit bigger than the real thing, so it can be read from the car.
			if (Near(S.Pos, 5000.f)) Art.Put("SurferTicket", FTransform(Facing(S.Yaw), S.Pos + FRotator(0, S.Yaw, 0).Vector() * 26. * S.Size + FVector(0, 0, 182. * S.Size), FVector(1.5f * S.Size)));
		}
		if (!bAny && AttackAt < 0.f) Guilty.Reset();
	}

	virtual void Stopped() override { Guilty.Reset(); }

private:
	/** How long Caught takes. */
	static constexpr float Fright = 20.f / 30.f;
	TSet<int32> Guilty;
};

// ---------------------------------------------------------------- Bug Zapper

/** Surfers can't resist the pretty light. Neither can Big Phony. */
class FZapperAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual void Started(const TArray<FSurfer*>& Them) override
	{
		// Arms out, chin up, and close to the lamp they believe they have wings.
		Lure(T.GetActorLocation() + T.GetActorRightVector() * 400., Merge.HitSecond, 5.f, {}, ESurferClip::Cheer, ESurferClip::LightFly, ESurferClip::LightWalk, 175.f);
		int32 N = 0;
		for (const FSurfer* S : Them) if (N < 3 && Near(S->Pos)) { ++N; Say(TEXT("Caught"), S->Pos); }
		Bolts = 0;
	}

	virtual void Strike(FSurfer& S) override
	{
		if (Bolts < (FMerged::bCalm ? 4 : FMerged::Show) && Near(S.Pos, 9000.f)) { ++Bolts; T.Zap(Where("heart"), S.Pos + FVector(0, 0, 70), 36.f, Violet, 0.3f); Say(TEXT("Zap"), S.Pos); }
		if (Own(S, ESurferClip::LightZap)) S.EndClip = ESurferClip::LightZap; // whoever this beats
		Hit(S);
		if (!S.bDead) S.EndClip = ESurferClip::Num;
	}

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Is < Merge.HitSecond || Is > Frame(78) || FMerged::bCalm) return;
		// Around the lamp it goes on until he lets go.
		const FVector Heart = Where("heart");
		const int32 Seed = FMath::FloorToInt(Is * 20.f);
		const float Turned = Seed * 2.4f;
		for (int32 i = 0; i < 2; ++i) R.Fx()->Bolt(Heart, Heart + FVector(FMath::Cos(Turned + i * 3.f) * 420.f, FMath::Sin(Turned + i * 3.f) * 420.f, FMath::Sin(Turned * 1.7f) * 380.f), 20.f, Violet, Seed + i * 31);
	}

	virtual void Show(float Dt) override { if (AttackAt < 0.f && !T.IsKnockedOut()) Hum("zapper_loop", Where("lamp"), 0.9f); }

private:
	int32 Bolts = 0;
};

// ---------------------------------------------------------------- Free Samples

/** Everybody has a lick, the penguin pulls the cord, and there they hang by their tongues. */
class FSamplesAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	/** Big Phony is the ice cream, on the side of the second tower. */
	FVector Phony() const { return T.GetActorLocation() + T.GetActorForwardVector() * Merge.Place[1]; }

	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Lickers.Contains(S.Id) ? ESurferClip::LickStuck : FMergedAct::ClipFor(S); }
	/** Bosses don't fall for it. */
	virtual ESurferClip BossClip() const override { return ESurferClip::Refuse; }

	virtual void Started(const TArray<FSurfer*>& Them) override
	{
		// Everybody knows exactly how far the own tongue reaches.
		ACrowd* Crowd = C;
		Lure(Phony(), Merge.HitSecond, 5.4f, [Crowd](const FSurfer& S) { return FMerged::bOwnMoves && Crowd->Has(S, ESurferClip::Lick) && !Crowd->InAir(S) ? Crowd->AtTowers(S).Phony * 100.f * S.Size : -1.f; }, ESurferClip::Lick);
	}

	/** The ice cream that this one's tongue reaches with the fewest steps, and where he has to stand for it, next to the others. False when there is none close enough. */
	bool Reaches(const FSurfer& S, FVector& Ice, FVector2f& Stand) const
	{
		float Least = 350.f;
		bool bAny = false;
		const auto Try = [&](const FVector& That, float Far)
		{
			const float Steps = FMath::Abs(float(FVector::Dist2D(S.Pos, That)) - Far);
			if (Steps >= Least) return;
			FVector Out = (S.Pos - That).GetSafeNormal2D();
			if (Out.IsNearlyZero()) Out = -FRotator(0, S.Yaw, 0).Vector();
			if (!Usual(S)) { Least = Steps; bAny = true; Ice = That; Stand = FVector2f(That.X + Out.X * Far, That.Y + Out.Y * Far); return; }
			// The closest place around it that is still free.
			const float First = FMath::Atan2(Out.Y, Out.X), Turn = Shoulders * S.Size / FMath::Max(Far, 1.f);
			for (int32 i = 0; i < 9; ++i)
			{
				const float Angle = First + Turn * (i % 2 ? (i + 1) / 2 : -i / 2);
				const FVector2f There(That.X + FMath::Cos(Angle) * Far, That.Y + FMath::Sin(Angle) * Far);
				const float Walk = FVector2f::Distance(S.Flat(), There);
				if (Walk >= Least || Taken.ContainsByPredicate([&](const FVector2f& X) { return FVector2f::DistSquared(X, There) < FMath::Square(Shoulders * 0.9f); })) continue;
				Least = Walk; bAny = true; Ice = That; Stand = There;
				break;
			}
		};
		const ACrowd::FAtTowers& His = C->AtTowers(S);
		Try(Phony(), His.Phony * 100.f * S.Size);
		for (const FCone& Cone : Cones) Try(Cone.Where, His.Cone * 100.f * S.Size);
		return bAny;
	}

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		Taken.Reset();
		// Whoever is too far away from the big one gets a small one, five to a cone.
		// The big ones come first, each with one at the length of his own tongue. But they leave half of the cones for the others.
		if (bArt) for (const FSurfer* S : Them)
		{
			FVector Ice; FVector2f Stand;
			if (Cones.Num() >= (FMerged::Show + 1) / 2 || !Own(*S, ESurferClip::LickStuck) || Usual(*S) || !Stands(*S) || Reaches(*S, Ice, Stand)) continue;
			const FVector Middle = S->Pos + FRotator(0, S->Yaw, 0).Vector() * (C->AtTowers(*S).Cone * 100.f * S->Size);
			Cones.Add({ OnGround(FVector2f(Middle.X, Middle.Y), S->Pos.Z + 100.f), S->Yaw + 180.f, C->Clock() });
		}
		// Surfers with a tongue have to come closer to the big one than those who only stand there.
		TArray<FSurfer*> Far = Them.FilterByPredicate([this](const FSurfer* S)
		{
			if (!Light(*S) || S->Info->bFlies) return false;
			const bool bOwn = Own(*S, ESurferClip::LickStuck);
			return (Usual(*S) || !bOwn) && FVector::Dist2D(S->Pos, Phony()) > (bOwn ? C->AtTowers(*S).Phony * 100.f * S->Size + 350.f : 1200.f);
		});
		while (bArt && Far.Num() && Cones.Num() < FMerged::Show)
		{
			const FSurfer* First = Far.Pop();
			const FVector Way = FRotator(0, First->Yaw, 0).Vector();
			const FVector2f Middle(First->Pos.X + Way.X * Tongue, First->Pos.Y + Way.Y * Tongue);
			FCone& Cone = Cones.Add_GetRef({ OnGround(Middle, First->Pos.Z + 100.f), First->Yaw + 180.f, C->Clock() });
			for (int32 i = Far.Num() - 1, N = 1; i >= 0 && N < 5; --i) if (FVector::Dist2D(Far[i]->Pos, Cone.Where) < 420.) { ++N; Far.RemoveAt(i); }
		}
		FMergedAct::Blow(Them);
	}

	virtual void Strike(FSurfer& S) override
	{
		Lickers.Remove(S.Id);
		FVector Ice; FVector2f Stand;
		if (bArt && HoldFor() > 0.f && Own(S, ESurferClip::LickStuck) && Stands(S) && Reaches(S, Ice, Stand))
		{
			Lickers.Add(S.Id); Taken.Add(Stand);
			FMergedAct::Strike(S);
			Place(S, Stand, FMath::RadiansToDegrees(FMath::Atan2(Ice.Y - Stand.Y, Ice.X - Stand.X)));
			return;
		}
		// They look at their ice cream, because they can't look anywhere else.
		FVector To = Phony(); double Least = FVector::DistSquared2D(S.Pos, To);
		for (const FCone& Cone : Cones) if (const double Away = FVector::DistSquared2D(S.Pos, Cone.Where); Away < Least) { Least = Away; To = Cone.Where; }
		if (!S.Info->bBoss && Least < FMath::Square(1200.)) S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y - S.Pos.Y, To.X - S.Pos.X));
		FMergedAct::Strike(S);
	}

	virtual void Always(float Dt) override
	{
		// It comes off just before the time is up.
		const double Now = C->Clock();
		for (auto It = Lickers.CreateIterator(); It; ++It)
		{
			FSurfer* S = Someone(*It);
			if (!S || Now >= S->StopUntil) It.RemoveCurrent();
			else if (S->StopClip == ESurferClip::LickStuck && Now >= S->StopUntil - ComesOff) S->StopClip = ESurferClip::LickFree;
		}
	}

	virtual bool HasActiveShow() const override { return Cones.Num() > 0 || Lickers.Num() > 0 || AttackAt >= 0.f; }

	virtual void Show(float Dt) override
	{
		const double Now = C->Clock();
		// The tongue is a model of its own that does the same as its owner.
		if (Lickers.Num() > 0 || AttackAt >= 0.f || Cones.Num() > 0) for (const FSurfer& S : C->Surfers)
		{
			if (S.bDead || !Licks(S.Clip) || !Near(S.Pos, 6000.f)) continue;
			FMergedPlay Does;
			Does.Clip = TongueClip(S, S.Clip); Does.Time = S.ClipTime;
			if (Licks(S.LastClip)) { Does.Was = TongueClip(S, S.LastClip); Does.WasTime = S.LastClipTime; Does.Blend = S.ClipBlend; }
			Art.Put("SurferTongue", FTransform(Facing(S.Yaw), S.Pos, FVector(S.Size)), Does);
		}
		for (FCone& Cone : Cones)
		{
			const float Age = Now - Cone.Began, Size = Rise(Age, 0.2f, HoldFor(), 0.4f);
			if (!Cone.bFree && Age > HoldFor()) { Cone.bFree = true; if (Near(Cone.Where)) Say(TEXT("Free"), Cone.Where); }
			if (Size <= 0.01f) continue;
			const FTransform Stands(Facing(Cone.Yaw), Cone.Where, FVector(Size));
			Art.Put("SampleCone", Stands);
			if (!Cone.bFree) Art.Put("SampleIce", Stands);
		}
		Cones.RemoveAll([&](const FCone& Cone) { return Now - Cone.Began > HoldFor() + 0.7; });
	}

	virtual void Stopped() override
	{
		for (const int32 Id : Lickers) if (FSurfer* S = Someone(Id)) if (S->StopClip == ESurferClip::LickStuck) S->StopClip = ESurferClip::Hit;
		Lickers.Reset(); Cones.Reset();
	}

private:
	/** How far a surfer stands from the middle of a small cone, in cm. The same as his cone in crowd.json. */
	static constexpr float Tongue = 193.f;
	/** How long LickFree takes. */
	static constexpr float ComesOff = 25.f / 30.f;
	static bool Licks(ESurferClip Clip) { return Clip >= ESurferClip::Lick && Clip <= ESurferClip::LickFree; }
	/** As bake_merged.py calls them, for example LickStuck_CarHunter. Everybody with a surfer's body has a surfer's tongue. */
	FName TongueClip(const FSurfer& S, ESurferClip Clip) const { return FName(*FString::Printf(TEXT("%s_%s"), Clip == ESurferClip::Lick ? TEXT("Lick") : Clip == ESurferClip::LickStuck ? TEXT("LickStuck") : TEXT("LickFree"), Usual(S) ? TEXT("Surfer") : *S.Info->Name.ToString())); }
	/** Whoever hangs there by the tongue. */
	TSet<int32> Lickers;
	/** Where they stand, and how much room each of them needs in cm. */
	TArray<FVector2f> Taken;
	static constexpr float Shoulders = 85.f;
	struct FCone { FVector Where; float Yaw; double Began; bool bFree = false; };
	TArray<FCone> Cones;
};

TSharedPtr<FTowerAct> MakeMergedCrowd(ATowerActor& Tower, const FMergeInfo& Merge)
{
	if (Merge.Name == "CarWash") return MakeShared<FCarWashAct>(Tower, Merge);
	if (Merge.Name == "SnowGlobe") return MakeShared<FSnowGlobeAct>(Tower, Merge);
	if (Merge.Name == "DunkTank") return MakeShared<FDunkTankAct>(Tower, Merge);
	if (Merge.Name == "WackyWalter") return MakeShared<FWalterAct>(Tower, Merge);
	if (Merge.Name == "FlumeOfDoom") return MakeShared<FFlumeAct>(Tower, Merge);
	if (Merge.Name == "SpeedTrap") return MakeShared<FSpeedTrapAct>(Tower, Merge);
	if (Merge.Name == "BugZapper") return MakeShared<FZapperAct>(Tower, Merge);
	if (Merge.Name == "FreeSamples") return MakeShared<FSamplesAct>(Tower, Merge);
	return nullptr;
}
