// position based cloth: keep edge lengths, push out of the body, light gravity (own code)
#include <math.h>
void relax(int n, float *x, float *v, const float *im, int m, const int *e, const float *len, const float *st, int nt, const int *near, const float *bp, const float *bn, const float *gap, int it, float g) {
  for (int k = 0; k < it; k++) {
    for (int i = 0; i < n; i++) if (im[i] > 0) { float *p = x + i*3, *q = v + i*3; q[1] -= g; for (int c = 0; c < 3; c++) { q[c] *= .96f; p[c] += q[c]; } }
    static float o[3000000]; for (int i = 0; i < n*3; i++) o[i] = x[i] - v[i];
    for (int r = 0; r < 6; r++) for (int j = 0; j < m; j++) { int a = e[j*2]*3, b = e[j*2+1]*3; float wa = im[a/3], wb = im[b/3], w = wa + wb; if (w <= 0) continue; float d[3], L = 0; for (int c = 0; c < 3; c++) { d[c] = x[b+c] - x[a+c]; L += d[c]*d[c]; } L = sqrtf(L) + 1e-9f; float s = (L - len[j]) / L * st[j] / w; if (st[j] < .2f && L > len[j]) continue; for (int c = 0; c < 3; c++) { x[a+c] += wa*s*d[c]; x[b+c] -= wb*s*d[c]; } }
    for (int i = 0; i < n; i++) if (im[i] > 0) { int q = near[i]*3; float d = 0; for (int c = 0; c < 3; c++) d += (x[i*3+c] - bp[q+c]) * bn[q+c]; if (d < gap[i]) for (int c = 0; c < 3; c++) x[i*3+c] += (gap[i] - d) * bn[q+c]; }
    for (int i = 0; i < n*3; i++) v[i] = im[i/3] > 0 ? (x[i] - o[i]) * .9f : 0;
  }
}
