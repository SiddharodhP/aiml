# exp3_instance

> Queries = the owner's other photos of each test item (57); gallery = finder photos.
> LightGlue re-ranks the top 10 by DINOv2; 7.01 s per query on this machine.
> Use the inlier table to set retrieval.same_object_inliers in config.yaml.

## Photo query -> finder photo (test split)

|                                                            |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-----------------------------------------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| CLIP image-image (retrieval only)                          | 0.947 | 1.000 | 0.974 |    0.981 |            0.921 |            0.961 |              0.912 |    57.000 |
| + DINOv2                                                   | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |              1.000 |    57.000 |
| + DINOv2 + LightGlue re-rank                               | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |              1.000 |    57.000 |
| + DINOv2 (real photos only, 7 queries)                     | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |              1.000 |     7.000 |
| + DINOv2 + LightGlue re-rank (real photos only, 7 queries) | 1.000 | 1.000 | 1.000 |    1.000 |            1.000 |            1.000 |              1.000 |     7.000 |

## LightGlue inlier counts (top candidates)

|       |   same object |   different object |
|:------|--------------:|-------------------:|
| count |        57.000 |            513.000 |
| mean  |       375.404 |              8.133 |
| std   |       229.003 |              5.178 |
| min   |         2.000 |              0.000 |
| 25%   |       148.000 |              3.000 |
| 50%   |       445.000 |              8.000 |
| 75%   |       545.000 |             11.000 |
| max   |       799.000 |             33.000 |
