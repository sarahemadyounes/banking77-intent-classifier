# Clean installation and execution check

A fresh copy of the project source ZIP was extracted into an empty folder on Windows. Python 3.12.14 ran from a new virtual environment without shared site packages. The CPU PyTorch package and the project requirements were installed before the check. The verification environment also installed `ipykernel` and `nbclient` to execute the notebook.

| Check | Result |
| --- | --- |
| `pip check` | Passed |
| FastAPI startup | Loaded the six selected archives with their SHA-256 checks |
| Health, model selection, and prediction | Passed for all six models |
| Invalid requests | Rejected blank text, oversized input, and unknown models |
| Quantization notebook | Executed 6 code cells. Reloaded INT8 matched all 328 validation predictions |

Core versions used were PyTorch `2.9.1+cpu`, Transformers `5.24.1`, Datasets `5.2.0`, FastAPI `0.166.0`, and ONNX Runtime `1.32.0`. The check took approximately 96 seconds after dependency installation.

## File hashes from the earlier clean installation

Each check records the exact file revision it used. The clean installation and the later local check used different revisions of `api/app.py` and notebook 09, so their SHA-256 values differ. These hashes cover the source files, including saved notebook outputs. The model archives have separate hashes.

- `api/app.py` · `4f68b9bda31691b3b92b5501b77659c715d70c13160b58a7e150e4ae770a7dec`
- `notebooks/09_bert_quantization.ipynb` · `44a8519281c8eb4a93b7e67b1cd0228868be6d9e22fead4221788d9f8e55c68f`
- `requirements.txt` · `34110fb8740383e0be8f0cfb8b7bfaac04e05fe46b8100af4537ce0d5d1d9eb0`

## Earlier interface and checkpoint checks

The local CPU service loaded all six selected checkpoints. Each classifier returned the expected intent for the 12 built-in examples. The manual and live controls, model switching and Swagger prediction were tested on the laptop. The 72 example checks describe interface behavior and are separate from dataset accuracy.

Re-evaluation of the saved checkpoints reproduced accuracy, macro precision, macro recall and macro F1 for both validation and test in the original and follow-up tables. The selected TF-IDF baseline reproduced 437 correct predictions out of 480 test requests. The saved INT8 archive gave 308 correct predictions on 328 validation requests with ONNX Runtime 1.32.0. This check did not repeat transformer training or time a new benchmark.

## Local verification

- The downloader verified all nine local archives against their SHA-256 hashes.
- The six models and the baseline reproduced the validation scores on 328 messages. The archived follow-up notebook reads the recorded test table and confusion matrices without running inference.
- The API reported the corresponding validation scores for each model. Manual prediction, live prediction, model switching and the three Swagger endpoints worked locally.
- All six quantization cells ran in a fresh kernel. The exported and archived INT8 models agreed on all 328 validation predictions. The README uses the recorded benchmark in [quantization_results.json](quantization_results.json).

| File | SHA-256 at the time of the local check |
| --- | --- |
| `api/app.py` | `8857c1f9dd892f9adc69f809a394a559543ef200d4742cc048122e773c9d0335` |
| `notebooks/09_bert_quantization.ipynb` | `5e0a1674b22f0970fa3686df211fa6848352fdb633a50c3eaa2d03a3a008e9b5` |

The current `api/app.py` uses the model's `id2label` mapping for predictions. Its SHA-256 is `17d58a87cbe4d6af6f828fe8e6884e8df36e8d2acd07c99ce9b23c8a29e7e911`. Notebook 09 now checks the BERT-base archive against `models/manifest.json` before loading the weights. Only the first code cell was rerun for this change. The recorded benchmark is unchanged. The updated notebook SHA-256 is `8f9b3763ee394c0966798dd37f1c58c92d9a8de597ad1186d80b1da6d9d54c1e`.

## Model selection records

The [first test](final_selection.json) used `2e-5` for ELECTRA-small and MiniLM. The [API](../models/manifest.json) uses their `1e-4` checkpoints. The other four archives are identical across both selections. All eight archives match their recorded SHA-256 hashes.

The [follow-up record](followup_selection.json) lists `c37533e4` as the SHA-256 prefix for `final_selection.json`. The current SHA-256 starts with `19dcd496`. The earlier file is unavailable, so the cause of this file-level difference is unknown. The shared split and first test table still match their recorded hashes.
