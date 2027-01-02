#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Engine/EngineBaseTypes.h"
#include "TuneMenu.h"
#include "TuneView.h"
#include "TunePanel.generated.h"

class ABuggyPawn;
class SWidget;
class UBuggyTuning;

/** Something the search of the F1 menu found: a page, or one line of it. */
struct FTuneFound { int32 Page = INDEX_NONE, Line = INDEX_NONE; };

/** One line that isn't at its default. */
struct FTuneDifference { FString Page, Name, Text; /** It can change how a round goes, and somebody set it. */ bool bRules = false; };

/**
 * F1: the menu for trying things out while playing. Its pages come from TuneMenu.h, and any file can add one.
 * Changed lines are kept outside the game's folder, in %LOCALAPPDATA%\WipeoutBuggy\Saved\DrivingTune.json, so a new version never touches them.
 * Test drives ignore the file.
 */
UCLASS()
class UTunePanel : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Whether F1 and F2 do anything. Not in the copy for friends, unless it starts with -F1. Saved values count either way. */
	static bool& KeysOn();
	/** Returns true when the key was for the panel. */
	bool Key(const FKey& K, bool bRepeat = false);
	/** For the search. Letter is what the key writes on the player's keyboard. While somebody types, every key of the keyboard ends here, except for the F keys. */
	bool Type(const FKey& K, uint32 Letter, bool bControl = false, bool bRepeat = false);
	bool IsSearching() const { return bOpen && bGroups && bSearching; }
	void StopSearch();
	void ForgetRecent();
	/** Pages in groups with a search, or one long list of pages as it was before. */
	static inline bool bGroups = true;
	/** The mouse, in places on the screen. Each returns true when it was for the menu, so the game never sees that click. */
	bool MouseDown(const FVector2D& At, const FKey& Button);
	bool MouseUp(const FKey& Button);
	bool MouseMove(const FVector2D& At);
	bool Wheel(const FVector2D& At, float Clicks);
	/** A finger, in places on the screen. True when it was for the menu. */
	bool Finger(ETouchType::Type Type, int32 Index, const FVector2D& At);
	/** The same for -FingerPlay, in shares of the picture. */
	void PretendFinger(ETouchType::Type Type, int32 Index, const FVector2D& Share, bool& bTaken);
	bool IsOpen() const { return bOpen; }
	/** The mouse is on the menu, or still holds something of it. */
	bool HasMouse() const;
	/** Clicks through every page the way a player would and says whether it all did what it should. For tests. */
	bool CheckMouse(FString& Said);
	/** For tests: opens a page and returns its name, or nothing after the last one. */
	FString ShowPage(int32 Which);
	static FString File();
	/** 0 a new car, 1 today's with the player's own changes, 2 one with every upgrade. The numbers come from data/cars.csv. */
	void PickCar(int32 Which);
	int32 PickedCar() const { return Car; }
	/** "Speed of time" from the F1 menu. It multiplies the game speed from the settings. */
	static inline float TimeScale = 1.f;
	/** Which car the numbers are for, by its name in data/cars.csv. The car calls this itself when it is switched. */
	void ShowVehicle(FName Which);
	FName Vehicle() const { return Showing; }
	/** One of three sets of driving and camera numbers. */
	void PickSetup(int32 Which);
	int32 PickedSetup() const { return Setup; }
	/** Switches through all cars and setups and back, and says whether every number is the same as before. For tests. */
	bool CheckCars();

	// ---- for pages
	UWorld* World() const;
	ABuggyPawn* Buggy() const;
	/** Runs every frame in real seconds, also while the menu is closed. */
	void EveryFrame(TFunction<void(float)> Do) { Frames.Add(MoveTemp(Do)); }
	/** A short message at the top of the screen. */
	void Say(const FString& What, float Seconds = 1.6f);
	void Save();
	double Field(FName Name) const;
	void SetField(FName Name, double Value, bool bAnyCar);
	/** The number as the game came, and a counter that goes up with every change. */
	double PlainField(FName Name) const;
	/** The same number in today's version of the car that is showing, before the player changed anything. */
	double UsualField(FName Name) const { const double* V = Untouched.Find(Name); return V ? *V : PlainField(Name); }
	/** Adds what the player changed about the driving to a car the garage has put together: each change counts as a share, so 10% faster stays 10% faster on any level. */
	void AddChanges(UBuggyTuning& Into) const;
	/** Compare a car in the garage without switching the live F1 setup to it. */
	void PreviewChanges(FName Which, UBuggyTuning& Into) const;
	int32 Version = 0;
	/** Every line that differs from its default right now, for the records of rounds and problems. */
	TArray<FTuneDifference> Differences() const;
	/** For robots that play: puts one line, by its key, back to the game's own value until the game closes. Nothing is saved, because a test never writes the player's file. Returns the line as the reports name it if it was changed, or nothing. */
	FString PutBack(FName Key);
	/** Told whenever somebody changes a line or presses Enter on it, with the names of the page and the line, and whether the line can change how a round goes. */
	TFunction<void(const FString&, const FString&, bool)> OnUsed;
	/** Whether using this line can change how a round goes. Looks, sound, signs and numbers that are only shown never do. */
	static bool ChangesRules(const FTunePage& P, const FTuneLine& L);
	/** How often somebody has used such a line since the game started. A round that saw it go up doesn't count for achievements. */
	static inline int32 RulesTouched = 0;

private:
	friend class FTunePage;
	friend class STuneView;
	friend class AMenuTest;
	bool Changed(const FTuneLine& L) const;
	bool Locked(const FTuneLine& L) const { return L.bSetup && !L.bAnyCar && Car != 1; }
	TArray<int32> ShownPages() const;
	/** The lines of a page that show right now, as places in its Lines. */
	TArray<int32> ShownLines(int32 Which) const;
	bool Shows(const FTuneLine& L) const { return !L.Shown || L.Shown(World()); }
	/** The shown pages in the order Tab goes through them: group after group, or as in the old list. */
	TArray<int32> Walk() const;
	void Turn(int32 Way);
	/** To the page used last in that group, or to its first one. */
	void PickGroup(ETuneGroup Group);
	/** Remembers that a page was used: a click on it, a line changed, or found with the search. */
	void Use(int32 Which);
	void StartSearch(const FString& With);
	/** Fills Found and Elsewhere for what is typed right now. */
	void Search();
	void OpenFound(int32 Which);
	void Reset(FTuneLine& L);
	void Load();
	void Open(bool bOn);
	void Draw();
	bool Tick(float Dt);
	/** One step on a line, from the keys, a button or the wheel. */
	void ChangeLine(int32 Line, int32 Way);
	void ResetLine(int32 Line);
	void Tell(const FTuneLine& L) { if (!Pages.IsValidIndex(Page)) return; Use(Page); const bool bRules = ChangesRules(Pages[Page], L); RulesTouched += bRules; if (OnUsed) OnUsed(Pages[Page].Name, L.Name, bRules); }
	void SlideTo(const FVector2D& At);
	void RollOn(float Dt);
	/** The finger on the menu: where it began and was, on what, and what it turned out to do. */
	struct FHand { int32 Index = INDEX_NONE; FVector2f From = FVector2f::ZeroVector, Was = FVector2f::ZeroVector; FTuneSpot Spot; double Since = 0., WasAt = 0.; bool bMoved = false, bSlides = false; float Value = 0.f; };
	FHand Hand;
	/** Remembers what the player changed on this car, and fills in all numbers for the picked car, stage and setup. */
	void KeepSetup();
	void UseNumbers();

	TArray<FTunePage> Pages;
	int32 Page = 0, Picked = 0, Car = 1, Setup = 0;
	/** The search: what is typed, what it found, and which of that is picked. */
	FString Typed;
	bool bSearching = false;
	/** Just came from the search. Then Backspace goes back to it, because whoever wanted to erase a letter mustn't reset everything. */
	bool bFromSearch = false;
	TArray<FTuneFound> Found;
	int32 PickedFound = 0;
	/** Pages that fit but don't show right now, like a race's page during a round. */
	TArray<FString> Elsewhere;
	/** The names of the pages used last, the newest first. */
	TArray<FString> Recent;
	/** All names the way the search compares them, by page, and its lines by their place. */
	TArray<FString> PlainPages;
	TArray<TArray<FString>> PlainLines;
	FName Showing = "Buggy"; // the car whose numbers are in use
	/** Per car and setup: what differs from that car's own numbers, by key. */
	struct FSetups { TMap<FName, double> Of[3]; };
	TMap<FName, FSetups> Cars;
	/** Today's numbers of the car that is showing, before the player's changes. */
	TMap<FName, double> Untouched;
	/** What a line allows, to rein in a value from the file. Tuning lines by their field and in the field's own unit, the others by their key and as shown. Reset never asks these, so a default outside the range comes back exactly. */
	TMap<FName, TPair<double, double>> TuningBounds, LineBounds;
	/** How many options a choice has right now, by its key. */
	TMap<FName, TFunction<int32()>> ChoiceCounts;
	TMap<FName, double>& Mine() { return Cars.FindOrAdd(Showing).Of[Setup]; }
	bool bOpen = false;
	TSharedPtr<class STuneView> Panel;
	TSharedPtr<SWidget> Note;
	double NextStep = 0; // while − or + is held down
	bool bUnsaved = false, bGuest = false;
	TSharedPtr<class FTuneKeys> Keys;
	TArray<TFunction<void(float)>> Frames;
	FTSTicker::FDelegateHandle Ticker;
	FDelegateHandle Deactivates;
	double Last = 0, NoteUntil = 0, NextIdleTick = 0;
	FString NoteText;
};
