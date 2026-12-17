import hashlib
import json
import math
import mmap
import os
import re
import shutil
import unicodedata
from contextlib import asynccontextmanager
from csv import DictReader
from enum import Enum
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from time import perf_counter
from zipfile import ZipFile

import torch
import transformers
from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from pydantic_core import PydanticCustomError
from transformers import AutoConfig, AutoTokenizer
from typing_extensions import Annotated


ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(__file__).with_name("static")
MODEL_DIR = Path(os.environ.get("BANKING77_MODELS_DIR", str(ROOT / "models"))).resolve()
MANIFEST = json.loads((ROOT / "models" / "manifest.json").read_text(encoding="utf-8"))
DEFAULT_MODEL = MANIFEST["default_model"]
MODEL_SPECS = {model["id"]: model for model in MANIFEST["models"]}
MODEL_LABELS = MANIFEST["labels"]
ModelId = Enum("ModelId", {name.replace("-", "_"): name for name in MODEL_SPECS}, type=str)
TOKENS = 128
MAX_TEXT = 600
INFERENCE_LOCK = Lock()
GREETING_ONLY = re.compile(r"(?:hi|hello|hey)(?: there)?|good (?:morning|afternoon|evening)")


class PredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={
        "examples": [{"text": "I still haven't received my debit card.", "model": DEFAULT_MODEL}]
    })

    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_TEXT)]
    model: ModelId = Field(default=ModelId(DEFAULT_MODEL), description="Choose a trained Banking77 model.")

    @field_validator("text")
    @classmethod
    def validate_banking_request(cls, text: str) -> str:
        letters = [character for character in text if character.isalpha()]
        latin_letters = sum(unicodedata.name(character, "").startswith("LATIN ") for character in letters)
        words = " ".join(re.findall(r"[a-z]+", text.lower()))
        if not latin_letters or latin_letters * 2 < len(letters) or GREETING_ONLY.fullmatch(words):
            raise PydanticCustomError(
                "banking_request_required",
                "Enter a banking request in English, like “My card still hasn’t arrived.”",
            )
        return text


class IntentScore(BaseModel):
    label: str
    confidence: float


class PredictionOutput(IntentScore):
    model: ModelId
    latency_ms: float
    alternatives: list[IntentScore]


def expand_archive(spec, target):
    archive = MODEL_DIR / spec["archive"]
    if not archive.is_file():
        raise FileNotFoundError(f"Put {archive.name} in the models folder before starting Banking77.")
    with archive.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != spec["sha256"]:
            raise ValueError(f"{archive.name} does not match the selected checkpoint in the manifest.")
    allowed = {"config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
               "vocab.txt", "vocab.json", "merges.txt", "special_tokens_map.json", "spm.model",
               "sentencepiece.bpe.model", "added_tokens.json"}
    target.mkdir()
    with ZipFile(archive) as source:
        for name in allowed:
            member = "model/" + name
            if member in source.namelist():
                with source.open(member) as data, (target / name).open("wb") as output:
                    shutil.copyfileobj(data, output)
    if not (target / "model.safetensors").is_file():
        raise ValueError(f"{archive.name} has no saved model weights.")


def load_checkpoint(directory):
    # Map only the disposable, extracted copy. The source ZIP stays read-only.
    with (directory / "model.safetensors").open("r+b", buffering=0) as file:
        data = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_WRITE)
    length = int.from_bytes(data[:8], "little")
    if not 0 < length <= 1024 * 1024:
        raise ValueError("The checkpoint has an invalid safetensors header.")
    metadata = json.loads(data[8:8 + length])
    weights = {}
    for name, item in metadata.items():
        if name == "__metadata__":
            continue
        start, end = item["data_offsets"]
        count = math.prod(item["shape"])
        if item["dtype"] != "F32" or not 0 <= start < end <= len(data) - length - 8 or end - start != count * 4:
            raise ValueError(f"Invalid FP32 tensor in the selected checkpoint: {name}")
        weights[name] = torch.frombuffer(data, dtype=torch.float32, count=count, offset=length + 8 + start).reshape(item["shape"])
    config = AutoConfig.from_pretrained(directory, local_files_only=True)
    model_class = getattr(transformers, {
        "bert": "BertForSequenceClassification", "distilbert": "DistilBertForSequenceClassification",
        "roberta": "RobertaForSequenceClassification", "electra": "ElectraForSequenceClassification",
        "deberta-v2": "DebertaV2ForSequenceClassification",
    }[config.model_type])
    model, report = model_class.from_pretrained(
        None, config=config, state_dict=weights, dtype=torch.float32, local_files_only=True,
        trust_remote_code=False, output_loading_info=True,
    )
    if any(report.get(key) for key in ("missing_keys", "unexpected_keys", "mismatched_keys")):
        raise ValueError(f"Checkpoint parameters did not match the model in {directory.name}.")
    return model.eval()


@asynccontextmanager
async def lifespan(app: FastAPI):
    torch.set_num_threads(1)
    with TemporaryDirectory(prefix="banking77_models_", dir=MODEL_DIR, ignore_cleanup_errors=True) as cache:
        models = {}
        for model_id, spec in MODEL_SPECS.items():
            path = Path(cache) / model_id
            expand_archive(spec, path)
            tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
            model = load_checkpoint(path)
            if [model.config.id2label[i] for i in range(model.config.num_labels)] != MODEL_LABELS:
                raise ValueError(f"{spec['name']} uses an unexpected intent label order.")
            models[model_id] = (tokenizer, model)
        app.state.models = models
        yield
        app.state.models = {}
        models.clear()
        del model, tokenizer


app = FastAPI(
    title="Banking77 Intent API",
    description="Classify English banking requests with six locally trained models.",
    version="1.0.0", docs_url=None, redoc_url=None, lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=ASSETS), name="static")


@app.get("/", include_in_schema=False)
def demo():
    return FileResponse(ASSETS / "index.html")


@app.get("/docs", include_in_schema=False)
def swagger(request: Request):
    root = request.scope.get("root_path", "").rstrip("/")
    return get_swagger_ui_html(
        openapi_url=root + "/openapi.json", title="Banking77 API · Swagger UI",
        swagger_js_url=root + "/static/swagger/swagger-ui-bundle.js",
        swagger_css_url=root + "/static/swagger/swagger-ui.css",
        swagger_favicon_url="data:,",
    )


@app.get("/health", summary="Check whether the models are ready")
def health(request: Request):
    return {"status": "ready", "device": "cpu", "loaded_models": list(request.app.state.models)}


@app.get("/models", summary="List the six classifiers")
def list_models():
    models = [{"id": spec["id"], "name": spec["name"]} for spec in MODEL_SPECS.values()]
    docs = ROOT / "docs"
    try:
        with (docs / "followup" / "validation" / "model_comparison.csv").open(encoding="utf-8-sig", newline="") as file:
            results = {row["Model"]: row for row in DictReader(file)}
        selection = json.loads((docs / "followup_selection.json").read_text(encoding="utf-8"))
        latency = json.loads((docs / "latency_benchmark.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"default": DEFAULT_MODEL, "models": models}

    validation_hashes = {Path(item["archive"]).name: item["sha256"] for item in selection["models"].values()}
    cpu_medians = {item["model"]: item["median_ms"] for item in latency["models"]}
    for model in models:
        spec = MODEL_SPECS[model["id"]]
        name = model["name"]
        if (
            latency.get("split") == "validation"
            and latency.get("shared_split_sha256") == selection.get("shared_split_sha256")
            and validation_hashes.get(spec["archive"]) == spec["sha256"]
            and latency["archive_sha256"].get(name) == spec["sha256"]
            and name in results
            and name in cpu_medians
        ):
            row = results[name]
            model["performance"] = {
                "validation_accuracy": float(row["Accuracy"]),
                "validation_macro_f1": float(row["Macro F1"]),
                "model_size_mb": float(row["Model size (MB)"]),
                "median_cpu_ms": cpu_medians[name],
            }
    return {"default": DEFAULT_MODEL, "models": models}


@app.post("/predict", response_model=PredictionOutput, summary="Predict a banking intent")
def predict(body: PredictionInput, request: Request):
    model_id = body.model.value
    tokenizer, model = request.app.state.models[model_id]
    with INFERENCE_LOCK, torch.inference_mode():
        start = perf_counter()
        encoded = tokenizer(body.text, truncation=True, max_length=TOKENS, return_tensors="pt")
        probabilities = model(**encoded).logits[0].softmax(dim=-1)
        scores, indices = probabilities.topk(3)
        latency = (perf_counter() - start) * 1000
    options = [IntentScore(label=model.config.id2label[index], confidence=score)
               for score, index in zip(scores.tolist(), indices.tolist())]
    return PredictionOutput(model=body.model, latency_ms=round(latency, 2),
                            **options[0].model_dump(), alternatives=options[1:])
