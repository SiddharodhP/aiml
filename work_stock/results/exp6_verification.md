# exp6_verification

> SIMULATED: no impostor_answers.csv. Owners = stored answer with small slips; impostors = answers of look-alike items, generic guesses, and 'stuffed' answers listing several guesses including the right one, and half answers (one key word of a two-word answer). Collect real answers before the viva.

## Owner check at configured threshold

|                            |   value |
|:---------------------------|--------:|
| threshold                  |   0.750 |
| TAR (real owners accepted) |   0.978 |
| FAR (impostors accepted)   |   0.006 |
| n_owner                    |  46.000 |
| n_impostor                 | 173.000 |

## Threshold sweep

|       |   TAR (real owners accepted) |   FAR (impostors accepted) |
|------:|-----------------------------:|---------------------------:|
| 0.500 |                        1.000 |                      0.023 |
| 0.550 |                        1.000 |                      0.017 |
| 0.600 |                        0.978 |                      0.017 |
| 0.650 |                        0.978 |                      0.012 |
| 0.700 |                        0.978 |                      0.012 |
| 0.750 |                        0.978 |                      0.006 |
| 0.800 |                        0.957 |                      0.006 |
| 0.850 |                        0.913 |                      0.000 |
| 0.900 |                        0.891 |                      0.000 |
| 0.950 |                        0.891 |                      0.000 |
