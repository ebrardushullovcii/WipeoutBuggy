#include "NameSpelling.h"

namespace
{
	FCriticalSection NoteLock;
	TMap<FName, FString>& Notes() { static TMap<FName, FString> All; return All; }
}

FName FSpelled::Note(const FString& Text)
{
	const FName Name(*Text);
	if (Name.IsNone() || Text.IsEmpty()) return Name;
	FScopeLock Lock(&NoteLock);
	if (!Notes().Contains(Name)) Notes().Add(Name, Text);
	return Name;
}

FString FSpelled::Of(FName Name)
{
	{
		FScopeLock Lock(&NoteLock);
		if (const FString* Text = Notes().Find(Name)) return *Text;
	}
	return Name.ToString();
}

bool FSpelled::IsNoted(const FString& Text)
{
	const FName Name(*Text, FNAME_Find);
	if (Name.IsNone()) return false;
	FScopeLock Lock(&NoteLock);
	const FString* Noted = Notes().Find(Name);
	return Noted && Noted->Equals(Text, ESearchCase::CaseSensitive);
}

FString FSpelled::ShownAs(const FString& Text)
{
	const FName Name(*Text, FNAME_Find);
	if (Name.IsNone()) return FString();
#if !defined(WB_HARNESS) && WITH_CASE_PRESERVING_NAME
	// The editor's game keeps every spelling. The one that was written first is the one a packaged game shows.
	const FNameEntry* First = FName::GetEntry(Name.GetComparisonIndex());
	const FString Said = First ? First->GetPlainNameString() : FString(), Mine = Name.GetPlainNameString();
	return Said.IsEmpty() || Said.Equals(Mine, ESearchCase::CaseSensitive) ? FString() : Said + Name.ToString().RightChop(Mine.Len());
#else
	const FString Shown = Name.ToString();
	return Shown.Equals(Text, ESearchCase::CaseSensitive) ? FString() : Shown;
#endif
}

TArray<FString> FSpelled::Wrong()
{
	TArray<FString> Texts;
	{
		FScopeLock Lock(&NoteLock);
		Notes().GenerateValueArray(Texts);
	}
	Texts.Sort();
	TArray<FString> Out;
	for (const FString& Text : Texts) if (const FString Shown = ShownAs(Text); !Shown.IsEmpty()) Out.Add(Text + TEXT(" shows as ") + Shown);
	return Out;
}

int32 FSpelled::Report()
{
	const TArray<FString> All = Wrong();
	for (const FString& One : All) UE_LOG(LogTemp, Warning, TEXT("NAME: %s, because code or Unreal wrote it that way first. Show it with FSpelled::Of()."), *One);
	return All.Num();
}
