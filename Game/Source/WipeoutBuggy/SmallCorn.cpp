// The corn field's small surprises. Return to Sender so far, Hot Buttered follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Crowd.h"
#include "FxField.h"
#include "InstancePool.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

using namespace SmallTools;

namespace CornFacts
{
	static const FLinearColor Steel(0.7f, 0.74f, 0.8f), Dome(0.4f, 1.f, 0.85f), Beam(0.55f, 1.f, 0.7f), Lamp(1.f, 0.9f, 0.3f), Hide(0.96f, 0.96f, 0.94f), Spot(0.08f, 0.08f, 0.08f), Udder(1.f, 0.6f, 0.65f), Dust(0.75f, 0.6f, 0.35f);
}

// ---------------------------------------------------------------- Return to Sender

/** The UFO that has held on to a cow since Tuesday lets go of her at last. A lit circle shows where she comes down: be in it, and she bounces off the roof back into the saucer. */
class FReturnToSender : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Corn"; }
	virtual const TCHAR* Title() const override { return TEXT("Return to Sender"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("ReturnCow", "Cow_Float") && Art.Has("ReturnCow", "Cow_Bounce") && Art.Has("ReturnSaucer") && Art.Has("CowTarget"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { for (const FName N : { FName("ReturnCow"), FName("ReturnSaucer"), FName("CowTarget") }) Art.Need(N); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (bPlain && !Toys) return false;
		const float Circle = Radius(), Away = FMath::Max(Num(TEXT("CowAwayMetres")), 10.f) * 100.f;
		if (!SmallNew::OpenGround(Game, Away * 0.8f, Away * 1.25f, Circle + 200.f, Ground)) return false;
		Age = Since = 0.f; State = EState::Comes;
		From = Ground + Raise(Way(Luck(Game).FRandRange(0.f, 360.f)) * 9000.f, High() + 2500.);
		Ufo = From; Cow = From - FVector(0, 0, Rope);
		Tumble = 0.f; bHasCow = false; Drift = FVector2f::ZeroVector;
		if (const ABuggyPawn* Car = Game.Car()) Faces = SmallNew::YawOf(Flat(Car->GetActorLocation()) - Flat(Ground));
		Runs(Game, Ground);
		HideMapSaucer(Game);
		Game.Noise("CowUfo", Ground + FVector(0, 0, 1500));
		Shout(Game, TEXT("RETURN TO SENDER!"), TEXT("Be in the circle when the cow comes down"));
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt; Since += Dt;
		const float Fall = FMath::Max(Num(TEXT("CowFallSeconds")), 1.f);
		// She is let go so late that the fall and what comes after it still fit.
		const float Drop = FMath::Max(Arrive + 0.8f, Num(TEXT("CowSeconds")) - Fall - After);
		const FVector Above = Ground + FVector(0, 0, High());
		switch (State)
		{
		case EState::Comes:
			Ufo = FMath::Lerp(From, Above, (double)Smooth(Age / Arrive)) + FVector(0, 0, 40. * FMath::Sin(Age * 3.f));
			// She swings under it, and more and more the closer it gets to letting go.
			Cow = Ufo - FVector(0, 0, Rope) + Raise(Way(Age * 200.f) * 60.f * Smooth((Age - Arrive) / 0.8f), 0.);
			if (Age >= Drop) { Go(EState::Falls); Game.Noise("CowDrop", Ufo); }
			break;
		case EState::Falls:
		{
			const float Gone = FMath::Min(Since / Fall, 1.f);
			// With a car in the circle she comes down on its roof, and not next to it.
			const ABuggyPawn* Car = Game.Car();
			const bool bUnder = Car && SmallNew::CarWithin(Game, Ground, Radius(), 600.f);
			Drift += ((bUnder ? Flat(Car->GetActorLocation()) - Flat(Ground) : FVector2f::ZeroVector) - Drift) * FMath::Min(Dt * 5.f, 1.f);
			if (Car) Faces = SmallNew::YawOf(Flat(Car->GetActorLocation()) - Flat(Ground));
			Cow = Ground + Raise(Drift, (High() - Rope) * (1.f - Gone * Gone));
			Tumble += Dt * 140.f;
			// Low enough to land on a roof, and somebody is there.
			if (Cow.Z - Ground.Z < CatchHigh && bUnder) { Bounce(Game); break; }
			if (Gone >= 1.f) Land(Game);
			break;
		}
		case EState::Bounces:
		{
			// A moment on the roof, then straight back up, and the saucer has to be quick about it.
			const float Gone = FMath::Clamp((Since - 0.15f) / BackUp, 0.f, 1.f);
			Cow = FMath::Lerp(BouncedAt, Above - FVector(0, 0, Rope * 0.4f), (double)FMath::Sin(Gone * HALF_PI));
			Tumble += Dt * 500.f;
			if (Gone >= 1.f) { Go(EState::Leaves); bHasCow = true; Game.Noise("CowBack", Ufo); Game.Fx()->Burst(Ufo, 20, 1.f, CornFacts::Lamp, CornFacts::Dome, 1.5f); }
			break;
		}
		case EState::Lies:
			// She sits there for a moment. Then the beam takes her back up, and nobody says a word about it.
			Ufo = Above + FVector(0, 0, 40. * FMath::Sin(Age * 3.f)) + (From - Above) * Smooth((Since - Sits - 0.7f) / (After - Sits - 0.7f));
			Cow = FMath::Lerp(Landed, Ufo - FVector(0, 0, Rope), (double)Smooth((Since - Sits) / 0.8f));
			if (Since >= After) return false;
			break;
		case EState::Leaves:
			// One happy wobble, and off it goes with her.
			Ufo = Above + FVector(0, 0, 60. * FMath::Sin(Since * 9.f) * FMath::Max(1.f - Since, 0.f)) + (From - Above) * Smooth((Since - 0.9f) / (After - 0.9f));
			Cow = Ufo - FVector(0, 0, Rope * 0.4f);
			if (Since >= After) return false;
			break;
		}
		return true;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		const float Circle = Radius();
		const bool bWaits = State == EState::Comes || State == EState::Falls;
		// How far down she is, 0 to 1, and how far the circle has opened.
		const float Low = State == EState::Falls ? 1.f - FMath::Clamp((float)(Cow.Z - Ground.Z) / FMath::Max(High() - Rope, 1.f), 0.f, 1.f) : 0.f;
		const float Lit = Smooth(Age / Arrive);
		if (bWaits)
		{
			// The lit circle. It flickers faster the lower she is.
			Game.Fx()->Disc(Ground + FVector(0, 0, 6), Circle * Lit, CornFacts::Beam, 0.3f + 0.12f * FMath::Sin(Age * (5.f + 14.f * Low)));
			if (Age > Arrive * 0.6f) Game.Fx()->LightBeam(Ufo - FVector(0, 0, 80), Ground, Circle * 1.5f, CornFacts::Beam, 1.2f, 0.16f);
		}
		// After a miss the beam comes back for her.
		else if (State == EState::Lies && Since > Sits - 0.2f) Game.Fx()->LightBeam(Ufo - FVector(0, 0, 80), Landed, 300.f, CornFacts::Beam, 1.2f, 0.16f);
		const bool bInside = State == EState::Leaves && bHasCow && Since > 0.5f;
		if (!bPlain)
		{
			// The models, as art/small-surprises/new-maps/return-to-sender says: the ring lies on the ground, the saucer's middle is the middle of its disc, and the cow turns about her belly with her hooves 1.41 m below.
			if (bWaits) Art.Put("CowTarget", FTransform(FQuat(FVector::UpVector, Age * (0.5 + 4. * Low)), Ground + FVector(0, 0, 4), FVector(Circle / RingCm * Lit)), NAME_None, 0.f, &RingMemo);
			Art.Put("ReturnSaucer", FTransform(FPropArt::Facing(Faces) * FQuat(FVector::RightVector, 0.08 * FMath::Sin(Age * 2.3f)), Ufo), NAME_None, 0.f, &UfoMemo);
			if (bInside) return;
			// She squashes on the roof or on the ground, and paddles the rest of the time.
			const bool bSquashes = (State == EState::Bounces || State == EState::Lies) && Since < 0.4f;
			Art.Put("ReturnCow", FTransform(FPropArt::Facing(Faces) * FQuat(FVector::RightVector, 0.12 * FMath::Sin(Tumble * 0.03f)), Cow + FVector(0, 0, Hooves)), bSquashes ? "Cow_Bounce" : "Cow_Float", bSquashes ? Since : Age, &CowMemo);
			return;
		}
		// The lamps around the rim run faster the lower she is.
		if (bWaits)
			for (int32 i = 0; i < 12; ++i)
			{
				const FVector2f At = Flat(Ground) + Way(i * 30.f + Age * (30.f + 240.f * Low)) * Circle * Lit;
				Toys->Put(ESmallShape::Ball, FVector(At.X, At.Y, Ground.Z + 25.), FVector(i % 2 ? 34. : 46.), i % 2 ? CornFacts::Beam : CornFacts::Lamp, FQuat::Identity, 2.5f);
			}

		// The saucer: a flat hull, a dome, and lamps that go round.
		const FSmallFigure Saucer(*Toys, Ufo, FQuat(FVector::UpVector, Age * 1.2) * FQuat(FVector::ForwardVector, 0.08 * FMath::Sin(Age * 2.3f)));
		Saucer.Part(ESmallShape::Ball, FVector(0, 0, 0), FVector(900, 900, 190), CornFacts::Steel);
		Saucer.Part(ESmallShape::Ball, FVector(0, 0, 90), FVector(380, 380, 260), CornFacts::Dome, FQuat::Identity, 0.8f);
		Saucer.Part(ESmallShape::Cylinder, FVector(0, 0, -80), FVector(300, 300, 60), CornFacts::Beam, FQuat::Identity, bWaits ? 2.5f : 0.5f);
		for (int32 i = 0; i < 8; ++i) Saucer.Part(ESmallShape::Ball, Raise(Way(i * 45.f) * 400.f, -20.), FVector(60.), CornFacts::Lamp, FQuat::Identity, 2.f);

		if (bInside) return;
		// The cow: squashed for a moment when she lands, tumbling on the way.
		const bool bStands = State == EState::Lies && Since < Sits + 0.3f;
		const float Squash = bStands ? 1.f - 0.45f * FMath::Max(1.f - Since / 0.35f, 0.f) : 1.f;
		const FQuat Turn = State == EState::Lies ? SmallNew::Facing(Faces) : FQuat(FVector::UpVector, FMath::DegreesToRadians(Tumble * 0.3)) * FQuat(FVector::RightVector, FMath::DegreesToRadians((double)Tumble));
		const FSmallFigure Body(*Toys, Cow + FVector(0, 0, bStands ? 0. : 60.), Turn, 1.5f);
		const float Legs = bStands ? 55.f : 0.f;
		Body.Part(ESmallShape::Ball, FVector(0, 0, 55 + Legs * Squash), FVector(170, 100, 95 * Squash), CornFacts::Hide);
		Body.Part(ESmallShape::Ball, FVector(-30, 38, 70 + Legs * Squash), FVector(60, 40, 50), CornFacts::Spot);
		Body.Part(ESmallShape::Ball, FVector(35, -40, 60 + Legs * Squash), FVector(50, 36, 44), CornFacts::Spot);
		Body.Part(ESmallShape::Ball, FVector(95, 0, 85 + Legs * Squash), FVector(60, 52, 55), CornFacts::Hide);
		Body.Part(ESmallShape::Ball, FVector(122, 0, 76 + Legs * Squash), FVector(34, 40, 32), CornFacts::Udder);
		Body.Part(ESmallShape::Ball, FVector(-20, 0, 12 + Legs * Squash), FVector(46, 46, 36), CornFacts::Udder);
		for (int32 i = 0; i < 4; ++i)
			Body.Part(ESmallShape::Cylinder, FVector(i < 2 ? 55 : -55, i % 2 ? 30 : -30, bStands ? Legs * 0.5f * Squash : 5.f), FVector(20, 20, FMath::Max(Legs * Squash, 50.f)), i % 2 ? CornFacts::Hide : CornFacts::Spot);
	}

	virtual void Stop(ARoundGame&) override { ShowMapSaucer(); Over(); }

	virtual bool Points(FVector& At) const override { At = Ground + FVector(0, 0, 250); return State == EState::Comes || State == EState::Falls; }
	virtual const TCHAR* PointsText() const override { return TEXT("Catch her"); }

private:
	enum class EState : uint8 { Comes, Falls, Bounces, Lies, Leaves };
	void Go(EState Next) { State = Next; Since = 0.f; }
	static float Radius() { return FMath::Max(Num(TEXT("CowCircleMetres")), 1.f) * 100.f; }
	static float High() { return FMath::Max(Num(TEXT("CowHighMetres")), 6.f) * 100.f; }

	/**
	 * The map's own saucer hangs over the first crop circle with its light and its cow. While this one flies it is the same saucer, so the map's makes room.
	 * Only what was visible is hidden, and Stop() shows exactly that again: at the end, when the wave or the round ends early, and before the next start.
	 */
	void HideMapSaucer(const ARoundGame& Game)
	{
		ShowMapSaucer();
		if (Game.MapName() != Map()) return;
		UInstancedStaticMeshComponent* Herd = nullptr;
		FVector Saucer = FVector::ZeroVector;
		bool bSaucer = false;
		for (TActorIterator<AArtInstances> It(Game.GetWorld()); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> Pieces(*It);
			for (UStaticMeshComponent* C : Pieces)
			{
				if (!C->GetStaticMesh() || !C->IsVisible()) continue;
				const FString Name = C->GetStaticMesh()->GetName();
				if (Name != TEXT("UFO") && Name != TEXT("UFO_light") && Name != TEXT("Cow")) continue;
				if (Name == TEXT("UFO")) { Saucer = C->Bounds.Origin; bSaucer = true; }
				// The herd in the field stays.
				if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C); Many && Many->GetInstanceCount() > 1) { if (Name == TEXT("Cow")) Herd = Many; continue; }
				C->SetVisibility(false);
				Hidden.Add(C);
			}
		}
		if (!Herd || !bSaucer) return;
		// All but the one the map's saucer has in its beam: the cow closest to it that hangs in the air. She shrinks to nothing until the saucer is back.
		double Best = FMath::Square(1500.);
		for (int32 i = 0; i < Herd->GetInstanceCount(); ++i)
		{
			FTransform T;
			if (!Herd->GetInstanceTransform(i, T, true)) continue;
			const FVector At = T.GetLocation();
			const double Far = FVector::DistSquared2D(At, Saucer);
			if (Far >= Best || At.Z < SmallNew::OnGround(Game, Flat(At), At.Z).Z + 200.) continue;
			Best = Far; Beamed = i; BeamedWas = T;
		}
		if (Beamed == INDEX_NONE) return;
		BeamedIn = Herd;
		FTransform Gone = BeamedWas;
		Gone.SetScale3D(FVector(0.001));
		Herd->UpdateInstanceTransform(Beamed, Gone, true, FInstancePool::bRebuild, true);
	}
	void ShowMapSaucer()
	{
		for (const TWeakObjectPtr<UStaticMeshComponent>& C : Hidden) if (C.IsValid()) C->SetVisibility(true);
		Hidden.Reset();
		if (BeamedIn.IsValid() && Beamed < BeamedIn->GetInstanceCount()) BeamedIn->UpdateInstanceTransform(Beamed, BeamedWas, true, FInstancePool::bRebuild, true);
		BeamedIn.Reset();
		Beamed = INDEX_NONE;
	}

	void Bounce(ARoundGame& Game)
	{
		const float Xp = Num(TEXT("CowXp"));
		BouncedAt = Cow;
		Go(EState::Bounces);
		SmallNew::Pay(Game, Xp);
		Game.Noise("CowBounce", Cow);
		Game.Fx()->Burst(Cow, 16, 1.f, CornFacts::Hide, CornFacts::Lamp, 0.5f);
		Shout(Game, TEXT("RETURNED TO SENDER!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Xp)));
	}

	void Land(ARoundGame& Game)
	{
		Go(EState::Lies);
		Cow = Landed = Ground + Raise(Drift, 0.);
		Game.Noise("CowLands", Ground);
		Game.Fx()->Burst(Ground + FVector(0, 0, 40), 18, 0.9f, CornFacts::Dust, CornFacts::Hide, 0.1f);
		// Whoever stood in the circle sits down. Nobody is hurt.
		ACrowd& Crowd = *Game.Crowd();
		Crowd.Gather(Flat(Ground), Radius(), Hit);
		for (FSurfer* S : Hit)
			if (IsNormal(*S) && IsFree(*S) && FMath::Abs(S->Pos.Z - Ground.Z) < 300.) Crowd.KnockDown(*S, Raise((S->Flat() - Flat(Ground)).GetSafeNormal() * 350.f, 300.));
		Hit.Reset();
	}

	/** Seconds: the saucer's way here, what comes after the fall, and the cow's way back up. */
	static constexpr float Arrive = 2.f, After = 3.f, BackUp = 1.f, Sits = 1.1f;
	/** In cm: how far her hooves hang below the saucer, and below which height they land on a roof. Of her model: from her belly down to her hooves, and the ring's radius. */
	static constexpr float Rope = 420.f, CatchHigh = 260.f, Hooves = 141.f, RingCm = 208.f;
	EState State = EState::Comes;
	FVector Ground = FVector::ZeroVector, From = FVector::ZeroVector, Ufo = FVector::ZeroVector, Cow = FVector::ZeroVector, BouncedAt = FVector::ZeroVector, Landed = FVector::ZeroVector;
	/** How far from the middle of the circle she comes down, because a car waits there. */
	FVector2f Drift = FVector2f::ZeroVector;
	/** The yaw from the circle to the car: she and the three judges in the saucer look that way. */
	float Faces = 0.f;
	float Age = 0.f, Since = 0.f, Tumble = 0.f;
	FPropMemo UfoMemo, CowMemo, RingMemo;
	bool bHasCow = false;
	TArray<FSurfer*> Hit;
	/** The pieces of the map's own saucer that are hidden right now. */
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Hidden;
	/** The cow in the map's own beam, if it has one: which of the herd she is, and where she hangs. */
	TWeakObjectPtr<UInstancedStaticMeshComponent> BeamedIn;
	int32 Beamed = INDEX_NONE;
	FTransform BeamedWas;
};

TUniquePtr<FSmallSurprise> MakeReturnToSender() { return MakeUnique<FReturnToSender>(); }

// ---------------------------------------------------------------- Hot Buttered

namespace CornFacts
{
	static const FLinearColor Kernel(1.f, 0.8f, 0.15f), Hot(1.f, 0.3f, 0.1f), Leaf(0.3f, 0.6f, 0.15f), Flake(1.f, 0.97f, 0.85f), Butter(1.f, 0.85f, 0.3f);
}

/**
 * A few ears of corn at the roadside have had too much sun and are about to go. Clip one with the car, and it pops:
 * everybody close to it gets a kernel's worth and sits down in a shower of popcorn.
 */
class FHotButtered : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Corn"; }
	virtual const TCHAR* Title() const override { return TEXT("Hot Buttered"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("HotEar", "HotEar_Idle") && Art.Has("HotEar", "HotEar_Pop") && Art.Has("ButterFlake"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("HotEar"); Art.Need("ButterFlake"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car) return false;
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Num(TEXT("ButteredCobs"))), 1, Most);
		const float Apart = FMath::Max(Num(TEXT("ButteredApartMetres")), 3.f);
		int32 Road = INDEX_NONE;
		float Along = 0.f;
		// At the side of the road, where the surfers come by, one after the other and on both sides in turn.
		if (!SmallNew::RoadAhead(Game, FMath::Max(Num(TEXT("ButteredLeadMetres")), 8.f), Apart * (Count - 1) * 0.5f, bForced, Road, Along)) return false;
		const FRoad& R = Game.Map().Roads[Road];
		Cobs.Reset();
		for (int32 i = 0; i < Count; ++i)
		{
			FCob& C = Cobs.AddDefaulted_GetRef();
			C.At = Put(Game, R.At(Along + (i - (Count - 1) * 0.5f) * Apart, i % 2 ? -Beside : Beside), (float)Car->GetActorLocation().Z + 800.f);
			C.Yaw = FMath::FRandRange(0.f, 360.f);
		}
		Age = 0.f; Popped = 0;
		Runs(Game, Cobs[Count / 2].At);
		Game.Noise("ButteredSizzle", Cobs[Count / 2].At);
		Shout(Game, TEXT("HOT BUTTERED!"), TEXT("Clip a cob when surfers are close to it"));
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const float Long = Num(TEXT("ButteredSeconds")), Reach = FMath::Max(Num(TEXT("ButteredReachMetres")), 0.5f) * 100.f;
		bool bBusy = false;
		for (FCob& C : Cobs)
		{
			if (C.Since < 0.f)
			{
				if (Age < Grows || Age >= Long - Sinks || !SmallNew::CarWithin(Game, C.At, Reach)) continue;
				C.Since = 0.f;
				Game.Noise("ButteredPop", C.At);
			}
			C.Since += Dt;
			bBusy |= C.Since < Flies;
			// The clip swells first, and then it goes.
			if (C.bWent || C.Since < 0.13f) continue;
			C.bWent = true;
			Blast(Game, C);
		}
		return Age < Long || bBusy;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		const float Long = Num(TEXT("ButteredSeconds"));
		// They grow out of their rows at the start, and whoever wasn't clipped sinks back at the end.
		const float Grown = Smooth(Age / Grows) * Smooth((Long - Age) / Sinks);
		for (int32 i = 0; i < Cobs.Num(); ++i)
		{
			FCob& C = Cobs[i];
			const bool bPops = C.Since >= 0.f;
			if (!bPops ? Grown > 0.01f : C.Since < 0.4f)
			{
				if (!bPlain) Art.Put("HotEar", FTransform(FPropArt::Facing(C.Yaw), C.At, FVector(bPops ? 1.f : Grown)), bPops ? "HotEar_Pop" : "HotEar_Idle", bPops ? C.Since : Age + i * 0.27f, &C.Memo);
				else
				{
					// It shivers, and swells before it goes.
					const float Fat = bPops ? 1.f + 1.2f * C.Since / 0.4f : 1.f + 0.06f * FMath::Sin(Age * 16.f + i);
					const FSmallFigure Ear(*Toys, C.At, SmallNew::Facing(C.Yaw) * FQuat(FVector::ForwardVector, 0.05 * FMath::Sin(Age * 23.f + i)), (bPops ? 1.f : Grown) * 1.3f);
					Ear.Part(ESmallShape::Cylinder, FVector(0, 0, 60), FVector(10, 10, 120), CornFacts::Leaf);
					Ear.Part(ESmallShape::Ball, FVector(0, 0, 150), FVector(52 * Fat, 52 * Fat, 120), bPops ? CornFacts::Hot : CornFacts::Kernel, FQuat::Identity, bPops ? 2.f : 0.4f);
					for (int32 k = 0; k < 3; ++k) Ear.Part(ESmallShape::Cone, FVector(0, 0, 105) + Raise(Way(k * 120.f) * 34.f, 0.), FVector(30, 60, 110), CornFacts::Leaf, FQuat(FVector::UpVector, FMath::DegreesToRadians(k * 120.)) * FQuat(FVector::RightVector, 0.35));
				}
			}
			if (!C.bWent || C.Since >= Flies) continue;
			// Popcorn: out and up from a metre above the stem, down again, and gone.
			const float Share = (C.Since - 0.13f) / (Flies - 0.13f), Small = Smooth((1.f - Share) / 0.2f);
			for (int32 k = 0; k < Flakes; ++k)
			{
				const float Far = 100.f + 100.f * FMath::Frac(k * 0.37f + i * 0.21f), Peak = 100.f + 200.f * FMath::Frac(k * 0.61f + i * 0.13f);
				const FVector At = C.At + Raise(Way(k * 360.f / Flakes + i * 40.f) * Far * Share, 100. + Peak * 4. * Share * (1.f - Share) - 100. * Share);
				const FQuat Turn(FVector(0.6, 0.3, 0.74).GetSafeNormal(), (double)(C.Since * (6.f + k)));
				if (!bPlain) Art.Put("ButterFlake", FTransform(Turn, At, FVector(Small)), NAME_None, 0.f, &C.Flying[k]);
				else Toys->Put(ESmallShape::Ball, At, FVector(34. * Small), k % 3 ? CornFacts::Flake : CornFacts::Butter, Turn);
			}
		}
	}

	virtual void Stop(ARoundGame&) override { Cobs.Reset(); Over(); }

	virtual bool Points(FVector& Where) const override
	{
		for (const FCob& C : Cobs) if (C.Since < 0.f) { Where = C.At + FVector(0, 0, 330); return true; }
		return false;
	}
	virtual const TCHAR* PointsText() const override { return TEXT("Clip it"); }

private:
	static constexpr int32 Most = 6, Flakes = 8;
	struct FCob
	{
		FVector At = FVector::ZeroVector;
		/** Seconds since it was clipped, below zero until then. */
		float Yaw = 0.f, Since = -1.f;
		bool bWent = false;
		FPropMemo Memo, Flying[Flakes];
	};

	void Blast(ARoundGame& Game, const FCob& C)
	{
		const float Wide = FMath::Max(Num(TEXT("ButteredBlastMetres")), 1.f) * 100.f, Hit = SmallNew::HitWorth(Game, Num(TEXT("ButteredDamage")));
		int32 Down = 0;
		for (FSurfer* S : Game.Crowd()->Gather(Flat(C.At), Wide))
		{
			if (!IsNormal(*S) || FMath::Abs(S->Pos.Z - C.At.Z) > 400.) continue;
			FVector2f Off = S->Flat() - Flat(C.At);
			Off = Off.IsNearlyZero() ? FVector2f(1.f, 0.f) : Off.GetSafeNormal();
			Down += SmallNew::Bump(Game, *S, Hit, "HotButtered", Raise(Off * 380.f, 420.));
		}
		Popped += Down;
		Game.Fx()->Burst(C.At + FVector(0, 0, 150), 18, 1.f, CornFacts::Flake, CornFacts::Butter, 0.5f);
		Game.Noise("ButteredBurst", C.At);
		if (Down > 0) Shout(Game, TEXT("POP!"), FString::Printf(TEXT("%d buttered"), Down));
	}

	/** Seconds: growing, sinking back, and how long the popcorn of one cob flies. */
	static constexpr float Grows = 0.4f, Sinks = 0.8f, Flies = 0.93f;
	/** In cm: how far from the middle of the road they stand. */
	static constexpr float Beside = 420.f;
	TArray<FCob> Cobs;
	float Age = 0.f;
	int32 Popped = 0;
};

TUniquePtr<FSmallSurprise> MakeHotButtered() { return MakeUnique<FHotButtered>(); }
