#pragma once

#include "CoreMinimal.h"

/** Finds places on the screen where nothing else is. Only sums, so the harness can try every direction at every HUD size: harness/RiskTests.cpp, arrows_keep_apart. */
namespace SignRoom
{
	/** Whether this point lies in none of the boxes. On the edge is fine. */
	inline bool IsFree(FVector2f P, const TArray<FBox2f>& Taken)
	{
		for (const FBox2f& B : Taken) if (P.X > B.Min.X + .01f && P.X < B.Max.X - .01f && P.Y > B.Min.Y + .01f && P.Y < B.Max.Y - .01f) return false;
		return true;
	}

	/** The free point closest to Want. It always lies at Want's own height or beside it, or on the edges of boxes, so only those are tried. */
	inline bool Nearest(FVector2f Want, const FBox2f& Within, const TArray<FBox2f>& Taken, FVector2f& Out)
	{
		const FVector2f From(FMath::Clamp(Want.X, Within.Min.X, Within.Max.X), FMath::Clamp(Want.Y, Within.Min.Y, Within.Max.Y));
		if (IsFree(From, Taken)) { Out = From; return true; }
		TArray<float> Xs, Ys;
		Xs.Add(From.X); Ys.Add(From.Y);
		for (const FBox2f& B : Taken)
		{
			for (const float X : { B.Min.X, B.Max.X }) if (X >= Within.Min.X && X <= Within.Max.X) Xs.Add(X);
			for (const float Y : { B.Min.Y, B.Max.Y }) if (Y >= Within.Min.Y && Y <= Within.Max.Y) Ys.Add(Y);
		}
		float Best = MAX_flt;
		for (const float X : Xs) for (const float Y : Ys)
		{
			const float Away = FMath::Square(X - From.X) + FMath::Square(Y - From.Y);
			if (Away < Best && IsFree(FVector2f(X, Y), Taken)) { Best = Away; Out = FVector2f(X, Y); }
		}
		return Best < MAX_flt;
	}

	inline bool Touch(const FBox2f& A, const FBox2f& B) { return A.Min.X < B.Max.X && B.Min.X < A.Max.X && A.Min.Y < B.Max.Y && B.Min.Y < A.Max.Y; }

	/** The place closest to Spot where a mark that reaches so far to its sides, up and down touches no sign, never farther away than Most. */
	inline bool Beside(FVector2f Spot, float Half, float Above, float Below, const TArray<FBox2f>& Signs, FVector2f Sheet, float Most, FVector2f& Out)
	{
		TArray<FBox2f> No;
		for (const FBox2f& B : Signs) No.Add(FBox2f(B.Min - FVector2f(Half, Below), B.Max + FVector2f(Half, Above)));
		return Nearest(Spot, FBox2f(FVector2f(Half, Above), Sheet - FVector2f(Half, Below)), No, Out) && FVector2f::Distance(Out, Spot) <= Most;
	}

	/** Signs of one size that belong to places close together, by their upper left corners. Each one moves aside for those before it, but never farther than Most: then it stays where it belongs. */
	inline TArray<FVector2f> Apart(const TArray<FVector2f>& Want, FVector2f Size, float Gap, float Most)
	{
		const FBox2f All(FVector2f(-1e5f, -1e5f), FVector2f(1e5f, 1e5f));
		const FVector2f Room(Size.X + Gap, Size.Y + Gap);
		TArray<FVector2f> Out;
		TArray<FBox2f> Taken;
		for (const FVector2f& W : Want)
		{
			FVector2f At = W, Found;
			if (Nearest(W, All, Taken, Found) && FVector2f::Distance(Found, W) <= Most) At = Found;
			Out.Add(At);
			Taken.Add(FBox2f(At - Room, At + Room));
		}
		return Out;
	}

	/** A badge at a sign: above it if nothing is there, or else on the first side that is free. It hops, so it needs a little more room upwards. Taken gets its place. */
	inline FVector2f Badge(FVector2f Sign, FVector2f Size, FVector2f Of, float Wide, TArray<FBox2f>& Taken)
	{
		const FVector2f Sides[6] = { Sign + FVector2f((Size.X - Of.X) * .5f, -50.f), Sign + FVector2f(-8.f, -50.f), Sign + FVector2f(Size.X - Of.X + 8.f, -50.f),
			Sign + FVector2f(Size.X + 12.f, 12.f), Sign + FVector2f(-Of.X - 12.f, 12.f), Sign + FVector2f((Size.X - Of.X) * .5f, Size.Y + 24.f) };
		const auto BoxAt = [Of](FVector2f At) { return FBox2f(At - FVector2f(4.f, 17.f), At + Of + FVector2f(4.f, 5.f)); };
		int32 Best = 0;
		for (int32 i = 0; i < 6; ++i)
		{
			const FBox2f Mine = BoxAt(Sides[i]);
			bool bFree = Mine.Min.X >= 0.f && Mine.Max.X <= Wide;
			for (const FBox2f& B : Taken) bFree = bFree && !Touch(Mine, B);
			if (bFree) { Best = i; break; }
		}
		Taken.Add(BoxAt(Sides[Best]));
		return Sides[Best];
	}

	/** The arrows at the edge of the screen: each one gets a place of its own, clear of the signs and of the arrows before it. */
	struct FArrows
	{
		/** The sheet, and how big signs are on it. Few signs are smaller, and so is the room they need in the corners. */
		float Wide = 1920.f, High = 1080.f, K = 1.f;
		bool bFew = false;
		/** What a phone's round corners and its camera take at the left and right edge, in units of the sheet. */
		float SafeLeft = 0.f, SafeRight = 0.f;
		/** The signs at the top middle: half their width, and their lower edge. */
		FVector2f Top = FVector2f(0.f, 0.f);
		/** Words at the left edge: how far to the right they reach, or 0. And the sign of a weapon that learned its trick, above the slots: how wide. */
		float Call = 0.f, Learned = 0.f;
		/** The story of the last wave, the endless record under the map, and the tank's cry for help. */
		bool bTold = false, bRecord = false, bLeaks = false;
		/** The two things to throw, above the loadout: how high their upper edge is over the lower edge of the sheet, or 0 when they aren't there. */
		float Items = 0.f;
		/** How far in they reach, the top of a learned trick, and the count of the last throw: how far in, and its top. All in pixels of the small sheet, like Items. 0: no count right now. */
		float ItemsWide = 322.f, LearnedTop = 490.f, Tally = 0.f, TallyTop = 0.f;
		/** The sign at the race's gate, when arrows make room for it. */
		bool bGate = false;
		FVector2f GateAt = FVector2f(0.f, 0.f), GateSize = FVector2f(0.f, 0.f);
		/** What the arrows and the tags over chests cover so far, words and all. */
		TArray<FBox2f> Placed;
		int32 Drawn = 0;
		/** So far a chest's tag may stand from its place. The list of keys is wide, and the tag comes out beside it. */
		float TagMost = 260.f;

		/** Long calls climb to the right, because they hang at an angle. */
		float CallTop() const { return 670.f + FMath::Max(0.f, Call - 940.f) * .08f; }
		float Upper() const { return 300.f * K; }
		float Aside() const { return FMath::Max(bFew ? 490.f * K : 430.f, Top.X + 95.f * K); }
		bool OnGate(float X, float Y) const { return FMath::Abs(X - (GateAt.X + GateSize.X * .5f)) < GateSize.X * .5f + 64.f * K && Y + 96.f * K > GateAt.Y && Y - 96.f * K < GateAt.Y + GateSize.Y; }

		/** Where the arrow for this direction would like to be: at the edge, clear of the corners. */
		FVector2f Want(float Degrees) const
		{
			const float A = FMath::DegreesToRadians(Degrees), Dx = FMath::Sin(A), Dy = -FMath::Cos(A), X0 = Wide * .5f, Y0 = High * .5f, L = SafeLeft + 104.f * K, R = Wide - SafeRight - 104.f * K, Tp = Upper(), B = High - 104.f * K;
			float T = 1e9f;
			if (Dx > 0) T = FMath::Min(T, (R - X0) / Dx);
			if (Dx < 0) T = FMath::Min(T, (L - X0) / Dx);
			if (Dy > 0) T = FMath::Min(T, (B - Y0) / Dy);
			if (Dy < 0) T = FMath::Min(T, (Tp - Y0) / Dy);
			float X = X0 + Dx * T, Y = Y0 + Dy * T;
			if (Y > High - 330.f && FMath::Abs(X - X0) < 330.f) X = X0 + (X <= X0 + 1.f ? -250.f : 330.f); // clear of the car, which doesn't shrink
			if (Y > High - 330.f * K && X >= 590.f * K && X < 710.f * K) X = 710.f * K; // clear of the boost bar
			// Clear of the sign at the race's gate. The places beside the car lie on its ends, so the arrow waits above it.
			if (bGate && OnGate(X, Y)) Y = GateAt.Y - 100.f * K;
			if (X < 590.f * K && Y > High - 540.f * K) Y = High - 540.f * K; // clear of the signs for building and the trick
			if (X > Wide - 600.f * K && Y > High - 370.f * K) Y = High - 370.f * K;
			if (Y <= Tp + 1.f && FMath::Abs(X - X0) < Aside()) X = X0 + (X <= X0 ? -Aside() : Aside()); // clear of the wave's sign
			if (X > Wide - 420.f * K && Y < 430.f * K) Y = 430.f * K;
			if (X < 430.f * K && Y < 290.f * K) Y = 290.f * K;
			// Words at the left edge, like "Dustin is here!", go first. The arrow waits above or below them.
			if (Call > 0.f && X < FMath::Max(940.f, Call) * K && Y > High - 670.f * K) Y = High - 670.f * K;
			if (bTold && X < 700.f * K && Y < 440.f * K) Y = 440.f * K;
			return FVector2f(X, Y);
		}

		/** Where the middle of an arrow can't be. Half, Above and Below: how far it reaches with its words. When nothing else is left, only what floats and the signs at the top middle count. */
		TArray<FBox2f> Taken(float Half, float Above, float Below, bool bAll = true) const
		{
			const float X0 = Wide * .5f, Far = 1e5f;
			TArray<FBox2f> Out;
			const auto Add = [&Out](float X1, float Y1, float X2, float Y2) { Out.Add(FBox2f(FVector2f(X1, Y1), FVector2f(X2, Y2))); };
			if (bAll)
			{
				Add(X0 - 250.f, High - 330.f, X0 + 330.f, Far); // the car
				Add(590.f * K, High - 330.f * K, 710.f * K, Far); // the boost bar
				Add(-Far, High - 540.f * K, 590.f * K, Far);
				Add(Wide - 600.f * K, High - 370.f * K, Far, Far);
				Add(X0 - Aside(), -Far, X0 + Aside(), Upper() + 1.f);
				Add(Wide - 420.f * K, -Far, Far, 430.f * K);
				Add(-Far, -Far, 430.f * K, 290.f * K);
			}
			if (Top.Y > 0.f) Add(X0 - Top.X - Half - 3.f * K, -Far, X0 + Top.X + Half + 3.f * K, Top.Y + Above + 8.f * K);
			if (bLeaks) Add(X0 - 215.f * K - Half, -Far, X0 + 215.f * K + Half, 222.f * K + Above + 8.f * K);
			if (bAll && Call > 0.f) Add(-Far, High - CallTop() * K, FMath::Max(940.f * K, Call * K + Half), Far);
			if (Learned > 0.f) Add(Wide - (28.f + Learned) * K - Half, High - LearnedTop * K - Below, Far, Far);
			Add(Wide - 548.f * K - Half, High - 212.f * K - Below, Far, Far); // the loadout
			if (Items > 0.f) Add(Wide - ItemsWide * K - Half, High - Items * K - Below, Far, Far);
			if (Tally > 0.f) Add(Wide - Tally * K - Half, High - TallyTop * K - Below, Far, Far);
			if (bAll && bTold) Add(-Far, -Far, 700.f * K, 440.f * K);
			if (bAll && bRecord) Add(Wide - 276.f * K - Half, -Far, Far, 548.f * K + Above + 8.f * K);
			if (bAll && bGate) Add(GateAt.X - 64.f * K, GateAt.Y - 96.f * K, GateAt.X + GateSize.X + 64.f * K, GateAt.Y + GateSize.Y + 96.f * K);
			for (const FBox2f& O : Placed) Add(O.Min.X - Half, O.Min.Y - Below, O.Max.X + Half, O.Max.Y + Above);
			return Out;
		}

		/** The tag over a chest in view. It belongs there, so it only makes way for signs in the middle and for tags that are closer, and never far. Strict tags may give way to a smaller badge. */
		bool Tag(FVector2f Spot, float Half, float Above, float Below, FVector2f& Out, bool bStrict = false)
		{
			const float Far = 1e5f;
			TArray<FBox2f> No;
			const auto Add = [&No](float X1, float Y1, float X2, float Y2) { No.Add(FBox2f(FVector2f(X1, Y1), FVector2f(X2, Y2))); };
			if (Top.Y > 0.f) Add(Wide * .5f - Top.X - Half - 8.f, -Far, Wide * .5f + Top.X + Half + 8.f, Top.Y + Above + 8.f);
			if (Call > 0.f) Add(-Far, High - CallTop() * K - Below, Call * K + Half, High - 440.f * K + Above);
			if (Learned > 0.f) Add(Wide - (28.f + Learned) * K - Half, High - LearnedTop * K - Below, Far, Far);
			if (Items > 0.f) Add(Wide - ItemsWide * K - Half, High - Items * K - Below, Far, Far);
			if (Tally > 0.f) Add(Wide - Tally * K - Half, High - TallyTop * K - Below, Far, Far);
			for (const FBox2f& O : Placed) Add(O.Min.X - Half, O.Min.Y - Below, O.Max.X + Half, O.Max.Y + Above);
			Out = Spot;
			FVector2f Found;
			const bool bRoom = Nearest(Spot, FBox2f(FVector2f(Half, bStrict ? Above : 100.f), FVector2f(Wide - Half, High - (bStrict ? Below : 40.f))), No, Found);
			if (bRoom && FVector2f::Distance(Found, Spot) < TagMost) Out = Found;
			else if (bStrict || Placed.Num()) return false;
			Placed.Add(FBox2f(Out - FVector2f(Half + 4.f, Above + 4.f), Out + FVector2f(Half + 4.f, Below + 4.f)));
			return true;
		}

		/** The next arrow, the most urgent ones first. Without any room left it says no: one arrow less is better than two on top of each other. */
		bool Put(float Degrees, float Half, float Above, float Below, FVector2f& Out, bool bKeepSide = false)
		{
			TArray<FBox2f> No = Taken(Half, Above, Below);
			// Words can be wider than their arrow. Then they say how close to the edge it may come, or their first letter is cut off there.
			const float Reach = FMath::Max(104.f * K, Half + 6.f * K), L = SafeLeft + Reach, R = Wide - SafeRight - Reach;
			Out = Want(Degrees);
			Out.X = FMath::Clamp(Out.X, L, R);
			// Straight up or down means no side preference. Keep it centred
			// even with the top sign or another arrow in the way.
			if (bKeepSide && (Degrees == 180.f || Degrees == 0.f))
			{
				const float Mid = Wide * .5f;
				if (Degrees == 180.f)
				{
					// Down there it lies below the car, at the lower edge. Only signs and other arrows push it up.
					const FBox2f Foot(FVector2f(Mid, High - 330.f), FVector2f(Mid, High - 80.f * K));
					if (!Nearest(Foot.Max, Foot, Taken(Half, Above, Below, false), Out)) return false;
				}
				else
				{
					const FBox2f Centre(FVector2f(Mid, Upper()), FVector2f(Mid, High - 330.f));
					if (!Nearest(Centre.Min, Centre, No, Out)) return false;
				}
			}
			else if (!IsFree(Out, No))
			{
				// Whoever moves stays out of the middle, where the road is.
				No.Add(FBox2f(FVector2f(Wide * .5f - 330.f, -1e5f), FVector2f(Wide * .5f + 330.f, 1e5f)));
				FVector2f Found;
				const float Mid = Wide * .5f;
				const bool bLeft = Degrees > 180.f;
				const FBox2f Screen(FVector2f(bKeepSide && !bLeft ? Mid + Half : L, 290.f * K),
					FVector2f(bKeepSide && bLeft ? Mid - Half : R, High - 104.f * K));
				if (Nearest(Out, Screen, No, Found)) Out = Found;
				else if (Drawn && !bKeepSide) return false;
				else if (Nearest(Out, Screen, Taken(Half, Above, Below, false), Found)) Out = Found;
				else if (bKeepSide) return false;
			}
			++Drawn;
			const float Gap = 6.f * K;
			Placed.Add(FBox2f(Out - FVector2f(Half + Gap, Above + Gap), Out + FVector2f(Half + Gap, Below + Gap)));
			return true;
		}
	};
}
