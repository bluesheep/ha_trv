// Routes the wall box carrier board. make_board.py writes the input and reads the output.
//   g++ -O2 -std=c++17 -o route route.cpp && ./route < in.txt > out.txt
// Every net is routed in turn over a 0.2 mm grid. Nets may cross at first, but shared squares
// get dearer each round until none are shared. Tracks go on the back;
// the dear front layer stands for wire links, which run from hole to hole and never land on a part.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

const double G = 0.2, CLEAR = 0.37, EDGE = 0.55, VIA_R = 0.9;
const int CLASSES = 4;                                   // 0.5, 0.8, 1.0 mm tracks and link pads
const double HALF[CLASSES] = {0.25, 0.4, 0.5, VIA_R};
const int VIA = 3;
struct Pad { int net, layers; bool smd; vector<pair<double, double>> pts; };
struct Net { string name; int cls; vector<int> pads; };
int NX, NY, N;
double W, H;
vector<Pad> pads;
vector<Net> nets;
vector<int> fixed_[CLASSES][2];                          // 0 free, n only net n, -1 nobody
vector<short> used[CLASSES][2];
vector<float> past[2];
int id(int x, int y) { return y * NX + x; }

double dist(const vector<pair<double, double>>& p, double x, double y) {
    bool in = false;
    double best = 1e9;
    for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) {
        auto [ax, ay] = p[j];
        auto [bx, by] = p[i];
        if ((ay > y) != (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) in = !in;
        double dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
        double t = l ? clamp(((x - ax) * dx + (y - ay) * dy) / l, 0.0, 1.0) : 0;
        best = min(best, hypot(x - ax - t * dx, y - ay - t * dy));
    }
    return in ? 0 : best;
}
void claim(int& cell, int net) { cell = (cell == 0 || cell == net) ? net : -1; }

struct Route { vector<vector<int>> paths; vector<int> stamp[CLASSES][2]; };
vector<Route> routes;
vector<int> mark;
int tick = 0;
int cls_at(int net, int layer, int cell) {               // necks down only where the full width cannot fit
    for (int c = nets[net].cls; c >= 0; c--) {
        int f = fixed_[c][layer][cell];
        if (f == 0 || f == net) return c;
    }
    return -1;
}
bool via_ok(int net, int cell) {
    for (int l = 0; l < 2; l++) {
        int f = fixed_[VIA][l][cell];
        if (f != 0 && f != net) return false;
    }
    return true;
}
void stamp(int net, int sign) {
    Route& r = routes[net];
    if (sign > 0)
        for (int c = 0; c < CLASSES; c++)
            for (int l = 0; l < 2; l++) {
                tick++;
                auto& out = r.stamp[c][l];
                out.clear();
                auto disc = [&](int cell, double reach) {
                    int k = int(reach / G) + 1, x = cell % NX, y = cell / NX;
                    for (int j = max(0, y - k); j <= min(NY - 1, y + k); j++)
                        for (int i = max(0, x - k); i <= min(NX - 1, x + k); i++)
                            if (hypot(i - x, j - y) * G < reach - 1e-9 && mark[id(i, j)] != tick)
                                mark[id(i, j)] = tick, out.push_back(id(i, j));
                };
                for (auto& p : r.paths)
                    for (size_t i = 0; i < p.size(); i++) {
                        int cell = p[i] % N, layer = p[i] / N;
                        if (layer == l) disc(cell, HALF[cls_at(net, l, cell)] + HALF[c] + CLEAR);
                        if (i && p[i] / N != p[i - 1] / N) disc(cell, VIA_R + HALF[c] + CLEAR);
                    }
            }
    for (int c = 0; c < CLASSES; c++)
        for (int l = 0; l < 2; l++)
            for (int cell : r.stamp[c][l]) used[c][l][cell] += sign;
}

int main(int argc, char** argv) {
    int rounds = argc > 1 ? atoi(argv[1]) : 60, n, seed = argc > 2 ? atoi(argv[2]) : 0;
    cin >> W >> H;
    NX = int(W / G) + 1, NY = int(H / G) + 1, N = NX * NY;
    cin >> n;
    nets.push_back({"", 0, {}});
    for (int i = 0; i < n; i++) {
        Net t;
        cin >> t.name >> t.cls;
        nets.push_back(t);
    }
    cin >> n;
    for (int i = 0; i < n; i++) {                        // net -1: nothing may touch it
        Pad p;
        int k;
        cin >> p.net >> p.layers >> p.smd >> k;
        p.pts.resize(k);
        for (auto& q : p.pts) cin >> q.first >> q.second;
        pads.push_back(p);
        if (p.net > 0) nets[p.net].pads.push_back(i);
    }
    for (int l = 0; l < 2; l++) past[l].assign(N, 0);
    mark.assign(N, 0);
    for (int c = 0; c < CLASSES; c++)
        for (int l = 0; l < 2; l++) {
            fixed_[c][l].assign(N, 0);
            used[c][l].assign(N, 0);
            for (int y = 0; y < NY; y++)
                for (int x = 0; x < NX; x++)
                    if (min({x * G, y * G, W - x * G, H - y * G}) < EDGE + HALF[c]) fixed_[c][l][id(x, y)] = -1;
        }
    for (auto& p : pads) {
        double x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
        for (auto& q : p.pts) x0 = min(x0, q.first), x1 = max(x1, q.first), y0 = min(y0, q.second), y1 = max(y1, q.second);
        for (int y = max(0, int((y0 - 1.6) / G)); y <= min(NY - 1, int((y1 + 1.6) / G) + 1); y++)
            for (int x = max(0, int((x0 - 1.6) / G)); x <= min(NX - 1, int((x1 + 1.6) / G) + 1); x++) {
                double d = dist(p.pts, x * G, y * G);
                for (int c = 0; c < CLASSES; c++) {
                    bool near = d < HALF[c] + (p.net < 0 ? 0.02 : CLEAR - 0.01);
                    for (int l = 0; l < 2; l++)
                        if (near && (p.layers >> l & 1)) claim(fixed_[c][l][id(x, y)], p.net);
                }
                if (p.smd && d < VIA_R + 0.1) fixed_[VIA][0][id(x, y)] = fixed_[VIA][1][id(x, y)] = -1;
            }
    }
    routes.resize(nets.size());
    vector<int> order;
    for (size_t i = 1; i < nets.size(); i++)
        if (nets[i].pads.size() > 1) order.push_back(i);
    auto span = [&](int k) {
        double x0 = 1e9, x1 = -1e9;
        for (int p : nets[k].pads) x0 = min(x0, pads[p].pts[0].first), x1 = max(x1, pads[p].pts[0].first);
        return x1 - x0 + (seed ? (k * 7919 * seed) % 40 : 0);
    };
    sort(order.begin(), order.end(), [&](int a, int b) { return span(a) < span(b); });

    vector<float> cost(2 * N);
    vector<int> from(2 * N), seen(2 * N, 0), goal(2 * N, 0);
    int run = 0, best = 1 << 30;
    double press = 0.6;
    for (int round = 0; round < rounds; round++, press = min(press * 1.35, 400.0)) {
        for (int k : order) {
            if (round) stamp(k, -1);
            Route& r = routes[k];
            r.paths.clear();
            vector<vector<int>> cells;                   // grid squares inside each pad
            for (int p : nets[k].pads) {
                auto& q = pads[p];
                vector<int> in;
                double x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
                for (auto& t : q.pts) x0 = min(x0, t.first), x1 = max(x1, t.first), y0 = min(y0, t.second), y1 = max(y1, t.second);
                for (int y = max(0, int(ceil(y0 / G))); y <= min(NY - 1, int(y1 / G)); y++)
                    for (int x = max(0, int(ceil(x0 / G))); x <= min(NX - 1, int(x1 / G)); x++)
                        if (dist(q.pts, x * G, y * G) == 0 && hypot(x * G - (x0 + x1) / 2, y * G - (y0 + y1) / 2) < 0.35)
                            for (int l = 0; l < 2; l++)
                                if ((q.layers >> l & 1) && cls_at(k, l, id(x, y)) >= 0) in.push_back(l * N + id(x, y));
                if (in.empty()) fprintf(stderr, "no way into a pad of %s\n", nets[k].name.c_str());
                cells.push_back(in);
            }
            vector<char> done(cells.size(), 0);
            vector<int> tree = cells[0];
            for (size_t i = 0; i < cells.size(); i++) done[i] = cells[i] == cells[0];
            while (count(done.begin(), done.end(), 0)) {     // two pads can share a spot, so count them off
                run++;
                for (size_t i = 0; i < cells.size(); i++)
                    if (!done[i]) for (int c : cells[i]) goal[c] = run;
                priority_queue<pair<float, int>, vector<pair<float, int>>, greater<>> open;
                for (int c : tree) if (seen[c] != run) seen[c] = run, cost[c] = 0, from[c] = -1, open.push({0, c});
                int end = -1;
                while (!open.empty()) {
                    auto [d, s] = open.top();
                    open.pop();
                    if (d > cost[s] + 1e-6) continue;
                    if (goal[s] == run) { end = s; break; }
                    int l = s / N, cell = s % N, x = cell % NX, y = cell / NX, px = 0, py = 0;
                    if (from[s] >= 0 && from[s] / N == l) px = x - from[s] % N % NX, py = y - from[s] % N / NX;
                    auto go = [&](int t, float extra) {
                        float nd = d + extra;
                        if (seen[t] != run || nd < cost[t] - 1e-6) seen[t] = run, cost[t] = nd, from[t] = s, open.push({nd, t});
                    };
                    for (int dy = -1; dy <= 1; dy++)
                        for (int dx = -1; dx <= 1; dx++) {
                            int u = x + dx, v = y + dy;
                            if ((!dx && !dy) || u < 0 || v < 0 || u >= NX || v >= NY) continue;
                            int c = cls_at(k, l, id(u, v));
                            if (c < 0) continue;
                            float w = (1 + past[l][id(u, v)]) * (1 + press * used[c][l][id(u, v)]);
                            w *= (l ? 1.0f : 2.0f) * (1 + 1.5f * (nets[k].cls - c)) * (dx && dy ? 1.4142f : 1.0f);
                            if (px || py) w += (px == dx && py == dy) ? 0 : (px * dx + py * dy > 0 ? 0.25f : 2.0f);
                            go(l * N + id(u, v), w);
                        }
                    if (via_ok(k, cell) && cls_at(k, 1 - l, cell) >= 0)
                        go((1 - l) * N + cell, 60 * (1 + press * (used[VIA][0][cell] + used[VIA][1][cell])) + 6 * past[l][cell]);
                }
                if (end < 0) { fprintf(stderr, "no path for %s\n", nets[k].name.c_str()); return 1; }
                vector<int> path;
                for (int s = end; s >= 0; s = from[s]) path.push_back(s);
                r.paths.push_back(path);
                for (int s : path) tree.push_back(s);
                for (size_t i = 0; i < cells.size(); i++)
                    if (!done[i] && find(cells[i].begin(), cells[i].end(), end) != cells[i].end()) {
                        done[i] = 1;
                        tree.insert(tree.end(), cells[i].begin(), cells[i].end());
                    }
            }
            stamp(k, 1);
        }
        int clash = 0;
        string who;
        for (int k : order) {
            stamp(k, -1);
            int mine = 0;
            for (auto& p : routes[k].paths)
                for (size_t i = 0; i < p.size(); i++) {
                    int l = p[i] / N, cell = p[i] % N, u = used[cls_at(k, l, cell)][l][cell];
                    if (i && p[i - 1] / N != l) u += used[VIA][0][cell] + used[VIA][1][cell];
                    if (u) mine++, past[l][cell] += 0.3f;
                }
            stamp(k, 1);
            if (mine) who += nets[k].name + " ";
            clash += mine;
        }
        best = min(best, clash);
        fprintf(stderr, "round %d: %d clashing squares  %s\n", round, clash, clash < 400 ? who.c_str() : "");
        if (!clash) break;
    }
    for (int k : order)
        for (auto& p : routes[k].paths)
            for (size_t i = 1, a = 0; i < p.size(); i++) {
                int l = p[i] / N, m = p[i - 1] / N, c = p[i] % N, b = p[i - 1] % N;
                if (l != m) { printf("via %s %.2f %.2f\n", nets[k].name.c_str(), c % NX * G, c / NX * G); a = i; continue; }
                double wide = 2 * min(HALF[cls_at(k, l, c)], HALF[cls_at(k, l, b)]);
                bool stop = i + 1 == p.size() || p[i + 1] / N != l || p[i + 1] % N - c != c - b
                    || 2 * min(HALF[cls_at(k, l, c)], HALF[cls_at(k, l, p[i + 1] % N)]) != wide;
                if (stop) {
                    int s = p[a] % N;
                    printf("track %s %d %.2f %.2f %.2f %.2f %.2f\n", nets[k].name.c_str(), l, wide, s % NX * G, s / NX * G, c % NX * G, c / NX * G);
                    a = i;
                }
            }
}
