/* A piece of the Moon, and a camera that flies over it. Made for the Chandrayaan film, because a still picture that slides is not a flight.

   gcc -O3 -march=native -ffast-math -fopenmp moon.c -lm -o moon
   ./moon make  N metres seed low.tile [sun]       a square of ground that repeats: craters in the numbers and shapes the real ones have
   ./moon fly   low.tile big.tile W H samples < poses > grey frames, one byte a pixel
   ./moon height low.tile < "x y" lines            how high the ground is there, in metres

   A pose is: x y z yaw pitch roll field-of-view, in metres and degrees. x is right, y is ahead, z is up; the sun is on the left. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define RMOON 1737400.0
typedef struct { int n, levels; float cell; float *top[14], *mean[14]; uint8_t *lit[14]; float high; } Tile;
static uint64_t rs = 88172645463325252ULL;
static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }
static float sm(float x) { return x * x * x * (x * (6 * x - 15) + 10); }

static void hills(float *h, int n, float cell) {
    for (int w = n / 2, k = 0; w >= 6; w /= 2, k++) {
        int m = n / w; float *g = malloc(sizeof(float) * m * m); for (int i = 0; i < m * m; i++) g[i] = rnd() * 2 - 1;
        float a = 0.034f * powf(w * cell, 0.90f) * powf(4000.0f / (4000.0f + w * cell), 0.25f);
        #pragma omp parallel for
        for (int y = 0; y < n; y++) { int j = y / w; float v = sm((y - j * w) / (float)w); int j1 = (j + 1) % m;
            for (int x = 0; x < n; x++) { int i = x / w; float u = sm((x - i * w) / (float)w); int i1 = (i + 1) % m;
                h[(size_t)y * n + x] += a * ((g[j * m + i] * (1 - u) + g[j * m + i1] * u) * (1 - v) + (g[j1 * m + i] * (1 - u) + g[j1 * m + i1] * u) * v); } }
        free(g); }
}
static void crater(float *h, float *al, int n, double cell, double cx, double cy, double R, double f, double p1, double p2) {
    /* f: 1 new and sharp, 0 old and worn down. R in cells, heights in metres. Really large ones are flatter. */
    double big = pow(1 + 2 * R * cell / 9000, -0.6), d = 2 * R * cell * big * (0.040 + 0.190 * f), rim = 2 * R * cell * big * 0.045 * f, ext = R * (1.6 + 1.2 * f); int e = (int)ceil(ext);
    int x0 = (int)floor(cx), y0 = (int)floor(cy); double wob = R > 12 ? 0.05 + 0.03 * f : 0.0;
    #pragma omp parallel for if (e > 200)
    for (int j = -e; j <= e; j++) for (int i = -e; i <= e; i++) {
        double x = x0 + i - cx, y = y0 + j - cy, q = sqrt(x * x + y * y) / R; if (q * R > ext) continue;
        if (wob > 0) { double t = atan2(y, x); q /= 1 + wob * (0.6 * sin(2 * t + p1) + 0.5 * sin(3 * t + p2) + 0.35 * sin(5 * t + p1 * 2.3) + 0.25 * sin(9 * t + p2 * 3.1)); }
        double fresh = q < 1 ? -d + (d + rim) * pow(q, 2.35) : rim * pow(q, -3.4) * (1 - sm(fmin(1, fmax(0, (q - 1.6) / 1.1)))), old = -d * exp(-2.1 * q * q) + 0.10 * d * exp(-6 * (q - 1.15) * (q - 1.15));
        double edge = q * R / ext, g = f * f * (3 - 2 * f), w = edge < 0.72 ? 1 : 1 - sm(fmin(1, (edge - 0.72) / 0.28)); size_t k = (size_t)((y0 + j) & (n - 1)) * n + ((x0 + i) & (n - 1));
        h[k] += w * (g * fresh + (1 - g) * old); if (f > 0.75) al[k] += w * 0.40 * (f - 0.75) * 4 * exp(-0.9 * q * q); }
}
static void make(int n, float cell, uint64_t seed, const char *out, double sun) {
    rs ^= seed * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) rnd();
    size_t N = (size_t)n * n; float *h = calloc(N, 4), *al = malloc(N * 4); for (size_t i = 0; i < N; i++) al[i] = 1;
    hills(h, n, cell);
    int old = cell > 4; double A = (double)n * cell * n * cell, D0 = n * cell / (old ? 4.5 : 9.0), D1 = 3.2 * cell; /* old: highlands seen from far up, crater upon crater */
    for (double D = D0; D > D1; D /= 1.12) { /* from the large ones, which are few and old, to the small ones, which lie on top of them */
        double per = (old ? 0.085 : 0.060 * pow(300.0 / (300.0 + D), 0.42)) * pow(D, -2.0) * (1 - pow(1.12, -2.0)), k = per * A; long c = (long)k + (rnd() < k - (long)k);
        for (long i = 0; i < c; i++) { double f = pow(rnd(), old ? 1.35 : 2.4); if (rnd() < 0.03) f = 0.80 + 0.2 * rnd();
            crater(h, al, n, cell, rnd() * n, rnd() * n, 0.5 * D * (0.94 + 0.12 * rnd()) / cell, f, rnd() * 6.28, rnd() * 6.28); } }
    if (cell < 2) for (int i = 0; i < 9000; i++) { /* rocks */
        double R = (0.35 + 1.5 * pow(rnd(), 5)) / cell, cx = rnd() * n, cy = rnd() * n; int e = (int)ceil(R) + 1;
        for (int j = -e; j <= e; j++) for (int k = -e; k <= e; k++) { double x = floor(cx) + k - cx, y = floor(cy) + j - cy, q = (x * x + y * y) / (R * R); if (q < 1) h[(size_t)(((int)cy + j) & (n - 1)) * n + (((int)cx + k) & (n - 1))] += 1.3 * R * cell * 0.8 * sqrt(1 - q) ; } }
    /* light: the sun is low on the left; every row is walked once along the light, carrying the height of the shadow */
    uint8_t *lit = malloc(N); float *O = calloc(N, 4); double s = sin(sun * M_PI / 180), c = cos(sun * M_PI / 180);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int y = 0; y < n; y++) { float *r = h + (size_t)y * n, *open = O + (size_t)y * n;
        for (int k = -1; k <= 1; k++) { double drop = cell * tan((sun + 0.45 * k) * M_PI / 180), z = -1e9;
            for (int x = 0; x < 2 * n; x++) { int i = x & (n - 1); z -= drop; double v = (r[i] - z) / (0.12 * cell) + 0.3; if (x >= n) open[i] += (v > 1 ? 1 : v < 0 ? 0 : v) / 3; if (r[i] > z) z = r[i]; } } }
    #pragma omp parallel for schedule(dynamic, 16)
    for (int y = 0; y < n; y++) { size_t y1 = (size_t)((y + 1) & (n - 1)) * n, y0 = (size_t)((y - 1) & (n - 1)) * n, y2 = (size_t)((y + 2) & (n - 1)) * n, y3 = (size_t)((y - 2) & (n - 1)) * n; float *r = h + (size_t)y * n, *u = h + y1, *w = h + y0;
        for (int x = 0; x < n; x++) { int x1 = (x + 1) & (n - 1), x0 = (x - 1) & (n - 1); double gx = (r[x1] - r[x0]) / (2 * cell), gy = (u[x] - w[x]) / (2 * cell), m = (c * gx + s) / sqrt(1 + gx * gx + gy * gy); if (m < 0) m = 0;
            size_t p = (size_t)y * n; float seen = 0.20f * O[p + x] + 0.05f * (O[p + x1] + O[p + x0]) + 0.17f * (O[y1 + x] + O[y0 + x]) + 0.08f * (O[y2 + x] + O[y3 + x]) + 0.05f * (O[y1 + x1] + O[y1 + x0] + O[y0 + x1] + O[y0 + x0]);
            double b = al[p + x] * (0.150 * pow(m / s, 0.86) * seen + 0.0035); lit[p + x] = (uint8_t)fmin(255, 255 * pow(b, 1 / 2.2) + 0.5); } }
    FILE *o = fopen(out, "wb"); fwrite(&n, 4, 1, o); fwrite(&cell, 4, 1, o); fwrite(h, 4, N, o); fwrite(lit, 1, N, o); fclose(o);
    float lo = 1e9, hi = -1e9; for (size_t i = 0; i < N; i++) { if (h[i] < lo) lo = h[i]; if (h[i] > hi) hi = h[i]; } fprintf(stderr, "made %s: %.1f km wide, heights %.1f to %.1f m\n", out, n * cell / 1000, lo, hi);
}
static Tile *load(const char *file) {
    Tile *t = calloc(1, sizeof(Tile)); FILE *f = fopen(file, "rb"); if (!f) { perror(file); exit(1); }
    if (fread(&t->n, 4, 1, f) != 1 || fread(&t->cell, 4, 1, f) != 1) exit(1); size_t N = (size_t)t->n * t->n;
    t->mean[0] = malloc(N * 4); t->top[0] = malloc(N * 4); t->lit[0] = malloc(N); if (fread(t->mean[0], 4, N, f) != N || fread(t->lit[0], 1, N, f) != N) exit(1); fclose(f);
    int n = t->n; float *h = t->mean[0]; for (size_t i = 0; i < N; i++) h[i] /= t->cell; /* from here on everything is in cells */
    #pragma omp parallel for
    for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { int x1 = (x + 1) & (n - 1), y1 = (y + 1) & (n - 1); float a = h[(size_t)y * n + x], b = h[(size_t)y * n + x1], c = h[(size_t)y1 * n + x], d = h[(size_t)y1 * n + x1]; t->top[0][(size_t)y * n + x] = fmaxf(fmaxf(a, b), fmaxf(c, d)); }
    int L = 1; for (int m = n / 2; m >= 4 && L < 14; m /= 2, L++) { size_t M = (size_t)m * m; t->mean[L] = malloc(M * 4); t->top[L] = malloc(M * 4); t->lit[L] = malloc(M);
        #pragma omp parallel for
        for (int y = 0; y < m; y++) for (int x = 0; x < m; x++) { size_t p = (size_t)(2 * y) * (2 * m) + 2 * x, q = p + 2 * m, o = (size_t)y * m + x; float *T = t->top[L - 1], *A = t->mean[L - 1]; uint8_t *I = t->lit[L - 1];
            t->top[L][o] = fmaxf(fmaxf(T[p], T[p + 1]), fmaxf(T[q], T[q + 1])); t->mean[L][o] = 0.25f * (A[p] + A[p + 1] + A[q] + A[q + 1]); t->lit[L][o] = (I[p] + I[p + 1] + I[q] + I[q + 1] + 2) >> 2; } }
    t->levels = L; t->high = -1e9; int m = n >> (L - 1); for (int i = 0; i < m * m; i++) t->high = fmaxf(t->high, t->top[L - 1][i]); return t;
}
static inline float hat(const Tile *t, int L, double x, double y) { /* smoothly between the four nearest */
    int n = t->n >> L, m = n - 1; double k = 1.0 / (1 << L); x = x * k - (L ? 0.5 : 0); y = y * k - (L ? 0.5 : 0); double fx = floor(x), fy = floor(y); int i = (int)((long)fx & m), j = (int)((long)fy & m), i1 = (i + 1) & m, j1 = (j + 1) & m; float u = x - fx, v = y - fy; const float *h = t->mean[L];
    return (h[(size_t)j * n + i] * (1 - u) + h[(size_t)j * n + i1] * u) * (1 - v) + (h[(size_t)j1 * n + i] * (1 - u) + h[(size_t)j1 * n + i1] * u) * v; }
static inline float lat1(const Tile *t, int L, double x, double y) {
    int n = t->n >> L, m = n - 1; double k = 1.0 / (1 << L); x = x * k - 0.5 * (L > 0); y = y * k - 0.5 * (L > 0); double fx = floor(x), fy = floor(y); int i = (int)((long)fx & m), j = (int)((long)fy & m), i1 = (i + 1) & m, j1 = (j + 1) & m; float u = x - fx, v = y - fy; const uint8_t *h = t->lit[L];
    return (h[(size_t)j * n + i] * (1 - u) + h[(size_t)j * n + i1] * u) * (1 - v) + (h[(size_t)j1 * n + i] * (1 - u) + h[(size_t)j1 * n + i1] * u) * v; }
static inline float light(const Tile *t, float lod, double x, double y) { if (lod < 0) lod = 0; float top = t->levels - 1.001f; if (lod > top) lod = top; int L = (int)lod; float r = lod - L; float a = lat1(t, L, x, y); return r < 0.02f ? a : a * (1 - r) + lat1(t, L + 1, x, y) * r; }
static float ray(const Tile *t, const Tile *big, double ox, double oy, double oz, double dx, double dy, double dz, double pa) {
    double q = dx * dx + dy * dy, k2 = q * t->cell / (2 * RMOON), T = 0, end = 1e12, c = oz - t->high; /* the ground curves away, so in these coordinates the ray curves up */
    if (c > 0) { if (dz >= 0) return 2; double D = dz * dz - 4 * k2 * c; if (D <= 0) return 2; D = sqrt(D); T = (-dz - D) / (2 * k2); end = (-dz + D) / (2 * k2); if (k2 < 1e-14) { T = -c / dz; end = 1e12; } }
    int L = t->levels - 3, n = t->n;
    for (int it = 0; it < 900; it++) {
        double x = ox + T * dx, y = oy + T * dy; int s = 1 << L, m = (n >> L) - 1; double ix = floor(x / s), iy = floor(y / s);
        double tx = dx > 1e-12 ? ((ix + 1) * s - ox) / dx : dx < -1e-12 ? (ix * s - ox) / dx : 1e18, ty = dy > 1e-12 ? ((iy + 1) * s - oy) / dy : dy < -1e-12 ? (iy * s - oy) / dy : 1e18, te = (tx < ty ? tx : ty) + 1e-4 * (1 + 1e-4 * T);
        double za = oz + T * dz + k2 * T * T, zb = oz + te * dz + k2 * te * te, zm = za < zb ? za : zb; float top = t->top[L][(size_t)((long)iy & m) * (n >> L) + ((long)ix & m)];
        if (zm > top) { T = te; if (T > end) return 2; if (L < t->levels - 3) L++; continue; }
        double fp = T * pa; int stop = fp > 2 ? (int)(log2(fp)) : 0; if (stop > 6) stop = 6;
        if (L > stop) { L--; continue; }
        double a = za - hat(t, L, x, y), b = zb - hat(t, L, ox + te * dx, oy + te * dy);
        if (a > 0 && b > 0) { T = te; if (T > end) return 2; continue; }
        double H = a <= 0 ? T : T + (te - T) * a / (a - b), hx = ox + H * dx, hy = oy + H * dy, cs = -(dz + 2 * k2 * H); if (cs < 0.02) cs = 0.02;
        float lod = log2f(H * pa / sqrtf(cs) + 1e-6f); float v = light(t, lod, hx, hy);
        if (big) { double r = t->cell / big->cell, bx = hx * r * 0.966 - hy * r * 0.259 + 311.7, by = hx * r * 0.259 + hy * r * 0.966 + 97.3; float w = light(big, lod + log2f(r), bx, by) / 107.0f; v *= 0.45f + 0.55f * (w > 1.9f ? 1.9f : w); }
        return v > 255 ? 255 : v; }
    return 2;
}
int main(int c, char **v) {
    if (c >= 6 && !strcmp(v[1], "make")) { make(atoi(v[2]), atof(v[3]), atoll(v[4]), v[5], c > 6 ? atof(v[6]) : 13.0); return 0; }
    if (c >= 3 && !strcmp(v[1], "height")) { Tile *t = load(v[2]); double x, y; while (scanf("%lf %lf", &x, &y) == 2) printf("%.3f\n", hat(t, 0, x / t->cell, y / t->cell) * t->cell); return 0; }
    if (c < 7 || strcmp(v[1], "fly")) { fprintf(stderr, "make, fly or height\n"); return 1; }
    Tile *t = load(v[2]), *big = strcmp(v[3], "-") ? load(v[3]) : NULL; int W = atoi(v[4]), H = atoi(v[5]), S = atoi(v[6]); double p[8000][7]; int n = 0;
    while (n < 8000 && scanf("%lf %lf %lf %lf %lf %lf %lf", p[n], p[n] + 1, p[n] + 2, p[n] + 3, p[n] + 4, p[n] + 5, p[n] + 6) == 7) n++;
    uint8_t *f = malloc((size_t)W * H); static const double J[8][2] = {{0.25, 0.25}, {0.75, 0.75}, {0.75, 0.25}, {0.25, 0.75}, {0.5, 0.0}, {0.0, 0.5}, {0.5, 1.0}, {1.0, 0.5}};
    for (int i = 0; i < n; i++) {
        double M[8][12]; for (int s = 0; s < S; s++) { double k = 0.5 * s / S, q[7]; int j = i + 1 < n ? i + 1 : i; for (int a = 0; a < 7; a++) q[a] = p[i][a] * (1 - k) + p[j][a] * k; /* the shutter is open for half of the frame */
            double y = q[3] * M_PI / 180, e = q[4] * M_PI / 180, r = q[5] * M_PI / 180, F[3] = {sin(y) * cos(e), cos(y) * cos(e), sin(e)}, R[3] = {cos(y), -sin(y), 0}, U[3] = {R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]}, g = tan(q[6] * M_PI / 360);
            for (int a = 0; a < 3; a++) { double ra = R[a] * cos(r) + U[a] * sin(r), ua = U[a] * cos(r) - R[a] * sin(r); M[s][a] = q[a] / t->cell; M[s][3 + a] = F[a]; M[s][6 + a] = ra * g; M[s][9 + a] = ua * g; } }
        double pa = 2 * tan(p[i][6] * M_PI / 360) / W;
        #pragma omp parallel for schedule(dynamic, 8)
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float a = 0; for (int s = 0; s < S; s++) { double *m = M[s], u = 2 * (x + J[s][0]) / W - 1, w = (H - 2 * (y + J[s][1])) / W, d[3]; for (int b = 0; b < 3; b++) d[b] = m[3 + b] + u * m[6 + b] + w * m[9 + b]; double l = 1 / sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); a += ray(t, big, m[0], m[1], m[2], d[0] * l, d[1] * l, d[2] * l, pa); } f[(size_t)y * W + x] = (uint8_t)(a / S + 0.5f); }
        fwrite(f, 1, (size_t)W * H, stdout); fflush(stdout); }
    return 0;
}
