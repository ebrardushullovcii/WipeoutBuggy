#include "KeptJson.h"
#include "Async/Async.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr double Stays = 5.;

	struct FKept
	{
		TFuture<TSharedPtr<FJsonObject>> Root;
		FDateTime Written;
		double Asked = 0.; // 0 as long as nobody has
	};
	TMap<FString, FKept> Lists; // only for the game's own thread
	FTSTicker::FDelegateHandle Sweeper;

	FString Place(const FString& File) { return FPaths::ProjectContentDir() / TEXT("Data") / File; }

	TSharedPtr<FJsonObject> Parse(const FString& Path)
	{
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *Path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root)) return nullptr;
		return Root;
	}

	void Sweep()
	{
		if (Sweeper.IsValid()) return;
		Sweeper = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
		{
			const double Now = FPlatformTime::Seconds();
			bool bMore = false;
			for (auto It = Lists.CreateIterator(); It; ++It)
			{
				if (It->Value.Asked <= 0.) continue;
				if (Now - It->Value.Asked < Stays) { bMore = true; continue; }
				// Thousands of small pieces go back, so that happens on the side too.
				Async(EAsyncExecution::ThreadPool, [Old = It->Value.Root.Consume()]() mutable { Old.Reset(); });
				It.RemoveCurrent();
			}
			if (!bMore) Sweeper.Reset();
			return bMore;
		}), 1.f);
	}
}

TSharedPtr<FJsonObject> FKeptJson::Read(const FString& File)
{
	const FString Path = Place(File);
	if (!IsInGameThread()) return Parse(Path);
	FKept* K = Lists.Find(File);
	// A list that was built anew while the game runs counts right away.
	const FDateTime Written = IFileManager::Get().GetTimeStamp(*Path);
	if (!K || K->Written != Written)
	{
		K = &Lists.Add(File);
		K->Root = MakeFulfilledPromise<TSharedPtr<FJsonObject>>(Parse(Path)).GetFuture();
		K->Written = Written;
	}
	K->Asked = FPlatformTime::Seconds();
	Sweep();
	return K->Root.Get();
}

void FKeptJson::Ahead(TConstArrayView<const TCHAR*> Files)
{
	check(IsInGameThread());
	for (const TCHAR* File : Files)
	{
		const FString Path = Place(File);
		FKept& K = Lists.FindOrAdd(File);
		K.Asked = 0.;
		if (K.Root.IsValid()) continue;
		K.Written = IFileManager::Get().GetTimeStamp(*Path);
		K.Root = Async(EAsyncExecution::ThreadPool, [Path] { return Parse(Path); });
	}
}
