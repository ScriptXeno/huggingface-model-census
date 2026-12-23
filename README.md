# Hugging Face model census

File formats and licences of every public model on Hugging Face, counted from a snapshot of 3,341,140 models taken on 18 December 2026.

Of the 2,627,170 models with weights, 603,630 (23.0%) include a pickle file and 376,527 (14.3%) come only as pickle. 1,501,298 (57.1%) state no licence.

## Files

| File | What it holds |
|---|---|
| `by-year.csv` | Models by upload year and file format, plus the groups with 1,000+ and 10,000+ downloads in 30 days |
| `licences.csv` | Models and 30-day downloads per licence tag, for all models and for the two popular groups |
| `no-licence-by-downloads.csv` | Models with no licence tag, by downloads in 30 days |
| `scan-summary.csv` | What each of Hugging Face's scanners said about the pickle files of 1,224 pickle-only models |
| `scripts/` | How the list was collected and counted |

In `by-year.csv`, each model is in exactly one of the format columns. "Any pickle" in the article is `only_pickle` plus `pickle_and_another_format`.

In `scan-summary.csv`, a model takes the worst verdict given to any of its pickle files. `popular` is all 624 pickle-only models with 10,000+ downloads in 30 days (5 no longer listed one), and `random` is 600 of the rest (8 no longer listed one). An "unsafe" verdict isn't proof of malware. Collected on 23 December 2026.

## What was left out

- Models with no weight files.
- 99,048 uploads made automatically by users of the BlockAssist project in 2025. Together they had 15 downloads in 30 days.

## Limits

- Formats come from file names. No model files were downloaded.
- `.pt`, `.pth`, `.ckpt`, `.pkl`, `.pickle` and `.joblib` count as pickle, and so do `.bin` files with the standard PyTorch weight names. Leftover training files such as `training_args.bin` don't.
- Hugging Face gives models older than March 2022 a 2 March 2022 date, so the 2022 row includes them.
- A licence counts as stated only when the model page has a licence tag. Some models without one explain their terms in the text or in a licence file.
- The scripts read our own saved snapshot and are here to show the rules, not as a one-command rerun.
- The list of models isn't included, to avoid publishing the names of small personal accounts.

The articles: https://scriptxeno.github.io/posts/are-hugging-face-models-safe/ (from 12 February 2027) and https://scriptxeno.github.io/posts/hugging-face-no-license/ (from 14 February 2027)

## Licence

Code MIT. Data CC BY 4.0: cite "ScriptXeno, Hugging Face model census, December 2026" and link one of the articles.
