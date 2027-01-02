#include "PaceTest.h"

#include "CoreGlobals.h"
#include "DynamicRHI.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "FrameCost.h"
#include "HAL/PlatformMemory.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RenderTimer.h"
#include "RHIStats.h"
#include "SpeedCount.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectIterator.h"

namespace PaceTestLocal
{
	struct FPicture { float Wall = 0, Game = 0, Render = 0, Rhi = 0, Draws = 0, Triangles = 0, Sent = 0, Rebuilt = 0, Loads = 0, Parts[FFrameCost::Num] = {}; };
	static TWeakObjectPtr<UWorld> World;
	static FString Name;
	static TArray<FPicture> Seen;
	static FSpeedCount::FRow Counts;
	static TMap<FName, FSpeedCount::FRow> Owners;
	static int32 Want = 0, Skip = 0, Looks = 0, Loads = 0;
	static double Last = 0;
	static FDelegateHandle Each;
	constexpr int32 Rest = 4;

	static void Write()
	{
		FString Out = FString::Printf(TEXT("{\"name\":\"%s\",\"pictures\":%d"), *Name, Seen.Num());
		const auto Line = [&Out](const TCHAR* What, TFunctionRef<float(const FPicture&)> Of)
		{
			TArray<float> All;
			double Sum = 0;
			for (const FPicture& P : Seen) { All.Add(Of(P)); Sum += All.Last(); }
			int32 Top = 0;
			for (int32 i = 1; i < All.Num(); ++i) if (All[i] > All[Top]) Top = i;
			const float Most = All[Top];
			All.Sort();
			Out += FString::Printf(TEXT(",\n\"%s\":{\"avg\":%.3f,\"mid\":%.3f,\"p99\":%.3f,\"most\":%.3f,\"at\":%d}"), What, Sum / All.Num(), All[All.Num() / 2], All[FMath::Min(All.Num() - 1, All.Num() * 99 / 100)], Most, Top);
		};
		Line(TEXT("wall_ms"), [](const FPicture& P) { return P.Wall; });
		Line(TEXT("game_ms"), [](const FPicture& P) { return P.Game; });
		Line(TEXT("render_ms"), [](const FPicture& P) { return P.Render; });
		Line(TEXT("rhi_ms"), [](const FPicture& P) { return P.Rhi; });
		Line(TEXT("draw_calls"), [](const FPicture& P) { return P.Draws; });
		Line(TEXT("triangles_k"), [](const FPicture& P) { return P.Triangles; });
		Line(TEXT("instances_sent"), [](const FPicture& P) { return P.Sent; });
		Line(TEXT("groups_rebuilt"), [](const FPicture& P) { return P.Rebuilt; });
		Line(TEXT("loads"), [](const FPicture& P) { return P.Loads; });
		for (int32 i = 0; i < FFrameCost::Num; ++i) Line(*FString::Printf(TEXT("part_%s"), FFrameCost::Name(i)), [i](const FPicture& P) { return P.Parts[i]; });
		const auto Row = [](const FSpeedCount::FRow& R, double Share) { FString T; for (int32 i = 0; i < FSpeedCount::Num; ++i) T += FString::Printf(TEXT("%s\"%s\":%.1f"), i ? TEXT(",") : TEXT(""), FSpeedCount::Name(i), R.N[i] * Share); return T; };
		// The slowest pictures one by one, because an average hides them.
		TArray<int32> Slow;
		for (int32 i = 0; i < Seen.Num(); ++i) Slow.Add(i);
		Slow.Sort([](int32 A, int32 B) { return Seen[A].Game > Seen[B].Game; });
		Slow.SetNum(FMath::Min(Slow.Num(), 15));
		Out += TEXT(",\n\"slowest\":[");
		for (const int32 At : Slow)
		{
			const FPicture& P = Seen[At];
			Out += FString::Printf(TEXT("%s\n{\"at\":%d,\"game_ms\":%.1f,\"loads\":%.0f"), At == Slow[0] ? TEXT("") : TEXT(","), At, P.Game, P.Loads);
			for (int32 i = 0; i < FFrameCost::Num; ++i) if (P.Parts[i] > 1) Out += FString::Printf(TEXT(",\"%s\":%.1f"), FFrameCost::Name(i), P.Parts[i]);
			Out += TEXT("}");
		}
		Out += TEXT("]");
		const double Share = 1. / FMath::Max(Looks, 1);
		Out += FString::Printf(TEXT(",\n\"memory_mb\":%.0f,\"pictures_mb\":%.0f"), FPlatformMemory::GetStats().UsedPhysical / 1048576., FSpeedCount::LoadedMb());
		// What is really in memory right now, by folder: pictures at the size they have grown to, and models.
		TMap<FString, FVector2D> Here;
		FVector2D All(0, 0);
		const auto Put = [&](const UObject* Thing, double Pictures, double Models)
		{
			FString Path = Thing->GetPathName();
			if (!Path.RemoveFromStart(TEXT("/Game/Art/"))) return;
			FString Folder, Below;
			if (Path.Split(TEXT("/"), &Folder, &Below)) { FString Deeper; if (Below.Split(TEXT("/"), &Deeper, nullptr)) Folder += TEXT("/") + Deeper; }
			const FVector2D Mb(Pictures / 1048576., Models / 1048576.);
			Here.FindOrAdd(Folder) += Mb; All += Mb;
		};
		for (TObjectIterator<UTexture2D> It; It; ++It) Put(*It, It->CalcTextureMemorySizeEnum(TMC_ResidentMips), 0);
		for (TObjectIterator<UStaticMesh> It; It; ++It) { FResourceSizeEx Size(EResourceSizeMode::Exclusive); It->GetResourceSizeEx(Size); Put(*It, 0, double(Size.GetTotalMemoryBytes())); }
		Here.ValueSort([](const FVector2D& A, const FVector2D& B) { return A.X + A.Y > B.X + B.Y; });
		Out += FString::Printf(TEXT(",\n\"pictures_here_mb\":%.0f,\"models_here_mb\":%.0f,\n\"here\":{"), All.X, All.Y);
		int32 Nth = 0;
		for (const auto& H : Here) if (Nth < 25) Out += FString::Printf(TEXT("%s\"%s\":[%.0f,%.0f]"), Nth++ ? TEXT(",") : TEXT(""), *H.Key, H.Value.X, H.Value.Y);
		Out += TEXT("}");
		Out += TEXT(",\n\"counts\":{") + Row(Counts, Share) + TEXT("},\n\"by_owner\":{");
		FString By;
		for (const auto& O : Owners) By += FString::Printf(TEXT("%s\n\"%s\":{%s}"), By.IsEmpty() ? TEXT("") : TEXT(","), *O.Key.ToString(), *Row(O.Value, Share));
		Out += By + TEXT("}}\n");
		FFileHelper::SaveStringToFile(Out, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FString::Printf(TEXT("pace-%s.json"), *Name)));
		double Game = 0; for (const FPicture& P : Seen) Game += P.Game;
		UE_LOG(LogTemp, Display, TEXT("PACE: end %s, %d pictures, game %.2f ms, %s"), *Name, Seen.Num(), Game / FMath::Max(Seen.Num(), 1), *FSpeedCount::Text(Counts));
	}

	static void Picture()
	{
		const double Now = FPlatformTime::Seconds();
		const float Wall = float((Now - Last) * 1000.);
		Last = Now;
		const int32 Waits = FSpeedCount::BlockingLoads - Loads;
		Loads = FSpeedCount::BlockingLoads;
		if (!World.IsValid()) { FCoreDelegates::OnBeginFrame.Remove(Each); Each.Reset(); return; }
		if (Skip > 0) { --Skip; return; }
		FPicture& P = Seen.AddDefaulted_GetRef();
		P.Wall = Wall;
		P.Game = FPlatformTime::ToMilliseconds(GGameThreadTime); P.Render = FPlatformTime::ToMilliseconds(GRenderThreadTime); P.Rhi = FPlatformTime::ToMilliseconds(GRHIThreadTime);
		P.Draws = GNumDrawCallsRHI[0]; P.Triangles = GNumPrimitivesDrawnRHI[0] * .001f;
		P.Sent = FSpeedLab::LastInstancesUploaded; P.Rebuilt = FSpeedLab::LastProxiesRebuilt; P.Loads = Waits;
		for (int32 i = 0; i < FFrameCost::Num; ++i) P.Parts[i] = float(FFrameCost::Last[i]);
		const bool bDone = Seen.Num() >= Want;
		// Looking through the world takes long, so the pictures around it don't count.
		if (Seen.Num() % FMath::Max(Want / 5, 1) == 0) { ++Looks; Counts.Add(FSpeedCount::Now(World.Get(), &Owners)); Skip = Rest; }
		if (!bDone) return;
		FCoreDelegates::OnBeginFrame.Remove(Each); Each.Reset();
		if (FPaceTest::bBlind) { FPaceTest::bBlind = false; if (UGameViewportClient* V = World->GetGameViewport()) V->bDisableWorldRendering = false; }
		for (double& N : Counts.N) N /= Looks;
		const int32 Were = Looks;
		for (auto& O : Owners) for (double& N : O.Value.N) N /= Were;
		Looks = 1;
		Write();
	}
}

bool FPaceTest::IsRunning() { return PaceTestLocal::Each.IsValid(); }

void FPaceTest::Hide(UWorld* In, bool bHide)
{
	if (UGameViewportClient* V = In ? In->GetGameViewport() : nullptr) V->bDisableWorldRendering = bHide;
}

void FPaceTest::Start(UWorld* InWorld, const FString& InName, int32 Pictures)
{
	using namespace PaceTestLocal;
	if (IsRunning()) return;
	World = InWorld; Name = InName; Want = FMath::Max(Pictures, 5); Skip = Rest; Looks = 0;
	Loads = FSpeedCount::BlockingLoads;
	Seen.Reset(Want); Counts = {}; Owners.Reset();
	bBlind = FParse::Param(FCommandLine::Get(), TEXT("PaceBlind")) && World->GetGameViewport();
	Hide(World.Get(), bBlind);
	Last = FPlatformTime::Seconds();
	Each = FCoreDelegates::OnBeginFrame.AddStatic(&Picture);
	UE_LOG(LogTemp, Display, TEXT("PACE: begin %s"), *Name);
}
