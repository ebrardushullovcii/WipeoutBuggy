// The Wheel of Misfortune, and everything its twelve fields do to the car. Numbers are in data/wheel_fields.csv.
#include "Finds.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "RoundGame.h"

namespace
{
	constexpr float ShowSeconds = 3.f, ShoveFrom = 1.12f, ShoveTo = 1.55f, FieldAngle = 30.f;
	FQuat Towards(float Yaw) { return FPropArt::Facing(Yaw + 180.f); }
}

void AFinds::ReadFields()
{
	AllFields.Reset();
	for (const FDataRow& R : FGameData::Get().Table("wheel_fields").Rows)
	{
		const int32 i = R.Int("Field");
		if (i < 0 || i > 11) continue;
		if (AllFields.Num() <= i) AllFields.SetNum(i + 1);
		FWheelField& F = AllFields[i];
		F.Name = R.Name("Name"); F.DisplayName = R.Text("DisplayName"); F.bCurse = R.Text("Kind") == TEXT("Curse");
		F.Stat = R.Text("Stat") == TEXT("None") ? FName() : R.Name("Stat"); F.Value = R.Num("Value"); F.Every = R.Num("Every");
	}
}

const TArray<FWheelField>& AFinds::Fields()
{
	if (AllFields.IsEmpty()) ReadFields();
	return AllFields;
}

const FWheelField* AFinds::Active(FName Name) const
{
	for (const int32 i : { Blessing, Curse }) if (AllFields.IsValidIndex(i) && AllFields[i].Name == Name) return &AllFields[i];
	return nullptr;
}

/** A wave that is running doesn't count yet. */
int32 AFinds::WavesDone() const { return Round->GetPhase() == ERoundPhase::Fighting ? Round->Wave() - 1 : Round->Wave(); }

void AFinds::AddUp()
{
	Blessings.Reset();
	for (const int32 i : { Blessing, Curse }) if (AllFields.IsValidIndex(i) && !AllFields[i].Stat.IsNone()) Blessings.FindOrAdd(AllFields[i].Stat) += AllFields[i].Value;
	// Setting an effect to the level it has makes the car add everything up again.
	FLoadout& Load = Round->Arms()->Load;
	Load.Give("Magnet", Load.EffectLevel("Magnet"));
	Round->Arms()->Refresh();
}

int32 AFinds::CurseWaves(int32 Field) const
{
	const bool bMirror = AllFields.IsValidIndex(Field) && AllFields[Field].Name == "MirroredSteering";
	return FMath::Max(FMath::RoundToInt(Num(bMirror ? "WheelMirrorWaves" : "WheelCurseWaves")), 1);
}

FString AFinds::CurseName() const { return AllFields.IsValidIndex(Curse) ? AllFields[Curse].DisplayName : FString(); }
int32 AFinds::CurseLeft() const { return Curse == INDEX_NONE ? 0 : FMath::Max(CurseEnds - WavesDone(), 0); }

FString AFinds::CurseStays() const
{
	const int32 Left = CurseLeft();
	// The wave that's on the road is the last one with it.
	if (Left == 1 && Round->GetPhase() == ERoundPhase::Fighting) return TEXT("until this wave is over");
	return FString::Printf(TEXT("%d more wave%s"), Left, Left == 1 ? TEXT("") : TEXT("s"));
}

void AFinds::Take(int32 Field)
{
	if (!Fields().IsValidIndex(Field)) return;
	const FWheelField& F = AllFields[Field];
	if (F.bCurse) { Curse = Field; CurseEnds = WavesDone() + CurseWaves(Field); }
	else Blessing = Field;
	FieldNext = Now() + 2.; SlipUntil = 0;
	AddUp();
	Shout(F.DisplayName, F.bCurse ? TEXT("A curse: ") + CurseStays() : FString(TEXT("A blessing for this round")));
}

void AFinds::EndWheel()
{
	Blessing = Curse = INDEX_NONE;
	AddUp();
}

void AFinds::StartSpin(bool bSecond)
{
	if (Fields().Num() < 12) return;
	// Even fields bless, odd ones curse. The second time it also stops on a blessing, right before the curse he wants.
	int32 Field = Dice.RandRange(0, 5) * 2;
	if (!bSecond && NextBlessing >= 0) Field = NextBlessing & ~1;
	if (bSecond && NextCurse >= 0) Field = NextCurse & ~1;
	Turn = FMath::Fmod(Turn, 360.f);
	TurnFrom = Turn;
	// Field 0 is on top at the start, and every 30 degrees back bring up the next one.
	const float Want = -FieldAngle * Field, Least = Turn - 360.f * FMath::Max(Num("WheelTurns"), 1.f);
	TurnTo = Want - 360.f * FMath::CeilToFloat((Want - Least) / 360.f);
	bCheatHeard = false;
	if (!bSecond) bWarned = false;
	Set(bSecond ? EWheel::SecondSpin : EWheel::FirstSpin);
}

void AFinds::MoveWheel(float Dt)
{
	const FFindSpot* S = Spot("Wheel");
	if (!S) return;
	const ABuggyPawn* Car = Round->Car();
	const FVector C = Car->GetActorLocation(), Face = S->At + FRotator(0, S->Yaw, 0).Vector() * 1200. + FVector(0, 0, 400);
	const double Far = FVector::Dist2D(C, S->At);
	const float T = Since(WheelSince), Whole = FMath::Max(Num("WheelSpinSeconds"), 0.5f);
	const auto OnTop = [this] { return FMath::RoundToInt(-Turn / FieldAngle) % 12; };
	switch (Wheel)
	{
	case EWheel::Waits:
		if (Far < Num("WheelInviteRadius") * 100.f && Since(Invited) > 5.f) { Invited = Now(); Sound("WheelInvite", Face); }
		// The car only has to stop on the turntable. It may leave while he is still at it.
		if (Far < Num("WheelStop") * 100.f && FMath::Abs(C.Z - S->At.Z) < 350. && Car->GetState().Velocity.Size() < Num("WheelStopSpeed") * 100.f && MayStart(TEXT("Wheel of Misfortune"))) StartSpin(false);
		break;
	case EWheel::FirstSpin:
	case EWheel::SecondSpin:
	{
		const float Was = Turn, A = FMath::Clamp(T / Whole, 0.f, 1.f);
		Turn = FMath::Lerp(TurnFrom, TurnTo, 1.f - FMath::Pow(1.f - A, 3.f));
		Hum("wheel_music_loop", A < 0.9f ? 1.f : 0.f);
		// The finger rattles over a peg between every two fields.
		if (FMath::FloorToInt(Turn / FieldAngle + 0.5f) != FMath::FloorToInt(Was / FieldAngle + 0.5f)) Sound("WheelTick", Face, 1.f, Turn - TurnTo < 90.f ? 0.85f : 1.f);
		if (A < 1.f) break;
		Turn = TurnTo;
		if (Wheel == EWheel::FirstSpin)
		{
			Take(OnTop());
			Sound2D("WheelBlessing");
			Round->Fx()->Confetti(C + FVector(0, 0, 200), 50);
			Set(EWheel::Blesses);
		}
		else { Sound2D("WheelCheat"); Set(EWheel::Cheats); }
		break;
	}
	case EWheel::Blesses:
		// Before he spins again: a curse comes next, and for how long.
		if (T > ShowSeconds * .5f && !bWarned)
		{
			bWarned = true;
			const int32 Waves = CurseWaves(INDEX_NONE), Mirror = FMath::Max(FMath::RoundToInt(Num("WheelMirrorWaves")), 1);
			Shout(TEXT("Now for a curse!"), FString::Printf(TEXT("It lasts %d wave%s"), Waves, Waves == 1 ? TEXT("") : TEXT("s")) + (Mirror < Waves ? FString::Printf(TEXT(", mirrored steering only %d"), Mirror) : FString()));
		}
		if (T > ShowSeconds) StartSpin(true);
		break;
	case EWheel::Cheats:
	{
		// He whistles and looks away while his glove shoves the wheel.
		const float A = FMath::Clamp((T - ShoveFrom) / (ShoveTo - ShoveFrom), 0.f, 1.f);
		Turn = TurnTo - FieldAngle * FMath::SmoothStep(0.f, 1.f, A);
		if (A > 0.5f && !bCheatHeard) { bCheatHeard = true; Sound("WheelTick", Face, 1.f, 0.85f); }
		if (T <= ShowSeconds) break;
		Turn = TurnTo - FieldAngle;
		Take(OnTop());
		Sound2D("WheelCurse");
		Round->Fx()->Burst(C + FVector(0, 0, 150), 30, 1.f, FLinearColor(0.35f, 0.05f, 0.6f), FLinearColor(0.02f, 0.02f, 0.03f), 0.4f);
		Set(EWheel::Curses);
		break;
	}
	case EWheel::Curses:
		if (T > ShowSeconds) Set(EWheel::Done);
		break;
	case EWheel::Done:
		if (bAlways && Far > 2500.) Set(EWheel::Waits);
		break;
	}
}

FString AFinds::WheelText() const
{
	const auto Name = [](int32 i) { return AllFields.IsValidIndex(i) ? AllFields[i].DisplayName : FString(TEXT("nothing")); };
	return Wheel == EWheel::FirstSpin || Wheel == EWheel::SecondSpin ? FString(TEXT("spinning")) : Name(Blessing) + TEXT(" and ") + Name(Curse);
}

void AFinds::MoveFields(float Dt)
{
	if (Curse != INDEX_NONE && WavesDone() >= CurseEnds)
	{
		Shout(TEXT("The curse is over"), AllFields.IsValidIndex(Curse) ? TEXT("No more ") + AllFields[Curse].DisplayName.ToLower() : FString());
		Curse = INDEX_NONE;
		AddUp();
	}
	ABuggyPawn* Car = Round->Car();
	const FBuggyState& State = Car->GetState();
	const FVector C = Car->GetActorLocation();
	const double T = Now();
	const bool bGround = State.GroundedWheels > 0;
	const float Speed = float(State.Velocity.Size2D());
	const bool bFree = Car->IsFree() && !Round->IsOver();

	// ---- blessings
	const FWheelField* Jump = Active("DoubleJump");
	Hands.bJump = Jump != nullptr;
	if (bGround) Hands.bJumped = Hands.bWantsJump = false;
	else if (Jump && Hands.bWantsJump && !Hands.bJumped && State.AirTime > 0.12f && bFree)
	{
		Hands.bJumped = true; Hands.bWantsJump = false;
		// The same height, whether the car is still going up or already falling.
		Kick(FVector(0, 0, FMath::Max(Jump->Value * 100. - State.Velocity.Z, 0.)));
		Round->Fx()->Ring(C - FVector(0, 0, 60), 420.f, FLinearColor(0.6f, 0.95f, 1.f), 0.4f);
		Sound("WheelHop", C);
	}
	if (const FWheelField* F = Active("SelfRepair"); F && !Round->IsOver()) Round->HealCar(F->Value * Dt);
	if (const FWheelField* F = Active("FreeBoost")) Car->AddBoost(F->Value * Dt);

	// ---- curses
	Hands.bMirror = Active("MirroredSteering") != nullptr;
	Hands.Gas = 1.f;
	if (const FWheelField* F = Active("TenTons"))
	{
		Hands.Gas = FMath::Clamp(F->Value, 0.1f, 1.f);
		if (!bGround && bFree) Kick(FVector(0, 0, -F->Every * 100.f * Dt));
	}
	if (const FWheelField* F = Active("SquareWheels"))
	{
		Bumps += Speed * Dt / 100.f;
		if (Bumps > FMath::Max(F->Every, 0.5f)) { Bumps = 0; if (State.GroundedWheels > 2 && bFree) { Kick(FVector(0, 0, F->Value * 100.f)); Car->Shake(0.15f); } }
	}
	if (const FWheelField* F = Active("Hiccups"); F && T >= FieldNext && bGround && bFree)
	{
		FieldNext = T + F->Every * Dice.FRandRange(0.6f, 1.3f);
		Kick(FVector(0, 0, F->Value * 100.f));
		Sound("WheelHop", C);
	}
	Hands.Slip = 0.f;
	if (const FWheelField* F = Active("BananaPeel"))
	{
		if (T >= FieldNext && bGround && Speed > 700.f)
		{
			FieldNext = T + F->Every * Dice.FRandRange(0.6f, 1.3f); SlipUntil = T + F->Value;
			SlipSide = Dice.FRand() < 0.5f ? -1.f : 1.f;
			Sound("WheelSlip", C);
			Round->Fx()->Burst(C - FVector(0, 0, 60), 10, 0.6f, FLinearColor(1.f, 0.8f, 0.05f), FLinearColor(0.9f, 0.6f, 0.02f), 0.2f);
		}
		if (T < SlipUntil) Hands.Slip = SlipSide;
	}
	if (const FWheelField* F = Active("ThievingGulls"); F && T >= FieldNext && Round->GetPhase() == ERoundPhase::Fighting)
	{
		FieldNext = T + F->Every * Dice.FRandRange(0.7f, 1.3f);
		const int32 Loot = FMath::Min(Round->Xp, FMath::RoundToInt(F->Value));
		if (Loot > 0)
		{
			Round->Xp -= Loot; RobbedAt = T;
			Sound("WheelGull", C + FVector(0, 0, 400));
			Shout(TEXT("Thieving gulls"), FString::Printf(TEXT("-%d XP"), Loot));
		}
	}
}

void AFinds::Steer(const ABuggyPawn* Car, FBuggyInput& Now)
{
	const bool bPressed = Now.bDrift && !Hands.bHeldDrift;
	Hands.bHeldDrift = Now.bDrift;
	if (!Car || !Car->IsFree()) return;
	if (bPressed && Hands.bJump && !Car->GetState().GroundedWheels) Hands.bWantsJump = true;
	if (Now.Throttle > 0.f) Now.Throttle *= Hands.Gas;
	if (Hands.bMirror) Now.Steer = -Now.Steer;
	if (Hands.Slip != 0.f) { Now.Steer = Hands.Slip; Now.bDrift = true; }
	// The cart's bent wheel. It never stops pulling, so it has to roll.
	if (Car->Model().Name == "ShoppingCart" && FMath::Abs(Car->GetState().ForwardSpeed) > 200.f) Now.Steer = FMath::Clamp(Now.Steer - Num("CartPull"), -1.f, 1.f);
}

void AFinds::DrawWheel(FPropArt& Art)
{
	const float Robbed = Since(RobbedAt);
	if (Robbed < 1.6f)
	{
		// Down to the car and away again, with the loot.
		const float A = Robbed / 1.6f, High = 260.f + 1500.f * FMath::Square(A * 2.f - 1.f);
		const FVector Way = Round->Car()->GetActorForwardVector().GetSafeNormal2D();
		Put(Art, "Find_Gull", FTransform(FPropArt::Facing(float(Way.Rotation().Yaw)), Round->Car()->GetActorLocation() + Way * (A - 0.5f) * 2600.f + FVector(0, 0, High), FVector(1.8f)), "Fly", Robbed, 9, true);
	}
	const FFindSpot* S = Spot("Wheel");
	if (!S) return;
	const FTransform At(Towards(S->Yaw), S->At - FVector(0, 0, bFitGround ? WheelDrop : 0.));
	const float T = Since(WheelSince), All = float(Now());
	FName Clip = "Idle"; float Time = All; bool bLoop = true;
	if (Wheel == EWheel::FirstSpin || Wheel == EWheel::SecondSpin) { Clip = "Spin"; Time = T; }
	else if (Wheel == EWheel::Blesses) { Clip = "Blessing"; Time = T; bLoop = false; }
	else if (Wheel == EWheel::Cheats) { Clip = "Cheat"; Time = T; bLoop = false; }
	else if (Wheel == EWheel::Curses) { Clip = "Curse"; Time = T; bLoop = false; }
	else if (Wheel == EWheel::Waits && FVector::Dist2D(Round->Car()->GetActorLocation(), S->At) < Num("WheelInviteRadius") * 100.f) Clip = "Invite";
	Put(Art, "Find_Wheel", At, Clip, Time, 4, bLoop);
	// The disc is a piece of its own that turns around its hub, because its angle comes from here and not from a clip.
	const FVector Hub = Art.Spot("Find_Wheel", "Disc", "Idle", 0.f).GetLocation();
	const FQuat Spun(FVector::RightVector, FMath::DegreesToRadians(Turn));
	Put(Art, "Find_Wheel_Disc", FTransform(-Hub) * FTransform(Spun, Hub) * At, NAME_None, 0.f, 5);
	if (Art.Has("Find_Wheel")) return;
	// Until the model is there: a ring where the car has to stop, and twelve lights that turn.
	AFxField* Fx = Round->Fx();
	Fx->Disc(S->At, Num("WheelStop") * 100.f, FLinearColor(0.5f, 0.15f, 1.f), 0.6f);
	const FVector Middle = S->At + FRotator(0, S->Yaw, 0).Vector() * 1200. + FVector(0, 0, 530), Side = FRotator(0, S->Yaw + 90.f, 0).Vector();
	for (int32 i = 0; i < 12; ++i)
	{
		const float A = FMath::DegreesToRadians(FieldAngle * i + Turn);
		const FVector P = Middle + Side * FMath::Sin(A) * 340. + FVector(0, 0, FMath::Cos(A) * 340.);
		Fx->Beam(P - FVector(0, 0, 35), P + FVector(0, 0, 35), 70.f, i % 2 ? FLinearColor(1.f, 0.08f, 0.05f) : FLinearColor(0.1f, 0.9f, 0.2f), i ? 1.f : 3.f);
	}
}
