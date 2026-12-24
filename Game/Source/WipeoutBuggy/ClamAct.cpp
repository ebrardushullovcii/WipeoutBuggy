// Clamantha, the bank. She picks up the XP you leave behind and pays it back with interest, and later a shark collects the rest. Follows docs/new-towers.md.
#include "ClamAct.h"
#include "BuggyPawn.h"
#include "Components/PrimitiveComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Pearl(0.86f, 0.76f, 0.68f), Brass(0.78f, 0.46f, 0.09f), Velvet(0.34f, 0.01f, 0.03f), Star(0.42f, 0.16f, 1.f), White(0.92f, 0.9f, 0.84f), Steel(0.3f, 0.34f, 0.38f);

	/** Waits so long before she pays out again, and repairs a tower so long after it was knocked out. */
	constexpr float PayRest = 5.f, RainWait = 10.f;
	/** Seconds into her moves: the shell is shut, the sack leaves her glove, and the shark's briefcase bites. While she is knocked out her savings are gone from here on, and after the repair they are back. */
	constexpr float Shuts = 0.22f, Pays = 0.95f, Bites = 0.7f, Spilled = 0.8f, Back = 0.8f;
	/** The shark runs in cm a second, bites from here, and gives up after so many seconds. One step of his walk is 2 m long, but nobody can see more than so many of them a second. */
	constexpr float SharkRuns = 2200.f, Arm = 290.f, GivesUp = 8.f, Stride = 200.f, MostSteps = 3.5f;
	/** A contract stays wrapped around somebody for so long. */
	constexpr float Wrapped = 1.6f;
	/** For the F1 menu. The first three loop, so they stay for a few seconds. */
	const TCHAR* const MoveNames[] = { TEXT("Sleep"), TEXT("Closed"), TEXT("Laugh"), TEXT("Collect"), TEXT("Snap"), TEXT("PayOut"), TEXT("Shut"), TEXT("Open"), TEXT("KnockedOut"), TEXT("Revive"), TEXT("Shark_Bite") };
	/** What each of them sounds like. She only snaps loudly when there is somebody in between. */
	const FName MoveSounds[] = { NAME_None, NAME_None, "ClamVoice", "ClamCollect", NAME_None, "ClamPay", NAME_None, "ClamVoice", "ClamOut", "ClamBack", NAME_None };
	/** His men take the gear of everybody this close to the one he bites. */
	constexpr float RepoReach = 800.f;

	/** What has to be known for the whole round, however many banks there are. */
	struct FBooks { TWeakObjectPtr<const ARoundGame> Of; int32 Serial = -1; float Saved = 0.f, Earned = 0.f; int32 Dividend = -1; };
	FBooks Known;
	FBooks& Books(const ARoundGame& R)
	{
		if (Known.Serial != R.Serial || Known.Of.Get() != &R) { Known = FBooks(); Known.Serial = R.Serial; Known.Of = &R; }
		return Known;
	}
}

class FClamAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void End() override
	{
		// Whoever sells her gets the savings back. A restart sets the XP after this.
		R.Xp += FMath::RoundToInt(Vault);
		Vault = 0.f;
		FShoreAct::End();
	}

	virtual void TiersChanged() override
	{
		Girth = 560.f;
		T.SetBlock(430.f);
		// On the fountain and above the black marble she sits higher. Her moves leave this part alone.
		Seat = A >= 6 ? FVector(0, -55, 1325) : B >= 6 ? FVector(0, 160, -42) : B >= 3 ? FVector(0, 0, 325) : FVector::ZeroVector;
		SeatSize = A >= 6 ? 0.6f : B >= 6 ? 0.62f : 1.f;
		if (const int32 I = Piece("CL_Head"); I != INDEX_NONE) { T.Pieces[I].Part->SetRelativeLocation(T.Pieces[I].Pivot + Seat); T.Pieces[I].Part->SetRelativeScale3D(FVector(SeatSize)); } // also while the game is paused
		Loop(bShut ? "Closed" : "Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		// She stays shut with her padlock on until somebody repairs her.
		if (bOut) Play("KnockedOut"); else { StopMove("KnockedOut"); Play("Revive", 1.f, 0.f); }
		R.Noise(bOut ? "ClamOut" : "ClamBack", T.GetActorLocation());
		if (!bOut) return;
		Snap = Sack = -1.f; Its.bOut = false; bShut = false;
		// Half of it rolls down the steps.
		const float Spills = Vault * 0.5f;
		Vault -= Spills;
		const int32 N = FMath::Clamp(FMath::CeilToInt(Spills / 10.f), 0, 14);
		for (int32 i = 0; i < N; ++i)
		{
			const float Q = 2.f * PI * i / N, Far = T.Dice.FRandRange(650.f, 1100.f);
			const FVector2f P = Here() + FVector2f(FMath::Cos(Q), FMath::Sin(Q)) * Far;
			R.DropXp(FVector(P.X, P.Y, C->Ground(P, float(T.GetActorLocation().Z)) + 60.f), Spills / N);
		}
	}

	/** Takes as much as fits. */
	float Save(const FVector& At, float Xp)
	{
		if (T.IsKnockedOut() || FVector::Dist2D(At, T.GetActorLocation()) > Reach()) return 0.f;
		const float X = FMath::Min(Xp, Space() - Vault);
		if (X <= 0.f) return 0.f;
		Vault += X;
		Books(R).Saved += X;
		T.Feed(X);
		FThrown P;
		P.Piece = "Clam_Star"; P.From = At; P.To = Pile(); P.Flight = 0.5f + float(FVector::Dist(At, P.To)) / 6000.f; P.Arch = 300.f;
		Throw(MoveTemp(P));
		if (Playing("PayOut") < 0.f && Playing("Snap") < 0.f && T.Every("collect", 1.2f)) { Play("Collect"); R.Noise("ClamCollect", T.GetActorLocation()); }
		return X;
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		if (Wants("Fill")) { Vault = Space(); R.Noise("ClamCollect", T.GetActorLocation()); }
		if (Wants("Pay")) Pay();
		if (Wants("Move")) Try();

		// ---- when a wave is over
		const bool bFights = R.GetPhase() == ERoundPhase::Fighting, bNow = Wants("Moment");
		if (bFights && !bFought) bHelped = false; // a new wave, a new rainy day
		if ((!bFights && bFought && !R.IsOver()) || (bNow && T.Stat("DividendMost") > 0.f)) { Pay(); Dividend(bNow); }
		bFought = bFights;
		// After the wave she shuts, once the money is out. With somebody still to pay she opens for that and shuts again by herself.
		if (Playing("PayOut") < 0.f && Playing("Revive") < 0.f && bShut == bFights) { bShut = !bFights; Play(bShut ? "Shut" : "Open"); }
		if (Now() >= TriesUntil) Loop(bShut ? "Closed" : "Idle");
		if (!bFights) { Its.bOut = false; return; }

		if (InRange.Num() && Playing("PayOut") < 0.f && T.Every("talk", 16.f)) R.Noise("ClamVoice", T.GetActorLocation() + FVector(0, 0, 900));

		// ---- not so close to the counter
		if (Snap >= 0.f)
		{
			const float Was = Snap;
			Snap += Dt;
			if (Was < Shuts && Snap >= Shuts) Shut();
			if (Snap > 0.7f) Snap = -1.f; // the next one may start before the shell is all the way open
		}
		else if (T.Cooldown <= 0.f) if (const FSurfer* S = First(Cm("SnapReach"))) { Rest(); Snap = 0.f; SnapId = S->Id; Play("Snap"); }

		// ---- a tower for a rainy day
		if (T.Stat("RainyRepairs") > 0.f && !bHelped && T.Every("rain", 0.5f)) Rain();

		// ---- the loan shark
		const bool bBite = Wants("Shark");
		if (!Its.bOut && (T.Stat("SharkEvery") > 0.f || bBite))
			if (const FSurfer* S = Strongest(Here(), Cm("SharkReach", 45.f)); S && (bBite || Due("shark", T.Stat("SharkEvery"))))
			{
				Its = FSharkOut(); Its.bOut = true; Its.Id = S->Id; Its.At = T.GetActorLocation() + T.GetActorRightVector() * 500.;
				R.Noise("ClamShark", Its.At);
			}
		if (Its.bOut) Hunt(Dt);

		// ---- Hostile Takeover
		if (T.Stat("TakeEvery") > 0.f && C->Alive() && (bNow || Due("take", T.Stat("TakeEvery"))))
			if (const FSurfer* S = Strongest(Here(), 100000.f))
			{
				const int32 Id = S->Id;
				FThrown P;
				P.Piece = "Contract"; P.From = Spot("CL_Hand_R"); P.To = S->Pos; P.Flight = 0.9f; P.Arch = 700.f; P.Spin = 260.f; P.Size = S->Info->bBoss ? 2.5f : 1.4f;
				P.Follow = [this, Id](FVector& Out) { const FSurfer* On = Find(Id); if (On) Out = On->Pos + FVector(0, 0, 120); return On != nullptr; };
				P.Land = [this, Id](const FVector& Hit)
				{
					FSurfer* On = Find(Id);
					if (!On) return;
					C->Hurt(*On, On->MaxHealth * T.Stat(On->Info->bBoss ? "TakeBossShare" : "TakeShare") * FShore::Hits / 100.f, Me());
					if (!On->bDead) Wraps.Add({ Id, Now() + Wrapped });
					Play("Laugh");
					R.Fx()->Burst(Hit, 24, 1.4f, White, Velvet, 0.f); R.Fx()->Ring(Hit, 700.f, Velvet, 0.4f);
					R.Noise("ClamTake", Hit, 1.3f);
				};
				Throw(MoveTemp(P));
			}
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		if (Vault >= 1.f && FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) < Cm("PayReach") && T.Every("pay", PayRest)) Pay();
	}

	virtual void Draw(FPropArt& Art) override
	{
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		if (Its.bOut)
		{
			const bool bBites = Its.Bite >= 0.f;
			Art.Put("Loan_Shark", Stand(Its.At, Its.Yaw), bBites ? "Shark_Bite" : "Shark_Walk", bBites ? Its.Bite : Its.Steps, &Its.Memo);
		}
		for (const FWrap& W : Wraps) if (const FSurfer* S = Find(W.Id)) Art.Put("Contract", Stand(S->Pos, S->Yaw, S->Info->bBoss ? 2.5f : FMath::Max(S->Size, 1.f)));
		// One on a spring on the roof of everybody who gets something off.
		if (T.Stat("CouponShare") <= 0.f || T.IsKnockedOut() || !(R.IsBuilding() || R.GetPhase() == ERoundPhase::Ready)) { Roofs.Reset(); return; }
		for (const TObjectPtr<ATowerActor>& O : R.AllTowers()) if (O && O.Get() != &T && Helps(*O))
			Art.Put("Coupon", Stand(FVector(O->GetActorLocation().X, O->GetActorLocation().Y, Roof(*O) + 12. * FMath::Sin(Sec * 3.f)), O->GetActorRotation().Yaw + 90.f + 25.f * FMath::Sin(Sec * 1.1f)));
	}

	virtual void Always(float Dt) override
	{
		// Somebody sang to her. Whoever sleeps doesn't think, so it can't be done there.
		if (Naps()) Loop("Sleep");
		// The money is already yours. The sack is only for show, and it leaves when her glove lets go.
		if (Sack > 0.f && (Sack -= Dt) <= 0.f) ThrowSack();
		Wraps.RemoveAll([this](const FWrap& W) { return Now() > W.Until; });
	}

	float Space() const { return T.Stat("VaultMost") * FClam::Room / 100.f; }
	virtual float Savings() const override { return Vault; }
	virtual void PutBack(float Xp) override { Vault = FMath::Clamp(Xp, 0.f, Space()); }
	/** Whether this tower is close enough for a coupon. */
	bool Helps(const ATowerActor& O) const { return !T.IsKnockedOut() && &O != &T && T.Stat("CouponShare") > 0.f && FVector::Dist2D(O.GetActorLocation(), T.GetActorLocation()) < Cm("CouponRadius"); }

protected:
	virtual void Shape(float Dt) override
	{
		if (const int32 I = Piece("CL_Head"); I != INDEX_NONE) { Pose[I].AddToTranslation(Seat); Pose[I].SetScale3D(FVector(SeatSize)); }
		// How full she is can be seen from far away. While she is shut for good it lies on the steps.
		const bool bGone = Playing("KnockedOut") > Spilled || (Playing("Revive") >= 0.f && Playing("Revive") < Back) || (Vault < 1.f && FClam::Pile < 0) || FClam::Pile == 0;
		const int32 High = FClam::Pile > 0 ? FClam::Pile : FMath::Clamp(FMath::CeilToInt(4.f * Vault / FMath::Max(Space(), 1.f)), 1, 4);
		static const FName Piles[] = { "CL_Pile_1", "CL_Pile_2", "CL_Pile_3", "CL_Pile_4" };
		for (int32 i = 0; i < 4; ++i) Show(Piles[i], !bGone && i + 1 == High);
		if (bGone) Show("CL_Glow", false); // the light through the crack comes from her savings
		// The stars on the fountain run down all the time. After 1.05 m the next one is exactly where this one was.
		Runs = FMath::Fmod(Runs + Dt * 130.f, 105.f);
		if (const int32 I = Piece("S6_Stars"); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, -Runs));
		// The wheel on the vault door turns as long as there is something to earn interest on.
		if (Vault >= 1.f && !T.IsKnockedOut() && !Naps()) Wheel = FMath::Fmod(Wheel + Dt * 40.f, 360.f);
		Turn("S2_Wheel", FQuat(FVector(0.8, 0.6, 0), FMath::DegreesToRadians(-Wheel)));
		// The nightcap goes where her hat is.
		if (Naps()) { Show("CL_Hat", false); Show("S3_Hat", false); }
	}

private:
	/** On her cushion, where the XP lies. */
	FVector Pile() const { const int32 I = Piece("CL_Nod"); return I == INDEX_NONE ? T.GetActorLocation() + FVector(0, 0, 700) : T.Pieces[I].Part->GetComponentTransform().TransformPosition(FVector(0, 295, 190)); }
	bool Naps() const { return C->Special.Sleeps(T); }

	/** The F1 menu plays one of her moves. */
	void Try()
	{
		const int32 I = FMath::Clamp(FClam::Move, 0, (int32)UE_ARRAY_COUNT(MoveNames) - 1);
		const FName Name = MoveNames[I];
		StopMove("KnockedOut");
		if (!MoveSounds[I].IsNone()) R.Noise(MoveSounds[I], T.GetActorLocation());
		if (I < 3) { Loop(Name); TriesUntil = Now() + 5.0; }
		else Play(Name, 1.f, Name == FName("Revive") ? 0.f : 0.12f);
	}

	/** The highest thing of a tower that shows right now. That doesn't change while a coupon stands on it. */
	double Roof(const ATowerActor& O)
	{
		const int32 Tiers = O.Index * 100 + O.Tier[0] * 10 + O.Tier[1];
		if (const double* Is = Roofs.Find(Tiers)) return *Is;
		double Top = O.GetActorLocation().Z + 400.;
		for (const ATowerActor::FPiece& P : O.Pieces) if (const UPrimitiveComponent* X = Cast<UPrimitiveComponent>(P.Part.Get()); X && X->IsVisible()) Top = FMath::Max(Top, X->Bounds.Origin.Z + X->Bounds.BoxExtent.Z);
		return Roofs.Add(Tiers, Top);
	}

	/** On foot, close to her, and the closest of them to the tank. */
	const FSurfer* First(float Within) const
	{
		const FSurfer* Best = nullptr;
		float Least = UE_BIG_NUMBER;
		C->Near(Here(), Within, [&](FSurfer& S) { const float V = C->LeftToTank(S); if (OnFoot(S) && V < Least) { Least = V; Best = &S; } });
		return Best;
	}

	const FSurfer* Strongest(const FVector2f& From, float Within) const
	{
		const FSurfer* Best = nullptr;
		C->Near(From, Within, [&](FSurfer& S) { if (OnFoot(S) && S.Mood != ESurferMood::Held && (!Best || S.Health > Best->Health)) Best = &S; });
		return Best;
	}

	void Shut()
	{
		const FSurfer* S = Find(SnapId);
		if (!S || FVector::Dist2D(S->Pos, T.GetActorLocation()) > Cm("SnapReach") + 300.f) S = First(Cm("SnapReach") + 300.f);
		if (!S) return;
		const FVector At = S->Pos;
		for (FSurfer* O : C->Gather(S->Flat(), Cm("SplashRadius"))) if (OnFoot(*O)) C->Hurt(*O, Hits("Damage"), Me());
		R.Fx()->Ring(At, Cm("SplashRadius"), Pearl, 0.25f); R.Fx()->Foam(At + FVector(0, 0, 70), 0.9f);
		R.Noise("ClamSnap", T.GetActorLocation());
	}

	void Pay()
	{
		if (Vault < 1.f) return;
		const float More = Vault * T.Stat("Interest") * FClam::Interest / 100.f;
		const int32 All = FMath::RoundToInt(Vault + More);
		Books(R).Earned += More;
		Vault = 0.f;
		R.Xp += All;
		R.News.XpEarned += All;
		R.News.XpGained = C->Clock();
		Play("PayOut");
		R.Noise("ClamPay", T.GetActorLocation(), 1.2f);
		Sack = Pays; SackXp = All;
	}

	void ThrowSack()
	{
		if (!R.Car()) return;
		FThrown P;
		P.Piece = "Xp_Sack"; P.From = Spot("CL_Hand_R"); P.To = R.Car()->GetActorLocation(); P.Flight = 0.8f; P.Arch = 450.f; P.Spin = 200.f; P.Size = FMath::Clamp(SackXp / 100.f, 1.2f, 3.f);
		P.Follow = [this](FVector& Out) { if (!R.Car()) return false; Out = R.Car()->GetActorLocation(); return true; };
		P.Land = [this](const FVector& Hit) { R.Fx()->Burst(Hit + FVector(0, 0, 100), 16, 1.f, Star, Brass, 0.6f); R.Noise2D("XpPickup"); };
		Throw(MoveTemp(P));
	}

	/** Once per wave for the whole map, the tower with the fewest upgrades gets one for free. */
	void Dividend(bool bAsked)
	{
		const float Most = T.Stat("DividendMost");
		if (Most <= 0.f || (!bAsked && Books(R).Dividend == R.Wave())) return;
		ATowerActor* Best = nullptr;
		for (const TObjectPtr<ATowerActor>& O : R.AllTowers())
		{
			if (!O || O->bFree || O->IsKnockedOut() || (Best && O->Tier[0] + O->Tier[1] >= Best->Tier[0] + Best->Tier[1])) continue;
			// The player picks the path, so both have to be cheap enough.
			bool bAny = false, bCheap = true;
			for (int32 Path = 0; Path < 2; ++Path) if (O->CanUpgrade(Path)) { bAny = true; bCheap &= O->Price(Path) <= Most; }
			if (bAny && bCheap) Best = O.Get();
		}
		if (!Best) return;
		Books(R).Dividend = R.Wave();
		Best->bFree = true;
		R.TowerReady(*Best);
		R.Noise("ClamDividend", T.GetActorLocation(), 1.4f);
	}

	void Rain()
	{
		ATowerActor* O = Wet.Get();
		if (!O || !O->IsKnockedOut())
		{
			Wet = nullptr;
			for (const TObjectPtr<ATowerActor>& X : R.AllTowers()) if (X && X->IsKnockedOut() && FVector::Dist2D(X->GetActorLocation(), T.GetActorLocation()) < Cm("RainyRadius")) { Wet = X.Get(); WetSince = Now(); break; }
			return;
		}
		if (Now() - WetSince < RainWait) return;
		bHelped = true;
		Wet = nullptr;
		O->Repair();
		R.LinkTowers();
		R.Fx()->Confetti(O->GetActorLocation() + FVector(0, 0, 1200), 20);
		R.Noise("ClamRain", O->GetActorLocation());
	}

	void Hunt(float Dt)
	{
		Its.Time += Dt;
		FSurfer* S = Find(Its.Id);
		if (Its.Bite >= 0.f)
		{
			const float Was = Its.Bite;
			Its.Bite += Dt;
			if (Was < Bites && Its.Bite >= Bites && S)
			{
				const FVector2f At = S->Flat();
				const FVector P = S->Pos;
				C->Hurt(*S, Hits("SharkDamage", 1500.f), Me());
				const int32 Xp = FMath::RoundToInt(T.Stat("SharkXp"));
				R.Xp += Xp; R.News.XpEarned += Xp;
				R.Fx()->Foam(P + FVector(0, 0, 100), 1.2f);
				R.Noise("ClamBite", P);
				// The men with the hand truck.
				int32 Men = FMath::RoundToInt(T.Stat("RepoCount"));
				if (Men > 0)
				{
					TArray<FSurfer*> Close = C->Gather(At, RepoReach);
					Close.Sort([&At](const FSurfer& X, const FSurfer& Y) { return FVector2f::DistSquared(X.Flat(), At) < FVector2f::DistSquared(Y.Flat(), At); });
					for (FSurfer* O : Close) if (Men > 0 && OnFoot(*O)) { --Men; C->Wear(*O, T.Stat("RepoTaken"), T.Stat("RepoSeconds"), true); R.Fx()->Burst(O->Pos + FVector(0, 0, 160), 5, 0.6f, Steel, White); }
					R.Noise("ClamRepo", P);
				}
			}
			if (Its.Bite > 1.4f) Its.bOut = false;
			return;
		}
		if (!S || Its.Time > GivesUp) { Its.bOut = false; return; }
		const FVector2f D = S->Flat() - FVector2f(Its.At.X, Its.At.Y);
		const float Left = D.Size();
		Its.Yaw = YawOf(D);
		// His brother in the window bites along.
		if (Left < Arm * FMath::Max(S->Size, 1.f)) { Its.Bite = 0.f; Play("Shark_Bite"); Play("Laugh"); return; }
		const FVector2f By = D / Left * FMath::Min(SharkRuns * Dt, Left);
		Its.At.X += By.X; Its.At.Y += By.Y;
		Its.Steps += FMath::Min(By.Size() / Stride, MostSteps * Dt);
		Its.At.Z = FMath::FInterpTo(Its.At.Z, double(C->Ground(FVector2f(Its.At.X, Its.At.Y), Its.At.Z)), double(Dt), 14.);
	}

	struct FSharkOut { bool bOut = false; int32 Id = INDEX_NONE; FVector At = FVector::ZeroVector; float Yaw = 0.f, Time = 0.f, Bite = -1.f, Steps = 0.f; FPropMemo Memo; };
	struct FWrap { int32 Id = INDEX_NONE; double Until = 0; };
	float Vault = 0.f, Snap = -1.f, Sack = -1.f, SackXp = 0.f;
	float SeatSize = 1.f, Runs = 0.f, Wheel = 0.f;
	FVector Seat = FVector::ZeroVector;
	int32 SnapId = INDEX_NONE;
	bool bFought = false, bHelped = false, bShut = false;
	double TriesUntil = 0;
	TArray<FWrap> Wraps;
	TMap<int32, double> Roofs;
	TWeakObjectPtr<ATowerActor> Wet;
	double WetSince = 0;
	FSharkOut Its;
};

static TArray<FClamAct*> BanksOf(const ARoundGame& Round)
{
	TArray<FClamAct*> List;
	for (FShoreAct* A : FShore::All(Round)) if (A->Tower().Info->Name == "Bank") List.Add(static_cast<FClamAct*>(A));
	return List;
}

float FClam::Saved(const ARoundGame& Round) { return Books(Round).Saved; }
float FClam::Earned(const ARoundGame& Round) { return Books(Round).Earned; }

bool FClam::Takes(ARoundGame& Round, const FVector& At, float& Xp)
{
	for (FClamAct* Bank : BanksOf(Round)) if (Xp > 0.f) Xp -= Bank->Save(At, Xp);
	return Xp <= 0.01f;
}

TArray<FString> FClam::Moves()
{
	return { TEXT("Asleep"), TEXT("Shut, with a peek"), TEXT("Laugh"), TEXT("Collect"), TEXT("Snap"), TEXT("Pay out"), TEXT("Shut"), TEXT("Open"), TEXT("Knocked out"), TEXT("Back on her feet"), TEXT("The shark bites") };
}

int32 FClam::Purse(const ARoundGame& Round)
{
	if (!bCredit || Round.Xp < 0) return Round.Xp;
	float Credit = 0.f;
	for (const FClamAct* Bank : BanksOf(Round)) if (!Bank->Tower().IsKnockedOut()) Credit = FMath::Max(Credit, Bank->Tower().Stat("CreditMost"));
	return Round.Xp + FMath::RoundToInt(Credit);
}

int32 FClam::Price(const ATowerActor& Tower, int32 Usual)
{
	if (!Tower.Game() || Tower.Index == INDEX_NONE) return Usual;
	float Off = 0.f;
	for (const FClamAct* Bank : BanksOf(*Tower.Game())) if (Bank->Helps(Tower)) Off = FMath::Max(Off, Bank->Tower().Stat("CouponShare"));
	return FMath::CeilToInt(Usual * (1.f - Off));
}

TSharedPtr<FTowerAct> MakeClam(ATowerActor& Tower) { return MakeShared<FClamAct>(Tower); }
