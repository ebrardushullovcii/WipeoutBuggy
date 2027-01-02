#pragma once

#include "RaceLink.h"
#include "TideTogether.h"

struct FRaceWriter;
struct FRaceReader;

/**
 * Two computers that play one game of tower defense, see docs/tower-defense-together.md.
 * One of them opened it and keeps the clock. It does what both players want at once, writes down when, and the other one does the same at the same step of the same game.
 * So only orders travel, and a whole game only when somebody comes in or the two no longer agree. Whoever keeps the clock never waits for the other one.
 * Knows the rules and the way to the other computer, and nothing of the board, so the test can run without a picture.
 */
class FTideFriends
{
public:
	enum class EState : uint8 { Off, Opening, Open, Joining, Together, Failed };
	/** What the board has to know. Each comes once. */
	enum class ENews : uint8 { Nothing, CameIn, NewGame, FriendCame, FriendLeft, HostLeft };

	~FTideFriends() { Leave(); }
	/** Opens the game for a friend. It goes on being played meanwhile. */
	void Host(TSharedRef<IRaceLink> Over, const FString& About);
	/** Star is the driver this player would like. */
	void Join(TSharedRef<IRaceLink> Over, const FString& Code, int32 Star);
	void Leave();
	/** Only whoever keeps the clock: G is another game now, for both of them. */
	void Anew(Tide::Match& G, const FString& About);
	/** Every picture, also while the clock stands: hears and answers. G is the game on the screen. */
	void Poll(Tide::Match& G);
	/** The clock goes on by this much. Times is how fast the game runs. For a guest the other computer says how far, and Seconds is only how long the last picture took. */
	void Advance(Tide::Match& G, double Seconds, double Times);
	/** What this player wants. Says what the rules say, and the other game hears of it. */
	int Do(Tide::Match& G, const Tide::Order& O);
	/** Whether this player may take back what was bought last. */
	bool CanUndo() const { return bGuest ? bMayUndo : !Undone.IsEmpty() && Undone.Last().Seat == Seat; }

	EState State() const { return Is; }
	ENews News() { const ENews N = Fresh; Fresh = ENews::Nothing; return N; }
	bool IsGuest() const { return bGuest; }
	bool IsPaused() const { return bPaused; }
	int32 Speed() const { return Pace; }
	FString GetCode() const { return Code; }
	FString Problem() const { return Wrong; }
	/** Which of the two this player is. */
	int32 Seat = 0;
	/** Where the other one points, and the tower in their hand or -1. */
	Tide::Point Theirs; int32 TheirTool = -1; bool bTheyPoint = false;
	/** The same about this player, for them. */
	Tide::Point Mine; int32 MyTool = -1; bool bPoint = false;
	/** Seconds since anything came from them, and there and back in seconds. */
	double Quiet() const { return Link && Is == EState::Together ? Link->Now() - Heard : 0.; }
	double Trip() const { return Round; }

	// For F1 and for measuring
	static inline float SendRate = 30.f, Silence = 15.f, Spare = .035f;
	static inline bool bForesees = true;
	/** What others read about such a game begins like this, so that the page for races doesn't offer it, and the other way round. */
	static constexpr const TCHAR* Mark = TEXT("Tower defense: ");
	struct FCount { int64 BytesOut = 0, PacketsOut = 0, Whole = 0, Apart = 0, Orders = 0, Late = 0; double Behind = 0., Lag = 0.; } Counts;
	uint32 Step() const { return Now; }
	const Tide::Match& Real(const Tide::Match& G) const { return bGuest ? Truth : G; }

private:
	enum EPacket : uint8 { KHello = 1, KNo, KTalk, KBye };
	enum ERecord : uint8 { RWhole = 1, ROrder, RSum, RAgain };
	static constexpr uint8 Magic = 0xD7, Version = 1;
	static constexpr int32 Piece = 900;
	struct FFrame { uint32 Id; bool bMore; TArray<uint8> Bytes; double At = -1.; };
	/** Something that happens at one step of the game. */
	struct FDue { ERecord What; uint32 At = 0; int32 Who = 0; uint32 Serial = 0, Sum = 0; Tide::Order Order; TArray<uint8> Whole; bool bPaused = false, bAnew = false; int32 Pace = 1; };
	struct FWish { uint32 Serial; double At; Tide::Order Order; };
	struct FBefore { Tide::Match G; int32 Seat; };

	void Reset();
	void Fail(const FString& Why) { Wrong = Why; Is = EState::Failed; }
	void Hear(Tide::Match& G, const FString& From, const TArray<uint8>& Bytes);
	void HearHello(Tide::Match& G, const FString& From, FRaceReader& In);
	void HearRecord(Tide::Match& G, const TArray<uint8>& Bytes);
	void Record(const FRaceWriter& W);
	void Speak();
	void SendWhole(const Tide::Match& G, bool bAnew = false);
	/** Pause, speed and undo belong to this class, the rest to the rules. */
	int Apply(Tide::Match& G, const Tide::Order& O, int32 Who);
	int Keep(Tide::Match& G, const Tide::Order& O, int32 Who, uint32 Serial);
	void AfterStep(Tide::Match& G);
	void DoDue();
	/** The game on the screen: the real one, and what this player wants on top of it already. */
	void Show(Tide::Match& G);
	void Gone(Tide::Match& G);
	static void Write(FRaceWriter& W, const Tide::Order& O);
	static Tide::Order ReadOrder(FRaceReader& In);

	TSharedPtr<IRaceLink> Link;
	EState Is = EState::Off;
	ENews Fresh = ENews::Nothing;
	FString Code, Wrong, About, Friend;
	bool bGuest = false, bPaused = false, bMayUndo = false, bRuns = false;
	int32 Pace = 1, Star = 0, TheirStar = 0;
	/** Steps of the clock since the game was opened. */
	uint32 Now = 0;
	double Left = 0., Rate = 0.;
	TArray<FBefore> Undone;

	// ---- the way to the other one
	uint32 Session = 0;
	double HelloAt = 0., Since = 0., Heard = 0., NextTalk = 0., Round = .1;
	TArray<FFrame> Out;
	TMap<uint32, FFrame> In;
	TArray<uint8> Part;
	uint32 NextOut = 0, NextIn = 0;
	bool bHurry = false;
	uint32 TheirClock = 0; double TheirClockAt = -1.;

	// ---- only for a guest
	Tide::Match Truth;
	bool bHasGame = false, bAsked = false, bWaits = false;
	TArray<FDue> Due;
	TArray<FWish> Wishes;
	uint32 Serials = 0;
	/** How far the other one's clock has got, and the newest word about it that still waits for what came before. */
	uint32 Safe = 0, Said = 0, SaidAfter = 0;
	double Uneven = 0., Base = 1.e18, Credit = 0., Lag = .1;
	// ---- the wheel
	TArray<TPair<double, Tide::Order>> Hands;
	Tide::Order LastHands; double HandsAt = -1., ShownAt = 0., CarClock = 0.;
	FVector2f Off = FVector2f::ZeroVector; Tide::Point LastCar; bool bAhead = false, bHadCar = false;
};
