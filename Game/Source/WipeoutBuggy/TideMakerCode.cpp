// The codes players send each other. Anybody may have written one, so every single value is checked before it goes anywhere.
//   ISLE, then letters and digits: always eight bytes as eleven characters, and a shorter rest at the end.
//   The bytes: the version, how many bytes follow the head (two), a check sum (three), and then the island itself, bit by bit.
// Old codes have to work for ever. Whoever changes what is written below raises Version, keeps reading the old ones, and adds a code of the new kind to harness/tide/maker.cpp.
#include "TideMaker.h"
#include <algorithm>
#include <cstdint>
#include <cstring>

namespace Tide
{
	namespace
	{
		constexpr int Version = 1, HeadBytes = 6, MostBytes = 800, MostText = 16384, MostTries = 12;
		constexpr char Letters[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
		/** What names may be made of. Codes count them, so new ones go to the end, and there is room for 128. */
		const char* const Signs[] = { " ", "a","b","c","d","e","f","g","h","i","j","k","l","m","n","o","p","q","r","s","t","u","v","w","x","y","z",
			"A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S","T","U","V","W","X","Y","Z", "0","1","2","3","4","5","6","7","8","9",
			"'", "!", "?", ".", ",", "-", "&", "+", ":", "(", ")",
			"\xC3\xAB", "\xC3\xA7", "\xC3\x8B", "\xC3\x87", "\xC3\xA4", "\xC3\xB6", "\xC3\xBC", "\xC3\x84", "\xC3\x96", "\xC3\x9C", "\xC3\x9F", "\xC3\xA9", "\xC3\xA8", "\xC3\xA0", "\xC3\xA1", "\xC3\xB1", "\xC3\xB3", "\xC3\xAD", "\xC3\xBA", "\xC3\xB8", "\xC3\xA5" };
		constexpr int SignCount = int(sizeof(Signs) / sizeof(Signs[0]));
		/** Which sign starts here and how many bytes it has, or -1. */
		int SignAt(const std::string& T, size_t At, size_t& Long)
		{
			for (int I = 0; I < SignCount; ++I) { const size_t L = std::strlen(Signs[I]); if (T.compare(At, L, Signs[I]) == 0) { Long = L; return I; } }
			Long = 1;
			return -1;
		}

		struct Writer
		{
			std::vector<uint8_t> Bytes; int Used = 8;
			void Put(unsigned V, int Bits) { for (int I = Bits-1; I >= 0; --I) { if (Used == 8) { Bytes.push_back(0); Used = 0; } Bytes.back() = uint8_t(Bytes.back() | ((V >> I & 1) << (7 - Used))); ++Used; } }
		};
		struct Reader
		{
			const std::vector<uint8_t>& Bytes; size_t At = 0; bool bBad = false;
			unsigned Get(int Bits)
			{
				unsigned V = 0;
				for (int I = 0; I < Bits; ++I, ++At)
				{
					if (At >= Bytes.size() * 8) { bBad = true; return 0; }
					V = V << 1 | (unsigned(Bytes[At / 8]) >> (7 - At % 8) & 1);
				}
				return V;
			}
			/** A number that is only good from 0 to Most. */
			int Upto(int Bits, int Most) { const unsigned V = Get(Bits); if (V > unsigned(Most)) { bBad = true; return 0; } return int(V); }
		};
		unsigned Sum(const std::vector<uint8_t>& B, size_t From)
		{
			uint32_t H = 2166136261u;
			for (size_t I = 0; I < B.size(); ++I) if (I >= From || I < 3) { H ^= B[I]; H *= 16777619u; }
			return (H ^ H >> 24) & 0xFFFFFF;
		}
		constexpr int CharsFor[9] = { 0, 2, 3, 5, 6, 7, 9, 10, 11 };
		size_t TextLong(size_t Bytes) { return Bytes / 8 * 11 + size_t(CharsFor[Bytes % 8]); }
		/** Turns as many characters as that many bytes need back into them. False when they can't have come from Spell. */
		bool Unspell(const std::string& T, size_t Bytes, std::vector<uint8_t>& Out)
		{
			Out.clear();
			size_t At = 0;
			while (Out.size() < Bytes)
			{
				const size_t N = std::min<size_t>(8, Bytes - Out.size()); uint64_t V = 0;
				for (int I = 0; I < CharsFor[N]; ++I)
				{
					if (At >= T.size()) return false;
					const char* L = T[At] ? std::strchr(Letters, T[At]) : nullptr; ++At;
					if (!L) return false;
					const uint64_t Digit = uint64_t(L - Letters);
					if (V > (UINT64_MAX - Digit) / 62) return false;
					V = V * 62 + Digit;
				}
				if (N < 8 && V >> (N * 8)) return false;
				for (size_t I = 0; I < N; ++I) Out.push_back(uint8_t(V >> (8 * (N - 1 - I))));
			}
			return true;
		}
		std::string Spell(const std::vector<uint8_t>& B)
		{
			std::string Out;
			for (size_t At = 0; At < B.size(); At += 8)
			{
				const size_t N = std::min<size_t>(8, B.size() - At); uint64_t V = 0;
				for (size_t I = 0; I < N; ++I) V = V << 8 | B[At + I];
				char Word[12] = {}; for (int I = CharsFor[N] - 1; I >= 0; --I) { Word[I] = Letters[V % 62]; V /= 62; }
				Out += Word;
			}
			return Out;
		}

		void PutName(Writer& W, const std::string& Name)
		{
			std::vector<int> All;
			for (size_t At = 0, Long = 1; At < Name.size(); At += Long) if (const int S = SignAt(Name, At, Long); S >= 0 && All.size() < 31) All.push_back(S);
			W.Put(unsigned(All.size()), 5); for (const int S : All) W.Put(unsigned(S), 7);
		}
		std::string GetName(Reader& R, int Most)
		{
			std::string Out;
			for (int N = R.Upto(5, Most); N > 0 && !R.bBad; --N) Out += Signs[R.Upto(7, SignCount-1)];
			return Out;
		}
		unsigned Cell(float V, float From) { return unsigned(std::max(0.f, (V - From) / GridStep + .5f)); }
		Point GetPoint(Reader& R, float West, float East, float Back, float Front)
		{
			const Point P{ float(R.Get(8)) * GridStep, 96 + float(R.Get(7)) * GridStep };
			if (P.X < West || P.X > East || P.Y < Back || P.Y > Front) R.bBad = true;
			return P;
		}
		void PutPoint(Writer& W, Point P) { W.Put(Cell(P.X, 0), 8); W.Put(Cell(P.Y, 96), 7); }

		/** Version 1. */
		Draft Read1(Reader& R)
		{
			Draft D;
			D.Name = GetName(R, Draft::MostLetters); D.By = GetName(R, 16);
			D.Look = R.Upto(6, DressKinds-1); D.Shore = R.Upto(2, ShoreKinds-1); D.Hills = R.Upto(2, HillKinds-1); D.Happens = R.Upto(5, HappeningKinds-1); D.Law = R.Upto(4, HabitKinds-1);
			const int Roads = R.Upto(2, Draft::MostRoads);
			if (!Roads) R.bBad = true;
			for (int I = 0; I < Roads && !R.bBad; ++I)
			{
				std::vector<Point> Road;
				const int Side = R.Upto(2, 2); const float Where = float(R.Get(8)) * GridStep;
				if (Side == 2 ? Where < 200 || Where > EastEnd - 80 : Where < 200 || Where > 880) R.bBad = true;
				Road.push_back(Side == 2 ? Point{ Where, FrontSea } : Point{ Side ? EastSea : WestSea, Where });
				for (int N = R.Upto(5, Draft::MostCorners - 2); N > 0 && !R.bBad; --N) Road.push_back(GetPoint(R, WestEnd, EastEnd, BackEnd, FrontEnd));
				Road.push_back(I ? D.Roads[0].back() : GetPoint(R, WestEnd, EastEnd, BackEnd, FrontEnd));
				D.Roads.push_back(std::move(Road));
			}
			D.bTide = R.Get(1) != 0;
			for (int N = R.Upto(5, Draft::MostWater); N > 0 && !R.bBad; --N) { const Point P = GetPoint(R, 80, 1400, 120, 968); D.Water.push_back({ P, WaterSizes[R.Upto(2, 2)] }); }
			D.bSquares = R.Get(1) != 0;
			if (D.bSquares) for (int N = R.Upto(4, Draft::MostSquares); N > 0 && !R.bBad; --N) { const Point P = GetPoint(R, 128, 1352, 184, 912); D.Squares.push_back({ P, R.Upto(3, int(ForXp)) }); }
			for (int I = 0; I < 12; ++I) if (R.Get(1)) D.Knob[I] = R.Upto(4, int(DialOf(Dial(I)).Values.size())-1);
			D.bNonstop = R.Get(1) != 0; D.bBoxes = R.Get(1) != 0; D.bPure = R.Get(1) != 0; D.bApart = R.Get(1) != 0; D.bProven = R.Get(1) != 0;
			// Everybody, or one bit for each
			if (R.Get(1)) { D.Towers = R.Get(24); if (D.Towers >> Kinds) R.bBad = true; }
			if (R.Get(1)) { D.Invited = R.Get(32); if (D.Invited >> GuestKinds) R.bBad = true; }
			if (R.Get(1)) { D.Kings = R.Get(16); if (D.Kings >> ChiefKinds) R.bBad = true; }
			for (int N = R.Upto(6, Draft::MostByHand); N > 0 && !R.bBad; --N)
			{
				HandWave W; W.Number = 1 + int(R.Get(7));
				for (int K = 1 + int(R.Get(2)); K > 0; --K)
				{
					Troop T; T.Who = int(R.Get(6)); if (T.Who >= 32 ? T.Who - 32 >= ChiefKinds : T.Who >= GuestKinds) { R.bBad = true; break; }
					T.Many = 1 + R.Upto(6, MostInTroop - 1); T.Gap = int(R.Get(3)); T.Start = int(R.Get(3)); W.Troops.push_back(T);
				}
				D.ByHand.push_back(std::move(W));
			}
			// What is left are the bits that fill the last byte, and nothing else.
			if (R.At + 8 <= R.Bytes.size() * 8) R.bBad = true;
			while (!R.bBad && R.At < R.Bytes.size() * 8) if (R.Get(1)) R.bBad = true;
			return D;
		}
	}

	std::string CleanName(const std::string& Text, int Most)
	{
		std::string Out; int Count = 0; bool bGap = false;
		for (size_t At = 0, Long = 1; At < Text.size() && At < 400 && Count < Most; At += Long)
		{
			const int S = SignAt(Text, At, Long);
			if (S < 0) continue;
			// One gap between words, and none at the ends
			if (S == 0) { bGap = Count > 0; continue; }
			if (bGap && Count + 1 < Most) { Out += ' '; ++Count; }
			bGap = false; Out += Signs[S]; ++Count;
		}
		return Out;
	}

	std::string WriteCode(const Draft& From)
	{
		Draft D = From; Mend(D);
		if (D.Roads.empty()) return {};
		Writer W;
		PutName(W, D.Name); PutName(W, D.By);
		W.Put(unsigned(D.Look), 6); W.Put(unsigned(D.Shore), 2); W.Put(unsigned(D.Hills), 2); W.Put(unsigned(D.Happens), 5); W.Put(unsigned(D.Law), 4);
		W.Put(unsigned(D.Roads.size()), 2);
		for (size_t I = 0; I < D.Roads.size(); ++I)
		{
			const auto& R = D.Roads[I]; const int Side = R[0].Y == FrontSea ? 2 : R[0].X == EastSea ? 1 : 0;
			W.Put(unsigned(Side), 2); W.Put(Cell(Side == 2 ? R[0].X : R[0].Y, 0), 8);
			W.Put(unsigned(R.size() - 2), 5); for (size_t K = 1; K + 1 < R.size(); ++K) PutPoint(W, R[K]);
			if (!I) PutPoint(W, R.back());
		}
		W.Put(D.bTide, 1);
		W.Put(unsigned(D.Water.size()), 5); for (const Pool& P : D.Water) { PutPoint(W, P.At); W.Put(P.Radius == WaterSizes[0] ? 0 : P.Radius == WaterSizes[1] ? 1 : 2, 2); }
		W.Put(D.bSquares, 1);
		if (D.bSquares) { W.Put(unsigned(D.Squares.size()), 4); for (const Square& Q : D.Squares) { PutPoint(W, Q.At); W.Put(unsigned(Q.Kind), 3); } }
		static_assert(Dials == 12 && Kinds <= 24 && GuestKinds <= 32 && ChiefKinds <= 16, "Another dial, or more of something than fits: that is a new version of the codes");
		for (int I = 0; I < Dials; ++I) { const bool bOther = D.Knob[I] != DialOf(Dial(I)).Usual; W.Put(bOther, 1); if (bOther) W.Put(unsigned(D.Knob[I]), 4); }
		for (const bool B : { D.bNonstop, D.bBoxes, D.bPure, D.bApart, D.bProven }) W.Put(B, 1);
		const auto Some = [&W](unsigned Mask, int Count, int Bits) { const bool bAll = Mask == (1u << Count) - 1; W.Put(!bAll, 1); if (!bAll) W.Put(Mask, Bits); };
		Some(D.Towers, Kinds, 24); Some(D.Invited, GuestKinds, 32); Some(D.Kings, ChiefKinds, 16);
		W.Put(unsigned(D.ByHand.size()), 6);
		for (const HandWave& H : D.ByHand)
		{
			W.Put(unsigned(H.Number - 1), 7); W.Put(unsigned(H.Troops.size() - 1), 2);
			for (const Troop& T : H.Troops) { W.Put(unsigned(T.Who), 6); W.Put(unsigned(T.Many - 1), 6); W.Put(unsigned(T.Gap), 3); W.Put(unsigned(T.Start), 3); }
		}
		std::vector<uint8_t> All{ uint8_t(Version), uint8_t(W.Bytes.size() >> 8), uint8_t(W.Bytes.size() & 255), 0, 0, 0 };
		All.insert(All.end(), W.Bytes.begin(), W.Bytes.end());
		const unsigned S = Sum(All, HeadBytes); All[3] = uint8_t(S >> 16); All[4] = uint8_t(S >> 8 & 255); All[5] = uint8_t(S & 255);
		return "ISLE" + Spell(All);
	}

	Reading ReadCode(const std::string& Whole, Draft& Out, bool bUnfinished)
	{
		const std::string Text = Whole.substr(0, MostText);
		Reading Worst = Reading::NoCode;
		size_t From = 0;
		for (int Try = 0; Try < MostTries; ++Try)
		{
			const size_t At = Text.find("ISLE", From); if (At == std::string::npos) break;
			From = At + 4;
			// Chats break long words into lines and put signs in front of them, so everything that can't belong to a code is skipped.
			std::string Clean;
			for (size_t I = From; I < Text.size() && Clean.size() < TextLong(MostBytes + HeadBytes); ++I) if (Text[I] && std::strchr(Letters, Text[I])) Clean += Text[I];
			std::vector<uint8_t> B;
			if (Clean.size() < 12 || !Unspell(Clean.substr(0, 11), 8, B)) continue;
			if (Worst == Reading::NoCode) Worst = Reading::Broken;
			const size_t Long = size_t(B[1]) << 8 | B[2]; const int Made = B[0];
			if (Made < 1 || Long < 8 || Long > size_t(MostBytes) || !Unspell(Clean, Long + HeadBytes, B)) continue;
			if (Sum(B, HeadBytes) != (unsigned(B[3]) << 16 | unsigned(B[4]) << 8 | B[5])) continue;
			if (Made > Version) { Worst = Reading::Newer; continue; }
			B.erase(B.begin(), B.begin() + HeadBytes);
			Reader R{ B };
			Draft D = Read1(R);
			if (R.bBad) continue;
			const bool bProven = D.bProven;
			Mend(D);
			if (!bUnfinished && !Playable(D)) { Worst = Reading::Unplayable; continue; }
			D.bProven = bProven;
			Out = std::move(D);
			return Reading::Good;
		}
		return Worst;
	}
}
