// Recursions of the risk models. cc -O2 -shared -fPIC -o libfast.dylib fast.c
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#define BAD 1e10

static double t_const(double nu) {
    return lgamma((nu + 1) / 2) - lgamma(nu / 2) - 0.5 * log(M_PI * (nu - 2));
}

// h[0..n]: h[i] is the variance forecast for return i; h[n] is the next day.
double gjr(int n, const double *r, double w, double a, double g, double b, double nu,
           double h0, double *h) {
    if (!(w > 0 && a >= 0 && b >= 0 && a + g >= 0 && a + g / 2 + b < 0.9999 && nu > 2.05 && nu < 200))
        return BAD;
    double c = t_const(nu), ll = 0;
    h[0] = h0;
    for (int i = 0; i < n; i++) {
        double e = r[i] * r[i];
        ll += c - 0.5 * log(h[i]) - (nu + 1) / 2 * log1p(e / (h[i] * (nu - 2)));
        h[i + 1] = w + (a + (r[i] < 0 ? g : 0)) * e + b * h[i];
    }
    return isfinite(ll) ? -ll : BAD;
}

// Log-linear Realized GARCH: lh[i] = log variance of return i; lx = log realized variance.
double rgarch(int n, const double *r, const double *lx, double w, double b, double g,
              double nu, double lh0, double *lh) {
    if (!(b >= 0 && b < 0.9999 && g >= 0 && g < 2 && nu > 2.05 && nu < 200)) return BAD;
    double c = t_const(nu), ll = 0;
    lh[0] = lh0;
    for (int i = 0; i < n; i++) {
        ll += c - 0.5 * lh[i] - (nu + 1) / 2 * log1p(r[i] * r[i] * exp(-lh[i]) / (nu - 2));
        lh[i + 1] = w + b * lh[i] + g * lx[i];
    }
    return isfinite(ll) ? -ll : BAD;
}

// CAViaR, asymmetric slope. q[i] is the quantile forecast for return i.
double caviar(int n, const double *r, double tau, double b0, double b1, double b2,
              double b3, double q0, double *q) {
    if (!(b1 >= 0 && b1 < 0.9999)) return BAD;
    double loss = 0;
    q[0] = q0;
    for (int i = 0; i < n; i++) {
        double d = r[i] - q[i];
        loss += d >= 0 ? tau * d : (tau - 1) * d;
        double x = b0 + b1 * q[i] + (r[i] > 0 ? b2 : b3) * r[i];
        q[i + 1] = x < -0.1 ? x : -0.1;
        if (!(q[i + 1] > -1e4)) return BAD;
    }
    return isfinite(loss) ? loss / n : BAD;
}

// Forward filter of a two-state chain. d: n x 2 densities; pred: n x 2 predicted
// probabilities before seeing day i; filt: after it. Returns the log likelihood.
double filter2(int n, const double *d, const double *P, const double *p0, double *pred,
               double *filt) {
    double ll = 0, a = p0[0], b = p0[1];
    for (int i = 0; i < n; i++) {
        pred[2 * i] = a; pred[2 * i + 1] = b;
        double x = a * d[2 * i], y = b * d[2 * i + 1], s = x + y;
        if (!(s > 1e-300)) { x = a; y = b; s = 1; ll -= 690; } else ll += log(s);
        x /= s; y /= s;
        filt[2 * i] = x; filt[2 * i + 1] = y;
        a = x * P[0] + y * P[2]; b = x * P[1] + y * P[3];
    }
    return ll;
}

// Smoother: sm n x 2, xi: expected number of transitions (4).
void smooth2(int n, const double *P, const double *pred, const double *filt, double *sm,
             double *xi) {
    for (int j = 0; j < 4; j++) xi[j] = 0;
    sm[2 * n - 2] = filt[2 * n - 2]; sm[2 * n - 1] = filt[2 * n - 1];
    for (int i = n - 2; i >= 0; i--)
        for (int j = 0; j < 2; j++) {
            double s = 0;
            for (int k = 0; k < 2; k++) {
                double v = filt[2 * i + j] * P[2 * j + k] * sm[2 * i + 2 + k] /
                           fmax(pred[2 * i + 2 + k], 1e-300);
                xi[2 * j + k] += v; s += v;
            }
            sm[2 * i + j] = s;
        }
}

static uint64_t next(uint64_t *s) {  // splitmix64
    uint64_t z = (*s += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

// Share of simulated paths whose lowest low falls to `level` (a log) within `days`.
// zc, zl: past surprises of close and low against the previous close; f: weekday factors.
double paths(int m, const double *zc, const double *zl, int np, int days, double h1, double w,
             double a, double g, double b, const double *f, double level, uint64_t seed) {
    int hit = 0;
    for (int p = 0; p < np; p++) {
        double h = h1, c = 0;
        for (int k = 0; k < days; k++) {
            int i = (int)(next(&seed) % (uint64_t)m);
            double s = sqrt(h);
            if (c + zl[i] * s * f[k] <= level) { hit++; break; }
            double e = zc[i] * s;
            c += e * f[k];
            h = w + (a + (e < 0 ? g : 0)) * e * e + b * h;
        }
    }
    return (hit + 0.5) / (np + 1.0);
}
