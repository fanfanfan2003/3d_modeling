#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
key=$1
view=$2
MCP_PYTHON=${MCP_PYTHON:-"$PWD/../scratch/modeling-venv/bin/python"}
if [ ! -x "$MCP_PYTHON" ]; then MCP_PYTHON=python; fi
export OPENBLAS_NUM_THREADS=1
export THREADS=${THREADS:-2}
if [ "${REUSE_MESH:-no}" != yes ]; then
    PYTHONPATH="$PWD/v3/src" "$MCP_PYTHON" -m people.prepare "$key"
fi
"$MCP_PYTHON" v3/mcp/client.py v3/src/people_stage.py "$key" "$view" "${3:-750}" "${4:-5}"
if [ "$view" != save ]; then
    IFS=',' read -r -a angles <<< "$view"
    for frame in "${angles[@]}"; do
        "$MCP_PYTHON" src/finish.py "work/v3/people/$key/$frame.png"
    done
fi
