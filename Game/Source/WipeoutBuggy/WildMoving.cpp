// What moves by itself, for the pictures in between (Plugins/WildPicture, r.Wild.Double): the surfers near the camera, and the weapons and towers in view.
#include "WildMoving.h"
#include "../../Plugins/WildPicture/Source/WildPicture/Public/WildMovers.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "Features/IModularFeatures.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "PhoneHeat.h"

namespace WildMovingLocal
{
	static TArray<FWildMover> Props;
	static uint64 Frame = 0;
	static double PutAt = 0., PutBefore = 0.; // when the weapons were put into the picture the last two times

	struct FMovers : IWildMovers
	{
		virtual void Gather(const UWorld& World, const FVector& Eye, TArray<FWildMover>& Out) override
		{
			FWildMoving::bOn = true;
			if (Frame == GFrameCounter) Out.Append(Props);
			else if (Frame + 1 == GFrameCounter && PutAt > PutBefore)
			{
				// Nobody put them anywhere in this frame. So they stand in the last picture where they are now, and go on as before.
				const double Go = FMath::Min((World.GetTimeSeconds() - PutAt) / (PutAt - PutBefore), 1.0);
				for (const FWildMover& P : Props) Out.Add({ P.Was + P.Moved, P.Moved * Go, P.Half, P.Turn });
			}
			const double Ahead = FWildMoving::bStepped ? 1.0 : double(FWildMoving::Share);
			for (TActorIterator<ACrowd> It(&World); It; ++It)
				for (const FSurfer& S : It->Surfers)
				{
					const FVector Moved = S.Pos - S.Was;
					const double Step = Moved.SizeSquared();
					if (Step < 1.0 || Step > FMath::Square(400.0) || !S.Info || FVector::DistSquared(S.Pos, Eye) > FMath::Square(7000.0)) continue;
					const float Size = S.Size * (S.Info->bBoss ? FPhoneLook::Bosses : FPhoneLook::Surfers);
					Out.Add({ (FWildMoving::bStepped ? S.Was : S.Pos) + FVector(0, 0, 135.f * Size), Moved * Ahead, FVector(105, 105, 130) * Size, FQuat::Identity });
				}
		}
	};
	static FMovers Movers;
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		if (!IsRunningCommandlet()) IModularFeatures::Get().RegisterModularFeature(IWildMovers::FeatureName(), &Movers);
	});
}

void FWildMoving::Add(const FBox& Box, const FTransform& WasTf, const FTransform& IsTf)
{
	using namespace WildMovingLocal;
	if (!IsInGameThread()) return;
	if (Frame != GFrameCounter)
	{
		Frame = GFrameCounter; Props.Reset();
		PutBefore = PutAt; PutAt = GWorld ? GWorld->GetTimeSeconds() : 0.;
	}
	const FVector Was = WasTf.TransformPosition(Box.GetCenter()), Is = IsTf.TransformPosition(Box.GetCenter()), Half = Box.GetExtent() * WasTf.GetScale3D().GetAbs() + FVector(3);
	const double Step = FVector::DistSquared(Was, Is);
	if (Step > 1.0 && Step < FMath::Square(400.0) && Half.GetMax() < 1200.0 && Props.Num() < 128) Props.Add({ Was, Is - Was, Half, WasTf.GetRotation() });
}
