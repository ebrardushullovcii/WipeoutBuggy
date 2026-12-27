#include "SoundLimit.h"
#include "InputCoreTypes.h"
#include "TunePanel.h"

#if defined(WB_HARNESS)

void FSoundLimit::Begin(const UObject*) {}
void FSoundLimit::Set(bool b) { bOn = b; }

#else

#include "AudioMixerBlueprintLibrary.h"
#include "SubmixEffects/AudioMixerSubmixEffectDynamicsProcessor.h"

namespace
{
	USubmixEffectDynamicsProcessorPreset* Limit = nullptr;

	FSubmixEffectDynamicsProcessorSettings LimitSettings()
	{
		// Tried out on ten recordings of real play. In the densest one it takes off 2 dB at most, and even 6 dB louder than that nothing is cut off.
		// It looks 3 ms ahead, so it has turned down before a peak arrives. A slower attack than this lets the short ones through.
		FSubmixEffectDynamicsProcessorSettings S;
		S.DynamicsProcessorType = ESubmixEffectDynamicsProcessorType::Limiter;
		S.PeakMode = ESubmixEffectDynamicsPeakMode::Peak;
		S.LinkMode = ESubmixEffectDynamicsChannelLinkMode::Peak; // both sides together, or loud things on one side would pull the picture over
		S.ThresholdDb = -2.f;
		S.KneeBandwidthDb = 3.f;
		S.LookAheadMsec = 3.f;
		S.AttackTimeMsec = .1f;
		S.ReleaseTimeMsec = 100.f;
		S.bBypass = !FSoundLimit::bOn;
		return S;
	}
}

void FSoundLimit::Begin(const UObject* World)
{
	if (!World) return;
	if (!Limit)
	{
		Limit = NewObject<USubmixEffectDynamicsProcessorPreset>();
		Limit->AddToRoot();
		Limit->SetSettings(LimitSettings());
	}
	// Every map and race comes by here with the same sound device, and two of them would work against each other.
	UAudioMixerBlueprintLibrary::RemoveMasterSubmixEffect(World, Limit);
	UAudioMixerBlueprintLibrary::AddMasterSubmixEffect(World, Limit);
}

void FSoundLimit::Set(bool b)
{
	bOn = b;
	if (Limit) Limit->SetSettings(LimitSettings());
}

#endif

namespace
{
	static FTunePageMaker LimitLine(TEXT("Sound"), 51, [](FTunePage& P, UTunePanel&)
	{
		P.Switch(TEXT("Hold the loudest moments just under the limit"), "SoundLimit", [] { return FSoundLimit::bOn; }, [](bool b) { FSoundLimit::Set(b); }).Starts(1);
	});
}
