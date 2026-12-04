# Ethos English foundation v1 — candidate corpus

Candidate-only dataset staged in the repository-local path explicitly requested by the maintainer. Normative record formats remain defined in `spec/brain/v1/`; run the reference validator with this directory as the dataset root.

Inventory: 10 sources, 10 documents, 225 paragraph/stanza-aligned examples, 1,710,575 normalized UTF-8 bytes.
Source splits: train 8, validation 1, test 1; example splits: train 168, validation 33, test 24.

The retained raw artifacts are exact UTF-8 files from pinned third-party GitHub mirrors of Project Gutenberg works. Hashes refer to those captured mirror bytes; they are not byte-verified against official Project Gutenberg downloads. Rights remain `review_required` and non-U.S. jurisdictional review is pending.

`reports/readiness.json` is absent because the official validator has not run. No exports are present. No training or model-state mutation was performed.

Run from the repository root:

```sh
python -m pip install -r tools/requirements.txt
python tools/validate_foundation.py ethos/brain/foundation/v1
```
