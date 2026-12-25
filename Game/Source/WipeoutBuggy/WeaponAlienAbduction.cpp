#include "WeaponAlienAbduction.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"

/**
 * Alien abduction: UFO and black hole drain. The mothership really is his mother, and her ship is a vacuum cleaner. She drops out of the sky and sucks up the crowd.
 * Whoever is caught swims up in a whirl, swells to twice their size, does a lap under the saucer and disappears in the nozzle.
 * Round effect, Mum tidies up: nobody around her keeps their stuff. Tough surfers get weaker, and bosses lose a hat and take more damage.
 */
class FAbductionAct : public FMergeAct
{
	static constexpr int32 Hooks = 8;
	/** Somebody on the way up. Size is how big they were before. */
	struct FGuest { int32 Id = 0; float T = 0, Size = 1; FVector From = FVector::ZeroVector; };
	enum class EStep : uint8 { Come, Suck, Leave };
	/** One mothership. T counts the seconds of its step and waits below 0. */
	struct FMum { FShot W; EStep Does = EStep::Come; FVector At = FVector::ZeroVector; int32 Target = 0; float T = 0, Yaw = 0, Bites = 0; bool bSeen = true, bCame = false; FGuest In[Hooks]; float High[Hooks] = {}; FPropMemo Memo, Beam; };
	/** A pot on its way into her bag. */
	struct FLoose { FName Piece; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0, Size = 1; FRotator Turn = FRotator::ZeroRotator; FPropMemo Memo; };
	/** What somebody still wears, and when they can lose the next thing. */
	struct FWorn { int32 Left = 0; double Rest = 0; };

	TArray<FMum> Mums;
	TArray<FLoose> Loose;
	TMap<int32, FWorn> Worn;
	double NextTidy = 0;

	static constexpr int32 MostSeen = 5, MostLoose = 16;
	/** The model is made for a radius of 8 m. */
	static constexpr float MadeFor = 800.f;
	/** The vacuum cleaner starts on frame 34 of her arrival. */
	static constexpr float Starts = 33.f / 30.f;
	/** Damage per second comes in portions, twice a second. */
	static constexpr float Portion = 0.5f;
	/** The highest point of the way up, on the model. There they are biggest, and from there they go into the nozzle. */
	static constexpr float Top = 365.f, Edge = 500.f, Nozzle = 72.f, Mouth = 430.f;
	static constexpr float Swells = 2.2f, Shrinks = 0.2f;
	static constexpr float Flight = 0.9f;
	/** One piece of gear is worth half of a surfer's plain health, as the worried mum gives it in docs/new-enemies.md. Nobody wears more than two. */
	static constexpr float GearWorth = 0.5f;
	static constexpr int32 MostGear = 2;

public:
	virtual TArray<FName> Pieces() const override { return { "Mothership", "Mothership_Beam", "Warning_Ring", "Loose_Pot", "Loose_Noodle", "Loose_Mitt", "Loose_Wing", "Loose_Grate" }; }
	virtual FPartClips Part() const override { return { TEXT("MumPhone_Idle"), TEXT("MumPhone_Call"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Mums.Reset(); Loose.Reset(); Worn.Reset(); NextTidy = 0; FStripped::Until.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		TArray<FVector> Taken;
		int32 Shown = 0;
		for (const FMum& M : Mums) { Shown += M.bSeen; if (M.Does != EStep::Leave) Taken.Add(M.At); }
		bool bAny = false;
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), 14, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const FVector& P : Taken) if (FVector::Dist2D(P, O.Pos) < W.Radius * 1.6f) Heads *= 0.15f;
				return Heads;
			});
			if (!S && !(Always() && i == 0)) break;
			FMum M;
			M.W = W; M.T = -0.5f - 0.35f * i;
			M.Target = S ? S->Id : 0;
			M.At = S ? Lead(*S, Starts - M.T) : CarAt() + Ahead() * W.Reach * 0.4;
			M.At = OnFloor(FVector2f(M.At.X, M.At.Y), M.At.Z);
			M.Yaw = Looks(M.At);
			M.bSeen = Shown++ < MostSeen;
			Taken.Add(M.At);
			Mums.Add(MoveTemp(M));
			bAny = true;
		}
		if (bAny) Say("mother_call", CarAt());
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		const bool bWere = Mums.Num() > 0;
		for (FLoose& L : Loose) L.T += Dt;
		Loose.RemoveAll([](const FLoose& L) { return L.T >= Flight; });
		for (int32 k = 0; k < Mums.Num(); ++k)
		{
			FMum& M = Mums[k];
			M.T += Dt;
			M.Yaw += FMath::FindDeltaAngleDegrees(M.Yaw, Looks(M.At)) * FMath::Min(Dt * 2.f, 1.f);
			if (M.Does == EStep::Come)
			{
				// She goes where the crowd will be once her vacuum cleaner runs.
				if (const FSurfer* S = Who(M.Target); S && M.T < 0.f) { const FVector P = Lead(*S, Starts - M.T); M.At = OnFloor(FVector2f(P.X, P.Y), P.Z); }
				if (M.T >= 0.f && !M.bCame) { M.bCame = true; if (M.bSeen) Say("mother_arrive", M.At); }
				if (M.T >= ClipSeconds("Mothership", "Mothership_Arrive")) { M.Does = EStep::Suck; M.T = 0.f; }
				continue;
			}
			if (M.Does == EStep::Leave) continue;
			Hum("mother_vacuum_loop", M.At + Skyward(400));
			if (M.T >= M.W.Seconds)
			{
				for (FGuest& G : M.In) LetOut(M, G);
				M.Does = EStep::Leave; M.T = 0.f;
				if (M.bSeen) Say("mother_leave", M.At);
				continue;
			}
			if (M.bSeen && !Lift(k, Dt)) return;
			Mums[k].Bites += Dt;
			if (Mums[k].Bites < Portion) continue;
			Mums[k].Bites -= Portion;
			if (!Bite(k)) return;
		}
		Mums.RemoveAll([this](const FMum& M) { return M.Does == EStep::Leave && M.T >= ClipSeconds("Mothership", "Mothership_Leave"); });
		if (bWere && Mums.IsEmpty() && Level() > 0 && Dice().FRand() < 0.5f) Say("mother_hangup", CarAt());
		if (Mums.IsEmpty() && Level() > 0) Hum("mother_phone_loop", CarAt());
		if (AskedFor()) Tidy(CarAt(), CarAt() + Skyward(1100));
		Dazzle(Dt);
	}

	virtual void Draw() override
	{
		for (FMum& M : Mums)
		{
			const float Size = Scale(M);
			if (M.Does == EStep::Come) { const float A = FMath::Clamp((M.T + 0.5f) * 3.f, 0.f, 1.f); if (A > 0.f) Put("Warning_Ring", FTransform(OnSlope(M.At, 0.f), M.At + Skyward(20), FVector(M.W.Radius / 800.f)), NAME_None, 0.f, nullptr, A); }
			// A small one still cleans a big place, so show where. The same if there are too many to show.
			else if (M.Does == EStep::Suck && (!M.bSeen || Size * MadeFor < M.W.Radius * 0.95f)) Fx().Disc(M.At, M.W.Radius, Slime, 0.18f + 0.06f * FMath::Sin(Clock() * 6.f));
			if (!M.bSeen || M.T < 0.f) continue;
			const FName Clip = ClipOf(M);
			// Beside the road she doesn't have to fade, and her light shows from far away where she cleans.
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, FWeaponStage::Aside(Car(), Crowd(), M.At, MadeFor * Size));
			if (M.Does == EStep::Suck) FWeaponStage::Ray(Fx(), M.At, M.At + Skyward(Mouth * Size), M.W.Radius * 1.1f, Slime, 0.2f);
			Put("Mothership", Place(M), Clip, M.T, &M.Memo);
			Put("Mothership_Beam", Place(M), Clip, M.T, &M.Beam);
		}
		for (FLoose& L : Loose)
		{
			const float U = FMath::Clamp(L.T / Flight, 0.f, 1.f);
			const FVector P = FMath::Lerp(L.From, L.To, double(U * U)) + Skyward(350.f * FMath::Sin(U * PI));
			// Small again at the end, or they wouldn't fit into the bag.
			Put(L.Piece, FTransform(FQuat(L.Turn * (1.f + 5.f * U)), P, FVector(L.Size * (1.f - 0.7f * U * U))), NAME_None, 0.f, &L.Memo);
		}
	}

private:
	static inline const FLinearColor Slime = FLinearColor(0.35f, 1.f, 0.3f);

	float Looks(const FVector& P) const { return Car() ? YawAlong(Car()->CameraPlace().GetLocation() - P) : 0.f; }
	static float Scale(const FMum& M) { return M.W.Radius / MadeFor * M.W.Look; }
	static FTransform Place(const FMum& M) { return FTransform(FPropArt::Facing(M.Yaw), M.At, FVector(Scale(M))); }
	static FName ClipOf(const FMum& M) { return M.Does == EStep::Come ? FName("Mothership_Arrive") : M.Does == EStep::Leave ? FName("Mothership_Leave") : FName("Mothership_Loop"); }

	/** Where the hook is right now, in the model's own space. Each climbs from the ground into the nozzle once per loop. */
	FVector HookAt(const FMum& M, int32 i) const
	{
		static const FName Names[Hooks] = { "catch_1", "catch_2", "catch_3", "catch_4", "catch_5", "catch_6", "catch_7", "catch_8" };
		const FVector P = Spot("Mothership", Names[i], "Mothership_Loop", M.T).GetLocation();
		if (!P.IsNearlyZero()) return P;
		// The model isn't there yet.
		const float U = FMath::Frac(M.T / 1.6f + float(i) / Hooks);
		return Toward(U * 540.f + i * 45.f) * FMath::Lerp(Edge, Nozzle, U * U) + Skyward(Mouth * U);
	}

	/** Bigger and bigger on the way up, and tiny in the nozzle. */
	static float SizeAt(const FVector& Hook)
	{
		if (Hook.Z < Top) return FMath::Lerp(1.f, Swells, FMath::Max(float(Hook.Z), 0.f) / Top);
		return FMath::Lerp(Shrinks, Swells, FMath::Clamp((float(Hook.Size2D()) - Nozzle) / (Edge - Nozzle), 0.f, 1.f));
	}

	/** Carries the caught ones up and catches new ones. False if a hit ended the round. */
	bool Lift(int32 k, float Dt)
	{
		TArray<FSurfer*> Free;
		bool bLooked = false;
		for (int32 i = 0; i < Hooks; ++i)
		{
			FMum& M = Mums[k];
			FGuest& G = M.In[i];
			const FVector Hook = HookAt(M, i);
			const bool bAgain = Hook.Z < M.High[i] - 150.f; // through the nozzle, and the hook starts again on the ground
			M.High[i] = Hook.Z;
			FSurfer* S = G.Id ? Who(G.Id) : nullptr;
			if (G.Id && (!S || S->Mood != ESurferMood::Held)) { if (S) S->Size = G.Size; G = FGuest(); S = nullptr; }
			if (S)
			{
				G.T += Dt;
				if (bAgain)
				{
					if (!Slurp(k, i)) return false;
					continue;
				}
				const FVector To = Place(M).TransformPosition(Hook + Skyward(50));
				S->Pos = FMath::Lerp(G.From, To, double(Eased(G.T / 0.3f)));
				S->Yaw += Dt * 260.f;
				S->Size = G.Size * FMath::Lerp(1.f, SizeAt(Hook), Eased(G.T / 0.3f));
				continue;
			}
			// The next one, if there is still time for the whole way up.
			if (Hook.Z > 90.f || M.T + 1.7f > M.W.Seconds) continue;
			if (!bLooked) { bLooked = true; Free = Near(M.At, M.W.Radius, M.W); }
			const FVector Down = Place(M).TransformPosition(Hook);
			FSurfer* Best = nullptr;
			float Least = MAX_flt;
			for (FSurfer* O : Free)
			{
				if (O->bDead || O->Mood == ESurferMood::Held || O->Mood == ESurferMood::Fly) continue;
				if (const float D = FVector::DistSquared2D(O->Pos, Down); D < Least) { Least = D; Best = O; }
			}
			if (!Best || !Catch(*Best, 2.4f, ESurferClip::DanceSwim)) continue;
			G.Id = Best->Id; G.Size = Best->Size; G.From = Best->Pos; G.T = 0.f;
		}
		return true;
	}

	/** Thwoop. They pay for the time they were up there, and whoever can take that comes out of the bag again. */
	bool Slurp(int32 k, int32 i)
	{
		FMum& M = Mums[k];
		const FGuest G = M.In[i];
		const FShot W = M.W;
		FSurfer* S = Who(G.Id);
		Say("mother_slurp", M.At + Skyward(Mouth * Scale(M)));
		LetOut(M, M.In[i]);
		if (!S) return true;
		const int32 Serial = Round().Serial;
		FBlow Blow; Blow.End = ESurferClip::Spun; Blow.Kick = Toward(Dice().FRandRange(0.f, 360.f)) * 600. + Skyward(900);
		Wound(*S, W.Damage * G.T, W, Blow);
		return Round().Serial == Serial && !Round().IsOver() && Mums.IsValidIndex(k);
	}

	void LetOut(const FMum& M, FGuest& G) const
	{
		if (FSurfer* S = G.Id ? Who(G.Id) : nullptr)
		{
			S->Size = G.Size;
			if (S->Mood == ESurferMood::Held) Release(*S, (S->Pos - M.At).GetSafeNormal2D() * 450. + Skyward(500));
		}
		G = FGuest();
	}

	/** One portion for everybody below her. False if it ended the round. */
	bool Bite(int32 k)
	{
		const FShot W = Mums[k].W;
		const FVector Mid = Mums[k].At, Bag = Place(Mums[k]).TransformPosition(BagAt(Mums[k]));
		const int32 Serial = Round().Serial;
		bool bHit = false;
		for (FSurfer* S : Near(Mid, W.Radius, W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held) continue; // those on the way up pay at the top
			bHit = true;
			FBlow Blow; Blow.End = ESurferClip::Spun;
			Blow.Kick = (Mid - S->Pos).GetSafeNormal2D() * 350. + Skyward(Dice().FRandRange(900.f, 1300.f));
			Strike(*S, W.Damage * Portion, W, Blow);
			if (Round().Serial != Serial || Round().IsOver() || !Mums.IsValidIndex(k)) return false;
		}
		if (bHit && EffectOn() && Now() >= NextTidy)
		{
			NextTidy = Now() + Effect(TEXT("Every"));
			Tidy(Mid, Bag);
		}
		return true;
	}

	// ---- the round effect: Mum tidies up

	FVector BagAt(const FMum& M) const
	{
		const FVector P = Spot("Mothership", "bag_2", ClipOf(M), M.T).GetLocation();
		return P.IsNearlyZero() ? FVector(400, -50, 1085) : P;
	}

	/**
	 * How many pieces of gear somebody has on when Mum sees them for the first time.
	 * Kitchen armor and rubber rings are real and come off first, in Tidy. Beyond those, whoever has more health than a plain one of their kind still counts as wearing something.
	 */
	static int32 Dressed(const FSurfer& S) { return FMath::Clamp(FMath::FloorToInt((S.MaxHealth / FMath::Max(S.Info->Health, 1.f) - 1.f) / GearWorth + 0.01f), 0, MostGear); }

	/** Everybody around loses the top layer. It only takes health away that the gear gave, so nobody is beaten by it. */
	void Tidy(const FVector& Mid, const FVector& Bag)
	{
		const double T = Now();
		const FShot W = Shot();
		bool bAny = false;
		if (Worn.Num() > 1500) for (auto It = Worn.CreateIterator(); It; ++It) if (!Who(It.Key())) It.RemoveCurrent();
		for (FSurfer* S : Near(Mid, Far(TEXT("TidyRadius")), W))
		{
			if (S->bDead) continue;
			if (S->Info->bBoss) { TakeHat(*S, Bag); continue; }
			FWorn* Has = Worn.Find(S->Id);
			if (!Has) { FWorn New; New.Left = Dressed(*S); Has = &Worn.Add(S->Id, New); }
			// Real gear goes first: pots and pans and rubber rings. Without it they take hits like anybody else, and look it.
			static const FName KitchenName("SurferKitchen"), RubberName("RubberSurfer");
			const bool bPots = S->Info->Name == KitchenName && !S->bWashed, bRings = S->Info->Name == RubberName && !S->bWashed;
			if ((Has->Left <= 0 && !bPots && !bRings) || T < Has->Rest) continue;
			static const FName Kitchen[3] = { "Loose_Pot", "Loose_Mitt", "Loose_Grate" }, Bath[2] = { "Loose_Noodle", "Loose_Wing" };
			Throw(bPots || (!bRings && Has->Left > 1) ? Kitchen[S->Id % 3] : Bath[S->Id % 2], S->Pos + Skyward(170), Bag, 1.6f);
			if (bPots || bRings)
			{
				S->bWashed = true;
				Has->Rest = T + Effect(TEXT("RestSeconds"));
				S->Flash = 1.f;
				bAny = true;
				continue;
			}
			const float Was = 1.f + GearWorth * Has->Left;
			--Has->Left; Has->Rest = T + Effect(TEXT("RestSeconds"));
			S->MaxHealth *= (1.f + GearWorth * Has->Left) / Was;
			S->Health = FMath::Min(S->Health, S->MaxHealth);
			S->Flash = 1.f;
			bAny = true;
		}
		if (!bAny) return;
		Say("mum_tidies", Mid);
		Fx().Ring(Mid, Far(TEXT("TidyRadius")), Slime, 0.5f);
	}

	void TakeHat(FSurfer& S, const FVector& Bag)
	{
		if (FStripped::Is(S.Id, Now())) return;
		FStripped::Taken = Effect(TEXT("BossTaken"));
		FStripped::Until.Add(S.Id, Now() + Effect(TEXT("BossSeconds")));
		S.Flash = 1.f;
		const FVector Head = S.Pos + Skyward(600);
		for (const FName Piece : { FName("Loose_Pot"), FName("Loose_Mitt"), FName("Loose_Wing") }) Throw(Piece, Head, Bag, 5.f, true);
		Fx().Burst(Head, 14, 1.4f, Sun, Froth, 2.f);
		Say("mum_tidies_boss", S.Pos);
	}

	void Throw(FName Piece, const FVector& From, const FVector& Bag, float Size, bool bMust = false)
	{
		if (Loose.Num() >= MostLoose && !bMust) return;
		FLoose L;
		L.Piece = Piece; L.From = From + FVector(Dice().FRandRange(-60.f, 60.f), Dice().FRandRange(-60.f, 60.f), 0); L.To = Bag; L.Size = Size;
		L.Turn = FRotator(Dice().FRandRange(-90.f, 90.f), Dice().FRandRange(0.f, 360.f), Dice().FRandRange(-90.f, 90.f));
		L.T = -Dice().FRandRange(0.f, 0.2f);
		Loose.Add(MoveTemp(L));
	}

	/** Bosses without their hat blink for as long as they take more. */
	void Dazzle(float Dt) const
	{
		if (FStripped::Until.IsEmpty()) return;
		const double T = Now();
		for (auto It = FStripped::Until.CreateIterator(); It; ++It)
		{
			FSurfer* S = Who(It.Key());
			if (!S || T >= It.Value() || !EffectOn()) { It.RemoveCurrent(); continue; }
			S->Flash = FMath::Max(S->Flash, 0.25f + 0.2f * FMath::Sin(Clock() * 9.f));
			if (FMath::FRand() < Dt * 8.f) Fx().Burst(S->Pos + Skyward(500), 2, 0.8f, Slime, Froth, 2.f);
		}
	}
};

static TWeaponAct<FAbductionAct> AlienAbduction(TEXT("AlienAbduction"), TEXT("Motherships"));
static FMergeEffect TidiesUp(TEXT("AlienAbduction"), TEXT("surfers around her lose their armor, bosses their hat"));
