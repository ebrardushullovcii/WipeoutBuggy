// The corn field's small surprises. Return to Sender so far, Hot Buttered follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Crowd.h"
#include "FxField.h"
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
		From = Ground + Raise(Way(FMath::FRandRange(0.f, 360.f)) * 9000.f, High() + 2500.);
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
		for (TActorIterator<AArtInstances> It(Game.GetWorld()); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> Pieces(*It);
			for (UStaticMeshComponent* C : Pieces)
			{
				if (!C->GetStaticMesh() || !C->IsVisible()) continue;
				const FString Name = C->GetStaticMesh()->GetName();
				if (Name != TEXT("UFO") && Name != TEXT("UFO_light") && Name != TEXT("Cow")) continue;
				// Should the map ever get a herd from the same mesh, it stays.
				if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C); Many && Many->GetInstanceCount() > 1) continue;
				C->SetVisibility(false);
				Hidden.Add(C);
			}
		}
	}
	void ShowMapSaucer()
	{
		for (const TWeakObjectPtr<UStaticMeshComponent>& C : Hidden) if (C.IsValid()) C->SetVisibility(true);
		Hidden.Reset();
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
};

TUniquePtr<FSmallSurprise> MakeReturnToSender() { return MakeUnique<FReturnToSender>(); }
