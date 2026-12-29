# exp4_ranking

> Ranker trained on the train split.
> Owner location: from descriptions.csv if given, else simulated with noise 0.35.
> Owner category: from descriptions.csv if given, else the item's TRUE category (optimistic: real owners can pick wrongly or not at all). The 'all context' row shows results without this help.
> LambdaRank kept 1 tree(s) after early stopping. Few trees means flat scores: compare 'as the app ranks' with 'alone' and with 'Cosine only' to see what it really learned.
> Latency per query on CPU (encode + features + LambdaRank, 29 candidates): 0.264 s.

## Ranking methods (test split)

|                                         |   R@1 |   R@5 |   MRR |   nDCG@5 |   n_queries |
|:----------------------------------------|------:|------:|------:|---------:|------------:|
| Cosine only                             | 0.931 | 1.000 | 0.966 |    0.975 |      58.000 |
| Hand-set weights (DBMS)                 | 1.000 | 1.000 | 1.000 |    1.000 |      58.000 |
| Logistic regression                     | 1.000 | 1.000 | 1.000 |    1.000 |      58.000 |
| LambdaRank (as the app ranks)           | 0.948 | 1.000 | 0.974 |    0.981 |      58.000 |
| LambdaRank alone (ties count as misses) | 0.810 | 1.000 | 0.905 |    0.930 |      58.000 |

## Feature ablation

|                                             |   R@1 |   R@5 |   MRR |   nDCG@5 |
|:--------------------------------------------|------:|------:|------:|---------:|
| LambdaRank (all features)                   | 0.948 | 1.000 | 0.974 |    0.981 |
| LambdaRank - location                       | 0.948 | 1.000 | 0.974 |    0.981 |
| LambdaRank - category                       | 0.948 | 1.000 | 0.974 |    0.981 |
| LambdaRank - time                           | 0.948 | 1.000 | 0.974 |    0.981 |
| LambdaRank - colour                         | 0.931 | 1.000 | 0.966 |    0.975 |
| LambdaRank - all context (description only) | 0.931 | 1.000 | 0.966 |    0.975 |

## LambdaRank feature importance (gain share)

|                |   gain |
|:---------------|-------:|
| text_image_sim |  0.000 |
| tis_gap        |  1.000 |
| tis_rank       |  0.000 |
| category_dist  |  0.000 |
| location_dist  |  0.000 |
| time_gap_h     |  0.000 |
| colour_match   |  0.000 |
