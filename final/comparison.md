# Controller comparison

Completed-run means and descriptive SD only; Q runs are nested across training and environment seeds.
Always inspect failed_runs and per-training-seed.csv. No statistical independence or safety guarantee is claimed.

| Scenario | Controller | Runs | Failed | RMSE mean +/- SD | Unsafe fraction mean | Input energy mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| disturbance | adaptive | 5 | 0 | 0.1039 +/- 0.0011 | 0.0000 | 1.2848 |
| gain_shift | adaptive | 5 | 0 | 0.0867 +/- 0.0016 | 0.0000 | 2.7452 |
| noisy | adaptive | 5 | 0 | 0.0787 +/- 0.0062 | 0.0000 | 1.6772 |
| nominal | adaptive | 5 | 0 | 0.0769 +/- 0.0016 | 0.0000 | 1.6869 |
| sensor_dropout | adaptive | 5 | 0 | 0.0766 +/- 0.0016 | 0.0000 | 1.7013 |
| disturbance | classical | 5 | 0 | 0.1091 +/- 0.0016 | 0.0000 | 1.1997 |
| gain_shift | classical | 5 | 0 | 0.0988 +/- 0.0018 | 0.0000 | 2.6347 |
| noisy | classical | 5 | 0 | 0.0900 +/- 0.0038 | 0.0000 | 1.6571 |
| nominal | classical | 5 | 0 | 0.0887 +/- 0.0021 | 0.0000 | 1.6308 |
| sensor_dropout | classical | 5 | 0 | 0.0865 +/- 0.0022 | 0.0000 | 1.6145 |
| disturbance | qlearning | 15 | 0 | 0.4914 +/- 0.6796 | 0.1819 | 5.7998 |
| gain_shift | qlearning | 15 | 0 | 0.3462 +/- 0.3669 | 0.1103 | 6.4866 |
| noisy | qlearning | 15 | 0 | 0.1973 +/- 0.1520 | 0.0258 | 2.8493 |
| nominal | qlearning | 15 | 0 | 0.4526 +/- 0.6260 | 0.1689 | 6.1245 |
| sensor_dropout | qlearning | 15 | 0 | 0.4766 +/- 0.6168 | 0.1828 | 6.2273 |
