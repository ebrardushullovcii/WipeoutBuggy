#include "Finds.h"
#include "PhoneCpu.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/TargetPoint.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameData.h"
#include "KeptNumbers.h"
#include "LootField.h"
#include "MapTables.h"
#include "Misc/PackageName.h"
#include "Profile.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "ViewCull.h"

namespace
{
	const FLinearColor DuckGold(1.f, 0.7f, 0.12f), SandYellow(1.f, 0.8f, 0.45f), LeapPink(1.f, 0.25f, 0.45f), CartGreen(0.25f, 0.9f, 0.5f), GnomeRed(1.f, 0.16f, 0.1f), WheelPurple(0.5f, 0.15f, 1.f);
	const FLinearColor FlagColors[4] = { FLinearColor(0.86f, 0.054f, 0.036f), FLinearColor(0.006f, 0.386f, 0.462f), FLinearColor(1.f, 0.539f, 0.014f), FLinearColor(0.047f, 0.366f, 0.074f) };
	constexpr float HillHeight = 270.f, CrownHeight = 450.f, DuckLeapSeconds = 1.f;

	/** A place in the art, which counts in metres and faces -Y, as the game's own axes in cm. */
	FVector FromArt(double X, double Y, double Z) { return FVector(X * 100., -Y * 100., Z * 100.); }
	/** For things you drive towards or through: the art's back looks along this yaw. */
	FQuat DriveAt(float Yaw) { return FPropArt::Facing(Yaw + 180.f); }

	/** The castle's soft towers around the top: four big ones, then eight small ones. From art/finds/sandcastle-spots.json. */
	struct FSoft { float X, Y, Z, Turn; };
	const FSoft Softs[12] = { { 6.788f, 6.788f, 1.51f, 135.f }, { -6.788f, 6.788f, 1.51f, 225.f }, { -6.788f, -6.788f, 1.51f, 315.f }, { 6.788f, -6.788f, 1.51f, 45.f },
		{ 7.341f, 3.872f, 2.033f, 117.8f }, { 3.872f, 7.341f, 2.033f, 152.2f }, { -3.872f, 7.341f, 2.033f, 207.8f }, { -7.341f, 3.872f, 2.033f, 242.2f },
		{ -7.341f, -3.872f, 2.033f, 297.8f }, { -3.872f, -7.341f, 2.033f, 332.2f }, { 3.872f, -7.341f, 2.033f, 27.8f }, { 7.341f, -3.872f, 2.033f, 62.2f } };
	/** The dam's hill has room for the four big ones only, this many metres from the middle. */
	constexpr float DamTowers = 16.f, FlagLow = 7.46f, FlagHigh = 9.51f;

	/** Which memo belongs to what, so nothing moves twice in one frame. */
	enum { MemoDuck = 1, MemoThrone, MemoPole, MemoBooth, MemoDisc, MemoCrown, MemoCart, MemoJury, MemoRobber = 9, MemoClamp = 12, MemoReceipt = 13, MemoHoops = 20, MemoGulls = 30, MemoSofts = 60, MemoFlags = 80, MemoSitting = 90 };
	TWeakObjectPtr<AFinds> LastFinds;
}

AFinds::AFinds()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	for (double& S : Squashed) S = -100;
}

double AFinds::Now() const { return Round->Crowd()->Clock(); }

AFinds* AFinds::Of(const ARoundGame* Game)
{
	if (!Game) return nullptr;
	if (AFinds* F = LastFinds.Get(); F && F->Round.Get() == Game) return F;
	for (TActorIterator<AFinds> It(Game->GetWorld()); It; ++It) if (It->Round.Get() == Game) { LastFinds = *It; return *It; }
	return nullptr;
}

void AFinds::EndPlay(const EEndPlayReason::Type Reason)
{
	// These belong to the class, so they would go on without a round.
	Hands = FFindHands(); Blessings.Reset(); CallRadius = 0; bHush = false;
	if (LastFinds.Get() == this) LastFinds.Reset();
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------- numbers and places

float AFinds::Num(FName Name)
{
	if (const float* Mine = Changed.Find(Name)) return *Mine;
	const FDataRow* R = FGameData::Get().Table("finds").Find(Name);
	return R ? R->Num("Value") : 0.f;
}

/** The same for a name written in the code. What the F1 menu made of it counts at once. The table's number is text in a cell, and stays the same until the tables are read again. */
float AFinds::Num(const ANSICHAR* Name)
{
	static FKeptNumbers Once;
	FKeptNumbers::FOne* One = Once.One(Name);
	if (!One) return Num(FName(Name));
	if (const float* Mine = Changed.Find(One->Name)) return *Mine;
	if (!One->IsFresh())
	{
		const FDataRow* R = FGameData::Get().Table("finds").Find(One->Name);
		One->Keep(R ? R->Num("Value") : 0.f);
	}
	return One->Value;
}

void AFinds::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	const FDataRow* R = FGameData::Get().Table("finds").Find(Name);
	if (R && FMath::IsNearlyEqual(R->Num("Value"), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

void AFinds::Setup(ARoundGame* InRound)
{
	Round = InRound;
	LastFinds = this;
	ReadSpots();
	// The centres can be a metre higher than the approach. Sink the skirt into
	// the lowest road it meets. Recover at most 10% in height on the hill:
	// stretching all the way back to the old summit made a second jump
	// on the way up. Move the objective and the crown with the summit.
	const auto Base = [this](const TCHAR* Mesh, const FTransform& At, double Drop, double Height)
	{
		if (UStaticMeshComponent* C = Solid(Mesh, At.GetLocation(), At.GetRotation()))
		{
			const FVector Scale(1., 1., Height > 0. ? 1. + FMath::Min(.1, Drop / Height) : 1.);
			Feet.Add({ C, At, FTransform(At.GetRotation(), At.GetLocation() - FVector(0, 0, Drop), Scale) });
		}
	};
	if (const FFindSpot* S = Spot("GoldenDuck"))
	{
		NestDrop = RimDrop(S->At, 152.);
		Base(TEXT("Nest_Col_Step"), FTransform(FPropArt::Facing(S->Yaw), S->At), NestDrop, 0.);
	}
	if (const FFindSpot* S = Spot("Wheel"))
	{
		WheelDrop = RimDrop(S->At, 650.);
		for (const TCHAR* M : { TEXT("Wheel_Col_Platform"), TEXT("Wheel_Col_Booth"), TEXT("Wheel_Col_Disc") })
			Base(M, FTransform(DriveAt(S->Yaw), S->At), WheelDrop, 0.);
	}
	if (const FFindSpot* S = Spot("Sandcastle"); S && !S->bMarker)
	{
		Hill = FTransform(S->At);
		Base(TEXT("Hill_Col_Ground"), Hill, RimDrop(S->At, 1500.), HillHeight);
	}
	FitGround();
	HangHoops();
	if (bJury) for (const TCHAR* M : { TEXT("Jury_Col_Counter"), TEXT("Jury_Col_Bench") }) Solid(M, Jury.GetLocation(), Jury.GetRotation());
}

void AFinds::ReadSpots()
{
	Spots.Reset();
	// The level's own markers know best. They are called Shrine_GoldenDuck, Hoop_01 or CartWheel_03.
	for (TActorIterator<ATargetPoint> It(GetWorld()); It; ++It)
	{
		if (It->Tags.Num() < 2) continue;
		FString Name = It->Tags[1].ToString();
		FFindSpot S;
		if (!Name.RemoveFromStart(TEXT("Shrine_")))
		{
			FString Left, Right;
			if (!Name.Split(TEXT("_"), &Left, &Right) || (Left != TEXT("Hoop") && Left != TEXT("CartWheel") && Left != TEXT("Gnorman"))) continue;
			Name = Left; S.Number = FCString::Atoi(*Right);
		}
		S.Kind = FName(*Name); S.At = It->GetActorLocation(); S.Yaw = It->GetActorRotation().Yaw; S.bMarker = true;
		Spots.Add(S);
	}
	TSet<FName> Marked;
	for (const FFindSpot& S : Spots) Marked.Add(S.Kind);
	const FName Map = Round->MapName();
	for (const FDataRow& R : FGameData::Get().Table("find_spots").Rows)
	{
		if (R.Name("Map") != Map || Marked.Contains(R.Name("Kind"))) continue;
		const FVector2f P = ToGame(R.Num("X"), R.Num("Y"));
		FFindSpot S;
		S.Kind = R.Name("Kind"); S.Number = R.Int("Number"); S.Yaw = -R.Num("Heading"); // the map counts the other way around
		S.At = FVector(P.X, P.Y, Round->Arms()->Floor(P, 9000.f));
		Spots.Add(S);
	}
	for (const FFindSpot& S : Spots) UE_LOG(LogTemp, Display, TEXT("Find: %s %d at %.0f, %.0f, height %.1f"), *S.Kind.ToString(), S.Number, S.At.X / 100., -S.At.Y / 100., S.At.Z / 100.);
}

const FFindSpot* AFinds::Spot(FName Kind, int32 Number) const
{
	return Spots.FindByPredicate([&](const FFindSpot& S) { return S.Kind == Kind && (!Number || S.Number == Number); });
}

void AFinds::RebuildTaken() const
{
	TakenCircles.Reset();
	TakenSegs.Reset();
	TakenSpots = Spots.Num();
	TakenHoops = Hoops.Num();
	TakenHung = HungFor;
	bTakenJury = bJury;
	const auto AddSeg = [this](const FVector2f& A, const FVector2f& B, float BaseRad)
	{
		const FVector2f AB = B - A;
		const float L2 = AB.SizeSquared();
		TakenSegs.Add({ A, AB, L2 > 1e-4f ? 1.f / L2 : 0.f, BaseRad });
	};
	static const FName N_Sandcastle("Sandcastle"), N_Wheel("Wheel"), N_GoldenDuck("GoldenDuck"), N_DuckPond("DuckPond"), N_LeapOfShame("LeapOfShame"), N_CartWheel("CartWheel"), N_Gnorman("Gnorman");
	for (const FFindSpot& S : Spots)
	{
		const FVector2f Mid(float(S.At.X), float(S.At.Y));
		if (S.Kind == N_Sandcastle) TakenCircles.Add({ Mid, S.bMarker ? 1800.f : 1600.f });
		else if (S.Kind == N_Wheel)
		{
			const FVector2f Way(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw)));
			TakenCircles.Add({ Mid, 700.f });
			AddSeg(Mid, Mid + Way * 1400.f, 400.f);
		}
		else if (S.Kind == N_GoldenDuck) TakenCircles.Add({ Mid, 300.f });
		else if (S.Kind == N_DuckPond) TakenCircles.Add({ Mid, 550.f });
		else if (S.Kind == N_LeapOfShame)
		{
			const FVector2f Way(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw))), Side(-Way.Y, Way.X);
			AddSeg(Mid - Way * 1200.f, Mid, 500.f);
			TakenCircles.Add({ Mid + Side * 700.f - Way * 200.f, 350.f });
		}
		else if (S.Kind == N_CartWheel) TakenCircles.Add({ Mid, 300.f });
		else if (S.Kind == N_Gnorman) TakenCircles.Add({ Mid, 350.f });
	}
	for (const FHoop& H : Hoops)
	{
		const FVector P = H.At.GetLocation();
		TakenCircles.Add({ FVector2f(float(P.X), float(P.Y)), 600.f });
	}
	if (bJury)
	{
		const FVector P = Jury.GetLocation();
		TakenCircles.Add({ FVector2f(float(P.X), float(P.Y)), 750.f });
	}
}

bool AFinds::IsTaken(const FVector2f& At, float Pad) const
{
	if (TakenSpots != Spots.Num() || TakenHoops != Hoops.Num() || TakenHung != HungFor || bTakenJury != bJury)
		RebuildTaken();
	for (const FTakenCircle& C : TakenCircles)
	{
		const float R = C.BaseRad + Pad;
		if (FVector2f::DistSquared(At, C.Center) < R * R) return true;
	}
	for (const FTakenSeg& Seg : TakenSegs)
	{
		const float T = Seg.InvLen2 > 0.f ? FMath::Clamp(FVector2f::DotProduct(At - Seg.A, Seg.AB) * Seg.InvLen2, 0.f, 1.f) : 0.f;
		const float R = Seg.BaseRad + Pad;
		if (FVector2f::DistSquared(At, Seg.A + Seg.AB * T) < R * R) return true;
	}
	return false;
}

double AFinds::RimDrop(const FVector& At, double Radius) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(FindRim), true, this);
	if (Round->Car()) Q.AddIgnoredActor(Round->Car());
	double Drop = 0.;
	// A 72-sided hill. Trace only at setup, before the car or a tower
	// can obscure the approach. Never chase a hole down to a lower deck.
	for (int32 i = 0; i < 72; ++i)
	{
		const FVector P = At + FVector(Radius, 0, 0).RotateAngleAxis(i * 5., FVector::UpVector);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0, 0, 300), P - FVector(0, 0, 200), ECC_Vehicle, Q))
			Drop = FMath::Max(Drop, At.Z - Hit.ImpactPoint.Z);
	}
	return Drop > 2. ? FMath::Min(Drop + 4., Radius * .12) : 0.;
}

void AFinds::FitGround()
{
	const FFindSpot* S = Spot("Sandcastle");
	for (const FFoot& F : Feet)
	{
		const FTransform& At = bFitGround ? F.Fitted : F.Original;
		const bool bWasStatic = F.Mesh->Mobility == EComponentMobility::Static;
		if (bWasStatic) F.Mesh->SetMobility(EComponentMobility::Movable);
		F.Mesh->SetWorldTransform(At);
		if (bWasStatic) F.Mesh->SetMobility(EComponentMobility::Static);
		if (S && F.Original.GetLocation().Equals(S->At)) Hill = At;
	}
}

UStaticMeshComponent* AFinds::Solid(const TCHAR* Mesh, const FVector& At, const FQuat& Turned)
{
	// The shapes come with the art import. Until then the finds work without them.
	const FString Path = FString(TEXT("/Game/Art/Finds/")) + Mesh;
	if (!FPackageName::DoesPackageExist(Path)) return nullptr;
	UStaticMesh* Shape = Cast<UStaticMesh>(FSoftObjectPath(Path + TEXT(".") + Mesh).TryLoad());
	if (!Shape) return nullptr;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetStaticMesh(Shape);
	if (FPhoneCpu::Physics())
	{
		C->SetMobility(EComponentMobility::Static);
		C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->SetUsingAbsoluteScale(true);
	}
	else C->SetupAttachment(RootComponent);
	C->SetWorldLocationAndRotation(At, Turned);
	C->SetCollisionProfileName("BlockAll");
	C->SetGenerateOverlapEvents(false);
	C->SetCanEverAffectNavigation(false);
	C->SetHiddenInGame(true);
	C->RegisterComponent();
	Solids.Add(C);
	if (Round && Round->Crowd()) Round->Crowd()->MarkWorldStaticDirty();
	return C;
}

bool AFinds::GoTo(FName Kind, int32 Number)
{
	const FFindSpot* S = Spot(Kind, Number);
	ABuggyPawn* Car = Round->Car();
	if (!S || !Car) return false;
	const FVector Way = FRotator(0, S->Yaw, 0).Vector();
	FVector At = S->At - Way * (Kind == "LeapOfShame" ? 3000. : Kind == "Sandcastle" ? 2200. : Kind == "Gnorman" || Kind == "CartWheel" ? 900. : 1500.);
	At.Z = Round->Arms()->Floor(FVector2f(At.X, At.Y), S->At.Z + 600.f);
	Car->PlaceAt(At + FVector(0, 0, 20), Way);
	return true;
}

// ---------------------------------------------------------------- what they share

void AFinds::NewRound()
{
	if (Serial == Round->Serial) return;
	Serial = Round->Serial;
	Dice.Initialize(int32(uint32(Round->Seed()) * 17u + 3u));
	ReadFields();
	Memos.Reset(); Due.Reset(); Gift.Reset(); GiftAt = 0; Hinted = -100;
	Duck = EDuck::Nest; DuckSince = 0; Offended = Beamed = Greeted = Called = -100; bDuckPaid = false; CarDamage = 0;
	Wheel = EWheel::Waits; WheelSince = 0; Invited = -100; Turn = TurnFrom = TurnTo = 0; Blessing = Curse = INDEX_NONE; bCheatHeard = false;
	FieldNext = SlipUntil = 0; RobbedAt = -100; Bumps = 0; Hands = FFindHands();
	bKing = bCrowned = false; KingTime = FellFrom = 0; CrownedAt = FellAt = -100; ShoveNext = 0;
	for (double& S : Squashed) S = -100;
	for (FHoop& H : Hoops) H.Hit = H.Touched = -100;
	bLeaping = bLeapPaid = false; NextHoop = 0; Laughed = Cheered = -100;
	WheelFoundAt = GnormanFoundAt = FishingSince = -100; WheelFoundNumber = 0; Fisher = nullptr; bFished = bLetGo = bSplashed = false; HookedId = 0;
	CallRadius = 0; bHush = false;
	// He never stands in the same garden for long.
	TArray<int32> Gardens;
	for (int32 i = 0; i < Spots.Num(); ++i) if (Spots[i].Kind == "Gnorman") Gardens.Add(i);
	GnormanSpot = Gardens.Num() ? Gardens[Dice.RandRange(0, Gardens.Num() - 1)] : INDEX_NONE;
	AddUp();
}

FFindsKept AFinds::Kept() const
{
	FFindsKept K;
	if (Serial != Round->Serial) return K; // nothing has happened yet
	K.bDuck = bDuckPaid; K.bCastle = bCrowned; K.bLeap = bLeapPaid; K.bFished = bFished;
	// Whoever leaves in the middle of the first spin may spin again. After the blessing the curse is still to come.
	K.Wheel = Wheel == EWheel::Waits || Wheel == EWheel::FirstSpin ? 0 : Wheel == EWheel::Curses || Wheel == EWheel::Done ? 2 : 1;
	if (AllFields.IsValidIndex(Blessing)) K.Blessing = AllFields[Blessing].Name;
	if (AllFields.IsValidIndex(Curse)) { K.Curse = AllFields[Curse].Name; K.CurseEnds = CurseEnds; }
	for (const EPay What : Due) K.Due.Add(int32(What));
	if (GiftAt > 0. || Gift.Num()) K.Due.Add(int32(EPay::Tower));
	return K;
}

void AFinds::PutBack(const FFindsKept& K)
{
	NewRound();
	if (K.bDuck) { Duck = EDuck::Swims; DuckSince = Now(); bDuckPaid = true; }
	bCrowned = K.bCastle; bLeapPaid = K.bLeap; bFished = K.bFished;
	const auto Field = [](FName Name) { return Name.IsNone() ? INDEX_NONE : AllFields.IndexOfByPredicate([Name](const FWheelField& F) { return F.Name == Name; }); };
	Blessing = Field(K.Blessing); Curse = Field(K.Curse); CurseEnds = K.CurseEnds;
	if (K.Wheel) Set(K.Wheel == 1 ? EWheel::Blesses : EWheel::Done);
	for (const int32 What : K.Due) if (What >= 0 && What <= int32(EPay::Weapon)) Pay(EPay(What));
	AddUp();
}

bool AFinds::IsGift(const ATowerActor& T) const { return T.bFree && Gift.ContainsByPredicate([&T](const TWeakObjectPtr<ATowerActor>& X) { return X.Get() == &T; }); }

void AFinds::GiftMoved(const ATowerActor& Old, ATowerActor& New) { for (TWeakObjectPtr<ATowerActor>& G : Gift) if (G.Get() == &Old) G = &New; }

void AFinds::Refill()
{
	Duck = EDuck::Nest; bDuckPaid = false;
	Wheel = EWheel::Waits;
	bKing = bCrowned = false; KingTime = 0;
	bLeapPaid = false;
	bFished = false;
}

void AFinds::Advance(float Dt)
{
	ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	NewRound();
	if (Felt != Car)
	{
		Felt = Car;
		Car->OnLanded.AddUObject(this, &AFinds::Landed);
	}
	// A crash feels like a landing.
	const FVector Speed = Car->GetState().Velocity;
	if (FVector::Dist(Speed, SpeedWas) > Num("DuckBump") * 100.f || Round->News.CarDamage > CarDamage + 0.5f) if (Duck == EDuck::Roof && Since(Offended) > 2.5f) { Offended = Now(); Sound("DuckOffended", Car->GetActorLocation()); }
	SpeedWas = Speed; CarDamage = Round->News.CarDamage;

	CallRadius = 0;
	MoveDuck(Dt);
	MoveWheel(Dt);
	MoveFields(Dt);
	MoveCastle(Dt);
	MoveLeap(Dt);
	MoveSecrets(Dt);
	MoveGnorman(Dt);
	if (CallRadius > 0.f && Since(Called) > 0.3f)
	{
		Called = Now();
		const FVector C = Car->GetActorLocation();
		Round->Crowd()->Near(FVector2f(C.X, C.Y), CallRadius * 100.f, [this](FSurfer& S) { if (!S.Info->bBoss && S.Info->CarDamage > 0.f) S.AngryUntil = FMath::Max(S.AngryUntil, Now() + 1.0); });
	}
	PayOut();
}

bool AFinds::MayStart(const FString& What)
{
	if (bAlways || FNonstop::InAction(*Round)) return true;
	if (Since(Hinted) > 6.f) { Hinted = Now(); Shout(What, TEXT("Come back during a wave")); }
	return false;
}

void AFinds::Shout(const FString& Text, const FString& Worth)
{
	Round->News.Trick = Now(); Round->News.TrickText = Text; Round->News.TrickWorth = Worth;
}

void AFinds::Sound(FName Event, const FVector& At, float Volume, float Pitch) const { Round->Noise(Event, At, Volume, Pitch); }
void AFinds::Sound2D(FName Event) const { Round->Noise2D(Event); }
void AFinds::Hum(FName Loop, float Volume) const { float& V = Round->Arms()->Loops.FindOrAdd(Loop); V = FMath::Max(V, Volume); }
void AFinds::Call(float Metres) { CallRadius = FMath::Max(CallRadius, Metres); }

void AFinds::Kick(const FVector& Speed) const
{
	if (UPrimitiveComponent* Hull = Round->Car() ? Cast<UPrimitiveComponent>(Round->Car()->GetRootComponent()) : nullptr) Hull->AddImpulse(Speed, NAME_None, true);
}

void AFinds::Landed(const FBuggyLanding& L, float Earned)
{
	if (Duck != EDuck::Roof || L.Impact < Num("DuckBump") || Since(Offended) < 2.5f || !Round->Car()) return;
	Offended = Now();
	Sound("DuckOffended", Round->Car()->GetActorLocation());
}

int32 AFinds::StepOf(FName Name)
{
	return Name == "castle_flag" ? FlagStep : Name == "leap_hoop" ? HoopStep : Name == "cart_wheel" ? WheelStep : -1;
}

bool AFinds::IsBig(FName Event) { return Event == "DuckLeap" || Event == "CastleWin" || Event == "LeapWin"; }

void AFinds::Put(FPropArt& Art, FName Piece, const FTransform& At, FName Clip, float Time, int32 Memo, bool bLoop, float Seen)
{
	float UseSeen = Seen;
	if (bTightCull && !bShowAll)
	{
		const bool bSmallFind = (Piece == "Find_Gull" || Piece == "Find_Small" || Piece == "Find_Sign"
			|| Piece == "Find_Lost_wheel" || Piece == "Find_Gnorman" || Piece == "Find_Nest"
			|| Piece == "Find_Flag_Red" || Piece == "Find_Flag_Teal" || Piece == "Find_Flag_Yellow" || Piece == "Find_Flag_Green");
		const bool bKeepFull = (bLeaping && Piece.ToString().StartsWith(TEXT("Find_Hoop")))
			|| (Duck == EDuck::Roof && (Piece == "Find_Pond" || Piece == "Find_Duck" || Piece == "Find_Throne" || Piece == "Find_Pole" || Piece == "Find_Pole_Clamp"));
		if (!bKeepFull)
		{
			UseSeen = FMath::Min(UseSeen, bSmallFind ? 130.f : 200.f);
		}
	}
	if (FVector::DistSquared(At.GetLocation(), Eye) > FMath::Square(UseSeen * 100.)) return;
	if (bLoop) if (const float Length = Art.Seconds(Piece, Clip); Length > 0.05f) Time = FMath::Fmod(FMath::Max(Time, 0.f), Length);
	Art.Put(Piece, At, Clip, Time, Memo < 0 ? nullptr : &Memos.FindOrAdd(Memo));
}

void AFinds::Draw(FPropArt& Art, float Dt)
{
	if (!Round->Car()) return;
	NewRound();
	WatchGift(); // upgrades happen while the world stands still
	const FViewCull& CamView = FViewCull::Current(GetWorld());
	Eye = CamView.bHasCamera ? CamView.Eye : Round->Car()->CameraSpot();
	DrawDuck(Art);
	DrawWheel(Art);
	DrawCastle(Art);
	DrawLeap(Art);
	DrawSecrets(Art);
	DrawGnorman(Art);
	if (!bShowAll) return;
	for (int32 i = 0; i < Spots.Num(); ++i)
	{
		const FFindSpot& S = Spots[i];
		if (S.Kind == "Hoop" || (S.Kind == "Gnorman" && i != GnormanSpot)) continue;
		const FLinearColor Color = S.Kind == "GoldenDuck" || S.Kind == "DuckPond" ? DuckGold : S.Kind == "Wheel" ? WheelPurple : S.Kind == "Sandcastle" ? SandYellow : S.Kind == "LeapOfShame" ? LeapPink : S.Kind == "CartWheel" ? CartGreen : GnomeRed;
		Round->Fx()->Beam(S.At, S.At + FVector(0, 0, 7000), FMath::Clamp(float(FVector::Dist(S.At, Eye)) / 90.f, 30.f, 220.f), Color, 2.f);
	}
}

// ---------------------------------------------------------------- what a shrine gives

void AFinds::PayOut()
{
	if (GiftAt > 0. && Now() >= GiftAt) { GiftAt = 0; Pay(EPay::Tower); } // the crown shows off first
	// One at a time, and never on top of a chest that's open already.
	if (Due.IsEmpty() || Round->IsOver() || Round->IsBuilding() || Round->Loot()->IsPicking()) return;
	const EPay What = Due[0];
	Due.RemoveAt(0);
	if (What == EPay::Epic)
	{
		// So much luck that all three are epic. The chest keeps it, because it may ask about a merge first and only deal its signs after the answer.
		Round->Loot()->Open(true, 10000.f);
		return;
	}
	if (What == EPay::Weapon)
	{
		FLoadout& Load = Round->Arms()->Load;
		TArray<FName> Lower;
		for (const FCarried& C : Load.Weapons) if (!Load.ThrownOut.Contains(C.Name) && C.Level < FLoadout::MostWeaponLevel(C.Name)) Lower.Add(C.Name);
		if (Lower.IsEmpty()) { Round->Loot()->Open(true); return; }
		const FName Name = Lower[Dice.RandRange(0, Lower.Num() - 1)];
		Load.Give(Name, FLoadout::MostWeaponLevel(Name));
		Round->Arms()->Welcome(Name);
		const FWeaponInfo* Info = Load.Weapon(Name);
		Shout(Info ? Info->DisplayName : Name.ToString(), TEXT("Highest level!"));
		return;
	}
	// A free upgrade on every tower that can take one. The first one taken uses it up.
	Gift.Reset();
	for (ATowerActor* T : Round->AllTowers())
	{
		if (T->bFree || T->IsKnockedOut() || (!T->CanUpgrade(0) && !T->CanUpgrade(1))) continue;
		Gift.Add(T);
		T->bFree = true;
	}
	if (Gift.IsEmpty()) { Round->Loot()->Open(true); return; }
	Round->SetBuilding(true);
}

void AFinds::GiftSold(ATowerActor& T)
{
	// Resolve a gift just spent before this frame's WatchGift. Selling never spends it.
	WatchGift();
	if (Gift.RemoveAll([&T](const TWeakObjectPtr<ATowerActor>& G) { return G.Get() == &T; }) && Gift.IsEmpty())
		Pay(EPay::Tower); // offer it again, or give the usual chest when nobody can take it
}

void AFinds::WatchGift()
{
	if (Gift.IsEmpty()) return;
	// Taking it is the only thing that ends it. A tower with a goal goes on buying steps with its savings, and that doesn't use it up.
	if (Gift.ContainsByPredicate([](const TWeakObjectPtr<ATowerActor>& T) { return T.IsValid() && !T->bFree; })) { DropGift(); return; }
	Gift.RemoveAll([](const TWeakObjectPtr<ATowerActor>& T)
	{
		if (T.IsValid() && T->NextPath() != INDEX_NONE) return false;
		if (T.IsValid()) T->bFree = false; // finished by itself in the meantime
		return true;
	});
	if (Gift.IsEmpty()) Pay(EPay::Tower); // nobody left who could take it: a chest instead
}

void AFinds::DropGift()
{
	for (const TWeakObjectPtr<ATowerActor>& G : Gift) if (ATowerActor* T = G.Get()) T->bFree = false;
	Gift.Reset();
}

// ---------------------------------------------------------------- the Golden Duck

FTransform AFinds::Cushion(FPropArt& Art, FTransform* Throne, FTransform* Pole) const
{
	const ABuggyPawn* Car = Round->Car();
	const FDataTableFile& Places = FGameData::Get().Table("duck_places");
	const FDataRow* R = Places.Find(Car->Model().Name);
	if (!R) R = Places.Find("Buggy");
	const float High = R ? R->Num("Pole") : 1.f;
	const FVector Foot = R ? FromArt(R->Num("Side"), R->Num("Back"), R->Num("Up")) : FVector(0, -120, 140);
	const FTransform Body = Car->GetBody()->GetComponentTransform();
	const FTransform Seat = FTransform(Foot + FVector(0, 0, High * 100.f)) * Body;
	if (Pole) *Pole = FTransform(FQuat::Identity, Foot, FVector(1, 1, High)) * Body;
	if (Throne) *Throne = Seat;
	// She sits on the cushion and goes wherever it bounces.
	const float Hurt = Since(Offended);
	const bool bHurt = Hurt < 1.4f;
	const FName Clip = bHurt ? "Bump" : "Sway";
	const float Length = FMath::Max(Art.Seconds("Find_Throne", Clip), 0.1f);
	const FTransform Rest = Art.Spot("Find_Throne", "Cushion", "Sway", 0.f), Moved = Art.Spot("Find_Throne", "Cushion", Clip, bHurt ? Hurt : FMath::Fmod(Since(DuckSince), Length));
	return FTransform(FVector(0, 0, 142)) * (Rest.Inverse() * Moved) * Seat;
}

void AFinds::DuckOnRoof()
{
	Duck = EDuck::Roof; DuckSince = Now(); Offended = Beamed = -100;
	Sound2D("DuckOffended");
	Shout(TEXT("The Golden Duck"), TEXT("Quick, to her pond!"));
}

void AFinds::MoveDuck(float Dt)
{
	const FFindSpot* Nest = Spot("GoldenDuck");
	const FFindSpot* Pond = Spot("DuckPond");
	if (!Nest || !Pond) return;
	const FVector C = Round->Car()->GetActorLocation();
	const double ToPond = FVector::Dist2D(C, Pond->At);
	switch (Duck)
	{
	case EDuck::Nest:
		if (Round->GapToCar(Nest->At) < Num("DuckPickUp") * 100.f && FMath::Abs(C.Z - Nest->At.Z) < 450. && MayStart(TEXT("The Golden Duck"))) DuckOnRoof();
		break;
	case EDuck::Roof:
		Call(Num("DuckCallRadius"));
		// She never stops, except to be insulted.
		Hum("duck_quack_loop", Since(Offended) < 1.f ? 0.f : 1.f);
		if (ToPond < Num("DuckBeamRadius") * 100.f) { if (Beamed < DuckSince) { Beamed = Now(); Sound("DuckBeam", C); } }
		if (ToPond < Num("DuckPondRadius") * 100.f && FMath::Abs(C.Z - Pond->At.Z) < 500.)
		{
			LeapFrom = Cushion(Round->Arms()->Art()).GetLocation();
			Duck = EDuck::Leaps; DuckSince = Now();
			Sound2D("DuckLeap");
		}
		break;
	case EDuck::Leaps:
		if (Greeted < DuckSince && Since(DuckSince) >= DuckLeapSeconds)
		{
			Greeted = Now();
			Round->Fx()->Splash(Pond->At, 1.8f);
			Round->Fx()->Confetti(Pond->At + FVector(0, 0, 150), 90);
			if (!bDuckPaid || bAlways) Pay(EPay::Epic);
			bDuckPaid = true;
		}
		if (Since(DuckSince) > 1.4f) { Duck = EDuck::Swims; DuckSince = Now(); }
		break;
	case EDuck::Swims:
		if (bAlways && Since(DuckSince) > 12.f && ToPond > 3000.) Duck = EDuck::Nest;
		break;
	}
}

FString AFinds::DuckText() const { return Duck == EDuck::Nest ? TEXT("in her nest") : Duck == EDuck::Roof ? TEXT("on your roof") : TEXT("in her pond"); }

void AFinds::DrawDuck(FPropArt& Art)
{
	const FFindSpot* Nest = Spot("GoldenDuck");
	const FFindSpot* Pond = Spot("DuckPond");
	if (!Nest || !Pond) return;
	AFxField* Fx = Round->Fx();
	const float T = float(Now());
	const FTransform AtNest(FPropArt::Facing(Nest->Yaw), Nest->At - FVector(0, 0, bFitGround ? NestDrop : 0.)), AtPond(FPropArt::Facing(Pond->Yaw), Pond->At);
	Put(Art, "Find_Nest", AtNest);
	Put(Art, "Find_Pond", AtPond, "Greet", FMath::Clamp(Since(Greeted), 0.f, 1.2f));
	if (!Art.Has("Find_Pond")) Fx->Disc(Pond->At, 485.f, FLinearColor(0.1f, 0.6f, 0.9f), 0.8f);

	FTransform At; FName Clip = "Idle"; float Time = T; bool bLoop = true;
	switch (Duck)
	{
	case EDuck::Nest: At = FTransform(FVector(0, 0, 30)) * AtNest; break;
	case EDuck::Roof:
	{
		FTransform Throne, Pole;
		At = Cushion(Art, &Throne, &Pole);
		const float Hurt = Since(Offended);
		Put(Art, "Find_Pole", Pole, NAME_None, 0.f, MemoPole);
		Put(Art, "Find_Pole_Clamp", FTransform(Pole.GetRotation(), Pole.GetLocation()), NAME_None, 0.f, MemoClamp);
		if (Hurt < 1.4f) Put(Art, "Find_Throne", Throne, "Bump", Hurt, MemoThrone); else Put(Art, "Find_Throne", Throne, "Sway", Since(DuckSince), MemoThrone, true);
		if (Hurt < 2.4f) { Clip = "Offended"; Time = Hurt; bLoop = false; }
		else { Clip = FVector::Dist2D(At.GetLocation(), Pond->At) < Num("DuckBeamRadius") * 100.f ? "Beam" : "Quack"; Time = Since(DuckSince); }
		break;
	}
	case EDuck::Leaps:
	{
		// The clip bends her body, the way through the air comes from here.
		const FVector To = Pond->At + FVector(0, 0, 5);
		Time = Since(DuckSince); Clip = "Leap"; bLoop = false;
		const float A = FMath::Clamp((Time - 0.42f) / 0.58f, 0.f, 1.f);
		At = FTransform(FPropArt::Facing(float((To - LeapFrom).Rotation().Yaw)), FMath::Lerp(LeapFrom, To, A) + FVector(0, 0, 320.f * FMath::Sin(A * PI)));
		break;
	}
	case EDuck::Swims:
	{
		// Round and round, like somebody who has all the time in the world.
		const float A = Since(DuckSince) * 0.25f, R = 170.f * FMath::Min(Since(DuckSince) * 0.3f, 1.f);
		At = FTransform(FPropArt::Facing(FMath::RadiansToDegrees(A) + 90.f), Pond->At + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 5));
		Clip = "Swim"; Time = Since(DuckSince);
		break;
	}
	}
	Put(Art, "Find_Duck", At, Clip, Time, MemoDuck, bLoop);
	if (!Art.Has("Find_Duck")) Fx->Star(At.GetLocation() + FVector(0, 0, 60), T * 90.f, 2.4f, true);
	// While she's on the roof, her pond shows from everywhere.
	if (Duck == EDuck::Roof) Fx->Beam(Pond->At, Pond->At + FVector(0, 0, 5000), FMath::Clamp(float(FVector::Dist(Pond->At, Eye)) / 90.f, 34.f, 230.f), DuckGold, 2.4f);
}

// ---------------------------------------------------------------- the King of the Sandcastle

FVector AFinds::CastleTop() const
{
	const FFindSpot* S = Spot("Sandcastle");
	if (!S) return FVector::ZeroVector;
	return S->bMarker ? S->At : Hill.TransformPosition(FVector(0, 0, HillHeight));
}

FVector AFinds::SoftPlace(int32 i) const
{
	const FFindSpot* S = Spot("Sandcastle");
	const FSoft& O = Softs[i];
	if (!S->bMarker) return Hill.TransformPosition(FromArt(O.X, O.Y, O.Z));
	const FVector P = S->At + FVector(O.X, -O.Y, 0).GetSafeNormal() * DamTowers * 100.;
	return FVector(P.X, P.Y, Round->Arms()->Floor(FVector2f(P.X, P.Y), S->At.Z + 300.f));
}

float AFinds::CastleWide() const
{
	const FFindSpot* S = Spot("Sandcastle");
	return Num(S && S->bMarker ? "CastleTopOnDam" : "CastleTop") * 100.f;
}

void AFinds::MoveCastle(float Dt)
{
	const FFindSpot* S = Spot("Sandcastle");
	if (!S) return;
	ABuggyPawn* Car = Round->Car();
	const FVector C = Car->GetActorLocation(), Top = CastleTop();
	const double Out = FVector::Dist2D(C, Top);
	const double T = Now();
	const bool bPop = Car->GetState().Velocity.SizeSquared2D() > 1e4;

	// Whatever stands in the way gets flattened, and pops up again.
	if (Out < 2400. && bPop) for (int32 i = 0; i < (S->bMarker ? 4 : 12); ++i)
	{
		const FVector At = SoftPlace(i);
		if (T - Squashed[i] < 1.6 || Round->GapToCar(At) > (i < 4 ? 110.f : 50.f) || FMath::Abs(C.Z - At.Z) > 700.) continue;
		Squashed[i] = T;
		Sound("CastleSquash", At, 1.f, i < 4 ? 1.f : 1.3f);
		Round->Fx()->Burst(At + FVector(0, 0, 150), i < 4 ? 14 : 7, 0.7f, SandYellow, SandYellow, 0.05f);
	}
	if (bCrowned && !(bAlways && T - CrownedAt > 8.)) return;
	bCrowned = false;

	const float Wide = CastleWide();
	// A jump on the top still counts.
	const bool bUp = Out < (bKing ? Wide + 150.f : Wide) && C.Z > Top.Z - 60. && C.Z < Top.Z + 900.;
	if (!bKing)
	{
		if (!bUp || T - FellAt < 2. || !MayStart(TEXT("King of the Sandcastle"))) return;
		bKing = true; KingTime = 0.f; ShoveNext = T + 1.;
		Sound2D("CastleStart");
		Shout(TEXT("King of the Sandcastle"), FString::Printf(TEXT("Stay up here for %.0f seconds"), Num("CastleSeconds")));
	}
	if (!bUp)
	{
		bKing = false; FellAt = T; FellFrom = KingTime; KingTime = 0.f;
		Sound("CastleLost", Top);
		Shout(TEXT("Pushed off"), TEXT("The castle is still up for grabs"));
		return;
	}
	Call(Num("CastleCallRadius"));
	// Between waves nobody pushes, so the clock waits too.
	if (bAlways || Round->GetPhase() == ERoundPhase::Fighting)
	{
		const float Whole = FMath::Max(Num("CastleSeconds"), 1.f), Part = Whole / 4.f, Was = KingTime;
		KingTime = FMath::Min(KingTime + Dt, Whole);
		if (const int32 Flag = FMath::FloorToInt(KingTime / Part); Flag > FMath::FloorToInt(Was / Part)) { FlagStep = FMath::Clamp(Flag - 1, 0, 3); Sound2D("CastleFlag"); }
		if (KingTime >= Whole)
		{
			bKing = false; bCrowned = true; CrownedAt = T;
			Sound2D("CastleWin");
			Shout(TEXT("Long live the king"), TEXT("A free upgrade for any tower"));
			Round->Fx()->Confetti(Top + FVector(0, 0, 300), 120);
			GiftAt = T + 1.5;
			return;
		}
	}
	if (T < ShoveNext) return;
	// They push the way they stand, so the side with the bigger crowd wins.
	FVector Way = FVector::ZeroVector; int32 Many = 0;
	Round->Crowd()->Near(FVector2f(C.X, C.Y), 900.f, [&](FSurfer& O)
	{
		if (O.Info->bBoss || O.Info->CarDamage <= 0.f || Many >= 3 || Round->Crowd()->InAir(O) || Round->GapToCar(O.Pos) > Num("CastleShoveReach") * 100.f || FMath::Abs(O.Pos.Z - C.Z) > 260.) return;
		Way += (C - O.Pos).GetSafeNormal2D(); ++Many;
	});
	if (!Many) return;
	ShoveNext = T + Num("CastleShoveEvery");
	Kick(Way * Num("CastleShovePower") * 100.f + FVector(0, 0, 60));
	Car->Shake(0.12f * Many);
	Sound("Ram", C, 0.7f);
}

FString AFinds::CastleText() const { return bKing ? FString::Printf(TEXT("%.0f of %.0f s"), KingTime, Num("CastleSeconds")) : bCrowned ? TEXT("won this round") : TEXT("nobody up there"); }

void AFinds::DrawCastle(FPropArt& Art)
{
	const FFindSpot* S = Spot("Sandcastle");
	if (!S) return;
	const double T = Now();
	const FVector Top = CastleTop();
	if (!S->bMarker) Put(Art, "Find_Hill", Hill);
	const float Whole = FMath::Max(Num("CastleSeconds"), 1.f);
	for (int32 i = 0; i < (S->bMarker ? 4 : 12); ++i)
	{
		const FVector Place = SoftPlace(i);
		const FQuat Turned(FRotator(0, -Softs[i].Turn, 0));
		const float Flat = float(T - Squashed[i]);
		const FTransform At(Turned, Place);
		if (Flat < 1.6f) Put(Art, i < 4 ? "Find_Tower" : "Find_Small", At, "Squash", Flat, MemoSofts + i);
		else if (i < 4) Put(Art, "Find_Tower", At, "Sway", float(T) + i * 1.1f, MemoSofts + i, true);
		else Put(Art, "Find_Small", At, "Squash", 1.6f, MemoSofts + i);
		if (i >= 4) continue;
		// The flags are the clock. They slide down again when you fall.
		const float Held = bKing ? KingTime : bCrowned ? Whole : FMath::Max(FellFrom - float(T - FellAt) * Whole, 0.f);
		const float Up = FMath::Clamp(Held / Whole * 4.f - i, 0.f, 1.f);
		const FVector Pole = Place + FVector(0, 0, (FMath::Lerp(FlagLow, FlagHigh, Up) - Softs[i].Z) * 100.);
		static const FName Pieces[4] = { "Find_Flag_Red", "Find_Flag_Teal", "Find_Flag_Yellow", "Find_Flag_Green" };
		Put(Art, Pieces[i], FTransform(Turned, Pole), "Wave", float(T) + i * 0.3f, MemoFlags + i, true);
		if (!Art.Has(Pieces[i]) && Up > 0.f) Round->Fx()->Beam(Place, Place + FVector(0, 0, 800.f * Up), 50.f, FlagColors[i], 1.4f);
	}
	if (bKing || T - CrownedAt < 3.)
	{
		const FTransform At(FQuat::Identity, Top + FVector(0, 0, CrownHeight));
		if (bKing) Put(Art, "Find_Crown", At, "Float", float(T), MemoCrown, true); else Put(Art, "Find_Crown", At, "Win", float(T - CrownedAt), MemoCrown);
		if (!Art.Has("Find_Crown")) Round->Fx()->Star(At.GetLocation(), float(T) * 60.f, 5.f, true);
	}
	if (!Art.Has("Find_Hill")) Round->Fx()->Disc(Top, CastleWide(), SandYellow, bKing ? 0.5f : 0.25f);
}

// ---------------------------------------------------------------- the Leap of Shame

void AFinds::HangHoops()
{
	const FFindSpot* Lip = Spot("LeapOfShame");
	// On the moon a car flies much farther, so the hoops hang higher there.
	static const FMapValue MoonAir(TEXT("Moon"), TEXT("AirGravity"));
	const float Pull = Round->MapName() == "Moon" ? FMath::Max(MoonAir.Get(), 0.05f) : 1.f;
	const float Mark = Num("LeapSpeed") * 7.f + Num("LeapLift") * 31.f + Num("LeapFirst") * 101.f + Num("LeapEvery") * 1009.f + Pull * 5003.f;
	if (!Lip || HungFor == Mark) return;
	HungFor = Mark;
	Hoops.SetNum(5);
	const FVector Way = FRotator(0, Lip->Yaw, 0).Vector();
	const auto Tilted = [&](double Pitch) { return FQuat(FRotator(Pitch, Lip->Yaw, 0)) * FPropArt::Facing(180.f); };
	if (Spot("Hoop", 5))
	{
		// The level says where they hang. Each one looks along the way from the last to the next.
		FVector At[7]; At[0] = Lip->At;
		for (int32 i = 1; i <= 5; ++i) { const FFindSpot* H = Spot("Hoop", i); At[i] = H ? H->At : At[i - 1] + Way * 600.; }
		At[6] = At[5] + (At[5] - At[4]);
		for (int32 i = 0; i < 5; ++i) Hoops[i].At = FTransform(Tilted((At[i + 2] - At[FMath::Max(i, 1)]).Rotation().Pitch), At[i + 1]);
	}
	else
	{
		// Along the way a car flies off this edge, so a good jump goes right through the middle.
		const FVector Before = Lip->At - Way * 300.;
		const double Slope = (Lip->At.Z - Round->Arms()->Floor(FVector2f(Before.X, Before.Y), Lip->At.Z + 200.f)) / 300., Speed = FMath::Max(Num("LeapSpeed") / 3.6f, 5.f), Fall = 9.81 * Pull * (1. + Slope * Slope) / (Speed * Speed);
		for (int32 i = 0; i < 5; ++i)
		{
			const double L = Num("LeapFirst") + i * Num("LeapEvery");
			const double High = L * Slope - 0.5 * Fall * L * L + Num("LeapLift");
			Hoops[i].At = FTransform(Tilted(FMath::RadiansToDegrees(FMath::Atan(Slope - Fall * L))), Lip->At + Way * L * 100. + FVector(0, 0, High * 100.));
		}
	}
	for (FHoop& H : Hoops) H.Along = float((H.At.GetLocation() - Lip->At) | Way);
	// The jury sits beside the fourth hoop and looks at whoever comes.
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way);
	FVector Bench = Hoops[3].At.GetLocation() + Side * 1450. + Way * 300.;
	Bench.Z = Round->Arms()->Floor(FVector2f(Bench.X, Bench.Y), Hoops[3].At.GetLocation().Z);
	Jury = FTransform(DriveAt(Lip->Yaw), Bench); bJury = true;
}

void AFinds::MoveLeap(float Dt)
{
	const FFindSpot* Lip = Spot("LeapOfShame");
	if (!Lip) return;
	HangHoops();
	const ABuggyPawn* Car = Round->Car();
	const FBuggyState& State = Car->GetState();
	const FVector C = Car->GetActorLocation(), Way = FRotator(0, Lip->Yaw, 0).Vector(), From = C - Lip->At;
	const float Along = float(From | Way), Aside = float((From - Way * Along).Size2D()), Was = AlongWas;
	AlongWas = Along;
	const double T = Now();
	const auto Miss = [&]
	{
		bLeaping = false; Laughed = T;
		Sound2D("LeapLaugh");
		Sound("LeapScore", Jury.GetLocation() + FVector(0, 0, 400));
		Shout(NextHoop ? FString::Printf(TEXT("%d of 5 hoops"), NextHoop) : FString(TEXT("Missed")), TEXT("The seagulls love it"));
	};
	if (!bLeaping)
	{
		if (Was < 0.f && Along >= 0.f && Along - Was < 400.f && Aside < 800.f && FMath::Abs(From.Z) < 500. && float(State.Velocity | Way) > 600.f) { bLeaping = true; NextHoop = 0; for (FHoop& H : Hoops) H.Hit = H.Touched = -100; }
		return;
	}
	const float Radius = Num("LeapHoopRadius") * 100.f;
	while (NextHoop < 5 && Along >= Hoops[NextHoop].Along)
	{
		FHoop& H = Hoops[NextHoop];
		// How far from the middle of the ring, seen along the way it hangs.
		const FVector Axis = H.At.GetRotation().RotateVector(FVector(0, -1, 0)), Off = C - H.At.GetLocation();
		const double Far = (Off - Axis * (Off | Axis)).Size();
		if (Far > Radius) { Miss(); return; }
		H.Hit = T;
		if (Far > Radius - Num("LeapHoopTouch") * 100.f) { H.Touched = T; Sound("LeapTouch", H.At.GetLocation()); }
		HoopStep = NextHoop++;
		Sound2D("LeapHoop");
		Round->Fx()->Confetti(H.At.GetLocation(), 10);
	}
	if (NextHoop >= 5)
	{
		bLeaping = false; Cheered = T;
		Sound2D("LeapWin");
		Round->Fx()->Confetti(C, 90);
		Shout(TEXT("Leap of Shame"), TEXT("All five hoops!"));
		if (!bLeapPaid || bAlways) Pay(EPay::Weapon);
		bLeapPaid = true;
		return;
	}
	if ((Along > 300.f && State.GroundedWheels > 1) || Along < -200.f || Along > Hoops[4].Along + 2000.f) Miss();
}

FString AFinds::LeapText() const { return bLeaping ? FString::Printf(TEXT("%d of 5"), NextHoop) : bLeapPaid ? TEXT("won this round") : TEXT("waiting for you"); }

void AFinds::DrawLeap(FPropArt& Art)
{
	const FFindSpot* Lip = Spot("LeapOfShame");
	if (!Lip) return;
	HangHoops();
	const double T = Now();
	const bool bLaugh = T - Laughed < 3., bCheer = T - Cheered < 5.;
	static const FName Rings[5] = { "Find_Hoop_1", "Find_Hoop_2", "Find_Hoop_3", "Find_Hoop_4", "Find_Hoop_5" };
	for (int32 i = 0; i < Hoops.Num(); ++i)
	{
		const FHoop& H = Hoops[i];
		if (T - H.Hit < 1.2) Put(Art, Rings[i], H.At, "Hit", float(T - H.Hit), MemoHoops + i); else Put(Art, Rings[i], H.At, "Hang", float(T) + i * 0.4f, MemoHoops + i, true);
		if (!Art.Has(Rings[i]))
		{
			// A ring of light until the model is there.
			const FVector Side = H.At.GetRotation().RotateVector(FVector::ForwardVector), Up = H.At.GetRotation().RotateVector(FVector::UpVector);
			const auto Point = [&](int32 k) { const float A = k * PI / 8.f; return H.At.GetLocation() + (Side * FMath::Cos(A) + Up * FMath::Sin(A)) * Num("LeapHoopRadius") * 100.f; };
			for (int32 k = 0; k < 16; ++k) Round->Fx()->Beam(Point(k), Point(k + 1), 34.f, T - H.Hit < 6. ? CartGreen : LeapPink, 1.8f);
		}
		for (int32 g = 0; g < 2; ++g)
		{
			const FTransform At = FTransform(FQuat::Identity, FromArt(g ? 2.6 : -2.6, 0, 9.31), FVector(2.6f)) * H.At;
			const FName Clip = bLaugh ? "Laugh" : bCheer ? "Cheer" : T - H.Touched < 1. ? "Strain" : "Fly";
			Put(Art, "Find_Gull", At, Clip, float(T) + (i * 2 + g) * 0.37f, MemoGulls + i * 2 + g, true, 180.f);
		}
	}
	if (bJury)
	{
		Put(Art, "Find_Jury", Jury, "Score", FMath::Clamp(float(T - Laughed), 0.f, 3.4f), MemoJury);
		for (int32 i = 0; i < 3; ++i) Put(Art, "Find_Gull", FTransform(FQuat::Identity, FromArt(i * 4. - 4., 1.1, 4.9), FVector(3.4f)) * Jury, bLaugh ? "Laugh" : bCheer ? "Cheer" : "Sit", float(T) + i * 0.7f, MemoSitting + i, true, 180.f);
	}
	const FVector Way = FRotator(0, Lip->Yaw, 0).Vector(), Side = FVector::CrossProduct(FVector::UpVector, Way);
	FVector Sign = Lip->At + Side * 700. - Way * 200.;
	Sign.Z = Round->Arms()->Floor(FVector2f(Sign.X, Sign.Y), Lip->At.Z + 200.f);
	Put(Art, "Find_Sign", FTransform(DriveAt(Lip->Yaw), Sign), "Point", float(T), -1, true);
}

// ---------------------------------------------------------------- the shopping cart's lost wheels

bool AFinds::Owned(const UObject* Where, FName Kind, FName Name)
{
	if (Hidden.Contains(Name)) return false;
	if (Session.Contains(Name)) return true;
	const UProfile* P = UProfile::Get(Where);
	return P && P->Owns(Kind, Name);
}

void AFinds::Own(const UObject* Where, FName Kind, FName Name, bool bKeep)
{
	Hidden.Remove(Name);
	UProfile* P = bKeep ? UProfile::Get(Where) : nullptr;
	if (P) P->Unlock(Kind, Name); else Session.Add(Name);
}

static FName WheelName(int32 Number)
{
	static const FName Names[] = { NAME_None, "CartWheel_01", "CartWheel_02", "CartWheel_03", "CartWheel_04" };
	return Number >= 1 && Number <= 4 ? Names[Number] : NAME_None;
}
bool AFinds::HasWheel(const UObject* Where, int32 Number) { return Owned(Where, "Car", WheelName(Number)); }
int32 AFinds::WheelsFound(const UObject* Where) { int32 N = 0; for (int32 i = 1; i <= 4; ++i) N += HasWheel(Where, i); return N; }

int32 AFinds::FoundWheel(const UObject* Where, int32 Number, bool bKeep)
{
	if (Number < 1 || Number > 4) return WheelsFound(Where);
	Own(Where, "Car", WheelName(Number), bKeep);
	const int32 Many = WheelsFound(Where);
	WheelStep = FMath::Clamp(Many - 1, 0, 3);
	if (Many == 4) Own(Where, "Car", "ShoppingCart", false); // the save has it already if all four wheels are in the save, see UProfile::Unlock
	return Many;
}

void AFinds::SetWheel(int32 Number, bool bFound)
{
	const FName Name = WheelName(Number);
	if (bFound) { Hidden.Remove(Name); Session.Add(Name); } else for (const FName N : { Name, FName("ShoppingCart") }) { Session.Remove(N); Hidden.Add(N); }
}

FVector AFinds::ReceiptAt() { return FromArt(-0.30, 2.06, 2.10); }

void AFinds::SetWheels(int32 Many)
{
	for (int32 i = 1; i <= 4; ++i)
	{
		const FName Name = WheelName(i);
		if (i <= Many) { Hidden.Remove(Name); Session.Add(Name); } else { Session.Remove(Name); Hidden.Add(Name); }
	}
	if (Many >= 4) { Hidden.Remove("ShoppingCart"); Session.Add("ShoppingCart"); } else { Session.Remove("ShoppingCart"); Hidden.Add("ShoppingCart"); }
}

void AFinds::MoveSecrets(float Dt)
{
	const ABuggyPawn* Car = Round->Car();
	const FVector C = Car->GetActorLocation();
	const double T = Now();
	// An unsaved find also unlocks it for the session. Skip both kinds of
	// ownership in reports, just like the wheel on a race course.
	const bool bPractice = Round->FromMoment();
	if (!bPractice) for (const FFindSpot& S : Spots)
	{
		if (S.Kind != "CartWheel" || HasWheel(Round, S.Number) || Round->GapToCar(S.At) > Num("CartWheelPickUp") * 100.f || FMath::Abs(C.Z - S.At.Z) > 350.) continue;
		WheelFoundAt = T; WheelFoundNumber = S.Number;
		const int32 Many = FoundWheel(Round, S.Number, Round->HasSetup());
		Sound2D(Many == 4 ? "CartFinished" : "CartWheel");
		Round->Fx()->Confetti(S.At + FVector(0, 0, 100), 60);
		if (Many == 4) Shout(CartWords, TEXT("It's beside the buggy, where you pick your car"));
		else Shout(TEXT("A shopping cart wheel"), FString::Printf(TEXT("%d of 4"), Many));
	}
	if (!bPractice && GnormanSpot != INDEX_NONE && !HasGnorman())
	{
		const FVector At = Spots[GnormanSpot].At;
		if (Round->GapToCar(At) < Num("GnormanPickUp") * 100.f && FMath::Abs(C.Z - At.Z) < 350.)
		{
			Own(Round, "Tower", "Gnorman", Round->HasSetup());
			GnormanFoundAt = T;
			Sound2D("SecretFound");
			Round->Fx()->Confetti(At + FVector(0, 0, 100), 60);
			Shout(TEXT("Gnorman"), TEXT("He comes along from the next round on"));
		}
	}
	// One wheel squeaks once per turn, and louder while it is dragged through a right bend.
	const FBuggyState& State = Car->GetState();
	if (Car->Model().Name != "ShoppingCart") return;
	Flutter += Dt * FMath::Clamp(float(State.Velocity.Size()) / 900.f, 0.f, 2.5f);
	if (!State.GroundedWheels) return;
	Rolled += FMath::Abs(State.ForwardSpeed) * Dt / (2.f * PI * 46.f);
	if (Rolled < 1.f) return;
	Rolled = FMath::Frac(Rolled);
	Sound("CartSqueak", C, Num("CartSqueak") * (State.SteerAngle > 4.f ? 1.f : 0.45f), FMath::GetMappedRangeValueClamped(FVector2f(200.f, 2000.f), FVector2f(0.9f, 1.2f), FMath::Abs(State.ForwardSpeed)));
}

void AFinds::DrawSecrets(FPropArt& Art)
{
	const float T = float(Now());
	// The cart's receipt never tears off. It flutters behind the handle, the faster the wilder.
	if (const ABuggyPawn* Car = Round->Car(); Car->Model().Name == "ShoppingCart")
		Put(Art, "Find_Receipt", FTransform(ReceiptAt()) * Car->GetBody()->GetComponentTransform(), "Flutter", Flutter, MemoReceipt, true);
	for (const FFindSpot& S : Spots)
	{
		if (S.Kind != "CartWheel") continue;
		const bool bGoing = S.Number == WheelFoundNumber && Since(WheelFoundAt) < 0.8f;
		if (!bGoing && HasWheel(Round, S.Number)) continue;
		const FTransform At(FPropArt::Facing(S.Yaw), S.At);
		if (bGoing) Put(Art, "Find_Lost_wheel", At, "Found", Since(WheelFoundAt), MemoCart); else Put(Art, "Find_Lost_wheel", At, "Wait", T, MemoCart, true);
		if (!Art.Has("Find_Lost_wheel")) Round->Fx()->Star(S.At + FVector(0, 0, 90), T * 120.f, 1.6f, false);
	}
}

// ---------------------------------------------------------------- tables

void AFinds::AddData(TMap<FName, FDataTableFile>& Files, TMap<FName, FTowerInfo>& Towers)
{
	// Not in the order of the towers, so the menus and the simulation don't give the secret away.
	if (const FDataTableFile* T = Files.Find("secret_towers")) for (const FDataRow& R : T->Rows)
	{
		FTowerInfo I;
		I.Name = FName(*R.Cells[0]); I.DisplayName = R.Text("DisplayName"); I.What = R.Text("What"); I.BuildXp = R.Int("BuildXp"); I.Health = R.Num("Health");
		Towers.Add(I.Name, I);
	}
	// A secret car starts as a copy of another one: every row about that car comes again under the new name. Rows of its own in cars.csv win.
	const FDataTableFile* Secret = Files.Find("secret_cars");
	const FDataTableFile* Cars = Files.Find("cars");
	if (!Secret || !Cars) return;
	for (const FDataRow& S : Secret->Rows)
	{
		const FName New(*S.Cells[0]), Like = S.Name("Like");
		if (Cars->Find(New)) continue;
		for (const TCHAR* Name : { TEXT("cars"), TEXT("car_extras"), TEXT("garage_upgrades"), TEXT("garage_stats") })
		{
			FDataTableFile* T = Files.Find(Name);
			if (!T) continue;
			const auto Write = [T](FDataRow& R, FName Column, const FString& To) { if (const int32* i = T->Columns.Find(Column); i && R.Cells.IsValidIndex(*i)) R.Cells[*i] = To; };
			const FName Whose = T->Columns.Contains("Car") ? "Car" : "Name";
			for (int32 i = 0, Usual = T->Rows.Num(); i < Usual; ++i)
			{
				if (T->Rows[i].Name(Whose) != Like) continue;
				FDataRow R = T->Rows[i];
				R.Cells[0] = R.Cells[0].Replace(*Like.ToString(), *New.ToString());
				Write(R, "Car", New.ToString()); Write(R, "DisplayName", S.Text("DisplayName")); Write(R, "UnlockCost", TEXT("0")); Write(R, "Ready", S.Text("Ready"));
				if (!S.Text("TrickWhat").IsEmpty()) Write(R, "TrickWhat", S.Text("TrickWhat"));
				T->ByName.Add(FName(*R.Cells[0]), T->Rows.Num());
				T->Rows.Add(MoveTemp(R));
			}
		}
	}
}

void AFinds::AddKinds(const ARoundGame* Game, TArray<FName>& Kinds)
{
	// Rounds without the menus are tests, and those always play with the same towers.
	if (!Game || !FGameData::Get().Tower("Gnorman")) return;
	if (Game->HasSetup() ? Owned(Game, "Tower", "Gnorman") : Session.Contains("Gnorman")) Kinds.AddUnique("Gnorman");
}
