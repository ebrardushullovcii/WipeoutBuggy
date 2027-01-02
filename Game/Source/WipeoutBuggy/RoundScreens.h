#pragma once

#include "CoreMinimal.h"
#include "BuildRules.h"
#include "BuildUndo.h"
#include "CalmScreen.h"
#include "Newcomers.h"
#include "CrowdArrow.h"
#include "EdgeGuide.h"
#include "RoadMap.h"
#include "LootScreen.h"
#include "SignKit.h"
#include "SignRoom.h"
#include "TowerSize.h"
#include "TowerSigns.h"
#include "Tutorial.h"
#include "Input/Events.h"
#include "Widgets/SLeafWidget.h"

class APlayerController;
class ARoundController;
class ARoundGame;
class ATowerActor;

/** Driving, building and the end of a round, rebuilt from the art/screens folder. */
class SRoundScreens : public SLeafWidget
{
public:
	/** The sticker of an enemy. */
	static const TCHAR* EnemyIcon(FName Enemy);
	/** "Kite surfers" */
	static FString Many(FName Enemy);
	/** From the F1 menu. */
	static inline bool bBossShown = true;
	/** The bosses of a list of waves, with the wave they come in. */
	static TArray<TPair<FName, int32>> BossesIn(const TArray<FWaveInfo>& Waves);
	/** One boss on a sign: picture, name, when, and what helps. Returns how high it is. */
	static float BossLine(const Sign::FPainter& P, FVector2f At, float Width, FName Boss, const FString& When);
	static inline bool bReachShown = true, bStoryShown = true, bRoadsShown = true;
	SLATE_BEGIN_ARGS(SRoundScreens) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, ARoundController* InOwner);

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual void Tick(const FGeometry& Geo, const double Time, const float Dt) override;
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override;

	/** A tower is in the hand and a finger may move it. */
	bool Placing() const;
	/** Moves it to just above this finger. It snaps to good places close by. */
	void PlaceFinger(FVector2f Pixels);
	/** The same place right here, for a tap, or moved by this much, for a drag beside it. */
	void PlacePoint(FVector2f Pixels);
	void NudgePlace(FVector2f Pixels);
	/** Where it stood before a second finger came: that one only wants to zoom. */
	void KeepPlace(bool bBack);
	/** A finger went down on a card, the tick or another sign, and not on the island. */
	bool OnSign(FVector2f Pixels) const;
	/** A card was dragged onto the island: it stays in the hand, or goes back when it was let go over the cards. */
	void LetCardStand(FVector2f Pixels);
	/** Cancels an in-progress card drag when interrupted by a second finger or pause/background. */
	void CancelDrag();
	/** Keys for menus. Returns true when the key was used. */
	bool Press(const FKey& Key);
	void Step(FVector2f Direction);
	void StepTower(FVector2f Direction);
	void MouseMoved(FVector2f ScreenPixels);
	void Click();
	/** A finger while a chest is open: a tap takes. */
	void PickFinger(ETouchType::Type Type, FVector2f Pixels);
	/** Where a button of the building view is, in pixels. For tests. */
	FVector2f PixelsOf(FName Id) const;
	/** A finger on this page, from the controller. A tap points and presses in one go. */
	void Finger(ETouchType::Type Type, FVector2f Pixels);
	/** A drag belongs to the card where the press began, otherwise it pans the ground. */
	FName CardUnderMouse() const;
	bool DragCard(FName Type, FVector2f Pixels);
	void DropCard(FVector2f Pixels);
	void Released(const FKey& Key);
	void ReleaseHeld() { bExtendSelection = bViewHeld = bRepeated = false; RepeatKey = FKey(); }
	bool FullBoard() const { return Chosen.IsValid() && (bAllTiers || !bQuick); }
	bool IslandFigures() const { return IsMapOpen() && bFigures; }
	ATowerActor* BuildGhost() const;
	static inline bool bQuick = true, bFigures = true, bDirections = true, bGroupGoals = true, bDragCards = true, bRepeat = true;
	static inline bool bGrowFigures = true, bLanding = true, bRoadCrowds = true, bPairLines = true, bAttention = true, bBuyPulse = true;
	/** F1, on a phone: the corner with words, and the calls under the tank. */
	static inline bool bPhoneWords = true, bPhoneCalls = true;
	static inline bool bIdleGrace = true, bBuildHelp = true, bPrices = true, bCompare = true, bPurpose = true, bForecast = true, bCensus = true;
	static inline bool bRiderForecast = true;
	static inline float FigureHeight = 96.f, NeighbourSize = 66.f;
	int32 GroupCost(bool bAllSavings = false) const;
	int32 GroupSize() const;
	bool GroupOpen() const { return bGroup; }
	static bool IdleAfterWave(const ARoundGame& Game, const ATowerActor& T);
	int32 TestNearby() const { return Nearby; }
	bool TestPreview(int32 Path, int32 Tier) const { return bPreviewTier && SubPath == Path && SubTier == Tier; }
	bool Selling() const { return SaleTarget.IsValid() && SaleTarget == Chosen && !bGroup; }
	bool IsModal() const;
	bool IsThrowingLoot() const { return Loot.IsThrowing(); }
	bool IsBoardOpen() const { return Chosen.IsValid(); }
	/** Esc has something to close here before it opens the menu. */
	bool HasSomethingOpen() const { return bPhoneAll || Chosen.IsValid() || !Pick.IsNone() || Pad != INDEX_NONE || bHeld || Now - SixAt < 60.0; }
	void Opened();
	/** The closest empty square that a road passes where surfers already walk. */
	int32 CloseToRoad(const FVector& From) const;
	/** Where the build camera should look, and how close. */
	void BuildView(FVector& Focus, float& Distance) const;
	/** At the start few signs show only the first keys, and then H brings the rest instead of taking them away. */
	void ToggleHelp() { bHelp = bHelpAsked = !bHelp || (FCalmScreen::IsOn() && !bHelpAsked); HelpFade = 1.f; }
	void HideHelp() { bHelp = bHelpAsked = false; }
	void Pan(FVector2f By, bool bPad = false) { PanBy = By; if (bPad && !By.IsNearlyZero()) bMouse = false; if (!By.IsNearlyZero() && !bMouse) bCentre = true; }
	/** Pulls the building view along with the mouse, in screen pixels. */
	void Drag(FVector2f Pixels);
	/** Below 1 goes closer. */
	void ZoomBy(float Times);
	static inline bool bStartWide = true, bShortCards = true, bGoalFlags = true, bGain = true, bMergeHints = true;
	static inline float PanSpeed = 25.f, TagScale = 100.f, CarScale = 100.f, GrowSeconds = .55f;
	void ResetBuildView();
	static inline float HitRadius = 26.f, RangeFill = 100.f, EdgeStrength = 100.f;
	static inline bool bClearSky = true, bClearHaze = true, bDetailsBelow = true;
	void BuildSky(bool bOpen);
	float MapPitch(float Distance) const;
	bool TestFraming(float ExpectedMetres = 0.f) const;
	FVector2f TestTowerBody(FName Id) const;
	/** Compare every painted base with Unreal's independent projection during a recorded camera sweep. */
	bool bTestFeet = false;
	float TestFootError = 0.f;
	int32 TestFootSamples = 0;
	/** How far away the building view starts, in metres. From the F1 menu. */
	static inline float StartZoom = 260.f;
	/** "Mirrored steering, 1 more wave. A curse from the Wheel of Misfortune", or nothing. For the pause menus. */
	static FString CurseLine(const ARoundGame* Game);
	// ---- what a wave says while you drive, in WaveNotes.cpp
	/** How big that plate is, and the calls after a trick, next to how they were drawn. */
	static inline float NoteSize = .8f, CallSize = .7f;
	/** For the F1 menu and tests: the next kind of message for five seconds, whatever the round is doing. */
	static void ShowNextNote() { bNextNote = true; }
	/** The lower edge of the plate in this picture, or 0. */
	float NoteLowest() const { return NoteLow; }
	float SheetHigh() const { return H; }
	/** Who comes in a wave, at most three kinds: bosses first, then whoever is new. Bosses have no number. */
	static TArray<TPair<FName, int32>> WhoComes(const ARoundGame& Game, const FWaveInfo& Info);
	/** "Kiln Bend road opens. Bigger groups" */
	static FString WaveWords(const ARoundGame& Game, const FWaveInfo& Info);
	/** What got through in the last wave, and what helped most. Empty without one. */
	static FString StoryWords(const ARoundGame& Game);
	/** The wave that comes after what's on the road now, or null after the last. */
	static const FWaveInfo* NextWave(const ARoundGame& Game);
	/** A row of enemies with how many. Returns how wide it is. */
	static float Chips(const Sign::FPainter& P, FVector2f At, const TArray<TPair<FName, int32>>& Coming, float Icon, float Px, float Space);
	/** A call with more than 20 letters stays this many seconds longer for each further one. 0: every call stays 1.6 s. From the F1 menu. */
	static inline float CallPerLetter = .05f;
	/** F1: the waiting sign breaks a wave's line in two when one line would need letters smaller than this. 0 = never. */
	static inline float WaveLineTwo = 20.f;
	/** HUD Slate invalidation-panel repaint rate while driving (0 = every frame, 30/60 = cached Hz). */
	static inline float FingerSheet = 1.2f; // how much bigger the building view is with fingers
	static inline float HudCacheHz = 0.f;
	bool IsMapOpen() const;

	/** For tests: open a certain state. */
	void Select(ATowerActor* T, int32 Path);
	int32 PickedSite() const { return Pad; }
	/** The tower in the player's hand while building, or nothing. */
	FName InHand() const { return Pick; }
	void TestPick(FName Type, FVector2f At) { Pick = Type; Pad = INDEX_NONE; bHeld = false; Chosen = nullptr; bOverview = false; LookAt = FVector(At.X, At.Y, LookAt.Z); }
	const FBuildSpot& TestAim() const { return Aim; }
	void TestFocus(FName Spot) { Spots.Focus(Spot); }
	/** Where it is, in the units things are painted in, for a test that clicks. */
	FString TestSquareText() const { return SpotSays.Text; }
	FVector2f TestSpot(FName Spot) const { return Spots.MiddleOf(Spot); }

private:
	/** Road Trip drives with these same signs, see TripHud.cpp. It has no round controller, so it says who looks at them, and what else its arrows point at. */
	friend class STripHud;
	TWeakObjectPtr<APlayerController> Viewer;
	struct FArrowTo { FIntPoint Key; FVector At; float Half, Tall; const TCHAR* Piece; FString Icon, Word; int32 Rank; };
	TArray<FArrowTo> MoreArrows;
	/** How many chests in the picture carry their time, the closest first. A round shows all of them. */
	int32 MostChestTags = MAX_int32;
	APlayerController* Eyes() const;
	void Drive(Sign::FPainter& P);
	// ---- few signs, in RoundCalm.cpp
	FCalmScreen Signs;
	FCrowdArrow ToCrowd;
	int32 SeenSerial = -1, WatchPhase = -1;
	float BoostWas = 1.f, WatchSleepAccum = 0.f;
	/** Tells the signs what has changed. */
	void Watch(float Pace);
	/** The part of it that is about the car: health, boost, weapons and its trick. */
	void WatchCar();
	void DriveCalm(const Sign::FPainter& P);
	/** Paints a sign where it always was, but with the whole sheet shrunk into the corner the sign belongs to. Down moves it, in pixels of the small sign. */
	void InCorner(const Sign::FPainter& P, FVector2f Corner, float Down, float Alpha, TFunctionRef<void(const Sign::FPainter&)> Paint, float By) const;
	/** The phone's own few signs, in RoundPhone.cpp. */
	void DrivePhone(const Sign::FPainter& P);
	void WaveLine(const Sign::FPainter& P) const;
	void WeaponRow(const Sign::FPainter& P) const;
	/** A call is on the screen, like a trick or somebody's arrival. Arrows make room for it. */
	bool HasCall() const;
	/** How long a call stays: 1.6 s, and longer the more there is to read, up to 5 s. */
	float CallStay() const;
	/** The order only matters for the F1 menu, which goes through them. */
	enum class ENote : uint8 { Start, Boss, Newcomer, Rush, Dustin, Story, ToGo, Next, NextBoss, Flyers, Key, Count };
	struct FNote
	{
		ENote Kind = ENote::Count;
		FString Icon, Title, Text;
		Sign::EPlate Plate = Sign::EPlate::Navy;
		TArray<TPair<FName, int32>> Coming;
		bool bBig = false, bStripes = false, bKite = false, bStar = false;
		float Left = 10.f;
	};
	bool FillNote(ENote Kind, FNote& N) const;
	bool PickNote(FNote& N) const;
	bool PhoneNote(FNote& N) const;
	float Notes(const Sign::FPainter& P, float Top) const;
	float PaintNote(const Sign::FPainter& P, float Top, const FNote& N) const;
	/** Somebody has arrived, and the corner says so instead of a call. */
	bool IsArrival() const;
	mutable FString NoteSeen;
	mutable double NoteAt = 0;
	mutable float NoteLow = 0.f, NoteRight = 0.f;
	static inline bool bNextNote = false;
	int32 Demo = -1;
	double DemoUntil = 0;
	void WaveSign(const Sign::FPainter& P) const;
	void Record(const Sign::FPainter& P) const;
	/** The wheel's curse while it's on, in CurseNote.cpp. */
	void CurseNote(const Sign::FPainter& P) const;
	/** In the building view: the piece of road a tower on this square would reach. */
	void Reach(const Sign::FPainter& P) const;
	/** The words about the place in hand. They are painted after the towers' tags and keep clear of them. */
	struct FSpotSays { FString Text; FVector2f Mid = FVector2f::ZeroVector; bool bGood = true; float Shake = 0.f; };
	mutable FSpotSays SpotSays;
	/** Where the towers' own tags are in this picture. */
	TArray<FBox2f> TagBoxes;
	void SaySpot(const Sign::FPainter& P) const;
	FString StoryIcon(const struct FWaveStory& S) const;
	void TankBar(const Sign::FPainter& P) const;
	void BossBar(const Sign::FPainter& P);
	float ShownBoss = 1.f;
	void Minimap(const Sign::FPainter& P) const;
	void CarCorner(const Sign::FPainter& P) const;
	void LifeRing(const Sign::FPainter& P) const;
	/** Down: how many pixels lower than above the boost board. */
	void XpCount(const Sign::FPainter& P, float Down = 0.f) const;
	void BoostBoard(const Sign::FPainter& P) const;
	void BuildHint(const Sign::FPainter& P) const;
	void TrickButton(const Sign::FPainter& P) const;
	void TrickCall(const Sign::FPainter& P) const;
	/** The two items the car can throw, and while one is held, where it will land. */
	void ItemSlots(const Sign::FPainter& P) const;
	/** "Grandpas: 112 sent flying", big and above the two pictures. Above is how far up their top is, in pixels of this painter. */
	void ItemTally(const Sign::FPainter& P, float Above) const;
	/** How much room those lines take right now, for whatever else stands there. */
	float TallyHigh() const;
	/** With few signs everything shrinks to about two thirds, and these two would be too small to notice. So they keep more of their size, and this moves them so that they still stand right above the weapons. */
	static constexpr float ItemsBigger = 1.35f;
	static float ItemsDown(float Up) { return 205.f - (205.f - Up) / ItemsBigger; }
	/** The top of the two pictures, from the bottom of the sheet at full size. */
	static constexpr float ItemsTop = 356.f;
	void ItemAim(const Sign::FPainter& P) const;
	mutable int32 SeenNoItem = 0;
	void WeaponCorner(const Sign::FPainter& P) const;
	void Evolved(const Sign::FPainter& P) const;
	void Fixing(const Sign::FPainter& P) const;
	/** Something that takes a few seconds, at the bottom in the middle. */
	void Underway(const Sign::FPainter& P, const FString& What, float SecondsLeft, float Share) const;
	/** At the open gate, between waves: the race, its key, and what happens to the round. */
	void RaceSign(const Sign::FPainter& P) const;
	/** In the tutorial: one line at the bottom about what helps right now. */
	void TutorialTip(const Sign::FPainter& P) const;
	mutable FTutorial Tutorial;
	/** Where that sign stood and in which frame, so that the arrows at the edge can make room for it. */
	mutable FVector2f RaceSignAt = FVector2f::ZeroVector, RaceSignSize = FVector2f::ZeroVector;
	mutable double RaceSignSeen = -1.0;
	/** Whether that place belongs to the race's sign in this picture, or to the tutorial's tip. A picture can be painted twice, and the tip must not make way for itself then. */
	mutable bool bRaceHasIt = false;
	/** Seconds left over every chest you can see. */
	void ChestTags(const Sign::FPainter& P) const;
	void SquareTags(const Sign::FPainter& P) const;
	void SquareGain(const Sign::FPainter& P);
	class ATowerActor* BuildOnSite(int32 Site, FName Type);
	void CarrierTags(const Sign::FPainter& P, TArray<FBox2f>* BuildBoxes = nullptr) const;
	SignRoom::FArrows MakeRoom() const;
	FString CallText() const;
	/** What the tags over chests cover in this picture, and how wide the sign of a new trick is. Arrows keep off both. */
	mutable TArray<FBox2f> ChestTagBoxes;
	mutable EdgeGuide::FChoice ChestChoice;
	mutable EdgeGuide::FHistory EdgeHistory;
	mutable EdgeGuide::FGlide EdgeGlide, TagGlide;
	/** Where a tag or a face is on its way to its place. Never on a sign. */
	FVector2f Glided(FIntPoint Key, FVector2f To, float Half, float Above, float Below) const;
	mutable TArray<int32> MarkedBosses;
	mutable int32 GuidedBoss = INDEX_NONE;
	mutable float LearnedWide = 0.f;
	/** The same for the count of the last throw. */
	mutable float TallyWide = 0.f;
	void Edges(const Sign::FPainter& P) const;
public:
	/** For the test: the arrows at the edge in the last frame, and how many of them lay on the sign at the race's gate. */
	static inline int32 ArrowsDrawn = 0, ArrowsOnSign = 0;
	/** On a phone: words at the edge, and how many of them lie on a button, the stick, a sign or the map. For tests. */
	static inline int32 WordsDrawn = 0, WordsOnSigns = 0;
private:
	void Banner(const Sign::FPainter& P) const;
	/** One line about an enemy who comes for the first time, with its top in the middle at this height. Returns how high it is, or 0 when nobody is new. */
	float NewEnemy(const Sign::FPainter& P, float Top) const;
	mutable FNewcomers Newcomers;
	/** How far the signs at the top middle reach: half their width, and their lower edge. What this picture has so far, and what the last one had, so arrows and the chests' tags stay off them. */
	mutable FVector2f SignsNow = FVector2f(0.f, 0.f);
	FVector2f SignsWere = FVector2f(0.f, 0.f);
	/** What the signs cover in this picture and in the last one. Tags over chests, badges, faces and arrows keep off all of it. Some signs are painted after them, so they go by the last picture. */
	mutable TArray<FBox2f> SignsCover;
	TArray<FBox2f> SignsCovered;
	bool bHelpCovers = false;
	void Covers(FVector2f At, FVector2f Size) const { SignsCover.Add(FBox2f(At, At + Size)); }
	void Reaches(float Half, float Low) const { SignsNow = FVector2f(FMath::Max(SignsNow.X, Half), FMath::Max(SignsNow.Y, Low)); }
	void Help(const Sign::FPainter& P) const;

	void BuildMap(Sign::FPainter& P);
	void Landing(const Sign::FPainter& P, bool bSign);
	void LandingCard(const Sign::FPainter& P) const;
	mutable int32 Nearby = INDEX_NONE;
	mutable FVector2f NearPoint = FVector2f::ZeroVector;
	mutable FName NearKind;
	bool HoverMap(FVector2f Point) const;
	void Figures(Sign::FPainter& P);
	void PanelFigure(const Sign::FPainter& P, const FString& Picture, FVector2f Foot, FVector2f Size) const;
	void QuickBoard(Sign::FPainter& P);
	void Compare(Sign::FPainter& P);
	/** The same on a phone, in BuildPhone.cpp. */
	void PhoneCard(Sign::FPainter& P);
	void PayerSwitch(const Sign::FPainter& P, FVector2f At, FVector2f Size);
	/** Auto-upgrades for many towers at once, on a phone. Kind none: all kinds. */
	void PhoneAll(Sign::FPainter& P);
	struct FPhoneOrder { int32 Towers = 0, Needs = 0, Planned = 0; };
	FPhoneOrder PhoneOrder(FName Kind, bool bSteps) const;
	void PickGroupStep(int32 Path, int32 Tier);
	void ApplyPhoneAll();
	void StopPhoneAll();
	bool bPhoneAll = false;
	FName PhoneKind;
	/** The tower on the phone's card and its steps, to notice another one. */
	TWeakObjectPtr<ATowerActor> PhoneFor;
	int32 PhoneSteps = -1;
	void Overview(Sign::FPainter& P);
	void WaveBoard(const Sign::FPainter& P);
	void Census(const Sign::FPainter& P);
	float Tray(Sign::FPainter& P);
	TowerSigns::FBoard Forecast;
	int32 HoverRole = INDEX_NONE;
	FBox2f CompareArea{ ForceInit };
	FName HoveredTower;
	bool bCardLeft = false;
	bool bExtendSelection = false;
	/** View is down on the gamepad. An undo or a step to the next tower ends the selection above, but the button is still held and X, Y and RB still belong to it. */
	bool bViewHeld = false;
	TArray<TWeakObjectPtr<ATowerActor>> Selected;
	bool MultiSelect(ATowerActor& T);
	void CompareMeters(const Sign::FPainter& P, const ATowerActor& T, FVector2f At, int32 Path, int32 Tier, float PhoneWide = 0.f) const;
	void QuickPreview();
	void HoverRange(const Sign::FPainter& P, const ATowerActor& T) const;
	void TierStats(const Sign::FPainter& P, const ATowerActor& T, FVector2f At, bool bSmall, bool bPreview, int32 Path, int32 Tier) const;
	bool bPreviewTier = false;
	bool SellButton(const Sign::FPainter& P, FVector2f At, float Width);
	void AskSale();
	void SalePrompt(const Sign::FPainter& P);
	void CancelSale();
	void ConfirmSale();
	TWeakObjectPtr<ATowerActor> SaleTarget;
	int32 SaleQuote = 0;
	FString Goodbye;
	double SoldAt = -100.;
	void PickTower(ATowerActor& T);
	void ChooseTier(int32 Path, int32 Tier);
	void BuyNext(int32 Path);
	void BeginGroup(FName Type);
	void ApplyGroup();
	void MergeNow(ATowerActor& T, const struct FMergeInfo& Recipe);
	void AfterBuild(ATowerActor* Tower);
	bool bAllTiers = false, bReturnQuick = false, bGroup = false, bPinned = false, bDraggingCard = false;
	FKey RepeatKey;
	bool bRepeated = false;
	int32 GroupGoals[2] = {};
	bool HasGroupGoal() const { return GroupGoals[0] || GroupGoals[1]; }
	bool InGroup(const ATowerActor& T) const;
	void WalletSwitch(const Sign::FPainter& P, FVector2f At, float Width);
	void SwitchGoalWallet();
	FString GoalNotice;
	double GoalNoticeAt = -100;
	FBox2f QuickRoom() const;
	float RackWidth() const { return !bCompare && Chosen.IsValid() && !FullBoard() ? W - 430.f : W; }
	struct FTowerButton { FName Id; FVector2f Centre; float Radius; FVector2f Foot; };
	TArray<FTowerButton> TowerButtons;
	void CarMarker(const Sign::FPainter& P, const FBox2f& Room);
	void RangeMap(const Sign::FPainter& P, const ATowerActor& T) const;
	void LandingHeat(const Sign::FPainter& P) const;
	void LinkPairs(const Sign::FPainter& P);
	void MergeSign(const Sign::FPainter& P);
	void NextAlert();
	void Celebrate(ATowerActor& T);
	void UndoBuild();
	void BuyRepair(ATowerActor& T);
	FBuildUndo Purchases;
	bool Sleeping(const ATowerActor& T) const;
	double TabHintAt = -100.;
	TWeakObjectPtr<ATowerActor> Offer, Celebrated;
	double CelebrateAt = -100.;
	float PreviewRadius(const ATowerActor& T) const;
	float TierRadius(const ATowerActor& T, int32 Path, int32 Tier) const;
	void FrameTower(const ATowerActor& T);
	void MapEdge(const Sign::FPainter& P) const;
	TArray<TWeakObjectPtr<class UStaticMeshComponent>> HiddenSky;
	TArray<TWeakObjectPtr<class UExponentialHeightFogComponent>> BuildHaze;
	FString TowerDetail;
	float FrameRadius = 0.f;
	FTowerSize FramedModel;
	float MapBottom() const;
	void MeasureMap();
	/** The towers you brought, along the bottom. Returns how high they stand, with the sign above them. */
	float Cards(Sign::FPainter& P);
	/** The card with this place in the row, as if clicked: the number keys. */
	void GrabCard(int32 Which);
	/** The next or the last card: the shoulder buttons. */
	void StepCard(int32 Way);
	void Wallet(const Sign::FPainter& P, float X) const;
	void Board(Sign::FPainter& P);
	void PathRow(Sign::FPainter& P, ATowerActor& T, int32 Path, FVector2f At);
	void Choice(Sign::FPainter& P, ATowerActor& T, FVector2f At);
	/** The right half of the choice: what the tower has saved, and the upgrade shown becomes its goal. */
	void GoalSign(Sign::FPainter& P, ATowerActor& T, FVector2f At);
	/** The upgrade shown becomes the goal, or stops being it. */
	void ToggleGoal();
	void TierSix(const Sign::FPainter& P);

	void Pause(Sign::FPainter& P);
	/** What the pause menu asks about: 0 nothing, 1 starting over, 2 quitting. */
	int32 Asking = 0;
	void Won(Sign::FPainter& P);
	void Lost(Sign::FPainter& P);
	float Line(const Sign::FPainter& P, FVector2f At, float Width, const FString& Left, const FString& Right) const;

	void Buy();
	void TakeFree();
	void Close();
	void ChooseSite(int32 Site);
	void ChooseCard(FName Type);
	void Shake(FName What);
	float ShakeOf(FName What) const;
	bool Project(const FVector& World, FVector2f& Out) const;
	/** What it takes to find a place in the world on the screen. The same for every point of one picture. */
	struct FLens { FMatrix Matrix = FMatrix::Identity; FIntRect View; float Scale = 1.f; bool bOk = false; };
	FLens MakeLens() const;
	/** Only set while painting. In between the camera moves, so everybody else gets a fresh one. */
	mutable TOptional<FLens> Lens;
	FString TowerNumber(FName Type) const;
	FString TowerPicture(FName Type, int32 Path, int32 Tier) const;
	FString TowerPicture(const ATowerActor& T) const;
	FString MergedPicture(FName Type) const;
	FLinearColor PathColor(FName Type, int32 Path) const;

	TWeakObjectPtr<ARoundController> Owner;
	FVector2f FingerFrom = FVector2f::ZeroVector;
	bool bFingerMoved = false;
	ARoundGame* Round = nullptr;
	mutable Sign::FSpots Spots;
	FLootScreen Loot;
	/** Chests have a sheet of their own on a phone, inside the round corners and with everything bigger. */
	FVector2f PickAt = FVector2f::ZeroVector, PickSize = FVector2f::ZeroVector, PickTouched = FVector2f::ZeroVector;
	float PickFit = 1.f;
	bool bPickMoved = false;
	FVector2f PickPoint(FVector2f Pixels) const;
	mutable int32 SeenRefused = 0;
	float W = 1920, H = 1080, Scale = 1, Dt = 0, HudScale = 1;
	/** While building with fingers the whole sheet is bigger (HudScale) and begins beside the camera island, this many pixels of the big sheet from the left. */
	float SheetX = 0.f;
	FVector2f PlaceWas = FVector2f::ZeroVector, PlacePx = FVector2f::ZeroVector;
	FVector2f ToSheet(FVector2f Pixels) const;
	/** With fingers a tower in the hand stands on a place of its own, above the thumb, until somebody taps the tick or the cross. */
	bool bPlaced = false;
	FVector2f PlaceAt = FVector2f::ZeroVector;
	/** The good place it has snapped to, or INDEX_NONE. */
	int32 PlaceOn = INDEX_NONE;
	void ConfirmPlace();
	void PlaceSigns(Sign::FPainter& P);
	/** Plus and minus for the map, for whoever doesn't think of two fingers. */
	void ZoomSigns(Sign::FPainter& P);
	/** Two rows of towers. A phone is wide enough for eight in one. */
	bool TwoRows() const;
	/** With fingers a tower's card has the sheet for itself. */
	bool CardAlone() const;
	double Now = 0;

	float ShownBoost = 0, ShownXp = 0, ShownTank = 1, LagTank = 1, HelpFade = 1, OpenedAt = 0;
	bool bHelp = true, bHelpAsked = false; // asked for with H: then it stays
	/** The sign of the waiting wave: 1 is big, 0 is the slim line that leaves the road free. */
	float SignSize = 1.f, StoodFor = 0.f;
	int32 LastPhase = 0;
	double PhaseAt = 0;

	// building
	int32 Pad = INDEX_NONE;
	/** Any place on the ground: where the pointer is, or the middle of the view with a gamepad or keys. */
	FBuildSpot Aim;
	/** Chosen without a tower in hand. Now the card with the towers waits. */
	bool bHeld = false;
	FVector2f HeldAt = FVector2f::ZeroVector;
	/** The mouse is on something that can be clicked. */
	bool bOver = false;
	/** The view was moved with the stick or keys, so its middle is where towers go. */
	bool bCentre = false;
	FVector2f MousePx = FVector2f::ZeroVector;
	/** The see-through tower needs a square of its own while it moves around. */
	FTowerSite AimSite;
	FTransform AimStand;
	bool bGhostOk = false, bGhostFree = false;
	/** Whether pointing at the ground means building there right now. */
	bool OnGround() const;
	bool PointedAt(FVector2f& Out) const;
	void ChooseGround();
	bool BuildHere(FName Type);
	void Ground(const Sign::FPainter& P);
	/** Mustard ring, lit roads and how many surfers a tower would see. */
	void Reach(const Sign::FPainter& P, const FVector& Where, FName Kind, bool bAllowed) const;
	FName Pick;
	TWeakObjectPtr<ATowerActor> Chosen;
	int32 SubPath = 0, SubTier = 1;
	/** The big picture of a finished or merged tower takes no button before this many seconds, and names one from then on. */
	static constexpr float SixWait = 1.f;
	double SixAt = -100;
	FString SixTag, SixPicture, SixName, SixWhat;
	TWeakObjectPtr<ATowerActor> Ghost;
	FName GhostType;
	int32 GhostSite = INDEX_NONE;
	FVector LookAt = FVector::ZeroVector;
	float Zoom = 26000.f, MaxZoom = 52000.f;
	FVector MapFocus = FVector::ZeroVector, MapMin = FVector::ZeroVector, MapMax = FVector::ZeroVector;
	float MeasuredWidth = 0.f;
	bool bOverview = false;
	TWeakObjectPtr<ATowerActor> Growing;
	float LastRadius = 0.f, FromRadius = 0.f;
	double GrowthAt = -100.;
	bool bFollow = false; // the view follows the choice made with keys
	FVector2f PanBy = FVector2f::ZeroVector;
	bool bMouse = false;
	FName ShakeWhat;
	double ShakeAt = -100;
	bool bLeftSide = true;

	// Minimap caches: projected road polylines (invalidated on map/open-road/size change) and 20 Hz crowd dots.
	mutable FName MiniCacheMap;
	mutable int32 MiniCacheOpen = -1;
	mutable bool MiniCachePlain = false;
	mutable float MiniCacheScale = 0.f, MiniCacheX = 0.f, MiniCacheY = 0.f;
	mutable FVector2f MiniCacheAt = FVector2f(-1.f, -1.f);
	mutable TArray<TArray<FVector2f>> MiniCacheAllRoads;
	mutable TArray<TArray<FVector2f>> MiniCacheOpenRoads;
	mutable double MiniCacheDotsTime = -100.0;
	mutable TArray<FVector3f> MiniCacheDots;
	mutable TMap<FIntPoint, TPair<FVector2f, int32>> MiniScratchGroups;

	float PaintAccum = 0.f;
	bool bWasNoHud = false;
};
