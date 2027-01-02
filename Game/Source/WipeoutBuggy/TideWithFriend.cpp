// Tower Defense for two: the page to open an island or find a friend's, and what is different on the board then.
// The rules for two are in TideTogether.h and the way to the other computer in TideFriends.h, see docs/tower-defense-together.md.
#include "TideBoard.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "MenuTogether.h"
#include "TideArt.h"
#include "TideFriends.h"
#include "TunePanel.h"

using namespace Sign;
using EState = FTideFriends::EState;
using ENews = FTideFriends::ENews;
using Tide::Order;

namespace TideWithFriendLocal
{
	static float NameHigh = 620.f;
	static bool bNames = true, bHands = true;

	/** The tower somebody has chosen. Its number changes when the other one builds or sells, or when the other computer says what really happened. */
	struct FChosen
	{
		FTideBoard& B;
		bool bAny, bCar = false; int Seat = 0; Tide::Point At;
		explicit FChosen(FTideBoard& In) : B(In), bAny(In.Game.Valid(In.Selected))
		{
			if (!bAny) return;
			const Tide::Structure& T = B.Game.Towers[B.Selected];
			bCar = T.Star >= 0; Seat = T.Seat; At = T.Pos;
		}
		~FChosen()
		{
			if (!bAny) return;
			B.Selected = bCar ? B.Game.Hired(Seat) : Tide::Standing(B.Game,At);
			if (B.Selected < 0) B.bMerge = false;
		}
	};

	static FString AboutOf(int Island, int Level)
	{
		static const TCHAR* Grades[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
		return FString::Printf(TEXT("%s%s, %s"),FTideFriends::Mark,UTF8_TO_TCHAR(Tide::Islands[Island].Name),Grades[FMath::Clamp(Level,0,3)]);
	}
	static const Tide::Structure* Friend(const FTideBoard& B)
	{
		for (const Tide::Structure& T : B.Game.Towers) if (B.IsTheirs(T)) return &T;
		return nullptr;
	}
	static FString FriendName(const FTideBoard& B)
	{
		const Tide::Structure* T = Friend(B);
		return T ? FString(UTF8_TO_TCHAR(Tide::Cast[T->Star].Name)) : FString(TEXT("Your friend"));
	}
}
using namespace TideWithFriendLocal;

int FTideBoard::Seat() const { return Friends ? Friends->Seat : 0; }
bool FTideBoard::MayUndo() const { return Friends ? Friends->CanUndo() : Undone.Num() > 0; }
int FTideBoard::DoTogether(const Order& O) { return Friends->Do(Game,O); }

void FTideBoard::LeaveFriend()
{
	if (FriendLine) { FriendLine->Look(false); FriendLine->Stop(); }
	FriendLine.Reset(); FriendCode.Reset(); FriendWrong.Reset();
	if (Friends) Friends->Leave();
	Friends.Reset();
}

/** Opens this island, or takes a friend who is already here along to it. */
void FTideBoard::OpenForFriend(SMenuScreens& M, int Which)
{
	const bool bFirst = !Friends;
	if (bFirst)
	{
		Friends = MakeShared<FTideFriends>();
		if (FriendLine) FriendLine->Look(false);
		Friends->Host(FriendLine ? FriendLine.ToSharedRef() : IRaceLink::Make(),AboutOf(Which,Level));
		FriendLine.Reset(); FriendWrong.Reset();
	}
	Day = -1;
	Begin(Which,Level,0,0,0);
	bPretend = true; // nothing of it is kept
	Friends->Anew(Game,AboutOf(Which,Level));
	FriendPhase = Game.State;
	M.Sound(TEXT("ui_click"),3);
}

void FTideBoard::JoinFriend(SMenuScreens& M, const FString& To)
{
	if (Friends || !FriendLine) return;
	FriendLine->Look(false);
	Friends = MakeShared<FTideFriends>();
	Friends->Join(FriendLine.ToSharedRef(),To,Known(Driver) ? Driver : 0);
	FriendLine.Reset(); FriendCode.Reset(); FriendWrong.Reset();
	M.Sound(TEXT("ui_click"),3);
	M.Spots.ForgetButtons();
}

void FTideBoard::Meanwhile(SMenuScreens& M, float Dt)
{
	FTideFriends& F = *Friends;
	ENews News;
	{
		const FChosen Same(*this);
		F.Mine = Aimed(); F.MyTool = Tool; F.bPoint = !bSetup && !bWheel && Cursor.X > 35 && Cursor.X < 1445 && Cursor.Y > 113 && Cursor.Y < 961;
		F.Poll(Game);
		News = F.News();
		if (F.State() == EState::Failed)
		{
			FriendWrong = F.Problem();
			Friends.Reset();
			if (!bSetup) { AtWheel(M,false); bSetup = true; }
			View = EView::Friend; Selected = -1;
			M.Spots.ForgetButtons(); M.Spots.Focus("OpenTide"); M.Sound(TEXT("ui_denied"),2);
			return;
		}
	}
	if (News == ENews::CameIn || News == ENews::NewGame)
	{
		const Tide::Match Theirs = Game;
		Day = -1;
		Begin(Theirs.Map,Theirs.Level,Theirs.Play,0,0);
		Game = Theirs; bPretend = true; FriendPhase = Game.State;
		if (const int H = Own(); H >= 0) { Greets = Game.Towers[H].Star; Sign::PictureStart(TideArt::ArtOf(Game.Towers[H])); }
		if (News == ENews::CameIn) { Tell(TEXT("You're in! Build together from the same XP")); M.Sound(TEXT("unlock_new")); }
	}
	else if (News == ENews::FriendCame) { Tell(FString::Printf(TEXT("%s is here! The surfers are stronger now"),*FriendName(*this))); M.Sound(TEXT("unlock_new")); }
	else if (News == ENews::FriendLeft) Tell(TEXT("Your friend left. Somebody can still come in"));
	else if (News == ENews::HostLeft) Tell(TEXT("Your friend left. The island is yours now"));
	if (bSetup) return;
	if (!F.IsGuest())
	{
		// What the F1 menu says counts for both.
		Tide::Rules Now = Settings; Now.Gifts = 0; Now.Shop = 0;
		if (Tide::Numbers(Now) != Agreed || News != ENews::Nothing) { Agreed = Tide::Numbers(Now); Order O; O.What = Order::Tune; O.Numbers = Agreed; Do(O); }
	}
	if (F.IsPaused() != bPaused && Card >= 0) Card = -1;
	bPaused = F.IsPaused(); Speed = F.Speed();
	if (FriendPhase == Tide::Phase::Ready && Game.State == Tide::Phase::Running) Sent(M);
	if (Game.Finished() && bWheel) AtWheel(M,false);
	FriendPhase = Game.State;
}

void FTideBoard::AdvanceTogether(double Seconds)
{
	const FChosen Same(*this);
	// At the wheel time runs as it is, whoever drives.
	bool bDriving = bWheel;
	for (const Tide::Structure& T : Game.Towers) bDriving |= T.bWheel;
	Friends->Advance(Game,Seconds,bDriving ? 1. : double(Speed));
	FriendPhase = Game.State;
}

// ---------------------------------------------------------------- the page

void FTideBoard::TypeCode(SMenuScreens& M, TCHAR C)
{
	if (!FriendLine || Friends) return;
	if (!FTogether::Type(FriendCode,C)) { M.Shake("FriendCode"); return; }
	FriendWrong.Reset(); M.Hop();
	if (!FriendCode.Contains(TEXT(".")) && FriendCode[0] > '9' && FriendLine->IsCode(FriendCode)) JoinFriend(M,FriendCode);
}

bool FTideBoard::FriendKey(SMenuScreens& M, const FKey& K)
{
	if (!bSetup || View != EView::Friend || Friends) return false;
	if (K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Left) { FriendCode = FriendCode.LeftChop(1); M.Hop(); return true; }
	if (K == EKeys::Enter && FriendCode.Contains(TEXT("."))) { if (FriendLine && FriendLine->IsCode(FriendCode)) JoinFriend(M,FriendCode); else M.Shake("FriendCode"); return true; }
	if (K.IsGamepadKey()) return false;
	const TCHAR C = FTogether::Typed(K);
	if (C) TypeCode(M,C);
	return C != 0;
}

void FTideBoard::ShowFriend(SMenuScreens& M, FPainter& P)
{
	Frame(M,P,TEXT("With a friend"),Island);
	if (Friends)
	{
		P.Plate(EPlate::Rivets,{M.W*.5f-420,360},{840,240});
		P.Text(TEXT("Looking for your friend..."),{M.W*.5f,400},EFont::Sign,48,Cream,EAlign::Center);
		P.Piece(TEXT("garage-bolt"),{M.W*.5f-32,490},{64,60},FLinearColor::White,FGameSettings::Live.bCalm ? 0.f : float(FMath::Fmod(M.Now*140.,360.)));
		return;
	}
	if (!FriendLine) FriendLine = IRaceLink::Make();
	FriendLine->Look(true); FriendLine->Tick();
	const float Half = FMath::Min((M.W-180.f)*.5f,900.f), X0 = M.W*.5f-Half-20.f, X1 = M.W*.5f+20.f, Top = 140.f;
	P.Plate(EPlate::Rivets,{X0,Top},{Half,800});
	M.Button(P,"OpenTide",EPlate::Mustard,{X0+40,Top+40},{Half-80,116},FString::Printf(TEXT("Open %s"),UTF8_TO_TCHAR(Tide::Islands[Island].Name)),44,[this,&M] { OpenForFriend(M,Island); });
	P.Wrapped(TEXT("You begin at once, and your friend comes in with a code whenever they like. Two cars, the same XP, and stronger surfers."),{X0+44,Top+176},Half-88,EFont::Bold,28,Cream,1.2f);
	P.Text(TEXT("Islands at home"),{X0+44,Top+306},EFont::Sign,40,Mustard);
	TArray<IRaceLink::FOpenRace> Near = FriendLine->Nearby();
	Near.RemoveAll([](const IRaceLink::FOpenRace& R) { return !R.About.StartsWith(FTideFriends::Mark); });
	for (int I = 0; I < FMath::Min(Near.Num(),4); ++I)
	{
		const FVector2f At(X0+40,Top+370+I*104), Size(Half-80,90);
		const FName Id(*FString::Printf(TEXT("Near%d"),I));
		const bool bFull = Near[I].People > 1;
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(bFull ? EPlate::Off : EPlate::Teal,At,Size);
		MenuKit::Fitted(P,Near[I].About.RightChop(FString(FTideFriends::Mark).Len()),At+FVector2f(28,22),Size.X-290,EFont::ExtraBold,34,Cream);
		P.Text(bFull ? FString(TEXT("Two are in")) : Near[I].Code,At+FVector2f(Size.X-28,22),EFont::Black,34,Mustard,EAlign::Right);
		M.Add(Id,At,Size,[this,&M,Id,bFull,To = Near[I].Code] { if (bFull) M.Shake(Id); else JoinFriend(M,To); });
	}
	if (Near.IsEmpty()) P.Wrapped(TEXT("None yet. They show up here by themselves."),{X0+44,Top+376},Half-88,EFont::Bold,30,Cream,1.2f);
	FTogether::CodeSheet(M,P,FriendCode,{X1,Top},Half,[this,&M](TCHAR C) { TypeCode(M,C); },[this] { FriendCode = FriendCode.LeftChop(1); });
	if (FriendWrong.Len())
	{
		const float Wide = FMath::Min(Measure(FriendWrong,Font(EFont::Bold,30)).X+80,M.W-80);
		P.Plate(EPlate::Red,{(M.W-Wide)*.5f,M.H-120},{Wide,76});
		P.Text(FriendWrong,{M.W*.5f,M.H-102},EFont::Bold,30,Cream,EAlign::Center);
	}
}

// ---------------------------------------------------------------- in the game

void FTideBoard::FriendHud(SMenuScreens& M, FPainter& P) const
{
	if (Game.Finished()) return;
	const FTideFriends& F = *Friends;
	const Tide::Structure* T = Friend(*this);
	const auto Inside = [&M](FVector2f S) { return S.X > 0 && S.X < M.W && S.Y > 100 && S.Y < M.H; };
	if (T && F.State() == EState::Together)
	{
		const FString Name = FriendName(*this);
		if (Eye && bNames) if (const FVector2f S = Eye->Spot(T->Pos,NameHigh); Inside(S)) MenuKit::Tag(P,S,Name,EPlate::Teal,FString(),false,24,EAlign::Center);
		// Their hand, and what is in it: so one sees what they are about to do, and two can point things out to each other.
		if (Eye && bHands && F.bTheyPoint && !T->bWheel && !bWheel) if (const FVector2f S = Eye->Spot(F.Theirs); Inside(S))
		{
			if (F.TheirTool >= 0 && F.TheirTool < Tide::Kinds) P.Faded(.6f).Standing(TideArt::Art(F.TheirTool),S-FVector2f(56,104),{112,116});
			P.Shape({ S, S+FVector2f(0,40), S+FVector2f(11,31), S+FVector2f(30,29) },Ink);
			P.Shape({ S+FVector2f(3,7), S+FVector2f(3,33), S+FVector2f(10,26), S+FVector2f(22,25) },Green);
		}
	}
	// Who is here, or the code for whoever isn't yet.
	const float X = !bWheel && MayUndo() && Game.State == Tide::Phase::Ready ? 228.f : 20.f;
	if (F.State() == EState::Together)
	{
		const FString Words = T && T->bWheel ? FString::Printf(TEXT("%s drives"),*FriendName(*this)) : FString::Printf(TEXT("With %s"),*FriendName(*this));
		const float Wide = Measure(Words,Font(EFont::ExtraBold,26)).X+150;
		P.Plate(EPlate::Navy,{X,112},{Wide,58});
		if (T) P.Standing(TideArt::ArtOf(*T),{X+12,110},{56,56});
		P.Text(Words,{X+74,124},EFont::ExtraBold,26,Cream);
		const double Ms = F.Quiet() > 1.5 ? 999. : F.Trip()*1000.;
		const int Bars = Ms < 60 ? 4 : Ms < 120 ? 3 : Ms < 220 ? 2 : Ms < 900 ? 1 : 0;
		for (int I = 0; I < 4; ++I) P.Fill({X+Wide-68+I*12,150.f-I*8},{8,8.f+I*8},I < Bars ? Bars > 2 ? Green : Bars == 2 ? Mustard : Red : Ink,2);
		if (F.Quiet() > 1.5) P.Text(TEXT("Waiting for your friend..."),{M.W*.5f,210},EFont::Sign,40,Mustard,EAlign::Center,5);
	}
	else if (F.GetCode().Len())
	{
		P.Plate(EPlate::Navy,{X,112},{420,66});
		P.Text(TEXT("FriendCode for a friend"),{X+20,128},EFont::ExtraBold,25,Cream);
		MenuKit::Fitted(P,F.GetCode(),{X+400,116},170,EFont::Sign,42,Mustard,EAlign::Right);
	}
}

bool FTideBoard::FriendEnd(SMenuScreens& M, FPainter& P, FVector2f Big, FVector2f Small, float Wide)
{
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const auto Out = [this,&M] { LeaveFriend(); bSetup = true; M.Spots.Focus("StartTide"); };
	if (Friends->IsGuest())
	{
		P.Plate(EPlate::Navy,Big,{Wide,108});
		MenuKit::Fitted(P,TEXT("Your friend picks what comes next"),Big+FVector2f(Wide*.5f,32),Wide-60,EFont::Sign,36,Cream,EAlign::Center);
	}
	else
	{
		int Next = -1;
		if (Game.State == Tide::Phase::Won) for (int I = 1; I < Tide::Maps && Next < 0; ++I) if (Unlocked((Island+I)%Tide::Maps)) Next = (Island+I)%Tide::Maps;
		if (Next >= 0) M.Button(P,"Onward",EPlate::Mustard,Big,{Wide,108},FString::Printf(TEXT("On to %s"),UTF8_TO_TCHAR(Tide::Islands[Next].Name)),42,[this,&M,Next] { OpenForFriend(M,Next); },&Key,false);
		M.Button(P,"Again",Next >= 0 ? EPlate::Cream : EPlate::Mustard,Next >= 0 ? Small : Big,Next >= 0 ? FVector2f(396,84) : FVector2f(Wide,108),Game.State == Tide::Phase::Won ? TEXT("Play again") : TEXT("Try again"),Next >= 0 ? 30 : 46,[this,&M] { OpenForFriend(M,Island); },Next >= 0 ? nullptr : &Key,false);
		if (Next >= 0) { M.Button(P,"Islands",EPlate::Cream,Small+FVector2f(420,0),{Wide-420,84},TEXT("Leave"),30,Out,nullptr,true); return true; }
	}
	M.Button(P,"Islands",EPlate::Cream,Small,{Wide,84},TEXT("Leave"),30,Out,nullptr,true);
	return true;
}

// ---------------------------------------------------------------- F1

static FTunePageMaker TideFriendPage(TEXT("Tower Defense with a friend"), 73, [](FTunePage& P, UTunePanel& Panel)
{
	P.Group = ETuneGroup::Modes;
	const auto Part = [&P](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, double Times, float& Value)
	{
		float* V = &Value;
		P.Number(Name,Unit,Key,Step,Least,Most,0,[V,Times] { return *V*Times; },[V,Times](double New) { *V = float(New/Times); }).Starts(Value*Times);
	};
	const auto Says = []
	{
		const FTideBoard* B = FTideBoard::Live;
		if (!B || !B->Friends) return FString(TEXT("alone"));
		const FTideFriends& F = *B->Friends;
		return F.State() != EState::Together ? FString(TEXT("nobody came yet")) : FString::Printf(TEXT("%.0f ms there and back, %s, %lld times put right"),F.Trip()*1000.,F.IsGuest() ? *FString::Printf(TEXT("%.0f ms behind"),F.Counts.Behind*1000.) : TEXT("keeps the clock"),F.Counts.Apart);
	};
	UTunePanel* Me = &Panel;
	P.Action(TEXT("The connection right now (Enter says it again)"),[Me,Says] { Me->Say(Says()); },Says);
	Part(TEXT("How much health surfers have when two play"),TEXT("%"),"TidePairHealth",5,50,300,100,Tide::ForTwo);
	P.Switch(TEXT("The friend's name over their car"),"TidePairNames",[] { return bNames; },[](bool V) { bNames = V; }).Starts(1);
	P.Switch(TEXT("Show where the friend points"),"TidePairHands",[] { return bHands; },[](bool V) { bHands = V; }).Starts(1);
	P.Switch(TEXT("Your own car answers at once"),"TidePairForesees",[] { return FTideFriends::bForesees; },[](bool V) { FTideFriends::bForesees = V; }).Starts(1);
	Part(TEXT("How often the two computers talk, a second"),TEXT(""),"TidePairRate",5,10,60,1,FTideFriends::SendRate);
	Part(TEXT("How far the second player stays behind at least"),TEXT("ms"),"TidePairSpare",5,0,300,1000,FTideFriends::Spare);
	Part(TEXT("A friend who is silent for this long has left"),TEXT("s"),"TidePairSilence",1,3,60,1,FTideFriends::Silence);
});
