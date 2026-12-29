# exp4_ranking

> Ranker trained on the train split.
> Owner location: from descriptions.csv if given, else simulated with noise 0.35.
> Latency per query on CPU (encode + features + LambdaRank, 50 candidates): 0.056 s.

## Ranking methods (test split)

|                         |   R@1 |   R@5 |   MRR |   nDCG@5 |   n_queries |
|:------------------------|------:|------:|------:|---------:|------------:|
| Cosine only             | 0.360 | 0.627 | 0.495 |    0.501 |     150.000 |
| Hand-set weights (DBMS) | 0.747 | 0.993 | 0.862 |    0.895 |     150.000 |
| Logistic regression     | 0.747 | 1.000 | 0.866 |    0.901 |     150.000 |
| LambdaRank              | 1.000 | 1.000 | 1.000 |    1.000 |     150.000 |

## Feature ablation

|                           |   R@1 |   R@5 |   MRR |   nDCG@5 |
|:--------------------------|------:|------:|------:|---------:|
| LambdaRank (all features) | 1.000 | 1.000 | 1.000 |    1.000 |
| LambdaRank - location     | 0.893 | 1.000 | 0.939 |    0.954 |
| LambdaRank - category     | 0.947 | 1.000 | 0.961 |    0.971 |
| LambdaRank - time         | 0.853 | 0.987 | 0.911 |    0.929 |
| LambdaRank - colour       | 0.973 | 1.000 | 0.987 |    0.990 |

## LambdaRank feature importance (gain share)

|                |   gain |
|:---------------|-------:|
| text_image_sim |  0.001 |
| tis_gap        |  0.001 |
| tis_rank       |  0.000 |
| category_dist  |  0.648 |
| location_dist  |  0.056 |
| time_gap_h     |  0.293 |
| colour_match   |  0.000 |
