#!/bin/sh
# Install a new bundled cheat revision once per data directory.
set -eu
source=$1
root=$2
version=v3.6-exp-test
cheats="$root/saves/Azahar/cheats"
marker="$root/.bros-cheats-$version"
mkdir -p "$cheats" "$root/saves/pokedaisy/cheats"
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
    if [ -e "$root/.bros-cheats-v3.6-deck-test" ] && [ -f "$cheats/$file" ]; then continue; fi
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
# Install the European DS pack separately; preserve any existing user-authored file.
ds="$root/saves/pokedaisy/cheats/3184fbc4.cheats"
[ -s "$source/3184fbc4.cheats" ] || exit 1
if [ ! -e "$ds" ]; then
    pending=$(mktemp "$root/saves/pokedaisy/cheats/.bros-pending-XXXXXX")
    cp -- "$source/3184fbc4.cheats" "$pending"
    mv -f -- "$pending" "$ds"
    pending=''
else
    # Preserve the existing DS file and add any missing multiplier entries disabled.
    for multiplier in 20 40 60 80; do
        if ! grep -Fqx "# EXP multiplier ${multiplier}x" "$ds"; then
            pending=$(mktemp "$root/saves/pokedaisy/cheats/.bros-pending-XXXXXX")
            cp -- "$ds" "$pending"
            printf '\n!disabled\n# EXP multiplier %sx\nD2000000 00000000\n' "$multiplier" >> "$pending"
            mv -f -- "$pending" "$ds"
            pending=''
        fi
    done
fi
printf '%s\n' "$version" > "$marker"
if [ -n "$backup" ]; then
    printf 'Previous cheat files backed up in %s\n' "$backup" >&2
fi
