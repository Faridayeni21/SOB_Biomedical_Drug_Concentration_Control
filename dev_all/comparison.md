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
| disturbance | classical | 2 | 0 | 0.1101 +/- 0.0017 | 0.0000 | 1.2044 |
| gain_shift | classical | 2 | 0 | 0.1000 +/- 0.0022 | 0.0000 | 2.6459 |
| noisy | classical | 2 | 0 | 0.0933 +/- 0.0050 | 0.0000 | 1.6659 |
| nominal | classical | 2 | 0 | 0.0900 +/- 0.0020 | 0.0000 | 1.6344 |
| sensor_dropout | classical | 2 | 0 | 0.0876 +/- 0.0021 | 0.0000 | 1.6193 |
| disturbance | qlearning | 2 | 0 | 0.0934 +/- 0.0030 | 0.0000 | 2.0474 |
| gain_shift | qlearning | 2 | 0 | 0.0958 +/- 0.0133 | 0.0000 | 3.7647 |
| noisy | qlearning | 2 | 0 | 0.0920 +/- 0.0008 | 0.0000 | 2.4595 |
| nominal | qlearning | 2 | 0 | 0.1060 +/- 0.0144 | 0.0000 | 2.7110 |
| sensor_dropout | qlearning | 2 | 0 | 0.1562 +/- 0.0015 | 0.0000 | 2.8203 |
