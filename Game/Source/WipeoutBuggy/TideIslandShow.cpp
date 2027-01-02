// What the islands do by themselves, in the world: see TideEvents.cpp for the rules.
#include "TideIslandShow.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "RoundGame.h"
#include "SoundBoard.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideLand.h"
#include "TideMoreIslands.h"
#include "TideShape.h"
#include "TideSound.h"
#include "TunePanel.h"

using Tide::Happens;

namespace TideIslandShowLocal
{
	const FLinearColor Red(1.f, .1f, .06f), Blue(.05f, .45f, .95f), Cream(1.f, .93f, .8f), Dust(.86f, .56f, .3f), Snow(.9f, .95f, 1.f);
	/** Where something is after so much of a path, and which way it goes. */
	Tide::Point Along(const std::vector<Tide::Point>& Way, float Gone, FVector2D* Turn = nullptr)
	{
		size_t I = 1;
		for (; I + 1 < Way.size() && Gone > Tide::Distance(Way[I-1], Way[I]); ++I) Gone -= Tide::Distance(Way[I-1], Way[I]);
		const Tide::Point D = Way[I] - Way[I-1]; const float L = FMath::Max(Tide::Distance(Way[I-1], Way[I]), 1.f);
		if (Turn) *Turn = FVector2D(-D.Y / L, D.X / L);
		return Way[I-1] + D * (Gone / L);
	}
	float Spread(int32 I, float Most, float Least) { return FMath::Lerp(Least, Most, FMath::Frac(I * .437f)); }
	float Long(const std::vector<Tide::Point>& Way) { float L = 0; for (size_t I = 1; I < Way.size(); ++I) L += Tide::Distance(Way[I-1], Way[I]); return L; }
}

ATideIslandShow::ATideIslandShow()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

ATideLand* ATideIslandShow::Land() const { return Cast<ATideLand>(GetOwner()); }
FVector ATideIslandShow::Place(Tide::Point P, float Up) const { return FVector(ATideLand::ToWorld({ P.X, P.Y }), FMath::Max(Land()->Height({ P.X, P.Y }), ATideLand::Level) + Up * 100.f); }
void ATideIslandShow::Noise(FName Sound, float Volume, float Pitch) { if (FTideSound::Ears && Volume > 0.f) FTideSound::Ears->Play(Sound, nullptr, Volume * FTideSound::Islands, Pitch); }

void ATideIslandShow::Piece(FName Key, const TCHAR* Name, const FVector& At, const FRotator& Turn, const FVector& Size)
{
	FPiece& P = Pieces.FindOrAdd(Key);
	if (!P.Mesh)
	{
		UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), Name, *FPaths::GetCleanFilename(Name))).TryLoad());
		if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), Name); return; }
		P.Mesh = NewObject<UInstancedStaticMeshComponent>(this);
		P.Mesh->SetupAttachment(RootComponent);
		P.Mesh->SetStaticMesh(Mesh);
		P.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		P.Mesh->SetCanEverAffectNavigation(false);
		P.Mesh->SetNumCustomDataFloats(4);
		P.Mesh->RegisterComponent();
		// The weapons' models bend on the graphics card and want to know which frame they show and that they aren't see-through.
		P.Mesh->AddInstance(FTransform::Identity);
		ATideLand::Pose(*P.Mesh, 0, FPaths::GetCleanFilename(Name));
		Kept.Add(P.Mesh);
	}
	P.Seen = Frame;
	P.Mesh->SetWorldTransform(FTransform(Turn, At, Size));
	P.Mesh->SetVisibility(true);
}

FString ATideIslandShow::Notice(const FTideBoard& B)
{
	const Tide::Match& G = B.Game; const Tide::Event& E = Tide::Events[G.Map];
	if (B.bSetup || G.Finished()) return {};
	if (G.State == Tide::Phase::Ready)
	{
		if (!G.Stirs(G.Wave + 1)) return {};
		if (E.What == Happens::Ferry) return G.Chosen(G.Wave + 1) == 0 ? TEXT("The ferry docks at the far pier. Everybody gets off there!") : TEXT("The ferry docks at the near pier. Everybody gets off there!");
		if (E.What == Happens::Lemonade) return G.Chosen(G.Wave + 1) == 0 ? TEXT("Lemonade in the far tank! The whole wave wants some.") : TEXT("Lemonade in the near tank! The whole wave wants some.");
		return UTF8_TO_TCHAR(E.Soon);
	}
	return G.Act.On() ? FString(UTF8_TO_TCHAR(E.Name)) + TEXT("!  ") + UTF8_TO_TCHAR(E.Tip) : FString();
}

double ATideIslandShow::Leap(const ATideLand& Land, Tide::Point At)
{
	const FTideBoard* B = FTideBoard::Live;
	if (!B || B->bSetup || B->Game.Act.Leaps.empty()) return 0;
	const Tide::Trail& R = B->Game.Road; const Tide::Gap G = Tide::ShortCut(R);
	const Tide::Point A = R.At(G.From), To = R.At(G.To), D = To - A, E = At - A;
	const float L = FMath::Max(D.X*D.X + D.Y*D.Y, 1.f), T = (D.X*E.X + D.Y*E.Y) / L;
	if (T <= .01f || T >= .99f || FMath::Abs(D.X*E.Y - D.Y*E.X) / FMath::Sqrt(L) > 1.5f) return 0;
	return FMath::Lerp(Land.Height({ A.X, A.Y }), Land.Height({ To.X, To.Y }), T) + 4.f * T * (1 - T) * 1900.f;
}

void ATideIslandShow::Hoop(const FVector& At, const FRotator& Turn)
{
	if (!Giant)
	{
		constexpr int32 Round_ = 64, Tube = 18; constexpr float Wide = 305.f, Thick = 125.f;
		TArray<FVector> Places, Up; TArray<FVector2D> Uv; TArray<FLinearColor> Dye; TArray<FProcMeshTangent> None; TArray<int32> Faces;
		for (int32 I = 0; I <= Round_; ++I) for (int32 K = 0; K <= Tube; ++K)
		{
			const float A = 2.f * PI * I / Round_, B = 2.f * PI * K / Tube; const FVector Out(0, FMath::Cos(A), FMath::Sin(A)), N = Out * FMath::Cos(B) + FVector::ForwardVector * FMath::Sin(B);
			// Every fourth part is white, with a seam on either side
			const int32 Part = (I * 8 / Round_) % 8; const bool bSeam = I % 8 == 0;
			Places.Add(Out * Wide + N * Thick); Up.Add(N); Uv.Add(FVector2D(I, K) * .2f);
			Dye.Add(bSeam ? FLinearColor(.55f, .05f, .03f) : Part % 2 ? FLinearColor(1.f, .93f, .8f) : FLinearColor(.95f, .1f, .05f));
		}
		for (int32 I = 0; I < Round_; ++I) for (int32 K = 0; K < Tube; ++K)
		{
			const int32 A = I * (Tube + 1) + K, B = A + 1, C = A + Tube + 1, D = C + 1;
			Faces.Append({ A, B, C, B, D, C, A, C, B, B, C, D });
		}
		Giant = NewObject<UProceduralMeshComponent>(this);
		Giant->SetupAttachment(RootComponent); Giant->SetCollisionEnabled(ECollisionEnabled::NoCollision); Giant->SetCanEverAffectNavigation(false); Giant->RegisterComponent();
		Giant->CreateMeshSection_LinearColor(0, Places, Faces, Up, Uv, Dye, None, false);
		Giant->SetMaterial(0, Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Salted_cedar.MI_Salted_cedar")).TryLoad()));
	}
	GiantSeen = Frame; Giant->SetWorldTransform(FTransform(Turn, At, FVector(1.7f * Big))); Giant->SetVisibility(true);
}

void ATideIslandShow::Stream(FName Key, const TArray<Tide::Point>& Line, TFunctionRef<float(int32)> Wide, TFunctionRef<float(int32)> Full, float Flow, TOptional<float> Level, bool bSnow)
{
	// Across: the edge under the ground, foam, clear water and the middle, and back.
	constexpr int32 Lanes = 13; const int32 N = Line.Num(); if (N < 3) return;
	FStream& S = Streams.FindOrAdd(Key);
	TArray<FVector> At, Up; TArray<FVector2D> Uv; TArray<FLinearColor> Dye; TArray<FProcMeshTangent> None;
	At.SetNumUninitialized(N * Lanes); Up.SetNumUninitialized(N * Lanes); Uv.SetNumUninitialized(N * Lanes); Dye.SetNumUninitialized(N * Lanes);
	const FLinearColor Deep(.0f, .15f, .36f), Light(.02f, .5f, .62f), White(1.f, 1.f, 1.f);
	for (int32 I = 0; I < N; ++I)
	{
		const Tide::Point A = Line[FMath::Max(I - 1, 0)], B = Line[FMath::Min(I + 1, N - 1)], D = B - A; const float L = FMath::Max(FMath::Sqrt(D.X*D.X + D.Y*D.Y), .01f), Gone = I * 1.7f - Clock * Flow;
		const Tide::Point Side{ -D.Y / L, D.X / L }; const float Fill = FMath::Clamp(Full(I), 0.f, 1.f), W = Wide(I) * (.35f + .65f * FMath::Sqrt(Fill));
		for (int32 K = 0; K < Lanes; ++K)
		{
			const float X = float(K) / (Lanes - 1) * 2.f - 1.f, Away = FMath::Abs(X);
			// Its edge is never straight, and it licks up and down.
			const float Lap = 1.f + .1f * FMath::Sin(Gone * .31f + (X > 0 ? 0.f : 2.3f)) + .06f * FMath::Sin(I * .83f + Clock * 1.9f + X);
			const Tide::Point P{ Line[I].X + Side.X * X * W * Lap, Line[I].Y + Side.Y * X * W * Lap };
			const float Wave = .5f * FMath::Sin(Gone * .55f + X * 1.6f) + .3f * FMath::Sin(Gone * 1.13f - X * 2.7f + 1.f) + .2f * FMath::Sin(Clock * 3.1f + I * .9f + X * 5.f);
			const float High = Away > .99f ? -45.f : (bSnow ? 300.f : Depth) * (FMath::Sqrt(FMath::Max(0.f, 1.f - FMath::Pow(Away, 5.f))) + .42f * Wave * (1.f - Away * .6f));
			const int32 V = I * Lanes + K;
			At[V] = Level ? FVector(ATideLand::ToWorld({ P.X, P.Y }), *Level + High * FMath::Min(Fill * 1.6f, 1.f)) : Place(P, FMath::Lerp(-.5f, High * .01f, FMath::Min(Fill * 1.6f, 1.f)));
			const float Slope = .55f * FMath::Cos(Gone * .55f + X * 1.6f) * .28f + 1.13f * FMath::Cos(Gone * 1.13f - X * 2.7f + 1.f) * .2f;
			const FVector2D Way = ATideLand::ToWorld({ B.X, B.Y }) - ATideLand::ToWorld({ A.X, A.Y });
			Up[V] = (FVector::UpVector - FVector(Way.GetSafeNormal() * Slope, 0)).GetSafeNormal();
			Uv[V] = FVector2D(X, I * .2f);
			const float Edge = FMath::SmoothStep(.5f, .8f, Away + .13f * FMath::Sin(Gone * .9f + X * 3.f)), Crest = FMath::SmoothStep(.42f, .75f, Wave) * .85f;
			Dye[V] = FMath::Lerp(FMath::Lerp(Deep, Light, FMath::Clamp(.45f + .5f * Wave + .3f * Away, 0.f, 1.f)), White, FMath::Clamp(FMath::Max(Edge, Crest) * Foams, 0.f, 1.f));
			if (bSnow) Dye[V] = FMath::Lerp(FLinearColor(.3f, .5f, .85f), White, FMath::SmoothStep(-.5f, .35f, Wave));
		}
	}
	if (!S.Mesh)
	{
		S.Mesh = NewObject<UProceduralMeshComponent>(this);
		S.Mesh->SetupAttachment(RootComponent); S.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision); S.Mesh->SetCanEverAffectNavigation(false); S.Mesh->SetCastShadow(bSnow);
		S.Mesh->RegisterComponent(); Wet.Add(S.Mesh);
	}
	if (S.Points != N)
	{
		TArray<int32> Faces; Faces.Reserve((N - 1) * (Lanes - 1) * 6);
		for (int32 I = 0; I + 1 < N; ++I) for (int32 K = 0; K + 1 < Lanes; ++K) { const int32 A = I * Lanes + K, B = A + 1, C = A + Lanes, D = C + 1; Faces.Append({ A, B, C, B, D, C }); }
		// It can be seen from both sides, whichever way the line runs.
		const int32 Half = Faces.Num(); for (int32 I = 0; I < Half; I += 3) Faces.Append({ Faces[I], Faces[I + 2], Faces[I + 1] });
		S.Mesh->CreateMeshSection_LinearColor(0, At, Faces, Up, Uv, Dye, None, false);
		S.Mesh->SetMaterial(0, Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Water.M_Water")).TryLoad()));
		S.Points = N;
	}
	else S.Mesh->UpdateMeshSection_LinearColor(0, At, Up, Uv, Dye, None);
	S.Seen = Frame; S.Mesh->SetVisibility(true);
}

void ATideIslandShow::Stream(FName Key, const Tide::Trail& Way, float From, float To, TFunctionRef<float(float)> Full, float Flow)
{
	constexpr float Step_ = 14.f; TArray<Tide::Point> Line; for (float A = From; A <= To; A += Step_) Line.Add(Way.At(A));
	Stream(Key, Line, [](int32) { return 50.f; }, [&](int32 I) { const float A = From + I * Step_; return FMath::Min3(Full(A), (A - From) / 60.f, (To - A) / 60.f); }, Flow);
}

/** A part of a road, covered: where something will happen. */
void ATideIslandShow::Road(const Tide::Trail& Way, float From, float To, const FLinearColor& Color, float Alpha)
{
	// Single lights that run the way the riders go. Overlapping ones look like a string of beads.
	constexpr float Gap = 84.f;
	if (Fx) for (float A = From + FMath::Fmod(Clock * 120.f, Gap); A < To; A += Gap) Fx->Disc(Place(Way.At(A), .22f), 400.f, Color, Alpha * FMath::Clamp(FMath::Min(A - From, To - A) / 60.f, 0.f, 1.f));
}

void ATideIslandShow::Tick(float Dt)
{
	Super::Tick(Dt);
	++Frame;
	FTideBoard* B = FTideBoard::Live;
	if (B && Land())
	{
		if (!Round.IsValid()) for (TActorIterator<ATideCrew> It(GetWorld()); It; ++It) Round = It->Stage();
		Fx = Round.IsValid() ? Round->Fx() : nullptr;
		if (Game != FTideBoard::Games) { Game = FTideBoard::Games; Number = 0; Told = Alarmed = -1; bWas = false; Ferry = Castle = 0.f; }
		const Tide::Match& G = B->Game;
		// Everything here moves with the game: it stands still in a pause and hurries at double speed.
		const float Pace = B->bPaused ? 0.f : B->bWheel ? 1.f : float(FMath::Max(B->Speed, 1));
		if (!B->bSetup && !G.Finished())
		{
			Clock = FMath::Fmod(Clock + Dt * Pace, 7200.f);
			if (G.State == Tide::Phase::Ready && G.Stirs(G.Wave + 1) && Told != G.Wave && !G.Choosing())
			{
				Told = G.Wave;
				if (bWarns) { B->Tell(Notice(*B)); B->Toast = 6.f; Noise("TowerAlarm", .5f); }
			}
			Warn(*B, Dt * Pace);
			if (bWarns && G.Act.On() && G.Act.Number != Number) { B->Tell(Notice(*B)); B->Toast = 4.f; }
			Play(*B, Dt * Pace);
		}
		const bool bDark = !B->bSetup && G.Act.On() && (Tide::Events[G.Map].What == Happens::Sandstorm || Tide::Events[G.Map].What == Happens::Encore);
		const float Was = Dark; Dark = FMath::FInterpConstantTo(Dark, bDark ? 1.f : 0.f, Dt, .8f);
		if (Dark != Was) Land()->Tinge(FMath::Lerp(FLinearColor::White, Tide::Events[G.Map].What == Happens::Encore ? FLinearColor(.72f, .62f, .98f) : FLinearColor(1.02f, .74f, .48f), Dark));
	}
	// Without a game, for pictures of the islands
	else if (Land() && Land()->Which() >= 0 && Tide::Events[Land()->Which()].What == Happens::Flood) River(Land()->Which(), 0.f, Dt);
	Quirks(B, Dt);
	for (auto& P : Pieces) if (P.Value.Mesh && P.Value.Seen != Frame) P.Value.Mesh->SetVisibility(false);
	if (Giant && GiantSeen != Frame) Giant->SetVisibility(false);
	for (auto& W : Streams) if (W.Value.Mesh && W.Value.Seen != Frame) W.Value.Mesh->SetVisibility(false);
}

/** The river runs down in its gorge, and in the flood it comes up to the bridges. */
void ATideIslandShow::River(int32 Map, float To, float Dt)
{
	Rising = FMath::FInterpConstantTo(Rising, To, Dt, .7f);
	TArray<Tide::Point> Line; const auto& Pools = Tide::Islands[Map].Pools;
	for (size_t I = 1; I < Pools.size(); ++I)
	{
		const Tide::Point A = Pools[I-1].At, D = Pools[I].At - A; const float Far = Tide::Distance(Pools[I-1].At, Pools[I].At); if (Far > 90.f) break;
		for (float S = 0; S < Far; S += 13.f) Line.Add(A + D * (S / Far));
	}
	const Tide::Point Bank = Map == Tide::Homemade && !Pools.empty() ? Pools[Pools.size()/2].At : Tide::Point{ 265, 490 }; const float High = Land()->Height({ Bank.X, Bank.Y });
	Stream("River", Line, [&](int32) { return 46.f + 12.f * Rising; }, [](int32) { return 1.f; }, 2.f + 5.f * Rising, FMath::Lerp(FMath::Lerp(ATideLand::Level, High, .4f), High + 8.f, FMath::SmoothStep(0.f, 1.f, Rising)));
}

void ATideIslandShow::Warn(const FTideBoard& B, float Dt)
{
	const Tide::Match& G = B.Game; const Tide::Event& E = Tide::Events[G.Map];
	const bool bNext = G.State == Tide::Phase::Ready && G.Stirs(G.Wave + 1), bComing = G.Until() >= 0;
	// On Low Tide the road that isn't walked lies under water.
	if (G.Dry() >= 0) for (int32 I = 0; I < int32(G.Roads.size()); ++I) if (I != G.Dry() && !(G.Act.On() && E.What == Happens::KingTide))
	{
		Stream(FName("Wet", I), G.Roads[I], 50, G.Roads[I].Length * .8f, [](float) { return 1.f; }, 2.2f);
		if (Fx && Dice.FRand() < Dt * 5.f) Fx->Foam(Place(G.Roads[I].At(Any(60, G.Roads[I].Length * .8f)), .3f), 1.5f);
	}
	if (E.What == Happens::Flood) River(G.Map, G.Act.On() && G.Act.Age < E.Lasts - 1.5f ? 1.f : bComing ? .35f : 0.f, Dt);
	// Things that stand there beforehand
	if (E.What == Happens::Ring && !G.Act.On())
	{
		const Tide::Point P = G.Road.At(G.Road.Length - 130);
		Hoop(Place({ P.X + 62, P.Y - 74 }, 7.1f * Big), FRotator(0, 60, 12));
	}
	if (E.What == Happens::Castle)
	{
		const bool bUp = bNext || bComing || G.Act.On();
		if (bUp && Castle <= 0.f) Noise("CastleUp");
		Castle = FMath::FInterpConstantTo(Castle, bUp ? 1.f : 0.f, Dt, .9f);
		if (Castle > 0.f)
		{
			const Tide::Point P = G.Road.At(G.Road.Length * .42f);
			Piece("Castle", TEXT("Maps/Redwater/Meshes/Sandcastle"), Place(P, -9.5f * (1 - Castle)), FRotator(0, 180, 0), 1.f * Big);
			if (Fx && Castle < 1.f) Fx->Burst(Place(P, .5f), 3, 1.4f, TideIslandShowLocal::Dust, TideIslandShowLocal::Cream);
		}
	}
	if (E.What == Happens::Ferry)
	{
		const int32 To = bNext ? G.Chosen(G.Wave + 1) : G.State == Tide::Phase::Running && G.Act.Road >= 0 ? G.Act.Road : -1;
		if (To >= 0 && Ferry <= 0.f) Noise("VanHorn");
		const float Was = Ferry; Ferry = FMath::FInterpConstantTo(Ferry, To >= 0 ? 1.f : 0.f, Dt, .3f);
		if (Ferry > 0.f)
		{
			static int32 Last = 0; if (To >= 0) Last = To;
			// On the inner side of its pier, where the camera always sees it
			const Tide::Point Pier = G.Roads[Last].Nodes.front(); const float In = FMath::InterpEaseOut(0.f, 1.f, Ferry, 2.f);
			const FVector At = FVector(ATideLand::ToWorld({ Pier.X - 560 + 575 * In, Pier.Y + (Last ? -122.f : 122.f) }), ATideLand::Level - 60.f + 14.f * FMath::Sin(Clock * 1.3f));
			Piece("Ferry", TEXT("Maps/Redwater/Meshes/Sand_ferry"), At, FRotator(1.5f * FMath::Sin(Clock), 90, 0), 1.05f * Big);
			if (Fx && Was != Ferry && Dice.FRand() < Dt * 14.f) Fx->Splash(At + FVector(Any(-500, 500), -1300, 80), 1.6f);
		}
	}
	if (!Fx || !(bNext || bComing)) return;
	// Red marks where it will be
	const float Soon = bComing ? FMath::Clamp(1.f - G.Until() / 6.f, 0.f, 1.f) : 0.f, Glow = (.34f + .3f * Soon) * (.7f + .3f * FMath::Sin(Clock * (3.f + 6.f * Soon)));
	if (bComing && G.Until() < 4.f && Alarmed != G.Wave) { Alarmed = G.Wave; if (E.What != Happens::Winds) Noise("TowerAlarm", .8f); }
	switch (E.What)
	{
	case Happens::BigWave: for (float A = 0; A < G.Road.Length; A += 40.f) if (const Tide::Point P = G.Road.At(A); P.Y > E.Path.back().Y) Fx->Disc(Place(P, .25f), 460.f, TideIslandShowLocal::Red, Glow); break;
	case Happens::Flood: for (const Tide::Trail& Lane : G.Roads) for (float A = 0; A < Lane.Length; A += 34.f) if (const Tide::Point P = Lane.At(A); Tide::ToPool(G.Map, P) < 1.2f) Fx->Disc(Place(P, .3f), 430.f, TideIslandShowLocal::Red, Glow); break;
	case Happens::Castle: Fx->Disc(Place(G.Road.At(G.Road.Length * .42f), .3f), E.Wide * 12.f, TideIslandShowLocal::Red, Glow); break;
	case Happens::Shortcut: { const Tide::Gap Gap = Tide::ShortCut(G.Road); for (const float A : { Gap.From, Gap.To }) Fx->Disc(Place(G.Road.At(A), .3f), 620.f, TideIslandShowLocal::Red, Glow * 1.3f); break; }
	case Happens::Winds: { const int32 Road_ = FMath::Max(bNext ? G.Chosen(G.Wave + 1) : G.Act.Road, 0); Road(G.Roads[Road_], 60, G.Roads[Road_].Length - 120, TideIslandShowLocal::Red, Glow); break; }
	case Happens::Roundabout: { const Tide::LoopSpan Lap = Tide::RingSpan(G.Road); Road(G.Road, Lap.Start, Lap.Exit, TideIslandShowLocal::Red, Glow * .6f); Fx->Disc(Place(G.Road.At(Lap.Exit), .3f), 760.f, TideIslandShowLocal::Red, Glow * 1.3f); break; }
	case Happens::Ring: Road(G.Road, 60, G.Road.Length - 130, TideIslandShowLocal::Red, Glow * .6f); break;
	case Happens::Plane: case Happens::Avalanche: case Happens::DamOpens:
		for (float A = FMath::Fmod(Clock * 160.f, E.Wide * 2.f), L = TideIslandShowLocal::Long(E.Path); A < L; A += E.Wide * 2.f)
			if (const Tide::Point P = TideIslandShowLocal::Along(E.Path, A); Tide::Inland(G.Map, P) > 0) Fx->Disc(Place(P, .3f), E.Wide * 10.f, TideIslandShowLocal::Red, Glow);
		break;
	default: break;
	}
}

void ATideIslandShow::Play(const FTideBoard& B, float Dt)
{
	const Tide::Match& G = B.Game; const Tide::Event& E = Tide::Events[G.Map]; const Tide::Happening& A = G.Act;
	const bool bNew = A.On() && A.Number != Number;
	if (bNew) { Number = A.Number; Beat = 0.f; bHeard = false; }
	if (!A.On())
	{
		if (bWas) switch (E.What) { case Happens::Castle: Noise("CastleBoing"); break; case Happens::Encore: Noise("DiscoEnd"); break; case Happens::Sandstorm: Noise("TornadoEnd"); break; default: break; }
		bWas = false; return;
	}
	bWas = true; Beat -= Dt;
	const bool bBeat = Beat <= 0.f && Dt > 0.f;
	if (!Fx) return;
	const auto Bubbles = [&](Tide::Point P, float Around, float Power) { Fx->Splash(Place({ P.X + Any(-Around, Around), P.Y + Any(-Around, Around) }, .4f), Power * Big); };
	switch (E.What)
	{
	case Happens::BigWave:
	{
		if (bNew) { Noise("TsunamiWave"); Noise("KingWave", .7f); }
		// Up the beach, over the road, and back into the sea
		const float Way = E.Path[0].Y - E.Path[1].Y, Up = FMath::Min(A.Gone, Way), Left = FMath::Clamp((E.Lasts - A.Age) / (E.Lasts - Way / E.Fast), 0.f, 1.f), Y = E.Path[0].Y - Up, Tall = FMath::Min(1.f, A.Age * .8f) * Left;
		for (int32 I = 0; I < 9; ++I)
		{
			const float X = 90.f + I * 163.f; const Tide::Point P{ X, Y + 14.f * FMath::Sin(Clock * 1.7f + I) };
			FFxWave W; W.At = Place(P, -1.2f); W.Yaw = 0.f; W.Size = 6.2f * Big; W.Rise = Tall * (1.f + .12f * FMath::Sin(Clock * 3.f + I * 1.9f)); Fx->Wave(W);
		}
		for (float X = 110; X < 1390; X += 74.f) for (float Q = Y + 50.f; Q < 1000.f; Q += 80.f) if (Tide::Inland(G.Map, { X, Q }) > -20) Fx->Disc(Place({ X, Q }, .3f), 620.f, TideIslandShowLocal::Blue, .42f * Left);
		if (bBeat) { Beat = .05f; Bubbles({ Any(90, 1390), Y }, 30, 2.4f); Fx->Foam(Place({ Any(90, 1390), Any(Y, FMath::Max(Y + 1.f, 980.f)) }, .3f), 2.f); }
		break;
	}
	case Happens::Ring:
	{
		if (bNew) { Noise("TireTank"); Noise("TireFalls"); }
		const Tide::Trail& R = G.Road; const float On = FMath::Clamp(R.Length - 130.f - A.Gone, 0.f, R.Length);
		const Tide::Point P = R.At(On), Q = R.At(FMath::Max(On - 14.f, 0.f)); const FVector Way = (Place(Q) - Place(P)).GetSafeNormal();
		const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))), Roll = A.Gone * 12.f / (120.f * 3.6f * Big);
		// Its axle is its X.
		const FQuat Turn = FQuat(FRotator(0, Yaw - 90.f, 0)) * FQuat(FVector::ForwardVector, -Roll);
		Hoop(Place(P, 7.1f * Big + .9f * FMath::Abs(FMath::Sin(A.Gone * .02f))), Turn.Rotator());
		if (bBeat) { Beat = .07f; Fx->Puff(Place(P, .6f), 200.f, TideIslandShowLocal::Dust, .7f, .5f); if (Dice.FRand() < .08f) Noise("BumperBoing", .6f); }
		break;
	}
	case Happens::Flood:
		if (bNew) Noise("CannonFlood");
		for (int32 L = 0; L < int32(G.Roads.size()); ++L)
		{
		const Tide::Trail& Lane = G.Roads[L];
		Stream(FName("Flood", L), Lane, 0, Lane.Length, [&](float S) { return FMath::Min3((1.9f - Tide::ToPool(G.Map, Lane.At(S))) * 1.2f, A.Age * .8f, (E.Lasts - A.Age) * .8f); }, 4.f);
		for (float S = 0; S < Lane.Length; S += 30.f) if (const Tide::Point P = Lane.At(S); Tide::ToPool(G.Map, P) < 1.4f)
		{
			if (Dice.FRand() < Dt * 2.2f) Bubbles(P, 30, 1.7f);
			const float Share = FMath::Frac(Clock * .45f + S * .0013f); const Tide::Point Side = Lane.Side(S);
			if (int32(S / 30.f) % 3 == 0) { FFxWave W; W.At = Place(P, -.6f) + FVector(-Side.Y, Side.X, 0) * (Share - .5f) * 1100.f; W.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Side.X, -Side.Y)); W.Size = 2.6f * Big; W.Rise = FMath::Sin(Share * PI); Fx->Wave(W); }
		}
		}
		break;
	case Happens::Sandstorm:
	{
		if (bNew) Noise("TornadoStart");
		const float Strong = FMath::Min3(A.Age * .5f, (E.Lasts - A.Age) * .5f, 1.f);
		for (float N = Dt * 70.f * Strong; N > Dice.FRand(); N -= 1.f)
			Fx->Puff(Place({ Any(-60, 1300), Any(130, 960) }, Any(1, 5)), Any(60, 150) * Big, TideIslandShowLocal::Dust * Any(.8f, 1.1f), 1.1f, .4f, .05f, FVector(Any(-200, 200), Any(2600, 4200), Any(0, 160)));
		// Sand flies over the island in long thin ribbons that rise and fall like the wind.
		for (int32 I = 0; I < 34; ++I)
		{
			const float T = FMath::Frac(Clock * TideIslandShowLocal::Spread(I, .5f, .24f) + I * .618f), X = -120.f + 1650.f * T, Y = 130.f + FMath::Frac(I * .381f) * 840.f + 26.f * FMath::Sin(T * 11.f + I), Long_ = 60.f + 130.f * FMath::Frac(I * .271f);
			const float Up = 1.5f + 7.f * FMath::Frac(I * .713f), Fat = (22.f + 44.f * FMath::Frac(I * .53f)) * Big;
			FVector Last = Place({ X, Y }, Up);
			for (int32 K = 1; K <= 5; ++K)
			{
				const float S = K / 5.f; const FVector To = Place({ X + Long_ * S, Y + 15.f * FMath::Sin(T * 9.f + I + S * 3.6f) - 15.f * FMath::Sin(T * 9.f + I) }, Up + .8f * FMath::Sin(Clock * 3.f + I + S * 4.f));
				Fx->LightBeam(Last, To, Fat * (.35f + .65f * FMath::Sin(S * PI * .85f)), FMath::Lerp(TideIslandShowLocal::Dust, TideIslandShowLocal::Cream, FMath::Frac(I * .47f)), .15f, .5f * Strong * FMath::Sin(T * PI));
				Last = To;
			}
		}
		for (int32 I = 0; I < 2; ++I) { const float T = FMath::Frac(A.Age * .07f + I * .5f); const Tide::Point P{ -40.f + 1500.f * T, 420.f + 230.f * FMath::Sin(T * 9.f + I * 2.f) + I * 90.f }; Fx->Tornado(Place(P), 520.f * Big, 2600.f * Strong * Big, Clock * 5.f); }
		for (int32 I = 0; I < 9; ++I)
		{
			const float T = FMath::Frac(Clock * .11f + I * .37f); const Tide::Point P{ -60.f + 1520.f * T, 200.f + FMath::Frac(I * .618f) * 720.f + 30.f * FMath::Sin(T * 20.f + I) };
			if (Tide::Inland(G.Map, P) > 0) Piece(FName("Weed", I), TEXT("Maps/Redwater/Plants/Tumbleweed_00_LOD0"), Place(P, 1.2f + 1.6f * FMath::Abs(FMath::Sin(T * 40.f + I))), FRotator(-T * 2600.f, 90, 0), 2.6f * Big);
		}
		break;
	}
	case Happens::Plane:
	{
		FVector2D Way; const Tide::Point P = TideIslandShowLocal::Along(E.Path, A.Gone, &Way);
		// Down from the sky, along the road, and up again behind it
		const float Down = Tide::Distance(E.Path[0], E.Path[1]), Off = TideIslandShowLocal::Long(E.Path) - Tide::Distance(E.Path[3], E.Path[4]);
		const float High = A.Gone < Down ? 62.f * FMath::Square(1.f - A.Gone / Down) : A.Gone > Off ? 62.f * FMath::Square((A.Gone - Off) / 900.f) : 0.f;
		const float Ground = float(A.Gone < Down ? Place(E.Path[1]).Z : A.Gone > Off ? Place(E.Path[3]).Z : Place(P).Z);
		const float Nose = A.Gone < Down ? -9.f + 12.f * A.Gone / Down : A.Gone > Off ? 15.f : 2.f;
		if (bNew) { Noise("CaptainSwoop"); Noise("SwanTakeoff", .8f); }
		Piece("Plane", TEXT("Maps/Airport/Meshes/Whole_plane_3_float"), FVector(ATideLand::ToWorld({ P.X, P.Y }), Ground + High * 100.f + 40.f), FRotator(Nose, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)), 3.f * FMath::Sin(Clock * 2.f)), .62f * Big);
		if (High < 1.5f)
		{
			if (!bHeard) { bHeard = true; Noise("WheelieDown"); Fx->Ring(Place(P, .4f), 1800.f, TideIslandShowLocal::Cream, .8f); }
			if (bBeat) { Beat = .03f; Fx->Puff(Place({ P.X + Any(-30, 30), P.Y + Any(-30, 30) }, .5f), 300.f * Big, TideIslandShowLocal::Cream, .9f, .6f); }
		}
		break;
	}
	case Happens::KingTide:
		if (bNew) { Noise("KingWaveBreaks"); Noise("TsunamiRide", .8f); }
		for (const Tide::Trail& R : G.Roads)
		{
			Stream(FName("Wet", int32(&R - G.Roads.data())), R, 50, R.Length - 100, [&](float) { return FMath::Min3(A.Age * .7f, (E.Lasts - A.Age) * .8f, 1.f); }, 5.f);
			for (int32 I = 0; I < 4; ++I)
			{
				const float On = FMath::Fmod(A.Age * 210.f + I * R.Length / 4.f, R.Length - 160.f) + 50.f; const Tide::Point P = R.At(On), Q = R.At(On + 16.f); const FVector2D D = ATideLand::ToWorld({ Q.X, Q.Y }) - ATideLand::ToWorld({ P.X, P.Y });
				FFxWave W; W.At = Place(P, -.4f); W.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))); W.Size = 2.f * Big; W.Rise = .9f; Fx->Wave(W);
				if (Dice.FRand() < Dt * 4.f) Bubbles(P, 25, 1.8f);
			}
		}
		break;
	case Happens::Avalanche:
	{
		if (bNew) { Noise("WhaleFall"); Noise("WhaleFlop", .8f); }
		const float L = TideIslandShowLocal::Long(E.Path);
		// A rolling bank of snow, with lumps tumbling on it
		TArray<Tide::Point> Line; for (float S = 0.f; S <= L; S += 14.f) Line.Add(TideIslandShowLocal::Along(E.Path, S));
		Stream("Avalanche", Line, [&](int32 I) { return E.Wide * (1.f + .15f * FMath::Sin(I * .5f)); }, [&](int32 I) { const float S = I * 14.f; return FMath::Min3((A.Gone - S) / 50.f, (S - (A.Gone - E.Tail)) / (E.Tail * .7f), (E.Lasts - A.Age) * .8f); }, 16.f, {}, true);
		for (int32 I = 0; I < 54; ++I)
		{
			const float Back = FMath::Frac(I * .618f) * E.Tail, On = A.Gone - Back; if (On < 0.f || On > L) continue;
			FVector2D Way; Tide::Point P = TideIslandShowLocal::Along(E.Path, On, &Way); const float Off = (FMath::Frac(I * .381f) - .5f) * 1.7f * E.Wide;
			P.X += float(Way.X) * Off; P.Y += float(Way.Y) * Off;
			// Big ones in front, crumbs behind
			const float Size = (.7f + 1.5f * FMath::Frac(I * .271f) + 1.1f * FMath::Square(1.f - Back / E.Tail)) * Big;
			Piece(FName("TideIslandShowLocal::Snow", I), TEXT("Maps/Ski/Meshes/Snow_heap_1"), Place(P, 1.3f + 1.6f * FMath::Abs(FMath::Sin(On * .05f + I))), FRotator(-On * 3.f, FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)), I * 40.f), FVector(Size, Size * 1.3f, Size * 2.4f));
		}
		if (A.Gone < L) for (float N = Dt * 90.f; N > Dice.FRand(); N -= 1.f) { const Tide::Point P = TideIslandShowLocal::Along(E.Path, FMath::Clamp(A.Gone - Any(-20, E.Tail), 0.f, L)); Fx->Puff(Place({ P.X + Any(-80, 80), P.Y + Any(-50, 50) }, Any(1, 6)), Any(100, 250) * Big, TideIslandShowLocal::Snow, .9f, .5f, .2f, FVector(-500, 0, 420)); }
		break;
	}
	case Happens::Castle:
		if (bNew) { Noise("CastleBoing"); Fx->Ring(Place(A.Pos, .4f), 1600.f, TideIslandShowLocal::Cream, .8f); }
		{
			// The wave is here: it swells up with a wobble, in the light of a lamp.
			const float Up = FMath::Min(1.f, A.Age * 1.6f), Wobble = 1.f + .28f * FMath::Exp(-A.Age * 1.6f) * FMath::Sin(A.Age * 13.f), Left = FMath::Clamp((E.Lasts - A.Age) * 1.5f, 0.f, 1.f), Size_ = FMath::Lerp(1.f, 1.6f, Up * Left);
			const Tide::Point P = A.Pos;
			Fx->Disc(Place(P, .3f), E.Wide * 12.f, TideIslandShowLocal::Cream, .35f * Left);
			Fx->LightBeam(Place(P, 60.f), Place(P, .5f), 1100.f * Big, TideIslandShowLocal::Cream, .5f, .16f * Left);
			Piece("Castle", TEXT("Maps/Redwater/Meshes/Sandcastle"), Place(P, -.3f), FRotator(0, 180.f + 4.f * FMath::Sin(Clock * 1.3f), 0), FVector(Size_, Size_, Size_ * Wobble) * Big);
		}
		if (bBeat) { Beat = .8f; Fx->Confetti(Place(A.Pos, 8.f), 10); Noise("KickerOoh", .5f); }
		break;
	case Happens::DamOpens:
	{
		if (bNew) { Noise("CannonFlood"); Noise("KingWave", .8f); }
		const float L = TideIslandShowLocal::Long(E.Path), Front = FMath::Min(A.Gone, L), Fade = FMath::Clamp((E.Lasts - A.Age) * .8f, 0.f, 1.f);
		TArray<Tide::Point> Line; for (float S = 0.f; S <= L; S += 14.f) Line.Add(TideIslandShowLocal::Along(E.Path, S));
		Stream("Dam", Line, [&](int32 I) { return E.Wide * (1.f + .12f * FMath::Sin(I * .4f)); }, [&](int32 I) { const float S = I * 14.f; return FMath::Min3((Front - S) / 60.f, (S - (A.Gone - E.Tail)) / 200.f, Fade); }, 14.f);
		for (float S = FMath::Max(0.f, A.Gone - E.Tail); S < Front; S += 40.f) if (Dice.FRand() < Dt * 3.f) Bubbles(TideIslandShowLocal::Along(E.Path, S), 45, 2.2f);
		for (int32 I = 0; I < 6; ++I)
		{
			const float S = A.Gone - I * 120.f; if (S < 0.f || S > L) continue;
			FVector2D Way; const Tide::Point P = TideIslandShowLocal::Along(E.Path, S, &Way); FFxWave W; W.At = Place(P, -.8f); W.Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X))); W.Size = (I ? 3.6f : 5.4f) * Big; W.Rise = Fade; Fx->Wave(W);
		}
		break;
	}
	case Happens::Shortcut:
	{
		if (bNew) Noise("KickerLaunch");
		const Tide::Gap Gap = Tide::ShortCut(G.Road); const Tide::Point P = G.Road.At(Gap.From), Q = G.Road.At(Gap.To); const FVector D = Place(Q) - Place(P);
		Piece("Spring", TEXT("Props/Item_Springboard"), Place(P, .2f), FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)), 0), 3.4f * Big);
		Fx->Disc(Place(Q, .3f), 700.f, TideIslandShowLocal::Red, .5f); if (bBeat) { Beat = .7f; Fx->Ring(Place(Q, .3f), 800.f, TideIslandShowLocal::Cream, .6f); if (!A.Leaps.empty()) Noise("BumperBoing", .7f); }
		break;
	}
	case Happens::Winds:
	{
		if (bNew) Noise("FanGust");
		const Tide::Trail& R = G.Roads[FMath::Clamp(A.Road, 0, int32(G.Roads.size()) - 1)];
		// Ribbons of wind that follow the bends
		for (int32 I = 0; I < 16; ++I)
		{
			const float T = FMath::Frac(Clock * .5f + I * .618f), On = 30.f + (R.Length - 240.f) * T, Off = (FMath::Frac(I * .381f) - .5f) * 90.f, Up = 1.2f + 3.5f * FMath::Frac(I * .271f);
			for (int32 K = 0; K < 3; ++K) { const Tide::Point A1 = R.At(On + K * 26.f), B1 = R.At(On + (K + 1) * 26.f), S1 = R.Side(On + K * 26.f), S2 = R.Side(On + (K + 1) * 26.f); Fx->LightBeam(Place({ A1.X + S1.X * Off, A1.Y + S1.Y * Off }, Up), Place({ B1.X + S2.X * Off, B1.Y + S2.Y * Off }, Up), 34.f * Big, TideIslandShowLocal::Cream, .5f, .55f * FMath::Sin(T * PI)); }
		}
		for (float N = Dt * 16.f; N > Dice.FRand(); N -= 1.f)
		{
			const float On = Any(20, R.Length - 140); const Tide::Point P = R.At(On), Q = R.At(On + 12.f), S = R.Side(On); const float Off = Any(-60, 60); const FVector Way = (Place(Q) - Place(P)).GetSafeNormal();
			Fx->Puff(Place({ P.X + S.X * Off, P.Y + S.Y * Off }, Any(1, 4)), Any(90, 200) * Big, TideIslandShowLocal::Cream, .9f, .3f, .1f, Way * 3600.f);
		}
		break;
	}
	case Happens::Roundabout:
	{
		// The sign at the exit spins like mad, and lights show the way round once more.
		if (bNew) { Noise("WheelieDown"); Laps = 0; }
		const Tide::LoopSpan Lap = Tide::RingSpan(G.Road);
		const Tide::Point P = G.Road.At(Lap.Exit), Side = G.Road.Side(Lap.Exit);
		const float Fast = FMath::Min3(A.Age, 1.f, (E.Lasts - A.Age) * .7f), Up = 2.f + .5f * FMath::Sin(Clock * 3.f);
		Piece("Spinner", TEXT("Maps/Dam/Meshes/Drum_sign_shortcut"), Place({ P.X + Side.X * 62.f, P.Y + Side.Y * 62.f }, Up), FRotator(5.f * FMath::Sin(Clock * 7.f), Clock * 520.f * Fast, 0), 2.4f * Big);
		Road(G.Road, Lap.Start, Lap.Exit, TideIslandShowLocal::Cream, .55f * FMath::Clamp(Fast, 0.f, 1.f));
		if (bBeat) { Beat = .5f; Fx->Ring(Place(P, .4f), 1500.f * Big, TideIslandShowLocal::Red, .5f); }
		if (int32(A.Done.size()) > Laps) { Laps = int32(A.Done.size()); if (Dice.FRand() < .4f) Noise("BumperBoing", .5f); Fx->Puff(Place(P, 1.f), 260.f * Big, TideIslandShowLocal::Cream, .8f, .5f); }
		break;
	}
	case Happens::Encore:
	{
		if (bNew) Noise("DiscoStart");
		const FVector Ball = Place({ 740, 480 }, 21.f); const bool bStop = FMath::Fmod(A.Age, 4.f) >= 2.6f;
		Piece("Ball", TEXT("Props/DiscoBall"), Ball, FRotator(0, Clock * 60.f, 0), 2.6f * Big);
		const FLinearColor Lamps[] = { { 1, .1f, .4f }, { .1f, .6f, 1 }, { 1, .75f, .1f }, { .3f, 1, .4f }, { .7f, .2f, 1 } };
		for (int32 I = 0; I < 10; ++I) { const float T = Clock * (I % 2 ? .5f : -.4f) + I * .63f; const Tide::Point P{ 740.f + 560.f * FMath::Cos(T), 540.f + 330.f * FMath::Sin(T * 1.3f + I) }; Fx->LightBeam(Ball, Place(P), 260.f * Big, Lamps[I % 5], bStop ? 3.f : 1.2f, .3f); Fx->Disc(Place(P, .3f), 620.f * Big, Lamps[I % 5], .4f); }
		if (bBeat) { Beat = .5f; Noise("SpeakerBeat", .5f); Fx->Confetti(Place({ Any(300, 1180), Any(250, 850) }, 9.f), 12); }
		break;
	}
	default: QuirkEvent(B, Dt); break;
	}
}

static FTunePageMaker TideShowPage(TEXT("Tower Defense: what the islands do"), 75, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Modes;
	P.Number(TEXT("The island's own event: 0 never, 1 now and then, 2 in every wave"), TEXT(""), "TideEvents", 1, 0, 2, 0, [] { return double(FTideBoard::Settings.Events); }, [](double V) { FTideBoard::Settings.Events = FMath::RoundToInt32(V); }).Starts(1);
	P.Action(TEXT("Let it happen right now, in the middle of a wave"), [] { if (auto* B = FTideBoard::Live; B && !B->bSetup && B->Game.State == Tide::Phase::Running) B->Game.Stir(); });
	P.Number(TEXT("How big it looks"), TEXT("%"), "TideEventSize", 10, 30, 250, 0, [] { return ATideIslandShow::Big * 100.; }, [](double V) { ATideIslandShow::Big = float(V * .01); }).Starts(100);
	P.Number(TEXT("Water on flooded roads: how high it stands"), TEXT("cm"), "TideWaterDepth", 4, 4, 120, 0, [] { return double(ATideIslandShow::Depth); }, [](double V) { ATideIslandShow::Depth = float(V); }).Starts(34);
	P.Number(TEXT("Water on flooded roads: foam"), TEXT("%"), "TideWaterFoam", 10, 0, 150, 0, [] { return ATideIslandShow::Foams * 100.; }, [](double V) { ATideIslandShow::Foams = float(V * .01); }).Starts(100);
	P.Switch(TEXT("A sign and a siren tell about it a wave ahead"), "TideEventWarns", [] { return ATideIslandShow::bWarns; }, [](bool V) { ATideIslandShow::bWarns = V; }).Starts(1);
});
