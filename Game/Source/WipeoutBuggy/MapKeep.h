#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"

/**
 * What a map's trick writes into the round's save and gets back from it: one list for both ways, so the two can't drift apart.
 * A map names each of its things once, in FMapTrick::Keep(). A save without that name leaves the thing as it is,
 * so a save from before the map kept it still loads. What is read is held within borders, because a moment can come from anybody.
 *
 * Somebody in the crowd has another number after a moment is loaded, so their numbers go through Who(). This also covers the surfers still fighting between nonstop waves.
 */
struct FMapKeep
{
	/** InWho while writing: somebody's number to their place in the moment's list. While reading: that place to their new number. */
	FMapKeep(const TSharedRef<FJsonObject>& InTo, bool bInReads, const TMap<int32, int32>* InWho = nullptr) : To(InTo), bReads(bInReads), Whom(InWho) {}
	/** Reading a save. Otherwise it is being written. */
	bool Reads() const { return bReads; }
	/** The save has this name. Always while writing. */
	bool Has(const TCHAR* Name) const { return !bReads || To->HasField(Name); }

	void operator()(const TCHAR* Name, bool& V);
	void operator()(const TCHAR* Name, int32& V, int32 Least = -1000000, int32 Most = 1000000);
	void operator()(const TCHAR* Name, float& V, float Least = -1e7f, float Most = 1e7f);
	void operator()(const TCHAR* Name, double& V, double Least = -1e9, double Most = 1e9);
	void operator()(const TCHAR* Name, FName& V);
	/** For names resolved before a detached snapshot leaves the game thread. */
	void PutText(const TCHAR* Name, const FString& Text) { To->SetStringField(Name, Text); }
	void operator()(const TCHAR* Name, FVector2f& V);
	void operator()(const TCHAR* Name, FVector& V);
	void operator()(const TCHAR* Name, FQuat& V);
	void operator()(const TCHAR* Name, TArray<int32>& V, int32 Most = 4096);
	void operator()(const TCHAR* Name, TArray<FVector2f>& V, int32 Most = 4096);
	void operator()(const TCHAR* Name, TArray<FVector>& V, int32 Most = 4096);
	void operator()(const TCHAR* Name, TSet<int32>& V, int32 Most = 4096);
	/** A number with a place or a time for each. */
	void operator()(const TCHAR* Name, TMap<int32, FVector>& V, int32 Most = 4096);
	void operator()(const TCHAR* Name, TMap<int32, double>& V, int32 Most = 4096);

	/** Somebody's number in the crowd (FSurfer::Id). Whoever isn't there any more is left out, and one alone becomes INDEX_NONE. */
	void Who(const TCHAR* Name, int32& Id);
	void Who(const TCHAR* Name, TArray<int32>& Ids, int32 Most = 4096);
	void Who(const TCHAR* Name, TSet<int32>& Ids, int32 Most = 4096);
	void Who(const TCHAR* Name, TMap<int32, FVector>& V, int32 Most = 4096);
	void Who(const TCHAR* Name, TMap<int32, double>& V, int32 Most = 4096);

	/** A list of things that have several parts. Each gets a keeper for one thing's own parts. Reading empties the list first and makes every thing anew. */
	template <class T, class F> void List(const TCHAR* Name, TArray<T>& V, F&& Each, int32 Most = 4096)
	{
		if (bReads)
		{
			const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
			if (!To->TryGetArrayField(Name, Rows)) return;
			V.Reset();
			for (const TSharedPtr<FJsonValue>& Row : *Rows)
			{
				const TSharedPtr<FJsonObject>* One = nullptr;
				if (V.Num() >= Most || !Row.IsValid() || !Row->TryGetObject(One)) continue;
				FMapKeep K(One->ToSharedRef(), true, Whom);
				Each(K, V.AddDefaulted_GetRef());
			}
			return;
		}
		TArray<TSharedPtr<FJsonValue>> Rows;
		for (T& Thing : V)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			FMapKeep K(One, false, Whom);
			Each(K, Thing);
			Rows.Add(MakeShared<FJsonValueObject>(One));
		}
		To->SetArrayField(Name, Rows);
	}

private:
	/** Numbers side by side under one name: a place, a turn, or a whole list of them. */
	void Row(const TCHAR* Name, TArray<double>& Numbers, int32 Most);
	/** Somebody's number as the save has it, or the other way round. False for whoever isn't known. */
	bool Other(int32& Id) const { const int32* Is = Whom ? Whom->Find(Id) : nullptr; if (Is) Id = *Is; return Is != nullptr; }
	TSharedRef<FJsonObject> To;
	bool bReads = false;
	const TMap<int32, int32>* Whom = nullptr;
};
