#pragma once

#include "CoreMinimal.h"
#include "GameData.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "SignKit.h"

class SMenuScreens;

/** What the club's page needs on every screen, big or small. */
namespace ClubParts
{
	inline const TCHAR* Tabs[] = { TEXT("Cups"), TEXT("Time trials"), TEXT("Duels"), TEXT("Race of the day"), TEXT("Your race"), TEXT("Your card") };
	inline constexpr int32 TabCount = UE_ARRAY_COUNT(Tabs);
	inline FName Id(const TCHAR* What, int32 i) { return FName(*FString::Printf(TEXT("%s%d"), What, i)); }
	inline const TArray<FRaceTrackRow>& Courses() { return FRaceData::Get().Tracks; }
	inline FString CourseTitle(FName Course) { return FRaceData::Get().Track(Course).Title; }
	inline FString CarTitle(FName Car) { return FGameData::Get().Table("cars").Get(Car).Text("DisplayName"); }
	/** car-tow-truck for TowTruck, as the icons are called. */
	inline FString CarIcon(FName Car)
	{
		if (Car == "Buggy") return TEXT("buggy");
		FString Out = TEXT("car");
		for (const TCHAR C : Car.ToString()) { if (FChar::IsUpper(C)) Out.AppendChar(TEXT('-')); Out.AppendChar(FChar::ToLower(C)); }
		return Out;
	}
}

/** The race club's page in the menus. Six parts, next to each other like the pages of the settings. */
struct FRaceClubPage
{
	enum EPart : int32 { Cups, Trials, Duels, Daily, Free, Card };
	explicit FRaceClubPage(SMenuScreens& InMenu) : Menu(InMenu) {}

	/** What waits at the club, in a few words. */
	static FString News(const UProfile& P);
	static FString DayWaits(const UProfile& P);
	void Show(int32 Part);
	void Paint(Sign::FPainter& P);
	/** True when the page has used this key: back, or to the next part. */
	bool Press(bool bBack, int32 Way);
	bool Step(FVector2f Direction);

	SMenuScreens& Menu;
	/** Stays from one race to the next, so the club opens where somebody left it. */
	static inline int32 Tab = Cups, Cup = 0, Course = 0, Duel = 0;
	static inline FName Class = "Salty";
	static inline FRaceSetup Own;
	TMap<FName, float> Times;
	TOptional<FRaceClub::FPrize> Won;
	double WonAt = 0;
	/** Somebody's first visit: what there is to do here, once. */
	bool bWelcome = false;

private:
	void Start(const FRaceStart& Race);
	void StartCup();
	void Drop();
	void Prize();
	void Change(int32 Row, int32 Way);
	float RaceTime(FName Course);
	void Go(Sign::FPainter& P, const FString& Text, TFunction<void()> Act, Sign::EPlate Kind = Sign::EPlate::Red);
	void PaintLegs(Sign::FPainter& P, const FRaceCupRow& Cup, FVector2f At, float Room, float High, bool bOpen);
	void PaintCups(Sign::FPainter& P);
	void PaintTrials(Sign::FPainter& P);
	void PaintDuels(Sign::FPainter& P);
	void PaintDaily(Sign::FPainter& P);
	void PaintFree(Sign::FPainter& P);
	void PaintCard(Sign::FPainter& P);
	void PaintPrize(Sign::FPainter& P);
	void PaintWelcome(Sign::FPainter& P);
	/** The same page for fingers, with letters for a small screen: MenuRaceClubPhone.cpp. */
	void PaintPhone(Sign::FPainter& P);
	void PhoneGo(Sign::FPainter& P, const FString& Text, TFunction<void()> Act, Sign::EPlate Kind = Sign::EPlate::Red);
	void PhoneCups(Sign::FPainter& P);
	void PhoneTrials(Sign::FPainter& P);
	void PhoneDuels(Sign::FPainter& P);
	void PhoneDaily(Sign::FPainter& P);
	void PhoneFree(Sign::FPainter& P);
	void PhoneCard(Sign::FPainter& P);
	void PhonePrize(Sign::FPainter& P);
	void PhoneWelcome(Sign::FPainter& P);
	void Welcomed();
	static inline const TCHAR* WelcomeLine = TEXT("Seven rivals live here. They don't brake, and they don't say sorry.");
	TArray<TPair<FString, FString>> WelcomeLines() const;
};
