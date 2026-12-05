#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

docker build -t nothingarch-builder -f "${REPO_ROOT}/docker/Dockerfile" "${REPO_ROOT}"
docker run --rm --privileged \
    -v "${REPO_ROOT}:/workspace" \
    -e OUT_DIR=/workspace/out \
    nothingarch-builder
