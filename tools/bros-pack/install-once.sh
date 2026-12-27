#!/bin/sh
# Install a new bundled cheat revision once per data directory.
set -eu
source=$1
root=$2
version=v3.5-deck-test
cheats="$root/saves/Azahar/cheats"
marker="$root/.bros-cheats-$version"
mkdir -p "$cheats"
[ ! -e "$marker" ] || exit 0

# Verify the complete source pack before changing the user's cheat files.
for title in 00040000000D5A00 0004000000132700 00040000001B8F00; do
    [ -s "$source/$title.txt" ] || exit 1
    if grep -q '^\*citra_enabled$' "$source/$title.txt"; then
        echo 'Bundled cheat unexpectedly enabled' >&2
        exit 1
    fi
done

backup=''
pending=''
cleanup() { [ -z "$pending" ] || rm -f -- "$pending"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
for title in 00040000000D5A00 0004000000132700 00040000001B8F00; do
    file="$title.txt"
    if [ -f "$cheats/$file" ]; then
        if cmp -s "$source/$file" "$cheats/$file"; then
            continue
        fi
        if [ -z "$backup" ]; then
            backup=$(mktemp -d "$cheats/bros-mode-backup-$version-XXXXXX")
        fi
        cp -p -- "$cheats/$file" "$backup/$file"
    fi
    pending=$(mktemp "$cheats/.bros-pending-XXXXXX")
    cp -- "$source/$file" "$pending"
    mv -f -- "$pending" "$cheats/$file"
    pending=''
done
printf '%s\n' "$version" > "$marker"
if [ -n "$backup" ]; then
    printf 'Previous cheat files backed up in %s\n' "$backup" >&2
fi
