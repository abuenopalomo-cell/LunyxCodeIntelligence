# LunyxCodeIntelligence

**Lunyx Code Intelligence 0.1.0** is a hybrid coding-assistant foundation designed to run from a low-memory ARM64 device and delegate language-model inference to a compatible endpoint.

## Design

- **Lenovo / Termux:** CLI, orchestration, project context and SQLite memory.
- **Inference provider:** OpenAI-compatible HTTP endpoint. It can be a local llama.cpp server or a remote service configured by the operator.
- **Quality layer:** deterministic, allowlisted checks (Ruff, Mypy and Pytest); the model cannot choose arbitrary shell commands.
- **GitHub Actions:** automated quality checks on pushes and pull requests. A future release may add explicitly dispatched, temporary inference workers.

The project does not claim that prompts increase a model's underlying intelligence. It improves the workflow around a model through context, memory, review and executable validation.

## Requirements

- Python 3.11 or newer (Python 3.14 is suitable).
- No mandatory runtime third-party dependencies.
- An OpenAI-compatible chat-completions endpoint for `ask` (for example, llama.cpp server).

## Install

From a clone of this repository:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

On Termux, activate the environment in the same way after cloning the repository.

## First run

```bash
lunyx-code init
```

Edit the generated config at `~/.config/lunyx-code-intelligence/config.toml` if needed. The default endpoint is `http://127.0.0.1:8080/v1`.

Start your compatible inference server, then run:

```bash
lunyx-code ask "Explain the structure of this project and suggest a small improvement."
lunyx-code history
lunyx-code doctor
```

To use a different config file, set `LUNYX_CONFIG` to its path.

## Experimental Qwen CPU worker (manual)

The repository includes an opt-in GitHub Actions workflow at
`.github/workflows/qwen-worker.yml`. It builds the CPU-only llama.cpp server on a
temporary Ubuntu runner, downloads the Q4_K_M quantization of
`ggml-org/Qwen3-1.7B-GGUF`, runs one prompt, and uploads the response as an artifact
named `lunyx-qwen-result` (1-day retention).

To try it, open the repository's **Actions** tab, select **Qwen CPU Worker**, choose
**Run workflow**, and enter a short test prompt. When the run finishes, open its
artifacts and download `lunyx-qwen-result`.

**Privacy:** this is a public repository. Treat workflow inputs, run metadata, logs
and artifacts as public. Send only non-sensitive test prompts; never include private
source code, credentials, personal data or confidential project information.
The workflow is manually dispatched and is not a permanent API server. The Lunyx
CLI does not yet dispatch jobs or retrieve artifacts automatically; that integration
is a later step.

## Safety model

- Never commit API keys, access tokens, passwords or private project data.
- Keep credentials in environment variables or GitHub Actions Secrets, not in prompts or config files.
- Model output is treated as untrusted text.
- The validation module only runs a fixed allowlist of tools; it does not execute commands suggested by the model.
- Review generated changes before applying them to a real project.

## Current scope (0.1)

Included: configuration, CLI, OpenAI-compatible provider, SQLite conversation memory, orchestration and safe quality-check invocation.

Not yet included: automatic repository indexing/RAG, GitHub Actions inference workers, multi-provider routing, autonomous file editing, or a cloud model account integration. These are planned milestones, not implemented features.

## Roadmap

- **0.2:** local model integration improvements and bounded project context.
- **0.3:** opt-in GitHub Actions CPU inference worker, with model weights downloaded during the job and results returned as artifacts.
- **0.4:** incremental code indexing and retrieval.
- **0.5:** review/fix loop with explicit approval and stronger validation.
- **1.0:** stable hybrid routing and documented resource limits.

## License

MIT. See [LICENSE](LICENSE).
