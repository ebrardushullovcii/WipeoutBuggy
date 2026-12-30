#include "FxField.h"
#include "RoundGame.h"
#include "WeaponCarPart.h"

/**
 * Gift Wrap, the mini evolution of the harpoon chain. The dog runs round a whole group until his chain is used up, and because he is a good dog, he brings them back as a present.
 * You drag the parcel along behind you, and it knocks over whoever is in its way. Then the paper flies up, and so does everybody.
 */
class FGiftWrapAct : public FCarPartAct
{
	enum EStep : uint8 { Leaping, Running, Tied, Opened };
	/** From is where he stood when the dog came, seen from the middle of the group. */
	struct FGuest { int32 Id = 0, Seat = 1; FVector From = FVector::ZeroVector; };
	struct FParcel
	{
		FShot W; TArray<FGuest> Guests; EStep Step = Leaping; int32 Target = 0;
		/** Seconds in this step. Wide: the first lap's radius. Rope: how long the chain may be right now. Start: where on the circle he begins, in degrees. */
		float T = 0, Size = 1, Wide = 0, Rope = 0, Start = 0, Yaw = 0, DogYaw = 0;
		/** When they were caught. */
		double Since = 0;
		bool bLetGo = false;
		FVector At = FVector::ZeroVector, Was = FVector::ZeroVector, Dog = FVector::ZeroVector, DogFrom = FVector::ZeroVector;
		FQuat Turn = FQuat::Identity;
		/** Until when somebody isn't hit by it again, by Id. */
		TMap<int32, double> Hits;
		FPropMemo Paper, Runner;
	};
	TArray<FParcel> Parcels;
	double FiredAt = -100, HomeAt = -100;
	FPropMemo House, Bow;

	/** From the art, at 24 a second: the bow pops up on frame 16 of tying, and everybody flies on frame 8 of opening. */
	static constexpr float BowPops = 15 / 24.f, FlingsOut = 7 / 24.f;
	static constexpr float Leap = 0.26f, DogHigh = 50.f, DogLong = 190.f;
	/** How far from the middle the seats are when the paper comes, in cm. */
	static constexpr float SeatOut = 132.f;
	static constexpr int32 Seats = 6, AtOnce = 2;
	/** Falling down again belongs to the seconds somebody may be held. */
	static constexpr float Falling = 0.7f;
	static constexpr ESurferClip Scared = WeaponClips::Huddled<ESurferClip>(), InPaper = WeaponClips::Wrapped<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber Most = FTrickNumber(TEXT("Most"), 6.f); // in one parcel, up to 6
	static inline FTrickNumber GroupReach = FTrickNumber(TEXT("GroupReach"), 1.3f); // how far around the first one, as a share of Radius
	static inline FTrickNumber Laps = FTrickNumber(TEXT("Laps"), 2.f);
	static inline FTrickNumber LapSeconds = FTrickNumber(TEXT("LapSeconds"), 1.2f); // for all laps together
	static inline FTrickNumber DragSeconds = FTrickNumber(TEXT("DragSeconds"), 2.6f); // more doesn't fit into the six seconds they may be held
	static inline FTrickNumber ChainShort = FTrickNumber(TEXT("ChainShort"), 7.f); // m behind the car, when it's reeled in
	static inline FTrickNumber ChainLong = FTrickNumber(TEXT("ChainLong"), 1.2f); // while he is still running, as a share of Reach. If the car is further away, it already pulls
	static inline FTrickNumber DragDamage = FTrickNumber(TEXT("DragDamage"), 0.75f); // whoever is in the way, as a share of Damage
	static inline FTrickNumber GuestDamage = FTrickNumber(TEXT("GuestDamage"), 2.f); // whoever was in it, when it opens, as a share of Damage
	/** From the F1 menu. */
	static inline bool bTieNow = false;

	virtual TArray<FName> Pieces() const override { return { "Kennel", "Kennel_BumperArms", "Kennel_Bow", "WrapDog", "GiftBundle", "Chain_Meter" }; }
	virtual bool OwnPart() const override { return true; }
	virtual void Clear() override { Parcels.Reset(); FiredAt = HomeAt = -100; bTieNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		const int32 Extra = FTricks::bExtraDogs ? FTricks::Extras(W) : 0;
		const int32 Room = AtOnce + Extra - Parcels.Num();
		if (!Car() || Room <= 0) return false;
		int32 Sent = 0;
		for (; Sent < FMath::Min(1 + Extra, Room); ++Sent) if (!SendDog(W)) break;
		if (!Sent) return false;
		FiredAt = Now();
		Say("HarpoonFire", Home());
		return true;
	}

	bool SendDog(const FShot& W)
	{
		TArray<FSurfer*> List = Near(CarAt(), W.Reach, W);
		List.RemoveAll([this](const FSurfer* S) { return S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || Wanted(S->Id); });
		// The biggest group he can tie up. If there's nobody like that, he only bites.
		const float Far = W.Radius * Tuned(GroupReach);
		const FSurfer* S = Choose(List, 40, [&](const FSurfer& O)
		{
			if (!Fits(O)) return 0.f;
			float N = 1.f;
			for (const FSurfer* Other : List) N += Fits(*Other) && FVector::DistSquared(Other->Pos, O.Pos) < FMath::Square(Far);
			const float Score = FMath::Min(N, Tuned(Most) + 1.f) + float(FVector2f::Distance(O.Flat(), CarFlat())) / FMath::Max(W.Reach, 1.f) * 0.5f;
			// Give each dog a different pack if there is one.
			if (FTricks::bExtraDogs && FTricks::Extras(W) > 0)
				for (const FParcel& Other : Parcels)
					if (Other.Step == Leaping && FVector::DistSquared2D(Other.At, O.Pos) < FMath::Square(Far * 2.f)) return Score * .1f;
			return Score;
		});
		if (!S) return false;
		FParcel P;
		P.W = W; P.Target = S->Id; P.At = P.Was = S->Pos; P.Dog = P.DogFrom = Home(); P.DogYaw = YawAlong(S->Pos - P.Dog);
		Parcels.Add(MoveTemp(P));
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (FiredAt > Now() || HomeAt > Now()) FiredAt = HomeAt = -100; // from a round that is over
		if (!IsOn() || !Car()) { DropAll(); return; }
		if (bTieNow) Fire(FTricks::Stronger(Shot()));
		bTieNow = false;
		for (int32 k = 0; k < Parcels.Num(); ++k)
		{
			FParcel& P = Parcels[k];
			P.T += Dt; P.Was = P.At;
			bool bStays = true;
			if (P.Step == Leaping) bStays = MoveLeap(k);
			else if (P.Step == Running) MoveLaps(P, Dt);
			else if (P.Step == Tied) bStays = MoveTied(k, Dt);
			else bStays = MoveOpened(k, Dt);
			// A hit can end the round, and then everything is gone.
			if (!Parcels.IsValidIndex(k)) return;
			if (!bStays) Parcels.RemoveAt(k--);
		}
	}

	virtual void Draw() override
	{
		if (!Car()) return;
		if (PartShown()) DrawKennel();
		const FVector From = Parcels.Num() ? Home() : FVector::ZeroVector;
		for (FParcel& P : Parcels)
		{
			const float Look = P.W.Look;
			const bool bDogOut = P.Step != Opened || P.T < GoesHome(P);
			if (bDogOut)
			{
				const FName Clip = P.Step == Running ? FName("Dog_Lap") : P.Step == Tied ? FName("Dog_Tug") : FName("Dog_Fly");
				const float Long = FMath::Max(ClipSeconds("WrapDog", Clip), 0.1f);
				Put("WrapDog", FTransform(FPropArt::Facing(P.DogYaw), P.Dog, FVector(Look)), Clip, FMath::Fmod(P.T, Long), &P.Runner);
			}
			if (P.Step == Running)
			{
				// The chain he has laid so far, and the piece from the car to where he began.
				const float Done = LapDone(P);
				const int32 N = FMath::CeilToInt(Done * Tuned(Laps) * 10.f);
				const FVector First = OnLap(P, 0.f);
				Chain(From, First, Look, 14);
				FVector Last = First;
				for (int32 i = 1; i <= FMath::Min(N, 24); ++i) { const FVector Next = OnLap(P, Done * i / FMath::Min(N, 24)); Chain(Last, Next, Look, 1); Last = Next; }
			}
			else if (bDogOut) Chain(From, P.Dog, Look, 14);
			if (P.Step == Tied || (P.Step == Opened && P.Guests.Num() && P.T < ClipSeconds("GiftBundle", "Bundle_Open")))
			{
				const float Tying = ClipSeconds("GiftBundle", "Bundle_Tie");
				const FTransform At = BundleNow(P);
				if (P.Step == Opened) Put("GiftBundle", At, "Bundle_Open", P.T, &P.Paper);
				else if (P.T < Tying) Put("GiftBundle", At, "Bundle_Tie", P.T, &P.Paper);
				else Put("GiftBundle", At, "Bundle_Drag", FMath::Fmod(P.T - Tying, 1.f), &P.Paper);
			}
		}
	}

private:
	FVector Home() const { return PartPoint("Kennel_DogSpot", FVector(0, 60, 45)); }
	bool Wanted(int32 Id) const { for (const FParcel& P : Parcels) if (P.Step == Leaping && P.Target == Id) return true; return false; }
	bool Fits(const FSurfer& S) const { return Tuned(Most) >= 1.f && CanGrab(S) && !Crowd().InAir(S) && S.Mood != ESurferMood::Ride && S.Mood != ESurferMood::Fly; }
	static ESurferClip ClipFor(const FSurfer& S, ESurferClip Mine, ESurferClip Otherwise) { return Mine != ESurferClip::Num && S.Kind == 0 ? Mine : Otherwise; }

	// ---- the kennel, with a bow of its own
	void DrawKennel()
	{
		const FTransform At = PartNow();
		bool bOut = false;
		for (const FParcel& P : Parcels) bOut |= P.Step != Opened || P.T < GoesHome(P);
		const float Ago = float(Now() - FiredAt) * 1.6f, Back = float(Now() - HomeAt);
		FName Clip = "Kennel_Wait"; float Time = Clock();
		if (Ago < ClipSeconds("Kennel", "Kennel_Fire")) { Clip = "Kennel_Fire"; Time = Ago; }
		else if (bOut) { Clip = "Kennel_Reel"; Time = FMath::Fmod(Clock(), 1.f); }
		else if (Back < ClipSeconds("Kennel", "Kennel_Home")) { Clip = "Kennel_Home"; Time = Back; }
		Put("Kennel", At, Clip, Time, &House);
		const FVector Where = BodyNow().InverseTransformPosition(At.GetLocation());
		if (Where.Y > 200.) Put("Kennel_BumperArms", At);
		// On the passenger's seat the bow would stick through the cage.
		if (FMath::Abs(Where.Y) < 60. && Where.Z < 150.) return;
		Put("Kennel_Bow", FTransform(FQuat::Identity, FVector::ZeroVector, FVector(FMath::Max(Eased(SinceEvolved() / 0.35f), 0.02f))) * Spot("Kennel", "Kennel_Turn", Clip, Time) * At, NAME_None, 0.f, &Bow);
	}
	/** One piece per metre, or longer ones if that would be too many. */
	void Chain(const FVector& From, const FVector& To, float Look, int32 Limit) const
	{
		const FVector Way = To - From;
		const float Long = float(Way.Size());
		if (Long < 5.f) return;
		const int32 N = FMath::Clamp(FMath::RoundToInt(Long / 100.f), 1, Limit);
		const FQuat Turn = Along(Way);
		for (int32 i = 0; i < N; ++i) Put("Chain_Meter", FTransform(Turn, From + Way * (float(i + 1) / N), FVector(Look, Long / N / 100.f, Look)));
	}

	// ---- he jumps out, nose first
	bool MoveLeap(int32 k)
	{
		FParcel& P = Parcels[k];
		const FSurfer* S = Who(P.Target);
		if (S) { P.At = S->Pos; P.DogYaw = YawAlong(S->Pos - P.DogFrom); }
		const float A = FMath::Min(P.T / Leap, 1.f);
		P.Dog = FMath::Lerp(P.DogFrom, P.At + Skyward(70) - Toward(P.DogYaw) * DogLong, (double)A);
		if (A < 1.f) return true;
		P.T = 0.f; P.DogFrom = P.Dog;
		if (S) Say("HarpoonBite", P.At);
		TakeAll(P);
		if (P.Guests.Num())
		{
			P.Step = Running;
			Say("gift_laps", P.At);
			return true;
		}
		// Nobody who fits into paper: he only bites.
		P.Step = Opened; P.bLetGo = true;
		if (S) Knock(P.W, P.At, P.W.Damage, 0);
		return true;
	}
	/** Everybody in the group stands still from now on, and gets the closest free seat. */
	void TakeAll(FParcel& P)
	{
		TArray<FSurfer*> List = Near(P.At, P.W.Radius * Tuned(GroupReach), P.W), Group;
		List.RemoveAll([this](const FSurfer* S) { return !Fits(*S); });
		const int32 Room = FMath::Clamp(FMath::RoundToInt(Tuned(Most)), 0, Seats);
		while (Group.Num() < Room && List.Num())
		{
			FSurfer* S = Choose(List, 400, [&](const FSurfer& O) { return -float(FVector::DistSquared(O.Pos, P.At)); });
			if (!S) break;
			List.RemoveSingleSwap(S);
			if (Grab(*S, LongestHold, ClipFor(*S, Scared, ESurferClip::HotFeet))) Group.Add(S);
		}
		if (Group.IsEmpty()) return;
		P.Since = Now();
		FVector Middle = FVector::ZeroVector;
		for (const FSurfer* S : Group) Middle += S->Pos;
		P.At = Middle * (1. / Group.Num());
		P.At.Z = Floor(FVector2f(P.At.X, P.At.Y), P.At.Z);
		P.Was = P.At;
		P.Size = Group.Num() <= 3 ? 0.8f : 1.f; // fewer than four, and you can look inside
		P.Yaw = YawAlong(CarAt() - P.At);
		P.Turn = OnSlope(P.At, P.Yaw);
		P.Rope = FMath::Max(P.W.Reach * Tuned(ChainLong), float(FVector::Dist2D(P.At, Home())));
		P.Start = YawAlong(P.Dog - P.At);
		// With empty seats, they still sit all around.
		static const int32 Order[Seats][Seats] = { { 1 }, { 1, 4 }, { 1, 3, 5 }, { 1, 2, 4, 5 }, { 1, 2, 3, 4, 5 }, { 1, 2, 3, 4, 5, 6 } };
		TArray<int32> Open;
		for (int32 i = 0; i < Group.Num(); ++i) Open.Add(Order[Group.Num() - 1][i]);
		for (const FSurfer* S : Group)
		{
			int32 Best = 0;
			for (int32 i = 1; i < Open.Num(); ++i) if (FVector::DistSquared(SeatAt(P, Open[i], "Bundle_Tie", 0.f), S->Pos) < FVector::DistSquared(SeatAt(P, Open[Best], "Bundle_Tie", 0.f), S->Pos)) Best = i;
			FGuest G;
			G.Id = S->Id; G.Seat = Open[Best]; G.From = S->Pos - P.At;
			Open.RemoveAt(Best);
			P.Wide = FMath::Max(P.Wide, float(G.From.Size2D()) + 50.f);
			P.Guests.Add(G);
		}
		P.Wide = FMath::Max(P.Wide, Narrow(P));
	}

	// ---- round and round
	float Narrow(const FParcel& P) const { return SeatOut * P.Size + 60.f; }
	float LapDone(const FParcel& P) const { return FMath::Min(P.T / FMath::Max(Tuned(LapSeconds), 0.1f), 1.f); }
	/** A place on his way around them. Each lap is a bit higher and closer. */
	FVector OnLap(const FParcel& P, float Done) const
	{
		const FVector Out = Toward(P.Start + 360.f * Tuned(Laps) * Done) * FMath::Lerp(P.Wide, Narrow(P), Eased(Done));
		const FVector A = P.At + Out;
		return FVector(A.X, A.Y, Floor(FVector2f(A.X, A.Y), P.At.Z) + DogHigh + 45.f * Done);
	}
	void MoveLaps(FParcel& P, float Dt)
	{
		Pull(P, Dt, false);
		const float Done = LapDone(P);
		P.Dog = OnLap(P, Done);
		P.DogYaw = P.Start + 360.f * Tuned(Laps) * Done + 90.f;
		const float In = Eased(Done);
		SeatAll(P, [&](FSurfer& S, const FGuest& G)
		{
			S.HoldClip = ClipFor(S, Scared, ESurferClip::HotFeet);
			S.Pos = FMath::Lerp(P.At + G.From, SeatAt(P, G.Seat, "Bundle_Tie", 0.f), (double)In);
			S.Pos.Z = Floor(S.Flat(), P.At.Z);
		});
		if (P.Guests.IsEmpty()) { P.Step = Opened; P.T = 0.f; P.bLetGo = true; P.DogFrom = P.Dog; return; }
		if (Done < 1.f) return;
		P.Step = Tied; P.T = 0.f; P.DogFrom = P.Dog;
		Say("gift_ties", P.At);
	}

	// ---- the parcel
	FTransform BundleNow(const FParcel& P) const { return FTransform(P.Turn, P.At, FVector(P.Size)); }
	FVector SeatAt(const FParcel& P, int32 Number, FName Clip, float Time) const
	{
		static const FName Names[Seats] = { "seat_1", "seat_2", "seat_3", "seat_4", "seat_5", "seat_6" };
		return BundleNow(P).TransformPosition(Spot("GiftBundle", Names[Number - 1], Clip, Time).GetLocation());
	}
	/** Puts all of them where they belong, and forgets whoever isn't held any more. They look outwards. */
	void SeatAll(FParcel& P, TFunctionRef<void(FSurfer&, const FGuest&)> Do) const
	{
		for (int32 i = 0; i < P.Guests.Num(); ++i)
		{
			FSurfer* S = Who(P.Guests[i].Id);
			if (!S || S->Mood != ESurferMood::Held) { P.Guests.RemoveAt(i--); continue; }
			Do(*S, P.Guests[i]);
			S->Vel = FVector::ZeroVector;
			S->Yaw = YawAlong(S->Pos - P.At);
		}
	}
	/** The chain pulls when it's too short. Reeling makes it shorter. */
	void Pull(FParcel& P, float Dt, bool bReel) const
	{
		const FVector From = Home();
		if (bReel)
		{
			// The second parcel stays behind the first one.
			float Shortest = Tuned(ChainShort) * 100.f * FMath::Max(Car()->GetSize(), 1.f);
			for (const FParcel& Other : Parcels) if (&Other != &P && Other.Step == Tied && (Other.Since < P.Since || (Other.Since == P.Since && Other.Target < P.Target))) Shortest += 450.f;
			P.Rope = FMath::Max(P.Rope - 1500.f * Dt, Shortest);
		}
		FVector To = P.At - From; To.Z = 0;
		const float Far = float(To.Size());
		if (Far > P.Rope) { P.At.X = From.X + To.X * P.Rope / Far; P.At.Y = From.Y + To.Y * P.Rope / Far; }
		else if (bReel) P.Rope = FMath::Min(P.Rope, FMath::Max(Far, Tuned(ChainShort) * 100.f));
		P.At.Z = Floor(FVector2f(P.At.X, P.At.Y), P.At.Z);
		P.Yaw += FMath::FindDeltaAngleDegrees(P.Yaw, YawAlong(From - P.At)) * FMath::Min(Dt * 8.f, 1.f);
		P.Turn = FQuat::Slerp(P.Turn, OnSlope(P.At, P.Yaw), FMath::Min(Dt * 10.f, 1.f));
	}
	/** Until when it's dragged, in seconds after the bow. Laps, paper, opening and falling have to fit into the time as well. */
	bool Enough(const FParcel& P) const { return P.T > BowPops + Tuned(DragSeconds) || Now() - P.Since > LongestHold - FlingsOut - Falling; }

	bool MoveTied(int32 k, float Dt)
	{
		FParcel& P = Parcels[k];
		Pull(P, Dt, P.T > BowPops);
		Hum("gift_drag_loop", P.At);
		const float Tying = ClipSeconds("GiftBundle", "Bundle_Tie");
		const FName Clip = P.T < Tying ? FName("Bundle_Tie") : FName("Bundle_Drag");
		const float Time = P.T < Tying ? P.T : FMath::Fmod(P.T - Tying, 1.f);
		SeatAll(P, [&](FSurfer& S, const FGuest& G)
		{
			const ESurferClip Want = ClipFor(S, InPaper, ESurferClip::Dragged);
			if (S.HoldClip != Want) { S.HoldClip = Want; S.ClipTime += 0.17f * G.Seat; }
			S.Pos = SeatAt(P, G.Seat, Clip, Time);
		});
		// His nose is on the parcel's side, and he pulls backwards.
		const FVector Knot = BundleNow(P).TransformPosition(Spot("GiftBundle", "Chain_Spot", Clip, Time).GetLocation());
		const FVector Way = (Home() - Knot).GetSafeNormal2D();
		P.DogFrom += P.At - P.Was;
		P.Dog = FMath::Lerp(P.DogFrom, Knot + Way * (DogLong * P.W.Look) + Skyward(DogHigh - 40.f), (double)Eased(P.T / 0.4f));
		P.DogYaw += FMath::FindDeltaAngleDegrees(P.DogYaw, YawAlong(-Way)) * FMath::Min(Dt * 14.f, 1.f);

		if (P.Guests.IsEmpty() || Enough(P))
		{
			P.Step = Opened; P.T = 0.f; P.DogFrom = P.Dog;
			P.bLetGo = P.Guests.IsEmpty();
			if (!P.bLetGo) Say("gift_opens", P.At);
			return true;
		}
		// Only a parcel that moves hits anybody.
		const float Fast = float(FVector::Dist2D(P.At, P.Was)) / FMath::Max(Dt, 0.001f);
		if (Fast < 300.f) return true;
		if (Dice().FRand() < Dt * 22.f) Fx().Puff(P.At + Skyward(10), 60.f, FLinearColor(0.8f, 0.6f, 0.4f), 0.5f, 0.6f);
		const FShot W = P.W;
		const FVector At = P.At, Dir = (P.At - P.Was).GetSafeNormal2D();
		TArray<int32> All;
		for (const FSurfer* S : Near(At, W.Radius, W))
		{
			const double* Until = P.Hits.Find(S->Id);
			if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || (Until && Now() < *Until)) continue;
			P.Hits.Add(S->Id, Now() + 0.7);
			All.Add(S->Id);
		}
		const float Hurts = W.Damage * Tuned(DragDamage);
		for (const int32 Id : All) if (FSurfer* S = Who(Id))
		{
			FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = Dir * FMath::Min(Fast * 0.6f, 1100.f) + (S->Pos - At).GetSafeNormal2D() * 400. + Skyward(650);
			Strike(*S, Hurts, W, Blow);
		}
		return true;
	}

	// ---- return to sea
	static constexpr float RunsHome = 0.45f;
	/** Until when he is on his way back, in seconds after the parcel began to open, or after the bite. */
	float GoesHome(const FParcel& P) const { return RunsHome + (P.Guests.Num() ? FlingsOut : 0.f); }

	bool MoveOpened(int32 k, float Dt)
	{
		FParcel& P = Parcels[k];
		const float Back = GoesHome(P), Late = Back - RunsHome;
		if (P.T < Late) { Pull(P, Dt, false); P.Dog += P.At - P.Was; P.DogFrom = P.Dog; }
		else if (P.T < Back)
		{
			// Whistled home
			const float A = (P.T - Late) / RunsHome;
			P.Dog = FMath::Lerp(P.DogFrom, Home(), (double)(A * A));
			P.DogYaw = YawAlong(Home() - P.DogFrom);
		}
		else if (P.T - Dt < Back) { HomeAt = Now(); Say("HarpoonHome", Home()); }

		if (!P.bLetGo)
		{
			// Those in the paper stay on their seats until it tears. P.Guests keeps its length here, because the paper is still shown.
			for (const FGuest& G : P.Guests) if (FSurfer* S = Who(G.Id); S && S->Mood == ESurferMood::Held)
			{
				S->Pos = SeatAt(P, G.Seat, "Bundle_Open", P.T); S->Yaw = YawAlong(S->Pos - P.At); S->Vel = FVector::ZeroVector;
			}
			if (P.T >= FlingsOut) { P.bLetGo = true; Fling(P); if (!Parcels.IsValidIndex(k)) return false; }
		}
		const FParcel& Q = Parcels[k];
		return Q.T < Back + 0.05f || (Q.Guests.Num() && Q.T < ClipSeconds("GiftBundle", "Bundle_Open"));
	}
	/** The paper flies up, and so does everybody. */
	void Fling(const FParcel& P)
	{
		// Copies, because a hit can end the round and clear everything.
		const FShot W = P.W;
		const FVector At = P.At;
		const TArray<FGuest> All = P.Guests;
		const float Hurts = W.Damage * Tuned(GuestDamage);
		Fx().Ring(At, W.Radius, Pinky, 0.4f);
		Fx().Burst(At + Skyward(120), 14, 1.f, Pinky, Sun, 0.15f);
		Shake(At, 0.35f);
		for (const FGuest& G : All)
		{
			FSurfer* S = Who(G.Id);
			if (!S || S->Mood != ESurferMood::Held) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(400.f, 650.f) + Skyward(Dice().FRandRange(700.f, 950.f));
			Release(*S, Blow.Kick);
			Wound(*S, Hurts, W, Blow);
			if (FSurfer* Same = Who(G.Id)) Same->AngryUntil = 0; // too dizzy to blame the car
		}
		Knock(W, At, W.Damage, 1);
	}
	/** Everybody around who isn't in a parcel. */
	void Knock(const FShot& Fired, const FVector& Where, float Hurts, int32 Flies) const
	{
		const FShot W = Fired;
		const FVector At = Where;
		for (FSurfer* S : Near(At, FMath::Max(W.Radius, 40.f), W))
		{
			if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly) continue;
			FBlow Blow; Blow.End = Flies ? ESurferClip::Blasted : ESurferClip::Swatted; Blow.Kick = (S->Pos - (Flies ? At : CarAt())).GetSafeNormal2D() * 500. + Skyward(650);
			Strike(*S, Hurts, W, Blow);
		}
	}

	/** He is merged away, or the car is: everybody gets out, and nobody is hurt. */
	void DropAll()
	{
		for (const FParcel& P : Parcels) if (!P.bLetGo) for (const FGuest& G : P.Guests)
			if (FSurfer* S = Who(G.Id); S && S->Mood == ESurferMood::Held) Release(*S, (S->Pos - P.At).GetSafeNormal2D() * 300. + Skyward(350));
		Parcels.Reset(); bTieNow = false;
	}
};

static TWeaponAct<TLateAct<FGiftWrapAct>> GiftWrap(TEXT("HarpoonChain+"), TEXT("Harpoons"));

static FTunePageMaker GiftWraps(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: how many in one parcel"), TEXT(""), TEXT("HarpoonChain"), FGiftWrapAct::Most, 1, 0, 6, 0);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: how big the group can be"), TEXT("of the radius"), TEXT("HarpoonChain"), FGiftWrapAct::GroupReach, 0.1, 0.3, 4, 1);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: laps around them"), TEXT(""), TEXT("HarpoonChain"), FGiftWrapAct::Laps, 1, 1, 4, 0);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: time for all laps"), TEXT("s"), TEXT("HarpoonChain"), FGiftWrapAct::LapSeconds, 0.1, 0.4, 3, 1);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: how long you drag it"), TEXT("s"), TEXT("HarpoonChain"), FGiftWrapAct::DragSeconds, 0.2, 0, 4, 1);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: how far behind the car"), TEXT("m"), TEXT("HarpoonChain"), FGiftWrapAct::ChainShort, 0.5, 4, 25, 1);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: the longest chain"), TEXT("of the reach"), TEXT("HarpoonChain"), FGiftWrapAct::ChainLong, 0.1, 0.5, 4, 1);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: damage in its way"), TEXT("of a bite"), TEXT("HarpoonChain"), FGiftWrapAct::DragDamage, 0.05, 0, 4, 2);
	FTricks::Line(P, TEXT("Harpoon chain, Gift Wrap: damage for whoever is in it"), TEXT("of a bite"), TEXT("HarpoonChain"), FGiftWrapAct::GuestDamage, 0.25, 0, 8, 2);
	P.Action(TEXT("Harpoon chain, Gift Wrap: tie up the nearest group"), [] { FGiftWrapAct::bTieNow = true; });
}, FTricks::Shown);
