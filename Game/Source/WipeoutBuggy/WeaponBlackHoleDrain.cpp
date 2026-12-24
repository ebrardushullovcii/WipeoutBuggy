#include "FxField.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "RoundGame.h"
#include "WeaponAct.h"
#include "WeaponWalkabout.h"

/**
 * Black hole drain. The beach is a bathtub, and somebody pulls the plug: a hole opens at a random place, stays there, and everybody close by goes round and down.
 * Tower breakers are too wide for it. They get stuck in the middle, and while they are the plug nobody else gets through.
 * Whoever is still alive when the real plug drops back in is burped out again.
 *
 * Its mini evolution is in WeaponWalkabout.h.
 */
class FDrainAct : public FWeaponAct
{
	/** Somebody on the way down. */
	struct FSwimmer
	{
		int32 Id = 0;
		/** U goes from 0 at the edge to 1 in the hole. Start is how far out it began, on the model's own scale, in metres. */
		float U = 0, Angle = 0, Start = 0;
		/** Too wide for the hole. */
		bool bWide = false;
		/** Out of sight below. */
		bool bUnder = false;
	};
	/** One drain. T counts the seconds since it started to open, or to close. */
	struct FDrain
	{
		FShot W;
		FTransform Place;
		float T = 0, Bites = 0, Free = 0;
		int32 Plug = 0;
		bool bClosing = false, bBurped = false, bSeen = true;
		TArray<FSwimmer> In;
		FPropMemo Memo;
		FVector Middle() const { return Place.GetLocation(); }
		float Size() const { return Place.GetScale3D().X; }
	};
	TArray<FDrain> Drains;
	/** The part of the material that lets you look into the ground. Null as long as it isn't there. */
	TWeakObjectPtr<UMaterialParameterCollection> Holes;
	bool bAsked = false, bCut = false;

	/** More than these still hurt and slow, but nobody sees them. And so many go round in one of them at most. */
	static constexpr int32 MostSeen = 4, MostIn = 12, MostHoles = 4;
	/** From the art, at 24 a second: the plug pops on frame 4 of Drain_Open. In Drain_Close the burp comes on frame 16. */
	static constexpr float Pops = 3 / 24.f, Burps = 15 / 24.f;
	/** The model is made for a radius of 4 m. */
	static constexpr float ModelRadius = 400.f;
	/** Seconds from the edge into the hole, and between two who go down, so they don't go through each other. */
	static constexpr float Slide = 40 / 24.f, Gap = 0.3f;
	/** Its damage comes in small bites, so many seconds apart. */
	static constexpr float BiteEvery = 0.5f;
	/** Whoever is waiting for their turn goes round here. The wide ones who aren't the plug stay further out. */
	static constexpr float WaitsAt = 0.8f, WideWaitsAt = 0.55f;
	/** Below this share of a normal push somebody is too wide for the hole. That's breakers and carriers. */
	static constexpr float WidePush = 0.6f;
	/** How often it looks for a flat place before it takes a bumpy one. */
	static constexpr int32 Tries = 8;

public:
	virtual TArray<FName> Pieces() const override { return { "Drain" }; }
	virtual FPartClips Part() const override { return { TEXT("Tub_Scrub"), TEXT("Tub_Drain"), 1.f }; }
	virtual void Clear() override { Drains.Reset(); CanCut(); }
	virtual void Prewarm() override { CanCut(); }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		for (int32 i = 0; i < W.Count; ++i)
		{
			FDrain D;
			D.W = W; D.T = -0.2f * i;
			int32 Seen = 0;
			for (const FDrain& O : Drains) Seen += O.bSeen;
			D.bSeen = Seen < MostSeen;
			FVector Best = CarAt(); bool bAny = false;
			for (int32 k = 0; k < Tries; ++k)
			{
				// Any place will do, as long as somebody is near it.
				const FSurfer* S = Any(List);
				const FVector About = S ? S->Pos : CarAt() + Toward(Dice().FRandRange(0.f, 360.f)) * W.Reach * 0.5f;
				FVector At = About + Toward(Dice().FRandRange(0.f, 360.f)) * Dice().FRandRange(0.f, W.Radius);
				At.Z = Floor(FVector2f(At.X, At.Y), About.Z);
				if (Drains.ContainsByPredicate([&](const FDrain& O) { return FVector::Dist2D(O.Middle(), At) < O.W.Radius + W.Radius; })) continue;
				const bool bFlat = Settle(At, W, D.Place);
				Best = At; bAny = true;
				if (bFlat) break;
			}
			if (!bAny) continue; // every place was taken
			Say("drain_open", Best);
			Drains.Add(MoveTemp(D));
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Drains.Num(); ++k)
		{
			FDrain& D = Drains[k];
			D.T += Dt; D.Free -= Dt;
			if (D.bClosing)
			{
				Carry(D, Dt);
				if (!D.bBurped && D.T >= Burps) Burp(D);
				continue;
			}
			if (D.T < Pops) continue;
			if (D.T >= Pops + D.W.Seconds)
			{
				D.bClosing = true; D.T = 0.f;
				Say("drain_close", D.Middle());
				Carry(D, Dt);
				continue;
			}
			Hum("drain_loop", D.Middle());
			if (D.bSeen) Swallow(D);
			Carry(D, Dt);
			D.Bites += Dt;
			if (D.Bites < BiteEvery) continue;
			D.Bites -= BiteEvery;
			Bite(k);
			if (!Drains.IsValidIndex(k)) return;
		}
		Drains.RemoveAll([this](const FDrain& D) { return D.bClosing && D.bBurped && D.T >= ClipSeconds("Drain", "Drain_Close"); });
	}

	virtual void Draw() override
	{
		TArray<FVector4> Open; TArray<FVector> Up;
		const bool bLook = CanCut();
		for (FDrain& D : Drains)
		{
			if (!D.bSeen || D.T < 0.f) continue;
			FName Clip; float Time;
			Moves(D, Clip, Time);
			Put("Drain", D.Place, Clip, Time, &D.Memo);
			// How far the hole is open right now
			const FVector Mouth = Spot("Drain", "Drain_Mouth", Clip, Time).GetLocation();
			const float Wide = Mouth.X * D.Size();
			const FVector At = D.Place.TransformPosition(FVector(0, 0, Mouth.Z));
			if (Wide > 5.f)
			{
				if (bLook && Open.Num() < MostHoles) { Open.Add(FVector4(At.X, At.Y, At.Z, Wide)); Up.Add(D.Place.GetUnitAxis(EAxis::Z)); }
				else Fx().Disc(At - Skyward(12.f), Wide, Dark, 1.f);
			}
			// A small one still pulls at a big place, so show where.
			if (!D.bClosing && D.T >= Pops && D.Size() * ModelRadius < D.W.Radius * 0.95f) Fx().Disc(D.Middle(), D.W.Radius, Sea, 0.22f + 0.06f * FMath::Sin(Clock() * 6.f));
		}
		if (bLook && (bCut || Open.Num())) Cut(Open, Up);
	}

private:
	static inline const FLinearColor Dark = FLinearColor(0.004f, 0.012f, 0.03f);

	/** Finds how the drain lies on the ground: the best flat fit through 25 heights, then up until no bump pokes through the hole. This is settle() from art/more-weapons/source/hole.py. */
	bool Settle(const FVector& At, const FShot& W, FTransform& Out) const
	{
		constexpr int32 Rings = 3, Spokes = 8, Count = 1 + Rings * Spokes, Inner = 1 + 2 * Spokes;
		constexpr double Far[Rings] = { 105., 210., 420. };
		const double Size = W.Radius / ModelRadius * W.Look;
		FVector P[Count] = { FVector::ZeroVector };
		for (int32 r = 0; r < Rings; ++r) for (int32 s = 0; s < Spokes; ++s) P[1 + r * Spokes + s] = Toward(s * 360.f / Spokes) * Far[r] * Size;
		// The points lie evenly around the middle. So the fit is just three sums.
		double Mean = 0, GX = 0, GY = 0, XX = 0;
		for (FVector& Q : P) { Q.Z = Floor(FVector2f(At.X + Q.X, At.Y + Q.Y), At.Z); Mean += Q.Z / Count; }
		for (const FVector& Q : P) { GX += Q.X * (Q.Z - Mean); GY += Q.Y * (Q.Z - Mean); XX += Q.X * Q.X; }
		GX /= XX; GY /= XX;
		const FVector Up = FVector(-GX, -GY, 1.).GetSafeNormal();
		double Bump = 0, Dip = 0;
		for (int32 i = 0; i < Count; ++i)
		{
			const double Off = (P[i].Z - Mean - GX * P[i].X - GY * P[i].Y) * Up.Z / Size;
			if (i < Inner) Bump = FMath::Max(Bump, Off - 12.);
			else Dip = FMath::Min(Dip, Off);
		}
		// It looks at the car when it opens.
		const FQuat Turn = FQuat::FindBetweenNormals(FVector::UpVector, Up) * FPropArt::Facing(YawAlong(CarAt() - At));
		Out = FTransform(Turn, FVector(At.X, At.Y, Mean) + Up * (FMath::Min(Bump, 40.) * Size), FVector(Size));
		return Bump < 12. && Dip - Bump > -42. && Up.Z > 0.9;
	}

	/** How high the water stands above the ground, in metres of the model, so far from its middle. From the art. */
	static float WaterAt(float Out)
	{
		static constexpr float Table[][2] = { { 0.f, -1.75f }, { 0.55f, -1.15f }, { 0.86f, -0.66f }, { 1.02f, -0.55f }, { 1.25f, -0.36f }, { 1.5f, -0.17f }, { 1.8f, 0.04f }, { 2.1f, 0.2f }, { 2.45f, 0.275f }, { 2.9f, 0.325f }, { 3.3f, 0.35f }, { 3.65f, 0.35f }, { 3.95f, 0.27f }, { 4.2f, 0.1f } };
		constexpr int32 Last = UE_ARRAY_COUNT(Table) - 1;
		for (int32 i = 0; i < Last; ++i)
			if (Out < Table[i + 1][0]) return FMath::Lerp(Table[i][1], Table[i + 1][1], (Out - Table[i][0]) / (Table[i + 1][0] - Table[i][0]));
		return 0.f;
	}

	/** What the model plays right now. The eyes in the hole get out of the way when somebody comes down. */
	void Moves(const FDrain& D, FName& Clip, float& Time) const
	{
		if (D.bClosing) { Clip = "Drain_Close"; Time = FMath::Min(D.T, ClipSeconds("Drain", Clip)); return; }
		const float Long = ClipSeconds("Drain", "Drain_Open");
		if (D.T < Long) { Clip = "Drain_Open"; Time = D.T; return; }
		Clip = D.Plug || D.Free > -Gap || D.In.ContainsByPredicate([](const FSwimmer& X) { return !X.bUnder && X.U > 0.7f; }) ? "Drain_Gulp" : "Drain_Swirl";
		Time = FMath::Fmod(D.T - Long, FMath::Max(ClipSeconds("Drain", Clip), 0.05f));
	}

	/** Whoever comes too close loses their feet and goes round. Not the ones in the air, and not bosses. */
	void Swallow(FDrain& D) const
	{
		if (D.In.Num() >= MostIn) return;
		for (FSurfer* S : Near(D.Middle(), D.W.Radius, D.W))
		{
			if (D.In.Num() >= MostIn) return;
			if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || Crowd().InAir(*S)) continue;
			// They have to stay until the burp.
			if (!Catch(*S, Pops + D.W.Seconds - D.T + Burps + 0.3f, ESurferClip::Slide)) continue;
			FSwimmer X;
			X.Id = S->Id;
			const FVector P = D.Place.InverseTransformPosition(S->Pos);
			X.Start = FMath::Max(P.Size2D() / 100., 0.8);
			X.Angle = FMath::Atan2(P.Y, P.X);
			X.bWide = S->Info->PushTaken < WidePush;
			D.In.Add(X);
		}
	}

	/** Moves everybody who is in it: round and round, closer and closer, and down one after the other. */
	void Carry(FDrain& D, float Dt) const
	{
		if (D.Plug && !Who(D.Plug)) { D.Plug = 0; D.Free = Gap; }
		for (int32 i = 0; i < D.In.Num(); ++i)
		{
			FSwimmer& X = D.In[i];
			FSurfer* S = Who(X.Id);
			if (!S || S->Mood != ESurferMood::Held) { if (D.Plug == X.Id) D.Plug = 0; D.In.RemoveAt(i--); continue; }
			if (S->HoldUntil - Now() < 0.05) { Spit(D, *S); if (D.Plug == X.Id) D.Plug = 0; D.In.RemoveAt(i--); continue; }
			if (X.bUnder) { S->Pos = D.Middle(); S->FlatUntil = Now() + 0.3; continue; }
			const bool bPlug = D.Plug == X.Id;
			// The hole is theirs when nobody went down just now and nobody is stuck in it.
			const bool bFree = !D.bClosing && !D.Plug && D.Free <= 0.f;
			const float Most = bPlug ? 1.f : X.bWide ? WideWaitsAt : WaitsAt, Next = X.U + Dt / Slide;
			X.Angle += (5.4f * FMath::Sqrt(X.U) + 1.f) / Slide * Dt;
			if (bPlug || Next <= Most) X.U = FMath::Min(Next, 1.f);
			else if (bFree || X.U > Most)
			{
				if (X.U <= Most && bFree) { if (X.bWide) D.Plug = X.Id; else D.Free = Gap; }
				X.U = FMath::Min(Next, 1.f);
			}
			if (X.U >= 1.f && !X.bWide)
			{
				X.bUnder = true;
				Fx().Splash(D.Middle(), 0.5f);
				Say("whirlpool_swallow", D.Middle(), 0.6f);
				S->Pos = D.Middle(); S->FlatUntil = Now() + 0.3;
				continue;
			}
			// The last part leads into the hole itself. Wide ones end up sitting in the middle, up to the belly.
			const float In = Eased((X.U - WaitsAt) / (1.f - WaitsAt));
			const float Out = FMath::Lerp(X.Start, 0.75f, FMath::Pow(X.U, 1.7f)) * (1.f - In);
			const float High = FMath::Lerp(WaterAt(Out), X.bWide ? -0.25f : -1.2f, In);
			FVector P = D.Place.TransformPosition(FVector(FMath::Cos(X.Angle) * Out, FMath::Sin(X.Angle) * Out, High) * 100.);
			// Nobody sinks into the ground outside of the model.
			if (Out > 4.f) P.Z = Floor(FVector2f(P.X, P.Y), S->Pos.Z);
			S->Pos = FMath::VInterpTo(S->Pos, P, Dt, 14.f);
			S->Yaw = X.bWide && bPlug && In > 0.5f ? S->Yaw + Dt * 40.f : YawAlong(D.Place.TransformVectorNoScale(FVector(-FMath::Sin(X.Angle), FMath::Cos(X.Angle), 0)));
			S->HoldClip = bPlug && In > 0.5f ? ESurferClip::HotFeet : In > 0.3f ? ESurferClip::Spun : ESurferClip::Slide;
		}
	}

	/** One bite of the damage for everybody around it. It also slows whoever can still walk. */
	void Bite(int32 k)
	{
		const FShot W = Drains[k].W; const FVector Middle = Drains[k].Middle();
		for (FSurfer* S : Near(Middle, W.Radius, W))
		{
			if (S->bDead) continue; // beaten by a hit that jumped on
			// The kick leads into the hole, not away from it.
			const FVector Way = Middle - S->Pos;
			FBlow Blow; Blow.End = ESurferClip::Spun;
			Blow.Kick = Way.GetSafeNormal2D() * FMath::Min(Way.Size2D() * 1.2, 330.) + Skyward(380);
			if (S->Mood == ESurferMood::Held) Wound(*S, W.Damage * BiteEvery, W, Blow);
			else Strike(*S, W.Damage * BiteEvery, W, Blow);
			if (!Drains.IsValidIndex(k)) return; // that ended the round
		}
	}

	/** Out again, up and away. */
	void Spit(const FDrain& D, FSurfer& S) const
	{
		FVector Way = (S.Pos - D.Middle()).GetSafeNormal2D();
		if (Way.IsNearlyZero()) Way = Toward(Dice().FRandRange(0.f, 360.f));
		S.FlatUntil = 0;
		S.Pos.Z = FMath::Max(S.Pos.Z, D.Middle().Z + 30.);
		Release(S, Way * Dice().FRandRange(200.f, 420.f) + Skyward(Dice().FRandRange(650.f, 950.f)));
	}

	void Burp(FDrain& D) const
	{
		D.bBurped = true;
		for (const FSwimmer& X : D.In)
			if (FSurfer* S = Who(X.Id); S && S->Mood == ESurferMood::Held) Spit(D, *S);
		D.In.Reset(); D.Plug = 0;
		if (!D.bSeen) return;
		Fx().Foam(D.Middle(), 1.2f);
		Fx().Splash(D.Middle() + Skyward(40), 0.8f);
	}

	/** Looks once for the numbers that the material of the drain reads its holes from. */
	bool CanCut()
	{
		if (!bAsked) { bAsked = true; Holes = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Art/Props/MPC_Holes.MPC_Holes"), nullptr, LOAD_NoWarn | LOAD_Quiet); }
		return Holes.IsValid();
	}

	/** Tells the material where the holes are. A width of 0 means there is none. */
	void Cut(const TArray<FVector4>& Open, const TArray<FVector>& Up)
	{
		static const FName Where[MostHoles] = { "Hole0", "Hole1", "Hole2", "Hole3" }, Ups[MostHoles] = { "Up0", "Up1", "Up2", "Up3" };
		for (int32 i = 0; i < MostHoles; ++i)
		{
			const bool bOne = i < Open.Num();
			UKismetMaterialLibrary::SetVectorParameterValue(&Round(), Holes.Get(), Where[i], bOne ? FLinearColor((float)Open[i].X, (float)Open[i].Y, (float)Open[i].Z, (float)Open[i].W) : FLinearColor(0, 0, 0, 0));
			UKismetMaterialLibrary::SetVectorParameterValue(&Round(), Holes.Get(), Ups[i], bOne ? FLinearColor((float)Up[i].X, (float)Up[i].Y, (float)Up[i].Z, 0) : FLinearColor(0, 0, 1, 0));
		}
		bCut = Open.Num() > 0;
	}
};

static TWeaponAct<TEvolvingAct<FDrainAct, FWalkaboutAct>> BlackHoleDrain(TEXT("BlackHoleDrain"), TEXT("Drains"));

static FTunePageMaker WalkaboutLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Drain, Walkabout: it roams for"), TEXT("s"), TEXT("BlackHoleDrain"), FWalkaboutAct::WalkSeconds, 1, 2, 30, 0);
	FTricks::Line(P, TEXT("Drain, Walkabout: how fast it walks"), TEXT("m/s"), TEXT("BlackHoleDrain"), FWalkaboutAct::WalkSpeed, 0.5, 1, 12, 1);
	FTricks::Line(P, TEXT("Drain, Walkabout: damage of the water, share of the drain"), TEXT(""), TEXT("BlackHoleDrain"), FWalkaboutAct::WalkDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Drain, Walkabout: surfers per bite"), TEXT(""), TEXT("BlackHoleDrain"), FWalkaboutAct::LunchCount, 1, 0, 10, 0);
	FTricks::Line(P, TEXT("Drain, Walkabout: damage of a bite, share of the drain in a second"), TEXT(""), TEXT("BlackHoleDrain"), FWalkaboutAct::LunchDamage, 0.5, 0, 12, 1);
	FTricks::Line(P, TEXT("Drain, Walkabout: pause between two bites"), TEXT("s"), TEXT("BlackHoleDrain"), FWalkaboutAct::LunchPause, 0.5, 0, 8, 1);
}, FTricks::Shown);
