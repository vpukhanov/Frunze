// Offline parking departures. Run through generate.py from a clean survey.
// Hybrid A* searches the unrounded vehicle pose. Use 2D Dijkstra costs
// to prefer streets over soft ground and shorter routes with fewer shunts.
#include <algorithm>
#include <atomic>
#include <cassert>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <iostream>
#include <limits>
#include <mutex>
#include <numbers>
#include <queue>
#include <string>
#include <thread>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
constexpr int N = 2800, W = N * N, Z = 112;
constexpr double inf = 1.e9;

struct V {
    double x, y;
    V operator+(V o) const { return {x + o.x, y + o.y}; }
    V operator-(V o) const { return {x - o.x, y - o.y}; }
    V operator*(double s) const { return {x * s, y * s}; }
    V left() const { return {-y, x}; }
    double dot(V p) const { return p.x * x + p.y * y; }
    double mag() const { return sqrt(x * x + y * y); }
    int cell() const { return int((560. - y) * 2.5) * N + int((560. + x) * 2.5); }
    int block() const { return int((560. - y) * .1) * Z + int((560. + x) * .1); }
};
V axis(double a) {
    return V{cos(a), sin(a)};
}
istream &operator>>(istream &o, V &p) {
    return o >> p.x >> p.y;
}
struct Shape {
    vector<V> loop;
    int owner, open;
    double r;
    string id;
    double xmin = inf, ymin = inf, xmax = -inf, ymax = -inf;
    bool hits(V center, V unit, double l, double w) const {
        l += r;
        w += r;
        auto test = [&](V p) {
            V d = p - center;
            return V{unit.dot(d), unit.left().dot(d)};
        };
        const int n = loop.size();
        V a = test(loop.front());
        bool inside = false;
        for (int i = 1; i <= n - open; i++) {
            V b = test(loop[i % n]);
            if (!open && n > 2 && (a.y > 0) != (b.y > 0) && a.x + a.y * (b.x - a.x) / (a.y - b.y) > 0)
                inside = !inside;
            if (min(a.x, b.x) <= l && max(a.x, b.x) >= -l && min(a.y, b.y) <= w && max(a.y, b.y) >= -w &&
                abs(a.x * b.y - a.y * b.x) <= l * abs(b.y - a.y) + w * abs(b.x - a.x) + .000013)
                return true;
            a = b;
        }
        return inside;
    }
};
struct Pose {
    V p;
    double a;
};
struct Vehicle {
    string name;
    Pose start;
    double l, w, t;
};
vector<Vehicle> fleet;
vector<Shape> shapes;
vector<int> bins[Z * Z];
vector<float> clearField(W), weight(W), cost(W);
vector<unsigned char> target(W);
vector<V> area;
struct Segment {
    V start, direction;
    double length;
};
vector<vector<Segment>> lanes;
template <class T> void load(const string &f, vector<T> &values) {
    ifstream in(f, ios::binary);
    in.read((char *)values.data(), values.size() * sizeof(T));
    if (!in) {
        cerr << "Missing " << f << endl;
        exit(3);
    }
}
bool contains(V p) {
    bool ok = false;
    V a = area.back();
    for (V b : area) {
        if ((a.y > p.y) != (b.y > p.y) && a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y) > p.x)
            ok = !ok;
        a = b;
    }
    return ok;
}
void init() {
    ifstream in("geometry.txt");
    int n, m, count;
    in >> n >> m >> count;
    assert(in && n >= 3 && count > 0);
    for (int j = 0; j < n; j++) {
        V p;
        in >> p;
        area.push_back(p);
    }
    for (int j = 0; j < count; j++) {
        Vehicle v;
        in >> v.name >> v.start.p >> v.start.a >> v.l >> v.w >> v.t;
        fleet.push_back(v);
    }
    for (int j = 0; j < m; j++) {
        Shape s;
        int t;
        in >> s.owner >> s.id >> s.open >> s.r >> t;
        while (t--) {
            V p;
            in >> p;
            s.loop.push_back(p);
            s.xmin = min(s.xmin, p.x);
            s.ymin = min(s.ymin, p.y);
            s.xmax = max(s.xmax, p.x);
            s.ymax = max(s.ymax, p.y);
        }
        assert(in && s.loop.size());
        double r = 3.16 + s.r;
        int x0 = int((s.xmin - r + 560) * .1), x1 = int((s.xmax + r + 560) * .1);
        int y0 = int((560 - s.ymax - r) * .1), y1 = int((560 - s.ymin + r) * .1);
        for (int iy = max(0, y0); iy <= min(Z - 1, y1); iy++)
            for (int ix = max(0, x0); ix <= min(Z - 1, x1); ix++)
                bins[iy * Z + ix].push_back(j);
        shapes.push_back(std::move(s));
    }
    int laneCount = 0;
    in >> laneCount;
    assert(in && laneCount > 0 && laneCount <= 255);
    lanes.resize(laneCount);
    for (auto &lane : lanes) {
        int points = 0;
        V previous;
        in >> points >> previous;
        assert(in && points >= 2);
        for (int i = 1; i < points; ++i) {
            V next;
            in >> next;
            assert(in);
            V span = next - previous;
            double length = span.mag();
            if (length > .01)
                lane.push_back({previous, span * (1. / length), length});
            previous = next;
        }
        assert(!lane.empty());
    }
    load("route/clear.bin", clearField);
    load("route/penalty.bin", weight);
    load("route/target.bin", target);
}
void dijkstra(double thickness) {
    fill(cost.begin(), cost.end(), inf);
    using Q = pair<float, int>;
    priority_queue<Q, vector<Q>, greater<Q>> q;
    for (int i = 0; i < W; i++)
        if (target[i] && clearField[i] > 2.5) {
            cost[i] = 0;
            q.emplace(0, i);
        }
    int reach = 0;
    while (!q.empty()) {
        const auto [c, i] = q.top();
        q.pop();
        if (c > cost[i])
            continue;
        reach++;
        for (int dy = -1; dy < 2; dy++)
            for (int dx = -1; dx < 2; dx++) {
                const int j = i + dx + dy * N;
                if ((!dx && !dy) || j < 0 || j >= W || i % N + dx < 0 || i % N + dx >= N ||
                    clearField[j] < thickness || cost[j] <= c)
                    continue;
                const float m = c + (weight[i] + weight[j]) * (dx && dy ? .282843f : .2f);
                if (m < cost[j]) {
                    cost[j] = m;
                    q.emplace(m, j);
                }
            }
    }
    // Continue the potential into parking rectangles just far enough to
    // let a car leave its own occupied space. Search still uses full hulls.
    for (int pass = 0; pass < 12; pass++) {
        for (int k = N; k < W - N; k++) {
            int i = pass % 2 ? k : W - 1 - k;
            if (clearField[i] >= thickness && cost[i] < 1.e8f)
                continue;
            float val = min(min(cost[i - 1], cost[i + 1]), min(cost[i + N], cost[i - N])) + .97f;
            if (val < cost[i])
                cost[i] = val;
        }
    }
    cerr << "Reachable cells " << reach << endl;
}
struct Node {
    Pose v;
    int parent, sign, steer;
    double g, travel, turn;
};
struct Audit {
    int id;
    Vehicle car;
    double pad, reach, step, cell, turnMax;
    size_t maxNodes;
    vector<Node> tries;
    unordered_map<unsigned long long, double> seen;
    using Q = pair<double, int>;
    priority_queue<Q, vector<Q>, greater<Q>> q;
    int steps = 0;
    int correct = 0;
    Audit(int i, double extra, double base, int limit)
        : id(i), car(fleet[i]), pad(extra), step(base), cell(base * .415), maxNodes(limit) {
        reach = hypot(car.l + extra, car.w + extra);
        turnMax = tan(.601) / (car.t * 2.);
    }
    bool valid(Pose s, V f) const {
        V p = s.p;
        if (p.x <= -560 || p.x >= 560 || p.y <= -560 || p.y >= 560 || !contains(p))
            return false;
        if (clearField[p.cell()] > reach + .57)
            return true;
        for (int i : bins[p.block()]) {
            const auto &b = shapes[i];
            double r = b.r + reach;
            if (b.owner == id || p.x > b.xmax + r || p.x < b.xmin - r || p.y > b.ymax + r ||
                p.y < b.ymin - r)
                continue;
            if (b.hits(p, f, car.l + pad, car.w + pad))
                return false;
        }
        return true;
    }
    unsigned long long key(Pose v, int sign) const {
        auto angle = (int)lround(v.a * 48 / numbers::pi) % 96;
        return ((uint64_t)(int)round((v.p.x + 560) / cell) << 32) |
               ((uint64_t)(int)round((v.p.y + 560) / cell) << 12) | ((angle + 96) % 96 * 2 + (sign == 1));
    }
    bool goal(const Node &n) {
        auto m = target[n.v.p.cell()];
        if (!m || n.travel < 8 || n.sign != 1)
            return false;
        // The grid is only a search hint. Require a forward arrival within
        // half a metre of the real lane, including its local direction.
        V heading = axis(n.v.a);
        for (const auto &section : lanes.at(m - 1)) {
            // A half-lock steering step can span 13 degrees on the short
            // wheelbase. Allow either adjacent heading within 6.8 degrees.
            if (heading.dot(section.direction) < .993)
                continue;
            V delta = n.v.p - section.start;
            double along = clamp(delta.dot(section.direction), 0., section.length);
            if ((delta - section.direction * along).mag() <= .42)
                return true;
        }
        return false;
    }
    void add(Node t, double multiple) {
        auto k = key(t.v, t.sign);
        auto it = seen.find(k);
        if (it != seen.end() && it->second <= t.g + .035)
            return;
        seen[k] = t.g;
        q.emplace(t.g + multiple * cost[t.v.p.cell()], (int)tries.size());
        tries.push_back(t);
    }
    // Rotate around the rear axle and test the full hull every few centimetres.
    bool expand(const Node &n, int parent, int sign, int steer, Node &out, double piece = .048) const {
        double curve = steer * .5 * turnMax, ang = curve * sign * step, ds = sign * step;
        int samples = max(1, (int)ceil(abs(ds) * (1 + abs(curve) * 2) / piece));
        double arc = ang / samples;
        double distance = abs(curve) < 1.e-8 ? ds / samples : 2 * sin(.5 * arc) / curve;
        V f = axis(n.v.a), rear = n.v.p - f * car.t;
        Pose t = n.v;
        double g = 0;
        for (int k = 0; k < samples; k++) {
            rear = rear + axis(t.a + arc * .5) * distance;
            t.a += arc;
            f = axis(t.a);
            t.p = rear + f * car.t;
            if (!valid(t, f))
                return false;
            g += weight[t.p.cell()];
        }
        double turn = abs(steer - n.steer) * 1.44 + (n.steer != steer ? 3. : 0.);
        double penalty = sign == -1 ? 3.9 : 1;
        double next = n.g + penalty * step * (g / samples + abs(steer) * .63) + turn;
        if (n.sign && n.sign != sign)
            next += 4.5;
        out = {t, parent, sign, steer, next, n.travel + step, curve};
        return true;
    }
    int run(double scale) {
        if (!valid(car.start, axis(car.start.a)))
            return -2;
        if (cost[car.start.p.cell()] > 1.e8)
            return -3;
        add({car.start, -1, 0, 0, 0, 0, 0}, scale);
        tries.reserve(8192);
        while (!q.empty() && tries.size() < maxNodes) {
            int parent = q.top().second;
            q.pop();
            auto n = tries[parent];
            if (n.g > seen[key(n.v, n.sign)] + .035)
                continue;
            steps++;
            if (goal(n))
                return parent;
            for (int sign : {1, -1})
                for (int turn : {0, -1, 1, -2, 2}) {
                    Node t;
                    if (expand(n, parent, sign, turn, t))
                        add(t, scale);
                }
        }
        return -1;
    }
    void path(int index, string outPath) {
        vector<Node> sample;
        for (int k = index; k >= 0; k = tries[k].parent)
            sample.push_back(tries[k]);
        reverse(sample.begin(), sample.end());
        ofstream out(outPath);
        out.precision(10);
        out << id << ' ' << car.name << ' ' << sample.size() - 1 << ' ' << step << ' ' << pad << ' '
            << car.t << ' ' << car.l << ' ' << car.w << '\n';
        for (int k = 0; k < (int)sample.size(); k++) {
            const auto &n = sample[k];
            out << n.v.p.x << ' ' << n.v.p.y << ' ' << n.v.a << ' ' << n.sign << ' ' << n.steer << ' '
                << n.turn << '\n';
            if (!k)
                continue;
            Node t;
            if (!expand(sample[k - 1], k - 1, n.sign, n.steer, t, .035)) {
                correct++;
            }
        }
    }
};

int main(int argc, char **argv) {
    init();
    int workers = clamp(argc > 1 ? atoi(argv[1]) : 4, 1, 12);
    dijkstra(1.14);
    atomic<int> next(0), failed(0);
    struct Search {
        double reserve, weight, step;
        int limit;
    };
    // Start with extra room at each side. The smallest clearances are
    // only used for bays where a wider vehicle cannot make the first turn.
    const Search trials[] = {{.15, 1.43, 1.61, 180000},
                             {.105, 1.78, 1.61, 185000},
                             {.076, 1.89, 1.61, 240000},
                             {.056, 2.04, 1.47, 300000},
                             {.046, 2.23, 1.39, 375000}};
    auto solve = [&]() {
        int id;
        while ((id = next.fetch_add(1)) < (int)fleet.size()) {
            bool found = false;
            for (auto [extra, weight, step, limit] : trials) {
                // Finer steering increments on the long, fast workshop road.
                auto start = fleet[id].start.p;
                if (start.x > 430 && start.y < -210 && extra > .07)
                    step = extra > .14 ? .70 : extra > .10 ? .83 : .98;
                Audit a(id, extra, step, limit);
                int last = a.run(weight);
                if (last < 0)
                    continue;
                a.path(last, "route/" + to_string(id) + ".txt");
                if (a.correct == 0) {
                    found = true;
                    break;
                }
            }
            if (!found) {
                failed++;
                cerr << "No departure at bay " << id << endl;
            }
        }
    };
    vector<thread> pool;
    for (int i = 0; i < workers; i++)
        pool.emplace_back(solve);
    for (auto &t : pool)
        t.join();
    return failed.load() ? 1 : 0;
}
