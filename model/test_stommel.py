"""Validation: the code reproduces the textbook behaviour of the Stommel model."""
import numpy as np

import stommel as m


def settle(eta2, T0, S0, t=200.0):
    _, T, S, _ = m.integrate(T0, S0, lambda _t: eta2, t, dt=0.01, record_every=1000)
    return T[-1] - S[-1]


def test_unforced_strong_state():
    q = settle(0.0, 1.0, 0.0)
    assert abs(q - m.strong_q0()) < 1e-6


def test_time_integration_lands_on_analytic_curve():
    eta_tip, q_tip, eta_rec, q_rec = m.folds()
    # strong branch, below the tip
    for eta2 in np.linspace(0.05, eta_tip * 0.97, 8):
        q = settle(eta2, 2.0, 0.0)
        assert q > 0
        assert abs(m.eta2_of_q(q) - eta2) < 1e-6
    # weak (reversed) branch, above the recovery fold: start near the analytic state
    from scipy.optimize import brentq
    for eta2 in np.linspace(eta_rec * 1.03, eta_tip * 1.5, 8):
        qw = brentq(lambda q: m.eta2_of_q(q) - eta2, -5, -1e-9)
        T0, S0 = m.steady_state_TS(qw)
        q = settle(eta2, T0 * 1.001, S0 * 0.999)
        assert q < 0
        assert abs(m.eta2_of_q(q) - eta2) < 1e-6


def test_bistability_between_the_folds():
    eta_tip, _, eta_rec, _ = m.folds()
    assert eta_rec < eta_tip  # hysteresis window exists
    from scipy.optimize import brentq
    mid = 0.5 * (eta_tip + eta_rec)
    assert settle(mid, 2.0, 0.0) > 0      # starting strong stays strong
    qw = brentq(lambda q: m.eta2_of_q(q) - mid, -5, -1e-9)
    T0, S0 = m.steady_state_TS(qw)
    assert settle(mid, T0, S0 * 1.001) < 0  # starting collapsed stays collapsed


def test_recovery_fold_is_eta1_times_eta3():
    # with Stommel's |q| flow law the weak branch ends at q -> 0-, where eta2 = eta1*eta3
    _, _, eta_rec, _ = m.folds()
    assert abs(eta_rec - m.ETA1 * m.ETA3) < 1e-5


def test_no_strong_state_beyond_tip():
    eta_tip, *_ = m.folds()
    assert settle(eta_tip * 1.02, 2.0, 0.0, t=400.0) < 0


def test_middle_branch_unstable_and_slowing_down():
    eta_tip, q_tip, *_ = m.folds()
    # a point on the middle branch (0 < q < q_tip) is unstable
    T, S = m.steady_state_TS(q_tip * 0.5)
    assert max(np.linalg.eigvals(m.jacobian(T, S)).real) > 0
    # recovery time grows as the strong state approaches the tip
    q0 = m.strong_q0()
    far = m.recovery_time(q0 * 0.98)
    near = m.recovery_time(q_tip * 1.02)
    assert near > 3 * far
