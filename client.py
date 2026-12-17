"""YAML-configured Ollama client for file-inventory enrichment."""
from __future__ import annotations

import base64
import json
from pathlib import Path
from urllib.request import Request, urlopen

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).with_name("config.yaml")
EXAMPLE_CONFIG_PATH = Path(__file__).with_name("config.example.yaml")
SCHEMA_PATH = Path(__file__).with_name("schemas") / "file_metadata.json"


def load_config(path: str | Path = DEFAULT_CONFIG_PATH) -> dict:
    """Read client settings from YAML."""
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Missing {config_path}. Copy {EXAMPLE_CONFIG_PATH.name} to config.yaml.")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    ollama, generation = config.get("ollama"), config.get("generation")
    if not isinstance(ollama, dict) or not isinstance(generation, dict):
        raise ValueError("config.yaml must contain 'ollama' and 'generation' mappings")
    base_url, model = ollama.get("base_url"), ollama.get("model")
    if not isinstance(base_url, str) or not base_url.startswith(("http://", "https://")):
        raise ValueError("ollama.base_url must be an http(s) URL")
    if not isinstance(model, str) or not model or model.startswith("REPLACE_"):
        raise ValueError("Set ollama.model to a model installed on Isengard")
    return config


def _post(path: str, payload: dict, config: dict) -> dict:
    ollama = config["ollama"]
    request = Request(f"{ollama['base_url'].rstrip('/')}{path}", data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=int(ollama.get("timeout_seconds", 300))) as response:  # noqa: S310 - configured endpoint
        return json.loads(response.read())


def enrich_file(extracted_text: str, filename: str, image_path: str | Path | None = None,
                config_path: str | Path = DEFAULT_CONFIG_PATH) -> dict:
    """Return schema-constrained metadata; optionally include a local image."""
    config, schema = load_config(config_path), json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    ollama, generation = config["ollama"], config["generation"]
    content = ("Extract cautious metadata for a file-inventory record. Use only supplied evidence. "
               "Use empty arrays or an empty title when unknown. Mark needs_review true when evidence is incomplete.\n\n"
               f"Filename: {filename}\nExtracted text:\n{extracted_text}")
    message: dict = {"role": "user", "content": content}
    if image_path:
        message["images"] = [base64.b64encode(Path(image_path).read_bytes()).decode("ascii")]
    response = _post("/api/chat", {"model": ollama["model"], "messages": [message], "format": schema,
                                    "stream": generation.get("stream", False), "keep_alive": ollama.get("keep_alive", "5m"),
                                    "options": {"temperature": generation.get("temperature", 0), "num_ctx": generation.get("num_ctx", 4096),
                                                "num_predict": generation.get("num_predict", 512), "seed": generation.get("seed", 42)}}, config)
    return {"metadata": json.loads(response["message"]["content"]), "metrics": {key: response.get(key) for key in
            ("model", "total_duration", "load_duration", "prompt_eval_count", "eval_count", "done_reason")}}


if __name__ == "__main__":
    print(json.dumps(enrich_file("Invoice INV-1042 dated 2026-11-15 from Acme Paper Co. Total: USD 42.50.", "invoice.txt"), indent=2))
