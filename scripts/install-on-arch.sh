#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
AIROOTFS="${REPO_ROOT}/archiso/airootfs"
LITE_MODE=0

for arg in "$@"; do
    case "$arg" in
        --lite|--low-end|--minimal)
            LITE_MODE=1
            ;;
        -h|--help)
            printf 'Использование: %s [--lite]\n' "$0"
            printf '  --lite  Облегчённая установка для слабых ПК (без QEMU, Ollama, scrcpy и KDE Connect)\n'
            exit 0
            ;;
    esac
done

if [[ "$EUID" -eq 0 ]]; then
    printf 'Запускайте скрипт от обычного пользователя с правами sudo, а не от root.\n' >&2
    exit 1
fi

if [[ ! -f /etc/arch-release ]]; then
    printf 'Установщик предназначен для Arch Linux.\n' >&2
    exit 1
fi

CORE_PACKAGES=(
    adwaita-icon-theme alsa-ucm-conf alsa-utils blueman bluez bluez-utils
    brightnessctl btop cliphist curl fastfetch file-roller firefox flatpak fontconfig foot
    git grim grub gsettings-desktop-schemas gtk3 gtk4 gtk4-layer-shell gvfs
    hypridle hyprland hyprlock hyprpolkitagent inter-font iwd libinput
    libnotify lm_sensors nautilus neovim network-manager-applet networkmanager
    noto-fonts noto-fonts-emoji pavucontrol pipewire pipewire-alsa
    pipewire-jack pipewire-pulse playerctl plymouth polkit
    power-profiles-daemon python python-gobject qt6-5compat qt6-declarative
    qt6-svg rofi sddm sing-box slurp sof-firmware starship swaybg swaync thermald
    timeshift ttf-jetbrains-mono-nerd ufw upower waybar
    wireguard-tools wireplumber wl-clipboard xdg-desktop-portal xdg-desktop-portal-gtk
    xdg-desktop-portal-hyprland xorg-server xorg-xwayland zram-generator zsh
    zsh-autosuggestions zsh-syntax-highlighting
)

EXTRA_PACKAGES=(
    android-tools edk2-ovmf gamemode kdeconnect ollama qemu-desktop scrcpy swtpm
)

PACKAGES=("${CORE_PACKAGES[@]}")
if [[ "$LITE_MODE" -eq 0 ]]; then
    PACKAGES+=("${EXTRA_PACKAGES[@]}")
fi

sudo pacman -Syu --needed --noconfirm "${PACKAGES[@]}"

sudo mkdir -p \
    /usr/share/fonts/TTF \
    /usr/share/backgrounds/nothingarch \
    /usr/share/sounds/nothingarch \
    /usr/share/plymouth/themes/nothingarch \
    /usr/share/sddm/themes/nothingarch \
    /usr/share/grub/themes/nothingarch \
    /usr/share/icons/nothingarch \
    /usr/local/lib/nothingarch \
    /etc/sddm.conf.d \
    /etc/plymouth \
    /etc/mkinitcpio.conf.d \
    /etc/sysctl.d \
    /etc/udev/rules.d \
    /etc/systemd/logind.conf.d \
    /etc/systemd/system.conf.d \
    /etc/systemd/coredump.conf.d \
    /etc/systemd/journald.conf.d \
    /etc/NetworkManager/conf.d \
    /etc/modprobe.d \
    /etc/wireplumber/wireplumber.conf.d

sudo cp -a "${AIROOTFS}/etc/systemd/logind.conf.d/10-laptop.conf" /etc/systemd/logind.conf.d/10-laptop.conf
sudo cp -a "${AIROOTFS}/etc/systemd/zram-generator.conf" /etc/systemd/zram-generator.conf
sudo cp -a "${AIROOTFS}/etc/systemd/system.conf.d/10-nothingarch-fast.conf" /etc/systemd/system.conf.d/10-nothingarch-fast.conf
sudo cp -a "${AIROOTFS}/etc/systemd/coredump.conf.d/10-nothingarch.conf" /etc/systemd/coredump.conf.d/10-nothingarch.conf
sudo cp -a "${AIROOTFS}/etc/systemd/journald.conf.d/10-nothingarch.conf" /etc/systemd/journald.conf.d/10-nothingarch.conf
sudo cp -a "${AIROOTFS}/etc/sysctl.d/99-nothingarch-perf.conf" /etc/sysctl.d/99-nothingarch-perf.conf
sudo cp -a "${AIROOTFS}/etc/udev/rules.d/60-nothingarch-iosched.rules" /etc/udev/rules.d/60-nothingarch-iosched.rules
sudo cp -a "${AIROOTFS}/etc/NetworkManager/conf.d/10-laptop-wifi.conf" /etc/NetworkManager/conf.d/10-laptop-wifi.conf
sudo cp -a "${AIROOTFS}/etc/modprobe.d/99-nobeep.conf" /etc/modprobe.d/99-nobeep.conf
sudo cp -a "${AIROOTFS}/etc/inputrc" /etc/inputrc
sudo cp -a "${AIROOTFS}/etc/wireplumber/wireplumber.conf.d/50-nothingarch-audio.conf" /etc/wireplumber/wireplumber.conf.d/50-nothingarch-audio.conf

sudo cp -a "${AIROOTFS}/usr/share/fonts/TTF/." /usr/share/fonts/TTF/
sudo cp -a "${AIROOTFS}/usr/share/backgrounds/nothingarch/." /usr/share/backgrounds/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/sounds/nothingarch/." /usr/share/sounds/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/plymouth/themes/nothingarch/." /usr/share/plymouth/themes/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/sddm/themes/nothingarch/." /usr/share/sddm/themes/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/grub/themes/nothingarch/." /usr/share/grub/themes/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/icons/nothingarch/." /usr/share/icons/nothingarch/
sudo cp -a "${AIROOTFS}/usr/share/applications/nothing-"*.desktop /usr/share/applications/
sudo cp -a "${AIROOTFS}/usr/local/lib/nothingarch/." /usr/local/lib/nothingarch/
sudo cp -a "${AIROOTFS}/usr/local/bin/nothing-"* /usr/local/bin/
sudo chmod 755 /usr/local/bin/nothing-*
sudo python3 -m compileall -q /usr/local/lib/nothingarch || true

if [[ -f /usr/share/fonts/TTF/Doto-Variable.ttf ]] && command -v grub-mkfont >/dev/null 2>&1; then
    sudo grub-mkfont -s 20 -b -n "Doto Bold 20" -o /usr/share/grub/themes/nothingarch/doto_bold_20.pf2 /usr/share/fonts/TTF/Doto-Variable.ttf || true
    sudo grub-mkfont -s 15 -b -n "Doto Bold 15" -o /usr/share/grub/themes/nothingarch/doto_bold_15.pf2 /usr/share/fonts/TTF/Doto-Variable.ttf || true
fi

BACKUP_DIR="$HOME/.nothingarch-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"
for item in hypr waybar foot rofi swaync fastfetch nothingarch gtk-3.0 gtk-4.0 starship.toml mimeapps.list; do
    if [[ -e "$HOME/.config/$item" ]]; then
        cp -a "$HOME/.config/$item" "$BACKUP_DIR/"
    fi
done
[[ -f "$HOME/.zshrc" ]] && cp -a "$HOME/.zshrc" "$BACKUP_DIR/"

mkdir -p "$HOME/.config"
cp -a "${AIROOTFS}/etc/skel/.config/." "$HOME/.config/"
cp -a "${AIROOTFS}/etc/skel/.zshrc" "$HOME/.zshrc"

if [[ "$LITE_MODE" -eq 1 ]]; then
    python3 - <<'PYEOF'
import json
from pathlib import Path
p = Path.home() / ".config" / "nothingarch" / "state.json"
p.parent.mkdir(parents=True, exist_ok=True)
st = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
st.update({
    "low_end_mode": True,
    "blur_size": 0,
    "blur_passes": 1,
    "animation_style": "minimal",
    "dock_magnify": False,
})
p.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PYEOF
fi

sudo cp -a "${AIROOTFS}/etc/sddm.conf.d/10-nothingarch.conf" /etc/sddm.conf.d/10-nothingarch.conf
sudo cp -a "${AIROOTFS}/etc/plymouth/plymouthd.conf" /etc/plymouth/plymouthd.conf

sudo tee /etc/mkinitcpio.conf.d/nothingarch.conf >/dev/null <<'EOF'
HOOKS=(base udev plymouth autodetect microcode modconf kms keyboard keymap consolefont block filesystems fsck)
EOF

sudo plymouth-set-default-theme nothingarch || true
sudo mkinitcpio -P

if [[ -f /etc/default/grub ]]; then
    sudo cp /etc/default/grub "/etc/default/grub.nothingarch.bak"
    if grep -q '^GRUB_THEME=' /etc/default/grub; then
        sudo sed -i 's|^GRUB_THEME=.*|GRUB_THEME="/usr/share/grub/themes/nothingarch/theme.txt"|' /etc/default/grub
    else
        echo 'GRUB_THEME="/usr/share/grub/themes/nothingarch/theme.txt"' | sudo tee -a /etc/default/grub >/dev/null
    fi
    if grep -q '^GRUB_CMDLINE_LINUX_DEFAULT=' /etc/default/grub && ! grep -q 'splash' /etc/default/grub; then
        sudo sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT="\([^"]*\)"/GRUB_CMDLINE_LINUX_DEFAULT="\1 quiet splash"/' /etc/default/grub
    fi
    if [[ -f /boot/grub/grub.cfg ]]; then
        sudo grub-mkconfig -o /boot/grub/grub.cfg
    fi
fi

sudo sed -i 's/^#Color/Color\nILoveCandy/; s/^#ParallelDownloads.*/ParallelDownloads = 8/' /etc/pacman.conf 2>/dev/null || true
sudo sysctl --system >/dev/null 2>&1 || true
sudo udevadm control --reload-rules >/dev/null 2>&1 || true
sudo systemctl enable sddm.service NetworkManager.service power-profiles-daemon.service fstrim.timer 2>/dev/null || true
sudo systemctl enable thermald.service 2>/dev/null || true
sudo systemctl disable systemd-networkd.service systemd-networkd.socket systemd-networkd-wait-online.service NetworkManager-wait-online.service man-db.timer 2>/dev/null || true
fc-cache -f
nothing-clean-menu || true
nothing-theme apply || true

if [[ "$SHELL" != "/usr/bin/zsh" ]]; then
    sudo chsh -s /usr/bin/zsh "$USER" || true
fi

printf '\n● NothingArch 3.5 установлена.\n'
printf '  Резервная копия старых конфигов: %s\n' "$BACKUP_DIR"
printf '  Перезагрузите компьютер для запуска SDDM и Hyprland.\n'
