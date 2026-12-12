"""Student scaffold: complete C1, Q1, A1, and A2 only.

Initialization, state bins, guards, episode memory, and suggested starting settings
are supplied. Tuning is optional and uses development data only. These are not
clinical controllers. Do not import instructor solutions or hidden plant data.
"""
import numpy as np


def _limit(spec, request, previous):
    bounded = float(np.clip(request, spec.u_min, spec.u_max))
    return float(np.clip(bounded, max(spec.u_min, previous-spec.rate_limit),
                         min(spec.u_max, previous+spec.rate_limit)))


def _inverse_feature(spec, effort):
    # Negative desired drive is unattainable for the nonnegative actuator. Send
    # a negative request so the shared lower limiter, not this helper, rejects it.
    effort = float(effort)
    return float(np.copysign(abs(effort)**(1./spec.input_exponent), effort))


def _finite_observation(obs):
    return bool(np.isfinite([obs['y'], obs['reference'],
                             obs['previous_action'], obs['time']]).all())


def _fallback(spec, obs):
    """Hold the previous bounded command; not a guaranteed-safe unknown-state action."""
    previous = float(obs['previous_action'])
    if not np.isfinite(previous):
        previous = spec.u_min
    return float(np.clip(previous, spec.u_min, spec.u_max))


class DemoP:
    """Working proportional example with nominal loss feedforward.

    The known input map is inverted, so a squared-input plant is not treated as
    linear in command. NaN observations hold the previous command, not a promise
    of safety. Return a raw request; only the environment applies range/rate limits.
    """
    def __init__(self, spec, seed=0):
        self.spec = spec
        self.reset()

    def reset(self):
        pass

    def act(self, obs, training=False):
        s = self.spec
        previous = float(obs['previous_action'])
        if not np.isfinite(previous):
            previous = s.u_min
        previous = float(np.clip(previous, s.u_min, s.u_max))
        if not np.isfinite([obs['y'], obs['reference']]).all():
            return previous
        reference = float(obs['reference'])
        drive = max(float(s.loss(reference)), 0.)+.5*(reference-float(obs['y']))
        effort = drive/s.gain
        # Negative drive is infeasible; the shared lower limiter rejects this
        # negative request. For positive drive, invert the known input feature.
        return float(np.copysign(abs(effort)**(1./s.input_exponent), effort))

    def learn(self, obs, action, reward, next_obs, terminated, truncated):
        pass

    def end_episode(self):
        pass



class ClassicalController:
    """Nominal loss feedforward and PI in the known input-feature coordinate.

    Applied-command tracking plus conditional integration limits windup under
    range/rate limiting. This controller does not estimate actual plant gain.
    """
    def __init__(self, spec, seed=0):
        self.spec = spec
        # Nominal tuning only; no time/fault schedule or hidden-state access.
        self.bandwidth = max(.35, 2.*spec.decay)
        self.kp = self.bandwidth/spec.gain
        self.ki = self.bandwidth*max(spec.decay, .05)/spec.gain
        self.tracking_time = .5
        self.reset()

    def reset(self):
        self.integral = 0.
        self._last_requested_feature = None
        self._last_time = None

#TODO: C1
    def feedback_effort(self, error):
        """C1: Proportional + stored integral effort."""
        return self.kp * error + self.integral

    def act(self, obs, training=False):
        if not _finite_observation(obs):
            self._last_requested_feature = self._last_time = None
            return _fallback(self.spec, obs)
        s = self.spec
        y, reference = float(obs['y']), float(obs['reference'])
        previous, now = float(obs['previous_action']), float(obs['time'])
        contiguous = self._last_time is not None and np.isclose(
            now-self._last_time, s.dt, rtol=0., atol=1e-8)
        if contiguous and self._last_requested_feature is not None:
            mismatch = s.feature(previous)-self._last_requested_feature
            self.integral += min(1., s.dt/self.tracking_time)*mismatch
        error = reference-y
        feedforward = max(float(s.loss(reference)), 0.)/s.gain
        effort = feedforward+self.feedback_effort(error)
        request = _inverse_feature(s, effort)
        command = _limit(s, request, previous)
        increment = self.ki*s.dt*error
        # Only integrate if doing so does not push farther into an active limit.
        constrained_effort = s.feature(command)
        if (abs(effort-constrained_effort) <= 1e-12 or
                (effort > constrained_effort and increment < 0) or
                (effort < constrained_effort and increment > 0)):
            self.integral += increment
        self._last_requested_feature = effort
        self._last_time = now
        return request

    def learn(self, obs, action, reward, next_obs, terminated, truncated):
        pass

    def end_episode(self):
        pass


class QLearningController:
    """Zero-initialized Q table over aggregated public-observation features.

    Aggregation is approximate and partially observed, not an exact MDP. Seven
    absolute action requests are subsequently limited by the shared environment.
    Q updates require a preceding act(training=True), one update per action.
    """
    def __init__(self, spec, seed=0):
        self.spec = spec
        self.rng = np.random.default_rng(seed)
        self.actions = np.linspace(spec.u_min, spec.u_max, 7)
        self.error_edges = np.array([-.4, -.15, -.04, .04, .15, .4])
        self.trend_edges = np.array([-.01, .01])
        self.reference_edges = np.linspace(spec.safety_low, spec.safety_high, 5)[1:-1]
        self.Q = np.zeros((7, 3, 7, 4, 7), dtype=float)
        self.alpha, self.gamma = .12, .97
        self.epsilon, self.epsilon_min, self.epsilon_decay = 1., .05, .985
        self.training_episodes, self.updates = 0, 0
        self.reset()

    def reset(self):
        """Reset trajectory memory, preserving learned Q, epsilon, and RNG state."""
        self._previous_y = None
        self._previous_time = None
        self._last_state = None
        self._last_action_index = None
        self._last_training = False
        self._episode_training = False

    def _state(self, obs, previous_y=None):
        if not _finite_observation(obs):
            return None
        span = max(self.spec.safety_high-self.spec.safety_low, 1e-12)
        y = float(obs['y'])
        trend = 0. if previous_y is None else (y-previous_y)/span
        error_bin = int(np.searchsorted(self.error_edges,
                                       (float(obs['reference'])-y)/span))
        trend_bin = int(np.searchsorted(self.trend_edges, trend))
        previous_bin = int(np.argmin(np.abs(self.actions-float(obs['previous_action']))))
        reference_bin = int(np.searchsorted(self.reference_edges, obs['reference']))
        return error_bin, trend_bin, previous_bin, reference_bin

    def act(self, obs, training=False):
        self._last_training = bool(training)
        self._episode_training = self._episode_training or bool(training)
        contiguous = (self._previous_time is not None and np.isfinite(obs['time'])
                      and np.isclose(obs['time']-self._previous_time, self.spec.dt,
                                     rtol=0., atol=1e-8))
        state = self._state(obs, self._previous_y if contiguous else None)
        self._last_state = state
        if state is None:
            self._previous_y = self._previous_time = None
            self._last_action_index = None
            return _fallback(self.spec, obs)
        self._previous_y, self._previous_time = float(obs['y']), float(obs['time'])
        if training and self.rng.random() < self.epsilon:
            index = int(self.rng.integers(len(self.actions)))
        else:
            values = self.Q[state]
            ties = np.flatnonzero(values == np.max(values))
            # Evaluation is deterministic and consumes no RNG draws.
            index = int(self.rng.choice(ties)) if training else int(ties[len(ties)//2])
        self._last_action_index = index
        # Keep the absolute bin as the action identity; next_obs carries the
        # effective command. Clipping here would conflate requested action bins.
        return float(self.actions[index])

# TODO: Q1
    def updated_q(self, old_q, reward, next_max):
        # Temporal-difference target: observed reward plus discounted best
        # next-state estimate (next_max is already 0 on true termination).
        target = reward+self.gamma*next_max
        # Move the old estimate a fraction alpha toward that target.
        return old_q+self.alpha*(target-old_q)

    def learn(self, obs, action, reward, next_obs, terminated, truncated):
        training = self._last_training
        self._last_training = False
        if (not training or self._last_state is None or self._last_action_index is None
                or not np.isfinite(reward)):
            return
        if terminated:
            bootstrap = 0.
        else:
            next_state = self._state(next_obs, float(obs['y']))
            if next_state is None:
                return
            # A time limit ends data collection, not the continuing task.
            bootstrap = float(np.max(self.Q[next_state]))
        key = self._last_state+(self._last_action_index,)
        self.Q[key] = self.updated_q(float(self.Q[key]), float(reward), bootstrap)
        self.updates += 1

    def end_episode(self):
        if self._episode_training:
            self.training_episodes += 1
            self.epsilon = max(self.epsilon_min, self.epsilon*self.epsilon_decay)
        self._episode_training = False
        self._last_training = False

class AdaptiveController:
    """Estimate effective scalar gain online from consecutive public packets.

    RLS operates on gain/nominal_gain for numerical scaling. Constant nominal
    loss and the known input feature are used, not actual gain or FES fatigue.
    Updates occur in act(), including evaluation; learn() never fits hidden data.
    """
    def __init__(self, spec, seed=0):
        self.spec = spec
        self.bandwidth = max(.35, 2.*spec.decay)
        self.forgetting = .995
        self.excitation_threshold = .025
        self.max_gain_step = .025*spec.gain
        self.reset()

    def reset(self):
        """Every evaluation episode starts at nominal gain, not a trained estimate."""
        self.gain_estimate = float(self.spec.gain)
        self.covariance = 10.
        self._previous_y = self._previous_time = None
        self.update_count = 0
        self.last_residual = None
    
# TODO: A1
    def rls_update(self, ratio, covariance, feature, normalized_z):
        forgetting = self.forgetting
        denominator = forgetting + covariance * feature**2
        rls_gain = covariance * feature / denominator
        predicted_z = ratio * feature
        residual = normalized_z - predicted_z
        new_ratio = ratio + rls_gain * residual
        new_covariance = (covariance - rls_gain * feature * covariance) / forgetting
        return new_ratio, new_covariance

# TODO: A2
    def desired_feature(self, reference, y):
        holding_loss = max(float(self.spec.loss(reference)), 0.0)
        tracking_error = reference - y
        desired_drive = holding_loss + self.bandwidth * tracking_error
        return desired_drive / self.gain_estimate

    def act(self, obs, training=False):
        if not _finite_observation(obs):
            self._previous_y = self._previous_time = None
            self.last_residual = None
            return _fallback(self.spec, obs)
        s = self.spec
        y, now, previous = float(obs['y']), float(obs['time']), float(obs['previous_action'])
        contiguous = (self._previous_time is not None and np.isclose(
            now-self._previous_time, s.dt, rtol=0., atol=1e-8))
        feature = float(s.feature(previous))
        if contiguous and feature >= self.excitation_threshold:
            z = (y-self._previous_y)/s.dt+float(s.loss(self._previous_y))
            ratio = self.gain_estimate/s.gain
            residual = z/s.gain-ratio*feature
            ratio, covariance = self.rls_update(ratio, self.covariance,
                                                feature, z/s.gain)
            proposed = s.gain*ratio
            delta = np.clip(proposed-self.gain_estimate,
                            -self.max_gain_step, self.max_gain_step)
            self.gain_estimate = float(np.clip(self.gain_estimate+delta,
                                              .15*s.gain, 2.*s.gain))
            self.covariance = float(np.clip(covariance, 1e-8, 1e4))
            self.last_residual = float(residual)
            self.update_count += 1
        else:
            self.last_residual = None
        self._previous_y, self._previous_time = y, now
        reference = float(obs['reference'])
        request = _inverse_feature(s, self.desired_feature(reference,y))
        return request

    def learn(self, obs, action, reward, next_obs, terminated, truncated):
        pass

    def end_episode(self):
        pass
