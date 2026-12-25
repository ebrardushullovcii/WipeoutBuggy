#include "TowerSkinTools.h"

#if WITH_EDITOR
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Async/ParallelFor.h"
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
	void ReadPart(const UStaticMesh* Mesh, int32 Lod, FMeshDescription& Out, int32 Channels = 1)
	{
		FStaticMeshAttributes Attr(Out);
		Attr.Register();
		const FStaticMeshLODResources& Src = Mesh->GetRenderData()->LODResources[Lod];
		const FStaticMeshVertexBuffer& Buf = Src.VertexBuffers.StaticMeshVertexBuffer;
		const FPositionVertexBuffer& Pos = Src.VertexBuffers.PositionVertexBuffer;
		Attr.GetVertexInstanceUVs().SetNumChannels(Channels);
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
			for (int32 Channel = 0; Channel < Channels; ++Channel) Attr.GetVertexInstanceUVs().Set(Corner, Channel, int32(Buf.GetNumTexCoords()) > Channel ? Buf.GetVertexUV(Idx, Channel) : FVector2f::ZeroVector);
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
		const int32 Channels = Old.GetVertexInstanceUVs().GetNumChannels();
		To.GetVertexInstanceUVs().SetNumChannels(Channels);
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
					for (int32 Channel = 0; Channel < Channels; ++Channel) To.GetVertexInstanceUVs().Set(New, Channel, Old.GetVertexInstanceUVs().Get(Was, Channel));
				}
				Three[Side] = New;
			}
			Out.CreateTriangle(Group, Three);
		}
		return Out;
	}

	/** Takes the big simple pieces out, such as a door, a sign or a table top, and answers with them. Thinning would bend them, and then what lies on top sinks in. Labels come out by Lift cm, because what's behind them does get bent. */
	FMeshDescription TakeSimple(FMeshDescription& Mesh, float Lift, int32 MostSimple = SimpleTris, int32 MostLabel = LabelTris)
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
			const bool bLabel = Piece.Num <= MostLabel && Size > LabelSize && Piece.Facing.Size() > Piece.Area * .85f;
			if (bLabel) for (const FVertexID V : Mesh.GetTriangleVertices(Tri)) Labels.Add(V, Piece.Facing.GetSafeNormal());
			(bLabel || (Piece.Num <= MostSimple && Size > SimpleSize) ? Plain : Bent).Add(Tri);
		}
		for (const auto& Label : Labels) FStaticMeshAttributes(Mesh).GetVertexPositions()[Label.Key] += Label.Value * Lift;
		FMeshDescription Out = Only(Mesh, Plain);
		Mesh = Only(Mesh, Bent);
		return Out;
	}

	/** At least Least triangles stay: small flat things such as signs and tables fall apart first, and there is little to win from them. */
	void Thin(FMeshDescription& Mesh, float Keep, float Least = 160.f)
	{
		Keep = FMath::Max(Keep, Least / FMath::Max(Mesh.Triangles().Num(), 1));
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

	/** Which triangles hang together: the same number for each of a piece. Copies that lie in the same place but hang on other bones, like the snowmen in the fridge, are pieces of their own. */
	TMap<FTriangleID, int32> PiecesOf(const FMeshDescription& Mesh)
	{
		const auto Uv = FStaticMeshConstAttributes(Mesh).GetVertexInstanceUVs();
		const bool bBones = Uv.GetNumChannels() > 2;  // only merged towers have them
		TArray<int32> Up;
		TMap<TTuple<FVertexID, FVector2f, FVector2f>, int32> Points;
		TMap<FTriangleID, int32> Out;
		const auto Root = [&Up](int32 At) { while (Up[At] != At) At = Up[At] = Up[Up[At]]; return At; };
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
			for (const FVertexInstanceID Corner : Mesh.GetTriangleVertexInstances(Tri))
			{
				int32& Point = Points.FindOrAdd(MakeTuple(Mesh.GetVertexInstanceVertex(Corner), bBones ? Uv.Get(Corner, 1) : FVector2f::ZeroVector, bBones ? Uv.Get(Corner, 2) : FVector2f::ZeroVector), INDEX_NONE);
				if (Point == INDEX_NONE) Point = Up.Add(Up.Num());
				int32& Has = Out.FindOrAdd(Tri, Point);
				if (Has != Point) Up[Root(Point)] = Root(Has);
			}
		for (auto& Piece : Out) Piece.Value = Root(Piece.Value);
		return Out;
	}

	/** The bones of a point, in the three channels after its picture. See bake_merged.py: two bones, how much of each, then the third bone and how much of that. */
	struct FHold { FVector2f Bones, Much, Third; };

	/** How much surface all its triangles have together. */
	double SurfaceOf(const FMeshDescription& Mesh)
	{
		const auto At = Mesh.GetVertexPositions();
		double Sum = 0;
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
		{
			const TArrayView<const FVertexID> Three = Mesh.GetTriangleVertices(Tri);
			Sum += FVector3f::CrossProduct(At[Three[1]] - At[Three[0]], At[Three[2]] - At[Three[0]]).Size() * .5;
		}
		return Sum;
	}

	/** Thins without losing much surface: thin planks and coils can vanish as a whole and show what's behind them. Then more triangles stay. */
	void ThinWhole(FMeshDescription& Mesh, float Keep, float Least)
	{
		constexpr double LeastSurface = .8;
		const double Surface = SurfaceOf(Mesh);
		const FMeshDescription Full = Mesh;
		Thin(Mesh, Keep, Least);
		for (float More = Keep * 1.6f; SurfaceOf(Mesh) < Surface * LeastSurface; More *= 1.6f)
		{
			Mesh = Full;
			if (More >= 1.f) break;
			Thin(Mesh, More, Least);
		}
	}

	/** Leaves out what hangs together and is smaller than this many cm. */
	void DropSmall(FMeshDescription& Mesh, float Small)
	{
		const TMap<FTriangleID, int32> Piece = PiecesOf(Mesh);
		const TVertexAttributesConstRef<FVector3f> Where = FStaticMeshConstAttributes(Mesh).GetVertexPositions();
		TMap<int32, FBox3f> Box;
		for (const auto& Tri : Piece) for (const FVertexID V : Mesh.GetTriangleVertices(Tri.Key)) Box.FindOrAdd(Tri.Value, FBox3f(ForceInit)) += Where[V];
		TArray<FTriangleID> Stay;
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs()) if (Box[Piece[Tri]].GetSize().Size() >= Small) Stay.Add(Tri);
		if (Stay.Num() < Mesh.Triangles().Num()) Mesh = Only(Mesh, Stay);
	}

	/** Thins a merged tower. Every bone's rigid pieces are thinned by themselves, so nothing sticks to a neighbour that moves away. What bends is thinned together with what hangs on the same bones, and keeps the hold of the nearest old point. Pieces under Small cm are left out. */
	TArray<FMeshDescription> ThinMerged(FMeshDescription& Mesh, float Keep, float Small, float Lift, int32 Simple)
	{
		constexpr int32 Bends = -1;
		FStaticMeshAttributes Attr(Mesh);
		const auto Uv = Attr.GetVertexInstanceUVs();
		const auto Where = Attr.GetVertexPositions();
		const TMap<FTriangleID, int32> Piece = PiecesOf(Mesh);
		TMap<int32, int32> BoneOf;
		TMap<int32, FBox3f> BoxOf;
		TMap<int32, TSet<int32>> AllBones;
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
			for (const FVertexInstanceID Corner : Mesh.GetTriangleVertexInstances(Tri))
			{
				const int32 Root = Piece[Tri];
				const int32 Bone = Uv.Get(Corner, 2).X > .999f ? FMath::RoundToInt(Uv.Get(Corner, 1).X) : Bends;
				int32& Has = BoneOf.FindOrAdd(Root, Bone);
				if (Has != Bone) Has = Bends;
				BoxOf.FindOrAdd(Root, FBox3f(ForceInit)) += Where[Mesh.GetVertexInstanceVertex(Corner)];
				TSet<int32>& Bones = AllBones.FindOrAdd(Root);
				const float Much[] = { Uv.Get(Corner, 2).X, Uv.Get(Corner, 2).Y, Uv.Get(Corner, 3).Y };
				const float Which[] = { Uv.Get(Corner, 1).X, Uv.Get(Corner, 1).Y, Uv.Get(Corner, 3).X };
				for (int32 k = 0; k < 3; ++k) if (Much[k] > .001f) Bones.Add(FMath::RoundToInt(Which[k]));
			}
		// Bending pieces on the same bones share a number under zero.
		TMap<FString, int32> Sets;
		for (auto& Has : BoneOf)
			if (Has.Value == Bends)
			{
				TArray<int32> Bones = AllBones[Has.Key].Array();
				Bones.Sort();
				Has.Value = Sets.FindOrAdd(FString::JoinBy(Bones, TEXT(" "), [](int32 Bone) { return FString::FromInt(Bone); }), Bends - Sets.Num());
			}
		TMap<int32, TArray<FTriangleID>> Groups;
		for (const FTriangleID Tri : Mesh.Triangles().GetElementIDs())
		{
			const int32 Root = Piece[Tri];
			if (BoxOf[Root].GetSize().Size() >= Small) Groups.FindOrAdd(BoneOf[Root]).Add(Tri);
		}
		TArray<FMeshDescription> Out;
		for (const auto& Group : Groups)
		{
			FMeshDescription Part = Only(Mesh, Group.Value);
			TMap<FName, TArray<TPair<FVector3f, FHold>>> Olds;
			if (Group.Key < 0)
			{
				FStaticMeshAttributes Was(Part);
				for (const FTriangleID Tri : Part.Triangles().GetElementIDs())
					for (const FVertexInstanceID Corner : Part.GetTriangleVertexInstances(Tri))
						Olds.FindOrAdd(Was.GetPolygonGroupMaterialSlotNames()[Part.GetTrianglePolygonGroup(Tri)]).Emplace(Was.GetVertexPositions()[Part.GetVertexInstanceVertex(Corner)],
							FHold{ Was.GetVertexInstanceUVs().Get(Corner, 1), Was.GetVertexInstanceUVs().Get(Corner, 2), Was.GetVertexInstanceUVs().Get(Corner, 3) });
			}
			else Out.Add(TakeSimple(Part, Lift, Simple, Simple * 3));
			const int32 Was = Part.Triangles().Num();
			ThinWhole(Part, Keep, 12.f);
			UE_LOG(LogTemp, Verbose, TEXT("Merged towers: bone %d, %d simple, %d thinned to %d"), Group.Key, Out.Num() && Group.Key >= 0 ? Out.Last().Triangles().Num() : 0, Was, Part.Triangles().Num());
			FStaticMeshAttributes Now(Part);
			auto To = Now.GetVertexInstanceUVs();
			if (To.GetNumChannels() < 4) To.SetNumChannels(4);
			struct FPoint { FVertexInstanceID Corner; const TArray<TPair<FVector3f, FHold>>* From; FVector3f At; FHold Hold; };
			TArray<FPoint> Points;
			for (const FTriangleID Tri : Part.Triangles().GetElementIDs())
				for (const FVertexInstanceID Corner : Part.GetTriangleVertexInstances(Tri))
					Points.Add({ Corner, Olds.Find(Now.GetPolygonGroupMaterialSlotNames()[Part.GetTrianglePolygonGroup(Tri)]), Now.GetVertexPositions()[Part.GetVertexInstanceVertex(Corner)], { FVector2f(float(Group.Key), float(Group.Key)), FVector2f(1, 0), FVector2f(float(Group.Key), 0) } });
			if (Group.Key < 0) ParallelFor(Points.Num(), [&Points](int32 Idx)
			{
				FPoint& Point = Points[Idx];
				float Best = UE_BIG_NUMBER;
				if (Point.From) for (const auto& Old : *Point.From)
					if (const float Off = FVector3f::DistSquared(Old.Key, Point.At); Off < Best) { Best = Off; Point.Hold = Old.Value; }
			});
			for (const FPoint& Point : Points) { To.Set(Point.Corner, 1, Point.Hold.Bones); To.Set(Point.Corner, 2, Point.Hold.Much); To.Set(Point.Corner, 3, Point.Hold.Third); }
			Out.Add(MoveTemp(Part));
		}
		return Out;
	}

	/** Adds a piece of a merged tower. A solid paint becomes its number in the last channel, in place of the third bone's share, which the material works out by itself. */
	void AddMerged(FMeshDescription& Whole, const TArray<FPolygonGroupID>& Slots, FMeshDescription& Part, const TMap<FName, FIntPoint>& Paints)
	{
		FStaticMeshAttributes To(Whole), From(Part);
		TMap<FVertexID, FVertexID> Points;
		TMap<TPair<FVertexInstanceID, FPolygonGroupID>, FVertexInstanceID> Corners;
		for (const FTriangleID Tri : Part.Triangles().GetElementIDs())
		{
			const FPolygonGroupID Group = Part.GetTrianglePolygonGroup(Tri);
			const FName Name = From.GetPolygonGroupMaterialSlotNames()[Group];
			const FIntPoint* Paint = Paints.Find(Name);
			if (!Paint) { UE_LOG(LogTemp, Error, TEXT("Merged towers: no paint %s"), *Name.ToString()); continue; }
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
					To.GetVertexInstanceColors()[New] = From.GetVertexInstanceColors()[Old];
					for (int32 Channel = 0; Channel < 4; ++Channel) To.GetVertexInstanceUVs().Set(New, Channel, From.GetVertexInstanceUVs().Get(Old, Channel));
					if (Paint->Y >= 0) To.GetVertexInstanceUVs().Set(New, 3, FVector2f(From.GetVertexInstanceUVs().Get(Old, 3).X, float(Paint->Y)));
				}
				Three[Side] = New;
			}
			Whole.CreateTriangle(Slots[Paint->X], Three);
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
	struct FStep { float Keep = 1, Small = 0, Lift = 0; int32 Simple = 0, Least = 0; };
	TArray<FStep> Steps;
	for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("steps")))
	{
		const TSharedPtr<FJsonObject>& Obj = Item->AsObject();
		Steps.Add({ float(Obj->GetNumberField(TEXT("keep"))), float(Obj->GetNumberField(TEXT("small"))), float(Obj->GetNumberField(TEXT("lift"))), Obj->GetIntegerField(TEXT("simple")), Obj->GetIntegerField(TEXT("least")) });
	}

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
	Into->SetNumSourceModels(Steps.Num());
	Into->GetSectionInfoMap().Clear();
	Into->SetAutoComputeLODScreenSize(false);
	for (int32 Lod = 0; Lod < Steps.Num(); ++Lod)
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
			const FStep& Step = Steps[Lod];
			if (Step.Small > 0) DropSmall(Part, Step.Small);
			const float Keep = Step.Keep / Steps[Own].Keep;
			if (Keep < .99f)
			{
				FMeshDescription Simple = TakeSimple(Part, Step.Lift, Step.Simple, Step.Simple * 3);
				AddPart(*Whole, Slots, Simple, Obj->GetIntegerField(TEXT("index")), Paints);
				ThinWhole(Part, Keep, Step.Least);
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

int32 UTowerSkinTools::JoinMerged(UStaticMesh* Into, const FString& Json)
{
#if WITH_EDITOR
	TSharedPtr<FJsonObject> Root;
	if (!Into || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root) return 0;
	const UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Root->GetStringField(TEXT("mesh")));
	if (!Mesh || !Mesh->GetRenderData()) { UE_LOG(LogTemp, Error, TEXT("Merged towers: no mesh %s"), *Root->GetStringField(TEXT("mesh"))); return 0; }
	TMap<FName, FIntPoint> Paints;
	for (const auto& Item : Root->GetObjectField(TEXT("paints"))->Values)
		Paints.Add(FName(*Item.Key), FIntPoint(Item.Value->AsObject()->GetIntegerField(TEXT("slot")), Item.Value->AsObject()->GetIntegerField(TEXT("paint"))));
	TArray<FStaticMaterial> Materials;
	for (const TSharedPtr<FJsonValue>& Item : Root->GetArrayField(TEXT("slots")))
	{
		const TSharedPtr<FJsonObject>& Obj = Item->AsObject();
		const FName Name(*Obj->GetStringField(TEXT("name")));
		Materials.Add(FStaticMaterial(LoadObject<UMaterialInterface>(nullptr, *Obj->GetStringField(TEXT("material"))), Name, Name));
	}
	// As sharp as the paint that needs it most, see Join.
	for (const FStaticMaterial& Material : Mesh->GetStaticMaterials())
	{
		const FIntPoint* Paint = Material.MaterialInterface ? Paints.Find(Material.MaterialInterface->GetFName()) : nullptr;
		if (!Paint || !Materials.IsValidIndex(Paint->X)) continue;
		FMeshUVChannelInfo& Info = Materials[Paint->X].UVChannelData;
		Info.bInitialized = Info.bOverrideDensities = true;
		Info.LocalUVDensities[0] = FMath::Max(Info.LocalUVDensities[0], Material.UVChannelData.LocalUVDensities[0]);
	}
	Into->Modify();
	Into->SetStaticMaterials(Materials);
	Into->SetNumSourceModels(0);
	Into->SetNumSourceModels(1);
	Into->GetSectionInfoMap().Clear();
	FStaticMeshSourceModel& Model = Into->GetSourceModel(0);
	Model.BuildSettings.bRecomputeNormals = false;
	Model.BuildSettings.bRecomputeTangents = false;
	Model.BuildSettings.bGenerateLightmapUVs = false;
	Model.BuildSettings.bRemoveDegenerates = false;
	Model.BuildSettings.DistanceFieldResolutionScale = 0;
	Model.BuildSettings.bUseFullPrecisionUVs = Mesh->GetRenderData()->LODResources[0].VertexBuffers.StaticMeshVertexBuffer.GetUseFullPrecisionUVs();
	Model.ReductionSettings.PercentTriangles = 1;
	FMeshDescription* Whole = Into->CreateMeshDescription(0);
	FStaticMeshAttributes Attr(*Whole);
	Attr.Register();
	Attr.GetVertexInstanceUVs().SetNumChannels(4);
	TArray<FPolygonGroupID> Slots;
	for (const FStaticMaterial& Material : Materials)
	{
		Slots.Add(Whole->CreatePolygonGroup());
		Attr.GetPolygonGroupMaterialSlotNames()[Slots.Last()] = Material.ImportedMaterialSlotName;
	}
	FMeshDescription Old;
	ReadPart(Mesh, 0, Old, 4);
	const float Keep = float(Root->GetNumberField(TEXT("keep"))), Small = float(Root->GetNumberField(TEXT("small")));
	if (Keep < .99f) for (FMeshDescription& Part : ThinMerged(Old, Keep, Small, float(Root->GetNumberField(TEXT("lift"))), Root->GetIntegerField(TEXT("simple")))) AddMerged(*Whole, Slots, Part, Paints);
	else AddMerged(*Whole, Slots, Old, Paints);
	int32 Section = 0;
	for (int32 Slot = 0; Slot < Slots.Num(); ++Slot)
	{
		if (Whole->GetNumPolygonGroupTriangles(Slots[Slot]) == 0) continue;
		FMeshSectionInfo Info(Slot);
		Info.bEnableCollision = false;
		Into->GetSectionInfoMap().Set(0, Section++, Info);
	}
	const int32 Tris = Whole->Triangles().Num();
	Into->CommitMeshDescription(0);
	Into->GetOriginalSectionInfoMap().CopyFrom(Into->GetSectionInfoMap());
	FMeshNaniteSettings Nanite = Into->GetNaniteSettings();
	Nanite.bEnabled = false;
	Into->SetNaniteSettings(Nanite);
	Into->bGenerateMeshDistanceField = false;
	Into->SetPositiveBoundsExtension(FVector::ZeroVector);
	Into->SetNegativeBoundsExtension(FVector::ZeroVector);
	Into->Build(true);
	// The same box as before, so a tower is seen and hidden at the same moments.
	const FBox Now = Into->GetBoundingBox(), Was = Mesh->GetBoundingBox();
	Into->SetNegativeBoundsExtension(FVector::Max(Now.Min - Was.Min, FVector::ZeroVector));
	Into->SetPositiveBoundsExtension(FVector::Max(Was.Max - Now.Max, FVector::ZeroVector));
	Into->CalculateExtendedBounds();
	Into->PostEditChange();
	Into->MarkPackageDirty();
	return Tris;
#else
	return 0;
#endif
}
