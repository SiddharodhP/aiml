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
