#!/usr/bin/env bash
# Put the models of one place into a finished map: ./scripts/patch.sh PLACE MAP NEW
set -euo pipefail

uv run --locked generator/src/patch.py "$@"
