"""Stommel (1961) two-box thermohaline model, nondimensional form.

Equations (Stommel 1961; nondimensional form as in Dijkstra, "Nonlinear Physical
Oceanography", 2nd ed., 2005, section 6.2, and Thual & McWilliams 1992):

    dT/dt = eta1 - T * (1 + |T - S|)
    dS/dt = eta2 - S * (eta3 + |T - S|)
    q     = T - S          (overturning flow, positive = sinking in the north)

T, S : equator-minus-pole temperature and salinity differences (scaled)
eta1 : strength of the thermal forcing (how hard the air cools the north)
eta2 : freshwater forcing  -> "the dial"
eta3 : ratio of salinity to temperature restoring time scales

Time is scaled by the temperature restoring time. No calendar is implied.
"""
from __future__ import annotations

import numpy as np

ETA1 = 3.0   # textbook values (Dijkstra 2005)
ETA3 = 0.3
SV_TODAY = 17.0  # RAPID mean, Johns et al. 2023; used only to label the strong state


def rhs(T, S, eta2, eta1=ETA1, eta3=ETA3):
    q = T - S
    aq = np.abs(q)
    return eta1 - T * (1.0 + aq), eta2 - S * (eta3 + aq)


def eta2_of_q(q, eta1=ETA1, eta3=ETA3):
    """Analytic steady states: for a given flow q, the freshwater forcing that holds it."""
    aq = np.abs(q)
    T = eta1 / (1.0 + aq)
    return (T - q) * (eta3 + aq)


def steady_curve(eta1=ETA1, eta3=ETA3, n=4001, qmin=-2.0, qmax=None):
    if qmax is None:
        qmax = strong_q0(eta1)
    q = np.linspace(qmin, qmax, n)
    return q, eta2_of_q(q, eta1, eta3)


def strong_q0(eta1=ETA1):
    """Flow with no freshwater forcing: q = eta1/(1+q)."""
    return 0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * eta1))


def folds(eta1=ETA1, eta3=ETA3):
    """Return (eta2_tip, q_tip, eta2_recover, q_recover).

    tip     : maximum eta2 on the q>0 branch (strong state disappears)
    recover : minimum eta2 on the q<0 branch (weak/reversed state disappears)
    Solved on a fine grid then refined with a bounded scalar optimiser.
    """
    from scipy.optimize import minimize_scalar

    q0 = strong_q0(eta1)
    r1 = minimize_scalar(lambda q: -eta2_of_q(q, eta1, eta3), bounds=(1e-6, q0), method="bounded",
                         options={"xatol": 1e-12})
    r2 = minimize_scalar(lambda q: eta2_of_q(q, eta1, eta3), bounds=(-5.0, -1e-6), method="bounded",
                         options={"xatol": 1e-12})
    return -r1.fun, r1.x, r2.fun, r2.x


def jacobian(T, S, eta1=ETA1, eta3=ETA3):
    q = T - S
    sgn = np.sign(q)
    aq = abs(q)
    dTdT = -(1 + aq) - T * sgn
    dTdS = T * sgn
    dSdT = -S * sgn
    dSdS = -(eta3 + aq) + S * sgn
    return np.array([[dTdT, dTdS], [dSdT, dSdS]])


def steady_state_TS(q, eta1=ETA1, eta3=ETA3):
    aq = abs(q)
    T = eta1 / (1 + aq)
    S = T - q
    return T, S


def recovery_time(q, eta1=ETA1, eta3=ETA3):
    """e-folding time to recover from a small nudge (= -1 / largest real eigenvalue)."""
    T, S = steady_state_TS(q, eta1, eta3)
    ev = np.linalg.eigvals(jacobian(T, S, eta1, eta3))
    lam = max(ev.real)
    return -1.0 / lam if lam < 0 else np.inf


def integrate(T0, S0, eta2_fn, t_end, dt=0.01, eta1=ETA1, eta3=ETA3, record_every=10):
    """RK4. eta2_fn(t) gives the dial. Works on scalars or numpy arrays (ensembles)."""
    n = int(round(t_end / dt))
    T, S = np.array(T0, dtype=float), np.array(S0, dtype=float)
    ts, Ts, Ss, Es = [], [], [], []
    for i in range(n + 1):
        t = i * dt
        if i % record_every == 0 or i == n:  # always keep the final state
            ts.append(t); Ts.append(T.copy()); Ss.append(S.copy()); Es.append(eta2_fn(t))
        if i == n:
            break
        e = eta2_fn(t); eh = eta2_fn(t + dt / 2); e1 = eta2_fn(t + dt)
        k1 = rhs(T, S, e, eta1, eta3)
        k2 = rhs(T + dt / 2 * k1[0], S + dt / 2 * k1[1], eh, eta1, eta3)
        k3 = rhs(T + dt / 2 * k2[0], S + dt / 2 * k2[1], eh, eta1, eta3)
        k4 = rhs(T + dt * k3[0], S + dt * k3[1], e1, eta1, eta3)
        T = T + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        S = S + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    return np.array(ts), np.array(Ts), np.array(Ss), np.array(Es)


def to_sv(q, eta1=ETA1):
    """Label flow in Sverdrups by scaling the unforced strong state to today's 17 Sv."""
    return SV_TODAY * np.asarray(q) / strong_q0(eta1)
