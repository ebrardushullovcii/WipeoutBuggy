#include "CarTrick.h"
#include "FlopCrater.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "NewCars.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowTower.h"
#include "TunePanel.h"

namespace
{
	const FName Surf("CrowdSurf"), Flop("BellyFlop"), Wheelie("Wheelie"), Hammer("HammerThrow"), Scoop("DroppedScoop");
	/** What exists in the game so far. The other cars get theirs with their models. */
	bool IsReady(FName Kind) { return Kind == Surf || Kind == Flop || Kind == Wheelie || Kind == Hammer || Kind == Scoop || FNewCarTrick::Knows(Kind); }
	const FDamageFrom ByTrick{ INDEX_NONE, "Trick" };
}

void FCarTrick::Reset(FName InCar)
{
	Car = InCar;
	Kind = NAME_None; bOn = bRising = bAgain = false; Rest = Left = Beat = 0.f;
	ForgetMore();
	New.Reset();
	for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows)
	{
		if (Forced.IsNone() ? R.Name("Car") != Car : R.Name("Trick") != Forced) continue;
		if (!IsReady(R.Name("Trick"))) return;
		Kind = R.Name("Trick"); Every = R.Num("TrickEvery"); Seconds = R.Num("TrickSeconds"); Radius = R.Num("TrickRadius"); HealthShare = R.Num("TrickHealthShare"); BossShare = R.Num("TrickBossShare"); Value = R.Num("TrickValue");
		New = FNewCarTrick::Make(Kind);
		return;
	}
}

const TCHAR* FCarTrick::Title() const { return Kind == Surf ? TEXT("Crowd surf") : Kind == Flop ? TEXT("Belly flop") : Kind == Wheelie ? TEXT("Wheelie") : Kind == Hammer ? TEXT("Hammer throw") : Kind == Scoop ? TEXT("Dropped scoop") : FNewCarTrick::TitleOf(Kind); }
float FCarTrick::Charge() const { return bOn && New ? FMath::Clamp(Left / FMath::Max(New->Whole, .1f), 0.f, 1.f) : bOn && Seconds > 0.f ? Left / (Seconds * LengthScale) : 1.f - FMath::Clamp(Rest / FMath::Max(Every * RestScale, .1f), 0.f, 1.f); }
float FCarTrick::BellyInTable()
{
	for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows) if (R.Name("Trick") == Flop) return R.Num("TrickValue");
	return 0.f;
}
float FCarTrick::SlamsInTable()
{
	for (const FDataRow& R : FGameData::Get().Table("car_extras").Rows) if (R.Name("Trick") == Flop) return R.Num("TrickSlams");
	return 1.f;
}
float FCarTrick::Share(const FSurfer& S) const { return S.MaxHealth * (S.Info->bBoss ? BossShare : HealthShare) * PowerScale; }

bool FCarTrick::Press(ARoundGame& Round)
{
	if (FTow::Press(Round)) return true;
	ABuggyPawn* Buggy = Round.Car();
	if (bOn && Kind == Wheelie) { if (Charge() < .93f) Stop(Round); return true; } // again: down he comes, before he falls over
	if (!Exists() || bOn || !Buggy || !Buggy->IsFree() || Round.IsOver()) return false;
	const FBuggyState& B = Buggy->GetState();
	const bool bAir = B.GroundedWheels == 0;
	// A surfboard needs something under it. The monster truck gets its height from its own springs, unless it is up there already.
	const bool bHigh = bAir && B.AirTime >= .15f;
	if (Rest > 0.f || (Kind == Flop ? !bHigh && HopHigh <= 0.f : bAir) || (Kind == Wheelie && B.ForwardSpeed < WheelieFrom * 100.f) || (New && !New->CanStart(Round))) { ++Refused; Round.Noise2D("TrickNo"); return false; }
	bOn = true; ++Used;
	Left = Kind == Flop ? 3.f : Seconds * LengthScale;
	Beat = 0.f;
	if (New) { New->Since = 0.f; New->Whole = Left = New->Long(Left); }
	if (Kind == Surf)
	{
		Buggy->SetSurfing(true);
		if (!Round.Detail2D("crowdsurf_up", 1.f)) { Round.Noise("BoardThrow", Buggy->GetActorLocation(), 1.2f); Round.Noise2D("TsunamiCheer", .5f); }
	}
	else if (Kind == Wheelie) StartWheelie(Round);
	else if (Kind == Hammer) StartHammerThrow(Round);
	else if (Kind == Scoop) StartDroppedScoop(Round);
	else if (New) New->Start(Round);
	else
	{
		Slams = 0; bAgain = false;
		const FVector From = Buggy->GetActorLocation();
		Big = bHigh ? FMath::Clamp((float(From.Z) - Round.Crowd()->Ground(FVector2f(From.X, From.Y), From.Z) - 128.f - 150.f) / 450.f, 0.f, 1.f) * JumpAdds : 0.f;
		if (bHigh) Slam(Round); else Hop(Round);
	}
	return true;
}

void FCarTrick::Hop(ARoundGame& Round)
{
	ABuggyPawn* Buggy = Round.Car();
	const FVector At = Buggy->GetActorLocation(), V = Buggy->GetState().Velocity, Fwd = Buggy->GetActorForwardVector();
	const FVector2f Me(At.X, At.Y), Nose = FVector2f(Fwd.X, Fwd.Y).GetSafeNormal();
	const float Up = FMath::Sqrt(2.f * 980.f * FMath::Max(HopHigh * (1.f + Big), 1.f) * 100.f), Takes = Up / 980.f, Reach = Radius * 100.f;
	// Towards the most people it hasn't flattened yet, and rather ahead than back: the driver steers by looking somewhere.
	const TArray<FSurfer*> Near = Round.Crowd()->Gather(Me, 2200.f);
	FVector2f Goal = Me + FVector2f(V.X, V.Y) * Takes * .6f;
	float Best = 2.5f;
	for (int32 i = 0, Step = FMath::Max(1, Near.Num() / 16); i < Near.Num(); i += Step)
	{
		if (Near[i]->TrickUse == Used || Near[i]->bDead || FMath::Abs(Near[i]->Pos.Z - At.Z) > 400.) continue;
		// They walk on while the truck is in the air.
		const FVector Then = Round.Arms()->Lead(*Near[i], Takes + .15f);
		const FVector2f To(Then.X, Then.Y);
		float People = 0.f;
		for (const FSurfer* S : Near) if (S->TrickUse != Used && !S->bDead && FVector2f::DistSquared(S->Flat(), Near[i]->Flat()) < Reach * Reach) People += S->Info->bBoss ? 6.f : 1.f;
		const float Good = People * (.7f + .3f * FVector2f::DotProduct((To - Me).GetSafeNormal(), Nose));
		if (Good > Best) { Best = Good; Goal = To; }
	}
	const FVector2f Go = ((Goal - Me) / Takes).GetClampedToMaxSize(2400.f);
	Buggy->Toss(FVector(Go.X, Go.Y, Up));
	bRising = true; Rising = 0.f; Left = 3.f; Below = 0;
	Round.Fx()->Ring(At - FVector(0, 0, 60), 420.f, FLinearColor(1.f, .72f, .35f), .3f);
	Round.Noise("CastleBoing", At, 1.1f, .7f);
}

void FCarTrick::Slam(ARoundGame& Round)
{
	ABuggyPawn* Buggy = Round.Car();
	const FVector V = Buggy->GetState().Velocity;
	bRising = false; Left = 3.f; Below = 0;
	// Down, now. A little of the way forward stays.
	Buggy->Toss(FVector(V.X * .55, V.Y * .55, -3400.));
	if (!Round.Detail2D("flop_falls", 1.f)) Round.Noise("WhaleFall", Buggy->GetActorLocation(), .8f, 1.5f);
}

void FCarTrick::Stop(ARoundGame& Round)
{
	bOn = bRising = bAgain = false;
	Rest = Every * RestScale;
	// These look at Left: nothing left means it ran its full time.
	if (Kind == Wheelie) StopWheelie(Round);
	else if (Kind == Hammer) StopHammerThrow(Round);
	else if (Kind == Scoop) StopDroppedScoop(Round);
	else if (New) New->Stop(Round, Left > 0.f);
	Left = 0.f;
	if (Kind == Surf && Round.Car()) { Round.Car()->SetSurfing(false); if (!Round.Detail2D("crowdsurf_down", 1.f)) Round.Noise("BoardCatch", Round.Car()->GetActorLocation(), 1.2f); }
}

void FCarTrick::Advance(ARoundGame& Round, float Dt)
{
	if (Kind == Flop) { if (!Crater) Crater = MakeShared<FFlopCrater>(); Crater->Ask(Round); }
	if (Crater) Crater->Advance(Round, Dt);
	if (!Exists()) return;
	AdvanceLeftovers(Round, Dt);
	if (New)
	{
		// The F1 menu can change these in the middle of it.
		Every = New->Num(TEXT("TrickEvery")); Seconds = New->Num(TEXT("TrickSeconds"));
		New->Always(Round, Dt);
	}
	if (!bOn)
	{
		if (Rest > 0.f && Rest <= Dt) Round.Detail2D("trick_ready", 2.f);
		Rest = FMath::Max(Rest - Dt, 0.f);
		return;
	}
	Left -= Dt;
	ABuggyPawn* Buggy = Round.Car();
	if (Left <= 0.f || !Buggy) { Stop(Round); return; }
	if (Kind == Wheelie) { AdvanceWheelie(Round, Dt); return; }
	if (Kind == Hammer) { AdvanceHammerThrow(Round, Dt); return; }
	if (Kind == Scoop) { AdvanceDroppedScoop(Round, Dt); return; }
	if (New) { New->Since += Dt; New->Advance(Round, Dt); return; }
	if (Kind == Flop)
	{
		Rising += Dt;
		if (bAgain) { bAgain = false; Hop(Round); }
		else if (bRising && Rising > .25f && (Buggy->GetState().Velocity.Z < 120. || Rising > 1.5f)) Slam(Round);
		else if (!bRising)
		{
			const FVector Spot = Buggy->GetActorLocation();
			int32 N = 0;
			for (const FSurfer* S : Round.Crowd()->Gather(FVector2f(Spot.X, Spot.Y), Radius * 100.f)) N += !S->bDead && S->TrickUse != Used && !Round.Crowd()->InAir(*S);
			Below = FMath::Max(Below, N);
		}
		return;
	}
	if (Kind != Surf) return;
	const FVector At = Buggy->GetActorLocation();
	const float Speed = Buggy->GetState().Velocity.Size2D() / 100.f;
	Beat += Dt * Speed;
	if (Beat > 5.f) { Beat = 0.f; Round.Fx()->Foam(At + Buggy->GetActorForwardVector() * 190. - FVector(0, 0, 40), 1.f); }
	// Bosses are too tall to surf over, but the edge of the board still hurts.
	for (FSurfer& S : Round.Crowd()->Surfers)
		if (S.Info->bBoss && !S.bDead && S.TrickUse != Used && FVector2f::Distance(S.Flat(), FVector2f(At.X, At.Y)) < 700.f) { S.TrickUse = Used; Round.Crowd()->Hurt(S, Share(S), ByTrick); }
}

bool FCarTrick::Meets(ARoundGame& Round, FSurfer& S)
{
	if (bOn && New) return New->Meets(Round, S);
	if (!bOn || Kind != Surf || Round.Crowd()->InAir(S)) return false;
	if (S.TrickUse == Used) return true; // each of them carries the car once
	S.TrickUse = Used;
	ACrowd* C = Round.Crowd();
	C->Hurt(S, Share(S), ByTrick);
	Round.Fx()->Foam(S.Pos + FVector(0, 0, 150), .5f);
	if (S.bDead) return true;
	// Arms up! They have to hold it, after all.
	C->Stop(S, 1.1f, false);
	S.StopClip = ESurferClip::DancePoint;
	return true;
}

void FCarTrick::Landed(ARoundGame& Round, const FBuggyLanding& L)
{
	if (New && Round.Car()) New->Landed(Round);
	if (!bOn || Kind != Flop || !Round.Car()) return;
	if (bAgain || (bRising && Rising < .25f)) return; // the wheels are only just leaving the ground
	const FVector At = Round.Car()->GetActorLocation();
	// A real jump comes down harder than a hop. Only the first time: after that they're all hops.
	const float First = Slams == 0 ? Big : 0.f, Reach = Radius * 100.f * (1.f + .4f * First);
	ACrowd* C = Round.Crowd();
	int32 Under = 0;
	for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Reach + 250.f))
	{
		if (C->InAir(*S) || FVector2f::Distance(S->Flat(), FVector2f(At.X, At.Y)) > Reach + (S->Info->bBoss ? 250.f : 0.f)) continue;
		if (S->TrickUse == Used) continue; // a boss, or somebody who came along. Everybody gets it once
		S->TrickUse = Used;
		++Under;
		const FVector2f Out = (S->Flat() - FVector2f(At.X, At.Y)).GetSafeNormal();
		// Everyone smaller than the truck is beaten right under its belly. The rest get the splash.
		const bool bUnder = S->Info->bCrushed && !S->Info->bBoss && PowerScale > 0.f && FVector2f::Distance(S->Flat(), FVector2f(At.X, At.Y)) < Reach * (BellyShare < 0.f ? Value : BellyShare);
		C->Hurt(*S, bUnder ? FMath::Max(S->MaxHealth, Share(*S) * (1.f + First)) : Share(*S) * (1.f + First), ByTrick);
		if (!S->bDead && !S->Info->bBoss) C->KnockDown(*S, FVector(Out.X * 520.f, Out.Y * 520.f, 620.f));
	}
	Round.Fx()->Ring(At - FVector(0, 0, 60), Reach, FLinearColor(1.f, .72f, .35f), .5f);
	Round.Fx()->Splash(At - FVector(0, 0, 60), 2.2f);
	Round.Car()->Shake(.9f);
	if (!Round.Detail("flop_lands", At, .8f)) Round.Noise("WhaleFlop", At, .9f);
	if (!Crater) Crater = MakeShared<FFlopCrater>();
	Crater->Land(Round, At, Round.Car()->GetActorRotation().Yaw, Round.Car()->GetSize() * (1.f + .4f * First));
	if (First > .3f) { Round.Fx()->Ring(At - FVector(0, 0, 60), Reach * 1.25f, FLinearColor(1.f, .8f, .2f), .6f); Round.Noise("CastleBoing", At, 1.2f, .5f); }
	// People are bouncy. Solid ground isn't.
	bRising = false;
	if (++Slams < FMath::RoundToInt(SlamsAtMost < 0.f ? SlamsInTable() : SlamsAtMost) + (Big > .5f ? 1 : 0) && FMath::Max(Under, Below) > 2 && HopHigh > 0.f && !Round.IsOver()) { bAgain = true; Left = 3.f; }
	else Stop(Round);
}

bool FCarTrick::FlopLandsNow() const { return FFlopCrater::bOn && Crater && Crater->HasModel() && bOn && Kind == Flop; }

// ---------------------------------------------------------------- the F1 menu

namespace TrickPage
{
	static ARoundGame* RoundOf(const UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C ? C->GetRound() : nullptr; }
	static const FName Kinds[16] = { NAME_None, "CrowdSurf", "BellyFlop", "Wheelie", "HammerThrow", "DroppedScoop", "FreshCut", "DingDing", "UglyTakeoff", "ParasolBrake", "RedCarpet", "Hairball", "HotPopcorn", "HighNote", "DirtyLaundry", "TeaTime" };

	static FTunePageMaker Page(TEXT("Trick"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto R = [Me] { return RoundOf(Me->World()); };
		P.Choice(TEXT("Trick on the button"), "TrickKind", [] { return TArray<FString>{ TEXT("The car's own"), TEXT("Crowd surfing"), TEXT("Belly flop"), TEXT("Wheelie"), TEXT("Hammer throw"), TEXT("Dropped scoop"), TEXT("Fresh cut"), TEXT("Ding ding"), TEXT("Ugly takeoff"), TEXT("Parasol brake"), TEXT("Red carpet"), TEXT("Hairball"), TEXT("Hot popcorn"), TEXT("High note"), TEXT("Dirty laundry"), TEXT("Tea time") }; }, [] { for (int32 i = 1; i < 16; ++i) if (FCarTrick::Forced == Kinds[i]) return i; return 0; },
			[R](int32 I) { FCarTrick::Forced = Kinds[FMath::Clamp(I, 0, 15)]; if (ARoundGame* G = R()) G->ResetTrick(); });
		P.Number(TEXT("Rest between two tricks"), TEXT("%"), "TrickRest", 10, 0, 300, 0, [] { return FCarTrick::RestScale * 100.0; }, [](double V) { FCarTrick::RestScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("How long tricks last, all but the belly flop"), TEXT("%"), "TrickLength", 10, 20, 500, 0, [] { return FCarTrick::LengthScale * 100.0; }, [](double V) { FCarTrick::LengthScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("How hard tricks hit"), TEXT("%"), "TrickPower", 10, 0, 500, 0, [] { return FCarTrick::PowerScale * 100.0; }, [](double V) { FCarTrick::PowerScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("Belly flop: how much of its circle beats fresh surfers"), TEXT("%"), "FlopBelly", 5, 0, 100, 0, [] { return FCarTrick::BellyShare < 0.f ? FCarTrick::BellyInTable() * 100.0 : FCarTrick::BellyShare * 100.0; }, [](double V) { FCarTrick::BellyShare = FMath::IsNearlyEqual(V / 100.0, (double)FCarTrick::BellyInTable(), .001) ? -1.f : V / 100.0; }).Starts(FCarTrick::BellyInTable() * 100.0);
		P.Number(TEXT("Belly flop: how high it hops from the ground, 0 needs a jump"), TEXT("m"), "FlopHop", 0.5, 0, 15, 1, [] { return double(FCarTrick::HopHigh); }, [](double V) { FCarTrick::HopHigh = V; }).Starts(4);
		P.Number(TEXT("Belly flop: how often it bounces on, with the first time"), TEXT(""), "FlopSlams", 1, 1, 10, 0, [] { return double(FCarTrick::SlamsAtMost < 0.f ? FCarTrick::SlamsInTable() : FCarTrick::SlamsAtMost); }, [](double V) { FCarTrick::SlamsAtMost = FMath::IsNearlyEqual(V, double(FCarTrick::SlamsInTable()), .001) ? -1.f : V; }).Starts(FCarTrick::SlamsInTable());
		P.Number(TEXT("Belly flop: how much more a real jump before it gives"), TEXT("%"), "FlopJump", 10, 0, 300, 0, [] { return FCarTrick::JumpAdds * 100.0; }, [](double V) { FCarTrick::JumpAdds = V / 100.0; }).Starts(100);
		P.Action(TEXT("Ready again, and a crowd ahead"), [R] { if (ARoundGame* G = R()) { G->Trick.MakeReady(); G->DropSurfers(60); } }, [R] { const ARoundGame* G = R(); return G && G->Trick.Exists() ? FString::Printf(TEXT("%s, used %d times"), G->Trick.Title(), G->Trick.Used) : FString(TEXT("This car has none yet")); });
	}, [](UWorld* W) { return RoundOf(W) != nullptr; });
}
