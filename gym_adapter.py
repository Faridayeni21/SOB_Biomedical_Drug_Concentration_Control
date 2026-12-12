"""Optional real Gymnasium adapter; core project does not require Gymnasium."""
import gymnasium as gym
from gymnasium import spaces
import numpy as np
from environment import BiomedicalEnv


class BiomedicalGymEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, plant="drug", scenario="nominal"):
        super().__init__()
        self.core = BiomedicalEnv(plant, scenario)
        # Vector: y, reference, previous_action, time, sensor_valid.
        # Invalid y becomes 0 with valid flag 0, rather than NaN in a Box.
        self.observation_space = spaces.Box(-np.inf, np.inf, (5,), np.float32)
        self.action_space = spaces.Box(0., 1., (1,), np.float32)

    def _vector(self, obs):
        valid = np.isfinite(obs["y"])
        return np.array([obs["y"] if valid else 0., obs["reference"],
                         obs["previous_action"], obs["time"], float(valid)],
                        dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        # Derive the core seed from Gymnasium's generator.
        core_seed = int(self.np_random.integers(0, 2**31-1))
        obs, info = self.core.reset(seed=core_seed, options=options)
        return self._vector(obs), info

    def step(self, action):
        obs, reward, terminated, truncated, info = self.core.step(action)
        return self._vector(obs), reward, terminated, truncated, info

    def close(self):
        self.core.close()
