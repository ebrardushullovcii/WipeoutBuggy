#include "BuggyPawn.h"
#include "FxField.h"
#include "TunePanel.h"
#include "WeaponTwinPart.h"
#include "RoadTrip.h"

/**
 * Frost exhaust. A snowman with a cold sits on the warm exhaust, looks back, and sneezes at everybody who drives up too close.
 * One big cloud rolls over whoever is behind the car. They get slow, and from level 3 on they stand in a block of ice for a moment.
 *
 * Mini evolution, It's Catching: the cold is contagious. Whoever freezes has to sneeze first, and out comes a germ as big as a surfer, with a woolly hat.
 * He hops onto the next one, rubs noses with him until he freezes too, and puts on another hat for the next jump. After the last one he catches his own cold.
 */
class FFrostAct : public FTwinPartAct
{
	/** One sneeze. T counts from the "aah", and the cloud comes with the "choo". From then on it stays where it is, and the car drives away from it. */
	struct FSneeze { FShot W; FVector At = FVector::ZeroVector; float T = 0, Back = 0; bool bOut = false, bSeen = true; TArray<FTransform> Slices; TSet<int32> Done; };
	/** The ice around somebody, for as long as they are frozen. */
	struct FBlock { int32 Id = 0; double Born = 0; FTransform At; FPropMemo Memo; };
	/** A big germ, from the sneeze he comes out of to his own. T runs through the clip of what he does. Host is whoever he has to do with right now. */
	enum class EDo : uint8 { Waits, Pops, Looks, Leaps, Noses, Melts };
	struct FGerm
	{
		int32 Host = 0, Jumped = 0;
		FShot W;
		EDo Do = EDo::Waits;
		float T = 0, Yaw = 0, YawFrom = 0;
		FVector At = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector;
		bool bDone = false;
		FPropMemo Memo, Hat;
	};
	TArray<FGerm> Germs;
	TArray<FSneeze> Sneezes;
	TArray<FBlock> Blocks;
	FPropMemo Men[2], Riders[2];

	/** From the art, at 24 a second: he lets go on frame 11 of the sneeze, and the cloud is as long as it gets on its frame 9. */
	static constexpr float Rate = 1.5f, Choo = 10 / 24.f / Rate, Rolls = 8 / 24.f;
	/** One slice of the cloud is this wide and this long at size 1. */
	static constexpr float SliceDegrees = 28.f, SliceLong = 1000.f;
	/** More than these still count, but unseen. */
	static constexpr int32 CloudsSeen = 2, BlocksSeen = 24;
	static inline const FLinearColor Icy = FLinearColor(0.6f, 0.9f, 1.f), Green = FLinearColor(0.45f, 0.85f, 0.2f);
	/** The germs' clips at 24 a second. The surfer sneezes on frame 17. The germ is in the air from frame 7 to 20 of his leap, freezes his host on frame 12 of the nose rub, and bursts on frame 18. */
	static constexpr float Tschi = 16 / 24.f, Off = 6 / 24.f, Down = 19 / 24.f, Freezes = 11 / 24.f, Bursts = 17 / 24.f;
	/** He comes out this far in front of whoever sneezed. On a surfer's face his feet are this far in front of him, and this high. That surfer's nose is about at Head. All in cm. */
	static constexpr float PopsAt = 180.f, NoseFront = 120.f, NoseUp = 78.f, Head = 131.f;
	/** So long he looks around for the next nose before he gives up. */
	static constexpr float Patience = 1.2f;
	static constexpr ESurferClip AchooClip = WeaponClips::Achoo<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber GermJumps = FTrickNumber(TEXT("GermJumps"), 3.f); // so many surfers one germ gets
	static inline FTrickNumber GermReach = FTrickNumber(TEXT("GermReach"), 9.f); // m, how far he can jump
	static inline FTrickNumber GermFreeze = FTrickNumber(TEXT("GermFreeze"), 1.6f); // s, how long they stay frozen
	static inline FTrickNumber GermDamage = FTrickNumber(TEXT("GermDamage"), 0.5f); // as a share of the sneeze's Damage
	static inline FTrickNumber GermCount = FTrickNumber(TEXT("GermCount"), 6.f); // at once
	static inline FTrickNumber GermSize = FTrickNumber(TEXT("GermSize"), 1.f);
	/** How high the cloud stands in Survival. It lies behind the car, where the camera is, so it stays low enough to look over. */
	static inline FTrickNumber CloudHigh = FTrickNumber(TEXT("CloudHigh"), 0.4f);

	virtual TArray<FName> Pieces() const override { return { "Snowman_Cold", "Snowman_Host", "Passenger", "FrostCloud", "FrostCloud_Plain", "IceBlock", "Germ", "Germ_Hat_1", "Germ_Hat_2", "Germ_Hat_3" }; }
	virtual void Clear() override { Sneezes.Reset(); Blocks.Reset(); Germs.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		if (!Always())
		{
			const FVector C = CarAt();
			const float Back = YawAlong(-Ahead());
			if (!Near(C, W.Reach, W).ContainsByPredicate([&](const FSurfer* S) { return Behind(*S, C, Back, W); })) return false;
		}
		FSneeze K;
		K.W = W;
		Sneezes.Add(MoveTemp(K));
		Say("frost_sneeze", PartPlace().GetLocation());
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Burst(PartPlace().GetLocation() + Skyward(90), 8, 0.6f, Green, Froth, 0.5f); Say("catching_leap", PartPlace().GetLocation()); }
		for (int32 k = 0; k < Sneezes.Num(); ++k)
		{
			FSneeze& K = Sneezes[k];
			K.T += Dt;
			if (K.T < Choo) continue;
			if (!K.bOut) LetOut(K);
			const float Age = K.T - Choo;
			if (Age > Rolls + 0.1f) continue;
			// Everybody gets it when the cloud gets to them, and only once.
			const FShot W = K.W; const FVector At = K.At; const float Back = K.Back;
			for (FSurfer* S : Near(At, W.Reach * FMath::Min(Age / Rolls, 1.f), W))
			{
				if (Sneezes[k].Done.Contains(S->Id) || !Behind(*S, At, Back, W)) continue;
				Sneezes[k].Done.Add(S->Id);
				Chilled(*S, At, W);
				if (!Sneezes.IsValidIndex(k)) return;
			}
		}
		Sneezes.RemoveAll([this](const FSneeze& K) { return K.T > Choo + ClipSeconds("FrostCloud", "Frost_Blast"); });

		for (int32 i = 0; i < Germs.Num(); ++i)
		{
			Spread(i, Dt);
			if (!Germs.IsValidIndex(i)) return;
		}
		Germs.RemoveAll([](const FGerm& G) { return G.bDone; });

		const double T = Now();
		for (int32 i = Blocks.Num() - 1; i >= 0; --i)
		{
			const FSurfer* S = Who(Blocks[i].Id);
			if (S && T < S->FrozenUntil) { Blocks[i].At = IceOn(*S); continue; }
			// Thawed, or somebody hit them out of it.
			Show("IceBlock", "Ice_Burst", Blocks[i].At, ClipSeconds("IceBlock", "Ice_Burst"), 0.1f);
			Say("frost_break", Blocks[i].At.GetLocation());
			Blocks.RemoveAtSwap(i);
		}
	}

	virtual void Draw() override
	{
		for (const FSneeze& K : Sneezes)
			if (K.bOut && K.bSeen) for (FTransform P : K.Slices)
			{
				// As wide and as long as it freezes. At first it's a thin mist close to the ground.
				P.SetScale3D(P.GetScale3D() * FVector(1.f, 1.f, FMath::Min(FWeaponShow::Part(0.35f), 1.f)));
				Put(K.W.bEvolved ? "FrostCloud_Plain" : "FrostCloud", P, "Frost_Blast", K.T - Choo, nullptr, FMath::Min(FWeaponShow::Part(0.35f), 1.f));
			}
		const float Grown = ClipSeconds("IceBlock", "Ice_Grow"), Whole = FMath::Max(ClipSeconds("IceBlock", "Ice_Shake"), 0.1f);
		for (FBlock& B : Blocks)
		{
			const float Age = float(Now() - B.Born);
			if (Age < Grown) Put("IceBlock", B.At, "Ice_Grow", Age, &B.Memo);
			else Put("IceBlock", B.At, "Ice_Shake", FMath::Fmod(Age - Grown, Whole), &B.Memo);
		}
		for (FGerm& G : Germs)
		{
			if (G.Do == EDo::Waits) continue;
			const FTransform At(FPropArt::Facing(G.Yaw), G.At, FVector(Big()));
			const FName Clip = ClipOf(G.Do);
			Put("Germ", At, Clip, G.T, &G.Memo);
			// Another hat for every jump.
			static const FName Hats[] = { "Germ_Hat_1", "Germ_Hat_2", "Germ_Hat_3" };
			Put(Hats[G.Jumped % 3], At, Clip, G.T, &G.Hat);
		}
		if (!PartShown()) return;
		const bool bCaught = IsOn();
		for (int32 s = 0; s < (TwoOfThem() ? 2 : 1); ++s)
		{
			// His brother has caught it from him, so he sneezes a moment later.
			const float Since = float(Now() - Arms->FiredAt(Weapon) - 0.08 * s) * Rate;
			const FName Man = bCaught ? "Snowman_Host" : "Snowman_Cold";
			const bool bSneezes = Since >= 0.f && Since < ClipSeconds(Man, "Snowman_Sneeze");
			const FName Clip = bSneezes ? "Snowman_Sneeze" : "Snowman_Sniffle";
			const float Time = bSneezes ? Since : FMath::Fmod(Clock() + 1.3f * s, FMath::Max(ClipSeconds(Man, Clip), 0.1f));
			const FTransform At = s ? OtherSide(PartNow()) : PartNow();
			Put(Man, At, Clip, Time, &Men[s]);
			if (!bCaught) continue;
			// The germ on his head moves along with it. The first frame of the sneeze is how both of them were built.
			const FTransform Rides = Spot(Man, "head", "Snowman_Sneeze", 0.f).Inverse() * Spot(Man, "head", Clip, Time);
			const float Sits = Eased(SinceEvolved() / 0.4f);
			if (Sits > 0.02f) Put("Passenger", FTransform(FQuat::Identity, Skyward(75.f * (1.f - Sits)), FVector(Sits)) * Rides * At, bSneezes ? "Passenger_Sneeze" : "Passenger_Sniffle", Time, &Riders[s]);
		}
	}

private:
	/** Only there to ask where the part of another weapon sits. */
	struct FNeighbor : public FWeaponAct
	{
		FNeighbor(AArsenal* A, FName Name) { Arms = A; Weapon = Name; }
		virtual bool Fire(const FShot&) override { return false; }
		FVector Place() const { return PartPlace().GetLocation(); }
	};

	/** At the last level there is one on each exhaust, as long as nothing else needs the other one. */
	bool TwoOfThem() const
	{
		if (Level() < 5 || !Car()) return false;
		const FVector There = OtherSide(PartPlace()).GetLocation();
		// What the list of places says is in the way of the second exhaust, and only when it is right there.
		static const FName Wide[] = { "FireTrail", "FireTornado", "RoofTower", "LightningLink", "StormGrid" };
		for (const FName N : Wide) if (Arms->Load.WeaponLevel(N) > 0 && FVector::Dist(FNeighbor(Arms, N).Place(), There) < 100. * FMath::Max(Car()->GetSize(), 0.1f)) return false;
		return true;
	}

	/** Inside the part of the circle that the table gives, which looks backwards. */
	static bool Behind(const FSurfer& S, const FVector& At, float Back, const FShot& W)
	{
		return FMath::Abs(FMath::FindDeltaAngleDegrees(Back, YawAlong(S.Pos - At))) <= W.L->Arc * 0.5f;
	}

	/** Choo. The cloud lies on the ground, one slice next to the other, exactly as far and as wide as it hits. */
	void LetOut(FSneeze& K)
	{
		int32 Out = 0;
		for (const FSneeze& O : Sneezes) Out += O.bOut && O.bSeen;
		K.bOut = true; K.bSeen = Out < CloudsSeen;
		K.At = CarAt(); K.Back = YawAlong(-Ahead());
		const float Ground = Floor(CarFlat(), K.At.Z);
		// In a jump he sneezes up there, and nobody below gets anything.
		const bool bLow = K.At.Z - Ground < 250.f;
		if (bLow) K.At.Z = Ground;
		if (!K.bSeen) return;
		const int32 Count = FMath::Max(FMath::RoundToInt(K.W.L->Arc / SliceDegrees), 1);
		const float Step = K.W.L->Arc / Count, Long = K.W.Reach / SliceLong;
		for (int32 i = 0; i < Count; ++i)
		{
			const FVector Way = Toward(K.Back + Step * (i - (Count - 1) * 0.5f));
			FVector Far = K.At + Way * K.W.Reach * 0.7f;
			if (bLow) Far.Z = FMath::Clamp(Floor(FVector2f(Far.X, Far.Y), K.At.Z), float(K.At.Z) - K.W.Reach * 0.3f, float(K.At.Z) + K.W.Reach * 0.3f);
			// The art blows towards -Y. Wide enough to close the gap to the next one, and lower for a small snowman.
			K.Slices.Add(FTransform(Along(K.At - Far), K.At + Skyward(10), FVector(Long * Step / SliceDegrees, Long, Long * (ARoadTrip::In(Fx().GetWorld()) ? CloudHigh.Value : 1.f) * FMath::Lerp(0.6f, 1.f, FMath::Min(K.W.Look, 1.f)))));
		}
		const FVector Nose = PartPlace().GetLocation() + Skyward(60);
		for (int32 i = 0; i < 5; ++i) Fx().Puff(Nose, 40.f, Froth, 0.45f, 0.7f, 0.2f, Toward(K.Back + 14.f * (i - 2)) * 1100. + Skyward(60.f * (i % 2)));
	}

	void Chilled(FSurfer& S, const FVector& From, const FShot& W)
	{
		const int32 Id = S.Id;
		const FVector At = S.Pos;
		const bool bGerm = W.bEvolved && !TooHeavy(S) && Germs.Num() < FMath::RoundToInt(Tuned(GermCount)) && HasNose(S);
		if (bGerm) GetsIt(S, W);
		// Frozen first. The usual stop that comes with the hit then finds that they already stand still.
		else if (W.L->StopSeconds > 0.f && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly) Crowd().Stop(S, W.L->StopSeconds, true);
		FBlow Hit; Hit.End = ESurferClip::Blasted; Hit.Kick = (At - From).GetSafeNormal2D() * 420. + Skyward(Dice().FRandRange(500.f, 750.f));
		Strike(S, W.Damage, W, Hit);
		if (Dice().FRand() < 0.2f) Say("surfer_voice_cold", At);
		Block(Id);
	}

	void Block(int32 Id)
	{
		const FSurfer* V = Who(Id);
		if (!V || V->Info->bBoss || Now() >= V->FrozenUntil || Blocks.Num() >= BlocksSeen || Blocks.ContainsByPredicate([Id](const FBlock& B) { return B.Id == Id; })) return;
		FBlock B;
		B.Id = Id; B.Born = Now(); B.At = IceOn(*V);
		Blocks.Add(MoveTemp(B));
		Fx().Burst(V->Pos + Skyward(100), 4, 0.5f, Icy, Froth, 0.4f);
	}

	/** The block fits a surfer. The others need a bigger or a smaller one. */
	static FTransform IceOn(const FSurfer& S) { return FTransform(FPropArt::Facing(S.Yaw), S.Pos, FVector(Fit(S))); }
	/** As big as this one is next to a normal surfer. */
	static float Fit(const FSurfer& S)
	{
		static const TMap<FName, float> Sizes = { { "SmallSurfer", 0.7f }, { "TowerBreaker", 1.55f }, { "CarHunter", 1.5f }, { "CrowdCarrier", 2.1f } };
		const float* Own = Sizes.Find(S.Info->Name);
		return S.Size * (Own ? *Own : 1.f);
	}

	// ---- the mini evolution
	float Big() const { return FMath::Max(Tuned(GermSize), 0.1f); }
	static FName ClipOf(EDo Do)
	{
		switch (Do)
		{
			case EDo::Pops: return "Germ_Pop";
			case EDo::Leaps: return "Germ_Leap";
			case EDo::Noses: return "Germ_Nose";
			case EDo::Melts: return "Germ_Melt";
			default: return "Germ_Idle";
		}
	}
	static void Next(FGerm& G, EDo Do) { G.Do = Do; G.T = 0.f; G.From = G.At; G.YawFrom = G.Yaw; }

	/** A nose he can rub: somebody on the ground who isn't frozen yet, and hasn't just been. */
	bool HasNose(const FSurfer& S) const
	{
		return !S.bDead && !TooHeavy(S) && Crowd().CanStop(S) && Now() >= S.FrozenUntil && !Crowd().InAir(S) && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly;
	}
	/** Where he stands while he rubs somebody's nose. */
	FVector AtNose(const FSurfer& S) const
	{
		const float Tall = Fit(S);
		return S.Pos + Toward(S.Yaw) * (NoseFront * Big() + 15.f * (Tall - 1.f)) + Skyward(FMath::Max(Head * Tall - (Head - NoseUp) * Big(), 0.f));
	}

	/** Somebody has caught it. Aah... aaah... he stands still for the sneeze, and freezes with it. */
	void GetsIt(FSurfer& S, const FShot& W)
	{
		Crowd().Stop(S, Tschi + Tuned(GermFreeze), false);
		if (AchooClip != ESurferClip::Num) S.StopClip = AchooClip;
		FGerm G;
		G.Host = S.Id; G.W = W; G.At = S.Pos; G.Yaw = S.Yaw;
		Germs.Add(MoveTemp(G));
		Say("catching_achoo", S.Pos);
	}

	/** One germ for one frame. A hit can end the round, so nothing of him is touched after it. */
	void Spread(int32 i, float Dt)
	{
		FGerm& G = Germs[i];
		G.T += Dt;
		FSurfer* S = Who(G.Host);
		switch (G.Do)
		{
			case EDo::Waits:
			{
				const bool bThere = S && !S->bDead;
				if (bThere) { G.At = S->Pos; G.Yaw = S->Yaw; }
				if (G.T < Tschi) break;
				// Out he comes, even if whoever had the cold is gone by now.
				if (bThere && Now() < S->StopUntil && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly) { S->FrozenUntil = S->StopUntil; Block(S->Id); }
				const FVector Mouth = G.At + Skyward(Head);
				G.At += Toward(G.Yaw) * PopsAt * (S ? Fit(*S) : 1.f);
				G.At.Z = Floor(FVector2f(G.At.X, G.At.Y), G.At.Z + 50.f);
				for (int32 k = 0; k < 3; ++k) Fx().Puff(Mouth, 25.f, k ? Froth : Green, 0.4f, 0.8f, 0.2f, Toward(G.Yaw + 15.f * (k - 1)) * 500.);
				G.Host = 0;
				Next(G, EDo::Pops);
				break;
			}
			case EDo::Pops:
				if (G.T >= ClipSeconds("Germ", "Germ_Pop")) Next(G, EDo::Looks);
				break;
			case EDo::Looks:
				Sinks(G);
				if (G.Jumped >= FMath::RoundToInt(Tuned(GermJumps)) || G.T > Patience) { Say("catching_melt", G.At); Next(G, EDo::Melts); }
				else if (const FSurfer* N = NextNose(G))
				{
					G.Host = N->Id;
					Next(G, EDo::Leaps);
					G.To = AtNose(*N);
					Say("catching_leap", G.At);
				}
				break;
			case EDo::Leaps:
			{
				// Whoever he jumps at may walk on. If that one is gone, he comes down where it was.
				const bool bThere = S && !S->bDead && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly;
				if (bThere) G.To = AtNose(*S);
				else if (G.Host) { G.Host = 0; G.To.Z = Floor(FVector2f(G.To.X, G.To.Y), G.To.Z); }
				const float U = FMath::Clamp((G.T - Off) / (Down - Off), 0.f, 1.f);
				const float There = YawAlong(G.To - G.From), Turned = bThere ? S->Yaw + 180.f : There;
				G.At = FMath::Lerp(G.From, G.To, U) + Skyward(150.f * Big() * 4.f * U * (1.f - U));
				// First towards him, and in the air he turns so that they end up nose to nose.
				G.Yaw = U <= 0.f ? G.YawFrom + FMath::FindDeltaAngleDegrees(G.YawFrom, There) * Eased(G.T / Off) : There + FMath::FindDeltaAngleDegrees(There, Turned) * Eased(U);
				if (U < 1.f) break;
				if (!bThere || !HasNose(*S)) { Next(G, EDo::Looks); break; }
				Crowd().Stop(*S, Freezes + Tuned(GermFreeze), false);
				S->StopClip = ESurferClip::Idle;
				Next(G, EDo::Noses);
				Say("catching_nose", G.At);
				break;
			}
			case EDo::Noses:
			{
				const bool bThere = S && !S->bDead && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly;
				if (bThere) { G.At = AtNose(*S); G.Yaw = S->Yaw + 180.f; }
				if (bThere && G.T >= Freezes && G.T - Dt < Freezes)
				{
					const int32 Id = S->Id;
					const FShot W = G.W;
					if (Now() < S->StopUntil) S->FrozenUntil = S->StopUntil;
					Block(Id);
					FBlow Hit; Hit.End = ESurferClip::Blasted; Hit.Kick = Skyward(600);
					Wound(*S, W.Damage * Tuned(GermDamage), W, Hit);
					return;
				}
				if (bThere && G.T < ClipSeconds("Germ", "Germ_Nose")) break;
				++G.Jumped; G.Host = 0;
				Next(G, EDo::Looks);
				break;
			}
			case EDo::Melts:
				Sinks(G);
				if (G.T >= Bursts && G.T - Dt < Bursts) { Fx().Burst(G.At + Skyward(80.f * Big()), 10, 0.8f, Green, Froth, 0.6f); Fx().Foam(G.At, 0.6f); }
				G.bDone = G.T >= ClipSeconds("Germ", "Germ_Melt");
				break;
		}
	}

	/** He pushed off from somebody's face, and comes down beside him. */
	void Sinks(FGerm& G) const
	{
		const float Ground = Floor(FVector2f(G.From.X, G.From.Y), G.From.Z);
		G.At.Z = FMath::Lerp(G.From.Z, (double)Ground, (double)Eased(G.T / 0.25f));
	}

	/** The nearest one, as long as no other germ is on the way there. */
	const FSurfer* NextNose(const FGerm& G) const
	{
		const FSurfer* Best = nullptr;
		double Nearest = 0;
		for (const FSurfer* S : Near(G.At, Tuned(GermReach) * 100.f, G.W))
		{
			const double Far = FVector::DistSquared(S->Pos, G.At);
			if ((Best && Far >= Nearest) || !HasNose(*S) || Germs.ContainsByPredicate([S](const FGerm& O) { return O.Host == S->Id; })) continue;
			Best = S; Nearest = Far;
		}
		return Best;
	}
};

static TWeaponAct<FFrostAct> FrostExhaust(TEXT("FrostExhaust"), TEXT("Sneezes"));

static FTunePageMaker ItsCatchingLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Frost exhaust: how high the cloud stands in Survival"), TEXT(""), TEXT("FrostExhaust"), FFrostAct::CloudHigh, 0.05, 0.1, 1, 2);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: surfers per germ"), TEXT(""), TEXT("FrostExhaust"), FFrostAct::GermJumps, 1, 0, 10, 0);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: how far a germ jumps"), TEXT("m"), TEXT("FrostExhaust"), FFrostAct::GermReach, 1, 2, 30, 0);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: frozen for"), TEXT("s"), TEXT("FrostExhaust"), FFrostAct::GermFreeze, 0.2, 0.2, 6, 1);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: damage, share of a sneeze"), TEXT(""), TEXT("FrostExhaust"), FFrostAct::GermDamage, 0.1, 0, 3, 1);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: germs at once"), TEXT(""), TEXT("FrostExhaust"), FFrostAct::GermCount, 1, 0, 12, 0);
	FTricks::Line(P, TEXT("Frost exhaust, It's Catching: size of the germs"), TEXT(""), TEXT("FrostExhaust"), FFrostAct::GermSize, 0.1, 0.4, 2, 1);
}, FTricks::Shown);
