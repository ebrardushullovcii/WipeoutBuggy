#pragma once

#include "CoreMinimal.h"
#include "Async/Future.h"
#include "Engine/EngineBaseTypes.h"
#include "SignKit.h"

/**
 * Every license text, to read in the app. On a phone there is no folder "Licenses" next to the game, and the App Store wants them where the player can find them: Credits, "Licenses".
 * First the fonts and the animation library, then the more than a thousand parts of Unreal. Game/Tools/phone_licenses.py puts the texts into Content/Data/Licenses.
 * All of them are 8 MB, so a text is read and cut into lines in the background, and only the lines on the screen are drawn.
 * A finger scrolls and the page glides on. On the right is a handle for the long way.
 */
class FLicensePage
{
public:
	explicit FLicensePage(Sign::FSpots& InSpots) : Spots(InSpots) {}
	FLicensePage(const FLicensePage&) = delete;
	FLicensePage& operator=(const FLicensePage&) = delete;

	TFunction<void(const TCHAR* Name, int32 Versions)> Say;
	bool IsOpen() const { return Where != EWhere::Closed; }
	void Open();
	void Close();
	/** One page back, and after the first one it is closed. */
	void Back();
	/** It glides, or a text is on its way. */
	bool Moves() const { return IsOpen() && (bDown || FMath::Abs(Glide) > 1.f || Reading.IsValid()); }
	void Paint(Sign::FPainter& P, float InW, float InH, float Dt);
	/** At: on the page. Unit: how much of it is one of the 1080 the screen is high. */
	void Finger(ETouchType::Type Type, FVector2f At, float Unit);
	/** With a gamepad or keys: from text to text, and through a text. */
	void Step(FVector2f Direction);

private:
	friend class AMenuTest;
	enum class EWhere : uint8 { Closed, First, Unreal, Text };
	struct FRow { int32 Part = 0; FString Name, About; int32 Begins = 0, Bytes = 0; };
	typedef TSharedPtr<TArray<FString>> FLines;

	void Go(EWhere To);
	void Read(int32 Row);
	float Most() const { return FMath::Max(Tall - (H - Begin), 0.f); }
	void Say1(const TCHAR* Name, int32 Versions) const { if (Say) Say(Name, Versions); }

	/** Where everything begins, under the strip with the button. */
	static constexpr float Begin = 116.f;
	Sign::FSpots& Spots;
	EWhere Where = EWhere::Closed, From = EWhere::First;
	TArray<FRow> Rows;
	/** The ones on the list that is up. */
	TArray<int32> Listed;
	FString Title;
	FLines Lines;
	TFuture<FLines> Reading;
	double Asked = 0., LastRead = 0.;
	float W = 1400.f, H = 820.f, Scroll = 0.f, Glide = 0.f, Tall = 0.f, ScrollOfList = 0.f;

	bool bDown = false, bMoved = false, bHandle = false;
	FVector2f Came = FVector2f::ZeroVector, Was = FVector2f::ZeroVector;
	double WasAt = 0.;
};
