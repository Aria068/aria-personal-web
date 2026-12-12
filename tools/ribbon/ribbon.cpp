// Pastel Möbius ribbon loop for the v2.html hero.
//
// Technique adapted from the "Mesh gradient abstraction" recipe (#539) in
// https://github.com/petergpt/cpp-3d-styles : a closed elliptical spine swept by a
// thin, bowed section with exactly half a turn of twist per circuit. The twist is
// concentrated and travels around the loop, and the transverse colour field is
// reversed at the join so the colour stays seamless.
//
// Renders a seamless 6 s loop on a white background (composited on the page with
// mix-blend-mode: multiply, so white disappears into the cream paper).
//
// Build & render:   bash tools/ribbon/render.sh
// Raw use:          ./ribbon WIDTH HEIGHT FIRST COUNT FPS > frames.rgb   (packed RGB24)

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {

constexpr double kPi = 3.14159265358979323846;
constexpr double kLoopSeconds = 6.0;

struct V3 {
  double x = 0, y = 0, z = 0;
};
V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
V3 operator*(V3 a, double s) { return {a.x * s, a.y * s, a.z * s}; }
double dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
V3 norm(V3 a) {
  const double l = std::sqrt(dot(a, a));
  return l > 1e-12 ? a * (1.0 / l) : V3{0, 1, 0};
}
V3 mix(V3 a, V3 b, double t) { return a + (b - a) * t; }
double clamp01(double x) { return std::min(1.0, std::max(0.0, x)); }
double smooth(double x) {
  x = clamp01(x);
  return x * x * (3 - 2 * x);
}

// Site palette (sRGB 0..1): peach, coral, rose / violet, iris, harbour blue
V3 hex(int h) { return {((h >> 16) & 255) / 255.0, ((h >> 8) & 255) / 255.0, (h & 255) / 255.0}; }
const V3 kPeach = hex(0xFDBFA0);
const V3 kCoral = hex(0xF28C74);
const V3 kRose = hex(0xF59AB8);
const V3 kViolet = hex(0x9A7FE0);
const V3 kIris = hex(0x8F9BEA);
const V3 kHarbour = hex(0x86B4D6);

V3 cyc3(V3 a, V3 b, V3 c, double s) {  // periodic blend over s in [0,1)
  const double w0 = 0.5 + 0.5 * std::cos(2 * kPi * (s - 0.0));
  const double w1 = 0.5 + 0.5 * std::cos(2 * kPi * (s - 1.0 / 3));
  const double w2 = 0.5 + 0.5 * std::cos(2 * kPi * (s - 2.0 / 3));
  const double sum = w0 * w0 + w1 * w1 + w2 * w2;
  return (a * (w0 * w0) + b * (w1 * w1) + c * (w2 * w2)) * (1.0 / sum);
}

struct Ribbon {
  double phase = 0;  // where the join (s = 0) sits on the spine, radians

  // Elliptical spine with a gentle rise and fall.
  static V3 spine(double u) { return {1.75 * std::cos(u), 0.16 * std::sin(2 * u), 0.95 * std::sin(u)}; }

  // Surface point. s: around the loop measured from the join [0, 1], v: across the band [-1, 1].
  // Meshing in s (not u) keeps the join at the mesh boundary: column s = 1 is column s = 0
  // mirrored in v, so no triangle ever bridges the reversed cross-section.
  V3 point(double s, double v) const {
    const double u = phase + 2 * kPi * s;
    const double e = 1e-4;
    const V3 c = spine(u);
    const V3 t = norm(spine(u + e) - spine(u - e));
    const V3 up{0, 1, 0};
    const V3 n0 = norm(up - t * dot(up, t));
    const V3 b0 = cross(t, n0);

    // Half a turn per circuit, concentrated mid-loop so the twist reads as a travelling fold.
    const double theta = kPi * (s - std::sin(2 * kPi * s) / (2 * kPi)) + 0.35;
    const V3 across = n0 * std::cos(theta) + b0 * std::sin(theta);
    const V3 bowDir = n0 * -std::sin(theta) + b0 * std::cos(theta);

    const double width = 0.62 + 0.07 * std::cos(2 * kPi * s);
    const double bow = 0.20 * std::pow(std::sin(kPi * s), 2);  // vanishes at the join
    return c + across * (width * v) + bowDir * (bow * (1 - v * v));
  }

  // Colour bound to both surface coordinates; transverse field reverses at the join.
  static V3 tint(double s, double v) {
    const double g = v * std::cos(kPi * s);  // col(0, v) == col(1, -v)
    const V3 warm = cyc3(kPeach, kCoral, kRose, s);
    const V3 cool = cyc3(kViolet, kIris, kHarbour, s + 0.15);
    return mix(cool, warm, smooth(0.5 + 0.62 * g));
  }
};

struct Vert {
  double sx, sy, z;  // screen x, y, view depth
  V3 n;              // world normal
  V3 col;            // linear albedo
  V3 p;              // world position
};

double toLin(double c) { return std::pow(c, 2.2); }
double toSrgb(double c) { return std::pow(clamp01(c), 1 / 2.2); }

void renderFrame(int W, int H, double time, std::vector<uint8_t>& out) {
  const int SS = 2;
  const int RW = W * SS, RH = H * SS;
  std::vector<double> zbuf(static_cast<size_t>(RW) * RH, 1e30);
  std::vector<V3> cbuf(static_cast<size_t>(RW) * RH, V3{1, 1, 1});

  // Soft contact shadow pool on the white sweep.
  for (int y = 0; y < RH; ++y) {
    for (int x = 0; x < RW; ++x) {
      const double nx = (x / double(RW) - 0.5) / 0.38;
      const double ny = (y / double(RH) - 0.86) / 0.06;
      const double d = std::sqrt(nx * nx + ny * ny);
      // Compact support: exactly white well inside the frame, so multiply-blending leaves no box.
      const double shade = 1.0 - 0.10 * std::pow(1.0 - smooth(d), 2.0);
      const double k = 1.0 - shade;  // warm tint lives only inside the shadow
      cbuf[static_cast<size_t>(y) * RW + x] = V3{1.0 - k, 1.0 - k * 1.12, 1.0 - k * 1.22};
    }
  }

  Ribbon rib;
  const double loopT = std::fmod(time, kLoopSeconds) / kLoopSeconds;
  rib.phase = 2 * kPi * loopT;

  // Camera (locked), with a slow seamless drift of the ribbon itself.
  const V3 eye{0, 1.25, 3.7};
  const V3 target{0, -0.05, 0};
  const V3 fw = norm(target - eye);
  const V3 rt = norm(cross(fw, V3{0, 1, 0}));
  const V3 upv = cross(rt, fw);
  const double focal = 2.35;
  const double aspect = double(RW) / RH;
  const double bob = 0.05 * std::sin(2 * kPi * loopT);
  const double yaw = 0.10 * std::sin(2 * kPi * loopT + 0.6);

  auto place = [&](V3 p) {
    const double c = std::cos(yaw), s = std::sin(yaw);
    return V3{c * p.x + s * p.z, p.y + bob, -s * p.x + c * p.z};
  };

  const int NU = 900, NV = 28;
  std::vector<Vert> verts(static_cast<size_t>(NU + 1) * (NV + 1));
  for (int i = 0; i <= NU; ++i) {
    const double s = double(i) / NU;
    for (int j = 0; j <= NV; ++j) {
      const double v = -1 + 2.0 * j / NV;
      const double u = s;
      const V3 p = place(rib.point(s, v));
      const double eu = 1e-4, ev = 1e-3;
      const V3 du = place(rib.point(u + eu, v)) - place(rib.point(u - eu, v));
      const V3 dv = place(rib.point(u, std::min(1.0, v + ev))) - place(rib.point(u, std::max(-1.0, v - ev)));
      const V3 n = norm(cross(du, dv));
      const V3 rel = p - eye;
      const double z = dot(rel, fw);
      const double px = dot(rel, rt) / z * focal;
      const double py = dot(rel, upv) / z * focal;
      const V3 alb = Ribbon::tint(s, v);
      Vert& vt = verts[static_cast<size_t>(i) * (NV + 1) + j];
      vt.sx = (px / aspect * 0.5 + 0.5) * RW;
      vt.sy = (0.5 - py * 0.5) * RH;
      vt.z = z;
      vt.n = n;
      vt.col = {toLin(alb.x), toLin(alb.y), toLin(alb.z)};
      vt.p = p;
    }
  }

  const V3 keyL = norm(V3{-0.55, 0.85, 0.65});
  const V3 fillL = norm(V3{0.7, 0.2, 0.5});

  auto shade = [&](V3 n, V3 alb, V3 p) {
    const V3 view = norm(eye - p);
    if (dot(n, view) < 0) n = n * -1.0;  // two-sided satin
    const double key = std::max(0.0, dot(n, keyL));
    const double fill = std::max(0.0, dot(n, fillL));
    const V3 h = norm(keyL + view);
    const double spec = std::pow(std::max(0.0, dot(n, h)), 28.0);
    const double sheen = std::pow(1.0 - std::max(0.0, dot(n, view)), 3.0);
    const double light = 0.72 + 0.38 * key + 0.14 * fill;
    V3 c = alb * light;
    c = c + V3{1, 1, 1} * (0.42 * spec + 0.16 * sheen);
    return c;
  };

  auto raster = [&](const Vert& a, const Vert& b, const Vert& c) {
    const double minx = std::floor(std::max(0.0, std::min({a.sx, b.sx, c.sx})));
    const double maxx = std::ceil(std::min(RW - 1.0, std::max({a.sx, b.sx, c.sx})));
    const double miny = std::floor(std::max(0.0, std::min({a.sy, b.sy, c.sy})));
    const double maxy = std::ceil(std::min(RH - 1.0, std::max({a.sy, b.sy, c.sy})));
    const double area = (b.sx - a.sx) * (c.sy - a.sy) - (c.sx - a.sx) * (b.sy - a.sy);
    if (std::fabs(area) < 1e-9) return;
    for (int y = int(miny); y <= int(maxy); ++y) {
      for (int x = int(minx); x <= int(maxx); ++x) {
        const double px = x + 0.5, py = y + 0.5;
        double w0 = ((b.sx - px) * (c.sy - py) - (c.sx - px) * (b.sy - py)) / area;
        double w1 = ((c.sx - px) * (a.sy - py) - (a.sx - px) * (c.sy - py)) / area;
        double w2 = 1 - w0 - w1;
        if (w0 < 0 || w1 < 0 || w2 < 0) continue;
        const double z = w0 * a.z + w1 * b.z + w2 * c.z;
        const size_t idx = static_cast<size_t>(y) * RW + x;
        if (z >= zbuf[idx]) continue;
        zbuf[idx] = z;
        const V3 n = norm(a.n * w0 + b.n * w1 + c.n * w2);
        const V3 alb = a.col * w0 + b.col * w1 + c.col * w2;
        const V3 p = a.p * w0 + b.p * w1 + c.p * w2;
        cbuf[idx] = shade(n, alb, p);
      }
    }
  };

  for (int i = 0; i < NU; ++i) {
    for (int j = 0; j < NV; ++j) {
      const Vert& a = verts[static_cast<size_t>(i) * (NV + 1) + j];
      const Vert& b = verts[static_cast<size_t>(i + 1) * (NV + 1) + j];
      const Vert& c = verts[static_cast<size_t>(i + 1) * (NV + 1) + j + 1];
      const Vert& d = verts[static_cast<size_t>(i) * (NV + 1) + j + 1];
      raster(a, b, c);
      raster(a, c, d);
    }
  }

  out.resize(static_cast<size_t>(W) * H * 3);
  for (int y = 0; y < H; ++y) {
    for (int x = 0; x < W; ++x) {
      V3 acc{0, 0, 0};
      for (int sy = 0; sy < SS; ++sy)
        for (int sx = 0; sx < SS; ++sx) {
          const V3 c = cbuf[static_cast<size_t>(y * SS + sy) * RW + (x * SS + sx)];
          // background stays in display space (it is pure white / soft grey)
          acc = acc + c;
        }
      acc = acc * (1.0 / (SS * SS));
      const size_t o = (static_cast<size_t>(y) * W + x) * 3;
      // Ribbon pixels were shaded in linear space; background pixels are near 1 so the
      // transfer leaves them visually unchanged.
      out[o + 0] = static_cast<uint8_t>(std::lround(toSrgb(acc.x) * 255));
      out[o + 1] = static_cast<uint8_t>(std::lround(toSrgb(acc.y) * 255));
      out[o + 2] = static_cast<uint8_t>(std::lround(toSrgb(acc.z) * 255));
    }
  }
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 6) {
    std::fprintf(stderr, "usage: %s WIDTH HEIGHT FIRST COUNT FPS > frames.rgb\n", argv[0]);
    return 1;
  }
  const int W = std::atoi(argv[1]), H = std::atoi(argv[2]);
  const int first = std::atoi(argv[3]), count = std::atoi(argv[4]);
  const double fps = std::atof(argv[5]);
  std::vector<uint8_t> frame;
  for (int f = first; f < first + count; ++f) {
    renderFrame(W, H, f / fps, frame);
    std::fwrite(frame.data(), 1, frame.size(), stdout);
    std::fprintf(stderr, "\rframe %d/%d", f - first + 1, count);
  }
  std::fprintf(stderr, "\n");
  return 0;
}
