# exp1_retrieval

> Fine-tuned CLIP: not trained yet (run `python -m smartfind finetune --backbone clip`), skipped.
> Fine-tuned SigLIP: not trained yet (run `python -m smartfind finetune --backbone siglip`), skipped.
> Gallery = 29 test items (finder photo = first photo); queries = their owner descriptions.

## Text -> photo retrieval (test split)

|                          |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| Text-only (DBMS, MiniLM) | 0.759 | 0.983 | 0.874 |    0.900 |            0.725 |            0.854 |              0.694 |    58.000 |
| Zero-shot CLIP           | 0.793 | 1.000 | 0.894 |    0.921 |            0.750 |            0.875 |              0.750 |    58.000 |
| Zero-shot SigLIP         | 0.931 | 1.000 | 0.966 |    0.975 |            0.900 |            0.950 |              0.889 |    58.000 |
