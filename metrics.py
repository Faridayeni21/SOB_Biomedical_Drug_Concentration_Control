"""Truth-based evaluation, separate from the noisy controller observation."""
import numpy as np


def score(spec, rows, failed=False):
    if not rows:
        return dict(failed=True, completion_fraction=0., RMSE=None, IAE=None,
                    time_in_band_fraction=0., safety_violation_fraction=1.,
                    safety_excess_integral=None, max_safety_excess=None,
                    control_energy=None, total_variation=None,
                    limiter_fraction=None, final_abs_error=None)
    y = np.array([r["y"] for r in rows])
    target = np.array([r["reference"] for r in rows])
    actions = np.array([r["action"] for r in rows])
    excess = np.array([r["excess"] for r in rows])
    error = y-target
    complete = len(rows)/spec.horizon
    finite = np.isfinite(y).all()
    return dict(failed=bool(failed or not finite or complete < 1),
        completion_fraction=float(complete),
        RMSE=float(np.sqrt(np.mean(error**2))) if finite else None,
        IAE=float(spec.dt*np.abs(error).sum()) if finite else None,
        time_in_band_fraction=float(np.mean(np.abs(error)<=.05)) if finite else 0.,
        safety_violation_fraction=float(np.mean(excess>0)),
        safety_excess_integral=float(spec.dt*excess.sum()),
        max_safety_excess=float(excess.max()),
        control_energy=float(spec.dt*np.square(actions).sum()),
        total_variation=float(np.abs([r["delta_action"] for r in rows]).sum()),
        limiter_fraction=float(np.mean([r["amplitude_limited"] or r["rate_limited"] for r in rows])),
        final_abs_error=float(abs(error[-1])) if finite else None)


def settling_time(spec, rows, change_step, end_step, tolerance=.05, sustained=10):
    """First sustained entry, measured from a specified constant-reference step."""
    segment = [r for r in rows if change_step <= r["step"] < end_step]
    for j in range(len(segment)-sustained+1):
        if all(abs(r["y"]-r["reference"])<=tolerance for r in segment[j:j+sustained]):
            return float((j+1)*spec.dt)
    return None
