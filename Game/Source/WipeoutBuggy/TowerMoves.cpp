#include "TowerMoves.h"

void FMoveTrack::Into(FTransform& Pose, float Frame, float Weight) const
{
	const auto Pick = [Frame](int32 Num, int32& A, int32& B, float& Q) { const float F = FMath::Clamp(Frame, 0.f, Num - 1.f); A = FMath::FloorToInt(F); B = FMath::Min(A + 1, Num - 1); Q = F - A; };
	int32 A, B; float Q;
	if (Loc.Num()) { Pick(Loc.Num(), A, B, Q); Pose.SetTranslation(FMath::Lerp(Pose.GetTranslation(), FMath::Lerp(Loc[A], Loc[B], Q), Weight)); }
	if (Rot.Num()) { Pick(Rot.Num(), A, B, Q); Pose.SetRotation(FQuat::Slerp(Pose.GetRotation(), FQuat::Slerp(Rot[A], Rot[B], Q), Weight).GetNormalized()); }
	if (Size.Num()) { Pick(Size.Num(), A, B, Q); Pose.SetScale3D(FMath::Lerp(Pose.GetScale3D(), FMath::Lerp(Size[A], Size[B], Q), Weight)); }
}

const FTowerMoves* FTowerMoves::Of(FName Tower)
{
	static TMap<FName, FTowerMoves> All;
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/tower_moves.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return nullptr;
		const auto Rows = [](const TSharedPtr<FJsonObject>& O, const TCHAR* K, auto&& Each) { const TArray<TSharedPtr<FJsonValue>>* L; if (O->TryGetArrayField(K, L)) for (const TSharedPtr<FJsonValue>& V : *L) Each(V->AsArray()); };
		for (const auto& T : Root->Values)
		{
			const TSharedPtr<FJsonObject> O = T.Value->AsObject();
			FTowerMoves& M = All.Add(FName(*T.Key));
			M.Fps = O->GetNumberField(TEXT("fps"));
			double Ball = 0; if (O->TryGetNumberField(TEXT("ball"), Ball)) M.Ball = Ball;
			Rows(O, TEXT("support"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { M.Support.Add(FVector2f(V[0]->AsNumber(), V[1]->AsNumber())); });
			for (const auto& C : O->GetObjectField(TEXT("moves"))->Values)
			{
				const TSharedPtr<FJsonObject> K = C.Value->AsObject();
				FTowerMove& Move = M.Moves.Add(FName(*C.Key));
				Move.Seconds = K->GetNumberField(TEXT("seconds"));
				K->TryGetBoolField(TEXT("loop"), Move.bLoop); K->TryGetBoolField(TEXT("hold"), Move.bHold);
				const TSharedPtr<FJsonObject>* E;
				if (K->TryGetObjectField(TEXT("events"), E)) for (const auto& X : (*E)->Values) Move.Events.Add(FName(*X.Key), X.Value->AsNumber());
				const TArray<TSharedPtr<FJsonValue>>* Tilt;
				if (K->TryGetArrayField(TEXT("tilt"), Tilt)) for (const TSharedPtr<FJsonValue>& V : *Tilt) Move.Tilt.Add(V->AsNumber());
				for (const int8 Way : { 1, -1 })
					if (K->TryGetObjectField(Way > 0 ? TEXT("show") : TEXT("hide"), E)) for (const auto& X : (*E)->Values)
						for (const TSharedPtr<FJsonValue>& V : X.Value->AsArray()) Move.Show.FindOrAdd(FName(*X.Key)).Add({ (float)V->AsArray()[0]->AsNumber(), V->AsArray()[1]->AsNumber() > 0.5 ? Way : (int8)0 });
				for (const auto& X : K->GetObjectField(TEXT("parts"))->Values)
				{
					const TSharedPtr<FJsonObject> P = X.Value->AsObject();
					FMoveTrack& Track = Move.Parts.Add(FName(*X.Key));
					Rows(P, TEXT("loc"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { Track.Loc.Add(FVector(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber())); });
					Rows(P, TEXT("rot"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { Track.Rot.Add(FQuat(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber(), V[3]->AsNumber()).GetNormalized()); });
					Rows(P, TEXT("size"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { Track.Size.Add(FVector(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber())); });
				}
			}
		}
	}
	return All.Find(Tower);
}
