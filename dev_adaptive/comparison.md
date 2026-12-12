# Controller comparison

Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.
Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.

| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| disturbance | adaptive | 2 | 0 | 0.1050 +/- 0.0011 | 0.0000 | 1.2963 |
| gain_shift | adaptive | 2 | 0 | 0.0867 +/- 0.0021 | 0.0000 | 2.7627 |
| noisy | adaptive | 2 | 0 | 0.0826 +/- 0.0046 | 0.0000 | 1.8956 |
| nominal | adaptive | 2 | 0 | 0.0772 +/- 0.0021 | 0.0000 | 1.6990 |
| sensor_dropout | adaptive | 2 | 0 | 0.0771 +/- 0.0018 | 0.0000 | 1.7200 |
