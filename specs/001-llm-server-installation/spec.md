# 001 — LLM server installation

## Purpose

Install and operate a local Ollama inference service on **Isengard** for other projects on the DMZ LAN. The initial workload is file-inventory metadata enrichment from extracted text and optional images.

## Decisions

- Runtime: Ollama on Windows 11.
- Initial model: `gemma4:26b`, the Ollama Gemma 4 26B-A4B MoE variant with text and image input.
- Clients: other LAN projects use Ollama's existing `/api/chat` endpoint through this repository's YAML-configured client.
- Network: the service is reachable from the DMZ LAN. The firewall scope is limited to the DMZ subnet; no public-internet publishing is in scope.
- Data: inference is local. No paid API or cloud inference is used.
- Time convention: Isengard uses Argentina time (UTC-03:00). Ollama API timestamps are UTC and end in `Z`; clients and operators must convert them to UTC-03:00 when comparing them with local logs or wall-clock time. For example, `2026-12-17T19:07:42Z` is `2026-12-17 16:07:42 -03:00` on Isengard.

## Functional requirements

1. Isengard has a working Ollama server and `gemma4:26b` is installed only after current disk, RAM, VRAM, and thermal headroom are checked.
2. The server accepts a text `/api/chat` request from an authorized DMZ-LAN client.
3. The server accepts an image-bearing `/api/chat` request using Gemma and returns a structured metadata response conforming to `schemas/file_metadata.json`.
4. The client reads endpoint, model, timeout, keep-alive, context, output cap, temperature, and seed from YAML.
5. A benchmark records model name, prompt, response, elapsed time, Ollama timings, GPU state before/after, JSON validity, errors, and manual-review notes.
6. The implementation does not write to a production file-inventory database.

## Acceptance criteria

- `scripts/preflight.py` reports the target Ollama version and installed `gemma4:26b` model.
- A synthetic text metadata request returns JSON valid against the schema.
- A synthetic image metadata request returns JSON valid against the schema.
- A LAN client reaches the service using the configured LAN endpoint.
- API timestamps ending in `Z` are documented and interpreted as UTC, not as Isengard local time.
- The saved benchmark report identifies the model, configuration, timings, and any review findings.
- No model, firewall, or network change is described as complete without observed command/API evidence.

## Non-goals

- Public internet access, authentication platform, cloud inference, or paid APIs.
- Changing the Windows pagefile to force a model load.
- Production inventory database integration.
- Shared cross-project memory service implementation; that is a future specification.
