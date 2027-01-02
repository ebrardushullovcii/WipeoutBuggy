// Driving with few signs: what brings each of them, and where they go. The rules are in CalmScreen.h, and how it's meant is in docs/calm-screen.md.
#include "RoundScreens.h"
#include "PhoneSleep.h"
#include "SpeedSwitches.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Fingers.h"
#include "TouchControls.h"
#include "Items.h"
#include "LootField.h"
#include "LootScreen.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TowTower.h"
#include "TowerActor.h"

using namespace Sign;

// The ship's loudspeaker says twelve words, and a flip says two. A call that names its own time, like the critics' verdict, keeps it.
float SRoundScreens::CallStay() const { return FMath::Max(Round->News.TrickStays(), FMath::Min(1.6f + FMath::Max(Round->News.TrickText.Len() + Round->News.TrickWorth.Len() - 20, 0) * CallPerLetter, 5.f)); }
bool SRoundScreens::HasCall() const { return Round->Crowd()->Clock() - Round->News.Trick < CallStay(); }

void SRoundScreens::WatchCar()
{
	using ESign = FCalmScreen;
	const double Clock = Round->Crowd()->Clock();
	Signs.Want(ESign::Health, (Clock >= Round->News.CarHit && Clock - Round->News.CarHit < .3) || Round->CarHealth() < Round->CarMax() * .5f);

	const float Boost = Round->Car()->GetState().Boost;
	Signs.Want(ESign::Boost, Boost < BoostWas - .0001f || (Boost > .99f && BoostWas <= .99f));
	BoostWas = Boost;

	uint32 Arms = 0;
	for (const TArray<FCarried>* List : { &Round->Arms()->Load.Weapons, &Round->Arms()->Load.Effects })
		for (const FCarried& C : *List) Arms = HashCombine(Arms, HashCombine(GetTypeHash(C.Name), C.Level * 2 + C.bEvolved));
	Signs.Watch(ESign::Weapons, Arms);

	const bool bButtons = Round->Wave() >= FCalmScreen::ButtonsFrom;
	const FCarTrick& Trick = Round->Trick;
	Signs.Watch(ESign::Trick, HashCombine(bButtons && Trick.Charge() >= 1.f ? 1u : 0u, uint32(Trick.Refused)));
	bool bTowNow;
	Signs.Want(ESign::Trick, Trick.IsOn() || !FTow::Sign(*Round, bTowNow).IsEmpty());
}

void SRoundScreens::Watch(float Pace)
{
	using ESign = FCalmScreen;
	const int32 CurPhase = int32(Round->GetPhase());
	const bool bResetWatch = (SeenSerial != Round->Serial) || (WatchPhase != CurPhase);
	if (SeenSerial != Round->Serial) { SeenSerial = Round->Serial; Signs.Reset(); ToCrowd.Reset(); BoostWas = Round->Car()->GetState().Boost; WatchSleepAccum = 0.f; }
	WatchPhase = CurPhase;
	float CrowdDt = Dt;
	if (const float ArrowStep = FPhoneSleep::ArrowStep(); ArrowStep > 0.f && !bResetWatch)
	{
		WatchSleepAccum += Dt;
		if (WatchSleepAccum < ArrowStep)
		{
			Signs.Step(Owner.Get(), Dt, !IsModal() && !(Owner->Menu() && Owner->Menu()->IsOpen()));
			return;
		}
		CrowdDt = WatchSleepAccum;
		WatchSleepAccum = 0.f;
	}
	else
	{
		WatchSleepAccum = 0.f;
	}
	const FRoundNews& News = Round->News;
	const double Clock = Round->Crowd()->Clock();
	const int32 InWave = Round->Wave();
	// Within the last seconds. A moment from a loaded round can still lie ahead of the crowd's clock, and that isn't news.
	const auto IsNews = [Clock](double At, double Seconds) { return Clock >= At && Clock - At < Seconds; };
	const bool bFights = Round->GetPhase() == ERoundPhase::Fighting, bWaits = Round->GetPhase() == ERoundPhase::Ready, bStands = Pace < 2.f && StoodFor > 2.5f;

	WatchCar();
	Signs.Want(ESign::Tank, IsNews(News.TankHit, .3) || Round->TankLook() >= 2);
	// When it starts, and the last few
	Signs.Want(ESign::Wave, bWaits || (bFights && (IsNews(News.WaveStarted, 1.) || Round->SurfersLeft() <= FMath::Max(5, Round->SurfersInWave() / 10))));

	// The build key and the XP belong together: when something new can be had, and in the rest between two waves.
	uint32 CanBuild = Round->HasAffordable();
	for (const ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::IsMerged(*T)) CanBuild += (T->IsReady() ? 0x100 : 0) + (T->IsBroken() ? 0x10000 : 0);
	Signs.Watch(ESign::Build, CanBuild);
	Signs.Want(ESign::Build, bWaits);
	Signs.Watch(ESign::Xp, CanBuild);
	Signs.Want(ESign::Xp, bWaits || bStands);

	// The two throws and the trick only come from the second wave on, unless somebody uses them before.
	const bool bButtons = InWave >= FCalmScreen::ButtonsFrom;
	if (const AItemThrower* T = Round->Items())
	{
		uint32 Ready = 0;
		for (int32 i = 0; i < AItemThrower::Slots; ++i) Ready = Ready * 100 + T->Left(i) + 1 + 10 * AItemThrower::StepOf(i);
		Signs.Watch(ESign::Throws, HashCombine(bButtons ? Ready : 0u, uint32(T->Refused)));
		Signs.Want(ESign::Throws, T->IsHeld() || T->IsTelling(0) || T->IsTelling(1));
	}

	// The map: a wave from several sides, a new road, a chest, and Dustin
	if (InWave >= FCalmScreen::MapFrom)
	{
		bool bChest = false;
		for (const FChest& C : Round->Loot()->Chests()) bChest |= !C.bLeaving && IsNews(C.Born, 1.);
		Signs.Want(ESign::Map, bChest || (bFights && IsNews(News.WaveStarted, 1.)));
		const ASurprises* Guests = ASurprises::Of(Round);
		Signs.Watch(ESign::Map, Round->RoadsOpen() * 2 + (Guests && Guests->Dustin.IsWaiting()));
	}
	ToCrowd.Step(*Round, Round->Car()->GetActorLocation(), CrowdDt);
	Signs.Step(Owner.Get(), Dt, !IsModal() && !(Owner->Menu() && Owner->Menu()->IsOpen()));
}

void SRoundScreens::InCorner(const FPainter& P, FVector2f Corner, float Down, float Alpha, TFunctionRef<void(const FPainter&)> Paint, float By) const
{
	if (Alpha < .01f) return;
	// A phone's island and round corners push the signs in, and it's nothing on any other screen.
	const FMargin Safe = Fingers::Safe();
	const float Unit = 1.f / FMath::Max((Owner.IsValid() ? Owner->ViewScale() : 1.f) * HudScale, .01f);
	const FVector2f In((Corner.X == 0.f ? Safe.Left : Corner.X == 1.f ? -Safe.Right * .65f : 0.f) * Unit, (Corner.Y == 1.f ? -Safe.Bottom * .5f : 0.f) * Unit);
	FPainter Q = P.Group(FVector2f(0.f, Down * By) + In, { W, H }, By, 0.f, Corner).Faded(Alpha);
	Q.Thin = P.Thin * By;
	const FVector2f Before = SignsNow;
	SignsNow = FVector2f(0.f, 0.f);
	const int32 First = SignsCover.Num();
	Paint(Q);
	const FVector2f Pin(Corner.X * W, Corner.Y * H), Moved = FVector2f(0.f, Down * By) + In;
	for (int32 i = First; i < SignsCover.Num(); ++i) SignsCover[i] = FBox2f(Pin + (SignsCover[i].Min - Pin) * By + Moved, Pin + (SignsCover[i].Max - Pin) * By + Moved);
	// What it reaches, in the pixels of the big sheet
	const FVector2f Here(SignsNow.X * By, SignsNow.Y > 0.f ? (Down + SignsNow.Y) * By : 0.f);
	SignsNow = FVector2f(FMath::Max(Before.X, Here.X), FMath::Max(Before.Y, Here.Y));
	P.Layer = Q.Layer;
}

void SRoundScreens::DriveCalm(const FPainter& P)
{
	using ESign = FCalmScreen;
	// With fingers the signs are bigger and stay off the island and the round corners, and the big buttons already show the boost, the trick and the throws.
	const bool bTouch = Fingers::Drive();
	const FMargin Safe = Fingers::Safe();
	const float K = bTouch ? STouchControls::SignSize : FCalmScreen::Size, Unit = 1.f / FMath::Max(Owner->ViewScale() * HudScale, .01f);
	const bool bAll = Signs.IsPeeking(), bLeaks = Round->TankLook() >= 2, bWaits = Round->GetPhase() == ERoundPhase::Ready;
	const auto On = [&](FVector2f Corner, float Down, float Alpha, TFunctionRef<void(const FPainter&)> Paint, float By) { InCorner(P, Corner, Down, Alpha, Paint, By); };
	const FVector2f TopLeft(0.f, 0.f), Top(.5f, 0.f), TopRight(1.f, 0.f), LowLeft(0.f, 1.f), LowRight(1.f, 1.f);

	// Top left: the wave, and what the last one was like. Whatever is missing makes room.
	const float WaveIn = Signs.Room(ESign::Wave);
	if (!FSpeedLab::bHideHudWave) On(TopLeft, 0.f, Signs.Shown(ESign::Wave), [this](const FPainter& Q) { WaveLine(Q); }, K);
	if (!FSpeedLab::bHideHudChests) Notes(P, (28.f + 76.f * WaveIn) * K);
	if (bHelp && !Fingers::Used() && !FSpeedLab::bHideHudChests) On(TopLeft, 76.f * WaveIn - 168.f, FMath::Clamp(HelpFade * 4.f, 0.f, 1.f), [this](const FPainter& Q) { Help(Q); }, FMath::Min(K * 1.2f, 1.f));

	// Top middle, one under the other: the tank, the boss, and the next wave
	const float TankIn = Signs.Room(ESign::Tank);
	float Below = (bLeaks ? 222.f : 140.f) * TankIn;
	if (!FSpeedLab::bHideHudBoss) On(Top, Below + 34.f - (bLeaks ? 250.f : 178.f), 1.f, [this](const FPainter& Q) { BossBar(Q); }, K);
	if (Round->Crowd()->Boss()) Below += 122.f;
	if (!FSpeedLab::bHideHudChests)
	{
		if (bWaits) On(Top, Below + 20.f - (SignSize >= .5f ? 172.f : bLeaks ? 232.f : 160.f), 1.f, [this](const FPainter& Q) { Banner(Q); }, K);
		else { const float Small = K * .8f; On(Top, (Below + 20.f) * K / Small - 186.f, 1.f, [this](const FPainter& Q) { Banner(Q); }, Small); } // it drops down behind the tank's bar
	}
	if (!FSpeedLab::bHideHudTank) On(Top, 0.f, Signs.Shown(ESign::Tank), [this](const FPainter& Q) { TankBar(Q); }, K);

	// Top right: the map
	const float MapIn = Signs.Room(ESign::Map);
	const float UnderRow = bTouch ? 118.f * STouchControls::ButtonSize / K : 0.f; // the small buttons are above it
	if (!FSpeedLab::bHideHudMinimap) On(TopRight, UnderRow, Signs.Shown(ESign::Map), [this](const FPainter& Q) { Minimap(Q); }, K);
	if (Round->IsEndless() && !FSpeedLab::bHideHudEndless && (bWaits || bAll))
		On(TopRight, UnderRow + 308.f * (MapIn - 1.f), 1.f, [this](const FPainter& Q) { Record(Q); }, K);

	// Full size: it's small already, and at the size of the others its words were too small to read while driving.
	On({ 0.f, .5f }, 0.f, 1.f, [this](const FPainter& Q) { CurseNote(Q); }, 1.f);

	// Bottom left: the car
	const float BoostIn = Signs.Room(ESign::Boost), BuildIn = Signs.Room(ESign::Build);
	if (!FSpeedLab::bHideHudCar) On(LowLeft, 0.f, Signs.Shown(ESign::Health), [this](const FPainter& Q) { LifeRing(Q); }, K);
	if (!FSpeedLab::bHideHudBoost)
	{
		if (!bTouch) On(LowLeft, 0.f, Signs.Shown(ESign::Boost), [this](const FPainter& Q) { BoostBoard(Q); }, K);
		On(LowLeft, 0.f, Signs.Shown(ESign::Xp), [this, BoostIn](const FPainter& Q) { XpCount(Q, 84.f * (1.f - BoostIn)); }, K);
	}
	if (!FSpeedLab::bHideHudBuild)
	{
		if (!bTouch) On(LowLeft, 0.f, Signs.Shown(ESign::Build), [this](const FPainter& Q) { BuildHint(Q); }, K);
		if (!bTouch) On(LowLeft, 86.f * (1.f - BuildIn), Signs.Shown(ESign::Trick), [this](const FPainter& Q) { TrickButton(Q); }, K);
		if (!FSpeedLab::bNoNumbers) On(LowLeft, 0.f, 1.f, [this](const FPainter& Q) { TrickCall(Q); }, K);
	}

	// Bottom right: the weapons in one row, and the throws above them
	const float ArmsIn = Signs.Room(ESign::Weapons), ThrowsIn = Signs.Room(ESign::Throws), Up = bAll ? 0.f : 178.f - 90.f * ArmsIn;
	if (!FSpeedLab::bHideHudWeapons && !bTouch) On(LowRight, 0.f, Signs.Shown(ESign::Weapons), [this, bAll](const FPainter& Q) { if (bAll) FLootScreen::Slots(Q, *Round, W, H, Now); else WeaponRow(Q); }, K);
	if (!Round->IsOver() && AItemThrower::bInGame && !FSpeedLab::bHideHudItems) 
	{
		if (!bTouch) On(LowRight, ItemsDown(Up), Signs.Shown(ESign::Throws), [this](const FPainter& Q) { ItemSlots(Q); }, K * ItemsBigger);
		// At full size: it's there for two seconds, and nobody has time to look for it.
		On(LowRight, 0.f, 1.f, [this, Up, K](const FPainter& Q) { ItemTally(Q, (ItemsTop - ItemsDown(Up)) * K * ItemsBigger); }, 1.f);
	}
	if (!FSpeedLab::bHideHudChests && !FSpeedLab::bNoNumbers) 
	{
		// A learned trick stands above both, or right on the weapons while the throws are away. Its own place is 366 above the bottom, and higher by whatever Evolved() leaves for the count.
		const float Tally = TallyHigh(), Above = 366.f + Tally - ((ItemsTop - ItemsDown(Up)) * K * ItemsBigger + Tally + 8.f) / K;
		On(LowRight, FMath::Lerp(Up + 142.f + Tally, Above, FMath::Max(ThrowsIn, Tally > 0.f ? 1.f : 0.f)), 1.f, [this](const FPainter& Q) { Evolved(Q); }, K);
	}
	if (!FSpeedLab::bHideHudChests) On({ .5f, 1.f }, 0.f, 1.f, [this](const FPainter& Q) { Fixing(Q); }, K);
	On({ .5f, 1.f }, 0.f, 1.f, [this](const FPainter& Q) { RaceSign(Q); }, K);
	On({ .5f, 1.f }, 0.f, 1.f, [this](const FPainter& Q) { TutorialTip(Q); }, K);
}

/** "6/15", how many are left, and a thin bar. */
void SRoundScreens::WaveLine(const FPainter& P) const
{
	const bool bExtra = Round->IsEndless();
	// Between two waves: which one comes, and in how many seconds.
	const bool bReady = Round->GetPhase() == ERoundPhase::Ready, bCounts = bReady && FNonstop::Runs(*Round);
	int32 Possible = 0;
	const int32 Left = Round->SurfersLeft(&Possible);
	const FString Prefix = Possible ? TEXT("UP TO ") : TEXT("");
	const FString N = FString::FromInt(FMath::Clamp(Round->Wave() + int32(bReady), 1, bExtra ? 9999 : Round->WaveCount())), Of = bExtra ? FString() : FString::Printf(TEXT("/%d"), Round->WaveCount());
	const float Nw = Measure(N, Font(EFont::Sign, 34)).X, Ow = Of.IsEmpty() ? 0.f : Measure(Of, Font(EFont::ExtraBold, 26)).X;
	const float Wide = 22.f + Nw + Ow + 20.f + 46.f + 8.f + Measure(Prefix + Number(FMath::Max(Left, 100)), Font(EFont::Black, 36)).X + 24.f; // the width of three digits, so it doesn't jump
	const FVector2f At(30.f, 28.f);
	P.Plate(bExtra ? EPlate::Teal : EPlate::Navy, At, { Wide, 66.f });
	P.Text(N, At + FVector2f(22.f, 8.f), EFont::Sign, 34, Mustard);
	if (!Of.IsEmpty()) P.Text(Of, At + FVector2f(23.f + Nw, 17.f), EFont::ExtraBold, 26);
	const float X = 22.f + Nw + Ow + 20.f;
	if (bReady)
	{
		const float Mid = At.X + X + (Wide - X - 22.f) * .5f;
		P.Text(bCounts ? FString::Printf(TEXT("in %d s"), FMath::CeilToInt(Round->Nonstop.Left())) : FString(TEXT("next")), { Mid, At.Y + 12.f }, EFont::ExtraBold, 30, Cream, EAlign::Center);
		if (bCounts) P.Fill(At + FVector2f(14.f, 55.f), { (Wide - 28.f) * FMath::Clamp(Round->Nonstop.Share(), 0.f, 1.f), 4.f }, Mustard, 2.f);
		return;
	}
	P.Image(TEXT("enemy-surfer"), At + FVector2f(X, 7.f), { 46.f, 46.f });
	P.Text(Prefix + Number(Left), At + FVector2f(X + 54.f, 7.f), EFont::Black, 36);
	P.Fill(At + FVector2f(14.f, 55.f), { (Wide - 28.f) * FMath::Clamp((float)Left / FMath::Max(Round->SurfersInWave() + Possible, 1), 0.f, 1.f), 4.f }, Mustard, 2.f);
}

/** Only what the car really carries. Levels and effects are on every chest, in the pause menu, and one key away. */
void SRoundScreens::WeaponRow(const FPainter& P) const
{
	const TArray<FCarried>& In = Round->Arms()->Load.Weapons;
	for (int32 i = 0; i < In.Num(); ++i) P.Image(FLootScreen::Icon(In[i].Name), { W - 28.f - 74.f * (In.Num() - i), H - 28.f - 72.f }, { 66.f, 66.f });
}
