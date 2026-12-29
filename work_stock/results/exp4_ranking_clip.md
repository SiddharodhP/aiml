# exp4_ranking

> Ranker trained on the train split.
> Owner location: from descriptions.csv if given, else simulated with noise 0.35.
> Owner category: from descriptions.csv if given, else the item's TRUE category (optimistic: real owners can pick wrongly or not at all). The 'all context' row shows results without this help.
> LambdaRank kept 8 tree(s) after early stopping. Few trees means flat scores: compare 'as the app ranks' with 'alone' and with 'Cosine only' to see what it really learned.
> Latency per query on CPU (encode + features + LambdaRank, 29 candidates): 0.042 s.

## Ranking methods (test split)

|                                         |   R@1 |   R@5 |   MRR |   nDCG@5 |   n_queries |
|:----------------------------------------|------:|------:|------:|---------:|------------:|
| Cosine only                             | 0.793 | 1.000 | 0.894 |    0.921 |      58.000 |
| Hand-set weights (DBMS)                 | 0.966 | 1.000 | 0.983 |    0.987 |      58.000 |
| Logistic regression                     | 0.966 | 1.000 | 0.983 |    0.987 |      58.000 |
| LambdaRank (as the app ranks)           | 1.000 | 1.000 | 1.000 |    1.000 |      58.000 |
| LambdaRank alone (ties count as misses) | 1.000 | 1.000 | 1.000 |    1.000 |      58.000 |

## Feature ablation

|                                             |   R@1 |   R@5 |   MRR |   nDCG@5 |
|:--------------------------------------------|------:|------:|------:|---------:|
| LambdaRank (all features)                   | 1.000 | 1.000 | 1.000 |    1.000 |
| LambdaRank - location                       | 1.000 | 1.000 | 1.000 |    1.000 |
| LambdaRank - category                       | 1.000 | 1.000 | 1.000 |    1.000 |
| LambdaRank - time                           | 0.983 | 1.000 | 0.991 |    0.994 |
| LambdaRank - colour                         | 1.000 | 1.000 | 1.000 |    1.000 |
| LambdaRank - all context (description only) | 0.793 | 1.000 | 0.894 |    0.921 |

## LambdaRank feature importance (gain share)

|                |   gain |
|:---------------|-------:|
| text_image_sim |  0.086 |
| tis_gap        |  0.569 |
| tis_rank       |  0.165 |
| category_dist  |  0.071 |
| location_dist  |  0.085 |
| time_gap_h     |  0.020 |
| colour_match   |  0.004 |
