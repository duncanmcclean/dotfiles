#!/usr/bin/env bash

set -euo pipefail

repositories=(
    "statamic/cms"
    "statamic/cli"
    "statamic/statamic"
    "statamic/audit-log"
    "statamic/collaboration"
    "statamic/eloquent-driver"
    "statamic/forms-pro"
    "statamic/importer"
    "statamic/mailables-viewer"
    "statamic/migrator"
    "statamic/podcast-categories"
    "statamic/seo-pro"
    "statamic/sidecar"
    "statamic/ssg"
    "statamic/wikilinks"
    "statamic-rad-pack/runway"
    "duncanmcclean/cookie-notice"
    "duncanmcclean/guest-entries"
    "duncanmcclean/simple-commerce"
    "duncanmcclean/statamic-cargo"
    "duncanmcclean/tether"
)

for name in "${repositories[@]}"; do
    destination="$HOME/Code/${name##*/}"

    if [[ -d "$destination" ]]; then
        gum log --structured --level info "Skipping $name, already cloned" path "$destination"
        continue
    fi

    gum log --structured --level info "Cloning $name" path "$destination"

    if ! git clone "git@github.com:$name.git" "$destination"; then
        gum log --structured --level error "Failed to clone $name"
    fi
done

gum log --structured --level info "Done!"
