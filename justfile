default:
    @just --list

doctor:
    @for tool in uv python verilator yosys verible-verilog-lint dot gh; do command -v "$tool" || exit 1; done

setup: doctor
    uv sync --locked

fmt:
    cargo fmt
    uv run --locked ruff format verification tools .codex

lint:
    cargo fmt --check
    cargo clippy --locked --all-targets -- -D warnings
    uv run --locked ruff format --check verification tools .codex
    uv run --locked ruff check verification tools .codex

test:
    cargo test --locked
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
    cargo metadata --locked --no-deps --format-version 1 > /dev/null
    python3 -m json.tool architecture.json > /dev/null

trace:
    mkdir -p build
    cargo run --locked --bin trace > build/hits.csv

ci: setup check coverage docs-check integration synth feedback

# Browse the engineering guide at the URL printed by MkDocs
docs:
    uv run --locked mkdocs serve

# Validate the same Markdown and SVGs used on GitHub
docs-check:
    uv run --locked mkdocs build --strict

experiment: trace
    uv run --locked python tools/camera.py

integration: experiment
    uv run --locked python -m tools.replay

synth:
    uv run --locked python -m tools.instrument

feedback:
    cargo build --locked
    uv run --locked python -m tools.loop
