// The corn field: standing corn on 78% of the map, lanes wherever you drive, surfers who take your lanes, and in wave 17 the combine. The numbers come from art/map-corn.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "CornAnimals.h"
#include "CornCritics.h"
#include "CornField.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "MapTrick.h"
#include "PhoneSleep.h"
#include "RoundGame.h"
#include "TankHats.h"
#include "Tasks/Task.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace CornTrick
{
	const TCHAR* Corn = TEXT("Corn");
	const FMapValue Height(Corn, TEXT("Height")), LaneWidth(Corn, TEXT("LaneWidth")), LaneWaves(Corn, TEXT("LaneWaves")), Follow(Corn, TEXT("Follow")), Share(Corn, TEXT("FollowShare")), Detour(Corn, TEXT("Detour")),
		ShowWays(Corn, TEXT("ShowWays")), ShowCorn(Corn, TEXT("ShowCorn")), Combed(Corn, TEXT("Combed")), Whole(Corn, TEXT("Whole")), Simple(Corn, TEXT("Simple")),
		CombineSpeed(Corn, TEXT("CombineSpeed")), CombineHurts(Corn, TEXT("CombineHurts")), BaleSeconds(Corn, TEXT("BaleSeconds")), CarBale(Corn, TEXT("CarBale")), CarHurts(Corn, TEXT("CarHurts")), BrendaFlattens(Corn, TEXT("BrendaFlattens")), ScoreSign(Corn, TEXT("ScoreSign")), CombineFlags(Corn, TEXT("CombineFlags")), KelvinJob(Corn, TEXT("KelvinJob"));
	const FLinearColor Straw(.86f, .66f, .2f), Paint(.75f, .12f, .08f), Gold(1.f, .72f, .1f), Dark(.08f, .09f, .1f);
	/** The combine: half its width, and the seconds between its two trips. */
	constexpr float HalfWide = 1200.f, Turns = 6.f;
	/** Flags along both sides of the way it is going to take: one every so many cm, and drawn up to this far from the camera. */
	constexpr float FlagEvery = 1600.f, FlagSight = 17000.f;
	/** From art/map-corn/pieces: half as thick as a surfer's bale, in cm. */
	constexpr float Fat = 48.f;
	/** The combine's four wheels: how far to the side, how far ahead and how big, in cm. */
	struct FWheel { float Side, Ahead, Radius; };
	const FWheel Wheels[] = { { -725.f, 190.f, 230.f }, { 725.f, 190.f, 230.f }, { -725.f, -470.f, 175.f }, { 725.f, -470.f, 175.f } };
}

class FCornTrick : public FMapTrick
{
public:
	void LieDown() { Field.LieDown(); }
	void StandUp() { Field.StandUp(); Trail.Reset(); }
	void BringAnimals() { Animals.Bring(Round()); }
	void CallCritics(int32 Score) { Critics.Call(Round(), Score); }

	virtual ~FCornTrick() override { if (Work.IsValid()) Work.Wait(); }

	virtual void Begin() override
	{
		// The routes never change. Walk them once instead of tracing every flag back to the start every frame.
		for (int32 Leg = 0; Leg < 2; ++Leg)
		{
			const TArray<FVector2f> Route = PathOf(Leg);
			const float Far = Length(Route);
			for (int32 i = 0; i * CornTrick::FlagEvery < Far; ++i)
			{
				FVector2f At, Face;
				if (!Along(Route, i * CornTrick::FlagEvery, At, Face)) break;
				FlagSpots[Leg].Add({ At, FVector2f(-Face.Y, Face.X) * CornTrick::HalfWide });
			}
		}
		if (!Field.Load(FGameData::Folder() / TEXT("corn-cells.bin.gz"))) return;
		const FWalkGrid& G = Crowd().Grid;
		const int32 Across = Field.Cols * FCornLanes::Cell;
		const auto At = [this, Across](int I) { return ToGame(Field.X0 + I % Across + .5f, Field.Y0 + I / Across + .5f); };
		Lanes.Start(Across, Field.Rows * FCornLanes::Cell, Field.X0, Field.Y0, [&](int I) { return G.HeightAt(At(I)) / 100.f; }, [&](int I) { return G.Left(At(I)); });
		for (UInstancedStaticMeshComponent* M : Field.Plant(*Home, [this](const FVector2f& P) { return High(P); })) Home->Keep(M);
	}

	virtual void NewRound() override
	{
		Flying.Reset(); OnLane.Reset(); Trail.Reset(); bCarBale = false;
		Field.StandUp();
		// Until the new field's routes arrive a surfer must stay off the old
		// harvest lanes. The worker owns a copy and can finish independently.
		Lanes.Way.clear(); Wait = 0.f; Turn = 0;
		bLast = true; bWaits = false;
		Critics.NewRound(Round());
		Animals.Clear();
		bRig = false; Rest = Raised = 0.f; Path.Reset(); // starting over in the middle of a harvest never ends the event
	}
	virtual void NewWave(int32 Wave) override { Field.NewWave(Wave); Critics.NewWave(); WaveNow = Wave; Trail.RemoveAll([&](const FTrail& T) { return !T.bForever && T.Wave + Lanes.Waves <= Wave; }); }

	virtual void Step(float Dt) override
	{
		using namespace CornTrick;
		if (!Field.IsThere()) return;
		// The F1 menu may have changed any of them.
		if (const int Waves = FMath::RoundToInt(LaneWaves.Get()); Lanes.Waves != Waves) { Lanes.Waves = Waves; Lanes.bDirty = Field.bLook = true; }
		if (Lanes.Detour != Detour) { Lanes.Detour = Detour; Lanes.bDirty = true; }

		if (const ABuggyPawn* C = Buggy())
		{
			const FVector2f P(C->GetActorLocation().X, C->GetActorLocation().Y);
			const bool bDown = C->GetState().GroundedWheels > 0;
			if (bDown && !bLast && FVector2f::Distance(P, LastAt) > 40.f && FVector2f::Distance(P, LastAt) < 1500.f)
			{
				// The lane already lies flat under the car. Check standing corn on
				// its leading edge, before knocking down the next strip.
				const float Half = LaneWidth * 50.f;
				const FVector2f Ahead = P + (P - LastAt).GetSafeNormal() * (Half + FCornLanes::Cell * 50.f);
				Critics.Drive(Round(), P, Field.Grows(P) && Field.IsStanding(Ahead), true);
				Field.Drive(LastAt, P, Half);
				Remember(LastAt, P, false);
				LastAt = P;
			}
			else if (!bDown || bLast || FVector2f::Distance(P, LastAt) >= 1500.f) LastAt = P;
			bLast = !bDown;
			if (!bDown) Critics.Drive(Round(), P, false, false);
		}
		Critics.Step(Round(), Dt);
		Animals.Step(Round(), Field, Dt);
		Think(Dt);
	}

	virtual void Flatten(const FVector2f& From, const FVector2f& To, float Half) override
	{
		if (!Field.IsThere() || !CornTrick::BrendaFlattens.On()) return;
		Field.Drive(From, To, Half);
		Remember(From, To, false);
	}

	// ---- everybody who follows

	virtual void Moved(FSurfer& S, float Dt) override
	{
		// Somebody on a road who comes near a lane that's worth it leaves the road for good. A few of them look in every step.
		if (S.Mood != ESurferMood::Walk || (++Turn + S.Id) % 8 != 0 || S.Along < 14.f || !Follows(S)) return;
		if (!Lanes.Wants(S.Pos.X / 100.f, -S.Pos.Y / 100.f, false)) return;
		S.bFree = true; S.LeaveAt = S.Along; S.Gate = INDEX_NONE;
	}

	virtual FVector2f Way(FSurfer& S, const FVector2f& Wants) override
	{
		if (!Follows(S)) return Wants;
		const float X = S.Pos.X / 100.f, Y = -S.Pos.Y / 100.f;
		const bool bWas = OnLane.Contains(S.Id);
		float Dx = 0.f, Dy = 0.f;
		if (!Lanes.Wants(X, Y, bWas) || !Lanes.Down(X, Y, Dx, Dy)) { if (bWas) OnLane.Remove(S.Id); return Wants; }
		// Whoever takes a lane forgets the gate they had in mind.
		if (!bWas) { OnLane.Add(S.Id); S.Gate = INDEX_NONE; }
		return FVector2f(Dx, -Dy);
	}

	// The intake catches the car before it reaches a wall. Leave the rear ramp clear too.
	virtual bool CanPutBack(const FVector& At, float Clearance) const override
	{
		if (!bRig || Rest > 0.f) return true;
		const FVector2f From = FVector2f(At.X, At.Y) - Rig;
		const float AlongRig = From | Nose;
		return AlongRig < -2230.f - Clearance || AlongRig > 1120.f + Clearance ||
			FMath::Abs(From | FVector2f(-Nose.Y, Nose.X)) > CornTrick::HalfWide + Clearance;
	}

	// ---- the harvest

	virtual void EventSoon() override { for (const FName N : { FName("Combine"), FName("Combine_Wheel"), FName("Combine_Leg"), FName("Hay_Bale"), FName("Car_Bale") }) if (Art().Has(N)) Art().Need(N); }
	virtual void EventBegins() override
	{
		EventSoon();
		Trip = 0; Gone = 0.f; Rest = 0.f; Raised = 0.f; Golden = 0; bWaits = false;
		Path = PathOf(0);
		if (Path.Num() < 2) return;
		Rig = Path[0]; bRig = true;
		Round().Noise2D("GlareHorn");
	}

	virtual void EventStep(float Dt) override
	{
		using namespace CornTrick;
		MoveBales(Dt);
		if (!bRig) return;
		if (Rest > 0.f)
		{
			Rest -= Dt;
			if (Rest > 0.f) return;
			Path = PathOf(1); Gone = 0.f; Trip = 1;
			if (Path.Num() < 2) { bRig = false; return; }
			Rig = Path[0];
		}
		const FVector2f Was = Rig;
		Gone += CombineSpeed * 100.f * Dt;
		if (!Along(Path, Gone, Rig, Nose))
		{
			if (Trip) { bRig = false; Home->Clock.StopNow(); } else Rest = Turns;
			return;
		}
		Field.Mow(Was, Rig, HalfWide);
		Remember(Was, Rig, true);

		// It lifts its front like a skirt and steps over towers.
		bool bTower = FVector2f::Distance(Rig, Round().Map().Tank) < 4000.f;
		for (const ATowerActor* T : Round().AllTowers()) bTower |= T && FVector::DistSquared2D(T->GetActorLocation(), FVector(Rig.X, Rig.Y, 0)) < FMath::Square(2200.);
		Raised = FMath::FInterpTo(Raised, bTower ? 1200.f : 0.f, Dt, 2.5f);

		// Two golden bales on the way, one on each trip.
		if (Home->Plan && Golden < Home->Plan->Chests && Gone > Length(Path) * .5f && Golden <= Trip) { Chests(Rig - Nose * 1800.f, Trip ? Home->Plan->Chests - Golden : 1, 0.f, true); Golden = Trip ? Home->Plan->Chests : 1; }
		if (Raised > 500.f) return;
		const FVector2f Side(-Nose.Y, Nose.X), Mouth = Rig + Nose * 700.f;
		for (FSurfer* S : Crowd().Gather(Mouth, HalfWide * 1.1f))
		{
			const FVector2f D = S->Flat() - Mouth;
			if (!IsLight(*S) || FMath::Abs(D | Nose) > 350.f || FMath::Abs(D | Side) > HalfWide) continue;
			Crowd().Hurt(*S, S->MaxHealth * CombineHurts / 100.f, { INDEX_NONE, "Combine" });
			if (S->bDead || !Crowd().Hold(*S, 1.1f + BaleSeconds, ESurferClip::Bubble, true)) continue;
			S->HoldClip = Crowd().Has(*S, ESurferClip::Baled) ? ESurferClip::Baled : ESurferClip::Bubble;
			Flying.Add({ S->Id, 0.f, D | Side, S->Flat(), FVector2f::ZeroVector, false });
			if (!Home->EventByHand()) FTankHats::Add("Baled");
		}
		if (ABuggyPawn* C = Buggy(); C && C->IsFree() && !bCarBale && Round().GetPhase() != ERoundPhase::Lost)
		{
			const FVector P = C->GetActorLocation();
			const FVector2f D = FVector2f(P.X, P.Y) - Mouth;
			if (FMath::Abs(D | Nose) < 420.f && FMath::Abs(D | Side) < HalfWide && P.Z - High(Mouth) < 420.f)
			{
				bCarBale = true; BaleLeft = CarBale;
				const FVector Out = OnGround(Rig - Nose * 3400.f);
				C->PlaceAt(Out, FVector(-Nose.X, -Nose.Y, 0), 0.f, false);
				C->HoldAt(Out);
				Round().HurtCar(CarHurts, TEXT("The combine"));
				if (C->IsFree() || Round().IsOver()) bCarBale = false;
				Round().Noise("CarHit", Out);
			}
		}
	}

	virtual void EventEnds() override
	{
		bRig = false; Path.Reset();
		FreeCar();
		for (FBale& B : Flying) if (FSurfer* S = Find(B.Id)) Untie(*S);
		Flying.Reset();
	}
	// ---- what a save keeps: the critics' wave, and the harvest wherever it is, with everybody in a bale and the car's own
	virtual void EventResumes() override { EventSoon(); }
	virtual void Keep(FMapKeep& K) override
	{
		Critics.Keep(K);
		Animals.Keep(K);
		// Every eighth walker checks for a shortcut. Keep the phase and the unfinished strip under the car.
		int32 Phase = Turn % 8;
		K(TEXT("lanePhase"), Phase, 0, 7);
		if (K.Reads()) Turn = Phase;
		K(TEXT("lastAt"), LastAt); K(TEXT("offGround"), bLast);
		K(TEXT("rig"), bRig); K(TEXT("rigTrip"), Trip, 0, 1); K(TEXT("rigGone"), Gone, 0.f, 1e7f); K(TEXT("rigRest"), Rest, 0.f, 600.f);
		K(TEXT("rigRaised"), Raised, 0.f, 1200.f); K(TEXT("rigGolden"), Golden, 0, 100);
		K(TEXT("carBale"), bCarBale); K(TEXT("carBaleLeft"), BaleLeft, 0.f, 60.f);
		K.List(TEXT("bales"), Flying, [](FMapKeep& One, FBale& B)
		{
			if (One.Reads()) B = FBale{ INDEX_NONE, 0.f, 0.f, FVector2f::ZeroVector, FVector2f::ZeroVector, false };
			One.Who(TEXT("who"), B.Id); One(TEXT("time"), B.Time, 0.f, 600.f); One(TEXT("side"), B.Side, -5000.f, 5000.f);
			One(TEXT("at"), B.At); One(TEXT("vel"), B.Vel); One(TEXT("out"), B.bOut);
		}, 400);

		// The corn that lies flat decides which ways the surfers take, so the next wave walks differently without it.
		// Rows of three: the first patch, how many in a row, and the wave they were laid down in.
		TArray<int32> Flat;
		const std::vector<int16_t>& Last = Lanes.LaidDown();
		const int32 Patches = int32(Last.size());
		if (!K.Reads()) for (int32 i = 0; i < Patches;)
		{
			int32 j = i + 1;
			while (j < Patches && Last[j] == Last[i]) ++j;
			if (Lanes.IsFlat(i)) { Flat.Add(i); Flat.Add(j - i); Flat.Add(Last[i]); }
			i = j;
		}
		const bool bKnown = K.Reads() && K.Has(TEXT("flat"));
		K(TEXT("flat"), Flat, 60000);
		// A save that names the flat patches knows how far the combine came. Without it, a harvest that is over has mown both of its ways whole.
		if (bKnown) Field.StandUp();
		if (K.Reads())
		{
			for (int32 r = 0; r + 2 < Flat.Num(); r += 3)
			{
				const int32 From = Flat[r];
				if (From < 0 || From >= Patches || Flat[r + 1] < 1) continue;
				// A wave that hasn't come yet can't have laid anything down.
				const int32 In = Flat[r + 2] >= FCornLanes::Always ? int32(FCornLanes::Always) : FMath::Clamp(Flat[r + 2], -99, WaveNow);
				for (int32 i = From, End = From + FMath::Min(Flat[r + 1], Patches - From); i < End; ++i) Lanes.PutBack(i, int16(In));
			}
			if (Flat.Num()) Field.bLook = true;
		}
		// The lines of the lanes on the map.
		bLinesKept = K.Reads() && K.Has(TEXT("lanes"));
		K.List(TEXT("lanes"), Trail, [this](FMapKeep& One, FTrail& T)
		{
			if (One.Reads()) T = FTrail{ {}, WaveNow, false };
			One(TEXT("points"), T.Points, 200); One(TEXT("wave"), T.Wave, -99, 100000); One(TEXT("forever"), T.bForever);
			if (One.Reads()) T.Wave = FMath::Min(T.Wave, WaveNow);
		}, 250);
		if (K.Reads()) Trail.RemoveAll([](const FTrail& T) { return T.Points.Num() < 2; });
		K.Who(TEXT("onLane"), OnLane);
		// The crowd moves before the map's first tick. Without a route it leaves the
		// lane immediately, even though the mown ground itself is already back.
		bool bRouted = !Lanes.Way.empty();
		bool bUpdateDue = Lanes.bDirty;
		K(TEXT("routed"), bRouted);
		K(TEXT("routeChanged"), bUpdateDue);
		K(TEXT("routeWait"), Wait, -1e7f, 1.f);
		if (K.Reads() && Field.IsThere() && (bRouted || OnLane.Num()))
		{
			Lanes.Waves = FMath::RoundToInt(CornTrick::LaneWaves.Get());
			Lanes.Detour = CornTrick::Detour;
			Lanes.bDirty = true;
			Lanes.Update();
		}
		// Rebuilding the route above also clears the dirty flag. Keep the request
		// for the next scheduled update if new ground had just been flattened.
		if (K.Reads() && K.Has(TEXT("routeChanged"))) Lanes.bDirty = bUpdateDue;
	}
	virtual void Restored() override
	{
		using namespace CornTrick;
		if (!IsEventOn() || !bRig)
		{
			// Without its event there's no combine, and nobody is in a bale.
			bRig = bCarBale = false; Rest = Raised = 0.f; Path.Reset(); Flying.Reset();
			return;
		}
		// Where it is on its way, and everything behind it lies mown again. A save that brought the map's lines has these among them.
		Path = PathOf(Trip);
		if (Path.Num() < 2) { bRig = false; Flying.Reset(); bCarBale = false; return; }
		TArray<FTrail> Lines;
		if (bLinesKept) Lines = Trail;
		if (Trip) MowTo(PathOf(0), 1e9f);
		if (!Along(Path, Gone, Rig, Nose)) { Gone = Length(Path); Rig = Path.Last(); Nose = (Path.Last() - Path[Path.Num() - 2]).GetSafeNormal(); }
		MowTo(Path, Gone);
		if (bLinesKept) Trail = MoveTemp(Lines);
		// Nobody is held when a moment is loaded, so the bales take hold of their own again.
		for (int32 i = Flying.Num() - 1; i >= 0; --i)
		{
			FBale& B = Flying[i];
			FSurfer* S = Find(B.Id);
			if (!S || !IsLight(*S) || !Crowd().Hold(*S, FMath::Max(1.1f + BaleSeconds - B.Time, .2f), ESurferClip::Bubble, true)) { Flying.RemoveAtSwap(i); continue; }
			S->HoldClip = Crowd().Has(*S, ESurferClip::Baled) ? ESurferClip::Baled : ESurferClip::Bubble;
			if (B.Vel.Size() > 5000.f) B.Vel = B.Vel.GetSafeNormal() * 5000.f;
		}
		ABuggyPawn* C = bCarBale ? Buggy() : nullptr;
		if (C) C->HoldAt(C->GetActorLocation()); else bCarBale = false;
	}
	virtual void EventPast() override
	{
		for (int32 k = 0; k < 2; ++k)
		{
			const TArray<FVector2f> P = PathOf(k);
			for (int32 i = 1; i < P.Num(); ++i)
			{
				Field.Mow(P[i - 1], P[i], CornTrick::HalfWide);
				Remember(P[i - 1], P[i], true);
			}
		}
	}

	virtual void Lines(TArray<FMapLine>& Out) override
	{
		for (const FTrail& T : Trail)
		{
			FMapLine L;
			L.Color = CornTrick::Straw; L.Width = T.bForever ? 7.f : 3.f;
			L.Points = T.Points;
			Out.Add(MoveTemp(L));
		}
	}

	virtual void Draw() override
	{
		using namespace CornTrick;
		const FViewCull& CornView = FViewCull::Current(Home ? Home->GetWorld() : nullptr);
		const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(Home, 0);
		const FVector CornEye = (FViewCull::bCutSafe && CornView.bHasCamera) ? CornView.Eye : (Cam ? Cam->GetCameraLocation() : FVector::ZeroVector);
		Field.Height = Height; Field.Whole = Whole; Field.Simple = Simple; Field.bShow = ShowCorn.On(); Field.bStraw = Combed.On();
		Field.Show(CornEye);
		if (ShowWays.On() && Lanes.Way.size()) DrawWays();
		DrawBales();
		DrawCombine();
		if (CombineFlags.On()) DrawFlags(CornEye);
		const auto Plain = [this](const FVector& Middle, const FVector& Size, const FLinearColor& Color, bool bBall) { Put(bBall ? EToyShape::Sphere : EToyShape::Cube, Middle, Size, Color); };
		Critics.Draw(Round(), Art(), Shows("Critics"), Plain);
		DrawSign();
		DrawKelvin();
		Animals.Draw(Art(), [this](FName Piece) { return Shows(Piece); }, Plain);
	}

private:
	struct FTrail { TArray<FVector2f> Points; int32 Wave; bool bForever; };
	struct FBale { int32 Id; float Time, Side; FVector2f At, Vel; bool bOut; };

	/** Whoever went through the combine: hay around the surfers, and around the car. */
	void DrawBales()
	{
		using namespace CornTrick;
		const bool bHay = Flying.Num() && Shows("Hay_Bale");
		for (const FBale& B : Flying)
		{
			const FSurfer* S = B.Time > 1.1f ? Find(B.Id) : nullptr;
			if (!S) continue;
			const bool bTied = S->HoldClip == ESurferClip::Baled;
			const FQuat Lies = FQuat(FRotator(0, S->Yaw, 0)) * FQuat(bTied ? FVector::ForwardVector : FVector::RightVector, FMath::DegreesToRadians(S->Tilt));
			// Tied in, he and his bale have the same middle. Everybody else stands in theirs, up to the arms.
			if (bHay && bTied) Art().Put("Hay_Bale", FTransform(Lies * FPropArt::Facing(0.f), S->Pos, FVector(S->Size)));
			else if (bHay) Art().Put("Hay_Bale", FTransform(Lies * FQuat(FVector::RightVector, HALF_PI) * FPropArt::Facing(0.f), S->Pos + Lies.RotateVector(FVector(0, 0, 80.f * S->Size)), FVector(1.35f * S->Size)));
			else if (bTied) Put(EToyShape::Cylinder, S->Pos, FVector(96, 96, 110) * S->Size, Straw, Lies * FQuat(FVector::RightVector, HALF_PI));
			else Put(EToyShape::Cylinder, S->Pos + FVector(0, 0, 80), FVector(170, 170, 150), Straw, FQuat(FRotator(90, S->Yaw, 0)));
		}
		const ABuggyPawn* C = bCarBale ? Buggy() : nullptr;
		if (!C) return;
		const FVector At = C->GetActorLocation();
		const float Yaw = C->GetActorRotation().Yaw;
		// It rocks from side to side, and more and more until it bursts.
		if (Shows("Car_Bale")) Art().Put("Car_Bale", FTransform(FQuat(FRotator(0, Yaw, 0)) * FQuat(FVector::ForwardVector, .16f * FMath::Sin((float)Now() * 17.f) * FMath::Clamp(1.4f - BaleLeft, .3f, 1.f)) * FPropArt::Facing(0.f), At + FVector(0, 0, 40), FVector(FMath::Max(C->GetSize(), .5f))));
		else Put(EToyShape::Cylinder, At + FVector(0, 0, 40), FVector(420, 420, 560), Straw, FQuat(FRotator(90, Yaw, 0)));
	}

	void DrawCombine()
	{
		using namespace CornTrick;
		const bool bSoon = Home->Clock.Stage == EMapEvent::Soon && !bRig;
		if (bSoon && Path.IsEmpty()) Path = PathOf(0);
		const bool bThere = bRig && Rest <= 0.f;
		FVector2f At = Rig, Face = Nose;
		if (bSoon && Path.Num() > 1) { Face = (Path[1] - Path[0]).GetSafeNormal(); At = Path[0] - Face * 1500.f; }
		const FQuat Q(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Face.Y, Face.X)), 0));
		const FVector P = OnGround(At, Raised);
		const auto Bit = [&](EToyShape Shape, const FVector& Where, const FVector& Size, const FLinearColor& Color, const FRotator& Turned = FRotator::ZeroRotator, float Glow = 0.f) { Put(Shape, P + Q.RotateVector(Where), Size, Color, Q * FQuat(Turned), Glow); };
		// Its back is a ramp that drives.
		const FVector BodyAt(-150, 0, 420), BodySize(1100, 1500, 760);
		const FRotator Tail(28, 0, 0);
		const FVector TailAt(-1400, 0, 385), TailSize(1660, 1500, 60);
		if (!Body && bThere) { Body = Wall(EToyShape::Cube, BodySize); Ramp = Wall(EToyShape::Cube, TailSize); }
		Place(Body, FTransform(Q, P + Q.RotateVector(BodyAt)), bThere);
		Place(Ramp, FTransform(Q * FQuat(Tail), P + Q.RotateVector(TailAt)), bThere);
		if (!bThere && !bSoon) return;
		if (Shows("Combine") && Shows("Combine_Wheel") && Shows("Combine_Leg"))
		{
			const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Face.Y, Face.X)), Time = (float)FMath::Fmod(Now(), 400.);
			Art().Put("Combine", FTransform(FPropArt::Facing(Yaw), P), "Combine_Drive", bThere ? Time : Time * .25f, &RigMemo);
			// Wheels stay on the ground. Over a tower it stands on long legs, like somebody who lifts her skirt over a puddle.
			for (int32 i = 0; i < 4; ++i)
			{
				const FWheel& W = Wheels[i];
				const FVector2f Spot = At + Face * W.Ahead + FVector2f(-Face.Y, Face.X) * W.Side;
				const FVector Hub(Spot.X, Spot.Y, FMath::Min(High(Spot), P.Z) + W.Radius), Top = P + Q.RotateVector(FVector(W.Ahead, W.Side, W.Radius));
				Art().Put("Combine_Wheel", FTransform(FPropArt::Facing(Yaw) * FQuat(FVector::ForwardVector, bThere ? -FMath::Fmod(Gone / W.Radius, UE_TWO_PI) : 0.f), Hub, FVector(1.6f, W.Radius / 100.f, W.Radius / 100.f)), NAME_None, 0.f, &WheelMemo[i]);
				if (Top.Z - Hub.Z > 20.) Art().Put("Combine_Leg", FTransform(FPropArt::Facing(Yaw), Hub, FVector(.9f, .9f, (Top.Z - Hub.Z) / 100.)));
			}
			return;
		}
		const float Spin = bThere ? (float)Now() * -260.f : 0.f;
		Bit(EToyShape::Cube, BodyAt, BodySize, Paint);
		Bit(EToyShape::Cube, TailAt, TailSize, Dark, Tail);
		Bit(EToyShape::Cube, FVector(150, 0, 1000), FVector(420, 520, 420), FLinearColor(.5f, .8f, .9f));
		Bit(EToyShape::Sphere, FVector(150, 0, 1060), FVector(240, 240, 300), FLinearColor(.95f, .95f, .92f)); // she has a license
		Bit(EToyShape::Cylinder, FVector(700, 0, 180), FVector(300, 300, HalfWide * 2.f), Straw, FRotator(0, 0, 90));
		for (int32 i = 0; i < 6; ++i) Bit(EToyShape::Cube, FVector(700, 0, 180), FVector(330, HalfWide * 2.f, 14), Dark, FRotator(Spin + i * 30.f, 0, 0));
		for (const float Y : { -650.f, 650.f }) for (const float X : { -500.f, 250.f }) Bit(EToyShape::Cylinder, FVector(X, Y, 150), FVector(320, 320, 160), Dark, FRotator(0, 0, 90));
		Bit(EToyShape::Sphere, FVector(150, 0, 1290), FVector(120), Gold, FRotator::ZeroRotator, 2.f + 2.f * FMath::Sin(GFrameCounter * .15f));
	}

	/** The way in front of the combine, for a driver who looks across standing corn: flags on poles that stick out of it. They are gone where it has been. */
	void DrawFlags(const FVector& Eye)
	{
		using namespace CornTrick;
		const bool bSoon = Home->Clock.Stage == EMapEvent::Soon && !bRig;
		if (!bSoon && !bRig) return;
		// While it turns around, the flags already stand along its way back.
		const bool bTurns = bRig && Rest > 0.f;
		const auto& Spots = FlagSpots[bSoon ? 0 : bTurns ? 1 : Trip];
		const float From = bSoon || bTurns ? 0.f : Gone + 900.f, Wave = (float)FMath::Fmod(Now(), 400.) * 5.f, Tall = Height * 100.f + 190.f;
		for (int32 i = FMath::CeilToInt(From / FlagEvery); i < Spots.Num(); ++i)
		{
			const FFlagSpot& Spot = Spots[i];
			if (FVector2f::DistSquared(Spot.At, FVector2f(Eye.X, Eye.Y)) > FMath::Square(FlagSight)) continue;
			for (const float Side : { -1.f, 1.f })
			{
				const FVector Foot = OnGround(Spot.At + Spot.Offset * Side);
				const FQuat Blows(FRotator(0, 25.f * FMath::Sin(Wave + i * .9f), 0));
				Put(EToyShape::Cylinder, Foot + FVector(0, 0, Tall * .5f), FVector(12, 12, Tall), FLinearColor::White);
				Put(EToyShape::Cube, Foot + FVector(0, 0, Tall - 40.f) + Blows.RotateVector(FVector(62, 0, 0)), FVector(120, 6, 75), i % 2 ? Paint : Gold, Blows, .6f);
			}
		}
	}

	/** King Kelvin lost his kingdom at the dam. Now he helps the scarecrow, and birds sit on him. Nobody can hurt him, but cars can't drive through him. */
	void DrawKelvin()
	{
		using namespace CornTrick;
		static const FMapZone* Site = FMapTables::Zone(FName(Corn), "KelvinJob");
		const FMapZone* Z = KelvinJob.On() ? Site : nullptr;
		if (Z && !Kelvin) Kelvin = Wall(EToyShape::Cube, FVector(200, 300, 560));
		if (!Z) { Place(Kelvin, FTransform::Identity, false); return; }
		const FVector2f Look = Z->Way();
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Look.Y, Look.X));
		const FVector At = OnGround(Z->At);
		Place(Kelvin, FTransform(FRotator(0, Yaw, 0), At + FVector(0, 0, 280)), true);
		if (!Shows("Kelvin_Job"))
		{
			const FLinearColor Skin(.95f, .6f, .5f);
			Put(EToyShape::Cube, At + FVector(0, 0, 170), FVector(150, 200, 340), Skin, FQuat(FRotator(0, Yaw, 0)));
			Put(EToyShape::Cube, At + FVector(0, 0, 310), FVector(70, 560, 70), Skin, FQuat(FRotator(0, Yaw, 0)));
			Put(EToyShape::Sphere, At + FVector(0, 0, 410), FVector(170), Skin);
			Put(EToyShape::Cylinder, At + FVector(0, 0, 500), FVector(150, 150, 60), Gold);
			return;
		}
		Art().Put("Kelvin_Job", FTransform(FPropArt::Facing(Yaw), At), "Kelvin_Work", (float)FMath::Fmod(Now(), 400.), &KelvinMemo);
	}

	/** The farm's board beside the road: the best circle of this round. */
	void DrawSign()
	{
		using namespace CornTrick;
		static const FMapZone* Site = FMapTables::Zone(FName(Corn), "ScoreSign");
		const FMapZone* Z = ScoreSign.On() ? Site : nullptr;
		if (!Z) return;
		const FVector2f Look = Z->Way();
		const FTransform At(FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(Look.Y, Look.X))), OnGround(Z->At));
		if (Shows("Farm_Board")) Art().Put("Farm_Board", At);
		else Put(EToyShape::Cube, At.TransformPosition(FVector(0, 0, 250)), FVector(600, 25, 330), Gold, At.GetRotation());
		const int32 Best = Critics.BestToday();
		if (!Best) return;
		const FName Card = FCornCritics::CardName(Best);
		if (Shows(Card)) Art().Put(Card, FTransform(FQuat::Identity, FVector(155, 14, 300), FVector(.72f)) * At);
		else for (int32 i = 0; i < Best; ++i)
			Put(EToyShape::Cube, At.TransformPosition(FVector(75 + i % 5 * 36, 22, 330 - i / 5 * 90)), FVector(14, 12, 65), Dark, At.GetRotation());
	}

	/** Which way everybody takes from the flat patches. */
	void DrawWays()
	{
		int32 Left = 700;
		for (int32 i = 0; i < Field.Stands.Num() && Left > 0; ++i)
		{
			if (!Field.Stands[i] || !Lanes.IsFlat(i) || (i % Field.Cols + i / Field.Cols) % 2) continue;
			const FVector2f P = Field.MiddleOf(i);
			float Dx = 0.f, Dy = 0.f;
			if (!Lanes.Down(P.X / 100.f, -P.Y / 100.f, Dx, Dy)) continue;
			--Left;
			const FVector D(Dx, -Dy, 0);
			Put(EToyShape::Cone, OnGround(P, 90.f), FVector(70, 70, 190), CornTrick::Gold, FQuat::FindBetweenNormals(FVector::UpVector, D), .8f);
		}
	}

	bool Follows(const FSurfer& S) const
	{
		return CornTrick::Follow.On() && !S.Info->bBoss && !S.Info->bFlies && !S.Info->bHuntsCar && S.Info->BurstInto.IsNone() && (S.Id * 61) % 100 < CornTrick::Share;
	}

	/** Works out the ways again when something got flat, at most once a second and on another thread. */
	void Think(float Dt)
	{
		Wait -= Dt;
		if (bWaits)
		{
			if (!Work.IsCompleted()) return;
			bWaits = false;
			Lanes.Way = MoveTemp(Work.GetResult());
		}
		if (Wait > 0.f || !Lanes.bDirty) return;
		Wait = 1.f; bWaits = true;
		Lanes.bDirty = false;
		Work = FPhoneSleep::LaunchFrugal(TEXT("Lanes in the corn"), [Copy = Lanes]() mutable { Copy.bDirty = true; Copy.Update(); return MoveTemp(Copy.Way); });
	}

	void Remember(const FVector2f& A, const FVector2f& B, bool bForever)
	{
		if (Trail.Num())
		{
			FTrail& T = Trail.Last();
			if (T.bForever == bForever && T.Wave == WaveNow && T.Points.Num() < 200 && FVector2f::Distance(T.Points.Last(), A) < 900.f)
			{
				if (FVector2f::Distance(T.Points.Last(), B) > 800.f) T.Points.Add(B);
				return;
			}
		}
		if (Trail.Num() >= 250) Trail.RemoveAt(0);
		Trail.Add({ { A, B }, WaveNow, bForever });
	}

	/** The corn along a path lies flat as far as the combine has come. */
	void MowTo(const TArray<FVector2f>& P, float Far)
	{
		for (int32 i = 1; i < P.Num() && Far > 0.f; ++i)
		{
			const float L = FVector2f::Distance(P[i - 1], P[i]);
			const FVector2f To = Far >= L ? P[i] : P[i - 1] + (P[i] - P[i - 1]).GetSafeNormal() * Far;
			Field.Mow(P[i - 1], To, CornTrick::HalfWide);
			Remember(P[i - 1], To, true);
			Far -= L;
		}
	}

	TArray<FVector2f> PathOf(int32 Which) const
	{
		TArray<FVector2f> P;
		const FName Name = Which ? FName("Back") : FName("There");
		for (const FMapZone* Z : FMapTables::Zones(FName(CornTrick::Corn), "HarvestPath")) if (Z->Name == Name) { if (P.IsEmpty()) P.Add(Z->At); P.Add(Z->To); }
		return P;
	}
	static float Length(const TArray<FVector2f>& P) { float L = 0.f; for (int32 i = 1; i < P.Num(); ++i) L += FVector2f::Distance(P[i - 1], P[i]); return L; }
	static bool Along(const TArray<FVector2f>& P, float Far, FVector2f& At, FVector2f& Ahead)
	{
		for (int32 i = 1; i < P.Num(); ++i)
		{
			const float L = FVector2f::Distance(P[i - 1], P[i]);
			if (Far > L) { Far -= L; continue; }
			Ahead = (P[i] - P[i - 1]).GetSafeNormal();
			At = P[i - 1] + Ahead * Far;
			return true;
		}
		return false;
	}

	FSurfer* Find(int32 Id) const { return Crowd().Find(Id); }
	void Untie(FSurfer& S) const { S.Tilt = 0.f; if (S.Mood == ESurferMood::Held) Crowd().LetGo(S, FVector(0, 0, 420)); }

	/** In at the front, out at the back a second later, and then they roll downhill for a while. */
	void MoveBales(float Dt)
	{
		for (int32 i = Flying.Num() - 1; i >= 0; --i)
		{
			FBale& B = Flying[i];
			FSurfer* S = Find(B.Id);
			B.Time += Dt;
			if (!S || S->Mood != ESurferMood::Held) { if (S) S->Tilt = 0.f; Flying.RemoveAtSwap(i); continue; }
			const FVector2f Side(-Nose.Y, Nose.X);
			if (B.Time < 1.1f) { const FVector2f In = Rig + Side * B.Side * .3f; S->Pos = OnGround(In, 300.f); continue; }
			if (!B.bOut) { B.bOut = true; B.At = Rig + Side * B.Side * .5f - Nose * 2500.f; B.Vel = -Nose * 350.f; Round().Fx()->Foam(OnGround(B.At, 100.f), .8f); }
			SlideOn(B.At, B.Vel, FVector2f::ZeroVector, .1f, .2f, Dt);
			const bool bTied = S->HoldClip == ESurferClip::Baled;
			const float Speed = B.Vel.Size();
			S->Pos = OnGround(B.At, bTied ? CornTrick::Fat * S->Size : 0.f);
			// Tied in, he lies across his way and rolls exactly as far as he gets.
			if (bTied && Speed > 20.f) S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(B.Vel.Y, B.Vel.X)) + 90.f;
			S->Tilt = FMath::Fmod(S->Tilt + Speed * Dt * (bTied ? FMath::RadiansToDegrees(1.f / (CornTrick::Fat * FMath::Max(S->Size, .2f))) : .7f), 360.f);
			if (B.Time > 1.1f + CornTrick::BaleSeconds - .1f) { Untie(*S); Flying.RemoveAtSwap(i); }
		}
		if (!bCarBale) return;
		if (const ABuggyPawn* C = Buggy(); !C || C->IsFree() || Round().IsOver()) { bCarBale = false; return; }
		BaleLeft -= Dt;
		if (BaleLeft <= 0.f) FreeCar();
	}

	/** Out of the bale, with full boost. */
	void FreeCar()
	{
		if (!bCarBale) return;
		bCarBale = false;
		ABuggyPawn* C = Buggy();
		if (!C || C->IsFree() || Round().IsOver()) return;
		C->LetGo();
		C->AddBoost(1.f);
		const FVector F = C->GetActorForwardVector().GetSafeNormal2D();
		C->Toss(F * 1300. + FVector(0, 0, 650));
		Round().Fx()->Burst(C->GetActorLocation(), 60, 1.8f, CornTrick::Straw, CornTrick::Gold, .2f);
		Round().Noise("BigBang", C->GetActorLocation(), .6f);
	}

	FCornField Field;
	FCornLanes& Lanes = Field.Lanes;
	TArray<FTrail> Trail;
	bool bLinesKept = false;
	TArray<FBale> Flying;
	TSet<int32> OnLane;
	UE::Tasks::TTask<std::vector<float>> Work;
	TArray<FVector2f> Path;
	struct FFlagSpot { FVector2f At, Offset; };
	TArray<FFlagSpot> FlagSpots[2];
	int32 WaveNow = 1, Trip = 0, Golden = 0;
	uint32 Turn = 0;
	float Wait = 0.f, Gone = 0.f, Rest = 0.f, Raised = 0.f, BaleLeft = 0.f;
	FVector2f LastAt = FVector2f::ZeroVector, Rig = FVector2f::ZeroVector, Nose = FVector2f(1.f, 0.f);
	bool bLast = true, bWaits = false, bRig = false, bCarBale = false;
	FPropMemo RigMemo, WheelMemo[4], KelvinMemo;
	FCornCritics Critics;
	FCornAnimals Animals;
	UStaticMeshComponent* Body = nullptr;
	UStaticMeshComponent* Ramp = nullptr;
	UStaticMeshComponent* Kelvin = nullptr;
};

static FMapTrickMaker CornMaker(TEXT("Corn"), [] { return TUniquePtr<FMapTrick>(new FCornTrick); });

static FTunePageMaker CornPage(TEXT("Corn"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Corn"));
	FMapTables::Lines(P, "Corn", { TEXT("Height"), TEXT("LaneWidth"), TEXT("LaneWaves"), TEXT("Follow"), TEXT("FollowShare"), TEXT("Detour"), TEXT("ShowWays") });
	P.Action(TEXT("The critics come: 10 out of 10"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.CallCritics(10); }));
	P.Action(TEXT("The critics come: 5 out of 10"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.CallCritics(5); }));
	P.Action(TEXT("The critics come: 1 out of 10"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.CallCritics(1); }));
	FMapTables::Lines(P, "Corn", { TEXT("Circles"), TEXT("CircleLeast"), TEXT("CircleMost"), TEXT("CircleStrict"), TEXT("CircleTakes"), TEXT("CircleShare"), TEXT("CircleXp"), TEXT("CriticsFront"), TEXT("CriticsFar"), TEXT("CriticsHigh"), TEXT("CriticsSide"), TEXT("CriticsReads"), TEXT("ScoreSign"), TEXT("KelvinJob"), TEXT("BrendaFlattens") });
	P.Action(TEXT("A crow, a hen and a pig ahead of the car"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.BringAnimals(); }));
	FMapTables::Lines(P, "Corn", { TEXT("Animals"), TEXT("AnimalsMany"), TEXT("AnimalsShy") });
	P.Action(TEXT("Flatten all corn"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.LieDown(); }));
	P.Action(TEXT("Stand all corn up"), AMapTricks::Do<FCornTrick>(Me, [](FCornTrick& T) { T.StandUp(); }));
	FMapTables::Lines(P, "Corn", { TEXT("ShowCorn"), TEXT("Combed"), TEXT("Whole"), TEXT("Simple"), TEXT("CombineFlags"), TEXT("CombineSpeed"), TEXT("CombineHurts"), TEXT("BaleSeconds"), TEXT("CarBale"), TEXT("CarHurts") });
	AMapTricks::WaveLines(P, TEXT("Corn"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Corn")); });
