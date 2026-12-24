#!/bin/bash
cd "$(dirname "$0")" || exit 1
read -r -p "Model [gemma3:4b] or qwen3:1.7b: " model
python3 evaluate.py "${model:-gemma3:4b}" && open reports
read -r -p "Press Return to close."
