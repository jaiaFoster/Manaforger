
### all_dev

| system | n | Score | Ink % | Space % | topo err | clDice | W1 ×1000 | child rank (median) | child top-10 | both parents recovered | parent frac. recovered | min margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v0.9 | 98 | 12.5 | 7.4 | 21.6 | 17.9 | 0.139 | 68.0 | 52 | 8 | 14 | 0.72 | +0.054 |
| v0.8 | 98 | 12.8 | 7.5 | 22.2 | 18.9 | 0.140 | 66.5 | 55 | 8 | 2 | 0.57 | +0.014 |
| scaffold_copy_pen | 98 | 12.0 | 6.7 | 22.0 | 15.5 | 0.125 | 67.6 | 49 | 10 | 7 | 0.63 | +0.031 |
| scaffold_copy_native | 98 | 12.7 | 7.3 | 22.5 | 21.6 | 0.137 | 65.7 | 59 | 10 | 5 | 0.57 | +0.015 |
| table_scaffold_copy_native | 98 | 12.9 | 7.5 | 22.6 | 21.7 | 0.140 | 65.5 | 56 | 11 | 3 | 0.57 | +0.016 |
| random_control | 98 | 12.9 | 7.7 | 21.9 | 16.0 | 0.141 | 68.6 | 48 | 11 | 3 | 0.45 | -0.019 |
| hindsight_best_parent_pen | 98 | 13.6 | 8.0 | 23.3 | 15.3 | 0.150 | 61.5 | 32 | 21 | 9 | 0.64 | +0.020 |
| hindsight_best_parent_native | 98 | 14.5 | 8.9 | 24.2 | 18.6 | 0.165 | 61.4 | 30 | 21 | 5 | 0.58 | +0.013 |
| original | 98 | 100.0 | 100.0 | 100.0 | 0.0 | 1.000 | 0.0 | 1 | 98 | 3 | 0.41 | -0.009 |

| v0.9 vs baseline | Δ Score (mean) | 95% CI (parent-cluster bootstrap) | Wilcoxon p (one-sided) | v0.9 wins | Δ topo err | p (topo, v0.9 lower) |
|---|---:|---|---:|---:|---:|---:|
| v0.8 | -0.2 | [-0.6, +0.2] | 0.8 | 45/98 | -0.9 | 0.41 |
| scaffold_copy_pen | +0.5 | [-0.0, +1.2] | 0.029 | 61/98 | +2.4 | 1 |
| scaffold_copy_native | -0.2 | [-0.8, +0.6] | 0.28 | 56/98 | -3.7 | 0.061 |
| table_scaffold_copy_native | -0.4 | [-1.1, +0.4] | 0.45 | 53/98 | -3.8 | 0.044 |
| random_control | -0.3 | [-0.9, +0.3] | 0.75 | 44/98 | +1.9 | 0.82 |
| hindsight_best_parent_pen | -1.0 | [-1.6, -0.5] | 0.97 | 43/98 | +2.6 | 0.99 |
| hindsight_best_parent_native | -2.0 | [-2.7, -1.3] | 1 | 38/98 | -0.7 | 0.42 |

### reviewed_dev (design set, optimistic)

| system | n | Score | Ink % | Space % | topo err | clDice | W1 ×1000 | child rank (median) | child top-10 | both parents recovered | parent frac. recovered | min margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v0.9 | 14 | 14.0 | 8.5 | 23.6 | 17.5 | 0.162 | 58.9 | 34 | 2 | 0 | 0.65 | +0.046 |
| v0.8 | 14 | 16.2 | 10.2 | 26.4 | 12.5 | 0.190 | 56.5 | 14 | 5 | 0 | 0.59 | +0.026 |
| scaffold_copy_pen | 14 | 14.9 | 9.2 | 24.5 | 15.7 | 0.174 | 58.0 | 24 | 4 | 2 | 0.66 | +0.054 |
| scaffold_copy_native | 14 | 14.9 | 9.2 | 24.4 | 19.1 | 0.172 | 58.1 | 38 | 4 | 0 | 0.63 | +0.047 |
| table_scaffold_copy_native | 14 | 15.1 | 9.3 | 24.7 | 19.9 | 0.172 | 55.5 | 38 | 4 | 0 | 0.61 | +0.046 |
| random_control | 14 | 11.4 | 6.7 | 19.9 | 14.8 | 0.124 | 74.4 | 67 | 1 | 0 | 0.45 | +0.008 |
| hindsight_best_parent_pen | 14 | 15.5 | 9.6 | 25.4 | 14.2 | 0.178 | 52.7 | 28 | 5 | 2 | 0.71 | +0.057 |
| hindsight_best_parent_native | 14 | 16.1 | 10.1 | 26.0 | 17.3 | 0.184 | 54.1 | 38 | 6 | 0 | 0.64 | +0.049 |
| original | 14 | 100.0 | 100.0 | 100.0 | 0.0 | 1.000 | 0.0 | 1 | 14 | 0 | 0.35 | +0.012 |

| v0.9 vs baseline | Δ Score (mean) | 95% CI (parent-cluster bootstrap) | Wilcoxon p (one-sided) | v0.9 wins | Δ topo err | p (topo, v0.9 lower) |
|---|---:|---|---:|---:|---:|---:|
| v0.8 | -2.2 | [-3.9, -0.4] | 0.92 | 5/14 | +5.0 | 0.97 |
| scaffold_copy_pen | -0.9 | [-2.3, +0.7] | 0.57 | 8/14 | +1.8 | 0.75 |
| scaffold_copy_native | -0.9 | [-2.7, +0.8] | 0.43 | 9/14 | -1.6 | 0.25 |
| table_scaffold_copy_native | -1.1 | [-2.8, +0.4] | 0.55 | 8/14 | -2.4 | 0.16 |
| random_control | +2.6 | [+0.8, +4.3] | 0.029 | 9/14 | +2.7 | 0.88 |
| hindsight_best_parent_pen | -1.5 | [-3.0, +0.1] | 0.81 | 6/14 | +3.3 | 0.86 |
| hindsight_best_parent_native | -2.1 | [-4.3, -0.2] | 0.82 | 7/14 | +0.2 | 0.53 |

### unreviewed (held-out by LOO)

| system | n | Score | Ink % | Space % | topo err | clDice | W1 ×1000 | child rank (median) | child top-10 | both parents recovered | parent frac. recovered | min margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v0.9 | 84 | 12.3 | 7.2 | 21.3 | 18.0 | 0.135 | 69.5 | 62 | 6 | 14 | 0.73 | +0.056 |
| v0.8 | 84 | 12.2 | 7.0 | 21.5 | 19.9 | 0.131 | 68.1 | 60 | 3 | 2 | 0.57 | +0.012 |
| scaffold_copy_pen | 84 | 11.5 | 6.3 | 21.5 | 15.4 | 0.117 | 69.2 | 56 | 6 | 5 | 0.62 | +0.027 |
| scaffold_copy_native | 84 | 12.3 | 7.0 | 22.2 | 22.0 | 0.131 | 67.0 | 61 | 6 | 5 | 0.56 | +0.010 |
| table_scaffold_copy_native | 84 | 12.5 | 7.2 | 22.3 | 22.0 | 0.135 | 67.2 | 59 | 7 | 3 | 0.57 | +0.011 |
| random_control | 84 | 13.1 | 7.8 | 22.2 | 16.2 | 0.143 | 67.7 | 46 | 10 | 3 | 0.45 | -0.023 |
| hindsight_best_parent_pen | 84 | 13.2 | 7.8 | 23.0 | 15.5 | 0.146 | 62.9 | 32 | 16 | 7 | 0.62 | +0.014 |
| hindsight_best_parent_native | 84 | 14.2 | 8.7 | 23.9 | 18.8 | 0.162 | 62.6 | 28 | 15 | 5 | 0.57 | +0.007 |
| original | 84 | 100.0 | 100.0 | 100.0 | 0.0 | 1.000 | 0.0 | 1 | 84 | 3 | 0.42 | -0.013 |

| v0.9 vs baseline | Δ Score (mean) | 95% CI (parent-cluster bootstrap) | Wilcoxon p (one-sided) | v0.9 wins | Δ topo err | p (topo, v0.9 lower) |
|---|---:|---|---:|---:|---:|---:|
| v0.8 | +0.1 | [-0.3, +0.5] | 0.59 | 40/84 | -1.9 | 0.18 |
| scaffold_copy_pen | +0.8 | [+0.1, +1.4] | 0.014 | 53/84 | +2.6 | 1 |
| scaffold_copy_native | -0.0 | [-0.8, +0.7] | 0.25 | 47/84 | -4.0 | 0.08 |
| table_scaffold_copy_native | -0.2 | [-1.1, +0.5] | 0.38 | 45/84 | -4.0 | 0.074 |
| random_control | -0.8 | [-1.4, -0.1] | 0.93 | 35/84 | +1.8 | 0.73 |
| hindsight_best_parent_pen | -0.9 | [-1.6, -0.4] | 0.95 | 37/84 | +2.5 | 0.98 |
| hindsight_best_parent_native | -1.9 | [-2.8, -1.2] | 1 | 31/84 | -0.8 | 0.39 |

### Strata (mean Score)

| stratum | n | v0.9 | v0.8 | scaffold copy (pen) | hindsight best parent (native) |
|---|---:|---:|---:|---:|---:|
| depth 1-2 | 42 | 12.7 | 13.1 | 12.8 | 14.6 |
| depth 3-5 | 25 | 12.2 | 12.3 | 10.8 | 13.9 |
| depth 6+ | 31 | 12.6 | 12.8 | 12.0 | 14.9 |
| complexity low | 35 | 11.5 | 12.2 | 11.6 | 14.4 |
| complexity mid | 32 | 12.5 | 12.7 | 12.5 | 14.3 |
| complexity high | 31 | 13.7 | 13.5 | 12.0 | 14.9 |
