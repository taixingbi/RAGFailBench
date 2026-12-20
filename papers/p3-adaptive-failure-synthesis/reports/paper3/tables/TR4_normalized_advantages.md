| Operator | Tier share raw (D107) | Tier share normalized | Effect share raw (D107) | Effect share normalized | Effect share, all-valid groups | Groups: all-valid / mixed / no valid / zero σ |
|---|---|---|---|---|---|---|
| Conflict | 0.969 [0.964, 0.974] | 0.480 [0.447, 0.513] | 0.018 [0.015, 0.022] | 0.173 [0.147, 0.201] | 0.372 | 0.265 / 0.504 / 0.231 / 0.184 |
| Partial | 0.985 [0.981, 0.988] | 0.608 [0.573, 0.641] | 0.008 [0.006, 0.011] | 0.131 [0.109, 0.157] | 0.252 | 0.176 / 0.398 / 0.427 / 0.374 |
| SHN | 0.990 [0.989, 0.991] | 0.541 [0.523, 0.558] | 0.003 [0.002, 0.003] | 0.158 [0.148, 0.169] | 0.277 | 0.110 / 0.753 / 0.136 / 0.120 |

Post hoc (D112), RL-P4a training groups (3 seeds x 800 groups of 8, development prompts, automatic labels). Raw: share of the pooled within-group reward sum of squares (D107). Normalized: share of the advantage energy sum_i A_i^2 under TRL 1.19.0's group normalization, attributed to reward terms by C_j = sum_i A_i A_ij (sums to 1 over the seven terms; covariances split symmetrically). CIs: prompt bootstrap. Not a gradient measurement: token counts and log-probabilities were not saved.
