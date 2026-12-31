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

namespace
{
	const FName StepRows[AItemThrower::Slots][AItemThrower::StepCount] = { { "Grandpa1", "Grandpa2", "Grandpa3" }, { "Goat1", "Goat2", "Goat3" } };
}

int32 AItemThrower::StepAt(int32 Slot, int32 Wave)
{
	if (ForcedStep > 0) return FMath::Min(ForcedStep, StepCount) - 1;
	const FDataTableFile& T = FGameData::Get().Table("item_steps");
	int32 Is = 0;
	for (int32 i = 1; i < StepCount; ++i) if (const FDataRow* R = T.Find(StepRows[Slot][i]); R && Wave >= R->Int("FromWave")) Is = i;
	return Is;
}

float AItemThrower::InStep(int32 Slot, FName Column)
{
	const FDataRow* R = FGameData::Get().Table("item_steps").Find(StepRows[Slot][StepOf(Slot)]);
	return R ? R->Num(Column) : 1.f;
}

void AItemThrower::SeeWave() { WaveSeen = FMath::Max(Round ? Round->Wave() : 1, 1); }

void AItemThrower::Setup(ARoundGame* InRound)
{
	Round = InRound;
	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) WaterLevel = It->WaterLevel;
	Flying.SetNum(24);
	Art.Setup(this, TEXT("items.json"));
	Reset();
}

void AItemThrower::Reset()
{
	Cancel();
	SeeWave();
	LastButt = FVector2f::ZeroVector; Marked.Reset();
	for (int32 i = 0; i < Slots; ++i) { Tally[i] = 0; TallyAge[i] = GrownFor[i] = 100.f; }
	for (FThrown& B : Flying) B.bUsed = false;
	Board = EBoard::Folded; Bend = 0.f;
	for (TPair<FName, float>& L : Loops) L.Value = 0.f; // silent instead of gone, or nobody would tell the sound to stop
	Hits.Reset();
	Thrown = 0; Beaten[0] = Beaten[1] = 0;
	for (int32 i = 0; i < Slots; ++i) { Count[i] = PerWave; Wait[i] = 0.f; FilledFor[i] = 100.f; }
}

void AItemThrower::Fill()
{
	SeeWave();
	for (int32 i = 0; i < Slots; ++i)
	{
		if (Count[i] < PerWave) FilledFor[i] = 0.f;
		Count[i] = PerWave; Wait[i] = 0.f;
		// It grew with this wave: the picture changes and hops, and that's all the fuss there is.
		if (Round->Wave() > 1 && StepAt(i, Round->Wave()) > StepAt(i, Round->Wave() - 1)) { FilledFor[i] = GrownFor[i] = 0.f; Round->Noise2D("Upgrade", .45f); }
	}
}

float AItemThrower::Charge(int32 Slot) const { const float After = AgainOf(Slot); return Count[Slot] > 0 ? 1.f : After >= 0.f ? FMath::Clamp(Wait[Slot] / FMath::Max(After, .01f), 0.f, 1.f) : 0.f; }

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
float AItemThrower::ArchTo(const FVector& To) const
{
	// The board is on the car's right side. Whatever flies back or to the left has to get over the roof first.
	const FVector From = Hand(), Way = (To - From).GetSafeNormal2D(), Nose = Round->Car()->GetActorForwardVector().GetSafeNormal2D(), Right(-Nose.Y, Nose.X, 0);
	return 260.f + .22f * FVector::Dist2D(From, To) + 240.f * FMath::Clamp(float(FMath::Max(-(Way | Nose), -(Way | Right))), 0.f, 1.f);
}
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
	Marked.Reset(); MarkWait = 0.f; bLed = false;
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
	const float Far = FVector::Dist2D(Hand(), To) / 100.f, Arch = bDrop ? 160.f : ArchTo(To), Rest = LetGo(bDrop);
	const int32 Crew = CrewOf(Slot);
	// Grandpa's friends stand beside him and shout with him, so together they are one. Every goat goes a way of its own.
	for (int32 k = 0; k < (Slot ? Crew : 1); ++k)
	{
		int32 Pick = 0;
		for (int32 i = 0; i < Flying.Num(); ++i)
		{
			if (!Flying[i].bUsed) { Pick = i; break; }
			if (Flying[i].Age > Flying[Pick].Age) Pick = i;
		}
		FThrown& B = Flying[Pick];
		B.bUsed = true; B.bDown = false; B.Slot = Slot; B.Age = 0.f; B.StarAge = 10.f; B.Act = EAct2::Dummy;
		B.Crew = Slot ? 1 : Crew; B.bFriend = k > 0; B.Front = -1.f; B.Clip = NAME_None;
		B.To = To;
		if (k)
		{
			const float A = k * 2.f * PI / FMath::Max(Crew - 1, 1);
			bool bMoved = false;
			B.To = Stand(FVector2f(To.X, To.Y) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 330.f, bMoved);
		}
		B.Flight = (bDrop ? .4f : Rule("ItemFlightSeconds", .7f) + Far / FMath::Max(Rule("ItemFlightSpeed", 50.f), 1.f)) * FMath::Max(FlightScale, .05f);
		B.Arch = Arch + 40.f * k;
		// It stays on the board until the board has swung up, and a herd leaves it one after the other.
		B.T = -(Rest + .07f * k) / B.Flight;
		B.Yaw = B.Stands = ToCamera();
	}
	Tally[Slot] = 0;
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
	if (bFreeLook) { AimFree(Nudge, Dt, bFirst); return; }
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
	Settle(Want, bJump, Dt);
}

FVector2f AItemThrower::WalksOn(const FVector2f& P) const
{
	// The goat runs after them by himself, so only Grandpa needs it.
	if (!bLeads || !bFreeLook || Held || !Round->Crowd()) return FVector2f::ZeroVector;
	// The flight, and what Grandpa needs to wake up and shout. People keep walking all that time.
	const float Far = FVector2f::Distance(CarAt(), P) / 100.f;
	const float Until = (Rule("ItemFlightSeconds", .7f) + Far / FMath::Max(Rule("ItemFlightSpeed", 50.f), 1.f)) * FlightScale + (ShoutAfter >= 0.f ? ShoutAfter : InData(0, "WorksAfter"));
	FVector2f Sum = FVector2f::ZeroVector; int32 N = 0;
	// Twelve of them know where they are all going.
	Round->Crowd()->Near(P, 700.f, [&](const FSurfer& S)
	{
		if (N >= 12 || S.bDead || S.Info->bFlies) return;
		const FVector Goes = Round->Arms()->Lead(S, Until);
		Sum += FVector2f(Goes.X, Goes.Y) - S.Flat(); ++N;
	});
	return N ? (Sum / N).GetClampedToMaxSize(1500.f) * LeadShare : FVector2f::ZeroVector;
}

void AItemThrower::Settle(const FVector2f& Goal, bool bJump, float Dt)
{
	const FVector2f Car = CarAt();
	FVector2f Goes = WalksOn(Goal);
	// They may walk right past the car in that time. The ring stays on the side where the player sees them, 3 m away at least.
	const FVector2f Side = (Goal - Car).GetSafeNormal();
	const float Room = FMath::Max(FVector2f::Distance(Goal, Car) - 300.f, 0.f), Back = -(Goes | Side);
	if (Back > Room) Goes *= Room / Back;
	WalkOn += (Goes - WalkOn) * (bLed ? 1.f - FMath::Exp(-6.f * Dt) : 1.f);
	bLed = true;
	const FVector2f Want = Goal + WalkOn;
	// Everything but a jump follows without any delay, or the ring would trail behind a fast car.
	if (bJump) Blend = Point - Want;
	Blend *= FMath::Exp(-14.f * Dt);
	// Kept without the way they still walk, or that would be added again and again.
	FromCar = (Goal + Blend - Car).GetClampedToMaxSize(ReachOf(Held) * 100.f);
	Point = Car + (FromCar + WalkOn).GetClampedToMaxSize(ReachOf(Held) * 100.f);
	At = Stand(Point, bBlocked);
	ACrowd* Crowd = Round->Crowd();
	if (!Crowd) return;
	// In a big crowd a glow on everybody would only be a white field. So it runs outward with the shout in the preview.
	const FVector2f Middle(At.X, At.Y);
	const float Wide = RingOf(Held) * 100.f, Front = Held || !bPreview ? -1.f : PreviewFront() * Wide;
	Crowd->Near(Middle, Wide, [&](FSurfer& S)
	{
		const bool bOn = Held || !bPreview || (Front >= 0.f && FMath::Abs(FVector2f::Distance(S.Flat(), Middle) - Front) < 300.f);
		if (bOn) S.Flash = FMath::Max(S.Flash, .5f);
	});
	if (!Held || !bPreview) { Marked.Reset(); return; }
	// The goats run to somebody, so those get the mark and not only the few in the ring.
	if ((MarkWait -= Dt) <= 0.f)
	{
		MarkWait = .15f; Marked.Reset();
		for (int32 k = 0, N = CrewOf(1); k < N; ++k) if (const FSurfer* S = PickPrey(At, INDEX_NONE, nullptr, Marked)) Marked.Add(S->Id); else break;
	}
	for (const int32 Id : Marked) if (FSurfer* S = Crowd->Find(Id)) S->Flash = FMath::Max(S->Flash, .8f);
}

bool AItemThrower::InPicture(const FVector2f& P) const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APlayerCameraManager* Lens = PC ? PC->PlayerCameraManager : nullptr;
	const FVector From = Lens ? Lens->GetCameraLocation() : Round->Car()->GetActorLocation();
	const FVector2f D = P - FVector2f(From.X, From.Y);
	const float Half = (Lens ? Lens->GetFOVAngle() : 90.f) * .46f;
	return D.IsNearlyZero() || (D.GetSafeNormal() | Ahead()) > FMath::Cos(FMath::DegreesToRadians(FMath::Clamp(Half, 10.f, 85.f)));
}

float AItemThrower::BestDistance(const FVector2f& Way, float Far) const
{
	// Everybody in a narrow lane where the player looks, in steps of 3 m. Three neighbours count together.
	constexpr float Long = 300.f;
	TArray<int32, TInlineAllocator<64>> Many;
	Many.SetNumZeroed(FMath::Clamp(FMath::CeilToInt(Far / Long) + 1, 1, 64));
	const FVector2f Car = CarAt();
	Round->Crowd()->Near(Car, Far, [&](const FSurfer& S)
	{
		const FVector2f D = S.Flat() - Car;
		const float Along = D | Way, Side = FMath::Abs(D | RightOf(Way));
		if (Along > 300.f && Side < 200.f + Along * .2f) ++Many[FMath::Clamp(FMath::FloorToInt(Along / Long), 0, Many.Num() - 1)];
	});
	int32 Best = INDEX_NONE, Most = 0;
	for (int32 i = 0; i < Many.Num(); ++i)
	{
		const int32 N = Many[i] * 2 + (i ? Many[i - 1] : 0) + (i + 1 < Many.Num() ? Many[i + 1] : 0);
		if (N > Most) { Most = N; Best = i; }
	}
	return Best == INDEX_NONE ? -1.f : FMath::Clamp((Best + .5f) * Long, 300.f, Far);
}

void AItemThrower::AimFree(const FVector2f& Nudge, float Dt, bool bFirst)
{
	const FVector2f Car = CarAt(), View = Ahead();
	const float Far = ReachOf(Held) * 100.f, Tilt = Round->Car()->View.Tilted();
	ACrowd* Crowd = Round->Crowd();
	bool bJump = false;
	LookFresh -= Dt; Tilted += Dt;
	const bool bLooking = LookFresh > 0.f && !bFirst;
	// Nobody there, or nobody asked for: straight ahead, and it goes to the next crowd that shows up.
	const auto Seek = [&] { Anchor = INDEX_NONE; if (!LookForCrowd()) { Free = View * FMath::Min(1500.f, Far); bByHand = false; } };
	if (bFirst)
	{
		Still = LookWait = 0.f; Pull = FromCar = FVector2f::ZeroVector; TiltWas = Tilt; Tilted = 100.f; bWasLooking = false;
		Seek();
		Round->Noise2D("Click", .6f);
	}
	else if (!Nudge.IsNearlyZero())
	{
		// A camera that doesn't follow the mouse: it moves the ring over the ground.
		Free = (FromCar + RightOf(View) * Nudge.X + View * Nudge.Y).GetClampedToMaxSize(Far);
		Anchor = INDEX_NONE; Blend = FVector2f::ZeroVector; bByHand = true; Still = 0.f;
	}
	else if (bLooking)
	{
		if (!bWasLooking) { Dist = FromCar.Size(); Pull = FVector2f::ZeroVector; bJump = true; }
		// 30 degrees of looking down bring it all the way in.
		if (const float By = Tilt - TiltWas; FMath::Abs(By) > .01f) { Dist -= By / 30.f * Far; Tilted = 0.f; }
		Dist = FMath::Clamp(Dist, FMath::Min(300.f, Far), Far);
		FVector2f Sum = FVector2f::ZeroVector; int32 N = 0;
		const FVector2f Middle = Car + View * Dist;
		if (bLooks) Crowd->Near(Middle, 900.f, [&](const FSurfer& S) { Sum += S.Flat() - Middle; ++N; });
		if (bLooks && !N && Tilted > .6f) if (const float Best = BestDistance(View, Far); Best > 0.f) Dist = FMath::FInterpTo(Dist, Best, Dt, 9.f);
		const FVector2f To = N ? (Sum / N).GetClampedToMaxSize(Stick * 100.f) : FVector2f::ZeroVector;
		Pull += (To - Pull) * (1.f - FMath::Exp(-8.f * Dt));
		Free = View * Dist + Pull;
		Anchor = INDEX_NONE; bByHand = true; Still = 0.f;
	}
	else Still += Dt;
	TiltWas = Tilt; bWasLooking = bLooking;

	const FSurfer* Who = Anchored();
	// Beaten: it stays right there and takes whoever is beside them.
	if (Anchor != INDEX_NONE && !Who) { Anchor = INDEX_NONE; Free = FromCar; bByHand = true; Still = 1.f; LookWait = 0.f; }
	if (!bFirst && !bLooking && Nudge.IsNearlyZero() && (LookWait -= Dt) <= 0.f)
	{
		LookWait = .15f;
		const FVector2f Is = Who ? Who->Flat() + Beside : Car + Free;
		// Left behind, or the car has turned so far that nobody sees it anymore
		if (FVector2f::Distance(Is, Car) > Far * 1.15f || !InPicture(Is)) { Seek(); bJump = true; }
		else if (!Who && !bByHand) bJump = LookForCrowd();
		else if (!Who && Still > .12f && Stick > 0.f)
		{
			const FSurfer* Close = nullptr; float Least = MAX_flt;
			Crowd->Near(Is, Stick * 100.f, [&](const FSurfer& S) { if (const float D = FVector2f::DistSquared(S.Flat(), Is); D < Least) { Least = D; Close = &S; } });
			if (Close) StickTo(Close->Id, Is - Close->Flat());
		}
	}
	Who = Anchored();
	Settle(Car + (Who ? Who->Flat() + Beside - Car : Free).GetClampedToMaxSize(Far), bJump, Dt);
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
	SeeWave();
	if (Round->Car()) MoveBoard(Dt);
	for (int32 i = 0; i < Slots; ++i)
	{
		FilledFor[i] += Dt; GrownFor[i] += Dt; TallyAge[i] += Dt;
		const float After = AgainOf(i);
		// Between waves nothing gets ready, because the next wave fills everything up anyway.
		if (Count[i] >= PerWave || After < 0.f || Round->GetPhase() != ERoundPhase::Fighting) continue;
		Wait[i] += Dt;
		if (Wait[i] >= After) { ++Count[i]; Wait[i] = 0.f; FilledFor[i] = 0.f; Round->Noise2D("Click", .5f); }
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
			// Only one fits on the board. The others show up as they leave it.
			if (B.bFriend && B.T < 0.f) continue;
			Show(B, B.Slot ? "Goat_Hold" : "Grandpa_Sleep", B.Age, HeldSize);
			if (B.T < 0.f) continue;
			if (bReal && B.Slot && !B.bFriend) Round->Noise("GoatFlies", B.From);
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
		Round->Crowd()->Near(FVector2f(B.To.X, B.To.Y), RingOf(B.Slot) * 100.f, [&People](FSurfer& S) { ++People; S.Flash = FMath::Max(S.Flash, .35f); });
		if (!B.bFriend) Hits.Add({ B.To, People, 0.f, B.Slot });
		if (!B.bFriend) Round->Fx()->Ring(B.To + FVector(0, 0, 20), RingOf(B.Slot) * 100.f, Paint[B.Slot], .45f);
		for (int32 k = 0; k < 8; ++k) Round->Fx()->Puff(B.To + FVector(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-90.f, 90.f), 30.f), 70.f, FLinearColor(.85f, .72f, .5f), .5f, .6f, .05f, FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 90.f));
		if (!B.bFriend) Round->Noise("MortarLand", B.To, .7f, B.Slot ? 1.3f : .9f);
		// Faces the camera, so you see who that is.
		B.Yaw = B.Stands = ToCamera();
		Land(B);
	}
}

// ---------------------------------------------------------------- the F1 menu

namespace ItemsPage
{
	static AItemThrower* Items(const UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C && C->GetRound() ? C->GetRound()->Items() : nullptr; }

	static FTunePageMaker Page(TEXT("Items"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto I = [Me] { return Items(Me->World()); };
		P.Switch(TEXT("Throwing"), "ItemsOn", [] { return AItemThrower::bInGame; }, [](bool b) { AItemThrower::bInGame = b; });
		P.Switch(TEXT("Grandpa and the goat do their thing. Off: they only lie there"), "ItemsReal", [] { return AItemThrower::bReal; }, [](bool b) { AItemThrower::bReal = b; });
		P.Switch(TEXT("Motorcycle: the springboard stays level in turns. Off: it leans along"), "ItemLevelBoard", [] { return AItemThrower::bLevelBoard; }, [](bool b) { AItemThrower::bLevelBoard = b; });
		P.Action(TEXT("Fill both up"), [I] { if (AItemThrower* T = I()) T->Fill(); }, [I] { const AItemThrower* T = I(); return T ? FString::Printf(TEXT("%d and %d ready"), T->Left(0), T->Left(1)) : FString(); });
		P.Action(TEXT("40 more hits, for their line at the end of the round"), [Me] { if (const ARoundController* C = Cast<ARoundController>(Me->World()->GetFirstPlayerController()); C && C->GetRound()) C->GetRound()->News.ItemHits += 40; },
			[Me] { const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; return C && C->GetRound() ? FString::Printf(TEXT("%d so far"), C->GetRound()->News.ItemHits) : FString(); });
		P.Switch(TEXT("Mouse and right stick keep turning the view while aiming. Off: they move the ring, as before"), "ItemFreeLook", [] { return AItemThrower::bFreeLook; }, [](bool b) { AItemThrower::bFreeLook = b; });
		P.Choice(TEXT("How many there are"), "ItemStep", [] { return TArray<FString>{ TEXT("Grows with the waves"), TEXT("One"), TEXT("Three"), TEXT("Five Grandpas, six goats") }; }, [] { return AItemThrower::ForcedStep; }, [](int32 k) { AItemThrower::ForcedStep = k; });
		P.Switch(TEXT("The ring lies where the crowd will be. Off: where it is now"), "ItemLeads", [] { return AItemThrower::bLeads; }, [](bool b) { AItemThrower::bLeads = b; });
		P.Number(TEXT("How far ahead of the crowd, as a share of its way"), TEXT("%"), "ItemLeadShare", 10, 0, 100, 0, [] { return AItemThrower::LeadShare * 100.0; }, [](double V) { AItemThrower::LeadShare = V / 100.0; }).Starts(60);
		P.Number(TEXT("Stronger with every wave after 30"), TEXT("%"), "ItemGrowsLate", 1, 0, 10, 0, [] { return AItemThrower::GrowsLate * 100.0; }, [](double V) { AItemThrower::GrowsLate = V / 100.0; }).Starts(2);
		P.Switch(TEXT("Ready again within a wave. Off: only with a new wave"), "ItemRecharge", [] { return AItemThrower::bAgain; }, [](bool b) { AItemThrower::bAgain = b; });
		P.Number(TEXT("How long until the next one is ready"), TEXT("%"), "ItemRechargeTime", 10, 0, 400, 0, [] { return AItemThrower::AgainScale * 100.0; }, [](double V) { AItemThrower::AgainScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("The ring shows what will happen"), "ItemPreview", [] { return AItemThrower::bPreview; }, [](bool b) { AItemThrower::bPreview = b; });
		P.Switch(TEXT("Count above the pictures how many it hit"), "ItemTells", [] { return AItemThrower::bTells; }, [](bool b) { AItemThrower::bTells = b; });
		P.Switch(TEXT("People fly through the air. Off: they slide"), "ItemFly", [] { return AItemThrower::bFly; }, [](bool b) { AItemThrower::bFly = b; });
		P.Number(TEXT("How high they fly"), TEXT("%"), "ItemFlyHigh", 10, 20, 300, 0, [] { return AItemThrower::FlyHigh * 100.0; }, [](double V) { AItemThrower::FlyHigh = V / 100.0; }).Starts(100);
		P.Number(TEXT("How many per wave"), TEXT(""), "ItemsPerWave", 1, 1, 10, 0, [] { return AItemThrower::PerWave; }, [I](double V) { AItemThrower::PerWave = FMath::RoundToInt(V); if (AItemThrower* T = I()) T->Fill(); }).Starts(1);
		P.Number(TEXT("Longest throw of both"), TEXT("%"), "ItemReach", 25, 25, 300, 0, [] { return AItemThrower::ReachScale * 100.0; }, [](double V) { AItemThrower::ReachScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("Grandpa: longest throw"), TEXT("%"), "ItemReachShare1", 10, 0, 300, 0, [] { return AItemThrower::Reach[0] * 100.0; }, [](double V) { AItemThrower::Reach[0] = V / 100.0; }).Starts(100);
		P.Number(TEXT("Grandpa: reach of the shout"), TEXT("%"), "ItemRingShare1", 10, 20, 300, 0, [] { return AItemThrower::Ring[0] * 100.0; }, [](double V) { AItemThrower::Ring[0] = V / 100.0; }).Starts(100);
		P.Number(TEXT("Goat: longest throw"), TEXT("%"), "ItemReachShare2", 10, 0, 300, 0, [] { return AItemThrower::Reach[1] * 100.0; }, [](double V) { AItemThrower::Reach[1] = V / 100.0; }).Starts(100);
		P.Number(TEXT("Goat: size of the ring"), TEXT("%"), "ItemRingShare2", 10, 20, 300, 0, [] { return AItemThrower::Ring[1] * 100.0; }, [](double V) { AItemThrower::Ring[1] = V / 100.0; }).Starts(100);
		P.Number(TEXT("Time in the air"), TEXT("%"), "ItemFlight", 25, 25, 300, 0, [] { return AItemThrower::FlightScale * 100.0; }, [](double V) { AItemThrower::FlightScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("The ring looks for crowds"), "ItemLooks", [] { return AItemThrower::bLooks; }, [](bool b) { AItemThrower::bLooks = b; });
		P.Number(TEXT("The ring sticks to crowds from"), TEXT("m"), "ItemStick", 1, 0, 20, 0, [] { return AItemThrower::Stick; }, [](double V) { AItemThrower::Stick = V; }).Starts(6);
		P.Number(TEXT("How fast the stick moves the ring"), TEXT("m/s"), "ItemStickSpeed", 5, 5, 60, 0, [] { return AItemThrower::StickSpeed; }, [](double V) { AItemThrower::StickSpeed = V; }).Starts(25);
		P.Number(TEXT("How fast the mouse moves the ring"), TEXT("%"), "ItemMouse", 20, 20, 400, 0, [] { return AItemThrower::MouseScale * 100.0; }, [](double V) { AItemThrower::MouseScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("Up moves the ring closer"), "ItemFlipped", [] { return AItemThrower::bFlipped; }, [](bool b) { AItemThrower::bFlipped = b; });
		P.Number(TEXT("Speed of time while aiming"), TEXT("%"), "ItemTime", 10, 20, 100, 0, [] { return AItemThrower::AimTime * 100.0; }, [](double V) { AItemThrower::AimTime = V / 100.0; }).Starts(100);
		// The same button as in the settings, so it's kept there.
		P.Switch(TEXT("Throw item 2 with the right shoulder. Off uses D-pad right"), NAME_None, [] { return FGameSettings::Get().KeyOf(EAct::Item2, true) == EKeys::Gamepad_RightShoulder; }, [](bool b) { FGameSettings::Get().Bind(EAct::Item2, true, b ? EKeys::Gamepad_RightShoulder : EKeys::Gamepad_DPad_Right); }).Starts(1);
		for (int32 i = 0; i < AItemThrower::Slots; ++i)
		{
			P.Number(i ? TEXT("Goat: strength") : TEXT("Grandpa: strength of the shout"), TEXT("%"), i ? FName("ItemPower2") : FName("ItemPower1"), 10, 0, 500, 0, [i] { return AItemThrower::Power[i] * 100.0; }, [i](double V) { AItemThrower::Power[i] = V / 100.0; }).Starts(100);
			P.Number(i ? TEXT("Goat: how far they fly back") : TEXT("Grandpa: how far they fly back"), TEXT("%"), i ? FName("ItemPush2") : FName("ItemPush1"), 10, 0, 300, 0, [i] { return AItemThrower::PushScale[i] * 100.0; }, [i](double V) { AItemThrower::PushScale[i] = V / 100.0; }).Starts(100);
		}
		P.Number(TEXT("Grandpa: shouts after"), TEXT("s"), "GrandpaAfter", 0.5, 0, 5, 1, [] { return AItemThrower::ShoutAfter >= 0.f ? AItemThrower::ShoutAfter : AItemThrower::InData(0, "WorksAfter"); }, [](double V) { AItemThrower::ShoutAfter = V; }).Starts(AItemThrower::InData(0, "WorksAfter"));
		P.Number(TEXT("Grandpa: sleeps on when fewer are near than"), TEXT(""), "GrandpaSleeps", 1, 0, 20, 0, [] { return AItemThrower::SleepsBelow; }, [](double V) { AItemThrower::SleepsBelow = FMath::RoundToInt(V); }).Starts(4);
		P.Number(TEXT("Goat: charges after"), TEXT("s"), "GoatAfter", 0.1, 0, 5, 1, [] { return AItemThrower::GoatAfter >= 0.f ? AItemThrower::GoatAfter : AItemThrower::InData(1, "WorksAfter"); }, [](double V) { AItemThrower::GoatAfter = V; }).Starts(AItemThrower::InData(1, "WorksAfter"));
		P.Number(TEXT("Goat: butts"), TEXT("%"), "GoatButtShare", 10, 10, 500, 0, [] { return AItemThrower::GoatButts * 100.0; }, [](double V) { AItemThrower::GoatButts = V / 100.0; }).Starts(100);
		P.Number(TEXT("Goat: looks around himself first, within"), TEXT("m"), "GoatStays", 2, 0, 60, 0, [] { return AItemThrower::GoatStays; }, [](double V) { AItemThrower::GoatStays = V; }).Starts(18);
		P.Switch(TEXT("Goat: a bright mark under every one, and a trail of dust"), "GoatMark", [] { return AItemThrower::bGoatMark; }, [](bool b) { AItemThrower::bGoatMark = b; });
		P.Number(TEXT("Goat: size"), TEXT("%"), "GoatSize", 10, 50, 300, 0, [] { return AItemThrower::GoatSize * 100.0; }, [](double V) { AItemThrower::GoatSize = V / 100.0; }).Starts(100);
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
