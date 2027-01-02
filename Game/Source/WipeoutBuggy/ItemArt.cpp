// How the thrown items look: Grandpa and the goat, the springboard on the car, and the rope of floats that shows where a throw lands.
// The models come from art/road-items, art/angry-goat and art/springboard. Tools/bake_items.py puts them into items.json.
#include "Items.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "LootScreen.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	namespace Does { const FName Drop("Grandpa_Drop"), Sleep("Grandpa_Sleep"), Stir("Grandpa_Stir"), Wake("Grandpa_Wake"), Shout("Grandpa_Shout"), Fold("Grandpa_Fold"), Stomp("Grandpa_Stomp"), Leave("Goat_Leave"); }
	// The first ones go round, and the last ones belong to the springboard.
	constexpr const TCHAR* AllClips[] = { TEXT("Goat_Hold"), TEXT("Goat_Fly"), TEXT("Goat_Run"), TEXT("Goat_Mad"), TEXT("Grandpa_Sleep"), TEXT("Grandpa_Stir"), TEXT("Grandpa_Stomp"),
		TEXT("Goat_Land"), TEXT("Goat_Butt"), TEXT("Goat_Leave"), TEXT("Grandpa_Drop"), TEXT("Grandpa_Wake"), TEXT("Grandpa_Shout"), TEXT("Grandpa_Fold"),
		TEXT("Board_Out"), TEXT("Board_Bend"), TEXT("Board_Fling"), TEXT("Board_Flick"), TEXT("Board_Away") };
	constexpr int32 GoRound = 7, BoardFrom = 14, RimPoints = 56;
	// The item leaves the board on the 4th frame. The rings of the shout are 16.5 m wide.
	constexpr float Leaves = 3.f / 30.f, ShoutWide = 16.5f;
}

TConstArrayView<const TCHAR*> AItemThrower::Clips() { return AllClips; }

float AItemThrower::Seconds(FName Clip) const
{
	const FString N = Clip.ToString();
	return Art.Seconds(N.StartsWith(TEXT("Goat")) ? "Goat" : N.StartsWith(TEXT("Grandpa")) ? "Grandpa" : "Springboard", Clip);
}

// ---------------------------------------------------------------- the springboard

void AItemThrower::ReadBoard()
{
	BoardCar = Round->Car()->Model().Name;
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Cars = nullptr;
	const TSharedPtr<FJsonObject>* Mine = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/items.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("cars"), Cars)) return;
	if (!(*Cars)->TryGetObjectField(FLootScreen::Icon(BoardCar), Mine) && !(*Cars)->TryGetObjectField(TEXT("hero-buggy"), Mine)) return;
	// Blender's axes: Y is mirrored, and metres become centimetres.
	const TArray<TSharedPtr<FJsonValue>>& N = (*Mine)->GetArrayField(TEXT("at"));
	BoardSpot = FVector(N[0]->AsNumber(), -N[1]->AsNumber(), N[2]->AsNumber()) * 100.;
	BoardSize = (*Mine)->GetNumberField(TEXT("scale"));
	Bars = FName(*(*Mine)->GetStringField(TEXT("bars")));
	BarsWide = (*Mine)->GetNumberField(TEXT("bars_scale_x"));
}

void AItemThrower::MoveBoard(float Dt)
{
	if (BoardCar != Round->Car()->Model().Name) ReadBoard();
	BoardTime += Dt;
	const auto Go = [this](EBoard To) { Board = To; BoardTime = 0.f; if (To == EBoard::Out) Bend = 0.f; };
	switch (Board)
	{
	case EBoard::Folded:
		if (IsHeld()) { Go(EBoard::Out); Round->Noise2D("BoardOut"); }
		break;
	case EBoard::Out:
		if (BoardTime >= Seconds("Board_Out")) Go(EBoard::Bent);
		break;
	case EBoard::Bent:
	{
		if (!IsHeld()) { Go(EBoard::Away); Round->Noise2D("BoardAway"); break; }
		// The farther the ring, the deeper it bends.
		const float Want = bAiming ? FMath::Clamp((float)FVector::Dist2D(At, Round->Car()->GetActorLocation()) / FMath::Max(ReachOf(Held) * 100.f, 1.f), 0.f, 1.f) * BendMost : 0.f;
		Bend = FMath::FInterpTo(Bend, Want, Dt, 12.f);
		break;
	}
	case EBoard::Fling:
	case EBoard::Flick:
		if (BoardTime >= Seconds(Board == EBoard::Fling ? "Board_Fling" : "Board_Flick")) { Go(EBoard::Away); Round->Noise2D("BoardAway"); }
		break;
	case EBoard::Away:
		if (IsHeld()) { Go(EBoard::Out); Round->Noise2D("BoardOut"); }
		else if (BoardTime >= Seconds("Board_Away")) Go(EBoard::Folded);
		break;
	}
}

float AItemThrower::LetGo(bool bDrop)
{
	if (bDrop)
	{
		// The rest of the way out goes twice as fast.
		const float Out = Seconds("Board_Out"), Left = Board == EBoard::Bent ? 0.f : (Board == EBoard::Out ? FMath::Max(Out - BoardTime, 0.f) : Out) * .5f;
		Board = EBoard::Flick; BoardTime = -Left;
		return Left + Leaves;
	}
	// A board that's hardly bent starts a little later in the swing.
	const float Skip = (1.f - Bend) * Leaves * .5f;
	Board = EBoard::Fling; BoardTime = Skip;
	return Leaves - Skip;
}

FName AItemThrower::BoardClip(float& Time) const
{
	Time = BoardTime;
	if (TryClip > BoardFrom)
	{
		const FName Shown(AllClips[TryClip - 1]);
		Time = FMath::Fmod(TryClock, Seconds(Shown) + .4f);
		return Shown;
	}
	switch (Board)
	{
	case EBoard::Folded: Time = 0.f; return "Board_Out";
	case EBoard::Out: return "Board_Out";
	case EBoard::Bent:
		if (Bend > .98f) return "Board_Hold";
		Time = Bend * Seconds("Board_Bend"); return "Board_Bend";
	case EBoard::Fling: return "Board_Fling";
	case EBoard::Flick:
		if (BoardTime >= 0.f) return "Board_Flick";
		Time = Seconds("Board_Out") + 2.f * BoardTime; return "Board_Out";
	default: return "Board_Away";
	}
}

FTransform AItemThrower::BoardAt() const
{
	const ABuggyPawn* Car = Round->Car();
	FTransform Mount = FTransform(FQuat::Identity, BoardSpot, FVector(BoardSize)) * Car->GetBody()->GetComponentTransform();
	if (!bLevelBoard || !Car->Model().bBike) return Mount;
	// How far the picture of the bike leans about its long axis: below zero to the right. The body's X points to the left.
	const FQuat Seen = Car->Drawn().GetRotation(), In = Car->GetActorQuat().Inverse() * Seen;
	const double Lean = 2. * FMath::Atan2(In.W < 0. ? -In.X : In.X, FMath::Abs(In.W));
	if (Lean * BoardSpot.X > 0.) Mount.SetRotation(FQuat(Seen.RotateVector(FVector::ForwardVector), -Lean) * Mount.GetRotation());
	return Mount;
}

FTransform AItemThrower::Seat() const
{
	float Time;
	const FName Clip = BoardClip(Time);
	const FTransform S = Art.Spot("Springboard", "Item_Spot", Clip, Time) * BoardAt();
	return FTransform(S.GetRotation(), S.GetLocation(), FVector(HeldSize));
}

// ---------------------------------------------------------------- everything you see

void AItemThrower::DrawModel(int32 Slot, FName Clip, float Time, const FTransform& Where, FPropMemo* Memo, float Fade, bool bRings)
{
	if (Slot)
	{
		Art.Put("Goat", Where, Clip, Time, &Memo[0], Fade);
		if (Clip == Does::Leave) Art.Put("Goat_Thread", Where, Clip, Time, &Memo[1]);
		return;
	}
	Art.Put("Grandpa", Where, Clip, Time, &Memo[0], Fade);
	// The small parts are only drawn while they can be seen.
	const bool bAsleep = Clip == Does::Sleep || Clip == Does::Stir || Clip == Does::Drop;
	if (bAsleep || (Clip == Does::Wake && Time < 21.f / 30.f)) Art.Put("Grandpa_Paper", Where, Clip, Time, &Memo[1]);
	if (bAsleep || (Clip == Does::Wake && Time < 4.f / 30.f)) Art.Put("Grandpa_Zzz", Where, Clip, Time, &Memo[2]);
	if (Clip == Does::Stomp || (Clip == Does::Fold && Time > 26.f / 30.f)) Art.Put("Grandpa_Grumble", Where, Clip, Time, &Memo[3]);
	if (bRings && Clip == Does::Shout && Time > .6f)
	{
		// The rings end where the shout ends.
		FTransform Wide = Where;
		Wide.SetScale3D(Where.GetScale3D() * RingOf(0) / ShoutWide);
		Art.Put("Grandpa_Shout", Wide, Clip, Time, &Memo[4], Fade);
	}
}

float AItemThrower::PreviewFront() const
{
	const float Long = Seconds(Does::Shout), Time = FMath::Fmod(ArtClock * 1.15f, Long + .15f) - .6f;
	return Time < 0.f || Time > .6f ? -1.f : Time / .6f;
}

void AItemThrower::DrawPreview()
{
	const int32 Crew = CrewOf(Held);
	const float Yaw = ToCamera();
	const auto Put = [&](int32 k, const FVector2f& P, FName Clip, float Time, bool bRings) { DrawModel(Held, Clip, Time, FTransform(FPropArt::Facing(Yaw), FVector(P.X, P.Y, Height(P, At.Z)), FVector(Held ? GoatBig() : 1.f)), GhostMemo[k], .8f, bRings); };
	if (!Held)
	{
		// They shout again and again without a sound, and the rings run as far as the real ones will.
		const float Long = Seconds(Does::Shout), Time = FMath::Fmod(ArtClock * 1.15f, Long + .15f);
		for (int32 k = 0; k < Crew; ++k) Put(k, FVector2f(At.X, At.Y) + PlaceOf(k, Yaw), Does::Shout, FMath::Min(Time, Long - .01f), k == 0);
		return;
	}
	for (int32 k = 0; k < Crew; ++k)
	{
		const float A = k * 2.f * PI / FMath::Max(Crew - 1, 1);
		Put(k, FVector2f(At.X, At.Y) + (k ? FVector2f(FMath::Cos(A), FMath::Sin(A)) * 330.f : FVector2f::ZeroVector), "Goat_Mad", ArtClock + k * .4f, false);
	}
	// A star over everybody they go for first, and a trail of dots that runs there
	for (const int32 Id : Marked)
	{
		const FSurfer* S = Round->Crowd()->Find(Id);
		if (!S) continue;
		Art.Put("Goat_Star", FTransform(FPropArt::Facing(Yaw), S->Pos + FVector(0, 0, 270. + 25. * FMath::Sin(ArtClock * 7.f)), FVector(.8f)));
		const FVector2f From(At.X, At.Y), To = S->Flat();
		const float Far = FVector2f::Distance(From, To);
		if (Far < 200.f) continue;
		const FQuat Along = FRotationMatrix::MakeFromYZ(FVector(To.X - From.X, To.Y - From.Y, 0.), FVector::UpVector).ToQuat();
		// At most 24 of them, however far away he is
		const float Gap = FMath::Max(180.f, Far / 24.f);
		float Z = At.Z;
		for (float D = FMath::Fmod(ArtClock * 600.f, Gap); D < Far; D += Gap)
		{
			const FVector2f P = FMath::Lerp(From, To, D / Far);
			Z = Height(P, Z);
			Art.Put("Aim_Float_White", FTransform(Along, FVector(P.X, P.Y, Z + 25.f), FVector(FloatSize)));
		}
	}
}

void AItemThrower::DrawAim()
{
	const bool bNo = bBlocked || bAlwaysRed;
	const FName Plain = bNo ? "Aim_Float_No" : "Aim_Float", Fourth = bNo ? "Aim_Float_No" : "Aim_Float_White";
	const FVector Big(FloatSize), From = Hand();
	const float Run = ArtClock * FloatSpeed * 100.f;
	const auto Along = [](const FVector& D) { return FRotationMatrix::MakeFromYZ(D, FVector::UpVector).ToQuat(); };
	// The way through the air, starting a little behind the board. The floats run toward the goal.
	const float Arch = ArchTo(At), Gap = FMath::Max(70.f * FloatGap, 20.f);
	const auto Way = [&](float A) { return FMath::Lerp(From, At, A) + FVector(0, 0, Arch * 4.f * A * (1.f - A)); };
	constexpr int32 Parts = 48;
	float Done = 0.f, Next = FMath::Fmod(Run, Gap * 4.f) - Gap * 4.f;
	int32 Number = 0;
	FVector Last = Way(0.f);
	for (int32 i = 1; i <= Parts; ++i)
	{
		const FVector Here = Way((float)i / Parts);
		const float Long = FVector::Dist(Last, Here);
		for (; Next <= Done + Long; Next += Gap, ++Number)
			if (Next > 100.f && Long > 1.f) Art.Put(Number % 4 ? Plain : Fourth, FTransform(Along(Here - Last), FMath::Lerp(Last, Here, (Next - Done) / Long), Big));
		Done += Long; Last = Here;
	}
	// The ring on the ground, also on a slope
	const float R = FMath::Max(RingOf(Held) * 100.f, 50.f), Step = 2.f * PI / (4 * FMath::Max(FMath::RoundToInt(2.f * PI * R / FMath::Max(55.f * FloatGap, 20.f) / 4.f), 1));
	float High[RimPoints + 1];
	for (int32 k = 0; k < RimPoints; ++k)
	{
		const float A = k * 2.f * PI / RimPoints;
		High[k] = FMath::Clamp(Height(FVector2f(At.X, At.Y) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R, At.Z), At.Z - .5f * R, At.Z + .5f * R);
	}
	High[RimPoints] = High[0];
	const float Turned = FMath::Fmod(Run * .5f / R, Step * 4.f);
	for (int32 k = 0, N = FMath::RoundToInt(2.f * PI / Step); k < N; ++k)
	{
		const float A = FMath::Fmod(k * Step + Turned, 2.f * PI), X = A / (2.f * PI) * RimPoints;
		const int32 J = FMath::Clamp(FMath::FloorToInt(X), 0, RimPoints - 1);
		const float Rise = (High[J + 1] - High[J]) / (2.f * PI * R / RimPoints);
		const FVector Way2(-FMath::Sin(A), FMath::Cos(A), Rise);
		Art.Put(k % 4 ? Plain : Fourth, FTransform(Along(Way2), FVector(At.X + FMath::Cos(A) * R, At.Y + FMath::Sin(A) * R, FMath::Lerp(High[J], High[J + 1], X - J) + 17.f * FloatSize), Big));
	}
	const FTransform Middle(FPropArt::Facing(ToCamera()), At + FVector(0, 0, 14));
	Art.Put(bNo ? "Aim_Mark_No" : "Aim_Mark", Middle);
	if (!bNo && ColumnTall > 0.f) Art.Put("Aim_Column", FTransform(Middle.GetRotation(), Middle.GetLocation(), FVector(1, 1, ColumnTall / 6.f)));
}

void AItemThrower::DrawTry(float Dt)
{
	if (TryClip != WasTry) { WasTry = TryClip; TryClock = 0.f; }
	TryClock += Dt;
	if (TryClip <= 0 || TryClip > BoardFrom) return;
	const FString Name = AllClips[TryClip - 1];
	const FName Clip(*Name);
	const FVector Car = Round->Car()->GetActorLocation(), Spot = Car + Round->Car()->GetActorForwardVector().GetSafeNormal2D() * 900.;
	const float Time = TryClip <= GoRound ? TryClock : FMath::Fmod(TryClock, Seconds(Clip) + .4f);
	DrawModel(Name.StartsWith(TEXT("Goat")) ? 1 : 0, Clip, Time, FTransform(FPropArt::Facing(ToCamera()), FVector(Spot.X, Spot.Y, Height(FVector2f(Spot.X, Spot.Y), Car.Z))), TryMemo);
}

void AItemThrower::Hum()
{
	const auto Set = [this](FName Loop, float Loud) { float& L = Loops.FindOrAdd(Loop); L = FMath::Max(L, Loud); };
	for (TPair<FName, float>& L : Loops) L.Value = 0.f;
	Set("goat_waits_loop", IsHeld() && Held == 1 ? 1.f : 0.f);
	Set("board_bends_loop", Board == EBoard::Bent ? Bend : 0.f);
	const FVector Car = Round->Car()->GetActorLocation();
	for (const FThrown& B : Flying)
	{
		if (!B.bUsed) continue;
		const float Near = FMath::Square(FMath::Clamp(1.f - (float)FVector::Dist(Car, B.At) / 6000.f, 0.f, 1.f));
		if (B.Clip == Does::Sleep || B.Clip == Does::Stir) Set("grandpa_sleeps_loop", Near);
		if (B.Clip == Does::Stomp) Set("grandpa_stomps_loop", Near);
		if (B.bDown && B.Act == EAct2::Run) Set("goat_run_loop", Near);
	}
}

void AItemThrower::Draw(float Dt)
{
	if (!Round || !Round->Car()) return;
	const bool bStill = GetWorld()->IsPaused();
	if (!bStill) ArtClock += Dt;
	if (BoardCar.IsNone()) ReadBoard();
	Hum();
	Art.Begin();
	if (bInGame && bBoard && !AArsenal::bHideParts)
	{
		float Time;
		const FName Clip = BoardClip(Time);
		const FTransform Where = BoardAt();
		Art.Put("Springboard", Where, Clip, Time, &BoardMemo);
		Art.Put(Bars, FTransform(FQuat::Identity, FVector::ZeroVector, FVector(BarsWide, 1, 1)) * Where, NAME_None, 0.f, &BarsMemo);
	}
	if (IsHeld()) DrawModel(Held, Held ? FName("Goat_Hold") : Does::Sleep, ArtClock, Seat(), HeldMemo);
	if (IsAiming() && HasFloats()) DrawAim();
	if (IsAiming() && bPreview && !bBlocked) DrawPreview();
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip();
	const FViewCull* View = bPhoneOff ? &FViewCull::Current(GetWorld()) : nullptr;
	if (View && !View->bValid) View = nullptr;
	for (FThrown& B : Flying)
	{
		if (!B.bUsed || B.Clip.IsNone()) continue;
		if (View && !View->InViewOrShadow(B.At, 1100.f, 500.f)) continue;
		// On the board it moves with the car, in the air it turns to the camera, and on the ground it goes its own way.
		FTransform Where(FPropArt::Facing(B.Yaw), B.At, FVector(B.Size * (B.Slot ? GoatBig() : 1.f)));
		if (!B.bDown && B.T < 0.f) Where = Seat();
		else if (!B.bDown) Where.SetRotation(FQuat::Slerp(B.Turn, Where.GetRotation(), FMath::Min(B.T * 3.f, 1.f)));
		DrawModel(B.Slot, B.Clip, B.Time, Where, B.Memo[0]);
		// Grandpa's friends come out of the same throw: they spread on the way and do everything he does, each a blink later.
		const float Apart = B.bDown ? 1.f : FMath::SmoothStep(.15f, 1.f, B.T);
		if (Apart > 0.f) for (int32 k = 1; k < B.Crew; ++k)
		{
			const FVector2f To = PlaceOf(k, B.Stands) * Apart, P(B.At.X + To.X, B.At.Y + To.Y);
			const bool bLoops = B.Clip == Does::Sleep || B.Clip == Does::Stir || B.Clip == Does::Stomp;
			DrawModel(0, B.Clip, bLoops ? B.Time + .37f * k : FMath::Max(B.Time - .05f * k, 0.f), FTransform(Where.GetRotation(), FVector(P.X, P.Y, B.bDown ? Height(P, B.At.Z) : B.At.Z), Where.GetScale3D()), B.Memo[k], 1.f, false);
		}
		// Among eight hundred people of his size, this is what you see first. It lies on the ground, so it covers nothing.
		if (bGoatMark && B.Slot && B.bDown && B.Act != EAct2::Leave && B.Act != EAct2::Dummy) Art.Put("Aim_Mark", FTransform(FPropArt::Facing(ToCamera()), B.At + FVector(0, 0, 16), FVector(1.5f * GoatBig(), 1.5f * GoatBig(), 1.f)));
		if (B.StarAge < .35f) Art.Put("Goat_Star", FTransform(FPropArt::Facing(ToCamera()), B.StarAt, FVector(FMath::Lerp(.3f, 1.4f, FMath::Min(B.StarAge * 15.f, 1.f)) * GoatBig())));
	}
	DrawTry(bStill ? 0.f : Dt);
	Art.End();
}
