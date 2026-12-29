# SmartFind AIML: results



# exp1_retrieval

> Fine-tuned CLIP: not trained yet (run `python -m smartfind finetune --backbone clip`), skipped.
> Fine-tuned SigLIP: not trained yet (run `python -m smartfind finetune --backbone siglip`), skipped.
> Gallery = 6 test items (finder photo = first photo); queries = their owner descriptions.

## Text -> photo retrieval (test split)

|                          |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| Text-only (DBMS, MiniLM) | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |                nan |    18.000 |
| Zero-shot CLIP           | 0.889 | 0.944 | 0.917 |    0.917 |            0.833 |            0.875 |                nan |    18.000 |
| Zero-shot SigLIP         | 0.944 | 1.000 | 0.958 |    0.968 |            0.917 |            0.938 |                nan |    18.000 |


# exp3_instance

> Queries = the owner's other photos of each test item (18); gallery = finder photos.
> LightGlue re-ranks the top 10 by DINOv2; 10.33 s per query on this machine.
> Use the inlier table to set retrieval.same_object_inliers in config.yaml.

## Photo query -> finder photo (test split)

|                                   |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:----------------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| CLIP image-image (retrieval only) | 0.889 | 1.000 | 0.944 |    0.959 |            0.833 |            0.917 |                nan |    18.000 |
| + DINOv2                          | 0.833 | 1.000 | 0.917 |    0.938 |            1.000 |            1.000 |                nan |    18.000 |
| + DINOv2 + LightGlue re-rank      | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |                nan |    18.000 |

## LightGlue inlier counts (top candidates)

|       |   same object |   different object |
|:------|--------------:|-------------------:|
| count |        18.000 |             90.000 |
| mean  |       129.667 |             38.611 |
| std   |        61.522 |             18.060 |
| min   |        42.000 |              1.000 |
| 25%   |        91.250 |             24.250 |
| 50%   |       119.000 |             39.000 |
| 75%   |       146.250 |             51.750 |
| max   |       294.000 |             76.000 |


# exp4_ranking

> Ranker trained on the train split.
> Owner location: from descriptions.csv if given, else simulated with noise 0.35.
> Latency per query on CPU (encode + features + LambdaRank, 6 candidates): 0.064 s.

## Ranking methods (test split)

|                         |   R@1 |   R@5 |   MRR |   nDCG@5 |   n_queries |
|:------------------------|------:|------:|------:|---------:|------------:|
| Cosine only             | 0.889 | 0.944 | 0.917 |    0.917 |      18.000 |
| Hand-set weights (DBMS) | 1.000 | 1.000 | 1.000 |    1.000 |      18.000 |
| Logistic regression     | 1.000 | 1.000 | 1.000 |    1.000 |      18.000 |
| LambdaRank              | 0.833 | 1.000 | 0.903 |    0.927 |      18.000 |

## Feature ablation

|                           |   R@1 |   R@5 |   MRR |   nDCG@5 |
|:--------------------------|------:|------:|------:|---------:|
| LambdaRank (all features) | 0.833 | 1.000 | 0.903 |    0.927 |
| LambdaRank - location     | 0.889 | 1.000 | 0.935 |    0.952 |
| LambdaRank - category     | 0.889 | 1.000 | 0.935 |    0.952 |
| LambdaRank - time         | 0.833 | 1.000 | 0.903 |    0.927 |
| LambdaRank - colour       | 1.000 | 1.000 | 1.000 |    1.000 |

## LambdaRank feature importance (gain share)

|                |   gain |
|:---------------|-------:|
| text_image_sim |  0.092 |
| tis_gap        |  0.000 |
| tis_rank       |  0.005 |
| category_dist  |  0.022 |
| location_dist  |  0.750 |
| time_gap_h     |  0.000 |
| colour_match   |  0.130 |


# exp5_classifier

> Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between predicted and true category (lower = near-miss errors).
> The hierarchy-aware model is saved and used by the app to label finder photos.

## Category classifier (test photos)

|                             |   accuracy |   top_level_acc |    hP |    hR |   hF1 |   mean_tree_dist |      n |
|:----------------------------|-----------:|----------------:|------:|------:|------:|-----------------:|-------:|
| Zero-shot CLIP (leaf names) |      0.250 |           0.792 | 0.521 | 0.521 | 0.521 |            1.917 | 24.000 |
| Naive Bayes                 |      0.708 |           0.875 | 0.792 | 0.792 | 0.792 |            0.833 | 24.000 |
| Decision tree               |      0.750 |           0.917 | 0.833 | 0.833 | 0.833 |            0.667 | 24.000 |
| Flat MLP (cross-entropy)    |      0.625 |           0.792 | 0.708 | 0.708 | 0.708 |            1.167 | 24.000 |
| Hierarchy-aware MLP         |      0.667 |           0.833 | 0.750 | 0.750 | 0.750 |            1.000 | 24.000 |


# exp6_verification

> SIMULATED: no impostor_answers.csv. Owners = stored answer with small slips; impostors = answers of look-alike items + generic guesses. Collect real answers before the viva.

## Owner check at configured threshold

|                            |   value |
|:---------------------------|--------:|
| threshold                  |   0.750 |
| TAR (real owners accepted) |   0.818 |
| FAR (impostors accepted)   |   0.000 |
| n_owner                    |  11.000 |
| n_impostor                 |  35.000 |

## Threshold sweep

|       |   TAR (real owners accepted) |   FAR (impostors accepted) |
|------:|-----------------------------:|---------------------------:|
| 0.500 |                        1.000 |                      0.057 |
| 0.550 |                        1.000 |                      0.000 |
| 0.600 |                        0.818 |                      0.000 |
| 0.650 |                        0.818 |                      0.000 |
| 0.700 |                        0.818 |                      0.000 |
| 0.750 |                        0.818 |                      0.000 |
| 0.800 |                        0.818 |                      0.000 |
| 0.850 |                        0.818 |                      0.000 |
| 0.900 |                        0.818 |                      0.000 |
| 0.950 |                        0.818 |                      0.000 |


# exp_dedup

> Pair precision/recall: a pair of posts is a duplicate if both show the same item.

## Duplicate finder posts (test items, 2 posts each)

|                                 |   pair_precision |   pair_recall |   pair_F1 |   ARI |
|:--------------------------------|-----------------:|--------------:|----------:|------:|
| K-means++ (K by silhouette = 5) |            0.600 |         1.000 |     0.750 | 0.718 |
| K-means++ (oracle K = 6)        |            0.714 |         0.833 |     0.769 | 0.744 |
