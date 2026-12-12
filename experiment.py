"""Common training and evaluation protocol, shared by all controller families."""
import numpy as np
from environment import BiomedicalEnv
from metrics import score, settling_time

TRAIN_SCENARIOS = ("nominal", "disturbance", "gain_shift", "noisy")
EVALUATION_SCENARIOS = TRAIN_SCENARIOS+("sensor_dropout",)


def rollout(controller, plant, scenario, seed, training=False):
    env = BiomedicalEnv(plant, scenario)
    obs, _ = env.reset(seed=int(seed))
    failure = None
    diagnostics = []
    try:
        controller.reset()
        while True:
            action = controller.act(dict(obs), training=training)
            nxt, reward, terminated, truncated, _ = env.step(action)
            diagnostics.append(dict(sensor_y=obs["y"],
                gain_estimate=getattr(controller,"gain_estimate",None)))
            controller.learn(dict(obs), float(np.asarray(action).reshape(-1)[0]), reward, dict(nxt),
                             terminated, truncated)
            obs = nxt
            if terminated or truncated:
                break
    except NotImplementedError:
        raise
    except Exception as exc:
        failure = f"{type(exc).__name__}: {exc}"
    rows = env.evaluation_records()
    for row, diagnostic in zip(rows, diagnostics):
        row.update(diagnostic)
    result = score(env.spec, rows, failed=failure is not None)
    result["settling_after_step_80"] = (settling_time(env.spec, rows, 80, 160)
        if plant != "ventilation" else None)
    result["failure_reason"] = failure
    return result, rows


def train(controller, plant, episodes=300, seed=11):
    """Training never uses official evaluation seeds 10000+."""
    rng = np.random.default_rng(seed)
    returns = []
    for episode in range(episodes):
        scenario = TRAIN_SCENARIOS[episode % len(TRAIN_SCENARIOS)]
        metrics, rows = rollout(controller, plant, scenario,
                                int(rng.integers(0, 9000)), training=True)
        if metrics["failed"]:
            raise RuntimeError(f"Training episode failed: {metrics['failure_reason']}")
        returns.append(float(sum(r["reward"] for r in rows)))
        controller.end_episode()
    return returns


def aggregate(records):
    """Descriptive summaries, not confidence intervals or independent-sample claims."""
    numeric = ("RMSE", "IAE", "time_in_band_fraction", "safety_violation_fraction",
               "safety_excess_integral", "max_safety_excess", "control_energy",
               "total_variation", "limiter_fraction")
    output = []
    for key in sorted({(r["plant"],r["controller"],r["scenario"]) for r in records}):
        selected = [r for r in records if (r["plant"],r["controller"],r["scenario"])==key]
        item = dict(zip(("plant","controller","scenario"), key))
        item.update(n_runs=len(selected), failed_runs=sum(r["failed"] for r in selected),
                    completion_mean=float(np.mean([r["completion_fraction"] for r in selected])))
        for name in numeric:
            vals = [r[name] for r in selected if r[name] is not None and not r["failed"]]
            item[name+"_mean_completed"] = float(np.mean(vals)) if vals else None
            item[name+"_std_completed"] = float(np.std(vals)) if vals else None
        output.append(item)
    return output
