#!/usr/bin/env bash
# MCP Cycles, multilayer EXR and matching review. Keep intermediates in work/.
# bash v3/render.sh v3/model/jiangyin-2025.blend work/v3/hd/2025 v3/renders/2025 station_walk 49 640 5
set -euo pipefail
cd "$(dirname "$0")/.."
scene=$1
cache=$2
published=$3
views=$4
count=${5:-1}
width=${6:-960}
samples=${7:-6}
MCP_PYTHON=${MCP_PYTHON:-"$PWD/../scratch/modeling-venv/bin/python"}
if [ ! -x "$MCP_PYTHON" ]; then MCP_PYTHON=python; fi
export OPENBLAS_NUM_THREADS=1
export THREADS=${THREADS:-2}
IFS=',' read -r -a names <<< "$views"
for view in "${names[@]}"; do
  "$MCP_PYTHON" v3/mcp/client.py v3/src/walkthrough.py "$scene" "$cache" "$view" "$count" "$width" "$samples"
  if [ "$count" -gt 1 ]; then
    "$MCP_PYTHON" v3/src/review.py "$cache/$view" "$published/$view"
    "$MCP_PYTHON" v3/src/contact.py "$published/$view" "$cache/$view" "$count"
  else
    "$MCP_PYTHON" v3/src/review.py "$cache" "$published" "$view"
  fi
done
