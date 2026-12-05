# NothingArch 3.5

<p align="center">
  <b>English</b> · <a href="README.ru.md">Русский</a>
</p>

A custom **Arch Linux** + **Hyprland (Wayland)** desktop operating system styled after **Nothing OS 3.0 + Liquid Glass**, tuned for both modern workstations and low-end hardware.

<p align="center">
  <img src="docs/screenshots/desktop.png" alt="NothingArch 3.5 Desktop" width="100%" />
</p>

## Gallery

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/monochrome.png" alt="Analog Clock & Monochrome 09" />
      <br /><sub><b>Analog Clock, Circular Calendar & 09 Monochrome</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/widgets-stacked.png" alt="Stacked Clock & 7-Dot Week Calendar" />
      <br /><sub><b>Nothing 3.0 Stacked Clock & 7-Dot Week Calendar</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/widgets-dune-pill.png" alt="Glass Pill Clock & Dune 10" />
      <br /><sub><b>Glass Pill Clock, Vinyl Player, Activity Rings & 10 Dune</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-widgets.png" alt="Clock & Widget Variations" />
      <br /><sub><b>Clock Styles & Nothing OS Widget Variations</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/control-center.png" alt="Control Center" />
      <br /><sub><b>Control Center (Super + A)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-animations.png" alt="Animation Settings" />
      <br /><sub><b>Animation Controls & Low-End PC Mode</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/settings-appearance.png" alt="Appearance & Accents" />
      <br /><sub><b>One-Click Style Presets & 9 Accent Colors</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/terminal.png" alt="Foot Terminal & Fastfetch" />
      <br /><sub><b>Foot Terminal, Zsh, Starship & Glyph Fastfetch</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/files.png" alt="Nautilus File Manager" />
      <br /><sub><b>File Manager (Nautilus GTK4)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/store.png" alt="App Store" />
      <br /><sub><b>App Store (Arch Repo + Flathub + Widget Builder)</b></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/launcher.png" alt="Rofi App Launcher" />
      <br /><sub><b>App Launcher (Rofi)</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/powermenu.png" alt="Power Menu" />
      <br /><sub><b>Power Menu (Super + Shift + E)</b></sub>
    </td>
  </tr>
</table>

## Quick Install on Arch Linux (One Command)

Run as a regular user with `sudo` privileges:

```bash
curl -fsSL https://raw.githubusercontent.com/DENX380/nothingarch/main/install.sh | bash
```

For low-end PCs (2–4 GB RAM — skips QEMU, Ollama, scrcpy, and KDE Connect, and enables `low_end_mode` automatically):

```bash
curl -fsSL https://raw.githubusercontent.com/DENX380/nothingarch/main/install.sh | bash -s -- --lite
```

Existing configs are automatically backed up to `~/.nothingarch-backup-*`.

---

## Building a Bootable Live ISO

### 1. Docker (Windows / Linux / macOS)

```powershell
.\scripts\build-docker.ps1
```

```bash
./scripts/build-docker.sh
```

### 2. Native Build on Arch Linux

```bash
sudo pacman -S --needed archiso grub freetype2 dosfstools mtools squashfs-tools libisoburn rsync openssl python python-pillow python-numpy
sudo ./scripts/build-iso.sh
```

The built `.iso` and `.sha256` will appear in `out/`. On the Live ISO, run `sudo nothingarch-install` to install to disk (UEFI GPT or BIOS MBR, `ext4` or `btrfs`).

> A ready-to-use GitHub Actions workflow for cloud ISO builds is included in [`scripts/build-iso.workflow.yml`](scripts/build-iso.workflow.yml).

---

## Features

- **Unified Wayland Desktop**: Hyprland, Waybar, Rofi, SwayNC, Foot (`zsh` + `starship`), and Nautilus (GTK4) synced across Dark & Light themes.
- **Nothing OS 3.0 Clocks & Widgets (`nothing-widgets`)**:
  - **5 Clock Styles**: *Nothing 3.0 Editorial*, *Analog Cairo Dial*, *Vertical Stacked*, *Glass Pill*, and optional *Dot-Matrix (Doto)*.
  - **Widget Variations**: Calendar (*Card / Circle / 7-Dot Week*), Quick Connect (*Tactile Circles / Pills / Minimal*), Media Player (*Vinyl Disc / Card / Pill*), and System Activity (*Circular Rings / Segmented Bar / Compact Strip*).
  - Drag-and-drop desktop layout editing (`Super + Shift + D`) + macOS-style dock magnification.
- **Settings Studio (`nothing-settings`)**:
  - 4 one-click full OS themes (*Nothing Classic*, *macOS Light*, *OLED Night*, *Lite for Low-End PCs*).
  - 9 accent colors, window border style/width, window opacity, dock size, and JSON profile export/import.
  - Dedicated **Animations** tab: physics presets (*macOS Springs / Snappy / Fluid / Minimal*), 50–200% speed slider, window/workspace transition styles, and Low-End PC Mode toggle.
  - **12 built-in wallpaper collections** (Dark & Light pairs, 24 files) plus custom photo upload.
- **Control Center (`Super + A`)**: Wi-Fi, Bluetooth, vertical Volume / Brightness / Mic pill sliders, Power Profile, Display Scale, Region Screenshot, Clipboard History, and Do Not Disturb.
- **Low-End PC Optimizations**: ZRAM (`zstd`, `min(ram, 8192)`), `vm.swappiness=100`, `udev` I/O scheduler rules (`none` NVMe / `mq-deadline` SSD / `bfq` HDD), on-demand ecosystem daemons (`~985 MB` idle RAM), and 1-click system cache cleaner.
- **Built-in GTK4 Apps**: Settings, App Store (`pacman` + Flathub + Custom Widget Builder), Glyph Connect, Sing-Box VPN client, VM Studio (KVM/QEMU), OS AI Agent (local Ollama & OpenAI-compatible APIs), and Hardware Driver Wizard.
- **Full Branded Boot Stack**: GRUB → Plymouth → SDDM (Qt6 QML).

---

## Keybindings

| Shortcut | Action |
| :--- | :--- |
| `Super + Space` / `Super + D` | App Launcher (Rofi) |
| `Super + Return` | Terminal (`foot` + `zsh` + `starship`) |
| `Super + E` | File Manager (`nautilus`) |
| `Super + B` | Browser (`firefox`) |
| `Super + A` | Control Center |
| `Super + ,` | Settings |
| `Super + S` | App Store |
| `Super + G` | Glyph Connect |
| `Super + U` | VPN Client |
| `Super + I` | OS AI Agent |
| `Super + Shift + D` | Edit Desktop Widget Layout |
| `Super + Shift + T` | Toggle Dark / Light Theme |
| `Super + Shift + W` | Next Wallpaper |
| `Super + V` | Clipboard History (`cliphist`) |
| `Super + Shift + S` / `Print` | Area Screenshot |
| `Super + L` | Lock Screen (`hyprlock`) |
| `Super + Shift + E` | Power Menu |
| `Super + Q` | Close Active Window |
| `Alt + Shift` | Switch Keyboard Layout (US / RU) |

## Live ISO Credentials

User `live`, password `nothing` (automatically removed after installing to disk with `nothingarch-install`).
