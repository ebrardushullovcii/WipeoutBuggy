// Tank Topps, the seahorse with the shirt cannon. Whoever wears one of his shirts fights for you until it shrinks. Follows docs/new-towers.md.
#include "ToppsAct.h"
#include "BuggyPawn.h"
#include "Components/TextRenderComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Beige(0.72f, 0.5f, 0.26f), Navy(0.02f, 0.06f, 0.18f), Turquoise(0.02f, 0.55f, 0.55f), Orange(1.f, 0.3f, 0.02f), White(0.92f, 0.9f, 0.84f), Wood(0.2f, 0.09f, 0.035f), Steel(0.3f, 0.34f, 0.38f), Gold(0.9f, 0.52f, 0.08f), Dark(0.015f, 0.015f, 0.02f);

	const FToy Roll("Shirt_Roll", { { TEXT("Cylinder"), Turquoise, FVector(0, 0, 0), FVector(50, 50, 120), FRotator(90, 0, 0) }, { TEXT("Cylinder"), White, FVector(0, 0, 0), FVector(54, 54, 44), FRotator(90, 0, 0) }, { TEXT("Cylinder"), Orange, FVector(0, 0, 0), FVector(58, 58, 14), FRotator(90, 0, 0) } });
	// Three rings of color, and a flag on a stick that can be seen from far away.
	const FToy Shirt("Team_Shirt", { { TEXT("Cylinder"), Turquoise, FVector(0, 0, 88), FVector(82, 66, 24) }, { TEXT("Cylinder"), White, FVector(0, 0, 110), FVector(86, 70, 22) }, { TEXT("Cylinder"), Orange, FVector(0, 0, 131), FVector(92, 74, 22) }, { TEXT("Cylinder"), Wood, FVector(0, -30, 220), FVector(7, 7, 190) },
		{ TEXT("Cube"), Turquoise, FVector(0, -62, 300), FVector(6, 62, 16), FRotator::ZeroRotator, 0.5f }, { TEXT("Cube"), White, FVector(0, -62, 284), FVector(6, 62, 16), FRotator::ZeroRotator, 0.5f }, { TEXT("Cube"), Orange, FVector(0, -62, 268), FVector(6, 62, 16), FRotator::ZeroRotator, 0.5f } });
	const FToy Captain("Captain_Set", { { TEXT("Sphere"), Gold, FVector(46, 0, 145), FVector(44, 44, 30) }, { TEXT("Sphere"), Gold, FVector(-46, 0, 145), FVector(44, 44, 30) }, { TEXT("Cylinder"), Gold, FVector(0, -30, 330), FVector(9, 9, 120) }, { TEXT("Sphere"), Gold, FVector(0, -30, 400), FVector(34, 34, 34), FRotator::ZeroRotator, 1.f } });
	const FToy Shrunk("Shirt_Shrunk", { { TEXT("Cylinder"), Turquoise, FVector(0, 0, 6), FVector(34, 28, 10) }, { TEXT("Cylinder"), Orange, FVector(0, 0, 16), FVector(38, 30, 10) } });
	const FToy Scarf("Shirt_Boss", { { TEXT("Cylinder"), Turquoise, FVector(0, 0, 0), FVector(330, 330, 40) }, { TEXT("Cylinder"), White, FVector(0, 0, 38), FVector(345, 345, 36) }, { TEXT("Cylinder"), Orange, FVector(0, 0, 74), FVector(330, 330, 36) } });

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
	constexpr float BossReach = 900.f;

	struct FMate { int32 Id = 0, Foe = INDEX_NONE; double On = 0, Until = 0, Look = 0, Hit = 0; float Power = 0.f, Swing = 0.f; bool bCaptain = false, bSecond = false; FPropMemo Memo; };
	struct FPopped { FVector At, Speed; float Time = 0.f; };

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
		// Without him there's no team. They go home as they are.
		while (Team.Num()) { FSurfer* S = Leave(Team.Num() - 1); if (S) C->LetGo(*S, FVector(0, 0, 200)); }
		FShoreAct::End();
	}

	virtual void TiersChanged() override
	{
		if (IsPlain()) Dress();
		Girth = 480.f;
		Loop("Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		Play(bOut ? "KnockedOut" : "Revive");
		R.Noise(bOut ? "ToppsOut" : "ToppsVoice", T.GetActorLocation());
		if (!bOut) return;
		SignId = INDEX_NONE;
		Final(false);
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		Team.RemoveAll([this](const FMate& M) { return !Find(M.Id); });
		// The whistle blows when nobody is left to play against.
		if (Team.Num() && !R.QueueLeft() && C->Alive() <= Everybody()) Final(true);
		Drill(Dt);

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
				int32 Left = FMath::RoundToInt(T.Stat("HomeShirts"));
				for (FSurfer* S : Crowd) if (Left > 0 && Free() > 0 && Fits(*S)) { --Left; Shoot(*S, 0.05f * Left); }
			}
		}

		// ---- a boss for a few seconds
		if (T.Stat("BossEvery") > 0.f && C->Boss() && SignId == INDEX_NONE && (bNow || Due("sign", T.Stat("BossEvery")))) Sign(C->Boss()->Id);
		if (FSurfer* Boss = SignId == INDEX_NONE ? nullptr : Find(SignId))
		{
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

		// ---- free shirts
		const bool bAll = Wants("Shirts");
		if (bAll && R.Car()) for (FSurfer* S : C->Gather(FVector2f(R.Car()->GetActorLocation().X, R.Car()->GetActorLocation().Y), 1500.f)) if (Everybody() < FTopps::Most && Fits(*S)) Shoot(*S);
		if (T.Cooldown > 0.f || Free() <= 0) return;
		TArray<FSurfer*> Fans = C->Gather(Here(), Reach());
		Fans.RemoveAll([this](const FSurfer* S) { return !Fits(*S); });
		if (Fans.Num() < 2) return;
		Rest();
		Play("Fire"); Nudge(0.6f);
		R.Noise("ToppsFire", T.GetActorLocation() + FVector(0, 0, 1000));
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
			if (Best) Shoot(*Best, 0.08f * i);
		}
	}

	virtual void Always(float Dt) override
	{
		for (int32 i = Popped.Num() - 1; i >= 0; --i)
		{
			FPopped& P = Popped[i];
			P.Time += Dt; P.Speed.Z -= 700.f * Dt; P.At += P.Speed * double(Dt);
			if (P.Time > 1.2f) Popped.RemoveAt(i);
		}
	}

	virtual void Draw(FPropArt& Art) override
	{
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		for (FMate& M : Team)
		{
			const FSurfer* S = Find(M.Id);
			if (!S) continue;
			// It shakes before it shrinks.
			const float Left = float(M.Until - Now()), Size = S->Size * (Left < 1.5f ? 1.f - 0.08f * FMath::Abs(FMath::Sin(Sec * 20.f)) : 1.f);
			FToy::Put(Art, "Team_Shirt", Stand(S->Pos, S->Yaw, Size), "Idle", Sec + S->Look, &M.Memo);
			if (M.bCaptain) FToy::Put(Art, "Captain_Set", Stand(S->Pos, S->Yaw, Size));
		}
		for (const FPopped& P : Popped) FToy::Put(Art, "Shirt_Shrunk", FTransform(FRotator(P.Time * 400.f, P.Time * 250.f, 0), P.At, FVector(1.6f)));
		if (const FSurfer* Boss = SignId == INDEX_NONE || Now() < SignFrom ? nullptr : Find(SignId)) FToy::Put(Art, "Shirt_Boss", Stand(Boss->Pos + FVector(0, 0, 330), Boss->Yaw));
	}

protected:
	virtual void Shape(float Dt) override
	{
		Beat(Dt);
		if (!Tail) return;
		const float Blow = FMath::Sin(Bump * PI), Hop = FMath::Abs(FMath::Sin(Clock * 3.2f)) * (1.f - Sunk);
		Tail->SetRelativeScale3D(FVector(1, 1, 1.f - 0.6f * Sunk));
		Belly->SetRelativeLocation(FVector(0, 0, 560.f - 330.f * Sunk + 18.f * Hop));
		Belly->SetRelativeScale3D(FVector(1.f + 0.12f * Blow, 1.f + 0.12f * Blow, 1.f - 0.1f * Blow));
		Neck->SetRelativeRotation(Gaze(10.f * FMath::Sin(Clock * 1.3f), 78.f * Sunk - 14.f * Blow).Rotator());
		for (int32 i = 0; i < Fins.Num(); ++i) Fins[i]->SetRelativeRotation(FRotator((i ? -1.f : 1.f) * (25.f + 35.f * Hop) * (1.f - Sunk), 0, 0));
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

	void Shoot(FSurfer& S, float Later = 0.f)
	{
		Worn(R).Add(S.Id); // so nobody else shoots at the same one
		++Flying;
		FThrown P;
		const int32 Id = S.Id;
		P.Piece = "Shirt_Roll"; P.From = T.GetActorLocation() + T.GetActorRightVector() * 330. + FVector(0, 0, 1230); P.To = S.Pos;
		P.Flight = 0.45f + Later + float(FVector::Dist(P.From, P.To)) / 9000.f; P.Arch = 260.f; P.Spin = 700.f;
		P.Follow = [this, Id](FVector& Out) { const FSurfer* On = Find(Id); if (On) Out = On->Pos + FVector(0, 0, 130); return On != nullptr; };
		P.Land = [this, Id](const FVector& Hit)
		{
			--Flying;
			FSurfer* On = Find(Id);
			if (On && !T.IsKnockedOut() && !On->bOurs && On->Mood != ESurferMood::Held) Wear(*On, false);
			else Worn(R).Remove(Id);
		};
		Throw(MoveTemp(P));
	}

	void Wear(FSurfer& S, bool bSecond)
	{
		const float Power = T.Stat("TeamHit"), Big = T.Stat("CaptainHit");
		const bool bLeads = Big > 0.f && !bSecond && !Team.ContainsByPredicate([](const FMate& M) { return M.bCaptain; });
		const float Lasts = (bLeads ? T.Stat("CaptainSeconds") : T.Stat("TeamSeconds")) * FTopps::Long / 100.f;
		if (!C->Hold(S, Lasts + 5.f, ESurferClip::Cheer, true)) return;
		S.bOurs = true;
		S.BurnUntil = 0; S.AngryUntil = 0; S.StopUntil = 0; S.FrozenUntil = 0; S.bSwinging = false;
		Worn(R).Add(S.Id);
		FMate& M = Team.AddDefaulted_GetRef();
		M.Id = S.Id; M.Until = Now() + Lasts; M.Power = Power * (bLeads ? Big : 1.f); M.bCaptain = bLeads; M.bSecond = bSecond;
		M.On = Now() + 0.8; // first the shirt goes on, and he has a proud look at it
		M.Hit = M.On + T.Dice.FRand() * HitsEvery;
		++FTopps::Shirts;
		R.Fx()->Burst(S.Pos + FVector(0, 0, 120), 8, 0.7f, Turquoise, Orange, 0.3f);
		if (T.Every("wear", 0.12f)) R.Noise(bLeads ? "ToppsCaptain" : "ToppsWear", S.Pos);
	}

	/** Off the team, but still held. */
	FSurfer* Leave(int32 i)
	{
		FSurfer* S = Find(Team[i].Id);
		Team.RemoveAt(i);
		if (S) S->bOurs = false;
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
		Popped.Add({ P + FVector(0, 0, 190), FVector(T.Dice.FRandRange(-120.f, 120.f), T.Dice.FRandRange(-120.f, 120.f), 420.f) });
		R.Fx()->Foam(P + FVector(0, 0, 120), 0.5f);
		if (T.Every("shrink", 0.12f)) R.Noise("ToppsShrink", P);
		C->LetGo(*S, FVector(0, 0, 220));
		C->Hurt(*S, S->MaxHealth * T.Stat("TeamEndShare"), Me());
		if (!S->bDead) { C->Stop(*S, DizzySeconds, false, T.Index, true); S->StopClip = ESurferClip::Dazed; }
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
			if (Now() >= Team[i].Until && !(FTopps::bForever && i == 0)) { Shrink(i, true); continue; }
			FMate& M = Team[i];
			FSurfer* S = Find(M.Id);
			if (!S || S->Mood != ESurferMood::Held) { Leave(i); continue; }
			S->HoldUntil = Now() + 1.0; // he says when it's over
			if (S->Info->bFlies) S->DownUntil = FMath::Max(S->DownUntil, Now() + 4.0);
			if (Now() < M.On) { S->HoldClip = ESurferClip::Cheer; continue; }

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
			S->Pos.Z = FMath::FInterpTo(S->Pos.Z, double(C->Ground(S->Flat(), S->Pos.Z)), double(Dt), 14.);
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
				if (!O->bDead) continue;
				++FTopps::Beaten;
				if (Trophy > 0.f) M.Until = FMath::Max(M.Until, FMath::Min(Now() + Longest, M.Until + Trophy));
				if (T.Every("goal", 4.f)) { Play("Goal"); R.Noise("ToppsGoal", At); }
			}
			if (T.Every("hits", 0.1f)) { R.Fx()->Foam(At + FVector(0, 0, 90), 0.4f); R.Noise("ToppsHit", At); }
		}
	}

	/** One step this way, if nothing is in the way. */
	bool Go(FSurfer& S, const FVector2f& Dir, float By)
	{
		const FVector2f Next = S.Flat() + Dir * By;
		float Z;
		if (!FShore::CanStand(R, Next + Dir * 60.f, S.Pos.Z, Z) || FMath::Abs(Z - S.Pos.Z) > Climbs) return false;
		S.Pos.X = Next.X; S.Pos.Y = Next.Y;
		return true;
	}

	void Sign(int32 Id)
	{
		const FSurfer* Boss = Find(Id);
		if (!Boss) return;
		SignId = Id; SignFrom = Now() + 1.0; SignUntil = SignFrom + T.Stat("BossSeconds");
		++FTopps::Signed;
		Play("Sign"); Nudge(1.f);
		R.Noise("ToppsSign", T.GetActorLocation(), 1.4f);
		FThrown P;
		P.Piece = "Shirt_Boss"; P.From = T.GetActorLocation() + T.GetActorRightVector() * 330. + FVector(0, 0, 1230); P.To = Boss->Pos;
		P.Flight = 1.f; P.Arch = 500.f; P.Spin = 200.f;
		P.Follow = [this, Id](FVector& Out) { const FSurfer* S = Find(Id); if (S) Out = S->Pos + FVector(0, 0, 330); return S != nullptr; };
		P.Land = [this](const FVector& Hit) { R.Fx()->Burst(Hit, 30, 1.6f, Turquoise, Orange, 0.4f); R.Noise("ToppsWear", Hit, 1.3f); };
		Throw(MoveTemp(P));
	}

	// ---------------------------------------------------------------- until his model is there

	void Dress()
	{
		if (!Tail)
		{
			USceneComponent* Root = Joint(T.GetRootComponent(), FVector::ZeroVector);
			Put(Root, TEXT("Cube"), Wood, FVector(0, 0, 90), FVector(560, 400, 180)); // the counter
			Put(Root, TEXT("Cube"), White, FVector(0, 0, 186), FVector(600, 440, 16));
			Write(Root, TEXT("FREE SHIRTS"), FVector(0, 206, 100), 80.f, FColor(240, 235, 220));
			Tail = Joint(Root, FVector(0, 0, 190));
			Put(Tail, TEXT("Sphere"), Beige, FVector(0, -20, 70), FVector(330, 330, 150)); Put(Tail, TEXT("Sphere"), Navy, FVector(0, -20, 95), FVector(230, 230, 140)); Put(Tail, TEXT("Cylinder"), Beige, FVector(0, -40, 200), FVector(170, 170, 280));
			Belly = Joint(Root, FVector(0, 0, 560));
			Put(Belly, TEXT("Sphere"), Beige, FVector::ZeroVector, FVector(400, 420, 480));
			for (const float Z : { -110.f, 0.f, 110.f }) Put(Belly, TEXT("Cylinder"), Navy, FVector(0, 0, Z), FVector(FMath::Abs(Z) > 50.f ? 372 : 412, FMath::Abs(Z) > 50.f ? 392 : 432, 36));
			Add(A_, 3, 7, Put(Belly, TEXT("Cylinder"), Steel, FVector(0, 200, 0), FVector(270, 270, 50), FRotator(0, 0, 90)));
			Add(A_, 3, 7, Put(Belly, TEXT("Sphere"), Turquoise, FVector(0, 215, 0), FVector(200, 60, 200)));
			for (const float X : { -200.f, 200.f })
			{
				USceneComponent* Fin = Joint(Belly, FVector(X, 0, 90));
				Fins.Add(Fin);
				Put(Fin, TEXT("Sphere"), Beige, FVector(X * 0.45f, 0, 0), FVector(230, 60, 130));
				Add(A_, 4, 7, Put(Fin, TEXT("Sphere"), Orange, FVector(X * 0.95f, 30, 20), FVector(200, 200, 200)));
				Add(B_, 2, 7, Put(Fin, TEXT("Sphere"), White, FVector(X * 0.9f, 60, 0), FVector(120, 90, 150)));
			}
			Neck = Joint(Belly, FVector(0, 0, 210));
			Put(Neck, TEXT("Cylinder"), Beige, FVector(0, 20, 110), FVector(170, 170, 300)); Put(Neck, TEXT("Cylinder"), Navy, FVector(0, 20, 120), FVector(180, 180, 40));
			Put(Neck, TEXT("Sphere"), Beige, FVector(0, 60, 330), FVector(280, 330, 270));
			Put(Neck, TEXT("Cylinder"), Turquoise, FVector(0, 110, 410), FVector(330, 380, 26)); // the visor
			Eyes(Neck, FVector(0, 190, 370), 80.f, 110.f);
			for (int32 i = 0; i < 3; ++i) // one snout, or three like an organ
			{
				const float X = i == 0 ? 0.f : i == 1 ? -95.f : 95.f;
				UStaticMeshComponent* Pipe = Put(Neck, TEXT("Cylinder"), Beige, FVector(X, 360, 290), FVector(100, 100, 340), FRotator(0, 0, 90)), *End = Put(Neck, TEXT("Cylinder"), Dark, FVector(X, 532, 290), FVector(76, 76, 8), FRotator(0, 0, 90));
				if (i) { Add(A_, 3, 7, Pipe); Add(A_, 3, 7, End); }
			}
			Add(B_, 4, 7, Put(Neck, TEXT("Cylinder"), Steel, FVector(0, 400, 290), FVector(150, 150, 270), FRotator(0, 0, 90)));
			Add(A_, 1, 7, Put(Root, TEXT("Cube"), Orange, FVector(0, -330, 260), FVector(800, 90, 220))); Add(A_, 1, 7, Put(Root, TEXT("Cylinder"), Steel, FVector(0, -330, 385), FVector(16, 16, 840), FRotator(90, 0, 0)));
			Add(A_, 2, 7, Put(Root, TEXT("Cylinder"), White, FVector(210, 90, 330), FVector(110, 110, 280)));
			Add(A_, 5, 7, Put(Root, TEXT("Cube"), Turquoise, FVector(-400, 60, 160), FVector(240, 300, 320)));
			for (int32 i = 0; i < 4; ++i) { const float Q = PI * (0.25f + 0.5f * i); Add(A_, 6, 7, Put(Root, TEXT("Cube"), i % 2 ? Turquoise : Orange, FVector(FMath::Cos(Q) * 640., FMath::Sin(Q) * 640., 900), FVector(120, 620, 1500), FRotator(0, FMath::RadiansToDegrees(Q), 0))); }
			Add(B_, 1, 7, Put(Belly, TEXT("Cylinder"), Gold, FVector(0, 0, 200), FVector(260, 260, 40)));
			Add(B_, 3, 7, Put(Belly, TEXT("Cube"), Navy, FVector(0, -230, 60), FVector(780, 40, 480))); Add(B_, 3, 7, Put(Belly, TEXT("Cylinder"), Navy, FVector(0, -10, -90), FVector(450, 470, 330)));
			Add(B_, 5, 7, Put(Root, TEXT("Cube"), Gold, FVector(400, -60, 450), FVector(260, 260, 900)));
			for (const float X : { -520.f, 520.f }) Add(B_, 6, 7, Put(Root, TEXT("Cylinder"), Gold, FVector(X, -260, 1250), FVector(60, 60, 2500)));
			Add(B_, 6, 7, Put(Root, TEXT("Cube"), Turquoise, FVector(0, -260, 2050), FVector(980, 16, 800))); Add(B_, 6, 7, Put(Root, TEXT("Cylinder"), Orange, FVector(0, -248, 2050), FVector(560, 560, 16), FRotator(0, 0, 90)));
		}
		for (const FExtra& E : Extras) { const int32 Tier = E.bB ? B : A; E.Part->SetVisibility(Tier >= E.From && Tier < E.To); }
	}

	enum EPath { A_, B_ };
	struct FExtra { UStaticMeshComponent* Part; int32 From, To; bool bB; };
	void Add(EPath Path, int32 From, int32 To, UStaticMeshComponent* Part) { Extras.Add({ Part, From, To, Path == B_ }); }

	TArray<FMate> Team;
	TArray<FPopped> Popped;
	int32 Flying = 0, SignId = INDEX_NONE;
	double SignFrom = 0, SignUntil = 0;
	// Kept alive by the tower.
	USceneComponent* Tail = nullptr, *Belly = nullptr, *Neck = nullptr;
	TArray<USceneComponent*> Fins;
	TArray<FExtra> Extras;
};

TSharedPtr<FTowerAct> MakeTopps(ATowerActor& Tower) { return MakeShared<FToppsAct>(Tower); }
