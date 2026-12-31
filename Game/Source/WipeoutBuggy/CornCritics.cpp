// Crop circles: whoever drives one gets a visit from three critics in a saucer. The rules are in docs/next-maps/corn.md, the finder is CropCircle.h, the numbers are in data/map_tricks.csv, the models in art/map-corn/pieces.
#include "CornCritics.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "MapTables.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"
#include "TankHats.h"

namespace CriticFacts
{
	const TCHAR* Corn = TEXT("Corn");
	const FMapValue On(Corn, TEXT("Circles")), Least(Corn, TEXT("CircleLeast")), Most(Corn, TEXT("CircleMost")), Strict(Corn, TEXT("CircleStrict")), Takes(Corn, TEXT("CircleTakes")), TakesShare(Corn, TEXT("CircleShare")), Xp(Corn, TEXT("CircleXp")),
		Front(Corn, TEXT("CriticsFront")), FrontFar(Corn, TEXT("CriticsFar")), FrontHigh(Corn, TEXT("CriticsHigh")), FrontSide(Corn, TEXT("CriticsSide")), Reads(Corn, TEXT("CriticsReads"));
	const FLinearColor Beam(.55f, 1.f, .7f), Lamp(1.f, .9f, .3f), Steel(.42f, .5f, .75f), Card(1.f, .95f, .8f);
	/** Seconds after the circle is closed: they are there, they hold up their cards, the verdict is read, they fly back over the circle, they are above it, the last guest may start, they leave, they are gone. */
	constexpr float There = 1.5f, Cards = 2.4f, Verdict = 4.4f, Back = 6.6f, Above = 7.8f, LastUp = 9.4f, Leaves = 11.2f, Gone = 12.8f;
	/** How long somebody's way up takes, and how high the saucer hangs, in cm. */
	constexpr float Rises = 1.4f, High = 1900.f;
	/** The cards are this much bigger than their model, so a driver can read them. */
	constexpr float CardSize = 1.4f;
	float Smooth(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
}

void FCornCritics::Drive(ARoundGame& Game, const FVector2f& Where, bool bCorn, bool bDown)
{
	using namespace CriticFacts;
	if (Game.GetPhase() != ERoundPhase::Fighting || !On.On() || bHere || Seen == Game.Wave() || !bDown) { Finder.Clear(); return; }
	Finder.Least = Least; Finder.Most = Most; Finder.Strict = Strict;
	FCropLoop New;
	if (!Finder.Drive(Where.X / 100.f, Where.Y / 100.f, bCorn, New)) return;
	// Around Big Brenda it's her own trick: they try to take her.
	for (const FSurfer* S : Game.Crowd()->Gather(FVector2f(New.X, New.Y) * 100.f, New.Radius * 100.f)) if (S->Info->bBoss) return;
	Seen = Game.Wave();
	// A wave can finish and be saved while the critics are still flying in.
	// Drop the stars once, when the circle closes, before that checkpoint.
	Best = FMath::Max(Best, New.Score);
	Paid = FMath::RoundToInt(Xp * New.Score);
	SmallNew::Pay(Game, Paid);
	FTankHats::Best("CircleScore", New.Score);
	Come(Game, MoveTemp(New));
}

void FCornCritics::Call(ARoundGame& Game, int32 Score)
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car || (bHere && !bCalled)) return;
	Stop(Game);
	FCropLoop New;
	New.X = Car->GetActorLocation().X / 100.f; New.Y = Car->GetActorLocation().Y / 100.f; New.Radius = 17.f; New.Score = FMath::Clamp(Score, 1, 10);
	for (int32 i = 0; i < 100; ++i) New.Rim.push_back({ New.X + 17.f * FMath::Cos(i * UE_TWO_PI / 100.f), New.Y + 17.f * FMath::Sin(i * UE_TWO_PI / 100.f) });
	Come(Game, MoveTemp(New));
	bCalled = true;
}

void FCornCritics::Come(ARoundGame& Game, FCropLoop&& What)
{
	using namespace CriticFacts;
	Loop = MoveTemp(What);
	const ABuggyPawn* Car = Game.Car();
	const FVector2f Flat(Loop.X * 100.f, Loop.Y * 100.f);
	Middle = SmallNew::OnGround(Game, Flat, Car ? Car->GetActorLocation().Z : 0.);
	Yaw = Car ? SmallNew::YawOf(FVector2f(Car->GetActorLocation().X, Car->GetActorLocation().Y) - Flat) : 0.f;
	From = Middle + FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw + 180.f)).RotateVector(FVector(9000, 0, 5500));
	At = From; Age = Lean = 0.f;
	if (Car)
	{
		Ahead = Car->CameraPlace().Rotator().Yaw; Floor = Car->GetActorLocation().Z; Lift = FrontHigh * 100.f;
		// On the side of the picture where the circle is, so the road ahead stays free.
		const FVector D = Middle - Car->GetActorLocation(), F = FRotator(0, Ahead, 0).Vector();
		Side = F.X * D.Y - F.Y * D.X < 0. ? -1.f : 1.f;
	} Guests.Reset(); bHere = true; bScored = bCalled = false;
	Memo = FPropMemo(); for (FPropMemo& M : CardMemo) M = FPropMemo();
	// The enthusiast likes everything a little more, and the strict one likes nothing. A ten is a ten for all of them.
	const int32 S = Loop.Score;
	Marks[0] = S; Marks[1] = FMath::Min(S + 1, 10); Marks[2] = S == 10 ? 10 : FMath::Max(S - 1, 1);
	MapSaucer.Hide(Game);
	Game.Noise("CowUfo", Middle + FVector(0, 0, 1500));
}

FTransform FCornCritics::Place() const
{
	// The front leans down towards the car, so you can see who sits there.
	return FTransform(FPropArt::Facing(Yaw) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-Lean)), At);
}

/** Whoever they take: the ones closest to the middle, as many as the score is worth, and never more than a share of the wave. */
void FCornCritics::Pick(ARoundGame& Game)
{
	using namespace CriticFacts;
	int32 Many = FMath::CeilToInt(Takes * Loop.Score / 10.f);
	Many = FMath::Min(Many, FMath::FloorToInt(Game.SurfersInWave() * TakesShare / 100.f));
	const FVector2f Flat(Middle.X, Middle.Y);
	TArray<FSurfer*> List = Game.Crowd()->Gather(Flat, Loop.Radius * 100.f);
	List.RemoveAll([](const FSurfer* S)
	{
		// IsNormal also lets through ground specials such as the breaker and carrier.
		// Only Kind=Basic in enemies.csv can go with the critics.
		static const FName Basic("Surfer"), Noodles("SurferNoodles"), Kitchen("SurferKitchen");
		const FName Name = S->Info->Name;
		return S->bChestCarrier || (Name != Basic && Name != Noodles && Name != Kitchen) || !SmallTools::IsNormal(*S) || !SmallTools::IsFree(*S);
	});
	List.Sort([&](const FSurfer& A, const FSurfer& B) { return FVector2f::DistSquared(A.Flat(), Flat) < FVector2f::DistSquared(B.Flat(), Flat); });
	if (List.Num() > Many) List.SetNum(FMath::Max(Many, 0));
	for (int32 i = 0; i < List.Num(); ++i)
	{
		FSurfer& S = *List[i];
		// They wait in their bubbles until the saucer is back above them.
		const float Starts = Above + (LastUp - Above) * i / FMath::Max(List.Num(), 1);
		if (!Game.Crowd()->Hold(S, Starts - Age + Rises + 1.f, ESurferClip::Bubble, true)) continue;
		Guests.Add({ S.Id, Starts, S.Size, S.Pos, false });
	}
}

/** A place in the driver's picture: ahead of the car, beside where the camera looks. It follows the car exactly, and turns and climbs gently. */
FVector FCornCritics::InFront(ARoundGame& Game, float Dt)
{
	using namespace CriticFacts;
	const ABuggyPawn* Car = Game.Car();
	const FVector P = Car->GetActorLocation();
	const float Soft = FMath::Min(Dt * 3.f, 1.f), Turns = FMath::Min(Dt * 6.f, 1.f);
	const FTransform Eye = Car->CameraPlace();
	const FRotator Looks = Eye.Rotator();
	Ahead += FMath::FindDeltaAngleDegrees(Ahead, (float)Looks.Yaw) * Turns;
	const FVector Spot = P + FRotator(0, Ahead + FrontSide * Side, 0).Vector() * (FrontFar * 100.);
	// Up a slope it has to clear the hill, too.
	Floor += (float(FMath::Max(SmallNew::OnGround(Game, FVector2f(Spot.X, Spot.Y), P.Z).Z, P.Z)) - Floor) * Soft;
	// The camera looks down on the car, so the picture ends not far above the horizon. Their heads, 6.5 m up, stay inside it.
	const float HalfTall = FMath::RadiansToDegrees(FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Car->CameraFov() * .5f)) * 9.f / 16.f));
	const float Top = float(Eye.GetLocation().Z + FVector::Dist2D(Eye.GetLocation(), Spot) * FMath::Tan(FMath::DegreesToRadians(Looks.Pitch + HalfTall * .9f))) - 650.f - Floor;
	Lift += (FMath::Clamp(Top, FMath::Min(200.f, FrontHigh * 100.f), FrontHigh * 100.f) - Lift) * Soft;
	return FVector(Spot.X, Spot.Y, Floor + Lift);
}

void FCornCritics::Step(ARoundGame& Game, float Dt)
{
	using namespace CriticFacts;
	if (!bHere) return;
	const float Was = Age;
	Age += Dt;
	const FVector Bob(0, 0, 45. * FMath::Sin(Age * 2.1)), Over = Middle + FVector(0, 0, High) + Bob;
	const FVector Shows = Front.On() && Game.Car() && Age < Above ? InFront(Game, Dt) + Bob : Over;
	// In a high arc, there and back, because the car is usually right in the way.
	const auto Arc = [](float T) { return FVector(0, 0, 1600. * FMath::Sin(UE_DOUBLE_PI * T)); };
	const float In = Smooth(Age / There), Home = Smooth((Age - Back) / (Above - Back));
	if (Age < Back) At = FMath::Lerp(From, Shows, (double)In) + (Front.On() ? Arc(In) : FVector::ZeroVector);
	else if (Age < Leaves) At = FMath::Lerp(Shows, Over, (double)Home) + (Front.On() ? Arc(Home) : FVector::ZeroVector);
	else At = FMath::Lerp(Over, From, (double)FMath::Square(FMath::Clamp((Age - Leaves) / (Gone - Leaves), 0.f, 1.f)));
	// High above the circle they lean over a lot to be seen. Beside the car they're at eye level.
	const float Far = Front.On() ? 1.f - Smooth((Age - Back) / (Above - Back)) : 0.f;
	Lean = FMath::Lerp(24.f, 8.f, Far) * Smooth((Age - There * .6f) / 1.f) * (1.f - Smooth((Age - Leaves + .5f) / .6f));
	if (const ABuggyPawn* Car = Game.Car())
	{
		const FVector D = Car->GetActorLocation() - At;
		if (D.SizeSquared2D() > FMath::Square(300.)) Yaw += FMath::FindDeltaAngleDegrees(Yaw, SmallNew::YawOf(FVector2f(D.X, D.Y))) * FMath::Min(Dt * 5.f, 1.f);
	}
	// One bell for each card.
	for (int32 i = 0; i < 3; ++i) if (const float T = Cards + .35f + (i == 0 ? 0.f : i == 1 ? .8f : 1.45f); Was < T && Age >= T) Game.Noise("BumperBell", At);
	if (!bScored && Age >= Verdict)
	{
		bScored = true;
		const int32 S = Loop.Score;
		static const TCHAR* Words[] = { TEXT("Is that a potato?"), TEXT("They've seen eggs rounder than this"), TEXT("Sigh."), TEXT("Brave. Not round, but brave"), TEXT("They'd hang it in the hallway"), TEXT("Quite round, for a car"), TEXT("Bold strokes!"), TEXT("They're taking notes"), TEXT("One of them is crying"), TEXT("A MASTERPIECE!") };
		const FString Line = bCalled ? FString(Words[S - 1]) : FString::Printf(TEXT("%s +%d XP"), Words[S - 1], Paid);
		SmallTools::Shout(Game, *FString::Printf(TEXT("%d OUT OF 10"), S), Line);
		Game.News.LongTrick = Game.News.Trick; Game.News.LongStays = Reads;
		// A bad circle counts as well, but they sigh.
		Game.Noise(S >= 5 ? "TsunamiCheer" : "PianoBreath", At);
		if (S >= 8) Game.Fx()->Burst(At, 50, 1.6f, Lamp, Beam, 1.5f);
		if (!bCalled && Game.GetPhase() == ERoundPhase::Fighting && Game.Wave() == Seen) Pick(Game);
	}
	ACrowd& Crowd = *Game.Crowd();
	for (int32 i = Guests.Num() - 1; i >= 0; --i)
	{
		FGuest& G = Guests[i];
		FSurfer* S = Crowd.Find(G.Id);
		if (!S || S->Mood != ESurferMood::Held) { if (S) S->Size = G.Size; Guests.RemoveAtSwap(i); continue; }
		const float T = (Age - G.Starts) / Rises;
		if (T <= 0.f) { S->Pos = G.From + FVector(0, 0, 12. + 12. * FMath::Sin(Age * 9.f + G.Id)); continue; }
		const FVector Hatch = At - FVector(0, 0, 200);
		S->Pos = FMath::Lerp(G.From, Hatch, (double)(T * T));
		S->Yaw += Dt * 360.f;
		S->Size = G.Size * FMath::Lerp(1.f, .35f, Smooth((T - .6f) / .4f));
		if (T < 1.f) continue;
		// Gone as a souvenir: nobody gets XP for them, the score has paid already.
		Crowd.Leave(*S, 0.f);
		Game.Noise("CowBack", Hatch, .35f, 1.4f);
		Guests.RemoveAtSwap(i);
	}
	if (Age >= Gone) Stop(Game);
}

void FCornCritics::Stop(ARoundGame& Game)
{
	if (Game.Crowd()) for (const FGuest& G : Guests) if (FSurfer* S = Game.Crowd()->Find(G.Id)) { S->Size = G.Size; if (S->Mood == ESurferMood::Held) Game.Crowd()->LetGo(*S, FVector(0, 0, 100)); }
	Guests.Reset();
	if (bHere) MapSaucer.Show();
	bHere = false;
	Finder.Clear();
}

FName FCornCritics::CardName(int32 Score)
{
	static const FName Names[] = { "Critics_Card_1", "Critics_Card_2", "Critics_Card_3", "Critics_Card_4", "Critics_Card_5",
		"Critics_Card_6", "Critics_Card_7", "Critics_Card_8", "Critics_Card_9", "Critics_Card_10" };
	return Names[FMath::Clamp(Score, 1, 10) - 1];
}

void FCornCritics::Draw(ARoundGame& Game, FPropArt& Art, bool bReal, TFunctionRef<void(const FVector&, const FVector&, const FLinearColor&, bool)> Plain)
{
	using namespace CriticFacts;
	if (!bHere) return;
	const float Lit = Smooth(Age / .8f) * (1.f - Smooth((Age - Leaves) / .6f)), R = Loop.Radius * 100.f;
	// The circle lights up, and so does the way you drove.
	Game.Fx()->Disc(Middle + FVector(0, 0, 60), R * Smooth(Age / .8f), Beam, .24f * Lit);
	// The beam only shines while they hang above the circle.
	const float Over = 1.f - Smooth(float(FVector::Dist2D(At, Middle)) / 900.f);
	if (Over * Lit > .02f) Game.Fx()->LightBeam(At - FVector(0, 0, 150), Middle, R * 1.7f, Beam, Over * Lit, .13f * Over * Lit);
	const FTransform Here = Place();
	const bool bUp = Age >= Cards;
	const float Shown = Age - Cards, Long = bReal ? Art.Seconds("Critics", "Critics_Score") : 2.6f;
	const FName Clip = !bUp ? FName("Critics_Look") : Shown < Long ? FName("Critics_Score") : FName("Critics_Hold");
	const float Time = !bUp ? Age : Shown < Long ? Shown : Shown - Long;
	if (bReal)
	{
		Art.Put("Critics", Here, Clip, Time, &Memo);
		if (!bUp) return;
		for (int32 i = 0; i < 3; ++i)
		{
			static const FName Spots[] = { "card_A", "card_B", "card_C" };
			// Each card is pulled out from under the desk just before its pen goes up.
			const float Out = Smooth((Shown - (i == 0 ? .05f : i == 1 ? .85f : 1.5f)) / .2f);
			if (Out <= .01f) continue;
			// B sits in the middle and says the score itself.
			const int32 Score = Marks[i == 1 ? 0 : i == 0 ? 1 : 2];
			const FName Piece = CardName(Score);
			FTransform T = Art.Spot("Critics", Spots[i], Clip, Time);
			T.SetScale3D(FVector(Out * CardSize));
			if (Art.IsHere(Piece)) Art.Put(Piece, T * Here, NAME_None, 0.f, &CardMemo[i]);
			else Plain((T * Here).GetLocation(), FVector(120, 30, 100 + 10 * Score) * Out * CardSize, Card, false);
		}
		return;
	}
	Plain(At, FVector(1800, 1800, 330), Steel, true);
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector Seat = Here.TransformPosition(FVector((i - 1) * 360., 520., 330.));
		Plain(Seat, FVector(230, 230, 300), Beam, true);
		if (bUp && Shown > (i == 0 ? .2f : i == 1 ? 1.f : 1.6f)) Plain(Seat + FVector(0, 0, 300), FVector(40, 40, 200) + FVector(150) * (Marks[i == 1 ? 0 : i == 0 ? 1 : 2] / 10.f), Card, false);
	}
}

// ---------------------------------------------------------------- the map's own saucer

struct FMapSaucer::FHidden
{
	TWeakObjectPtr<UWorld> World;
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Hidden;
	TWeakObjectPtr<UInstancedStaticMeshComponent> BeamedIn;
	int32 Beamed = INDEX_NONE;
	FTransform BeamedWas;
	void Hide(const ARoundGame& Game);
	void Show();
};

void FMapSaucer::Hide(const ARoundGame& Game)
{
	Show();
	if (Game.MapName() != "Corn") return;
	// Return to Sender and the critics can overlap. Only the last one to leave
	// should bring the map's saucer, beam and cow back.
	static TArray<TWeakPtr<FHidden>> Visits;
	Visits.RemoveAll([](const TWeakPtr<FHidden>& V) { return !V.IsValid(); });
	for (const TWeakPtr<FHidden>& V : Visits)
		if (TSharedPtr<FHidden> Existing = V.Pin(); Existing && Existing->World.Get() == Game.GetWorld())
		{
			State = Existing;
			return;
		}
	State = MakeShared<FHidden>();
	Visits.Add(State.ToWeakPtr());
	State->World = Game.GetWorld();
	State->Hide(Game);
}

void FMapSaucer::Show()
{
	if (State && State.IsUnique()) State->Show();
	State.Reset();
}

void FMapSaucer::FHidden::Hide(const ARoundGame& Game)
{
	UInstancedStaticMeshComponent* Herd = nullptr;
	FVector Saucer = FVector::ZeroVector;
	bool bSaucer = false;
	for (TActorIterator<AArtInstances> It(Game.GetWorld()); It; ++It)
	{
		TInlineComponentArray<UStaticMeshComponent*> Pieces(*It);
		for (UStaticMeshComponent* C : Pieces)
		{
			if (!C->GetStaticMesh() || !C->IsVisible()) continue;
			const FString Name = C->GetStaticMesh()->GetName();
			if (Name != TEXT("UFO") && Name != TEXT("UFO_light") && Name != TEXT("Cow")) continue;
			if (Name == TEXT("UFO")) { Saucer = C->Bounds.Origin; bSaucer = true; }
			// The herd in the field stays.
			if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C); Many && Many->GetInstanceCount() > 1) { if (Name == TEXT("Cow")) Herd = Many; continue; }
			C->SetVisibility(false);
			Hidden.Add(C);
		}
	}
	if (!Herd || !bSaucer) return;
	// All but the one the map's saucer has in its beam: the cow closest to it that hangs in the air. She shrinks to nothing until the saucer is back.
	double Nearest = FMath::Square(1500.);
	for (int32 i = 0; i < Herd->GetInstanceCount(); ++i)
	{
		FTransform T;
		if (!Herd->GetInstanceTransform(i, T, true)) continue;
		const FVector P = T.GetLocation();
		const double Far = FVector::DistSquared2D(P, Saucer);
		if (Far >= Nearest || P.Z < SmallNew::OnGround(Game, FVector2f(P.X, P.Y), P.Z).Z + 200.) continue;
		Nearest = Far; Beamed = i; BeamedWas = T;
	}
	if (Beamed == INDEX_NONE) return;
	BeamedIn = Herd;
	FTransform Gone = BeamedWas;
	Gone.SetScale3D(FVector(0.001));
	Herd->UpdateInstanceTransform(Beamed, Gone, true, FInstancePool::bRebuild, true);
}

void FMapSaucer::FHidden::Show()
{
	for (const TWeakObjectPtr<UStaticMeshComponent>& C : Hidden) if (C.IsValid()) C->SetVisibility(true);
	Hidden.Reset();
	if (BeamedIn.IsValid() && Beamed < BeamedIn->GetInstanceCount()) BeamedIn->UpdateInstanceTransform(Beamed, BeamedWas, true, FInstancePool::bRebuild, true);
	BeamedIn.Reset();
	Beamed = INDEX_NONE;
}
