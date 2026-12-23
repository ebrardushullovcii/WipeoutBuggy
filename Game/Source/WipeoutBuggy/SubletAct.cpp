// Sublet, the hermit crab and estate agent. The only tower that leaves its square: he walks to the enemies, hits them, and goes home when nobody is left. Follows docs/new-towers.md.
#include "SubletAct.h"
#include "BuggyPawn.h"
#include "Components/TextRenderComponent.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Mint(0.28f, 0.72f, 0.52f), Crab(0.9f, 0.36f, 0.08f), CrabDark(0.6f, 0.2f, 0.04f), Cream(0.92f, 0.86f, 0.72f), White(0.92f, 0.9f, 0.84f), Navy(0.02f, 0.06f, 0.16f), Teal(0.03f, 0.42f, 0.42f), Wood(0.2f, 0.09f, 0.035f), Sand(0.62f, 0.42f, 0.2f), Coal(1.f, 0.25f, 0.03f), Card(0.45f, 0.27f, 0.12f);

	const FToy Post("Sublet_Sign", { { TEXT("Cube"), Wood, FVector(0, 0, 120), FVector(20, 20, 240) }, { TEXT("Cube"), Cream, FVector(0, 14, 215), FVector(260, 14, 120) } });
	const FToy Pot("Flowerpot", { { TEXT("Cone"), Crab, FVector(0, 0, 40), FVector(95, 95, 110), FRotator(0, 0, 180) }, { TEXT("Sphere"), Mint, FVector(0, 0, 105), FVector(80, 80, 70) }, { TEXT("Sphere"), White, FVector(20, 10, 145), FVector(35, 35, 25) } });
	const FToy Mate("Flatmate", { { TEXT("Sphere"), Crab, FVector(0, 20, 60), FVector(140, 110, 75) }, { TEXT("Sphere"), Mint, FVector(0, -30, 110), FVector(130, 130, 120) }, { TEXT("Sphere"), Crab, FVector(85, 75, 55), FVector(70, 80, 50) }, { TEXT("Sphere"), Crab, FVector(-85, 75, 55), FVector(45, 55, 35) }, { TEXT("Sphere"), White, FVector(22, 65, 115), FVector(24, 24, 28) }, { TEXT("Sphere"), White, FVector(-22, 65, 115), FVector(24, 24, 28) } });
	const FToy Mound("Sublet_Mound", { { TEXT("Sphere"), Sand, FVector::ZeroVector, FVector(780, 780, 330) }, { TEXT("Sphere"), Sand, FVector(220, 130, 0), FVector(420, 420, 220) }, { TEXT("Sphere"), Sand, FVector(-240, -90, 0), FVector(460, 460, 240) } });

	/** Metres per second faster while he follows you, how often he looks for somebody new, and the highest step he climbs in cm. */
	constexpr float Hurries = 1.4f, LooksEvery = 0.7f, Climbs = 210.f;
	/** After following you he does his own thing for so long. */
	constexpr float KeysRest = 15.f;
	/** The claw or the house comes down so long after the move began. */
	constexpr float Lands = 0.35f;
	/** Seconds into a delivery: he is gone, he comes out, and it is over. */
	constexpr float Sinks = 1.f, Bursts = 1.6f, Shipped = 2.2f;
	constexpr int32 ShipCrowd = 6, HotelCrowd = 4;
	constexpr float MatePace = 13.f, MateEvery = 1.5f, CheckIn = 0.4f;

	struct FGuest { int32 Id = 0; FVector From = FVector::ZeroVector; double In = 0, Out = 0; };
	struct FMate { FVector At = FVector::ZeroVector, To = FVector::ZeroVector; float Yaw = 0.f, Wait = 0.f, Look = 0.f; bool bGoes = false; FPropMemo Memo; };
}

class FSubletAct : public FShoreAct
{
public:
	using FShoreAct::FShoreAct;

	virtual void Begin() override
	{
		FShoreAct::Begin();
		Home = T.GetActorTransform();
		At = Home.GetLocation(); Yaw = T.GetActorRotation().Yaw;
		bStands = true;
	}

	virtual void End() override
	{
		// Nobody stays in a hotel that isn't there.
		CheckOut(true);
		FShoreAct::End();
	}

	virtual void TiersChanged() override
	{
		if (IsPlain()) Dress();
		Girth = 560.f;
		T.SetBlock(bAway ? 0.f : 420.f);
		if (!bAway) Loop("Home");
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		Play(bOut ? "KnockedOut" : "Revive");
		R.Noise(bOut ? "SubletOut" : "SubletVoice", T.GetActorLocation());
		if (!bOut) return;
		if (Ship >= 0.f) { Ship = -1.f; T.SetActorHiddenInGame(false); T.SetActorLocationAndRotation(At, FRotator(0, Yaw, 0)); }
		CheckOut(true);
		FollowUntil = 0; Way.Reset(); Slam = -1.f; bWalks = false;
	}

	virtual FVector Middle() const override { return bStands ? Home.GetLocation() : T.GetActorLocation(); }
	virtual FVector2f Beside(int32 Road) const override { return bAway && Near.IsValidIndex(Road) ? Near[Road] : T.Site->Near[Road]; }

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		if (Ship >= 0.f) { Deliver(Dt); return; }
		const float Leash = Reach() * FSublet::Lease / 100.f;
		const FVector2f Door(Home.GetLocation().X, Home.GetLocation().Y);
		const ABuggyPawn* Car = R.Car();
		if (Wants("Home")) { FollowUntil = 0; HomeUntil = Now() + 8.0; Prey = INDEX_NONE; Way.Reset(); }
		const bool bFollows = Car && Now() < FollowUntil && FVector::Dist2D(Car->GetActorLocation(), Home.GetLocation()) < Leash * 1.6f;
		const float Harder = 1.f + (bFollows ? T.Stat("FollowDamage") : 0.f);

		// ---- where to
		if (T.Every("look", LooksEvery) || (!bFollows && bFollowed))
		{
			bFollowed = bFollows;
			if (bFollows) Go(Car->GetActorLocation());
			else
			{
				Prey = INDEX_NONE;
				if (Now() >= HomeUntil) if (const FSurfer* S = Choose(Door, Leash)) { Prey = S->Id; if (!Go(S->Pos)) { NotNow.Add(S->Id, Now() + 4.0); Prey = INDEX_NONE; } }
				if (Prey == INDEX_NONE) Go(Home.GetLocation());
			}
			for (auto It = NotNow.CreateIterator(); It; ++It) if (Now() > It.Value()) It.RemoveCurrent();
			for (auto It = Rolled.CreateIterator(); It; ++It) if (Now() > It.Value()) It.RemoveCurrent();
		}
		const bool bHomeward = !bFollows && Prey == INDEX_NONE;
		const float Stops = bHomeward ? 15.f : bFollows ? 450.f : Cm("SplashRadius") * 0.5f;
		// He stands still for a blow.
		if (Slam >= 0.f && Slam < 0.6f) bWalks = false;
		else Walk(Dt, Stops, T.Stat("WalkSpeed") * 100.f * FSublet::Pace / 100.f * (bFollows ? Hurries : 1.f), bHomeward);

		// ---- running people over on the way
		if (bWalks && T.Stat("RollDamage") > 0.f)
			for (FSurfer* S : C->Gather(Here(), Cm("RollRadius")))
			{
				if (!OnFoot(*S) || Now() < Rolled.FindRef(S->Id)) continue;
				Rolled.Add(S->Id, Now() + 1.0);
				C->Hurt(*S, Hits("RollDamage") * Harder, Me());
				if (!S->bDead) C->Push(*S, 2.f, S->Flat() - Here(), T.Index);
				if (T.Every("bump", 0.2f)) { R.Fx()->Foam(S->Pos + FVector(0, 0, 80), 0.5f); R.Noise("SubletRoll", S->Pos); }
			}

		// ---- the claw, or the whole house
		if (Slam >= 0.f)
		{
			const float Was = Slam;
			Slam += Dt;
			if (Was < Lands && Slam >= Lands) Smash(Harder);
			if (Slam > 1.f) Slam = -1.f;
		}
		else if (T.Cooldown <= 0.f)
		{
			bool bAny = false;
			C->Near(Here(), Cm("SplashRadius"), [&](FSurfer& S) { bAny |= OnFoot(S); });
			if (bAny) { Rest(); Slam = 0.f; Play(A >= 3 ? "Sit" : "Slam"); Nudge(); }
		}

		// ---- from the balcony
		if (T.Stat("PotEvery") > 0.f && Due("pot", T.Stat("PotEvery"))) ThrowPot(Harder);

		// ---- the hotel
		const bool bNow = Wants("Moment");
		if (T.Stat("HotelEvery") > 0.f)
		{
			int32 N = 0;
			C->Near(Here(), 1200.f, [&](FSurfer& S) { N += OnFoot(S) && !S.Info->bBoss; });
			if (N > (bNow ? 0 : HotelCrowd) && (bNow || Due("hotel", T.Stat("HotelEvery")))) Welcome();
		}
		CheckOut(false);

		// ---- flatmates
		Roommates(Dt, Door, Leash);

		// ---- a parcel for the thickest crowd
		if (T.Stat("ShipEvery") > 0.f && !bFollows && Guests.IsEmpty() && C->Alive() > (bNow ? 0 : ShipCrowd) && (bNow || Due("ship", T.Stat("ShipEvery"))))
		{
			TArray<FVector> Taken;
			for (const FShoreAct* O : FShore::All(R)) if (O != this && O->Tower().Info->Name == "HermitCrab") Taken.Add(O->Tower().GetActorLocation());
			FVector To;
			float Z;
			if (Cluster(FVector2f(R.Map().Tank.X, R.Map().Tank.Y), 60000.f, Cm("ShipRadius"), 14, To, Taken) && FShore::CanStand(R, FVector2f(To.X, To.Y), To.Z + 60.f, Z))
			{
				ShipTo = FVector(To.X, To.Y, Z);
				Ship = 0.f; Slam = -1.f; bWalks = false; Prey = INDEX_NONE; Way.Reset();
				Leave();
				Play("Ship"); R.Noise("SubletTape", T.GetActorLocation());
			}
		}
		if (bAway && T.Every("talk", 16.f)) R.Noise("SubletVoice", T.GetActorLocation() + FVector(0, 0, 900));
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const bool bAsked = Wants("Follow");
		if (!bAsked && (FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) > Cm("FollowReach") || !C->Alive())) return;
		const float Long = T.Stat("FollowSeconds") * FSublet::Keys / 100.f;
		if (!bAsked && !T.Every("keys", Long + KeysRest)) return;
		FollowUntil = Now() + Long; HomeUntil = 0;
		++FSublet::Follows;
		R.Noise("SubletKeys", T.GetActorLocation());
		R.Fx()->Ring(Car.GetActorLocation(), 500.f, Mint, 0.5f);
	}

	virtual void Draw(FPropArt& Art) override
	{
		if (bAway) FToy::Put(Art, "Sublet_Sign", FTransform(Home.GetRotation(), Home.GetLocation()));
		if (Ship >= Sinks * 0.8f) FToy::Put(Art, "Sublet_Mound", Stand(ShipTo, 0.f, Ship < Bursts ? 0.25f + 0.75f * (Ship - Sinks * 0.8f) / (Bursts - Sinks * 0.8f) : FMath::Max((Shipped - Ship) / (Shipped - Bursts), 0.02f)));
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		if (!T.IsKnockedOut()) for (FMate& M : Mates) FToy::Put(Art, "Flatmate", Stand(M.At, M.Yaw), M.bGoes ? "Walk" : M.Wait > MateEvery - 0.5f ? "Pinch" : "Idle", Sec + M.Look, &M.Memo, M.bGoes ? 9.f * FMath::Sin((Sec + M.Look) * 17.f) : 0.f);
		if (!FSublet::bWay) return;
		R.Fx()->Disc(Home.GetLocation(), Reach() * FSublet::Lease / 100.f, Mint, 0.14f);
		FVector From = T.GetActorLocation() + FVector(0, 0, 120);
		for (int32 i = Step; i < Way.Num(); ++i) { const FVector To = Way[i] + FVector(0, 0, 120); R.Fx()->Beam(From, To, 26.f, Mint, 1.5f); From = To; }
	}

protected:
	virtual void Shape(float Dt) override
	{
		Beat(Dt);
		Up = FMath::FInterpConstantTo(Up, bAway && !T.IsKnockedOut() ? 1.f : 0.f, Dt, 0.8f);
		if (!Body) return;
		const bool bRolls = B >= 3;
		const float Hit = Slam < 0.f ? 0.f : Slam < Lands ? -Slam / Lands : FMath::Max(1.f - (Slam - Lands) / 0.5f, 0.f);
		const float Sits = A >= 3 ? FMath::Max(Hit, 0.f) : 0.f, High = Up * (bRolls ? 0.55f : 1.f);
		// Under his legs is a gate for your car, so the body goes up a long way.
		const float Tall = FMath::Lerp(190.f, 700.f, High * (1.f - Sits * 0.8f)) + 12.f * FMath::Sin(Clock * 2.f) + (bWalks ? 22.f * FMath::Abs(FMath::Sin(Stride)) : 0.f);
		Body->SetRelativeTransform(FTransform(Gaze(0.f, bWalks ? -3.f : 0.f) * FQuat(FVector::RightVector, FMath::DegreesToRadians(bWalks ? 4.f * FMath::Sin(Stride) : 0.f)), FVector(0, 0, Tall * (1.f - Sunk * 0.6f))));
		House->SetRelativeTransform(FTransform(FQuat::Identity, FVector(0, -40, 90 - Sunk * 60.f), FVector(1.f + 0.04f * FMath::Max(A, B))));
		Claw->SetRelativeRotation(Gaze(12.f * Hit, 40.f + (Hit < 0.f ? -Hit * 90.f : Hit * -50.f) - Sunk * 30.f).Rotator());
		Stalks->SetRelativeScale3D(FVector(1, 1, 1.f - Sunk * 0.95f));
		for (int32 i = 0; i < Legs.Num(); ++i)
		{
			// From the body down to a foot on the ground. Three step while the other three stand.
			const float X = i % 2 ? 1.f : -1.f, Row = float(i / 2 - 1), Phase = Stride + (i % 2 ? PI : 0.f) + (i / 2 == 1 ? PI : 0.f);
			const FVector Hip(X * 210., Row * 170., 0.);
			const FVector Foot(X * FMath::Lerp(330.f, 520.f, Up), Row * FMath::Lerp(230.f, 330.f, Up) + (bWalks ? 120.f * FMath::Sin(Phase) : 0.f), -Tall * (1.f - Sunk * 0.6f) + (bWalks ? 90.f * FMath::Max(FMath::Cos(Phase), 0.f) : 0.f));
			const FVector Knee = (Hip + Foot) * 0.5 + FVector(X * 190., 0, 170. + 120. * Up);
			const auto Bone = [](UStaticMeshComponent* S, const FVector& From, const FVector& To, float Thick) { const FVector D = To - From; S->SetRelativeTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, D.GetSafeNormal()), From + D * 0.5, FVector(Thick, Thick, D.Size() / 100.))); };
			Bone(Legs[i].Thigh, Hip, Knee, 0.75f); Bone(Legs[i].Shin, Knee, Foot, 0.55f);
			Legs[i].Shoe->SetRelativeLocation(Foot + FVector(0, 20, 35));
		}
	}

private:
	/** Close to the tank, close to him, and best of all many at once. Two of him don't go for the same crowd. */
	const FSurfer* Choose(const FVector2f& Door, float Leash)
	{
		TArray<FVector> Taken;
		for (const FShoreAct* O : FShore::All(R)) if (O != this && O->Tower().Info->Name == "HermitCrab" && !O->Tower().IsKnockedOut()) Taken.Add(O->Tower().GetActorLocation());
		const FSurfer* Best = nullptr;
		float Least = TNumericLimits<float>::Max();
		for (const FSurfer* S : C->Gather(Door, Leash))
		{
			if (!OnFoot(*S) || S->Mood == ESurferMood::Held || NotNow.Contains(S->Id)) continue;
			int32 N = 0;
			C->Near(S->Flat(), Cm("SplashRadius"), [&N](FSurfer&) { ++N; });
			float V = C->LeftToTank(*S) + 0.8f * FVector2f::Distance(S->Flat(), Here()) / 100.f - 6.f * FMath::Min(N, 12);
			for (const FVector& P : Taken) if (FVector::Dist2D(P, S->Pos) < 1200.) V += 60.f;
			if (V < Least) { Least = V; Best = S; }
		}
		return Best;
	}

	/** Plans the way. False when there is none. */
	bool Go(const FVector& To)
	{
		Step = 0;
		const FVector From = T.GetActorLocation();
		if (FVector::Dist2D(From, To) < 60.) { Way = { To }; return true; }
		if (FShore::Straight(R, From, To, Climbs)) { Way = { To }; return true; }
		if (FShore::FindWay(R, From, To, Climbs, Way)) return true;
		// Home always works. Whoever is stuck somewhere walks straight through.
		Way.Reset();
		if (FVector::Dist2D(To, Home.GetLocation()) < 100.) { Way = { To }; return true; }
		return false;
	}

	/** Steps out of his square, or back into it. */
	void Leave()
	{
		if (bAway) return;
		bAway = true;
		T.SetBlock(0.f); // every car can drive under him
		Play("Rise"); R.Noise("SubletRise", T.GetActorLocation());
	}
	void Arrive()
	{
		if (!bAway) return;
		bAway = false; bWalks = false;
		At = Home.GetLocation(); Yaw = float(Home.Rotator().Yaw);
		T.SetActorLocationAndRotation(At, Home.Rotator());
		T.SetBlock(420.f);
		R.LinkTowers();
		Play("Settle"); Loop("Home");
	}

	void Walk(float Dt, float Stops, float Speed, bool bHomeward)
	{
		bWalks = false;
		while (Step < Way.Num() - 1 && FVector::Dist2D(Way[Step], At) < 80.) ++Step;
		if (!Way.IsValidIndex(Step)) { if (bHomeward && !bAway) return; Loop("Stand"); return; }
		// Whoever he goes to moves on meanwhile.
		if (Step == Way.Num() - 1 && Prey != INDEX_NONE) if (const FSurfer* S = Find(Prey)) if (FVector::Dist2D(S->Pos, Way[Step]) < 900.) Way[Step] = S->Pos;
		const FVector D = (Way[Step] - At) * FVector(1, 1, 0);
		const float Left = D.Size();
		if (Left <= (Step == Way.Num() - 1 ? Stops : 60.f)) { if (bHomeward) Arrive(); else if (bAway) Loop("Stand"); return; }
		Leave();
		const float By = FMath::Min(Speed * Dt, Left);
		At += D.GetSafeNormal() * double(By);
		At.Z = FMath::FInterpTo(At.Z, double(C->Ground(FVector2f(At.X, At.Y), At.Z)), double(Dt), 9.);
		const float Want = YawOf(FVector2f(float(D.X), float(D.Y))) - 90.f; // the art looks along +Y
		Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, Want), -200.f * Dt, 200.f * Dt);
		T.SetActorLocationAndRotation(At, FRotator(0, Yaw, 0));
		bWalks = true; Stride += By / 95.f; FSublet::Walked += By / 100.f;
		Loop(Now() < FollowUntil ? "Follow" : "Walk");
		if (T.Every("step", FMath::Clamp(300.f / FMath::Max(Speed, 1.f), 0.12f, 0.6f))) R.Noise("SubletStep", At);
		Moved();
	}

	/** Towers nearby help each other, and the road he stands on is a different one now. */
	void Moved()
	{
		if (!T.Every("link", 0.5f)) return;
		R.LinkTowers();
		const TArray<FRoad>& Roads = R.Map().Roads;
		Near.SetNum(Roads.Num());
		for (int32 r = 0; r < Roads.Num(); ++r) { const float Along = Roads[r].Closest(Here()); Near[r] = FVector2f(FVector2f::Distance(Roads[r].At(Along), Here()) / 100.f, Along); }
	}

	void Smash(float Harder)
	{
		const float Wide = Cm("SplashRadius"), Damage = Hits("Damage") * Harder;
		for (FSurfer* S : C->Gather(Here(), Wide))
		{
			if (!OnFoot(*S)) continue;
			const float D = Damage * (Light(*S) || S->Info->bBoss ? 1.f : T.Stat("BigDamage", 1.f));
			if (T.Stat("BurnShare") > 0.f) Ignite(*S, D * T.Stat("BurnShare"), T.Stat("BurnSeconds"));
			C->Hurt(*S, D, Me());
		}
		const FVector P = T.GetActorLocation();
		R.Fx()->Ring(P, Wide, T.Stat("BurnShare") > 0.f ? Coal : Mint, 0.35f); R.Fx()->Foam(P + FVector(0, 0, 60), 1.f);
		R.Noise(A >= 3 ? "SubletSits" : "SubletSlam", P);
	}

	void ThrowPot(float Harder)
	{
		// Kites are too high for his claw, but not for two old lobsters.
		const float Far = Cm("PotRange") * FShore::Far / 100.f;
		TArray<FSurfer*> Kites = C->Gather(Here(), Far);
		Kites.RemoveAll([this](const FSurfer* S) { return !C->InAir(*S); });
		FVector To;
		int32 Who = INDEX_NONE;
		if (Kites.Num() && (++Pots % 2 == 0 || !Cluster(Here(), Far, Cm("PotRadius"), 4, To))) { const FSurfer* S = Kites[T.Dice.RandHelper(Kites.Num())]; Who = S->Id; To = S->Pos; }
		else if (!Cluster(Here(), Far, Cm("PotRadius"), 4, To)) return;
		FThrown P;
		P.Piece = "Flowerpot"; P.From = T.GetActorLocation() + FVector(0, 0, 1150); P.To = To;
		P.Flight = 0.7f; P.Arch = 250.f;
		if (Who != INDEX_NONE) P.Follow = [this, Who](FVector& Out) { const FSurfer* S = Find(Who); if (S) Out = S->Pos + FVector(0, 0, 60); return S != nullptr; };
		P.Land = [this, Who, Harder](const FVector& Hit)
		{
			for (FSurfer* S : C->Gather(FVector2f(Hit.X, Hit.Y), Cm("PotRadius"))) if (Who != INDEX_NONE || OnFoot(*S)) C->Hurt(*S, Hits("PotDamage") * Harder, Me());
			R.Fx()->Burst(Hit + FVector(0, 0, 40), 8, 0.7f, Crab, Mint);
			if (T.Every("crash", 0.15f)) R.Noise("SubletPot", Hit);
		};
		Throw(MoveTemp(P));
	}

	// ---------------------------------------------------------------- the hotel

	FVector Lobby() const { return T.GetActorLocation() + T.GetActorRightVector() * 330. + FVector(0, 0, 60); }

	void Welcome()
	{
		int32 Free = FMath::RoundToInt(T.Stat("HotelHolds")) - Guests.Num();
		const float Stay = T.Stat("HotelSeconds");
		for (FSurfer* S : C->Gather(Here(), 1400.f))
		{
			if (Free <= 0) break;
			if (!OnFoot(*S) || S->Info->bBoss || S->Mood == ESurferMood::Fly) continue;
			const FVector From = S->Pos;
			if (!C->Hold(*S, Stay + 6.f, ESurferClip::Cheer, true)) continue;
			Claim(*S);
			--Free;
			FGuest& G = Guests.AddDefaulted_GetRef();
			G.Id = S->Id; G.From = From; G.In = Now();
			G.Out = Now() + Stay + 0.07 * Guests.Num(); // one after the other
			++FSublet::Guests;
		}
		Play("Sit"); R.Noise("SubletHotel", T.GetActorLocation(), 1.2f);
	}

	/** Guests on their way in, inside, and out through the laundry chute at the top. */
	void CheckOut(bool bAll)
	{
		for (int32 i = Guests.Num() - 1; i >= 0; --i)
		{
			const FGuest G = Guests[i];
			FSurfer* S = Find(G.Id);
			if (!S || S->Mood != ESurferMood::Held) { Guests.RemoveAt(i); continue; }
			const double Time = Now() - G.In;
			if (!bAll && Now() < G.Out)
			{
				S->Pos = FMath::Lerp(G.From, Lobby(), FMath::Clamp(Time / CheckIn, 0., 1.));
				if (Time > CheckIn) S->FlatUntil = Now() + 0.2; // inside, so nobody sees them
				continue;
			}
			Guests.RemoveAt(i);
			S->FlatUntil = 0;
			S->Pos = S->Was = T.GetActorLocation() + FVector(0, 0, bAll ? 300 : 1900);
			// Back the way they came, and without their towels.
			const FVector2f Back = (C->BackFrom(*S, 20.f) - S->Flat()).GetSafeNormal();
			const FVector Fly(Back.X * 900.f + T.Dice.FRandRange(-350.f, 350.f), Back.Y * 900.f + T.Dice.FRandRange(-350.f, 350.f), bAll ? 300.f : 700.f);
			C->LetGo(*S, Fly);
			if (bAll) continue;
			S->Kick = Fly;
			C->Hurt(*S, Hits("HotelDamage"), Me());
			if (!S->bDead) S->Kick = FVector::ZeroVector;
			R.Fx()->Foam(S->Pos, 0.5f);
			if (T.Every("chute", 0.12f)) R.Noise("SubletChute", S->Pos);
		}
	}

	// ---------------------------------------------------------------- flatmates and parcels

	void Roommates(float Dt, const FVector2f& Door, float Leash)
	{
		const int32 N = FMath::RoundToInt(T.Stat("MateCount"));
		while (Mates.Num() > N) Mates.RemoveAt(Mates.Num() - 1);
		while (Mates.Num() < N) { FMate& New = Mates.AddDefaulted_GetRef(); New.At = T.GetActorLocation(); New.Look = Mates.Num() * 1.3f; }
		for (int32 i = 0; i < Mates.Num(); ++i)
		{
			FMate& M = Mates[i];
			M.Wait -= Dt;
			if (M.Wait <= 0.f && !M.bGoes)
			{
				// Everybody to a crowd of their own.
				TArray<FVector> Taken;
				for (int32 k = 0; k < Mates.Num(); ++k) if (k != i && Mates[k].bGoes) Taken.Add(Mates[k].To);
				M.bGoes = Cluster(Door, Leash, Cm("MateRadius"), 4, M.To, Taken);
				if (!M.bGoes) { M.To = T.GetActorLocation() + FVector(FMath::Cos(i * 2.1f), FMath::Sin(i * 2.1f), 0) * 600.; M.Wait = 0.3f; }
			}
			const FVector D = (M.To - M.At) * FVector(1, 1, 0);
			const float Left = D.Size();
			if (Left > 60.f)
			{
				M.At += D.GetSafeNormal() * double(FMath::Min(MatePace * 100.f * Dt, Left));
				M.At.Z = C->Ground(FVector2f(M.At.X, M.At.Y), M.At.Z);
				M.Yaw = YawOf(FVector2f(float(D.X), float(D.Y)));
				if (Left > 180.f) continue;
			}
			if (!M.bGoes) continue;
			M.bGoes = false; M.Wait = Wait(MateEvery);
			for (FSurfer* S : C->Gather(FVector2f(M.At.X, M.At.Y), Cm("MateRadius"))) if (OnFoot(*S)) C->Hurt(*S, Hits("MateDamage"), Me());
			R.Fx()->Foam(M.At + FVector(0, 0, 60), 0.5f);
			if (T.Every("pinch", 0.2f)) R.Noise("SubletPinch", M.At);
		}
	}

	void Deliver(float Dt)
	{
		const float Was = Ship;
		Ship += Dt;
		if (Ship < Sinks) { T.SetActorLocationAndRotation(At - FVector(0, 0, 1700. * FMath::Square(Ship / Sinks)), FRotator(0, Yaw + 360.f * Ship, 0)); if (T.Every("drill", 0.15f)) R.Fx()->Burst(At, 5, 0.8f, Sand, Card, 0.f); return; }
		if (Was < Sinks) { T.SetActorHiddenInGame(true); R.Noise("SubletDrill", ShipTo); }
		if (Ship < Bursts) return;
		if (Was < Bursts)
		{
			At = ShipTo;
			T.SetActorHiddenInGame(false);
			const float Wide = Cm("ShipRadius");
			for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Wide))
			{
				if (!OnFoot(*S)) continue;
				C->Hurt(*S, Hits("ShipDamage"), Me());
				if (S->bDead || !Light(*S)) continue;
				const FVector2f Out = (S->Flat() - FVector2f(At.X, At.Y)).GetSafeNormal() * 500.f;
				C->KnockDown(*S, FVector(Out.X, Out.Y, 620.f));
			}
			R.Fx()->Burst(At + FVector(0, 0, 100), 40, 2.2f, Card, Sand, 0.f); R.Fx()->Ring(At, Wide, Card, 0.5f);
			R.Noise("SubletShipped", At, 1.4f);
			Moved();
		}
		// Out of the ground again.
		const float Q = FMath::Min((Ship - Bursts) / (Shipped - Bursts), 1.f);
		T.SetActorLocationAndRotation(At - FVector(0, 0, 900. * FMath::Square(1.f - Q)), FRotator(0, Yaw, 0));
		if (Ship >= Shipped) Ship = -1.f;
	}

	// ---------------------------------------------------------------- until his model is there

	struct FLeg { UStaticMeshComponent* Thigh = nullptr, *Shin = nullptr, *Shoe = nullptr; };

	void Dress()
	{
		if (!Body)
		{
			Body = Joint(T.GetRootComponent(), FVector(0, 0, 190));
			Put(Body, TEXT("Sphere"), Crab, FVector(0, 60, 0), FVector(560, 520, 300));
			Put(Body, TEXT("Cube"), Navy, FVector(0, 322, -20), FVector(50, 12, 130)); // the tie
			Stalks = Joint(Body, FVector(0, 250, 90));
			for (const float X : { -90.f, 90.f }) Put(Stalks, TEXT("Cylinder"), CrabDark, FVector(X, 0, 90), FVector(34, 34, 200));
			Eyes(Stalks, FVector(0, 10, 225), 90.f, 105.f);
			Claw = Joint(Body, FVector(300, 170, 30));
			Put(Claw, TEXT("Cylinder"), CrabDark, FVector(40, 0, -100), FVector(110, 110, 230));
			Put(Claw, TEXT("Sphere"), Crab, FVector(60, 30, -290), FVector(300, 230, 330));
			Put(Claw, TEXT("Sphere"), Crab, FVector(-30, 60, -440), FVector(120, 150, 230));
			Knocker = Put(Claw, TEXT("Sphere"), Sand, FVector(90, 150, -300), FVector(170, 90, 170));
			USceneComponent* Hand = Joint(Body, FVector(-300, 170, 10));
			Put(Hand, TEXT("Sphere"), Crab, FVector(0, 60, -110), FVector(130, 160, 130));
			Put(Hand, TEXT("Cube"), Cream, FVector(20, 130, -60), FVector(120, 14, 160), FRotator(0, 0, 20)); // the clipboard
			for (int32 i = 0; i < 6; ++i)
			{
				FLeg& L = Legs.AddDefaulted_GetRef();
				L.Thigh = Put(Body, TEXT("Cylinder"), Crab, FVector::ZeroVector, FVector(75, 75, 100));
				L.Shin = Put(Body, TEXT("Cylinder"), CrabDark, FVector::ZeroVector, FVector(55, 55, 100));
				L.Shoe = Put(Body, TEXT("Sphere"), CrabDark, FVector::ZeroVector, FVector(110, 170, 80));
			}
			House = Joint(Body, FVector(0, -40, 90));
			// One house per main path, and the small hut before that.
			const auto Room = [this](const FVector& Mid, const FVector& Size, const FLinearColor& Color, int32 Kind, const TCHAR* Shape = TEXT("Cube"), const FRotator& Turned = FRotator::ZeroRotator) { Walls.Add({ Put(House, Shape, Color, Mid, Size, Turned), Kind }); };
			Room(FVector(0, -40, 240), FVector(400, 380, 380), Mint, 0); Room(FVector(0, -40, 520), FVector(480, 460, 200), White, 0, TEXT("Cone")); Room(FVector(0, 155, 190), FVector(150, 14, 260), Cream, 0);
			Room(FVector(0, -40, 250), FVector(760, 620, 440), White, 1); Room(FVector(0, -60, 600), FVector(560, 480, 280), White, 1); Room(FVector(0, -40, 485), FVector(800, 660, 30), Mint, 1); Room(FVector(0, 275, 190), FVector(170, 14, 300), Mint, 1);
			Room(FVector(0, -80, 860), FVector(600, 520, 260), Cream, 2); Room(FVector(0, -40, 1000), FVector(660, 560, 30), Mint, 2);
			Room(FVector(0, -80, 1190), FVector(560, 480, 360), White, 3); Room(FVector(0, -80, 1460), FVector(170, 170, 240), Sand, 3, TEXT("Cylinder"));
			Room(FVector(0, -40, 270), FVector(460, 760, 400), Mint, 4, TEXT("Sphere")); Room(FVector(0, -40, 190), FVector(450, 780, 160), Cream, 4); Room(FVector(0, 330, 300), FVector(300, 30, 130), Teal, 4);
			Room(FVector(0, -40, 380), FVector(640, 640, 700), Card, 5); Room(FVector(0, -40, 735), FVector(150, 650, 14), Cream, 5);
			Sign = Write(House, TEXT("GRAND HOTEL"), FVector(0, 205, 1230), 90.f, FColor(250, 200, 90));
			Chimney = Put(House, TEXT("Cylinder"), CrabDark, FVector(-290, -200, 520), FVector(110, 110, 420));
		}
		// 0 the hut, 1 the villa, 2 its extension, 3 the hotel, 4 the camper van, 5 the parcel.
		for (const FWall& W : Walls) W.Part->SetVisibility(W.Kind == 0 ? A < 3 && B < 3 : W.Kind == 1 ? A >= 3 : W.Kind == 2 ? A >= 5 : W.Kind == 3 ? A >= 6 : W.Kind == 4 ? B >= 3 && B < 6 : B >= 6);
		Sign->SetVisibility(A >= 6); Chimney->SetVisibility(A >= 2); Knocker->SetVisibility(A >= 1);
		for (const FLeg& L : Legs) Tint(L.Shoe, B >= 1 ? White : CrabDark);
	}

	FTransform Home;
	FVector At = FVector::ZeroVector, ShipTo = FVector::ZeroVector;
	float Yaw = 0.f, Slam = -1.f, Ship = -1.f, Stride = 0.f, Up = 0.f;
	bool bStands = false, bAway = false, bWalks = false, bFollowed = false;
	double FollowUntil = 0, HomeUntil = 0;
	int32 Prey = INDEX_NONE, Step = 0, Pots = 0;
	TArray<FVector> Way;
	TArray<FVector2f> Near;
	/** Whom he couldn't reach, and whom he has just run over. */
	TMap<int32, double> NotNow, Rolled;
	TArray<FGuest> Guests;
	TArray<FMate> Mates;
	// Kept alive by the tower.
	struct FWall { UStaticMeshComponent* Part; int32 Kind; };
	USceneComponent* Body = nullptr, *House = nullptr, *Claw = nullptr, *Stalks = nullptr;
	UStaticMeshComponent* Knocker = nullptr, *Chimney = nullptr;
	UTextRenderComponent* Sign = nullptr;
	TArray<FWall> Walls;
	TArray<FLeg> Legs;
};

TSharedPtr<FTowerAct> MakeSublet(ATowerActor& Tower) { return MakeShared<FSubletAct>(Tower); }
