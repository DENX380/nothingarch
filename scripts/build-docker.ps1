$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

docker build -t nothingarch-builder -f (Join-Path $RepoRoot "docker\Dockerfile") $RepoRoot
docker run --rm --privileged `
    -v "${RepoRoot}:/workspace" `
    -e OUT_DIR=/workspace/out `
    nothingarch-builder
