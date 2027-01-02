#include "GameSettings.h"
#include "Phone.h"
#include "PhoneApp.h"
#include "PhoneHeat.h"
#if __has_include("PhonePicture.h")
#include "PhonePicture.h"
#define PHONE_PICTURE 1
#else
#define PHONE_PICTURE 0
#endif
#include "LootScreen.h"
#include "Fingers.h"
#include "RoundGame.h"
#include "AudioDevice.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "FastMode.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "SpeedSwitches.h"
#include "UnrealEngine.h"

using namespace Sign;

FGameSettings& FGameSettings::Get()
{
	static FGameSettings One;
	return One;
}

TArray<FIntPoint> FGameSettings::Resolutions()
{
	TArray<FIntPoint> List, Good;
	UKismetSystemLibrary::GetSupportedFullscreenResolutions(List);
	for (const FIntPoint& R : List) if (R.X >= 1280 && R.Y >= 720 && R.X * 10 >= R.Y * 14) Good.AddUnique(R);
	if (Good.IsEmpty()) Good = { { 1280, 720 }, { 1920, 1080 } };
	Good.Sort([](const FIntPoint& A, const FIntPoint& B) { return A.X != B.X ? A.X < B.X : A.Y < B.Y; });
	return Good;
}

FGameSettings::FGameSettings() : File(TEXT("Settings"), FSafeFile::IsTest())
{
	const TArray<TPair<int32, FString>> OnOff = { { 0, TEXT("Off") }, { 1, TEXT("On") } };
	TArray<TPair<int32, FString>> Sizes;
	for (const FIntPoint& R : Resolutions()) Sizes.Add({ R.X * 10000 + R.Y, FString::Printf(TEXT("%d × %d"), R.X, R.Y) });
	const UGameUserSettings* Now = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	const FIntPoint Desktop = Now ? Now->GetDesktopResolution() : FIntPoint(0, 0);
	const auto AddSize = [&Sizes](const FIntPoint& R)
	{
		if (R.X > 0 && R.Y > 0 && !Sizes.ContainsByPredicate([&](const auto& O) { return O.Key == R.X * 10000 + R.Y; }))
			Sizes.Add({ R.X * 10000 + R.Y, FString::Printf(TEXT("%d × %d"), R.X, R.Y) });
	};
	AddSize(Desktop);
	FIntPoint Size = Now ? Now->GetScreenResolution() : FIntPoint(1920, 1080);
	int32 Mode = Now ? int32(Now->GetFullscreenMode()) : 1;
	// After undocking, Unreal's ini may describe a monitor that is no longer there.
	// A custom window size is valid, but don't put a missing fullscreen mode back in the list.
	const bool bFits = Desktop.X > 0 && Desktop.Y > 0 && Size.X <= Desktop.X && Size.Y <= Desktop.Y;
	if (Desktop.X > 0 && Desktop.Y > 0 && (Size.X <= 0 || Size.Y <= 0 || (Mode == 2 ? !bFits :
		!Sizes.ContainsByPredicate([&](const auto& O) { return O.Key == Size.X * 10000 + Size.Y; }))))
	{
		Size = Desktop;
		Mode = 1;
	}
	if (Size.X <= 0 || Size.Y <= 0) Size = FIntPoint(1280, 720);
	AddSize(Size);

	All = {
		{ TEXT("Comfort"), {
			{ "shake", TEXT("Screen shake"), TEXT("How much landings, hits and explosions move the camera."), 0, 100, 10, 100, TEXT("%") },
			{ "level", TEXT("Keep the horizon level"), TEXT("The camera no longer leans with the car on hills. Helps against feeling sick."), 0, 1, 1, 0, TEXT(""), OnOff },
			{ "calm", TEXT("Flashing and motion"), TEXT("Calm steadies signs and reduces flashes. It turns off race motion blur and speed lines. Some effects still flash."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Full") }, { 1, TEXT("Calm") } } },
			{ "signs", TEXT("Signs while driving"), TEXT("Few: your health, and the rest only when it changes. Hold the Show every sign button to see it all."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Few") }, { 1, TEXT("Everything") } } },
			{ "hud", TEXT("HUD size"), TEXT("Signs and gauges while driving. The game keeps them from touching each other."), 80, 120, 5, 100, TEXT("%") },
			{ "danger", TEXT("Danger color"), TEXT("For surfers on the map and the screen edge. Pick what you see best on green."), 0, 2, 1, 0, TEXT(""), { { 0, TEXT("Red") }, { 1, TEXT("Pink") }, { 2, TEXT("White") } } },
			{ "speed", TEXT("Game speed"), TEXT("Slows everything down in tower defense. You still earn all your points."), 70, 100, 10, 100, TEXT(""), { { 70, TEXT("70%") }, { 80, TEXT("80%") }, { 90, TEXT("90%") }, { 100, TEXT("100%") } } },
			{ "goalwallet", TEXT("Tower goals"), TEXT("All towers use their own savings first. Let them spend your XP too?"), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Tower XP only") }, { 1, TEXT("Also my XP") } } },
			{ "count", TEXT("Countdown after a pause"), TEXT("A short 3, 2, 1 before the surfers move again."), 0, 1, 1, 1, TEXT(""), OnOff },
			{ "nonstop", TEXT("Next wave"), TEXT("By itself: a few seconds after most of the last one is beaten. Or it waits until you send it."), 0, 1, 1, 1, TEXT(""), { { 0, TEXT("When I say so") }, { 1, TEXT("By itself") } } } } },
		{ TEXT("Driving"), {
			{ "dead", TEXT("Stick dead zone"), TEXT("If the car steers by itself, turn this up until the dot stays inside the red circle."), 0, 40, 2, 16, TEXT("%") },
			{ "vib", TEXT("Vibration"), TEXT("How hard the gamepad shakes."), 0, 100, 10, 70, TEXT("%") },
			// The PC comfort page can open settings before card_signs.csv first registers this name.
			{ "Boost", TEXT("Boost"), TEXT("Press once boosts until you press again or the board is empty."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Hold") }, { 1, TEXT("Press once") } } },
			{ "gas", TEXT("Automatic gas"), TEXT("The car drives by itself. You steer, brake and boost."), 0, 1, 1, 0, TEXT(""), OnOff },
			{ "cam", TEXT("Camera"), TEXT("Free look: mouse or camera stick turn the view. Watch the surfers: it turns to the biggest group. Steering never changes."), 0, 2, 1, 1, TEXT(""), { { 0, TEXT("Behind the car") }, { 1, TEXT("Free look") }, { 2, TEXT("Watch the surfers") } } },
			{ "camback", TEXT("Free look swings back"), TEXT("How long after you let go the view returns behind the car."), 0, 0, 1, 15, TEXT(""), { { 5, TEXT("After 0.5 s") }, { 10, TEXT("After 1 s") }, { 15, TEXT("After 1.5 s") }, { 30, TEXT("After 3 s") }, { 60, TEXT("After 6 s") }, { 0, TEXT("Never") } } },
			{ "camspeed", TEXT("Free look with the mouse"), TEXT("How fast the mouse turns the view."), 20, 300, 20, 40, TEXT("%") },
			{ "camstick", TEXT("Free look with the stick"), TEXT("How fast the camera stick turns the view."), 20, 300, 20, 100, TEXT("%") },
			{ "camflip", TEXT("Free look up and down"), TEXT("Flipped: moving the mouse or stick up looks down."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Normal") }, { 1, TEXT("Flipped") } } },
			{ "sym", TEXT("Gamepad buttons show"), TEXT("Auto follows the active controller. If an adapter hides its name, pick the symbols on your pad."), 0, 4, 1, 0, TEXT(""), { { 0, TEXT("Auto") }, { 1, TEXT("Positions") }, { 2, TEXT("Xbox") }, { 3, TEXT("PlayStation") }, { 4, TEXT("Switch") } } } } },
		{ TEXT("Picture"), {
			{ "mode", TEXT("Screen"), TEXT("Borderless makes it easy to switch to other programs."), 0, 2, 1, Mode, TEXT(""), { { 0, TEXT("Full screen") }, { 1, TEXT("Borderless") }, { 2, TEXT("Window") } } },
			{ "res", TEXT("Resolution"), TEXT("More pixels look sharper and cost speed. Borderless always uses your screen's own size, so another one switches to full screen."), 0, 0, 1, Size.X * 10000 + Size.Y, TEXT(""), Sizes },
			{ "fps", TEXT("Frame limit"), TEXT("A steady lower number feels better than a jumping higher one."), 0, 0, 1, 0, TEXT(""), { { 30, TEXT("30") }, { 60, TEXT("60") }, { 120, TEXT("120") }, { 144, TEXT("144") }, { 240, TEXT("240") }, { 0, TEXT("No limit") } } },
			{ "sync", TEXT("V-Sync"), TEXT("Stops the picture from tearing, but adds a little delay."), 0, 1, 1, Now && Now->IsVSyncEnabled() ? 1 : 0, TEXT(""), OnOff },
			{ "qual", TEXT("Picture quality"), TEXT("Fast gives the highest frame rate while keeping edges crisp and colors clean. Ultra is the full picture."), 0, 4, 1, 3, TEXT(""), { { 4, TEXT("Fast") }, { 0, TEXT("Low") }, { 1, TEXT("Medium") }, { 2, TEXT("High") }, { 3, TEXT("Ultra") } } },
			{ "rend", TEXT("Render size"), TEXT("Draws the world smaller and sharpens it. Signs and text always stay sharp."), 50, 100, 5, 100, TEXT("%") },
			{ "bright", TEXT("Brightness"), TEXT("You should just see the rocks in the dark corners."), 50, 150, 5, 100, TEXT("%") },
			{ "view", TEXT("Field of view"), TEXT("Higher shows more road at the sides and feels faster."), 70, 110, 2, 90, TEXT("°") },
			{ "ctr", TEXT("Show frames per second"), TEXT("A small number in the bottom middle."), 0, 1, 1, 0, TEXT(""), OnOff } } },
		// How a new game starts: about 8 dB below full, so nobody has to turn it down first, with room to go up. The music is just under the fights and the engine a little lower.
		{ TEXT("Sound"), {
			{ "all", TEXT("Everything"), TEXT("All sound in the game."), 0, 100, 10, 50, TEXT("%") },
			{ "music", TEXT("Music"), TEXT("The tunes, in the menus and in battle."), 0, 100, 10, 70, TEXT("%") },
			{ "motorvol", TEXT("Engine"), TEXT("Your own car: engine, tires, boost and wind."), 0, 100, 10, 60, TEXT("%") },
			{ "sfx", TEXT("Weapons and fights"), TEXT("Splashes, towers, surfers, rivals, quacks and buttons."), 0, 100, 10, 80, TEXT("%") },
			{ "talk", TEXT("Your driver talks"), TEXT("A short shout at a boost, a big jump, a hard hit and the end. No words, but everybody has their own voice."), 0, 1, 1, 1, TEXT(""), OnOff },
			{ "voice", TEXT("Your driver's voice"), TEXT("How loud your driver is."), 0, 100, 10, 80, TEXT("%") },
			{ "bgs", TEXT("Sound in the background"), TEXT("Keep playing sound when you switch to another program."), 0, 1, 1, 0, TEXT(""), OnOff } } } };

	// Only a phone has these two, and there they stand for the picture quality, the render size and the frame limit.
	if (FPhoneHeat::On()) for (FSettingPage& P : All) if (!FCString::Strcmp(P.Name, TEXT("Picture")))
	{
		P.Rows.Insert({ "heat", TEXT("Battery and heat"), TEXT("How rich the picture is. It gets simpler by itself when the phone is warm."), 0, 3, 1, 1, TEXT(""), { { 0, TEXT("Save battery") }, { 1, TEXT("Balanced") }, { 2, TEXT("Best picture") }, { 3, TEXT("My own") } } }, 0);
		TArray<TPair<int32, FString>> PaceOpts = { { 0, TEXT("Automatic") }, { 2, TEXT("30") }, { 1, TEXT("60") } };
		if (FPhoneHeat::MostFrames() >= 120) PaceOpts.Add({ 3, TEXT("120") });
		P.Rows.Insert({ "pace", TEXT("Frames per second"), TEXT("How smooth everything moves."), 0, 3, 1, 1, TEXT(""), MoveTemp(PaceOpts) }, 1);
		// The single things. A preset sets all of them, and whoever changes one has a picture of their own. What the steps do is in PhonePicture.cpp.
		const TArray<TPair<int32, FString>> Much = { { 0, TEXT("Few") }, { 1, TEXT("Normal") }, { 2, TEXT("Many") } };
		const FSettingRow Single[] = {
			{ "pic_sharp", TEXT("Sharpness"), TEXT("How many dots the world is drawn with."), 0, 3, 1, 1, TEXT(""), { { 0, TEXT("Low") }, { 1, TEXT("Medium") }, { 2, TEXT("High") }, { 3, TEXT("Full") } } },
			{ "pic_far", TEXT("Far away"), TEXT("How far off things keep their details."), 0, 3, 1, 1, TEXT(""), { { 0, TEXT("Near") }, { 1, TEXT("Medium") }, { 2, TEXT("Far") }, { 3, TEXT("Very far") } } },
			{ "pic_plants", TEXT("Plants"), TEXT("Grass, flowers and bushes."), 0, 2, 1, 1, TEXT(""), { { 0, TEXT("Few") }, { 1, TEXT("Some") }, { 2, TEXT("Many") } } },
			{ "pic_shadows", TEXT("Shadows"), TEXT("How far from you the sun throws them."), 0, 2, 1, 1, TEXT(""), { { 0, TEXT("Off") }, { 1, TEXT("Near") }, { 2, TEXT("Far") } } },
			{ "pic_effects", TEXT("Effects"), TEXT("Foam, splashes and dust."), 0, 2, 1, 1, TEXT(""), Much },
			{ "pic_crowd", TEXT("Surfers"), TEXT("How many can be there at once. The others wait on the ship."), 0, 2, 1, 1, TEXT(""), { { 0, TEXT("Fewer") }, { 1, TEXT("Normal") }, { 2, TEXT("More") } } },
			{ "pic_blur", TEXT("Speed lines"), TEXT("The streaks at the edges while you boost."), 0, 2, 1, 2, TEXT(""), { { 0, TEXT("Off") }, { 1, TEXT("A little") }, { 2, TEXT("Full") } } },
			{ "pic_boost", TEXT("Keep details while boosting"), TEXT("Off: a bit simpler during a boost, so it stays smooth."), 0, 1, 1, 0, TEXT(""), OnOff } };
		for (int32 i = 0; i < UE_ARRAY_COUNT(Single); ++i) P.Rows.Insert(Single[i], 2 + i);
#if PHONE_PICTURE
		for (const TPair<FName, int32>& One : FPhonePicture::Preset(1)) for (FSettingRow& R : P.Rows) if (R.Key == One.Key) R.Default = One.Value;
#endif
	}

	if (Fingers::Has()) All[0].Rows.Insert({ "cards", TEXT("Cards in chests"), TEXT("Full cards say everything. Small ones have bigger letters and fewer signs."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Full cards") }, { 1, TEXT("Small cards") } } }, 0);
	if (Fingers::Has())
	{
		// For driving with fingers. It comes last, so the other pages keep their numbers, and on a phone it stands where the keys are on a PC.
		FSettingPage Touch{ TEXT("Touch"), {
			{ "tsize", TEXT("Size of the buttons"), TEXT("How big the round buttons are while driving."), 70, 130, 5, 100, TEXT("%") },
			{ "tsee", TEXT("How solid they are"), TEXT("Less lets you see more of the road through them."), 30, 100, 5, 100, TEXT("%") },
			{ "tstick", TEXT("Steering stick"), TEXT("In one place, or wherever your thumb lands."), 0, 1, 1, 0, TEXT(""), { { 0, TEXT("Stays in one place") }, { 1, TEXT("Appears under your thumb") } } },
			{ "tsteer", TEXT("Steering strength"), TEXT("More: a short way with the thumb already steers all the way."), 60, 160, 10, 100, TEXT("%") },
			{ "tleft", TEXT("Left-handed"), TEXT("Steer with the right thumb. The buttons are on the left then."), 0, 1, 1, 0, TEXT(""), OnOff },
			{ "tbuzz", TEXT("Vibration"), TEXT("A short tap in the hand for buttons, landings, hits and chests."), 0, 1, 1, 1, TEXT(""), OnOff } } };
		// Two that no page shows: the steps new towers start with, left path times ten plus right path, and whether the hint about it was seen.
		Touch.Rows.Add({ "autonew", TEXT(""), TEXT(""), 0, 66, 1, 0, TEXT("") });
		Touch.Rows.Add({ "autoseen", TEXT(""), TEXT(""), 0, 1, 1, 0, TEXT("") });
		for (FSettingPage& One : All) for (FSettingRow& R : One.Rows) if (R.Key == "goalwallet") { R.Label = TEXT("Auto-upgrades are paid with"); R.What = TEXT("Towers that upgrade themselves use their own XP first. May they use yours too?"); R.Options = { { 0, TEXT("Tower's own XP only") }, { 1, TEXT("May use my XP too") } }; }
		// Where each button was dragged to, away from its usual place. Kept like all others, but never shown as a line.
		for (int32 i = 0; i < Fingers::Movable; ++i) for (int32 Axis = 0; Axis < 2; ++Axis) Touch.Rows.Add({ Fingers::PlaceKey(i, Axis), TEXT(""), TEXT(""), -2400, 2400, 1, 0, TEXT("") });
		All.Add(MoveTemp(Touch));
	}
	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) Values.Add(R.Key, R.Default);
	DefaultKeys();

	FSafeFile::EFound Found;
	Raw = File.Load(Found);
	{
		// The screen as it was the very first time. By now the engine remembers the player's choice, and that isn't where "reset" should lead.
		const TSharedPtr<FJsonObject>* First = nullptr;
		if (!Raw->TryGetObjectField(TEXT("firstPicture"), First))
		{
			const TSharedRef<FJsonObject> F = MakeShared<FJsonObject>();
			for (const FName Key : { FName("mode"), FName("res") }) F->SetNumberField(Key.ToString(), Values.FindRef(Key));
			Raw->SetObjectField(TEXT("firstPicture"), F);
		}
		else for (FSettingPage& P : All) for (FSettingRow& R : P.Rows)
		{
			double V = 0.;
			if ((R.Key != "mode" && R.Key != "res") || !(*First)->TryGetNumberField(R.Key.ToString(), V) || !FMath::IsFinite(V)) continue;
			const int32 N = FMath::RoundToInt32(FMath::Clamp(V, 0., 1e9));
			if (R.Options.ContainsByPredicate([N](const auto& O) { return O.Key == N; })) R.Default = Values[R.Key] = N;
		}
	}
	{
		// What the first start picked for this computer is how the game came here. Whoever played before that existed has none of it.
		const TSharedPtr<FJsonObject>* First = nullptr;
		double V = 0.;
		if (Raw->TryGetObjectField(TEXT("firstQuality"), First))
			for (const FName Key : { FName("qual"), FName("rend") }) if ((*First)->TryGetNumberField(Key.ToString(), V) && FMath::IsFinite(V)) { ComesWith(Key, FMath::RoundToInt32(FMath::Clamp(V, 0., 100.))); Values[Key] = Row(Key)->Default; }
	}
	const TSharedPtr<FJsonObject>* Is = nullptr;
	const bool bHasValues = Raw->TryGetObjectField(TEXT("values"), Is);
	bFirstStart = Found == FSafeFile::EFound::Nothing && !bHasValues;
	// On a brand-new install with iOS Reduce Motion on, start in Calm mode as an editable preset.
	// Never override a player who already has a Settings.json.
	if (bFirstStart && Phone::ReduceMotion()) Values["calm"] = 1;
	// A file from before the engine had its own slider. A volume it doesn't have was at 100 then, and not at what a new game starts with today.
	const bool bOldVolumes = bHasValues && !(*Is)->HasField(FName("motorvol").ToString()); // not "engine": Unreal has that name with a capital E, and would write it that way
	if (bOldVolumes) for (const FName Key : { FName("all"), FName("music"), FName("sfx"), FName("voice") }) Values[Key] = 100;
	if (bHasValues)
		for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows)
		{
			double V;
			// Older settings may have written the lower-case spelling. JSON keys are case-sensitive.
			if (R.Key == "Boost")
			{
				if (!(*Is)->TryGetNumberField(TEXT("Boost"), V) && !(*Is)->TryGetNumberField(TEXT("boost"), V)) continue;
			}
			else if (!(*Is)->TryGetNumberField(R.Key.ToString(), V)) continue;
			if (!FMath::IsFinite(V)) continue;
			const int32 N = FMath::RoundToInt32(FMath::Clamp(V, -1e9, 1e9));
			// A resolution this screen doesn't have, or a choice from another version, falls back to the default.
			if (R.IsSlider() ? N >= R.Least && N <= R.Most : R.Options.ContainsByPredicate([N](const auto& O) { return O.Key == N; })) Values[R.Key] = N;
		}
	if (bOldVolumes)
	{
		// Back then the effects' slider turned down the engine and the driver too. Both start where they were, so nothing gets louder for anybody.
		Values["motorvol"] = Values["sfx"];
		Values["voice"] = FMath::RoundToInt32(Values["sfx"] * Values["voice"] / 100.f);
	}
	// Until the stick got its own line, one speed counted for both.
	if (bHasValues && (*Is)->HasField(FName("camspeed").ToString()) && !(*Is)->HasField(FName("camstick").ToString())) Values["camstick"] = Values["camspeed"];
	LoadButtons();
	Raw->TryGetBoolField(TEXT("ownPicture"), bPicture);
	Labels();
}

const TArray<FSettingPage>& FGameSettings::Pages() { return All; }

const FSettingRow* FGameSettings::Row(FName Key)
{
	for (const FSettingPage& P : All) if (const FSettingRow* Found = P.Rows.FindByPredicate([Key](const FSettingRow& R) { return R.Key == Key; })) return Found;
	return nullptr;
}

void FGameSettings::Save()
{
	Raw->SetNumberField(TEXT("version"), 1);
	const TSharedRef<FJsonObject> V = MakeShared<FJsonObject>(), B = MakeShared<FJsonObject>();
	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) V->SetNumberField(R.Key.ToString(), Values[R.Key]);
	// 13.6/13.7 rewrite "buttons" on every save. Leave the additional bindings in a
	// sibling object they preserve. Old builds still need their fixed race buttons free.
	const TSharedRef<FJsonObject> Extra = MakeShared<FJsonObject>();
	for (int32 D = 0; D < Devices; ++D)
	{
		bool bLegacyDefaults = false;
		for (int32 I = 0; I < (int32)EAct::Menu; ++I)
		{
			const FKey K = Keys[I][D];
			if (InRace((EAct)I) && (K == EKeys::E || K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Top ||
				K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_Special_Left)) bLegacyDefaults = true;
		}
		for (int32 I = 0; I < (int32)EAct::Count; ++I)
		{
			const EAct A = (EAct)I;
			const FString Field = FString::Printf(TEXT("%s, %s"), IdOf(A), D == Mouse ? TEXT("mouse") : D == Pad ? TEXT("gamepad") : TEXT("keyboard"));
			const FKey K = Keys[I][D];
			const bool bOld = A <= EAct::Menu && D != Mouse;
			const bool bExtra = !bOld || bLegacyDefaults || (D == Pad && (A == EAct::Left || A == EAct::Right));
			if (bOld) B->SetStringField(Field, (bExtra ? Standard(A,D) : K).ToString());
			if (bExtra) Extra->SetStringField(Field, K.IsValid() ? K.ToString() : FString());
		}
	}
	Raw->SetObjectField(TEXT("shortcuts"), Extra);
	Raw->SetObjectField(TEXT("values"), V);
	Raw->SetObjectField(TEXT("buttons"), B);
	Raw->SetBoolField(TEXT("ownPicture"), FPhoneHeat::On() ? false : bPicture);
	bUnsaved = !File.Save(Raw.ToSharedRef());
}

bool FGameSettings::WasTold(const TCHAR* Hint) const { bool bWas = false; return Raw->TryGetBoolField(FString(TEXT("told")) + Hint, bWas) && bWas; }

void FGameSettings::Tell(const TCHAR* Hint, bool bWas)
{
	if (WasTold(Hint) == bWas) return;
	Raw->SetBoolField(FString(TEXT("told")) + Hint, bWas);
	Save();
}

void FGameSettings::Set(FName Key, int32 To, UWorld* World, bool bKeep)
{
	if (Key == "calm" && bKeep) bFirstStart = false;
	if (Num(Key) == To) return;
	Values.Add(Key, To);
	if (IsPhonePicture(Key)) Values.Add("heat", 3); // one thing by hand, and the picture is the player's own
	if (Key == "dead") ++KeyChanges; // part of how the stick is mapped
	const FSettingPage* Picture = All.FindByPredicate([](const FSettingPage& P) { return FCString::Strcmp(P.Name, TEXT("Picture")) == 0; });
	const bool bScreen = !FPhoneHeat::On() && Picture && Picture->Rows.ContainsByPredicate([Key](const FSettingRow& R) { return R.Key == Key; }) && Key != "bright" && Key != "view" && Key != "ctr" && Key != "pace" && Key != "heat" && !IsPhonePicture(Key);
	if (bScreen) { bPicture = true; ApplyPicture(true, Key == "mode" || Key == "res"); }
	Apply(World);
	if (bKeep) Save();
}

int32 FGameSettings::DisplaySize(int32 Mode, int32 Size) const
{
	if (Mode != 1) return Size;
	const UGameUserSettings* S = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!S) return Size;
	const FIntPoint Desktop = S->GetDesktopResolution();
	const int32 Own = Desktop.X * 10000 + Desktop.Y;
	for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows)
		if (R.Key == "res" && R.Options.ContainsByPredicate([Own](const auto& O) { return O.Key == Own; })) return Own;
	return Size;
}

namespace
{
	EWindowMode::Type PictureMode(int32 Mode)
	{
		return Mode == 0 ? EWindowMode::Fullscreen : Mode == 1 ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed;
	}

	// ApplySettings writes GameUserSettings.ini immediately, even on a first launch
	// with no Settings.json. Ask only the viewport until the player can see it.
	void ShowPicture(int32 Mode, int32 Size)
	{
		if (!GEngine || !FApp::CanEverRender() || FSafeFile::IsTest() || FApp::IsUnattended()) return;
		if (const UGameUserSettings* S = GEngine->GetGameUserSettings())
			UGameUserSettings::RequestResolutionChange(Size / 10000, Size % 10000, PictureMode(Mode), false, S->GetClosestMonitorIndex());
	}
}

void FGameSettings::ReadWindow()
{
	if (!Preview.IsEmpty() || !GEngine || !FApp::CanEverRender() || FApp::IsUnattended() || FSafeFile::IsTest()) return;
	const FIntPoint Size(GSystemResolution.ResX, GSystemResolution.ResY);
	if (Size.X <= 0 || Size.Y <= 0) return;
	const int32 Mode = int32(GSystemResolution.WindowMode);
	const int32 Code = Mode == 1 ? Num("res") : Size.X * 10000 + Size.Y;
	Values.Add("mode", Mode);
	Values.Add("res", Code);
	// A hand-sized window is rarely in the fullscreen list.
	for (FSettingPage& Page : All) for (FSettingRow& R : Page.Rows)
		if (R.Key == "res" && !R.Options.ContainsByPredicate([Code](const auto& O) { return O.Key == Code; }))
			R.Options.Add({ Code, FString::Printf(TEXT("%d × %d"), Size.X, Size.Y) });
}

void FGameSettings::TryPicture(const TMap<FName, int32>& To)
{
	Preview = To;
	ShowPicture(Num("mode"), DisplaySize(Num("mode"), Num("res")));
}

void FGameSettings::FinishPicture(bool bKeep, UWorld* World)
{
	if (Preview.IsEmpty()) return;
	if (bKeep) for (const auto& One : Preview) Values.Add(One.Key, One.Value);
	Preview.Reset();
	if (!bKeep)
	{
		// Unreal also notes windowed resizes on the settings object. Put its fields
		// back before a later save (including shutdown) can pick them up.
		if (GEngine && FApp::CanEverRender() && !FApp::IsUnattended() && !FSafeFile::IsTest())
			if (UGameUserSettings* S = GEngine->GetGameUserSettings())
			{
				S->SetScreenResolution(FIntPoint(Num("res") / 10000, Num("res") % 10000));
				S->SetFullscreenMode(PictureMode(Num("mode")));
				S->ConfirmVideoMode();
			}
		ShowPicture(Num("mode"), DisplaySize(Num("mode"), Num("res")));
		return;
	}
	bPicture = true;
	ApplyPicture();
	Apply(World);
	Save();
}

void FGameSettings::Reset(const TCHAR* Page, UWorld* World)
{
	if (FCString::Strcmp(Page, TEXT("Comfort")) == 0) bFirstStart = false;
	if (FCString::Strcmp(Page, TEXT("Buttons")) == 0) { DefaultKeys(); Labels(); }
	++KeyChanges;
	for (const FSettingPage& P : All)
	{
		if (FCString::Strcmp(P.Name, Page) != 0) continue;
		for (const FSettingRow& R : P.Rows) Values[R.Key] = R.Default;
		if (FCString::Strcmp(Page, TEXT("Picture")) == 0 && !FPhoneHeat::On()) { bPicture = true; ApplyPicture(); }
	}
	Apply(World);
	Save();
}

void FGameSettings::ComesWith(FName Key, int32 To)
{
	for (FSettingPage& P : All) for (FSettingRow& R : P.Rows)
		if (R.Key == Key && (R.IsSlider() ? To >= R.Least && To <= R.Most : R.Options.ContainsByPredicate([To](const auto& O) { return O.Key == To; }))) R.Default = To;
}

void FGameSettings::TakePick(const FFirstStart::FPick& P)
{
	const TSharedRef<FJsonObject> F = MakeShared<FJsonObject>();
	F->SetNumberField(TEXT("qual"), P.Quality);
	F->SetNumberField(TEXT("rend"), P.RenderSize);
	if (FFirstStart::Last)
	{
		// For whoever asks a friend why the game picked this.
		const FFirstStart::FMeasured& M = *FFirstStart::Last;
		F->SetNumberField(TEXT("card"), M.Gpu);
		F->SetNumberField(TEXT("processor"), M.Cpu);
		F->SetNumberField(TEXT("cardMemoryMB"), M.MemoryMB);
		F->SetStringField(TEXT("screen"), FString::Printf(TEXT("%dx%d"), M.Screen.X, M.Screen.Y));
		F->SetBoolField(TEXT("allOfDirectX12"), M.bFull);
	}
	Raw->SetObjectField(TEXT("firstQuality"), F);
	ComesWith("qual", P.Quality);
	ComesWith("rend", P.RenderSize);
	Values.Add("qual", P.Quality);
	Values.Add("rend", P.RenderSize);
	// The player hasn't asked for anything yet, so bPicture stays as it is, and Start applies the quality alone.
	Save();
}

void FGameSettings::FirstQuality()
{
	const TCHAR* const Mark = TEXT("measuring");
	const bool bStuck = Raw->HasField(Mark);
	if ((!FFirstStart::IsNew() && !bStuck) || !FFirstStart::IsAllowed()) return;
	FFirstStart::Done();
	FFirstStart::FPick P = FFirstStart::Careful();
	if (!bStuck)
	{
		// Should measuring stop the game, the next start finds this and picks a careful quality without measuring.
		Raw->SetBoolField(Mark, true);
		Save();
		P = FFirstStart::Pick(FFirstStart::Measure());
	}
	Raw->RemoveField(Mark);
	TakePick(P);
	UE_LOG(LogTemp, Display, TEXT("FirstStart: %s. Card %.0f, processor %.0f, %d MB%s"), *FFirstStart::Words(P), FFirstStart::Last ? FFirstStart::Last->Gpu : 0.f, FFirstStart::Last ? FFirstStart::Last->Cpu : 0.f, FFirstStart::Last ? FFirstStart::Last->MemoryMB : 0, bStuck ? TEXT(", the last start never finished measuring") : TEXT(""));
}

void FGameSettings::Start(UWorld* World)
{
	FirstQuality();
	// A computer that got its quality at the first start gets it again at every start, because Unreal doesn't save Fast. Its screen is only touched once the player changed the picture.
	if (FPhoneHeat::On())
	{
		// Clean up ownPicture=true left by 0.42 when changing "Battery and heat" on the phone.
		if (bPicture)
		{
			bPicture = false;
			if (!FSafeFile::IsTest()) Save();
		}
	}
	else if ((bPicture || Raw->HasField(TEXT("firstQuality"))) && !FSafeFile::IsTest() && (!FApp::IsUnattended() || FFirstStart::IsAllowed()))
	{
		ApplyPicture(bPicture, !bStarted && !FParse::Param(FCommandLine::Get(), TEXT("windowed")));
	}
	// Unreal already opened the requested rescue window. Don't undo it with Settings.json.
	if (!bStarted && FParse::Param(FCommandLine::Get(), TEXT("windowed"))) ReadWindow();
	bStarted = true;
	Apply(World);
	FPhonePicture::Apply(); // this level has plants and things of its own, which never heard of the picture chosen in the last one
}

void FGameSettings::ApplyPicture(bool bScreen, bool bWindow)
{
	UGameUserSettings* S = GEngine ? GEngine->GetGameUserSettings() : nullptr;
	if (!S || !FApp::CanEverRender() || FSafeFile::IsTest()) return; // tests never touch the real screen
	const int32 Mode = Num("mode"), Size = Num("res"), Qual = Num("qual");
	const bool bFast = (Qual == 4);
	if (!bFast) FFastMode::NoteNonFastQuality(Qual);
	// Clear Fast overrides before applying scalability so Low..Ultra are never shadowed by stale Fast CVars.
	FFastMode::SetEnabled(false);
	// F1's "Overall quality preset" holds the quality levels for as long as it's set, above anything the menu can set. The menu is the player's own
	// choice, so the line lets go first: what is applied and saved below is the menu's quality, not the one being tried out.
	for (FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == "Preset" && Sw.Now != 0) FSpeedSwitches::Set(Sw, 0);
	if (bScreen && bWindow)
	{
		S->SetFullscreenMode(PictureMode(Mode));
		S->SetScreenResolution(FIntPoint(Size / 10000, Size % 10000));
		S->ConfirmVideoMode();
	}
	if (bScreen)
	{
		S->SetVSyncEnabled(Num("sync") != 0);
		S->SetFrameRateLimit(Num("fps"));
	}
	S->SetOverallScalabilityLevel(bFast ? 2 : FMath::Clamp(Qual, 0, 3));
	S->SetResolutionScaleValueEx(Num("rend")); // after the quality, which sets it too
	if (bScreen && bWindow) S->ApplySettings(false);
	else { S->ApplyNonResolutionSettings(); S->SaveSettings(); }
	if (bFast) FFastMode::SetEnabled(true);
}

void FGameSettings::Apply(UWorld* World)
{
	if (FPhoneHeat::On())
	{
		FPhoneHeat::Choose(FPhoneHeat::EWant(FMath::Clamp(Num("heat"), 0, 2)), Num("heat") < 3); // the player's own picture starts from the best one, and its lines follow below
		FPhoneHeat::Choose(FPhoneHeat::EPace(FMath::Clamp(Num("pace"), 0, 3)));
	}
#if PHONE_PICTURE
	if (FPhoneHeat::On())
	{
		if (Num("heat") < 3) for (const TPair<FName, int32>& One : FPhonePicture::Preset(Num("heat"))) Values.Add(One.Key, One.Value);
		for (const FSettingPage& P : All) for (const FSettingRow& R : P.Rows) if (IsPhonePicture(R.Key)) FPhonePicture::Set(R.Key, Num(R.Key));
#if !UE_BUILD_SHIPPING
		// For tests and measurements: what -PhoneWant= and -PhonePic= ask for counts more than the saved settings, which stay as they are.
		static const int32 Asked = [] { int32 N = -1; FParse::Value(FCommandLine::Get(), TEXT("PhoneWant="), N); return FMath::Min(N, 2); }();
		if (Asked >= 0) for (const TPair<FName, int32>& One : FPhonePicture::Preset(Asked)) FPhonePicture::Set(One.Key, One.Value);
		static const bool bTest = FCString::Stristr(FCommandLine::Get(), TEXT("MenuTest=picture")) != nullptr;
		if (!bTest) FPhonePicture::FromCommandLine();
#endif
	}
#endif
	if (Fingers::Has()) FLootScreen::bSmallCards = Num("cards") != 0;
	Live.Shake = Num("shake") / 100.f;
	Live.bLevel = Num("level") != 0;
	Live.bCalm = Num("calm") != 0;
	Live.Hud = Num("hud") / 100.f;
	Live.bFewSigns = Num("signs") == 0;
	Live.Danger = Num("danger") == 1 ? Hex(0xFF4FA8) : Num("danger") == 2 ? FLinearColor::White : Sign::Red;
	Live.Speed = Num("speed") / 100.f;
	Live.bCountdown = Num("count") != 0;
	ARoundGame::bGoalsTakeXp = Num("goalwallet") != 0;
	Live.bNonstop = Num("nonstop") != 0;
	Live.Dead = Num("dead") / 100.f;
	Live.Vibration = Num("vib") / 100.f;
	Live.bBoostToggle = Num("boost") != 0;
	Live.bAutoGas = Num("gas") != 0;
	PadChoice = (EPadStyle)Num("sym");
	Live.bSymbols = Style() == EPadStyle::Positions;
	Live.Fov = Num("view") - 90.f;
	Live.bFrames = Num("ctr") != 0;
	Live.Camera = Num("cam");
	Live.LookBack = Num("camback") / 10.f;
	Live.LookSpeed = Num("camspeed") / 100.f;
	Live.StickSpeed = Num("camstick") / 100.f;
	Live.bLookFlipped = Num("camflip") != 0;
	const bool bTest = FSafeFile::IsTest();
	ApplySound(bTest ? nullptr : World);
	if (bTest) return;
	if (GEngine) GEngine->DisplayGamma = 2.2f * Num("bright") / 100.f;
	FApp::SetUnfocusedVolumeMultiplier(Num("bgs") ? 1.f : 0.f);
}

void FGameSettings::ApplySound(UWorld* World) const
{
	Live.Music = Num("music") / 100.f;
	Live.Effects = Num("sfx") / 100.f;
	Live.Engine = Num("motorvol") / 100.f;
	Live.bTalk = Num("talk") != 0;
	Live.Voice = Num("voice") / 100.f;
	if (World) if (FAudioDevice* A = World->GetAudioDeviceRaw()) A->SetTransientPrimaryVolume(Num("all") / 100.f);
}

// ---------------------------------------------------------------- buttons

#include "ButtonBindings.inl"

bool FGameSettings::IsPageKey(const FKey& K)
{
	static const TArray<FKey> All = { EKeys::Tab, EKeys::M, EKeys::Z, EKeys::LeftShift, EKeys::RightShift, EKeys::Gamepad_Special_Left,
		EKeys::Enter, EKeys::SpaceBar, EKeys::Escape, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::W, EKeys::A, EKeys::S, EKeys::D,
		EKeys::LeftMouseButton, EKeys::RightMouseButton, EKeys::MiddleMouseButton, EKeys::MouseScrollUp, EKeys::MouseScrollDown,
		EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero,
		EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive, EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine, EKeys::NumPadZero,
		EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_Special_Right, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_LeftTrigger, EKeys::Gamepad_RightTrigger,
		EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right };
	return All.Contains(K);
}

bool FGameSettings::IsStick(const FKey& K)
{
	return K == EKeys::Gamepad_LeftStick_Up || K == EKeys::Gamepad_LeftStick_Down || K == EKeys::Gamepad_LeftStick_Left || K == EKeys::Gamepad_LeftStick_Right
		|| K == EKeys::Gamepad_RightStick_Up || K == EKeys::Gamepad_RightStick_Down || K == EKeys::Gamepad_RightStick_Left || K == EKeys::Gamepad_RightStick_Right;
}

bool FGameSettings::Reserved(const FKey& K)
{
	return K == EKeys::LeftCommand || K == EKeys::RightCommand || K == EKeys::Escape || K == EKeys::Gamepad_Special_Right
		|| K == EKeys::MouseScrollUp || K == EKeys::MouseScrollDown || K == EKeys::F1 || K == EKeys::F2 || K == EKeys::F3;
}

FString FGameSettings::Label(const FKey& K)
{
	if (!K.IsValid()) return TEXT("-");
	if (K.GetFName() == "ThumbMouseButton2") return TEXT("Side 2");
	static const TMap<FKey, const TCHAR*> Short = {
		{ EKeys::LeftMouseButton, TEXT("Left click") }, { EKeys::RightMouseButton, TEXT("Right click") }, { EKeys::MiddleMouseButton, TEXT("Middle") }, { EKeys::ThumbMouseButton, TEXT("Side 1") },
		{ EKeys::Gamepad_RightX, TEXT("Right stick") },
		{ EKeys::Gamepad_FaceButton_Bottom, TEXT("A") }, { EKeys::Gamepad_FaceButton_Right, TEXT("B") }, { EKeys::Gamepad_FaceButton_Left, TEXT("X") }, { EKeys::Gamepad_FaceButton_Top, TEXT("Y") },
		{ EKeys::Gamepad_LeftShoulder, TEXT("LB") }, { EKeys::Gamepad_RightShoulder, TEXT("RB") }, { EKeys::Gamepad_LeftTrigger, TEXT("LT") }, { EKeys::Gamepad_RightTrigger, TEXT("RT") },
		{ EKeys::Gamepad_LeftX, TEXT("Left stick") }, { EKeys::Gamepad_LeftThumbstick, TEXT("L3") }, { EKeys::Gamepad_RightThumbstick, TEXT("R3") },
		{ EKeys::Gamepad_Special_Left, TEXT("View") }, { EKeys::Gamepad_Special_Right, TEXT("Menu") },
		{ EKeys::Gamepad_DPad_Up, TEXT("D-pad up") }, { EKeys::Gamepad_DPad_Down, TEXT("D-pad down") }, { EKeys::Gamepad_DPad_Left, TEXT("D-pad left") }, { EKeys::Gamepad_DPad_Right, TEXT("D-pad right") },
		{ EKeys::LeftShift, TEXT("Shift") }, { EKeys::RightShift, TEXT("Right shift") }, { EKeys::LeftControl, TEXT("Ctrl") }, { EKeys::RightControl, TEXT("Right ctrl") }, { EKeys::LeftAlt, TEXT("Alt") }, { EKeys::RightAlt, TEXT("Right alt") },
		{ EKeys::Delete, TEXT("Del") }, { EKeys::SpaceBar, TEXT("Space") }, { EKeys::Escape, TEXT("Esc") }, { EKeys::BackSpace, TEXT("Back") }, { EKeys::CapsLock, TEXT("Caps") } };
	if (const TCHAR* const* S = Short.Find(K)) return *S;
	return K.GetDisplayName(false).ToString();
}

void FGameSettings::Labels() { for (int32 a = 0; a < (int32)EAct::Count; ++a) for (int32 p = 0; p < 2; ++p) Shown[a][p] = Label(Keys[a][p]); }
bool FGameSettings::HiddenOnPhone(FName Row)
{
	if (Row == "vib" && FPhoneApp::HasPad()) return false;
	static const TSet<FName> No = { "signs", "hud", "mode", "res", "sync", "bgs", "dead", "vib", "Boost", "gas", "camspeed", "camstick", "sym", "qual", "rend", "fps" };
	return No.Contains(Row) || Row == "autonew" || Row == "autoseen" || Row.ToString().StartsWith(TEXT("tplace"));
}

FKeyName FGameSettings::Hint(EAct A) const { return { *Shown[(int32)A][0], *Shown[(int32)A][1] }; }
