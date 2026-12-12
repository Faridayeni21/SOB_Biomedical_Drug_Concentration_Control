"""Dependency-light reset/step API. Controllers receive observations, not env."""
import numpy as np
from plants import get_spec, initial_state, advance, reference, SCENARIOS


class BiomedicalEnv:
    def __init__(self, plant="drug", scenario="nominal"):
        self.spec = get_spec(plant)
        if scenario not in SCENARIOS:
            raise ValueError(f"Unknown scenario {scenario}")
        self.scenario = scenario
        self._done = True

    def reset(self, *, seed=0, options=None):
        streams = [np.random.default_rng(s) for s in
                   np.random.SeedSequence(seed).spawn(3)]
        self._state = initial_state(self.spec, streams[0])
        # Draw all exogenous signals before seeing controller actions.
        sigma = .04 if self.scenario == "noisy" else .005
        self._noise = streams[1].normal(0., sigma, self.spec.horizon+1)
        self._process = streams[2].uniform(-.01, .01, self.spec.horizon)
        self._t, self._previous, self._done = 0, 0., False
        self._records = []
        return self._observation(), {}

    def _observation(self):
        y = float(self._state[0]+self._noise[self._t])
        if self.scenario == "sensor_dropout" and 100 <= self._t < 120:
            y = float("nan")
        return dict(y=y, reference=reference(self.spec, self._t),
                    previous_action=self._previous, time=self._t*self.spec.dt)

    def step(self, action):
        if self._done:
            raise RuntimeError("Call reset before step or after episode completion")
        raw = np.asarray(action)
        if raw.size != 1 or not np.isfinite(raw).all():
            raise ValueError("Action must be one finite scalar")
        request = float(raw.reshape(-1)[0])
        s = self.spec
        bounded = float(np.clip(request, s.u_min, s.u_max))
        applied = float(np.clip(bounded, self._previous-s.rate_limit,
                                self._previous+s.rate_limit))
        t, r = self._t, reference(s, self._t)
        gain = .55 if self.scenario == "gain_shift" and t >= 120 else 1.
        load = .12 if self.scenario == "disturbance" and 100 <= t < 160 else 0.
        self._state = advance(s, self._state, applied, gain,
                              self._process[t]+load)
        y = float(self._state[0])
        finite = bool(np.isfinite(self._state).all())
        terminated = not finite or abs(y) > 10.
        excess = max(s.safety_low-y, 0., y-s.safety_high) if finite else 100.
        unsafe = excess > 0
        du = applied-self._previous
        reward = -(float((y-r)**2)+.02*applied**2+.02*du**2+
                   10*excess**2+2*unsafe) if finite else -1e6
        self._records.append(dict(step=t, time=(t+1)*s.dt, y=y, reference=r,
            request=request, action=applied, delta_action=du,
            unsafe=unsafe, excess=excess,
            amplitude_limited=abs(request-bounded)>1e-12,
            rate_limited=abs(bounded-applied)>1e-12, reward=reward,
            gain_factor=gain, fatigue=float(self._state[1]) if s.name=="fes" else 1.))
        self._previous, self._t = applied, t+1
        truncated = self._t >= s.horizon and not terminated
        self._done = terminated or truncated
        # No true state, gain, fault schedule, or fatigue in public info.
        return self._observation(), float(reward), terminated, truncated, {}

    def evaluation_records(self):
        """Evaluator-only truth; never pass this or env to a controller."""
        return [dict(row) for row in self._records]

    def close(self):
        pass
