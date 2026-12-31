#pragma once

#include "CoreMinimal.h"
#include "FirstStart.h"
#include "InputCoreTypes.h"
#include "SafeFile.h"
#include "SignKit.h"

class UWorld;

/** Things a key or button can do. The order is the one on the settings page. */
enum class EAct : uint8 { Go, Brake, Left, Right, Boost, Drift, Trick, Item1, Item2, Build, Wave, Camera, Watch, Behind, Reset, Menu, Count };

/** One line of the settings screen. */
struct FSettingRow
{
	FName Key;
	const TCHAR* Label;
	const TCHAR* What;
	/** With options it's a choice, otherwise a slider. */
	int32 Least, Most, Step, Default;
	const TCHAR* Unit;
	TArray<TPair<int32, FString>> Options;
	bool IsSlider() const { return Options.IsEmpty(); }
};

struct FSettingPage
{
	const TCHAR* Name;
	TArray<FSettingRow> Rows;
};

/** What other code reads every frame. */
struct FLiveSettings
{
	float Shake = 1.f, Fov = 0.f, Dead = .16f, Hud = 1.f, Vibration = .7f, Music = 1.f, Effects = 1.f, Engine = 1.f, Voice = 1.f, Speed = 1.f;
	bool bTalk = true, bLevel = false, bCalm = false, bBoostToggle = false, bAutoGas = false, bSymbols = false, bCountdown = true, bNonstop = true, bFrames = false, bFewSigns = true;
	FLinearColor Danger = Sign::Red;
	/** While driving in a round, see DriveCamera.h: which camera, after how many seconds free look swings back (0 never), and how fast the mouse and the stick turn it. */
	int32 Camera = 1;
	float LookBack = 1.5f, LookSpeed = .4f, StickSpeed = 1.f;
	bool bLookFlipped = false;
};

/**
 * The player's settings. Every change counts and is saved right away, in Settings.json beside the profile, so a broken one never costs any progress.
 * To add a setting: a row in Pages(), and in Apply() what it does. Rows for things the game doesn't have yet stay out until it does.
 */
class FGameSettings
{
public:
	static FGameSettings& Get();
	/** Comfort, Driving, Picture, Sound. The Buttons page is made from the actions. */
	const TArray<FSettingPage>& Pages();
	const FSettingRow* Row(FName Key);

	int32 Num(FName Key) const { const int32* Trial = Preview.Find(Key); return Trial ? *Trial : Values.FindRef(Key); }
	/** Without bKeep it only counts until the game closes. Keep() writes it down later. */
	void Set(FName Key, int32 To, UWorld* World, bool bKeep = true);
	/** Until the player says yes, even a save retry must write the old picture. */
	void TryPicture(const TMap<FName, int32>& To);
	void FinishPicture(bool bKeep, UWorld* World);
	/** Read Alt+Enter or a window resize before opening the menu. */
	void ReadWindow();
	/** The size shown in borderless is always the desktop size. */
	int32 DisplaySize(int32 Mode, int32 Size) const;
	void Keep() { Save(); }
	/** Hints that come only once on this computer. They stay in the same file. */
	bool WasTold(const TCHAR* Hint) const;
	void Tell(const TCHAR* Hint, bool bWas = true);
	/** The last try to write the file failed. */
	bool bUnsaved = false;
	/** The page goes back to how the game came. */
	void Reset(const TCHAR* Page, UWorld* World);
	/** Once when the game starts. */
	void Start(UWorld* World);
	/** Again after anything that builds the world or the car anew. */
	void Apply(UWorld* World);
	/** A robot recording needs the same mix without changing the picture or controls. */
	void ApplySound(UWorld* World) const;

	// ---- buttons
	FKey KeyOf(EAct A, bool bPad) const { return Keys[(int32)A][bPad ? 1 : 0]; }
	/** Which action has it already. Count when nobody does. */
	EAct Holder(const FKey& K, bool bPad) const;
	static bool IsFixed(EAct A, bool bPad) { return A == EAct::Menu || (bPad && (A == EAct::Left || A == EAct::Right)); }
	/** Whether an action does anything in a race. Building, waves, tricks, throwing and watching the crowd only exist in a round, so those may share a button with the race. */
	static bool InRace(EAct A) { return A != EAct::Build && A != EAct::Wave && A != EAct::Trick && A != EAct::Item1 && A != EAct::Item2 && A != EAct::Watch && A != EAct::Count; }
	/** Buttons the race has for itself. The one list for the main menu, the race's own settings and the race. */
	struct FRaceButton { const TCHAR* Name; Sign::FKeyName Shown; TArray<FKey> Keys; };
	static const TArray<FRaceButton>& RaceButtons();
	static const FRaceButton* RaceButton(const FKey& K) { return RaceButtons().FindByPredicate([&K](const FRaceButton& B) { return B.Keys.Contains(K); }); }
	/**
	 * Keys and buttons that mean something of their own on every page, in every question and in the building view: they choose, step, go back or pick a card.
	 * There they do only that. An action the player put on one of them works while driving, and a page never shows it for anything else.
	 */
	static bool IsPageKey(const FKey& K);
	/** What to paint for an action that can also be pressed on a page. When its key belongs to the page, the page's own way is shown instead. */
	Sign::FKeyName HintOnPage(EAct A, const Sign::FKeyName& Instead) const { const Sign::FKeyName H = Hint(A); return { IsPageKey(KeyOf(A, false)) ? Instead.Key : H.Key, IsPageKey(KeyOf(A, true)) ? Instead.Pad : H.Pad }; }
	static const TCHAR* NameOf(EAct A);
	static const TCHAR* IdOf(EAct A);
	/** A nudge of a stick, which arrives like a button but can't be held on to. */
	static bool IsStick(const FKey& K);
	/** System shortcuts and the mouse wheel cannot act like held driving keys. */
	static bool Reserved(const FKey& K);
	/** Gives the button to an action. If another one had it, that one gets the old button. */
	void Bind(EAct A, bool bPad, const FKey& K);
	/** What to paint on a key cap. Follows the player's own buttons. */
	Sign::FKeyName Hint(EAct A) const;
	static FString Label(const FKey& K);

	static inline FLiveSettings Live;
	/** Goes up when a button changes, so the car can listen for the new one. */
	int32 KeyChanges = 0;

	static TArray<FIntPoint> Resolutions();

private:
	FGameSettings();
	void Save();
	void DefaultKeys();
	/** Without the screen, only the quality and the render size count, and Unreal keeps its own window, resolution, V-Sync and frame limit. */
	void ApplyPicture(bool bScreen = true, bool bWindow = true);
	void FirstQuality();
	/** Uses the quality that was picked for this computer, and "reset" leads back to it from now on. */
	void TakePick(const FFirstStart::FPick& P);
	void ComesWith(FName Key, int32 To);
	void Labels();

	TArray<FSettingPage> All;
	TMap<FName, int32> Values, Preview;
	bool bStarted = false;
	FKey Keys[(int32)EAct::Count][2];
	FString Shown[(int32)EAct::Count][2];
	FSafeFile File;
	TSharedPtr<FJsonObject> Raw;
	/** The picture is only touched when the player asked for something. Until then the game starts the way it always did. */
	bool bPicture = false;
};
