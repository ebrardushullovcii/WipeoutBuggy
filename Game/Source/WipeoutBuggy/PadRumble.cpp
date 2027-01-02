#include "PadRumble.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "LegacyPad.h"
#include "TunePanel.h"

namespace PadRumble
{
	namespace
	{
		FState Live;

		constexpr FSpec Specs[(int32)EKind::Count] = {
			// Hit: punchy dual-motor thump
			{ 0.12f, true, false, true, false, 1.00f, 0.75f },
			// Landing: scaled by impact speed, heavy body thud
			{ 0.16f, true, true, true, true, 1.00f, 0.65f },
			// Crash / wipeout: unmistakable short crunch
			{ 0.24f, true, true, true, true, 1.00f, 1.00f },
			// Item hit: sharp right buzz + strong left jolt
			{ 0.18f, true, true, true, true, 0.85f, 1.00f },
			// Boost kick: soft, brief leading-edge nudge (never constant)
			{ 0.09f, false, true, false, true, 0.25f, 1.00f },
		};
	}

	const FSpec& Spec(EKind Kind)
	{
		const int32 I = FMath::Clamp((int32)Kind, 0, (int32)EKind::Count - 1);
		return Specs[I];
	}

	float Strength(EKind Kind)
	{
		const int32 I = FMath::Clamp((int32)Kind, 0, (int32)EKind::Count - 1);
		return FMath::Clamp(Strengths[I], 0.f, 1.f);
	}

	void SetStrength(EKind Kind, float Value)
	{
		const int32 I = FMath::Clamp((int32)Kind, 0, (int32)EKind::Count - 1);
		Strengths[I] = FMath::Clamp(Value, 0.f, 1.f);
	}

	void Pulse(APlayerController* PC, bool bPad, EKind Kind, float Scale)
	{
		if (!bPad) return;
		const float Level = FMath::Clamp(Strength(Kind) * FMath::Clamp(Scale, 0.f, 1.f) * FGameSettings::Live.Vibration, 0.f, 1.f);
		if (Level <= 0.01f) return;

		const FSpec& S = Spec(Kind);
		const float Left = FMath::Clamp(Level * S.LeftScale, 0.f, 1.f);
		const float Right = FMath::Clamp(Level * S.RightScale, 0.f, 1.f);

		if (PC)
		{
			if (Live.ActiveHandle > 0)
			{
				PC->PlayDynamicForceFeedback(0.f, 0.f, true, true, true, true, EDynamicForceFeedbackAction::Stop, Live.ActiveHandle);
				Live.ActiveHandle = 0;
			}
			Live.ActiveHandle = PC->PlayDynamicForceFeedback(Level, S.Seconds, S.bLL, S.bLS, S.bRL, S.bRS, EDynamicForceFeedbackAction::Start, 0);
		}
		LegacyPad::Rumble(Left, Right, S.Seconds);

		Live.LastKind = Kind;
		Live.LastLevel = Level;
		Live.LastLeft = Left;
		Live.LastRight = Right;
		Live.LastSeconds = S.Seconds;
		Live.Remaining = S.Seconds;
		Live.bActive = true;
		++Live.Pulses;
	}

	void Stop(APlayerController* PC)
	{
		if (PC && Live.ActiveHandle > 0)
		{
			PC->PlayDynamicForceFeedback(0.f, 0.f, true, true, true, true, EDynamicForceFeedbackAction::Stop, Live.ActiveHandle);
		}
		Live.ActiveHandle = 0;
		Live.Remaining = 0.f;
		Live.bActive = false;
		++Live.Stops;
		LegacyPad::StopRumble();
	}

	void Tick(float Dt)
	{
		if (!Live.bActive) return;
		Live.Remaining = FMath::Max(Live.Remaining - FMath::Max(Dt, 0.f), 0.f);
		if (Live.Remaining <= 0.f)
		{
			Live.bActive = false;
			Live.ActiveHandle = 0;
		}
	}

	const FState& State() { return Live; }
	void ResetState() { Live = FState(); }

	static FTunePageMaker Page(TEXT("Gamepad rumble"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Picture;
		struct FLineDef { const TCHAR* Label; FName Key; EKind Kind; double DefaultPct; };
		static const FLineDef Lines[] = {
			{ TEXT("Hit strength"), "RumbleHit", EKind::Hit, 55.0 },
			{ TEXT("Hard landing strength"), "RumbleLanding", EKind::Landing, 100.0 },
			{ TEXT("Crash & wipeout strength"), "RumbleCrash", EKind::Crash, 90.0 },
			{ TEXT("Item hit strength"), "RumbleItemHit", EKind::ItemHit, 75.0 },
			{ TEXT("Boost kick strength"), "RumbleBoost", EKind::Boost, 22.0 },
		};
		for (const FLineDef& L : Lines)
		{
			const EKind Kind = L.Kind;
			P.Number(L.Label, TEXT("%"), L.Key, 5.0, 0.0, 100.0, 0,
				[Kind] { return double(FMath::RoundToInt(Strength(Kind) * 100.f)); },
				[Kind](double V) { SetStrength(Kind, float(V / 100.0)); })
				.Starts(L.DefaultPct).Kept();
		}
		P.Action(TEXT("Test rumble (hit)"), [Me]
		{
			APlayerController* PC = Me->World() ? Me->World()->GetFirstPlayerController() : nullptr;
			Pulse(PC, true, EKind::Hit, 1.f);
		}, [] { return FString(LegacyPad::RumbleModeLabel()); });
		P.Action(TEXT("Stop motors now"), [Me]
		{
			APlayerController* PC = Me->World() ? Me->World()->GetFirstPlayerController() : nullptr;
			Stop(PC);
		});
	});
}
