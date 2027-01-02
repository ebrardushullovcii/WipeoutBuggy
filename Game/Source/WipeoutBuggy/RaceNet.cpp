#include "RaceNet.h"
#include "CarModels.h"
#include "GameData.h"
#include "RaceBonuses.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceRival.h"
#include "BuggyPawn.h"
#include "ShaderPrep.h"
#include "Misc/CoreDelegates.h"
#include <random>

namespace
{
	constexpr uint8 RaceMagic = 0xB6;
	enum EKind : uint8 { KHello = 1, KNo, KData };
	/** Everything about times goes as tenths of a millisecond, in 32 bits. It starts over after five days, and a computer can be on for longer. So only the distance between two times means something. */
	uint32 Tenths(double Seconds) { return uint32(uint64(int64(FMath::FloorToDouble(Seconds * 10000.)))); }
	double Since32(uint32 Now, uint32 Then) { return int32(Now - Then) * 0.0001; }
	/** The same distance without the rounds of five days that may be in it. */
	double Fold(double Seconds) { constexpr double Round = 429496.7296; return Seconds - Round * FMath::FloorToDouble(Seconds / Round + 0.5); }
	/** The race's clock begins below zero. */
	constexpr double ClockBias = 1000.;
	enum EFlag : uint32 { FBoost = 1, FDrift = 2, FDown = 4, FFall = 8, FGhost = 16, FMercy = 32, FHold = 64, FSpin = 128 };
	/** A number nobody can guess, and never zero. Not from FGuid: on Linux that one begins with the time, so two games that open together got the same. */
	uint32 Secret() { static std::random_device Dice; return Dice() | 1; }
	float RaceWord(const TCHAR* Key) { return FRaceData::Get().Rule(Key); }

	FString Clean(const FString& Name)
	{
		FString S = Name.Left(16).TrimStartAndEnd();
		return S.IsEmpty() ? FString(TEXT("Somebody")) : S;
	}
	/** Only cars, drivers and parts this game knows. */
	void Write(FRaceWriter& W, const FRacePerson& P)
	{
		W.U8(P.Slot); W.Text(P.Name, 16); W.Text(P.Address, 120); W.Name(P.Car); W.Name(P.Driver); W.U32(P.Key); W.U8(P.bReady);
		W.U8(FMath::Min(P.Levels.Num(), 24));
		int32 Left = 24;
		for (const TPair<FName, int32>& L : P.Levels) if (Left-- > 0) { W.Name(L.Key); W.U8(L.Value); }
	}
	void Read(FRaceReader& In, FRacePerson& P)
	{
		P.Slot = In.U8(); P.Name = Clean(In.Text(16)); P.Address = In.Text(120); P.Car = In.Name(); P.Driver = In.Name(); P.Key = In.U32(); P.bReady = In.U8() != 0;
		P.Levels.Reset();
		const TMap<FName, int32>& Full = FCarModel::Levels(2);
		for (int32 i = int32(In.U8()); i > 0 && !In.bBad; --i)
		{
			const FName Part = In.Name(); const int32 L = In.U8();
			if (const int32* Top = Full.Find(Part)) P.Levels.Add(Part, FMath::Clamp(L, 0, *Top));
		}
		P.Car = FCarModel::Of(P.Car).Name;
		if (!FGameData::Get().Table("drivers").Find(P.Driver)) P.Driver = "NanaNitro";
		if (P.Slot < 0 || P.Slot >= FRaceNet::Most) In.bBad = true;
	}
	void Write(FRaceWriter& W, const FRaceSetup& S) { W.Text(S.ToText(), 200); }
}

FRaceNet& FRaceNet::Get()
{
	// Never destroyed, and it leaves before the engine closes the network.
	static FRaceNet& One = *new FRaceNet;
	static const FDelegateHandle AtTheEnd = FCoreDelegates::OnPreExit.AddLambda([] { One.Leave(); });
	return One;
}

TArray<uint8> FRaceNet::No(const FString& Why) { FRaceWriter W; W.U8(RaceMagic); W.U8(Version); W.U8(KNo); W.Text(Why, 80); return W.B; }
bool FRaceNet::IsHello(const TArray<uint8>& B) { return B.Num() > 3 && B[0] == RaceMagic && B[2] == KHello; }

FRaceSetup FRaceNet::Usual() { FRaceSetup S; S.Rivals = 4; S.Seed = 1; S.bFullCar = true; return S; }

TArray<const FRaceRuleRow*> FRaceNet::Rules()
{
	TArray<const FRaceRuleRow*> Out;
	for (const FRaceRuleRow& X : FRaceRuleRow::All()) if (X.Rivals == 7) Out.Add(&X); // the others are for one rival or none
	return Out;
}

FRaceSetup FRaceNet::Settled(FRaceSetup S)
{
	S.bLong = S.bLong && FRaceFeel::bFast && FRaceFeel::HasLong(S.Course);
	S.Seed = FMath::Max(S.Seed, 1);
	if (!S.FixedCar.IsNone()) S.bFullCar = true;
	return S;
}

bool FRaceNet::HearSetup(FRaceReader& In)
{
	const FString Said = In.Text(200);
	if (!In.bBad && FRaceSetup::FromText(Said, Setup)) return true;
	UE_LOG(LogTemp, Warning, TEXT("Race with friends: this race can't be read here: %s%s"), *Said, In.bBad ? TEXT(", and the packet is too short") : TEXT(""));
	In.bBad = true;
	Leave(TEXT("The host has another version of the game."));
	return false;
}

// ---------------------------------------------------------------- coming and going

void FRaceNet::Reset()
{
	if (Link) Link->Stop();
	Link.Reset();
	People.Reset(); Talks.Reset(); Roster.Reset(); Back.Reset(); Pending.Reset();
	Me = -1; HostSlot = 0; Thrown = 0;
	Code.Reset();
	Session = Hello = 0;
	GoAt = Ahead = Later = NextGo = AgainAt = 0.;
	bClock = bLater = bRaceOn = bGo = bNextGo = false;
	bAdrift = true;
	State = EState::Off;
	if (Ticker.IsValid()) { FTSTicker::GetCoreTicker().RemoveTicker(Ticker); Ticker.Reset(); }
}

void FRaceNet::Fail(const FString& Why)
{
	bStranded = State == EState::Loading || State == EState::Racing;
	Reset();
	Problem = Why;
}

void FRaceNet::Begin(TSharedRef<IRaceLink> Over, const FRacePerson& Who)
{
	Leave();
	bStranded = false;
	Problem.Reset();
	Counts = FCount();
	Link = Over;
	Mine = Who;
	Mine.Name = Clean(Who.Name);
	Since = Link->Now();
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([this](float) { if (Ticked != GFrameCounter) Tick(); return true; }));
}

void FRaceNet::Host(TSharedRef<IRaceLink> Over, const FRacePerson& Who, const FRaceSetup& Race)
{
	Begin(Over, Who);
	Setup = Settled(Race);
	State = EState::Opening;
	Link->Host();
}

void FRaceNet::Join(TSharedRef<IRaceLink> Over, const FRacePerson& Who, const FString& With)
{
	Begin(Over, Who);
	Hello = Secret();
	HelloAt = 0.;
	State = EState::Joining;
	Link->Join(With);
}

void FRaceNet::Leave(const FString& Why)
{
	if (State == EState::Off) return;
	if (Me >= 0)
	{
		// Three times, because nobody is left to ask whether it came through.
		TellAll(News(ENews::Bye));
		Flush();
	}
	if (Why.IsEmpty()) Reset(); else Fail(Why);
}

void FRaceNet::SetReady(bool bReady)
{
	if (State != EState::Lobby) return;
	for (FRacePerson& P : People) if (P.Slot == Me) P.bReady = bReady;
	if (IsHost()) TellPeople(); else { FRaceWriter W = News(ENews::Ready); W.U8(bReady); Tell(HostSlot, W); }
}

void FRaceNet::Dress(const FRacePerson& To)
{
	Mine.Name = Clean(To.Name); Mine.Car = To.Car; Mine.Driver = To.Driver; Mine.Levels = To.Levels;
	if (State != EState::Lobby) return;
	for (FRacePerson& P : People) if (P.Slot == Me) { P.Name = Mine.Name; P.Car = Mine.Car; P.Driver = Mine.Driver; P.Levels = Mine.Levels; }
	if (IsHost()) { TellPeople(); return; }
	FRacePerson Told = Mine; Told.Slot = Me;
	FRaceWriter W = News(ENews::Dress); Write(W, Told); Tell(HostSlot, W);
}

void FRaceNet::ChangeSetup(const FRaceSetup& Race)
{
	if (!IsHost() || State != EState::Lobby) return;
	Setup = Settled(Race);
	NameApart();
	FRaceWriter W = News(ENews::Setup); Write(W, Setup); TellAll(W);
}

void FRaceNet::Remove(int32 Slot)
{
	if (!IsHost() || State != EState::Lobby || Slot == Me || !Person(Slot)) return;
	FRaceWriter W = News(ENews::Out); W.U8(Slot); TellAll(W);
	Flush();
	Lost(Slot);
}

bool FRaceNet::Start()
{
	if (!IsHost() || State != EState::Lobby) return false;
	FRaceWriter W = News(ENews::Load);
	Write(W, Setup);
	W.U8(People.Num());
	for (const FRacePerson& P : People) W.U8(P.Slot);
	TellAll(W);
	FRaceReader In(W.B); In.U8();
	LoadRace(In);
	return true;
}

void FRaceNet::LoadRace(FRaceReader& In)
{
	if (!HearSetup(In)) return;
	Roster.Reset();
	for (int32 i = FMath::Min(int32(In.U8()), Most); i > 0 && !In.bBad; --i) Roster.AddUnique(In.U8());
	if (In.bBad) return;
	Roster.Sort();
	Back.Reset();
	bRaceOn = true;
	Setup.bLong = Setup.bLong && FRaceFeel::HasLong(Setup.Course);
	for (FRacePerson& P : People) P.bLoaded = P.bReady = false;
	if (!Roster.Contains(Me)) return; // came in later and waits for the next one
	RivalCount = FMath::Clamp(Setup.Rivals, 0, Most - Roster.Num());
	bGo = bNextGo = bLater = false;
	State = EState::Loading;
	Since = Link->Now();
	Busy();
	Pending = FRaceData::Get().Track(Setup.Course).LevelOf(Setup.bLong);
	if (Open) Open(Pending);
}

void FRaceNet::Busy()
{
	if (State == EState::Off || Me < 0) return;
	TellAll(News(ENews::Busy));
	Flush();
}

void FRaceNet::BackToLobby()
{
	if (State != EState::Racing && State != EState::Loading) return;
	State = EState::Lobby;
	bGo = bNextGo = false;
	Pending.Reset();
	if (IsHost()) { bRaceOn = false; TellPeople(); return; }
	if (!bRaceOn || IsOut(Me)) return;
	Back.Add(Me);
	TellAll(News(ENews::Back));
}

float FRaceNet::PingOf(int32 Slot) const { const FTalk* T = Talks.Find(Slot); return T && T->Trip >= 0. ? float(T->Trip * 1000.) : -1.f; }
float FRaceNet::SilenceOf(int32 Slot) const { const FTalk* T = Talks.Find(Slot); return T && Link ? float(Link->Now() - T->Heard) : 0.f; }

// ---------------------------------------------------------------- the wire

void FRaceNet::Tell(int32 Slot, const FRaceWriter& W)
{
	if (Slot == Me) return;
	FTalk* T = Talks.Find(Slot);
	if (!T) return;
	// In pieces that fit beside the cars, or something long would wait for a packet with room for it, and everything after it too.
	constexpr int32 Piece = 300;
	for (int32 At = 0; At < W.B.Num(); At += Piece)
	{
		FTalk::FNews& N = T->Out.AddDefaulted_GetRef();
		N.Id = T->NextOut++; N.bMore = At + Piece < W.B.Num();
		N.Bytes.Append(W.B.GetData() + At, FMath::Min(Piece, W.B.Num() - At));
	}
}

void FRaceNet::TellAll(const FRaceWriter& W) { for (const FRacePerson& P : People) Tell(P.Slot, W); }

void FRaceNet::WritePeople(FRaceWriter& W) const
{
	W.U8(bRaceOn);
	if (bRaceOn) { W.U8(Roster.Num()); for (const int32 Slot : Roster) W.U8(Slot | (Back.Contains(Slot) ? 128 : 0)); }
	W.U8(People.Num());
	for (const FRacePerson& P : People) Write(W, P);
}

void FRaceNet::NameApart()
{
	for (int32 i = 1; i < People.Num(); ++i)
	{
		const FString Plain = People[i].Name;
		for (int32 n = 2; People.ContainsByPredicate([&](const FRacePerson& O) { return &O < &People[i] && O.Name == People[i].Name; }); ++n) People[i].Name = FString::Printf(TEXT("%s %d"), *Plain.Left(14), n);
	}
	if (const FRacePerson* Self = Person(Me); Self && Link) Link->Describe(Self->Name + TEXT(", ") + FRaceData::Get().Track(Setup.Course).Title, People.Num());
}

void FRaceNet::TellPeople() { NameApart(); FRaceWriter W = News(ENews::People); WritePeople(W); TellAll(W); }

int32 FRaceNet::Post(int32 Slot, FTalk& T, const TArray<uint8>& Cars, int32 First)
{
	const FRacePerson* To = Person(Slot);
	const FRacePerson* Self = Person(Me);
	if (!To || !Self || To->Address.IsEmpty()) return T.Out.Num();
	const double Time = Link->Now();
	FRaceWriter W;
	W.U8(RaceMagic); W.U8(Version); W.U8(KData);
	W.U32(Session); W.U8(Me); W.U32(Self->Key);
	W.U16(++T.SeqOut);
	W.U32(Tenths(Time));
	W.U32(T.TheirTime);
	W.U16(uint16(FMath::Clamp(int32((Time - T.TheirTimeAt) * 10000.), 0, 65535)));
	W.U16(T.NextIn - 1);
	// How many pieces of news, and then as many as fit. The cars always go along.
	const int32 At = W.B.Num();
	W.U8(0);
	int32 N = 0;
	for (int32 i = First; i < T.Out.Num(); ++i)
	{
		const FTalk::FNews& M = T.Out[i];
		if (W.B.Num() + M.Bytes.Num() + 4 + Cars.Num() > IRaceLink::MostBytes || N >= 60) break;
		W.U16(M.Id); W.U16(M.Bytes.Num() | (M.bMore ? 0x8000 : 0)); W.B.Append(M.Bytes);
		++N;
	}
	W.B[At] = uint8(N);
	W.B.Append(Cars);
	T.SentAt = Time;
	++Counts.PacketsOut; Counts.BytesOut += W.B.Num();
	Link->Send(To->Address, W.B);
	return First + N;
}

void FRaceNet::Flush()
{
	if (!Link) return;
	static const TArray<uint8> Nothing;
	// Three times, because nobody is there afterwards to say it again.
	for (int32 i = 0; i < 3; ++i) for (TPair<int32, FTalk>& T : Talks)
	{
		int32 At = 0;
		for (int32 n = 0; n < 12; ++n) { At = Post(T.Key, T.Value, Nothing, At); if (At >= T.Value.Out.Num()) break; }
	}
	Link->Tick();
}

void FRaceNet::Speak(bool bCars)
{
	FRaceWriter Cars;
	if (ARaceDirector* Race = bCars ? Racing.Get() : nullptr; Race && bGo && bLater)
	{
		const double Time = Link->Now();
		const bool bRivals = Time >= NextRivals;
		if (bRivals) NextRivals = FMath::Max(NextRivals + 1. / FMath::Max(RivalRate, 1.f), Time - 0.05);
		WriteCars(*Race, Cars, bRivals);
	}
	for (TPair<int32, FTalk>& T : Talks) Post(T.Key, T.Value, Cars.B);
}

void FRaceNet::Listen()
{
	FString From;
	TArray<uint8> Bytes;
	for (int32 i = 0; i < 2000 && Link && Link->Receive(From, Bytes); ++i) { ++Counts.PacketsIn; Counts.BytesIn += Bytes.Num(); Hear(From, Bytes); }
}

void FRaceNet::Hear(const FString& From, const TArray<uint8>& Bytes)
{
	FRaceReader In(Bytes);
	if (In.U8() != RaceMagic) return;
	const uint32 Theirs = In.U8(), Kind = In.U8();
	if (In.bBad) return;
	if (Theirs != Version)
	{
		// Somebody with another version of the game: say so, in the only part that never changes.
		if (Kind == KHello && IsHost()) Link->Send(From, No(TEXT("You and the host have different versions of the game.")));
		if (Kind == KNo && State == EState::Joining) Fail(TEXT("You and the host have different versions of the game."));
		return;
	}
	if (Kind == KHello) { if (IsHost() && Session) HearHello(From, In); return; }
	if (Kind == KNo) { if (State == EState::Joining && From == Link->HostAddress()) { const FString Why = In.Text(80); Fail(Why); } return; }
	if (Kind != KData) return;

	const uint32 Which = In.U32(); const int32 Slot = In.U8(); const uint32 Key = In.U32();
	if (In.bBad) return;
	if (State == EState::Joining)
	{
		// The first word from the host. Everything else follows from the welcome inside.
		if (From != Link->HostAddress() || Slot < 0 || Slot >= Most) return;
		// If they have opened another race since, that one counts.
		if (Which != Session || !Talks.Contains(Slot)) { Talks.Reset(); Session = Which; HostSlot = Slot; FRacePerson H; H.Slot = Slot; H.Address = From; H.Key = Key; People = { H }; Talks.Add(Slot).Heard = Link->Now(); }
	}
	FRacePerson* Who = People.FindByPredicate([Slot](const FRacePerson& P) { return P.Slot == Slot; });
	FTalk* T = Talks.Find(Slot);
	if (Which != Session || !Who || !T || Who->Key != Key) { ++Counts.Refused; return; }
	// Nobody speaks for somebody else.
	if (From != Who->Address && People.ContainsByPredicate([&](const FRacePerson& O) { return O.Slot != Slot && O.Address == From; })) { ++Counts.Refused; return; }
	// People's addresses can look different from here than from the host.
	Who->Address = From;

	const double Time = Link->Now();
	const uint16 Seq = uint16(In.U16());
	const bool bNewer = !T->bAny || int16(Seq - T->SeqIn) > 0;
	const uint32 Sent = In.U32(), Echo = In.U32(); const double Held = In.U16() * 0.0001; const uint16 Got = uint16(In.U16());
	if (In.bBad) return;
	if (T->BusyAt > 0. && Time - T->BusyAt > 3.) T->BusyAt = 0.; // they're back
	T->Heard = Time;
	if (bNewer)
	{
		T->bAny = true;
		T->SeqIn = Seq;
		T->TheirTime = Sent; T->TheirTimeAt = Time;
		if (Echo && Held < 6.5)
		{
			// The quickest round trips of the last seconds say the most about the clocks, because nothing stood in their way.
			const double Trip = FMath::Max(Since32(Tenths(Time), Echo) - Held, 0.);
			if (Trip < 5.)
			{
				const double Is = Since32(Sent, Tenths(Time)) + Trip * 0.5;
				T->Pings.Add({ Time, Trip, T->Trip < 0. ? Is : T->Ahead + Fold(Is - T->Ahead) });
				T->Trip = T->Trip < 0. ? Trip : FMath::Lerp(T->Trip, Trip, 0.05);
				T->Pings.RemoveAll([Time](const FTalk::FPing& P) { return Time - P.At > 4.; });
				TArray<FTalk::FPing> Best = T->Pings;
				Best.Sort([](const FTalk::FPing& A, const FTalk::FPing& B) { return A.Trip < B.Trip; });
				// The middle ones of those, so that a broken packet can't turn the clock.
				const int32 Of = FMath::Min(FMath::Max(Best.Num() / 4, 5), Best.Num());
				Best.SetNum(Of);
				Best.Sort([](const FTalk::FPing& A, const FTalk::FPing& B) { return A.Ahead < B.Ahead; });
				const int32 Side = Of / 3;
				double Sum = 0.; for (int32 i = Side; i < Of - Side; ++i) Sum += Best[i].Ahead;
				T->Ahead = Sum / (Of - 2 * Side);
			}
		}
		T->Out.RemoveAll([Got](const FTalk::FNews& M) { return int16(Got - M.Id) >= 0; });
	}
	for (int32 N = In.U8(); N > 0 && !In.bBad; --N)
	{
		const uint16 Id = uint16(In.U16()); const uint32 Packed = In.U16(); const int32 Long = Packed & 0x7fff;
		if (In.bBad || Long > In.Left()) return;
		const uint8* Piece = In.P + In.At;
		In.At += Long;
		if (Id != T->NextIn) continue;
		++T->NextIn;
		if (!T->bSkip) T->Part.Append(Piece, Long);
		if (T->Part.Num() > 16000) { T->Part.Reset(); T->bSkip = true; }
		if (Packed & 0x8000) continue;
		if (T->bSkip) { T->bSkip = false; continue; }
		const TArray<uint8> Whole = MoveTemp(T->Part);
		T->Part.Reset();
		FRaceReader One(Whole);
		HearNews(Slot, One);
		T = Talks.Find(Slot); // it may have been a goodbye
		if (!T || State == EState::Off) return;
	}
	if (bNewer && In.Left() > 0 && State == EState::Racing) HearCars(Slot, In);
}

void FRaceNet::HearHello(const FString& From, FRaceReader& In)
{
	const uint32 Which = In.U32();
	FRacePerson P;
	Read(In, P);
	if (In.bBad || Which == 0) return;
	if (People.ContainsByPredicate([&](const FRacePerson& O) { return O.Key == Which; })) return; // knows already, the answer is on its way
	// The same one again with a new start: the one from before is gone.
	if (const FRacePerson* Before = People.FindByPredicate([&](const FRacePerson& O) { return O.Slot != Me && O.Address == From; })) Lost(Before->Slot);
	// A place from a race that still runs belongs to the car in it.
	P.Slot = 0;
	while (Person(P.Slot) || (bRaceOn && Roster.Contains(P.Slot))) ++P.Slot;
	if (P.Slot >= Most) { Link->Send(From, No(People.Num() >= Most ? TEXT("That race is full.") : TEXT("Every place is taken until this race is over. Try again then."))); return; }
	P.Address = From;
	P.Key = Which;
	P.bReady = false;
	People.Add(P);
	People.Sort([](const FRacePerson& A, const FRacePerson& B) { return A.Slot < B.Slot; });
	Talks.Add(P.Slot).Heard = Link->Now();
	FRaceWriter W = News(ENews::Welcome);
	W.U8(P.Slot);
	W.Text(Code, 16);
	Write(W, Setup);
	NameApart();
	WritePeople(W);
	Tell(P.Slot, W);
	TellPeople();
}

int32 FRaceNet::NextHost() const
{
	int32 Best = -1;
	for (const bool bDrives : { true, false })
	{
		for (const FRacePerson& P : People) if (!bDrives || (bRaceOn && !IsOut(P.Slot))) Best = Best < 0 ? P.Slot : FMath::Min(Best, P.Slot);
		if (Best >= 0) break;
	}
	return Best;
}

void FRaceNet::Lost(int32 Slot)
{
	if (!Person(Slot) || Slot == Me) return;
	const bool bWasHost = Slot == HostSlot;
	People.RemoveAll([Slot](const FRacePerson& P) { return P.Slot == Slot; });
	Talks.Remove(Slot);
	if (State == EState::Joining || (bWasHost && People.IsEmpty())) { Fail(TEXT("The host is gone.")); return; }
	if (bWasHost)
	{
		HostSlot = NextHost();
		// From here on the clocks follow the new one, and GO moves along so that nothing jumps. See Tick for the others.
		bAdrift = !IsHost(); bNextGo = bClock = false;
		if (IsHost())
		{
			GoAt -= Ahead; Ahead = 0.;
			Link->TakeOver(Code);
			for (FRacePerson& P : People) if (P.Slot == Me) P.bReady = false;
			AgainAt = Link->Now() + 2.;
			TellGo();
		}
	}
	if (bRaceOn && !People.ContainsByPredicate([this](const FRacePerson& P) { return !IsOut(P.Slot); })) bRaceOn = false;
	if (ARaceDirector* Race = Racing.Get()) TakeOver(*Race, Slot);
	if (IsHost()) TellPeople();
}

void FRaceNet::Tick()
{
	Ticked = GFrameCounter;
	if (State == EState::Off || !Link) return;
	Link->Tick();
	const double Time = Link->Now();
	if (Link->State() == IRaceLink::EState::Failed) { Fail(Link->Problem()); return; }
	if (State == EState::Opening)
	{
		if (Link->State() != IRaceLink::EState::Open) return;
		Me = HostSlot = 0;
		Mine.Slot = 0; Mine.Key = Secret(); Mine.Address = TEXT("host");
		Session = Secret();
		People = { Mine };
		Code = Link->GetCode();
		State = EState::Lobby;
		NameApart();
	}
	if (State == EState::Joining && Link->State() == IRaceLink::EState::Open && Time >= HelloAt)
	{
		HelloAt = Time + 0.4;
		FRaceWriter W; W.U8(RaceMagic); W.U8(Version); W.U8(KHello); W.U32(Hello);
		FRacePerson P = Mine; P.Slot = 0; P.Address.Reset(); Write(W, P);
		Link->Send(Link->HostAddress(), W.B);
	}
	if (State == EState::Joining && Time - Since > 12.) { Fail(TEXT("Nobody answered. Is the code right, and is the race still open?")); return; }
	Listen();
	if (State == EState::Off) return;
	// Somebody who loads a level may say nothing for a while.
	const double Patience = State == EState::Loading || (State == EState::Racing && !bGo) ? 90. : FMath::Max(Silence, 1.f);
	TArray<int32> Gone;
	for (const TPair<int32, FTalk>& T : Talks) if (Time - T.Value.Heard > (T.Value.BusyAt > 0. ? 90. : Patience)) Gone.Add(T.Key);
	for (const int32 Slot : Gone) { Lost(Slot); if (State == EState::Off) return; }
	if (const FTalk* T = Talks.Find(HostSlot); T && T->Trip >= 0.)
	{
		if (bAdrift)
		{
			if (bNextGo) { GoAt = NextGo; bGo = true; } else GoAt += T->Ahead - Ahead;
			Ahead = T->Ahead;
			bAdrift = bNextGo = false;
		}
		// The clock must not twitch with every packet, so it follows slowly once it runs.
		if (!bClock || FMath::Abs(T->Ahead - Ahead) > 0.1) { Ahead = T->Ahead; bClock = T->Pings.Num() > 3; } else Ahead += (T->Ahead - Ahead) * 0.02;
	}
	else if (IsHost()) { Ahead = 0.; bAdrift = false; }
	if (AgainAt > 0. && Time >= AgainAt) { AgainAt = 0.; if (IsHost()) { TellPeople(); TellGo(); } }
	if (!Racing.IsValid() && Time >= NextCars) { NextCars = Time + 0.1; Speak(false); }
}

void FRaceNet::TellGo()
{
	if (!bGo || !IsHost()) return;
	FRaceWriter W = News(ENews::Go); W.U32(Tenths(GoAt)); TellAll(W);
}

double FRaceNet::RaceTime() const { return Fold(Shared() - GoAt); }

// ---------------------------------------------------------------- news

void FRaceNet::HearNews(int32 From, FRaceReader& In)
{
	const ENews What = ENews(In.U8());
	if (In.bBad) return;
	const bool bFromHost = From == HostSlot;
	FRacePerson* Who = People.FindByPredicate([From](const FRacePerson& P) { return P.Slot == From; });
	const auto TakePeople = [&]
	{
		TArray<FRacePerson> Now;
		const bool bRace = In.U8() != 0;
		TArray<int32> Start, Home;
		if (bRace) for (int32 N = In.U8(); N > 0 && !In.bBad; --N) { const int32 S = In.U8(); Start.AddUnique(S & 127); if (S & 128) Home.AddUnique(S & 127); }
		for (int32 N = In.U8(); N > 0 && !In.bBad; --N) { FRacePerson P; Read(In, P); if (Now.Num() < Most) Now.Add(P); else In.bBad = true; }
		if (In.bBad) return;
		bRaceOn = bRace;
		if (bRace) { Roster = Start; Back = Home; if (State == EState::Lobby && !IsOut(Me)) Back.Add(Me); }
		TArray<int32> Left;
		for (const FRacePerson& P : People) if (P.Slot != Me && !Now.ContainsByPredicate([&](const FRacePerson& O) { return O.Slot == P.Slot && O.Key == P.Key; })) Left.Add(P.Slot);
		for (const int32 Slot : Left) if (Slot != From) Lost(Slot);
		for (FRacePerson& P : Now)
		{
			FRacePerson* Old = People.FindByPredicate([&](const FRacePerson& O) { return O.Slot == P.Slot; });
			if (Old)
			{
				// An address that already works beats one that only the host sees.
				if (P.Slot == From || (Talks.Contains(P.Slot) && Talks[P.Slot].bAny)) P.Address = Old->Address;
				P.bLoaded = Old->bLoaded;
				*Old = P;
			}
			else { People.Add(P); if (P.Slot != Me) Talks.Add(P.Slot).Heard = Link->Now(); }
		}
		People.Sort([](const FRacePerson& A, const FRacePerson& B) { return A.Slot < B.Slot; });
	};
	ARaceDirector* Race = Racing.Get();
	const auto Racer = [&](int32 Id) -> FRacer* { return Race && Race->Racers.IsValidIndex(Id) ? &Race->Racers[Id] : nullptr; };
	switch (What)
	{
	case ENews::Welcome:
	{
		if (!bFromHost || State != EState::Joining) return;
		Me = In.U8();
		Code = In.Text(16);
		if (!HearSetup(In)) return;
		if (Me == From || Me < 0 || Me >= Most) { In.bBad = true; return; }
		State = EState::Lobby;
		TakePeople();
		if (In.bBad || !Person(Me)) Fail(TEXT("The host answered something this game doesn't understand."));
		return;
	}
	case ENews::People: if (bFromHost) TakePeople(); return;
	case ENews::Ready: if (IsHost() && Who && State == EState::Lobby) { const bool bIs = In.U8() != 0; if (In.bBad || Who->bReady == bIs) return; Who->bReady = bIs; TellPeople(); } return;
	case ENews::Dress:
		if (IsHost() && Who && State == EState::Lobby)
		{
			FRacePerson P; Read(In, P);
			if (!In.bBad) { Who->Name = P.Name; Who->Car = P.Car; Who->Driver = P.Driver; Who->Levels = P.Levels; TellPeople(); }
		}
		return;
	case ENews::Setup: if (bFromHost && State == EState::Lobby) HearSetup(In); return;
	case ENews::Load: if (bFromHost) LoadRace(In); return;
	case ENews::Loaded: if (Who) Who->bLoaded = true; return;
	case ENews::Go:
	{
		const double At = In.U32() * 0.0001;
		if (!bFromHost || In.bBad || (State != EState::Racing && State != EState::Loading)) return;
		// On a clock we don't know yet it says nothing.
		if (bAdrift) { NextGo = At; bNextGo = true; } else { GoAt = At; bGo = true; }
		return;
	}
	case ENews::Bye: Lost(From); return;
	case ENews::Back: if (bRaceOn && !IsOut(From)) Back.Add(From); return;
	case ENews::Out:
	{
		const int32 Slot = In.U8();
		if (!bFromHost) return;
		if (Slot == Me) Fail(TEXT("The host has taken you out of the race.")); else Lost(Slot);
		return;
	}
	case ENews::Busy: if (FTalk* T = Talks.Find(From)) T->BusyAt = Link->Now(); return;
	default: break;
	}

	// ---- Everything from here on belongs to a race that's running
	if (!Race || In.bBad) return;
	switch (What)
	{
	case ENews::Ram: case ENews::Stomp:
	{
		FRacer* By = Racer(In.U8()); FRacer* To = Racer(In.U8());
		float Damage = 20.f, Spin = 1.1f; FVector Push(0, 0, 50), Point; FName Points = "Stomp";
		if (What == ENews::Ram) { Damage = FMath::Clamp(In.F32(), 0.f, 200.f); Spin = FMath::Clamp(In.F32(), 0.f, 2.f); Push = In.Vector(10.).GetClampedToMaxSize(2000.); Points = In.Name(); Point = In.Place(); }
		// Cars that touch are close, even with a slow connection between them.
		if (In.bBad || !By || !To || By == To || OwnerOf(*By) != From || OwnerOf(*To) != Me || FVector::DistSquared(By->Pos, To->Pos) > FMath::Square(3000.)) { ++Counts.Refused; return; }
		++Counts.RamsHeard;
		if (What == ENews::Stomp && !To->IsHuman()) Damage = 200.f;
		if (What == ENews::Ram && To->bPlayer) Damage *= Race->Bonuses.RamTaken;
		if (Points != "Ram" && Points != "Stomp") Points = NAME_None;
		int32 Count = 0;
		Race->Bumped.Add(FMath::Min(By->Id, To->Id) * 16 + FMath::Max(By->Id, To->Id), Race->Clock);
		if (Race->Hit(*To, By->Id, Damage, Push, Spin, Points, Count)) { ++To->Rammed; ++Counts.RamsCounted; if (!Point.IsZero()) Race->RamSparks(*By, *To, Point, float(Push.Size()) * 0.01f); }
		return;
	}
	case ENews::Hurt:
	{
		FRacer* V = Racer(In.U8()); const int32 By = In.I8(); const FName Points = In.Name(); const bool bOut = In.U8() != 0; const float When = In.F32();
		if (In.bBad || !V || OwnerOf(*V) != From) { ++Counts.Refused; return; }
		V->HitBy = By; V->HitAge = FMath::Clamp(Race->Clock - When, 0.f, 1.f); ++V->HitsTaken;
		if (bOut) ++V->Wipeouts;
		if (FRacer* Mine2 = Racer(By); Mine2 && !Mine2->bAway) Race->Scored(*Mine2, *V, Points, bOut, 1);
		return;
	}
	case ENews::Item:
	{
		FRaceThing T;
		T.Id = int32(In.U32()); T.Kind = ERaceItem(In.U8()); T.Owner = In.U8(); T.Target = In.I8(); T.Cut = In.I8();
		T.From = In.Place(); T.To = In.Place(); T.Pos = In.Place(); T.S = In.F32(); T.U = In.F32(); T.Life = FMath::Clamp(In.F32(), 0.05f, 200.f);
		T.S = FMath::Clamp(T.S, -1000.f, 100000.f); T.U = FMath::Clamp(T.U, -500.f, 500.f);
		const float When = In.F32();
		FRacer* By = Racer(T.Owner);
		if (In.bBad || !By || OwnerOf(*By) != From || T.Kind <= ERaceItem::None || T.Kind > ERaceItem::Gull || (T.Target >= 0 && !Racer(T.Target)) || Race->Things.Num() > 200) { ++Counts.Refused; return; }
		if (T.Kind == ERaceItem::Gull && T.Target < 0) return;
		if (T.Cut >= 0 && !Race->Track->Cuts.IsValidIndex(T.Cut)) T.Cut = -1;
		T.Age = FMath::Clamp(Race->Clock - When, 0.f, 1.f);
		if (T.Kind == ERaceItem::Wave) T.S += FRaceData::Get().Items[int32(T.Kind)].Speed * T.Age;
		Race->ThrowIn(T);
		return;
	}
	case ENews::Box:
	{
		const int32 i = In.U8(); FRacer* By = Racer(In.U8()); const float When = In.F32();
		if (In.bBad || !By || OwnerOf(*By) != From || !Race->Boxes.IsValidIndex(i)) { ++Counts.Refused; return; }
		Race->EmptyBox(i, FMath::Clamp(Race->Clock - When, 0.f, 1.f));
		return;
	}
	case ENews::Bridge:
	{
		const int32 i = In.U8(); FRacer* By = Racer(In.U8()); const float When = In.F32();
		if (In.bBad || !By || OwnerOf(*By) != From || !Race->Bridges.IsValidIndex(i)) { ++Counts.Refused; return; }
		Race->CutBridge(i, By->Id, FMath::Clamp(Race->Clock - When, 0.f, 1.f));
		return;
	}
	case ENews::Gone:
	{
		const int32 Id = int32(In.U32());
		if (In.bBad) return;
		if (FRaceThing* T = Race->Things.FindByPredicate([Id](const FRaceThing& X) { return X.Id == Id; }); T && T->Kind == ERaceItem::Banana) Race->Slipped(*T);
		return;
	}
	case ENews::Loot:
	{
		const int32 Id = int32(In.U32()); const int32 Loot = FMath::Clamp(int32(In.U8()), 0, 4);
		if (In.bBad) return;
		if (FRaceThing* T = Race->Things.FindByPredicate([Id](const FRaceThing& X) { return X.Id == Id; }); T && T->Kind == ERaceItem::Gull && !T->bLooted && Racer(T->Target) && OwnerOf(*Racer(T->Target)) == From) Race->Looted(*T, Loot);
		return;
	}
	case ENews::Finish:
	{
		FRacer* X = Racer(In.U8()); const float Time = In.F32();
		if (In.bBad || !X || OwnerOf(*X) != From || X->bFinished || X->bGone || Race->Clock < 1.f) { ++Counts.Refused; return; }
		X->bFinished = true;
		X->Time = FMath::Clamp(Time, 1.f, Race->Clock + 1.f);
		if (Race->FirstFinish < 0.f) Race->FirstFinish = X->Time;
		if (X->Rival) X->Rival->SetGhost(true);
		return;
	}
	case ENews::Swim:
	{
		FRacer* X = Racer(In.U8());
		if (bFromHost && !In.bBad && X && !X->bFinished && !X->bGone) { Race->TakeOut(*X); Race->LastOneHome(); }
		return;
	}
	default: return;
	}
}

// ---------------------------------------------------------------- in the race

void FRaceNet::Enter(ARaceDirector& Race)
{
	Racing = &Race;
	State = EState::Racing;
	Pending.Reset();
	Thrown = 0;
	bLater = false;
}

void FRaceNet::Exit(const ARaceDirector& Race)
{
	if (Racing.Get() != &Race) return;
	Racing.Reset();
	if (State == EState::Racing) BackToLobby(); // while it loads the next one, nothing changes
}

TMap<FName, int32> FRaceNet::MyLevels() const { return Setup.bFullCar ? FCarModel::Levels(2) : Mine.Levels; }

void FRaceNet::FillGrid(ARaceDirector& Race)
{
	int32 Spot = RivalCount;
	for (FRacer& X : Race.Racers) { X.bAway = !IsHost(); if (X.Rival) { X.Rival->StartTape(); X.Rival->bMirror = X.bAway; } }
	for (const int32 Slot : Roster)
	{
		++Spot;
		if (Slot == Me)
		{
			if (FRacer* X = Race.AddPlayer(Spot)) { X->Slot = Me; X->Car->StartTape(); }
			continue;
		}
		const FRacePerson* P = Person(Slot);
		FRacePerson Gone; Gone.Slot = Slot; Gone.Name = TEXT("Somebody");
		if (!P) P = &Gone;
		const FTransform At = Race.Track->Grid.IsValidIndex(Spot - 1) ? Race.Track->Grid[Spot - 1] : FTransform::Identity;
		FActorSpawnParameters Spawn;
		Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		ARaceRival* A = Race.GetWorld()->SpawnActor<ARaceRival>(ARaceRival::StaticClass(), At.GetLocation() + FVector(0, 0, 120), At.Rotator(), Spawn);
		const FCarModel& Shape = FCarModel::Of(CarOf(*P));
		FCarInfo Info = FGameData::Get().Car(Shape.Name, Setup.bFullCar ? FCarModel::Levels(2) : P->Levels);
		FName Pick; FRandomStream NoDice(1);
		FRaceBonuses::Apply(Info, P->Driver, Pick, NoDice);
		FRaceFeel::Lift(Info);

		FRacer& X = Race.Racers.AddDefaulted_GetRef();
		X.Id = Race.Racers.Num() - 1;
		X.Slot = Slot;
		X.Rival = A;
		X.Row.Name = P->Driver; X.Row.Title = P->Name; X.Row.Grid = Spot;
		// For the brain that takes over if they leave.
		X.Row.Pace = 1.f; X.Row.Fight = 0.3f; X.Row.Brave = 0.4f; X.Row.Slips = 1.4f; X.Row.ItemWait = 2.f; X.Row.Tricks = 0.3f;
		X.Type.Name = "Buggy"; X.Type.Mass = Shape.Mass; X.Type.Toughness = Info.Health; X.Type.RamPower = 1.f; X.Type.RamDamage = 10.f;
		A->Setup(X.Row, X.Type);
		A->BeCar(Shape, P->Driver, [&Info](UBuggyTuning& T) { Info.Drive(T); FRaceFeel::MakeFaster(T); FRaceData::Get().Steady(T, Info.Name); });
		A->StartTape();
		A->bMirror = true;
		X.bAway = true;
		Race.Rivals.Add(A);
		A->OnTouch.BindUObject(&Race, &ARaceDirector::Touch);
		if (P == &Gone) { X.bLeft = true; X.bAway = !IsHost(); A->bMirror = X.bAway; }
	}
}

bool FRaceNet::EverybodyLoaded() const
{
	for (const FRacePerson& P : People) if (Roster.Contains(P.Slot) && !P.bLoaded) return false;
	return true;
}

void FRaceNet::Before(ARaceDirector& Race, float& Dt)
{
	if (Ticked != GFrameCounter) Tick();
	if (State != EState::Racing || Racing.Get() != &Race) return;
	FRacePerson* Self = People.FindByPredicate([this](const FRacePerson& P) { return P.Slot == Me; });
	if (Self && !Self->bLoaded && !FShaderPrep::HoldsRace()) { Self->bLoaded = true; TellAll(News(ENews::Loaded)); }
	const double Count = RaceWord(TEXT("CountSeconds")) + 0.7;
	if (!bGo && IsHost() && EverybodyLoaded())
	{
		GoAt = Link->Now() + Count + 0.3;
		bGo = true;
		TellGo();
	}
	if (!bGo) return;
	// Dt is still to be added to the race's clock, and the real time has already passed.
	const double Wrong = RaceTime() - (Race.Clock + Race.BeatLeft + Dt);
	if (FMath::Abs(Wrong) > 0.25) Race.Clock += float(Wrong);
	else Dt += float(FMath::Clamp(Wrong * 0.1, -0.2 * Dt, 0.2 * Dt));
}

void FRaceNet::After(ARaceDirector& Race)
{
	if (State != EState::Racing || Racing.Get() != &Race || !Link) return;
	// The physics has a clock of its own. It ran up to the last picture, and this one's seconds come after that.
	FCarMoment Last;
	if (bGo) for (const FRacer& X : Race.Racers)
	{
		if (!(X.bPlayer ? X.Car->LastMoment(Last) : X.Rival->LastMoment(Last))) continue;
		const double Is = RaceTime() - Race.GetWorld()->GetDeltaSeconds() - Last.T;
		if (!bLater || FMath::Abs(Is - Later) > 0.05) { Later = Is; bLater = true; } else Later += (Is - Later) * 0.05;
		break;
	}
	const double Time = Link->Now();
	if (Time < NextCars) return;
	NextCars = FMath::Max(NextCars + 1. / FMath::Max(SendRate, 5.f), Time - 0.05);
	Speak(true);
	Link->Tick();
}

int32 FRaceNet::Focus(const ARaceDirector& Race) const
{
	int32 Best = -1;
	for (const FRacer& X : Race.Racers) if (X.IsHuman() && !X.bFinished && !X.bGone && (Best < 0 || X.Spot.S > Race.Racers[Best].Spot.S)) Best = X.Id;
	return Best >= 0 ? Best : Race.PlayerId;
}

bool FRaceNet::AnyoneDriving(const ARaceDirector& Race) const
{
	// Whoever takes too long after the first one is out of time in their own game, so nobody waits for them.
	if (Race.FirstFinish >= 0.f && Race.Clock - Race.FirstFinish > RaceWord(TEXT("GiveUpSeconds"))) return false;
	return Race.Clock < ARaceDirector::MostSeconds && Race.Racers.ContainsByPredicate([](const FRacer& X) { return X.IsHuman() && !X.bFinished && !X.bGone; });
}

void FRaceNet::WriteCars(ARaceDirector& Race, FRaceWriter& W, bool bRivals)
{
	const int32 CountAt = W.B.Num();
	W.U8(0);
	double Base = -1.;
	int32 N = 0;
	for (FRacer& X : Race.Racers)
	{
		if (X.bAway || (!X.bPlayer && !bRivals)) continue;
		FCarMoment Is;
		if (!(X.bPlayer ? X.Car->LastMoment(Is) : X.Rival->LastMoment(Is))) continue;
		const double When = Is.T + Later + ClockBias;
		if (Base < 0.) { Base = When; W.U32(Tenths(Base)); }
		const FBuggyInput& In = X.bPlayer ? X.Car->UsedInput() : X.Rival->Input;
		const FBuggyState& S = X.State();
		const bool bHold = X.bPlayer ? X.Car->bHold : X.Rival->bHold;
		W.U8(X.Id);
		W.I16(FMath::RoundToInt(float((When - Base) * 10000.)));
		W.Place(Is.X); W.Turn(Is.R); W.Vector(Is.V, 4.); W.Vector(Is.W, 1000.);
		W.I8(FMath::RoundToInt(In.Throttle * 100.f)); W.I8(FMath::RoundToInt(In.Steer * 100.f));
		W.U8((In.bBoost ? FBoost : 0) | (In.bDrift ? FDrift : 0) | (X.Down > 0.f ? FDown : 0) | (X.Fall > 0.f ? FFall : 0) | (X.Ghost > 0.f ? FGhost : 0) | (X.Mercy > 0.f ? FMercy : 0) | (bHold ? FHold : 0) | (S.bSpinning ? FSpin : 0));
		W.U8(FMath::RoundToInt(FMath::Clamp(S.Boost, 0.f, 1.f) * 255.f));
		W.U8(uint32(X.Item) | uint32(X.Puts & 15) << 4);
		W.U8(FMath::RoundToInt(FMath::Clamp(X.Health / FMath::Max(X.MostHealth, 1.f), 0.f, 1.f) * 255.f));
		if (X.Slot < 0 || X.bLeft)
		{
			W.U8(FMath::Clamp(FMath::RoundToInt(X.Top * 4.f), 0, 255)); W.U8(FMath::Clamp(FMath::RoundToInt(X.BoostTop * 4.f), 0, 255));
			W.U8(uint32(X.Brain.Hunt.IsOn() ? X.Brain.Hunt.Move : EHuntMove::None) | uint32(FMath::Clamp(Race.Hunted, 0, 15)) << 4);
		}
		++N;
	}
	if (N) W.B[CountAt] = uint8(N); else W.B.SetNum(CountAt);
}

void FRaceNet::HearCars(int32 From, FRaceReader& In)
{
	ARaceDirector* Race = Racing.Get();
	if (!Race || !bGo || !bLater) return;
	int32 N = In.U8();
	const double Base = In.U32() * 0.0001 - ClockBias;
	for (; N > 0 && !In.bBad; --N)
	{
		const int32 Id = In.U8();
		const double Sent = Base + In.I16() * 0.0001;
		if (In.bBad || !Race->Racers.IsValidIndex(Id) || OwnerOf(Race->Racers[Id]) != From || !Race->Racers[Id].Rival) { ++Counts.Refused; return; }
		HearCar(*Race, Race->Racers[Id], In, Sent);
	}
}

void FRaceNet::HearCar(ARaceDirector& Race, FRacer& X, FRaceReader& In, double Sent)
{
	FCarMoment Is;
	Is.T = Sent - Later;
	Is.X = In.Place(); Is.R = In.Turn(); Is.V = In.Vector(4.); Is.W = In.Vector(1000.);
	FBuggyInput Do;
	Do.Throttle = FMath::Clamp(In.I8() * 0.01f, -1.f, 1.f); Do.Steer = FMath::Clamp(In.I8() * 0.01f, -1.f, 1.f);
	const uint32 Flags = In.U8();
	Do.bBoost = (Flags & FBoost) != 0; Do.bDrift = (Flags & FDrift) != 0;
	const float Boost = In.U8() / 255.f;
	const uint32 Packed = In.U8();
	const float Health = In.U8() / 255.f;
	float Top = 0.f, BoostTop = 0.f; uint32 Hunt = 0;
	if (X.Slot < 0 || X.bLeft) { Top = In.U8() * 0.25f; BoostTop = In.U8() * 0.25f; Hunt = In.U8(); }
	if (In.bBad || FMath::Abs(Sent - Race.Clock) > 3.) return;

	const uint8 Puts = uint8(Packed >> 4);
	const bool bFresh = Puts != (X.Puts & 15);
	X.Puts = Puts;
	X.Rival->Mirror(Is, Do, Boost, bFresh);
	X.Rival->bHold = (Flags & FHold) != 0;
	X.Item = ERaceItem(FMath::Min<uint32>(Packed & 15, 4));
	X.Health = Health * X.MostHealth;
	X.Mercy = (Flags & FMercy) ? 0.3f : 0.f;
	if (Top > 1.f)
	{
		X.Top = Top; X.BoostTop = BoostTop;
		X.Rival->SetSpeed(Top, BoostTop);
		// Only the one they are after gets a warning.
		X.Brain.Hunt.Move = int32(Hunt >> 4) == Race.PlayerId && (Hunt & 15) <= uint32(EHuntMove::Brake) ? EHuntMove(Hunt & 15) : EHuntMove::None;
	}
	const bool bDown = (Flags & FDown) != 0, bFall = (Flags & FFall) != 0;
	if (bDown && X.Down <= 0.f) X.Rival->Wipeout(Is.V * 0.2f);
	if (!bDown && X.Down > 0.f) X.Rival->ClimbBackOn();
	if (bFall && X.Fall <= 0.f) { ++X.Falls; Race.FellAway(X); }
	X.Down = bDown ? 1.f : 0.f;
	X.Fall = bFall ? 1.f : 0.f;
	X.Ghost = (Flags & FGhost) ? 1.f : 0.f;
	X.Rival->SetGhost(X.Ghost > 0.f || X.bFinished);
}

void FRaceNet::TakeOver(ARaceDirector& Race, int32 Slot)
{
	for (FRacer& X : Race.Racers)
	{
		if (X.Slot == Slot) X.bLeft = true;
		if (X.Slot >= 0 && !X.bLeft) continue;
		const bool bWas = X.bAway;
		X.bAway = !IsHost();
		if (X.Rival) X.Rival->bMirror = X.bAway;
		if (!bWas || X.bAway || !X.Rival) continue;
		// It's ours from here on. The brain starts fresh from where the car is right now.
		X.Brain = FRaceBrain();
		X.Brain.Dice.Initialize(Setup.Seed + X.Id * 77 + 1);
		X.Brain.Lane = X.Spot.U;
		X.Brain.FightRest = 5.f;
		X.Brain.ItemWait = X.Row.ItemWait;
		X.MarkAge = X.RoamAge = X.Away = 0.f; X.Mark = X.Spot.S; X.Roam = FVector::ZeroVector;
		if (X.Down > 0.f) { X.Down = 0.f; X.PlanRecovery(*Race.Track, X.CarTop, ERaceRecovery::Wipeout); }
		else if (X.Fall > 0.f) { X.Fall = 0.f; X.PlanRecovery(*Race.Track, X.CarTop, ERaceRecovery::Fall); }
		X.Ghost = X.Ghost > 0.f ? 0.5f : 0.f;
	}
	if (const FRacer* X = Race.Racers.FindByPredicate([Slot](const FRacer& O) { return O.Slot == Slot; }))
		if (!X->bFinished) Race.Shout(X->Row.Title + TEXT(" left"), TEXT("A Tank Chaser drives on for them"));
}

// ---------------------------------------------------------------- what the others have to hear

void FRaceNet::TellRam(ARaceDirector& Race, FRacer& By, FRacer& To, float Damage, const FVector& Push, float Spin, FName Points, const FVector& Point)
{
	++Counts.Rams;
	FRaceWriter W = News(ENews::Ram);
	W.U8(By.Id); W.U8(To.Id); W.F32(Damage); W.F32(Spin); W.Vector(Push, 10.); W.Name(Points); W.Place(Point);
	Tell(OwnerOf(To), W);
	// It looks right at once here, and until they have heard of it nothing they say about that car counts.
	const FTalk* T = Talks.Find(OwnerOf(To));
	if (To.Rival) To.Rival->PushAway(Push, Spin, (Push | To.Spot.Right) >= 0.f ? 1.f : -1.f, (T ? FMath::Max(T->Trip, 0.) * 0.5 : 0.) + 0.02);
	NextCars = 0.;
}

void FRaceNet::TellStomp(ARaceDirector& Race, FRacer& By, FRacer& To)
{
	++Counts.Rams;
	FRaceWriter W = News(ENews::Stomp);
	W.U8(By.Id); W.U8(To.Id);
	Tell(OwnerOf(To), W);
	NextCars = 0.;
}

void FRaceNet::TellHurt(const FRacer& V, int32 By, FName Points, bool bOut, float Clock)
{
	FRaceWriter W = News(ENews::Hurt); W.U8(V.Id); W.I8(By); W.Name(Points); W.U8(bOut); W.F32(Clock); TellAll(W);
}

void FRaceNet::TellItem(const FRaceThing& T, float Clock)
{
	FRaceWriter W = News(ENews::Item);
	W.U32(T.Id); W.U8(uint32(T.Kind)); W.U8(T.Owner); W.I8(T.Target); W.I8(T.Cut); W.Place(T.From); W.Place(T.To); W.Place(T.Pos); W.F32(T.S); W.F32(T.U); W.F32(T.Life); W.F32(Clock);
	TellAll(W);
}

void FRaceNet::TellBox(int32 Box, int32 Racer, float Clock) { FRaceWriter W = News(ENews::Box); W.U8(Box); W.U8(Racer); W.F32(Clock); TellAll(W); }
void FRaceNet::TellBridge(int32 Bridge, int32 Racer, float Clock) { FRaceWriter W = News(ENews::Bridge); W.U8(Bridge); W.U8(Racer); W.F32(Clock); TellAll(W); }
void FRaceNet::TellGone(int32 Thing) { FRaceWriter W = News(ENews::Gone); W.U32(Thing); TellAll(W); }
void FRaceNet::TellLoot(int32 Thing, int32 Owner, int32 Loot) { FRaceWriter W = News(ENews::Loot); W.U32(Thing); W.U8(Loot); TellAll(W); }
void FRaceNet::TellSwim(const FRacer& X) { FRaceWriter W = News(ENews::Swim); W.U8(X.Id); TellAll(W); }
void FRaceNet::TellFinish(const FRacer& X) { FRaceWriter W = News(ENews::Finish); W.U8(X.Id); W.F32(X.Time); TellAll(W); }
