# exp_dedup

> Pair precision/recall: a pair of posts is a duplicate if both show the same item.

## Duplicate finder posts (test items, 2 posts each)

|                                  |   pair_precision |   pair_recall |   pair_F1 |   ARI |
|:---------------------------------|-----------------:|--------------:|----------:|------:|
| K-means++ (K by silhouette = 26) |            0.636 |         0.966 |     0.767 | 0.762 |
| K-means++ (oracle K = 29)        |            0.771 |         0.931 |     0.844 | 0.841 |
