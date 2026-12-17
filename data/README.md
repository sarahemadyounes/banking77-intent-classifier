# Banking77 data

The [original files](original/) come from [PolyAI's Banking77 dataset on Hugging Face](https://huggingface.co/datasets/PolyAI/banking77). In the [data notebook](../notebooks/00_data_and_baseline.ipynb), Section 14 selects 12 intents, Section 15 creates the splits, and Section 18 saves [banking77_12_splits.zip](banking77_12_splits.zip).

We split 1,640 official training messages by intent using an 80/20 stratified split with seed 42. The official test set supplies 40 messages per selected intent.

| Split | Messages | Mean length (characters) | Messages with leading or trailing line breaks |
| --- | ---: | ---: | ---: |
| Training | 1,312 | 63.7 | 3 |
| Validation | 328 | 66.5 | 2 |
| Test | 480 | 53.5 | 1 |

The counts above come from the saved rows. The `splits` field in each `dataset_info.json` describes the full 77-intent source dataset (10,003 training and 3,080 test messages).

## Split audit

All 2,120 raw messages are distinct. Ignoring leading and trailing line breaks for this check leaves 2,115 distinct messages. Each of the five matching pairs has the same intent label in both rows.

| Location | Intent | Matching pairs |
| --- | --- | ---: |
| Within training | `card_not_working` | 1 |
| Within training | `change_pin` | 1 |
| Training and validation | `pin_blocked` | 1 |
| Training and test | `change_pin` | 1 |
| Validation and test | `pin_blocked` | 1 |

Two test questions also appear in the development data, one in training and one in validation. This overlap limits how well the test measures performance on unseen questions. All models used the same saved splits, with the original text and labels intact.
