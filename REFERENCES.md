# Biomedical plant inspirations and model provenance

## Scope and attribution

These are newly constructed, normalized teaching plants for controller comparison.
The papers below motivate mechanisms and model structures; they are not sources
for our numerical coefficients, initial conditions, references, disturbances,
limits, or success thresholds. None of the four project ODEs has been fitted to
patient data or validated as a biomedical device or patient model.

All four use a simulation step of `dt = 0.1` in normalized time, not seconds.
State and input values have no assigned clinical units. The step size is a project
choice, not a published physiological sampling requirement. An ODE and its
numerical implementation are different objects: document the integrator and test
step-size sensitivity separately.

Suggested attribution in reports: "A normalized teaching surrogate inspired by
[mechanism/source], with instructor-selected dynamics and parameters; not a
reproduction or clinical validation of the published model."

Links and equation locations checked on 2026-11-15. Summaries below are paraphrases.

## 1. One-compartment drug PK inspiration

Project ODE:

```text
dy/dt = -0.22*y + 0.70*u
```

**Primary source, accessible full text:** Gabrielsson, J., Andersson, K., Tobin,
G., Ingvast-Larsson, C., and Jirstrand, M. (2014). *Maxsim2 - Real-time interactive
simulations for computer-assisted teaching of pharmacokinetics and
pharmacodynamics*. Computer Methods and Programs in Biomedicine 113, 815-829.
[University-hosted article PDF](https://pub.epsilon.slu.se/12097/11/gabrielsson_j_et_al_150429.pdf).
DOI: `10.1016/j.cmpb.2013.12.006`.

Section 2.2, Equation (3), printed page 817 (PDF page 3), gives the balance
`V*dC/dt = In(t) - Cl*C(t)`. For fixed distribution volume and clearance, infusion
input competes with concentration-proportional removal. This motivates the
project's first-order input/removal structure. The paper presents original
simulation software and its models, rather than validating our surrogate.

**Boundary of the analogy:** `y` is a concentration-like normalized state and `u`
is an infusion-like normalized input. The values `0.22` and `0.70` are invented;
do not identify them as a specific drug's clearance, distribution volume, or dose
conversion. This is PK-inspired, not a pharmacodynamic effect model. There is no
effect site, dose-response relation, inter-patient variability model, or clinical
therapeutic window. A concentration reference is not a treatment recommendation.

## 2. Lumped tissue thermal inspiration with invented cubic loss

Project ODE:

```text
dy/dt = -0.12*(y - 0.20) - 0.04*(y - 0.20)^3 + 0.50*u
```

**Primary historical source, accessible bibliographic record:** Pennes, H. H.
(1948). *Analysis of tissue and arterial blood temperatures in the resting human
forearm*. Journal of Applied Physiology 1(2), 93-122.
[PubMed record](https://pubmed.ncbi.nlm.nih.gov/18887578/).
DOI: `10.1152/jappl.1948.1.2.93`.
This is the original experimental/modeling paper. The linked record has no
abstract; publisher full text was not accessible during this check. It establishes
historical provenance, not evidence for the project equation.

**Primary modeling source, accessible author-hosted full text:** Zhu, L.,
Schappeler, T., Cordero-Tumangday, C., and Rosengart, A. J. *Thermal interactions
between blood and tissue: development of a theoretical approach in predicting
body temperature during blood cooling/rewarming*, Chapter 9.
[UMBC author-hosted chapter PDF](https://bioheat.umbc.edu/wp-content/uploads/sites/363/2015/07/Paper2007.pdf).
Sections 2.1-2.2, Equations (1) and (7), PDF pages 5 and 7, couple a tissue
temperature field to a lumped blood energy balance with external heating/cooling
and blood-tissue exchange. This supports energy storage, heat input, and heat
exchange as modeling ingredients. Its lumped subsystem is blood, not a derivation
of our scalar tissue state.

**Boundary of the analogy:** `y` is temperature-like, not degrees Celsius, and
`0.20` is an invented normalized baseline. The project collapses spatial thermal
behavior to one state. The cubic term is a deliberately added restoring
nonlinearity; neither reference establishes this cubic law or its coefficient.
Do not call the ODE "the Pennes equation" or claim it is a derived reduction of
that PDE. In particular, cubic loss is not the Stefan-Boltzmann radiation law.
No thermal injury, treatment-temperature, or exposure-duration claims follow.

## 3. Single-compartment respiratory RC inspiration

Project ODE:

```text
dy/dt = -0.80*y + 1.80*u
```

**Primary bench/modeling source, accessible full text:** Martin, A. R., et al.
(2012). *Bench and mathematical modeling of the effects of breathing a
helium/oxygen mixture on expiratory time constants in the presence of
heterogeneous airway obstructions*. BioMedical Engineering OnLine 11, 27.
[Open-access article](https://pmc.ncbi.nlm.nih.gov/articles/PMC3497861/).
DOI: `10.1186/1475-925X-11-27`.

Under "Calculation of time constants," Equations (2)-(4) describe the ideal
single-compartment relation `DeltaP = V/C + R*Q`, with `Q = dV/dt` and time
constant `R*C`. Rearrangement gives
`dV/dt = -V/(R*C) + DeltaP/R`, motivating a first-order driven storage element.
The paper's own experiments and detailed model use two compartments and
nonlinear resistance; those results do not validate our one-state model.

**Boundary of the analogy:** Define the state/input interpretation explicitly.
The rearrangement above naturally describes a volume-like state driven by a
pressure-like input. Alternatively, with constant compliance and alveolar elastic
pressure `p = V/C`, it gives `dp/dt = (DeltaP - p)/(R*C)`; normalization can rescale
the input gain. Flow is an algebraic pressure-difference/resistance quantity in
this ideal RC construction, not automatically the same state as volume or
pressure. Do not interchange those labels without specifying the mapping.

The coefficients `0.80` and `1.80` are invented, not identified airway resistance
or compliance. The periodic reference is a control exercise, not a prescribed
breathing waveform. The surrogate omits gas exchange, patient effort, recruitment,
heterogeneous mechanics, and clinical ventilator settings or safety limits.

## 4. FES-inspired activation/output with fatigue and recovery

Project ODEs:

```text
dy/dt = -y + 3*f*u^2
df/dt = 0.03*(1 - f) - 0.08*f*u^2
```

**Primary FES model/experiment source, accessible full text:** Doll, B. D.,
Kirsch, N. A., Bao, X., Dicianno, B. E., and Sharma, N. (2018; online 2017).
*Dynamic optimization of stimulation frequency to reduce isometric muscle fatigue
using a modified Hill-Huxley model*. Muscle & Nerve 57(4), 634-641.
[Author manuscript in PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5817016/).
DOI: `10.1002/mus.25777`.
Section 2.1, Equations (1)-(2), separates stimulation-driven force dynamics from
fatigue/recovery parameter dynamics. The study compares optimized and constant
frequency stimulation experimentally. This motivates coupling output generation
to a changing capacity, not our particular two-state equations.

**Primary alternative model/data source, accessible full text:** Cai, Z., Bai,
E.-W., and Shields, R. K. (2010). *Fatigue and non-fatigue mathematical muscle
models during functional electrical stimulation of paralyzed muscle*. Biomedical
Signal Processing and Control 5(2), 87-93.
[Author manuscript in PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3647619/).
DOI: `10.1016/j.bspc.2009.12.001`.
This study develops and tests a Wiener-Hammerstein model using electrically
stimulated soleus-muscle force data from participants with spinal cord injury.
It illustrates a different identified nonlinear model, not a validation of a
universal FES input/output law.

**Boundary of the analogy:** `y` is a normalized activation/output proxy; `f`
is an available-capacity fraction, not measured fatigue or a named physiological
state. The invented recovery term moves `f` toward one at rest; the invented
input-dependent term depletes it. The quadratic recruitment and depletion law,
all coefficients, and the two-state reduction are project choices. This is not
the Ding/Hill-Huxley or Cai model. Do not label `u` as current, pulse width, or
frequency in real units, or use these simulations to select stimulation settings.

## Assignment-format provenance, separate from biomedical evidence

The local teaching source inspected was *Final Group Project PSKM 2024.pdf*,
24 pages, in:

```text
OneDrive-UGM365/UGM/Teaching/Old Semester/2025-2026 Semester Gasal/
S1 - TE - Perancangan Sistem Kendali Modern/Slides/
```

It presents five non-biomedical plants, controller challenges, and code/video
submissions (especially pages 19-24). It can be credited as inspiration for a
multi-plant, simulation-based group-project format. It does not supply any of
the four biomedical plants, their coefficients, or biomedical validation.
Its full-state/reduced-order compensator, integral tracking, and LQR requirements
must not be assumed to apply to this assignment unless the new brief says so.
No source PDF or original project code was copied into this directory.

## Claims the references do not establish

- A controller that performs well here is not thereby safe or effective for a patient.
- Simulated input/state limits and tracking thresholds are not clinical acceptance criteria.
- A published model's experimental support does not transfer to a structurally different normalized surrogate.
- Fault robustness within the chosen simulator is not regulatory compliance, device verification, or clinical validation.
