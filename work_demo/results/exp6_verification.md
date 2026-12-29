# exp6_verification

> SIMULATED: no impostor_answers.csv. Owners = stored answer with small slips; impostors = answers of look-alike items, generic guesses, and 'stuffed' answers listing several guesses including the right one. Collect real answers before the viva.

## Owner check at configured threshold

|                            |   value |
|:---------------------------|--------:|
| threshold                  |   0.750 |
| TAR (real owners accepted) |   0.929 |
| FAR (impostors accepted)   |   0.000 |
| n_owner                    |  14.000 |
| n_impostor                 |  58.000 |

## Threshold sweep

|       |   TAR (real owners accepted) |   FAR (impostors accepted) |
|------:|-----------------------------:|---------------------------:|
| 0.500 |                        1.000 |                      0.052 |
| 0.550 |                        0.929 |                      0.000 |
| 0.600 |                        0.929 |                      0.000 |
| 0.650 |                        0.929 |                      0.000 |
| 0.700 |                        0.929 |                      0.000 |
| 0.750 |                        0.929 |                      0.000 |
| 0.800 |                        0.929 |                      0.000 |
| 0.850 |                        0.929 |                      0.000 |
| 0.900 |                        0.929 |                      0.000 |
| 0.950 |                        0.929 |                      0.000 |
