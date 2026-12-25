// Tank Topps, the seahorse with the shirt cannon. Whoever wears one of his shirts fights for you until it shrinks. Follows docs/new-towers.md. His model is in art/shirt-tower.
#include "ToppsAct.h"
#include "Algo/Find.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Turquoise(0.02f, 0.55f, 0.55f), Orange(1.f, 0.3f, 0.02f);

	/** Seconds of his moves: when the shirt leaves the snout in "Fire", how long that takes, and when he has signed and raises his fist. */
	constexpr float Leaves = 0.5f, FireSeconds = 1.1f, Signs = 1.85f;
	/** And of theirs: the shirt is over the head, it's on, and he has admired it. A kite surfer can't see a thing with it, so he crashes first. */
	constexpr float ShirtShows = 11.f / 30.f, PutsOn = 0.8f, Admires = 1.2f, KiteCrash = 2.1f;
	/** What the F1 menu can play. */
	const FName MenuMoves[] = { "Fire", "Goal", "Wave", "Sign", "KnockedOut", "Revive", "Idle" };
	/** What each of them sounds like. The cannon is only heard when a shirt leaves it. */
	const FName MoveSounds[] = { NAME_None, "ToppsGoal", "ToppsMatch", "ToppsSign", "ToppsOut", "ToppsBack", "ToppsVoice" };
	/** Shirts fly in a bow this high, and the snout hangs down so many degrees by itself. */
	constexpr float Arch = 260.f, Hangs = 10.f;

	/** Where a boss has his neck, seen from the place for a hat on his head: in cm in the model's axes, how wide it is next to the shirt, and how far it tips forward. Measured on the models. The van has no neck, so it goes on the roof. */
	struct FNeck { FName Boss; FVector Below; float Size, Tip; };
	const FNeck Necks[] = {
		{ "BoardGiant", FVector(0, -5, -340), 1.75f, 0.f }, { "SurferKing", FVector(0, -25, -430), 1.75f, 0.f }, { "KiteCaptain", FVector(0, 5, -185), 0.7f, 0.f },
		{ "SharkRider", FVector(0, -230, -245), 2.7f, 80.f }, { "SurfVan", FVector(0, 0, -60), 2.f, 90.f } };

	/** How fast the team runs in cm a second, how often it hits, and how far they look for somebody. */
	constexpr float Runs = 600.f, HitsEvery = 0.5f, Sees = 2500.f;
	/** From here they can hit somebody, and a step or a drop higher than this turns them around. */
	constexpr float Arm = 300.f, Climbs = 140.f;
	/** With the trophies a shirt lasts so long at most. */
	constexpr float Longest = 25.f;
	/** Dizzy after the shirt, and how far a hand-me-down reaches. */
	constexpr float DizzySeconds = 1.5f, HandReach = 1000.f;
	/** Home Game needs so many people, and a boss hits everybody this close to him. */
	constexpr int32 MatchCrowd = 10;
	constexpr float BossReach = 900.f, ThrowSeconds = 0.9f;

	struct FMate { int32 Id = 0, Foe = INDEX_NONE; double On = 0, Until = 0, Look = 0, Hit = 0; float Power = 0.f, Swing = 0.f; bool bCaptain = false, bSecond = false, bAsked = false; double Dressed = 0, Proud = 0; };
	/** The shrunk shirt, once he's no longer dizzy and pulls it off his head. Until then Time is below 0. */
	struct FPopped { int32 Id = 0; FVector At = FVector::ZeroVector, Speed = FVector::ZeroVector; float Time = 0.f; FPropMemo Memo; };
	/** A shirt that is still in the snout. */
	struct FShot { int32 Id = 0, Pipe = 0; float Wait = 0.f; };

	/** Nobody wears a second shirt in the same round. */
	TSet<int32>& Worn(const ARoundGame& R)
	{
		static TSet<int32> Ids;
		static int32 Serial = -1;
		static TWeakObjectPtr<const ARoundGame> Of;
		if (Serial != R.Serial || Of.Get() != &R) { Ids.Reset(); Serial = R.Serial; Of = &R; }
		return Ids;
	}
}

class FToppsAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void End() override
	{
		Unload();
		// Without him there's no team. They go home as they are.
		while (Team.Num()) { FSurfer* S = Leave(Team.Num() - 1); if (S) C->LetGo(*S, FVector(0, 0, 200)); }
		FShoreAct::End();
	}

	virtual void TiersChanged() override
	{
		T.SetBlock(340.f); // the counter. High up he is wider, and cars fit below that
		Girth = 480.f;
		Loop("Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		for (const FName M : MenuMoves) StopMove(M);
		// He gets up from where he lies, so nothing fades in.
		if (bOut) Play("KnockedOut"); else Play("Revive", 1.f, 0.f);
		R.Noise(bOut ? "ToppsOut" : "ToppsBack", T.GetActorLocation());
		if (!bOut) return;
		Unload();
		SignId = INDEX_NONE;
		Final(false);
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		Team.RemoveAll([this](const FMate& M) { return !Find(M.Id); });
		if (TSet<int32>& Used = Worn(R); Used.Num() > 512) for (auto It = Used.CreateIterator(); It; ++It) if (!C->Find(*It, true)) It.RemoveCurrent();
		// The whistle blows when nobody is left to play against. With several left, let them shrink one at a time so the rest can finish them instead of releasing the whole squad into the tank at once.
		if (Team.Num() && !Flying && !R.QueueLeft() && C->Alive() <= Everybody() && !Team.ContainsByPredicate([](const FMate& M) { return M.bAsked; }))
		{
			if (Team.Num() > 1) Shrink(0, false); else Final(true);
		}
		Drill(Dt);
		Load(Dt);

		// ---- from the F1 menu
		if (Wants("Move"))
		{
			const int32 I = FMath::Clamp(FTopps::Move, 0, int32(UE_ARRAY_COUNT(MenuMoves)) - 1);
			StopMove("KnockedOut"); Play(MenuMoves[I]);
			if (!MoveSounds[I].IsNone()) R.Noise(MoveSounds[I], T.GetActorLocation());
		}
		if (Wants("Shrink")) Final(false);
		if (Wants("Captain") && Team.Num() && !Team[0].bCaptain) { Team[0].bCaptain = true; Team[0].Power *= T.Stat("CaptainHit", 3.f); }
		if (Wants("SignNow") && C->Boss() && SignId == INDEX_NONE) Sign(C->Boss()->Id);
		if (Wants("Dress"))
		{
			// The one who was dropped in last.
			FSurfer* Newest = nullptr;
			for (FSurfer& S : C->Surfers) if (S.Info->Name == FTopps::Wearer && !S.bDead && !S.bOurs && (!Newest || S.Id > Newest->Id)) Newest = &S;
			if (Newest) Wear(*Newest, false, true);
		}

		const bool bNow = Wants("Moment");
		// ---- Home Game
		if (T.Stat("HomeEvery") > 0.f)
		{
			TArray<FSurfer*> Crowd = C->Gather(Here(), Reach());
			if (Crowd.Num() > (bNow ? 0 : MatchCrowd) && (bNow || Due("match", T.Stat("HomeEvery"))))
			{
				Play("Wave"); R.Noise("ToppsMatch", T.GetActorLocation(), 1.4f);
				R.Fx()->Ring(T.GetActorLocation(), Reach(), Turquoise, 0.8f);
				for (FSurfer* S : Crowd)
				{
					if (!C->CanStop(*S)) continue;
					C->Stop(*S, T.Stat("HomeStop"), false, T.Index);
					if (!S->Info->bBoss) S->StopClip = ESurferClip::StadiumWave;
				}
				int32 Eligible = 0;
				for (const FSurfer* S : Crowd) if (Fits(*S)) ++Eligible;
				int32 Left = FMath::Min(FMath::RoundToInt(T.Stat("HomeShirts")), bNow ? Eligible : Eligible / 2);
				int32 N = 0;
				for (FSurfer* S : Crowd) if (Left > 0 && Free() > 0 && Fits(*S)) { --Left; Shoot(*S, Leaves + 0.1f * N, N); ++N; }
			}
		}

		// ---- a boss for a few seconds
		if (T.Stat("BossEvery") > 0.f && C->Boss() && SignId == INDEX_NONE && (bNow || Due("sign", T.Stat("BossEvery")))) Sign(C->Boss()->Id);
		if (FSurfer* Boss = SignId == INDEX_NONE ? nullptr : Find(SignId))
		{
			if (!bThrown && Now() >= SignFrom - ThrowSeconds) ThrowTo(*Boss);
			if (Now() >= SignUntil) SignId = INDEX_NONE;
			else if (Now() >= SignFrom && T.Every("boss", HitsEvery))
			{
				// He stands still and swings at whoever is next to him. Bosses never leave their road.
				C->Stop(*Boss, HitsEvery + 0.2f, false, T.Index, true);
				const float Damage = Boss->MaxHealth * Hits("BossHit") * 4.f * HitsEvery;
				for (FSurfer* S : C->Gather(Boss->Flat(), BossReach)) if (S->Id != SignId && OnFoot(*S)) { C->Hurt(*S, Damage, Me()); if (S->bDead) ++FTopps::Beaten; }
				R.Fx()->Ring(Boss->Pos, BossReach, Orange, 0.3f);
				R.Noise("ToppsBoss", Boss->Pos);
			}
		}
		else SignId = INDEX_NONE;

		if (InRange.Num() && Playing("Wave") < 0.f && Playing("Sign") < 0.f && T.Every("talk", 14.f)) R.Noise("ToppsVoice", T.GetActorLocation() + FVector(0, 0, 900));

		// ---- free shirts
		if (Wants("Shirts") && R.Car())
		{
			int32 N = 0;
			for (FSurfer* S : C->Gather(FVector2f(R.Car()->GetActorLocation().X, R.Car()->GetActorLocation().Y), 1500.f)) if (Everybody() < FTopps::Most && Fits(*S)) { Shoot(*S, Leaves + 0.05f * N, N); ++N; }
			if (N) Play("Fire");
		}
		// He needs both hands to sign and to conduct.
		if (T.Cooldown > 0.f || Free() <= 0 || Playing("Sign") >= 0.f || Playing("Wave") >= 0.f) return;
		TArray<FSurfer*> Fans = C->Gather(Here(), Reach());
		Fans.RemoveAll([this](const FSurfer* S) { return !Fits(*S); });
		if (Fans.Num() < 2) return;
		Rest();
		// With enough help he shoots faster than the move takes.
		const float Quick = FMath::Max(1.f, FireSeconds / FMath::Max(Wait(T.Stat("Interval", 2.f)), 0.1f));
		StopMove("Goal");
		Play("Fire", Quick);
		const int32 N = FMath::Max(FMath::RoundToInt(T.Stat("ShirtCount", 1.f)), 1);
		for (int32 i = 0; i < N && Free() > 0; ++i)
		{
			FSurfer* Best = nullptr;
			float Most = -1.f;
			for (int32 k = 0; k < 6; ++k)
			{
				FSurfer* S = Fans[T.Dice.RandHelper(Fans.Num())];
				if (!Fits(*S)) continue;
				int32 Around = 0;
				C->Near(S->Flat(), 600.f, [&Around](FSurfer&) { ++Around; });
				const float V = (T.Stat("TeamBig") > 0.f ? S->MaxHealth : 1.f) * (1 + Around);
				if (V > Most) { Most = V; Best = S; }
			}
			if (!Best) continue;
			if (i == 0) Aim(Best->Pos);
			Shoot(*Best, Leaves / Quick + 0.06f * i, i);
		}
	}

	virtual void Always(float Dt) override
	{
		// While he sleeps nobody drills them, but they stay on his team. Let go, they would walk to the tank and nothing could hurt them.
		if (C->Special.Sleeps(T)) for (const FMate& M : Team) if (FSurfer* S = Find(M.Id); S && S->Mood == ESurferMood::Held) { S->HoldUntil = Now() + 1.0; S->HoldClip = ESurferClip::Idle; }
		for (int32 i = Popped.Num() - 1; i >= 0; --i)
		{
			FPopped& P = Popped[i];
			P.Time += Dt;
			if (P.Time < 0.f) continue;
			if (P.At.IsZero())
			{
				const FSurfer* S = Find(P.Id);
				if (!S || S->Mood == ESurferMood::Held) { Popped.RemoveAt(i); continue; }
				P.At = S->Pos + FVector(0, 0, 190); P.Speed = FVector(T.Dice.FRandRange(-120.f, 120.f), T.Dice.FRandRange(-120.f, 120.f), 420.f);
			}
			P.Speed.Z -= 700.f * Dt; P.At += P.Speed * double(Dt);
			if (P.Time > 1.2f) Popped.RemoveAt(i);
		}
	}

	virtual void Draw(FPropArt& Art) override
	{
		// What the team wears is drawn with them, in ACrowd::Draw.
		for (FPopped& P : Popped) if (P.Time > 0.f) Art.Put("Shirt_Shrunk", FTransform(FRotator(P.Time * 400.f, P.Time * 250.f, 0), P.At, FVector(0.45f)), NAME_None, 0.f, &P.Memo);
		const FSurfer* Boss = SignId == INDEX_NONE || Now() < SignFrom ? nullptr : Find(SignId);
		if (Boss) Art.Put("Shirt_Boss", NeckOf(*Boss), NAME_None, 0.f, &OnBoss);
	}

protected:
	virtual void Shape(float Dt) override
	{
		// The counter, the pen and the ground he falls on don't turn with him, so for all of that he looks to the front.
		const bool bFront = T.IsKnockedOut() || Playing("KnockedOut") >= 0.f || Playing("Revive") >= 0.f || Playing("Sign") >= 0.f || Playing("Wave") >= 0.f;
		const bool bAims = !bFront && AimFor > 0.f;
		AimFor = FMath::Max(AimFor - Dt, 0.f);
		float Up = 0.f;
		if (bAims)
		{
			const FVector D = AimAt - Spot("TT_Head");
			Up = FMath::RadiansToDegrees(FMath::Atan2(float(D.Z) + 4.f * Arch, FMath::Max(float(D.Size2D()), 100.f)));
		}
		const float To = bAims ? Side(AimAt) : 0.f;
		BodyYaw = FMath::UnwindDegrees(BodyYaw + FMath::FindDeltaAngleDegrees(BodyYaw, To) * FMath::Min(Dt * 6.f, 1.f));
		// The head is there before the belly.
		HeadYaw = FMath::FInterpTo(HeadYaw, FMath::Clamp(FMath::FindDeltaAngleDegrees(BodyYaw, To), -50.f, 50.f), Dt, 12.f);
		SnoutUp = FMath::FInterpTo(SnoutUp, bAims ? FMath::Clamp(Up + Hangs, -20.f, 20.f) : 0.f, Dt, 8.f);
		Turn("TT_Body", Gaze(BodyYaw, 0.f));
		Turn("TT_Neck1", Gaze(HeadYaw * 0.3f, 0.f)); Turn("TT_Neck2", Gaze(HeadYaw * 0.3f, 0.f)); Turn("TT_Head", Gaze(HeadYaw * 0.4f, 0.f));
		Turn("TT_Snout", Gaze(0.f, SnoutUp)); Turn("S4_Cannon", Gaze(0.f, SnoutUp));
	}

private:
	/** A fresh one on foot or below a kite, who has never been on the team. */
	bool Fits(const FSurfer& S) const
	{
		return !S.bDead && !S.bOurs && !S.Info->bBoss && (Light(S) || T.Stat("TeamBig") > 0.f) && S.Info->PushTaken >= 0.2f && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Cheer && !Worn(R).Contains(S.Id);
	}

	int32 Mine() const { return Team.Num() + Flying; }
	int32 Everybody() const
	{
		int32 N = 0;
		for (const FShoreAct* O : FShore::All(R)) if (O->Tower().Info->Name == "ShirtCannon") N += static_cast<const FToppsAct*>(O)->Mine();
		return N;
	}
	int32 Free() const { return FMath::Min(FMath::RoundToInt(T.Stat("TeamMost") * FTopps::Team / 100.f) - Mine(), FMath::RoundToInt(FTopps::Most) - Everybody()); }

	void Aim(const FVector& At) { AimAt = At; AimFor = 1.6f; }

	/** The end of a snout, as it was drawn last. From Team spirit 3 on he has three, and from Star signing 4 on the one in the middle is a cannon. */
	FVector Muzzle(int32 Pipe) const
	{
		const FName Muzzles[] = { B >= 4 ? "S4_Cannon" : "TT_Snout", "T3_Snout_L", "T3_Snout_R" };
		const FVector Ends[] = { FVector(0, 540, 0), FVector(-160, 385, -23), FVector(160, 455, -23) };
		const int32 K = A >= 3 ? Pipe % 3 : 0, I = Piece(Muzzles[K]);
		return I == INDEX_NONE ? T.GetActorLocation() + FVector(0, 0, 1230) : T.PieceWorldTransform(I).TransformPosition(Ends[K]);
	}

	/** This one gets a shirt that leaves the snout in so many seconds. */
	void Shoot(FSurfer& S, float Later, int32 Pipe)
	{
		Worn(R).Add(S.Id); // so nobody else shoots at the same one
		++Flying;
		Shots.Add({ S.Id, Pipe, Later });
	}

	/** Whatever is still in the snout stays there. */
	void Unload()
	{
		for (const FShot& X : Shots) { Worn(R).Remove(X.Id); --Flying; }
		Shots.Reset();
	}

	void Load(float Dt)
	{
		for (int32 i = 0; i < Shots.Num(); ++i)
		{
			Shots[i].Wait -= Dt;
			if (Shots[i].Wait > 0.f) continue;
			const FShot X = Shots[i];
			Shots.RemoveAt(i--);
			const FSurfer* S = Find(X.Id);
			if (!S) { Worn(R).Remove(X.Id); --Flying; continue; }
			FThrown P;
			const int32 Id = X.Id;
			P.Piece = "Shirt_Roll"; P.From = Muzzle(X.Pipe); P.To = S->Pos;
			P.Flight = 0.35f + float(FVector::Dist(T.GetActorLocation() + FVector(0, 0, 1230.f), P.To)) / 9000.f; P.Arch = Arch; P.Spin = 700.f;
			P.Follow = [this, Id](FVector& Out) { const FSurfer* On = Find(Id); if (On) Out = On->Pos + FVector(0, 0, 130); return On != nullptr; };
			P.Land = [this, Id](const FVector& Hit)
			{
				--Flying;
				FSurfer* On = Find(Id);
				if (On && !T.IsKnockedOut() && !On->bOurs && On->Mood != ESurferMood::Held) Wear(*On, false);
				else Worn(R).Remove(Id);
			};
			if (T.Every("thoomp", 0.05f)) { R.Noise("ToppsFire", P.From); R.Fx()->Foam(P.From, 0.4f); }
			Throw(MoveTemp(P));
		}
	}

	void Wear(FSurfer& S, bool bSecond, bool bAsked = false)
	{
		const float Power = T.Stat("TeamHit"), Big = T.Stat("CaptainHit");
		const bool bLeads = Big > 0.f && !bSecond && !Team.ContainsByPredicate([](const FMate& M) { return M.bCaptain; });
		const float Lasts = (bLeads ? T.Stat("CaptainSeconds") : T.Stat("TeamSeconds")) * FTopps::Long / 100.f;
		if (!C->Hold(S, Lasts + 8.f, ESurferClip::ShirtOn, true)) return;
		S.bOurs = true;
		S.BurnUntil = 0; S.AngryUntil = 0; S.StopUntil = 0; S.FrozenUntil = 0; S.bSwinging = false;
		Worn(R).Add(S.Id);
		FMate& M = Team.AddDefaulted_GetRef();
		// First the shirt goes on, and he has a proud look at it. That look doesn't count as time in the shirt.
		const bool bKite = S.Info->Name == "KiteSurfer";
		M.Dressed = Now() + (bKite ? 0.f : ShirtShows); M.Proud = Now() + PutsOn; M.On = M.Proud + (bKite ? KiteCrash : Admires);
		M.Id = S.Id; M.Until = M.On - PutsOn + Lasts; M.Power = Power * (bLeads ? Big : 1.f); M.bCaptain = bLeads; M.bSecond = bSecond; M.bAsked = bAsked;
		M.Hit = M.On + T.Dice.FRand() * HitsEvery;
		++FTopps::Shirts; ++FTopps::Told.Shirts;
		R.Fx()->Burst(S.Pos + FVector(0, 0, 120), 8, 0.7f, Turquoise, Orange, 0.3f);
		if (T.Every("wear", 0.12f)) R.Noise(bLeads ? "ToppsCaptain" : "ToppsWear", S.Pos);
	}

	/** Off the team, but still held. */
	FSurfer* Leave(int32 i)
	{
		FSurfer* S = Find(Team[i].Id);
		Team.RemoveAt(i);
		if (S) { S->bOurs = false; S->Kit = 0; }
		return S;
	}

	/** The shirt shrinks. Half his health is gone, he's dizzy, and maybe the next one wants it. */
	void Shrink(int32 i, bool bHand)
	{
		const FMate Was = Team[i];
		FSurfer* S = Leave(i);
		if (!S) return;
		const FVector P = S->Pos;
		const FVector2f Flat = S->Flat();
		FPopped& Small = Popped.AddDefaulted_GetRef();
		Small.Id = Was.Id; Small.Time = -DizzySeconds;
		S->ShrunkUntil = Now() + DizzySeconds;
		R.Fx()->Foam(P + FVector(0, 0, 120), 0.5f);
		if (T.Every("shrink", 0.12f)) R.Noise("ToppsShrink", P);
		// He stays on his feet, with the tiny shirt on his head.
		C->WalkOn(*S);
		C->Hurt(*S, S->MaxHealth * T.Stat("TeamEndShare"), Me());
		if (!S->bDead) C->Stop(*S, DizzySeconds, false, T.Index, true);
		if (!bHand || Was.bSecond || T.Stat("HandDown") <= 0.f || Everybody() >= FTopps::Most) return;
		FSurfer* Next = nullptr;
		float Least = FMath::Square(HandReach);
		for (FSurfer* O : C->Gather(Flat, HandReach))
		{
			const float D = FVector2f::DistSquared(O->Flat(), Flat);
			if (O->Id != Was.Id && D < Least && Fits(*O) && Light(*O) && !O->Info->bFlies) { Least = D; Next = O; }
		}
		if (Next) Wear(*Next, true);
	}

	void Final(bool bWhistle)
	{
		for (int32 i = Team.Num() - 1; i >= 0; --i) Shrink(i, false);
		if (bWhistle) R.Noise("ToppsFinal", T.GetActorLocation());
	}

	/** One step for everybody on the team. */
	void Drill(float Dt)
	{
		const ABuggyPawn* Car = R.Car();
		const float Wide = FMath::Max(Cm("TeamRadius"), 100.f), Follows = Cm("FollowReach"), Trophy = T.Stat("TrophySeconds");
		for (int32 i = Team.Num() - 1; i >= 0; --i)
		{
			if (Now() >= Team[i].Until && !(FTopps::bForever && i == 0 && !Team[i].bAsked)) { Shrink(i, true); continue; }
			FMate& M = Team[i];
			FSurfer* S = Find(M.Id);
			if (!S || S->Mood != ESurferMood::Held) { Leave(i); continue; }
			S->HoldUntil = Now() + 1.0; // he says when it's over
			if (S->Info->bFlies) S->DownUntil = FMath::Max(S->DownUntil, Now() + 4.0);
			S->Pos.Z = FMath::FInterpTo(S->Pos.Z, double(C->Ground(S->Flat(), S->Pos.Z)), double(Dt), 14.);
			if (Now() >= M.Dressed) S->Kit = M.bCaptain ? 3 : 1;
			// It flashes before it shrinks.
			if (const float Ends = float(M.Until - Now()); Ends > 0.f && Ends < 1.5f && FMath::Fmod(Ends, 0.4f) < Dt) S->Flash = 0.7f;
			if (Now() < M.On) { S->HoldClip = Now() < M.Proud ? ESurferClip::ShirtOn : ESurferClip::ShirtProud; continue; }

			const FSurfer* Foe = M.Foe == INDEX_NONE ? nullptr : Find(M.Foe);
			if (Foe && (Foe->bOurs || C->InAir(*Foe) || FVector::DistSquared2D(Foe->Pos, S->Pos) > FMath::Square(3000.))) Foe = nullptr;
			if (!Foe && Now() >= M.Look)
			{
				M.Look = Now() + 0.25;
				float Least = FMath::Square(Sees);
				C->Near(S->Flat(), Sees, [&](FSurfer& O) { const float D = FVector2f::DistSquared(O.Flat(), S->Flat()); if (D < Least && !C->InAir(O) && FMath::Abs(O.Pos.Z - S->Pos.Z) < 500.) { Least = D; Foe = &O; } });
			}
			M.Foe = Foe ? Foe->Id : INDEX_NONE;

			// After the car, unless somebody is right there to be hit.
			const FVector2f Me2 = S->Flat();
			const float ToFoe = Foe ? FVector2f::Distance(Foe->Flat(), Me2) : UE_BIG_NUMBER;
			const FVector2f CarAt = Car ? FVector2f(Car->GetActorLocation().X, Car->GetActorLocation().Y) : Me2;
			const float ToCar = Car ? FVector2f::Distance(CarAt, Me2) : UE_BIG_NUMBER;
			const bool bLed = ToCar < Follows && ToFoe > 400.f;
			// Everybody has a side of his own, so they don't stand in each other.
			const float Turned = M.Id * 2.4f;
			const FVector2f Spread(FMath::Cos(Turned), FMath::Sin(Turned));
			const FVector2f To = bLed ? CarAt + Spread * 380.f : Foe ? Foe->Flat() + Spread * 110.f : Me2;
			const FVector2f D = To - Me2;
			const float Left = D.Size();
			bool bRuns = false;
			if (Left > (bLed ? 180.f : 60.f))
			{
				const FVector2f Dir = D / Left;
				const float By = FMath::Min(Runs * Dt, Left);
				bRuns = Go(*S, Dir, By) || Go(*S, Dir.GetRotated(55.f), By) || Go(*S, Dir.GetRotated(-55.f), By);
				if (!bRuns) { M.Foe = INDEX_NONE; M.Look = Now() + 0.6; }
			}
			if (Foe) (ToFoe <= Arm ? FTopps::Told.Reach : FTopps::Told.After) += Dt;
			const FVector2f Face = Foe && ToFoe < Arm ? Foe->Flat() - Me2 : D;
			if (Face.SizeSquared() > 1.f) S->Yaw += FMath::FindDeltaAngleDegrees(S->Yaw, YawOf(Face)) * FMath::Min(10.f * Dt, 1.f);
			M.Swing -= Dt;
			// The swing once a second. Changing the clip starts it again.
			S->HoldClip = M.Swing > 0.f ? ESurferClip::Attack : bRuns ? ESurferClip::Run : ESurferClip::Idle;

			if (!Foe || ToFoe > Arm || Now() < M.Hit) continue;
			M.Hit = Now() + HitsEvery;
			if (M.Swing < -0.2f) M.Swing = 0.7f;
			const float Damage = S->MaxHealth * M.Power * FTopps::Power / 100.f * FShore::Hits / 100.f * HitsEvery;
			const FVector At = Foe->Pos;
			for (FSurfer* O : C->Gather(Foe->Flat(), Wide))
			{
				if (!OnFoot(*O)) continue;
				C->Hurt(*O, Damage, Me());
				++FTopps::Told.Hits;
				if (!O->bDead) continue;
				++FTopps::Beaten; ++FTopps::Told.Beaten;
				if (Trophy > 0.f) M.Until = FMath::Max(M.Until, FMath::Min(Now() + Longest, M.Until + Trophy));
				if (T.Every("goal", 4.f)) { if (Playing("Fire") < 0.f && Playing("Wave") < 0.f && Playing("Sign") < 0.f) Play("Goal"); R.Noise("ToppsGoal", At); }
			}
			if (T.Every("hits", 0.1f)) { R.Fx()->Foam(At + FVector(0, 0, 90), 0.4f); R.Noise("ToppsHit", At); }
		}
	}

	/** One step this way, if nothing is in the way. */
	bool Go(FSurfer& S, const FVector2f& Dir, float By)
	{
		const FVector2f Next = S.Flat() + Dir * By;
		float Z;
		if (!FShore::CanStand(R, Next + Dir * 60.f, S.Pos.Z, Z) || FMath::Abs(Z - S.Pos.Z) > Climbs) { ++FTopps::Told.Refused; return false; }
		S.Pos.X = Next.X; S.Pos.Y = Next.Y;
		return true;
	}

	void Sign(int32 Id)
	{
		const FSurfer* Boss = Find(Id);
		if (!Boss) return;
		// He throws it when his fist goes up.
		SignId = Id; SignFrom = Now() + Signs + ThrowSeconds; SignUntil = SignFrom + T.Stat("BossSeconds", 6.f); bThrown = false;
		++FTopps::Signed;
		Play("Sign");
		R.Noise("ToppsSign", T.GetActorLocation(), 1.4f);
	}

	void ThrowTo(const FSurfer& Boss)
	{
		bThrown = true;
		const int32 Id = Boss.Id;
		FThrown P;
		P.Piece = "Shirt_Boss"; P.From = Muzzle(0); P.To = Boss.Pos;
		P.Flight = ThrowSeconds; P.Arch = 500.f; P.Spin = 200.f; P.Size = NeckOf(Boss).GetScale3D().X;
		P.Follow = [this, Id](FVector& Out) { const FSurfer* S = Find(Id); if (S) Out = NeckOf(*S).GetLocation(); return S != nullptr; };
		P.Land = [this](const FVector& Hit) { R.Fx()->Burst(Hit, 30, 1.6f, Turquoise, Orange, 0.4f); R.Noise("ToppsBossShirt", Hit); };
		Throw(MoveTemp(P));
	}

	/** Where the big shirt hangs on this boss right now. */
	FTransform NeckOf(const FSurfer& S) const
	{
		const FTransform Body = Stand(S.Pos, S.Yaw, S.Size);
		FTransform Hat;
		const FNeck* K = S.Kind ? Algo::FindBy(Necks, S.Info->Name, &FNeck::Boss) : nullptr;
		// A boss without a model is a big surfer.
		if (!K || !C->Hat(S, Hat)) return FTransform(FQuat::Identity, FVector(0, 0, S.Kind ? 330 : 147), FVector(S.Kind ? 1.f : 0.17f)) * Body;
		Hat.SetScale3D(FVector::OneVector);
		return FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-K->Tip)), K->Below, FVector(K->Size)) * Hat * Body;
	}

	TArray<FMate> Team;
	TArray<FPopped> Popped;
	TArray<FShot> Shots;
	int32 Flying = 0, SignId = INDEX_NONE;
	double SignFrom = 0, SignUntil = 0;
	bool bThrown = false;
	FPropMemo OnBoss;
	/** Where he looks and for how many seconds more, and how far he has turned, in degrees. */
	FVector AimAt = FVector::ZeroVector;
	float AimFor = 0.f, BodyYaw = 0.f, HeadYaw = 0.f, SnoutUp = 0.f;
};

TSharedPtr<FTowerAct> MakeTopps(ATowerActor& Tower) { return MakeShared<FToppsAct>(Tower); }
