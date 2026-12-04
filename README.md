# Drawing Puzzle Game

Drawing Puzzle Game (name will be refined later) is a game where players solve puzzles using drawing.

[Canvas page for ASE420](https://nku.instructure.com/courses/91834/pages/individual-project-page-of-tanner-andrews)
[Github page](https://wanner987.github.io/Drawing-Puzzle-Game/)

## Documentation

See Docs folder then project documention for user manual and architecture
See App folder for codebase

## Running the game

The game requires Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/).
From the repository root in Git Bash or WSL:

```sh
./run.sh
```

The script creates or updates `App/.venv`, installs the dependencies declared by
`App/pyproject.toml`, and starts the game. You can also run the game manually:

```sh
cd App
uv sync --python 3.12 --no-install-project
uv run --python 3.12 --no-sync python src/main.py
```

## Running tests

The repository currently provides unit tests under `Tests/`. The test runner uses Python's standard
`unittest` discovery, so no additional test package is required.

Run all currently available tests:

```sh
./run.sh test
./run.sh test unit
```

Use a test category explicitly:

```sh
./run.sh test unit
./run.sh test integration
./run.sh test regression
./run.sh test acceptance
./run.sh test all
```

- `unit` runs the unit tests in `Tests/unit`.
- `integration`, `regression`, and `acceptance` run tests from
  `Tests/integration/`, `Tests/regression/`, or `Tests/acceptance/` when those directories exist.
- `all` currently runs every test discovered in `Tests/`.

Place future test files under the matching directory and name them `test_*.py` so they are
discovered automatically.

To run the unit tests manually from the repository root:

```sh
cd App
export PYTHONPATH="$PWD/src"
uv run --python 3.12 --no-sync python -m unittest discover -s ../Tests/unit -p 'test_*.py'
```

