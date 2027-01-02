#include "WeaponTrick.h"

/**
 * Synchronised Sharks, the mini evolution of the shark pack. They have been taking classes. A round pool opens around a group,
 * six sharks in flowery bathing caps swim round it in step, and then all leap at the same moment.
 */
class FSynchronisedSharksAct : public FTrickAct
{
	enum class EStep : uint8 { Open, Circle, Leap, Close, Gone };
	struct FSwimmer { FVector From; int32 Id = 0; float In = 0; };
	struct FPool
	{
		FShot W;
		FVector At;
		EStep Step = EStep::Open;
		float T = 0, Swum = 0, Turn = 0;
		bool bBit = false;
		TArray<FSwimmer> Group;
		FPropMemo Memo, Sharks[6], Caps[6];
	};
	TArray<FPool> Pools;
	/** Damage of the bites they didn't take while they were rehearsing. */
	float Saved = 0;

	/** From the art, in metres and at 24 a second: the water, the circle they swim on, the jaws snap on frame 16 of Leap, and from frame 27 on they are under water again. */
	static constexpr float Water = 475.f, Lane = 340.f, Snaps = 15 / 24.f, Under = 26 / 24.f;
	/** They swim a third of the circle per loop of 2 s. */
	static constexpr float Swims = 60.f;
	static constexpr int32 Six = 6;

public:
	static inline FTrickNumber CircleFor = FTrickNumber(TEXT("CircleFor"), 1.6f);
	static inline FTrickNumber Team = FTrickNumber(TEXT("Team"), Six);
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), 14.f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);
	/** A bite at level 5 hits everybody the shark lands on. This is how many that is usually. */
	static inline FTrickNumber Crowded = FTrickNumber(TEXT("Crowded"), 2.f);
	/** Shots that pile up for the next leap at most. */
	static inline FTrickNumber Queue = FTrickNumber(TEXT("Queue"), 8.f);

	virtual TArray<FName> Pieces() const override { return { "SynchroPool", "SynchroShark", "Shark_Ripple", "ChumBucket_Flowers" }; }
	virtual void Clear() override { Pools.Reset(); Saved = 0; }

	virtual bool Fire(const FShot& W) override
	{
		TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const float Worth = W.Damage * W.Count * Tuned(Crowded);
		Saved = FMath::Min(Saved + Worth, Worth * Tuned(Queue));
		if (!Pools.IsEmpty()) return true; // one pool at a time, or nobody watches
		// The pool rules say NO RUNNING. Rather a group that is ahead of the car, and people they can still catch.
		const FSurfer* S = Choose(List, 18, [this](const FSurfer& O)
		{
			return (float)Around(O.Flat(), Water * 0.8f) + (CanGrab(O) ? 3.f : 0.f) + 2.f * (float)FVector::DotProduct((O.Pos - CarAt()).GetSafeNormal2D(), Ahead());
		});
		FPool P;
		P.W = W;
		P.At = S ? Lead(*S, 0.6f) : CarAt() + Ahead() * 1200.;
		P.At.Z = Floor(FVector2f(P.At.X, P.At.Y), S ? S->Pos.Z : CarAt().Z);
		P.Turn = YawAlong(CarAt() - P.At); // the sign is on the driver's side
		Say("synchro_pool", P.At);
		Pools.Add(MoveTemp(P));
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Pools.Num(); ++k)
		{
			FPool& P = Pools[k];
			P.T += Dt;
			P.Group.RemoveAll([this](const FSwimmer& G) { const FSurfer* S = Who(G.Id); return !S || S->bDead || S->Mood != ESurferMood::Held; });
			if (P.Step == EStep::Open || P.Step == EStep::Circle) P.Swum += Dt;
			switch (P.Step)
			{
			case EStep::Open:
				if (P.T > 0.4f) Invite(P);
				if (P.T >= ClipSeconds("SynchroPool", "Pool_Open")) Next(P, EStep::Circle);
				break;
			case EStep::Circle:
				Invite(P);
				if (P.T >= FMath::Clamp(Tuned(CircleFor), 0.f, 3.5f)) { Next(P, EStep::Leap); Say("synchro_leap", P.At); }
				break;
			case EStep::Leap:
				if (P.T >= Snaps && !P.bBit)
				{
					P.bBit = true;
					Snap(k);
					if (!Pools.IsValidIndex(k)) return;
				}
				if (P.T >= Under) { Next(P, EStep::Close); Say("synchro_close", P.At); }
				break;
			case EStep::Close:
				if (P.T >= ClipSeconds("SynchroPool", "Pool_Close") * 0.8f) P.Step = EStep::Gone;
				break;
			default: break;
			}
			Huddle(P, Dt);
			if (P.Step == EStep::Open || P.Step == EStep::Circle) Hum("synchro_loop", P.At);
		}
		Pools.RemoveAll([](const FPool& P) { return P.Step == EStep::Gone; });
	}

	virtual void Draw() override
	{
		static const FName N_Flowers("ChumBucket_Flowers"), N_Pool("SynchroPool"), N_Shark("SynchroShark"), N_Leap("Synchro_Leap"), N_Circle("Synchro_Circle"), N_Ripple("Shark_Ripple");
		if (IsOn() && Car() && !AArsenal::bHideParts) Put(N_Flowers, OnPart());
		for (FPool& P : Pools)
		{
			const float Big = Scale(P);
			static const FName Opens("Pool_Open"), Loops("Pool_Loop"), Closes("Pool_Close");
			const FName Clip = P.Step == EStep::Open ? Opens : P.Step == EStep::Close ? Closes : Loops;
			const float Time = Clip == Loops ? FMath::Fmod(Clock(), ClipSeconds(N_Pool, Clip)) : P.T;
			Put(N_Pool, FTransform(OnSlope(P.At, P.Turn), P.At, FVector(Big)), Clip, Time, &P.Memo);
			// They come up through the water once the pool is open far enough.
			const float Risen = Eased((P.Swum - 0.5f) / 0.5f);
			if (P.Step == EStep::Close || Risen <= 0.f) continue;
			const int32 N = FMath::Clamp(FMath::RoundToInt(Tuned(Team)), 1, Six);
			for (int32 i = 0; i < N; ++i)
			{
				// Counter-clockwise from above, which is backwards for a yaw. In the leap they first turn to the middle, and the clip does the rest.
				const float Angle = P.Turn + 360.f * i / N - Swims * P.Swum;
				const FVector Where = P.At + Toward(Angle) * (Lane * Big);
				const float Along = Angle - 90.f;
				const bool bLeap = P.Step == EStep::Leap;
				const float Yaw = bLeap ? Along - 90.f * Eased(P.T / (5 / 24.f)) : Along;
				const FTransform Tf(FPropArt::Facing(Yaw), Where + Skyward((30.f - 150.f * (1.f - Risen)) * Big), FVector(Big));
				Put(N_Shark, Tf, bLeap ? N_Leap : N_Circle, bLeap ? P.T : FMath::Fmod(P.Swum, ClipSeconds(N_Shark, N_Circle)), &P.Sharks[i]);
				if (!bLeap) Put(N_Ripple, FTransform(FPropArt::Facing(Along), Where + Skyward(36.f * Big), FVector(Big)), NAME_None, 0.f, &P.Caps[i]);
			}
		}
	}

private:
	static void Next(FPool& P, EStep Step) { P.Step = Step; P.T = 0.f; }
	/** The lane, the leap and the middle fit together, so everything grows together, and not much. */
	float Scale(const FPool& P) const { return FMath::Clamp(P.W.Look, 0.7f, 1.2f) * Tuned(Size); }

	/** Whoever is in the water is in the show. */
	void Invite(FPool& P) const
	{
		for (FSurfer* S : Near(P.At, Water * Scale(P), P.W))
		{
			if (P.Group.Num() >= FMath::RoundToInt(Tuned(Room))) return;
			const FVector From = S->Pos;
			if (!Grab(*S, LongestHold - P.Swum, ESurferClip::Dazed)) continue;
			FSwimmer G; G.Id = S->Id; G.From = From;
			P.Group.Add(G);
			Fx().Foam(From + Skyward(20), 0.4f);
		}
	}

	/** They back into each other in the middle and look outwards. */
	void Huddle(FPool& P, float Dt) const
	{
		for (int32 i = 0; i < P.Group.Num(); ++i)
		{
			FSwimmer& G = P.Group[i];
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) continue;
			G.In += Dt;
			const float Out = i < 5 ? 55.f : 115.f, Angle = i < 5 ? 72.f * i : 40.f * i;
			FVector To = P.At + Toward(Angle) * Out;
			To.Z = P.At.Z + 10.f;
			S->Pos = FMath::Lerp(G.From, To, Eased(G.In / 0.9f));
			S->Yaw = Angle;
		}
	}

	/** Six jaws at the same moment: everybody in the pool at once. */
	void Snap(int32 k)
	{
		const FPool& P = Pools[k];
		const FShot W = P.W; const FVector At = P.At;
		const float Wide = Water * Scale(P);
		TArray<int32> Hit;
		for (const FSwimmer& G : P.Group) if (const FSurfer* S = Who(G.Id); S && !S->bDead) Hit.Add(G.Id);
		for (const FSurfer* S : Near(At, Wide, W)) if (!S->bDead && !Hit.Contains(S->Id) && S->Mood != ESurferMood::Held) Hit.Add(S->Id);
		Fx().Foam(At, 2.2f);
		Fx().Ring(At, Wide, Froth, 0.4f);
		Shake(At, 0.4f);
		if (Hit.IsEmpty()) return;
		const float Each = Saved / Hit.Num();
		Saved = 0.f;
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FVector Out = (S->Pos - At).GetSafeNormal2D();
			if (Out.IsNearlyZero()) Out = Toward(Dice().FRandRange(0.f, 360.f));
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Out * Dice().FRandRange(300.f, 550.f) + Skyward(Dice().FRandRange(650.f, 950.f));
			if (S->Mood == ESurferMood::Held) Release(*S, Blow.Kick);
			Strike(*S, Each, W, Blow);
			if (!Pools.IsValidIndex(k)) return;
			if (FSurfer* V = Who(Id)) V->AngryUntil = 0;
		}
	}
};

static TWeaponAct<TLateAct<FSynchronisedSharksAct>> SynchronisedSharks(TEXT("SharkPack+"), TEXT("Sharks"));

static FTunePageMaker SynchronisedSharksLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Sharks, Synchronized: they circle for"), TEXT("s"), TEXT("SharkPack"), FSynchronisedSharksAct::CircleFor, 0.2, 0, 3.4, 1);
	FTricks::Line(P, TEXT("Sharks, Synchronized: sharks in the team"), TEXT(""), TEXT("SharkPack"), FSynchronisedSharksAct::Team, 1, 1, 6, 0);
	FTricks::Line(P, TEXT("Sharks, Synchronized: surfers in the pool"), TEXT(""), TEXT("SharkPack"), FSynchronisedSharksAct::Room, 1, 1, 20, 0);
	FTricks::Line(P, TEXT("Sharks, Synchronized: size of the pool"), TEXT("times"), TEXT("SharkPack"), FSynchronisedSharksAct::Size, 0.05, 0.6, 1.6, 2);
}, FTricks::Shown);
