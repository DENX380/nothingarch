#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${NOTHINGARCH_REPO:-https://github.com/DENX380/nothingarch.git}"
TMP_DIR="$(mktemp -d /tmp/nothingarch-install.XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

if [[ "$EUID" -eq 0 ]]; then
    printf 'Запускайте установщик от обычного пользователя с правами sudo, а не от root.\n' >&2
    exit 1
fi

if [[ ! -f /etc/arch-release ]]; then
    printf 'Установщик предназначен для Arch Linux.\n' >&2
    exit 1
fi

if ! command -v git >/dev/null 2>&1; then
    sudo pacman -Sy --needed --noconfirm git
fi

printf '● Загрузка NothingArch 3.5 из %s...\n' "$REPO_URL"
git clone --depth 1 "$REPO_URL" "$TMP_DIR"
chmod +x "$TMP_DIR/scripts/install-on-arch.sh"
exec bash "$TMP_DIR/scripts/install-on-arch.sh" "$@"
