#include "FxField.h"
#include "RoundGame.h"
#include "WeaponStage.h"
#include "WeaponSteady.h"

/**
 * Drive-in, the merge of Popcorn cannon and Flip-flop launcher. The centipede throws flip-flops full of popcorn. They hop from surfer to surfer,
 * and every slap pops and hits everybody beside that one as well.
 *
 * Its round effect, "Now showing": far away from the car a cinema screen stands up behind the thickest crowd. Everybody in front of it sits down and watches,
 * until the film is over and the whole thing pops.
 */
class FDriveInAct : public FSteadyAct
{
	/** T below 0 is still in the hand. */
	struct FFlop
	{
		FShot W;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
		int32 Target = 0, Left = 0, Slaps = 0, Look = 0;
		float T = 0, Flight = 0.3f, Spin = 0;
		bool bOut = false, bCar = true;
		TSharedPtr<TSet<int32>> Done;
		FPropMemo Memo;
	};
	enum class EFilm : uint8 { None, Up, Runs, Down };
	struct FFilm { EFilm Step = EFilm::None; FVector At = FVector::ZeroVector; float Yaw = 0, T = 0; TArray<int32> Guests; FPropMemo Memo; };
	TArray<FFlop> Flops;
	TArray<double> Shown;
	FFilm Film;
	double NextFilm = 0, NextCrunch = 0;
	int32 NextLook = 0;

	/** From the art, in cm: the floor of the cart, where he stands, and his hand on frame 5, when he lets go. */
	static constexpr float CartFloor = 16.8f, LetsGo = 0.165f;
	static inline const FVector Hand = FVector(0, 29, 59);
	static constexpr float ThrowSpeed = 2900.f, HopSpeed = 2300.f;
	/** The screen stands this far behind the middle of the crowd. It goes away when the car comes this close, so it's never in the way. */
	static constexpr float Behind = 700.f, TooClose = 1000.f, SitDown = 1.1f;
	static constexpr int32 FlopsSeen = 14, PopsSeen = 12, TailsSeen = 8;
	static inline const FLinearColor Butter = FLinearColor(1.f, 0.82f, 0.3f), Corn = FLinearColor(1.f, 0.96f, 0.85f);

public:
	virtual TArray<FName> Pieces() const override { return { "Drive_Cart", "Drive_Crew", "Corn_Flop_1", "Corn_Flop_2", "Drive_Screen", "Pop_Burst" }; }
	virtual void Clear() override { FMergeAct::Clear(); Forget(); Flops.Reset(); Shown.Reset(); Film = FFilm(); NextFilm = NextCrunch = 0; }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car()) return false;
		const TArray<FSurfer*> List = Closest(W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const bool bCar = FromCar();
		if (bCar) { Target = List.Num() ? List[0]->Id : 0; Fired = Now(); }
		const TSharedPtr<TSet<int32>> Done = MakeShared<TSet<int32>>();
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			const FSurfer* S = List.Num() ? List[i % List.Num()] : nullptr;
			FFlop F;
			F.W = W; F.Done = Done; F.bCar = bCar;
			F.T = -LetsGo - 0.07f * i;
			F.Target = S ? S->Id : 0;
			F.Left = S ? W.Bounces : 0;
			F.To = S ? Belly(*S) : CarAt() + Ahead() * W.Reach * 0.6 + Skyward(100);
			F.From = Muzzle(CartFloor, Hand);
			F.Look = NextLook = 1 - NextLook;
			if (S) Done->Add(S->Id);
			Flops.Add(MoveTemp(F));
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		TurnTop(Dt);
		if (!MoveFlops(Dt)) return;
		MoveFilm(Dt);
	}

	virtual void Draw() override
	{
		int32 Seen = 0;
		for (FFlop& F : Flops)
		{
			if (!F.bOut || ++Seen > FlopsSeen) continue;
			// It spins flat, or it would lose its popcorn.
			const FVector At = Place(F);
			const float Size = 2.1f * Grown(F.W, 0.7f);
			Put(F.Look ? "Corn_Flop_2" : "Corn_Flop_1", FTransform(FRotator(0, F.Spin, 0), At, FVector(Size)), NAME_None, 0.f, &F.Memo);
			// The path it hops along, so that you see whom it slaps.
			if (Seen <= TailsSeen) FWeaponStage::Tail(Fx(), At, (At - F.From).GetSafeNormal(), FMath::Min(float(FVector::Dist(At, F.From)), 480.f), 20.f * Size, Butter, Corn);
		}
		if (Film.Step != EFilm::None)
		{
			const FName Clip = Film.Step == EFilm::Up ? FName("Screen_Up") : Film.Step == EFilm::Runs ? FName("Screen_Film") : FName("Screen_Down");
			// However long it runs, it gets to its end.
			const float Time = Film.Step == EFilm::Runs ? Film.T / FilmTime() * (ClipSeconds("Drive_Screen", Clip) - 0.02f) : Film.T;
			const TGuardValue<bool> Solid(FWeaponShow::bSolid, FWeaponShow::bSolid || FWeaponStage::Aside(Car(), Crowd(), Film.At, 450.f));
			Put("Drive_Screen", FTransform(FPropArt::Facing(Film.Yaw), Film.At), Clip, Time, &Film.Memo);
		}
		if (!PartShown()) return;
		const float Since = float(Now() - Fired);
		const bool bThrows = Since >= 0.f && Since < ClipSeconds("Drive_Crew", "Crew_Throw");
		const FName Clip = bThrows ? FName("Crew_Throw") : FName("Crew_Idle");
		Put("Drive_Cart", PartNow(), NAME_None, 0.f, &Foot);
		Put("Drive_Crew", TopNow(CartFloor), Clip, bThrows ? Since : Round01(Clock(), ClipSeconds("Drive_Crew", Clip)), &Top);
	}

private:
	static FVector Place(const FFlop& F)
	{
		const float U = FMath::Clamp(F.T / FMath::Max(F.Flight, 0.01f), 0.f, 1.f);
		return FMath::Lerp(F.From, F.To, (double)U) + Skyward(FMath::Min(float(FVector::Dist(F.From, F.To)) * 0.13f, 170.f) * FMath::Sin(U * PI));
	}

	/** False if a hit ended the round. */
	bool MoveFlops(float Dt)
	{
		for (int32 i = Flops.Num() - 1; i >= 0; --i)
		{
			FFlop& F = Flops[i];
			F.T += Dt;
			if (F.T < 0.f) continue;
			F.Spin += 720.f * Dt;
			if (const FSurfer* S = Who(F.Target); S && !S->bDead) F.To = Belly(*S);
			if (!F.bOut)
			{
				F.bOut = true;
				if (F.bCar) F.From = Muzzle(CartFloor, Hand);
				F.Flight = FMath::Clamp(float(FVector::Dist(F.From, F.To)) / ThrowSpeed, 0.1f, 1.1f);
				Say("flop_throw", F.From, 1.f, Dice().FRandRange(0.92f, 1.1f));
			}
			if (F.T < F.Flight) continue;

			// Where it goes next is decided before the hit, because a hit can end the round.
			const FShot W = F.W;
			const FVector At = F.To, Way = (F.To - F.From).GetSafeNormal2D();
			const int32 Id = F.Target;
			const float Pitch = 1.f + 0.06f * F.Slaps++;
			const FSurfer* Next = nullptr;
			if (F.Left > 0)
			{
				double Best = 1.0e18;
				for (const FSurfer* O : Near(At, W.Radius, W))
					if (const double D = FVector::DistSquared(O->Pos, At); !O->bDead && D < Best && !F.Done->Contains(O->Id)) { Best = D; Next = O; }
			}
			if (Next)
			{
				const float Extra = FMath::Max(F.T - F.Flight, 0.f);
				F.Done->Add(Next->Id);
				--F.Left;
				F.From = At;
				F.Target = Next->Id; F.To = Belly(*Next);
				F.Flight = FMath::Clamp(float(FVector::Dist(F.From, F.To)) / HopSpeed, 0.14f, 0.45f);
				F.T = FMath::Min(Extra, F.Flight * 0.99f);
			}
			else Flops.RemoveAtSwap(i);
			const int32 Were = Flops.Num();
			Slap(Id, At, Way, Pitch, W);
			if (Flops.Num() < Were) return false;
		}
		return true;
	}

	/** Its own surfer gets all of it, and everybody beside that one gets the popcorn. */
	void Slap(int32 Id, const FVector& At, const FVector& Way, float Pitch, const FShot& W)
	{
		const float Pops = Far(TEXT("PopRadius")), Share = Effect(TEXT("PopShare"));
		const double T = Now();
		Shown.RemoveAll([T](double S) { return T - S > 0.4 || S > T; });
		if (Shown.Num() < PopsSeen)
		{
			Shown.Add(T);
			Show("Pop_Burst", "Pop_Burst", FTransform(FRotator(0, Dice().FRandRange(0.f, 360.f), 0), At, FVector(Pops / 100.f * 0.5f)), ClipSeconds("Pop_Burst", "Pop_Burst"), 0.05f);
			Say("flop_slap", At, 1.f, Pitch);
			Say("popcorn_pop", At, 0.8f, Dice().FRandRange(0.92f, 1.1f));
		}
		TArray<int32> Hit;
		if (Id) Hit.Add(Id);
		if (Share > 0.f) for (const FSurfer* S : Near(At, Pops, W)) if (!S->bDead) Hit.AddUnique(S->Id);
		for (const int32 H : Hit)
		{
			FSurfer* S = Who(H);
			if (!S) continue;
			FBlow Blow; Blow.End = H == Id ? ESurferClip::Swatted : ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = ((S->Pos - At).GetSafeNormal2D() * 0.5 + Way).GetSafeNormal() * 330. + Skyward(Dice().FRandRange(450.f, 650.f));
			Strike(*S, H == Id ? W.Damage : W.Damage * Share, W, Blow);
		}
	}

	// ---- the round effect
	/** Nobody is held longer than evolutions may, sitting down included. */
	float FilmTime() const { return FMath::Clamp(Effect(TEXT("FilmSeconds")), 1.f, FMath::Min(LongestHold, FTricks::HoldSeconds()) - 0.7f); }

	void MoveFilm(float Dt)
	{
		const double T = Now();
		if (Film.Step == EFilm::None)
		{
			if (!EffectOn()) { NextFilm = 0; return; }
			if (NextFilm <= 0.0) NextFilm = T + 5.0; // the first one soon, so everybody sees what this merge does
			const bool bAsked = AskedFor();
			if (!bAsked && (T < NextFilm || !Fighting())) return;
			NextFilm = T + (Open(bAsked) ? FMath::Max(Effect(TEXT("Every")), 3.f) : 1.f);
			return;
		}
		if (Round().IsOver() || !EffectOn())
		{
			for (const int32 Id : Film.Guests) if (FSurfer* S = Who(Id); S && S->Mood == ESurferMood::Held) Release(*S, FVector::ZeroVector);
			Film = FFilm(); NextFilm = 0;
			return;
		}
		Film.T += Dt;
		Film.Guests.RemoveAll([this](int32 Id) { const FSurfer* S = Who(Id); return !S || S->bDead || S->Mood != ESurferMood::Held; });
		const FVector Eyes = Film.At + Skyward(230);
		for (int32 k = 0; k < Film.Guests.Num(); ++k)
		{
			FSurfer* S = Who(Film.Guests[k]);
			S->Yaw = YawAlong(Film.At - S->Pos);
			if (Film.Step == EFilm::Runs && Film.T > SitDown) S->HoldClip = k % 3 ? ESurferClip::LunchChew : ESurferClip::LunchChewFast;
		}
		if (Film.Step == EFilm::Up && Film.T >= ClipSeconds("Drive_Screen", "Screen_Up")) { Film.Step = EFilm::Runs; Film.T = 0.f; }
		else if (Film.Step == EFilm::Runs)
		{
			Hum("drive_film_loop", Eyes);
			if (Film.Guests.Num() && T >= NextCrunch) { NextCrunch = T + 0.35; Say("LunchChew", Who(Film.Guests[Dice().RandRange(0, Film.Guests.Num() - 1)])->Pos, 0.6f, Dice().FRandRange(0.9f, 1.15f)); }
			if (Film.T >= FilmTime() || FVector::Dist2D(CarAt(), Film.At) < TooClose) { Film.Step = EFilm::Down; Film.T = 0.f; TheEnd(); }
		}
		else if (Film.Step == EFilm::Down && Film.T >= ClipSeconds("Drive_Screen", "Screen_Down")) Film = FFilm();
	}

	/** Behind the thickest crowd that is far enough away and not in the player's way. False if there is none. */
	bool Open(bool bAnyway)
	{
		const FShot W = Shot();
		const FVector C = CarAt();
		const float Away = Far(TEXT("AwayMetres")), Wide = Far(TEXT("SeatRadius"));
		const TArray<FSurfer*> All = Near(CarFlat(), 9000.f, W);
		const auto PlaceOf = [this, &C](const FVector& P)
		{
			const FVector At = P + (P - C).GetSafeNormal2D() * Behind;
			return OnFloor(FVector2f(At.X, At.Y), P.Z);
		};
		const auto Fits = [this, &PlaceOf](const FVector& P)
		{
			const FVector At = PlaceOf(P);
			return !OnTheRoad(At) && FMath::Abs(At.Z - P.Z) <= 400.;
		};
		const auto Count = [&](const FSurfer& S) { return float(Around(S.Flat(), Wide * 0.7f)); };
		const FSurfer* S = Choose(All, 24, [&](const FSurfer& O)
		{
			if (Crowd().InAir(O) || O.Info->bBoss) return -100.f;
			return Count(O) - (!bAnyway && FVector::Dist2D(O.Pos, C) < Away ? 1000.f : 0.f) - (!Fits(O.Pos) ? 1000.f : 0.f);
		});
		if (!S || Crowd().InAir(*S)) return false;
		if (!bAnyway && (Count(*S) < Effect(TEXT("Enemies")) || FVector::Dist2D(S->Pos, C) < Away || !Fits(S->Pos))) return false;

		const FVector Middle = S->Pos;
		Film = FFilm();
		Film.Step = EFilm::Up;
		Film.At = PlaceOf(Middle);
		if (FMath::Abs(Film.At.Z - Middle.Z) > 400.)
		{
			const FVector Other = Middle - (Middle - C).GetSafeNormal2D() * Behind;
			const FVector Alt = OnFloor(FVector2f(Other.X, Other.Y), Middle.Z);
			if (FMath::Abs(Alt.Z - Middle.Z) <= 400.) Film.At = Alt;
		}
		Film.Yaw = YawAlong(Middle - Film.At);
		const FVector Front = Toward(Film.Yaw);
		TArray<FSurfer*> Guests = Near(Middle, Wide, W);
		Guests.Sort([&Middle](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared2D(A.Pos, Middle) < FVector::DistSquared2D(B.Pos, Middle); });
		const int32 Seats = FMath::RoundToInt(Effect(TEXT("Seats")));
		const float Long = FilmTime() + 0.6f;
		for (FSurfer* G : Guests)
		{
			// Whoever stands behind the screen sees nothing and walks on. A boss stays on his feet, but he walks slower to watch.
			if (((G->Pos - Film.At) | Front) < 150.) continue;
			if (G->Info->bBoss) Crowd().Chill(*G, Effect(TEXT("BossSlow")), Long);
			else if (Film.Guests.Num() < Seats && Grab(*G, Long, ESurferClip::LunchSit)) Film.Guests.Add(G->Id);
		}
		Say("drive_film_start", Film.At + Skyward(230));
		Fx().Foam(Film.At, 1.f);
		return true;
	}

	/** Everybody who watched gets a whole cinema's popcorn at once. */
	void TheEnd()
	{
		const TArray<int32> Guests = Film.Guests;
		const FVector At = Film.At;
		const FShot W = Shot();
		const float Hurts = Effect(TEXT("EndDamage"));
		Film.Guests.Reset();
		Say("drive_the_end", At + Skyward(230));
		Fx().Burst(At + Skyward(230), 18, 1.4f, Corn, Butter, 0.4f);
		Shake(At, 0.25f);
		for (const int32 Id : Guests)
		{
			FSurfer* S = Who(Id);
			if (!S || S->bDead) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(450.f, 750.f) + Skyward(Dice().FRandRange(550.f, 850.f));
			Release(*S, Blow.Kick);
			Wound(*S, Hurts, W, Blow);
		}
	}
};

static TWeaponAct<FDriveInAct> DriveIn(TEXT("DriveIn"), TEXT("Flip-flops"));
static FMergeEffect NowShowing(TEXT("DriveIn"), TEXT("a crowd sits down for a film"));
