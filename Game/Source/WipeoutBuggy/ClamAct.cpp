// Clamantha, the bank. She picks up the XP you leave behind and pays it back with interest, and later a shark collects the rest. Follows docs/new-towers.md.
#include "ClamAct.h"
#include "BuggyPawn.h"
#include "Components/TextRenderComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Pearl(0.86f, 0.76f, 0.68f), Rose(0.8f, 0.46f, 0.44f), Mist(0.6f, 0.78f, 0.66f), Brass(0.78f, 0.46f, 0.09f), Velvet(0.34f, 0.01f, 0.03f), Marble(0.8f, 0.78f, 0.74f), Black(0.02f, 0.02f, 0.025f), Star(1.f, 0.72f, 0.1f), Suit(0.05f, 0.06f, 0.1f), Gray(0.24f, 0.29f, 0.35f), White(0.92f, 0.9f, 0.84f), Steel(0.3f, 0.34f, 0.38f);

	const FToy Coin("Clam_Star", { { TEXT("Sphere"), Star, FVector::ZeroVector, FVector(60, 60, 60), FRotator::ZeroRotator, 1.5f } });
	const FToy Sack("Xp_Sack", { { TEXT("Sphere"), Brass, FVector(0, 0, 40), FVector(110, 110, 100) }, { TEXT("Cone"), Brass, FVector(0, 0, 100), FVector(60, 60, 60) }, { TEXT("Sphere"), Star, FVector(0, 46, 45), FVector(46, 20, 46), FRotator::ZeroRotator, 1.f } });
	const FToy Shark("Loan_Shark", { { TEXT("Cylinder"), Suit, FVector(0, 0, 120), FVector(120, 90, 240) }, { TEXT("Sphere"), Gray, FVector(0, 25, 290), FVector(150, 230, 150) }, { TEXT("Sphere"), White, FVector(0, 60, 262), FVector(120, 150, 80) }, { TEXT("Cone"), Gray, FVector(0, -30, 390), FVector(30, 100, 110) }, { TEXT("Cube"), Brass, FVector(105, 40, 100), FVector(30, 110, 80) },
		{ TEXT("Sphere"), Black, FVector(62, 60, 320), FVector(22, 22, 26) }, { TEXT("Sphere"), Black, FVector(-62, 60, 320), FVector(22, 22, 26) }, { TEXT("Sphere"), Star, FVector(20, 128, 262), FVector(20, 14, 26), FRotator::ZeroRotator, 1.f } });
	const FToy Contract("Contract", { { TEXT("Cube"), White, FVector(0, 0, 0), FVector(170, 8, 260) }, { TEXT("Cube"), Black, FVector(0, 5, 50), FVector(120, 4, 14) }, { TEXT("Cube"), Black, FVector(0, 5, 15), FVector(120, 4, 14) }, { TEXT("Cylinder"), Velvet, FVector(40, 6, -80), FVector(56, 56, 8), FRotator(0, 0, 90) } });
	const FToy Coupon("Coupon", { { TEXT("Cube"), Star, FVector::ZeroVector, FVector(150, 12, 90), FRotator::ZeroRotator, 0.4f }, { TEXT("Cube"), Velvet, FVector(0, 7, 0), FVector(110, 4, 20) } });
	const FToy Pile1("Pile_1", { { TEXT("Sphere"), Star, FVector(0, 0, 10), FVector(160, 130, 60), FRotator::ZeroRotator, 0.8f } });
	const FToy Pile2("Pile_2", { { TEXT("Sphere"), Star, FVector(0, 0, 20), FVector(280, 220, 110), FRotator::ZeroRotator, 0.9f } });
	const FToy Pile3("Pile_3", { { TEXT("Sphere"), Star, FVector(0, 0, 30), FVector(420, 320, 180), FRotator::ZeroRotator, 1.f }, { TEXT("Cone"), Star, FVector(0, 0, 130), FVector(200, 180, 110), FRotator::ZeroRotator, 1.f } });
	const FToy Pile4("Pile_4", { { TEXT("Sphere"), Star, FVector(0, 0, 40), FVector(560, 420, 240), FRotator::ZeroRotator, 1.2f }, { TEXT("Cone"), Star, FVector(0, 0, 190), FVector(320, 280, 190), FRotator::ZeroRotator, 1.2f } });

	/** Waits so long before she pays out again, and repairs a tower so long after it was knocked out. */
	constexpr float PayRest = 5.f, RainWait = 10.f;
	/** The shell is shut so long after the move began, and the shark's briefcase too. */
	constexpr float Shuts = 0.25f, Bites = 0.6f;
	/** The shark runs in cm a second, bites from here, and gives up after so many seconds. */
	constexpr float SharkRuns = 2200.f, Arm = 260.f, GivesUp = 8.f;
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
		if (IsPlain()) Dress();
		Girth = 560.f;
		Loop("Idle");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		Play(bOut ? "KnockedOut" : "Revive");
		R.Noise(bOut ? "ClamOut" : "ClamVoice", T.GetActorLocation());
		if (!bOut) return;
		Snap = -1.f; Its.bOut = false;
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
		P.Piece = "Clam_Star"; P.From = At; P.To = Mouth(); P.Flight = 0.5f + float(FVector::Dist(At, P.To)) / 6000.f; P.Arch = 300.f;
		Throw(MoveTemp(P));
		if (T.Every("collect", 1.2f)) { Play("Collect"); R.Noise("ClamCollect", T.GetActorLocation()); }
		return X;
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		if (Wants("Fill")) { Vault = Space(); R.Noise("ClamCollect", T.GetActorLocation()); }
		if (Wants("Pay")) Pay();

		// ---- when a wave is over
		const bool bFights = R.GetPhase() == ERoundPhase::Fighting, bNow = Wants("Moment");
		if (bFights && !bFought) bHelped = false; // a new wave, a new rainy day
		if ((!bFights && bFought && !R.IsOver()) || (bNow && T.Stat("DividendMost") > 0.f)) { Pay(); Dividend(bNow); }
		bFought = bFights;
		if (!bFights) { Its.bOut = false; Loop("Closed"); return; }
		Loop("Idle");

		// ---- not so close to the counter
		if (Snap >= 0.f)
		{
			const float Was = Snap;
			Snap += Dt;
			if (Was < Shuts && Snap >= Shuts) Shut();
			if (Snap > 0.7f) Snap = -1.f;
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
				P.Piece = "Contract"; P.From = T.GetActorLocation() + FVector(0, 0, 1500); P.To = S->Pos; P.Flight = 0.9f; P.Arch = 700.f; P.Spin = 260.f; P.Size = S->Info->bBoss ? 2.5f : 1.4f;
				P.Follow = [this, Id](FVector& Out) { const FSurfer* On = Find(Id); if (On) Out = On->Pos + FVector(0, 0, 120); return On != nullptr; };
				P.Land = [this, Id](const FVector& Hit)
				{
					FSurfer* On = Find(Id);
					if (!On) return;
					C->Hurt(*On, On->MaxHealth * T.Stat(On->Info->bBoss ? "TakeBossShare" : "TakeShare") * FShore::Hits / 100.f, Me());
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
		// How full she is can be seen from far away.
		static const FName Piles[] = { "Pile_1", "Pile_2", "Pile_3", "Pile_4" };
		const float Full = Vault / FMath::Max(Space(), 1.f), Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		if (Vault >= 1.f) FToy::Put(Art, Piles[FMath::Clamp(FMath::FloorToInt(Full * 4.f), 0, 3)], FTransform(T.GetActorRotation(), Mouth() - FVector(0, 0, 90)));
		if (Its.bOut) FToy::Put(Art, "Loan_Shark", Stand(Its.At, Its.Yaw), Its.Bite >= 0.f ? "Shark_Bite" : "Walk", Its.Bite >= 0.f ? Its.Bite : Sec, &Its.Memo, Its.Bite >= 0.f ? 0.f : 8.f * FMath::Sin(Sec * 16.f));
		// A sticker on the roof of everybody who gets something off.
		if (T.Stat("CouponShare") > 0.f && !T.IsKnockedOut() && (R.IsBuilding() || R.GetPhase() == ERoundPhase::Ready))
			for (const TObjectPtr<ATowerActor>& O : R.AllTowers()) if (O && O.Get() != &T && Helps(*O)) FToy::Put(Art, "Coupon", Stand(O->GetActorLocation() + FVector(0, 0, 2000 + 30 * FMath::Sin(Sec * 2.f)), Sec * 40.f, 1.6f));
	}

	float Space() const { return T.Stat("VaultMost") * FClam::Room / 100.f; }
	virtual float Savings() const override { return Vault; }
	virtual void PutBack(float Xp) override { Vault = FMath::Clamp(Xp, 0.f, Space()); }
	/** Whether this tower is close enough for a coupon. */
	bool Helps(const ATowerActor& O) const { return !T.IsKnockedOut() && &O != &T && T.Stat("CouponShare") > 0.f && FVector::Dist2D(O.GetActorLocation(), T.GetActorLocation()) < Cm("CouponRadius"); }

protected:
	virtual void Shape(float Dt) override
	{
		Beat(Dt);
		if (!Lid) return;
		const float Closed = FMath::Max(Sunk, Snap >= 0.f ? (Snap < Shuts ? Snap / Shuts : FMath::Max(1.f - (Snap - Shuts) / 0.4f, 0.f)) : 0.f), Pays = FMath::Sin(Bump * PI);
		const float Rests = R.GetPhase() == ERoundPhase::Fighting ? 1.f : 0.45f;
		Lid->SetRelativeRotation(Gaze(0.f, -(4.f + (A >= 3 ? 62.f : 44.f) * Rests * (1.f - Closed) + 14.f * Pays + 2.f * FMath::Sin(Clock * 1.4f))).Rotator());
		Face->SetRelativeScale3D(FVector(1, 1, FMath::Max(1.f - Closed, 0.02f)));
		for (int32 i = 0; i < Gloves.Num(); ++i) Gloves[i]->SetRelativeRotation(Gaze(0.f, 30.f + 14.f * FMath::Sin(Clock * 1.1f + i * 2.f) + 50.f * Pays - 60.f * Sunk).Rotator());
	}

private:
	FVector Mouth() const { return T.GetActorLocation() + T.GetActorRightVector() * 60. + FVector(0, 0, 560); }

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
		Play("PayOut"); Nudge(1.f);
		R.Noise("ClamPay", T.GetActorLocation(), 1.2f);
		if (!R.Car()) return;
		// It's already yours. The sack is only for show.
		FThrown P;
		P.Piece = "Xp_Sack"; P.From = Mouth(); P.To = R.Car()->GetActorLocation(); P.Flight = 0.8f; P.Arch = 450.f; P.Spin = 200.f; P.Size = FMath::Clamp(All / 150.f, 0.8f, 2.2f);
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
		if (Left < Arm * FMath::Max(S->Size, 1.f)) { Its.Bite = 0.f; Play("Shark_Bite"); return; }
		const FVector2f By = D / Left * FMath::Min(SharkRuns * Dt, Left);
		Its.At.X += By.X; Its.At.Y += By.Y;
		Its.At.Z = FMath::FInterpTo(Its.At.Z, double(C->Ground(FVector2f(Its.At.X, Its.At.Y), Its.At.Z)), double(Dt), 14.);
	}

	// ---------------------------------------------------------------- until her model is there

	void Add(bool bShark, int32 From, UStaticMeshComponent* Part, int32 To = 7) { Extras.Add({ Part, From, To, bShark }); }

	void Dress()
	{
		if (!Lid)
		{
			USceneComponent* Root = Joint(T.GetRootComponent(), FVector::ZeroVector);
			for (int32 i = 0; i < 3; ++i) Put(Root, TEXT("Cube"), Marble, FVector(0, 0, 35 + i * 70), FVector(900 - i * 130, 860 - i * 130, 70));
			for (const float X : { -330.f, 330.f })
			{
				Add(true, 0, Put(Root, TEXT("Cylinder"), Marble, FVector(X, 180, 400), FVector(90, 90, 400)), 3);
				Add(true, 3, Put(Root, TEXT("Cylinder"), Black, FVector(X, 180, 400), FVector(100, 100, 400)));
			}
			Write(Root, TEXT("BANK"), FVector(0, 435, 45), 60.f, FColor(190, 120, 30));
			// The lower half with a red cushion, and the upper half that opens and shuts.
			Put(Root, TEXT("Sphere"), Pearl, FVector(0, 0, 400), FVector(1050, 800, 330)); Put(Root, TEXT("Sphere"), Velvet, FVector(0, 30, 470), FVector(850, 640, 230));
			Lid = Joint(Root, FVector(0, -340, 500));
			Upper = Put(Lid, TEXT("Sphere"), Pearl, FVector(0, 370, 60), FVector(1080, 820, 300));
			for (int32 i = -2; i <= 2; ++i) Put(Lid, TEXT("Sphere"), i % 2 ? Rose : Mist, FVector(i * 190, 390, 100), FVector(130, 720, 250));
			for (int32 i = -2; i <= 2; ++i) Put(Lid, TEXT("Sphere"), Brass, FVector(i * 150, -20, 30), FVector(130, 130, 130)); // the hairdo
			Put(Lid, TEXT("Cylinder"), Black, FVector(150, 300, 235), FVector(210, 210, 26)); Put(Lid, TEXT("Cylinder"), Black, FVector(150, 300, 275), FVector(120, 120, 70));
			Face = Joint(Root, FVector(0, 80, 580));
			Eyes(Face, FVector(0, 60, 90), 130.f, 170.f);
			for (const float X : { -470.f, 470.f })
			{
				USceneComponent* Glove = Joint(Root, FVector(X, 100, 520));
				Gloves.Add(Glove);
				Put(Glove, TEXT("Cylinder"), White, FVector(0, 0, -130), FVector(50, 50, 260)); Put(Glove, TEXT("Sphere"), White, FVector(0, 0, -280), FVector(110, 80, 120));
			}
			for (int32 i = 0; i < 4; ++i) Add(false, 1, Put(Root, TEXT("Cylinder"), White, FVector(i % 2 ? 560 : -560, i / 2 ? 200 : -200, 560), FVector(34, 34, 520), FRotator(i % 2 ? -50 : 50, 0, 0)));
			Add(false, 2, Put(Root, TEXT("Cylinder"), Steel, FVector(-560, -60, 420), FVector(420, 420, 70), FRotator(90, 0, 0)));
			for (int32 i = -2; i <= 2; ++i) Add(false, 3, Put(Root, TEXT("Cube"), Star, FVector(i * 230, -430, 1050 - FMath::Abs(i) * 90), FVector(300, 20, 460), FRotator(-i * 16, 0, 0)));
			Add(false, 4, Put(Root, TEXT("Cube"), Rose, FVector(560, -120, 420), FVector(260, 300, 500))); Add(false, 4, Put(Root, TEXT("Cube"), White, FVector(560, 60, 350), FVector(120, 10, 560)));
			Add(false, 5, Put(Root, TEXT("Cone"), Mist, FVector(-330, -260, 1350), FVector(520, 520, 260), FRotator(180, 0, 0)));
			for (int32 i = 0; i < 3; ++i) { Add(false, 6, Put(Root, TEXT("Cylinder"), Star, FVector(0, -300, 1250 + i * 430), FVector(90, 90, 430))); Add(false, 6, Put(Root, TEXT("Sphere"), Pearl, FVector(0, -300, 1450 + i * 430), FVector(900 - i * 220, 900 - i * 220, 130))); }
			Add(true, 1, Put(Root, TEXT("Cube"), White, FVector(-200, 480, 60), FVector(180, 420, 10), FRotator(0, 0, 14)));
			Add(true, 2, Put(Root, TEXT("Cube"), Steel, FVector(330, 235, 330), FVector(120, 40, 170)));
			Add(true, 3, Put(Root, TEXT("Sphere"), Gray, FVector(520, 60, 640), FVector(210, 330, 200))); Add(true, 3, Put(Root, TEXT("Cylinder"), Suit, FVector(520, 0, 470), FVector(200, 170, 300)));
			Easy = Write(Root, TEXT("EASY MONEY"), FVector(0, 300, 680), 90.f, FColor(255, 60, 90));
			Add(true, 4, Put(Root, TEXT("Cube"), Velvet, FVector(0, 620, 12), FVector(260, 560, 10)));
			for (const float X : { -420.f, 420.f }) Add(true, 5, Put(Root, TEXT("Sphere"), Star, FVector(X, 420, 150), FVector(170, 200, 240)));
			Add(true, 6, Put(Root, TEXT("Cone"), Black, FVector(0, -400, 1300), FVector(700, 420, 2500)));
		}
		Tint(Upper, A >= 3 ? Star : Pearl);
		Easy->SetVisibility(B >= 3);
		for (const FExtra& E : Extras) { const int32 Tier = E.bShark ? B : A; E.Part->SetVisibility(Tier >= E.From && Tier < E.To); }
	}

	struct FSharkOut { bool bOut = false; int32 Id = INDEX_NONE; FVector At = FVector::ZeroVector; float Yaw = 0.f, Time = 0.f, Bite = -1.f; FPropMemo Memo; };
	struct FExtra { UStaticMeshComponent* Part; int32 From, To; bool bShark; };
	float Vault = 0.f, Snap = -1.f;
	int32 SnapId = INDEX_NONE;
	bool bFought = false, bHelped = false;
	TWeakObjectPtr<ATowerActor> Wet;
	double WetSince = 0;
	FSharkOut Its;
	// Kept alive by the tower.
	USceneComponent* Lid = nullptr, *Face = nullptr;
	UStaticMeshComponent* Upper = nullptr;
	UTextRenderComponent* Easy = nullptr;
	TArray<USceneComponent*> Gloves;
	TArray<FExtra> Extras;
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
