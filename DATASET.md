# Collecting the SmartFind campus dataset

The code is done. The dataset is what decides your results, and only you can collect it.
Put everything in `data/raw/` (the two CSVs there are templates with one example row: **delete the
EXAMPLE01 rows** before you run anything).

## Target (handover section 6)

| What | How much |
|---|---|
| Items | 100–200 real campus items |
| Photos | 3–5 per item, each from a different angle, light and background (phone camera is fine) |
| Look-alike groups | **The most important part.** Several items of the same kind, e.g. 6 black bottles, 5 white chargers, 5 earphone cases, 4 blue backpacks. Borrow from friends. |
| Descriptions | 2–3 per item, written by **different people** who did not see your notes, in their own words, the way an owner would type it |
| Hidden detail | 1 per item: sticker text, scratch position, what is inside, keychain shape... something **not visible** in the first photo |

## Folder layout

```
data/raw/
  items.csv
  descriptions.csv
  photos/
    I001/  1.jpg 2.jpg 3.jpg 4.jpg     <- 1.jpg (first by name) = the finder's post
    I002/  ...
  private/
    I001.jpg                            <- optional close-up of the hidden detail
  impostor_answers.csv                  <- optional, for experiment 6
  privacy_boxes.csv                     <- optional, for the blur experiment
```

**Photo 1 is the finder's photo** that appears in the public listing. Take it like a finder would:
the item lying where it was found, the hidden detail NOT visible. Photos 2–5 are other views
(used as "owner has a photo" queries and for fine-tuning).

## items.csv

| column | required | example | notes |
|---|---|---|---|
| item_id | yes | I001 | must match the folder name in photos/ |
| title | no | black Milton bottle | |
| category | yes | Water bottles | a leaf of `data/taxonomy/categories.yaml` |
| location | yes | Library > Ground floor | a place and floor of `data/taxonomy/locations.yaml` |
| found_at | yes | 2026-11-03T14:30 | when the finder found it |
| group | yes for look-alikes | black_bottle | same value for all items of one look-alike group, blank otherwise |
| finder_note | recommended | found black steel bottle on reading table | what a finder would type; used by the text-only (DBMS) baseline |
| hidden_question | yes | What is written on the sticker? | |
| hidden_answer | yes | NASA | |
| private_photo | no | I001.jpg | file in private/ (default: private/<item_id>.jpg if it exists) |

## descriptions.csv (each row is one search query)

| column | required | notes |
|---|---|---|
| item_id | yes | |
| author | recommended | who wrote it (helps show descriptions came from different people) |
| description | yes | the owner's words. Don't copy the sticker text into every description; real owners forget details. |
| owner_location | recommended | where the owner *thinks* they lost it (can be wrong / nearby). If blank, a nearby location is simulated. |
| lost_at | recommended | when the owner thinks they lost it. If blank, it is simulated as 0.5–36 h before found_at. |
| category | no | the category the owner would pick. If blank, the true category is used. |

Ask the writers for `owner_location` and `lost_at` too: then the location/time features use real
data and you don't have to say "simulated" in the viva.

## The campus tree

`data/taxonomy/locations.yaml` is the RVCE campus map: campus > place > floor. Each building has a
ground floor and four floors above it; small single-storey places have only a ground floor and outdoor
places one "Open area". Add or rename places there if the map changes. The category tree is the one
from the handover.

## Optional files

**impostor_answers.csv** (experiment 6: verification). Show 5–10 classmates only the public
(blurred) listing photo and ask them to answer the hidden question as if they were the owner
(impostors). Also record real owners answering from memory.
```
item_id,answer,is_owner
I001,NASA,1
I001,a red sticker,0
```
Without this file, experiment 6 uses simulated answers and says so in its output.

**privacy_boxes.csv** (blur experiment). Take ~30 photos that include a face, an ID card or a
phone screen. Draw boxes (any tool, e.g. makesense.ai) and list them:
```
image,kind,x,y,w,h
photos/I050/1.jpg,face,120,40,80,95
photos/I051/1.jpg,id,200,150,300,190
```
kind = face | id | screen. Coordinates in pixels of the original image.

## Rules that keep your results honest

* The split is **by item** (`work/split.json`): all photos and descriptions of one item stay in
  one split. Items without a group are split 70/15/15. Each look-alike group of 4+ items puts
  **2 items in test** (so the test set really asks "which black bottle is yours?"), 1 in val if the
  group has 5+, and the rest in train as hard negatives. So the overall test share is a bit above 15%.
* Don't edit split.json by hand after you start reporting numbers.
* Run `python -m smartfind validate` after every collection session. It lists missing photos,
  short descriptions, groups that are too small, etc.
