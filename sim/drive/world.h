// The map as triangles, and what a ball, a ray or the car's body meets on it. Only the front of a triangle is solid, as in the game.
#pragma once

struct Tri { FVector a, b, c, n; float lo[3], hi[3]; int piece; int surf; };

/** Triangles in square cells, shared by all cars. */
struct Mesh {
	static constexpr double CELL = 200;
	std::vector<Tri> tris; double x0 = 0, y0 = 0; int nx = 0, ny = 0;
	std::vector<int> first, items;
	std::vector<uint8> role; // of every piece: 0 thing, 1 ground, 2 trunk, 3 fades when it hides the car, 4 invisible wall that only the car's body meets

	bool load(const char* file) {
		FILE* f = fopen(file, "rb"); if (!f) return false; int n = 0; if (fread(&n, 4, 1, f) != 1) return false;
		std::vector<float> p(n * 9); std::vector<int> piece(n), surf(n); if (fread(p.data(), 4, n * 9, f) != size_t(n) * 9 || fread(piece.data(), 4, n, f) != size_t(n) || fread(surf.data(), 4, n, f) != size_t(n)) return false; fclose(f);
		tris.resize(n);
		for (int i = 0; i < n; ++i) {
			const auto at = [&](int k) { const float* q = &p[i * 9 + k * 3]; return FVector(q[0] * 100., q[1] * -100., q[2] * 100.); }; // the game mirrors Y, which also turns the triangles round
			Tri& t = tris[i]; t.a = at(0); t.b = at(2); t.c = at(1); t.n = ((t.b - t.a) ^ (t.c - t.a)); t.n = t.n / std::max(t.n.Size(), 1e-12); t.piece = piece[i]; t.surf = surf[i];
			for (int k = 0; k < 3; ++k) { const double v[3] = {k == 0 ? t.a.X : k == 1 ? t.a.Y : t.a.Z, k == 0 ? t.b.X : k == 1 ? t.b.Y : t.b.Z, k == 0 ? t.c.X : k == 1 ? t.c.Y : t.c.Z}; t.lo[k] = std::min({v[0], v[1], v[2]}) - .1; t.hi[k] = std::max({v[0], v[1], v[2]}) + .1; }
		}
		build(); return true;
	}
	void build() {
		double x1 = -1e18, y1 = -1e18; x0 = y0 = 1e18; for (auto& t : tris) { x0 = std::min<double>(x0, t.lo[0]); y0 = std::min<double>(y0, t.lo[1]); x1 = std::max<double>(x1, t.hi[0]); y1 = std::max<double>(y1, t.hi[1]); }
		nx = int((x1 - x0) / CELL) + 1; ny = int((y1 - y0) / CELL) + 1;
		const auto fill = [&](auto& list, auto box, std::vector<int>& start, std::vector<int>& out) {
			start.assign(size_t(nx) * ny + 1, 0);
			for (int pass = 0; pass < 2; ++pass) {
				for (int i = 0; i < (int)list.size(); ++i) { double l[2], h[2]; box(list[i], l, h); const int a = (l[0] - x0) / CELL, b = (h[0] - x0) / CELL, c = (l[1] - y0) / CELL, d = (h[1] - y0) / CELL; for (int y = c; y <= d; ++y) for (int x = a; x <= b; ++x) { const size_t k = size_t(y) * nx + x; if (!pass) ++start[k + 1]; else out[start[k]++] = i; } }
				if (!pass) { for (size_t k = 1; k < start.size(); ++k) start[k] += start[k - 1]; out.resize(start.back()); }
			}
			for (size_t k = start.size() - 1; k > 0; --k) start[k] = start[k - 1]; start[0] = 0;
		};
		fill(tris, [](const Tri& t, double* l, double* h) { l[0] = t.lo[0]; l[1] = t.lo[1]; h[0] = t.hi[0]; h[1] = t.hi[1]; }, first, items);
	}
	template <class F> void cells(double ax, double ay, double bx, double by, F f) const {
		const int a = std::max(0, (int)std::floor((ax - x0) / CELL)), b = std::min(nx - 1, (int)std::floor((bx - x0) / CELL)), c = std::max(0, (int)std::floor((ay - y0) / CELL)), d = std::min(ny - 1, (int)std::floor((by - y0) / CELL));
		for (int y = c; y <= d; ++y) for (int x = a; x <= b; ++x) f(size_t(y) * nx + x);
	}
};

inline FVector closest(const FVector& p, const Tri& t) {
	const FVector ab = t.b - t.a, ac = t.c - t.a, ap = p - t.a; const double d1 = ab | ap, d2 = ac | ap; if (d1 <= 0 && d2 <= 0) return t.a;
	const FVector bp = p - t.b; const double d3 = ab | bp, d4 = ac | bp; if (d3 >= 0 && d4 <= d3) return t.b;
	const double vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return t.a + ab * (d1 / (d1 - d3));
	const FVector cp = p - t.c; const double d5 = ab | cp, d6 = ac | cp; if (d6 >= 0 && d5 <= d6) return t.c;
	const double vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return t.a + ac * (d2 / (d2 - d6));
	const double va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return t.b + (t.c - t.b) * ((d4 - d3) / (d4 - d3 + d5 - d6));
	const double k = 1 / (va + vb + vc); return t.a + ab * (vb * k) + ac * (vc * k);
}

/** The world as one car sees it: it remembers what is near, and has its own sheet of water to surf on. */
struct UWorld {
	const Mesh& M; double skin = -1e9;
	struct Near { float lo[3], hi[3]; int tri; }; mutable std::vector<Near> near, close; mutable std::vector<uint32> seen; mutable uint32 stamp = 0; mutable FVector mid{1e18, 0, 0};
	explicit UWorld(const Mesh& m) : M(m), seen(m.tris.size(), 0) {}
	static constexpr double REACH = 520, SLACK = 120, TIGHT = 390; mutable FVector tight{1e18, 0, 0};

	/** Call it once per step: collects everything around the car, and again only after it has moved a bit. */
	void gather(const FVector& at) const {
		if (FVector::DistSquared(at, mid) >= SLACK * SLACK) around(at);
		close.clear(); const float x0 = at.X - TIGHT, x1 = at.X + TIGHT, y0 = at.Y - TIGHT, y1 = at.Y + TIGHT, z0 = at.Z - TIGHT, z1 = at.Z + TIGHT;
		for (const Near& t : near) if ((t.lo[0] < x1) & (t.hi[0] > x0) & (t.lo[1] < y1) & (t.hi[1] > y0) & (t.lo[2] < z1) & (t.hi[2] > z0)) close.push_back(t);
		tight = at;
	}
	void around(const FVector& at) const {
		mid = at; near.clear(); ++stamp;
		M.cells(at.X - REACH, at.Y - REACH, at.X + REACH, at.Y + REACH, [&](size_t k) {
			for (int i = M.first[k]; i < M.first[k + 1]; ++i) { const int j = M.items[i]; if (seen[j] == stamp) continue; seen[j] = stamp; const Tri& t = M.tris[j]; if (t.hi[2] > at.Z - REACH && t.lo[2] < at.Z + REACH && t.hi[0] > at.X - REACH && t.lo[0] < at.X + REACH && t.hi[1] > at.Y - REACH && t.lo[1] < at.Y + REACH) near.push_back({{t.lo[0], t.lo[1], t.lo[2]}, {t.hi[0], t.hi[1], t.hi[2]}, j}); }
		});
	}
	static bool inside(const Tri& t, const FVector& p) { return (((t.b - t.a) ^ (p - t.a)) | t.n) >= -1e-6 && (((t.c - t.b) ^ (p - t.b)) | t.n) >= -1e-6 && (((t.a - t.c) ^ (p - t.c)) | t.n) >= -1e-6; }

	/** A ball that moves from A by D and the first thing it meets. r 0 is a ray. A ball that touches something from the start stops at once, as in Unreal. */
	bool sweep(FHitResult& H, const FVector& A, const FVector& D, double r, bool camera = false) const {
		double best = 2, touch = r * r; FVector n, at; const double len2 = std::max(D | D, 1e-9); const Tri* hit = nullptr; bool start = false, wet = false;
		const float lo[3] = {float(std::min(A.X, A.X + D.X) - r), float(std::min(A.Y, A.Y + D.Y) - r), float(std::min(A.Z, A.Z + D.Z) - r)}, hi[3] = {float(std::max(A.X, A.X + D.X) + r), float(std::max(A.Y, A.Y + D.Y) + r), float(std::max(A.Z, A.Z + D.Z) + r)};
		if (!camera && D.Z < 0 && A.Z - r > skin) { const double t = (r + skin - A.Z) / D.Z; if (t >= 0 && t <= 1) { best = t; n = {0, 0, 1}; at = A + D * t; at.Z = skin; wet = true; } }
		const auto off = [&](const auto& t) { return (t.lo[0] > hi[0]) | (t.hi[0] < lo[0]) | (t.lo[1] > hi[1]) | (t.hi[1] < lo[1]) | (t.lo[2] > hi[2]) | (t.hi[2] < lo[2]); };
		const auto test = [&](const Tri& t) {
			if ((camera && M.role[t.piece] >= 2) || M.role[t.piece] == 4) return;
			const double dn = D | t.n, away = (A - t.a) | t.n;
			if (r > 0 && std::abs(away) < r) { const FVector c = closest(A, t); const double d = FVector::DistSquared(A, c); if (d < touch) { touch = d; start = true; best = 0; at = c; n = d > 1e-6 ? (A - c) / std::sqrt(d) : t.n; hit = &t; return; } }
			if (start || dn >= 0 || away < 0) return; // only from outside
			const double s = (r - away) / dn; if (s > best || s > 1) return;
			if (s >= 0) { const FVector p = A + D * s - t.n * r; if (inside(t, p)) { best = s; n = t.n; at = p; hit = &t; return; } }
			if (r <= 0) return;
			const FVector* P[3] = {&t.a, &t.b, &t.c};
			for (int k = 0; k < 3; ++k) {
				const FVector &e = *P[k], &f = *P[(k + 1) % 3]; const FVector d = f - e, m = A - e; const double dd = d | d, md = m | d, nd = D | d, a = dd * len2 - nd * nd, q0 = (m | m) - r * r, c = dd * q0 - md * md, b = dd * (m | D) - nd * md;
				if (a > 1e-9 && b < 0) { const double q = b * b - a * c; if (q >= 0) { const double s2 = (-b - std::sqrt(q)) / a, u = (md + s2 * nd) / dd; if (s2 >= 0 && s2 < best && s2 <= 1 && u >= 0 && u <= 1) { best = s2; n = t.n; at = e + d * u; hit = &t; } } }
				const double b2 = m | D; if (b2 < 0 && q0 >= 0) { const double e2 = b2 * b2 - len2 * q0; if (e2 >= 0) { const double s3 = (-b2 - std::sqrt(e2)) / len2; if (s3 >= 0 && s3 < best && s3 <= 1) { best = s3; n = t.n; at = e; hit = &t; } } }
			}
		};
		const auto within = [&](const FVector& m, double r) { return lo[0] > m.X - r && hi[0] < m.X + r && lo[1] > m.Y - r && hi[1] < m.Y + r && lo[2] > m.Z - r && hi[2] < m.Z + r; };
		if (within(tight, TIGHT)) { for (const Near& t : close) if (!off(t)) test(M.tris[t.tri]); }
		else if (within(mid, REACH)) { for (const Near& t : near) if (!off(t)) test(M.tris[t.tri]); }
		else { ++stamp; M.cells(lo[0], lo[1], hi[0], hi[1], [&](size_t k) { for (int i = M.first[k]; i < M.first[k + 1]; ++i) { const int j = M.items[i]; if (seen[j] == stamp) continue; seen[j] = stamp; if (!off(M.tris[j])) test(M.tris[j]); } }); }
		if (best > 1) return false;
		static const UPhysicalMaterial Kinds[6] = {{{0}}, {{1}}, {{2}}, {{3}}, {{4}}, {{5}}};
		if (hit) wet = false;
		H.Time = best; H.Distance = std::sqrt(len2) * best; H.ImpactNormal = n; H.ImpactPoint = at; H.bStartPenetrating = start; H.Piece = hit ? hit->piece : -1; H.PhysMaterial.Is = &Kinds[hit && !wet ? hit->surf + 1 : 0]; return true;
	}
	bool SweepSingleByChannel(FHitResult& H, const FVector& A, const FVector& B, const FQuat&, ECollisionChannel C, const FCollisionShape& S, const FCollisionQueryParams&) const { return sweep(H, A, B - A, S.r, C == ECC_Camera); }
	bool LineTraceSingleByChannel(FHitResult& H, const FVector& A, const FVector& B, ECollisionChannel C, const FCollisionQueryParams&) const { return sweep(H, A, B - A, 0, C == ECC_Camera); }
	/** The highest ground at a place, looking down from a height. */
	bool below(FHitResult& H, const FVector& From, double Deep = 40000) const { return sweep(H, From, FVector(0, 0, -Deep), 0); }
};
