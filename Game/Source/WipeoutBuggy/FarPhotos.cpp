#include "FarPhotos.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "RenderingThread.h"
#include "TextureResource.h"
#include "TuneMenu.h"

namespace FarPhotoParts
{
	/** From how far above the photos are taken. The car's camera sees far surfers from only a few degrees up. */
	constexpr float Pitches[] = { -4.f, -13.f, -26.f, -45.f };
	/** Half a cell on the stage, in cm, and how far away the camera stands. */
	constexpr float Half = 100.f, Away = 20000.f;

	static FTunePageMaker Page(TEXT("Far crowd as photos"), 54, [](FTunePage& P, UTunePanel&)
	{
		using F = FFarPhotos;
		P.Group = ETuneGroup::Picture;
		P.Switch(TEXT("Far surfers are photos"), "FarPhotos", [] { return F::On(); }, [](bool b) { F::Mode = b ? 1 : 0; }).Starts(F::PlatformDefault() ? 1.0 : 0.0).EveryCar();
		P.Number(TEXT("From how far away"), TEXT("m"), "FarPhotosFrom", 5, 10, 150, 0, [] { return F::FromMetres; }, [](double V) { F::FromMetres = float(V); }).EveryCar();
		P.Number(TEXT("Pictures between two photos"), TEXT(""), "FarPhotosEvery", 1, 1, 30, 0, [] { return F::Every; }, [](double V) { F::Every = FMath::RoundToInt(V); }).EveryCar();
		P.Number(TEXT("New photo when the camera has turned"), TEXT("°"), "FarPhotosOld", 10, 10, 180, 0, [] { return F::OldAfter; }, [](double V) { F::OldAfter = float(V); }).EveryCar();
	});
}

bool FFarPhotos::PlatformDefault()
{
	const bool bDefault = []
	{
		int32 Want = -1;
		if (FParse::Value(FCommandLine::Get(), TEXT("FarPhotos="), Want)) return Want > 0;
		if (FParse::Param(FCommandLine::Get(), TEXT("FarPhotos"))) return true;
		bool bIni = false;
		return GConfig && GConfig->GetBool(TEXT("WipeoutBuggy.Picture"), TEXT("FarPhotos"), bIni, GGameIni) && bIni;
	}();
	return bDefault;
}

#if defined(WB_HARNESS)
void FFarPhotos::Begin(ACrowd&, const FVector&, const FVector&) {}
bool FFarPhotos::Add(ACrowd&, const FSurfer&, int32, const FTransform&, TConstArrayView<float>) { return false; }
void FFarPhotos::End(ACrowd&) {}
void FFarPhotos::Clear() {}
#else

void FFarPhotos::Clear()
{
	Models.Reset(); Where.Reset(); Cells.Reset(); Waiting.Reset(); Old.Reset(); InShot.Reset();
	Cards = FInstancePool();
	Lens.Reset(); Sheet.Reset(); Shot.Reset();
	bActive = bFailed = false;
}

bool FFarPhotos::Prepare(ACrowd& Crowd)
{
	if (Cards.Mesh) return true;
	if (bFailed || !FApp::CanEverRender()) return false;
	bFailed = true;
	const FString Paint = TEXT("/Game/Art/Phone/M_FarPhotos");
	UMaterialInterface* Base = FPackageName::DoesPackageExist(Paint) ? LoadObject<UMaterialInterface>(nullptr, *Paint) : nullptr;
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (!Base || !Plane) { UE_LOG(LogTemp, Warning, TEXT("Far photos: no paint, run Tools/build_far_photos.py")); return false; }

	const auto MakeSheet = [&Crowd](int32 W, int32 H)
	{
		UTextureRenderTarget2D* T = NewObject<UTextureRenderTarget2D>(&Crowd, NAME_None, RF_Transient);
		T->ClearColor = FLinearColor::Black;
		T->Filter = TF_Nearest;
		T->bAutoGenerateMips = false;
		T->InitCustomFormat(W, H, PF_FloatR11G11B10, true);
		T->UpdateResourceImmediate(true);
		return T;
	};
	Sheet.Reset(MakeSheet(Columns * Dots, Rows * Dots));
	Shot.Reset(MakeSheet(ShotColumns * Dots, ShotRows * Dots));

	UMaterialInstanceDynamic* Mine = UMaterialInstanceDynamic::Create(Base, &Crowd);
	Mine->SetTextureParameterValue("Photos", Sheet.Get());
	Cards.Mesh = FInstancePool::Make(&Crowd, Plane, 4, false, false, 64, Mine);
	Crowd.Meshes.Add(Cards.Mesh);

	USceneCaptureComponent2D* L = NewObject<USceneCaptureComponent2D>(&Crowd, NAME_None, RF_Transient);
	L->bCaptureEveryFrame = L->bCaptureOnMovement = false;
	L->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
	L->CaptureSource = SCS_SceneColorHDRNoAlpha;
	L->ShowFlags.SetAtmosphere(false);
	L->ShowFlags.SetFog(false);
	L->ShowFlags.SetMotionBlur(false);
	L->ShowFlags.SetDynamicShadows(false);
	L->FOVAngle = FMath::RadiansToDegrees(2.f * FMath::Atan(ShotColumns * FarPhotoParts::Half / FarPhotoParts::Away));
	L->TextureTarget = Shot.Get();
	L->SetUsingAbsoluteLocation(true);
	L->SetUsingAbsoluteRotation(true);
	L->SetupAttachment(Crowd.GetRootComponent());
	L->RegisterComponent();
	Crowd.AddInstanceComponent(L);
	Lens = L;
	Cells.SetNum(Columns * Rows);
	bFailed = false;
	return true;
}

UStaticMesh* FFarPhotos::MeshOf(const ACrowd& Crowd, const FCell& C) const
{
	const FInstancePool* Pools = Crowd.Kinds[C.Kind].Looks[C.Model].Pools;
	for (const int32 L : { 2, 1, 0 }) if (Pools[L].Mesh) return Pools[L].Mesh->GetStaticMesh();
	return nullptr;
}

void FFarPhotos::Size(const UStaticMesh& Mesh, float& OutMiddle, float& OutHalf)
{
	const FBoxSphereBounds B = Mesh.GetBounds();
	OutMiddle = float(B.Origin.Z);
	OutHalf = float(FMath::Max3(B.BoxExtent.X, B.BoxExtent.Y, B.BoxExtent.Z)) * 1.2f;
}

FFarPhotos::FModel* FFarPhotos::Stage(ACrowd& Crowd, UStaticMesh* Mesh)
{
	if (const TUniquePtr<FModel>* Found = Models.Find(Mesh)) return Found->Get();
	FModel* M = Models.Add(Mesh, MakeUnique<FModel>()).Get();
	UInstancedStaticMeshComponent* C = FInstancePool::Make(&Crowd, Mesh, 9, false, false, ShotColumns * ShotRows);
	C->SetWorldPositionOffsetDisableDistance(0);
	C->BoundsScale = 2.5f;
	C->SetVisibleInSceneCaptureOnly(true);
	Crowd.Meshes.Add(C);
	if (Lens.IsValid()) Lens->ShowOnlyComponents.Add(C);
	M->Pool.Mesh = C;
	M->Since = Picture;
	return M;
}

void FFarPhotos::Begin(ACrowd& Crowd, const FVector& InEye, const FVector& Forward)
{
	bActive = On() && Prepare(Crowd);
	NowCards = Missing = 0;
	if (!Cards.Mesh) return;
	++Picture;
	Eye = InEye;
	CameraYaw = float(Forward.Rotation().Yaw);
	Old.Reset();
	for (auto& M : Models) M.Value->Pool.Begin();
	TakeOver();
}

/** The camera took its pictures at the end of the last picture. Now they go into their places in the sheet. */
void FFarPhotos::TakeOver()
{
	if (InShot.IsEmpty()) return;
	FTextureRenderTargetResource* From = Shot->GameThread_GetRenderTargetResource();
	FTextureRenderTargetResource* To = Sheet->GameThread_GetRenderTargetResource();
	ENQUEUE_RENDER_COMMAND(WB_FarPhotos)([From, To, List = InShot](FRHICommandListImmediate& Cmd)
	{
		FRHITexture* Source = From->GetRenderTargetTexture();
		FRHITexture* Target = To->GetRenderTargetTexture();
		if (!Source || !Target) return;
		Cmd.Transition({ FRHITransitionInfo(Source, ERHIAccess::Unknown, ERHIAccess::CopySrc), FRHITransitionInfo(Target, ERHIAccess::Unknown, ERHIAccess::CopyDest) });
		for (int32 i = 0; i < List.Num(); ++i)
		{
			FRHICopyTextureInfo Info;
			Info.Size = FIntVector(Dots, Dots, 1);
			Info.SourcePosition = FIntVector(i % ShotColumns * Dots, i / ShotColumns * Dots, 0);
			Info.DestPosition = FIntVector(List[i] % Columns * Dots, List[i] / Columns * Dots, 0);
			Cmd.CopyTexture(Source, Target, Info);
		}
		Cmd.Transition({ FRHITransitionInfo(Source, ERHIAccess::CopySrc, ERHIAccess::SRVMask), FRHITransitionInfo(Target, ERHIAccess::CopyDest, ERHIAccess::SRVMask) });
	});
	for (const int32 i : InShot) { Cells[i].bReady = true; Cells[i].bWaits = false; }
	InShot.Reset();
}

bool FFarPhotos::Add(ACrowd& Crowd, const FSurfer& S, int32 Model, const FTransform& At, TConstArrayView<float> Nums)
{
	if (!bActive || S.Info->bBoss || S.bDead || S.Tilt != 0.f || S.Mood == ESurferMood::Fly || Nums[8] < 1.f) return false;
	if (S.Props || S.Kit || S.Wears || S.Clip == ESurferClip::Stuffed || ACrowd::InIcePop(S) || Crowd.Now < S.ShrunkUntil) return false;
	const ACrowd::FKind& K = Crowd.Kinds[S.Kind];
	const ACrowd::FClip& Clip = K.Clips[(int32)S.Clip];
	if (!Clip.bLoop) return false;
	const FVector To = At.GetLocation() - Eye;
	if (To.SizeSquared() < FMath::Square(double(FromMetres) * 100. * FMath::Clamp(K.Wide, 1.f, 1.8f))) return false;

	FCell C;
	C.Kind = int16(S.Kind); C.Model = int16(Model);
	C.Gear = uint8(FEnemyDress::bGear && !S.Kind ? Crowd.Newer.Dress.Worn(S) : 0);
	const float Step = FMath::Max((Clip.Count - 1.f) / Poses, 1.f);
	C.Frame = FMath::RoundToFloat(Clip.Start + FMath::FloorToFloat(FMath::Max(Nums[1] - Clip.Start, 0.f) / Step) * Step);
	const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
	const float Turned = FRotator::ClampAxis(float(At.Rotator().Yaw) - Yaw);
	C.Side = uint8(FMath::RoundToInt(Turned * Sides / 360.f) % Sides);
	const float Pitch = float(FMath::RadiansToDegrees(FMath::Atan2(To.Z, To.Size2D())));
	for (uint8 i = 1; i < UE_ARRAY_COUNT(FarPhotoParts::Pitches); ++i)
		if (FMath::Abs(Pitch - FarPhotoParts::Pitches[i]) < FMath::Abs(Pitch - FarPhotoParts::Pitches[C.Pitch])) C.Pitch = i;
	C.Key = 1ull + ((((((((((uint64(C.Kind) << 4) | uint64(C.Model)) << 2) | C.Gear) << 4) | C.Side) << 2) | C.Pitch) << 16) | uint64(C.Frame));

	const int32* Found = Where.Find(C.Key);
	if (!Found)
	{
		++Missing;
		// The place nobody has looked at for longest
		int32 Best = INDEX_NONE;
		uint64 Oldest = Picture > 30 ? Picture - 30 : 0;
		for (int32 i = 0; i < Cells.Num(); ++i)
		{
			if (Cells[i].bWaits) continue;
			if (!Cells[i].Key) { Best = i; break; }
			if (Cells[i].Used < Oldest) { Oldest = Cells[i].Used; Best = i; }
		}
		if (Best == INDEX_NONE) return false;
		if (Cells[Best].Key) Where.Remove(Cells[Best].Key);
		C.Used = Picture; C.bWaits = true;
		Cells[Best] = C;
		Where.Add(C.Key, Best);
		Waiting.Add(Best);
		return false;
	}
	FCell& Mine = Cells[*Found];
	if (Mine.Used != Picture && Mine.bReady && !Mine.bWaits && FMath::Abs(FMath::FindDeltaAngleDegrees(Mine.Yaw, CameraYaw)) > OldAfter) Old.Add(*Found);
	Mine.Used = Picture;
	if (!Mine.bReady) { ++Missing; return false; }

	const UStaticMesh* Mesh = MeshOf(Crowd, Mine);
	if (!Mesh) return false;
	float Middle, HalfSize;
	Size(*Mesh, Middle, HalfSize);
	const float Big = float(At.GetScale3D().Z);
	const FRotationMatrix View(FRotator(FarPhotoParts::Pitches[Mine.Pitch], Yaw, 0.f));
	const FVector Right = View.GetUnitAxis(EAxis::Y), Down = -View.GetUnitAxis(EAxis::Z);
	const FQuat Turn(FMatrix(Right, Down, Right ^ Down, FVector::ZeroVector));
	const FTransform Card(Turn, At.GetLocation() + FVector(0, 0, Middle * Big), FVector(HalfSize * 2.f * Big / 100.f));
	Cards.Add(Card, Card, { float(*Found % Columns), float(*Found / Columns), Nums[4], Nums[5] });
	++NowCards;
	return true;
}

void FFarPhotos::Shoot(ACrowd& Crowd)
{
	if (!Lens.IsValid() || Picture < LastShot + FMath::Max(Every, 1)) return;
	TArray<int32>& List = Waiting.IsEmpty() ? Old : Waiting;
	if (List.IsEmpty()) return;
	const uint8 Pitch = Cells[List[0]].Pitch;
	const FRotator View(FarPhotoParts::Pitches[Pitch], CameraYaw, 0.f);
	const FRotationMatrix Axes(View);
	const FVector Right = Axes.GetUnitAxis(EAxis::Y), Up = Axes.GetUnitAxis(EAxis::Z);
	const FVector Middle(Crowd.Map ? FVector(Crowd.Map->Tank.X, Crowd.Map->Tank.Y, 60000.) : FVector(0, 0, 60000.));
	constexpr float Half = FarPhotoParts::Half;

	const auto Pose = [&](int32 Index)
	{
		FCell& C = Cells[Index];
		if (C.Pitch != Pitch || InShot.Num() >= ShotColumns * ShotRows) return false;
		UStaticMesh* Mesh = MeshOf(Crowd, C);
		UStaticMesh* Gear = C.Gear ? Crowd.Newer.Dress.GearMesh(C.Gear, C.Model) : nullptr;
		if (!Mesh) return false;
		for (UStaticMesh* M : { Mesh, Gear }) if (M)
		{
			// A new model's paint may not be ready to draw in its first pictures.
			const FModel* Ready = Stage(Crowd, M);
			if (Picture < Ready->Since + 3 || Ready->Pool.Mesh->IsPSOPrecaching()) return false;
		}
		float High, Reach;
		Size(*Mesh, High, Reach);
		const int32 Place = InShot.Num();
		const FVector Spot = Middle + Right * ((Place % ShotColumns + .5f) * 2.f - ShotColumns) * Half - Up * ((Place / ShotColumns + .5f) * 2.f - ShotRows) * Half;
		const float Scale = Half / Reach;
		const FTransform At(FRotator(0.f, CameraYaw + C.Side * 360.f / Sides, 0.f), Spot - FVector(0, 0, High * Scale), FVector(Scale));
		const float Nums[9] = { C.Frame, C.Frame, 1.f, C.Frame, 0.f, 0.f, 0.f, 0.f, 1.f };
		for (UStaticMesh* M : { Mesh, Gear }) if (M) Stage(Crowd, M)->Pool.Add(At, Nums);
		C.Yaw = CameraYaw;
		InShot.Add(Index);
		return true;
	};
	List.RemoveAll([&](int32 i) { return Pose(i); });
	if (&List != &Old) for (const int32 i : Old) Pose(i);
	if (InShot.IsEmpty()) return;
	Lens->SetWorldLocationAndRotation(Middle - View.Vector() * FarPhotoParts::Away, View);
	Lens->CaptureSceneDeferred();
	LastShot = Picture;
	++Shots;
}

void FFarPhotos::End(ACrowd& Crowd)
{
	static const bool bTell = FParse::Param(FCommandLine::Get(), TEXT("FarPhotosLog"));
	if (bTell && GFrameCounter % 200 == 0)
	{
		// Who is drawn by which of the four models, in how many draw orders, with how many triangles
		int32 Bodies[4] = {}, Orders[4] = {}, Things[4] = {}, ThingOrders[4] = {};
		int64 Tris[4] = {}, ThingTris[4] = {};
		const auto Sum = [](const FInstancePool& P, int32 L, int32* Num, int32* Draws, int64* All)
		{
			if (!P.Mesh || !P.Num() || !P.Mesh->GetStaticMesh()) return;
			Num[L] += P.Num(); ++Draws[L]; All[L] += int64(P.Num()) * P.Mesh->GetStaticMesh()->GetNumTriangles(FMath::Clamp(P.Mesh->ForcedLodModel - 1, 0, P.Mesh->GetStaticMesh()->GetNumLODs() - 1));
		};
		for (const ACrowd::FKind& K : Crowd.Kinds) for (const ACrowd::FLook& O : K.Looks) for (int32 L = 0; L < 4; ++L) Sum(O.Pools[L], L, Bodies, Orders, Tris);
		const auto Thing = [&](FInstancePool& P)
		{
			const FString Name = P.Mesh && P.Mesh->GetStaticMesh() ? P.Mesh->GetStaticMesh()->GetName() : FString();
			const int32 L = Name.IsEmpty() ? 0 : Name[Name.Len() - 1] - TEXT('0');
			if (L >= 0 && L < 4) Sum(P, L, Things, ThingOrders, ThingTris);
		};
		Crowd.Newer.Dress.ForEachPool(Thing);
		Crowd.Special.ForEachPool(Thing);
		for (int32 L = 0; L < 4; ++L) UE_LOG(LogTemp, Display, TEXT("Crowd model %d: %d surfers in %d draws, %lld triangles. Their things: %d in %d draws, %lld triangles"), L, Bodies[L], Orders[L], Tris[L], Things[L], ThingOrders[L], ThingTris[L]);
	}
	if (!Cards.Mesh) return;
	if (bActive) Shoot(Crowd);
	for (auto& M : Models) M.Value->Pool.End();
	NowKept = Where.Num();
	if (bTell && Picture % 200 == 0) UE_LOG(LogTemp, Display, TEXT("Far photos: %d cards, %d still models, %d kept, %d waiting, %d old, %d shots so far"), NowCards, Missing, NowKept, Waiting.Num(), Old.Num(), Shots);
}
#endif
