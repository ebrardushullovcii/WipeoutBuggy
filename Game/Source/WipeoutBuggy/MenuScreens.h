#pragma once

#include "CoreMinimal.h"
#include "Challenges.h"
#include "Fingers.h"
#include "PhoneHeat.h"
#include "WorldOff.h"
#include "Components/AudioComponent.h"
#include "GameSettings.h"
#include "FingerSettings.h"
#include "Profile.h"
#include "RaceClub.h"
#include "Settle.h"
#include "SignKit.h"
#include "TitleCar.h"
#include "Stores.h"
#include "Trophies.h"
#include "UObject/StrongObjectPtr.h"
#include "Input/Events.h"
#include "InputCoreTypes.h"
#include "Widgets/SLeafWidget.h"

class ARoundController;
class ARoundGame;
struct FMenuRaceCar;

/** The sign in MenuHats.cpp is hooked in. */
#define WB_HAT_SIGN 1
/** The page with all upgrades, in MenuBook.cpp. */
#define WB_UPGRADE_BOOK 1

enum class EMenu : uint8 { None, Title, Map, Hard, Ride, Towers, Garage, Settings, Pause, Result, Meet, Book, Together, Defense, Races, Trophies, Passport, Today };

/** Other parts of the game hang themselves in here. Until they do, the menus say "coming soon". */
struct FMenuHooks
{
	/** Starts the race that opens this map. When it's over, call UProfile::FinishRace and SMenuScreens::Open(EMenu::Map). */
	static inline TFunction<void(UWorld*, FName OpensMap)> Race;
	/** Whether the race that opens this map is in the game yet. */
	static inline TFunction<bool(FName OpensMap)> HasRace;
	static bool Races(FName OpensMap) { return Race && (!HasRace || HasRace(OpensMap)); }
};

/**
 * Everything around a round: title, map, driver and car, towers, garage, settings, the pause menu and the end of a round.
 * Rebuilt from title, prep, settings, pause and result in the art/screens folder. One widget over the running level, so nothing has to load.
 * MenuPrep.cpp, MenuRaces.cpp, MenuSettings.cpp, MenuResults.cpp and MenuDrivers.cpp hold their own pages.
 */
class SMenuScreens : public SLeafWidget
{
public:
	/** The window or the gamepad is gone: a wave or a race on an island stands still until somebody is back. */
	void HoldDefense();
	/** What a freshly loaded map opens with. A race sets it before it leads back here, and then it's the title again. */
	static inline EMenu FirstPage = EMenu::Title;
	/** For tests on a computer without a graphics card: only the menus are drawn. */
	static inline bool bBlind = false;
	/** How long the result is up before it takes a press, as long as a chest: somebody still boosting must not skip it. F1, First hour. */
	static inline float ResultWait = .95f;

	SLATE_BEGIN_ARGS(SMenuScreens) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ARoundController* InOwner);
	virtual ~SMenuScreens();

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float Dt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	/** While a menu is open it gets every key, and the round's own signs are hidden. */
	bool IsOpen() const { return Page != EMenu::None; }
	/** The tower defense mode's car has the player at the wheel, so keys can be held. */
	bool AtWheel() const;
	void Hold(FKey Key, bool bDown);
	/** Tower Defense in its own level: the page lies over the real island, and the world goes on. */
	bool ShowsIsland() const;
	/** Full pictures: the world behind them isn't drawn at all. */
	bool CoversWorld() const { return Page == EMenu::Title || Page == EMenu::Meet || Page == EMenu::Together || Page == EMenu::Races || Page == EMenu::Trophies || Page == EMenu::Passport || Page == EMenu::Today || (Page == EMenu::Defense && !ShowsIsland()) || IsPrep() || ((Page == EMenu::Settings || Page == EMenu::Book) && From != EMenu::Pause && From != EMenu::None); }
	/** The phone's picture page during a round: the round stands still beside it, and every change has to show there at once. */
	bool ShowsPicture() const { return Page == EMenu::Settings && Thumb.ShowsPicture(); }
	/** True while the loading/settle cover or arrival transition is still up. */
	bool IsSettling() const { return Settle.IsUp() || bArriving; }
	/** True when the most recent completed round was a win. */
	bool WonLast() const { return Last.bWon; }
	EMenu Current() const { return Page; }
	UWorld* World() const;

	bool Press(const FKey& Key, bool bRepeat = false);
	void Step(FVector2f Direction);
	void MouseMoved(FVector2f ScreenPixels);
	void Click();
	void MouseUp();
	/** A finger, in pixels of the viewport. A tap selects and presses in one go, and what is longer than the page moves along. */
	void Finger(ETouchType::Type Type, FVector2f Pixels);

	void Open(EMenu To);
	/** Esc or the Menu button while driving or building, a lost gamepad, or another window in front. */
	void PauseGame(bool bPadGone = false);
	/** Every frame, from the controller: pays when a round ends and keeps the clock where it belongs. */
	void Watch(float RealDt);
	/** The player leaves the program in the middle of a round: cleared waves still pay. */
	void SaveUnfinished();
	/** For the F1 menu: the win is paid, and endless begins. */
	void SkipToEndless();
	/** The five short waves, from the title, the question before the first round, or F1. Nothing else ever starts them. */
	void StartTutorial();
	/** Whose save the club's postcard on the page with all ways to play reads. */
	static UProfile* ClubPlayer() { return Newest; }
	/** This level was opened to play right away: no title, and the round starts with the saved choice. */
	void Arrive();
	/** A map by the name on its card. */
	static FString MapTitle(FName Map);
	/** The race that leads to this map. */
	static FName RaceTo(FName Map);
	/** Its big picture, or the one of any late wave. */
	static const TCHAR* MapPicture(FName Map);
	/** The same inside a sentence: "the giant dam". */
	static FString MapInWords(FName Map);
	/** Whether this race's level is in the game yet. */
	static bool IsRaceThere(FName Race);
	static const TCHAR* RaceTip(FName Course);
	/** The race at this map's gate: the one that starts here. Nothing starts on the last map, so there it's the one that arrives. */
	static FName RaceAtGate(FName Map);
	/** What the sign at the open gate says: the race and what happens to the round, or why there is no race. */
	struct FRaceOffer { FString Title, Line; bool bOpen = false; };
	FRaceOffer OfferRace() const;
	/** The key on that sign was pressed. Saves the round and goes to the page for driver and car. If the round can't be saved, it asks first. */
	void TakeRace();
	/** The key for it. It is one that does nothing else while driving. */
	static FKey RaceKey(bool bPad);
	/** The saved round or interrupted race, see MenuContinue.cpp. */
	bool HasContinue() const;
	void Continue();
	/** A call, another app, or the phone goes to sleep: pauses immediately and saves before iOS can suspend/kill. */
	void PhoneLeaves(bool bGone);
	/** An iOS memory warning while still in the foreground: flushes saves without pausing gameplay or dropping touches. */
	void PhoneSaves();
	void SaveAndLeave(FName ToRace = NAME_None);
	bool CanWait() const;
	/** Racing with friends, in MenuTogether.cpp: opens or joins a race, and shows the lobby while there is one. */
	void OpenTogether();
	/** Everything that can be merged, leveled, built or bought. Which of its pages, or -1 for the usual one. */
	void OpenBook(int32 Part = -1);
	/** What is earned, what isn't yet, and the leaderboards. In MenuTrophies.cpp. */
	void OpenTrophies();
	/** The passport of all four modes with its gifts, and everything that is new today or this week. In MenuPassport.cpp and MenuToday.cpp. */
	void OpenPassport();
	void OpenToday();
	/** This week's round, the same for everybody. */
	void StartWeek();
	/** The question about flashing lights was answered on this computer. */
	static constexpr const TCHAR* FlashHint = TEXT("Flashes");
	/** F1 and its own test: it comes even where a robot plays. */
	static inline bool bFlashesAnyway = false;

private:
	friend class AMenuTest;
	friend class ARaceTest;
	friend struct FTogetherTest;
	friend class FFingerSettingsTest;
	friend struct FUpgradeBook;
	friend struct FRaceClubPage;
	friend struct FClubShots;
	friend struct FTideBoard;
	friend struct FTideMaker;
	friend struct FMenuWay;
	friend struct FBarefootSwitch;
	friend struct FTodayGames;
	TSharedPtr<struct FTideBoard> Defense;
	/** The step comes from the D-pad and not from a stick, which glides over an island. */
	bool bDPad = false;
	/** The level of a race is on its way, and the title stays until it is there. */
	bool bTravels = false;
	struct FAsk
	{
		FString Title, Text, Lose, Keep, Yes, No;
		Sign::EPlate YesKind = Sign::EPlate::Red;
		TFunction<void()> OnYes, OnNo, OnRetry;
		/** Answers no by itself after this many seconds. */
		float Seconds = 0;
		/** Shows the gamepad above the title. */
		bool bPad = false;
		const TCHAR* NoKey = TEXT("Esc");
		const TCHAR* NoPad = TEXT("B");
		/** Neither button is a no: Esc and B put the question away and decide nothing. */
		bool bEscCloses = false;
	};

	// ---- the phone, in MenuPhone.cpp. Each page is painted on a smaller sheet there, so everything on it is bigger.
	void PhoneSheet(float High, float Least);
	/** For a page, or for what lies over it. */
	void PhoneSheetFor(bool bTop);
	Sign::FPainter PhonePainter(const Sign::FPainter& Whole) const;
	void PhoneTitle(Sign::FPainter& P);
	void PhoneMap(Sign::FPainter& P);
	void PhoneTowers(Sign::FPainter& P);
	void PhoneRide(Sign::FPainter& P);
	FString StarsSay();
	/** How many there are on the pages. For tests. */
	static int32 DriverCount();
	static int32 CarCount();
	static int32 MapCount();
	void PhoneCarries(Sign::FPainter& P, FVector2f At, float Wide, FName Star = NAME_None);
	void PhoneGarage(Sign::FPainter& P);
	/** The end of a round: what happened on the left, and on the right big buttons for what comes next. */
	void PhoneResult(Sign::FPainter& P);
	/** Tells FWorldOff whether the current menu or chest overlay covers the 3D world. */
	void CoverWorld();
	/** True while something on the open menu page is animating or a finger is touching it. */
	bool Moves() const;
	/** A list goes on past the edge: a button with an arrow that says so, and moves it. Way: 0 right, 1 down, 2 left, 3 up. Strip: from where and how wide it has a dark strip for itself, so it never lies on something to tap. */
	void PhoneMore(Sign::FPainter& P, FName Id, FVector2f At, FVector2f Size, int32 Way, float& Scroll, float By, FVector2f Strip = FVector2f::ZeroVector);
	FDelegateHandle Deactivates, Leaves;
	/** While this is set, planks stand in a grid of two columns, wherever the page wanted them. */
	struct FGrid { FVector2f At; float Wide, High, Big; int32 Cell = 0; };
	TOptional<FGrid> Grid;
	FVector2f Whole = FVector2f(1920, 1080), FingerAt = FVector2f::ZeroVector, FingerWas = FVector2f::ZeroVector;
	/** Around the page, in units of the whole screen. */
	FMargin Around = FMargin(0.f);
	bool bFinger = false, bFingerMoved = false;
	/** What had the ring before the finger came down. Scrolling gives it back. */
	FName FingerFocus;
	/** How far the book of upgrades is pushed upwards. */
	float RowScroll = 0.f;

	// ---- pieces
	void Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck = false, float Perch = .5f);
	bool On(FName Id) const { return !bUnder && Spots.Is(Id); }
	/** A sign you can press. Grows a little when it's selected. */
	void Button(Sign::FPainter& P, FName Id, Sign::EPlate Kind, FVector2f At, FVector2f Size, const FString& Text, float Px, TFunction<void()> Act, const Sign::FKeyName* Key = nullptr, bool bNoDuck = false, bool bKeyFirst = false);
	/** One plank of a hanging menu. Returns the next y. */
	float Plank(Sign::FPainter& P, FName Id, float X, float Y, float Width, const FString& Text, TFunction<void()> Act, bool bBig = false, Sign::EPlate Kind = Sign::EPlate::Navy, const FString& Under = FString(), const Sign::FKeyName* Key = nullptr, float RopeLength = 28);
	void Backdrop(Sign::FPainter& P, const TCHAR* Picture, bool bBlurred = false, float Dim = 0) const;
	void Lock(const Sign::FPainter& P, FVector2f Middle, float Size) const;
	void Bolt(const Sign::FPainter& P, FVector2f At, float Size) const;
	/** The four stars of a map. New ones slam in one after the other, T seconds after the page opened. */
	void StarRow(const Sign::FPainter& P, FVector2f At, float Size, int32 Has, int32 Had = -1, float T = 100.f) const;
	/** What a row of data/unlocks.csv opens, as a line for a sign. */
	FString OpensText(FName Unlock, bool bInSentence = false) const;
	float Dotted(const Sign::FPainter& P, FVector2f At, float Width, const FString& Left, const FString& Right, bool bBolt = false) const;
	void Question(Sign::FPainter& P);
	void Ask(FAsk Q) { Asked = MoveTemp(Q); bAsking = true; AskedAt = Now; Before = Spots.Current; Spots.ForgetButtons(); Spots.Focus("No"); Sound(TEXT("ui_click"), 3); }
	void Answer(bool bYes);
	void Shake(FName What);
	float ShakeOf(FName What) const;
	void Confetti(FVector2f At, int32 Count);
	void Bits(const Sign::FPainter& P);
	void Sound(const TCHAR* Name, int32 Versions = 1, int32 Pick = 0);
	void Hop() { Sound(TEXT("ui_hop"), 6); }

	// ---- title
	/** How wide the planks are while a round waits. */
	static constexpr float WaitingWide = 520.f;
	void Title(Sign::FPainter& P);
	void Credits(Sign::FPainter& P);
	void Honk();
	void Play();
	void DriveOff();
	void OfferTutorial();
	/** Once on every computer, before anything else on the title: the game flashes, and there is a calmer way to play it. */
	void WarnOfFlashes();
	const TCHAR* TitleVehicle() const;
	void DriverBadge(Sign::FPainter& P);
	bool IsNew() const;
	FString UpNext() const;
	FName NextMap(FName Map) const;

	// ---- before a round
	bool IsPrep() const { return Page == EMenu::Map || Page == EMenu::Hard || Page == EMenu::Ride || Page == EMenu::Towers || Page == EMenu::Garage; }
	void Shell(Sign::FPainter& P);
	void Map(Sign::FPainter& P);
	/** Optional side-by-side comparison, reached from the map card. */
	void HowHard(Sign::FPainter& P);
	void StepHard(int32 Way);
	void Ride(Sign::FPainter& P);
	void Towers(Sign::FPainter& P);
	void GaragePage(Sign::FPainter& P);
	/** Which hat the water tank wears, in MenuHats.cpp. */
	void HatSign(Sign::FPainter& P, FVector2f At);
	void GarageDoor();
	EMenu GarageFrom = EMenu::Title;
	/** Moving the mouse across the other cards must not change the map on the way to a difficulty. */
	bool bPointing = false;
	void DifficultyButtons(Sign::FPainter& P);
	void PickMap(FName Map);
	void ChooseLevel(int32 Which);
	FName LastLevel() const;
	void Next();
	void BackOne();
	void Keep();
	void BuyPart(FName Part, FVector2f Middle);
	/** Asks first, because a car costs many rounds. */
	void BuyCar(int32 Which);
	FMenuRaceCar RaceCarFor(FName Car, FName Part = NAME_None, int32 Level = 0) const;
	/** A map always starts with all of its waves. */
	void StartRound();
	/** Asks first when another round is waiting. */
	void StartOrAsk();
	/** The player's own map, difficulty, car and towers, whatever was played last. */
	void StartOwnRound() { Pick = Me().Loadout(); ShowMap(Pick.Map); StartRound(); }

	// ---- new drivers
	void Notes(Sign::FPainter& P);
	void Meet(Sign::FPainter& P);
	void Greeted(FName Who);

	// ---- racing with friends
	void Together(Sign::FPainter& P);
	void Doors(Sign::FPainter& P);
	void Lobby(Sign::FPainter& P);
	bool TogetherKey(const FKey& K);
	void TypeTogether(TCHAR C);
	void JoinTogether(const FString& Code);
	void LeaveTogether();
	TSharedPtr<struct FTogether> Friends;

	// ---- settings
	void Settings(Sign::FPainter& P);
	void Buttons(Sign::FPainter& P);
	void Preview(Sign::FPainter& P, const FSettingRow* Row);
	void PadPicture(const Sign::FPainter& P, FVector2f At, float Width, const TCHAR* Lit) const;
	void Keyboard(const Sign::FPainter& P, FVector2f At, const FString& Lit) const;
	/** Which page of the settings, and the button that opened them: the duck sits there again afterwards. */
	void OpenSettings(int32 Tab = 0, FName By = "Settings");
	void TurnSettings(int32 Tab);
	void LeaveSettings();
	void Change(const FSettingRow& Row, int32 Way);
	void Put(const FSettingRow& Row, int32 To);
	/** Screen and resolution wait here until the player presses "Use this". */
	TMap<FName, int32> Draft;
	int32 Wanted(FName Key) const;
	void UseDraft();
	/** All choices of a row at once. */
	FName ListOf;
	void OpenList(const FSettingRow& Row);
	void CloseList();
	void Choices(Sign::FPainter& P);
	void Listen(EAct A, int32 Device);
	void Heard(const FKey& K);
	const FSettingRow* RowHere() const;
	const TCHAR* PageName() const;

	// ---- all upgrades
	void Book(Sign::FPainter& P);
	void LeaveBook();
	void TurnBook(int32 Way);
	TSharedPtr<struct FUpgradeBook> UpgradeSigns;

	// ---- the race club, in MenuRaceClub.cpp
	void OpenRaceClub();
	void RaceClub(Sign::FPainter& P);
	TSharedPtr<struct FRaceClubPage> ClubPage;
	/** The club's race that somebody is picking a car for. Empty when Racing is the one between two maps. */
	TOptional<FRaceStart> ClubRace;

	// ---- achievements, leaderboards and the cloud
	void Trophies(Sign::FPainter& P);
	void PhoneTrophies(Sign::FPainter& P);
	void TrophyCard(Sign::FPainter& P, const FTrophy& T, FVector2f At, FVector2f Size);
	void BoardLine(Sign::FPainter& P, const FBoard& B, FVector2f At, FVector2f Size);
	void BoardSign(Sign::FPainter& P, FVector2f At, FVector2f Size);
	void Boards(Sign::FPainter& P, float X0, float Bottom);
	void LeaveTrophies();
	void TurnTrophies(int32 Way);

	// ---- the passport, and today
	void Passport(Sign::FPainter& P);
	void PassportCard(const Sign::FPainter& P, FVector2f At, FVector2f Size);
	void GiftChoice(const Sign::FPainter& P, FVector2f At, FVector2f Size);
	void GiftShelf(Sign::FPainter& P, FVector2f At, FVector2f Size);
	void ShowGifts(int32 Tab, int32 Part = 0);
	void TurnGifts(int32 Way);
	void Today(Sign::FPainter& P);
	void LeavePassport(FName Sits);
	/** Somebody from the passport stands beside the car on the title. */
	void TitleGuest(Sign::FPainter& P, FVector2f Pic, float Z);
	/** The same round once more: the tutorial, the week's round, or the one that was picked. */
	void PlaySame();
	/** 0 to 3 are the kinds of gifts, and -1 is the page with the three to choose from. */
	int32 GiftTab = 0, GiftPart = 0;
	FName GiftNew;
	double GiftAt = -100.;
	void ShowTrophies(int32 Tab, int32 Part = 0);
	void WatchCloud();
	FTrophyWatch TrophyEyes;
	int32 TrophyTab = 0, TrophyPart = 0;
	/** The leaderboard on the big sign, the one that was asked for, and how that went: 1 on its way, 2 there, 3 no answer. */
	FName BoardShown, BoardAsked, BoardLooked;
	int32 BoardState = 0;
	double BoardLookedAt = 0, BoardAgain = 0;
	bool bBoardFriends = false;
	TArray<FStoreRow> BoardRows;

	// ---- pause and the end
	void Pause(Sign::FPainter& P);
	void Resume();
	void PayResult();
	void LeaveRound();
	void LeaveSavedRound(FName ToRace);

	// ---- a round that waits
	float ContinuePlank(Sign::FPainter& P, float Y, float Wide = WaitingWide);
	void BeginDefense();
	void ExplainForfeit(FAsk& Q) const;
	/** The first tower that comes with the tutorial, as part of a sentence. Empty when this save has had it. */
	FString TutorialGift() const;
	/** Ends the tutorial from the pause menu, and goes on to the maps. */
	void LeaveTutorial();
	void AskToReplace(bool bIncompatible);
	void AskSaveAndLeave();
	bool KeepForLater();
	void WatchSave(float RealDt);

	void Result(Sign::FPainter& P);
	void Found(Sign::FPainter& P, FVector2f At, bool bBelow);
	void ResultWon(Sign::FPainter& P);
	void ResultLost(Sign::FPainter& P);
	void ResultEndless(Sign::FPainter& P);
	/** What Grandpa and the goat did, in a line of its own. Nothing when neither was thrown at anybody. */
	float Thrown(const Sign::FPainter& P, FVector2f At, float Width) const;
	void Stay();
	void Frames(const Sign::FPainter& P) const;

	UProfile& Me() const { return *Profile; }

	TWeakObjectPtr<ARoundController> Owner;
	ARoundGame* Round = nullptr;
	UProfile* Profile = nullptr;
	static inline UProfile* Newest = nullptr;
	mutable Sign::FSpots Spots;
	float W = 1920, H = 1080, Fit = 1, Dt = 0;
	double Now = 0, PageAt = 0;
	FKey StepKey; // the direction key pressed on this page: only that one may repeat
	/** Not before the buttons are there (0.5 or 0.76 s), and not before ResultWait. */
	bool ResultReady() const { return Now - PageAt >= FMath::Max(ResultWait, Last.bWon ? .76f : .5f); }
	EMenu Page = EMenu::None, From = EMenu::Title;
	/** A question is open: what lies under it can be seen but not pressed. */
	bool bUnder = false;

	FAsk Asked;
	bool bAsking = false, bCredits = false;
	double AskedAt = 0;
	FName Before;

	// title
	bool bSeen = false, bGoing = false, bPainted = false;
	double HonkAt = -100, GoAt = 0, BlinkAt = 3;
	FString HonkSays;
	FTitleCar TitleCar;

	// before a round
	FMenuPick Pick;
	/** On the way to another map, and just arrived from one. */
	FName LeaveTo;
	double LeftAt = 0, ArrivedAt = -1;
	/** Keeps the water up, or the title's logo waiting, until the first pictures are through: once when the level opens, and once when it shows its world for the first time. */
	FSettle Settle;
	bool bLevelOpened = false, bWorldShown = false, bRunsOff = false;
	bool bArriving = false;
	void ShowMap(FName Map);

	// races, in MenuRaces.cpp. The courses come from data/race_tracks.csv
	/** The course that somebody is picking a car for. */
	FName Racing;
	/** How wide a name may be on the map cards. They are 240 wide and tilted, and their frame takes 12 on each side. */
	static constexpr float CardWords = 192.f;
	void PickRace(FName Race);
	/** Whether this round is kept for later when somebody leaves right now. */
	bool KeepsRound() const;
	void GoRace();
	/** How much of the screen is under water, from 0 to 1. */
	float Washed() const;
	void Wash(const Sign::FPainter& P, float T, FName To = NAME_None) const;
	int32 ShownMap = 0, ShownDriver = 0, ShownCar = 0;
	int32 ShownHat = -1;
	FName HatSeen;
	bool bCarInfo = false;
	float ShownPoints = 0;

	// new drivers
	FChallenges Goals;
	EMenu AfterMeet = EMenu::Title;
	int32 MeetStep = 0;
	FName MeetShown, Heralded;

	// settings
	int32 Tabs = 0;
	FName SettingsBy = "Settings";
	/** The same pages for fingers, which a race shows as well. */
	FFingerSettings Thumb{ Spots, Tabs };
	bool HasThumb() const { return Page == EMenu::Settings && Fingers::Used(); }
	bool bDragging = false, bListening = false;
	int32 ListenDevice = 0;
	EButtonGroup ButtonGroup = EButtonGroup::Drive;
	EAct ListenFor = EAct::Boost;
	double ListenAt = 0;
	FString ListenNote;
	FVector2f MouseAt = FVector2f::ZeroVector;
	struct FSlider { const FSettingRow* Row; FVector2f At, Size; };
	TArray<FSlider> Sliders;
	struct FArrow { const FSettingRow* Row; int32 Way; FVector2f At, Size; };
	TArray<FArrow> Arrows;

	// pause and the end
	mutable int32 LastStar = 0;
	bool bPaidOut = false, bPadGone = false, bWasBuilding = false;
	double OverAt = 0;
	FPay Pay;
	/** For a round that came from a kept moment. */
	FPay NoPay();
	FRoundResult Last;
	float FrameTime = 0.016f;

	FName ShakeWhat;
	double ShakeAt = -100;
	struct FBit { FVector2f At, Speed; float Turn, Size, Age; FLinearColor Color; };
	TArray<FBit> Paper;
	TStrongObjectPtr<UAudioComponent> Music;
	/** Which song that is. */ FName Tune;
	/** How blurry the world behind a lost round is. */
	float Soft = 0.f;
	float MusicLevel = 0;
};
