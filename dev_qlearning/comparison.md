# Controller comparison

Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.
Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.

| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| disturbance | qlearning | 2 | 0 | 0.0934 +/- 0.0030 | 0.0000 | 2.0474 |
| gain_shift | qlearning | 2 | 0 | 0.0958 +/- 0.0133 | 0.0000 | 3.7647 |
| noisy | qlearning | 2 | 0 | 0.0920 +/- 0.0008 | 0.0000 | 2.4595 |
| nominal | qlearning | 2 | 0 | 0.1060 +/- 0.0144 | 0.0000 | 2.7110 |
| sensor_dropout | qlearning | 2 | 0 | 0.1562 +/- 0.0015 | 0.0000 | 2.8203 |
