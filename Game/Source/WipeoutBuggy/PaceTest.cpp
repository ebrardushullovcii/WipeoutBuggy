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
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectIterator.h"

namespace PaceTestLocal
{
	struct FPicture { float Wall = 0, Game = 0, Render = 0, Rhi = 0, Draws = 0, Triangles = 0, Sent = 0, Rebuilt = 0, Loads = 0, Clean = 0, Stage[5] = {}, Parts[FFrameCost::Num] = {}; TArray<float> Mode; };
	static TWeakObjectPtr<UWorld> World;
	static FString Name;
	static TArray<FPicture> Seen;
	static FSpeedCount::FRow Counts;
	static TMap<FName, FSpeedCount::FRow> Owners;
	static int32 Want = 0, Skip = 0, Looks = 0, Loads = 0;
	static double Last = 0, CleanFrom = 0, Clean = 0;
	static TArray<double> ClocksWere;
	static FDelegateHandle Cleans, Cleaned;
	/** What the engine was at, from the start of one picture to the next: before the world, until its actors, the actors, the end of the world and the screens with the handover to the drawing. */
	static const TCHAR* const Stages[] = { TEXT("before_world_ms"), TEXT("until_actors_ms"), TEXT("actors_ms"), TEXT("end_of_world_ms"), TEXT("screens_and_handover_ms") };
	static double StageMs[5] = {}, StageFrom = 0;
	static void Stamp(int32 Done) { const double T = FPlatformTime::Seconds(); StageMs[Done] += (T - StageFrom) * 1000.; StageFrom = T; }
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
		Line(TEXT("clean_up_ms"), [](const FPicture& P) { return P.Clean; });
		for (int32 i = 0; i < 5; ++i) Line(Stages[i], [i](const FPicture& P) { return P.Stage[i]; });
		for (int32 i = 0; i < FPaceTest::Clocks.Num(); ++i) Line(FPaceTest::Clocks[i].Key, [i](const FPicture& P) { return P.Mode.IsValidIndex(i) ? P.Mode[i] : 0.f; });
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
			Out += FString::Printf(TEXT("%s\n{\"at\":%d,\"game_ms\":%.1f,\"wall_ms\":%.1f,\"loads\":%.0f,\"clean_up_ms\":%.1f"), At == Slow[0] ? TEXT("") : TEXT(","), At, P.Game, P.Wall, P.Loads, P.Clean);
			for (int32 i = 0; i < 5; ++i) if (P.Stage[i] > 1) Out += FString::Printf(TEXT(",\"%s\":%.1f"), Stages[i], P.Stage[i]);
			for (int32 i = 0; i < P.Mode.Num(); ++i) if (P.Mode[i] > 1) Out += FString::Printf(TEXT(",\"%s\":%.1f"), FPaceTest::Clocks[i].Key, P.Mode[i]);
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
		P.Clean = float(Clean); Clean = 0;
		Stamp(4);
		for (int32 i = 0; i < 5; ++i) { P.Stage[i] = float(StageMs[i]); StageMs[i] = 0; }
		ClocksWere.SetNumZeroed(FPaceTest::Clocks.Num());
		for (int32 i = 0; i < FPaceTest::Clocks.Num(); ++i) { const double Sum = *FPaceTest::Clocks[i].Value; P.Mode.Add(float(Sum - ClocksWere[i])); ClocksWere[i] = Sum; }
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

void FPaceTest::Look(UWorld* World, const FString& Name)
{
	TMap<FName, FSpeedCount::FRow> By;
	const FSpeedCount::FRow All = FSpeedCount::Now(World, &By);
	By.ValueSort([](const FSpeedCount::FRow& A, const FSpeedCount::FRow& B) { return A.N[FSpeedCount::DrawOrders] + A.N[FSpeedCount::ShadowOrders] > B.N[FSpeedCount::DrawOrders] + B.N[FSpeedCount::ShadowOrders]; });
	FString Who;
	int32 Nth = 0;
	for (const auto& O : By) if (Nth++ < 5) Who += FString::Printf(TEXT(" %s %.0f+%.0f"), *O.Key.ToString(), O.Value.N[FSpeedCount::DrawOrders], O.Value.N[FSpeedCount::ShadowOrders]);
	UE_LOG(LogTemp, Display, TEXT("PACE: look %s: %.0f draw orders and %.0f for shadows, %.0fk triangles, %.0f parts, %.0f groups, %.0f instances. Most:%s"), *Name, All.N[FSpeedCount::DrawOrders], All.N[FSpeedCount::ShadowOrders], All.N[FSpeedCount::Triangles] / 1000., All.N[FSpeedCount::DrawnParts], All.N[FSpeedCount::Groups], All.N[FSpeedCount::Instances], *Who);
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
	ClocksWere.Reset(); for (const auto& C : Clocks) ClocksWere.Add(*C.Value);
	Loads = FSpeedCount::BlockingLoads;
	Seen.Reset(Want); Counts = {}; Owners.Reset();
	bBlind = FParse::Param(FCommandLine::Get(), TEXT("PaceBlind")) && World->GetGameViewport();
	Hide(World.Get(), bBlind);
	if (!Cleans.IsValid())
	{
		Cleans = FCoreUObjectDelegates::GetPreGarbageCollectDelegate().AddLambda([] { CleanFrom = FPlatformTime::Seconds(); });
		FWorldDelegates::OnWorldTickStart.AddLambda([](UWorld* W, ELevelTick, float) { if (W == World.Get()) Stamp(0); });
		FWorldDelegates::OnWorldPreActorTick.AddLambda([](UWorld* W, ELevelTick, float) { if (W == World.Get()) Stamp(1); });
		FWorldDelegates::OnWorldPostActorTick.AddLambda([](UWorld* W, ELevelTick, float) { if (W == World.Get()) Stamp(2); });
		FWorldDelegates::OnWorldTickEnd.AddLambda([](UWorld* W, ELevelTick, float) { if (W == World.Get()) Stamp(3); });
		Cleaned = FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([] { Clean += (FPlatformTime::Seconds() - CleanFrom) * 1000.; });
	}
	Last = FPlatformTime::Seconds();
	Each = FCoreDelegates::OnBeginFrame.AddStatic(&Picture);
	UE_LOG(LogTemp, Display, TEXT("PACE: begin %s"), *Name);
}
