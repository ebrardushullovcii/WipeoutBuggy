// What moves by itself, for the pictures in between (Plugins/WildPicture, r.Wild.Double): everything that goes through FInstancePool (surfers, bosses, weapons, towers), and the rivals in a race.
#include "WildMoving.h"
#if !defined(WB_HARNESS)
#include "../../Plugins/WildPicture/Source/WildPicture/Public/WildMovers.h"
#include "EngineUtils.h"
#include "Features/IModularFeatures.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "RaceRival.h"

namespace WildMovingLocal
{
	struct FPropRec
	{
		FWildMover Base;
		FVector IsHalf = FVector::ZeroVector;
		FQuat IsTurn = FQuat::Identity;
	};
	static TArray<FPropRec> Props;
	static uint64 Frame = 0;
	static double PutAt = 0., PutBefore = 0.; // when the weapons were put into the picture the last two times
	static FVector LastWasOrigin = FVector::ZeroVector, LastIsOrigin = FVector::ZeroVector;
	static FBox LastWasScaledBox(ForceInit), LastIsScaledBox(ForceInit);

	struct FMovers : IWildMovers
	{
		virtual bool IsBetween() const override { return !FWildMoving::bStepped; }
		virtual void Clear() override { FWildMoving::Reset(); }

		virtual void Gather(const UWorld& World, const FVector& Eye, TArray<FWildMover>& Out) override
		{
			FWildMoving::bOn = true;
			if (Frame == GFrameCounter)
			{
				Out.Reserve(Out.Num() + Props.Num());
				for (const FPropRec& P : Props) Out.Add(P.Base);
			}
			else if (Frame + 1 == GFrameCounter)
			{
				// Nobody put them anywhere in this frame (120 Hz paced in-between frame or skipped draw).
				// In the last drawn picture they stand at Base.Was + Base.Moved with their IsTurn/IsHalf, and continue by FWildMoving::Share (0.5 at 120 fps).
				const double Go = !FWildMoving::bStepped
					? FMath::Clamp(double(FWildMoving::Share), 0.0, 1.5)
					: (PutAt > PutBefore ? FMath::Min((World.GetTimeSeconds() - PutAt) / (PutAt - PutBefore), 1.0) : 1.0);
				if (Go > 1e-3)
				{
					Out.Reserve(Out.Num() + Props.Num());
					for (const FPropRec& P : Props) Out.Add({ P.Base.Was + P.Base.Moved, P.Base.Moved * Go, P.IsHalf, P.IsTurn });
				}
			}
			for (TActorIterator<ARaceRival> It(&World); It; ++It)
			{
				const FVector Moved = It->GetState().Velocity * World.GetDeltaSeconds();
				if (Moved.SizeSquared() < 1.0 || FVector::DistSquared(It->GetActorLocation(), Eye) > FMath::Square(12000.0)) continue;
				const FBox Box = It->CalculateComponentsBoundingBoxInLocalSpace(true);
				const FVector RivalHalf = Box.GetExtent() * It->GetActorScale3D().GetAbs();
				if (Box.IsValid && RivalHalf.GetMax() < 600.0) Out.Add({ It->GetActorTransform().TransformPosition(Box.GetCenter()) - Moved, Moved, RivalHalf, It->GetActorQuat() });
			}
		}
	};
	static FMovers Movers;
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		if (!IsRunningCommandlet()) IModularFeatures::Get().RegisterModularFeature(IWildMovers::FeatureName(), &Movers);
	});
}

void FWildMoving::Reset()
{
	using namespace WildMovingLocal;
	bOn = false;
	Frame = 0;
	PutAt = PutBefore = 0.;
	Props.Empty();
}

void FWildMoving::Add(const FBox& Box, const FTransform& WasTf, const FTransform& IsTf)
{
	using namespace WildMovingLocal;
	if (!IsInGameThread()) return;
	if (Frame != GFrameCounter)
	{
		Frame = GFrameCounter; Props.Reset();
		PutBefore = PutAt; PutAt = GWorld ? GWorld->GetTimeSeconds() : 0.;
		LastWasScaledBox.Init(); LastIsScaledBox.Init();
	}
	const FVector WasScale = WasTf.GetScale3D(), IsScale = IsTf.GetScale3D();
	// Slight padding so vertex-animated meshes (wobbling balls, leaping whales) stay inside their OBB.
	const FVector WasHalf = Box.GetExtent() * WasScale.GetAbs() * 1.08 + FVector(8);
	const FVector IsHalf = Box.GetExtent() * IsScale.GetAbs() * 1.08 + FVector(8);
	const double Big = FMath::Max(WasHalf.GetMax(), IsHalf.GetMax());
	// Exclude huge world-scale slabs and long thin beams (they pollute the mover grid and are better left at 60 Hz).
	if (Big >= 1500.0 || (Big > 300.0 && Big / FMath::Max(WasHalf.GetMin(), 1.0) > 12.0)) return;
	const FVector Was = WasTf.TransformPosition(Box.GetCenter()), Is = IsTf.TransformPosition(Box.GetCenter());
	const double Step = FVector::DistSquared(Was, Is);
	if (Step <= 1.0 || Step >= FMath::Square(1500.0)) return;

	// Merge consecutive sub-parts of the same surfer/entity (clothes, hats, boards, kits) into one OBB.
	const FVector WasOrg = WasTf.GetTranslation(), IsOrg = IsTf.GetTranslation();
	const FQuat WasTurn = WasTf.GetRotation(), IsTurn = IsTf.GetRotation();
	FBox WasScaled(ForceInit), IsScaled(ForceInit);
	WasScaled += Box.Min * WasScale; WasScaled += Box.Max * WasScale;
	IsScaled += Box.Min * IsScale; IsScaled += Box.Max * IsScale;
	if (!Props.IsEmpty() && WasOrg.Equals(LastWasOrigin, 0.5) && IsOrg.Equals(LastIsOrigin, 0.5) && WasTurn.Equals(Props.Last().Base.Turn, 1e-3))
	{
		LastWasScaledBox += WasScaled;
		LastIsScaledBox += IsScaled;
		FPropRec& Prev = Props.Last();
		Prev.Base.Was = WasOrg + WasTurn.RotateVector(LastWasScaledBox.GetCenter());
		Prev.Base.Moved = (IsOrg + Prev.IsTurn.RotateVector(LastIsScaledBox.GetCenter())) - Prev.Base.Was;
		Prev.Base.Half = LastWasScaledBox.GetExtent() * 1.08 + FVector(8);
		Prev.IsHalf = LastIsScaledBox.GetExtent() * 1.08 + FVector(8);
		return;
	}
	if (Props.Num() >= 2000) return;
	LastWasOrigin = WasOrg;
	LastIsOrigin = IsOrg;
	LastWasScaledBox = WasScaled;
	LastIsScaledBox = IsScaled;
	Props.Add({ { Was, Is - Was, WasHalf, WasTurn }, IsHalf, IsTurn });
}
#else
void FWildMoving::Reset() { bOn = false; }
void FWildMoving::Add(const FBox&, const FTransform&, const FTransform&) {}
#endif
