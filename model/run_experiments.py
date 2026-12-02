"""Phase 1 experiments. Writes build/model/*.npz, results.json and diagnostic plots."""
import json
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, os.path.dirname(__file__))
import stommel as m  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "model")
os.makedirs(OUT, exist_ok=True)
SEED = 1961
N_RUNS = 5000

res = {}

# ---------------------------------------------------------------- validation
eta_tip, q_tip, eta_rec, q_rec = m.folds()
q_curve, e_curve = m.steady_curve(qmin=-1.5)
# "my code": settle the ODE from the strong side and from the weak side at many dial values
dials = np.linspace(0.0, 1.6, 33)
strong_pts, weak_pts = [], []
for e in dials:
    _, T, S, _ = m.integrate(2.0, 0.0, lambda t, e=e: e, 300.0, dt=0.02, record_every=10**9)
    q = T[-1] - S[-1]
    if q > 0:
        strong_pts.append((e, q))
    if e > eta_rec:
        qw = brentq(lambda x: m.eta2_of_q(x) - e, -5, -1e-9)
        T0, S0 = m.steady_state_TS(qw)
        _, T, S, _ = m.integrate(T0, S0 * 1.001, lambda t, e=e: e, 300.0, dt=0.02, record_every=10**9)
        weak_pts.append((e, T[-1] - S[-1]))
strong_pts, weak_pts = np.array(strong_pts), np.array(weak_pts)
max_err = max(abs(m.eta2_of_q(q) - e) for e, q in np.vstack([strong_pts, weak_pts]))
np.savez(os.path.join(OUT, "validation.npz"), q_curve=q_curve, e_curve=e_curve,
         strong=strong_pts, weak=weak_pts)
q_weak_at_tip = brentq(lambda x: m.eta2_of_q(x) - eta_tip, -5, -1e-9)
res["validation"] = dict(max_abs_error=float(max_err), n_points=int(len(strong_pts) + len(weak_pts)),
                         eta_tip=float(eta_tip), q_tip=float(q_tip), sv_tip=float(m.to_sv(q_tip)),
                         eta_recover=float(eta_rec), q_weak_at_tip=float(q_weak_at_tip),
                         sv_weak_at_tip=float(m.to_sv(q_weak_at_tip)))

# ---------------------------------------------------------------- experiment 1: ramp up, then down
rate = 0.0005           # dial units per model time unit (slow, near quasi-static)
e_max = 1.45
t_up = e_max / rate
def ramp(t):
    return rate * t if t <= t_up else max(0.0, e_max - rate * (t - t_up))
T0, S0 = m.steady_state_TS(m.strong_q0())
ts, T, S, E = m.integrate(T0, S0, ramp, 2 * t_up, dt=0.05, record_every=20)
q = T - S
up = ts <= t_up
i_col = np.argmax((q < 0) & up)
i_rec = np.argmax((q > 0) & (~up) & (np.arange(len(q)) > i_col))
np.savez(os.path.join(OUT, "exp1.npz"), t=ts, q=q, sv=m.to_sv(q), dial=E, t_up=t_up)
res["exp1"] = dict(rate=rate, dial_at_collapse=float(E[i_col]), dial_at_recovery=float(E[i_rec]),
                   sv_before=float(m.to_sv(q_tip)), sv_after=float(m.to_sv(q_weak_at_tip)))

# flow at dial fractions (for narration)
fr = {}
for f in [0.0, 0.25, 0.5, 0.75, 0.9]:
    qq = brentq(lambda x: m.eta2_of_q(x) - f * eta_tip, q_tip, m.strong_q0() + 1e-9)
    fr[f"{f:.2f}"] = round(float(m.to_sv(qq)), 1)
res["exp1"]["sv_at_dial_fraction"] = fr

# ---------------------------------------------------------------- critical slowing down
def q_at(f):
    return brentq(lambda x: m.eta2_of_q(x) - f * eta_tip, q_tip, m.strong_q0() + 1e-9)
far, near = m.recovery_time(q_at(0.10)), m.recovery_time(q_at(0.99))
# nudge test by direct integration (5% kick in S) for the visual
nudges = {}
for name, f in [("far", 0.10), ("near", 0.99)]:
    qq = q_at(f); T0, S0 = m.steady_state_TS(qq)
    tt, TT, SS, _ = m.integrate(T0, S0 * 1.05, lambda t, e=f * eta_tip: e, 40.0, dt=0.01, record_every=5)
    nudges[name] = (tt, (TT - SS) - qq)
np.savez(os.path.join(OUT, "nudge.npz"), t_far=nudges["far"][0], d_far=nudges["far"][1],
         t_near=nudges["near"][0], d_near=nudges["near"][1])
res["slowing"] = dict(recovery_far=float(far), recovery_near=float(near), ratio=float(near / far),
                      far_dial_fraction=0.10, near_dial_fraction=0.99)

# ---------------------------------------------------------------- experiment 2: ensemble
rng = np.random.default_rng(SEED)
cool = rng.uniform(0.8, 1.2, N_RUNS)        # how hard the air cools the north
sens = rng.uniform(0.8, 1.2, N_RUNS)        # how much cooling makes the water heavier
eta1 = m.ETA1 * cool * sens
eta3 = rng.uniform(0.2, 0.45, N_RUNS)       # how fast salt differences even out (vs heat)
q0 = m.strong_q0(eta1)
T0 = eta1 / (1 + q0); S0 = np.zeros(N_RUNS)
rate2 = 0.001
t_end = 3.2 / rate2
dt = 0.05
T, S = T0.copy(), S0.copy()
tip = np.full(N_RUNS, np.nan)
n = int(t_end / dt)
store_every = 100
traces = []
sample = np.arange(0, N_RUNS, 25)  # 200 runs kept for the visual cloud
for i in range(n):
    t = i * dt
    e, eh, e1 = rate2 * t, rate2 * (t + dt / 2), rate2 * (t + dt)
    k1 = m.rhs(T, S, e, eta1, eta3)
    k2 = m.rhs(T + dt / 2 * k1[0], S + dt / 2 * k1[1], eh, eta1, eta3)
    k3 = m.rhs(T + dt / 2 * k2[0], S + dt / 2 * k2[1], eh, eta1, eta3)
    k4 = m.rhs(T + dt * k3[0], S + dt * k3[1], e1, eta1, eta3)
    T = T + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
    S = S + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    qn = T - S
    newly = np.isnan(tip) & (qn < 0)
    tip[newly] = e1
    if i % store_every == 0:
        traces.append(qn[sample] / q0[sample])
    if not np.isnan(tip).any() and e1 > 3.2:
        break
traces = np.array(traces)
# analytic tipping per run for comparison
tip_analytic = np.array([m.folds(a, b)[0] for a, b in zip(eta1, eta3)])
np.savez(os.path.join(OUT, "ensemble.npz"), tip=tip, tip_analytic=tip_analytic, eta1=eta1, eta3=eta3,
         traces=traces, trace_dial=np.arange(len(traces)) * store_every * dt * rate2, sample=sample)
p = np.nanpercentile(tip, [0, 5, 25, 50, 75, 95, 100])
res["ensemble"] = dict(n_runs=N_RUNS, seed=SEED, n_tipped=int(np.isfinite(tip).sum()),
                       percentiles={k: float(v) for k, v in zip(["min", "p5", "p25", "p50", "p75", "p95", "max"], p)},
                       ratio_p95_p5=float(p[5] / p[1]),
                       max_ramp_lag=float(np.nanmax(tip - tip_analytic)),
                       median_ramp_lag=float(np.nanmedian(tip - tip_analytic)),
                       baseline_tip=float(eta_tip),
                       ranges=dict(cool=[0.8, 1.2], sens=[0.8, 1.2], eta3=[0.2, 0.45]))

with open(os.path.join(OUT, "results.json"), "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
