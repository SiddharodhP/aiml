# exp_dedup

> Pair precision/recall: a pair of posts is a duplicate if both show the same item.

## Duplicate finder posts (test items, 2 posts each)

|                                  |   pair_precision |   pair_recall |   pair_F1 |   ARI |
|:---------------------------------|-----------------:|--------------:|----------:|------:|
| K-means++ (K by silhouette = 28) |            0.085 |         0.400 |     0.140 | 0.126 |
| K-means++ (oracle K = 50)        |            0.094 |         0.260 |     0.138 | 0.125 |
