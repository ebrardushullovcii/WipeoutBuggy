#include "Sea.h"
#include "PhoneCpu.h"
#include "PhonePace.h"
#include "PhoneSleep.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Async/ParallelFor.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FrameCost.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PuffField.h"
#include "ViewCull.h"

namespace
{
	const FLinearColor White(0.88f, 0.98f, 1.f), Aqua(0.35f, 0.85f, 0.95f);
	constexpr float Never = 1e6f;

	UTexture2D* Blank(UObject* Owner, int32 Wide, int32 High)
	{
		UTexture2D* T = UTexture2D::CreateTransient(Wide, High, PF_FloatRGBA);
		T->SRGB = false;
		T->CompressionSettings = TC_HDR;
		T->Filter = TF_Bilinear;
		T->AddressX = T->AddressY = TA_Clamp;
		T->NeverStream = true;
		return T;
	}

	bool IsOpenBelow(const FHitResult& Hit)
	{
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(Hit.GetComponent());
		if (!C || !C->GetStaticMesh()) return false;
		const FString Name = C->GetStaticMesh()->GetName();
		for (const TCHAR* Part : { TEXT("causeway"), TEXT("pier"), TEXT("bridge"), TEXT("deck"), TEXT("arch"), TEXT("gate"), TEXT("Breakaway") }) if (Name.Contains(Part)) return true;
		return false;
	}

	/** Grows distances outwards from every zero, in cells. */
	void Spread(TArray<float>& D, int32 W, int32 H)
	{
		if (W <= 0 || H <= 0) return;
		float* Data = D.GetData();
		constexpr float Diag = 1.4142f;
		// Forward pass (s = 1): checks (-1, 0), (0, -1), (-1, -1), (+1, -1) in that exact order.
		{
			float* Row0 = Data;
			for (int32 x = 1; x < W; ++x)
			{
				const float V = Row0[x];
				if (V > 0.f) Row0[x] = FMath::Min(V, Row0[x - 1] + 1.f);
			}
			for (int32 y = 1; y < H; ++y)
			{
				float* Row = Data + y * W;
				const float* Prev = Row - W;
				if (float V = Row[0]; V > 0.f)
				{
					V = FMath::Min(V, Prev[0] + 1.f);
					if (W > 1) V = FMath::Min(V, Prev[1] + Diag);
					Row[0] = V;
				}
				const int32 LastX = W - 1;
				for (int32 x = 1; x < LastX; ++x)
				{
					float V = Row[x];
					if (V == 0.f) continue;
					V = FMath::Min(V, Row[x - 1] + 1.f);
					V = FMath::Min(V, Prev[x] + 1.f);
					V = FMath::Min(V, Prev[x - 1] + Diag);
					V = FMath::Min(V, Prev[x + 1] + Diag);
					Row[x] = V;
				}
				if (LastX > 0)
				{
					if (float V = Row[LastX]; V > 0.f)
					{
						V = FMath::Min(V, Row[LastX - 1] + 1.f);
						V = FMath::Min(V, Prev[LastX] + 1.f);
						V = FMath::Min(V, Prev[LastX - 1] + Diag);
						Row[LastX] = V;
					}
				}
			}
		}
		// Backward pass (s = -1): checks (+1, 0), (0, +1), (+1, +1), (-1, +1) in that exact order.
		{
			const int32 LastX = W - 1;
			float* RowLast = Data + (H - 1) * W;
			for (int32 x = LastX - 1; x >= 0; --x)
			{
				const float V = RowLast[x];
				if (V > 0.f) RowLast[x] = FMath::Min(V, RowLast[x + 1] + 1.f);
			}
			for (int32 y = H - 2; y >= 0; --y)
			{
				float* Row = Data + y * W;
				const float* Next = Row + W;
				if (float V = Row[LastX]; V > 0.f)
				{
					V = FMath::Min(V, Next[LastX] + 1.f);
					if (LastX > 0) V = FMath::Min(V, Next[LastX - 1] + Diag);
					Row[LastX] = V;
				}
				for (int32 x = LastX - 1; x >= 1; --x)
				{
					float V = Row[x];
					if (V == 0.f) continue;
					V = FMath::Min(V, Row[x + 1] + 1.f);
					V = FMath::Min(V, Next[x] + 1.f);
					V = FMath::Min(V, Next[x + 1] + Diag);
					V = FMath::Min(V, Next[x - 1] + Diag);
					Row[x] = V;
				}
				if (LastX > 0)
				{
					if (float V = Row[0]; V > 0.f)
					{
						V = FMath::Min(V, Row[1] + 1.f);
						V = FMath::Min(V, Next[0] + 1.f);
						V = FMath::Min(V, Next[1] + Diag);
						Row[0] = V;
					}
				}
			}
		}
	}
}

ASea::ASea()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork; // after the camera has moved
	Sheet = CreateDefaultSubobject<UStaticMeshComponent>("Sheet");
	RootComponent = Sheet;
	Sheet->SetMobility(EComponentMobility::Movable);
	Sheet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sheet->SetGenerateOverlapEvents(false);
	Sheet->SetCanEverAffectNavigation(false);
	Sheet->SetCastShadow(false);
	Drops = CreateDefaultSubobject<UPuffField>("Drops");
	Drops->SetupAttachment(Sheet);
	Mist = CreateDefaultSubobject<UPuffField>("Mist");
	Mist->SetupAttachment(Sheet);
}

ASea* ASea::Get(const UWorld* World)
{
	if (TActorIterator<ASea> It(World); It) return *It;
	return nullptr;
}

void ASea::BeginPlay()
{
	Super::BeginPlay();
	Drops->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Sphere.Sphere")).TryLoad()));
	if (auto* M = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Drop.M_Drop")).TryLoad())) Drops->SetMaterial(0, M);
	Drops->Prewarm();
	Mist->SetStaticMesh(Drops->GetStaticMesh());
	if (auto* M = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Mist.M_Mist")).TryLoad())) Mist->SetMaterial(0, M);
	Mist->Prewarm();

	FeelGround();
	Now.SetNumZeroed(Side * Side); Before.SetNumZeroed(Side * Side); Foam.SetNumZeroed(Side * Side);
	RippleMap = Blank(this, Side, Side);
	RippleMap->UpdateResource();

	if (Sheet->GetMaterial(0)) Look = Sheet->CreateDynamicMaterialInstance(0);
	if (!Look) return;
	const FVector2f Size(W * Grain, H * Grain);
	Look->SetTextureParameterValue("Floor", FloorMap);
	Look->SetTextureParameterValue("Ripples", RippleMap);
	Look->SetVectorParameterValue("Box", FLinearColor(AreaMin.X * .01f, AreaMin.Y * .01f, 100.f / Size.X, 100.f / Size.Y));
	Look->SetScalarParameterValue("Open", 1.f);
	Refresh();
}

void ASea::Refresh()
{
	if (!Look) return;
	Look->SetScalarParameterValue("Tall", FMath::Max(Waves, 0.f));
	Look->SetScalarParameterValue("Murk", 1.f / FMath::Max(Clear, .05f));
	Look->SetScalarParameterValue("Soft", bFlood ? FMath::Max(Softness, 0.f) : 0.f);
	if (TActorIterator<ADirectionalLight> It(GetWorld()); It)
	{
		const FVector Sun = -It->GetActorForwardVector();
		Look->SetVectorParameterValue("Sun", FLinearColor(Sun.X, Sun.Y, Sun.Z));
	}
}

void ASea::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Work.IsValid()) Work.Wait();
	if (FindWork.IsValid()) FindWork.Wait();
	if (Finding && Finding->Picture) FMemory::Free(Finding->Picture);
	Finding.Reset();
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------- the ground under it

void ASea::FeelGround()
{
	const double Start = FPlatformTime::Seconds();
	const FVector Size = AreaMax - AreaMin;
	Grain = FMath::Max(125.f, (float)FMath::Max(Size.X, Size.Y) / 1100.f);
	W = FMath::Max(FMath::CeilToInt(Size.X / Grain), 8);
	H = FMath::Max(FMath::CeilToInt(Size.Y / Grain), 8);
	Ground.SetNumUninitialized(W * H);
	const float Level = FeltAt = ShoreFor = GetActorLocation().Z;
	const UWorld* World = GetWorld();
	const FCollisionObjectQueryParams Fixed(ECC_WorldStatic);
	ParallelFor(H, [&](int32 y)
	{
		FCollisionQueryParams Q(SCENE_QUERY_STAT(SeaFloor), true);
		FHitResult Hit;
		for (int32 x = 0; x < W; ++x)
		{
			const FVector P(AreaMin.X + (x + .5f) * Grain, AreaMin.Y + (y + .5f) * Grain, Level);
			const bool bAny = World->LineTraceSingleByObjectType(Hit, P + FVector(0, 0, 9000), P - FVector(0, 0, Deepest), Fixed, Q);
			float G = bAny ? Hit.ImpactPoint.Z - Level : -Deepest;
			// Under a bridge or a pier the water goes on. Rocks, hulls and towers stand in it.
			if (G > 90.f && IsOpenBelow(Hit) && World->LineTraceSingleByObjectType(Hit, P + FVector(0, 0, 90), P - FVector(0, 0, Deepest), Fixed, Q)) G = Hit.ImpactPoint.Z - Level;
			Ground[y * W + x] = G;
		}
	});

	FindShore(Ground, Shore);
	FindFlow(Currents);
	FloorMap = Blank(this, W, H);
	FTexture2DMipMap& Mip = FloorMap->GetPlatformData()->Mips[0];
	FFloat16Color* Out = static_cast<FFloat16Color*>(Mip.BulkData.Lock(LOCK_READ_WRITE));
	for (int32 i = 0; i < W * H; ++i) Out[i] = FFloat16Color(FLinearColor(Ground[i] * .01f, FMath::Clamp(Shore[i], -20.f, 400.f), Currents[i].X, Currents[i].Y));
	Mip.BulkData.Unlock();
	FloorMap->UpdateResource();
	UE_LOG(LogTemp, Display, TEXT("Sea: felt %d x %d spots in %.0f ms"), W, H, (FPlatformTime::Seconds() - Start) * 1000.0);
}

void ASea::FindShore(const TArray<float>& High, TArray<float>& Out) const
{
	const int32 N = W * H;
	TArray<float> ToLand, ToWater;
	ToLand.SetNumUninitialized(N); ToWater.SetNumUninitialized(N);
	const float* HighPtr = High.GetData();
	float* LandPtr = ToLand.GetData();
	float* WaterPtr = ToWater.GetData();
	for (int32 i = 0; i < N; ++i)
	{
		const bool bLand = HighPtr[i] > 0.f;
		LandPtr[i] = bLand ? 0.f : Never;
		WaterPtr[i] = bLand ? Never : 0.f;
	}
	Spread(ToLand, W, H); Spread(ToWater, W, H);
	Out.SetNumUninitialized(N);
	float* OutPtr = Out.GetData();
	const float Scale = Grain * .01f;
	for (int32 i = 0; i < N; ++i) OutPtr[i] = (HighPtr[i] > 0.f ? .5f - WaterPtr[i] : LandPtr[i] - .5f) * Scale;
}

void ASea::SetLevel(float Z)
{
	const FVector At = GetActorLocation();
	if (!FMath::IsNearlyEqual((float)At.Z, Z, .01f)) SetActorLocation(FVector(At.X, At.Y, Z));
	const bool bEmpty = Z < FeltAt - Deepest;
	if (Sheet->IsVisible() == bEmpty) Sheet->SetVisibility(!bEmpty);
	if (!bEmpty) ShowShore();
}

void ASea::ShowShore()
{
	if (Ground.IsEmpty() || !FloorMap) return;
	if (Finding)
	{
		if (!FindWork.IsCompleted()) return;
		Shore = MoveTemp(Finding->Far);
		ShoreFor = Finding->Level;
		if (Finding->Picture && FloorMap->GetResource())
		{
			// Unreal frees the picture once the graphics card has it.
			FUpdateTextureRegion2D* All = new FUpdateTextureRegion2D(0, 0, 0, 0, W, H);
			FloorMap->UpdateTextureRegions(0, 1, All, W * sizeof(FFloat16Color), sizeof(FFloat16Color), reinterpret_cast<uint8*>(Finding->Picture),
				[](uint8* Data, const FUpdateTextureRegion2D* Region) { FMemory::Free(Data); delete Region; });
		}
		else if (Finding->Picture) FMemory::Free(Finding->Picture);
		Finding.Reset();
	}
	const float Level = GetActorLocation().Z;
	const double Time = FPlatformTime::Seconds();
	if (FMath::Abs(Level - ShoreFor) < 4.f || Time < NextShore) return;
	NextShore = Time + .2;
	Finding = MakeShared<FNewShore>();
	Finding->Level = Level;
	FindWork = FPhoneSleep::LaunchFrugal(TEXT("Shoreline"), [this, New = Finding]
	{
		TArray<float> High;
		High.SetNumUninitialized(W * H);
		for (int32 i = 0; i < W * H; ++i) High[i] = Ground[i] + FeltAt - New->Level;
		FindShore(High, New->Far);
		// A river that has drowned doesn't run any more, and neither does one whose lake is gone.
		const float Run = 1.f - FMath::SmoothStep(100.f, 300.f, FMath::Abs(New->Level - FeltAt));
		New->Picture = static_cast<FFloat16Color*>(FMemory::Malloc(W * H * sizeof(FFloat16Color)));
		for (int32 i = 0; i < W * H; ++i) New->Picture[i] = FFloat16Color(FLinearColor(High[i] * .01f, FMath::Clamp(New->Far[i], -20.f, 400.f), Currents[i].X * Run, Currents[i].Y * Run));
	});
}

void ASea::FindFlow(TArray<FVector2f>& Flow) const
{
	Flow.SetNumZeroed(W * H);
	for (const FSeaFall& Fall : Falls)
	{
		// Walk outwards through the water from where it lands. The same amount passes every step, so narrow places run fast.
		TArray<float> Far; Far.Init(Never, W * H);
		TArray<TPair<float, int32>> Open;
		const auto Less = [](const TPair<float, int32>& A, const TPair<float, int32>& B) { return A.Key < B.Key; };
		for (int32 y = 0; y < H; ++y) for (int32 x = 0; x < W; ++x)
		{
			const FVector D = FVector(AreaMin.X + (x + .5f) * Grain, AreaMin.Y + (y + .5f) * Grain, 0) - Fall.Foot;
			if (Ground[y * W + x] > 0.f || FMath::Abs(D | Fall.Across) > Fall.Width * .5f || FMath::Abs(D | Fall.Face) > 250.f) continue;
			Far[y * W + x] = 0.f;
			Open.HeapPush({ 0.f, y * W + x }, Less);
		}
		const int32 Most = FMath::CeilToInt(22000.f / Grain);
		while (Open.Num())
		{
			TPair<float, int32> Top;
			Open.HeapPop(Top, Less, EAllowShrinking::No);
			if (Top.Key > Far[Top.Value] || Top.Key > Most) continue;
			const int32 x = Top.Value % W, y = Top.Value / W;
			for (int32 dy = -1; dy <= 1; ++dy) for (int32 dx = -1; dx <= 1; ++dx)
			{
				const int32 X = x + dx, Y = y + dy, i = Y * W + X;
				if ((!dx && !dy) || X < 0 || Y < 0 || X >= W || Y >= H || Ground[i] > 0.f) continue;
				const float D = Top.Key + (dx && dy ? 1.4142f : 1.f);
				if (D < Far[i]) { Far[i] = D; Open.HeapPush({ D, i }, Less); }
			}
		}
		TArray<float> Wide; Wide.SetNumZeroed(Most + 4);
		for (float D : Far) if (D <= Most) Wide[(int32)D] += Grain * .01f;
		for (int32 y = 1; y < H - 1; ++y) for (int32 x = 1; x < W - 1; ++x)
		{
			const int32 i = y * W + x;
			if (Far[i] > Most) continue;
			const auto At = [&](int32 k) { return Far[k] < Never ? Far[k] : Far[i]; };
			const FVector2f Way = FVector2f(At(i + 1) - At(i - 1), At(i + W) - At(i - W)).GetSafeNormal();
			float Sum = 0.f; int32 N = 0;
			for (int32 k = FMath::Max((int32)Far[i] - 3, 0); k <= FMath::Min((int32)Far[i] + 3, Most); ++k) { Sum += Wide[k]; ++N; }
			Flow[i] += Way * FMath::Min(2.6f, Fall.Width * .01f * 3.f / FMath::Max(Sum / N, 4.f));
		}
	}
	for (int32 Pass = 0; Pass < 3; ++Pass)
	{
		const TArray<FVector2f> Old = Flow;
		for (int32 y = 1; y < H - 1; ++y) for (int32 x = 1; x < W - 1; ++x)
		{
			const int32 i = y * W + x;
			Flow[i] = (Old[i] * 2.f + Old[i - 1] + Old[i + 1] + Old[i - W] + Old[i + W]) / 6.f;
		}
	}
}

int32 ASea::Cell(const FVector& Where) const
{
	return FMath::Clamp((int32)((Where.Y - AreaMin.Y) / Grain), 0, H - 1) * W + FMath::Clamp((int32)((Where.X - AreaMin.X) / Grain), 0, W - 1);
}
float ASea::GroundAt(const FVector& Where) const { return Ground.IsEmpty() ? 0.f : Ground[Cell(Where)] + FeltAt - (float)GetActorLocation().Z; }
float ASea::ShoreAt(const FVector& Where) const { return Shore.IsEmpty() ? 0.f : Shore[Cell(Where)]; }

// ---------------------------------------------------------------- ripples

void ASea::Disturb(const FVector& At, const FVector& Velocity, float Radius, float Power, float Sixtieths)
{
	// Too far away to be seen. It would only keep the water awake.
	const float Reach = Side * Fine * .5f + Radius * 2.f + 300.f;
	if (FMath::Abs(At.X - Middle.X) > Reach || FMath::Abs(At.Y - Middle.Y) > Reach) return;
	const float Speed = Velocity.Size2D() * .01f;
	FPoke P;
	P.At = FVector2f(FVector2D(At));
	P.Radius = Radius;
	P.Push = Power * FMath::Min(Speed / 16.f, 1.3f) * .05f * FMath::Min(Sixtieths, 3.f); // the same wake at any frame rate
	P.Foam = Power * FMath::Clamp((Speed - 1.5f) / 9.f, 0.f, 1.f);
	Pokes.Add(P);
	Quiet = 0.f;
}

void ASea::MoveWindow(const FVector& Eye)
{
	const FIntPoint Want(FMath::FloorToInt(Eye.X / Fine) - Side / 2, FMath::FloorToInt(Eye.Y / Fine) - Side / 2);
	const bool bFirst = Corner.X == MAX_int32;
	const FIntPoint D = bFirst ? FIntPoint::ZeroValue : Want - Corner;
	if (!bFirst && FMath::Abs(D.X) < 6 && FMath::Abs(D.Y) < 6) return;
	const bool bFresh = bFirst || FMath::Abs(D.X) >= Side || FMath::Abs(D.Y) >= Side;
	Corner = Want;
	for (TArray<float>* A : { &Now, &Before, &Foam })
	{
		TArray<float> Old = MoveTemp(*A);
		A->SetNumZeroed(Side * Side);
		if (bFresh) continue;
		for (int32 y = FMath::Max(0, -D.Y); y < FMath::Min(Side, Side - D.Y); ++y)
		{
			const int32 x0 = FMath::Max(0, -D.X), n = Side - FMath::Abs(D.X);
			FMemory::Memcpy(A->GetData() + y * Side + x0, Old.GetData() + (y + D.Y) * Side + x0 + D.X, n * sizeof(float));
		}
	}
}

// Runs on a worker thread while the frame goes on. One step is a sixtieth of a second.
void ASea::Step()
{
	for (const FPoke& P : Doing)
	{
		const FVector2f C(P.At.X / Fine - Corner.X, P.At.Y / Fine - Corner.Y);
		const float R = FMath::Max(P.Radius / Fine, 1.f);
		for (int32 y = FMath::Max(1, (int32)(C.Y - R * 2)); y <= FMath::Min(Side - 2, (int32)(C.Y + R * 2) + 1); ++y)
			for (int32 x = FMath::Max(1, (int32)(C.X - R * 2)); x <= FMath::Min(Side - 2, (int32)(C.X + R * 2) + 1); ++x)
			{
				const float K = FMath::Exp(-(FMath::Square(x + .5f - C.X) + FMath::Square(y + .5f - C.Y)) / (R * R));
				const int32 i = y * Side + x;
				Now[i] -= P.Push * K;
				Foam[i] = FMath::Max(Foam[i], P.Foam * FMath::Min(K * 1.25f, 1.f));
			}
	}
	Doing.Reset();
	constexpr float C2 = 0.085f; // waves run at about 5.8 m/s
	NextBuf.SetNumUninitialized(Side * Side, EAllowShrinking::No);
	SoftBuf.SetNumUninitialized(Side * Side, EAllowShrinking::No);
	// Clear border rows/columns once per step instead of zeroing the entire 144 KB buffer.
	FMemory::Memzero(NextBuf.GetData(), Side * sizeof(float));
	FMemory::Memzero(NextBuf.GetData() + (Side - 1) * Side, Side * sizeof(float));
	FMemory::Memzero(SoftBuf.GetData(), Side * sizeof(float));
	FMemory::Memzero(SoftBuf.GetData() + (Side - 1) * Side, Side * sizeof(float));
	for (int32 y = 1; y < Side - 1; ++y)
	{
		const float* N = Now.GetData() + y * Side; const float* B = Before.GetData() + y * Side; const float* F = Foam.GetData() + y * Side;
		float* O = NextBuf.GetData() + y * Side; float* S = SoftBuf.GetData() + y * Side;
		O[0] = O[Side - 1] = 0.f;
		S[0] = S[Side - 1] = 0.f;
		for (int32 x = 1; x < Side - 1; ++x)
		{
			const float Lap = N[x - 1] + N[x + 1] + N[x - Side] + N[x + Side] - 4.f * N[x];
			O[x] = (N[x] + (N[x] - B[x]) * .985f + C2 * Lap) * .993f;
			S[x] = (F[x] + .035f * (F[x - 1] + F[x + 1] + F[x - Side] + F[x + Side] - 4.f * F[x])) * .983f;
		}
	}
	Swap(Before, Now);
	Swap(Now, NextBuf);
	Swap(Foam, SoftBuf);
}

void ASea::Show()
{
	// Test drives run without graphics. Then nobody picks the picture up or frees it, and a long test filled the whole memory.
	if (!RippleMap || !RippleMap->GetResource()) return;
	const int32 Bytes = Side * Side * sizeof(FFloat16Color);
	FFloat16Color* Out = static_cast<FFloat16Color*>(FMemory::Malloc(Bytes));
	for (int32 y = 0; y < Side; ++y) for (int32 x = 0; x < Side; ++x)
	{
		const int32 i = y * Side + x;
		const bool bRim = !x || !y || x == Side - 1 || y == Side - 1;
		const float K = 100.f / (2.f * Fine);
		Out[i] = FFloat16Color(bRim ? FLinearColor(0, 0, 0, 0) : FLinearColor(Now[i], Foam[i], (Now[i + 1] - Now[i - 1]) * K, (Now[i + Side] - Now[i - Side]) * K));
	}
	static const FUpdateTextureRegion2D All(0, 0, 0, 0, Side, Side);
	RippleMap->UpdateTextureRegions(0, 1, &All, Side * sizeof(FFloat16Color), sizeof(FFloat16Color), reinterpret_cast<uint8*>(Out), [](uint8* Data, const FUpdateTextureRegion2D*) { FMemory::Free(Data); });
	if (Look) Look->SetVectorParameterValue("Wake", FLinearColor(Corner.X * Fine * .01f, Corner.Y * Fine * .01f, 100.f / (Side * Fine), 0));
}

void ASea::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ASea_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Water);
	Super::Tick(Dt);
	Dt = FMath::Min(Dt, 0.05f); // a long picture is followed by a normal one, not by a burst of drops
	if (FSpeedLab::bNoWater) return;
	if (FPhoneSleep::IsWorldQuiet(GetWorld())) return;
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	const FViewCull& View = FViewCull::Current(GetWorld());
	const bool bUseView = FViewCull::bCutSafe && View.bHasCamera;
	if (!bUseView && !Cam) return;
	const FVector Eye = bUseView ? View.Eye : Cam->GetCameraLocation();
	const FVector Fwd = bUseView ? View.Forward : Cam->GetCameraRotation().Vector();
	if (!FPhoneSleep::SleepIdle() || FVector2D::DistSquared(FVector2D(Eye.X, Eye.Y), LastSheetXY) > 1.0)
	{
		LastSheetXY = FVector2D(Eye.X, Eye.Y);
		Sheet->SetWorldLocation(FVector(Eye.X, Eye.Y, GetActorLocation().Z));
		Sheet->ResetSceneVelocity(); // the sheet follows the camera, the water on it doesn't
	}
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FMath::Min(FPhonePace::StepDt(), 0.05f);

	const float Level = GetActorLocation().Z;
	const FVector Front = Eye + Fwd.GetSafeNormal2D() * 1500.f;
	Middle = FVector2f(Front.X, Front.Y);
	if (Work.IsValid()) Work.Wait();
	Quiet += Dt;

	// ---- Waterfalls churn up the water, throw drops and hang in a cloud of mist
	const float SeaNow = GetWorld()->GetTimeSeconds();
	const bool bCheckFalls = !Falls.IsEmpty() && (!FPhoneSleep::SleepIdle() || SeaNow >= FallsSleepUntil);
	bool bAnyNearFall = false;
	if (bCheckFalls) for (const FSeaFall& F : Falls)
	{
		const float Far = FVector::Dist(Eye, F.Foot);
		if (Far > 16000.f) continue;
		bAnyNearFall = true;
		const bool bLow = F.Foot.Z < Level + 150.f;
		const FVector Foot(F.Foot.X, F.Foot.Y, FMath::Max(F.Foot.Z, Level));
		for (int32 k = 0; bLow && k < 3; ++k)
		{
			Disturb(Foot + F.Across * FMath::FRandRange(-.5f, .5f) * F.Width + F.Face * FMath::FRandRange(-60.f, 220.f), FVector(900, 0, 0), FMath::FRandRange(60.f, 130.f), FMath::FRandRange(.5f, 1.1f), Dt * 60.f);
		}
		if (!View.CanSpawnUnseenFx(F.Foot, F.Width * 0.7f + 450.f)) continue;
		const float Few = 1.f - .6f * FMath::Clamp(Far / 16000.f, 0.f, 1.f);
		MistDebt += Dt * F.Width * .035f * Few;
		for (; MistDebt >= 1.f; MistDebt -= 1.f)
		{
			FPuff P;
			P.Pos = Foot + F.Across * FMath::FRandRange(-.52f, .52f) * F.Width + F.Face * FMath::FRandRange(-40.f, 160.f) + FVector(0, 0, FMath::FRandRange(0.f, 90.f));
			P.Vel = F.Face * FMath::FRandRange(60.f, 330.f) + F.Across * FMath::FRandRange(-90.f, 90.f) + FVector(0, 0, FMath::FRandRange(90.f, 300.f));
			P.Size = FMath::FRandRange(190.f, 380.f); P.Grow = 2.2f; P.Solid = .5f; P.Life = FMath::FRandRange(1.3f, 2.8f); P.Drag = 1.1f; P.Gravity = 30.f;
			P.Color = White; P.Glow = .9f;
			Mist->Add(P);
		}
		DropDebt += Dt * F.Width * .05f * Few;
		for (; DropDebt >= 1.f; DropDebt -= 1.f)
		{
			FPuff P;
			P.Pos = Foot + F.Across * FMath::FRandRange(-.5f, .5f) * F.Width + F.Face * FMath::FRandRange(0.f, 120.f);
			P.Vel = F.Face * FMath::FRandRange(80.f, 480.f) + F.Across * FMath::FRandRange(-160.f, 160.f) + FVector(0, 0, FMath::FRandRange(250.f, 760.f));
			P.Size = FMath::FRandRange(7.f, 24.f); P.Grow = .6f; P.Life = FMath::FRandRange(.5f, 1.1f); P.Gravity = 1100.f; P.Drag = .3f;
			P.Color = FMath::FRand() < .7f ? White : Aqua; P.Glow = .25f;
			Drops->Add(P);
		}
	}
	if (bCheckFalls && !bAnyNearFall && FPhoneSleep::SleepIdle())
	{
		const float Step = FPhoneSleep::WeatherLightStep();
		FallsSleepUntil = SeaNow + (Step > 0.f ? Step : 0.2f);
	}
	Drops->Advance(Dt);
	Mist->Advance(Dt);

	if (Quiet > 6.f || !RippleMap) { Pokes.Reset(); return; }
	const uint64 RippleFrame = FPhonePace::IsPacing() ? FPhonePace::FullFrameCount() : GFrameCounter;
	if (FPhoneCpu::Instances() && (RippleFrame & 1)) return; // 30 Hz ripple updates + texture uploads on phone
	if (bStepped) Show(); // nothing new to send otherwise
	bStepped = false;
	MoveWindow(Front);
	const bool bPhoneInst = FPhoneCpu::Instances();
	Debt = FMath::Min(Debt + Dt * 60.f, 3.f);
	const int32 Steps = bPhoneInst ? 1 : (int32)Debt;
	Debt = bPhoneInst ? 0.f : (Debt - Steps);
	if (Steps < 1) return;
	Swap(Doing, Pokes);
	Pokes.Reset();
	bStepped = true;
	Work = FPhoneSleep::LaunchFrugal(TEXT("Ripples"), [this, Steps] { for (int32 i = 0; i < Steps; ++i) Step(); });
}

// ---------------------------------------------------------------- drops

void ASea::Splash(const FVector& At, const FVector& Along, float Power, int32 Count)
{
	// Keep water ripples propagating even when the splash happens off-screen so turning toward it never reveals flat water.
	Disturb(At, FVector(1400.f * Power, 0, 0), 70.f + 70.f * Power, FMath::Min(Power * 1.6f, 2.5f));
	if (!FViewCull::Current(GetWorld()).CanSpawnUnseenFx(At, 400.f)) return;
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		const bool bMist = i % 9 == 0;
		P.Pos = At + Out * FMath::FRandRange(10.f, 70.f) * Power;
		P.Vel = Along * FMath::FRandRange(.25f, .6f) + Out * FMath::FRandRange(80.f, 460.f) * Power + FVector(0, 0, FMath::FRandRange(180.f, bMist ? 420.f : 980.f) * Power);
		P.Size = bMist ? FMath::FRandRange(110.f, 210.f) * Power : FMath::FRandRange(7.f, 30.f);
		P.Grow = bMist ? 2.2f : .55f;
		P.Solid = bMist ? .26f : 1.f;
		P.Life = bMist ? FMath::FRandRange(.4f, .75f) : FMath::FRandRange(.5f, 1.15f);
		P.Gravity = bMist ? 200.f : 1250.f;
		P.Drag = bMist ? 2.f : .35f;
		P.Color = FMath::FRand() < .7f ? White : Aqua;
		P.Glow = bMist ? .8f : .25f;
		(bMist ? Mist : Drops)->Add(P);
	}
}

void ASea::Spray(const FVector& At, const FVector& Velocity, float Amount, float Dt)
{
	const float Speed = Velocity.Size2D() * .01f;
	if (Speed < 2.5f) return;
	const FVector Way = Velocity.GetSafeNormal2D(), Out = Way ^ FVector::UpVector;
	SprayDebt += Dt * Amount * FMath::Min(Speed, 26.f) * 2.4f;
	for (; SprayDebt >= 1.f; SprayDebt -= 1.f)
	{
		// Two fans to the sides and a tail that hangs behind
		FPuff P;
		const float S = FMath::RandBool() ? 1.f : -1.f;
		const bool bMist = FMath::FRand() < .16f;
		P.Pos = At + Out * S * FMath::FRandRange(5.f, 35.f) + Way * FMath::FRandRange(-30.f, 30.f);
		P.Vel = Velocity * FMath::FRandRange(.12f, .42f) + Out * S * Speed * FMath::FRandRange(6.f, 26.f) + FVector(0, 0, Speed * FMath::FRandRange(8.f, bMist ? 18.f : 32.f) + 60.f);
		P.Size = bMist ? FMath::FRandRange(80.f, 150.f) : FMath::FRandRange(6.f, 24.f);
		P.Grow = bMist ? 2.4f : .6f;
		P.Solid = bMist ? .36f : 1.f;
		P.Life = bMist ? FMath::FRandRange(.35f, .7f) : FMath::FRandRange(.4f, .95f);
		P.Gravity = bMist ? 150.f : 1200.f;
		P.Drag = bMist ? 2.4f : .4f;
		P.Color = FMath::FRand() < .75f ? White : Aqua;
		P.Glow = bMist ? .8f : .22f;
		(bMist ? Mist : Drops)->Add(P);
	}
}
