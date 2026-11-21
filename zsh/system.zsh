alias cl="clear"
alias profile="source ~/.zshrc"
alias hosts="sudo vim /etc/hosts"
alias sshconfig="vim ~/.ssh/config"
alias key="cat ~/.ssh/id_rsa.pub | pbcopy"
alias cleardns="dscacheutil -flushcache && sudo killall -HUP mDNSResponder"
alias claudes="CLAUDE_CONFIG_DIR=~/.claude-statamic claude"
alias fzilla="SSH_AUTH_SOCK=~/Library/Group\ Containers/2BUA8C4S2C.com.1password/t/agent.sock open -a FileZilla"


# ------------------------------------------------------------------------------
# Finder
# ------------------------------------------------------------------------------

alias show="defaults write com.apple.finder AppleShowAllFiles -bool true && killall Finder"
alias hide="defaults write com.apple.finder AppleShowAllFiles -bool false && killall Finder"


# ------------------------------------------------------------------------------
# Shortcuts
# ------------------------------------------------------------------------------

alias home="cd ~"
alias dots="cd ~/.dotfiles"


# ------------------------------------------------------------------------------
# Homebrew
# ------------------------------------------------------------------------------

export HOMEBREW_NO_AUTO_UPDATE=1
