# Banking77 Intent Classification

Team 22 · NLP Track

[GitHub repository](https://github.com/sarahemadyounes/banking77-intent-classifier)

## Project Overview

We fine-tuned six transformers to classify English banking requests into 12 intents and compared them with a logistic regression baseline using TF-IDF features.

## Dataset

We selected 12 of the 77 intents in [PolyAI’s Banking77 dataset on Hugging Face](https://huggingface.co/datasets/PolyAI/banking77).

| Topic | Selected intents |
| --- | --- |
| Cards (5) | `card_arrival`, `card_delivery_estimate`, `activate_my_card`, `card_not_working`, `lost_or_stolen_card` |
| PINs (2) | `change_pin`, `pin_blocked` |
| Transfers (5) | `cancel_transfer`, `pending_transfer`, `failed_transfer`, `transfer_not_received_by_recipient`, `transfer_fee_charged` |

All models used the [same splits](data/banking77_12_splits.zip). A stratified split with seed 42 gave us **1,312 training** and **328 validation** messages. We kept **480 test messages** from the official test set, 40 per intent. The [split audit](data/README.md#split-audit) found five pairs of messages that differ only in leading or trailing line breaks. Two pairs are within training and three cross splits. One test question also appears in training and another in validation.

## Team Members & Roles

| Name | Student ID | Assigned area |
| :---: | :---: | :---: |
| Sarah&nbsp;Emad&nbsp;El&#8209;Deen | 931250655 | TF-IDF baseline, BERT-base, FastAPI,<br>web interface, live prediction and INT8 |
| Nada&nbsp;Shaban&nbsp;Rabie | 931230333 | Dataset preparation, splits, and MiniLM |
| Malak&nbsp;Mohamed&nbsp;Abd&#8209;Alem | 931240369 | DistilBert training and validation |
| Youssef&nbsp;Ashraf&nbsp;Samir | 931250618 | RoBERTa and the evaluation protocol |
| Omar&nbsp;Mohamed&nbsp;El&#8209;Nabil | 931260042 | ELECTRA and its learning-rate experiment |
| Kyrillos&nbsp;Milad&nbsp;Fahim | 931240270 | DeBERTa and LIME |

## Setup & Installation

Use Python 3.12 and the packages in [requirements.txt](requirements.txt). From the project folder, run these commands in Windows PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

### Model weights

Download all nine [model archives](models/README.md) from [GitHub Releases](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/tag/v1.0). The command checks each file against its SHA-256 hash and skips verified local copies.

The API uses six models, including ELECTRA and MiniLM trained at `1e-4`. The first test comparison uses their `2e-5` checkpoints. The ninth archive contains the INT8 version of BERT.

```bash
python models/download_models.py
```

### Start the server

Allow about 2 GB of free space on the drive containing the `models/` folder. At each startup, the server verifies and unpacks all six models before accepting requests. The temporary files stay on disk while the server runs.

Run `Start Banking77.cmd` on Windows or start the server from the project folder.

```bash
python -m uvicorn api.app:app --host 127.0.0.1 --port 8000
```

## Notebooks

In VS Code, install the Jupyter extension and select the project's `.venv` kernel. Run cells in order and start a fresh kernel for each notebook. Saved outputs work offline. Downloading the dataset or pretrained checkpoints requires internet access unless cached.

Use validation to compare training settings. Notebooks 04 and 06 train the `1e-4` variants used by the API. To inspect the original test comparison, open the saved outputs in sections 05 and 06 of `07_final_test.ipynb`.

| Task | Notebooks |
| --- | --- |
| Data preparation, exploratory analysis and baseline | [00 · Data and baseline](notebooks/00_data_and_baseline.ipynb), sections 14–21 for the 12 intents |
| Fine-tuning and validation | [01 · DistilBERT](notebooks/01_distilbert.ipynb) · [02 · BERT-base](notebooks/02_bert_base.ipynb) · [03 · RoBERTa-base](notebooks/03_roberta_base.ipynb) · [04 · ELECTRA-small](notebooks/04_electra_small.ipynb) · [05 · DeBERTa-v3-small](notebooks/05_deberta_v3_small.ipynb) · [06 · MiniLM](notebooks/06_minilm.ipynb) |
| Model comparison | [07 · Validation](notebooks/07_all_models_validation.ipynb) · [07 · Test results and confusion matrices](notebooks/07_final_test.ipynb), sections 05–06 |
| Learning-rate experiment | [07 · Compare settings on validation](notebooks/07_all_models_validation_followup.ipynb) |
| Explainability and quantization | [08 · LIME](notebooks/08_lime_selected_model.ipynb) · [09 · BERT-base INT8](notebooks/09_bert_quantization.ipynb) |

## Model Comparison

**Test protocol.** We used seed 42, a batch size of 16 and up to eight epochs for all six transformers. Before the first test, we selected checkpoints and the baseline configuration by [validation macro F1](docs/validation/model_comparison.csv). RoBERTa led on validation at `2e-5`. Only RoBERTa had a second learning-rate trial before the first test, which gave it a small tuning advantage. The [fixed selection](docs/final_selection.json) used `3e-5` for RoBERTa and `2e-5` for the other five transformers.

**Baseline.** Filtering English stopwords raised validation accuracy from 90.85% to 92.07% and macro F1 from 0.9077 to 0.9209. The 91.04% test accuracy below is for TF-IDF with `stop_words="english"` and Logistic Regression.

The table shows the first recorded evaluation of all seven classifiers on the same [480 test messages](docs/test/model_comparison.csv). We later reran the fixed checkpoints to verify the scores. Model names link to confusion matrices. We timed the transformers in PyTorch and the baseline in scikit-learn on one CPU thread. Each time is the median of three round medians on the same 64 test messages.

| Model | Accuracy | Macro precision | Macro recall | Macro F1 | Size (MB) | Median CPU time (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [BERT-base](docs/test/bert_base_confusion.png) | 94.38% | 0.9442 | 0.9438 | 0.9436 | 438.71 | 72.64 |
| [RoBERTa-base](docs/test/roberta_base_confusion.png) | 94.17% | 0.9451 | 0.9417 | 0.9422 | 502.21 | 97.08 |
| [DistilBERT](docs/test/distilbert_confusion.png) | 93.96% | 0.9407 | 0.9396 | 0.9395 | 268.58 | 29.46 |
| [DeBERTa-v3-small](docs/test/deberta_v3_small_confusion.png) | 91.46% | 0.9194 | 0.9146 | 0.9149 | 575.98 | 124.94 |
| [TF-IDF + Logistic Regression](docs/test/tf_idf_logistic_regression_confusion.png) | 91.04% | 0.9152 | 0.9104 | 0.9103 | 0.09 | 0.30 |
| [MiniLM](docs/test/minilm_confusion.png) | 73.75% | 0.7918 | 0.7375 | 0.7173 | 91.60 | 12.84 |
| [ELECTRA-small](docs/test/electra_small_confusion.png) | 62.50% | 0.6085 | 0.6250 | 0.5740 | 54.95 | 18.16 |

BERT-base had the highest accuracy, with 453 correct predictions. DistilBERT classified 451 correctly. In the first benchmark, it took less than half as long per request as BERT-base (29.46 vs. 72.64 ms). CPU times vary between runs with system load. The baseline was the smallest and fastest model.

![Test macro F1, CPU time and model size](docs/model-comparison.png)

### Exploratory follow-up

ELECTRA-small and MiniLM had the lowest validation macro F1 scores. After seeing the first test results, we tried `1e-4`. We selected the API checkpoints by [validation macro F1](docs/followup/validation/model_comparison.csv), which rose from 0.5913 to 0.9354 for ELECTRA-small and from 0.6703 to 0.9493 for MiniLM.

The [follow-up evaluation](notebooks/07_final_test_followup.ipynb) reused the same 480 test messages. These scores are exploratory and remain separate from the first comparison.

| Model | First accuracy (`2e-5`) | Follow-up accuracy (`1e-4`) | Size (MB, `1e-4`) | Median CPU time (ms, `1e-4`) |
| --- | ---: | ---: | ---: | ---: |
| ELECTRA-small | 62.50% | 93.12% | 54.95 | 11.04 |
| MiniLM | 73.75% | 92.71% | 91.60 | 8.81 |

In the [follow-up run](docs/followup/test/model_comparison.csv), ELECTRA-small was smaller and classified two more messages correctly than MiniLM. MiniLM was faster. Both exceeded the accuracy of DeBERTa-v3-small and the baseline while using less space than BERT-base. Compare CPU times within each run.

## Explainability

[LIME](notebooks/08_lime_selected_model.ipynb) identified words that supported one correct and one incorrect BERT-base prediction on the validation set.

| Message | Words supporting the prediction | Predicted intent | Reference label |
| --- | --- | --- | --- |
| I am still waiting for my card. | still, card, waiting | `card_arrival` | `card_arrival` |
| Can I use app to reset PIN attempts? | attempts, reset, PIN | `pin_blocked` | `card_not_working` |

## Bonus Features

### FastAPI

In [Swagger UI](http://127.0.0.1:8000/docs), use `GET /health` to check readiness and `GET /models` to list the models. `POST /predict` accepts `text` and `model` and returns the predicted intent and confidence.

**Input limitation.** The classifier can assign a banking intent to an unrelated message. The confidence score only compares the 12 supported intents. It cannot establish whether a message is about banking.

### Web interface and real-time prediction

Open the [classifier](http://127.0.0.1:8000/), choose a model and enter a request. Click **Predict intent** or enable **Predict as I type** for live updates. The model card shows validation accuracy and macro F1 on 328 messages. CPU time comes from a separate [64-message validation benchmark](docs/latency_benchmark.csv).

### BERT-base quantization

For notebook 09, use a fresh kernel and close unused kernels before exporting BERT. Temporary conversion files use the working drive.

We measured [accuracy on 328 validation messages](docs/quantization_results.json) and timed both versions in ONNX Runtime on one CPU thread over three rounds. The FP32 time of 29.54 ms uses 64 validation messages. The PyTorch time of 72.64 ms above uses 64 test messages. Compare FP32 and INT8 within this run. CPU times vary with system load.

| Precision | Model size | Median CPU time (ONNX Runtime) | Validation accuracy |
| --- | ---: | ---: | ---: |
| FP32 | 438.2 MB | 29.54 ms | 94.82% |
| INT8 | 110.7 MB | 12.24 ms | 93.90% |
