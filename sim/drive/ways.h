// Where a car can drive on a map: a grid of 1 m, with more than one floor under bridges, and the way from everywhere to a place.
#pragma once
#include "car.h"
#include <queue>

struct Ways {
	struct Node { float z; int cell; int next[8]; float room; uint8 surf; bool wet; };
	const Level& L; double x0, y0; int nx, ny; std::vector<Node> nodes; std::vector<int> first; // nodes of a cell, from the top down
	static constexpr int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};

	explicit Ways(const Level& l) : L(l) {
		const Mesh& M = L.M; x0 = std::max(M.x0, L.low.X); y0 = std::max(M.y0, L.low.Y); nx = int((std::min(L.high.X, M.x0 + M.nx * M.CELL) - x0) / 100); ny = int((std::min(L.high.Y, M.y0 + M.ny * M.CELL) - y0) / 100); first.assign(size_t(nx) * ny + 1, 0);
		struct Cut { double z; bool up; double slope; uint8 surf; }; std::vector<Cut> cuts;
		for (int c = 0; c < nx * ny; ++c) {
			first[c] = (int)nodes.size(); const double x = x0 + (c % nx + .5) * 100 + .13, y = y0 + (c / nx + .5) * 100 + .17; cuts.clear();
			M.cells(x, y, x, y, [&](size_t k) { for (int i = M.first[k]; i < M.first[k + 1]; ++i) { const Tri& t = M.tris[M.items[i]]; if (M.role[t.piece] == 4 || x < t.lo[0] || x > t.hi[0] || y < t.lo[1] || y > t.hi[1] || std::abs(t.n.Z) < 1e-3) continue; const FVector p(x, y, t.a.Z - ((x - t.a.X) * t.n.X + (y - t.a.Y) * t.n.Y) / t.n.Z); if (UWorld::inside(t, p)) cuts.push_back({p.Z, t.n.Z > 0, std::abs(t.n.Z), uint8(t.surf)}); } });
			std::sort(cuts.begin(), cuts.end(), [](auto& a, auto& b) { return a.z > b.z; });
			for (size_t i = 0; i < cuts.size(); ++i) if (cuts[i].up && cuts[i].slope > .8 && (i == 0 || (!cuts[i - 1].up && cuts[i - 1].z - cuts[i].z > 260))) { Node n; n.z = cuts[i].z; n.cell = c; n.room = 99; n.surf = cuts[i].surf; n.wet = L.water - n.z > 50; nodes.push_back(n); }
		}
		first[size_t(nx) * ny] = (int)nodes.size(); std::vector<uint8> shut(nodes.size(), 0);
		for (const Tri& t : M.tris) if (std::abs(t.n.Z) < .6) { // walls, posts and trunks
			const int a = std::max(0, int((t.lo[0] - x0) / 100)), b = std::min(nx - 1, int((t.hi[0] - x0) / 100)), c = std::max(0, int((t.lo[1] - y0) / 100)), d = std::min(ny - 1, int((t.hi[1] - y0) / 100)); const double flat = std::hypot(t.n.X, t.n.Y);
			for (int y = c; y <= d; ++y) for (int x = a; x <= b; ++x) { const double mx = x0 + (x + .5) * 100, my = y0 + (y + .5) * 100; if (std::abs((mx - t.a.X) * t.n.X + (my - t.a.Y) * t.n.Y) > (75 + 50) * flat + (t.hi[2] - t.lo[2]) * std::abs(t.n.Z)) continue; for (int i = first[y * nx + x]; i < first[y * nx + x + 1]; ++i) if (t.lo[2] < nodes[i].z + 220 && t.hi[2] > nodes[i].z + 45) shut[i] = 1; }
		}
		for (int i = 0; i < (int)nodes.size(); ++i) { Node& n = nodes[i]; const int x = n.cell % nx, y = n.cell / nx; for (int k = 0; k < 8; ++k) { n.next[k] = -1; const int u = x + DX[k], v = y + DY[k]; if (u < 0 || v < 0 || u >= nx || v >= ny || shut[i]) continue; for (int j = first[v * nx + u]; j < first[v * nx + u + 1]; ++j) if (!shut[j] && std::abs(nodes[j].z - n.z) < (k % 2 ? 90 : 64)) { n.next[k] = j; break; } } }
		std::queue<int> q; for (int i = 0; i < (int)nodes.size(); ++i) { bool rim = false; for (int k = 0; k < 8; ++k) rim |= nodes[i].next[k] < 0; if (rim) { nodes[i].room = 0; q.push(i); } }
		while (!q.empty()) { const int i = q.front(); q.pop(); for (int k = 0; k < 8; k += 2) { const int j = nodes[i].next[k]; if (j >= 0 && nodes[j].room > nodes[i].room + 1) { nodes[j].room = nodes[i].room + 1; q.push(j); } } }
	}
	int at(const FVector& p, double high = 400) const { // the floor right below a point
		const int x = int(std::floor((p.X - x0) / 100)), y = int(std::floor((p.Y - y0) / 100)); if (x < 0 || y < 0 || x >= nx || y >= ny) return -1; int best = -1; double d = high; const int c = y * nx + x; for (int i = first[c]; i < first[c + 1]; ++i) if (const double e = std::abs(nodes[i].z - p.Z); e < d) { d = e; best = i; } return best;
	}
	FVector place(int i) const { const Node& n = nodes[i]; return {x0 + (n.cell % nx + .5) * 100, y0 + (n.cell / nx + .5) * 100, n.z}; }
	bool open(int i) const { return i >= 0 && nodes[i].room >= 1 && !nodes[i].wet; }
	int nearOpen(const FVector& p, int reach = 14) const { int best = -1; double d = 1e18; for (int y = -reach; y <= reach; ++y) for (int x = -reach; x <= reach; ++x) { const int i = at(p + FVector(x * 100, y * 100, 0), 500); if (open(i)) if (const double e = x * x + y * y; e < d) { d = e; best = i; } } return best; }
	/** Metres to a place from everywhere, a bit longer close to walls and off the road, so ways keep to the roads and to the middle. */
	std::vector<float> to(int goal) const {
		std::vector<float> D(nodes.size(), 1e9f); using P = std::pair<float, int>; std::priority_queue<P, std::vector<P>, std::greater<P>> q; D[goal] = 0; q.push({0, goal});
		while (!q.empty()) { const auto [d, i] = q.top(); q.pop(); if (d > D[i]) continue; for (int k = 0; k < 8; ++k) { const int j = nodes[i].next[k]; if (!open(j)) continue; const Node& n = nodes[j]; const float e = d + (k % 2 ? 1.414f : 1.f) * ((n.room < 3 ? 2.5f : n.room < 5 ? 1.4f : 1.f) + (n.surf ? .35f : 0.f) + 2.f * std::abs(n.z - nodes[i].z) * .01f); if (e < D[j]) { D[j] = e; q.push({e, j}); } } }
		return D;
	}
	/** Straight on this floor without meeting a wall. */
	bool clear(int i, int goal) const {
		const FVector a = place(i), b = place(goal); const int n = std::max(1, int((b - a).Size2D() / 70)); int at = i; for (int s = 1; s <= n; ++s) { const FVector p = a + (b - a) * (double(s) / n); const int c = int((p.Y - y0) / 100) * nx + int((p.X - x0) / 100); if (c == nodes[at].cell) continue; int j = -1; for (int k = 0; k < 8; ++k) if (nodes[at].next[k] >= 0 && nodes[nodes[at].next[k]].cell == c) j = nodes[at].next[k]; if (!open(j)) return false; at = j; } return true;
	}
	/** The point to steer for: as far along the way as can be reached in a straight line. */
	int ahead(const std::vector<float>& D, int i, double metres) const {
		int j = i, best = i, last = i; double gone = 0; for (int s = 0; s < 60 && gone < metres; ++s) { int to = -1; float d = D[j]; for (int k = 0; k < 8; ++k) if (const int m = nodes[j].next[k]; m >= 0 && D[m] < d) { d = D[m]; to = m; } if (to < 0) break; j = to; gone += 1.2; if (s % 3 == 2) { if (!clear(i, j)) break; best = j; } last = j; } return best == i ? last : best;
	}
};
