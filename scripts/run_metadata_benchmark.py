"""Run synthetic text/vision probes and retain reproducible, non-private evidence."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from client import DEFAULT_CONFIG_PATH, _post, load_config  # noqa: E402

RESULTS = ROOT / "results"
SCHEMA = json.loads((ROOT / "schemas" / "file_metadata.json").read_text(encoding="utf-8"))
BLUE_PIXEL_PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLJ0QAAAABJRU5ErkJggg=="


def gpu_snapshot() -> dict:
    try:
        values = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used,temperature.gpu,power.draw", "--format=csv,noheader,nounits"], text=True, timeout=10).strip().split(", ")
        return {"vram_used_mib": float(values[0]), "temperature_c": float(values[1]), "power_w": float(values[2])}
    except Exception as exc:
        return {"error": str(exc)}


def run_case(name: str, content: str, config: dict, images: list[str] | None = None) -> dict:
    message = {"role": "user", "content": content}
    if images:
        message["images"] = images
    before, started = gpu_snapshot(), time.perf_counter()
    try:
        response = _post("/api/chat", {"model": config["ollama"]["model"], "messages": [message], "format": SCHEMA,
            "stream": config["generation"].get("stream", False), "options": {"temperature": config["generation"].get("temperature", 0), "num_ctx": config["generation"].get("num_ctx", 4096), "num_predict": config["generation"].get("num_predict", 512), "seed": config["generation"].get("seed", 42)}, "keep_alive": "0s"}, config)
        raw = response["message"]["content"]
        try:
            parsed, parse_error = json.loads(raw), None
        except json.JSONDecodeError as exc:
            parsed, parse_error = None, str(exc)
        result = {"status": "ok", "response": raw, "parsed": parsed, "json_parse_error": parse_error,
                  "ollama": {key: response.get(key) for key in ("model", "total_duration", "load_duration", "prompt_eval_count", "eval_count", "done_reason")}}
    except Exception as exc:
        result = {"status": "error", "error": repr(exc)}
    return {"name": name, "prompt": content, "elapsed_seconds": round(time.perf_counter() - started, 3), "gpu_before": before, "gpu_after": gpu_snapshot(), **result}


def main() -> None:
    config = load_config(DEFAULT_CONFIG_PATH)
    text_prompt = ("Extract cautious metadata as the supplied JSON schema. Use only supplied evidence. File: 2026-11-15_acme_invoice.txt\n"
                   "Text: Invoice INV-1042. Issued 2026-11-15 by Acme Paper Co. to Northwind Archive. One archival storage box; total USD 42.50. Contact: Ana Torres.")
    image_prompt = "Extract metadata from this disposable test image. It contains one blue pixel and no text. Do not invent people, dates, organizations, or a title."
    report = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "base_url": config["ollama"]["base_url"], "model": config["ollama"]["model"], "num_ctx": config["generation"].get("num_ctx", 4096), "cases": [run_case("text_metadata", text_prompt, config), run_case("vision_blue_pixel", image_prompt, config, [BLUE_PIXEL_PNG])]}
    RESULTS.mkdir(exist_ok=True)
    target = RESULTS / f"metadata_benchmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
