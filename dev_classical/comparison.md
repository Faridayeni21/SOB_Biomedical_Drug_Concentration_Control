# Controller comparison

Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.
Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.

| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| disturbance | classical | 2 | 0 | 0.1101 +/- 0.0017 | 0.0000 | 1.2044 |
| gain_shift | classical | 2 | 0 | 0.1000 +/- 0.0022 | 0.0000 | 2.6459 |
| noisy | classical | 2 | 0 | 0.0933 +/- 0.0050 | 0.0000 | 1.6659 |
| nominal | classical | 2 | 0 | 0.0900 +/- 0.0020 | 0.0000 | 1.6344 |
| sensor_dropout | classical | 2 | 0 | 0.0876 +/- 0.0021 | 0.0000 | 1.6193 |
