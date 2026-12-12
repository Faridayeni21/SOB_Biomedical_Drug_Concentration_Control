# Controller comparison

Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.
Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.

| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| disturbance | demo | 2 | 0 | 0.1106 +/- 0.0010 | 0.0000 | 1.3834 |
| gain_shift | demo | 2 | 0 | 0.1073 +/- 0.0013 | 0.0000 | 2.3434 |
| noisy | demo | 2 | 0 | 0.0768 +/- 0.0027 | 0.0000 | 1.7377 |
| nominal | demo | 2 | 0 | 0.0752 +/- 0.0016 | 0.0000 | 1.7099 |
| sensor_dropout | demo | 2 | 0 | 0.0751 +/- 0.0015 | 0.0000 | 1.7308 |
