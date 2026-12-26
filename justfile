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

ci: setup check coverage integration synth feedback

review url:
    python3 tools/review.py review {{quote(url)}}

# Executes both revisions. Only use after reviewing the code.
reproduce url:
    python3 tools/review.py reproduce {{quote(url)}}

architecture:
    cargo metadata --locked --no-deps --format-version 1
    python3 -m json.tool architecture.json

trace:
    mkdir -p build
    cargo run --locked --bin trace > build/hits.csv

experiment: trace
    uv run --locked python tools/camera.py

integration: experiment
    uv run --locked python tools/replay.py

synth:
    uv run --locked python -c "import runpy,subprocess; subprocess.run(['just','synth'],cwd=runpy.run_path('tools/replay.py')['checkout'](),check=True)"

feedback:
    cargo build --locked
    uv run --locked python tools/loop.py
