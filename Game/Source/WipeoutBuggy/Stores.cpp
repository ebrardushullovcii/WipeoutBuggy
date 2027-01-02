#include "Stores.h"
#include "HAL/FileManager.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "SafeFile.h"
#include "Trophies.h"

// ---------------------------------------------------------------- letters in a folder

TMap<FString, FString> FFolderStore::Letters()
{
	TMap<FString, FString> Out;
	const FString Where = LetterFolder();
	if (Where.IsEmpty()) return Out;
	TArray<FString> Names;
	IFileManager::Get().FindFiles(Names, *(Where / TEXT("*.json")), true, false);
	for (const FString& N : Names)
		if (FString Text; FFileHelper::LoadFileToString(Text, *(Where / N))) Out.Add(FPaths::GetBaseFilename(N), MoveTemp(Text));
	return Out;
}

bool FFolderStore::PutLetter(const FString& From, const FString& Text)
{
	const FString Where = LetterFolder();
	if (Where.IsEmpty() || From.IsEmpty() || FSafeFile::bPretendFull) return false;
	// Written beside the folder and moved in whole. The store mustn't send half a letter to another computer.
	const FString New = Where + TEXT(".new"), To = Where / From + TEXT(".json");
	IFileManager& Files = IFileManager::Get();
	FString Back;
	Files.MakeDirectory(*Where, true);
	if (!FFileHelper::SaveStringToFile(Text, *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !FFileHelper::LoadFileToString(Back, *New) || Back != Text || !Files.Move(*To, *New))
	{
		Files.Delete(*New);
		UE_LOG(LogTemp, Warning, TEXT("Cannot write this computer's part of the cloud save"));
		return false;
	}
	return true;
}

// ---------------------------------------------------------------- the pretend one

FString FPretendStore::LetterFolder() const { return !bPlugged ? FString() : Folder.IsEmpty() ? FSafeFile::Folder() / TEXT("Cloud") / TEXT("Pretend") : Folder; }
bool FPretendStore::Has(const FTrophy& T) const { return Given.Contains(T.Name); }
void FPretendStore::Give(const FTrophy& T) { Given.Add(T.Name); ++Gifts; }
void FPretendStore::Progress(const FTrophy& T, double Now, double) { double& Most = Far.FindOrAdd(T.Name); Most = FMath::Max(Most, Now); }

bool FPretendStore::Post(FName Board, int32 Score, bool bLowIsBest, TFunction<void(bool)> Done)
{
	if (!bPlugged) return false;
	int32* Was = Scores.Find(Board);
	if (!Was) Scores.Add(Board, Score);
	else *Was = bLowIsBest ? FMath::Min(*Was, Score) : FMath::Max(*Was, Score);
	if (Done) Done(true);
	return true;
}

bool FPretendStore::Ask(FName Board, bool bLowIsBest, bool bFriends, TFunction<void(bool, const TArray<FStoreRow>&)> Done)
{
	if (!bPlugged) return false;
	// Neighbors around the player's own score, so the page has something to show.
	TArray<FStoreRow> Rows;
	const int32* Mine = Scores.Find(Board);
	const int32 Base = Mine ? *Mine : bLowIsBest ? 120000 : 6;
	const TCHAR* const World[] = { TEXT("Grandpa"), TEXT("The goat"), TEXT("Water tank 7"), TEXT("Norbert"), TEXT("A rubber duck"), TEXT("Kevin's mom") };
	const TCHAR* const Friends[] = { TEXT("Your neighbor"), TEXT("Somebody from school") };
	int32 i = 0;
	const auto Put = [&](const TCHAR* N) { FStoreRow R; R.Who = N; R.Score = FMath::Max(Base + (bLowIsBest ? (i - 2) * 1700 : 2 - i), 1); ++i; Rows.Add(R); };
	if (bFriends) for (const TCHAR* N : Friends) Put(N); else for (const TCHAR* N : World) Put(N);
	if (Mine) { FStoreRow R; R.Who = TEXT("You"); R.Score = *Mine; R.bMe = true; Rows.Add(R); }
	Rows.StableSort([bLowIsBest](const FStoreRow& A, const FStoreRow& B) { return bLowIsBest ? A.Score < B.Score : A.Score > B.Score; });
	for (int32 k = 0; k < Rows.Num(); ++k) Rows[k].Rank = k + 1;
	if (Done) Done(true, Rows);
	return true;
}

// ---------------------------------------------------------------- which one it is

namespace
{
	struct FShelf { TUniquePtr<IGameStore> Real, Toy; IGameStore Nobody; bool bAsked = false, bToy = false; };
	FShelf& Shelf() { static FShelf One; return One; }
}

IGameStore& FStores::Get()
{
	FShelf& S = Shelf();
	if (S.bToy && S.Toy) return *S.Toy;
	// A test never talks to a store, and neither does anything else that runs without a player.
	if (!S.bAsked && !FSafeFile::IsTest())
	{
		S.bAsked = true;
		S.Real = MakeSteamStore();
		if (!S.Real) S.Real = MakeAppleStore();
		if (S.Real) UE_LOG(LogTemp, Display, TEXT("Store: %s"), *S.Real->Name());
	}
	return S.Real ? *S.Real : S.Nobody;
}

void FStores::Pretend(bool bOn)
{
	FShelf& S = Shelf();
	if (bOn && !S.Toy) S.Toy = MakeUnique<FPretendStore>();
	S.bToy = bOn;
}

bool FStores::IsPretend() { return Shelf().bToy; }
void FStores::Close() { FShelf& S = Shelf(); S.Real.Reset(); S.Toy.Reset(); S.bAsked = S.bToy = false; }

int32 FStores::Setting(const TCHAR* Name) { return FCString::Atoi(*Word(Name)); }
FString FStores::Word(const TCHAR* Name) { FString V; if (GConfig) GConfig->GetString(TEXT("Stores"), Name, V, GGameIni); return V; }
