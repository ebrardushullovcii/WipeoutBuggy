#pragma once
#include <chrono>
#include <future>
#include <memory>
#include <thread>
#include <unistd.h>
// What the game's speed and look code asks of Unreal. Nothing in here does anything: the harness draws nothing and loads nothing.
#define RETURN_QUICK_DECLARE_CYCLE_STAT(Name, Group) return TStatId()
enum EThreadPriority { TPri_Normal, TPri_AboveNormal, TPri_BelowNormal, TPri_Highest, TPri_Lowest, TPri_SlightlyBelowNormal, TPri_TimeCritical };
#if defined(__APPLE__)
#include <pthread.h>
struct FPlatformTLS { static uint32 GetCurrentThreadId() { uint64_t Id = 0; pthread_threadid_np(nullptr, &Id); return uint32(Id); } };
#else
struct FPlatformTLS { static uint32 GetCurrentThreadId() { return uint32(gettid()); } };
#endif
template <class T> struct TObjectKey { const T* P = nullptr; TObjectKey() {} TObjectKey(const T* X) : P(X) {} bool operator==(const TObjectKey& O) const { return P == O.P; } T* ResolveObjectPtr() const { return const_cast<T*>(P); } };
template <class T> uint32 GetTypeHash(const TObjectKey<T>& K) { return GetTypeHash((const void*)K.P); }
enum class EDelayedRegisterRunPhase : uint8 { StartOfEnginePreInit, FileSystemReady, TaskGraphSystemReady, StatSystemReady, IniSystemReady, EarliestPossiblePluginsLoaded, ShaderTypesReady, PreObjectSystemReady, ObjectSystemReady, DeviceProfileManagerReady, EndOfEngineInit };
/** Never runs what it's given: all of it hooks into drawing, loading or the console. */
struct FDelayedAutoRegisterHelper { template <class F> FDelayedAutoRegisterHelper(EDelayedRegisterRunPhase, F&&) {} };
struct FPlatformMemoryStats { uint64 UsedPhysical = 0, UsedVirtual = 0, PeakUsedPhysical = 0, PeakUsedVirtual = 0, AvailablePhysical = 0, AvailableVirtual = 0, TotalPhysical = 0, TotalVirtual = 0; };
struct FPlatformMemory { static FPlatformMemoryStats GetStats() { return FPlatformMemoryStats(); } };
/** A name that nobody else has. */
enum class EGuidFormats { Digits, DigitsWithHyphens };
struct FGuid
{
	uint32 A = 0, B = 0, C = 0, D = 0;
	static FGuid NewGuid() { FGuid G; if (FILE* F = fopen("/dev/urandom", "rb")) { if (fread(&G, sizeof(G), 1, F) != 1) G.A = 1; fclose(F); } return G; }
	FString ToString(EGuidFormats = EGuidFormats::Digits) const { return FString::Printf(TEXT("%08X%08X%08X%08X"), A, B, C, D); }
};
struct FCrc { static uint32 MemCrc32(const void* Data, int32 Len, uint32 Crc = 0) { const uint8* B = (const uint8*)Data; uint32 H = ~Crc; for (int32 i = 0; i < Len; ++i) { H ^= B[i]; for (int k = 0; k < 8; ++k) H = (H >> 1) ^ (0xEDB88320u & (0u - (H & 1u))); } return ~H; } };
// ---- threads and loading: everything is already there, and nothing waits
enum class EAsyncExecution { TaskGraph, TaskGraphMainThread, Thread, ThreadPool, LargeThreadPool };
template <class T> struct TSharedFuture { TSharedPtr<T> V; bool IsValid() const { return V.IsValid(); } bool IsReady() const { return true; } const T& Get() const { return *V; } void Wait() const {} };
template <class T> struct TFuture { TSharedPtr<T> V; bool IsValid() const { return V.IsValid(); } bool IsReady() const { return true; } T Get() { return *V; } TSharedFuture<T> Share() { return TSharedFuture<T>{V}; } operator TSharedFuture<T>() { return TSharedFuture<T>{V}; } void Wait() const {} };
template <> struct TFuture<void> { std::shared_ptr<std::shared_future<void>> On_; bool IsValid() const { return true; } bool IsReady() const { return !On_ || On_->wait_for(std::chrono::seconds(0)) == std::future_status::ready; } void Get() { Wait(); } void Wait() const { if (On_) On_->wait(); } bool WaitFor(const FTimespan& T) const { return !On_ || On_->wait_for(std::chrono::duration<double>(T.GetTotalSeconds())) == std::future_status::ready; } };
/** Runs it right here, except in the save tests, which want a real thread beside the game. */
struct FHarnessThreads { static inline bool bReal = false; };
template <class F> TFuture<void> AsyncThread(F&& f, uint32 = 0, EThreadPriority = TPri_Normal)
{
	TFuture<void> X;
	if (!FHarnessThreads::bReal) { f(); return X; }
	std::packaged_task<void()> Job(std::forward<F>(f));
	X.On_ = std::make_shared<std::shared_future<void>>(Job.get_future().share());
	std::thread(std::move(Job)).detach();
	return X;
}
template <class F> auto Async(EAsyncExecution, F&& f) { using R = std::invoke_result_t<F&>; if constexpr (std::is_void_v<R>) { f(); return TFuture<void>(); } else { TFuture<R> X; X.V = MakeShared<R>(f()); return X; } }
struct FPSORuntimeCreationStats { uint32 TotalPSOCreations = 0, ComputePSOHitches = 0, GraphicsPSOHitches = 0; };
namespace PipelineStateCache { inline uint32 NumActivePrecacheRequests() { return 0; } inline void PrecachePSOsBoostToHighestPriority(bool) {} inline FPSORuntimeCreationStats GetPSORuntimeCreationStats() { return {}; } }
struct FShaderPipelineCache { static uint32 NumPrecompilesRemaining() { return 0; } static bool IsPrecompiling() { return false; } };
inline uint32 GSwapBufferTime = 0; inline int32 GNumDrawCallsRHI[4] = {}; inline int32 GNumPrimitivesDrawnRHI[4] = {}; inline TCHAR GErrorHist[16] = {};
inline bool IsAsyncLoading() { return false; } inline int32 GetNumAsyncPackages() { return 0; } inline void FlushAsyncLoading() {}
inline bool IsIncrementalPurgePending() { return false; } inline bool IsIncrementalUnhashPending() { return false; } inline bool IsIncrementalReachabilityAnalysisPending() { return false; }
#define GARBAGE_COLLECTION_KEEPFLAGS RF_NoFlags
inline void CollectGarbage(EObjectFlags, bool = true) {}
struct FUObjectArray_ { int32 GetObjectArrayNumMinusAvailable() const { return 0; } int32 GetObjectArrayNum() const { return 0; } }; inline FUObjectArray_ GUObjectArray;
struct FPlatformStackWalk { static void StackWalkAndDump(ANSICHAR* Text, size_t, int32 = 0, void* = nullptr) { if (Text) Text[0] = 0; } };
inline const TCHAR* GetPixelFormatString(EPixelFormat) { return TEXT("PF"); }
// ---- the list of files in the game: empty
struct FAssetData { FTopLevelAssetPath AssetClassPath; FName AssetName, PackageName; FString GetObjectPathString() const { return FString(); } FSoftObjectPath GetSoftObjectPath() const { return FSoftObjectPath(); } bool IsValid() const { return false; } template <class T> bool GetTagValue(FName, T&) const { return false; } UObject* GetAsset() const { return nullptr; } };
class IAssetRegistry { public: static IAssetRegistry* Get() { return nullptr; } static IAssetRegistry& GetChecked() { static IAssetRegistry R; return R; } bool IsLoadingAssets() const { return false; } void ScanPathsSynchronous(const TArray<FString>&, bool = false, bool = false) const {} bool GetAssetsByPath(FName, TArray<FAssetData>&, bool = false, bool = false) const { return false; } FAssetData GetAssetByObjectPath(const FSoftObjectPath&, bool = false, bool = true) const { return FAssetData(); } void WaitForCompletion() {} void SearchAllAssets(bool) {} };
struct FAssetRegistryModule { IAssetRegistry& Get() const { static IAssetRegistry R; return R; } };
struct FModuleManager { static FModuleManager& Get() { static FModuleManager M; return M; } bool IsModuleLoaded(FName) const { return false; } void* LoadModule(FName) { return nullptr; } template <class T> static T& GetModuleChecked(FName) { static T M; return M; } template <class T> static T& LoadModuleChecked(FName) { static T M; return M; } };
// ---- looks
class USkyLightComponent : public ULightComponentBase { ENGINE_CLASS(USkyLightComponent, ULightComponentBase) bool bRealTimeCapture = false, bLowerHemisphereIsBlack = false; FLinearColor Color_ = FLinearColor::White; void SetIntensity(float I) { Intensity = I; } void SetLightColor(FLinearColor C) { Color_ = C; } FLinearColor GetLightColor() const { return Color_; } void RecaptureSky() {} void SetRealTimeCapture(bool) {} void SetCastShadows(bool) {} void SetLowerHemisphereColor(const FLinearColor&) {} }; class ASkyLight : public AActor { ENGINE_CLASS(ASkyLight, AActor) USkyLightComponent* GetLightComponent() const { return nullptr; } }; class APostProcessVolume : public AActor { ENGINE_CLASS(APostProcessVolume, AActor) FPostProcessSettings Settings; bool bUnbound = false; };
struct FImageUtils { template <class V, class O> static void PNGCompressImageArray(int32, int32, const V&, O&) {} };
// ---- a model put together in code: nothing is kept
struct FVertexID { int32 I = -1; FVertexID() {} FVertexID(int32 i) : I(i) {} operator int32() const { return I; } }; struct FVertexInstanceID { int32 I = -1; FVertexInstanceID() {} FVertexInstanceID(int32 i) : I(i) {} operator int32() const { return I; } }; struct FPolygonGroupID { int32 I = -1; FPolygonGroupID() {} FPolygonGroupID(int32 i) : I(i) {} operator int32() const { return I; } }; struct FTriangleID { int32 I = -1; FTriangleID() {} FTriangleID(int32 i) : I(i) {} };
struct FMeshDescription { int32 V = 0, C = 0, G = 0, T = 0; FVertexID CreateVertex() { return V++; } FVertexInstanceID CreateVertexInstance(FVertexID) { return C++; } FPolygonGroupID CreatePolygonGroup() { return G++; } FTriangleID CreateTriangle(FPolygonGroupID, TArrayView<const FVertexInstanceID>) { return T++; } FTriangleID CreateTriangle(FPolygonGroupID, std::initializer_list<FVertexInstanceID>) { return T++; } void ReserveNewVertices(int32) {} void ReserveNewVertexInstances(int32) {} void ReserveNewTriangles(int32) {} void ReserveNewPolygons(int32) {} void ReserveNewEdges(int32) {} };
template <class T> struct TMeshAttr_ { T Any{}; T& operator[](int32) { return Any; } template <class... A> void Set(A&&...) {} void SetNumChannels(int32) {} };
struct FStaticMeshAttributes { FStaticMeshAttributes(FMeshDescription&) {} void Register(bool = false) {} TMeshAttr_<FName> GetPolygonGroupMaterialSlotNames() { return {}; } TMeshAttr_<FVector3f> GetVertexPositions() { return {}; } TMeshAttr_<FVector3f> GetVertexInstanceNormals() { return {}; } TMeshAttr_<FVector3f> GetVertexInstanceTangents() { return {}; } TMeshAttr_<float> GetVertexInstanceBinormalSigns() { return {}; } TMeshAttr_<FVector4f> GetVertexInstanceColors() { return {}; } TMeshAttr_<FVector2f> GetVertexInstanceUVs() { return {}; } };
class USkinnedAsset : public UStreamableRenderAsset { ENGINE_CLASS(USkinnedAsset, UStreamableRenderAsset) FSkeletalMeshRenderData* GetResourceForRendering() const { return nullptr; } const FSkeletalMeshLODInfo* GetLODInfo(int32) const { return nullptr; } };
class UMaterialInstanceConstant : public UMaterialInstance { ENGINE_CLASS(UMaterialInstanceConstant, UMaterialInstance) };
struct UEnum_ { FString GetNameStringByValue(int64) const { return FString(); } FString GetValueAsString(int64) const { return FString(); } };
template <class E> const UEnum_* StaticEnum() { static UEnum_ X; return &X; }
inline UWorld* GWorld = nullptr;
// ---- console commands: nobody types here
using FConsoleCommandDelegate = TDelegate<void()>; using FConsoleCommandWithArgsDelegate = TDelegate<void(const TArray<FString>&)>; using FConsoleCommandWithWorldDelegate = TDelegate<void(UWorld*)>; using FConsoleCommandWithWorldAndArgsDelegate = TDelegate<void(const TArray<FString>&, UWorld*)>;
struct FAutoConsoleCommand { template <class D> FAutoConsoleCommand(const TCHAR*, const TCHAR*, D&&, uint32 = 0) {} };
struct FAutoConsoleCommandWithWorld { template <class D> FAutoConsoleCommandWithWorld(const TCHAR*, const TCHAR*, D&&, uint32 = 0) {} };
struct FAutoConsoleCommandWithWorldAndArgs { template <class D> FAutoConsoleCommandWithWorldAndArgs(const TCHAR*, const TCHAR*, D&&, uint32 = 0) {} };
class UBlueprintFunctionLibrary : public UObject { ENGINE_CLASS(UBlueprintFunctionLibrary, UObject) };
// The game marks numbers for Unreal's CSV profiler. Nobody records one here.
enum class ECsvCustomStatOp : uint8 { Set, Min, Max, Accumulate };
#define CSV_CUSTOM_STAT_GLOBAL(Name, Value, Op)
#define CSV_DEFINE_STAT_GLOBAL(Name)
#define CSV_DECLARE_STAT_GLOBAL(Name)
// ContentStreaming.h: nothing is streamed without pictures.
struct IRenderAssetStreamingManager { void UpdateIndividualRenderAsset(UStreamableRenderAsset*) {} };
struct IStreamingManager { static IStreamingManager& Get() { static IStreamingManager Only; return Only; } bool IsStreamingEnabled() const { return false; } int32 StreamAllResources(float = 0.f) { return 0; } IRenderAssetStreamingManager& GetRenderAssetStreamingManager() { static IRenderAssetStreamingManager Assets; return Assets; } };
inline int GetCurrentMaterialQualityLevelChecked() { return 0; }
// ---- which computer it is, for the zip after F3
inline const FString GRHIAdapterName(TEXT("Harness card")), GRHIAdapterUserDriverVersion(TEXT("1.0")), GRHIAdapterInternalDriverVersion(TEXT("1.0")), GRHIAdapterDriverDate(TEXT("2026"));
class FDynamicRHI { public: const TCHAR* GetName() { return TEXT("Harness"); } }; inline FDynamicRHI* GDynamicRHI = nullptr;
struct FTextureMemoryStats { int64 DedicatedVideoMemory = 0; }; inline void RHIGetTextureMemoryStats(FTextureMemoryStats&) {}
struct FSystemResolution { int32 ResX = 1920, ResY = 1080, WindowMode = 1; }; inline FSystemResolution GSystemResolution; inline double GStartTime = 0;
// ---- light and lens of the tower defense islands
namespace ConstructorHelpers { template <class T> struct FObjectFinder { T* Object = nullptr; explicit FObjectFinder(const TCHAR*) {} bool Succeeded() const { return Object != nullptr; } }; }
