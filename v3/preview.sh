#!/usr/bin/env bash
# From any directory: bash v3/preview.sh station 2025 station 720 3
set -euo pipefail
cd "$(dirname "$0")/.."
tile=$1
year=$2
view=$3
width=${4:-740}
samples=${5:-3}
export OPENBLAS_NUM_THREADS=1
export BLENDER_USER_RESOURCES=${BLENDER_USER_RESOURCES:-"$PWD/work/blender"}
export PYTHONPATH="$PWD/../scratch/lib:$PWD/v3/src:$PWD/v2/src:$PWD/src:${PYTHONPATH:-}"
if [ "${REUSE_MESH:-no}" != yes ]; then
  python v3/src/detail.py "$tile" "$year"
fi
# Send scene operations through MCP for Blender. No direct Blender script invocations.
MCP_PYTHON=${MCP_PYTHON:-"$PWD/../scratch/modeling-venv/bin/python"}
if [ ! -x "$MCP_PYTHON" ]; then MCP_PYTHON=python; fi
env -u PYTHONPATH "$MCP_PYTHON" v3/mcp/client.py v3/src/look.py "$tile" "$year" "$view" "$width" "$samples"
if [ "$view" != save ]; then
  IFS=',' read -r -a views <<< "$view"
  for angle in "${views[@]}"; do
    python src/finish.py "work/v3/$tile/$year/$angle.png"
  done
fi
