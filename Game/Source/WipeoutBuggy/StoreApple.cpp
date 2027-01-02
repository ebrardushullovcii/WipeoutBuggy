// The App Store: Game Center for achievements and leaderboards, and iCloud's key-value store for the letters of CloudSaves.h. Straight on Apple's own frameworks.
// Only for iPhone and iPad. What has to be switched on for it in Xcode and App Store Connect is in stores/apple/README.md.
// Without the entitlement or an account everything here stays quiet, and the game goes on without it.
#include "Stores.h"

#if PLATFORM_IOS

#include "Async/Async.h"
#include "CloudSaves.h"
#include "IOS/IOSAppDelegate.h"
#include "Trophies.h"
#import <GameKit/GameKit.h>

// Unreal compiles without ARC: whatever is kept beyond a call is retained by hand, and blocks copy what they use.
namespace
{
	/** The same names as in stores/apple. They never change once the game is out. */
	NSString* IdOf(const FString& Name) { return [NSString stringWithUTF8String:TCHAR_TO_UTF8(*Name)]; }
	FString Said(NSString* S) { return S ? FString(UTF8_TO_TCHAR([S UTF8String])) : FString(); }
	const TCHAR* const LetterKey = TEXT("save-");
}

class FAppleStore final : public IGameStore
{
public:
	/** Answers come later and on other threads. Whoever gets one looks here first whether anybody still waits for it. */
	struct FLife { FAppleStore* Store = nullptr; };

	FAppleStore() : Life(MakeShared<FLife>())
	{
		Life->Store = this;
		const TSharedRef<FLife> L = Life;
		[GKLocalPlayer localPlayer].authenticateHandler = ^(UIViewController* Sheet, NSError* Error)
		{
			if (Sheet)
			{
				// Apple's own sign-in. It comes once, and whoever closes it is asked again in the settings of the phone only.
				dispatch_async(dispatch_get_main_queue(), ^{ [[IOSAppDelegate GetDelegate].IOSController presentViewController:Sheet animated:YES completion:nil]; });
				return;
			}
			const bool bIn = [GKLocalPlayer localPlayer].isAuthenticated;
			const FString Who = bIn ? Said([GKLocalPlayer localPlayer].gamePlayerID) : FString();
			AsyncTask(ENamedThreads::GameThread, [L, Who] { if (L->Store) L->Store->SignedIn(Who); });
		};
		Cloud = [NSUbiquitousKeyValueStore defaultStore];
		Watcher = [[[NSNotificationCenter defaultCenter] addObserverForName:NSUbiquitousKeyValueStoreDidChangeExternallyNotification object:Cloud queue:[NSOperationQueue mainQueue] usingBlock:^(NSNotification* Note)
		{
			const NSInteger Why = [[[Note userInfo] objectForKey:NSUbiquitousKeyValueStoreChangeReasonKey] integerValue];
			const bool bFull = Why == NSUbiquitousKeyValueStoreQuotaViolationChange, bOther = Why == NSUbiquitousKeyValueStoreAccountChange;
			// Somebody else's iCloud: their saves and this one don't belong together, so nothing goes either way until the game starts again.
			AsyncTask(ENamedThreads::GameThread, [L, bFull, bOther] { if (L->Store) { if (bOther) L->Store->bCloud = false; else if (bFull) UE_LOG(LogTemp, Warning, TEXT("iCloud has no more room for this game")); else ++L->Store->Came; } });
		}] retain];
		bCloud = [Cloud synchronize]; // false when the game has no right to it, and then it's as if there were none
	}
	virtual ~FAppleStore() override
	{
		Life->Store = nullptr;
		[[NSNotificationCenter defaultCenter] removeObserver:Watcher];
		[Watcher release];
		[Waiting release];
	}

	virtual FString Name() const override { return TEXT("Game Center"); }
	virtual bool IsReady() const override { return bKnown && !Id.IsEmpty(); }
	virtual FString Player() const override { return Id; }

	virtual bool Has(const FTrophy& T) const override { return Done.Contains(T.Name); }
	virtual void Give(const FTrophy& T) override { Report(T.Name, 100.); Done.Add(T.Name); }
	virtual void Progress(const FTrophy& T, double Now, double Need) override { if (Need > 0.) Report(T.Name, FMath::Clamp(Now / Need * 100., 0., 99.)); }
	/** Without the internet at the start nobody knew what was done already. So it asks again later. */
	virtual void Tick(float Dt) override { if (!bKnown && !Id.IsEmpty() && (AskIn -= Dt) <= 0.f) SignedIn(FString(Id)); }
	virtual void Flush() override
	{
		if (!Waiting || ![Waiting count]) return;
		NSArray* All = [Waiting autorelease];
		Waiting = nil;
		const TSharedRef<FLife> L = Life;
		[GKAchievement reportAchievements:All withCompletionHandler:^(NSError* Error)
		{
			// Apple keeps what it couldn't send and tries again by itself. Anything else, such as a name it doesn't know, is asked about again later.
			if (Error) { const FString Why = Said([Error localizedDescription]); AsyncTask(ENamedThreads::GameThread, [L, Why] { UE_LOG(LogTemp, Warning, TEXT("Game Center: %s"), *Why); }); }
		}];
	}
	virtual void Forget() override { Done.Reset(); [GKAchievement resetAchievementsWithCompletionHandler:nil]; }

	virtual bool Post(FName Board, int32 Score, bool, TFunction<void(bool)> Then) override
	{
		if (!IsReady()) return false;
		// Which one is better is set in App Store Connect. Times there count in hundredths.
		const FBoard* B = FTrophies::Board(Board);
		const NSInteger Value = B && B->bTime ? FMath::DivideAndRoundUp(Score, 10) : Score;
		const TSharedRef<TFunction<void(bool)>> Say = MakeShared<TFunction<void(bool)>>(MoveTemp(Then));
		[GKLeaderboard submitScore:Value context:0 player:[GKLocalPlayer localPlayer] leaderboardIDs:@[IdOf(Board.ToString())] completionHandler:^(NSError* Error)
		{
			const bool bGood = Error == nil;
			AsyncTask(ENamedThreads::GameThread, [Say, bGood] { if (*Say) (*Say)(bGood); });
		}];
		return true;
	}
	virtual bool Ask(FName Board, bool, bool bFriends, TFunction<void(bool, const TArray<FStoreRow>&)> Then) override
	{
		if (!IsReady()) return false;
		const FBoard* B = FTrophies::Board(Board);
		const int32 Times = B && B->bTime ? 10 : 1;
		const TSharedRef<TFunction<void(bool, const TArray<FStoreRow>&)>> Say = MakeShared<TFunction<void(bool, const TArray<FStoreRow>&)>>(MoveTemp(Then));
		const auto Tell = [](const TSharedRef<TFunction<void(bool, const TArray<FStoreRow>&)>>& To, bool bGood, TArray<FStoreRow> Rows)
		{
			AsyncTask(ENamedThreads::GameThread, [To, bGood, Rows = MoveTemp(Rows)] { if (*To) (*To)(bGood, Rows); });
		};
		[GKLeaderboard loadLeaderboardsWithIDs:@[IdOf(Board.ToString())] completionHandler:^(NSArray<GKLeaderboard*>* Found, NSError* Error)
		{
			if (Error || ![Found count]) { Tell(Say, false, {}); return; }
			[[Found objectAtIndex:0] loadEntriesForPlayerScope:(bFriends ? GKLeaderboardPlayerScopeFriendsOnly : GKLeaderboardPlayerScopeGlobal) timeScope:GKLeaderboardTimeScopeAllTime range:NSMakeRange(1, 10)
				completionHandler:^(GKLeaderboardEntry* Own, NSArray<GKLeaderboardEntry*>* Entries, NSInteger, NSError* Error2)
			{
				TArray<FStoreRow> Rows;
				for (GKLeaderboardEntry* E in Entries)
				{
					FStoreRow R;
					R.Rank = int32(E.rank); R.Score = int32(FMath::Min<int64>(int64(E.score) * Times, MAX_int32)); R.Who = Said(E.player.displayName);
					R.bMe = Own && [E.player.gamePlayerID isEqualToString:Own.player.gamePlayerID];
					Rows.Add(MoveTemp(R));
				}
				if (Own && int32(Own.rank) > 10)
				{
					FStoreRow R;
					R.Rank = int32(Own.rank); R.Score = int32(FMath::Min<int64>(int64(Own.score) * Times, MAX_int32)); R.Who = Said(Own.player.displayName); R.bMe = true;
					Rows.Add(MoveTemp(R));
				}
				Tell(Say, Error2 == nil, MoveTemp(Rows));
			}];
		}];
		return true;
	}

	// ---- iCloud: one key per device. Each writes only its own, so Apple never has to choose between two saves
	virtual bool HasCloud() const override { return bCloud; }
	virtual bool IsPlayersCloud() const override { return false; }
	virtual TMap<FString, FString> Letters() override
	{
		TMap<FString, FString> Out;
		NSDictionary* All = [Cloud dictionaryRepresentation];
		for (NSString* K in All)
		{
			FString Key = Said(K);
			id Value = [All objectForKey:K];
			if (Key.RemoveFromStart(LetterKey) && [Value isKindOfClass:[NSString class]]) Out.Add(Key, Said(Value));
		}
		return Out;
	}
	virtual bool PutLetter(const FString& From, const FString& Text) override
	{
		// All devices together get 1 MB. A letter of a full save is about 5 kB, see harness/TrophyTests.cpp.
		if (!bCloud || Text.Len() > 200000) return false;
		[Cloud setString:IdOf(Text) forKey:IdOf(LetterKey + From)];
		return true; // Apple sends it when it likes. Until then it's safe on the phone
	}
	virtual int32 News() const override { return Came; }

private:
	void SignedIn(const FString& Who)
	{
		Id = Who; bKnown = false; Done.Reset(); AskIn = 30.f;
		if (Id.IsEmpty()) return;
		const TSharedRef<FLife> L = Life;
		[GKAchievement loadAchievementsWithCompletionHandler:^(NSArray<GKAchievement*>* Loaded, NSError* Error)
		{
			if (Error) return; // offline. Tick asks again, and nothing is lost until then
			TArray<FName> Names;
			for (GKAchievement* A in Loaded) if (A.completed) Names.Add(FName(*Said(A.identifier)));
			AsyncTask(ENamedThreads::GameThread, [L, Names, Who] { if (L->Store && L->Store->Id == Who) { L->Store->Done.Append(Names); L->Store->bKnown = true; } });
		}];
	}
	void Report(FName Name, double Percent)
	{
		if (!Waiting) Waiting = [[NSMutableArray alloc] init];
		GKAchievement* A = [[[GKAchievement alloc] initWithIdentifier:IdOf(Name.ToString())] autorelease];
		A.percentComplete = Percent;
		A.showsCompletionBanner = NO; // the game has its own sign, and two would cover each other
		[Waiting addObject:A];
	}

	const TSharedRef<FLife> Life;
	FString Id;
	TSet<FName> Done;
	bool bKnown = false, bCloud = false;
	float AskIn = 30.f;
	int32 Came = 0;
	NSMutableArray* Waiting = nil;
	NSUbiquitousKeyValueStore* Cloud = nil;
	id Watcher = nil;
};

TUniquePtr<IGameStore> MakeAppleStore() { return FStores::Setting(TEXT("GameCenter")) ? MakeUnique<FAppleStore>() : nullptr; }

#else

TUniquePtr<IGameStore> MakeAppleStore() { return nullptr; }

#endif
