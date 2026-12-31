#include "WeaponTrick.h"

/**
 * Walkies, the mini evolution of the tornado drift. The tornado is called Fluffy, he bites, and so he's on a lead.
 * He trails behind the car and to one side. Steer, and he swings across to the other side, late and too far, through everybody in between.
 */
class FLeashedTornado : public FTrickAct
{
	enum class EStep : uint8 { Away, Appear, Loop, Shake };
	static constexpr int32 Seats = 8;
	FShot W0;
	EStep Step = EStep::Away;
	FVector At = FVector::ZeroVector;
	/** Way is where he is from the car, as a yaw, and Swing how fast that changes. Side is 1 or -1. */
	float T = 0, Way = 0, Swing = 0, Side = 1, CarWas = 0, Turning = 0, Left = 0, Check = 0;
	struct FSeat { int32 Id = 0; float T = 0; FVector From; };
	FSeat Riders[Seats];
	FPropMemo Memo, KnotMemo, LeadMemos[24];
	double Barked = 0;

	/** From the art: made for a radius of 3 m. He shakes from frame 5 to 25, at 24 a second. The knot sits this high on the washing machine, and the lead starts here on the knot, in cm. */
	static constexpr float ArtRadius = 300.f, ShakeFrom = 4 / 24.f, ShakeTo = 24 / 24.f, KnotUp = 74.f, KnotOut = 32.f, KnotHigh = 13.f, LeadWide = 1.35f;
	static constexpr int32 MostLead = 24;

public:
	float Spread = 1.f;
	bool bLeader = true;
	void Finish() { Left = 0.f; }

	static inline FTrickNumber LeadLong = FTrickNumber(TEXT("LeadLong"), 11.f);
	/** Degrees to the side of the lead. */
	static inline FTrickNumber Aside = FTrickNumber(TEXT("Aside"), 40.f);
	/** How strongly the lead pulls him over. More swings faster, and further past. */
	static inline FTrickNumber Pull = FTrickNumber(TEXT("Pull"), 16.f);
	/** Times the seconds of the tornado. */
	static inline FTrickNumber Longer = FTrickNumber(TEXT("Longer"), 1.5f);
	/** One Fluffy instead of two tornadoes, so he hits harder. */
	static inline FTrickNumber Bite = FTrickNumber(TEXT("Bite"), 1.6f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);

	virtual TArray<FName> Pieces() const override { return { "Walkies", "Lead", "LeadKnot" }; }
	virtual void Clear() override { Step = EStep::Away; T = Left = Swing = 0; for (FSeat& R : Riders) R = FSeat(); }

	/** Every drift calls him, or lets him stay longer. */
	virtual bool Fire(const FShot& W) override
	{
		if (!Car()) return false;
		W0 = W;
		Left = FMath::Max(Left, W.Seconds * Tuned(Longer));
		if (Step == EStep::Appear || Step == EStep::Loop) return true;
		CarWas = YawAlong(Ahead());
		Side = FVector::DotProduct(Car()->GetState().Velocity, FVector(-Ahead().Y, Ahead().X, 0)) >= 0. ? 1.f : -1.f; // where the drift goes
		Way = FTricks::LeadAngle(CarWas, Side * Spread * Tuned(Aside)); Swing = 0.f; Turning = 0.f; Check = 0.f;
		Follow(0.f);
		Next(EStep::Appear);
		if (bLeader) Say("fluffy_appear", At);
		Fx().Ring(At, W.Radius, Sea, 0.4f);
		if (bLeader) Shake(At, 0.25f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (Step == EStep::Away) return;
		T += Dt; Left -= Dt;
		Follow(Dt);
		if (Step == EStep::Appear && T >= ClipSeconds("Walkies", "Fluffy_Appear")) Next(EStep::Loop);
		if (Step == EStep::Loop && (Left <= 0.f || Level() <= 0)) { Next(EStep::Shake); if (bLeader) Say("fluffy_shake", At); }
		if (Step == EStep::Shake)
		{
			// Like a wet dog, one after the other
			for (int32 i = 0; i < Seats; ++i) if (T >= FMath::Lerp(ShakeFrom, ShakeTo, float(i) / Seats)) Throw(Riders[i]);
			if (T >= ClipSeconds("Walkies", "Fluffy_Shake")) { Next(EStep::Away); return; }
		}
		else
		{
			if (bLeader) Hum("fluffy_loop", At);
			Check -= Dt;
			if (Step == EStep::Loop || T > 0.6f)
			{
				Catches(Dt);
				if (Check <= 0.f) { Check = 0.5f; if (!Blow()) return; }
			}
		}
		Ride(Dt);
	}

	virtual void Draw() override
	{
		if (Step == EStep::Away || !Car()) return;
		const FName Clip = Now2();
		Put("Walkies", Place(), Clip, Time(), &Memo);
		// He's on the lead from the moment the collar snaps shut until he's gone.
		if (AArsenal::bHideParts || (Step == EStep::Appear && T < 0.7f) || (Step == EStep::Shake && T > ShakeTo)) return;
		const FTransform Machine = OnPart();
		const float Scale = float(Machine.GetScale3D().X);
		const FVector Foot = Machine.TransformPosition(FVector(0, 0, KnotUp)), Collar = Place().TransformPosition(Spot("Walkies", "lead", Clip, Time()).GetLocation());
		// The back of both pieces points to him
		const FTransform Knot(FPropArt::Facing(YawAlong(Collar - Foot) + 180.f), Foot, FVector(Scale));
		Put("LeadKnot", Knot, NAME_None, 0.f, &KnotMemo);
		const FVector From = Knot.TransformPosition(FVector(0, -KnotOut, KnotHigh));
		const float Long = float(FVector::Dist(From, Collar));
		const int32 N = FMath::Clamp(FMath::CeilToInt(Long / 100.f), 1, MostLead);
		const auto Along = [&](float A) { return FMath::Lerp(From, Collar, A) - Skyward(20.f * 4.f * A * (1.f - A)); }; // sags a little
		for (int32 i = 0; i < N; ++i)
		{
			const FVector A = Along(float(i) / N), D = Along(float(i + 1) / N) - A;
			Put("Lead", FTransform(FRotationMatrix::MakeFromYZ(-D, FVector::UpVector).ToQuat(), A, FVector(LeadWide, D.Size() / 100. * 1.03, LeadWide)), NAME_None, 0.f, &LeadMemos[i]);
		}
	}

private:
	void Next(EStep To) { Step = To; T = 0.f; }
	FName Now2() const { return Step == EStep::Appear ? "Fluffy_Appear" : Step == EStep::Shake ? "Fluffy_Shake" : "Fluffy_Loop"; }
	float Time() const { return Step == EStep::Loop ? FMath::Fmod(T, ClipSeconds("Walkies", "Fluffy_Loop")) : T; }
	float Big() const { return W0.Radius / ArtRadius * W0.Look * Tuned(Size); }

	/** He looks back at the car, and leans against the swing. */
	FTransform Place() const
	{
		const FVector Out = Toward(Way), Across(-Out.Y, Out.X, 0);
		const FVector Up = (FVector::UpVector - Across * FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(Swing * 0.08f, -12.f, 12.f)))).GetSafeNormal();
		return FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up) * FPropArt::Facing(Way + 180.f), At, FVector(Big()));
	}

	/** A weight on a rope: he wants to be behind and to one side, and gets there late. */
	void Follow(float Dt)
	{
		const float Head = YawAlong(Ahead());
		if (Dt > 0.f)
		{
			Turning = FMath::FInterpTo(Turning, FMath::FindDeltaAngleDegrees(CarWas, Head) / Dt, Dt, 6.f);
			// Turning right throws him to the left, and the other way round
			if (FMath::Abs(Turning) > 35.f && Side * Turning > 0.f) { Side = -Side; if (bLeader) Say("fluffy_lead", CarAt()); }
			const float Off = FMath::FindDeltaAngleDegrees(Way, FTricks::LeadAngle(Head, Side * Spread * Tuned(Aside))), Step2 = FMath::Min(Dt, 0.05f);
			Swing += (Off * Tuned(Pull) - Swing * 3.6f) * Step2;
			Way += Swing * Step2;
		}
		CarWas = Head;
		const FVector C = CarAt();
		FVector To = C + Toward(Way) * (Tuned(LeadLong) * 100.f);
		To.Z = Floor(FVector2f(To.X, To.Y), C.Z);
		At = Dt > 0.f ? FVector(To.X, To.Y, FMath::FInterpTo(float(At.Z), float(To.Z), Dt, 8.f)) : To;
	}

	void Throw(FSeat& R) const
	{
		FSurfer* S = Who(R.Id);
		if (S && S->Mood == ESurferMood::Held) { Release(*S, (S->Pos - At).GetSafeNormal2D() * 800. + Skyward(600)); S->AngryUntil = 0; }
		R = FSeat();
	}

	void Catches(float Dt)
	{
		for (FSeat& R : Riders)
		{
			if (R.Id || Dice().FRand() > Dt * 5.f) continue;
			FSurfer* V = Any(Near(At, W0.Radius * Tuned(Size), W0));
			if (!V) return;
			const FVector From = V->Pos;
			if (!Grab(*V, LongestHold, ESurferClip::Spun)) continue;
			R.Id = V->Id; R.T = 0.f; R.From = From;
			if (bLeader && Now() - Barked > 1.8) { Barked = Now(); Say("fluffy_bark", At); }
		}
	}

	void Ride(float Dt)
	{
		static const FName Bones[Seats] = { "catch_1", "catch_2", "catch_3", "catch_4", "catch_5", "catch_6", "catch_7", "catch_8" };
		const FTransform Him = Place();
		for (int32 i = 0; i < Seats; ++i)
		{
			FSeat& R = Riders[i];
			FSurfer* S = R.Id ? Who(R.Id) : nullptr;
			if (!S || S->Mood != ESurferMood::Held) { R = FSeat(); continue; }
			R.T += Dt;
			if (R.T > LongestHold - 0.3f) { Throw(R); continue; }
			// The clip turns around the middle of the body, and the crowd adds that height by itself.
			const FVector To = Him.TransformPosition(Spot("Walkies", Bones[i], Now2(), Time()).GetLocation()) - Skyward(85.f * S->Size);
			S->Pos = FMath::Lerp(R.From, To, Eased(R.T / 0.3f));
			S->Yaw += Dt * 540.f;
		}
	}

	/** Like the old tornado, twice a second. False if that ended the round. */
	bool Blow()
	{
		const FShot W = W0; const FVector Mid = At;
		for (FSurfer* S : Near(Mid, W.Radius * Tuned(Size), W))
		{
			if (S->bDead) continue;
			const int32 Id = S->Id;
			const FVector D = (S->Pos - Mid).GetSafeNormal2D();
			const bool bFalls = !TooHeavy(*S) && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly && Dice().FRand() < 0.5f;
			FBlow Hit; Hit.End = ESurferClip::Spun; Hit.Kick = FVector(-D.Y * 750. + D.X * 350., D.X * 750. + D.Y * 350., Dice().FRandRange(800.f, 1200.f));
			Strike(*S, W.Damage * 0.5f * Tuned(Bite), W, Hit);
			if (Step == EStep::Away) return false;
			if (FSurfer* V = bFalls ? Who(Id) : nullptr; V && V->Mood != ESurferMood::Held) Crowd().KnockDown(*V, FVector(-D.Y * 520., D.X * 520., 620.));
		}
		return true;
	}
};

/** A separate lead, swing, bite clock and set of passengers for each tornado.
 * Keep their places while they shake off the last riders, including after an endless swap. */
class FWalkiesAct : public FLeashedTornado
{
	TArray<FLeashedTornado> Pack;

public:
	virtual void Clear() override
	{
		FLeashedTornado::Clear();
		for (FLeashedTornado& Other : Pack) Other.Clear();
	}

	virtual bool Fire(const FShot& W) override
	{
		const int32 Extra = FTricks::bPack ? FTricks::Extras(W) : 0;
		// One on each side, then space the leads across the back of the car.
		const float Edge = Extra < 2 ? 1.f : Extra == 2 ? 1.4f : 1.8f;
		Spread = Edge;
		if (!FLeashedTornado::Fire(W)) return false;
		while (Pack.Num() < Extra) Pack.AddDefaulted();
		for (int32 i = 0; i < Extra; ++i)
		{
			FLeashedTornado& Other = Pack[i];
			Other.Arms = Arms; Other.Weapon = Weapon; Other.bLeader = false;
			Other.Spread = Edge * (2.f * i / Extra - 1.f);
			Other.Fire(W);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		const int32 Extra = FTricks::bPack && IsOn() ? Arms->Power().ExtraCount : 0;
		if (!IsOn()) Finish();
		FLeashedTornado::Move(Dt);
		for (int32 i = 0; i < Pack.Num(); ++i)
		{
			if (i >= Extra) Pack[i].Finish();
			Pack[i].Move(Dt);
		}
	}

	virtual void Draw() override
	{
		FLeashedTornado::Draw();
		for (FLeashedTornado& Other : Pack) Other.Draw();
	}
};

static TWeaponAct<TLateAct<FWalkiesAct>> Walkies(TEXT("TornadoDrift+"), TEXT("Tornadoes"));

static FTunePageMaker WalkiesLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Tornado drift, Walkies: length of the lead"), TEXT("m"), TEXT("TornadoDrift"), FWalkiesAct::LeadLong, 0.5, 6, 20, 1);
	FTricks::Line(P, TEXT("Tornado drift, Walkies: how far to the side he goes"), TEXT("degrees"), TEXT("TornadoDrift"), FWalkiesAct::Aside, 5, 0, 90, 0);
	FTricks::Line(P, TEXT("Tornado drift, Walkies: how hard steering swings him"), TEXT(""), TEXT("TornadoDrift"), FWalkiesAct::Pull, 1, 3, 40, 0);
	FTricks::Line(P, TEXT("Tornado drift, Walkies: how long he stays"), TEXT("times the tornado"), TEXT("TornadoDrift"), FWalkiesAct::Longer, 0.1, 0.5, 5, 1);
	FTricks::Line(P, TEXT("Tornado drift, Walkies: damage"), TEXT("times the tornado's"), TEXT("TornadoDrift"), FWalkiesAct::Bite, 0.1, 0, 5, 1);
	FTricks::Line(P, TEXT("Tornado drift, Walkies: size"), TEXT("times"), TEXT("TornadoDrift"), FWalkiesAct::Size, 0.05, 0.4, 2, 2);
}, FTricks::Shown);
