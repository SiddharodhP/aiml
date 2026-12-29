# SmartFind AIML: complete project guide

This guide explains the whole project in simple words: what problem it solves, how it works, how
the parts talk to each other, what every AI model does, what every file does, the results, the
problems found and fixed along the way, how to run it, and what is still left. It is meant to be
read on its own, without opening the code.

---

## 1. The problem and the idea

On a college campus, people lose things every day: bottles, chargers, ID cards, earphones,
calculators. Today this is handled with notice boards, WhatsApp groups or a lost-property cupboard.
That fails for three reasons:

1. The owner and the finder describe the same thing in different words ("black Milton bottle" vs
   "dark steel flask").
2. Many items look alike (six black bottles, five white chargers), so a match by description alone
   often picks the wrong one.
3. Anyone can claim an item by saying "that's mine".

**SmartFind** fixes these with AI:

* The **finder** uploads a photo of what they found and where they found it.
* The **owner** types what they lost (and can add an old photo of it).
* SmartFind **matches words to photos** by meaning, **tells look-alikes apart** by fine details,
  **ranks** the results using photo, text, category, location and time, and finally asks the
  claimant a **hidden-detail question** that only the real owner can answer before handover.

There is an earlier **DBMS version** of SmartFind (PostgreSQL, in `D:\DBMS`) that matched by
text only. The AIML version adds the image understanding and learning parts, and uses the DBMS
version's text matching as its baseline to beat.

---

## 2. How it works, step by step

### 2.1 Finder uploads an item

1. The finder chooses a photo, the place (for example "Library > First floor") and the time.
   They can also add a close-up of a hidden detail and their own question and answer.
2. The photo is saved three times: a **public copy** (what everyone sees), the **original**
   (kept private, used for the fine-detail check) and the **hidden-detail close-up** (private,
   used for the owner question).
3. **SigLIP** turns the photo into a list of 768 numbers (an *embedding*) that captures what the
   photo shows. **DINOv2** makes a second embedding that captures how it looks.
4. A small trained network (**category classifier**) guesses the category, for example
   "Bags > Backpacks".
5. If the finder did not write an owner question, **SmolVLM** (a small vision-language model)
   looks at the close-up and writes one, for example "What is written on the sticker?".
6. The background of the photo is cut out (**U2-Net**) and up to 1,024 tiny detail points are
   found (**DISK**) and saved, so later searches are faster.
7. SmartFind warns if this photo looks like an item that is already saved (possible duplicate).
8. The item is saved with an ID like `F0105`.

### 2.2 Owner searches

1. The owner types a description ("blue steel bottle with a dent near the cap"), and can add the
   category, place, time and an old photo.
2. **SigLIP** turns the description into an embedding. Because SigLIP was trained on millions of
   photo-caption pairs, a sentence and a matching photo get similar numbers even when no word
   is shared.
3. The 50 photos most similar to the description are **shortlisted**.
4. For each of the 50, SmartFind computes **clues**: text-photo similarity, finder-note
   similarity (**MiniLM**), category distance, location distance, time gap and colour match.
5. The **ranker (LightGBM LambdaRank)** combines the clues into one score and orders the list.
6. If the owner added a photo:
   * the **DINOv2** look-alike score is added to the ranker's score;
   * the top 10 get the **fine-detail check**: background cut out, detail points matched with
     **LightGlue**, and a geometry test (RANSAC) keeps only matches that fit one real object.
     100 or more such matches means "same physical object", and those items move to the top.
7. The results are shown as cards with the public photo, place and time.

### 2.3 Owner claims an item

1. The owner presses "This is mine" and sees the hidden question.
2. They type an answer. The **owner check** scores it two ways and keeps the better one:
   * **Spelling:** every key word of the stored answer must be present, with small typos
     allowed. So "red" alone does not pass for "white and red".
   * **Meaning:** a small entailment model (**DeBERTa NLI**) reads question + answer and decides
     whether it says the same thing as the stored answer. So "kitten sticker on top" passes for
     "a sticker of a cat on the cap", and "dog sticker" fails.
3. Answers that list several guesses ("red blue green black") are penalised; answers over 12
   words are rejected.
4. A pass marks the item **returned**. A fail is recorded. After 3 wrong answers the item is
   **locked** and the claimant is told to go to the admin office.
5. The stored answer is never sent to the browser.

---

## 3. Architecture: the parts and how they talk

```
 Browser
   |   (Streamlit live connection)
 Web page  ............ ui/app.py, port 8501   (only screens; no AI here)
   |   (HTTP requests: form fields + photos in, JSON out)
 API server ........... api/main.py, port 8000 (FastAPI)
   |   (plain Python function calls, same program)
 SmartFind engine ..... smartfind/pipeline.py  (all models live here, in memory)
   |   (reads/writes files)
 Saved data ........... work_stock/app/: found.json, claims.json, embeddings.npz, images/
```

* The **web page** draws the screens and forwards requests to the API.
* The **API** has six endpoints:

| Endpoint | Used for |
|---|---|
| `GET /taxonomy` | lists of categories and campus places for the dropdowns |
| `POST /found` | finder uploads an item |
| `POST /search` | owner searches |
| `GET /image/{id}` | sends the **public** photo only |
| `GET /claim/{id}` | sends the hidden question |
| `POST /claim/{id}` | checks the answer |

* The **engine** loads all models once (on the API's first request) and keeps them in memory.
  That is why the first action after starting is slow (up to a minute) and later ones are fast.
* **Storage** is plain files by default. The code can also use **PostgreSQL + pgvector**
  (`database.url` in the config; table definitions in `sql/aiml_extension.sql`), built on the
  DBMS version's schema. That path is written but has not been run yet.
* **Training happens offline.** The experiments (`python -m smartfind exp1` … `exp6`) measure
  each part and train the ranker and the category classifier; the trained files go to
  `work_stock/models/`, and the API loads them at start.

---

## 4. The AI models and exactly what each does

| Model | Size | When | What it does |
|---|---|---|---|
| **SigLIP** base (Google) | ~800 MB | every upload and search | Turns photos and sentences into 768 numbers each, so that a photo and a sentence describing it end up close. This is how words find photos. |
| **CLIP** ViT-B/32 (OpenAI) | ~600 MB | experiments | The older text-photo model, compared against SigLIP. SigLIP won, so the app uses SigLIP. |
| **DINOv2**-small (Meta) | ~90 MB | uploads; searches with a photo | Turns a photo into numbers based only on its look (shape, texture, colours). Two photos of the same object score high. Also used for the duplicate warning (similarity 0.85 or more). |
| **U2-Net** small | 4.6 MB | before the fine-detail check | Finds the main object and greys out the background, so a shared table or blanket cannot count as a match. |
| **DISK** | ~4 MB | before the fine-detail check | Finds up to 1,024 distinctive points (corners, letters, scratches, sticker edges) and describes each. |
| **LightGlue** | ~45 MB | searches with a photo (top 10) | Pairs the points of two photos. A RANSAC geometry test keeps only pairs that fit one real object seen from two angles. |
| **MiniLM** (sentence-transformers) | ~90 MB | searches and claims | Compares the meaning of short texts: owner description vs finder note, owner answer vs stored answer. It is also the text-only baseline (the DBMS version's method). |
| **DeBERTa-v3-xsmall NLI** | ~280 MB | claims | Decides whether one sentence means another (entailment) or contradicts it. Used to accept the same detail said in other words. |
| **SmolVLM**-256M | ~500 MB | uploads without an owner question | Small vision-language model: reads text on the item, or writes a question and answer about a visible detail. Can also write captions (off in the demo, for speed). |
| **Category classifier** (trained here) | tiny | every upload | Small neural network on SigLIP/CLIP + DINOv2 numbers that picks a category. Trained so a near miss (power bank vs charger) costs less than a far miss (jacket). |
| **Ranker: LightGBM LambdaRank** (trained here) | tiny | every search | Orders the shortlist using all clues. See section 5. |
| Blur models: YuNet faces, text-region finder, YOLOv8n screens | small | **off** | Would blur faces, ID cards and screens in public photos. Turned off because the text finder also blurred keypads and labels. |

The **colour clue** is not a separate model: SigLIP compares each photo with "a photo of a red
object", "a photo of a blue object" and so on, and stores the colour probabilities.

---

## 5. LightGBM LambdaRank in simple words

**What it must do:** after the shortlist, each item has several clues (text-photo similarity, its
rank, the gap to the best item, finder-note similarity, category distance, location distance, time
gap, colour match). Something must turn these into one score and an order.

**LightGBM** builds many small **decision trees** one after another. Each tree asks a few
questions ("Is the category distance more than 1? Is the time gap over 48 hours?") and gives a
number. Every new tree is built to fix the mistakes of the previous trees (*gradient boosting*).
An item's score is the sum of all trees.

**LambdaRank** is the training rule. It does not care whether a score is exactly right, only
whether the **order** is right, and it cares most about the **top** of the list: putting the right
item 1st instead of 3rd matters much more than swapping items 30 and 31. Quality is measured with
**NDCG@5** (how good the top 5 are).

**Training:** experiment 4 builds training searches from the item descriptions, where the right
item is known, trains on the training split, stops early when the validation split stops
improving, and saves `work_stock/models/ranker.txt`.

**Honest note:** on the stock demo the ranker stopped after **1 tree**, so it barely improves on
SigLIP's similarity alone (right item first 94.8% vs 93.1%). Location, category and time are
**simulated** in the demo, so their real value can only be shown with real campus data. If the
owner adds a photo, the DINOv2 score is added to the ranker's score with equal weight.

---

## 6. Hierarchy (trees) and the RVCE campus map

Two things are organised as trees, and the **number of steps between two nodes** (tree distance)
is used as a clue and as a training signal. That is the "hierarchy-aware" part of the title.

* **Categories** (`data/taxonomy/categories.yaml`), for example
  `Electronics > Chargers & cables`. "Power banks" is 2 steps from "Chargers & cables" (same
  parent) but 4 steps from "Jackets & hoodies".
* **Campus places** (`data/taxonomy/locations.yaml`) follow the **RVCE campus map**:
  campus > place > floor, 31 places and 107 choices.
  * 19 buildings have a ground floor and four floors above: Admin Block, Design Thinking Huddle,
    Mechanical, Civil, EEE, ECE, CSE, Health Centre, PE & Sports, IEM Auditorium, Kriyakalpa,
    RV University, Chem Engg & Physics, Telecommunication, Library, ISE and Aerospace,
    Mathematics, Krishna Hostel, Cauvery Boys Hostel.
  * Small single-storey places have a ground floor only: Thoda Aur Canteen, Mingos Canteen,
    Kotak Mahindra Bank, Temple, Security Cabin, Green House.
  * Outdoor places have one "Open area": Main Entrance, Parking, Football & Cricket Ground,
    Biotech Quadrangle, Founder Statue, Gardens.
  * Distance: same floor 0, other floor of the same building 2, another place 4.

---

## 7. Data used

| Folder | What it is |
|---|---|
| `data/stock_demo` | **Main demo set**: 99 everyday items with real photos from Wikimedia Commons (free licences; authors in `CREDITS.csv`), 291 photos including slightly changed copies (`*_aug.jpg`), 2 descriptions per item, hidden question and answer per item. Places and times were assigned for the demo. |
| `data/demo`, `data/demo_large` | Synthetic drawings, only to test that the code runs and to time it at full dataset size (150 items, 600 photos). Their numbers are never reported. |
| `data/raw` | Empty template for the **real campus dataset** (one example row each), to be collected. See `DATASET.md`. |
| `data/taxonomy` | The category tree and the RVCE campus tree. |

The items are split by **item** (70% train, 15% validation, 15% test), so no photo of a test item
is ever seen in training.

---

## 8. Results (stock demo, test split)

All numbers are from `work_stock/results/`. **R@1** = how often the right item is first.
**Look-alike R@1** = the same, counting only items that have look-alikes.

**Words to photo (exp1):**

| Method | R@1 | Look-alike R@1 |
|---|---|---|
| Text only, MiniLM (DBMS version) | 0.76 | 0.73 |
| Zero-shot CLIP | 0.79 | 0.75 |
| **Zero-shot SigLIP (used by the app)** | **0.93** | **0.90** |

**Photo to photo, telling look-alikes apart (exp3):** DINOv2 R@1 1.00 on 57 photo queries; on the
7 real second photos, DINOv2 1.00 and DINOv2 + LightGlue 1.00. Different objects reach at most
33 matching points, the same object usually several hundred.

**Ranking (exp4):** see section 5. Cosine only 0.931, LambdaRank as the app ranks 0.948,
hand-set weights and logistic regression 1.00 with the simulated context.

**Category from photo (exp5, 86 test photos):**

| Method | Accuracy | Hierarchical F1 |
|---|---|---|
| Decision tree | 0.34 | 0.44 |
| Naive Bayes | 0.65 | 0.71 |
| Zero-shot CLIP | 0.87 | 0.89 |
| Flat MLP | 0.93 | 0.93 |
| Hierarchy-aware MLP (used by the app) | 0.91 | 0.91 |

On this small set the flat model was slightly better; the hierarchy-aware one makes milder
mistakes in principle, which needs the real dataset to confirm.

**Owner check (exp6, simulated answers):** real owners accepted 97.8%, impostors accepted 0.6%
(the old check: 95.7% and 12.1%).

**Duplicate posts (dedup):** K-means++ with K chosen by silhouette found duplicate pairs with
F1 0.77 (0.84 if the true K is known).

**Speed on this laptop (i5, 16 GB, no GPU):** text search ~2 s, search with a photo ~7 s, upload
~4 s, first action after starting ~35–60 s. The whole experiment plan on a real-size dataset takes
about an hour and stays under 5.2 GB of RAM, so the project is feasible without a GPU (except
fine-tuning, which uses the Colab notebook).

---

## 9. Work completed, in order

1. Read the handover document and built the full project structure, configuration and command
   line (`python -m smartfind ...`).
2. Wrote the dataset loader and validator, the item-level train/validation/test split, and the
   category and campus trees with tree distance.
3. Built the text-photo encoders (CLIP and SigLIP), the DINOv2 look-alike descriptor, and the
   embedding cache.
4. Built the fine-detail check (DISK + LightGlue + RANSAC) with a disk cache of detail points.
5. Built the ranking features, the hand-set baseline, logistic regression and LightGBM
   LambdaRank, with ablations (removing one clue at a time) and feature importance.
6. Built the hierarchy-aware category classifier and its baselines (zero-shot, Naive Bayes,
   decision tree, flat MLP).
7. Built contrastive fine-tuning with hard negatives (`finetune.py`) and a Colab notebook for GPU.
8. Built the owner check, the VLM owner-question writer, the 3-strike lock, privacy blurring and
   duplicate detection.
9. Built the app: engine (`pipeline.py`), FastAPI server and Streamlit page, local file store and
   the PostgreSQL + pgvector store.
10. Wrote all six experiments with result tables, a feasibility benchmark and unit tests.
11. Tested on synthetic data, then built the real-photo demo from 99 Wikimedia Commons items.
12. Turned blurring off after it blurred keypads and labels.
13. Redesigned the web page (two panels, result cards, claim dialog, campus colours and fonts).
14. Found and fixed a scoring bug: ties between equal scores were counted in the system's favour,
    which made the ranker look perfect (1.00). Corrected to 0.948, and the app now breaks ties
    by text-photo similarity.
15. Found and fixed a false "same object" match: in a test with one bottle photographed in
    different places, detail points matched the **blanket** behind the bottle. Added the
    background cut-out; the wrong match fell from 143 points to 15, and the correct no-sticker
    photo now ranks first. Checked that the stock results did not get worse.
16. Rebuilt the owner check so half answers fail and other words for the same detail pass
    (impostors accepted fell from 12.1% to 0.6%), and so words repeated from the question
    ("the tags are white and red") are not treated as extra guesses.
17. Replaced the template campus places with the RVCE map (ground + 4 floors per building), moved
    all saved items to the new places and retrained the ranker.

---

## 10. Every file and what it does

### Top level

| File | What it does |
|---|---|
| `README.md` | Technical overview, setup, commands, results tables, design notes. |
| `PROJECT_GUIDE.md` | This guide. |
| `DATASET.md` | How to collect the real campus dataset (columns, photos, rules). |
| `TODO_FOR_YOU.md` | Tasks that need a person: collect data, real answers, report. |
| `config.yaml` | All settings: model names, shortlist size, thresholds, ranker, privacy, database. |
| `config_stock.yaml` | Same settings for the stock demo (SigLIP, same-object threshold 100). |
| `requirements.txt` | Python packages to install. |
| `.streamlit/config.toml` | Web page theme: colours and fonts. |

### `smartfind/` (the engine)

| File | What it does |
|---|---|
| `__init__.py` | Package start; sets a download setting needed on this laptop. |
| `__main__.py` | Command line: `validate`, `finetune`, `exp1`–`exp6`, `blur`, `dedup`, `all`, `summary`, `seed-app`. |
| `config.py` | Reads the YAML config and environment variables (`SMARTFIND_CONFIG`, `SMARTFIND_DATA_DIR`, `SMARTFIND_WORK_DIR`). |
| `taxonomy.py` | Category and campus trees: loading, finding a place by name, tree distance. |
| `dataset.py` | Loads `items.csv`, `descriptions.csv` and photos, checks them, makes the item-level split. |
| `encoders.py` | SigLIP/CLIP (text and photo embeddings), DINOv2 (look embedding), MiniLM (text), embedding cache. |
| `cutout.py` | U2-Net small: cuts the object out of a photo before the fine-detail check. |
| `keypoints.py` | DISK detail points + LightGlue matching + RANSAC; counts matching points; caches points on disk. |
| `gallery.py` | Holds all found items with their embeddings, captions, categories, places and times for searching. |
| `features.py` | Computes the ranking clues for each (search, item) pair; simulates owner place/time when missing. |
| `ranker.py` | Hand-set scorer, logistic regression and LightGBM LambdaRank; tie-break; save/load. |
| `classifier.py` | Category classifier (hierarchy-aware and flat MLP) and baselines. |
| `finetune.py` | Contrastive fine-tuning of CLIP/SigLIP with hard negatives (needs a GPU; see notebook). |
| `metrics.py` | R@1, R@5, MRR, nDCG@5, hierarchical precision/recall/F1, owner-check rates. |
| `verify.py` | Owner check: spelling match, meaning match (NLI), guess penalties, limits. |
| `vlm.py` | SmolVLM: captions and the owner question from the hidden-detail photo. |
| `privacy.py` | Face, text and screen blurring (currently switched off). |
| `dedup.py` | Duplicate posts: online warning and K-means++ clustering experiment. |
| `store.py` | Saving items and claims: local files, or PostgreSQL + pgvector. |
| `pipeline.py` | The engine itself: upload, search and claim, joining all the parts above. |
| `experiments.py` | The six experiments plus blur and dedup; writes tables to `results/`. |

### Other folders

| File | What it does |
|---|---|
| `api/main.py` | FastAPI server with the six endpoints. |
| `ui/app.py` | Streamlit web page: "I lost something" and "I found something" panels, results, claim dialog. |
| `sql/aiml_extension.sql` | Extra PostgreSQL tables/columns for embeddings, captions and claims, on top of the DBMS schema. |
| `tests/test_core.py` | 12 quick automatic checks (tree distance, metrics, ties, owner check, cut-out). |
| `scripts/make_demo_data.py` | Draws the synthetic demo dataset. |
| `scripts/fetch_commons.py` | Downloads freely licensed photos from Wikimedia Commons with credits. |
| `scripts/build_stock_demo.py` | Builds `data/stock_demo` from those photos. |
| `scripts/stock_demo_items.csv` | The list of 99 stock items, descriptions and hidden details. |
| `scripts/benchmark.py` | Times every stage and measures RAM on this laptop. |
| `notebooks/colab_finetune.ipynb` | Runs fine-tuning on a free Colab GPU. |

### Generated folders (`work_stock/`)

| Folder | What it holds |
|---|---|
| `app/` | The live app's saved items (`found.json`), claims (`claims.json`), embeddings and photos. |
| `cache/` | Saved embeddings and detail points, so nothing is computed twice. |
| `models/` | Trained ranker and category classifier, face-detector file. |
| `results/` | Every experiment's tables (`.md`) and raw numbers (`.json`). |

---

## 11. How to run it

```powershell
cd D:\aimlel\smartfind
$env:SMARTFIND_CONFIG="config_stock.yaml"; $env:SMARTFIND_DATA_DIR="data/stock_demo"
$env:SMARTFIND_WORK_DIR="work_stock"; $env:SMARTFIND_CAPTIONS="0"
.venv\Scripts\python -m uvicorn api.main:app --port 8000
```
In a second window:
```powershell
cd D:\aimlel\smartfind
.venv\Scripts\streamlit run ui/app.py --server.port 8501
```
Open http://localhost:8501.

Run an experiment (same environment variables): `.venv\Scripts\python -m smartfind exp1`.
Run the tests: `.venv\Scripts\python -m pytest tests -q`.

**Demo script:**
1. Found side: upload a photo, pick a place such as "Library > First floor", save.
2. Lost side: type a description in your own words, search; the item should appear on top.
3. Add a photo of the same object from another angle; it shows "Same object as your photo"
   when enough detail points match.
4. Press "This is mine", answer the hidden question correctly once and wrongly once.

---

## 12. Demonstration script (about 12 minutes)

The idea: tell a short story (a lost item on campus), let ma'am take part, and show one
"surprise" in every step. Every step below was checked on this laptop with the stock demo data.

### Before ma'am arrives (10 minutes earlier)

* Close Chrome tabs, Steam and other heavy apps (the laptop has 16 GB and the models need ~5 GB).
* Start both windows from section 11 and open http://localhost:8501.
* **Do one warm-up search** with a photo. The first search after starting takes 35–60 seconds
  while the models load; after that, text searches take ~2 s and photo searches ~7 s.
* Keep these ready in a folder: `data\stock_demo\photos\S002\2.jpg` (a second photo of the grey
  backpack) and one photo you take on your phone of a real object (pen, bottle, calculator).
* Keep `PROJECT_GUIDE.md` and `work_stock\results\exp1_retrieval.md` open in another window.

### Step 1: the problem (30 seconds, no screen)

Say: "When something is lost on campus, the owner and the finder describe it in different words,
many things look alike, and anyone can claim an item. SmartFind solves all three with AI."

### Step 2: ma'am hands in an item ("I found something" tab, 2 minutes)

1. Ask ma'am for an object from her desk (a pen, a bottle, a pen drive) and take its photo, or
   use the phone photo you prepared.
2. Open the **I found something** tab, upload the photo, choose a place from the list (show her
   that the list is the **RVCE map**: Admin Block, CSE Dept, Library, Krishna Hostel, each with
   ground + 4 floors), set the time.
3. Under **Owner check**, write a question about something the photo does not show (for example
   "What is written on the cap?") and its answer.
4. Press **Save found item**.

**Surprise:** it shows "Saved as F01xx" and **"Category the AI picked"**, without anyone typing
the category. Say: "A small network trained on SigLIP and DINOv2 features picks the category from
the photo; on the test photos it is right 91% of the time."

### Step 3: ma'am searches in her own words ("I lost something" tab, 2 minutes)

1. Open **I lost something** and ask ma'am to **type the description herself**, any way she likes.
2. Press **Find my item**. Her item should come up as **Closest match**.

**Surprise:** she did not use the words the finder used. Say: "SigLIP turns the sentence and every
photo into 768 numbers; matching meaning, not words. It puts the right photo first 93% of the
time, against 76% for the old text-only DBMS version."

### Step 4: words to photo on the demo data (1 minute)

Type: `lost my big blue hiking bag with lots of black straps and buckles` and search.
The blue hiking backpack (Library, Ground floor) comes first.

### Step 5: look-alikes (1 minute)

Press the example button **black wallet with a blue stripe**. Say: "The dataset has six black
wallets on purpose." The closest match is the **black and blue wallet**, then the other black
wallets below it. Say: "On look-alike items it is still right 90% of the time."

### Step 6: where and when (1 minute)

Open **Add where, when or a photo** and show the place list again. Say: "Places are a tree: same
floor = 0 steps, another floor of the same building = 2, another building = 4. The ranker
(LightGBM LambdaRank) uses that distance, the category distance, the time gap and the colour as
clues to order the results."

### Step 7: same physical object from a photo (2 minutes, the big moment)

1. Type `grey backpack`, open **Add where, when or a photo**, upload
   `data\stock_demo\photos\S002\2.jpg` (a different photo of the grey backpack).
2. Press **Find my item** (about 7 seconds: use the time to explain the next sentence).

**Surprise:** the closest match shows green text: **"Same object as your photo (684 points
match)"**; the next result has only about 12. Say: "DINOv2 compares the overall look; then
LightGlue matches tiny points like stitching and logos between the two photos, and a geometry
check keeps only matches that fit one real object. Hundreds of matches means the same physical
bag, not just a similar one."

**Story to tell here:** "During testing, a bottle photographed on the same blanket was wrongly
called the same object because the points matched the blanket's pattern. So the system now cuts
the object out of the background first; the wrong match fell from 143 points to 15."

### Step 8: proving ownership (2 minutes, end with this)

1. Search `lost my big blue hiking bag with lots of black straps and buckles` again and press
   **This is mine** on the blue backpack.
2. Question shown: "What colour are the tags hanging from the top?"
3. Type `red white blue green` → **does not match** (listing guesses is penalised).
4. Type `red` → **does not match** (half the answer is not enough).
5. Type `the tags are white and red` → **"Answer matched. Collect your item…"**

Say: "The answer is checked by spelling and by meaning: a small language model accepts the same
detail in other words, like 'kitten sticker' for 'cat sticker', but not a different detail. After
3 wrong answers the item locks, and the real answer never leaves the server. On the test set it
accepts 97.8% of real owners and 0.6% of impostors."

**Careful:** two wrong answers only; a third locks the item. After the correct answer the backpack
is marked returned and disappears from searches, so do this step **last**. To rehearse first, use
the **black and blue wallet** instead (question "What colour is the stripe?", answer `blue`;
`navy blue` also passes, `black` fails).

### Step 9: how it is built and how well it works (1–2 minutes)

Show section 3 (the four layers) and section 8 (results) of this guide, or
`work_stock\results\exp1_retrieval.md`. Close with the limits (section 13): the real campus
dataset is the next step, and fine-tuning needs a GPU.

### If something goes wrong

* **"The SmartFind server is not answering"**: the API window was closed; start it again
  (section 11) and wait for the first search.
* **A search is slow**: the first one after starting is always slow; keep talking.
* **The laptop freezes or shows a memory error**: close Chrome and other apps, start again.

---

## 13. Limits and what is left

* **Real campus dataset not collected yet.** All numbers are on stock photos with written
  descriptions and simulated places and times. The real dataset (look-alike groups, descriptions
  by different classmates, real places and times) is the most important next step
  (`DATASET.md`).
* **Fine-tuning (exp2) not run**: it needs a GPU (Colab notebook ready).
* **PostgreSQL + pgvector** store written but not run (pgvector is not installed).
* **Owner check** tested on simulated answers only; collect real owner and impostor answers.
* **Clear objects** (water bottles) have few detail points, so they rarely get the
  "same object" label; they are ranked by look and text instead.
* **Fine details are not "understood"**: the system cannot reason "this one has no sticker";
  a small sticker is only a small difference to it.
* **Blurring** is off; it needs a better text detector before it can be turned back on.

---

## 14. Questions you may be asked

**Why SigLIP and not CLIP?** On the same test, SigLIP put the right photo first 93% of the time,
CLIP 79%, and text-only matching 76%.

**Why two image models (SigLIP and DINOv2)?** SigLIP understands *what* is in the photo (good
for matching words). DINOv2 captures *how it looks* (good for photo-to-photo and look-alikes).

**Why LightGlue if DINOv2 already compares photos?** DINOv2 says "these look similar"; LightGlue
checks that the same scratches, letters and sticker edges are in the same arrangement, which is
evidence of the *same physical object*, not just a similar one.

**Why cut out the background?** Without it, two photos taken on the same blanket matched on the
blanket's pattern, and a wrong item was labelled "same object".

**What does "hierarchy-aware" mean?** Categories and places are trees; mistakes are measured in
tree steps, so a near miss (same parent) counts less than a far miss. This is used in the
classifier's training and as ranking clues.

**What is LambdaRank?** A learning-to-rank method: many small decision trees whose training
focuses on getting the top of the list in the right order (section 5).

**How do you stop false claims?** Hidden question from a private close-up; answer checked by
spelling and by meaning; guess lists penalised; 3 wrong answers lock the item; the answer is never
sent to the browser.

**How do you know results are fair?** The split is by item, ties count against the system, and
look-alike items are reported separately.

**Does it run without a GPU?** Yes. Everything runs on the laptop CPU; only fine-tuning uses
Colab.

---

## 15. Glossary

| Word | Meaning |
|---|---|
| Embedding | A list of numbers that represents a photo or sentence; similar meaning = similar numbers. |
| Cosine similarity | How close two embeddings are (1 = same direction). |
| Zero-shot | Using a pre-trained model without training it on our data. |
| Fine-tuning | Training a pre-trained model a little more on our own data. |
| Hard negatives | Look-alike items put together during training so the model learns small differences. |
| Keypoints | Small distinctive spots in a photo (corners, letters, scratches). |
| Inliers | Keypoint matches that pass the geometry test. |
| RANSAC | A method that finds the matches consistent with one real object and drops the rest. |
| R@1 / R@5 | Share of searches where the right item is in the top 1 / top 5. |
| MRR | Average of 1 / (position of the right item). |
| nDCG@5 | Quality of the top 5, giving more weight to higher positions. |
| Hierarchical F1 | Classification score that gives partial credit for near-miss categories. |
| NLI / entailment | Deciding whether one sentence means (entails) another. |
| TAR / FAR | Share of real owners accepted / share of impostors accepted. |
| K-means++ | Clustering method; used to group duplicate posts. |
| Silhouette score | Measures how well-separated clusters are; used to choose K. |
