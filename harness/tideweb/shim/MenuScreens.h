#pragma once
// The few parts of the game's menus the tower defense uses, for the browser. The bodies are the ones of MenuScreens.cpp.
#include "CoreMinimal.h"
#include "SignKit.h"

class ARoundController;
enum class EMenu : uint8 { None, Title, Map, Hard, Ride, Towers, Garage, Settings, Pause, Result, Meet, Book, Defense };

class SMenuScreens
{
public:
	struct FAsk
	{
		FString Title, Text, Lose, Keep, Yes, No;
		Sign::EPlate YesKind = Sign::EPlate::Red;
		TFunction<void()> OnYes, OnNo;
		const TCHAR* NoKey = TEXT("Esc");
		const TCHAR* NoPad = TEXT("B");
	};
	struct FNobody { bool IsValid() const { return false; } ARoundController* operator->() const { return nullptr; } ARoundController* Get() const { return nullptr; } } Owner;
	UWorld* World() const { return nullptr; }
	TSharedPtr<struct FTideBoard> Defense;
	Sign::FSpots Spots;
	FAsk Asked;
	bool bAsking = false, bUnder = false;
	float W = 1920, H = 1080, Fit = 1, Dt = 0;
	bool bPointing = false;
	double Now = 0, PageAt = 0, AskedAt = 0, ShakeAt = -100;
	FName Before, ShakeWhat;
	FVector2f MouseAt = FVector2f::ZeroVector;
	EMenu Page = EMenu::Defense;
	struct FBit { FVector2f At, Speed; float Turn, Size, Age; FLinearColor Color; };
	TArray<FBit> Paper;

	bool AtWheel() const;
	void Hold(FKey Key, bool bDown);
	EMenu Current() const { return Page; }
	void Open(EMenu) {}
	void Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck = false, float Perch = .5f);
	bool On(FName Id) const { return !bUnder && Spots.Is(Id); }
	void Button(Sign::FPainter& P, FName Id, Sign::EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const Sign::FKeyName* Key = nullptr, bool bNoDuck = false, bool bKeyFirst = false);
	void Backdrop(Sign::FPainter& P, const TCHAR* Picture, bool bBlurred = false, float Dim = 0) const;
	void Lock(const Sign::FPainter& P, FVector2f Middle, float Size) const { P.Image(TEXT("lock"), Middle - FVector2f(Size, Size) * .85f, FVector2f(Size, Size) * 1.7f); }
	void Question(Sign::FPainter& P);
	void Ask(FAsk Q) { Asked = MoveTemp(Q); bAsking = true; AskedAt = Now; Before = Spots.Current; Spots.Focus("No"); Sound(TEXT("ui_click"), 3); }
	void Answer(bool bYes);
	void Shake(FName What) { ShakeWhat = What; ShakeAt = Now; Sound(TEXT("ui_denied"), 2); }
	float ShakeOf(FName What) const { const float T = Now - ShakeAt; return What == ShakeWhat && T < .38f ? 12.f * FMath::Sin(T * 42.f) * (1.f - T / .38f) : 0.f; }
	void Confetti(FVector2f At, int32 Count);
	void Bits(const Sign::FPainter& P);
	void Sound(const TCHAR* Name, int32 Versions = 1, int32 Pick = 0);
	void Hop() { Sound(TEXT("ui_hop"), 6); }
	void Step(FVector2f D);
	bool Press(const FKey& K);
};
