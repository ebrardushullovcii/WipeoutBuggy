#include "TowerSkinTools.h"

#if WITH_EDITOR
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Features/IModularFeatures.h"
#include "IMeshReductionInterfaces.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "MeshReductionSettings.h"
#include "OverlappingCorners.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshOperations.h"
#include "StaticMeshResources.h"

namespace
{
	/** What counts as simple: at most this many triangles, and at least this many cm across. And what counts as a label, such as the number on a sign. */
	constexpr int32 SimpleTris = 60, LabelTris = 200;
	constexpr float SimpleSize = 80.f, LabelSize = 30.f;

	struct FSkinPaint { int32 Slot = 0; float Rough = .5f, Metal = 0, Glow = 0; bool bOrm = false, bFlat = false; FLinearColor Tint = FLinearColor::White; };

	/** One version of one part, as it is drawn today, with one group of triangles per material. */
	void ReadPart(const UStaticMesh* Mesh, int32 Lod, FMeshDescription& Out)
	{
		FStaticMeshAttributes Attr(Out);
		Attr.Register();
		const FStaticMeshLODResources& Src = Mesh->GetRenderData()->LODResources[Lod];
		const FStaticMeshVertexBuffer& Buf = Src.VertexBuffers.StaticMeshVertexBuffer;
		const FPositionVertexBuffer& Pos = Src.VertexBuffers.PositionVertexBuffer;
		Attr.GetVertexInstanceUVs().SetNumChannels(1);
		TMap<FVector3f, FVertexID> Points;
		TArray<FVertexInstanceID> Corners;
		for (uint32 Idx = 0; Idx < Pos.GetNumVertices(); ++Idx)
		{
			const FVector3f At = Pos.VertexPosition(Idx);
			FVertexID* Point = Points.Find(At);
			if (!Point) { Point = &Points.Add(At, Out.CreateVertex()); Attr.GetVertexPositions()[*Point] = At; }
			const FVertexInstanceID Corner = Corners.Add_GetRef(Out.CreateVertexInstance(*Point));
			const FVector3f X = FVector3f(Buf.VertexTangentX(Idx)), Y = Buf.VertexTangentY(Idx), Z = FVector3f(Buf.VertexTangentZ(Idx));
			Attr.GetVertexInstanceNormals()[Corner] = Z;
			Attr.GetVertexInstanceTangents()[Corner] = X;
			Attr.GetVertexInstanceBinormalSigns()[Corner] = FVector3f::DotProduct(FVector3f::CrossProduct(Z, X), Y) < 0 ? -1.f : 1.f;
			Attr.GetVertexInstanceColors()[Corner] = FVector4f(1, 1, 1, 1);
			Attr.GetVertexInstanceUVs().Set(Corner, 0, Buf.GetNumTexCoords() > 0 ? Buf.GetVertexUV(Idx, 0) : FVector2f::ZeroVector);
		}
		const FIndexArrayView Order = Src.IndexBuffer.GetArrayView();
		for (const FStaticMeshSection& Section : Src.Sections)
		{
			const FPolygonGroupID Group = Out.CreatePolygonGroup();
			const UMaterialInterface* Paint = Mesh->GetMaterial(Section.MaterialIndex);
			Attr.GetPolygonGroupMaterialSlotNames()[Group] = Paint ? Paint->GetFName() : NAME_None;
			for (uint32 Tri = 0; Tri < Section.NumTriangles; ++Tri)
			{
				const FVertexInstanceID Three[3] = { Corners[Order[Section.FirstIndex + Tri * 3]], Corners[Order[Section.FirstIndex + Tri * 3 + 1]], Corners[Order[Section.FirstIndex + Tri * 3 + 2]] };
				const FVertexID A = Out.GetVertexInstanceVertex(Three[0]), B = Out.GetVertexInstanceVertex(Three[1]), C = Out.GetVertexInstanceVertex(Three[2]);
				if (A != B && B != C && A != C) Out.CreateTriangle(Group, Three);
			}
		}
	}

	/** A mesh with only these triangles of another. */
	FMeshDescription Only(FMeshDescription& From, const TArray<FTriangleID>& Which)
	{
		FMeshDescription Out;
		FStaticMeshAttributes To(Out), Old(From);
		To.Register();
		TMap<FPolygonGroupID, FPolygonGroupID> Groups;
		TMap<FVertexID, FVertexID> Points;
		TMap<FVertexInstanceID, FVertexInstanceID> Corners;
		for (const FTriangleID Tri : Which)
		{
			const FPolygonGroupID OldGroup = From.GetTrianglePolygonGroup(Tri);
			FPolygonGroupID& Group = Groups.FindOrAdd(OldGroup, INDEX_NONE);
			if (Group == INDEX_NONE) { Group = Out.CreatePolygonGroup(); To.GetPolygonGroupMaterialSlotNames()[Group] = Old.GetPolygonGroupMaterialSlotNames()[OldGroup]; }
			FVertexInstanceID Three[3];
			for (int32 Side = 0; Side < 3; ++Side)
			{
				const FVertexInstanceID Was = From.GetTriangleVertexInstance(Tri, Side);
				FVertexInstanceID& New = Corners.FindOrAdd(Was, INDEX_NONE);
				if (New == INDEX_NONE)
				{
					const FVertexID OldPoint = From.GetVertexInstanceVertex(Was);
					FVertexID& Point = Points.FindOrAdd(OldPoint, INDEX_NONE);
					if (Point == INDEX_NONE) { Point = Out.CreateVertex(); To.GetVertexPositions()[Point] = Old.GetVertexPositions()[OldPoint]; }
					New = Out.CreateVertexInstance(Point);
					To.GetVertexInstanceNormals()[New] = Old.GetVertexInstanceNormals()[Was];
					To.GetVertexInstanceTangents()[New] = Old.GetVertexInstanceTangents()[Was];
					To.GetVertexInstanceBinormalSigns()[New] = Old.GetVertexInstanceBinormalSigns()[Was];
					To.GetVertexInstanceColors()[New] = Old.GetVertexInstanceColors()[Was];
					To.GetVertexInstanceUVs().Set(New, 0, Old.GetVertexInstanceUVs().Get(Was, 0));
				}
				Three[Side] = New;
			}
			Out.CreateTriangle(Group, Three);
		}
		return Out;
	}

	/** Takes the big simple pieces out, such as a door, a sign or a table top, and answers with them. Thinning would bend them, and then what lies on top sinks in. Labels come out by Lift cm, because what's behind them does get bent. */
	FMeshDescription TakeSimple(FMeshDescription& Mesh, float Lift)
	{
		TMap<FVertexID, FVertexID> Up;
		const auto Root = [&Up](FVertexID V) { while (Up[V] != V) V = Up[V] = Up[Up[V]]; return V; };
		for (const FVertexID V : Mesh.Vertices().GetElementIDs()) Up.Add(V, V);
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
		{
			const TArrayView<const FVertexID> Three = Mesh.GetTriangleVertices(Tri);
			const FVertexID A = Root(Three[0]); Up[Root(Three[1])] = A; Up[Root(Three[2])] = A;
		}
		struct FPiece { int32 Num = 0; FBox3f Box = FBox3f(ForceInit); FVector3f Facing = FVector3f::ZeroVector; float Area = 0; };
		TMap<FVertexID, FPiece> Pieces;
		const TVertexAttributesConstRef<FVector3f> Where = FStaticMeshConstAttributes(Mesh).GetVertexPositions();
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
		{
			const TArrayView<const FVertexID> Three = Mesh.GetTriangleVertices(Tri);
			FPiece& Piece = Pieces.FindOrAdd(Root(Three[0]));
			++Piece.Num;
			for (const FVertexID V : Three) Piece.Box += Where[V];
			const FVector3f Facing = FVector3f::CrossProduct(Where[Three[2]] - Where[Three[0]], Where[Three[1]] - Where[Three[0]]);
			Piece.Facing += Facing;
			Piece.Area += Facing.Size();
		}
		TArray<FTriangleID> Bent, Plain;
		TMap<FVertexID, FVector3f> Labels;
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
		{
			const FPiece& Piece = Pieces[Root(Mesh.GetTriangleVertices(Tri)[0])];
			const float Size = Piece.Box.GetSize().Size();
			// A sheet that faces one way. In a closed shape, the sides cancel each other out.
			const bool bLabel = Piece.Num <= LabelTris && Size > LabelSize && Piece.Facing.Size() > Piece.Area * .85f;
			if (bLabel) for (const FVertexID V : Mesh.GetTriangleVertices(Tri)) Labels.Add(V, Piece.Facing.GetSafeNormal());
			(bLabel || (Piece.Num <= SimpleTris && Size > SimpleSize) ? Plain : Bent).Add(Tri);
		}
		for (const auto& Label : Labels) FStaticMeshAttributes(Mesh).GetVertexPositions()[Label.Key] += Label.Value * Lift;
		FMeshDescription Simple = Only(Mesh, Plain);
		Mesh = Only(Mesh, Bent);
		return Simple;
	}

	void Thin(FMeshDescription& Mesh, float Keep)
	{
		// Small flat things such as signs and tables fall apart first, and there is little to win from them.
		Keep = FMath::Max(Keep, 160.f / FMath::Max(Mesh.Triangles().Num(), 1));
		if (Keep >= .99f || Mesh.Triangles().Num() == 0) return;
		TArray<IMeshReductionModule*> Modules = IModularFeatures::Get().GetModularFeatureImplementations<IMeshReductionModule>(IMeshReductionModule::GetModularFeatureName());
		IMeshReduction* Reducer = nullptr;
		for (IMeshReductionModule* Module : Modules) if (!Reducer) Reducer = Module->GetStaticMeshReductionInterface();
		if (!Reducer) { UE_LOG(LogTemp, Error, TEXT("Tower skins: nothing here can thin out a mesh")); return; }
		FOverlappingCorners Same;
		FStaticMeshOperations::FindOverlappingCorners(Same, Mesh, UE_THRESH_POINTS_ARE_SAME);
		FMeshReductionSettings How;
		How.PercentTriangles = Keep;
		How.WeldingThreshold = 0;
		FMeshDescription Less;
		FStaticMeshAttributes(Less).Register();
		float Off = 0;
		Reducer->ReduceMeshDescription(Less, Off, Mesh, Same, How);
		if (Less.Triangles().Num() > 0) Mesh = MoveTemp(Less);
	}

	/** Adds a part to the tower. Its points stay where they are around the part's own middle: the picture says where that is. */
	void AddPart(FMeshDescription& Whole, const TArray<FPolygonGroupID>& Slots, FMeshDescription& Part, int32 Index, const TMap<FName, FSkinPaint>& Paints)
	{
		FStaticMeshAttributes To(Whole), From(Part);
		TMap<FVertexID, FVertexID> Points;
		TMap<TPair<FVertexInstanceID, FPolygonGroupID>, FVertexInstanceID> Corners;
		for (const FTriangleID Tri : Part.Triangles().GetElementIDs())
		{
			const FPolygonGroupID Group = Part.GetTrianglePolygonGroup(Tri);
			const FName Name = From.GetPolygonGroupMaterialSlotNames()[Group];
			const FSkinPaint* Paint = Paints.Find(Name);
			if (!Paint) { UE_LOG(LogTemp, Error, TEXT("Tower skins: no paint %s"), *Name.ToString()); continue; }
			FVertexInstanceID Three[3];
			for (int32 Side = 0; Side < 3; ++Side)
			{
				const FVertexInstanceID Old = Part.GetTriangleVertexInstance(Tri, Side);
				FVertexInstanceID& New = Corners.FindOrAdd({ Old, Group }, INDEX_NONE);
				if (New == INDEX_NONE)
				{
					const FVertexID OldPoint = Part.GetVertexInstanceVertex(Old);
					FVertexID& Point = Points.FindOrAdd(OldPoint, INDEX_NONE);
					if (Point == INDEX_NONE) { Point = Whole.CreateVertex(); To.GetVertexPositions()[Point] = From.GetVertexPositions()[OldPoint]; }
					New = Whole.CreateVertexInstance(Point);
					To.GetVertexInstanceNormals()[New] = From.GetVertexInstanceNormals()[Old];
					To.GetVertexInstanceTangents()[New] = From.GetVertexInstanceTangents()[Old];
					To.GetVertexInstanceBinormalSigns()[New] = From.GetVertexInstanceBinormalSigns()[Old];
					To.GetVertexInstanceColors()[New] = FVector4f(Paint->Tint.R, Paint->Tint.G, Paint->Tint.B, 1);
					To.GetVertexInstanceUVs().Set(New, 0, Paint->bFlat ? FVector2f::ZeroVector : From.GetVertexInstanceUVs().Get(Old, 0));
					To.GetVertexInstanceUVs().Set(New, 1, FVector2f(float(Index), Paint->Glow));
					To.GetVertexInstanceUVs().Set(New, 2, FVector2f(Paint->Rough, Paint->Metal * .5f + .25f + (Paint->bOrm ? 1.f : 0.f) + (Paint->bFlat ? 2.f : 0.f)));
				}
				Three[Side] = New;
			}
			Whole.CreateTriangle(Slots[Paint->Slot], Three);
		}
	}
}
#endif

TArray<int32> UTowerSkinTools::Join(UStaticMesh* Into, const FString& Json)
{
	TArray<int32> Out;
#if WITH_EDITOR
	TSharedPtr<FJsonObject> Root;
	if (!Into || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root) return Out;

	TMap<FName, FSkinPaint> Paints;
	for (const auto& Item : Root->GetObjectField(TEXT("paints"))->Values)
	{
		const TSharedPtr<FJsonObject>& Obj = Item.Value->AsObject();
		FSkinPaint& Paint = Paints.Add(FName(*Item.Key));
		Paint.Slot = Obj->GetIntegerField(TEXT("slot"));
		Paint.Rough = float(Obj->GetNumberField(TEXT("rough"))); Paint.Metal = float(Obj->GetNumberField(TEXT("metal")));
		Paint.Glow = float(Obj->GetNumberField(TEXT("glow"))); Paint.bOrm = Obj->GetBoolField(TEXT("orm")); Paint.bFlat = Obj->GetBoolField(TEXT("flat"));
		const TArray<TSharedPtr<FJsonValue>>& Tint = Obj->GetArrayField(TEXT("tint"));
		Paint.Tint = FLinearColor(float(Tint[0]->AsNumber()), float(Tint[1]->AsNumber()), float(Tint[2]->AsNumber()));
	}
	TArray<FStaticMaterial> Materials;
	for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("slots")))
	{
		const TSharedPtr<FJsonObject>& Obj = Item->AsObject();
		const FName Name(*Obj->GetStringField(TEXT("name")));
		Materials.Add(FStaticMaterial(LoadObject<UMaterialInterface>(nullptr, *Obj->GetStringField(TEXT("material"))), Name, Name));
	}
	TArray<double> Cuts;
	for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("cuts"))) Cuts.Add(Item->AsNumber());

	// How much a picture is stretched says how sharp it has to be loaded. The engine would take the average of all parts, so parts that need more would stay blurry.
	for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("parts")))
	{
		const UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Item->AsObject()->GetStringField(TEXT("mesh")));
		if (Mesh) for (const FStaticMaterial& Material : Mesh->GetStaticMaterials())
		{
			const FSkinPaint* Paint = Material.MaterialInterface ? Paints.Find(Material.MaterialInterface->GetFName()) : nullptr;
			if (!Paint || Paint->bFlat || !Materials.IsValidIndex(Paint->Slot)) continue;
			FMeshUVChannelInfo& Info = Materials[Paint->Slot].UVChannelData;
			Info.bInitialized = Info.bOverrideDensities = true;
			Info.LocalUVDensities[0] = FMath::Max(Info.LocalUVDensities[0], Material.UVChannelData.LocalUVDensities[0]);
		}
	}

	Into->Modify();
	Into->SetStaticMaterials(Materials);
	Into->SetNumSourceModels(0);
	Into->SetNumSourceModels(Cuts.Num());
	Into->GetSectionInfoMap().Clear();
	Into->SetAutoComputeLODScreenSize(false);
	for (int32 Lod = 0; Lod < Cuts.Num(); ++Lod)
	{
		FStaticMeshSourceModel& Model = Into->GetSourceModel(Lod);
		Model.BuildSettings.bRecomputeNormals = false;
		Model.BuildSettings.bRecomputeTangents = false;
		Model.BuildSettings.bGenerateLightmapUVs = false;
		Model.BuildSettings.bRemoveDegenerates = false;
		Model.BuildSettings.DistanceFieldResolutionScale = 0;
		Model.ReductionSettings.PercentTriangles = 1;
		Model.ScreenSize = 1.f / (1 << (Lod * 2));

		FMeshDescription* Whole = Into->CreateMeshDescription(Lod);
		FStaticMeshAttributes Attr(*Whole);
		Attr.Register();
		Attr.GetVertexInstanceUVs().SetNumChannels(3);
		TArray<FPolygonGroupID> Slots;
		for (const FStaticMaterial& Material : Materials)
		{
			Slots.Add(Whole->CreatePolygonGroup());
			Attr.GetPolygonGroupMaterialSlotNames()[Slots.Last()] = Material.ImportedMaterialSlotName;
		}
		for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("parts")))
		{
			const TSharedPtr<FJsonObject>& Obj = Item->AsObject();
			const UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Obj->GetStringField(TEXT("mesh")));
			if (!Mesh || !Mesh->GetRenderData()) { UE_LOG(LogTemp, Error, TEXT("Tower skins: no mesh %s"), *Obj->GetStringField(TEXT("mesh"))); return Out; }
			const int32 Own = FMath::Min(Lod, Mesh->GetNumLODs() - 1);
			FMeshDescription Part;
			ReadPart(Mesh, Own, Part);
			const float Keep = float(Cuts[Lod] / Cuts[Own]);
			if (Keep < .99f)
			{
				FMeshDescription Simple = TakeSimple(Part, Lod * 4.f);
				AddPart(*Whole, Slots, Simple, Obj->GetIntegerField(TEXT("index")), Paints);
				Thin(Part, Keep);
			}
			AddPart(*Whole, Slots, Part, Obj->GetIntegerField(TEXT("index")), Paints);
		}
		int32 Section = 0;
		for (int32 Slot = 0; Slot < Slots.Num(); ++Slot)
		{
			if (Whole->GetNumPolygonGroupTriangles(Slots[Slot]) == 0) continue;
			FMeshSectionInfo Info(Slot);
			Info.bEnableCollision = false;
			Into->GetSectionInfoMap().Set(Lod, Section++, Info);
		}
		Out.Add(Whole->Triangles().Num());
		Into->CommitMeshDescription(Lod);
	}
	Into->GetOriginalSectionInfoMap().CopyFrom(Into->GetSectionInfoMap());
	FMeshNaniteSettings Nanite = Into->GetNaniteSettings();
	Nanite.bEnabled = false;
	Into->SetNaniteSettings(Nanite);
	Into->bGenerateMeshDistanceField = false;
	Into->SetPositiveBoundsExtension(FVector::ZeroVector);
	Into->SetNegativeBoundsExtension(FVector::ZeroVector);
	Into->Build(true);
	// All parts lie in a heap around the middle, so the box has to be told how far the tower reaches.
	const TArray<TSharedPtr<FJsonValue>>& Reach = Root->GetArrayField(TEXT("reach"));
	const FBox Heap = Into->GetBoundingBox();
	const FVector Low(Reach[0]->AsNumber(), Reach[1]->AsNumber(), Reach[2]->AsNumber()), High(Reach[3]->AsNumber(), Reach[4]->AsNumber(), Reach[5]->AsNumber());
	Into->SetNegativeBoundsExtension(FVector::Max(Heap.Min - Low, FVector::ZeroVector));
	Into->SetPositiveBoundsExtension(FVector::Max(High - Heap.Max, FVector::ZeroVector));
	Into->CalculateExtendedBounds();
	Into->PostEditChange();
	Into->MarkPackageDirty();
#endif
	return Out;
}
