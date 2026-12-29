# exp_dedup

> Pair precision/recall: a pair of posts is a duplicate if both show the same item.

## Duplicate finder posts (test items, 2 posts each)

|                                 |   pair_precision |   pair_recall |   pair_F1 |   ARI |
|:--------------------------------|-----------------:|--------------:|----------:|------:|
| K-means++ (K by silhouette = 5) |            0.600 |         1.000 |     0.750 | 0.718 |
| K-means++ (oracle K = 6)        |            0.714 |         0.833 |     0.769 | 0.744 |
