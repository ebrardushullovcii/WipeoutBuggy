// The first four merged towers with a show of their own: Slushie Machine, Frankenfridge, Eel of Fortune and Bad Hair Day. What they share is in MergedTowers.cpp.
#include "BuggyPawn.h"
#include "FxField.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Slush(0.02f, 0.35f, 1.f), Froth(0.75f, 0.93f, 1.f), Volt(0.45f, 0.85f, 1.f), Violet(0.7f, 0.35f, 1.f);

	/** From 0 up to 1 and down again: it takes In seconds to come, stays, and takes Out seconds to go. */
	float Rise(float Age, float In, float Stay, float Out) { return FMath::SmoothStep(0.f, In, Age) * (1.f - FMath::SmoothStep(In + Stay, In + Stay + Out, Age)); }
	/** The models face +Y. */
	FQuat Facing(const FVector2f& Way) { return FQuat(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)) - 90.f, 0)); }
	FQuat Facing(float Yaw) { return FQuat(FRotator(0, Yaw - 90.f, 0)); }
}

// ---------------------------------------------------------------- Slushie Machine

/** He drinks too fast, his brain freezes, and a whole road turns blue. */
class FSlushieAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::SlushCaught) ? ESurferClip::SlushCaught : FMergedAct::ClipFor(S); }

	virtual void Always(float Dt) override
	{
		const double Now = C->Clock();
		// First the slush stops his legs, then he pulls, has a taste, and gets a brain freeze.
		if (Now < Began + 30.) for (FSurfer& S : C->Surfers) if (!S.bDead && S.StopClip == ESurferClip::SlushCaught && S.Clip == ESurferClip::SlushCaught && S.ClipTime >= Stops) S.StopClip = ESurferClip::SlushStuck;
		// While the blue slush coats the road, anyone wading or stepping into it gets Brain Freeze (washes off armor, chills, and drains health).
		if ((FMerged::SlushDrain > 0.f || FMerged::bSlushWash) && Now < SlushUntil && Now >= SlushTick)
		{
			SlushTick = Now + 0.5;
			const float Drain = FMerged::SlushDrain / 100.f * 0.5f;
			int32 Pops = 0;
			for (FSurfer& S : C->Surfers)
			{
				if (!ACrowd::IsFoe(S) || C->Special.Hides(S)) continue;
				if (C->IsOffRoad(S) ? FVector2f::Distance(S.Flat(), Flat()) >= 2200.f : S.Road != SlushRoad) continue;
				S.WetUntil = FMath::Max(S.WetUntil, Now + 3.0);
				C->Chill(S, 0.55f, 2.5f, Either().Tower);
				if (FMerged::bSlushWash) C->Wear(S, 1.5f, 4.0f, true);
				if (Drain > 0.f && Merge.Damage > 0.f)
				{
					const float Tick = FMath::Max(Merge.Damage * 0.28f, S.MaxHealth * Drain * (S.Info->bBoss ? 0.25f : 1.f));
					Harm(S, Tick / Merge.Damage);
					if (Pops < (FMerged::bCalm ? 2 : 5) && Near(S.Pos, 8000.f)) { R.Fx()->Splash(S.Pos + FVector(0, 0, 90), 0.55f, EFxLook::Ice); ++Pops; }
				}
			}
		}
	}

	virtual void Stopped() override { SlushUntil = -100.; }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		FMergedAct::Blow(Them);
		Began = C->Clock(); Tiles.Reset(); Stuck.Reset(); Puddles.Reset();
		SlushRoad = Road; SlushUntil = Began + HoldFor(); SlushTick = Began + 0.5;
		if (!bArt) return;
		// One stretch of slush after the other, up and down the road from here. Each looks for the ground from the height of the one before, so bridges stay bridges.
		const FRoad& Way = R.Map().Roads[Road];
		const float Fast = FMath::Max(Merge.Speed * FMerged::Speed / 100.f, 100.f);
		for (const float Side : { 1.f, -1.f })
		{
			float Z = T.GetActorLocation().Z + 200.f, Before = -1.f;
			for (float Metres = Side > 0.f ? 0.f : -Tile; RoadAt + Metres > 0.f && RoadAt + Metres < Way.Length(); Metres += Side * Tile)
			{
				const float Along = RoadAt + Metres;
				const FVector2f Middle = Way.At(Along), Ahead = Way.At(Along + Tile * 0.5f), Behind = Way.At(Along - Tile * 0.5f);
				const float Up = C->Ground(Ahead, Z), Low = C->Ground(Behind, Z);
				Z = C->Ground(Middle, Z);
				const FVector2f Heading = (Ahead - Behind).GetSafeNormal();
				Tiles.Add({ FTransform(Facing(Heading) * FQuat(FVector::ForwardVector, FMath::Atan2(Up - Low, Tile * 100.f)), FVector(Middle.X, Middle.Y, (Up + Low) * 0.5f)), FMath::Abs(Metres) * 100.f / Fast, false });
				Before = Along;
			}
			if (Before < 0.f) continue;
			// The round end closes it. Its flat side belongs to the last stretch.
			const FTile& Edge = Tiles.Last();
			const FTransform Close(Side > 0.f ? FQuat(FVector::UpVector, PI) : FQuat::Identity, FVector(0, Side * Tile * 50., 0));
			Tiles.Add({ Close * Edge.Where, Edge.Delay, true });
		}
	}

	virtual void Strike(FSurfer& S) override
	{
		if (!S.Info->bFlies && !S.Info->bBoss)
		{
			const FVector2f Middle = R.Map().Roads[S.Road].At(S.Along);
			if (C->IsOffRoad(S) || FVector2f::Distance(Middle, S.Flat()) > 800.f) { if (Puddles.Num() < 12) Puddles.Add({ S.Pos, C->Clock() }); }
			else Stuck.Add(S.Id);
		}
		FMergedAct::Strike(S);
	}

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Is < Merge.HitSecond || Is > BlastEnds) return;
		const FVector From = Where("blast"), To = OnGround(R.Map().Roads[Road].At(RoadAt), T.GetActorLocation().Z + 200.f);
		R.Fx()->Beam(From, To, 150.f, Slush, 1.2f); R.Fx()->Beam(From, To, 70.f, Froth, 1.8f);
		if (T.Every("splat", 0.07f)) R.Fx()->Splash(To + FMath::VRand() * 160., 1.3f, EFxLook::Water);
	}

	virtual bool HasActiveShow() const override { return Tiles.Num() > 0 || Puddles.Num() > 0; }

	virtual void Show(float Dt) override
	{
		const float Age = C->Clock() - Began, Stay = HoldFor();
		if (Tiles.IsEmpty() && Puddles.IsEmpty()) return;
		double Closest = 1e12; FVector Hears = FVector::ZeroVector;
		bool bAny = false;
		for (const FTile& Piece : Tiles)
		{
			const float Out = Rise(Age - Piece.Delay, 0.35f, Stay, 0.7f);
			bAny |= Age < Piece.Delay + Stay + 1.1f;
			if (Out <= 0.f) continue;
			FTransform Now = Piece.Where; Now.AddToTranslation(FVector(0, 0, -135. * (1.f - Out)));
			Art.Put(Piece.bEnd ? FName("SlushEnd") : FName("SlushRoad"), Now);
			if (R.Car()) if (const double Away = FVector::DistSquared(Now.GetLocation(), R.Car()->GetActorLocation()); Away < Closest) { Closest = Away; Hears = Now.GetLocation(); }
		}
		for (const FPuddle& Spill : Puddles)
			if (const float Out = Rise(C->Clock() - Spill.Began, 0.35f, Stay, 0.7f); Out > 0.f) { bAny = true; Art.Put("SlushPuddle", FTransform(FQuat::Identity, Spill.Where - FVector(0, 0, 130. * (1.f - Out)))); }
		if (Closest < 1e11) Hum("slushie_road_loop", Hears, 0.7f);
		// Up to the waist, with a heap around everybody.
		if (Stuck.Num()) for (const FSurfer& S : C->Surfers) if (!S.bDead && C->Clock() < S.StopUntil && Stuck.Contains(S.Id)) Art.Put("SlushCollar", FTransform(Facing(S.Yaw), S.Pos, FVector(S.Size)));
		if (!bAny) { Tiles.Reset(); Puddles.Reset(); Stuck.Reset(); }
	}

private:
	/** Metres of one stretch, and the second when the last drop leaves the gun. */
	static constexpr float Tile = 8.f, BlastEnds = 3.3f;
	/** How long SlushCaught takes. */
	static constexpr float Stops = 20.f / 30.f;
	struct FTile { FTransform Where; float Delay; bool bEnd; };
	struct FPuddle { FVector Where; double Began; };
	TArray<FTile> Tiles;
	TArray<FPuddle> Puddles;
	TSet<int32> Stuck;
	double Began = -100, SlushUntil = -100, SlushTick = 0;
	int32 SlushRoad = 0;
};

// ---------------------------------------------------------------- Frankenfridge

/** Lightning strikes, his door flies open, and the snowmen inside wake up and hug everybody on the road. It is meant well. */
class FFridgeAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	/** Before and after the hug. */
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::Hugged) ? ESurferClip::Idle : FMergedAct::ClipFor(S); }

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Passed(0.55f, Was, Is))
		{
			const FVector Head = Where("FF_Head") + FVector(0, 0, 400);
			T.Zap(Head + FVector(300, 200, 5200), Head, 190.f, Volt, FMerged::bCalm ? 0.2f : 0.5f);
			if (!FMerged::bCalm) T.Zap(Head + FVector(-900, 500, 4800), Head, 90.f, Violet, 0.35f);
			if (R.Car() && Near(T.GetActorLocation())) R.Car()->Shake(0.35f);
		}
		// The three from the fridge. The tower's own clip hides each of them in the moment he lands, and from there on he walks by himself.
		for (int32 i = 0; bArt && i < 3; ++i)
			if (Passed(Lands[i].Second, Was, Is))
			{
				FMan& Man = Men.AddDefaulted_GetRef();
				Man.Look = i; Man.Where = T.GetActorTransform().TransformPositionNoScale(Lands[i].Where); Man.Yaw = Man.Seen = T.GetActorRotation().Yaw + 90.f; Man.Clip.Clip = "March"; Man.Since = C->Clock();
			}
	}

	virtual void Strike(FSurfer& S) override
	{
		if (!bArt || !Light(S) || S.Info->bFlies || S.Mood == ESurferMood::Held || !Near(S.Pos, 9000.f)) { FMergedAct::Strike(S); return; }
		FMan* Man = Men.FindByPredicate([](const FMan& M) { return M.Does == EDoes::Comes && M.Target == INDEX_NONE; });
		if (!Man)
		{
			if (Men.Num() >= FMerged::Show) { FMergedAct::Strike(S); return; }
			// One more jumps out of nowhere, a few steps away.
			const float Turned = FMath::FRand() * 2.f * PI;
			Man = &Men.AddDefaulted_GetRef();
			Man->Look = FMath::RandRange(0, 2); Man->Where = S.Pos + FVector(FMath::Cos(Turned), FMath::Sin(Turned), 0) * 600.; Man->Yaw = Man->Seen = FMath::RadiansToDegrees(Turned) + 180.f; Man->Clip.Start("Jump", 1.f, 0.5f);
		}
		Man->Target = S.Id; Man->Since = C->Clock();
		Man->Fast = FMath::Clamp(FVector::Dist2D(Man->Where, S.Pos) / 0.9, 900., 2600.);
		// He sees it coming, and freezes to the spot.
		C->Stop(S, 1.6f + HoldFor(), false, Either().Tower, true); S.StopClip = ClipFor(S);
	}

	virtual void Always(float Dt) override
	{
		const double Now = C->Clock();
		for (FMan& Man : Men)
		{
			const float Age = Now - Man.Since;
			FSurfer* S = Someone(Man.Target);
			if (Man.Does == EDoes::Comes)
			{
				if (Man.Target == INDEX_NONE)
				{
					// Nobody to hug yet: he marches out of the way of the next one.
					Man.Where += FRotator(0, Man.Yaw, 0).Vector() * 160. * Dt;
					if (Age > 2.f) Melt(Man);
				}
				else if (!S) Melt(Man);
				else
				{
					const FVector To = S->Pos - Man.Where;
					const double Far = To.Size2D(), Go = Man.Fast * Dt;
					Man.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
					if (Far > Go) { Man.Where += To * (Go / Far); continue; }
					Man.Where = S->Pos; Man.Does = EDoes::Hugs; Man.Since = Now;
					S->Yaw = Man.Yaw + 180.f;
					Man.Clip.Start("Hug");
					Say(TEXT("Hug"), S->Pos);
				}
			}
			else if (Man.Does == EDoes::Hugs)
			{
				// The clip holds him for 0.9 seconds. He'd rather stay longer.
				const float More = FMath::Max(HoldFor() - 0.9f, 0.f);
				Man.Clip.Time = Age < Tight ? Age : FMath::Max(Tight, Age - More);
				if (S && !Man.bDone && Man.Clip.Time >= Lifts && Own(*S, ESurferClip::Hugged)) S->StopClip = ESurferClip::Hugged; // the clip lifts him
				if (!Man.bDone && Man.Clip.Time >= LetsGo)
				{
					Man.bDone = true;
					if (S && S->StopClip == ESurferClip::Hugged) S->StopClip = ClipFor(*S);
					if (S) Harm(*S);
				}
				if (Man.Clip.Time > 1.5f) Melt(Man);
			}
		}
		Men.RemoveAll([Now](const FMan& M) { return M.Does == EDoes::Melts && Now - M.Since > MeltFor; });
	}

	virtual bool HasActiveShow() const override { return Men.Num() > 0; }

	virtual void Show(float Dt) override
	{
		static const FName Looks[] = { "Snowman_1", "Snowman_2", "Snowman_3" };
		int32 Heard = 0;
		for (FMan& Man : Men)
		{
			const bool bHugs = Man.Does == EDoes::Hugs;
			Man.Clip.Rate = Man.Does == EDoes::Comes && Man.Clip.Clip == "March" ? (Man.Target == INDEX_NONE ? 1.f : 2.2f) : bHugs ? 0.f : 1.f;
			Man.Clip.Advance(Dt);
			const float Age = C->Clock() - Man.Since, Sink = Man.Does == EDoes::Melts ? FMath::SmoothStep(MeltFor - 0.8f, MeltFor, Age) : 0.f;
			// He can't look the wrong way for long.
			Man.Seen += FMath::FindDeltaAngleDegrees(Man.Seen, Man.Yaw) * FMath::Min(Dt * 12.f, 1.f);
			const FVector Down(0, 0, -60. * Sink);
			Art.Put(Looks[Man.Look], FTransform(Facing(Man.Seen), Man.Where + Down), Man.Clip, &Man.Memo);
			if (Man.Does == EDoes::Comes && Heard < 2) { ++Heard; Hum("frankenfridge_march_loop", Man.Where, 0.8f); }
		}
	}

	virtual void Stopped() override
	{
		for (const FMan& Man : Men) if (FSurfer* S = Someone(Man.Target)) if (S->StopClip == ESurferClip::Hugged) S->StopClip = ClipFor(*S);
		Men.Reset();
	}

private:
	enum class EDoes : uint8 { Comes, Hugs, Melts };
	struct FMan
	{
		int32 Look = 0, Target = INDEX_NONE;
		EDoes Does = EDoes::Comes;
		FVector Where = FVector::ZeroVector;
		float Yaw = 0.f, Seen = 0.f, Fast = 900.f;
		double Since = 0;
		bool bDone = false;
		FMergedPlay Clip;
		FMergedMemo Memo;
	};
	void Melt(FMan& Man)
	{
		Man.Does = EDoes::Melts; Man.Since = C->Clock(); Man.Clip.Start("Melt");
		if (Near(Man.Where)) Say(TEXT("Melt"), Man.Where, 0.8f);
	}
	/** Seconds into the hug: when he picks him up, the tightest moment, where he stays, and when he lets go. Then how long he takes to melt away. */
	static constexpr float Lifts = 12.f / 30.f, Tight = 0.87f, LetsGo = 1.3f, MeltFor = 2.6f;
	struct FLanding { float Second; FVector Where; };
	/** When and where the three come down in the tower's own clip. */
	const FLanding Lands[3] = { { 2.30f, FVector(-350, 960, 0) }, { 2.57f, FVector(120, 1000, 0) }, { 2.84f, FVector(-90, 1180, 0) } };
	TArray<FMan> Men;
};

// ---------------------------------------------------------------- Eel of Fortune

/** Spin the wheel! It stands on TOASTER, and slips to SHOCK. For everybody who is wet, wherever they are. */
class FEelAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual ESurferClip ClipFor(const FSurfer& S) const override { return Own(S, ESurferClip::Jackpot) ? ESurferClip::Jackpot : FMergedAct::ClipFor(S); }

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		Bolts = 0;
		for (const FSurfer* S : Them) HitLater(*S, T.Dice.FRand() * ShockFor * 0.8f);
	}

	virtual void Strike(FSurfer& S) override
	{
		// Bolts for the ones the player can see. The others light up by themselves.
		if (Bolts < (FMerged::bCalm ? 4 : FMerged::Show) && Near(S.Pos, 9000.f)) { ++Bolts; T.Zap(Where("zap"), S.Pos + FVector(0, 0, 70), 34.f, Volt, 0.3f); }
		R.Fx()->Burst(S.Pos + FVector(0, 0, 80), 5, 0.5f, Volt, Froth, 1.2f);
		FMergedAct::Strike(S);
	}

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Is < Merge.HitSecond || Is > Merge.HitSecond + ShockFor || FMerged::bCalm) return;
		const FVector Hub = Where("zap"), Side = T.GetActorForwardVector();
		const float Turned = FMath::FloorToInt(Is * 18.f) * 2.4f;
		for (int32 i = 0; i < 3; ++i) R.Fx()->Bolt(Hub, Hub + (Side * FMath::Cos(Turned + i * 2.1f) + FVector::UpVector * FMath::Sin(Turned + i * 2.1f)) * 620., 24.f, Volt, FMath::FloorToInt(Is * 24.f) + i * 77);
	}

	virtual void Show(float Dt) override
	{
		// The light runs around the wheel: every second bulb, then the others.
		const float Pace = AttackAt < 0.f ? 0.5f : AttackAt < Merge.HitSecond ? 0.14f : 0.07f;
		Lit += Dt / Pace;
		const bool bFirst = FMath::FloorToInt(Lit) % 2 == 0, bDark = T.IsKnockedOut();
		const float On = bDark ? 0.f : FMerged::bCalm ? 2.f : 4.f, Off = bDark ? 0.f : FMerged::bCalm ? 2.f : 0.25f;
		Art.Glow(Merge.Name, TEXT("Bulbs_A"), bFirst ? On : Off);
		Art.Glow(Merge.Name, TEXT("Bulbs_B"), bFirst ? Off : On);
	}

private:
	static constexpr float ShockFor = 0.7f;
	int32 Bolts = 0;
	float Lit = 0.f;
};

// ---------------------------------------------------------------- Bad Hair Day

/** The switch goes from COOL to OOPS. Hair stands on end, five at a time stick together, and they zap each other. */
class FHairDayAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

protected:
	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 60), Merge.Radius * T.Reach, Violet, 0.7f);
		TArray<FSurfer*> Free, Rest;
		for (FSurfer* S : Them) (Light(*S) && !S->Info->bFlies && S->Mood != ESurferMood::Held ? Free : Rest).Add(S);
		while (Free.Num())
		{
			FSurfer* First = Free.Pop();
			// The closest four who don't know yet what is coming.
			Free.Sort([Here = First->Flat()](const FSurfer& X, const FSurfer& Y) { return FVector2f::DistSquared(X.Flat(), Here) > FVector2f::DistSquared(Y.Flat(), Here); });
			TArray<FSurfer*> Five = { First };
			while (Five.Num() < 5 && Free.Num() && FVector2f::Distance(Free.Last()->Flat(), First->Flat()) < Reaches) Five.Add(Free.Pop());
			if (Five.Num() < 3 || Clumps.Num() >= FMerged::Show) { Rest.Append(Five); continue; }
			FClump& Ball = Clumps.AddDefaulted_GetRef();
			Ball.Began = C->Clock() + FVector2f::Distance(First->Flat(), Flat()) / FMath::Max(Merge.Speed * FMerged::Speed / 100.f, 100.f);
			for (const FSurfer* S : Five) { Ball.Who.Add({ S->Id, S->Pos }); Ball.Where += S->Pos / Five.Num(); }
			Ball.Where = OnGround(FVector2f(Ball.Where.X, Ball.Where.Y), Ball.Where.Z + 100.f);
		}
		FMergedAct::Blow(Rest);
	}

	virtual void Always(float Dt) override
	{
		const double Now = C->Clock();
		const float Stay = FMath::Max(HoldFor() + (FMerged::HairArcs > 0 ? 0.6f : 0.f), 0.3f);
		for (FClump& Ball : Clumps)
		{
			const float Age = Now - Ball.Began;
			if (Age < 0.f) continue;
			const bool bZap = Ball.Zaps < 3 && Age >= Joining + Ball.Zaps * Stay / 3.f, bEnds = Age >= Joining + Stay;
			TArray<FVector> Heads;
			for (int32 i = 0; i < Ball.Who.Num(); ++i)
			{
				FStuck& One = Ball.Who[i];
				FSurfer* S = Someone(One.Id);
				if (!S) continue;
				if (!Ball.bOn) { One.From = S->Pos; if (!C->Hold(*S, Joining + Stay + 0.3f, Own(*S, ESurferClip::Charged) ? ESurferClip::Charged : Merge.Clip, true)) { One.Id = INDEX_NONE; Hit(*S); continue; } }
				if (S->Mood != ESurferMood::Held) { One.Id = INDEX_NONE; continue; }
				// All five at the same moment of it, so they get zapped together.
				if (Age >= Charging && (S->HoldClip == ESurferClip::Charged || S->HoldClip == ESurferClip::Clinging)) C->Pose(*S, ESurferClip::Clinging, Age - Charging);
				// Back to back, everybody looks out.
				const FVector& Slot = Slots[i];
				const float In = FMath::SmoothStep(0.f, Joining, Age);
				S->Pos = FMath::Lerp(One.From, Ball.Where + Slot * S->Size, In) + FVector(0, 0, 90. * FMath::Sin(In * PI));
				S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(Slot.Y, Slot.X));
				Heads.Add(S->Pos + FVector(0, 0, 150));
				if (bZap) { S->Kick = FVector(Slot.X, Slot.Y, 0).GetSafeNormal() * 500. + FVector(0, 0, 620); Hit(*S, 1.f / 3.f); S->Kick = S->bDead ? S->Kick : FVector::ZeroVector; }
				if (bEnds && !S->bDead) C->LetGo(*S, FVector(Slot.X, Slot.Y, 0).GetSafeNormal() * 380. + FVector(0, 0, 430));
			}
			if (!Ball.bOn) { Ball.bOn = true; if (Near(Ball.Where, 8000.f)) Say(TEXT("Caught"), Ball.Where); }
			if (bZap)
			{
				++Ball.Zaps;
				if (Heads.Num()) R.Fx()->Burst(Ball.Where + FVector(0, 0, 130), 8, 0.6f, Violet, Volt, 1.3f);
				// Static arcs leap out of each crackling hairball onto nearby heavies, bosses, and neighbors.
				if (FMerged::HairArcs > 0 && FMerged::HairArcReach > 0.f)
				{
					TArray<FSurfer*> Nearby = C->Gather(FVector2f(Ball.Where.X, Ball.Where.Y), FMerged::HairArcReach * 100.f);
					Nearby.RemoveAll([&Ball](const FSurfer* O)
					{
						if (!ACrowd::IsFoe(*O)) return true;
						for (const FStuck& One : Ball.Who) if (One.Id == O->Id) return true;
						return false;
					});
					const FVector2f Center(Ball.Where.X, Ball.Where.Y);
					Nearby.Sort([this, Center](const FSurfer& X, const FSurfer& Y)
					{
						const bool bBigX = !Light(X), bBigY = !Light(Y);
						if (bBigX != bBigY) return bBigX;
						return FVector2f::DistSquared(X.Flat(), Center) < FVector2f::DistSquared(Y.Flat(), Center);
					});
					const int32 ArcCount = FMath::Min(Nearby.Num(), FMerged::HairArcs);
					const bool bShowArcs = Near(Ball.Where, 9000.f);
					for (int32 a = 0; a < ArcCount; ++a)
					{
						FSurfer* O = Nearby[a];
						if (O->bDead) continue;
						const float WetMult = Now < O->WetUntil ? 1.4f : 1.f;
						Harm(*O, 0.5f * WetMult);
						if (!O->bDead && !O->Info->bBoss && C->CanStop(*O)) C->Stop(*O, 0.35f, false, Either().Tower);
						if (bShowArcs && (!FMerged::bCalm || a < 2))
							R.Fx()->Bolt(Ball.Where + FVector(0, 0, 150), O->Pos + FVector(0, 0, 120), 11.f, Volt, Ball.Who[0].Id * 31 + Ball.Zaps * 17 + a);
					}
				}
			}
			if (Heads.Num() > 1 && Near(Ball.Where, 9000.f) && (!FMerged::bCalm || bZap))
			{
				const int32 Seed = FMath::FloorToInt(Now * 14.0) + Ball.Who[0].Id * 13, From = Seed % Heads.Num();
				R.Fx()->Bolt(Heads[From], Heads[(From + 1 + Seed % (Heads.Num() - 1)) % Heads.Num()], 9.f, Volt, Seed);
			}
			Ball.bOver = bEnds;
		}
		Clumps.RemoveAll([](const FClump& Ball) { return Ball.bOver; });
	}

	virtual void Stopped() override
	{
		for (const FClump& Ball : Clumps) if (Ball.bOn) for (const FStuck& One : Ball.Who) if (FSurfer* S = Someone(One.Id)) C->LetGo(*S, FVector(0, 0, 200));
		Clumps.Reset();
	}

private:
	struct FStuck { int32 Id; FVector From; };
	struct FClump { TArray<FStuck> Who; FVector Where = FVector::ZeroVector; double Began = 0; int32 Zaps = 0; bool bOn = false, bOver = false; };
	TArray<FClump> Clumps;
	/** Seconds until they stick together, and from how far away they are pulled in, in cm. */
	static constexpr float Joining = 0.35f, Reaches = 1100.f;
	/** How long Charged takes. */
	static constexpr float Charging = 14.f / 30.f;
	/** The five places of art/merged-towers/bad-hair-day/clump.json, in cm. */
	const FVector Slots[5] = { FVector(0, 40, 10), FVector(40.4, 11.6, 42), FVector(24.1, -31.9, 18), FVector(-24, -35.6, 55), FVector(-39.2, 12, 28) };
};

TSharedPtr<FTowerAct> MakeMergedShow(ATowerActor& Tower, const FMergeInfo& Merge)
{
	if (Merge.Name == "SlushieMachine") return MakeShared<FSlushieAct>(Tower, Merge);
	if (Merge.Name == "Frankenfridge") return MakeShared<FFridgeAct>(Tower, Merge);
	if (Merge.Name == "EelOfFortune") return MakeShared<FEelAct>(Tower, Merge);
	if (Merge.Name == "BadHairDay") return MakeShared<FHairDayAct>(Tower, Merge);
	return nullptr;
}
