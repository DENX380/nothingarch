[[ $- != *i* ]] && return
bind 'set bell-style none' 2>/dev/null || true

export EDITOR=nvim
export VISUAL=nvim
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"

alias ls='ls --color=auto --group-directories-first'
alias ll='ls -lah --color=auto --group-directories-first'
alias grep='grep --color=auto'
alias c='clear'
alias theme='nothing-theme'
alias fetch='fastfetch'
alias ai='nothing-ai --agent'
alias vpn='nothing-vpn'
alias vm='nothing-vm'
alias store='nothing-store'
alias settings='nothing-settings'

command -v starship >/dev/null 2>&1 && eval "$(starship init bash)"

if [[ -n "$WAYLAND_DISPLAY" && -z "$NOTHINGARCH_BANNER_SHOWN" ]]; then
    export NOTHINGARCH_BANNER_SHOWN=1
    command -v fastfetch >/dev/null 2>&1 && fastfetch
fi
