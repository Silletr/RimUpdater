#!/usr/bin/env bash
set -e

python -m venv RimUpdaterVenv
RimUpdaterVenv/bin/python -m pip install poetry
echo "Using Pyton-environment: $VIRTUAL_ENV"
poetry install

case "$(basename "$SHELL")" in
fish) echo "Fish: Activate with: source RimUpdaterVenv/bin/activate.fish" ;;
*) echo "Bash/Zsh: Activate with: source RimUpdaterVenv/bin/activate" ;;
esac
