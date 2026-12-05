package.loaded["themes.current"] = nil
local ok, theme = pcall(require, "themes.current")
if not ok or type(theme) ~= "table" then
    theme = {
        active_border = { colors = { "rgba(d71921ee)", "rgba(ffffff99)" }, angle = 45 },
        inactive_border = "rgba(ffffff28)",
        shadow = 0x99000000,
        blur_size = 10,
        blur_passes = 4,
        rounding = 22,
        gaps_in = 6,
        gaps_out = 12,
        kb_toggle = "grp:alt_shift_toggle",
        device_profile = "laptop",
        gestures_enabled = true,
        gesture_invert = true,
        gesture_distance = 300,
        gesture_3up = "window_overview",
        gesture_4pinch = "launchpad",
        animation_style = "mac_spring",
        mouse_accel = "flat",
        mouse_sensitivity = 0.0,
    }
end

local is_laptop = (theme.device_profile or "laptop") == "laptop"
local is_vm = theme.is_vm == true
local low_end = theme.low_end_mode == true
local anim_on = (theme.animations_enabled ~= false)
local anim_style = theme.animation_style or "mac_spring"
local anim_speed = math.max(0.5, math.min(2.0, tonumber(theme.animation_speed) or 1.0))
local win_style = theme.window_anim_style or "popin"
local ws_style = theme.workspace_anim_style or "slide"
local win_op = math.max(0.80, math.min(1.0, tonumber(theme.window_opacity) or 0.98))
local gaps_in = is_laptop and (theme.gaps_in or 6) or math.max(8, theme.gaps_in or 8)
local gaps_out = is_laptop and (theme.gaps_out or 12) or math.max(14, theme.gaps_out or 14)

local function sp(base)
    return math.max(1.0, math.floor((base / anim_speed) * 10 + 0.5) / 10)
end

local win_in_style = win_style == "slide" and "slide" or win_style == "fade" and "fade" or "popin 82%"
local win_out_style = win_style == "slide" and "slide" or win_style == "fade" and "fade" or "popin 86%"

hl.monitor({
    output = "",
    mode = "preferred",
    position = "auto",
    scale = "auto",
})

hl.monitor({
    output = "Virtual-1",
    mode = "1366x768@60",
    position = "auto",
    scale = 1,
})

hl.env("LANG", "ru_RU.UTF-8")
hl.env("XDG_CURRENT_DESKTOP", "Hyprland")
hl.env("XDG_SESSION_TYPE", "wayland")
hl.env("XDG_SESSION_DESKTOP", "Hyprland")
hl.env("GDK_BACKEND", "wayland,x11,*")
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
hl.env("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
hl.env("QT_WAYLAND_DISABLE_WINDOWDECORATION", "1")
hl.env("MOZ_ENABLE_WAYLAND", "1")
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")
if is_vm then
    hl.env("GSK_RENDERER", "cairo")
end

hl.on("hyprland.start", function()
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP LANG GSK_RENDERER")
    hl.exec_cmd("systemctl --user start hyprpolkitagent")
    hl.exec_cmd("swaync")
    hl.exec_cmd("wl-paste --type text --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")
    hl.exec_cmd("sh -c 'nothing-clean-menu &'")
    hl.exec_cmd("sh -c 'nothing-hw-detect apply --no-theme; nothing-theme apply; nothing-widgets &'")
    hl.exec_cmd("sh -c 'sleep 2; nothing-session-daemons &'")
end)

hl.config({
    general = {
        gaps_in = gaps_in,
        gaps_out = gaps_out,
        border_size = theme.border_width or 1,
        col = {
            active_border = theme.active_border,
            inactive_border = theme.inactive_border,
        },
        resize_on_border = true,
        allow_tearing = false,
        layout = "dwindle",
    },
    decoration = {
        rounding = theme.rounding or 22,
        rounding_power = 2,
        active_opacity = win_op,
        inactive_opacity = low_end and win_op or math.max(0.75, win_op - (is_vm and 0.02 or 0.05)),
        dim_inactive = (theme.dim_inactive ~= false) and (not low_end),
        dim_strength = 0.07,
        shadow = {
            enabled = (not is_vm) and (not low_end),
            range = is_laptop and 22 or 28,
            render_power = 3,
            color = theme.shadow,
        },
        blur = {
            enabled = (not low_end) and ((theme.blur_size or 10) > 0),
            size = is_vm and math.min(5, theme.blur_size or 5) or (theme.blur_size or 10),
            passes = is_vm and 1 or (theme.blur_passes or 4),
            vibrancy = 0.24,
            noise = is_vm and 0.0 or 0.015,
            contrast = 1.04,
            ignore_opacity = true,
            new_optimizations = true,
        },
    },
    animations = {
        enabled = anim_on,
    },
    gestures = {
        workspace_swipe_distance = theme.gesture_distance or 300,
        workspace_swipe_cancel_ratio = 0.28,
        workspace_swipe_min_speed_to_force = 18,
        workspace_swipe_invert = theme.gesture_invert ~= false,
        workspace_swipe_create_new = true,
        workspace_swipe_touch = is_laptop,
    },
    dwindle = {
        preserve_split = true,
    },
    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        mouse_move_enables_dpms = true,
        key_press_enables_dpms = true,
    },
    xwayland = {
        force_zero_scaling = true,
    },
    cursor = {
        no_hardware_cursors = true,
    },
    input = {
        kb_layout = "us,ru",
        kb_options = theme.kb_toggle or "grp:alt_shift_toggle",
        follow_mouse = 1,
        accel_profile = is_laptop and "" or (theme.mouse_accel or "flat"),
        sensitivity = is_laptop and 0 or (theme.mouse_sensitivity or 0),
        touchpad = {
            natural_scroll = true,
            tap_to_click = true,
            disable_while_typing = true,
            middle_button_emulation = true,
            scroll_factor = 0.85,
        },
    },
})

hl.curve("macSpring",    { type = "spring", mass = 0.85, stiffness = 260, damping = 22 })
hl.curve("macSnappy",    { type = "spring", mass = 0.78, stiffness = 360, damping = 26 })
hl.curve("macFluid",     { type = "spring", mass = 1.05, stiffness = 190, damping = 20 })
hl.curve("macWorkspace", { type = "spring", mass = 0.90, stiffness = 210, damping = 21 })
hl.curve("macLayer",     { type = "spring", mass = 0.80, stiffness = 310, damping = 23 })
hl.curve("macOvershoot", { type = "bezier", points = { { 0.20, 1.08 }, { 0.34, 1.0 } } })
hl.curve("macEaseOut",   { type = "bezier", points = { { 0.16, 1.0 },  { 0.30, 1.0 } } })
hl.curve("macClose",     { type = "bezier", points = { { 0.32, 0.0 },  { 0.15, 1.0 } } })
hl.curve("macSoft",      { type = "bezier", points = { { 0.22, 1.0 },  { 0.36, 1.0 } } })
hl.curve("linear",       { type = "bezier", points = { { 0.0, 0.0 },   { 1.0, 1.0 } } })

if anim_style == "minimal" or low_end then
    hl.animation({ leaf = "global",        enabled = true, speed = sp(2.4), bezier = "macSoft" })
    hl.animation({ leaf = "windows",       enabled = true, speed = sp(2.5), bezier = "macSoft", style = win_in_style })
    hl.animation({ leaf = "windowsOut",    enabled = true, speed = sp(2.1), bezier = "macClose", style = win_out_style })
    hl.animation({ leaf = "workspaces",    enabled = true, speed = sp(2.5), bezier = "macSoft", style = ws_style })
    hl.animation({ leaf = "layers",        enabled = true, speed = sp(2.0), bezier = "macSoft", style = "fade" })
    hl.animation({ leaf = "fade",          enabled = true, speed = sp(2.0), bezier = "macSoft" })
    hl.animation({ leaf = "border",        enabled = true, speed = sp(2.8), bezier = "macEaseOut" })
elseif anim_style == "snappy" then
    hl.animation({ leaf = "global",           enabled = true, speed = sp(3.5), spring = "macSnappy" })
    hl.animation({ leaf = "windows",          enabled = true, speed = sp(3.5), spring = "macSnappy" })
    hl.animation({ leaf = "windowsIn",        enabled = true, speed = sp(3.5), spring = "macSnappy", style = win_in_style })
    hl.animation({ leaf = "windowsOut",       enabled = true, speed = sp(2.5), bezier = "macClose",  style = win_out_style })
    hl.animation({ leaf = "windowsMove",      enabled = true, speed = sp(3.4), spring = "macSnappy" })
    hl.animation({ leaf = "workspaces",       enabled = true, speed = sp(3.5), spring = "macSnappy", style = ws_style })
    hl.animation({ leaf = "specialWorkspace", enabled = true, speed = sp(3.3), spring = "macSnappy", style = "slidevert" })
    hl.animation({ leaf = "layersIn",         enabled = true, speed = sp(3.2), spring = "macLayer",  style = "popin 90%" })
    hl.animation({ leaf = "layersOut",        enabled = true, speed = sp(2.2), bezier = "macClose",  style = "fade" })
    hl.animation({ leaf = "fade",             enabled = true, speed = sp(2.7), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeSwitch",       enabled = true, speed = sp(2.7), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeDim",          enabled = true, speed = sp(2.7), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeLayersIn",     enabled = true, speed = sp(2.5), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeLayersOut",    enabled = true, speed = sp(2.1), bezier = "macClose" })
    hl.animation({ leaf = "border",           enabled = true, speed = sp(4.0), bezier = "macEaseOut" })
elseif anim_style == "fluid" then
    hl.animation({ leaf = "global",           enabled = true, speed = sp(5.4), spring = "macFluid" })
    hl.animation({ leaf = "windows",          enabled = true, speed = sp(5.6), spring = "macFluid" })
    hl.animation({ leaf = "windowsIn",        enabled = true, speed = sp(5.2), spring = "macFluid",     style = win_in_style })
    hl.animation({ leaf = "windowsOut",       enabled = true, speed = sp(3.6), bezier = "macClose",     style = win_out_style })
    hl.animation({ leaf = "windowsMove",      enabled = true, speed = sp(5.6), spring = "macFluid" })
    hl.animation({ leaf = "workspaces",       enabled = true, speed = sp(5.4), spring = "macFluid",     style = ws_style })
    hl.animation({ leaf = "specialWorkspace", enabled = true, speed = sp(5.2), spring = "macFluid",     style = "slidevert" })
    hl.animation({ leaf = "layers",           enabled = true, speed = sp(4.8), spring = "macFluid" })
    hl.animation({ leaf = "layersIn",         enabled = true, speed = sp(4.6), spring = "macFluid",     style = "popin 86%" })
    hl.animation({ leaf = "layersOut",        enabled = true, speed = sp(3.0), bezier = "macClose",     style = "fade" })
    hl.animation({ leaf = "fade",             enabled = true, speed = sp(4.0), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeSwitch",       enabled = true, speed = sp(3.8), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeDim",          enabled = true, speed = sp(4.0), bezier = "macEaseOut" })
    hl.animation({ leaf = "border",           enabled = true, speed = sp(5.8), bezier = "macEaseOut" })
else
    hl.animation({ leaf = "global",           enabled = true, speed = sp(4.6), spring = "macSpring" })
    hl.animation({ leaf = "windows",          enabled = true, speed = sp(4.8), spring = "macSpring" })
    hl.animation({ leaf = "windowsIn",        enabled = true, speed = sp(4.4), spring = "macSpring",    style = win_in_style })
    hl.animation({ leaf = "windowsOut",       enabled = true, speed = sp(3.0), bezier = "macClose",     style = win_out_style })
    hl.animation({ leaf = "windowsMove",      enabled = true, speed = sp(4.8), spring = "macSpring" })
    hl.animation({ leaf = "workspaces",       enabled = true, speed = sp(4.8), spring = "macWorkspace", style = ws_style })
    hl.animation({ leaf = "workspacesIn",     enabled = true, speed = sp(4.5), spring = "macWorkspace", style = ws_style })
    hl.animation({ leaf = "workspacesOut",    enabled = true, speed = sp(4.5), spring = "macWorkspace", style = ws_style })
    hl.animation({ leaf = "specialWorkspace", enabled = true, speed = sp(4.4), spring = "macSpring",    style = "slidevert" })
    hl.animation({ leaf = "layers",           enabled = true, speed = sp(4.2), spring = "macLayer" })
    hl.animation({ leaf = "layersIn",         enabled = true, speed = sp(4.2), spring = "macLayer",     style = "popin 88%" })
    hl.animation({ leaf = "layersOut",        enabled = true, speed = sp(2.6), bezier = "macClose",     style = "fade" })
    hl.animation({ leaf = "fade",             enabled = true, speed = sp(3.4), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeIn",           enabled = true, speed = sp(3.2), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeOut",          enabled = true, speed = sp(2.6), bezier = "macClose" })
    hl.animation({ leaf = "fadeSwitch",       enabled = true, speed = sp(3.2), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeDim",          enabled = true, speed = sp(3.4), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeLayersIn",     enabled = true, speed = sp(3.2), bezier = "macEaseOut" })
    hl.animation({ leaf = "fadeLayersOut",    enabled = true, speed = sp(2.4), bezier = "macClose" })
    hl.animation({ leaf = "border",           enabled = true, speed = sp(5.2), bezier = "macEaseOut" })
    hl.animation({ leaf = "zoomFactor",       enabled = true, speed = sp(5.2), spring = "macSnappy" })
end

if is_laptop and theme.gestures_enabled ~= false then
    hl.gesture({
        fingers = 3,
        direction = "horizontal",
        scale = 1.0,
        action = "workspace",
    })

    local cmd_3up = "rofi -show window -display-window ОКНА"
    if theme.gesture_3up == "launchpad" then
        cmd_3up = "rofi -show drun"
    elseif theme.gesture_3up == "control_center" then
        cmd_3up = "nothing-control-center"
    end
    hl.gesture({
        fingers = 3,
        direction = "up",
        action = function()
            hl.dispatch(hl.dsp.exec_cmd(cmd_3up))
        end,
    })

    hl.gesture({
        fingers = 3,
        direction = "down",
        action = "float",
    })

    hl.gesture({
        fingers = 4,
        direction = "left",
        action = function()
            hl.dispatch(hl.dsp.window.move({ workspace = "r+1" }))
        end,
    })

    hl.gesture({
        fingers = 4,
        direction = "right",
        action = function()
            hl.dispatch(hl.dsp.window.move({ workspace = "r-1" }))
        end,
    })

    hl.gesture({
        fingers = 4,
        direction = "up",
        action = function()
            hl.dispatch(hl.dsp.exec_cmd("nothing-control-center"))
        end,
    })

    hl.gesture({
        fingers = 4,
        direction = "down",
        action = function()
            hl.dispatch(hl.dsp.exec_cmd("swaync-client -t -sw"))
        end,
    })

    if theme.gesture_4pinch == "fullscreen" then
        hl.gesture({
            fingers = 4,
            direction = "pinchin",
            action = "fullscreen",
        })
    elseif theme.gesture_4pinch == "close" then
        hl.gesture({
            fingers = 4,
            direction = "pinchin",
            action = "close",
        })
    else
        hl.gesture({
            fingers = 4,
            direction = "pinchin",
            action = function()
                hl.dispatch(hl.dsp.exec_cmd("rofi -show drun"))
            end,
        })
    end

    hl.gesture({
        fingers = 4,
        direction = "pinchout",
        action = "fullscreen",
    })

    hl.gesture({
        fingers = 3,
        direction = "pinchin",
        mods = "SUPER",
        action = "close",
    })
end

local glass_layers = {
    { ns = "waybar",                     anim = "slide top",    dim = false },
    { ns = "rofi",                       anim = "popin 82%",    dim = true },
    { ns = "swaync-control-center",      anim = "slide right",  dim = false },
    { ns = "swaync-notification-window", anim = "slide top",    dim = false },
    { ns = "nothing-widgets",            anim = nil,            dim = false },
    { ns = "nothing-dock",               anim = "slide bottom", dim = false },
    { ns = "nothing-control-center",     anim = "slide top",    dim = false },
    { ns = "nothing-powermenu",          anim = "popin 92%",    dim = true },
}
for _, item in ipairs(glass_layers) do
    local rule = {
        name = "glass-blur-" .. item.ns,
        match = { namespace = "^" .. item.ns .. "$" },
        blur = true,
        ignore_alpha = 0.20,
    }
    if item.anim then
        rule.animation = item.anim
    end
    if item.dim then
        rule.dim_around = true
    end
    hl.layer_rule(rule)
end

hl.window_rule({
    name = "nothingarch-float-dialogs",
    match = { class = "^(pavucontrol|blueman-manager|nm-connection-editor)$" },
    float = true,
    center = true,
})

hl.window_rule({
    name = "nothingarch-settings-win",
    match = { class = "^org\\.nothingarch\\.settings$" },
    float = true,
    center = true,
    size = "900 555",
})

hl.window_rule({
    name = "nothingarch-store-win",
    match = { class = "^org\\.nothingarch\\.store$" },
    float = true,
    center = true,
    size = "920 555",
})

hl.window_rule({
    name = "nothingarch-ecosystem-win",
    match = { class = "^org\\.nothingarch\\.ecosystem$" },
    float = true,
    center = true,
    size = "920 555",
})

hl.window_rule({
    name = "nothingarch-vpn-win",
    match = { class = "^org\\.nothingarch\\.vpn$" },
    float = true,
    center = true,
    size = "900 555",
})

hl.window_rule({
    name = "nothingarch-ai-win",
    match = { class = "^org\\.nothingarch\\.ai$" },
    float = true,
    center = true,
    size = "920 555",
})

hl.window_rule({
    name = "nothingarch-vm-win",
    match = { class = "^org\\.nothingarch\\.vm$" },
    float = true,
    center = true,
    size = "920 555",
})

hl.window_rule({
    name = "nothingarch-drivers-win",
    match = { class = "^org\\.nothingarch\\.drivers$" },
    float = true,
    center = true,
    size = "900 555",
})

hl.window_rule({
    name = "nothingarch-phone-mirror",
    match = { title = "^Nothing Phone Mirror$" },
    float = true,
    center = true,
})

hl.window_rule({
    name = "nothingarch-installer-win",
    match = { class = "^nothingarch-installer$" },
    float = true,
    center = true,
    size = "880 580",
})

local mainMod = "SUPER"

hl.bind(mainMod .. " + Return",    hl.dsp.exec_cmd("nothing-terminal"))
hl.bind(mainMod .. " + Q",         hl.dsp.window.close())
hl.bind(mainMod .. " + M",         hl.dsp.exit())
hl.bind(mainMod .. " + E",         hl.dsp.exec_cmd("nothing-files"))
hl.bind(mainMod .. " + B",         hl.dsp.exec_cmd("firefox"))
hl.bind(mainMod .. " + F",         hl.dsp.window.float({ action = "toggle" }))
hl.bind(mainMod .. " + Space",     hl.dsp.exec_cmd("rofi -show drun"))
hl.bind(mainMod .. " + D",         hl.dsp.exec_cmd("rofi -show drun"))
hl.bind(mainMod .. " + Tab",       hl.dsp.exec_cmd("rofi -show window -display-window ОКНА"))
hl.bind(mainMod .. " + grave",     hl.dsp.exec_cmd("hyprctl dispatch togglespecialworkspace magic"))
hl.bind(mainMod .. " + SHIFT + grave", hl.dsp.exec_cmd("hyprctl dispatch movetoworkspace special:magic"))
hl.bind(mainMod .. " + comma",     hl.dsp.exec_cmd("nothing-settings"))
hl.bind(mainMod .. " + S",         hl.dsp.exec_cmd("nothing-store"))
hl.bind(mainMod .. " + G",         hl.dsp.exec_cmd("nothing-ecosystem"))
hl.bind(mainMod .. " + I",         hl.dsp.exec_cmd("nothing-ai --agent"))
hl.bind(mainMod .. " + SHIFT + A", hl.dsp.exec_cmd("nothing-ai --agent"))
hl.bind(mainMod .. " + SHIFT + B", hl.dsp.exec_cmd("pkill -SIGUSR1 waybar"))
hl.bind(mainMod .. " + U",         hl.dsp.exec_cmd("nothing-vpn"))
hl.bind(mainMod .. " + SHIFT + V", hl.dsp.exec_cmd("nothing-vm"))
hl.bind(mainMod .. " + SHIFT + D", hl.dsp.exec_cmd("nothing-widgets --edit"))
hl.bind(mainMod .. " + A",         hl.dsp.exec_cmd("nothing-control-center"))
hl.bind(mainMod .. " + P",         hl.dsp.exec_cmd("nothing-display"))
hl.bind(mainMod .. " + N",         hl.dsp.exec_cmd("swaync-client -t -sw"))
hl.bind(mainMod .. " + SHIFT + T", hl.dsp.exec_cmd("nothing-theme toggle"))
hl.bind(mainMod .. " + SHIFT + W", hl.dsp.exec_cmd("nothing-theme wallpaper"))
hl.bind(mainMod .. " + SHIFT + P", hl.dsp.exec_cmd("nothing-power-profile cycle"))
hl.bind(mainMod .. " + L",         hl.dsp.exec_cmd("hyprlock"))
hl.bind(mainMod .. " + SHIFT + E", hl.dsp.exec_cmd("nothing-powermenu"))
hl.bind("CTRL + ALT + P",          hl.dsp.exec_cmd("nothing-powermenu"))
hl.bind(mainMod .. " + V",         hl.dsp.exec_cmd("sh -c 'cliphist list | rofi -dmenu -p БУФЕР | cliphist decode | wl-copy'"))
hl.bind("Print",                   hl.dsp.exec_cmd("nothing-screenshot area"))
hl.bind(mainMod .. " + SHIFT + S", hl.dsp.exec_cmd("nothing-screenshot area"))
hl.bind("SHIFT + Print",           hl.dsp.exec_cmd("nothing-screenshot full"))

hl.bind(mainMod .. " + left",  hl.dsp.focus({ direction = "left" }))
hl.bind(mainMod .. " + right", hl.dsp.focus({ direction = "right" }))
hl.bind(mainMod .. " + up",    hl.dsp.focus({ direction = "up" }))
hl.bind(mainMod .. " + down",  hl.dsp.focus({ direction = "down" }))
hl.bind(mainMod .. " + H",     hl.dsp.focus({ direction = "left" }))
hl.bind(mainMod .. " + J",     hl.dsp.focus({ direction = "down" }))
hl.bind(mainMod .. " + K",     hl.dsp.focus({ direction = "up" }))

for i = 1, 6 do
    hl.bind(mainMod .. " + " .. i,         hl.dsp.focus({ workspace = i }))
    hl.bind(mainMod .. " + SHIFT + " .. i, hl.dsp.window.move({ workspace = i }))
end

hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))
hl.bind(mainMod .. " + mouse:272",  hl.dsp.window.drag(),   { mouse = true })
hl.bind(mainMod .. " + mouse:273",  hl.dsp.window.resize(), { mouse = true })

hl.bind("XF86AudioRaiseVolume",  hl.dsp.exec_cmd("wpctl set-volume -l 1.5 @DEFAULT_AUDIO_SINK@ 5%+"), { locked = true, repeating = true })
hl.bind("XF86AudioLowerVolume",  hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"),        { locked = true, repeating = true })
hl.bind("XF86AudioMute",         hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),          { locked = true })
hl.bind("XF86AudioMicMute",      hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"),        { locked = true })
hl.bind("XF86MonBrightnessUp",   hl.dsp.exec_cmd("brightnessctl set 5%+"),                               { locked = true, repeating = true })
hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("brightnessctl -n 5% set 5%-"),                         { locked = true, repeating = true })
hl.bind("XF86KbdBrightnessUp",   hl.dsp.exec_cmd("brightnessctl -d '*::kbd_backlight' set 20%+"),        { locked = true, repeating = true })
hl.bind("XF86KbdBrightnessDown", hl.dsp.exec_cmd("brightnessctl -d '*::kbd_backlight' set 20%-"),        { locked = true, repeating = true })
hl.bind("XF86Display",           hl.dsp.exec_cmd("nothing-display"),                                     { locked = true })
hl.bind("XF86PowerOff",          hl.dsp.exec_cmd("nothing-powermenu"),                                   { locked = true })
hl.bind("XF86AudioPlay",         hl.dsp.exec_cmd("playerctl play-pause"),                                { locked = true })
hl.bind("XF86AudioNext",         hl.dsp.exec_cmd("playerctl next"),                                      { locked = true })
hl.bind("XF86AudioPrev",         hl.dsp.exec_cmd("playerctl previous"),                                  { locked = true })

if is_laptop then
    hl.bind("switch:on:Lid Switch",  hl.dsp.exec_cmd("nothing-lid close"), { locked = true })
    hl.bind("switch:off:Lid Switch", hl.dsp.exec_cmd("nothing-lid open"),  { locked = true })
end

local user_ext = (os.getenv("HOME") or "") .. "/.config/hypr/user-extensions.lua"
local f = io.open(user_ext, "r")
if f then
    f:close()
    pcall(dofile, user_ext)
end
