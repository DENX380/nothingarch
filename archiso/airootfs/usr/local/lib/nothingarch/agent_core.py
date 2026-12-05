import ast
import copy
import datetime
import json
import os
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

from theme_css import ACCENT_PRESETS, LAYOUT_PRESETS, load_hardware, load_state, save_state

AGENT_DIR = Path.home() / ".config" / "nothingarch"
AGENT_CFG_PATH = AGENT_DIR / "ai_config.json"
AGENT_LOG_PATH = AGENT_DIR / "agent_history.json"
SNAPSHOT_DIR = AGENT_DIR / "agent_snapshots"
CUSTOM_WIDGETS_DIR = AGENT_DIR / "custom_widgets"
USER_CSS_PATH = AGENT_DIR / "user-custom.css"
USER_HYPR_EXT = Path.home() / ".config" / "hypr" / "user-extensions.lua"
LOCAL_BIN_DIR = Path.home() / ".local" / "bin"
LOCAL_APPS_DIR = Path.home() / ".local" / "share" / "applications"

DEFAULT_AI_CFG = {
    "provider": "ollama",
    "model": "qwen2.5:3b",
    "ollama_url": "http://127.0.0.1:11434",
    "api_url": "https://api.openai.com/v1/chat/completions",
    "api_key": "",
    "mode": "agent",
    "autonomy": "smart",
}

SMALL_LOCAL_MODELS = [
    ("qwen2.5:3b", "Qwen 2.5 3B (~2 ГБ ОЗУ • Быстрый агент)"),
    ("gemma3:4b", "Gemma 3 4B (~3 ГБ ОЗУ • Умный агент)"),
    ("llama3.2:3b", "Llama 3.2 3B (~2 ГБ ОЗУ • Лёгкий)"),
    ("qwen2.5-coder:7b", "Qwen 2.5 Coder 7B (~5 ГБ • Дописывает код)"),
]

BAR_STYLES = {"island", "split", "bar", "minimal"}
DOCK_STYLES = {"glass_pill", "windows_bar", "nothing_dots", "compact_rail"}
WALL_STYLES = {"liquid", "shapes", "glyph", "silk", "prism", "orbit", "aurora", "matrix", "monochrome", "dune", "grid", "cosmos", "custom"}
ACCENT_ALIAS = {
    "red": "#d71921",
    "красный": "#d71921",
    "white": "#e8eaf0",
    "белый": "#e8eaf0",
    "монохром": "#e8eaf0",
    "ice": "#3b9eff",
    "blue": "#3b9eff",
    "синий": "#3b9eff",
    "голубой": "#3b9eff",
    "emerald": "#26c978",
    "green": "#26c978",
    "зелёный": "#26c978",
    "изумруд": "#26c978",
    "amber": "#f59e0b",
    "orange": "#f59e0b",
    "янтарь": "#f59e0b",
    "titanium": "#9ca3af",
    "титан": "#9ca3af",
    "violet": "#a855f7",
    "фиолетовый": "#a855f7",
    "coral": "#ff5a5f",
    "коралл": "#ff5a5f",
    "cyan": "#06b6d4",
    "бирюза": "#06b6d4",
}


def load_ai_cfg() -> dict:
    cfg = dict(DEFAULT_AI_CFG)
    try:
        cfg.update(json.loads(AGENT_CFG_PATH.read_text(encoding="utf-8")))
    except Exception:
        pass
    return cfg


def save_ai_cfg(cfg: dict) -> None:
    AGENT_CFG_PATH.parent.mkdir(parents=True, exist_ok=True)
    AGENT_CFG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def check_ollama_status(base_url: str = "http://127.0.0.1:11434") -> dict:
    try:
        with urllib.request.urlopen(f"{base_url.rstrip('/')}/api/tags", timeout=0.6) as r:
            data = json.loads(r.read().decode("utf-8"))
            models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
            return {"running": True, "models": models}
    except Exception:
        return {"running": False, "models": []}


def start_ollama_service() -> tuple:
    if check_ollama_status().get("running"):
        return True, "Ollama уже запущен."
    if not shutil.which("ollama"):
        return False, "Пакет ollama не установлен."
    try:
        subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True, "Сервер Ollama запускается в фоне..."
    except Exception as exc:
        return False, f"Ошибка запуска Ollama: {exc}"


def pull_ollama_model(model: str, on_line=None) -> tuple:
    if not shutil.which("ollama"):
        return False, "Ollama не установлен."
    try:
        proc = subprocess.Popen(
            ["ollama", "pull", model],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="ignore",
        )
        last = ""
        if proc.stdout:
            for raw in proc.stdout:
                line = raw.strip()
                if line:
                    last = line
                    if on_line:
                        on_line(line)
        rc = proc.wait()
        if rc == 0:
            return True, f"Модель {model} готова к работе."
        return False, last or f"Не удалось загрузить {model}."
    except Exception as exc:
        return False, str(exc)


def list_snapshots() -> list:
    if not SNAPSHOT_DIR.exists():
        return []
    out = []
    for p in sorted([d for d in SNAPSHOT_DIR.iterdir() if d.is_dir()], reverse=True):
        meta = {"id": p.name, "label": "Изменение ОС", "time": p.name}
        mf = p / "meta.json"
        if mf.exists():
            try:
                meta.update(json.loads(mf.read_text(encoding="utf-8")))
            except Exception:
                pass
        out.append(meta)
    return out


def list_ollama_models(base_url: str) -> list:
    st = check_ollama_status(base_url)
    if st["models"]:
        return st["models"]
    return [m[0] for m in SMALL_LOCAL_MODELS]


def load_history() -> list:
    try:
        data = json.loads(AGENT_LOG_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def append_history(entry: dict) -> None:
    hist = load_history()
    hist.append(entry)
    hist = hist[-60:]
    AGENT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    AGENT_LOG_PATH.write_text(json.dumps(hist, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def create_snapshot(label: str = "agent") -> str:
    snap_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:20]
    snap = SNAPSHOT_DIR / snap_id
    snap.mkdir(parents=True, exist_ok=True)
    state_file = AGENT_DIR / "state.json"
    if state_file.exists():
        shutil.copy2(state_file, snap / "state.json")
    if USER_CSS_PATH.exists():
        shutil.copy2(USER_CSS_PATH, snap / "user-custom.css")
    if USER_HYPR_EXT.exists():
        shutil.copy2(USER_HYPR_EXT, snap / "user-extensions.lua")
    if CUSTOM_WIDGETS_DIR.exists():
        shutil.copytree(CUSTOM_WIDGETS_DIR, snap / "custom_widgets", dirs_exist_ok=True)
    (snap / "meta.json").write_text(
        json.dumps({"id": snap_id, "label": label, "time": datetime.datetime.now().isoformat()}, ensure_ascii=False),
        encoding="utf-8",
    )
    snaps = sorted([p for p in SNAPSHOT_DIR.iterdir() if p.is_dir()])
    for old in snaps[:-20]:
        shutil.rmtree(old, ignore_errors=True)
    return snap_id


def rollback_snapshot(snap_id: str = "") -> tuple:
    if not SNAPSHOT_DIR.exists():
        return False, "Нет сохранённых точек отката."
    snaps = sorted([p for p in SNAPSHOT_DIR.iterdir() if p.is_dir()])
    if not snaps:
        return False, "Нет сохранённых точек отката."
    target = (SNAPSHOT_DIR / snap_id) if snap_id and (SNAPSHOT_DIR / snap_id).exists() else snaps[-1]
    if (target / "state.json").exists():
        shutil.copy2(target / "state.json", AGENT_DIR / "state.json")
    if (target / "user-custom.css").exists():
        shutil.copy2(target / "user-custom.css", USER_CSS_PATH)
    elif USER_CSS_PATH.exists():
        USER_CSS_PATH.unlink()
    if (target / "user-extensions.lua").exists():
        USER_HYPR_EXT.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target / "user-extensions.lua", USER_HYPR_EXT)
    elif USER_HYPR_EXT.exists():
        USER_HYPR_EXT.unlink()
    if (target / "custom_widgets").exists():
        if CUSTOM_WIDGETS_DIR.exists():
            shutil.rmtree(CUSTOM_WIDGETS_DIR, ignore_errors=True)
        shutil.copytree(target / "custom_widgets", CUSTOM_WIDGETS_DIR, dirs_exist_ok=True)
    _apply_os_theme()
    shutil.rmtree(target, ignore_errors=True)
    return True, f"Система откачена к снимку {target.name}."


def _apply_os_theme() -> None:
    try:
        subprocess.Popen(["nothing-theme", "apply"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _run_bg(cmd: list) -> None:
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _safe_slug(raw: str, fallback: str = "ext") -> str:
    slug = re.sub(r"[^a-z0-9_]+", "_", raw.lower().strip()).strip("_")
    return slug[:32] or fallback


def get_compact_os_context() -> dict:
    st = load_state()
    hw = load_hardware(st)
    custom_ids = []
    if CUSTOM_WIDGETS_DIR.exists():
        custom_ids = [p.stem for p in sorted(CUSTOM_WIDGETS_DIR.glob("*.json"))]
    return {
        "theme": st.get("theme"),
        "wallpaper": st.get("wallpaper"),
        "accent": st.get("accent"),
        "glass_opacity": st.get("glass_opacity"),
        "blur_size": st.get("blur_size"),
        "rounding": st.get("rounding"),
        "bar_style": st.get("bar_style"),
        "bar_autohide": st.get("bar_autohide"),
        "dock_style": st.get("dock_style"),
        "dock_autohide": st.get("dock_autohide"),
        "dock_visible": st.get("dock_visible"),
        "widget_opacity": st.get("widget_opacity"),
        "widget_surface": st.get("widget_surface"),
        "agent_silent_mode": st.get("agent_silent_mode"),
        "device": hw.get("effective"),
        "custom_widgets": custom_ids,
    }


def build_agent_system_prompt() -> str:
    ctx = json.dumps(get_compact_os_context(), ensure_ascii=False)
    return (
        "Ты — Nothing OS Agent, встроенное ядро управления ОС NothingArch Linux.\n"
        f"Текущее состояние ОС: {ctx}\n"
        "Всегда отвечай СТРОГО одним JSON-объектом без markdown:\n"
        '{"say":"краткий ответ по-русски","actions":[{"tool":"...","args":{...}}]}\n'
        "Доступные инструменты (tool):\n"
        '1. set_theme: {"theme":"dark|light","accent":"red|ice|emerald|amber|white|titanium|#hex","glass_opacity":0.25..0.9,"blur_size":0..16,"rounding":8..32,"gaps":0..24,"clock_font":"Doto|Inter|JetBrainsMono Nerd Font"}\n'
        '2. set_wallpaper: {"style":"liquid|shapes|glyph|silk|prism|orbit|aurora|matrix|custom","path":""}\n'
        '3. configure_bars: {"bar_style":"island|split|bar|minimal","bar_autohide":true|false,"dock_style":"glass_pill|windows_bar|nothing_dots|compact_rail","dock_autohide":true|false,"dock_visible":true|false}\n'
        '4. manage_widget: {"op":"add_preset|create_custom|remove|layout|toggle","id":"nothing_weather|...","title":"","command":"","subtitle":"","style":"glass|dot|inverted|crimson","size":"1x1|2x1|2x2","layout":"classic|minimal|studio","enabled":true|false}\n'
        '5. tune_system: {"cpu_governor":"schedutil|performance|powersave","swappiness":10|60|100,"dns":"auto|cloudflare|quad9|adguard","ufw":"on|off","device_mode":"auto|laptop|desktop","animation_style":"mac_spring|snappy|minimal"}\n'
        '6. extend_os: {"kind":"widget|css|hypr_bind|script","name":"slug","title":"","code":"код","command":"","style":"glass|crimson|inverted|dot","interval":5}\n'
        '7. launch_app: {"app":"nothing-vpn|nothing-vm|nothing-store|nothing-ecosystem|nothing-settings|nothing-driver-wizard|firefox|kitty|thunar"}\n'
        '8. rollback_last: {}\n'
        "Если пользователь просит изменить внешний вид, панели, виджеты или дописать новую функцию — обязательно добавь нужные actions."
    )


def _normalize_accent(val: str) -> str:
    s = str(val or "").strip().lower()
    if s in ACCENT_ALIAS:
        return ACCENT_ALIAS[s]
    if re.fullmatch(r"#[0-9a-f]{6}", s):
        return s
    return "#d71921"


def execute_action(action: dict, autonomy: str = "smart") -> dict:
    tool = str(action.get("tool", "")).strip()
    args = action.get("args", {})
    if not isinstance(args, dict):
        args = {}

    if tool == "set_theme":
        st = load_state()
        if args.get("theme") in {"dark", "light"}:
            st["theme"] = args["theme"]
        if args.get("accent"):
            st["accent"] = _normalize_accent(args["accent"])
        if "glass_opacity" in args:
            try:
                v = float(args["glass_opacity"])
                if v > 1.0:
                    v = v / 100.0
                st["glass_opacity"] = round(max(0.25, min(0.90, v)), 2)
            except Exception:
                pass
        if "blur_size" in args:
            try:
                st["blur_size"] = max(0, min(16, int(args["blur_size"])))
            except Exception:
                pass
        if "rounding" in args:
            try:
                st["rounding"] = max(8, min(32, int(args["rounding"])))
            except Exception:
                pass
        if "gaps" in args:
            try:
                g = max(0, min(24, int(args["gaps"])))
                st["gaps_in"] = g
                st["gaps_out"] = max(6, g * 2)
            except Exception:
                pass
        if args.get("clock_font") in {"Doto", "Inter", "JetBrainsMono Nerd Font"}:
            st["clock_font"] = args["clock_font"]
        save_state(st)
        _apply_os_theme()
        return {"ok": True, "tool": tool, "summary": f"Тема: {st['theme']}, акцент {st['accent']}, стекло {int(st['glass_opacity']*100)}%"}

    if tool == "set_wallpaper":
        style = str(args.get("style", "liquid")).strip().lower()
        path = str(args.get("path", "")).strip()
        if style not in WALL_STYLES:
            style = "liquid"
        st = load_state()
        if style == "custom" and path and Path(path).exists():
            st["custom_wallpaper"] = path
            st["wallpaper"] = "custom"
        else:
            st["wallpaper"] = style if style != "custom" else "liquid"
        save_state(st)
        _apply_os_theme()
        return {"ok": True, "tool": tool, "summary": f"Обои изменены на {st['wallpaper']}"}

    if tool == "configure_bars":
        st = load_state()
        if args.get("bar_style") in BAR_STYLES:
            st["bar_style"] = args["bar_style"]
        if "bar_autohide" in args:
            st["bar_autohide"] = bool(args["bar_autohide"])
        if args.get("dock_style") in DOCK_STYLES:
            st["dock_style"] = args["dock_style"]
        if "dock_autohide" in args:
            st["dock_autohide"] = bool(args["dock_autohide"])
        if "dock_visible" in args:
            st["dock_visible"] = bool(args["dock_visible"])
        save_state(st)
        _apply_os_theme()
        return {
            "ok": True,
            "tool": tool,
            "summary": f"Верх: {st['bar_style']} (скрытие: {'вкл' if st['bar_autohide'] else 'выкл'}), Док: {st['dock_style']} (скрытие: {'вкл' if st['dock_autohide'] else 'выкл'})",
        }

    if tool == "manage_widget":
        op = str(args.get("op", "add_preset")).strip()
        if op == "add_preset":
            wid = str(args.get("id", "nothing_weather")).strip()
            res = subprocess.run(["nothing-widget-sdk", "add-preset", wid], capture_output=True, text=True)
            return {"ok": res.returncode == 0, "tool": tool, "summary": f"Добавлен виджет Nothing OS: {wid}"}
        if op == "create_custom":
            wid = _safe_slug(str(args.get("id") or args.get("title") or "ai_widget"), "ai_widget")
            manifest = {
                "id": wid,
                "title": str(args.get("title", "АГЕНТ ИИ"))[:28],
                "subtitle": str(args.get("subtitle", "Создано Nothing OS Agent"))[:48],
                "style": str(args.get("style", "glass")) if args.get("style") in {"glass", "dot", "inverted", "crimson"} else "glass",
                "size": str(args.get("size", "2x1")) if args.get("size") in {"1x1", "2x1", "2x2"} else "2x1",
                "command": str(args.get("command", "date +%H:%M")),
                "interval": max(1, min(3600, int(args.get("interval", 10)))),
                "x": int(args.get("x", 1020)),
                "y": int(args.get("y", 72)),
                "enabled": True,
            }
            CUSTOM_WIDGETS_DIR.mkdir(parents=True, exist_ok=True)
            (CUSTOM_WIDGETS_DIR / f"{wid}.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            _apply_os_theme()
            return {"ok": True, "tool": tool, "summary": f"Создан виджет «{manifest['title']}» ({manifest['style']})"}
        if op == "remove":
            wid = _safe_slug(str(args.get("id", "")), "")
            if wid:
                subprocess.run(["nothing-widget-sdk", "remove", wid], capture_output=True, text=True)
                return {"ok": True, "tool": tool, "summary": f"Удалён виджет {wid}"}
        if op == "layout":
            lay = str(args.get("layout", "classic"))
            if lay in LAYOUT_PRESETS:
                st = load_state()
                st["widgets"] = copy.deepcopy(LAYOUT_PRESETS[lay])
                save_state(st)
                _apply_os_theme()
                return {"ok": True, "tool": tool, "summary": f"Применена раскладка виджетов: {lay}"}
        if op == "toggle":
            wid = str(args.get("id", ""))
            st = load_state()
            if wid in st.get("widgets", {}):
                st["widgets"][wid]["enabled"] = bool(args.get("enabled", True))
                save_state(st)
                _apply_os_theme()
                return {"ok": True, "tool": tool, "summary": f"Виджет {wid}: {'вкл' if st['widgets'][wid]['enabled'] else 'выкл'}"}
        if op == "style":
            st = load_state()
            if "opacity" in args:
                v = float(args["opacity"])
                if v > 1.0:
                    v = v / 100.0
                st["widget_opacity"] = round(max(0.0, min(0.96, v)), 2)
            if "radius" in args:
                st["widget_radius"] = max(8, min(34, int(args["radius"])))
            if "border_opacity" in args:
                bv = float(args["border_opacity"])
                if bv > 1.0:
                    bv = bv / 100.0
                st["widget_border_opacity"] = round(max(0.0, min(0.65, bv)), 2)
            if args.get("surface") in {"glass", "tinted", "dotmatrix", "minimal"}:
                st["widget_surface"] = args["surface"]
            save_state(st)
            _apply_os_theme()
            return {"ok": True, "tool": tool, "summary": f"Виджеты: прозрачность {int(st['widget_opacity']*100)}%, стиль {st['widget_surface']}"}
        return {"ok": False, "tool": tool, "summary": "Неизвестная операция виджета"}

    if tool == "tune_system":
        done = []
        st = load_state()
        changed_state = False
        if args.get("device_mode") in {"auto", "laptop", "desktop"}:
            st["device_mode"] = args["device_mode"]
            changed_state = True
            done.append(f"профиль={args['device_mode']}")
        if args.get("animation_style") in {"mac_spring", "snappy", "minimal"}:
            st["animation_style"] = args["animation_style"]
            changed_state = True
            done.append(f"анимации={args['animation_style']}")
        if "gestures_enabled" in args:
            st["gestures_enabled"] = bool(args["gestures_enabled"])
            changed_state = True
        if changed_state:
            save_state(st)
            _apply_os_theme()
        if args.get("cpu_governor") in {"schedutil", "performance", "powersave"}:
            _run_bg(["nothing-sys-tune", "governor", args["cpu_governor"]])
            done.append(f"CPU={args['cpu_governor']}")
        if str(args.get("swappiness", "")) in {"10", "60", "100"}:
            _run_bg(["nothing-sys-tune", "swappiness", str(args["swappiness"])])
            done.append(f"swappiness={args['swappiness']}")
        if args.get("dns") in {"auto", "cloudflare", "quad9", "adguard"}:
            _run_bg(["nothing-sys-tune", "dns", args["dns"]])
            done.append(f"DNS={args['dns']}")
        if args.get("ufw") in {"on", "off"}:
            _run_bg(["nothing-sys-tune", "ufw", args["ufw"]])
            done.append(f"UFW={args['ufw']}")
        return {"ok": True, "tool": tool, "summary": "Тюнинг ОС: " + (", ".join(done) or "применено")}

    if tool == "extend_os":
        kind = str(args.get("kind", "widget")).strip()
        name = _safe_slug(str(args.get("name") or args.get("title") or "custom"), "custom")
        code = str(args.get("code", "")).strip()
        if kind == "css":
            if not code:
                return {"ok": False, "tool": tool, "summary": "Пустой CSS-блок"}
            USER_CSS_PATH.parent.mkdir(parents=True, exist_ok=True)
            prev = USER_CSS_PATH.read_text(encoding="utf-8") if USER_CSS_PATH.exists() else ""
            USER_CSS_PATH.write_text(prev + "\n" + code + "\n", encoding="utf-8")
            _apply_os_theme()
            return {"ok": True, "tool": tool, "summary": f"Дописано CSS-расширение ({name}) и применено к интерфейсу"}
        if kind == "hypr_bind":
            if not code:
                return {"ok": False, "tool": tool, "summary": "Пустое правило Hyprland"}
            USER_HYPR_EXT.parent.mkdir(parents=True, exist_ok=True)
            prev = USER_HYPR_EXT.read_text(encoding="utf-8") if USER_HYPR_EXT.exists() else ""
            USER_HYPR_EXT.write_text(prev + "\n" + code + "\n", encoding="utf-8")
            _run_bg(["hyprctl", "reload"])
            return {"ok": True, "tool": tool, "summary": f"Дописано расширение Hyprland ({name}) в user-extensions.lua"}
        if kind in {"script", "widget"}:
            LOCAL_BIN_DIR.mkdir(parents=True, exist_ok=True)
            cmd_to_run = str(args.get("command", "")).strip()
            if code:
                script_path = LOCAL_BIN_DIR / f"nothing-ext-{name}"
                is_py = "import " in code or "def " in code or code.startswith("#!/usr/bin/env python")
                if is_py:
                    full_code = code if code.startswith("#!") else "#!/usr/bin/env python3\n" + code
                    try:
                        ast.parse(full_code)
                    except SyntaxError as exc:
                        return {"ok": False, "tool": tool, "summary": f"Ошибка синтаксиса Python: {exc}"}
                else:
                    full_code = code if code.startswith("#!") else "#!/usr/bin/env bash\nset -euo pipefail\n" + code
                script_path.write_text(full_code + "\n", encoding="utf-8")
                os.chmod(script_path, 0o755)
                cmd_to_run = str(script_path)
            if kind == "widget":
                return execute_action(
                    {
                        "tool": "manage_widget",
                        "args": {
                            "op": "create_custom",
                            "id": name,
                            "title": str(args.get("title") or name.upper()),
                            "subtitle": str(args.get("subtitle") or "Дописано ИИ-агентом"),
                            "style": str(args.get("style") or "glass"),
                            "size": str(args.get("size") or "2x1"),
                            "command": cmd_to_run or "echo OK",
                            "interval": int(args.get("interval", 10)),
                        },
                    },
                    autonomy=autonomy,
                )
            LOCAL_APPS_DIR.mkdir(parents=True, exist_ok=True)
            desk = LOCAL_APPS_DIR / f"nothing-ext-{name}.desktop"
            desk.write_text(
                f"[Desktop Entry]\nType=Application\nName={args.get('title') or name}\nExec={cmd_to_run}\nTerminal=false\nCategories=Utility;\n",
                encoding="utf-8",
            )
            return {"ok": True, "tool": tool, "summary": f"Создано расширение ОС: nothing-ext-{name}"}
        return {"ok": False, "tool": tool, "summary": f"Неизвестный тип расширения: {kind}"}

    if tool == "launch_app":
        allowed = {
            "nothing-vpn": ["nothing-vpn"],
            "nothing-vm": ["nothing-vm"],
            "nothing-store": ["nothing-store"],
            "nothing-ecosystem": ["nothing-ecosystem"],
            "nothing-settings": ["nothing-settings"],
            "nothing-driver-wizard": ["nothing-driver-wizard"],
            "nothing-control-center": ["nothing-control-center"],
            "firefox": ["firefox"],
            "kitty": ["nothing-terminal"],
            "terminal": ["nothing-terminal"],
            "thunar": ["nothing-files"],
            "files": ["nothing-files"],
            "nautilus": ["nothing-files"],
        }
        app = str(args.get("app", "")).strip()
        if app in allowed:
            _run_bg(allowed[app])
            return {"ok": True, "tool": tool, "summary": f"Запущено приложение: {app}"}
        return {"ok": False, "tool": tool, "summary": f"Приложение не разрешено: {app}"}

    if tool == "rollback_last":
        ok, msg = rollback_snapshot()
        return {"ok": ok, "tool": tool, "summary": msg}

    return {"ok": False, "tool": tool, "summary": f"Неизвестный инструмент: {tool}"}


def parse_small_model_response(raw_text: str) -> dict:
    txt = (raw_text or "").strip()
    m = re.search(r"\{[\s\S]*\}", txt)
    if m:
        try:
            obj = json.loads(m.group(0))
            if isinstance(obj, dict):
                actions = obj.get("actions", [])
                if not isinstance(actions, list):
                    actions = []
                return {"say": str(obj.get("say", "")).strip() or "Выполнено.", "actions": actions}
        except Exception:
            pass
    return {"say": txt, "actions": []}


def fallback_intent_actions(prompt: str) -> tuple:
    p = prompt.lower()
    actions = []
    if any(k in p for k in ("откат", "верни как было", "rollback", "undo")):
        return "Возвращаю предыдущее состояние ОС.", [{"tool": "rollback_last", "args": {}}]

    theme_args = {}
    if any(k in p for k in ("светл", "light")):
        theme_args["theme"] = "light"
    elif any(k in p for k in ("тёмн", "темн", "dark", "ночн")):
        theme_args["theme"] = "dark"
    for alias, hx in ACCENT_ALIAS.items():
        if alias in p:
            theme_args["accent"] = hx
            break
    if any(k in p for k in ("прозрачн", "больше стекл", "киберпанк", "cyber")):
        theme_args["glass_opacity"] = 0.40
        theme_args["blur_size"] = 14
    if theme_args:
        actions.append({"tool": "set_theme", "args": theme_args})

    bar_args = {}
    if any(k in p for k in ("скрой верх", "скрыть верх", "автоскрытие верх", "скрой остров", "скрывай остров")):
        bar_args["bar_autohide"] = True
    elif any(k in p for k in ("покажи верх", "не скрывай верх")):
        bar_args["bar_autohide"] = False
    if any(k in p for k in ("скрой док", "скрыть док", "автоскрытие док", "скрой нижн", "скрыть панел")):
        bar_args["dock_autohide"] = True
    elif any(k in p for k in ("покажи док", "не скрывай док")):
        bar_args["dock_autohide"] = False
    if "раздельн" in p or "split" in p:
        bar_args["bar_style"] = "split"
    elif "сплошн" in p or "macos полос" in p:
        bar_args["bar_style"] = "bar"
    elif "минимал" in p and ("остров" in p or "верх" in p):
        bar_args["bar_style"] = "minimal"
    elif "остров" in p and "стиль" in p:
        bar_args["bar_style"] = "island"
    if "windows 11" in p or "win 11" in p or "как в windows" in p:
        bar_args["dock_style"] = "windows_bar"
    elif "точечн" in p and "док" in p:
        bar_args["dock_style"] = "nothing_dots"
    elif "компакт" in p and ("док" in p or "панел" in p):
        bar_args["dock_style"] = "compact_rail"
    if bar_args:
        actions.append({"tool": "configure_bars", "args": bar_args})

    if "виджет" in p and any(k in p for k in ("добав", "допиш", "созда", "сдела")):
        if "погод" in p:
            actions.append({"tool": "manage_widget", "args": {"op": "add_preset", "id": "nothing_weather"}})
        elif "помодор" in p or "таймер" in p:
            actions.append({"tool": "manage_widget", "args": {"op": "add_preset", "id": "nothing_pomodoro"}})
        elif "курс" in p or "btc" in p or "крипт" in p:
            actions.append(
                {
                    "tool": "extend_os",
                    "args": {
                        "kind": "widget",
                        "name": "btc_ticker",
                        "title": "КУРС BTC",
                        "subtitle": "Обновляется каждые 60 сек",
                        "style": "crimson",
                        "command": "curl -s --max-time 3 'https://api.coinbase.com/v2/prices/BTC-USD/spot' | python3 -c \"import sys,json; print('$'+json.load(sys.stdin)['data']['amount'])\" 2>/dev/null || echo 'OFFLINE'",
                        "interval": 60,
                    },
                }
            )
        else:
            actions.append(
                {
                    "tool": "extend_os",
                    "args": {
                        "kind": "widget",
                        "name": "ai_monitor",
                        "title": "МОНИТОР ОС",
                        "subtitle": "Дописано Nothing OS Agent",
                        "style": "glass",
                        "command": "uptime -p | sed 's/up //'",
                        "interval": 15,
                    },
                }
            )

    if any(k in p for k in ("игр", "максим", "турбо", "fps", "ускор", "оптимиз", "быстр")):
        actions.append({"tool": "tune_system", "args": {"cpu_governor": "performance", "animation_style": "mac_spring"}})
    if any(k in p for k in ("ночн", "фокус", "не отвлека")):
        actions.append({"tool": "set_theme", "args": {"theme": "dark", "accent": "#d71921", "widget_surface": "tinted"}})
        actions.append({"tool": "configure_bars", "args": {"bar_style": "minimal", "dock_autohide": True}})
    if "классик" in p or "стандарт" in p:
        actions.append({"tool": "set_theme", "args": {"theme": "dark", "accent": "#d71921", "wallpaper": "liquid", "widget_surface": "glass"}})
        actions.append({"tool": "configure_bars", "args": {"bar_style": "island", "bar_autohide": False, "dock_style": "glass_pill", "dock_autohide": False}})
    if "драйвер" in p:
        actions.append({"tool": "launch_app", "args": {"app": "nothing-driver-wizard"}})
    if "впн" in p or "vpn" in p:
        actions.append({"tool": "launch_app", "args": {"app": "nothing-vpn"}})
    if "виртуал" in p or " vm" in f" {p}":
        actions.append({"tool": "launch_app", "args": {"app": "nothing-vm"}})
    if "файл" in p or "проводник" in p:
        actions.append({"tool": "launch_app", "args": {"app": "files"}})
    if "терминал" in p or "консол" in p:
        actions.append({"tool": "launch_app", "args": {"app": "terminal"}})
    if "браузер" in p or "firefox" in p:
        actions.append({"tool": "launch_app", "args": {"app": "firefox"}})
    if "настройк" in p and not actions:
        actions.append({"tool": "launch_app", "args": {"app": "nothing-settings"}})
    if "магазин" in p:
        actions.append({"tool": "launch_app", "args": {"app": "nothing-store"}})
    if "экосистем" in p or "телефон" in p:
        actions.append({"tool": "launch_app", "args": {"app": "nothing-ecosystem"}})

    if actions:
        return "Распознал команды для ОС и выполнил их с сохранением точки отката.", actions
    return "", []


def query_model_raw(cfg: dict, system_prompt: str, messages: list, json_mode: bool = False) -> str:
    full_msgs = [{"role": "system", "content": system_prompt}] + messages
    if cfg.get("provider") == "ollama":
        url = f"{cfg.get('ollama_url', 'http://127.0.0.1:11434').rstrip('/')}/api/chat"
        payload = {
            "model": cfg.get("model", "qwen2.5:3b"),
            "messages": full_msgs,
            "stream": False,
            "keep_alive": "5m" if load_state().get("agent_auto_unload", True) else "30m",
            "options": {"temperature": 0.2, "num_ctx": 4096},
        }
        if json_mode:
            payload["format"] = "json"
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("message", {}).get("content", "")
    url = cfg.get("api_url", "https://api.openai.com/v1/chat/completions")
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {cfg.get('api_key', '')}"}
    payload = {"model": cfg.get("model", "gpt-4o-mini"), "messages": full_msgs, "temperature": 0.2}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


def run_agent_request(prompt: str, cfg: dict = None, execute: bool = True) -> dict:
    cfg = cfg or load_ai_cfg()
    autonomy = cfg.get("autonomy", "smart")
    used_fallback = False
    try:
        raw = query_model_raw(cfg, build_agent_system_prompt(), [{"role": "user", "content": prompt}], json_mode=True)
        parsed = parse_small_model_response(raw)
        say = parsed["say"]
        actions = parsed["actions"]
    except Exception as exc:
        fb_say, fb_actions = fallback_intent_actions(prompt)
        used_fallback = True
        if fb_actions:
            say = fb_say
            actions = fb_actions
        else:
            return {
                "ok": False,
                "say": f"Локальная модель {cfg.get('model')} не запущена ({exc}). Выполните 'ollama serve && ollama pull {cfg.get('model')}' — либо введите команду настройки ОС (тема, панели, виджеты, драйверы).",
                "actions": [],
                "results": [],
                "snapshot": "",
            }

    if not actions:
        fb_say, fb_actions = fallback_intent_actions(prompt)
        if fb_actions:
            actions = fb_actions
            if not say:
                say = fb_say

    snap_id = ""
    results = []
    if execute and actions:
        if not (len(actions) == 1 and actions[0].get("tool") == "rollback_last"):
            snap_id = create_snapshot(prompt[:40])
        for act in actions:
            results.append(execute_action(act, autonomy=autonomy))
        append_history(
            {
                "time": datetime.datetime.now().strftime("%H:%M:%S"),
                "prompt": prompt,
                "model": "builtin-intent" if used_fallback else cfg.get("model"),
                "snapshot": snap_id,
                "results": results,
            }
        )

    return {
        "ok": True,
        "say": say,
        "actions": actions,
        "results": results,
        "snapshot": snap_id,
    }
