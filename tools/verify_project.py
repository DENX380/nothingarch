#!/usr/bin/env python3
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AIROOTFS = ROOT / "archiso" / "airootfs"

LF_EXTENSIONS = {
    ".sh", ".conf", ".cfg", ".css", ".json", ".jsonc", ".rasi", ".qml",
    ".lua", ".txt", ".py", ".service", ".desktop", ".plymouth", ".script",
    ".yml", ".yaml", ".toml", ".ini", ".rules", ".preset", ".theme",
}
LF_NAMES = {
    "packages.x86_64", "Dockerfile", "os-release", "lsb-release", "hostname",
    "issue", "passwd", "shadow", "group", "gshadow", "grub", "10-wheel",
    ".zshrc", ".bashrc", "mimeapps.list", "nothing-theme", "nothing-terminal", "nothing-files", "nothing-clean-menu", "nothing-session-daemons", "nothing-sound", "nothing-screenshot",
    "nothing-powermenu", "nothing-live-check", "nothing-widgets",
    "nothing-control-center", "nothing-settings", "nothing-store",
    "nothing-ecosystem", "nothing-ear-ctl", "nothing-mesh-daemon",
    "nothing-proximity-daemon", "nothing-phone-mirror", "nothing-lan-share",
    "nothing-sys-tune", "nothing-widget-sdk", "nothing-vpn",
    "nothing-ai", "nothing-agentd", "nothing-driver-wizard", "nothing-vm", "nothing-doctor",
    "nothing-hw-detect", "nothing-power-profile", "nothing-display", "nothing-lid",
    "nothing-battery-watch", "nothingarch-install", "nothingarch-live-setup",
}


def strip_jsonc(raw: str) -> str:
    raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    raw = re.sub(r"^\s*//.*$", "", raw, flags=re.M)
    return raw


def normalize_lf() -> int:
    fixed = 0
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() in LF_EXTENSIONS or path.name in LF_NAMES:
            data = path.read_bytes()
            if b"\r\n" in data:
                path.write_bytes(data.replace(b"\r\n", b"\n"))
                fixed += 1
    return fixed


def check_python_syntax() -> list:
    errors = []
    py_files = list(ROOT.rglob("*.py")) + [
        AIROOTFS / "usr/local/bin/nothing-widgets",
        AIROOTFS / "usr/local/bin/nothing-control-center",
        AIROOTFS / "usr/local/bin/nothing-powermenu",
        AIROOTFS / "usr/local/bin/nothing-settings",
        AIROOTFS / "usr/local/bin/nothing-store",
        AIROOTFS / "usr/local/bin/nothing-ecosystem",
        AIROOTFS / "usr/local/bin/nothing-ear-ctl",
        AIROOTFS / "usr/local/bin/nothing-mesh-daemon",
        AIROOTFS / "usr/local/bin/nothing-proximity-daemon",
        AIROOTFS / "usr/local/bin/nothing-lan-share",
        AIROOTFS / "usr/local/bin/nothing-widget-sdk",
        AIROOTFS / "usr/local/bin/nothing-vpn",
        AIROOTFS / "usr/local/bin/nothing-ai",
        AIROOTFS / "usr/local/bin/nothing-agentd",
        AIROOTFS / "usr/local/bin/nothing-driver-wizard",
        AIROOTFS / "usr/local/bin/nothing-vm",
        AIROOTFS / "usr/local/bin/nothing-hw-detect",
        AIROOTFS / "usr/local/bin/nothing-session-daemons",
    ]
    for path in py_files:
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append(f"PYTHON_SYNTAX {path}: {exc}")
    return errors


def check_json_files() -> list:
    errors = []
    for path in list(ROOT.rglob("*.json")) + list(ROOT.rglob("*.jsonc")):
        try:
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".jsonc":
                text = strip_jsonc(text)
            json.loads(text)
        except Exception as exc:
            errors.append(f"JSON_ERROR {path}: {exc}")
    return errors


def check_packages() -> list:
    errors = []
    pkg_file = ROOT / "archiso" / "packages.x86_64"
    lines = [l.strip() for l in pkg_file.read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(lines) != len(set(lines)):
        dups = sorted({p for p in lines if lines.count(p) > 1})
        errors.append(f"DUPLICATE_PACKAGES: {dups}")
    for pkg in lines:
        if not re.fullmatch(r"[a-z0-9@._+-]+", pkg):
            errors.append(f"INVALID_PACKAGE_NAME: {pkg}")
    return errors


def check_profile_permissions() -> list:
    errors = []
    pdef = (ROOT / "archiso" / "profiledef.sh").read_text(encoding="utf-8")
    for rel in re.findall(r'\["(/[^"]+)"\]=', pdef):
        target = AIROOTFS / rel.lstrip("/")
        if not target.exists():
            errors.append(f"MISSING_PERMISSION_TARGET: {rel}")
    return errors


def check_required_assets() -> list:
    errors = []
    required = [
        AIROOTFS / "usr/share/fonts/TTF/Doto-Variable.ttf",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-liquid.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-liquid.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-shapes.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-shapes.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-glyph.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-glyph.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-silk.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-silk.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-prism.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-prism.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-orbit.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-orbit.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-aurora.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-aurora.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-matrix.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-matrix.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-monochrome.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-monochrome.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-dune.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-dune.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-grid.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-grid.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-dark-cosmos.png",
        AIROOTFS / "usr/share/backgrounds/nothingarch/nothing-light-cosmos.png",
        AIROOTFS / "usr/share/icons/nothingarch/album-placeholder.png",
        AIROOTFS / "usr/share/icons/nothingarch/nothingarch-logo.svg",
        AIROOTFS / "usr/share/icons/nothingarch/svg/wifi-light.svg",
        AIROOTFS / "usr/share/icons/nothingarch/svg/settings-light.svg",
        AIROOTFS / "usr/share/icons/nothingarch/svg/store-light.svg",
        AIROOTFS / "usr/share/icons/nothingarch/svg/ecosystem-light.svg",
        AIROOTFS / "usr/share/icons/nothingarch/svg/power-light.svg",
        AIROOTFS / "usr/share/applications/nothing-settings.desktop",
        AIROOTFS / "usr/share/applications/nothing-store.desktop",
        AIROOTFS / "usr/share/applications/nothing-ecosystem.desktop",
        AIROOTFS / "usr/share/applications/nothing-vpn.desktop",
        AIROOTFS / "usr/share/applications/nothing-ai.desktop",
        AIROOTFS / "usr/share/applications/nothing-vm.desktop",
        AIROOTFS / "usr/share/applications/nothing-driver-wizard.desktop",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/logo.png",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/throbber-00.png",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/throbber-23.png",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/lock.png",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/entry.png",
        AIROOTFS / "usr/share/plymouth/themes/nothingarch/bullet.png",
        AIROOTFS / "usr/share/grub/themes/nothingarch/background.png",
        AIROOTFS / "usr/share/grub/themes/nothingarch/select_c.png",
        AIROOTFS / "usr/share/grub/themes/nothingarch/select_w.png",
        AIROOTFS / "usr/share/grub/themes/nothingarch/select_e.png",
        ROOT / "archiso/grub/themes/nothingarch/background.png",
        ROOT / "archiso/grub/themes/nothingarch/theme.txt",
        AIROOTFS / "usr/share/sddm/themes/nothingarch/Main.qml",
        AIROOTFS / "usr/share/sddm/themes/nothingarch/assets/avatar.png",
        AIROOTFS / "usr/share/sounds/nothingarch/index.theme",
        AIROOTFS / "usr/share/sounds/nothingarch/stereo/desktop-login.wav",
        AIROOTFS / "usr/share/sounds/nothingarch/stereo/theme-switch.wav",
        AIROOTFS / "usr/share/sounds/nothingarch/stereo/message-new-instant.wav",
        AIROOTFS / "usr/share/sounds/nothingarch/stereo/screen-capture.wav",
        ROOT / "preview/index.html",
        ROOT / "preview/assets/Doto-Variable.ttf",
        ROOT / "preview/assets/nothing-dark-liquid.png",
        ROOT / "preview/assets/svg/settings-light.svg",
        ROOT / ".github/workflows/build-iso.yml",
        ROOT / "docker/Dockerfile",
    ]
    for path in required:
        if not path.exists() or path.stat().st_size == 0:
            errors.append(f"MISSING_ASSET: {path}")
    return errors


def check_shell_lf() -> list:
    errors = []
    for path in ROOT.rglob("*"):
        if path.is_file() and (path.suffix == ".sh" or path.name.startswith("nothing")):
            if path.suffix in {".png", ".svg", ".wav", ".ttf", ".txt", ".plymouth", ".script", ".iso", ".sha256", ".pf2", ".vdi", ".gz", ".tar"}:
                continue
            if b"\r\n" in path.read_bytes():
                errors.append(f"CRLF_FOUND: {path}")
    return errors


def main():
    fixed = normalize_lf()
    errors = []
    errors.extend(check_python_syntax())
    errors.extend(check_json_files())
    errors.extend(check_packages())
    errors.extend(check_profile_permissions())
    errors.extend(check_required_assets())
    errors.extend(check_shell_lf())

    total_files = sum(1 for p in ROOT.rglob("*") if p.is_file())
    print(f"NORMALIZED_LF: {fixed}")
    print(f"TOTAL_PROJECT_FILES: {total_files}")
    if errors:
        for err in errors:
            print("FAIL:", err)
        sys.exit(1)
    print("VERIFY_ALL_PASSED")


if __name__ == "__main__":
    main()
