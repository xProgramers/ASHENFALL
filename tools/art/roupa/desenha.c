/* Um quadro: malha posada -> amostras (z, normal, sombra do sol) -> pixels por votação. Mesmas contas de render3d.py + pixel.py, sem Blender. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define ESC 6
#define SM 700          /* lado do mapa de sombra */
#define CEL 0.55f       /* unidades por célula da sombra */
typedef struct { float esc, cx, cy, seno, cosseno, sol[3]; int q; } Cam;
static const float RAMPA[4][3] = {{.40f,.33f,.47f},{.66f,.59f,.72f},{.96f,.93f,.95f},{1.22f,1.16f,1.02f}};
static const float PELE[4][3] = {{.60f,.42f,.44f},{.82f,.66f,.64f},{1.02f,.99f,.96f},{1.14f,1.10f,1.04f}};
static inline float mn(float a, float b) { return a < b ? a : b; }
static inline float mx(float a, float b) { return a > b ? a : b; }

static void sombra(const float *V, int nt, const int *T, const float u[3], const float w[3], const float s[3], float *S) {
  for (int t = 0; t < nt; t++) {
    float x[3], y[3], d[3];
    for (int k = 0; k < 3; k++) { const float *p = V + 3 * T[3 * t + k]; x[k] = (p[0]*u[0]+p[1]*u[1]+p[2]*u[2]) / CEL + SM / 2; y[k] = (p[0]*w[0]+p[1]*w[1]+p[2]*w[2]) / CEL + SM / 2 - 60; d[k] = p[0]*s[0]+p[1]*s[1]+p[2]*s[2]; }
    float a = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0]); if (fabsf(a) < 1e-9f) continue;
    int x0 = mx(0, ceilf(mn(x[0], mn(x[1], x[2])) - .5f)), x1 = mn(SM - 1, floorf(mx(x[0], mx(x[1], x[2])) + .5f)), y0 = mx(0, ceilf(mn(y[0], mn(y[1], y[2])) - .5f)), y1 = mn(SM - 1, floorf(mx(y[0], mx(y[1], y[2])) + .5f));
    for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++) {
      float b = ((i-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(j-y[0])) / a, c = ((x[1]-x[0])*(j-y[0]) - (i-x[0])*(y[1]-y[0])) / a;
      if (b < -.02f || c < -.02f || b + c > 1.02f) continue;
      float z = d[0] + b*(d[1]-d[0]) + c*(d[2]-d[0]); if (z > S[j*SM+i]) S[j*SM+i] = z;
    }
  }
}
static void borra(float *A, int w, int h, float *tmp) {   /* gaussiana de sigma 7 amostras */
  static float K[29]; if (!K[0]) { float s = 0; for (int i = 0; i < 29; i++) { K[i] = expf(-i * i / 98.f); s += i ? 2 * K[i] : K[i]; } for (int i = 0; i < 29; i++) K[i] /= s; }
  for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { float s = A[y*w+x] * K[0]; for (int i = 1; i < 29; i++) { if (x - i >= 0) s += K[i] * A[y*w+x-i]; if (x + i < w) s += K[i] * A[y*w+x+i]; } tmp[y*w+x] = s; }
  for (int y = 0; y < h; y++) { float *o = A + y * w; for (int x = 0; x < w; x++) o[x] = tmp[y*w+x] * K[0]; for (int i = 1; i < 29; i++) { if (y - i >= 0) { const float *t = tmp + (y-i)*w; for (int x = 0; x < w; x++) o[x] += K[i] * t[x]; } if (y + i < h) { const float *t = tmp + (y+i)*w; for (int x = 0; x < w; x++) o[x] += K[i] * t[x]; } } }
}

/* V: posição no mundo, z já esticado. cor: [raridade][vértice][3]. tipo por material: bit0 pele, bit1 olho. Vc,Tc: corpo que só faz sombra.
   saída: O [raridade][q*q][3], Z [q*q] (1e4 = vazio), M [q*q] (material; 65 = traço do rosto) */
void quadro(const Cam *c, int nv, const float *V, int nt, const int *T, int nr, const float *cor, const unsigned char *mat, const float *br, const unsigned char *tipo,
            int ntc, const float *Vc, const int *Tc, float *O, float *Z, int *M) {
  int q = c->q, L = q * ESC, n2 = L * L; const float *s = c->sol; float fr[3] = {0, c->cosseno, -c->seno};
  float u[3] = {s[1], -s[0], 0}, lu = sqrtf(u[0]*u[0]+u[1]*u[1]); u[0] /= lu; u[1] /= lu; float w[3] = {s[1]*u[2]-s[2]*u[1], s[2]*u[0]-s[0]*u[2], s[0]*u[1]-s[1]*u[0]};
  float *N = calloc(nv * 3, 4), *S = malloc(SM * SM * 4), *z = malloc(n2 * 4), *bc = malloc(n2 * 8); int *id = malloc(n2 * 4);
  for (int i = 0; i < SM * SM; i++) S[i] = -1e9f;
  for (int i = 0; i < n2; i++) { z[i] = 1e4f; id[i] = -1; }
  sombra(V, nt, T, u, w, s, S); if (ntc) sombra(Vc, ntc, Tc, u, w, s, S);
  int bx0 = L, bx1 = -1, by0 = L, by1 = -1;
  for (int t = 0; t < nt; t++) {
    const int *f = T + 3 * t; const float *A = V + 3*f[0], *B = V + 3*f[1], *C = V + 3*f[2];
    float e[3] = {B[0]-A[0],B[1]-A[1],B[2]-A[2]}, g[3] = {C[0]-A[0],C[1]-A[1],C[2]-A[2]}, n[3] = {e[1]*g[2]-e[2]*g[1], e[2]*g[0]-e[0]*g[2], e[0]*g[1]-e[1]*g[0]};
    for (int k = 0; k < 3; k++) for (int j = 0; j < 3; j++) N[3*f[k]+j] += n[j];
    float x[3], y[3], d[3];
    for (int k = 0; k < 3; k++) { const float *p = V + 3*f[k]; x[k] = (p[0] * c->esc + c->cx) * ESC - .5f; y[k] = (c->cy - (p[1]*c->seno + p[2]*c->cosseno) * c->esc) * ESC - .5f; d[k] = p[1]*fr[1] + p[2]*fr[2] + 600; }
    float a = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0]); if (fabsf(a) < 1e-9f) continue;
    int x0 = mx(0, ceilf(mn(x[0], mn(x[1], x[2])))), x1 = mn(L - 1, floorf(mx(x[0], mx(x[1], x[2])))), y0 = mx(0, ceilf(mn(y[0], mn(y[1], y[2])))), y1 = mn(L - 1, floorf(mx(y[0], mx(y[1], y[2]))));
    for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++) {
      float b = ((i-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(j-y[0])) / a, k = ((x[1]-x[0])*(j-y[0]) - (i-x[0])*(y[1]-y[0])) / a;
      if (b < -1e-4f || k < -1e-4f || b + k > 1.0001f) continue;
      float zz = d[0] + b*(d[1]-d[0]) + k*(d[2]-d[0]); int p = j*L+i;
      if (zz < z[p]) { z[p] = zz; id[p] = a > 0 ? t : ~t - 1; bc[2*p] = b; bc[2*p+1] = k; if (i < bx0) bx0 = i; if (i > bx1) bx1 = i; if (j < by0) by0 = j; if (j > by1) by1 = j; }
    }
  }
  for (int i = 0; i < q * q; i++) { Z[i] = 1e4f; M[i] = 0; } memset(O, 0, nr * q * q * 12);
  if (bx1 >= 0) {
    bx0 = mx(0, bx0 - 2) / ESC; by0 = mx(0, by0 - 2) / ESC; bx1 = mn(L - 1, bx1 + 2) / ESC; by1 = mn(L - 1, by1 + 2) / ESC;
    int X0 = bx0 * ESC, Y0 = by0 * ESC, W = (bx1 - bx0 + 1) * ESC, H = (by1 - by0 + 1) * ESC; float *G = malloc(W*H*4), *A = malloc(W*H*4), *tmp = malloc(W*H*4);
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { int p = (j+Y0)*L+i+X0, o = j*W+i; A[o] = id[p] != -1; G[o] = A[o] ? z[p] - 600 : 0; }
    borra(G, W, H, tmp); borra(A, W, H, tmp);
    for (int py = by0; py <= by1; py++) for (int px = bx0; px <= bx1; px++) {
      int nA = 0, ma[36], to[36]; float zs[36], *C = malloc(36 * nr * 3 * 4), voto[67] = {0};
      for (int k = 0; k < 36; k++) {
        int i = px*ESC + k % 6, j = py*ESC + k / 6, p = j*L+i; ma[k] = -1; if (id[p] == -1) continue;
        int frente = id[p] >= 0, t = frente ? id[p] : ~(id[p] + 1); const int *f = T + 3*t; float b = bc[2*p], g = bc[2*p+1], a = 1-b-g, n[3], P[3], l = 0;
        for (int e = 0; e < 3; e++) { n[e] = a*N[3*f[0]+e] + b*N[3*f[1]+e] + g*N[3*f[2]+e]; P[e] = a*V[3*f[0]+e] + b*V[3*f[1]+e] + g*V[3*f[2]+e]; l += n[e]*n[e]; }
        { const float *A1 = V+3*f[0], *B1 = V+3*f[1], *C1 = V+3*f[2]; float e1[3] = {B1[0]-A1[0],B1[1]-A1[1],B1[2]-A1[2]}, e2[3] = {C1[0]-A1[0],C1[1]-A1[1],C1[2]-A1[2]}, ny = e1[2]*e2[0]-e1[0]*e2[2], nz = e1[0]*e2[1]-e1[1]*e2[0]; l = sqrtf(l) + 1e-12f; if (ny*fr[1] + nz*fr[2] > 0) l = -l; }
        for (int e = 0; e < 3; e++) n[e] /= l;
        float ndl = n[0]*s[0]+n[1]*s[1]+n[2]*s[2], som = 0;
        if (ndl > .05f) { int i2 = lroundf((P[0]*u[0]+P[1]*u[1]+P[2]*u[2]) / CEL + SM/2), j2 = lroundf((P[0]*w[0]+P[1]*w[1]+P[2]*w[2]) / CEL + SM/2 - 60); float d = P[0]*s[0]+P[1]*s[1]+P[2]*s[2]; som = i2 < 0 || j2 < 0 || i2 >= SM || j2 >= SM || S[j2*SM+i2] < d + 1.0f + .55f * sqrtf(mx(0, 1-ndl*ndl)) / ndl; }
        int o = (j-Y0)*W + i-X0; float oc = mn(mx((z[p] - 600 - G[o] / (A[o] + 1e-6f)) * .035f, 0), .35f), lz = mn(ndl*.5f+.5f, .36f+.70f*som) - oc + .05f*n[2], B = a*br[f[0]] + b*br[f[1]] + g*br[f[2]];
        int m = mat[a > b ? (a > g ? f[0] : f[2]) : (b > g ? f[1] : f[2])], tom;
        if (B > .6f) { lz += .10f * sinf(n[0]*6 + n[2]*4); tom = (lz >= .30f) + (lz >= .46f) + (lz >= .66f); } else tom = (lz >= .34f) + (lz >= .56f) + (lz >= .86f);
        ma[k] = m; to[k] = tom; zs[k] = z[p]; nA++; voto[m] += tipo[m] & 2 ? 3 : 1;
        for (int r = 0; r < nr; r++) for (int e = 0; e < 3; e++) { const float *cr = cor + r*nv*3; C[(k*nr+r)*3+e] = a*cr[3*f[0]+e] + b*cr[3*f[1]+e] + g*cr[3*f[2]+e]; }
      }
      if (nA >= .42f * 36) {
        int m = 1; for (int k = 1; k < 66; k++) if (voto[k] > voto[m]) m = k;
        int n = 0, ne = 0, nt_[4] = {0}, o = py*q+px; float zt = 0, zb = 0; int nb = 0;
        #define ESCURO(k) (C[(k)*nr*3] + C[(k)*nr*3+1] + C[(k)*nr*3+2] < .9f)
        for (int k = 0; k < 36; k++) if (ma[k] == m) { n++; zt += zs[k]; nt_[to[k]]++; ne += ESCURO(k); }
        if ((tipo[m] & 1) && ne > .16f * n) {
          for (int k = 0; k < 36; k++) if (ma[k] == m && ESCURO(k)) for (int e = 0; e < 3*nr; e++) O[(e/3*q*q+o)*3+e%3] += C[k*nr*3+e] / ne * .55f;
          Z[o] = zt / n; M[o] = 65;
        } else {
          int t = 0; for (int k = 1; k < 4; k++) if (nt_[k] > nt_[t]) t = k;
          const float *R = tipo[m] & 1 ? PELE[t] : RAMPA[t];
          for (int k = 0; k < 36; k++) if (ma[k] == m && to[k] == t) { nb++; zb += zs[k]; for (int e = 0; e < 3*nr; e++) O[(e/3*q*q+o)*3+e%3] += mn(1, C[k*nr*3+e] * R[e%3]); }
          for (int e = 0; e < 3*nr; e++) O[(e/3*q*q+o)*3+e%3] /= nb;
          Z[o] = zb / nb; M[o] = m;
        }
      }
      free(C);
    }
    free(G); free(A); free(tmp);
  }
  free(N); free(S); free(z); free(bc); free(id);
}
