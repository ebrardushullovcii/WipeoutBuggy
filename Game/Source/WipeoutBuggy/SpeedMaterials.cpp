#include "SpeedMaterials.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "MaterialDomain.h"
#include "MaterialShared.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionComponentMask.h"
#include "Materials/MaterialExpressionDivide.h"
#include "Materials/MaterialExpressionFloor.h"
#include "Materials/MaterialExpressionFrac.h"
#include "Materials/MaterialExpressionMultiply.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionSceneTexture.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "Shader.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "ViewCull.h"

namespace SpeedMaterialsLocal
{
	constexpr int32 CountAt = 20;	// the measured picture that is counted, the same one -SpeedPieces takes its picture of
	constexpr int32 Settle = 4;		// pictures between two steps, so a change has reached the screen
	constexpr double High = 1080.0;

	struct FRow
	{
		FString Parent, Blend, Light;
		bool bHoles = false, bBothSides = false, bMovesPoints = false, bMovesDepth = false, bFine = false;
		int32 Pixel = 0, Point = 0, Depth = 0, Reads = 0, Slots = 0, Pictures = 0, Biggest = 0;
		int32 Pieces = 0;
		double Shown = 0., Triangles = 0., Outline = 0., Measured = 0.;
	};

	struct FPiece
	{
		TWeakObjectPtr<UPrimitiveComponent> Part;
		/** How many triangles of the piece each material draws, to share out the piece's pixels. */
		TMap<FString, double> Share;
		int32 Number = 0;
	};

	static TMap<FString, FRow> Rows;
	static TArray<FPiece> Pieces;
	static TArray<FString> Sets;	// the name of every set of parents that got a number
	static TArray<uint8> Numbers;	// per pixel, built up one bit per picture
	static FIntPoint Size = FIntPoint::ZeroValue;
	static int32 Frames = 0, Bit = -1, Round = 0, Waited = 0;
	static bool bCounted = false, bGotPicture = false, bMeasured = false;
	static FString Tag, Scene;
	static TWeakObjectPtr<UMaterialInstanceDynamic> Reader;
	static FDelegateHandle Hook;

	static FString Folder() { return FPaths::ProjectSavedDir() / TEXT("SpeedTests"); }

	static const TCHAR* BlendName(EBlendMode Mode)
	{
		switch (Mode)
		{
		case BLEND_Opaque: return TEXT("solid");
		case BLEND_Masked: return TEXT("holes");
		case BLEND_Translucent: return TEXT("see-through");
		case BLEND_Additive: return TEXT("adds light");
		case BLEND_Modulate: return TEXT("darkens");
		case BLEND_AlphaComposite: return TEXT("see-through (composite)");
		default: return TEXT("see-through (other)");
		}
	}

	static FRow& RowOf(UMaterialInterface* Paint)
	{
		const FString Name = Paint ? Paint->GetName() : FString(TEXT("(none)"));
		if (FRow* Old = Rows.Find(Name)) return *Old;
		FRow& R = Rows.Add(Name);
		if (!Paint) { R.Parent = Name; R.Blend = TEXT("solid"); return R; }
		const UMaterial* Base = Paint->GetBaseMaterial();
		R.Parent = Base ? Base->GetName() : Name;
		R.Blend = BlendName(Paint->GetBlendMode());
		R.bHoles = Paint->IsMasked();
		R.bBothSides = Paint->IsTwoSided();
		const FMaterialShadingModelField Models = Paint->GetShadingModels();
		R.Light = Models.HasShadingModel(MSM_Unlit) ? TEXT("unlit") : Models.HasShadingModel(MSM_SingleLayerWater) ? TEXT("water") : Models.HasShadingModel(MSM_DefaultLit) ? TEXT("lit") : TEXT("lit (special)");
		TArray<UTexture*> Used;
		Paint->GetUsedTextures(Used);
		R.Pictures = Used.Num();
		for (const UTexture* T : Used) if (T) R.Biggest = FMath::Max(R.Biggest, int32(FMath::Max(T->GetSurfaceWidth(), T->GetSurfaceHeight())));
		if (const FMaterialResource* Made = Paint->GetMaterialResource(GMaxRHIShaderPlatform))
		{
			R.bMovesPoints = Made->MaterialModifiesMeshPosition_GameThread();
			R.bMovesDepth = static_cast<const FMaterial*>(Made)->HasPixelDepthOffsetConnected();
#if WITH_EDITOR
			// Unreal keeps these counts in the editor only, so a packaged game's table has no picture reads, slots or shader steps.
			uint32 InPoints = 0, InPixels = 0;
			Made->GetEstimatedNumTextureSamples(InPoints, InPixels);
			R.Reads = int32(InPixels);
			R.Slots = Made->GetSamplerUsage();
			if (const FMaterialShaderMap* Map = Made->GetGameThreadShaderMap())
			{
				TMap<FShaderId, TShaderRef<FShader>> Shaders;
				Map->GetShaderList(Shaders);
				for (const TPair<FShaderId, TShaderRef<FShader>>& S : Shaders)
				{
					if (!S.Value.IsValid() || !S.Value.GetType()) continue;
					const FString Kind = S.Value.GetType()->GetName();
					const int32 Steps = int32(S.Value->GetNumInstructions());
					if (Kind.StartsWith(TEXT("TBasePassPS")) || Kind.StartsWith(TEXT("TBasePassCS"))) R.Pixel = FMath::Max(R.Pixel, Steps);
					else if (Kind.StartsWith(TEXT("TBasePassVS"))) R.Point = FMath::Max(R.Point, Steps);
					else if (Kind.Contains(TEXT("DepthOnlyPS"))) R.Depth = FMath::Max(R.Depth, Steps);
				}
			}
#endif
		}
		return R;
	}

	/** Goes through everything that is drawn, and fills the table. With bNumber it also notes every piece for the pixels. */
	static void Count(UWorld* World, bool bNumber)
	{
		const FViewCull& View = FViewCull::Current(World);
		for (TObjectIterator<UMeshComponent> It; It; ++It)
		{
			UMeshComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->IsVisible() || (C->GetOwner() && C->GetOwner()->IsHidden())) continue;
			FPiece Piece;
			Piece.Part = C;
			TSet<FRow*> Met;
			const auto Add = [&](UMaterialInterface* Paint, double Shown, double Tris, double Outline, double Weight)
			{
				FRow& R = RowOf(Paint);
				if (!Met.Contains(&R)) { Met.Add(&R); ++R.Pieces; }
				R.Shown += Shown; R.Triangles += Tris; R.Outline += Outline;
				Piece.Share.FindOrAdd(Paint ? Paint->GetName() : FString(TEXT("(none)"))) += Weight;
			};
			if (const UStaticMeshComponent* Solid = Cast<UStaticMeshComponent>(C))
			{
				const UStaticMesh* M = Solid->GetStaticMesh();
				const FStaticMeshRenderData* Data = M ? M->GetRenderData() : nullptr;
				if (!Data || Data->LODResources.IsEmpty()) continue;
				const bool bFine = M->HasValidNaniteData();	// Unreal picks the triangles itself, so only the pieces are counted
				const int32 Levels = Data->LODResources.Num();
				const FBoxSphereBounds Box = M->GetBounds();
				const bool bGroup = C->IsA<UInstancedStaticMeshComponent>();
				TArray<double> ShownAt, OutlineAt;
				ShownAt.SetNumZeroed(Levels); OutlineAt.SetNumZeroed(Levels);
				const auto One = [&](const FTransform& At)
				{
					const double Scale = At.GetScale3D().GetAbsMax();
					if (Scale < 0.001 || At.GetLocation().Z < -50000.0) return;
					const FVector Middle = At.TransformPosition(Box.Origin);
					const double Radius = Box.SphereRadius * Scale;
					if (!View.InFrustum(Middle, float(Radius))) return;
					const double Far = FMath::Max(FVector::Dist(Middle, View.Eye), 1.0);
					// The same rules as FSpeedPieces: which version is drawn, and the outline of an egg that fills the model's box.
					const double Wide = (bGroup ? Box.BoxExtent.Length() * Scale : Radius) * 2.0 / (Far * FMath::Max(View.TanH, 0.01));
					int32 Lod = 0;
					while (Lod + 1 < Levels && Wide < Data->ScreenSize[Lod + 1].GetValue()) ++Lod;
					if (Solid->ForcedLodModel > 0) Lod = FMath::Min(Solid->ForcedLodModel, Levels) - 1;
					const FVector Half = Box.BoxExtent * At.GetScale3D().GetAbs(), Way = At.GetRotation().UnrotateVector((Middle - View.Eye) / Far);
					const double Egg = PI * FVector(Half.Y * Half.Z * Way.X, Half.X * Half.Z * Way.Y, Half.X * Half.Y * Way.Z).Size();
					ShownAt[Lod] += 1.0;
					OutlineAt[Lod] += FMath::Min(Egg * FMath::Square(High * 0.5 / (Far * FMath::Max(View.TanV, 0.01))), High * High * 16.0 / 9.0);
				};
				if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C))
				{
					FTransform At;
					for (int32 i = 0; i < Many->GetInstanceCount(); ++i) if (Many->GetInstanceTransform(i, At, true)) One(At);
				}
				else One(C->GetComponentTransform());
				for (int32 Lod = 0; Lod < Levels; ++Lod)
				{
					if (ShownAt[Lod] <= 0.) continue;
					const FStaticMeshLODResources& Level = Data->LODResources[Lod];
					double All = 0.;
					for (const FStaticMeshSection& S : Level.Sections) All += S.NumTriangles;
					for (const FStaticMeshSection& S : Level.Sections)
					{
						const double Part = All > 0. ? S.NumTriangles / All : 1.0 / FMath::Max(Level.Sections.Num(), 1);
						Add(C->GetMaterial(S.MaterialIndex), ShownAt[Lod], bFine ? 0. : ShownAt[Lod] * S.NumTriangles, bFine ? 0. : OutlineAt[Lod] * Part, ShownAt[Lod] * FMath::Max<double>(S.NumTriangles, 1.));
						if (bFine) RowOf(C->GetMaterial(S.MaterialIndex)).bFine = true;
					}
				}
			}
			else if (const USkinnedMeshComponent* Bones = Cast<USkinnedMeshComponent>(C))
			{
				const FSkeletalMeshRenderData* Data = Bones->GetSkeletalMeshRenderData();
				if (!Data || Data->LODRenderData.IsEmpty() || !View.InFrustum(C->Bounds.Origin, float(C->Bounds.SphereRadius))) continue;
				const double Far = FMath::Max(FVector::Dist(C->Bounds.Origin, View.Eye), 1.0);
				const double Egg = PI * FMath::Square(C->Bounds.SphereRadius * 0.6) * FMath::Square(High * 0.5 / (Far * FMath::Max(View.TanV, 0.01)));
				double All = 0.;
				for (const FSkelMeshRenderSection& S : Data->LODRenderData[0].RenderSections) All += S.NumTriangles;
				for (const FSkelMeshRenderSection& S : Data->LODRenderData[0].RenderSections)
					Add(C->GetMaterial(S.MaterialIndex), 1., S.NumTriangles, All > 0. ? Egg * S.NumTriangles / All : 0., FMath::Max<double>(S.NumTriangles, 1.));
			}
			else continue;
			if (bNumber && !Piece.Share.IsEmpty()) Pieces.Add(MoveTemp(Piece));
		}
	}

	static void Write()
	{
		TArray<TPair<FString, FRow>> List;
		for (const auto& R : Rows) List.Emplace(R.Key, R.Value);
		// Measured pixels are those of the picture that was taken, the estimate is for 1920 x 1080. Both become pixels of 1920 x 1080 here, so they can stand side by side.
		constexpr double Full = High * High * 16.0 / 9.0;
		const double Taken = bMeasured ? FMath::Max(double(Size.X) * Size.Y, 1.0) : Full;
		const auto Pixels = [Taken](const FRow& R) { return bMeasured && !R.Blend.StartsWith(TEXT("see")) && R.Blend != TEXT("adds light") && R.Blend != TEXT("darkens") ? R.Measured * Full / Taken : R.Outline; };
		List.Sort([&](const TPair<FString, FRow>& A, const TPair<FString, FRow>& B) { return Pixels(A.Value) * FMath::Max(A.Value.Pixel, 1) > Pixels(B.Value) * FMath::Max(B.Value.Pixel, 1); });
		const TCHAR* Head = TEXT("Material,Parent,Kind,Light,Holes,BothSides,MovesPoints,MovesDepth,PickedByUnreal,PixelShaderSteps,PointShaderSteps,DepthShaderSteps,PictureReads,PictureSlots,Pictures,BiggestPicture,Pieces,Shown,Triangles,PixelsIfNothingInFrontAt1080,PixelsMeasured");
		TArray<FString> Lines = { Head };
		TMap<FString, FRow> Kinds;
		TMap<FString, int32> Members;
		for (const auto& L : List)
		{
			const FRow& R = L.Value;
			Lines.Add(FString::Printf(TEXT("%s,%s,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.0f,%.0f,%.0f,%s"), *L.Key, *R.Parent, *R.Blend, *R.Light, R.bHoles, R.bBothSides, R.bMovesPoints, R.bMovesDepth, R.bFine,
				R.Pixel, R.Point, R.Depth, R.Reads, R.Slots, R.Pictures, R.Biggest, R.Pieces, R.Shown, R.Triangles, R.Outline, bMeasured ? *FString::Printf(TEXT("%.0f"), R.Measured) : TEXT("")));
			// Summed up per parent and kind, because a parent can have a solid and a see-through child. The shader sizes are the biggest of its children.
			const FString Key = R.Parent + TEXT(",") + R.Blend;
			FRow& K = Kinds.FindOrAdd(Key);
			++Members.FindOrAdd(Key);
			K.Parent = R.Parent; K.Blend = R.Blend; K.Light = R.Light;
			K.bHoles |= R.bHoles; K.bBothSides |= R.bBothSides; K.bMovesPoints |= R.bMovesPoints; K.bMovesDepth |= R.bMovesDepth; K.bFine |= R.bFine;
			K.Pixel = FMath::Max(K.Pixel, R.Pixel); K.Point = FMath::Max(K.Point, R.Point); K.Depth = FMath::Max(K.Depth, R.Depth);
			K.Reads = FMath::Max(K.Reads, R.Reads); K.Slots = FMath::Max(K.Slots, R.Slots); K.Pictures = FMath::Max(K.Pictures, R.Pictures); K.Biggest = FMath::Max(K.Biggest, R.Biggest);
			K.Pieces += R.Pieces; K.Shown += R.Shown; K.Triangles += R.Triangles; K.Outline += R.Outline; K.Measured += R.Measured;
		}
		FFileHelper::SaveStringArrayToFile(Lines, *(Folder() / FString::Printf(TEXT("%s-%s-materials.csv"), *Tag, *Scene)));
		Kinds.ValueSort([&](const FRow& A, const FRow& B) { return Pixels(A) * FMath::Max(A.Pixel, 1) > Pixels(B) * FMath::Max(B.Pixel, 1); });
		Lines = { TEXT("Parent,Kind,Light,Children,Holes,BothSides,MovesPoints,MovesDepth,PickedByUnreal,PixelShaderSteps,PointShaderSteps,DepthShaderSteps,PictureReads,Pieces,Shown,Triangles,PixelsIfNothingInFrontAt1080,PixelsMeasured,ShareOfScreen,PixelsAt1080TimesSteps") };
		for (const auto& K : Kinds)
		{
			const FRow& R = K.Value;
			Lines.Add(FString::Printf(TEXT("%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.0f,%.0f,%.0f,%s,%.2f%%,%.0f"), *K.Key, *R.Light, Members[K.Key], R.bHoles, R.bBothSides, R.bMovesPoints, R.bMovesDepth, R.bFine,
				R.Pixel, R.Point, R.Depth, R.Reads, R.Pieces, R.Shown, R.Triangles, R.Outline, bMeasured ? *FString::Printf(TEXT("%.0f"), R.Measured) : TEXT(""), 100.0 * Pixels(R) / Full, Pixels(R) * R.Pixel));
		}
		FFileHelper::SaveStringArrayToFile(Lines, *(Folder() / FString::Printf(TEXT("%s-%s-material-kinds.csv"), *Tag, *Scene)));
		UE_LOG(LogTemp, Display, TEXT("SpeedMaterials %s: %d materials of %d parents, %s"), *Scene, Rows.Num(), Kinds.Num(), bMeasured ? TEXT("pixels measured") : TEXT("pixels estimated"));
	}

#if WITH_EDITOR
	template <typename T> static T* Node(UMaterial* M)
	{
		T* E = NewObject<T>(M);
		M->GetExpressionCollection().AddExpression(E);
		return E;
	}

	/** A step after the picture is finished that shows one bit of every pixel's number as black or white. */
	static UMaterialInstanceDynamic* MakeReader(UWorld* World)
	{
		UMaterial* M = NewObject<UMaterial>(GetTransientPackage(), NAME_None, RF_Transient);
		M->MaterialDomain = MD_PostProcess;
		M->BlendableLocation = BL_SceneColorAfterTonemapping;
		UMaterialExpressionSceneTexture* Number = Node<UMaterialExpressionSceneTexture>(M);
		Number->SceneTextureId = PPI_CustomStencil;
		UMaterialExpressionComponentMask* Red = Node<UMaterialExpressionComponentMask>(M);
		Red->R = true; Red->G = Red->B = Red->A = false;
		Red->Input.Connect(0, Number);
		UMaterialExpressionScalarParameter* By = Node<UMaterialExpressionScalarParameter>(M);
		By->ParameterName = TEXT("By"); By->DefaultValue = 1.f;
		UMaterialExpressionDivide* Shift = Node<UMaterialExpressionDivide>(M);
		Shift->A.Connect(0, Red); Shift->B.Connect(0, By);
		UMaterialExpressionFloor* Whole = Node<UMaterialExpressionFloor>(M);
		Whole->Input.Connect(0, Shift);
		UMaterialExpressionMultiply* Halve = Node<UMaterialExpressionMultiply>(M);
		Halve->A.Connect(0, Whole); Halve->ConstB = 0.5f;
		UMaterialExpressionFrac* Odd = Node<UMaterialExpressionFrac>(M);
		Odd->Input.Connect(0, Halve);
		UMaterialExpressionMultiply* Twice = Node<UMaterialExpressionMultiply>(M);
		Twice->A.Connect(0, Odd); Twice->ConstB = 2.f;
		M->GetEditorOnlyData()->EmissiveColor.Connect(0, Twice);
		M->PreEditChange(nullptr);
		M->PostEditChange();
		UMaterialInstanceDynamic* Dyn = UMaterialInstanceDynamic::Create(M, World);
		APostProcessVolume* Everywhere = World->SpawnActor<APostProcessVolume>();
		if (!Dyn || !Everywhere) return nullptr;
		Everywhere->bUnbound = true;
		Everywhere->Settings.WeightedBlendables.Array.Add(FWeightedBlendable(1.f, Dyn));
		return Dyn;
	}
#endif

	/** Gives the next 255 sets of parents their numbers. False when none are left. */
	static bool GiveNumbers()
	{
		TMap<FString, int32> NumberOf;
		Sets.Reset();
		int32 Skipped = 0;
		bool bAny = false;
		for (FPiece& P : Pieces)
		{
			UPrimitiveComponent* C = P.Part.Get();
			if (!C) continue;
			TArray<FString> Parents;
			bool bSolid = false;
			for (const auto& S : P.Share)
			{
				const FRow& R = Rows.FindChecked(S.Key);
				Parents.AddUnique(R.Parent);
				bSolid |= R.Blend == TEXT("solid") || R.Blend == TEXT("holes");
			}
			P.Number = 0;
			if (bSolid)
			{
				Parents.Sort();
				const FString Set = FString::Join(Parents, TEXT("+"));
				int32* Has = NumberOf.Find(Set);
				if (!Has)
				{
					const int32 Place = NumberOf.Num() - Round * 255;
					Has = &NumberOf.Add(Set, Place >= 0 && Place < 255 ? Place + 1 : 0);
					if (*Has) { Sets.Add(Set); bAny = true; } else if (Place >= 255) ++Skipped;
				}
				P.Number = *Has;
			}
			// Every solid piece draws its depth, with or without a number, so it hides what's behind it.
			C->SetRenderCustomDepth(bSolid);
			C->SetCustomDepthStencilValue(P.Number);
		}
		UE_LOG(LogTemp, Display, TEXT("SpeedMaterials: round %d, %d sets of materials numbered, %d left for a later round"), Round, Sets.Num(), Skipped);
		return bAny;
	}

	/** One round of eight pictures is in: count each number's pixels and share them out among the piece's materials. */
	static void Share()
	{
		TArray<double> Has;
		Has.SetNumZeroed(256);
		for (const uint8 N : Numbers) Has[N] += 1.0;
		bMeasured = true;
		TArray<TMap<FString, double>> Weights;
		Weights.SetNum(256);
		for (const FPiece& P : Pieces) if (P.Number) for (const auto& S : P.Share) Weights[P.Number].FindOrAdd(S.Key) += S.Value;
		for (int32 N = 1; N < 256; ++N)
		{
			double All = 0.;
			for (const auto& W : Weights[N]) All += W.Value;
			if (All > 0.) for (const auto& W : Weights[N]) Rows.FindChecked(W.Key).Measured += Has[N] * W.Value / All;
		}
		TArray<FColor> Show;
		Show.Reserve(Numbers.Num());
		for (const uint8 N : Numbers) Show.Add(N ? FLinearColor::MakeFromHSV8(uint8(N * 97), uint8(140 + (N * 53) % 116), uint8(120 + (N * 29) % 136)).ToFColor(true) : FColor::Black);
		TArray64<uint8> Png;
		FImageUtils::PNGCompressImageArray(Size.X, Size.Y, TArrayView64<const FColor>(Show.GetData(), Show.Num()), Png);
		FFileHelper::SaveArrayToFile(Png, *(Folder() / FString::Printf(TEXT("%s-%s-material-numbers%s.png"), *Tag, *Scene, Round ? *FString::Printf(TEXT("-%d"), Round + 1) : TEXT(""))));
		FString List;
		for (int32 i = 0; i < Sets.Num(); ++i) List += FString::Printf(TEXT("%d,%s,%.0f\n"), i + 1, *Sets[i], Has[i + 1]);
		FFileHelper::SaveStringToFile(TEXT("Number,Parents,Pixels\n") + List + FString::Printf(TEXT("0,(nothing solid),%.0f\n"), Has[0]), *(Folder() / FString::Printf(TEXT("%s-%s-material-numbers%s.csv"), *Tag, *Scene, Round ? *FString::Printf(TEXT("-%d"), Round + 1) : TEXT(""))));
	}
}

bool FSpeedMaterials::Wanted()
{
	static const bool bWanted = FParse::Param(FCommandLine::Get(), TEXT("SpeedMaterials")) || FParse::Param(FCommandLine::Get(), TEXT("SpeedMaterialPixels"));
	return bWanted;
}

void FSpeedMaterials::Sample(UWorld* World, const FString& InTag, const FString& InScene)
{
	using namespace SpeedMaterialsLocal;
	if (!World || Frames++ < CountAt) return;
	static const bool bPixels = WITH_EDITOR && FParse::Param(FCommandLine::Get(), TEXT("SpeedMaterialPixels"));
	if (!bCounted)
	{
		bCounted = true;
		Tag = InTag; Scene = InScene;
		Rows.Reset(); Pieces.Reset(); Numbers.Reset(); bMeasured = false;
		Count(World, bPixels);
		if (!bPixels) { Write(); return; }
#if WITH_EDITOR
		// The world stands still from here on. Nothing smooths or scales the picture, so every pixel holds exactly one number.
		World->GetWorldSettings()->SetTimeDilation(0.0001f);
		for (const TCHAR* Cmd : { TEXT("r.CustomDepth 3"), TEXT("ShowFlag.Rendering 1"), TEXT("r.AntiAliasingMethod 0"), TEXT("r.ScreenPercentage 100"), TEXT("r.ShadowQuality 0"), TEXT("r.AmbientOcclusionLevels 0"),
			TEXT("ShowFlag.Bloom 0"), TEXT("ShowFlag.MotionBlur 0"), TEXT("ShowFlag.Grain 0"), TEXT("ShowFlag.Vignette 0"), TEXT("DisableAllScreenMessages") }) GEngine->Exec(World, Cmd);
		Reader = MakeReader(World);
		Hook = UGameViewportClient::OnScreenshotCaptured().AddLambda([](int32 Wide, int32 Tall, const TArray<FColor>& Picture)
		{
			if (Bit < 0 || Bit > 7 || bGotPicture) return;
			if (Numbers.Num() != Picture.Num()) { Numbers.Init(0, Picture.Num()); Size = FIntPoint(Wide, Tall); }
			for (int32 i = 0; i < Picture.Num(); ++i) if (Picture[i].R > 127) Numbers[i] |= uint8(1 << Bit);
			bGotPicture = true;
		});
		Round = 0; Bit = -1; Waited = 0;
		if (!Reader.IsValid() || !GiveNumbers()) { Write(); FPlatformMisc::RequestExit(false); }
#endif
		return;
	}
#if WITH_EDITOR
	if (!bPixels || !Reader.IsValid()) return;
	// One bit after the other: say which one, let it reach the screen, take the picture, wait for it.
	if (Bit < 0 || bGotPicture)
	{
		if (Bit == 7)
		{
			Share();
			++Round; Bit = -1;
			Numbers.Reset();
			if (!GiveNumbers()) { Write(); UGameViewportClient::OnScreenshotCaptured().Remove(Hook); FPlatformMisc::RequestExit(false); Reader = nullptr; return; }
		}
		++Bit; bGotPicture = false; Waited = 0;
		Reader->SetScalarParameterValue(TEXT("By"), float(1 << Bit));
		return;
	}
	if (++Waited == Settle) FScreenshotRequest::RequestScreenshot(Folder() / TEXT("material-bit.png"), false, false);
#endif
}
