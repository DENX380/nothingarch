import copy
import json
from pathlib import Path

STATE_PATH = Path.home() / ".config" / "nothingarch" / "state.json"
HARDWARE_PATH = Path.home() / ".config" / "nothingarch" / "hardware.json"
SVG_DIR = Path("/usr/share/icons/nothingarch/svg")

ACCENT_PRESETS = {
    "red": ("Nothing Красный", "#d71921"),
    "white": ("Монохром", "#e8eaf0"),
    "ice": ("Синий", "#3b9eff"),
    "emerald": ("Изумруд", "#26c978"),
    "amber": ("Янтарь", "#f59e0b"),
    "titanium": ("Титан", "#9ca3af"),
    "violet": ("Фиолетовый", "#a855f7"),
    "coral": ("Коралл", "#ff5a5f"),
    "cyan": ("Бирюза", "#06b6d4"),
}

STYLE_PRESETS = {
    "classic": {
        "label": "Nothing Классика",
        "theme": "dark",
        "accent": "#d71921",
        "wallpaper": "liquid",
        "bar_style": "island",
        "dock_style": "glass_pill",
        "dock_size": "standard",
        "widget_surface": "glass",
        "border_style": "gradient",
        "border_width": 1,
        "rounding": 22,
        "blur_size": 10,
        "blur_passes": 4,
        "glass_opacity": 0.56,
        "window_opacity": 0.98,
        "low_end_mode": False,
        "animations_enabled": True,
        "animation_style": "mac_spring",
        "animation_speed": 1.0,
        "dock_magnify": True,
    },
    "macos_light": {
        "label": "macOS Светлый",
        "theme": "light",
        "accent": "#3b9eff",
        "wallpaper": "silk",
        "bar_style": "bar",
        "dock_style": "glass_pill",
        "dock_size": "standard",
        "widget_surface": "glass",
        "border_style": "minimal",
        "border_width": 1,
        "rounding": 20,
        "blur_size": 10,
        "blur_passes": 4,
        "glass_opacity": 0.62,
        "window_opacity": 0.99,
        "low_end_mode": False,
        "animations_enabled": True,
        "animation_style": "mac_spring",
        "animation_speed": 1.0,
        "dock_magnify": True,
    },
    "oled_night": {
        "label": "OLED Ночь",
        "theme": "dark",
        "accent": "#e8eaf0",
        "wallpaper": "monochrome",
        "bar_style": "minimal",
        "dock_style": "nothing_dots",
        "dock_size": "compact",
        "widget_surface": "tinted",
        "border_style": "none",
        "border_width": 1,
        "rounding": 16,
        "blur_size": 6,
        "blur_passes": 2,
        "glass_opacity": 0.78,
        "window_opacity": 1.0,
        "low_end_mode": False,
        "animations_enabled": True,
        "animation_style": "snappy",
        "animation_speed": 1.2,
        "dock_magnify": True,
    },
    "lite_fast": {
        "label": "Лёгкий (Слабый ПК)",
        "theme": "dark",
        "accent": "#d71921",
        "wallpaper": "grid",
        "bar_style": "split",
        "dock_style": "compact_rail",
        "dock_size": "compact",
        "widget_surface": "tinted",
        "border_style": "minimal",
        "border_width": 1,
        "rounding": 14,
        "blur_size": 0,
        "blur_passes": 1,
        "glass_opacity": 0.86,
        "window_opacity": 1.0,
        "low_end_mode": True,
        "animations_enabled": True,
        "animation_style": "minimal",
        "animation_speed": 1.4,
        "dock_magnify": False,
    },
}

LAYOUT_PRESETS = {
    "classic": {
        "clock": {"enabled": True, "x": 513, "y": 68},
        "calendar": {"enabled": True, "x": 24, "y": 62},
        "connect": {"enabled": True, "x": 162, "y": 62},
        "media": {"enabled": True, "x": 24, "y": 214},
        "activity": {"enabled": True, "x": 1022, "y": 62},
        "note": {"enabled": True, "x": 1022, "y": 236},
    },
    "minimal": {
        "clock": {"enabled": True, "x": 513, "y": 96},
        "calendar": {"enabled": True, "x": 24, "y": 62},
        "connect": {"enabled": False, "x": 162, "y": 62},
        "media": {"enabled": False, "x": 24, "y": 214},
        "activity": {"enabled": False, "x": 1022, "y": 62},
        "note": {"enabled": False, "x": 1022, "y": 236},
    },
    "studio": {
        "clock": {"enabled": True, "x": 513, "y": 68},
        "calendar": {"enabled": True, "x": 24, "y": 62},
        "connect": {"enabled": True, "x": 162, "y": 62},
        "media": {"enabled": True, "x": 24, "y": 214},
        "activity": {"enabled": True, "x": 1022, "y": 62},
        "note": {"enabled": True, "x": 1022, "y": 236},
    },
}

DEFAULT_STATE = {
    "theme": "dark",
    "wallpaper": "liquid",
    "custom_wallpaper": "",
    "accent": "#d71921",
    "glass_opacity": 0.56,
    "blur_size": 10,
    "blur_passes": 4,
    "rounding": 22,
    "gaps_in": 6,
    "gaps_out": 12,
    "bar_style": "island",
    "bar_autohide": False,
    "dock_visible": True,
    "dock_autohide": False,
    "dock_style": "glass_pill",
    "dock_size": "standard",
    "dock_magnify": True,
    "border_style": "gradient",
    "border_width": 1,
    "window_opacity": 0.98,
    "dim_inactive": True,
    "low_end_mode": False,
    "animations_enabled": True,
    "animation_speed": 1.0,
    "window_anim_style": "popin",
    "workspace_anim_style": "slide",
    "widget_opacity": 0.50,
    "widget_blur": 24,
    "widget_radius": 22,
    "widget_border_opacity": 0.26,
    "widget_surface": "glass",
    "agent_enabled": True,
    "agent_silent_mode": True,
    "agent_show_bar_pill": False,
    "agent_show_dock_icon": False,
    "agent_auto_unload": True,
    "agent_autonomy": "smart",
    "agent_model": "qwen2.5:3b",
    "clock_font": "Inter",
    "clock_style": "editorial",
    "calendar_style": "card",
    "connect_style": "circles",
    "media_style": "vinyl",
    "activity_style": "rings",
    "language": "ru",
    "kb_toggle": "grp:alt_shift_toggle",
    "device_mode": "auto",
    "gestures_enabled": True,
    "gesture_invert": True,
    "gesture_distance": 300,
    "gesture_3up": "window_overview",
    "gesture_4pinch": "launchpad",
    "animation_style": "mac_spring",
    "mouse_accel": "flat",
    "mouse_sensitivity": 0.0,
    "lid_action": "smart",
    "sound_enabled": False,
    "note_text": "Super + , — Настройки\nSuper + Space — Приложения\nSuper + Shift + D — Виджеты",
    "widgets": copy.deepcopy(LAYOUT_PRESETS["classic"]),
}

RU_MONTHS_SHORT = ["ЯНВ", "ФЕВ", "МАР", "АПР", "МАЙ", "ИЮН", "ИЮЛ", "АВГ", "СЕН", "ОКТ", "НОЯ", "ДЕК"]
RU_MONTHS_GEN = ["ЯНВАРЯ", "ФЕВРАЛЯ", "МАРТА", "АПРЕЛЯ", "МАЯ", "ИЮНЯ", "ИЮЛЯ", "АВГУСТА", "СЕНТЯБРЯ", "ОКТЯБРЯ", "НОЯБРЯ", "ДЕКАБРЯ"]
RU_WEEKDAYS = ["ПОНЕДЕЛЬНИК", "ВТОРНИК", "СРЕДА", "ЧЕТВЕРГ", "ПЯТНИЦА", "СУББОТА", "ВОСКРЕСЕНЬЕ"]

EN_MONTHS_SHORT = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
EN_MONTHS_FULL = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
EN_WEEKDAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]

STRINGS = {
    "ru": {
        "connect": "Подключение",
        "ready_play": "Готов к воспроизведению",
        "nothing_audio": "Nothing Аудио",
        "activity": "АКТИВНОСТЬ СИСТЕМЫ",
        "today": "СЕГОДНЯ",
        "cpu": "Процессор",
        "memory": "Память",
        "power": "Питание",
        "note_title": "БЫСТРАЯ ЗАМЕТКА",
        "edit_banner": "РЕЖИМ РЕДАКТИРОВАНИЯ • Перетаскивайте виджеты по экрану",
        "done": "Готово",
        "preset_classic": "Классика",
        "preset_minimal": "Минимализм",
        "preset_studio": "Ноутбук Про",
        "wifi": "Wi-Fi",
        "bt": "Bluetooth",
        "connected": "Подключено",
        "ready": "Готов",
        "on": "Вкл",
        "off": "Выкл",
        "power_profile": "РЕЖИМ ПИТАНИЯ",
        "eco": "Эко",
        "bal": "Баланс",
        "perf": "Турбо",
        "scale": "МАСШТАБ ЭКРАНА",
        "week": "НЕДЕЛЯ",
        "lock": "БЛОКИРОВКА",
        "sleep": "СОН",
        "logout": "ВЫХОД",
        "restart": "ПЕРЕЗАГРУЗКА",
        "shutdown": "ВЫКЛЮЧЕНИЕ",
        "esc_cancel": "ESC — ОТМЕНА",
        "tip_browser": "Firefox",
        "tip_terminal": "Терминал",
        "tip_files": "Файлы",
        "tip_store": "Магазин",
        "tip_ecosystem": "Экосистема Nothing",
        "tip_vpn": "VPN",
        "tip_ai": "ИИ-агент",
        "tip_vm": "Виртуальные машины",
        "tip_apps": "Приложения",
        "tip_edit": "Редактировать виджеты",
        "tip_settings": "Настройки",
        "tip_theme": "Сменить тему",
    },
    "en": {
        "connect": "Connect",
        "ready_play": "Ready to Play",
        "nothing_audio": "Nothing Audio",
        "activity": "SYSTEM ACTIVITY",
        "today": "TODAY",
        "cpu": "CPU Load",
        "memory": "Memory",
        "power": "Power",
        "note_title": "QUICK NOTE",
        "edit_banner": "EDIT LAYOUT • Drag widgets anywhere on screen",
        "done": "Done",
        "preset_classic": "Classic",
        "preset_minimal": "Minimal",
        "preset_studio": "Laptop Pro",
        "wifi": "Wi-Fi",
        "bt": "Bluetooth",
        "connected": "Connected",
        "ready": "Ready",
        "on": "On",
        "off": "Off",
        "power_profile": "POWER PROFILE",
        "eco": "Eco",
        "bal": "Balanced",
        "perf": "Turbo",
        "scale": "DISPLAY SCALE",
        "week": "WEEK",
        "lock": "LOCK",
        "sleep": "SLEEP",
        "logout": "LOG OUT",
        "restart": "RESTART",
        "shutdown": "SHUT DOWN",
        "esc_cancel": "ESC TO CANCEL",
        "tip_browser": "Firefox Browser",
        "tip_terminal": "Terminal",
        "tip_files": "Files",
        "tip_store": "NothingArch Store",
        "tip_ecosystem": "Nothing Glyph Connect",
        "tip_vpn": "Nothing VPN (Happ)",
        "tip_ai": "Nothing Essential AI",
        "tip_vm": "Nothing VM Studio (KVM)",
        "tip_apps": "Applications",
        "tip_edit": "Edit Desktop Widgets",
        "tip_settings": "NothingArch Settings",
        "tip_theme": "Toggle Theme",
    },
}


def load_state() -> dict:
    merged = copy.deepcopy(DEFAULT_STATE)
    try:
        data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        for k, v in data.items():
            if k == "widgets" and isinstance(v, dict):
                for wk, wv in v.items():
                    if wk in merged["widgets"] and isinstance(wv, dict):
                        merged["widgets"][wk].update(wv)
            else:
                merged[k] = v
    except Exception:
        pass
    return merged


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_hardware(state: dict = None) -> dict:
    st = state if state is not None else load_state()
    mode = st.get("device_mode", "auto")
    fallback = {
        "detected": "desktop",
        "effective": "desktop" if mode == "auto" else mode,
        "mode": mode,
        "chassis": "Автоопределение",
        "has_battery": False,
        "has_lid": False,
        "has_backlight": False,
        "has_edp": False,
        "has_touchpad": False,
        "recommended_profile": "performance" if mode == "desktop" else "balanced",
        "signals": [],
    }
    try:
        data = json.loads(HARDWARE_PATH.read_text(encoding="utf-8"))
        fallback.update(data)
    except Exception:
        pass
    if mode in {"laptop", "desktop"}:
        fallback["effective"] = mode
    fallback["mode"] = mode
    return fallback


def tr(state: dict, key: str) -> str:
    lang = state.get("language", "ru")
    table = STRINGS.get(lang, STRINGS["ru"])
    return table.get(key, key)


def format_date_parts(now, lang: str) -> tuple:
    if lang == "en":
        return (
            EN_MONTHS_SHORT[now.month - 1],
            f"{now.day:02d}",
            EN_WEEKDAYS[now.weekday()],
            f"{EN_WEEKDAYS[now.weekday()]}, {now.day:02d} {EN_MONTHS_FULL[now.month - 1]}",
        )
    return (
        RU_MONTHS_SHORT[now.month - 1],
        f"{now.day:02d}",
        RU_WEEKDAYS[now.weekday()],
        f"{RU_WEEKDAYS[now.weekday()]}, {now.day:02d} {RU_MONTHS_GEN[now.month - 1]}",
    )


def svg_path(name: str, variant: str = "light") -> str:
    return str(SVG_DIR / f"{name}-{variant}.svg")


def hex_to_rgb(hex_str: str) -> tuple:
    h = hex_str.strip().lstrip("#")
    if len(h) != 6:
        return (215, 25, 33)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return (215, 25, 33)


def build_gtk_css(state: dict) -> str:
    theme = state.get("theme", "dark")
    accent = state.get("accent", "#d71921")
    ar, ag, ab = hex_to_rgb(accent)
    op = max(0.24, min(0.92, float(state.get("glass_opacity", 0.56))))
    w_op = max(0.0, min(0.96, float(state.get("widget_opacity", 0.50))))
    w_rad = max(8, min(34, int(state.get("widget_radius", state.get("rounding", 22)))))
    w_bop = max(0.0, min(0.65, float(state.get("widget_border_opacity", 0.26))))
    w_surf = state.get("widget_surface", "glass")
    rad = max(10, min(32, int(state.get("rounding", 22))))
    clock_font = state.get("clock_font", "Inter")
    low_end = bool(state.get("low_end_mode", False))
    anim_on = bool(state.get("animations_enabled", True)) and not low_end
    dock_mag = bool(state.get("dock_magnify", True)) and anim_on
    dock_sz = state.get("dock_size", "standard")
    d_px = 36 if dock_sz == "compact" else 48 if dock_sz == "large" else 42
    dr_px = 34 if dock_sz == "compact" else 46 if dock_sz == "large" else 40
    dc_px = 30 if dock_sz == "compact" else 40 if dock_sz == "large" else 34
    tr_fast = "160ms cubic-bezier(0.22, 1.0, 0.36, 1.0)" if anim_on else "0ms"
    tr_med = "190ms cubic-bezier(0.22, 1.0, 0.36, 1.0)" if anim_on else "0ms"
    dock_hover_tf = "translateY(-7px) scale(1.18)" if dock_mag else "none"
    dock_near_tf = "translateY(-3px) scale(1.08)" if dock_mag else "none"
    dock_far_tf = "translateY(-1px) scale(1.03)" if dock_mag else "none"

    if theme == "light":
        panel_bg = f"rgba(250, 251, 254, {min(0.92, op + 0.28):.2f})"
        cc_solid_bg = "rgba(248, 250, 254, 0.95)"
        dock_grad = f"linear-gradient(180deg, rgba(255, 255, 255, {min(0.88, op + 0.22):.2f}), rgba(238, 240, 246, {min(0.80, op + 0.14):.2f}))"
        card_bg = "rgba(15, 18, 26, 0.06)"
        card_hi = "rgba(15, 18, 26, 0.12)"
        border = "rgba(255, 255, 255, 0.78)"
        border_outer = "rgba(15, 18, 26, 0.14)"
        w_border = f"rgba(255, 255, 255, {min(0.92, w_bop + 0.25):.2f})" if w_bop > 0.01 else "transparent"
        fg = "#0e1015"
        dim = "#4d5260"
        pill_bg = "#101218"
        pill_fg = "#ffffff"
        well_bg = "#ffffff"
        well_fg = "#101218"
        scrim = "rgba(232, 235, 242, 0.76)"
        shadow = "0 18px 40px rgba(15, 20, 35, 0.14)"
        sidebar_bg = "rgba(242, 244, 249, 0.84)"
        content_bg = "rgba(252, 253, 255, 0.90)"
        if w_surf == "minimal":
            widget_grad = "none"
            w_border = "transparent"
            w_shadow = "none"
        elif w_surf == "tinted":
            widget_grad = f"linear-gradient(155deg, rgba(236, 239, 246, {min(0.95, w_op + 0.16):.2f}), rgba(224, 228, 238, {w_op:.2f}))"
            w_shadow = shadow
        elif w_surf == "dotmatrix":
            widget_grad = f"linear-gradient(155deg, rgba(246, 248, 252, {min(0.96, w_op + 0.22):.2f}), rgba(234, 237, 244, {min(0.92, w_op + 0.10):.2f}))"
            w_shadow = shadow
        else:
            widget_grad = f"linear-gradient(155deg, rgba(255, 255, 255, {min(0.92, w_op + 0.18):.2f}), rgba(240, 242, 248, {w_op:.2f}))"
            w_shadow = f"inset 0 1px 0 rgba(255, 255, 255, {min(0.60, w_bop + 0.18):.2f}), {shadow}"
    else:
        panel_bg = f"rgba(16, 18, 23, {min(0.88, op + 0.22):.2f})"
        cc_solid_bg = "rgba(15, 17, 24, 0.94)"
        dock_grad = f"linear-gradient(180deg, rgba(255, 255, 255, 0.16), rgba(14, 16, 20, {min(0.84, op + 0.16):.2f}))"
        card_bg = "rgba(255, 255, 255, 0.09)"
        card_hi = "rgba(255, 255, 255, 0.17)"
        border = "rgba(255, 255, 255, 0.24)"
        border_outer = "rgba(255, 255, 255, 0.16)"
        w_border = f"rgba(255, 255, 255, {w_bop:.2f})" if w_bop > 0.01 else "transparent"
        fg = "#ffffff"
        dim = "#b2b6c2"
        pill_bg = "#ffffff"
        pill_fg = "#0a0b0e"
        well_bg = "#0a0b0e"
        well_fg = "#ffffff"
        scrim = "rgba(6, 7, 10, 0.76)"
        shadow = "0 20px 44px rgba(0, 0, 0, 0.45)"
        sidebar_bg = "rgba(18, 20, 26, 0.88)"
        content_bg = "rgba(12, 13, 17, 0.92)"
        if w_surf == "minimal":
            widget_grad = "none"
            w_border = "transparent"
            w_shadow = "none"
        elif w_surf == "tinted":
            widget_grad = f"linear-gradient(155deg, rgba(10, 12, 18, {min(0.95, w_op + 0.18):.2f}), rgba(6, 8, 12, {w_op:.2f}))"
            w_shadow = shadow
        elif w_surf == "dotmatrix":
            widget_grad = f"linear-gradient(155deg, rgba(16, 18, 24, {min(0.96, w_op + 0.22):.2f}), rgba(10, 11, 15, {min(0.92, w_op + 0.12):.2f}))"
            w_shadow = shadow
        else:
            widget_grad = f"linear-gradient(155deg, rgba(255, 255, 255, {min(0.24, w_op * 0.26):.2f}), rgba(18, 20, 26, {w_op:.2f}))"
            w_shadow = f"inset 0 1px 0 rgba(255, 255, 255, {min(0.45, w_bop):.2f}), {shadow}"

    return f"""
window {{
    background-color: transparent;
}}

.nothing-root {{
    background-color: transparent;
}}

.hero-clock {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 86px;
    font-weight: 800;
    color: {fg};
    letter-spacing: -2px;
    text-shadow: 0 8px 28px rgba(0, 0, 0, 0.28);
}}

.hero-clock-hr {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 88px;
    font-weight: 800;
    color: {fg};
    letter-spacing: -3px;
    text-shadow: 0 8px 28px rgba(0, 0, 0, 0.28);
}}

.hero-clock-sep {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 74px;
    font-weight: 700;
    color: {accent};
    margin: 0 2px 8px 2px;
    text-shadow: 0 4px 18px rgba({ar}, {ag}, {ab}, 0.45);
}}

.hero-clock-min {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 88px;
    font-weight: 300;
    color: {fg};
    letter-spacing: -3px;
    text-shadow: 0 8px 28px rgba(0, 0, 0, 0.24);
}}

.hero-clock-date {{
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 2.2px;
    color: {dim};
}}

.hero-clock-dot {{
    font-family: "Doto", monospace;
    font-size: 76px;
    font-weight: 800;
    color: {fg};
    letter-spacing: 2px;
    text-shadow: 0 6px 24px rgba(0, 0, 0, 0.28);
}}

.hero-clock-stack-hr {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 64px;
    font-weight: 800;
    color: {fg};
    letter-spacing: -2px;
}}

.hero-clock-stack-min {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 64px;
    font-weight: 300;
    color: {fg};
    letter-spacing: -2px;
}}

.hero-clock-pill-time {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 46px;
    font-weight: 800;
    color: {fg};
    letter-spacing: -1.5px;
}}

.w-card-circle {{
    background-image: {widget_grad};
    border: 1px solid {w_border};
    border-radius: 999px;
    padding: 14px;
    color: {fg};
    box-shadow: {w_shadow};
}}

.w-card-tight {{
    background-image: {widget_grad};
    border: 1px solid {w_border};
    border-radius: {w_rad}px;
    padding: 12px 10px;
    color: {fg};
    box-shadow: {w_shadow};
}}

.w-card-pill {{
    background-image: {widget_grad};
    border: 1px solid {w_border};
    border-radius: 999px;
    padding: 12px 20px;
    color: {fg};
    box-shadow: {w_shadow};
}}

.w-vsep {{
    min-width: 1px;
    background-color: {border_outer};
    margin: 6px 4px;
}}

button.conn-circle-on {{
    background-image: none;
    background-color: {pill_bg};
    color: {pill_fg};
    border: 1px solid {pill_bg};
    border-radius: 999px;
    min-width: 58px;
    min-height: 58px;
    padding: 0;
    transition: background-color {tr_fast}, transform {tr_fast};
}}

button.conn-circle-off {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    min-width: 58px;
    min-height: 58px;
    padding: 0;
    transition: background-color {tr_fast}, border-color {tr_fast}, transform {tr_fast};
}}

button.conn-circle-off:hover {{
    background-color: {card_hi};
    border-color: {accent};
}}

button.conn-circle-on:active,
button.conn-circle-off:active {{
    transform: scale(0.94);
}}

.cal-dot-day {{
    min-width: 7px;
    min-height: 7px;
    border-radius: 999px;
    background-color: {card_hi};
}}

.cal-dot-today {{
    min-width: 14px;
    min-height: 7px;
    border-radius: 999px;
    background-color: {accent};
}}

.cc-clock {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 36px;
    font-weight: 800;
    color: {fg};
    letter-spacing: -1px;
}}

.cc-sec {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 15px;
    font-weight: 600;
    color: {accent};
}}

.pm-clock {{
    font-family: "{clock_font}", "Inter", sans-serif;
    font-size: 66px;
    font-weight: 300;
    color: {fg};
    letter-spacing: -2px;
}}

.w-card {{
    background-image: {widget_grad};
    border: 1px solid {w_border};
    border-radius: {w_rad}px;
    padding: 15px 16px;
    color: {fg};
    box-shadow: {w_shadow};
}}

.w-card-edit {{
    background-image: {widget_grad};
    border: 2px dashed {accent};
    border-radius: {w_rad}px;
    padding: 14px 15px;
    color: {fg};
    box-shadow: 0 0 0 3px rgba({ar}, {ag}, {ab}, 0.22), {shadow};
}}

.edit-bar {{
    background-color: {panel_bg};
    border: 1px solid {accent};
    border-radius: 999px;
    padding: 8px 16px;
    color: {fg};
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.26), {shadow};
}}

.cal-month {{
    font-family: "Inter", sans-serif;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.4px;
    color: {accent};
}}

.cal-day {{
    font-family: "Inter", sans-serif;
    font-size: 46px;
    font-weight: 800;
    color: {fg};
}}

.cal-week {{
    font-family: "JetBrainsMono Nerd Font", "Inter", monospace;
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 1px;
    color: {dim};
}}

.w-title {{
    font-family: "Inter", sans-serif;
    font-size: 16px;
    font-weight: 800;
    color: {fg};
}}

.w-metric {{
    font-family: "Inter", sans-serif;
    font-size: 22px;
    font-weight: 800;
    color: {fg};
}}

.w-sub {{
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    color: {dim};
}}

.w-kicker {{
    font-family: "Inter", sans-serif;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    color: {dim};
}}

.w-row-text {{
    font-family: "Inter", sans-serif;
    font-size: 12px;
    font-weight: 600;
    color: {fg};
}}

.w-row-val {{
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11.5px;
    color: {dim};
}}

.dot-accent {{ color: {accent}; font-size: 10px; }}
.dot-fg {{ color: {fg}; font-size: 10px; }}
.dot-dim {{ color: {dim}; font-size: 10px; }}

button {{
    background-image: none;
    box-shadow: none;
    text-shadow: none;
    outline: none;
}}

button.media-play-btn {{
    background-image: none;
    background-color: {pill_bg};
    color: {pill_fg};
    border: none;
    border-radius: 999px;
    min-width: 36px;
    min-height: 36px;
    padding: 0;
}}

button.media-next-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    min-width: 34px;
    min-height: 34px;
    padding: 0;
}}

button.media-next-btn:hover {{
    background-color: {card_hi};
}}

button.conn-pill-on {{
    background-image: none;
    background-color: {pill_bg};
    color: {pill_fg};
    border: 1px solid {pill_bg};
    border-radius: 999px;
    padding: 4px 10px;
    min-height: 28px;
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 700;
    transition: background-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.conn-pill-on:active,
button.conn-pill-off:active {{
    transform: scale(0.96);
}}

button.conn-pill-on label {{
    color: {pill_fg};
}}

button.conn-pill-off {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    padding: 4px 10px;
    min-height: 28px;
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 600;
    transition: background-color 180ms ease, border-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.conn-pill-off:hover {{
    background-color: {card_hi};
    border-color: {accent};
}}

.dock-shell {{
    background-image: {dock_grad};
    border: 1px solid {border};
    border-radius: {max(18, rad)}px;
    padding: 7px 12px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.30), {shadow};
}}

.dock-shell-windows_bar {{
    background-color: {panel_bg};
    border-top: 1px solid {border};
    border-radius: 0px;
    padding: 6px 18px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22);
}}

.dock-shell-nothing_dots {{
    background-color: rgba(12, 14, 19, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.24);
    border-radius: 999px;
    padding: 6px 14px;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.48);
}}

.dock-shell-compact_rail {{
    background-image: {dock_grad};
    border: 1px solid {border};
    border-radius: 16px;
    padding: 4px 8px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24), {shadow};
}}

.dock-hotspot {{
    background-color: transparent;
    min-height: 6px;
}}

button.dock-btn, .dock-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 14px;
    min-width: {d_px}px;
    min-height: {d_px}px;
    padding: 0;
    transition: transform {tr_med}, background-color {tr_fast}, border-color {tr_fast}, box-shadow {tr_fast};
}}

button.dock-btn-round {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 999px;
    min-width: {dr_px}px;
    min-height: {dr_px}px;
    padding: 0;
    transition: transform {tr_med}, background-color {tr_fast}, border-color {tr_fast}, box-shadow {tr_fast};
}}

button.dock-btn-compact {{
    background-image: none;
    background-color: transparent;
    color: {fg};
    border: 1px solid transparent;
    border-radius: 11px;
    min-width: {dc_px}px;
    min-height: {dc_px}px;
    padding: 0;
    transition: transform {tr_med}, background-color {tr_fast}, border-color {tr_fast}, box-shadow {tr_fast};
}}

button.dock-btn-far {{
    transform: {dock_far_tf};
}}

button.dock-btn-near {{
    background-color: {card_hi};
    transform: {dock_near_tf};
}}

button.dock-btn:hover,
button.dock-btn-round:hover,
button.dock-btn-compact:hover {{
    background-color: {card_hi};
    border-color: {accent};
    transform: {dock_hover_tf};
    box-shadow: 0 8px 18px rgba(0, 0, 0, 0.36), 0 0 12px rgba({ar}, {ag}, {ab}, 0.34);
}}

button.dock-btn:active,
button.dock-btn-round:active,
button.dock-btn-compact:active {{
    transform: translateY(-1px) scale(0.94);
}}

.dock-dot {{
    min-width: 4px;
    min-height: 4px;
    border-radius: 999px;
    background-color: transparent;
    transition: background-color 220ms cubic-bezier(0.22, 1.0, 0.36, 1.0), min-width 220ms cubic-bezier(0.22, 1.0, 0.36, 1.0), box-shadow 220ms ease;
}}

.dock-dot-active {{
    min-width: 10px;
    background-color: {accent};
    box-shadow: 0 0 8px rgba({ar}, {ag}, {ab}, 0.72);
}}

.cc-panel {{
    background-color: {cc_solid_bg};
    border: 1px solid {border};
    border-radius: {max(20, rad + 4)}px;
    padding: 18px;
    color: {fg};
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24), 0 24px 64px rgba(0, 0, 0, 0.65);
}}

button.cc-close-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {dim};
    border: 1px solid {border_outer};
    border-radius: 999px;
    min-width: 30px;
    min-height: 30px;
    padding: 0;
    font-size: 12px;
    font-weight: 700;
    transition: background-color 160ms ease, color 160ms ease, transform 150ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.cc-close-btn:hover {{
    background-color: {accent};
    border-color: {accent};
    color: #ffffff;
    transform: scale(1.06);
}}

.cc-inner-card {{
    background-color: {card_bg};
    border: 1px solid {border_outer};
    border-radius: {max(14, rad - 4)}px;
    padding: 12px 14px;
    color: {fg};
}}

button.cc-wide-on {{
    background-image: none;
    background-color: {accent};
    color: #ffffff;
    border: 1px solid {accent};
    border-radius: 999px;
    padding: 7px 14px 7px 8px;
    min-height: 50px;
    transition: background-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0), box-shadow 180ms ease;
}}

button.cc-wide-on:hover {{
    background-color: rgba({ar}, {ag}, {ab}, 0.90);
    box-shadow: 0 6px 16px rgba({ar}, {ag}, {ab}, 0.32);
}}

button.cc-wide-off {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    padding: 7px 14px 7px 8px;
    min-height: 50px;
    transition: background-color 180ms ease, border-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.cc-wide-off:hover {{
    background-color: {card_hi};
    border-color: {accent};
}}

button.cc-wide-on:active,
button.cc-wide-off:active {{
    transform: scale(0.98);
}}

.cc-wide-well-on {{
    background-color: rgba(255, 255, 255, 0.22);
    border-radius: 999px;
    min-width: 36px;
    min-height: 36px;
}}

.cc-wide-well-off {{
    background-color: {card_hi};
    border-radius: 999px;
    min-width: 36px;
    min-height: 36px;
}}

.cc-wide-title-on {{
    font-family: "Inter", sans-serif;
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
}}

.cc-wide-sub-on {{
    font-family: "Inter", sans-serif;
    font-size: 10.5px;
    color: rgba(255, 255, 255, 0.82);
}}

.cc-wide-sub-off {{
    font-family: "Inter", sans-serif;
    font-size: 10.5px;
    color: {dim};
}}

.cc-wide-title-off {{
    font-family: "Inter", sans-serif;
    font-size: 13px;
    font-weight: 700;
    color: {fg};
}}

.cc-status-dot-on {{
    min-width: 8px;
    min-height: 8px;
    border-radius: 999px;
    background-color: #ffffff;
}}

.cc-status-dot-off {{
    min-width: 8px;
    min-height: 8px;
    border-radius: 999px;
    background-color: rgba(150, 156, 170, 0.36);
}}

button.cc-round-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    min-height: 40px;
    padding: 0;
    transition: background-color 180ms ease, border-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.cc-round-btn:hover {{
    background-color: {card_hi};
    border-color: {accent};
    transform: translateY(-1px);
}}

button.cc-round-btn:active {{
    transform: scale(0.95);
}}

button.cc-tool-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    padding: 6px 10px;
    min-height: 34px;
    font-family: "Inter", sans-serif;
    font-size: 11px;
    font-weight: 600;
    transition: background-color {tr_fast}, border-color {tr_fast}, transform {tr_fast};
}}

button.cc-tool-btn:hover {{
    background-color: {card_hi};
    border-color: {accent};
}}

button.cc-tool-btn-on {{
    background-image: none;
    background-color: {accent};
    color: #ffffff;
    border: 1px solid {accent};
    border-radius: 999px;
    padding: 6px 10px;
    min-height: 34px;
    font-family: "Inter", sans-serif;
    font-size: 11px;
    font-weight: 700;
    transition: background-color {tr_fast}, transform {tr_fast};
}}

button.cc-tool-btn-on label {{
    color: #ffffff;
}}

button.cc-chip {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    padding: 7px 14px;
    min-height: 30px;
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 600;
    transition: background-color 180ms ease, border-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.cc-chip:hover {{
    background-color: {card_hi};
    border-color: {accent};
    transform: translateY(-1px);
}}

button.cc-chip:active {{
    transform: scale(0.96);
}}

button.cc-chip-on {{
    background-image: none;
    background-color: {accent};
    color: #ffffff;
    border: 1px solid {accent};
    border-radius: 999px;
    padding: 7px 14px;
    min-height: 30px;
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 700;
    transition: background-color 180ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0), box-shadow 180ms ease;
}}

button.cc-chip-on label {{
    color: #ffffff;
}}

button.cc-chip-on:hover {{
    background-color: rgba({ar}, {ag}, {ab}, 0.88);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba({ar}, {ag}, {ab}, 0.34);
}}

button.cc-chip-on:active {{
    transform: scale(0.96);
}}

.pm-backdrop {{
    background-color: {scrim};
}}

button.pm-circle {{
    background-image: none;
    background-color: {card_bg};
    border: 1px solid {border};
    border-radius: 999px;
    min-width: 68px;
    min-height: 68px;
    transition: transform 190ms cubic-bezier(0.22, 1.0, 0.36, 1.0), background-color 180ms ease, border-color 180ms ease;
}}

button.pm-circle:hover {{
    background-color: {card_hi};
    border-color: {accent};
    transform: scale(1.09);
}}

button.pm-circle-primary {{
    background-image: none;
    background-color: {pill_bg};
    border: none;
    border-radius: 999px;
    min-width: 68px;
    min-height: 68px;
    transition: transform 190ms cubic-bezier(0.22, 1.0, 0.36, 1.0), box-shadow 180ms ease;
}}

button.pm-circle-primary:hover {{
    transform: scale(1.09);
}}

button.pm-circle-danger {{
    background-image: none;
    background-color: {card_bg};
    border: 1px solid {border};
    border-radius: 999px;
    min-width: 68px;
    min-height: 68px;
    transition: transform 190ms cubic-bezier(0.22, 1.0, 0.36, 1.0), background-color 180ms ease, border-color 180ms ease;
}}

button.pm-circle-danger:hover {{
    background-color: {accent};
    border-color: {accent};
    transform: scale(1.09);
}}

.pm-label {{
    font-family: "Inter", sans-serif;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: {dim};
}}

window.hub-window {{
    background-color: {content_bg};
    color: {fg};
    border: 1px solid {border};
    border-radius: {rad}px;
}}

.hub-sidebar {{
    background-color: {sidebar_bg};
    border-right: 1px solid {border_outer};
    padding: 12px 10px;
}}

button.hub-nav-btn {{
    background-image: none;
    background-color: transparent;
    color: {dim};
    border: 1px solid transparent;
    border-radius: 11px;
    padding: 6px 11px;
    min-height: 28px;
    font-family: "Inter", sans-serif;
    font-size: 12px;
    font-weight: 600;
    transition: background-color 170ms ease, color 170ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.hub-nav-btn label {{
    color: {dim};
}}

button.hub-nav-btn:hover {{
    background-color: {card_bg};
    color: {fg};
    transform: translateX(2px);
}}

button.hub-nav-btn:hover label {{
    color: {fg};
}}

button.hub-nav-active {{
    background-image: none;
    background-color: {card_hi};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 11px;
    padding: 6px 11px;
    min-height: 28px;
    font-family: "Inter", sans-serif;
    font-size: 12px;
    font-weight: 700;
}}

button.hub-nav-active label {{
    color: {fg};
}}

.hub-page-title {{
    font-family: "Inter", sans-serif;
    font-size: 20px;
    font-weight: 800;
    color: {fg};
}}

.hub-section {{
    background-color: {card_bg};
    border: 1px solid {border_outer};
    border-radius: 16px;
    padding: 13px 15px;
}}

.store-card {{
    background-color: {card_bg};
    border: 1px solid {border_outer};
    border-radius: 16px;
    padding: 13px 14px;
    transition: border-color 180ms ease, background-color 180ms ease;
}}

.store-card:hover {{
    border-color: rgba({ar}, {ag}, {ab}, 0.45);
}}

switch {{
    background-image: none;
    background-color: {card_hi};
    border: 1px solid {border_outer};
    border-radius: 999px;
    min-width: 44px;
    min-height: 24px;
    padding: 0;
    color: transparent;
    transition: background-color 210ms cubic-bezier(0.22, 1.0, 0.36, 1.0), border-color 210ms ease;
}}

switch:checked {{
    background-image: none;
    background-color: {accent};
    border-color: {accent};
}}

switch slider {{
    background-image: none;
    background-color: #ffffff;
    border: none;
    border-radius: 999px;
    min-width: 18px;
    min-height: 18px;
    margin: 2px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.32);
    transition: transform 210ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

entry, searchentry {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 999px;
    padding: 6px 14px;
    min-height: 34px;
    caret-color: {accent};
    box-shadow: none;
}}

entry:focus-within, searchentry:focus-within {{
    border-color: {accent};
    background-color: {card_hi};
}}

scale trough {{
    background-image: none;
    background-color: {card_hi};
    border: none;
    border-radius: 999px;
    min-height: 6px;
}}

scale highlight {{
    background-image: none;
    background-color: {accent};
    border-radius: 999px;
    min-height: 6px;
}}

scale slider {{
    background-image: none;
    background-color: #ffffff;
    border: 2px solid {accent};
    border-radius: 999px;
    min-width: 16px;
    min-height: 16px;
    margin: -5px 0;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.35);
    transition: transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0), box-shadow 160ms ease;
}}

scale slider:hover {{
    transform: scale(1.16);
    box-shadow: 0 3px 10px rgba({ar}, {ag}, {ab}, 0.45);
}}

scrollbar {{
    background-color: transparent;
    border: none;
}}

scrollbar slider {{
    background-color: {card_hi};
    border-radius: 999px;
    min-width: 5px;
    min-height: 24px;
}}

.ai-msg-user {{
    background-color: rgba({ar}, {ag}, {ab}, 0.18);
    border: 1px solid rgba({ar}, {ag}, {ab}, 0.48);
    border-radius: 16px;
    padding: 11px 14px;
}}

.ai-msg-bot {{
    background-color: {card_bg};
    border: 1px solid {border_outer};
    border-radius: 16px;
    padding: 12px 14px;
}}

.ai-act-ok {{
    background-color: rgba(38, 201, 120, 0.14);
    border: 1px solid rgba(38, 201, 120, 0.35);
    border-radius: 10px;
    padding: 5px 10px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11px;
    color: {fg};
}}

.ai-act-err {{
    background-color: rgba(215, 25, 33, 0.16);
    border: 1px solid rgba(215, 25, 33, 0.45);
    border-radius: 10px;
    padding: 5px 10px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11px;
    color: {fg};
}}

.ai-status-ok {{
    background-color: rgba(38, 201, 120, 0.14);
    border: 1px solid rgba(38, 201, 120, 0.38);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    color: #26c978;
}}

.ai-status-warn {{
    background-color: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.36);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 700;
    color: #f59e0b;
}}

button.ai-quick-btn {{
    background-image: none;
    background-color: {card_bg};
    color: {fg};
    border: 1px solid {border_outer};
    border-radius: 12px;
    padding: 7px 11px;
    min-height: 30px;
    font-family: "Inter", sans-serif;
    font-size: 11.5px;
    font-weight: 600;
    transition: background-color 170ms ease, border-color 170ms ease, transform 160ms cubic-bezier(0.22, 1.0, 0.36, 1.0);
}}

button.ai-quick-btn:hover {{
    background-color: {card_hi};
    border-color: {accent};
    transform: translateY(-1px);
}}

button.ai-quick-btn:active {{
    transform: scale(0.97);
}}
""" + _load_user_custom_css()


def _load_user_custom_css() -> str:
    p = Path.home() / ".config" / "nothingarch" / "user-custom.css"
    try:
        if p.exists():
            return "\n" + p.read_text(encoding="utf-8") + "\n"
    except Exception:
        pass
    return ""
