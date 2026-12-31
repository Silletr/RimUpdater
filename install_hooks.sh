#!/bin/bash
set -e
cd "$(dirname "$0")"

echo '1. Installing pre-commit'
python -m venv RimUpdaterVenv
RimUpdaterVenv/bin/python -m pip install --only-binary :all: pre-commit
echo '✅ pre-commit installed'

echo ''
echo '2. Install pre-commit hooks'
RimUpdaterVenv/bin/pre-commit install
