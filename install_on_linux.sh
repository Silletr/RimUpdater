#!/usr/bin/env bash
set -e

python -m venv RimUpdaterVenv
RimUpdaterVenv/bin/python -m pip install poetry
echo "Using Pyton-environment: $VIRTUAL_ENV"
python -m pip install --only-binary :all: poetry
POETRY_INSTALLER_ONLY_BINARY=:all: poetry install

case "$(basename "$SHELL")" in
fish) echo "Fish: Activate with: source RimUpdaterVenv/bin/activate.fish" ;;
*) echo "Bash/Zsh: Activate with: source RimUpdaterVenv/bin/activate" ;;
esac
