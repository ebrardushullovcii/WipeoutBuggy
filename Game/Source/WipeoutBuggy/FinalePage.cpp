// The finale's page of the F1 menu: every step of the giant dam's last act, on its own.
#include "DamFinale.h"
#include "FinalePlan.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace
{
	/** The number of finale.csv that a line shows and changes. */
	void Rule(FTunePage& P, const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits)
	{
		P.Number(Name, Unit, FName(*(TEXT("Finale") + Key.ToString())), Step, Least, Most, Digits, [Key] { return FFinalePlan::Get().Rule(Key); }, [Key](double V) { FFinalePlan::Get().Change(Key, V); }).Starts(FFinalePlan::Get().Plain(Key)).EveryCar();
	}
	int32 Boss = 0, Gulp = 0, Third = 0, Moment = 0, Loss = 0;
	const float Shares[3] = { .6f, .3f, .05f };
	const float Moments[6] = { 0.f, 7.f, 11.5f, 26.f, 34.f, 39.2f };
	const float Losses[3] = { 0.f, 5.f, 8.6f };
}

static FTunePageMaker Page(TEXT("Dam finale"), 42, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Do = [Me](TFunction<void(ADamFinale&)> What) { return [Me, What] { if (ADamFinale* F = ADamFinale::Get(Me->World())) What(*F); else Me->Say(TEXT("This is only on the giant dam")); }; };
	P.Action(TEXT("Right now"), [] {}, [Me] { const ADamFinale* F = ADamFinale::Get(Me->World()); return F ? F->Where() : FString(TEXT("-")); });
	// ---- jump to any step
	P.Choice(TEXT("The lake falls (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("20 to 15 m"), TEXT("15 to 10 m"), TEXT("10 to 5 m") }; }, [] { return Gulp; }, [](int32 I) { Gulp = I; }).OnEnter(Do([](ADamFinale& F) { F.TryFall(Gulp + 1); }));
	P.Action(TEXT("Start the last wave: the king comes"), Do([](ADamFinale& F) { F.TryLastWave(); }));
	P.Choice(TEXT("The king on his road with (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("60% health"), TEXT("30% health"), TEXT("One more hit") }; }, [] { return Third; }, [](int32 I) { Third = I; }).OnEnter(Do([](ADamFinale& F) { F.TryKing(Shares[Third]); }));
	P.Action(TEXT("The lake floods back"), Do([](ADamFinale& F) { F.TryFlood(); }));
	P.Choice(TEXT("An old boss comes back (Enter)"), NAME_None, []
	{
		TArray<FString> Names;
		for (const FFinaleBack& B : FFinalePlan::Get().Bosses) Names.Add(FGameData::Get().Enemy(B.Enemy).DisplayName);
		return Names;
	}, [] { return Boss; }, [](int32 I) { Boss = I; }).OnEnter(Do([](ADamFinale& F) { F.TryBoss(Boss); }));
	P.Choice(TEXT("You win, from (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("The last hit"), TEXT("The golden board"), TEXT("The Plughole"), TEXT("The sunken town"), TEXT("The bursting dam"), TEXT("The postcard") }; }, [] { return Moment; }, [](int32 I) { Moment = I; }).OnEnter(Do([](ADamFinale& F) { F.TryWin(Moments[Moment]); }));
	P.Choice(TEXT("He wins, from (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("The tank bursts"), TEXT("The wave breaks"), TEXT("His postcard") }; }, [] { return Loss; }, [](int32 I) { Loss = I; }).OnEnter(Do([](ADamFinale& F) { F.TryLose(Losses[Loss]); }));
	P.Action(TEXT("Burst the dam"), Do([](ADamFinale& F) { F.TryBurst(); }));
	P.Action(TEXT("Open the Plughole"), Do([](ADamFinale& F) { F.TryPlughole(); }));
	P.Action(TEXT("Take a postcard now, or put it away"), Do([](ADamFinale& F) { F.TryCard(); }));
	P.Action(TEXT("Pause the ending, as when another window comes to the front"), Do([](ADamFinale& F) { F.Hold(); }), [Me] { const ADamFinale* F = ADamFinale::Get(Me->World()); return FString(F && F->Holds() ? TEXT("paused") : TEXT("")); });
	P.Action(TEXT("Leave the unfinished ending under Continue"), Do([](ADamFinale& F) { F.WaitOnTitle(); }),
		[Me] { const ADamFinale* F = ADamFinale::Get(Me->World()); return FString(F && F->CanWaitOnTitle() ? TEXT("ready") : TEXT("during a win")); });
	// ---- what belongs to it
	const auto Turn = [&P](const TCHAR* Name, FName Key, bool FFinaleWishes::* Of) { P.Switch(Name, Key, [Of] { return ADamFinale::Wish.*Of; }, [Of](bool b) { ADamFinale::Wish.*Of = b; }).Starts(1).EveryCar(); };
	Turn(TEXT("The whole finale"), "FinaleOn", &FFinaleWishes::bOn);
	Turn(TEXT("Long endings"), "FinaleLong", &FFinaleWishes::bLongEnd);
	Turn(TEXT("Floods during the last fight"), "FinaleFloods", &FFinaleWishes::bFloods);
	Turn(TEXT("Old bosses come back"), "FinaleBosses", &FFinaleWishes::bOldBosses);
	Turn(TEXT("Rings and passengers"), "FinaleThings", &FFinaleWishes::bThings);
	Turn(TEXT("Toys in the Plughole"), "FinaleToys", &FFinaleWishes::bToys);
	P.Choice(TEXT("Lake and wave stay at"), "FinaleStage", [] { return TArray<FString>{ TEXT("What the wave says"), TEXT("20 m full"), TEXT("15 m"), TEXT("10 m"), TEXT("5 m"), TEXT("Empty") }; }, [] { return ADamFinale::Wish.Stage; }, [](int32 I) { ADamFinale::Wish.Stage = I; }).Starts(0).EveryCar();
	P.Number(TEXT("Height of the king's wave"), TEXT("%"), "FinaleWave", 10, 20, 200, 0, [] { return ADamFinale::Wish.WaveSize * 100.0; }, [](double V) { ADamFinale::Wish.WaveSize = V / 100.0; }).Starts(100).EveryCar();
	P.Number(TEXT("Speed of the last ride"), TEXT("%"), "FinaleRide", 10, 20, 200, 0, [] { return ADamFinale::Wish.RideSpeed * 100.0; }, [](double V) { ADamFinale::Wish.RideSpeed = V / 100.0; }).Starts(100).EveryCar();
	P.Number(TEXT("Passengers from the start"), TEXT(""), "FinaleSeats", 1, 0, 6, 0, [] { return ADamFinale::Wish.Passengers; }, [](double V) { ADamFinale::Wish.Passengers = FMath::RoundToInt(V); }).Starts(0).EveryCar();
	Rule(P, TEXT("The lake falls for"), TEXT("s"), "FallSeconds", 1, 4, 40, 0);
	Rule(P, TEXT("Height of the flood"), TEXT("m"), "FloodHeight", .5, 4, 14, 1);
	Rule(P, TEXT("The flood stays for"), TEXT("s"), "FloodStays", 1, 1, 30, 0);
	Rule(P, TEXT("The board slides to each side"), TEXT("m"), "RideReach", 1, 0, 12, 0);
	Rule(P, TEXT("How fast it slides"), TEXT("m/s"), "RideSlide", 1, 2, 20, 0);
	Rule(P, TEXT("A ring counts from"), TEXT("m"), "RingReach", 1, 2, 20, 0);
	Rule(P, TEXT("A passenger counts from"), TEXT("m"), "LiftReach", 1, 2, 20, 0);
	Rule(P, TEXT("Points for each of them"), TEXT(""), "RidePoints", 1, 0, 100, 0);
	Rule(P, TEXT("Hold to skip the first time"), TEXT("s"), "SkipHold", .1, .1, 3, 1);
	Rule(P, TEXT("Camera behind the board"), TEXT("m"), "RideBack", .5, 4, 25, 1);
	Rule(P, TEXT("Camera above the board"), TEXT("m"), "RideUp", .5, 1, 15, 1);
}, [](UWorld* W) { return ADamFinale::Get(W) != nullptr; });
