default:
    @just --list

doctor:
    @for tool in uv python verilator yosys verible-verilog-lint dot gh; do command -v "$tool" || exit 1; done

setup: doctor
    uv sync --locked

fmt:
    uv run --locked ruff format verification tools .codex

lint:
    uv run --locked ruff format --check verification tools .codex
    uv run --locked ruff check verification tools .codex

test:
    uv run --locked pytest -q

coverage:
    uv run --locked pytest --cov=tools --cov-branch

check: lint test architecture


review url:
    python3 tools/review.py review {{quote(url)}}

# Executes both revisions. Only use after reviewing the code.
reproduce url:
    python3 tools/review.py reproduce {{quote(url)}}

architecture:
    python3 -m json.tool architecture.json > /dev/null
ci: setup check coverage docs-check

# Browse the engineering guide at the URL printed by MkDocs
docs:
    uv run --locked mkdocs serve

# Validate the same Markdown and SVGs used on GitHub
docs-check:
    uv run --locked mkdocs build --strict
