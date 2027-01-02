// Finds the race courses of an island: three sets of gates on its roads and beaches, with a way between them that a real car can drive.
#include "TideRace.h"
#include "TideShape.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include <map>
#include <mutex>

namespace Tide
{
	namespace TideCoursesLocal
	{
		constexpr float Pi = 3.14159265f, M = Shape::Metre;
		float Bend(float A, float B) { float D = A-B; while (D > Pi) D -= 2*Pi; while (D < -Pi) D += 2*Pi; return std::abs(D); }
		float Clip(float A, float B, float X) { const float T = std::clamp((X-A)/(B-A),0.f,1.f); return T*T*(3-2*T); }
		float Head(Point A, Point B) { return std::atan2(B.Y-A.Y,B.X-A.X); }

		/** A place for a gate, looked at from one of its two sides. */
		struct Stop { Gate G; bool bRoad; };
		struct Leg { bool bIs = false; float Length = 0, First = 0, Last = 0, Off = 0, Climb = 0; int Jumps = 0; std::vector<Point> Path; };
		/** Always the same numbers, for the same course on every computer. */
		struct Luck { unsigned At; int Of(int N) { At = At*1664525u + 1013904223u; return int((At >> 8) % unsigned(std::max(N,1))); } };

		/** The roads, water and rocks of an island as one number, so that a changed island gets new courses. */
		unsigned long long Print(int Map)
		{
			unsigned long long Sum = 1469598103934665603ull;
			const auto Add = [&Sum](float V) { Sum = (Sum ^ (unsigned long long)(long long)(V*8)) * 1099511628211ull; };
			const auto Both = [&Add](Point P) { Add(P.X); Add(P.Y); };
			const Island& I = Islands[Map];
			for (const auto& R : I.Roads) { Add(-1); for (const Point& P : R) Both(P); }
			for (const auto* All : { &I.Pools, &I.Stands }) { Add(-2); for (const Pool& P : *All) { Both(P.At); Add(P.Radius); } }
			for (const Strip& S : I.Land) { Both(S.A); Both(S.B); Add(S.Radius); }
			for (const auto& R : Reliefs[Map].Corners) for (const float H : R) Add(H);
			for (const Hill& H : Reliefs[Map].Tops) { Both(H.At); Add(H.High); }
			return Sum;
		}
	}
	using namespace TideCoursesLocal;

	Point Gate::Ahead() const { return { std::cos(Heading),std::sin(Heading) }; }
	Point Gate::Post(int Side) const { const Point A = Ahead(); return At + Point{ -A.Y,A.X }*(Side ? Half : -Half); }
	float Gate::Crossed(Point A, Point B) const
	{
		const Point To = Ahead(), L = A-At, R = B-At;
		const float Before = L.X*To.X + L.Y*To.Y, After = R.X*To.X + R.Y*To.Y;
		if ((Before < 0) == (After < 0)) return -1;
		const float Share = Before/(Before-After);
		const Point On = L + (R-L)*Share;
		return std::abs(On.Y*To.X - On.X*To.Y) <= Half ? Share : -1;
	}

	int Terrain::Of(Point P) { return std::clamp(int(P.Y/Cell),0,H-1)*W + std::clamp(int(P.X/Cell),0,W-1); }
	float Terrain::At(Point P) const
	{
		const float X = std::clamp(P.X/Cell-.5f,0.f,W-1.001f), Y = std::clamp(P.Y/Cell-.5f,0.f,H-1.001f);
		const int I = int(X), J = int(Y); const float U = X-float(I), V = Y-float(J);
		const float* A = &High[size_t(J*W+I)];
		return (A[0]*(1-U)+A[1]*U)*(1-V) + (A[W]*(1-U)+A[W+1]*U)*V;
	}
	void Terrain::Feel(int Map)
	{
		// The same ground as harness/tide/shape.cpp draws, which is close to the one ATideLand builds.
		Shape S; S.Lay(Map);
		High.assign(size_t(W*H),0.f); Open.assign(size_t(W*H),0); Road.assign(size_t(W*H),0);
		const auto Railed = [&S](size_t R, size_t K) { for (size_t N = K > 4 ? K-4 : 0; N < std::min(K+5,S.Bridge[R].size()); ++N) if (S.Bridge[R][N]) return true; return false; };
		Spans.clear();
		for (size_t R = 0; R < S.Roads.size(); ++R) for (size_t K = 0; K < S.Bridge[R].size(); ++K) if (Railed(R,K)) for (int N = 0; N < 3; ++N) Spans.push_back(S.Roads[R].At((float(K)+float(N)/3)/M));
		std::vector<std::vector<Point>> Steps(S.Roads.size()); // every step of the roads once, not again for every cell
		for (size_t R = 0; R < S.Roads.size(); ++R) for (size_t K = 0; K < S.Climb[R].size(); ++K) Steps[R].push_back(S.Roads[R].At(float(K)/M));
		for (int I = 0; I < W*H; ++I)
		{
			const Point P = Mid(I);
			const float In = Inland(Map,P);
			float Close = 1.e6f, Near = 1.e9f; bool bOver = false, bRails = false;
			for (const Trail& R : S.Roads) Close = std::min(Close,R.From(P));
			if (In < -160 && Close > 90) { High[size_t(I)] = -4; continue; }
			if (Close < 90) for (size_t R = 0; R < S.Roads.size(); ++R) for (size_t K = 0; K < S.Climb[R].size(); ++K) if (const float DX = Steps[R][K].X-P.X, DY = Steps[R][K].Y-P.Y; DX*DX+DY*DY < Near) { Near = DX*DX+DY*DY; bOver = S.Bridge[R][K] != 0; bRails = Railed(R,K); }
			const float D = Close*M, Pond = ToPool(Map,P);
			float Z = S.Land(P)*Clip(-4.2f,-.4f,In*M);
			if (Pond < 0) Z = -2.5f; else if (In*M < -12) Z = -4;
			if (D < 9.3f && (!bOver || D < 4.5f)) Z = S.Way(P)*(1-Clip(5.5f,9.3f,D)) + Z*Clip(5.5f,9.3f,D);
			High[size_t(I)] = Z;
			bool bDry = In >= 14 && Pond > 2;
			if (Close <= 26 && (In >= -60 || bOver)) bDry = true; // over bridges
			if (bRails && Close > 18 && Close < 62) bDry = false; // and onto them only from their ends
			for (const Pool& X : Islands[Map].Stands) if (Distance(P,X.At) < X.Radius+20) bDry = false;
			for (const Trail& R : S.Roads) if (Distance(P,R.Nodes.back()) < 112) bDry = false;
			Open[size_t(I)] = bDry; Road[size_t(I)] = Close < 32;
		}
		East.assign(size_t(W*H),0.f); South.assign(size_t(W*H),0.f);
		for (int J = 1; J+1 < H; ++J) for (int I = 1; I+1 < W; ++I)
		{
			East[size_t(J*W+I)] = (High[size_t(J*W+I+1)]-High[size_t(J*W+I-1)])/(2*Cell*M);
			South[size_t(J*W+I)] = (High[size_t((J+1)*W+I)]-High[size_t((J-1)*W+I)])/(2*Cell*M);
		}
	}
	namespace TideCoursesLocal
	{
		struct Search
		{
			std::vector<float> Cost; std::vector<int> Back;
			/** From one place to everywhere, or only to a second one. */
			void Go(const Terrain& T, int From, int To, const std::vector<char>* Blocked)
			{
				constexpr int N = 16, W = Terrain::W, H = Terrain::H;
				static constexpr int DX[N] = { 1,-1,0,0, 1,1,-1,-1, 2,2,-2,-2, 1,-1,1,-1 }, DY[N] = { 0,0,1,-1, 1,-1,1,-1, 1,-1,1,-1, 2,2,-2,-2 };
				const auto Free = [&](int I) { return T.Open[size_t(I)] && !(Blocked && (*Blocked)[size_t(I)]); };
				Cost.assign(size_t(W*H),1.e9f); Back.assign(size_t(W*H),-1);
				std::vector<std::pair<float,int>> Heap{ { 0.f,From } };
				Cost[size_t(From)] = 0;
				while (!Heap.empty())
				{
					std::pop_heap(Heap.begin(),Heap.end(),std::greater<>());
					const auto [C,I] = Heap.back(); Heap.pop_back();
					if (C > Cost[size_t(I)]+1.e-4f) continue;
					if (I == To) return;
					const int X = I%W, Y = I/W;
					for (int K = 0; K < N; ++K)
					{
						const int A = X+DX[K], B = Y+DY[K], J = B*W+A;
						if (A < 0 || B < 0 || A >= W || B >= H || !Free(J)) continue;
						// Whatever lies between has to be open too.
						if (K >= 8) { if (!Free((Y+DY[K]/2)*W+X+DX[K]/2) || !Free((Y+DY[K]-DY[K]/2)*W+X+DX[K]-DX[K]/2)) continue; }
						else if (K >= 4 && (!Free(Y*W+A) || !Free(B*W+X))) continue;
						const float Far = std::sqrt(float(DX[K]*DX[K]+DY[K]*DY[K]))*Terrain::Cell;
						const float Up = (T.High[size_t(J)]-T.High[size_t(I)])/(Far*M);
						if (Up > .32f || Up < -.6f) continue; // a wall, or a cliff that would break the car
						// Along a bank it slides down sideways. A road is cut flat into it.
						const float Lean = T.Road[size_t(J)] ? 0.f : std::abs(T.South[size_t(J)]*float(DX[K])-T.East[size_t(J)]*float(DY[K]))*Terrain::Cell/Far;
						if (Lean > .32f) continue;
						float Takes = Far*(T.Road[size_t(J)] ? 1.f : 1.14f);
						if (Lean > .15f) Takes *= 1+(Lean-.15f)*4;
						if (Up > .14f) Takes *= 1+(Up-.14f)*5; else if (Up < -.3f) Takes *= 1+(-.3f-Up)*2;
						if (C+Takes < Cost[size_t(J)]) { Cost[size_t(J)] = C+Takes; Back[size_t(J)] = I; Heap.push_back({ C+Takes,J }); std::push_heap(Heap.begin(),Heap.end(),std::greater<>()); }
					}
				}
			}
			std::vector<Point> Way(int To) const
			{
				std::vector<Point> Out;
				if (Cost[size_t(To)] >= 1.e9f) return Out;
				for (int I = To; I >= 0; I = Back[size_t(I)]) Out.push_back(Terrain::Mid(I));
				std::reverse(Out.begin(),Out.end());
				return Out;
			}
		};
		/** Without the corners of the squares. */
		void Soften(std::vector<Point>& Way, int Times = 3)
		{
			for (int K = 0; K < Times; ++K) { auto Was = Way; for (size_t I = 1; I+1 < Way.size(); ++I) Way[I] = (Was[I-1]+Was[I]*2+Was[I+1])*.25f; }
		}
		Leg Look(const Terrain& T, std::vector<Point> Way)
		{
			Leg L;
			if (Way.size() < 3) return L;
			Soften(Way);
			L.bIs = true;
			for (size_t I = 1; I < Way.size(); ++I)
			{
				const float D = Distance(Way[I],Way[I-1]), Z = T.At(Way[I])-T.At(Way[I-1]);
				L.Length += D;
				if (!T.Road[size_t(Terrain::Of(Way[I]))]) L.Off += D;
				if (Z > 0) L.Climb += Z;
				if (Z < -.55f*D*M && (I < 2 || T.At(Way[I-1])-T.At(Way[I-2]) >= -.55f*Distance(Way[I-1],Way[I-2])*M)) ++L.Jumps;
			}
			const size_t N = Way.size(), K = std::min<size_t>(3,N-1);
			L.First = Head(Way[0],Way[K]); L.Last = Head(Way[N-1-K],Way[N-1]);
			L.Path = std::move(Way);
			return L;
		}
		/** What a course should be like. */
		struct Wish { float Length, Off; int Least, Most; float Jumps, Beach; };
		constexpr Wish Wishes[CoursesEach] = { { 2300,.12f,6,7,0,0 }, { 2700,.55f,6,8,1,0 }, { 3700,.35f,8,10,1,1 } };
		const char* const Names[CoursesEach][8] = {
			{ "Round the block", "Sunday drive", "Milk run", "School run", "Coffee run", "Paper round", "Post round", "Bread run" },
			{ "Across the lawn", "Short cuts", "Through the garden", "Crumpled map", "Sorry, flowers", "Not a road", "Bumpy luck", "Grass stains" },
			{ "The long way home", "Grand tour", "Scenic route", "Sand in the shoes", "Forgot the milk", "Every last corner", "Wrong exit", "Are we there yet" } };

		constexpr size_t Drawn = 40;
		/** How much of a course makes a real car nearly stop: hairpins, and steep climbs right behind them. */
		float Tight(const Course& C)
		{
			const auto V = Speeds(C,RealWheels(26),false);
			float Sum = 0;
			for (size_t I = 1; I+1 < V.size(); ++I) Sum += std::max(0.f,1-V[I]/125);
			// Coming round a bend right before a gate is where it gets missed.
			for (size_t G = 1; G < C.Gates.size(); ++G) if (const size_t D = size_t(C.Doors[G]); D >= 6) Sum += 4*std::max(0.f,Bend(Head(C.Line[D-6],C.Line[D]),C.Gates[G].Heading)-.45f);
			return Sum;
		}
		std::vector<Course> Find(int Map);
	}
	static bool DrawFrom(size_t First, float Turns, Course& C, const Terrain& T, const std::vector<char>* Blocked)
	{
		std::vector<Gate> Kept{ C.Gates[First] };
		std::vector<Point> Line{ C.Gates[First].At };
		std::vector<int> Doors{ 0 };
		constexpr float Straight = 44; // through every gate, and only then into the bend
		for (size_t I = First+1; I < C.Gates.size(); ++I)
		{
			const Gate &Was = Kept.back(), &Is = C.Gates[I];
			const auto Leg = T.Way(Was.At+Was.Ahead()*Straight,Is.At-Is.Ahead()*Straight,Blocked);
			if (Leg.size() < 2) continue; // walled in, so this gate stays dark
			// So does one that towers turned into a place to turn round on the spot.
			if (const size_t Few = std::min<size_t>(5,Leg.size()-1); Blocked && Few > 2 && (Bend(Head(Leg.front(),Leg[Few]),Was.Heading) > Turns || Bend(Head(Leg[Leg.size()-1-Few],Leg.back()),Is.Heading) > Turns)) continue;
			Line.push_back(Was.At+Was.Ahead()*(Straight*.5f));
			Line.insert(Line.end(),Leg.begin(),Leg.end());
			Line.push_back(Is.At-Is.Ahead()*(Straight*.5f));
			Line.push_back(Is.At);
			Doors.push_back(int(Line.size())-1);
			Kept.push_back(Is);
		}
		if (Kept.size() < 4) return false;
		Soften(Line,4);
		// The soft line cuts corners, and on a bridge that's the rail.
		for (Point& P : Line)
		{
			const Point* Is = nullptr; float Near = 46;
			for (const Point& Q : T.Spans) if (const float F = Distance(P,Q); F < Near) { Near = F; Is = &Q; }
			if (Is) P = P + (*Is-P)*.85f;
		}
		Soften(Line,1);
		float Long = 0;
		for (size_t I = 1; I < Line.size(); ++I) Long += Distance(Line[I],Line[I-1]);
		if (Long < C.Length*.35f) return false; // too little of it is left
		C.Gates = std::move(Kept); C.Line = std::move(Line); C.Doors = std::move(Doors); C.Length = Long;
		C.High.resize(C.Line.size());
		for (size_t I = 0; I < C.Line.size(); ++I) C.High[I] = T.At(C.Line[I])/M;
		return true;
	}
	bool Draw(Course& C, const Terrain& T, const std::vector<char>* Blocked)
	{
		// With the start between towers it begins at the next gate.
		for (const float Turns : { 2.1f,2.7f,3.0f }) for (size_t First = 0; First+4 <= C.Gates.size(); ++First) if (DrawFrom(First,Turns,C,T,Blocked)) return true;
		return false;
	}
	namespace TideCoursesLocal
	{
		std::vector<Course> Find(int Map)
		{
			const Terrain& T = TerrainOn(Map);
			std::vector<Trail> Roads;
			for (int I = 0; I < int(Islands[Map].Roads.size()); ++I) { Roads.emplace_back(); Roads.back().Layout(Map,I); }
			std::vector<Stop> Stops;
			const auto Fits = [&](Point P, float H, bool bWet = false)
			{
				// Flat enough from post to post, with room before and behind it.
				Gate G; G.At = P; G.Heading = H;
				if (std::any_of(Roads.begin(),Roads.end(),[P](const Trail& R) { return Distance(P,R.Nodes.back()) < 190; }) || !T.Open[size_t(Terrain::Of(P))]) return false;
				if (!bWet) if (Inland(Map,G.Post(0)) < 6 || Inland(Map,G.Post(1)) < 6) return false;
				for (const Point& Q : { G.Post(0),G.Post(1) }) { if (!bWet && std::abs(T.At(Q)-T.At(P)) > 1.6f) return false; if (!bWet) for (const Pool& X : Islands[Map].Pools) if (Distance(Q,X.At) < X.Radius+6) return false; for (const Pool& X : Islands[Map].Stands) if (Distance(Q,X.At) < X.Radius+12) return false; }
				for (const float S : { -46.f,46.f }) { const Point Q = P+G.Ahead()*S; if (!T.Open[size_t(Terrain::Of(Q))] || std::abs(T.At(Q)-T.At(P)) > 2.4f) return false; }
				for (const Stop& S : Stops) if (Distance(S.G.At,P) < 90) return false;
				return true;
			};
			// On an island of rocks and bridges the posts have to stand in the water.
			for (int Wet = 0; Wet < 2 && Stops.size() < 7; ++Wet) for (int R = 0; R < int(Roads.size()); ++R) for (float A = 150; A < Roads[size_t(R)].Length-170; A += 20)
			{
				const Point P = Roads[size_t(R)].At(A), Side = Roads[size_t(R)].Side(A);
				const float H = std::atan2(-Side.X,Side.Y);
				// Not in the middle of a bend, and where roads cross only if nobody has to guess which one is meant.
				const Point Q = Roads[size_t(R)].Side(A-50), S = Roads[size_t(R)].Side(A+50);
				if (Q.X*S.X+Q.Y*S.Y < .5f || !Fits(P,H,Wet != 0)) continue;
				Gate G; G.At = P; G.Heading = H; G.Way = R; G.Along = A;
				Stops.push_back({ G,true });
			}
			// The beach goes round the island a little inside its shore, where no tower can stand.
			for (int J = 0; J < Terrain::W*Terrain::H; ++J)
			{
				const Point P = Terrain::Mid(J);
				const float In = Inland(Map,P);
				if (In < 22 || In > 42) continue;
				const float DX = Inland(Map,P+Point{ 6,0 })-Inland(Map,P-Point{ 6,0 }), DY = Inland(Map,P+Point{ 0,6 })-Inland(Map,P-Point{ 0,6 });
				float Near = 1.e6f; for (const Trail& R : Roads) Near = std::min(Near,R.From(P));
				const float H = std::atan2(DX,-DY);
				// A post stands in the wet sand there.
				Gate G; G.At = P + Point{ DX,DY }*(12/std::max(std::sqrt(DX*DX+DY*DY),1.f)); G.Heading = H;
				if (Near < 110 || !Fits(G.At,H)) continue;
				Stops.push_back({ G,false });
			}
			const int N = int(Stops.size());
			if (N < 5) return {};
			std::vector<std::vector<Leg>> Legs; Legs.assign(size_t(N),std::vector<Leg>{ size_t(N) });
			Search Seek;
			for (int I = 0; I < N; ++I)
			{
				Seek.Go(T,Terrain::Of(Stops[size_t(I)].G.At),-1,nullptr);
				for (int J = 0; J < N; ++J)
				{
					const float Straight = Distance(Stops[size_t(I)].G.At,Stops[size_t(J)].G.At);
					const int To = Terrain::Of(Stops[size_t(J)].G.At);
					if (I == J || Straight < 200 || Straight > 760 || Seek.Cost[size_t(To)] > Straight*1.9f+160) continue;
					Legs[size_t(I)][size_t(J)] = Look(T,Seek.Way(To));
				}
			}
			std::vector<Course> Out;
			std::vector<std::vector<int>> Taken;
			for (int K = 0; K < CoursesEach; ++K)
			{
				const Wish& Want = Wishes[K];
				Luck Dice{ unsigned(Map*977+K*131+7) };
				struct Try_ { float Like; std::vector<int> Set; std::vector<float> Turns; };
				std::vector<Try_> Few;
				// On a small island with sharp bends it takes what there is.
				for (float Ease = 0; Ease < 7 && Few.empty(); ++Ease) for (int Try = 0; Try < 12000; ++Try)
				{
					std::vector<int> Set{ Dice.Of(N) };
					std::vector<float> Turns{ Stops[size_t(Set[0])].G.Heading + (Dice.Of(2) ? Pi : 0) };
					float Long = 0, Off = 0, Climb = 0, Rough = 0, Beach = 0; int Jumps = 0, Left = 0, Right = 0;
					const int Count = Want.Least + Dice.Of(Want.Most-Want.Least+1);
					while (int(Set.size()) < Count)
					{
						// Out of a few, the next one that flows best.
						int Next = -1; float Flows = 1.e9f, NextWay = 0;
						for (int Ask = 0; Ask < 7; ++Ask)
						{
							const int J = Dice.Of(N);
							const Leg& L = Legs[size_t(Set.back())][size_t(J)];
							if (!L.bIs || std::find(Ease < 1 || Set.size() < 4 ? Set.begin() : Set.end()-3,Set.end(),J) != Set.end()) continue; // a very small island is driven there and back
							const float H = Stops[size_t(J)].G.Heading, Way = Bend(L.Last,H) < Pi/2 ? H : H+Pi;
							const float Leaves = Bend(L.First,Turns.back()), Comes = Bend(L.Last,Way);
							if (Leaves > 1.35f+.3f*Ease || Comes > 1.1f+.25f*Ease) continue;
							const float Much = 1.5f*Leaves*Leaves + 1.5f*Comes*Comes + float(Dice.Of(100))*.01f + .8f*std::abs(L.Off/L.Length-Want.Off);
							if (Much < Flows) { Flows = Much; Next = J; NextWay = Way; }
						}
						if (Next < 0) break;
						const Leg& L = Legs[size_t(Set.back())][size_t(Next)];
						Long += L.Length; Off += L.Off; Climb += L.Climb; Jumps += L.Jumps;
						Rough += std::pow(Bend(L.First,Turns.back())+.1f,3.f) + std::pow(Bend(L.Last,NextWay)+.1f,3.f);
						const Point A = Stops[size_t(Set.back())].G.At, B = Stops[size_t(Next)].G.At;
						const float Side = std::cos(Turns.back())*(B.Y-A.Y) - std::sin(Turns.back())*(B.X-A.X);
						(Side > 0 ? Right : Left) += std::abs(Side) > 60;
						Beach += !Stops[size_t(Next)].bRoad;
						Set.push_back(Next); Turns.push_back(NextWay);
					}
					if (int(Set.size()) < std::max(4,Want.Least-std::max(0,int(Ease)-1))) continue;
					// Spread over the island, with bends to both sides, and not the same one as before.
					Point Low{ 9999,9999 }, High_{ 0,0 };
					for (const int I : Set) { const Point P = Stops[size_t(I)].G.At; Low = { std::min(Low.X,P.X),std::min(Low.Y,P.Y) }; High_ = { std::max(High_.X,P.X),std::max(High_.Y,P.Y) }; }
					int Same = 0; for (const auto& Was : Taken) for (const int I : Set) Same += std::find(Was.begin(),Was.end(),I) != Was.end();
					if (Same >= int(Set.size()) && Ease < 6) continue; // the same gates once more
					const float Like = 10 - 9*std::abs(Long/Want.Length-1)*2 - 7*std::abs(Off/Long-Want.Off) - 2.5f*Rough + 1.2f*float(std::min(Left,Right)) + .0016f*(High_.X-Low.X+High_.Y-Low.Y)
						+ 1.1f*Want.Jumps*float(std::min(Jumps,4)) - (Want.Jumps > 0 ? 0.f : 1.5f*float(Jumps)) + 1.3f*(Want.Beach > 0 ? std::min(Beach,3.f) : -.6f*Beach) - 1.1f*float(Same) - .02f*Climb;
					if (Few.size() == Drawn && Like <= Few.back().Like) continue;
					if (std::any_of(Few.begin(),Few.end(),[&](const Try_& F) { return F.Set == Set; })) continue;
					Few.insert(std::find_if(Few.begin(),Few.end(),[&](const Try_& F) { return F.Like < Like; }),{ Like,Set,Turns });
					if (Few.size() > Drawn) Few.pop_back();
				}
				// The best few are drawn, and the one that flows best for a real car wins.
				float Best = -1.e9f; Course Is; const std::vector<int>* Chosen = nullptr;
				for (const Try_& F : Few)
				{
					Course C; C.Name = Names[K][Map%8];
					for (size_t I = 0; I < F.Set.size(); ++I)
					{
						Gate G = Stops[size_t(F.Set[I])].G; G.Heading = F.Turns[I];
						while (G.Heading > Pi) G.Heading -= 2*Pi;
						while (G.Heading < -Pi) G.Heading += 2*Pi;
						C.Gates.push_back(G);
						if (!I) continue;
						const Leg& L = Legs[size_t(F.Set[I-1])][size_t(F.Set[I])];
						C.Climb += L.Climb; C.Off += L.Off; C.Jumps += L.Jumps;
					}
					if (!Draw(C,T)) continue;
					const float Like = F.Like - 1.2f*Tight(C);
					if (Like > Best) { Best = Like; Is = std::move(C); Chosen = &F.Set; }
				}
				if (!Chosen) continue;
				Taken.push_back(*Chosen);
				Out.push_back(std::move(Is));
			}
			return Out;
		}
	}

	std::vector<Point> Terrain::Way(Point From, Point To, const std::vector<char>* Blocked) const
	{
		const auto Closest = [&](Point P)
		{
			if (const int I = Of(P); Open[size_t(I)] && !(Blocked && (*Blocked)[size_t(I)])) return I;
			int Is = -1; float Near = 1.e9f;
			for (int I = 0; I < W*H; ++I) if (Open[size_t(I)] && !(Blocked && (*Blocked)[size_t(I)])) if (const float D = Distance(Mid(I),P); D < Near) { Near = D; Is = I; }
			return Is;
		};
		const int A = Closest(From), B = Closest(To);
		if (A < 0 || B < 0) return {};
		Search Seek; Seek.Go(*this,A,B,Blocked);
		auto Is = Seek.Way(B);
		if (Is.empty()) return Is;
		Is.front() = From; Is.back() = To;
		Soften(Is);
		return Is;
	}
	const Terrain& TerrainOn(int Map)
	{
		// The test programs play many games at once, and all of them ask here.
		static std::mutex One; const std::lock_guard<std::mutex> Alone(One);
		static std::map<unsigned long long,Terrain> Known;
		Terrain& T = Known[Print(Map)];
		if (T.High.empty()) T.Feel(Map);
		return T;
	}
	const std::vector<Course>& CoursesOn(int Map)
	{
		static std::mutex One; const std::lock_guard<std::mutex> Alone(One);
		static std::map<unsigned long long,std::vector<Course>> Known;
		const unsigned long long Is = Print(Map);
		if (const auto It = Known.find(Is); It != Known.end()) return It->second;
		return Known[Is] = Find(Map);
	}
}
