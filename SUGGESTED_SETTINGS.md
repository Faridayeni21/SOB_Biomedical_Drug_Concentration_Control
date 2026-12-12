# Starting Settings and Four Focused TODOs

You may use every default below without a hyperparameter search. Explain the
settings and equations; tuning is optional, not an additional requirement.
The defaults are transparent starting points, not optimized settings or a
guarantee of convergence, tracking, or safety.

## Your implementation work

Complete these four methods in student_controllers.py:

| ID | Method | What you supply |
| --- | --- | --- |
| C1 | ClassicalController.feedback_effort | PI feedback effort from error and stored integral |
| Q1 | QLearningController.updated_q | One scalar temporal-difference Q update |
| A1 | AdaptiveController.rls_update | Updated scalar gain ratio and covariance |
| A2 | AdaptiveController.desired_feature | Certainty-equivalent control effort |

Initialization, episode reset, bins, exploration scheduling, greedy evaluation,
Q-freeze guards, applied-input history, dropout handling, input-map inversion,
and anti-windup bookkeeping are already implemented. Read and explain these
parts, but you do not need to redesign them.

## Classical starting settings

The supplied controller operates in the input-feature coordinate:
feature(u)=u for drug/thermal/ventilation and feature(u)=u^2 for FES.
Nominal feedforward and the inverse feature map are supplied.

| Plant | Bandwidth | kp | ki |
| --- | ---: | ---: | ---: |
| drug | 0.44 | 0.62857 | 0.13829 |
| thermal | 0.35 | 0.70000 | 0.08400 |
| ventilation | 1.60 | 0.88889 | 0.71111 |
| fes | 2.00 | 0.66667 | 0.66667 |

These follow bandwidth=max(0.35,2*nominal_decay), kp=bandwidth/nominal_gain,
ki=bandwidth*max(nominal_decay,0.05)/nominal_gain.
The stored self.integral is already an integral **effort**, including ki.
C1 therefore combines proportional effort and that stored effort, not ki times
the stored effort again. Anti-windup tracking time is 0.5 normalized time.

## Q-learning starting settings

- Seven absolute requested-action bins, uniformly spaced from 0 to 1.
- Error is divided by the operating-band width; edges [-0.4,-0.15,-0.04,0.04,0.15,0.4].
- Trend edges [-0.01,0.01], also normalized by operating-band width.
- Previous applied command maps to its nearest action bin.
- Reference uses three interior edges of five uniformly spaced band points.
- Q shape [7,3,7,4,7], including the final action dimension.
- Initial Q=0; alpha=0.12; gamma=0.97.
- Training epsilon starts at 1, multiplies by 0.985 after each training episode,
  and stops decreasing at 0.05. Evaluation ignores epsilon and is always greedy.
- Baseline budget: 300 episodes per training seed, with seeds 11,22,33.

Q1 uses old_q, reward, next_max, self.alpha, and self.gamma. The supplied caller
sets next_max=0 on true termination, but bootstraps through time-limit truncation.
Reset preserves Q. Evaluation never calls Q1 and does not consume exploration RNG.

State aggregation and hidden FES fatigue mean this is not an exact finite MDP.
Some training seeds can produce poor frozen policies even when training returns
improve. Keep and explain all seeds; do not replace an unfavorable result.
If changing bins, update the Q shape consistently. Such redesign is optional.

## Adaptive starting settings

- Estimate an effective gain ratio, initialized at 1 (gain estimate=nominal gain).
- Initial covariance 10; forgetting factor 0.995.
- Update only with consecutive valid packets and input feature at least 0.025.
- Gain bounds [0.15*nominal_gain,2*nominal_gain].
- Maximum estimate change 0.025*nominal_gain per sample.
- Control bandwidth is the same nominal bandwidth as in the classical table.
- Reset restores the same prior for every evaluation episode.

For A1, use the scalar RLS equations from Week 11 on
normalized_z = ratio*feature. Return the updated ratio and covariance before
bounds; the supplied caller handles guards.
For A2, combine nominal loss at the reference and bandwidth times tracking error,
then divide by the estimated gain. The caller inverts the known actuator feature.
Use the nonnegative nominal holding-loss term as in the supplied DemoP.

## Training, development, and final tests

- Training: simulator seeds drawn below 9000 by the supplied trainer.
- Development: seeds 9000-9999; the guided lab uses 9001 and 9002.
- Final evaluation: fixed seeds 10000-10004.

Use the development run to debug or optionally tune. Freeze settings before the
final suite. The final suite is an evaluation, not a tuning feedback loop.
