# Plan — 001 LLM server installation

## Phase 1: preflight

1. On Isengard, record free disk, free RAM, GPU VRAM use, temperature, Ollama version, running process/service, and existing model inventory.
2. Stop before any model pull if resource headroom is inadequate or the machine becomes unstable.
3. Create a local `config.yaml` from the template and verify the selected endpoint/model with the read-only preflight script.

### Phase 1 observation — 2026-11-19

Isengard has Ollama 0.40.16 and no installed models. The audit recorded 49.8 GiB free disk, but only 1.65 GiB free RAM. The Gemma pull/load task is deferred; LAN configuration is recorded below.

### LAN binding observation — 2026-11-19

Ollama was configured to listen on Isengard's Wi-Fi/DMZ-LAN address, `192.168.0.214:11434`, and the version endpoint responded on that address. A Windows firewall rule scoped to `192.168.0.0/24` was attempted but rejected because the session is not an Administrator. LAN-client validation remains blocked until that rule is added from an elevated Windows session.

### Gemma validation observation — 2026-11-19

`gemma4:26b` was downloaded successfully (18 GB), and preflight confirmed it was registered. The synthetic benchmark began, loading the model to approximately 6.22 GiB VRAM. Physical free RAM fell to 0.15 GiB before a result file was produced, with no observable benchmark progress. The attempt was stopped and Gemma was unloaded; the model remains installed. Free RAM recovered to 6.4 GiB and GPU use to 785 MiB. This is a resource-stop record, not a successful text or image validation.

## Phase 2: install and configure

1. Install Ollama and Python only if missing.
2. Pull `gemma4:26b` only after Phase 1 passes.
3. Configure Ollama to listen on Isengard's LAN interface.
4. Do not add a dedicated firewall rule for this DMZ deployment unless LAN connectivity is later blocked. Do not publish port 11434 to the internet.
5. Configure LAN clients with Isengard's LAN endpoint in their private `config.yaml`.

## Phase 3: validate

1. Verify local text and image calls with synthetic data.
2. Verify one DMZ-LAN client call.
3. Run the reproducible benchmark and retain its JSON evidence.
4. Manually review the structured responses, including incorrect entity assignment and image interpretation.

## Phase 4: document and hand off

1. Record measured resource placement, latency, errors, and limitations.
2. Record the time convention: Isengard local time is UTC-03:00; Ollama API timestamps with a trailing `Z` are UTC and must be converted before comparison with local logs.
3. Update the README only with observed results.
4. Keep `config.yaml`, personal paths, prompts containing private content, and model artifacts out of Git.

### Time-convention observation — 2026-12-17

Isengard reports `Argentina Standard Time` (UTC-03:00). A successful request from Lorien returned Ollama's `created_at` value `2026-12-17T19:07:42.264417Z`; this is UTC and corresponds to `2026-12-17 16:07:42 -03:00` on Isengard. The API timestamp is therefore consistent with the local clock. Clients must treat `Z` as UTC rather than a local Isengard timestamp.

### Current service and resource observation — 2026-12-17

Ollama 0.40.23 was listening on `192.168.0.214:11434`; `/api/version` responded in 4 ms and `/api/ps` confirmed no model was retained in memory while idle. `scripts/preflight.py` confirmed that `gemma4:26b` is installed. Lorien completed a basic Gemma generation request through the LAN endpoint. The repository's schema-constrained text/image benchmark was then attempted with 6.76 GiB free RAM; loading Gemma reduced free RAM to 0.07 GiB and the run was stopped under the Phase 1 safety rule before a report was written. The model was explicitly unloaded, leaving the Ollama server running; free RAM recovered to 10.03 GiB.

## Rollback

- Remove only the firewall rule added for this service if LAN validation must be reverted.
- Restore localhost-only Ollama binding if needed.
- Do not remove unrelated models, projects, or user data.
