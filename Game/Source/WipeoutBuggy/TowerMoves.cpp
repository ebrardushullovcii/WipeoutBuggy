#include "TowerMoves.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

void FMoveTrack::Into(FTransform& Pose, float Frame, float Weight) const
{
	const auto Pick = [Frame](int32 Num, int32& A, int32& B, float& Q) { const float F = FMath::Clamp(Frame, 0.f, Num - 1.f); A = FMath::FloorToInt(F); B = FMath::Min(A + 1, Num - 1); Q = F - A; };
	const bool bFull = Weight >= 0.999f;
	int32 A, B; float Q;
	if (const int32 N = Loc.Num())
	{
		const FVector Val = N == 1 ? Loc[0] : (Pick(N, A, B, Q), FMath::Lerp(Loc[A], Loc[B], Q));
		Pose.SetTranslation(bFull ? Val : FMath::Lerp(Pose.GetTranslation(), Val, Weight));
	}
	if (const int32 N = Rot.Num())
	{
		const FQuat Val = N == 1 ? Rot[0] : (Pick(N, A, B, Q), FQuat::FastLerp(Rot[A], Rot[B], Q).GetNormalized());
		Pose.SetRotation(bFull ? Val : FQuat::FastLerp(Pose.GetRotation(), Val, Weight).GetNormalized());
	}
	if (const int32 N = Size.Num())
	{
		const FVector Val = N == 1 ? Size[0] : (Pick(N, A, B, Q), FMath::Lerp(Size[A], Size[B], Q));
		Pose.SetScale3D(bFull ? Val : FMath::Lerp(Pose.GetScale3D(), Val, Weight));
	}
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
		const auto Rows = [](const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key, auto&& Each) { const TArray<TSharedPtr<FJsonValue>>* List; if (Obj->TryGetArrayField(Key, List)) for (const TSharedPtr<FJsonValue>& Item : *List) Each(Item->AsArray()); };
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
				const TSharedPtr<FJsonObject>* BagObj = nullptr;
				if (K->TryGetObjectField(TEXT("bag"), BagObj) && BagObj && BagObj->IsValid())
				{
					FString OnPart;
					if ((*BagObj)->TryGetStringField(TEXT("on"), OnPart)) Move.Bag.On = FName(*OnPart);
					double NumVal = 0;
					if ((*BagObj)->TryGetNumberField(TEXT("starts"), NumVal)) Move.Bag.Starts = (float)NumVal;
					if ((*BagObj)->TryGetNumberField(TEXT("let_go"), NumVal)) Move.Bag.LetGo = (float)NumVal;
					const TSharedPtr<FJsonObject>* TracksObj = nullptr;
					if ((*BagObj)->TryGetObjectField(TEXT("tracks"), TracksObj) && TracksObj && TracksObj->IsValid())
						for (const auto& TrackPair : (*TracksObj)->Values)
						{
							const TSharedPtr<FJsonObject> BagPart = TrackPair.Value->AsObject();
							FMoveTrack& BagTrack = Move.Bag.Tracks.Add(FName(*TrackPair.Key));
							Rows(BagPart, TEXT("loc"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { BagTrack.Loc.Add(FVector(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber())); });
							Rows(BagPart, TEXT("rot"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { BagTrack.Rot.Add(FQuat(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber(), V[3]->AsNumber()).GetNormalized()); });
							Rows(BagPart, TEXT("size"), [&](const TArray<TSharedPtr<FJsonValue>>& V) { BagTrack.Size.Add(FVector(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber())); });
						}
					const TSharedPtr<FJsonObject>* FlightObj = nullptr;
					if ((*BagObj)->TryGetObjectField(TEXT("flight"), FlightObj) && FlightObj && FlightObj->IsValid())
						for (const auto& FlightPair : (*FlightObj)->Values)
						{
							const TSharedPtr<FJsonObject> FlObj = FlightPair.Value->AsObject();
							FBagFlight& Fl = Move.Bag.Flight.Add(FName(*FlightPair.Key));
							const TArray<TSharedPtr<FJsonValue>>* RootArr = nullptr;
							if (FlObj->TryGetArrayField(TEXT("root"), RootArr) && RootArr && RootArr->Num() >= 3)
								Fl.Root = FVector((*RootArr)[0]->AsNumber(), (*RootArr)[1]->AsNumber(), (*RootArr)[2]->AsNumber());
							if (FlObj->TryGetNumberField(TEXT("fly_frame"), NumVal)) Fl.FlyFrame = FMath::RoundToInt(NumVal);
						}
				}
			}
		}
	}
	return All.Find(Tower);
}
