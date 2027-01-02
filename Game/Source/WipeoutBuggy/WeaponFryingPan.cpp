#include "WeaponTrick.h"

/**
 * Frying Pan, the mini evolution of the fire trail. Drive a circle, and the moment your trail closes it, a black iron pan stands inside.
 * Everybody in it hops with a hot bottom, while a pat of butter in sunglasses enjoys himself.
 */
class FFryingPanAct : public FTrickAct
{
	struct FTile { FVector At; double Until = 0; };
	struct FCook { int32 Id = 0; FVector From; float T = 0, Phase = 0; };
	struct FPan
	{
		FShot W;
		FVector At;
		FQuat Tilt;
		/** Radius in metres, and the way the handle and the butter look. */
		float Radius = 6, T = 0, Yaw = 0, ButterYaw = 0, Next = 0;
		bool bButter = false, bMelts = false, bLeaves = false;
		TArray<FCook> Cooks;
		TArray<FVector> Bubbles;
		TArray<FPropMemo> BubbleMemos;
		FPropMemo Memo, ButterMemo;
	};
	TArray<FTile> Trail;
	TArray<FPan> Pans;

	/** From the art: Pan_Size is no movement but the size, from 4 to 16 m in one second. It appears and leaves by playing it, in this time. */
	static constexpr float Smallest = 4.f, Biggest = 16.f, SizeTime = 0.33f;
	/** In cm: the fire keeps this much room around the pan, the butter lies this high and the surfers stand this high. */
	static constexpr float FireRoom = 170.f, ButterUp = 28.f, FloorUp = 22.f;
	static constexpr int32 MostBubbles = 30, MostCooks = 30, FewestTiles = 8;

public:
	/** F1: puts a pan in front of the car, without driving a circle. */
	static inline bool bDropOne = false;
	static inline float DropRadius = 7.f;
	static inline FTrickNumber StayFor = FTrickNumber(TEXT("StayFor"), 6.f);
	/** How close the trail has to come to itself, and the smallest loop that counts. */
	static inline FTrickNumber CloseTo = FTrickNumber(TEXT("CloseTo"), 4.5f);
	static inline FTrickNumber SmallestLoop = FTrickNumber(TEXT("SmallestLoop"), 5.5f);
	/** Damage in the pan, as a share of what the burning trail does. */
	static inline FTrickNumber PanHit = FTrickNumber(TEXT("PanHit"), 0.35f);
	static inline FTrickNumber HopHigh = FTrickNumber(TEXT("HopHigh"), 1.15f);

	virtual TArray<FName> Pieces() const override { return { "Pan", "Butter", "Sizzle" }; }
	virtual bool KeepsWeapon() const override { return true; }
	virtual void Clear() override { Trail.Reset(); Pans.Reset(); bDropOne = false; }
	virtual bool Fire(const FShot& W) override { return true; }

	/** A new tile of the trail. Does it touch an old one that still burns? Then what's between them is a loop. */
	virtual void LandedAt(const FVector& At, const FShot& W) override
	{
		const double T = Now();
		Trail.RemoveAll([T](const FTile& O) { return T >= O.Until; });
		if (Trail.Num() && FVector::DistSquared2D(Trail.Last().At, At) > FMath::Square(900.f)) Trail.Reset(); // a jump or a break leaves a hole in the ring
		FTile New; New.At = At; New.Until = T + W.Seconds;
		Trail.Add(New);
		for (int32 i = 0; i < Trail.Num() - FewestTiles; ++i)
		{
			if (FVector::DistSquared2D(Trail[i].At, At) > FMath::Square(Tuned(CloseTo) * 100.f) || FMath::Abs(Trail[i].At.Z - At.Z) > 300.) continue;
			if (Close(i, W)) { Trail.Reset(); return; }
		}
	}

	virtual void Move(float Dt) override
	{
		if (bDropOne)
		{
			bDropOne = false;
			FVector At = CarAt() + Ahead() * (DropRadius * 100. + 500.);
			if (IsOn()) Serve(At, FMath::Clamp(DropRadius, 3.f, Biggest), CarAt(), Shot());
		}
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Pans.Num(); ++k)
		{
			FPan& P = Pans[k];
			const float Was = P.T, Stay = Tuned(StayFor), Melt = ClipSeconds("Butter", "Butter_Melt");
			P.T += Dt;
			if (const float D = FVector::DistSquared(P.At, CarAt()); D < Best) { Best = D; Closest = P.At; }
			if (!P.bButter && P.T >= SizeTime) { P.bButter = true; Say("pan_butter_drop", P.At); }
			if (!P.bMelts && P.T >= Stay - Melt) { P.bMelts = true; Say("pan_butter_melt", P.At); }
			if (!P.bLeaves && P.T >= Stay)
			{
				// Whoever is still standing flies out
				P.bLeaves = true;
				Say("pan_gone", P.At);
				for (const FCook& C : P.Cooks) if (FSurfer* S = Who(C.Id); S && S->Mood == ESurferMood::Held) { Release(*S, (S->Pos - P.At).GetSafeNormal2D() * 350. + Skyward(650)); S->AngryUntil = 0; }
				P.Cooks.Reset();
			}
			if (P.T >= SizeTime * 0.5f && !P.bLeaves)
			{
				P.Next -= Dt;
				if (P.Next <= 0.f) { P.Next = 0.5f; Fry(k); if (!Pans.IsValidIndex(k)) return; }
			}
			if (Was < SizeTime && P.T >= SizeTime) Shake(P.At, 0.4f);
			Hop(P, Dt);
		}
		Pans.RemoveAll([this](const FPan& P) { return P.T >= Tuned(StayFor) + SizeTime; });
		if (Best < MAX_flt) Hum("pan_sizzle_loop", Closest);
	}

	virtual void Draw() override
	{
		for (FPan& P : Pans)
		{
			const float In = Eased(P.T / SizeTime), Bye = P.bLeaves ? 1.f - Eased((P.T - Tuned(StayFor)) / SizeTime) : 1.f, Wide = FMath::Max(P.Radius * FMath::Min(In, Bye), 0.1f);
			const float Small = FMath::Min(Wide / Smallest, 1.f);
			Put("Pan", FTransform(P.Tilt * FPropArt::Facing(P.Yaw), P.At, FVector(Small)), "Pan_Size", FMath::Clamp((Wide - Smallest) / (Biggest - Smallest), 0.f, 1.f), &P.Memo);
			if (!P.bButter || P.bLeaves) continue;
			const float Fat = 0.55f + 0.06f * P.Radius, Dropped = P.T - SizeTime, Drop = ClipSeconds("Butter", "Butter_Drop"), Melted = P.T - (Tuned(StayFor) - ClipSeconds("Butter", "Butter_Melt"));
			const FName Clip = P.bMelts ? "Butter_Melt" : Dropped < Drop ? "Butter_Drop" : "Butter_Rest";
			const float Time = P.bMelts ? FMath::Max(Melted, 0.f) : Dropped < Drop ? Dropped : FMath::Fmod(Dropped - Drop, ClipSeconds("Butter", "Butter_Rest"));
			const FVector Behind = -Toward(P.ButterYaw) * (P.Radius * 25.);
			Put("Butter", FTransform(P.Tilt * FPropArt::Facing(P.ButterYaw), P.At + P.Tilt.RotateVector(Behind + Skyward(ButterUp)), FVector(Fat)), Clip, Time, &P.ButterMemo);
			// A few big patches instead of many small ones in a big pan
			const float Each = FMath::Clamp(P.Radius / 6.f, 1.f, 2.2f);
			for (int32 i = 0; i < P.Bubbles.Num(); ++i)
				Put("Sizzle", FTransform(P.Tilt * FPropArt::Facing(i * 67.f), P.At + P.Tilt.RotateVector(P.Bubbles[i]), FVector(Each)), "Sizzle_Loop", FMath::Fmod(Clock() + i * 0.37f, ClipSeconds("Sizzle", "Sizzle_Loop")), &P.BubbleMemos[i]);
		}
	}

private:
	/** The tiles from this one to the last are a closed loop. False if it's too small for a pan. */
	bool Close(int32 First, const FShot& W)
	{
		// Area and middle of what they go around
		const FVector Base = Trail[First].At;
		double Area = 0, X = 0, Y = 0, Z = 0;
		const int32 N = Trail.Num() - First;
		for (int32 i = 0; i < N; ++i)
		{
			const FVector A = Trail[First + i].At - Base, B = Trail[First + (i + 1) % N].At - Base;
			const double Cross = A.X * B.Y - B.X * A.Y;
			Area += Cross * 0.5; X += (A.X + B.X) * Cross; Y += (A.Y + B.Y) * Cross; Z += A.Z / N;
		}
		if (FMath::Abs(Area) < PI * FMath::Square(Tuned(SmallestLoop) * 100.f)) return false;
		const FVector Mid = Base + FVector(X / (6. * Area), Y / (6. * Area), Z);
		float Tight = MAX_flt;
		for (int32 i = First; i < Trail.Num(); ++i) Tight = FMath::Min(Tight, float(FVector::Dist2D(Trail[i].At, Mid)));
		// A dented loop gets a smaller pan, so that it never stands in the fire.
		const float Loop = FMath::Min(FMath::Sqrt(float(FMath::Abs(Area)) / PI), Tight * 1.15f);
		Serve(Mid, FMath::Clamp((Loop - FireRoom) / 100.f, 3.f, Biggest), Trail.Last().At, W);
		return true;
	}

	/** The handle points to where the car came through. */
	void Serve(const FVector& Mid, float Radius, const FVector& Handle, const FShot& W)
	{
		if (Pans.Num() >= 2) return;
		FPan P;
		P.W = W; P.Radius = Radius; P.At = Mid;
		P.At.Z = Floor(FVector2f(Mid.X, Mid.Y), Mid.Z);
		P.Yaw = YawAlong(Handle - Mid); P.ButterYaw = YawAlong((Car() ? Car()->CameraPlace().GetLocation() : CarAt()) - Mid);
		// Half of the ground's tilt, and up until no rim is in the ground
		const float R = Radius * 100.f;
		float High[8];
		for (int32 i = 0; i < 8; ++i) { const FVector2f Q(P.At.X + FMath::Cos(i * PI / 4.f) * R, P.At.Y + FMath::Sin(i * PI / 4.f) * R); High[i] = FMath::Clamp(Floor(Q, P.At.Z) - float(P.At.Z), -R * 0.5f, R * 0.5f); }
		const FVector Up = FVector(-(High[0] - High[4]) * 0.5, -(High[2] - High[6]) * 0.5, 2. * R).GetSafeNormal();
		P.Tilt = FQuat::FindBetweenNormals(FVector::UpVector, Up);
		float Lift = 0.f;
		for (int32 i = 0; i < 8; ++i) Lift = FMath::Max(Lift, High[i] - float(P.Tilt.RotateVector(FVector(FMath::Cos(i * PI / 4.f) * R, FMath::Sin(i * PI / 4.f) * R, 0)).Z));
		P.At.Z += FMath::Min(Lift, 250.f);
		// Spread out evenly, like the seeds of a sunflower
		const int32 N = FMath::Clamp(FMath::RoundToInt(PI * Radius * Radius / 5.f), 6, MostBubbles);
		for (int32 i = 0; i < N; ++i) P.Bubbles.Add(Toward(i * 137.5f) * (R * 0.85f * FMath::Sqrt((i + 0.5f) / N)) + Skyward(ButterUp));
		P.BubbleMemos.SetNum(N);
		Say("pan_closes", P.At, 1.f, FMath::GetMappedRangeValueClamped(FVector2f(Smallest, Biggest), FVector2f(1.15f, 0.9f), Radius));
		Fx().Ring(P.At, R, Fiery, 0.5f);
		Pans.Add(MoveTemp(P));
	}

	/** Twice a second, everybody in the pan. */
	void Fry(int32 k)
	{
		FPan& P = Pans[k];
		const FShot W = P.W;
		const float Left = Tuned(StayFor) - P.T;
		int32 Loud = 0;
		for (FSurfer* S : Near(P.At, P.Radius * 100.f, W))
		{
			if (S->bDead || Crowd().InAir(*S)) continue;
			const FVector From = S->Pos;
			S->HotUntil = Now() + 0.7;
			if (Left > 0.5f && P.Cooks.Num() < MostCooks && Grab(*S, Left + 0.1f, ESurferClip::HotFeet))
			{
				FCook C; C.Id = S->Id; C.From = From; C.Phase = Dice().FRand();
				P.Cooks.Add(C);
				if (Loud++ < 2) Say("surfer_voice_hot", From);
			}
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = Toward(Dice().FRandRange(0.f, 360.f)) * 300. + Skyward(Dice().FRandRange(900.f, 1300.f));
			// They can't be stopped or pushed out of a pan they are held in
			Wound(*S, W.Damage * 0.5f * Tuned(PanHit), W, Blow);
			if (!Pans.IsValidIndex(k)) return;
		}
	}

	/** Sit down, notice, hop. */
	void Hop(FPan& P, float Dt) const
	{
		for (FCook& C : P.Cooks)
		{
			C.T += Dt;
			FSurfer* S = Who(C.Id);
			if (!S || S->Mood != ESurferMood::Held) { C.Id = 0; continue; }
			if (C.T > LongestHold - 0.2f) { Release(*S, Skyward(500)); S->AngryUntil = 0; C.Id = 0; continue; }
			const FVector Flat(C.From.X - P.At.X, C.From.Y - P.At.Y, 0);
			const FVector In = Flat.GetClampedToMaxSize(P.Radius * 88.); // not into the wall
			const float A = FMath::Clamp((FMath::Frac(C.T + C.Phase) - 0.17f) / 0.66f, 0.f, 1.f);
			S->Pos = FMath::Lerp(C.From, P.At + P.Tilt.RotateVector(In + Skyward(FloorUp)), Eased(C.T / 0.25f)) + Skyward(Tuned(HopHigh) * 100.f * 4.f * A * (1.f - A));
			S->Yaw += Dt * 90.f;
		}
		P.Cooks.RemoveAll([](const FCook& C) { return !C.Id; });
	}
};

static TWeaponAct<TLateAct<FFryingPanAct>> FryingPan(TEXT("FireTrail+"), TEXT("Flames"));

static FTunePageMaker FryingPanLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	P.Action(TEXT("Fire trail, Frying Pan: put one in front of the car"), [] { FFryingPanAct::bDropOne = true; });
	P.Number(TEXT("Fire trail, Frying Pan: size of that one"), TEXT("m"), "TrickFireTrailDrop", 1, 3, 16, 0, [] { return FFryingPanAct::DropRadius; }, [](double V) { FFryingPanAct::DropRadius = V; }).Starts(7);
	FTricks::Line(P, TEXT("Fire trail, Frying Pan: it stays for"), TEXT("s"), TEXT("FireTrail"), FFryingPanAct::StayFor, 0.5, 3, 15, 1);
	FTricks::Line(P, TEXT("Fire trail, Frying Pan: how close the circle has to come to itself"), TEXT("m"), TEXT("FireTrail"), FFryingPanAct::CloseTo, 0.5, 2, 12, 1);
	FTricks::Line(P, TEXT("Fire trail, Frying Pan: smallest circle that counts"), TEXT("m"), TEXT("FireTrail"), FFryingPanAct::SmallestLoop, 0.5, 4, 16, 1);
	FTricks::Line(P, TEXT("Fire trail, Frying Pan: damage in it"), TEXT("times the trail's"), TEXT("FireTrail"), FFryingPanAct::PanHit, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Fire trail, Frying Pan: how high they hop"), TEXT("m"), TEXT("FireTrail"), FFryingPanAct::HopHigh, 0.1, 0, 4, 2);
}, FTricks::Shown);
