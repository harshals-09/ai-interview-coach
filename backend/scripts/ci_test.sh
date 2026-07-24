#!/usr/bin/env bash
# ai-interview-coach/backend/scripts/ci_test.sh
# Runs the full test suite against an in-memory SQLite DB (no Postgres needed).
# Used in CI and can be run locally.
set -euo pipefail

echo "▶  Installing test deps…"
pip install -q pytest pytest-asyncio httpx

echo "▶  Running tests…"
pytest tests/ \
  --tb=short \
  -v \
  --strict-markers \
  -x   # stop on first failure in CI

echo "✅  All tests passed."
