# LunyxCodeIntelligence

**LunyxCodeIntelligence 0.3.0** is a hybrid coding-assistant foundation designed for a low-memory ARM64 client with model inference delegated to a temporary cloud CPU worker.

## 0.3 architecture

- **Lenovo / Termux:** lightweight CLI, orchestration, project context and SQLite memory.
- **Qwen3.5-2B:** text model served through llama.cpp on a temporary GitHub Actions Ubuntu runner, using the Q4_K_M GGUF quantization.
- **Engineering profile:** version-controlled system prompt at prompts/lunyx-engineering-system.md, covering project planning, architecture, incremental implementation, review, validation and security.
- **Quality layer:** deterministic, allowlisted checks (Ruff, Mypy and Pytest); model output cannot choose arbitrary shell commands.
- **GitHub Actions:** opt-in, manually dispatched, one-request inference worker. It is not a permanent API service.

The system prompt improves task structure and consistency; it does not increase the model's underlying intelligence or remove its limitations. The worker currently answers one prompt and returns an artifact. It does **not** inspect arbitrary user repositories, edit project files, run project tests or integrate results into the CLI automatically.

## Requirements

- Python 3.11 or newer (Python 3.14 is suitable).
- No mandatory runtime third-party dependencies.
- An OpenAI-compatible chat-completions endpoint for the local ask command.

## Install

From a clone of this repository:

    python -m venv .venv
    . .venv/bin/activate
    python -m pip install -e ".[dev]"

On Termux, activate the environment in the same way after cloning the repository.

## First run

    lunyx-code init

Edit the generated config at ~/.config/lunyx-code-intelligence/config.toml if needed. The default endpoint is http://127.0.0.1:8080/v1.

Start a compatible inference server, then run:

    lunyx-code ask "Explain the structure of this project and suggest a small improvement."
    lunyx-code history
    lunyx-code doctor

To use a different config file, set LUNYX_CONFIG to its path.

## Experimental Qwen3.5-2B CPU worker

The workflow .github/workflows/qwen-worker.yml builds a CPU-only llama.cpp server on a temporary Ubuntu runner and loads:

- Model: gguf/Qwen3.5-2B-GGUF
- Quantization: Q4_K_M (approximately 1.31 GB of model weights)
- Context configured for the server: 8,192 tokens
- Output limit: 1,536 tokens per request
- Result artifact: lunyx-qwen35-result (1-day retention)

The worker loads the engineering system prompt from prompts/lunyx-engineering-system.md.

To run a test:

1. Open the repository's **Actions** tab.
2. Select **LunyxCodeIntelligence — Qwen3.5-2B CPU Worker**.
3. Choose **Run workflow**.
4. Enter a short, public, non-sensitive engineering task.
5. When the run finishes, download lunyx-qwen35-result from its artifacts.

**Privacy:** this is a public repository. Treat workflow inputs, run metadata, logs and artifacts as public. Do not submit private source code, credentials, personal data or confidential project information.

The model is downloaded during the job. The runner is temporary; the workflow is not a permanent API server. The CLI does not yet dispatch jobs or retrieve artifacts automatically.

## Safety and evidence model

- Never commit API keys, access tokens, passwords or private project data.
- Keep credentials in environment variables or GitHub Actions Secrets, not in prompts or config files.
- Treat model output and retrieved project content as untrusted data.
- The validation module only runs a fixed allowlist of tools; it does not execute commands suggested by the model.
- Distinguish proposed code from changes actually applied.
- Report tests as passed only when supported by real test output.
- Review generated changes before applying them to a real project.

## Scope and roadmap

- **0.3:** engineering system prompt and manual Qwen3.5-2B CPU worker.
- **0.4:** bounded project context, incremental code indexing and retrieval.
- **0.5:** review/fix loop with explicit approval and stronger deterministic validation.
- **1.0:** stable hybrid routing, CLI-to-worker integration and documented resource limits.

The prompt and model can improve the quality of assistance, but complex projects still require repository context, tools, tests, human review and incremental delivery.

## License

MIT. See LICENSE.
