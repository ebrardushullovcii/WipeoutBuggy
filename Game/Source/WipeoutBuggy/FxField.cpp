#include "FxField.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "PhoneCpu.h"
#include "PhoneHeat.h"
#include "PhoneUnseen.h"
#include "LensRoom.h"
#include "LightShapes.h"
#include "DrivingEffects.h"
#include "SpeedSwitches.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "PuffField.h"
#include "StripFx.h"
#include "ViewCull.h"
#include "WeaponClear.h"
#include "WeaponShow.h"

namespace
{
	template <class T> T* Load(const TCHAR* Path) { return Cast<T>(FSoftObjectPath(Path).TryLoad()); }
	FORCEINLINE FQuat FastYawQuat(float YawDeg)
	{
		double S, C;
		FMath::SinCos(&S, &C, FMath::DegreesToRadians((double)YawDeg) * 0.5);
		return FQuat(0.0, 0.0, S, C);
	}
	FORCEINLINE FQuat FastUpQuat(const FVector& UnitDir)
	{
		if (UnitDir.Z <= -0.9999) return FQuat(1.0, 0.0, 0.0, 0.0);
		return FQuat(-UnitDir.Y, UnitDir.X, 0.0, 1.0 + UnitDir.Z).GetNormalized();
	}
	/** A weapon with little show has fewer bits, but always enough to see that something hit. */
	int32 Fewer(int32 Count) { return FMath::Max(FMath::RoundToInt(Count * FWeaponShow::Part(0.18f)), FMath::Min(Count, 3)); }
	/** Bits fly apart, so on average they are seen for half of their time. */
	void MeterBits(const FVector& At, int32 Count, float Size, float Seconds) { if (FWeaponShow::bMeter) FWeaponShow::Meter(At, Count * 0.5 * Size * Size, Seconds); }
}

FLinearColor AFxField::Tint(EFxLook Look)
{
	switch (Look)
	{
	case EFxLook::Snow: return FLinearColor(0.88f, 0.96f, 1.f);
	case EFxLook::Ice: return FLinearColor(0.42f, 0.84f, 1.f);
	case EFxLook::Heat: return FLinearColor(1.f, 0.46f, 0.12f);
	default: return FLinearColor(0.16f, 0.56f, 0.95f);
	}
}

AFxField::AFxField()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	Puffs = CreateDefaultSubobject<UPuffField>("Puffs");
	Puffs->SetupAttachment(RootComponent);
}

void AFxField::BeginPlay()
{
	Super::BeginPlay();
	UMaterialInterface* Puff = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Puff.M_Puff"));
	UStaticMesh* Sphere = Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	Puffs->SetStaticMesh(Sphere);
	if (Puff) Puffs->SetMaterial(0, Puff);
	Puffs->Prewarm();
	const auto Make = [&](FInstancePool& Pool, UStaticMesh* Mesh, UMaterialInterface* Look, int32 Floats, bool bShadow, int32 Cap)
	{
		if (!Mesh) return;
		Pool.Mesh = FInstancePool::Make(this, Mesh, Floats, bShadow, false, Cap, Look);
		Meshes.Add(Pool.Mesh);
	};
	Make(Balls, Sphere, Puff, 5, bCastShadows, 128);
	Make(Twisters, FLightShapes::Twister(), Puff, 5, bCastShadows, 64);
	Make(Beams, Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Cylinder.Cylinder")), Puff, 5, false, 128);
	Make(LightBeams, Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Cylinder.Cylinder")), Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Mist.M_Mist")), 5, false, 32);
	Make(Discs, Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Plane.Plane")), Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Disc.M_Disc")), 5, false, 64);
	Make(Bands, FLightShapes::Band(), Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Disc.M_Disc")), 5, false, 128);
	Make(WaveL, Load<UStaticMesh>(TEXT("/Game/Art/Items/Wave_L.Wave_L")), nullptr, 1, bCastShadows, 32);
	Make(WaveR, Load<UStaticMesh>(TEXT("/Game/Art/Items/Wave_R.Wave_R")), nullptr, 1, bCastShadows, 32);
	Make(StarsSmall, Load<UStaticMesh>(TEXT("/Game/Art/Items/XP_Small.XP_Small")), nullptr, 0, false, 256);
	Make(StarsLarge, Load<UStaticMesh>(TEXT("/Game/Art/Items/XP_Large.XP_Large")), nullptr, 0, false, 32);
	Make(Snowmen, Load<UStaticMesh>(TEXT("/Game/Art/Items/Snowman.Snowman")), nullptr, 0, bCastShadows, 16);
}

void AFxField::SyncShadows()
{
	for (FInstancePool* P : { &Balls, &Twisters, &WaveL, &WaveR, &Snowmen })
		if (P->Mesh) P->Mesh->SetCastShadow(bCastShadows);
}

void AFxField::Clear() { Shots.Reset(); Rings.Reset(); Warnings.Reset(); }

void AFxField::Throw(FFxShot Shot)
{
	Shot.Of = FWeaponShow::Of; Shot.Show = FWeaponShow::Share;
	Shot.Size *= FWeaponShow::Part(0.7f) * UPuffField::Bigger; Shot.Trail = FMath::RoundToInt(Shot.Trail * FMath::Min(FWeaponShow::Part(0.35f), 1.f));
	Shots.Add(MoveTemp(Shot));
}

void AFxField::Splash(const FVector& At, float Power, EFxLook Look, const FVector& Drift, TOptional<float> KnownGroundZ)
{
	Power *= FWeaponShow::Part(0.4f) * FWeaponShow::NearMine(At);
	if (Look != EFxLook::Heat) { Recent += 1.f; Power *= FClearFight::Splash(Recent); }
	if (FWeaponShow::bMeter) FWeaponShow::Meter(At, FMath::Square(260. * FMath::Clamp(0.28f + 0.42f * Power, 0.3f, 1.7f)), 0.6);
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, 350.f)) return;
	{
		const FWeaponShow::FScope Done(FWeaponShow::Of, 1.f); // the strips are smaller already
		if (StripFx::Splash(this, At, Power, Look, Drift, KnownGroundZ)) return;
	}
	int32 N = FMath::Clamp(FMath::RoundToInt(5 + 15 * Power), 4, 40);
	if (FPhoneCpu::Instances()) N = FMath::Max(N / 2, 2);
	const FLinearColor C = Tint(Look);
	for (int32 i = 0; i < N; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		P.Pos = At + Out * 30.f + FVector(0, 0, 20);
		P.Vel = Out * FMath::FRandRange(120.f, 520.f) * (0.5f + Power * 0.6f) + FVector(0, 0, FMath::FRandRange(180.f, 760.f) * (0.45f + Power * 0.5f)) + Drift * 0.3f;
		const bool bWhite = FMath::FRand() < 0.4f;
		P.Size = FMath::FRandRange(9.f, 34.f) * (0.7f + Power * 0.5f);
		P.Grow = 0.6f; P.Life = FMath::FRandRange(0.35f, 0.85f); P.Gravity = 1200.f; P.Drag = 0.5f;
		P.Color = bWhite ? FLinearColor(0.92f, 0.99f, 1.f) : C * FMath::FRandRange(0.9f, 1.25f);
		P.Glow = 0.25f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		Puffs->Add(P);
	}
}

void AFxField::Foam(const FVector& At, float Power)
{
	Recent += 1.f;
	Power *= FWeaponShow::Part(0.35f) * FClearFight::Splash(Recent) * FWeaponShow::NearMine(At);
	int32 N = FMath::Clamp(FMath::RoundToInt(9 * Power), 2, 16);
	if (FPhoneCpu::Instances()) N = FMath::Max(N / 2, 2);
	MeterBits(At, N, 29.f * (0.6f + 0.5f * Power), 0.5f);
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, 300.f)) return;
	for (int32 i = 0; i < N; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		P.Pos = At + Out * 25.f + FVector(0, 0, 25);
		P.Vel = Out * FMath::FRandRange(60.f, 230.f) + FVector(0, 0, FMath::FRandRange(60.f, 260.f));
		P.Size = FMath::FRandRange(16.f, 42.f) * (0.6f + 0.5f * Power);
		P.Grow = 1.2f; P.Life = FMath::FRandRange(0.35f, 0.7f); P.Gravity = 260.f; P.Drag = 2.5f;
		P.Color = FLinearColor(0.93f, 0.99f, 1.f); P.Glow = 0.22f;
		Puffs->Add(P);
	}
}

void AFxField::Confetti(const FVector& At, int32 Count)
{
	static const FLinearColor Colors[] = { { 0.9f, 0.07f, 0.02f }, { 0.98f, 0.48f, 0.02f }, { 0.01f, 0.24f, 0.23f }, { 0.95f, 0.87f, 0.63f }, { 0.4f, 0.11f, 0.89f } };
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		P.Pos = At + FMath::VRand() * 120.f;
		P.Vel = FMath::VRand() * FMath::FRandRange(200.f, 900.f) + FVector(0, 0, 700.f);
		P.Size = FMath::FRandRange(14.f, 34.f); P.Grow = 0.8f; P.Life = FMath::FRandRange(0.8f, 1.7f); P.Gravity = 700.f; P.Drag = 1.8f;
		P.Color = Colors[i % UE_ARRAY_COUNT(Colors)]; P.Glow = 0.4f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		Puffs->Add(P);
	}
}

void AFxField::Burst(const FVector& At, int32 Count, float Power, const FLinearColor& A, const FLinearColor& B, float Glow, float Gravity)
{
	Count = Fewer(Count); Power *= FWeaponShow::Part(0.55f);
	if (const float Calm = FWeaponShow::NearMine(At); Calm < 1.f) { Count = FMath::Max(FMath::RoundToInt(Count * Calm), 1); Power *= 0.5f + 0.5f * Calm; }
	if (FPhoneCpu::Instances()) Count = FMath::Max(Count / 2, FMath::Min(Count, 2));
	MeterBits(At, Count, 29.f * (0.6f + 0.5f * Power), 0.55f);
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, 350.f)) return;
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		P.Pos = At + Out * 35.f * Power + FVector(0, 0, 25.f);
		P.Vel = Out * FMath::FRandRange(150.f, 700.f) * Power + FVector(0, 0, FMath::FRandRange(200.f, 900.f) * Power);
		P.Size = FMath::FRandRange(14.f, 44.f) * (0.6f + 0.5f * Power); P.Grow = 0.5f; P.Life = FMath::FRandRange(0.35f, 0.8f); P.Gravity = Gravity; P.Drag = 1.2f;
		P.Color = (i % 5 < 3 ? A : B) * FMath::FRandRange(0.85f, 1.2f); P.Glow = Glow;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		Puffs->Add(P);
	}
}

void AFxField::Puff(const FVector& At, float Size, const FLinearColor& Color, float Life, float Solid, float Glow, const FVector& Vel)
{
	// Trails get thinner and shorter.
	if (FMath::FRand() > FWeaponShow::Part(0.2f)) return;
	Size *= FWeaponShow::Part(0.65f) * FWeaponShow::NearMine(At);
	MeterBits(At, 1, Size * 1.4f, Life);
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, FMath::Max(Size * 2.f, 200.f))) return;
	FPuff P;
	P.Pos = At; P.Vel = Vel; P.Size = Size; P.Grow = Solid < 1.f ? 2.2f : 0.4f; P.Life = Life; P.Drag = 1.5f; P.Solid = Solid; P.Color = Color; P.Glow = Glow;
	P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
	Puffs->Add(P);
}

void AFxField::Ring(const FVector& At, float Radius, const FLinearColor& Color, float Seconds)
{
	// It shows how far a hit goes, so it stays that wide. With little show the line around it stays clear, and only what's inside gets faint.
	// The material fills a disc a quarter as much as its edge, and never more than fully, so a faint one is only a line.
	const bool bLine = bThinRings && Radius > WideRing && (FWeaponShow::Of.IsNone() || FWeaponShow::Of == "Stunt");
	const float Faint = bLine ? 0.12f : FMath::Min(FWeaponShow::Part(0.22f), 1.f) * FClearFight::Ring(Rings.Num()) * FWeaponShow::NearMine(At);
	if (FWeaponShow::bMeter) FWeaponShow::Meter(At, 1.6 * Radius * Radius * 0.35 * 0.5 * Faint, Seconds); // lies flat, and fades
	FWeaponShow::Seen(At, FVector2f(Radius), 0.f, true);
	Rings.Add({ At, Radius, 0.f, Seconds, FLinearColor(Color.R, Color.G, Color.B, Faint), !FWeaponShow::Of.IsNone() });
}

void AFxField::Advance(float Dt)
{
	Clock += double(Dt); Step = Dt;
	Recent *= FMath::Exp(-Dt);
	for (FRing& R : Rings) R.Time += Dt;
	Rings.RemoveAllSwap([](const FRing& R) { return R.Time >= R.Seconds; }, EAllowShrinking::No);
	// Landing may throw more, so finished shots are pulled out first.
	ScratchLanded.Reset();
	for (int32 i = Shots.Num() - 1; i >= 0; --i)
	{
		FFxShot& S = Shots[i];
		S.Time += Dt;
		if (S.bHasTowerFlight && S.FiredBy) S.TowerFlight.Follow(*S.FiredBy, S.Look == EFxLook::Snow, S.To);
		else if (S.Follow) S.To = S.Follow();
		if (S.Time >= S.Flight) { ScratchLanded.Add(MoveTemp(S)); Shots.RemoveAtSwap(i, EAllowShrinking::No); }
	}
	for (int32 i = 0; i < ScratchLanded.Num(); ++i)
	{
		FFxShot& LandedShot = ScratchLanded[i];
		if (LandedShot.bHasTowerFlight && LandedShot.FiredBy)
		{
			const FWeaponShow::FScope Mine(LandedShot.Of, LandedShot.Show);
			LandedShot.TowerFlight.Land(*LandedShot.FiredBy, LandedShot.Look == EFxLook::Snow, LandedShot.To);
		}
		else if (LandedShot.Land)
		{
			const FWeaponShow::FScope Mine(LandedShot.Of, LandedShot.Show);
			LandedShot.Land(LandedShot.To);
		}
	}
	ScratchLanded.Reset();
	Puffs->Advance(Dt);
}

void AFxField::Wave(const FFxWave& W, bool bLeftAndRight)
{
	const FTransform T(FastYawQuat(W.Yaw - 90.f), W.At - FVector(0, 0, 40.f * W.Size * (1.f - W.Rise)), FVector(W.Size, W.Size, W.Size * FMath::Max(W.Rise, 0.02f)));
	if (FWeaponShow::bMeter && WaveL.Mesh && WaveL.Mesh->GetStaticMesh())
	{
		const FVector Half = WaveL.Mesh->GetStaticMesh()->GetBoundingBox().GetExtent() * T.GetScale3D();
		FWeaponShow::Meter(W.At, FMath::Max(Half.X, Half.Y) * Half.Z * 2., Step); // a wave is about half as full as its box
	}
	if (FWeaponShow::bReach && WaveL.Mesh && WaveL.Mesh->GetStaticMesh())
	{
		const FBox Box = WaveL.Mesh->GetStaticMesh()->GetBoundingBox();
		const FVector Half = Box.GetExtent() * T.GetScale3D(), Mid = T.TransformPosition(Box.GetCenter());
		FWeaponShow::Seen(Mid, FVector2f(Half.X, Half.Y), T.Rotator().Yaw);
		if (bLeftAndRight) FWeaponShow::Seen(W.At * 2. - Mid, FVector2f(Half.X, Half.Y), T.Rotator().Yaw);
	}
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InViewOrShadow(W.At, 650.f * W.Size, 320.f * W.Size)) return;
	const float WaveClock = float(FMath::Fmod(Clock, 10000.0));
	WaveL.Add(T, { WaveClock });
	if (bLeftAndRight) WaveR.Add(T, { WaveClock });
}

void AFxField::Beam(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Glow)
{
	const FVector D = To - From;
	const float L = D.Size();
	if (L < 1.f) return;
	Width = FLensRoom::Beam(From, To, Width * FWeaponShow::Part(0.55f) * UPuffField::Bigger);
	const FVector MidPt = From + D * 0.5;
	if (FWeaponShow::bReach) FWeaponShow::Seen(MidPt, FVector2f(float(D.Size2D()) * 0.5f, Width * 0.5f), D.Rotation().Yaw);
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(MidPt, L * 0.5f + Width)) return;
	Beams.Add(FTransform(FastUpQuat(D * (1.0 / L)), MidPt, FVector(Width / 100.f, Width / 100.f, L / 100.f)), { Color.R, Color.G, Color.B, Glow, 1.f });
}

void AFxField::LightBeam(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Glow, float Solid)
{
	const FVector D = To - From;
	const float L = D.Size();
	if (L < 1.f) return;
	Width = FLensRoom::Beam(From, To, Width * FWeaponShow::Part(0.55f) * UPuffField::Bigger);
	const FVector MidPt = From + D * 0.5;
	if (FWeaponShow::bReach) FWeaponShow::Seen(MidPt, FVector2f(float(D.Size2D()) * 0.5f, Width * 0.5f), D.Rotation().Yaw);
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(MidPt, L * 0.5f + Width)) return;
	LightBeams.Add(FTransform(FastUpQuat(D * (1.0 / L)), MidPt, FVector(Width / 100.f, Width / 100.f, L / 100.f)), { Color.R, Color.G, Color.B, Glow, Solid });
}

void AFxField::Bolt(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, int32 Seed)
{
	const FVector D = To - From;
	const float L = D.Size();
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(From + D * 0.5, L * 0.55f + Width)) return;
	FRandomStream R(Seed);
	const int32 N = FMath::Clamp(FMath::RoundToInt(L / 260.f), 3, 9);
	FVector Was = From;
	for (int32 i = 1; i <= N; ++i)
	{
		const FVector At = i == N ? To : From + D * (float(i) / N) + R.VRand() * L * 0.055f;
		Beam(Was, At, Width, Color, 4.f);
		Beam(Was, At, Width * 0.45f, FLinearColor(1, 1, 1), 9.f);
		Was = At;
	}
}

void AFxField::Cloud(const FVector& At, float Big)
{
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, 400.f)) return;
	for (int32 i = 0; i < 7; ++i)
	{
		FPuff P;
		P.Pos = At + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-60.f, 90.f)) * Big;
		P.Vel = FVector::ZeroVector; P.Size = FMath::FRandRange(150.f, 260.f) * Big; P.Grow = 0.15f; P.Life = FMath::FRandRange(0.7f, 1.2f); P.Gravity = 0.f; P.Drag = 1.f; P.Solid = 0.9f;
		P.Color = FLinearColor(0.10f, 0.13f, 0.20f) * FMath::FRandRange(0.8f, 1.5f);
		Puffs->Add(P);
	}
}

void AFxField::Tornado(const FVector& At, float Radius, float Height, float Spin)
{
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InViewOrShadow(At + FVector(0, 0, Height * 0.5f), FMath::Max(Radius * 1.5f, Height * 0.6f), Height)) return;
	// Its top is 1.7 times as wide as it hits.
	if (const float Fits = FLensRoom::Fit(At + FVector(0, 0, Height * 0.5f), FVector(Radius * 1.5f, Radius * 1.5f, Height * 0.5f)); Fits < 1.f) { Radius *= Fits; Height *= Fits; }
	if (bLightTornado)
	{
		// One closed shape, so there's never more than one layer of it to draw. Its ridges seem to climb as it turns.
		const FQuat Lean(FVector(FMath::Cos(Spin * 0.8f), FMath::Sin(Spin * 0.8f), 0), 0.07f);
		Twisters.Add(FTransform(Lean * FQuat(FVector::UpVector, Spin * 2.8f), At, FVector(Radius / 50.f, Radius / 50.f, Height / 100.f)), { 0.56f, 0.7f, 0.78f, 0.12f, 0.75f });
		return;
	}
	// A funnel of tumbling puffs, wide at the top, plus rings that make it read from far away.
	constexpr int32 N = 26;
	for (int32 i = 0; i < N; ++i)
	{
		const float H = float(i) / N, R = Radius * (0.18f + 0.82f * H * H), A = Spin * (3.2f - H) + i * 2.4f;
		const FVector P = At + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, H * Height) + FVector(FMath::Sin(Spin * 0.9f + H * 3.f), FMath::Cos(Spin * 0.7f + H * 3.f), 0) * Radius * 0.22f * H;
		const float Size = Radius * (0.28f + 0.5f * H) / 50.f, Shade = 0.75f + 0.25f * FMath::Sin(i * 1.7f);
		Balls.Add(FTransform(FRotator(Spin * 90.f, i * 40.f, 0), P, FVector(Size, Size, Size * 0.6f)), { 0.62f * Shade, 0.78f * Shade, 0.86f * Shade, 0.12f, 0.75f });
	}
}

void AFxField::Star(const FVector& At, float Yaw, float Size, bool bLarge)
{
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(At, 160.f * Size)) return;
	// Quantizing idle spin yaw on phones lets grounded XP star pools sleep 2 of every 3 frames while magnetized stars glide smoothly.
	const float DrawnYaw = FPhoneCpu::Instances() ? FMath::FloorToFloat(Yaw / 15.f) * 15.f : Yaw;
	(bLarge ? StarsLarge : StarsSmall).Add(FTransform(FastYawQuat(DrawnYaw), At, FVector(Size * FPhoneLook::Loot)));
}

void AFxField::Snowman(const FVector& At, float Yaw, float Size)
{
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InViewOrShadow(At, 200.f * Size, 240.f * Size)) return;
	Snowmen.Add(FTransform(FastYawQuat(Yaw - 90.f), At, FVector(Size)));
}

void AFxField::WarningDisc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha)
{
	if (FSpeedLab::bNoShots) return;
	if (!FDrivingEffects::bOn || !FDrivingEffects::bWarnings) { Disc(At, Radius, Color, Alpha); return; }
	// A mark beyond the camera edge must not dim a large ring on screen.
	if (!FViewCull::bFxCull || FViewCull::Current(GetWorld()).InFrustum(At, Radius + 100.f))
		Warnings.Add({ At, Radius, Color, Alpha });
}

void AFxField::Disc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha, const FQuat& Lies)
{
	DrawDisc(At, Radius, Color, Alpha, !FWeaponShow::Of.IsNone(), Lies);
}

void AFxField::Band(const FVector& From, const FVector& To, const FVector& Side, float Width, const FLinearColor& Color, float Alpha)
{
	const FVector D = To - From, Mid = From + D * .5;
	const double L = D.Size();
	if (L < 1. || Width < 1.f) return;
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(Mid, float(L) * .5f + Width)) return;
	Bands.Add(FTransform(FRotationMatrix::MakeFromXY(D, Side).ToQuat(), Mid + FVector(0, 0, 14), FVector(L / 100., Width / 100., 1.)), { Color.R, Color.G, Color.B, .6f, Alpha });
}

void AFxField::DrawDisc(const FVector& At, float Radius, const FLinearColor& Color, float Alpha, bool bWeapon, const FQuat& Lies, bool bWarns)
{
	FWeaponShow::Seen(At, FVector2f(Radius), 0.f, true);
	if (FViewCull::bFxCull && !FViewCull::Current(GetWorld()).InFrustum(At, Radius + 100.f)) return;
	// Crowd draws before weapons. Only thin friendly fills that touch a real warning.
	// Never classify a hostile ring (such as a diving kite) by its colour.
	if (bWeapon) for (FWarningDisc& Mark : Warnings)
		if (FMath::Abs(At.Z - Mark.At.Z) < 200. && FVector::DistSquared2D(At, Mark.At) < FMath::Square(Radius + Mark.Radius))
		{
			Mark.bCovered = true;
			Alpha = FMath::Min(Alpha, .12f);
		}
	if (FPhoneLook::bDotRings && !bWarns && Radius > 220.f) // small ones too: a dozen hits in a row piled up into one brown plate
	{
		if (!Ground.IsValid()) if (const TActorIterator<ACrowd> It(GetWorld()); It) Ground = *It;
		if (ACrowd* Floor = Ground.Get())
		{
			// As bright as the line around a disc, which is four times as strong as what's inside.
			const float Out = FMath::Min(Alpha * FMath::Min(FWeaponShow::Part(0.45f), 1.f) * 3.5f, 0.9f), Dot = FMath::Clamp(Radius * 0.022f, 12.f, 40.f) / 50.f;
			if (Out < 0.03f) return;
			const int32 Count = FMath::Clamp(FMath::RoundToInt(UE_TWO_PI * Radius / 190.f), 10, 64);
			for (int32 i = 0; i < Count; ++i)
			{
				float Sin, Cos;
				FMath::SinCos(&Sin, &Cos, UE_TWO_PI * i / Count);
				const FVector2f P(float(At.X) + Cos * Radius, float(At.Y) + Sin * Radius);
				Discs.Add(FTransform(FQuat::Identity, FVector(P.X, P.Y, Floor->Ground(P, float(At.Z) + 600.f) + 16.f), FVector(Dot, Dot, 1.f)), { Color.R, Color.G, Color.B, 0.6f, Out });
			}
			return;
		}
	}
	Discs.Add(FTransform(Lies, At + FVector(0, 0, 14), FVector(Radius / 50.f, Radius / 50.f, 1.f)), { Color.R, Color.G, Color.B, 0.6f, Alpha * FMath::Min(FWeaponShow::Part(0.45f), 1.f) });
}

void AFxField::Draw()
{
	const FViewCull& View = FViewCull::Current(GetWorld());
	for (const FRing& R : Rings)
	{
		const float A = R.Time / R.Seconds;
		DrawDisc(R.At, R.Radius * (0.35f + 0.65f * FMath::Sqrt(A)), R.Color, (1.f - A) * R.Color.A, R.bWeapon);
	}
	// Submit warnings last to the same instance pool, without adding another pass.
	for (const FWarningDisc& Mark : Warnings)
		DrawDisc(Mark.At, Mark.Radius, Mark.bCovered ? FLinearColor(1.f, .055f, .018f) : Mark.Color,
			Mark.bCovered ? .18f + .8f * Mark.Alpha : Mark.Alpha, false, FQuat::Identity, true);
	Warnings.Reset();
	const bool bPhoneFarFx = FPhoneUnseen::DistantRate() && View.bValid;
	for (const FFxShot& S : Shots)
	{
		const FLinearColor C = Tint(S.Look);
		int32 TrailCount = FMath::Max(S.Trail, 1);
		if (bPhoneFarFx && TrailCount > 2 && FVector::DistSquared(View.Eye, S.To) > 6000.0 * 6000.0) TrailCount = 2;
		for (int32 k = 0; k < TrailCount; ++k)
		{
			const float A = FMath::Clamp(S.Time / S.Flight - k * 0.055f, 0.f, 1.f);
			if (k > 0 && A <= 0.f) break;
			FVector P = FMath::Lerp(S.From, S.To, A);
			P.Z += S.Arch * 4.f * A * (1.f - A);
			if (FViewCull::bFxCull && !View.InViewOrShadow(P, S.Size * 1.5f + 80.f, S.Size * 2.f)) continue;
			const float Size = S.Size * (1.f - k * 0.09f) / 100.f;
			const FLinearColor K = k % 2 && S.Look == EFxLook::Water ? FLinearColor(0.8f, 0.95f, 1.f) : C;
			const float Spin = float(FMath::Fmod(Clock * 300.0, 360.0));
			Balls.Add(FTransform(FRotator(Spin, k * 50.f, 0), P, FVector(Size)), { K.R, K.G, K.B, 0.25f, 1.f });
		}
	}
	for (FInstancePool* P : { &Balls, &Twisters, &WaveL, &WaveR, &Beams, &LightBeams, &StarsSmall, &StarsLarge, &Discs, &Bands, &Snowmen }) { P->End(); P->Begin(); }
}
