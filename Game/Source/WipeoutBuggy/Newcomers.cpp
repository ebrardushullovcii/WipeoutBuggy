// What tells somebody new about enemies and chests the first time. See Newcomers.h.
#include "Newcomers.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "LootField.h"
#include "Profile.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "RoundGame.h"
#include "SafeFile.h"
#include "WeaponLightningLink.h"

namespace
{
	/** So many chests say what they are. */
	constexpr int32 NamedChests = 4;

	/** A file of its own, like the hats, so the profile doesn't have to know about it. */
	struct FSeen
	{
		FSafeFile File{ TEXT("Newcomers"), FSafeFile::IsTest() };
		TArray<FName> Enemies, Weapons;
		int32 Chests = 0;
		bool bAnsweredMerge = false;

		FSeen()
		{
			FSafeFile::EFound Found;
			const TSharedRef<FJsonObject> O = File.Load(Found);
			const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
			FString S;
			if (O->TryGetArrayField(TEXT("enemies"), List)) for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Enemies.AddUnique(FName(*S));
			if (O->TryGetArrayField(TEXT("weapons"), List)) for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Weapons.AddUnique(FName(*S));
			O->TryGetBoolField(TEXT("answeredMerge"), bAnsweredMerge);
			double Many = 0.;
			if (O->TryGetNumberField(TEXT("chests"), Many) && Many > 0.) Chests = int32(FMath::Min(Many, double(NamedChests)));
		}
		/** A failed try isn't repeated: the worst that happens is a line that comes once more. */
		void Save()
		{
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("version"), 1);
			TArray<TSharedPtr<FJsonValue>> List;
			for (const FName N : Enemies) List.Add(MakeShared<FJsonValueString>(N.ToString()));
			O->SetArrayField(TEXT("enemies"), List);
			TArray<TSharedPtr<FJsonValue>> Known;
			for (const FName N : Weapons) Known.Add(MakeShared<FJsonValueString>(N.ToString()));
			O->SetArrayField(TEXT("weapons"), Known);
			O->SetNumberField(TEXT("chests"), Chests);
			if (bAnsweredMerge) O->SetBoolField(TEXT("answeredMerge"), true);
			File.Save(O);
		}
	};
	FSeen& Seen() { static FSeen One; return One; }
}

const FString& FNewcomers::Tip(FName Enemy)
{
	const FGameData& D = FGameData::Get();
	return D.Table(D.Enemy(Enemy).bBoss ? "boss_tips" : "enemy_tips").Get(Enemy).Text("Tip");
}

bool FNewcomers::Met(FName Enemy) { return Seen().Enemies.Contains(Enemy); }
void FNewcomers::Meet(FName Enemy) { if (!Met(Enemy)) { Seen().Enemies.Add(Enemy); Seen().Save(); } }
int32 FNewcomers::HowManyMet() { return Seen().Enemies.Num(); }
void FNewcomers::ForgetAll() { Seen().Enemies.Reset(); Seen().Weapons.Reset(); Seen().Chests = 0; Seen().bAnsweredMerge = false; Seen().Save(); }
bool FNewcomers::NamesChests() { return bChests && Seen().Chests < NamedChests; }
void FNewcomers::OpenedChest() { if (Seen().Chests < NamedChests) { ++Seen().Chests; Seen().Save(); } }

bool FNewcomers::FirstPick(const ARoundGame& Round)
{
	if (bPreviewCards) return true;
	if (Round.Loot()->Opened != 1 || Seen().Chests != 1) return false;
	const UProfile* Me = UProfile::Get(&Round);
	return Me && Me->BeforeFirstMapResult();
}

bool FNewcomers::FirstMerge(const ARoundGame& Round)
{
	if (bPreviewCards) return true;
	const UProfile* Me = UProfile::Get(&Round);
	if (!Me || !Me->BeforeFirstMapResult() || Round.Arms()->Load.Merged.Num() || Seen().bAnsweredMerge) return false;
	if (!Me->Stickers()) return true;
	// A driver who already merged in the tutorial has that weapon's sticker.
	for (const FDataRow& R : FGameData::Get().Table("super_weapons").Rows)
		if (Me->HasSticker(FName(*R.Cells[0]))) return false;
	return true;
}

void FNewcomers::AnsweredMerge(const ARoundGame& Round)
{
	// A declined recipe can return after its cooldown, even across Continue. The lesson need not.
	if (bPreviewCards || !FirstMerge(Round)) return;
	Seen().bAnsweredMerge = true;
	Seen().Save();
}

bool FNewcomers::KnowsWeapon(FName Which) { return Seen().Weapons.Contains(Which); }

FName FNewcomers::Weapon(const ARoundGame& Round)
{
	static const FName Link = "LightningLink";
	if (WeaponRound != Round.Serial) { WeaponRound = Round.Serial; WeaponFrom = -1.; }
	if (!bWeapons || Round.IsOver() || Round.GetPhase() != ERoundPhase::Fighting) return NAME_None;
	const double T = Round.Crowd()->Clock();
	if (WeaponFrom < 0. || T < WeaponFrom)
	{
		WeaponFrom = -1.;
		if (T < Round.News.WaveStarted + After) return NAME_None; // the wave's own sign hangs there first
		if (FLinkLook::Feet.IsEmpty() || (!bWeaponNext && KnowsWeapon(Link))) return NAME_None;
		WeaponFrom = T; bWeaponNext = false;
	}
	// It stays for as long as an enemy's line, also when the wire breaks. Known once it has been up long enough to read.
	if (T - WeaponFrom > .6 * Stays && !KnowsWeapon(Link)) { Seen().Weapons.Add(Link); Seen().Save(); }
	if (T - WeaponFrom <= Stays) return Link;
	WeaponFrom = -1.;
	return NAME_None;
}

FName FNewcomers::Now(const ARoundGame& Round, const FWaveInfo& Wave, double Time)
{
	if (bShowNext)
	{
		const int32 Many = FGameData::Get().Table("enemy_tips").Rows.Num();
		bShowNext = false; ShowUntil = Time + 8.;
		if (Many) Example = (Example + 1) % Many;
	}
	if (Time < ShowUntil && FGameData::Get().Table("enemy_tips").Rows.IsValidIndex(Example)) return FName(*FGameData::Get().Table("enemy_tips").Rows[Example].Cells[0]);
	if (!bLines || Round.IsOver()) return NAME_None;

	if (OfWave != Wave.Number || OfRound != Round.Serial)
	{
		OfWave = Wave.Number; OfRound = Round.Serial;
		New.Reset();
		// Bosses have a card of their own, and the plain surfer is there from the start.
		for (const FWaveGroup& G : Round.Crowd()->Special.InWave(Wave.Groups))
			if (New.Num() < Most && G.Count > 0 && G.Enemy != "Surfer" && !FGameData::Get().Enemy(G.Enemy).bBoss && !Tip(G.Enemy).IsEmpty() && !Met(G.Enemy)) New.AddUnique(G.Enemy);
	}
	if (Round.GetPhase() == ERoundPhase::Ready) return New.Num() ? New[0] : NAME_None;
	if (Round.GetPhase() != ERoundPhase::Fighting) return NAME_None;
	const double T = Round.Crowd()->Clock() - Round.News.WaveStarted - After;
	if (T < 0.) return NAME_None;
	const int32 Which = int32(T / Stays);
	// Met once the line has been up long enough to read.
	for (int32 i = 0; i < New.Num(); ++i) if (T > (i + .6) * Stays) Meet(New[i]);
	return New.IsValidIndex(Which) ? New[Which] : NAME_None;
}
