# exp6_verification

> SIMULATED: no impostor_answers.csv. Owners = stored answer with small slips; impostors = answers of look-alike items, generic guesses, and 'stuffed' answers listing several guesses including the right one. Collect real answers before the viva.

## Owner check at configured threshold

|                            |   value |
|:---------------------------|--------:|
| threshold                  |   0.750 |
| TAR (real owners accepted) |   0.973 |
| FAR (impostors accepted)   |   0.000 |
| n_owner                    |  75.000 |
| n_impostor                 | 295.000 |

## Threshold sweep

|       |   TAR (real owners accepted) |   FAR (impostors accepted) |
|------:|-----------------------------:|---------------------------:|
| 0.500 |                        0.973 |                      0.024 |
| 0.550 |                        0.973 |                      0.007 |
| 0.600 |                        0.973 |                      0.000 |
| 0.650 |                        0.973 |                      0.000 |
| 0.700 |                        0.973 |                      0.000 |
| 0.750 |                        0.973 |                      0.000 |
| 0.800 |                        0.973 |                      0.000 |
| 0.850 |                        0.973 |                      0.000 |
| 0.900 |                        0.973 |                      0.000 |
| 0.950 |                        0.973 |                      0.000 |
