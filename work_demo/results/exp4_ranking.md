# exp4_ranking

> Ranker trained on the val split (encoder was fine-tuned on train, so train scores are optimistic).
> Owner location: from descriptions.csv if given, else simulated with noise 0.35.
> Latency per query on CPU (encode + features + LambdaRank, 10 candidates): 0.055 s.

## Ranking methods (test split)

|                         |   R@1 |   R@5 |   MRR |   nDCG@5 |   n_queries |
|:------------------------|------:|------:|------:|---------:|------------:|
| Cosine only             | 0.667 | 0.900 | 0.776 |    0.796 |      30.000 |
| Hand-set weights (DBMS) | 0.867 | 1.000 | 0.925 |    0.944 |      30.000 |
| Logistic regression     | 0.900 | 1.000 | 0.944 |    0.959 |      30.000 |
| LambdaRank              | 0.833 | 1.000 | 0.917 |    0.938 |      30.000 |

## Feature ablation

|                           |   R@1 |   R@5 |   MRR |   nDCG@5 |
|:--------------------------|------:|------:|------:|---------:|
| LambdaRank (all features) | 0.833 | 1.000 | 0.917 |    0.938 |
| LambdaRank - location     | 0.767 | 1.000 | 0.869 |    0.903 |
| LambdaRank - category     | 0.833 | 1.000 | 0.917 |    0.938 |
| LambdaRank - time         | 0.833 | 1.000 | 0.917 |    0.938 |
| LambdaRank - caption      | 0.867 | 1.000 | 0.933 |    0.951 |
| LambdaRank - colour       | 0.833 | 1.000 | 0.911 |    0.934 |

## LambdaRank feature importance (gain share)

|                  |   gain |
|:-----------------|-------:|
| text_image_sim   |  0.161 |
| tis_gap          |  0.131 |
| tis_rank         |  0.005 |
| caption_desc_sim |  0.015 |
| category_dist    |  0.021 |
| location_dist    |  0.667 |
| time_gap_h       |  0.001 |
| colour_match     |  0.000 |
