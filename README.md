# ai-engineering-assistant
AI Engineering Assistant

## Development setup

Install [Git](https://git-scm.com/install/) and [uv](https://docs.astral.sh/uv/getting-started/installation/).
Python 3.12 or newer is required; uv can install Python if it is not already available.

Clone the repository with Git, then from the repository directory run:

```sh
uv sync
uv run pytest
```

`uv sync` installs the OpenAI Python SDK and Pydantic, as well as pytest for
development, using the committed lockfile. There are no tests yet; pytest
returns exit code 5 until tests are added.

If you use the OpenAI API, set `OPENAI_API_KEY` in your environment. Do not
commit API keys or local `.env` files.
