// Two computers, one game of tower defense. What travels, when, and how the guest's picture stays ahead of it. See docs/tower-defense-together.md.
#include "TideFriends.h"
#include "RaceWire.h"

using Tide::Order;

/** Whether a packet arrived as it was sent. The four bytes that say so don't count. */
static uint32 Sum(const TArray<uint8>& B)
{
	uint32 H = 2166136261u;
	for (int32 i = 6; i < B.Num(); ++i) H = (H ^ B[i]) * 16777619u;
	return H;
}

void FTideFriends::Reset()
{
	Out.Reset(); In.Reset(); Part.Reset(); NextOut = NextIn = 0; Friend.Reset(); bHurry = false; TheirClockAt = -1.; Round = .1;
	Due.Reset(); Wishes.Reset(); Hands.Reset(); HandsAt = -1.; Serials = 0; Safe = Said = SaidAfter = 0; Uneven = 0.; Base = 1.e18; Credit = 0.; Lag = .1;
	bHasGame = bAsked = bWaits = bMayUndo = false; bTheyPoint = false; TheirTool = -1;
}

void FTideFriends::Host(TSharedRef<IRaceLink> Over, const FString& InAbout)
{
	Leave(); Reset();
	Link = Over; About = InAbout; bGuest = false; Seat = 0; bPaused = false; Pace = 1; Now = 0; Left = 0.; Undone.Reset(); Wrong.Reset();
	Link->Host();
	Is = EState::Opening;
}

void FTideFriends::Join(TSharedRef<IRaceLink> Over, const FString& InCode, int32 InStar)
{
	Leave(); Reset();
	Link = Over; bGuest = true; Seat = 1; Star = InStar; Code = InCode.ToUpper(); bPaused = false; Pace = 1; Undone.Reset(); Wrong.Reset();
	Link->Join(InCode);
	Since = Link->Now(); HelloAt = 0.;
	Session = FMath::Rand() * 65536u + uint32(FPlatformTime::Cycles64()); if (!Session) Session = 1;
	Is = EState::Joining;
}

void FTideFriends::Leave()
{
	if (Link)
	{
		if (Is == EState::Together || Is == EState::Joining)
		{
			FRaceWriter W; W.U8(Magic); W.U8(KBye); W.U32(Session);
			for (int32 i = 0; i < 3; ++i) Link->Send(Friend.IsEmpty() ? Link->HostAddress() : Friend, W.B);
			Link->Tick();
		}
		Link->Stop();
	}
	Link.Reset(); Is = EState::Off; Code.Reset();
}

// ---- what travels

void FTideFriends::Write(FRaceWriter& W, const Order& O)
{
	W.U8(O.What); W.I16(O.A); W.I16(O.B); W.F32(O.At.X); W.F32(O.At.Y);
	if (O.What == Order::Fuse) { W.F32(O.To.X); W.F32(O.To.Y); }
	if (O.What == Order::Tune) { W.U8(uint32(O.Numbers.size())); for (const float N : O.Numbers) W.F32(N); }
}

Order FTideFriends::ReadOrder(FRaceReader& R)
{
	Order O;
	const uint32 What = R.U8();
	if (What >= Order::Orders) { R.bBad = true; return O; }
	O.What = Order::Kind(What); O.A = R.I16(); O.B = R.I16(); O.At.X = R.F32(); O.At.Y = R.F32();
	if (O.What == Order::Fuse) { O.To.X = R.F32(); O.To.Y = R.F32(); }
	if (O.What == Order::Tune) { const uint32 N = R.U8(); for (uint32 i = 0; i < N && !R.bBad; ++i) O.Numbers.push_back(R.F32()); }
	return O;
}

/** Arrives for sure and in order, however long it is. */
void FTideFriends::Record(const FRaceWriter& W)
{
	if (Is != EState::Together) return;
	for (int32 At = 0; At < W.B.Num(); At += Piece)
	{
		FFrame F; F.Id = NextOut++; F.bMore = At + Piece < W.B.Num();
		F.Bytes.Append(W.B.GetData() + At, FMath::Min(Piece, W.B.Num() - At));
		Out.Add(MoveTemp(F));
	}
	bHurry = true;
}

void FTideFriends::Speak()
{
	const double T = Link->Now();
	if (T < NextTalk && !(bHurry && T > NextTalk - 1. / FMath::Max(SendRate, 5.f) + .008)) return;
	NextTalk = T + 1. / FMath::Max(SendRate, 5.f);
	bHurry = false;
	// What is still on the way goes along again each time as long as it is little. More of it waits for one trip first.
	int32 Open = 0;
	for (const FFrame& F : Out) Open += F.Bytes.Num();
	int32 i = 0;
	for (int32 Packet = 0; Packet < 8; ++Packet)
	{
		FRaceWriter W;
		W.U8(Magic); W.U8(KTalk); W.U32(0); W.U32(Session);
		W.U32(NextIn); W.U32(NextOut); W.U32(Now);
		W.U8(uint32(FMath::Clamp(FMath::RoundToInt(float(Rate)), 0, 255)));
		W.U32(uint32(int64(T * 1000.)));
		W.U32(TheirClock); W.U16(TheirClockAt < 0. ? 65535u : uint32(FMath::Clamp((T - TheirClockAt) * 1000., 0., 65000.)));
		W.U8((bPoint ? 1 : 0) | (!Undone.IsEmpty() && Undone.Last().Seat != Seat ? 2 : 0)); W.I16(FMath::RoundToInt(Mine.X)); W.I16(FMath::RoundToInt(Mine.Y)); W.I8(MyTool);
		bool bAny = false;
		for (; i < Out.Num(); ++i)
		{
			FFrame& F = Out[i];
			if (F.At >= 0. && Open > 600 && T - F.At < FMath::Max(Round * 1.3, .05)) continue;
			if (W.B.Num() + F.Bytes.Num() + 7 > IRaceLink::MostBytes) break;
			W.U32(F.Id); W.U16(uint32(F.Bytes.Num()) | (F.bMore ? 32768u : 0u)); W.B.Append(F.Bytes);
			F.At = T; bAny = true;
		}
		if (Packet && !bAny) break;
		FRaceWriter Check; Check.U32(Sum(W.B)); FMemory::Memcpy(W.B.GetData() + 2, Check.B.GetData(), 4);
		Link->Send(Friend, W.B);
		++Counts.PacketsOut; Counts.BytesOut += W.B.Num();
		if (i >= Out.Num()) break;
	}
}

void FTideFriends::Hear(Tide::Match& G, const FString& From, const TArray<uint8>& Bytes)
{
	FRaceReader R(Bytes);
	if (R.U8() != Magic) return;
	const uint32 Kind = R.U8();
	if (Kind == KTalk && (Bytes.Num() < 12 || R.U32() != Sum(Bytes))) return;
	if (Kind == KHello) { if (!bGuest) HearHello(G, From, R); return; }
	if (R.U32() != Session || R.bBad) return;
	if (Kind == KNo)
	{
		if (Is == EState::Joining) Fail(R.U8() == 1 ? TEXT("They play another version of the game.") : TEXT("Two are playing there already."));
		return;
	}
	if (bGuest ? From != Link->HostAddress() && From != Friend : From != Friend) return;
	if (Kind == KBye) { Gone(G); return; }
	if (Kind != KTalk) return;
	const double T = Link->Now();
	const uint32 Ack = R.U32(), After = R.U32(), Steps = R.U32(), Goes = R.U8(), Clock = R.U32(), Echo = R.U32(), Held = R.U16(), Flags = R.U8();
	const int32 X = R.I16(), Y = R.I16(), Tool = R.I8();
	if (R.bBad || Ack > NextOut) return;
	Heard = T;
	if (bGuest && Is == EState::Joining) { Friend = From; Is = EState::Together; }
	while (Out.Num() && Out[0].Id < Ack) Out.RemoveAt(0);
	if (TheirClockAt < 0. || int32(Clock - TheirClock) > 0)
	{
		TheirClock = Clock; TheirClockAt = T;
		if (Held != 65535u) { const double Went = (uint32(int64(T * 1000.)) - Echo) * .001 - Held * .001; if (Went >= 0. && Went < 10.) Round += (Went - Round) * .1; }
		Theirs = { float(X), float(Y) }; TheirTool = Tool; bTheyPoint = (Flags & 1) != 0; 
		if (bGuest)
		{
			bMayUndo = (Flags & 2) != 0;
			Rate = Goes;
			// How much later than the quickest one this came.
			const double Took = T - Clock * .001;
			Base = FMath::Min(Base + .0005, Took);
			Uneven = FMath::Max(Uneven * .985, FMath::Min(Took - Base, .5));
			if (int32(Steps - Said) >= 0 && Steps - Said < 200000u) { Said = Steps; SaidAfter = After; }
		}
	}
	while (R.Left() >= 7)
	{
		FFrame F; F.Id = R.U32(); const uint32 Size = R.U16(); F.bMore = (Size & 32768u) != 0;
		const int32 N = int32(Size & 32767u);
		if (N > Piece || R.Left() < N) break;
		F.Bytes.Append(R.P + R.At, N); R.At += N;
		if (F.Id >= NextIn && F.Id < NextIn + 4000 && !In.Contains(F.Id)) In.Add(F.Id, MoveTemp(F));
	}
	while (FFrame* F = In.Find(NextIn))
	{
		Part.Append(F->Bytes);
		const bool bMore = F->bMore;
		In.Remove(NextIn++);
		if (bMore && Part.Num() < 1 << 20) continue;
		const TArray<uint8> All = MoveTemp(Part); Part.Reset();
		HearRecord(G, All);
		if (Is != EState::Together) return;
	}
}

void FTideFriends::HearHello(Tide::Match& G, const FString& From, FRaceReader& R)
{
	const uint32 Who = R.U32(), Theirs_ = R.U8(), Wants = R.U8();
	if (R.bBad || (Is != EState::Open && Is != EState::Together)) return;
	if (Is == EState::Together && Who == Session) return;
	const auto No = [&](uint32 Why) { FRaceWriter W; W.U8(Magic); W.U8(KNo); W.U32(Who); W.U8(Why); Link->Send(From, W.B); };
	if (Theirs_ != Version) { No(1); return; }
	// The same computer again: its game was closed and opened.
	if (Is == EState::Together) { if (From != Friend) { No(2); return; } Gone(G); Fresh = ENews::Nothing; }
	if (G.Finished()) return; // they ask again, and the next game may have begun by then
	TheirStar = int32(Wants);
	Order O; O.What = Order::Join; O.A = TheirStar;
	if (Apply(G, O, 1) < 0) return;
	Reset();
	Session = Who; Friend = From; Heard = Link->Now(); Is = EState::Together; Fresh = ENews::FriendCame;
	SendWhole(G);
}

void FTideFriends::Anew(Tide::Match& G, const FString& InAbout)
{
	About = InAbout; Undone.Reset(); bPaused = false; Pace = 1; Left = 0.;
	if (bGuest || Is != EState::Together) return;
	Order O; O.What = Order::Join; O.A = TheirStar;
	Apply(G, O, 1);
	SendWhole(G, true);
}

void FTideFriends::SendWhole(const Tide::Match& G, bool bAnew)
{
	FRaceWriter W;
	W.U8(RWhole); W.U32(Now); W.U8((bPaused ? 1 : 0) | (bAnew ? 2 : 0)); W.U8(uint32(Pace));
	const std::vector<uint8_t> All = Tide::Snapshot::Take(G);
	W.B.Append(All.data(), int32(All.size()));
	Record(W);
	++Counts.Whole;
}

void FTideFriends::HearRecord(Tide::Match& G, const TArray<uint8>& Bytes)
{
	FRaceReader R(Bytes);
	FDue D; D.What = ERecord(R.U8());
	if (!bGuest)
	{
		if (D.What == RAgain) { SendWhole(G); return; }
		if (D.What != ROrder) return;
		const uint32 Serial = R.U32();
		const Order O = ReadOrder(R);
		// Who is in the game, and how strong everybody is, is not for the guest to say.
		if (R.bBad || O.What == Order::Join || O.What == Order::Leave || O.What == Order::Tune) return;
		Keep(G, O, 1, Serial);
		return;
	}
	D.At = R.U32();
	if (D.What == RWhole) { const uint32 How = R.U8(); D.bPaused = (How & 1) != 0; D.bAnew = (How & 2) != 0; D.Pace = FMath::Clamp(int32(R.U8()), 1, 3); D.Whole.Append(R.P + R.At, R.Left()); }
	else if (D.What == ROrder) { D.Who = int32(R.U8()) & 1; D.Serial = R.U32(); D.Order = ReadOrder(R); }
	else if (D.What == RSum) D.Sum = R.U32();
	else return;
	if (R.bBad) return;
	// Everything before this step has been said.
	if (int32(D.At - Safe) > 0) Safe = D.At;
	Due.Add(MoveTemp(D));
}

// ---- what both do

int FTideFriends::Apply(Tide::Match& G, const Order& O, int32 Who)
{
	switch (O.What)
	{
	case Order::Pause: bPaused = O.A != 0; return 0;
	case Order::Speed: Pace = FMath::Clamp(O.A, 1, 3); return 0;
	case Order::Undo:
	{
		// Only your own. Nobody takes back what the other one has built.
		if (Undone.IsEmpty() || Undone.Last().Seat != Who || G.State != Tide::Phase::Ready) return -1;
		Tide::Match Was = Undone.Pop().G;
		// The cars stay where they are by now.
		for (auto& T : Was.Towers) if (T.Star >= 0) if (const int H = G.Hired(T.Seat); H >= 0) T = G.Towers[size_t(H)];
		Was.Parcels = G.Parcels; Was.Time = G.Time;
		Was.Effects.clear();
		G = MoveTemp(Was);
		return 0;
	}
	default: break;
	}
	const bool bBack = Tide::Undoes(O) && G.State == Tide::Phase::Ready;
	if (bBack) Undone.Add({ G, Who });
	const int Got = Tide::Obey(G, O, Who);
	if (bBack) { if (Got < 0) Undone.Pop(); else if (Undone.Num() > 12) Undone.RemoveAt(0); }
	if (Got >= 0 && (O.What == Order::Send || O.What == Order::Take || O.What == Order::Talent || O.What == Order::Join || O.What == Order::Leave || O.What == Order::Hire || O.What == Order::Tune)) Undone.Reset();
	if (Got >= 0 && O.What == Order::Send) bPaused = false;
	return Got;
}

/** Whoever keeps the clock: does it, and writes down at which step. */
int FTideFriends::Keep(Tide::Match& G, const Order& O, int32 Who, uint32 Serial)
{
	const int Got = Apply(G, O, Who);
	if (Who == 1 && O.What == Order::Hire && Got >= 0) TheirStar = O.A;
	// Also what didn't work, so that the other game stops waiting for it.
	if (Got >= 0 || Who == 1)
	{
		FRaceWriter W; W.U8(ROrder); W.U32(Now); W.U8(uint32(Who)); W.U32(Serial); Write(W, O);
		Record(W);
		++Counts.Orders;
	}
	return Got;
}

void FTideFriends::AfterStep(Tide::Match& G)
{
	for (const auto& T : G.Towers) if (T.Goal[0] || T.Goal[1]) { if (G.Strive() >= 0) Undone.Reset(); break; }
}

int FTideFriends::Do(Tide::Match& G, const Order& In_)
{
	Order O = In_;
	const double T = Link ? Link->Now() : 0.;
	if (O.What == Order::Steer)
	{
		if (HandsAt >= 0. && O.A == LastHands.A && O.B == LastHands.B) return 0;
		// A stick never rests, and 30 times a second is plenty.
		if (bGuest && HandsAt >= 0. && T - HandsAt < .03 && ((O.A ^ LastHands.A) & 1) == 0) return 0;
		LastHands = O; HandsAt = T;
	}
	if (O.What == Order::Park) HandsAt = -1.;
	if (!bGuest) return Keep(G, O, 0, 0);
	if (!bHasGame || Is != EState::Together) return -1;
	int Got = 0;
	if (O.What < Order::Pause) { Got = Tide::Obey(G, O, Seat); if (Got < 0) return Got; }
	if (O.What == Order::Steer) { Hands.Add({ T, O }); if (Hands.Num() > 200) Hands.RemoveAt(0); }
	Wishes.Add({ ++Serials, T, O });
	FRaceWriter W; W.U8(ROrder); W.U32(Serials); Write(W, O);
	Record(W);
	return Got;
}

void FTideFriends::Gone(Tide::Match& G)
{
	if (!bGuest)
	{
		if (Is != EState::Together) return;
		Is = EState::Open;
		Order O; O.What = Order::Leave; O.A = 1;
		Apply(G, O, 0);
		if (!Undone.IsEmpty() && Undone.Last().Seat) Undone.Reset();
		Reset();
		Fresh = ENews::FriendLeft;
		return;
	}
	if (!bHasGame) { Fail(TEXT("They closed the game.")); return; }
	// Everything is here, so this player goes on and keeps the clock from now on.
	const uint32 At = Now;
	Truth.Leave(0);
	G = Truth;
	Reset();
	Now = At; bGuest = false; Seat = 0; Undone.Reset(); Left = 0.;
	if (Link) Link->TakeOver(Code);
	Is = EState::Open;
	Fresh = ENews::HostLeft;
}

// ---- every picture

void FTideFriends::Poll(Tide::Match& G)
{
	if (!Link || Is == EState::Off || Is == EState::Failed) return;
	Link->Tick();
	const double T = Link->Now();
	if (Link->State() == IRaceLink::EState::Failed) { Fail(Link->Problem().IsEmpty() ? FString(TEXT("No connection.")) : Link->Problem()); return; }
	if (Is == EState::Opening && Link->State() == IRaceLink::EState::Open) { Code = Link->GetCode(); Is = EState::Open; }
	if (!bGuest && Is != EState::Opening) Link->Describe(About, Is == EState::Together ? 2 : 1);
	if (Is == EState::Joining)
	{
		if (T - Since > 15.) { Fail(TEXT("Nobody answers there.")); return; }
		if (Link->State() == IRaceLink::EState::Open && T >= HelloAt)
		{
			HelloAt = T + .3;
			FRaceWriter W; W.U8(Magic); W.U8(KHello); W.U32(Session); W.U8(Version); W.U8(uint32(Star));
			Link->Send(Link->HostAddress(), W.B);
		}
	}
	FString From; TArray<uint8> Bytes;
	for (int32 i = 0; i < 400 && Link && Link->Receive(From, Bytes); ++i) { Hear(G, From, Bytes); if (Is == EState::Failed) return; }
	if (Is == EState::Together && T - Heard > Silence) Gone(G);
	if (bGuest && Is == EState::Together)
	{
		if (SaidAfter <= NextIn && int32(Said - Safe) > 0) Safe = Said;
		for (size_t i = 0; i < FMath::Min(Truth.Effects.size(), G.Effects.size()); ++i) Truth.Effects[i].bHeard |= G.Effects[i].bHeard;
		DoDue();
		if (bHasGame) Show(G);
	}
	if (Is == EState::Together) Speak();
	// Until the clock goes on again. Advance says so.
	if (!bGuest && !bRuns) Rate = 0.;
	bRuns = false;
}

/** Everything that happens at the step the guest's game has reached. */
void FTideFriends::DoDue()
{
	while (Due.Num() && (Due[0].What == RWhole && !bHasGame ? true : int32(Due[0].At - Now) <= 0))
	{
		FDue D = MoveTemp(Due[0]); Due.RemoveAt(0);
		if (D.What == RWhole)
		{
			std::vector<uint8_t> All(D.Whole.GetData(), D.Whole.GetData() + D.Whole.Num());
			if (!Tide::Snapshot::Put(Truth, All)) { if (!bHasGame) Fail(TEXT("This game can't read theirs.")); return; }
			Now = D.At; bPaused = D.bPaused; Pace = D.Pace; bAsked = false; Undone.Reset(); ++Counts.Whole;
			if (D.bAnew && bHasGame) { Wishes.Reset(); Hands.Reset(); HandsAt = -1.; bHadCar = false; Fresh = ENews::NewGame; }
			if (!bHasGame) { bHasGame = true; Safe = FMath::Max(Safe, Now); Fresh = ENews::CameIn; }
		}
		else if (D.What == RSum)
		{
			if (Tide::Snapshot::Sum(Truth) != D.Sum && !bAsked) { ++Counts.Apart; bAsked = true; FRaceWriter W; W.U8(RAgain); Record(W); }
		}
		else
		{
			const size_t Had = Truth.Effects.size();
			Apply(Truth, D.Order, D.Who);
			if (D.Who != Seat) continue;
			const double T = Link->Now();
			while (Wishes.Num() && Wishes[0].Serial <= D.Serial)
			{
				// It has been on the screen since the click, so its splash is over and was heard.
				const float Age = float(T - Wishes[0].At);
				Lag += FMath::Clamp(double(Age) - Lag, -.05, .05) * .12;
				if (Wishes[0].Serial == D.Serial) for (size_t i = Had; i < Truth.Effects.size(); ++i) { Truth.Effects[i].bHeard = true; Truth.Effects[i].Life -= Age; }
				Wishes.RemoveAt(0);
			}
		}
	}
}

void FTideFriends::Advance(Tide::Match& G, double Seconds, double Times)
{
	if (Seconds <= 0.) return;
	if (!bGuest)
	{
		Left += FMath::Min(Seconds, .5) * Times; Rate = 60. * Times; bRuns = true;
		for (; Left + 1.e-9 >= 1. / 60.; Left -= 1. / 60.)
		{
			if (G.Finished()) { Left = 0.; break; }
			G.Tick(); ++Now; AfterStep(G);
			if (Now % 60 == 0 && Is == EState::Together) { FRaceWriter W; W.U8(RSum); W.U32(Now); W.U32(Tide::Snapshot::Sum(G)); Record(W); }
		}
		return;
	}
	if (!bHasGame || Is != EState::Together) return;
	for (size_t i = 0; i < FMath::Min(Truth.Effects.size(), G.Effects.size()); ++i) Truth.Effects[i].bHeard |= G.Effects[i].bHeard;
	// A little behind the other clock, as much as the connection is uneven, so that there is always something to go on with.
	const double Goes = Rate > 0. ? Rate : 60., Behind = double(int32(Safe - Now)), Want = Rate > 0. ? (Spare + Uneven) * Goes : 0.;
	Counts.Behind = Behind / Goes; Counts.Lag = Lag;
	Credit += Seconds * Goes * (1. + FMath::Clamp((Behind - Want) / (.4 * Goes), -.35, 1.5));
	if (Behind > 2. * Goes) Credit = FMath::Max(Credit, Behind - Want);
	int32 Steps = FMath::Min(FMath::FloorToInt(float(Credit)), 900);
	Credit = FMath::Clamp(Credit - Steps, 0., 1.);
	for (; Steps > 0; --Steps)
	{
		DoDue();
		if (!bHasGame || Is != EState::Together) return;
		if (int32(Safe - Now) <= 0) { ++Counts.Late; Credit = 0.; break; }
		if (Truth.Finished()) { ++Now; continue; }
		Truth.Tick(); ++Now; AfterStep(Truth);
	}
	DoDue();
	Show(G);
}

void FTideFriends::Show(Tide::Match& G)
{
	const double T = Link->Now();
	G = Truth;
	for (const FWish& W : Wishes)
	{
		if (W.Order.What >= Order::Pause) continue;
		const size_t Had = G.Effects.size();
		Tide::Obey(G, W.Order, Seat);
		for (size_t i = Had; i < G.Effects.size(); ++i) { G.Effects[i].Life = FMath::Max(.001f, G.Effects[i].Life - float(T - W.At)); if (T - W.At > 0.) G.Effects[i].bHeard = true; }
	}
	// At the wheel a tenth of a second is too much. So this player's own car drives on from where it really is with what the hands have done since.
	const int H = G.Hired(Seat);
	if (H < 0) { bHadCar = false; return; }
	Tide::Structure& Car = G.Towers[size_t(H)];
	const bool bDrive = bForesees && Car.bWheel && Hands.Num() && !G.Finished();
	if (bDrive)
	{
		// The car has a clock of its own that never hurries, because the steps of the game come unevenly. It is slowly pulled to where it should be.
		const double Want = Now + Lag * 60., Passed = FMath::Clamp(T - ShownAt, 0., .1);
		if (!bAhead || FMath::Abs(CarClock - Want) > 30.) CarClock = Want;
		else if (Rate > 0.) CarClock += Passed * 60. + (Want - CarClock) * Passed * 1.5;
		const double Ahead = FMath::Clamp(CarClock - Now, 0., 60.);
		const int32 Steps = FMath::FloorToInt(float(Ahead));
		std::vector<Order> Each;
		int32 i = 0;
		for (int32 k = 1; k <= Steps; ++k)
		{
			const double At = T - (Ahead - k) / 60.;
			while (i + 1 < Hands.Num() && Hands[i + 1].Key <= At) ++i;
			Each.push_back(Hands[i].Value);
		}
		while (Hands.Num() > 1 && Hands[1].Key < T - 1.2) Hands.RemoveAt(0);
		Tide::Snapshot::Foresee(Truth, Car, Seat, Each);
		const float Rest = float(Ahead - Steps) / 60.f * Car.Pace;
		Car.Pos.X += FMath::Cos(Car.Course) * Rest; Car.Pos.Y += FMath::Sin(Car.Course) * Rest;
	}
	if (bHadCar && bDrive != bAhead) Off = FVector2f(LastCar.X - Car.Pos.X, LastCar.Y - Car.Pos.Y);
	bAhead = bDrive; bHadCar = true;
	Off *= FMath::Exp(-float(FMath::Clamp(T - ShownAt, 0., .1)) * 7.f); ShownAt = T;
	if (Off.Size() > 200.f) Off = FVector2f::ZeroVector;
	Car.Pos.X += Off.X; Car.Pos.Y += Off.Y;
	LastCar = Car.Pos;
}
