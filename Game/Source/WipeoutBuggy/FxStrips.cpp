#include "FxStrips.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "ViewCull.h"
#include "WeaponShow.h"

int32 AFxStrips::Shown = 1;
float AFxStrips::SizeOfAll = 1.f;
float AFxStrips::SpeedOfAll = 1.f;
float AFxStrips::GlowOfAll = 1.f;
int32 AFxStrips::Most = 160;
float AFxStrips::Room = 0.4f;
float AFxStrips::MostCover = 1.5f;

namespace
{
	constexpr float TooFar = 14000.f; // cm. A splash is a few pixels there
	const FViewCull* Picture = nullptr; // this picture's view while the strips are drawn, when what's off to the side is left out
	constexpr int32 Numbers = 12;     // main color, glow, solid, frame, bright color, shade

	/** These tables have no quotes in them, so this is all it takes. */
	bool ReadRows(const TCHAR* Table, TArray<TMap<FString, FString>>& Rows)
	{
		TArray<FString> Lines, Head;
		if (!FFileHelper::LoadFileToStringArray(Lines, *(FGameData::Folder() / Table)) || Lines.Num() < 2) { UE_LOG(LogTemp, Error, TEXT("Strips: %s is missing or empty"), Table); return false; }
		Lines[0].ParseIntoArray(Head, TEXT(","), false);
		for (int32 i = 1; i < Lines.Num(); ++i)
		{
			TArray<FString> Cells;
			if (Lines[i].ParseIntoArray(Cells, TEXT(","), false) < Head.Num()) continue;
			TMap<FString, FString>& R = Rows.AddDefaulted_GetRef();
			for (int32 k = 0; k < Head.Num(); ++k) R.Add(Head[k].TrimStartAndEnd(), Cells[k].TrimStartAndEnd());
		}
		return Rows.Num() > 0;
	}

	FLinearColor OnScreen(const FString& Hex) { return FLinearColor::FromSRGBColor(FColor::FromHex(Hex)); }
	void Put(float* Into, const FLinearColor& C) { Into[0] = C.R; Into[1] = C.G; Into[2] = C.B; }
}

AFxStrips::AFxStrips()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork; // after the camera has moved
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

AFxStrips* AFxStrips::Get(const UObject* Where)
{
	static TWeakObjectPtr<AFxStrips> Last;
	UWorld* W = Where ? Where->GetWorld() : nullptr;
	if (!W || !W->IsGameWorld() || W->bIsTearingDown) return nullptr;
	if (AFxStrips* S = Last.Get(); S && S->GetWorld() == W) return S;
	if (TActorIterator<AFxStrips> It(W); It) { Last = *It; return *It; }
	Last = W->SpawnActor<AFxStrips>();
	return Last.Get();
}

bool AFxStrips::ReadTables()
{
	TArray<TMap<FString, FString>> Rows;
	if (!ReadRows(TEXT("strips.csv"), Rows)) return false;
	for (const TMap<FString, FString>& R : Rows)
	{
		const auto Text = [&R](const TCHAR* Column) { const FString* T = R.Find(Column); return T ? *T : FString(); };
		const auto Num = [&](const TCHAR* Column) { return FCString::Atof(*Text(Column)); };
		FStripSheet S;
		S.Name = FName(*Text(TEXT("Name"))); S.Paint = FName(*Text(TEXT("Paint")));
		S.Frames = FMath::Max(FMath::RoundToInt(Num(TEXT("FramesPerLook"))), 1); S.Looks = FMath::Max(FMath::RoundToInt(Num(TEXT("Looks"))), 1);
		S.Fps = FMath::Max(Num(TEXT("Fps")), 1.f); S.bLoop = Text(TEXT("Loop")).Equals(TEXT("True"), ESearchCase::IgnoreCase); S.bSoft = Text(TEXT("Blend")) == TEXT("Translucent");
		S.Cell = FVector2f(Num(TEXT("CellWidthM")), Num(TEXT("CellHeightM"))) * 100.f;
		S.PivotU = Num(TEXT("PivotU")); S.OthersPivotU = Num(TEXT("OthersPivotU")); S.PivotV = Num(TEXT("PivotV"));
		const FString Facing = Text(TEXT("Facing"));
		S.Facing = Facing == TEXT("Upright") ? EStripFacing::Upright : Facing == TEXT("Ground") ? EStripFacing::Ground : Facing == TEXT("Along") ? EStripFacing::Along : EStripFacing::Camera;
		ByName.Add(S.Name, All.Num());
		All.Add(MoveTemp(S));
	}
	Rows.Reset();
	if (!ReadRows(TEXT("strip_paints.csv"), Rows)) return false;
	for (const TMap<FString, FString>& R : Rows)
	{
		FStripPaint P;
		P.Main = OnScreen(R.FindRef(TEXT("Main"))); P.Bright = OnScreen(R.FindRef(TEXT("Bright")));
		P.Shade = FLinearColor(FCString::Atof(*R.FindRef(TEXT("ShadeR"))), FCString::Atof(*R.FindRef(TEXT("ShadeG"))), FCString::Atof(*R.FindRef(TEXT("ShadeB"))));
		P.Glow = FCString::Atof(*R.FindRef(TEXT("Glow")));
		const FName Name(*R.FindRef(TEXT("Name")));
		Colors.Add(Name, P); PaintNames.Add(Name);
	}
	return true;
}

void AFxStrips::BeginPlay()
{
	Super::BeginPlay();
	if (!ReadTables()) return;
	// Before the first import there is nothing to show, and the little balls stay.
	if (!FPackageName::DoesPackageExist(TEXT("/Game/Art/Effects/M_Strip"))) { UE_LOG(LogTemp, Warning, TEXT("Strips: no pictures yet. Run Import-Art.ps1 -Only effects")); return; }
	UStaticMesh* Quad = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Plane.Plane")).TryLoad());
	if (!Quad) return;
	for (FStripSheet& S : All)
	{
		UMaterialInterface* M = Cast<UMaterialInterface>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Effects/MI_%s.MI_%s"), *S.Name.ToString(), *S.Name.ToString())).TryLoad());
		if (!M) { UE_LOG(LogTemp, Error, TEXT("Strips: no material for %s"), *S.Name.ToString()); continue; }
		S.Pool.Mesh = FInstancePool::Make(this, Quad, Numbers, false, false, 16, M);
		// First what lies on the ground, then hard edges, then the soft ones over them.
		S.Pool.Mesh->SetTranslucentSortPriority(S.Facing == EStripFacing::Ground ? 1 : S.bSoft ? 3 : 2);
		Meshes.Add(S.Pool.Mesh);
		bArt = true;
	}
}

bool AFxStrips::On(const UObject* Where)
{
	if (Shown == 0) return false;
	const AFxStrips* S = Get(Where);
	return S && S->bArt;
}

bool AFxStrips::Shows(const UObject* Where, const FVector& At, float Spare)
{
	const AFxStrips* Me = Get(Where);
	return Me && Me->bArt && Most > 0 && Me->Covered <= MostCover && FVector::DistSquared(At, Me->Seen.At) <= FMath::Square(TooFar + Spare);
}

// ---------------------------------------------------------------- starting one

bool AFxStrips::Make(const FStrip& Strip, FLive& L) const
{
	const int32* I = ByName.Find(Strip.Name);
	if (!I) { UE_LOG(LogTemp, Error, TEXT("Strips: there is none called %s"), *Strip.Name.ToString()); return false; }
	const FStripSheet& S = All[*I];
	if (!S.Pool.Mesh || Strip.Size <= 0.f) return false;
	const FStripPaint* P = Colors.Find(Strip.Paint.IsNone() ? S.Paint : Strip.Paint);
	if (!P) UE_LOG(LogTemp, Error, TEXT("Strips: there is no paint called %s"), *Strip.Paint.ToString());
	const FStripPaint Plain, &C = P ? *P : Plain;
	L.Sheet = *I;
	L.Look = Strip.Look >= 0 ? FMath::Min(Strip.Look, S.Looks - 1) : FMath::RandHelper(S.Looks);
	L.At = Strip.At; L.Vel = Strip.Vel; L.Way = Strip.Way;
	L.Main = Strip.Color.Get(C.Main); L.Bright = C.Bright; L.Shade = C.Shade; L.Glow = C.Glow;
	L.Solid = Strip.Solid; L.Size = Strip.Size; L.Grow = Strip.Grow; L.Gravity = Strip.Gravity; L.Drag = Strip.Drag; L.Speed = FMath::Max(Strip.Speed, 0.01f);
	const bool bEven = FMath::Abs(S.Middle(L.Look) - 0.5f) < 0.01f;
	L.bMirror = Strip.Mirror.IsSet() ? Strip.Mirror.GetValue() : bEven && FMath::RandBool();
	L.bAnySize = Strip.bAnySize;
	L.Thin = Strip.Thin;
	return true;
}

void AFxStrips::Play(const UObject* Where, const FStrip& Strip)
{
	if (FSpeedLab::bNoSplashes) return;
	AFxStrips* Me = Get(Where);
	if (!Me || !Me->bArt || Most < 1) return;
	const FViewCull& View = FViewCull::Current(Me->GetWorld());
	if (!Strip.bAnySize && (Me->Covered > MostCover || FVector::DistSquared(Strip.At, Me->Seen.At) > FMath::Square(TooFar) || !View.CanSpawnUnseenFx(Strip.At, 400.f))) return;
	// One that starts off screen waits there for the camera, but only while there is room: it never pushes out one in the picture.
	if (!Strip.bAnySize && Me->Live.Num() * 2 >= Most && !View.CanSpawnFx(Strip.At, 400.f)) return;
	FLive L;
	if (!Me->Make(Strip, L)) return;
	L.Size *= FWeaponShow::Part(0.5f);
	const FStripSheet& S = Me->All[L.Sheet];
	const float Once = S.Frames / (S.Fps * L.Speed);
	L.Life = S.bLoop && Strip.Seconds > 0.f ? Strip.Seconds : Once;
	L.Age = -Strip.Delay;
	// A row of flames must not move in step, and no two rings look the same.
	if (S.bLoop) L.Start = FMath::FRand() * S.Frames;
	if (S.Facing == EStripFacing::Ground) L.Turn = FMath::FRand() * 2.f * PI;
	while (Me->Live.Num() >= Most)
	{
		int32 Old = 0;
		for (int32 i = 1; i < Me->Live.Num(); ++i) if (Me->Live[i].Age / Me->Live[i].Life > Me->Live[Old].Age / Me->Live[Old].Life) Old = i;
		Me->Live.RemoveAtSwap(Old, EAllowShrinking::No);
	}
	Me->Live.Add(L);
}

void AFxStrips::Hold(const UObject* Where, const FStrip& Strip, float Clock)
{
	if (FSpeedLab::bNoSplashes) return;
	AFxStrips* Me = Get(Where);
	FLive L;
	if (!Me || !Me->bArt || !Me->Make(Strip, L)) return;
	// A new pick every frame would flicker.
	if (Strip.Look < 0) L.Look = 0;
	if (!Strip.Mirror.IsSet()) L.bMirror = false;
	const FStripSheet& S = Me->All[L.Sheet];
	L.Start = FMath::Max(Clock, 0.f) * S.Fps * L.Speed * SpeedOfAll;
	if (!S.bLoop && L.Start >= S.Frames) return;
	Me->Now.Add(L);
}

void AFxStrips::Line(const UObject* Where, const FStrip& Strip, const FVector& To, float Clock)
{
	if (FSpeedLab::bNoSplashes) return;
	const AFxStrips* Me = Get(Where);
	const int32* I = Me ? Me->ByName.Find(Strip.Name) : nullptr;
	const FVector D = To - Strip.At;
	if (!I || D.SizeSquared() < 1.f) return;
	const FStripSheet& S = Me->All[*I];
	const float Piece = FMath::Max(S.IsTall() ? S.Cell.Y : S.Cell.X, 1.f) * Strip.Size;
	const int32 N = FMath::Clamp(FMath::RoundToInt(D.Size() / Piece), 1, 24);
	FStrip P = Strip;
	// Nothing else stretches them, so they always reach the end.
	P.Size = D.Size() / N / (Piece / Strip.Size); P.Way = D; P.Mirror = false; P.bAnySize = true;
	for (int32 i = 0; i < N; ++i)
	{
		P.At = Strip.At + D * (float(i) / N);
		// Water flows on from piece to piece. Lightning looks different in each.
		Hold(Where, P, S.IsTall() ? Clock : Clock + i * 5.f / S.Fps);
	}
}

// ---------------------------------------------------------------- every frame

bool AFxStrips::Look(FStripEye& E) const
{
	if (FViewCull::bCutSafe)
	{
		const FViewCull& LiveView = FViewCull::Current(GetWorld());
		if (LiveView.bHasCamera)
		{
			E.At = LiveView.Eye;
			E.Forward = LiveView.Forward;
			E.Right = LiveView.Right;
			E.Up = LiveView.Up;
			E.Wide = FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(float(LiveView.CamFov), 5.f, 170.f) * 0.5f));
			E.Tall = E.Wide * 9.f / 16.f;
			return true;
		}
	}
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Cam) return false;
	const FRotationMatrix M(Cam->GetCameraRotation());
	E.At = Cam->GetCameraLocation(); E.Forward = M.GetUnitAxis(EAxis::X); E.Right = M.GetUnitAxis(EAxis::Y); E.Up = M.GetUnitAxis(EAxis::Z);
	E.Wide = FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(Cam->GetFOVAngle(), 5.f, 170.f) * 0.5f));
	E.Tall = E.Wide * 9.f / 16.f;
	return true;
}

FTransform AFxStrips::Place(const FStripSheet& S, const FVector& At, float Scale, int32 Which, const FVector& Way, float Turn, bool bMirror, const FStripEye& Eye)
{
	const FVector To = (At - Eye.At).GetSafeNormal(UE_SMALL_NUMBER, Eye.Forward);
	const bool bWay = !Way.IsNearlyZero();
	FVector Right = Eye.Right, Down = -Eye.Up;
	switch (S.Facing)
	{
	case EStripFacing::Camera:
		if (bWay)
		{
			// Turned until the picture's right side points there. What goes to the left is mirrored instead, so sparks still fall down.
			const FVector2D D(Way | Right, Way | Down);
			if (D.SizeSquared() > 1e-6)
			{
				bMirror = D.X < 0.0;
				const FVector2D U = D.GetSafeNormal() * (bMirror ? -1.0 : 1.0);
				const FVector R = Right * U.X + Down * U.Y;
				Down = Down * U.X - Right * U.Y; Right = R;
			}
		}
		break;
	case EStripFacing::Upright:
	{
		// Only turns around the vertical. Seen from high above it would be a thin line, so there it leans back towards the camera.
		const FVector Flat = To.GetSafeNormal2D(UE_SMALL_NUMBER, Eye.Forward.GetSafeNormal2D());
		const float Steep = FMath::SmoothStep(0.55f, 0.95f, (float)FMath::Abs(To.Z));
		const FVector Level(-Flat.Y, Flat.X, 0.0);
		Right = FMath::Lerp(Level, Eye.Right, Steep).GetSafeNormal(UE_SMALL_NUMBER, Eye.Right);
		Down = FMath::Lerp(FVector::DownVector, -Eye.Up, Steep);
		Down = (Down - Right * (Down | Right)).GetSafeNormal(UE_SMALL_NUMBER, FVector::DownVector);
		if (bWay) bMirror = (Way | Right) < 0.0;
		break;
	}
	case EStripFacing::Ground:
		Right = bWay ? Way.GetSafeNormal2D(UE_SMALL_NUMBER, FVector::ForwardVector) : FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.0);
		Down = FVector(-Right.Y, Right.X, 0.0);
		break;
	case EStripFacing::Along:
	{
		const FVector Axis = bWay ? Way.GetSafeNormal() : S.IsTall() ? FVector::UpVector : Eye.Right;
		FVector Side = (Axis ^ To).GetSafeNormal(UE_SMALL_NUMBER, FVector::ZeroVector);
		if (Side.IsZero()) Side = (Axis ^ Eye.Up).GetSafeNormal(UE_SMALL_NUMBER, Eye.Right); // looks straight along it
		if (S.IsTall()) { Down = -Axis; Right = Side; }
		else { Right = Axis; Down = (Side | Eye.Up) > 0.0 ? -Side : Side; bMirror = false; } // mirrored it would go the other way
		break;
	}
	}
	const float W = S.Cell.X * Scale, H = S.Cell.Y * Scale, Flip = bMirror ? -1.f : 1.f;
	const FVector Middle = At + Right * (Flip * (0.5f - S.Middle(Which)) * W) + Down * ((0.5f - S.PivotV) * H);
	return FTransform(FMatrix(Right, Down, Right ^ Down, FVector::ZeroVector).ToQuat(), Middle, FVector(Flip * W / 100.f, H / 100.f, 1.f));
}

float AFxStrips::Fits(const FStripSheet& S, const FVector& At, float Scale, const FStripEye& Eye)
{
	if (S.Facing == EStripFacing::Ground) return Scale; // hides nothing
	const FVector D = At - Eye.At;
	const float Deep = D | Eye.Forward;
	if (Deep < 100.f) return Scale;
	// Counts in full where the road ahead is, and not at all from a third of the way to the side.
	const float Aside = FMath::Abs(float(D | Eye.Right)) / (Deep * Eye.Wide);
	const float Ahead = 1.f - FMath::SmoothStep(0.15f, 0.45f, Aside);
	if (Ahead <= 0.01f) return Scale;
	const float Tallest = FMath::Max(Room, 0.01f) * 2.f * Eye.Tall * Deep / Ahead;
	return FMath::Min(Scale, Tallest / FMath::Max(S.Cell.Y, 1.f));
}

void AFxStrips::Show(const FLive& L, float Solid, const FStripEye& Eye)
{
	const FStripSheet& S = All[L.Sheet];
	const float Part = FMath::Clamp(L.Age / L.Life, 0.f, 1.f);
	float Scale = L.Size * SizeOfAll * FMath::Lerp(1.f, L.Grow, FMath::Sqrt(Part));
	if (!L.bAnySize) Scale = Fits(S, L.At, Scale, Eye);
	int32 Frame = FMath::FloorToInt(L.Start + FMath::Max(L.Age, 0.f) * S.Fps * L.Speed + 0.001f);
	Frame = S.bLoop ? Frame % S.Frames : FMath::Min(Frame, S.Frames - 1);

	const float Deep = float((L.At - Eye.At) | Eye.Forward), W = S.Cell.X * Scale, H = S.Cell.Y * Scale;
	if (Deep < -FMath::Max(W, H)) return; // behind the camera
	// Off to the side it waits for the camera: not drawn, and it doesn't count as covering the picture.
	if (Picture && !L.bAnySize && !Picture->InFrustum(L.At, FMath::Max(W, H))) return;
	if (!L.bAnySize && Deep > 250.f && FPhoneUnseen::DistantRate() && FMath::Max(W, H) < 0.008f * Eye.Tall * Deep) return;
	if (Deep > 250.f) Covered += FMath::Min(W * H / (4.f * Eye.Wide * Eye.Tall * Deep * Deep), 1.f) * (S.Facing == EStripFacing::Ground ? 0.3f : 1.f);

	FQuad& Q = Quads.AddDefaulted_GetRef();
	Q.Sheet = L.Sheet; Q.Far = Deep;
	// What lies flat floats a little above the ground, or the ground would show through.
	Q.Where = Place(S, S.Facing == EStripFacing::Ground ? L.At + FVector(0.0, 0.0, 5.0) : L.At, Scale, L.Look, L.Way, L.Turn, L.bMirror, Eye);
	if (L.Thin != 1.f) Q.Where.SetScale3D(Q.Where.GetScale3D() * FVector(1., L.Thin, 1.));
	Put(Q.Data, L.Main); Q.Data[3] = L.Glow * GlowOfAll; Q.Data[4] = Solid; Q.Data[5] = float(L.Look * S.Frames + Frame);
	Put(Q.Data + 6, L.Bright); Put(Q.Data + 9, L.Shade);
}

void AFxStrips::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AFxStrips_Tick);
	const FFrameCost::FScope Scope(FFrameCost::Splashes);
	Super::Tick(Dt);
	if (FSpeedLab::bNoSplashes || !bArt) return;
	if (FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (FPhoneUnseen::OffscreenSkip() && Live.IsEmpty() && Now.IsEmpty() && Drawn == 0)
	{
		Millis = 0.f;
		return;
	}
	const double Began = FPlatformTime::Seconds();
	Look(Seen);
	const FViewCull& View = FViewCull::Current(GetWorld());
	Picture = FViewCull::bFxCull && FViewCull::bKeepUnseenFx && View.bValid ? &View : nullptr;
	Quads.Reset();
	Covered = 0.f;
	for (int32 i = Live.Num() - 1; i >= 0; --i)
	{
		FLive& L = Live[i];
		const float Was = L.Age;
		L.Age += Dt * SpeedOfAll;
		if (L.Age < 0.f) continue;
		if (L.Age >= L.Life) { Live.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		if (Was >= 0.f)
		{
			L.Vel *= FMath::Exp(-L.Drag * Dt);
			L.Vel.Z -= L.Gravity * Dt;
			L.At += L.Vel * Dt;
		}
		// The others are drawn with their own beginning and end.
		const bool bLoop = All[L.Sheet].bLoop;
		Show(L, L.Solid * (bLoop ? FMath::Min(FMath::Min(L.Age * 10.f, (L.Life - L.Age) * 5.f), 1.f) : 1.f), Seen);
	}
	for (const FLive& L : Now) Show(L, L.Solid, Seen);
	Now.Reset();
	Picture = nullptr;

	// Unreal doesn't sort the pieces of one mesh. The far ones go first.
	Quads.Sort([](const FQuad& A, const FQuad& B) { return A.Far > B.Far; });
	if (FPhoneUnseen::OffscreenSkip())
	{
		TBitArray<> Touched(false, All.Num());
		for (const FQuad& Q : Quads) Touched[Q.Sheet] = true;
		for (int32 s = 0; s < All.Num(); ++s)
		{
			if (Touched[s] || !All[s].Pool.IsDormant()) All[s].Pool.Begin();
		}
		for (const FQuad& Q : Quads) All[Q.Sheet].Pool.Add(Q.Where, MakeArrayView(Q.Data, Numbers));
		for (int32 s = 0; s < All.Num(); ++s)
		{
			if (Touched[s] || !All[s].Pool.IsDormant()) All[s].Pool.End();
		}
	}
	else
	{
		for (FStripSheet& S : All) S.Pool.Begin();
		for (const FQuad& Q : Quads) All[Q.Sheet].Pool.Add(Q.Where, MakeArrayView(Q.Data, Numbers));
		for (FStripSheet& S : All) S.Pool.End();
	}
	Drawn = Quads.Num();
	Millis = float((FPlatformTime::Seconds() - Began) * 1000.0);
}
