#pragma once
// Small things of Unreal's that classes in Engine.h mention before Later.h comes. Nothing in here does anything.
class UMaterial; class UMaterialParameterCollection; class UMaterialParameterCollectionInstance; class UWorld;
enum EBlendMode : int { BLEND_Opaque, BLEND_Masked, BLEND_Translucent, BLEND_Additive, BLEND_Modulate, BLEND_AlphaComposite, BLEND_AlphaHoldout };
enum EMaterialShadingModel : int { MSM_Unlit, MSM_DefaultLit, MSM_Subsurface, MSM_ClearCoat, MSM_TwoSidedFoliage, MSM_SingleLayerWater };
struct FMaterialShadingModelField { bool HasShadingModel(EMaterialShadingModel) const { return false; } };
enum ENetMode : int { NM_Standalone, NM_DedicatedServer, NM_ListenServer, NM_Client };
enum ETextureMipCount : int { TMC_ResidentMips, TMC_AllMips, TMC_AllMipsBiased };
struct FClusterNode { FVector3f BoundMin, BoundMax; int32 FirstChild = -1, LastChild = -1, FirstInstance = 0, LastInstance = 0; };
struct FStaticMeshSection { int32 MaterialIndex = 0, FirstIndex = 0, NumTriangles = 0, MinVertexIndex = 0, MaxVertexIndex = 0; bool bEnableCollision = false, bCastShadow = true; };
using FStaticMeshSectionArray = TArray<FStaticMeshSection>;
struct FPositionVertexBuffer { bool GetAllowCPUAccess() const { return false; } const void* GetVertexData() const { return nullptr; } uint32 GetNumVertices() const { return 0; } FVector3f VertexPosition(uint32) const { return FVector3f(); } };
struct FStaticMeshVertexBuffers { FPositionVertexBuffer PositionVertexBuffer; };
struct FStaticMeshLODResources { FStaticMeshSectionArray Sections; FStaticMeshVertexBuffers VertexBuffers; int32 GetNumVertices() const { return 0; } int32 GetNumTriangles() const { return 0; } };
struct FStaticMeshBuildVertex { FVector3f Position, TangentX, TangentY, TangentZ; FVector2f UVs[8]; FColor Color; };
struct FPerPlatformFloat { FPerPlatformFloat() {} FPerPlatformFloat(float F) : Default(F) {} float Default = 0; float GetValue() const { return Default; } };
struct FStaticMeshRenderData { FBoxSphereBounds Bounds; TArray<FStaticMeshLODResources> LODResources; FPerPlatformFloat ScreenSize[8]; };
struct FMeshDescription; struct FPerLODOverride_ { bool bUseFullPrecisionUVs = false; }; struct FBuildMeshDescriptionsParams { TArray<FPerLODOverride_> PerLODOverrides; bool bBuildSimpleCollision = false, bFastBuild = false, bAllowCpuAccess = false, bCommitMeshDescription = true, bMarkPackageDirty = true, bUseHashAsGuid = false; };
struct FWorldContext { int WorldType = 0; UWorld* W_ = nullptr; UWorld* World() const { return W_; } };
struct FPrimitiveInstanceId { int32 Id = INDEX_NONE; bool IsValid() const { return Id != INDEX_NONE; } int32 GetAsIndex() const { return Id; } bool operator==(const FPrimitiveInstanceId& O) const { return Id == O.Id; } };
inline uint32 GetTypeHash(const FPrimitiveInstanceId& I) { return uint32(I.Id); }
namespace EResourceSizeMode { enum Type { Exclusive, EstimatedTotal }; } struct FResourceSizeEx { explicit FResourceSizeEx(EResourceSizeMode::Type) {} size_t GetTotalMemoryBytes() const { return 0; } };
struct FPrimitiveSceneProxy { bool AlwaysHasVelocity() const { return false; } }; namespace Nanite { struct FMaterialAudit; }
struct FMaterialRelevance { bool bUsesWorldPositionOffset = false, bOpaque = true, bMasked = false, bTranslucency = false; };
enum EMaterialDomain : int { MD_Surface, MD_DeferredDecal, MD_LightFunction, MD_Volume, MD_PostProcess, MD_UI };
inline int GMaxRHIFeatureLevel = 0;
struct FSkeletalMeshLODInfo { FPerPlatformFloat ScreenSize; };
struct FSkelMeshRenderSection { int32 MaterialIndex = 0, BaseIndex = 0, NumTriangles = 0; };
struct FSkeletalMeshLODRenderData { TArray<FSkelMeshRenderSection> RenderSections; int32 GetTotalFaces() const { return 0; } int32 GetNumVertices() const { return 0; } };
struct FSkeletalMeshRenderData { TArray<FSkeletalMeshLODRenderData> LODRenderData; };
class USkinnedAsset;
struct FTopLevelAssetPath { FName Package, Asset; bool operator==(const FTopLevelAssetPath& O) const { return Package == O.Package && Asset == O.Asset; } };
