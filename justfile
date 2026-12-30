default:
    @just --list

doctor:
    @for tool in uv python verilator yosys verible-verilog-lint dot gh; do command -v "$tool" || exit 1; done

setup: doctor
    uv sync --locked

fmt:
    uv run --locked ruff format verification .codex

lint:
    uv run --locked ruff format --check verification .codex
    uv run --locked ruff check verification .codex

test:
    uv run --locked pytest -q

coverage:
    uv run --locked pytest --cov=verification --cov-branch

check: lint test

ci: setup check coverage docs-check

# Browse the engineering guide at the URL printed by MkDocs
docs:
    uv run --locked mkdocs serve

# Validate the same Markdown and SVGs used on GitHub
docs-check:
    uv run --locked mkdocs build --strict
