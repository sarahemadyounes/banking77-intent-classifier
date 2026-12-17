# Model archives

Download the model files from the [Banking77 Model Weights release](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/tag/v1.0). From the project root, run the command below to download the ZIP files to this folder. The script checks nine ZIP files. It reuses verified local files, joins split downloads and checks SHA-256 hashes against the [API manifest](manifest.json) and [test selection](../docs/final_selection.json).

```bash
python models/download_models.py
```

To download one archive, add its ZIP filename after the command. Keep their exact filenames under `models/`. The server verifies the [SHA-256 manifest](manifest.json) before loading the selected model weights.

| Model | Archive filename | SHA-256 | Original checkpoint |
| --- | --- | --- | --- |
| Bert-base | `bert_base_banking77_12_8ep.zip` ([Part 1](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/bert_base_banking77_12_8ep.zip.part01) · [Part 2](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/bert_base_banking77_12_8ep.zip.part02) · [Part 3](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/bert_base_banking77_12_8ep.zip.part03)) | `843ac2a13b4219fea88ffd45b4571175919dcb7bbf28fcd549624e26b6cb1015` | [Pinned upstream checkpoint](https://huggingface.co/google-bert/bert-base-uncased/tree/86b5e0934494bd15c9632b12f734a8a67f723594) |
| DistilBert | `distilbert_banking77_12_8ep.zip` ([Part 1](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/distilbert_banking77_12_8ep.zip.part01) · [Part 2](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/distilbert_banking77_12_8ep.zip.part02)) | `2d7073453b691e37f9326e39cd5a8df61f9511adb7bd9b15e165a87635cc59b6` | [Pinned upstream checkpoint](https://huggingface.co/distilbert/distilbert-base-uncased/tree/12040accade4e8a0f71eabdb258fecc2e7e948be) |
| RoBERTa-base | `roberta_banking77_12_8ep_lr3em05.zip` ([Part 1](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/roberta_banking77_12_8ep_lr3em05.zip.part01) · [Part 2](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/roberta_banking77_12_8ep_lr3em05.zip.part02) · [Part 3](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/roberta_banking77_12_8ep_lr3em05.zip.part03)) | `06b9683d6160f6a6431b59a2f52f2cfee773bdf3091f288342ae93c4aed01fde` | [Pinned upstream checkpoint](https://huggingface.co/FacebookAI/roberta-base/tree/e2da8e2f811d1448a5b465c236feacd80ffbac7b) |
| ELECTRA-small | [`electra_banking77_12_8ep_lr1em04.zip`](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/electra_banking77_12_8ep_lr1em04.zip) | `f71865c49545ad9025b7fa6a8269a377020920abfffbd27cc0424a8ca8cb21fc` | [Pinned upstream checkpoint](https://huggingface.co/google/electra-small-discriminator/tree/fa8239aadc095e9164941d05878b98afe9b953c3) |
| DeBERTa-v3-small | `deberta_banking77_12_8ep.zip` ([Part 1](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/deberta_banking77_12_8ep.zip.part01) · [Part 2](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/deberta_banking77_12_8ep.zip.part02) · [Part 3](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/deberta_banking77_12_8ep.zip.part03)) | `e2830d7b667de2ac5fd206bfa78d3fe35e2cdce8e14eda71ec212a7cb935b363` | [Pinned upstream checkpoint](https://huggingface.co/microsoft/deberta-v3-small/tree/a36c739020e01763fe789b4b85e2df55d6180012) |
| MiniLM | [`minilm_banking77_12_8ep_lr1em04.zip`](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/minilm_banking77_12_8ep_lr1em04.zip) | `e9c86d338004e7610316aec2a1c28ac7c7c7c419506d38bffe63ddad1fee1bde` | [Pinned upstream checkpoint](https://huggingface.co/nreimers/MiniLM-L6-H384-uncased/tree/3276f0fac9d818781d7a1327b3ff818fc4e643c0) |
| Bert-base INT8 | [`bert-base-int8.zip`](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/bert-base-int8.zip) | `e82ef0672388a7dbe15d3fd58f1d42423f3bd34931a8cd369f3323f5151bfa97` | Quantized from the selected Bert-base |

## Final comparison

The comparison in sections 05–06 of [07_final_test.ipynb](../notebooks/07_final_test.ipynb) uses the two checkpoints below at `2e-5`, alongside BERT, DistilBERT, RoBERTa and DeBERTa. The API uses the `1e-4` versions of ELECTRA and MiniLM listed above. Keep both pairs in `models/`.

| Model | Archive filename | SHA-256 |
| --- | --- | --- |
| ELECTRA-small | [`electra_banking77_12_8ep.zip`](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/electra_banking77_12_8ep.zip) | `66c42ff4b96c3f701000010c767aceadd248abdaaffb687acd9d45dc9cb9a79b` |
| MiniLM | [`minilm_banking77_12_8ep.zip`](https://github.com/sarahemadyounes/banking77-intent-classifier/releases/download/v1.0/minilm_banking77_12_8ep.zip) | `56ff5b36bf3da5bcb8956962ce535143f9c81fa72e060bd14f5f7aea26a324ab` |

`bert-base-int8.zip` contains the ONNX INT8 model, tokenizer, label order and benchmark metadata. The quantization notebook records how to load and verify it.
