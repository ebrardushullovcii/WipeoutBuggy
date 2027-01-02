// Sublet, the hermit crab and estate agent. The only tower that leaves its square: he walks to the enemies, hits them, and goes home when nobody is left. Follows docs/new-towers.md.
#include "SubletAct.h"
#include "MovingWater.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "ShoreKit.h"

namespace
{
	const FLinearColor Mint(0.28f, 0.72f, 0.52f), Clay(0.9f, 0.36f, 0.08f), Sand(0.62f, 0.42f, 0.2f), Coal(1.f, 0.25f, 0.03f), Card(0.45f, 0.27f, 0.12f);

	/** So much faster while he follows you, how often he looks for somebody new, and the highest step he climbs in cm. */
	constexpr float Hurries = 1.4f, LooksEvery = 0.7f, Climbs = 210.f;
	/** After following you he does his own thing for so long. */
	constexpr float KeysRest = 15.f;
	/** Seconds into his moves: the claw comes down, the house lands, and when he may walk on after that. */
	constexpr float ClawLands = 0.42f, HouseLands = 0.72f, ClawEnds = 0.9f, HouseEnds = 1.4f, Rises = 1.5f;
	/** The middle of the claw's blow, from his own middle: so far in front and so far to his left, in cm. */
	constexpr float ClawAhead = 800.f, ClawAside = 300.f;
	/** Seconds into a delivery: the drill goes in, he is under the ground and moves, he bursts out, and it is over. */
	constexpr float Drills = 0.7f, Under = 1.5f, Bursts = 2.f, Shipped = 3.f;
	/** A pot leaves an old lobster's hands, and lies there in pieces for so long. */
	constexpr float PotLeaves = 0.4f, PotLies = 3.f;
	/** Metres per second at which his feet don't slide, for each kind of move, and where walking turns into running. */
	constexpr float WalkFits = 5.f, RunFits = 10.f, DriveFits = 13.823f, RunsFrom = 7.f;
	/** The hotel: the door takes them in, and then he can move and slam again while they ride inside. */
	constexpr float DoorOpens = 0.5f;
	/** A flatmate's claw closes so long after the move began, and their legs can't go faster than so many times the clip. */
	constexpr float Pinches = 0.23f, MatePinch = 0.6f, MateLegs = 3.5f;

	/** What he lives in, and the ending of the moves that go with it. The hut and the villa share theirs. */
	enum EHome : int32 { Hut, Villa, Hotel, Van, Parcel };
	const TCHAR* const Endings[] = { TEXT("legs"), TEXT("legs"), TEXT("hotel"), TEXT("van"), TEXT("parcel") };
	/** Where the chimney and the shutter sit on each home, in cm in Unreal's axes, and how big the shutter is. From places in his parts.json. */
	const FVector Chimneys[] = { FVector(385, -155, 230), FVector(562, -275, 230), FVector(552, -275, 230), FVector(435, -25, 0), FVector(462, -140, 230) };
	const FVector Shutters[] = { FVector(0, 282, 510), FVector(0, 325, 495), FVector(0, 482, 765), FVector(0, 355, 415), FVector(0, 355, 325) };
	const FVector Shutter[] = { FVector(1, 1, 1), FVector(1.25, 1, .96), FVector(1.62, 1, 1.45), FVector(1.42, 1, 1.22), FVector(1.62, 1, .98) };
	const FName Struts[] = { "M3_Strut_FL", "M3_Strut_FR", "M3_Strut_BL", "M3_Strut_BR" };
	const FName Bodies[] = { "Flatmate_Teapot", "Flatmate_Boot", "Flatmate_Bucket" }, Seats[] = { "M5_Mate_Teapot", "M5_Mate_Boot", "M5_Mate_Bucket" };
	const TCHAR* const MoveNames[] = { TEXT("slam"), TEXT("sit"), TEXT("rise"), TEXT("settle"), TEXT("throw_pot_L"), TEXT("throw_pot_R"), TEXT("check_in"), TEXT("ship"), TEXT("knocked_out"), TEXT("revive") };
	/** What each of them sounds like. The rest is only heard when he hits something. */
	const FName MoveSounds[] = { NAME_None, NAME_None, "SubletRise", "SubletSettles", NAME_None, NAME_None, "SubletHotel", "SubletTape", "SubletOut", "SubletBack" };

	constexpr int32 ShipCrowd = 6, HotelCrowd = 4;
	constexpr float MatePace = 13.f, MateEvery = 1.5f;

	struct FGuest { int32 Id = 0; FVector From = FVector::ZeroVector; double In = 0, Out = 0; };
	struct FMate { FVector At = FVector::ZeroVector, To = FVector::ZeroVector; float Yaw = 0.f, Wait = 0.f, Look = 0.f, Bite = -1.f, Steps = 0.f; bool bGoes = false, bIn = true; FPropMemo Memo; };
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
		Lives = A >= 6 ? Hotel : A >= 3 ? Villa : B >= 6 ? Parcel : B >= 3 ? Van : Hut;
		Girth = 560.f;
		T.SetBlock(bAway ? 0.f : Blocks());
		if (!bAway) Loop(For("home"));
		LoopPace = 1.f;
	}

	virtual void KnockedOut(bool bOut) override
	{
		FShoreAct::KnockedOut(bOut);
		// He stays in the last pose until somebody repairs him, and gets up from there on his legs. If that was at home, he sits down by himself.
		if (bOut) Play(For("knocked_out"));
		else { StopMove(For("knocked_out")); Play(For("revive"), 1.f, 0.f); Loop(For("idle")); LoopPace = 1.f; bAway = true; T.SetBlock(0.f); StandsUntil = Now() + Rises; }
		R.Noise(bOut ? "SubletOut" : "SubletBack", T.GetActorLocation());
		if (!bOut) return;
		if (Ship >= 0.f) { Ship = -1.f; StopMove("ship"); }
		CheckOut(true);
		FollowUntil = 0; Way.Reset(); Slam = PotIn = -1.f; bWalks = false; Mounds.Reset();
	}

	virtual FVector Middle() const override { return bStands ? Home.GetLocation() : T.GetActorLocation(); }
	virtual FVector2f Beside(int32 Road) const override { return bAway && Near.IsValidIndex(Road) ? Near[Road] : T.Site->Near[Road]; }

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		const float Leash = Reach() * FSublet::Lease / 100.f;
		const FVector2f Door(Home.GetLocation().X, Home.GetLocation().Y);
		if (Ship >= 0.f) { Deliver(Dt); CheckOut(false); Roommates(Dt, Door, Leash); return; }
		if (Wants("Move")) Try();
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
				if (Now() >= HomeUntil)
				{
					const FSurfer* S = Choose(Door, Leash);
					if (!S && FVector2f::Distance(Here(), Door) > Leash * 0.5f) S = Choose(Here(), Cm("ShipRadius") * 1.5f);
					if (S) { Prey = S->Id; if (!Go(S->Pos)) { NotNow.Add(S->Id, Now() + 4.0); Prey = INDEX_NONE; } }
				}
				if (Prey == INDEX_NONE) Go(Home.GetLocation());
			}
			for (auto It = NotNow.CreateIterator(); It; ++It) if (Now() > It.Value()) It.RemoveCurrent();
			for (auto It = Rolled.CreateIterator(); It; ++It) if (Now() > It.Value()) It.RemoveCurrent();
		}
		const bool bHomeward = !bFollows && Prey == INDEX_NONE;
		// With his claw he stops so that it comes down on them, and with the house as close as he can.
		const bool bHouse = A >= 3;
		const float Stops = bHomeward ? 15.f : bFollows ? 450.f : bHouse ? Cm("SplashRadius") * 0.5f : ClawAhead;
		// He stands still for a blow, for his guests, and until he is up.
		if (Slam >= 0.f || Now() < StandsUntil) { bWalks = false; if (bAway) { Loop(For("idle")); LoopPace = 1.f; } }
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
			const float Lands = bSits ? HouseLands : ClawLands;
			if (Was < Lands && Slam >= Lands) Smash(Harder);
			if (Slam > (bSits ? HouseEnds : ClawEnds)) Slam = -1.f;
		}
		else if (T.Cooldown <= 0.f)
		{
			// From his square he gets up first. Whoever stands right under him gets hit too, although the claw comes down in front.
			const auto Any = [this](const FVector2f& Place) { bool bAny = false; C->Near(Place, Cm("SplashRadius"), [&](FSurfer& S) { bAny |= OnFoot(S); }); return bAny; };
			const bool bAhead = !bHouse && Any(Claw());
			if (bAway && Now() >= StandsUntil && (bAhead || Any(Here()))) { Rest(); Slam = 0.f; bSits = bHouse; bUnder = !bAhead; Play(For(bHouse ? "sit" : "slam")); }
		}

		// ---- from the balcony
		if (T.Stat("PotEvery") > 0.f && Due("pot", T.Stat("PotEvery"))) { PotIn = PotLeaves; bGranny = !bGranny; Play(bGranny ? "throw_pot_L" : "throw_pot_R"); }
		if (PotIn > 0.f && (PotIn -= Dt) <= 0.f) ThrowPot(Harder);

		// ---- the hotel
		const bool bNow = Wants("Moment");
		if (T.Stat("HotelEvery") > 0.f)
		{
			int32 N = 0;
			C->Near(Here(), 1200.f, [&](FSurfer& S) { N += OnFoot(S) && !S.Info->bBoss; });
			if (bAway && Slam < 0.f && Now() >= StandsUntil && N > (bNow ? 0 : HotelCrowd) && (bNow || Due("hotel", T.Stat("HotelEvery")))) Welcome();
		}
		CheckOut(false);

		// ---- flatmates
		Roommates(Dt, Door, Leash);

		// ---- a parcel for the thickest crowd
		const bool bToMe = Wants("ShipMe") && Car;
		// A and B describe the model. In endless the first finished path owns that model.
		const bool bCanShip = FSublet::bShipWithHotel ? T.Stat("ShipEvery") > 0.f : Lives == Parcel;
		if (bCanShip && (bToMe || (T.Stat("ShipEvery") > 0.f && !bFollows && Slam < 0.f && Guests.IsEmpty() && C->Alive() > (bNow ? 0 : ShipCrowd) && (bNow || Due("ship", T.Stat("ShipEvery"))))))
		{
			TArray<FVector> Taken;
			for (const FShoreAct* O : FShore::All(R)) if (O != this && O->Tower().Info->Name == "HermitCrab") Taken.Add(O->Tower().GetActorLocation());
			FVector To = FVector::ZeroVector;
			float Z;
			if (bToMe) To = Car->GetActorLocation() + Car->GetActorForwardVector() * 2500.;
			const bool bFound = bToMe || Cluster(Door, Leash, Cm("ShipRadius"), 14, To, Taken) || Cluster(FVector2f(R.Map().Tank.X, R.Map().Tank.Y), 60000.f, Cm("ShipRadius"), 14, To, Taken);
			if (bFound && FShore::CanStand(R, FVector2f(To.X, To.Y), To.Z + 60.f, Z))
			{
				ShipTo = FVector(To.X, To.Y, Z);
				Ship = 0.f; Slam = -1.f; bWalks = false; Prey = INDEX_NONE; Way.Reset();
				if (!bAway) { bAway = true; T.SetBlock(0.f); }
				Loop(For("idle")); LoopPace = 1.f; Play("ship"); R.Noise("SubletTape", T.GetActorLocation());
			}
		}
		if (bAway && T.Every("talk", 16.f)) R.Noise("SubletVoice", T.GetActorLocation() + FVector(0, 0, 900));
	}

	/** Whoever sleeps doesn't think. He sits down wherever he is. */
	virtual void Always(float Dt) override { if (C->Special.Sleeps(T)) { bWalks = false; Loop(For("home")); LoopPace = 1.f; } }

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
		// On the corner of his square, so the doormat lies in the middle.
		if (bAway) Art.Put("Sublet_Sign", FTransform(Home.GetRotation(), Home.TransformPosition(FVector(-260, 60, 0))));
		// Earth around the hole where he goes in, and around the one where he comes out.
		for (const FMound& M : Mounds) if (const float Is = float(Now() - M.From); Is > 0.f && Is < 2.6f) Art.Put("Sublet_Mound", Stand(M.At, 0.f, FMath::Clamp(FMath::Min(Is * 4.f, (2.6f - Is) * 3.f), 0.02f, 1.f)));
		for (const FMound& M : Broken) if (const float Is = float(Now() - M.From); Is < PotLies) Art.Put("Flowerpot_Broken", Stand(M.At, float(M.At.X), FMath::Clamp((PotLies - Is) * 3.f, 0.02f, 1.f)));
		const float Sec = float(FMath::Fmod(C->Clock(), 3600.0));
		if (!T.IsKnockedOut()) for (int32 i = 0; i < Mates.Num(); ++i)
		{
			FMate& M = Mates[i];
			if (M.bIn) continue;
			const bool bBites = M.Bite >= 0.f;
			Art.Put(Bodies[i % 3], Stand(M.At, M.Yaw), bBites ? "Flatmate_Pinch" : M.bGoes ? "Flatmate_Walk" : "Flatmate_Idle", bBites ? M.Bite : M.bGoes ? M.Steps : Sec + M.Look, &M.Memo);
		}
		if (!FSublet::bWay) return;
		R.Fx()->Disc(Home.GetLocation(), Reach() * FSublet::Lease / 100.f, Mint, 0.14f);
		FVector From = T.GetActorLocation() + FVector(0, 0, 120);
		for (int32 i = Step; i < Way.Num(); ++i) { const FVector To = Way[i] + FVector(0, 0, 120); R.Fx()->Beam(From, To, 26.f, Mint, 1.5f); From = To; }
	}

protected:
	virtual void Shape(float Dt) override
	{
		const auto Goes = [this](FName Name) { return Playing(For(Name)) >= 0.f; };
		// Two parts sit in another place on each home. The shutter falls in his moves, so that comes on top.
		if (const int32 I = Piece("P2_Chimney"); I != INDEX_NONE) Pose[I].SetTranslation(Chimneys[Lives]);
		if (const int32 I = Piece("HC_KO_Shutter"); I != INDEX_NONE) { Pose[I].SetTranslation(Shutters[Lives]); Pose[I].SetScale3D(Pose[I].GetScale3D() * Shutter[Lives]); }
		Show("HC_KO_Shutter", Goes("knocked_out") || Goes("revive"));
		Show("HC_Cloth", !bAway || Goes("rise") || Goes("settle"));
		const float Mails = Playing("ship");
		Show("M6_Tape_Mouth", Mails >= 0.3f); Show("M6_FX_Tape", Mails >= 0.f);
		// Hot coals jump out of the chimney when he hits.
		const float Hot = Slam < 0.f || T.Stat("BurnShare") <= 0.f ? -1.f : Slam - (bSits ? HouseLands : ClawLands);
		Show("P2_FX_Coals", Hot > 0.f && Hot < 0.45f);
		if (const int32 I = Piece("P2_FX_Coals"); I != INDEX_NONE) Pose[I].AddToTranslation(FVector(0, 0, 700.f * Hot - 1500.f * Hot * Hot));
		// Whoever is out working doesn't look out of the window.
		for (int32 i = 0; i < Mates.Num(); ++i) if (!Mates[i].bIn) Show(Seats[i % 3], false);
		if (C->Special.Sleeps(T))
		{
			for (const FName Lid : { FName("HC_Lid_L"), FName("HC_Lid_R") }) if (const int32 I = Piece(Lid); I != INDEX_NONE) Pose[I].SetRotation(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-116.f)));
			Show("HC_Brow_R", false); // the nightcap goes there
		}
		// Feet and wheels follow the ground. Not while he jumps, drills or lies down.
		const bool bLevel = !FSublet::bFeet || T.IsKnockedOut() || Mails >= 0.f || Goes("revive") || Goes("sit") || Goes("check_in");
		Firm = FMath::FInterpConstantTo(Firm, !bAway || bLevel ? 0.f : 1.f, Dt, 4.f);
		if (Lives == Van) Roll(Dt); else for (int32 i = 0; i < 6; ++i) Plant(i, Dt);
	}

private:
	/** The version of a move that goes with his home. Some exist only once. */
	FName For(FName Name) const
	{
		const TPair<FName, int32> Key(Name, int32(Lives));
		if (const FName* Cached = ForCache.Find(Key)) return *Cached;
		const FName Own(*(Name.ToString() + TEXT("_") + Endings[Lives]));
		const FName Result = AllMoves() && AllMoves()->Find(Own) ? Own : Name;
		ForCache.Add(Key, Result);
		return Result;
	}
	/** How much room he needs at home. */
	float Blocks() const { return Lives == Van ? 480.f : 420.f; }
	/** Where his claw comes down. */
	FVector2f Claw() const { const FVector P = T.GetActorLocation() + T.GetActorRightVector() * double(ClawAhead) + T.GetActorForwardVector() * double(ClawAside); return FVector2f(float(P.X), float(P.Y)); }

	/** The ground, or what stands under him at home. */
	float Floor(const FVector2f& P, float FromZ) const
	{
		if (T.Site && T.Site->Base > 0.f)
		{
			const FVector In = Home.InverseTransformPosition(FVector(P.X, P.Y, Home.GetLocation().Z));
			if (FMath::Abs(In.X) < FSublet::Foot && FMath::Abs(In.Y) < FSublet::Foot) return float(Home.GetLocation().Z);
		}
		return C->Ground(P, FromZ);
	}
	/** Read-only visual ground height (doesn't mutate ACrowd::Heights from Shape()). */
	float VisualFloor(const FVector2f& P, float FromZ) const
	{
		if (T.Site && T.Site->Base > 0.f)
		{
			const FVector In = Home.InverseTransformPosition(FVector(P.X, P.Y, Home.GetLocation().Z));
			if (FMath::Abs(In.X) < FSublet::Foot && FMath::Abs(In.Y) < FSublet::Foot) return float(Home.GetLocation().Z);
		}
		if (C->Grid.IsLoaded()) return FMath::Max(C->Grid.HeightAt(P), AMovingWater::SwimZ);
		return C->Ground(P, FromZ);
	}
	/** How far the ground under a point of him is above the ground in his middle. */
	float Rise(const FVector& Mine) const
	{
		const FVector P = T.GetActorTransform().TransformPosition(Mine);
		return Firm > 0.f ? FMath::Clamp(VisualFloor(FVector2f(float(P.X), float(P.Y)), float(P.Z)) - float(T.GetActorLocation().Z), -100.f, 200.f) * Firm : 0.f;
	}
	/** A part as it stands on the tower, with everything it hangs on. */
	FTransform Whole(int32 I) const { FTransform Out = Pose[I]; for (int32 P = T.Pieces[I].Parent; P != INDEX_NONE; P = T.Pieces[P].Parent) Out = Out * Pose[P]; return Out; }

	/** Puts one foot on the ground: the thigh and the shin turn until the ankle is where it should be, and the knee stays on its side. */
	void Plant(int32 Leg, float Dt)
	{
		static const FName ThighNames[6] = { "HC_Thigh_L1", "HC_Thigh_L2", "HC_Thigh_L3", "HC_Thigh_R1", "HC_Thigh_R2", "HC_Thigh_R3" };
		static const FName ShinNames[6] = { "HC_Shin_L1", "HC_Shin_L2", "HC_Shin_L3", "HC_Shin_R1", "HC_Shin_R2", "HC_Shin_R3" };
		static const FName FootNames[6] = { "HC_Foot_L1", "HC_Foot_L2", "HC_Foot_L3", "HC_Foot_R1", "HC_Foot_R2", "HC_Foot_R3" };
		static const FName ShoeNames[6] = { "M1_Shoe_L1", "M1_Shoe_L2", "M1_Shoe_L3", "M1_Shoe_R1", "M1_Shoe_R2", "M1_Shoe_R3" };
		const int32 Thigh = Piece(ThighNames[Leg]), Shin = Piece(ShinNames[Leg]), Foot = Piece(FootNames[Leg]), Shoe = Piece(ShoeNames[Leg]);
		if (Thigh == INDEX_NONE || Shin == INDEX_NONE || Foot == INDEX_NONE) return;
		const FTransform Top = Whole(Thigh), Mid = Whole(Shin), End3 = Whole(Foot);
		const FVector Hip = Top.GetLocation(), Knee = Mid.GetLocation(), Ankle = End3.GetLocation();
		Lifts[Leg] = FMath::FInterpTo(Lifts[Leg], Rise(Ankle), Dt, 14.f);
		if (FMath::Abs(Lifts[Leg]) < 1.f) return;
		const double Upper = FVector::Dist(Hip, Knee), Lower = FVector::Dist(Knee, Ankle);
		FVector To = Ankle + FVector(0, 0, Lifts[Leg]) - Hip;
		const double Far = FMath::Clamp(To.Size(), FMath::Abs(Upper - Lower) + 1., (Upper + Lower) * 0.999);
		To = To.GetSafeNormal();
		const double Along = (Upper * Upper - Lower * Lower + Far * Far) / (2. * Far), Out = FMath::Sqrt(FMath::Max(Upper * Upper - Along * Along, 0.));
		const FVector Bend = ((Knee - Hip) - To * ((Knee - Hip) | To)).GetSafeNormal(), NewKnee = Hip + To * Along + Bend * Out, NewAnkle = Hip + To * Far;
		const FQuat TopNow = FQuat::FindBetweenVectors(Knee - Hip, NewKnee - Hip) * Top.GetRotation(), MidNow = FQuat::FindBetweenVectors(Ankle - Knee, NewAnkle - NewKnee) * Mid.GetRotation();
		const FQuat Hang = Top.GetRotation() * Pose[Thigh].GetRotation().Inverse(); // of what the thigh hangs on
		Pose[Thigh].SetRotation((Hang.Inverse() * TopNow).GetNormalized());
		Pose[Shin].SetRotation((TopNow.Inverse() * MidNow).GetNormalized());
		// The foot stays as flat as it was.
		const FQuat Flat = (MidNow.Inverse() * End3.GetRotation()).GetNormalized();
		Pose[Foot].SetRotation(Flat);
		if (Shoe != INDEX_NONE) Pose[Shoe].SetRotation(Flat);
	}

	/** The four wheels go up and down on their struts. */
	void Roll(float Dt)
	{
		for (int32 i = 0; i < 4; ++i) if (const int32 I = Piece(Struts[i]); I != INDEX_NONE)
		{
			Lifts[i] = FMath::FInterpTo(Lifts[i], FMath::Min(Rise(Pose[I].GetTranslation()), 100.f), Dt, 14.f);
			Pose[I].AddToTranslation(FVector(0, 0, Lifts[i]));
		}
	}

	/** The F1 menu plays one of his moves. Some only exist for one home. */
	void Try()
	{
		StopMove(For("knocked_out"));
		const int32 I = FMath::Clamp(FSublet::Move, 0, (int32)UE_ARRAY_COUNT(MoveNames) - 1);
		const FName Name = For(MoveNames[I]);
		StandsUntil = Now() + 3.0;
		Play(Name, 1.f, I == 9 ? 0.f : 0.12f);
		if (!MoveSounds[I].IsNone()) R.Noise(MoveSounds[I], T.GetActorLocation());
	}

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
		StandsUntil = Now() + Rises;
		Play(For("rise")); R.Noise("SubletRise", T.GetActorLocation());
	}
	void Arrive()
	{
		if (!bAway) return;
		bAway = false; bWalks = false;
		At = Home.GetLocation(); Yaw = float(Home.Rotator().Yaw);
		T.SetActorLocationAndRotation(At, Home.Rotator());
		T.SetBlock(Blocks());
		R.LinkTowers();
		Play(For("settle")); Loop(For("home")); LoopPace = 1.f;
		R.Noise("SubletSettles", At);
	}

	void Walk(float Dt, float Stops, float Speed, bool bHomeward)
	{
		bWalks = false;
		while (Step < Way.Num() - 1 && FVector::Dist2D(Way[Step], At) < 80.) ++Step;
		if (!Way.IsValidIndex(Step)) { if (!bAway) return; Waits(); return; }
		// Whoever he goes to moves on meanwhile.
		if (Step == Way.Num() - 1 && Prey != INDEX_NONE) if (const FSurfer* S = Find(Prey)) if (FVector::Dist2D(S->Pos, Way[Step]) < 900.) Way[Step] = S->Pos;
		const FVector D = (Way[Step] - At) * FVector(1, 1, 0);
		const float Left = D.Size();
		if (Left <= (Step == Way.Num() - 1 ? Stops : 60.f))
		{
			if (!bAway) return;
			// He turns to them, so that his claw comes down in their middle, and at home the way he always sits there.
			const float Want = bHomeward ? float(Home.Rotator().Yaw) : YawOf(FVector2f(float(D.X), float(D.Y))) - 90.f + (A < 3 && Now() >= FollowUntil ? FMath::RadiansToDegrees(FMath::Atan2(ClawAside, ClawAhead)) : 0.f);
			if (bHomeward || Left > 200.f) TurnTo(Want, Dt, 120.f);
			if (bHomeward && FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, Want)) < 3.f) { Arrive(); return; }
			T.SetActorLocationAndRotation(At, FRotator(0, Yaw, 0));
			C->MarkTowersDirty();
			Waits();
			return;
		}
		if (!bAway) { Leave(); return; }
		const float By = FMath::Min(Speed * Dt, Left);
		At += D.GetSafeNormal() * double(By);
		At.Z = FMath::FInterpTo(At.Z, double(Floor(FVector2f(At.X, At.Y), At.Z)), double(Dt), 9.);
		TurnTo(YawOf(FVector2f(float(D.X), float(D.Y))) - 90.f, Dt, 200.f); // the art looks along +Y
		T.SetActorLocationAndRotation(At, FRotator(0, Yaw, 0));
		C->MarkTowersDirty();
		bWalks = true; FSublet::Walked += By / 100.f;
		// The loop runs as fast as the ground goes by, so his feet don't slide.
		const bool bFollows = Now() < FollowUntil, bRuns = !bFollows && Speed > RunsFrom * 100.f;
		if (Lives == Van) { Loop(bFollows ? "follow_drive" : "drive"); LoopPace = Speed / 100.f / DriveFits; }
		else { Loop(For(bFollows ? "follow" : bRuns ? "run" : "walk")); LoopPace = Speed / 100.f / (bRuns ? RunFits : WalkFits); }
		if (Lives == Van) Hum();
		else if (T.Every("step", FMath::Clamp(300.f / FMath::Max(Speed, 1.f), 0.12f, 0.6f))) R.Noise("SubletStep", At);
		Moved();
	}

	/** The camper van can be heard for as long as it drives. */
	void Hum()
	{
		if (!R.Arms() || !R.Car()) return;
		float& Level = R.Arms()->Loops.FindOrAdd("sublet_drive_loop");
		Level = FMath::Max(Level, FMath::Clamp(1.2f - float(FVector::Dist(At, R.Car()->GetActorLocation())) / 7500.f, 0.f, 1.f));
	}

	void Waits() { Loop(For("idle")); LoopPace = 1.f; }
	void TurnTo(float Want, float Dt, float Fast) { Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Yaw, Want), -Fast * Dt, Fast * Dt); }

	/** Towers nearby help each other, and the road he stands on is a different one now. */
	void Moved()
	{
		if (!T.Every("link", 0.5f)) return;
		R.LinkTowers();
		const TArray<FRoad>& Roads = R.Map().Roads;
		Near.SetNum(Roads.Num());
		for (int32 r = 0; r < Roads.Num(); ++r) { const float Along = Roads[r].Closest(Here()); Near[r] = FVector2f(FVector2f::Distance(Roads[r].At(Along), Here()) / 100.f, Along); }
		C->MarkTowersDirty();
	}

	void Smash(float Harder)
	{
		const float Wide = Cm("SplashRadius"), Damage = Hits("Damage") * Harder;
		const FVector2f Hit = bSits || bUnder ? Here() : Claw();
		for (FSurfer* S : C->Gather(Hit, Wide))
		{
			if (!OnFoot(*S)) continue;
			const float D = Damage * (Light(*S) || S->Info->bBoss ? 1.f : T.Stat("BigDamage", 1.f));
			if (T.Stat("BurnShare") > 0.f) Ignite(*S, D * T.Stat("BurnShare"), T.Stat("BurnSeconds"));
			C->Hurt(*S, D, Me());
		}
		const FVector P(Hit.X, Hit.Y, Floor(Hit, float(T.GetActorLocation().Z)));
		R.Fx()->Ring(P, Wide, T.Stat("BurnShare") > 0.f ? Coal : Mint, 0.35f); R.Fx()->Foam(P + FVector(0, 0, 60), 1.f);
		R.Noise(bSits ? "SubletSits" : "SubletSlam", P);
		if (T.Stat("BurnShare") > 0.f) R.Noise("SubletBurnt", P);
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
		P.Piece = "Flowerpot"; P.From = A >= 6 ? T.GetActorLocation() + FVector(0, 0, 2000) : Spot(bGranny ? "P4_Pot_L" : "P4_Pot_R"); P.To = To; // the two old lobsters don't show at the hotel
		P.Flight = 0.7f; P.Arch = 250.f;
		if (Who != INDEX_NONE) P.Follow = [this, Who](FVector& Out) { const FSurfer* S = Find(Who); if (S) Out = S->Pos + FVector(0, 0, 60); return S != nullptr; };
		P.Land = [this, Who, Harder](const FVector& Hit)
		{
			for (FSurfer* S : C->Gather(FVector2f(Hit.X, Hit.Y), Cm("PotRadius"))) if (Who != INDEX_NONE || OnFoot(*S)) C->Hurt(*S, Hits("PotDamage") * Harder, Me());
			R.Fx()->Burst(Hit + FVector(0, 0, 40), 8, 0.7f, Clay, Mint);
			// Only the last few stay for a moment.
			Broken.Add({ Hit, Now() }); if (Broken.Num() > 6) Broken.RemoveAt(0);
			if (T.Every("crash", 0.15f)) R.Noise("SubletPot", Hit);
		};
		Throw(MoveTemp(P));
	}

	// ---------------------------------------------------------------- the hotel

	/** The revolving door is on the ground while he sits. */
	FVector Lobby() const { return T.GetActorLocation() + T.GetActorRightVector() * 200. + FVector(0, 0, 30); }
	/** The end of the laundry chute, high up on his right. Uses static rest pose so checkout never depends on visual animation throttling. */
	FVector Chute() const
	{
		return Piece("P6_Chute") == INDEX_NONE ? T.GetActorLocation() + FVector(0, 0, 1300) : RestSpot("P6_Chute", FVector(-880, 210, 1080));
	}

	void Welcome()
	{
		int32 Free = FMath::RoundToInt(T.Stat("HotelHolds")) - Guests.Num();
		const float Stay = T.Stat("HotelSeconds");
		for (FSurfer* S : C->Gather(Here(), 1400.f))
		{
			if (Free <= 0) break;
			if (!OnFoot(*S) || S->Info->bBoss || S->Mood == ESurferMood::Fly) continue;
			const FVector From = S->Pos;
			if (!C->Hold(*S, Stay + 7.f, ESurferClip::Cheer, true)) continue;
			Claim(*S);
			--Free;
			FGuest& G = Guests.AddDefaulted_GetRef();
			G.Id = S->Id; G.From = From; G.In = Now();
			G.Out = Now() + DoorOpens + Stay + 0.03 * Guests.Num(); // one after the other, before he gets up again
			++FSublet::Guests;
		}
		Play("check_in"); StandsUntil = Now() + DoorOpens; R.Noise("SubletHotel", T.GetActorLocation(), 1.2f);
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
				S->Pos = FMath::Lerp(G.From, Lobby(), FMath::Clamp((Time - 0.1) / DoorOpens, 0., 1.));
				if (Time > DoorOpens + 0.1) S->FlatUntil = Now() + 0.2; // inside, so nobody sees them
				continue;
			}
			Guests.RemoveAt(i);
			S->FlatUntil = 0;
			S->Pos = S->Was = bAll ? T.GetActorLocation() + FVector(0, 0, 300) : Chute();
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
			if (M.bIn) M.At = T.GetActorLocation();
			if (M.Bite >= 0.f)
			{
				// The claw closes a moment after they got there.
				const float Was = M.Bite;
				M.Bite += Dt;
				if (Was < Pinches && M.Bite >= Pinches)
				{
					for (FSurfer* S : C->Gather(FVector2f(M.At.X, M.At.Y), Cm("MateRadius"))) if (OnFoot(*S)) C->Hurt(*S, Hits("MateDamage"), Me());
					R.Fx()->Foam(M.At + FVector(0, 0, 60), 0.5f);
					if (T.Every("pinch", 0.2f)) R.Noise("SubletPinch", M.At);
				}
				if (M.Bite > MatePinch) M.Bite = -1.f;
				continue;
			}
			if (M.Wait <= 0.f && !M.bGoes)
			{
				// Everybody to a crowd of their own.
				TArray<FVector> Taken;
				for (int32 k = 0; k < Mates.Num(); ++k) if (k != i && Mates[k].bGoes) Taken.Add(Mates[k].To);
				M.bGoes = Cluster(Door, Leash, Cm("MateRadius"), 4, M.To, Taken);
				if (M.bGoes) M.bIn = false; else { M.To = T.GetActorLocation(); M.Wait = 0.3f; }
			}
			const FVector D = (M.To - M.At) * FVector(1, 1, 0);
			const float Left = D.Size();
			if (Left > 60.f)
			{
				M.At += D.GetSafeNormal() * double(FMath::Min(MatePace * 100.f * Dt, Left));
				M.At.Z = C->Ground(FVector2f(M.At.X, M.At.Y), M.At.Z);
				M.Yaw = YawOf(FVector2f(float(D.X), float(D.Y)));
				M.Steps += MateLegs * Dt;
				if (Left > 180.f) continue;
			}
			if (!M.bGoes) { M.bIn = true; continue; } // nobody left, so back in and to the window
			M.bGoes = false; M.Wait = Wait(MateEvery); M.Bite = 0.f;
		}
	}

	void Deliver(float Dt)
	{
		const float Was = Ship;
		Ship += Dt;
		// The move does the digging. He is moved while nobody can see him.
		if (Was < Drills && Ship >= Drills) { Mounds.Reset(); Mounds.Add({ At, Now() }); Mounds.Add({ ShipTo, Now() + Under - Drills }); }
		if (Ship >= Drills && Ship < Under && T.Every("drill", 0.15f)) R.Fx()->Burst(At, 5, 0.8f, Sand, Card, 0.f);
		if (Was < Under && Ship >= Under) { At = ShipTo; T.SetActorLocationAndRotation(At, FRotator(0, Yaw, 0)); C->MarkTowersDirty(); R.Noise("SubletDrill", ShipTo); }
		if (Ship < Bursts) return;
		if (Was < Bursts)
		{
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
		if (Ship >= Shipped) Ship = -1.f;
	}

	/** Something that lies on the ground for a moment. */
	struct FMound { FVector At = FVector::ZeroVector; double From = 0; };
	FTransform Home;
	FVector At = FVector::ZeroVector, ShipTo = FVector::ZeroVector;
	EHome Lives = Hut;
	/** Until then he stays where he is. */
	double StandsUntil = 0;
	float Yaw = 0.f, Slam = -1.f, Ship = -1.f, PotIn = -1.f;
	/** How far each foot or wheel is above or below where the move has it, in cm, and how much of that counts right now. */
	float Lifts[6] = {}, Firm = 0.f;
	/** The blow right now: with the house, and with the claw on somebody right under him. */
	bool bSits = false, bUnder = false, bGranny = false;
	TArray<FMound> Mounds, Broken;
	bool bStands = false, bAway = false, bWalks = false, bFollowed = false;
	double FollowUntil = 0, HomeUntil = 0;
	int32 Prey = INDEX_NONE, Step = 0, Pots = 0;
	TArray<FVector> Way;
	TArray<FVector2f> Near;
	/** Whom he couldn't reach, and whom he has just run over. */
	TMap<int32, double> NotNow, Rolled;
	TArray<FGuest> Guests;
	TArray<FMate> Mates;
	mutable TMap<TPair<FName, int32>, FName> ForCache;
};

TArray<FString> FSublet::Moves()
{
	return { TEXT("Claw"), TEXT("Sit down on them"), TEXT("Get up"), TEXT("Settle"), TEXT("Granny throws"), TEXT("Grandpa throws"), TEXT("Check in (Grand Hotel)"), TEXT("Ship (parcel)"), TEXT("Knocked out"), TEXT("Back on his feet") };
}

TSharedPtr<FTowerAct> MakeSublet(ATowerActor& Tower) { return MakeShared<FSubletAct>(Tower); }
