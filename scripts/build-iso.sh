#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SRC_PROFILE="${REPO_ROOT}/archiso"
WORK_ROOT="${WORK_ROOT:-/tmp/nothingarch-work}"
STAGE_PROFILE="${WORK_ROOT}/profile"
MKARCHISO_WORK="${WORK_ROOT}/archiso-tmp"
OUT_DIR="${OUT_DIR:-${REPO_ROOT}/out}"

if [[ "$EUID" -ne 0 ]]; then
    printf 'Run this script as root (sudo ./scripts/build-iso.sh)\n' >&2
    exit 1
fi

for cmd in mkarchiso grub-mkfont openssl rsync; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        printf 'Missing required tool: %s\n' "$cmd" >&2
        exit 1
    fi
done

if [[ ! -f "${SRC_PROFILE}/airootfs/usr/share/backgrounds/nothingarch/nothing-dark-liquid.png" ]]; then
    python3 "${REPO_ROOT}/tools/generate_assets.py"
fi

rm -rf "$WORK_ROOT"
mkdir -p "$STAGE_PROFILE" "$MKARCHISO_WORK" "$OUT_DIR"
rsync -a "${SRC_PROFILE}/" "${STAGE_PROFILE}/"

find "$STAGE_PROFILE" -type f \( \
    -name '*.sh' -o -name '*.conf' -o -name '*.cfg' -o -name '*.css' -o \
    -name '*.json' -o -name '*.jsonc' -o -name '*.rasi' -o -name '*.qml' -o \
    -name '*.lua' -o -name '*.txt' -o -name '*.py' -o -name '*.service' -o \
    -name '*.desktop' -o -name '*.plymouth' -o -name '*.script' -o \
    -name 'packages.x86_64' -o -path '*/usr/local/bin/nothing*' \
\) -exec sed -i 's/\r$//' {} +

chmod 755 \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-theme" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-terminal" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-files" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-clean-menu" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-session-daemons" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-sound" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-screenshot" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-powermenu" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-live-check" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-widgets" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-control-center" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-settings" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-store" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-ecosystem" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-ear-ctl" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-mesh-daemon" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-proximity-daemon" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-phone-mirror" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-lan-share" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-sys-tune" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-widget-sdk" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-vpn" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-ai" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-agentd" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-driver-wizard" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-vm" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-doctor" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-hw-detect" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-power-profile" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-display" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-lid" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothing-battery-watch" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothingarch-install" \
    "${STAGE_PROFILE}/airootfs/usr/local/bin/nothingarch-live-setup"

DOTO_TTF="${STAGE_PROFILE}/airootfs/usr/share/fonts/TTF/Doto-Variable.ttf"
if [[ -f "$DOTO_TTF" ]]; then
    for grub_dir in "${STAGE_PROFILE}/grub/themes/nothingarch" "${STAGE_PROFILE}/airootfs/usr/share/grub/themes/nothingarch"; do
        grub-mkfont -s 20 -b -n "Doto Bold 20" -o "${grub_dir}/doto_bold_20.pf2" "$DOTO_TTF" || true
        grub-mkfont -s 15 -b -n "Doto Bold 15" -o "${grub_dir}/doto_bold_15.pf2" "$DOTO_TTF" || true
    done
fi

HASH="$(openssl passwd -6 nothing)"
cat > "${STAGE_PROFILE}/airootfs/etc/shadow" <<EOF
root:${HASH}:19800:0:99999:7:::
live:${HASH}:19800:0:99999:7:::
EOF

ln -sf /usr/share/zoneinfo/UTC "${STAGE_PROFILE}/airootfs/etc/localtime"
: > "${STAGE_PROFILE}/airootfs/etc/machine-id"

SYS_DIR="${STAGE_PROFILE}/airootfs/etc/systemd/system"
mkdir -p "${SYS_DIR}/multi-user.target.wants"
ln -sf /usr/lib/systemd/system/graphical.target "${SYS_DIR}/default.target"
ln -sf /usr/lib/systemd/system/sddm.service "${SYS_DIR}/display-manager.service"
ln -sf /usr/lib/systemd/system/NetworkManager.service "${SYS_DIR}/multi-user.target.wants/NetworkManager.service"
ln -sf /usr/lib/systemd/system/bluetooth.service "${SYS_DIR}/multi-user.target.wants/bluetooth.service"
ln -sf /usr/lib/systemd/system/power-profiles-daemon.service "${SYS_DIR}/multi-user.target.wants/power-profiles-daemon.service"
ln -sf /usr/lib/systemd/system/thermald.service "${SYS_DIR}/multi-user.target.wants/thermald.service"
ln -sf /etc/systemd/system/nothingarch-live-setup.service "${SYS_DIR}/multi-user.target.wants/nothingarch-live-setup.service"

MKARCHISO_BIN="$(command -v mkarchiso)"
if ! grep -q "uefi\.grub" "$MKARCHISO_BIN" 2>/dev/null; then
    sed -i "s/'bios.syslinux'/'bios.syslinux.mbr' 'bios.syslinux.eltorito'/g; s/'uefi.grub'/'uefi-x64.grub.esp' 'uefi-x64.grub.eltorito'/g" "${STAGE_PROFILE}/profiledef.sh"
fi

mkarchiso -v -w "$MKARCHISO_WORK" -o "$OUT_DIR" "$STAGE_PROFILE"

ISO_FILE="$(ls -1t "${OUT_DIR}"/nothingarch-*.iso | head -n 1)"
if [[ -f "$ISO_FILE" ]]; then
    sha256sum "$ISO_FILE" > "${ISO_FILE}.sha256"
    printf 'ISO_BUILD_COMPLETE: %s\n' "$ISO_FILE"
fi
