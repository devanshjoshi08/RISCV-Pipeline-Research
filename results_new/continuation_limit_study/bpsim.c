// Trace-driven branch-predictor limit simulator for speculative vs. resolved global history.
//
// Build:  cc -O3 -march=native -o /tmp/limit_study/bpsim bpsim.c
//
// Two modes:
//   bpsim rtl   TRACE ROI_BRANCHES SPEC CKPT STAGE
//       Cycle-exact replay of the in-house RTL predictor (PHT64/GHR6/BTB32, JAL in history,
//       BTB-gated prediction and spec shifts, spec shifts repeated on every held IF/IF2 cycle,
//       flush on mispredict/JAL/JALR with spec<=committed restore) using the variant's own trace
//       timing.  Prints ROI mispredictions and per-branch agreement with the RTL's own prediction.
//
//   bpsim limit TRACE ROI_BRANCHES  < config lines
//       Clean limit model.  Each stdin line is one configuration:
//         timing L N W stallscale dfront jalflush jalhist predictor policy
//       timing   c = cycles (gaps from the trace's instruction indices and measured stall cycles)
//                b = branch slots (one control event per time unit, fixed K = L in flight)
//                t = cycles, but per-event predict->resolve delay taken from the trace (L ignored)
//       L        predict->resolve latency (cycles, or branches in b mode)
//       N        predictor read latency: the index (history + table read) is formed N units before use
//       W        fetch width in instructions/cycle (c/t modes)
//       stallscale multiplier on measured non-ideal front-end stall cycles (c/t modes)
//       dfront   cycles from a redirect to the first prediction of the new path (>=1)
//       jalflush 1 = JAL/JALR drain the pipeline like the RTL (0 = ideal BTB/RAS, no drain)
//       jalhist  1 = JAL shifts a 1 into global history and trains the PHT (RTL quirk)
//       predictor bimodal:B | gshare:G:H | tourn:B:G:H | tage:BASE:T:LOG:TAG:HMIN:HMAX
//       policy   A (resolved predict, live train) B (resolved, checkpoint) C (spec, live)
//                D (spec, checkpoint) O (oracle: perfect fresh history, checkpoint)
//                F (fixed lag: predict+train with history missing exactly N most recent branches)
//       Output: one CSV line per configuration.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct {
  int kind;            // 0 branch, 1 JAL, 2 JALR
  uint32_t pc;
  int taken, rtl_pred, rtl_mis;
  long pcyc, rcyc, if2cyc;
  long n;              // EX2 instruction index
  double e;            // non-ideal front-end stall cycles before this event (derived)
} ev_t;

static ev_t *E; static long NE;
static long roi_a, roi_b;           // event index range [roi_a, roi_b)
static long roi_n0, roi_n1;         // instruction indices at ROI bounds

static void load_trace(const char *path, long expect_branches, int dfront) {
  FILE *f = fopen(path, "r");
  if (!f) { perror(path); exit(1); }
  long cap = 1 << 20; E = malloc(cap * sizeof(ev_t)); NE = 0;
  long csr_cyc[4096], csr_n[4096], csr_ev[4096]; int ncsr = 0;
  char line[512];
  csr_cyc[0] = 0; csr_n[0] = 0; csr_ev[0] = 0; ncsr = 1;   // virtual read at reset (some images count from reset)
  while (fgets(line, sizeof line, f)) {
    int kind, taken, pred, btb, spec, comm, ckpt, mis; long pcyc, rcyc, if2, sh, n; unsigned pc;
    if (sscanf(line, "%d %ld %ld %ld %ld %x %d %d %d %d %d %d %ld %d", &kind, &pcyc, &rcyc, &if2, &sh,
               &pc, &taken, &pred, &btb, &spec, &comm, &ckpt, &n, &mis) != 14) continue;
    if (kind == 3) {
      if ((pc == 0xb04 || pc == 0xc04) && ncsr < 4096) { csr_cyc[ncsr] = rcyc; csr_n[ncsr] = n; csr_ev[ncsr] = NE; ncsr++; }
      continue;
    }
    if (NE == cap) { cap *= 2; E = realloc(E, cap * sizeof(ev_t)); }
    ev_t *x = &E[NE++];
    x->kind = kind; x->pc = pc; x->taken = taken; x->rtl_pred = pred; x->rtl_mis = mis;
    x->pcyc = pcyc; x->rcyc = rcyc; x->if2cyc = if2; x->n = n; x->e = 0;
  }
  fclose(f);
  // ROI: a pair of branch-counter CSR reads whose enclosed conditional-branch count matches.
  roi_a = 0; roi_b = NE; roi_n0 = 0; roi_n1 = NE ? E[NE - 1].n : 0;
  int found = 0;
  for (int a = 0; a < ncsr && !found; a++)
    for (int b = a + 1; b < ncsr && !found; b++) {
      long cnt = 0;
      for (long i = csr_ev[a]; i < csr_ev[b]; i++) cnt += (E[i].kind == 0);
      if (cnt == expect_branches) { roi_a = csr_ev[a]; roi_b = csr_ev[b]; roi_n0 = csr_n[a]; roi_n1 = csr_n[b]; found = 1; }
    }
  if (!found && ncsr == 1) {   // trace already restricted to the measured region (CVA6 exports)
    long cnt = 0; for (long i = 0; i < NE; i++) cnt += (E[i].kind == 0);
    if (cnt == expect_branches) { roi_a = 0; roi_b = NE; roi_n0 = NE ? E[0].n : 0; found = 1; }
  }
  if (!found) { fprintf(stderr, "ROI with %ld branches not found in %s\n", expect_branches, path); exit(2); }
  // Non-ideal stall cycles between consecutive events, measured relative to the previous
  // event or (if the RTL flushed in between) to the RTL's redirect.
  long anchor_cyc = -1, anchor_n = -1; long neg = 0;
  for (long i = 0; i < NE; i++) {
    double e;
    if (i == 0) e = 0;
    else if (anchor_cyc >= 0 && anchor_cyc >= E[i - 1].pcyc)
      e = (double)(E[i].pcyc - (anchor_cyc + dfront - 1)) - (double)(E[i].n - anchor_n);
    else e = (double)(E[i].pcyc - E[i - 1].pcyc) - (double)(E[i].n - E[i - 1].n);
    if (e < 0) { neg++; e = 0; }
    E[i].e = e;
    if (E[i].rtl_mis || E[i].kind != 0) { anchor_cyc = E[i].rcyc; anchor_n = E[i].n; }
  }
  if (getenv("BPSIM_VERBOSE")) fprintf(stderr, "events=%ld roi=[%ld,%ld) negative_gaps=%ld\n", NE, roi_a, roi_b, neg);
}

/* ------------------------------------------------------------------ RTL replay */
static int rtl_mode(int spec_v, int ckpt_v) {
  uint8_t pht[64]; for (int i = 0; i < 64; i++) pht[i] = 1;
  int bv[32] = {0}; uint32_t btag[32]; int btype[32];   // type 0 BRANCH, 1 JAL
  unsigned spec = 0, comm = 0;
  long *pend = malloc(NE * sizeof(long)); long ph = 0, pt = 0;
  int *mpred = malloc(NE * sizeof(int)); unsigned *mck = malloc(NE * sizeof(unsigned));
  long mis = 0, agree = 0, nb = 0, all_mis = 0;
  #define RESOLVE_BEFORE(cyc) while (ph < pt && E[pend[ph]].rcyc < (cyc)) { \
      ev_t *y = &E[pend[ph]]; long j = pend[ph++]; \
      int act = y->kind == 0 ? y->taken : 1; unsigned old = comm; \
      if (y->kind <= 1) { \
        unsigned tg = ckpt_v ? mck[j] : comm; unsigned ti = ((y->pc >> 2) & 63) ^ tg; \
        if (act && pht[ti] < 3) pht[ti]++; else if (!act && pht[ti] > 0) pht[ti]--; \
        if (act) { int bi = (y->pc >> 2) & 31; bv[bi] = 1; btag[bi] = y->pc >> 7; btype[bi] = y->kind; } \
        comm = ((comm << 1) | act) & 63; } \
      int fl = (y->kind == 0 && mpred[j] != y->taken) || y->kind >= 1; \
      if (fl && spec_v) spec = (y->kind <= 1) ? (((old << 1) | act) & 63) : old; }
  for (long i = 0; i < NE; i++) {
    ev_t *x = &E[i];
    int pred = 0; unsigned pg = 0;
    for (long c = x->pcyc - x->if2cyc + 1; c <= x->pcyc; c++) {
      RESOLVE_BEFORE(c);
      int bi = (x->pc >> 2) & 31;
      int hit = bv[bi] && btag[bi] == (x->pc >> 7);
      pg = spec_v ? spec : comm;
      unsigned idx = ((x->pc >> 2) & 63) ^ pg;
      if (!hit) pred = 0;
      else if (btype[bi] == 1) pred = 1;
      else pred = pht[idx] >> 1;
      if (spec_v && hit && btype[bi] == 0) spec = ((spec << 1) | pred) & 63;
    }
    mpred[i] = pred; mck[i] = pg;
    if (x->kind == 0) {
      int m = pred != x->taken;
      all_mis += m;
      if (i >= roi_a && i < roi_b) { nb++; mis += m; agree += (pred == x->rtl_pred); }
    }
    pend[pt++] = i;
  }
  RESOLVE_BEFORE(1L << 62);
  long rtl_mis = 0; for (long i = roi_a; i < roi_b; i++) if (E[i].kind == 0) rtl_mis += E[i].rtl_mis;
  printf("roi_branches=%ld model_mispredictions=%ld rtl_trace_mispredictions=%ld prediction_agreement=%ld whole_program_model_mispredictions=%ld roi_instructions=%ld\n",
         nb, mis, rtl_mis, agree, all_mis, roi_n1 - roi_n0);
  return 0;
}

/* ------------------------------------------------------------------ history */
static uint64_t *HB; static long HN, HW;   // reversed bit array: event p at bit HN-1-p
static inline uint64_t hextract(long start, int L) {   // L <= 64; bits beyond HN read as 0
  if (L <= 0) return 0;
  long w = start >> 6; int off = start & 63;
  uint64_t v = HB[w] >> off;
  if (off) v |= HB[w + 1] << (64 - off);
  return L == 64 ? v : (v & ((1ULL << L) - 1));
}
// last L history bits before position k, bit0 = most recent
// k < 0 selects an explicit 64-bit history value SPECV[-k-1] (as-implemented spec register).
static uint64_t *SPECV;
static inline uint64_t hist(long k, int L) {
  if (k < 0) return L >= 64 ? SPECV[-k - 1] : (SPECV[-k - 1] & ((1ULL << L) - 1));
  return hextract(HN - k, L);
}
static inline uint32_t fold64(uint64_t x, int w) {
  uint32_t r = 0; uint64_t m = (1ULL << w) - 1;
  while (x) { r ^= (uint32_t)(x & m); x >>= w; }
  return r;
}
static inline uint32_t hfold(long k, int L, int w) {
  uint32_t r = 0; long s = HN - k;
  if (k < 0) { uint64_t v = hist(k, L > 64 ? 64 : L); r = fold64(v, w);
    return ((r << 3) | (r >> (w - 3))) & ((1u << w) - 1); }
  while (L > 0) { int c = L > 64 ? 64 : L; uint64_t v = hextract(s, c);
    r ^= fold64(v, w); r = ((r << 3) | (r >> (w - 3))) & ((1u << w) - 1); // rotate to mix chunks
    s += c; L -= c; }
  return r;
}

/* ------------------------------------------------------------------ predictors */
typedef struct {
  int type; // 0 bimodal 1 gshare 2 tournament 3 tage
  int b, g, h;
  uint8_t *bim, *gsh, *cho;
  // tage
  int T, lg, tagb, hl[16];
  int8_t *tc[16]; uint16_t *tt[16]; uint8_t *tu[16];
  int use_alt; long nupd; uint32_t lfsr;
  double bits;
} pred_t;

static void ctr2(uint8_t *c, int t) { if (t) { if (*c < 3) (*c)++; } else if (*c > 0) (*c)--; }

static pred_t *pred_new(const char *s) {
  pred_t *p = calloc(1, sizeof *p);
  if (!strncmp(s, "bimodal:", 8)) { p->type = 0; p->b = atoi(s + 8); }
  else if (!strncmp(s, "gshare:", 7)) { p->type = 1; sscanf(s + 7, "%d:%d", &p->g, &p->h); }
  else if (!strncmp(s, "tourn:", 6)) { p->type = 2; sscanf(s + 6, "%d:%d:%d", &p->b, &p->g, &p->h); }
  else if (!strncmp(s, "tage:", 5)) { p->type = 3; int hmin, hmax;
    sscanf(s + 5, "%d:%d:%d:%d:%d:%d", &p->b, &p->T, &p->lg, &p->tagb, &hmin, &hmax);
    for (int i = 0; i < p->T; i++)
      p->hl[i] = (int)lround(hmin * pow((double)hmax / hmin, p->T > 1 ? (double)i / (p->T - 1) : 0));
    for (int i = 0; i < p->T; i++) { size_t n = 1u << p->lg;
      p->tc[i] = calloc(n, 1); p->tt[i] = calloc(n, 2); p->tu[i] = calloc(n, 1); }
    p->lfsr = 0xACE1u; }
  else { fprintf(stderr, "bad predictor %s\n", s); exit(1); }
  if (p->b) { p->bim = malloc(1u << p->b); memset(p->bim, p->type == 3 ? 2 : 1, 1u << p->b); }
  if (p->g) { p->gsh = malloc(1u << p->g); memset(p->gsh, 1, 1u << p->g); }
  if (p->type == 1 && getenv("BPSIM_GINIT")) {   // validation only: seed gshare counters (comma list)
    const char *q = getenv("BPSIM_GINIT"); for (uint32_t i = 0; i < (1u << p->g) && *q; i++) {
      p->gsh[i] = (uint8_t)atoi(q); while (*q && *q != ',') q++; if (*q) q++; } }
  if (p->type == 2) { p->cho = malloc(1u << p->b); memset(p->cho, 1, 1u << p->b); }
  p->bits = (p->b ? 2.0 * (1u << p->b) : 0) + (p->g ? 2.0 * (1u << p->g) : 0) + (p->type == 2 ? 2.0 * (1u << p->b) : 0)
          + (p->type == 3 ? p->T * (double)(1u << p->lg) * (3 + 2 + p->tagb) : 0);
  return p;
}
static void pred_free(pred_t *p) {
  free(p->bim); free(p->gsh); free(p->cho);
  for (int i = 0; i < p->T; i++) { free(p->tc[i]); free(p->tt[i]); free(p->tu[i]); }
  free(p);
}
static inline uint32_t gidx(pred_t *p, uint32_t pc, long k) {
  uint32_t m = (1u << p->g) - 1;
  uint32_t hv = p->h <= p->g ? (uint32_t)hist(k, p->h) : hfold(k, p->h, p->g);
  return ((pc >> 2) ^ hv) & m;
}
typedef struct { int prov, alt, provpred, altpred, pred; uint32_t idx[16], tag[16]; } tl_t;
static void tage_lookup(pred_t *p, uint32_t pc, long k, tl_t *r) {
  uint32_t pcs = pc >> 2;
  r->prov = r->alt = -1;
  for (int i = 0; i < p->T; i++) {
    int L = p->hl[i];
    uint32_t fi = hfold(k, L, p->lg);
    uint32_t ft = hfold(k, L, p->tagb), ft2 = hfold(k, L, p->tagb - 1);
    r->idx[i] = (pcs ^ (pcs >> p->lg) ^ fi ^ (uint32_t)i * 0x9E37u) & ((1u << p->lg) - 1);
    r->tag[i] = (pcs ^ ft ^ (ft2 << 1)) & ((1u << p->tagb) - 1);
  }
  for (int i = p->T - 1; i >= 0; i--)
    if (p->tt[i][r->idx[i]] == r->tag[i]) { if (r->prov < 0) r->prov = i; else { r->alt = i; break; } }
  int bpred = p->bim[pcs & ((1u << p->b) - 1)] >> 1;
  r->altpred = r->alt >= 0 ? (p->tc[r->alt][r->idx[r->alt]] >= 0) : bpred;
  if (r->prov >= 0) {
    int8_t c = p->tc[r->prov][r->idx[r->prov]];
    r->provpred = c >= 0;
    int weak = (c == 0 || c == -1);
    r->pred = (weak && p->use_alt >= 0) ? r->altpred : r->provpred;
  } else { r->provpred = bpred; r->pred = bpred; }
}
static int pred_predict(pred_t *p, uint32_t pc, long k) {
  switch (p->type) {
    case 0: return p->bim[(pc >> 2) & ((1u << p->b) - 1)] >> 1;
    case 1: return p->gsh[gidx(p, pc, k)] >> 1;
    case 2: { uint32_t bi = (pc >> 2) & ((1u << p->b) - 1);
      return (p->cho[bi] >= 2) ? (p->gsh[gidx(p, pc, k)] >> 1) : (p->bim[bi] >> 1); }
    default: { tl_t r; tage_lookup(p, pc, k, &r); return r.pred; }
  }
}
static void pred_update(pred_t *p, uint32_t pc, long k, int t) {
  switch (p->type) {
    case 0: ctr2(&p->bim[(pc >> 2) & ((1u << p->b) - 1)], t); return;
    case 1: ctr2(&p->gsh[gidx(p, pc, k)], t); return;
    case 2: { uint32_t bi = (pc >> 2) & ((1u << p->b) - 1); uint32_t gi = gidx(p, pc, k);
      int pb = p->bim[bi] >> 1, pg = p->gsh[gi] >> 1;
      if (pb != pg) ctr2(&p->cho[bi], pg == t);
      ctr2(&p->bim[bi], t); ctr2(&p->gsh[gi], t); return; }
    default: {
      tl_t r; tage_lookup(p, pc, k, &r);
      uint32_t bi = (pc >> 2) & ((1u << p->b) - 1);
      if (r.prov >= 0) {
        int8_t *c = &p->tc[r.prov][r.idx[r.prov]];
        int weak = (*c == 0 || *c == -1);
        if (weak && r.provpred != r.altpred) { if (r.altpred == t) { if (p->use_alt < 7) p->use_alt++; } else if (p->use_alt > -8) p->use_alt--; }
        if (t) { if (*c < 3) (*c)++; } else if (*c > -4) (*c)--;
        if (r.provpred != r.altpred) { uint8_t *u = &p->tu[r.prov][r.idx[r.prov]];
          if (r.provpred == t) { if (*u < 3) (*u)++; } else if (*u > 0) (*u)--; }
        if (r.alt < 0) ctr2(&p->bim[bi], t);
      } else ctr2(&p->bim[bi], t);
      if (r.pred != t && r.prov < p->T - 1) {
        int start = r.prov + 1;
        p->lfsr = (p->lfsr >> 1) ^ (-(p->lfsr & 1u) & 0xB400u);
        if ((p->lfsr & 1) && start < p->T - 1) start++;
        int done = 0;
        for (int i = start; i < p->T && !done; i++)
          if (p->tu[i][r.idx[i]] == 0) { p->tt[i][r.idx[i]] = r.tag[i]; p->tc[i][r.idx[i]] = t ? 0 : -1; done = 1; }
        if (!done) for (int i = r.prov + 1; i < p->T; i++) if (p->tu[i][r.idx[i]] > 0) p->tu[i][r.idx[i]]--;
      }
      if ((++p->nupd & ((1 << 18) - 1)) == 0)
        for (int i = 0; i < p->T; i++) for (uint32_t j = 0; j < (1u << p->lg); j++) p->tu[i][j] >>= 1;
    }
  }
}

/* ------------------------------------------------------------------ limit model */
static long *HPOS;   // number of history events before event i
static void build_history(int jalhist) {
  HPOS = malloc((NE + 1) * sizeof(long));
  long h = 0;
  for (long i = 0; i < NE; i++) { HPOS[i] = h; if (E[i].kind == 0 || (jalhist && E[i].kind == 1)) h++; }
  HPOS[NE] = h; HN = h; HW = (h >> 6) + 16;
  free(HB); HB = calloc(HW, 8);
  for (long i = 0; i < NE; i++)
    if (E[i].kind == 0 || (jalhist && E[i].kind == 1)) {
      long p = HPOS[i]; long q = HN - 1 - p; int bit = E[i].kind == 0 ? E[i].taken : 1;
      if (bit) HB[q >> 6] |= 1ULL << (q & 63);
    }
}

static void limit_run(const char *cfgline, const char *trace) {
  char timing; double L, N, W, ss, df; int jf, jh, btb = 0, Q = 0; char ps[128], pol;
  int nf = sscanf(cfgline, " %c %lf %lf %lf %lf %lf %d %d %127s %c %d %d", &timing, &L, &N, &W, &ss, &df, &jf, &jh, ps, &pol, &btb, &Q);
  if (nf < 10) return;
  static int cur_jh = -1;
  if (jh != cur_jh) { build_history(jh); cur_jh = jh; }
  pred_t *p = pred_new(ps);
  // optional RTL-style BTB gating: direct-mapped, full tag, allocate on taken, miss => predict NT
  int *bv = NULL; uint32_t *bt = NULL;
  if (btb) { bv = calloc(1u << btb, sizeof(int)); bt = calloc(1u << btb, sizeof(uint32_t)); }
  free(SPECV); SPECV = calloc(NE, sizeof(uint64_t));
  uint64_t specreg = 0;
  int specpol = (pol == 'C' || pol == 'D');
  long *rk = malloc(NE * sizeof(long));         // training history count per event
  long *rc = malloc(NE * sizeof(long)); long *cc = malloc(NE * sizeof(long));
  long ph = 0;   // first unresolved event
  long pp = 0;   // first event not yet "fetched before index formation"
  double t = 0, rprev = -1e18; int drain = 0; double drain_r = 0;
  long nb = 0, mis = 0, unres_sum = 0, unres_pos = 0, hdiff = 0, ncond_before = 0;
  long *condpos = malloc((NE + 1) * sizeof(long));
  double t_roi0 = 0, t_roi1 = 0;
  for (long i = 0; i < NE; i++) {
    ev_t *x = &E[i];
    condpos[i] = ncond_before;
    double g;
    if (timing == 'b') g = 1;
    else g = (i ? (double)(x->n - E[i - 1].n) / W : 0) + ss * x->e;
    if (Q && (i == 0 || drain)) specreg = hist(HPOS[i], 64);   // flush restore: spec <= committed
    if (timing == 'r') t = (double)x->pcyc;   // static replay of the host's own timing
    else if (i == 0) t = 0;
    else if (drain) t = drain_r + (timing == 'b' ? 1 : (df - 1) + g) + (pol == 'F' ? 0 : N);
    else t = t + g;
    drain = 0;
    long cyc = (long)floor(t + 1e-9);
    cc[i] = cyc;
    long cidx = cyc - (pol == 'F' ? 0 : (long)N);   // for F, N is the history lag, not a read latency
    if (i == roi_a) t_roi0 = t;
    if (i == roi_b) t_roi1 = t;
    while (ph < i && rc[ph] < cidx) {
      ev_t *y = &E[ph];
      if (y->kind == 0) pred_update(p, y->pc, rk[ph], y->taken);
      else if (jh && y->kind == 1) pred_update(p, y->pc, rk[ph], 1);
      if (btb && (y->kind == 0 ? y->taken : (jh && y->kind == 1))) {
        uint32_t bi = (y->pc >> 2) & ((1u << btb) - 1); bv[bi] = 1; bt[bi] = y->pc >> (2 + btb); }
      ph++;
    }
    while (pp < i && cc[pp] < cidx) pp++;
    long kc = HPOS[ph], ks = HPOS[pp], kf = HPOS[i];
    long kp, kt;
    switch (pol) { case 'A': kp = kc; kt = kf; break; case 'B': kp = kc; kt = kc; break;
      case 'C': kp = ks; kt = kf; break; case 'D': kp = ks; kt = ks; break;
      case 'F': kp = kt = (kf - (long)N > 0 ? kf - (long)N : 0); break;   // fixed lag of N history events
      default: kp = kf; kt = kf; }
    int m = 0;
    if (x->kind == 0) {
      int hit = 1;
      if (btb) { uint32_t bi = (x->pc >> 2) & ((1u << btb) - 1); hit = bv[bi] && bt[bi] == (x->pc >> (2 + btb)); }
      int pr = 0;
      if (Q && specpol) {
        // as-implemented spec register: BTB-hit branches shift once per held prediction-stage cycle
        long reps = (timing == 'b') ? 1 : (x->if2cyc > 0 ? x->if2cyc : 1);
        for (long q = 0; q < reps; q++) {
          SPECV[i] = specreg; kp = -(i + 1);
          pr = hit ? pred_predict(p, x->pc, kp) : 0;
          if (hit) specreg = (specreg << 1) | (uint64_t)pr;
        }
        if (pol == 'D') kt = kp;
      } else pr = hit ? pred_predict(p, x->pc, kp) : 0;
      m = pr != x->taken;
      if (i >= roi_a && i < roi_b) {
        nb++; mis += m;
        long u = ncond_before - condpos[ph];
        unres_sum += u; unres_pos += (u > 0); hdiff += (kp != kf);
      }
      ncond_before++;
    } else if (jh && x->kind == 1 && Q && pol == 'D') {
      SPECV[i] = specreg; kt = -(i + 1);   // RTL trains JAL at its carried spec checkpoint
    }
    rk[i] = kt;
    double lat = (timing == 't' || timing == 'r') ? (double)(x->rcyc - x->pcyc) : L;
    double r = cyc + lat; if (r < rprev) r = rprev; rprev = r;
    rc[i] = (long)r;
    if (timing != 'r' && (m || (jf && x->kind >= 1))) { drain = 1; drain_r = r; }
  }
  if (roi_b >= NE) t_roi1 = t;
  printf("%c,%g,%g,%g,%g,%g,%d,%d,%s,%c,%.0f,%ld,%ld,%ld,%.6f,%.6f,%.6f,%.0f\n", timing, L, N, W, ss, df, jf, jh, ps, pol, p->bits,
         nb, mis, roi_n1 - roi_n0, nb ? (double)unres_sum / nb : 0, nb ? (double)unres_pos / nb : 0,
         nb ? (double)hdiff / nb : 0, t_roi1 - t_roi0);
  (void)trace;
  free(rk); free(rc); free(cc); free(condpos); pred_free(p);
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: see header\n"); return 1; }
  if (!strcmp(argv[1], "rtl")) {
    if (argc < 7) return 1;
    int stage = atoi(argv[6]);
    load_trace(argv[2], atol(argv[3]), stage == 6 ? 1 : 2);
    return rtl_mode(atoi(argv[4]), atoi(argv[5]));
  }
  if (!strcmp(argv[1], "limit")) {
    load_trace(argv[2], atol(argv[3]), argc > 4 ? atoi(argv[4]) : 2);
    char line[512];
    while (fgets(line, sizeof line, stdin)) { if (line[0] == '#' || line[0] == '\n') continue; limit_run(line, argv[2]); fflush(stdout); }
    return 0;
  }
  return 1;
}
