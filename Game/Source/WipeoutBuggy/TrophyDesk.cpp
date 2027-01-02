#include "TrophyDesk.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "HAL/PlatformTime.h"
#include "Kismet/GameplayStatics.h"
#include "Crossing.h"
#include "GiftShow.h"
#include "Passport.h"
#include "Profile.h"
#include "SignKit.h"
#include "Sound/SoundWave.h"
#include "Stores.h"
#include "Widgets/SLeafWidget.h"

using namespace Sign;

/** The small sign in the upper middle. It never takes a key or a click, and the world goes on behind it. */
class STrophySign : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(STrophySign) {}
	SLATE_END_ARGS()
	void Construct(const FArguments&, UTrophyDesk* InDesk) { Desk = InDesk; SetVisibility(EVisibility::HitTestInvisible); SetCanTick(false); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		if (!Desk.IsValid() || Desk->Sign.Age < 0.f) return Layer;
		const UTrophyDesk::FSign& S = Desk->Sign;
		const FVector2f Room(Geo.GetLocalSize());
		const float Fit = FMath::Min(Room.X / 1920.f, 1.f), W = Room.X / FMath::Max(Fit, .01f);
		const FPainter P = FPainter(Out, Geo, Layer, false).Group({ 0, 0 }, { W, Room.Y / FMath::Max(Fit, .01f) }, Fit, 0.f, { 0, 0 });
		const bool bCalm = FGameSettings::Live.bCalm;
		const float In = EaseOut(S.Age / .3f), Gone = FMath::Clamp((UTrophyDesk::SignStays - S.Age) / .3f, 0.f, 1.f), K = In * Gone;
		constexpr float High = 124.f, Face = 92.f;
		const float Words = FMath::Max(Measure(S.Title, Font(EFont::Sign, 36)).X, Measure(S.Head, Font(EFont::ExtraBold, 25)).X);
		const float Fits = FMath::Min(1.f, 640.f / FMath::Max(Words, 1.f)), Wide = Face + 78.f + Words * Fits;
		// It hangs from the upper edge, where a round has its wave and a race its place only in the corners, and it's as small as the other signs, so the road stays free. In calm mode it fades and nothing moves.
		const FVector2f At((W - Wide) * .5f, bCalm ? 64.f : 64.f - (1.f - K) * 220.f);
		const FPainter Q = (bCalm ? P.Faded(K) : P).Group(At, { Wide, High }, Fingers::Used() ? 1.f : .7f, bCalm ? 0.f : FMath::Sin(S.Age * 9.f) * 2.2f * FMath::Max(1.f - S.Age * 1.1f, 0.f), { .5f, -.6f });
		if (!bCalm) for (const float X : { 46.f, Wide - 55.f }) Q.Rope(X, 2.f);
		Q.Plate(EPlate::Mustard, { 0, 0 }, { Wide, High });
		Q.Circle({ 22 + Face * .5f, High * .5f }, Face * .5f + 2.f, Teal, 5.f, Ink);
		Q.Standing(S.Icon, { 22 + Face * .12f, (High - Face * .76f) * .5f }, { Face * .76f, Face * .76f });
		Q.Text(S.Head, { Face + 46, 20 }, EFont::ExtraBold, 25, Ink);
		Q.Text(S.Title, { Face + 46, 49 + (1.f - Fits) * 18.f }, EFont::Sign, 36 * Fits, Ink);
		return Q.Layer + 1;
	}

private:
	TWeakObjectPtr<UTrophyDesk> Desk;
};

TSharedRef<SWidget> MakeTrophySign(UTrophyDesk* Desk) { return SNew(STrophySign, Desk); }

void UTrophyDesk::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UTrophyDesk::Tick));
}

void UTrophyDesk::Deinitialize()
{
	if (Ticker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	Ticker.Reset();
	IGameStore& Store = FStores::Get();
	HandOver(Store);
	FTrophies::Get().Keep(false);
	Super::Deinitialize();
}

void UTrophyDesk::Show(FName Trophy) { FTrophies::Get().News.AddUnique(Trophy); }

void UTrophyDesk::TakeDown()
{
	UWorld* World = HungIn.Get();
	if (UGameViewportClient* View = World ? World->GetGameViewport() : nullptr; View && Board) View->RemoveViewportWidgetContent(Board.ToSharedRef());
	Board.Reset(); HungIn.Reset();
}

void UTrophyDesk::Hang()
{
	// A new level takes everything off the screen that the last one had put there.
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	UGameViewportClient* View = World ? World->GetGameViewport() : nullptr;
	if (!View || HungIn.Get() == World) return;
	TakeDown();
	Board = MakeTrophySign(this);
	View->AddViewportWidgetContent(Board.ToSharedRef(), 12); // over the round and its menus, and under F1
	HungIn = World;
}

bool UTrophyDesk::Tick(float Dt)
{
	IGameStore& Store = FStores::Get();
	Store.Tick(Dt);
	Passport::Watch(GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr, Dt);
	AGiftShow::Watch(GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr);
	FTrophies& All = FTrophies::Get();
	Dt = FMath::Min(Dt, .1f);
	if (Sign.Age >= 0.f && (Sign.Age += Dt) > SignStays) { Sign = FSign(); TakeDown(); }
	if (Sign.Age < 0.f && (All.News.Num() || All.Found || More.Num()))
	{
		FSign Next;
		if (All.News.Num() > 3)
		{
			// Nobody reads five signs in a row.
			Next.Head = TEXT("Achievements"); Next.Title = FString::Printf(TEXT("%d new ones at once"), All.News.Num()); Next.Icon = TEXT("golden-duck");
			All.News.Reset();
		}
		else if (All.News.Num())
		{
			if (const FTrophy* T = FTrophies::Find(All.News[0])) { Next.Head = TEXT("Achievement"); Next.Title = T->Title; Next.Icon = T->Icon; }
			All.News.RemoveAt(0);
		}
		else if (!All.Found) { Next = More[0]; More.RemoveAt(0); }
		else
		{
			Next.Head = TEXT("There are achievements now"); Next.Title = FString::Printf(TEXT("You already have %d"), All.Found); Next.Icon = TEXT("golden-duck");
			All.Found = 0;
		}
		if (bSigns && !Next.Title.IsEmpty())
		{
			Sign = Next; Sign.Age = 0.f;
			Hang();
			if (UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr)
				if (USoundWave* S = LoadObject<USoundWave>(nullptr, TEXT("/Game/Art/Sound/cart_wheel_04.cart_wheel_04"), nullptr, LOAD_NoWarn | LOAD_Quiet)) UGameplayStatics::PlaySound2D(World, S, FGameSettings::Live.Effects);
		}
	}
	if ((Cross += Dt) > 3.f)
	{
		Cross = 0.f;
		// Between games: giving something saves the profile, and nobody wants that in the middle of a fight.
		UProfile* Me = GetGameInstance() ? GetGameInstance()->GetSubsystem<UProfile>() : nullptr;
		if (Me && Passport::Running().IsNone()) Crossing::Settle(*Me);
		const int32 Full = Passport::Count().Gifts();
		if (Pages >= 0 && Full > Pages) Tell(TEXT("A page of your passport is full"), TEXT("A gift is waiting on the title"), TEXT("golden-duck"));
		Pages = Full;
	}
	if ((Look += Dt) > .5f) { Look = 0.f; HandOver(Store); }
	if ((Score += Dt) > ScoreEvery && SendScore(Store)) Score = 0.f;
	All.Hear();
	if ((Keep += Dt) > 30.f) { Keep = 0.f; All.Keep(); }
	return true;
}

bool UTrophyDesk::HandOver(IGameStore& Store)
{
	FTrophies& All = FTrophies::Get();
	// Somebody else's account on this computer must not get what they haven't earned.
	if (!Store.IsReady() || !All.BelongsTo(Store.Player())) return false;
	int32 Many = 0;
	for (const FTrophy& T : FTrophies::All())
	{
		const bool bHere = All.Has(T.Name), bThere = Store.Has(T);
		if (bHere && !bThere) { Store.Give(T); ++Many; }
		else if (bThere && !bHere) All.Take(T.Name);
		else if (!bHere && !T.bHidden)
		{
			// Every twentieth of the way is enough. Hidden ones keep their secret.
			const double Need = All.Need(T), Now = All.Now(T);
			if (Need <= 1. || Now <= 0.) continue;
			const int32 Step = FMath::FloorToInt32(Now / Need * 20.);
			int32& Was = Told.FindOrAdd(T.Name);
			if (Step != Was) { Was = Step; Store.Progress(T, Now, Need); ++Many; }
		}
	}
	if (!Many) return false;
	Store.Flush();
	Handed += Many; HandedAt = FPlatformTime::Seconds();
	return true;
}

bool UTrophyDesk::SendScore(IGameStore& Store)
{
	FTrophies& All = FTrophies::Get();
	if (bOnItsWay || !Store.IsReady() || !All.BelongsTo(Store.Player())) return false;
	const FBoard* B = All.ToSend();
	if (!B) return false;
	const FName Name = B->Name;
	const int32 Value = All.BestScore(Name);
	bOnItsWay = true;
	const bool bWent = Store.Post(Name, Value, B->bTime, [Name, Value](bool bGood) { bOnItsWay = false; if (bGood) FTrophies::Get().WasSent(Name, Value); });
	if (!bWent) bOnItsWay = false;
	return bWent;
}
