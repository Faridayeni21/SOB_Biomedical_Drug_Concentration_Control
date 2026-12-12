"""Instructor-owned normalized teaching plants, not validated clinical models."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class PlantSpec:
    name: str
    application: str
    decay: float
    gain: float
    ambient: float = 0.
    nonlinear_loss: float = 0.
    input_exponent: int = 1
    dt: float = .1
    horizon: int = 240
    u_min: float = 0.
    u_max: float = 1.
    rate_limit: float = .08
    safety_low: float = .2
    safety_high: float = 1.5

    def loss(self, y):
        deviation = y-self.ambient
        return self.decay*deviation+self.nonlinear_loss*deviation**3

    def feature(self, u):
        return u**self.input_exponent


SPECS = {
    "drug": PlantSpec("drug", "One-compartment drug concentration", .22, .7),
    "thermal": PlantSpec("thermal", "Lumped tissue heating", .12, .5,
                         ambient=.2, nonlinear_loss=.04,
                         safety_low=.25, safety_high=1.45),
    "ventilation": PlantSpec("ventilation", "Single-compartment respiratory pressure",
                             .8, 1.8, safety_low=.15, safety_high=1.6),
    "fes": PlantSpec("fes", "FES activation with fatigue", 1., 3.,
                     input_exponent=2, safety_low=0., safety_high=1.35),
}
SCENARIOS = ("nominal", "disturbance", "gain_shift", "noisy", "sensor_dropout")


def get_spec(name):
    if name not in SPECS:
        raise ValueError(f"Unknown plant {name!r}; choose {tuple(SPECS)}")
    return SPECS[name]


def reference(spec, step):
    if spec.name == "ventilation":
        return 1.05 if step % 40 < 16 else .45
    if spec.name == "fes":
        return (.5, .85, .6)[min(step//80, 2)]
    return (.65, .95, .75)[min(step//80, 2)]


def initial_state(spec, rng):
    y = (.2 if spec.name == "fes" else .45)+rng.uniform(-.025, .025)
    return np.array([y, 1.] if spec.name == "fes" else [y], dtype=float)


def advance(spec, state, u, gain_factor=1., disturbance=0.):
    """Euler substeps; no output clipping or safety-band state repair."""
    state = np.array(state, dtype=float, copy=True)
    h = spec.dt/5
    for _ in range(5):
        y = state[0]
        fatigue = state[1] if spec.name == "fes" else 1.
        drive = spec.gain*gain_factor*fatigue*spec.feature(u)
        dy = -spec.loss(y)+drive+disturbance
        if spec.name == "fes":
            df = .03*(1-fatigue)-.08*fatigue*u*u
            state[1] += h*df
        state[0] += h*dy
    return state
