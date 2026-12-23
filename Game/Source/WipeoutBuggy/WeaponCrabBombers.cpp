#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponSendBack.h"

/**
 * Crab bombers: seagull swarm and crab crew. Gulls with a crab in the cockpit drop mechanics on every crowd. Where one lands, everybody leaves as a racing car, and the gulls bring the XP home.
 * Round effect, pit stop for the big ones: every crab that hits a boss bolts something onto him. With four giant wheels and a wing he races back along his road, straight through his own surfers.
 */
class FCrabBombersAct : public FSendBackAct
{
	/** A gull on its way over one or two crowds and then over the car. Drops are the seconds at which it is above each of them. */
	struct FPlane { FVector Way[4] = {}; float When[4] = {}, T = 0, Yaw = 0; int32 Marks = 1; float DropAt = -10; bool bSnack = false, bTips = false, bTold = false; FVector At = FVector::ZeroVector; FPropMemo Memo, Bucket, Load; };
	/** A crab in the air. T is below 0 while it still hangs below its gull. */
	struct FBomb { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0; float T = 0, Yaw = 0; bool bSeen = true; FPropMemo Memo; };
	struct FStop { FVector At = FVector::ZeroVector; float T = 0, Yaw = 0, Size = 1; FPropMemo Memo; };
	/** Where the parts sit on each boss, in metres: to the side, to the front and up. From the table in the art's README. The wheels stand on the ground. */
	struct FFit { const TCHAR* Boss; float Wheels; FVector2f Front, Rear; float Wing; FVector WingAt; };
	/** What a boss has on him already. T is the seconds since GO, below 0 while he isn't driving. */
	struct FPit { int32 Boss = 0, Parts = 0, Runs = 0; double Next = 0, Bolted[5] = {}; float T = -1; FWayBack Back; TArray<int32> Met; FTransform At; const FFit* Fit = nullptr; FPropMemo Memos[5]; };
	/** A wheel or the wing after it has come off. */
	struct FLoose { FName Piece; FTransform At; FVector Vel = FVector::ZeroVector, Axis = FVector::ForwardVector; float T = 0, Spin = 0, Rest = 0; FPropMemo Memo; };

	TArray<FPlane> Planes;
	TArray<FBomb> Bombs;
	TArray<FStop> Stops;
	TArray<FPit> Pits;
	TArray<FLoose> Loose;
	int32 Tips = 0;

	/** More of them still drop, but nobody sees them. */
	static constexpr int32 MostPlanes = 7, PerVolley = 3, MostBombs = 9, MostStops = 9, MostKarts = 10;
	/** From the art: the feet open 7 frames into the drop, the board says GO 31 frames after the landing, and the beak snaps shut after 15 of 48. */
	static constexpr float FeetOpen = 7 / 30.f, SaysGo = 31 / 30.f;
	static constexpr float High = 950.f, Falls = 0.55f, Before = 1800.f, Speed = 2000.f, MadeFor = 350.f, SnackChance = 0.12f, GullSize = 0.85f;
	/** From the middle of a gull down to the feet of its passenger: 1.61 m to the hook, and 2.4 m of crab. */
	static constexpr float Hook = 240.f, Hangs = (161.f + Hook) * GullSize;
	/** How fast a boss drives home, in metres a second, and how far in front of him the tyres smoke, in cm. */
	static constexpr float RaceSpeed = 30.f, Smokes = 270.f;
	/** The wheels in the art, in cm, and how long a part jumps around after it has come off. */
	static constexpr float FrontRadius = 150.f, RearRadius = 170.f, LooseFor = 2.2f, PopsIn = 0.25f;
	static FName BossPart(int32 i)
	{
		static const FName Names[] = { "BossKart_Wheel_FL", "BossKart_Wheel_FR", "BossKart_Wheel_RL", "BossKart_Wheel_RR", "BossKart_Wing" };
		return Names[i];
	}

public:
	virtual TArray<FName> Pieces() const override { return { "CrabBomber", "CrabBomber_Tips", "CrabBomb", "KartKit", "Kart_TowerBreaker", "Kart_CarHunter", "Kart_KiteSurfer", "Kart_SmallSurfer", "Kart_CrowdCarrier",
		BossPart(0), BossPart(1), BossPart(2), BossPart(3), BossPart(4) }; }
	virtual FPartClips Part() const override { return { TEXT("Tower_Idle"), TEXT("Tower_Launch"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Planes.Reset(); Bombs.Reset(); Stops.Reset(); Pits.Reset(); Loose.Reset(); Tips = 0; }

	virtual bool Fire(const FShot& W) override
	{
		TArray<int32> Ids; TArray<FVector> Taken;
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FSurfer* S = Choose(List, i ? 8 : 14, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const FVector& P : Taken) if (FVector::Dist2D(P, O.Pos) < W.Radius * 1.4f) Heads *= 0.15f;
				// Every second crab comes from the same gull as the one before, so it shouldn't be far away.
				if (i % 2) Heads /= 1.f + float(FVector::Dist2D(Taken.Last(), O.Pos)) / 1500.f;
				return Heads;
			});
			if (!S) break;
			Ids.Add(S->Id); Taken.Add(S->Pos);
		}
		if (Ids.IsEmpty()) return false;
		for (int32 i = 0; i < Ids.Num(); i += 2) Launch(W, Ids[i], Ids.IsValidIndex(i + 1) ? Ids[i + 1] : 0, i / 2);
		Say("bomber_launch", CarAt());
		if (Dice().FRand() < 0.08f) Say("bomber_tower", CarAt());
		return true;
	}

	/** The gulls bring the star home, like those of the seagull swarm. */
	virtual void Beaten(const FSurfer& S, bool bMine) override
	{
		if (!bMine) return;
		// The round only lets others look at the stars. Nobody is going through the list right now, the last one was just added.
		TArray<FXpDrop>& Stars = const_cast<TArray<FXpDrop>&>(Round().Stars());
		if (Stars.IsEmpty() || Stars.Last().Fly >= 0.f || Stars.Last().Age > 0.f || FVector::DistSquared(Stars.Last().At, S.Pos) > 1.) return;
		Stars.Last().Fly = 0.f; Stars.Last().FlyFrom = Stars.Last().At;
		++Tips;
	}

	virtual void Move(float Dt) override
	{
		MovePlanes(Dt);
		for (FStop& P : Stops) P.T += Dt;
		Stops.RemoveAll([this](const FStop& P) { return P.T >= ClipSeconds("CrabBomb", "Bomb_Land"); });
		MoveLoose(Dt);
		if (!MoveBombs(Dt)) return;
		if (AskedFor()) GoNow();
		MovePits(Dt);
	}

	virtual void Draw() override
	{
		for (FPlane& P : Planes) DrawPlane(P);
		for (FBomb& B : Bombs)
		{
			if (B.T < 0.f || !B.bSeen) continue;
			const float U = FMath::Min(B.T / Falls, 1.f), Size = B.W.Radius / MadeFor;
			Put("CrabBomb", FTransform(FPropArt::Facing(B.Yaw), FMath::Lerp(B.From, FVector(B.To.X, B.To.Y, FMath::Lerp(B.From.Z, B.To.Z, double(U))), double(U)), FVector(Size)), "Bomb_Fall", B.T, &B.Memo);
		}
		for (FStop& P : Stops) Put("CrabBomb", FTransform(OnSlope(P.At, P.Yaw), P.At, FVector(P.Size)), "Bomb_Land", P.T, &P.Memo);
		for (FPit& P : Pits) DrawPit(P);
		for (FLoose& L : Loose)
		{
			FTransform At = L.At;
			At.SetScale3D(At.GetScale3D() * double(FMath::Clamp((LooseFor - L.T) * 4.f, 0.03f, 1.f)));
			Put(L.Piece, At, NAME_None, 0.f, &L.Memo);
		}
		// Everybody has a kart that fits: the crowd's, or one for the enemy's own bones, such as Kart_TowerBreaker.
		Wear("KartKit", WeaponClips::Kart<ESurferClip>(), "Surfer_Kart", MostKarts, TEXT("Kart_"), "Kart");
		Wear("KartKit", WeaponClips::PitStop<ESurferClip>(), "Surfer_PitStop", MostKarts / 2, TEXT("Kart_"), "KartPitStop");
	}

private:
	static ESurferClip Racing() { constexpr ESurferClip C = WeaponClips::Kart<ESurferClip>(); return C == ESurferClip::Num ? ESurferClip::Dropped : C; }
	static ESurferClip OnJack() { constexpr ESurferClip C = WeaponClips::PitStop<ESurferClip>(); return C == ESurferClip::Num ? ESurferClip::HotFeet : C; }

	// ---- the air force

	/** One gull with one or two crabs. It comes from far away towards the car, so that you see its face. */
	void Launch(const FShot& W, int32 First, int32 Second, int32 InVolley)
	{
		const FSurfer* A = Who(First);
		const FSurfer* B = Second ? Who(Second) : nullptr;
		if (!A) return;
		const FVector C = CarAt();
		// The one that is farther from the car comes first.
		if (B && FVector::Dist2D(B->Pos, C) > FVector::Dist2D(A->Pos, C)) Swap(A, B);
		const FVector Home = (C - A->Pos).GetSafeNormal2D();
		const float T1 = 0.35f + 0.12f * InVolley + Before / Speed * 0.5f;
		const float T2 = T1 + (B ? FMath::Clamp(float(FVector::Dist2D(A->Pos, B->Pos)) / Speed, 0.3f, 0.9f) : 0.f);
		FPlane P;
		P.Marks = B ? 2 : 1;
		P.When[0] = 0.f; P.When[1] = T1; P.When[2] = T2;
		P.Way[1] = Lead(*A, T1 + Falls) + Skyward(High);
		P.Way[2] = B ? Lead(*B, T2 + Falls) + Skyward(High) : P.Way[1];
		P.Way[0] = P.Way[1] - Home.RotateAngleAxis(Dice().FRandRange(-25.f, 25.f), FVector::UpVector) * Before * 0.5 + Skyward(350);
		// Then home over the car with the tips, and off to the next fry.
		P.Way[3] = C + Ahead() * 700. + FVector(-Home.Y, Home.X, 0) * (InVolley % 2 ? 450. : -450.) + Skyward(High + 150.f);
		P.When[3] = T2 + FMath::Clamp(float(FVector::Dist2D(P.Way[2], P.Way[3])) / Speed, 0.6f, 2.4f);
		P.At = P.Way[0]; P.Yaw = YawAlong(P.Way[1] - P.Way[0]);
		P.bTips = Tips > 0; P.bSnack = Dice().FRand() < SnackChance;
		if (P.bTips) Tips = 0;
		int32 Falling = 0;
		for (const FBomb& X : Bombs) Falling += X.bSeen;
		for (int32 i = 1; i <= P.Marks; ++i)
		{
			FBomb X;
			X.W = W; X.Target = i == 1 ? A->Id : B->Id; X.T = -P.When[i]; X.From = P.Way[i] - Skyward(Hangs); X.To = P.Way[i] - Skyward(High); X.bSeen = Falling++ < MostBombs;
			Bombs.Add(MoveTemp(X));
		}
		if (InVolley < PerVolley && Planes.Num() < MostPlanes) Planes.Add(MoveTemp(P));
	}

	void MovePlanes(float Dt)
	{
		for (FPlane& P : Planes)
		{
			P.T += Dt;
			const FVector Was = P.At;
			int32 i = 0;
			while (i < 3 && P.T >= P.When[i + 1]) ++i;
			if (i < 3)
			{
				const float U = (P.T - P.When[i]) / FMath::Max(P.When[i + 1] - P.When[i], 0.01f);
				// A little behind the straight line, which rounds off the corners.
				P.At = FMath::VInterpTo(P.At, FMath::Lerp(P.Way[i], P.Way[i + 1], double(U)), Dt, 14.f);
			}
			else P.At += (Toward(P.Yaw) * double(Speed) + Skyward(500)) * Dt;
			const FVector Going = P.At - Was;
			if (Going.SizeSquared2D() > 1.) P.Yaw += FMath::FindDeltaAngleDegrees(P.Yaw, YawAlong(Going)) * FMath::Min(Dt * 6.f, 1.f);
			for (int32 k = 1; k <= P.Marks; ++k)
				if (P.T >= P.When[k] - FeetOpen && P.T - Dt < P.When[k] - FeetOpen) { P.DropAt = P.T; Say("bomber_drop", P.At); }
			if (P.T >= P.When[3] && !P.bTold)
			{
				P.bTold = true;
				if (P.bSnack) Say("bomber_snack", P.At); else if (P.bTips) Say("bomber_tips", P.At);
			}
			Hum("bomber_fly_loop", P.At);
		}
		Planes.RemoveAll([this](const FPlane& P) { return P.T >= P.When[3] + (P.bSnack ? ClipSeconds("CrabBomber", "Bomber_Snack") : 1.f); });
	}

	void DrawPlane(FPlane& P)
	{
		const float After3 = P.T - P.When[3], Since = P.T - P.DropAt;
		FName Clip = "Bomber_Fly"; float Time = Clock() + P.When[1];
		if (After3 > 0.f && P.bSnack) { Clip = "Bomber_Snack"; Time = After3; }
		else if (Since < ClipSeconds("CrabBomber", "Bomber_Drop")) { Clip = "Bomber_Drop"; Time = Since; }
		// Out of nothing at the start, and into nothing at the end. The snack ends by itself.
		const float Grow = FMath::Clamp(FMath::Min(P.T * 4.f, After3 > 0.f && !P.bSnack ? (1.f - After3) * 3.f : 1.f), 0.03f, 1.f);
		const FTransform At(FPropArt::Facing(P.Yaw), P.At, FVector(GullSize * Grow));
		Put("CrabBomber", At, Clip, Time, &P.Memo);
		if (P.bTips) Put("CrabBomber_Tips", At, Clip, Time, &P.Bucket);
		// The next passenger, as long as there is one.
		if (P.T < P.When[P.Marks] && (P.T < P.When[1] || P.T > P.When[1] + 0.12f))
			Put("CrabBomb", FTransform(FPropArt::Facing(P.Yaw), At.TransformPosition(Spot("CrabBomber", "load", Clip, Time).GetLocation() - FVector(0, 0, Hook)), FVector(GullSize * Grow)), "Bomb_Hang", Clock(), &P.Load);
	}

	/** False if a hit ended the round. */
	bool MoveBombs(float Dt)
	{
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		for (int32 k = 0; k < Bombs.Num(); ++k)
		{
			FBomb& B = Bombs[k];
			B.T += Dt;
			B.Yaw = YawAlong(Eye - B.To);
			if (const FSurfer* S = Who(B.Target); S && B.T < Falls * 0.6f) B.To = FMath::VInterpTo(B.To, Lead(*S, Falls - B.T), Dt, 7.f);
			if (B.T < Falls) continue;
			const FBomb Down = B;
			Bombs.RemoveAt(k--);
			if (!Lands(Down)) return false;
		}
		return true;
	}

	/** A pit stop: whoever is beaten leaves as a racing car, the others wait on the jack until the board says GO. */
	bool Lands(const FBomb& B)
	{
		const FVector At = OnFloor(FVector2f(B.To.X, B.To.Y), B.To.Z);
		if (B.bSeen && Stops.Num() < MostStops) { FStop P; P.At = At; P.Yaw = B.Yaw; P.Size = B.W.Radius / MadeFor; Stops.Add(MoveTemp(P)); }
		Say("bomber_land", At);
		Fx().Ring(At, B.W.Radius, Fiery, 0.3f);
		Fx().Burst(At + Skyward(60), 7, 0.9f, Sun, Froth, 0.8f);
		const int32 Serial = Round().Serial;
		const double T = Now();
		TArray<int32> Hit;
		for (const FSurfer* S : Near(At, B.W.Radius, B.W)) Hit.Add(S->Id);
		int32 Gone = 0;
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			if (S->Info->bBoss) BoltOn(*S);
			FBlow Blow; Blow.End = Racing();
			Blow.Kick = (S->Pos - At).GetSafeNormal2D().RotateAngleAxis(Dice().FRandRange(-30.f, 30.f), FVector::UpVector) * Dice().FRandRange(650.f, 900.f) + Skyward(220);
			const FVector Where = S->Pos;
			Strike(*S, B.W.Damage, B.W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return false;
			S = Who(Id);
			if (S && !S->bDead) { if (T < S->StopUntil && !S->Info->bBoss && !Crowd().InAir(*S)) S->StopClip = OnJack(); }
			else if (Gone++ < 2) Say("bomber_kart", Where);
		}
		return true;
	}

	// ---- the round effect: pit stop for the big ones

	FPit& PitOf(int32 Boss)
	{
		if (FPit* P = Pits.FindByPredicate([Boss](const FPit& X) { return X.Boss == Boss; })) return *P;
		FPit& P = Pits.AddDefaulted_GetRef();
		P.Boss = Boss;
		return P;
	}

	/** One more part, at most one every so many seconds. The last one starts him. */
	void BoltOn(FSurfer& S)
	{
		if (!EffectOn() || !CanSendBack(S)) return;
		FPit& P = PitOf(S.Id);
		const double T = Now();
		const int32 Most = FMath::Clamp(FMath::RoundToInt(Effect(TEXT("Parts"))), 1, 5);
		if (P.T >= 0.f || T < P.Next || P.Runs >= FMath::RoundToInt(Effect(TEXT("Runs")))) return;
		P.Next = T + Effect(TEXT("PartEvery"));
		P.Bolted[P.Parts++] = T;
		FSoundStep::Now.Add("pitstop_part", P.Parts);
		Say("pitstop_part", S.Pos);
		Fx().Burst(S.Pos + Skyward(120), 8, 1.1f, Sun, Fiery, 1.5f);
		if (P.Parts >= Most) Go(P, S);
	}

	void Go(FPit& P, FSurfer& S)
	{
		P.T = 0.f; ++P.Runs; P.Met.Reset();
		P.Back.Id = S.Id; P.Back.Left = Effect(TEXT("BackMetres")); P.Back.Speed = RaceSpeed;
		TurnAround(S);
		// His feet stand still in the wheels.
		S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f; S.Clip = ESurferClip::Idle; S.ClipTime = 0.f;
		Say("pitstop_go", S.Pos);
		Fx().Confetti(S.Pos + Skyward(300), 24);
		Shake(S.Pos, 0.5f);
	}

	/** For the F1 button: every boss gets all his parts at once. */
	void GoNow()
	{
		for (FSurfer& S : Crowd().Surfers)
		{
			if (!CanSendBack(S)) continue;
			FPit& P = PitOf(S.Id);
			if (P.T >= 0.f) continue;
			for (double& B : P.Bolted) B = Now();
			P.Parts = 5;
			Go(P, S);
		}
	}

	void MovePits(float Dt)
	{
		for (int32 k = 0; k < Pits.Num(); ++k)
		{
			const FSurfer* S = Who(Pits[k].Boss);
			if (!S || S->bDead) { ComeOff(Pits[k]); Pits.RemoveAt(k--); continue; }
			Pits[k].At = Under(*S); Pits[k].Fit = &FitOf(*S);
			if (Pits[k].T < 0.f) continue;
			FPit& P = Pits[k];
			P.T += Dt;
			Hum("pitstop_loop", S->Pos);
			const bool bDrives = GoBack(P.Back, Dt);
			if (FMath::FRand() < Dt * 40.f) Fx().Puff(S->Pos + Toward(S->Yaw) * double(Smokes) + Skyward(40), 70.f, FMath::RandBool() ? Fiery : Dirt, 0.6f, 0.8f, 0.6f);
			if (!RunsOver(k)) return;
			if (bDrives || !Pits.IsValidIndex(k)) continue;
			if (!Halts(k)) return;
		}
	}

	/** Whoever stands in his way loses a share of their health, once per run. False if that ended the round. */
	bool RunsOver(int32 k)
	{
		const FSurfer* Boss = Who(Pits[k].Boss);
		if (!Boss) return true;
		const FVector At = Boss->Pos, Side = Aside(Toward(Boss->Yaw));
		const float Wide = Far(TEXT("WayMetres")), Share = Effect(TEXT("WayShare"));
		const int32 Serial = Round().Serial;
		TArray<int32> Hit;
		for (const FSurfer* S : Near(At, Wide, Shot())) if (!S->Info->bBoss && S->Mood != ESurferMood::Held && !Pits[k].Met.Contains(S->Id)) Hit.Add(S->Id);
		for (const int32 Id : Hit)
		{
			FSurfer* S = Who(Id);
			if (!S) continue;
			Pits[k].Met.Add(Id);
			const FVector Off = Side * (FVector::DotProduct(S->Pos - At, Side) < 0. ? -700. : 700.) + Skyward(Dice().FRandRange(380.f, 650.f));
			if (Dice().FRand() < 0.35f) Say("bomber_kart", S->Pos);
			Fx().Burst(S->Pos + Skyward(80), 4, 0.8f, Sun, Froth, 0.5f);
			S->Kick = Off; S->EndClip = Racing();
			Crowd().Hurt(*S, S->MaxHealth * Share, { INDEX_NONE, Weapon });
			if (Round().Serial != Serial || Round().IsOver()) return false;
			S = Who(Id);
			if (!S) continue;
			S->Kick = FVector::ZeroVector; S->EndClip = ESurferClip::Num;
			if (!S->bDead && !Crowd().InAir(*S)) Crowd().KnockDown(*S, Off * 0.8);
		}
		return true;
	}

	/** The wheels come off. He is dizzy, and it takes a while until a part sticks again. */
	bool Halts(int32 k)
	{
		const int32 Serial = Round().Serial;
		const float Dizzy = Effect(TEXT("DizzySeconds"));
		FPit& P = Pits[k];
		ComeOff(P);
		P.T = -1.f; P.Parts = 0; P.Next = Now() + Dizzy + Effect(TEXT("RestSeconds"));
		FSurfer* S = Who(P.Boss);
		if (!S) return true;
		Say("pitstop_stops", S->Pos);
		Fx().Burst(S->Pos + Skyward(60), 18, 1.7f, Fiery, Sun, 1.f);
		Fx().Foam(S->Pos + Skyward(30), 1.4f);
		Shake(S->Pos, 0.4f);
		Crowd().Stop(*S, Dizzy, false, INDEX_NONE, true); // his long rest is the round effect's own
		Crowd().Hurt(*S, S->MaxHealth * Effect(TEXT("BossShare")), { INDEX_NONE, Weapon });
		return Round().Serial == Serial && !Round().IsOver();
	}

	static FVector Aside(const FVector& Dir) { return FVector(-Dir.Y, Dir.X, 0); }

	/** Where his feet are. In the air he takes the parts with him. */
	FTransform Under(const FSurfer& S) const { return FTransform(Crowd().InAir(S) ? FPropArt::Facing(S.Yaw) : OnSlope(S.Pos, S.Yaw), S.Pos, FVector(FMath::Max(S.Size, 0.5f))); }

	static const FFit& FitOf(const FSurfer& S)
	{
		static const FFit Fits[] = {
			{ TEXT("SurfVan"), 1.f, { 3.f, 3.43f }, { 3.f, -3.43f }, 1.f, { 0, -4.6, 7.4 } },
			{ TEXT("BoardGiant"), 0.8f, { 3.45f, 1.95f }, { 3.45f, -1.f }, 1.35f, { 0, -2.5, 7.3 } },
			{ TEXT("SharkRider"), 0.85f, { 2.9f, 2.6f }, { 2.7f, -2.6f }, 1.f, { 0, -3., 4.2 } },
			{ TEXT("KiteCaptain"), 0.45f, { 1.f, 0.85f }, { 1.f, -0.85f }, 0.5f, { 0, -0.75, 2.5 } },
			{ TEXT("SurferKing"), 1.9f, { 8.9f, 3.6f }, { 8.9f, -4.2f }, 1.9f, { 0, -4.6, 10.6 } } };
		// As long as a boss has no model, a big surfer stands in.
		static const FFit OnSurfer = { TEXT(""), 0.3f, { 0.65f, 0.6f }, { 0.65f, -0.6f }, 0.25f, { 0, -0.3, 1.2 } };
		if (S.Kind) for (const FFit& F : Fits) if (S.Info->Name == F.Boss) return F;
		return S.Kind ? Fits[0] : OnSurfer;
	}

	/** The place of one part on him. Turned is how far the wheels have rolled, in cm. */
	static FTransform PartOn(const FFit& F, int32 i, const FTransform& At, float Turned)
	{
		if (i == 4) return FTransform(FQuat::Identity, F.WingAt * 100., FVector(F.Wing)) * At;
		const FVector2f& W = i < 2 ? F.Front : F.Rear;
		const float R = (i < 2 ? FrontRadius : RearRadius) * F.Wheels;
		return FTransform(FQuat(FVector::ForwardVector, FMath::Fmod(Turned / (R * float(At.GetScale3D().X)), 2.f * PI)), FVector((i % 2 ? -W.X : W.X) * 100.f, W.Y * 100.f, R), FVector(F.Wheels)) * At;
	}

	/** Each part jumps on: from nothing to a little too big, and back. */
	void DrawPit(FPit& P)
	{
		const FSurfer* S = P.Parts > 0 ? Who(P.Boss) : nullptr;
		if (!S) return;
		const FFit& F = FitOf(*S);
		const FTransform At = Under(*S);
		for (int32 i = 0; i < P.Parts; ++i)
		{
			const float U = FMath::Clamp(float(Now() - P.Bolted[i]) / PopsIn, 0.03f, 1.f);
			FTransform X = PartOn(F, i, At, FMath::Max(P.T, 0.f) * RaceSpeed * 100.f);
			X.SetScale3D(X.GetScale3D() * double(U < 0.6f ? U * 2.f : FMath::Lerp(1.2f, 1.f, (U - 0.6f) / 0.4f)));
			Put(BossPart(i), X, NAME_None, 0.f, &P.Memos[i]);
		}
	}

	/** All his parts jump off, each to its own side. */
	void ComeOff(const FPit& P)
	{
		if (!P.Fit) return;
		for (int32 i = 0; i < P.Parts; ++i)
		{
			FLoose L;
			L.Piece = BossPart(i); L.At = PartOn(*P.Fit, i, P.At, 0.f);
			const FVector Out = (L.At.GetLocation() - P.At.GetLocation()).GetSafeNormal2D();
			L.Vel = Out * Dice().FRandRange(500.f, 900.f) + Skyward(Dice().FRandRange(700.f, 1100.f));
			L.Axis = Out.IsNearlyZero() ? FVector::RightVector : FVector(-Out.Y, Out.X, 0); L.Spin = Dice().FRandRange(4.f, 9.f);
			L.Rest = i == 4 ? 60.f : float(L.At.GetScale3D().X) * (i < 2 ? FrontRadius : RearRadius);
			Loose.Add(MoveTemp(L));
		}
	}

	void MoveLoose(float Dt)
	{
		for (FLoose& L : Loose)
		{
			L.T += Dt; L.Vel.Z -= 1900.f * Dt;
			FVector To = L.At.GetLocation() + L.Vel * Dt;
			const float Ground = Floor(FVector2f(To.X, To.Y), To.Z) + L.Rest;
			if (To.Z < Ground && L.Vel.Z < 0.) { To.Z = Ground; L.Vel.Z *= -0.45; L.Vel.X *= 0.8; L.Vel.Y *= 0.8; L.Spin *= 0.7f; }
			L.At.SetLocation(To);
			L.At.SetRotation(FQuat(L.Axis, L.Spin * Dt) * L.At.GetRotation());
		}
		Loose.RemoveAll([](const FLoose& L) { return L.T >= LooseFor; });
	}
};

static TWeaponAct<FCrabBombersAct> CrabBombers(TEXT("CrabBombers"), TEXT("Crab bombers"));
static FMergeEffect PitStop(TEXT("CrabBombers"), TEXT("five parts make a boss a racing car, and he drives home"));
