# Plant Catalogue and Fixed Test Cases

All state, input, and time quantities are normalized. Constants and operating bands
below are invented teaching settings, not values copied from clinical literature.
The linked sources in REFERENCES.md motivate mechanisms only. These models are
deliberately simpler than physiological or device-validation models.
Surrogate outputs can leave the range where the biomedical analogy is meaningful;
such excursions are reported as operating/model failures, not interpreted as
literal negative muscle force or clinically possible concentrations.

## Shared contract

- Sample interval 0.1; 240 transitions, ending at normalized time 24.
- Input 0 to 1; maximum applied-command change 0.08 per sample; initial command 0.
- Five Euler substeps per sample. No output clipping and no repair to the safety band.
- Initial output 0.45 plus uniform [-0.025,0.025], except FES starts near 0.20.
- Default sensor noise SD 0.005; process load uniform [-0.01,0.01].
- Independent seeded streams for initial state, sensor, and process signals.
- Identical exogenous draws for each controller on a given plant/scenario/seed.
- Controllers know nominal parameters and equations, not actual shifted gain or hidden states.
- Time-limit completion is truncated=True; nonfinite/absolute output above 10 is terminated=True.
- State-band violations do not terminate episodes. A failed/short episode cannot be
  ranked as better merely because it accumulated less error or input energy.

## 1. Drug: one-compartment concentration

    dy/dt = -0.22*y + 0.70*u + d

y is a concentration-like response and u an infusion-like input. The decay term
represents elimination, and the input increases concentration. No absorption,
distribution compartments, effect-site model, body mass, or actual dose units are
included. Negative concentration-like values caused by the mathematical load are
reported as model/operating failures, not interpreted physiologically.

Reference: 0.65 for steps 0-79, 0.95 for 80-159, 0.75 for 160-239.
Operating band [0.20,1.50]. A typical challenge is compensating for reduced sensitivity.

## 2. Thermal: lumped tissue heating

    dy/dt = -0.12*(y-0.20) - 0.04*(y-0.20)^3 + 0.50*u + d

y is temperature-like elevation with an ambient equilibrium of 0.20. Input supplies
heat; linear and cubic terms remove it. The cubic term is an invented nonlinear
loss surrogate, not an exact radiative law or a spatial Pennes bioheat solver.
The model cannot predict temperature distributions or thermal injury.

Reference: the same three steps as drug. Operating band [0.25,1.45].
The nonlinear loss makes the required holding input vary with reference level.

## 3. Ventilation: single-compartment pressure

    dy/dt = -0.80*y + 1.80*u + d

y is compartment elastic-pressure-like output and u a nonnegative pressure-support-like
command. For constant compliance, p=V/C and the ideal RC equation gives
dp/dt=(P_drive-p)/(R*C); normalization resizes the two coefficients independently.
Pressure relaxes when support is reduced. It omits patient effort, volume
limits, gas exchange, nonlinear compliance, valves, and ventilator modes.

Reference repeats every 40 samples: 1.05 for the first 16, then 0.45 for 24.
Operating band [0.15,1.60]. Passive decay limits how quickly the output can fall:
positive-only input cannot actively pull the output down. A global step-response
settling time or percentage overshoot is inappropriate for this repeated waveform.
Report tracking separately for high and low reference phases if useful.

## 4. FES: activation with fatigue

    dy/dt = -y + 3*f*u^2 + d
    df/dt = 0.03*(1-f) - 0.08*f*u^2

y is muscle-activation/force-like output, f is a hidden available-capacity factor,
and u is a normalized stimulation-intensity command. f starts at 1, recovers at
low input and decreases with sustained stimulation. The quadratic recruitment and
fatigue law are teaching surrogates, not reproductions of a particular published
FES model. There is no electrode, pulse-frequency, patient, or force calibration.

Reference: 0.50 for steps 0-79, 0.85 for 80-159, 0.60 for 160-239.
Operating band [0,1.35]. This plant has two states, nonlinear input recruitment,
and a changing effective gain even in the nominal case. f is not in the observation.

## Fixed scenarios

| ID | What changes |
| --- | --- |
| nominal | Reference trajectory, bounded random process load, small sensor noise |
| disturbance | Add +0.12 load during steps 100-159 |
| gain_shift | Multiply input gain by 0.55 from step 120 onward |
| noisy | Sensor SD becomes 0.04; otherwise nominal dynamics |
| sensor_dropout | Observation y becomes NaN for steps 100-119; true state continues |

Training uses the first four scenarios only. Dropout is excluded from Q-training
episodes but available for development diagnostics; it is not a blind or clinical
safety test. A controller may hold its last valid
measurement, use a documented backup, or raise a recorded internal alarm, but it
must still return a finite action. Explain why its backup is not universally safe.

## Reward, fixed for everyone

For successor true output y_next and the reference active during the transition:

    reward = -(error^2 + 0.02*u^2 + 0.02*delta_u^2
               + 10*safety_excess^2 + 2*unsafe_indicator)

The training reward can be computed by the environment from truth, like a
supervised simulation signal. Truth is not exposed as a controller observation.
Reward is not the grading metric and a penalty does not establish a hard constraint.
