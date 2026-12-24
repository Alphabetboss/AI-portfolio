#!/bin/bash
set -e
cd "$(dirname "$0")"
command -v gh >/dev/null || { echo "Install GitHub CLI from https://cli.github.com/ and rerun."; exit 1; }
gh auth status || gh auth login --hostname github.com --web
gh api user --jq .login
read -r -p "Create a private GitHub repo under this account and push committed files? Type yes: " ok
[ "$ok" = yes ] || exit 0
gh repo create AI-Red-Team-Evaluation-Portfolio --private --source=. --remote=origin --push
gh repo view --web
