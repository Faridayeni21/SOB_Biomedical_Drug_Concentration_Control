# Guided Lab: From a Working Demo to Your Classical Baseline

Suggested duration: 60-90 minutes, in a group of three. This is a supported
project kickoff, not an additional submission. Bring the Week 10-12 notebooks.
Start with drug even if your final assigned plant differs; then switch the plant
selector to your assigned case. Use development seeds, not final evaluation seeds.

## Checkpoint 1: Wiring, 10-15 minutes

Install requirements.txt, extract the student ZIP, and run inside its folder:

    python3 run_project.py --plant drug --development

The default controller is the supplied DemoP. This produces 10 development
episodes: five scenarios times seeds 9001 and 9002. Check run-metadata.json says
development and complete_final_protocol=false.

Open drug-nominal.png, metrics.csv, and comparison.md in results/student.
Identify reference, true output, applied input, and operating band.
Which of these is available to the controller during a simulation?

**Checkpoint:** every group can run the demo and locate its outputs.

## Checkpoint 2: Predict one response, 10-15 minutes

Use the drug equation with y=0.7, applied u=0.2, and zero disturbance.
Calculate the derivative, then predict the next value with a single Euler sample
of length 0.1. Compare with the supplied simulator, which uses five substeps.
Do this in the workbook, not by editing the plant.

Calculate the nominal holding input for reference 0.8. Explain why an input
request may not equal the applied input when the rate limiter is active.

**Checkpoint:** show one prediction and explain the small integration difference.

## Checkpoint 3: Complete the classical equation, 15-20 minutes

Read SUGGESTED_SETTINGS.md and find TODO C1 in student_controllers.py.
The feedback effort is proportional effort plus stored integral effort:

    feedback = kp * error + stored_integral_effort

Use the existing attributes. Do not multiply the stored integral by ki again.
Feedforward, integration, rate/range limiting prediction, and anti-windup are
already supplied. Do not return the final actuator command from C1; the caller
adds feedforward and inverts the input feature.

Run:

    python3 run_project.py --controllers classical --development

**Checkpoint:** classical control runs without a TODO exception. Explain how it
differs from the supplied DemoP and where the integral state is reset.

## Checkpoint 4: Read a fault and a tradeoff, 10-20 minutes

Compare nominal, gain_shift, noisy, and sensor_dropout plots.
Read RMSE, input energy, total variation, safety excess, and limiter fraction.
Do not change a gain merely because the noisy curve looks less smooth:
first state which objective you intend to improve.

During dropout, the supplied controller holds the previous bounded command.
This is a wiring-level backup, not a guarantee of safety. Explain one reason.

**Checkpoint:** describe one tradeoff or limitation with a figure and a metric.

## Checkpoint 5: Plan the remaining work, 10-20 minutes

Locate Q1, A1, A2 and the corresponding Week 10/11 equations.
The provided code already handles Q state bins, epsilon, reset/freeze behavior,
RLS data history, estimate guards, and dropout gaps.
Divide the initial coding work, then have each member review the other methods.
All members must be able to explain all three controllers.

Suggested project sequence, adjusted to the actual announced deadline:

| Stage | Evidence |
| --- | --- |
| Week A | Guided lab, nominal prediction, working classical baseline |
| Week B | Q1/A1/A2 completed; development runs; explain one Q/RLS update |
| Week C | Freeze settings; one-command final suite; compare metrics and failures |
| Optional Week D | Consolidate interpretation, report, and demonstration |

Once all four TODOs work, the final evaluation is one command:

    python3 run_project.py --plant drug --suite --output results/final

Use your assigned plant ID. This runs both baselines once and Q-learning for
all three training seeds, producing the combined 125-run comparison.
No separate manual merging of the seed outputs is required.
