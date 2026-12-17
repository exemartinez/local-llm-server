"""Read-only readiness check for the configured Ollama endpoint."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from client import DEFAULT_CONFIG_PATH, load_config  # noqa: E402


def get_json(url: str, timeout: int) -> dict:
    with urlopen(url, timeout=timeout) as response:  # noqa: S310 - explicit configured endpoint
        return json.loads(response.read())


def main() -> int:
    config = load_config(DEFAULT_CONFIG_PATH)
    ollama = config["ollama"]
    base_url = ollama["base_url"].rstrip("/")
    timeout = int(ollama.get("timeout_seconds", 300))
    report = {"base_url": base_url, "requested_model": ollama["model"], "checks": {}}
    try:
        report["checks"]["version"] = get_json(f"{base_url}/api/version", timeout)
        models = get_json(f"{base_url}/api/tags", timeout).get("models", [])
        installed = [model.get("name") for model in models]
        report["checks"]["installed_models"] = installed
        report["checks"]["requested_model_installed"] = ollama["model"] in installed
    except (URLError, TimeoutError, OSError) as exc:
        report["checks"]["connection_error"] = str(exc)
        print(json.dumps(report, indent=2))
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["checks"]["requested_model_installed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
