export EDITOR=nvim
export VISUAL=nvim
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
export LS_COLORS="di=1;37:ln=36:ex=1;32:fi=0;37:*.tar=31:*.gz=31:*.zip=31:*.png=35:*.jpg=35:*.svg=35"

HISTFILE=~/.zsh_history
HISTSIZE=10000
SAVEHIST=10000
setopt SHARE_HISTORY HIST_IGNORE_ALL_DUPS HIST_REDUCE_BLANKS AUTO_CD INTERACTIVE_COMMENTS
unsetopt BEEP HIST_BEEP LIST_BEEP

autoload -Uz compinit && compinit -C
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'
zstyle ':completion:*' list-colors "${(s.:.)LS_COLORS}"

autoload -Uz up-line-or-beginning-search down-line-or-beginning-search
zle -N up-line-or-beginning-search
zle -N down-line-or-beginning-search
bindkey '^[[A' up-line-or-beginning-search
bindkey '^[[B' down-line-or-beginning-search
bindkey '^[[H' beginning-of-line
bindkey '^[[F' end-of-line
bindkey '^[[3~' delete-char
bindkey '^[[1;5C' forward-word
bindkey '^[[1;5D' backward-word

ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#646b7a'
[[ -f /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh ]] && source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh

typeset -A ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]='fg=#26c978,bold'
ZSH_HIGHLIGHT_STYLES[alias]='fg=#26c978,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=#3b9eff,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=#3b9eff,bold'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=#d71921,bold'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=#d71921,bold'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#93c5fd'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#93c5fd'
ZSH_HIGHLIGHT_STYLES[path]='fg=#f2f4f8,underline'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=#f59e0b'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=#f59e0b'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#646b7a'
[[ -f /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ]] && source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh

if command -v eza >/dev/null 2>&1; then
    alias ls='eza --icons=auto --group-directories-first'
    alias ll='eza -la --icons=auto --group-directories-first --git'
    alias lt='eza --tree --level=2 --icons=auto'
else
    alias ls='ls --color=auto --group-directories-first'
    alias ll='ls -lah --color=auto --group-directories-first'
fi
alias grep='grep --color=auto'
alias c='clear'
alias theme='nothing-theme'
alias fetch='fastfetch'
alias ai='nothing-ai --agent'
alias vpn='nothing-vpn'
alias vm='nothing-vm'
alias store='nothing-store'
alias settings='nothing-settings'
alias upd='nothing-sys-tune maintain'

nothing-help() {
    printf '\033[1;38;2;215;25;33m●\033[0m \033[1mNOTHINGARCH 3.5 CLI\033[0m  \033[38;2;130;136;150m// БЫСТРЫЕ КОМАНДЫ\033[0m\n'
    printf '  \033[1;38;2;215;25;33mfetch\033[0m      ·  системная карточка NothingArch\n'
    printf '  \033[1;38;2;215;25;33mtheme\033[0m      ·  сменить тему (theme toggle / dark / light)\n'
    printf '  \033[1;38;2;215;25;33mai\033[0m         ·  открыть системного ИИ-агента\n'
    printf '  \033[1;38;2;215;25;33mstore\033[0m      ·  магазин приложений и виджетов\n'
    printf '  \033[1;38;2;215;25;33msettings\033[0m   ·  центр настроек системы\n'
    printf '  \033[1;38;2;215;25;33mvpn / vm\033[0m   ·  VPN-клиент / виртуальные машины\n'
    printf '  \033[1;38;2;215;25;33mupd\033[0m        ·  обновить зеркала и пакеты системы\n'
}

command -v starship >/dev/null 2>&1 && eval "$(starship init zsh)"

if [[ -o interactive && -n "$WAYLAND_DISPLAY" && -z "$NOTHINGARCH_BANNER_SHOWN" ]]; then
    export NOTHINGARCH_BANNER_SHOWN=1
    command -v fastfetch >/dev/null 2>&1 && fastfetch
fi
