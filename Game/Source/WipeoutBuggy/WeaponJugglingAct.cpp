#include "FxField.h"
#include "RoundGame.h"
#include "WeaponCarPart.h"
#include "WeaponClear.h"

/**
 * Juggling Act, the mini evolution of the giant octopus. For the first time he puts his newspaper down, and he folds a hat out of it.
 * Two of his arms juggle three surfers above the car. The others pick up new ones, and with every shot he throws the one he has had for longest into the biggest crowd.
 */
class FJugglingAct : public FCarPartAct
{
	enum EJob : uint8 { Resting, Grabbing, Throwing, Swatting };
	/** One arm that isn't juggling. Way goes from his shoulder to the target, From is where the surfer was when the arm took him, seen from the shoulder. Since: when he was caught. */
	struct FHand { EJob Job = Resting; FShot W; int32 Id = 0, Target = 0; float T = 0; bool bDone = false; double Since = 0; FVector Way = FVector::ZeroVector, From = FVector::ZeroVector; FPropMemo Memo; };
	/** Somebody in the air above the car. */
	struct FGuest { int32 Id = 0, Slot = 0; double Born = 0; float T = 0; FVector From; };
	struct FFlight { FShot W; int32 Id = 0; FVector From, To; float T = 0, Long = 1; };
	static constexpr int32 Slots = 3, Spare = 4;
	FHand Hands[Spare];
	/** The one he has had for longest comes first. */
	TArray<FGuest> Up;
	TArray<FFlight> Flights;
	double PaperAt = -100, NextLook = 0;
	float JuggleT = 0.f;
	/** 1 while his two juggling arms hang down beside the car, because nobody is there to catch. */
	float Low = 0.f;
	double NextSee = 0;
	bool bAlone = false;
	FPropMemo Body, Left, Right;

	/** From the art, at 24 a second: the hand closes on frame 13 and gives him to the others on 27. When it throws, it lets go on 13. */
	static constexpr float Shuts = 12 / 24.f, Passes = 26 / 24.f, LetsGo = 12 / 24.f, Round3 = 3.f;
	/** The arms do that a bit faster than in the clips. */
	static constexpr float Pace = 1.4f, SwatPace = 1.25f, SwatHits = 0.5f;
	/** The point on the ground that the grabbing arm reaches, from the shoulder. */
	static constexpr float ArmLong = 900.f, ArmDown = 243.f;
	/** The octopus with his hat fits everywhere at this size. */
	static constexpr float Small = 0.92f;
	/** Throwing and flying have to fit into the seconds somebody may be held. */
	static constexpr float FlightMost = 0.9f, Patience = LongestHold - FlightMost - LetsGo / Pace - 0.3f;
	static constexpr ESurferClip InPattern = WeaponClips::Juggled<ESurferClip>(), InFlight = WeaponClips::Thrown<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber InTheAir = FTrickNumber(TEXT("InTheAir"), 3.f); // how many he juggles, up to 3
	static inline FTrickNumber Tempo = FTrickNumber(TEXT("Tempo"), 1.f); // of the juggling. At 1 it fits the drum roll
	static inline FTrickNumber ThrowReach = FTrickNumber(TEXT("ThrowReach"), 1.3f); // how far he throws, as a share of Reach
	static inline FTrickNumber ThrowDamage = FTrickNumber(TEXT("ThrowDamage"), 2.5f); // the one he throws and everybody he lands on, as a share of Damage. One throw does the work of four swats
	static inline FTrickNumber ThrowSpeed = FTrickNumber(TEXT("ThrowSpeed"), 18.f); // m/s
	/** From the F1 menu. */
	static inline bool bPaperNow = false, bThrowNow = false;

	virtual TArray<FName> Pieces() const override { return { "Juggler", "GrabArm", "JuggledSurfers", "OctoArm" }; }
	virtual bool OwnPart() const override { return true; }
	virtual void Clear() override { for (FHand& H : Hands) H = FHand(); Up.Reset(); Flights.Reset(); NextLook = 0; PaperAt = -100; JuggleT = Low = 0.f; NextSee = 0; bAlone = false; bPaperNow = bThrowNow = false; }

	/** Every shot is one throw. He juggles until all three are up, so that you see it, but nobody has to wait long. */
	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Reading()) return false;
		if (Up.Num()) return (Up.Num() + Coming() >= Most() || Now() - Up[0].Born > 2.) && Throw(W);
		return !Coming() && Swat(W);
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart() || bPaperNow) { PaperAt = Now(); Say("juggle_paper", CarAt()); }
		if (PaperAt > Now()) PaperAt = -100; // from a round that is over
		bPaperNow = false;
		if (!IsOn() || !Car()) { DropAll(); return; }
		JuggleT = FMath::Fmod(JuggleT + Dt * (Up.Num() ? Tuned(Tempo) : 0.3f), Round3); // without anybody he only sways a little
		if (Up.Num()) Hum("juggle_loop", CarAt());
		if (Now() >= NextSee)
		{
			NextSee = Now() + 0.2;
			const FShot W = Shot();
			bAlone = Near(CarFlat(), W.Reach + 400.f, W).IsEmpty();
		}
		const bool bRest = FClearFight::Rests() && bAlone && Up.IsEmpty() && !Coming();
		Low = FMath::FInterpConstantTo(Low, bRest ? 1.f : 0.f, Dt, bRest ? 1.5f : 4.f);

		if (!Reading() && Now() >= NextLook) { NextLook = Now() + 0.12; PickNext(); }
		Juggle(Dt);
		// Whoever has been up there for too long has to go, even if nobody is there to hit.
		if (Up.Num() && (bThrowNow || Now() - Up[0].Born > Patience)) Throw(FTricks::Stronger(Shot()));
		bThrowNow = false;

		for (int32 h = 0; h < Spare; ++h)
		{
			if (Hands[h].Job == Grabbing) MoveGrab(Hands[h], Dt);
			else if (Hands[h].Job == Throwing) MoveThrow(Hands[h], Dt);
			else if (Hands[h].Job == Swatting) MoveSwat(Hands[h], Dt);
		}
		Fly(Dt);
	}

	virtual void Draw() override
	{
		if (!Car() || !IsOn() || Level() == 0) return;
		const float Ago = float(Now() - PaperAt), Folding = ClipSeconds("Juggler", "Juggler_PaperDown");
		if (PartShown())
		{
			const FTransform At = FTransform(FQuat::Identity, FVector::ZeroVector, FVector(Small)) * PartNow();
			if (Reading()) Put("Juggler", At, "Juggler_PaperDown", Ago, &Body);
			else Put("Juggler", At, "Juggler_Juggle", Beat(), &Body);
		}
		// The arms come out when the hat is on.
		const float Out = Eased((Ago - Folding) / 0.4f);
		if (Out <= 0.f) return;
		FTransform Arm = Shoulder(); Arm.SetScale3D(FVector(Out));
		const bool bBusy = Up.Num() > 0;
		const float Sway = FMath::Fmod(Clock(), FMath::Max(ClipSeconds("GrabArm", "Juggle_Ready_L"), 0.1f));
		// They go up beside the road, not over it, so they don't have to fade.
		{
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, FClearFight::Now());
			Put("GrabArm", Lowered(1.f) * Arm, bBusy ? FName("Juggle_L") : FName("Juggle_Ready_L"), bBusy ? Beat() : Sway, &Left);
			Put("GrabArm", Lowered(-1.f) * Arm, bBusy ? FName("Juggle_R") : FName("Juggle_Ready_R"), bBusy ? Beat() : Sway, &Right);
		}
		for (FHand& H : Hands)
		{
			if (H.Job == Grabbing) Put("GrabArm", GrabArm(H), "Arm_Grab", H.T, &H.Memo);
			else if (H.Job == Throwing) Put("GrabArm", ThrowArm(H), "Arm_Throw", H.T, &H.Memo);
			else if (H.Job == Swatting) Put("OctoArm", SwatArm(H), "Arm_Swat", FMath::Max(H.T, 0.f), &H.Memo);
		}
	}

private:
	static bool HasClip(const FSurfer& S) { return InPattern != ESurferClip::Num && S.Kind == 0; }
	static ESurferClip Held(const FSurfer& S) { return HasClip(S) ? InPattern : ESurferClip::Dropped; }
	bool Reading() const { return Now() - PaperAt < ClipSeconds("Juggler", "Juggler_PaperDown"); }
	float Beat() const { return FMath::Fmod(JuggleT, Round3); }
	int32 Most() const { return FMath::Clamp(FMath::RoundToInt(Tuned(InTheAir)), 0, Slots); }
	/** Whoever an arm reaches for or brings. */
	int32 Coming() const { int32 N = 0; for (const FHand& H : Hands) N += H.Job == Grabbing && (!H.bDone || H.Id); return N; }
	FHand* Free() { for (FHand& H : Hands) if (H.Job == Resting) return &H; return nullptr; }

	/** Where the arms leave him. They look the way the car does, and they stay as long as they are when the car or the part is small. */
	FTransform Shoulder() const { return FTransform(BodyNow().GetRotation(), OnPart().TransformPosition(Spot("Juggler", "Arm_Spot").GetLocation() * Small)); }
	/** Turns a waiting arm down until its hand hangs beside the car, and makes it shorter. Side: 1 is left, -1 right. */
	FTransform Lowered(float Side) const
	{
		if (Low <= 0.f) return FTransform::Identity;
		// Where the hand is while he waits, from the art, and where it should be.
		const FVector Raised(335.f * Side, 215, 282), Down(230.f * Side, -120, -70);
		return FTransform(FQuat::Slerp(FQuat::Identity, FQuat::FindBetweenVectors(Raised, Down), Eased(Low)), FVector::ZeroVector, FVector(FMath::Lerp(1.f, 0.5f, Eased(Low))));
	}
	/** The new clips turn around the middle of the body. So do the old ones, but the game already lifts those. */
	void Carry(FSurfer& S, const FVector& Middle, float Turn) const
	{
		S.Pos = Middle - Skyward(HasClip(S) ? 0.f : 85.f * S.Size);
		S.Yaw = Turn; S.Vel = FVector::ZeroVector;
	}

	// ---- picking somebody up
	void PickNext()
	{
		if (Up.Num() + Coming() >= Most()) return;
		int32 Busy = 0;
		for (const FHand& H : Hands) Busy += H.Job == Grabbing;
		FHand* H = Free();
		if (!H || Busy >= 2) return;
		const FShot W = FTricks::Stronger(Shot());
		TArray<FSurfer*> List = Near(CarAt(), W.Reach, W);
		List.RemoveAll([this](const FSurfer* S) { return !CanGrab(*S) || Crowd().InAir(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || Wanted(S->Id); });
		// The closest ones, because they are the ones who hit the tank.
		const FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), CarFlat()); });
		if (!S) return;
		*H = FHand();
		H->Job = Grabbing; H->W = W; H->Target = S->Id; H->Way = S->Pos - Shoulder().GetLocation();
		Say("juggle_grab", CarAt());
	}
	bool Wanted(int32 Id) const { for (const FHand& H : Hands) if (H.Job == Grabbing && H.Target == Id) return true; return false; }
	/** Turned and stretched so that the hand closes exactly there. Then it swings back over the car. */
	FTransform GrabArm(const FHand& H) const
	{
		const FTransform Rest = Shoulder();
		const float Back = Eased((H.T - Shuts) / (Passes - Shuts));
		const float Stretch = FMath::Clamp(FMath::Sqrt(FMath::Max(float(H.Way.SizeSquared()) - ArmDown * ArmDown, 0.f)) / ArmLong, 0.33f, 2.4f);
		const FQuat Flat = FPropArt::Facing(YawAlong(H.Way));
		const FQuat Aimed = FQuat::FindBetweenVectors(Flat.RotateVector(FVector(0, ArmLong * Stretch, -ArmDown)), H.Way) * Flat;
		return FTransform(FQuat::Slerp(Aimed, Rest.GetRotation(), Back), Rest.GetLocation(), FVector(1.f, FMath::Lerp(Stretch, 1.f, Back), 1.f));
	}
	void MoveGrab(FHand& H, float Dt)
	{
		H.T += Dt * Pace;
		if (!H.bDone)
		{
			FSurfer* S = Who(H.Target);
			if (S) H.Way = S->Pos - Shoulder().GetLocation();
			if (H.T < Shuts) return;
			H.bDone = true;
			// Out of reach by now, or somebody else was faster: he comes back with nothing.
			if (S && H.Way.Size() < H.W.Reach * 1.4f && Grab(*S, LongestHold, Held(*S))) { H.Id = S->Id; H.Since = Now(); }
		}
		if (FSurfer* S = H.Id ? Who(H.Id) : nullptr)
		{
			if (S->Mood != ESurferMood::Held) H.Id = 0;
			else
			{
				const FVector P = GrabArm(H).TransformPosition(Spot("GrabArm", "hold", "Arm_Grab", H.T).GetLocation());
				Carry(*S, P, YawAlong(H.Way) + 180.f);
				if (H.T >= Passes) { Join(*S, P, H.Since); H.Id = 0; }
			}
		}
		else H.Id = 0;
		if (H.T >= ClipSeconds("GrabArm", "Arm_Grab")) H.Job = Resting;
	}

	// ---- three in the air
	FVector InAirAt(int32 Slot) const
	{
		static const FName Bones[Slots] = { "surfer_1", "surfer_2", "surfer_3" };
		return Shoulder().TransformPosition(Spot("JuggledSurfers", Bones[Slot], "Juggle_Surfers", Beat()).GetLocation());
	}
	void Join(FSurfer& S, const FVector& P, double Since)
	{
		bool bTaken[Slots] = {};
		for (const FGuest& G : Up) bTaken[G.Slot] = true;
		int32 Best = INDEX_NONE;
		for (int32 i = 0; i < Slots; ++i) if (!bTaken[i] && (Best == INDEX_NONE || FVector::Dist(InAirAt(i), P) < FVector::Dist(InAirAt(Best), P))) Best = i;
		if (Best == INDEX_NONE) { Release(S, Skyward(300)); return; }
		FGuest G;
		G.Id = S.Id; G.Slot = Best; G.Born = Since; G.From = Shoulder().InverseTransformPosition(P);
		S.ClipTime += 0.33f * Best; // or all three wave at once
		Up.Add(G);
	}
	void Juggle(float Dt)
	{
		for (int32 k = 0; k < Up.Num(); ++k)
		{
			FGuest& G = Up[k];
			G.T += Dt;
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) { Up.RemoveAt(k--); continue; }
			S->HoldClip = Held(*S);
			Carry(*S, FMath::Lerp(Shoulder().TransformPosition(G.From), InAirAt(G.Slot), (double)Eased(G.T / 0.35f)), YawAlong(Ahead()) + 120.f * G.Slot + 90.f * G.T);
		}
	}

	// ---- and one of them goes
	/** Where most of them stand. Without anybody it goes straight ahead. */
	bool Throw(const FShot& W)
	{
		FHand* H = Free();
		if (!H || Up.IsEmpty()) return false;
		const FSurfer* S = Who(Up[0].Id);
		if (!S) { Up.RemoveAt(0); return false; }
		const FVector From = Shoulder().GetLocation();
		*H = FHand();
		H->Job = Throwing; H->W = W; H->Id = S->Id;
		H->From = Shoulder().InverseTransformPosition(S->Pos + Skyward(HasClip(*S) ? 0.f : 85.f * S->Size));
		TArray<FSurfer*> List = Near(CarAt(), W.Reach * Tuned(ThrowReach), W);
		List.RemoveAll([](const FSurfer* O) { return O->Mood == ESurferMood::Held; });
		const FSurfer* To = Choose(List, 40, [&](const FSurfer& O) { return Around(O.Flat(), W.Radius) + FVector2f::Distance(O.Flat(), CarFlat()) / FMath::Max(W.Reach, 1.f); });
		if (To) { H->Target = To->Id; H->Way = To->Pos - From; }
		else
		{
			FVector P = CarAt() + Ahead() * (W.Reach * 0.8);
			P.Z = Floor(FVector2f(P.X, P.Y), CarAt().Z);
			H->Way = P - From;
		}
		Up.RemoveAt(0);
		Say("juggle_throw", CarAt());
		return true;
	}
	FTransform ThrowArm(const FHand& H) const
	{
		const FTransform Rest = Shoulder();
		return FTransform(FQuat::Slerp(Rest.GetRotation(), FPropArt::Facing(YawAlong(H.Way)), Eased(H.T / 0.25f)), Rest.GetLocation());
	}
	void MoveThrow(FHand& H, float Dt)
	{
		H.T += Dt * Pace;
		if (!H.bDone)
		{
			const FSurfer* To = Who(H.Target);
			if (To) H.Way = To->Pos - Shoulder().GetLocation();
			FSurfer* S = Who(H.Id);
			if (!S || S->Mood != ESurferMood::Held) { H.bDone = true; return; }
			const FVector Hand = ThrowArm(H).TransformPosition(Spot("GrabArm", "hold", "Arm_Throw", FMath::Min(H.T, LetsGo)).GetLocation());
			const FVector P = FMath::Lerp(Shoulder().TransformPosition(H.From), Hand, (double)Eased(H.T / 0.22f));
			Carry(*S, P, YawAlong(H.Way));
			if (H.T >= LetsGo)
			{
				H.bDone = true;
				FFlight F;
				F.W = H.W; F.Id = H.Id; F.From = P;
				F.Long = FMath::Clamp(float(H.Way.Size()) / FMath::Max(Tuned(ThrowSpeed) * 100.f, 1.f), 0.35f, FlightMost);
				F.To = To ? Lead(*To, F.Long) : Shoulder().GetLocation() + H.Way;
				F.To.Z = Floor(FVector2f(F.To.X, F.To.Y), F.To.Z);
				S->HoldClip = HasClip(*S) && InFlight != ESurferClip::Num ? InFlight : ESurferClip::Dropped;
				Flights.Add(MoveTemp(F));
			}
		}
		if (H.T >= ClipSeconds("GrabArm", "Arm_Throw")) H.Job = Resting;
	}
	void Fly(float Dt)
	{
		for (int32 k = 0; k < Flights.Num(); ++k)
		{
			FFlight& F = Flights[k];
			F.T += Dt;
			FSurfer* S = Who(F.Id);
			if (!S || S->Mood != ESurferMood::Held) { Flights.RemoveAt(k--); continue; }
			const float U = FMath::Min(F.T / F.Long, 1.f);
			Carry(*S, FMath::Lerp(F.From, F.To + Skyward(60.f), (double)U) + Skyward(180.f * 4.f * U * (1.f - U)), YawAlong(F.To - F.From));
			if (U < 1.f) continue;
			// Copies, because a hit can end the round and clear everything.
			FShot W = F.W; W.Damage *= Tuned(ThrowDamage);
			const FVector P = F.To;
			const int32 Id = F.Id;
			Flights.RemoveAt(k--);
			S->Pos = P;
			Crash(P, W, Id, Sun);
			Shake(P, 0.2f);
			if (Flights.IsEmpty()) return;
		}
	}

	// ---- nobody there he could juggle: tower breakers, bosses, and whoever has just been up there
	bool Swat(const FShot& W)
	{
		TArray<FSurfer*> List = Near(CarAt(), W.Reach, W);
		List.RemoveAll([this](const FSurfer* S) { return S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || (Most() > 0 && CanGrab(*S) && !Crowd().InAir(*S) && S->Mood != ESurferMood::Ride); });
		bool bAny = false;
		for (int32 n = FMath::Min(W.Count, Spare); n > 0 && List.Num(); --n)
		{
			FSurfer* S = Choose(List, 400, [this](const FSurfer& O) { return -FVector2f::DistSquared(O.Flat(), CarFlat()); });
			FHand* H = Free();
			if (!S || !H) break;
			List.RemoveSingleSwap(S);
			*H = FHand();
			H->Job = Swatting; H->W = W; H->Target = S->Id; H->Way = S->Pos - Shoulder().GetLocation(); H->T = -0.06f * n;
			bAny = true;
		}
		if (bAny) Say("OctopusSwat", CarAt());
		return bAny;
	}
	/** The old arm. It lands 2.4 m lower than the shoulder, so it's tipped until it meets the ground there. */
	FTransform SwatArm(const FHand& H) const
	{
		const float Big = FMath::Clamp(float(H.Way.Size2D()) / ArmLong, 0.45f, 2.f);
		const float Tip = FMath::RadiansToDegrees((240.f * Big + float(H.Way.Z)) / (ArmLong * Big));
		return FTransform(FQuat(FRotator(Tip, YawAlong(H.Way), 0)) * FPropArt::Facing(0.f), Shoulder().GetLocation(), FVector(Big));
	}
	void MoveSwat(FHand& H, float Dt)
	{
		H.T += Dt * SwatPace;
		if (!H.bDone)
		{
			if (const FSurfer* S = Who(H.Target)) H.Way = S->Pos - Shoulder().GetLocation();
			if (H.T < SwatHits) return;
			H.bDone = true;
			const FShot W = H.W;
			const FVector From = Shoulder().GetLocation(), At = From + H.Way;
			Fx().Burst(At, 6, 0.8f, Dirt, FLinearColor(0.9f, 0.8f, 0.6f), 0.1f);
			Fx().Ring(At, W.Radius, FLinearColor(1.f, 0.9f, 0.7f), 0.22f);
			Shake(At, 0.16f);
			for (FSurfer* S : Near(At, W.Radius, W))
			{
				if (S->Mood == ESurferMood::Held) continue;
				FBlow Blow;
				if (FVector::Dist2D(S->Pos, At) < W.Radius * 0.75f) Blow.bFlat = true;
				else { Blow.End = ESurferClip::Swatted; Blow.Kick = (S->Pos - From).GetSafeNormal2D() * 700. + Skyward(600); }
				Strike(*S, W.Damage, W, Blow);
			}
			return;
		}
		if (H.T >= ClipSeconds("OctoArm", "Arm_Swat")) H.Job = Resting;
	}

	/** He is merged away, or the car is: everybody comes down, and nobody is hurt. */
	void DropAll()
	{
		TArray<int32> All;
		for (const FGuest& G : Up) All.Add(G.Id);
		for (const FFlight& F : Flights) All.Add(F.Id);
		for (FHand& H : Hands) { if (H.Id && !(H.Job == Throwing && H.bDone)) All.Add(H.Id); H = FHand(); }
		Up.Reset(); Flights.Reset(); bThrowNow = false;
		for (const int32 Id : All) if (FSurfer* S = Who(Id); S && S->Mood == ESurferMood::Held) Release(*S, Toward(Dice().FRandRange(0.f, 360.f)) * 300. + Skyward(200));
	}
};

static TWeaponAct<TLateAct<FJugglingAct>> JugglingAct(TEXT("GiantOctopus+"), TEXT("Octopuses"));

static FTunePageMaker JugglingActs(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Giant octopus, Juggling Act: how many in the air"), TEXT(""), TEXT("GiantOctopus"), FJugglingAct::InTheAir, 1, 0, 3, 0);
	FTricks::Line(P, TEXT("Giant octopus, Juggling Act: speed of the juggling"), TEXT("x"), TEXT("GiantOctopus"), FJugglingAct::Tempo, 0.1, 0.2, 3, 1);
	FTricks::Line(P, TEXT("Giant octopus, Juggling Act: how far he throws"), TEXT("of the reach"), TEXT("GiantOctopus"), FJugglingAct::ThrowReach, 0.1, 0.3, 4, 1);
	FTricks::Line(P, TEXT("Giant octopus, Juggling Act: how fast they fly"), TEXT("m/s"), TEXT("GiantOctopus"), FJugglingAct::ThrowSpeed, 1, 5, 60, 0);
	FTricks::Line(P, TEXT("Giant octopus, Juggling Act: damage of a throw"), TEXT("of a swat"), TEXT("GiantOctopus"), FJugglingAct::ThrowDamage, 0.25, 0, 8, 2);
	P.Action(TEXT("Giant octopus, Juggling Act: throw one now"), [] { FJugglingAct::bThrowNow = true; });
	P.Action(TEXT("Giant octopus, Juggling Act: put the paper down again"), [] { FJugglingAct::bPaperNow = true; });
}, FTricks::Shown);
