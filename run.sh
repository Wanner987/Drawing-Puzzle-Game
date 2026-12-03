#!/usr/bin/env bash
set -eu

if command -v uv >/dev/null 2>&1; then
    UV_BIN="$(command -v uv)"
elif command -v cmd.exe >/dev/null 2>&1; then
    UV_BIN="uv"
    UV_RUNNER="cmd.exe"
fi

if [ -z "${UV_BIN:-}" ]; then
    printf '%s\n' "uv is required. Install it from https://docs.astral.sh/uv/getting-started/installation/." >&2
    exit 1
fi

run_uv() {
    if [ "${UV_RUNNER:-}" = "cmd.exe" ]; then
        cmd.exe /d /c "$UV_BIN" "$@"
    else
        "$UV_BIN" "$@"
    fi
}

wait_for_confirmation() {
    printf '\nTest run finished. Press Enter to close this window.'
    read -r _ || true
}

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="$ROOT_DIR/App"
TESTS_DIR="$ROOT_DIR/Tests"
MODE="${1:-run}"

cd "$APP_DIR"
run_uv sync --python 3.12 --no-install-project

case "$MODE" in
    run)
        run_uv run --python 3.12 --no-sync python src/main.py
        ;;
    test|tests)
        TEST_TYPE="${2:-unit}"
        case "$TEST_TYPE" in
            unit)
                TEST_START="$TESTS_DIR/unit"
                ;;
            integration|regression|acceptance)
                TEST_START="$TESTS_DIR/$TEST_TYPE"
                if [ ! -d "$TEST_START" ]; then
                    printf "No %s tests are available yet.\n" "$TEST_TYPE" >&2
                    wait_for_confirmation
                    exit 0
                fi
                ;;
            all)
                TEST_START="$TESTS_DIR"
                ;;
            *)
                printf "Unknown test type: %s\n" "$TEST_TYPE" >&2
                printf "Expected: unit, integration, regression, acceptance, or all.\n" >&2
                exit 2
                ;;
        esac

        if command -v wslpath >/dev/null 2>&1; then
            SOURCE_DIR="$(wslpath -w "$APP_DIR/src")"
            if [ "$TEST_TYPE" = "all" ]; then
                UNIT_DIR="$(wslpath -w "$TESTS_DIR/unit")"
                INTEGRATION_DIR="$(wslpath -w "$TESTS_DIR/integration")"
                REGRESSION_DIR="$(wslpath -w "$TESTS_DIR/regression")"
                ACCEPTANCE_DIR="$(wslpath -w "$TESTS_DIR/acceptance")"
                set +e
                run_uv run --python 3.12 --no-sync python -c \
                    "import os, sys, unittest; sys.path.insert(0, r'$SOURCE_DIR'); starts=[r'$UNIT_DIR', r'$INTEGRATION_DIR', r'$REGRESSION_DIR', r'$ACCEPTANCE_DIR']; loader=unittest.defaultTestLoader; suite=unittest.TestSuite(loader.discover(start, pattern='test_*.py', top_level_dir=start) for start in starts if os.path.isdir(start)); result=unittest.TextTestRunner().run(suite); raise SystemExit(not result.wasSuccessful())"
                TEST_STATUS=$?
            else
                TEST_START="$(wslpath -w "$TEST_START")"
                set +e
                run_uv run --python 3.12 --no-sync python -c \
                    "import sys, unittest; sys.path.insert(0, r'$SOURCE_DIR'); suite=unittest.defaultTestLoader.discover(r'$TEST_START', pattern='test_*.py', top_level_dir=r'$TEST_START'); result=unittest.TextTestRunner().run(suite); raise SystemExit(not result.wasSuccessful())"
                TEST_STATUS=$?
            fi
        else
            export PYTHONPATH="$APP_DIR/src${PYTHONPATH:+:$PYTHONPATH}"
            set +e
            if [ "$TEST_TYPE" = "all" ]; then
                TEST_STATUS=0
                for TEST_START in "$TESTS_DIR/unit" "$TESTS_DIR/integration" "$TESTS_DIR/regression" "$TESTS_DIR/acceptance"; do
                    if [ -d "$TEST_START" ]; then
                        run_uv run --python 3.12 --no-sync python -m unittest discover \
                            -s "$TEST_START" -p 'test_*.py' || TEST_STATUS=$?
                    fi
                done
            else
                run_uv run --python 3.12 --no-sync python -m unittest discover \
                    -s "$TEST_START" -p 'test_*.py'
                TEST_STATUS=$?
            fi
        fi
        set -e
        wait_for_confirmation
        exit "$TEST_STATUS"
        ;;
    *)
        printf "Unknown mode: %s\n" "$MODE" >&2
        printf "Usage: ./run.sh [run|test [unit|integration|regression|acceptance|all]]\n" >&2
        exit 2
        ;;
esac
