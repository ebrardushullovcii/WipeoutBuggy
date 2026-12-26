// -MoveBoxes=Write: measures how far each model moves out of its box at rest and writes Content/Data/move_boxes.csv, which MoveBoxes.h explains.
// -MoveBoxes:       measures again and compares. Exit code 1 and the names if a model sticks out of its box, or moves and isn't in the table.
//
//   <level> -game -nullrhi -MoveBoxes[=Write]      "MoveBoxes: all 1035 models inside their boxes" and exit code 0. Takes about a minute
//
// Run Write after an import of models or moves. It only needs the imported content and changes nothing but the table. Models that this computer
// doesn't have keep their rows. It works on every point of the finest version, in every frame of every move the model has. The game blends between
// frames in a straight line, so nothing can be outside of all of them.
#include "MoveBoxes.h"

#if WITH_EDITOR
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Async/ParallelFor.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshResources.h"
#include "HAL/FileManager.h"

namespace MoveBoxToolLocal
{
	/** Every row is one frame, and three dots in it are one bone. */
	struct FBones
	{
		int32 Bones = 0, Frames = 0;
		TArray<FVector4f> Dots;
		FVector3f Move(int32 Bone, int32 Frame, const FVector3f& P) const
		{
			const FVector4f* M = &Dots[(Frame * Bones + FMath::Clamp(Bone, 0, Bones - 1)) * 3];
			return FVector3f(M[0].X * P.X + M[0].Y * P.Y + M[0].Z * P.Z + M[0].W, M[1].X * P.X + M[1].Y * P.Y + M[1].Z * P.Z + M[1].W, M[2].X * P.X + M[2].Y * P.Y + M[2].Z * P.Z + M[2].W);
		}
		/** Parts that aren't there in a move are shrunk to nothing, sometimes far below the ground. */
		bool Gone(int32 Bone, int32 Frame) const
		{
			if (Frame < 0 || Frame >= Frames) return true;
			const FVector4f* M = &Dots[(Frame * Bones + FMath::Clamp(Bone, 0, Bones - 1)) * 3];
			return FMath::Abs(FVector3f::DotProduct(FVector3f(M[0]), FVector3f::CrossProduct(FVector3f(M[1]), FVector3f(M[2])))) < 1e-6f;
		}
	};

	struct FPoint { FVector3f P; int32 Bone[3]; float Weight[3]; };

	struct FMeasured { FBox Rest = FBox(ForceInit), Moving = FBox(ForceInit); double Out = 0; int32 Frame = 0; FString Move; };

	struct FMove { FString Name; int32 Start = 0, Count = 0; };

	static TMap<FName, TArray<FMove>> Moves;
	static TMap<const UTexture2D*, TSharedPtr<FBones>> Loaded;

	static TArray<FMove> ReadMoves(const TSharedPtr<FJsonObject>& Clips)
	{
		TArray<FMove> Out;
		for (const auto& Pair : Clips->Values)
		{
			FMove M; M.Name = FString(*Pair.Key);
			const TArray<TSharedPtr<FJsonValue>>* Numbers = nullptr;
			const TSharedPtr<FJsonObject>* Object = nullptr;
			if (Pair.Value->TryGetArray(Numbers) && Numbers->Num() >= 2) { M.Start = int32((*Numbers)[0]->AsNumber()); M.Count = int32((*Numbers)[1]->AsNumber()); }
			else if (Pair.Value->TryGetObject(Object)) { (*Object)->TryGetNumberField(TEXT("start"), M.Start); (*Object)->TryGetNumberField(TEXT("count"), M.Count); }
			if (M.Count > 0) Out.Add(M);
		}
		return Out;
	}

	/** Whatever has a "mesh" gets the "clips" next to it, or the ones of what it's part of. So a new list needs nothing here. */
	static void Walk(const FString& Key, const TSharedPtr<FJsonValue>& Value, TArray<FMove> Around)
	{
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		const TSharedPtr<FJsonObject>* Object = nullptr;
		if (Value->TryGetArray(List)) { for (const TSharedPtr<FJsonValue>& One : *List) Walk(Key, One, Around); return; }
		if (!Value->TryGetObject(Object)) return;
		const TSharedPtr<FJsonObject>* Clips = nullptr;
		if ((*Object)->TryGetObjectField(TEXT("clips"), Clips)) Around = ReadMoves(*Clips);
		// Enemies: Kip_0 to Kip_3 are one surfer in four versions.
		const TArray<TSharedPtr<FJsonValue>>* Looks = nullptr;
		if (Clips && (*Object)->TryGetArrayField(TEXT("looks"), Looks))
			for (const TSharedPtr<FJsonValue>& One : *Looks)
			{
				const TSharedPtr<FJsonObject>* Look = nullptr;
				FString Name; int32 Versions = 0;
				if (One->TryGetObject(Look) && (*Look)->TryGetStringField(TEXT("name"), Name) && (*Look)->TryGetNumberField(TEXT("lods"), Versions))
					for (int32 L = 0; L < Versions; ++L) Moves.FindOrAdd(FName(*FString::Printf(TEXT("%s_%d"), *Name, L))).Append(Around);
			}
		FString Mesh;
		int32 Levels = 0;
		if ((*Object)->TryGetStringField(TEXT("mesh"), Mesh)) { if (Around.Num()) Moves.FindOrAdd(FMoveBoxes::ModelKey(Mesh, FName(*FPaths::GetExtension(Mesh)))).Append(Around); }
		else if ((*Object)->TryGetNumberField(TEXT("levels"), Levels)) for (int32 L = 0; L < Levels; ++L) Moves.FindOrAdd(FName(*FString::Printf(TEXT("Wild_%s_%d"), *Key, L))).Append(Around);
		for (const auto& Pair : (*Object)->Values) if (FString(*Pair.Key) != TEXT("clips")) Walk(FString(*Pair.Key), Pair.Value, Around);
	}

	static void ReadAllMoves()
	{
		TArray<FString> Files;
		const FString Folder = FPaths::ProjectContentDir() / TEXT("Data");
		IFileManager::Get().FindFiles(Files, *(Folder / TEXT("*.json")), true, false);
		for (const FString& File : Files)
		{
			FString Text; TSharedPtr<FJsonValue> Root;
			if (FFileHelper::LoadFileToString(Text, *(Folder / File)) && Text.Contains(TEXT("\"clips\"")) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root) Walk(FString(), Root, {});
		}
	}

	static TSharedPtr<FBones> BonesOf(const UStaticMesh* Mesh, bool& bMoves)
	{
		bMoves = false;
		for (const FStaticMaterial& Slot : Mesh->GetStaticMaterials())
		{
			const UMaterialInterface* Paint = Slot.MaterialInterface;
			const UMaterial* Base = Paint ? Paint->GetMaterial() : nullptr;
			if (!Base || !Base->HasVertexPositionOffsetConnected()) continue;
			bMoves = true;
			// The engine's own list of textures is empty without a graphics card. Each kind of enemy has its own bones, so the paint's value goes first.
			TArray<const UObject*> Used;
			if (UTexture* Own = nullptr; Paint->GetTextureParameterValue(FName("Bones"), Own)) Used.Add(Own);
			for (const TObjectPtr<UObject>& One : Base->GetReferencedTextures()) Used.Add(One);
			for (const UObject* T : Used)
			{
				UTexture2D* Tex = const_cast<UTexture2D*>(Cast<UTexture2D>(T));
				if (!Tex || !Tex->Source.IsValid() || Tex->Source.GetSizeX() % 3 != 0) continue;
				const ETextureSourceFormat Format = Tex->Source.GetFormat();
				if (Format != TSF_RGBA16F && Format != TSF_RGBA32F) continue;
				if (const TSharedPtr<FBones>* Had = Loaded.Find(Tex)) return *Had;
				const TSharedPtr<FBones> B = MakeShared<FBones>();
				TArray64<uint8> Raw;
				if (!Tex->Source.GetMipData(Raw, 0)) continue;
				B->Bones = Tex->Source.GetSizeX() / 3; B->Frames = Tex->Source.GetSizeY();
				B->Dots.SetNumUninitialized(B->Bones * 3 * B->Frames);
				if (Format == TSF_RGBA32F) FMemory::Memcpy(B->Dots.GetData(), Raw.GetData(), B->Dots.Num() * sizeof(FVector4f));
				else
				{
					const FFloat16Color* From = reinterpret_cast<const FFloat16Color*>(Raw.GetData());
					for (int32 i = 0; i < B->Dots.Num(); ++i) B->Dots[i] = FVector4f(From[i].R.GetFloat(), From[i].G.GetFloat(), From[i].B.GetFloat(), From[i].A.GetFloat());
				}
				return Loaded.Add(Tex, B);
			}
		}
		return nullptr;
	}

	/** The bones are in the second to fourth layer of UVs, or one later when the second is used for paint. The weights add up to one only in the right place. */
	static bool ReadPoints(const UStaticMesh* Mesh, TArray<FPoint>& Out)
	{
		const FStaticMeshRenderData* Data = Mesh->GetRenderData();
		if (!Data || Data->LODResources.IsEmpty()) return false;
		const FStaticMeshVertexBuffers& From = Data->LODResources[0].VertexBuffers;
		const FStaticMeshVertexBuffer& Uv = From.StaticMeshVertexBuffer;
		const int32 Num = From.PositionVertexBuffer.GetNumVertices();
		for (int32 First = 1; First + 2 < int32(Uv.GetNumTexCoords()); ++First)
		{
			Out.Reset(Num);
			TSet<uint32> Had;
			int32 Good = 0;
			for (int32 i = 0; i < Num; ++i)
			{
				const FVector2f Ab = Uv.GetVertexUV(i, First), W = Uv.GetVertexUV(i, First + 1), C = Uv.GetVertexUV(i, First + 2);
				FPoint P{ From.PositionVertexBuffer.VertexPosition(i) * .01f, { FMath::RoundToInt32(Ab.X), FMath::RoundToInt32(Ab.Y), FMath::RoundToInt32(C.X) }, { W.X, W.Y > .01f ? W.Y : 0.f, C.Y > .01f ? C.Y : 0.f } };
				Good += FMath::Abs(W.X + W.Y + C.Y - 1.f) < .03f && FMath::Abs(Ab.X - P.Bone[0]) < .02f;
				bool bHad = false;
				Had.Add(FCrc::MemCrc32(&P, sizeof(P)), &bHad);
				if (!bHad) Out.Add(P);
			}
			if (Num > 0 && Good >= Num * .98) return true;
		}
		return false;
	}

	static void Measure(const TArray<FPoint>& Points, const FBones& B, const TArray<FMove>& Which, FMeasured& Out)
	{
		TArray<TTuple<int32, int32>> Frames;
		for (int32 m = 0; m < Which.Num(); ++m)
			for (int32 f = 0; f < Which[m].Count; ++f) if (Which[m].Start + f < B.Frames) Frames.Add({ m, Which[m].Start + f });
		TArray<FBox3f> Boxes;
		Boxes.Init(FBox3f(ForceInit), Frames.Num());
		ParallelFor(Frames.Num(), [&](int32 i)
		{
			const int32 F = Frames[i].Get<1>();
			for (const FPoint& P : Points)
			{
				// Also counted right before it appears and right after it goes, since the game blends into those frames.
				if (B.Gone(P.Bone[0], F) && B.Gone(P.Bone[0], F - 1) && B.Gone(P.Bone[0], F + 1)) continue;
				FVector3f At = FVector3f::ZeroVector;
				for (int32 k = 0; k < 3; ++k) if (P.Weight[k] > 0.f) At += B.Move(P.Bone[k], F, P.P) * P.Weight[k];
				Boxes[i] += At * 100.f;
			}
		});
		for (int32 i = 0; i < Boxes.Num(); ++i)
		{
			if (!Boxes[i].IsValid) continue;
			const FBox Now(Boxes[i]);
			Out.Moving += Now;
			const double Far = FMath::Max((Out.Rest.Min - Now.Min).GetMax(), (Now.Max - Out.Rest.Max).GetMax());
			if (Far > Out.Out) { Out.Out = Far; Out.Frame = Frames[i].Get<1>(); Out.Move = Which[Frames[i].Get<0>()].Name; }
		}
	}

	static int32 Run(bool bWrite)
	{
		const double Began = FPlatformTime::Seconds();
		ReadAllMoves();
		IAssetRegistry& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get();
		Registry.ScanPathsSynchronous({ TEXT("/Game/Art") });
		FARFilter Filter;
		Filter.bRecursivePaths = true;
		Filter.PackagePaths.Add("/Game/Art");
		Filter.ClassPaths.Add(UStaticMesh::StaticClass()->GetClassPathName());
		TArray<FAssetData> Found;
		Registry.GetAssets(Filter, Found);
		// Cars, maps, plants and tower skins don't go through the pools.
		Found.RemoveAll([](const FAssetData& A)
		{
			const FString Path = A.PackagePath.ToString();
			for (const TCHAR* Not : { TEXT("/Car"), TEXT("/Map"), TEXT("/Plants"), TEXT("/TowerSkins"), TEXT("/Birds"), TEXT("/Race"), TEXT("/Water") }) if (Path.StartsWith(FString(TEXT("/Game/Art")) + Not)) return true;
			return false;
		});
		Found.Sort([](const FAssetData& A, const FAssetData& B) { return A.AssetName.LexicalLess(B.AssetName); });

		TMap<FName, FMeasured> All;
		TArray<FString> Bad, Unclear;
		for (const FAssetData& A : Found)
		{
			const UStaticMesh* Mesh = Cast<UStaticMesh>(A.GetAsset());
			if (!Mesh) continue;
			bool bMoves = false;
			const TSharedPtr<FBones> Bones = BonesOf(Mesh, bMoves);
			if (!bMoves) continue;
			TArray<FPoint> Points;
			if (!Bones || !ReadPoints(Mesh, Points)) { Unclear.Add(Mesh->GetName()); continue; }
			FMeasured M;
			M.Rest = Mesh->GetBoundingBox();
			const FName Model = FMoveBoxes::ModelKey(Mesh->GetPathName(), Mesh->GetFName());
			const TArray<FMove>* Its = Moves.Find(Model);
			// Enemies have a picture of bones for each kind, so all of it is theirs.
			Measure(Points, *Bones, Its ? *Its : TArray<FMove>{ { TEXT("all"), 0, Bones->Frames } }, M);
			if (!M.Moving.IsValid) { Unclear.Add(Mesh->GetName()); continue; }
			// Nothing in here is larger than the model, but its lighter versions and the card's own counting may be off by a little.
			M.Moving += M.Rest;
			All.Add(Model, M);
		}

		TMap<FName, FMoveBoxes::FRow>& Rows = FMoveBoxes::Rows();
		if (bWrite)
		{
			for (const TPair<FName, FMeasured>& P : All) Rows.Add(P.Key, { P.Value.Rest, P.Value.Moving.ExpandBy(5. + P.Value.Moving.GetSize().GetMax() * .01) });
			Rows.KeySort([](FName A, FName B) { return A.LexicalLess(B); });
			FString Text = TEXT("Model,RestMinX,RestMinY,RestMinZ,RestMaxX,RestMaxY,RestMaxZ,MinX,MinY,MinZ,MaxX,MaxY,MaxZ\n");
			for (const TPair<FName, FMoveBoxes::FRow>& P : Rows)
			{
				Text += P.Key.ToString();
				for (const FVector& V : { P.Value.Rest.Min, P.Value.Rest.Max }) Text += FString::Printf(TEXT(",%.1f,%.1f,%.1f"), V.X, V.Y, V.Z);
				for (const FVector& V : { P.Value.Moving.Min, P.Value.Moving.Max }) Text += FString::Printf(TEXT(",%.0f,%.0f,%.0f"), V.X, V.Y, V.Z);
				Text += TEXT("\n");
			}
			if (!FFileHelper::SaveStringToFile(Text, *FMoveBoxes::File(), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) Bad.Add(TEXT("the table can't be written"));
			// How far each goes, furthest first, for whoever looks at pictures.
			TArray<TPair<FName, FMeasured>> Far = All.Array();
			Far.Sort([](const TPair<FName, FMeasured>& A, const TPair<FName, FMeasured>& B) { return A.Value.Out > B.Value.Out; });
			FString List = TEXT("Model,OutCm,Move,Frame,RestSizeCm\n");
			for (const TPair<FName, FMeasured>& P : Far) List += FString::Printf(TEXT("%s,%.0f,%s,%d,%.0f\n"), *P.Key.ToString(), P.Value.Out, *P.Value.Move, P.Value.Frame, P.Value.Rest.GetSize().GetMax());
			FFileHelper::SaveStringToFile(List, *(FPaths::ProjectSavedDir() / TEXT("MoveBoxes/how-far.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		for (const TPair<FName, FMeasured>& P : All)
		{
			const FMoveBoxes::FRow* Row = Rows.Find(P.Key);
			if (!Row) { Bad.Add(FString::Printf(TEXT("%s moves up to %.1f m out of its box and isn't in the table"), *P.Key.ToString(), P.Value.Out / 100)); continue; }
			if (!P.Value.Rest.Min.Equals(Row->Rest.Min, 1.) || !P.Value.Rest.Max.Equals(Row->Rest.Max, 1.)) { Bad.Add(P.Key.ToString() + TEXT(" is another model than when it was measured")); continue; }
			const FBox Box = Row->Moving.ExpandBy(1.);
			if (!Box.IsInsideOrOn(P.Value.Moving.Min) || !Box.IsInsideOrOn(P.Value.Moving.Max))
				Bad.Add(FString::Printf(TEXT("%s sticks out of its box by %.1f m"), *P.Key.ToString(), FMath::Max((Row->Moving.Min - P.Value.Moving.Min).GetMax(), (P.Value.Moving.Max - Row->Moving.Max).GetMax()) / 100));
		}
		if (All.IsEmpty()) Bad.Add(TEXT("no moving models found at all"));
		for (const FString& Name : Unclear) UE_LOG(LogTemp, Display, TEXT("MoveBoxes: %s moves in a way that can't be measured, so it's always drawn"), *Name);
		for (const FString& What : Bad) UE_LOG(LogTemp, Error, TEXT("MoveBoxes: %s"), *What);
		if (Bad.IsEmpty())
		{
			UE_LOG(LogTemp, Display, TEXT("MoveBoxes: all %d models inside their boxes, %d always drawn, %.0f s"), All.Num(), Unclear.Num(), FPlatformTime::Seconds() - Began);
			return 0;
		}
		UE_LOG(LogTemp, Error, TEXT("MoveBoxes: %d problems in %d models. -MoveBoxes=Write measures them again"), Bad.Num(), All.Num());
		return 1;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		FString How;
		const bool bWrite = FParse::Value(FCommandLine::Get(), TEXT("MoveBoxes="), How);
		if (!bWrite && !FParse::Param(FCommandLine::Get(), TEXT("MoveBoxes"))) return;
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([bWrite](float)
		{
			const int32 Code = Run(bWrite);
			FPlatformMisc::RequestExitWithStatus(false, uint8(Code));
			return false;
		}), .1f);
	});
}
#endif
