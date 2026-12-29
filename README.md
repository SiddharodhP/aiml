# SmartFind (AIML version)

Hierarchy-aware multimodal retrieval for campus lost-and-found. An owner types what they lost; a
finder uploads a photo. SmartFind matches words to photos (CLIP / SigLIP), confirms the exact
physical object (DINOv2 + LightGlue), ranks with a learned model (LightGBM LambdaRank) using
image, text, location, category and time, blurs private details, and asks the claimant a
hidden-detail question before handover.

## What is where

| Objective (handover §4) | Code | Result table |
|---|---|---|
| 1 Match owner words to finder photo | `smartfind/encoders.py` (CLIP/SigLIP dual encoder) | `exp1` |
| 2 Tell look-alikes apart | `encoders.py` (DINOv2), `keypoints.py` (DISK + LightGlue + RANSAC) | `exp3` |
| 3 Train on campus items | `finetune.py` (contrastive, hard negatives, last-N layers) | `exp2` |
| 4 Categories from photos | `classifier.py` (hierarchy-aware soft-label loss + baselines) | `exp5` |
| 5 Learn the ranking | `features.py`, `ranker.py` (LambdaRank vs LR vs hand-set vs cosine) | `exp4` |
| 6 Check the owner | `vlm.py` (SmolVLM writes the question), `verify.py` | `exp6` |
| 7 Baselines | text-only MiniLM (DBMS), zero-shot CLIP, Naive Bayes / decision tree, ablations | all |
| Privacy blur | `privacy.py` (YuNet faces, text regions, YOLO screens) | `blur` |
| Duplicate posts | `dedup.py` (K-means++, K by silhouette) | `dedup` |
| App | `pipeline.py` (flowchart), `api/main.py` (FastAPI), `ui/app.py` (Streamlit) | |
| Storage | `store.py`: local files by default, PostgreSQL + pgvector if `database.url` is set; `sql/aiml_extension.sql` | |

## Setup (already done on Siddharodh's laptop)

```bash
cd D:\aimlel\smartfind
python -m venv --system-site-packages .venv
.venv\Scripts\python -m pip install -r requirements.txt
```
The first run downloads about 2 GB of models from Hugging Face (CLIP, SigLIP, DINOv2, MiniLM, SmolVLM).
Every command below assumes you are in `D:\aimlel\smartfind` and use `.venv\Scripts\python`.

## 1. Try it on the synthetic demo data (smoke test)

```powershell
.venv\Scripts\python scripts\make_demo_data.py
$env:SMARTFIND_DATA_DIR="data/demo"; $env:SMARTFIND_WORK_DIR="work_demo"
.venv\Scripts\python -m smartfind all --no-captions
```
The demo items are drawn shapes. **Never report these numbers.** They only show the pipeline runs.
Close the terminal (or `Remove-Item Env:SMARTFIND_DATA_DIR, Env:SMARTFIND_WORK_DIR`) to switch back to real data.

## 1b. Sanity check on real photos (Wikimedia Commons)

```powershell
.venv\Scripts\python scripts\fetch_commons.py data/stock_candidates      # ~200 CC/PD photos + credits.csv
.venv\Scripts\python scripts\build_stock_demo.py data/stock_candidates data/stock_demo
$env:SMARTFIND_DATA_DIR="data/stock_demo"; $env:SMARTFIND_WORK_DIR="work_stock"
.venv\Scripts\python -m smartfind exp1      # also exp5, dedup, exp4 --no-captions, exp6, exp3
```
99 real objects (bags, bottles, calculators, caps, chargers, earbuds, headphones, keys, pencil cases,
camera batteries, phones, glasses, umbrellas, USB drives, wallets, watches), 11 look-alike groups
(6 white chargers, 6 black wallets, 7 USB drives, 5 black headphones, ...), item list and descriptions in
`scripts/stock_demo_items.csv`. Only 12 objects have a real second photo on Commons; the others use
augmented copies (`*_aug.jpg`), which make photo queries easy, so exp3 also reports "real photos only".
Photo authors and licences are in `data/stock_demo/CREDITS.csv` (cite them if you show the photos).

Measured (test split = 29 items, 58 descriptions):

| | R@1 | look-alike R@1 |
|---|---:|---:|
| Text only, MiniLM (DBMS baseline) | 0.76 | 0.73 |
| Zero-shot CLIP | 0.79 | 0.75 |
| Zero-shot SigLIP | 0.93 | 0.90 |
| Category classifier, hierarchy-aware (86 test photos) | acc 0.85, hF1 0.88 | |

Real second photo → finder photo (7 queries): DINOv2 R@1 1.00; LightGlue re-rank 1.00. A photo of the
*back* of an object (calculator back, other side of a cap) still has almost no keypoint matches, so
keypoints only confirm same-side views.

The object is cut out before keypoints are found (`cutout.py`, U2-Net small, about 1.3 s per photo).
Without this, keypoints match whatever is behind the object: a bottle photographed on the same blanket
as the owner's photo got 143 matches, nearly all on the blanket, and was wrongly labelled the same object.
With the cut-out it gets 15. Across 18 real second photos, different objects reach 75 matches at most,
and 7 of the 18 true pairs pass the threshold of 100, the same number as before. The DINOv2 embedding
still uses the whole photo, because cutting the object out there lowered R@1 on those 18 from 0.89 to 0.72.
Clear objects such as water bottles have few keypoints, so they rarely reach the threshold. They are
ranked by the DINOv2 and text score instead.

`config_stock.yaml` is config.yaml with
`retrieval_backbone: siglip` (and `same_object_inliers: 100`, from the inlier table above). The demo app
uses it:
```powershell
$env:SMARTFIND_CONFIG="config_stock.yaml"; $env:SMARTFIND_DATA_DIR="data/stock_demo"; $env:SMARTFIND_WORK_DIR="work_stock"
.venv\Scripts\python -m smartfind exp5; .venv\Scripts\python -m smartfind exp4 --no-captions
.venv\Scripts\python -m smartfind seed-app --no-captions
$env:SMARTFIND_CAPTIONS="0"; .venv\Scripts\python -m uvicorn api.main:app --port 8000   # then streamlit as below
```
With SigLIP the hierarchy-aware classifier's accuracy is 0.91.

Ranking, R@1 on the same test split (`results/exp4_ranking.md`, `results/exp4_ranking_clip.md`). Ties count
against the true item:

| | SigLIP | CLIP |
|---|---:|---:|
| Text-image similarity only | 0.93 | 0.79 |
| LambdaRank on the description alone | 0.93 | 0.79 |
| LambdaRank with simulated context | 0.95 | 1.00 |
| LambdaRank with simulated context, without the similarity tie-break | 0.81 | 1.00 |
| Hand-set weights with simulated context | 1.00 | 0.97 |
| Logistic regression with simulated context | 1.00 | 0.97 |

* "Simulated context" is built from the true item: its exact category, a noisy location and a time just
  before it was found. It is much better than a real owner will manage, so read those rows as an upper limit.
* On the description alone, LambdaRank adds nothing over text-image similarity, so a plain text search in
  the demo is effectively text-to-image.
* With SigLIP, LambdaRank kept only 1 tree after early stopping (CLIP: 8 trees) and a simple formula beat it.
  This set does not show that the learned ranker helps; test that on the campus data with real owner fields.

Do not report these as project results: the test gallery is small, the descriptions were written by one
person looking at the photos, locations/times are simulated. They show that the pipeline works on
real photos; the campus dataset is still needed.

## 2. Real data: the plan of work (handover §10)

| Week | Do | Command |
|---|---|---|
| 1 | Collect data as in [DATASET.md](DATASET.md); edit `data/taxonomy/locations.yaml` | `python -m smartfind validate` |
| 2 | Zero-shot retrieval + text-only baseline | `python -m smartfind exp1` |
| 3 | DINOv2 + LightGlue; duplicates | `python -m smartfind exp3`, `python -m smartfind dedup` |
| 4 | Fine-tuning (laptop: CLIP ~3 min, SigLIP ~16 min; Colab optional: `notebooks/colab_finetune.ipynb`); classifier | `python -m smartfind finetune`, `python -m smartfind exp2`, `python -m smartfind exp5`, then `exp1` again |
| 5 | LambdaRank + ablations | `python -m smartfind exp4` |
| 6 | Blur, verification, demo | `python -m smartfind blur`, `python -m smartfind exp6`, run the app |
| 7 | Collect tables | `python -m smartfind summary` → `work/results/SUMMARY.md` |

Each experiment writes `work/results/<name>.md` (tables ready for the report) and `.json`.

Order matters: run `exp5` (it saves the classifier the app and ranker use) before `exp4`;
run `exp4` (it saves `work/models/ranker.txt`) before the demo.

## 3. Run the app

```powershell
.venv\Scripts\python -m smartfind seed-app          # loads dataset finder photos as found posts (optional)
.venv\Scripts\python -m uvicorn api.main:app --port 8000   # terminal 1
.venv\Scripts\streamlit run ui/app.py               # terminal 2 -> http://localhost:8501
```
`$env:SMARTFIND_CAPTIONS="0"` before starting the API skips the VLM caption on upload (faster on CPU).

## Will it run on this laptop? (measured)

Measured on the dev laptop (i5-1335U, 16 GB RAM, Intel Iris Xe) with `scripts/benchmark.py` on a
150-item / 600-photo / 450-description dataset, the size of the planned real dataset. **CPU only:**
Iris Xe is not on PyTorch's supported list for Intel GPUs (XPU), and none of this needs a GPU.

| Stage | Time | Peak RAM |
|---|---:|---:|
| exp1 retrieval (MiniLM, CLIP, SigLIP) | 0.6–0.9 min | 1.9 GB |
| exp3 DINOv2 + LightGlue (150 photo queries × top 10) | 16 min | 2.4 GB |
| dedup, exp5 classifier, exp4 ranker, exp6 | 2.2 min total | 2.9 GB |
| Fine-tune CLIP, 10 epochs | 3.4 min | 3.7 GB |
| Fine-tune SigLIP, 10 epochs (1 epoch measured: 1.65 min) | ~16 min | 5.2 GB |
| exp2 (two CLIP trainings) | ~7 min | 3.7 GB |
| VLM captions, 150 finder photos (3.4 s each, cached once) | ~9 min | 4.0 GB |
| **Whole plan of work on real data** | **about 1 hour** | **≤ 5.2 GB** |

App on CPU (measured): text search ~2 s, search with an owner photo about 7 s (cut-out + LightGlue on the top 10; the first one after a restart about 35 s),
finder upload ~2.5 s (+3–4 s caption, +3–20 s if the VLM writes the owner question). Loading the models
when the API starts takes 15–90 s (longer on the very first run).

So everything, including SigLIP fine-tuning, is feasible on this laptop; Colab is optional (faster).
Close heavy browser tabs before fine-tuning SigLIP: 5.2 GB is needed and only ~5.6 GB was free with
the usual apps open. Plug in the charger (CPU throttles on battery).

## PostgreSQL + pgvector (optional, reuses the DBMS schema)

pgvector is **not installed** in PostgreSQL 17 on this laptop. To use it:
1. Install pgvector for Windows (build with Visual Studio "x64 Native Tools" per the pgvector README, or
   use the Docker image `pgvector/pgvector:pg17`).
2. `createdb smartfind`, then run `D:\DBMS\SmartFind_DBMS_Schema.sql` in it.
3. Set `database.url` in `config.yaml`, e.g. `postgresql://postgres:<password>@localhost:5432/smartfind`.
   The app runs `sql/aiml_extension.sql` and fills the category/location tables from the YAML trees itself.

The pgvector store (`store.PgStore`) was written against the DBMS schema but **has not been run**
(no pgvector here). Test it once before the demo; the local store is the tested default.

## Design notes for the viva

* **Split by item**, look-alike groups spread across train/val/test (`dataset.make_split`).
* **Look-alike metrics**: every retrieval table also reports results on look-alike queries only
  and *within-group R@1*: the rank among only the items of the same group (pure "which black bottle?").
* **Ranker training split**: if the encoder was fine-tuned on the train split, its train-split
  similarities are optimistic, so `exp4` trains LambdaRank on the val split instead
  (`--ranker-train` to override). It says which in the results.
* **Simulated fields** are labelled in the output: owner location (when `owner_location` is blank),
  lost time (when `lost_at` is blank), and verification answers (when `impostor_answers.csv` is missing).
* **Owner check** (`verify.py`): an answer passes by spelling (every key word of the stored answer
  present, small slips allowed, so "red" alone fails for "white and red") or by meaning (a small
  entailment model, `models.nli`, reads answer and stored answer with the question, so "kitten sticker
  on top" passes for "a sticker of a cat on the cap" and "dog sticker" fails). An answer listing several
  alternatives ("red blue green black") is penalised: each extra word close to a key word halves the
  score, apart from one replacement per key word left out; unrelated extra words beyond the first cost
  20% each. Answers over 12 words are rejected and an item locks after 3 wrong claims. On the simulated
  exp6 set (stock demo, now with half answers), impostors accepted fell from 12.1% to 0.6% and owners
  accepted rose from 95.7% to 97.8%. Still a limit: an owner who adds a near-synonym ("a picture of a
  kitty") can be penalised as a competing guess.
* **Privacy**: blurring is currently **off** in `config.yaml` (`privacy:` flags) because the text detector
  also blurred keypads and labels; `blur_private` and the `blur` experiment still work. Embeddings and the
  owner question come from the original photo, kept in `work/app/images/private/`; only the public copy is
  served (`GET /image/{id}`), and the API never returns the hidden answer.
* **Fine-detail threshold**: `retrieval.same_object_inliers` (default 40). Set it from the inlier
  table in `exp3` results (same-object vs different-object inlier counts).
* SuperPoint: kornia bundles DISK + LightGlue. For SuperPoint + LightGlue install
  `pip install git+https://github.com/cvg/LightGlue` and swap the extractor in `keypoints.py`.
