// Racing with friends: the page to open or join a race, and the lobby. Everything behind it is in RaceNet.h. See docs/online-races.md.
#include "MenuTogether.h"
#include "Challenges.h"
#include "GameData.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "RaceClub.h"
#include "RaceData.h"
#include "RaceHomeLink.h"
#include "RoundController.h"
#include "TideFriends.h"

using namespace Sign;

namespace
{
	using EState = FRaceNet::EState;
	FString DriverTitle(FName Who) { return FGameData::Get().Table("drivers").Get(Who).Text("DisplayName"); }
	FString CarTitle(FName Car) { return FGameData::Get().Table("cars").Get(Car).Text("DisplayName"); }
	FName Spot(const TCHAR* What, int32 i) { return FName(*FString::Printf(TEXT("%s%d"), What, i)); }
	void Short(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C, EAlign Align = EAlign::Left)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		P.Text(S, At + FVector2f(0, Px * (1.f - K) * .7f), Face, Px * K, C, Align);
	}
}

/** What a key types into the code. Letters and, for an address, numbers and the dot. */
TCHAR FTogether::Typed(const FKey& K)
{
	static const TCHAR* Digits[] = { TEXT("Zero"), TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five"), TEXT("Six"), TEXT("Seven"), TEXT("Eight"), TEXT("Nine") };
	const FString N = K.ToString();
	if (N.Len() == 1 && N[0] >= 'A' && N[0] <= 'Z') return N[0];
	for (int32 i = 0; i < 10; ++i) if (N == Digits[i] || N == FString(TEXT("NumPad")) + Digits[i]) return TCHAR('0' + i);
	if (N == TEXT("Period") || N == TEXT("Decimal")) return '.';
	return 0;
}

bool FTogether::Type(FString& Code, TCHAR C)
{
	const bool bAddress = C == '.' || (C >= '0' && C <= '9');
	// An address and a code can't be mixed.
	if (!Code.IsEmpty() && ((Code[0] >= '0' && Code[0] <= '9') != bAddress)) Code.Reset();
	int32 At;
	if ((!bAddress && !FString(FRaceHomeLink::Letters).FindChar(C, At)) || Code.Len() >= (bAddress ? 15 : FRaceHomeLink::CodeLetters)) return false;
	Code.AppendChar(C);
	return true;
}

FRacePerson FTogether::Who(const UProfile& Me)
{
	FRacePerson P;
	P.Driver = Me.Loadout().Driver; P.Car = Me.Loadout().Car; P.Levels = Me.Levels(P.Car);
	// The driver's name, and never the player's own. So nobody reads anything rude or private, and nothing has to be checked.
	P.Name = DriverTitle(P.Driver);
	return P;
}

void FTogether::OpensFor(APlayerController* Who)
{
	FRaceNet::Get().Open = [Weak = TWeakObjectPtr<APlayerController>(Who)](const FString& Level)
	{
		if (!Weak.IsValid()) return;
		Weak->SetPause(false);
		UGameplayStatics::OpenLevel(Weak.Get(), FName(*Level));
		FRaceNet::Get().Pending.Reset(); // last, because Level may be this very text
	};
	// A race that began while this level was still loading.
	if (FRaceNet& Net = FRaceNet::Get(); Net.GetState() == EState::Loading && !Net.Pending.IsEmpty()) { const FString Level = Net.Pending; Net.Open(Level); }
}

void SMenuScreens::OpenTogether()
{
	if (!Friends) Friends = MakeShared<FTogether>();
	Keep();
	Racing = NAME_None;
	FRaceNet& Net = FRaceNet::Get();
	if (Net.GetState() == EState::Lobby) Net.Dress(FTogether::Who(Me()));
	Open(EMenu::Together);
	Spots.Focus(Net.GetState() == EState::Lobby ? "Ready" : "Host");
}

void SMenuScreens::LeaveTogether()
{
	FRaceNet& Net = FRaceNet::Get();
	const auto Out = [this] { FRaceNet::Get().Leave(); Sound(TEXT("ui_back"), 2); Spots.ForgetButtons(); Spots.Focus("Host"); };
	if (Net.GetState() == EState::Off)
	{
		if (Friends && Friends->Link) Friends->Link->Look(false);
		Friends.Reset();
		Sound(TEXT("ui_back"), 2);
		Open(EMenu::Races);
		return;
	}
	if (Net.GetState() != EState::Lobby || Net.GetPeople().Num() < 2) { Out(); return; }
	FAsk Q;
	Q.Title = TEXT("Leave your friends?");
	Q.Text = Net.IsHost() ? TEXT("The race stays open. Somebody else decides from then on.") : TEXT("You can come back with the same code.");
	Q.Yes = TEXT("Leave"); Q.No = TEXT("Stay");
	Q.OnYes = Out;
	Ask(MoveTemp(Q));
}

void SMenuScreens::JoinTogether(const FString& Code)
{
	if (!Friends || !Friends->Link || FRaceNet::Get().GetState() != EState::Off) return;
	Sound(TEXT("ui_click"), 3);
	FRaceNet::Get().Join(Friends->Link.ToSharedRef(), FTogether::Who(Me()), Code);
	Friends->Code.Reset();
}

void SMenuScreens::TypeTogether(TCHAR C)
{
	if (!Friends || !Friends->Link) return;
	FString& Code = Friends->Code;
	if (!FTogether::Type(Code, C)) { Shake("Code"); return; }
	Hop();
	if (!Code.Contains(TEXT(".")) && Code[0] > '9' && Friends->Link->IsCode(Code)) JoinTogether(Code);
}

bool SMenuScreens::TogetherKey(const FKey& K)
{
	if (bAsking || !Friends || FRaceNet::Get().GetState() != EState::Off) return false;
	if (K == EKeys::BackSpace || K == EKeys::Gamepad_FaceButton_Left) { Friends->Code = Friends->Code.LeftChop(1); Hop(); return true; }
	if (K == EKeys::Enter && Friends->Code.Contains(TEXT(".")))
	{
		if (Friends->Link && Friends->Link->IsCode(Friends->Code)) JoinTogether(Friends->Code); else Shake("Code");
		return true;
	}
	if (K.IsGamepadKey()) return false;
	const TCHAR C = FTogether::Typed(K);
	if (C) TypeTogether(C);
	return C != 0;
}

void SMenuScreens::Together(FPainter& P)
{
	if (!Friends) Friends = MakeShared<FTogether>();
	FTogether& F = *Friends;
	FRaceNet& Net = FRaceNet::Get();
	if (!F.Link && Net.GetState() == EState::Off) F.Link = IRaceLink::Make();
	if (Net.GetState() == EState::Off && F.Link) { F.Link->Look(true); F.Link->Tick(); }
	if (F.Was != Net.GetState()) { F.Was = Net.GetState(); Spots.ForgetButtons(); Spots.Focus(F.Was == EState::Lobby ? "Ready" : "Host"); }
	if (Owner.IsValid()) FTogether::OpensFor(Owner.Get());

	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	Backdrop(P, HasPicture(TEXT("race-start")) ? TEXT("race-start") : TEXT("race-map"), true, .42f);
	P.Text(TEXT("Race with friends"), { W * .5f, 24 }, EFont::Sign, 56, Mustard, EAlign::Center, 6);
	Button(P, "Back", EPlate::Cream, { 30, 30 }, { 270, 66 }, Net.GetState() == EState::Off ? TEXT("Race club") : TEXT("Leave"), 26, [this] { LeaveTogether(); }, &KeyBack, true, true);
	if (Net.GetState() == EState::Lobby || Net.GetState() == EState::Loading) Lobby(P); else Doors(P);
}

/** Where a code is typed or clicked together. */
void FTogether::CodeSheet(SMenuScreens& M, FPainter& P, const FString& Code, FVector2f At0, float Half, TFunction<void(TCHAR)> Type, TFunction<void()> Erase)
{
	const float X1 = At0.X, Top = At0.Y;
	P.Plate(EPlate::Rivets, At0, { Half, 800 });
	P.Text(TEXT("Join with a code"), { X1 + Half * .5f, Top + 34 }, EFont::Sign, 44, Mustard, EAlign::Center);
	const float Sx = X1 + Half * .5f + M.ShakeOf("Code");
	if (Code.Contains(TEXT(".")) || (!Code.IsEmpty() && Code[0] <= '9'))
	{
		P.Outlined({ Sx - 320, Top + 104 }, { 640, 104 }, Ink, 14, 4, Mustard);
		P.Text(Code, { Sx, Top + 124 }, EFont::Black, 52, Cream, EAlign::Center);
	}
	else for (int32 i = 0; i < FRaceHomeLink::CodeLetters; ++i)
	{
		const FVector2f At(Sx + (i - FRaceHomeLink::CodeLetters * .5f) * 124 + 8, Top + 104);
		P.Outlined(At, { 108, 104 }, Ink, 14, 4, i == Code.Len() ? Mustard : Cream);
		if (i < Code.Len()) P.Text(Code.Mid(i, 1), At + FVector2f(54, 8), EFont::Sign, 66, Cream, EAlign::Center);
	}
	const FString All = FRaceHomeLink::Letters;
	constexpr int32 Across = 5;
	const float Step = FMath::Min((Half - 80.f) / Across, 150.f), Left = X1 + (Half - Step * Across) * .5f;
	for (int32 i = 0; i < All.Len(); ++i)
	{
		const FVector2f At(Left + i % Across * Step + 6, Top + 244 + i / Across * 98), Size(Step - 12, 86);
		const FName Id = Spot(TEXT("Letter"), i);
		if (M.On(Id)) P.FocusRing(At, Size, 14);
		P.Outlined(At, Size, M.On(Id) ? Mustard : NavyLight, 14, 3);
		P.Text(All.Mid(i, 1), At + FVector2f(Size.X * .5f, 12), EFont::Sign, 44, M.On(Id) ? Ink : Cream, EAlign::Center);
		M.Add(Id, At, Size, [Type, C = All[i]] { Type(C); }, true);
	}
	M.Button(P, "Erase", EPlate::Cream, { Left + 6, Top + 648 }, { 250, 72 }, TEXT("Erase"), 30, MoveTemp(Erase), nullptr, true);
	P.Wrapped(TEXT("Or just type it. An address like 192.168.1.20 works too."), { Left + 280, Top + 648 }, Step * Across - 290, EFont::Bold, 26, Cream, 1.2f);
}

/** Open a race, or find one. */
void SMenuScreens::Doors(FPainter& P)
{
	FTogether& F = *Friends;
	FRaceNet& Net = FRaceNet::Get();
	const float Half = FMath::Min((W - 180.f) * .5f, 900.f), X0 = W * .5f - Half - 20.f, X1 = W * .5f + 20.f, Top = 140.f;
	if (Net.GetState() != EState::Off)
	{
		P.Plate(EPlate::Rivets, { W * .5f - 420, 360 }, { 840, 240 });
		P.Text(Net.GetState() == EState::Joining ? TEXT("Looking for the race...") : TEXT("Opening a race..."), { W * .5f, 400 }, EFont::Sign, 48, Cream, EAlign::Center);
		const float Turn = FGameSettings::Live.bCalm ? 0.f : float(FMath::Fmod(Now * 140.0, 360.0));
		P.Piece(TEXT("garage-bolt"), { W * .5f - 32, 490 }, { 64, 60 }, FLinearColor::White, Turn);
		return;
	}
	// ---- left: a race of our own, and those nearby
	P.Plate(EPlate::Rivets, { X0, Top }, { Half, 800 });
	Button(P, "Host", EPlate::Mustard, { X0 + 40, Top + 40 }, { Half - 80, 116 }, TEXT("Open a race"), 48, [this]
	{
		FRaceSetup Race = Friends->Setup;
		const auto MayRace = [this](FName Course) { return IsRaceThere(Course) && FRaceClub::IsCourseOpen(Me(), Course); };
		if (Race.Course.IsNone() || !MayRace(Race.Course)) for (const FRaceTrackRow& T : FRaceData::Get().Tracks) if (MayRace(T.Name)) { Race.Course = T.Name; break; }
		if (Race.Course.IsNone() || !MayRace(Race.Course)) Race.Course = FRaceData::Get().Tracks[0].Name; // friends may always race on the first course
		Race.Seed = FMath::RandRange(1, 1000000);
		Sound(TEXT("ui_click"), 3);
		FRaceNet::Get().Host(Friends->Link.ToSharedRef(), FTogether::Who(Me()), Race);
	});
	P.Wrapped(TEXT("Your friends come in with a code. At home they also see your race here, without one."), { X0 + 44, Top + 176 }, Half - 88, EFont::Bold, 28, Cream, 1.2f);
	P.Text(TEXT("Races at home"), { X0 + 44, Top + 276 }, EFont::Sign, 40, Mustard);
	TArray<IRaceLink::FOpenRace> Near = F.Link ? F.Link->Nearby() : TArray<IRaceLink::FOpenRace>();
	Near.RemoveAll([](const IRaceLink::FOpenRace& R) { return R.About.StartsWith(FTideFriends::Mark); }); // the tower page shows those
	for (int32 i = 0; i < FMath::Min(Near.Num(), 4); ++i)
	{
		const FVector2f At(X0 + 40, Top + 340 + i * 106), Size(Half - 80, 90);
		const FName Id = Spot(TEXT("Near"), i);
		if (On(Id)) P.FocusRing(At, Size);
		P.Plate(EPlate::Teal, At, Size);
		Short(P, Near[i].About, At + FVector2f(28, 22), Size.X - 290, EFont::ExtraBold, 34, Cream);
		P.Text(FString::Printf(TEXT("%s   %d of %d"), *Near[i].Code, Near[i].People, FRaceNet::Most), At + FVector2f(Size.X - 28, 22), EFont::Black, 34, Mustard, EAlign::Right);
		Add(Id, At, Size, [this, Code = Near[i].Code] { JoinTogether(Code); });
	}
	if (Near.IsEmpty()) P.Wrapped(TEXT("None yet. They show up here by themselves."), { X0 + 44, Top + 346 }, Half - 88, EFont::Bold, 30, Cream, 1.2f);

	FTogether::CodeSheet(*this, P, F.Code, { X1, Top }, Half, [this](TCHAR C) { TypeTogether(C); }, [this] { if (Friends) Friends->Code = Friends->Code.LeftChop(1); });

	if (!Net.GetProblem().IsEmpty())
	{
		const float Wide = FMath::Min(Measure(Net.GetProblem(), Font(EFont::Bold, 30)).X + 80, W - 80);
		P.Plate(EPlate::Red, { (W - Wide) * .5f, H - 120 }, { Wide, 76 });
		P.Text(Net.GetProblem(), { W * .5f, H - 102 }, EFont::Bold, 30, Cream, EAlign::Center);
	}
}

/** Everybody who's in, and what the host has chosen. */
void SMenuScreens::Lobby(FPainter& P)
{
	FRaceNet& Net = FRaceNet::Get();
	const FRaceSetup Set = Net.GetSetup();
	const TArray<FRacePerson>& People = Net.GetPeople();
	const bool bStill = Net.GetState() == EState::Lobby, bHost = Net.IsHost() && bStill; // once it loads, nothing changes any more
	const float Right = 640.f, Left = FMath::Min(W - Right - 120.f, 1080.f), X0 = (W - Left - Right - 30.f) * .5f, X1 = X0 + Left + 30.f, Top = 130.f;
	const int32 Chasers = FMath::Clamp(Set.Rivals, 0, FRaceNet::Most - People.Num());

	P.Plate(EPlate::Rivets, { X0, Top }, { Left, 840 });
	for (int32 i = 0; i < FRaceNet::Most; ++i)
	{
		const FVector2f At(X0 + 34, Top + 34 + i * 97.f), Size(Left - 68, 86);
		const bool bSomebody = People.IsValidIndex(i), bChaser = !bSomebody && i < People.Num() + Chasers;
		P.Fill(At, Size, bSomebody ? NavyLight : Ink, 14);
		if (!bSomebody) { P.Text(bChaser ? TEXT("Tank Chaser") : TEXT("Free place"), At + FVector2f(110, 24), EFont::Bold, 30, bChaser ? Cream : Hex(0x8FA0AC)); continue; }
		const FRacePerson& X = People[i];
		const bool bMe = X.Slot == Net.GetMe();
		P.Circle(At + FVector2f(52, 43), 39, bMe ? Mustard : Teal, 3, Ink);
		P.Image(FChallenges::Icon(X.Driver, true), At + FVector2f(15, 6), { 74, 74 });
		Short(P, bMe ? X.Name + TEXT(" (you)") : X.Name, At + FVector2f(110, 8), Size.X * .42f, EFont::ExtraBold, 34, bMe ? Mustard : Cream);
		Short(P, CarTitle(X.Car), At + FVector2f(110, 48), Size.X * .42f, EFont::Bold, 25, Cream);
		if (!bMe)
		{
			// Bars instead of a number: nobody has to know what a ping is.
			const float Ms = Net.PingOf(X.Slot);
			const int32 Good = Ms < 0.f ? 0 : Ms < 60.f ? 4 : Ms < 120.f ? 3 : Ms < 200.f ? 2 : 1;
			for (int32 b = 0; b < 4; ++b) P.Fill(At + FVector2f(Size.X - 330 + b * 15, 56 - b * 10), { 10, 12.f + b * 10 }, b < Good ? Good > 2 ? Green : Good == 2 ? Mustard : Red : Ink, 3);
		}
		const bool bIsHost = X.Slot == Net.GetHost();
		P.Text(bIsHost ? TEXT("Host") : X.bReady ? TEXT("Ready") : TEXT("Not ready"), At + FVector2f(Size.X - 28, 25), EFont::ExtraBold, 29, bIsHost ? Cream : X.bReady ? Green : Hex(0xAAB4B9), EAlign::Right);
		if (bHost && !bMe)
		{
			const FName Id = Spot(TEXT("Out"), X.Slot);
			if (On(Id)) P.FocusRing(At, Size);
			Add(Id, At, Size, [this, Slot = X.Slot, Name = X.Name]
			{
				FAsk Q;
				Q.Title = FString::Printf(TEXT("Take %s out?"), *Name); Q.Yes = TEXT("Take out"); Q.No = TEXT("Cancel");
				Q.OnYes = [Slot] { FRaceNet::Get().Remove(Slot); };
				Ask(MoveTemp(Q));
			}, true);
		}
	}

	P.Plate(EPlate::Rivets, { X1, Top }, { Right, 840 });
	const bool bAddress = Net.GetCode().Contains(TEXT("."));
	P.Text(bAddress ? TEXT("Joined at") : TEXT("The code for friends"), { X1 + Right * .5f, Top + 24 }, EFont::ExtraBold, 28, Cream, EAlign::Center);
	P.Text(Net.GetCode(), { X1 + Right * .5f, Top + (bAddress ? 70 : 48) }, EFont::Sign, bAddress ? 46.f : 88.f, Mustard, EAlign::Center);
	float Y = Top + 168;
	const auto Row = [&](FName Id, const TCHAR* What, const FString& Is, TFunction<void(FRaceSetup&)> Change)
	{
		const FVector2f At(X1 + 34, Y), Size(Right - 68, 76);
		if (bHost && On(Id)) P.FocusRing(At, Size);
		P.Fill(At, Size, bHost ? NavyLight : Ink, 14);
		P.Text(What, At + FVector2f(22, 20), EFont::Bold, 28);
		Short(P, Is, At + FVector2f(Size.X - (bHost ? 54 : 22), 18), Size.X * .58f, EFont::Black, 32, Mustard, EAlign::Right);
		if (bHost)
		{
			const FVector2f A = At + FVector2f(Size.X - 38, 24);
			P.Shape({ A, A + FVector2f(18, 14), A + FVector2f(0, 28) }, Mustard);
			Add(Id, At, Size, [this, Change] { FRaceSetup S = FRaceNet::Get().GetSetup(); Change(S); FRaceNet::Get().ChangeSetup(S); if (Friends) Friends->Setup = S; Sound(TEXT("ui_click"), 3); }, true);
		}
		Y += 85;
	};
	Row("Course", TEXT("Course"), FRaceData::Get().Track(Set.Course).Title, [this](FRaceSetup& S)
	{
		const TArray<FRaceTrackRow>& All = FRaceData::Get().Tracks;
		const auto MayRace = [this](FName Course) { return IsRaceThere(Course) && FRaceClub::IsCourseOpen(Me(), Course); };
		const int32 Is = All.IndexOfByPredicate([&S](const FRaceTrackRow& T) { return T.Name == S.Course; });
		for (int32 i = 1; i <= All.Num(); ++i) if (const FName N = All[(Is + i) % All.Num()].Name; MayRace(N)) { S.Course = N; return; }
	});
	Row("Chasers", TEXT("Tank Chasers"), FString::FromInt(Chasers), [Most = FRaceNet::Most - People.Num()](FRaceSetup& S) { S.Rivals = Most > 0 ? (FMath::Min(S.Rivals, Most) + 1) % (Most + 1) : 0; });
	Row("Fair", TEXT("Cars"), Set.bFullCar ? TEXT("All fully upgraded") : TEXT("As in your garage"), [](FRaceSetup& S) { S.bFullCar = !S.bFullCar; });

	Row("Rule", TEXT("Rules"), Set.Rules().Title, [](FRaceSetup& S)
	{
		const TArray<const FRaceRuleRow*> All = FRaceNet::Rules();
		const int32 Is = All.IndexOfByPredicate([&S](const FRaceRuleRow* X) { return X->Name == S.Rule; });
		if (!All.IsEmpty()) S.Rule = All[(Is + 1) % All.Num()]->Name;
	});

	int32 Waiting = 0;
	FString For;
	for (const FRacePerson& X : People) if (X.Slot != Net.GetHost() && !X.bReady) { ++Waiting; For = X.Name; }
	const FRacePerson* Self = Net.Person(Net.GetMe());
	FString Says;
	if (Net.GetState() == EState::Loading) Says = TEXT("Here we go!");
	else if (Net.IsWaitingForNext()) Says = TEXT("The others are racing. You're in the next one.");
	else if (People.Num() < 2) Says = TEXT("Waiting for the first friend.");
	else if (bHost) Says = Waiting == 0 ? FString(TEXT("Everybody is ready.")) : Waiting == 1 ? FString::Printf(TEXT("Waiting for %s."), *For) : FString::Printf(TEXT("%d aren't ready yet."), Waiting);
	else Says = Self && Self->bReady ? TEXT("The host starts the race.") : TEXT("Tell the host that you're ready.");
	P.Wrapped(Says, { X1 + 45, Y + 8 }, Right - 90, EFont::Bold, 30, Cream, 1.2f, EAlign::Center);

	Button(P, "Dress", EPlate::Teal, { X1 + 34, Top + 592 }, { Right - 68, 92 }, TEXT("Driver and car"), 36, [this, bStill]
	{
		if (!bStill) return;
		FRaceNet::Get().SetReady(false);
		Sound(TEXT("ui_click"), 3);
		Pick = Me().Loadout();
		Racing = FRaceNet::Get().GetSetup().Course;
		Open(EMenu::Ride);
	});
	const FVector2f Big(X1 + 34, Top + 704), BigSize(Right - 68, 104);
	if (Net.IsHost())
	{
		const bool bGo = bStill && People.Num() > 1 && Waiting == 0;
		Button(P, "Ready", bGo ? EPlate::Mustard : EPlate::Off, Big, BigSize, TEXT("Start the race"), 42, [this, bGo] { if (!bGo) { Shake("Ready"); return; } Sound(TEXT("ui_click"), 3); FRaceNet::Get().Start(); });
	}
	else
	{
		const bool bIs = Self && Self->bReady;
		Button(P, "Ready", bIs ? EPlate::Cream : EPlate::Mustard, Big, BigSize, bIs ? TEXT("Not ready after all") : TEXT("I'm ready"), 42, [this, bIs] { Sound(TEXT("ui_click"), 3); FRaceNet::Get().SetReady(!bIs); });
	}
}
