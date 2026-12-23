#include "FxField.h"
#include "TunePanel.h"
#include "WeaponSteady.h"

/**
 * Squirt gun. A goldfish shoots the water he sits in. One steady jet at the closest surfer goes on through everybody behind, and doesn't stop as long as there is somebody.
 * His bowl gets emptier while he does, he panics, and a wave fills it up again. That's only for show: the jet never waits for it.
 *
 * Mini evolution, Fire Drill: a hydrant and a helmet. Now and then the hose gets loose and whirls around the car once, and everybody it hits goes down.
 */
class FSquirtAct : public FSteadyAct
{
	struct FJet { int32 Target = 0; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float Long = 0; FPropMemo Memo; };
	struct FWet { int32 Id = 0; double Until = 0; FVector At = FVector::ZeroVector; FPropMemo Memo; };
	struct FHose { FShot W; float T = -1.f, Start = 0; TSet<int32> Done; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; FPropMemo Memo; };
	TArray<FJet> Jets;
	TArray<FWet> Wet;
	FHose Hose;
	FShot Set;
	double NextHose = 0;
	/** How full his bowl is. */
	float Tank = 1.f;
	bool bRefill = false;
	FPropMemo Water, Fish;

	/** From the art, in cm: the top of the stand, the nozzle and the bottom of the bowl seen from there, and how high the water stands in a full bowl. */
	static constexpr float Stand = 27.f, FullBowl = 28.1f;
	static inline const FVector Nozzle = FVector(0, 45, 16.5), Bowl = FVector(0, -7.5, 26.5);
	/** The art's jet is this long. It comes out this fast. */
	static constexpr float JetLong = 1000.f, JetSpeed = 6500.f;
	/** The bowl never gets emptier than this, so the fish still looks out. */
	static constexpr float Lowest = 0.55f, DrainFor = 13.f, RefillFor = 0.55f;
	static constexpr float Skims = 45.f, MostTilt = 14.f;
	static constexpr int32 JetsSeen = 5, SplashesSeen = 10;

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber JetShare = FTrickNumber(TEXT("JetShare"), 0.88f); // the jets' damage. The hose gets the rest
	static inline FTrickNumber HoseEvery = FTrickNumber(TEXT("HoseEvery"), 8.f); // s
	static inline FTrickNumber HoseReach = FTrickNumber(TEXT("HoseReach"), 11.f); // m
	static inline FTrickNumber HoseTurn = FTrickNumber(TEXT("HoseTurn"), 1.1f); // s for one turn
	static inline FTrickNumber HoseHit = FTrickNumber(TEXT("HoseHit"), 6.f); // damage, as a share of one hit of the jet
	static inline FTrickNumber HosePower = FTrickNumber(TEXT("HosePower"), 6.f); // m/s, how hard they go down
	static inline FTrickNumber HoseCrowd = FTrickNumber(TEXT("HoseCrowd"), 4.f); // so many surfers have to be there

	virtual TArray<FName> Pieces() const override { return { "Squirt_Stand", "Squirt_Gun", "Squirt_Fish", "Squirt_Water", "Drill_Stand", "Drill_Gun", "Drill_Fish", "Water_Jet", "Jet_Splash" }; }
	virtual void Clear() override { Forget(); Jets.Reset(); Wet.Reset(); Hose = FHose(); NextHose = 0; Tank = 1.f; bRefill = false; }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		return Squirt(W);
	}
	virtual bool FireEvolved(const FShot& W) override
	{
		FShot Less = W;
		Less.Damage *= Tuned(JetShare);
		const bool bFired = Squirt(Less);
		if (bFired && Hose.T < 0.f && Now() >= NextHose && (Near(CarAt(), Tuned(HoseReach) * 100.f, W).Num() >= FMath::RoundToInt(Tuned(HoseCrowd)) || Always()))
		{
			Hose = FHose();
			Hose.W = W; Hose.T = 0.f; Hose.Start = Look;
			NextHose = Now() + Tuned(HoseEvery);
			Say("drill_bell", CarAt() + Skyward(150));
			Say("drill_whip", CarAt() + Skyward(150));
		}
		return bFired;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Splash(PartPlace().GetLocation() + Skyward(80), 0.8f); NextHose = Now() + 1.0; }
		if (Level() == 0) { Jets.Reset(); Hose.T = -1.f; }
		TurnTop(Dt, MostTilt);
		const bool bOn = Shining();
		if (!bOn) Jets.Reset();
		for (FJet& J : Jets) { Point(J); J.Long += JetSpeed * Dt; }
		if (bOn && Car()) Hum("squirt_loop", CarAt());
		// The bowl
		if (bRefill || !bOn)
		{
			Tank = FMath::Min(Tank + Dt / (bRefill ? RefillFor : 3.f), 1.f);
			if (Tank >= 1.f) bRefill = false;
		}
		else if ((Tank -= Dt / DrainFor) <= 0.f)
		{
			Tank = 0.f; bRefill = true;
			if (Car()) { Say("squirt_refill", CarAt() + Skyward(120)); Fx().Splash(TopNow(Stand).TransformPosition(Bowl + Skyward(35)), 0.5f); }
		}
		const double T = Now();
		Wet.RemoveAll([T](const FWet& P) { return T > P.Until || P.Until > T + 5.; });
		for (FWet& P : Wet) if (const FSurfer* S = Who(P.Id); S && !S->bDead) P.At = Belly(*S);
		Whirl(Dt);
	}

	virtual void Draw() override
	{
		const float Runs = Round01(Clock(), ClipSeconds("Water_Jet", "Jet_Run"));
		int32 Seen = 0;
		for (FJet& J : Jets) if (++Seen <= JetsSeen) DrawJet(J.From, J.To, J.Long, 0.45f + 0.85f * Set.Look, Runs, J.Memo);
		if (Hose.T >= 0.f) DrawJet(Hose.From, Hose.To, 1.0e6f, 2.4f, Runs, Hose.Memo);
		for (FWet& P : Wet) Put("Jet_Splash", FTransform(Along(CarAt() + Skyward(120) - P.At), P.At, FVector(0.8f * Grown(Set, 0.6f))), "Splash_Loop", Round01(Clock() + 0.07f * (P.Id % 7), ClipSeconds("Jet_Splash", "Splash_Loop")), &P.Memo);
		if (!PartShown()) return;

		const bool bDrill = IsOn(), bOn = Shining() || Hose.T >= 0.f;
		const FName Gun = bDrill ? FName("Drill_Gun") : FName("Squirt_Gun"), Shoots = bDrill ? FName("Drill_Fire") : FName("Gun_Fire"), Rests = bDrill ? FName("Drill_Idle") : FName("Gun_Idle");
		const FTransform Now1 = TopNow(Stand);
		Put(bDrill ? "Drill_Stand" : "Squirt_Stand", PartNow(), NAME_None, 0.f, &Foot);
		Put(Gun, Now1, bOn ? Shoots : Rests, Round01(Clock(), ClipSeconds(Gun, bOn ? Shoots : Rests)), &Top);
		// The water's clip goes from full to one fifth in 24 frames.
		const float Full = FMath::Lerp(Lowest, 1.f, Eased(Tank));
		Put("Squirt_Water", FTransform(Bowl) * Now1, "Water_Level", FMath::Clamp((1.f - Full) / 0.8f, 0.f, 1.f) * ClipSeconds("Squirt_Water", "Water_Level"), &Water);
		const FName Who2 = bDrill ? FName("Drill_Fish") : FName("Squirt_Fish");
		const FName Clip = Tank < 0.25f || Hose.T >= 0.f ? (bDrill ? FName("Chief_Panic") : FName("Fish_Panic")) : bOn ? (bDrill ? FName("Chief_Fire") : FName("Fish_Fire")) : (bDrill ? FName("Chief_Idle") : FName("Fish_Idle"));
		Put(Who2, FTransform(FQuat::Identity, Bowl + Skyward(FullBowl * Full), FVector(0.86f + 0.14f * Tank)) * Now1, Clip, Round01(Clock(), ClipSeconds(Who2, Clip)), &Fish);
	}

private:
	/** It stays on between two hits. */
	bool Shining() const { return !Jets.IsEmpty() && Set.L && Now() - Fired < Set.L->Interval * 1.3f + 0.05f; }

	void DrawJet(const FVector& From, const FVector& To, float Long, float Wide, float Time, FPropMemo& Memo) const
	{
		const FVector D = To - From;
		const double L = FMath::Clamp(double(Long), 40., FMath::Max(D.Size(), 40.));
		Put("Water_Jet", FTransform(Along(D), From, FVector(Wide, L / JetLong, Wide)), "Jet_Run", Time, &Memo);
	}

	bool Squirt(const FShot& W)
	{
		if (!Car()) return false;
		const TArray<FSurfer*> List = Closest(W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const bool bWas = Shining();
		const FVector C = CarAt();
		// It stays on somebody until somebody else is clearly closer, or it would flicker between two.
		const FSurfer* First = List.Num() ? List[0] : nullptr;
		if (const FSurfer* Old = Who(Target); First && Old && !Old->bDead && List.Contains(Old) && FVector::Dist(Old->Pos, C) < FVector::Dist(First->Pos, C) * 1.2) First = Old;
		Target = First ? First->Id : 0;
		Set = W; Fired = Now();

		// One jet after the other: each takes the closest one who is still dry.
		TArray<TPair<int32, FVector>> Hit;
		TSet<int32> Done;
		int32 N = 0;
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			const FSurfer* S = i ? nullptr : First;
			if (i) for (const FSurfer* O : List) if (!O->bDead && !Done.Contains(O->Id)) { S = O; break; }
			if (i && !S) break;
			if (!Jets.IsValidIndex(i)) Jets.AddDefaulted();
			FJet& J = Jets[i];
			J.Target = S ? S->Id : 0;
			if (!bWas) J.Long = 0.f;
			Point(J);
			++N;
			const FVector Way = (J.To - J.From).GetSafeNormal2D();
			for (const FSurfer* O : List) if (!O->bDead && !Done.Contains(O->Id) && (O == S || InJet(*O, J, W.Radius))) { Done.Add(O->Id); Hit.Add({ O->Id, Way }); }
		}
		Jets.SetNum(N);

		for (const TPair<int32, FVector>& H : Hit)
		{
			FSurfer* S = Who(H.Key);
			if (!S) continue;
			Splash(*S);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = H.Value * 320. + Skyward(Dice().FRandRange(400.f, 600.f));
			Strike(*S, W.Damage, W, Blow);
		}
		return true;
	}

	/** The splash stays on somebody as long as the jet does. */
	void Splash(const FSurfer& S)
	{
		const double Until = Now() + 0.3;
		if (FWet* P = Wet.FindByPredicate([&S](const FWet& X) { return X.Id == S.Id; })) { P->Until = Until; return; }
		if (Wet.Num() >= SplashesSeen) return;
		FWet P; P.Id = S.Id; P.Until = Until; P.At = Belly(S);
		Wet.Add(MoveTemp(P));
	}

	/** Both ends of a jet: from the nozzle through its surfer to the end of its reach, and never through the ground. */
	void Point(FJet& J) const
	{
		J.From = Muzzle(Stand, Nozzle);
		const FSurfer* S = Who(J.Target);
		const FVector Mid = S && !S->bDead ? Belly(*S) : J.To.IsZero() ? J.From + Ahead() * 1000. : J.From + (J.To - J.From) * 0.5;
		Reach(J.From, Mid, Set.Reach, J.To);
	}
	void Reach(const FVector& From, const FVector& Through, float Far, FVector& To) const
	{
		const FVector D = Through - From;
		const FVector Way = D.GetSafeNormal2D().IsNearlyZero() ? Ahead() : D.GetSafeNormal2D();
		double Rise = FMath::Clamp(D.Z / FMath::Max(D.Size2D(), 50.), -0.6, 1.5);
		for (int32 k = 2; k <= 6; ++k)
		{
			const double At = Far * k / 6.;
			const FVector P = From + Way * At;
			Rise = FMath::Max(Rise, (Floor(FVector2f(P.X, P.Y), From.Z) + Skims - From.Z) / At);
		}
		To = From + (Way + Skyward(float(FMath::Min(Rise, 1.5)))) * Far;
	}
	static bool InJet(const FSurfer& S, const FJet& J, float Radius)
	{
		const FVector2f A(J.From.X, J.From.Y), Way = FVector2f(J.To.X, J.To.Y) - A;
		const float U = ((S.Flat() - A) | Way) / FMath::Max(Way.SizeSquared(), 1.f);
		if (U < 0.f || U > 1.f || FVector2f::Distance(S.Flat(), A + Way * U) > Radius) return false;
		// Through a kite and through the crowd below it, but not to the bridge above or the gorge below.
		return FMath::Abs(S.Pos.Z - S.Lift - FMath::Lerp(J.From.Z, J.To.Z, (double)U)) < 450.;
	}

	/** One turn around the car. Everybody it passes goes down. */
	void Whirl(float Dt)
	{
		if (Hose.T < 0.f || !Car()) return;
		const float Turn = FMath::Max(Tuned(HoseTurn), 0.2f), Far = Tuned(HoseReach) * 100.f, Before = 360.f * Hose.T / Turn;
		Hose.T += Dt;
		const float After2 = FMath::Min(360.f * Hose.T / Turn, 370.f), Yaw = Hose.Start + After2;
		Hose.From = FromCar() ? TopNow(Stand).TransformPosition(FVector(0, 0, 20)) : CarAt() + Skyward(150);
		Reach(Hose.From, Hose.From + Toward(Yaw) * Far - Skyward(60), Far, Hose.To);
		Fx().Puff(FMath::Lerp(Hose.From, Hose.To, (double)Dice().FRandRange(0.5f, 1.f)), 55.f, Froth, 0.45f, 0.7f);
		Fx().Foam(Hose.To, 0.35f);

		TArray<int32> Hit;
		const FVector C = CarAt();
		for (const FSurfer* S : Near(C, Far, Hose.W))
		{
			if (S->bDead || Hose.Done.Contains(S->Id)) continue;
			const float At = FRotator::ClampAxis(YawAlong(S->Pos - C) - Hose.Start);
			if (At >= Before - 8.f && At <= After2 + 8.f) Hit.Add(S->Id);
		}
		for (const int32 Id : Hit) Hose.Done.Add(Id);
		const FShot W = Hose.W;
		const float Hurts = W.Damage * Tuned(HoseHit), Power = Tuned(HosePower) * 100.f;
		if (Hose.T >= Turn) Hose.T = -1.f;
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			const bool bLight = !TooHeavy(*S);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = (S->Pos - C).GetSafeNormal2D() * Power + Skyward(Dice().FRandRange(350.f, 520.f));
			Strike(*S, Hurts, W, Blow);
			if (FSurfer* V = Who(Id); V && bLight && !V->bDead) Crowd().KnockDown(*V, Blow.Kick);
		}
	}
};

static TWeaponAct<FSquirtAct> SquirtGun(TEXT("SquirtGun"), TEXT("Jets"));

static FTunePageMaker FireDrillLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: the hose gets loose every"), TEXT("s"), TEXT("SquirtGun"), FSquirtAct::HoseEvery, 0.5, 1, 30, 1);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: how far it reaches"), TEXT("m"), TEXT("SquirtGun"), FSquirtAct::HoseReach, 1, 3, 25, 0);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: one turn takes"), TEXT("s"), TEXT("SquirtGun"), FSquirtAct::HoseTurn, 0.1, 0.3, 4, 1);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: damage, in hits of the jet"), TEXT(""), TEXT("SquirtGun"), FSquirtAct::HoseHit, 0.5, 0, 30, 1);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: how hard they go down"), TEXT("m/s"), TEXT("SquirtGun"), FSquirtAct::HosePower, 0.5, 0, 20, 1);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: waits for this many surfers"), TEXT(""), TEXT("SquirtGun"), FSquirtAct::HoseCrowd, 1, 1, 30, 0);
	FTricks::Line(P, TEXT("Squirt gun, Fire Drill: damage of the jets"), TEXT(""), TEXT("SquirtGun"), FSquirtAct::JetShare, 0.02, 0.2, 2, 2);
}, FTricks::Shown);
