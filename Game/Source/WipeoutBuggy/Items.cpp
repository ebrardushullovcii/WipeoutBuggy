#include "Items.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "MapActors.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace
{
	const FName Names[AItemThrower::Slots] = { "Grandpa", "Goat" };
	const FLinearColor Paint[AItemThrower::Slots] = { FLinearColor(1.f, .5f, .04f), FLinearColor(.02f, .55f, .55f) };
	constexpr float LiesFor = 6.f;

	float Rule(FName Name, float Or) { const FDataRow* R = FGameData::Get().Table("rules").Find(Name); return R ? R->Num("Value") : Or; }
	FVector2f RightOf(const FVector2f& D) { return FVector2f(-D.Y, D.X); }
}

AItemThrower::AItemThrower()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

float AItemThrower::InData(int32 Slot, FName Column)
{
	const FDataRow* R = FGameData::Get().Table("items").Find(Names[Slot]);
	return R ? R->Num(Column) : 10.f;
}

void AItemThrower::Setup(ARoundGame* InRound)
{
	Round = InRound;
	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) WaterLevel = It->WaterLevel;
	Flying.SetNum(12);
	Art.Setup(this, TEXT("items.json"));
	Reset();
}

void AItemThrower::Reset()
{
	Cancel();
	for (FThrown& B : Flying) B.bUsed = false;
	Board = EBoard::Folded; Bend = 0.f;
	for (TPair<FName, float>& L : Loops) L.Value = 0.f; // silent instead of gone, or nobody would tell the sound to stop
	Hits.Reset();
	Thrown = 0; Beaten[0] = Beaten[1] = 0;
	for (int32 i = 0; i < Slots; ++i) { Count[i] = PerWave; Wait[i] = 0.f; FilledFor[i] = 100.f; }
}

void AItemThrower::Fill()
{
	for (int32 i = 0; i < Slots; ++i) { if (Count[i] < PerWave) FilledFor[i] = 0.f; Count[i] = PerWave; Wait[i] = 0.f; }
}

float AItemThrower::Charge(int32 Slot) const { return Count[Slot] > 0 ? 1.f : Again >= 0.f ? FMath::Clamp(Wait[Slot] / FMath::Max(Again, .01f), 0.f, 1.f) : 0.f; }

bool AItemThrower::MayThrow() const
{
	return bInGame && Round && Round->Car() && !Round->IsOver() && !Round->IsPaused() && !Round->IsBuilding() && !Round->IsPicking() && Round->CountDown() <= 0.f;
}

FVector2f AItemThrower::CarAt() const { const FVector C = Round->Car()->GetActorLocation(); return FVector2f(C.X, C.Y); }

FVector2f AItemThrower::Ahead() const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const FRotator R = PC && PC->PlayerCameraManager ? PC->PlayerCameraManager->GetCameraRotation() : Round->Car()->GetActorRotation();
	const FVector F = FRotator(0, R.Yaw, 0).Vector();
	return FVector2f(F.X, F.Y);
}

FVector AItemThrower::Hand() const { return Seat().GetLocation(); }
float AItemThrower::ArchTo(const FVector& To) const { return 260.f + .22f * FVector::Dist2D(Hand(), To); }
float AItemThrower::Height(const FVector2f& P, float NearZ) const { return Round->Arms()->Floor(P, NearZ); }

// ---------------------------------------------------------------- buttons

void AItemThrower::Press(int32 Slot, const FKey& Key)
{
	if (IsHeld())
	{
		if (Slot != Held) Cancel(); // the other button means: not now after all
		return;
	}
	if (!MayThrow()) return;
	if (Count[Slot] <= 0) { ++Refused; RefusedSlot = Slot; Round->Noise2D("Denied"); return; }
	Held = Slot; HeldKey = Key; HoldTime = 0.f;
	bAiming = bBlocked = bByHand = false; Anchor = INDEX_NONE; Blend = FVector2f::ZeroVector;
}

void AItemThrower::Release(int32 Slot, const FKey& Key)
{
	if (Held != Slot || HeldKey != Key) return;
	const bool bAimed = bAiming;
	Cancel();
	if (!MayThrow()) return;
	if (bAimed) { Throw(Slot, At, false); return; }
	const FVector F = Round->Car()->GetActorForwardVector().GetSafeNormal2D();
	bool bMoved = false;
	Throw(Slot, Stand(CarAt() - FVector2f(F.X, F.Y) * 420.f, bMoved), true);
}

void AItemThrower::Throw(int32 Slot, const FVector& To, bool bDrop)
{
	int32 Pick = 0;
	for (int32 i = 0; i < Flying.Num(); ++i)
	{
		if (!Flying[i].bUsed) { Pick = i; break; }
		if (Flying[i].Age > Flying[Pick].Age) Pick = i;
	}
	FThrown& B = Flying[Pick];
	B.bUsed = true; B.bDown = false; B.Slot = Slot; B.Age = 0.f; B.StarAge = 10.f;
	B.To = To;
	const float Far = FVector::Dist2D(Hand(), To) / 100.f, Rest = LetGo(bDrop);
	B.Flight = (bDrop ? .4f : Rule("ItemFlightSeconds", .7f) + Far / FMath::Max(Rule("ItemFlightSpeed", 50.f), 1.f)) * FMath::Max(FlightScale, .05f);
	B.Arch = bDrop ? 160.f : ArchTo(To);
	// It stays on the board until the board has swung up.
	B.T = -Rest / B.Flight;
	B.Yaw = ToCamera();
	--Count[Slot]; Wait[Slot] = 0.f;
	++Thrown;
	Round->Noise(bDrop ? "BoardFlick" : "BoardFling", Hand());
}

// ---------------------------------------------------------------- aiming

const FSurfer* AItemThrower::Anchored() const
{
	return Round->Crowd()->Find(Anchor);
}

void AItemThrower::StickTo(int32 Surfer, const FVector2f& Offset) { Anchor = Surfer; Beside = Offset; bWasAhead = false; }

bool AItemThrower::LookForCrowd()
{
	if (!bLooks) return false;
	const FVector2f Car = CarAt(), F = Ahead();
	const float Far = ReachOf(Held) * 100.f, Wide = FMath::Cos(FMath::DegreesToRadians(Rule("ItemAimAngle", 35.f))), Blast = FMath::Clamp(RingOf(Held), 3.f, 8.f) * 100.f;
	TArray<const FSurfer*> List;
	Round->Crowd()->Near(Car, Far, [&](const FSurfer& S) { const FVector2f D = S.Flat() - Car; if (D.Size() > 200.f && (D.GetSafeNormal() | F) >= Wide) List.Add(&S); });
	const FSurfer* Best = nullptr; int32 Most = 0;
	// Asking around 60 of them is plenty, also in a crowd of hundreds.
	const int32 Step = FMath::Max(List.Num() / 60, 1);
	for (int32 i = 0; i < List.Num(); i += Step)
	{
		int32 N = 0;
		Round->Crowd()->Near(List[i]->Flat(), Blast, [&N](const FSurfer&) { ++N; });
		if (N > Most) { Most = N; Best = List[i]; }
	}
	if (!Best) return false;
	// The middle of them, not the one who happened to be asked.
	FVector2f Sum = FVector2f::ZeroVector; int32 N = 0;
	Round->Crowd()->Near(Best->Flat(), 500.f, [&](const FSurfer& S) { Sum += S.Flat(); ++N; });
	StickTo(Best->Id, N ? Sum / N - Best->Flat() : FVector2f::ZeroVector);
	return true;
}

void AItemThrower::Aim(const FVector2f& Nudge, float Dt)
{
	if (!IsHeld()) return;
	if (!MayThrow()) { Cancel(); return; }
	HoldTime += Dt;
	if (!bAiming && HoldTime < Rule("ItemTapSeconds", .2f)) return;
	const FVector2f Car = CarAt(), F = Ahead(), R = RightOf(F);
	const float Far = ReachOf(Held) * 100.f;
	const auto Within = [Far](const FVector2f& D) { return D.Size() > Far ? D.GetSafeNormal() * Far : D; };
	const auto Local = [&](const FVector2f& P) { const FVector2f D = P - Car; return FVector2f(D | R, D | F); };
	const bool bFirst = !bAiming;
	bAiming = true;
	const FVector2f Before = Point;
	bool bJump = false;
	if (bFirst)
	{
		Free = FVector2f(0.f, FMath::Min(1500.f, Far)); Still = LookWait = 0.f;
		LookForCrowd();
		Round->Noise2D("Click", .6f);
	}
	else if (!Nudge.IsNearlyZero())
	{
		if (Anchor != INDEX_NONE) { Free = Local(Point); Anchor = INDEX_NONE; Blend = FVector2f::ZeroVector; }
		Free = Within(Free + Nudge);
		bByHand = true; Still = 0.f;
	}
	else Still += Dt;

	const FSurfer* Who = Anchored();
	if (Anchor != INDEX_NONE)
	{
		const bool bAhead = Who && ((Who->Flat() + Beside - Car) | F) > 0.f;
		bWasAhead |= bAhead;
		if (!Who || (bWasAhead && !bAhead))
		{
			// Gone, or behind the car by now: on to the next crowd, or along with the car.
			bJump = true;
			Anchor = INDEX_NONE;
			const FVector2f D = Local(Point);
			if (!LookForCrowd()) { Free = FVector2f(FMath::Clamp(D.X, -Far * .5f, Far * .5f), FMath::Min(1500.f, Far)); bByHand = false; }
			Who = Anchored();
		}
	}
	else if (!bFirst && Nudge.IsNearlyZero())
	{
		LookWait -= Dt;
		if (LookWait <= 0.f)
		{
			LookWait = .15f;
			if (!bByHand) bJump = LookForCrowd();
			else if (Still > .12f && Stick > 0.f)
			{
				// Moved by hand and let go: it stays right there, but moves along with whoever is close.
				const FSurfer* Close = nullptr; float Least = MAX_flt;
				Round->Crowd()->Near(Point, Stick * 100.f, [&](const FSurfer& S) { if (const float D = FVector2f::DistSquared(S.Flat(), Point); D < Least) { Least = D; Close = &S; } });
				if (Close) StickTo(Close->Id, Point - Close->Flat());
			}
			Who = Anchored();
		}
	}
	const FVector2f Want = Car + Within(Who ? Who->Flat() + Beside - Car : R * Free.X + F * Free.Y);
	// A jump to another crowd is a quick slide. Everything else follows without any delay, or the ring would trail behind a fast car.
	if (bJump) Blend = Before - Want;
	Blend *= FMath::Exp(-14.f * Dt);
	Point = Car + Within(Want + Blend - Car);
	At = Stand(Point, bBlocked);
	if (Round->Crowd()) Round->Crowd()->Near(FVector2f(At.X, At.Y), RingOf(Held) * 100.f, [](FSurfer& S) { S.Flash = FMath::Max(S.Flash, .55f); });
}

FVector AItemThrower::Stand(const FVector2f& Want, bool& bMoved) const
{
	// Step by step from the car, so a hill on the way is climbed and not looked at from inside.
	const FVector2f Car = CarAt();
	const auto Climb = [&](const FVector2f& P)
	{
		float Z = Round->Car()->GetActorLocation().Z;
		const int32 Steps = FMath::Max(FMath::CeilToInt(FVector2f::Distance(Car, P) / 400.f), 1);
		for (int32 i = 1; i <= Steps; ++i) Z = Height(FMath::Lerp(Car, P, (float)i / Steps), Z);
		return Z;
	};
	const float Dry = WaterLevel - 15.f;
	float Z = Climb(Want);
	bMoved = Z < Dry;
	if (!bMoved) return FVector(Want.X, Want.Y, Z);
	for (float Out = 200.f; Out <= 3000.f; Out += 200.f)
	{
		FVector Best = FVector::ZeroVector; float Least = MAX_flt;
		for (int32 k = 0; k < 16; ++k)
		{
			const float A = k * PI / 8.f;
			const FVector2f P = Want + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Out;
			Z = Climb(P);
			if (const float D = FVector2f::Distance(P, Car); Z >= Dry && D < Least) { Least = D; Best = FVector(P.X, P.Y, Z); }
		}
		if (Least < MAX_flt) return Best;
	}
	const FVector C = Round->Car()->GetActorLocation();
	return FVector(C.X, C.Y, Height(Car, C.Z));
}

// ---------------------------------------------------------------- in the air

void AItemThrower::Advance(float Dt)
{
	if (Round->Car()) MoveBoard(Dt);
	for (int32 i = 0; i < Slots; ++i)
	{
		FilledFor[i] += Dt;
		if (Count[i] >= PerWave || Again < 0.f) continue;
		Wait[i] += Dt;
		if (Wait[i] >= Again) { ++Count[i]; Wait[i] = 0.f; FilledFor[i] = 0.f; }
	}
	for (FHit& H : Hits) H.Age += Dt;
	Hits.RemoveAll([](const FHit& H) { return H.Age > 1.6f; });
	for (FThrown& B : Flying)
	{
		if (!B.bUsed) continue;
		B.Age += Dt; B.StarAge += Dt;
		if (B.bDown && B.Act != EAct2::Dummy) { if (B.Slot) GoatRuns(B, Dt); else Grandpa(B, Dt); continue; }
		if (B.bDown)
		{
			const float Left = LiesFor - B.Age;
			if (Left <= 0.f) B.bUsed = false; else Show(B, B.Slot ? "Goat_Mad" : "Grandpa_Sleep", B.Age, FMath::Min(1.f, Left * 5.f));
			continue;
		}
		const bool bOnBoard = B.T < 0.f;
		B.T += Dt / B.Flight;
		if (B.T < 0.f || bOnBoard)
		{
			// Draw puts it on the board as long as it sits there.
			const FTransform On = Seat();
			B.From = B.At = On.GetLocation(); B.Turn = On.GetRotation();
			Show(B, B.Slot ? "Goat_Hold" : "Grandpa_Sleep", B.Age, HeldSize);
			if (B.T < 0.f) continue;
			if (bReal && B.Slot) Round->Noise("GoatFlies", B.From);
		}
		if (B.T < 1.f)
		{
			B.At = FMath::Lerp(B.From, B.To, B.T) + FVector(0, 0, B.Arch * 4.f * B.T * (1.f - B.T));
			const float Left = (1.f - B.T) * B.Flight, Size = FMath::Lerp(HeldSize, 1.f, FMath::Min(B.T * 3.f, 1.f));
			// The goat turns so that his feet point down when he arrives.
			if (!B.Slot) Show(B, "Grandpa_Sleep", B.Age, Size);
			else if (Left < InAir) Show(B, "Goat_Land", InAir - Left, Size);
			else Show(B, "Goat_Fly", 20.f * Seconds("Goat_Fly") - (Left - InAir), Size);
			continue;
		}
		B.bDown = true; B.T = 1.f; B.Age = 0.f; B.At = B.To;
		int32 People = 0;
		Round->Crowd()->Near(FVector2f(B.To.X, B.To.Y), RingOf(B.Slot) * 100.f, [&People](FSurfer& S) { ++People; if (bShowHits) S.Flash = 1.f; });
		Hits.Add({ B.To, People, 0.f, B.Slot });
		Round->Fx()->Ring(B.To + FVector(0, 0, 20), RingOf(B.Slot) * 100.f, Paint[B.Slot], .45f);
		for (int32 k = 0; k < 8; ++k) Round->Fx()->Puff(B.To + FVector(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-90.f, 90.f), 30.f), 70.f, FLinearColor(.85f, .72f, .5f), .5f, .6f, .05f, FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 90.f));
		Round->Noise("MortarLand", B.To, .7f, B.Slot ? 1.3f : .9f);
		// Faces the camera, so you see who that is.
		B.Yaw = ToCamera();
		Land(B);
	}
}

// ---------------------------------------------------------------- the F1 menu

namespace ItemsPage
{
	static AItemThrower* Items(const UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C && C->GetRound() ? C->GetRound()->Items() : nullptr; }
	static const float Pauses[] = { -1.f, 0.f, 1.f, 3.f, 5.f, 10.f, 20.f, 30.f, 60.f };

	static FTunePageMaker Page(TEXT("Items"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto I = [Me] { return Items(Me->World()); };
		P.Switch(TEXT("Throwing"), "ItemsOn", [] { return AItemThrower::bInGame; }, [](bool b) { AItemThrower::bInGame = b; });
		P.Switch(TEXT("Grandpa and the goat do their thing. Off: they only lie there"), "ItemsReal", [] { return AItemThrower::bReal; }, [](bool b) { AItemThrower::bReal = b; });
		P.Action(TEXT("Fill both up"), [I] { if (AItemThrower* T = I()) T->Fill(); }, [I] { const AItemThrower* T = I(); return T ? FString::Printf(TEXT("%d and %d ready"), T->Left(0), T->Left(1)) : FString(); });
		P.Action(TEXT("40 more hits, for their line at the end of the round"), [Me] { if (const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); C && C->GetRound()) C->GetRound()->News.ItemHits += 40; },
			[Me] { const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; return C && C->GetRound() ? FString::Printf(TEXT("%d so far"), C->GetRound()->News.ItemHits) : FString(); });
		P.Choice(TEXT("Ready again by itself"), "ItemAgain", [] { TArray<FString> O; for (const float S : Pauses) O.Add(S < 0.f ? FString(TEXT("Only with a new wave")) : S == 0.f ? FString(TEXT("Right away")) : FString::Printf(TEXT("After %.0f s"), S)); return O; },
			[] { for (int32 k = 0; k < UE_ARRAY_COUNT(Pauses); ++k) if (AItemThrower::Again == Pauses[k]) return k; return 0; }, [](int32 k) { AItemThrower::Again = Pauses[FMath::Clamp(k, 0, (int32)UE_ARRAY_COUNT(Pauses) - 1)]; });
		P.Number(TEXT("How many per wave"), TEXT(""), "ItemsPerWave", 1, 1, 10, 0, [] { return AItemThrower::PerWave; }, [I](double V) { AItemThrower::PerWave = FMath::RoundToInt(V); if (AItemThrower* T = I()) T->Fill(); }).Starts(1);
		P.Number(TEXT("Longest throw of both"), TEXT("%"), "ItemReach", 25, 25, 300, 0, [] { return AItemThrower::ReachScale * 100.0; }, [](double V) { AItemThrower::ReachScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("Grandpa: longest throw"), TEXT("m"), "ItemReach1", 5, 0, 60, 0, [] { return AItemThrower::ReachOf(0) / AItemThrower::ReachScale; }, [](double V) { AItemThrower::Reach[0] = V; }).Starts(AItemThrower::InData(0, "Reach"));
		P.Number(TEXT("Grandpa: reach of the shout"), TEXT("m"), "ItemRing1", 1, 1, 30, 0, [] { return AItemThrower::RingOf(0); }, [](double V) { AItemThrower::Ring[0] = V; }).Starts(AItemThrower::InData(0, "Ring"));
		P.Number(TEXT("Goat: longest throw"), TEXT("m"), "ItemReach2", 5, 0, 60, 0, [] { return AItemThrower::ReachOf(1) / AItemThrower::ReachScale; }, [](double V) { AItemThrower::Reach[1] = V; }).Starts(AItemThrower::InData(1, "Reach"));
		P.Number(TEXT("Goat: size of the ring"), TEXT("m"), "ItemRing2", 1, 1, 30, 0, [] { return AItemThrower::RingOf(1); }, [](double V) { AItemThrower::Ring[1] = V; }).Starts(AItemThrower::InData(1, "Ring"));
		P.Number(TEXT("Time in the air"), TEXT("%"), "ItemFlight", 25, 25, 300, 0, [] { return AItemThrower::FlightScale * 100.0; }, [](double V) { AItemThrower::FlightScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("The ring looks for crowds"), "ItemLooks", [] { return AItemThrower::bLooks; }, [](bool b) { AItemThrower::bLooks = b; });
		P.Number(TEXT("The ring sticks to crowds from"), TEXT("m"), "ItemStick", 1, 0, 20, 0, [] { return AItemThrower::Stick; }, [](double V) { AItemThrower::Stick = V; }).Starts(6);
		P.Number(TEXT("How fast the stick moves the ring"), TEXT("m/s"), "ItemStickSpeed", 5, 5, 60, 0, [] { return AItemThrower::StickSpeed; }, [](double V) { AItemThrower::StickSpeed = V; }).Starts(25);
		P.Number(TEXT("How fast the mouse moves the ring"), TEXT("%"), "ItemMouse", 20, 20, 400, 0, [] { return AItemThrower::MouseScale * 100.0; }, [](double V) { AItemThrower::MouseScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("Up moves the ring closer"), "ItemFlipped", [] { return AItemThrower::bFlipped; }, [](bool b) { AItemThrower::bFlipped = b; });
		P.Number(TEXT("Speed of time while aiming"), TEXT("%"), "ItemTime", 10, 20, 100, 0, [] { return AItemThrower::AimTime * 100.0; }, [](double V) { AItemThrower::AimTime = V / 100.0; }).Starts(100);
		// The same button as in the settings, so it's kept there.
		P.Switch(TEXT("RB throws. Off: RB drifts, and the D-pad throws"), NAME_None, [] { return FGameSettings::Get().KeyOf(EAct::Item2, true) != EKeys::Gamepad_DPad_Right; }, [](bool b) { FGameSettings::Get().Bind(EAct::Item2, true, b ? EKeys::Gamepad_RightShoulder : EKeys::Gamepad_DPad_Right); }).Starts(1);
		for (int32 i = 0; i < AItemThrower::Slots; ++i)
		{
			P.Number(i ? TEXT("Goat: strength") : TEXT("Grandpa: strength of the shout"), TEXT("%"), i ? FName("ItemPower2") : FName("ItemPower1"), 10, 0, 500, 0, [i] { return AItemThrower::Power[i] * 100.0; }, [i](double V) { AItemThrower::Power[i] = V / 100.0; }).Starts(100);
			P.Number(i ? TEXT("Goat: how far they fly back") : TEXT("Grandpa: how far they fly back"), TEXT("%"), i ? FName("ItemPush2") : FName("ItemPush1"), 10, 0, 300, 0, [i] { return AItemThrower::PushScale[i] * 100.0; }, [i](double V) { AItemThrower::PushScale[i] = V / 100.0; }).Starts(100);
		}
		P.Number(TEXT("Grandpa: shouts after"), TEXT("s"), "GrandpaAfter", 0.5, 0, 5, 1, [] { return AItemThrower::ShoutAfter >= 0.f ? AItemThrower::ShoutAfter : AItemThrower::InData(0, "WorksAfter"); }, [](double V) { AItemThrower::ShoutAfter = V; }).Starts(AItemThrower::InData(0, "WorksAfter"));
		P.Number(TEXT("Grandpa: sleeps on when fewer are near than"), TEXT(""), "GrandpaSleeps", 1, 0, 20, 0, [] { return AItemThrower::SleepsBelow; }, [](double V) { AItemThrower::SleepsBelow = FMath::RoundToInt(V); }).Starts(4);
		P.Number(TEXT("Goat: charges after"), TEXT("s"), "GoatAfter", 0.1, 0, 5, 1, [] { return AItemThrower::GoatAfter >= 0.f ? AItemThrower::GoatAfter : AItemThrower::InData(1, "WorksAfter"); }, [](double V) { AItemThrower::GoatAfter = V; }).Starts(AItemThrower::InData(1, "WorksAfter"));
		P.Number(TEXT("Goat: butts"), TEXT(""), "GoatButts", 5, 1, 100, 0, [] { return AItemThrower::GoatButts; }, [](double V) { AItemThrower::GoatButts = V; }).Starts(15);
		P.Number(TEXT("Goat: stays for"), TEXT("s"), "GoatSeconds", 5, 5, 120, 0, [] { return AItemThrower::GoatSeconds; }, [](double V) { AItemThrower::GoatSeconds = V; }).Starts(30);
		P.Number(TEXT("Goat: speed"), TEXT("m/s"), "GoatSpeed", 1, 4, 30, 0, [] { return AItemThrower::GoatSpeed; }, [](double V) { AItemThrower::GoatSpeed = V; }).Starts(14);
		P.Switch(TEXT("Springboard on the car"), "ItemBoard", [] { return AItemThrower::bBoard; }, [](bool b) { AItemThrower::bBoard = b; });
		P.Number(TEXT("Springboard: how deep it bends"), TEXT("%"), "ItemBend", 10, 0, 100, 0, [] { return AItemThrower::BendMost * 100.0; }, [](double V) { AItemThrower::BendMost = V / 100.0; }).Starts(100);
		P.Number(TEXT("Size on the springboard"), TEXT("%"), "ItemHeldSize", 5, 10, 50, 0, [] { return AItemThrower::HeldSize * 100.0; }, [](double V) { AItemThrower::HeldSize = V / 100.0; }).Starts(25);
		P.Switch(TEXT("Aim with a rope of floats. Off: drawn lines"), "ItemFloats", [] { return AItemThrower::bFloats; }, [](bool b) { AItemThrower::bFloats = b; });
		P.Number(TEXT("Floats: space between them"), TEXT("%"), "ItemFloatGap", 25, 50, 300, 0, [] { return AItemThrower::FloatGap * 100.0; }, [](double V) { AItemThrower::FloatGap = V / 100.0; }).Starts(100);
		P.Number(TEXT("Floats: size"), TEXT("%"), "ItemFloatSize", 10, 50, 200, 0, [] { return AItemThrower::FloatSize * 100.0; }, [](double V) { AItemThrower::FloatSize = V / 100.0; }).Starts(100);
		P.Number(TEXT("Floats: speed"), TEXT("m/s"), "ItemFloatSpeed", 0.5, 0, 5, 1, [] { return AItemThrower::FloatSpeed; }, [](double V) { AItemThrower::FloatSpeed = V; }).Starts(1);
		P.Number(TEXT("Column of light in the ring"), TEXT("m"), "ItemColumn", 1, 0, 12, 0, [] { return AItemThrower::ColumnTall; }, [](double V) { AItemThrower::ColumnTall = V; }).Starts(6);
		P.Switch(TEXT("Always show the red marks"), "ItemRed", [] { return AItemThrower::bAlwaysRed; }, [](bool b) { AItemThrower::bAlwaysRed = b; });
		// Only for looking at them, so it's off again with the next start.
		P.Choice(TEXT("Watch a movement in front of the car"), NAME_None, [] { TArray<FString> O = { TEXT("None") }; for (const TCHAR* C : AItemThrower::Clips()) O.Add(FString(C).Replace(TEXT("_"), TEXT(" "))); return O; }, [] { return AItemThrower::TryClip; }, [](int32 k) { AItemThrower::TryClip = k; });
		P.Switch(TEXT("Show how many were inside when it landed"), "ItemHits", [] { return AItemThrower::bShowHits; }, [](bool b) { AItemThrower::bShowHits = b; });
	}, [](UWorld* W) { return Items(W) != nullptr; });
}
