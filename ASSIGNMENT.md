# Final Group Homework: Biomedical Controller Comparison

## Task

Work in a group of **three**. On one assigned biomedical teaching plant, implement
and compare:

1. A classical controller: complete the supplied PI baseline and explain its design and anti-windup.
2. Simple reinforcement learning: **tabular Q-learning**, trained from transitions.
3. Simple adaptive control: an online gain estimator and certainty-equivalent
   controller, or another equally transparent adaptive method approved by the lecturer.

Use the same plant, input/rate limits, observation information, reward, reference,
and official test cases for all three. The aim is an honest engineering comparison,
not to force RL or adaptive control to win.

The lecturer assigns one of drug, thermal, ventilation, or fes. Use that plant
throughout the required comparison. Running a second plant with the same interface
is a useful optional transfer study, not an extra mandatory implementation.

This is a scaffolded project, suggested over 3-4 weeks with one 60-90 minute
guided kickoff lab. The actual deadline is announced separately.
Read GUIDED_LAB.md and SUGGESTED_SETTINGS.md first.
Complete four focused equation TODOs: C1 (PI feedback), Q1 (Q update),
A1 (scalar RLS), A2 (adaptive control effort). Initialization, state bins, reset,
exploration, Q freeze, estimator history, dropout backup, and anti-windup are supplied.
You may retain all starting settings. Hyperparameter search, a new safety filter,
and formal stability or safety proofs are not required.

Difficulty differs: drug is introductory; thermal adds nonlinear loss; FES adds
hidden fatigue; ventilation adds repeated references and passive decay.
Grades concern correctness and evidence within the assigned plant, not a common
RMSE threshold across all plants or outperforming PI.

## A. Explain the control problem

Show the application context, states, measured output, actuator input, reference,
disturbance, operating band, and hidden information. Explain the nominal equation,
input direction, expected time response, and why the model is only a surrogate.
Include a block diagram and at least one prediction checked against simulation.

Do not label the invented operating band as a patient safety threshold.

## B. Implement the controllers

Edit **student_controllers.py only**. The notebook may be used for selectors,
analysis, and plotting. Do not edit plant dynamics, reference schedules, scenarios,
reward, metrics, limiter, evaluation seeds, or protected-source checks.

### Classical

Complete C1 and explain the suggested gains, feedforward, limits, and anti-windup.
Optional tuning uses development seeds 9000-9999, not final test results.
PID or a different classical design is optional, not a minimum requirement.

### Q-learning

Complete Q1. Explain the supplied state aggregation, action bins, Q initialization, alpha, gamma,
epsilon schedule, and episode budget. Train at least 300 episodes for each of
training seeds **11, 22, 33**, or justify a larger recorded budget.
Include the update equation and one numerical update. Keeping the suggested
settings is acceptable; improving the defaults is not a grading prerequisite.

The measurement may not include the full Markov state. In particular FES fatigue
is hidden and discretized observation histories are approximate states. Discuss
this limitation instead of claiming an exact finite MDP.

Evaluation must use greedy action selection, epsilon=0, and a frozen Q table.
Do not learn Q from official evaluation rewards. Resetting an episode must not
erase trained Q. Correctly distinguish termination from time-limit truncation.

### Adaptive

Complete A1 and A2. Explain the estimated parameter, regression data, excitation requirement,
initial estimate, forgetting factor, bounds, and update-rate limit.
Use applied input, not a request rejected by the common limiter.
Start each evaluation episode with the same declared prior. Estimation can remain
online, but no true gain, fatigue value, or scenario flag may be read.

If using the simple scalar gain regression, explain errors from sensor noise,
unmodeled disturbance, nonlinear dynamics, and finite-difference discretization.
Bounded estimates and satisfactory tracking are not stability or safety proofs.

## C. Fixed evaluation protocol

1. Finish tuning on development seeds, then freeze controller design and settings.
2. Run all five scenarios in PLANTS.md for each controller.
3. Use evaluation seeds **10000, 10001, 10002, 10003, 10004**.
4. For Q-learning, repeat these cases for each of the three independent training seeds.
5. Run classical and adaptive once per evaluation seed, not three duplicate copies.
6. Reset integral/history/estimator state between episodes. Only Q persists from training.
7. Keep full horizons and report failed or incomplete episodes explicitly.

After completing the four TODOs, run the entire protocol with one command:

    python3 run_project.py --plant drug --suite --output results/final

Use your assigned plant ID. The command runs three Q training seeds without
duplicating baselines, and exports metrics.csv, summary.csv, comparison.md,
per-training-seed.csv, learning curves, and Q-seed plots.
Check complete_final_protocol=true in run-metadata.json.
Demo/development/short smoke runs are labeled incomplete and are not final submissions.

For one assigned plant, this gives 25 classical + 25 adaptive + 75 Q-learning
evaluation episodes. Paired controllers share noise and process draws; Q results
have variation from both training and environment seeds. Do not treat repeated
environment seeds as independent statistical samples. Mean and descriptive SD
are enough; no formal significance claim is required.

Training random seeds are below 9000; development seeds are 9000-9999;
official final tests use 10000-10004.
Reserve separate development seeds if doing a hyperparameter search. Do not inspect
official results repeatedly to select a preferred setting or best training seed.

## D. Required metrics

Compute metrics from the evaluator's **true successor output**, not noisy measurement.
The reference active during each transition is used for its successor error.
Let e=y_next-reference, L and H be the operating bounds, and
v=max(L-y_next,0,y_next-H).

| Metric | Definition | Meaning |
| --- | --- | --- |
| RMSE | sqrt(mean(e^2)) | Typical tracking error |
| IAE | dt*sum(abs(e)) | Accumulated tracking error |
| Time in target band | mean(abs(e)<=0.05) | Tracking within a specified tolerance |
| Safety violation fraction | mean(v>0) | Fraction of successor samples outside operating band |
| Integrated safety excess | dt*sum(v) | Duration/severity of excursions |
| Maximum safety excess | max(v) | Worst excursion |
| Input energy | dt*sum(u^2) | Normalized input burden, not biological energy |
| Input total variation | sum(abs(u_k-u_previous)) | Command smoothness |
| Limiter fraction | fraction clipped by range or rate limit | How often requests exceed actuator limits |
| Completion/failure | completed horizon and exception/failure reason | Prevent misleading short-run success |

The provided code also reports final error and a sustained-entry measure after
the step at 80 for non-ventilation cases. It requires 10 successive in-tolerance
samples during steps 80-159; None means not observed. Disturbances inside this
window affect the measure, so do not interpret it as an isolated step-response constant.
For ventilation, use phase/cycle-specific analysis rather than a global settling
time. If reporting overshoot, define the reference segment and denominator.

Safety interpretation comes before a scalar winner. Compare violation frequency
and severity, then tracking and input tradeoffs. Zero observed violations in these
tests is not proof of safety. If all controllers have zero violations, say so and
still discuss operating margins, limiter behavior, and the held-out dropout response.

## E. Expected output

For each controller, provide:

- Nominal, disturbance, gain-shift, noisy, and dropout output/input plots for one
  **predeclared representative seed** (10000, not a selected best result).
- A metrics table across the five test seeds; Q-learning also across all three training seeds.
- Training-return curves and an explanation of greedy frozen-Q testing.
- An adaptive-estimate plot and explanation of one update.
- At least one failure/limitation case, even if no operating-band violation occurs.
- A short conclusion: which method fits which objective, with explicit assumptions.

The minimum is three actual controllers executing the common protocol with
reproducible outputs. An honest poor result plus diagnosis is preferable to a
fabricated winner. Do not hide divergent or incomplete runs.
Neither outperforming PI nor zero violations is required for a good grade.
Correct equations and actual learning are still required; an unimplemented
method or a policy that never learns is not an acceptable substitute.

## Submission

Submit one group ZIP through eLOK UGM containing student_controllers.py, a runnable
analysis notebook or experiment commands, requirements/version information,
metrics CSV, figures, a concise report (recommended 4-6 pages), and a 5-8 minute
demonstration video link. Include members, student numbers, and contributions.
All members must be able to explain all three controllers.

The report/video requirement intentionally adapts the earlier PSKM format:
the comparison now needs numerical evidence and safety interpretation, not only
four implementation files and videos. Deadline and course-grade contribution
will be announced separately by the lecturer.

## Proposed rubric, 100 points

| Area | Points |
| --- | ---: |
| Correct and explained implementation of all three methods | 25 |
| Fair comparison, training/testing separation, repeated seeds | 25 |
| Safety metrics, fault response, limitations | 20 |
| Evidence-based interpretation and application context | 15 |
| Reproducibility and compliance with protected simulator | 10 |
| Group demonstration and contribution clarity | 5 |

This is a proposed assessment rubric, not a change to the published course grading.

## Integrity and allowed information

The supplied source is visible for learning. Do not exploit visibility to read
true state or hard-code the fault schedule. No method may branch on a known
scenario ID, injected parameter, exact fault time, or evaluation seed.
Use nominal public equations, noisy observation history, reference, previous applied
action, and ordinary controller memory only. Scenario-specific retuning is not a
fair single-controller comparison. Any optional safety mechanism must be disclosed;
if comparing its benefits, apply the same wrapper to all methods in an additional
comparison rather than silently favoring one controller.
