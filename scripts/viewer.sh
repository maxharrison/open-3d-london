#!/usr/bin/env bash
set -euo pipefail

./scripts/materials.sh
uv run --locked viewer/build.py
