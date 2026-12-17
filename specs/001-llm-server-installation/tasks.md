# Tasks — 001 LLM server installation

Status markers: `[x]` complete, `[~]` in progress, `[ ]` not started, `[!]` blocked.

## Preflight

- [x] Confirm the active host is Isengard — `ISENGARD`, Alienware m15 R4, 15.77 GiB RAM (2026-11-19).
- [x] Record disk, RAM, VRAM, temperature, and current GPU processes — 49.8 GiB free disk; 1.65 GiB free RAM; RTX 3070 Laptop GPU (8 GiB), 1,294 MiB VRAM used, 47°C.
- [x] Record Ollama version, listener, process/service state, and installed models — Ollama 0.40.16 listens on `127.0.0.1:11434`; model inventory is empty.
- [x] Decide whether current headroom permits `gemma4:26b` download and loading — **no-go now**: current free RAM is insufficient. Do not pull/load Gemma until headroom is rechecked after voluntary workload reduction.

## Installation and configuration

- [x] Install missing Ollama/Python prerequisites on Isengard — Ollama 0.40.23 is present; Python 3.12.10 and the repository `.venv` were installed on 2026-12-17.
- [x] Create private `config.yaml` from `config.example.yaml` — configured for `http://192.168.0.214:11434` and `gemma4:26b`.
- [x] Pull `gemma4:26b` after preflight approval — completed 2026-11-19; `ollama list` reports `gemma4:26b` (18 GB).
- [x] Run `scripts/preflight.py` and save its output — endpoint returned Ollama 0.40.23 and registered `gemma4:26b` on 2026-12-17.
- [x] Configure Ollama LAN binding on Isengard — `OLLAMA_HOST=192.168.0.214:11434`; verified listener and `/api/version` on 2026-11-19.
- [x] Add model lifecycle control — `serve_model.ps1` supports `Start`, `Stop`, and `Status` for `gemma4:26b`.
- [x] Decide firewall handling — no dedicated rule is required for this DMZ deployment; Lorien has demonstrated LAN access to TCP 11434.

## Validation

- [x] Verify the API/local time convention — Isengard is `Argentina Standard Time` (UTC-03:00); Ollama's `created_at` timestamp `2026-12-17T19:07:42.264417Z` converts to `2026-12-17 16:07:42 -03:00`.
- [!] Verify local `/api/chat` text structured output — attempted 2026-12-17; stopped before response/report when free RAM fell to 0.07 GiB during Gemma load.
- [!] Verify local `/api/chat` image structured output — not attempted after the resource-stop condition; requires stable headroom beyond a Gemma load.
- [!] Run `scripts/run_metadata_benchmark.py` — attempted 2026-12-17; stopped under the resource-safety rule before a result file was written. See `plan.md`.
- [!] Review benchmark JSON for schema validity, elapsed time, GPU state, and quality issues — blocked until a Gemma structured-output report can be safely produced.
- [x] Verify a LAN-client request using the configured endpoint — Lorien successfully called `/api/generate` at `http://192.168.0.214:11434` with `gemma4:26b` on 2026-12-17.

## Completion

- [x] Update README with measured Isengard facts and known limitations.
- [x] Confirm no production database has been modified — all probes used synthetic data and no database integration was invoked.
- [x] Review Git status — project files remain uncommitted; `.venv/` is ignored. Do not commit while structured validation remains blocked without an explicit handoff decision.
