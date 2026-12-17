# Local LLM Server (Isengard)

YAML-configured file-metadata enrichment using Ollama's `/api/chat` API. This repository is a thin client and benchmark harness, not another inference server.

## Deployment boundary

| Item | Current state |
| --- | --- |
| Inference host | Isengard (`192.168.0.214`) |
| Clients | Other projects on the Wi-Fi/DMZ LAN |
| Default endpoint | `http://192.168.0.214:11434` |
| Observed service | Ollama 0.40.23 listening on the LAN endpoint (2026-12-17) |
| Installed model | `gemma4:26b`; unloaded while idle and loaded by a request |
| Configuration | `config.yaml`, ignored by Git |

## Configure and use

On localhost, start Ollama if necessary:

```powershell
ollama serve
```

## Install dependencies on Isengard

Run these steps on **Isengard**, not on a client workstation. Before downloading a model, check the host's free disk, RAM, and VRAM; `gemma4:26b` requires approximately 16–19 GB of local model storage.

1. Install [Ollama for Windows](https://ollama.com/download/windows). With Windows Package Manager available, the equivalent is:

   ```powershell
   winget install --id Ollama.Ollama --exact
   ```

2. Install Python 3.12 or later. With Windows Package Manager:

   ```powershell
   winget install --id Python.Python.3.12 --exact
   ```

3. From this repository, create an isolated Python environment and install the client dependency:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

4. Install the initial multimodal model only after the headroom check:

   ```powershell
   ollama pull gemma4:26b
   ```

The default YAML template uses `gemma4:26b`, the selected image-capable model for metadata work, with Isengard's LAN Ollama endpoint, a 4,096-token context, 512-token output cap, `temperature: 0`, and `seed: 42`. Gemma has not yet completed structured metadata validation; do not rely on it for that workload until the memory limitation below is addressed.

## Configure and run

Copy the template. Its defaults match the baseline above; change them only after recording a new evaluation.

```powershell
Copy-Item .\config.example.yaml .\config.yaml
python .\scripts\preflight.py
python .\client.py
python .\scripts\run_metadata_benchmark.py
python -m unittest discover -s tests -v
```

## Keep Gemma loaded

`serve_model.ps1` controls the installed model without changing the Ollama
server listener. It defaults to Isengard's LAN endpoint and `gemma4:26b`.

```powershell
# Show which models Ollama currently has in memory.
.\serve_model.ps1 -Action Status

# Preload Gemma and keep it loaded until explicitly stopped.
.\serve_model.ps1 -Action Start

# Preload Gemma for five minutes instead.
.\serve_model.ps1 -Action Start -KeepAlive 5m

# Unload Gemma and release its memory.
.\serve_model.ps1 -Action Stop
```

Use `-Endpoint`, `-Model`, and `-ContextLength` to override the defaults. A
negative `-KeepAlive` value retains the model; `0` unloads it. Loading Gemma
requires substantial RAM, so use `Status` before starting it and `Stop` when
the memory is needed elsewhere.

`client.enrich_file(extracted_text, filename, image_path=None)` returns schema-constrained metadata plus Ollama timing counters. A supplied image is base64-encoded only for the configured Ollama endpoint. Choose a multimodal model before using `image_path`.

`scripts/preflight.py` is read-only: it verifies the configured endpoint, shows Ollama's reported version and installed model names, and returns a non-zero exit code if the configured model is absent. It never downloads or starts a model.

## YAML settings

`config.example.yaml` controls the endpoint, model, timeout, model keep-alive, temperature, context limit, output limit, seed, and streaming. Its endpoint is Isengard's current Wi-Fi/DMZ-LAN address; update it if DHCP or network design changes the address.

### Request settings

- `num_predict: 512` is the maximum number of tokens Ollama may generate for one response. It bounds latency and prevents a metadata record from turning into a long narrative; it is not an input/context limit.
- `seed: 42` makes sampling repeatable when the same model version, prompt, runtime, and generation settings are used. It helps compare benchmarks, but does not guarantee byte-for-byte identical output across hardware or Ollama releases.
- `timeout_seconds: 900` is the client-side maximum wait for one HTTP request (15 minutes). It is deliberately generous for a cold, large-model load on Isengard; it does not stop Ollama’s server or unload a model when the client gives up.

## Evaluation

The benchmark uses only a synthetic invoice and a one-pixel blue PNG. It records prompt, raw response, parsed JSON, elapsed time, Ollama counters, GPU snapshots, and errors in `results/`. Valid JSON does not demonstrate factual accuracy; manually review each report before adopting a model.

On 2026-12-17, a LAN client on Lorien successfully sent a simple `/api/generate` request to `gemma4:26b` and received `Hello from Isengard.` The model therefore loads and serves basic requests over the LAN. A subsequent schema-constrained text/image probe was stopped before producing a report when model load reduced Isengard's free RAM to 0.07 GiB. The model was unloaded immediately and RAM recovered to 10.03 GiB. Structured text and image metadata remain unvalidated.

## Time convention

Isengard runs in Argentina time (UTC-03:00). Ollama API timestamps with a trailing `Z` are UTC, not Isengard local time. Convert them before comparing API results with local logs: `2026-12-17T19:07:42Z` is `2026-12-17 16:07:42 -03:00` on Isengard.

The earlier local-agent-engine project evaluated coding, not file metadata. Its result is hardware evidence only: its large-model tests experienced memory pressure. Check Isengard's current disk/RAM/VRAM headroom before any model download and validate the actual selected model with this benchmark.

## Security

- Ollama is bound specifically to Isengard's Wi-Fi address, not all network interfaces. A successful Lorien request on 2026-12-17 demonstrated current DMZ-LAN reachability on TCP 11434.
- Do not commit `config.yaml`, credentials, private file content, or raw production database data.
- The benchmark never writes to an inventory database.

## Sources

- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- [Ollama Qwen3.5 tags](https://ollama.com/library/qwen3.5/tags)
- [Ollama Gemma4 26B details](https://ollama.com/library/gemma4:26b)
- [Ollama GPT-OSS details](https://ollama.com/library/gpt-oss)
