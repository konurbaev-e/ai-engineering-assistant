# AI Engineering Assistant

A small, hands-on learning repository for building and evaluating LLM-backed applications with Python and the OpenAI API.

This is an **independent engineering lab**, not a production AI assistant or a deployed agent platform. The goal is to make LLM application behavior observable and testable: how context is supplied, how developer instructions shape responses, and how token usage, estimated cost, latency, and simple task-quality checks change between approaches.

## What is here

| Area | Experiment | What it demonstrates |
|---|---|---|
| API basics | `main.py`, `week-01/kotlin_hello_world.py` | Responses API calls, response text and usage metadata |
| Context management | `week-01/context_input_experiment.py` | Stateless input, manually serialized conversation history, and `previous_response_id` |
| Repeated comparison | `week-01/paired_context_input_experiment.py` | Paired 10-trial comparison with CSV output, token/cost/latency metrics, and deterministic task checks |
| Instruction adherence | `week-01/developer_instructions_experiment.py` | Multi-turn developer instructions and checks for required output constraints |
| Prompt variations | `week-01/question_answer_writer.py` | Comparing beginner-oriented and architect-oriented explanations |
| Local OpenAI-compatible endpoint | `week-01/question_answer_writer_strata.py`, `week-01/question_answer_writer_strata_streaming.py` | Non-streaming and streaming calls to a locally hosted compatible endpoint |

## Quick start

Requirements: Python 3.14.10 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env
```

Set your API key in the shell or in your local `.env` file (never commit it):

```bash
export OPENAI_API_KEY="your-api-key"
uv run python main.py
```

Run the unit tests:

```bash
uv run pytest
```

Run a repeatable context comparison:

```bash
uv run python week-01/paired_context_input_experiment.py
```

The comparison writes a timestamped CSV under `week-01/output/`. Generated outputs are intentionally git-ignored.

## Configuration and cost assumptions

The original exercises use a model identifier in source code and illustrative per-million-token prices. **Check the model identifier and current pricing for your own API account before running them.** Provider pricing changes; the printed cost is an estimate based on constants in each script, not a billing quote. Never commit API keys, response IDs that expose private data, or experiment outputs containing sensitive prompts.

For the local OpenAI-compatible scripts, configure `STRATA_API_KEY` and review the local `BASE_URL` / `MODEL` constants for your own environment. The default endpoint is loopback-only and is not a public service.

## How to interpret the experiments

- The context comparison measures observed API usage and latency for the tested requests. It does **not** establish that `previous_response_id` always saves tokens or money.
- The paired experiment alternates request order to reduce simple order effects, but ten trials are a small sample and network/model variance remains.
- Quality checks are deliberately narrow deterministic checks for a small Kotlin task. They are not a general LLM evaluation framework and do not measure semantic correctness comprehensively.
- The instruction experiment checks observable response properties. It is not a security benchmark and should not be used to claim prompt-injection resistance.

## AI-first engineering workflow

A reusable description of a human-directed, specification-driven workflow using Claude and OpenAI Codex across architecture exploration, parallel task-focused sessions, implementation, debugging, and independent code review: [`docs/ai-first-engineering-workflow.md`](docs/ai-first-engineering-workflow.md).

The document describes the engineering process without publishing employer-confidential code, prompts, or architecture details. It distinguishes AI-assisted software engineering from building a production AI product or autonomous agent platform.

## Project status and limitations

This repository is an evolving learning project. It currently demonstrates API usage, context handling, prompt/instruction experiments, and lightweight evaluation. It does not contain a production RAG pipeline, autonomous agent framework, deployed AI service, comprehensive evaluation suite, or production monitoring.

## Security

- Keep API keys in environment variables or an untracked `.env` file.
- Do not put credentials, private prompts, customer data, or employer-confidential material in this repository.
- Rotate any credential that has ever been committed, even if the commit was later removed.
- Review generated CSV/Markdown outputs before sharing them; they may contain prompts or model responses.

## Repository structure

```text
.
├── main.py
├── week-01/
│   ├── context_input_experiment.py
│   ├── developer_instructions_experiment.py
│   ├── kotlin_hello_world.py
│   ├── paired_context_input_experiment.py
│   └── question_answer_writer*.py
├── tests/
└── pyproject.toml
```

## License

No license has been added yet. Unless a license is added, standard copyright applies and reuse is not automatically granted.
