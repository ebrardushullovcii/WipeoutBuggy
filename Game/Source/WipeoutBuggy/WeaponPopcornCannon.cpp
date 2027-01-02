#include "FxField.h"
#include "TunePanel.h"
#include "WeaponSteady.h"

/**
 * Popcorn cannon. A corn cob in a popcorn cart shoots off its own kernels. The first of every volley goes to the closest surfer, the others spread over everybody beside that one,
 * and each kernel pops into popcorn where it hits and gets everybody close to it.
 *
 * Mini evolution, Movie Night: the cob puts on 3D glasses. Now and then a tub of popcorn as tall as a surfer comes down in the thickest crowd.
 * Whoever is close sits down around it and eats, until it bursts.
 */
class FPopcornAct : public FSteadyAct
{
	/** T below 0 is still in the barrel. */
	struct FKernel { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0; float T = 0, Flight = 0.2f; bool bOut = false, bCar = true, bFirst = false; FPropMemo Memo; };
	struct FGuest { int32 Id = 0; FVector From = FVector::ZeroVector, Seat = FVector::ZeroVector; float In = 0; };
	enum class ETub : uint8 { Falls, Lands, Stands, Bursts, Gone };
	struct FTub { FShot W; FVector At = FVector::ZeroVector; ETub Step = ETub::Falls; float T = 0; bool bBurst = false; TArray<FGuest> Guests; FPropMemo Memo; };
	TArray<FKernel> Kernels;
	TArray<FTub> Tubs;
	/** When the last pops were shown, so that there are never too many. */
	TArray<double> Shown;
	double NextTub = 0, NextCrunch = 0;

	/** From the art, in cm: the cart's rim, and the end of the barrel seen from there. */
	static constexpr float Rim = 36.f;
	static inline const FVector Barrel = FVector(0, 45, 17.5);
	static constexpr float Speed = 3800.f, FallFor = 0.55f, FallFrom = 1900.f, SeatAway = 190.f, SitDown = 1.1f;
	/** The burst begins on frame 5. */
	static constexpr float BurstAt = 0.17f;
	static constexpr int32 KernelsSeen = 30, PopsSeen = 14;
	static inline const FLinearColor Butter = FLinearColor(1.f, 0.82f, 0.3f), Corn = FLinearColor(1.f, 0.96f, 0.85f);

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber SprayShare = FTrickNumber(TEXT("SprayShare"), 0.88f); // the kernels' damage. The tub gets the rest
	static inline FTrickNumber TubEvery = FTrickNumber(TEXT("TubEvery"), 7.f); // s
	static inline FTrickNumber TubStays = FTrickNumber(TEXT("TubStays"), 4.f); // s, eating
	static inline FTrickNumber TubSeats = FTrickNumber(TEXT("TubSeats"), 9.f);
	static inline FTrickNumber TubReach = FTrickNumber(TEXT("TubReach"), 5.f); // m, for seats and for the burst
	static inline FTrickNumber TubBurst = FTrickNumber(TEXT("TubBurst"), 6.f); // damage, as a share of one kernel
	static inline FTrickNumber TubSize = FTrickNumber(TEXT("TubSize"), 0.85f);

	virtual TArray<FName> Pieces() const override { return { "Popcorn_Cart", "Popcorn_Cob", "Movie_Cart", "Movie_Cob", "Kernel", "Pop_Burst", "Movie_Tub" }; }
	virtual void Clear() override { Forget(); Kernels.Reset(); Tubs.Reset(); Shown.Reset(); NextTub = NextCrunch = 0; }

	virtual bool Fire(const FShot& W) override
	{
		if (IsOn() && !W.bEvolved) return FireEvolved(FTricks::Stronger(W));
		return Spray(W);
	}
	virtual bool FireEvolved(const FShot& W) override
	{
		FShot Less = W;
		Less.Damage *= Tuned(SprayShare);
		if (!Spray(Less)) return false;
		if (Now() >= NextTub) DropTub(W);
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) { Fx().Burst(PartPlace().GetLocation() + Skyward(60), 12, 0.7f, Butter, Corn, 0.4f); NextTub = Now() + 1.0; }
		TurnTop(Dt);
		if (!MoveKernels(Dt)) return;
		MoveTubs(Dt);
	}

	virtual void Draw() override
	{
		int32 Seen = 0;
		for (FKernel& K : Kernels)
		{
			if (!K.bOut || ++Seen > KernelsSeen) continue;
			const FVector D = K.To - K.From;
			Put("Kernel", FTransform(Along(D), Place(K), FVector(1.35f * Grown(K.W, 0.65f))), "Kernel_Fly", Round01(K.T, ClipSeconds("Kernel", "Kernel_Fly")), &K.Memo);
		}
		for (FTub& B : Tubs) DrawTub(B);
		if (!PartShown()) return;
		const bool bMovie = IsOn();
		const FName Cob = bMovie ? FName("Movie_Cob") : FName("Popcorn_Cob");
		const float Interval = Arms ? Shot().L->Interval : 0.5f;
		const FName Clip = Now() - Fired < Interval * 1.3f + 0.1f ? (bMovie ? FName("MovieCob_Fire") : FName("Cob_Fire")) : (bMovie ? FName("MovieCob_Idle") : FName("Cob_Idle"));
		Put(bMovie ? "Movie_Cart" : "Popcorn_Cart", PartNow(), NAME_None, 0.f, &Foot);
		Put(Cob, TopNow(Rim), Clip, Round01(Clock(), ClipSeconds(Cob, Clip)), &Top);
	}

private:
	/** The first kernel gets the closest one, and the rest whoever stands in the cone around that way. */
	bool Spray(const FShot& W)
	{
		if (!Car()) return false;
		const FVector C = CarAt();
		TArray<FSurfer*> List = Closest(W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const int32 First = List.Num() ? List[0]->Id : 0;
		const float Way = List.Num() ? YawAlong(List[0]->Pos - C) : YawAlong(Ahead()), Half = W.L->Arc * 0.5f;
		List.RemoveAll([&](const FSurfer* S) { return S->Id != First && FMath::Abs(FMath::FindDeltaAngleDegrees(Way, YawAlong(S->Pos - C))) > Half; });
		const bool bCar = FromCar();
		if (bCar) { Target = First; Fired = Now(); }
		const int32 N = FMath::Max(W.Count, 1);
		// They come one after the other, so it never sounds like one big shot.
		const float Apart = FMath::Min(W.L->Interval * 0.75f / N / FMath::Max(Arms->Power().FireRate + 1.f, 1.f), 0.09f);
		for (int32 i = 0; i < N; ++i)
		{
			const FSurfer* S = i ? Any(List) : Who(First);
			FKernel K;
			K.W = W; K.T = -Apart * i; K.bCar = bCar; K.bFirst = i == 0;
			K.Target = S ? S->Id : 0;
			K.To = S ? Belly(*S) : C + Toward(Way + Dice().FRandRange(-Half, Half)) * (W.Reach * Dice().FRandRange(0.4f, 0.9f));
			K.From = Muzzle(Rim, Barrel);
			Kernels.Add(MoveTemp(K));
		}
		return true;
	}

	static FVector Place(const FKernel& K)
	{
		const float U = FMath::Clamp(K.T / FMath::Max(K.Flight, 0.01f), 0.f, 1.f);
		return FMath::Lerp(K.From, K.To, (double)U) + Skyward(float(FVector::Dist(K.From, K.To)) * 0.06f * FMath::Sin(U * PI));
	}

	/** False if a hit ended the round. */
	bool MoveKernels(float Dt)
	{
		for (int32 i = Kernels.Num() - 1; i >= 0; --i)
		{
			FKernel& K = Kernels[i];
			K.T += Dt;
			if (K.T < 0.f) continue;
			// It follows whoever it was meant for.
			if (const FSurfer* S = Who(K.Target); S && !S->bDead) K.To = Belly(*S);
			if (!K.bOut)
			{
				K.bOut = true;
				if (K.bCar) K.From = Muzzle(Rim, Barrel);
				K.Flight = FMath::Clamp(float(FVector::Dist(K.From, K.To)) / Speed, 0.08f, 1.f);
				if (K.bFirst) Say("popcorn_fire", K.From);
			}
			if (K.T < K.Flight) continue;
			const FShot W = K.W;
			const FVector At = K.To, From = K.From;
			const int32 Meant = K.Target;
			Kernels.RemoveAtSwap(i);
			Pop(At, From, Meant, W);
			if (Kernels.Num() < i) return false;
		}
		return true;
	}

	void Pop(const FVector& At, const FVector& From, int32 Meant, const FShot& W)
	{
		const double T = Now();
		Shown.RemoveAll([T](double S) { return T - S > 0.5 || S > T; });
		if (Shown.Num() < PopsSeen)
		{
			// Its popcorn flies about as far as it hurts.
			Shown.Add(T);
			Show("Pop_Burst", "Pop_Burst", FTransform(FRotator(0, Dice().FRandRange(0.f, 360.f), 0), At, FVector(W.Radius / 100.f * 0.62f)), ClipSeconds("Pop_Burst", "Pop_Burst"), 0.05f);
			Say("popcorn_pop", At, 1.f, Dice().FRandRange(0.92f, 1.1f));
		}
		TArray<int32> Hit;
		for (const FSurfer* S : Near(At, W.Radius, W)) if (!S->bDead) Hit.Add(S->Id);
		if (const FSurfer* S = Who(Meant); S && !S->bDead) Hit.AddUnique(Meant);
		const FVector Way = (At - From).GetSafeNormal2D();
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = ((S->Pos - At).GetSafeNormal2D() * 0.5 + Way).GetSafeNormal() * 300. + Skyward(Dice().FRandRange(450.f, 650.f));
			Strike(*S, W.Damage, W, Blow);
		}
	}

	// ---- the mini evolution
	void DropTub(const FShot& W)
	{
		const FVector Origin = CarAt(), Forward = Ahead();
		const FVector GroundOrigin(Origin.X, Origin.Y, Floor(FVector2f(Origin.X, Origin.Y), Origin.Z));
		TArray<FSurfer*> Front, Back;
		for (FSurfer* O : Near(GroundOrigin, W.Reach, W))
		{
			if (Crowd().InAir(*O)) continue;
			(FVector::DotProduct(O->Pos - Origin, Forward) > 0. ? Front : Back).Add(O);
		}
		const FSurfer* S = Choose(Front.Num() ? Front : Back, 14, [this](const FSurfer& O) { return float(Around(O.Flat(), 500.f)) * (OnTheRoad(O.Pos) ? 0.65f : 1.f); });
		if (!S && !Always()) return;
		FTub B;
		B.W = W;
		B.At = S ? Lead(*S, FallFor) : Origin + Forward * 1200.;
		B.At.Z = Floor(FVector2f(B.At.X, B.At.Y), B.At.Z);
		NextTub = Now() + Tuned(TubEvery);
		Say("movie_tub_fall", B.At + Skyward(400));
		Tubs.Add(MoveTemp(B));
	}

	bool MoveTubs(float Dt)
	{
		for (int32 k = 0; k < Tubs.Num(); ++k)
		{
			FTub& B = Tubs[k];
			B.T += Dt;
			B.Guests.RemoveAll([this](const FGuest& G) { const FSurfer* S = Who(G.Id); return !S || S->bDead || S->Mood != ESurferMood::Held; });
			if (B.Step == ETub::Falls && B.T >= FallFor)
			{
				B.Step = ETub::Lands; B.T = 0.f;
				Say("movie_tub_land", B.At);
				Fx().Foam(B.At, 1.f);
				Shake(B.At, 0.25f);
				Invite(B);
			}
			else if (B.Step == ETub::Lands && B.T >= ClipSeconds("Movie_Tub", "Tub_Land")) { B.Step = ETub::Stands; B.T = 0.f; }
			else if (B.Step == ETub::Stands && B.T >= FMath::Min(Tuned(TubStays), LongestHold - 1.f)) { B.Step = ETub::Bursts; B.T = 0.f; }
			else if (B.Step == ETub::Bursts)
			{
				if (!B.bBurst && B.T >= BurstAt)
				{
					B.bBurst = true;
					Burst(k);
					if (!Tubs.IsValidIndex(k)) return false;
				}
				if (Tubs[k].T >= ClipSeconds("Movie_Tub", "Tub_Burst")) Tubs[k].Step = ETub::Gone;
			}
			Seat(Tubs[k], Dt);
		}
		Tubs.RemoveAll([](const FTub& B) { return B.Step == ETub::Gone; });
		return true;
	}

	/** The closest ones get a seat, everybody the one nearest to where they stand. */
	void Invite(FTub& B)
	{
		const int32 Seats = FMath::Clamp(FMath::RoundToInt(Tuned(TubSeats)), 0, 16);
		TArray<FSurfer*> List = Near(B.At, Tuned(TubReach) * 100.f, B.W);
		List.Sort([&B](const FSurfer& X, const FSurfer& Y) { return FVector::DistSquared2D(X.Pos, B.At) < FVector::DistSquared2D(Y.Pos, B.At); });
		TArray<bool> Taken; Taken.Init(false, Seats);
		for (FSurfer* S : List)
		{
			if (B.Guests.Num() >= Seats) break;
			const FVector From = S->Pos;
			if (!Grab(*S, Tuned(TubStays) + 1.2f, ESurferClip::LunchSit)) continue;
			int32 Best = INDEX_NONE; float Least = MAX_flt;
			for (int32 i = 0; i < Seats; ++i)
				if (const float D = FMath::Abs(FMath::FindDeltaAngleDegrees(YawAlong(From - B.At), 360.f * i / Seats)); !Taken[i] && D < Least) { Least = D; Best = i; }
			if (Best == INDEX_NONE) break;
			Taken[Best] = true;
			FGuest G;
			G.Id = S->Id; G.From = From;
			G.Seat = B.At + Toward(360.f * Best / Seats) * (SeatAway * Tuned(TubSize) + (Best % 2) * 45.);
			G.Seat.Z = Floor(FVector2f(G.Seat.X, G.Seat.Y), B.At.Z);
			B.Guests.Add(G);
		}
	}

	/** They hurry to their seats, look at the tub and eat. */
	void Seat(FTub& B, float Dt)
	{
		for (FGuest& G : B.Guests)
		{
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) continue;
			G.In += Dt;
			S->Pos = FMath::Lerp(G.From, G.Seat, (double)Eased(G.In / 0.35f));
			S->Yaw = YawAlong(B.At - G.Seat);
			if (G.In > SitDown) S->HoldClip = G.Id % 3 ? ESurferClip::LunchChew : ESurferClip::LunchChewFast;
		}
		if (B.Step == ETub::Stands && B.Guests.Num() && Now() >= NextCrunch)
		{
			NextCrunch = Now() + 0.3;
			Say("LunchChew", B.At + Skyward(80), 0.7f, Dice().FRandRange(0.9f, 1.15f));
		}
	}

	void Burst(int32 k)
	{
		const FTub B = Tubs[k];
		const float Wide = Tuned(TubReach) * 100.f, Hurts = B.W.Damage * Tuned(TubBurst);
		const FVector Middle = B.At + Skyward(150);
		Say("movie_tub_burst", Middle);
		Fx().Burst(Middle, 16, 1.2f, Corn, Butter, 0.3f);
		Fx().Ring(B.At, Wide, Butter, 0.35f);
		Shake(B.At, 0.3f);
		TArray<int32> Hit;
		for (const FGuest& G : B.Guests) Hit.Add(G.Id);
		for (const FSurfer* S : Near(B.At, Wide, B.W)) if (!S->bDead) Hit.AddUnique(S->Id);
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
			Blow.Kick = (S->Pos - B.At).GetSafeNormal2D() * Dice().FRandRange(500.f, 750.f) + Skyward(Dice().FRandRange(550.f, 800.f));
			if (B.Guests.ContainsByPredicate([Id](const FGuest& G) { return G.Id == Id; }) && S->Mood == ESurferMood::Held) Release(*S, Blow.Kick);
			Strike(*S, Hurts, B.W, Blow);
			if (!Tubs.IsValidIndex(k)) return;
		}
	}

	void DrawTub(FTub& B)
	{
		const float Size = Tuned(TubSize);
		FName Clip = "Tub_Wait"; float Time = 0.f; FVector At = B.At;
		if (B.Step == ETub::Falls)
		{
			const float U = FMath::Clamp(B.T / FallFor, 0.f, 1.f);
			At += Skyward(FallFrom * (1.f - U * U));
			Clip = "Tub_Land"; // its first frame is a tub in a hurry
			Fx().Disc(B.At + Skyward(6), (90.f + 60.f * U) * Size, FLinearColor::Black, 0.15f + 0.3f * U);
		}
		else if (B.Step == ETub::Lands) { Clip = "Tub_Land"; Time = B.T; }
		else if (B.Step == ETub::Stands) Time = Round01(B.T, ClipSeconds("Movie_Tub", Clip));
		else { Clip = "Tub_Burst"; Time = B.T; }
		// The face looks at the camera.
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		Put("Movie_Tub", FTransform(FPropArt::Facing(YawAlong(Eye - B.At)), At, FVector(Size)), Clip, Time, &B.Memo);
	}
};

static TWeaponAct<FPopcornAct> PopcornCannon(TEXT("PopcornCannon"), TEXT("Kernels"));

static FTunePageMaker MovieNightLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: a tub every"), TEXT("s"), TEXT("PopcornCannon"), FPopcornAct::TubEvery, 0.5, 1, 30, 1);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: they eat for"), TEXT("s"), TEXT("PopcornCannon"), FPopcornAct::TubStays, 0.5, 1, 5, 1);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: seats around the tub"), TEXT(""), TEXT("PopcornCannon"), FPopcornAct::TubSeats, 1, 0, 16, 0);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: how far the tub reaches"), TEXT("m"), TEXT("PopcornCannon"), FPopcornAct::TubReach, 0.5, 1, 12, 1);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: damage of the burst, in kernels"), TEXT(""), TEXT("PopcornCannon"), FPopcornAct::TubBurst, 0.5, 0, 30, 1);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: size of the tub"), TEXT(""), TEXT("PopcornCannon"), FPopcornAct::TubSize, 0.1, 0.4, 2.5, 1);
	FTricks::Line(P, TEXT("Popcorn cannon, Movie Night: damage of the kernels"), TEXT(""), TEXT("PopcornCannon"), FPopcornAct::SprayShare, 0.02, 0.2, 2, 2);
}, FTricks::Shown);
